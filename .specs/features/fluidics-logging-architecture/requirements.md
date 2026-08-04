# Requirements: Fluidics & Logging Architecture Map

<!-- This file is owned by the requirements-agent. Do not edit manually during SDD workflow. -->

## Overview

This feature produces an authoritative, evidence-anchored **architecture map** answering two
questions: (a) how fluidics control is implemented and works in the Squid codebase, and (b) how
logging is performed system-wide, including the identity of the main log and which sinks bypass it.

The feature is **knowledge-artifacts-only**. No production code, firmware, or configuration is
modified by any downstream phase (`scope.md` → O1 and cross-cutting rules). Consequently the
requirements below specify **what must be documented and verified**, not what the instrument
software should do. Prescriptive logging requirements are owned by the sibling feature
`operational-integrity` (`OI-LOG-001…004`) and are explicitly out of scope here.

### The system under specification

In EARS terms, "the system" in this document is **the documentation deliverable and its verification
process**. The actors are the map, its evidence, its registers, and its reader. Each requirement is
satisfied or violated by the content of the artifacts, checkable by a reviewer holding this
repository and the three reconnaissance reports.

### Definitions

| Term | Meaning |
|---|---|
| **The deliverable** / **the map** | The set of markdown artifacts produced by this feature under `.specs/features/fluidics-logging-architecture/spec-memory/`. |
| **PINNED** | `software/fluidics_v2` at submodule pin `79c29140` — *"what Squid's integration actually works against today"* (`scope.md` O7). |
| **SF@HEAD** | `fluidics/` at `25ce11b`, i.e. `Cephla-Lab/Squid-Fluidics` — *"what the fluidics system has become"* (`scope.md` O7). |
| **SQUID-SIDE** | Code in `software/` outside the fluidics subtrees — notably `software/control/fluidics.py`, `software/squid/logging.py`, `software/control/widgets.py`, `software/control/core/`. Generation-independent. |
| **The main log** | The single log file identified as canonical by FR-12. |
| **Evidence base** | `spec-memory/recon-logging.md`, `spec-memory/recon-fluidics.md`, `spec-memory/recon-fluidics-v2.md` (2,040 lines, `file:line`-anchored), plus the working tree itself. |
| **Architectural claim** | Any statement in the deliverable asserting a property of code, configuration, firmware, or data flow. |
| **Absence claim** | An architectural claim asserting that something does *not* exist (e.g. "no checksum", "no logger", "no caller"). |
| **Finding** | A defect, gap, dead path, stub, mismatch, or contradiction reported by the deliverable. |
| **Unknown** | An item the evidence base could not verify — `recon-logging.md` §9, `recon-fluidics.md` §4, `recon-fluidics-v2.md` §13. |

---

## Functional Requirements

### FR-1: Deliverable definition, location, and coverage

The deliverable SHALL be published as one or more markdown artifacts under
`.specs/features/fluidics-logging-architecture/spec-memory/`, with exactly one entry-point artifact
that indexes every other artifact in the set.

*Verification:* the entry-point artifact exists at the stated path and every other deliverable
artifact is reachable from its index by relative path.

#### FR-1.1: Reader-question coverage index

The entry-point artifact SHALL contain a coverage index mapping each of the two reader questions —
(a) fluidics control implementation and (b) system-wide logging — to the artifact sections that
answer it.

*Verification:* both questions appear in the index; every referenced section exists.

#### FR-1.2: Headline-first ordering

The deliverable SHALL present the generation-divergence finding (FR-2, FR-3, FR-4) before any
subsystem detail, as a headline section rather than an appendix.

*Verification:* the divergence section precedes the fluidics control-path sections in the
entry-point artifact's reading order.

#### FR-1.3: Provenance to the evidence base

Each map section SHALL cite the recon report section(s) it derives from, by report filename and
section number.

*Verification:* every top-level map section carries at least one `recon-*.md §n` citation.

#### FR-1.4: Target labels defined once

The deliverable SHALL define the labels `PINNED`, `SF@HEAD`, and `SQUID-SIDE` once, in the
entry-point artifact, each bound to a specific commit or path, and SHALL use no undefined synonyms
for them elsewhere.

*Verification:* the three labels are defined with commit/path bindings; a search for the labels finds
no undefined variants.

#### FR-1.5: Stable finding identifiers

Every finding and every unknown SHALL carry an identifier unique within the deliverable, so that
downstream features can cite it without quoting it.

*Verification:* no duplicate identifiers; every register row has one.

#### FR-1.6: Evidence basis recorded

The deliverable SHALL record the exact revisions it was derived from — the parent-repository commit,
the submodule pin commit, and the `fluidics/` tip commit — so that staleness of the map is
detectable.

*Verification:* three commit identifiers are present and match the values recorded in `scope.md`.

---

### FR-2: Two-tree lineage and role framing

The map SHALL document the relationship between the two fluidics trees — their remotes, tips, dates,
ancestry, and file counts — together with the role assigned to each by `scope.md` O7.

*Verification:* both trees are described with remote, tip commit, date, and role sentence; the
ancestry relationship is stated together with the method used to establish it.

#### FR-2.1: Structural asymmetries between generations

