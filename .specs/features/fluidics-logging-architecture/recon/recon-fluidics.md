# Recon: fluidics control in the Squid repo

Reconnaissance for the `fluidics-logging-architecture` feature. Read-only; no files
outside this report were modified, and no network command (`git submodule update`,
`git fetch`) was run.

Path conventions used throughout:

- `software/...` — the parent Squid repo (this checkout).
- `fluidics/...` — the separately-checked-out **Squid-Fluidics** repo at the root of
  this working tree, currently on branch `feat/fluidics-rest-api`. Referred to below
  as **SF@HEAD**.
- `fluidics_v2@79c2914` — the tree the `software/fluidics_v2` submodule *points at*.
  Paths are relative to the submodule root (so on disk they would be
  `software/fluidics_v2/software/fluidics/...`).

### Note on method (corrects a premise in the tasking)

`software/fluidics_v2/` is indeed an empty, uninitialized submodule on disk. But the
pinned code was still recoverable **without any network access**: git is
content-addressed, and commit `79c29140980b1232a0f04fd6915d05c3d5557f84` is present as
an object in the sibling `fluidics/` clone (verified: `git cat-file -t` → `commit`;
`git merge-base --is-ancestor 79c2914 main` → true). I extracted it read-only with
`git archive 79c2914 | tar -x -C /tmp/fv2pin` and read it there. So claims about the
pinned generation below are **verified against actual source**, not inferred. The
scratch dir `/tmp/fv2pin/` is outside the repo and disposable.

---

## 1. Relationship between the two trees — and does SF@HEAD satisfy Squid's imports?

### 1.1 Lineage: Squid-Fluidics is the successor of fluidics_v2, same history

| | `fluidics/` (SF@HEAD) | `software/fluidics_v2` (pin) |
|---|---|---|
| Status in Squid | untracked, own nested `.git` | submodule gitlink, **never initialized** |
| Remote | `github.com/Cephla-Lab/Squid-Fluidics.git` | `github.com/Alpaca233/fluidics_v2.git` (`.gitmodules:1-3`) |
| Tip | `25ce11b` **2026-05-13** `fix(temperature): write TCSW (not TCOE) for output enable (#7)` | `79c2914` **2025-03-31** `check abort before executing` |
| Files on disk | 107 | 0 |

`79c2914` **is an ancestor of `fluidics/main`** (verified via `git merge-base
--is-ancestor`). History is therefore continuous across the remote rename: Squid-Fluidics
is the **successor / renamed repo**, not a fork or a vendored copy. `fluidics/main` is
~60 commits ahead of the pin; the pin is **~13.5 months stale**.

**SF@HEAD is current.** The submodule pin is the stale one.

One structural difference worth recording: **the pinned tree contains no firmware at
all.** `fluidics_v2@79c2914` is 26 files / 4228 lines, software-only. `firmware/` traces
to a separate root commit (`30fe9eb` "initial commit - wip") that is *not* an ancestor of
the pin, merged in later by `329abb9 "Merge controller_teensy41 firmware from
fluidics_v2_firmware_software"`. So the Teensy firmware only exists in SF@HEAD.

Also note the working tree of `fluidics/` is dirty: `software/server.py` (404 L, a
FastAPI REST API) is **untracked**, and `.specs/features/fluidics-rest-api/.spec-state.json`
reports `phase: "requirements"` with `confirmed.requirements: false` — implementation has
run ahead of its own SDD gate.

### 1.2 Do the imports resolve? — YES at import time

`software/control/fluidics.py:6-16`:

```python
sys.path.append("fluidics_v2/software")
from fluidics.control.controller import FluidControllerSimulation, FluidController
from fluidics.control.syringe_pump import SyringePumpSimulation, SyringePump
from fluidics.control.selector_valve import SelectorValveSystem
from fluidics.control.disc_pump import DiscPump
from fluidics.control.temperature_controller import TCMControllerSimulation, TCMController
from fluidics.merfish_operations import MERFISHOperations
from fluidics.open_chamber_operations import OpenChamberOperations
from fluidics.experiment_worker import ExperimentWorker
from fluidics.control._def import CMD_SET
```

Every module and every name exists in SF@HEAD:

| Import | SF@HEAD location |
|---|---|
| `FluidController` / `FluidControllerSimulation` | `fluidics/software/fluidics/control/controller.py:153` / `:743` |
| `SyringePump` / `SyringePumpSimulation` | `fluidics/software/fluidics/control/syringe_pump.py:5` / `:169` |
| `SelectorValveSystem` | `fluidics/software/fluidics/control/selector_valve.py:32` |
| `DiscPump` | `fluidics/software/fluidics/control/disc_pump.py:4` |
| `TCMController` / `TCMControllerSimulation` | `fluidics/software/fluidics/control/temperature_controller.py:8` / `:140` |
| `MERFISHOperations` | `fluidics/software/fluidics/merfish_operations.py:6` |
| `OpenChamberOperations` | `fluidics/software/fluidics/open_chamber_operations.py:5` |
| `ExperimentWorker` | `fluidics/software/fluidics/experiment_worker.py:4` |
| `CMD_SET` | `fluidics/software/fluidics/control/_def.py:42` |

**Import-level compatibility: SATISFIED.** No module was renamed, split, or deleted.

### 1.3 …but the runtime contract is BROKEN in five independent places

`software/control/fluidics.py` was written against the **pinned** generation, which used
raw-`dict` config and `pandas.DataFrame` sequences. SF@HEAD migrated to pydantic config
objects and typed sequence dicts. The facade would import cleanly and then fail on first
use. Verified mismatches:

