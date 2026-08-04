# Recon: System-Wide Logging Architecture

Read-only reconnaissance of logging across the Squid repo.
Working tree: `/Users/jamie.zaikov/Projects/Squid`, branch `master`, HEAD `e34dec3d`.
All paths below are relative to the repo root unless absolute.

**Evidence convention:** every claim carries a `file:line`. Statements derived by reasoning
rather than read directly from code are prefixed **[INFERENCE]**. Things that could not be
verified are collected in §9 rather than asserted anywhere else.

---

## 0. Headline

- **One framework, one hub.** All real logging goes through `software/squid/logging.py`, a thin
  wrapper over stdlib `logging` rooted at logger name `"squid"` (`software/squid/logging.py:11`).
- **No loguru, no `dictConfig`/`fileConfig`, and no `basicConfig` in production code.** Verified by
  repo-wide grep: the only `basicConfig` call sites are `software/tools/benchmark_plate_view.py:20`
  and a fallback branch in `software/tools/migrate_acquisition_configs.py:70`, both dev tools.
- **The main log is `<platformdirs user_log_dir>/main_hcs.log`**, attached at
  `software/main_hcs.py:95`.
- **Logging is entirely unstructured free text.** There is no JSON-lines log and no structured
  event stream anywhere. The structured artifacts that exist (CSV/JSON/YAML) are *records*, not
  logs — see §5.
- **`software/fluidics_v2/` is an empty, uninitialized git submodule in this working tree**, so it
  contributes no logging code at all here — see §7.

---

## 1. Logger configuration

Everything in this section lives in `software/squid/logging.py`.

| Concern | Location | Detail |
|---|---|---|
| Root logger name | `:11` | `_squid_root_logger_name = "squid"` |
| Format string | `:12-15` | `%(asctime)s.%(msecs)03d - %(thread_id)d - %(name)s - %(levelname)s - %(message)s (%(filename)s:%(lineno)d)` |
| Date format | `:15` | `%Y-%m-%d %H:%M:%S` (millisecond suffix appended by the `.%(msecs)03d` in the format, so the separator is `.` not the stdlib default `,` — rationale documented at `:39-40`) |
| Public format aliases | `:18-19` | `LOG_FORMAT`, `LOG_DATEFORMAT` — consumed by `software/control/widgets.py:16670` |
| Colored console formatter | `:23-46` | `_CustomFormatter`; per-level ANSI colors (GRAY debug/info, YELLOW warning, RED error, BOLD_RED critical) at `:31-37`; pre-built per-level `Formatter` map at `:41-43` |
| `thread_id` injection filter | `:49-52` | `record.thread_id = threading.get_native_id()`. **This is the only context enrichment that exists** — no operator, mode, experiment ID, or request source. |
| Console handler | `:55-57` | `StreamHandler()` (stdlib default stream is `sys.stderr`), + thread_id filter + colored formatter |
| Handler/logger levels | `:63-65` | Console handler level `INFO`; the `squid` logger level `DEBUG`. Comment at `:59-62` explains the split: logger permissive so individual handlers can differ. |
| **Import-time side effect** | `:55-65` | The console handler is constructed and attached **at module scope**. Merely importing `squid.logging` anywhere installs stderr logging. Deliberate — rationale at `:59-61`. |
| `get_logger(name)` | `:68-78` | `getLogger("squid")` when `name is None`, else `getLogger("squid").getChild(name)` |
| `set_stdout_log_level(level)` | `:84-99` | Iterates the squid root's handlers and **skips `logging.FileHandler` instances** (`:97-98`), so file sinks stay pinned at their own level regardless of console verbosity. Docstring at `:85-92` states this is the only sanctioned way to change squid log level. |
| Crash-hook registration | `:102-156` | `register_crash_handler()` replaces `sys.excepthook` (`:154`), `threading.excepthook` (`:155`), and `sys.unraisablehook` (`:156`); wrappers at `:121`, `:129`, `:140` each guard against the handler itself raising (`:124-125`, `:135-136`, `:146-147`) |
| Uncaught-exception logging | `:159-168` | `setup_uncaught_exception_logging()` → routes all three hooks to `logger.exception("Uncaught Exception!")` (`:166`), with `call_existing_too=False` (`:168`) |
| Default log directory | `:171-172` | `platformdirs.user_log_path("squid", "cephla")` |
| Rotating file sink factory | `:175-212` | See §2 |
| Plain file sink factory | `:215-248` | `add_file_handler()` → `logging.FileHandler(abs_path, encoding="utf-8", errors="replace")` (`:241`), level param default `DEBUG` (`:215`), same baseline formatter (`:243`) + thread_id filter (`:244`); attached to the **squid root** (`:247`) and returned so the caller can detach it |
| Sink teardown | `:251-271` | `remove_handler()` — `removeHandler` then `close()`, each independently guarded |
| Sink discovery | `:274-285` | `get_current_log_file_path()` returns the `baseFilename` of the **first** `FileHandler`/`BaseRotatingHandler` on the squid root (`:282-284`). Load-bearing for the worker-log bug in §6/§8. |
| In-memory buffering sink | `:288-366` | `BufferingHandler`; `MAX_BUFFERED_MESSAGES = 1000` (`:321`), default `min_level=WARNING` (`:323`), bounded `queue.Queue` (`:331`), lock-protected `dropped_count` (`:333`, `:337-341`), drops on `queue.Full` (`:348-350`). Fork-safety and thread-safety documented at `:295-306`. |

### Where configuration is actually wired up

**Exactly one place** — `software/main_hcs.py`:

- `:16` — `squid.logging.setup_uncaught_exception_logging()`, called immediately after
  `import squid.logging` at `:14` and **before** the app-specific imports at `:19-27`.
- `:88` — `log = squid.logging.get_logger("main_hcs")`
- `:90-93` — `--verbose` flag (declared `:47`) ⇒ `set_stdout_log_level(logging.DEBUG)`
- `:95-97` — `add_file_logging(f"{get_default_log_directory()}/main_hcs.log")`; on failure logs an
  error and **`sys.exit(1)`**. File logging is therefore a hard startup requirement.
