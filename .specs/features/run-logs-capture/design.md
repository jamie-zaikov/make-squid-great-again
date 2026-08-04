# Design: run-logs-capture

<!-- This file is owned by the design-agent. Do not edit manually during SDD workflow. -->

## 1. Overview and design goals

This feature adds a **per-run capture sink** — `run_logs/` inside each acquisition folder — plus the
plumbing that makes capture safe: a lock-free producer path, a single dedicated writer thread, bounded
loss with explicit gap markers, secret redaction on the write path, correlation identifiers on every
record, and a declarative configuration surface. It then wires the three highest-value sources named by
scope O1: the fluidics bridge (FR-8, FR-9), the nine unconfigured-root-logger modules (FR-10), and the
acquisition engine (FR-7). It also fixes the worker-log path defect (FR-11) and pins the analyser's
string dependencies (FR-12).

Four properties shape every decision below.

1. **Logging never breaks an acquisition** (NFR-1). Where completeness and safety conflict, safety wins
   and the loss is recorded rather than hidden.
2. **`squid/` gains no import of `control/`** (structure.md rule 1, NFR-10). The whole sink lives in a
   new `squid/run_logs/` package that is stdlib-only plus `squid.logging`; every value it needs from
   `control/` — paths, identifiers, configuration, the fluidics controller object — is passed in.
3. **The instrument is not modified** (NFR-7). Every capture point is a handler, a wrapper, or an
   additive call; no device command, poll rate, or acquisition decision changes.
4. **Everything is reachable headless** (NFR-4). No capture path touches `qtpy`, a widget, or a signal.

The architecture is a two-stage pipeline. **Producers** — any `squid.*` logger, the fluidics telemetry
tap, the stdout tee, direct structured events — do the minimum possible work on their own thread and hand
a small dict to a bounded queue. A **single writer thread per sink** owns redaction, JSON serialisation,
file I/O, flushing, gap-marker synthesis, and the closing summary. Nothing else ever touches a
`run_logs/` file.

---

## 2. Architecture — component breakdown

| ID | Path | New/Modified | Responsibility | Boundary |
|---|---|---|---|---|
| **C-1** | `software/squid/run_logs/config.py` | new | `RunLogsConfig`: every tunable, its default, its validation, and the A4 budgets. | Pure data + parsing. Knows nothing about files, `.ini` syntax, or `control`. Callers hand it a `Mapping[str, str]`. |
| **C-2** | `software/squid/run_logs/record.py` | new | The record envelope: field names, types, `build_log_record` / `build_event_record`, JSON serialisation, and the FR-2.4 serialisation-failure placeholder. | Pure functions. No I/O, no threads. |
| **C-3** | `software/squid/run_logs/redaction.py` | new | `Redactor`: the 13 vendored secret families, the fast prefilter, structure-preserving substitution, fail-closed placeholder. | Pure functions over strings and dicts. No I/O. |
| **C-4** | `software/squid/run_logs/writer.py` | new | `RunLogWriter`: bounded queue, non-blocking `offer()`, the dedicated writer thread, the file handle, flush policy, drop accounting, gap markers, deadline-bounded drain, closing summary. | The **only** code in the tree that writes to a `run_logs/` file. |
| **C-5** | `software/squid/run_logs/handler.py` | new | `RunLogHandler(logging.Handler)`: the logging ingress. Converts a `LogRecord` into an envelope dict on the emitting thread and offers it. Owns the FR-1.4 drain hook via `close()`. | Attaches to the `squid` root only. Never does I/O. |
| **C-6** | `software/squid/run_logs/sink.py` | new | `RunLogSink`: the facade. Creates `run_logs/`, constructs writer + handler, holds the mutable `Correlation` block, exposes `emit_event()`, writes the config snapshot and terminal records, owns the close state machine and its idempotency. | The only object `control/` holds. |
| **C-7** | `software/squid/run_logs/lifecycle.py` | new | Process-wide registry of open sinks; crash-hook adapter (FR-1.6); `close_all(outcome)`; the `atexit` secondary. | Module-global but leaf; stdlib + `squid.logging` only. |
| **C-8** | `software/squid/run_logs/stdout_tee.py` | new | `StdoutTee`: line-splitting tee on `sys.stdout` that forwards unchanged to the original stream and offers each completed line to the sink. The FR-8.6 mechanism. | Installed and removed by the sink; re-entrancy-guarded; never raises. |
| **C-9** | `software/squid/run_logs/fluidics_tap.py` | new | `FluidicsTelemetryTap`: duck-typed instance-level wrappers over the fluidics controller's `get_mcu_status` / `send_command`; continuous/discrete classification; command-status capture. | Imports nothing from `control` **or** from `fluidics_v2`; receives the controller object as an argument. |
| **C-10** | `software/squid/logging.py` | modified | Two additive changes: a level-lock marker honoured by `set_stdout_log_level`, and a deterministic, documented `get_current_log_file_path` (D2). | No change to format, rotation, retention, crash-hook behaviour, or the main log's hard startup dependency. |
| **C-11** | `software/control/_def.py` | modified | Reads the new `[LOGGING]` section from the cached `.ini`, in the same shape as the existing `[GENERAL] enable_memory_profiling` block at `:1479-1485`. | Reads a file into strings; all validation is delegated to C-1. |
| **C-12** | `software/control/core/multi_point_controller.py` | modified | Sink lifecycle: create at acquisition start, close on completion / abort / setup-failure / controller-close; supply identifiers; attach the sink to the fluidics facade. | Holds a `RunLogSink` or `None`. Writes records only through `sink.emit_event`. |
| **C-13** | `software/control/fluidics.py` | modified | Gets a real `squid.logging` child logger; default worker callbacks log; `log_callback` guarded; run parameters recorded; installs C-9 on the controller instance. | Still creates no file and owns no writer. |
| **C-14** | `software/control/core/job_processing.py`, `software/control/core/multi_point_worker.py` | modified | Worker log identity passed explicitly (path + ids), replacing the `get_current_log_file_path()` derivation; per-runner qualified paths; child-side `RunLogSink`. | The child process owns its own sink and its own files. |
| **C-15** | nine modules under `software/control/` | modified | One line each: `logging.getLogger(__name__)` → `squid.logging.get_logger(__name__)`. | Message strings, levels, and call-site arguments untouched. |
| **C-16** | `software/tests/squid/run_logs/`, `software/tests/control/`, `software/tests/control/core/`, `software/tests/tools/` | new | The verification surface: fault injection, accounting, redaction, headless, concurrency, budgets, characterisation. | Uses only the existing simulation substrate plus in-tree doubles. |

C-1 … C-9 form the package `squid.run_logs`. Its only non-stdlib import is `squid.logging`
(`get_logger`, `remove_handler`, `register_crash_handler`). It imports **no** `control` module, which
satisfies NFR-10 by construction; a test asserts it.

### 2.1 Why the sink package lives in `squid/`

`control/core/multi_point_controller.py:341` builds `acq_dir` and `:344` attaches the existing
`acquisition.log` handler, so `control/core/` is the shorter path. It was rejected: the `JobRunner` child
(C-14) needs the same machinery in a different process, and a `control`-resident sink invites a
`squid/` → `control/` import later. The constraint that makes `squid/` work is that the package takes
**everything** as an argument — base path, experiment ID, run ID, config values, controller object.

### 2.2 Directory layout

```
{base_path}/{experiment_ID}/                 # built at multi_point_controller.py:341
├── acquisition.log                          # unchanged (FR-14.2), handler attached at :344
├── acquisition.yaml, coordinates.csv, frames.csv, acquisition parameters.json   # unchanged
├── worker_{JobClass}_{pid}.log              # RELOCATED here from <user_log_dir> (FR-11.1)
└── run_logs/                                # FR-1.1 — JSON-lines only
    ├── records.jsonl                        # main-process sink
    └── worker_{JobClass}_{pid}.jsonl        # one per JobRunner child (FR-11.5)
```

`run_logs/` holds **only** JSON-lines files: one schema, one parser. The relocated plain-text worker log
sits beside `acquisition.log` rather than inside `run_logs/` — see DD-9.

### 2.3 Public interfaces

```python
# squid/run_logs/config.py
@dataclass(frozen=True)
class RunLogsConfig:
    enabled: bool = True
    level: int = logging.DEBUG
    queue_depth: int = 20000
    drain_timeout_s: float = 5.0
    flush_interval_s: float = 0.5
    capture_fluidics_telemetry: bool = True
    capture_stdout: bool = True
    source_levels: Mapping[str, int] = field(default_factory=dict)
    enable_per_acquisition_log: bool = True
    budgets: "Budgets" = field(default_factory=Budgets)

    @classmethod
    def from_mapping(cls, raw: Mapping[str, str], *, on_problem: Callable[[str], None]) -> "RunLogsConfig": ...
    def as_dict(self) -> dict: ...          # for the FR-13.5 snapshot

# squid/run_logs/sink.py
class RunLogSink:
    @classmethod
    def create(cls, *, acquisition_dir: str, experiment_id: str, run_id: Optional[str],
               config: RunLogsConfig, filename: str = "records.jsonl") -> Optional["RunLogSink"]:
        """Never raises. Returns None if the sink could not be created (FR-1.7)."""

    def emit_event(self, *, source: str, level: int, payload: dict, kind: str = "event",
                   ids: Optional[dict] = None, mcu_elapsed_s: Optional[int] = None) -> None:
        """Never raises, never blocks, never does file I/O on the calling thread."""

    def set_run_id(self, run_id: str) -> None: ...
    def set_fluidics_context(self, *, time_point: Optional[int], fluidic_port: Optional[int]) -> None: ...
    def attach_fluidics_controller(self, controller: Any) -> None: ...    # installs C-9
    def close(self, outcome: str, *, exc: Optional[BaseException] = None) -> None:
        """Idempotent, bounded by config.drain_timeout_s, never raises."""

# squid/run_logs/lifecycle.py
def register(sink: RunLogSink) -> None: ...
def close_all(outcome: str, *, exc: Optional[BaseException] = None) -> None: ...
def install_crash_hooks() -> None: ...      # refcounted; restores previous hooks on last unregister
```

`emit_event`, `RunLogWriter.offer`, and `RunLogHandler.emit` are each wrapped in a bare
`except BaseException` that routes to a rate-limited `squid.logging` warning and returns. There is no
code path from a producer call into a raised exception (FR-4.4, NFR-1.4).

---

## 3. Record format — envelope schema and payload handling

One JSON object per line, UTF-8, `ensure_ascii=False`, `\n`-terminated (FR-2.1). Every key below is
**mandatory on every record**; a value that does not apply is emitted as explicit `null`, never omitted.
FR-3.5 requires this of the correlation identifiers; the design extends it to the whole envelope so a
consumer can always distinguish "not applicable" from "schema drift".

