# System-Wide Logging — Framework, Main Log, Sinks, Bypasses, Concurrency

Conventions, target labels, path roots, and notation are fixed in `map-00-index.md §1`; revisions in
`map-00-index.md §2`. This artifact is descriptive: it records what the code does at those revisions.

## 1. Logging framework and configuration

**Target scope: SQUID-SIDE.** One framework, one hub: every record that reaches a Squid log file
passes through `software/squid/logging.py`, a thin wrapper over the standard library's `logging`
package rooted at the logger name `"squid"` (`software/squid/logging.py:11`). That claim is bounded by
the two sites below and asserts nothing beyond them — `§1.1` enumerates the handler classes and the
one filter, `§1.2` the sites that attach them. There is no third-party logging library, and the
framework is never configured declaratively: both `basicConfig` call sites in the tree are development
tools, `software/tools/benchmark_plate_view.py:20` and a standalone-execution branch at
`software/tools/migrate_acquisition_configs.py:70`.
[COUNT n=2 predicate=`rg -n "logging\.basicConfig\(" software/` scope=`software/`] Configuration files
reach logging in exactly one narrow way, recorded in `§6.4`: one `[GENERAL]` key toggles the `[MEM]`
instrumentation stream. No file selects a handler, a level, a path or a format.
[ABSENT: predicate=`rg -n "loguru"` scope=`software/`]
[ABSENT: predicate=`rg -n "dictConfig\(|fileConfig\(|logging\.config"` scope=`software/`]

### 1.1 Framework subjects

Every subject FR-11 names, with its anchor. The format string is quoted verbatim.

Complete with respect to the predicate and scope below, not asserted exhaustive.
[PREDICATE-COMPLETE: predicate=`rg -n "class \w+\(.*(Handler|Formatter).*\)|addFilter\(|def _thread_id_filter" --glob '!software/tests/**' --glob '!software/fluidics_v2/**' software/` scope=`software/`]

| Concern | Anchor | Detail |
|---|---|---|
| Hub module and root logger name | `software/squid/logging.py:11` | `_squid_root_logger_name = "squid"`. Every logger the application obtains through this module is `squid` or a descendant of it |
| Format string | `software/squid/logging.py:12-14` | `%(asctime)s.%(msecs)03d - %(thread_id)d - %(name)s - %(levelname)s - %(message)s (%(filename)s:%(lineno)d)` |
| Date format | `software/squid/logging.py:15` | `%Y-%m-%d %H:%M:%S`, with the millisecond field supplied by the format's own `.%(msecs)03d` so the separator is a period rather than the stdlib default comma — the reason is recorded at `software/squid/logging.py:39-40` |
| Public format aliases | `software/squid/logging.py:18-19` | `LOG_FORMAT` and `LOG_DATEFORMAT`, re-used inside the hub at `:334` and outside it at `software/control/widgets.py:16666` |
| Formatter class (colour) | `software/squid/logging.py:23` | `_CustomFormatter`; per-level ANSI colours at `:24-28`, the per-level format map at `:31-37`, and a pre-built per-level `Formatter` map at `:41-43` so that each level formats through its own instance |
| The one filter | `software/squid/logging.py:49-52` | `_thread_id_filter` sets `record.thread_id = threading.get_native_id()`. This is the **only** context enrichment in the framework — no operator, mode, plate, experiment, or request-source field is ever attached |
| Filter attachment sites | `software/squid/logging.py:56`, `:203`, `:244`, `:335`; `software/control/widgets.py:16670` | Four inside the hub (console handler, rotating file handler, plain file handler, buffering handler) and one outside it, where `QtLoggingHandler` deliberately reuses the hub's private filter |
| Handler classes defined | `software/squid/logging.py:288`; `software/control/widgets.py:16655` | `BufferingHandler` (bounded in-memory queue) and `QtLoggingHandler` (Qt signal). `QtLoggingHandler` is never instantiated anywhere in the tree — see `§3.1` `FLA-F-065` |
| Stdlib handler classes instantiated | `software/squid/logging.py:55`, `:196-198`, `:241` | `StreamHandler` (module scope), `RotatingFileHandler`, `FileHandler`. No other handler class is constructed in production code |
| Handler-versus-logger level split | `software/squid/logging.py:63-65` | Console handler at `INFO`; the `squid` logger itself at `DEBUG`. The comment at `:59-62` states the intent: keep the logger permissive so individual handlers may differ |
| Import-time side effect | `software/squid/logging.py:55-65` | The console handler is constructed, filtered, formatted, levelled and attached **at module scope**. Importing `squid.logging` anywhere installs stderr logging as a side effect; the rationale is at `:59-61` |
| Level-control entry point | `software/squid/logging.py:84-99` | `set_stdout_log_level` walks the squid root's handlers and **skips every `logging.FileHandler`** (`:97-98`), so file sinks stay at their own level whatever the console verbosity is. The docstring at `:85-92` states this is the only sanctioned way to change squid log levels |
| Logger accessor | `software/squid/logging.py:68-78` | `get_logger(name)` returns `getLogger("squid")` when `name is None`, else `getLogger("squid").getChild(name)`. The `getChild` call is unconditional — the cause of the double-prefix defect in `§1.3` |
| Crash-hook registration | `software/squid/logging.py:102-156` | `register_crash_handler` replaces `sys.excepthook` (`:154`), `threading.excepthook` (`:155`) and `sys.unraisablehook` (`:156`). Each wrapper (`:121`, `:129`, `:140`) guards against the handler itself raising (`:124-125`, `:135-136`, `:146-147`) |
| Uncaught-exception logging | `software/squid/logging.py:159-168` | `setup_uncaught_exception_logging` routes all three hooks into `logger.exception("Uncaught Exception!")` (`:166`) with `call_existing_too=False` (`:168`) |
| Default log directory | `software/squid/logging.py:171-172` | `platformdirs.user_log_path("squid", "cephla")` |
| Rotating sink factory | `software/squid/logging.py:175-212` | `add_file_logging`; attributes in `§2.1` |
| Plain sink factory | `software/squid/logging.py:215-248` | `add_file_handler` → `logging.FileHandler(abs_path, encoding="utf-8", errors="replace")` (`:241`), level parameter defaulting to `DEBUG` (`:215`), baseline formatter (`:243`) plus the thread-id filter (`:244`), attached to the squid root (`:247`) and returned so a caller can detach it |
| Sink teardown | `software/squid/logging.py:251-271` | `remove_handler` — `removeHandler` then `close()`, each independently guarded |
| Sink discovery | `software/squid/logging.py:274-285` | `get_current_log_file_path` returns the `baseFilename` of the **first** `FileHandler`/`BaseRotatingHandler` on the squid root (`:282-284`). Load-bearing for the defect in `§6.3` |
| In-memory buffering sink | `software/squid/logging.py:288-366` | `BufferingHandler`; bound `MAX_BUFFERED_MESSAGES = 1000` (`:321`), default `min_level=WARNING` (`:323`), bounded `queue.Queue` (`:331`), lock-protected drop counter (`:333`, `:349-350`), silently discards on `queue.Full` (`:348-350`). Fork- and thread-safety are documented at `:295-306` |

Two of the predicate's eleven hits are outside the population and are named so the difference is
auditable: `software/control/camera_flir.py:415` defines `ImageEventHandler`, a PySpin vendor
callback unrelated to `logging`, and `software/tools/microcontroller_triggering_stress_test.py:96`
defines `_LogCounter`, a `logging.Handler` subclass that exists only in a development tool.

### 1.2 Where a sink is configured

FR-11.1's population is the call sites that attach a handler at runtime, plus the entry points that
attach no file sink at all.

Complete with respect to the predicate and scope below, not asserted exhaustive.
[PREDICATE-COMPLETE: predicate=`rg -n "add_file_logging|add_file_handler|basicConfig|dictConfig|fileConfig|addHandler" --glob '!software/tests/**' --glob '!software/fluidics_v2/**' software/` scope=`software/`]

The predicate returns fourteen lines.
[COUNT n=14 predicate=`rg -n "add_file_logging|add_file_handler|basicConfig|dictConfig|fileConfig|addHandler" --glob '!software/tests/**' --glob '!software/fluidics_v2/**' software/` scope=`software/`]
Five are the hub's own definitions and attachments
(`software/squid/logging.py:64`, `:175`, `:206`, `:215`, `:247`), one is a docstring example
(`:310`), and four are development-tool lines (`software/tools/benchmark_plate_view.py:20`,
`software/tools/migrate_acquisition_configs.py:64` — a comment — and `:70`,
`software/tools/microcontroller_triggering_stress_test.py:284`). That leaves the four production
configuring call sites below.

| # | Call site | What it attaches | Consequence |
|---|---|---|---|
| 1 | `software/main_hcs.py:95` | `add_file_logging(<user_log_dir>/main_hcs.log)` — the main log | The only site that creates the main log. Failure is fatal: `sys.exit(1)` at `:97` |
| 2 | `software/control/core/multi_point_controller.py:344` | `add_file_handler(<base_path>/<experiment_ID>/acquisition.log, replace_existing=True, level=DEBUG)` | Attached to the squid **root**, so the per-acquisition file captures all squid logging for the run's duration, not only acquisition messages |
| 3 | `software/control/core/job_processing.py:952` | `add_file_handler(<derived>_worker.log, replace_existing=True, level=DEBUG)`, inside the `JobRunner` subprocess | The derived path is wrong and collides under concurrency — `§6.3` |
| 4 | `software/control/gui_hcs.py:2641-2642` | `BufferingHandler()` attached to the squid root, detached at `:2657` | The GUI warning/error panel's feed; in-memory, not a file |

**Entry points that configure no file sink.** Each is an executable entry point that runs without
any `add_file_logging`/`add_file_handler` call anywhere in its package:

| Entry point | Anchor | Evidence |
|---|---|---|
| Acquisition watchdog | `software/acquisition_watchdog/__main__.py:33` | Creates `squid.acquisition_watchdog` and never attaches a file handler — [ABSENT: predicate=`rg -n -e add_file_logging -e add_file_handler software/acquisition_watchdog/` scope=`software/acquisition_watchdog/`] |
| MCP microscope server | `software/mcp_microscope_server.py:184-191` | A stdio MCP server (`:186`) that contains no logging of any kind — [ABSENT: predicate=`rg -n -e "import logging" -e logger -e "print\(" software/mcp_microscope_server.py` scope=`software/mcp_microscope_server.py`] |
| CLI acquisition script | `software/scripts/run_acquisition.py` | No logger is created; diagnostics are `print()` only — [ABSENT: predicate=`rg -n -e get_logger -e "import logging" software/scripts/run_acquisition.py` scope=`software/scripts/run_acquisition.py`] [COUNT n=55 predicate=`rg -o "print\(" software/scripts/run_acquisition.py \| wc -l` scope=`software/scripts/run_acquisition.py`] |
| Fluidics HTTP service | `sf/software/server.py:400` | `uvicorn.run(app, …)` with no `log_config`; the module creates no logger. This file exists in the `SF@HEAD` working copy but not at commit `25ce11b` (`map-00 §2.2`) {SF@HEAD} |
| Standalone fluidics GUI | `fv2/software/gui.py:725-730` | The pinned tree has no logging framework at all — `§4` key `fluidics-print-to-stdout` {PINNED} |

### 1.3 Logger-naming conventions

