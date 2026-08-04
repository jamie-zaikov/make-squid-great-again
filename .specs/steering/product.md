# Product Context

## Product Overview

**make-squid-great-again** is Arc Institute's fork of [Cephla-Lab/Squid](https://github.com/Cephla-Lab/Squid) — the
firmware and control software for the Squid microscope. Arc runs Squid microscopes for high-content screening, optical
pooled screens, spatial omics, and organoid imaging. This fork exists to make those instruments *trustworthy for
unattended, automated operation*, which upstream Squid was not built for.

Two failures drove the fork:

1. **Long acquisitions fail silently.** An overnight run dies or stalls, and nobody learns until morning — and the logs
   don't explain what happened. There is no durable, externally-readable answer to "is the run alive, and if it stopped,
   why?"
2. **The code is unsafe to change and hard to debug.** Instrument state is spread across ~330 mutable module-level
   globals in `control/_def.py` (star-imported by 26 modules) and ~76 Qt signals across `control/core/core.py` and a
   17k-line `control/widgets.py`. Every fix risks an unrelated regression, and reproducing a field bug from logs is
   guesswork.

So the product is not "Squid plus features." It is **Squid with a real state model and real observability**: one
authoritative, inspectable representation of instrument and acquisition state, and logging good enough to reconstruct a
failed run after the fact without the operator present. Imaging capability, hardware support, and the acquisition science
come from upstream and are preserved; what Arc adds is the layer that makes them dependable.

This is a **hard fork**. Arc owns the codebase and pulls upstream changes by deliberate cherry-pick only. That buys full
freedom to restructure the global-state and logging seams — and means Arc also owns all regression risk and forfeits
upstream's ongoing camera/hardware support as a free ride.

The fork starts at upstream parity: last inherited upstream commit `30a193e` (upstream PR #604), 2026-07-29. There is no
`upstream` remote configured yet.

## Users

Three groups, with different failure modes. All three are in scope.

**Arc automation engineers** — integrate Squid as one step inside larger scheduled lab workflows alongside liquid
handlers and other instruments. They need Squid drivable and observable without a human at the GUI: a stable programmatic
control surface, machine-readable run status an external scheduler can poll, and deterministic, queryable state. Their
failure mode is an instrument that can only be trusted when someone is watching it.

**Arc software developers** — maintain this fork. Under a hard fork they carry the full regression burden, so they need
to change code without fear: explicit module boundaries, no global mutable state, state owned in one place, and test
coverage over the paths that matter. Their failure mode is a correct-looking fix that breaks an unrelated subsystem.

**Arc bench scientists** — run acquisitions through the GUI and own the resulting data. They need runs that don't fail
silently, errors stated in terms they can act on, and the ability to recover a run rather than restart it. Their failure
mode is discovering at 8am that a 12-hour plate run stopped at hour two, with no usable explanation.

These interests mostly align — durable state serves all three. Where they conflict, **the scientist's data integrity and
the instrument's physical safety win**, ahead of both automation convenience and code cleanliness.

## Key Principles

1. **A run either finishes or says why it stopped.** Silent death is the top-priority defect class. Every acquisition
   maintains durable, externally-readable run state with liveness (heartbeat) and a terminal reason. Building on
   `squid/acquisition_state.py` and `acquisition_watchdog`, extended rather than replaced.

2. **Observability is a product feature, not debug scaffolding.** Structured logging via `squid/logging.py` is the only
   channel; `print()` is a defect (238 remain in `control/`, excluding vendored SDKs). The standard to meet: a failed
   overnight run must be
   diagnosable from its logs and run record alone, with no operator recollection and no live reproduction.

3. **State has exactly one owner, and configuration is not state.** New code does not read or mutate instrument state
   through `control/_def.py` star imports. Ownership is explicit, mutation paths are few and named, and reads are
   traceable. Reducing global mutable state is the through-line of this fork.

4. **The GUI is a client, not the source of truth.** Anything the GUI can do must be expressible without it. Behavior
   must never live only in a widget — that is what makes Squid undrivable by a scheduler and untestable by developers.

5. **A run record identifies what produced the data.** Which instrument, which machine config, which code revision.
   Provenance is captured at run time, not reconstructed later.

6. **Arc owns the regression risk, so changes ship with tests.** A hard fork has no upstream safety net. Refactors of
   state or logging seams are accompanied by tests that would have caught the regression they risk.

7. **Never break the bench for the sake of the codebase.** Scientist-visible behavior changes are explicit product
   decisions, never side effects of a refactor. Hardware safety and data integrity outrank architectural purity, every
   time.

8. **Upstream divergence is deliberate and recorded.** Cherry-picks from Cephla are identified and traceable. Diverging
   from upstream is allowed and expected — diverging *by accident* is not.

## Non-Goals

- **Not a rewrite.** Upstream's camera drivers, firmware protocol, and acquisition science are assets, not debt.
- **Not upstream contribution.** Changes are not shaped to be upstreamable; that freedom is the point of the hard fork.
- **Not new imaging modalities or hardware support**, unless Arc's own instruments need them.
- **Not a UI redesign.** GUI changes serve state and error legibility, not aesthetics.
