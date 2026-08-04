#!/usr/bin/env python3
"""V8 -- Internal consistency, scripted half (`design.md` §6, V8 row).

Obligation
    Build a repeated-fact table -- the same quantitative fact asserted in more than
    one artifact -- and assert the values are identical. The manual half is one
    adversarial read pass over the assembled set (Task 14).

Discharges
    NFR-10, and the honesty of FR-4's counts.

What "the same fact" means here, and why
    A fact is identified by its DERIVATION, not by its number. Two `[COUNT …]`
    tokens assert the same fact exactly when they carry the same `predicate=` over
    the same `scope=`; then `n=` must agree. Grouping by the numeral instead would
    equate every unrelated 12 in the set, and grouping by prose would equate
    nothing. Four families of repeated fact are checked:
      (1) `[COUNT …]` agreement by (predicate, scope)
      (2) register row counts claimed in `map-00 §4.1` against the registers
      (3) revision SHAs: every abbreviation is a prefix of exactly one full SHA in
          the set, and each label binds one SHA
      (4) `[ABSENT …]` agreement: the same predicate+scope asserted absent in one
          place and non-absent in another is a contradiction
    A fifth family -- "the anchor cited for a given named claim" -- is NOT scripted:
    identifying "the same named claim" across two artifacts is a semantic judgement
    and is the manual half's business. It is reported MANUAL, never passed.

    Where a conflict is found INSIDE the evidence base it becomes an `FLA-E-###`
    (`wrong` or `internal-conflict`) plus, for `internal-conflict`, an `FLA-F-###`.
    It is never resolved by preferring one report (NFR-10).

Check-design rule applied to this check
    Could a *correct* deliverable fail?
    - Two tokens may state the same predicate over different scopes and disagree
      legitimately (a per-tree count). Grouping includes the scope, so they are
      different facts.
    - A sum over a per-file table carries its token on the total row (§2.3), and
      the addends carry their own tokens with their own scopes, so a sum does not
      collide with its parts.
    - Whitespace and backtick noise inside a predicate is normalised before
      grouping, so two spellings of one command are one fact rather than two.

Read-only. Opens files for reading; runs no external command.
Exit: 0 all pass, 1 at least one failure, 3 could not run.
"""

from __future__ import annotations

import re
import sys

import _common as C

CHECK = "V8 Internal consistency (scripted half) -- checks/v8_facts.py"

REGISTER_CLAIMS = (
    ("FLA-F", "map-07", "2", ["id", "class", "severity"]),
    ("FLA-U", "map-08", "1", ["id", "disposition", "obtainability"]),
    ("FLA-E", "map-08", "2", ["id", "report", "propagation ban"]),
)


def norm(text):
    if text is None:
        return ""
    s = text.strip().strip("`")
    s = re.sub(r"\s+", " ", s)
    return s


def register_rows(stem, section, discriminators, prefix):
    a = C.artifact_by_stem(stem)
    if a is None:
        return None
    win = a.section_subtree(section)
    if win is None:
        return None
    rx = re.compile(rf"^{prefix}-\d{{3}}$")
    for t in a.tables:
        if not (win[0] <= t.header_line <= win[1]):
            continue
        cols = [C.normalise_column(c) for c in t.columns]
        if not all(d in cols for d in discriminators):
            continue
        i = cols.index("id")
        return sum(1 for cells in t.rows
                   if i < len(cells) and rx.match(C.cell_value(cells[i])))
    return None


