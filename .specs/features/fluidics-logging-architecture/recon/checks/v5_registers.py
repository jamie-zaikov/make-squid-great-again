#!/usr/bin/env python3
"""V5 -- Register completeness joins (`design.md` §6, V5 row).

Obligation -- the set-difference computations, each of which is one `enum:`-form
`[PREDICATE-COMPLETE …]` token's population claim made mechanical:
    (1) `map-08 §1` row count >= the RE-DERIVED baseline, and every source-item key
        of the three recon sections appears in `Source`
    (2) every `recon-fluidics-v2.md §9` bullet and `recon-fluidics.md §2.7` item
        appears in `map-06 §2.1`'s `Source item` -- split into (2a) the cited
        indices are dense from 1, non-advisory, and (2b) the cited range matches
        the re-derived top-level item count, MANUAL where the source section's own
        list shape leaves its population unsettled
    (3) every `map-05 §3` row with `In main log = No` carries a `Bypass` present as
        a `Key` in `map-05 §4`, or prefixed `exempt:`
    (3b) every non-dash `Bypass` in `map-06 §1.1` is a `Key` in `map-05 §4`
         -- NOTE: map-06 §1.1's `Bypass` has NO In-main-log conditional (design.md
         :761); only the slug's resolution is joined here
    (4) each of the EIGHT FR-21.1 mandatory classes -- the first eight values of
        §4.1's vocabulary, membership being positional -- appears in `map-07`'s
        `Class`, and in the vocabulary printed in `map-07 §1`
    (5) every `contradicts` row in `map-09` carries a non-empty `FLA-F-###` that
        exists in `map-07`
    (6) every `Kind = internal-conflict` erratum has a companion finding
    (7) every fluidics sink named in the enumerated source sections appears in
        `map-06 §1.1`

Discharges
    FR-13<->FR-14, FR-17, FR-18, FR-21.1, FR-22, FR-23.2, FR-24.2, NFR-6, NFR-10.1.

Check-design rule applied to this check
    Could a *correct* deliverable fail?
    - (1) and (2) do NOT trust `design.md`'s arithmetic. The baselines are
      re-derived at run time by counting the items in the recon sections
      themselves, as NFR-1.3 demands, and the derived figure is printed beside the
      design's 26 so a divergence is visible rather than absorbed.
    - (3) joins on the slug only. Whether the slug should have been there at all is
      the conditional V7 already checks; duplicating it here would double-report
      one defect.
    - (2) cannot join on exact keys the way (1c) does: `recon-fluidics-v2.md §9`
      prints no numbering and holds two top-level list shapes, so what
      "§9 bullet <n>" counts is an authoring convention rather than a fact of the
      file. Coverage against a guessed base would fail a correct register, so the
      non-advisory half tests density -- a GAP is a skipped item however the list
      is numbered -- and the population comparison is reported MANUAL with both
      list shapes broken out.
    - (7) is the one join whose source side is NATURAL LANGUAGE: "every fluidics
      sink named anywhere in the evidence base" cannot be extracted mechanically
      from recon prose. The mechanical half -- every source section named in the
      site's `enum:` predicate appears in at least one `Source section` cell -- is
      checked; the sink-name set-difference itself is reported MANUAL and is
      discharged by the Task 14 read pass, never by a silent pass here.

Read-only. Opens files for reading (including the recon reports, to re-derive the
baselines); runs no external command.
Exit: 0 all pass, 1 at least one failure, 3 could not run.
"""

from __future__ import annotations

import re
import sys

import _common as C

CHECK = "V5 Register completeness joins -- checks/v5_registers.py"

RECON = {
    "logging": C.SPEC_MEMORY / "recon-logging.md",
    "fluidics": C.SPEC_MEMORY / "recon-fluidics.md",
    "fluidics-v2": C.SPEC_MEMORY / "recon-fluidics-v2.md",
}