- `:99` — first log line is the git repo state (`control.utils.get_squid_repo_state_description()`)

Ordering note: the single-instance lock is acquired at `:63` *before* file logging is set up, and
the comment at `:64-65` states this is deliberate so a losing second instance cannot interleave log
output or race the config migration.

**No other entry point configures file logging.** Verified by grepping all callers of
`add_file_logging` / `add_file_handler`: besides `main_hcs.py:95`, the only production callers are
`software/control/core/multi_point_controller.py:344` and
`software/control/core/job_processing.py:952`. `software/mcp_microscope_server.py`,
`software/acquisition_watchdog/`, and the `fluidics/` subproject all run with no file sink.

### Logger naming — two conventions plus a systematic wart

- **Module style:** `get_logger(__name__)` — e.g. `software/control/microscope.py:35` yields
  `squid.control.microscope`. Correct and hierarchical.
- **Class style dominates:** `get_logger(self.__class__.__name__)`, ~45 sites. Examples:
  `software/control/microscope_control_server.py:260`, `software/control/microcontroller.py:127`,
  `software/squid/abc.py:249` and `:421`, `software/control/utils.py:542` and `:599`, plus ~25 in
  `software/control/widgets.py` (`:180`, `:693`, `:1065`, `:2714`, … `:16457`). These produce
  **flat** names such as `squid.MultiPointController`, `squid.JobRunner`, `squid.Timer`.
  Consequence: there is effectively no hierarchy below `squid.`, so per-subsystem level control or
  filtering by logger name is not possible.
- **Double-prefix defect** for modules that live *inside* the `squid` package: `get_logger(__name__)`
  where `__name__` already begins with `squid.` produces `squid.squid.*`, because `get_logger`
  unconditionally calls `.getChild(name)` (`software/squid/logging.py:76`).
  Verified by execution (`logging.getLogger('squid').getChild('squid.slack').name` →
  `squid.squid.slack`). Affected sites: `software/squid/slack.py:15`,
  `software/squid/acquisition_state.py:20`, `software/squid/camera/settings_cache.py:26`,
  `software/squid/stage/pi.py:25`, `software/squid/stage/utils.py:10` (passes `__package__`),
  `software/squid/logging.py:81` itself. Functionally harmless (still routed under `squid.`), but it
  corrupts name-based filtering.

---

## 2. The main log

**Identity: `<platformdirs user_log_path("squid","cephla")>/main_hcs.log`**

Resolved per platform (from `platformdirs` semantics, path template built at
`software/squid/logging.py:172` and joined at `software/main_hcs.py:95`):

- Linux: `~/.local/state/squid/log/main_hcs.log`
- macOS: `~/Library/Logs/squid/main_hcs.log`
- Windows: `%LOCALAPPDATA%\cephla\squid\Logs\main_hcs.log`

**Created by:** `software/main_hcs.py:95` → `add_file_logging()` →
`software/squid/logging.py:196-198`:

```
RotatingFileHandler(abs_path, maxBytes=0, backupCount=25, encoding="utf-8", errors="replace")
```

- Handler level `DEBUG` (`:199`), and `set_stdout_log_level` refuses to touch it (`:97-98`), so the
  main log always captures everything the `squid` logger accepts.
- UTF-8 is forced with `errors="replace"`; comment at `:194-195` records that Windows did not
  default to UTF-8.
- Attached to the **squid root logger** (`:206`), so it receives records from every logger under
  `squid.*` in every thread of the main process.

**Rotation policy: launch-based, not size- or time-based.**
`maxBytes=0` disables size-triggered rollover. Instead `add_file_logging` records whether the file
already existed (`:187-189`) and force-calls `doRollover()` after attaching (`:208-210`). Comment at
`:193` confirms the intent: "don't worry about rollover after a certain size or time. Just get a new
file per call." With `backupCount=25` the result is **one log file per process launch, 25 previous
launches retained** as `main_hcs.log.1` … `main_hcs.log.25`.

**Duplicate-attachment guard:** `:178-185` scans for an existing `BaseRotatingHandler` on the same
absolute path and either removes it (`replace_existing=True`) or logs an error and returns `False`.

**What reaches it:** all `squid.*` records — GUI (`software/control/gui_hcs.py:619`), microscope
(`software/control/microscope.py:35`, `:445`), cameras, stage, microcontroller
(`software/control/microcontroller.py:25`, `:127`), control server
(`software/control/microscope_control_server.py:260`), acquisition
(`software/control/core/multi_point_worker.py:57`, `:87`), timing reports
(`software/control/utils.py:542`), `[MEM]` memory lines
(`software/control/core/memory_profiler.py:346`, `:407`), and uncaught tracebacks via the three
hooks. What does **not** reach it is enumerated in §4.

---

## 3. Full sink inventory

### 3a. Text log sinks

| Sink | Path / destination | Writer (file:line) | Format | To main log? |
|---|---|---|---|---|
| Console | `sys.stderr`, ANSI-colored, INFO+ | `software/squid/logging.py:55-65` (import-time) | baseline free text + color | n/a (is a peer sink) |
| **Main log** | `<user_log_dir>/main_hcs.log` (+`.1`–`.25`) | `software/main_hcs.py:95` → `software/squid/logging.py:196` | baseline free text | **is** the main log |
| **Per-acquisition log** | `{base_path}/{experiment_ID}/acquisition.log` | `software/control/core/multi_point_controller.py:344`; started `:701`, stopped `:860` and `:965`; gated by `software/control/_def.py:836` | baseline free text | Yes — attached to squid root, so records land in *both* |
| **Worker subprocess log** | `<user_log_dir>/main_hcs_worker.log` (see §6) | `software/control/core/job_processing.py:952` | baseline free text | No — separate process, separate file |
| GUI warning panel | in-memory only, WARNING+ | attach `software/control/gui_hcs.py:2641-2642`, detach `:2657`; consumer `software/control/widgets.py:16712`, `:16744` | formatted string tuples | Yes (peer handler on same logger) |
| Qt-signal log handler | in-memory only, WARNING+ | `software/control/widgets.py:16655-16682` (`QtLoggingHandler`) | baseline free text via Qt signal | Yes (peer handler) |
| Tecan XCalibur pump debug log | `{debug_log_path}/xcaliburd_debug.log` | `fluidics/software/fluidics/control/tecancavro/models.py:118-127` | `%(asctime)s %(levelname)s %(message)s`, no rotation | **No** — separate logger `XCaliburD` (`:121`) |
| uvicorn access/error log | stderr only | `fluidics/software/server.py:399-400` (`uvicorn.run`, no `log_config` argument) | uvicorn defaults | **No** — `uvicorn.*` loggers, outside `squid.*` |
| systemd journal (watchdog, Linux) | journald | `software/acquisition_watchdog/systemd/squid-acquisition-watchdog.service:12-15` | captured stderr | No file sink at all |

