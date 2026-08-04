# Tech Stack and Conventions

## Stack

**Software** (`software/`) — Python 3, targeting the Ubuntu 22.04 system interpreter (3.10). CI runs `ubuntu-22.04`.
Windows is supported but less tested. Note: `black.yml` installs Python 3.13 *for black only*; the application code does
not require 3.13.

- **GUI**: Qt via the **`qtpy`** abstraction layer, backed by **PyQt5** (apt `python3-pyqt5`), plus `pyqtgraph`.
  Always import Qt through `qtpy`, never `PyQt5` directly. Mixed bindings are a real failure mode — the GUI test pins
  `QT_API=pyqt5` because pytest-qt would otherwise select PySide6 for `qtbot` while app code uses PyQt5, producing a
  `QObject` double-init error.
- **Imaging/analysis**: `numpy<2` (**hard pin**), `opencv-python-headless`, `scikit-image`, `scipy`, `tifffile`,
  `ome_zarr`, `aicsimageio`, `dask_image`, `basicpy`, `napari==0.5.4`, `ndv`.
- **Validation**: `pydantic` (config models), `pydantic_xml`.
- **Hardware I/O**: `pyserial`, `pyvisa`, `hidapi`, `modbus_rtu` (in-tree), `crc==1.3.0`. `pipython` is optional
  (only for `USE_PI_FOCUS_STAGE`) and its install failure is tolerated by the setup script.
- **Other**: `filelock`, `psutil`, `gitpython`, `matplotlib`, `imageio`, `mcp` (Claude/MCP server integration).

**Firmware** (`firmware/`) — C++ via **PlatformIO**. Two targets: `controller` on **Teensy 4.1** (`pio run -e teensy41`)
and `joystick` on **Teensy LC** (`pio run -e teensyLC`). Unit tests run on the `native` environment.

## Code Conventions

- **Formatting**: `black`, **line-length 120**, configured in `software/pyproject.toml`. This is the *only* enforced
  style gate — there is no flake8, ruff, mypy, or import-order tool, and **no static type checking**. Type hints are
  encouraged and widely used, but unverified.
- **Vendored SDKs are excluded from black** and must stay untouched-by-formatting: `drivers and libraries/`,
  `control/gxipy/`, `control/RCM_API.py`, `control/TUCam.py`, `control/dcam.py`, `control/dcamapi4.py`,
  `control/toupcam.py`, `control/toupcam_exceptions.py`, `control/ndviewer_light/`. Do not reformat these; do not adopt
  their style in Arc code.
- **Logging**: always `log = squid.logging.get_logger(__name__)` at module level. `print()` in application code is a
  defect (238 remain in `control/` excluding the vendored SDKs; 294 counting them — do not add more, and remove them
  opportunistically). The logger provides
  millisecond timestamps and native thread IDs; per Arc principle 2, prefer a structured log line over a comment.
- **Config access**: do not add `from control._def import *`. Import named symbols, or better, take configuration as an
  explicit constructor argument. New code must not read instrument *state* from `_def`.
- **Commit messages**: Conventional Commits with a scope, as inherited — `fix(camera):`, `feat(turret):`,
  `refactor(camera):`, `perf(xlight):`, `chore:`. Keep the scope specific; `bug fix` is not acceptable (see the
  fluidics history for the counter-example).

## Testing

- **Framework**: `pytest`, with `pytest-qt` and `pytest-xvfb`. Run from `software/`: `python3 -m pytest`.
- **Layout**: `tests/` mirrors the package tree — `tests/squid/`, `tests/control/`, `tests/control/core/`,
  `tests/control/models/`, `tests/acquisition_watchdog/`.
- **The GUI test must run in its own process.** `tests/control/test_HighContentScreeningGui.py` leaves Qt/thread state
  behind that deterministically segfaults later Qt tests. CI runs it as a separate invocation; do the same locally:

  ```bash
  python3 -m pytest --ignore=tests/control/test_HighContentScreeningGui.py
  QT_API=pyqt5 PYTEST_QT_API=pyqt5 python3 -m pytest tests/control/test_HighContentScreeningGui.py
  ```

- **`SQUID_PYTEST_HARD_EXIT=1`** makes pytest hard-exit after the session, preserving its real status. It works around a
  segfault during interpreter shutdown (Qt C++ destructor order vs Python GC) — the same crash `main_hcs.py` avoids with
  `os._exit()`. Real failures still fail the run.
- **Close what you construct.** `tests/conftest.py` force-closes leaked `Microscope`, `MultiPointController`, and
  `Microcontroller` instances, because leaked objects keep daemon threads (camera streaming, laser-engine tick, Slack
  notifier) and `JobRunner` child processes alive — a proven cause of CI segfaults both mid-suite and at shutdown.
  Prefer a fixture that closes deterministically over relying on that safety net.
- **Simulation is the test substrate.** Hardware-free paths exist and must be preserved: `control/firmware_sim_serial.py`,
  simulated cameras, `FluidControllerSimulation`, `SyringePumpSimulation`, `TCMControllerSimulation`. Every new hardware
  abstraction needs a simulation implementation — otherwise it is untestable in CI by construction.