The map SHALL document the structural differences that bear on what can be verified from each tree —
in particular the presence or absence of firmware, of an automated test suite, of CI, and of
packaging/dependency metadata — and SHALL state which claims are therefore host-side-only.

*Verification:* each asymmetry is listed with evidence; at least one explicit statement identifies
which protocol claims cannot be verified from PINNED alone.

#### FR-2.2: State change made during scoping

The map SHALL record that initializing the submodule during scoping changed the importability of
`software/control/fluidics.py`, and SHALL identify the configuration gate that kept the build green
beforehand.

*Verification:* the state change and the gate (with `file:line`) both appear.

#### FR-2.3: The lineage correction to the evidence base

The map SHALL state the correction established by `scope.md` O8, covering four points: that the two
fluidics remotes are the **same repository**, verified by remote query rather than inferred from local
ancestry; that the submodule **URL is not stale — only the pin is**; that `recon-fluidics.md` §1.4's
"change the submodule URL and re-pin" framing is therefore **superseded** and SHALL NOT be propagated by
any deliverable artifact; and that the facade rewrite (FR-3.1, FR-3.2) remains necessary and is unchanged
by this correction. Where the map names what re-pinning would involve, it SHALL do so only inside the
non-normative section required by NFR-5.

*Verification:* all four points appear, citing `scope.md` O8; no deliverable artifact asserts that the
submodule URL must change.

---

### FR-3: The facade-incompatibility headline finding

The map SHALL present, as the central finding, that the Squid-side facade is written against PINNED
contracts and is incompatible with SF@HEAD at runtime while remaining compatible at import time.

*Verification:* the finding is stated in the headline section, explicitly distinguishing import-time
from runtime compatibility.

#### FR-3.1: All five incompatibility points enumerated

The map SHALL enumerate each of the five independent incompatibility points (`recon-fluidics.md`
§1.3 a–e) with, for each, the facade-side anchor, the SF@HEAD-side anchor, and the failure mode.

*Verification:* five distinct points, each with two anchors and a named failure mode.

#### FR-3.2: The two non-mechanical points identified as such

The map SHALL identify which of the five points are **not** mechanical fixes and SHALL state, for
each, why no supported path exists at SF@HEAD.

*Verification:* exactly the points established in `recon-fluidics-v2.md` §12b are marked
non-mechanical, each with a stated reason.

#### FR-3.3: The compatibility verification is reported, not assumed

The map SHALL report the four-point verification of the facade's compatibility with PINNED
(`recon-fluidics-v2.md` §12b) as verified evidence, visibly separated from the SF@HEAD-side
incompatibility analysis.

*Verification:* the four verified points are listed with anchors and are distinguishable from
inference.

#### FR-3.4: Consequence stated without prescribing remediation

The map SHALL state the consequence that repointing the submodule is necessary but not sufficient,
and SHALL do so as an observation. Where the map names the work implied, it SHALL do so only inside
the non-normative section required by NFR-5.

*Verification:* no `SHALL`-form remediation statement about the fluidics system appears outside the
non-normative section.

---

### FR-4: Logging-gap invariance across generations

The map SHALL document that the observability gap is invariant across PINNED and SF@HEAD, using the
comparative measures established in `recon-fluidics-v2.md` §12 (print-site counts, logger-creation
counts, telemetry-persistence gating).

*Verification:* a comparison table with both generations' values, and a reproducing search predicate
for each count.

#### FR-4.1: Decoupling stated

The map SHALL state the consequence that the question of advancing the submodule pin and the
question of fluidics observability are independent, and SHALL identify what advancing the pin does
and does not change.

*Verification:* both a "changes" and a "does not change" list are present, each anchored.

---

### FR-5: Fluidics transport and packet format

The map SHALL document the host↔MCU transport for both generations, covering: the framing and
encoding scheme, the link parameters, the interaction model (streaming versus request/response), the
command layout and its length discipline, the status-frame field map field-by-field, and the
integrity properties of each direction.

*Verification:* each of the six listed subjects has at least one anchored statement; the status-frame
fields are enumerated with byte offsets.

#### FR-5.1: Transport robustness properties

The map SHALL document the transport's loss and desynchronisation properties — including any disabled
or commented-out integrity checks, orphaned constants, buffer-draining behaviour, and unbounded or
untimed wait loops — each with its anchor and its observable consequence.

*Verification:* every property carries an anchor and a stated consequence; disabled checks are
distinguished from absent ones.

#### FR-5.2: Divergence and unverifiability declared

Where a transport claim can be made only from the host side, the map SHALL say so and SHALL name the
tree that would be required to verify it.

*Verification:* every PINNED-only transport claim carries such a statement.

---

### FR-6: Valve switching path

The map SHALL document the valve-switching path end to end for both generations: the physical
topology and bus for each valve class, the host command path, the index-space translation between
operator-visible and device-level port numbers, the initialisation sequence, and the on-device
command handling where the evidence permits.

*Verification:* each valve class is covered; the index-translation rule is stated; the command opcode
path is anchored from caller to wire.

#### FR-6.1: Confirmation and error semantics per generation

