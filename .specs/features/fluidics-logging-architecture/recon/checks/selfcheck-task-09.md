# Self-check — Task 9: `map-07-findings-register.md` and the `FLA-F-###` allocation

Read-only checks run by Task 9's author over its own output. Every figure below was derived with a
`grep -c`, `wc -l` or `rg -c` **at the moment it was recorded**, and each assertion states the literal
command. Commands run from `.specs/features/fluidics-logging-architecture/spec-memory/` unless a path
says otherwise; predicates copied into deliverable tokens run from the parent repository root, because
that is where `map-00 §1.3`'s path roots resolve.

Verdict: **PASS**, with five disclosures in §J that a reviewer should read as part of the verdict
rather than after it — three deliberate deviations from "rewrite tokens and change nothing else", one
defect in this task's own rewrite script that verification caught, and one repair round after review.

**Revision note.** §I and §J5 were re-derived after a post-review repair: two *bracketed mentions* of
the `PREDICATE-COMPLETE` family, in prose denying a completeness claim, were rewritten bracket-free.
Every figure in this log is the value at the time of that final derivation.

---

## A. Collection — the raw census, and the reconciliation against the brief

Command, run over the six subject artifacts:

```
grep -oh '\[FINDING: [a-z0-9-]*\]' map-0[1-6]*.md | wc -l          -> 125
grep -oh '\[FINDING: [a-z0-9-]*\]' map-0[1-6]*.md | sort -u | wc -l -> 110
```

Per artifact, before the rewrite:

| Artifact | `FINDING` tokens | `UNKNOWN` tokens |
|---|---|---|
| `map-01-divergence.md` | 6 | 2 |
| `map-02-fluidics-device-layer.md` | 22 | 1 |
| `map-03-fluidics-orchestration.md` | 18 | 2 |
| `map-04-squid-integration.md` | 20 | 1 |
| `map-05-system-logging.md` | 39 | 2 |
| `map-06-fluidics-observability.md` | 20 | 1 |
| `map-08-evidence-registers.md` | 0 | 0 |
| **Total** | **125** | **9** |

Both columns are derived, not transcribed. The `UNKNOWN` figures come from a fence-aware pass that
counts `[UNKNOWN:` per file: `map-01` 2, `map-02` 1, `map-03` 2 (both at `§2.4`), `map-04` 1, `map-05` 2,
`map-06` 1 — **9**, which is the number of rows appended to `map-08 §1` in §F.

**Fence check.** No collected token was a specimen. A fence-aware pass over the six artifacts found
`125` `FINDING` tokens and `0` of them inside a fenced block, so every one is a live instance and none
was skipped under `map-00 §1.4`'s token-scope rule.

**Reconciliation against the brief's census — agreement on every figure.**

| Figure | Brief | Derived here | Agree |
|---|---|---|---|
| `FINDING` token instances across the six artifacts | 125 | 125 | yes |
| distinct slugs | 110 | 110 | yes |
| slugs used exactly twice | 15 | 15 | yes |
| `UNKNOWN` tokens to append | 9 | 9 | yes |

The fifteen twice-used slugs, derived rather than transcribed, with the two sites of each:

| Slug | Sites |
|---|---|
| `eta-missing-config-key` | `map-03 §1.2`, `map-03 §2.2` |
| `fluidics-package-creates-no-logger` | `map-06 §1.1`, `map-06 §2.1` |
| `fluidics-run-not-reproducible-from-metadata` | `map-06 §2.1`, `map-06 §2.3` |
| `mcu-telemetry-decoded-then-discarded` | `map-02 §4.1`, `map-06 §2.1` |
| `measurement-csv-path-and-timestamp-unfit` | `map-02 §4.3`, `map-06 §2.1` |
| `models-layer-logs-into-void` | `map-05 §3.1`, `map-05 §4` |
| `no-correlation-identifier-on-fluidics-output` | `map-06 §2.1`, `map-06 §2.2` |
| `qt-logging-handler-never-attached` | `map-05 §1.1`, `map-05 §3.1` |
| `run-acquisition-no-logger` | `map-05 §3.1`, `map-05 §4` |
| `tecan-debug-log-dead-by-default` | `map-05 §4`, `map-06 §2.1` |
| `telemetry-persistence-default-off-and-unreachable` | `map-02 §4.3`, `map-06 §2.1` |
| `traceback-print-exc-bypasses-log-files` | `map-05 §3.1`, `map-05 §4` |
| `watchdog-logs-unpersisted` | `map-05 §3.1`, `map-05 §4` |
| `worker-log-misrouted-to-user-log-dir` | `map-05 §3.1`, `map-05 §4` |
| `xeryon-driver-no-logger` | `map-05 §3.1`, `map-05 §4` |