- **Test setup requires config files** that are gitignored. CI copies
  `configurations/configuration_Squid+.ini` to the `software/` root and
  `machine_configs/illumination_channel_config.yaml.example` → `.yaml`. Other `machine_configs` templates are
  *deliberately not* copied, to avoid activating optional hardware paths (confocal, multi-camera).

## Dependencies

**There is no `requirements.txt`, no lockfile, and no dependency manifest.** Dependencies are bare `pip3 install` lines
in `software/setup_22.04.sh`; `pyproject.toml` contains only black config. Two consequences to respect:

1. Environments are not reproducible. Two Arc machines set up months apart may differ. Per product principle 5 (run
   provenance), capturing the resolved environment in run records is on the roadmap.
2. To add a dependency, edit `setup_22.04.sh`. Pin anything version-sensitive, and honor the existing pins — `numpy<2`
   and `napari==0.5.4` in particular are load-bearing.

Vendored/optional hardware SDKs (FLIR Spinnaker, Hamamatsu DCAM, ToupTek, Tucsen, Andor, Photometrics) install
separately; see `software/README.md`. They are **not** available in CI, so code touching them must degrade to
simulation.

**Submodules.** Both were uninitialized when this fork was first inspected — a fresh clone still gets nothing until you
run `git submodule update --init --recursive`. `software/fluidics_v2` has since been initialized in the local working
tree (checked out at `79c29140`, tag `firmware-v0.1~23`) so it could be inspected; `software/control/ndviewer_light`
(Cephla-Lab/ndviewer_light) remains uninitialized and stays a submodule.
`software/fluidics_v2` is **still a submodule as of this writing** — the decision to plain-vendor it in-tree (single
commit, no upstream history) is made, but lands with the first feature. See below.

## Fluidics — the priority pain point

Fluidics gates MERFISH and spatial-omics runs: exactly the long, unattended acquisitions that product principle 1 is
about. It is the least-owned code in the stack and the **first area Arc works on**. Decision: **plain-vendor it in-tree
as a single commit** (no upstream history), after which it is Arc-owned and maintained like the rest of `software/`.
Recorded state as found (2026-07-29):

- Referenced as a submodule to **`Alpaca233/fluidics_v2`** — a *personal* repository, not the Cephla-Lab org. Last
  upstream commit **2025-03-31**. 4,216 LOC across 25 files.
- **Was not initialized**, so `software/fluidics_v2/` was empty and `control/fluidics.py` could not import at all.
- Reached via `sys.path.append("fluidics_v2/software")` in `control/fluidics.py` — a **relative** path, so imports only
  resolve when the process CWD is `software/`.
- Ships its **own** `fluidics/control/_def.py` global-config module: a second instance of the anti-pattern in
  product principle 3.
- **Excluded from black**, and has **zero tests** — nothing under `tests/` matches `*fluidic*`, despite fluidics being
  wired into `control/core/multi_point_worker.py`, `control/workflow_runner.py`, `control/microscope.py`, and
  `control/gui_hcs.py`.
- Hardware covered: Tecan Cavro syringe pump, selector valve system, disc pump, TCM temperature controller.

Conventions that follow: once vendored, fluidics is **removed from the black exclusion list** and formatted like the
rest of `software/`; the `sys.path` hack is replaced by a real package import; and no fluidics change ships without
tests against the simulation classes.

## Build and Run

```bash
# Setup (Ubuntu 22.04) — installs apt + pip deps, drivers, udev rules
cd software && ./setup_22.04.sh && ./setup_cuda_22.04.sh     # reboot afterward

# Run the GUI
cd software && python3 main_hcs.py

# Format (the only style gate)
black --config software/pyproject.toml software/

# Test — note the two-invocation split
cd software && python3 -m pytest --ignore=tests/control/test_HighContentScreeningGui.py

# Firmware
cd firmware/controller && pio run -e teensy41 && pio test -e native
cd firmware/joystick   && pio run -e teensyLC
```

Optional `pre-commit` runs black over `^software/`. Enable with `pre-commit install`.

Headless/automated operation: a TCP control server (`control/microscope_control_server.py`), a scripted acquisition
path (`docs/automation.md`), and an MCP server (`mcp_microscope_server.py`, `docs/mcp_integration.md`). These are the
seams Arc automation engineers depend on — see also `docs/workflow-runner.md`, `docs/configuration-system.md`,
`docs/slack_notifications.md`.

## CI Gates

`main.yml` (install + full pytest, `ubuntu-22.04`), `black.yml` (format check), `firmware.yml` (PlatformIO build + native
tests, path-filtered to `firmware/**`). The SDD gates `sdd-build-test-lint`, `sdd-secret-scan`, and `sdd-review-gate` are
retargeted to `master`, this repo's protected branch. `sdd-build-test-lint` looks for `scripts/ci.sh`, which does not
exist yet — until it does, that gate is a passing placeholder and `main.yml` is the real test gate.
