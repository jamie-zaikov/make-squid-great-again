#!/usr/bin/env python3
"""Shared parsing library for the V1-V9 check harness (`design.md` §6).

NOT a check. This module holds the parsing primitives that more than one check
needs, so that the token-scope rule, the fence definition, the cell splitter and
the section-window definition have exactly **one** implementation. Three of the
nine ad-hoc greps this harness replaces were wrong because each re-implemented
one of those and got it slightly different (escaped pipes counted as delimiters,
prose mentions counted as token instances).

Read-only by construction. Parsing opens files for reading only. The one place
an external command is run is `run()`, which **refuses** any command outside
`design.md` §6's whitelist and refuses `git hash-object -w` specifically, so the
harness cannot violate NFR-4 even by mistake.

CLI (used by the two shell checks, which cannot import Python):

    python3 _common.py tokens            # TSV of every token INSTANCE
    python3 _common.py tokens --all      # TSV including mentions
    python3 _common.py predicates        # executable predicates, one per line,
                                         # \x1f-separated, pipeline stages split
    python3 _common.py revisions         # TSV of the revisions recorded in map-00 §2.1
    python3 _common.py headings          # TSV of every numbered heading
"""

from __future__ import annotations

import re
import shlex
import sys
from pathlib import Path

# --------------------------------------------------------------------------
# Locations. Derived from this file's own path, never from the caller's cwd:
# a check must give the same verdict from any directory.
# --------------------------------------------------------------------------
CHECKS_DIR = Path(__file__).resolve().parent
SPEC_MEMORY = CHECKS_DIR.parent
FEATURE_DIR = SPEC_MEMORY.parent
FEATURES_DIR = FEATURE_DIR.parent
SPECS_DIR = FEATURES_DIR.parent
REPO_ROOT = SPECS_DIR.parent

FEATURE_REL = FEATURE_DIR.relative_to(REPO_ROOT).as_posix()  # .specs/features/<name>

ARTIFACT_GLOB = "map-*.md"
BASELINE = CHECKS_DIR / "tree-baseline.md"

# `map-00 §1.3` path roots. The whole anchor-resolution mechanism.
PATH_ROOTS = (
    ("fv2/", "software/fluidics_v2/"),
    ("sf/", "fluidics/"),
)

# The nine-command whitelist for `predicate=` (`map-00 §1.4.4`, `design.md` §2.2).
PREDICATE_WHITELIST = (
    "rg",
    "grep",
    "git grep",
    "git ls-files",
    "fd",
    "ls",
    "wc",
    "sort",
    "uniq",
)

# The wider set a check script itself may run against the repository
# (`design.md` §6). `python3` is the harness interpreter, not a repo query.
HARNESS_COMMANDS = PREDICATE_WHITELIST + ("git status", "git rev-parse", "git hash-object", "stat")

TOKEN_FAMILIES = (
    "ABSENT",
    "COUNT",
    "INFERENCE",
    "EXECUTED",
    "MEASURED",
    "DERIVED",
    "PREDICATE-COMPLETE",
    "FINDING",
    "UNKNOWN",
)

FIELD_FAMILIES = ("ABSENT", "COUNT", "PREDICATE-COMPLETE")

TARGET_LABELS = ("PINNED", "SF@HEAD", "BOTH", "SQUID-SIDE")

# The notation-definition region: `map-00 §1.4` and its subsections, and nothing
# else (`design.md` §6, `map-00 §1.4` shape (ii)).
DEFINITION_REGION = ("map-00-index.md", "1.4")

ELLIPSIS = "…"  # the single-character ellipsis the deliverable uses


# --------------------------------------------------------------------------
# The one gate through which a check touches the repository
# --------------------------------------------------------------------------
_ALLOWED_ARGV0 = {"git", "rg", "grep", "fd", "ls", "wc", "sort", "uniq", "stat"}
_ALLOWED_GIT = {"status", "rev-parse", "ls-files", "hash-object", "grep"}


class NotWhitelisted(Exception):
    pass


def run(cmd, cwd=None, timeout=120):
    """Run one whitelisted read-only command. Returns (rc, stdout, stderr).

    The guard is the point: a command outside `design.md` §6's whitelist raises
    instead of running, and `git hash-object -w` -- the one whitelisted command
    with a writing mode -- is refused outright, because it would write to
    `.git/objects` and a check must never mutate the repository.
    """
    import subprocess

    if not cmd:
        raise NotWhitelisted("empty command")
    if cmd[0] not in _ALLOWED_ARGV0:
        raise NotWhitelisted(f"{cmd[0]!r} is not on the harness whitelist")
    if cmd[0] == "git":
        if len(cmd) < 2 or cmd[1] not in _ALLOWED_GIT:
            raise NotWhitelisted(f"git subcommand {cmd[1:2]} is not on the whitelist")
        if cmd[1] == "hash-object" and "-w" in cmd:
            raise NotWhitelisted("git hash-object -w would write to .git/objects")
    proc = subprocess.run(
        cmd, cwd=str(cwd or REPO_ROOT), capture_output=True, text=True, timeout=timeout
    )
    return proc.returncode, proc.stdout, proc.stderr


