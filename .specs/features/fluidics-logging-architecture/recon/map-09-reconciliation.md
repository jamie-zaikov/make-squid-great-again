# Reconciliation — the `operational-integrity` annotations and the three root-level notes

Conventions, target labels, path roots and notation are fixed in `map-00-index.md §1`; revisions in
`map-00-index.md §2`. This artifact is descriptive: it records where the claims this map establishes
stand against two bodies of prior text, and nothing more. It restates no requirement, proposes no
remediation, and edits neither of its two inputs.

Both inputs are read-only. `§2.4` records the byte-level verification.

**Where the three notes are anchored, and why the spelling differs from the earlier artifacts.**
The notes now sit under `research/`, so this artifact anchors them as `research/Data Flow.md:<line>`
and so on, which resolves against the parent-repository root of `map-00 §1.3`. Artifacts authored
before the move cite the same files by their former root-level spelling, without the `research/`
prefix — the enumeration token at `map-04 §5.2` is the one that matters to a reader, since it names
four line numbers in the scheduling-stack note. The two spellings name the same bytes:
`git hash-object` at the current paths returns `3d96c43d654e7c36c08ce2a496b232a51466cf37`,
`f69e7b4b5e1e815ff96c7ec43e02973dd69de98b` and `073ecd3c1092c58d060160a29f1814b0012832ee`, matching
the three values recorded before any deliverable line was written at
`.specs/features/fluidics-logging-architecture/spec-memory/checks/tree-baseline.md:151-153`. Line
numbers are therefore unchanged, and each `Note line` below resolves at the current spelling. The
relocation was not made by this feature: it is an operator action against untracked files, recorded
here because an anchor that no longer resolves is indistinguishable from a wrong anchor.
[EXECUTED: `git hash-object` over the three notes at their current paths and over
`.specs/features/operational-integrity/requirements.md`, read-only, no instrument attached, to
establish byte-identity against the baseline]

## 1. Reconciliation against `operational-integrity`

**Target scope: SQUID-SIDE.** The subject of this section is the Squid-side logging framework, so
each claim in `§1.0`–`§1.2` carries that label unless a sentence names another one.

**What is reconciled, and what is not.** `OI-LOG-001`…`OI-LOG-004` are prescriptive statements owned
by `operational-integrity` (`.specs/features/operational-integrity/requirements.md:139-165`). This
map neither restates nor evaluates them: NFR-8 forbids reproducing a sibling requirement body, and
FR-23.3 forbids attributing a prescription about desired logging behaviour to this feature. What is
reconciled is each requirement's own **recorded gap annotation** — a descriptive status claim about
the code, which is the kind of claim this map is competent to check. Citations are identifier plus
path and line throughout; the `Annotation pointer` column names which annotation is under discussion
in at most ten words and never carries its text.

The annotation set is fixed at four: the gap-table rows at
`.specs/features/operational-integrity/requirements.md:188-191`, one per `OI-LOG-*`. Two of the four
requirements carry an additional inline confirmed-gap note, at
`.specs/features/operational-integrity/requirements.md:145-147` and
`.specs/features/operational-integrity/requirements.md:164-165`. Where an inline note differs in
substance from its own table row — by naming a fact the row omits — it takes an
`OI-LOG-00n inline` sub-row with its own determination, so no annotation is dropped and the four
primary rows stay four.

### 1.0 The decision rule

**Target scope: SQUID-SIDE.**

Three values, applied in this order, so that a determination is reproducible rather than a matter of
taste.

| Value | Applies when |
|---|---|
| `confirms` | This map asserts the same status as the annotation and adds nothing material to it |
| `refines` | The status is the same, and this map narrows, quantifies, anchors, or re-attributes it — a different cause for the same status is a refinement, not a disagreement |
| `contradicts` | This map's evidence asserts a materially different status for a population the annotation itself names |

Four qualifications, each of which changes an outcome here.

1. **Silence is not contradiction.** An annotation that omits something this map documents is
   `refines`, never `contradicts`. The annotation is a one-line status cell; brevity is not error.
2. **Generation drift is not contradiction.** An annotation describing the pinned fluidics
   generation is not contradicted by a claim about the sibling generation. No `OI-LOG-*` annotation
   names fluidics, so this rule does no work in `§1.1`; it is stated because `§2.0` relies on
   the same principle and the two passes use one standard.
3. **A quantifier change is material.** "Some X are unlogged" and "no X is logged" are different
   statuses for the same population, because the first admits instances the second denies. Where this
   map establishes the empty case against an annotation recording the partial one, the determination
   is `contradicts`.
4. **The annotations predate this evidence.** They were written from a reading that did not have this
   map's anchors, so a contradiction is a defect in a status record rather than in anyone's judgement,
   and `§1.2` says so on the row that carries one. FR-23.2 makes each such row a finding in
   `map-07 §2.2`.

Nothing in this section is a change request against
`.specs/features/operational-integrity/requirements.md`. The reconciliation records; it does not act,
and the file is byte-unchanged (`§2.4`).

### 1.1 The determination table

**Target scope: SQUID-SIDE.**

Four primary rows, one per `OI-LOG-*` gap-table row, plus two inline sub-rows. The population is
fixed by the four identifiers rather than discovered by search, so this table carries no
`[PREDICATE-COMPLETE …]` token — `design.md` §2.14 lists `map-09 §1` among the sites that make no
population claim.

| OI ID | Requirement line | Gap-table row | Annotation pointer | Determination | Supporting anchor | Map ref | Finding |
|---|---|---|---|---|---|---|---|
| `OI-LOG-001` | `.specs/features/operational-integrity/requirements.md:139-147` | `.specs/features/operational-integrity/requirements.md:188` | the gap-table status cell for structured log context | `refines` | `software/squid/logging.py:49-52` | `map-05 §1.1` | `—` |
| `OI-LOG-001 inline` | `.specs/features/operational-integrity/requirements.md:145-147` | `.specs/features/operational-integrity/requirements.md:188` | the inline confirmed-gap note under OI-LOG-001 | `confirms` | `software/squid/logging.py:12-14` | `map-05 §1.1` | `—` |
| `OI-LOG-002` | `.specs/features/operational-integrity/requirements.md:149-152` | `.specs/features/operational-integrity/requirements.md:189` | the gap-table status cell for command and action logging | `contradicts` | `software/control/microscope_control_server.py:374-375` | `map-05 §4` | `FLA-F-109` |
| `OI-LOG-003` | `.specs/features/operational-integrity/requirements.md:154-157` | `.specs/features/operational-integrity/requirements.md:190` | the gap-table status cell for log-only reconstruction | `refines` | `software/squid/logging.py:12-14` | `map-05 §5.1` | `—` |
| `OI-LOG-004` | `.specs/features/operational-integrity/requirements.md:159-162` | `.specs/features/operational-integrity/requirements.md:191` | the gap-table status cell for rotating-log retention | `refines` | `software/squid/logging.py:196-198` | `map-05 §2.1` | `—` |
| `OI-LOG-004 inline` | `.specs/features/operational-integrity/requirements.md:164-165` | `.specs/features/operational-integrity/requirements.md:191` | the inline confirmed-partial note under OI-LOG-004 | `confirms` | `software/squid/logging.py:171-172` | `map-05 §2.1` | `—` |