Complete with respect to the predicate and scope below, not asserted exhaustive.
[PREDICATE-COMPLETE: predicate=`rg -n "get_logger\(" --glob '!software/tests/**' --glob '!software/fluidics_v2/**' software/` scope=`software/`]

| Convention | Example anchors | Prevalence | Consequence for hierarchy filtering |
|---|---|---|---|
| Module style — `get_logger(__name__)`, producing a dotted name such as `squid.control.microscope` | `software/control/microscope.py:35`, `software/control/core/multi_point_worker.py:57`, `software/control/gui_hcs.py:80` | [COUNT n=32 predicate=`rg -n "get_logger\(__name__\)" --glob '!software/tests/**' --glob '!software/fluidics_v2/**' software/` scope=`software/`] | The only convention that yields a usable hierarchy: `squid.control.core.*` can be levelled or filtered as a subtree |
| Class style — `get_logger(self.__class__.__name__)` or `get_logger(__class__.__name__)`, producing a **flat** name such as `squid.MultiPointController` | `software/control/microscope_control_server.py:260`, `software/control/microcontroller.py:127`, `software/squid/abc.py:249`, `software/squid/abc.py:421`, `software/control/core/multi_point_worker.py:87` | [COUNT n=61 predicate=`rg -n "get_logger\((self\.)?__class__\.__name__\)" --glob '!software/tests/**' --glob '!software/fluidics_v2/**' software/` scope=`software/`] | The dominant convention. It puts every class-scoped logger directly under `squid.`, so there is effectively **no** subsystem level in the tree and no per-subsystem level control or name-based filtering `FLA-F-066` |
| Literal style — `get_logger("<string>")` | `software/main_hcs.py:89` (`main_hcs`), `software/control/utils.py:33` (`control.utils`), `software/control/core/memory_profiler.py:113` (`MemoryProfiler`), `software/acquisition_watchdog/monitor.py:14` (`acquisition_watchdog`) | [COUNT n=24 predicate=`rg -n "get_logger\(\"" --glob '!software/tests/**' --glob '!software/fluidics_v2/**' software/` scope=`software/`] | Mixed: some literals are dotted (`control.utils`) and rebuild a hierarchy by hand, others are flat class names. Whether a subtree exists is a per-site accident |
| Interpolated style — `get_logger(f"…")` or `get_logger(__package__)` | `software/control/core/memory_profiler.py:407` (`MemoryMonitor.{process_name}`), `software/squid/camera/utils.py:183` (`MissingAttribImpl({name})`), `software/squid/stage/utils.py:10` (`__package__`) | [COUNT n=3 predicate=`rg -n -e 'get_logger\(f"' -e 'get_logger\(__package__\)' --glob '!software/tests/**' --glob '!software/fluidics_v2/**' software/` scope=`software/`] | Names are only known at runtime, so no static configuration can target them |
| Root style — `get_logger()` with no argument, returning the `squid` logger itself | `software/squid/logging.py:93`, `software/control/gui_hcs.py:2642` | [COUNT n=10 predicate=`rg -n "get_logger\(\)" --glob '!software/tests/**' software/` scope=`software/`] | Used for handler management rather than emission; this is how every sink is attached to the root |
| Bypass style — `logging.getLogger(__name__)`, which never enters the `squid` hierarchy | `software/control/widgets.py:13`, `software/control/models/acquisition_config.py:32` | [COUNT n=9 predicate=`rg -n "logging\.getLogger\(__name__\)" software/control/` scope=`software/control/`] | The records reach no log file at all. Enumerated in full in `§4.2` |
| Corrective style — `logging.getLogger("squid." + self.__class__.__name__)`, re-joining the hierarchy by hand | `software/control/widgets.py:15441`, `software/control/widgets.py:15632` | [COUNT n=2 predicate=`rg -n 'getLogger\("squid\." \+' software/control/widgets.py` scope=`software/control/widgets.py`] | Two classes in the same file as the bypass at `:13` do reach the log files, which is what makes the bypass an inconsistency rather than a policy |

**The double-prefix defect.** Because `get_logger` calls `.getChild(name)` unconditionally
(`software/squid/logging.py:76`), a module *inside* the `squid` package that passes `__name__`
produces `squid.squid.*`. Eight sites do so:
[COUNT n=8 predicate=`rg -n -e 'get_logger\(__name__\)' -e 'get_logger\(__package__\)' -e 'get_logger\("squid\.' software/squid/` scope=`software/squid/`]
`software/squid/slack.py:15`, `software/squid/acquisition_state.py:20`,
`software/squid/stage/utils.py:10` (via `__package__`), `software/squid/stage/pi.py:25`,
`software/squid/camera/utils.py:19` (via the explicit literal `"squid.camera.utils"`),
`software/squid/camera/settings_cache.py:26`,
`software/squid/filter_wheel_controller/cephla.py:11`, and `software/squid/logging.py:81` itself.
The records still route under `squid.` and so still reach every sink, but the names are wrong and
name-based filtering on them fails `FLA-F-067`.

The evidence base states six affected sites and names six. Seven of the eight arise from the
`__name__`/`__package__` mechanism the evidence base describes, so one of those seven —
`software/squid/filter_wheel_controller/cephla.py:11` — is unnamed there, and the eighth
(`software/squid/camera/utils.py:19`) arrives by a mechanism that description does not cover, an
explicit `"squid."`-prefixed literal. Recorded here as a count correction against the evidence base
rather than as a code defect. It is errata-bound rather than defect-bound: the correction is to the
evidence base, not to the code `FLA-E-008`.

_Provenance: `recon-logging.md` §0, §1, §4a, §8; `recon-fluidics-v2.md` §9; `recon-fluidics.md` §2.7._

## 2. The main log

**Target scope: SQUID-SIDE.** The main log is the file `main_hcs.log` in the `platformdirs`
user-log directory, created by the single `add_file_logging` call at `software/main_hcs.py:95`.

### 2.1 Attributes

Exactly one file in the tree is the main log: only one production call site constructs a
`RotatingFileHandler` on the squid root, and only one call site passes a `main_hcs.log` path to it.

Complete with respect to the predicate and scope below, not asserted exhaustive.
[PREDICATE-COMPLETE: predicate=`rg -n "RotatingFileHandler|add_file_logging\(" --glob '!software/tests/**' --glob '!software/fluidics_v2/**' software/` scope=`software/`]

The seven attributes below are the population FR-12 itself fixes, so they carry no completeness
token of their own.

| Attribute | Value | Anchor | Evidence kind |
|---|---|---|---|
| Per-platform path | Linux `~/.local/state/squid/log/main_hcs.log`; macOS `~/Library/Logs/squid/main_hcs.log`; Windows `%LOCALAPPDATA%\cephla\squid\Logs\main_hcs.log` | `software/squid/logging.py:171-172` builds the directory from `platformdirs.user_log_path("squid", "cephla")`; `software/main_hcs.py:95` joins the filename | `[DERIVED: documented platformdirs conventions for the ("squid", "cephla") argument pair; not executed on any target machine]` |
| Creating handler | `RotatingFileHandler(abs_path, maxBytes=0, backupCount=25, encoding="utf-8", errors="replace")`, attached to the squid **root** logger so it receives records from every `squid.*` logger in every thread of the process | `software/squid/logging.py:196-198`, attached at `:206` | `read` |
| Level | Handler level `DEBUG`, and `set_stdout_log_level` refuses to touch any `FileHandler`, so the file always captures everything the `squid` logger admits | `software/squid/logging.py:199`; skip logic `:97-98` | `read` |
| Encoding | UTF-8 forced, with `errors="replace"`; the comment at `:194-195` records that Windows did not default to UTF-8 | `software/squid/logging.py:197` | `read` |
| Rotation policy | **Launch-based, not size- or time-based.** `maxBytes=0` disables size-triggered rollover; instead the factory records whether the file already existed (`:187-189`) and force-calls `doRollover()` after attaching (`:209-210`). The comment at `:193` states the intent: "just get a new file per call" | `software/squid/logging.py:196-198`, `:187-189`, `:209-210` | `read` |
| Retention | `backupCount=25` — one file per process launch plus the twenty-five previous launches, as `main_hcs.log.1` … `main_hcs.log.25`. Retention is therefore counted in launches, not in bytes or days, so twenty-five short restarts can evict a long run's log | `software/squid/logging.py:197` | `read` |
| Duplicate guard | The factory scans the root's handlers for a `BaseRotatingHandler` already bound to the same absolute path; with `replace_existing=True` it removes it, otherwise it logs an error and returns `False`. `software/main_hcs.py:95` passes the default `False`, so a second attempt fails rather than doubling the file | `software/squid/logging.py:178-185`; default at `:175` | `read` |

No attribute in this table is `MEASURED`: the evidence base contains no value read off a running
target machine, which is why the per-platform paths take the derived form (`map-00 §1.4.1`).

### 2.2 What reaches it

Every logger under `squid.*` in the main process reaches the main log, because the handler sits on
the root of that hierarchy (`software/squid/logging.py:206`). The classes of record are:

Complete with respect to the predicate and scope below, not asserted exhaustive.
[PREDICATE-COMPLETE: predicate=`rg -n "get_logger\(" --glob '!software/tests/**' --glob '!software/fluidics_v2/**' software/` scope=`software/`]

| Record class | Example anchors | Note |
|---|---|---|
| Startup state | `software/main_hcs.py:99` | The first line written is the repository state description, so a log identifies the code that produced it |
| GUI and widget activity | `software/control/gui_hcs.py:80`, `:619` | Widgets that use the corrective style also reach it (`software/control/widgets.py:15441`, `:15632`); the module-level logger at `software/control/widgets.py:13` does **not** — `§4.2` |
| Microscope and device layer | `software/control/microscope.py:35`, `:445`; `software/squid/abc.py:249`, `:421` | Cameras and stages inherit `self._log` from the two abstract bases, so every driver subclass emits under `squid.<ClassName>` |
| Microcontroller traffic anomalies | `software/control/microcontroller.py:25`, `:127` | Protocol faults surface only as records — there is no packet trace (`§3.4`) |
| Control-server activity | `software/control/microscope_control_server.py:260` | Failures only; received commands are not logged (`§4`, key `tcp-command-not-logged`) |
| Acquisition progress and timing | `software/control/core/multi_point_worker.py:57`, `:87`; `software/control/core/multi_point_controller.py:753`, `:755`, `:1052` | The lines the analyzer of `§5.2` parses |
| Timing instrumentation | `software/control/utils.py:542`, `:556`, `:565`, `:594` | DEBUG-level; invisible on the INFO console but captured by the DEBUG file handlers |
| Memory instrumentation | `software/control/core/memory_profiler.py:346`, `:407` | `[MEM]` and `[GC]` lines — `§3.5` |
| Workflow subprocess output | `software/control/workflow_runner.py:424` spawns, `:431` re-emits each line at DEBUG as `Script output: {line}` | Re-logged rather than tee'd: the child's stream is reformatted and levelled down, and no dedicated workflow log file exists |
| Fluidics status summaries | `software/control/widgets.py:10276` | Exactly the messages passed to `FluidicsWidget.log_status`; the fluidics layer's own output does not arrive — `§4`, key `fluidics-print-to-stdout` |
| Uncaught exceptions | `software/squid/logging.py:166`, installed once at `software/main_hcs.py:16` | Covers `sys.excepthook`, `threading.excepthook` and `sys.unraisablehook`. Only `main_hcs.py` installs them, so no other entry point routes a crash into the log — `§4`, key `watchdog-no-crash-hooks` |