# --------------------------------------------------------------------------
# Text primitives
# --------------------------------------------------------------------------
def fence_mask(lines):
    """True for every line that is inside a fenced block, fence lines included.

    A fenced block is delimited by paired lines whose first non-space characters
    are ``` or ~~~ (`design.md` §6). The delimiter lines themselves are masked:
    they carry no claim.
    """
    mask = [False] * len(lines)
    open_marker = None
    for i, line in enumerate(lines):
        stripped = line.lstrip()
        marker = None
        if stripped.startswith("```"):
            marker = "```"
        elif stripped.startswith("~~~"):
            marker = "~~~"
        if open_marker is None:
            if marker is not None:
                open_marker = marker
                mask[i] = True
            continue
        mask[i] = True
        if marker == open_marker:
            open_marker = None
    return mask


HEADING_RE = re.compile(r"^(#{1,6})\s+(\d+(?:\.\d+)*)\.?\s+(.*?)\s*$")
ANY_HEADING_RE = re.compile(r"^(#{1,6})\s+(.*?)\s*$")


class Heading:
    __slots__ = ("line", "level", "number", "title")

    def __init__(self, line, level, number, title):
        self.line = line
        self.level = level
        self.number = number
        self.title = title

    def __repr__(self):
        return f"<Heading §{self.number} L{self.line} lvl{self.level}>"


class Table:
    """A markdown table: header line, column names, and body rows."""

    __slots__ = ("header_line", "columns", "rows", "row_lines", "malformed")

    def __init__(self, header_line, columns):
        self.header_line = header_line
        self.columns = columns
        self.rows = []       # list[list[str]]
        self.row_lines = []  # parallel list of 1-based line numbers
        self.malformed = []  # (line, ncells) for rows whose cell count != len(columns)

    def dicts(self):
        for lineno, cells in zip(self.row_lines, self.rows):
            row = {}
            for i, col in enumerate(self.columns):
                row[col] = cells[i] if i < len(cells) else ""
            yield lineno, row

    def __repr__(self):
        return f"<Table L{self.header_line} cols={len(self.columns)} rows={len(self.rows)}>"


class Token:
    __slots__ = (
        "family", "raw", "payload", "line", "end_line", "fenced",
        "in_region", "elided", "fields",
    )

    def __init__(self, family, raw, payload, line, end_line, fenced, in_region, elided, fields):
        self.family = family
        self.raw = raw
        self.payload = payload
        self.line = line
        self.end_line = end_line
        self.fenced = fenced
        self.in_region = in_region
        self.elided = elided
        self.fields = fields  # dict with any of n/predicate/scope

    @property
    def is_instance(self):
        """A live claim, as opposed to a mention (`design.md` §6 token scope)."""
        return not (self.fenced or self.in_region or self.elided)

    def __repr__(self):
        return f"<{self.family} L{self.line} instance={self.is_instance}>"


DELIM_RE = re.compile(r"^\s*\|?[\s:|-]+\|[\s:|-]*$")


def split_row(line):
    """Split a markdown table row into cells.

    Backtick- and escape-aware, because both matter here and both were got wrong
    by the greps this harness replaces. A `|` is a delimiter only when it is
    outside an inline code span and not backslash-escaped: `map-05 §3.4`'s
    `Predicate` column legitimately holds ``rg -n "QueueHandler|QueueListener"``,
    whose pipe is data, and an escaped `\\|` is a literal pipe in a cell.
    """
    s = line.strip()
    cells = []
    buf = []
    i = 0
    n = len(s)
    tick = 0  # length of the currently open backtick run, 0 if none
    while i < n:
        c = s[i]
        if c == "\\" and i + 1 < n:
            buf.append(s[i:i + 2])
            i += 2
            continue
        if c == "`":
            j = i
            while j < n and s[j] == "`":
                j += 1
            run = j - i
            if tick == 0:
                tick = run
            elif tick == run:
                tick = 0
            buf.append(s[i:j])
            i = j
            continue
        if c == "|" and tick == 0:
            cells.append("".join(buf))
            buf = []
            i += 1
            continue
        buf.append(c)
        i += 1
    cells.append("".join(buf))
    # The outer pipes produce one empty cell at each end; drop only those.
    if cells and cells[0].strip() == "":
        cells = cells[1:]
    if cells and cells[-1].strip() == "":
        cells = cells[:-1]
    return [c.strip() for c in cells]


