# Tasks: run-logs-capture

<!-- This file is owned by the tasks-agent. Do not edit manually during SDD workflow. -->

## Overview

**17 top-level tasks, 137 sub-tasks.** They implement the 16 design components C-1 … C-16 against the
14 FRs (67 sub-requirements) and 13 NFRs of `requirements.md`.

Shape of the work:

- **Tasks 1–9** build the `squid.run_logs` package bottom-up (C-1 … C-8, plus C-10). Nothing under
  `control/` changes; every task is unit-testable with no hardware and no `control` import.
- **Tasks 10–11** wire the package into the instrument: the configuration surface (C-11) and the sink
  lifecycle in `MultiPointController` (C-12). After Task 11 the feature is end-to-end for the `squid.*`
  logging ingress.
- **Tasks 12–15** wire the remaining sources: the nine repointed modules (C-15), the fluidics bridge
  (C-13), the telemetry tap (C-9), and the worker-log path defect (C-14).
- **Tasks 16–17** are the verification surface that cannot exist until the code does: the analyser
  characterisation pins (FR-12) and the cross-cutting NFR gates (the remainder of C-16).

Every task carries its own tests as its final sub-task. Tasks 16 and 17 exist separately because FR-12 and
the cross-cutting NFRs are requirements *about the whole feature*, not about any single component.

---

## Standing constraints

These bind **every** task. An executor that violates one has left the design even if its own tests pass.

**S-1 — Handler construction order is load-bearing and silently breakable.**
FR-1.4's drain works because `logging.shutdown()` walks `logging._handlerList` in **reverse creation
order**, so the handler constructed **last** is closed **first**. `RunLogHandler` must therefore be
constructed *after* the console handler (`squid/logging.py:55`, at import time) and *after* the main log's
`RotatingFileHandler` (`main_hcs.py:95`) — which it is, because a sink is only built at acquisition start.
Any change that constructs a `RunLogHandler` earlier, that constructs another handler after it, or that
detaches and re-attaches handlers in a different order **breaks the drain with no test failure and no
error**. The only symptom is that the final records of a crashed run are missing — precisely the evidence
this feature exists to preserve. Tasks 6, 9, 11 and 15 carry this warning explicitly on the sub-task that
touches construction order.

**S-2 — The `threading.excepthook` defect (DD-10) is OUT OF SCOPE. Do not fix it.**
`squid/logging.py:129-138` passes `value = hook_args.exc_type` instead of `exc_value`, and `type(tb)`
instead of `tb`, in both the handler call and the chained `old_thread_excepthook` call. This is a real
defect. **No task in this feature may change it, and no task may quietly "improve" it.** The design
*chains around* it (C-7 installs its own `threading.excepthook` wrapper) precisely so the hub stays
bit-identical, per NFR-7 and NFR-8. An executor who "just fixes the obvious bug" is changing what the
existing crash handler logs — behaviour this feature committed not to change. Raise it as a separate
defect; do not repair it here.

**S-3 — `software/fluidics_v2/` is a git submodule. No task may edit any file under it.**
Edits there are untracked by this repository, uncommittable, invisible in this repo's diff, destroyed by
the next `git submodule update`, and absent in CI (which does not initialise submodules). A capture
mechanism that depends on a line added under `software/fluidics_v2/` **does not exist** as far as this
repository is concerned. All fluidics capture happens at the bridge (`control/fluidics.py`) or through a
runtime wrapper installed on an object the bridge already owns (design §7.1). An executor who opens a file
under `software/fluidics_v2/` has left the design.

**S-4 — Every new capture path needs a hardware-free test that *does not skip in CI*.**
`main.yml` performs no submodule init, so a `pytest.importorskip` test gated on `fluidics_v2` **skips in
CI**, and a skipped test is indistinguishable from a passing one. NFR-5 is therefore satisfied only by
always-running tests. For the telemetry path this means the **Tier-1 in-tree double**
(`tests/squid/run_logs/fakes.py::FakeFluidController`) is mandatory, not optional; the submodule-gated
Tier-2 contract test is additive on top of it, never a substitute for it.

**S-5 — Architectural boundaries.**
- No new `squid/` → `control/` import (structure.md rule 1, NFR-10; ceiling 20). `squid/run_logs/` imports
  stdlib plus `squid.logging` only, and takes every value it needs as an argument.
- `squid/acquisition_state.py` and `acquisition_watchdog/` stay stdlib-only and gain no `control` import
  (NFR-9). No task in this feature modifies either.
- Everything is reachable headless (NFR-4): no `qtpy`, `PyQt5`, `control.widgets`, or `control.gui_hcs` on
  any capture path; no Qt signal, widget instance, or operator required.

**S-6 — Logging never stalls, materially slows, or aborts an acquisition (NFR-1). This outranks
completeness of capture, every time.** Where the two conflict, drop the record, count it, and continue.
No producer-side call may block on I/O or on a lock held across I/O.

**S-7 — No behaviour change to the instrument (NFR-7).** No motion, illumination, timing, poll rate,
command sequence, or acquisition result changes. Every capture point is a handler, a call-through wrapper,
or an additive call.

**S-8 — `acquisition.log` message text is frozen (NFR-8).** No message string that reaches
`acquisition.log` may be reworded, re-levelled, or removed. Task 16's characterisation tests pin the 14
strings the analyser depends on; they are the enforcement mechanism, not a formality.

**S-9 — Conventions (tech.md, NFR-11).** `black --config software/pyproject.toml`, line length 120;
module-level loggers as `log = squid.logging.get_logger(__name__)`; no new `from control._def import *`;
vendored SDKs untouched; the `print()` count under `software/control/` never rises above 238 (expected 233
after Task 13). Tests run from `software/` with `python3 -m pytest`; the GUI test is a separate invocation.
Tests close what they construct, per `software/tests/conftest.py`.

---

## Ordering rationale

Tasks run **sequentially in one shared checkout**; each executor inherits its predecessors' committed
output. The order below is a real dependency order, not a preference.

1. **Leaf-first inside the package (Tasks 1, 3–9).** `RunLogsConfig` (T1) is imported by the writer, the
   sink and `_def.py`, so it is first. The record envelope (T3) and the redactor (T4) are pure functions
   the writer calls on its own thread, so both precede the writer (T5). The handler (T6) offers into the
   writer's queue, so the writer precedes it. The lifecycle registry (T7) and the stdout tee (T8) are
   leaves the sink installs. The sink facade (T9) composes all of them and is therefore last in the
   package.
2. **T2 (`squid/logging.py`) is hoisted ahead of the handler.** The handler must set
   `_squid_sink_level_locked = True` (FR-7.3) and the hub must already honour it, or T6's level test cannot
   be written; and T15 needs the deterministic `get_current_log_file_path` contract. T2 is additive and
   touches no other task's files, so hoisting it costs nothing.
3. **Configuration before its consumer.** `_def.py` (T10) must expose `[LOGGING]` before
   `MultiPointController` (T11) can build a `RunLogsConfig` from it.
4. **The controller (T11) before every source that needs a live sink.** The fluidics bridge (T13), the
   telemetry tap (T14) and the worker sink (T15) all attach to a sink the controller creates. T11 also
   delivers the first end-to-end path (`squid.*` ingress → `records.jsonl`), which every later task's test
   leans on.
5. **T12 (the nine modules) before T13.** T12 is a nine-line mechanical change plus its regression gate;
   T13 also adds a module-level logger under `control/`. Running T12 first means its
   `rg -n "logging\.getLogger\(__name__\)" software/control/` gate is already in place and immediately
   catches T13 if it reaches for the wrong constructor.
6. **T13 before T14.** The tap is installed by the bridge (`sink.attach_fluidics_controller(...)` called
   from `Fluidics`), so the bridge's `set_run_context` seam must exist first.
7. **T15 last among the wiring tasks.** The child sink reuses the whole package (T1–T9) and the acquisition
   identity the controller supplies (T11).
8. **T16 and T17 last.** FR-12's pins characterise producers this feature must *not* have changed — running
   them at the end is what proves it. T17's cross-cutting gates (accounting identity, fault injection,
   budgets, footprint, concurrency, boundary counts) need every capture path present to be meaningful, and
   several of them (NFR-1.2, NFR-1.3, NFR-6.2, NFR-7) are whole-feature assertions by construction.

**Forward-dependency check:** no task references a file, symbol, or behaviour introduced by a
higher-numbered task. T2 is the only task lifted out of component order, and it depends on nothing.

---

## Task 1: `squid/run_logs/` package scaffold and `RunLogsConfig`
- [ ] 1. `squid/run_logs/` package scaffold and `RunLogsConfig`

**Description:** Create the `squid.run_logs` package and its configuration object — every tunable, its
documented default, its validation, and the five A4 budget figures. Pure data plus parsing: it knows
nothing about files, `.ini` syntax, or `control`. Callers hand it a `Mapping[str, str]`.

**Sub-tasks:**
- [ ] 1.1. Create `software/squid/run_logs/__init__.py`. The package's only non-stdlib import, now and for
  every later task, is `squid.logging` (`get_logger`, `remove_handler`, `register_crash_handler`). No
  `control` import, ever (S-5, NFR-10).
- [ ] 1.2. In `software/squid/run_logs/config.py`, add a frozen `Budgets` dataclass with the five A4
  figures and their documented defaults: `emit_p999_us=200.0`, `redaction_p99_us=50.0`,
  `runtime_overhead_ratio=1.01`, `bytes_per_fluidics_hour=30_000_000`, `nonfluidics_size_factor=3.0`.
  Document in the docstring that these are **observational only** — no runtime code path may branch on a
  budget, so a mis-set threshold can change what CI asserts but never what the instrument does (§10.2).
- [ ] 1.3. Add the frozen `RunLogsConfig` dataclass with exactly the fields of design §2.3: `enabled=True`,
  `level=logging.DEBUG`, `queue_depth=20000`, `drain_timeout_s=5.0`, `flush_interval_s=0.5`,
  `capture_fluidics_telemetry=True`, `capture_stdout=True`, `source_levels={}`,
  `enable_per_acquisition_log=True`, `budgets=Budgets()`.
- [ ] 1.4. Implement `from_mapping(cls, raw, *, on_problem)` covering the 14 `[LOGGING]` keys of §10.1.
  Parse bools, positive ints, positive/non-negative floats, level names, and the `name=LEVEL,…` form for
  `source_levels`. A missing, malformed, or out-of-range value calls `on_problem(message)` and substitutes
  the documented default. **It never raises** (FR-13.6).
- [ ] 1.5. Implement `as_dict()` for the FR-13.5 snapshot, rendering level integers as their names so the
  snapshot is human-readable.
- [ ] 1.6. Confirm by construction that no field, key name, or environment lookup relating to redaction
  exists anywhere in the config surface (FR-6.3).
- [ ] 1.7. Write tests in `software/tests/squid/run_logs/test_config.py`: `from_mapping({})` equals all
  documented defaults with no `on_problem` call; one valid-parse case per key; one malformed case per key
  asserting warning-plus-default and no exception; out-of-range cases for `queue_depth`,
  `drain_timeout_s`, `flush_interval_s`; an unknown key is ignored with a warning; `source_levels` parses
  and tolerates a garbage entry; `as_dict()` round-trips; no key name contains `redact` (FR-6.3); and an
  import-boundary test asserting that importing `squid.run_logs` pulls in no `control.*` module
  (NFR-10 — this test grows with the package and is referenced by every later package task).