| Field | Type | Mandatory | Meaning |
|---|---|---|---|
| `v` | int | yes | Envelope schema version. `1` for this feature. |
| `ts` | string | yes | ISO-8601 UTC with milliseconds, e.g. `2026-08-03T14:22:31.482Z`. From `record.created` for log records, `time.time()` for events (FR-2.3). |
| `mono_ns` | int | yes | `time.monotonic_ns()` at accept time. A total order that survives a wall-clock step. |
| `seq` | int | yes | Per-sink monotonic accept counter starting at 1. Load-bearing for NFR-2: a reader can localise a gap even without the marker. |
| `src` | string | yes | Logger name (`squid.MultiPointWorker`) or source key (`fluidics.mcu`, `stdout`, `run_logs`) (FR-2.3). |
| `lvl` | string | yes | `DEBUG`/`INFO`/`WARNING`/`ERROR`/`CRITICAL`. Never re-levelled (FR-2.2). |
| `tid` | int | yes | `threading.get_native_id()` on the emitting thread, or `record.thread_id` where the hub filter (`squid/logging.py:49-52`) already set it (FR-2.3). |
| `pid` | int | yes | Emitting process id. Distinguishes the main process from `JobRunner` children. |
| `kind` | string | yes | One of `log`, `event`, `telemetry`, `stdout`, `gap`, `terminal`, `summary`, `config`, `error`. |
| `mcu_elapsed_s` | int \| null | yes | **The Q-1 envelope field** (FR-2.3; §3.3, §12). The MCU's own elapsed-time byte, recorded as read. Provenance only: the vendored controller's `MCU_CMD_time_elapsed`, `msg[27]` at `fv2/software/fluidics/control/controller.py:272`. Non-null on every `telemetry` record; `null` everywhere else. |
| `ids` | object | yes | Correlation block, below. All six keys always present. |
| `msg` | string \| null | yes | Payload for `kind="log"`/`"stdout"`: `record.getMessage()`, verbatim after redaction (FR-2.2). `null` for structured kinds. |
| `payload` | object \| null | yes | Payload for structured kinds. `null` for `log`/`stdout`. |
| `loc` | string \| null | yes | `filename:lineno` for log records; preserves what the baseline text format carried. |
| `exc` | string \| null | yes | Formatted traceback when the record carries `exc_info`. |

`ids` (FR-3), every key always present, `null` when unavailable (FR-3.5):

| Key | Source |
|---|---|
| `experiment_ID` | `control/core/multi_point_controller.py:454` (FR-3.1) |
| `run_id` | `squid/acquisition_state.py:90` via `RunStateWriter.run_id`; `null` before the breadcrumb starts (FR-3.2) |
| `cmd_uid` | host counter read off the fluidics controller after `send_command` (`fv2/.../controller.py:349`) (FR-3.3) |
| `mcu_cmd_uid` | `MCU_received_command_UID` from the decoded frame (`fv2/.../controller.py:327`) (FR-3.3) |
| `time_point` | round index passed to `Fluidics.update_port` at `control/core/multi_point_worker.py:504` (FR-3.4) |
| `fluidic_port` | `self.port_list[index]`, the logical reagent port selected for the round (`control/fluidics.py:305-306`) (FR-3.4) |

`experiment_ID` and `run_id` are stamped on **every** record from the sink's `Correlation` block. The
four fluidics identifiers are `null` on non-fluidics records.

### 3.1 Record kinds

| `kind` | Producer | `payload` shape |
|---|---|---|
| `log` | C-5, from any `squid.*` `LogRecord` | `null`; text in `msg` |
| `stdout` | C-8 | `null`; the captured line in `msg` |
| `event` | `sink.emit_event()` — fluidics run parameters (FR-8.5), command status (FR-9.5), lifecycle notes | caller-supplied dict |
| `telemetry` | C-9 | `{"continuous": {...}}` or `{"discrete": {...}, "changed": [...]}` |
| `config` | sink construction (FR-13.5) | effective `RunLogsConfig` plus resolved paths and provenance |
| `gap` | C-4 (FR-5.1, FR-5.2) | `{"dropped_count": n, "first_ts": …, "last_ts": …, "gap_ms": …, "reason": …}` |
| `terminal` | sink close (FR-1.2 / 1.3 / 1.6) | `{"outcome": …, "exc_type": …, "traceback": …}` |
| `summary` | C-4, the last line written (FR-5.3) | the accounting block (§5.3) |
| `error` | C-2 / C-3 fail-safes (FR-2.4, FR-6.4) | `{"source": …, "failure": "serialisation"\|"redaction", "detail": …}` |

### 3.2 Payload handling — where formatting happens

`record.getMessage()` runs on the **producer** thread (a few microseconds of `%`-interpolation), while
redaction and JSON serialisation run on the **writer** thread. See DD-5: deferring `getMessage()` would
let a mutable log argument change value between emit and format, silently corrupting the verbatim payload
FR-2.2 promises.

Serialisation uses `json.dumps(..., default=_safe_repr)`. If serialisation still raises, C-2 returns a
`kind="error"` record naming the source and the failure; the writer writes that instead and the emitting
thread never learns (FR-2.4).

### 3.3 The telemetry envelope, assembled

Two requirements each supply part of a telemetry record's envelope, and neither states the whole:
**FR-9.3** requires the FR-3 correlation identifiers on every telemetry record, and **FR-2.3** requires
the MCU elapsed-time field on those same records. They do not conflict; they are simply written in two
places. This subsection is the single place the two are assembled, so nobody has to join them by hand.

A `kind="telemetry"` record carries **exactly** the §3 envelope — no extra keys, none omitted — with
these values fixed:

| Field | Value on a telemetry record | Requirement |
|---|---|---|
| `v` | `1` | FR-2.1 |
| `ts` | capture time, ISO-8601 UTC with milliseconds | FR-2.3 |
| `mono_ns` | `time.monotonic_ns()` at accept time | FR-2.3 (ordering) |
| `seq` | per-sink accept counter | NFR-2 |
| `src` | `"fluidics.mcu"` | FR-2.3 |
| `lvl` | `"DEBUG"` | FR-2.3 |
| `tid` / `pid` | emitting thread / process | FR-2.3 |
| `kind` | `"telemetry"` | FR-2.1 |
| **`mcu_elapsed_s`** | **int, never `null` on this kind** — the MCU elapsed-time byte, recorded as read | **FR-2.3** (Q-1) |
| `ids.experiment_ID` | acquisition identity | FR-9.3 → FR-3.1 |
| `ids.run_id` | watchdog run id; `null` before the breadcrumb starts | FR-9.3 → FR-3.2 |
| `ids.cmd_uid` | host per-command counter | FR-9.3 → FR-3.3 |
| `ids.mcu_cmd_uid` | the MCU's echoed command UID | FR-9.3 → FR-3.3 |
| `ids.time_point` | round index | FR-9.3 → FR-3.4 |
| `ids.fluidic_port` | selected reagent port | FR-9.3 → FR-3.4 |
| `msg` | `null` | FR-2.3 |
| `payload` | `{"continuous": {...}}` or `{"discrete": {...}, "changed": [...]}` | FR-9.1, FR-9.2 |
| `loc` / `exc` | `null` | FR-2.3 |

**Why `lvl` may be `DEBUG` here.** On a telemetry record `lvl` is a **record field, not a logging level**:
C-6's `emit_event` is a direct call into the sink — "never raises, never blocks, never does file I/O on
the calling thread" (§2.3) — so telemetry never enters the `squid` logger hierarchy and reaches no other
handler, and `DEBUG` therefore costs nothing. **That bypass is the condition that makes the choice safe**:
routing telemetry through `squid.logging` "for consistency" would put every observed frame on the console
under `--verbose` and into `acquisition.log`, which is precisely the flood DD-6 rejects. If the bypass
ever changes, this level must be revisited with it.

**Naming, stated once so it is not re-litigated.** The envelope key is **`mcu_elapsed_s`**; that is the
name written to file and the name a consumer parses. `MCU_CMD_time_elapsed` is **provenance only** — the
vendored controller's own source variable, read as `msg[27]` at
`fv2/software/fluidics/control/controller.py:272` and documented at `:233` as seconds since the start of
the last internal program. It never appears as a key in `run_logs/`. The classification table in §7.3
pairs the two in exactly this direction: source variable on the left, envelope key on the right.

Worked example — one continuous telemetry record (wrapped here for reading; in the file it is one line):

```json
{"v": 1, "ts": "2026-08-03T14:22:31.482Z", "mono_ns": 812344112233, "seq": 40921,
 "src": "fluidics.mcu", "lvl": "DEBUG", "tid": 5417, "pid": 3312, "kind": "telemetry",
 "mcu_elapsed_s": 37,
 "ids": {"experiment_ID": "2026-08-03_run7", "run_id": "6f0c…", "cmd_uid": 811,
         "mcu_cmd_uid": 811, "time_point": 3, "fluidic_port": 5},
 "msg": null,
 "payload": {"continuous": {"pressures": [12.1, 11.8, 0.0, 0.3], "flowrates": [4.2, 0.0],
                            "vol_ul": 128.5, "measurement_pump_power": 0.42}},
 "loc": null, "exc": null}
```

`mcu_elapsed_s` is recorded exactly as read — not normalised, accumulated, or monotonised — so its reset
to zero stays visible as a program-boundary marker (FR-2.3, Q-1). It is not a monotonic clock. **How often
it is sampled is not a property of this schema**: it is bounded by the two telemetry coverage gaps of
§7.5.

---

## 4. The `run_logs/` sink lifecycle, including shutdown paths

### 4.1 Creation (FR-1.1, FR-1.7)

1. `run_acquisition` (`control/core/multi_point_controller.py:689`) validates, then calls
   `_start_per_acquisition_log()` at `:701` — the method that builds `acq_dir` at `:341` and attaches
   `acquisition.log` at `:344`.
2. A new `_start_run_logs()` runs immediately after: it builds a `RunLogsConfig` from the `_def` values,
   returns early when `enabled` is false, and calls
   `RunLogSink.create(acquisition_dir=acq_dir, experiment_id=self.experiment_ID, run_id=None, config=…)`.
3. `create()` makes `run_logs/`, opens `records.jsonl` in append mode, starts the writer thread, writes
   the `config` record (FR-13.5), constructs `RunLogHandler`, attaches it to the `squid` root, installs
   the stdout tee, and registers with C-7 (which installs crash hooks if this is the first sink).
4. **`create()` never raises.** Any failure is logged through `squid.logging` and returns `None`; the
   acquisition proceeds sinkless. This is deliberately the opposite policy from the main log's
   `sys.exit(1)` at `main_hcs.py:95-97` (FR-1.7, FR-14.3).