The map SHALL document, per generation, whether a valve move is confirmed by readback, what happens
on mismatch, whether returned command status is consumed or discarded, and how device-level fault
detail is preserved or collapsed on its way to the host.

*Verification:* a per-generation, anchored statement exists for each of the four subjects.

#### FR-6.2: Valve classes with no production path

The map SHALL identify any valve class that has no host-side wrapper or no production caller, and
SHALL name its only callers.

*Verification:* each such class is named with the anchor or predicate for the absence claim and with
its actual callers.

---

### FR-7: Actuation path — pumps, closed-loop control, temperature

The map SHALL document each actuation subsystem — the syringe pump, the disc pump, the firmware
closed-loop controllers, and the temperature controller — stating for each the device, the link and
its parameters, whether the link passes through the MCU or bypasses it, the control quantity actually
commanded, and the completion-detection mechanism.

*Verification:* all four subsystems covered with the five listed attributes each, anchored.

#### FR-7.1: Command-chaining and unit-system model

The map SHALL document the syringe pump's command-chaining execution model and the coexisting unit
systems in the pump path, including where conversion occurs and where unit mismatches exist between
API, docstring, and UI.

*Verification:* the chaining model is described; each unit system is named with its conversion
anchor.

#### FR-7.2: Reachability of the closed-loop control surface

The map SHALL document which control-loop capabilities exist in firmware or in the host encoder but
have no production caller, and SHALL state the exact set of opcodes exercised by production paths.

*Verification:* the production opcode set is enumerated; each unreachable capability names its only
callers.

#### FR-7.3: Temperature-control divergence

The map SHALL document the temperature-control subsystem per generation, including the readback
mechanism, the stabilization-wait semantics, and any thread that is constructed but never started.

*Verification:* a per-generation, anchored statement for each of the three subjects.

---

### FR-8: Telemetry acquisition and disposition

The map SHALL document every telemetry value the fluidics stack acquires — from the MCU status frame,
from the syringe pump, and from the temperature controller — and SHALL state for each where the value
goes: held in memory, returned and discarded, persisted, or printed.

*Verification:* each telemetry value appears in a disposition table with an anchored destination.

#### FR-8.1: Sampling regime

The map SHALL document the telemetry sampling regime for both generations, including the on-device
tick and transmit intervals where the evidence permits, the host-side call sites that drive sampling,
and whether sampling is scheduled or incidental.

*Verification:* the driving call sites are anchored; the presence or absence of a scheduler is stated
as an anchored claim.

#### FR-8.2: Persistence gating

The map SHALL document every mechanism by which fluidics telemetry can be persisted, stating for each
its default, its production call sites, its path, its flush and rotation behaviour, and its timestamp
resolution.

*Verification:* each mechanism has all six attributes stated; each default is anchored.

#### FR-8.3: Sensor initialisation state

The map SHALL document which sensors are initialised on production paths and which are not, and SHALL
state the consequence for the meaning of the corresponding telemetry fields.

*Verification:* an initialised/not-initialised classification exists per sensor, with the consequence
labelled per NFR-2 where it is inferred.

#### FR-8.4: Hardware/configuration mismatches

The map SHALL report configuration-versus-firmware quantity mismatches affecting telemetry or valve
addressing, with anchors on both sides of each mismatch.

*Verification:* each mismatch cites both the configuration value and the code that consumes it.

---

### FR-9: Sequence and protocol execution layer

The map SHALL document the sequence/protocol execution layer for both generations: how a sequence is
defined (schema and dispatch key), how it is validated, how it is executed (the loop and its
ordering), the callback/progress contract, and the abort mechanism together with where it is polled.

*Verification:* all five subjects covered per generation, with the sequence schema stated
field-by-field for each generation.

#### FR-9.1: Operations primitives

The map SHALL document the fluidic primitives offered by each operations class and SHALL identify
which application mode each class serves.

*Verification:* each primitive is named with its anchor and owning class; the mode mapping is stated.

#### FR-9.2: Error taxonomy and abort/failure conflation

The map SHALL document the error model of the execution layer, including the degree to which distinct
fault causes are flattened, whether user abort is reported through the same channel as failure, and
any downstream string-matching this forces.

*Verification:* the flattening point and the abort channel are anchored; any string-matching consumer
is named.

#### FR-9.3: Schema and format migration between generations

The map SHALL document the configuration and sequence-format migration between PINNED and SF@HEAD as
a field-level mapping, including renamed keys, restructured nesting, changed value vocabularies, and
strictness changes.

*Verification:* a two-column old→new mapping exists; strictness changes are stated with anchors.

---

### FR-10: Configuration surface, gates, entry points, and simulation

The map SHALL document how the fluidics stack is configured and started: the configuration files and
their loaders, the gating flags and where their values are read from, every entry point that can
drive the stack, and the simulation classes available per hardware component.

*Verification:* each gate flag has its declaration and reader anchored; each entry point and
simulation class is named.

#### FR-10.1: Dead and unread configuration keys

The map SHALL identify configuration keys that no code reads, keys read from a location other than
where they are declared, and configuration values silently overridden by hardcoded literals.

*Verification:* each such key names both the declaration site and the overriding or absent reader.

#### FR-10.2: Deployed-configuration availability