def normalise_column(name):
    """Canonical form of a column name, for matching a spec against an artifact.

    Strips backticks, the `(+ anchor)` / `+ anchor` decorations the artifacts use
    where the design names the bare column, and case/space noise. `design.md`
    §4.7c writes `Path` (+ anchor); `map-02 §4.3` writes `Path (+ anchor)`. They
    are the same column, and a check that says otherwise fails a correct table.
    """
    s = name.replace("`", " ").replace("*", " ")
    s = s.replace("–", "-").replace("—", "-")
    s = re.sub(r"\(\s*\+?\s*anchors?\s*\)", " ", s, flags=re.I)
    s = re.sub(r"\+\s*anchors?\b", " ", s, flags=re.I)
    s = re.sub(r"\s+", " ", s).strip().lower()
    return s


def cell_value(cell):
    """The comparable value of a cell: surrounding backticks and emphasis stripped.

    The backtick pair is stripped only when the cell holds exactly one code span,
    so a list cell such as ``FLA-F-001`, `FLA-F-002`` is left intact instead of
    being mangled into a single bogus value.
    """
    s = cell.strip()
    s = re.sub(r"^\*+|\*+$", "", s).strip()
    if s.count("`") == 2 and s.startswith("`") and s.endswith("`"):
        s = s[1:-1].strip()
    return s


def is_dash(value):
    v = cell_value(value)
    return v in ("-", "–", "—", "--")


# --------------------------------------------------------------------------
# Token scanning
# --------------------------------------------------------------------------
def _scan_tokens(text):
    """Yield (family, raw, payload, start_offset) for every bracket token.

    Hand-written rather than a regex because a payload legitimately contains
    brackets: `[COUNT n=112 predicate=`rg -c '^\\| .FLA-F-[0-9]{3}.' …`]`. The
    closing `]` is the first one outside an inline code span.
    """
    for m in re.finditer(r"\[(" + "|".join(TOKEN_FAMILIES) + r")(:?)", text):
        family = m.group(1)
        i = m.end()
        tick = 0
        end = -1
        while i < len(text):
            c = text[i]
            if c == "`":
                j = i
                while j < len(text) and text[j] == "`":
                    j += 1
                run = j - i
                if tick == 0:
                    tick = run
                elif tick == run:
                    tick = 0
                i = j
                continue
            if c == "\n" and text.startswith("\n\n", i):
                break  # a token never spans a blank line
            if c == "]" and tick == 0:
                end = i
                break
            i += 1
        if end < 0:
            yield family, text[m.start():min(len(text), m.start() + 120)], None, m.start()
            continue
        raw = text[m.start():end + 1]
        payload = text[m.end():end]
        yield family, raw, payload, m.start()


FIELD_RE = re.compile(r"\b(n|predicate|scope)\s*=\s*(`[^`]*`|[^\s\]]+)")


def _parse_fields(payload):
    fields = {}
    if payload is None:
        return fields
    for m in FIELD_RE.finditer(payload):
        key = m.group(1)
        val = m.group(2)
        if key in fields:
            fields.setdefault("_duplicate", []).append(key)
        fields[key] = val
    return fields


def _field_populated(raw_value):
    """A field is populated iff it is backticked and its content is not elided.

    `map-00 §1.4` shape (iii): a bracket token whose required fields are `…` or
    `<name>` is a reference to the family, not an assertion.
    """
    if raw_value is None:
        return False
    v = raw_value.strip()
    if v.startswith("`") and v.endswith("`") and len(v) >= 2:
        inner = v[1:-1].strip()
    else:
        inner = v
    if not inner:
        return False
    if inner in (ELLIPSIS, "...", "-"):
        return False
    if inner.startswith("<") and inner.endswith(">"):
        return False
    return True


def _is_elided(family, payload, fields):
    if payload is None:
        return True
    body = payload.strip()
    if family in ("MEASURED", "INFERENCE"):
        # Payload-less by grammar: nothing can be elided, so the container
        # criteria (fence / region) are the only mention shapes available.
        return False
    if family in FIELD_FAMILIES:
        needed = ("predicate", "scope")
        for key in needed:
            if not _field_populated(fields.get(key)):
                return True
        if family == "COUNT" and not re.match(r"^\d+$", (fields.get("n") or "").strip("`")):
            return True
        return False
    # EXECUTED / DERIVED / FINDING / UNKNOWN carry free text.
    if not body or body in (ELLIPSIS, "...", ":"):
        return True
    if body.startswith("<") and body.endswith(">"):
        return True
    return False