**Requirements:** FR-13.1, FR-13.2, FR-13.6, FR-6.3, FR-1.5 (default), FR-4.2 (default), FR-9.6 (key),
NFR-10, NFR-11
**Design Reference:** C-1 (`squid/run_logs/config.py`); §2, §2.3, §10.1, §10.2, DD-8
**Files:** `software/squid/run_logs/__init__.py`, `software/squid/run_logs/config.py`,
`software/tests/squid/run_logs/__init__.py`, `software/tests/squid/run_logs/test_config.py`

---

## Task 2: Additive `squid/logging.py` changes — level lock and deterministic file-path lookup
- [ ] 2. Additive `squid/logging.py` changes — level lock and deterministic file-path lookup

**Description:** Two **additive** changes to the logging hub (C-10): a level-lock marker that
`set_stdout_log_level` honours, and a deterministic, documented `get_current_log_file_path` plus a sibling
that returns every file sink. No change to format, rotation, retention, crash-hook behaviour, or the main
log's hard startup dependency.

**Sub-tasks:**
- [ ] 2.1. In `set_stdout_log_level` (`squid/logging.py:95-99`), add **one additional** `continue`
  condition: also skip a handler for which `getattr(handler, "_squid_sink_level_locked", False)` is true.
  **Do not rewrite, restructure, or "fix" the existing `isinstance(handler, logging.FileHandler)` skip.**
  That pre-existing trap — `RunLogHandler` is not a `FileHandler`, so `--verbose` (`main_hcs.py:91-93`) or
  the child's `set_stdout_log_level(INFO)` (`job_processing.py:944`) would silently halve capture — is
  handled **additively** by this marker, not by repairing the existing function. No existing handler
  carries the attribute, so no existing behaviour changes (FR-7.3, §10.3).
- [ ] 2.2. Make `get_current_log_file_path()` deterministic: prefer the `BaseRotatingHandler` (the main
  log) rather than "the first `FileHandler`". Document in the docstring that it must **not** be used to
  derive a per-acquisition path — Task 15 removes its only production caller for exactly that reason.
- [ ] 2.3. Add a sibling `get_file_handler_paths()` returning every file sink's path in attach order, for
  callers that want a choice.
- [ ] 2.4. Change nothing else: `add_file_logging`, the format, the launch-based rotation, the 25-launch
  retention, `register_crash_handler`, and the `main_hcs.py:95-97` `sys.exit(1)` startup dependency all
  stand exactly as today (FR-14.1, FR-14.3, NFR-7).
- [ ] 2.5. **S-2 checkpoint:** do not touch `new_thread_excepthook` at `squid/logging.py:129-138`. Its
  `exc_type`/`type(tb)` defect is out of scope and is chained around by Task 7.
- [ ] 2.6. Write tests in `software/tests/squid/test_logging_hub_additions.py`: build the replica handler
  stack the recon used — `StreamHandler`, `RotatingFileHandler(main_hcs.log)`, `FileHandler(acquisition.log)` —
  and pin that `get_current_log_file_path()` returns the `main_hcs.log` path and `get_file_handler_paths()`
  returns both in attach order; a stub handler carrying `_squid_sink_level_locked = True` keeps its level
  across `set_stdout_log_level(INFO)` **and** `set_stdout_log_level(DEBUG)`; a stub handler without the
  attribute behaves exactly as it does today; and a source-level assertion that
  `new_thread_excepthook` is unmodified (S-2 guard).

**Requirements:** FR-7.3, FR-11.2, FR-14.1, FR-14.3, NFR-7, NFR-11
**Design Reference:** C-10 (`squid/logging.py`); §9 (the C-10 paragraph), §10.3, DD-10
**Files:** `software/squid/logging.py`, `software/tests/squid/test_logging_hub_additions.py`

---

## Task 3: Record envelope and serialisation
- [ ] 3. Record envelope and serialisation

**Description:** The record envelope (C-2): field names, types, the two builders, JSON serialisation, and
the FR-2.4 serialisation-failure placeholder. Pure functions — no I/O, no threads.

**Sub-tasks:**
- [ ] 3.1. In `software/squid/run_logs/record.py`, declare `RECORD_VERSION = 1` and the exact 16-key
  envelope of design §3: `v`, `ts`, `mono_ns`, `seq`, `src`, `lvl`, `tid`, `pid`, `kind`, `mcu_elapsed_s`,
  `ids`, `msg`, `payload`, `loc`, `exc`. **Every key is mandatory on every record**; a value that does not
  apply is emitted as explicit `null`, never omitted (FR-3.5, extended to the whole envelope).
- [ ] 3.2. Implement `build_log_record(record, *, ids, seq)`: `ts` from `record.created` as ISO-8601 UTC
  with milliseconds and a trailing `Z`; `mono_ns` from `time.monotonic_ns()`; `tid` from `record.thread_id`
  where the hub filter (`squid/logging.py:49-52`) already set it, else `threading.get_native_id()`; `pid`;
  `kind="log"`; `lvl` the record's own level name, **never re-levelled**; `msg` from
  `record.getMessage()`; `loc` as `filename:lineno`; `exc` as the formatted traceback when the record
  carries `exc_info`; `payload=None`; `mcu_elapsed_s=None` (FR-2.2, FR-2.3).
- [ ] 3.3. Note in the module docstring **why `getMessage()` runs here, on the producer thread** (DD-5):
  `record.args` may reference mutable objects, so deferring formatting to the writer could record a value
  the caller never logged — a silent fidelity bug in a feature whose entire purpose is fidelity. Redaction
  and JSON serialisation stay on the writer thread.
- [ ] 3.4. Implement `build_event_record(*, source, level, kind, payload, ids, seq, mcu_elapsed_s=None)`
  for the structured kinds — `event`, `telemetry`, `stdout`, `config`, `gap`, `terminal`, `summary`,
  `error` — with `ts` from `time.time()` and `msg=None` (except `stdout`, which carries its line in `msg`
  with `payload=None`).
- [ ] 3.5. Implement `serialise(record_dict)` using `json.dumps(..., ensure_ascii=False,
  default=_safe_repr)`, UTF-8, `\n`-terminated, one complete object per line (FR-2.1).
- [ ] 3.6. Implement `build_serialisation_error_record(source, detail)` returning a `kind="error"` record
  with `payload={"source": …, "failure": "serialisation", "detail": …}`. `serialise` must never raise to
  its caller: on failure it returns the serialisation of this placeholder instead, and the emitting thread
  never learns (FR-2.4).
- [ ] 3.7. Write tests in `software/tests/squid/run_logs/test_record.py`: exact key-set equality for both
  builders (schema completeness); inapplicable values are explicit `null`, not absent (FR-3.5); the `ts`
  format is ISO-8601 UTC with exactly millisecond precision and a `Z` suffix; `msg` is the verbatim
  `%`-interpolated result and is not truncated or reformatted; the level is never changed; an
  unserialisable payload yields a `kind="error"` record and raises nothing; `ensure_ascii=False` preserves
  non-ASCII; no serialised record contains a raw newline before its terminator (one record per line);
  `mcu_elapsed_s` is present on every record, `null` by default.

**Requirements:** FR-2.1, FR-2.2, FR-2.3, FR-2.4, FR-3.5, FR-5.4, NFR-6.1
**Design Reference:** C-2 (`squid/run_logs/record.py`); §3, §3.1, §3.2, DD-5, DD-11, §12
**Files:** `software/squid/run_logs/record.py`, `software/tests/squid/run_logs/test_record.py`

---

## Task 4: Secret redaction
- [ ] 4. Secret redaction

**Description:** The `Redactor` (C-3): the 13 vendored secret families, the fast prefilter,
structure-preserving substitution, and the fail-closed placeholder. Pure functions over strings and dicts.
Not disableable by any means.

**Sub-tasks:**
- [ ] 4.1. In `software/squid/run_logs/redaction.py`, vendor the 13 pattern families from
  `.github/scripts/sdd-secret-scan.py:43-72` **verbatim** — identical pattern sources and identical flags —
  in the same lock-step convention that file already uses for `hooks/secret-redact.py`. They are copied
  rather than imported because `.github/scripts/` is not on the `software/` import path and must not become
  a runtime dependency of the instrument.
- [ ] 4.2. Build the stage-1 prefilter: one compiled alternation of all 13 sources with `re.I | re.S`, used
  only as a boolean test. Strip inline `(?i)` markers when composing, which makes the prefilter strictly
  *more* permissive than the family set and therefore incapable of introducing a false negative (NFR-3.2).
- [ ] 4.3. Implement stage 2: run the 13 substitutions only on a prefilter hit. The three prefix-capturing
  families (`authorization-header`, `x-api-key-header`, `secret-assignment`) substitute
  `\1[REDACTED:{family}]`, preserving the key name and the shape of the line; the other ten substitute
  `[REDACTED:{family}]` wholesale. The token must never contain any portion of the matched value (FR-6.2).
- [ ] 4.4. Implement `redact_record(record_dict)` walking every string value of the envelope, every string
  in `ids`, `msg`, and recursively every string key and value of `payload`. It runs **pre-serialisation**:
  after JSON encoding, the one multiline family (`private-key-block`, `re.S`) would see a single physical
  line with escaped newlines and would no longer match its real shape.
- [ ] 4.5. Fail closed (FR-6.4): if redaction raises for a record, return a `kind="error"` record naming
  the source and `"failure": "redaction"`; the original record is **not** written. Document that this
  counts as `written` in the writer's accounting, so the NFR-2 identity is unaffected.
- [ ] 4.6. Confirm no configuration key, environment variable, or flag can disable redaction (FR-6.3).
- [ ] 4.7. Write tests in `software/tests/squid/run_logs/test_redaction.py`: a **drift test** loading
  `.github/scripts/sdd-secret-scan.py` by absolute path with `importlib` and asserting the pattern
  **sources and flags are byte-identical** between the two lists, so divergence fails CI rather than
  silently weakening redaction (FR-6.1); one positive control per family, all 13, asserting no portion of
  the planted value survives; prefix preservation for the three prefix families; every positive control
  also trips the stage-1 prefilter (no false negative); a nested `payload` with dicts, lists and secret
  *keys* is fully walked; a multiline private-key block is redacted pre-serialisation; a redactor forced to
  raise yields the `kind="error"` record and never the original.

**Requirements:** FR-6.1, FR-6.2, FR-6.3, FR-6.4, NFR-3.1, NFR-3.2, NFR-11
**Design Reference:** C-3 (`squid/run_logs/redaction.py`); §6, §3.1 (`error` kind)
**Files:** `software/squid/run_logs/redaction.py`, `software/tests/squid/run_logs/test_redaction.py`

---

## Task 5: `RunLogWriter` — bounded queue, writer thread, gap markers, accounting
- [ ] 5. `RunLogWriter` — bounded queue, writer thread, gap markers, accounting

**Description:** The writer (C-4): the bounded queue, the non-blocking `offer()`, the single dedicated
writer thread, the file handle, the flush policy, drop accounting, gap markers, the deadline-bounded
drain, and the closing summary. This is **the only code in the tree that writes to a `run_logs/` file.**

