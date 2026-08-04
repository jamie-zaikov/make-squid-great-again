# Requirements: run-logs-capture

<!-- This file is owned by the requirements-agent. Do not edit manually during SDD workflow. -->

## Overview

Create a `run_logs/` directory inside each acquisition folder and capture, as close to as-is as safety
allows, what the instrument actually did during that run — so a failed unattended run can be
reconstructed after the fact, before anyone knows which specific signal they will need. Phase 1 builds
the sink and its plumbing (non-blocking writer, gap markers, secret redaction, correlation identifiers,
declarative configuration) and wires the highest-value sources: fluidics, the nine unconfigured-root-logger
modules, and the acquisition engine (scope: O1). It observes only: no instrument behaviour changes, and
logging must never stall or abort a run.

**Evidence base.** All `recon:` traces below refer to the completed audit at parent `e34dec3d` in
`.specs/features/fluidics-logging-architecture/recon/` (`summary.md`, `map-05-system-logging.md`,
`map-06-fluidics-observability.md`). Anchors are cited, not restated.

### Corrections applied against the inputs

Where the evidence base corrects a figure carried in `scope.md`, the correction is used and named here:

- **C-1.** `scope.md` D3 says the analyser uses "~15 regexes". The anchored count is **14** regular-expression
  applications, all in one function (recon: map-05 §5.2, `[COUNT n=14 … software/tools/analyze_acquisition_logs.py]`).
  FR-12 is written against 14.
- **C-2.** `scope.md` says there are "**zero** log-related keys" in the `.ini` files and `machine_configs/`.
  The anchored position is one exception: `[GENERAL] enable_memory_profiling` is read at
  `control/_def.py:1479-1485` and gates every `[MEM]` line, so exactly one existing configuration key
  changes what the log contains (recon: map-05 §6.4, erratum `FLA-E-009`). FR-13 treats it as the single
  existing precedent rather than a greenfield.
- **C-3.** `recon/note-to-spec-owners-count-slips.md` records two slips (S-1 branch count, S-2 opcode-claim
  attribution). **Neither touches any figure this document relies on**; no further correction follows from it.

---

## Functional Requirements

### FR-1: The `run_logs/` sink and its lifecycle

#### FR-1.1: Creation
When an acquisition starts, the system shall create a directory `run_logs/` at
`{base_path}/{experiment_ID}/run_logs/`, alongside the existing `acquisition.log`, `coordinates.csv`,
`acquisition.yaml` and `frames.csv`, at the point the acquisition directory is built
(**A1**, O5; recon: map-05 §3.1, `control/core/multi_point_controller.py:344`, `:701`).

#### FR-1.2: Clean close on normal completion
When an acquisition completes normally, the system shall flush all buffered records, close the sink, and
write a terminal record naming the outcome as normal completion
(scope: in-v1; recon: map-05 §3.1 stop sites `control/core/multi_point_controller.py:860`, `:965`).

#### FR-1.3: Clean close on abort
When an acquisition is aborted, the system shall flush and close the sink and write a terminal record
naming the outcome as abort (scope: in-v1).

#### FR-1.4: Close on the `os._exit()` shutdown path
When the process terminates through the `os._exit()` path `main_hcs.py` uses to dodge the Qt/GC shutdown
segfault, the system shall drain and close the `run_logs/` sink before the process image is discarded —
i.e. on the same path as the existing `logging.shutdown()` call that immediately precedes it
(scope: in-v1; recon: map-05 §2.2, `main_hcs.py:456-457`).

#### FR-1.5: Bounded drain
While draining on any close path (FR-1.2, FR-1.3, FR-1.4, FR-1.6), the system shall wait no longer than
the configured drain timeout (default 5 s, **A4**) for the writer to empty its queue; if the timeout
expires, the system shall abandon the remaining records and write a gap marker per FR-5
(O4; scope: cross-cutting "logging never breaks an acquisition").

#### FR-1.6: Close on crash
When an uncaught exception reaches the registered crash hooks, the system shall write a terminal record
carrying the exception type and traceback into `run_logs/` and then close the sink
(scope: in-v1; recon: map-05 §1.1, `squid/logging.py:102-156`, `:159-168`).

#### FR-1.7: Sink failure is not a startup failure
If the `run_logs/` directory or any of its files cannot be created or opened, the system shall log the
failure through `squid.logging`, continue the acquisition without the sink, and shall **not** call
`sys.exit()` or raise into the acquisition path. This is deliberately the opposite of the main log's
hard-startup dependency (O4, product principle 7; recon: map-05 §2.2, `main_hcs.py:95-97`).

#### FR-1.8: Truncation tolerance
If the process dies without draining, the records already written shall remain parseable, and at most the
single trailing record may be incomplete (scope: in-v1 "closed cleanly … including on abort, crash").

---

### FR-2: Record format — structured envelope, verbatim payload

#### FR-2.1: One record per line
The system shall write records to `run_logs/` in a line-delimited, machine-readable format, one complete
record per line (D1; recon: map-05 §5.1 — today logging is 100% unstructured free text and no
JSON-lines log exists, `[ABSENT: jsonlogger|JsonFormatter|json_log]`).

#### FR-2.2: Payload recorded verbatim
The system shall record each source's payload verbatim after redaction (FR-6), without reformatting,
truncating, or re-levelling it (D1; scope: "as close to as-is as safety allows").

#### FR-2.3: Envelope fields
Every record shall carry, in its envelope: a timestamp with at least millisecond resolution, the source
identity (logger name or equivalent source key), the level, the native thread id, and the correlation
identifiers of FR-3 (D1; recon: map-05 §1.1 — the existing format supplies ms timestamps and
`thread_id` at `squid/logging.py:12-14`, `:49-52`, and **no** other context field).