# --------------------------------------------------------------------------
# Artifact
# --------------------------------------------------------------------------
class Artifact:
    """One `map-NN-*.md` deliverable artifact, parsed once."""

    def __init__(self, path):
        self.path = Path(path)
        self.name = self.path.name
        self.stem = self.name.split("-")[0] + "-" + self.name.split("-")[1]  # map-05
        self.text = self.path.read_text(encoding="utf-8")
        self.lines = self.text.split("\n")
        self.fenced = fence_mask(self.lines)
        self.headings = self._headings()
        self.region = self._region_mask()
        self.tables = self._tables()
        self.tokens = self._tokens()  # pragma: allowlist secret

    # -- structure ------------------------------------------------------
    def _headings(self):
        out = []
        for i, line in enumerate(self.lines):
            if self.fenced[i]:
                continue
            m = HEADING_RE.match(line)
            if m:
                out.append(Heading(i + 1, len(m.group(1)), m.group(2), m.group(3)))
        return out

    def all_headings(self):
        """Every `#`-heading, numbered or not, outside fences."""
        out = []
        for i, line in enumerate(self.lines):
            if self.fenced[i]:
                continue
            m = ANY_HEADING_RE.match(line)
            if m:
                out.append((i + 1, len(m.group(1)), m.group(2)))
        return out

    def heading_lines(self):
        return set(l for l, _, _ in self.all_headings())

    def _region_mask(self):
        """Mask for the notation-definition region (`map-00 §1.4` + subsections)."""
        mask = [False] * len(self.lines)
        if self.name != DEFINITION_REGION[0]:
            return mask
        start = end = None
        for h in self.headings:
            if h.number == DEFINITION_REGION[1]:
                start = h.line
                continue
            if start is not None and h.level <= 3 and not h.number.startswith(DEFINITION_REGION[1] + "."):
                end = h.line - 1
                break
        if start is None:
            return mask
        if end is None:
            end = len(self.lines)
        for i in range(start - 1, min(end, len(self.lines))):
            mask[i] = True
        return mask

    def section_window(self, number):
        """(start_line, end_line) of the section's **own** body, subsections excluded.

        Excluding descendants is deliberate. `map-05 §4`'s window must not reach
        into `§4.2`, or `§4.2`'s completeness token would silently discharge
        `§4`'s mandatory site and a genuinely missing token would pass.
        """
        for idx, h in enumerate(self.headings):
            if h.number == number:
                end = len(self.lines)
                for nxt in self.headings[idx + 1:]:
                    end = nxt.line - 1
                    break
                return h.line, end
        return None

    def section_subtree(self, number):
        """(start_line, end_line) of the section including its subsections."""
        for idx, h in enumerate(self.headings):
            if h.number == number:
                end = len(self.lines)
                for nxt in self.headings[idx + 1:]:
                    if nxt.level <= h.level:
                        end = nxt.line - 1
                        break
                else:
                    end = len(self.lines)
                return h.line, end
        return None

    def section_of(self, lineno):
        """The innermost numbered heading containing `lineno`."""
        found = None
        for h in self.headings:
            if h.line <= lineno:
                found = h
            else:
                break
        return found

    def section_chain(self, lineno):
        """Every enclosing numbered section number, innermost first."""
        h = self.section_of(lineno)
        if h is None:
            return []
        parts = h.number.split(".")
        return [".".join(parts[:i]) for i in range(len(parts), 0, -1)]

    # -- tables ---------------------------------------------------------
    def _tables(self):
        out = []
        i = 0
        n = len(self.lines)
        while i < n:
            line = self.lines[i]
            if (not self.fenced[i]) and line.lstrip().startswith("|") \
                    and i + 1 < n and DELIM_RE.match(self.lines[i + 1]) \
                    and not self.fenced[i + 1]:
                cols = split_row(line)
                t = Table(i + 1, cols)
                j = i + 2
                while j < n and self.lines[j].lstrip().startswith("|") and not self.fenced[j]:
                    cells = split_row(self.lines[j])
                    t.rows.append(cells)
                    t.row_lines.append(j + 1)
                    if len(cells) != len(cols):
                        t.malformed.append((j + 1, len(cells)))
                    j += 1
                out.append(t)
                i = j
                continue
            i += 1
        return out

    def table_at(self, lineno):
        """The table whose header or body contains `lineno`, or None."""
        for t in self.tables:
            if t.header_line <= lineno <= (t.row_lines[-1] if t.row_lines else t.header_line + 1):
                return t
        return None

    def enclosing_table(self, lineno):
        for t in self.tables:
            if t.row_lines and t.row_lines[0] <= lineno <= t.row_lines[-1]:
                return t
        return None

    # -- tokens ---------------------------------------------------------
    def _tokens(self):
        offsets = []  # start offset of each line in self.text
        pos = 0
        for line in self.lines:
            offsets.append(pos)
            pos += len(line) + 1

        def line_of(offset):
            lo, hi = 0, len(offsets) - 1
            while lo < hi:
                mid = (lo + hi + 1) // 2
                if offsets[mid] <= offset:
                    lo = mid
                else:
                    hi = mid - 1
            return lo + 1

        out = []
        for family, raw, payload, off in _scan_tokens(self.text):
            start = line_of(off)
            end = start + raw.count("\n")
            fields = _parse_fields(payload)
            out.append(Token(
                family=family,
                raw=raw,
                payload=payload,
                line=start,
                end_line=end,
                fenced=self.fenced[start - 1],
                in_region=self.region[start - 1],
                elided=_is_elided(family, payload, fields),
                fields=fields,
            ))
        return out

    def instances(self, family=None):
        for t in self.tokens:
            if t.is_instance and (family is None or t.family == family):
                yield t

    # -- text views -----------------------------------------------------
    def visible_lines(self, skip_fences=True, skip_region=True):
        """Yield (lineno, text) for lines that carry live claims."""
        for i, line in enumerate(self.lines):
            if skip_fences and self.fenced[i]:
                continue
            if skip_region and self.region[i]:
                continue
            yield i + 1, line

    def paragraph(self, lineno):
        """(start, end) of the blank-line-delimited block containing `lineno`."""
        start = lineno
        while start > 1 and self.lines[start - 2].strip():
            start -= 1
        end = lineno
        while end < len(self.lines) and self.lines[end].strip():
            end += 1
        return start, end

    def paragraph_text(self, lineno):
        s, e = self.paragraph(lineno)
        return "\n".join(self.lines[s - 1:e])

    def unit_text(self, lineno):
        """The claim unit containing `lineno`: its table row if any, else its paragraph."""
        if self.enclosing_table(lineno) is not None:
            return self.lines[lineno - 1]
        return self.paragraph_text(lineno)


