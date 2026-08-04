# Codebase Structure

## Directory Layout

```
firmware/
├── controller/            Teensy 4.1 — motion, illumination, triggering (PlatformIO)
├── joystick/              Teensy LC
└── legacy/

software/
├── main_hcs.py            GUI entrypoint (exits via os._exit() to dodge a Qt/GC shutdown segfault)
├── mcp_microscope_server.py   MCP server entrypoint
├── pyproject.toml         black config only — NOT a package manifest
├── setup_22.04.sh         the de facto dependency manifest
│
├── squid/                 INTENDED hardware-abstraction + infrastructure layer
│   ├── abc.py             AbstractCamera, AbstractStage, LightSource,
│   │                      AbstractFilterWheelController, Pos, CameraFrame
│   ├── logging.py         get_logger() — the one logging channel
│   ├── acquisition_state.py   durable on-disk run breadcrumbs (the clean boundary)
│   ├── config.py, exceptions.py, slack.py
│   ├── camera/            settings_cache, utils (backend selection)
│   ├── stage/             cephla, pi, prior, utils
│   └── filter_wheel_controller/   cephla, optospin, zaber, utils
│
├── control/               application layer — GUI, acquisition engine, drivers
│   ├── _def.py            ~330 mutable module-level globals; config AND state
│   ├── widgets.py         17k lines — the GUI monolith
│   ├── gui_hcs.py         main window assembly (3k lines)
│   ├── microscope.py      hardware composition root
│   ├── microcontroller.py firmware serial protocol
│   ├── core/              the acquisition engine (see below)
│   ├── camera_*.py        per-vendor camera backends
│   ├── fluidics.py        shim over the fluidics package (sys.path hack)
│   ├── microscope_control_server.py, workflow_runner.py
│   ├── gxipy/, toupcam.py, dcam*.py, TUCam.py, RCM_API.py   vendored SDKs (black-excluded)
│   └── ndviewer_light/    submodule (Cephla-Lab)
│
├── control/core/          acquisition engine
│   ├── multi_point_controller.py / multi_point_worker.py   the acquisition loop
│   ├── live_controller.py, stream_handler.py, backpressure.py
│   ├── auto_focus_controller.py / auto_focus_worker.py / laser_auto_focus_controller.py
│   ├── scan_coordinates.py, objective_store.py, contrast_manager.py
│   ├── zarr_writer.py, utils_ome_tiff_writer.py, job_processing.py
│   └── config/repository.py   pydantic/YAML config repository
│
├── fluidics_v2/           STILL A SUBMODULE (Alpaca233) — to be plain-vendored in-tree, Arc-owned
├── acquisition_watchdog/  SEPARATE PROCESS — reads run breadcrumbs, alerts (systemd/windows)
├── machine_configs/       per-machine hardware YAML (gitignored; .example templates tracked)
├── configurations/        per-scope .ini profiles
├── tests/                 mirrors the package tree
└── docs/                  automation, configuration-system, mcp, workflow-runner, zarr-v3, slack
```

## Key Patterns

- **Controller / worker split.** Long operations run on a worker (`multi_point_worker`, `auto_focus_worker`) driven by a
  controller, communicating over Qt signals. This is why state is hard to reason about: ownership crosses thread
  boundaries via signal side effects rather than an explicit state object.
- **Abstract hardware base classes.** `squid/abc.py` defines the contracts; per-vendor implementations live in
  `squid/stage/`, `squid/filter_wheel_controller/`, and `control/camera_*.py`, selected at runtime by `utils.py`
  factories reading config. Every abstraction has a simulation implementation — preserve that.
- **Pydantic + YAML config repository.** `control/core/config/repository.py` with schema `version` fields, splitting
  machine configs (what hardware exists) from user profiles (preferences), merged general → per-objective. This is the
  healthiest subsystem in the tree and the pattern to imitate.
- **Durable run breadcrumbs.** `squid/acquisition_state.py` writes atomically (`mkstemp` → `fsync` → `os.replace`) to a
  platformdirs state dir, overridable via `SQUID_WATCHDOG_STATE_DIR`. A separate process reads it.
- **Legacy global config.** `control/_def.py` populated from `.ini` at import, then read (and mutated) everywhere. The
  pattern Arc is retiring.

## Module Boundaries

### The one boundary that actually holds

`squid/acquisition_state.py` ⟷ `acquisition_watchdog/`. The writer is a stdlib-only leaf that **must not import
anything from `control`**, communicating with a separate reader process through an atomically-written JSON file. It is
process-isolated, dependency-light, and independently testable — which is exactly why the watchdog can still report when
the main application has wedged. **This is the reference model for new state work.** Preserve its leaf status absolutely.

### The boundary that does not hold

`squid/` is documented as the lower layer but **is not a leaf**: it imports from `control/` in **20 places**, while
`control/` imports from `squid/` **101 times**. The cycle is bidirectional, so the two packages are effectively one
module:

- `squid/abc.py` → `control.utils`
- `squid/config.py` → `control._def`, `control.utils`
- `squid/stage/cephla.py`, `squid/stage/utils.py` → `control.microcontroller`, `control._def`, `control.utils`
- `squid/filter_wheel_controller/cephla.py` → **`from control._def import *`** and `control.microcontroller`
- `squid/camera/utils.py` → nine `control.camera_*` backends (function-local imports, so at least lazy)

Do not read `squid/` as a dependency-free layer; it is not one yet.

### Rules for new code

1. **No new `squid/` → `control/` imports.** Reducing the existing 20 is in scope; adding to them is not. When `squid/`
   needs a value from `control/`, pass it in as an argument.
2. **No new `from control._def import *`.** Import named symbols, or take config explicitly. New code must never read
   instrument *state* from `_def`.
3. **`acquisition_watchdog/` and `squid/acquisition_state.py` stay stdlib-only.** No `control` imports, ever. Their
   value is that they survive the application failing.
4. **Behavior does not live in a widget.** `control/widgets.py` (17k lines) and `gui_hcs.py` must not be the only place
   a capability exists — that is what makes Squid undrivable by a scheduler and untestable. New logic goes in
   `control/core/` or `squid/`, with the widget as a thin client (product principle 4).
5. **Vendored SDKs are read-only.** Do not reformat or refactor `gxipy/`, `toupcam.py`, `dcam*.py`, `TUCam.py`,
   `RCM_API.py`. Wrap them behind a `squid/abc.py` contract instead.
6. **Every hardware abstraction needs a simulation implementation**, or it cannot be tested in CI.

### Fluidics — the boundary to build

Fluidics is currently the worst-bounded subsystem, and the priority area:

- `control/fluidics.py` reaches its dependency by mutating `sys.path` (`sys.path.append("fluidics_v2/software")`), a
  **relative** path that only resolves when CWD is `software/`. Replace with a real package import.
- The `fluidics` package carries its **own `fluidics/control/_def.py`** globals module — the anti-pattern, duplicated.
- Fluidics reaches into the acquisition engine through `control/core/multi_point_worker.py`,
  `control/core/multi_point_controller.py`, `control/core/multi_point_utils.py`, `control/workflow_runner.py`,
  `control/microscope.py`, `control/widgets_workflow.py`, and `control/gui_hcs.py` — broad coupling with **no tests**.
- It has no abstract contract. Target: a `squid/abc.py`-style interface (pump, valve, disc pump, temperature
  controller) with the existing `*Simulation` classes as the CI-testable implementation, and fluidics run/step state
  recorded in the same durable breadcrumbs the watchdog already reads.