Where the record is a fluidics MCU telemetry record (FR-9.1, FR-9.2), its envelope shall additionally
carry the MCU elapsed-time field `mcu_elapsed_s` — derived from byte 27 of the status frame, read as
`MCU_CMD_time_elapsed` at `fv2/software/fluidics/control/controller.py:272`, and holding seconds since
the start of the last internal program — as a mandatory field of that envelope and never as payload
(Q-1). It is mandatory on telemetry records only; on any record that carries no MCU status frame it
shall be emitted with an explicit null. The system shall record it as read,
without normalising, accumulating, or monotonising it, so that its **reset to zero stays visible as a
program-boundary marker** (Q-1); it is not a monotonic clock, and how often it is sampled is bounded by
L-4. This amends `scope.md` O2, which classified frame fields as continuous or discrete only, with a
third category — envelope.

#### FR-2.4: Serialisation failure is contained
If a payload cannot be serialised, the system shall write a well-formed record in its place naming the
source and the failure, and shall not raise into the emitting thread (O4).

---

### FR-3: Correlation identifiers

#### FR-3.1: Experiment ID on every record
The system shall attach `experiment_ID` to every record written to `run_logs/`
(scope: in-v1 — "the single largest gap and what blocks reconstruction"; recon: summary Part 2 §5,
map-06 §2.2, source `control/core/multi_point_controller.py:454`).

#### FR-3.2: Run ID where one exists
Where the watchdog run record has been started, the system shall additionally attach its `run_id`
(recon: map-06 §2.2, `squid/acquisition_state.py:90`).

#### FR-3.3: Fluidics command identifiers
The system shall attach `cmd_uid` — the host's per-command counter that already exists on the wire — and
the MCU's echoed command UID to every fluidics command and telemetry record
(scope: in-v1; recon: map-06 §2.2 rows `cmd_uid`, `MCU_received_command_UID`; today they are formatted
for exactly one artifact, the default-off CSV).

#### FR-3.4: Round and port identifiers
The system shall attach the round index (`time_point`) and the selected reagent port to every fluidics
record produced during a fluidics round (recon: map-06 §2.2 rows `time_point`, `fluidic_port`; the round
message today interpolates the port name and drops the index that selected it, `control/fluidics.py:305`).

#### FR-3.5: Absent identifiers are explicit
If a correlation identifier is unavailable for a record, the system shall emit the field with an explicit
null value rather than omitting the field, so a consumer can distinguish "not applicable" from
"schema drift" (D1).

---

### FR-4: Non-blocking write path

#### FR-4.1: Emission never performs file I/O on the calling thread
When any source emits a record, the system shall hand the record to a bounded in-memory queue and return;
the calling thread shall perform no file I/O and no blocking wait (O4; scope: in-v1 "a dedicated writer
that cannot stall the acquisition loop"; recon: map-05 §1.1 — `BufferingHandler` at `squid/logging.py:288-366`
already provides the bounded-queue, non-blocking-put, drop-counting pattern to build on).

#### FR-4.2: Bounded queue with non-blocking put
The queue shall have a configured maximum depth, and enqueue shall be non-blocking: when the queue is
full the record is dropped and counted (O4; recon: map-05 §1.1, `squid/logging.py:331`, `:348-350`).

#### FR-4.3: Dedicated writer
A dedicated writer (thread or process) shall own all `run_logs/` file I/O; no producer thread shall write
to those files (scope: in-v1).

#### FR-4.4: Writer failure isolation
If the writer raises for any reason, the exception shall not propagate to any producer thread, and the
acquisition shall continue (O4).

#### FR-4.5: Writer death is recorded
If the writer stops for any reason before the sink is closed, the system shall record that fact through
`squid.logging` and stop enqueueing, rather than accumulating records in memory without bound
(O4; scope: cross-cutting "volume is accepted, unbounded growth is not").

---

### FR-5: Gap markers — loss is visible, never silent

#### FR-5.1: Gap marker on drop
When one or more records are dropped, the system shall write an explicit gap marker to `run_logs/`
recording the number of records dropped and the duration of the gap (timestamp of the first and last
dropped record) (O4).

#### FR-5.2: Disk-full handling
If a write fails with `ENOSPC` (or any other write error), the system shall stop writing, drop subsequent
records, write a gap marker when writing becomes possible again, and shall not stall or abort the
acquisition (O4).

#### FR-5.3: Terminal loss summary
When the sink is closed, the system shall write a final summary record giving the total number of records
accepted, written, and dropped for the run (O4; NFR-2 makes this an accounting identity).

#### FR-5.4: Markers are records
Gap markers shall use the same envelope as any other record (FR-2.3) so that a consumer parsing the file
sees them without a second parser (D1).

---

### FR-6: Secret redaction on write

#### FR-6.1: Redaction is applied on the write path
Before a record is written to `run_logs/`, the system shall apply the 13 secret pattern families vendored
in `.github/scripts/sdd-secret-scan.py` to both the payload and the envelope (O3).

#### FR-6.2: Structure-preserving replacement
When a pattern matches, the system shall replace the matched value with a fixed redaction token that names
the matched family and never contains any portion of the matched value (O3).

#### FR-6.3: Redaction is not configurable off
The system shall not provide any configuration key, environment variable, or CLI flag that disables
redaction (O3 — `run_logs/` must stay safe to share with the data it sits beside).

#### FR-6.4: Fail closed
If redaction raises for a record, the system shall write a placeholder record naming the source and the
redaction failure, and shall not write the unredacted record (O3).

---

### FR-7: Capture coverage for phase 1