5. After `RunStateWriter.start(...)` succeeds at `:911-917`, the controller calls
   `sink.set_run_id(self._run_state_writer.run_id)` (FR-3.2). Records emitted between steps 3 and 5 carry
   `run_id: null`, which is correct and explicit rather than missing.
6. When fluidics is in use, the controller calls `self.fluidics.set_run_context(sink, …)`; the bridge
   emits its FR-8.5 parameters event and calls `sink.attach_fluidics_controller(self.controller)`.

### 4.2 The close state machine

`RunLogSink.close(outcome)` is idempotent and identical on every path:

| Step | Action | Why in this order |
|---|---|---|
| 1 | Flip state `OPEN → CLOSING` (single atomic flag). `offer()` now rejects and counts into `rejected_after_close` instead of enqueueing. | Enqueue must stop **before** the drain, or the drain cannot converge under load. |
| 2 | Enqueue the `terminal` record (outcome; for FR-1.6 also the exception type and traceback). | It must be inside the drained stream so it lands in file order. |
| 3 | Post a `STOP` sentinel carrying an absolute deadline `now + drain_timeout_s`. | The deadline travels **with** the sentinel so the writer, not the caller, enforces it — the writer is the only thread allowed to touch the file (FR-4.3). |
| 4 | Writer drains until the queue is empty or the deadline passes; on deadline it counts abandoned records as dropped (FR-1.5). | Bounded by construction. |
| 5 | Writer flushes any residual drop span as a `gap` record, writes the `summary`, `flush()`es, closes the file, sets `closed_event`. | Makes both NFR-2 identities hold at the last written line. |
| 6 | Caller waits on `closed_event` for `drain_timeout_s + 0.5 s` grace. | Covers the writer's own final write. |
| 7 | Detach the handler via `squid.logging.remove_handler`, remove the stdout tee and restore `sys.stdout`, detach the fluidics tap, unregister from C-7, drop crash hooks if last. | Detaching after the drain means late records still land. |

### 4.3 FR-1.4 — the `os._exit()` path, in full

`main_hcs.py:457` calls `os._exit(exit_code)`. That call **discards the process image without running
`atexit` handlers, `finally` blocks, daemon-thread joins, `__del__`, or any buffer flush.** A design that
relies on any of those loses exactly the records of the crashed run this feature exists to reconstruct.

**Mechanism.** `main_hcs.py:456` calls `logging.shutdown()` immediately before `os._exit()`. The design
attaches to that structurally rather than by registering a callback:

1. Every `logging.Handler` registers itself in the stdlib's module-level `logging._handlerList` during
   `Handler.__init__`. `RunLogHandler` (C-5) is a `logging.Handler`, so it is on that list from
   construction — nothing has to remember to register it.
2. `logging.shutdown()` walks `reversed(_handlerList)` calling `flush()` then `close()` on each, wrapped
   in a `try/except` that swallows failures.
3. `RunLogHandler.close()` calls `self._sink.close(outcome="process-exit")` and then `super().close()`.
   **That is the drain.** It is invoked from the main thread, inside `logging.shutdown()`, at
   `main_hcs.py:456` — one line before the process image is discarded.

**Ordering guarantees relied upon.**

- *Reverse creation order.* `logging.shutdown()` closes last-created first. The console handler is
  created at import (`squid/logging.py:55`), the main log's `RotatingFileHandler` at `main_hcs.py:95`,
  and a `RunLogHandler` only at acquisition start — so `run_logs/` always drains **before** the main log
  closes, and the diagnostics the close path emits (drop totals, drain-timeout warnings) still reach
  `main_hcs.log` and the console. This is what keeps a failed drain visible.
- *Shutdown runs after the abort block.* `main_hcs.py:441-454` already requests an abort and joins the
  acquisition thread for up to 15 s before `:456`. In the common "quit during a run" case the sink has
  already been closed by the normal abort path and step 1 returns immediately.
- *Exceptions are swallowed.* `logging.shutdown()` guards each `flush`/`close`, so a raising drain can
  never prevent `os._exit()` from running (FR-1.7, NFR-1.4).
- *The handler lock is never taken on the emit path.* `logging.shutdown()` acquires each handler's lock
  before `close()`. `RunLogHandler` overrides `handle()` to filter and call `emit()` **without**
  `acquire()`/`release()`, because its only shared state is a thread-safe `queue.Queue` and lock-guarded
  counters. Were it to inherit the stdlib `handle()`, a producer thread emitting during a 5 s drain would
  block on that lock for up to 5 s — a direct NFR-1.1 violation at the worst possible moment.

**Residual loss windows, named and bounded.**

| ID | Window | Bound | How a reader sees it |
|---|---|---|---|
| **R-1** | A thread emitting after the state flips to `CLOSING`. Records arriving before the summary is serialised are counted in `rejected_after_close`; records arriving after it are lost **and uncounted**. | The uncounted window is one `write()` + `close()` — sub-millisecond — times the emitting rate. | `rejected_after_close > 0` for the counted part. The uncounted part is unobservable and is accepted. |
| **R-2** | `SIGKILL`, a segfault, or power loss: `logging.shutdown()` never runs. | Everything still queued (≤ `queue_depth` records) plus the un-flushed userspace buffer. The writer flushes after every drained batch and at least every `flush_interval_s` (default 0.5 s); after a flush the bytes are in the OS page cache and survive `SIGKILL` and a process crash (not a power loss). | No `summary` line. This is what NFR-13 asserts. |
| **R-3** | The writer is blocked inside `write()` on a hung device, so the deadline cannot fire from inside it. | The caller abandons after `drain_timeout_s + 0.5 s` and reports the abandoned count through `squid.logging`, which still reaches `main_hcs.log`. `run_logs/` ends with no summary. | Absence of `summary` in `run_logs/` **plus** an explicit `ERROR` in `main_hcs.log`. |
| **R-4** | Another `os._exit()` site: `software/tests/conftest.py:52` hard-exits after the pytest session for the same segfault reason. | Test-only. Tests close what they construct, per the `tests/conftest.py` convention; a fixture closes any sink they create. | N/A |

**Absence of a `summary` line is itself the signal** that the sink did not close cleanly. A consumer that
does not find `kind="summary"` as the last parseable line must treat the tail as truncated (FR-1.8) and
must not assume the accounting holds. Stated here so that R-2 and R-3 are never silent.

**`atexit` is a secondary only.** C-7 registers `close_all` with `atexit` for entry points that end
normally (scripts, the TCP server). It is explicitly **not** the FR-1.4 mechanism and is not relied on:
`os._exit()` skips it.

### 4.4 The other close paths

| Path | Requirement | Trigger site | Outcome | Shutdown semantics |
|---|---|---|---|---|
| Normal completion | FR-1.2 | `finish_fn` at `control/core/multi_point_controller.py:855-860`, in the same `finally` that already calls `_stop_per_acquisition_log()` at `:860` | `completed` | Ordinary: the worker thread returns, `finally` runs, the bounded drain runs to completion. |
| Abort | FR-1.3 | The same `finish_fn`; outcome chosen from `self.abort_acqusition_requested` (set at `:1074`) | `aborted` | **Also ordinary** — an abort is a cooperative return through the same callback, so nothing is skipped and the drain behaves exactly as on completion. This is the important difference from `os._exit()`. |
| Setup failure before the worker thread starts | FR-1.7 | `run_acquisition`'s `finally` at `:960-969`, beside the existing `_stop_per_acquisition_log()` at `:965` and the breadcrumb `end("error", None)` at `:964` | `error` | Ordinary. |
| Controller shutdown | FR-1.3 | `MultiPointController.close()` at `:1108`, after the abort + join at `:1132-1141` | `aborted` | Ordinary; covers GUI close and test teardown. |
| Uncaught exception | FR-1.6 | C-7 crash hooks | `crash` | Below. |

**Crash path (FR-1.6).** C-7 installs hooks when the first sink opens and restores them when the last
closes (refcounted). For `sys.excepthook` and `sys.unraisablehook` it uses
`squid.logging.register_crash_handler(handler, call_existing_too=True)` (`squid/logging.py:102-156`), so
the pre-existing hook installed at `main_hcs.py:16` still runs afterwards. For thread crashes it installs
its **own** `threading.excepthook` wrapper chaining to whatever is installed at the time, because the
hub's `new_thread_excepthook` (`squid/logging.py:129-138`) passes `value = hook_args.exc_type` and
`tb = type(tb)` — through that seam the traceback FR-1.6 requires is not recoverable (see DD-10).

The crash handler writes the `terminal` record carrying `exc_type` and the formatted traceback, then
closes the sink. Because our handler runs *before* the chained hub handler, the hub's subsequent
`logger.exception("Uncaught Exception!")` reaches `main_hcs.log` but not `run_logs/` — accepted, since
the same traceback is already in the terminal record verbatim. Closing *after* the chained handler was
rejected: it widens the window in which a crashing process holds an undrained sink.

---

## 5. Non-blocking write path, backpressure, and gap markers

### 5.1 The producer path (FR-4.1 – FR-4.5)

Emitting thread: `Logger.handle` → `RunLogHandler.handle` (no handler lock) → level check →
`record.getMessage()` → build the envelope dict (`ts` from `record.created`, `mono_ns`, `seq` from an
atomic counter, `tid`, `pid`, `ids` snapshot, `mcu_elapsed_s: null`) → `queue.put_nowait` → increment
`accepted` → return. No file I/O, no lock held across I/O, no blocking wait (FR-4.1).

The queue is `queue.Queue(maxsize=queue_depth)` — the same bounded-queue, non-blocking-put,
drop-counting pattern `BufferingHandler` already establishes at `squid/logging.py:331`, `:348-350`
(FR-4.2). The writer is a single non-daemon `threading.Thread` owning the file handle; no producer thread
ever opens or writes it (FR-4.3). The writer body is wrapped so no exception escapes to a producer
(FR-4.4); if the writer thread nonetheless terminates before close, the sink sets `writer_dead`, reports
it once through `squid.logging`, and `offer()` stops enqueueing so records cannot accumulate without
bound (FR-4.5).

### 5.2 Drop policy and gap markers (FR-5.1, FR-5.2, FR-5.4)

On `queue.Full` the producer discards the **incoming** record (DD-3), increments `dropped`, and updates a
**pending span** `{count, first_ts, last_ts}` under a short lock. A drop does not write a marker
immediately — that would turn a storm of drops into a storm of writes. The writer flushes the span into
one `gap` record as soon as it can write again, and the span is cleared **only** by a successfully
written marker.

On a write failure of any kind (`ENOSPC` or otherwise) the writer enters `write_error_mode`, counts
subsequent records into the pending span, and retries a probe write at most once per second. When a probe
succeeds it writes the `gap` record and resumes. The acquisition is never told and never stalls (FR-5.2).

