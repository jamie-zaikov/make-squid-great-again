#!/usr/bin/env python3
"""V4 -- Marker discipline lints (`design.md` §6, V4 row). One rule per check.

Obligation
    Rules (a)-(k), each reported separately with its own count:
      (a) every `[INFERENCE]` is accompanied by a literal `basis:` clause
      (b) no `SHALL` outside a quoted sibling-requirement identifier reference
      (c) remediation vocabulary only inside a `NON-NORMATIVE` fence
      (d) at most one quarantine block per artifact, and it is the last section
      (e) `owner=` is one of the two permitted owners
      (f) no unified-diff *signature*
      (g) no required claim delegated to a recon report (NFR-9.1), plus a census
          of references outside the canonical contexts
      (h) one `_Provenance:` line per `##` heading, the quarantine block excepted
      (i) every heading in a fluidics artifact carries target attribution  [ADVISORY]
      (j) platform-conditional rows carry `[MEASURED]` or `[DERIVED …]`
      (k1) each of design.md §2.14's 36 mandatory sites carries a well-formed
           `[PREDICATE-COMPLETE …]` -- counted POSITIVELY, BY SITE, 37 instances
      (k2) no unqualified completeness word in claim position
      plus a numeric-literal-without-`[COUNT …]` heuristic              [ADVISORY]

Discharges
    NFR-1.1, NFR-2, NFR-2.1, NFR-2.2, NFR-3, NFR-5, NFR-9.1, FR-14.3, FR-21.2,
    FR-23.3, and the §2.14 completeness-qualifier discipline.

ADVISORY RULES IN THIS SCRIPT -- exactly two
    (i) target-scope attribution, and the numeric-literal heuristic. Both require
    human adjudication and are never auto-failed. Rule (k) is NOT advisory. The
    other two advisory rules of the check set live in V9: (d)'s imperative half
    and (f)'s entropy hit -- four across the harness, as `design.md` §6 states.

Token scope (`design.md` §6)
    Every token-extracting or token-counting rule here skips fenced specimens and
    the notation-definition region `map-00 §1.4`. (k1) needs no exclusion at all:
    counting positively by site puts specimens out of scope by construction.

Check-design rule applied to this check
    Could a *correct* artifact fail?
    - (g) as "flag any `recon-` outside two contexts" fails three kinds of correct
      content: an errata `Report` cell must name the wrong report (NFR-10.1),
      `map-08 §1` must state the source-numbering convention that makes FR-22's 26
      reproducible (§4.2), and an `enum:` predicate names recon sections outright
      (§2.14). So (g) tests NFR-9.1's actual offence -- DELEGATION, a pointer
      phrase whose object is the report -- and the mention census is reported
      beside it as data rather than as a rule.
    - (b) and (c) skip backticked and double-quoted occurrences. `map-00 §1.6`
      must write the word `SHALL` to state the ban, `map-01 §1` quotes a commit
      subject reading `fix(temperature): …`, and `map-07 §3` says "Report, not
      fix". None of the three is a prescription, and all three fail a
      mention-counting predicate.
    - (d)/(e) would fail `map-00 §1.6`, which shows the quarantine block as a
      fenced specimen. Fenced markers are skipped.
    - (h) would fail every artifact if the quarantine block were counted; it is
      exempt by `design.md` §6 and `map-00 §1.6` rule 5.
    - (c) and (k2) have an adjudication path rather than a threshold: a hit is
      resolved by recording one of §2.14's three outcomes in
      `checks/lint-adjudications.tsv` (rule TAB artifact TAB line TAB outcome TAB
      reason). Absent that file every hit stands as a failure -- waving a hit
      through, or silencing it by deleting the word, is forbidden.
    - (k1) allocates tokens to sites in two passes and never lets one token
      discharge two sites; see the rule body.

Read-only. Opens files for reading; runs no external command.
Exit: 0 all pass, 1 at least one failure, 3 could not run.
"""

from __future__ import annotations

import re
import sys

import _common as C

CHECK = "V4 Marker discipline (lints) -- checks/v4_lint.py"

ADVISORY_RULES = (
    "(i) target-scope attribution -- principal adjudication target is PROSE "
    "ATTRIBUTION: a sentence that names a generation in words passes both the "
    "banned-synonym list and a brace-token grep, so no regex settles it",
    "numeric-literal-without-[COUNT …] heuristic",
)

