#!/usr/bin/env python3
"""V7 -- Vocabulary and blank-cell validation (`design.md` §6, V7 row).

Obligation
    Per named table of `design.md` §4.1-§4.12: the column list, which columns are
    non-blank, which are closed vocabularies with their value sets, which are
    conditionally mandatory, and which are uniqueness-constrained. This is the
    highest-yield check, because most *Verification* clauses reduce to "field
    populated with an allowed value".

Discharges
    FR-8.2, FR-8.3, FR-13, FR-13.1, FR-14.1, FR-16.1, FR-16.2, FR-17, FR-18.1,
    FR-21, FR-21.4, FR-22.1, FR-22.2, FR-23.1, FR-24.1.

Schema source
    `checks/table-spec.json`, and nothing else. No table name, column name or
    vocabulary value appears in this file: the script implements the generic
    constraint kinds and the spec supplies every datum. That separation is a
    completion criterion of Task 12 and is asserted by `selfcheck-task-12.md`.

Check-design rule applied to this check
    Could a *correct* table fail?
    - Table not found -> reported as FAIL, not skipped. A check that cannot run
      reports failure. But the discriminator (`match`) is a minimal subset of
      columns, so a table that is merely *missing a column* is still found and
      fails the column check, rather than vanishing from the run.
    - Column naming: matching is on normalised names, so `Path (+ anchor)`
      satisfies a spec that writes `Path`. Exact-set matching is used only for
      the fully enumerated registers of §4.1-§4.9; the §4.10 catalogue uses
      superset matching, because its `Columns` cell names required columns
      without claiming to be exhaustive.
    - The not-applicable marker: a dash counts as populated only where the spec
      lists the column in `dash_ok`, which is §4's own preamble rule.
    - Conditional negatives: the `otherwise` direction is enforced only where
      `design.md` says "otherwise `—`" in so many words.

Read-only: opens files for reading; runs no external command.
Exit: 0 all pass, 1 at least one failure, 3 could not run.
"""

from __future__ import annotations

import json
import re
import sys

import _common as C

CHECK = "V7 Vocabulary and blank-cell validation -- checks/v7_tables.py"
SPEC_PATH = C.CHECKS_DIR / "table-spec.json"

MULTI_SPLIT = re.compile(r"\s*(?:,|;|/|\+)\s*")


def split_multi(value):
    """Split a multi-valued cell outside inline code spans."""
    parts = []
    buf = []
    i = 0
    tick = 0
    while i < len(value):
        c = value[i]
        if c == "`":
            tick = 0 if tick else 1
            buf.append(c)
            i += 1
            continue
        if tick == 0 and c in ",;/+":
            parts.append("".join(buf))
            buf = []
            i += 1
            continue
        buf.append(c)
        i += 1
    parts.append("".join(buf))
    return [C.cell_value(p) for p in parts if p.strip()]


def variants(item):
    """Comparable spellings of a cell value.

    A cell that answers its column and then qualifies the answer keeps the code
    span around the value itself -- "`<value>`. <the qualification>" -- so the value
    is compared with its inline-code markers both kept and stripped. Dropping the
    markers cannot admit a value outside the vocabulary; it only stops a conforming
    one failing on punctuation. (No vocabulary value is named here: every datum
    lives in table-spec.json.)
    """
    out = {item, item.replace("`", "").strip(), item.replace("*", "").strip()}
    out.add(item.replace("`", "").replace("*", "").strip())
    return {x for x in out if x}


def vocab_ok(value, vocab):
    v = C.cell_value(value)
    if vocab.get("dash_ok") and C.is_dash(v):
        return True
    items = split_multi(v) if vocab.get("multi") else [v]
    if not items:
        return False
    values = vocab.get("values", [])
    prefixes = vocab.get("prefixes", [])
    for item in items:
        forms = variants(item)
        if any(f in values for f in forms):
            continue
        if any(f.startswith(p) for f in forms for p in prefixes):
            continue
        return False
    return True


def find_tables(artifact, entry):
    """Locate the candidate tables for a spec entry. Returns (tables, error)."""
    section = entry.get("section")
    if section is None:
        candidates = artifact.tables
        window = None
    else:
        scope = entry.get("section_scope", "subtree")
        window = artifact.section_window(section) if scope == "own" \
            else artifact.section_subtree(section)
        if window is None:
            return [], f"section §{section} does not exist in {artifact.name}"
        candidates = [t for t in artifact.tables if window[0] <= t.header_line <= window[1]]
    match = [m.lower() for m in entry.get("match", [])]
    hits = []
    for t in candidates:
        cols = [C.normalise_column(c) for c in t.columns]
        if all(m in cols for m in match):
            hits.append(t)
    if not hits:
        where = f"§{section}" if section else "artifact"
        return [], (f"no table in {artifact.name} {where} carries the discriminating "
                    f"columns {match} (candidate tables at lines "
                    f"{[t.header_line for t in candidates]})")
    return hits, None


