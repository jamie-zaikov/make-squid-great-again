# Logging — what is possible today, and what is missing

**A reader's summary of `map-05-system-logging.md` and `map-06-fluidics-observability.md`.**
Every claim traces to an anchored statement in those artifacts; anchors are omitted here for
readability and can be followed via `map-00 §3`'s coverage index.

Derived from static reading of the code at parent repo `e34dec3d`, submodule pin `79c29140`, and
`fluidics/` at `25ce11b`. **No hardware or simulated run was performed.**

---

## In one paragraph

There is one well-built logging hub and fifteen mapped ways around it. `software/squid/logging.py`
is competent — clean stdlib wrapper, thread-ID enrichment, crash hooks, forced UTF-8, a
duplicate-handler guard, and a hard startup dependency so the system refuses to run unlogged. The
problem is not the hub. It is that substantial parts of the codebase never reach it, and that what
does reach it is unstructured free text. **The practical consequence: you can reconstruct fragments
of what an instrument did, not the whole of it.**

---

## PART 1 — What is possible today

### You can rely on the main log existing

`<platformdirs user_log_dir>/main_hcs.log` — `~/.local/state/squid/log/` on Linux,
`~/Library/Logs/squid/` on macOS, `%LOCALAPPDATA%\cephla\squid\Logs\` on Windows.

Failure to open it calls `sys.exit(1)`. That is deliberate: the system will not start unlogged.

### You get one clean file per launch, with history

Rotation is **launch-based, not size- or time-based** (`maxBytes=0` plus a forced `doRollover()`),
retaining **25 previous launches**. So each run has its own file and you can look back through
twenty-five prior starts.

### The file always captures everything the logger accepts

The file handler sits at `DEBUG`, and `set_stdout_log_level` **refuses to touch file handlers** — so
turning the console quiet never silences the file. Console verbosity and file completeness are
independent.

### Per-acquisition logs exist

When enabled, an acquisition writes `{base_path}/{experiment_ID}/acquisition.log`. Because the
handler attaches to the `squid` root, that file captures *all* squid logging for the run's duration,
not only acquisition messages. Start and stop are both guarded.

### Uncaught exceptions are captured

`register_crash_handler()` replaces `sys.excepthook`, `threading.excepthook` and
`sys.unraisablehook`, each guarded against the handler itself raising. Tracebacks from any thread
reach the log — with two exceptions noted in Part 2.

### Rich structured records exist, separately

Real per-run data is written and is trustworthy: planned and actual `coordinates.csv` (with timing),
`acquisition.yaml`, `acquisition_channels.yaml`, `frames.csv`, the watchdog's `run.json` heartbeat
(5 s interval, atomic write), zarr `_squid` attributes doubling as a completion record, and
embedded TIFF `ImageDescription` metadata carrying stage position and time.

**These are records, not logs.** They do not flow through the logging framework — but they are
there, and for reconstructing *where the stage went and when*, they are better than the log.

### Timing and memory instrumentation is already present

`TimingManager`/`Timer` emit aggregate reports (`N=`, `total=`, `mean=`, `median=`, `min/max=`), and
the memory profiler emits `[MEM]` lines with a 200 ms default sampling interval. Both are metrics
embedded in log text — which is why a tool has to regex them back out.

---

## PART 2 — What is missing

### 1. You cannot answer "what did the instrument do?"

Logging is **100% unstructured free text**. There is no JSON-lines log, no metrics exporter, no
remote shipping. The only context enrichment is a `thread_id` filter.

**No operator. No control mode. No experiment ID. No plate ID.** So you cannot filter a log by run,
correlate across subsystems, or attribute an action to a person. This is the single largest gap and
it is what blocks reconstruction.

### 2. Fifteen mapped bypasses — code that reaches no file

| Bypass | What is lost |
|---|---|
| `unconfigured-root-logger` | ~9 modules use `logging.getLogger(__name__)`, landing on the **unconfigured Python root** — no file, and anything below WARNING discarded. The whole `control/models/` config-validation layer is invisible. |
| `fluidics-print-to-stdout` | The entire fluidics control layer. No logger exists at all. |
| `pythonw-discard` | The Windows watchdog runs under `pythonw.exe` — no console, **output discarded entirely**. |
| `watchdog-no-file-sink` | The watchdog logs inside `squid.*` but nothing attaches a file handler. Console only. |
| `watchdog-no-crash-hooks` | Only `main_hcs.py` installs the crash hooks, so an exception escaping the watchdog is unlogged. |
| `watchdog-config-silent-default` | Every Slack-settings read failure swallowed by a bare `except`, returning a default. |
| `mcp-no-logging` | The MCP server has **zero logging of any kind**. No record of tool calls on either side. |
| `tcp-command-not-logged` | The control server parses and dispatches a received command without logging it. |
| `run-acquisition-print-only` | The CLI acquisition script: **55 `print()` calls**, no logger. A CLI-driven run leaves no operator log. |
| `worker-separate-process-file` | The `JobRunner` subprocess writes its own file instead of funnelling to the parent. |
| `traceback-print-exc` | Some tracebacks go straight to stdout, bypassing every file. |
| `xeryon-print-console` | The Xeryon stage driver creates no logger. |
| `tecan-foreign-logger` | The vendored Tecan driver creates `logging.getLogger('XCaliburD')` — outside `squid.*`, and inert because `debug=False` everywhere. |
| `uvicorn-defaults` | The fluidics HTTP service calls `uvicorn.run` with no `log_config`. |
| `processing-handler-silent` | Processing and upload queue threads run uninstrumented. |

### 3. The canonical acquisition record is scraped by regex

`tools/analyze_acquisition_logs.py` extracts metrics from `acquisition.log` with **~15 regexes**
tightly coupled to exact message wording — image count is derived by *counting*
`Stopping name=send_trigger` lines. **No test pins those strings**, so rewording a log message
silently breaks the analyser.

### 4. Worker logs are misfiled and can clobber each other

`get_current_log_file_path()` returns the **first** `FileHandler`, and `RotatingFileHandler`
subclasses it — so the worker log resolves to `main_hcs_worker.log` in the user log directory
instead of beside the acquisition it belongs to. The name is not qualified by job class and is
opened with `replace_existing=True`, so concurrent runners compute the same path.

### 5. There is no correlation identifier anywhere

`cmd_uid` exists on the fluidics wire but appears only in a CSV that is never written. Nothing ties
a log line to a run, a command, or a hardware transaction.

### 6. Retention is launch-count, not time

25 launches. A day of restarts during commissioning can evict a week of history. Nothing is indexed
by experiment.

### 7. No declarative configuration

Zero log-related keys in `software/configurations/` (12 `.ini` files) or `machine_configs/`. The only
runtime knobs are two environment variables (`SQUID_WORKER_LOG_LEVEL`, `SQUID_WATCHDOG_STATE_DIR`)
and `main_hcs.py --verbose`. `ENABLE_PER_ACQUISITION_LOG` is a hardcoded constant, not settable from
any `.ini`.

---

## PART 3 — Fluidics is the largest single gap

`software/control/fluidics.py` creates **no logger**. Diagnostics go to bare `print()` — stdout,
while the squid handler writes stderr — so they reach **no file**.

**Exactly three messages per fluidics round** reach the main log, via an optional `log_callback` that
defaults to `None` and is assigned only by the GUI. **Any non-GUI driver raises `TypeError`.**

**Telemetry is decoded and discarded.** The MCU streams a 30-byte status frame every 60 ms —
four pressures, two flow rates, bubble sensors, five valve positions, a solenoid word, pump power,
integrated volume. It is parsed into a dict that is overwritten on the next call and read by nothing
in production. The only persistence is a CSV that is **default-off** and hardcoded to `~/Downloads`,
timestamped `%m/%d %H:%M:%S` — no year, no sub-second resolution.

**Every command execution status is returned and discarded** by every caller. **Every traceback dies
at `str(e)`.** The Tecan driver's per-operation instrumentation is inert. **Auto-recovery is silent** —
the Tecan error handler can re-initialise the pump and *replay the last command* with no record.

**A fluidics run is not reproducible from its own metadata.** `acquisition.yaml` records only
`fluidics: {enabled: bool}` — not the round list, the port mapping, or the sequence file.

---

## PART 4 — The finding that should shape planning

**Advancing the stale `fluidics_v2` submodule pin would not improve logging.**

| Measure | PINNED | SF@HEAD |
|---|---|---|
| `print()` sites | 76 | **100** |
| `logging.getLogger` calls | 1 (inert) | 1 (inert) |
| Telemetry persistence | gated, never enabled | gated, never enabled |

The observability gap is **invariant across generations**. So "upgrade the fluidics submodule" and
"fix fluidics logging" are **independent projects**. Advancing the pin buys correctness — valve
readback, abort handling, config validation, temperature control — and nothing else. It also
introduces newly-raised exceptions where failures were previously silent.

---

## PART 5 — Where to start

Remediation was explicitly **out of scope** for this feature. This section is a reading of the
evidence, not a deliverable conclusion, and is offered for triage only.

1. **Give `control/fluidics.py` a `squid.logging` child logger.** Highest value-to-effort ratio: it
   removes the largest bypass, and the existing `print()` sites are already at sensible granularity
   (one per valve move, one per sequence).
2. **Fix the ~9 root-logger modules.** One line each, and it makes an entire config-validation layer
   visible.
3. **Add structured context, experiment ID first.** This is what unblocks reconstruction.
4. **Instrument the fluidics UID/echo mismatch.** Currently commented out, with
   `discard_buffer=True` — so a dropped command can read as **stale success**. Cheapest high-value
   telemetry addition.
5. **Decide about the worker-log path** before adding volume, or new logging lands in the wrong file.

**Before planning from `operational-integrity`:** its OI-LOG-001…004 already specify much of items 3
and beyond, but this map **contradicts 15 of its recorded gap annotations**. Those were written
before this evidence existed. Re-read them against `map-09-reconciliation.md` first.

---

## PART 6 — What this cannot tell you

**45 unknowns remain open.** 17 need information from outside the repository — which fluidics config
is actually deployed, whether `RUN_FLUIDICS` is enabled on any instrument. 9 need a live or simulated
run. 12 are answerable in-repo but were not pursued within this feature's scope.

**No hardware or simulated run was performed.** Everything here is static reading. Claims about
runtime behaviour are labelled `[INFERENCE]` in the artifacts with their basis stated.

**Stated verification limits.** Anchor resolution proves a line *exists*, not that it says what the
claim says — a defect of exactly that class was found twice by hand and fixed, and more may remain.
Four lint rules are adjudicated by human judgement rather than proven. The network-query check cannot
prove no second query occurred; that obligation is discharged by the unknowns register.

**One security observation, forwarded and unactioned:** `fluidics/software/server.py:275-279` gates
on `X-API-Key`, but the check is a **no-op when `FLUIDICS_API_KEY` is unset**. That file is untracked
and has no tests. Outside this feature's remit; recorded so it is not lost.

---

## Where to read further

| Question | Artifact |
|---|---|
| Logging framework, main log, sinks, bypasses, concurrency | `map-05-system-logging.md` |
| Fluidics observability, the `log_callback` seam, lost observability | `map-06-fluidics-observability.md` |
| The two-generation divergence and invariance finding | `map-01-divergence.md` |
| All 112 defects, by class, with anchors | `map-07-findings-register.md` |
| 45 open unknowns and 10 evidence-base errata | `map-08-evidence-registers.md` |
| Reconciliation against `operational-integrity` and the root notes | `map-09-reconciliation.md` |
| Conventions, coverage index, headline abstract | `map-00-index.md` |
| Verification results, adjudications, stated limits | `verification-report.md` |