### 1.2 What each determination rests on

**Target scope: SQUID-SIDE.**

**`OI-LOG-001` — `refines`.** The annotation's status stands: the framework attaches one context
field beyond the stdlib defaults, and it is the thread id. `_thread_id_filter` sets
`record.thread_id = threading.get_native_id()` (`software/squid/logging.py:49-52`) and is the one
filter the framework defines, attached at four sites inside the hub plus one outside it
(`software/squid/logging.py:56`, `:203`, `:244`, `:335`; `software/control/widgets.py:16670`) —
`map-05 §1.1`. What this map adds is the mechanism and its reach rather than a different status: the
format template at `software/squid/logging.py:12-14` fixes the record shape for each sink, so the
absence is structural rather than per-call-site, and `map-05 §5.1` establishes that no structured
logging exists anywhere in the tree to carry the named fields even if they were supplied. That is a
narrowing of the same status, which `§1.0` makes `refines`.

**`OI-LOG-001 inline` — `confirms`.** The inline note is a sub-row rather than part of the primary row
because it names two facts its own table row omits: the record's field order, and the field set that is
absent. Both match this map. The field set the note enumerates as absent is the field set
`map-05 §1.1` records as never attached, at the same anchor
(`software/squid/logging.py:49-52`). The field order the note gives is the order of the template at
`software/squid/logging.py:12-14`, allowing for the note's brace-style rendering of a template the
code writes in percent style — a difference of notation and not of substance, since the fields and
their order are identical. Nothing is added, so the determination is `confirms`.

The two rows differ in one respect worth stating, because it is visible only when the annotations are
read side by side: the table row records the surviving context as thread id and source location,
while the inline note's own rendering of the template also carries the logger name and the level. The
narrower cell is the table row's, not this map's, and both are consistent with
`software/squid/logging.py:12-14`; the divergence is between two annotations of one requirement rather
than between either of them and the code, which is why it produces a sub-row and not a finding.

**`OI-LOG-002` — `contradicts`, `FLA-F-109`.** The annotation records the status as partial, on the
ground that exceptions and key events are logged while some commands are not. This map's evidence
asserts a materially different status for the population the requirement names first — commands
received over the network API. Neither network server logs a received command. The TCP control server
parses and dispatches with no emission on the receive path, logging failures alone and treating
connection acceptance as `DEBUG`
(`software/control/microscope_control_server.py:374-375`; acceptance `:319`; failure paths `:336`,
`:338`, `:384`, `:391`) — `map-05 §4`, key `tcp-command-not-logged`. The MCP server contains no
logging of any kind, because it frames JSON-RPC over stdio and a stray write would corrupt the stream
(`software/mcp_microscope_server.py:184-191`) — `map-05 §4`, key `mcp-no-logging`. So the status for
that population is not the partial case but the empty one, which `§1.0` rule 3 makes material. A
second population the annotation names moves the same way: `map-05 §4` records failure paths that
emit nothing — the watchdog's configuration read swallows each failure with a bare
`except Exception` and a default return (`software/acquisition_watchdog/config.py:43-44`, `:46`), and
the processing and upload queue threads carry no instrumentation whatever
(`software/control/processing_handler.py:83`, `:87`) — so "exceptions are logged" does not hold
across the tree either.

The annotation predates this map's evidence: it was written against a reading of
`software/squid/logging.py` and not against the bypass register `map-05 §4` builds, which is why the
quantifier is generous rather than wrong-headed. `FLA-F-109` records the contradiction with that
consequence in `map-07 §2.2`. This map opens no request against the sibling file and proposes no
change to it.

**`OI-LOG-003` — `refines`.** The status stands and the diagnosis is re-attributed. The annotation
ascribes the gap to missing context. This map establishes a second and independent reason the same
requirement is unmet: the records are unstructured free text, so there is no field to carry context
even where the value exists. Each formatter the tree constructs is built from a free-text template
(`software/squid/logging.py:12-14`, instantiated at `:41-43`, `:201`, `:243`, `:334`), none emits a
key-value or JSON payload, and no structured-logging library is present — `map-05 §5.1`. The
practical consequence is the one `map-05 §5.2` anchors: the canonical account of an acquisition is a
free-text file, and the one program that reads it applies fourteen regular expressions inside a single
function (`software/tools/analyze_acquisition_logs.py:100`), each failing to a `None` or a zero rather
than to an error. Reconstruction also fails for a reason the annotation does not reach: whole
subsystems' output never arrives in the log, which is what `map-05 §4`'s fifteen keys record,
and on the fluidics path no run, experiment or command identifier appears on any surviving line
(`fv2/software/fluidics/control/controller.py:349`) — `map-06 §2.2` {BOTH}. A different and wider
cause for the same recorded status is a refinement under `§1.0`, not a disagreement.

**`OI-LOG-004` — `refines`.** The annotation records a rotating file that exists and is not indexed by
experiment; both halves hold. What this map narrows is the meaning of "rotating". The handler is
constructed with `maxBytes=0`, which disables size-triggered rollover, and the factory instead records
whether the file already existed and force-calls `doRollover()` after attaching, so the policy is
**launch-based** rather than size- or time-based (`software/squid/logging.py:196-198`, `:187-189`,
`:209-210`) — `map-05 §2.1`. Retention follows from the same construction: `backupCount=25` counts
files per process launch, not bytes and not days, so twenty-five short restarts can evict a long run's
log (`software/squid/logging.py:197`). The non-indexing half is anchored from the other side too — the
per-acquisition file is named from the experiment identifier
(`software/control/core/multi_point_controller.py:344`) while the main log is not, and the two are
peer handlers on one logger rather than an index over one file (`map-05 §3.1`). This is the case
`design.md` §5.1 names as the worked example of a refinement, and the determination follows it.