Per-acquisition log lifecycle detail (`software/control/core/multi_point_controller.py:333-359`):
guarded by the `ENABLE_PER_ACQUISITION_LOG` flag (`:334`), idempotent (`:336-337`), requires both
`base_path` and `experiment_ID` (`:338-339`), attached with `replace_existing=True` and level
`DEBUG` (`:344-346`), and both start and stop wrap in `try/except` + `self._log.exception`
(`:347-349`, `:356-359`). Because the handler goes on the squid **root**, this file captures *all*
squid logging for the run's duration, not only acquisition messages.

### 3b. Structured record artifacts (telemetry, not logs)

Per-acquisition, written into `{base_path}/{experiment_ID}/`:

| Artifact | Writer (file:line) | Format | To main log? |
|---|---|---|---|
| `acquisition parameters.json` (filename contains a space) | `software/control/core/multi_point_controller.py:501-503` | JSON, single object, no indent | No |
| `acquisition.yaml` | `software/control/core/multi_point_controller.py:156` (builder `:51`, invoked `:888`) | YAML, full run parameters | No |
| `acquisition_channels.yaml` | `software/control/core/config/repository.py:982` via `software/control/core/multi_point_controller.py:460` | YAML (pydantic dump) | No |
| `coordinates.csv` (planned positions) | `software/control/core/multi_point_controller.py:750` | CSV: `region, x (mm), y (mm), z (mm)` (`:742`) | No |
| `{timepoint}/coordinates.csv` (**actual** stage/timing trace) | `software/control/core/multi_point_worker.py:757`; abort path `:1702`; schema `:805-813` | CSV: `region, fov, z_level, x (mm), y (mm), z (um), time` (+ `z_piezo (um)` when piezo in use); `time` formatted `%Y-%m-%d_%H-%M-%S.%f` (`:813`) | No |
| `.done` sentinels | `software/control/utils.py:193`, called from `software/control/core/multi_point_controller.py:1053` and `software/control/core/multi_point_worker.py:787` | zero-byte marker | No |
| `{region_id}_focus_camera.bmp` | `software/control/core/multi_point_worker.py:1220` | image, written only in the laser-AF `except` path — i.e. failure telemetry | No |

Global / cross-run:

| Artifact | Path | Writer (file:line) | Format | To main log? |
|---|---|---|---|---|
| **Watchdog heartbeat** `run.json` | `platformdirs.user_state_path("squid","cephla")/watchdog/run.json`, override `$SQUID_WATCHDOG_STATE_DIR` (`software/squid/acquisition_state.py:32`, `:38-39`) | atomic write `software/squid/acquisition_state.py:42-56`; started `software/control/core/multi_point_controller.py:911`, beat `software/control/core/multi_point_worker.py:443`, terminal `:570` | JSON single object: `schema_version, run_id, experiment_id, machine, pid, config_path, output_path, started_at, heartbeat_at, progress{}, expected{}, status, reason, ended_at, stats{}`. Heartbeat interval `HEARTBEAT_INTERVAL_S = 5.0` (`:23`) | No |
| Watchdog alert dedupe `alerted.json` | same watchdog dir (`software/acquisition_watchdog/monitor.py:55`) | `software/acquisition_watchdog/monitor.py:65-69` | JSON array of run IDs — plain array, **not** JSONL | No |
| `frames.csv` (live/manual recording) | `{base_path}/{experiment_ID}/frames.csv` | header `software/control/core/core.py:290-293`, rows `:211-221`, closed in `stop_experiment` `:334` | CSV: `frame_id, timestamp_iso, channel, exposure_ms, gain, illumination_intensity, file` | No |
| `track.csv` (tracking) | per tracking run | opened `software/control/core/core.py:707`, header `:708`, rows `:808-823`, flush every 100 frames `:825` | CSV, hand-concatenated — header/row mismatch, see §8 | No |
| `metadata.txt` (tracking) | per tracking run | `software/control/core/core.py:701-704` | free text `key: value` | No |
| Zarr `_squid` attributes | `zarr.json` / `.zattrs` in the store | built `software/control/core/zarr_writer.py:606`; finalize `:768` (`acquisition_complete=True`), abort `:801` (`aborted=True`) | JSON embedded in zarr metadata; doubles as the run completion record | No |
| OME-TIFF sidecar metadata | `{tempdir}/squid_ome_{sha1}_metadata.json` | path `software/control/core/utils_ome_tiff_writer.py:53`, write `:63`; stale-file GC `software/control/core/job_processing.py:796-801` | JSON | No |
| Embedded TIFF `ImageDescription` | inside `{region}_{fov}_stack.tiff` | `software/control/core/job_processing.py:190` | JSON inside the image file; includes `x_mm, y_mm, z_mm, time, z_piezo (um)` | No |
| Spectrometer trace | `{base}/{experiment_ID}/{folder_ID}/{file_ID}.csv` | `software/control/core_usbspectrometer.py:118` (`np.savetxt`) | headerless CSV | No |
| Stage position snapshot | `cache/last_coords.txt` | `software/squid/stage/utils.py:53` | single CSV-ish line `x_mm,y_mm,z_mm`, last-write-wins (a snapshot, **not** a trace) | No |