**Sub-tasks:**
- [ ] 5.1. In `software/squid/run_logs/writer.py`, implement `RunLogWriter` owning a
  `queue.Queue(maxsize=config.queue_depth)`, a single **non-daemon** `threading.Thread`, and the file
  handle opened in append mode. No producer thread ever opens or writes the file (FR-4.3). This mirrors the
  bounded-queue, non-blocking-put, drop-counting pattern `BufferingHandler` already establishes at
  `squid/logging.py:331`, `:348-350`.
- [ ] 5.2. Implement `offer(record_dict)`: `put_nowait`; on success increment `accepted` and return. On
  `queue.Full`, discard the **incoming** record (DD-3 — drop-newest keeps `offer()` O(1) and keeps every
  gap one contiguous span), increment `dropped`, and update a pending span `{count, first_ts, last_ts}`
  under a short lock. **Never blocks, never performs I/O, never raises** (FR-4.1, FR-4.2, S-6).
- [ ] 5.3. Implement the writer loop: drain a batch → redact (C-3) → serialise (C-2) → write → increment
  `written`. Flush after every drained batch and at least every `config.flush_interval_s`. Document that
  this flush policy is what bounds residual loss window R-2: after a flush the bytes are in the OS page
  cache and survive `SIGKILL` and a process crash, though not a power loss (NFR-13).
- [ ] 5.4. Implement gap markers: the pending span is flushed into **one** `kind="gap"` record as soon as
  the writer can write again, with `{dropped_count, first_ts, last_ts, gap_ms, reason}`. A drop never
  writes a marker immediately — that would turn a storm of drops into a storm of writes. The span is
  cleared **only** by a successfully written marker (FR-5.1, FR-5.4).
- [ ] 5.5. Implement `write_error_mode`: any write failure — `ENOSPC` or otherwise — puts the writer into
  error mode, counts subsequent records into the pending span, and retries a probe write at most once per
  second. On a successful probe, write the gap record and resume. The acquisition is never told and never
  stalls (FR-5.2, S-6).
- [ ] 5.6. Implement the `STOP` sentinel carrying an **absolute deadline**. The deadline travels *with* the
  sentinel so the **writer**, not the caller, enforces it — the writer is the only thread allowed to touch
  the file (FR-4.3). On expiry, count the abandoned records as `dropped` and set `drain_timed_out`
  (FR-1.5).
- [ ] 5.7. Implement the writer-side close sequence: flush any residual drop span as a `gap` record, write
  the `summary` record, `flush()`, close the file, set `closed_event`. This ordering is what makes both
  NFR-2 identities hold at the last written line (FR-5.3).
- [ ] 5.8. Implement the §5.3 accounting with strict ownership: `accepted` — producer only, and only when
  `put_nowait()` succeeded; `dropped` — producer on `queue.Full`, writer on a write failure or an expired
  deadline; `written` — writer only, for each record **that came out of the queue** and reached the file,
  including a `kind="error"` placeholder written in its place. Records the writer *synthesises* — `gap`,
  `terminal`, `summary`, `config` — are counted as `synthetic_written` and are **excluded from `written`**.
  Including them would break the identity; this is the most easily-got-wrong detail in the whole feature
  and 5.10 asserts it directly.
- [ ] 5.9. Implement `writer_dead`: if the writer thread terminates for any reason before close, set the
  flag, report it **once** through `squid.logging`, and stop enqueueing so records cannot accumulate
  without bound (FR-4.5). Wrap the writer body so no exception escapes to a producer (FR-4.4, NFR-1.4).
- [ ] 5.10. Write tests in `software/tests/squid/run_logs/test_writer.py`: both identities
  (`accepted == written + dropped` and `dropped == Σ gap.dropped_count`) hold **from the summary record
  alone**; a depth-8 queue with a stalled writer forces ≥ 1,000 drops and the identities still hold;
  `seq` is strictly increasing with no duplicates; every gap carries `dropped_count > 0` and
  `gap_ms >= 0`; an injected `OSError(ENOSPC)` drives `write_error_mode`, the once-per-second probe, the
  resume, and the gap, with nothing raised into `offer()`; a killed writer thread sets `writer_dead`,
  warns once, and stops enqueueing; an expired drain deadline counts abandoned records and reports
  `drain_timed_out: true`; **`synthetic_written` is excluded from `written`** (direct assertion); the
  summary is the last line written; the flush-interval bound is observed.

**Requirements:** FR-1.5, FR-1.8, FR-2.1, FR-4.1, FR-4.2, FR-4.3, FR-4.4, FR-4.5, FR-5.1, FR-5.2, FR-5.3,
FR-5.4, NFR-1.4, NFR-2, NFR-6, NFR-13
**Design Reference:** C-4 (`squid/run_logs/writer.py`); §5, §5.1, §5.2, §5.3, §4.2 steps 3–5, §4.3 (R-2,
R-3), DD-3
**Files:** `software/squid/run_logs/writer.py`, `software/tests/squid/run_logs/test_writer.py`

---

## Task 6: `RunLogHandler` — the logging ingress and the FR-1.4 drain hook
- [ ] 6. `RunLogHandler` — the logging ingress and the FR-1.4 drain hook

**Description:** The logging ingress (C-5). Converts a `LogRecord` into an envelope dict on the emitting
thread and offers it to the writer. Attaches to the `squid` root only, never does I/O, and owns the FR-1.4
drain hook via `close()`.

> **S-1 — DRAIN ORDERING WARNING.** This task creates the object whose position in
> `logging._handlerList` *is* the FR-1.4 guarantee. Read S-1 before writing a line of it.

**Sub-tasks:**
- [ ] 6.1. In `software/squid/run_logs/handler.py`, implement `RunLogHandler(logging.Handler)` holding a
  reference to its sink and writer. Being a `logging.Handler` means the stdlib registers it in
  `logging._handlerList` during `Handler.__init__` — nothing has to remember to register it (DD-2).
- [ ] 6.2. Override `handle()` to filter and call `emit()` **without** `acquire()`/`release()`. Put the
  reason in a code comment, not just here: `logging.shutdown()` acquires each handler's lock before
  `close()`, so inheriting the stdlib `handle()` would make a producer thread emitting during a 5 s drain
  block on that lock for up to 5 s — a direct NFR-1.1 violation at the worst possible moment. This is safe
  because the handler's only shared state is a thread-safe `queue.Queue` and lock-guarded counters.
- [ ] 6.3. Implement `emit()`: level check → `build_log_record` (C-2) → `writer.offer()`. No file I/O, no
  blocking wait. Wrap the whole body in a bare `except BaseException` that routes to a **rate-limited**
  `squid.logging` warning and returns, so there is no code path from a producer call into a raised
  exception (FR-4.1, FR-4.4, NFR-1.4).
- [ ] 6.4. Set `self._squid_sink_level_locked = True` in `__init__` so `set_stdout_log_level` (Task 2)
  skips it. Without this, `--verbose` or the `JobRunner` child's `set_stdout_log_level(INFO)` silently
  raises the sink's level and halves capture (FR-7.3).
- [ ] 6.5. Implement `close()` to call `self._sink.close(outcome="process-exit")` and then
  `super().close()`. **This is the FR-1.4 drain** — it is reached from `logging.shutdown()` at
  `main_hcs.py:456`, one line before `os._exit(exit_code)` at `:457` discards the process image without
  running `atexit` handlers, `finally` blocks, daemon-thread joins, `__del__`, or any buffer flush.
- [ ] 6.6. **S-1.** Put the ordering contract in the class docstring in full: `logging.shutdown()` walks
  `reversed(_handlerList)`, so **last created is closed first**. `RunLogHandler` is only ever constructed
  at acquisition start — after the console handler (`squid/logging.py:55`, at import) and after the main
  log's `RotatingFileHandler` (`main_hcs.py:95`) — which is what makes `run_logs/` drain **before**
  `main_hcs.log` closes, so drop totals and drain-timeout warnings emitted by the close path still reach
  `main_hcs.log` and the console. **Do not construct this handler at import time, and do not construct any
  other handler after it.** Doing either breaks FR-1.4 silently: no test failure, no error, just the final
  records of a crashed run missing.
- [ ] 6.7. Write tests in `software/tests/squid/run_logs/test_handler.py`: `handle()` acquires no handler
  lock (a producer emitting while another thread holds the handler lock is not blocked); level filtering
  and `source_levels` overrides apply; the level survives `set_stdout_log_level(INFO)` and
  `set_stdout_log_level(DEBUG)` in both directions (FR-7.3); an injected `offer()` failure raises nothing
  into the emitting thread; `close()` drives `sink.close(outcome="process-exit")` exactly once; and a
  `_handlerList` position assertion pinning that a `RunLogHandler` built after a stub console handler and a
  stub rotating handler appears **last** in creation order, so `logging.shutdown()` reaches it first (S-1
  regression gate).

**Requirements:** FR-1.4, FR-2.2, FR-2.3, FR-4.1, FR-4.4, FR-7.1, FR-7.3, NFR-1.1, NFR-1.4
**Design Reference:** C-5 (`squid/run_logs/handler.py`); §4.3 in full, §5.1, §10.3, DD-2
**Files:** `software/squid/run_logs/handler.py`, `software/tests/squid/run_logs/test_handler.py`

---

## Task 7: Lifecycle registry and crash hooks
- [ ] 7. Lifecycle registry and crash hooks

**Description:** The process-wide registry of open sinks, the crash-hook adapter (FR-1.6),
`close_all(outcome)`, and the `atexit` secondary (C-7). Module-global but a leaf: stdlib plus
`squid.logging` only.

**Sub-tasks:**
- [ ] 7.1. In `software/squid/run_logs/lifecycle.py`, implement the registry: `register(sink)`,
  `unregister(sink)`, and `close_all(outcome, *, exc=None)`. Thread-safe; `close_all` is idempotent and
  tolerates a sink that is already closed.
- [ ] 7.2. Implement `install_crash_hooks()` as **refcounted**: hooks go in when the first sink registers
  and the previous hooks are restored exactly when the last one unregisters.
- [ ] 7.3. For `sys.excepthook` and `sys.unraisablehook`, use
  `squid.logging.register_crash_handler(handler, call_existing_too=True)` (`squid/logging.py:102-156`) so
  the pre-existing hook installed at `main_hcs.py:16` still runs afterwards.
- [ ] 7.4. For thread crashes, install **our own** `threading.excepthook` wrapper that chains to whatever
  is installed at the time. **S-2: do not modify `squid/logging.py:129-138`.** The hub's
  `new_thread_excepthook` passes `value = hook_args.exc_type` and `tb = type(tb)`, so the traceback FR-1.6
  needs is not recoverable through that seam. The design *chains around* the defect deliberately (DD-10);
  fixing it here would change what the existing crash handler logs, which NFR-7 and NFR-8 forbid.
- [ ] 7.5. The crash handler writes the `terminal` record carrying `exc_type` and the formatted traceback,
  then closes the sink — **before** the chained hub handler runs. Note in a comment why: closing *after*
  the chained handler widens the window in which a crashing process holds an undrained sink. The
  consequence is accepted and documented — the hub's subsequent `logger.exception("Uncaught Exception!")`
  reaches `main_hcs.log` but not `run_logs/`, because the same traceback is already in the terminal record
  verbatim.