def check_table(entry, artifact, table, problems):
    """Validate one table against one spec entry, appending to `problems`."""
    loc = f"{artifact.name}:{table.header_line}"
    cols = [C.normalise_column(c) for c in table.columns]
    index = {c: i for i, c in enumerate(cols)}

    # -- shape ---------------------------------------------------------
    for lineno, ncells in table.malformed:
        problems.append(f"{artifact.name}:{lineno} row has {ncells} cells, "
                        f"header has {len(cols)} (unescaped `|` in a cell?)")

    # -- column list ---------------------------------------------------
    expected = [c.lower() for c in entry.get("columns", [])]
    mode = entry.get("columns_mode", "superset")
    missing = [c for c in expected if c not in index]
    if missing:
        problems.append(f"{loc} missing column(s): {missing}; present: {cols}")
    if mode == "exact":
        extra = [c for c in cols if c not in expected]
        if extra:
            problems.append(f"{loc} unexpected column(s) for an exact schema: {extra}")
        if len(cols) != len(expected) and not missing and not extra:
            problems.append(f"{loc} duplicate column names: {cols}")

    dash_ok = set(c.lower() for c in entry.get("dash_ok", []))
    if entry.get("dash_ok_all"):
        dash_ok |= set(c.lower() for c in entry.get("non_blank", []))
    closed = {k.lower(): v for k, v in entry.get("closed", {}).items()}
    patterns = {k.lower(): re.compile(v) for k, v in entry.get("value_pattern", {}).items()}
    contains_any = {k.lower(): v for k, v in entry.get("contains_any", {}).items()}

    def get(cells, col):
        i = index.get(col)
        if i is None or i >= len(cells):
            return None
        return cells[i]

    # -- per-row constraints -------------------------------------------
    for lineno, cells in zip(table.row_lines, table.rows):
        for col in entry.get("non_blank", []):
            col = col.lower()
            raw = get(cells, col)
            if raw is None:
                continue  # already reported as a missing column / short row
            v = C.cell_value(raw)
            if v == "":
                problems.append(f"{artifact.name}:{lineno} blank `{col}`")
            elif C.is_dash(v) and col not in dash_ok:
                problems.append(f"{artifact.name}:{lineno} `{col}` is the "
                                f"not-applicable marker, which is not permitted here")
        for col, vocab in closed.items():
            raw = get(cells, col)
            if raw is None or C.cell_value(raw) == "":
                continue
            if not vocab_ok(raw, vocab):
                problems.append(f"{artifact.name}:{lineno} `{col}` = "
                                f"{C.cell_value(raw)!r} is outside its vocabulary")
        for col, literals in contains_any.items():
            raw = get(cells, col)
            if raw is None:
                continue
            v = C.cell_value(raw)
            if v == "" or C.is_dash(v):
                continue
            if not any(lit in raw for lit in literals):
                problems.append(f"{artifact.name}:{lineno} `{col}` = {v!r} names "
                                f"none of {literals}")
        for col, rx in patterns.items():
            raw = get(cells, col)
            if raw is None:
                continue
            v = C.cell_value(raw)
            if v == "" or C.is_dash(v):
                continue
            if not rx.match(v):
                problems.append(f"{artifact.name}:{lineno} `{col}` = {v!r} "
                                f"does not match {rx.pattern}")
        for cond in entry.get("conditional", []):
            col = cond["column"].lower()
            when = cond["when"]
            src = get(cells, when["column"].lower())
            if src is None:
                continue
            srcv = C.cell_value(src)
            if "equals" in when:
                holds = srcv in when["equals"]
            else:
                holds = re.search(when["regex"], srcv) is not None
            target = get(cells, col)
            if target is None:
                continue
            tv = C.cell_value(target)
            if holds:
                if tv == "" or C.is_dash(tv):
                    problems.append(
                        f"{artifact.name}:{lineno} `{col}` is required when "
                        f"`{when['column']}` = {srcv!r} ({cond.get('design_ref','')})")
            else:
                mode_neg = cond.get("otherwise", "unconstrained")
                if mode_neg == "dash" and not C.is_dash(tv):
                    problems.append(
                        f"{artifact.name}:{lineno} `{col}` = {tv!r} must be the "
                        f"not-applicable marker when `{when['column']}` = {srcv!r}")
                elif mode_neg == "dash_or_empty" and tv != "" and not C.is_dash(tv):
                    problems.append(
                        f"{artifact.name}:{lineno} `{col}` = {tv!r} must be empty "
                        f"or the not-applicable marker when `{when['column']}` = {srcv!r}")

    # -- whole-table constraints ---------------------------------------
    for col in entry.get("unique", []):
        col = col.lower()
        seen = {}
        for lineno, cells in zip(table.row_lines, table.rows):
            raw = get(cells, col)
            if raw is None:
                continue
            v = C.cell_value(raw)
            if v == "" or C.is_dash(v):
                continue
            if v in seen:
                problems.append(f"{artifact.name}:{lineno} duplicate `{col}` "
                                f"{v!r} (first at :{seen[v]})")
            else:
                seen[v] = lineno

    for col in entry.get("dense_int_unique", []):
        col = col.lower()
        values = []
        for lineno, cells in zip(table.row_lines, table.rows):
            raw = get(cells, col)
            if raw is None:
                continue
            v = C.cell_value(raw)
            if not re.match(r"^\d+$", v):
                problems.append(f"{artifact.name}:{lineno} `{col}` = {v!r} is not an integer")
                continue
            values.append(int(v))
        if values:
            want = list(range(1, len(values) + 1))
            if sorted(values) != want:
                problems.append(f"{loc} `{col}` is not dense and unique: "
                                f"got {sorted(values)}, expected 1..{len(values)}")

    for spec in entry.get("exactly_one", []):
        col = spec["column"].lower()
        want = spec["value"]
        hits = [lineno for lineno, cells in zip(table.row_lines, table.rows)
                if get(cells, col) is not None and C.cell_value(get(cells, col)) == want]
        if len(hits) != 1:
            problems.append(f"{loc} `{col}` = {want!r} occurs on {len(hits)} rows "
                            f"(exactly one required): {hits}")

    rc = entry.get("row_count")
    if rc:
        rows = list(zip(table.row_lines, table.rows))
        flt = rc.get("filter")
        if flt:
            col = flt["column"].lower()
            rx = re.compile(flt["regex"])
            rows = [(l, c) for l, c in rows
                    if get(c, col) is not None and rx.match(C.cell_value(get(c, col)))]
        n = len(rows)
        if "equals" in rc and n != rc["equals"]:
            problems.append(f"{loc} has {n} matching rows, exactly {rc['equals']} required")
        if "min" in rc and n < rc["min"]:
            problems.append(f"{loc} has {n} rows, at least {rc['min']} required")