User-initiated exports (arbitrary path via `QFileDialog`):

| Artifact | Writer (file:line) | Format |
|---|---|---|
| Focus-map points (the autofocus telemetry dump) | `software/control/widgets.py:10947` (`_write_focus_points_csv`), invoked `:10984`; reader `:10959` | CSV: `Region_ID, X_mm, Y_mm, Z_um` |
| Location list | `software/control/widgets.py:6858` | CSV: `x (mm), y (mm), z (mm), ID, i, j, k` |
| Per-objective scan coordinates | `software/control/widgets.py:9210` | CSV: `region, x (mm), y (mm)` |
| **Fluidics status log** | `software/control/widgets.py:10278-10283` (`save_log`) | free text `.txt`, dump of the on-screen pane |
| Workflow runner log | `software/control/widgets_workflow.py:831` | free text `.txt`, default name `workflow_log_%Y%m%d_%H%M%S.txt` |

### 3c. Firmware / serial — no on-disk dumps exist

- `software/control/microcontroller.py` performs **zero file writes**. All RS232 traffic goes
  through `self._serial.write` (`:498`, `:1455`, `:1501`). Protocol anomalies surface only as log
  records, e.g. the bad-checksum warning at `:1558`, which lands in the main log as free text.
- `software/control/firmware_sim_serial.py` only *reads* a file (`:53`); its `write()` at `:430` is
  the in-memory simulated UART.
- **There is no packet trace, command trace, or serial dump file anywhere in the repo.**

### 3d. Crash dumps — none exist

No call to `faulthandler.enable()`, no `.dmp`/core-file writer, no traceback-to-file writer.
Every traceback path terminates in a logger call (`software/squid/logging.py:121-168`;
`software/control/microscope_control_server.py:384`, `:808`, `:1274`, `:1549`;
`software/control/celesta.py:52`). Two paths bypass the log files entirely, printing to bare stderr:
`software/control/widgets.py:13578`, `:13600`, `:13611` and `software/scripts/run_acquisition.py:200`,
`:476` use `traceback.print_exc()`.

**[INFERENCE]** Therefore a segfault or OOM-kill inside a camera/vendor SDK leaves no artifact
beyond a truncated `main_hcs.log`/`acquisition.log` plus the stale `run.json` breadcrumb the
watchdog later reads. This follows from the absence of any dump writer, but has not been observed.

---

## 4. Sinks that BYPASS the main log

This is the section with the most operational consequence.

### 4a. Loggers created outside the `squid.*` hierarchy — records reach **no log file**

These modules call `logging.getLogger(__name__)`, producing names like `control.widgets` and
`control.models.acquisition_config`. Those sit on the **unconfigured Python root logger**, which has
no handler attached anywhere in production code. **[INFERENCE — stdlib semantics]** records at
WARNING+ therefore fall through to Python's `lastResort` handler (bare, unformatted, stderr) and
records below WARNING are discarded outright; either way they never reach `main_hcs.log` or
`acquisition.log`.

- `software/control/widgets.py:13`
- `software/control/modbus_rtu.py:11`
- `software/control/default_config_generator.py:33`
- `software/control/models/acquisition_config.py:32`
- `software/control/models/confocal_config.py:16`
- `software/control/models/filter_wheel_config.py:14`
- `software/control/models/illumination_config.py:17`
- `software/control/models/hardware_bindings.py:17`
- `software/control/models/camera_registry.py:14`

The entire `control/models/` config-validation layer is thus invisible in the logs. Note the
inconsistency: two classes in the same `widgets.py` file do it correctly, via
`logging.getLogger("squid." + self.__class__.__name__)` at `software/control/widgets.py:15441` and
`:15632`.

### 4b. The watchdog has no log file, and on Windows no log at all

- Loggers: `software/acquisition_watchdog/monitor.py:14` and `__main__.py:33`, both
  `squid.logging.get_logger("acquisition_watchdog")` → `squid.acquisition_watchdog`. So it *is*
  inside the hierarchy — but nothing in the package ever calls `add_file_logging`/`add_file_handler`
  (verified by grep), so its **only** sink is the inherited stderr console handler.
- Linux: `systemd/squid-acquisition-watchdog.service` sets `Type=simple` (`:12`),
  `ExecStart=/usr/bin/python3 -m acquisition_watchdog` (`:14`), `Restart=always` (`:15`), and
  notably **no `StandardOutput=`/`StandardError=`/`SyslogIdentifier=`**. **[INFERENCE — systemd
  defaults]** stderr is therefore captured by journald; the README documents retrieval via
  `journalctl --user -u squid-acquisition-watchdog -f`.
- Windows: `windows/install.ps1:10-13` registers the task with `-Execute "pythonw.exe"`.
  **[INFERENCE — `pythonw.exe` semantics]** `pythonw` has no console and discards stdout/stderr, so
  on Windows the watchdog's logging is silently dropped in full, with no file sink to fall back on.
  Only Task Scheduler's own task-level history survives.
- The watchdog also never calls `setup_uncaught_exception_logging()` (only `main_hcs.py:16` does),
  so an uncaught exception escaping the poll loop is not logged through the framework. The loop does
  self-guard at `monitor.py:120-123` (`_log.exception`).
- `software/acquisition_watchdog/alerts.py` and `config.py` contain **no logging at all**, and
  `config.py:38-45` swallows every read error with a bare `except Exception` returning a default
  `SlackConfig` — a misconfigured or unreadable Slack settings file produces no record anywhere.

### 4c. The fluidics hardware layer

See §7 — the largest bypass by volume.

### 4d. Other bypasses

