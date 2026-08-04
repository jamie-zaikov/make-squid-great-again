# Self-check — Task 10 (`map-09-reconciliation.md`)

Every count below was derived by running the command shown, from the parent-repository root
`/Users/jamie.zaikov/Projects/Squid`, at the time of writing. Commands are drawn from the read-only
whitelist of `map-00 §1.4.4` plus the evidence-gathering additions `git status` and `git hash-object`
(never with `-w`).

## 0. Files written

| File | Lines | Command |
|---|---|---|
| `spec-memory/map-09-reconciliation.md` (created) | 543 | `wc -l` |
| `spec-memory/map-07-findings-register.md` (appended to) | 377, from 359 | `wc -l` |
| `spec-memory/checks/selfcheck-task-10.md` (created) | this file | — |

No file outside `spec-memory/` was written or read for write.

## 1. The four `OI-LOG-*` verdicts (FR-23, FR-23.1)

Extracted from the `Determination` column of `map-09 §1.1`:

| OI ID | Determination | Gap-table row reconciled | Finding |
|---|---|---|---|
| `OI-LOG-001` | `refines` | `.specs/features/operational-integrity/requirements.md:188` | `—` |
| `OI-LOG-001 inline` | `confirms` | `:188` (inline note at `:145-147`) | `—` |
| `OI-LOG-002` | `contradicts` | `.specs/features/operational-integrity/requirements.md:189` | `FLA-F-109` |
| `OI-LOG-003` | `refines` | `.specs/features/operational-integrity/requirements.md:190` | `—` |
| `OI-LOG-004` | `refines` | `.specs/features/operational-integrity/requirements.md:191` | `—` |
| `OI-LOG-004 inline` | `confirms` | `:191` (inline note at `:164-165`) | `—` |

**Exactly four primary rows**, plus two inline sub-rows, as `design.md` §4.11 fixes.

```
grep -c '^| `OI-LOG-00[0-9]` |' map-09-reconciliation.md          → 4
grep -c '^| `OI-LOG-00[0-9] inline` |' map-09-reconciliation.md   → 2
```

Vocabulary: each `Determination` is one of `confirms` / `refines` / `contradicts`; no other value and
no blank appears. Distribution 2 / 3 / 1 over the six rows.

**The one contradiction, stated plainly, because it is the outcome the pass exists to surface.**
`OI-LOG-002`'s recorded status is partial, on the ground that some commands go unlogged. This map
establishes the empty case for the population the requirement names first: the TCP control server's
receive path carries no emission (`software/control/microscope_control_server.py:374-375`) and the MCP
server contains no logging at all (`software/mcp_microscope_server.py:184-191`) —
`map-05 §4`, keys `tcp-command-not-logged` and `mcp-no-logging`. A second clause of the same annotation
moves the same way: `map-05 §4` records failure paths that emit nothing
(`software/acquisition_watchdog/config.py:43-44`; `software/control/processing_handler.py:83`). The
annotation predates this map's evidence, and `FLA-F-109`'s `Consequence` cell says so, which is what
FR-23.2 requires.

The other three primary rows are `refines` rather than `contradicts` under the rules recorded at
`map-09 §1.0`: the status word is unchanged in each and what this map adds is a narrowing, a
quantification or a re-attributed cause. `OI-LOG-004` is the case `design.md` §5.1 itself names as the
worked example of a refinement (launch-based rather than size-based rotation).

**Boundary (FR-23.3, NFR-8).** No requirement body is copied. Each `Annotation pointer` cell is a
pointer of at most ten words naming which annotation is under discussion, never its text. Citations are
identifier plus path and line. No prescriptive statement about desired logging behaviour is attributed
to this feature.