**File logging is a hard startup requirement, not an option.** `software/main_hcs.py:95` tests the
return of `add_file_logging`; on a falsy return it logs an error at `:96` and calls `sys.exit(1)` at
`:97`. The GUI therefore does not start at all if the main log cannot be created. Two ordering
properties follow from the same block: the single-instance lock is taken at `software/main_hcs.py:63`
*before* file logging is configured — the comment at `:64-65` states this is deliberate, so a losing
second instance cannot interleave output or race the config migration — and `logging.shutdown()` is
called at `:456` immediately before `os._exit()` at `:457`, so handlers are flushed on the path that
otherwise bypasses interpreter cleanup.

_Provenance: `recon-logging.md` §1, §2, §5, §6._

## 3. Sink inventory

Three partitioned tables, one per sink kind. Two conventions apply to all three. `In main log`
answers one crisply worded question for every row — *does the information this sink carries also land
in `main_hcs.log` when the main log is configured?* — and is `Yes` or `No` with no blanks; the
structural nuance ("is a peer handler", "is the main log") lives in `Role`. `Bypass` is non-`—`
exactly when `In main log = No`, and its value is either a `Key` from `§4` or a string prefixed
`exempt:`. The `Findings` column carries the `FLA-F-###` identifier of each row's defect. Those
identifiers did not exist while this artifact was authored, so the column originally held collection
slugs (`map-00 §1.5`) and the findings-register pass rewrote each in place once `map-07 §2` had
allocated it.

**The sink population spans two source roots, and each of the three captions below bounds it with one
token.** A scope field is single-valued, so the two roots cannot be listed there; they are carried in
the predicate instead, which keeps the command runnable verbatim, and the scope field names the
population in words. `§4` is built the same way. That is why those four scope fields read as a phrase
rather than as a path: `map-00 §1.4.1` gives the field as a path or a glob, while `design.md` §2.14
admits a path, a glob **or a population** — and a population phrase is the only form that fits a
two-root population without either a multi-path scope, which does not execute, or a second token,
which would inflate a global instance total other documents fix.

### 3.0 Records versus logs

A **log** is a stream of free-text records emitted through the framework of `§1`: it is produced by a
`logging` call, carries a level and a timestamp supplied by a formatter, is routed by logger name,
and is delivered to whichever handlers are attached to that logger at the moment of the call. A
**record artifact** is a file written by application code calling a serialiser directly — `to_csv`,
`json.dump`, `yaml.dump`, `np.savetxt`, `imwrite` — with its own schema, its own lifecycle, and no
level, no logger name, and no handler. The distinction is not cosmetic: nothing in `§3.2` can be
found by inspecting the logging configuration, none of it is affected by `set_stdout_log_level`, and
none of it appears in the main log. That determination is the `Flows through logging framework`
column, which is mandatory on `§3.2` and is `No` on every row of it.

### 3.1 Text log sinks

Complete with respect to the predicate and scope below, not asserted exhaustive.
[PREDICATE-COMPLETE: predicate=`rg -n -e "StreamHandler\(" -e "FileHandler\(" -e "logging\.getLogger\(" -e "print\(" -e "print_exc\(" --glob '*.py' --glob '!**/tests/**' software/ fluidics/` scope=`both trees the predicate searches`]

| Sink | Destination | Writer | Format | In main log | Qualifier | Role | Flows through logging framework | Target | Bypass | Findings |
|---|---|---|---|---|---|---|---|---|---|---|
| Console | `sys.stderr` | `software/squid/logging.py:55-65` | `free-text(baseline)` | Yes | Console is `INFO`+ while the file handlers are `DEBUG`+, so the file is a strict superset; ANSI colour is added by the console formatter only | `peer-handler` | — | `SQUID-SIDE` | — | — |
| **Main log** | `<user_log_dir>/main_hcs.log`, plus `.1`–`.25` | `software/main_hcs.py:95` → `software/squid/logging.py:196-198` | `free-text(baseline)` | Yes | Is the main log by definition; attributes in `§2.1` | `main-log` | — | `SQUID-SIDE` | — | — |
| Per-acquisition log | `{base_path}/{experiment_ID}/acquisition.log` | `software/control/core/multi_point_controller.py:344`; started `:701`, stopped `:860` and `:965`; gated by `software/control/_def.py:836` | `free-text(baseline)` | Yes | Attached to the squid **root**, so every record lands in both files, not only acquisition messages | `peer-handler` | — | `SQUID-SIDE` | — | — |
| Worker subprocess log | `<user_log_dir>/main_hcs_worker.log` | `software/control/core/job_processing.py:951-952` | `free-text(baseline)` | No | Separate process, separate file. Under a `fork` start method the child additionally inherits the parent's rotating handler, so its records may also land in `main_hcs.log`; under `spawn` they do not, and no start method is set anywhere — `§6.2` | `peer-handler` | — | `SQUID-SIDE` | `worker-separate-process-file` | `FLA-F-068` |
| GUI warning/error buffer | `in-memory` | `software/control/gui_hcs.py:2641-2642`, detached `:2657`; polled at `software/control/widgets.py:16712` and `:16739` | `in-memory-tuple` | Yes | `WARNING`+ only; bounded at 1000 entries and silently drops beyond that, counting the drops (`software/squid/logging.py:321`, `:348-350`) | `peer-handler` | — | `SQUID-SIDE` | — | — |
| Qt-signal handler | `in-memory` | `software/control/widgets.py:16655-16682` | `free-text(baseline)` | Yes | Would duplicate the same logger's records were it attached — but it is **never instantiated**: [ABSENT: predicate=`rg -n -e "= QtLoggingHandler\(" -e "QtLoggingHandler\(\)" software/` scope=`software/`] | `peer-handler` | — | `SQUID-SIDE` | — | `FLA-F-065` |
| Fluidics status pane | `in-memory` | `software/control/widgets.py:10269-10276` | `free-text(other)` | Yes | On-screen `[hh:mm:ss] message` lines, mirrored to logger `squid.FluidicsWidget` at `:10276`. Carries only what `log_status` is called with — three messages per fluidics round (`software/control/fluidics.py:264`, `:271`, `:305`) | `peer-handler` | — | `SQUID-SIDE` | — | — |
| Python `lastResort` stderr | `sys.stderr` | Stdlib fallback, reached from the nine loggers of `§4.2`, e.g. `software/control/widgets.py:13` | `free-text(other)` | No | `WARNING`+ only and unformatted; records below `WARNING` are discarded outright | `foreign-logger` | — | `SQUID-SIDE` | `unconfigured-root-logger` | `FLA-F-069` |
| Fluidics tree stdout | `sys.stdout` | `fv2/software/fluidics/control/selector_valve.py:17`, `fv2/software/fluidics/merfish_operations.py:16`, `fv2/software/fluidics/control/controller.py:13-18`, and the sibling tree at the same call sites | `free-text(other)` | No | Not a logger at all: bare `print()`. Only `print_message` (`fv2/software/fluidics/control/controller.py:13-18`) timestamps anything, and it is used once | `foreign-logger` | — | `BOTH` | `fluidics-print-to-stdout` | — |
| Fluidics bridge stdout | `sys.stdout` | `software/control/fluidics.py:58-61` (the four default worker callbacks) and `:88` | `free-text(other)` | No | The bridge creates no logger: [ABSENT: predicate=`rg -n -e logging -e logger software/control/fluidics.py` scope=`software/control/fluidics.py`] | `foreign-logger` | — | `SQUID-SIDE` | `fluidics-print-to-stdout` | `FLA-F-070` |
| Xeryon driver console | `sys.stdout` | `software/control/Xeryon.py:1462-1467`, gated by the module constant at `:21` | `free-text(other)` | No | The whole driver, including its `__processData` thread (`:1264`), reports through `outputConsole()` → `print()`. Errors are colour-prefixed text, not levels | `foreign-logger` | — | `SQUID-SIDE` | `xeryon-print-console` | `FLA-F-071` |
| CLI acquisition stdout | `sys.stdout` | First site `software/scripts/run_acquisition.py:83`, 55 lines in all — [COUNT n=55 predicate=`rg -o "print\(" software/scripts/run_acquisition.py \| wc -l` scope=`software/scripts/run_acquisition.py`] | `free-text(other)` | No | A CLI-driven acquisition leaves no operator-side log file at all | `foreign-logger` | — | `SQUID-SIDE` | `run-acquisition-print-only` | `FLA-F-072` |
| Bare-stderr tracebacks | `sys.stderr` | `software/control/widgets.py:13578`, `:13600`, `:13611`; `software/scripts/run_acquisition.py:200`, `:476` | `free-text(other)` | No | `traceback.print_exc()` writes straight to the stream; the traceback never enters a formatter or a file | `foreign-logger` | — | `SQUID-SIDE` | `traceback-print-exc` | `FLA-F-073` |
| Tecan XCaliburD debug log | `{debug_log_path}/xcaliburd_debug.log` | `fv2/software/fluidics/control/tecancavro/models.py:118-127` and `sf/software/fluidics/control/tecancavro/models.py:118-127` | `free-text(other)` | No | Logger `'XCaliburD'` (`:121`), own formatter (`:124`), level `DEBUG` (`:127`), **no rotation**, and a fresh `FileHandler` on every re-instantiation. Created only inside `initDebugLogging`, reached only when `debug=True`, which no caller passes — dead by default | `foreign-logger` | — | `BOTH` | `tecan-foreign-logger` | — |
| uvicorn access/error log | `sys.stderr` | `sf/software/server.py:400` — `uvicorn.run` with no `log_config` | `uvicorn-default` | No | The `uvicorn.*` loggers are outside `squid.*`, so nothing routes them to a Squid sink. This file exists in the `SF@HEAD` working copy but not at commit `25ce11b` (`map-00 §2.2`) | `foreign-logger` | — | `SF@HEAD` | `uvicorn-defaults` | — |
| Watchdog journal | `journald` | `software/acquisition_watchdog/systemd/squid-acquisition-watchdog.service:12-15` | `free-text(baseline)` | No | Captured stderr, Linux only. The unit sets neither `StandardOutput=`, `StandardError=` nor `SyslogIdentifier=`: [ABSENT: predicate=`rg -n -e StandardOutput -e StandardError -e SyslogIdentifier software/acquisition_watchdog/systemd/squid-acquisition-watchdog.service` scope=`software/acquisition_watchdog/systemd/`] | `foreign-logger` | — | `SQUID-SIDE` | `watchdog-no-file-sink` | `FLA-F-074` |

### 3.2 Structured record artifacts

Complete with respect to the predicate and scope below, not asserted exhaustive.
[PREDICATE-COMPLETE: predicate=`rg -n -e "to_csv\(" -e "json\.dump" -e "yaml\.dump" -e "yaml\.safe_dump" -e "np\.savetxt" -e "\.writerow\(" -e "create_done_file\(" -e "iio\.imwrite\(" --glob '!**/tests/**' software/ fluidics/` scope=`both trees the predicate searches`]

