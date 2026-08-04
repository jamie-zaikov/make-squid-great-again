#!/usr/bin/env python3
"""V6 -- Cross-reference and identifier resolution (`design.md` §6, V6 row).

Obligation
    Extract every `map-NN §x.y` reference and every numbered heading; assert every
    reference resolves. Extract every `FLA-[FUE]-\\d{3}` citation and every register
    ID cell; assert every citation resolves and no ID is duplicated. Assert ZERO
    remaining `[FINDING:` / `[UNKNOWN:` collection tokens outside fenced blocks.

Discharges
    NFR-9, FR-1.5.

Token scope -- deliberately NOT uniform, per `design.md` §6
    The ID-resolution scan skips **neither** fenced blocks **nor** the
    notation-definition region: a dangling `FLA-*` citation inside a quarantine
    block is a real defect, so an ID scan that skipped fences would miss it. That
    is why `map-00 §1.5` writes an illustrative citation as `FLA-F-NNN`, which does
    not match the identifier pattern at all.
    The zero-remaining collection-token assertion DOES skip fences and the region:
    `map-00 §1.5`'s documented grammar is a specimen, not a residue.

Check-design rule applied to this check
    Could a *correct* deliverable fail?
    - A reference to `map-05 §3` must resolve against a `## 3.` heading and one to
      `map-00 §1.4.4` against a `#### 1.4.4`, so resolution is a set-membership
      test over extracted heading numbers at every depth, not a fixed depth.
    - The `§n` idiom is also used for the recon reports and for `design.md`, and a
      provenance line reads "`design.md` §1.1-§1.3 (…), §2.1-§2.14 (…), §3" -- so a
      bare `§` is treated as a self-reference only in a paragraph that names no
      other document. Elsewhere it is ambiguous and counted, never failed.
    - `FLA-F-NNN` is not a citation (it fails `\\d{3}`), and neither is a range or
      a plural written `FLA-F-001..003`; both are reported as data, not failures.

Read-only. Opens files for reading; runs no external command.
Exit: 0 all pass, 1 at least one failure, 3 could not run.
"""

from __future__ import annotations

import re
import sys

import _common as C

CHECK = "V6 Cross-reference and identifier resolution -- checks/v6_refs.py"

XREF_RE = re.compile(r"\b(map-\d\d)\s*§\s*([0-9]+(?:\.[0-9]+)*)")
SELFREF_RE = re.compile(r"(?<![a-zA-Z0-9])§\s*([0-9]+(?:\.[0-9]+)*)")
ID_RE = re.compile(r"\bFLA-([FUE])-(\d{3})\b")
ILLUSTRATIVE_RE = re.compile(r"\bFLA-[FUE]-N{3}\b")
REGISTERS = (
    ("F", "map-07", "2", ["id", "class", "severity"]),
    ("U", "map-08", "1", ["id", "disposition", "obtainability"]),
    ("E", "map-08", "2", ["id", "report", "propagation ban"]),
)


def register_ids(namespace, stem, section, discriminators):
    """[(id, artifact, line)] from the register's ID column."""
    a = C.artifact_by_stem(stem)
    if a is None:
        return None
    win = a.section_subtree(section)
    if win is None:
        return None
    for t in a.tables:
        if not (win[0] <= t.header_line <= win[1]):
            continue
        cols = [C.normalise_column(c) for c in t.columns]
        if not all(d in cols for d in discriminators):
            continue
        i = cols.index("id")
        out = []
        for lineno, cells in zip(t.row_lines, t.rows):
            if i >= len(cells):
                continue
            v = C.cell_value(cells[i])
            m = ID_RE.fullmatch(v)
            if m:
                out.append((v, a.name, lineno))
            elif v:
                out.append((f"MALFORMED:{v}", a.name, lineno))
        return out
    return None


