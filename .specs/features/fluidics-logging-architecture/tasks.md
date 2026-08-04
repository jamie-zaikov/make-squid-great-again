# Tasks: Fluidics Logging Architecture

<!-- This file is owned by the tasks-agent. Do not edit manually during SDD workflow. -->

## Overview

15 tasks in five dependency waves, producing ten `map-*.md` deliverable artifacts, a check harness,
a verification report, and a requirement-coverage closure record.

This is a **knowledge-artifacts-only** feature. Every task writes **exclusively** into
`.specs/features/fluidics-logging-architecture/spec-memory/`. No task may create or modify
production code, firmware, configuration, build files, CI, repo documentation, the three root notes,
or any sibling feature's spec. NFR-4 forbids any live run, simulation, or hardware access; NFR-4.1
forbids any new network query. All evidence gathering is reading plus read-only search restricted to
the whitelist `rg`, `grep`, `git grep`, `git ls-files`, `git status`, `fd`, `ls`, `wc`, `stat`, `git rev-parse`, `git hash-object` (never with `-w`).

The `task-executor` **authors markdown**; the `task-tester` stage **runs the design's verification
checks V1–V10** (`design.md` §6, ~line 1108), never a unit-test framework. Before the harness exists
(Task 12) a task's own last sub-task performs its checks by hand with whitelisted commands and logs
the result; from Task 13 onward the committed scripts do it.

| Wave | Tasks | Parallelisable | Blocked by |
|------|-------|----------------|------------|
| 0 — foundations | 1 | — | — |
| 1 — subject maps and evidence registers | 2, 3, 4, 5, 6, 7 | yes, all six | 1 |
| 2 — first-order dependents | 8, then 9 | no | 2–7 |
| 3 — last-order dependents | 10, then 11 | no | 8, 9 |
| 4 — verification | 12, then 13, then 14, then 15 | no | 1–11 |

Waves mark dependency strata, not concurrent execution: the orchestrator runs top-level tasks
**sequentially**, and each task states its true predecessors. "Parallelisable" records that the six
Wave 1 artifacts have no dependency on one another, so their relative order is free.

### Shared conventions binding every task

Read once, apply everywhere. The authority is `design.md` §2 (Conventions, ~line 162) and §4
(Register and table schemas, ~line 507); Task 1 transcribes §2 into `map-00 §1` so later tasks read
`map-00` rather than the design.

- **Evidence base.** `spec-memory/recon-logging.md`, `spec-memory/recon-fluidics.md`,
  `spec-memory/recon-fluidics-v2.md` (2,040 lines total), plus the working tree and `scope.md`
  O1–O8 / D1–D2. Each task below names the sections it must read; do not read all three reports
  end to end.
- **Notation tokens** — mandatory literal forms: `[ABSENT: predicate=… scope=…]`,
  `[COUNT n=… predicate=… scope=…]`, `[INFERENCE]` + a `basis:` clause, `[EXECUTED: …]`,
  `[DERIVED: …]`, `[MEASURED]`, `[PREDICATE-COMPLETE: predicate=… scope=…]`, target braces
  `{PINNED}` / `{SF@HEAD}` / `{BOTH}` / `{SQUID-SIDE}`, and one `_Provenance:` line per `##`
  heading (FR-1.3).
- **`[PREDICATE-COMPLETE …]` is mandatory inline at 36 sites / 37 token instances**, counted positively
  by site per `design.md` §6's token-scope rule (fenced specimens are not instances), enumerated in
  `design.md` §2.14's site table (~line 391). V4 rule (k) enforces this **non-advisorily**: (k1) a
  missing or malformed token at a listed site is a failure; (k2) an unqualified completeness word
  (`complete`, `exhaustive`, `every`, `all`, `the exact set`, `only callers`, `sole`) in claim
  position without an adjacent `[PREDICATE-COMPLETE …]`, `[ABSENT …]`, or `[COUNT …]` token is a
  failure, unless the site appears in §2.14's no-completeness-claim allowlist.
- **Wave 1 and Wave 2 subject artifacts emit collection tokens, never identifiers**:
  `[FINDING: <slug>]` and `[UNKNOWN: <one-sentence question>]`. `FLA-F-###` allocation happens only
  in Task 9. Writing a literal `FLA-F-###` in a Wave 1 artifact is a defect.
- **Descriptive, never prescriptive** (NFR-5). Remediation, proposals, and desired end states appear
  only inside a single `<!-- NON-NORMATIVE:BEGIN owner=… -->` fence that is the artifact's last
  section, with `owner=` ∈ {`operational-integrity`, `deferred-fluidics-remediation`}. `SHALL` is
  banned outside a quoted sibling-requirement identifier reference. No diff hunks, no patches, no
  edit instructions against anything outside `spec-memory/` (FR-21.2).
- **Self-containment** (NFR-9.1): `recon-` may appear only in a `_Provenance:` line or a register
  `Source` / `Source item` column. A required claim must be stated, never delegated to the recon.
- **Numbered headings** (`## 3. …`, `### 3.2 …`) and cross-references written `map-05 §3.2`.
- **Per-task self-check.** Every task's last sub-task runs its own read-only checks and records the
  result at `spec-memory/checks/selfcheck-task-NN.md`: what was asserted, the literal command or
  grep used, and pass/fail per assertion. These logs are the pre-harness test evidence and Task 14
  reconciles them against the scripted V1–V9 run.

---

## Wave 0 — Foundations

## Task 1: Establish `map-00-index.md` §1–§2 — conventions, bindings, and evidence basis

- [ ] 1. Establish `map-00-index.md` §1–§2 — conventions, bindings, and evidence basis

**Description:** Create the deliverable's entry point with its normative layer only: the artifact
map, the target-label bindings, the path-root resolution table, the global predicate-complete
disclosure, the identifier scheme, the non-normative fence definition, and the evidence basis.
§0 (headline abstract), §3 (coverage index), and §4 (register index) are **deliberately deferred to
Task 11** because they reference section numbers that do not yet exist. Everything every later task
needs in order to author consistently must be in this file when the task closes — later tasks read
`map-00`, not `design.md`.

**Sub-tasks:**
- [ ] 1.0. **Before writing any other line of this feature's deliverable**, capture
  `spec-memory/checks/tree-baseline.md`: the parent-repo HEAD SHA; the verbatim command
  `git status --porcelain -uall`; its full output sorted; and `git hash-object` for each of the three
  root notes and each sibling `requirements.md` read by this feature. This file is what makes V9(a)
  and V9(b) runnable at all — it records the tree the feature inherited, including the `/sdd-init`
  changes and the pre-existing untracked paths, none of which this feature is accountable for.
  Never re-capture it later.
- [ ] 1.1. Write `§1.1 Artifact map` — the ten `map-*.md` artifacts by relative path under
  `spec-memory/`, each with its subject and its position in reading order (`map-01` first among
  subject artifacts, per FR-1.2 / NFR-3.1). Rows for artifacts not yet written are expected; V1
  checks this index against the file set at the end.