**`OI-LOG-004 inline` — `confirms`.** The inline note adds two facts to its table row — that the
handler writes to the platform log directory, and that its level is `DEBUG` — and this map asserts
both at the same values. The directory is built from `platformdirs.user_log_path("squid", "cephla")`
(`software/squid/logging.py:171-172`), and the handler level is `DEBUG` with
`set_stdout_log_level` refusing to touch any `FileHandler` (`software/squid/logging.py:199`, skip
logic `:97-98`) — `map-05 §2.1`. The note's second clause, that context fields are absent, is the
`OI-LOG-001` finding restated on this requirement and is confirmed at the anchor that row cites. No
material addition, so `confirms`.

**Distribution.** Of the six rows, two are `confirms`, three `refines`, one `contradicts`. The single
contradiction is the one row carrying a `Finding`, which is what FR-23.2 requires; the `—` in the
other five cells is the required value there rather than an omission.

_Provenance: `.specs/features/operational-integrity/requirements.md:139-191` (evidence source 6 of
`map-00 §2.3`); the parent repository at the revision of `map-00 §2.1`; the counterpart evidence at
`map-04 §5.1`, `map-05 §1.1`, `map-05 §2.1`, `map-05 §3.1`, `map-05 §4`, `map-05 §5.1`,
`map-05 §5.2` and `map-06 §2.2`._

## 2. Reconciliation against the three root-level notes

**Target scope: SQUID-SIDE.** Rows and sentences whose claim is fluidics-specific carry their own
label — in the `Target` column of `§2.2`, or as a brace token in prose — which overrides this line
for that row.

The three notes are `research/Data Flow.md`, `research/Error Recovery.md` and
`research/Full Scheduling Stack.md`, recorded as evidence source 7 of `map-00 §2.3`. They are
descriptive documents about the same code this map describes, which is what makes a reconciliation
possible: unlike `§1`, both sides here are status claims, so the pass is symmetric and the notes are
read as peers rather than as owners.

Two tables, because the hard part is identifying an overlapping claim in the first place. `§2.1`
triages the heading structure and records the verdict for each heading the predicate returns,
including the negative ones; `§2.2` then determines the claims drawn from the overlapping headings.
`§2.3` names the overlapping headings that yielded no claim row, so the gap between the two tables is
accounted for rather than silent.

### 2.0 The decision rule

**Target scope: SQUID-SIDE.**

Three values for a note claim, mirroring `§1.0` in structure and differing in vocabulary because the
notes are descriptions rather than status cells.

| Value | Applies when |
|---|---|
| `agrees` | This map asserts the same fact, at an anchor |
| `extends` | The note is silent where this map documents something further, or the note is right and this map adds a consequence, a bound, or a second site |
| `contradicts` | This map's evidence asserts a materially different fact about what the note itself describes |

Three qualifications, of which the first two change outcomes below.

1. **Generation drift is not contradiction.** `research/Full Scheduling Stack.md:345` documents the
   eight-column CSV sequence schema. That schema is the pinned generation's
   (`fv2/software/sample_sequences/merfish-experiment.csv:1`) {PINNED}, and the sibling generation
   keys a pydantic discriminated union instead (`sf/software/fluidics/sequences.py:65-76`)
   {SF@HEAD} — `map-03 §1.1`. The correct outcome is an `agrees` row with `Target = PINNED` plus a
   separate `extends` row recording that the note is silent on the other generation. `contradicts` is
   reserved for a claim that is wrong about the generation it describes, and this one is not.
2. **Silence is not contradiction.** A note that omits an artifact, a field or a site this map
   documents yields `extends`. Three rows below are of exactly this shape: a run-folder listing
   without the per-acquisition log file, a record specimen without the fluidics key, and a shutdown
   sequence without the handler flush.
3. **A presupposition is a claim.** Where a note characterises a gap in something it presupposes
   exists, and this map establishes that the thing does not exist on any production path, the
   determination is `contradicts` — the note's own subject is misdescribed, not merely under-described.
   `DF-09` is that case.

The notes are never edited by this pass; `§2.4` records the verification.

### 2.1 Overlap triage over every H1–H3 heading of the three notes

Complete with respect to the predicate and scope below, not asserted exhaustive.
[PREDICATE-COMPLETE: predicate=`rg -n '^#{1,3} ' 'research/Data Flow.md' 'research/Error Recovery.md' 'research/Full Scheduling Stack.md'` scope=`the three root-level notes recorded as evidence source 7 of map-00 §2.3`]