Each collapsed to **one** row whose `Refs` cell names both sections. `125 - 110 = 15` is exactly the
duplicate surplus, so no third occurrence of any slug exists.

## B. The allocation ordering rule, stated so it is reproducible

**Rule.** One identifier per distinct slug, allocated in a single pass in **artifact reading order** —
`map-01`, `map-02`, `map-03`, `map-04`, `map-05`, `map-06`, the order of `map-00 §1.1` — and within each
artifact by the **line of first appearance**. A slug that recurs takes the identifier its first
appearance earned; later sites are rewritten to that same identifier. Numbers are assigned densely from
`FLA-F-001` upward, skipping the slugs routed to the errata register, so the `FLA-F` sequence is
contiguous with no reserved gaps.

The rule is deterministic and re-runnable: given the six files at these revisions, re-running the pass
reproduces the identical mapping. The number is semantically inert (`map-00 §1.5`) — it encodes no
severity, no target and no class.

**Mapping arithmetic:**

```
distinct slugs collected                 110
  routed to the errata register (§C)     - 3
  allocated an FLA-F-###                 = 107   -> FLA-F-001 .. FLA-F-107
  opened without a token (§E)            + 1     -> FLA-F-108
register rows written                    = 108
```

```
grep -c '^| `FLA-F-' map-07-findings-register.md     -> 108
```

Identifier set equals `FLA-F-001`…`FLA-F-108` exactly, no duplicate, no gap:

```
python3 (set comparison against ['FLA-F-%03d'%n for n in range(1,109)])  -> True
```

**Range allocated: `FLA-F-001` … `FLA-F-108`.**

**The 110 to 108 delta, stated for Task 15's coverage closure.** It is not one adjustment but two, in
opposite directions, and they nearly cancel:

```
110 distinct slugs collected
 -3  routed to the errata register, so no FLA-F-### was minted for any of them:
       first-failure-mode-misattributed-in-evidence-base   -> FLA-E-004  (CF-2, erratum pre-existing)
       evidence-base-undercounts-double-prefix-sites       -> FLA-E-008  (appended by this pass)
       evidence-base-overstates-absence-of-declarative-config -> FLA-E-009 (appended by this pass)
 =107 token-bound findings, FLA-F-001 .. FLA-F-107
 +1  FLA-F-108, opened with no collection token to satisfy FR-21.1's assert-only-validation
       class after the sub-task 9.4 re-read (§E)
 =108 register rows
```

So `110 - 3 + 1 = 108`. Every one of the 110 slugs is accounted for — 107 became a finding, 3 became
errata — and the register holds one row more than the token population because FR-21.1 mandates a class
the tokens did not cover. The count of *slugs* and the count of *rows* are different populations and
should not be reconciled as though they were one.

## C. CF-2 and the errata routing — three slugs, not one

Carry-forward item CF-2 named one slug as errata-bound. The collection pass found **three**, each
declared errata-bound *by the artifact that emitted it*. NFR-10.1 routes a wrongly established
evidence-base claim to `map-08 §2`, not to a defects register, so none of the three received an
`FLA-F-###`.

