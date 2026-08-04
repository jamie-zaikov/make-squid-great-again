# Self-check — Task 15: Requirement-coverage closure

**Task.** Final audit. Walk every requirement identifier in `requirements.md`, confirm each is
discharged by the artifact set **as built** and verified by a check class that **ran**, confirm the two
deliberate placements, confirm §2.14's site list exhaustive, re-confirm the boundary, and re-run V1–V9.

**Deliverable.** `spec-memory/verification-report.md` §12 (appended). Sub-task 15.5 and the task's
**Files** line both name `verification-report.md` (modify), so the coverage record was appended there
rather than written to a separate file. No second copy exists — one record, one place.

**Files this task changed.** Two, both under `spec-memory/`:

| File | Change |
|---|---|
| `spec-memory/verification-report.md` | §12 appended (§12.1–§12.9); 687 → **1,097** lines, +410 |
| `spec-memory/checks/selfcheck-task-15.md` | this file |

No `map-*.md` artifact was touched. No check script, `table-spec.json`, `tree-baseline.md` or
`lint-adjudications.tsv` was touched. No register row was edited, no identifier renumbered, no
`[COUNT …]` token deleted, no completeness word silenced, no check weakened or narrowed.

---

## 1. Sub-task 15.1 — population derived mechanically

| Predicate | Result |
|---|---|
| `rg -n '^#{3,4} (FR\|NFR)-[0-9.]+' requirements.md \| wc -l` | 106 |
| the same, `-o` + `sort -u \| wc -l` | 106 — no duplicate |
| `rg -n '^#{3,4} FR-[0-9.]+'` / `NFR-` | 87 / 19 |
| top-level only (`-[0-9]+:`) | 24 FR, 10 NFR |

**106**, derived not assumed. 24 + 63 = 87 FR; 10 + 9 = 19 NFR. No identifier is malformed (no trailing
dot, no gap in the top-level sequences `FR-1`…`FR-24`, `NFR-1`…`NFR-10`).

**PASS.**

## 2. Sub-task 15.2 — discharge and verification per identifier

**(a) Against the design traceability table.** Row set extracted from `design.md:917-1023` by
`rg -o '^\| ((FR|NFR)-[0-9.]+) \|'`: **106 rows, 106 unique**. Both `comm` directions against the
requirements population are **empty** — nothing unplaced, nothing invented. **PASS.**

**(b) Sections exist as built.** Every `map-NN §x.y` in the Component column was resolved against the
numbered headings of the ten artifacts: **zero unresolvable**. The 28 rows naming no section were
checked in their own terms — 14 conventions each located in `map-00 §1.2`/`§1.3`/`§1.4`/`§1.5`/`§1.6`/
`§1.7`/`§1.8`, and 14 column discharges each confirmed present **with a constraint** in
`table-spec.json` (13 of 14 carry a closed vocabulary or a conditional beyond non-blank). **PASS.**

**(c) Verifying check class per identifier.** Derived from the harness as it runs, not asserted:
`table-spec.json`'s own `requirements` tags for V7 (67 identifiers), a per-section anchor/token census
for V2 and V3, and each script's printed rule set for V1 and V4–V9. **All 106 have at least one class.**

**One correction made during this task, before publication.** A first draft of the §12.3 table claimed
V3 coverage for FR-2.2, FR-6, FR-6.1, FR-7 and FR-7.1, and V2/V3 coverage for FR-1.6 and FR-13.1. The
per-section census contradicted all seven: `map-01 §1.3`, `map-02 §2.1`–`§2.2`, `§2.3`, `§3.1` and
`§3.2` carry **no** executable token, and `map-00 §2` / `map-05 §3.0` carry no `path:line` anchor. The
rows were corrected to what the census supports (V2 + V6 for the `map-02` rows, V4 (a) for FR-6.1, the
V2/V3 **revision-guard clause** rather than generic V2/V3 for FR-1.6, V7's column constraint alone for
FR-13.1) rather than left as an over-claim. This is recorded because the failure mode 15.2 exists to
catch is exactly an asserted verification that does not exist.

**PASS**, with the four advisory/manual-only discharges and two harness gaps named below rather than
absorbed.

## 3. Sub-task 15.3 — the two deliberate placements

