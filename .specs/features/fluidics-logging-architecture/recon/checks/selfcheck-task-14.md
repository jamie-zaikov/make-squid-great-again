# Self-check — Task 14: V8 and V10 manual passes, and publish `verification-report.md`

**Task:** 14. Perform the two verification classes no script can discharge, then publish the report.
**Scope of this task:** V8's manual half, V10 over V2's deterministic sample, the three `MANUAL`
outcomes Task 13 left, and `spec-memory/verification-report.md`. Task 15's requirement-coverage
closure is not this task.

Every command run in this task was read-only, apart from the five file writes listed in §7. Nothing was
written outside `.specs/features/fluidics-logging-architecture/spec-memory/`. No hardware, simulator,
in-process run or network access was used.

---

## 1. Sub-task completion

| Sub-task | Status | Where |
|---|---|---|
| 14.1 draw the V2 sample as `v2_anchors.py` computed it, record it verbatim with `k` | done | report §6, `k=124`, n=1,246, 10 claims, re-draw command given |
| 14.2 V10: read each sampled claim's cited line; per-sample verdict; repair mismatches | done | report §6.1 — 10/10 verdicts; 1 defect found and repaired |
| 14.3 V10: `[INFERENCE]` + `basis:` where not readable from the anchor (NFR-2); `map-00 §0` bullets anchored or labelled in place (NFR-2.2); target scoping present and correct (NFR-3) | done | report §6.1 columns and §6.3 |
| 14.4 V8 manual: adversarial read pass; FR-4's `map-01 §4.1` invariance counts agree everywhere | done | report §2, §2.3 |
| 14.5 conflict inside the evidence base → `FLA-E-###`, companion `FLA-F-###` iff `internal-conflict`; never resolved by preference | done | `FLA-E-010`, `Kind = wrong`, no companion owed; report §2.2 |
| 14.6 publish the report with per-class status, both lists, advisory adjudications, V2's limitation, the sample with verdicts, V8 notes, self-check reconciliation | done | `spec-memory/verification-report.md`, §1–§11 |
| 14.7 re-run the scripted set after repair; record the final state | done | report §10, all nine green |
| 14.8 boundary check recorded | done | report §1.2 and §5 |

---

## 2. What the manual passes found

Two defects, neither visible to any script. Both repaired; the second recorded as an erratum because
its origin is the evidence base.

### 2.1 `map-06` cited a blank line as a `print()` site — the wrong-line-that-resolves class

`map-06 §1.1` and `§1.3` cited `sf/software/fluidics/control/selector_valve.py:17` as the `SF@HEAD`
valve-move `print()` site. That line is blank; the call is at `:19`. The two generations place the pair
of calls differently — `fv2` init `:14` / move `:17`, `sf` init `:16` / move `:19` — and the defect is
the **`PINNED` line number carried onto the `sf/` path** inside a claim naming both generations side by
side. It is the mirror image of the instance found in Wave 3, where three artifacts cited
`selector_valve.py:19` as a `print()` site when `:19` is `self.position = port`.

**Why no scripted class could catch it.** The `sf` file is long enough that `:17` resolves, so V2
passed it — the check's own stated limitation biting exactly where the design says it will. The claim
is anchored rather than counted, so no V3 predicate covers it. V4 saw a well-formed anchor. V8's
scripted half groups facts by `(predicate, scope)` and this fact carries no token.

**Method, so it is repeatable.** Every anchor in the set whose claim unit mentions `print()`, stdout,
an emission or a diagnostic had its cited range read and tested for an actual `print(` call: 208
anchors read, 72 landing directly on one, the remainder triaged by hand. Exactly one cited a blank
line. The instrument was a throwaway script in `/tmp`; it is **not** added to `checks/`, because Task
14 is not the harness-building task and a reading aid whose output requires hand triage is not a check.

**Repair: the deliverable.** Both anchors corrected to `:19`. **No erratum**, and that was checked
rather than assumed — `recon-fluidics.md` §2.7 item 1 and §5 both cite `:19` for this tree, so the
evidence base is right and `map-06` mis-transcribed a correct source. `map-08 §2` states this boundary
itself: a defect in the deliverable's own authoring is repaired in the artifact and recorded in its
self-check, which is this paragraph.

### 2.2 `FLA-E-010` — an evidence-base anchor slip the map had silently corrected

`recon-fluidics-v2.md` §9 attributes `print("Temperature read callback failed")` to
`temperature_controller.py:114`; in the pinned tree `:115` carries the call and `:114` is the
`except TypeError as ex:` guarding it. The bullet's other anchor is right (`:80` is the call, `:79` its
`except`), so it is an off-by-one on one of a pair, not a convention of citing the handler.