#### FR-7.1: All `squid.*` records for the run's duration
While an acquisition is in progress, the system shall capture into `run_logs/` every record emitted
through the `squid` logger hierarchy, at `DEBUG` and above by default — the same breadth the existing
per-acquisition handler already achieves by attaching to the `squid` root
(O1; recon: map-05 §3.1 per-acquisition-log row, `control/core/multi_point_controller.py:344`).

#### FR-7.2: Acquisition engine
The acquisition engine's records shall reach `run_logs/` under FR-7.1, including the timing-manager
report block and the `[MEM]` instrumentation stream where enabled
(O1; recon: map-05 §3.5, `control/utils.py:594`, `control/core/multi_point_worker.py:561`,
`control/core/memory_profiler.py:346`).

#### FR-7.3: Console verbosity does not reduce capture
While the console log level is changed by `--verbose` or `set_stdout_log_level`, the `run_logs/` sink
shall retain its own level, unchanged — matching the existing guarantee for file handlers
(recon: map-05 §1.1, `squid/logging.py:84-99`, skip logic `:97-98`).

---

### FR-8: Fluidics wired to a real logger

#### FR-8.1: The bridge gets a `squid.logging` child logger
`control/fluidics.py` shall obtain a logger via `squid.logging.get_logger(__name__)` and emit its
diagnostics through it (D4; recon: map-06 §1.1 — the bridge creates no logger,
`[ABSENT: import logging|logger|getLogger software/control/fluidics.py]`; 5 `print()` sites, of which
`control/fluidics.py:58-61` and `:88` are named).

#### FR-8.2: The default worker callbacks log rather than print
The four default `worker_callbacks` at `control/fluidics.py:58-61` shall emit through the logger of
FR-8.1 (D4; recon: map-06 §1.1 row "Bridge worker-callback output").

#### FR-8.3: `log_callback` stops being the transport
The `log_callback` seam shall remain available for GUI display, but shall no longer be the route by which
fluidics diagnostics reach a log file (D4; recon: map-06 §1.2 — three messages per round at
`control/fluidics.py:264`, `:271`, `:305`, mirrored only via `control/widgets.py:10276`).

#### FR-8.4: An unassigned callback must not raise
If `log_callback` is `None`, the system shall not raise; the diagnostic shall still be logged
(D4, product principle 4; recon: map-06 §1.2(d) — today the unguarded call raises
`TypeError: 'NoneType' object is not callable` at `control/fluidics.py:264`, `FLA-F-096`).

#### FR-8.5: Fluidics run parameters are recorded
When a fluidics-enabled acquisition starts, the system shall record into `run_logs/` the round list, the
port-to-reagent name mapping, the sequence-file path and a digest of its contents, the
before-versus-after-imaging partition, and the fluidics configuration path — none of which any artifact
carries today (recon: map-06 §2.3 items 1-5; `acquisition.yaml` carries only `fluidics.enabled`,
`control/core/multi_point_controller.py:150-151`, `FLA-F-106`). This writes to `run_logs/`, not to
`acquisition.yaml`, so NFR-8 is not engaged.

#### FR-8.6: Vendored-tree diagnostics are captured, not rewritten
Where a fluidics diagnostic originates inside the vendored `fluidics_v2` tree, the system shall capture it
into `run_logs/` without modifying any file under `software/fluidics_v2/` (**A3**; D5 — this feature is
independent of `fluidics-vendor-stabilize` and must not be sequenced behind it; recon: map-06 §1.3 —
those diagnostics target `sys.stdout`, which carries no handler, and nothing redirects it).

---

### FR-9: Fluidics MCU telemetry capture

#### FR-9.1: Continuous fields at every frame the host observes
**AMENDED 2026-08-04.** The original wording required recording the continuous fields "at the full frame
rate of one 30-byte frame per 60 ms (~16.7 Hz)". **That is unachievable without violating FR-9.4**, which
forbids added device interaction. It is amended to state what is actually attainable; the two resulting
coverage gaps are recorded in **L-4**.

Whenever the host reads an MCU status frame, the system shall record the continuous fields carried by that
frame — the four pressures, the two flow rates, the integrated volume, and pump power (Q-1) — bounded above
by the MCU's emission rate of one 30-byte frame per 60 ms (~16.7 Hz), for the duration of each fluidics
command. The system shall introduce **no** poller, thread, or timer of its own in order to raise that rate
(FR-9.4).

(O2 as amended; recon: map-06 §2.1 key `mcu-status-frame-overwritten`, the dict rebuilt wholesale per call
at `fv2/…/controller.py:326-339`, `FLA-F-021`.)

#### FR-9.2: Discrete fields on transition only
The system shall record the discrete fields — the five valve positions, the bubble sensors, and the
solenoid word — only when their value differs from the previously recorded value, plus one baseline record
of all discrete fields at capture start (O2 — accepted as derived rather than strictly as-is, because
transitions are what reconstruction needs).

#### FR-9.3: Telemetry records carry correlation identifiers
Every telemetry record shall carry the identifiers of FR-3, including `cmd_uid` and the MCU echo
(O2; FR-3.3).

#### FR-9.4: Capture does not change device interaction
Telemetry capture shall not change the status-poll rate, the command sequence, or any value written to
the MCU (scope: cross-cutting "no behaviour change to the instrument"; NFR-7).

#### FR-9.5: Command execution status is recorded
The system shall record the per-command execution status that is currently returned and discarded by every
caller (recon: map-06 §2.1 key `command-execution-status-discarded`, returned at
`fv2/…/controller.py:198`, `:341`, dropped at `selector_valve.py:54`, `:58`, `:64`, `disc_pump.py:14`,
`:18`, `:22`, `FLA-F-098`).