The map SHALL state whether the configuration actually deployed on instruments is available for
inspection in this working tree, and SHALL record the consequence for the map's coverage.

*Verification:* an explicit availability statement exists and is cross-linked to the unknowns
register (FR-22).

---

### FR-11: System-wide logging framework and configuration

The map SHALL document the logging framework: the hub module, the root logger name, the format and
date format, every handler class and filter defined, the handler-versus-logger level split, any
import-time side effects, the crash-hook registration, and the sink factory and teardown functions.

*Verification:* each listed subject has at least one anchored statement; the format string is quoted
verbatim with its anchor.

#### FR-11.1: Where configuration is wired

The map SHALL identify every place that configures a log sink at runtime, and SHALL state which entry
points configure no file sink at all.

*Verification:* the set of configuring call sites is enumerated together with the search predicate
that establishes completeness (NFR-1.2).

#### FR-11.2: Logger-naming conventions and their consequences

The map SHALL document the logger-naming conventions in use, their relative prevalence, and the
consequence of each for hierarchy-based filtering and per-subsystem level control.

*Verification:* each convention is named with example anchors and a stated consequence.

---

### FR-12: The main log — identity, lifecycle, and coverage

The map SHALL identify the main log unambiguously, stating its resolved path per platform, the handler
that creates it, its level, its encoding, its rotation policy and retention count, and any
duplicate-attachment guard.

*Verification:* one file is named as the main log; all six attributes are stated and anchored;
per-platform paths are labelled as convention-derived or measured (NFR-2).

#### FR-12.1: What reaches the main log

The map SHALL document the classes of record that reach the main log, and SHALL state whether file
logging is optional or a hard startup requirement.

*Verification:* the startup-requirement claim is anchored, including the behaviour on failure.

---

### FR-13: Complete inventory of log and telemetry sinks

The map SHALL contain a complete inventory of sinks, partitioned into text log sinks, structured
record artifacts, and user-initiated exports. Each row SHALL state the destination, the writer
`file:line`, the format, and whether the sink reaches the main log.

*Verification:* every row has all four fields populated; the main-log column is boolean-valued with
no blanks.

#### FR-13.1: Records distinguished from logs

The map SHALL distinguish structured *records* from *logs*, and SHALL state for each structured
artifact whether it flows through the logging framework.

*Verification:* the distinction is defined; no structured artifact lacks the flows-through
determination.

#### FR-13.2: Absence classes

The map SHALL document the classes of sink that do not exist anywhere in the tree — including but not
limited to packet or serial trace files, crash or core dumps, syslog/journald handlers, remote log
shipping, append-mode writes, and declarative logging configuration — each as an absence claim
satisfying NFR-1.2.

*Verification:* each absence class states the search predicate and the scope used to establish it.

#### FR-13.3: Instrumentation embedded in log text

The map SHALL document metric and timing instrumentation that exists only as free text inside log
lines, naming the producers and the emitted format of each.

*Verification:* each producer is anchored and its format described.

---

### FR-14: Bypass register — sinks that do not reach the main log

The map SHALL contain a register of every path whose output does not reach the main log. Each entry
SHALL state the mechanism of the bypass, its anchor, the affected modules, and where the output ends
up instead (including "nowhere").

*Verification:* every entry has all four fields; every sink marked "No" in FR-13's main-log column has
a corresponding register entry or an explicit exemption reason.

#### FR-14.1: Bypasses ranked by consequence

The register SHALL rank or otherwise mark bypasses by operational consequence, and SHALL identify the
largest bypass by volume.

*Verification:* a consequence ordering or severity marking is present and the largest bypass is
named.

#### FR-14.2: Loggers outside the configured hierarchy

The map SHALL enumerate every module that creates a logger outside the configured hierarchy and SHALL
state where its records terminate.

*Verification:* the module list is complete against the search predicate given, and the termination
behaviour is stated and labelled per NFR-2 where inferred.

#### FR-14.3: Platform-conditional bypasses

The map SHALL document bypasses that exist only on specific platforms or launch mechanisms, stating
the platform, the mechanism, and whether the behaviour is measured or derived from platform
semantics.

*Verification:* each platform-conditional entry names the platform and carries a
measured-or-derived marker.

---

### FR-15: Structured versus unstructured, and log-derived consumers

The map SHALL state whether logging is structured or unstructured, with the evidence for that
determination, and SHALL document every consumer that derives data by parsing log text.

*Verification:* the determination is stated with a supporting search predicate; each log-parsing
consumer is anchored.

#### FR-15.1: Coupling surface of log-derived consumers

For each log-parsing consumer, the map SHALL document the patterns it depends on, the producers of the
matched messages, and the consequence of rewording a producer's message.

*Verification:* each consumer lists its patterns and at least one producing anchor; the consequence is
labelled per NFR-2 where inferred.

---

### FR-16: Logging under concurrency, and the runtime knob surface

The map SHALL document logging behaviour across threads and across processes: which threads log, how
handler-level safety is achieved, whether any queue-based funnel exists, and how subprocesses acquire
their own sinks.

*Verification:* the thread inventory is anchored; the presence or absence of a queue funnel is an
anchored absence claim; the subprocess sink-derivation path is traced end to end.