# FR-21.1's mandatory classes are exactly the first eight values of §4.1's
# vocabulary, in that order: membership is positional (design.md:548-555).
MANDATORY_CLASSES = (
    "raising-stub", "thread-never-started", "inverted-branch", "unreachable-branch",
    "assert-only-validation", "unreachable-capability", "unrunnable-script",
    "missing-config-key",
)

# The unknowns baseline (design.md §4.2): three source sections, whose item counts
# are RE-DERIVED below rather than trusted.
UNKNOWN_SOURCES = (
    ("recon-logging.md", "9", "logging"),
    ("recon-fluidics.md", "4", "fluidics"),
    ("recon-fluidics-v2.md", "13", "fluidics-v2"),
)
DESIGN_BASELINE = 26

BULLET_RE = re.compile(r"^\s{0,3}(?:[-*+]|\d+\.)\s+\S")
HEADING_ANY_RE = re.compile(r"^(#{1,6})\s+(.*)$")


def section_body(path, number):
    """Lines of the `## <number>.` section of a recon report, fences stripped."""
    if not path.exists():
        return None
    lines = path.read_text(encoding="utf-8").split("\n")
    mask = C.fence_mask(lines)
    start = end = None
    level = None
    for i, line in enumerate(lines):
        if mask[i]:
            continue
        m = HEADING_ANY_RE.match(line)
        if not m:
            continue
        if start is None:
            if re.match(rf"^{re.escape(number)}[.\s]", m.group(2)) or \
                    m.group(2).strip().startswith(f"{number}."):
                start = i + 1
                level = len(m.group(1))
            continue
        if len(m.group(1)) <= level:
            end = i
            break
    if start is None:
        return None
    body = lines[start:end if end is not None else len(lines)]
    bmask = mask[start:end if end is not None else len(lines)]
    return [l for l, f in zip(body, bmask) if not f]


def count_top_bullets(lines):
    """Top-level list items of a section body (numbered or unnumbered)."""
    return sum(1 for l in lines if BULLET_RE.match(l))


def list_shapes(lines):
    """{'-': n, 'N.': m} -- top-level list items broken out by marker shape.

    Kept separate because two shapes at the same indent are two lists, and
    conflating them is what makes "every §9 bullet" ambiguous.
    """
    out = {}
    for l in lines:
        m = re.match(r"^\s{0,3}([-*+]|\d+\.)\s+\S", l)
        if not m:
            continue
        key = "N." if m.group(1)[0].isdigit() else m.group(1)
        out[key] = out.get(key, 0) + 1
    return out


def register_table(stem, section, discriminators):
    """(artifact, table) for the register in `stem` §`section`, or (artifact, None)."""
    a = C.artifact_by_stem(stem)
    if a is None:
        return None, None
    win = a.section_subtree(section)
    if win is None:
        return a, None
    for t in a.tables:
        if not (win[0] <= t.header_line <= win[1]):
            continue
        cols = [C.normalise_column(c) for c in t.columns]
        if all(d in cols for d in discriminators):
            return a, t
    return a, None


def column(table, name):
    cols = [C.normalise_column(c) for c in table.columns]
    if name not in cols:
        return None
    i = cols.index(name)
    return [(lineno, cells[i] if i < len(cells) else "")
            for lineno, cells in zip(table.row_lines, table.rows)]