| Sink | Destination | Writer | Format | In main log | Qualifier | Role | Flows through logging framework | Target | Bypass | Findings |
|---|---|---|---|---|---|---|---|---|---|---|
| `acquisition parameters.json` | `{base_path}/{experiment_ID}/acquisition parameters.json` | `software/control/core/multi_point_controller.py:501-503` | `JSON` | No | Filename contains a space; written with a bare `open`/`write`/`close`, no context manager and no indent. The literal is hardcoded in several consumers, e.g. `software/tools/analyze_acquisition_logs.py:233` | `derived-record` | No | `SQUID-SIDE` | `exempt:record-not-log` | `FLA-F-075` |
| `acquisition.yaml` | `{base_path}/{experiment_ID}/acquisition.yaml` | `software/control/core/multi_point_controller.py:154-156`, builder `:51`, invoked `:888` | `YAML` | No | The full run-parameter record; read back by the analyzer at `software/tools/analyze_acquisition_logs.py:234` | `derived-record` | No | `SQUID-SIDE` | `exempt:record-not-log` | — |
| `acquisition_channels.yaml` | `{base_path}/{experiment_ID}/acquisition_channels.yaml` | `software/control/core/config/repository.py:982`, invoked from `software/control/core/multi_point_controller.py:460` | `YAML` | No | Pydantic dump of the channel set | `derived-record` | No | `SQUID-SIDE` | `exempt:record-not-log` | — |
| `coordinates.csv` (planned) | `{base_path}/{experiment_ID}/coordinates.csv` | `software/control/core/multi_point_controller.py:750` | `CSV` | No | Planned positions, re-dumped as a whole DataFrame rather than appended | `derived-record` | No | `SQUID-SIDE` | `exempt:record-not-log` | — |
| `coordinates.csv` (actual trace) | `{base_path}/{experiment_ID}/{timepoint}/coordinates.csv` | `software/control/core/multi_point_worker.py:757`; abort path `:1702`; schema built `:805`, rows appended `:819` | `CSV` | No | The stage-and-timing trace of what actually happened, including a `z_piezo (um)` column when the piezo is in use. The nearest thing to an execution trace the system keeps, and it is not a log | `derived-record` | No | `SQUID-SIDE` | `exempt:record-not-log` | — |
| `.done` sentinels | `{path}/.done` | `software/control/utils.py:193`, called from `software/control/core/multi_point_controller.py:1053` and `software/control/core/multi_point_worker.py:787` | `zero-byte-marker` | No | Carries one bit — completion — in its existence | `derived-record` | No | `SQUID-SIDE` | `exempt:record-not-log` | — |
| Focus-failure image | `{…}/{region_id}_focus_camera.bmp` | `software/control/core/multi_point_worker.py:1218-1220` | `image` | No | Written only in the laser-autofocus `except` path: it is failure telemetry, and the only artifact of that failure other than a log line | `derived-record` | No | `SQUID-SIDE` | `exempt:record-not-log` | — |
| Watchdog heartbeat `run.json` | `<user_state_dir>/watchdog/run.json` | `software/squid/acquisition_state.py:35` resolves the directory, `:24` the filename, atomic write `:42-56`; started `software/control/core/multi_point_controller.py:911`, beaten `software/control/core/multi_point_worker.py:443`, terminated `:570` and `software/control/core/multi_point_controller.py:964` | `JSON` | No | One **global** file, not one per run, overridable by `$SQUID_WATCHDOG_STATE_DIR` (`:32`). Heartbeat interval 5.0 s (`:23`). Two concurrent acquisitions on one host overwrite each other's breadcrumb | `derived-record` | No | `SQUID-SIDE` | `exempt:record-not-log` | `FLA-F-076` |
| Watchdog alert dedupe `alerted.json` | `<user_state_dir>/watchdog/alerted.json` | `software/acquisition_watchdog/monitor.py:55`, written `:65-69` | `JSON` | No | A plain JSON array of run IDs, rewritten whole; no pruning and no rotation, so it grows without bound | `derived-record` | No | `SQUID-SIDE` | `exempt:record-not-log` | `FLA-F-077` |
| `frames.csv` | `{base_path}/{experiment_ID}/frames.csv` | `software/control/core/core.py:288-293` opens and writes the header, rows at `:211-221`, closed in `stop_experiment` | `CSV` | No | Live/manual recording; accumulation is achieved by holding the handle open for the run, not by appending | `derived-record` | No | `SQUID-SIDE` | `exempt:record-not-log` | — |
| `track.csv` | `{base_path}/{experiment_ID}/track.csv` | `software/control/core/core.py:707` opens, header `:709`, rows `:808-823`, flushed every 100 frames `:825` | `CSV` | No | Hand-concatenated rows. The header declares `x_image (mm), y_image(mm), image_filename` while the rows carry `x_error_mm, y_error_mm, tracking_frame_counter` | `derived-record` | No | `SQUID-SIDE` | `exempt:record-not-log` | `FLA-F-078` |
| `metadata.txt` | `{base_path}/{experiment_ID}/metadata.txt` | `software/control/core/core.py:701-704` | `free-text(other)` | No | `key: value` lines written once at tracking start; free text, but not a log — no level, no timestamp, no logger | `derived-record` | No | `SQUID-SIDE` | `exempt:record-not-log` | — |
| Zarr `_squid` attributes | `zarr.json` / `.zattrs` inside the store | Built `software/control/core/zarr_writer.py:606`; finalized `:766` (`acquisition_complete=True`), abort path `:798-799` (`aborted=True`) | `zarr-attrs` | No | Doubles as the run-completion record, and is read back by the analyzer at `software/tools/analyze_acquisition_logs.py:262`, `:279` | `derived-record` | No | `SQUID-SIDE` | `exempt:record-not-log` | — |
| OME-TIFF sidecar metadata | `{tempdir}/squid_ome_{sha1}_metadata.json` | Path `software/control/core/utils_ome_tiff_writer.py:52`, written `:64`; stale-file collection `software/control/core/job_processing.py:796-801` | `JSON` | No | Lives in the system temp directory, not with the acquisition | `derived-record` | No | `SQUID-SIDE` | `exempt:record-not-log` | — |
| Embedded TIFF `ImageDescription` | Inside `{region}_{fov}_stack.tiff` | `software/control/core/job_processing.py:190` | `JSON` | No | Per-frame metadata inside the image file: `x_mm`, `y_mm`, `z_mm`, `time`, `z_piezo (um)` | `derived-record` | No | `SQUID-SIDE` | `exempt:record-not-log` | — |
| Spectrometer trace | `{base_path}/{experiment_ID}/{folder_ID}/{file_ID}.csv` | `software/control/core_usbspectrometer.py:117-118` (`np.savetxt`) | `CSV` | No | Headerless, so the column meaning lives only in the writing code | `derived-record` | No | `SQUID-SIDE` | `exempt:record-not-log` | — |
| Stage position snapshot | `cache/last_coords.txt` | `software/squid/stage/utils.py:11` names it, written `:55` | `CSV` | No | A single last-write-wins line `x_mm,y_mm,z_mm` — a snapshot, not a trace | `derived-record` | No | `SQUID-SIDE` | `exempt:record-not-log` | — |
| Fluidics measurement CSV | `~/Downloads/Fluidic Controller Logged Measurement_<ts>.csv` | `fv2/software/fluidics/control/controller.py:166` opens, header `:167`, rows `:302-307`, flushed every 500 rows; identical at `sf/software/fluidics/control/controller.py:166-167` | `CSV` | No | The only mechanism that could persist MCU telemetry: 22 columns, gated on `log_measurements=True`, whose default is `False` and which no caller sets. Hardcoded path outside any experiment directory, not rotated, closed only in `__del__` | `derived-record` | No | `BOTH` | `exempt:record-not-log` | `FLA-F-079` |

Every row is `Flows through logging framework = No`: no structured artifact in the tree is produced by
a `logging` call, and none is appended to.
[ABSENT: predicate=`rg -n -e 'open\([^)]*"a"' -e "open\([^)]*'a'" --glob '!**/tests/**' software/` scope=`software/`] [ABSENT: predicate=`rg -n -e 'open\([^)]*"a"' -e "open\([^)]*'a'" --glob '!**/tests/**' fluidics/` scope=`fluidics/`]
Time-series accumulation is therefore achieved either by holding a handle open for the run
(`frames.csv`, `track.csv`) or by re-dumping a whole DataFrame at the end (`coordinates.csv`).

One adjacent observation is forwarded rather than inventoried, because it is a security matter and
not a sink: `software/control/widgets_slack.py:289` writes a Slack bot token into
`cache/slack_settings.yaml` with default permissions, whereas `software/control/widgets_claude.py:160-162`
opens its key file with an explicit `0o600` mode. The value itself was not read
`FLA-F-080`.

### 3.3 User-initiated exports

Complete with respect to the predicate and scope below, not asserted exhaustive.
[PREDICATE-COMPLETE: predicate=`rg -n "getSaveFileName" --glob '!**/tests/**' software/ fluidics/` scope=`both trees the predicate searches`]

| Sink | Destination | Writer | Format | In main log | Qualifier | Role | Flows through logging framework | Target | Bypass | Findings |
|---|---|---|---|---|---|---|---|---|---|---|
| Focus-map points | User-chosen `.csv` | `software/control/widgets.py:10945`, header `:10948`, dialog `:10990`, invoked `:10997` | `CSV` | No | `Region_ID, X_mm, Y_mm, Z_um` — the autofocus telemetry dump. Nothing of it reaches any log | `export` | — | `SQUID-SIDE` | `exempt:user-initiated-export` | — |
| Location list | User-chosen `.csv` | Dialog `software/control/widgets.py:6851`, written `:6858` | `CSV` | No | `x (mm), y (mm), z (mm), ID, i, j, k` | `export` | — | `SQUID-SIDE` | `exempt:user-initiated-export` | — |
| Per-objective scan coordinates | User-chosen folder | Dialog `software/control/widgets.py:9188`, written `:9211` | `CSV` | No | The path is logged at `:9213`; the coordinates themselves are not | `export` | — | `SQUID-SIDE` | `exempt:user-initiated-export` | — |
| Fluidics status log | User-chosen `.txt` | `software/control/widgets.py:10278-10286`, dialog `:10280` | `free-text(other)` | Yes | The **only** way to recover the on-screen fluidics pane. Its content did reach the main log, because `log_status` mirrors each line at `:10276` — so this export duplicates rather than rescues | `export` | — | `SQUID-SIDE` | — | — |
| Workflow runner log | User-chosen `.txt`, default `workflow_log_%Y%m%d_%H%M%S.txt` | `software/control/widgets_workflow.py:825-832` | `free-text(other)` | Yes | Each line reached the main log through `software/control/workflow_runner.py:431`, but only at `DEBUG` and reformatted as `Script output: {line}` | `export` | — | `SQUID-SIDE` | — | — |
| Channel configuration | User-chosen `.yaml` | `software/control/widgets.py:16173` | `YAML` | No | A configuration artifact rather than diagnostic output; listed so the predicate's ten hits are all accounted for | `export` | — | `SQUID-SIDE` | `exempt:configuration-not-diagnostic-output` | — |
| Machine configuration | User-chosen `.ini` | `software/control/widgets.py:786` | `free-text(other)` | No | As above — configuration, not diagnostics | `export` | — | `SQUID-SIDE` | `exempt:configuration-not-diagnostic-output` | — |
| Workflow definition | User-chosen `.yaml` | `software/control/widgets_workflow.py:622` | `YAML` | No | As above | `export` | — | `SQUID-SIDE` | `exempt:configuration-not-diagnostic-output` | — |
| Fluidics sequence CSV | User-chosen `.csv` | `fv2/software/gui.py:241` | `CSV` | No | The standalone GUI's sequence definition, not a record of a run | `export` | — | `PINNED` | `exempt:configuration-not-diagnostic-output` | — |
| Fluidics sequence CSV (sibling tree) | User-chosen `.csv` | `sf/software/gui.py:368` | `CSV` | No | The same export in the sibling generation; the tenth and last hit of the predicate | `export` | — | `SF@HEAD` | `exempt:configuration-not-diagnostic-output` | — |