Gap markers use the same envelope as any other record, `kind="gap"`, so one parser sees them (FR-5.4).

### 5.3 The NFR-2 accounting identity

Three counters, each owned by exactly one place:

- `accepted` — incremented by the **producer**, and only when `put_nowait()` succeeded. A record that
  never entered the queue was never accepted.
- `dropped` — incremented by the **producer** on `queue.Full`, and by the **writer** on a write failure
  or an expired drain deadline.
- `written` — incremented by the **writer** for each record **that came out of the queue** and reached
  the file, including a `kind="error"` placeholder written in its place.

Records the writer *synthesises* — `gap`, `terminal`, `summary`, `config` — are counted separately as
`synthetic_written` and are deliberately **excluded** from `written`. Including them would break the
identity; this is the most easily-got-wrong detail in the accounting and is asserted directly by a test.

```
summary.records_accepted == summary.records_written + summary.records_dropped
summary.records_dropped  == summary.gap_dropped_total      # Σ over every gap marker written
```

Both are verifiable **from the closing summary alone**, which is what NFR-2 asks. The final residual span
is flushed as a `gap` record immediately before the summary, so the second identity holds even when the
run ends mid-drop. Summary payload:

```json
{"records_accepted": 812344, "records_written": 812301, "records_dropped": 43,
 "gap_markers": 2, "gap_dropped_total": 43, "synthetic_written": 7,
 "rejected_after_close": 0, "write_errors": 0, "bytes_written": 219872311,
 "first_seq": 1, "last_seq": 812344, "outcome": "completed", "drain_timed_out": false}
```

---

## 6. Secret redaction

The 13 families at `.github/scripts/sdd-secret-scan.py:43-72` are **vendored verbatim** into
`squid/run_logs/redaction.py`, in the same lock-step convention that file itself uses for
`hooks/secret-redact.py`. They are copied rather than imported because `.github/scripts/` is not on the
`software/` import path and must not become a runtime dependency of the instrument. A test loads the
scanner by absolute path with `importlib` and asserts the pattern **sources and flags are byte-identical**
between the two lists, so drift fails CI rather than silently weakening redaction (FR-6.1).

**Where it runs.** On the **writer thread**, immediately before serialisation, over the record dict:
every string value of the envelope, every string in `ids`, `msg`, and recursively every string value and
key of `payload`. Pre-serialisation placement matters for the one multiline family
(`private-key-block`, `re.S`): after JSON encoding, a key block becomes one physical line with escaped
newlines and the DOTALL pattern would no longer match its real shape.

**Structure-preserving replacement (FR-6.2).** Three families capture a prefix group
(`authorization-header`, `x-api-key-header`, `secret-assignment`); those substitute
`\1[REDACTED:{family}]`, preserving the key name and the shape of the line. The other ten substitute
`[REDACTED:{family}]` wholesale. The token never contains any portion of the matched value.

**Cost control (NFR-3.2).** Two stages. Stage 1 is a single compiled alternation of all 13 sources with
`re.I | re.S`, used only as a boolean prefilter; inline `(?i)` markers are stripped when composing it,
which makes the prefilter strictly *more* permissive than the family set and therefore incapable of
introducing a false negative. Stage 2 runs the 13 substitutions only when stage 1 hits — which for
essentially every instrument record it does not.

**Fail closed (FR-6.4).** If redaction raises for a record, the writer writes a `kind="error"` record
naming the source and the failure and **does not** write the original. It counts as `written`, so the
NFR-2 identity is unaffected.

**Not disableable (FR-6.3).** No key, env var, or flag exists. `RunLogsConfig` has no redaction field, and
a test asserts no `[LOGGING]` key name contains `redact`.

---

## 7. Fluidics logger and MCU telemetry capture

### 7.1 Why `software/fluidics_v2/` is not edited — read this before "improving" FR-8.6

`software/fluidics_v2/` **is a git submodule on `master`.** Edits inside it are **not tracked by this
repository at all**: they are uncommittable changes to a foreign repo, they never appear in this repo's
diff, and they are destroyed by the next `git submodule update`. A capture mechanism that depends on a
line added under `software/fluidics_v2/` therefore does not exist as far as this repository is concerned,
and evaporates on any fresh clone or submodule sync — including in CI, which does not initialise
submodules at all.

This is not merely the convenient reading of A3; it is the only correct option available today. It also
preserves D5: this feature stays independent of `fluidics-vendor-stabilize`, the feature that will
eventually vendor that tree in-tree. **Every fluidics capture path below is therefore either in
`control/fluidics.py` (Squid-side, tracked) or a runtime wrapper installed on an object the bridge
already owns.** An implementer who finds themselves opening a file under `software/fluidics_v2/` to
satisfy FR-8.6 has left this design.

### 7.2 The bridge (FR-8.1 – FR-8.5)

`control/fluidics.py` today creates no logger and prints five times.

| Change | Anchor | Requirement |
|---|---|---|
| `log = squid.logging.get_logger(__name__)` at module level | top of `control/fluidics.py` | FR-8.1, NFR-11 |
| The four default `worker_callbacks` lambdas emit through `log` instead of `print` | `control/fluidics.py:58-61` | FR-8.2, NFR-11 |
| The port-name dump emits through `log.info` instead of `print` | `control/fluidics.py:88` | FR-8.1, NFR-11 |
| `log_callback` guarded — `if callable(self.log_callback): self.log_callback(msg)` — and the diagnostic is **always** logged | `control/fluidics.py:264`, `:271`, `:305` | FR-8.3, FR-8.4, NFR-4 |
| `update_port` records the round index it was given, not only the interpolated port name | `control/fluidics.py:305-306` | FR-3.4 |
| New `set_run_context(sink, experiment_id, run_id)`, called by the controller at acquisition start | new | FR-3.1, FR-3.2 |
| New `record_run_parameters()` — one `event` record with the round list, the port→reagent mapping, the sequence-file path plus a SHA-256 digest of its contents, the before/after-imaging partition, and the fluidics configuration path | sourced from `:311`, `:83-87`, `:129`, `:149-150`, `:36` | FR-8.5 |

FR-8.5 writes to `run_logs/`, not to `acquisition.yaml`, so the frozen `acquisition.yaml` field set
(NFR-7) is untouched. The waste-port literal at `control/fluidics.py:100` is **recorded** in the
parameters event and **not corrected** — recording is in scope, correcting is not.

The `log_callback` seam survives for GUI display (`control/widgets.py:9931` keeps working) but stops being
the transport: the same message now reaches `squid.logging` unconditionally, so a headless driver gets it
and an unassigned callback cannot raise `TypeError` (FLA-F-096).

### 7.3 The telemetry tap (FR-9) — C-9

`control/fluidics.py:95` constructs the controller. Immediately afterwards, when
`capture_fluidics_telemetry` is set, `Fluidics` calls `sink.attach_fluidics_controller(self.controller)`,
which installs `FluidicsTelemetryTap`. The tap replaces two **instance attributes** with wrappers that
call through to the original bound methods and return their results unchanged:

- `controller.get_mcu_status` — after the call returns, snapshot `controller.recorded_data`
  (`fv2/software/fluidics/control/controller.py:326-339`) and build the records below. Returns the
  original `MCU_command_execution_status` untouched; that value is also what FR-9.5 captures.
- `controller.send_command` — after the call returns, read `controller.cmd_uid`
  (`fv2/.../controller.py:349`) into the tap's current-command context so subsequent records carry
  `cmd_uid` (FR-3.3), and emit one `event` record naming the command.

Instance-attribute wrapping (DD-7) means only the object the bridge created is affected, and that the
vendored `wait_for_completion` (`controller.py:192-198`), which calls `self.get_mcu_status()`, resolves to
the wrapper through normal attribute lookup — so polling inside that loop is captured without wrapping it
separately, which would double-record. That loop is also the **only** production caller, which is what
bounds coverage to what §7.5 describes.

Classification, per status frame the host actually reads, applying the §12 amendment (the coverage bounds
are §7.5, not this table):

| Group | Keys in `recorded_data` | Policy |
|---|---|---|
| Continuous | `pressures` (4), `flowrates` (2), `vol_ul`, **`measurement_pump_power`** | One `telemetry` record per status frame the host reads — bounded above by the MCU's one frame per 60 ms, and only for the duration of a command (FR-9.1 as amended; §7.5) |
| Discrete | `selector_valves_pos` (5), `bubble_sensor_states`, `solenoid_valves` | One baseline record of all discrete fields at capture start, then a record only when a value differs from the last recorded value, listing the changed keys (FR-9.2, L-2) |
| Envelope | `MCU_CMD_time_elapsed` — source variable only, `msg[27]` at `controller.py:272` | Emitted under the envelope key **`mcu_elapsed_s`** on every telemetry record (FR-2.3, Q-1; assembled in §3.3, rationale in §12) |
| Identity | `MCU_received_command_UID`, `MCU_received_command`, `MCU_command_execution_status`, `MCU_interal_program` | `ids.mcu_cmd_uid` plus an `event` record for the execution status (FR-3.3, FR-9.5) |

**FR-9.4 — no change to device interaction.** The wrapper adds no serial traffic, no sleep, no poller,
thread, or timer, and no lock around the device call, and it alters neither arguments nor return values.
Deliberately **no lock** is taken across "call + read `recorded_data`": a lock would serialise concurrent
callers of `get_mcu_status`, which is a timing change to the instrument. The cost is a rare interleaving
if two threads poll concurrently — and that is exactly what `mcu_elapsed_s` plus `seq` let a reader
detect. Fidelity loses to NFR-7, and the loss is detectable rather than silent. What this costs in
coverage, and why buying that coverage back is forbidden, is §7.5.

**`FluidControllerSimulation` implements none of this** — no `get_mcu_status`, no `recorded_data`, no
`cmd_uid` (`fv2/.../controller.py:742-756`). The tap is therefore duck-typed: it wraps only attributes
that exist, logs one `DEBUG` line naming what it skipped, and never raises. On a stock simulation run no
telemetry is produced, the same shape as L-3. §11 explains how the path is still tested.

### 7.4 Vendored-tree diagnostics (FR-8.6) — C-8

Diagnostics inside `fluidics_v2` are bare `print()` to `sys.stdout`, which carries no handler and is not
redirected anywhere (map-06 §1.3). Without editing the submodule, the only in-process mechanism is to
**tee** `sys.stdout`.

`StdoutTee` wraps the existing `sys.stdout`, forwards every `write()` to it unchanged (so console
behaviour is identical), accumulates into a line buffer, and offers each completed line to the sink as
`kind="stdout"`. It is installed at sink creation when `capture_stdout` is true and removes itself at
close, restoring the exact previous object. Required properties, all tested: never raises (a failure
disables the tee and logs once); re-entrancy-guarded by a thread-local flag so a sink diagnostic that
itself prints cannot recurse; delegates `fileno`, `isatty`, `encoding`, `errors`, and `buffer` to the
wrapped stream; no-op when `sys.stdout is None` (Windows `pythonw.exe`).