| Slug | Emitted at | Routed to | Erratum existed already? |
|---|---|---|---|
| `first-failure-mode-misattributed-in-evidence-base` | `map-01 §2` | `FLA-E-004` | **yes** — Task 7 opened it and its `map-08 §2` cross-reference paragraph already states that the findings pass resolves this slug to it and mints no `FLA-F-###` |
| `evidence-base-undercounts-double-prefix-sites` | `map-05 §1.3` | `FLA-E-008` | no — appended by this pass |
| `evidence-base-overstates-absence-of-declarative-config` | `map-05 §6.4` | `FLA-E-009` | no — appended by this pass |

CF-2's "done when" is satisfied for the first: the slug resolves to `FLA-E-004`, no `FLA-F-###` was
minted for it, and CF-2's both-warranted clause was considered and declined — `map-08 §2` already
records that no code consequence is claimed alongside the source error, and `map-01 §2.1` point (a)
states the real first failure as part of the incompatibility table rather than as a separate defect.

For the second and third, the arguments are recorded at `map-07 §2.3` and in the new paragraph in
`map-08 §2`. Both new rows **transcribe** an adjudication `map-05` had already made first-hand against
the tree — `§1.3`'s count token and site enumeration, `§6.4`'s override anchors — rather than
adjudicating anything here. Both are `Kind = wrong`, so `map-08 §2`'s standing statement that no row
carries `Kind = internal-conflict` holds and neither owes a companion finding. `FLA-E-008` has a
companion *code* defect, `FLA-F-067`, which is a finding on its own footing; the erratum corrects only
the figure. This is disclosed as a scope extension in §J.