_ARTIFACT_CACHE = None


def artifacts():
    global _ARTIFACT_CACHE
    if _ARTIFACT_CACHE is None:
        paths = sorted(SPEC_MEMORY.glob(ARTIFACT_GLOB))
        _ARTIFACT_CACHE = [Artifact(p) for p in paths]
    return _ARTIFACT_CACHE


def artifact_by_stem(stem):
    for a in artifacts():
        if a.stem == stem:
            return a
    return None


def artifact_by_name(name):
    for a in artifacts():
        if a.name == name:
            return a
    return None


# --------------------------------------------------------------------------
# Anchors
# --------------------------------------------------------------------------
# A backticked `path:line[-line]`. The path must look like a path (a dot or a
# slash) so that `§3.2`, `n=12` and `OI-LOG-001` are not mistaken for anchors.
ANCHOR_RE = re.compile(r"`([^`\s:]+):(\d+)(?:-(\d+))?`")


def resolve_anchor_path(raw_path):
    """Resolve a cited path through `map-00 §1.3`'s root table.

    Returns (absolute_path, how). `how` is one of:
      root      - resolved by the §1.3 table (no prefix / fv2/ / sf/)
      sibling   - resolved by the `<feature>/requirements.md` shorthand that
                  `design.md` §4.11 mandates for the `Requirement line` column
      relocated - resolved under `research/`, where the three root notes now
                  live (`map-09 §2.4`); reported separately, never silently
      unresolved
    """
    for prefix, target in PATH_ROOTS:
        if raw_path.startswith(prefix):
            p = REPO_ROOT / target / raw_path[len(prefix):]
            return (p, "root") if p.exists() else (p, "unresolved")
    p = REPO_ROOT / raw_path
    if p.exists():
        return p, "root"
    # `operational-integrity/requirements.md:139-147` (design.md §4.11 / §2.13)
    m = re.match(r"^([A-Za-z0-9._-]+)/(requirements|design|tasks|scope)\.md$", raw_path)
    if m:
        cand = FEATURES_DIR / m.group(1) / f"{m.group(2)}.md"
        if cand.exists():
            return cand, "sibling"
    cand = REPO_ROOT / "research" / raw_path
    if cand.exists():
        return cand, "relocated"
    return p, "unresolved"


# --------------------------------------------------------------------------
# map-00 §2.1 revisions (the revision guard reads these, never a literal)
# --------------------------------------------------------------------------
def recorded_revisions():
    """{'parent': sha, 'pinned': sha, 'sf': sha} from `map-00 §2.1`.

    Read from the artifact rather than hardcoded: the guard must compare the
    tree against what the deliverable *records*, so that a legitimately
    re-derived revision needs no change to this harness.
    """
    a = artifact_by_name("map-00-index.md")
    out = {}
    if a is None:
        return out
    win = a.section_subtree("2.1")
    if win is None:
        return out
    start, end = win
    for t in a.tables:
        if not (start <= t.header_line <= end):
            continue
        cols = [normalise_column(c) for c in t.columns]
        if "tree" not in cols or "revision" not in cols:
            continue
        ti, ri = cols.index("tree"), cols.index("revision")
        for _, cells in zip(t.row_lines, t.rows):
            if max(ti, ri) >= len(cells):
                continue
            tree = cells[ti]
            m = re.search(r"\b([0-9a-f]{40})\b", cells[ri])
            if not m:
                continue
            sha = m.group(1)
            if "parent" in tree.lower():
                out["parent"] = sha
            elif "fluidics_v2" in tree or "PINNED" in tree:
                out["pinned"] = sha
            elif "fluidics/" in tree or "SF@HEAD" in tree:
                out["sf"] = sha
    return out