| Note | Heading | Line | Verdict | Topic |
|---|---|---|---|---|
| `research/Data Flow.md` | `# Acquisition Data Flow` | 1 | `non-overlapping` | `—` |
| `research/Data Flow.md` | `## Overview` | 3 | `overlapping` | `sinks-and-records` |
| `research/Data Flow.md` | `## DATA IN` | 24 | `non-overlapping` | `—` |
| `research/Data Flow.md` | `### 1. Plate Identifier` | 26 | `overlapping` | `logging-framework` |
| `research/Data Flow.md` | `### 2. Method Selection` | 44 | `non-overlapping` | `—` |
| `research/Data Flow.md` | `### 3. Journey from Selection to Hardware Movement` | 94 | `non-overlapping` | `—` |
| `research/Data Flow.md` | `## DATA OUT` | 127 | `non-overlapping` | `—` |
| `research/Data Flow.md` | `### 1. Output Folder Structure` | 129 | `overlapping` | `sinks-and-records` |
| `research/Data Flow.md` | `### 2. Per-Image Metadata (CaptureInfo)` | 162 | `overlapping` | `sinks-and-records` |
| `research/Data Flow.md` | `### 3. Metadata Written Per Format` | 183 | `overlapping` | `sinks-and-records` |
| `research/Data Flow.md` | `### 4. Acquisition-Wide Metadata (acquisition.yaml)` | 253 | `overlapping` | `sinks-and-records` |
| `research/Data Flow.md` | `### 5. Per-Timepoint Position Log (coordinates.csv)` | 312 | `overlapping` | `sinks-and-records` |
| `research/Data Flow.md` | `## Runtime Parameters: What Gets Added During the Run` | 325 | `overlapping` | `sinks-and-records` |
| `research/Data Flow.md` | `### What is NOT captured` | 341 | `overlapping` | `telemetry-persistence` |
| `research/Error Recovery.md` | `# Error Recovery, Exceptions, and Logging` | 1 | `non-overlapping` | `—` |
| `research/Error Recovery.md` | `## Design Philosophy` | 3 | `overlapping` | `error-handling-observability` |
| `research/Error Recovery.md` | `## Logging System` | 9 | `overlapping` | `logging-framework` |
| `research/Error Recovery.md` | `### Configuration` | 13 | `overlapping` | `logging-framework` |
| `research/Error Recovery.md` | `### Global Exception Hooks` | 28 | `overlapping` | `error-handling-observability` |
| `research/Error Recovery.md` | `### Log Level Conventions` | 35 | `overlapping` | `logging-framework` |
| `research/Error Recovery.md` | `## Custom Exception Types` | 47 | `non-overlapping` | `—` |
| `research/Error Recovery.md` | `## Exception Handling by Component` | 64 | `non-overlapping` | `—` |
| `research/Error Recovery.md` | `### Acquisition Worker (multi_point_worker.py)` | 66 | `overlapping` | `error-handling-observability` |
| `research/Error Recovery.md` | `# Proceeds with last known Z — does NOT stop acquisition` | 96 | `non-overlapping` | `—` |
| `research/Error Recovery.md` | `### Image Save Jobs (job_processing.py)` | 137 | `overlapping` | `bypasses` |
| `research/Error Recovery.md` | `### Serial Communication (microcontroller.py)` | 180 | `overlapping` | `error-handling-observability` |
| `research/Error Recovery.md` | `### TCP Control Server (microscope_control_server.py)` | 226 | `overlapping` | `bypasses` |
| `research/Error Recovery.md` | `### Autofocus (auto_focus_controller.py)` | 250 | `overlapping` | `error-handling-observability` |
| `research/Error Recovery.md` | `### Laser Autofocus (laser_auto_focus_controller.py)` | 266 | `overlapping` | `error-handling-observability` |
| `research/Error Recovery.md` | `## Recovery Matrix` | 289 | `overlapping` | `error-handling-observability` |
| `research/Error Recovery.md` | `## Failure Scenarios: Step by Step` | 309 | `non-overlapping` | `—` |
| `research/Error Recovery.md` | `### Serial Disconnect Mid-Acquisition` | 311 | `non-overlapping` | `—` |
| `research/Error Recovery.md` | `### Camera Frame Timeout` | 324 | `non-overlapping` | `—` |
| `research/Error Recovery.md` | `### Autofocus Failure` | 339 | `non-overlapping` | `—` |
| `research/Error Recovery.md` | `### Disk Full During OME-TIFF Save` | 352 | `non-overlapping` | `—` |
| `research/Error Recovery.md` | `### Stage Movement Timeout (Motor Jam)` | 368 | `non-overlapping` | `—` |
| `research/Error Recovery.md` | `## Slack Notification Integration` | 381 | `overlapping` | `sinks-and-records` |
| `research/Error Recovery.md` | `## Backpressure and Queue Safety` | 394 | `overlapping` | `error-handling-observability` |
| `research/Error Recovery.md` | `## Graceful Shutdown Sequence` | 410 | `overlapping` | `logging-framework` |
| `research/Error Recovery.md` | `## Known Gaps` | 434 | `overlapping` | `error-handling-observability` |
| `research/Full Scheduling Stack.md` | `# Full Scheduling Stack` | 1 | `non-overlapping` | `—` |
| `research/Full Scheduling Stack.md` | `## Layer 0 — WorkflowRunner (inter-acquisition)` | 7 | `overlapping` | `scheduler-reach` |
| `research/Full Scheduling Stack.md` | `### How acquisition is triggered` | 24 | `overlapping` | `scheduler-reach` |
| `research/Full Scheduling Stack.md` | `### How scripts are run` | 40 | `overlapping` | `sinks-and-records` |
| `research/Full Scheduling Stack.md` | `### Cycle arguments` | 54 | `non-overlapping` | `—` |
| `research/Full Scheduling Stack.md` | `# workflow.yaml` | 59 | `non-overlapping` | `—` |
| `research/Full Scheduling Stack.md` | `### What WorkflowRunner does NOT do` | 72 | `overlapping` | `scheduler-reach` |
| `research/Full Scheduling Stack.md` | `## Layer 1 — MultiPointWorker (per-timepoint, fluidics interlock)` | 82 | `overlapping` | `fluidics-acquisition-coupling` |
| `research/Full Scheduling Stack.md` | `### run_single_time_point` | 126 | `non-overlapping` | `—` |
| `research/Full Scheduling Stack.md` | `## Layer 2 — Per-FOV acquisition loop` | 143 | `overlapping` | `scheduler-reach` |
| `research/Full Scheduling Stack.md` | `### Stage move (move_to_coordinate)` | 160 | `non-overlapping` | `—` |
| `research/Full Scheduling Stack.md` | `# If timepoint > 0 and AF is enabled, move Z to last known focus position for this FOV.` | 170 | `non-overlapping` | `—` |
| `research/Full Scheduling Stack.md` | `# Otherwise move to the Z coordinate in the scan plan (if provided).` | 171 | `non-overlapping` | `—` |
| `research/Full Scheduling Stack.md` | `### acquire_at_position` | 176 | `non-overlapping` | `—` |
| `research/Full Scheduling Stack.md` | `### perform_autofocus` | 202 | `overlapping` | `error-handling-observability` |
| `research/Full Scheduling Stack.md` | `## Layer 3 — Per-image hardware orchestration` | 212 | `overlapping` | `scheduler-reach` |
| `research/Full Scheduling Stack.md` | `### Step 1 — Configure hardware (_select_config → set_microscope_mode)` | 218 | `non-overlapping` | `—` |
| `research/Full Scheduling Stack.md` | `### Step 2 — Synchronize and trigger (acquire_camera_image)` | 245 | `non-overlapping` | `—` |
| `research/Full Scheduling Stack.md` | `### Step 3 — Frame callback (concurrent, camera thread)` | 298 | `non-overlapping` | `—` |
| `research/Full Scheduling Stack.md` | `## Fluidics Component` | 331 | `overlapping` | `fluidics-control-path` |
| `research/Full Scheduling Stack.md` | `### Sequence definition (CSV)` | 345 | `overlapping` | `fluidics-sequence-schema` |
| `research/Full Scheduling Stack.md` | `### Per-round port selection` | 365 | `overlapping` | `fluidics-acquisition-coupling` |
| `research/Full Scheduling Stack.md` | `### Execution model` | 377 | `overlapping` | `fluidics-control-path` |
| `research/Full Scheduling Stack.md` | `## Complete Stack Diagram` | 396 | `overlapping` | `fluidics-acquisition-coupling` |
| `research/Full Scheduling Stack.md` | `## Concurrency Summary` | 469 | `overlapping` | `fluidics-control-path` |
| `research/Full Scheduling Stack.md` | `## MERFISH Integration` | 484 | `non-overlapping` | `—` |
| `research/Full Scheduling Stack.md` | `### What MERFISH Is` | 486 | `non-overlapping` | `—` |
| `research/Full Scheduling Stack.md` | `### How Squid Implements MERFISH` | 506 | `overlapping` | `fluidics-acquisition-coupling` |
| `research/Full Scheduling Stack.md` | `# widgets.py: toggle_acquisition()` | 515 | `non-overlapping` | `—` |
| `research/Full Scheduling Stack.md` | `# 1. Select the probe port for this round` | 530 | `non-overlapping` | `—` |
| `research/Full Scheduling Stack.md` | `# → mutates sequences["fluidic_port"] for all "Flow Probe" rows` | 532 | `non-overlapping` | `—` |
| `research/Full Scheduling Stack.md` | `#   to port_list[time_point], e.g. port 3 for round 0, port 4 for round 1` | 533 | `non-overlapping` | `—` |
| `research/Full Scheduling Stack.md` | `# 2. Run sequences before imaging (probe delivery + wash + imaging buffer)` | 535 | `non-overlapping` | `—` |
| `research/Full Scheduling Stack.md` | `# Could be 10–30 min for incubation` | 538 | `non-overlapping` | `—` |
| `research/Full Scheduling Stack.md` | `# 3. Image the sample (all wells, all FOVs, all channels, all Z)` | 540 | `non-overlapping` | `—` |
| `research/Full Scheduling Stack.md` | `# 4. Run sequences after imaging (cleavage + rinse)` | 543 | `non-overlapping` | `—` |
| `research/Full Scheduling Stack.md` | `# widgets.py: toggle_acquisition() on stop` | 596 | `non-overlapping` | `—` |
| `research/Full Scheduling Stack.md` | `### MERFISH Timing Profile` | 613 | `overlapping` | `error-handling-observability` |
| `research/Full Scheduling Stack.md` | `### MERFISH Limitations in Current Implementation` | 629 | `overlapping` | `telemetry-persistence` |
| `research/Full Scheduling Stack.md` | `## Autofocus Systems` | 642 | `non-overlapping` | `—` |