- [ ] 7.6. Register `close_all` with `atexit` as a **secondary only**. Document explicitly that this is
  **not** the FR-1.4 mechanism and is not relied on — `os._exit()` skips `atexit` entirely. It exists for
  entry points that end normally (scripts, the TCP server).
- [ ] 7.7. Write tests in `software/tests/squid/run_logs/test_lifecycle.py`: an uncaught exception raised
  from a `threading.Thread` and from the main thread each produce a `terminal` record carrying the
  exception **type and full traceback** (FR-1.6); the chained pre-existing hook still runs; two sinks
  install hooks once and restore them exactly on the second unregister (refcount); `close_all` is
  idempotent and closes every registered sink; the `atexit` path closes a sink on a normal interpreter
  exit; and an S-2 guard asserting `squid/logging.py`'s `new_thread_excepthook` body is unchanged.

**Requirements:** FR-1.3, FR-1.6, FR-4.4, NFR-1.4, NFR-4, NFR-7, NFR-8
**Design Reference:** C-7 (`squid/run_logs/lifecycle.py`); §4.4 crash path, §2.3, DD-2, DD-10
**Files:** `software/squid/run_logs/lifecycle.py`, `software/tests/squid/run_logs/test_lifecycle.py`

---

## Task 8: `StdoutTee`
- [ ] 8. `StdoutTee`

**Description:** The FR-8.6 mechanism (C-8): a line-splitting tee on `sys.stdout` that forwards unchanged
to the original stream and offers each completed line to the sink. This is how diagnostics originating
inside the vendored `fluidics_v2` tree are captured **without editing a single file under
`software/fluidics_v2/`** (S-3).

**Sub-tasks:**
- [ ] 8.1. In `software/squid/run_logs/stdout_tee.py`, implement `StdoutTee` wrapping the existing
  `sys.stdout`. Every `write()` forwards to the original stream **first and unchanged**, so console
  behaviour is byte-identical.
- [ ] 8.2. Accumulate into a line buffer and offer each completed line to the sink as `kind="stdout"`,
  `src="stdout"`, with the line in `msg`.
- [ ] 8.3. Never raise: any failure disables the tee and logs once through `squid.logging`. A `print()`
  must never become an exception source (S-6, NFR-1.4).
- [ ] 8.4. Guard re-entrancy with a thread-local flag so a sink diagnostic that itself prints cannot
  recurse.
- [ ] 8.5. Delegate `fileno`, `isatty`, `encoding`, `errors`, `buffer`, and `flush` to the wrapped stream.
- [ ] 8.6. No-op when `sys.stdout is None` (Windows `pythonw.exe`). Install and remove restore the **exact
  previous object**, by identity.
- [ ] 8.7. Document the two stated limitations in the module docstring: (a) the tee is a Python-level
  object, so a child process inheriting fd 1 writes past it — accepted for phase 1 because the fluidics
  work runs in a thread of this process (`control/fluidics.py:277`), which is the case FR-8.6 targets;
  (b) it captures *all* in-process stdout, including the remaining `print()` sites under `control/` — a
  feature for a run log, and `src="stdout"` lets a consumer separate it.
- [ ] 8.8. Write tests in `software/tests/squid/run_logs/test_stdout_tee.py`: a `print()` from a worker
  thread appears in `run_logs/` with `src="stdout"` **and** on the original stream; partial writes with no
  newline buffer until the line completes; a print issued from inside the sink's own diagnostic does not
  recurse; `fileno`/`isatty`/`encoding`/`errors`/`buffer` all delegate; `sys.stdout is None` is a clean
  no-op; removal restores the identical object; and a sink forced to raise disables the tee, logs once,
  and lets `print()` return normally.

**Requirements:** FR-8.6, FR-2.1, FR-2.3, FR-4.1, NFR-1.4, NFR-4, NFR-5
**Design Reference:** C-8 (`squid/run_logs/stdout_tee.py`); §7.1, §7.4, §3.1 (`stdout` kind)
**Files:** `software/squid/run_logs/stdout_tee.py`, `software/tests/squid/run_logs/test_stdout_tee.py`

---

## Task 9: `RunLogSink` facade and close state machine
- [ ] 9. `RunLogSink` facade and close state machine

**Description:** The facade (C-6) — the only object `control/` holds. Creates `run_logs/`, constructs the
writer and handler, holds the mutable `Correlation` block, exposes `emit_event()`, writes the config
snapshot and terminal records, and owns the close state machine and its idempotency.

> **S-1 — DRAIN ORDERING WARNING.** This task decides *where in the construction sequence* the
> `RunLogHandler` is built. That position is the FR-1.4 guarantee. See 9.2.

**Sub-tasks:**
- [ ] 9.1. In `software/squid/run_logs/sink.py`, implement
  `RunLogSink.create(*, acquisition_dir, experiment_id, run_id, config, filename="records.jsonl")` in
  exactly this order: make `run_logs/` → open the file in append mode → start the writer thread → write the
  `kind="config"` snapshot (FR-13.5) → **construct `RunLogHandler` and attach it to the `squid` root** →
  install the stdout tee when `capture_stdout` → register with C-7 (which installs crash hooks if this is
  the first sink).
- [ ] 9.2. **S-1.** The `RunLogHandler` construction in 9.1 must stay at that position: after the writer
  exists, and as the **last handler constructed in the process**. `logging.shutdown()` walks
  `_handlerList` in reverse creation order, so being last-created is the *entire* reason the sink drains
  before `main_hcs.log` closes. Moving it earlier, or constructing any other handler after it, breaks
  FR-1.4 **silently** — no test failure, no error, just the final records of a crashed run missing. State
  this in the method's docstring.
- [ ] 9.3. **`create()` never raises.** Any failure — unwritable directory, unopenable file, thread start
  failure — is logged through `squid.logging` and returns `None`; the acquisition proceeds sinkless. This
  is deliberately the opposite policy from the main log's `sys.exit(1)` at `main_hcs.py:95-97`
  (FR-1.7, FR-14.3).
- [ ] 9.4. Implement the mutable `Correlation` block with all six keys of §3 — `experiment_ID`, `run_id`,
  `cmd_uid`, `mcu_cmd_uid`, `time_point`, `fluidic_port` — snapshotted per record. `experiment_ID` and
  `run_id` are stamped on **every** record; the four fluidics keys are `null` on non-fluidics records. All
  six are always present, never omitted (FR-3.1 – FR-3.5).
- [ ] 9.5. Implement `emit_event(*, source, level, payload, kind="event", ids=None, mcu_elapsed_s=None)`:
  never raises, never blocks, never performs file I/O on the calling thread. Wrap in a bare
  `except BaseException` routing to a rate-limited `squid.logging` warning (FR-4.1, FR-4.4, NFR-1.4).
- [ ] 9.6. Implement `set_run_id(run_id)`, `set_fluidics_context(*, time_point, fluidic_port)`, and
  `attach_fluidics_controller(controller)`. The last one is the **seam** for C-9 here; the tap body lands
  in Task 14, so for now it is a documented no-op guarded by `capture_fluidics_telemetry`.
- [ ] 9.7. Implement `close(outcome, *, exc=None)` as the exact 7-step state machine of §4.2, idempotent
  and never raising, with each step's "why in this order" preserved as a comment: (1) flip `OPEN → CLOSING`
  atomically so `offer()` rejects into `rejected_after_close` — enqueue must stop **before** the drain or
  the drain cannot converge under load; (2) enqueue the `terminal` record (outcome, and for FR-1.6 the
  exception type and traceback) so it lands inside the drained stream in file order; (3) post the `STOP`
  sentinel carrying the absolute deadline; (4) the writer drains to empty or deadline; (5) the writer
  flushes the residual gap, writes the `summary`, flushes, closes, sets `closed_event`; (6) the caller
  waits on `closed_event` for `drain_timeout_s + 0.5 s` grace; (7) detach.
- [ ] 9.8. Step 7 detach order: `squid.logging.remove_handler`, remove the stdout tee and restore
  `sys.stdout` to the identical previous object, detach the fluidics tap, unregister from C-7, drop crash
  hooks if last. Detaching **after** the drain is what lets late records still land.
- [ ] 9.9. Report the residual loss windows rather than hiding them: count `rejected_after_close` (R-1);
  when the caller abandons after `drain_timeout_s + 0.5 s` (R-3), report the abandoned count as an `ERROR`
  through `squid.logging`, which still reaches `main_hcs.log`. Document that **absence of a `summary` line
  is itself the signal** that the sink did not close cleanly, and that a consumer must then treat the tail
  as truncated (FR-1.8).
- [ ] 9.10. Write tests in `software/tests/squid/run_logs/test_sink.py`: `create()` returns `None` without
  raising and without calling `sys.exit` when the directory is unwritable or the file cannot be opened
  (FR-1.7); `kind="config"` is the first record and carries `RunLogsConfig.as_dict()` plus the resolved
  path, experiment ID, run ID, pid and provenance string (FR-13.5); `close()` is idempotent under
  concurrent callers and produces exactly one `terminal` and one `summary`; the `summary` is the last
  parseable line; the caller's wait is bounded at `drain_timeout_s + 0.5 s`; an emit after `CLOSING` is
  counted in `rejected_after_close`; detach restores the handler set, `sys.stdout` by identity, and the
  crash hooks; every record carries `experiment_ID` and all six `ids` keys with explicit `null` where
  unavailable.
- [ ] 9.11. Write the two subprocess tests in `software/tests/squid/run_logs/test_sink_shutdown.py`: **(a)
  the `os._exit()` drain (FR-1.4)** — a subprocess builds a sink, emits N records, calls
  `logging.shutdown()` then `os._exit(0)`; the parent asserts the `summary` line exists and both NFR-2
  identities hold. **(b) truncation (FR-1.8, NFR-13)** — a subprocess is `SIGKILL`ed mid-run; the parent
  asserts every line but at most the last parses cleanly. Both must close what they construct per
  `tests/conftest.py`, and neither may depend on `atexit`.

**Requirements:** FR-1.1, FR-1.2, FR-1.3, FR-1.4, FR-1.5, FR-1.6, FR-1.7, FR-1.8, FR-3.1, FR-3.2, FR-3.3,
FR-3.4, FR-3.5, FR-4.1, FR-4.4, FR-4.5, FR-13.5, FR-14.2, FR-14.3, NFR-1.4, NFR-2, NFR-4, NFR-12, NFR-13
**Design Reference:** C-6 (`squid/run_logs/sink.py`); §2.3, §4.1, §4.2, §4.3 (R-1 … R-4), §4.4, §10.3
**Files:** `software/squid/run_logs/sink.py`, `software/tests/squid/run_logs/test_sink.py`,
`software/tests/squid/run_logs/test_sink_shutdown.py`

---

## Task 10: `[LOGGING]` configuration section in `control/_def.py`
- [ ] 10. `[LOGGING]` configuration section in `control/_def.py`

**Description:** Read the new `[LOGGING]` section from the cached `.ini` (C-11), in exactly the shape of
the existing `[GENERAL] enable_memory_profiling` block. `_def.py` collects raw strings; **all** validation
is delegated to `RunLogsConfig` (Task 1).

**Sub-tasks:**
- [ ] 10.1. Add a new `[LOGGING]` block reading `CACHED_CONFIG_FILE_PATH`, placed immediately after the
  `[GENERAL]` block at `control/_def.py:1497`, with the same `try/except Exception → log.warning → keep
  defaults` shape as `:1479-1485`. The block never raises (FR-13.6).
