# Recon: `software/fluidics_v2/` fluidics control path

**Target:** submodule `software/fluidics_v2/` @ `79c29140980b1232a0f04fd6915d05c3d5557f84` (2025-03-31, "check abort before executing"), plus the Squid-side bridge `software/control/fluidics.py` and its GUI wiring in `software/control/widgets.py`.

**Scope note (from team lead, verified):** the pinned tree is **software-only** — 26 files, ~4216 lines of Python. There is **no `firmware/`** in this generation. Every claim below about the MCU wire protocol is derived from the **host** side (`controller.py`) alone; the Teensy 4.1 counterpart exists only in the sibling `fluidics/` tree (`/Users/jamie.zaikov/Projects/Squid/fluidics/firmware/controller_teensy41.ino`), which is not an ancestor of this pin. Lineage (pin is an ancestor of `Squid-Fluidics@main`, ~60 commits / ~13.5 months stale) is taken as established and not re-derived.

---

## 0. Headline findings (for the logging audit)

1. **There is no logger.** Not one `logging.getLogger` call exists anywhere in the fluidics control path except inside the vendored Tecan driver (`tecancavro/models.py:121`), and that logger is only instantiated when `debug=True`, which nothing ever sets. All operational output is `print()` — **76 `print()` sites** across the pinned tree, 27 of them in the live control path (excluding `tests/`).
2. **Telemetry is read constantly and persisted never.** The MCU status packet carries 4 pressures, 2 flow rates, 2 bubble-sensor states, 5 valve positions, a 16-bit solenoid word, pump power and an integrated volume. It is parsed on *every* `get_mcu_status()` call — which is a **hot spin loop** inside `wait_for_completion()` (`controller.py:192-198`) — and written into a dict that is **overwritten on the next call and read by nothing in production**. Persistence to CSV exists (`controller.py:166`) but is gated on `log_measurements=True`, and **no production call site ever passes it** (`fluidics.py:95`, `gui.py:696/705`, `run_sequences.py:45/54` all use the default `False`).
3. **The one file that is written is written to `~/Downloads`.** `controller.py:166` hardcodes `Path.home()/"Downloads"/"Fluidic Controller Logged Measurement_<ts>.csv"`. Flushed only every 500 rows (`controller.py:303`), so a crash loses up to 500 samples. Only `tests/startup.py:10` and `tests/demo.py:6` enable it — and both of those files have broken imports (§10).
4. **Every valve move is fire-and-forget in this generation.** `SelectorValve.open()` (`selector_valve.py:16-19`) sends `SET_ROTARY_VALVE` and immediately assigns `self.position = port` with **no readback and no confirmation**. The believed valve position is a host-side fiction. The sibling tree fixed exactly this (§12).
5. **Errors surface as strings through callbacks, then into a Qt text box.** `ExperimentWorker.run()` catches every exception and stringifies it into `on_error` (`experiment_worker.py:88-91`); the Squid widget appends it to a `QTextEdit` (`widgets.py:10269-10276`). The traceback is destroyed. The only durable copy requires the operator to click "Save Log" (`widgets.py:10278-10287`).

---

## 1. Module inventory

Paths are relative to `/Users/jamie.zaikov/Projects/Squid/software/fluidics_v2/software/`.

| File | Lines | Responsibility |
|---|---|---|
| `fluidics/__init__.py` | 0 | empty package marker |
| `fluidics/control/__init__.py` | 0 | empty package marker |
| `fluidics/control/_def.py` | 81 | Protocol constants. `MCU_CONSTANTS` (`_def.py:9`), `CMD_SET` (`_def.py:42`, opcodes 0-23), `COMMAND_STATUS` (`_def.py:68`), `VALVE_POSITIONS` (`_def.py:74`, 16-bit solenoid bit patterns) |
| `fluidics/control/controller.py` | 756 | Serial/COBS transport + command encoder + status decoder. `print_message` (:13), `split_byte` (:19), `uint_to_bytes` (:24), `Microcontroller` (:38), `FluidController` (:153), `FluidControllerSimulation` (:742) |
| `fluidics/control/selector_valve.py` | 91 | `SelectorValve` (:3) single rotary valve; `SelectorValveSystem` (:22) daisy-chain address translation |
| `fluidics/control/syringe_pump.py` | 235 | `SyringePump` (:5) wraps `tecancavro.XCaliburD`; `SyringePumpSimulation` (:166) |
| `fluidics/control/disc_pump.py` | 21 | `DiscPump` (:4) open-loop TTP disc pump via MCU |
| `fluidics/control/temperature_controller.py` | 115 | `TCMController` (:9) TE-Technology TCM serial ASCII; `TCMControllerSimulation` (:82) |
| `fluidics/control/tecancavro/__init__.py` | 4 | re-exports |
| `fluidics/control/tecancavro/tecanapi.py` | 147 | `TecanAPITimeout` (:12), `TecanAPI` (:20) — OEM frame build/parse, XOR checksum, seq-num rotation |
| `fluidics/control/tecancavro/transport.py` | 292 | `listSerialPorts` (:43), `TecanAPISerial` (:75) shared-port serial transport, `TecanAPINode` (:199) dead HTTP bridge |
| `fluidics/control/tecancavro/syringe.py` | 131 | `SyringeError` (:10), `SyringeTimeout` (:33), `Syringe` (:38) status-byte parsing + ready polling |
| `fluidics/control/tecancavro/models.py` | 881 | `XCaliburD` (:25) — the full Cavro XCalibur-D command set, command chaining, move-time estimation |
| `fluidics/experiment_worker.py` | 101 | `ExperimentWorker` (:4) sequence loop + callbacks; `AbortRequested` (:98); `OperationError` (:101) |
| `fluidics/merfish_operations.py` | 101 | `MERFISHOperations` (:4) — flow-cell primitives |
| `fluidics/open_chamber_operations.py` | 152 | `OpenChamberOperations` (:4) — open-chamber primitives + temperature |
| `gui.py` | 733 | Standalone PyQt5 app. `load_config` (:30), `SpinBoxDelegate` (:35), `PortDelegate` (:62), `WorkerEvent` (:89), `SequencesWidget` (:98), `ManualControlWidget` (:408), `FluidicsControlGUI` (:660) |
| `run_sequences.py` | 124 | Headless CLI. `parse_args` (:19), `load_config` (:39), `initialize_hardware` (:43), `main` (:80) |
| `list_controllers.py` | 7 | prints `p.__dict__` for every enumerated serial port |
| `tests/demo.py` | 124 | hardware smoke script (broken imports, §10) |
| `tests/startup.py` | 120 | hardware bring-up / control-loop script (broken imports, §10) |
| `sample_config/MERFISH_config.json` | 108 | example config |
| `sample_config/open_chamber_config.json` | 115 | example config |
| `sample_sequences/*.csv` | 5 / 10 rows | example sequences |
| `README.md` | 13 | usage; points at `https://github.com/Alpaca233/fluidics_v2` |

---

## 2. Valve switching, end to end