**(a) Config type — dict vs pydantic model.** The facade does raw `json.load` into a plain
dict (`software/control/fluidics.py:74`) and subscripts it
(`:78-81`, `:95-99`, `:117`). SF@HEAD's classes use attribute access on a
`FluidicsConfig`:
- `SelectorValve.__init__` → `self.config.reagent_selection.selector_valves`
  (`fluidics/software/fluidics/control/selector_valve.py:11`)
- `SelectorValveSystem.__init__` → `self.config.reagent_selection`
  (`selector_valve.py:38`)
- `MERFISHOperations.__init__` → `self.config.syringe_pump.extract_port`
  (`merfish_operations.py:12`)
- `OpenChamberOperations.__init__` → `self.config.syringe_pump`, `.samples.chamber_volume_ul`
  (`open_chamber_operations.py:14-22`)

A dict has no `.reagent_selection`, so `AttributeError` at
`software/control/fluidics.py:115` (`SelectorValveSystem(self.controller, self.config)`).

Note SF@HEAD ships the adapter that would fix this —
`fluidics/software/fluidics/control/config.py:162-183` `load_config()` auto-converts
legacy JSON to YAML v2.0 and returns a `FluidicsConfig` — but the facade **never calls
it**, doing its own `json.load` instead.

**(b) Sequence type — DataFrame vs `list[dict]`.** The facade passes a DataFrame
(`software/control/fluidics.py:274-278`, built at `:131`, `:206-218`). SF@HEAD's
`ExperimentWorker.run` does `for index, seq in enumerate(self.sequences)`
(`fluidics/software/fluidics/experiment_worker.py:65`). **`enumerate()` over a DataFrame
yields column *names*, not rows** — verified empirically: `list(enumerate(df))` →
`[(0, 'sequence_name'), (1, 'volume')]`. `seq.get('repeat', 1)` on a `str` then raises
`AttributeError`. The pinned worker used `self.sequences.iterrows()`
(`fluidics_v2@79c2914 software/fluidics/experiment_worker.py:72`).

**(c) Dispatch key — `sequence_name` vs `type`.** The facade's rows carry
`sequence_name` (`software/control/fluidics.py:140`, `:162`, `:207`) and it validates
names `"Imaging"`, `"Priming"`, `"Clean Up"`, `"Flow *"`
(`:156-174`). SF@HEAD dispatches on `sequence['type']` with snake_case discriminators
(`merfish_operations.py:17-34`, `open_chamber_operations.py:26-60`) → `KeyError: 'type'`.

**(d) The `"Imaging"` sentinel does not exist in SF@HEAD.** The facade *requires* exactly
one row named `Imaging` and uses its index to split pre/post-imaging slices
(`software/control/fluidics.py:146-153`, enforced `:168-174`). SF@HEAD's sequence union
(`fluidics/software/fluidics/sequences.py:65-78`) has no such type and
`extra="forbid"` is set (`:16`), so an `Imaging` entry cannot even be modelled. This is
the one mismatch that is **not** a mechanical fix — the pre/post-imaging split is a
Squid-side concept with no counterpart upstream. [INFERENCE] Any migration must
reintroduce it, either as a Squid-local sentinel outside the pydantic models or by
splitting the run into two API calls (which is what SF@HEAD's REST design assumes —
`fluidics/.specs/features/fluidics-rest-api/scope.md` describes n8n owning a
`stain → image → de-stain` loop).

**(e) `use_ports` is passed but unmodelled.** The facade injects a `use_ports` column
(`software/control/fluidics.py:216`, `:234`) which SF@HEAD reads via
`sequence.get('use_ports')` (`merfish_operations.py:30`). Because the pydantic models set
`extra="forbid"` (`sequences.py:16`), a `use_ports` key would be **rejected at
validation** if the sequence went through `load_sequences`. It survives only because the
facade bypasses validation entirely. Latent conflict.

**Mismatches that are NOT problems** (verified, for completeness):
`TCMController(serial_number)` — SF@HEAD signature `(sn, channels=2, ...)`
(`temperature_controller.py:16-17`) accepts the single positional arg used at
`software/control/fluidics.py:108`. `DiscPump(controller)` matches (`disc_pump.py:5`).
`MERFISHOperations(config, sp, sv)` matches the 4th param's default
(`merfish_operations.py:7`). `OpenChamberOperations(config, sp, sv, dp)` likewise
(`open_chamber_operations.py:6`). `controller.begin()`, `send_command(CMD_SET.CLEAR)`,
`syringe_pump.close(True)`, `worker.abort()` all still exist.

**(f) Pre-existing latent bug, unaffected by generation.**
`Fluidics.get_syringe_pump_volume()` returns `self.syringe_pump.volume_ul`
(`software/control/fluidics.py:127`), but `SyringePump` defines only `self.volume` — in
**both** generations (`fluidics_v2@79c2914 .../syringe_pump.py:28` and
`fluidics/software/fluidics/control/syringe_pump.py:28`; grep for `volume_ul` in the
class returns nothing). `AttributeError` if called. Nothing in `software/` calls it, so
it is dead rather than actively broken. Note `:180` correctly uses `.volume`.

### 1.4 Practical bottom line for #1

Repointing the submodule at Squid-Fluidics is **necessary but not sufficient**. Two
further pieces of work:

1. **The path.** `sys.path.append("fluidics_v2/software")`
   (`software/control/fluidics.py:6`) is relative to the *process CWD*, so it resolves
   only `software/fluidics_v2/software/`. It can never reach the root `fluidics/`
   checkout. [INFERENCE] Options: change the submodule URL and re-pin; or make the line
   absolute/configurable.