- **`software/mcp_microscope_server.py` — zero logging.** No `import logging`, no logger, no print.
  It is a stdio MCP server (`:186-187`), and **[INFERENCE]** stray stdout would corrupt the JSON-RPC
  stream, which plausibly explains the deliberate silence. Errors are returned as JSON payloads
  (`:76-80`) and otherwise dropped. There is no record of MCP tool calls on either side.
- **Commands received by the TCP control server are not logged.**
  `software/control/microscope_control_server.py:374-375` parses `command`/`params` with no log
  statement; connection acceptance is DEBUG-only (`:319`, i.e. invisible at the default INFO console
  level, though still captured by the DEBUG file handlers). Only failures are logged (`:336`, `:338`,
  `:384`, `:391`).
- **Workflow subprocess output is re-logged, not tee'd.**
  `software/control/workflow_runner.py:424` spawns the subprocess and `:431` re-emits each line at
  `DEBUG` (`f"Script output: {line}"`). It does reach the main log, but only at DEBUG and reformatted
  — the original stream is not preserved. There is no dedicated workflow log file.
- **`software/tools/benchmark_plate_view.py:20-26`** calls `logging.basicConfig()`, attaching a
  handler to the Python **root**. **[INFERENCE — stdlib propagation]** `squid.*` records propagate to
  the root by default, so this dev tool produces duplicated console output. Dev-only, not in the
  application path.

---

## 5. Structured vs unstructured

**Logging: 100% unstructured.** Every handler in the repo uses either the baseline free-text format
(`software/squid/logging.py:12-15`) or, in the one non-squid case, an even simpler free-text format
(`fluidics/.../tecancavro/models.py:124`). There is **no JSON formatter, no JSON-lines log, no
metrics/StatsD/Prometheus exporter, and no remote log shipping** anywhere in the repo.

**Structured data does exist, but as records rather than logs** — the CSV/JSON/YAML/zarr artifacts
inventoried in §3b. None of them flow through the logging framework, and none are appended to.

Notably, **append-mode writing does not occur anywhere**: no `open(..., "a")` exists in the tree.
Time-series accumulation is achieved either by holding a handle open for the run (`frames.csv`,
`track.csv`) or by re-dumping a DataFrame at the end (`coordinates.csv`).

### The canonical acquisition record is free text scraped by regex

`software/tools/analyze_acquisition_logs.py:100` (`parse_acquisition_log`) reads
`acquisition.log` as text and extracts metrics with ~15 regexes tightly coupled to exact log
message wording:

- `Time taken for acquisition:\s+([\d.]+)` (`:107`)
- `Time taken for acquisition/processing:\s+([\d.]+)` (`:112`)
- `total time for acquisition \+ processing \+ reset:\s+([\d.]+)` (`:117`)
- `num fovs:\s+(\d+)` (`:124`), `num regions:\s+(\d+)` (`:129`) — emitted at
  `software/control/core/multi_point_controller.py:752-754`
- `Stopping name=send_trigger with elapsed=([\d.]+)` (`:134`) — **image count is derived by counting
  these lines**; the message originates at `software/control/utils.py:565`
- output-format sniffing on literals `ZARR_V3 output` / `SaveOMETiffJob` / `OME-TIFF` /
  `SaveImageJob` / `INDIVIDUAL_IMAGES`, plus `compression=(\w+)` (`:139-153`)
- timer summary block `^\s+(\S[^:]+):\s+\(N=(\d+),\s+total=([\d.]+)\s+\[s\])` (`:171`) — produced by
  `software/control/utils.py:571`/`:608` and dumped at
  `software/control/core/multi_point_worker.py:561`, `:563`
- `\[MEM\] ACQUISITION START:.*total=([\d.]+)MB`, `sampled_peak=([\d.]+)MB` (`:176-189`) — produced
  by `software/control/core/memory_profiler.py:350`, `:513`, `:530`, `:635`

It then also reads `acquisition parameters.json` (`:233`), `acquisition.yaml` (`:234`), and zarr
`attributes._squid` (`:267-283`).

**[INFERENCE]** Any rewording of those log messages silently breaks the analyzer — the coupling is
textual and unversioned, with no test asserting the message strings (see §9 for what I did not
verify here).

### Timing and memory instrumentation (log-embedded metrics)

- `TimingManager` / `Timer` — `software/control/utils.py:530-620`. Logger `squid.Timer` (`:542`).
  Start/stop at DEBUG (`:556`, `:566`), double-start warning `:554`, stop-without-start error `:560`.
  Aggregate report string built at `:594` (`N=`, `total=`, `mean=`, `median=`, `min/max=`).
- Memory profiler — `software/control/core/memory_profiler.py`. Loggers `squid.MemoryProfiler`
  (`:113`, `:154`, `:346`, `:697`) and `squid.MemoryMonitor.{process_name}` (`:407`). `[MEM]` lines at
  `:350`, `:354`, `:513`, `:530`, `:635`; `[GC]` line at `:704`. Default sampling interval 200 ms
  (`:382`, validated `:400-401`). Level is caller-selectable via the `level` parameter (`:335`,
  dispatch `:358-362`).

Both are metrics **embedded in free-text log lines**, which is precisely why the analyzer in
`tools/` must regex them back out.

---

## 6. Concurrency

### Threads — shared handlers, no funnel, and none needed

All threads in the main process log to the same `squid` root logger and its handler set.
**[INFERENCE — stdlib semantics]** `logging.Handler` acquires a per-handler lock around `emit`, so
interleaving is safe without any queue indirection. The `thread_id` filter
(`software/squid/logging.py:49-52`) is the only means of attributing a line to a thread.

Threads that log:

- `software/control/microcontroller.py:675` — `read_received_packet` daemon thread
- `software/control/microcontroller.py:1005` — heartbeat daemon thread (documented `:973`)
- `software/control/processing_handler.py:83`, `:87` — processing and upload queue threads, fed by
  `queue.Queue` at `:31` and `:43`
- `software/control/core/multi_point_worker.py:714` — job-runner shutdown daemon thread
- `software/control/core/memory_profiler.py` — sampler thread, `_stop_event.wait` at `:574`
- `software/control/console.py:195` — `ConsoleThread` (QThread)