#### FR-16.1: Concurrency defects in sink resolution

The map SHALL document defects in how sink paths are resolved or shared under concurrency, stating for
each the mechanism, the resulting path or collision, and how the conclusion was established.

*Verification:* each defect states its mechanism and its verification method (static reading, replica
execution, or observation).

#### FR-16.2: Runtime configuration knobs

The map SHALL enumerate every runtime knob that changes logging behaviour — environment variables,
command-line flags, and hardcoded constants — stating for each its default, its reader, and whether it
is reachable from a configuration file.

*Verification:* each knob has all three attributes; each hardcoded-only constant is marked as
not-configurable.

---

### FR-17: Fluidics observability inventory with main-log reachability

The map SHALL contain a fluidics-specific sink inventory covering both generations and the Squid-side
bridge. For each sink it SHALL state the mechanism, the anchor, the trigger condition, its default
state, and whether its output reaches the main log.

*Verification:* every fluidics sink named anywhere in the evidence base appears with all five fields;
the reachability column has no blanks.

#### FR-17.1: The bridge's path into the main log

The map SHALL document the exact mechanism by which any fluidics message reaches the main log,
including the callback seam, its assignment site, the number and identity of the message sites that
use it, and the failure mode when the callback is unassigned.

*Verification:* the callback's default, its call sites, its sole assigning site, and the failure mode
are each anchored.

#### FR-17.2: Stream-destination mismatch

The map SHALL state which output stream the fluidics print-based diagnostics use versus which stream
the console log handler uses, and whether anything in the tree redirects one into the other.

*Verification:* both streams are stated with anchors and the redirection absence claim satisfies
NFR-1.2.

---

### FR-18: Register of lost observability

The map SHALL contain a register of information that is produced or received by the fluidics stack and
then destroyed rather than recorded. Each entry SHALL name the information, the point of loss with an
anchor, and what would be required to observe it.

*Verification:* every loss class identified in `recon-fluidics-v2.md` §9 and `recon-fluidics.md` §2.7
appears as an entry with a point of loss.

#### FR-18.1: Correlation identifiers

The map SHALL state whether any correlation identifier (run, experiment, sequence, or command
identifier) appears on fluidics output, and where such identifiers exist internally without being
emitted.

*Verification:* an explicit presence/absence statement exists, with anchors for the internal
identifiers named.

#### FR-18.2: Run reproducibility from persisted metadata

The map SHALL document precisely what fluidics parameters are persisted into the acquisition record
and which are not, and SHALL state whether a fluidics run is reconstructible from its own metadata.

*Verification:* the persisted field set is anchored; the omitted parameters are enumerated.

---

### FR-19: Squid-side integration surface — facade, lifecycle, acquisition coupling

The map SHALL document the Squid-side integration surface: the facade's public API, where the object is
constructed, where hardware is actually opened, where it is torn down, and what is released on teardown
versus leaked.

*Verification:* every public method is listed with its anchor; the construct/initialise/teardown sites
are each anchored; released and leaked handles are distinguished.

#### FR-19.1: Acquisition-loop coupling

The map SHALL document the acquisition-loop integration, including the ordering of fluidics calls
relative to imaging within a time point, the unit of correspondence between fluidics rounds and
acquisition time points, and how the round list is produced and parsed.

*Verification:* the call ordering is presented as an anchored sequence; the round-to-time-point relation
is stated.

#### FR-19.2: GUI wiring

The map SHALL document the GUI widgets that drive fluidics, the operator actions each exposes, the
signal wiring between them, and any gating inconsistency in their instantiation.

*Verification:* each operator action maps to a facade method with both anchors.

#### FR-19.3: Cross-boundary state defects

The map SHALL document state that persists across acquisitions when it should not, stating for each the
mechanism, the paths that clear it, the paths that do not, and the consequence for a subsequent run.

*Verification:* each defect names both clearing and non-clearing paths with anchors; consequences are
labelled per NFR-2 where inferred.

---

### FR-20: Reach of other modules — schedulers, network servers, out-of-process drivers

The map SHALL document, for each candidate driver of the instrument — the MCP server, the TCP control
server, the workflow runner, and any scheduler component — whether it can reach the fluidics stack,
whether it can disable it, and the evidence establishing the answer.

*Verification:* each module has a reach determination with either an anchor or a search predicate; the
ability-to-disable question is answered separately from ability-to-control.

#### FR-20.1: Existence of scheduler components

The map SHALL state which scheduler-related components referenced by sibling specifications or
root-level notes actually exist as code in this repository and which do not.

*Verification:* an exists/does-not-exist determination per named component, with a search predicate for
each absence.

#### FR-20.2: Concurrent-driver interactions

The map SHALL document whether any cross-check prevents two independent drivers from operating the
fluidics stack simultaneously.

*Verification:* the claim is stated with a search predicate or an anchor.

---

### FR-21: Findings register — defects, dead code, stubs, and unfinished paths

The map SHALL contain a findings register covering the defects, dead code, stubs, and unfinished paths
encountered. Each entry SHALL carry an identifier (FR-1.5), a classification, the affected target label
(NFR-3), an anchor, the observable consequence, and its verification method.