def main():
    arts = C.artifacts()
    if not arts:
        C.die_unrunnable(CHECK, f"no {C.ARTIFACT_GLOB} found under {C.SPEC_MEMORY}")

    rep = C.Report(
        CHECK,
        "every cross-reference resolves to a heading that exists, every FLA-* "
        "citation resolves to a register row, no identifier is duplicated, and no "
        "collection token survives outside a fenced specimen",
        limitations=[
            "Resolution is set membership over heading numbers. That the referenced "
            "section is the RIGHT one for the claim is V10's manual pass.",
        ],
    )

    headings = {a.stem: {h.number for h in a.headings} for a in arts}

    # -- 1. map-NN §x.y cross-references -------------------------------
    bad, n = [], 0
    for a in arts:
        for lineno, line in a.visible_lines(skip_fences=False, skip_region=False):
            for m in XREF_RE.finditer(line):
                n += 1
                stem, number = m.group(1), m.group(2)
                if stem not in headings:
                    bad.append(f"{a.name}:{lineno} `{stem} §{number}` names no artifact in the set")
                elif number not in headings[stem]:
                    bad.append(f"{a.name}:{lineno} `{stem} §{number}` resolves to no heading "
                               f"in {stem}")
    rep.add("cross-references", C.PASS if not bad else C.FAIL,
            f"{n} `map-NN §x.y` reference(s), all resolving" if not bad
            else f"{len(bad)} of {n} dangling", details=bad[:30], count=n)

    # -- 2. bare §x.y references -- CENSUS, not a rule ------------------
    # `design.md` §6 asks V6 to resolve the `map-NN §x.y` form, and only that form.
    # A bare `§x.y` is resolved by a DISCOURSE antecedent, not by a lexical one:
    #   "Conventions are `map-00 §1`: path roots (`§1.3`), target labels (`§1.2`)"
    #   "an adjudication `map-05` had already made … the site enumeration of `§1.3`"
    #   "The whole-tree figure of 76 that the same report states … its §9 table"
    # The antecedent may be a `.md` filename, a `map-NN` stem, or a phrase like "the
    # same report", and it may sit in an earlier paragraph of the same section. No
    # lexical predicate settles which document a bare `§` belongs to, so this is
    # reported as a census with the unresolved-locally cases listed for the V10 read
    # pass. Turning it into a rule would fail the three correct constructions above.
    # Residual gap, stated rather than papered over: a mistyped self-reference is
    # therefore caught by the read pass, not mechanically.
    antecedent_re = re.compile(r"`?[A-Za-z0-9._@/-]+\.md`?|\bmap-\d\d\b|"
                              r"\bthe same report\b|\bthat report\b|\bthe report\b")
    n = local = foreign = 0
    unresolved = []
    for a in arts:
        own = headings[a.stem]
        i = 0
        while i < len(a.lines):
            if a.fenced[i] or not a.lines[i].strip():
                i += 1
                continue
            start = i
            while i < len(a.lines) and a.lines[i].strip() and not a.fenced[i]:
                i += 1
            text = "\n".join(a.lines[start:i])
            masked = XREF_RE.sub(" ", text)
            for m in SELFREF_RE.finditer(masked):
                number = m.group(1)
                n += 1
                lineno = start + 1 + masked[:m.start()].count("\n")
                if number in own:
                    local += 1
                    continue
                head = text[:m.start()]
                if antecedent_re.search(head) or antecedent_re.search(text):
                    foreign += 1
                    continue
                unresolved.append(f"{a.name}:{lineno} `§{number}` -- no heading of that "
                                  f"number in {a.stem} and no antecedent document in the "
                                  f"paragraph")
    rep.add("bare-section-reference-census", C.PASS,
            f"{n} bare `§x.y` reference(s): {local} resolve within their own artifact, "
            f"{foreign} sit in a paragraph naming another document and belong to it, "
            f"{len(unresolved)} resolve neither way and go to the V10 read pass. A census, "
            f"not a rule: design.md §6 scopes V6's reference resolution to the "
            f"`map-NN §x.y` form, and a bare `§`'s antecedent is a discourse property",
            details=unresolved[:25], count=n)

    # -- 3. register ID columns ----------------------------------------
    allocated = {}
    dup = []
    for namespace, stem, section, disc in REGISTERS:
        rows = register_ids(namespace, stem, section, disc)
        if rows is None:
            rep.add(f"register-{namespace}", C.FAIL,
                    f"the FLA-{namespace} register ({stem} §{section}) was not found")
            continue
        seen = {}
        malformed = [r for r in rows if r[0].startswith("MALFORMED:")]
        good = [r for r in rows if not r[0].startswith("MALFORMED:")]
        for ident, name, lineno in good:
            if ident in seen:
                dup.append(f"{name}:{lineno} duplicate {ident} (first at :{seen[ident]})")
            else:
                seen[ident] = lineno
            allocated[ident] = f"{name}:{lineno}"
        numbers = sorted(int(i.rsplit("-", 1)[1]) for i in seen)
        dense = numbers == list(range(1, len(numbers) + 1))
        rep.add(f"register-{namespace}", C.PASS if (not malformed and dense) else C.FAIL,
                f"{stem} §{section}: {len(good)} FLA-{namespace}-### row(s), numbering "
                f"dense 001..{len(numbers):03d}" if (not malformed and dense)
                else f"malformed ID cell(s)={[m[0] for m in malformed][:5]}, "
                     f"dense={dense} (got {numbers[:5]}...{numbers[-3:] if numbers else []})",
                count=len(good))
    rep.add("no-duplicate-ids", C.PASS if not dup else C.FAIL,
            f"{len(allocated)} identifier(s) allocated across the three namespaces, "
            f"none duplicated" if not dup else f"{len(dup)} duplicate(s)",
            details=dup[:20], count=len(allocated))

    # -- 4. citation resolution (fences and region deliberately in scope)
    bad, n, illustrative = [], 0, 0
    for a in arts:
        for lineno, line in a.visible_lines(skip_fences=False, skip_region=False):
            illustrative += len(ILLUSTRATIVE_RE.findall(line))
            for m in ID_RE.finditer(line):
                n += 1
                ident = m.group(0)
                if ident not in allocated:
                    where = ""
                    if a.fenced[lineno - 1]:
                        where = " (inside a fenced block -- deliberately in scope: a "
                        where += "dangling citation in a quarantine block is a real defect)"
                    bad.append(f"{a.name}:{lineno} cites {ident}, which is no register row{where}")
    rep.add("citation-resolution", C.PASS if not bad else C.FAIL,
            f"{n} FLA-* citation(s), every one resolving to a register row "
            f"({illustrative} illustrative `FLA-?-NNN` form(s), which do not parse as "
            f"citations)" if not bad else f"{len(bad)} of {n} dangling",
            details=bad[:30], count=n)

    # -- 5. zero remaining collection tokens ---------------------------
    residue, specimens = [], 0
    for a in arts:
        for t in a.tokens:
            if t.family not in ("FINDING", "UNKNOWN"):
                continue
            if t.fenced or t.in_region:
                specimens += 1
                continue
            residue.append(f"{a.name}:{t.line} {t.raw[:70]}")
    rep.add("zero-collection-tokens", C.PASS if not residue else C.FAIL,
            f"no `[FINDING:` / `[UNKNOWN:` token survives outside a fenced specimen "
            f"({specimens} specimen(s) in the documented grammar, which the token-scope "
            f"rule skips)" if not residue
            else f"{len(residue)} collection token(s) still awaiting rewrite",
            details=residue[:20], count=len(residue))

    rep.finish()


if __name__ == "__main__":
    sys.exit(main())