#### FR-9.6: Telemetry capture is configurable
Telemetry capture shall be enabled and disabled declaratively per FR-13, and the effective setting shall
appear in the run's configuration snapshot (FR-13.5). Note that the whole fluidics stack sits behind
`RUN_FLUIDICS = False` (`control/_def.py:1262`), so on a stock configuration no telemetry is produced at
all (recon: map-06 §1.1).

---

### FR-10: The nine unconfigured-root-logger modules

#### FR-10.1: Repoint to `squid.logging`
Each of the nine modules that call `logging.getLogger(__name__)` under `software/control/` shall instead
obtain its logger via `squid.logging.get_logger(__name__)` (scope: in-v1; recon: map-05 §4.2, bypass key
`unconfigured-root-logger`, `FLA-F-069`):
`control/widgets.py:13`, `control/modbus_rtu.py:11`, `control/default_config_generator.py:33`,
`control/models/acquisition_config.py:32`, `control/models/confocal_config.py:16`,
`control/models/filter_wheel_config.py:14`, `control/models/illumination_config.py:17`,
`control/models/hardware_bindings.py:17`, `control/models/camera_registry.py:14`.
Six of the nine are the whole `control/models/` configuration-validation layer, which is invisible in
every log file today.

#### FR-10.2: Message text unchanged
The change shall alter the logger only; no message string, level, or call-site argument shall change
(NFR-7).

#### FR-10.3: Regression gate
A test shall fail if any `logging.getLogger(__name__)` call is present under `software/control/`
(recon: map-05 §4.2 predicate `rg -n "logging\.getLogger\(__name__\)" software/control/`, baseline
`n=9` → target `n=0`).

#### FR-10.4: No new double-prefixed names
Loggers introduced or repointed by this feature shall not produce a `squid.squid.*` name
(recon: map-05 §1.3, `squid/logging.py:76`, 8 existing sites, `FLA-F-067` / erratum `FLA-E-008`; fixing
the 8 existing sites is out of scope).

---

### FR-11: The worker-log path defect

#### FR-11.1: Worker log lands beside its acquisition
When a `JobRunner` subprocess attaches its own file sink, the resulting file shall be located inside the
acquisition directory of the run it belongs to, not in the user log directory
(D2; recon: map-05 §6.3 row 1 — `get_current_log_file_path()` returns the *first* `FileHandler` at
`squid/logging.py:282-284`, and `RotatingFileHandler` subclasses `FileHandler`, so the main log's handler
matches first; today the result is `<user_log_dir>/main_hcs_worker.log`, `FLA-F-068`).

#### FR-11.2: Resolution is not order-dependent
The worker's sink path shall be derived from the acquisition identity passed to it, not from whichever
`FileHandler` happens to be first on the `squid` root (D2; recon: map-05 §6.2 steps 1-5,
`control/core/multi_point_worker.py:256` → `control/core/job_processing.py:781`, `:948-952`).

#### FR-11.3: Concurrent runners cannot collide
The worker's sink path shall be qualified such that two `JobRunner` instances alive at the same time
cannot compute the same path (D2; recon: map-05 §6.3 row 2 — the name is not qualified by job class and is
opened with `replace_existing=True`, `control/core/job_processing.py:952`, `FLA-F-092`).

#### FR-11.4: No destructive replacement
The worker shall not remove or close a file handler bound to a path it did not create (D2).

#### FR-11.5: Worker records carry correlation identifiers
Records written from the worker process shall carry the identifiers of FR-3 (FR-3.1).

---

### FR-12: Characterisation tests for the analyser's string dependencies

#### FR-12.1: One pinning test per dependency
The test suite shall contain a characterisation test for each of the 14 regular-expression applications in
`tools/analyze_acquisition_logs.py`, asserting that the producing code still emits a string the analyser's
pattern matches (D3, correction C-1; recon: map-05 §5.2 table, `FLA-F-090`).

#### FR-12.2: Coverage of the enumerated producers
The pinned set shall include, at minimum, the producers the map anchors:
`Time taken for acquisition:` (`control/core/multi_point_worker.py:544`),
`Time taken for acquisition/processing:` (`:548`),
`total time for acquisition + processing + reset:` (`control/core/multi_point_controller.py:1052`),
`num fovs:` and `num regions:` (`:753`, `:755`),
`Stopping name=send_trigger with elapsed=` (`control/utils.py:565`),
the writer-selection substrings (`ZARR_V3 output`, `SaveOMETiffJob`, `OME-TIFF`, `SaveImageJob`,
`INDIVIDUAL_IMAGES`, `compression=`),
the image-shape patterns, the per-timer report line (`control/utils.py:594`), and the three `[MEM]`
patterns (`control/core/memory_profiler.py:350`, `:513`, `:530`) (D3; recon: map-05 §5.2).

#### FR-12.3: Level and whitespace are pinned too
The `send_trigger` test shall pin that the message is emitted at `DEBUG` — the image count is derived by
counting those lines and therefore depends on a `DEBUG`-capable file handler being attached — and the
timer-report test shall pin the leading whitespace produced by the `{:>30}` field width, to which the
analyser's pattern is coupled (D3; recon: map-05 §5.2, `FLA-F-089`).