**The predicate returns eighty lines and this table carries eighty rows**, so the set difference
against a re-run is empty in both directions.
[COUNT n=80 predicate=`rg -n '^#{1,3} ' 'research/Data Flow.md' 'research/Error Recovery.md' 'research/Full Scheduling Stack.md'` scope=`the three root-level notes recorded as evidence source 7 of map-00 §2.3`]

**Thirteen of the eighty are not headings.** The predicate is line-anchored and cannot see fence
state, so it also returns comment lines inside fenced code blocks — `research/Error Recovery.md:96`
and twelve lines in `research/Full Scheduling Stack.md` (`:59`, `:170`, `:171`, `:515`, `:530`,
`:532`, `:533`, `:535`, `:538`, `:540`, `:543`, `:596`). Each sits between a matched pair of fence
delimiters, and each is enumerated by the token below rather than by a shape-based exclusion:
[COUNT n=13 predicate=`rg -n -e '^# workflow.yaml' -e '^# Proceeds with last known Z' -e '^# If timepoint > 0' -e '^# Otherwise move to the Z' -e '^# widgets.py: toggle_acquisition' -e '^# 1\. Select the probe port' -e '^# → mutates sequences' -e '^#   to port_list' -e '^# 2\. Run sequences before imaging' -e '^# Could be 10' -e '^# 3\. Image the sample' -e '^# 4\. Run sequences after imaging' 'research/Error Recovery.md' 'research/Full Scheduling Stack.md'` scope=`the two notes carrying fenced code blocks with comment lines`]
They are carried as rows with a `non-overlapping` verdict rather than dropped, because dropping them
would make the set difference against the recorded predicate non-empty and the triage
unreproducible — a reader re-running the predicate must find each returned line accounted for. The
genuine heading count is therefore sixty-seven, the difference 80 − 13 between the two tokens above;
the subtraction is the reader's, and no single command emits it. A predicate that tried to exclude the
fence-internal lines by their first character would also drop three real headings whose text begins in
lower case (`research/Full Scheduling Stack.md:126`, `:176`, `:202`), which is why the exclusion is
recorded as an enumeration rather than as a narrower search.

**Forty-two headings are `overlapping` and thirty-eight lines are `non-overlapping`.** The
`non-overlapping` set is the thirteen fence-internal lines plus twenty-five headings whose subject —
plate-map arithmetic, camera triggering, stage moves, MERFISH biochemistry — this map makes no
assertion about.

### 2.2 The determination table

**Target scope: SQUID-SIDE.** A row whose claim is fluidics-specific carries its own label in
`Target`, which overrides this line for that row; `—` marks a claim that is not fluidics-specific.
`Claim` paraphrases in at most twenty words and is never a transcription of the note.