- [ ] 10.2. Collect the 14 keys of design §10.1 as raw strings and call
  `squid.run_logs.config.RunLogsConfig.from_mapping(raw, on_problem=log.warning)`. Do **no** validation,
  range checking, or default substitution in `_def.py` — that all lives in C-1 where it is testable
  headless. `control` → `squid` is an existing, allowed import direction.
- [ ] 10.3. Expose the resulting `RunLogsConfig` as a module-level value the controller reads in Task 11.
- [ ] 10.4. Apply `enable_per_acquisition_log` over the existing `ENABLE_PER_ACQUISITION_LOG` constant at
  `control/_def.py:836`, making it settable from the same surface. Its sole reader,
  `control/core/multi_point_controller.py:334`, is **unchanged** (FR-13.3).
- [ ] 10.5. Add no `from control._def import *` anywhere (S-9), and change no existing `[GENERAL]` handling.
- [ ] 10.6. Write tests in `software/tests/control/test_def_logging_section.py`: with no `[LOGGING]`
  section the result equals all documented defaults and nothing warns; a fully populated section parses to
  the stated values; a malformed value produces a warning plus the documented default and no exception; a
  missing or unreadable cached `.ini` yields defaults; `ENABLE_PER_ACQUISITION_LOG` is overridden in both
  directions; and an **FR-13.4 test** asserting that with no `[LOGGING]` present nothing changes for any
  pre-existing sink — `main_hcs.log` handler configuration (`squid/logging.py:196-198`), console level
  `INFO` (`:63`), per-acquisition log enabled (`_def.py:836`), and the worker level from
  `SQUID_WORKER_LOG_LEVEL` defaulting to `INFO` (`job_processing.py:939-946`).

**Requirements:** FR-13.1, FR-13.2, FR-13.3, FR-13.4, FR-13.6, FR-9.6, FR-1.5, FR-4.2, NFR-11
**Design Reference:** C-11 (`control/_def.py`); §10.1, §10.2, §10.3, DD-8
**Files:** `software/control/_def.py`, `software/tests/control/test_def_logging_section.py`

---

## Task 11: Sink lifecycle in `MultiPointController`
- [ ] 11. Sink lifecycle in `MultiPointController`

**Description:** Wire the sink into the acquisition engine (C-12): create at acquisition start, close on
completion / abort / setup-failure / controller-close, supply the correlation identifiers, and attach the
sink to the fluidics facade. After this task the feature is end-to-end for the `squid.*` logging ingress.

> **S-1 — DRAIN ORDERING WARNING.** This task chooses *when in the process lifetime* the sink — and
> therefore the `RunLogHandler` — is constructed. See 11.2.

**Sub-tasks:**
- [ ] 11.1. Add `_start_run_logs()` and call it from `run_acquisition` (`:689`) **immediately after**
  `_start_per_acquisition_log()` at `:701` — the method that builds `acq_dir` at `:341` and attaches
  `acquisition.log` at `:344`. It builds a `RunLogsConfig` from the `_def` values (Task 10), returns early
  when `enabled` is false, and calls `RunLogSink.create(acquisition_dir=acq_dir,
  experiment_id=self.experiment_ID, run_id=None, config=…)`. The controller holds a `RunLogSink` or `None`.
- [ ] 11.2. **S-1.** Constructing the sink here — at acquisition start, after the console handler was
  created at import (`squid/logging.py:55`) and after the main log's `RotatingFileHandler`
  (`main_hcs.py:95`) — is what makes the sink's `RunLogHandler` the last-created handler and therefore the
  first closed by `logging.shutdown()`. **Do not hoist this call to construction time, module import, or
  microscope setup, and do not attach any new handler after it.** Either change breaks FR-1.4 with no test
  failure and no error.
- [ ] 11.3. After `RunStateWriter.start(...)` succeeds at `:911-917`, call
  `sink.set_run_id(self._run_state_writer.run_id)` (FR-3.2). Records emitted between creation and this
  point carry `run_id: null` — correct and explicit rather than missing (FR-3.5).
- [ ] 11.4. Close on **every** path with the right outcome, each beside the existing stop site: `finish_fn`
  at `:855-860` next to `_stop_per_acquisition_log()` at `:860`, outcome `completed` or `aborted` chosen
  from `self.abort_acqusition_requested` (set at `:1074`) — an abort is a cooperative return through the
  same callback, so nothing is skipped; the setup-failure `finally` at `:960-969` next to `:965` and the
  breadcrumb `end("error", None)` at `:964`, outcome `error`; and `MultiPointController.close()` at `:1108`
  after the abort + join at `:1132-1141`, outcome `aborted` (covers GUI close and test teardown).
- [ ] 11.5. Write records **only** through `sink.emit_event`. The controller never opens or touches a
  `run_logs/` file (FR-4.3).
- [ ] 11.6. When fluidics is in use, call `self.fluidics.set_run_context(sink, …)`. The seam itself lands
  in Task 13, so guard the call so Task 11 is independently runnable and green.
- [ ] 11.7. Remove and reorder nothing: `acquisition.log`, `coordinates.csv`, `acquisition.yaml`,
  `frames.csv` and the watchdog `run.json` continue to be produced exactly as today (FR-14.2, NFR-7). The
  `ENABLE_PER_ACQUISITION_LOG` reader at `:334` is untouched.
- [ ] 11.8. Write tests in `software/tests/control/core/test_multi_point_run_logs.py` using the existing
  simulation substrate (simulated cameras + `control/firmware_sim_serial.py`), no hardware: a simulated run
  produces `run_logs/records.jsonl` containing the timing-manager report block (`control/utils.py:594`,
  dumped at `multi_point_worker.py:561`) and the `[MEM]` lines where enabled
  (`control/core/memory_profiler.py:346`) (FR-7.1, FR-7.2); the `terminal` outcome is `completed` on a
  normal run, `aborted` on an abort, `error` on a setup failure, and `aborted` via `close()`;
  `experiment_ID` is on every record and `run_id` is non-null after the breadcrumb starts; with
  `enable_run_logs=false` no `run_logs/` is created and nothing else changes; and a forced
  `RunLogSink.create` failure leaves the acquisition running to completion with no `sys.exit` and no raise
  into the acquisition path (FR-1.7). Fixtures close what they construct.

**Requirements:** FR-1.1, FR-1.2, FR-1.3, FR-1.7, FR-3.1, FR-3.2, FR-7.1, FR-7.2, FR-13.3, FR-14.2,
NFR-1.4, NFR-5, NFR-7
**Design Reference:** C-12 (`control/core/multi_point_controller.py`); §4.1, §4.4, §2.2
**Files:** `software/control/core/multi_point_controller.py`,
`software/tests/control/core/test_multi_point_run_logs.py`

---

## Task 12: Repoint the nine unconfigured-root-logger modules
- [ ] 12. Repoint the nine unconfigured-root-logger modules

**Description:** One line each in nine modules (C-15): `logging.getLogger(__name__)` →
`squid.logging.get_logger(__name__)`. Message strings, levels, and call-site arguments untouched. Six of
the nine are the whole `control/models/` configuration-validation layer, invisible in every log file today.

**Sub-tasks:**
- [ ] 12.1. Change the logger constructor at each of the nine anchors and nowhere else:
  `control/widgets.py:13`, `control/modbus_rtu.py:11`, `control/default_config_generator.py:33`,
  `control/models/acquisition_config.py:32`, `control/models/confocal_config.py:16`,
  `control/models/filter_wheel_config.py:14`, `control/models/illumination_config.py:17`,
  `control/models/hardware_bindings.py:17`, `control/models/camera_registry.py:14`.
- [ ] 12.2. Change **nothing else** in those files: no message string, no level, no call-site argument
  (FR-10.2, NFR-7, NFR-8). Use the `log = squid.logging.get_logger(__name__)` convention (NFR-11).
- [ ] 12.3. Note in the commit/PR body why no `squid.squid.*` name results: these modules live under
  `control/`, so `__name__` yields `squid.control.models.…`. The double-prefix defect at
  `squid/logging.py:76` bites only modules *inside* the `squid` package. Fixing the 8 existing
  double-prefixed sites is **out of scope** (FR-10.4).
- [ ] 12.4. Write tests in `software/tests/control/test_logger_repointing.py`: a **predicate gate** that
  fails if `rg -n "logging\.getLogger\(__name__\)" software/control/` returns anything — baseline 9,
  target 0 (FR-10.3); a test importing the nine touched modules and asserting that no `squid.squid.*` name
  appears in `logging.Logger.manager.loggerDict` beyond an **exact allowlist** of the eight known-existing
  ones (FR-10.4); and a spot-check that a representative message from two of the repointed modules is
  emitted with an unchanged string and level (FR-10.2). `control/widgets.py` is a GUI module — the change
  is a constructor only, so the test must not require a `QApplication`; leave any widget-instantiating
  coverage to the existing separate GUI pytest invocation.

**Requirements:** FR-10.1, FR-10.2, FR-10.3, FR-10.4, NFR-7, NFR-8, NFR-11
**Design Reference:** C-15 (nine modules under `software/control/`); §8
**Files:** `software/control/widgets.py`, `software/control/modbus_rtu.py`,
`software/control/default_config_generator.py`, `software/control/models/acquisition_config.py`,
`software/control/models/confocal_config.py`, `software/control/models/filter_wheel_config.py`,
`software/control/models/illumination_config.py`, `software/control/models/hardware_bindings.py`,
`software/control/models/camera_registry.py`, `software/tests/control/test_logger_repointing.py`

---

## Task 13: Fluidics bridge — real logger, guarded callback, run parameters
- [ ] 13. Fluidics bridge — real logger, guarded callback, run parameters

**Description:** Give `control/fluidics.py` a real `squid.logging` child logger (C-13), make the default
worker callbacks log rather than print, guard `log_callback`, record the round index, add the
`set_run_context` seam, and emit the FR-8.5 run-parameters event. The bridge still creates no file and owns
no writer.

> **S-3.** `software/fluidics_v2/` is a git submodule. **No file under it may be opened, edited, or
> depended upon by this task.** Every change below is Squid-side and tracked.

**Sub-tasks:**
- [ ] 13.1. Add `log = squid.logging.get_logger(__name__)` at module level (FR-8.1, NFR-11). The bridge
  today creates no logger at all.
- [ ] 13.2. Make the four default `worker_callbacks` lambdas at `control/fluidics.py:58-61` emit through
  `log` instead of `print` (FR-8.2).
- [ ] 13.3. Make the port-name dump at `:88` emit through `log.info` instead of `print` (FR-8.1).
- [ ] 13.4. Guard `log_callback` at `:264`, `:271`, `:305` — `if callable(self.log_callback):
  self.log_callback(msg)` — and log the diagnostic through `log` **unconditionally**. The seam survives for
  GUI display (`control/widgets.py:9931` keeps working) but stops being the transport, so a headless driver
  gets the message and an unassigned callback can no longer raise `TypeError` (FR-8.3, FR-8.4, NFR-4).
- [ ] 13.5. In `update_port` (`:305-306`), record the **round index** it was given, not only the
  interpolated port name, and push it into the sink via `set_fluidics_context(time_point=…,
  fluidic_port=…)`. The index originates at `control/core/multi_point_worker.py:504` (FR-3.4).