#### FR-12.4: Rewording fails CI
If a pinned message is reworded, at least one test shall fail (D3 — "the next person to reword a message
finds out from CI rather than from a silently wrong analysis").

---

### FR-13: Declarative configuration

#### FR-13.1: Capture is configurable from a shipped configuration file
The system shall read what is captured and at what level from a shipped configuration file, not only from
environment variables and `--verbose` (scope: in-v1; correction C-2; recon: map-05 §6.4 — today the only
declarative precedent is `[GENERAL] enable_memory_profiling`).

#### FR-13.2: Configurable surface
The configuration shall cover, at minimum: whether `run_logs/` is written at all; the sink's level; the
queue depth (FR-4.2); the drain timeout (FR-1.5); whether fluidics telemetry capture is enabled (FR-9.6);
and per-source level overrides (scope: in-v1).

#### FR-13.3: `ENABLE_PER_ACQUISITION_LOG` becomes reachable
The existing hardcoded `ENABLE_PER_ACQUISITION_LOG` constant shall become settable from the same
configuration surface (scope: in-v1; recon: map-05 §6.4, `control/_def.py:836`, sole reader
`control/core/multi_point_controller.py:334`, `FLA-F-094`).

#### FR-13.4: Defaults preserve current behaviour
When no log-related key is present in a configuration file, the system shall behave as it does today for
every pre-existing sink — main log, console, per-acquisition log, and the worker log level
(NFR-7; recon: map-05 §6.4 defaults table).

#### FR-13.5: Effective configuration snapshot
When the sink is created, the system shall write the effective logging configuration for the run into
`run_logs/` (product principle 5 — provenance captured at run time, not reconstructed later).

#### FR-13.6: Invalid configuration does not abort
If a log-related configuration value is missing, malformed, or out of range, the system shall log the
problem, fall back to the documented default, and continue (O4).

---

### FR-14: Coexistence with the existing logs

#### FR-14.1: `main_hcs.log` is unchanged
The system shall continue to write `main_hcs.log` in the `platformdirs` user log directory with its
launch-based rotation and 25-launch retention, unchanged by this feature
(**A2**, O6; recon: map-05 §2.1, `squid/logging.py:196-198`, `main_hcs.py:95`).

#### FR-14.2: `run_logs/` does not replace anything
`run_logs/` shall be additive: `acquisition.log`, `coordinates.csv`, `acquisition.yaml`, `frames.csv`, and
the watchdog `run.json` heartbeat shall continue to be produced as they are today (**A2**, O6).

#### FR-14.3: The main log still refuses to be absent
The main log's hard startup dependency shall be preserved: failure to open `main_hcs.log` still exits
(recon: map-05 §2.2, `main_hcs.py:95-97`). Contrast FR-1.7, which is deliberately the opposite policy for
`run_logs/`.

---

## Non-Functional Requirements

### NFR-1: Logging never stalls, slows, or aborts an acquisition
This outranks completeness of capture, every time (O4, product principle 7).

#### NFR-1.1
The record-emission call shall not block on I/O and shall not block on a lock held across I/O; it shall
complete in ≤ 200 µs at the 99.9th percentile on the CI reference runner, measured over ≥ 100,000 records
(**A4** — chosen budget).

#### NFR-1.2
A simulated acquisition run with the sink enabled shall complete in no more than 101% of the wall-clock
time of the same run with the sink disabled, measured as the median of ≥ 5 paired runs (**A4**).

#### NFR-1.3
A simulated acquisition shall complete successfully — same image count, same `coordinates.csv` row
content — under each of these injected sink faults: the writer raising on every write; a write failing
with `ENOSPC`; the `run_logs/` directory being unwritable; the queue permanently full.

#### NFR-1.4
No exception originating in the capture path shall propagate to any producer thread. A test shall assert
this for each injected fault of NFR-1.3.

### NFR-2: Loss is accounted for, never silent
For any run, `records_accepted == records_written + Σ(gap_marker.dropped_count)` shall hold as an exact
identity, verifiable from the closing summary record of FR-5.3 alone. A test shall force ≥ 1,000 drops via
a saturated queue and assert that the identity holds and that every gap marker carries a non-zero count
and a non-negative duration (O4; FR-5).

### NFR-3: Secret redaction

#### NFR-3.1
All 13 pattern families vendored in `.github/scripts/sdd-secret-scan.py` shall be applied. A test shall
plant one positive control per family through a real capture path and assert that no portion of the
planted value appears anywhere under `run_logs/` (O3).

#### NFR-3.2
Redaction shall add no more than 50 µs per record at the 99th percentile on the CI reference runner
(**A4**; O3 accepts "a small per-record runtime cost").

#### NFR-3.3
Running `.github/scripts/sdd-secret-scan.py` over a `run_logs/` directory produced by the fault-injection
suite of NFR-1.3 shall report zero findings.

### NFR-4: Headless operation, no GUI dependency
No module on the capture path shall import `qtpy`, `PyQt5`, `control.widgets`, or `control.gui_hcs`, and
no capture path shall require a Qt signal, a widget instance, or an operator to be present. A test shall
run the full fluidics capture path with `log_callback=None` and no `QApplication` constructed, and assert
that records reach `run_logs/` (product principle 4; D4; recon: map-06 §1.2(c) — today the sole assigning
site is the GUI, `control/widgets.py:9931`).

### NFR-5: Hardware-free testability
Every new capture path shall have a test that runs without hardware, using the existing simulation
substrate — `control/firmware_sim_serial.py`, the simulated cameras, `FluidControllerSimulation`,
`SyringePumpSimulation`, `TCMControllerSimulation` — and shall run inside the standard
`cd software && python3 -m pytest` invocation (tech.md "Simulation is the test substrate"; scope:
cross-cutting "simulation-testable"). Tests shall close what they construct, per `tests/conftest.py`.

### NFR-6: Stated and bounded per-hour storage footprint
Volume is accepted; unbounded growth is not (scope: cross-cutting).

#### NFR-6.1: The model
Telemetry volume is bounded above by the MCU emission rate. FR-9.1 as amended does not guarantee this
rate is reached — actual volume is lower by the two gaps in L-4 — so the figures below are a **ceiling**,
which is the correct basis for sizing storage:

```
1 frame / 0.060 s          =  16.667 frames/s
16.667 frames/s × 3600 s   =  60,000 records per fluidics-hour
bytes_per_hour             =  60,000 × S
    where S = serialised bytes per record (envelope + payload)
```

`S` is **not determinable from the evidence base** — no structured log format exists in the tree to
measure (recon: map-05 §5.1, `[ABSENT: jsonlogger|JsonFormatter|json_log]`). The footprint is therefore
stated as a function of `S`, with an assumed value (**A5**) built from the fields FR-2.3 and FR-3 mandate:

| Envelope/payload component | Assumed bytes |
|---|---|
| ISO-8601 timestamp with milliseconds | 33 |
| source key | 30 |
| level | 13 |
| native thread id | 13 |
| `experiment_ID` | 31 |
| `run_id` (UUID) | 44 |
| `cmd_uid` | 15 |
| 8 continuous numeric fields with keys (4 pressures, 2 flow rates, integrated volume, pump power) | 144 |
| delimiters and newline | 12 |
| **S (assumed)** | **≈ 300** |

At `S = 300 B`: **at most 18 MB per fluidics-hour** (60,000 × 300 = 18,000,000 B), i.e. ~216 MB for a
12-hour overnight run. Discrete-transition records (FR-9.2) are additive and bounded by the fluidic
operation rate, for which the evidence base supplies no figure; the budget below carries the allowance.

With pump power counted (Q-1), the component rows sum to ≈ 335 B, so the ratified `S ≈ 300 B` (**A5**) is
a slight under-estimate: at ≈ 335 B the modelled hourly figure is **~20.1 MB** rather than 18 MB. `S` is
left at 300 rather than re-derived — it is already an assumption (**A5**), and a second unsupported number
would be worse than a known-low one — but being low makes the modelled figure **optimistic**, not
conservative, because it overstates the headroom below the NFR-6.2 ceiling. Separately, the host reads
strictly fewer than 60,000 frames per fluidics-hour (**L-4**), which lowers the real-world footprint by an
amount the evidence base does not quantify; that reduction is unquantified and does not cancel the
shortfall. Both figures are provisional pending hardware calibration (**A4**, **A5**).

#### NFR-6.2: The bound
The design shall publish the per-hour figure, and a simulated one-hour-equivalent fluidics run (60,000
frames) shall write no more than **30 MB** to `run_logs/` across all sources (**A4** — the test drives all
60,000 frames, so at the ≈ 335 B component sum it writes ~20.1 MB, leaving a **~49%** allowance for
discrete transitions and non-telemetry sources; the host-reads-fewer reduction of **L-4** does not apply
under these test conditions). A test shall assert this ceiling.

#### NFR-6.3: Non-fluidics runs
For a run with `RUN_FLUIDICS` disabled, `run_logs/` shall not exceed the size of that run's
`acquisition.log` by more than a factor of 3 (**A4**; recon: map-06 §1.1 — `RUN_FLUIDICS = False` by
default, `control/_def.py:1262`, so no fluidics channel exists on a stock configuration).

### NFR-7: No behaviour change to the instrument
This feature observes; it does not alter motion, illumination, timing, or acquisition results
(scope: cross-cutting). A simulated acquisition before and after this feature shall produce identical
`coordinates.csv` content (excluding timestamps), identical image count, identical `acquisition.yaml`
field set, and identical zarr `_squid` attributes. No firmware command sequence shall change.

### NFR-8: `acquisition.log` message text is frozen
No message string that reaches `acquisition.log` shall be reworded, re-levelled, or removed by this
feature; new capture goes to `run_logs/`. FR-12's characterisation tests are the enforcement mechanism
(D3).

### NFR-9: The stdlib-only boundary is preserved
`squid/acquisition_state.py` and `acquisition_watchdog/` shall import nothing from `control` and shall
gain no non-stdlib dependency from this feature. A test shall assert the absence of any `control` import
in both (structure.md rule 3; scope: cross-cutting). This feature may write breadcrumbs they can read.

### NFR-10: No new `squid/` → `control/` imports
The count of `squid/` → `control/` imports shall not increase above the recorded baseline of 20
(structure.md rule 1; scope: cross-cutting). A test or CI check shall assert the ceiling.

### NFR-11: Conventions
New and modified code shall pass `black --config software/pyproject.toml` at line length 120; module-level
loggers shall use `log = squid.logging.get_logger(__name__)`; no new `from control._def import *` shall be
added; and the `print()` count under `software/control/` (excluding vendored SDKs) shall not increase above
its baseline of 238 — this feature is expected to reduce it by the fluidics-bridge sites of FR-8.1 and
FR-8.2 (tech.md; product principle 2).

### NFR-12: No cross-run interference
Two acquisitions running concurrently on one host shall write to distinct `run_logs/` directories, and
neither shall truncate, remove, or interleave records into the other's files. A test shall run two
simulated acquisitions concurrently and assert separation (D2; recon: map-05 §6.3 rows 2 and 3,
`FLA-F-092`, `FLA-F-093`).

### NFR-13: Crash-survivability of what was written
Records flushed before an abrupt termination shall be recoverable. A test shall kill a simulated run with
`SIGKILL` mid-acquisition and assert that every line in `run_logs/` except at most the final one parses
cleanly (FR-1.8).

---

## Assumptions requiring confirmation

Ratify or reject each at the phase gate. The requirements listed against each depend on it.

### A1 (from scope.md O5) — location of `run_logs/`
`run_logs/` lives at `{base_path}/{experiment_ID}/run_logs/`, alongside the existing `acquisition.log`,
`coordinates.csv`, `acquisition.yaml` and `frames.csv`; the acquisition directory is built at
`control/core/multi_point_controller.py:341`.
**Depends on it:** FR-1.1, and by inheritance FR-1.2-FR-1.8, FR-11.1, FR-14.2.

### A2 (from scope.md O6) — `main_hcs.log` continues as the always-on process log
`main_hcs.log` remains the always-on process log with its 25-launch rotation; `run_logs/` does not replace
it, it is a per-run capture that travels with the data.
**Depends on it:** FR-14.1, FR-14.2, FR-14.3, and the framing of limitation L-1 below.

### A3 (mine) — phase-1 fluidics coverage boundary
"Fluidics wired to a real logger" is read as: the Squid-side bridge `control/fluidics.py` gets the logger
and emits its own diagnostics through it, while diagnostics originating inside the vendored `fluidics_v2`
tree are *captured* into `run_logs/` without editing files under `software/fluidics_v2/`. Rationale: D5
makes this feature independent of `fluidics-vendor-stabilize`, and `fluidics_v2` is still a submodule
(tech.md), so editing it here would couple the two.
**Depends on it:** FR-8.6, and the scoping of FR-8.1/FR-8.2 to the bridge. If rejected — i.e. the vendored
tree's `print()` sites are to be converted in this feature — FR-8.6 is replaced and the sequencing
constraint against `fluidics-vendor-stabilize` needs restating.

### A4 (mine) — the numeric budgets are chosen, not measured
No figure in FR-1.5 (5 s drain timeout), NFR-1.1 (200 µs), NFR-1.2 (101%), NFR-3.2 (50 µs), NFR-6.2
(30 MB/h) or NFR-6.3 (factor of 3) is derived from a measurement: the recon performed no hardware or
simulated run (recon: summary Part 6). They are budgets proposed for ratification, chosen so each is
checkable in CI.
**Depends on it:** FR-1.5, NFR-1.1, NFR-1.2, NFR-3.2, NFR-6.2, NFR-6.3.

### A5 (mine) — assumed record size `S ≈ 300 bytes`
The per-record serialised size is not determinable from the evidence base, because no structured log
format exists in the tree to measure. NFR-6.1 states the footprint as `60,000 × S` per fluidics-hour and
works the example at `S = 300 B` from the field breakdown given there.
**Depends on it:** the 18 MB/h figure in NFR-6.1 and the 30 MB ceiling in NFR-6.2. The formula and the
60,000-records/hour derivation do not depend on it.

---

## Known and accepted limitations

### L-1: Activity outside an acquisition window reaches only `main_hcs.log`
There is no `run_logs/` before an acquisition starts or after it ends, so idle-time activity — homing,
manual stage moves, live view, configuration changes, fluidics driven from the GUI outside a run — reaches
only `main_hcs.log`. This is a stated, accepted limitation of this feature, not an open problem (O6).
The consequence to accept alongside it: retention there is counted in launches rather than time, so
twenty-five short restarts during commissioning can evict a long run's process log (recon: map-05 §2.1,
`squid/logging.py:197`). The per-run capture is unaffected, because it travels with the data.