| Placement | Confirmation as built |
|---|---|
| FR-12 and FR-14.3 share one evidence-kind token pair | `map-00 §1.4.1` families **5** and **6** are tagged `(FR-12, FR-14.3)` in the table itself; `map-00:260-264` states they are one complementary pair under one lint rule. No competing notation exists set-wide. FR-12's use: `map-05 §2.1`'s per-platform path row carries `[DERIVED: …]`, and the section states no attribute is `MEASURED`. FR-14.3's use: `map-05 §4`'s `Evidence kind` column, `[DERIVED: …]` on all 15 rows. One rule verifies both — `V4 (j) platform-rows-labelled [n=2]`, PASS |
| FR-1.2 satisfied redundantly | Both discharges physically present. `map-00 §0` exists (V1 `map-00-sections`) and its opening sentence cites FR-1.2. `map-00 §1.1`'s table puts `map-01-divergence.md` at order 2 — first among the **subject** artifacts — and the paragraph below names FR-1.2 and NFR-3.1 as the reason |

**PASS.** Recorded correction: FR-12 is **not** discharged by convention — its Component is the section
`map-05 §2.1`. What it shares with FR-14.3 is the notation, not the placement.

## 4. Sub-task 15.4 — §2.14's site list

| Quantity | Predicate | Derived |
|---|---|---|
| token instances, set-wide | `rg -o '\[PREDICATE-COMPLETE:' map-0*.md \| wc -l` | 41 |
| in `map-00`'s definition region (`§1.4`, `:189-:438`) | same, restricted to `map-00` | 4 (`:216`, `:254` grammar specimens; `:362`, `:369` inside fences) |
| site-carried instances | 41 − 4 | **37** |
| sites | distinct (artifact, nearest preceding numbered heading) pairs holding ≥ 1 instance | **36** |
| design mandatory-site rows | `awk 'NR>=393 && NR<=428' design.md \| rg -c '^\| .map-'` | **36** |

Per artifact: `map-02` 6 · `map-03` 5 · `map-04` 5 · `map-05` 14 · `map-06` 5 · `map-08` 1 ·
`map-09` 1 = 37. `map-01`, `map-07`: none. The single divergence is `map-04 §5.1`, two tokens at
`:322`/`:323`, exactly as §2.14 predicts (37 − 36 = 1); no other site carries two.

**Set comparison: identical up to one granularity refinement.** The design row reads `map-09 §2`; the
token as built sits at `map-09 §2.1`, the overlap-triage table's caption — which is where §2.14's own
**Placement** rule puts it. Same population, stricter position. Recorded as a refinement, **not** as a
missing site and **not** as a row the table gained.

**Which is correct — 36/37, and the design.** E1's three-outcome rule permits the table to gain a row
during authoring; this closure establishes it did not need to. `lint-adjudications.tsv` records **0
`discovered-population`** outcomes across its 13 entries — the only outcome that would have incremented
the totals. `V4 (k1)` re-derives the invariant independently: `36/36 sites … 37/37 instances`, plus
`no-stray-token [n=0]`. The no-claim allowlist is accounted for by the same two clauses plus
`(k2) [n=0]`. **PASS.**

## 5. Sub-task 15.5 — partial discharges named, silence not treated as coverage

Four discharges rest on an advisory census or a read pass with **no non-advisory scripted class**, and
are named individually in §12.3 and tabulated in §12.3's follow-up table: **FR-1.4** (prose
attribution — a limitation the deliverable states at the point of its own discharge, `map-00 §1.2`),
**FR-21.2** (imperative half), **FR-21.3** (secret-value entropy census), **NFR-2.2** (V10 manual only).
Three further identifiers inherit a `MANUAL` clause already resolved by a recorded read pass: FR-17
(V5 7b → §3.2), FR-18 (V5 2b → §3.1), NFR-10 (V8 5 → §2.2).

Twenty-four identifiers rest on a single class. Each was inspected; in every case the single class is
the whole of what the discharge form admits (a closed vocabulary on a mandatory column, a dense
identifier sequence, a provenance-line count). Listed in §12.3, not hidden in a total.

**Two obligations no scripted class reaches, discharged by running the missing check (§12.6):**

| Obligation | Why no class reaches it | Result here |
|---|---|---|
| NFR-8, ≤ 10-word annotation pointers | `table-spec.json` constrains `map-09 §1`'s `annotation pointer` as `non_blank` only; no constraint kind expresses a word limit | 6 rows, word counts 8/6/9/7/7/6 — **max 9, limit 10, PASS** |
| NFR-8, no copied requirement bodies | untested by any class | 12-word shingle overlap between the ten artifacts and all three sibling `requirements.md` files — **0 shared verbatim runs, PASS** |