# ---------------------------------------------------------------------------
# design.md §2.14's mandatory-site table (36 sites, 37 token instances).
# Transcribed, not derived: it is a fixed authored list, and §2.14 is its only
# authority. (artifact stem, section, expected forms)
#   "cmd"  -> predicate= holds a whitelisted read-only command
#   "enum" -> predicate= begins `enum:`
# ---------------------------------------------------------------------------
MANDATORY_SITES = [
    ("map-02", "1.3", ["cmd"]),
    ("map-02", "2.4", ["cmd"]),
    ("map-02", "3.4", ["cmd"]),
    ("map-02", "4.1", ["cmd"]),
    ("map-02", "4.2", ["cmd"]),
    ("map-02", "4.3", ["cmd"]),
    ("map-03", "1.1", ["cmd"]),
    ("map-03", "1.3", ["cmd"]),
    ("map-03", "2.1", ["cmd"]),
    ("map-03", "2.2", ["cmd"]),
    ("map-03", "2.3", ["cmd"]),
    ("map-04", "1.1", ["cmd"]),
    ("map-04", "3", ["cmd"]),
    ("map-04", "5.1", ["enum", "cmd"]),   # the only site carrying two tokens
    ("map-04", "5.2", ["enum"]),
    ("map-05", "1.1", ["cmd"]),
    ("map-05", "1.2", ["cmd"]),
    ("map-05", "1.3", ["cmd"]),
    ("map-05", "2.1", ["cmd"]),
    ("map-05", "2.2", ["cmd"]),
    ("map-05", "3.1", ["cmd"]),
    ("map-05", "3.2", ["cmd"]),
    ("map-05", "3.3", ["cmd"]),
    ("map-05", "3.5", ["cmd"]),
    ("map-05", "4", ["cmd"]),
    ("map-05", "4.2", ["cmd"]),
    ("map-05", "5.2", ["cmd"]),
    ("map-05", "6.1", ["cmd"]),
    ("map-05", "6.4", ["cmd"]),
    ("map-06", "1.1", ["enum"]),
    ("map-06", "1.2", ["cmd"]),
    ("map-06", "2.1", ["enum"]),
    ("map-06", "2.2", ["cmd"]),
    ("map-06", "2.3", ["cmd"]),
    ("map-08", "1", ["enum"]),
    ("map-09", "2", ["cmd"]),
]

# design.md §2.14's no-completeness-claim list -- the (k2) allowlist. A section
# named here (or any of its ancestors) makes no population-completeness claim, so
# a completeness word inside it is not an unqualified claim.
# Each entry carries the authority for its exemption.
K2_ALLOWLIST = [
    ("map-00", "1", "§1.4.5: the conventions layer's quantifiers range over a fixed authored population"),
    ("map-00", "3", "map-00 §3's adjudication note: quantifiers over the fixed convention set"),
    ("map-00", "4", "map-00 §4.3's adjudication note: three namespaces / two vocabularies are fixed, not discovered"),
    ("map-01", "2", "§2.14: five incompatibility points are named by the requirement"),
    ("map-01", "3", "§2.14: four verification points are named by the requirement"),
    ("map-01", "4.1", "§2.14: three named measures, each already carrying [COUNT …]"),
    ("map-02", "1.1", "§2.14 (added during authoring): per-subject anchored statement, no discovered population"),
    ("map-02", "1.2", "§2.14 (added during authoring): per-subject anchored statement"),
    ("map-02", "1.4", "§2.14: FR-5.1's properties are named-but-open, obligation is per row"),
    ("map-02", "1.5", "§2.14: FR-5.2's population is fixed by authoring"),
    ("map-02", "2.1", "§2.14: two valve classes named by the requirement"),
    ("map-02", "2.2", "§2.14: two valve classes named by the requirement"),
    ("map-02", "2.3", "§2.14: two valve classes named by the requirement"),
    ("map-02", "3.1", "§2.14: four actuation subsystems named by the requirement"),
    ("map-02", "3.2", "§2.14: FR-7.1's three unit systems are named by the requirement"),
    ("map-02", "3.3", "§2.14 (added during authoring): per-subject, firmware closed-loop controllers"),
    ("map-02", "3.5", "§2.14: FR-7.3's verification names three subjects"),
    ("map-02", "4.4", "§2.14: completeness inherited from §4.1's token"),
    ("map-02", "4.5", "§2.14: FR-8.4 makes no population claim"),
    ("map-04", "4", "§2.14: FR-19.3 makes no population claim"),
    ("map-05", "2.1", "§2.14: the seven main-log attributes are a listed population (the single-main-log claim at this site is a mandatory site and carries its own token)"),
    ("map-05", "3.4", "§2.14: FR-13.2 is explicitly 'including but not limited to'"),
    ("map-05", "6.3", "§2.14: FR-16.1 makes no population claim"),
    ("map-07", "2", "§2.14: FR-21's population is the defects encountered; the register asserts no completeness"),
    ("map-08", "2", "§2.14: errata are opened as found"),
    ("map-09", "1", "§2.14: four OI-LOG-* rows"),
]

COMPLETENESS_WORDS = (
    r"\bcomplete\b", r"\bcompleteness\b", r"\bexhaustive\b", r"\bevery\b",
    r"\ball\b", r"the exact set", r"only callers", r"\bsole\b",
)
COMPLETENESS_RE = re.compile("|".join(COMPLETENESS_WORDS), re.I)
QUALIFIER_RE = re.compile(r"\[(PREDICATE-COMPLETE|ABSENT|COUNT)\b")