def main():
    if not C.artifacts():
        C.die_unrunnable(CHECK, f"no {C.ARTIFACT_GLOB} found under {C.SPEC_MEMORY}")

    rep = C.Report(
        CHECK,
        "every register's population is complete against the enumeration that "
        "defines it, expressed as a set difference in both directions where the "
        "requirement is bidirectional",
        limitations=[
            "Join (7)'s source side is recon prose. Its sink-name set difference is "
            "reported MANUAL and discharged by the Task 14 read pass; only the "
            "source-section coverage half is mechanical.",
            "Baselines are re-derived from the recon sections at run time. A "
            "divergence from design.md's stated 26 is reported, not absorbed.",
        ],
    )

    # -- (1) unknowns register ----------------------------------------
    a08, unknowns = register_table("map-08", "1", ["id", "disposition", "obtainability"])
    derived = {}
    for label, number, key in UNKNOWN_SOURCES:
        body = section_body(RECON[key], number)
        derived[label] = None if body is None else count_top_bullets(body)
    if any(v is None for v in derived.values()):
        rep.add("(1a) baseline-re-derivation", C.FAIL,
                f"could not read a source section: {derived}")
        total = None
    else:
        total = sum(derived.values())
        rep.add("(1a) baseline-re-derivation", C.PASS if total == DESIGN_BASELINE else C.FAIL,
                f"re-derived baseline {total} = " +
                " + ".join(f"{k}:{v}" for k, v in derived.items()) +
                (f"; design.md §4.2 states {DESIGN_BASELINE}" if total == DESIGN_BASELINE
                 else f"; DIVERGES from design.md §4.2's {DESIGN_BASELINE} -- adjudicate, "
                      f"do not absorb"),
                count=total)
    if unknowns is None:
        rep.add("(1b) unknowns-row-count", C.FAIL, "map-08 §1's register table was not found")
        rep.add("(1c) source-key-coverage", C.FAIL, "map-08 §1's register table was not found")
    else:
        n = len(unknowns.rows)
        floor = total if total is not None else DESIGN_BASELINE
        rep.add("(1b) unknowns-row-count", C.PASS if n >= floor else C.FAIL,
                f"{n} rows >= re-derived baseline {floor}" if n >= floor
                else f"{n} rows is below the baseline {floor}", count=n)
        src = column(unknowns, "source") or []
        joined = " ".join(v for _, v in src)
        missing = []
        for label, number, key in UNKNOWN_SOURCES:
            k = derived.get(label) or 0
            for item in range(1, k + 1):
                needle = f"{label} §{number} item {item}"
                if needle.replace("`", "") not in joined.replace("`", ""):
                    missing.append(needle)
        rep.add("(1c) source-key-coverage", C.PASS if not missing else C.FAIL,
                "every re-derived source item appears at least once in `Source`"
                if not missing else f"{len(missing)} source item(s) never cited",
                details=missing[:20], count=len(missing))

    # -- (2) lost-observability register -------------------------------
    # Two halves, because the source side is not unambiguously enumerable.
    # `recon-fluidics.md §4` has its numbering fixed by design.md §4.2, and
    # `recon-logging.md §9` / `recon-fluidics-v2.md §13` print their own numbers --
    # so (1c) can join on exact keys. `recon-fluidics-v2.md §9` prints no numbering
    # and mixes two top-level list shapes, so what "§9 bullet <n>" counts is an
    # authoring convention rather than a fact the file states. Testing coverage
    # against a guessed base would fail a correct register. Therefore:
    #   (2a) non-advisory -- the cited indices are dense from 1, since a GAP is a
    #        skipped source item however the list is numbered;
    #   (2b) the count comparison, with both list shapes broken out, reported
    #        MANUAL when it diverges: whether the uncited items are loss classes at
    #        all is a read-pass determination, never a silent pass here.
    a06, losses = register_table("map-06", "2.1", ["key", "information lost", "loss mechanism"])
    v2_9 = section_body(RECON["fluidics-v2"], "9")
    f_27 = section_body(RECON["fluidics"], "2.7")
    if losses is None or v2_9 is None or f_27 is None:
        rep.add("(2) loss-source-coverage", C.FAIL,
                f"unreadable input (register={losses is not None}, "
                f"recon-fluidics-v2 §9={v2_9 is not None}, "
                f"recon-fluidics §2.7={f_27 is not None})")
    else:
        joined = " ".join(v for _, v in (column(losses, "source item") or [])).replace("`", "")
        problems, notes = [], []
        for label, section, unit, body in (
                ("recon-fluidics-v2.md", "9", "bullet", v2_9),
                ("recon-fluidics.md", "2.7", "item", f_27)):
            cited = sorted({int(m) for m in re.findall(
                rf"{re.escape(label)} §{re.escape(section)} {unit} (\d+)", joined)})
            shapes = list_shapes(body)
            derived = sum(shapes.values())
            if not cited:
                problems.append(f"{label} §{section}: no `{unit} <n>` key cited at all")
                continue
            gaps = [i for i in range(1, max(cited) + 1) if i not in cited]
            if gaps:
                problems.append(f"{label} §{section}: cited {unit}s are not dense -- "
                                f"missing {gaps} below the highest cited ({max(cited)})")
            notes.append(f"{label} §{section}: cited {unit}s 1..{max(cited)} "
                         f"({len(cited)} distinct); section holds {derived} top-level "
                         f"list item(s) by shape {dict(shapes)}")
        rep.add("(2a) loss-source-density", C.PASS if not problems else C.FAIL,
                "every cited source item is dense from 1 in both source sections"
                if not problems else f"{len(problems)} problem(s)",
                details=problems[:20] + notes, count=len(problems))
        diverges = []
        for label, section, unit, body in (
                ("recon-fluidics-v2.md", "9", "bullet", v2_9),
                ("recon-fluidics.md", "2.7", "item", f_27)):
            cited = {int(m) for m in re.findall(
                rf"{re.escape(label)} §{re.escape(section)} {unit} (\d+)", joined)}
            shapes = list_shapes(body)
            derived = sum(shapes.values())
            if cited and max(cited) != derived:
                diverges.append(f"{label} §{section}: highest cited {unit} is {max(cited)} "
                                f"but the section holds {derived} top-level list items "
                                f"{dict(shapes)} -- read §{section} and record whether the "
                                f"uncited items are loss classes, or state the numbering "
                                f"convention in map-06 §2.1 as design.md §4.2 does for "
                                f"recon-fluidics.md §4")
        rep.add("(2b) loss-source-population", C.PASS if not diverges else C.MANUAL,
                "the cited range matches the re-derived top-level item count in both "
                "sections" if not diverges
                else f"{len(diverges)} source section(s) whose population is not settled "
                     f"mechanically", details=diverges, count=len(diverges))

    # -- bypass vocabulary --------------------------------------------
    a05, bypass = register_table("map-05", "4", ["key", "mechanism", "output ends up"])
    if bypass is None:
        keys = set()
        rep.add("bypass-vocabulary", C.FAIL, "map-05 §4's register table was not found")
    else:
        keys = {C.cell_value(v) for _, v in (column(bypass, "key") or [])}
        rep.add("bypass-vocabulary", C.PASS,
                f"{len(keys)} bypass slug(s) in map-05 §4", count=len(keys))

    # -- (3) sink inventory -> bypass register -------------------------
    problems, n = [], 0
    if a05 is None:
        rep.add("(3) sink-bypass-join", C.FAIL, "map-05 not found")
    else:
        for sub in ("3.1", "3.2", "3.3"):
            win = a05.section_subtree(sub)
            if win is None:
                problems.append(f"map-05 §{sub} does not exist")
                continue
            for t in a05.tables:
                if not (win[0] <= t.header_line <= win[1]):
                    continue
                cols = [C.normalise_column(c) for c in t.columns]
                if "in main log" not in cols or "bypass" not in cols:
                    continue
                mi, bi = cols.index("in main log"), cols.index("bypass")
                for lineno, cells in zip(t.row_lines, t.rows):
                    if max(mi, bi) >= len(cells):
                        continue
                    if C.cell_value(cells[mi]) != "No":
                        continue
                    n += 1
                    val = C.cell_value(cells[bi])
                    if val.startswith("exempt:"):
                        continue
                    if val not in keys:
                        problems.append(f"map-05:{lineno} §{sub} Bypass={val!r} is neither a "
                                        f"`Key` in map-05 §4 nor `exempt:`-prefixed")
        rep.add("(3) sink-bypass-join", C.PASS if not problems else C.FAIL,
                f"{n} sink row(s) with `In main log = No`, every `Bypass` resolving to a "
                f"§4 `Key` or an explicit exemption" if not problems
                else f"{len(problems)} unresolved", details=problems[:20], count=n)

    # -- (3b) map-06 §1.1 -> bypass register ---------------------------
    _, finv = register_table("map-06", "1.1", ["sink", "trigger condition", "source section"])
    if finv is None:
        rep.add("(3b) fluidics-bypass-join", C.FAIL, "map-06 §1.1's inventory was not found")
    else:
        problems, n = [], 0
        for lineno, val in (column(finv, "bypass") or []):
            v = C.cell_value(val)
            if v == "" or C.is_dash(v):
                continue
            n += 1
            if v.startswith("exempt:"):
                continue
            if v not in keys:
                problems.append(f"map-06:{lineno} Bypass={v!r} is not a `Key` in map-05 §4")
        rep.add("(3b) fluidics-bypass-join", C.PASS if not problems else C.FAIL,
                f"{n} non-dash `Bypass` value(s) in map-06 §1.1, all resolving to a §4 "
                f"`Key` (no In-main-log conditional applies here -- design.md:761)"
                if not problems else f"{len(problems)} unresolved",
                details=problems[:20], count=n)

    # -- (4) FR-21.1's eight mandatory classes -------------------------
    a07, findings = register_table("map-07", "2", ["id", "class", "severity"])
    _, vocab = register_table("map-07", "1", ["value", "what it classifies"])
    if findings is None:
        rep.add("(4) mandatory-class-coverage", C.FAIL, "map-07's register was not found")
    else:
        used = {C.cell_value(v) for _, v in (column(findings, "class") or [])}
        missing = [c for c in MANDATORY_CLASSES if c not in used]
        rep.add("(4) mandatory-class-coverage", C.PASS if not missing else C.FAIL,
                f"all {len(MANDATORY_CLASSES)} FR-21.1 mandatory classes are used by at "
                f"least one row" if not missing else f"unused mandatory class(es): {missing}",
                count=len(MANDATORY_CLASSES))
        if vocab is None:
            rep.add("(4b) printed-vocabulary", C.FAIL, "map-07 §1's printed vocabulary was not found")
        else:
            printed = [C.cell_value(v) for _, v in (column(vocab, "value") or [])]
            missing = [c for c in MANDATORY_CLASSES if c not in printed]
            prefix_ok = printed[:8] == list(MANDATORY_CLASSES)
            rep.add("(4b) printed-vocabulary",
                    C.PASS if (not missing and prefix_ok) else C.FAIL,
                    f"map-07 §1 prints {len(printed)} values and the mandatory eight are "
                    f"its ordered prefix, which is what makes FR-21.1 membership positional"
                    if (not missing and prefix_ok)
                    else f"missing={missing}; first eight printed={printed[:8]}",
                    count=len(printed))

    # -- (5) contradicts rows -> findings register ---------------------
    fla_ids = set()
    if findings is not None:
        fla_ids = {C.cell_value(v) for _, v in (column(findings, "id") or [])}
    a09 = C.artifact_by_stem("map-09")
    if a09 is None or not fla_ids:
        rep.add("(5) contradicts-has-finding", C.FAIL,
                "map-09 or map-07's register was not found")
    else:
        problems, n = [], 0
        for t in a09.tables:
            cols = [C.normalise_column(c) for c in t.columns]
            if "determination" not in cols or "finding" not in cols:
                continue
            di, fi = cols.index("determination"), cols.index("finding")
            for lineno, cells in zip(t.row_lines, t.rows):
                if max(di, fi) >= len(cells):
                    continue
                if C.cell_value(cells[di]) != "contradicts":
                    continue
                n += 1
                cited = re.findall(r"FLA-F-\d{3}", cells[fi])
                if not cited:
                    problems.append(f"map-09:{lineno} `contradicts` row with no FLA-F-###")
                for c in cited:
                    if c not in fla_ids:
                        problems.append(f"map-09:{lineno} cites {c}, which is not a row of map-07")
        rep.add("(5) contradicts-has-finding", C.PASS if not problems else C.FAIL,
                f"{n} `contradicts` row(s), each citing a finding that exists in map-07"
                if not problems else f"{len(problems)} problem(s)",
                details=problems[:20], count=n)

    # -- (6) internal-conflict errata -> companion finding -------------
    _, errata = register_table("map-08", "2", ["id", "report", "propagation ban"])
    if errata is None:
        rep.add("(6) internal-conflict-has-finding", C.FAIL, "map-08 §2's register was not found")
    else:
        cols = [C.normalise_column(c) for c in errata.columns]
        ki = cols.index("kind") if "kind" in cols else None
        fi = cols.index("finding") if "finding" in cols else None
        problems, n = [], 0
        if ki is None or fi is None:
            problems.append("the errata register lacks a `Kind` or `Finding` column")
        else:
            for lineno, cells in zip(errata.row_lines, errata.rows):
                if max(ki, fi) >= len(cells):
                    continue
                if C.cell_value(cells[ki]) != "internal-conflict":
                    continue
                n += 1
                cited = re.findall(r"FLA-F-\d{3}", cells[fi])
                if not cited:
                    problems.append(f"map-08:{lineno} internal-conflict erratum with no "
                                    f"companion finding (NFR-10 makes the conflict a finding)")
                for c in cited:
                    if fla_ids and c not in fla_ids:
                        problems.append(f"map-08:{lineno} cites {c}, absent from map-07")
        rep.add("(6) internal-conflict-has-finding", C.PASS if not problems else C.FAIL,
                f"{n} `internal-conflict` erratum/errata, each with a companion finding"
                if not problems else f"{len(problems)} problem(s)",
                details=problems[:20], count=n)

    # -- (7) fluidics sink coverage ------------------------------------
    if finv is None or a06 is None:
        rep.add("(7) fluidics-sink-coverage", C.FAIL, "map-06 §1.1's inventory was not found")
    else:
        enum_tokens = [t for t in a06.instances("PREDICATE-COMPLETE")
                       if (t.fields.get("predicate") or "").strip("`").startswith("enum:")]
        named = []
        for t in enum_tokens:
            pred = (t.fields.get("predicate") or "").strip("`")[len("enum:"):]
            for m in re.finditer(r"(recon-[a-z0-9-]+\.md)((?:\s*§[0-9a-z.]+,?)+)", pred):
                for sec in re.findall(r"§([0-9a-z.]+)", m.group(2)):
                    named.append(f"{m.group(1)} §{sec}")
        cells = " ".join(v for _, v in (column(finv, "source section") or [])).replace("`", "")
        uncited = [s for s in named if s not in cells]
        rep.add("(7a) source-section-coverage",
                C.PASS if (named and not uncited) else C.FAIL,
                f"every one of the {len(named)} source section(s) named in the site's "
                f"`enum:` predicate appears in a `Source section` cell" if (named and not uncited)
                else (f"{len(uncited)} named section(s) never cited: {uncited}" if named
                      else "the site's `enum:` predicate named no recon section"),
                count=len(named))
        rep.add("(7b) sink-name-set-difference", C.MANUAL,
                f"FR-17's 'every fluidics sink named anywhere in the evidence base' has a "
                f"natural-language source side: sink names cannot be extracted from recon "
                f"prose mechanically. {len(finv.rows)} inventory rows are on the record and "
                f"the {len(named)} source sections are all cited (7a); the set difference "
                f"itself is discharged by the Task 14 read pass over those sections, and is "
                f"never a pass here",
                details=[f"sections to read: {', '.join(named)}"])

    rep.finish()


if __name__ == "__main__":
    sys.exit(main())