| Claim key | Note line | Claim | Determination | Map anchor | Map ref | Target | Finding |
|---|---|---|---|---|---|---|---|
| `DF-01` | `research/Data Flow.md:28` | No explicit plate identifier field exists; the plate is identified indirectly | `agrees` | `software/squid/logging.py:49-52` | `map-05 §1.1` | `—` | `—` |
| `DF-02` | `research/Data Flow.md:134-138` | The run folder holds the YAML record, the legacy JSON, the channel dump, the position CSV and a completion marker | `agrees` | `software/control/core/multi_point_controller.py:501-503` | `map-05 §3.2` | `—` | `—` |
| `DF-03` | `research/Data Flow.md:131-158` | The run-folder listing names no log file | `extends` | `software/control/core/multi_point_controller.py:344` | `map-05 §3.1` | `—` | `—` |
| `DF-04` | `research/Data Flow.md:164-179` | Per-image metadata carries actual stage position, capture time and the timepoint index | `agrees` | `software/control/core/job_processing.py:190` | `map-05 §3.2` | `—` | `—` |
| `DF-05` | `research/Data Flow.md:255` | The run-wide YAML record suffices to reproduce or understand the run | `contradicts` | `software/control/core/multi_point_controller.py:150-151` | `map-06 §2.3` | `SQUID-SIDE` | `FLA-F-111` |
| `DF-06` | `research/Data Flow.md:257-308` | The record specimen names no fluidics key | `extends` | `software/control/core/multi_point_controller.py:154-158` | `map-06 §2.3` | `SQUID-SIDE` | `—` |
| `DF-07` | `research/Data Flow.md:314-321` | The position CSV holds one row per image with stage position, time and piezo Z | `agrees` | `software/control/core/multi_point_worker.py:805` | `map-05 §3.2` | `—` | `—` |
| `DF-08` | `research/Data Flow.md:345` | Operator or user name is not captured, there being no user account system | `agrees` | `software/squid/logging.py:49-52` | `map-05 §5.1` | `—` | `—` |
| `DF-09` | `research/Data Flow.md:351` | A fluidics dispense log exists and is not linked to image metadata | `contradicts` | `fv2/software/fluidics/control/controller.py:154` | `map-06 §2.1` | `BOTH` | `FLA-F-110` |
| `ER-01` | `research/Error Recovery.md:5` | Failures are logged, Slack-notified, and recovered from where possible | `extends` | `software/control/processing_handler.py:83` | `map-05 §4` | `—` | `—` |
| `ER-02` | `research/Error Recovery.md:11` | The logging system's source is the squid logging module | `agrees` | `software/squid/logging.py:11` | `map-05 §1` | `—` | `—` |
| `ER-03` | `research/Error Recovery.md:17-19` | Three handlers exist: console at INFO, rotating file at DEBUG, and a bounded buffer at WARNING | `agrees` | `software/squid/logging.py:55-65` | `map-05 §1.1` | `—` | `—` |
| `ER-04` | `research/Error Recovery.md:18` | The rotating file handler writes into the platform log directory at DEBUG | `agrees` | `software/squid/logging.py:196-199` | `map-05 §2.1` | `—` | `—` |
| `ER-05` | `research/Error Recovery.md:18` | The rotation trigger and the retention depth are left unstated | `extends` | `software/squid/logging.py:187-189` | `map-05 §2.1` | `—` | `—` |
| `ER-06` | `research/Error Recovery.md:23` | The record format is timestamp, thread id, logger, level, message, then file and line | `agrees` | `software/squid/logging.py:12-14` | `map-05 §1.1` | `—` | `—` |
| `ER-07` | `research/Error Recovery.md:26` | Console output is colour-coded per level | `agrees` | `software/squid/logging.py:24-28` | `map-05 §1.1` | `—` | `—` |
| `ER-08` | `research/Error Recovery.md:30-33` | Three registered hooks make each unhandled exception reach the log | `contradicts` | `software/main_hcs.py:16` | `map-05 §4` | `SQUID-SIDE` | `FLA-F-112` |
| `ER-09` | `research/Error Recovery.md:39` | DEBUG carries serial command detail, frame callbacks and job dispatch | `agrees` | `software/control/microcontroller.py:1454` | `map-05 §2.2` | `—` | `—` |
| `ER-10` | `research/Error Recovery.md:139-147` | A job exception is logged inside the subprocess and queued back to the parent | `extends` | `software/control/core/job_processing.py:948-952` | `map-05 §4` | `—` | `—` |
| `ER-11` | `research/Error Recovery.md:383` | Slack notification failures never affect acquisition | `extends` | `software/acquisition_watchdog/config.py:43-44` | `map-05 §4` | `—` | `—` |
| `ER-12` | `research/Error Recovery.md:402` | A backpressure timeout is logged at ERROR and the run continues | `agrees` | `software/control/core/multi_point_worker.py:1487` | `map-05 §2.2` | `—` | `—` |
| `ER-13` | `research/Error Recovery.md:412-430` | The shutdown sequence drains callbacks, finishes jobs, stops the camera, then signals completion | `extends` | `software/main_hcs.py:456` | `map-05 §2.2` | `—` | `—` |
| `ER-14` | `research/Error Recovery.md:440` | Operator or user identity is captured nowhere, so there is no audit trail | `agrees` | `software/squid/logging.py:49-52` | `map-05 §5.1` | `—` | `—` |
| `FS-01` | `research/Full Scheduling Stack.md:74-78` | The workflow runner has no remote interface and no knowledge of what an acquisition saved | `agrees` | `software/control/workflow_runner.py:39` | `map-04 §5.1` | `SQUID-SIDE` | `—` |
| `FS-02` | `research/Full Scheduling Stack.md:86` | The outer timepoint loop owns the fluidics-to-imaging interlock | `agrees` | `software/control/core/multi_point_worker.py:489` | `map-04 §2.1` | `SQUID-SIDE` | `—` |
| `FS-03` | `research/Full Scheduling Stack.md:96-108` | Fluidics runs before imaging and again after it, each call joined before the loop proceeds | `agrees` | `software/control/core/multi_point_worker.py:503-519` | `map-04 §2.1` | `SQUID-SIDE` | `—` |
| `FS-04` | `research/Full Scheduling Stack.md:100` | An abort between reagent delivery and imaging breaks the timepoint loop | `extends` | `software/control/core/multi_point_worker.py:509-511` | `map-04 §2.1` | `SQUID-SIDE` | `—` |
| `FS-05` | `research/Full Scheduling Stack.md:208` | A laser-autofocus failure saves a diagnostic image, is logged, and the run continues | `agrees` | `software/control/core/multi_point_worker.py:1218-1220` | `map-05 §3.2` | `—` | `—` |
| `FS-06` | `research/Full Scheduling Stack.md:337-343` | The fluidics stack owns a controller, a syringe pump, selector valves, a disc pump and an optional temperature controller | `agrees` | `software/control/fluidics.py:95-101` | `map-04 §1.1` | `SQUID-SIDE` | `—` |
| `FS-07` | `research/Full Scheduling Stack.md:349-358` | A sequence row is an eight-column CSV record with the listed column names | `agrees` | `fv2/software/sample_sequences/merfish-experiment.csv:1` | `map-03 §1.1` | `PINNED` | `—` |
| `FS-08` | `research/Full Scheduling Stack.md:349-358` | The schema description is silent on the sibling generation's model | `extends` | `sf/software/fluidics/sequences.py:65-76` | `map-03 §1.1` | `SF@HEAD` | `—` |
| `FS-09` | `research/Full Scheduling Stack.md:360-363` | The sequence table is split at the row named Imaging into before and after halves | `agrees` | `software/control/fluidics.py:149-150` | `map-06 §2.3` | `SQUID-SIDE` | `—` |
| `FS-10` | `research/Full Scheduling Stack.md:367-373` | Port selection rewrites the port field on the probe-flow rows before each round | `agrees` | `software/control/fluidics.py:303-306` | `map-06 §1.2` | `SQUID-SIDE` | `—` |
| `FS-11` | `research/Full Scheduling Stack.md:375` | The port list is supplied by a setter before the workflow starts | `agrees` | `software/control/fluidics.py:308-311` | `map-04 §2.1` | `SQUID-SIDE` | `—` |
| `FS-12` | `research/Full Scheduling Stack.md:380-391` | Sequence execution returns immediately, the join blocks, and emergency stop aborts pump and worker | `agrees` | `software/control/fluidics.py:274-278` | `map-04 §2.1` | `SQUID-SIDE` | `—` |
| `FS-13` | `research/Full Scheduling Stack.md:633` | Fluidics cannot be started, monitored or aborted remotely over the network interface | `agrees` | `software/control/microscope_control_server.py:674` | `map-04 §5.1` | `SQUID-SIDE` | `—` |
| `FS-14` | `research/Full Scheduling Stack.md:634` | An external scheduler cannot distinguish an imaging round from idle time | `agrees` | `software/control/core/multi_point_worker.py:504-519` | `map-04 §5.1` | `SQUID-SIDE` | `—` |
| `FS-15` | `research/Full Scheduling Stack.md:635` | The syringe pump reports no feedback on volume dispensed against volume commanded | `agrees` | `fv2/software/fluidics/control/tecancavro/models.py:327-335` | `map-02 §4.1` | `BOTH` | `—` |
| `FS-16` | `research/Full Scheduling Stack.md:636` | Fluidics hardware faults are not surfaced to the network control server | `agrees` | `software/control/microscope_control_server.py:374-375` | `map-04 §5.1` | `SQUID-SIDE` | `—` |
| `FS-17` | `research/Full Scheduling Stack.md:636` | Leak and pressure sensing is absent | `extends` | `fv2/software/fluidics/control/controller.py:326-339` | `map-02 §4.1` | `BOTH` | `—` |
| `FS-18` | `research/Full Scheduling Stack.md:637` | Port selection is entered by the operator before the run, with no runtime re-routing | `agrees` | `software/control/widgets.py:9657` | `map-04 §2.1` | `SQUID-SIDE` | `—` |
| `FS-19` | `research/Full Scheduling Stack.md:638` | The fluidics submodule directory is empty in the repository and needs separate initialisation | `agrees` | `software/control/fluidics.py:6` | `map-01 §1.3` | `PINNED` | `—` |

