# Scope: fluidics-logging-architecture

<!-- Owned by main session during pre-orchestrator scoping. Read by orchestrator and passed to all specialists. Fill in during scoping; lock before invoking the orchestrator. -->

## One-line description
Produce an authoritative architecture map of (a) how fluidics control is implemented in `software/fluidics_v2` — valve switching, pumping, telemetry, logging, and integration with other modules — and (b) how logging is performed system-wide, including what logs exist and what reaches the main log.

## Open questions resolved
<!-- Decisions made during scoping that aren't requirements but constrain them -->
- O1: Is the deliverable understanding only, or understanding plus code changes? → **Knowledge artifacts only.** No production code changes in this feature. (source: user, scoping Q1)
- O2: Which fluidics tree is in scope — the untracked `fluidics/` subproject or `software/fluidics_v2/`? → Initially **`software/fluidics_v2/` only** (user, scoping Q2). **AMENDED by O7** once reconnaissance established the pin is a stale ancestor: scope is now **both trees, with the divergence between them as the headline finding.**
- O7: Given the pin is ~13.5 months and ~60 commits stale and contains no firmware, what should the map document? → **Both trees.** Document the pinned `fluidics_v2` as *"what Squid's integration actually works against today"* and `fluidics/` (Squid-Fluidics @ HEAD) as *"what the fluidics system has become"*, with the five-way facade incompatibility as the central finding. This is the only framing that answers the user's question truthfully in both readings. (source: user, scoping Q5)
- O8: Is `Cephla-Lab/Squid-Fluidics` genuinely the renamed successor of `Alpaca233/fluidics_v2`? → **CONFIRMED, and stronger than inferred.** One read-only `git ls-remote` (user-authorised, closing the `[INFERENCE]` at `recon-fluidics.md` §4) shows **both remotes have `refs/heads/main` at the identical commit `25ce11b537f4dab49855c54dd2604ad839c1b949`**, plus four further branches at identical SHAs (`add-axis-pump-controllers` `6f882a1`, `add-hardware-drivers` `b5cc7d3`, `add-unit-tests` `d8ccf32`, `config-yaml-v2-migration` `64aa78f`). Cephla-Lab carries three additional branches (`flow-cell-temperature-controller`, `tec-output-enable`, `tec-output-use-tcsw`). Alpaca233 exposes tags `firmware-v0.1` (`a5761bd`) and `firmware-v0.2-software-v0.1` (`9b92330`). (source: authorised remote query, this session)

**Consequence — the remediation story is simpler than the recon concluded.** `recon-fluidics.md` §1.4 proposed "change the submodule URL and re-pin" as one option. The remote query shows **the submodule URL is not stale — only the pin is.** `https://github.com/Alpaca233/fluidics_v2.git` resolves to `main` @ `25ce11b`, i.e. exactly the code in the sibling `fluidics/` checkout. Advancing the submodule therefore requires **no URL change** — just re-pinning (e.g. `git submodule update --remote`). The facade rewrite (O5/§1.3 items a–e) remains necessary and unchanged. The map must state this correction rather than repeating the recon's URL-change framing.
- O3: Where do the resulting documents live? → Originally **`spec-memory/`** (gitignored, SDD-internal; not committed repo documentation) (source: user, scoping Q3). **REVERSED 2026-08-04**: the directory was renamed `spec-memory/` → **`recon/`** and the artifacts are now **committed as repo documentation**. The rename is what makes this effective — `.gitignore` excludes `.specs/features/*/spec-memory/*`, and `recon/` matches no ignore rule. This is deliberate, not an oversight: do not "fix" it by adding `recon/` to `.gitignore`. Consequence: the maps, recon notes, verification report, findings register and the V1–V9 check harness are versioned, reviewable, and survive a clone — at the cost of ~1.7 MB of markdown in the repo. References to `spec-memory/` elsewhere in this document and in the artifacts predate the rename; read them as `recon/`. (source: user, 2026-08-04)
- O4: Does the branch base `main` exist? → No. This repo's default/protected branch is **`master`**. Feature branch is `docs/fluidics-logging-architecture`, based on `master`. (source: git status, user Q4)
- O5: `software/fluidics_v2/` was an **empty, uninitialized git submodule** at scoping time, so decision O2 initially pointed at zero code. → Resolved by running `git submodule update --init software/fluidics_v2`, checking out pinned commit `79c29140` (tag `firmware-v0.1~23`). O2 stands; the tree is now populated and mappable. (source: user Q4; `.gitmodules:1-3`)
- O6: Do the two fluidics trees satisfy the integration bridge's imports? → **Both do**, with identical package layout under `software/fluidics/`. Verified by presence check of all nine modules imported at `software/control/fluidics.py:8-16`. This establishes them as ancestor/descendant rather than unrelated code. (source: direct verification during scoping)