# --------------------------------------------------------------------------
# Reporting
# --------------------------------------------------------------------------
PASS = "PASS"
FAIL = "FAIL"
BLOCKED = "BLOCKED"
ADVISORY = "ADVISORY"
MANUAL = "MANUAL"

_ORDER = {PASS: 0, ADVISORY: 1, MANUAL: 2, FAIL: 3, BLOCKED: 4}


class Report:
    """Accumulates per-rule outcomes and computes the exit status.

    Exit status: 0 all mechanical rules passed; 1 at least one FAIL; 2 BLOCKED
    (the check's precondition does not hold, so its result would be
    meaningless); 3 the check could not run (reported as failure, never a pass).
    ADVISORY and MANUAL outcomes do not set a failing status on their own -- they
    are human-adjudicated in `verification-report.md` -- but they are always
    printed and always counted in the summary.
    """

    def __init__(self, check, obligation, limitations=(), advisory_rules=()):
        self.check = check
        self.obligation = obligation
        self.limitations = list(limitations)
        self.advisory_rules = list(advisory_rules)
        self.results = []  # (rule, status, count, detail_lines)

    def add(self, rule, status, summary, details=(), count=None):
        self.results.append((rule, status, summary, list(details), count))

    def _emit(self):
        w = sys.stdout.write
        bar = "=" * 78
        w(f"{bar}\n{self.check}\n{bar}\n")
        w(f"Obligation: {self.obligation}\n")
        if self.advisory_rules:
            w("Advisory rules (human adjudication required, never auto-passed):\n")
            for r in self.advisory_rules:
                w(f"  - {r}\n")
        if self.limitations:
            w("Stated limitations:\n")
            for lim in self.limitations:
                w(f"  - {lim}\n")
        w("-" * 78 + "\n")
        for rule, status, summary, details, count in self.results:
            cnt = "" if count is None else f" [n={count}]"
            w(f"{status:<8} {rule}{cnt}: {summary}\n")
            for d in details:
                w(f"           {d}\n")
        w("-" * 78 + "\n")
        tally = {}
        for _, status, _, _, _ in self.results:
            tally[status] = tally.get(status, 0) + 1
        w("Summary: " + ", ".join(f"{k}={v}" for k, v in sorted(tally.items())) + "\n")

    def finish(self):
        self._emit()
        worst = max((_ORDER[s] for _, s, _, _, _ in self.results), default=0)
        if worst >= _ORDER[BLOCKED]:
            code = 2
        elif worst >= _ORDER[FAIL]:
            code = 1
        else:
            code = 0
        print(f"EXIT {code}")
        sys.exit(code)


def die_unrunnable(check, reason):
    """A check that cannot run reports failure, never a pass (`design.md` §6)."""
    print("=" * 78)
    print(check)
    print("=" * 78)
    print(f"FAIL     harness: this check could not run -- {reason}")
    print("EXIT 3")
    sys.exit(3)


# --------------------------------------------------------------------------
# CLI for the two shell checks
# --------------------------------------------------------------------------
def _cli_tokens(argv):
    show_all = "--all" in argv
    print("family\tartifact\tline\tend_line\tkind\tn\tpredicate\tscope")
    for a in artifacts():
        for t in a.tokens:
            if not show_all and not t.is_instance:
                continue
            if t.fenced:
                kind = "mention:fenced"
            elif t.in_region:
                kind = "mention:region"
            elif t.elided:
                kind = "mention:elided"
            else:
                kind = "instance"
            def field(key):
                v = t.fields.get(key)
                if v is None:
                    return ""
                v = v.strip()
                if v.startswith("`") and v.endswith("`") and len(v) > 1:
                    v = v[1:-1]
                return v.replace("\t", " ").replace("\n", " ")
            print("\t".join([
                t.family, a.name, str(t.line), str(t.end_line), kind,
                field("n"), field("predicate"), field("scope"),
            ]))


US = "\x1f"   # field separator: NOT whitespace, so an empty field survives `read`
RS = "\x1e"   # stage separator inside the stages field


def split_stages(predicate):
    """Split a predicate into pipeline stages, quote-aware.

    Two pipe characters mean two different things and the difference decides
    whether a stage boundary exists at all:
      - a `|` inside a quoted run is DATA -- `rg -n "QueueHandler|QueueListener"`
        is one stage whose regex happens to contain an alternation;
      - a `\\|` outside quotes is markdown's escape for the pipeline operator,
        because the predicate is written inside a table cell -- `rg -o … \\| wc -l`
        is two stages.
    Returns (executable_command, [stages]).
    """
    out = []
    stages = []
    buf = []
    i = 0
    quote = None
    n = len(predicate)
    while i < n:
        c = predicate[i]
        if quote:
            buf.append(c)
            out.append(c)
            if c == quote:
                quote = None
            i += 1
            continue
        if c in "'\"`":
            quote = c
            buf.append(c)
            out.append(c)
            i += 1
            continue
        if c == "\\" and i + 1 < n and predicate[i + 1] == "|":
            stages.append("".join(buf))
            buf = []
            out.append("|")
            i += 2
            continue
        if c == "|":
            stages.append("".join(buf))
            buf = []
            out.append("|")
            i += 1
            continue
        buf.append(c)
        out.append(c)
        i += 1
    stages.append("".join(buf))
    return "".join(out), [s.strip() for s in stages if s.strip()]