**Stated limitation:** the tee is a Python-level object, so it captures only in-process writes — a child
process inheriting fd 1 writes past it. Accepted for phase 1, because the fluidics work runs in a thread
of this process (`control/fluidics.py:277`), which is the case FR-8.6 targets. Second consequence: the tee
captures *all* stdout, including the remaining `print()` sites under `control/`. That is a feature for a
run log, and `src="stdout"` lets a consumer separate it.

### 7.5 What the tap can see — the two coverage gaps (FR-9.1 as amended)

**FR-9.1 no longer promises the MCU's full 16.7 Hz frame rate, and nothing in this design delivers it.**
The tap is a wrapper around reads the host already performs, so it observes exactly what the host
observes and nothing more: a continuous record is written **whenever the host reads an MCU status frame**,
bounded above by the MCU's emission rate of one 30-byte frame per 60 ms, and only **for the duration of
each fluidics command**. Two distinct gaps follow. Both are recorded as **L-4 in `requirements.md`** —
that document's *telemetry-coverage* limitation, which is **not** the L-4 of §14 below (this design
numbers its own limitations independently and its L-4 is about provisional budgets; do not conflate the
two). They are restated here, with the mechanism, so that an implementer who reads only §7 still leaves
with both.

**Gap 1 — nothing is captured between commands.** `get_mcu_status()`
(`fv2/software/fluidics/control/controller.py:206-213`) is reached from exactly one production site: the
busy loop in `wait_for_completion()` (`:192-198`), itself reached only from `selector_valve.py:54`,
`:58`, `:64` and `disc_pump.py:14`, `:18`, `:22`. The host therefore reads the port **only while a
command is in flight**. Between commands nothing polls, the wrapper is never invoked, and no frame is
captured — however long that interval lasts.

**Gap 2 — frames are lost even inside a command.** `get_mcu_status()` reads through
`read_received_packet_nowait(discard_buffer=True)`: the buffer is drained and **only the most recent
packet survives** each call. Frames emitted between two consecutive reads are discarded by the existing
code before any capture wrapper can observe them. Inside a command window the effective sample rate is
therefore the host's poll rate, **not** the MCU's 16.7 Hz emission rate. Wrapping `get_mcu_status` cannot
recover them, because the loss happens beneath the wrapped call.

**Do not "fix" this by adding a poller.** A background thread, timer, or poll loop introduced to raise the
capture rate is **forbidden by FR-9.4** — it is added device interaction existing solely to satisfy a
capture target, which inverts the cross-cutting rule that observation must not change instrument
behaviour (NFR-7) — and FR-9.1 as amended says so in terms: no poller, thread, or timer of our own. It is
also technically counterproductive: a second reader would **contend with the existing consumer over the
same discarding read path**, and because each read drains the buffer, the poller and `wait_for_completion()`
would steal frames from one another — degrading the very command-completion detection the fluidics stack
depends on. Closing either gap properly is a fluidics change, not a logging one. §11's Tier-1 test makes
this machine-checkable rather than prose-enforced: it asserts the tap creates no thread and no timer.

**Consequences carried by this design.** (a) A telemetry series in `run_logs/` is a record of *what the
host observed*, not of what the instrument emitted; absence of a frame is not evidence of absence of an
event, and rates, integrals, or durations must not be computed from inter-record intervals without
accounting for both gaps. (b) `mcu_elapsed_s` (§3.3) and `seq` are what let a reader localise where
coverage thinned. (c) NFR-6.1's 60,000 records per fluidics-hour is an **upper bound**, not an expected
value; the NFR-6.2 ceiling is unaffected because it bounds from above, and the NFR-6.2 test drives all
60,000 frames through the tap directly, so neither gap lowers what that test writes.

---

## 8. The nine unconfigured-root-logger modules

One line each, at the anchors the recon enumerates: `control/widgets.py:13`, `control/modbus_rtu.py:11`,
`control/default_config_generator.py:33`, `control/models/acquisition_config.py:32`,
`control/models/confocal_config.py:16`, `control/models/filter_wheel_config.py:14`,
`control/models/illumination_config.py:17`, `control/models/hardware_bindings.py:17`,
`control/models/camera_registry.py:14`.

`logging.getLogger(__name__)` → `squid.logging.get_logger(__name__)` (FR-10.1). No message string, level,
or call-site argument changes (FR-10.2). Because these modules live under `control/` and not `squid/`,
passing `__name__` yields `squid.control.models.…` and **not** a `squid.squid.*` name — the double-prefix
defect at `squid/logging.py:76` only bites modules inside the `squid` package (FR-10.4).

Two regression gates in C-16: a test that fails if the predicate
`rg -n "logging\.getLogger\(__name__\)" software/control/` returns anything (baseline 9 → target 0,
FR-10.3), and a test that imports the touched modules and asserts no `squid.squid.*` name appears in
`logging.Logger.manager.loggerDict` beyond the eight known-existing ones, held as an exact allowlist
(FR-10.4).

---

## 9. The worker-log path defect (D2)

**Today.** `control/core/multi_point_worker.py:256` calls `squid.logging.get_current_log_file_path()`,
which returns the **first** `FileHandler`/`BaseRotatingHandler` on the squid root
(`squid/logging.py:282-284`). `RotatingFileHandler` subclasses `FileHandler`, and the main log's handler
is attached first (`main_hcs.py:95`) while the acquisition handler is attached last
(`multi_point_controller.py:701` → `:344`), so the answer is always `main_hcs.log`. The child derives
`f"{base}_worker{ext}"` and opens it with `replace_existing=True`
(`control/core/job_processing.py:948-952`), so two runners compute the same path and clobber each other
(FLA-F-092). Separately, a **pre-warmed** runner is constructed with `log_file_path=None`
(`multi_point_controller.py:271-275`) and `set_acquisition_info` only mutates the parent's copy
(`job_processing.py:878-886`), so a pre-warmed child gets no file sink at all.

**The fix, in four parts.**

1. **Delete the derivation.** `multi_point_worker.py:256` no longer calls `get_current_log_file_path()`.
   The worker builds an explicit `WorkerLogTarget(acquisition_dir, experiment_id, run_id, runner_label)`
   from the acquisition identity it already holds — the same `self.experiment_path` it passes into
   `AcquisitionInfo` at `multi_point_worker.py:154`. Resolution is derived from identity, never from
   handler order (FR-11.2).
2. **Qualify the paths.** The child opens `{acquisition_dir}/worker_{runner_label}_{pid}.log` for the
   plain-text sink and `{acquisition_dir}/run_logs/worker_{runner_label}_{pid}.jsonl` for its own
   `RunLogSink`. `runner_label` is the job class the runner serves. Two live runners cannot collide,
   because both the label and the pid differ (FR-11.1, FR-11.3, NFR-12).
3. **Non-destructive attach.** `add_file_handler(..., replace_existing=False)`; a `None` return is logged
   and the child continues without the text sink. The child never removes or closes a handler bound to a
   path it did not create (FR-11.4).
4. **Reach the pre-warmed child.** `JobRunner` gains `configure_run_logging(target)`, which stores the
   target locally *and* posts it as a typed control message on the existing input queue. `run()`'s loop
   already skips a `None` sentinel (`job_processing.py:972-974`); it gains one branch recognising the
   target message and calling `_attach_worker_logging(target)`. A runner constructed with a target applies
   it at the top of `run()`; a pre-warmed runner applies it when the message arrives. Both converge on one
   function.

The child's `RunLogSink` stamps `experiment_ID` and `run_id` from the target on every record (FR-11.5).
Its `RunLogHandler` drains on the child's normal return; a `terminate()` (`job_processing.py:917-919`) is
an R-2-class loss bounded by the flush interval.

**C-10, the hub change at `squid/logging.py:274`.** `get_current_log_file_path()` loses its only
production caller. Rather than delete a public function, its contract is made explicit and deterministic:
it prefers the `BaseRotatingHandler` (the main log), documents that it must **not** be used to derive a
per-acquisition path, and gains a sibling `get_file_handler_paths()` returning every file sink in attach
order for callers that want a choice. A unit test pins the selection against the replica handler stack the
recon used — `StreamHandler`, `RotatingFileHandler(main_hcs.log)`, `FileHandler(acquisition.log)`.

---

## 10. Configuration surface (FR-13), including the A4 tunables

### 10.1 The surface and where it is read

The precedent is exact: `[GENERAL] enable_memory_profiling` is read from `CACHED_CONFIG_FILE_PATH` at
`control/_def.py:1477-1485` inside a `try/except` that warns and continues, and has a GUI checkbox at
`control/widgets.py:1545-1547`. FR-13 extends that pattern rather than inventing one: a new `[LOGGING]`
section in the same cached `.ini`, read in a new block immediately after the `[GENERAL]` block at
`control/_def.py:1497`, with the same `except Exception → log.warning → keep defaults` shape (FR-13.6).

`control/_def.py` collects raw strings and calls
`squid.run_logs.config.RunLogsConfig.from_mapping(raw, on_problem=log.warning)`. All validation, range
checking, and default substitution live in C-1, where they are testable headless and where a bad value
produces a warning plus the documented default rather than an exception (FR-13.6). `control` → `squid` is
an existing, allowed direction.

| `[LOGGING]` key | Type | Default | Governs | Requirement |
|---|---|---|---|---|
| `enable_run_logs` | bool | `True` | whether `run_logs/` is written at all | FR-13.2 |
| `run_logs_level` | level name | `DEBUG` | the sink's own level | FR-13.2, FR-7.1 |
| `run_logs_queue_depth` | int > 0 | `20000` | FR-4.2 bounded queue | FR-13.2 |
| `run_logs_drain_timeout_s` | float > 0 | **`5.0`** | FR-1.5 bounded drain | FR-13.2, **A4** |
| `run_logs_flush_interval_s` | float ≥ 0 | `0.5` | the R-2 loss bound / NFR-13 | FR-13.2 |
| `run_logs_capture_fluidics_telemetry` | bool | `True` | the FR-9 tap | FR-9.6, FR-13.2 |
| `run_logs_capture_stdout` | bool | `True` | the FR-8.6 tee | FR-13.2 |
| `run_logs_source_levels` | `name=LEVEL,…` | `""` | per-source level overrides | FR-13.2 |
| `enable_per_acquisition_log` | bool | `True` | the existing `ENABLE_PER_ACQUISITION_LOG` at `control/_def.py:836`; sole reader `multi_point_controller.py:334` unchanged | FR-13.3 |
| `budget_emit_p999_us` | float | **`200`** | NFR-1.1 threshold | **A4** |
| `budget_redaction_p99_us` | float | **`50`** | NFR-3.2 threshold | **A4** |
| `budget_runtime_overhead_ratio` | float | **`1.01`** | NFR-1.2 threshold | **A4** |
| `budget_bytes_per_fluidics_hour` | int | **`30000000`** | NFR-6.2 ceiling | **A4** |
| `budget_nonfluidics_size_factor` | float | **`3.0`** | NFR-6.3 ceiling | **A4** |