## The central finding — read before writing requirements

**The stale submodule pin is precisely why Squid's fluidics integration currently functions.**

| Tree | Origin | Role in the map |
|---|---|---|
| `software/fluidics_v2/` @ `79c29140` (2025-03-31) | `Alpaca233/fluidics_v2` | *What Squid's integration actually works against today.* Software-only — **contains no firmware at all**; `firmware/` traces to a separate root commit that is not an ancestor of the pin. No pytest, no CI, no requirements file; two assertion-free hardware scripts. |
| `fluidics/` @ `25ce11b` (2026-05-13) | `Cephla-Lab/Squid-Fluidics` | *What the fluidics system has become.* ~60 commits ahead. Adds Teensy 4.1 `firmware/`, `server.py` (FastAPI REST, untracked), pydantic config + sequence models, ~940 lines of real tests. |

`software/control/fluidics.py` was written against the **pinned** generation — raw-`dict` config
(`:74`, `:78-81`), `pandas.DataFrame` sequences (`:131`, `:206-218`), dispatch on `sequence_name`
(`:140`, `:162`, `:207`), and a required `"Imaging"` sentinel row (`:146-153`). Squid-Fluidics
migrated to pydantic `FluidicsConfig` (attribute access) and `list[dict]` sequences dispatched on
`type` with `extra="forbid"`. The facade therefore **imports cleanly against SF@HEAD and then fails
on first use**, in five independent places (a–e in `recon-fluidics.md` §1.3). One is not a
mechanical fix: the `"Imaging"` pre/post-imaging split is a Squid-side concept with **no upstream
counterpart**, and `extra="forbid"` means it cannot even be modelled.

Note the state change made during scoping: initializing the submodule restored importability of
`software/control/fluidics.py`, which previously raised `ModuleNotFoundError` on this checkout.
`RUN_FLUIDICS = False` (`software/control/_def.py:1262`) was the only thing keeping the build green.

Consequence for requirements: the map must be **explicitly dual-target**. Every fluidics claim needs
to state which generation it describes. Repointing the submodule is *necessary but not sufficient* —
that is a finding to report, and remediation stays deferred per the cross-cutting rules.

## Key findings already established (from `recon-fluidics.md`)

Inputs to requirements, not requirements. Anchored in the report.