`MultiPointWorker` (`software/control/core/multi_point_worker.py:67`) is a plain class driven from a
Qt thread; it uses module logger `squid.control.core.multi_point_worker` (`:57`) plus instance logger
`squid.MultiPointWorker` (`:87`).

Two handlers are explicitly designed for cross-thread delivery:
`BufferingHandler` via a thread-safe `queue.Queue` (documented `software/squid/logging.py:304-306`),
and `QtLoggingHandler` via a Qt signal (documented `software/control/widgets.py:16657-16658`).

### Processes — per-process files, **no `QueueHandler`/`QueueListener`**

`JobRunner` is a `multiprocessing.Process` (`software/control/core/job_processing.py:759`,
`self.daemon = True` at `:777`). There is no queue-based log funnel anywhere in the repo (verified by
grep: no `QueueHandler`, no `QueueListener`). Instead each subprocess opens its **own** file in
`run()` (`software/control/core/job_processing.py:931-955`):

1. `:936-944` — read `SQUID_WORKER_LOG_LEVEL` from the environment, default `INFO`, apply via
   `set_stdout_log_level`.
2. `:948-952` — derive `f"{base}_worker{ext}"` from `self._log_file_path` and call
   `add_file_handler(worker_log_path, replace_existing=True, level=DEBUG)`.
3. `:953-955` — create logger `squid.JobRunner` and log the PID plus resolved worker log path.

The parent supplies `_log_file_path` by calling `get_current_log_file_path()` at
`software/control/core/multi_point_worker.py:256` and passing it into the constructor
(`software/control/core/job_processing.py:781`).

**Confirmed defect — the worker log lands in the wrong directory.**
`get_current_log_file_path()` returns the **first** matching handler
(`software/squid/logging.py:282-284`), and `RotatingFileHandler` is a subclass of `FileHandler`, so
the main-log rotating handler matches before the per-acquisition handler. The comment at
`:949-950` ("Use a separate file for the worker to avoid multiprocess file write conflicts") shows
the separation was intended, but the resolved path is
`<user_log_dir>/main_hcs_worker.log`, **not** a file beside the acquisition it belongs to.

I verified this by executing the exact handler-selection logic against a replica handler stack
(`StreamHandler`, `RotatingFileHandler(main_hcs.log)`, `FileHandler(acquisition.log)`):
`get_current_log_file_path` → `.../main_hcs.log`, `isinstance(Rotating, FileHandler)` → `True`,
derived worker path → `.../main_hcs_worker.log`. The result is order-independent: the rotating
handler is added first (`software/main_hcs.py:95`) and the acquisition handler last
(`software/control/core/multi_point_controller.py:701`), so the rotating handler always wins.

**Second defect — concurrent workers overwrite one another.** The derived name is not qualified by
job class, and `replace_existing=True` is passed (`:952`). The design comment at
`software/control/core/multi_point_worker.py:248-250` states one `JobRunner` is created per job
class, so **[INFERENCE]** two or more concurrently running runners each compute the identical
`main_hcs_worker.log` path and clobber each other's file.

**Fork safety of the in-memory handler** is explicitly handled:
`software/squid/logging.py:295-303` documents that a forked child inherits an *isolated copy* of the
`queue.Queue`, accumulates with no consumer, and is bounded at 1000 entries (`:321`) so it cannot
grow without limit.

**Shutdown ordering:** `shutdown()` (`software/control/core/job_processing.py:902-928`) sets the
event, sends a `None` sentinel, joins with timeout, then `terminate()`s if still alive (`:916-918`).
**[INFERENCE]** `terminate()` sends SIGTERM without running handler `close()`, so a worker killed on
the timeout path may lose buffered log lines. Not observed.

---

## 7. `fluidics_v2` logging specifically

### 7a. The directory is empty in this working tree

`software/fluidics_v2/` is a registered but **uninitialized git submodule**:

- `.gitmodules:1-3` — `path = software/fluidics_v2`, `url = https://github.com/Alpaca233/fluidics_v2.git`
- `git submodule status` → `-79c29140980b1232a0f04fd6915d05c3d5557f84 software/fluidics_v2`
  (the leading `-` means not checked out)
- `git ls-files -s software/fluidics_v2` → `160000 79c2914… 0` (gitlink, no tracked contents)
- `ls -la software/fluidics_v2/` → empty directory
- Repo-wide grep for `logging`/`logger`/`print(` under `software/fluidics_v2` returns nothing