def unquoted(text):
    """`text` with every quoted run blanked out.

    Needed because a comma inside a quoted regex is DATA, not a field separator:
    `rg -n '^#{1,3} '` carries a quantifier and
    `rg -n -e '^sequence_name,'` carries a literal comma. Applying §6's
    "a comma makes the token malformed" rule to those fails a correct token, which
    is the exact failure shape the check-design rule warns about.
    """
    out = []
    quote = None
    for c in text:
        if quote:
            out.append(" ")
            if c == quote:
                quote = None
            continue
        if c in "'\"`":
            quote = c
            out.append(" ")
            continue
        out.append(c)
    return "".join(out)


def multi_valued(text):
    return "," in unquoted(text) or " and " in unquoted(text)


SCOPE_LINE_SUFFIX = re.compile(r":\d+(?:-\d+)?$")


def translate_scope(scope):
    """Rewrite a `scope=` written in §1.3's prefix notation into a real path.

    `fv2/software/` is not a filesystem path -- it is
    `software/fluidics_v2/software/` through `map-00 §1.3`'s root table. A re-runner
    that passed the prefix form straight to `rg` would search nothing and, worse,
    `rg` would exit 2 and still print matches from any valid paths, which is exactly
    the partial-error case §6 warns about. A scope of `/` is the parent-repository
    root, i.e. `.` -- passing it through literally would search the filesystem root.
    """
    scope = SCOPE_LINE_SUFFIX.sub("", scope.strip())
    if scope in ("/", "./", ""):
        return "." if scope else ""
    for prefix, target in PATH_ROOTS:
        if scope == prefix.rstrip("/"):
            return target
        if scope.startswith(prefix):
            return target + scope[len(prefix):]
    return scope


def _containment_forms(scope, translated):
    """Spellings of the scope that would count as "already named in the predicate".

    Three, because the deliverable writes a scope in three registers:
      - the literal path or the §1.3-translated path;
      - a glob whose leading `**/` stands for the tree roots the predicate spells
        out -- `**/fluidics/control/controller.py` names the same file as
        `software/fluidics_v2/software/fluidics/control/controller.py`;
      - a glob over a directory the predicate already searches --
        `.../spec-memory/recon-*.md` against a predicate that lists the three
        reports by name. Appending that glob would search each file twice and
        double the count, which is how a correct token fails a careless runner.
    """
    forms = set()
    for base in (scope, translated):
        base = base.strip().rstrip("/")
        if not base:
            continue
        forms.add(base)
        forms.add(re.sub(r"^\*+/", "", base))
        if "*" in base or "?" in base:
            head = base.rsplit("/", 1)[0] if "/" in base else ""
            if head:
                forms.add(head)
    return {f for f in forms if f and f != "."}


def classify_scope(exec_cmd, stages, scope):
    """How the scope reaches the command. Returns (exec_cmd, cwd, disposition).

    `disposition` is one of:
      contained  - the predicate already names the scope; nothing is added
      cwd        - a `git` predicate over a tree root: the scope is the REPOSITORY
                   to run in (`git ls-files` inside `software/fluidics_v2` is what
                   "scope=fv2/" means; appending the path to the parent repo's
                   `git ls-files` would list nothing of the submodule)
      appended   - a path or glob argument, placed on the FIRST stage, never the
                   last: appending to `rg … | wc -l` would hand the path to `wc`
      population - not a path at all. §2.14 admits `scope=<path, glob, or
                   population>` for [PREDICATE-COMPLETE …], and several tokens name
                   the population in prose while the predicate names the paths. The
                   predicate is then executed exactly as written. Appending prose as
                   a path makes `rg` exit 2 -- a correct token failed by the runner.
      empty      - no scope field

    Path-likeness is deliberately NOT "the path exists": an `[ABSENT …]` claim's
    scope is frequently a directory that does not exist, which is the very thing the
    claim asserts. `merfish_config/` must still be appended, or `git ls-files` runs
    over the whole repository and the absence claim fails against 487 unrelated
    files. The test is therefore shape -- a path or glob carries no whitespace,
    prose always does.
    """
    if not scope:
        return exec_cmd, "", "empty"
    translated = translate_scope(scope)
    for form in _containment_forms(scope, translated):
        if form in exec_cmd:
            return exec_cmd, "", "contained"
    pathish = bool(translated) and not re.search(r"\s", translated)
    if not pathish:
        return exec_cmd, "", "population"
    first = stages[0] if stages else exec_cmd
    argv0 = first.split()[0] if first.split() else ""
    if argv0 == "git" and (REPO_ROOT / translated).is_dir():
        return exec_cmd, translated, "cwd"
    globby = "*" in translated or "?" in translated
    # A glob must reach the shell unquoted so the shell expands it; a plain path is
    # quoted so that nothing in it can be re-split.
    arg = translated if globby else (f"'{translated}'" if "'" not in translated else translated)
    if len(stages) <= 1:
        return f"{exec_cmd} {arg}", "", "appended"
    rest = exec_cmd[len(first):]
    return f"{first} {arg}{rest}", "", "appended"