### Physical topology
Rotary selector valves are **not** addressed by the host directly. They hang off the Teensy fluidics PCB and are commanded by **opcode over the host↔MCU serial link**; the MCU owns the valve-specific bus. `_def.py:49` `INITIALIZE_ROTARY = 6`, `_def.py:54` `SET_ROTARY_VALVE = 11`. The MCU-side driver is `RheoLink` (I²C, per the sibling tree's `firmware/RheoLink.cpp`) — **[INFERENCE]**, since the firmware is absent from this pin. From the host's perspective the wire protocol is: COBS-framed byte array over USB CDC serial at 2 000 000 baud (`controller.py:71`).

Supported valve model is therefore **whatever the firmware's `RheoLink` supports** — the host code is model-agnostic and only knows a port count. **Uncertain** (§13).

### Command framing
`FluidController.send_command(CMD_SET.SET_ROTARY_VALVE, idx, target)` → `controller.py:543-553`:

```
command_array = [uid_hi, uid_lo, 11, idx, target]
```
- UID: monotonically incrementing 16-bit counter, `self.cmd_uid += 1` at `controller.py:349`, written into bytes 0-1 by `add_uid_to_cmd` (`controller.py:200-204`).
- `idx` and `target` are each validated as `uint8` by assert (`controller.py:546-549`).
- Then `send_mcu_command` (`controller.py:75-91`): COBS-encode, append `0x00` terminator, `self.serial.write(cmd)`.
- **No checksum on the host→MCU direction.** The docstring at `controller.py:221` claims "error checking through check sum", but no checksum byte is ever appended for any opcode. COBS provides framing only, not integrity.
- Declared command length is `MCU_CMD_LENGTH = 15` (`_def.py:3`) and is stored as `self.tx_buffer_length` (`controller.py:50`), but `send_command` **never pads to 15 bytes** — the array is written at its natural length (5 bytes for a valve move). `tx_buffer_length` is dead. **[INFERENCE]** the firmware must therefore tolerate short packets, or COBS framing makes the declared length irrelevant.

### Position indexing
Two distinct index spaces:
- **Physical**: per-valve port `1..number_of_ports`.
- **Logical**: a flat `1..available_port_number` space across the daisy chain, translated by `SelectorValveSystem.open_port` (`selector_valve.py:45-66`).

Translation rule: for every valve except the last, the **highest port is a pass-through** to the next valve, so each contributes `number_of_ports - 1` addressable ports (`selector_valve.py:51`). To reach a logical port beyond a valve's range, that valve is set to its pass-through port (`selector_valve.py:53`) and the search continues. With `MERFISH_config.json` (`valve_ids_allowed: [0,1,2]`, 10 ports each) the total is 9 + 9 + 10 = **28** logical ports (`selector_valve.py:34`, `:37`).

Initial state: non-terminal valves are constructed with `initial_pos = ports` — i.e. parked on pass-through — and the terminal valve with `initial_pos = 1` (`selector_valve.py:33`, `:35`). `self.current_port` is seeded to `available_port_number + 1` before the last valve is counted (`selector_valve.py:36`), which correctly evaluates to logical port 19 for the 3-valve config.

**Latent bug at `selector_valve.py:33`:** the loop passes `i` (the enumerate index) as `valve_id`, not `valve_id`. It works only because `valve_ids_allowed` happens to start at 0 and be contiguous. For `valve_ids_allowed: [1,2,3]` the host would command valves 0 and 1 while believing it addressed 1 and 2. Fixed in the sibling tree (§12).

### Confirmation, timeouts, error handling
- **No readback, no confirmation.** `selector_valve.py:16-19` sends and returns. `self.position = port` is assigned unconditionally.
- The only synchronisation is `SelectorValveSystem.open_port` calling `self.fc.wait_for_completion()` after each move (`selector_valve.py:54`, `:58`, `:64`) — note this lives in the *system* class, so a direct `SelectorValve.open()` call does not even wait.
- `wait_for_completion` (`controller.py:192-198`) is an **unbounded busy-wait**: `while (status == IN_PROGRESS) or (status is None)`. `status is None` is returned whenever the serial buffer is empty (`controller.py:211-212`), so this loop spins at full CPU with no sleep, no timeout, and no iteration cap. A valve that never reports completion hangs the calling thread forever.
- A `CMD_EXECUTION_ERROR` (`_def.py:72`) terminates the loop and is **returned but discarded** — `selector_valve.py:54/58/64` ignore the return value entirely. A failed valve move is therefore silent.
- The command/UID mismatch detection that would have caught desync is **commented out** (`controller.py:311-323`).
- Observability of a valve move: two `print()` calls — `selector_valve.py:14` (init) and `selector_valve.py:17` (`print("open", self.id, port)`, no timestamp, no context).

---

## 3. Pumping

### 3.1 `SyringePump` (`syringe_pump.py:5`)

**Device:** Tecan Cavro XCalibur-D, over RS-232 at **9600 baud** (`syringe_pump.py:17`), discovered by USB serial number match (`syringe_pump.py:14-19`).

**Units.** Three coexisting unit systems:
- **µL** at the `SyringePump` API surface (`extract`/`dispense` take `volume` in µL).
- **encoder steps** on the wire: `_ulToSteps` (`models.py:850-867`) = `volume_ul * (3000/syringe_ul)` in standard mode, `* (24000/syringe_ul)` in microstep. `microstep=False` is forced at `syringe_pump.py:24`, so full-stroke = **3000 steps** (`syringe_pump.py:30`).
- **speed codes 0-40**, mapped to seconds-per-full-stroke by `SPEED_SEC_MAPPING` (`syringe_pump.py:6-9`) and to pulses/sec by `XCaliburD.SPEED_CODES` (`models.py:34-40`). Lower code = faster.

**Flow control.** `get_flow_rate(speed_code)` returns **mL/min** (`syringe_pump.py:120`: `volume * 60 / (sec * 1000)`), while `flow_rate_to_speed_code(target)` expects **µL/min** (`syringe_pump.py:122-158`, binary search over the mapping). The two are inverses only up to the 1000× factor — the docstring says µL/min, the GUI labels the former "mL/min" (`gui.py:478`). `speed_code_limit` from config (10 for both samples) clamps the maximum speed: `max(speed_code, self.speed_code_limit)` (`syringe_pump.py:80`, `:88`).

**Primitives.**
| Method | file:line | Effect |
|---|---|---|
| `dispense(port, volume, speed_code)` | `:77` | chains `changePort` + `movePlungerRel(-steps)`, decrements `chained_volume` |
| `extract(port, volume, speed_code)` | `:85` | chains `changePort` + `movePlungerRel(+steps)`, increments `chained_volume` |
| `dispense_to_waste(speed_code=None)` | `:93` | `XCaliburD.dispenseToWaste(retain_port=False)`, zeroes `chained_volume` |
| `execute(block_pump=False)` | `:61` | flushes the chain to the pump |
| `abort()` | `:104` | `terminateCmd()` (`T` opcode) + sets `is_aborted` |
| `set_wait(time_s)` | `:54` | chains `M<ms>` delay |
| `reset_chain()` | `:57` | discards the pending chain |

**Command chaining is the core mechanic.** Calls to `dispense`/`extract` do **not** move anything — they append to `XCaliburD.cmd_chain` (a command string, `models.py:456`, `:486`, `:509`) and accumulate `exec_time`. Nothing moves until `execute()` → `executeChain()` (`models.py:275-292`), which appends `R` and sends the whole string. This is why the operations classes interleave `extract`/`dispense` and then a single `execute()`.

**Completion detection — two modes:**
- `block_pump=True` → `syringe.waitReady()` (`syringe_pump.py:67`), which delegates to `Syringe._waitReady` (`syringe.py:112`).
- `block_pump=False` (**the default, used everywhere**) → `wait_for_stop(t)` (`syringe_pump.py:111-117`): `time.sleep(t)` for the *estimated* execution time, then poll `syringe._checkReady()` every 0.5 s **forever**. No timeout, no abort check.

**Bugs in the completion path:**
- `Syringe._waitReady` (`syringe.py:124`): `while (start - time.time()) < (start + timeout)`. LHS is ≤0, RHS is `start + timeout` (a large epoch value) — the condition is **always true**, so the `SyringeTimeout` at `syringe.py:130` is **unreachable**. This is an infinite loop, not a timeout.
- `wait_for_stop` (`syringe_pump.py:111`) never checks `is_aborted`, so an abort during a long move does not release the wait. Fixed in the sibling tree (§12).
- `syringe_pump.py:20` dereferences `self.com_link`, which is only assigned inside the serial-number match loop (`:17`). If the pump is absent, this raises `AttributeError: 'SyringePump' object has no attribute 'com_link'` rather than a diagnosable "pump not found". If `sn is None`, same.
- `SyringePumpSimulation.dispense_to_waste(self, speed_code)` (`syringe_pump.py:214`) has **no default**, but `MERFISHOperations._empty_syringe_pump_on_full` calls `self.sp.dispense_to_waste()` with no argument (`merfish_operations.py:38`). **Simulation mode raises `TypeError` the first time the syringe fills.** Fixed in the sibling tree (§12).
- `SyringePumpSimulation.__init__` (`syringe_pump.py:173`) never sets `self.speed_code_limit`, so `close(to_waste=True)` (`:162`) would raise. It also never sets `plunger_pos` progressively — it is pinned at 0.5 (`:183`).

**Valve-on-pump coordination.** The XCalibur has its own 4-port distribution valve, distinct from the rotary selector valves. Ports come from config: `waste_port`, `extract_port`, `dispense_port` (`MERFISH_config.json:9-11`). Note `waste_port=3` is passed as a **hardcoded literal** at every construction site — `fluidics.py:100`, `gui.py:701`, `gui.py:710`, `run_sequences.py:50`, `run_sequences.py:59` — **ignoring `config['syringe_pump']['waste_port']`**. For `open_chamber_config.json` that value is `1`, so the open-chamber configuration's declared waste port is silently overridden to 3.

### 3.2 `DiscPump` (`disc_pump.py:4`)

TTP piezo disc pump, driven **through the MCU**, open-loop only.
- Init: `INITIALIZE_DISC_PUMP` with `TTP_MAX_PW = 1000` (`disc_pump.py:7`, `_def.py:30`). Units are **milliwatts** per the assert message at `controller.py:525`.
- `aspirate(time_s)` (`:10`): full power → **`time.sleep(time_s)`** → power 0 → `wait_for_completion()`. The sleep is uninterruptible; there is no abort path in this generation.
- `start(power_percentage)` (`:16`): `SET_PUMP_PWR_OPEN_LOOP` with `power_percentage * TTP_MAX_PW`. The parameter is a **fraction**, not a percent — callers pass `0.3` (`open_chamber_operations.py:123`, `:130`). A literal percentage would overflow the `uint16` assert at `controller.py:526`.
- `stop()` (`:20`): power 0.
- **The closed-loop machinery is never used.** `BEGIN_CLOSED_LOOP`, `INITIALIZE_PID_PARAMS`, `INITIALIZE_BANG_BANG_PARAMS`, `LOAD_FLUID_VOLUME`, `UNLOAD_FLUID_VOLUME`, `VENT_VB0`, `CLEAR_LINES`, `REMOVE_ALL_MEDIUM`, `EJECT_MEDIUM`, `LOAD_FLUID_TO_SENSOR` are all encodable (`controller.py:554-720`) but referenced **only** from `tests/startup.py`. See §11.

### 3.3 The `tecancavro` stack

**`tecanapi.py` — OEM frame format.** `_buildFrame` (`tecanapi.py:82-91`):
```
[0x02][addr][seq_byte][cmd bytes...][0x03][checksum]
```
- `addr = tecan_addr + 0x31` (`tecanapi.py:26`); `tecan_addr=0` → `0x31`.
- `seq_byte = 0b00110 << 3 | seq` for a new command, `0b00111 << 3 | seq` for a repeat (`tecanapi.py:84-86`). Sequence numbers rotate 1-7 via the generator `rotateSeqNum` (`tecanapi.py:138-147`).
- **Checksum = XOR of all preceding bytes** (`_buildChecksum`, `tecanapi.py:108-121`). Verified on receive by `_verifyChecksum` (`:123`), and a bad checksum causes `_analyzeFrame` to return `False` (`:68`) — which the transport interprets as "no frame yet" and retries.
- Response parsing (`_analyzeFrame`, `tecanapi.py:51-80`) yields `{'status_byte': '<8 bits>', 'data': bytes}`.
- Status byte decode (`Syringe._checkStatus`, `syringe.py:69-93`): bit 2 = ready, bits 4-7 = error code, mapped through `ERROR_DICT` (`syringe.py:44-55`) and raised as `SyringeError`.

**`transport.py` — retries.** `TecanAPISerial.sendRcv` (`transport.py:126-144`): up to `max_attempts` tries (**5** by default, `transport.py:113`; `SyringePump` does not override it). Attempt 1 emits a fresh frame; attempts 2+ emit a **repeat frame** so the pump can deduplicate. Backoff is `0.05 * attempt_num`; on `serial.SerialException` it sleeps 0.2 s. Exhaustion raises `TecanAPITimeout` (`transport.py:142`). Read timeout is **0.1 s** by default (`transport.py:112`) — `SyringePump` does not override this either, so `_receiveFrame` (`transport.py:149-155`) reads byte-by-byte until a 0.1 s gap.

`ser_mapping` (`transport.py:83`) is a **class-level dict** letting multiple Tecan devices share one port, with a parameter-compatibility check (`_registerSer`, `:157-181`). `__del__` (`:183-196`) decrements the refcount and closes.

**`models.py` — `XCaliburD` command set.** Chainable: `changePort` (`:424`, emits `I<n>`/`O<n>`, picks the shorter rotation via `delta`/`diff` at `:450-452`), `movePlungerAbs` (`:460`, `A<n>`), `movePlungerRel` (`:490`, `P<n>`/`D<n>`), `setSpeed` (`:517`, `S<n>`), `setStartSpeed` (`:530`, `v`), `setTopSpeed` (`:539`, `V`), `setCutoffSpeed` (`:548`, `c`), `setSlope` (`:557`, `L`), `delayExec` (`:588`, `M<ms>`), `repeatCmdSeq` (`:570`, `G`), `markRepeatStart` (`:581`, `g`). Report commands (unchainable): `?` plunger pos (`:631`), `?1`/`?2`/`?3` speeds (`:640`/`:649`/`:658`), `?4` encoder (`:667`), `?6` current port (`:675`), `?10` buffer status (`:689`). Control: `T` terminate (`:713`).

Execution-time estimation is analytic — `_calcPlungerMoveTime` (`models.py:803-848`) implements Tecan's trapezoidal-ramp equations. **Latent bug:** if the theoretical top speed exceeds cutoff but the ramp-halfstep sum is ≥ `2*top_speed`, no branch assigns `move_t` and line 848 raises `UnboundLocalError`.

Error recovery: `_syringeErrorHandler` (`models.py:723-760`) is a context manager wrapping every `sendRcv`. On error codes **7 (not initialized), 9 (plunger overload), 10 (valve overload)** it re-runs `init()` and **replays the last command** (`:752`) — a silent auto-recovery with no record beyond a `logDebug` that is off by default. All other codes reset the chain and re-raise.

---

## 4. Temperature control

`temperature_controller.py` — TE-Technology TCM-style controller, plain serial ASCII at **57600 baud, 0.5 s timeout** (`:16`), discovered by serial number (`:11-14`).

**Wire protocol** (`send_command`, `:29-35`): writes `f"{module}:{command}\r"`, reads one line. `module` is the literal channel string `'TC1'`/`'TC2'`. Guarded by a `threading.Lock` (`:17`, `:30`). Error detection is positional and brittle: `if response[:4] == 'CMD:' and response[-1] != '1' and response[-1] != '8': raise Exception` (`:33-34`) — and `response[:4]` will raise `IndexError` on an empty response (timeout).

**Commands:**
| Purpose | Command | file:line |
|---|---|---|
| read setpoint | `TCADJTEMP?` | `:39` |
| write setpoint | `TCADJTEMP=<t>` | `:49` |
| persist setpoint to EEPROM | `TCADJTEMP!` | `:56` |
| read actual temperature | `TCACTUALTEMP?` | `:60` |

**Response parsing is fixed-offset string slicing** — `float(response[14:])` for the setpoint (`:40`), `float(response[17:])` for the actual (`:62`). Any format drift silently mis-parses. The actual-temperature read swallows *all* exceptions with a bare `except:` and substitutes the **previous** value (`:61-68`), so a dead controller reports a plausible frozen temperature indefinitely.

**Readback loop.** `update_temperature` (`:71-80`) polls both channels every **1 s** in a daemon thread and invokes `temperature_updating_callback(t1, t2)`. Critically: **the thread is constructed at `:26` but `.start()` is never called** — not in this file, not in `gui.py`, not in `fluidics.py`, not in `run_sequences.py`. So `self.t1`/`self.t2` **remain 0** forever (`:22-23`). This directly breaks the stabilization wait (§7).

**TEC/TCM support:** only the two `TC1`/`TC2` channels. There is **no output-enable control** in this generation (no `TCSW`), no PID tuning, no alarm/fault readback. Added later in the sibling tree (§12).

`TCMControllerSimulation` (`:82`) returns constants: setpoint 10.0 (`:95`), actual 12.0 (`:104`) — note these differ by 2 °C, which is outside the 1 °C tolerance used by `set_temperature`, so **the simulated stabilization wait can never converge**. Its `send_command` also has a 3-arg signature (`:91`) that does not match the real class's 2-arg one.

---

## 5. Telemetry — every value read, and where it goes

### 5.1 The MCU status packet
30 bytes (`MCU_MSG_LENGTH`, `_def.py:4`), decoded by `FluidController.get_mcu_status` (`controller.py:206-341`). Layout documented at `controller.py:215-236`.

| Value | Bytes | Decode | file:line |
|---|---|---|---|
| command UID echo | 0-1 | `(msg[0]<<8)+msg[1]` | `:240` |
| command echo | 2 | raw | `:241` |
| command execution status | 3 | `COMMAND_STATUS` | `:242` |
| MCU internal program | 4 | raw | `:243` |
| bubble sensors 1 & 2 | 5 | high/low nibble | `:245` |
| selector valve positions ×5 | 6-10 | raw uint8 | `:247-251` |
| solenoid valve word D1-D16 | 11-12 | `int16` | `:253` |
| pump power | 13-14 | scaled to `TTP_MAX_PW` | `:255` |
| pressures ×4 | 15-22 | `raw_to_psi`, ±15 psi over 14 bits | `:257-268` |
| flow rates ×2 | 23-26 | `int16 / SCALE_FACTOR_FLOW` → µL/min | `:270-271` |
| elapsed time | 27 | seconds | `:272` |
| integrated volume | 28-29 | scaled to `VOLUME_UL_MAX=5000` µL | `:274` |

### 5.2 Sample rate
There is no scheduler. `get_mcu_status()` is called:
- in a **tight unbounded loop** from `wait_for_completion()` (`controller.py:194-196`) — effectively as fast as the serial port allows, with `discard_buffer=True` (`:210`) throwing away all but the newest packet;
- in a **tight loop** from `delay(dt)` (`controller.py:734-739`);
- from `tests/startup.py:38`, `:41`.

So telemetry is sampled at maximum rate *during* a command and **not at all between commands**. The comment at `controller.py:310` explicitly notes the mismatch-check block "should only be used when get_mcu_status is executed at fixed interval (< 1s)" — which never happens.

### 5.3 Where the values go
- **Into `self.recorded_data`** (`controller.py:326-339`) — a dict rebuilt wholesale on every call, i.e. **each sample overwrites the last**. Read by exactly two places, both in the broken test script: `tests/startup.py:37`, `:40`. **Nothing in `gui.py`, `run_sequences.py`, `fluidics.py`, or any operations class reads it.**
- **Returned** as `MCU_command_execution_status` — an int (`controller.py:341`). Every production caller discards it (`selector_valve.py:54/58/64`, `disc_pump.py:14/18/22`).
- **To the CSV file**, only if `log_measurements` (`controller.py:277-305`). 22 columns, header at `:167`. Timestamp format `%m/%d %H:%M:%S` — **no year, no sub-second resolution** (`:278`), so samples within the same second are indistinguishable and the file is not sortable across a year boundary.
- **To stdout**, only if `debug` (`controller.py:306-307`).

### 5.4 Explicit answer: is any telemetry PERSISTED?
**In the pinned tree's production paths: no.** The CSV writer at `controller.py:166` is the only persistence mechanism, gated on `log_measurements=True`, and the flag defaults to `False` (`controller.py:154`) at every production construction site:
- `control/fluidics.py:95` — `controller_cls(self.config["microcontroller"]["serial_number"])`
- `gui.py:696`, `gui.py:705`
- `run_sequences.py:45`, `run_sequences.py:54`

The flag is set `True` only in `tests/startup.py:10` and `tests/demo.py:6`, both of which cannot import (§10). **Therefore: pressures, flow rates, bubble-sensor states, valve positions, pump power and integrated volume are all read from the wire, decoded, formatted, and discarded.**

### 5.5 Other telemetry
- **Syringe plunger position.** `getPlungerPos()` (`models.py:631`) → `SyringePump.get_plunger_position()` (`syringe_pump.py:40-43`), normalised to 0-1. Polled by the standalone GUI at **2 Hz** (`gui.py:646`, `plunger_timer.start(500)`) purely to paint a progress bar (`gui.py:636-641`), inside a bare `except Exception: pass`. **Not polled at all by the Squid bridge.** Never persisted.
- **Syringe speeds / current port** — read once at construction (`models.py:109-112`) into `self.state`, then maintained by *simulation* (`sim_state`, `models.py:327-335`) rather than by polling, whenever `minimal_reset=True` — which is what `execute()` always passes (`syringe_pump.py:65`). So the host's belief about plunger position and port is a **projection, not a measurement**, between executions.
- **Temperature.** `self.t1`/`self.t2` (`temperature_controller.py:22-23`) — never updated because the poller thread is never started (§4). Never persisted.
- **Sensors are never initialized in production.** `INITIALIZE_PRESSURE_SENSOR`, `INITIALIZE_FLOW_SENSOR`, `INITIALIZE_BUBBLE_SENSORS` are sent only from `tests/startup.py:15-18` and `tests/demo.py:18,28,29,39`. The production init path is `CMD_SET.CLEAR` + `INITIALIZE_ROTARY` + (open chamber only) `INITIALIZE_DISC_PUMP` — see `fluidics.py:110-118`, `gui.py:714-715`. **[INFERENCE]** the pressure/flow/bubble fields in the status packet are therefore uninitialised garbage or zero during normal operation, which makes the absence of persistence somewhat moot in this generation but means adding persistence alone would not yield meaningful data.

---

## 6. Transport / controller layer

### `Microcontroller` (`controller.py:38`)
The raw link. `begin()` (`:63-73`) enumerates `serial.tools.list_ports.comports()`, matches `p.serial_number` exactly, raises `IOError("No Controller Found")` if absent (`:70`), and opens at **2 000 000 baud** with **no timeout argument** — so reads block indefinitely by default (`:71`). Announces via `print_message('Teensy connected')` (`:72`).

`send_mcu_command` (`:75-91`): COBS-encode + `0x00` terminator, write. `read_received_packet_nowait` (`:93-150`): two modes. With COBS, accumulates bytes into `self.read_buffer` until a `0x00`, then `cobs.decode`; returns `None` on a partial packet. The `discard_buffer=True` path (`:108-115`) drains until fewer than `2 * rx_buffer_length` bytes remain, then resynchronises to the next `0x00` — a **lossy latest-value-wins** read. `__del__` (`:56-61`) calls `self.serial.close()` **without a None check**, so garbage-collecting a never-`begin()`-ed instance raises.

### `FluidController` (`controller.py:153`)
Adds the command encoder (`send_command`, `:343-727` — a 380-line `if/elif` chain over `CMD_SET`), the status decoder, and optional CSV logging. Argument validation is entirely `assert` statements (e.g. `:352`, `:362`, `:527`) — **stripped under `python -O`**, at which point malformed commands would be silently truncated or mis-encoded. Unknown opcodes raise a bare `Exception("Command not recognized")` (`:723`).

`send_command_blocking` (`:729-732`) = send + `wait_for_completion`. `delay(dt)` (`:734-739`) spins on `get_mcu_status()` for `dt` seconds.

### Port discovery
- `list_controllers.py` (7 lines) — prints `p.__dict__` for every port. This is the documented workflow for finding serial numbers (`README.md`: "Connect one serial device at a time and run `list_controllers.py`").
- `transport.py:43-72` `listSerialPorts()` — platform-specific glob (`/dev/tty.*` on darwin, `/dev/tty[A-Za-z]*` on linux, `COM1..256` on win), then open/close probe.
- `transport.py:85-110` `findSerialPumps()` — probes each port with `?76` (config) and `&` (firmware version). Contains leftover debug `print('1')` / `print('2')` at `:97`, `:100`. **Unused** by any production path.
- `SERIAL_NUMBER_DEBUGGING = '11972480'` hardcoded at `controller.py:11`, used only by the test scripts.

### Simulation / mock paths
Three simulation classes, all hand-written stubs with **no shared interface or ABC**:
- `FluidControllerSimulation` (`controller.py:742-756`) — `send_command` just `sleep(1)`; `send_command_blocking` `sleep(2)`; `wait_for_completion` a no-op. **No `get_mcu_status`**, so any code path reading telemetry raises `AttributeError` in simulation.
- `SyringePumpSimulation` (`syringe_pump.py:166-235`) — see §3.1 for its two crash paths.
- `TCMControllerSimulation` (`temperature_controller.py:82-115`) — see §4.

Selection is a plain ternary in each entry point (`fluidics.py:92-93`, `gui.py:695`, `run_sequences.py:44`). `DiscPump` has **no simulation variant** — `run_sequences.py:99-100` and `gui.py:671` construct the real `DiscPump` against a simulated controller, which works only because `FluidControllerSimulation.send_command` swallows everything.

---

## 7. Sequence execution

### 7.1 How a sequence is DEFINED — CSV schema

`sample_sequences/*.csv`, 8 columns, header identical in both files:

| Column | Type | Meaning |
|---|---|---|
`sequence_name` | str | dispatch key — see below |
`fluidic_port` | int | logical selector-valve port (1-based) |
`flow_rate` | int | µL/min |
`volume` | int | µL |
`incubation_time` | int | **minutes** |
`repeat` | int | times to run this row |
`fill_tubing_with` | int | logical port to backfill tubing from; `0` disables |
`include` | int | 1 = run, 0 = skip |

Dispatch values are **string-matched, not enumerated**:
- MERFISH (`merfish_operations.py:28-33`): any name starting with `"Flow "` → `flow_reagent`; exactly `"Priming"` or `"Clean Up"` → `priming_or_clean_up`; anything else → `ValueError`.
- Open chamber (`open_chamber_operations.py:25-36`): `"Add Reagent"`, `"Clear Tubings and Add Reagent"`, `"Wash with Constant Flow"`, `"Priming"`/`"Clean Up"`, and `"Set Temperature <float>"` — **the target temperature is parsed out of the sequence name** by `float(sequence_name.split()[-1])` (`:34`).
- The Squid bridge adds `"Imaging"` as a sentinel (§8) and generates `"Flow Manually"` (`fluidics.py:242`) — which, starting with `"Flow "`, routes to `flow_reagent`.

An extra ninth column `use_ports` is read opportunistically inside a nested `try/except` (`merfish_operations.py:21-24`) and is injected only by the bridge (`fluidics.py:216`, `:233`), never present in the CSVs.

### 7.2 How a sequence is CONFIGURED — JSON schema

`sample_config/MERFISH_config.json`, `sample_config/open_chamber_config.json`. Consumed as a **raw dict** with subscript access; there is no schema, no validation, and no `config.py` in this generation.

```
microcontroller.serial_number            str
syringe_pump.serial_number               str
syringe_pump.volume_ul                   int
syringe_pump.ports_allowed               [int]
syringe_pump.waste_port                  int      (ignored — see §3.1)
syringe_pump.extract_port                int
syringe_pump.dispense_port               int|null
syringe_pump.speed_code_limit            int  0-40
selector_valves.valve_ids_allowed        [int]
selector_valves.number_of_ports          {"<valve_id>": int|null}
selector_valves.tubing_fluid_amount_to_valve_ul  {"<valve_id>": int|null}
selector_valves.reagent_name_mapping     {"port_<n>": str|null}     # 1..37
selector_valves.tubing_fluid_amount_to_port_ul   {"port_<n>": int|null}
application                              "MERFISH" | "Open Chamber"
```
Open-chamber-only keys (`open_chamber_config.json:107-114`):
```
temperature_controller.use_temperature_controller  bool
temperature_controller.serial_number               str
chamber_volume_ul                        int
tubing_fluid_amount_sv_to_sp_ul          int
tubing_fluid_amount_sp_to_oc_ul          int
```
Both port maps are padded to `port_37` with `null`s, and both valve maps to `"3"`. Nothing validates that a referenced port has a non-null amount — `get_tubing_fluid_amount_to_port` (`selector_valve.py:83`) will happily return `None`, and `merfish_operations.py:84` relies on the falsiness of `None` to skip it.

### 7.3 How it is EXECUTED

`ExperimentWorker` (`experiment_worker.py:4`). Constructed with `(experiment_ops, df, config, callbacks)`, immediately computes a time estimate and fires `on_estimate` **from the constructor** (`:26-27`).

`run()` (`:69-96`) — the whole execution model:
```
for index, seq in self.sequences.iterrows():        # :72  DataFrame
    for r in range(seq['repeat']):                  # :73
        update_progress(index, current_sequence, "Started")
        experiment_ops.process_sequence(seq)        # :77  blocking
        _check_abort()                              # :78
        if seq['incubation_time'] > 0:
            update_progress(..., "Incubating")
            wait_for_incubation(seq['incubation_time'])
        update_progress(..., "Completed")
finally: on_finished()                              # :96
```

**Callback / progress model.** Four callbacks, dispatched through `_call_callback` (`:29-32`) which silently no-ops if a key is absent or `None`:
| Key | Signature | Fired |
|---|---|---|
`on_estimate` | `(time_to_finish, n_sequences)` | constructor, `:27` |
`update_progress` | `(index, sequence_num, status)` | `:76`, `:81`, `:83` — statuses `"Started"`, `"Incubating"`, `"Completed"` |
`on_error` | `(message: str)` | `:86`, `:89`, `:94` |
`on_finished` | `()` | `:96`, in `finally` |

The docstring at `:16` names the estimate callback `'estimate_time'`, but the code uses `'on_estimate'` — a documentation/code mismatch.

**Abort path.** `abort()` sets a plain bool (`:61-62`). `_check_abort` (`:64-67`) raises `AbortRequested` **and clears the flag first** (`:66`) — so the abort is consumed by whichever check sees it, and a second concurrent wait would not see it. Checks happen (a) once after each `process_sequence` returns (`:78`) and (b) every 2 seconds during incubation (`:56-59`, a `for i in range(total_time): time.sleep(1)` loop). **There is no abort check *inside* `process_sequence`** in the worker; the operations classes instead poll `self.sp.is_aborted` between steps (`merfish_operations.py:54`, `:63`, `:88`, `:91`, `:97`; `open_chamber_operations.py` has none in the pinned version). `DiscPump.aspirate`'s `time.sleep` (`disc_pump.py:12`) is uninterruptible.

**Error path.** Two nested `try`s. The inner one (`:74-91`) catches `AbortRequested` → `on_error("Operation aborted by user")` → **`return`** (`:87`), and catches bare `Exception` → `on_error(f"Error processing sequence {index} (repeat {r+1}): {str(e)}")` → **`return`** (`:91`). Both abandon the run. Operations wrap their own failures in `OperationError` with a message string (`merfish_operations.py:68`, `:101`; `open_chamber_operations.py:70`, `:104`, `:135`). **Every traceback is discarded at `str(e)`** — this is the single biggest observability loss in the sequence layer.

**`get_time_to_finish` is inverted** (`experiment_worker.py:34-52`). The condition is `if seq['sequence_name'].startswith("Set Temperature")` → apply the *volume/flow-rate* formula; `else` → a flat 60 s. That is backwards: temperature sequences get the flow estimate and every actual flow gets 60 s. Worse, the taken branch dereferences `self.config['selector_valves']['tubing_fluid_amount_ul']` (`:42`) — **a key that exists in neither sample config** (they have `tubing_fluid_amount_to_valve_ul` and `tubing_fluid_amount_to_port_ul`). So any `"Set Temperature"` row with a truthy `fill_tubing_with` raises `KeyError` **in the `ExperimentWorker` constructor**, before any hardware moves. Fixed in the sibling tree (§12).

### 7.4 Operations — the fluidic primitives

**`MERFISHOperations`** (`merfish_operations.py`), flow-cell:
- `flow_reagent(port, flow_rate, volume, fill_tubing_with_port)` (`:43`) — open port, extract `volume`, execute; then optionally open the fill port and extract `get_tubing_fluid_amount_to_valve(...)` to push the reagent to the sample.
- `priming_or_clean_up(port, flow_rate, volume, use_ports)` (`:70`) — iterate every logical port (optionally filtered by `use_ports`), extract that port's tubing volume, then a final extract of `volume` from `port`.
- `_empty_syringe_pump_on_full(volume)` (`:35`) — pre-emptive dump to waste at 95% capacity.

**`OpenChamberOperations`** (`open_chamber_operations.py`):
- `clear_and_add_reagent` (`:38`), `add_reagent` (`:72`), `wash_with_constant_flow` (`:106`) — multi-step choreographies coordinating the syringe, the selector valve and the disc pump, with volumes bounded by `chamber_volume_ul` (`:44`, `:77`).
- `priming_or_clean_up` (`:137`) — **a stub that unconditionally raises** `OperationError("priming_or_clean_up not implemented")`.
- `set_temperature(target, timeout=300)` (`:141`) — sets both channels, then busy-waits on `self.tc.t1`. **Three defects:** (a) the convergence test is `if abs(self.tc.t1 - target) <= 1 and abs(self.tc.t1 - target):` (`:147`) — the second clause is a truthiness test on a float, so it is *false* exactly when the temperature is perfectly on target, and channel 2 is never checked; (b) `self.tc.t1` is never updated because the poller thread is never started (§4), so it stays 0 and the loop can only ever exit via the timeout at `:149-150`; (c) the loop has **no sleep**, so it spins at 100% CPU for the full 300 s before raising `TimeoutError`.

### 7.5 Entry points

`run_sequences.py` — headless CLI (`--path`, `--config`, `--simulation`). Reads the CSV with pandas, filters `include == 1` (`:86`), builds the hardware, runs the worker on a thread, joins. Callbacks are four `print()` functions (`:68-78`). **Three bugs:**
- `:51` in the simulation branch reads `config['use_temperature_controller']` (top-level) whereas the hardware branch at `:60` correctly reads `config['temperature_controller']['use_temperature_controller']` → `KeyError` in simulation whenever a `temperature_controller` block exists.
- `initialize_hardware` returns only `(controller, syringePump)` (`:66`), so the `temperatureController` built at `:52`/`:61` is **discarded**, and `OpenChamberOperations` is constructed without it (`:100`) → `self.tc` is `None` → every `Set Temperature` row silently does nothing (`open_chamber_operations.py:142`).
- `:117` `if thread:` inside the `except` block references `thread`, which is unbound if the failure occurred before `:110` → `NameError` masking the real error.

---

## 8. Integration with the rest of the system

### `software/control/fluidics.py` — the `Fluidics` facade (323 lines)

Imports the submodule by **`sys.path` mutation**: `sys.path.append("fluidics_v2/software")` at `fluidics.py:6` — a **relative** path, so the process CWD must be `software/`. This is the entire integration seam.

**What it wraps.** Everything: it owns the controller, syringe pump, selector valve system, disc pump, temperature controller, the operations object and the worker (`fluidics.py:46-53`).

**Public API.**
| Method | file:line | Purpose |
|---|---|---|
`__init__(config_path, simulation, worker_callbacks, log_callback)` | `:22` | loads config only; no hardware |
`initialize()` | `:67` | hardware + control objects |
`load_sequences(path)` | `:129` | read CSV, coerce numerics to `Int64`, filter, validate, locate the `Imaging` split |
`priming(ports, last_port, volume_ul, flow_rate=5000)` | `:203` | synthesises a 1-row `Priming` DataFrame with `use_ports` |
`clean_up(ports, last_port, volume_ul, repeat, flow_rate=10000)` | `:221` | same for `Clean Up` |
`manual_flow(port, flow_rate, volume_ul)` | `:238` | synthesises `Flow Manually` |
`empty_syringe_pump()` | `:254` | dump to waste, blocking on the caller's thread |
`run_before_imaging()` / `run_after_imaging()` | `:260` / `:267` | run the pre/post slices |
`run_sequences(df)` | `:274` | new `ExperimentWorker` on a new `threading.Thread` |
`wait_for_completion()` | `:291` | `thread.join()` |
`emergency_stop()` | `:280` | `syringe_pump.abort()` + `worker.abort()` + latch |
`reset_abort()` | `:288` | clears the pump latch |
`update_port(index)` | `:296` | rewrites `fluidic_port` for `Flow Probe` rows |
`set_rounds(rounds)` | `:308` | stores the port list, clears the e-stop latch |
`close()` | `:313` | `syringe_pump.close(True)` |

**The `Imaging` sentinel.** `load_sequences` keeps rows where `include == 1` **or** `sequence_name == "Imaging"` (`:140`), validates that there is **exactly one** (`:168-174`), then splits the frame into `slice(0, imaging_idx)` and `slice(imaging_idx+1, len)` (`:146-153`). The sentinel row is therefore never passed to `process_sequence` — which is essential, because `MERFISHOperations` would reject it (`merfish_operations.py:33`).

**Validation.** `_validate_sequences` (`:156-184`) is the only real input validation anywhere in the fluidics stack: it whitelists sequence names by application (`:158-166`) and range-checks each numeric field via `_validate_int_field` (`:186-201`). Note `use_ports` is **not** in the validated field list, so the bridge's own injected column passes through untouched.

**Two live bugs in the facade:**
- `get_syringe_pump_volume()` (`:127`) returns `self.syringe_pump.volume_ul` — but `SyringePump` sets `self.volume`, not `volume_ul` (`syringe_pump.py:28`). This raises `AttributeError`. (`_validate_sequences:180` correctly uses `.volume`.) No caller was found, so it is latent.
- `run_before_imaging`/`run_after_imaging` call `self.log_callback(...)` unconditionally (`:264`, `:271`), and `log_callback` defaults to `None` (`:63`). It is only assigned by the GUI widget (`widgets.py:9931`). **[INFERENCE]** a headless/scripted `Microscope` with `RUN_FLUIDICS=True` but no `FluidicsWidget` would raise `TypeError: 'NoneType' object is not callable` on the first acquisition timepoint.
- `update_port` (`:296`) masks on `sequence_name == "Flow Probe"` and indexes `self.port_list[index]` (`:305-306`). `port_list` is `None` until `set_rounds` is called (`:38`, `:309`), and `"Flow Probe"` is not a name the sample CSVs use.

### Who calls it

**Construction:** `control/microscope.py:176-177` — gated on `control._def.RUN_FLUIDICS`, which is **`False` by default** (`control/_def.py:1262`), with `FLUIDICS_CONFIG_PATH = "./merfish_config/MERFISH_config.json"` (`_def.py:1263`). Attached as `microscope.addons.fluidics` (`microscope.py:219`, `:246`).

**GUI wiring** (`control/gui_hcs.py`): `FluidicsWidget` is created at `:1025` under `if RUN_FLUIDICS`, added as an image-display tab at `:1270`, and `MultiPointWithFluidicsWidget` as a record tab at `:1280`. Signals: acquisition-start → `fluidicsWidget.set_acquisition_running` (`:1484-1485`), and `fluidics_initialized_signal` → `multiPointWithFluidicsWidget.init_fluidics` (`:1487`). Teardown at `:2949-2955`.

**`FluidicsWidget`** (`control/widgets.py:9920-10287`) is the operator surface:
- takes the `Fluidics` object, installs `log_callback = self.log_message_signal.emit` (`:9931`) and the four worker callbacks (`:9096-9103`).
- Buttons: Initialize (`:10087`), Load Sequences (`:10115`), Prime (`:10136`), Clean Up (`:10150`), Manual Flow (`:10165`, MERFISH only), Empty Syringe Pump (`:10179`), Emergency Stop (`:10186`), Save Log (`:10278`).
- It **swaps callback sets around manual operations** (`set_manual_control_callbacks` at `:10105`, restored via `set_sequence_callbacks` at `:10148`/`:10163`/`:10177`) — a race-prone pattern, since the swap-back happens immediately after `priming()` spawns its thread rather than on completion.
- `update_progress` (`:10234`) drives table highlighting and emits a log line. `on_finish` (`:10238`) re-enables controls and calls `fluidics.reset_abort()`.
- **Port index UI is hardcoded**: `setCurrentIndex(25 - 1)` for the fill-tubing combos (`:9967`, `:9986`), and `get_port_list` hardcodes the valid range as **1-28** (`:10213`, `:10221`) rather than deriving it from the config.

**Acquisition wiring** (`control/core/multi_point_worker.py:503-519`) — the scheduler-adjacent path:
```
if self.fluidics and self.use_fluidics:
    self.fluidics.update_port(self.time_point)      # :504
    self.fluidics.run_before_imaging()              # :506
    self.fluidics.wait_for_completion()             # :507
    if self.abort_requested_fn(): break             # :509-511
    run_single_time_point()                         # :514
    self.fluidics.run_after_imaging()               # :518
    self.fluidics.wait_for_completion()             # :519
```
`use_fluidics` is threaded through `AcquisitionParameters` (`multi_point_utils.py:56`), set by `MultiPointController.set_use_fluidics` (`multi_point_controller.py:434`), and recorded into the acquisition YAML (`multi_point_controller.py:150-151`). One fluidics "round" per timepoint.

**Scheduler / MCP:** the `WorkflowRunner` (`control/workflow_runner.py`) does **not** touch `Fluidics` — it shells out to arbitrary external scripts and merely *mentions* fluidics as an example use case (`workflow_runner.py:39`, `widgets_workflow.py:75-116`, `docs/workflow-runner.md:135`). **`mcp_microscope_server.py` does not reference fluidics at all** (verified: it is absent from `grep -rln fluidics --include='*.py'`). So the fluidics stack is reachable only from the Qt GUI and from `MultiPointWorker`.

---

## 9. Logging and observability

### Which logger
**None, in the fluidics tree.** The only `logging` usage is `tecancavro/models.py:9,121-127` — `logging.getLogger('XCaliburD')` with a `FileHandler` at `<debug_log_path>/xcaliburd_debug.log`, created **only** inside `initDebugLogging`, which is called **only** when `debug=True` (`models.py:97-98`). `SyringePump` passes `debug=debug` with a default of `False` (`syringe_pump.py:12`, `:26`) and `debug_log_path='.'` (`:27`), and **no caller ever passes `debug=True`** (`fluidics.py:96`, `gui.py:697/706`, `run_sequences.py:46/55`). So `logCall` (`models.py:129`) and `logDebug` (`models.py:135`) — which instrument *every single pump operation* — are all dead at runtime.

Note this logger also has no propagation control and would attach a second `FileHandler` on every re-instantiation.

By contrast the Squid side does have a real logger: `squid.logging.get_logger` in `widgets.py:9927`, used at `widgets.py:10276`. Everything the operator sees in the Fluidics tab therefore *does* reach Squid's logger — but only the already-stringified summary, and only for messages that pass through `log_status`.

### `print()` sites — exact counts (pinned tree)

| File | count |
|---|---|
`tests/startup.py` | 24 |
`tests/demo.py` | 24 |
`fluidics/control/controller.py` | 6 |
`run_sequences.py` | 5 |
`list_controllers.py` | 3 |
`fluidics/control/temperature_controller.py` | 3 |
`fluidics/control/syringe_pump.py` | 3 |
`fluidics/control/tecancavro/transport.py` | 2 |
`fluidics/control/selector_valve.py` | 2 |
`gui.py` | 1 |
`fluidics/open_chamber_operations.py` | 1 |
`fluidics/merfish_operations.py` | 1 |
`fluidics/control/disc_pump.py` | 1 |
| **Total** | **76** |
| **Total excluding `tests/`** | **28** |

Plus 5 more in the Squid bridge itself — the four default `worker_callbacks` lambdas (`control/fluidics.py:58-61`) and `print(self.available_port_names)` (`control/fluidics.py:88`).

Notable individual sites:
- `selector_valve.py:17` — `print("open", self.id, port)`: the **only** record that a valve moved. Unlabelled, untimestamped, and it prints the *physical* valve id and port, not the logical port the operator selected.
- `merfish_operations.py:13` / `open_chamber_operations.py:14` — `print(sequence)` dumps a whole pandas Series (multi-line) for every sequence.
- `temperature_controller.py:80` and `:114` — `print("Temperature read callback failed")`, swallowing a `TypeError` with no detail.
- `transport.py:97`, `:100` — leftover `print('1')` / `print('2')`.
- `controller.py:13-17` `print_message()` is the **only** timestamp-prefixed output helper in the tree, and it is used exactly once (`controller.py:72`).

### What reaches a file
1. **`~/Downloads/Fluidic Controller Logged Measurement_<ts>.csv`** — the 22-column telemetry stream. Requires `log_measurements=True`; never enabled in production (§5.4). Flush every 500 rows (`controller.py:303-305`).
2. **`./xcaliburd_debug.log`** — every pump call + raw command strings + responses. Requires `debug=True`; never enabled (above).
3. **Operator-triggered log export** — `FluidicsWidget.save_log` (`widgets.py:10278-10287`) writes the `QTextEdit` contents to a chosen path. Manual, post-hoc, and only the summary strings.
4. **Squid's own logger** — `widgets.py:10276` mirrors each status line into `squid.logging`, which is the only *automatic* durable capture of any fluidics event. It is limited to what `log_status` is called with.

### What is lost
- Every MCU status packet, including all pressures, flow rates and bubble-sensor states (§5.4).
- Every command's execution status — encoded, transmitted, decoded, returned, discarded (`selector_valve.py:54/58/64`, `disc_pump.py:14/18/22`).
- Every valve-move confirmation (there is none to lose — §2).
- Every exception traceback: `str(e)` at `experiment_worker.py:90`, `:94` and in all four `OperationError` wrappers.
- Every syringe-pump command and response (the `logCall`/`logDebug` instrumentation is inert).
- Every auto-recovery event: `_syringeErrorHandler` (`models.py:723-760`) can silently re-initialise the pump and **replay the last command** with no durable record.
- All timing: no operation start/end timestamps are recorded anywhere. The `exec_time` estimate is computed (`models.py:289`) and used only to size a `sleep`.
- Correlation: there is no run id, sequence id or experiment id on any output line. `cmd_uid` exists on the wire (`controller.py:349`) but appears only in the CSV that is never written.
- All standalone-GUI output goes to stdout, which for a Qt app launched from a desktop entry is discarded.

---

## 10. Tests and docs

**`tests/demo.py` (124 lines)** — sequential hardware smoke test: CLEAR → bubble sensors → 2 pressure sensors → flow sensor → solenoid valves (blink D4 high/low) → rotary valves 0 and 1, move valve 1 to port 5 then back to 1. Reads packets in `while time.time() <= tstop` windows and prints them. The disc pump block (`:96-122`) is **entirely commented out**.

**`tests/startup.py` (120 lines)** — the most complete exercise of the MCU's closed-loop features that exists. `initialize_device` (`:12-28`) with a **2-attempt retry on disc-pump init** (`:23-27`). Optional pressure/vacuum test (`:30-43`, gated `DO_PRESSURE_VACUUM_TEST = False`). Then a full fluid cycle: clear lines → recalibrate bubble sensors → vent → load to sensor → one of four control strategies selected by the module-level constant `CTRL` (`:8`; `"open"`, `"bb"`, `"press_pid"`, `"bb/flow"`) → eject into open chamber → withdraw → reset.

**Both files are broken.** They import `from control.controller import FluidController` (`demo.py:1-3`, `startup.py:1-3`), but the package is `fluidics.control.controller` — there is no top-level `control/` package in `fluidics_v2/software/`. **Neither file can be imported or run** without a CWD of `software/fluidics/` or a path hack. They are the *only* consumers of `log_measurements=True`, `debug=True`, `recorded_data`, and the entire closed-loop command set.

**What is tested:** nothing, automatically. There is **no pytest suite, no CI config, no `pyproject.toml`, no requirements file, and no test that runs without hardware** — despite three simulation classes existing.

**What is untested:** all of it. Specifically the highest-risk logic: `SelectorValveSystem.open_port`'s logical→physical translation (`selector_valve.py:45`), `flow_rate_to_speed_code`'s binary search (`syringe_pump.py:122`), `_ulToSteps` (`models.py:850`), `_calcPlungerMoveTime` (`models.py:803`), the `TecanAPI` checksum (`tecanapi.py:108`), the 30-byte status decoder (`controller.py:206`), the ~380-line command encoder (`controller.py:343`), and every abort path.

**Docs:** `README.md` (13 lines) — how to run MERFISH sequences, the `fill_tubing_with` convention, and four config keys. It documents a key named **`"tubing_fluid_amount_ul"`** that does not exist in either sample config (they use `tubing_fluid_amount_to_valve_ul`) — matching the same wrong key that breaks `experiment_worker.py:42`. No architecture doc, no protocol doc, no CHANGELOG, no `CLAUDE.md`.

---

## 11. Dead code, stubs, unfinished paths

**Explicit stubs / not-implemented:**
- `OpenChamberOperations.priming_or_clean_up` (`open_chamber_operations.py:137-138`) — raises `OperationError("priming_or_clean_up not implemented")`. Reachable from the sample CSV schema and from the Squid GUI's Prime/Clean Up buttons in Open Chamber mode.
- `FluidControllerSimulation` has no `get_mcu_status` (`controller.py:742-756`).
- `DiscPump` has no simulation counterpart.

**Unreachable / never-called code:**
- The **entire closed-loop control surface**: `INITIALIZE_PRESSURE_SENSOR`, `INITIALIZE_FLOW_SENSOR`, `INITIALIZE_BUBBLE_SENSORS`, `INITIALIZE_VALVES`, `INITIALIZE_BANG_BANG_PARAMS`, `INITIALIZE_PID_PARAMS`, `SET_SOLENOID_VALVES`, `SET_SOLENOID_VALVE`, `BEGIN_CLOSED_LOOP`, `STOP_CLOSED_LOOP`, `CLEAR_LINES`, `LOAD_FLUID_TO_SENSOR`, `LOAD_FLUID_VOLUME`, `UNLOAD_FLUID_VOLUME`, `VENT_VB0`, `VOL_INTEGRATE_SETTING`, `REMOVE_ALL_MEDIUM`, `DELAY_MS`, `EJECT_MEDIUM` — encoders exist at `controller.py:369-720` (~350 lines), callers exist only in the two broken test scripts. The production path uses exactly 4 opcodes: `CLEAR`, `INITIALIZE_ROTARY`, `SET_ROTARY_VALVE`, `INITIALIZE_DISC_PUMP`, `SET_PUMP_PWR_OPEN_LOOP`.
- `VALVE_POSITIONS` (`_def.py:74-82`) — 8 solenoid bit patterns, used only by `tests/startup.py`.
- `MCU_CONSTANTS` PID/bang-bang/medium constants (`_def.py:15-40`) — likewise.
- `FluidController.delay()` (`controller.py:734-739`) — no callers.
- `FluidController.send_command_blocking` (`controller.py:729`) — no production callers (only the test scripts).
- `Microcontroller.tx_buffer_length` (`controller.py:50`) — never used; commands are not padded.
- `SelectorValveSystem.PORTS_PER_VALVE = 10` (`selector_valve.py:23`) — never read; port counts come from config.
- `SelectorValveSystem.port_to_reagent` (`selector_valve.py:39`) — no callers.
- `SyringePump.set_wait` (`syringe_pump.py:54`) — no callers.
- `TecanAPINode` (`transport.py:199-292`, 94 lines) — HTTP-bridge transport "tailored for the ARC GT sequencing platform". Contains Python-2 `.decode('hex')` (`:247`) and `fdurl.fp._sock.fp._sock.close()` (`:287`); **cannot run on Python 3**. Still exported by `tecancavro/__init__.py:2`.
- `TecanAPISerial.findSerialPumps` (`transport.py:85-110`) — no callers; contains debug prints.
- `XCaliburD.primePort` (`models.py:227-269`) — uses Python-2 `xrange` (`:247`) → `NameError`. Dead.
- `XCaliburD.haltExec` (`models.py:599-618`) — references an undefined name `input_sig` (`:616`, `:617`) instead of the parameter `input_pin` → `NameError` on any call. Dead.
- `XCaliburD.extractToWaste` (`models.py:170-225`), `getEncoderPos` (`:667`), `getBufferStatus` (`:689`), `setSlope` (`:557`), `repeatCmdSeq` (`:570`), `markRepeatStart` (`:581`), `init` (`:145`, called only from the error handler) — no production callers.
- `_def.py:1` `import numpy as np` is used only for `ILIM_MAX` (`:28`).
- `controller.py:7` `from zlib import crc32` — wait, that is `temperature_controller.py:7`: `from zlib import crc32`, **imported and never used**.
- `experiment_worker.py:2` `import pandas as pd` — unused (the DataFrame arrives pre-built).
- `open_chamber_operations.py:1` imports `sleep, time`; `AbortRequested` (`:2`) is imported and never used in both operations modules.
- `gui.py:2` `import csv`, `gui.py:12` `Q_ARG`/`QMetaObject`/... — partially unused.
- `SERIAL_NUMBER_DEBUGGING` (`controller.py:11`) — hardcoded serial number, test-only.
- `MERFISHOperations.speed_code_limit` (`merfish_operations.py:10`) — assigned, never read.
- `ManualControlWidget.closeEvent` (`gui.py:654-657`) references `self.position_timer`, which does not exist (the attribute is `plunger_timer`, `gui.py:420`) → `AttributeError` on close.
- The command/UID mismatch fault detector (`controller.py:311-323`) — commented out, along with the `T_DIFF_COMPUTER_MCU_MISMATCH_FAULT_THRESHOLD_SECONDS` constant (`_def.py:7`) it would use.

**Unfinished, marked by TODO:**
`experiment_worker.py:37` (per-sequence time calculation), `open_chamber_operations.py:13` (disc-pump `time`/`power` field, "after moving to YAML"), `open_chamber_operations.py:81` (volume-ordering assumption), `syringe_pump.py:129` (move to utils), `gui.py:122` ("use YAML for sequences"), `gui.py:197`, `gui.py:302`, `gui.py:504`, `gui.py:687` (integrate temperature UI), `control/fluidics.py:255`, `widgets.py:10106`.

---

## 12. Divergence from the sibling tree

Compared against `/Users/jamie.zaikov/Projects/Squid/fluidics/` (`Cephla-Lab/Squid-Fluidics`, tip `25ce11b`, 2026-05-13). Diff line counts for the shared modules:

| Module | diff lines |
|---|---|
`fluidics/control/_def.py` | **0 (identical)** |
`fluidics/control/tecancavro/*` (all 5) | **0 (identical)** |
`list_controllers.py` | **0 (identical)** |
`fluidics/control/syringe_pump.py` | 30 |
`fluidics/control/disc_pump.py` | 45 |
`fluidics/control/controller.py` | 79 |
`fluidics/merfish_operations.py` | 108 |
`fluidics/experiment_worker.py` | 123 |
`fluidics/control/selector_valve.py` | 133 |
`run_sequences.py` | 168 |
`fluidics/control/temperature_controller.py` | 280 |
`fluidics/open_chamber_operations.py` | 340 |
`gui.py` | 1043 |

**The protocol layer has not moved.** `_def.py` and the whole `tecancavro/` stack are byte-identical. Every bug listed in §3.3 and §11 for the Tecan driver — the unreachable `SyringeTimeout`, `haltExec`'s `NameError`, `primePort`'s `xrange`, `_calcPlungerMoveTime`'s unbound `move_t`, dead `TecanAPINode` — **is still present at HEAD**. The staleness is in the application layer, not the driver.

### Bug fixes and behaviour changes in the shared modules

**`selector_valve.py` — valve moves are now confirmed.** The single most significant change.
```
# sibling selector_valve.py:18-27
def open(self, port):
    self.fc.send_command(CMD_SET.SET_ROTARY_VALVE, self.id, port)
    self.fc.wait_for_completion()
    current_position = self.get_current_position()
    if current_position != port:
        raise RuntimeError(f"current position is {current_position}; expected {port}")
    self.position = port

def get_current_position(self):
    data = self.fc.get_mcu_status()
    return data['selector_valves_pos'][self.id]
```
vs pinned `selector_valve.py:16-19` (send, assign, return). The commit trail is explicit: `309831e "feat: rotary valve: add retry and block until position is reached"`, `e2f065a "break wait if valve didn't move (wrong pos) and try setting pos again"`, `20e282b "rotary valve error handling"`. Also fixed: the `i`-vs-`valve_id` bug (pinned `:33` → sibling uses `valve_id`), and `name_mapping` is now `.get()`-based so a missing port name no longer raises `KeyError` (pinned `:88` would).
*Behaviour change:* the sibling initialises **all** valves to port 1 (`6812350 "open port 1 on init"`) and sets `current_port = 1`, where the pinned tree parks non-terminal valves on pass-through and seeds `current_port = 19`.

**`controller.py` — `get_mcu_status` changed contract.** Pinned returns `MCU_command_execution_status: int` and can return `None` (`:341`, `:211-212`). Sibling **blocks until a packet arrives** (`while msg is None: msg = self.read_received_packet_nowait(...)`) and **returns `self.recorded_data`** — the whole telemetry dict. `wait_for_completion` was adapted accordingly. This is what makes valve readback possible. `FluidControllerSimulation` gained a `get_mcu_status` and a mutable `selector_valves_pos` model (`23f2854 "fix simulation mode get rotary valve status"`).
**Note for the logging audit: the sibling still does not persist telemetry.** The CSV writer is unchanged and still gated on the same default-`False` flag.

**`syringe_pump.py`** — two fixes: `wait_for_stop` now breaks on `is_aborted` (part of `6cd52f7 "improve abort handling"`), and `SyringePumpSimulation.dispense_to_waste` gained `speed_code=None` (`a5761bd "fix simulation mode speed code default"`), fixing the simulation `TypeError` in §3.1.

**`disc_pump.py`** — `time.sleep(time_s)` replaced by `self._abort_event.wait(time_s)` with `abort()`/`reset_abort()` and `_is_started` tracking. The uninterruptible aspirate is fixed.

**`experiment_worker.py`** — the inverted `get_time_to_finish` branch is **corrected** (`if seq['type'] == "set_temperature"` gets the flat estimate, everything else the flow calculation), the phantom `tubing_fluid_amount_ul` key is replaced by `config.reagent_selection.common_tubing_fluid_amount_ul`, `abort_requested: bool` became a `threading.Event`, `wait_for_incubation` became a single interruptible `_abort_event.wait(total_seconds)`, and the self-clearing `_check_abort` is gone. Sequences are now `list[dict]` iterated with `enumerate`, not a DataFrame with `iterrows()`.

**`temperature_controller.py`** — near-total rewrite (280 diff lines). 1-or-2 channel support with 1-based integer channel addressing (`_module(channel)` → `"TC1"`), list-based `target_temperatures`/`actual_temperatures`, **new TEC output-enable control** (`TCSW?` / `TCSW=<0|1>`, commits `ac83d07` and the follow-up fix `25ce11b "write TCSW (not TCOE) for output enable"`), `close()` that actually joins the poller thread, `abort()`/`reset_abort()`, configurable `tolerance_celsius` and `stabilization_timeout_seconds`, bare `except:` narrowed to `except ValueError`, and the unused `from zlib import crc32` removed. The simulation now makes `set_target_temperature` immediately update the actual reading so the stabilization loop terminates. Commit `700c10c "Support temperature controller in Flow Cell mode (1- or 2-channel TCM)"`.
The stabilization wait itself moved into a new shared `sequence_utils.set_temperature(tc, target)` which sleeps 1 s per iteration, checks `tc.is_aborted`, checks **all** channels, and raises `OperationError` on timeout — fixing all three defects in pinned `open_chamber_operations.py:141-152`.

**`merfish_operations.py`** — dispatch moved from `sequence_name` strings to a `type` discriminator; `set_temperature` support added for flow cells; priming now dispenses to waste first and after each port, and sleeps 1 s per port to let flow stabilise (`454b006 "sleep during priming for flow cells"`); the `i != port` skip was removed so the final port is primed too (`582ad87 "prime all ports including the final port"`).

**`open_chamber_operations.py`** — config values cached in `__init__`; `type`-based dispatch; abort checks (`if self.sp.is_aborted: return`) inserted between **every** step, where the pinned version has none; `_empty_syringe_pump_on_full` added (it existed only in MERFISH before); `priming_or_clean_up` **implemented** (no longer a raising stub) with a `clean_up=True` variant (`be1f7a7 "clear aspiration tubing during clean up for open chamber"`).

**`run_sequences.py`** — rewritten around `load_config()` and the sequence loader; the pinned tree's dropped `temperatureController` and unbound-`thread` bugs are gone (`b9aa006 "Fix bugs in run_sequences.py and gui.py config handling"`).

**`gui.py`** — largest diff. CSV table replaced by a YAML tree editor (`d868f1b`), manual-control tab disabled while sequences run (`0aa8376`).

### New modules in the sibling tree

- **`fluidics/control/config.py` (183 lines)** — a **pydantic** schema (`FluidicsConfig`, `MicrocontrollerConfig`, `SyringePumpConfig`, `SelectorValvesConfig`, `ReagentSelectionConfig`, `SamplesConfig`, `TemperatureControllerConfig`) with field constraints (`volume_ul: int = Field(gt=0)`, `speed_code_limit: Field(ge=0, le=40)`) and a cross-field validator checking that `number_of_ports` / `tubing_fluid_amount_to_valve_ul` keys match `valve_ids`. Includes `convert_legacy_config(old: dict)` to migrate the pinned JSON, and `load_config(path)` which auto-converts a `.json` path to `.yaml` on first use. **Replaces** raw `json.load` + subscript access. Commit `803a31a`.
- **`fluidics/sequences.py` (243 lines)** — pydantic discriminated-union sequence models keyed on `type`, with `APPLICATION_SEQUENCES` registries and `get_included_sequences()`. **Replaces** the CSV + string-matched `sequence_name` dispatch. Commit `adaf613`.
- **`fluidics/sequence_utils.py` (35 lines)** — shared `set_temperature(tc, target)` (quoted in full above).
- **`server.py` (404 lines)** — a **FastAPI REST API** so external orchestrators (the docstring names n8n) can drive the stack: `GET /health`, `GET /config`, `GET /status`, `POST /runs` (202 + `run_id`), `GET /runs`, `GET /runs/{id}`, `POST /runs/{id}/abort`. One run at a time, HTTP 409 on conflict. Optional `X-API-Key` auth via a `FLUIDICS_API_KEY` env var. Reuses `run_sequences.initialize_hardware` so CLI and API stay in sync. Has a `sensor_status()` method — **the first consumer of `recorded_data` outside a test script**.
- **`convert_config.py` (48 lines)** — CLI wrapper around `convert_legacy_config`.

### Config / sequence format migration

**Config: JSON → YAML v2.0.** Structure was reorganised, not just reserialised:
| Pinned JSON | Sibling YAML v2.0 |
|---|---|
| *(none)* | `config_version: '2.0'` |
`selector_valves` (top level) | nested under `reagent_selection.selector_valves` |
`valve_ids_allowed` | `valve_ids` |
`reagent_name_mapping` | `name_mapping` (nulls/empties stripped) |
`tubing_fluid_amount_to_port_ul` | `tubing_fluid_amount_ul` |
`number_of_ports: {"0": 10}` (**string** keys, null-padded) | `{0: 10}` (**int** keys, nulls dropped) |
`tubing_fluid_amount_to_valve_ul: {0: 800, 1: 1000, 2: 1140}` | `{0: 0, 1: 200, 2: 340}` + `common_tubing_fluid_amount_ul: 800` — the shared leg was **factored out** |
`tubing_fluid_amount_sp_to_oc_ul` | `sample_selection_inlet.common_tubing_fluid_amount_ul` |
`chamber_volume_ul` | `samples.chamber_volume_ul` |
`temperature_controller.use_temperature_controller: bool` | presence of the block implies enabled; gains `channels`, `tolerance_celsius`, `stabilization_timeout_seconds` |
`application: "MERFISH"` | `application: "Flow Cell"` — **the value was renamed** |

**Sequences: CSV → YAML.** From 8 positional columns with string-matched names to a `sequences:` list of typed dicts:
```yaml
sequences:
  - type: priming            # was sequence_name: Priming
    fluidic_port: 10
    flow_rate: 5000
    volume: 2000
  - type: flow_reagent       # was "Flow Reagent"
    fluidic_port: 2
    flow_rate: 5000
    volume: 2000
    incubation_time: 3
    fill_tubing_with: 25
```
`include` and `repeat` became optional-with-defaults; `"Set Temperature 50"` became `{type: set_temperature, temperature: 50}`, ending the parse-the-target-out-of-the-name hack. Type names: `priming`, `clean_up`, `flow_reagent`, `set_temperature`, `add_reagent`, `clear_and_add_reagent`, `wash_constant_flow`.

### Logging: the sibling tree did NOT fix this

| | pinned | sibling |
|---|---|---|
`print()` total | **76** | **100** |
`logging.getLogger` calls | 1 (`tecancavro/models.py:121`, inert) | 1 (`tecancavro/models.py:121`, inert) |
telemetry persistence | gated, never enabled | gated, never enabled |

Per-file `print()` counts for the shared modules are essentially unchanged (`controller.py` 6→6, `selector_valve.py` 2→2, `syringe_pump.py` 3→3, `disc_pump.py` 1→1, `merfish_operations.py` 1→1, `open_chamber_operations.py` 1→1, `temperature_controller.py` 3→**5**, `gui.py` 1→**4**). **Upgrading the submodule pin would not improve logging** — it would improve *correctness* (valve confirmation, abort handling, config validation, temperature control) while leaving the observability gap exactly as wide, and slightly wider in absolute `print()` count.

### Also present in the sibling, absent from the pin
- `firmware/` — the Teensy 4.1 sources: `controller_teensy41.ino`, `RheoLink.{h,cpp}` (rotary valves), `TTP.{h,cpp}` (disc pump), `SLF3X.{h,cpp}` (flow sensor), `SSCX.{h,cpp}` (pressure), `OPX350.{h,cpp}` (bubble sensor), `NXP33996.{h,cpp}` (solenoid bank), `AutoPID.{h,cpp}`, `_defs.h`, `platformio.ini`. Merged in `329abb9`/`3f341bd`. **The pinned generation has no firmware at all** — so the host/firmware protocol contract is unverifiable from the pin alone.
- A **real test suite** (`c2a4049 "test: add pytest unit and integration test suite"`): `tests/unit/control/test_{config,controller,selector_valve,syringe_pump,temperature_controller}.py`, `tests/unit/test_{sequences,sequence_utils,convert_config}.py`, `tests/integration/test_{merfish,open_chamber}_operations.py`, plus `conftest.py` and fixtures (including legacy JSON/CSV fixtures for the migration path). The pinned tree has zero automated tests.
- `pyproject.toml`, `CLAUDE.md`, `software/CLAUDE.md`, `docs/plans/2026-03-09-unit-tests-design.md`, `tests/hardware/diagnose_temperature_controller.py`.
- The hardware scripts were **moved** to `tests/hardware/` (`demo.py`, `startup.py`) — their broken `from control.controller import` imports are unchanged, so they are still unrunnable there.

---

## 12b. Why the Squid integration currently works — verification from the pinned side

Confirming the four points requested. **All four hold.**

**(1) Does the pinned `experiment_worker.py` use `self.sequences.iterrows()`?** **Yes — DataFrame-shaped, in both methods.**
- `experiment_worker.py:38` — `for index, seq in self.sequences.iterrows():` in `get_time_to_finish`
- `experiment_worker.py:72` — `for index, seq in self.sequences.iterrows():` in `run`
- `experiment_worker.py:2` — `import pandas as pd`
- The docstring declares the parameter as `df: DataFrame containing sequences` (`:14`) and the parameter is literally named `df` (`:5`).
- Row fields are accessed by **`Series` subscript, not `.get()`**: `seq['repeat']` (`:50`, `:73`), `seq['incubation_time']` (`:80`, `:82`), `seq['sequence_name']` (`:39`), `seq['volume']`/`seq['flow_rate']`/`seq['fill_tubing_with']` (`:40-42`). A `list[dict]` would still satisfy the subscripts but **`.iterrows()` would raise `AttributeError`** — so the pinned worker requires a DataFrame specifically.
- Sibling at HEAD: `for index, seq in enumerate(self.sequences)` with `seq.get('repeat', 1)`, and the parameter renamed `sequences: list[dict] of validated sequence dicts, each with a 'type' key`. **`Fluidics.run_sequences` passing a `pd.DataFrame` (`control/fluidics.py:276-277`) would break against HEAD.**

**(2) Does the pinned config layer take a raw dict with subscript access (no pydantic, no `config.py`)?** **Yes.**
- There is **no `fluidics/control/config.py`** in the pinned tree (confirmed against the full 26-file listing; the sibling added it in `803a31a`).
- Loading is bare `json.load`: `run_sequences.py:39-41`, `gui.py:30-32`, and on the Squid side `control/fluidics.py:73-75`.
- Every consumer subscripts a raw dict: `selector_valve.py:10-11` (`self.config['selector_valves']['tubing_fluid_amount_to_valve_ul'][str(valve_id)]` — note the **`str()` cast**, because JSON object keys are strings), `:28-29`, `:32`, `:37`, `:43`, `:83`, `:88`; `merfish_operations.py:9-10`, `:36`; `open_chamber_operations.py:44`, `:49-52`, and throughout; `experiment_worker.py:42`; `control/fluidics.py:78-86`, `:95-108`, `:117`, `:157`.
- No pydantic import exists anywhere in the pinned tree.
- Sibling at HEAD uses **attribute** access on pydantic models: `self.config.reagent_selection.selector_valves`, `self.config.syringe_pump.extract_port`, `self.config.samples.chamber_volume_ul`. **`Fluidics._load_config`'s `json.load` + `self.config["selector_valves"]["number_of_ports"]` (`control/fluidics.py:75-80`) would raise `TypeError: 'FluidicsConfig' object is not subscriptable` against HEAD** — and the key names themselves (`selector_valves`, `valve_ids_allowed`, `reagent_name_mapping`) no longer exist.

**(3) Do the pinned operations classes dispatch on `sequence_name` (not `type`), and does an `"Imaging"` sentinel work?** **Yes to the first; the sentinel works, but by the bridge routing around it.**
- `merfish_operations.py:15` `sequence_name = sequence['sequence_name']`, then `:28` `if sequence_name.startswith("Flow "):`, `:30` `elif sequence_name in ("Priming", "Clean Up"):`, `:33` `else: raise ValueError(f"Unknown sequence name: {sequence_name}")`.
- `open_chamber_operations.py:15`, then `:25`/`:27`/`:29`/`:31`/`:33` string comparisons, `:36` the same `ValueError`.
- There is **no `type` key** anywhere in the pinned tree's sequence handling.
- `"Imaging"` is **not** a name either operations class accepts — it would hit the `else` and raise. It works because the bridge **never passes it to `process_sequence`**: `control/fluidics.py:140` retains it in the frame (`| (df["sequence_name"] == "Imaging")`), `:158` whitelists it in validation, `:168-174` requires exactly one, and `:146-153` splits the frame into `slice(0, imaging_idx)` and `slice(imaging_idx+1, len(...))` — **excluding the sentinel row from both slices**. `run_before_imaging`/`run_after_imaging` (`:265`, `:272`) then execute only those slices.
- Sibling at HEAD dispatches on `sequence['type']` (`merfish_operations.py:20`, `open_chamber_operations.py:23`) against a pydantic discriminated union (`fluidics/sequences.py`). `"Imaging"` is **not a member of that union**, so `Fluidics.load_sequences`' sentinel row would be **rejected at validation time** rather than passed through — the split mechanism has no equivalent at HEAD.

**(4) Does the pinned tree accept a `use_ports` key without validation rejection?** **Yes — it is read opportunistically and never validated.**
- `merfish_operations.py:21-24`:
  ```python
  try:
      use_ports = sequence['use_ports']  # for use from Squid software widget
  except:
      use_ports = None
  ```
  A nested bare `try/except` — the comment even names the Squid widget as the source. Passed on at `:31` and consumed at `:81` (`if use_ports is not None and i not in use_ports: continue`).
- The bridge injects it as a DataFrame column holding a **Python list per row**: `control/fluidics.py:216` (`"use_ports": [ports]` in `priming`) and `:233` (in `clean_up`).
- It survives validation because `_validate_sequences` (`control/fluidics.py:156-184`) only checks the seven canonical columns — `use_ports` is not in the list, so nothing rejects it. And the pinned CSV schema has no notion of extra columns to reject.
- `open_chamber_operations.process_sequence` does **not** read `use_ports` at all (`:15-21`), and `priming_or_clean_up` (`:137`) is the raising stub — so the bridge's Prime/Clean Up buttons are non-functional in Open Chamber mode regardless.
- Sibling at HEAD is **stricter, and inconsistently so.** The operations layer still *consumes* `use_ports` (`fluidics/merfish_operations.py:30`, `:71`, `:88`; `open_chamber_operations.py:233`, `:252`) — but `use_ports` is **not a field on any pydantic sequence model** (`fluidics/sequences.py:15-60`), and `SequenceBase.model_config = ConfigDict(extra="forbid")` (`fluidics/sequences.py:16`) means a sequence dict carrying the key is **rejected at validation**. So `sequence.get('use_ports')` can only ever return `None` for anything that came through the validated loader; the parameter is reachable only by bypassing validation. The bridge's `priming()`/`clean_up()` port filtering therefore has **no supported path at HEAD** — the second incompatibility that is not a mechanical fix, alongside the `"Imaging"` sentinel, which `extra="forbid"` likewise cannot model.

**Conclusion.** `software/control/fluidics.py` is written against the pinned generation's three now-obsolete contracts — raw-dict config, pandas-DataFrame sequences, and `sequence_name` string dispatch with an out-of-band `"Imaging"` sentinel and an unvalidated `use_ports` column. **The staleness of the pin is precisely what keeps the Squid integration functional.** Advancing the submodule to `Squid-Fluidics@main` would require rewriting the facade's config loading, sequence construction (all four DataFrame builders at `:206`, `:223`, `:240`, plus `load_sequences`), validation, and the `Imaging` split — and would *not* deliver any logging improvement (§12).

---

## 13. Uncertainties

Explicitly **not** verified:

1. **The rotary valve hardware model.** The host never names it. Identification as a RheoLink/IDEX-style I²C valve rests entirely on the sibling tree's `firmware/RheoLink.cpp`, which is not in this pin's history. **[INFERENCE]** — could not be confirmed from the pinned tree.
2. **The MCU-side wire contract.** Packet padding, whether `MCU_CMD_LENGTH = 15` is enforced firmware-side, whether the firmware validates anything given that no host-side checksum is sent, and the exact meaning of byte 4 (`MCU_interal_program`). Unverifiable without the firmware.
3. **Whether `RUN_FLUIDICS` is enabled on any deployed instrument.** It is `False` in `control/_def.py:1262`, but that file is typically overridden per-machine by a local config. Not checked.
4. **Whether `merfish_config/MERFISH_config.json`** (the path at `_def.py:1263`) exists on any deployment — it is not in the repo.
5. **Whether the `xcaliburd_debug.log` / `~/Downloads` CSV paths are ever enabled in the field** by a locally modified copy. Only the committed call sites were inspected.
6. **Runtime confirmation of the bugs listed.** All defects were identified by reading; **nothing was executed**. The unreachable-`SyringeTimeout` claim (`syringe.py:124`), the `move_t` `UnboundLocalError` (`models.py:848`), the simulation `TypeError` (`syringe_pump.py:214` vs `merfish_operations.py:38`) and the `KeyError` at `experiment_worker.py:42` are all static reads of the control flow, not observed failures.
7. **The `log_callback is None` crash in a headless path** (§8) is **[INFERENCE]** — it depends on whether any deployment constructs `Microscope` with `RUN_FLUIDICS=True` and no Qt GUI. `gui_hcs.py:1025` always builds the widget when `RUN_FLUIDICS`, so the GUI path is safe.
8. **`Fluidics.get_syringe_pump_volume()`** (`control/fluidics.py:127`) references a non-existent attribute. A repo-wide grep found no caller, but a caller reached only through Qt signal indirection could have been missed.
9. **Which of the two configs is actually in use.** `MERFISH_config.json` and `open_chamber_config.json` are samples; the real deployed config was not located.
10. **Sibling-tree coverage.** I read the sibling's `config.py` in full, `sequence_utils.py` in full, the model definitions in `sequences.py` (`:15-60`, incl. `extra="forbid"`), `server.py`'s docstring + endpoint list, the sample YAMLs and the git log, and diffed every shared module. I did **not** read the remainder of `sequences.py` (the registries and `get_included_sequences`), the full `server.py` body, or the test suite in detail — those parts of the divergence section reflect diffs and commit messages, not a full audit.
