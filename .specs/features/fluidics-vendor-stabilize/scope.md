# Scope: fluidics-vendor-stabilize

<!-- Owned by main session during pre-orchestrator scoping. Read by orchestrator and passed to all specialists. Fill in during scoping; lock before invoking the orchestrator. -->

## One-line description

Bring the `fluidics_v2` dependency in-tree as Arc-owned code and make it reliably importable and formatted — groundwork
only, with no behavior change and no new abstraction.

## Open questions resolved

- **O1**: How does the Arc fork relate to upstream Cephla-Lab/Squid? → **Hard fork, cherry-pick only.** Arc owns the
  codebase; upstream changes are pulled selectively by hand. (source: scoping conversation 2026-07-29)
- **O2**: Who does the fork optimize for? → **All three**: Arc automation engineers, Arc software developers, Arc bench
  scientists. Tiebreak when they conflict: scientist data integrity and hardware safety win. (source: same)
- **O3**: What pain drove the fork? → **Overnight runs fail silently**, and **the code is unsafe to change / hard to
  debug**. (source: same)
- **O4**: How is `fluidics_v2` brought in-tree? → **Plain vendor, single commit.** Copy files in, delete the submodule,
  no upstream git history. Simplest ownership model; accepts loss of `git blame` on 4,216 LOC. (source: same)
- **O5**: What is in this first feature? → **Vendor and stabilize only.** No behavior change, no new abstraction —
  pure groundwork. (source: same)
- **O6**: Which branch is the base? → `master` (this repo's default and protected branch). The `/sdd-feature` skill and
  the SDD CI templates both assume `main`, which does not exist here.

## Discrepancies reconciled

- **D1**: SDD templates and the `/sdd-feature` skill assume a `main` branch; this repo's default/protected branch is
  `master`. → The three `sdd-*.yml` workflows were retargeted to `master` at init; this feature branches from `master`.
- **D2**: `squid/` is documented as a stdlib-ish lower layer that must not depend on `control/`, but it imports from
  `control/` in 20 places (including `from control._def import *` in
  `squid/filter_wheel_controller/cephla.py`), while `control/` imports `squid/` 101 times. → Recorded as actual state in
  `structure.md`. **Not fixed by this feature**; the rule going forward is "no new `squid/` → `control/` imports."
- **D3**: `control/fluidics.py` obtains its dependency via `sys.path.append("fluidics_v2/software")` — a **relative**
  path that only resolves when the process CWD is `software/`. → In scope to fix here; replace with an import that works
  regardless of CWD.
- **D4**: The submodule was registered in `.gitmodules` but **never initialized**, so `software/fluidics_v2/` was an
  empty directory and `control/fluidics.py` could not import at all. → Submodule was fetched during scoping at commit
  `79c2914` to establish what is being vendored.

## Scope boundaries

**In v1:**

- Remove the `software/fluidics_v2` submodule (`.gitmodules` entry + gitlink) and commit its 4,216 LOC / 25 files
  directly into `software/fluidics_v2/`.
- Record vendoring provenance in-tree: source repo URL, commit SHA `79c2914`, upstream date 2025-03-31.
- Remove `^/fluidics_v2/` from the black `extend-exclude` list in `software/pyproject.toml` and format the vendored tree
  with the project's black config (line-length 120).
- Replace the relative `sys.path.append` in `control/fluidics.py` so fluidics imports resolve from any working
  directory.
- Verify fluidics is importable in CI with no hardware attached, via the existing `FluidControllerSimulation`,
  `SyringePumpSimulation`, and `TCMControllerSimulation`.
- Tests limited to import/construction smoke coverage — enough to prove the vendored package loads and simulates.

**Deferred:**

- An abstract fluidics contract (pump / selector valve / disc pump / temperature controller) in the `squid/abc.py` style
  — next feature.
- Fluidics run/step state written into `squid/acquisition_state.py` breadcrumbs for the existing watchdog to read — the
  feature that actually addresses "overnight MERFISH runs fail silently."
- Retiring the fluidics package's own `fluidics/control/_def.py` globals module.
- Meaningful behavioral test coverage of fluidics operations (MERFISH, open-chamber, experiment worker).
- Reducing the 20 `squid/` → `control/` imports.

## Cross-cutting rules

- **No behavior change.** This feature is groundwork. Bugs found in the vendored code are written up in `spec-memory/`,
  not fixed here.
- **Formatting is the only permitted edit to vendored logic.** Black reformatting is expected; logic changes are not.
- **Provenance must survive the loss of git history.** Because this is a plain vendor, the source repo, commit SHA, and
  date are recorded in-tree (product principle 8: divergence is deliberate and recorded).
- **Must import and simulate in CI with no hardware.** CI has no vendor SDKs and no instruments attached.
- **Do not touch other black-excluded vendored SDKs** (`gxipy/`, `toupcam.py`, `dcam*.py`, `TUCam.py`, `RCM_API.py`,
  `ndviewer_light/`). Only `fluidics_v2` leaves the exclusion list.
- **`squid/acquisition_state.py` and `acquisition_watchdog/` stay stdlib-only.** Untouched by this feature.

## Sources consulted

- `.specs/steering/product.md`, `.specs/steering/tech.md`, `.specs/steering/structure.md` (all authored 2026-07-29)
- Repo inspection this session: `.gitmodules`, `software/pyproject.toml`, `.pre-commit-config.yaml`,
  `.github/workflows/{main,black,firmware}.yml`, `software/tests/conftest.py`
- `software/control/fluidics.py` (322 lines — the shim and its `sys.path` hack)
- `fluidics_v2` upstream tree and git log at `79c2914` (Alpaca233/fluidics_v2, last commit 2025-03-31)
- Grep evidence: 26 files star-importing `control/_def.py`; 239 `print()` calls in `control/`; zero files under `tests/`
  matching `*fluidic*`