2. **Rewrite the facade** to call `config.load_config()` and
   `sequences.load_sequences()` instead of `json.load` + `pd.read_csv`, and to re-home
   the `Imaging` split. Items (a)–(e) above are the checklist.

Until then `import control.fluidics` raises `ModuleNotFoundError` on this checkout — the
`RUN_FLUIDICS` guard (default `False`, `software/control/_def.py:1262`) is the only thing
keeping the build green.

---

## 2. The control path (SF@HEAD — now the in-scope code)

All references in this section are to SF@HEAD unless marked otherwise.

### 2.1 Layout

```
fluidics/
├── firmware/                      Teensy 4.1, PlatformIO (src_dir = .)
│   ├── controller_teensy41.ino    1338 L — command dispatch + state machine + TX loop
│   ├── _defs.h                    pins, sensor counts, enums mirrored into Python
│   ├── RheoLink.{h,cpp}           IDEX rotary selector valves, I2C
│   ├── NXP33996.{h,cpp}           MC33996 16-output solenoid driver, SPI
│   ├── TTP.{h,cpp}                TTP disc pump, UART (Serial3, 115200)
│   ├── SLF3X.{h,cpp}              Sensirion SLF3S-0600F flow sensor, I2C
│   ├── SSCX.{h,cpp}               Honeywell SSCMRRV015PD2A3 pressure, SPI/I2C
│   ├── OPX350.{h,cpp}             TT OPB350 bubble/liquid detectors, GPIO
│   └── AutoPID.{h,cpp}            AutoPID + AutoBangBang
└── software/
    ├── fluidics/control/          driver layer (controller, selector_valve, disc_pump,
    │                              syringe_pump, temperature_controller, config, _def,
    │                              tecancavro/ vendored)
    ├── fluidics/sequences.py      pydantic discriminated-union models, YAML+CSV load
    ├── fluidics/sequence_utils.py shared set_temperature() helper
    ├── fluidics/experiment_worker.py  execution engine
    ├── fluidics/{merfish,open_chamber}_operations.py
    ├── gui.py (1125 L), run_sequences.py, server.py (untracked), list_controllers.py,
    │   convert_config.py
    └── tests/{unit,integration,hardware,fixtures}
```

### 2.2 Transport and packet format

COBS-framed serial at **2,000,000 baud** via PacketSerial on the firmware side.

- Connect: `controller.py:63-73` matches `serial.tools.list_ports.comports()` on
  `serial_number`, raises `IOError("No Controller Found")` on miss.
- Encode: `cobs.encode()` + `0x00` delimiter (`controller.py:85-90`); firmware
  `pSerial.begin(2000000)` at `controller_teensy41.ino:86`.
- Decode: `read_received_packet_nowait(discard_buffer=True)` (`controller.py:93-150`)
  reads to `0x00` then `cobs.decode`. With `discard_buffer=True` it **deliberately drains
  queued frames** to get the freshest one (`:108-115`).
- Sizes: `MCU_CMD_LENGTH = 15`, `MCU_MSG_LENGTH = 30` (`_def.py:3-4`). Commands are
  nominally 15 B but in practice **variable-length** — `send_command` appends only the
  bytes each command needs (`controller.py:344-728`), and each firmware handler asserts an
  exact `size` (e.g. `size != 5` for `SET_ROTARY_VALVE`, `controller_teensy41.ino:872`).
  Responses are a fixed 30 B (`FROM_MCU_MSG_LENGTH`, `_defs.h:2`).
- Command layout: `[UID_hi, UID_lo, cmd_id, ...big-endian params]`; UID incremented per
  command (`controller.py:349-350`), stamped by `add_uid_to_cmd` (`:202-206`), reset on
  `CLEAR` (`:356-357`).

**Model is streaming, not request/response.** The MCU transmits unsolicited every
`TX_INTERVAL_MS = 60` ms (`_defs.h:3`, loop at `controller_teensy41.ino:103-107`); the
host writes a command then polls the stream until the status byte leaves `IN_PROGRESS`
(`controller.py:192-200`).

The 30-byte frame is documented **three times identically** —
`controller_teensy41.ino:402-421`, `controller.py:217-238`, `fluidics/README.md:138-141`:

| Bytes | Field |
|---|---|
| 0–1 | command UID echo |
| 2 | command ID echo |
| 3 | command status (`COMMAND_STATUS`) |
| 4 | MCU internal program (`InternalState_t`) |
| 5 | bubble sensors (two nibbles) |
| 6–10 | selector valve positions ×5 |
| 11–12 | solenoid valve state D1–D16 |
| 13–14 | pump power (`uint16` fraction of `TTP_MAX_PWR`) |
| 15–22 | pressure sensors 1–4 (raw counts) |
| 23–24 | flow sensor 1 (`int16`, ÷10 = µL/min) |
| 25–26 | flow sensor 2 — **never populated** (`controller_teensy41.ino:490-491`) |
| 27 | seconds since command start |
| 28–29 | integrated volume (`int16` fraction of 5000 µL) |

Decoded into `self.recorded_data` at `controller.py:327-340`.

**Robustness gaps (relevant to the logging feature):**
- No checksum in either direction.
- The UID / command-echo mismatch check is **commented out** (`controller.py:311-324`),
  and its threshold constant `T_DIFF_COMPUTER_MCU_MISMATCH_FAULT_THRESHOLD_SECONDS`
  (`_def.py:7`) is orphaned. [INFERENCE] Combined with `discard_buffer=True`, a dropped
  command is silently invisible: the newest frame still carries the *previous* command's
  `COMPLETED_WITHOUT_ERRORS`, so `wait_for_completion()` returns immediately on stale
  success. This is the single highest-value thing to instrument.