def _cli_predicates():
    """Everything the shell executor needs, with the parsing done once, here.

    One line per executable token, `\\x1f`-separated:
      family, artifact, line, n, scope, cwd, exec_cmd, stages(\\x1e-joined), problem
    `problem` is empty when the token is executable; otherwise it states why the
    token is rejected. A rejected token is never executed -- it is failed.
    """
    for a in artifacts():
        for t in a.tokens:
            if t.family not in FIELD_FAMILIES or not t.is_instance:
                continue

            def field(key):
                v = t.fields.get(key)
                if v is None:
                    return ""
                v = v.strip()
                if v.startswith("`") and v.endswith("`") and len(v) > 1:
                    v = v[1:-1]
                return v.replace("\t", " ").replace("\n", " ").replace(US, " ").replace(RS, " ")

            pred, scope, n = field("predicate"), field("scope"), field("n")
            problem = ""
            if pred.startswith("enum:"):
                if t.family == "PREDICATE-COMPLETE":
                    problem = "enum-form: routed to V5, not executed"
                else:
                    problem = ("predicate begins `enum:` but only [PREDICATE-COMPLETE …] "
                               "admits that form")
            elif not pred:
                problem = "no predicate= field"
            elif multi_valued(pred):
                problem = ("predicate= is multi-valued (a comma or ' and ' outside every "
                           "quoted run): a multi-valued field does not execute as one "
                           "path -- rejected without execution")
            exec_cmd, stages = ("", []) if problem else split_stages(pred)
            cwd = disposition = ""
            if not problem:
                exec_cmd, cwd, disposition = classify_scope(exec_cmd, stages, scope)
                if disposition in ("contained", "cwd", "appended") and multi_valued(scope):
                    problem = ("scope= is multi-valued (a comma or ' and ' outside every "
                               "quoted run): rejected without execution")
                if disposition == "population" and not predicate_is_self_scoping(stages):
                    disposition = "population-unscoped"
            print(US.join([
                t.family, a.name, str(t.line), n, scope, cwd, exec_cmd,
                RS.join(stages), disposition, problem,
            ]))


def predicate_is_self_scoping(stages):
    """True when the predicate names at least one path of the tree itself.

    A `scope=` naming a population in words states what was searched but does not
    bound it mechanically, so the bound has to come from the predicate. A
    population scope over a predicate that names no path at all IS unbounded --
    run from the repository root, `rg` would search the whole repository while the
    claim reads as though it searched a named population -- and that, not the
    prose itself, is the offence the families-1/2 grammar clause exists to catch.

    Tested by resolution against the tree rather than by word shape, because a
    shape test cannot tell a path from a regex containing a slash. The word after
    a pattern or glob option is skipped: `rg -e software` searches for the string,
    it does not scope to the directory.
    """
    first = stages[0] if stages else ""
    try:
        words = shlex.split(first)
    except ValueError:
        words = first.split()
    takes_value = {"-e", "-g", "--glob", "-f", "--file", "--regexp", "--iglob"}
    skip_next = False
    for w in words[1:]:
        if skip_next:
            skip_next = False
            continue
        if w in takes_value:
            skip_next = True
            continue
        if w.startswith("-"):
            continue
        literal = re.split(r"[*?\[]", w)[0]
        if literal in ("", ".", "/", "./"):
            continue
        if (REPO_ROOT / literal).exists():
            return True
    return False


def _cli_revisions():
    for k, v in sorted(recorded_revisions().items()):
        print(f"{k}\t{v}")


def _cli_headings():
    for a in artifacts():
        for h in a.headings:
            print(f"{a.stem}\t{a.name}\t{h.number}\t{h.line}\t{h.level}\t{h.title}")


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd == "predicates":
        _cli_predicates()
    elif cmd == "tokens":
        _cli_tokens(sys.argv[2:])
    elif cmd == "revisions":
        _cli_revisions()
    elif cmd == "headings":
        _cli_headings()
    else:
        print(__doc__)
        sys.exit(64)