*Verification:* every entry has all six fields; no entry is classified by severity alone without a
stated consequence.

#### FR-21.1: Required classification coverage

The register SHALL include, at minimum, entries in each of these classes: raising stubs; threads
constructed but never started; inverted or unreachable branches; validation implemented only with
`assert` statements and therefore stripped under `python -O`; control capabilities unreachable from
production paths; test or script files that cannot be imported or run; and identifier or key names
referenced but absent from any configuration.

*Verification:* each named class has at least one register entry.

#### FR-21.2: Report, do not fix

The register SHALL record each finding as an observation only. No deliverable artifact SHALL contain a
patch, diff, or edit instruction against production code, firmware, or configuration.

*Verification:* no deliverable artifact contains a diff hunk or an instruction to modify a file outside
`spec-memory/`.

#### FR-21.3: Security observations forwarded, not actioned

Where the evidence base contains a security observation outside this feature's remit, the map SHALL
record it as **forwarded**, naming the observation, its anchor, and the fact that it is not actioned
here. Secret *values* SHALL NOT appear; only type and `path:line`.

*Verification:* each forwarded observation is marked as forwarded and contains no secret value.

#### FR-21.4: Defect persistence across generations

For each finding, the register SHALL state whether it is present in PINNED only, SF@HEAD only, both, or
SQUID-SIDE.

*Verification:* the target column is populated for every entry with one of the four values.

---

### FR-22: Unknowns register

The map SHALL contain an unknowns register that carries forward every item from the evidence base's
"uncertainties / not verified" sections — `recon-logging.md` §9, `recon-fluidics.md` §4, and
`recon-fluidics-v2.md` §13 — each with an identifier, the source report and item number, and a statement
of what would be required to resolve it.

*Verification:* the register's item count is greater than or equal to the sum of items in the three
source sections, and every source item is traceable to a register row.

#### FR-22.1: Disposition per unknown

Each register entry SHALL carry exactly one disposition: `carried-forward`, `resolved`, or `superseded`.

*Verification:* every entry has exactly one of the three dispositions.

#### FR-22.2: Resolution requires new evidence

If an unknown is marked `resolved`, the entry SHALL cite the new `file:line` evidence or describe the
executed check that resolved it.

*Verification:* no `resolved` entry lacks a new anchor or a described check.

#### FR-22.3: New unknowns admitted

Where authoring the map raises a question the evidence base did not consider, the register SHALL admit
it as a new unknown rather than answering it by inference.

*Verification:* new entries are distinguishable from carried-forward ones by their source field.

---

### FR-23: Reconciliation against the `operational-integrity` requirements

The map SHALL contain a reconciliation section addressing
`.specs/features/operational-integrity/requirements.md:139-191` — `OI-LOG-001` … `OI-LOG-004` and their
gap-table rows — referencing each by identifier and line only.

*Verification:* all four identifiers appear; each is referenced by ID and line rather than restated in
full.

#### FR-23.1: Per-annotation determination

For each `OI-LOG-*` gap annotation, the map SHALL state whether this map's evidence **confirms**,
**refines**, or **contradicts** it, with the anchor supporting the determination.

*Verification:* four determinations, each one of the three values, each anchored.

#### FR-23.2: Contradiction is a finding

If this map's evidence contradicts an `OI-LOG-*` annotation, the contradiction SHALL be recorded in the
findings register (FR-21) as a finding in its own right, noting that the annotation predates this map's
evidence.

*Verification:* every `contradicts` determination has a corresponding findings-register entry.

#### FR-23.3: No duplication and no prescription

The deliverable SHALL NOT restate any `OI-LOG-*` requirement as a requirement, target, or recommendation
of this feature.

*Verification:* no deliverable artifact contains a prescriptive `SHALL` statement about desired system
logging behaviour attributed to this feature.

---

### FR-24: Reconciliation against the existing top-level notes

The map SHALL contain a reconciliation section against the pre-existing root-level notes that cover
overlapping ground — `Data Flow.md`, `Error Recovery.md`, and `Full Scheduling Stack.md` — rather than
silently re-deriving their content.

*Verification:* all three notes are addressed by filename.

#### FR-24.1: Per-note determination

For each overlapping claim identified in those notes, the map SHALL state whether this map **agrees**,
**extends**, or **contradicts** it, with the anchor supporting the determination.

*Verification:* each identified overlap carries one of the three values and an anchor.

#### FR-24.2: Contradictions reported, notes not edited

Contradictions with the top-level notes SHALL be reported as findings (FR-21). No deliverable artifact
and no downstream task SHALL modify those notes.

*Verification:* the notes' contents are unchanged; each contradiction has a findings-register entry.

---

## Non-Functional Requirements

### NFR-1: Evidence anchoring

Every architectural claim in the deliverable SHALL carry a concrete `file:line` anchor, using paths
relative to the repository root or to a stated tree root.

*Verification:* sampling any ten architectural claims yields ten anchors; anchors resolve to existing
files at existing line numbers.

#### NFR-1.1: Anchor form

An anchor SHALL identify a file and at least one line or line range. A bare filename SHALL NOT be
accepted as an anchor for a claim about behaviour.