- `wait_for_completion()` (`controller.py:192-200`) is an **untimed, unsleeping
  busy-loop**, and `get_mcu_status()` blocks forever in `while msg is None`
  (`:213-214`). A wedged MCU hangs the caller with no diagnostic.

### 2.3 Valve switching

**Rotary selector valves — IDEX RheoLink over I2C.** Up to 5 supported
(`SELECTORVALVE_MAX`), **2 compiled in** (`SELECTORVALVE_QTY`, `_defs.h:30-31`), addresses
`{0x0E, 0x10, 0x12, 0x00, 0x00}` (`_defs.h:32`).

Host path: `SelectorValveSystem.open_port(port_index)`
(`selector_valve.py:58-77`) linearizes a global port index across a daisy chain — each
valve contributes `number_of_ports - 1` usable ports, and the last port of each non-final
valve is the cascade link (`:66`). `SelectorValve.open()` (`:18-25`) is the primitive:
`SET_ROTARY_VALVE` → `wait_for_completion()` → **read back** `get_current_position()` and
`raise RuntimeError` on mismatch (`:23-24`). Init: `INITIALIZE_ROTARY, valve_id,
number_of_ports` (`:14`). Packing at `controller.py:533-553`.

Firmware: `SET_ROTARY_VALVE` handler `controller_teensy41.ino:868-901` validates
`size == 5`, `idx < SELECTORVALVE_QTY`, `pos_min ≤ pos ≤ pos_max`, then
`set_position(pos, true, RheoLink_TIMEOUT)`. `INITIALIZE_ROTARY` (`:692-719`) resolves the
I2C address from the compile-time table — **the host sends an index, never an address**.

Wire protocol: single-char commands (`RheoLink.h:52-58` — `'P'` position, `'-'`/`'+'`
CW/CCW, `'N'` new address, `'S'` status). `set_position` (`RheoLink.cpp:387-422`) sends
`'P'`+pos then `block_until_position_reached` (`:329-350`) polls the `S` register every
5 ms to a 2 s timeout, retrying the whole cycle up to 3×. Errors are numeric-in-band
(`RheoLink.h:32-49`): `99` can't home, `66` positioning error, `55` data integrity,
`44` CRC, `3x` I2C, `35` timeout, `22` not initialized, `11` out of range, else current
position. **These codes are collapsed to a single `CMD_EXECUTION_ERROR` before reaching
the host** (`controller_teensy41.ino:893-895`) — the specific fault is lost.

**Solenoid valves — NXP MC33996 over SPI.** `SET_SOLENOID_VALVES` (bulk 16-bit,
`.ino:826-841`) and `SET_SOLENOID_VALVE` (single index, `:843-866`); packing at
`controller.py:503-522`. Named bit patterns duplicated in `_defs.h:82-89`
(`ValvesStates_t`) and `_def.py:74-82` (`VALVE_POSITIONS`); the Python side has two extra
entries (`TEST_PRESSURE`, `TEST_VACUUM`) with no firmware counterpart. **No Python class
wraps these and no operations code calls them** — only `tests/hardware/` and the
firmware's own state machine.

### 2.4 Pumping

**Tecan XCalibur syringe pump — primary actuator, host-direct.** Its own **9600-baud**
link via the vendored `tecancavro` lib (`syringe_pump.py:17`, `models.XCaliburD` `:20-27`);
the Teensy is not involved. Chain model: `reset_chain()` → queue `extract`/`dispense`/
`dispense_to_waste` → `execute()` (`:61-72`). Flow rate is **not** a setpoint — a discrete
**speed code 0–40** indexing `SPEED_SEC_MAPPING` (1.25 s…600 s stroke, `:6-9`);
`flow_rate_to_speed_code()` (`:125-161`) binary-searches the nearest and clamps at
`speed_code_limit`; every move applies `max(speed_code, self.speed_code_limit)`
(`:80`, `:88`). Higher code = slower. Abort is cooperative: `terminateCmd()` +
`is_aborted` latch (`:104-106`), checked in `wait_for_stop` (`:111-120`).

**TTP disc pump — via the Teensy, open-loop only.** `disc_pump.py:4-36`: `start(pct)`
sends `pct * TTP_MAX_PW` (`:29`), `stop()` sends 0 (`:34`), `aspirate(time_s)` uses
`_abort_event.wait(time_s)` as an interruptible sleep (`:21-26`). Init
`INITIALIZE_DISC_PUMP, TTP_MAX_PW` (`:10`). Firmware speaks an ASCII register protocol
(`#R%d\n` / `#W%d,%d\n`, `TTP.h:59-61`) at 115200 on `Serial3` (`_defs.h:44`);
`SET_PUMP_PWR_OPEN_LOOP` (`.ino:903-933`) **disables all control loops first**.

**Closed-loop control — implemented in firmware, unreachable from the sequence layer.**
Five controllers over three global readings (`controller_teensy41.ino:26-30`):
`fluid_in_bb`, `fluid_out_bb` (bang-bang on flow), `fluid_out_pid` (PID on flow),
`pressure_press_pid`, `pressure_vacuum_pid`. All five `.run()` every loop iteration
(`:96-100`); output drives `discpump.set_target(global_power_out)` (`:327`). Gains arrive
normalized as `uint16` fractions of `KP_MAX=8 / KI_MAX=1 / KD_MAX=8`
(`controller.py:451-465`, mirrored `_defs.h:11-14`). `BEGIN_CLOSED_LOOP` /
`STOP_CLOSED_LOOP` select one (`.ino:935-989`); `disableControlLoops()` (`:505-515`)
stops all five.