REMEDIATION_RE = re.compile(r"\bshould\b|\brecommend\w*\b|\bfix\b|\badd a\b|\bmust be changed\b", re.I)
SHALL_RE = re.compile(r"\bSHALL\b")
SIBLING_CITE_RE = re.compile(r"requirements\.md|\bOI-LOG-\d{3}\b|\b[A-Z]{2,}-[A-Z]{2,}-\d{3}\b")
DIFF_HUNK_RE = re.compile(r"^@@ .* @@")
FLUIDICS_ARTIFACTS = ("map-01", "map-02", "map-03", "map-04", "map-06")
TARGET_TOKEN_RE = re.compile(r"\{(PINNED|SF@HEAD|BOTH|SQUID-SIDE)\}")  # pragma: allowlist secret
SCOPE_LINE_RE = re.compile(r"\*\*Target scope:\s*(PINNED|SF@HEAD|BOTH|SQUID-SIDE)\.?\*\*")
PROSE_ATTRIBUTION_RE = re.compile(
    r"\bone generation\b|\bthe other generation\b|\bin either generation\b|"
    r"\beither tree\b|\bthe other tree\b|\bboth trees\b|\bthe tree that\b|"
    r"\bthe old tree\b|\bthe new tree\b|\bthe sibling tree\b|\bthe pin\b",
    re.I)
NUMBER_RE = re.compile(r"(?<![\w.:§-])(\d{1,6})(?![\w.:%-])")
BLOCK_BEGIN = "<!-- NON-NORMATIVE:BEGIN"
BLOCK_END = "<!-- NON-NORMATIVE:END"
LEDGER = C.CHECKS_DIR / "lint-adjudications.tsv"

# Pointer phrases that turn a reference into a DELEGATION, which is what NFR-9.1
# actually forbids: "see `recon-fluidics.md` §2.3 for the valve path". Naming the
# source of a stated claim is attribution and is required elsewhere (NFR-10.1's
# errata rows, §4.2's source-numbering convention), so a bare mention is not the
# offence and a predicate keyed on mention fails a correct register.
DELEGATION_RE = re.compile(
    r"\b(see|refer to|as described in|as noted in|as recorded in|described in|"
    r"documented in|listed in|given in|for details|for the full)\b", re.I)

# Contexts in which a recon reference is permitted content rather than a lint hit.
RECON_COLUMNS = ("source", "source item", "source section", "report", "source key")


def code_spans(line):
    """Character ranges covered by inline code spans."""
    out = []
    i = 0
    while i < len(line):
        if line[i] == "`":
            j = i
            while j < len(line) and line[j] == "`":
                j += 1
            run = j - i
            close = line.find("`" * run, j)
            if close == -1:
                break
            out.append((i, close + run))
            i = close + run
            continue
        i += 1
    return out


def in_code_span(line, pos):
    return any(a <= pos < b for a, b in code_spans(line))


def in_quoted_span(line, pos):
    """True when `pos` sits inside a double-quoted run -- a quoted source comment."""
    quotes = [m.start() for m in re.finditer(r'["\u201c\u201d]', line)]
    before = sum(1 for q in quotes if q < pos)
    return before % 2 == 1


def token_masked_line(a, lineno, line):
    """The line with any notation-token text that covers it removed.

    A `predicate=` or `scope=` field naming a recon section is mandated content --
    NFR-1.3 requires the unknowns baseline to be re-derived by a stated predicate,
    and §2.14's `enum:` form names evidence-base sections outright -- so those
    characters are not a free-prose reference.
    """
    out = line
    for t in a.tokens:
        if not (t.line <= lineno <= t.end_line):
            continue
        parts = t.raw.split("\n")
        idx = lineno - t.line
        if 0 <= idx < len(parts) and parts[idx]:
            out = out.replace(parts[idx], " ")
    return out


def in_quarantine(a):
    """(start, end) line range of the artifact's unfenced quarantine block, or None."""
    start = end = None
    for i, line in enumerate(a.lines):
        if a.fenced[i]:
            continue
        if BLOCK_BEGIN in line and start is None:
            start = i + 1
        elif BLOCK_END in line:
            end = i + 1
    if start is None:
        return None
    return start, (end or len(a.lines))


def quarantine_heading(a, block):
    if block is None:
        return None
    for h in a.headings:
        if h.line >= block[0] and h.level == 2:
            return h
    return None