def main():
    arts = C.artifacts()
    if not arts:
        C.die_unrunnable(CHECK, f"no {C.ARTIFACT_GLOB} found under {C.SPEC_MEMORY}")

    rep = C.Report(
        CHECK,
        "a quantitative fact asserted in more than one artifact carries the same "
        "value everywhere",
        limitations=[
            "Facts are identified by (predicate, scope). A fact asserted in prose "
            "with no token is invisible to this check -- which is what V4's numeric "
            "heuristic flags and what the manual read pass exists for.",
            "The 'same anchor for the same named claim' family is a semantic match "
            "and is reported MANUAL, never passed.",
        ],
    )

    # -- (1) [COUNT …] agreement by (predicate, scope) ------------------
    groups = {}
    for a in arts:
        for t in a.instances("COUNT"):
            key = (norm(t.fields.get("predicate")), norm(t.fields.get("scope")))
            n = norm(t.fields.get("n"))
            groups.setdefault(key, []).append((n, a.name, t.line))
    repeated = {k: v for k, v in groups.items() if len(v) > 1}
    conflicts = []
    for (pred, scope), rows in sorted(repeated.items()):
        values = {r[0] for r in rows}
        if len(values) > 1:
            where = ", ".join(f"{r[1]}:{r[2]} n={r[0]}" for r in rows)
            conflicts.append(f"predicate={pred[:70]!r} scope={scope[:40]!r}: {where}")
    cross = sum(1 for v in repeated.values() if len({r[1] for r in v}) > 1)
    rep.add("(1) count-token-agreement", C.PASS if not conflicts else C.FAIL,
            f"{len(groups)} distinct (predicate, scope) fact(s); {len(repeated)} asserted "
            f"more than once ({cross} of them across more than one artifact); every "
            f"repetition agrees" if not conflicts
            else f"{len(conflicts)} fact(s) asserted with conflicting values",
            details=conflicts[:20], count=len(repeated))

    # -- (2) register row counts claimed vs derived ---------------------
    a00 = C.artifact_by_name("map-00-index.md")
    problems, checked = [], 0
    for prefix, stem, section, disc in REGISTER_CLAIMS:
        derived = register_rows(stem, section, disc, prefix)
        if derived is None:
            problems.append(f"{stem} §{section}: register not found, so its claimed "
                            f"row count cannot be re-derived")
            continue
        claimed = None
        if a00 is not None:
            for t in a00.instances("COUNT"):
                pred = norm(t.fields.get("predicate"))
                if prefix in pred:
                    claimed = norm(t.fields.get("n"))
                    where = f"map-00-index.md:{t.line}"
                    break
        if claimed is None:
            problems.append(f"{prefix}: map-00 §4.1 carries no [COUNT …] token for this "
                            f"register, so the claim cannot be cross-checked")
            continue
        checked += 1
        if str(derived) != claimed:
            problems.append(f"{prefix}: map-00 claims n={claimed} ({where}) but "
                            f"{stem} §{section} holds {derived} rows")
    rep.add("(2) register-row-counts", C.PASS if not problems else C.FAIL,
            f"{checked} register row count(s) claimed in map-00 §4.1 match the registers"
            if not problems else f"{len(problems)} problem(s)",
            details=problems[:10], count=checked)

    # -- (3) revision SHAs ----------------------------------------------
    full, abbrev = {}, {}
    for a in arts:
        for lineno, line in a.visible_lines(skip_fences=False, skip_region=False):
            for m in re.finditer(r"\b([0-9a-f]{40})\b", line):
                full.setdefault(m.group(1), []).append(f"{a.name}:{lineno}")
            # An abbreviation must be hex-shaped in context: delimited by
            # non-alphanumerics, and carrying BOTH a digit and an a-f letter. Without
            # both guards a baud rate (`2000000`) and the first seven letters of
            # "feedback" parse as SHA abbreviations, and a correct artifact fails.
            for m in re.finditer(r"(?<![0-9A-Za-z])([0-9a-f]{7,12})(?![0-9A-Za-z])", line):
                tok = m.group(1)
                if not re.search(r"[0-9]", tok) or not re.search(r"[a-f]", tok):
                    continue
                abbrev.setdefault(tok, []).append(f"{a.name}:{lineno}")
    problems = []
    for short, where in sorted(abbrev.items()):
        matches = [f for f in full if f.startswith(short)]
        if len(matches) == 0:
            problems.append(f"abbreviation {short} (first at {where[0]}) is a prefix of no "
                            f"full SHA anywhere in the set")
        elif len(matches) > 1:
            problems.append(f"abbreviation {short} is ambiguous: {matches}")
    recorded = C.recorded_revisions()
    rep.add("(3) sha-consistency", C.PASS if not problems else C.FAIL,
            f"{len(full)} full SHA(s) and {len(abbrev)} abbreviation(s); every "
            f"abbreviation prefixes exactly one full SHA. map-00 §2.1 binds "
            f"parent={recorded.get('parent','?')[:8]}, pinned={recorded.get('pinned','?')[:8]}, "
            f"sf={recorded.get('sf','?')[:8]}" if not problems
            else f"{len(problems)} problem(s)", details=problems[:20], count=len(abbrev))

    # -- (4) absence vs count over the same predicate+scope -------------
    absents = {}
    for a in arts:
        for t in a.instances("ABSENT"):
            key = (norm(t.fields.get("predicate")), norm(t.fields.get("scope")))
            absents.setdefault(key, []).append(f"{a.name}:{t.line}")
    conflicts = []
    for key, where in sorted(absents.items()):
        if key in groups:
            counts = {r[0] for r in groups[key]}
            nonzero = {c for c in counts if c not in ("0", "")}
            if nonzero:
                conflicts.append(f"predicate={key[0][:70]!r} scope={key[1][:40]!r} is "
                                 f"asserted ABSENT at {where[0]} and counted "
                                 f"n={sorted(nonzero)} elsewhere")
    rep.add("(4) absence-vs-count", C.PASS if not conflicts else C.FAIL,
            f"{len(absents)} distinct absence claim(s); none contradicted by a non-zero "
            f"count over the same predicate and scope" if not conflicts
            else f"{len(conflicts)} contradiction(s)", details=conflicts[:20],
            count=len(absents))

    # -- (5) the semantic family ----------------------------------------
    rep.add("(5) same-claim-same-anchor", C.MANUAL,
            "'the anchor cited for a given named claim' cannot be grouped mechanically: "
            "recognising that two artifacts assert the SAME named claim is a semantic "
            "judgement. This family is the adversarial read pass of V8's manual half "
            "(Task 14), and is never a pass here",
            details=[f"repeated-fact table for the read pass: {len(repeated)} "
                     f"(predicate, scope) group(s) asserted more than once, "
                     f"{cross} of them spanning artifacts"])

    rep.finish()


if __name__ == "__main__":
    sys.exit(main())