```
grep -c '^| `FLA-E-' map-08-evidence-registers.md    -> 9      (was 7)
```

## D. Column, vocabulary and blank-cell validation over `map-07 §2.2`

A single scripted pass over the 108 rows, splitting each on ` | ` and asserting per column.

| Assertion | Result |
|---|---|
| every row has exactly 11 columns | pass (108/108) |
| `ID` unique, zero-padded, contiguous from `FLA-F-001` | pass |
| `Title` non-blank and at most twelve words | pass (longest 12) |
| `Class` drawn from the vocabulary **printed in `map-07 §1.1`** | pass; 25 values printed, 25 distinct, 23 used |
| `Target` exactly one of `PINNED` / `SF@HEAD` / `BOTH` / `SQUID-SIDE`, no blanks (FR-21.4) | pass |
| `Anchor` is a backticked `path:line` under `map-00 §1.3`, or an `[ABSENT …]` token | pass (102 `path:line` anchors, 6 absence tokens) |
| `Consequence` non-blank on every row | pass (108/108; shortest 212 characters, longest 575) |
| no row carries a `Severity` value with a blank or token-thin `Consequence` | pass — this is FR-21's "no entry classified by severity alone" |
| `Severity` in `high` / `medium` / `low` / `—` | pass (values used: `high`, `medium`, `low`) |
| `Verification` from its closed set | pass (`static-read` and `derived-semantics` only) |
| `Forwarded` in `no` / `forwarded:security` | pass (one `forwarded:security`) |
| `Status` `open` or `withdrawn:<reason>` | pass (all `open`) |
| `Refs` carries at least one `map-NN §x.y` | pass |
| every `[INFERENCE]` in a `Consequence` is accompanied by `basis:` | pass (12 rows carry one) |

**`Severity` is never the classification.** The strongest form of this check is not "`Severity` is
populated" but "no row leans on it". Every one of the 108 `Consequence` cells is a sentence naming an
observable effect; the shortest is 212 characters. A row could be re-read with the `Severity` column
deleted and lose no information about what the defect does.

## E. FR-21.1 mandatory-class coverage, by set difference over the printed vocabulary

The mandatory set is the **first eight** values printed in `map-07 §1.1`, taken positionally, as
`design.md` §4.1 fixes. Derived row counts:

| Mandatory class | Rows |
|---|---|
| `raising-stub` | 1 |
| `thread-never-started` | 2 |
| `inverted-branch` | 2 |
| `unreachable-branch` | 2 |
| `assert-only-validation` | 1 |
| `unreachable-capability` | 15 |
| `unrunnable-script` | 2 |
| `missing-config-key` | 3 |

Set difference `mandatory - classes_used` = **empty**. Each of the eight has at least one row.

**One class needed the sub-task 9.4 re-read, and the outcome is recorded either way.** The first pass
over the collected slugs left `assert-only-validation` **empty**. Sub-task 9.4 treats that as a signal
to re-read the subject artifacts, not as licence to invent a row. The re-read found the defect already
established, anchored and given an observable consequence at `map-02 §1.4` — two rows of the
robustness-property table, frame-length validation and command-argument validation, each an `assert`,
each recorded as removed under an optimised interpreter — carrying **no** collection token. `FLA-F-108`
records that existing anchored claim; its `Refs` cell points at `map-02 §1.4`. Nothing was added to
`map-02`: this task's mandate over that file is the mechanical rewrite alone. Had the re-read found
nothing, this log would say so and the class would have stayed empty rather than gaining a fabricated
row.

**`source-conflict` obligation (NFR-10).** Sub-task 9.4 also requires a `source-conflict` row for every
`Kind = internal-conflict` erratum. `map-08 §2` states that no row it carries has that kind — including
the two appended in this pass, both `Kind = wrong` — so the obligation is discharged with zero rows
owed. `FLA-F-001` is a `source-conflict` on independent grounds: the evidence base and the tree
disagree about a tree-size figure and neither is preferred.

**Two vocabulary values carry no row:** `oi-contradiction` and `note-contradiction`. Neither is
mandatory, and both belong to `map-09`'s reconciliation passes, which append to this register.

## F. The append to `map-08 §1` — nine rows, append-only

`FLA-U-037` … `FLA-U-045`, continuing after the highest existing identifier `FLA-U-036`. Allocation
order is the same rule as §B: artifact reading order, then first appearance.

| ID | Raised at | `Obtainability` |
|---|---|---|
| `FLA-U-037` | `new:map-01 §1` | `blocked:out-of-repo` |
| `FLA-U-038` | `new:map-01 §1.4` | `blocked:NFR-4.1` |
| `FLA-U-039` | `new:map-02 §4.1` | `blocked:out-of-repo` |
| `FLA-U-040` | `new:map-03 §2.4` | `blocked:out-of-repo` |
| `FLA-U-041` | `new:map-03 §2.4` | `blocked:out-of-repo` |
| `FLA-U-042` | `new:map-04 §5.3` | `blocked:out-of-repo` |
| `FLA-U-043` | `new:map-05 §6.4` | `blocked:out-of-repo` |
| `FLA-U-044` | `new:map-05 §6.4` | `blocked:NFR-4` |
| `FLA-U-045` | `new:map-06 §1.1` | `in-scope` |

```
grep -c '^| `FLA-U-' map-08-evidence-registers.md    -> 45     (was 36)
```

| Assertion | Result |
|---|---|
| no existing row renumbered — `FLA-U-001`…`FLA-U-036` byte-identical in ID, and the nine are strictly appended after the last of them | pass |
| every new row carries `Source` prefixed `new:` (FR-22.3) | pass (9/9) |
| every new row is `carried-forward`, so `Resolution evidence` and `Superseded by` are `—` and `What would resolve it` and `Obtainability` are populated | pass (9/9) |
| `Obtainability` from its closed set | pass |
| `Refs` names the section that raised it | pass (9/9) |
| `map-03 §2.4`'s FR-10.2 cross-link resolves | pass — its lead-in already pointed at `map-08 §1`, and the two tokens are now `FLA-U-040` and `FLA-U-041`, both resolving to rows |

**Two derived figures inside `map-08 §1` had to be corrected, because appending rows made them false.**
Re-derived after the append, not carried:

```
python3 (tally over the FLA-U- rows)
  rows 45 | superseded 2 | resolved 3 | carried-forward 40
  in-scope 12 | blocked:NFR-4 9 | blocked:out-of-repo 17 | blocked:NFR-4.1 2   (12+9+17+2 = 40)