def load_ledger():
    """{(rule, artifact, line): reason} for hits adjudicated and recorded.

    Format, tab-separated: rule<TAB>artifact<TAB>line<TAB>outcome<TAB>reason.
    Consulted by (c) and (k2), the two non-advisory rules whose hits `design.md`
    §2.14 resolves by adjudication rather than by a threshold. A missing file means
    nothing has been adjudicated, and every hit stands as a failure -- waving a hit
    through, or silencing it by deleting the word, is forbidden.
    """
    out = {}
    if not LEDGER.exists():
        return out
    for raw in LEDGER.read_text(encoding="utf-8").split("\n"):
        if not raw.strip() or raw.lstrip().startswith("#"):
            continue
        parts = [p.strip() for p in raw.split("\t")]
        if len(parts) < 4:
            continue
        try:
            out[(parts[0], parts[1], int(parts[2]))] = " / ".join(parts[3:])
        except ValueError:
            continue
    return out


def main():
    arts = C.artifacts()
    if not arts:
        C.die_unrunnable(CHECK, f"no {C.ARTIFACT_GLOB} found under {C.SPEC_MEMORY}")

    rep = C.Report(
        CHECK,
        "the notation, attribution and non-prescriptiveness disciplines hold across "
        "the whole set, one rule at a time with its own count",
        limitations=[
            "Rules (c), (i), (k2) and the numeric heuristic test text, not intent. "
            "(c) and (k2) are non-advisory and carry an exclusion set / an "
            "adjudication ledger respectively; (i) and the numeric heuristic are "
            "advisory and are never auto-failed.",
            "(k1) proves a well-formed token sits in the section. Whether its "
            "predicate actually establishes the population is V3's (command form) "
            "or V5's (enum form) job.",
        ],
        advisory_rules=ADVISORY_RULES,
    )

    ledger = load_ledger()
    adjudicated_c = []
    blocks = {a.stem: in_quarantine(a) for a in arts}

    def outside_block(a, lineno):
        b = blocks[a.stem]
        return not (b and b[0] <= lineno <= b[1])

    # -- (a) INFERENCE needs basis: -------------------------------------
    bad, n = [], 0
    for a in arts:
        for t in a.instances("INFERENCE"):
            n += 1
            if "basis:" not in a.unit_text(t.line) and "basis:" not in a.paragraph_text(t.line):
                bad.append(f"{a.name}:{t.line} [INFERENCE] with no `basis:` in its claim unit")
    rep.add("(a) inference-has-basis", C.PASS if not bad else C.FAIL,
            f"{n} [INFERENCE] instance(s), all with a `basis:` clause" if not bad
            else f"{len(bad)} of {n} without `basis:`", details=bad[:20], count=n)

    # -- (b) SHALL ------------------------------------------------------
    bad, n, mentions = [], 0, 0
    for a in arts:
        for lineno, line in a.visible_lines(skip_fences=True, skip_region=False):
            for m in SHALL_RE.finditer(line):
                n += 1
                # A backticked `SHALL` is a MENTION of the banned word, which the
                # conventions layer must write down to state the ban at all
                # (map-00 §1.6 rule 3). map-00 §1.4 draws the same use/mention line
                # for payload-less token families.
                if in_code_span(line, m.start()):
                    mentions += 1
                    continue
                if not SIBLING_CITE_RE.search(a.paragraph_text(lineno)):
                    bad.append(f"{a.name}:{lineno} {line.strip()[:110]}")
    rep.add("(b) no-unquoted-SHALL", C.PASS if not bad else C.FAIL,
            f"{n} `SHALL` occurrence(s): {mentions} backticked mention(s), the rest "
            f"inside a quoted sibling-requirement reference" if not bad
            else f"{len(bad)} of {n} in prescriptive position",
            details=bad[:20], count=n)

    # -- (c) remediation vocabulary -------------------------------------
    # Mentions excluded, each for a stated reason: a backticked commit subject or
    # source comment is quoted data (map-01 §1's `fix(temperature): …` row); a
    # double-quoted run is a quoted code comment (map-02 §4.2's "should only be
    # enabled"); and a negated form is a disclaimer, not a proposal (map-07 §3's
    # "Report, not fix"). None of the three is this feature recommending anything.
    bad, n, mentions = [], 0, 0
    for a in arts:
        for lineno, line in a.visible_lines(skip_fences=True, skip_region=False):
            for m in REMEDIATION_RE.finditer(line):
                n += 1
                if not outside_block(a, lineno):
                    continue
                if in_code_span(line, m.start()) or in_quoted_span(line, m.start()):
                    mentions += 1
                    continue
                before = line[max(0, m.start() - 12):m.start()].lower()
                if re.search(r"\b(not|never|no)\s*$", before):
                    mentions += 1
                    continue
                para = a.paragraph_text(lineno)
                if SIBLING_CITE_RE.search(para) or line.lstrip().startswith(">"):
                    continue  # quoting a sibling requirement, not prescribing
                if ("(c)", a.name, lineno) in ledger:
                    adjudicated_c.append(f"{a.name}:{lineno} {ledger[('(c)', a.name, lineno)]}")
                    continue
                bad.append(f"{a.name}:{lineno} {m.group(0)!r} in {line.strip()[:100]}")
    rep.add("(c) remediation-vocabulary-quarantined", C.PASS if not bad else C.FAIL,
            f"{n} occurrence(s): {mentions} quoted/negated mention(s), "
            f"{len(adjudicated_c)} recorded in {LEDGER.name}, the rest inside a "
            f"NON-NORMATIVE block or a quoted sibling requirement" if not bad
            else f"{len(bad)} of {n} unadjudicated and in prescriptive position "
                 f"(record an adjudication in {LEDGER.name} or repair the line)",
            details=bad[:30], count=n)

    # -- (d) at most one block, and it is last --------------------------
    bad = []
    for a in arts:
        opens = sum(1 for i, l in enumerate(a.lines) if BLOCK_BEGIN in l and not a.fenced[i])
        if opens > 1:
            bad.append(f"{a.name}: {opens} unfenced NON-NORMATIVE blocks, at most one permitted")
        b = blocks[a.stem]
        if b is None:
            continue
        later = [h for h in a.headings if h.level == 2 and h.line > b[1]]
        if later:
            bad.append(f"{a.name}: `##` heading(s) after the block ends: "
                       f"{[f'§{h.number}@{h.line}' for h in later]}")
        h = quarantine_heading(a, b)
        if h is None:
            bad.append(f"{a.name}: the block carries no `##` heading of its own")
    n_blocks = sum(1 for v in blocks.values() if v)
    rep.add("(d) one-block-and-last", C.PASS if not bad else C.FAIL,
            f"{n_blocks} artifact(s) carry a quarantine block; each is the last section"
            if not bad else "; ".join(bad), details=bad[:10], count=n_blocks)

    # -- (e) owner= vocabulary ------------------------------------------
    bad, n = [], 0
    for a in arts:
        for i, line in enumerate(a.lines):
            if a.fenced[i] or BLOCK_BEGIN not in line:
                continue
            n += 1
            m = re.search(r"owner=([A-Za-z0-9._-]+)", line)
            if not m:
                bad.append(f"{a.name}:{i + 1} block marker with no `owner=`")
            elif m.group(1) not in ("operational-integrity", "deferred-fluidics-remediation"):
                bad.append(f"{a.name}:{i + 1} owner={m.group(1)}")
    rep.add("(e) owner-vocabulary", C.PASS if not bad else C.FAIL,
            f"{n} block marker(s), every `owner=` in the permitted pair" if not bad
            else "; ".join(bad), details=bad[:10], count=n)

    # -- (f) diff-hunk signature ---------------------------------------
    bad = []
    for a in arts:
        for i, line in enumerate(a.lines):
            if DIFF_HUNK_RE.match(line):
                bad.append(f"{a.name}:{i + 1} `@@ … @@` hunk header")
            if line.startswith("--- ") and i + 1 < len(a.lines) and a.lines[i + 1].startswith("+++ "):
                bad.append(f"{a.name}:{i + 1} `--- `/`+++ ` marker pair")
    rep.add("(f) no-diff-signature", C.PASS if not bad else C.FAIL,
            "no unified-diff signature anywhere in the set (a bare `---` is markdown's "
            "separator and is deliberately not tested)" if not bad else "; ".join(bad),
            details=bad[:10], count=len(bad))

    # -- (g) recon- containment ----------------------------------------
    # The obligation is NFR-9.1's: a recon report may never be the OBJECT of a
    # sentence carrying a required claim. Mention is not the offence -- a correct
    # errata row must name which report is wrong (NFR-10.1), map-08 §1 must state
    # the source-numbering convention that makes FR-22's 26 reproducible (§4.2),
    # and an `enum:` predicate names evidence-base sections outright (§2.14). A
    # predicate keyed on mention fails all three. So (g) tests DELEGATION, and the
    # mention census is reported beside it as data, not as a rule.
    bad, n, census = [], 0, []
    for a in arts:
        for lineno, line in a.visible_lines(skip_fences=True, skip_region=False):
            if "recon-" not in line:
                continue
            n += 1
            permitted = None
            if line.lstrip().startswith("_Provenance:") or "_Provenance:" in line:
                permitted = "provenance line"
            elif "recon-" not in token_masked_line(a, lineno, line):
                permitted = "inside a predicate=/scope= field"
            else:
                s_, _ = a.paragraph(lineno)
                if a.lines[s_ - 1].startswith("_Provenance:"):
                    permitted = "provenance line (continuation)"
            if permitted is None:
                t = a.enclosing_table(lineno)
                if t is not None:
                    cols = [C.normalise_column(c) for c in t.columns]
                    cells = C.split_row(line)
                    for i, cell in enumerate(cells):
                        if "recon-" in cell and i < len(cols) and cols[i] in RECON_COLUMNS:
                            permitted = f"register `{t.columns[i]}` column"
                            break
            if permitted is not None:
                continue
            census.append(f"{a.name}:{lineno} {line.strip()[:100]}")
            m = DELEGATION_RE.search(line)
            if m and m.start() < line.find("recon-"):
                bad.append(f"{a.name}:{lineno} delegating phrase {m.group(0)!r} before "
                           f"the reference: {line.strip()[:100]}")
    rep.add("(g) no-delegation-to-the-evidence-base", C.PASS if not bad else C.FAIL,
            f"{n} line(s) name a recon report; none delegates a required claim to it"
            if not bad else f"{len(bad)} delegating reference(s)",
            details=bad[:20], count=n)
    rep.add("(g) recon-mention-census", C.PASS,
            f"{len(census)} of {n} recon references sit outside the canonical "
            f"contexts (`_Provenance:` line, register source column, token field). "
            f"A census for the record, not a rule: §2.12 asks the lint to flag "
            f"them, while §4.2 and NFR-10.1 require some of them to exist",
            details=census[:25], count=len(census))

    # -- (h) one provenance line per ## heading ------------------------
    bad = []
    for a in arts:
        b = blocks[a.stem]
        qh = quarantine_heading(a, b)
        tops = [h for h in a.headings if h.level == 2 and (qh is None or h.line != qh.line)]
        prov = [i + 1 for i, l in enumerate(a.lines)
                if l.startswith("_Provenance:") and not a.fenced[i]]
        if len(tops) != len(prov):
            bad.append(f"{a.name}: {len(tops)} `##` section(s) (quarantine block excepted) "
                       f"but {len(prov)} `_Provenance:` line(s)")
        # one per section, in order
        for h in tops:
            nxt = min([x.line for x in a.headings if x.level == 2 and x.line > h.line]
                      + [len(a.lines) + 1])
            hits = [p for p in prov if h.line < p < nxt]
            if len(hits) != 1:
                bad.append(f"{a.name} §{h.number}: {len(hits)} provenance line(s), one required")
    rep.add("(h) provenance-per-section", C.PASS if not bad else C.FAIL,
            "every `##` section carries exactly one `_Provenance:` line, the "
            "quarantine block excepted" if not bad else f"{len(bad)} problem(s)",
            details=bad[:20], count=len(bad))

    # -- (i) target attribution -- ADVISORY -----------------------------
    advisories, prose_hits = [], []
    for a in arts:
        if a.stem not in FLUIDICS_ARTIFACTS:
            continue
        for h in a.headings:
            win = a.section_window(h.number)
            if win is None:
                continue
            start, end = win
            body = a.lines[start:end]
            scoped = any(SCOPE_LINE_RE.search(l) for l in body[:6])
            if scoped:
                continue
            unattributed = 0
            for off, line in enumerate(body):
                lineno = start + off + 1
                if a.fenced[lineno - 1] or not line.strip():
                    continue
                if line.lstrip().startswith(("|", "#", "_Provenance:", "<!--")):
                    continue
                if not TARGET_TOKEN_RE.search(line):
                    unattributed += 1
            if unattributed:
                advisories.append(f"{a.name} §{h.number} (L{start}): no `**Target scope:**` "
                                  f"line and {unattributed} claim line(s) carry no "
                                  f"{{TARGET}} token")
        for lineno, line in a.visible_lines(skip_fences=True, skip_region=False):
            m = PROSE_ATTRIBUTION_RE.search(line)
            if m:
                prose_hits.append(f"{a.name}:{lineno} {m.group(0)!r} in {line.strip()[:100]}")
    rep.add("(i) target-attribution", C.ADVISORY,
            f"{len(advisories)} section(s) in the five fluidics artifacts lack a scope "
            f"line and carry unattributed claim lines -- human adjudication",
            details=advisories[:25], count=len(advisories))
    rep.add("(i) prose-attribution", C.ADVISORY,
            f"{len(prose_hits)} candidate prose attribution(s) -- rule (i)'s principal "
            f"target, invisible to every other mechanical rule",
            details=prose_hits[:25], count=len(prose_hits))

    # -- (j) platform-conditional rows ---------------------------------
    bad, n = [], 0
    for a in arts:
        for t in a.tables:
            cols = [C.normalise_column(c) for c in t.columns]
            if "platform" not in cols:
                continue
            pi = cols.index("platform")
            for lineno, cells in zip(t.row_lines, t.rows):
                if pi >= len(cells):
                    continue
                val = C.cell_value(cells[pi])
                if val in ("", "all") or C.is_dash(val):
                    continue
                n += 1
                row = a.lines[lineno - 1]
                if "[MEASURED]" not in row and "[DERIVED" not in row:
                    bad.append(f"{a.name}:{lineno} Platform={val!r} without "
                               f"[MEASURED] or [DERIVED …]")
    rep.add("(j) platform-rows-labelled", C.PASS if not bad else C.FAIL,
            f"{n} platform-conditional row(s), each carrying [MEASURED] or [DERIVED …]"
            if not bad else f"{len(bad)} of {n} unlabelled", details=bad[:20], count=n)

    # -- (k1) mandatory-site coverage, counted positively by site -------
    # Two-pass allocation. A site is satisfied first from its OWN section window
    # (subsections excluded), so that §4.2's token cannot silently discharge §4's
    # site. Only then may an unsatisfied site claim an as-yet-unclaimed token from
    # its subtree -- which is how `map-09 §2` is satisfied by the token under the
    # sub-heading that introduces the triage table, exactly as §2.14's placement
    # rule ("immediately below the heading or table caption that introduces the
    # enumeration") describes. No token can serve two sites.
    bad, placement, sites_ok, instances, notes = [], [], 0, 0, []
    claimed = set()
    resolved = {}

    def wellformed(a, lo, hi):
        return [t for t in a.tokens
                if t.family == "PREDICATE-COMPLETE" and lo <= t.line <= hi
                and not t.fenced and not t.in_region]

    for pass_no in (1, 2):
        for stem, section, forms in MANDATORY_SITES:
            key = (stem, section)
            if key in resolved:
                continue
            a = C.artifact_by_stem(stem)
            if a is None:
                if pass_no == 2:
                    bad.append(f"{stem} §{section}: artifact absent")
                continue
            win = a.section_window(section) if pass_no == 1 else a.section_subtree(section)
            if win is None:
                if pass_no == 2:
                    bad.append(f"{stem} §{section}: section does not exist")
                continue
            start, end = win
            found = [t for t in wellformed(a, start, end)
                     if (a.name, t.line) not in claimed]
            malformed = [t for t in found if t.elided]
            good = [t for t in found if not t.elided]
            if malformed and pass_no == 2:
                bad.append(f"{stem} §{section}: {len(malformed)} token(s) with an "
                           f"elided payload at a mandatory site (a malformed instance, "
                           f"never a skipped mention) at line(s) "
                           f"{[t.line for t in malformed]}")
            if len(good) < len(forms):
                if pass_no == 2:
                    bad.append(f"{stem} §{section}: {len(good)} well-formed, unclaimed "
                               f"token(s), {len(forms)} expected ({'+'.join(forms)})")
                continue
            if len(good) > len(forms) and pass_no == 1:
                bad.append(f"{stem} §{section}: {len(good)} tokens in the section's own "
                           f"body, {len(forms)} expected -- an extra token here is "
                           f"routed to §2.14's three-outcome adjudication "
                           f"(lines {[t.line for t in good]})")
                good = good[:len(forms)]
            good = good[:len(forms)]
            got = sorted("enum" if (t.fields.get("predicate") or "").strip("`").startswith("enum:")
                         else "cmd" for t in good)
            if got != sorted(forms):
                if pass_no == 2:
                    bad.append(f"{stem} §{section}: predicate forms {got}, "
                               f"expected {sorted(forms)}")
                continue
            resolved[key] = good
            sites_ok += 1
            instances += len(good)
            for t in good:
                claimed.add((a.name, t.line))
            if pass_no == 2:
                sec = a.section_of(good[0].line)
                notes.append(f"{stem} §{section}: satisfied by the token at "
                             f"§{sec.number if sec else '?'}:{good[0].line} "
                             f"(introducing sub-heading, allocated on the second pass)")
            for t in good:
                if t.line - start > 12:
                    placement.append(f"{stem} §{section}: token at line {t.line}, "
                                     f"{t.line - start} lines below the heading")

    # every well-formed instance outside a listed site is an unadjudicated hit
    stray = []
    for a in arts:
        for t in a.tokens:
            if t.family != "PREDICATE-COMPLETE" or t.fenced or t.in_region or t.elided:
                continue
            if (a.name, t.line) not in claimed:
                sec = a.section_of(t.line)
                stray.append(f"{a.name}:{t.line} §{sec.number if sec else '?'} "
                             f"is not a site of §2.14's mandatory table -- routed to "
                             f"its three-outcome adjudication")
    rep.add("(k1) mandatory-site-coverage",
            C.PASS if (not bad and sites_ok == 36 and instances == 37) else C.FAIL,
            f"{sites_ok}/36 sites carry a well-formed token; {instances}/37 instances"
            if not bad else f"{sites_ok}/36 sites, {instances}/37 instances, "
                            f"{len(bad)} defect(s)",
            details=bad[:25] + notes + [f"placement note: {p}" for p in placement[:10]],
            count=instances)
    rep.add("(k1) no-stray-token", C.PASS if not stray else C.FAIL,
            "every well-formed [PREDICATE-COMPLETE …] instance sits at a listed site"
            if not stray else f"{len(stray)} instance(s) outside the 36 listed sites",
            details=stray[:20], count=len(stray))

    # -- (k2) no unqualified completeness word --------------------------
    hits, adjudicated = [], 0
    for a in arts:
        table_body = set()
        for t in a.tables:
            table_body.add(t.header_line)
            table_body.add(t.header_line + 1)
            table_body.update(t.row_lines)
        for lineno, line in a.visible_lines(skip_fences=True, skip_region=True):
            if lineno in table_body:
                continue  # design.md §6: the rule is over claim sentences and captions
            if line.lstrip().startswith(("#", "<!--", "_Provenance:")):
                continue
            m = COMPLETENESS_RE.search(line)
            if not m:
                continue
            chain = a.section_chain(lineno)
            if any((a.stem, s) in [(x, y) for x, y, _ in K2_ALLOWLIST] for s in chain):
                continue
            # Qualified when a populated qualifier token sits in the same claim unit
            # or at the head of the section -- §2.14's placement rule puts a site's
            # token immediately below the heading or caption it qualifies.
            unit = a.unit_text(lineno)
            qualified = bool(QUALIFIER_RE.search(unit))
            # A hit in the body of a §2.14 MANDATORY SITE whose well-formed token
            # (k1) resolved is qualified by that token, wherever in the section it
            # sits. §2.14's placement rule puts the token below the heading OR
            # below the table caption it introduces, so at a site whose caption
            # follows a paragraph of prose -- `map-05 §4`, `map-05 §6.1` -- the
            # token legitimately sits below the claim sentence rather than above
            # it, and the proximity windows below cannot see it. Without this the
            # rule fails a CORRECT artifact at a site its own sibling rule has
            # just proved compliant, which is the shape design.md §6's
            # check-design rule forbids; widening a window would not repair it.
            # Deliberately the section's OWN number, not its ancestors: a
            # subsection making a different completeness claim must still be
            # adjudicated, as §2.14's `map-02 §4.4` entry is.
            if not qualified:
                own = a.section_of(lineno)
                if own is not None and (a.stem, own.number) in resolved:
                    continue
            if not qualified:
                h = a.section_of(lineno)
                if h is not None:
                    head = "\n".join(a.lines[h.line - 1: h.line + 6])
                    qualified = bool(QUALIFIER_RE.search(head))
            if not qualified:
                # a caption's token may sit just below the line itself
                near = "\n".join(a.lines[max(0, lineno - 4): lineno + 3])
                qualified = bool(QUALIFIER_RE.search(near))
            if qualified:
                continue
            if ("(k2)", a.name, lineno) in ledger:
                adjudicated += 1
                continue
            sec = a.section_of(lineno)
            hits.append(f"{a.name}:{lineno} §{sec.number if sec else '?'} "
                        f"{m.group(0)!r} in {line.strip()[:100]}")
    rep.add("(k2) no-unqualified-completeness-word", C.PASS if not hits else C.FAIL,
            f"no unadjudicated completeness word in claim position "
            f"({adjudicated} previously adjudicated in {LEDGER.name})" if not hits
            else f"{len(hits)} unadjudicated hit(s); each must be resolved as exactly "
                 f"one of §2.14's three outcomes and recorded in {LEDGER.name} "
                 f"(TSV: rule<TAB>artifact<TAB>line<TAB>outcome<TAB>reason)",
            details=hits[:40] + (["... truncated"] if len(hits) > 40 else []),
            count=len(hits))

    # -- numeric literal heuristic -- ADVISORY --------------------------
    numeric = []
    for a in arts:
        table_body = set()
        for t in a.tables:
            table_body.update(t.row_lines)
            table_body.add(t.header_line)
        for lineno, line in a.visible_lines(skip_fences=True, skip_region=True):
            if lineno in table_body or line.lstrip().startswith(("#", "<!--", "_Provenance:")):
                continue
            if "[COUNT" in a.unit_text(lineno):
                continue
            masked = re.sub(r"`[^`]*`", " ", line)          # anchors and code spans
            masked = re.sub(r"\[[^\]]*\]", " ", masked)      # bracket tokens
            masked = re.sub(r"§[\d.]+", " ", masked)          # section references
            masked = re.sub(r"FLA-[FUE]-\d+", " ", masked)
            masked = re.sub(r"OI-LOG-\d+|(?:DF|ER|FS)-\d+", " ", masked)
            for m in NUMBER_RE.finditer(masked):
                if int(m.group(1)) >= 2:
                    numeric.append(f"{a.name}:{lineno} {m.group(1)} in {line.strip()[:90]}")
                    break
    rep.add("numeric-literal-heuristic", C.ADVISORY,
            f"{len(numeric)} claim line(s) carry a bare numeral >= 2 with no [COUNT …] "
            f"in the claim unit -- human adjudication", details=numeric[:25],
            count=len(numeric))

    rep.finish()


if __name__ == "__main__":
    sys.exit(main())