### L-2: The discrete telemetry stream is derived, not as-is
FR-9.2 records discrete fields on transition only, so the raw per-frame values of those fields are not
retained. Accepted under O2 because transitions are what reconstruction needs.

### L-3: Nothing fluidic is captured when fluidics is off
`RUN_FLUIDICS` defaults to `False` (`control/_def.py:1262`), so on a stock configuration no fluidics
channel comes into existence and FR-8/FR-9 capture nothing (recon: map-06 §1.1). Expected, not a defect of
the sink.

### L-4: Telemetry coverage has two gaps, and neither is closable without violating FR-9.4
**Added 2026-08-04 alongside the FR-9.1 amendment.** This is the next number in *this document's* own
limitation sequence (L-1 … L-4) and it covers **telemetry frame coverage**; `design.md` numbers its
limitations independently, and the L-4 there is a different item, about provisional budgets. Telemetry
capture is a wrapper around the host's existing reads, so it can only ever see what the host itself
observes. Two distinct gaps follow, and a reader must account for **both** before drawing conclusions
from a telemetry series.

**Gap 1 — nothing is captured between commands.** `get_mcu_status()`
(`fv2/software/fluidics/control/controller.py:206-213`) is reached from exactly one production site: the
busy loop in `wait_for_completion()` (`:192-198`), itself reached only from `selector_valve.py:54,58,64`
and `disc_pump.py:14,18,22`. The host therefore polls **only while a command is in flight**. Between
commands nothing reads the serial port, so no frame is captured — however long that interval lasts.