Forty-two rows: nine drawn from `research/Data Flow.md`, fourteen from `research/Error Recovery.md`
and nineteen from `research/Full Scheduling Stack.md`. Of these, twenty-nine are `agrees`, ten
`extends` and three `contradicts`; the three contradictions are the three rows carrying a `Finding`,
and `—` in the other thirty-nine cells is the required value there.

**The three contradictions, and why each is one.**

`DF-09` (`research/Data Flow.md:351`). The note lists a fluidics dispense log among the runtime
parameters that are not captured, and characterises the gap as the log not being linked to image
metadata. That presupposes the log. This map establishes that on a production path no such artifact is
produced: the one mechanism that could persist fluidics telemetry is the measurement CSV, whose
gate defaults to false (`fv2/software/fluidics/control/controller.py:154`) and which the two enabling
sites are hardware scripts rather than entry points
(`fv2/software/tests/demo.py:6`, `fv2/software/tests/startup.py:10`) {PINNED}, with the sibling
generation identical at `sf/software/fluidics/control/controller.py:154` {SF@HEAD} —
`map-01 §4.1`, `map-02 §4.3`, `map-06 §2.1` key `measurement-csv-gated-off`. The Squid side persists
no fluidics telemetry either: the acquisition record's whole fluidics content is one boolean
(`software/control/core/multi_point_controller.py:150-151`) {SQUID-SIDE} — `map-06 §2.3`. So the
missing link is not the defect the note names; there is nothing at either end to link. Under `§2.0`
rule 3 that is `contradicts`, and `FLA-F-110` records it.

`DF-05` (`research/Data Flow.md:255`). The note introduces the run-wide YAML record as sufficient to
reproduce or understand the run. For a run with fluidics it is not. `map-06 §2.3` enumerates eight
parameters a fluidics run consumes and the record omits — the round list
(`software/control/widgets.py:9657`, stored `software/control/fluidics.py:311`), the port-to-reagent
name mapping (`software/control/fluidics.py:83-87`), the sequence file's path and contents
(`software/control/fluidics.py:129`), the before-and-after partition
(`software/control/fluidics.py:149-150`), the fluidics configuration file
(`software/control/_def.py:1263`), the waste-port override passed as a literal
(`software/control/fluidics.py:100`), the observability flags, and per-round timing — against a record
whose fluidics contribution is the single boolean at
`software/control/core/multi_point_controller.py:150-151` {SQUID-SIDE}. A recorded port number would
not even resolve to a reagent, because the name mapping is not serialised. The status the note asserts
for its own subject is therefore materially different from this map's, which is `contradicts` rather
than the `extends` that `§2.0` rule 2 would give a merely incomplete specimen — `DF-06` is that
row, and the two are kept separate for exactly that reason. `FLA-F-111` records it.

`ER-08` (`research/Error Recovery.md:30-33`). The note's claim about the three hooks has two parts.
That `register_crash_handler` wraps `sys.excepthook`, `threading.excepthook` and
`sys.unraisablehook` is confirmed at `software/squid/logging.py:154-156`, with the routing into
`logger.exception` at `:166`. The consequence the note draws from it — that an unhandled exception
consequently reaches the log — does not hold process-wide. `software/main_hcs.py:16` is the one
installer, so a process that never imports that module runs with the stdlib defaults: the acquisition
watchdog's poll loop is guarded by its own `try` (`software/acquisition_watchdog/monitor.py:123`) and
nothing routes an escape through the framework — `map-05 §4` key `watchdog-no-crash-hooks`. On Windows
that process runs under `pythonw.exe`, which has no console and discards both streams
(`software/acquisition_watchdog/windows/install.ps1:10-12`), so the record has no destination —
`map-05 §4` key `pythonw-discard`. Within the GUI process the hooks do fire, but a handled exception
reported by `traceback.print_exc()` still bypasses the framework entirely
(`software/control/widgets.py:13578`, `:13600`, `:13611`) — `map-05 §4` key `traceback-print-exc`. The
quantifier is the material difference, which `§2.0` distinguishes from silence, and `FLA-F-112`
records it.

**Generation drift produced no contradiction, as `§2.0` rule 1 requires.** `FS-07` and `FS-08` are the
worked case: the note's eight-column CSV schema is right about the generation it describes, so it
takes `agrees` with `Target = PINNED`, and its silence about the sibling generation's discriminated
union takes a separate `extends` row with `Target = SF@HEAD`. `FS-19` is the second case and is the
subtler one: the note's claim that the submodule directory is empty and needs separate initialisation
remains true of the repository as committed, and this map's `PINNED` anchors resolve only because the
submodule was initialised at its already-recorded pin during scoping, which changed the working copy
and not any commit (`map-01 §1.3`, `scope.md` O5). A working-copy state this feature created is not
evidence against a note, so the row is `agrees`.

### 2.3 Overlapping headings that yield no claim row

**Target scope: SQUID-SIDE.**

Twenty-four of the forty-two `overlapping` headings supplied at least one row to `§2.2`. The
remaining eighteen are named here with the reason, so the difference between the two tables is
accounted for rather than left to inference. A heading that overlaps in subject but yields no claim is
a legitimate outcome: the criterion for a row is that **this map makes a counterpart assertion**, and
where it does not, a determination would be an opinion rather than a reconciliation.