### 10.2 The A4 tunables specifically

**Every numeric budget A4 names is a key in the table above with a documented default. None is
hardcoded.** They compose into FR-13's declarative surface rather than a parallel mechanism (DD-8): one
defaults table, one parse path, one snapshot record, one file an operator already edits.

The five `budget_*` keys are **observational**: the test suite reads them through the same
`RunLogsConfig` object, and they are recorded in the FR-13.5 snapshot, but **no runtime code path
branches on them**. That property is deliberate — a mis-set budget can change what CI asserts, but can
never change what the instrument does. `run_logs_drain_timeout_s` is the one A4 figure that *is* runtime
behaviour, and it is bounded and fail-safe by construction.

All six figures are **unvalidated pending a hardware run**; see L-4 in §14.

### 10.3 Defaults, the snapshot, and the FR-7.3 trap

**FR-13.4 — defaults preserve current behaviour.** With no `[LOGGING]` section present: `main_hcs.log`
unchanged (`squid/logging.py:196-198`), console at `INFO` (`:63`), per-acquisition log enabled
(`_def.py:836`), worker level from `SQUID_WORKER_LOG_LEVEL` defaulting to `INFO`
(`job_processing.py:939-946`). The only behavioural delta from installing this feature with default
configuration is that `run_logs/` now exists — which is the feature.

**FR-13.5 — the snapshot.** The first record the sink writes is `kind="config"`, carrying
`RunLogsConfig.as_dict()` plus the resolved `run_logs/` path, the experiment ID, the run ID if known, the
pid, and the repository-state provenance string the caller passes in. It is written before any other
record, so even a truncated file identifies its own configuration.

**FR-7.3, and the trap inside it.** `set_stdout_log_level` skips only `logging.FileHandler` instances
(`squid/logging.py:97-98`). `RunLogHandler` is **not** a `FileHandler` — it owns a queue, not a file — so
as the hub stands, `--verbose` (`main_hcs.py:91-93`) or the `JobRunner` child's
`set_stdout_log_level(INFO)` (`job_processing.py:944`) would silently raise the sink's level and halve
capture. C-10 therefore adds one additive condition at `squid/logging.py:95-99`: also skip a handler
carrying `_squid_sink_level_locked = True`. No existing handler carries the attribute, so no existing
behaviour changes, and the hub's stated intent — file sinks always capture everything — is extended to
the sink that most needs it. A test asserts the sink's level survives both calls.

---

## 11. Testing strategy

All tests run inside the standard `cd software && python3 -m pytest` invocation and close what they
construct, per `tests/conftest.py` (NFR-5). Layout mirrors the package tree: `tests/squid/run_logs/`,
`tests/control/test_fluidics_logging.py`, `tests/control/core/test_worker_log_path.py`,
`tests/tools/test_analyze_acquisition_logs_pinning.py`.

| Capture path | Hardware-free driver |
|---|---|
| `squid.*` logging ingress | Direct `logger.debug(...)` against a sink on `tmp_path` — no hardware at all |
| Acquisition engine (FR-7.2) | A simulated `MultiPointController` run on the existing substrate (simulated cameras + `control/firmware_sim_serial.py`), asserting the timing-report block and `[MEM]` lines appear in `records.jsonl` |
| Fluidics bridge (FR-8.1 – 8.5) | `Fluidics(simulation=True)` → `FluidControllerSimulation`, `SyringePumpSimulation`, `TCMControllerSimulation`; `log_callback=None`; no `QApplication` constructed (also the NFR-4 test) |
| Fluidics telemetry (FR-9) | **Two tiers**, below |
| Stdout tee (FR-8.6) | `print()` from a worker thread; assert the line appears with `src="stdout"` *and* on the original stream |
| Worker sink (FR-11) | A real `JobRunner` in simulation, exercised both pre-warmed and freshly constructed |
| Crash path (FR-1.6) | Raise from a `threading.Thread` and from the main thread with the hooks installed; assert `terminal` carries type and traceback |
| `os._exit()` drain (FR-1.4) | Subprocess that builds a sink, emits N records, calls `logging.shutdown()` then `os._exit(0)`; the parent asserts the `summary` line exists and both identities hold |
| Truncation (FR-1.8, NFR-13) | Subprocess `SIGKILL`ed mid-run; parent asserts every line but at most the last parses cleanly |

**Two-tier fluidics telemetry testing.** `FluidControllerSimulation` (`fv2/.../controller.py:742-756`)
implements none of `get_mcu_status`, `recorded_data`, or `cmd_uid`, and CI does not initialise submodules
— so a test importing the vendored decoder would skip in CI, and a skipped test is not verification.

- **Tier 1 (always runs).** `tests/squid/run_logs/fakes.py` provides `FakeFluidController`, a stdlib-only
  double implementing the pinned contract: a `recorded_data` dict with exactly the twelve keys of
  `controller.py:326-339`, a `get_mcu_status()` returning the execution status, and an incrementing
  `cmd_uid`. It drives the tap through continuous/discrete classification, the Q-1 envelope field, the
  identifiers, and the FR-9.4 pass-through assertions. It also makes **FR-9.4 machine-checkable rather
  than prose-enforced**: the test asserts that installing the tap and driving a full command creates **no
  new thread and no timer** — `threading.enumerate()` is unchanged across install, capture, and teardown,
  and no `threading.Timer` is constructed — and that the underlying controller is called exactly as often
  as it is without the tap. This is the guard on §7.5's argument, which holds only for as long as no
  poller exists; it sits in Tier 1 deliberately, because a submodule-gated skip is indistinguishable from
  a pass.
- **Tier 2 (submodule-gated, `pytest.importorskip`).** Where `software/fluidics_v2/` is present, a
  contract test constructs a real `FluidController("sim", use_cobs=False)` and injects a fake serial
  object exposing `in_waiting` and `read()` — all that `read_received_packet_nowait` uses
  (`controller.py:104-148`) — then feeds synthetic 30-byte frames and asserts (a) the real decoder
  produces exactly the key set Tier 1's double declares, and (b) the tap records the same values. This
  pins the double against reality without editing the submodule and without requiring it in CI.

**Characterisation tests (FR-12).** One test per regex application in
`tools/analyze_acquisition_logs.py:109`–`:183` (14 in total, C-1 of requirements). Each re-declares the
analyser's pattern literally in the test — so a change on either side fails — drives the *producing* code
to emit its message into a captured handler, and asserts the pattern matches. The `send_trigger` test
additionally asserts `record.levelno == DEBUG` (`control/utils.py:565`), and the timer-report test runs
against the full multi-line block from `TimingManager.get_report()` (`control/utils.py:608-613`) with
`re.MULTILINE`, pinning the leading whitespace produced by the `{:>30}` field width at `:594` (FR-12.3).
An end-to-end test parses a simulated run's `acquisition.log` through `parse_acquisition_log` and asserts
`num_images > 0` and a non-empty `timer_stats`, catching a rewording the per-pattern tests could miss
(FR-12.4).

**Fault injection (NFR-1.3, NFR-1.4).** Four faults, each a fixture patching one seam: the writer raises
on every write; a write raises `OSError(ENOSPC)`; `run_logs/` is chmod `0o500`; the queue is pre-filled to
capacity and never drained. Each runs a full simulated acquisition and asserts identical image count and
identical `coordinates.csv` content versus a sink-disabled control run, and that no exception reached a
producer thread.

**Accounting (NFR-2).** Saturate a depth-8 queue with a stalled writer, force ≥ 1000 drops, release,
close, then parse `records.jsonl` and assert both identities **from the summary alone**, that every `gap`
carries `dropped_count > 0` and `gap_ms >= 0`, and that `seq` is strictly increasing with no duplicates.

**Redaction (NFR-3).** One planted positive control per family, pushed through a real capture path, with
the assertion that no portion of the planted value appears anywhere under `run_logs/` (NFR-3.1); a
benchmark against `budget_redaction_p99_us` (NFR-3.2); and a run of `.github/scripts/sdd-secret-scan.py`'s
`scan_content` over the fault-injection suite's output expecting zero findings (NFR-3.3).

**Boundary and convention gates.** No `control` import under `squid/run_logs/` and the `squid/` → `control/`
count held at ≤ 20 (NFR-10); no `control` import in `squid/acquisition_state.py` or `acquisition_watchdog/`
(NFR-9); no `qtpy`/`PyQt5`/`control.widgets`/`control.gui_hcs` in `sys.modules` after importing
`squid.run_logs` in a clean subprocess (NFR-4); `print()` count under `software/control/` at ≤ 238, expected
233 after FR-8.1/8.2 (NFR-11); two concurrent simulated acquisitions writing to separate, uninterleaved
`run_logs/` directories (NFR-12).

**Budget tests.** All five read their threshold from `RunLogsConfig().budgets`, so each A4 figure is
declared exactly once (§10.2), and they are marked as a selectable group so the reference runner can be
recalibrated without editing test bodies.

---

## 12. Amendments to scope (Q-1 → O2)

Scope `O2` classifies the 30-byte MCU status frame into two categories: **continuous** (four pressures,
two flow rates, integrated volume), recorded per frame, and **discrete** (five valve positions, bubble
sensors, solenoid word), recorded on transition. It leaves **pump power** and **elapsed time**
unclassified. This design amends O2 as follows. A reader comparing this document against `scope.md`
should look here for the difference. One bound applies to everything below and is not re-argued in each
bullet: O2's "per frame" means **per frame the host reads**, per FR-9.1 as amended, with the two coverage
gaps of §7.5.

- **Pump power → continuous.** The classification is the decision here; the capture rate is FR-9.1's and
  is whatever §7.5 allows. Pump power is an analog actuator level whose transients are exactly what
  explains a pressure or flow anomaly, and it is the physical driver of the integrated volume that O2
  already classifies as continuous. Recording an effect at the continuous group's capture rate while
  sampling its cause only on transition would be incoherent. It is already decoded inside the same frame
  (`fv2/software/fluidics/control/controller.py:255`, `measurement_pump_power`), so it costs nothing
  extra to write. Group membership carries **no** promise of 16.7 Hz coverage: pump power inherits the
  same bound as the rest of the continuous group.