1. **Transport is streaming, not request/response.** COBS-framed serial at 2 Mbaud; the MCU pushes an unsolicited 30-byte status frame every 60 ms (`TX_INTERVAL_MS`) while sensors and the state machine tick every 20 ms. The frame layout is documented identically in three places (firmware, host, README).
2. **The transport is silently lossy.** No checksum in either direction; the UID/command-echo mismatch check is **commented out** (`controller.py:311-324`) with its threshold constant orphaned; `discard_buffer=True` deliberately drains queued frames. Consequence: a dropped command can read as stale success, because the newest frame still carries the previous command's `COMPLETED_WITHOUT_ERRORS`.
3. **Valves.** Rotary selector valves are IDEX RheoLink over I2C, with position read-back and `RuntimeError` on mismatch (`selector_valve.py:18-25`). Rich RheoLink fault codes (can't-home, positioning error, CRC, I2C, timeout) are **collapsed to a single `CMD_EXECUTION_ERROR` firmware-side** before reaching the host. Solenoid valves (MC33996 over SPI) have **no Python wrapper and no caller** outside hardware tests.
4. **Pumping.** The Tecan XCalibur syringe pump is the primary actuator and talks **directly to the host at 9600 baud, bypassing the Teensy**. Flow rate is not a setpoint — a discrete speed code 0–40 indexes a stroke-time table. The TTP disc pump runs open-loop only.
5. **Closed-loop control is implemented in firmware but unreachable from the sequence layer.** Five controllers run every loop iteration; neither operations class invokes any of them. The volume-targeted composites are reachable only from `tests/hardware/`.
6. **Telemetry is decoded then discarded.** `controller.recorded_data` has no consumer outside `server.py`. The only persistence is an optional measurement CSV, **default-off**, hardcoded to `~/Downloads/`, unrotated.
7. **No logging framework in either fluidics generation.** Zero `import logging` / `getLogger` outside vendored `tecancavro/`. ~20 `print()` sites are the entire observability baseline, the highest-traffic being one per valve move and one per sequence.
8. **There is no error taxonomy.** All hardware faults flatten into `OperationError(str(e))`, and user abort is reported *through* the `on_error` channel as a literal string, forcing `server.py` to string-sniff `"abort" in message.lower()` to distinguish cancellation from failure.
9. **A fluidics run is not reproducible from its own metadata** — only `fluidics: {enabled: bool}` reaches `acquisition.yaml` (`multi_point_controller.py:150-152`); round list, port mapping and sequence file are not persisted.
10. **`log_callback` defaults to `None`** (`fluidics.py:63`) but is called unconditionally (`:264`, `:271`, `:305`), and is assigned only by the GUI. Any non-GUI driver raises `TypeError`.
11. **Fluidics is GUI-only.** Zero references in `mcp_microscope_server.py`; `microscope_control_server.py` never touches `set_use_fluidics`/`set_rounds`. Not remotely controllable — and not remotely *disableable*.
12. **Two sticky-state defects** (`use_fluidics` and `deltat` never cleared) mean a TCP/MCP acquisition following a fluidics run could run fluidics rounds against a stale port list, or silently skip time points and shift every round onto the wrong reagent port.
13. **Hardware/config mismatches in the current tree:** `SSCX_QTY = 0` (no pressure sensors installed) while firmware indexes `[0]`/`[1]` — all pressure PIDs inoperative and out-of-bounds reads [INFERENCE]; `SELECTORVALVE_QTY = 2` vs three `valve_ids` in the sample flow-cell config.

**Security observation** (outside this feature's remit, forwarded rather than actioned): `fluidics/software/server.py:275-279` gates on `X-API-Key` but the check is a **no-op when `FLUIDICS_API_KEY` is unset**, and the untracked `server.py` has no tests.

## Key findings already established (from `recon-fluidics-v2.md`)

The pinned generation, plus the facade-compatibility verification. Anchored in the report.

1. **THE DECISIVE FINDING FOR THIS FEATURE: upgrading the submodule pin would not improve logging at all.** `print()` count goes **up**, 76 → 100. `logging.getLogger` calls stay at exactly 1 in both generations (the inert vendored Tecan logger). Telemetry persistence stays gated on the same default-`False` flag. Advancing the pin buys *correctness* — valve confirmation, abort handling, config validation, temperature control — while leaving the observability gap exactly as wide. **The logging gap is invariant across both generations**, so any logging work is independent of the submodule-upgrade question.
2. **Telemetry is persisted nowhere, in either generation.** The only mechanism is a CSV gated on `log_measurements=True`; the flag defaults `False` and **no production call site passes it** (`control/fluidics.py:95`, `gui.py:696`/`:705`, `run_sequences.py:45`/`:54`). Pressures, flow rates, bubble-sensor states, valve positions, pump power and integrated volume are all read from the wire, decoded, formatted, and discarded.
3. **`recorded_data` is overwritten on every call and read by nothing in production.** Its only readers in the pinned tree are the two test scripts — both of which have **broken imports** (`from control.controller import …` against a `fluidics.control` package) and cannot run.
4. **The one file that can be written goes to `~/Downloads`.** `controller.py:166` hardcodes `Path.home()/"Downloads"/…`, flushes only every 500 rows, and timestamps with `%m/%d %H:%M:%S` — **no year, no sub-second resolution**.
5. **Telemetry sampling is pathological.** There is no scheduler. `get_mcu_status()` is called from an unbounded, unsleeping busy-loop inside `wait_for_completion()` with `discard_buffer=True`, so sampling is at max rate *during* a command and **not at all between commands**. A code comment concedes the mismatch-check block "should only be used when get_mcu_status is executed at fixed interval (< 1s)" — which never happens.
6. **In the pinned generation every valve move is fire-and-forget.** `selector_valve.py:16-19` sends and immediately assigns `self.position = port` with no readback — the believed valve position is a host-side fiction. The command execution status *is* returned and is discarded by every caller. The sibling tree fixed exactly this (adding `get_current_position()` + `RuntimeError` on mismatch), which is the single most significant behavioural divergence.
7. **The protocol layer has not moved at all.** `_def.py` and the entire `tecancavro/` stack are **byte-identical** between generations, so every driver defect persists at HEAD: an unreachable `SyringeTimeout` (the loop condition is always true), `haltExec`'s `NameError`, `primePort`'s Python-2 `xrange`, and a possible `UnboundLocalError` in move-time estimation. Staleness is in the application layer, not the driver.
8. **Only 5 of 24 opcodes are used in production** (`CLEAR`, `INITIALIZE_ROTARY`, `SET_ROTARY_VALVE`, `INITIALIZE_DISC_PUMP`, `SET_PUMP_PWR_OPEN_LOOP`). ~350 lines of closed-loop encoders exist with callers only in the two broken test scripts. **Pressure, flow and bubble sensors are never initialized in production** — so those status fields are uninitialised or zero during normal operation, meaning adding persistence alone would not yield meaningful data.
9. **Every traceback is destroyed at `str(e)`** (`experiment_worker.py:90`, `:94`, and all four `OperationError` wrappers). Also lost: every command execution status, every syringe-pump command/response (the `logCall`/`logDebug` instrumentation is inert), all operation timing, and — critically — **every auto-recovery event**: the Tecan error handler can silently re-initialise the pump and **replay the last command** with no durable record.
10. **There is no correlation identifier on any output line** — no run id, sequence id or experiment id. `cmd_uid` exists on the wire but appears only in the CSV that is never written.
11. **The facade's compatibility with the pin is verified on all four points** (`recon-fluidics-v2.md` §12b): the pinned worker uses `sequences.iterrows()` and so *requires* a DataFrame; the pinned config layer is raw `json.load` + subscript with no pydantic and no `config.py`; the operations classes dispatch on `sequence_name` strings with no `type` key anywhere; and `use_ports` is read through a bare `try/except` and validated by nothing. **Two of the five incompatibilities are not mechanical fixes** — `extra="forbid"` at HEAD can model neither the `"Imaging"` sentinel nor the `use_ports` column, so the bridge's Prime/Clean Up port filtering has no supported path at HEAD.
12. **Automated test coverage of the pinned tree is zero** — no pytest, no CI, no `pyproject.toml`, no requirements file, despite three simulation classes existing. Untested: the logical→physical valve translation, the speed-code binary search, the µL→steps conversion, the Tecan checksum, the 30-byte status decoder, the ~380-line command encoder, and every abort path. Separately, **no test anywhere exercises `software/control/fluidics.py`** or the fluidics acquisition path.

### Correctness defects worth reporting but NOT fixing here (read-only feature)

Recorded so requirements can cite them as observations. Pinned generation unless noted: `OpenChamberOperations.priming_or_clean_up` is a **raising stub**, so the GUI's Prime/Clean Up buttons are non-functional in Open Chamber mode; the temperature poller thread is **constructed but never started**, so `t1`/`t2` stay 0 forever and the stabilization wait can only exit via timeout (spinning at 100% CPU for 300 s); `get_time_to_finish`'s branch is **inverted** and dereferences a config key present in neither sample config, raising `KeyError` in the `ExperimentWorker` constructor; `waste_port` is passed as a hardcoded literal `3` at every construction site, silently overriding the open-chamber config's declared value of `1`; a valve-id off-by-one works only because `valve_ids_allowed` happens to start at 0; and argument validation is entirely `assert` statements, **stripped under `python -O`**.

## Discrepancies reconciled
<!-- Conflicts between source documents or stakeholders, and the chosen direction -->
- D1: Two fluidics code trees exist in the working tree — untracked `fluidics/` (Teensy 4.1 firmware + standalone python package with `server.py`/`gui.py`) and `software/fluidics_v2/`. → **Resolved, not merely bounded.** Ancestry check proves `79c29140` is an ancestor of `fluidics/main`: `Cephla-Lab/Squid-Fluidics` is the **renamed successor** of `Alpaca233/fluidics_v2`, not a fork or vendored copy. Both trees are now in scope per O7, distinguished by role rather than by inclusion/exclusion.
- D2: `/sdd-feature` template prescribes branching from `main`; repo has no `main`. → Do not auto-create `main`; use `master` as the base pending user confirmation.

## Scope boundaries
- In v1:
  - Fluidics control path in `software/fluidics_v2`: valve switching command path, pumping control, sensor/telemetry acquisition and rates, firmware↔host transport and packet format, sequence/protocol execution layer.
  - How `software/fluidics_v2` integrates with other modules (main application, scheduler, MCP server, GUI).
  - System-wide logging architecture: logger configuration, handlers, levels, the identity of "the main log", the full inventory of log/telemetry sinks, and which sinks bypass the main log.
  - Explicit callout of dead code, stubs, and unfinished paths encountered.
- Deferred:
  - Any remediation of gaps found (e.g. unifying fluidics logging into the main log, adding telemetry capture) — a separate implementation feature.
  - Firmware changes of any kind.
  - Resolving unknowns that require information from outside the repository (which fluidics config is deployed; whether `RUN_FLUIDICS` is enabled on any instrument). These stay as carried-forward unknowns.

  *Superseded:* an earlier draft of this list deferred "the untracked `fluidics/` subproject (mapped only as a one-paragraph relationship note)". **O7 amended that** — `fluidics/` @ `25ce11b` is now fully in scope as the SF@HEAD target, and the divergence between generations is the headline finding. O7 governs.

## Cross-cutting rules
<!-- Constraints that apply across all requirements — e.g., variables-only, no-mocks, single-machine -->
- **Read-only feature.** No changes to application code, firmware, or configuration. The only files written are the spec documents and artifacts under this feature's `spec-memory/`.
- **Evidence-anchored.** Every architectural claim must cite a concrete `file:line`. No inference presented as fact; unverified inferences must be labelled as such.
- **No hardware required.** The map is derived from static reading of the codebase, not from a live instrument run.
- Documented artifacts land in `spec-memory/` only — never in the repo root (which already holds the user's own top-level notes).

## Relationship to the sibling feature `operational-integrity`

`.specs/features/operational-integrity/requirements.md:139-172` already contains an audit-logging
section (**OI-LOG-001 … OI-LOG-004**) covering the same subsystem, with a gap table at `:188-191`.
The two features are **complementary, not duplicative**, and requirements must respect the split:

- `operational-integrity` is **prescriptive** — `SHALL` statements describing the desired end state
  (structured context with operator/mode/experiment/plate, log every command, full reconstruction
  from the log alone, retention indexed by experiment), each annotated with a confirmed gap.
- **This feature is descriptive** — an evidence-anchored map of what exists today. It must not
  restate OI-LOG-* as new requirements, and must not propose remediation (that is `operational-integrity`'s
  job, and is explicitly deferred here).

Where this map contradicts an OI-LOG-* gap annotation, the contradiction is itself a finding to
report — the annotations were written earlier and may be stale.

Note: all three sibling features (`error-recovery`, `operational-integrity`, `scheduler-instrument-api`)
contain **only** a `requirements.md` — no `design.md`, no `tasks.md`, and no `.spec-state.json`.
They predate the current scaffold template and are all stalled pre-design. This feature is the first
to use the full pipeline.

## Sources consulted
- Repo working tree at `/Users/jamie.zaikov/Projects/Squid` (branch `docs/fluidics-logging-architecture`, based on `master` @ `e34dec3d`).
- Existing top-level notes that overlap this subject and should be cross-checked rather than duplicated: `Data Flow.md`, `Error Recovery.md`, `Full Scheduling Stack.md`.
- `software/fluidics_v2/` (submodule, now checked out at `79c29140`), `software/squid/`, `software/control/`, `software/acquisition_watchdog/`, `software/main_hcs.py`.
- `.specs/features/operational-integrity/requirements.md` — overlapping prescriptive logging requirements (see section above).
- **`spec-memory/recon-logging.md`** (650 lines) — system-wide logging map. **Complete.**
- **`spec-memory/recon-fluidics.md`** (659 lines) — two-tree lineage, the five-way facade incompatibility, and the Squid-Fluidics@HEAD control path. **Complete.**
- **`spec-memory/recon-fluidics-v2.md`** (731 lines) — the pinned generation's control path, the facade-compatibility verification (§12b), and the generation diff (§12). **Complete.**

All three reports are evidence-anchored (`file:line` per claim), label inference explicitly, and carry an
"uncertainties / not verified" section that must be honoured rather than silently resolved. **2,040 lines
of recon total.** Specialists should read the relevant report from disk rather than having it restated here.

## Status: scope LOCKED

Pre-orchestrator scoping is complete. Eight open questions resolved (O1–O8), two discrepancies
reconciled (D1–D2), three reconnaissance reports written. Ready for `requirements-agent`.

## Key findings already established (from `recon-logging.md`)

These are inputs to requirements, not requirements themselves. Each is anchored in the report.

1. **Single logging hub.** All real logging flows through `software/squid/logging.py`, a stdlib wrapper rooted at logger name `"squid"`. No loguru, no `dictConfig`, no `basicConfig` in production code.
2. **The main log is `<platformdirs user_log_dir>/main_hcs.log`**, attached at `software/main_hcs.py:95`. Rotation is **launch-based, not size-based** (`maxBytes=0` + forced `doRollover()`), retaining 25 prior launches. File logging is a hard startup requirement — failure calls `sys.exit(1)`.
3. **Logging is 100% unstructured free text.** No JSON-lines log, no metrics exporter, no remote shipping. The only context enrichment is a `thread_id` filter.
4. **Structured artifacts exist but are records, not logs** — `coordinates.csv`, `acquisition.yaml`, `frames.csv`, watchdog `run.json`, zarr `_squid` attributes. None flow through the logging framework.
5. **Significant sinks bypass the main log**, most consequentially: ~9 modules (the whole `control/models/` config-validation layer) use `logging.getLogger(__name__)` and land on the unconfigured Python root, reaching no file at all; the acquisition watchdog has no file sink and on Windows runs under `pythonw.exe` (logging silently discarded); `mcp_microscope_server.py` has zero logging.
6. **Fluidics is the largest bypass.** `software/control/fluidics.py` creates no logger — diagnostics go to bare `print()` (stdout, while the log handler writes to stderr), and only **three** messages per fluidics round reach the main log via an optional `log_callback`.
7. **Two concurrency defects in worker logging** — `get_current_log_file_path()` returns the *first* `FileHandler`, and `RotatingFileHandler` subclasses it, so the worker log resolves to `main_hcs_worker.log` in the user log dir instead of beside the acquisition; and concurrent runners compute an identical filename with `replace_existing=True`, clobbering each other.
8. **The canonical acquisition record is free text scraped by regex** — `software/tools/analyze_acquisition_logs.py:100-189` extracts metrics with ~15 regexes coupled to exact log wording; image count is derived by *counting* `Stopping name=send_trigger` lines.

Open items the report could not verify are enumerated at `recon-logging.md` §9 and must be carried into requirements as explicit unknowns rather than silently resolved.