def main():
    if not SPEC_PATH.exists():
        C.die_unrunnable(CHECK, f"{SPEC_PATH} is absent -- V7 has no schema to run against")
    try:
        spec = json.loads(SPEC_PATH.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        C.die_unrunnable(CHECK, f"{SPEC_PATH} is not valid JSON: {exc}")
    entries = spec.get("tables") or []
    if not entries:
        C.die_unrunnable(CHECK, f"{SPEC_PATH} declares no tables")
    if not C.artifacts():
        C.die_unrunnable(CHECK, f"no {C.ARTIFACT_GLOB} artifacts under {C.SPEC_MEMORY}")

    rep = C.Report(
        CHECK,
        "every named table of design.md §4.1-§4.12 has its specified columns, "
        "non-blank cells, closed vocabularies, conditional mandates and "
        "uniqueness constraints",
        limitations=[
            "Schema is read entirely from table-spec.json; a table absent from the "
            "spec is not checked, and the spec's coverage of §4.1-§4.12 is asserted "
            "separately in selfcheck-task-12.md, not by this script.",
            "A multi-valued closed vocabulary is split on `,`/`;`/`/`/`+` outside "
            "inline code spans; a cell that expresses a value set in prose would "
            "read as an out-of-vocabulary value and needs adjudication, not a "
            "silent pass.",
        ],
    )

    total_rows = 0
    for entry in entries:
        name = f"{entry['id']} ({entry.get('design_ref','')})"
        artifact = C.artifact_by_stem(entry["artifact"])
        if artifact is None:
            rep.add(name, C.FAIL, f"artifact {entry['artifact']}* not found under {C.SPEC_MEMORY}")
            continue
        tables, err = find_tables(artifact, entry)
        if err:
            rep.add(name, C.FAIL, f"table not located -- {err}")
            continue
        lo, hi = entry.get("min_tables", 1), entry.get("max_tables")
        if len(tables) < lo:
            rep.add(name, C.FAIL, f"found {len(tables)} matching table(s), at least {lo} required")
            continue
        if hi is not None and len(tables) > hi:
            rep.add(name, C.FAIL,
                    f"found {len(tables)} matching tables at lines "
                    f"{[t.header_line for t in tables]}, at most {hi} permitted -- "
                    f"the discriminator is ambiguous")
            continue
        problems = []
        for t in tables:
            total_rows += len(t.rows)
            check_table(entry, artifact, t, problems)
        where = ",".join(f"{artifact.name}:{t.header_line}" for t in tables)
        if problems:
            rep.add(name, C.FAIL, f"{len(problems)} problem(s) at {where}",
                    details=problems[:40] + (["... truncated"] if len(problems) > 40 else []),
                    count=len(problems))
        else:
            rep.add(name, C.PASS,
                    f"{where}: {sum(len(t.rows) for t in tables)} rows conform")
    rep.add("coverage", C.PASS, f"{len(entries)} spec entries evaluated, {total_rows} rows read")
    rep.finish()


if __name__ == "__main__":
    sys.exit(main())