Both are labelled in §12.3's check column as verified **only** at §12.6, so a reader re-running the
harness is not misled into thinking a script reproduces them.

**PASS.**

## 6. The four observations carried in from the Task 8/9 validation

| # | Handling | §12.7 verdict |
|---|---|---|
| 1 | `selfcheck-task-08.md:54` records `map-06 §2.3`'s token at 259; it is at **262** | **Not a transcription slip.** The table's other four entries (25, 102, 191, 216) are still exact and only the last drifted, by +3 — the signature of an insertion between `:216` and the token, which is where Task 9 put `FLA-F-104` (`:235`) and `FLA-F-107` (`:241`). `spec-memory/` is gitignored so the original cannot be re-derived; recorded as **superseded by Task 9's rewrite**. Informational table, consumed by no check; the count it reports (5 sites / 5 instances in `map-06`) is still correct. **No erratum opened** — `FLA-E-###` records defects in the *evidence base*, and a self-check log is neither that nor a `map-*.md` |
| 2 | `selfcheck-task-08.md:259-260`'s `grep -c 'FLA-' → 0` no longer reproduces; `map-06` holds **21** | Recorded as **superseded, not rot.** True when written — the line says so on its face ("Task 9 allocates"), and Task 9 then did it. All 21 resolve: `V6 citation-resolution [n=444]` |
| 3 | `map-00`'s 3 collection-token literals inside `§1.5` | Confirmed and **recorded so a later reader does not "fix" it**, with `checks/v6_refs.py:8-19` quoted: the ID-resolution scan skips neither fences nor the region (a dangling ID inside a fence is a real defect); the zero-remaining assertion does skip both. Literals at `:484`, `:485`, `:493`, all inside the fences `:483-:486` / `:491-:494`. Narrowing the ID scan or widening the residue scan would each **weaken a check** |
| 4 | `FLA-U-045` is `in-scope` yet carried forward | **Recorded as deliberately open, with the reason.** The determination is already stated at `map-06 §1.1:72-76`. It cannot be `resolved`: `map-08 §1:18-27` defines `resolved` as closed by **new evidence** and forbids an inference in `Resolution evidence` (FR-22.2, NFR-6) — and what settles this is a judgement about the deliverable's own vocabulary, with both underlying facts already anchored. Not `superseded` either: the premise still holds. **Closing it would be the defect.** No register cell changed; `map-08 §1` still ends at `FLA-U-045` |

**PASS.**

## 7. Sub-task 15.6 — boundary

`V9 (a)`: `32 baseline entries, 0 entry/entries new or changed, all under
.specs/features/fluidics-logging-architecture/`. `V9 (b)`: 6 recorded blob hashes re-derived with
`git hash-object` (never `-w`) and **identical** — the three root notes (`3d96c43d`, `f69e7b4b`,
`073ecd3c`, re-hashed at their relocated `research/` paths) and the three sibling `requirements.md`
files (`ad90b502`, `628cf4f7`, `dac26a0f`).

**One honesty note recorded in §12.8.** Sub-task 15.6 asks that this feature's `requirements.md`,
`design.md` and `scope.md` be confirmed byte-unchanged *"verified against `checks/tree-baseline.md`"* —
but the baseline records content hashes for only the six paths of its `§3`/`§4`, and those three are not
among them. The verification was therefore performed by a different route and reported as such rather
than claimed from a check that does not cover it: all three (and `tasks.md`) are now tracked, each is
identical to its `HEAD` blob (`git diff --quiet HEAD` clean), the only commits touching them are
`73c1e3ba` and `72896233`, and every mtime (2026-07-29 11:14 / 2026-07-30 17:10 / 2026-07-30 16:18 /
2026-07-30 14:19) **predates the baseline capture** (2026-07-31 11:21).

Task 15 modified neither those files nor any `map-*.md`. **PASS.**

## 8. Sub-task 15.7 — final V1–V9 run

Run from `/tmp` after §12 was appended, so the coverage claim is made against the verified set:

```
v1_structure.py      Summary: PASS=12                                                                                EXIT 0
v2_anchors.py        Summary: PASS=8                                                                                 EXIT 0
v3_predicates.sh     Summary: PASS=338 FAIL=0 SKIPPED(enum: form, routed to V5)=5 SCOPE-GRAMMAR=0 POPULATION-SCOPE=5 EXIT 0
v4_lint.py           Summary: ADVISORY=3, PASS=13                                                                    EXIT 0
v5_registers.py      Summary: MANUAL=2, PASS=12                                                                      EXIT 0
v6_refs.py           Summary: PASS=8                                                                                 EXIT 0
v7_tables.py         Summary: PASS=54                                                                                EXIT 0
v8_facts.py          Summary: MANUAL=1, PASS=4                                                                       EXIT 0
v9_boundary.sh       Summary: PASS=11 FAIL=0 ADVISORY=2                                                              EXIT 0
```

Identical to `verification-report.md` §10 in every field. The `§7` item 7 revision guard is working
rather than tripped: the parent HEAD moved to `72896233` and V2's `revision-guard` PASSES because
`map-00 §2.1` records `7289623335a3053427eea5451610f4314f88e92e`, matching the live tree. The
consequence — that `design.md`'s FR-1.6 row still names the superseded `e34dec3d` while the deliverable
names the current SHA — is recorded in §12.8; `design.md` is frozen and was not corrected for it.

Re-derived at close: `wc -l` = **5,129** over ten artifacts (`map-00` 864 · `map-01` 437 · `map-02` 680
· `map-03` 520 · `map-04` 410 · `map-05` 676 · `map-06` 298 · `map-07` 377 · `map-08` 324 · `map-09`
543); **112** findings, **45** unknowns, **10** errata, dense from 001; **167** identifiers, none
duplicated; **444** citations, all resolving.

**PASS.**

## 9. Disagreements with figures recorded elsewhere

Stated rather than reconciled silently. None is a defect in the deliverable.

| Figure as handed to this task | Re-derived | Disposition |
|---|---|---|
| `map-00` 816 lines, `map-02` 676, `map-08` 304 | **864**, **680**, **324** | The three per-file figures are stale; the **total 5,129 is correct** and `verification-report.md §1` states it correctly. The deltas (+48, +4, +20) are Task 14's own repairs plus Task 11/13 edits |
| V2 anchors 2,244 | **2,249** | `verification-report.md §1.1` and `§10` both already say 2,249; 2,244 is a slip in transit |
| "`design.md` records FR-12 … as satisfied by *convention* rather than by a section" | FR-12's Component is the section `map-05 §2.1` | The deliberate placement is that FR-12 and FR-14.3 share a **notation**, not that either is convention-discharged. §12.4 states the correction |
| Note 1 characterised as "a transcription slip" | +3 line drift with the four earlier entries still exact | Recharacterised as **superseded by Task 9's rewrite** — same category as note 2 |

## 10. Boundary, method, and what was not done

- **Read-only throughout.** Every command was `rg`, `wc`, `sed`, `awk`, `git log`/`git ls-files`/
  `git hash-object`/`git diff --quiet`/`git rev-parse`, `python3` over local files, and the nine
  harness scripts. No hardware, no simulator, no in-process run of the subject system, **no network
  access** — no `git fetch`/`pull`/`clone`/`ls-remote`, no `curl`, no `wget`. `V9 (c3a)` re-confirms
  zero fetch-family occurrences in the set.
- **No check weakened.** No predicate was narrowed, no threshold moved, no advisory rule silenced, no
  adjudication ledger entry added or removed.
- **Invariants undisturbed.** 36 sites / 37 instances, 0 stray tokens, 0 collection-token residue
  outside fences, 0 dangling `FLA-*`, all re-derived post-append.
- **Append never renumber.** `map-07` ends at `FLA-F-112`, `map-08 §1` at `FLA-U-045`, `map-08 §2` at
  `FLA-E-010` — unchanged, because Task 15 edited no register.
- **Not done, deliberately:** no gap was repaired by asserting coverage. The two harness gaps (§12.6)
  were closed by *running* the missing check; the one open unknown (§12.7 note 4) was left open with the
  convention that keeps it open quoted; the one design/as-built divergence (§12.4/§12.5, `map-09 §2`
  versus `§2.1`) was recorded as a refinement rather than silently normalised in either direction.

**Overall: PASS.** Every FR-1…FR-24.2 and NFR-1…NFR-10.1 identifier has a recorded discharging
artifact section that exists as built and a recorded verifying check class that ran. Every partial
discharge is named with its reason and its evidence. §2.14's site list is confirmed exhaustive at
36/37. The final V1–V9 run is green at exit 0 and the boundary check passes.