**Neither operations class calls any of it.** `merfish_operations.py` and
`open_chamber_operations.py` use only syringe chains + open-loop disc pump. The
volume-targeted composites that *do* take a loop type and setpoint
(`LOAD_FLUID_VOLUME`/`UNLOAD_FLUID_VOLUME`, `controller.py:645-693`, firmware
`.ino:1151-1294`), plus `CLEAR_LINES`, `LOAD_FLUID_TO_SENSOR`, `VENT_VB0`,
`REMOVE_ALL_MEDIUM`, `EJECT_MEDIUM`, are reachable only from `tests/hardware/startup.py`.

### 2.5 Telemetry and sensors

**Rates.** Sensors + state machine tick every **20 ms** (`SENSOR_INTERVAL_MS`,
`_defs.h:4`; loop `.ino:110-397`). Status TX every **60 ms** (`TX_INTERVAL_MS`,
`_defs.h:3`; `.ino:103-107`), unconditional. Debounce window 150 ms
(`DEBOUNCE_TIME_MS`, `_defs.h:6`).

| Sensor | Bus | Count | Read at |
|---|---|---|---|
| OPX350 bubble/liquid (front, back) | GPIO tri-state | 2 | `.ino:116-117`, pins `_defs.h:21-27` |
| RheoLink valve position (`S` reg) | I2C | 2 | `.ino:120-122` |
| SSCX pressure | SPI | **0 installed**, max 4 | `.ino:126-129`, CS `_defs.h:42` |
| SLF3X flow + temp + flags | I2C | 1 | `.ino:132`, CRC on (`_defs.h:37`) |

Derived: five debounce latches (`.ino:136-176`) used as state-machine termination
conditions; volume integration `integrated_volume_uL += dt * flowrate / 60000`
(`:178-181`) gated by `VOL_INTEGRATE_SETTING` (`:1131-1150`); the SLF3X `AIR_IN_LINE` flag
forces flowrate to 0 (`:133-134`).

Host side: `get_mcu_status()` (`controller.py:208-342`) converts raw pressure counts to
psi (`:264-270`), scales flow by `SCALE_FACTOR_FLOW = 10`, and caches into
`self.recorded_data` (`:327-340`).

**`SSCX_QTY = 0` on this board** (`_defs.h:40`), so `pressure_results[]` is a zero-length
array — yet `.ino:185-186`, `:343`, `:357-361` index `[0]` and `[1]`. All four pressure
fields transmit as 0 (`.ino:459-462`). [INFERENCE] Every pressure/vacuum PID and the
`REMOVE_ALL_MEDIUM`/`EJECT_MEDIUM` peak-detection logic is inoperative here, and
`global_pressure_reading`/`global_vacuum_reading` read out-of-bounds stack memory. Not
runtime-verified (no hardware) but it follows directly from the array bound.

Also: `SELECTORVALVE_QTY = 2` (`_defs.h:30`) vs three `valve_ids` in
`sample_config/flow_cell_config.yaml` — valve id 2 would be rejected `CMD_INVALID` at
`.ino:879`.

### 2.6 Sequence / protocol execution

**Definition — pydantic discriminated union.** `sequences.py:15-111`. `SequenceBase`
(`:15-21`) gives all types `name`, `repeat ≥ 1`, `include`, `incubation_time ≥ 0`, with
`extra="forbid"` (`:16`). `FluidicSequence` (`:24-29`) adds `fluidic_port ≥ 1`,
`flow_rate > 0`, `volume > 0`. Seven types discriminated on `type` (`:65-78`):
`flow_reagent`, `add_reagent`, `clear_and_add_reagent`, `wash_constant_flow`, `priming`,
`clean_up`, `set_temperature`. `SEQUENCE_TYPES` is **derived** from the union via
`get_args` (`:85-89`) so it cannot drift. `APPLICATION_SEQUENCES` (`:101-111`) gates types
per application. Loaders: `_load_yaml` (`:137-145`), `_load_csv` (`:148-202`) which maps
legacy `sequence_name` strings via inverted `SEQUENCE_TYPE_LABELS` and regex-matches
`"Set Temperature 50"` (`:157-162`).

**Engine — `ExperimentWorker`** (`experiment_worker.py:4-97`). Ctor synchronously computes
an ETA and fires `on_estimate` (`:27-28`). `run()` (`:62-91`):

```
for index, seq in enumerate(sequences):
    for r in range(seq['repeat']):
        cb('update_progress', index, n, "Started")
        experiment_ops.process_sequence(seq)
        if abort: raise AbortRequested
        if incubation_time: wait_for_incubation()   # Event.wait — interruptible
        cb('update_progress', index, n, "Completed")
```

Four callbacks: `update_progress(index, seq_num, status)`, `on_error(msg)`,
`on_finished()`, `on_estimate(eta, n)`. Abort is a `threading.Event` (`:24`, `:59-60`);
incubation uses `_abort_event.wait(seconds)` (`:54-57`).

**Relevant to the logging feature: there is no error taxonomy.** User abort is reported
*through* `on_error` as the literal string `"Operation aborted by user"` (`:81`), and
`server.py:171` has to string-sniff `"abort" in message.lower()` to distinguish
cancellation from failure. All hardware faults are wrapped into
`OperationError(f"...: {str(e)}")` (e.g. `merfish_operations.py:69`,
`open_chamber_operations.py:123`), flattening RheoLink codes, serial timeouts and pump
faults into one opaque string.