```

`map-08 §1` said "carries **36** rows … two questions are new" and "the remaining 31 are
`carried-forward`. Of those 31, 11 … 8 … 11 … 1". Both sentences now state the re-derived figures.
This is a change beyond a token rewrite and is disclosed in §J.

## G. The rewrite pass — terminal zero-token assertion

```
grep -c '\[FINDING:\|\[UNKNOWN:' map-01-divergence.md              -> 0
grep -c '\[FINDING:\|\[UNKNOWN:' map-02-fluidics-device-layer.md   -> 0
grep -c '\[FINDING:\|\[UNKNOWN:' map-03-fluidics-orchestration.md  -> 0
grep -c '\[FINDING:\|\[UNKNOWN:' map-04-squid-integration.md       -> 0
grep -c '\[FINDING:\|\[UNKNOWN:' map-05-system-logging.md          -> 0
grep -c '\[FINDING:\|\[UNKNOWN:' map-06-fluidics-observability.md  -> 0
grep -c '\[FINDING:\|\[UNKNOWN:' map-07-findings-register.md       -> 0
grep -c '\[FINDING:\|\[UNKNOWN:' map-08-evidence-registers.md      -> 0
grep -c '\[FINDING:\|\[UNKNOWN:' map-00-index.md                   -> 3
```

The three in `map-00` are the documented grammar: two specimens in the `§1.5` protocol fence and one
worked example in the same fence. A fence- and region-aware pass over the whole glob reports **zero**
live collection tokens, which is V6's terminal assertion.

`map-07` and `map-08` reached zero the hard way rather than by exemption. Both needed to *discuss* the
collection protocol, and the first drafts wrote `[FINDING: <slug>]` and `[FINDING: …]` in prose. Those
are mentions under `map-00 §1.4`'s shape (iii), so a rule-following check would skip them — but the
same section requires prose naming a payload-less family to write it **without brackets**, and the same
reasoning applies to a family whose payload has been elided. All four were rewritten to a backticked
`FINDING` with no brackets, so the assertion holds on the strict reading as well as the lenient one and
no reviewer has to adjudicate a mention.

**Substitution counts.** 125 `FINDING` tokens rewritten (122 to an `FLA-F-###`, 3 to an `FLA-E-###`)
and 9 `UNKNOWN` tokens rewritten. Identifier citations now present per artifact:

| Artifact | `FLA-F-` | `FLA-U-` | `FLA-E-` |
|---|---|---|---|
| `map-01-divergence.md` | 5 | 2 | 3 |
| `map-02-fluidics-device-layer.md` | 22 | 1 | 0 |
| `map-03-fluidics-orchestration.md` | 18 | 2 | 0 |
| `map-04-squid-integration.md` | 20 | 1 | 0 |
| `map-05-system-logging.md` | 37 | 2 | 2 |
| `map-06-fluidics-observability.md` | 20 | 1 | 0 |
| **Total `FLA-F-` citations** | **122** | | |

`122 = 125 - 3` — the three errata-routed occurrences. `map-01`'s three `FLA-E-` citations are the one
this pass wrote (`FLA-E-004`) plus two pre-existing `FLA-E-001` citations at `:166` and `:425`, which
this pass did not touch.

**Rewrite form.** `[FINDING: <slug>]` became a backticked identifier in place, which is exactly right
inside a `Findings` table cell and terse but unambiguous at the end of a prose sentence.
`[UNKNOWN: …]` became one uniform sentence, `Carried as `FLA-U-###` in `map-08 §1`.`, because the
question text itself moved to `map-08 §1` and a bare identifier on its own line would leave the prose
dangling. One template, applied nine times.

## H. Identifier resolution and uniqueness across the whole set

```
python3 (extract every FLA-[FUE]-\d{3} citation in map-*.md; extract every register ID cell)
  register rows total        162   (F 108, U 45, E 9)
  distinct identifiers cited 162
  unresolved citations         0
  duplicate ID cells           0
  contiguous F-001..F-108   True
  contiguous U-001..U-045   True
  contiguous E-001..E-009   True
```