```
grep -c 'SHALL' map-09-reconciliation.md                                        → 0
grep -nE '\b(should|recommend|must be changed)\b|\bfix\b|\badd a\b' map-09...md → no output
grep -c '^```' map-09-reconciliation.md                                         → 0   (no fence needed; none written)
grep -cE '^@@ .* @@|^--- ' map-09-reconciliation.md                             → 0   (no diff-hunk signature)
grep -c 'recon-' map-09-reconciliation.md                                       → 0   (NFR-9.1 vacuously satisfied)
```

## 2. Heading census and its predicate (FR-24, FR-24.1)

**The site token** at `map-09 §2.1`, re-run verbatim:

```
rg -n '^#{1,3} ' 'research/Data Flow.md' 'research/Error Recovery.md' 'research/Full Scheduling Stack.md'
  exit status 0, stderr empty, 80 lines
```

Exit status and stderr are part of the comparison, per `design.md` §6 V3: exit `0` with empty stderr is
a valid match set over the whole declared scope, so no path went unsearched.

**The 80 returned lines, verbatim.** These are the predicate's output, recorded so a re-runner can
diff it rather than trust a count:

```
research/Data Flow.md:1:# Acquisition Data Flow
research/Data Flow.md:3:## Overview
research/Data Flow.md:24:## DATA IN
research/Data Flow.md:26:### 1. Plate Identifier
research/Data Flow.md:44:### 2. Method Selection
research/Data Flow.md:94:### 3. Journey from Selection to Hardware Movement
research/Data Flow.md:127:## DATA OUT
research/Data Flow.md:129:### 1. Output Folder Structure
research/Data Flow.md:162:### 2. Per-Image Metadata (CaptureInfo)
research/Data Flow.md:183:### 3. Metadata Written Per Format
research/Data Flow.md:253:### 4. Acquisition-Wide Metadata (`acquisition.yaml`)
research/Data Flow.md:312:### 5. Per-Timepoint Position Log (`coordinates.csv`)
research/Data Flow.md:325:## Runtime Parameters: What Gets Added During the Run
research/Data Flow.md:341:### What is NOT captured
research/Error Recovery.md:1:# Error Recovery, Exceptions, and Logging
research/Error Recovery.md:3:## Design Philosophy
research/Error Recovery.md:9:## Logging System
research/Error Recovery.md:13:### Configuration
research/Error Recovery.md:28:### Global Exception Hooks
research/Error Recovery.md:35:### Log Level Conventions
research/Error Recovery.md:47:## Custom Exception Types
research/Error Recovery.md:64:## Exception Handling by Component
research/Error Recovery.md:66:### Acquisition Worker (`multi_point_worker.py`)
research/Error Recovery.md:96:# Proceeds with last known Z — does NOT stop acquisition
research/Error Recovery.md:137:### Image Save Jobs (`job_processing.py`)
research/Error Recovery.md:180:### Serial Communication (`microcontroller.py`)
research/Error Recovery.md:226:### TCP Control Server (`microscope_control_server.py`)
research/Error Recovery.md:250:### Autofocus (`auto_focus_controller.py`)
research/Error Recovery.md:266:### Laser Autofocus (`laser_auto_focus_controller.py`)
research/Error Recovery.md:289:## Recovery Matrix
research/Error Recovery.md:309:## Failure Scenarios: Step by Step
research/Error Recovery.md:311:### Serial Disconnect Mid-Acquisition
research/Error Recovery.md:324:### Camera Frame Timeout
research/Error Recovery.md:339:### Autofocus Failure
research/Error Recovery.md:352:### Disk Full During OME-TIFF Save
research/Error Recovery.md:368:### Stage Movement Timeout (Motor Jam)
research/Error Recovery.md:381:## Slack Notification Integration
research/Error Recovery.md:394:## Backpressure and Queue Safety
research/Error Recovery.md:410:## Graceful Shutdown Sequence
research/Error Recovery.md:434:## Known Gaps
research/Full Scheduling Stack.md:1:# Full Scheduling Stack
research/Full Scheduling Stack.md:7:## Layer 0 — WorkflowRunner (inter-acquisition)
research/Full Scheduling Stack.md:24:### How acquisition is triggered
research/Full Scheduling Stack.md:40:### How scripts are run
research/Full Scheduling Stack.md:54:### Cycle arguments
research/Full Scheduling Stack.md:59:# workflow.yaml
research/Full Scheduling Stack.md:72:### What WorkflowRunner does NOT do
research/Full Scheduling Stack.md:82:## Layer 1 — MultiPointWorker (per-timepoint, fluidics interlock)
research/Full Scheduling Stack.md:126:### run_single_time_point
research/Full Scheduling Stack.md:143:## Layer 2 — Per-FOV acquisition loop
research/Full Scheduling Stack.md:160:### Stage move (move_to_coordinate)
research/Full Scheduling Stack.md:170:# If timepoint > 0 and AF is enabled, move Z to last known focus position for this FOV.
research/Full Scheduling Stack.md:171:# Otherwise move to the Z coordinate in the scan plan (if provided).
research/Full Scheduling Stack.md:176:### acquire_at_position
research/Full Scheduling Stack.md:202:### perform_autofocus
research/Full Scheduling Stack.md:212:## Layer 3 — Per-image hardware orchestration
research/Full Scheduling Stack.md:218:### Step 1 — Configure hardware (_select_config → set_microscope_mode)
research/Full Scheduling Stack.md:245:### Step 2 — Synchronize and trigger (acquire_camera_image)
research/Full Scheduling Stack.md:298:### Step 3 — Frame callback (concurrent, camera thread)
research/Full Scheduling Stack.md:331:## Fluidics Component
research/Full Scheduling Stack.md:345:### Sequence definition (CSV)
research/Full Scheduling Stack.md:365:### Per-round port selection
research/Full Scheduling Stack.md:377:### Execution model
research/Full Scheduling Stack.md:396:## Complete Stack Diagram
research/Full Scheduling Stack.md:469:## Concurrency Summary
research/Full Scheduling Stack.md:484:## MERFISH Integration
research/Full Scheduling Stack.md:486:### What MERFISH Is
research/Full Scheduling Stack.md:506:### How Squid Implements MERFISH
research/Full Scheduling Stack.md:515:# widgets.py: toggle_acquisition()
research/Full Scheduling Stack.md:530:# 1. Select the probe port for this round
research/Full Scheduling Stack.md:532:# → mutates sequences["fluidic_port"] for all "Flow Probe" rows
research/Full Scheduling Stack.md:533:#   to port_list[time_point], e.g. port 3 for round 0, port 4 for round 1
research/Full Scheduling Stack.md:535:# 2. Run sequences before imaging (probe delivery + wash + imaging buffer)
research/Full Scheduling Stack.md:538:# Could be 10–30 min for incubation
research/Full Scheduling Stack.md:540:# 3. Image the sample (all wells, all FOVs, all channels, all Z)
research/Full Scheduling Stack.md:543:# 4. Run sequences after imaging (cleavage + rinse)
research/Full Scheduling Stack.md:596:# widgets.py: toggle_acquisition() on stop
research/Full Scheduling Stack.md:613:### MERFISH Timing Profile
research/Full Scheduling Stack.md:629:### MERFISH Limitations in Current Implementation
research/Full Scheduling Stack.md:642:## Autofocus Systems
```

**Set difference against the triage table: empty in both directions.** The `(file, line)` pairs of the
80 predicate lines and of the 80 triage rows were compared as sets; neither side has a member the other
lacks. The triage table therefore accounts for each returned line, which is what makes the selection
auditable (D-11).

| Quantity | Value | Derivation |
|---|---|---|
| Predicate lines | 80 | count of the output block recorded above; the `[COUNT n=80 …]` token at `map-09 §2.1` re-runs to the same figure |
| Triage rows | 80 | 42 + 38 from the two rows below; a `grep -c '^| \`research/'` is **not** the derivation — it returns 101, because `§2.3` and `§2.4` also open a row with that path form |
| `overlapping` | 42 | `grep -c '\| \`overlapping\` \|' map-09-reconciliation.md` |
| `non-overlapping` | 38 | `grep -c '\| \`non-overlapping\` \|' map-09-reconciliation.md` |
| Fence-internal lines the predicate returns | 13 | the second `[COUNT …]` token at `§2.1`, re-run: 13 |
| Genuine H1–H3 headings | 67 | 80 − 13, the reader's subtraction; no single command emits it |
| Overlapping headings supplying ≥ 1 claim row | 24 | 42 − 18, against the 18 rows of `map-09 §2.3` — `grep -cE '^\| \`research/[^\`]*:[0-9]*\` \|' map-09-reconciliation.md` returns 18 |

**Two recorded honesty points about the predicate.**

1. It is line-anchored and cannot see fence state, so 13 of its 80 lines are comment lines inside
   fenced code blocks rather than headings. They are carried as `non-overlapping` triage rows rather
   than dropped, because dropping them would make the set difference non-empty. The enumeration is in
   the second `[COUNT n=13 …]` token at `§2.1`.
2. A narrower predicate keyed on the first character after the hashes would exclude 8 of those 13 and
   would also drop 3 real headings whose text begins in lower case
   (`research/Full Scheduling Stack.md:126`, `:176`, `:202`), returning 72 rather than 67. That
   attempted derivation was run, gave 72, and was **discarded** rather than recorded as the heading
   count; the subtraction is used instead.

**No pipe appears inside any `predicate=` field in this artifact.** Both `[COUNT …]` tokens at
`map-09 §2.1` stand on their own line rather than inside a table cell, and both were written without a
`| wc -l` stage, so the escaping question a table cell would raise does not arise and an extractor reads
the predicate byte-for-byte as typed. Each was re-run in that exact form and reproduced its `n`
(80 and 13). `grep -c '\\|' map-09-reconciliation.md` returns 0.

**Pre-recorded adjudication for the V4(k2) completeness lint.** Two triage rows carry the word `all`
inside a verbatim `Heading` cell — `research/Full Scheduling Stack.md:532` and `:540`. The `Heading`
column's rule is verbatim heading text (`design.md` §4.12), so the word is a transcription of the
note and not a claim of this map. Outcome under §2.14's three-way adjudication: **the word is not in
claim position** — a false positive, recorded as such. No other unqualified completeness word remains
in the artifact.

## 3. `§2.2` determination table (FR-24.1, FR-24.2)

| Quantity | Value |
|---|---|
| Claim rows | 42 |
| From `research/Data Flow.md` (`DF-01`…`DF-09`) | 9 |
| From `research/Error Recovery.md` (`ER-01`…`ER-14`) | 14 |
| From `research/Full Scheduling Stack.md` (`FS-01`…`FS-19`) | 19 |
| `agrees` | 29 |
| `extends` | 10 |
| `contradicts` | 3 |
| Rows with a non-`—` `Finding` | 3 |

Claim keys are sequential in note order within each prefix and unique; `Note line` is a resolvable
anchor on each row; `Claim` is at most twenty words and is a paraphrase, never a transcription.
`Target` is one of the four labels where the claim is fluidics-specific and `—` otherwise.

**The three contradictions.**

| Row | Note line | Finding |
|---|---|---|
| `DF-05` | `research/Data Flow.md:255` — the run-wide record is offered as sufficient to reproduce the run | `FLA-F-111` |
| `DF-09` | `research/Data Flow.md:351` — a fluidics dispense log is presupposed and said to be unlinked | `FLA-F-110` |
| `ER-08` | `research/Error Recovery.md:30-33` — the three hooks are said to make an unhandled exception reach the log | `FLA-F-112` |

**Generation drift produced no contradiction**, as D-12 requires: `FS-07` is `agrees` with
`Target = PINNED` for the eight-column CSV schema and `FS-08` is a separate `extends` with
`Target = SF@HEAD` for the note's silence about the other generation. `FS-19` is the second such case,
the submodule-empty claim, and is `agrees` because the working copy this feature initialised is not
evidence against a note about the repository as committed.

## 4. Findings appended to `map-07 §2.2` (FR-23.2, FR-24.2)

Four rows appended, continuing the sequence after the register's previous highest identifier
`FLA-F-108`:

| ID | Class | Target | Source determination |
|---|---|---|---|
| `FLA-F-109` | `oi-contradiction` | `SQUID-SIDE` | `map-09 §1.1`, `OI-LOG-002` |
| `FLA-F-110` | `note-contradiction` | `BOTH` | `map-09 §2.2`, `DF-09` |
| `FLA-F-111` | `note-contradiction` | `SQUID-SIDE` | `map-09 §2.2`, `DF-05` |
| `FLA-F-112` | `note-contradiction` | `SQUID-SIDE` | `map-09 §2.2`, `ER-08` |

Identifier range appended: **`FLA-F-109`–`FLA-F-112`**.

```
rg -c '^\| .FLA-F-[0-9]{3}.' map-07-findings-register.md   → 112     (was 108)
grep -o 'FLA-F-[0-9]\{3\}' map-07... | sort -u | wc -l     → 112     (no identifier unaccounted for)
grep -o '^| `FLA-F-[0-9]\{3\}`' map-07... | sort | uniq -d → no output (no duplicate ID cell)
```

The ID column is ascending and contiguous `001`…`112`, and the four new rows are the **last four** rows
of the table. Nothing was renumbered and no existing row was reordered or rewritten.

**`map-07` is untracked** (`.gitignore` ignores `.specs/features/*/spec-memory/*`), so `git diff`
cannot demonstrate append-only for it. What is demonstrated instead: the ascending-contiguous ID
sequence above, the four rows sitting last, and an explicit enumeration of the **only** two non-append
edits made to that file, each of which would otherwise have become false:

| Amendment | Why it was required |
|---|---|
| `§2.2` closing paragraph: `[COUNT n=108 …]` → `[COUNT n=112 …]`, and `FLA-F-001` through `FLA-F-108` → `through FLA-F-112` | V3 re-runs the token's predicate and compares to `n`; leaving 108 would have failed the re-run against the file's own content |
| `§2.4` closing paragraph, which stated that `oi-contradiction` and `note-contradiction` carry no row | Both classes now carry rows, so the sentence asserted the opposite of the register's content |

Neither amendment touches an identifier, a row, or a class vocabulary entry. Both are recorded in the
amended text itself, so the change is self-disclosing rather than silent.

**Each `contradicts` row resolves.** The four `Finding` cells in `map-09` hold `FLA-F-109`,
`FLA-F-110`, `FLA-F-111`, `FLA-F-112`; each exists as an `ID` cell in `map-07 §2.2` (V5 join 5). No
`Finding` cell holds a non-empty value on a row whose determination is not `contradicts`.

**Zero collection tokens.** `map-09` cites `FLA-F-###` identifiers directly, as Wave 3 permits, and
emits no placeholder:

```
grep -c '\[FINDING:'  map-09-reconciliation.md   → 0
grep -c '\[UNKNOWN:'  map-09-reconciliation.md   → 0
```

## 5. No completeness token moved in any other artifact

Per-artifact instance counts, taken with
`grep -c '\[PREDICATE-COMPLETE: predicate=' <file>`:

| Artifact | Instances | `design.md` §2.14 expectation |
|---|---|---|
| `map-00-index.md` | 4 | all four inside the `§1.4` notation-definition region — mentions, not instances |
| `map-01-divergence.md` | 0 | 0 |
| `map-02-fluidics-device-layer.md` | 6 | 6 |
| `map-03-fluidics-orchestration.md` | 5 | 5 |
| `map-04-squid-integration.md` | 5 | 4 sites / 5 instances |
| `map-05-system-logging.md` | 14 | 14 |
| `map-06-fluidics-observability.md` | 5 | 5 |
| `map-07-findings-register.md` | 0 | 0 — the register makes no population claim |
| `map-08-evidence-registers.md` | 1 | 1 |
| `map-09-reconciliation.md` | 1 | 1, at `§2.1`'s triage table |

Site-carried instances: 6 + 5 + 5 + 14 + 5 + 1 + 1 = **37**, over **36 sites**, `map-04 §5.1` being
the one site carrying two. The whole-set totals are unchanged by this task: the single token this task
authored is the one `design.md` §2.14 assigns to `map-09 §2`, and no token in any other artifact was
added, removed, split, or reworded.

`map-09 §1` deliberately carries no token: `design.md` §2.14 lists it among the sites making no
population claim, because the four `OI-LOG-*` rows are a population the requirement itself fixes.

## 6. Reference and anchor resolution (NFR-1, NFR-9)

| Check | Result |
|---|---|
| `map-NN §x.y` cross-references extracted from `map-09` | 29 distinct, each resolving to a numbered heading in the named artifact |
| Bare `§x.y` self-references | 9, each resolving to a numbered heading of `map-09` itself |
| Backticked `path:line[-line]` anchors, resolved through `map-00 §1.3`'s path-root table | 139 checked, 0 unresolved, 0 out of range against `wc -l` |

Two anchors were repaired during authoring rather than left to a checker, and are recorded because
each was a real defect:

1. A citation of the scheduling-stack note by its **pre-relocation** root-level spelling did not
   resolve. It was replaced by a description of the earlier artifact's citation rather than by a second
   unresolvable anchor.
2. `spec-memory/checks/tree-baseline.md:151-153` did not resolve, because a no-prefix path resolves
   against the **parent-repository** root under `map-00 §1.3`, not against the feature directory. Each
   occurrence now carries the full `.specs/features/fluidics-logging-architecture/…` path.

One `_Provenance:` line per `##` heading: 2 headings, 2 provenance lines, each the last line of its
section.

## 7. V9(b) — the four inputs are byte-unchanged

Re-derived with `git hash-object <path>` after the artifact was complete, compared against the values
`.specs/features/fluidics-logging-architecture/spec-memory/checks/tree-baseline.md` recorded before any
deliverable line was written:

| Input | Baseline line | Baseline value | Re-derived now | Match |
|---|---|---|---|---|
| `research/Data Flow.md` | `:151` | `3d96c43d654e7c36c08ce2a496b232a51466cf37` | `3d96c43d654e7c36c08ce2a496b232a51466cf37` | yes |
| `research/Error Recovery.md` | `:152` | `f69e7b4b5e1e815ff96c7ec43e02973dd69de98b` | `f69e7b4b5e1e815ff96c7ec43e02973dd69de98b` | yes |
| `research/Full Scheduling Stack.md` | `:153` | `073ecd3c1092c58d060160a29f1814b0012832ee` | `073ecd3c1092c58d060160a29f1814b0012832ee` | yes |
| `.specs/features/operational-integrity/requirements.md` | `:161` | `ad90b5021ea4a786dea770f0093179b41448ee0b` | `ad90b5021ea4a786dea770f0093179b41448ee0b` | yes |

**The three notes were relocated, by an operator, from the repository root into `research/`.** The
baseline capture records them as `?? "Data Flow.md"` and so on
(`.specs/features/fluidics-logging-architecture/spec-memory/checks/tree-baseline.md:89-91`); they are
no longer at those paths, and `research/` plus `.claude/` are now named in `.gitignore`, so neither
appears in `git status --porcelain -uall` any more. Adjudication under `design.md` §6 V9(a):
**operator-caused, recorded as an exception with its cause.** It is not a feature-caused delta — this
task wrote only under `spec-memory/` — and the baseline was **not** re-captured to absorb it, which
V9(a) forbids. The four blob identities above are what make the relocation harmless to the claims: the
bytes, and therefore every line number this artifact cites, are unchanged.

Two consequences for the wider check set, flagged rather than fixed here because they are outside this
task's scope:

1. Anchors into the three notes written by earlier artifacts use the pre-relocation spelling and will
   now fail V2. `map-04 §5.2`'s `enum:` completeness token is the case that matters, since it names
   four line numbers in the scheduling-stack note.
2. `map-00 §2.2`'s working-tree description and `§2.3`'s evidence-source row 7 name the notes without a
   `research/` prefix. Both are prose rather than anchors, so neither is a V2 failure, but a reader
   comparing the two spellings needs the identity recorded above.

## 8. Outcome

Each assertion in this file passes. The task's own boundary held: files written are
`spec-memory/map-09-reconciliation.md`, `spec-memory/checks/selfcheck-task-10.md`, and four appended
rows plus two disclosed amendments in `spec-memory/map-07-findings-register.md`. The three root notes
and the sibling `requirements.md` are byte-unchanged.