**Operations classes.** `MERFISHOperations` (Flow Cell, syringe only) —
`flow_reagent` (`:44-69`), `priming_or_clean_up` (`:71-110`, 1 s settle at `:100` for air
in flow cells), `_empty_syringe_pump_on_full` (`:36-42`, auto-dump above 95 % capacity).
`OpenChamberOperations` (syringe + disc + optional TCM) — `add_reagent` (`:125-186`),
`clear_and_add_reagent` (`:70-123`), `wash_constant_flow` (`:188-231`, `dp.start(0.3)` →
`sp.execute()` → `dp.stop()`), `priming_or_clean_up` (`:233-274`, priming capped at
8000 µL/min per `:242`), `set_temperature` → `sequence_utils.set_temperature`
(`sequence_utils.py:8-35`, 1 Hz poll to tolerance, `OperationError` on timeout). Both
classes check `if self.sp.is_aborted: return` between every chain step.

**Three entry points.** CLI `run_sequences.py:88-142` (shared wiring
`initialize_hardware` at `:37-74`). GUI `gui.py` — `FluidicsControlGUI` (`:1017`) with
`SequencesWidget` (`:159`), `ManualControlWidget` (`:544`), `TemperatureControlWidget`
(`:982`), callbacks marshalled to the Qt thread via a custom `WorkerEvent`
(`:51-58`, `:485`). REST `server.py` (untracked) — FastAPI, one run at a time behind a
lock (`:139-141` → HTTP 409 at `:343-347`), reusing `run_sequences.initialize_hardware`
(`:54`); endpoints `/health` `:292`, `/config` `:306`, `/status` `:316`, `POST /runs`
`:322`, `GET /runs[/{id}]` `:351-361`, `POST /runs/{id}/abort` `:364`. Optional
`X-API-Key` vs `FLUIDICS_API_KEY` — **no-op when the env var is unset**
(`:275-279`); default bind `127.0.0.1` (`:387`).

### 2.7 Logging — current state (the feature's baseline)

**There is no logging framework in either generation.** Verified: zero occurrences of
`import logging`, `getLogger`, or `squid.logging` anywhere in `fluidics/software/fluidics/`
or the top-level scripts, excluding the vendored `tecancavro/`. Nothing integrates with
Squid's `squid.logging`.

Three sinks exist:

1. **`print()` to stdout — the primary mechanism.** ~20 call sites, including
   `print("open", self.id, port)` on **every valve move**
   (`selector_valve.py:19`) and `print(sequence)` at the top of both
   `process_sequence` methods (`merfish_operations.py:16`,
   `open_chamber_operations.py:25`). `print_message()` (`controller.py:13-18`) prepends
   `%m/%d %H:%M:%S`; nothing else is timestamped. Under Squid these land on the parent
   process's stdout — unstructured, unattributed, unlevelled, uncapturable.
2. **Optional measurement CSV**, gated on `log_measurements=True` (default `False`).
   Hardcoded path `~/Downloads/Fluidic Controller Logged Measurement_<ts>.csv`
   (`controller.py:166`), 22-column header (`:167`), one row per `get_mcu_status()` call
   (`:302-307`), flushed every 500 rows. Not configurable, not rotated; closed in
   `__del__` (`:186-189`).
3. **Vendored Tecan debug log** — `tecancavro/models.py:118-127` creates
   `logging.getLogger('XCaliburD')` with a `FileHandler` at
   `<debug_log_path>/xcaliburd_debug.log`, level `DEBUG`. This is the **only** `logging`
   usage in the tree. `SyringePump` hardcodes `debug=False` while passing
   `debug_log_path='.'` (`syringe_pump.py:26-27`), so if enabled it writes into the
   process CWD. Dead by default.

No constructor anywhere enables logging: `software/control/fluidics.py:95`,
`run_sequences.py:56`, `gui.py` all use defaults. **In normal operation the only fluidics
observability is unstructured `print()`.**

### 2.8 Tests and docs

SF@HEAD: `pyproject.toml` sets `testpaths = ["tests/unit", "tests/integration"]`.
~780 L of unit tests (`tests/unit/test_sequences.py` 201 L,
`unit/control/test_config.py` 202 L, plus selector-valve, syringe-pump,
temperature-controller, controller, sequence-utils, convert-config) and ~160 L of
integration tests driven by simulation fixtures (`tests/integration/conftest.py:24-56`).
Notable: `tests/conftest.py:16-56` is an autouse fixture that fakes the clock —
monkeypatching `time.sleep`, `time.time` **and** `threading.Event.wait` to advance a fake
clock, including each module that did `from time import sleep`. `tests/hardware/`
(`startup.py`, `demo.py`, `diagnose_temperature_controller.py`) needs real hardware and is
excluded. **`server.py` has no tests.** Docs: `fluidics/README.md`, two `CLAUDE.md`,
`.specs/steering/{product,structure,tech}.md`, one plan doc.

For contrast, `fluidics_v2@79c2914` had **no pytest, no conftest, no CI config, no
requirements file** — only two hardware scripts (`tests/{demo,startup}.py`) with no
assertions, importing `control.controller` (so runnable only with CWD =
`software/fluidics/`) — and a 12-line README.

---

## 3. Integration surface: `software/control/fluidics.py` and GUI wiring

**Gate.** `RUN_FLUIDICS = False`, `FLUIDICS_CONFIG_PATH = "./merfish_config/MERFISH_config.json"`
— module-level globals at `software/control/_def.py:1262-1263`, so they live in the ini
`[GENERAL]` section. Loader `_def.py:1330-1370` globs `./configuration*.ini`, lowercases
each global name and overwrites via `conf_attribute_reader` (`_def.py:40-78`).
`software/configurations/configuration_Squid+_H117_ORCA_LDI_Fluidics.ini:4-5` sets
`RUN_FLUIDICS = True`. **Dead key:** `FLUIDICS_SEQUENCE_PATH` in
`configuration_Squid+_H117_ORCA_LDI_Andor.ini:8` is read by no Python — sequences are
GUI-load-only (`widgets.py:10115`).