**Gap 2 — frames are lost even during a command.** `get_mcu_status()` reads via
`read_received_packet_nowait(discard_buffer=True)`. The buffer is drained and only the most recent packet
survives each poll, so frames emitted between two consecutive polls are discarded by the existing code
before any capture wrapper can observe them. Within a command window the effective sample rate is
therefore the host's poll rate, **not** the MCU's 16.7 Hz emission rate.

**Consequence for readers.** A telemetry series from `run_logs/` is a record of *what the host observed*,
not of what the instrument emitted. Absence of a frame is not evidence of absence of an event. Do not
compute rates, integrals, or durations from inter-record intervals without accounting for both gaps. In
particular, a reader who assumes continuous 16.7 Hz coverage *inside* a command window (Gap 2) will draw
wrong conclusions just as surely as one who assumes coverage between commands (Gap 1). It follows that
NFR-6.1's 60,000-records-per-fluidics-hour figure is an **upper bound** on telemetry volume rather than an
expected value; the NFR-6.2 ceiling is unaffected, because it bounds from above.

**Why not closed.** Closing either gap requires an independent poller, which FR-9.4 forbids: it would add
device interaction purely to satisfy a capture target, inverting the cross-cutting rule that observation
must not change instrument behaviour. It would also contend with the existing consumer over the same
discarding read path, so it could degrade the very command completion detection it interleaves with.
Closing it properly belongs to a fluidics change, not a logging one.