- **Elapsed time → neither continuous nor discrete. It becomes a mandatory *envelope* field.** This
  **widens O2's classification scheme by a third category**, which is why it is recorded as an amendment
  rather than as a sorting of two more fields into the existing two.

  > **Corrected rationale (2026-08-04).** An earlier revision of this section justified the envelope
  > placement by asserting that `MCU_CMD_time_elapsed` "is the MCU's own monotonic timebase: it changes
  > on every frame". **That premise is false and is withdrawn in full.**
  > `fv2/software/fluidics/control/controller.py:233` documents byte 27 as *"elapsed time since the start
  > of the last internal program (in seconds)"*, and `:272` reads it as `msg[27]` — a **single byte**:
  > 1-second resolution, range 0-255, **reset at each internal program start**. At the ~16.7 Hz frame
  > rate it therefore changes roughly once per **17** frames, wraps after 256 s, and is **not monotonic
  > across programs**. The conclusion below is unchanged; only the reasoning that reached it was wrong.

  The correct grounds for the envelope placement are:

  1. **It rides along for free.** Continuous records are already being written whenever the host reads a
     frame (FR-9.1 as amended), so carrying one additional byte inside records that exist anyway costs
     nothing.
  2. **Discrete classification would be actively worse.** Treating it as on-transition would emit its own
     transition record roughly once per second, for a value already present in the telemetry records
     being written anyway — strictly more volume for strictly no more information.
  3. **Its reset is a program-boundary marker.** Because it zeroes at each internal program start, the
     transition to a lower value identifies a new MCU program beginning. That is a correlation signal,
     which is what an envelope is for, rather than a fluid-path measurement.
  4. **It measures nothing about the fluid path**, so carrying it as a payload measurement alongside
     pressures and flow rates would misdescribe it.

  It is carried as `mcu_elapsed_s` in the envelope of **every** record — non-null on every `telemetry`
  record, explicit `null` elsewhere (§3, assembled in §3.3). Readers must **not** treat it as a monotonic
  clock: it is bounded, low-resolution, and resets. It supports program-boundary detection and coarse
  MCU-vs-host reconciliation, not frame-level ordering.

A test asserts the invariant: **no `kind="telemetry"` record may carry `mcu_elapsed_s: null`.**

---

## 13. Design decisions and rejected alternatives

**DD-1 — The sink package lives in `squid/`, not `control/`.** Alternative: `control/core/run_logs.py`,
shorter and closer to its only current caller. Rejected because the `JobRunner` child and future non-GUI
drivers need it, and because a `control`-resident sink invites a `squid/` → `control/` import later. The
cost is that every value must be passed in — which is also what makes the package headless and unit
testable.

**DD-2 — The drain hangs off `logging.shutdown()`, not `atexit`.** Alternatives: an `atexit` handler
(does not run under `os._exit()`, so it fails the one requirement it exists for); a non-daemon writer
thread relying on interpreter join (`os._exit()` joins nothing); an explicit call inserted before
`main_hcs.py:457` (works, but only for that one entry point, and a future entry point silently loses the
drain). Being a `logging.Handler` means the stdlib's own registry carries the sink, so any entry point
that already calls `logging.shutdown()` gets the drain for free.

**DD-3 — Drop the newest record on a full queue (resolves Q-2).** Alternative: drop the oldest, keeping
the freshest context near a crash. Rejected: dropping the oldest needs a `get()` + `put()` on the producer
thread, adding work to the hot path and racing the writer, and it fragments the loss into a
non-contiguous set, which makes a marker's `[first_ts, last_ts]` meaningless. Drop-newest keeps `offer()`
O(1) and keeps every gap one contiguous span. Both satisfy NFR-2.

**DD-4 — `run_logs/` is deleted if and only if the acquisition folder is (resolves Q-3).** The sink adds
no retention mechanism, no rotation, and no pruning; it inherits the folder's lifecycle exactly. This
confirms the reading scope already implies and adds nothing to it.

**DD-5 — Message formatting on the producer thread; redaction and serialisation on the writer.**
Alternative: queue the raw `LogRecord` and do everything on the writer, minimising producer cost.
Rejected: `record.args` may reference mutable objects, so deferred formatting can record a value the
caller never logged — a silent fidelity bug in a feature whose entire purpose is fidelity. The producer
pays a few microseconds for `getMessage()`; the expensive work (regex, JSON, I/O) still moves off-thread.

**DD-6 — Structured payloads use a direct `emit_event()` ingress, not `logger.debug(..., extra=...)`.**
Alternative: a single logging ingress with the payload smuggled in `extra`. Rejected: it forces every
structured producer to fabricate a message string, routes telemetry through every other handler on the
`squid` root — including the console and `acquisition.log`, which would flood the text log and cut against
NFR-8's spirit — and makes a payload's fate depend on level filtering meant for text. This bypass is also
what makes the `lvl: "DEBUG"` on telemetry records safe (§3.3): a DEBUG record reaches the sink and
nothing else, whereas restoring the logging ingress would drown the console in frames under `--verbose`.

**DD-7 — The telemetry tap wraps instance attributes, not the class.** Alternative: patch
`FluidController.get_mcu_status` at class level. Rejected: it affects every instance in the process,
including any built by a test or a second driver, and it is harder to remove cleanly. Instance wrapping is
scoped to the object the bridge built and detaches with the sink.

**DD-8 — The A4 budgets live in `[LOGGING]` as `budget_*` keys read by the tests.** Alternatives: a
separate `tests/budgets.yaml` (a parallel configuration mechanism, which A4 rules out) or module constants
in the test files (hardcoded, which A4 also rules out). The chosen form gives one defaults table, one
parse path, and a snapshot record — while the "no runtime code path branches on a budget" rule keeps a
mis-set threshold from ever reaching the instrument.

**DD-9 — The plain-text worker log moves beside `acquisition.log`, not into `run_logs/`.** Alternative:
put it in `run_logs/`. Rejected: it would make `run_logs/` heterogeneous (a text file among JSON lines,
requiring a second parser) and would consume the NFR-6.3 budget with a duplicate of records already
present there in structured form. FR-11.1's "inside the acquisition directory of the run it belongs to"
is satisfied either way.

**DD-10 — The hub's `threading.excepthook` signature defect is worked around, not fixed.**
`squid/logging.py:129-138` passes the exception *type* as the value and `type(tb)` as the traceback, so
FR-1.6's traceback is not recoverable through that seam. Alternative: fix the hub. Rejected for this
feature: it would change what the existing crash handler logs, which is behaviour this feature promised
not to touch (NFR-7, NFR-8), and no requirement asks for it. C-7 chains its own `threading.excepthook`
wrapper instead, which costs nothing and leaves the hub bit-identical. Worth raising as a separate defect.

**DD-11 — `run_logs/` is JSON-lines only, one file per producing process.** Alternative: one file per
source kind (telemetry, logs, events). Rejected: it multiplies open handles and file-close paths for no
reader benefit, and it destroys the single global ordering that `seq` provides. Per-process separation is
kept because two processes cannot safely interleave into one handle.

---

## 14. Limitations (L-1..L-4)

L-1 (activity outside an acquisition window reaches only `main_hcs.log`), L-2 (the discrete telemetry
stream is derived, not as-is), and L-3 (nothing fluidic is captured when `RUN_FLUIDICS` is false) stand
exactly as written in `requirements.md`. `requirements.md` also carries an **L-4 of its own** — the two
telemetry coverage gaps that accompany the FR-9.1 amendment — which this design restates in full, with the
mechanism, in **§7.5**. The two documents number their limitations independently, so **the L-4 below is a
different item**: it is about provisional budgets, not about telemetry coverage. Do not conflate them.

### L-4: Every numeric budget is provisional and unvalidated

The figures in FR-1.5 (5 s drain), NFR-1.1 (200 µs), NFR-1.2 (101%), NFR-3.2 (50 µs), NFR-6.2 (30 MB/h)
and NFR-6.3 (factor of 3) are **chosen, not measured** (A4): the recon performed no hardware or simulated
run, and this design performs none either. They are implemented as configuration keys with documented
defaults (§10.1) precisely so they can be corrected without a code change.

**None of them may be treated as a guarantee until calibrated on a real instrument.** The specific
uncertainties: the 200 µs and 50 µs figures depend on the CI reference runner's CPU and on the Python
version; the 101% overhead depends on the acquisition's own duty cycle, and a short simulated run
exaggerates any fixed per-run cost; the 30 MB/h ceiling rests on A5's assumed `S ≈ 300 B`, which becomes
directly measurable the first time the envelope defined in §3 is written; and the 5 s drain has never been
observed against a real filesystem under acquisition-time I/O load. A hardware run measuring all six,
followed by an update to the defaults in C-1, is the exit condition for this limitation.

Related, equally load-bearing, and restated here because this is the list an implementer reads before
deciding what is fair game: **`software/fluidics_v2/` is a git submodule and must not be edited by this
feature** (A3). The mechanism and the full reasoning are in §7.1.

---

## 15. Requirement → component traceability table