| Heading | Why no claim row |
|---|---|
| `research/Data Flow.md:3` | The overview diagram restates the run-folder contents that `DF-02` and `DF-03` already determine at `:129`; a second row would double-count one claim |
| `research/Data Flow.md:183` | Per-format metadata placement inside TIFF, OME and zarr artifacts. `map-05 §3.2` inventories the same writers, but as sinks rather than as a per-format mapping, so there is no counterpart assertion about which field lands in which container |
| `research/Data Flow.md:325` | The runtime-parameter table's `Where stored` column names image metadata and the YAML record, never a log. `DF-04` and `DF-07` carry the two placements this map anchors; the rest concern camera and objective state, which this map does not treat |
| `research/Error Recovery.md:66` | The worker's exception handling for camera and autofocus failures. `FS-05` carries the one autofocus claim this map anchors; the camera paths have no counterpart here |
| `research/Error Recovery.md:180` | Serial reconnection and retry behaviour. `ER-09` carries the logging claim; the retry arithmetic itself is outside this map's subject |
| `research/Error Recovery.md:226` | The server's error-JSON response path, which this map does not dispute. This map's network-server claim concerns the **receive** path — no emission on dispatch (`map-05 §4` key `tcp-command-not-logged`) — which the note does not address, so there is nothing to reconcile against |
| `research/Error Recovery.md:250` | Autofocus thread-join behaviour and its recorded gap. The quoted emissions are inside the `squid.*` hierarchy and so reach the sinks `map-05 §3.1` inventories, but the note asserts nothing about their destination and this map asserts nothing about the join |
| `research/Error Recovery.md:266` | Laser-autofocus return-value semantics, as above |
| `research/Error Recovery.md:289` | The recovery matrix is a per-failure retry and continuation table. Its `Recovery Action` column names emissions in two rows, but the matrix's subject is recovery policy, on which this map makes no assertion |
| `research/Full Scheduling Stack.md:7` | Layer 0's existence and role. `map-04 §5.2` determines that the layer exists as code and `map-04 §5.1` that it reaches no fluidics method; both are carried by `FS-01`, whose note line is the layer's own limitation list |
| `research/Full Scheduling Stack.md:24` | Acquisition triggering through a Qt signal and an event wait. This map anchors the fluidics ordering inside the worker, not the trigger that starts it |
| `research/Full Scheduling Stack.md:40` | Script output streamed to a GUI panel. `map-05 §2.2` and `map-05 §3.3` record the same stream being re-emitted at DEBUG and exportable to a file, which is a consequence the note neither asserts nor denies; the note's claim is about the panel, and this map asserts nothing about the panel |
| `research/Full Scheduling Stack.md:143` | Layer 2's per-FOV loop. Existence is determined at `map-04 §5.2`; the loop's internals are below the fluidics interlock and this map records only that no fluidics reference lies inside them |
| `research/Full Scheduling Stack.md:212` | Layer 3's per-image orchestration, as above |
| `research/Full Scheduling Stack.md:396` | The stack diagram restates the layering and the fluidics call order that `FS-02` and `FS-03` determine from `:86`; a second row would double-count |
| `research/Full Scheduling Stack.md:469` | The concurrency summary lists threads by role. `map-05 §6.1` enumerates the threads that log, which is a different population — a thread appears there when it emits, and here when it exists — so no row pairs cleanly |
| `research/Full Scheduling Stack.md:506` | The MERFISH implementation walk-through restates the round structure that `FS-03`, `FS-10` and `FS-11` determine from their own note lines |
| `research/Full Scheduling Stack.md:613` | The timing profile's durations are measured figures from an experiment this map did not observe; NFR-4 admits no run, so this map holds no counterpart value and `ER-01` already carries the philosophy claim the section restates at `:625` |

### 2.4 The notes are not edited

**Target scope: SQUID-SIDE.**

The three notes and the sibling requirements file are inputs to this pass and nothing else. No line of
any of the four was changed, no correction was written into them, and no row above carries an edit
instruction against them. A contradiction is recorded in `map-07 §2.2` under this feature's own
identifier and stops there; whoever owns a note may act on it, and this artifact does not tell them to.

The verification is byte-level rather than a promise. Because the notes are untracked, a diff has no
recorded blob to compare against, so the test is `git hash-object` at the current path against the
value captured before the first deliverable line was written at
`.specs/features/fluidics-logging-architecture/spec-memory/checks/tree-baseline.md`:

| Input | Baseline value, and its line in the baseline capture | Re-derived at the current path |
|---|---|---|
| `research/Data Flow.md` | `3d96c43d654e7c36c08ce2a496b232a51466cf37`, at `.specs/features/fluidics-logging-architecture/spec-memory/checks/tree-baseline.md:151` | identical |
| `research/Error Recovery.md` | `f69e7b4b5e1e815ff96c7ec43e02973dd69de98b`, at `.specs/features/fluidics-logging-architecture/spec-memory/checks/tree-baseline.md:152` | identical |
| `research/Full Scheduling Stack.md` | `073ecd3c1092c58d060160a29f1814b0012832ee`, at `.specs/features/fluidics-logging-architecture/spec-memory/checks/tree-baseline.md:153` | identical |
| `.specs/features/operational-integrity/requirements.md` | `ad90b5021ea4a786dea770f0093179b41448ee0b`, at `.specs/features/fluidics-logging-architecture/spec-memory/checks/tree-baseline.md:161` | identical |

The relocation of the three notes from the repository root into `research/` moved bytes between paths
without changing them, which is what the four identities establish; the reasoning and the executed
check are recorded in this artifact's preamble.

_Provenance: `research/Data Flow.md`, `research/Error Recovery.md` and
`research/Full Scheduling Stack.md` (evidence source 7 of `map-00 §2.3`);
`.specs/features/fluidics-logging-architecture/spec-memory/checks/tree-baseline.md` for the four
baseline blob hashes; the parent repository at the
revision of `map-00 §2.1`; the counterpart evidence at `map-01 §1.3`, `map-01 §4.1`, `map-02 §4.1`,
`map-02 §4.3`, `map-03 §1.1`, `map-04 §1.1`, `map-04 §2.1`, `map-04 §5.1`, `map-04 §5.2`,
`map-05 §1`, `map-05 §2.1`, `map-05 §2.2`, `map-05 §3.1`, `map-05 §3.2`, `map-05 §4`,
`map-05 §5.1`, `map-05 §6.1`, `map-06 §1.2`, `map-06 §2.1` and `map-06 §2.3`._