**The facade.** `software/control/fluidics.py` — one `Fluidics` class, 322 L, no Qt.
`__init__` (`:22-65`) only calls `_load_config`; `initialize()` (`:67-70`) is what opens
hardware. Public surface: `load_sequences` (`:129`), `_validate_sequences` (`:156`),
`priming` (`:203`), `clean_up` (`:221`), `manual_flow` (`:238`), `empty_syringe_pump`
(`:254`), `run_before_imaging` (`:260`), `run_after_imaging` (`:267`), `run_sequences`
(`:274`), `emergency_stop` (`:280`), `reset_abort` (`:288`), `wait_for_completion`
(`:291`), `update_port` (`:296`), `set_rounds` (`:308`), `close` (`:313`).

**Construction, not lifecycle.** `software/control/microscope.py:63-66` conditional
import (`Fluidics = None` when off); `:175-177` constructs inside
`MicroscopeAddons.build_from_global_config`; stored at `:219`/`:234`/`:246`. **No hardware
is touched there.** `initialize()` is called *only* from the GUI button
(`software/control/widgets.py:10090`); `MicroscopeAddons.prepare_for_use`
(`microscope.py:251-283`) has no fluidics branch. Teardown only from
`software/control/gui_hcs.py:2950-2957`, and `Fluidics.close()` (`fluidics.py:313-316`)
closes **only the syringe pump** — the `FluidController`, `TCMController` and `DiscPump`
handles leak. `__enter__`/`__exit__` (`:318-322`) exist but nothing uses them.

**Acquisition loop.** `software/control/core/multi_point_worker.py:488-522`, inside
`while self.time_point < self.Nt`: abort check (`:490-492`) → laser-engine gate
(`:500-502`) → `update_port(time_point)` → `run_before_imaging()` →
`wait_for_completion()` → abort re-check (`:509-512`) → `run_single_time_point()`
(`:514-515`) → `run_after_imaging()` → `wait_for_completion()` (`:516-519`) →
`time_point += 1` (`:521`). **One fluidics round == one acquisition time point**, port =
`port_list[time_point]` (`fluidics.py:296-306`), rounds set by
`widgets.py:9656-9657` (`set_Nt(len(rounds))` + `set_rounds(rounds)`), parsed from a
free-text field by `get_rounds` (`widgets.py:9872`, accepts `1-3,5,7-10`, clamped 1–24).
Plumbing: `multi_point_controller.py:190` (`microscope.addons.fluidics`), `:228`
(`use_fluidics = False`), setter `:434-435`, copied into `AcquisitionParameters` at
`:1008`.

**Widgets.** `MultiPointWithFluidicsWidget` (`widgets.py:9386`) — saving dir, dz/Nz,
Fluidics Rounds field (`:9526`), channel list, piezo, reflection-AF, Load Coordinates CSV
(`:9819-9865`), progress + ETA (`:9744-9818`), Start/Stop; sole caller of `set_rounds` and
`set_use_fluidics(True)`. `FluidicsWidget` (`widgets.py:9920`) — Initialize (`:10087` →
`initialize()` `:10090`), Load Sequences (`:10115`), Prime Ports (`:10136` → `priming()`
`:10146`), Clean Up (`:10150` → `clean_up()` `:10161`), Manual Flow (`:10165` →
`manual_flow()` `:10175`, hidden for Open Chamber `:10012`), Empty Syringe To Waste
(`:10179`), Emergency Stop (`:10186`), Save Log (`:10278`). Instantiation in
`gui_hcs.py:1024-1025` (gated on `RUN_FLUIDICS`) and `:1075-1082`
(**not** gated); tabs `:1269-1270`, `:1279-1280`; signal wiring `:1482-1488`.

**Not exposed remotely.** `software/mcp_microscope_server.py` has **zero** fluidics
references. `software/control/microscope_control_server.py:674-790`
(`_cmd_run_acquisition`) never touches `set_use_fluidics` or `set_rounds`. So fluidics is
GUI-only — not remotely controllable, and not remotely *disableable*.
`software/control/workflow_runner.py` is an independent out-of-process alternative
(external script per cycle, `conda_env` example literally `"fluidics_env"` at `:39`,
`cycle_arg` rotation `:52`, `build_command` `:70`, worked example
`software/docs/workflow-runner.md:116-138`). No cross-check prevents both paths running
at once.

**Integration defects (verified, all Squid-side).**