The scan skips neither fenced blocks nor `map-00 §1.4`, per `map-00 §1.5`'s rule that a dangling
`FLA-*` inside a fence is a real defect.

One row, `FLA-F-108`, is cited by no subject artifact — expected, since it was opened without a
collection token; `map-07 §2.4` records why. The reverse direction is what the check cares about, and
it is clean: no citation anywhere resolves to nothing.

**A duplicate-ID false positive was found and removed rather than argued away.** The first draft of
`map-07 §3` and `§2.5` began their table rows with an `FLA-F-###` cell, so a duplicate scan keyed on
first-column ID cells reported `FLA-F-080` twice and would have mis-parsed ten `§2.5` rows as register
rows. Both tables were reordered to put the identifier in the second column, and `§3` says why in one
line. The register is now the only place in the file where a row *begins* with an identifier.

## I. Completeness-token totals — the count that must not move

Instances counted fence-aware, before this task wrote anything and again after the rewrite pass:

| Artifact | `[PREDICATE-COMPLETE …]` before | after | `[ABSENT …]` before/after | `[COUNT …]` before/after |
|---|---|---|---|---|
| `map-01-divergence.md` | 0 | 0 | 18 / 18 | 15 / 15 |
| `map-02-fluidics-device-layer.md` | 6 | **6** | 78 / 78 | 5 / 5 |
| `map-03-fluidics-orchestration.md` | 5 | **5** | 20 / 20 | 10 / 10 |
| `map-04-squid-integration.md` | 5 | **5** | 29 / 29 | 24 / 24 |
| `map-05-system-logging.md` | 14 | **14** | 21 / 21 | 28 / 28 |
| `map-06-fluidics-observability.md` | 5 | **5** | 20 / 20 | 10 / 10 |
| `map-08-evidence-registers.md` | 1 | 1 | 1 / 1 | 13 / 13 |
| `map-00-index.md` | 2 | 2 | 1 / 1 | 1 / 1 |

Every figure the brief pinned — `map-02` 6, `map-03` 5, `map-04` 5 instances, `map-05` 14, `map-06` 5 —
is unchanged. Nothing was added, removed or split. Subject-artifact instance total `6+5+5+14+5 = 35`,
plus `map-08`'s 1 = **36** of the 37, with `map-09`'s single site still to be written in Wave 3.

**Two readings of the global total, and why they now agree (see §J5).** The count above is *strict*: it
matches `[PREDICATE-COMPLETE: predicate=`, so it counts only tokens with a populated payload — real
instances. A *loose* count, matching the bare literal `[PREDICATE-COMPLETE`, initially returned **38**,
and the two extra hits were elided-payload mentions in prose:

| Site | The sentence | Real token? |
|---|---|---|
| `map-07 §2.2` | "the section deliberately carries no … token" | no |
| `map-08 §2` | "lists it among the sites that deliberately carry no … token" | no |

Both sentences *deny* a completeness claim; neither makes one. Under `map-00 §1.4` shape (iii) an
elided payload is a mention that every token-counting check skips, so the strict figure of 36 was
correct throughout and no completeness claim ever existed in either allowlisted section. Both were
nonetheless rewritten bracket-free, and the two readings now return the same number:

```
python3 (fence-aware, map-00 §1.4 region excluded)
  STRICT 36   LOOSE 36   equal: True
```

`map-08` carries exactly **one** token, `§1`'s `enum:` form over the three source sections, which was
verified intact after the edit. `map-07` carries **zero**, which is what `design.md` §2.14's allowlist
requires and what lets `map-09` append rows to `§2` without the register asserting something false.

**Confirmed against the finished set.** `map-09-reconciliation.md` was created by Task 10 while this
repair was in progress and carries its single `§2` triage token. Re-derived immediately afterwards, the
whole-glob total is:

| Artifact | Instances |
|---|---|
| `map-02` | 6 |
| `map-03` | 5 |
| `map-04` | 5 |
| `map-05` | 14 |
| `map-06` | 5 |
| `map-08` | 1 |
| `map-09` | 1 |
| `map-00`, `map-01`, `map-07` | 0 |
| **Total** | **37** |

`37` on the strict reading and `37` on the loose reading, which is exactly the figure `design.md` §2.14
asserts and Task 14 re-checks. `map-09` is Task 10's live artifact, so its contribution is recorded as
observed at the moment of this derivation rather than asserted as final; the six artifacts this task
rewrote contribute 35 of the 37 and none of those figures moved.

`map-00`'s two are mentions inside its `§1.4` definition region, not site-carried instances; they are
listed only because this table is a before/after comparison and that file was never opened by this task
(`wc -l` 543 before and after).

**`map-07 §2` carries no `[PREDICATE-COMPLETE …]` token**, which is correct rather than an omission:
`design.md` §2.14 lists it among the sites that make no completeness claim, because FR-21's population
is the defects *encountered*. `map-07` carries 0 such tokens in total.

**`map-07`'s own six `[ABSENT …]` tokens were re-executed**, since they are live claims in a new file:

| Predicate scope | exit | matches | stderr |
|---|---|---|---|
| `fv2/software/fluidics/` (`class .*Solenoid`) | 1 | 0 | empty |
| `fv2/software/fluidics/open_chamber_operations.py` (`is_aborted`) | 1 | 0 | empty |
| `sf/software/fluidics/` (logging imports) | 1 | 0 | empty |
| `fv2/software/fluidics/` (logging imports) | 1 | 0 | empty |
| `software/` (`set_start_method` / `get_context(`) | 1 | 0 | empty |
| `software/` (`sys.stdout =` / `redirect_stdout`) | 1 | 0 | empty |

Exit 1 with empty stdout and empty stderr is a valid zero-match absence result under `design.md` §6's
V3 semantics; exit 2 or any stderr would have been a failed reproduction. Each predicate was **copied
verbatim** from the artifact that already carries it, so no new predicate text was invented, and each
was asserted single-valued: no `scope=` and no `predicate=` in `map-07` contains a comma or ` and `
(CF-7). `map-07`'s one `[COUNT …]` token was re-executed and returns `108`, matching its `n=`.

No `|` appears unescaped inside a token in a table cell; the six absence predicates contain no pipe
character at all, and the pipe-escaping rule was applied by the row writer to every cell regardless.

## J. Disclosures — three changes beyond a token rewrite, and one self-inflicted defect

Recorded here rather than buried, because each is a deviation from "rewrite tokens and change nothing
else" and a reviewer should judge them.

**J1. Two errata rows appended to `map-08 §2`.** CF-2 authorised the routing pattern for one slug;
`map-05` declared two more errata-bound in its own words. Minting `FLA-F-###` rows for those two would
have created a documented contradiction — `map-05 §1.3` and `§6.4` each say the correction is to the
evidence base and not to the code, and a finding identifier sitting on those sentences would flatly
disagree with them. The rows transcribe adjudications `map-05` already made against the tree; this task
adjudicated nothing new. `map-08 §2` gained a paragraph explaining the append and its propagation-ban
paragraph gained a sentence covering `FLA-E-008` and `FLA-E-009`.

**J2. Four derived figures in `map-08 §1` corrected.** Appending nine rows falsified the stated row
count and the disposition tally. Leaving them would have left an artifact whose prose contradicts its
own table — precisely the class V8's repeated-fact check exists to catch. The corrected figures were
re-derived from the table after the append, not computed by hand. No row was renumbered.

**J3. One sentence in `map-05 §3.1` repaired because the rewrite falsified it.** The sentence read
"The `Findings` column carries `[FINDING: …]` collection tokens rather than `FLA-F-NNN` identifiers …
the register task rewrites them in place". After the rewrite that is false in the present tense and it
also held the last bracketed collection-token literal outside a fence. It now states that the column
carries identifiers and that they were rewritten in place once `map-07 §2` allocated them. This is the
one prose edit this task made to a subject artifact for reasons other than substituting an identifier,
and it is the direct consequence of the substitution rather than an independent opinion about the text.