*Verification:* no behavioural claim cites a file without a line reference.

#### NFR-1.2: Absence claims carry a search predicate

Where the deliverable asserts that something does not exist, it SHALL state the search predicate
(pattern or tool invocation) and the scope over which the search was performed, in place of a
`file:line` anchor.

*Verification:* every absence claim states both a predicate and a scope.

#### NFR-1.3: Counts are reproducible

Every numeric count in the deliverable SHALL be accompanied by the predicate and scope that reproduce
it.

*Verification:* no count appears without a reproducing predicate.

---

### NFR-2: Inference is labelled, never asserted

Any statement not read directly from code, configuration, or firmware SHALL be prefixed `[INFERENCE]`
and SHALL state the basis it is derived from.

*Verification:* every unlabelled statement has a supporting anchor; every `[INFERENCE]` statement names
its basis.

#### NFR-2.1: Verification method recorded for executed checks

Where a claim was established by executing something — a replica, a git query, a language-semantics
check — rather than by reading, the deliverable SHALL say so and describe what was executed.

*Verification:* each such claim names the executed check.

#### NFR-2.2: Headline conclusions rest on verified evidence

Any conclusion presented in a headline or summary section SHALL either rest on anchored evidence or be
labelled `[INFERENCE]` at the point of presentation, not only in the detail section.

*Verification:* every headline bullet is either anchored or labelled in place.

---

### NFR-3: Dual-target attribution

Every claim about fluidics behaviour SHALL state which target it describes — `PINNED`, `SF@HEAD`,
`BOTH`, or `SQUID-SIDE` — at the point of the claim or under an unambiguous section-level scope
declaration.

*Verification:* no fluidics claim is ambiguous as to target; every section either declares a target
scope or labels claims individually.

#### NFR-3.1: Divergence is not an appendix

The generation divergence SHALL be treated as a first-class structural axis of the map, not a trailing
comparison section, consistent with FR-1.2.

*Verification:* divergence content appears in the headline section and per-subsystem sections label
targets consistently.

---

### NFR-4: Read-only boundary and no live run

The feature SHALL modify no application code, firmware, or configuration. The map SHALL be derived from
static reading of the codebase; no hardware run, simulated run, or live instrument observation is
required or permitted as an evidence source.

*Verification:* the working-tree diff for this feature touches only
`.specs/features/fluidics-logging-architecture/`; no deliverable claim cites runtime observation of the
instrument.

#### NFR-4.1: No network dependency beyond one closed, authorised query

The deliverable SHALL be producible without network access, with exactly one closed exception: a single
read-only `git ls-remote` against both fluidics remotes, user-authorised and already executed, whose
result is recorded as `scope.md` O8. The deliverable SHALL disclose that query as an evidence source,
citing `scope.md` O8 and describing it as an executed check per NFR-2.1, and SHALL make no further
network query. Any other remote-state question SHALL be recorded as an unknown (FR-22) rather than
asserted or confirmed remotely.

*Verification:* the deliverable's evidence-source list names the one authorised `git ls-remote` and no
other remote fetch; every remaining remote-state question appears in the unknowns register.

---

### NFR-5: Descriptive, not prescriptive

The deliverable SHALL describe what exists. Remediation, design proposals, and desired end states SHALL
appear only inside an explicitly delimited, non-normative section that names the owning feature
(`operational-integrity` for logging remediation; a future feature for fluidics remediation).

*Verification:* every remediation statement sits inside a section marked non-normative and naming an
owning feature; no such statement uses requirement-style `SHALL` attributed to this feature.

---

### NFR-6: Unknowns are preserved, not silently resolved

No item from the evidence base's uncertainty sections SHALL be dropped, merged away, or answered by
inference without an explicit disposition per FR-22.1.

*Verification:* each source uncertainty item maps to exactly one register row; a silently omitted item
is a defect.

---

### NFR-7: Artifact location

All deliverable artifacts SHALL be written under
`.specs/features/fluidics-logging-architecture/spec-memory/`. No artifact SHALL be written to the
repository root, to committed repository documentation, or to any other feature's directory
(`scope.md` O3 and cross-cutting rules).

*Verification:* no new or modified file exists outside that directory and this feature's own spec
documents.

---

### NFR-8: No duplication of sibling specifications

The deliverable SHALL reference sibling-feature requirements by identifier and line, and SHALL NOT copy
their requirement text or restate their prescriptions as its own.

*Verification:* references to sibling requirement identifiers appear as citations, not as inlined
requirement bodies.

---

### NFR-9: Navigability and citability

The deliverable SHALL be navigable: every internal cross-reference SHALL resolve to an existing section
or identifier, and every finding and unknown SHALL be citable by the stable identifier from FR-1.5.

*Verification:* every internal reference resolves; every register row has a unique identifier.

#### NFR-9.1: Self-contained claims

Each claim in the deliverable SHALL be stated in the deliverable itself; the recon reports SHALL be
cited for provenance, not substituted for content.

*Verification:* no map section defers a required subject to a recon report without stating the claim
itself.

---

### NFR-10: Internal consistency