### 3.4 Absence classes

Each row is an absence claim in the sense of `map-00 §1.4.1`, with its predicate and scope expanded
into columns. **This list is open**: FR-13.2 is worded "including but not limited to", so a class
absent from this table is not thereby asserted to exist, and the section makes no completeness claim.

| Absence class | Predicate | Scope | Result | Target |
|---|---|---|---|---|
| Packet, serial or command trace file | `rg -n -e packet_trace -e serial_log -e trace_file -e dump_packets` | `software/` | `0 matches`. `software/control/microcontroller.py` performs no file write at all; protocol anomalies surface only as log records, e.g. the bad-checksum warning at `:1558` | `SQUID-SIDE` |
| Crash or core dump | `rg -n faulthandler` | `software/` | `0 matches`. No `.dmp` writer and no traceback-to-file writer exists; every traceback path ends in a logger call or in `traceback.print_exc()` | `SQUID-SIDE` |
| Syslog or journald **handler** | `rg -n SysLogHandler` | `software/` | `0 matches`. The watchdog reaches journald only because systemd captures its stderr, not because any handler targets it | `SQUID-SIDE` |
| Remote log shipping | `rg -n -e HTTPHandler -e SocketHandler -e DatagramHandler -e SMTPHandler` | `software/` | `0 matches` | `SQUID-SIDE` |
| Append-mode write | `rg -n -e 'open\([^)]*"a"' -e "open\([^)]*'a'"` | `software/` | `0 matches` | `SQUID-SIDE` |
| Declarative logging configuration | `rg -n -e "dictConfig\(" -e "fileConfig\(" -e "logging\.config"` | `software/` | `0 matches` | `SQUID-SIDE` |
| Log-related key in a shipped configuration file | `rg -in --no-ignore log` — `--no-ignore` is load-bearing: that directory is ignored, so a default `rg` visits **none** of its files and would return zero vacuously | `software/configurations/` | `0 matches` across the twelve `configuration_*` files — [COUNT n=12 predicate=`ls software/configurations/ \| wc -l` scope=`software/configurations/`]. Positive control: `rg -in --no-ignore objective software/configurations/` returns 42, so the scope was genuinely visited | `SQUID-SIDE` |
| JSON formatter or JSON-lines log | `rg -n -e jsonlogger -e JsonFormatter -e json_log` | `software/` | `0 matches` | `SQUID-SIDE` |
| Metrics exporter | `rg -n -e prometheus -e statsd -e opentelemetry` | `software/` | `0 matches` | `SQUID-SIDE` |
| `QueueHandler`/`QueueListener` funnel | `rg -n -e QueueHandler -e QueueListener` | `software/` | `0 matches` — the claim `§6.2` rests on | `SQUID-SIDE` |
| stdout-to-logging redirection | `rg -n -e redirect_stdout -e "sys\.stdout *="` | `software/` | `0 matches`, which is why every `print()` in `§3.1` lands outside the framework rather than being captured by it | `SQUID-SIDE` |
| Third-party logging library | `rg -n loguru` | `software/` | `0 matches` | `SQUID-SIDE` |

### 3.5 Log-embedded instrumentation

Metrics and timings that exist **only** as free text inside log lines, which is precisely why the
consumer in `§5.2` must regex them back out.

Complete with respect to the predicate and scope below, not asserted exhaustive.
[PREDICATE-COMPLETE: predicate=`rg -n -e "\[MEM\]" -e "\[GC\]" -e "Starting name=" -e "Stopping name=" -e "def get_report" -e "get_report\(\)" --glob '!software/tests/**' --glob '!software/tools/**' --glob '!software/fluidics_v2/**' software/` scope=`software/`]

| Producer | Anchor | Emitted format |
|---|---|---|
| `TimingManager.Timer` start/stop | `software/control/utils.py:542` (logger `squid.Timer`), `:556`, `:565` | `Starting name={name}` and `Stopping name={name} with elapsed={seconds} [s]`, both at `DEBUG`. Misuse is reported in the same stream: double start warns at `:554`, stop-without-start errors at `:560` |
| `TimingManager.Timer` aggregate report | `software/control/utils.py:594` | One right-aligned line per timer: `{name:>30}: (N={n}, total={t} [s]): mean={…} [s], median={…} [s], min/max={…} [s]` |
| `TimingManager` report block | `software/control/utils.py:608-613`, dumped at `software/control/core/multi_point_worker.py:561` | The concatenation of the per-timer lines above, emitted once per acquisition at `DEBUG` — so it reaches the file handlers but never the `INFO` console |
| Memory profiler point samples | `software/control/core/memory_profiler.py:346` (logger `squid.MemoryProfiler`), `:350`, `:354` | `[MEM] {context}: main={…}MB, children={…}MB, total={…}MB`, or `[MEM] {context}: process={…}MB` when children are excluded. The level is caller-selected (`:335`, dispatch `:358-362`) |
| Memory monitor reports | `software/control/core/memory_profiler.py:407` (logger `squid.MemoryMonitor.{process_name}`), `:513`, `:521`, `:526`, `:530` | `[MEM] {name} REPORT: sampled_peak={…}MB …`, plus an `ALL_PYTHON_PROCESSES` roll-up and one indented `[MEM]   PID=…` line per process |
| Memory monitor periodic line | `software/control/core/memory_profiler.py:635` | `[MEM] PERIODIC {name}: …`, emitted from the sampler thread of `§6.1` |
| Garbage-collection accounting | `software/control/core/memory_profiler.py:704` | `[GC] {context}: before={…}MB, after={…}MB, freed={…}MB` |

_Provenance: `recon-logging.md` §3, §4, §5, §8; `recon-fluidics.md` §2.7; `recon-fluidics-v2.md` §9._

## 4. Bypass register

Every path whose output does not reach the main log. `Key` is a lowercase-hyphen join slug, unique
within this register and stable: `§3`'s `Bypass` column joins to it, and so does
`map-06 §1.1`. `Consequence rank` is dense and unique, 1 being the greatest operational consequence.
`Evidence kind` never takes `MEASURED` — the evidence base holds no value read off a running
target machine (`map-00 §1.4.1`), so each row names the library or platform semantics its
conclusion rests on instead.

Complete with respect to the predicate and scope below, not asserted exhaustive.
[PREDICATE-COMPLETE: predicate=`rg -n -e "logging\.getLogger\(" -e "print\(" -e "print_exc\(" -e "uvicorn\.run\(" --glob '*.py' --glob '!**/tests/**' software/ fluidics/` scope=`both trees the predicate searches`]