`map-06 §1.1` and `§2.1` were already using `:115`. NFR-10.1 names that disposition as the forbidden
one — an evidence-base claim established as wrong is recorded "rather than propagating the claim
silently or **dropping it silently**". So the erratum was owed and the map's anchor was already
correct. Appended as `FLA-E-010`, `Kind = wrong`, `Propagation ban = yes`, `Finding = —`; `map-08 §2`'s
standing statement that no row carries `internal-conflict` holds unchanged. Settled against the working
tree by reading two lines, never by preferring a report.

**Distinguished from a framing difference on purpose.** `map-08 §3` records a genuine framing case —
one method cited once `def`-to-`return` and once as its inner loop, "two granularities, both
resolving". This is not that: a single-line citation attached to a quoted literal sitting on the next
line is `FLA-E-002`'s class exactly.

### 2.3 A check caught my own prose, and the artifact was repaired

The paragraph explaining `FLA-E-010` originally spelled the bare superseded literal in prose, outside
the errata row. V2 failed it correctly:

```
FAIL     unresolved [n=1]: 1 anchor(s) resolve to no file
           map-08-evidence-registers.md:212 `temperature_controller.py:114`
FAIL     bare-filename-anchors [n=4]: 4 bare `filename:line` token(s), some outside an errata row
```

**The artifact was repaired, not the check.** The paragraph now describes the form without spelling
it, which is the accompaniment rule working on the artifact that declares it. This is recorded because
it is the one place in this task where I authored the failure myself, and because it demonstrates the
rule has teeth against its own author.

---

## 3. The three inherited `MANUAL` outcomes

None is recorded as a pass without the read that Task 13 §8 said it needed.

| Outcome | Read performed | Verdict |
|---|---|---|
| **V5 (2b)** loss-source-population | `recon-fluidics-v2.md` §9 read in full: 18 top-level items are the sum of three sub-blocks — `Notable individual sites` (5 `-`), `What reaches a file` (4 `N.`), `What is lost` (9 `-`). `map-06 §2.1`'s `bullet <n>` indexes the third, one-to-one and in order, all nine mapped | **pass.** The nine uncited items are not loss classes: five are `print()`-site descriptions belonging to `map-06 §1.1`, four are sinks that *do* persist. And `map-06 §2.1` **already states the convention**, so the check's second branch is discharged too. Recorded in the report as a check-side narrowness (§7 item 5), not an artifact gap. No edit made |
| **V5 (7b)** sink-name set difference | all five distinct source sections read in full — `recon-logging.md` §3a, §7c, §7d; `recon-fluidics.md` §2.7; `recon-fluidics-v2.md` §9 — and each named fluidics sink mapped to an inventory row | **pass, difference empty.** Table in report §3.2. The §3a sinks left out (console, main log, per-acquisition log, worker subprocess log, GUI warning panel, Qt-signal handler, systemd journal) are squid-side system sinks belonging to `map-05 §3` under FR-13, so their exclusion is correct. Two inventory rows carry `new:` for sinks this deliverable discovered, which FR-17 permits |
| **V8 (5)** same-claim-same-anchor | the adversarial read of §2, plus `map-07`'s 112 finding anchors tested against the artifact each `Refs` names | **resolved — one defect (§2.1), consistent elsewhere.** The valve-move print, the most-cited single fact in the set, carries the identical anchor at all seven `{PINNED}` sites. The 14 `map-07` anchors not echoed at their detail site are a register citing one representative anchor at a different granularity, which `design.md` §4.1 permits; four were verified line by line |

---

## 4. Verbatim final state

```
v1_structure.py      Summary: PASS=12 EXIT 0
v2_anchors.py        Summary: PASS=8 EXIT 0
v3_predicates.sh     Summary: PASS=338 FAIL=0 SKIPPED(enum: form, routed to V5)=5 SCOPE-GRAMMAR=0 POPULATION-SCOPE=5 EXIT 0
v4_lint.py           Summary: ADVISORY=3, PASS=13 EXIT 0
v5_registers.py      Summary: MANUAL=2, PASS=12 EXIT 0
v6_refs.py           Summary: PASS=8 EXIT 0
v7_tables.py         Summary: PASS=54 EXIT 0
v8_facts.py          Summary: MANUAL=1, PASS=4 EXIT 0
v9_boundary.sh       Summary: PASS=11 FAIL=0 ADVISORY=2 EXIT 0
```

V5's two `MANUAL` and V8's one `MANUAL` are the three outcomes of §3 and are resolved in the report;
the scripts still report them as `MANUAL` by design, because a script must never record a semantic
judgement as a pass of its own.

## 5. Invariants this task was required not to disturb