**So `software/fluidics_v2` contributes no logging code to this checkout at all**, and no claim about
its internal logging can be made from this working tree. This directly blocks the scope decision
recorded at `.specs/features/fluidics-logging-architecture/scope.md` (decision O2, "`software/fluidics_v2/`
only"). Resolving it requires `git submodule update --init software/fluidics_v2`.

`software/pyproject.toml:14` excludes `^/fluidics_v2/` from `black`, confirming it is treated as
vendored third-party code.

### 7b. The import bridge that expects it

`software/control/fluidics.py` is written against that submodule:

- `:6` — `sys.path.append("fluidics_v2/software")` (relative to CWD, not to the module)
- `:8-16` — imports `fluidics.control.controller`, `.syringe_pump`, `.selector_valve`, `.disc_pump`,
  `.temperature_controller`, `fluidics.merfish_operations`, `.open_chamber_operations`,
  `.experiment_worker`, `fluidics.control._def`

**[INFERENCE]** With the submodule empty, these imports cannot resolve, so `control/fluidics.py` is
unimportable in this checkout. I did not attempt the import to confirm (see §9).

### 7c. How the bridge logs — `print()`, plus a thin optional callback

`software/control/fluidics.py` **creates no logger.** Grep for `logging`/`logger` in that file
returns nothing. Instead:

- `:58-61` — the four default worker callbacks are bare `print()` lambdas:
  `update_progress`, `on_error`, `on_finished`, `on_estimate`
- `:88` — bare `print(self.available_port_names)` during config load
- `:63` — an optional `log_callback`, fired at only **three** sites: `:264` ("Running sequences
  before imaging"), `:271` ("Running sequences after imaging"), `:305` ("Running fluidics round for
  Probe Port …")

The GUI wires that callback to a Qt signal at `software/control/widgets.py:9931`
(`self.fluidics.log_callback = self.log_message_signal.emit`), which lands in
`FluidicsWidget.log_status` (`software/control/widgets.py:10269-10276`). That method appends
`[hh:mm:ss] message` to an on-screen pane (`:10271`) **and** mirrors to `self._log.info(message)`
(`:10276`), where `self._log` is `squid.FluidicsWidget` (`:9927`).

**Net for the bridge: only those three messages reach the main log.** Everything else the fluidics
layer says goes to `print()`. **[INFERENCE — stdlib]** `print()` writes to `sys.stdout` while the
squid console handler writes to `sys.stderr`, and nothing in the repo redirects stdout into the
logging framework (verified: no `sys.stdout =` reassignment, no `contextlib.redirect_stdout` in the
application path), so those messages are captured by no handler and land in no file.

The on-screen pane's contents are recoverable only through a **manual** GUI export,
`software/control/widgets.py:10278-10283` ("Save Fluidics Log" → user-chosen `.txt`).

### 7d. The other fluidics tree, for orientation

The top-level `fluidics/` directory is **untracked and is its own git repository** (`fluidics/.git`
exists; it appears as `?? fluidics/` in `git status`). Per
`.specs/features/fluidics-logging-architecture/scope.md` decision O2 and boundary D1 it is out of
scope, but it is the only fluidics code physically present, so its logging posture is worth one
paragraph:

- **`print()`-based throughout.** Counts by file: `fluidics/software/run_sequences.py` 5,
  `fluidics/software/fluidics/control/controller.py` 6,
  `.../control/temperature_controller.py` 5, `.../control/syringe_pump.py` 3,
  `.../control/selector_valve.py` 2, `.../control/tecancavro/transport.py` 2,
  `.../control/disc_pump.py` 1, `fluidics/software/gui.py` 4, `fluidics/software/list_controllers.py` 3,
  `fluidics/software/convert_config.py` 2, `fluidics/software/server.py` 1,
  `.../merfish_operations.py` 1, `.../open_chamber_operations.py` 1, `.../sequence_utils.py` 1.
- **One real logger, fully isolated:** `fluidics/software/fluidics/control/tecancavro/models.py:121`
  creates `logging.getLogger('XCaliburD')` and attaches a `FileHandler` to
  `{debug_log_path}/xcaliburd_debug.log` (`:123`), formatter `%(asctime)s %(levelname)s %(message)s`
  (`:124`), level DEBUG (`:127`), **no rotation**. Only active when `initDebugLogging` is called and
  `self.debug` is set (guard at `:133`). Outside `squid.*`.
- **`fluidics/software/server.py`** is the repo's only FastAPI/uvicorn service (`:42`, `:267`,
  `uvicorn.run` at `:399-400`). It creates no logger and passes no `log_config`, so only uvicorn's
  built-in defaults apply (stderr, no file). Its one status line is a bare `print()` at `:251`.

### 7e. Verdict

**Fluidics logging is not unified with the main system log.** In the *only* fluidics code present in
this tree, essentially all diagnostics go to raw stdout or to a standalone unrotated
`xcaliburd_debug.log`. Via the bridge, exactly three messages per fluidics round reach
`main_hcs.log`. Whether the `fluidics_v2` submodule behaves the same way is **unverified** (§9).

---

## 8. Gaps, dead code, and stubs

1. **Worker log misrouted and self-clobbering** — §6. `software/control/core/job_processing.py:948-952`
   + `software/control/core/multi_point_worker.py:256`. Lands in the user log dir instead of beside
   the acquisition; concurrent runners share one filename with `replace_existing=True`.
2. **~9 modules log into a void** — §4a. The whole `control/models/` config-validation layer plus
   `control/widgets.py:13` and `control/modbus_rtu.py:11` use `logging.getLogger(__name__)`, so their
   records reach no log file.
3. **`squid.squid.*` double-prefixed logger names** — §1, caused by
   `software/squid/logging.py:76` unconditionally calling `.getChild(name)`. Affects 6 sites.
4. **Flat logger namespace** — ~45 sites use `get_logger(self.__class__.__name__)`, so there is no
   hierarchy below `squid.` and no per-subsystem level control.
5. **Watchdog: no log file; on Windows, no log at all** — §4b.
   `software/acquisition_watchdog/windows/install.ps1:10-13` runs under `pythonw.exe`.
6. **Watchdog config errors are silently swallowed** —
   `software/acquisition_watchdog/config.py:38-45`, bare `except Exception` with no log line.
7. **Watchdog does not install the crash hooks** — only `software/main_hcs.py:16` calls
   `setup_uncaught_exception_logging()`.
8. **`run.json` is a single global file** — `software/squid/acquisition_state.py:38-39`.
   **[INFERENCE]** two concurrent acquisitions on one host overwrite each other's breadcrumb and the
   watchdog can only track one.
9. **`alerted.json` grows without bound** — `software/acquisition_watchdog/monitor.py:65-69` appends
   run IDs to a JSON array with no pruning or rotation.
10. **The acquisition analyzer is coupled to log message wording** — §5,
    `software/tools/analyze_acquisition_logs.py:100-189`. Image count is derived by *counting*
    `Stopping name=send_trigger` lines (`:134`).
11. **Network commands are not logged on receipt** —
    `software/control/microscope_control_server.py:374-375`; connection acceptance is DEBUG-only
    (`:319`).
12. **MCP server has zero logging** — `software/mcp_microscope_server.py`, no logger anywhere.
13. **`track.csv` header/row mismatch** — header at `software/control/core/core.py:708` declares
    `x_image (mm), y_image(mm), image_filename`; the rows written at `:808-823` are
    `x_error_mm, y_error_mm, tracking_frame_counter`.
14. **`ENABLE_PER_ACQUISITION_LOG` is a hardcoded constant, not configuration** —
    `software/control/_def.py:836`, sole reader `software/control/core/multi_point_controller.py:334`.
    It cannot be changed from any `.ini`.
15. **No declarative logging configuration exists at all.** Verified by grep: `software/configurations/`
    (12 `configuration_*.ini` files) contains **zero** log-related keys; `software/machine_configs/`
    contains zero; `software/pyproject.toml` has only a `[tool.black]` section — no dependencies, no
    logging config, no pytest log settings. The only runtime knobs are the env vars
    `SQUID_WORKER_LOG_LEVEL` (`software/control/core/job_processing.py:937`) and
    `SQUID_WATCHDOG_STATE_DIR` (`software/squid/acquisition_state.py:32`), plus the
    `main_hcs.py --verbose` flag (`:47`, `:90-93`). `QT_LOGGING_RULES` is set only in a dev tool
    (`software/tools/measure_subprocess_startup.py:27`).
16. **`acquisition parameters.json`** — filename contains a space, and it is written with a bare
    `open`/`write`/`close` with no context manager and no `indent`
    (`software/control/core/multi_point_controller.py:501-503`). The literal
    `"acquisition parameters.json"` is hardcoded in at least 8 consumers, e.g.
    `software/tools/script_flip_i_indices.py:10`, `software/tools/analyze_acquisition_logs.py:233`,
    `software/control/stitcher.py:131`, `:918`.
17. **Secret persisted alongside log-adjacent caches without mode restriction** —
    `software/control/widgets_slack.py:289` writes the Slack bot token to `cache/slack_settings.yaml`
    with default permissions, whereas `software/control/widgets_claude.py:160-162` correctly uses
    `os.open` with `0o600` for the Anthropic key. Flagged as a security observation, not a logging
    defect; **the value itself was not read.**
18. **Two traceback paths bypass the log files** — `traceback.print_exc()` at
    `software/control/widgets.py:13578`, `:13600`, `:13611` and
    `software/scripts/run_acquisition.py:200`, `:476`.
19. **`software/scripts/run_acquisition.py` is entirely `print()`-based** (`:83`–`:253`, ~25 sites) —
    no logger, so a CLI-driven acquisition leaves no operator-side log.
20. **No syslog/journald handler, and no remote log shipping** anywhere in the repo (verified by
    grep for `SysLogHandler`, `journal`, `HTTPHandler`, `SocketHandler`).
21. **Stub specs.** `.specs/features/fluidics-logging-architecture/requirements.md`, `design.md`, and
    `tasks.md` are 3-line placeholders (`wc -l` → 3 each); only `scope.md` (42 lines) has content.
    The feature is pre-requirements.

### Cross-check against an existing independent audit

`.specs/features/operational-integrity/requirements.md:139-191` audits the same ground, and its
self-assessment table (`:188-191`) agrees with the findings above:

- OI-LOG-001 (structured context: operator, mode, plate, experiment) → "**Gap** — thread ID and
  location only". Matches §1: the `thread_id` filter is the only enrichment.
- OI-LOG-002 (log every command, GUI action, autonomous decision) → "Partial". Matches item 11.
- OI-LOG-003 (reconstruct any acquisition from the log alone) → "**Gap** — context missing".
- OI-LOG-004 (persistent rotating log, retained and indexed by experiment) → "Partial — rotating
  file exists; not indexed by experiment". Matches §2 (launch-based rotation, 25 generations).

`.specs/features/scheduler-instrument-api/requirements.md:178` states that detailed diagnostics
"SHALL be written to the local log only". Note that **no scheduler, Cellario, or COS implementation
exists in this repo** — only these specs plus the root-level notes `Full Scheduling Stack.md` and
`Scheduler Driver Evaluation.md`. The nearest running component is
`software/control/workflow_runner.py`, which has no dedicated log file (§4d).

---

## 9. Uncertainties — not verified

1. **`software/fluidics_v2` internals.** The submodule is not checked out (§7a), so its logger usage,
   sinks, and telemetry are entirely unknown from this tree. This is the single largest gap relative
   to the feature's stated scope.
2. **Whether `software/control/fluidics.py` actually fails to import.** I inferred this from the
   empty submodule and the `sys.path.append` at `:6`; I did not attempt the import.
3. **Runtime handler list at any given moment.** The worker-log resolution in §6 was confirmed
   against a faithful replica of the handler stack, not against a live Squid process. The conclusion
   is order-independent, but it has not been observed on real hardware.
4. **Resolved `platformdirs` paths.** Reported from `platformdirs` documented conventions for the
   `("squid", "cephla")` arguments; I did not execute `platformdirs.user_log_path` on this machine, so
   the exact directories are per-convention rather than measured.
5. **Windows `pythonw.exe` behavior** (§4b) and **systemd's default stderr→journald capture** (§4b)
   are general platform semantics, not verified on a target machine.
6. **Whether any test pins the log message strings** that `analyze_acquisition_logs.py` regexes
   (§5, item 10). I did not audit `software/tests/` for such assertions, so the claim that a reword
   "silently" breaks the analyzer is unconfirmed in that specific respect.
7. **Actual log volume and rotation behavior in practice** — e.g. whether 25 launch-generations is
   adequate retention, or how large `acquisition.log` grows on a long run. Requires field data.
8. **`fluidics/` subproject's relationship to `fluidics_v2`** (successor / fork / vendored copy).
   Recorded as an open question at `.specs/features/fluidics-logging-architecture/scope.md` D1; not
   resolvable from the code alone.
9. **Whether the `XCaliburD` debug log is ever enabled in practice** — `initDebugLogging` requires an
   explicit call and a `debug` flag (`fluidics/.../tecancavro/models.py:118`, guard `:133`); I did not
   trace callers.
10. **Log-loss on worker `terminate()`** (§6, final paragraph) — inferred from SIGTERM semantics, not
    observed.