| Key | Mechanism | Anchor | Affected modules | Output ends up | Consequence rank | Largest by volume | Platform | Evidence kind | Target | Findings |
|---|---|---|---|---|---|---|---|---|---|---|
| `fluidics-print-to-stdout` | The fluidics layer has no logging framework: every diagnostic is a bare `print()` to stdout, while the squid console handler writes to stderr and nothing redirects stdout into the framework | `fv2/software/fluidics/control/selector_valve.py:17`; bridge at `software/control/fluidics.py:58-61`, `:88` | The whole fluidics control layer plus the bridge — [COUNT n=28 predicate=`rg -o --glob '*.py' --glob '!**/tests/**' 'print\(' software/fluidics_v2/software/ \| wc -l` scope=`fv2/software/`] [COUNT n=37 predicate=`rg -o --glob '*.py' --glob '!**/tests/**' 'print\(' fluidics/software/ \| wc -l` scope=`sf/software/`] | `stdout:uncaptured` | 1 | yes | `all` | `[DERIVED: stdlib stream semantics — print() targets sys.stdout while the console handler targets sys.stderr; no redirection exists (§3.4). Not observed on a target machine]` | `BOTH` | `FLA-F-081` |
| `unconfigured-root-logger` | `logging.getLogger(__name__)` creates a logger on the **Python root**, which no production code configures, so the records never see a squid handler | `software/control/models/acquisition_config.py:32`, `software/control/widgets.py:13` | Nine modules, enumerated in `§4.2` — [COUNT n=9 predicate=`rg -n "logging\.getLogger\(__name__\)" software/control/` scope=`software/control/`] | `stderr:lastResort` | 2 | no | `all` | `[DERIVED: stdlib logging lastResort semantics plus the absence of any root handler in production (§3.4). Not observed on a target machine]` | `SQUID-SIDE` | `FLA-F-069` |
| `pythonw-discard` | The Windows watchdog task runs under `pythonw.exe`, which has no console and discards stdout and stderr; with no file sink there is nothing to fall back on | `software/acquisition_watchdog/windows/install.ps1:10-12` | `software/acquisition_watchdog/` in its entirety | `discarded:pythonw` | 3 | no | `launch:pythonw` | `[DERIVED: pythonw.exe platform semantics; not observed on a target machine]` | `SQUID-SIDE` | `FLA-F-082` |
| `watchdog-no-file-sink` | The watchdog logs *inside* the `squid.*` hierarchy but no module in its package ever attaches a file handler, so its only sink is the inherited stderr console handler | `software/acquisition_watchdog/monitor.py:14`, `software/acquisition_watchdog/__main__.py:33`; [ABSENT: predicate=`rg -n -e add_file_logging -e add_file_handler software/acquisition_watchdog/` scope=`software/acquisition_watchdog/`] | `monitor.py`, `__main__.py`, `alerts.py`, `config.py` | `journald` | 4 | no | `launch:systemd` | `[DERIVED: systemd's default capture of a Type=simple unit's stderr, the unit setting no StandardError= (§3.1); not observed on a target machine]` | `SQUID-SIDE` | `FLA-F-074` |
| `worker-separate-process-file` | The `JobRunner` subprocess opens its own file rather than funnelling records to the parent, and derives the name from the parent's *first* file handler — which is the main log's | `software/control/core/job_processing.py:948-952`, path source `software/control/core/multi_point_worker.py:256` | `software/control/core/job_processing.py`, `software/control/core/multi_point_worker.py` | `file:<user_log_dir>/main_hcs_worker.log` | 5 | no | `all` | `[DERIVED: stdlib FileHandler/RotatingFileHandler subclassing and multiprocessing start-method semantics — §6.2, §6.3; not observed on a target machine]` | `SQUID-SIDE` | `FLA-F-068` |
| `tcp-command-not-logged` | The control server parses a received command and dispatches it with no log statement; connection acceptance is `DEBUG`-only and failures alone are logged | `software/control/microscope_control_server.py:374-375`; acceptance `:319`; failure paths `:336`, `:338`, `:384`, `:391` | `software/control/microscope_control_server.py` | `nowhere` | 6 | no | `all` | `[DERIVED: absence of an emission call on the receive path, read at the cited anchors; not observed on a target machine]` | `SQUID-SIDE` | `FLA-F-083` |
| `mcp-no-logging` | The MCP server contains no logging of any kind. It is a stdio server, so stray stdout would corrupt the JSON-RPC stream; errors are returned as JSON payloads and otherwise dropped | `software/mcp_microscope_server.py:184-191`; error return `:76-80`; [ABSENT: predicate=`rg -n -e "import logging" -e logger -e "print\(" software/mcp_microscope_server.py` scope=`software/mcp_microscope_server.py`] | `software/mcp_microscope_server.py` | `nowhere` | 7 | no | `all` | `[DERIVED: JSON-RPC-over-stdio framing semantics, which make stdout unusable for diagnostics; not observed on a target machine]` | `SQUID-SIDE` | `FLA-F-084` |
| `run-acquisition-print-only` | The CLI acquisition script creates no logger; all 55 of its diagnostic lines are `print()` | `software/scripts/run_acquisition.py:200`, `:476`; [ABSENT: predicate=`rg -n -e get_logger -e "import logging" software/scripts/run_acquisition.py` scope=`software/scripts/run_acquisition.py`] | `software/scripts/run_acquisition.py` | `stdout:uncaptured` | 8 | no | `all` | `[DERIVED: stdlib stream semantics — an uncaptured stdout is retained only by whatever launched the process; not observed on a target machine]` | `SQUID-SIDE` | `FLA-F-072` |
| `traceback-print-exc` | `traceback.print_exc()` writes the traceback straight to stderr, so it enters no formatter and no file, while the surrounding handler continues | `software/control/widgets.py:13578`, `:13600`, `:13611`; `software/scripts/run_acquisition.py:200`, `:476` | `software/control/widgets.py`, `software/scripts/run_acquisition.py` | `stderr:console-only` | 9 | no | `all` | `[DERIVED: traceback module semantics — print_exc writes to sys.stderr and returns; not observed on a target machine]` | `SQUID-SIDE` | `FLA-F-073` |
| `watchdog-config-silent-default` | Every failure to read the Slack settings file is swallowed by a bare `except Exception` that returns a default config, with no log line, so a misconfigured or unreadable alerting setup is indistinguishable from a correct one | `software/acquisition_watchdog/config.py:39`, `:43-44`, `:46` | `software/acquisition_watchdog/config.py`, `software/acquisition_watchdog/alerts.py` (which contains no logging: [ABSENT: predicate=`rg -n -e logging -e logger software/acquisition_watchdog/alerts.py` scope=`software/acquisition_watchdog/alerts.py`]) | `nowhere` | 10 | no | `all` | `[DERIVED: Python exception-handling semantics — a bare except with a default return discards the exception object; not observed on a target machine]` | `SQUID-SIDE` | `FLA-F-085` |
| `watchdog-no-crash-hooks` | Only `main_hcs.py` installs the three crash hooks, so an exception escaping the watchdog's poll loop is not routed through the framework; the loop's own `try` does self-guard | `software/main_hcs.py:16` is the sole installer; loop guard `software/acquisition_watchdog/monitor.py:123` | `software/acquisition_watchdog/` in its entirety | `stderr:console-only` | 11 | no | `all` | `[DERIVED: stdlib sys.excepthook default behaviour, which prints to stderr and exits; not observed on a target machine]` | `SQUID-SIDE` | `FLA-F-086` |
| `xeryon-print-console` | The Xeryon stage driver creates no logger; all output goes through `outputConsole()`, a `print()` wrapper gated by a module constant, including from its own communication thread | `software/control/Xeryon.py:1462-1467`, gate `:21`, thread `:1243` | `software/control/Xeryon.py` | `stdout:uncaptured` | 12 | no | `all` | `[DERIVED: stdlib stream semantics as for the other print paths; not observed on a target machine]` | `SQUID-SIDE` | `FLA-F-071` |
| `tecan-foreign-logger` | The vendored Tecan driver creates `logging.getLogger('XCaliburD')`, outside `squid.*`, and attaches its own unrotated `FileHandler`; it is reached only when `debug=True`, which no caller passes | `fv2/software/fluidics/control/tecancavro/models.py:118-127`, guard `:98`; identical at `sf/software/fluidics/control/tecancavro/models.py:118-127` | `tecancavro/models.py` in both trees | `file:<debug_log_path>/xcaliburd_debug.log` | 13 | no | `all` | `[DERIVED: stdlib logger-hierarchy semantics — a top-level logger name inherits nothing from squid.*; not observed on a target machine]` | `BOTH` | `FLA-F-087` |
| `uvicorn-defaults` | The fluidics HTTP service calls `uvicorn.run` with no `log_config`, so uvicorn's built-in stderr configuration applies and its access and error records never enter `squid.*` | `sf/software/server.py:400` | `sf/software/server.py` | `stderr:console-only` | 14 | no | `all` | `[DERIVED: uvicorn's documented default logging configuration; not observed on a target machine]` | `SF@HEAD` | — |
| `processing-handler-silent` | The processing and upload queue threads run with no instrumentation at all: the module creates no logger and contains no `print()`, so neither queue's progress, backlog nor failure is recorded anywhere | `software/control/processing_handler.py:83`, `:87`; [ABSENT: predicate=`rg -n -e logging -e logger -e "print\(" software/control/processing_handler.py` scope=`software/control/processing_handler.py`] | `software/control/processing_handler.py` | `nowhere` | 15 | no | `all` | `[DERIVED: the absence of any emission call in the module, read at the cited scope; no library semantics are involved and no observation was made]` | `SQUID-SIDE` | `FLA-F-088` |

`fluidics-print-to-stdout` is the only row marked `Largest by volume = yes`. The judgement is a
comparison of emission rates rather than of a measured byte count: the fluidics layer prints on every
valve move (`fv2/software/fluidics/control/selector_valve.py:17`) and dumps a whole pandas `Series`
per sequence (`fv2/software/fluidics/merfish_operations.py:16`), so its output scales with fluidic
operations inside a run, whereas the runner-up `unconfigured-root-logger` covers a
configuration-validation layer that emits mostly at load time. [INFERENCE] Fluidics is therefore the
largest bypass by volume (basis: per-operation versus per-startup emission frequency at the two sets
of anchors above; no byte count was measured, since NFR-4 admits no run).

### 4.1 The slug vocabulary

The fifteen keys below are the fixed vocabulary of this register — complete with respect to `§4`'s own
rows, whose population the single token at `§4` bounds, and asserting nothing beyond them. They are stated here in
one place because they are a **declared join key**: `§3`'s `Bypass` column, `map-06 §1.1`'s `Bypass`
column, and the FR-13↔FR-14 join all consume them, so a rename breaks a downstream join rather than
merely a cross-reference.

`fluidics-print-to-stdout`, `unconfigured-root-logger`, `pythonw-discard`, `watchdog-no-file-sink`,
`worker-separate-process-file`, `tcp-command-not-logged`, `mcp-no-logging`,
`run-acquisition-print-only`, `traceback-print-exc`, `watchdog-config-silent-default`,
`watchdog-no-crash-hooks`, `xeryon-print-console`, `tecan-foreign-logger`, `uvicorn-defaults`,
`processing-handler-silent`.

Two escape-hatch strings are used in `§3` instead of a key, both prefixed `exempt:` as FR-14
provides for: `exempt:record-not-log` for every structured record artifact, which by the definition in
`§3.0` never flows through the framework, and `exempt:user-initiated-export` /
`exempt:configuration-not-diagnostic-output` for the two classes of `§3.3`. A `Bypass` cell in `§3`
therefore holds exactly one of: `—`, one of the fifteen keys, or one of those three `exempt:` strings.

### 4.2 Loggers outside the configured hierarchy

Nine modules create a logger outside the configured hierarchy, all by the same mechanism.
[COUNT n=9 predicate=`rg -n "logging\.getLogger\(__name__\)" software/control/` scope=`software/control/`]
Complete with respect to that same predicate and scope, not asserted exhaustive.
[PREDICATE-COMPLETE: predicate=`rg -n "logging\.getLogger\(__name__\)" software/control/` scope=`software/control/`]

| Module | Anchor | Logger name produced | Termination | Evidence kind |
|---|---|---|---|---|
| `control/widgets.py` | `software/control/widgets.py:13` | `control.widgets` | `both` | `[INFERENCE] basis:<stdlib lastResort delivers WARNING+ to bare stderr and discards anything below it, and no production code attaches a root handler — §3.4>` |
| `control/modbus_rtu.py` | `software/control/modbus_rtu.py:11` | `control.modbus_rtu` | `both` | `[INFERENCE] basis:<as above>` |
| `control/default_config_generator.py` | `software/control/default_config_generator.py:33` | `control.default_config_generator` | `both` | `[INFERENCE] basis:<as above>` |
| `control/models/acquisition_config.py` | `software/control/models/acquisition_config.py:32` | `control.models.acquisition_config` | `both` | `[INFERENCE] basis:<as above>` |
| `control/models/confocal_config.py` | `software/control/models/confocal_config.py:16` | `control.models.confocal_config` | `both` | `[INFERENCE] basis:<as above>` |
| `control/models/filter_wheel_config.py` | `software/control/models/filter_wheel_config.py:14` | `control.models.filter_wheel_config` | `both` | `[INFERENCE] basis:<as above>` |
| `control/models/illumination_config.py` | `software/control/models/illumination_config.py:17` | `control.models.illumination_config` | `both` | `[INFERENCE] basis:<as above>` |
| `control/models/hardware_bindings.py` | `software/control/models/hardware_bindings.py:17` | `control.models.hardware_bindings` | `both` | `[INFERENCE] basis:<as above>` |
| `control/models/camera_registry.py` | `software/control/models/camera_registry.py:14` | `control.models.camera_registry` | `both` | `[INFERENCE] basis:<as above>` |

Six of the nine are the whole `control/models/` configuration-validation layer, so config validation
is invisible in every log file the system keeps.
[COUNT n=6 predicate=`rg -n "logging\.getLogger\(__name__\)" software/control/models/` scope=`software/control/models/`]
Widening the scope to `software/` adds two further hits, both outside the application path — a test
fixture and a development tool.
[COUNT n=11 predicate=`rg -n "logging\.getLogger\(__name__\)" software/` scope=`software/`]
[COUNT n=1 predicate=`rg -n "logging\.getLogger\(__name__\)" software/tests/` scope=`software/tests/`]
[COUNT n=1 predicate=`rg -n "logging\.getLogger\(__name__\)" software/tools/` scope=`software/tools/`]

The inconsistency is local rather than architectural: two classes in the same
`software/control/widgets.py` that carries the bypass at `:13` build their logger correctly by hand,
as `logging.getLogger("squid." + self.__class__.__name__)` at `:15441` and `:15632`.

_Provenance: `recon-logging.md` §4, §7, §8; `recon-fluidics.md` §2.7; `recon-fluidics-v2.md` §9._

## 5. Structured versus unstructured, and log-derived consumers

**Target scope: SQUID-SIDE.**

### 5.1 The determination

**Logging is 100% unstructured free text.** Every `Formatter` construction the three count tokens below
reach — and the claim is bounded by them, not asserted beyond them — is
built from a free-text template: the baseline format of `software/squid/logging.py:12-14` at
`:41-43`, `:201` and `:243`, the same aliases at `:334` and `software/control/widgets.py:16666`, and
the one non-squid case at `fv2/software/fluidics/control/tecancavro/models.py:124`. None emits a
key-value or JSON payload.
[COUNT n=7 predicate=`rg -n "Formatter\(" --glob '!**/tests/**' software/squid/` scope=`software/squid/`] [COUNT n=1 predicate=`rg -n "Formatter\(" --glob '!**/tests/**' software/control/` scope=`software/control/`] [COUNT n=2 predicate=`rg -n "Formatter\(" --glob '!**/tests/**' software/fluidics_v2/software/` scope=`fv2/software/`]
One token per root, because a scope field is single-valued; the three sum to ten lines, and the
reduction 7 + 1 + 2 is the reader's, not a figure any single command emits. Of those ten lines, seven construct
a formatter (`software/squid/logging.py:42`, `:57`, `:201`,
`:243`, `:334`; `software/control/widgets.py:16666`; and
`fv2/software/fluidics/control/tecancavro/models.py:124`), one is the `_CustomFormatter` class
definition at `software/squid/logging.py:23`, and two are `setFormatter` attachments of a formatter
constructed on the preceding line (`software/squid/logging.py:202`;
`fv2/software/fluidics/control/tecancavro/models.py:125`).

There is no structured logging of any kind to compare against:
[ABSENT: predicate=`rg -n -e jsonlogger -e JsonFormatter -e json_log` scope=`software/`]
[ABSENT: predicate=`rg -n -e prometheus -e statsd -e opentelemetry` scope=`software/`]

The one context field that exists is `thread_id` (`software/squid/logging.py:49-52`); everything else
an operator would key on — run, experiment, operator, mode, plate, request source — appears only if a
message string happens to interpolate it. Structured data does exist in the system, but as the
**record artifacts** of `§3.2`, which by the determination in `§3.0` do not pass through the
framework at all. The practical consequence is `§5.2`: the canonical account of an acquisition is a
free-text file, and the only program that reads it does so with regular expressions.

### 5.2 Log-parsing consumers

Exactly one consumer derives data by parsing log text.

Complete with respect to the predicate and scope below, not asserted exhaustive.
[PREDICATE-COMPLETE: predicate=`rg -n -e "acquisition\.log" -e "main_hcs\.log" --glob '!software/tests/**' software/` scope=`software/`]

The predicate returns seven lines, and only one module among them *reads* a log.
[COUNT n=7 predicate=`rg -n -e "acquisition\.log" -e "main_hcs\.log" --glob '!software/tests/**' software/` scope=`software/`]
Three are the analyzer below (`software/tools/analyze_acquisition_logs.py:5`, `:226`, `:228`), two are
the writers of `§3.1` (`software/main_hcs.py:95`,
`software/control/core/multi_point_controller.py:342`), and two are comments
(`software/control/_def.py:835`,
`software/tools/microcontroller_triggering_stress_test.py:4`).

| Consumer | Anchor | Pattern | Producing anchor | Consequence of rewording |
|---|---|---|---|---|
| `analyze_acquisition_logs.parse_acquisition_log` | `software/tools/analyze_acquisition_logs.py:100`, reading the file located at `:226-228` | `Time taken for acquisition:\s+([\d.]+)` (`:109`) | `software/control/core/multi_point_worker.py:544` | The total acquisition time silently becomes `None`; no error is raised |
| ″ | `software/tools/analyze_acquisition_logs.py:114` | `Time taken for acquisition/processing:\s+([\d.]+)` | `software/control/core/multi_point_worker.py:548` | Processing time lost |
| ″ | `:119` | `total time for acquisition \+ processing \+ reset:\s+([\d.]+)` | `software/control/core/multi_point_controller.py:1052` | Reset time lost |
| ″ | `:124`, `:129` | `num fovs:\s+(\d+)` and `num regions:\s+(\d+)` | `software/control/core/multi_point_controller.py:753` and `:755` | Scan geometry lost, and with it the per-FOV normalisation of every other figure |
| ″ | `:134` | `Stopping name=send_trigger with elapsed=([\d.]+)`, applied with `re.findall` — **the image count is the number of matching lines** | `software/control/utils.py:565`, emitted by the `Timer` named `send_trigger` | The image count silently becomes zero. It is also `DEBUG`-level, so the count depends on a file handler having been attached: parse a console transcript and it is zero as well `FLA-F-089` |
| ″ | `:139-150` | Literal substring sniffs `ZARR_V3 output`, `SaveOMETiffJob`, `OME-TIFF`, `SaveImageJob`, `INDIVIDUAL_IMAGES`, plus `compression=(\w+)` (`:141`) | The writer-selection and zarr paths of `software/control/core/job_processing.py` and `software/control/core/zarr_writer.py` | The output format is reported as `unknown`, the analyzer's `else` branch at `:147-148` |
| ″ | `:153`, `:158-159` | `image shape:\s*\((\d+),\s*(\d+)\)`, falling back to `WIDTH[=:\s]+(\d+)` / `HEIGHT[=:\s]+(\d+)` | Camera and configuration log lines | Image dimensions lost |
| ″ | `:165-166` | `^\s+(\S[^:]+):\s+\(N=(\d+),\s+total=([\d.]+)\s+\[s\])`, applied with `re.finditer` and `re.MULTILINE` | `software/control/utils.py:594`, dumped at `software/control/core/multi_point_worker.py:561` | The whole per-timer breakdown is lost. This pattern is coupled not only to the wording but to the **leading whitespace** produced by the `{:>30}` field width at `software/control/utils.py:594` |
| ″ | `:174`, `:178`, `:183` | `\[MEM\] ACQUISITION START:.*total=([\d.]+)MB`, `\[MEM\] ACQUISITION COMPLETE:.*total=([\d.]+)MB`, `sampled_peak=([\d.]+)MB` | `software/control/core/memory_profiler.py:350`, `:513`, `:530` | Memory figures lost; the two context strings must match exactly, including case |

That is fourteen regular-expression applications, all inside one function.
[COUNT n=14 predicate=`rg -n "re\.(search|findall|finditer)\(" software/tools/analyze_acquisition_logs.py` scope=`software/tools/analyze_acquisition_logs.py`]
The same consumer also reads three structured artifacts — `acquisition parameters.json` (`:233`),
`acquisition.yaml` (`:234`) and the zarr `_squid` attributes (`:262`, `:279`) — so the split between
what it must scrape and what it can parse is exactly the `§3.0` split.

[INFERENCE] Any rewording of the producing messages breaks the analyzer silently rather than loudly
(basis: every extraction above is a guarded `if match:` or a `findall` whose empty result is a legal
value, so a failed match yields `None` or `0` instead of an exception; and no test asserts the message
strings — the evidence base records that `software/tests/` was not audited for such an assertion,
which is carried as an unknown rather than as a claim here)
`FLA-F-090`.

One further consumer exists but is **not** a log-parsing consumer and is named so the distinction is
explicit: `software/tools/microcontroller_triggering_stress_test.py:96` attaches a
`logging.Handler` subclass to count records in-process (`:284`). It consumes records, not text, so a
rewording does not affect it.

_Provenance: `recon-logging.md` §5, §8._

## 6. Concurrency and the runtime knob surface

**Target scope: SQUID-SIDE.**

### 6.1 Threads that log

All threads in the main process log to the same `squid` root logger and the same handler set; there
is no per-thread sink and no per-thread file. [INFERENCE] Interleaving is safe without any queue
indirection (basis: `logging.Handler` acquires a per-handler lock around `emit`, stdlib semantics;
not observed under load here). The `thread_id` filter of `§1.1` is the **only** means of attributing
a line to a thread, and because most loggers are flat class names (`§1.3`) the thread id is often the
only discriminator between two identical messages.

Complete with respect to the predicate and scope below, not asserted exhaustive.
[PREDICATE-COMPLETE: predicate=`rg -n "threading\.Thread\(" --glob '!software/tests/**' --glob '!software/tools/**' --glob '!software/fluidics_v2/**' software/` scope=`software/`]

The predicate returns thirty-two thread-creation sites.
[COUNT n=32 predicate=`rg -n "threading\.Thread\(" --glob '!software/tests/**' --glob '!software/tools/**' --glob '!software/fluidics_v2/**' software/` scope=`software/`]
Sites sharing one target are one thread kind and one row. `Logger name` is the logger the target's
body actually emits through; `—` means the target emits nothing at all.

| Thread | Anchor | Logger name |
|---|---|---|
| Microcontroller packet reader | Created `software/control/microcontroller.py:675`, body `:1511-1544` | `squid.Microcontroller` (`:613`) |
| Microcontroller heartbeat | Created `software/control/microcontroller.py:1005`, body `:985-1004` | `squid.Microcontroller` (`:613`) — emits the `[MCU]` recovery, failure and escalation lines |
| Andor camera frame reader | Created `software/control/camera_andor.py:351`, body `:153-203` | `squid.AndorCamera` (inherited from `software/squid/abc.py:421`) |
| Hamamatsu camera frame reader | Created `software/control/camera_hamamatsu.py:296`, body `:124-167` | `squid.HamamatsuCamera` (`software/squid/abc.py:421`) |
| Photometrics frame waiter | Created `software/control/camera_photometrics.py:155`, body `:182-218` | `squid.PhotometricsCamera` (`software/squid/abc.py:421`) |
| Toupcam temperature reader | Created `software/control/camera_toupcam.py:265`, body `:446-456` | `squid.ToupcamCamera` (`software/squid/abc.py:421`) |
| Tucsen temperature reader | Created `software/control/camera_tucsen.py:199`, body `:759-773` | `squid.TucsenCamera` (`software/squid/abc.py:421`) |
| IDS camera callback waiter | Created `software/control/camera_ids.py:181`, body `:187-197` | `squid.Camera` (`:44`) — the body itself emits nothing; the callback it drives logs at `:202` and `:206` |
| Simulated-camera streamer | Created `software/squid/camera/utils.py:306`, body `:290-304` | `squid.squid.camera.utils` (`:19`) — one of the double-prefixed names of `§1.3` |
| Prior stage position poller | Created `software/squid/stage/prior.py:73` | `squid.PriorStage` (`software/squid/abc.py:249`); the start is announced at `:72` |
| Prior stage stop waiter | Created `software/squid/stage/prior.py:200`, `:209`, `:221`, `:230`, `:255`; body `:278-288` | `squid.PriorStage` (`software/squid/abc.py:249`) |
| PI focus-stage homing | Created `software/squid/stage/pi.py:205` | — (the target body emits nothing; the module logger is `squid.squid.stage.pi` at `:25`) |
| Job-runner shutdown daemon | Created `software/control/core/multi_point_worker.py:714`, body `:705-713` | `squid.MultiPointWorker` (`:87`) |
| Memory sampler | Created `software/control/core/memory_profiler.py:464`, body `:561-575` | `squid.MemoryMonitor.{process_name}` (`:407`) |
| Control-server acceptor | Created `software/control/microscope_control_server.py:287`, body `:307-342` | `squid.MicroscopeControlServer` (`:260`) |
| Control-server client handler | Created `software/control/microscope_control_server.py:322`, body `:343-403` | `squid.MicroscopeControlServer` (`:260`) — failures only; the received command is not logged (`§4`) |
| Laser-engine receive loop | Created `software/control/squid_laser_engine.py:529`, body `:596-613` | `squid.SquidLaserEngine` (`:227`) |
| Laser-engine tick loop | Created `software/control/squid_laser_engine.py:380` | — (target body emits nothing) |
| Laser-engine query loop | Created `software/control/squid_laser_engine.py:528` | — (target body emits nothing) |
| Slack notifier worker | Created `software/control/slack_notifier.py:146`, body `:149-161` | `squid.control.slack_notifier` (`:28`) |
| Blocking-operation wrapper | Created `software/control/utils.py:506`, body `:488-511` | `squid.control.utils` (`:33`) |
| Processing queue worker | Created `software/control/processing_handler.py:83`, body `:53-67` | — (`§4`, key `processing-handler-silent`) |
| Upload queue worker | Created `software/control/processing_handler.py:87`, body `:68-81` | — (`§4`, key `processing-handler-silent`) |
| Spectrometer streamer | Created `software/control/spectrometer_oceanoptics.py:34` and `:88`, body `:62-72` | — (the module creates no logger) |
| Xeryon communication loop | Created `software/control/Xeryon.py:1243`, body `:1264-1321` | — (`§4`, key `xeryon-print-console`: output goes to stdout through `outputConsole()`) |
| Fluidics experiment worker | Created `software/control/fluidics.py:277`; the target is the pinned tree's `ExperimentWorker.run` | — (`§4`, key `fluidics-print-to-stdout`; the bridge's three `log_callback` messages at `software/control/fluidics.py:264`, `:271`, `:305` are the only content that reaches a Squid logger) |

Two hits of the predicate are not live threads and are named so the count reconciles.
`software/control/camera_photometrics.py:90` sits inside a triple-quoted block spanning `:85-92`, and
its target `_check_temperature` is not defined in the file at all
[COUNT n=1 predicate=`rg -n "_check_temperature" software/control/camera_photometrics.py` scope=`software/control/camera_photometrics.py`]
`FLA-F-091`. The second is the duplicate
`spectrometer_oceanoptics.py` site already folded into its row above.

Outside the predicate's reach, one Qt thread also runs application code:
`software/control/console.py:195` defines `ConsoleThread(QThread)`, and that module creates no logger
either — its only output is a `print()` at `:102`.

### 6.2 No funnel, and how a subprocess acquires its sink

**No queue-based log funnel exists anywhere.**
[ABSENT: predicate=`rg -n -e QueueHandler -e QueueListener` scope=`software/`]
Two handlers are instead designed for cross-thread delivery directly: `BufferingHandler` through a
thread-safe `queue.Queue` (documented at `software/squid/logging.py:302-306`) and `QtLoggingHandler`
through a Qt signal (documented at `software/control/widgets.py:16656-16658`) — the second being the
handler that is never instantiated (`§3.1`).

**The subprocess sink derivation, end to end.** `JobRunner` is a `multiprocessing.Process`
(`software/control/core/job_processing.py:759`, `self.daemon = True` at `:777`), and each child opens
its own file:

1. The parent asks the framework for the current log file:
   `squid.logging.get_current_log_file_path()` at `software/control/core/multi_point_worker.py:256`.
2. That call returns the `baseFilename` of the **first** `FileHandler` or `BaseRotatingHandler` on the
   squid root (`software/squid/logging.py:282-284`).
3. The value is passed into the constructor and stored as `self._log_file_path`
   (`software/control/core/multi_point_worker.py:346` → `software/control/core/job_processing.py:781`).
4. In the child, `run()` first reads `SQUID_WORKER_LOG_LEVEL` from the environment, defaulting to
   `INFO`, and applies it with `set_stdout_log_level` (`software/control/core/job_processing.py:939-946`).
5. It then derives `f"{base}_worker{ext}"` from the inherited path and attaches a plain file handler
   to it with `replace_existing=True` and level `DEBUG` (`:948-952`).
6. It creates logger `squid.JobRunner` (`:954`) and logs its PID and the resolved worker path
   (`:956`).

Step 2 is where the derivation goes wrong, and step 5 is where two runners collide — both in `§6.3`.
One further consequence of the design is worth stating because it is invisible in the code: no start
method is set anywhere
[ABSENT: predicate=`rg -n -e "set_start_method" -e "get_context\(" --glob '!software/tools/**' software/` scope=`software/`],
so the platform default applies. [INFERENCE] On a `fork` platform the child inherits the parent's
already-attached rotating handler and therefore holds a second open descriptor onto `main_hcs.log`,
while on a `spawn` platform it re-imports `squid.logging` and starts from the console handler alone
(basis: documented `multiprocessing` start-method semantics and the module-scope attachment at
`software/squid/logging.py:55-65`; not observed on either platform).

### 6.3 Sink-resolution defects

| Defect | Mechanism | Resulting path or collision | Verification method |
|---|---|---|---|
| The worker log lands in the wrong directory | `get_current_log_file_path()` returns the *first* matching handler (`software/squid/logging.py:282-284`) and `RotatingFileHandler` is a subclass of `FileHandler`, so the main log's handler matches before the per-acquisition handler. The result is order-independent: the rotating handler is attached first (`software/main_hcs.py:95`) and the acquisition handler last (`software/control/core/multi_point_controller.py:701`) | `<user_log_dir>/main_hcs_worker.log` instead of a file beside the acquisition, defeating the stated intent of the comment at `software/control/core/job_processing.py:949-950` | `replica-run` |
| Concurrent runners overwrite one another's file | The derived name is not qualified by job class or PID, and `replace_existing=True` is passed (`software/control/core/job_processing.py:952`), which removes and closes any handler already bound to that path. The design comment at `software/control/core/multi_point_worker.py:249-250` states one `JobRunner` is created per job class | Two or more runners compute the identical `main_hcs_worker.log` and clobber each other `FLA-F-092` | `static-read` |
| Under `fork`, parent and child share one main-log descriptor | No start method is set (`§6.2`), so a `fork`-default platform gives the child an inherited, still-attached `RotatingFileHandler` for `main_hcs.log`; the child then also attaches its own worker handler. Nothing coordinates the two processes' writes, and the handler lock is per-process | Two processes appending to one `main_hcs.log`, and a `doRollover()` in either would rename the file under the other `FLA-F-093` | `static-read` |

The first row's method is `replica-run` because the handler-selection logic was executed against a
replica handler stack — `StreamHandler`, `RotatingFileHandler(main_hcs.log)`,
`FileHandler(acquisition.log)` — during reconnaissance, not by this feature: NFR-4 admits no run
here, so the result is inherited evidence rather than re-derived. Its conclusion does not depend on
the run, since attachment order is fixed by the two anchors above.

A fourth loss path is adjacent but is not a sink-resolution defect and is recorded here for
completeness of the shutdown story: `shutdown()` sets the event, sends a `None` sentinel, joins with a
timeout and then `terminate()`s (`software/control/core/job_processing.py:902-919`). [INFERENCE] A
worker killed on that path loses whatever its handler had buffered, because `terminate()` sends
SIGTERM without running handler `close()` (basis: `multiprocessing.Process.terminate` semantics; not
observed).

### 6.4 Runtime knobs

Every knob that changes what is logged, where it goes, or at what level. `hardcoded-constant` with
`Reachable from a configuration file? = No` is the not-configurable marking FR-16.2 asks for.

Complete with respect to the predicate and scope below, not asserted exhaustive.
[PREDICATE-COMPLETE: predicate=`rg -n -e "os\.environ\.get" -e "os\.getenv" -e "add_argument" -e "backupCount" -e "MAX_BUFFERED_MESSAGES" -e "^ENABLE_[A-Z_]+" -e "^OUTPUT_TO_CONSOLE" --glob '!software/tests/**' --glob '!software/tools/**' --glob '!software/fluidics_v2/**' software/` scope=`software/`]

| Knob | Kind | Default | Reader anchor | Reachable from a configuration file? |
|---|---|---|---|---|
| `SQUID_WORKER_LOG_LEVEL` | `env-var` | `INFO` | `software/control/core/job_processing.py:939-946` | No |
| `--verbose` | `cli-flag` | off | Declared `software/main_hcs.py:46`, read `:91-93`; applies `set_stdout_log_level(DEBUG)`, which by construction cannot change any file handler's level | No |
| `SQUID_WATCHDOG_STATE_DIR` | `env-var` | `platformdirs.user_state_path("squid","cephla")/watchdog` | `software/squid/acquisition_state.py:32`, default `:35` | No |
| `ENABLE_PER_ACQUISITION_LOG` | `hardcoded-constant` | `True` | Declared `software/control/_def.py:836`, sole reader `software/control/core/multi_point_controller.py:334` | No — [ABSENT: predicate=`rg -in --no-ignore per_acquisition software/configurations/` scope=`software/configurations/`] [ABSENT: predicate=`rg -in per_acquisition software/machine_configs/` scope=`software/machine_configs/`] `FLA-F-094` |
| `ENABLE_MEMORY_PROFILING` | `hardcoded-constant` | `True` | Declared `software/control/_def.py:840`; overridden from `[GENERAL] enable_memory_profiling` at `:1479-1485`, and written by the GUI at `software/control/widgets.py:2066` | **Yes** — via the cached config file read at `software/control/_def.py:1477`. It gates every `[MEM]` line of `§3.5`, so exactly one configuration key changes what the log contains |
| `MAX_BUFFERED_MESSAGES` | `hardcoded-constant` | `1000` | `software/squid/logging.py:321`, enforced `:331`, overflow counted `:348-350` | No |
| `BufferingHandler` minimum level | `hardcoded-constant` | `WARNING` | `software/squid/logging.py:323`, applied `:330`; the caller at `software/control/gui_hcs.py:2641` passes no override | No |
| Console handler level | `hardcoded-constant` | `INFO` | `software/squid/logging.py:63` | No — changeable at runtime only through `--verbose` or a direct `set_stdout_log_level` call |
| Main-log retention | `hardcoded-constant` | `backupCount=25` | `software/squid/logging.py:197` | No |
| Rotation trigger | `hardcoded-constant` | `maxBytes=0` plus a forced `doRollover()` | `software/squid/logging.py:196-198`, `:209-210` | No — the launch-based policy of `§2.1` cannot be switched to size- or time-based from any file |
| `OUTPUT_TO_CONSOLE` | `hardcoded-constant` | `True` | Declared `software/control/Xeryon.py:21`, read `:304` and `:1463` | No — it gates the Xeryon driver's `print()` output rather than the framework, and is listed because it is the only switch that silences a diagnostic stream this map inventories (`§3.1`) |

Two hits of the predicate change no logging behaviour and are named so the population is auditable:
`SQUID_SLACK_SETTINGS` (`software/acquisition_watchdog/config.py:30`) selects an alerting settings
file, and the remaining `ENABLE_*` constants in `software/control/_def.py` gate features rather than
their instrumentation. `QT_LOGGING_RULES` is set once in the tree and only in a development tool
(`software/tools/measure_subprocess_startup.py:27`), which the scope excludes.

**No declarative logging configuration exists.** The twelve `configuration_*` files carry no
log-related key (`§3.4`), `software/machine_configs/` carries none, and `software/pyproject.toml`
holds only a `[tool.black]` section. The one exception above is exact and worth stating precisely: a
single `[GENERAL]` key in the cached config file toggles the `[MEM]` instrumentation. The evidence
base states the stronger form — that no declarative logging configuration exists **at all** — which
that key contradicts. This too is errata-bound rather than defect-bound
`FLA-E-009`.

Carried as `FLA-U-043` in `map-08 §1`.
Carried as `FLA-U-044` in `map-08 §1`.

_Provenance: `recon-logging.md` §6, §8; `recon-fluidics-v2.md` §9._