| Invariant | Before | After |
|---|---|---|
| `[PREDICATE-COMPLETE …]` site-carried instances / sites | 37 / 36 | **37 / 36** |
| distribution `map-02` 6 · `map-03` 5 · `map-04` 5 · `map-05` 14 · `map-06` 5 · `map-08` 1 · `map-09` 1 | as stated | **unchanged** |
| `[FINDING:` / `[UNKNOWN:` collection tokens outside fences | 0 | **0** |
| findings register last ID | `FLA-F-112` | **`FLA-F-112`** — no finding opened, none renumbered |
| unknowns register last ID | `FLA-U-045` | **`FLA-U-045`** |
| errata register last ID | `FLA-E-009` | **`FLA-E-010`** — appended, nothing renumbered |
| dangling `FLA-*` citations / duplicate IDs | 0 / 0 | **0 / 0** (444 citations, 167 identifiers) |
| `[COUNT …]` tokens deleted | — | **none** |
| checks referenced from CI, `Makefile`, `pyproject.toml` or repo docs | 0 | **0** |
| out-of-feature delta | 0 | **0** |

The one figure that moved is the errata row count, 9 → 10, because a row was **added**. `map-00 §4.1`'s
`[COUNT …]` token re-derives that figure by predicate, so it was updated to match the register it
counts and V3 reproduces it. That is the opposite of correcting a count to fit a claim: the claim
followed the register.

## 6. Judgements I made that a reviewer should check

Recorded rather than buried, because each is a place where I chose one defensible reading.

1. **`map-09 §2.x`'s watchdog anchor was not repaired** (report §6.1 row 10). The claim says "guarded
   by its own `try`" and cites `monitor.py:123`, the handler body; the `try` is at `:120`. I judged it
   a framing difference rather than a defect: `:123` is inside the construct and is the line carrying
   the claim's substance, `map-05 §4` cites the identical anchor for the identical claim so
   same-claim-same-anchor holds, and `map-08 §3` records the precedent for this shape. Tightening one
   site would break the agreement; tightening both is churn for a defensible anchor.
2. **`map-05 §3.1`'s "at the same call sites" was not repaired.** It is true of the call sites and
   false of the line numbers, and it is the sentence under which §2.1's slip survived. It asserts
   nothing wrong, so it is recorded as an observation.
3. **`FLA-E-010` was opened rather than treated as a framing difference.** Reasoning in §2.2. The
   alternative reading — that `:114` cites the `except` deliberately — is contradicted by the same
   bullet citing `:80`, the call, for the parallel case.
4. **No edit was made to `map-06 §2.1`** even though V5(2b) offers "state the numbering convention"
   as a repair, because the convention is already stated there. Adding a second statement would be
   churn and would shift the V2 sample for nothing.
5. **The V8 reading instrument was not added to `checks/`.** Task 12 owns the harness; a reading aid
   whose 145 similarity flags and 136 print-site flags all require hand triage is not a check, and
   adding it would imply a green/red semantics it does not have.
6. **I corrected one claim of my own in the report before publishing.** A draft of report §6.3
   asserted that `map-00 §1.2`'s platform-conditional statements carry `[DERIVED …]` at the point of
   presentation. Checking it showed those occurrences sit in `map-00 §1.4.1` and `§1.4.2` and are
   **specimens** in the notation-definition region, not live claims. The sentence was rewritten to
   state only what was measured — all ten `§0` bullets, with their anchor counts — and to name the
   live instance (`map-05 §4`'s `pythonw-discard` row) instead.

## 7. Files this task changed

| File | Change |
|---|---|
| `spec-memory/map-06-fluidics-observability.md` | `§1.1`, `§1.3`: `sf/…/selector_valve.py:17` → `:19` (two sites) |
| `spec-memory/map-08-evidence-registers.md` | `§2`: `FLA-E-010` row appended; a paragraph recording that the verification pass opened it; the literal-accompaniment paragraph extended, then repaired per §2.3 |
| `spec-memory/map-00-index.md` | `§4.1`: errata row count and its `[COUNT …]` token 9 → 10 |
| `spec-memory/verification-report.md` | created |
| `spec-memory/checks/selfcheck-task-14.md` | this file |

`map-01`, `map-02`, `map-03`, `map-04`, `map-05`, `map-07`, `map-09`, all nine check scripts,
`_common.py`, `table-spec.json`, `tree-baseline.md` and `lint-adjudications.tsv` are **unchanged**. No
check was weakened, no advisory predicate altered, no completeness word silenced, and no `[COUNT …]`
token deleted.

## 8. Left for Task 15

The revision guard binds the deliverable to a HEAD SHA (report §7 item 7). The commit that carries this
task's output will re-block V2 and V3 until `map-00 §2.1` is re-derived, so **Task 15.7's final re-run
must run after the last commit of the feature, not before it.** This is the second task in a row to
record that; it is the guard working as designed, not a defect.