The deliverable SHALL be internally consistent: no two statements in it SHALL contradict each other.
Where two evidence sources conflict, both SHALL be stated and the conflict SHALL be flagged as a
finding rather than resolved by preference.

*Verification:* no contradictory pair of statements exists; each source conflict has a
findings-register entry.

#### NFR-10.1: Errata against the evidence base

Where the deliverable establishes that a claim in its own evidence base (`recon-logging.md`,
`recon-fluidics.md`, `recon-fluidics-v2.md`) is **wrong or superseded**, it SHALL record that as an
explicit erratum — naming the report, the section, the superseded claim, and the correcting evidence —
rather than propagating the claim silently or dropping it silently. The `scope.md` O8 correction required
by FR-2.3 is the first entry of this class.

*Verification:* each erratum names report, section, superseded claim, and correcting evidence; no recon
claim contradicted by the map is left unrecorded.

---

## Coverage index — reader question to requirement

| Reader question | Requirements |
|---|---|
| (a) How fluidics control is implemented and works | FR-5 (transport & packet format), FR-6 (valves), FR-7 (pumping, closed loop, temperature), FR-8 (telemetry), FR-9 (sequence/protocol layer), FR-10 (configuration & entry points), FR-19 (Squid integration), FR-20 (other modules) |
| (b) How logging is performed system-wide | FR-11 (framework & configuration), FR-12 (the main log), FR-13 (sink inventory), FR-14 (bypass register), FR-15 (structured vs unstructured), FR-16 (concurrency & knobs), FR-17 (fluidics observability inventory), FR-18 (lost observability) |
| Headline finding — generation divergence | FR-2, FR-3, FR-4, NFR-3 |
| Findings, unknowns, and reconciliation | FR-21, FR-22, FR-23, FR-24 |
| Deliverable discipline | FR-1, NFR-1 … NFR-10 |

---

## Out of Scope

- Any modification to application code, firmware, or configuration — including repointing the
  submodule, rewriting the facade, or unifying fluidics logging into the main log.
- Design of remediation for any finding. Logging remediation belongs to `operational-integrity`;
  fluidics correctness remediation belongs to a future feature.
- Prescriptive logging requirements. `OI-LOG-001…004` are referenced, never restated or superseded.
- Live-instrument, hardware, or simulated-run verification of any claim (NFR-4).
- Network queries to confirm remote repository state — for example whether either fluidics remote has
  since diverged — beyond the single authorised query recorded in `scope.md` O8. Any further such
  question is recorded as an unknown instead (NFR-4.1).
- Fixing or triaging the forwarded security observations (FR-21.3).
- Editing the root-level notes `Data Flow.md`, `Error Recovery.md`, `Full Scheduling Stack.md`, or any
  sibling feature's `requirements.md`.
- Publishing any part of the map as committed repository documentation (`scope.md` O3).
- Exhaustive audit of material the evidence base explicitly did not cover — for example the remainder
  of SF@HEAD's `sequences.py` registries, the full `server.py` body, and the SF@HEAD test suite in
  detail (`recon-fluidics-v2.md` §13 item 10). These remain unknowns unless resolved with new anchors
  under FR-22.2.

## Open Questions

All five questions raised in the first draft are now **resolved**. They are retained with their original
identifiers and their dispositions recorded, so that downstream phases do not re-open them.

- **OQ-1 — RESOLVED (deferred).** Contradictions found against the `OI-LOG-*` gap annotations are
  recorded as findings inside this feature's registers; FR-23.2 already covers this. **No change request
  is opened against `.specs/features/operational-integrity/requirements.md`** — whether to amend that
  file is a separate, later decision outside this feature.
- **OQ-2 — RESOLVED (deferred).** The `server.py` `X-API-Key` observation stays a **forwarded security
  note** in this feature's findings register (FR-21.3), attributed to no owning feature yet. It has
  already been surfaced to the user directly; no sibling feature is named as owner here.
- **OQ-3 — RESOLVED (confirmed out of scope).** Asking the operator which fluidics configuration is
  deployed, or whether `RUN_FLUIDICS` is enabled on any instrument, is **not** a step this feature takes.
  Those items stay carried-forward unknowns per FR-22/NFR-6; `scope.md`'s Deferred list states this
  explicitly.
- **OQ-4 — RESOLVED (answered and executed).** A single read-only remote query was authorised and
  performed; its result is `scope.md` O8. See NFR-4.1 (the one-off exception, closed) and FR-2.3 (the
  lineage correction the map must state). The successor-rename conclusion is now **verified, not
  inferred**.
- **OQ-5 — RESOLVED (answered).** The deliverable is a **set of artifacts** — one per subject area
  (fluidics control path, system-wide logging, the fluidics-observability intersection, the registers) —
  plus the entry-point index FR-1 already mandates. The exact partitioning is owned by the design phase;
  FR-1 is unchanged because it already requires only an entry-point index over the set.

**Also recorded, so it is not re-proposed:** the user was offered a relaxation of NFR-4 permitting
**in-process simulation** in order to close several `recon-fluidics-v2.md` §13 unknowns, and
**declined**. NFR-4 stands unchanged; those unknowns remain carried-forward in the register per NFR-6.
