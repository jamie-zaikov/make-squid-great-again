# Scope: run-logs-capture

<!-- Owned by main session during pre-orchestrator scoping. Read by orchestrator and passed to all specialists. Fill in during scoping; lock before invoking the orchestrator. -->

## One-line description

Create a `run_logs/` directory inside each acquisition folder and capture as much of what the
instrument actually did as can be captured — as close to as-is as safety allows — so that a failed
unattended run can be reconstructed later, before anyone knows which specific signal they will need.

## Why this framing

The requirement is deliberately *pre-requirements*: we do not yet know which signal will turn out to
matter, so the design goal is **breadth of capture with bounded risk**, not a curated metric set.
Everything below follows from that, including the decision to accept volume and to prefer raw
records over derived ones.

This is grounded in an existing audit rather than a fresh survey. The `fluidics-logging-architecture`
feature mapped Squid's logging as of parent `e34dec3d` and found **one competent hub and fifteen ways
around it**. Those fifteen bypasses are this feature's target list.

## Open questions resolved

- **O1**: How much of the 15 mapped bypasses does this feature cover? → **Sink first, then wire
  sources.** Phase 1 builds `run_logs/`, the plumbing, and the highest-value sources: fluidics, the
  ~9 unconfigured-root-logger modules, and the acquisition engine. The remaining bypasses become a
  follow-up feature wired against a sink that is already proven. (source: user, scoping 2026-08-04)
- **O2**: How is fluidics MCU telemetry captured? The MCU streams a 30-byte status frame every 60 ms
  (~16.7 Hz) — four pressures, two flow rates, bubble sensors, five valve positions, a solenoid word,
  pump power, integrated volume — currently parsed into a dict that is overwritten on the next call
  and read by nothing. → **Continuous fields (pressures, flow rates, integrated volume) at full rate;
  discrete fields (valve positions, bubble sensors, solenoid word) on transition only.** Accepts that
  the discrete stream is derived rather than strictly as-is, because transitions are what
  reconstruction actually needs. (source: user)
- **O3**: What happens to credentials, given "as-is" means unfiltered and acquisition folders are
  copied and shared alongside data? → **Redact known secret patterns on write**, reusing the 13
  pattern families already vendored in `.github/scripts/sdd-secret-scan.py`. Accepts a small
  per-record runtime cost so `run_logs/` stays safe to share with the data it sits beside. (source:
  user)
- **O4**: What happens when the disk fills or the writer falls behind mid-run? → **Logging must never
  stall or abort an acquisition.** On backpressure or `ENOSPC`, drop records and write an explicit
  gap marker recording count and duration, so the loss is visible rather than silent. Directly
  applies product principle 7 ("never break the bench for the sake of the codebase"). (source: user)
- **O5**: Where does `run_logs/` live? → `{base_path}/{experiment_ID}/run_logs/`, alongside the
  existing `acquisition.log`, `coordinates.csv`, `acquisition.yaml`, and `frames.csv`. The
  acquisition directory is built at `control/core/multi_point_controller.py:341`. **Assumption for
  requirements to confirm.**
- **O6**: Does `run_logs/` replace the existing logs? → **No.** `main_hcs.log` remains the always-on
  process log with its 25-launch rotation; `run_logs/` is a per-run capture that travels with the
  data. Activity outside an acquisition window has no `run_logs/` to go to and continues to reach
  only `main_hcs.log` — a known limitation to state explicitly, not solve here. **Assumption for
  requirements to confirm.**

## Discrepancies reconciled

- **D1**: "As-is" capture vs product principle 2, which mandates structured logging and calls
  `print()` a defect. → Reconciled by separating *envelope* from *payload*: each source's payload is
  recorded verbatim (post-redaction), inside a structured, machine-readable envelope carrying
  timestamp, source, and correlation identifiers. Raw fidelity is preserved without producing another
  unparseable free-text blob — which is the exact failure the recon documented.
- **D2**: The recon's own remediation ranking put "give `control/fluidics.py` a logger" first and
  "decide about the worker-log path" fifth, warning it must be settled **before adding volume, or new
  logging lands in the wrong file**. → The worker-log defect is therefore promoted into phase 1.
  `get_current_log_file_path()` (`squid/logging.py:274`) returns the **first** `FileHandler`, and
  `RotatingFileHandler` subclasses it, so worker logs resolve to `main_hcs_worker.log` in the user
  log directory instead of beside their acquisition. The name is not qualified by job class and is
  opened with `replace_existing=True`, so concurrent runners compute the same path and can clobber
  each other.
- **D3**: Capturing more must not break the existing consumer. `tools/analyze_acquisition_logs.py`
  scrapes `acquisition.log` with **14** regex applications (corrected 2026-08-04, C-1: this scope
  originally said "~15"; the anchored count in map-05 §5.2 is 14, all in one function) tightly
  coupled to exact message wording — image count
  is derived by counting `Stopping name=send_trigger` lines — and **no test pins those strings**. →
  Existing message text in `acquisition.log` is frozen for this feature. New capture goes to
  `run_logs/`. Characterisation tests pinning the strings the analyser depends on are in scope, so
  the next person to reword a message finds out from CI rather than from a silently wrong analysis.