1. `use_fluidics` is **sticky**: set `True` at `widgets.py:9654`, never cleared by
   `acquisition_is_finished` (`:9713-9725`). Other widgets defensively clear it on start
   (`:6507`, `:6953`, `:8877`, `:9042` — hence the comment "may be set to False from other
   widgets") but `microscope_control_server.py:674+` does not. [INFERENCE] A TCP/MCP
   acquisition after a fluidics run would still run fluidics rounds against a stale
   `port_list`, and `IndexError` in the worker thread if `Nt > len(port_list)`.
2. `deltat` is likewise sticky and never set by the fluidics widget
   (`multi_point_controller.py:212`, setter `:403`; other widgets set it at
   `widgets.py:6501`, `:8871`). [INFERENCE] An inherited `dt > 0` lets
   `multi_point_worker.py:528-531` *skip time points*, silently shifting every subsequent
   round onto the wrong reagent port.
3. `wait_for_completion()` is an unguarded, **untimed** `thread.join()`
   (`fluidics.py:291-294`); the abort flag is only polled after it returns.
4. Fluidics errors never abort imaging — `on_error` is mapped to `on_finish` by
   `FluidicsWidget.set_sequence_callbacks` (`widgets.py:10096-10103`), which just logs and
   re-enables buttons. Conversely `_abort_due_to_error`
   (`multi_point_worker.py:432-440`, called `:552`, `:1082`) **never calls
   `fluidics.emergency_stop()`**.
5. `log_callback` defaults to `None` (`fluidics.py:63`) but is called unconditionally at
   `:264`, `:271`, `:305`; it is assigned only by the GUI (`widgets.py:9932`). Any non-GUI
   driver hits `TypeError: 'NoneType' object is not callable`. **Directly relevant to this
   feature.**
6. Only `fluidics: {enabled: <bool>}` reaches `acquisition.yaml`
   (`multi_point_controller.py:150-152`) — round list, port mapping and sequence file are
   not persisted, so a fluidics run is not reproducible from its own metadata. **Also
   directly relevant.**
7. `gui_hcs.py:892` passes `fluidics=self.fluidics` into `QtMultiPointController`, whose
   `__init__` accepts it at `:242` but **never stores or forwards it** (the
   `MultiPointController.__init__` call at `:245-270` omits it). Silently dropped.
8. `init_fluidics` (`widgets.py:9867-9870`) has its own `initialize()` call **commented
   out** at `:9869` — it only enables the Start button.
9. **No test exercises `software/control/fluidics.py` or the fluidics acquisition path.**
   It is untestable as written (import fails without the submodule; no stub in
   `software/tests/control/gui_test_stubs.py`). Only filler exists: `use_fluidics=False` at
   `test_MultiPointController.py:373,406` and `test_per_region_laser_af_offset.py:41`,
   plus `test_workflow_runner.py:270-272` (workflow mechanism, not fluidics).

`software/pyproject.toml:15` (`| ^/fluidics_v2/` inside `[tool.black].extend-exclude`,
regex spanning `:4-16`) merely keeps Black off submodule code. There is no ruff/isort/
pytest fluidics exclusion.

---

## 4. Could not verify

- **That SF@HEAD's `fluidics/` tree is byte-identical to `Cephla-Lab/Squid-Fluidics`
  upstream.** No network calls made. Local `main` may be behind or ahead of the remote;
  `git log main..HEAD` is empty, so `feat/fluidics-rest-api` carries no commits beyond
  `main` — the only delta is the untracked `server.py` plus modified `.gitignore` and
  `README.md`.
- **That `Alpaca233/fluidics_v2`'s current remote state matches SF@HEAD.** The pinned
  *commit* is byte-exact (content-addressed), but whether the old remote has since
  diverged is unknown without fetching. [INFERENCE] The rename hypothesis is strongly
  supported by the shared ancestry, but a definitive answer needs `git ls-remote`.
- **Any runtime behaviour.** No hardware and no simulation run was performed. All
  dynamic claims are static reads. The two exceptions I did execute are the
  `enumerate(DataFrame)` check (§1.3b) and the `git merge-base` ancestry checks.
- **Whether the `SSCX_QTY = 0` out-of-bounds reads (§2.5) actually misbehave in
  practice** — C++ UB, plausible but unproven on real firmware.
- **Which config file is deployed.** `FLUIDICS_CONFIG_PATH` points at
  `./merfish_config/MERFISH_config.json`; **no `merfish_config/` directory exists in this
  checkout**, so the deployed config is unavailable for inspection. Only
  `sample_config/` was read.
- **Whether the GUI is the only production driver.** [INFERENCE] Yes, based on the grep
  sweep (no MCP/REST/scheduler references), but a deployment could invoke
  `run_sequences.py` out of band.

---

## 5. Implications for a fluidics logging architecture

Condensed from the above; all [INFERENCE].

1. **Start from SF@HEAD, not the pin.** The pin is 13.5 months stale, has no firmware, no
   tests, and its own `set_temperature` cannot succeed. Any logging work against
   `software/fluidics_v2` as pinned would be thrown away.
2. **Repointing the submodule is necessary but not sufficient** — §1.3 items (a)–(e) are a
   facade rewrite, and (d) (the `Imaging` sentinel) needs a design decision.
3. **The `print()` layer is the whole baseline.** ~20 sites; the highest-traffic are
   per-valve-move (`selector_valve.py:19`) and per-sequence (`merfish_operations.py:16`,
   `open_chamber_operations.py:25`). Replacing these with a `squid.logging` child logger is
   the smallest useful first step.
4. **There is no error taxonomy to log against.** Everything funnels into
   `OperationError(str(e))`, and abort shares the `on_error` channel with real faults
   (`experiment_worker.py:81`) — forcing string-sniffing (`server.py:171`). Rich RheoLink
   fault codes are already discarded firmware-side
   (`controller_teensy41.ino:893-895`). Any useful logging needs typed errors first.
5. **The transport is silently lossy** (no checksum, mismatch detection commented out at
   `controller.py:311-324`, `discard_buffer=True` dropping frames). Instrumenting the
   UID/echo mismatch is probably the single highest-value telemetry addition.
6. **Sensor telemetry is decoded then discarded** — `self.recorded_data`
   (`controller.py:327-340`) has no consumer outside `server.py:218-225`. A 60 ms frame
   stream is already available; the measurement CSV (`:166`, hardcoded to `~/Downloads`)
   is the obvious thing to replace with a real sink.
7. **Cross-boundary gaps to close:** `log_callback = None` crashing non-GUI drivers
   (`fluidics.py:63` vs `:264`), and `acquisition.yaml` recording only a boolean
   (`multi_point_controller.py:150-152`) so runs are not reproducible.