| Requirement | Component(s) | Notes |
|-------------|--------------|-------|
| FR-1.1 | C-6, C-12 | `RunLogSink.create()` makes `run_logs/`, called from `_start_run_logs()` beside `multi_point_controller.py:341`/`:701` |
| FR-1.2 | C-6, C-12 | `finish_fn` at `multi_point_controller.py:855-860`, outcome `completed` |
| FR-1.3 | C-6, C-12 | Same `finish_fn` with outcome `aborted` (from `:1074`); also `MultiPointController.close()` at `:1108` |
| FR-1.4 | C-5, C-6 | `RunLogHandler.close()` reached from `logging.shutdown()` at `main_hcs.py:456`; mechanism, ordering guarantees and residual windows R-1..R-4 in §4.3 |
| FR-1.5 | C-4, C-1 | Deadline travels with the STOP sentinel and is enforced by the writer; `drain_timeout_s` default 5.0; expiry writes a gap marker |
| FR-1.6 | C-7, C-6 | Crash-hook adapter writes the `terminal` record with exception type and traceback, then closes; own `threading.excepthook` wrapper (DD-10) |
| FR-1.7 | C-6, C-12 | `create()` returns `None` on failure; no `sys.exit`, no raise into the acquisition path |
| FR-1.8 | C-4 | One `write()` per complete line plus the flush policy; only the trailing line can be partial |
| FR-2.1 | C-2, C-4 | JSON-lines, one object per line |
| FR-2.2 | C-2, C-5 | `record.getMessage()` verbatim into `msg`; no reformat, no truncation, no re-levelling |
| FR-2.3 | C-2, C-5, C-9 | `ts` (ms), `src`, `lvl`, `tid` (native) and the `ids` block on every record, plus the mandatory `mcu_elapsed_s` on telemetry records, recorded as read; the complete assembled envelope is §3.3 |
| FR-2.4 | C-2, C-4 | `kind="error"` placeholder; never raises into the emitting thread |
| FR-3.1 | C-6 | `Correlation.experiment_ID` stamped on every record |
| FR-3.2 | C-6, C-12 | `set_run_id()` after `RunStateWriter.start` at `multi_point_controller.py:911-917` |
| FR-3.3 | C-9 | `cmd_uid` from the `send_command` wrapper; `mcu_cmd_uid` from the decoded frame |
| FR-3.4 | C-13, C-6 | Round context set in `update_port` (`control/fluidics.py:305-306`), index from `multi_point_worker.py:504` |
| FR-3.5 | C-2 | Every envelope and `ids` key always present; explicit `null` when unavailable |
| FR-4.1 | C-5, C-6 | Lock-free `handle()`; queue put only; no I/O on the calling thread |
| FR-4.2 | C-4, C-1 | `queue.Queue(maxsize=queue_depth)`, `put_nowait`, drop and count |
| FR-4.3 | C-4 | The writer thread owns the file handle; nothing else opens it |
| FR-4.4 | C-4, C-5, C-6 | Writer body wrapped; producers never observe the exception |
| FR-4.5 | C-4, C-6 | `writer_dead` reported through `squid.logging`; `offer()` stops enqueueing |
| FR-5.1 | C-4 | `gap` record with `dropped_count`, `first_ts`, `last_ts`, `gap_ms` |
| FR-5.2 | C-4 | `write_error_mode` + once-per-second probe + gap on resume; acquisition never stalls |
| FR-5.3 | C-4 | `summary` record, the last line written |
| FR-5.4 | C-2, C-4 | Markers use the same envelope, `kind="gap"` |
| FR-6.1 | C-3, C-4 | 13 vendored families applied to envelope and payload on the writer thread; byte-identical-source test |
| FR-6.2 | C-3 | `[REDACTED:{family}]`, prefix-preserving for the three prefix families |
| FR-6.3 | C-1, C-3 | No configuration field exists; test asserts no key matches `redact` |
| FR-6.4 | C-3, C-4 | Fail closed → `kind="error"`; the original is discarded |
| FR-7.1 | C-5, C-6 | Handler on the `squid` root at the sink's own level, `DEBUG` by default |
| FR-7.2 | C-5 | Timing report (`control/utils.py:594`, dumped `multi_point_worker.py:561`) and the `[MEM]` stream arrive via FR-7.1 |
| FR-7.3 | C-10 | `_squid_sink_level_locked` honoured by `set_stdout_log_level` (`squid/logging.py:95-99`) — §10.3 |
| FR-8.1 | C-13 | `log = squid.logging.get_logger(__name__)` in `control/fluidics.py` |
| FR-8.2 | C-13 | The four callbacks at `control/fluidics.py:58-61` emit through it |
| FR-8.3 | C-13 | `log_callback` kept for GUI display; no longer the transport |
| FR-8.4 | C-13 | `callable()` guard at `:264`, `:271`, `:305`; the diagnostic is logged regardless |
| FR-8.5 | C-13, C-6 | Parameters `event`: rounds, port→reagent map, sequence path + SHA-256, before/after partition, config path |
| FR-8.6 | C-8, C-9 | Stdout tee + instance wrappers; **no file under `software/fluidics_v2/` is touched** (§7.1) |
| FR-9.1 | C-9 | Continuous group — including pump power per the §12 amendment — captured on every status frame the host reads, bounded above by the one-frame-per-60 ms emission rate, for the duration of each command; **no poller, thread, or timer is added** (FR-9.4). The two coverage gaps this leaves are stated in §7.5 |
| FR-9.2 | C-9 | Baseline record at capture start, then transition-only records; L-2 |
| FR-9.3 | C-9, C-6 | Telemetry records carry the full `ids` block including `cmd_uid` and the MCU echo; assembled with FR-2.3's `mcu_elapsed_s` into one schema in §3.3 |
| FR-9.4 | C-9, C-16 | Call-through wrappers; no lock, no extra device I/O, no poller/thread/timer, values unchanged (§7.3, §7.5). The Tier-1 test asserts mechanically that installing the tap creates no thread and no timer (§11) |
| FR-9.5 | C-9 | Execution status captured at the `get_mcu_status` return point |
| FR-9.6 | C-1, C-13 | `run_logs_capture_fluidics_telemetry`; appears in the FR-13.5 snapshot |
| FR-10.1 | C-15 | Nine one-line changes at the enumerated anchors |
| FR-10.2 | C-15 | Logger object only; strings, levels, arguments unchanged |
| FR-10.3 | C-16 | Predicate test, baseline 9 → 0 |
| FR-10.4 | C-15, C-16 | `control.*` modules cannot produce `squid.squid.*`; allowlist test pins the eight existing |
| FR-11.1 | C-14 | `{acquisition_dir}/worker_{label}_{pid}.log` |
| FR-11.2 | C-14 | Derived from `WorkerLogTarget`; the `get_current_log_file_path()` call at `multi_point_worker.py:256` is removed |
| FR-11.3 | C-14 | Path qualified by job-class label and pid |
| FR-11.4 | C-14 | `replace_existing=False`; a `None` return is tolerated, never a forced removal |
| FR-11.5 | C-14, C-6 | The child's `RunLogSink` stamps `experiment_ID` and `run_id` from the target |
| FR-12.1 | C-16 | One characterisation test per the 14 regex applications (`tools/analyze_acquisition_logs.py:109`–`:183`) |
| FR-12.2 | C-16 | Producers pinned: `multi_point_worker.py:544`, `:548`; `multi_point_controller.py:1052`, `:753`, `:755`; `control/utils.py:565`, `:594`; the writer-selection substrings; image-shape; the three `[MEM]` at `memory_profiler.py:350`, `:513`, `:530` |
| FR-12.3 | C-16 | `send_trigger` pinned at `DEBUG`; timer report pinned including the `{:>30}` leading whitespace |
| FR-12.4 | C-16 | Each test asserts the analyser's own pattern matches the produced string; plus an end-to-end parse |
| FR-13.1 | C-11, C-1 | `[LOGGING]` in the cached `.ini`, read at `control/_def.py:1497`, following the `enable_memory_profiling` precedent at `:1479-1485` |
| FR-13.2 | C-1 | Key table in §10.1 covers all six mandated items |
| FR-13.3 | C-11 | `enable_per_acquisition_log` overrides `control/_def.py:836`; sole reader `:334` unchanged |
| FR-13.4 | C-1, C-16 | Defaults table; test asserts no pre-existing sink changes with no `[LOGGING]` present |
| FR-13.5 | C-6 | `kind="config"` as the first record |
| FR-13.6 | C-1, C-11 | Warn + documented default + continue; never raises |
| FR-14.1 | C-10 | No change to `add_file_logging`, rotation, retention, or `main_hcs.py:95` |
| FR-14.2 | C-6, C-12 | Purely additive; no existing artifact writer is touched |
| FR-14.3 | C-10, C-16 | `main_hcs.py:95-97` untouched; test asserts the `sys.exit(1)` path survives |
| NFR-1 | C-4, C-5, C-6 | The two-stage split *is* this requirement; every fallback prefers the run over the record |
| NFR-1.1 | C-5, C-16 | Lock-free `handle()`; benchmark over ≥ 100,000 records against `budget_emit_p999_us` |
| NFR-1.2 | C-16 | Paired simulated runs, median of ≥ 5, against `budget_runtime_overhead_ratio` |
| NFR-1.3 | C-16 | Four injected faults; same image count and `coordinates.csv` content as the control run |
| NFR-1.4 | C-4, C-5, C-6, C-16 | Bare-`except` boundaries at every producer entry; asserted per injected fault |
| NFR-2 | C-4, C-16 | Counter ownership plus the `synthetic_written` exclusion (§5.3); ≥ 1000 forced drops verified from the summary alone |
| NFR-3 | C-3 | The redaction design as a whole (§6) |
| NFR-3.1 | C-3, C-16 | One planted positive control per family through a real capture path |
| NFR-3.2 | C-3, C-16 | Two-stage prefilter; benchmark against `budget_redaction_p99_us` |
| NFR-3.3 | C-16 | `sdd-secret-scan` run over the fault-injection output; expects zero findings |
| NFR-4 | C-1…C-9, C-16 | No Qt import anywhere under `squid/run_logs/`, asserted in a clean subprocess; fluidics path run with `log_callback=None` and no `QApplication` |
| NFR-5 | C-16 | Existing simulation substrate plus the Tier-1 in-tree double; standard pytest invocation; fixtures close what they build |
| NFR-6 | C-2, C-4 | Volume accepted, growth bounded: fixed envelope, bounded queue, no rotation but a published footprint |
| NFR-6.1 | C-2 | The envelope of §3 — assembled for telemetry in §3.3 — is the published model; `S` becomes measurable on first write; the 60,000-records-per-fluidics-hour figure is a ceiling, not an expected value (§7.5) |
| NFR-6.2 | C-16, C-1 | 60,000-frame equivalent test against `budget_bytes_per_fluidics_hour`; the test drives all 60,000 frames through the tap, so the §7.5 gaps do not lower what it writes |
| NFR-6.3 | C-16, C-1 | Non-fluidics run against `budget_nonfluidics_size_factor`; helped by DD-9 keeping the text worker log out of `run_logs/` |
| NFR-7 | C-9, C-13, C-16 | Call-through wrappers, no lock, no new device I/O; before/after equivalence test on `coordinates.csv`, image count, `acquisition.yaml` fields and zarr `_squid` attributes |
| NFR-8 | C-16 | FR-12 characterisation tests are the enforcement; no existing message string is edited by this feature |
| NFR-9 | C-16 | `squid/acquisition_state.py` and `acquisition_watchdog/` untouched; import-absence test |
| NFR-10 | C-1…C-9, C-16 | No `control` import under `squid/run_logs/`; ceiling test at 20 |
| NFR-11 | all modified | `black` line-length 120; `log = squid.logging.get_logger(__name__)`; no new star import; `print()` count 238 → 233 via `control/fluidics.py:58-61`, `:88` |
| NFR-12 | C-4, C-6, C-14, C-16 | Per-experiment directory, append mode, pid/label qualification, registry collision guard; two-run concurrency test |
| NFR-13 | C-4, C-16 | Flush policy bounding R-2; `SIGKILL` test asserts all but the final line parse cleanly |

Every FR and NFR in `requirements.md` is mapped: **67 FR sub-requirements** (FR-1.1 … FR-14.3) and
**23 NFR entries** (the 13 top-level NFRs, with NFR-1, NFR-3 and NFR-6 additionally listing their
sub-requirements individually), **90 rows** in total. There are no orphan requirements and no component
without at least one requirement.