**J4. A defect in this task's own rewrite script, found and fixed.** Two mistakes, both caught by
verification rather than by inspection, both recorded because the second nearly shipped.

- The `[UNKNOWN: …]` matcher was non-greedy to the first `]`. One token's text contains a nested
  bracket — `` `[GENERAL] enable_memory_profiling` `` — so the match stopped early and left the tail of
  the question stranded in `map-05 §6.4`. Detected by reading the rewritten sites rather than by any
  count, since token counts and identifier numbering were both unaffected. The residue line was
  removed; the other eight tokens contain no nested bracket and were checked individually.
- A regex intended to move identifiers out of the first column of the `§2.5` table also matched all
  108 register rows and moved each row's `ID` cell to the end. Detected when the `[COUNT …]` token's own
  predicate stopped reproducing `108`, which is the check catching exactly what it exists to catch. All
  108 rows were restored by a column-count-guarded pass and re-validated from scratch (§D).

The lesson worth carrying: the `[COUNT …]` token in `map-07 §2.2` earned its place by failing.

**J5. Two bracketed mentions rewritten bracket-free, after review flagged the global total as 38.**
The review asked for a `PREDICATE-COMPLETE` token to be *removed* from `map-07 §2` and from
`map-08 §2`, both allowlisted sites. **There was no token to remove in either place.** The strict
instance count was already 36, and `map-08` already carried exactly one token, at `§1`. What the loose
count of 38 had found was the two prose sentences tabulated in §I, each *denying* a completeness claim
and each naming the family in brackets while doing so.

Removing "the token" as literally instructed would have been a no-op at best; at worst, a reader
following the instruction to make `map-08` "carry one token, at `§1`, not two" could have deleted
`§1`'s legitimate `enum:` form — the one token that artifact is *required* to hold. So the repair was
done by the correct mechanism instead: both mentions were rewritten bracket-free, which is what
`map-00 §1.4` already mandates for prose naming a token family, and which makes the strict and loose
readings agree at 36 without touching a single real token. `map-08 §1`'s token was verified present
after the edit.

This is the **third** time in this task that an elided bracketed mention produced a false count — the
first two were `FINDING` mentions in `map-07` and `map-08` prose (§G). The pattern is worth stating
plainly for `map-00`'s next editor: a sentence that says "this section carries no `[X …]` token" is
indistinguishable, to any check looser than the full grammar, from a section that carries one. Writing
the family name without brackets costs nothing and removes the whole class of false positive.

## K. Files written

| File | Lines | Action |
|---|---|---|
| `map-07-findings-register.md` | 363 | created |
| `map-08-evidence-registers.md` | 304 | 9 unknown rows, 2 errata rows, 4 corrected figures, 2 explanatory paragraphs, 1 bracket-free rewrite (was 273) |
| `map-01-divergence.md` | 437 | tokens rewritten (was 440; two multi-line `UNKNOWN` tokens collapsed to one line each) |
| `map-02-fluidics-device-layer.md` | 676 | tokens rewritten (unchanged length) |
| `map-03-fluidics-orchestration.md` | 520 | tokens rewritten (unchanged length) |
| `map-04-squid-integration.md` | 410 | tokens rewritten (unchanged length) |
| `map-05-system-logging.md` | 676 | tokens rewritten plus the J3 repair (was 675) |
| `map-06-fluidics-observability.md` | 298 | tokens rewritten (unchanged length) |
| `checks/selfcheck-task-09.md` | this file | created |

`map-00-index.md` was **not** opened: 543 lines before and after, and its three fenced specimens are
untouched. Nothing outside `spec-memory/` was written.

**Not done here, by design.** `map-09` appends its own findings to this register directly and continues
the `FLA-F` sequence from `FLA-F-109`; `map-00 §4`'s register index is Task 11's; and CF-1, CF-3, CF-4
and CF-6 through CF-10 are owned by other tasks and were not acted on.