- **D4**: Fluidics has no logger and its only route to the main log is an optional `log_callback`
  that defaults to `None` and is assigned **only by the GUI** — so any non-GUI driver raises
  `TypeError`. → Fluidics gets a real `squid.logging` child logger. The callback stays for GUI
  display but stops being the transport, which also removes a headless-operation defect (product
  principle 4: the GUI is a client, not the source of truth).
- **D5**: Advancing the stale `fluidics_v2` submodule pin does **not** improve observability — the
  recon measured 76 `print()` sites in the pinned generation against 100 at Squid-Fluidics HEAD, with
  telemetry persistence gated-and-never-enabled in both. → This feature is independent of
  `fluidics-vendor-stabilize` and must not be sequenced behind it. It does, however, touch the same
  files, so the two should not run concurrently.

## Scope boundaries

**In v1:**

- A `run_logs/` sink under the acquisition directory, created at acquisition start and closed
  cleanly at end — including on abort, crash, and the `os._exit()` path `main_hcs.py` uses to dodge
  the Qt/GC shutdown segfault.
- Non-blocking write path: a dedicated writer that cannot stall the acquisition loop, with explicit
  gap markers on drop (O4). `squid/logging.py` already provides `add_file_handler`,
  `remove_handler`, and a `BufferingHandler` to build on.
- Secret redaction on write (O3).
- Correlation identifiers — experiment ID at minimum — attached to every record. The recon names the
  absence of any correlation identifier as "the single largest gap and what blocks reconstruction".
- Fluidics wired to a real logger (D4), plus telemetry capture per O2, including the `cmd_uid` that
  already exists on the wire but currently reaches only a CSV that is never written.
- The ~9 modules using `logging.getLogger(__name__)` on the unconfigured Python root repointed at
  `squid.logging` — one line each, and it makes the whole `control/models/` config-validation layer
  visible.
- The worker-log path defect fixed (D2).
- Characterisation tests pinning the log strings `analyze_acquisition_logs.py` depends on (D3).
- Declarative configuration for what is captured and at what level. **Corrected 2026-08-04 (C-2):**
  this scope originally claimed **zero** log-related config keys. That is wrong. `[GENERAL]
  enable_memory_profiling` is read at `control/_def.py:1479-1485`, gates every `[MEM]` log line, and
  has a GUI checkbox at `control/widgets.py:1545-1547` — so exactly one existing key already changes
  what the log contains. Treat it as the single existing precedent to follow rather than designing
  greenfield. Otherwise the knobs are two environment variables and `--verbose`, and
  `ENABLE_PER_ACQUISITION_LOG` remains a hardcoded constant.

**Deferred (explicitly a follow-up feature):**

- The remaining bypasses: MCP server (zero logging of any kind), TCP control server (dispatches
  received commands unlogged), `run_acquisition.py` (55 `print()` calls, no logger), Xeryon stage
  driver, the vendored Tecan `XCaliburD` logger, `uvicorn` defaults, the Windows `pythonw.exe`
  discard, watchdog file sink and crash hooks, `JobRunner`'s separate process file,
  `traceback.print_exc` sites, processing/upload queue threads.
- Log shipping, metrics export, or any remote sink.
- Retention policy beyond what the acquisition folder's own lifecycle implies.
- Rewriting `analyze_acquisition_logs.py` to consume structured records instead of regex-scraping.
- Removing the remaining 238 `print()` calls in `control/` wholesale.

## Cross-cutting rules

- **Logging never breaks an acquisition.** No new failure mode may stall, slow materially, or abort
  a run. This outranks completeness of capture, every time (O4, product principle 7).
- **No behaviour change to the instrument.** This feature observes; it does not alter motion,
  illumination, timing, or acquisition results.
- **Existing `acquisition.log` message text is frozen** for the duration of this feature (D3).
- **Everything must work headless.** No capture path may depend on a GUI object, a Qt signal, or an
  operator being present (product principle 4).
- **Simulation-testable.** Every new capture path needs a hardware-free test using the existing
  simulation classes, or it cannot be verified in CI.
- **`squid/acquisition_state.py` and `acquisition_watchdog/` stay stdlib-only.** They are the one
  clean boundary in the tree; this feature may write breadcrumbs they can read, but must not import
  `control` into them.
- **No new `squid/` → `control/` imports** (structure.md rule 1).
- **Volume is accepted, unbounded growth is not.** Full-rate continuous telemetry is expected; the
  design must state the per-hour footprint so an operator can size storage.

## Sources consulted

- `.specs/features/fluidics-logging-architecture/recon/summary.md` — the reader's summary of the
  system-logging and fluidics-observability maps; source of the 15-bypass table, the telemetry frame
  description, and the remediation ranking.
- `.specs/features/fluidics-logging-architecture/recon/map-05-system-logging.md` (676 lines) and
  `map-06-fluidics-observability.md` (298 lines) — the underlying anchored maps.
- `.specs/steering/product.md` (principles 1, 2, 4, 5, 7), `tech.md`, `structure.md`.
- `software/squid/logging.py` — existing API: `add_file_handler`, `remove_handler`,
  `get_current_log_file_path`, `BufferingHandler`, crash-handler registration.
- `software/control/core/multi_point_controller.py:341` — acquisition directory construction.
- `software/tools/analyze_acquisition_logs.py` — the existing regex-coupled consumer.
- `.github/scripts/sdd-secret-scan.py` — the 13 secret pattern families reused for redaction (O3).