---

## Out of Scope

Explicitly deferred to a follow-up feature, wired against a sink this feature proves (O1). None of the
following may be implemented here; adding one is a scope violation.

**The remaining bypasses.** This feature addresses three of the fifteen mapped keys —
`fluidics-print-to-stdout` (bridge portion, per A3), `unconfigured-root-logger`, and
`worker-separate-process-file` (recon: map-05 §4). Deferred:

- `mcp-no-logging` — the MCP server has zero logging of any kind (`mcp_microscope_server.py:184-191`).
- `tcp-command-not-logged` — the control server dispatches received commands unlogged
  (`control/microscope_control_server.py:374-375`).
- `run-acquisition-print-only` — 55 `print()` calls, no logger (`scripts/run_acquisition.py`).
- `xeryon-print-console` — the Xeryon stage driver (`control/Xeryon.py:1462-1467`).
- `tecan-foreign-logger` — the vendored Tecan `XCaliburD` logger (`…/tecancavro/models.py:118-127`).
- `uvicorn-defaults` — `uvicorn.run` with no `log_config` (`sf/software/server.py:400`).
- `pythonw-discard` — the Windows `pythonw.exe` output discard.
- `watchdog-no-file-sink`, `watchdog-no-crash-hooks`, `watchdog-config-silent-default`.
- `traceback-print-exc` sites (`control/widgets.py:13578`, `:13600`, `:13611`).
- `processing-handler-silent` — the processing and upload queue threads.

**Other explicit exclusions:**

- Log shipping, metrics export, or any remote sink.
- Retention policy beyond what the acquisition folder's own lifecycle implies.
- Rewriting `tools/analyze_acquisition_logs.py` to consume structured records instead of regex-scraping
  (D3 — it keeps scraping `acquisition.log`; FR-12 only pins the strings it depends on).
- Removing the remaining 238 `print()` calls in `control/` wholesale (NFR-11 only forbids increasing them).
- Advancing or vendoring the `fluidics_v2` submodule (D5 — a separate feature, which must not run
  concurrently with this one because both touch the same files).
- Fixing the 8 existing `squid.squid.*` double-prefixed logger names (recon: map-05 §1.3, `FLA-F-067`);
  FR-10.4 only forbids adding to them.
- Changing the `squid.*` logger-naming convention (61 flat class-style names, recon: map-05 §1.3,
  `FLA-F-066`).
- Making the watchdog heartbeat per-run rather than one global `run.json` (recon: map-05 §3.2,
  `FLA-F-076`).
- Any change to physical acquisition behaviour, including the fluidics waste-port literal at
  `control/fluidics.py:100` (recon: map-06 §2.3 item 6) — recording it is in scope, correcting it is not.

---

## Open Questions

- **Q-1: Classification of `pump power` and `elapsed time` in the MCU status frame. — RESOLVED
  2026-08-04 at the requirements gate.** O2 classified pressures/flow rates/integrated volume as
  continuous and valve positions/bubble sensors/solenoid word as discrete, leaving pump power and elapsed
  time unclassified. Decided:
  - **Pump power → continuous (FR-9.1).** It is an analog actuator level whose transients explain pressure
    and flow anomalies, and it is the physical driver of the integrated volume O2 already treats as
    continuous; recording the effect at the FR-9.1 capture rate while sampling its cause on transition
    would be incoherent. It is decoded from the same frame, so it costs nothing extra. It is captured at
    the same rate as the other continuous fields and under the same L-4 coverage bound — FR-9.1 as amended
    does not promise a guaranteed 16.7 Hz, and this decision does not reintroduce one.
  - **Elapsed time → a mandatory envelope field** on every telemetry record, widening O2's scheme by a
    third category. This amends `scope.md` O2, which classifies frame fields as continuous or discrete
    only; `scope.md` is locked and is not edited by this feature, so the amendment is recorded here. Note
    the grounds, because an earlier justification — that the field "changes on every frame" — was
    **factually wrong and is withdrawn**, recorded as corrected rather than quietly replaced: byte 27 is
    documented at `fv2/software/fluidics/control/controller.py:233` as *"elapsed time since the start of
    the last internal program (in seconds)"* and read at `:272` as `MCU_CMD_time_elapsed = msg[27]`, a
    **single byte** — 1 s resolution, range 0-255, reset at each internal program start. At the MCU's
    ~16.7 Hz emission rate it therefore changes roughly once per 17 frames, and it is **not monotonic**
    across programs. It belongs in the envelope because continuous records already carry it for free,
    because treating it as discrete would emit ~1 transition record per second for a value already present
    in records being written anyway, and because its **reset to zero marks a program boundary** — a
    correlation signal, not a fluid-path measurement. Readers must not treat it as a monotonic clock.
    The requirement that carries this decision is FR-2.3.
- **Q-2: Drop policy on a full queue.** FR-4.2 requires that records be dropped and counted, but does not
  say whether the oldest or the newest is discarded. Left to design unless the user has a preference;
  either satisfies NFR-2.
- **Q-3: Retention of `run_logs/` relative to the acquisition folder.** Scope defers "retention policy
  beyond what the acquisition folder's own lifecycle implies", which is read here as: `run_logs/` is
  deleted if and only if the acquisition folder is. Confirm that reading.