- [ ] 1.2. Write `§1.2 Target labels` — bind `PINNED`, `SF@HEAD`, `BOTH`, `SQUID-SIDE` once to
  commit and path (`design.md` §2.7); list the banned attribution synonyms ("the pin", "the old
  tree", "the sibling tree", "upstream", "HEAD", "v2", "the new tree") and state that attribution is
  only ever a brace token, a section scope line, or a `Target` column.
- [ ] 1.3. Write `§1.3 Path roots and anchor form` — the three-row resolution table (no prefix →
  parent repo root; `fv2/` → `software/fluidics_v2/`; `sf/` → `fluidics/`), the backticked
  `path:line[-line]` anchor form, and the rule that a bare filename is never an anchor for a
  behavioural claim (NFR-1.1). Record why the prefixes exist: the three recon reports use three
  mutually inconsistent path conventions.
- [ ] 1.4. Write `§1.4 Notation tokens` — the literal grammar and one worked example each for
  `[ABSENT …]` (NFR-1.2), `[COUNT …]` (NFR-1.3), `[INFERENCE]` + `basis:` (NFR-2),
  `[EXECUTED: …]` (NFR-2.1), the `[MEASURED]` / `[DERIVED: …]` pair (FR-12, FR-14.3), and
  `[PREDICATE-COMPLETE …]` (FR-13, FR-11.1, FR-14.2). State the global predicate-complete
  narrowing here **and** the rule that it must be repeated inline at every completeness claim.
  Record the read-only command whitelist that a `predicate=` may use, and the `enum:` predicate form
  for enumeration-derived populations.
- [ ] 1.5. Write `§1.5 Identifier scheme` — `FLA-F-###` / `FLA-U-###` / `FLA-E-###`, zero-padded to
  three digits, semantically inert, unique per namespace, append-only, withdrawn rows keep their ID
  and gain `Status = withdrawn:<reason>`. State that bypass slugs and loss keys are deliberately
  *not* identifier namespaces. State the `[FINDING: …]` / `[UNKNOWN: …]` collection-token protocol
  and that zero such tokens may remain after Task 9. Present the grammar as a **plain literal inside a
  fenced block** — per `design.md` §6's token-scope rule a fenced token is a specimen, not an
  instance, so V6 skips it; no detached-bracket workaround is needed.
- [ ] 1.6. Write `§1.6 Non-normative quarantine` — the fence markers verbatim, the four rules (≤ 1
  fence per artifact; it is the last section; restricted `owner=`; "would require" phrasing with
  `SHALL` banned), and `§1.7 What this map is not` — no remediation, no prescription, sibling
  ownership cited by identifier and line only (NFR-5, NFR-8).
- [ ] 1.7. Write `§2 Evidence basis` (FR-1.6) — parent-repo commit `e34dec3d`, submodule pin
  `79c29140`, `fluidics/` tip `25ce11b`, plus the working-tree state note (`fluidics/` dirty with an
  untracked `server.py`) so staleness is detectable; the evidence-source list naming the three recon
  reports and the working tree; and the single authorised `git ls-remote` recorded as
  `[EXECUTED: …]` citing `scope.md` O8 (NFR-4.1). Verify each commit SHA with `git` read-only
  commands and record the command used — do not copy the SHAs from `design.md` on trust. State
  explicitly that the `git ls-remote` is spent and must not be re-run.
- [ ] 1.8. Write `§1.8 Section numbering and cross-reference form` (NFR-9) and the `_Provenance:`
  line rule (FR-1.3): one line per `##` heading in every subject artifact, listing the recon
  sections that section rests on.
- [ ] 1.9. Self-check and record at `spec-memory/checks/selfcheck-task-01.md`: every convention in
  `design.md` §2.1–§2.14 has a counterpart subsection in `map-00 §1` (enumerate the mapping
  explicitly, §2.n → `map-00 §1.x`); every commit SHA in §2 was re-derived by a recorded read-only
  command; §1.3's three path roots each resolve to a directory that exists (`ls`); `map-00` contains
  no `§0`, `§3`, or `§4` heading yet; `1.0`'s `checks/tree-baseline.md` exists and was captured
  before any other Task 1 output; and V9(a) as defined in `design.md` §6 (delta against the recorded
  baseline, `-uall`) reports no out-of-feature delta.

**Requirements:** FR-1, FR-1.3, FR-1.4, FR-1.5, FR-1.6, NFR-1, NFR-1.1, NFR-1.2, NFR-1.3, NFR-2,
NFR-2.1, NFR-3, NFR-4.1, NFR-5, NFR-7, NFR-8, NFR-9, NFR-9.1

**Design Reference:** `design.md` §1.2 (`map-00` outline, ~line 96), §2.1–§2.14 (Conventions,
~line 162), §3 (Identifier scheme, ~line 445).

**Files:** `spec-memory/map-00-index.md` (create), `spec-memory/checks/selfcheck-task-01.md`
(create).

**Completion criterion:** `map-00-index.md` exists with numbered sections `§1.1`–`§1.8` and `§2`,
and no `§0`/`§3`/`§4`. Every one of the seven token families appears with a literal grammar line and
a worked example. The label list, the banned-synonym list, the path-root table, the command
whitelist, the three `FLA-` namespaces, and the fence rules are each stated exactly once and are
greppable. `selfcheck-task-01.md` shows the §2.n → `§1.x` convention mapping complete with no gaps
and every SHA re-derived.

---

## Wave 1 — Subject maps and evidence registers

All six tasks depend only on Task 1 and are mutually independent. **No Wave 1 task may read another
Wave 1 artifact.** Cross-artifact coupling is limited to the three declared join keys, and it is
consumed in Wave 2, not produced here.

## Task 2: Write `map-01-divergence.md` — two-tree lineage, facade incompatibility, gap invariance

- [ ] 2. Write `map-01-divergence.md` — two-tree lineage, facade incompatibility, gap invariance

**Description:** The headline artifact and first in reading order. Establishes the two-tree lineage
and role framing, the facade-incompatibility finding as the central conclusion, and the invariance
of the logging gap across generations. Evidence: `recon-fluidics.md` §1, `recon-fluidics-v2.md` §12
and §12b, `scope.md` O7 and O8.

**Sub-tasks:**
- [ ] 2.1. `§1` two-tree comparison table (FR-2) — columns `Attribute`, `PINNED value + anchor`,
  `SF@HEAD value + anchor`, `Bears on what can be verified`. Cover remotes, tips, dates, ancestry,
  file counts, the `scope.md` O7 role sentences, and the method that established ancestry
  (`git merge-base`, recorded as `[EXECUTED: …]`). `§1.2` structural asymmetries (FR-2.1): firmware,
  test suite, CI, packaging, plus the explicit host-side-only statement that FR-5.2 builds on.
  `§1.3` the scoping state change (FR-2.2): submodule initialisation and the `RUN_FLUIDICS` gate
  with an anchor. `§1.4` the lineage correction (FR-2.3): four points, cross-linked to `FLA-E-001`
  in `map-08 §2` — cite the erratum by identifier, do not restate the superseded
  "change the submodule URL and re-pin" framing anywhere (propagation ban, checked by V9(e)).
- [ ] 2.2. `§2` the facade-incompatibility headline (FR-3, FR-3.1, FR-3.2). `§2.0` states
  import-time versus runtime compatibility as the central finding. `§2` table: `Point (a–e)`,
  `Facade anchor`, `SF@HEAD anchor`, `Failure mode`, `Mechanical?` ∈ {`yes`,`no`},
  `Why no supported path` (mandatory iff `Mechanical? = no`). All five points; the two non-mechanical
  ones are exactly those established in `recon-fluidics-v2.md` §12b.
- [ ] 2.3. `§3` the four-point PINNED verification (FR-3.3) under **its own heading, visibly
  separated from §2** — columns `Point (1–4)`, `Determination` (= `verified`), `Anchor(s)`,
  `Evidence kind` ∈ {`read`, `[EXECUTED …]`}. Report the verification; do not assume it.
- [ ] 2.4. `§2.6` states the consequence of repointing as an observation only (FR-3.4). The implied
  work goes in the artifact's single closing `NON-NORMATIVE` fence with
  `owner=deferred-fluidics-remediation`, together with FR-2.3's re-pinning mechanics, in
  "would require" phrasing.
- [ ] 2.5. `§4.1` invariance table (FR-4) — `Measure`, `PINNED value`, `SF@HEAD value`,
  `[COUNT …]` predicate, `Anchor` — covering print-site counts, logger-creation counts, and
  telemetry gating. **Re-derive every count by running its own predicate**; do not carry a figure
  from a recon report or from `design.md`. Where a recon figure disagrees with the re-derived one,
  emit `[FINDING: …]` and an `[UNKNOWN: …]` or an errata request for Task 7 rather than silently
  preferring either source (NFR-10). `§4.2` the explicit "changes" / "does not change" lists
  (FR-4.1), each item anchored.
- [ ] 2.6. Emit `[FINDING: <slug>]` and `[UNKNOWN: …]` tokens throughout; add a `_Provenance:` line
  per `##` heading; apply target labels per `map-00 §1.2`.
- [ ] 2.7. Self-check and record at `spec-memory/checks/selfcheck-task-02.md`: `§2` has exactly five
  point rows and every `Mechanical? = no` row has a non-empty `Why no supported path`; `§3` has
  exactly four rows, all `verified`, under its own `##`/`###` heading; every `[COUNT …]` in `§4.1`
  was re-run and matched (record command and output); one `_Provenance:` line per `##` heading; at
  most one fence and it is the last section; zero `FLA-F-###` literals in the file; no occurrence of
  the string `submodule url` outside a cross-reference to `FLA-E-001` and the fence; every anchor
  resolves (`stat` + `wc -l` per cited file).

**Requirements:** FR-1.2, FR-1.3, FR-2, FR-2.1, FR-2.2, FR-2.3, FR-3, FR-3.1, FR-3.2, FR-3.3,
FR-3.4, FR-4, FR-4.1, NFR-3.1

**Design Reference:** `design.md` §4.10 rows for `map-01 §1`–`§4.2` (~line 775), §2.11
(non-normative quarantine, ~line 300), §4.3 (`FLA-E-001` propagation ban, ~line 568), traceability
rows FR-2…FR-4.1 (~line 897).

**Files:** `spec-memory/map-01-divergence.md` (create),
`spec-memory/checks/selfcheck-task-02.md` (create).

**Completion criterion:** `map-01-divergence.md` exists with numbered sections `§1`–`§4` in that
order plus one trailing fence. The five-point, four-point, comparison, and invariance tables are all
present with the specified columns and no blank mandatory cells. Every count carries a `[COUNT …]`
token whose predicate was re-run with the recorded result matching `n=`. `selfcheck-task-02.md`
records all assertions above as passing.

---

## Task 3: Write `map-02-fluidics-device-layer.md` — transport, valves, actuation, telemetry

- [ ] 3. Write `map-02-fluidics-device-layer.md` — transport, valves, actuation, telemetry

**Description:** The device/wire layer across both generations: `controller.py`,
`selector_valve.py`, `syringe_pump.py`, `disc_pump.py`, `temperature_controller.py`, and the
SF@HEAD firmware. The largest artifact — a ~30-row byte-offset field map plus six FR-5 subjects,
two valve classes, four actuation subsystems, and the full telemetry disposition. Evidence:
`recon-fluidics.md` §2 (transport, valves, actuation, telemetry) and `recon-fluidics-v2.md` §2,
§5, §9, §11 — consult the recon reports at execution time; do not rely on this task text for
technical content. **R2 applies:** PINNED has no firmware, so a large class of FR-5/FR-6 claims is
host-side-only and needs FR-5.2 treatment plus dense target labelling.

**Sub-tasks:**
- [ ] 3.1. `§1` transport and packet format (FR-5) — all six subjects. `§1.3` status-frame field map
  (`Bytes`, `Field`, `Decode`, `Anchor`, `Target`) with a `[PREDICATE-COMPLETE …]` token, command
  form, over the decoder read plus an `rg` over the decode function. `§1.4` robustness table
  (`Property`, `Anchor`, `State` ∈ {`absent`,`disabled`,`present`}, `Observable consequence`,
  `Target`) — the `State` enum is what separates FR-5.1's disabled checks from absent ones.
  `§1.5` host-side-only declarations (FR-5.2): `Claim`, `Verifiable from`, `Tree required to
  verify`.
- [ ] 3.2. `§2` valve switching path (FR-6) — `§2.1`–`§2.2` both valve classes: topology and bus,
  command path caller→wire, index translation, initialisation, and on-device handling where the
  evidence permits. `§2.3` per-generation confirmation and error semantics (FR-6.1) over readback,
  mismatch, status consumption, and fault detail. `§2.4` valve classes with no production path
  (FR-6.2): `Class`, `Wrapper` (anchor or `[ABSENT …]`), `Production caller` (anchor or
  `[ABSENT …]`), `Actual callers`, with a `[PREDICATE-COMPLETE …]` token for the "only callers"
  claim.
- [ ] 3.3. `§3` actuation (FR-7) — `§3.1` four subsystems × the attribute set (`Subsystem`,
  `Device`, `Link + parameters`, `Through MCU?`, `Quantity commanded`, `Completion detection`,
  `Anchor`, `Target`). `§3.2` chaining and unit systems (FR-7.1): three unit systems with conversion
  anchors, plus the API/docstring/UI mismatch. `§3.4` production opcode set (FR-7.2): the enumerated
  set with a `[COUNT …]` token and a `[PREDICATE-COMPLETE …]` token, plus an unreachable-capability
  table (`Capability`, `Encoder anchor`, `Only callers`). **The opcode count is a known
  three-way discrepancy** (`recon-fluidics-v2.md` §2 and §11 say "exactly 4" then list five;
  `scope.md` says "only 5 of 24"): settle it by stating a predicate and scope and re-deriving the
  figure (NFR-1.3), never by preferring a source. If the re-derivation shows `scope.md`'s figure is
  wrong, write a note for the scope owner at `spec-memory/note-to-scope-owner-opcode-count.md` — do
  not absorb it as an errata row, do not silently restate it, and do not edit `scope.md`. `§3.5`
  temperature control per generation (FR-7.3) over readback, stabilization wait, and the
  never-started thread.
- [ ] 3.4. `§4` telemetry acquisition and disposition (FR-8) per `design.md` §4.7: `§4.1`
  disposition table (all nine columns, `Disposition` as a set from the closed vocabulary,
  `Persisted in production` a crisp `Yes`/`No`); `§4.2` sampling regime (FR-8.1) with the driving
  call-site table and an explicit scheduler-absence `[ABSENT …]` claim, on-device intervals labelled
  `SF@HEAD` only with an FR-5.2-style unverifiability note for PINNED; `§4.3` persistence gating
  (FR-8.2) with all six attributes as non-blank columns; `§4.4` sensor initialisation (FR-8.3) with
  the consequence column carrying `[INFERENCE]` + `basis:` where inferred; `§4.5`
  hardware/configuration mismatches (FR-8.4) with both anchor columns non-blank.
- [ ] 3.5. Place the six mandatory `[PREDICATE-COMPLETE …]` tokens for this artifact — `§1.3`,
  `§2.4`, `§3.4`, `§4.1`, `§4.2`, `§4.3` — at the placement `design.md` §2.14 specifies (line
  immediately below the heading or table caption). Confirm the **full partition** for this artifact —
  every section is in exactly one of the two lists — by checking that the ten allowlisted sites
  `§1.4`, `§1.5`, `§2.1`–`§2.3`, `§3.1`, `§3.2`, `§3.5`, `§4.4`, `§4.5` are on the
  no-completeness-claim allowlist and carry no token. If a V4(k2) completeness word fires at a
  `map-02` section named in neither list, it is an **unadjudicated hit**: resolve it into one of
  `design.md` §2.14's three recorded outcomes and record the resolution — never wave it through and
  never silence it by deleting the word.
- [ ] 3.6. Re-express every absence claim inherited from a recon report in `[ABSENT …]` form,
  supplying a predicate by running a read-only search where the recon recorded none (R6). Emit
  `[FINDING: …]` / `[UNKNOWN: …]` tokens; one `_Provenance:` line per `##` heading; target labels
  throughout.
- [ ] 3.7. Self-check and record at `spec-memory/checks/selfcheck-task-03.md`: the six
  `[PREDICATE-COMPLETE …]` sites are present and well-formed and no seventh site was invented;
  every `[COUNT …]` and `[ABSENT …]` predicate re-run with matching result (record commands and
  outputs, including the opcode re-derivation); no blank cells in the columns `design.md` §4.7 marks
  non-blank; `Disposition`, `State`, `Through MCU?`, and `Persisted in production` values all inside
  their vocabularies; every anchor resolves; every claim sentence carries a target label or sits
  under a target scope line; zero `FLA-F-###` literals.

**Requirements:** FR-1.3, FR-5, FR-5.1, FR-5.2, FR-6, FR-6.1, FR-6.2, FR-7, FR-7.1, FR-7.2, FR-7.3,
FR-8, FR-8.1, FR-8.2, FR-8.3, FR-8.4, NFR-1.2, NFR-1.3, NFR-3

**Design Reference:** `design.md` §4.7 (telemetry disposition, ~line 708), §4.10 rows for
`map-02` (~line 780), §2.14 site table rows `map-02 §1.3`/`§2.4`/`§3.4`/`§4.1`/`§4.2`/`§4.3`
(~line 393), §4.3 opcode-count paragraph (~line 600), R2 and R6 (~line 1297, ~line 1333).

**Files:** `spec-memory/map-02-fluidics-device-layer.md` (create),
`spec-memory/checks/selfcheck-task-03.md` (create), optionally
`spec-memory/note-to-scope-owner-opcode-count.md`.

**Completion criterion:** `map-02-fluidics-device-layer.md` exists with numbered sections `§1`–`§4`
and all fourteen specified tables present with their exact column sets. Exactly six
`[PREDICATE-COMPLETE …]` tokens, at the six listed sites. Every `[COUNT …]` and `[ABSENT …]`
predicate re-runs to the recorded value. `selfcheck-task-03.md` records all assertions as passing,
with the opcode-set re-derivation shown in full.

---

## Task 4: Write `map-03-fluidics-orchestration.md` — sequences, protocols, config, entry points

- [ ] 4. Write `map-03-fluidics-orchestration.md` — sequences, protocols, config, entry points

**Description:** The orchestration layer — `experiment_worker.py`, the two operations modules,
configuration and entry points — across both generations, including the schema and format migration
between them. Evidence: `recon-fluidics.md` §2 (sequence execution, config) and
`recon-fluidics-v2.md` §3, §6, §7, §10. This artifact owns the telemetry-adjacent orchestration
material only; the telemetry disposition table itself belongs to Task 3 and must not be restated
here.

**Sub-tasks:**
- [ ] 4.1. `§1.1`–`§1.2` sequence and protocol execution (FR-9) — one schema table per generation
  (`Field`, `Type`, `Meaning`, `Anchor`), plus validation, the execution loop and its ordering, the
  callback/progress contract, the abort mechanism, and the polling points. `§1.1` carries a
  `[PREDICATE-COMPLETE …]` token, command form, over the per-generation field set; `§1.5` inherits
  that token rather than adding its own.
- [ ] 4.2. `§1.3` operations primitives (FR-9.1) — primitive → owning class → anchor, plus the
  application-mode mapping, with a `[PREDICATE-COMPLETE …]` token scoped to the class bodies.
- [ ] 4.3. `§1.4` error taxonomy (FR-9.2) — the flattening point and the abort channel both
  anchored, the abort/failure conflation stated, and the string-matching consumer named with an
  anchor.
- [ ] 4.4. `§1.5` schema and format migration (FR-9.3) — `PINNED key`, `SF@HEAD key`,
  `Change kind` ∈ {`renamed`,`renested`,`revalued`,`added`,`removed`,`strictness`}, `Anchor(s)`.
- [ ] 4.5. `§2.1` configuration surface, gates, and entry points (FR-10) — config files and loaders;
  the gate table (`Flag`, `Declaration anchor`, `Reader anchor`, `Default`, `Overridden where`);
  every entry point that can start fluidics. `§2.3` per-component simulation classes. `§2.1` and
  `§2.3` each carry a `[PREDICATE-COMPLETE …]` token, command form.
- [ ] 4.6. `§2.2` dead and unread configuration keys (FR-10.1) — `Key`, `Declaration anchor`,
  `Reader` (anchor or `[ABSENT …]`), `Overriding literal + anchor`, `Target`; declaration and
  reader/override anchors both mandatory; plus a `[PREDICATE-COMPLETE …]` token for the
  "keys no code reads" population.
- [ ] 4.7. `§2.4` deployed-configuration availability (FR-10.2) — the availability statement plus
  the cross-link the verification clause requires. The cross-link target is one or more
  `FLA-U-###` rows in `map-08 §1`; since Task 7 authors that register independently, express the
  dependency as an `[UNKNOWN: …]` token here and let Task 9's rewrite pass resolve it to the
  identifier — do not guess a `FLA-U-###` number.
- [ ] 4.8. Emit `[FINDING: …]` / `[UNKNOWN: …]` tokens; one `_Provenance:` line per `##` heading;
  target labels throughout; re-express inherited absence claims in `[ABSENT …]` form with a
  supplied predicate where the recon gave none (R6).
- [ ] 4.9. Self-check and record at `spec-memory/checks/selfcheck-task-04.md`: exactly five
  `[PREDICATE-COMPLETE …]` tokens at `§1.1`, `§1.3`, `§2.1`, `§2.2`, `§2.3`, all well-formed, with
  `§1.5` visibly inheriting `§1.1`'s; every predicate re-run and matching; `Change kind` values
  inside the closed vocabulary; FR-10.1's two anchor columns non-blank on every row; the telemetry
  disposition table does **not** appear here (grep for its column headers); no `FLA-U-###` or
  `FLA-F-###` literal present; every anchor resolves.

**Requirements:** FR-1.3, FR-9, FR-9.1, FR-9.2, FR-9.3, FR-10, FR-10.1, FR-10.2, NFR-1.2, NFR-3

**Design Reference:** `design.md` §4.10 rows for `map-03` (~line 788), §2.14 site table rows
`map-03 §1.1`/`§1.3`/`§2.1`/`§2.2`/`§2.3` (~line 399), traceability rows FR-9…FR-10.2 (~line 923).

**Files:** `spec-memory/map-03-fluidics-orchestration.md` (create),
`spec-memory/checks/selfcheck-task-04.md` (create).

**Completion criterion:** `map-03-fluidics-orchestration.md` exists with numbered sections `§1`–`§2`
and the six specified tables. Exactly five `[PREDICATE-COMPLETE …]` tokens at the five listed sites.
FR-10.2's cross-link is present as an `[UNKNOWN: …]` token or a resolved reference, never as a
guessed identifier. `selfcheck-task-04.md` records all assertions as passing.

---

## Task 5: Write `map-04-squid-integration.md` — facade, lifecycle, acquisition, driver reach

- [ ] 5. Write `map-04-squid-integration.md` — facade, lifecycle, acquisition, driver reach

**Description:** The Squid-side integration surface — the facade, its lifecycle, acquisition-loop
coupling, GUI wiring, cross-boundary state defects — and the reach of other modules: schedulers,
network servers, out-of-process drivers. Evidence: `recon-fluidics.md` §1.3, §3, §5 and
`recon-fluidics-v2.md` §8, §12b; plus `.specs/features/scheduler-instrument-api/requirements.md`
and the three root notes for FR-20.1's named components (read-only). **Two seeded errata bear
directly on this artifact:** the `log_callback` assignment is `software/control/widgets.py:9931`
(not `:9932`) and the worker callbacks are `widgets.py:10096-10103` (not `:9096-9103`). Both
superseded anchors carry `Propagation ban = yes`. In **this** artifact they must not appear at all —
the errata rows that legitimately carry them live in `map-08 §2`, not here. V9(e) greps for the
literals and fails any occurrence not accompanied on the same line by its correcting anchor and an
`FLA-E-` identifier, so an unaccompanied mention here is a failure.

**Sub-tasks:**
- [ ] 5.1. `§1.1` facade public API (FR-19) — `Method`, `Anchor`, `Purpose`, with a
  `[PREDICATE-COMPLETE …]` token scoped to the facade class. `§1.2` lifecycle sites — `Phase`
  (construct / open hardware / teardown), `Anchor`, `Released` vs `Leaked` handles.
- [ ] 5.2. `§2.1` acquisition-loop coupling (FR-19.1) — a numbered, anchored ordered step list, the
  stated round↔time-point relation, and round-list production and parsing.
- [ ] 5.3. `§3` GUI action map (FR-19.2) — `Operator action`, `Widget anchor`, `Facade method +
  anchor`, `Gating note`; the gating inconsistency noted; a `[PREDICATE-COMPLETE …]` token over the
  widget population.
- [ ] 5.4. `§4` cross-boundary state defects (FR-19.3) — `State`, `Mechanism`,
  `Clearing paths + anchors`, `Non-clearing paths + anchors`, `Consequence` with `[INFERENCE]` +
  `basis:` where inferred. No completeness token here (allowlisted).
- [ ] 5.5. `§5.1` driver reach (FR-20) — `Module`, `Can control fluidics?` ∈ {`Yes`,`No`},
  `Can disable fluidics?` ∈ {`Yes`,`No`}, `Evidence` (anchor or `[ABSENT …]`); two separate booleans
  because FR-20 requires the questions answered separately. Completeness tokens: an `enum:` form
  over the four named candidate drivers **plus** a command form for the "any scheduler component"
  claim. `§5.2` scheduler component existence (FR-20.1) — `Component named by`,
  `Exists as code?` ∈ {`Yes`,`No`}, `Anchor or [ABSENT …]`, with a predicate for each absence and an
  `enum:` `[PREDICATE-COMPLETE …]` token over the components named by sibling specs and root notes.
  `§5.3` concurrent-driver interactions (FR-20.2) — the cross-check claim with a predicate or an
  anchor.
- [ ] 5.6. Cite sibling specifications by identifier plus path and line only; never copy a
  requirement body; annotation pointers ≤ 10 words (NFR-8). Emit `[FINDING: …]` / `[UNKNOWN: …]`
  tokens; `_Provenance:` line per `##` heading; target labels (largely `SQUID-SIDE`, with `PINNED` /
  `SF@HEAD` where the claim is generation-specific).
- [ ] 5.7. Self-check and record at `spec-memory/checks/selfcheck-task-05.md`: exactly four
  `[PREDICATE-COMPLETE …]` sites (`§1.1`, `§3`, `§5.1`, `§5.2`) with `§5.1` carrying both an `enum:`
  and a command form; `§4` carries none; both FR-20 booleans present and populated on every `§5.1`
  row; `rg -n 'widgets\.py:9932|widgets\.py:9096-9103'` returns zero matches in this file; every
  anchor resolves, with `widgets.py` anchors checked against `wc -l` since the file is ~10,000
  lines and an off-by-1000 typo is the known failure mode; no requirement body copied from a sibling
  spec (spot-check every sibling citation); zero `FLA-F-###` literals.

**Requirements:** FR-1.3, FR-19, FR-19.1, FR-19.2, FR-19.3, FR-20, FR-20.1, FR-20.2, NFR-1.1, NFR-8

**Design Reference:** `design.md` §4.10 rows for `map-04` (~line 808), §2.14 site table rows
`map-04 §1.1`/`§3`/`§5.1`/`§5.2` (~line 403), §4.3 seeded errata (~line 584), §2.13 (sibling
citation rule, ~line 339).

**Files:** `spec-memory/map-04-squid-integration.md` (create),
`spec-memory/checks/selfcheck-task-05.md` (create).

**Completion criterion:** `map-04-squid-integration.md` exists with numbered sections `§1`–`§5` and
the seven specified tables. Exactly four `[PREDICATE-COMPLETE …]` sites, five token instances
(`§5.1` carries two). Neither banned anchor literal appears. Every `widgets.py` anchor verified
against the file's actual line count. `selfcheck-task-05.md` records all assertions as passing.

---

## Task 6: Write `map-05-system-logging.md` — framework, main log, sinks, bypasses, concurrency

- [ ] 6. Write `map-05-system-logging.md` — framework, main log, sinks, bypasses, concurrency

**Description:** The system-wide logging architecture: framework and configuration, the main log's
identity and lifecycle, the complete sink inventory, the bypass register, structured-versus-
unstructured and log-derived consumers, and logging under concurrency. Evidence:
`recon-logging.md` §1–§8 primarily, plus `recon-fluidics.md` §2.7 and `recon-fluidics-v2.md` §9
for the fluidics-side sinks that appear in the inventory.

**This task owns the bypass slug vocabulary.** `map-05 §4`'s `Key` column is a declared join key
that Task 8 (`map-06 §1.1`'s `Bypass` column) and V5's join both consume. The slugs must be fixed,
lowercase-hyphen, unique, and complete before Task 8 starts — a slug renamed later breaks a
downstream join. `design.md` §4.6 (~line 658) lists eleven example slugs; treat them as the
starting vocabulary, extend as the evidence requires, and state the final vocabulary in one place in
`§4`.

**Sub-tasks:**
- [ ] 6.1. `§1.1` logging framework subjects (FR-11) — `Concern`, `Anchor`, `Detail` with the format
  string quoted verbatim; `[PREDICATE-COMPLETE …]` over every handler class and filter defined.
  `§1.2` configuring call sites (FR-11.1) enumerated with the completeness predicate in NFR-1.2
  form, plus the entry points with no file sink named, and its own `[PREDICATE-COMPLETE …]`.
  `§1.3` logger-naming conventions (FR-11.2) — `Convention`, `Example anchors`, `Prevalence`
  (`[COUNT …]`), `Consequence for hierarchy filtering`, plus a `[PREDICATE-COMPLETE …]`.
- [ ] 6.2. `§2.1` main-log attributes (FR-12) — `Attribute` (per-platform path / creating handler /
  level / encoding / rotation policy / retention / duplicate guard), `Value`, `Anchor`,
  `Evidence kind` ∈ {`read`, `[DERIVED …]`, `[MEASURED]`}. The evidence base holds **no** measured
  platform values, so every `platformdirs`-resolved path takes `[DERIVED: …]`. The single-main-log
  uniqueness claim carries a `[PREDICATE-COMPLETE …]` over the handler-creating sites; the seven
  listed attributes themselves do not (allowlisted). `§2.2` what reaches the main log (FR-12.1) —
  record classes plus the hard-startup-requirement claim anchored with its failure behaviour, and a
  `[PREDICATE-COMPLETE …]`.
- [ ] 6.3. `§3.0` the records-versus-logs definition in prose (FR-13.1). `§3.1`–`§3.3` the sink
  inventory as **three partitioned tables** (text log sinks; structured record artifacts;
  user-initiated exports) with the eleven columns of `design.md` §4.4 — `In main log` is `Yes`/`No`
  with no blanks, `Role` carries the structural nuance, `Flows through logging framework` is
  mandatory on `§3.2`, and `Bypass` is non-`—` iff `In main log = No`. **Each of the three captions
  carries its own `[PREDICATE-COMPLETE …]` token** (three instances). `§3.4` absence classes
  (FR-13.2) with the six mandatory rows plus the four further supported rows, each formally an
  `[ABSENT …]` claim; state in one line that the class list is open, and carry **no** completeness
  token (allowlisted). `§3.5` log-embedded instrumentation (FR-13.3) — `Producer`, `Anchor`,
  `Emitted format`, with a `[PREDICATE-COMPLETE …]`.
- [ ] 6.4. `§4` the bypass register (FR-14) with the eleven columns of `design.md` §4.6: fix the
  slug vocabulary; `Output ends up` from the closed vocabulary including `nowhere`;
  `Consequence rank` a dense unique integer ranking (FR-14.1); `Largest by volume = yes` on
  **exactly one** row; `Platform` and `Evidence kind` carrying `[MEASURED]` or `[DERIVED: …]`
  (FR-14.3). Carries a `[PREDICATE-COMPLETE …]`. `§4.2` loggers outside the configured hierarchy
  (FR-14.2) — `Module`, `Anchor`, `Logger name produced`, `Termination` from its closed vocabulary,
  `Evidence kind` ∈ {`read`, `[INFERENCE] basis:<…>`}; the header carries both the `[COUNT …]` and
  the `[PREDICATE-COMPLETE …]` over the same predicate and scope.
- [ ] 6.5. `§5.1` the structured-versus-unstructured determination with a supporting predicate;
  `§5.2` log-parsing consumers (FR-15, FR-15.1) — `Consumer`, `Anchor`, `Pattern`,
  `Producing anchor`, `Consequence of rewording` with `[INFERENCE]` where inferred, plus a
  `[PREDICATE-COMPLETE …]`.
- [ ] 6.6. `§6.1` threads that log (FR-16) — `Thread`, `Anchor`, `Logger name`, plus a
  `[PREDICATE-COMPLETE …]`; `§6.2` the queue-funnel absence claim in `[ABSENT …]` form and the
  subprocess sink derivation traced end to end; `§6.3` sink-resolution defects (FR-16.1) —
  `Defect`, `Mechanism`, `Resulting path or collision`,
  `Verification method` ∈ {`static-read`,`replica-run`,`observation`}, no completeness token
  (allowlisted); `§6.4` runtime knobs (FR-16.2) — `Knob`, `Kind`, `Default`, `Reader anchor`,
  `Reachable from a configuration file?`, with a `hardcoded-constant` + `No` row being the
  not-configurable marking, plus a `[PREDICATE-COMPLETE …]`.
- [ ] 6.7. Ensure the local FR-13↔FR-14 join is satisfiable inside this one file: every `§3` row
  with `In main log = No` carries a `Bypass` value that is either a `Key` present in `§4` or a
  string prefixed `exempt:` with a reason. Re-express every inherited predicate-less absence claim
  in `[ABSENT …]` form with a freshly run search (R6). Emit `[FINDING: …]` / `[UNKNOWN: …]` tokens;
  `_Provenance:` line per `##` heading; target labels (`SQUID-SIDE` mostly, `PINNED`/`SF@HEAD` for
  the Tecan and uvicorn sinks).
- [ ] 6.8. Self-check and record at `spec-memory/checks/selfcheck-task-06.md`: fourteen
  `[PREDICATE-COMPLETE …]` sites present and well-formed (`§1.1`, `§1.2`, `§1.3`, `§2.1`, `§2.2`,
  `§3.1`, `§3.2`, `§3.3`, `§3.5`, `§4`, `§4.2`, `§5.2`, `§6.1`, `§6.4`) and none at the allowlisted
  sites `§3.4`, `§6.3`; the FR-13↔FR-14 join computed and closed with zero unmatched rows; `§4`'s
  `Key` column unique with a dense `Consequence rank` and exactly one `Largest by volume = yes`; no
  blank cells in any column `design.md` §4.4/§4.6 marks non-blank; every closed-vocabulary cell
  inside its value set; every `[COUNT …]` and `[ABSENT …]` predicate re-run and matching; every
  `[MEASURED]` occurrence justified (expected: zero); every anchor resolves; zero `FLA-F-###`
  literals. Record the final bypass slug vocabulary verbatim in the self-check log so Task 8 can
  join against a stated list.

**Requirements:** FR-1.3, FR-11, FR-11.1, FR-11.2, FR-12, FR-12.1, FR-13, FR-13.1, FR-13.2,
FR-13.3, FR-14, FR-14.1, FR-14.2, FR-14.3, FR-15, FR-15.1, FR-16, FR-16.1, FR-16.2, NFR-1.2,
NFR-1.3, NFR-2

**Design Reference:** `design.md` §4.4 (sink inventory, ~line 610), §4.5 (absence classes,
~line 638), §4.6 (bypass register, ~line 654), §4.10 rows for `map-05` (~line 815), §2.14 site
table rows `map-05 §1.1`…`§6.4` (~line 407), §2.6 (`[MEASURED]`/`[DERIVED]`, ~line 236), R3
(~line 1304).

**Files:** `spec-memory/map-05-system-logging.md` (create),
`spec-memory/checks/selfcheck-task-06.md` (create).

**Completion criterion:** `map-05-system-logging.md` exists with numbered sections `§1`–`§6`, the
three partitioned sink tables, the bypass register with a fixed unique slug vocabulary, and all
remaining specified tables. Fourteen `[PREDICATE-COMPLETE …]` token instances across fourteen sites
(`§3` contributes three of them, one per partition caption). The FR-13↔FR-14 join closes with zero unmatched `In main log = No` rows.
`selfcheck-task-06.md` records all assertions as passing and states the final bypass slug
vocabulary.

---

## Task 7: Write `map-08-evidence-registers.md` — unknowns register and errata register

- [ ] 7. Write `map-08-evidence-registers.md` — unknowns register and errata register

**Description:** The two registers that make statements *about the evidence base* rather than about
the code. Authored in Wave 1 deliberately: it front-loads the strictest completeness rule and
captures the errata that Waves 1–3 must not propagate. Inputs are the three uncertainty sections
(`recon-logging.md` §9, `recon-fluidics.md` §4, `recon-fluidics-v2.md` §13) plus `scope.md` O5, O7,
O8 — read only those sections. `map-07` (findings) is a separate artifact owned by Task 9; this task
does not write it. This task is the **sole allocator** of `FLA-E-###` and of the `FLA-U-###`
baseline.

**Sub-tasks:**
- [ ] 7.1. `§1` unknowns register (FR-22) with the ten columns of `design.md` §4.2. Fix the
  source-numbering convention in the section prose: `recon-logging.md` §9 items 1–10 and
  `recon-fluidics-v2.md` §13 items 1–10 are already numbered; `recon-fluidics.md` §4 is an
  **unnumbered bullet list** whose items are numbered **1–6 in document order**, and every such row
  additionally records `Source key` (the bullet's first six words) so the mapping survives a future
  re-reading (R5).
- [ ] 7.2. **Re-derive the baseline count** with a stated predicate and record it as a `[COUNT …]`
  token; do not trust `design.md`'s arithmetic of 26 (NFR-1.3, R5). The register must have **≥** that
  many rows. Where the re-derived figure differs from 26, record the difference and its basis
  explicitly rather than adjusting silently. Apply the splitting rule (NFR-6): one source item may
  expand into several rows each citing the same `Source` — `recon-fluidics-v2.md` §13 item 2 bundles
  four sub-questions and item 10 bundles three unread areas — but **merging is forbidden**: two
  source items may never share a row.
- [ ] 7.3. Populate `Disposition` ∈ {`carried-forward`, `resolved`, `superseded`} (FR-22.1) with the
  conditional columns enforced: `Resolution evidence` non-empty **iff** `resolved` (FR-22.2),
  `Superseded by` non-empty **iff** `superseded`, `What would resolve it` and `Obtainability`
  non-empty **iff** `carried-forward`. Per R4, `recon-logging.md` §9 items 1, 2, 8 and
  `recon-fluidics.md` §4 items 1, 2 are plausibly `resolved` or `superseded` given `scope.md` O5,
  O7, O8 — but **no verdict is pre-decided**: `resolved` requires a new anchor or an `[EXECUTED …]`
  check, never inference (NFR-6). Where the resolving evidence would need a live run or a further
  network query, the row stays `carried-forward` with `Obtainability = blocked:NFR-4` or
  `blocked:NFR-4.1`.
- [ ] 7.4. `§2` errata register (NFR-10.1) with the eight columns of `design.md` §4.3. Write
  `FLA-E-001` first, as fixed by requirements: `recon-fluidics.md` §1.4, superseded claim
  "change the submodule URL and re-pin", `Kind = stale`, corrected by `scope.md` O8,
  `Propagation ban = yes`, `Finding = —` (FR-2.3, NFR-10.1).
- [ ] 7.5. **Transcribe the two seeded, externally adjudicated errata** from `design.md` §4.3's
  table verbatim as `FLA-E-002` and `FLA-E-003` (allocation order after `FLA-E-001`): the
  `log_callback` assignment `widgets.py:9932` → corrected to `:9931`, and the worker callbacks
  `widgets.py:9096-9103` → corrected to `:10096-10103`. Both `Kind = wrong`,
  `Propagation ban = yes`, `Finding = —`. **Do not re-derive these two** — they are already
  adjudicated. Record in the section prose that the two superseded anchors are V9(e) propagation-ban patterns,
  permitted in this file **only** on their own errata rows alongside their correcting anchors and
  nowhere else — V9(e) fails any unaccompanied occurrence, not the presence of the literal.
- [ ] 7.6. **Adjudicate every remaining R1 contradiction first-hand** — the six enumerated in `design.md` R1 that §4.3 has not already adjudicated, plus any further instance this pass surfaces — against the tree by
  re-resolving anchors and re-running counts — a read, never a run. Where the tree settles it,
  `Kind = wrong` with the correcting anchor; where the tree cannot settle it,
  `Kind = internal-conflict`, which **requires** a companion finding — emit
  `[FINDING: source-conflict-<slug>]` so Task 9 allocates it, and leave the `Finding` cell as that
  token for Task 9's rewrite pass. Never resolve a conflict by preferring one report (NFR-10). The
  `Report` column vocabulary covers only the three recon reports and is not widened; a defect in
  `scope.md` is reported to the scope owner in a `spec-memory/` note instead. For the substantive
  instance — the opcode count — record that it is settled per NFR-1.3 by stating a predicate and
  scope and re-deriving the figure, never by preferring a source, and reference
  `spec-memory/note-to-scope-owner-opcode-count.md` by path if a scope-owner note is warranted.
  **Do not read `map-02`** — independent re-derivation is intended, so this task takes no dependency
  on Task 3, and V8's repeated-fact check reconciles the two statements if they disagree.
- [ ] 7.7. `§1` carries an `enum:`-form `[PREDICATE-COMPLETE …]` token naming the three source
  sections; `§2` carries **none** (errata are opened as found — allowlisted). State FR-22.3
  structurally: new unknowns raised while authoring are distinguishable by the `new:` prefix in
  `Source`. One `_Provenance:` line per `##` heading.
- [ ] 7.8. Self-check and record at `spec-memory/checks/selfcheck-task-07.md`: the baseline count
  re-derived with the command shown, and the row count ≥ it; every source item in
  {`recon-logging.md §9 item 1..10`, `recon-fluidics.md §4 item 1..6`,
  `recon-fluidics-v2.md §13 item 1..10`} appears at least once in `Source` (set-difference computed
  and empty); no two source items share a row; `Source key` populated on every
  `recon-fluidics.md §4` row and `—` elsewhere; every conditional column satisfied for its
  disposition; `FLA-U-###` and `FLA-E-###` unique and zero-padded; `FLA-E-001` matches the fixed
  content; `FLA-E-002`/`003` match the seeded rows' substance; every remaining R1 contradiction
  adjudicated in this task has an errata row with first-hand correcting evidence, and the self-check
  lists which were adjudicated and how many, rather than asserting a count fixed in advance; every
  `Kind = internal-conflict` row has a `Finding` cell holding a `[FINDING: …]` token; exactly one
  `[PREDICATE-COMPLETE …]` token, `enum:` form, at `§1`; `scope.md` unchanged.

**Requirements:** FR-1.3, FR-2.3, FR-22, FR-22.1, FR-22.2, FR-22.3, NFR-1.3, NFR-4.1, NFR-6,
NFR-10, NFR-10.1

**Design Reference:** `design.md` §4.2 (unknowns register, ~line 537), §4.3 (errata register and
seeded entries, ~line 568), §3 (identifier scheme, ~line 445), R1 / R4 / R5 (~line 1274, ~1213,
~1222).

**Files:** `spec-memory/map-08-evidence-registers.md` (create),
`spec-memory/checks/selfcheck-task-07.md` (create), optionally a scope-owner note under
`spec-memory/`.

**Completion criterion:** `map-08-evidence-registers.md` exists with `§1` and `§2`. `§1` has at
least as many rows as the re-derived baseline, every source item represented, no merged rows, and
every conditional column satisfied. `§2` has `FLA-E-001` with its fixed content, the two seeded rows
transcribed, and a row for each remaining R1 contradiction adjudicated in this task — the six enumerated in `design.md` R1 plus any further instance surfaced, with the number recorded in the self-check rather than fixed here; all three seeded/fixed
rows carry `Propagation ban = yes`. `selfcheck-task-07.md` shows the source set-difference empty and
the baseline re-derivation in full.

---

## Wave 2 — First-order dependents

## Task 8: Write `map-06-fluidics-observability.md` — sink inventory and lost observability

- [ ] 8. Write `map-06-fluidics-observability.md` — sink inventory and lost observability

**Description:** The fluidics observability inventory with main-log reachability, and the register of
lost observability. **Depends on Task 6** for the bypass slug vocabulary its `Bypass` column joins
to (read the final vocabulary from `map-05 §4` and from
`spec-memory/checks/selfcheck-task-06.md`), and on **Task 3** for the telemetry disposition table,
which it must reference by `map-02 §4.1` and **must not restate**. Evidence: `recon-logging.md`
§3a, §7c, §7d; `recon-fluidics.md` §2.7; `recon-fluidics-v2.md` §9.

**Sub-tasks:**
- [ ] 8.1. `§1.1` fluidics observability inventory (FR-17) with the nine columns of `design.md`
  §4.8. `In main log` is `Yes`/`No` with **no blanks** — FR-17's reachability column. `Source
  section` records which evidence-base section named the sink, which is what makes the completeness
  check a set-difference. The section header carries an `enum:`-form `[PREDICATE-COMPLETE …]` token
  whose `predicate=` names the source enumeration (`recon-logging.md §3a, §7c, §7d`;
  `recon-fluidics.md §2.7`; `recon-fluidics-v2.md §9`). `Bypass` values must be slugs that exist in
  `map-05 §4`'s `Key` column, or `—`.
- [ ] 8.2. `§1.2` the bridge's path into the main log (FR-17.1) as a four-part anchored statement:
  the `log_callback` default, its call sites, its **sole** assigning site, and the failure mode when
  unassigned. Carries a `[PREDICATE-COMPLETE …]`, command form, over the sole-assigning-site claim
  and the number and identity of the message sites using the callback. **Use the corrected anchor
  `software/control/widgets.py:9931`** — `FLA-E-002` bans the `:9932` framing.
- [ ] 8.3. `§1.3` stream-destination mismatch (FR-17.2) — both stream destinations anchored, plus a
  redirection `[ABSENT …]` claim. No completeness token.
- [ ] 8.4. `§2.1` lost-observability register (FR-18) with the eight columns of `design.md` §4.9:
  `Key` a unique lowercase-hyphen slug, `Loss mechanism` from its closed vocabulary,
  `What would be required to observe it` non-blank, `Source item` citing
  `recon-fluidics-v2.md §9 bullet <n>` / `recon-fluidics.md §2.7 item <n>` / `new:map-NN §x.y`.
  Carries an `enum:`-form `[PREDICATE-COMPLETE …]` over the two named recon sections.
- [ ] 8.5. `§2.2` correlation identifiers (FR-18.1) — `Identifier`, `Exists internally` ∈
  {`Yes`,`No`}, `Anchor`, `Emitted on any output` ∈ {`Yes`,`No`},
  `Where it would appear if emitted`; no blanks in the two booleans; plus a
  `[PREDICATE-COMPLETE …]`, command form. `§2.3` run reproducibility (FR-18.2) — a persisted-field
  table (`Field`, `Anchor`), an enumerated omitted-parameter list with a
  `[PREDICATE-COMPLETE …]`, and one explicit determination line *reconstructible from its own
  metadata* ∈ {`Yes`,`No`,`Partial`} with a stated reason.
- [ ] 8.6. Emit `[FINDING: …]` / `[UNKNOWN: …]` tokens; `_Provenance:` line per `##` heading; target
  labels throughout.
- [ ] 8.7. Self-check and record at `spec-memory/checks/selfcheck-task-08.md`: five
  `[PREDICATE-COMPLETE …]` sites (`§1.1` `enum:`, `§1.2` command, `§2.1` `enum:`, `§2.2` command,
  `§2.3` command) and none at `§1.3`; every `Bypass` value present in `map-05 §4`'s `Key` column
  (join computed, zero unmatched); every fluidics sink named in the enumerated source sections
  present in `§1.1` (set-difference empty, with the extracted source list shown); every
  `recon-fluidics-v2.md` §9 bullet and `recon-fluidics.md` §2.7 item present in `§2.1`'s
  `Source item` (set-difference empty); `In main log` and both FR-18.1 booleans non-blank on every
  row; `Loss mechanism` values inside the closed vocabulary; the telemetry disposition table is
  **not** restated (grep its column headers against this file); `widgets.py:9932` absent; zero
  `FLA-F-###` literals; every anchor resolves.

**Requirements:** FR-1.3, FR-17, FR-17.1, FR-17.2, FR-18, FR-18.1, FR-18.2, NFR-8, NFR-9,
NFR-9.1

**Design Reference:** `design.md` §4.8 (observability inventory, ~line 722), §4.9
(lost-observability register, ~line 746), §2.14 site table rows `map-06 §1.1`/`§1.2`/`§2.1`/`§2.2`/
`§2.3` (~line 419).

**Files:** `spec-memory/map-06-fluidics-observability.md` (create),
`spec-memory/checks/selfcheck-task-08.md` (create).

**Completion criterion:** `map-06-fluidics-observability.md` exists with `§1` and `§2` and the five
specified tables. Five `[PREDICATE-COMPLETE …]` tokens at the five listed sites, two in `enum:`
form. Both set-differences (sinks, loss items) are empty and the `Bypass`→`map-05 §4` join has zero
unmatched values. `selfcheck-task-08.md` records all assertions as passing with the extracted source
lists shown.

---

## Task 9: Write `map-07-findings-register.md` and allocate every `FLA-F-###`

- [ ] 9. Write `map-07-findings-register.md` and allocate every `FLA-F-###`

**Description:** The single point of finding-identifier allocation. Depends on Tasks 2–6 and 8
having emitted their `[FINDING: …]` tokens. This task collects every token across
`map-01`…`map-06`, allocates one `FLA-F-###` per **distinct slug** in one pass, writes the register,
then rewrites every token to its identifier across the whole set. It also appends the
`[UNKNOWN: …]` items raised during authoring to `map-08 §1` as `new:`-sourced rows. This is the only
task authorised to edit another task's artifact, and only for these two mechanical rewrites.

**Sub-tasks:**
- [ ] 9.1. Collect: `rg -n '\[FINDING: [a-z0-9-]+\]' spec-memory/map-0*.md` across `map-01`…`map-06`
  and `map-08`. Build the distinct-slug list with every site that references it. Record the raw
  collection output in the self-check log so the allocation is auditable.
- [ ] 9.2. `§1` the `Class` vocabulary printed in full — the 25 values of `design.md` §4.1 — since
  the enum check validates against this printed list. State that extending the vocabulary means
  adding the value here.
- [ ] 9.3. `§2` the findings register with the eleven columns of `design.md` §4.1. Allocate
  `FLA-F-001` upward in ascending order, one per distinct slug, zero-padded to three digits.
  `Consequence` is **non-blank and must state an observable effect**; `Severity` is optional and
  never a substitute for it (this is how FR-21's "no entry classified by severity alone" is
  enforced, and R9 is why `Consequence` is the validated column). `Target` is exactly one of the
  four labels with no blanks (FR-21.4). `Verification` from its closed vocabulary. `Refs` carries at
  least one `map-NN §x.y`.
- [ ] 9.4. Ensure every FR-21.1 mandatory class has at least one row: `raising-stub`,
  `thread-never-started`, `inverted-branch`, `unreachable-branch`, `assert-only-validation`,
  `unreachable-capability`, `unrunnable-script`, `missing-config-key` — exactly the eight of
  `design.md` §4.1, which is a prefix of the vocabulary; no value from `dead-code` onward is mandatory.
  Also ensure `source-conflict` rows exist for every `Kind = internal-conflict` erratum in
  `map-08 §2` (NFR-10). If a mandatory class has no row because no such defect was encountered, that
  is a signal to re-check the subject artifacts before proceeding — record the outcome either way.
- [ ] 9.5. `§3` forwarded observations (FR-21.3) — every row with `Forwarded = forwarded:security`
  listed by name and anchor, with an explicit "not actioned in this feature; no owning feature
  named" sentence. **Secret values never appear anywhere in the deliverable**: a forwarded secret
  observation records its type and `path:line` only. Report, do not fix (FR-21.2): no patch, no
  diff, no edit instruction.
- [ ] 9.6. Rewrite pass: replace every `[FINDING: <slug>]` token in `map-01`…`map-06` and `map-08`
  with its allocated `FLA-F-###`, and every `Finding` cell in `map-08 §2` holding a token with the
  identifier. Make no other change to those files.
- [ ] 9.7. Append pass: for every `[UNKNOWN: …]` token raised in `map-01`…`map-06`, append a row to
  `map-08 §1` with `Source = new:map-NN §x.y` (FR-22.3) and the conditional columns satisfied per
  its disposition, then remove the token from the subject artifact — replacing it with the
  `FLA-U-###` reference where the prose needs one. Allocate `FLA-U-###` continuing `map-08`'s
  existing sequence; never renumber an existing row. Resolve `map-03 §2.4`'s FR-10.2 cross-link to
  its real `FLA-U-###` here.
- [ ] 9.8. `§2` carries **no** `[PREDICATE-COMPLETE …]` token — FR-21's population is the defects
  *encountered*, so the register asserts no completeness, which is also why Task 10 may append to
  it. One `_Provenance:` line per `##` heading.
- [ ] 9.9. Self-check and record at `spec-memory/checks/selfcheck-task-09.md`: **zero remaining
  `[FINDING:` or `[UNKNOWN:` tokens anywhere in `spec-memory/map-*.md`** (the terminal check);
  `FLA-F-###` unique, zero-padded, contiguous from 001; every `FLA-F-###` cited anywhere in the set
  resolves to a row here; every FR-21.1 mandatory class present at least once (set-difference over
  the printed vocabulary, shown); every `Class` value inside the printed vocabulary; `Consequence`
  non-blank on every row; no row with a `Severity` value and an empty `Consequence`; every `Target`
  populated; `§3` lists exactly the `forwarded:security` rows; no secret-shaped value anywhere in
  the file; `git diff --stat` over `map-01`…`map-06` and `map-08` shows only token→identifier
  substitutions and `map-08` row appends.

**Requirements:** FR-10.2, FR-21, FR-21.1, FR-21.2, FR-21.3, FR-21.4, FR-22.3, FR-1.5, NFR-9,
NFR-10

**Design Reference:** `design.md` §4.1 (findings register and `Class` vocabulary, ~line 502), §3
(identifier scheme, ~line 445), §2.10 (collection tokens, ~line 283), §2.14 no-completeness-claim
allowlist entry for `map-07 §2` (~line 433), R9 (~line 1378), D-7 (~line 1426).

**Files:** `spec-memory/map-07-findings-register.md` (create); mechanical edits to
`spec-memory/map-01-divergence.md`, `map-02-fluidics-device-layer.md`,
`map-03-fluidics-orchestration.md`, `map-04-squid-integration.md`, `map-05-system-logging.md`,
`map-06-fluidics-observability.md`, `map-08-evidence-registers.md`;
`spec-memory/checks/selfcheck-task-09.md` (create).

**Completion criterion:** `map-07-findings-register.md` exists with `§1` (full printed `Class`
vocabulary), `§2` (the register, all eleven columns, no blank mandatory cells), and `§3` (forwarded
observations). Zero `[FINDING:` and zero `[UNKNOWN:` tokens remain in any `map-*.md`. Every
`FLA-F-###` citation in the set resolves and no identifier is duplicated. Every FR-21.1 mandatory
class has at least one row. `selfcheck-task-09.md` records the collection output, the allocation
table, and every assertion as passing.

---

## Wave 3 — Last-order dependents

## Task 10: Write `map-09-reconciliation.md` — sibling requirements and root notes

- [ ] 10. Write `map-09-reconciliation.md` — sibling requirements and root notes

**Description:** The two reconciliation passes. Depends on every subject artifact (it cites their
anchors and `map-NN §x.y` refs as supporting evidence) and on Task 9, to which it appends new
findings continuing the `FLA-F` sequence — safe because the register is append-only. Inputs:
`.specs/features/operational-integrity/requirements.md:139-191` and the three root notes
`Data Flow.md`, `Error Recovery.md`, `Full Scheduling Stack.md`. **All four inputs are strictly
read-only** — the notes and the sibling spec must be byte-unchanged when this task closes, verified
  by V9(b) against the `git hash-object` values recorded in `checks/tree-baseline.md`.

**Sub-tasks:**
- [ ] 10.1. `§1.0` state the `confirms` / `refines` / `contradicts` decision rule explicitly,
  including "generation drift is not contradiction" and "silence is not contradiction", so the
  determinations are reproducible rather than a matter of taste (D-12).
- [ ] 10.2. `§1` the OI reconciliation table (FR-23) with the eight columns of `design.md` §4.11.
  The annotation set is fixed as **the four gap-table rows at
  `operational-integrity/requirements.md:188-191`**, one per `OI-LOG-001`…`004`, giving **exactly
  four primary rows**. The two inline confirmed-gap notes at `:145-147` and `:164-165` are
  additional annotations on OI-LOG-001 and OI-LOG-004; where an inline note differs in substance
  from its table row, add an `OI-LOG-00n inline` sub-row with its own determination. Locate
  counterpart evidence per `design.md` §5.1 step 2: OI-LOG-001 → `map-05 §1.1`; OI-LOG-002 →
  `map-05 §4` and `map-04 §5`; OI-LOG-003 → `map-05 §5` and `map-06 §2`; OI-LOG-004 →
  `map-05 §2.1`. `Annotation pointer` is ≤ 10 words identifying which annotation, **never its
  text** (NFR-8); requirement bodies are never copied; citations are identifier plus path and line.
- [ ] 10.3. Every `Determination = contradicts` row carries a required `Finding` (FR-23.2). Emit
  `[FINDING: oi-<slug>]` with `Class = oi-contradiction` and a consequence noting that the
  annotation predates this map; then allocate the identifier by **appending** to `map-07 §2`,
  continuing the `FLA-F` sequence — never renumbering an existing row — and write the resulting
  identifier into the `Finding` cell. FR-23.3 is a discipline constraint, not a table: no
  prescriptive `SHALL` about desired system logging behaviour attributed to this feature may appear
  anywhere.
- [ ] 10.4. `§2.0` state the `agrees` / `extends` / `contradicts` decision rule, including the
  explicit rule that a root-note claim describing the CSV / `sequence_name` model is `agrees` with
  `Target = PINNED` plus a separate `extends` row — **not** `contradicts` — so the pass does not
  manufacture contradictions out of generation drift.
- [ ] 10.5. `§2` root-notes reconciliation (FR-24) as **two tables** per `design.md` §4.12. First
  the overlap-triage table (`Note`, `Heading`, `Line`, `Verdict` ∈ {`overlapping`,
  `non-overlapping`}, `Topic`) over every H1–H3 heading of the three notes, enumerated with
  `rg -n '^#{1,3} '` and carrying a command-form `[PREDICATE-COMPLETE …]` token — recording
  `non-overlapping` verdicts too, so the selection is auditable (D-11). Then the determination table
  (`Claim key` ∈ `DF-##`/`ER-##`/`FS-##` sequential in note order, `Note line`, `Claim` ≤ 20 words,
  `Determination`, `Map anchor`, `Map ref`, `Target`, `Finding` required iff `contradicts`).
- [ ] 10.6. Every `contradicts` row emits `[FINDING: note-<slug>]` with `Class =
  note-contradiction`, allocated by appending to `map-07 §2` as in 10.3. `§2.4` states explicitly
  that the notes are never edited.
- [ ] 10.7. One `_Provenance:` line per `##` heading; target labels where a claim is
  fluidics-specific and `—` otherwise; `§1` carries no completeness token (the four `OI-LOG-*` rows
  are a fixed population, allowlisted) while `§2`'s triage table carries one.
- [ ] 10.8. Self-check and record at `spec-memory/checks/selfcheck-task-10.md`: `§1` has exactly
  four primary rows plus any inline sub-rows; every `contradicts` row in both tables has a
  non-empty `FLA-F-###` that resolves to a row in `map-07 §2`; every appended `map-07` row continues
  the sequence with no renumbering (`git diff` on `map-07` shows appends only); exactly one
  `[PREDICATE-COMPLETE …]` token, at `§2`'s triage table, and its `rg -n '^#{1,3} '` predicate
  re-run with every returned heading present in the triage table (set-difference empty, output
  shown); every `Map ref` resolves to an existing numbered heading; no requirement body or
  annotation text copied; no `SHALL` outside a quoted sibling identifier;
  V9(b) as defined in `design.md` §6 — `git hash-object` for the three root notes and
  `operational-integrity/requirements.md` matching the hashes recorded in `checks/tree-baseline.md` —
  reports them unchanged; zero `[FINDING:` tokens remaining in this file
  after allocation.

**Requirements:** FR-1.3, FR-23, FR-23.1, FR-23.2, FR-23.3, FR-24, FR-24.1, FR-24.2, NFR-8, NFR-9

**Design Reference:** `design.md` §4.11 (OI reconciliation table, ~line 824), §4.12 (root-notes
reconciliation, ~line 849), §5.1 (method, ~line 1014), §2.14 site table row `map-09 §2` (~line 425),
D-11 and D-12 (~line 1419, ~line 1424).

**Files:** `spec-memory/map-09-reconciliation.md` (create); append-only edits to
`spec-memory/map-07-findings-register.md`; `spec-memory/checks/selfcheck-task-10.md` (create).

**Completion criterion:** `map-09-reconciliation.md` exists with `§1` (exactly four primary
`OI-LOG-*` rows) and `§2` (triage table over every enumerated H1–H3 heading plus the determination
table). Every `contradicts` row carries a resolving `FLA-F-###`. The three root notes and the
sibling `requirements.md` are byte-unchanged. `selfcheck-task-10.md` records the heading enumeration
and every assertion as passing.

---

## Task 11: Complete `map-00-index.md` §0, §3, and §4

- [ ] 11. Complete `map-00-index.md` §0, §3, and §4

**Description:** Close the entry point now that every section number exists. Adds the headline
abstract, the reader-question coverage index, and the register index. Depends on Tasks 1–10:
§3 and §4 reference section numbers and register identifiers, and §0's headline rests on `map-01`'s
verified evidence. Touches only `map-00-index.md`.

**Sub-tasks:**
- [ ] 11.1. `§0` the headline abstract (FR-1.2, NFR-3.1) — the generation divergence stated **in the
  entry point itself as an anchored abstract, not a pointer**. Every headline bullet carries an
  anchor, or an in-place `[INFERENCE]` with a `basis:` clause (NFR-2.2), and ends with a
  `→ map-NN §x` pointer. Headline conclusions must rest on verified evidence: cite `map-01 §3`'s
  `verified` determinations, not assumption. `§0` sits physically first in the file, and
  `map-00 §1.1`'s reading order keeps `map-01` first among the subject artifacts — FR-1.2 is
  satisfied both ways its verification clause can be read.
- [ ] 11.2. `§3` the coverage index (FR-1.1) — a reader-question → artifact-section table covering
  at minimum: (a) how fluidics control is implemented and works → `map-02 §1`–`§4`, `map-03
  §1`–`§2`, `map-04 §1`–`§5`; (b) how logging is performed system-wide → `map-05 §1`–`§6`,
  `map-06 §1`–`§2`; the headline (generation divergence) → `map-00 §0`, `map-01 §1`–`§4`; findings,
  unknowns, errata, reconciliation → `map-07 §2`–`§3`, `map-08 §1`–`§2`, `map-09 §1`–`§2`;
  deliverable discipline → `map-00 §1`–`§2`. Verify each referenced section number exists before
  writing the row.
- [ ] 11.3. `§4` the register index (FR-1.5, NFR-9) — pointers to the `FLA-F` / `FLA-U` / `FLA-E`
  namespaces with their owning artifact and section, plus pointers to the two slug tables (bypass
  keys in `map-05 §4`, loss keys in `map-06 §2.1`), so a downstream feature can cite by identifier
  without opening a subject artifact.
- [ ] 11.4. Update `§1.1`'s artifact map so every row points at a file that now exists, and confirm
  no artifact exists that `§1.1` does not list (the V1 both-directions check).
- [ ] 11.5. Self-check and record at `spec-memory/checks/selfcheck-task-11.md`: every
  `map-NN §x.y` reference in `§0`, `§3`, `§4`, and `§1.1` resolves to an existing numbered heading
  (extraction + set-membership, output shown); every `§1.1` row resolves to a file in
  `spec-memory/map-*.md` and every such file appears in `§1.1`; every `§0` bullet carries an anchor
  or an `[INFERENCE]` + `basis:`; every `§0` anchor resolves; `§0` is the first section in the file;
  the three `FLA-` namespaces and both slug tables are each pointed at exactly once in `§4`.

**Requirements:** FR-1, FR-1.1, FR-1.2, FR-1.5, NFR-2.2, NFR-3.1, NFR-9

**Design Reference:** `design.md` §1.2 (`map-00` outline §0/§3/§4, ~line 105), traceability rows
FR-1…FR-1.5 (~line 890), NFR-2.2 and NFR-3.1 rows (~line 983), D-2 (~line 1371).

**Files:** `spec-memory/map-00-index.md` (modify), `spec-memory/checks/selfcheck-task-11.md`
(create).

**Completion criterion:** `map-00-index.md` contains `§0` first, then `§1`, `§2`, `§3`, `§4`. The
coverage index has a row for each of the five reader-question groups and every referenced section
number resolves. `§4` points at all three `FLA-` namespaces and both slug tables. `§1.1` and the
file set agree in both directions. `selfcheck-task-11.md` records all assertions as passing.

---

## Wave 4 — Verification

Wave 4 is four sequential tasks, not one: the harness is authored (12), the scripted classes are run
and repaired to green (13), the two manual classes are performed and the report published (14), and
requirement coverage is closed (15). Splitting them keeps each independently completable and
independently verifiable — a harness bug, a deliverable repair, a human read pass, and a coverage
audit are four different kinds of work with four different failure modes.

## Task 12: Build the check harness — `spec-memory/checks/*` and the table-spec file

- [ ] 12. Build the check harness — `spec-memory/checks/*` and the table-spec file

**Description:** Write the table-spec file and the nine check scripts. Running them, adjudicating
the advisory lints, repairing failures, and publishing the report belong to Tasks 13 and 14 — this
task delivers the harness only. **The scripts are `spec-memory` supporting artifacts — never repo
tooling, never wired into CI, never committed as repo documentation** (D-13, NFR-7). They are
read-only and restricted to the whitelist `rg`, `grep`, `git grep`, `git ls-files`, `git status`,
`fd`, `ls`, `wc`, `stat`, `git rev-parse`, `git hash-object` (never with `-w`), so that running a check cannot itself violate NFR-4. A check that would
need to execute application code is **not written**; the corresponding claim stays an unknown in
`map-08 §1` instead.

**Sub-tasks:**
- [ ] 12.1. Write `spec-memory/checks/table-spec.<ext>` — a machine-readable transcription of
  `design.md` §4 (~line 507): per named table, its column list, which columns are non-blank, which
  are closed vocabularies with their full value sets, which are conditionally mandatory
  (`Resolution evidence` iff `Disposition = resolved`; `Superseded by` iff `superseded`;
  `What would resolve it` / `Obtainability` iff `carried-forward`; `Why no supported path` iff
  `Mechanical? = no`; `Finding` iff `contradicts`; `Finding` iff `Kind = internal-conflict`), and
  which are uniqueness-constrained (`ID` per namespace, `Key` per register, dense unique
  `Consequence rank`, exactly one `Largest by volume = yes`). This file drives V7, the
  highest-yield check.
- [ ] 12.2. Write `checks/v1_structure.py` (V1) — enumerate `spec-memory/map-*.md`; assert `map-00`
  exists; assert every relative link and every artifact named in `map-00 §1.1` resolves to a file in
  the set and vice versa: no orphan artifact, no dangling index row. Discharges FR-1, FR-1.1
  section existence, NFR-7.
- [ ] 12.3. Write `checks/v2_anchors.py` (V2) — **First, evaluate the revision guard of `design.md` §6** — parent-repo HEAD matches
  `map-00 §2`, the `software/fluidics_v2` gitlink matches the recorded pin, the submodule is
  actually checked out, and `fluidics/` is present. If any assertion fails, report **blocked**,
  not pass and not fail, and evaluate nothing further. Then extract backticked
  `path:line[-line]` tokens, apply
  the `map-00 §1.3` path-root table, `stat` the file, compare the cited line against `wc -l`; emit
  unresolved and out-of-range anchors. **Record the stated limitation in the script header: it
  proves the line exists, not that it says what is claimed.** Draw NFR-1's ten-claim content sample
  deterministically — every *k*-th anchored claim in document order, *k* chosen to yield ≥ 10 across
  the set — and emit the sample list so it is re-drawable.
- [ ] 12.4. Write `checks/v3_predicates.sh` (V3) — **Apply `design.md` §6's token-scope rule: strip
  fenced blocks before extracting, so a specimen's illustrative predicate is never executed and its
  didactic value never compared against the live tree.** **First, evaluate the revision guard of `design.md` §6** — parent-repo HEAD matches
  `map-00 §2`, the `software/fluidics_v2` gitlink matches the recorded pin, the submodule is
  actually checked out, and `fluidics/` is present. If any assertion fails, report **blocked**,
  not pass and not fail, and evaluate nothing further. A count mismatch caused by tree
  drift is repaired by **restoring the tree**, never by correcting the count or opening an erratum.
  Then extract `predicate=` / `scope=` / `n=` from every
  `[ABSENT …]` and `[COUNT …]` token; **reject any predicate whose command is outside the
  whitelist** and report it as a failure rather than skipping it silently; execute; compare. Counts
  must match exactly; absence claims must return zero matches or exactly the recorded
  dev-tool-only matches. Also re-run the **command-form** `predicate=` of every
  `[PREDICATE-COMPLETE …]` token with the same extractor and whitelist; skip `enum:`-form tokens and
  route them to V5.
- [ ] 12.5. Write `checks/v4_lint.py` (V4) with **one rule per check and per-rule counts**: (a)
  every `[INFERENCE]` followed by `basis:`; (b) no `SHALL` outside a quoted sibling identifier; (c)
  remediation vocabulary (`should`, `recommend`, `fix`, `add a`, `must be changed`) only inside a
  `NON-NORMATIVE` fence; (d) ≤ 1 fence per artifact and it is the last section; (e) `owner=` ∈
  {`operational-integrity`, `deferred-fluidics-remediation`}; (f) no diff-hunk **signature** (`^@@ .* @@`, or `^--- ` immediately followed by `^+++ `; a bare `^---` is markdown's separator and is not tested),
  `^---`, `^@@`); (g) `recon-` only in `_Provenance:` lines or register source columns; (h) one
  `_Provenance:` line per `##` heading; (i) every heading in a fluidics artifact carries a target
  scope line or all its claim sentences carry a `{TARGET}` token; (j) platform-conditional rows
  carry `[MEASURED]` or `[DERIVED …]`; **(k) the inline completeness qualifier, non-advisory, two
  sub-rules — (k1) every one of the 36 mandatory sites in `design.md` §2.14 carries a well-formed
  `[PREDICATE-COMPLETE: predicate=… scope=…]` at the specified placement (37 token instances
  expected); (k2) no unqualified completeness word in claim position without an adjacent
  `[PREDICATE-COMPLETE …]`, `[ABSENT …]`, or `[COUNT …]`, with §2.14's no-completeness-claim list as
  the rule's allowlist.** Rules (i) and the numeric-literal-without-`[COUNT …]` heuristic are
  **advisory** and require human adjudication; the script must mark which rules are advisory. Rule
  (k) is not among them.
- [ ] 12.6. Write `checks/v5_registers.py` (V5) — the seven set-difference computations:
  (1) `map-08 §1` row count ≥ the re-derived baseline and every source-item key present in
  `Source`; (2) every `recon-fluidics-v2.md §9` bullet and `recon-fluidics.md §2.7` item present in
  `map-06 §2.1`'s `Source item`; (3) every `map-05 §3` row with `In main log = No` has a `Bypass`
  present as a `Key` in `map-05 §4` or prefixed `exempt:`; (4) every FR-21.1 mandatory class present
  in `map-07`'s `Class`; (5) every `contradicts` row in `map-09` has a non-empty `FLA-F-###` that
  exists in `map-07`; (6) every `Kind = internal-conflict` erratum has a companion finding;
  (7) every fluidics sink named in the enumerated source sections present in `map-06 §1.1`. Each
  `enum:`-form `[PREDICATE-COMPLETE …]` token is one such set-difference.
- [ ] 12.7. Write `checks/v6_refs.py` (V6) — extract all `map-NN §x.y` references and all numbered
  headings, assert every reference resolves; extract all `FLA-[FUE]-\d{3}` citations and all
  register ID cells, assert every citation resolves and no ID is duplicated; assert **zero**
  remaining `[FINDING:` / `[UNKNOWN:` collection tokens.
- [ ] 12.8. Write `checks/v7_tables.py` (V7) driven **entirely** by `table-spec`, with no schema
  knowledge hardcoded in the script — per table, validate the column list, non-blank columns, closed
  vocabularies, conditional mandates, and uniqueness constraints.
- [ ] 12.9. Write `checks/v8_facts.py` (V8, scripted half) — build a repeated-fact table (the same
  quantitative fact asserted in more than one artifact: print counts, opcode-set size, commit SHAs,
  the anchor cited for a given named claim) and assert identical values.
- [ ] 12.10. Write `checks/v9_boundary.sh` (V9) — (a) load `spec-memory/checks/tree-baseline.md`; if
  it is absent, empty, or missing its recorded capture command, **report V9(a) as failed — never as
  passed**; otherwise run `git status --porcelain -uall` and assert every entry that is new relative
  to the baseline, or whose status code changed, has a path under
  `.specs/features/fluidics-logging-architecture/`. `-uall` is required: with the default `-unormal`
  the untracked `.specs/` collapses to one entry and the check becomes vacuous. Print each
  out-of-feature delta for adjudication rather than silently failing, and never re-capture the
  baseline; (b) re-derive `git hash-object` for each of the three root notes and each sibling
  `requirements.md`, compare against the hashes recorded in the baseline, and report any mismatch as
  a failure; (c) exactly one `git ls-remote` occurrence across the
  set and zero other network tokens (`git fetch`, `curl`, `wget`, `http` outside a remote URL cited
  as evidence); (d) no diff hunks and no imperative file-edit instruction outside a fence; (e) the
  propagation bans — `rg -i 'submodule url'` matches only inside `FLA-E-001` and the `map-01` fence
  with no match asserting the URL must change, plus the two seeded-erratum literals
  `widgets.py:9932` and `widgets.py:9096-9103`, each permitted in `map-*.md` **only on an errata row
  that also carries its correcting literal** (`widgets.py:9931`, `widgets.py:10096-10103`) **and** an
  `FLA-E-` identifier. Implement as two pipelines per pattern, both required to return zero lines:
  `rg -n --glob 'map-*.md' '<banned>' | rg -v '<correcting>'` and
  `rg -n --glob 'map-*.md' '<banned>' | rg -v 'FLA-E-'`. Do **not** implement this as a presence
  ban — NFR-10.1 requires the superseded claim to be named in its erratum, so a presence ban fails a
  correct register. No markdown column parsing; `rg` only;
  (f) forwarded security rows contain no secret-shaped value.
- [ ] 12.11. Harness self-check, recorded at `spec-memory/checks/selfcheck-task-12.md`: all ten
  files exist under `spec-memory/checks/`; grep each script for its own command usage and confirm
  every invoked external command is inside the whitelist; confirm no script writes, creates,
  deletes, or mutates `git` state; confirm no script is referenced from any CI config, `Makefile`,
  `pyproject.toml`, or repo documentation; confirm `v7_tables.py` reads its schema only from
  `table-spec`; run each script once against the current set and record that it **executes and
  produces a report** (failures it reports are Task 13's input, not this task's failure).

**Requirements:** NFR-1, NFR-1.1, NFR-1.2, NFR-1.3, NFR-2, NFR-2.1, NFR-3, NFR-4, NFR-4.1, NFR-5,
NFR-6, NFR-7, NFR-9, NFR-9.1, NFR-10, NFR-10.1, FR-1, FR-1.1, FR-21.2, FR-23.3, FR-24.2

**Design Reference:** `design.md` §6 (Verification approach, V1–V10 table, ~line 1108), §4
(schemas, for the table-spec transcription, ~line 507), §2.14 (mandatory-site list and allowlist,
~line 386), D-13 (~line 1430), R10 (~line 1355).

**Files:** `spec-memory/checks/table-spec.<ext>`, `spec-memory/checks/v1_structure.py`,
`v2_anchors.py`, `v3_predicates.sh`, `v4_lint.py`, `v5_registers.py`, `v6_refs.py`,
`v7_tables.py`, `v8_facts.py`, `v9_boundary.sh` (all create);
`spec-memory/checks/selfcheck-task-12.md` (create).

**Completion criterion:** All nine check scripts plus the table-spec exist under
`spec-memory/checks/`, each executes and emits a report, and each is provably read-only and
whitelist-restricted. `v4_lint.py` implements rules (a)–(k) with per-rule counts and marks exactly
rule (i) and the numeric-literal heuristic as advisory. `v7_tables.py` carries no hardcoded schema.
`table-spec` covers every named table of `design.md` §4.1–§4.12. No check script is referenced from
any CI or build file. `selfcheck-task-12.md` records every assertion as passing.

---

## Task 13: Run V1–V9, adjudicate the advisory lints, repair to green

- [ ] 13. Run V1–V9, adjudicate the advisory lints, repair to green

**Description:** Execute every scripted class from Task 12 over the assembled artifact set,
adjudicate the four advisory rules, and repair every failure. **A failure is repaired by correcting
the deliverable or by opening an erratum — never by weakening a check and never by deleting a
count.** Depends on Tasks 1–12.

**Sub-tasks:**
- [ ] 13.1. Run V1, V2, V3, V4, V5, V6, V7, V8 (scripted half), and V9 over the full set. Capture
  per-class output, the unresolved-anchor list, and the predicate-mismatch list.
- [ ] 13.2. Repair every V1 failure — orphan artifact or dangling index row — by correcting
  `map-00 §1.1` or the artifact set.
- [ ] 13.3. Repair every unresolved or out-of-range anchor by correcting the anchor against the
  tree, or by opening an `FLA-E-###` where the evidence base was wrong. Never delete a claim to
  silence V2.
- [ ] 13.4. Repair every V3 predicate mismatch by correcting the count **or** by opening an
  `FLA-E-###` — never by deleting the count. Any predicate rejected as non-whitelisted is rewritten
  to a whitelisted equivalent, not removed.
- [ ] 13.5. Repair every non-advisory V4 failure, including every rule (k1) missing-or-malformed
  `[PREDICATE-COMPLETE …]` token and every rule (k2) unqualified completeness word. **Rule (k) is
  not adjudicable**: a missing or malformed token at a mandatory site is a failure, exactly as a
  severity-only findings row fails V7.
- [ ] 13.6. Adjudicate the advisory lints — rule (i) target-scope and the
  numeric-literal-without-`[COUNT …]` heuristic — recording a per-instance verdict with reasoning
  for Task 14's report (R10). None may be left unadjudicated.
- [ ] 13.7. Repair every V5 set-difference failure by adding the missing register row; a source item
  may be split 1:N but never merged N:1 (NFR-6).
- [ ] 13.8. Repair every V6 failure: dangling `map-NN §x.y` reference, unresolvable or duplicated
  `FLA-*`, or a surviving collection token.
- [ ] 13.9. Repair every V7 failure: missing column, blank in a non-blank column, out-of-vocabulary
  value, unsatisfied conditional mandate, or violated uniqueness constraint.
- [ ] 13.10. Repair every V9 failure: an out-of-directory change, a modified read-only input, a
  second network token, a diff hunk or edit instruction outside a fence, a propagation-ban match, or
  a secret-shaped value in a forwarded row. **A propagation-ban match means an *unaccompanied*
  superseded literal exists — the correct repair is to delete or correct that restatement, and
  **never** to alter or de-anchor the errata row that legitimately carries the literal beside its
  correction. Stripping the superseded claim from its erratum would violate NFR-10.1, which requires
  the erratum to name it.
- [ ] 13.11. New findings and errata opened during repair are **appended**, continuing the existing
  sequences with no renumbering. A conflict discovered inside the evidence base becomes an
  `FLA-E-###` (`Kind = wrong` or `internal-conflict`) plus, for `internal-conflict`, a companion
  `FLA-F-###` with `Class = source-conflict`; it is **never** resolved by preferring one report
  (NFR-10).
- [ ] 13.12. Re-run the full scripted set until every non-advisory class is green. Record the final
  per-class results, the advisory adjudications, and every repair made at
  `spec-memory/checks/selfcheck-task-13.md`, so Task 14 can transcribe them into the report.

**Requirements:** FR-1, FR-1.1, FR-1.5, FR-2.3, FR-4, FR-8.2, FR-8.3, FR-11.1, FR-13, FR-13.1,
FR-13.2, FR-14.1, FR-14.2, FR-14.3, FR-15, FR-16, FR-16.1, FR-16.2, FR-17, FR-17.2, FR-18, FR-18.1,
FR-20.1, FR-20.2, FR-21, FR-21.1, FR-21.2, FR-21.3, FR-21.4, FR-22, FR-22.1, FR-22.2, FR-23.1,
FR-23.2, FR-23.3, FR-24.1, FR-24.2, NFR-1, NFR-1.1, NFR-1.2, NFR-1.3, NFR-2, NFR-2.1, NFR-3,
NFR-4, NFR-4.1, NFR-5, NFR-6, NFR-7, NFR-9, NFR-9.1, NFR-10.1

**Design Reference:** `design.md` §6 (V1–V9 mechanisms, ~line 1096), the repair rule (~line 1109),
build order item 12 (~line 1236), R10 (~line 1355).

**Files:** repair edits to any `spec-memory/map-*.md`; append-only edits to
`spec-memory/map-07-findings-register.md` and `map-08-evidence-registers.md`;
`spec-memory/checks/selfcheck-task-13.md` (create); bug-fix edits to `spec-memory/checks/*` only
where a script is genuinely wrong, never to weaken a check.

**Completion criterion:** V1, V2 (resolution half), V3, V5, V6, V7, and V9 report zero failures on
the final run, and V4 reports zero failures on every non-advisory rule including both sub-rules of
(k) — rule (k1) confirming a well-formed token at all 37 mandatory instances across 36 sites. Every advisory
instance has a written verdict. No check script was weakened; every repair is a deliverable
correction or a new erratum, and no `[COUNT …]` token was deleted. Every register append preserved
existing identifiers. `selfcheck-task-13.md` records the final per-class results and every repair.

---

## Task 14: V8 and V10 manual passes, and publish `spec-memory/verification-report.md`

- [ ] 14. V8 and V10 manual passes, and publish `spec-memory/verification-report.md`

**Description:** Perform the two verification classes no script can discharge, then publish the
report. V2 proves a cited line exists, not that it says what is claimed — V10 is the pass that
closes that gap over the deterministic sample, and V8's manual half is the adversarial read that a
requirement-anchored check misses by construction. Depends on Task 13 having the scripted classes
green.

**Sub-tasks:**
- [ ] 14.1. Draw the deterministic V2 sample exactly as `v2_anchors.py` computed it — every *k*-th
  anchored claim in document order, *k* yielding ≥ 10 claims across the set — and record the sample
  list verbatim, with the *k* used, so it is auditable and re-drawable.
- [ ] 14.2. V10: for every sampled claim, read the cited file at the cited line and confirm the
  source says what the claim asserts. Record a per-sample verdict. Repair any mismatch by correcting
  the claim or the anchor, or by opening an erratum.
- [ ] 14.3. V10: on the sample, confirm `[INFERENCE]` + `basis:` is used wherever a claim is not
  directly readable from its anchor (NFR-2), that `map-00 §0`'s bullets each carry an anchor or an
  in-place inference (NFR-2.2), and that target scoping is present and correct (NFR-3).
- [ ] 14.4. V8 manual: one adversarial read pass over the assembled set, hunting the same
  quantitative fact asserted differently in two artifacts and any claim that contradicts another
  artifact. Confirm FR-4's invariance counts in `map-01 §4.1` agree with every other artifact
  asserting the same figure.
- [ ] 14.5. Any conflict **discovered inside the evidence base** during V8 becomes an `FLA-E-###`
  with `Kind = wrong` or `internal-conflict`, and for `internal-conflict` a companion `FLA-F-###`
  with `Class = source-conflict`; it is **never** resolved by preferring one report (NFR-10).
- [ ] 14.6. Publish `spec-memory/verification-report.md`: per-class pass/fail for V1–V10; the
  unresolved-anchor list; the predicate-mismatch list; the advisory-lint adjudications with which
  rules are advisory stated explicitly; V2's stated limitation; the deterministic sample list with
  per-sample verdicts; the V8 manual-pass notes; and a reconciliation of the twelve per-task
  self-check logs against the scripted results (any assertion a task claimed to pass that the
  harness now fails is called out by task number). An empty list is stated as empty, never omitted.
- [ ] 14.7. Re-run the scripted set after any repair made in this task and record the final state in
  the report.
- [ ] 14.8. Boundary check, recorded in the report: V9(a) as defined in `design.md` §6 (delta
  against the recorded baseline, `-uall`) reports no out-of-feature delta, with any operator-caused
  exception recorded and its cause stated; no file under `checks/` is referenced from
  any CI config, `Makefile`, `pyproject.toml`, or repo documentation; zero `[FINDING:` /
  `[UNKNOWN:` tokens anywhere in the set **outside fenced blocks**; exactly 37 site-carried `[PREDICATE-COMPLETE …]` token instances at the
  36 mandatory sites and none at an allowlisted no-claim site; the report itself is a supporting
  artifact under `spec-memory/`, not named `map-*.md`, and therefore outside the deliverable set.

**Requirements:** FR-4, FR-21.3, NFR-1, NFR-2, NFR-2.2, NFR-3, NFR-4, NFR-7, NFR-10, NFR-10.1

**Design Reference:** `design.md` §6 V8 (~line 1105), V10 (~line 1107), report contents (~line 1109),
build order item 12 (~line 1236).

**Files:** `spec-memory/verification-report.md` (create); repair edits to any
`spec-memory/map-*.md`; append-only edits to `map-07` / `map-08`.

**Completion criterion:** `spec-memory/verification-report.md` exists and records a pass/fail line
for each of V1 through V10, the sample list with ≥ 10 claims and per-sample verdicts, the V8 manual
findings and their adjudications, the advisory-lint verdicts, V2's stated limitation, and the
self-check reconciliation. No conflict is recorded as resolved by source preference. Every conflict
found in this task has an `FLA-E-###`, and every `internal-conflict` a companion `FLA-F-###`. The
boundary check passes and no hardware, simulator, in-process run, or network access was used.

---

## Task 15: Requirement-coverage closure

- [ ] 15. Requirement-coverage closure

**Description:** Final audit. Walk `requirements.md` requirement by requirement — FR-1…FR-24.2 and
NFR-1…NFR-10.1 — and confirm each is discharged by the artifact set as built and verified, and that
each requirement's own *Verification* clause was executed by its corresponding check class. The
consistency gate and the whole-feature review check exactly this, so it is made explicit and
auditable rather than inferred. Depends on Tasks 1–14.

**Sub-tasks:**
- [ ] 15.1. Enumerate every requirement identifier in `requirements.md` mechanically
  (`rg -n '^#{3,4} (FR|NFR)-[0-9.]+'`), so the audit population is derived rather than assumed.
- [ ] 15.2. For each identifier, record the artifact and section that discharges it and the check
  class that verified it, cross-checking against the `design.md` Requirement Traceability table
  (~line 888). Any identifier present in one and absent from the other is a finding of this task.
- [ ] 15.3. Confirm the two deliberate placements hold as built (`design.md` ~line 997): FR-12 and
  FR-14.3 share one evidence-kind token pair, and FR-1.2 is satisfied redundantly — in-index
  headline **and** first-in-order artifact.
- [ ] 15.4. Confirm every traceability row whose satisfaction rests on a population-completeness
  claim carries its inline `[PREDICATE-COMPLETE …]` qualifier at the claim itself, and that §2.14's
  site list is exhaustive against the traceability table as built — 37 token instances across 36
  sites, plus the no-claim allowlist accounted for (`design.md` ~line 1003).
- [ ] 15.5. Append the audit to `spec-memory/verification-report.md` as a coverage section, naming
  any requirement whose discharge is partial together with the reason and the evidence. Silence is
  never treated as coverage.
- [ ] 15.6. Confirm the working-tree boundary one final time: changes confined to
  `.specs/features/fluidics-logging-architecture/`; the three root notes,
  `.specs/features/operational-integrity/requirements.md`, and this feature's `requirements.md`,
  `design.md`, and `scope.md` all byte-unchanged, verified against `checks/tree-baseline.md`.
- [ ] 15.7. Re-run V1–V9 one final time and record that the set is green, so the coverage claim is
  made against a verified artifact set rather than a stale one.

**Requirements:** FR-1, FR-1.1, FR-1.5, NFR-4, NFR-7, NFR-9, plus a discharge confirmation for
every requirement in `requirements.md` (FR-1…FR-24.2, NFR-1…NFR-10.1)

**Design Reference:** `design.md` Requirement Traceability (~line 888), the two deliberate
placements (~line 997), the §2.14 qualifier mapping (~line 1003), §6 (~line 1108).

**Files:** `spec-memory/verification-report.md` (modify).

**Completion criterion:** The coverage section exists in `spec-memory/verification-report.md`. The
audit population was derived mechanically and matches the row set of the `design.md` traceability
table with no discrepancy left unrecorded. Every FR-1…FR-24.2 and NFR-1…NFR-10.1 identifier has a
recorded discharging artifact/section **and** a recorded verifying check class. Any partial
discharge is named with its reason. The §2.14 site list is confirmed exhaustive. The final V1–V9 run
is green and recorded, and the boundary check passes.

---

## Requirement Coverage

Check-class citations name the task that **runs** the class (Task 13, or Task 14 for the manual
classes V8-manual and V10). Task 12 authors every one of those checks, so each `(Vn)` citation
implies Task 12 as well; Task 15 re-audits every row against the artifact set as built.

| Requirement | Task(s) |
|-------------|---------|
| FR-1 | Task 1, Task 11, Task 13 (V1), Task 15 |
| FR-1.1 | Task 11, Task 13 (V1), Task 15 |
| FR-1.2 | Task 2 (reading order), Task 11 (§0 abstract), Task 15 |
| FR-1.3 | Task 1 (convention), Tasks 2–10 (applied), Task 13 (V4 rule h) |
| FR-1.4 | Task 1 |
| FR-1.5 | Task 1, Task 9, Task 11, Task 13 (V6), Task 15 |
| FR-1.6 | Task 1 |
| FR-2 | Task 2 |
| FR-2.1 | Task 2 |
| FR-2.2 | Task 2 |
| FR-2.3 | Task 2, Task 7 (`FLA-E-001`), Task 13 (V9e) |
| FR-3 | Task 2 |
| FR-3.1 | Task 2 |
| FR-3.2 | Task 2 |
| FR-3.3 | Task 2 |
| FR-3.4 | Task 2 |
| FR-4 | Task 2, Task 13 (V3), Task 14 (V8 manual) |
| FR-4.1 | Task 2 |
| FR-5 | Task 3 |
| FR-5.1 | Task 3 |
| FR-5.2 | Task 3 |
| FR-6 | Task 3 |
| FR-6.1 | Task 3 |
| FR-6.2 | Task 3 |
| FR-7 | Task 3 |
| FR-7.1 | Task 3 |
| FR-7.2 | Task 3, Task 7 (count adjudication) |
| FR-7.3 | Task 3 |
| FR-8 | Task 3 |
| FR-8.1 | Task 3 |
| FR-8.2 | Task 3, Task 13 (V7) |
| FR-8.3 | Task 3, Task 13 (V7) |
| FR-8.4 | Task 3 |
| FR-9 | Task 4 |
| FR-9.1 | Task 4 |
| FR-9.2 | Task 4 |
| FR-9.3 | Task 4 |
| FR-10 | Task 4 |
| FR-10.1 | Task 4 |
| FR-10.2 | Task 4, Task 9 (cross-link resolution) |
| FR-11 | Task 6 |
| FR-11.1 | Task 6, Task 13 (V3, V4k) |
| FR-11.2 | Task 6 |
| FR-12 | Task 6, Task 15 (shared token pair confirmed) |
| FR-12.1 | Task 6 |
| FR-13 | Task 6, Task 13 (V4k, V5, V7) |
| FR-13.1 | Task 6, Task 13 (V7) |
| FR-13.2 | Task 6, Task 13 (V3) |
| FR-13.3 | Task 6 |
| FR-14 | Task 6, Task 13 (V5 join) |
| FR-14.1 | Task 6, Task 13 (V7) |
| FR-14.2 | Task 6, Task 13 (V3, V4k) |
| FR-14.3 | Task 6, Task 13 (V4j), Task 15 |
| FR-15 | Task 6, Task 13 (V3) |
| FR-15.1 | Task 6 |
| FR-16 | Task 6, Task 13 (V3) |
| FR-16.1 | Task 6, Task 13 (V7) |
| FR-16.2 | Task 6, Task 13 (V7) |
| FR-17 | Task 8, Task 13 (V5, V7) |
| FR-17.1 | Task 8 |
| FR-17.2 | Task 8, Task 13 (V3) |
| FR-18 | Task 8, Task 13 (V5) |
| FR-18.1 | Task 8, Task 13 (V7) |
| FR-18.2 | Task 8 |
| FR-19 | Task 5 |
| FR-19.1 | Task 5 |
| FR-19.2 | Task 5 |
| FR-19.3 | Task 5 |
| FR-20 | Task 5 |
| FR-20.1 | Task 5, Task 13 (V3) |
| FR-20.2 | Task 5, Task 13 (V3) |
| FR-21 | Task 9, Task 13 (V7) |
| FR-21.1 | Task 9, Task 13 (V5) |
| FR-21.2 | Task 9, Task 13 (V4f, V9d) |
| FR-21.3 | Task 9, Task 13 (V9f), Task 14 |
| FR-21.4 | Task 9, Task 13 (V7) |
| FR-22 | Task 7, Task 13 (V5) |
| FR-22.1 | Task 7, Task 13 (V7) |
| FR-22.2 | Task 7, Task 13 (V7) |
| FR-22.3 | Task 7, Task 9 (`new:` rows appended) |
| FR-23 | Task 10 |
| FR-23.1 | Task 10, Task 13 (V7) |
| FR-23.2 | Task 10, Task 13 (V5) |
| FR-23.3 | Task 10, Task 12 (lint b), Task 13 (V4b) |
| FR-24 | Task 10 |
| FR-24.1 | Task 10, Task 13 (V7) |
| FR-24.2 | Task 10, Task 12 (V9 authoring), Task 13 (V5, V9a/b) |
| NFR-1 | Task 1 (convention), Task 13 (V2), Task 14 (V10 sample) |
| NFR-1.1 | Task 1, Task 5 (`widgets.py` anchors), Task 13 (V2, V4) |
| NFR-1.2 | Task 1, Tasks 3, 4, 6, 8 (applied), Task 13 (V3) |
| NFR-1.3 | Task 1, Tasks 2, 3, 6, 7 (applied), Task 13 (V3) |
| NFR-2 | Task 1, Tasks 3, 5, 6 (applied), Task 13 (V4a), Task 14 (V10) |
| NFR-2.1 | Task 1, Task 2 (`git merge-base`, `git ls-remote`), Task 13 (V4) |
| NFR-2.2 | Task 11, Task 14 (V10) |
| NFR-3 | Task 1, Tasks 2–8 (applied), Task 13 (V4i advisory), Task 14 (V10) |
| NFR-3.1 | Task 2, Task 11 |
| NFR-4 | Task 12 (whitelist by construction), Task 13 (V9a), Task 15; all tasks by construction |
| NFR-4.1 | Task 1 (`[EXECUTED …]` disclosure), Task 7 (`blocked:NFR-4.1`), Task 13 (V9c) |
| NFR-5 | Task 1 (fence definition), Task 2 (the one fence), Task 13 (V4c/d/e) |
| NFR-6 | Task 7, Task 13 (V5) |
| NFR-7 | Task 1, Task 12 (D-13 discipline), Task 13 (V1, V9a), Task 14, Task 15 |
| NFR-8 | Task 1, Task 5, Task 8, Task 10 |
| NFR-9 | Task 1, Task 9, Task 10, Task 11, Task 13 (V6), Task 15 |
| NFR-9.1 | Task 1, Task 8, Task 13 (V4g) |
| NFR-10 | Task 2, Task 7, Task 9 (`source-conflict`), Task 14 (V8 manual) |
| NFR-10.1 | Task 7, Task 13 (V5), Task 14 (V8) |

**No requirement is uncovered.** Every FR-1…FR-24 and NFR-1…NFR-10, including all sub-requirements,
appears above with at least one task, and every task cites at least one requirement. Four
requirements are discharged by *convention plus application* rather than by a single section, and so
name Task 1 alongside the tasks that apply them: FR-1.3 (`_Provenance:` lines), NFR-1.2
(`[ABSENT …]` form), NFR-2 (`[INFERENCE]` + `basis:`), and NFR-3 (target scoping). NFR-4 is a
standing constraint on every task and is listed against the tasks that enforce and verify it.
Task 15 re-audits this table against the artifact set as actually built.