- [ ] 13.6. Add `set_run_context(sink, experiment_id, run_id)`, called by the controller at acquisition
  start (Task 11's 11.6 call site) (FR-3.1, FR-3.2).
- [ ] 13.7. Add `record_run_parameters()` emitting **one** `event` record carrying: the round list (`:311`),
  the port→reagent name mapping (`:83-87`), the sequence-file path (`:129`) plus a SHA-256 digest of its
  contents, the before/after-imaging partition (`:149-150`), and the fluidics configuration path (`:36`).
  This writes to `run_logs/`, **not** to `acquisition.yaml`, so the frozen `acquisition.yaml` field set is
  untouched and NFR-8 is not engaged (FR-8.5).
- [ ] 13.8. **Record** the waste-port literal at `control/fluidics.py:100` in the parameters event and
  **do not correct it**. Recording is in scope; correcting is an explicit scope violation.
- [ ] 13.9. When `capture_fluidics_telemetry` is set, call `sink.attach_fluidics_controller(self.controller)`
  immediately after the controller is constructed at `:95`. The tap body lands in Task 14; here the call
  site exists and is a documented no-op until then (FR-9.6).
- [ ] 13.10. Write tests in `software/tests/control/test_fluidics_logging.py` driven by
  `Fluidics(simulation=True)` — `FluidControllerSimulation`, `SyringePumpSimulation`,
  `TCMControllerSimulation` — with `log_callback=None` and **no `QApplication` constructed** (this is also
  the NFR-4 test): the three round diagnostics reach `run_logs/` and nothing raises `TypeError` (FR-8.4);
  the four worker callbacks emit log records, not prints (FR-8.2); the parameters event carries all six
  items with a stable SHA-256 over a fixture sequence file and includes the waste-port literal unchanged
  (FR-8.5); `time_point` and `fluidic_port` appear on records produced during a round (FR-3.4);
  `set_run_context` stamps `experiment_ID` and `run_id`; and the `print()` count under `software/control/`
  is 233 and in any case ≤ 238 (NFR-11).

**Requirements:** FR-8.1, FR-8.2, FR-8.3, FR-8.4, FR-8.5, FR-8.6 (call site), FR-3.1, FR-3.2, FR-3.4,
FR-9.6, NFR-4, NFR-5, NFR-7, NFR-8, NFR-11
**Design Reference:** C-13 (`control/fluidics.py`); §7.1, §7.2, §7.3 (installation point)
**Files:** `software/control/fluidics.py`, `software/tests/control/test_fluidics_logging.py`

---

## Task 14: Fluidics MCU telemetry tap and its in-tree double
- [ ] 14. Fluidics MCU telemetry tap and its in-tree double

**Description:** `FluidicsTelemetryTap` (C-9): duck-typed instance-level wrappers over the fluidics
controller's `get_mcu_status` / `send_command`, continuous/discrete classification, the Q-1 envelope field,
and command-status capture. Plus the always-on in-tree double that makes the whole path testable in CI.

> **FR-9.1 IS SETTLED — implement the amended wording.** FR-9.1 no longer asks for the MCU's full
> 16.7 Hz frame rate. As amended it requires the continuous fields to be recorded **whenever the host reads
> an MCU status frame**, bounded above by the MCU's emission rate of one 30-byte frame per 60 ms, for the
> duration of each fluidics command — and it forbids raising that rate with a poller of our own. Two
> coverage gaps follow and are **accepted**: nothing is captured **between** commands (the host reads the
> port only inside `wait_for_completion()`, `fv2/software/fluidics/control/controller.py:192-198`), and
> frames are lost **within** a command, because `read_received_packet_nowait(discard_buffer=True)` drains
> the buffer and keeps only the latest packet beneath the wrapped call. Both are recorded as **L-4 in
> `requirements.md`** — that document's *telemetry-coverage* limitation, **not** `design.md`'s L-4, which is
> a different item about provisional budgets; do not conflate the two. **`design.md` §7.5** carries the
> implementation and the full rationale. **Add no poller, no thread, no timer.** That instruction is now the
> load-bearing constraint: §7.5's entire account of the two gaps holds only for as long as FR-9.4 does.
> Sub-task 14.12 makes it machine-checkable.

> **S-3.** No file under `software/fluidics_v2/` may be opened, edited, or depended upon at runtime.

**Sub-tasks:**
- [ ] 14.1. Create `software/squid/run_logs/fluidics_tap.py` with `FluidicsTelemetryTap`. It imports
  nothing from `control` **and** nothing from `fluidics_v2`; it receives the controller object as an
  argument (S-3, S-5, NFR-10).
- [ ] 14.2. Install by replacing two **instance attributes** with wrappers that call through to the
  original bound methods and return their results unchanged (DD-7 — class-level patching would affect every
  instance in the process, including one built by a test or a second driver, and is harder to remove
  cleanly). Note that the vendored `wait_for_completion` (`controller.py:192-198`) calls
  `self.get_mcu_status()`, so it resolves to the wrapper through normal attribute lookup — polling inside
  that loop is captured without wrapping it separately, which would double-record.
- [ ] 14.3. Duck-type the installation: wrap only attributes that exist, log **one** `DEBUG` line naming
  what was skipped, and never raise. `FluidControllerSimulation` (`fv2/.../controller.py:742-756`)
  implements none of `get_mcu_status`, `recorded_data`, or `cmd_uid`, so on a stock simulation run no
  telemetry is produced — the same shape as L-3, and expected, not a defect.
- [ ] 14.4. `get_mcu_status` wrapper: call through, then snapshot `controller.recorded_data`
  (`fv2/.../controller.py:326-339`) and build the records below. **Return the original
  `MCU_command_execution_status` untouched.** Emit one `event` record carrying that execution status —
  the value every caller currently discards (FR-9.5).
- [ ] 14.5. `send_command` wrapper: call through, then read `controller.cmd_uid`
  (`fv2/.../controller.py:349`) into the tap's current-command context so subsequent records carry
  `cmd_uid`, and emit one `event` naming the command (FR-3.3).
- [ ] 14.6. Classification per frame, per §7.3 and the §12 amendment. **Continuous** — `pressures` (4),
  `flowrates` (2), `vol_ul`, and `measurement_pump_power` — one `telemetry` record per frame
  (FR-9.1 as amended — see the note above). **Discrete** — `selector_valves_pos` (5),
  `bubble_sensor_states`, `solenoid_valves` — one baseline record of all discrete fields at capture start,
  then a record only when a value differs from the last recorded value, listing the changed keys in
  `payload["changed"]` (FR-9.2, L-2). **Envelope** — `MCU_CMD_time_elapsed` → `mcu_elapsed_s` on every
  telemetry record. **Identity** — `MCU_received_command_UID` → `ids.mcu_cmd_uid`.
- [ ] 14.7. FR-9.4: add no serial traffic, no sleep, and **no lock** around the device call; alter neither
  arguments nor return values. Put the reason for the absent lock in a comment so nobody adds one later: a
  lock across "call + read `recorded_data`" would serialise concurrent callers of `get_mcu_status`, which
  is a timing change to the instrument. The cost is a rare interleaving if two threads poll concurrently,
  and that is exactly what `mcu_elapsed_s` plus `seq` let a reader detect — fidelity loses to NFR-7, and
  the loss is detectable rather than silent.
- [ ] 14.8. Detach cleanly when the sink closes, restoring the original bound methods by identity.
- [ ] 14.9. **Tier 1 — the always-on in-tree double (S-4, mandatory).** Add
  `software/tests/squid/run_logs/fakes.py::FakeFluidController`: stdlib-only, no submodule, no hardware, a
  `recorded_data` dict with exactly the twelve keys of `controller.py:326-339`, a `get_mcu_status()`
  returning an execution status, and an incrementing `cmd_uid`. **This double is what satisfies NFR-5 for
  the telemetry path.** A submodule-gated test alone does not: `main.yml` performs no submodule init, so
  such a test skips in CI, and a skipped test is indistinguishable from a passing one.
- [ ] 14.10. **Tier 2 — submodule-gated contract test (additive, never a substitute).** In
  `software/tests/squid/run_logs/test_fluidics_tap_contract.py`, guard with `pytest.importorskip`;
  construct a real `FluidController("sim", use_cobs=False)` and inject a fake serial object exposing only
  `in_waiting` and `read()` — all that `read_received_packet_nowait` uses (`controller.py:104-148`) — then
  feed synthetic 30-byte frames and assert (a) the real decoder produces exactly the key set Tier 1
  declares and (b) the tap records the same values. This pins the double against reality without editing
  the submodule and without requiring it in CI.
- [ ] 14.11. Write the Tier-1 tests in `software/tests/squid/run_logs/test_fluidics_tap.py`: one
  `telemetry` record per frame carrying all eight continuous fields (FR-9.1); a discrete baseline at
  capture start followed by transition-only records with a correct `changed` list, and **no** record on an
  unchanged frame (FR-9.2); **the §12 invariant — no `kind="telemetry"` record may carry
  `mcu_elapsed_s: null`**; `ids.cmd_uid` and `ids.mcu_cmd_uid` are populated on telemetry records (FR-9.3,
  FR-3.3); the execution-status `event` is emitted and the wrapper's return value is byte-identical to the
  unwrapped call (FR-9.5); arguments pass through unchanged and the underlying object is called exactly
  once per wrapper invocation, with no added sleep, lock, or extra device call (FR-9.4); a controller
  missing all three attributes is skipped with one `DEBUG` line and no raise; detach restores the
  originals; and `run_logs_capture_fluidics_telemetry=false` installs nothing (FR-9.6).
- [ ] 14.12. **Tier 1 — the FR-9.4 no-poller enforcement test (S-4, always runs).** In the same
  `software/tests/squid/run_logs/test_fluidics_tap.py`, driven by the Tier-1 `FakeFluidController` of 14.9,
  assert per design §11 that installing the tap and driving a full command adds no concurrency and no
  device interaction of our own: (a) `threading.enumerate()` is **unchanged across install, capture, and
  teardown** (compare the thread set, not just its length); (b) **no `threading.Timer` is constructed** —
  patch `threading.Timer` with a double that fails the test if it is called at all; and (c) **the
  controller is called exactly as often with the tap installed as without it** — run the identical command
  sequence against a bare `FakeFluidController`, count `get_mcu_status` and `send_command` invocations on
  each, and assert the two counts are equal. Arm (c) is **not** redundant with (a): it is what catches a
  pass-through regression — an extra, duplicated, or swallowed device call — that a thread count cannot
  see. This test belongs in **Tier 1 and must never be moved into the submodule-gated Tier-2 file of
  14.10**: `main.yml` runs no submodule init, so a Tier-2 skip is indistinguishable from a pass, and this
  assertion is the guard on design §7.5, whose whole account of the two coverage gaps holds only for as
  long as FR-9.4 does (FR-9.4; design §7.5, §11).

**Requirements:** FR-9.1, FR-9.2, FR-9.3, FR-9.4, FR-9.5, FR-9.6, FR-3.3,
FR-8.6, NFR-4, NFR-5, NFR-7, NFR-10
**Design Reference:** C-9 (`squid/run_logs/fluidics_tap.py`); §7.1, §7.3, §7.5 (FR-9.1 as amended, the two
coverage gaps, no poller), §11 (two-tier testing), §12 (Q-1 amendment), DD-7
**Files:** `software/squid/run_logs/fluidics_tap.py`, `software/tests/squid/run_logs/fakes.py`,
`software/tests/squid/run_logs/test_fluidics_tap.py`,
`software/tests/squid/run_logs/test_fluidics_tap_contract.py`

---

## Task 15: Worker log identity and per-runner child sink
- [ ] 15. Worker log identity and per-runner child sink

**Description:** Fix the worker-log path defect (C-14): pass the worker's log identity explicitly instead
of deriving it from handler order, qualify the paths per runner, attach non-destructively, reach the
pre-warmed child, and give the child its own `RunLogSink`.

> **S-1 — DRAIN ORDERING WARNING.** The child process builds its own handler stack. See 15.7.

**Sub-tasks:**
- [ ] 15.1. Add a `WorkerLogTarget(acquisition_dir, experiment_id, run_id, runner_label)` value object,
  built from the acquisition identity the worker already holds — the same `self.experiment_path` it passes
  into `AcquisitionInfo` at `control/core/multi_point_worker.py:154`.
- [ ] 15.2. **Delete the derivation.** `control/core/multi_point_worker.py:256` no longer calls
  `squid.logging.get_current_log_file_path()`. Resolution is derived from identity, never from handler
  order (FR-11.2). Today that call returns the *first* `FileHandler` on the squid root
  (`squid/logging.py:282-284`), and since `RotatingFileHandler` subclasses `FileHandler` and the main log
  attaches first (`main_hcs.py:95`), the answer is always `main_hcs.log`.
- [ ] 15.3. Qualify both paths in the child: `{acquisition_dir}/worker_{runner_label}_{pid}.log` for the
  plain-text sink and `{acquisition_dir}/run_logs/worker_{runner_label}_{pid}.jsonl` for the child's own
  `RunLogSink`. `runner_label` is the job class the runner serves; two live runners cannot collide because
  both the label and the pid differ (FR-11.1, FR-11.3, NFR-12). **DD-9: the plain-text worker log sits
  beside `acquisition.log`, NOT inside `run_logs/`** — `run_logs/` stays JSON-lines only, one schema, one
  parser.
- [ ] 15.4. Attach non-destructively: `add_file_handler(..., replace_existing=False)`. A `None` return is
  logged and the child continues without the text sink. The child never removes or closes a handler bound
  to a path it did not create (FR-11.4). This replaces today's `replace_existing=True` at
  `control/core/job_processing.py:948-952`, which lets two runners clobber each other.
- [ ] 15.5. Reach the pre-warmed child: add `JobRunner.configure_run_logging(target)` which stores the
  target locally **and** posts it as a typed control message on the existing input queue. `run()`'s loop
  already skips a `None` sentinel (`job_processing.py:972-974`); add one branch recognising the target
  message and calling `_attach_worker_logging(target)`. A runner constructed with a target applies it at
  the top of `run()`; a pre-warmed runner (constructed with `log_file_path=None` at
  `multi_point_controller.py:271-275`, whose `set_acquisition_info` only mutates the parent's copy at
  `job_processing.py:878-886`) applies it when the message arrives. Both converge on one function.
- [ ] 15.6. The child's `RunLogSink` stamps `experiment_ID` and `run_id` from the target on every record
  (FR-11.5, FR-3.1, FR-3.2).
- [ ] 15.7. **S-1.** Inside `_attach_worker_logging`, construct the plain-text `FileHandler` **before** the
  child's `RunLogHandler`, for the same reverse-`_handlerList` reason as the parent: the child's
  `RunLogHandler` must be the last handler created in that process so its drain runs first on the child's
  normal return. Do not reorder these two constructions. Note that a `terminate()`
  (`job_processing.py:917-919`) is an R-2-class loss bounded by the flush interval — accepted, not a bug to
  design around, and not a reason to add another handler after the sink's.
- [ ] 15.8. No `sys.exit`, no raise into the child's job loop if either sink cannot be created; log and
  continue (FR-1.7 applied to the child).
- [ ] 15.9. Write tests in `software/tests/control/core/test_worker_log_path.py`, hardware-free, using a
  real `JobRunner` in simulation exercised **both pre-warmed and freshly constructed**: the text log lands
  at `{acquisition_dir}/worker_{label}_{pid}.log` and never in `<user_log_dir>` (FR-11.1); a source-level
  predicate asserting `get_current_log_file_path` is no longer called from
  `control/core/multi_point_worker.py` (FR-11.2); two concurrent runners with different labels and pids
  produce four distinct files, none truncating or interleaving into another (FR-11.3, NFR-12); a `None`
  return from `add_file_handler` is survivable and no foreign handler is removed (FR-11.4); child records
  carry `experiment_ID` and `run_id` (FR-11.5); and a handler-order assertion pinning the child's
  `RunLogHandler` as last-created (S-1 regression gate). Fixtures close what they construct.

**Requirements:** FR-11.1, FR-11.2, FR-11.3, FR-11.4, FR-11.5, FR-1.7, FR-3.1, FR-3.2, FR-1.4 (child
drain), NFR-5, NFR-12
**Design Reference:** C-14 (`control/core/job_processing.py`, `control/core/multi_point_worker.py`); §9 in
full, §2.2, DD-9, DD-11
**Files:** `software/control/core/multi_point_worker.py`, `software/control/core/job_processing.py`,
`software/tests/control/core/test_worker_log_path.py`

---

## Task 16: Characterisation tests pinning the analyser's 14 string dependencies
- [ ] 16. Characterisation tests pinning the analyser's 14 string dependencies

**Description:** Pin the strings `tools/analyze_acquisition_logs.py` scrapes out of `acquisition.log`, so
the next person to reword a message finds out from CI rather than from a silently wrong analysis. This is
the enforcement mechanism for NFR-8 (S-8).

**Sub-tasks:**
- [ ] 16.1. Create `software/tests/tools/test_analyze_acquisition_logs_pinning.py` with **one test per
  regular-expression application** in `tools/analyze_acquisition_logs.py:109`–`:183` — **14 in total**
  (requirements correction C-1; scope.md's "~15 regexes" is superseded) (FR-12.1).
- [ ] 16.2. Each test **re-declares the analyser's pattern literally in the test body**, so a change on
  either side fails; drives the *producing* code to emit its message into a captured handler; and asserts
  the pattern matches the produced string (FR-12.4).
- [ ] 16.3. Pin, at minimum, the producers the map anchors: `Time taken for acquisition:`
  (`control/core/multi_point_worker.py:544`), `Time taken for acquisition/processing:` (`:548`),
  `total time for acquisition + processing + reset:` (`control/core/multi_point_controller.py:1052`),
  `num fovs:` (`:753`), `num regions:` (`:755`), `Stopping name=send_trigger with elapsed=`
  (`control/utils.py:565`), the writer-selection substrings (`ZARR_V3 output`, `SaveOMETiffJob`,
  `OME-TIFF`, `SaveImageJob`, `INDIVIDUAL_IMAGES`, `compression=`), the image-shape patterns, the per-timer
  report line (`control/utils.py:594`), and the three `[MEM]` patterns
  (`control/core/memory_profiler.py:350`, `:513`, `:530`) (FR-12.2).
- [ ] 16.4. The `send_trigger` test additionally asserts `record.levelno == logging.DEBUG`
  (`control/utils.py:565`): the image count is derived by counting those lines, so it depends on a
  DEBUG-capable file handler being attached (FR-12.3).
- [ ] 16.5. The timer-report test runs against the **full multi-line block** from
  `TimingManager.get_report()` (`control/utils.py:608-613`) with `re.MULTILINE`, pinning the leading
  whitespace produced by the `{:>30}` field width at `:594`, to which the analyser's pattern is coupled
  (FR-12.3).
- [ ] 16.6. Add an end-to-end test parsing a simulated run's `acquisition.log` through
  `parse_acquisition_log` and asserting `num_images > 0` and a non-empty `timer_stats` — this catches a
  rewording the per-pattern tests could miss (FR-12.4).
- [ ] 16.7. **S-8: no producing message string may be edited by this task.** These tests characterise
  current behaviour. If one fails on first run, the correct response is to fix the test's transcription of
  the pattern, **never** to reword the producer. Also assert that the number of pinned patterns is exactly
  14, so adding a 15th regex to the analyser without a pin fails CI.

**Requirements:** FR-12.1, FR-12.2, FR-12.3, FR-12.4, NFR-5, NFR-8
**Design Reference:** C-16 (`software/tests/tools/`); §11 "Characterisation tests (FR-12)"
**Files:** `software/tests/tools/__init__.py`,
`software/tests/tools/test_analyze_acquisition_logs_pinning.py`

---

## Task 17: Cross-cutting NFR verification suite
- [ ] 17. Cross-cutting NFR verification suite

**Description:** The remainder of C-16 — the gates that are only meaningful once every capture path exists:
fault injection, the accounting identity end-to-end, redaction through a real path, the five A4 budgets,
the boundary and convention counts, the no-behaviour-change equivalence, concurrency, crash survivability,
and coexistence with the existing logs.

**Sub-tasks:**
- [ ] 17.1. **Fault injection (NFR-1.3, NFR-1.4).** Four fixtures, each patching exactly one seam: the
  writer raises on every write; a write raises `OSError(ENOSPC)`; `run_logs/` is chmod `0o500`; the queue
  is pre-filled to capacity and never drained. Each runs a full simulated acquisition and asserts identical
  image count and identical `coordinates.csv` content versus a sink-disabled control run, and that **no
  exception reached a producer thread**.
- [ ] 17.2. **Accounting end-to-end (NFR-2).** Saturate a depth-8 queue with a stalled writer, force
  ≥ 1,000 drops, release, close, parse `records.jsonl`, and assert both identities **from the summary
  alone**; every `gap` carries `dropped_count > 0` and `gap_ms >= 0`; `seq` is strictly increasing with no
  duplicates.
- [ ] 17.3. **Redaction through a real capture path (NFR-3.1, NFR-3.3).** One planted positive control per
  family pushed through a real capture path, asserting no portion of the planted value appears anywhere
  under `run_logs/`; then run `.github/scripts/sdd-secret-scan.py`'s `scan_content` over the
  fault-injection suite's output and expect **zero findings**.
- [ ] 17.4. **Budget tests (A4).** Five tests, each reading its threshold from `RunLogsConfig().budgets` so
  every A4 figure is declared exactly once (§10.2), and all marked as a selectable group so the reference
  runner can be recalibrated without editing test bodies: emit latency p99.9 over ≥ 100,000 records against
  `budget_emit_p999_us` (NFR-1.1); redaction p99 against `budget_redaction_p99_us` (NFR-3.2); paired
  simulated runs, median of ≥ 5, against `budget_runtime_overhead_ratio` (NFR-1.2); a 60,000-frame
  fluidics-hour equivalent against `budget_bytes_per_fluidics_hour` (NFR-6.2); a non-fluidics run against
  `budget_nonfluidics_size_factor` (NFR-6.3).
- [ ] 17.5. **L-4 note, binding on 17.4.** Every numeric budget is **chosen, not measured**, and none may
  be treated as a guarantee until calibrated on a real instrument. If a budget test fails on the CI
  reference runner, the correct response is to record the measurement and propose a change to the defaults
  in C-1 — **not** to weaken an assertion inline, and **not** to change runtime behaviour, since by design
  no runtime code path branches on a budget.
- [ ] 17.6. **Boundary and convention gates.** No `control` import under `squid/run_logs/` and the
  `squid/` → `control/` count held at ≤ 20 (NFR-10); no `control` import in `squid/acquisition_state.py` or
  `acquisition_watchdog/`, and neither is modified by this feature (NFR-9); no `qtpy`, `PyQt5`,
  `control.widgets`, or `control.gui_hcs` in `sys.modules` after importing `squid.run_logs` in a **clean
  subprocess** (NFR-4); `print()` count under `software/control/` at ≤ 238 and expected 233 (NFR-11);
  `black --config software/pyproject.toml --check` clean over every file this feature touched (NFR-11).
- [ ] 17.7. **No-behaviour-change equivalence (NFR-7).** A simulated acquisition with the sink enabled and
  with it disabled produces identical `coordinates.csv` content (excluding timestamps), identical image
  count, identical `acquisition.yaml` field set, and identical zarr `_squid` attributes. No firmware
  command sequence changes.
- [ ] 17.8. **Concurrency (NFR-12).** Two simulated acquisitions run concurrently on one host write to
  distinct `run_logs/` directories; neither truncates, removes, nor interleaves records into the other's
  files.
- [ ] 17.9. **Crash survivability (NFR-13, FR-1.8).** `SIGKILL` a simulated run mid-acquisition and assert
  that every line in `run_logs/` except at most the final one parses cleanly.
- [ ] 17.10. **Coexistence (FR-14).** `main_hcs.log` is still written to the `platformdirs` user log
  directory with its launch-based rotation and 25-launch retention, unchanged (FR-14.1); `acquisition.log`,
  `coordinates.csv`, `acquisition.yaml`, `frames.csv` and the watchdog `run.json` heartbeat are all still
  produced as today (FR-14.2); and the main log's hard startup dependency — the `sys.exit(1)` at
  `main_hcs.py:95-97` — still fires when `main_hcs.log` cannot be opened (FR-14.3), in explicit contrast to
  FR-1.7's opposite policy for `run_logs/`.
- [ ] 17.11. Sub-tasks 17.1–17.10 **are** this task's tests. Additionally assert that every fixture added
  here closes what it constructs, per the `software/tests/conftest.py` convention, and that the whole suite
  runs inside the standard `cd software && python3 -m pytest` invocation with no hardware and no submodule
  (NFR-5, S-4).

**Requirements:** NFR-1, NFR-1.1, NFR-1.2, NFR-1.3, NFR-1.4, NFR-2, NFR-3, NFR-3.1, NFR-3.2, NFR-3.3,
NFR-4, NFR-5, NFR-6, NFR-6.1, NFR-6.2, NFR-6.3, NFR-7, NFR-8, NFR-9, NFR-10, NFR-11, NFR-12, NFR-13,
FR-1.8, FR-5.3, FR-6.1, FR-14.1, FR-14.2, FR-14.3
**Design Reference:** C-16 (`software/tests/…`); §11 (fault injection, accounting, redaction, boundary and
convention gates, budget tests), §14 (L-4)
**Files:** `software/tests/squid/run_logs/test_fault_injection.py`,
`software/tests/squid/run_logs/test_accounting.py`,
`software/tests/squid/run_logs/test_redaction_end_to_end.py`,
`software/tests/squid/run_logs/test_budgets.py`, `software/tests/squid/run_logs/test_boundaries.py`,
`software/tests/control/core/test_run_logs_no_behaviour_change.py`,
`software/tests/control/core/test_run_logs_concurrency.py`,
`software/tests/squid/run_logs/test_crash_survivability.py`,
`software/tests/squid/run_logs/test_coexistence.py`

---

## Requirement Coverage

Every requirement in `requirements.md` appears below. No requirement is unmapped; no task is without a
requirement.

### Functional requirements

| Requirement | Task(s) |
|-------------|---------|
| FR-1.1 | Task 9, Task 11 |
| FR-1.2 | Task 9, Task 11 |
| FR-1.3 | Task 7, Task 9, Task 11 |
| FR-1.4 | Task 6, Task 9, Task 15 |
| FR-1.5 | Task 1, Task 5, Task 9 |
| FR-1.6 | Task 7, Task 9 |
| FR-1.7 | Task 9, Task 11, Task 15 |
| FR-1.8 | Task 5, Task 9, Task 17 |
| FR-2.1 | Task 3, Task 5 |
| FR-2.2 | Task 3, Task 6 |
| FR-2.3 | Task 3, Task 6, Task 8 |
| FR-2.4 | Task 3, Task 5 |
| FR-3.1 | Task 9, Task 11, Task 13, Task 15 |
| FR-3.2 | Task 9, Task 11, Task 13, Task 15 |
| FR-3.3 | Task 9, Task 14 |
| FR-3.4 | Task 9, Task 13 |
| FR-3.5 | Task 3, Task 9 |
| FR-4.1 | Task 5, Task 6, Task 8, Task 9 |
| FR-4.2 | Task 1, Task 5, Task 10 |
| FR-4.3 | Task 5, Task 11 |
| FR-4.4 | Task 5, Task 6, Task 7, Task 9 |
| FR-4.5 | Task 5, Task 9 |
| FR-5.1 | Task 5 |
| FR-5.2 | Task 5 |
| FR-5.3 | Task 5, Task 17 |
| FR-5.4 | Task 3, Task 5 |
| FR-6.1 | Task 4, Task 17 |
| FR-6.2 | Task 4 |
| FR-6.3 | Task 1, Task 4 |
| FR-6.4 | Task 4 |
| FR-7.1 | Task 6, Task 11 |
| FR-7.2 | Task 11 |
| FR-7.3 | Task 2, Task 6 |
| FR-8.1 | Task 13 |
| FR-8.2 | Task 13 |
| FR-8.3 | Task 13 |
| FR-8.4 | Task 13 |
| FR-8.5 | Task 13 |
| FR-8.6 | Task 8, Task 13, Task 14 |
| FR-9.1 | Task 14 (14.6 classification, 14.11 per-frame assertion) |
| FR-9.2 | Task 14 |
| FR-9.3 | Task 14 |
| FR-9.4 | Task 14 (14.7 pass-through wrapper, 14.11 call-through assertions, 14.12 no-poller enforcement) |
| FR-9.5 | Task 14 |
| FR-9.6 | Task 1, Task 10, Task 13, Task 14 |
| FR-10.1 | Task 12 |
| FR-10.2 | Task 12 |
| FR-10.3 | Task 12 |
| FR-10.4 | Task 12 |
| FR-11.1 | Task 15 |
| FR-11.2 | Task 2, Task 15 |
| FR-11.3 | Task 15 |
| FR-11.4 | Task 15 |
| FR-11.5 | Task 15 |
| FR-12.1 | Task 16 |
| FR-12.2 | Task 16 |
| FR-12.3 | Task 16 |
| FR-12.4 | Task 16 |
| FR-13.1 | Task 1, Task 10 |
| FR-13.2 | Task 1, Task 10 |
| FR-13.3 | Task 10, Task 11 |
| FR-13.4 | Task 10 |
| FR-13.5 | Task 1, Task 9 |
| FR-13.6 | Task 1, Task 10 |
| FR-14.1 | Task 2, Task 17 |
| FR-14.2 | Task 9, Task 11, Task 17 |
| FR-14.3 | Task 2, Task 9, Task 17 |

### Non-functional requirements

| Requirement | Task(s) |
|-------------|---------|
| NFR-1 | Task 5, Task 6, Task 9, Task 17 |
| NFR-1.1 | Task 6, Task 17 |
| NFR-1.2 | Task 17 |
| NFR-1.3 | Task 17 |
| NFR-1.4 | Task 5, Task 6, Task 7, Task 8, Task 9, Task 17 |
| NFR-2 | Task 5, Task 9, Task 17 |
| NFR-3 | Task 4, Task 17 |
| NFR-3.1 | Task 4, Task 17 |
| NFR-3.2 | Task 4, Task 17 |
| NFR-3.3 | Task 17 |
| NFR-4 | Task 7, Task 8, Task 9, Task 13, Task 14, Task 17 |
| NFR-5 | Task 8, Task 11, Task 13, Task 14, Task 15, Task 16, Task 17 |
| NFR-6 | Task 5, Task 17 |
| NFR-6.1 | Task 3, Task 17 |
| NFR-6.2 | Task 17 |
| NFR-6.3 | Task 17 |
| NFR-7 | Task 2, Task 7, Task 11, Task 12, Task 13, Task 14, Task 17 |
| NFR-8 | Task 7, Task 12, Task 13, Task 16, Task 17 |
| NFR-9 | Task 17 |
| NFR-10 | Task 1, Task 14, Task 17 |
| NFR-11 | Task 1, Task 2, Task 4, Task 10, Task 12, Task 13, Task 17 |
| NFR-12 | Task 9, Task 15, Task 17 |
| NFR-13 | Task 5, Task 9, Task 17 |

### Coverage notes

- **No orphan requirements.** All 67 FR sub-requirements and all 13 NFRs (with their sub-clauses) map to at
  least one task.
- **No orphan tasks.** Every task cites at least one requirement and names at least one design component.
- **FR-9.1 is covered and its wording is settled.** FR-9.1 was amended to require capture **whenever the
  host reads an MCU status frame**, bounded above by the MCU's one-frame-per-60 ms emission rate, for the
  duration of each fluidics command, with **no poller, thread, or timer** added. Task 14 implements exactly
  that, which is also what the design always specified. The two resulting coverage gaps — nothing captured
  between commands, and frames lost *within* a command because
  `read_received_packet_nowait(discard_buffer=True)` drains the buffer and keeps only the latest packet —
  are recorded as **L-4 in `requirements.md`** (that document's telemetry-coverage limitation, which is
  **not** `design.md`'s L-4 about provisional budgets), and are implemented and explained in
  **`design.md` §7.5**. Sub-task 14.12 makes the no-poller constraint machine-checkable in Tier 1, because
  §7.5's account of the gaps holds only for as long as FR-9.4 does.
- **Two known defects are deliberately NOT tasks.** (a) The `set_stdout_log_level` `FileHandler`-only skip
  is handled **additively** by Task 2's level-lock marker (C-10), not by rewriting the existing function.
  (b) The `threading.excepthook` signature defect at `squid/logging.py:129-138` (DD-10) is **out of
  scope**: the design chains around it per NFR-7/NFR-8, Task 7 installs its own wrapper, and Tasks 2 and 7
  each carry a guard test asserting the hub is unmodified. See S-2.
- **Assumptions A1–A5 and limitations L-1 – L-4** are inherited from `requirements.md` and `design.md` and
  are not separately tasked. Note the two documents each carry a **different L-4**: `requirements.md`'s L-4
  records the two telemetry coverage gaps, while `design.md`'s L-4 records the provisional A4 budgets. It is
  **`design.md`'s L-4** that surfaces as Task 1's `Budgets` defaults and Task 17's budget group;
  `requirements.md`'s L-4 requires no code and is enforced by 14.12 instead. L-1, L-2 and L-3 are accepted
  limitations requiring no code.
