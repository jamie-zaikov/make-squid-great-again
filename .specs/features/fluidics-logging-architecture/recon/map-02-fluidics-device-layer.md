# Fluidics Device Layer — Transport, Valves, Actuation, Telemetry

Conventions, target labels, path roots, notation tokens and the identifier scheme are bound in
`map-00-index.md` §1. Anchors here use the `fv2/` and `sf/` path roots defined in `map-00 §1.3`;
target labels are the four of `map-00 §1.2`. Generation divergence is read first in
`map-01-divergence.md`.

---

## 1. Transport and packet format

### 1.1 Framing, encoding, and link parameters

The host↔MCU link is COBS-framed byte arrays over USB CDC serial at **2,000,000 baud**. The host
opens it in `Microcontroller.begin`, which enumerates `serial.tools.list_ports.comports()`, matches
`p.serial_number` exactly, raises `IOError("No Controller Found")` on a miss
(`fv2/software/fluidics/control/controller.py:68-70`; `sf/software/fluidics/control/controller.py:68-70`)
and constructs `serial.Serial(port, 2000000)` **with no `timeout` argument**, so reads block
indefinitely by default (`fv2/software/fluidics/control/controller.py:71`;
`sf/software/fluidics/control/controller.py:71`) {BOTH}.

Encoding on the host→MCU direction is `cobs.encode` on the raw command array followed by a single
`0x00` terminator (`fv2/software/fluidics/control/controller.py:85-90`;
`sf/software/fluidics/control/controller.py:85-90`) {BOTH}. On the device side the counterpart is
the PacketSerial library, brought up at the same rate by `pSerial.begin(2000000)`
(`sf/firmware/controller_teensy41.ino:86`) {SF@HEAD}. COBS supplies **framing only** — byte stuffing
and a delimiter — and carries no integrity field; see `§1.4`.

Decoding on the MCU→host direction accumulates received bytes into `self.read_buffer` until a `0x00`
delimiter and then calls `cobs.decode`, returning `None` on a partial packet
(`fv2/software/fluidics/control/controller.py:117-132`;
`sf/software/fluidics/control/controller.py:117-132`) {BOTH}. The same method offers a
`discard_buffer=True` mode that first drains bytes while `in_waiting > 2 * rx_buffer_length` and then
resynchronises to the next `0x00`, i.e. a lossy latest-value-wins read
(`fv2/software/fluidics/control/controller.py:108-115`;
`sf/software/fluidics/control/controller.py:108-115`) {BOTH}; the status read passes that flag in each tree
(`fv2/software/fluidics/control/controller.py:210`;
`sf/software/fluidics/control/controller.py:214`).

Declared frame sizes are `MCU_CMD_LENGTH = 15` and `MCU_MSG_LENGTH = 30`
(`fv2/software/fluidics/control/_def.py:3-4`; `sf/software/fluidics/control/_def.py:3-4`) {BOTH}, and
the device-side response length is the matching `FROM_MCU_MSG_LENGTH 30`
(`sf/firmware/_defs.h:2`) {SF@HEAD}. The host stores the command length as `self.tx_buffer_length`
(`fv2/software/fluidics/control/controller.py:50`; `sf/software/fluidics/control/controller.py:50`)
and never uses it — see `§1.2`.

The MCU→host direction is a **fixed 30 bytes**, built and sent unconditionally by
`sendStatusPacket` (`sf/firmware/controller_teensy41.ino:400-503`, send at `sf/firmware/controller_teensy41.ino:500`) {SF@HEAD}. The
host asserts that length on receipt (`fv2/software/fluidics/control/controller.py:213`;
`sf/software/fluidics/control/controller.py:215`) {BOTH}.

### 1.2 Interaction model, command layout, and length discipline

**The model is streaming, not request/response** {SF@HEAD}. The device transmits a status frame
unsolicited every `TX_INTERVAL_MS = 60` ms (`sf/firmware/_defs.h:3`; transmit branch
`sf/firmware/controller_teensy41.ino:103-107`), and reads its sensors and advances its state machine
every `SENSOR_INTERVAL_MS = 20` ms (`sf/firmware/_defs.h:4`; tick branch
`sf/firmware/controller_teensy41.ino:110-112`). Nothing about a frame is a reply: the host writes a
command and then polls the stream until the status byte leaves `IN_PROGRESS`
(`sf/software/fluidics/control/controller.py:192-198`). The host-side half of that polling shape is
identical in the other generation (`fv2/software/fluidics/control/controller.py:192-198`) {PINNED},
but the transmit cadence is a firmware property and that tree ships no firmware, so the streaming
claim is declared host-side-only there — see `§1.5`.

**Command layout** is `[UID_hi, UID_lo, cmd_id, params big-endian]` {BOTH}. `send_command` starts
the array with two placeholder bytes and appends the opcode
(`fv2/software/fluidics/control/controller.py:348-353`;
`sf/software/fluidics/control/controller.py:349-354`), each arm appends that opcode's parameters, and
the tail stamps the UID over bytes 0-1 via `add_uid_to_cmd`
(`fv2/software/fluidics/control/controller.py:200-204`, called at `fv2/software/fluidics/control/controller.py:725`;
`sf/software/fluidics/control/controller.py:202-206`, called at `sf/software/fluidics/control/controller.py:726`) before
`send_mcu_command` frames and writes it (`fv2/software/fluidics/control/controller.py:726`; `sf/software/fluidics/control/controller.py:727`). The UID is a 16-bit counter
incremented on every call (`fv2/software/fluidics/control/controller.py:349`;
`sf/software/fluidics/control/controller.py:350`) and reset to zero by the `CLEAR` opcode
(`fv2/software/fluidics/control/controller.py:355-356`;
`sf/software/fluidics/control/controller.py:356-357`). An unrecognised opcode raises a bare
`Exception("Command not recognized")` (`fv2/software/fluidics/control/controller.py:723`;
`sf/software/fluidics/control/controller.py:724`).

**Length discipline: the declared 15-byte command length is not merely unused, it is contradicted by
the device.** `send_command` never pads — the array is written at its natural length, five bytes for
a valve move (`fv2/software/fluidics/control/controller.py:543-553`;
`sf/software/fluidics/control/controller.py:544-554`) {BOTH} — while the firmware handler rejects
anything other than exactly five bytes with `CMD_INVALID`, both for `SET_ROTARY_VALVE`
(`sf/firmware/controller_teensy41.ino:872-876`) and for `INITIALIZE_ROTARY`
(`sf/firmware/controller_teensy41.ino:697-700`) and for `SET_PUMP_PWR_OPEN_LOOP`
(`sf/firmware/controller_teensy41.ino:907-911`) {SF@HEAD}. Padding to `MCU_CMD_LENGTH` would
therefore be an error, not a nicety, and `tx_buffer_length` is dead in both trees.
`FLA-F-006`

### 1.3 Status-frame field map

Complete with respect to the predicate and scope below — every byte the decoder reads — not asserted
exhaustive; the decode bodies are `fv2/software/fluidics/control/controller.py:206-341` and
`sf/software/fluidics/control/controller.py:208-342`.
[PREDICATE-COMPLETE: predicate=`rg -n "msg\[[0-9]+\]" software/fluidics_v2/software/fluidics/control/controller.py fluidics/software/fluidics/control/controller.py` scope=`**/fluidics/control/controller.py`]

Byte offsets are into the 30-byte MCU→host frame. `Anchor` gives the host decode site in each tree,
in the order `fv2/` then `sf/`; both files are `software/fluidics/control/controller.py` under their
root.

| Bytes | Field | Decode | Anchor | Target |
|---|---|---|---|---|
| 0-1 | command UID echo | `(msg[0] << 8) + msg[1]`, big-endian uint16 | `fv2/software/fluidics/control/controller.py:240`; `sf/software/fluidics/control/controller.py:242` | BOTH |
| 2 | command opcode echo | raw uint8, compared against nothing in production | `fv2/software/fluidics/control/controller.py:241`; `sf/software/fluidics/control/controller.py:243` | BOTH |
| 3 | command execution status | `COMMAND_STATUS` enum: 0 completed, 1 in progress, 2 invalid, 3 execution error (`fv2/software/fluidics/control/_def.py:68-72`) | `fv2/software/fluidics/control/controller.py:242`; `sf/software/fluidics/control/controller.py:244` | BOTH |
| 4 | MCU internal program | raw uint8, the device state-machine state | `fv2/software/fluidics/control/controller.py:243`; `sf/software/fluidics/control/controller.py:245` | BOTH |
| 5 | bubble/liquid sensor states 1 and 2 | `split_byte` into high and low nibble | `fv2/software/fluidics/control/controller.py:245`; `sf/software/fluidics/control/controller.py:247` | BOTH |
| 6 | selector valve 1 position | raw uint8 | `fv2/software/fluidics/control/controller.py:247`; `sf/software/fluidics/control/controller.py:249` | BOTH |
| 7 | selector valve 2 position | raw uint8 | `fv2/software/fluidics/control/controller.py:248`; `sf/software/fluidics/control/controller.py:250` | BOTH |
| 8 | selector valve 3 position | raw uint8 | `fv2/software/fluidics/control/controller.py:249`; `sf/software/fluidics/control/controller.py:251` | BOTH |
| 9 | selector valve 4 position | raw uint8 | `fv2/software/fluidics/control/controller.py:250`; `sf/software/fluidics/control/controller.py:252` | BOTH |
| 10 | selector valve 5 position | raw uint8 | `fv2/software/fluidics/control/controller.py:251`; `sf/software/fluidics/control/controller.py:253` | BOTH |
| 11-12 | solenoid valve word D1–D16 | `np.int16((msg[11] << 8) + msg[12])` | `fv2/software/fluidics/control/controller.py:253`; `sf/software/fluidics/control/controller.py:255` | BOTH |
| 13-14 | disc pump power | uint16 fraction of `uint16` max, scaled to `TTP_MAX_PW = 1000` mW | `fv2/software/fluidics/control/controller.py:255`; `sf/software/fluidics/control/controller.py:257` | BOTH |
| 15-16 | pressure sensor 1 | raw counts → `raw_to_psi`, linear over 14 bits to ±15 psi | `fv2/software/fluidics/control/controller.py:257`, `fv2/software/fluidics/control/controller.py:265`; `sf/software/fluidics/control/controller.py:259`, `sf/software/fluidics/control/controller.py:267` | BOTH |
| 17-18 | pressure sensor 2 | as above | `fv2/software/fluidics/control/controller.py:258`, `fv2/software/fluidics/control/controller.py:266`; `sf/software/fluidics/control/controller.py:260`, `sf/software/fluidics/control/controller.py:268` | BOTH |
| 19-20 | pressure sensor 3 | as above | `fv2/software/fluidics/control/controller.py:259`, `fv2/software/fluidics/control/controller.py:267`; `sf/software/fluidics/control/controller.py:261`, `sf/software/fluidics/control/controller.py:269` | BOTH |
| 21-22 | pressure sensor 4 | as above | `fv2/software/fluidics/control/controller.py:260`, `fv2/software/fluidics/control/controller.py:268`; `sf/software/fluidics/control/controller.py:262`, `sf/software/fluidics/control/controller.py:270` | BOTH |
| 23-24 | flow sensor 1 | `np.int16` ÷ `SCALE_FACTOR_FLOW = 10` → µL/min | `fv2/software/fluidics/control/controller.py:270`; `sf/software/fluidics/control/controller.py:272` | BOTH |
| 25-26 | flow sensor 2 | same decode; the device hard-writes zero here | `fv2/software/fluidics/control/controller.py:271`; `sf/software/fluidics/control/controller.py:273` | BOTH |
| 27 | seconds since the current command started | raw uint8 | `fv2/software/fluidics/control/controller.py:272`; `sf/software/fluidics/control/controller.py:274` | BOTH |
| 28-29 | integrated volume | `np.int16` fraction of `int16` max, scaled to `VOLUME_UL_MAX = 5000` µL | `fv2/software/fluidics/control/controller.py:274`; `sf/software/fluidics/control/controller.py:276` | BOTH |

The same layout is documented in a host-side docstring in each tree
(`fv2/software/fluidics/control/controller.py:215-236`;
`sf/software/fluidics/control/controller.py:217-238`) {BOTH} and, on the device side, immediately
above the frame builder (`sf/firmware/controller_teensy41.ino:401-421`) {SF@HEAD}.

The transmit side fills the frame as follows {SF@HEAD}: bytes 0-4 from the command bookkeeping and
state (`sf/firmware/controller_teensy41.ino:424-429`); byte 5 from the two OPX350 detectors read at
transmit time (`sf/firmware/controller_teensy41.ino:431-433`); bytes 6-10 from the RheoLink `S` register for each **compiled-in** valve,
with the remaining entries zero-filled (`sf/firmware/controller_teensy41.ino:436-442`); bytes 11-12 from the solenoid driver's cached
`local_state` (`sf/firmware/controller_teensy41.ino:444-445`); bytes 13-14 from the disc pump's power normalised against `TTP_MAX_PWR`
(`sf/firmware/controller_teensy41.ino:447-450`); bytes 15-22 from the pressure sensors that exist, with the remainder zero-filled
(`sf/firmware/controller_teensy41.ino:454-462`); bytes 23-24 from the flow sensor (`sf/firmware/controller_teensy41.ino:485-488`); bytes 25-26 hard-written to zero with
the comment "We don't have a second flow sensor" (`sf/firmware/controller_teensy41.ino:490-491`); byte 27 from the command timer
(`sf/firmware/controller_teensy41.ino:493`); bytes 28-29 from the integrated volume (`sf/firmware/controller_teensy41.ino:495-498`).

Two byte ranges are also **debug overrides**: `if (false)` blocks would overwrite bytes 19-22 with
peak/target pressure, or with the flow PID error and integral error, if enabled
(`sf/firmware/controller_teensy41.ino:465-483`) {SF@HEAD}. Both conditions are literal `false`, so
the override is inert as shipped; the host decoder has no way to distinguish the two meanings if one
were enabled. `FLA-F-007`

### 1.4 Transport robustness properties

`State` distinguishes a check that is **absent** from one that is present in the source but
**disabled**, from one that is **present** and active.

| Property | Anchor | State | Observable consequence | Target |
|---|---|---|---|---|
| Link-layer checksum, host→MCU | docstring claims "error checking through check sum" at `fv2/software/fluidics/control/controller.py:220` and `sf/software/fluidics/control/controller.py:222`; no checksum byte is appended by any arm of `send_command` — [ABSENT: predicate=`rg -in "checksum"` scope=`fv2/software/fluidics/control/controller.py`] [ABSENT: predicate=`rg -in "checksum"` scope=`sf/software/fluidics/control/controller.py`] [ABSENT: predicate=`rg -in "checksum"` scope=`sf/firmware/controller_teensy41.ino`] | absent | A corrupted command that still COBS-decodes is executed, or rejected only if a firmware size or range check happens to catch it | BOTH |
| Link-layer checksum, MCU→host | same predicate as above; the frame builder appends no integrity field (`sf/firmware/controller_teensy41.ino:495-500`) | absent | A corrupted frame is decoded as telemetry and as a command status | BOTH |
| UID and command-echo mismatch detection | commented-out block at `fv2/software/fluidics/control/controller.py:310-323` and `sf/software/fluidics/control/controller.py:311-324` | disabled | No host-side detection that the frame being read corresponds to the command just sent | BOTH |
| Mismatch fault threshold constant | declared `T_DIFF_COMPUTER_MCU_MISMATCH_FAULT_THRESHOLD_SECONDS = 3` at `fv2/software/fluidics/control/_def.py:7` and `sf/software/fluidics/control/_def.py:7`; it is referenced twice in each tree, once as the declaration and once inside the commented block (`fv2/software/fluidics/control/controller.py:318`; `sf/software/fluidics/control/controller.py:319`) [COUNT n=2 predicate=`rg -n "T_DIFF_COMPUTER_MCU_MISMATCH_FAULT_THRESHOLD_SECONDS"` scope=`fv2/software/`] [COUNT n=2 predicate=`rg -n "T_DIFF_COMPUTER_MCU_MISMATCH_FAULT_THRESHOLD_SECONDS"` scope=`sf/software/`] | disabled | An orphaned constant that reads as an implemented fault timer | BOTH |
| Latest-value-wins buffer drain | `discard_buffer=True` path at `fv2/software/fluidics/control/controller.py:108-115`, invoked from the status read in each tree at `fv2/software/fluidics/control/controller.py:210` and `sf/software/fluidics/control/controller.py:214` | present | Queued frames are destroyed unread; only the newest survives | BOTH |
| Stale-success read on a dropped command | the drain above plus the disabled echo check | present | [INFERENCE] A command lost on the wire is invisible: the newest frame still carries the *previous* command's `COMPLETED_WITHOUT_ERRORS`, so the completion wait returns immediately on a stale success (basis: `discard_buffer=True` at `sf/software/fluidics/control/controller.py:214` keeps only the newest frame, byte 3 is written from the device's persistent `execution_status` at `sf/firmware/controller_teensy41.ino:428`, and the only check that would have correlated the frame to the command is the commented block at `sf/software/fluidics/control/controller.py:311-324`) | BOTH |
| Completion wait bound | `wait_for_completion` at `fv2/software/fluidics/control/controller.py:192-198` and `sf/software/fluidics/control/controller.py:192-198` | absent | Unbounded, unsleeping busy-loop: no timeout, no iteration cap, no sleep; a device that never reports completion spins the calling thread at full CPU forever | BOTH |
| Empty-buffer handling in the status read | `fv2/software/fluidics/control/controller.py:211-212` returns `None`, which the completion wait treats as still-in-progress (`fv2/software/fluidics/control/controller.py:195`) | present | The wait cannot distinguish "no data yet" from "in progress" | PINNED |
| Empty-buffer handling in the status read | `sf/software/fluidics/control/controller.py:212-214` loops `while msg is None` inside the status read itself | present | The status read itself blocks indefinitely on a silent device, so the block happens one level deeper with no diagnostic | SF@HEAD |
| Frame-length validation | `assert len(msg) == MCU_MSG_LENGTH` at `fv2/software/fluidics/control/controller.py:213` and `sf/software/fluidics/control/controller.py:215` | present | Enforced only while assertions run; removed under `python -O`, after which a short frame indexes past its end or mis-decodes | BOTH |
| Command argument validation | `assert` statements throughout `send_command`, e.g. `fv2/software/fluidics/control/controller.py:352`, `fv2/software/fluidics/control/controller.py:527`, `fv2/software/fluidics/control/controller.py:546-549`; `sf/software/fluidics/control/controller.py:353`, `sf/software/fluidics/control/controller.py:528`, `sf/software/fluidics/control/controller.py:547-550` | present | Same `python -O` exposure: malformed commands would be encoded and sent silently | BOTH |
| Serial-port close guard | `Microcontroller.__del__` calls `self.serial.close()` with no `None` check at `fv2/software/fluidics/control/controller.py:56-61` and `sf/software/fluidics/control/controller.py:56-61`, although the subclass destructor does guard it (`fv2/software/fluidics/control/controller.py:184-190`) | absent | Garbage-collecting a `Microcontroller` that was never `begin()`-ed raises inside `__del__` | BOTH |
| Retry or resend on the host→MCU direction | [ABSENT: predicate=`rg -in -e retry -e resend -e max_attempts` scope=`fv2/software/fluidics/control/controller.py`] [ABSENT: predicate=`rg -in -e retry -e resend -e max_attempts` scope=`sf/software/fluidics/control/controller.py`] | absent | A command is written exactly once; loss is not recovered at the transport layer. Contrast the syringe-pump link, which retries five times — `§3.1` | BOTH |

### 1.5 Host-side-only transport claims

One generation ships **no firmware at all**: its tree root contains a `README.md` and a `software/`
directory only — [ABSENT: predicate=`rg --files -g '*.ino' -g '*.h' -g '*.cpp'` scope=`fv2/`]
{PINNED}. Every claim below is therefore what the host source alone establishes for that
generation, and the table names the tree that would be required to verify the device-side half.

| Claim | Verifiable from | Tree required to verify |
|---|---|---|
| The 30-byte frame carries the field layout of `§1.3` | the host decoder and its docstring (`fv2/software/fluidics/control/controller.py:215-236`, `fv2/software/fluidics/control/controller.py:240-274`) — a decode, not an observation of what is transmitted | SF@HEAD, whose frame builder is `sf/firmware/controller_teensy41.ino:400-503` |
| Frames arrive unsolicited every 60 ms and sensors tick every 20 ms | not verifiable: no interval appears in the host source of that generation | SF@HEAD (`sf/firmware/_defs.h:3-4`; `sf/firmware/controller_teensy41.ino:103-112`) |
| Commands must be exactly the natural length the encoder produces | not verifiable: the host encoder's own `MCU_CMD_LENGTH = 15` says the opposite (`fv2/software/fluidics/control/_def.py:3`) | SF@HEAD (`sf/firmware/controller_teensy41.ino:872-876`, `sf/firmware/controller_teensy41.ino:697-700`, `sf/firmware/controller_teensy41.ino:907-911`) |
| Rotary selector valves are driven on-device over I²C by a RheoLink driver | inferable only from the opcode names and parameter shapes (`fv2/software/fluidics/control/controller.py:532-553`) | SF@HEAD (`sf/firmware/RheoLink.cpp:95`, `sf/firmware/_defs.h:32`) |
| Device-level valve fault detail is collapsed before it reaches the host | not verifiable: the host sees only the four `COMMAND_STATUS` values (`fv2/software/fluidics/control/_def.py:68-72`) | SF@HEAD (`sf/firmware/controller_teensy41.ino:893-895` against `sf/firmware/RheoLink.h:31-49`) |
| Pressure and flow fields carry values from installed sensors | not verifiable: sensor population is a compile-time firmware constant | SF@HEAD (`sf/firmware/_defs.h:40-41`) |
| A dropped command reads as a stale success | the host half is verifiable (`fv2/software/fluidics/control/controller.py:108-115`, `fv2/software/fluidics/control/controller.py:210`, `fv2/software/fluidics/control/controller.py:310-323`); that byte 3 persists across frames is not | SF@HEAD (`sf/firmware/controller_teensy41.ino:428`) |

_Provenance: recon-fluidics-v2.md §2, §5, §6; recon-fluidics.md §2.2._

## 2. Valve switching

### 2.1 Rotary selector valves — topology, bus, command path, index space, initialisation

**Topology and bus.** Rotary selector valves are never addressed by the host directly. They hang off
the Teensy fluidics board and are commanded by opcode over the host↔MCU serial link of `§1`; the
device owns the valve bus. Host-side that is visible as two opcodes, `INITIALIZE_ROTARY = 6` and
`SET_ROTARY_VALVE = 11` (`fv2/software/fluidics/control/_def.py:49`, `fv2/software/fluidics/control/_def.py:54`;
`sf/software/fluidics/control/_def.py:49`, `sf/software/fluidics/control/_def.py:54`) {BOTH}. The bus itself is I²C, driven by the
`RheoLink` firmware class against a compile-time address table
`{0x0E, 0x10, 0x12, 0x00, 0x00}` (`sf/firmware/_defs.h:32`; driver bring-up
`sf/firmware/RheoLink.cpp:95`), with **two valves compiled in against a maximum of five**
(`SELECTORVALVE_QTY 2`, `SELECTORVALVE_MAX 5`, `sf/firmware/_defs.h:30-31`) {SF@HEAD}. For the other
generation the bus and driver identity are host-side-unverifiable — `§1.5`.

**Command path, caller to wire** {PINNED}: `SelectorValveSystem.open_port`
(`fv2/software/fluidics/control/selector_valve.py:45-66`) → `SelectorValve.open`
(`fv2/software/fluidics/control/selector_valve.py:16-19`) →
`FluidController.send_command(SET_ROTARY_VALVE, idx, target)`
(`fv2/software/fluidics/control/controller.py:543-553`, appending `idx` and `target` at `fv2/software/fluidics/control/controller.py:551-552`) →
`add_uid_to_cmd` (`fv2/software/fluidics/control/controller.py:200-204`, called at `fv2/software/fluidics/control/controller.py:725`) → `send_mcu_command`, COBS plus `0x00`
(`fv2/software/fluidics/control/controller.py:75-91`, called at `fv2/software/fluidics/control/controller.py:726`) → wire. The array on the wire is
`[uid_hi, uid_lo, 11, idx, target]` — five bytes.

**Command path, caller to wire** {SF@HEAD}: `SelectorValveSystem.open_port`
(`sf/software/fluidics/control/selector_valve.py:58-77`) → `SelectorValve.open`
(`sf/software/fluidics/control/selector_valve.py:18-25`) → `send_command`
(`sf/software/fluidics/control/controller.py:544-554`) → the same encoder tail (`sf/software/fluidics/control/controller.py:726-727`).

**On-device handling** {SF@HEAD}: the `SET_ROTARY_VALVE` handler validates `size == 5`
(`sf/firmware/controller_teensy41.ino:872-876`), `idx < SELECTORVALVE_QTY` (`sf/firmware/controller_teensy41.ino:879-883`) and
`pos_min ≤ pos ≤ pos_max` (`sf/firmware/controller_teensy41.ino:886-890`), then calls
`set_position(pos, true, RheoLink_TIMEOUT)` (`sf/firmware/controller_teensy41.ino:892`; the timeout is 2,000 ms,
`sf/firmware/RheoLink.h:61`). `set_position` (`sf/firmware/RheoLink.cpp:387-422`) refuses if the
driver is uninitialised (return 22, `sf/firmware/RheoLink.cpp:389-391`) or the position is out of range (return 11,
`sf/firmware/RheoLink.cpp:394-396`), otherwise sends the single-character `'P'` command with the position
(`sf/firmware/RheoLink.cpp:404`; the command alphabet is `'P'` position, `'-'` CW, `'+'` CCW, `'N'` new address, `'S'` status,
`sf/firmware/RheoLink.h:52-58`) and then calls `block_until_position_reached`
(`sf/firmware/RheoLink.cpp:413`), which polls the `S` register every 5 ms until the reported position matches, returning 1 if
a position beyond `pos_max` is reported and 35 on timeout
(`sf/firmware/RheoLink.cpp:329-350`). The whole send-and-wait cycle is retried up to three times
(`sf/firmware/RheoLink.cpp:399-420`).

**Index-space translation.** There are two index spaces {BOTH}: a **physical** per-valve port
`1..number_of_ports`, and a **logical** flat index across the daisy chain. The translation rule is
that every valve except the last contributes `number_of_ports - 1` addressable ports, because its
highest port is the pass-through to the next valve; to reach a logical port beyond a valve's range
that valve is set to its pass-through port and the walk continues
(`fv2/software/fluidics/control/selector_valve.py:49-66`, contribution at `fv2/software/fluidics/control/selector_valve.py:51`, pass-through move at
`fv2/software/fluidics/control/selector_valve.py:53`; `sf/software/fluidics/control/selector_valve.py:62-77`, contribution at `sf/software/fluidics/control/selector_valve.py:64`, pass-through
move at `sf/software/fluidics/control/selector_valve.py:66`).

The two generations compute the **logical port total** by different arithmetic and arrive at the same
figure for their shipped sample configurations. {PINNED} sums `ports - 1` over all but the last valve
and then adds the last valve's full port count
(`fv2/software/fluidics/control/selector_valve.py:34`, `fv2/software/fluidics/control/selector_valve.py:37`), giving 9 + 9 + 10 = 28 for
`valve_ids_allowed: [0, 1, 2]` at ten ports each
(`fv2/software/sample_config/MERFISH_config.json:15-21`). {SF@HEAD} sums `ports - 1` over **every**
valve and then adds one (`sf/software/fluidics/control/selector_valve.py:46-47`), giving
9 + 9 + 9 + 1 = 28 for the same three-valve, ten-port configuration
(`sf/software/sample_config/flow_cell_config.yaml:17-23`).

**Initialisation.** Each `SelectorValve` construction sends
`INITIALIZE_ROTARY, valve_id, number_of_ports` and then immediately opens its initial position
(`fv2/software/fluidics/control/selector_valve.py:12-13`;
`sf/software/fluidics/control/selector_valve.py:14-15`) {BOTH}. The initial positions differ:
{PINNED} parks every non-terminal valve on its pass-through port by constructing it with
`initial_pos = ports`, and the terminal valve on port 1
(`fv2/software/fluidics/control/selector_valve.py:31-35`), whereas {SF@HEAD} constructs **every**
valve with `initial_pos = 1` (`sf/software/fluidics/control/selector_valve.py:45`), so the chain is
not parked on pass-through at start-up. On the device side `INITIALIZE_ROTARY` resolves the I²C
address from the compile-time table — **the host sends an index, never an address**
(`sf/firmware/controller_teensy41.ino:692-719`, address lookup at `sf/firmware/controller_teensy41.ino:708`, driver bring-up with
`pos_min = 1` and `pos_max` from the command at `sf/firmware/controller_teensy41.ino:710`) {SF@HEAD}.

**Index defect in the construction loop** {PINNED}: the loop passes the `enumerate` counter `i` as
`valve_id` for the non-terminal valves (`fv2/software/fluidics/control/selector_valve.py:33`) while
the terminal valve receives the real id from the configuration list (`fv2/software/fluidics/control/selector_valve.py:35`). The two coincide only
because `valve_ids_allowed` happens to start at 0 and be contiguous; for
`valve_ids_allowed: [1, 2, 3]` the host would command valves 0 and 1 while believing it addressed 1
and 2. The other generation passes `valve_id` (`sf/software/fluidics/control/selector_valve.py:43-45`)
and does not have the defect. `FLA-F-008`

### 2.2 Solenoid valve bank — topology, bus, command path

**Topology and bus.** A 16-output NXP MC33996 driver over SPI, addressed either as a bulk 16-bit word
or as a single indexed output {SF@HEAD}. The bulk handler is
`sf/firmware/controller_teensy41.ino:826-841` and the single-output handler `sf/firmware/controller_teensy41.ino:843-866`; the bank is
brought up by `INITIALIZE_VALVES` (`sf/firmware/controller_teensy41.ino:679-690`). Host-side packing exists in both trees:
`SET_SOLENOID_VALVES` takes one uint16 setting
(`fv2/software/fluidics/control/controller.py:502-511`;
`sf/software/fluidics/control/controller.py:503-512`) and `SET_SOLENOID_VALVE` takes an on/off boolean
plus an index (`fv2/software/fluidics/control/controller.py:512-522`; `sf/software/fluidics/control/controller.py:513-523`) {BOTH}.

**Named bit patterns are duplicated across the language boundary and have drifted.** The firmware
enumerates six states in `ValvesStates_t` (`sf/firmware/_defs.h:82-89`) {SF@HEAD} while the host
enumerates eight in `VALVE_POSITIONS` (`fv2/software/fluidics/control/_def.py:74-82`;
`sf/software/fluidics/control/_def.py:74-82`) {BOTH} — the two extra host entries, `TEST_PRESSURE` and
`TEST_VACUUM` (`fv2/software/fluidics/control/_def.py:81-82` and `sf/software/fluidics/control/_def.py:81-82`), have no firmware counterpart.
`FLA-F-009`

**There is no host wrapper class for this bank and no production caller** — see `§2.4`.

### 2.3 Confirmation and error semantics per generation

| Subject | PINNED + anchor | SF@HEAD + anchor |
|---|---|---|
| Readback | **None.** `SelectorValve.open` sends and returns, assigning `self.position = port` unconditionally (`fv2/software/fluidics/control/selector_valve.py:18-19`). Synchronisation is limited to `open_port` calling `wait_for_completion` after each move (`fv2/software/fluidics/control/selector_valve.py:54`, `fv2/software/fluidics/control/selector_valve.py:58`, `fv2/software/fluidics/control/selector_valve.py:64`) — and it lives in the *system* class, so a direct `SelectorValve.open()` call does not even wait | **Present.** `open` sends, calls `wait_for_completion`, then reads the position back through `get_current_position` and compares (`sf/software/fluidics/control/selector_valve.py:20-25`); the readback indexes byte 6 + valve id of the status frame (`sf/software/fluidics/control/selector_valve.py:27-29`) |
| Mismatch | Not detectable: no value is compared, so a valve that did not move is indistinguishable from one that did (`fv2/software/fluidics/control/selector_valve.py:18-19`) | `raise RuntimeError(f"current position is {current_position}; expected {port}")` (`sf/software/fluidics/control/selector_valve.py:23-24`) |
| Returned command status | **Discarded.** `wait_for_completion` returns the status byte (`fv2/software/fluidics/control/controller.py:198`) and the three call sites in `open_port` drop it (`fv2/software/fluidics/control/selector_valve.py:54`, `fv2/software/fluidics/control/selector_valve.py:58`, `fv2/software/fluidics/control/selector_valve.py:64`), so a `CMD_EXECUTION_ERROR` (`fv2/software/fluidics/control/_def.py:72`) terminates the wait silently and the move is reported as success | **Discarded, but superseded.** `wait_for_completion` returns the whole decoded dict (`sf/software/fluidics/control/controller.py:342`) and its return is dropped at `sf/software/fluidics/control/selector_valve.py:21` and again at `sf/software/fluidics/control/selector_valve.py:75`; the readback on the next line is what actually gates the move |
| Device-level fault detail | No firmware in this tree to preserve or collapse anything; the host's fault vocabulary is the four `COMMAND_STATUS` values (`fv2/software/fluidics/control/_def.py:68-72`) — see `§1.5` | **Collapsed to one code.** `RheoLink` reports numeric in-band faults — 99 cannot home, 88 non-volatile memory, 77 configuration or command mode, 66 positioning, 55 data integrity, 44 CRC, 3x I²C (31/32/33/34/35/36), 22 not initialised, 11 out of range, otherwise the current position (`sf/firmware/RheoLink.h:31-49`) — and the handler maps every non-zero return to a single `CMD_EXECUTION_ERROR` (`sf/firmware/controller_teensy41.ino:893-895`). The specific fault never crosses the wire |

Two consequences of the readback's mechanism are worth stating explicitly {SF@HEAD}. First, bytes
6-10 carry the RheoLink **status register**, which returns an error code rather than a position when
the valve is faulted (`sf/firmware/controller_teensy41.ino:437` against
`sf/firmware/RheoLink.h:31-49`), so a faulted valve surfaces host-side as a `RuntimeError` quoting a
number such as 99 — the fault detail survives by accident, as a position that cannot be a position,
rather than by design. Second, [INFERENCE] the readback checks a *position*, not the completion of
*this* command: the frame it reads is whichever frame the drain left newest, and the correlation that
would tie a frame to a command is disabled (basis: `discard_buffer=True` at
`sf/software/fluidics/control/controller.py:214` and the commented echo check at `sf/software/fluidics/control/controller.py:311-324`, both in
`§1.4`).

### 2.4 Valve classes with no production path

Complete with respect to the predicate and scope below, not asserted exhaustive.
[PREDICATE-COMPLETE: predicate=`rg -n "CMD_SET\.SET_SOLENOID_VALVES?|CMD_SET\.INITIALIZE_VALVES|VALVE_POSITIONS\." software/fluidics_v2/software/ fluidics/software/ software/control/` scope=`the two fluidics software trees and the Squid-side control package`]

| Class | Wrapper | Production caller | Actual callers |
|---|---|---|---|
| Solenoid valve bank (MC33996, 16 outputs) | [ABSENT: predicate=`rg -n "class .*Solenoid"` scope=`fv2/software/fluidics/`] [ABSENT: predicate=`rg -n "class .*Solenoid"` scope=`sf/software/fluidics/`] — no host class wraps the bank, unlike `SelectorValve` and `DiscPump` | [ABSENT: predicate=`rg -n "CMD_SET\.SET_SOLENOID_VALVES?" --glob '!**/tests/**' --glob '!**/control/controller.py'` scope=`fv2/software/`] [ABSENT: predicate=`rg -n "CMD_SET\.SET_SOLENOID_VALVES?" --glob '!**/tests/**' --glob '!**/control/controller.py'` scope=`sf/software/`] [ABSENT: predicate=`rg -n "CMD_SET\.SET_SOLENOID_VALVES?" --glob '!**/tests/**' --glob '!**/control/controller.py'` scope=`software/control/`] | Hardware scripts only: `fv2/software/tests/startup.py:36`, `fv2/software/tests/startup.py:39`, `fv2/software/tests/startup.py:56` and `fv2/software/tests/demo.py:58`, `fv2/software/tests/demo.py:67`; `sf/software/tests/hardware/startup.py:36`, `sf/software/tests/hardware/startup.py:39`, `sf/software/tests/hardware/startup.py:56` and `sf/software/tests/hardware/demo.py:58`, `sf/software/tests/hardware/demo.py:67`. On the device side the bank is also driven by the firmware's own state machine and composite handlers, e.g. `sf/firmware/controller_teensy41.ino:284`, `sf/firmware/controller_teensy41.ino:1064`, `sf/firmware/controller_teensy41.ino:1306` |
| Valve-position preset vocabulary (`VALVE_POSITIONS`) | Declared as a bare constant class, `fv2/software/fluidics/control/_def.py:74-82`; `sf/software/fluidics/control/_def.py:74-82` | [ABSENT: predicate=`rg -n "VALVE_POSITIONS\." --glob '!**/tests/**'` scope=`fv2/software/`] [ABSENT: predicate=`rg -n "VALVE_POSITIONS\." --glob '!**/tests/**'` scope=`sf/software/`] [ABSENT: predicate=`rg -n "VALVE_POSITIONS\." --glob '!**/tests/**'` scope=`software/control/`] | Hardware scripts only: `fv2/software/tests/startup.py:36`, `fv2/software/tests/startup.py:39`, `fv2/software/tests/startup.py:56`; `sf/software/tests/hardware/startup.py:36`, `sf/software/tests/hardware/startup.py:39`, `sf/software/tests/hardware/startup.py:56` |
| Bank initialisation (`INITIALIZE_VALVES`) | No wrapper — [ABSENT: predicate=`rg -n "class .*Solenoid"` scope=`fv2/software/fluidics/`] [ABSENT: predicate=`rg -n "class .*Solenoid"` scope=`sf/software/fluidics/`] | [ABSENT: predicate=`rg -n "CMD_SET\.INITIALIZE_VALVES" --glob '!**/tests/**' --glob '!**/control/controller.py'` scope=`fv2/software/`] [ABSENT: predicate=`rg -n "CMD_SET\.INITIALIZE_VALVES" --glob '!**/tests/**' --glob '!**/control/controller.py'` scope=`sf/software/`] [ABSENT: predicate=`rg -n "CMD_SET\.INITIALIZE_VALVES" --glob '!**/tests/**' --glob '!**/control/controller.py'` scope=`software/control/`] | `fv2/software/tests/startup.py:18` and `fv2/software/tests/demo.py:50`; `sf/software/tests/hardware/startup.py:18` and `sf/software/tests/hardware/demo.py:50` |

The rotary selector valves are the only valve class on a production path, and they reach it through
exactly one wrapper pair — `SelectorValve` and `SelectorValveSystem`
(`fv2/software/fluidics/control/selector_valve.py:3`, `fv2/software/fluidics/control/selector_valve.py:22`;
`sf/software/fluidics/control/selector_valve.py:4`, `sf/software/fluidics/control/selector_valve.py:32`) {BOTH}.
`FLA-F-010`

_Provenance: recon-fluidics-v2.md §2, §11; recon-fluidics.md §2.3._

## 3. Actuation

### 3.1 The four actuation subsystems

| Subsystem | Device | Link + parameters | Through MCU? | Quantity commanded | Completion detection | Anchor | Target |
|---|---|---|---|---|---|---|---|
| Syringe pump | Tecan Cavro XCalibur-D | RS-232, **9600 baud**, discovered by USB serial-number match; OEM frame `[0x02][addr][seq][cmd bytes][0x03][XOR checksum]` with address `tecan_addr + 0x31`; read timeout **0.1 s** and **5** send attempts, both left at their library defaults | no | A **discrete speed code 0–40** plus a plunger displacement in encoder steps — never a flow-rate setpoint | Two modes: `waitReady()` when `block_pump=True`, otherwise `wait_for_stop(t)` — `time.sleep` for the analytically estimated duration, then poll `_checkReady()` every 0.5 s | `fv2/software/fluidics/control/syringe_pump.py:12-30`, `fv2/software/fluidics/control/syringe_pump.py:61-72`, `fv2/software/fluidics/control/syringe_pump.py:111-117`; frame build `fv2/software/fluidics/control/tecancavro/tecanapi.py:82-91`, checksum `fv2/software/fluidics/control/tecancavro/tecanapi.py:108-121`; attempts and timeout `fv2/software/fluidics/control/tecancavro/transport.py:112-113`, `fv2/software/fluidics/control/tecancavro/transport.py:126-144`; `sf/software/fluidics/control/syringe_pump.py:12-30`, `sf/software/fluidics/control/syringe_pump.py:61-72`, `sf/software/fluidics/control/syringe_pump.py:111-120` | BOTH |
| Disc pump | TTP piezo disc pump | Through the Teensy: host sends an opcode, firmware speaks an ASCII register protocol `#R%d\n` / `#W%d,%d\n` (`sf/firmware/TTP.h:59-61`) at 115200 on `Serial3` (`sf/firmware/_defs.h:44`) | yes | **Power in milliwatts**, 0…`TTP_MAX_PW = 1000` (`fv2/software/fluidics/control/_def.py:30`), open loop only; the assert message names the unit (`fv2/software/fluidics/control/controller.py:525`) | `wait_for_completion` on the status byte after each power change; the aspirate dwell is a host-side sleep, not a device report | `fv2/software/fluidics/control/disc_pump.py:4-22`; `sf/software/fluidics/control/disc_pump.py:4-36`; firmware handler `sf/firmware/controller_teensy41.ino:903-933` | BOTH |
| Firmware closed-loop controllers | Two `AutoBangBang` and three `AutoPID` instances over three global readings | None — wholly on-MCU; the host only loads gains and selects a loop | yes | Normalised uint16 gain fractions of `KP_MAX = 8`, `KI_MAX = 1`, `KD_MAX = 8` plus a setpoint; output drives the disc pump | Device-side: debounce latches and the state machine terminate the composite operations; the host sees only the status byte | Declarations `sf/firmware/controller_teensy41.ino:26-30`, run every loop iteration `sf/firmware/controller_teensy41.ino:96-100`, output `sf/firmware/controller_teensy41.ino:327`; gain normalisation `fv2/software/fluidics/control/controller.py:450-464`, `sf/software/fluidics/control/controller.py:451-465`; limits `sf/firmware/_defs.h:11-13` | SF@HEAD |
| Temperature controller | TE-Technology TCM-style controller | Plain serial ASCII, **57600 baud, 0.5 s read timeout**, discovered by serial number; wire form `f"{module}:{command}\r"` under a `threading.Lock` | no | A setpoint in °C per channel (`TCADJTEMP=<t>`), channels addressed as the literal strings `TC1`/`TC2` | PINNED: none — the cached readings the stabilisation wait tests are never updated. SF@HEAD: poll `TCACTUALTEMP?` per channel once a second until every channel is within tolerance | `fv2/software/fluidics/control/temperature_controller.py:10-16`, `fv2/software/fluidics/control/temperature_controller.py:29-35`, `fv2/software/fluidics/control/temperature_controller.py:47-53`; `sf/software/fluidics/control/temperature_controller.py:16-27`, `sf/software/fluidics/control/temperature_controller.py:63-69`, `sf/software/fluidics/control/temperature_controller.py:86-88`; see `§3.5` | BOTH |

The syringe pump is the one actuator whose link **bypasses the MCU entirely**: it is opened directly
by the host at 9600 baud (`fv2/software/fluidics/control/syringe_pump.py:17`;
`sf/software/fluidics/control/syringe_pump.py:17`) {BOTH}, and it is the one link in the stack that carries a
real integrity field — an XOR checksum verified on receive, a bad checksum being reported as
"no frame yet" so the transport retries
(`fv2/software/fluidics/control/tecancavro/tecanapi.py:108-121`, `fv2/software/fluidics/control/tecancavro/tecanapi.py:123`, `fv2/software/fluidics/control/tecancavro/tecanapi.py:51-80`) {BOTH}. That
asymmetry is the sharpest way to state `§1.4`: the actuator the host talks to directly has framing
integrity and bounded retries; the actuator bus that carries valves, disc pump and all telemetry has
neither.

Two completion paths are unbounded {BOTH}. `Syringe._waitReady` loops on
`while (start - time.time()) < (start + timeout)`
(`fv2/software/fluidics/control/tecancavro/syringe.py:124`), whose left side is at most zero and whose
right side is an epoch-scale value, so the condition is always true and the `SyringeTimeout` beneath
it (`fv2/software/fluidics/control/tecancavro/syringe.py:130`) is unreachable — the "timeout" is an infinite loop.
`FLA-F-011` `SyringePump.wait_for_stop` polls every 0.5 s with
no timeout and no iteration cap (`fv2/software/fluidics/control/syringe_pump.py:111-117`;
`sf/software/fluidics/control/syringe_pump.py:111-120`); one generation additionally never consults
the abort latch inside that loop, so an abort during a long move does not release the wait
(`fv2/software/fluidics/control/syringe_pump.py:111-117` against the latch set at `fv2/software/fluidics/control/syringe_pump.py:104-106`) while
the other checks it (`sf/software/fluidics/control/syringe_pump.py:114-116`).
`FLA-F-012`

The disc pump's dwell diverges the same way. The aspiration is an uninterruptible sleep
(`time.sleep(time_s)`, `fv2/software/fluidics/control/disc_pump.py:12`) with no abort path in the
class at all {PINNED}; it is a wait on a `threading.Event` that `abort()` sets, stopping the pump
first (`sf/software/fluidics/control/disc_pump.py:24`, `sf/software/fluidics/control/disc_pump.py:13-19`) {SF@HEAD}.
`FLA-F-013`

Error recovery on the syringe link is silent {BOTH}: `_syringeErrorHandler` wraps each send, and on
codes 7 (not initialised), 9 (plunger overload) and 10 (valve overload) it re-runs `init()` and
**replays the last command**, leaving no record other than a debug log that is off by default
(`fv2/software/fluidics/control/tecancavro/models.py:724-760`, replay at `fv2/software/fluidics/control/tecancavro/models.py:750`, log calls at `fv2/software/fluidics/control/tecancavro/models.py:734`,
`fv2/software/fluidics/control/tecancavro/models.py:740`, `fv2/software/fluidics/control/tecancavro/models.py:754`; the log's gate is `§4.3`). All other codes reset the chain and re-raise.
`FLA-F-014`

### 3.2 Command chaining and the coexisting unit systems

**Chaining is the syringe pump's core mechanic** {BOTH}. `dispense` and `extract` move nothing: they
append to `XCaliburD.cmd_chain` and accumulate an estimated `exec_time`
(`fv2/software/fluidics/control/syringe_pump.py:77-91` calling
`fv2/software/fluidics/control/tecancavro/models.py:402-410` for extract and `fv2/software/fluidics/control/tecancavro/models.py:411-423` for
dispense). Nothing actuates until
`SyringePump.execute` calls `executeChain`, which appends the `R` execute character and sends the
whole accumulated string (`fv2/software/fluidics/control/syringe_pump.py:61-72` →
`fv2/software/fluidics/control/tecancavro/models.py:275-292`), always with `minimal_reset=True`
(`fv2/software/fluidics/control/syringe_pump.py:65`;
`sf/software/fluidics/control/syringe_pump.py:65`). `reset_chain` discards a pending chain
(`fv2/software/fluidics/control/syringe_pump.py:57-59`) and `set_wait` chains an `M<ms>` delay (`fv2/software/fluidics/control/syringe_pump.py:54-55`). This is why the
operations layer interleaves several `extract`/`dispense` calls and then a single `execute`.

**Three unit systems coexist in the pump path** {BOTH}:

1. **Microlitres** at the `SyringePump` API surface — `dispense(port, volume, speed_code)` and
   `extract(port, volume, speed_code)` take `volume` in µL
   (`fv2/software/fluidics/control/syringe_pump.py:77`, `fv2/software/fluidics/control/syringe_pump.py:85`).
2. **Encoder steps** on the wire. Conversion is `_ulToSteps`:
   `volume_ul * (3000 / syringe_ul)` in standard mode and `volume_ul * (24000 / syringe_ul)` in
   microstep mode (`fv2/software/fluidics/control/tecancavro/models.py:850-867`, branches at
   `fv2/software/fluidics/control/tecancavro/models.py:863-866`). `microstep=False` is forced at construction
   (`fv2/software/fluidics/control/syringe_pump.py:23`), so a full stroke is 3000 steps, recorded
   host-side as `self.range = 3000` (`fv2/software/fluidics/control/syringe_pump.py:30`).
3. **Speed codes 0–40**, a discrete index rather than a rate. `SPEED_SEC_MAPPING` maps each code to
   seconds per full stroke, from 1.25 s to 600 s
   (`fv2/software/fluidics/control/syringe_pump.py:6-9`); the device-facing table
   `XCaliburD.SPEED_CODES` maps the same codes to pulses per second
   (`fv2/software/fluidics/control/tecancavro/models.py:34-40`). Higher code means slower, so the
   configured `speed_code_limit` applied as `max(speed_code, self.speed_code_limit)`
   (`fv2/software/fluidics/control/syringe_pump.py:80`, `fv2/software/fluidics/control/syringe_pump.py:88`) is a floor on the code and therefore a
   **ceiling on speed**.

**The API, its docstring and the UI disagree by a factor of 1000** {BOTH}. `get_flow_rate(speed_code)`
computes `volume * 60 / (SPEED_SEC_MAPPING[speed_code] * 1000)` with `volume` in µL, i.e. it returns
**mL/min** (`fv2/software/fluidics/control/syringe_pump.py:119-120`). Its inverse
`flow_rate_to_speed_code(target_flow_rate)` computes `target_time = volume * 60 / target_flow_rate`,
which is only dimensionally correct if the argument is in **µL/min**, and its docstring says so
(`fv2/software/fluidics/control/syringe_pump.py:122-130`, docstring `fv2/software/fluidics/control/syringe_pump.py:126`). The standalone GUI takes
the first function's output and labels it `"{rate} mL/min"`
(`fv2/software/gui.py:478`) — correct for that function, and inconsistent with the unit the inverse
consumes. The two are inverses only up to the 1000× factor.
`FLA-F-015`

The pump also carries its **own** four-port distribution valve, distinct from the rotary selector
valves of `§2`, whose ports come from configuration keys `waste_port`, `extract_port`,
`dispense_port` — and whose `waste_port` is overridden by a hardcoded literal {PINNED}: see `§4.5`.

### 3.3 Firmware closed-loop controllers

**Target scope: SF@HEAD.** The other generation ships no firmware (`§1.5`), so nothing in this
subsection can be asserted for it; what exists there is the host-side encoder of the corresponding
opcodes (`fv2/software/fluidics/control/controller.py:399-442` bang-bang parameters, `fv2/software/fluidics/control/controller.py:443-501` PID
parameters, `fv2/software/fluidics/control/controller.py:554-565` loop selection).

Five controllers are declared over three global readings — `fluid_in_bb` and `fluid_out_bb`
bang-bang on flow, `fluid_out_pid` PID on flow, `pressure_press_pid` and `pressure_vacuum_pid` PID on
pressure and vacuum (`sf/firmware/controller_teensy41.ino:26-30`). All five `.run()` on **every**
iteration of the main loop, unconditionally
(`sf/firmware/controller_teensy41.ino:96-100`); a running loop's output is written to the disc pump as
`discpump.set_target(global_power_out)` (`sf/firmware/controller_teensy41.ino:327`). `BEGIN_CLOSED_LOOP` and `STOP_CLOSED_LOOP` select or
release one loop (`sf/firmware/controller_teensy41.ino:935-974`, `sf/firmware/controller_teensy41.ino:975-990`), `disableControlLoops()` stops all five and zeroes the pump
(`sf/firmware/controller_teensy41.ino:505-515`), and `SET_PUMP_PWR_OPEN_LOOP` calls that disable **first**, so an open-loop power command
always wins over a running loop (`sf/firmware/controller_teensy41.ino:913`).

Gains cross the wire pre-normalised: the host divides each gain by its limit and scales to uint16
(`sf/software/fluidics/control/controller.py:451-465`, mirrored limits `sf/firmware/_defs.h:11-13`),
so the wire carries a fraction and the firmware reconstitutes the gain. Whether any of this is
reachable from a sequence is `§3.4`.

### 3.4 Production opcode set and unreachable capabilities

The opcode namespace is 24 values, `CLEAR = 0` through `EJECT_MEDIUM = 23`, declared identically in
both trees (`fv2/software/fluidics/control/_def.py:42-66`;
`sf/software/fluidics/control/_def.py:42-66`) {BOTH}
[COUNT n=24 predicate=`rg -c '^.{31}= [0-9]'` scope=`fv2/software/fluidics/control/_def.py`] [COUNT n=24 predicate=`rg -c '^.{31}= [0-9]'` scope=`sf/software/fluidics/control/_def.py`].

**Exactly five of the twenty-four are exercised by production paths, in each generation** — complete
with respect to the predicate and scope below, not asserted exhaustive:
[PREDICATE-COMPLETE: predicate=`rg -n -o "CMD_SET\.[A-Z_0-9]+" --glob '*.py' --glob '!**/tests/**' --glob '!**/control/controller.py' software/fluidics_v2/software/ fluidics/software/ software/control/fluidics.py` scope=`the two fluidics software trees plus the Squid-side facade`]
[COUNT n=5 predicate=`rg -o --no-filename --no-line-number "CMD_SET\.[A-Z_0-9]+" --glob '*.py' --glob '!**/tests/**' --glob '!**/control/controller.py' software/fluidics_v2/software/ fluidics/software/ software/control/fluidics.py \| sort -u \| wc -l` scope=`the two fluidics software trees plus the Squid-side facade`]
The five are distinct opcode **names**, not occurrences: the same enumeration without the reduce stage
returns nineteen call sites
[COUNT n=19 predicate=`rg -o --no-filename --no-line-number "CMD_SET\.[A-Z_0-9]+" --glob '*.py' --glob '!**/tests/**' --glob '!**/control/controller.py' software/fluidics_v2/software/ fluidics/software/ software/control/fluidics.py \| wc -l` scope=`the two fluidics software trees plus the Squid-side facade`],
so `n=5` carries `\| sort -u \| wc -l` and states what its own predicate returns (`§1.4.4` of `map-00`).

1. `CLEAR = 0` — `software/control/fluidics.py:111` {SQUID-SIDE}, `fv2/software/gui.py:715` and
   `fv2/software/run_sequences.py:64` {PINNED}, `sf/software/gui.py:1100` and
   `sf/software/run_sequences.py:72` {SF@HEAD}.
2. `INITIALIZE_DISC_PUMP = 1` — `fv2/software/fluidics/control/disc_pump.py:7` {PINNED},
   `sf/software/fluidics/control/disc_pump.py:10` {SF@HEAD}.
3. `INITIALIZE_ROTARY = 6` — `fv2/software/fluidics/control/selector_valve.py:12` {PINNED},
   `sf/software/fluidics/control/selector_valve.py:14` {SF@HEAD}.
4. `SET_ROTARY_VALVE = 11` — `fv2/software/fluidics/control/selector_valve.py:18` {PINNED},
   `sf/software/fluidics/control/selector_valve.py:20` {SF@HEAD}.
5. `SET_PUMP_PWR_OPEN_LOOP = 12` — `fv2/software/fluidics/control/disc_pump.py:11`, `fv2/software/fluidics/control/disc_pump.py:13`, `fv2/software/fluidics/control/disc_pump.py:17`,
   `fv2/software/fluidics/control/disc_pump.py:21` {PINNED}, `sf/software/fluidics/control/disc_pump.py:22`, `sf/software/fluidics/control/disc_pump.py:25`, `sf/software/fluidics/control/disc_pump.py:29`, `sf/software/fluidics/control/disc_pump.py:34` {SF@HEAD}.

The scope excludes the encoder module itself, because every opcode appears there by construction as
an `if`/`elif` arm, and excludes the hardware test scripts, which are the *only* other callers. The
two figures are re-derived rather than adopted: the recorded value of both count tokens above is the
one this artifact's own predicates produce at the revisions of `map-00 §2`, and the derivation with
its raw output is recorded in `checks/selfcheck-task-03.md`.

**Unreachable capabilities.** The remaining nineteen opcodes have a complete host encoder and, where
firmware exists, a complete device handler, but no production caller. `Only callers` names the sole
call sites in each tree; the hardware scripts are `fv2/software/tests/startup.py` and
`fv2/software/tests/demo.py` {PINNED} and `sf/software/tests/hardware/startup.py` and
`sf/software/tests/hardware/demo.py` {SF@HEAD}.

| Capability | Encoder anchor | Only callers |
|---|---|---|
| Pressure-sensor initialisation (`INITIALIZE_PRESSURE_SENSOR = 2`) | `fv2/software/fluidics/control/controller.py:369-376`; `sf/software/fluidics/control/controller.py:370-377` | `fv2/software/tests/startup.py:15`, `fv2/software/tests/startup.py:16`, `fv2/software/tests/demo.py:28`, `fv2/software/tests/demo.py:29`; `sf/software/tests/hardware/startup.py:15`, `sf/software/tests/hardware/startup.py:16`, `sf/software/tests/hardware/demo.py:28`, `sf/software/tests/hardware/demo.py:29` |
| Flow-sensor initialisation (`INITIALIZE_FLOW_SENSOR = 3`) | `fv2/software/fluidics/control/controller.py:377-390`; `sf/software/fluidics/control/controller.py:378-391` | `fv2/software/tests/startup.py:17`, `fv2/software/tests/demo.py:39`; `sf/software/tests/hardware/startup.py:17`, `sf/software/tests/hardware/demo.py:39` |
| Bubble-sensor initialisation (`INITIALIZE_BUBBLE_SENSORS = 4`) | `fv2/software/fluidics/control/controller.py:391-394`; `sf/software/fluidics/control/controller.py:392-395` | `fv2/software/tests/startup.py:58`, `fv2/software/tests/demo.py:18`; `sf/software/tests/hardware/startup.py:58`, `sf/software/tests/hardware/demo.py:18` |
| Solenoid-bank initialisation (`INITIALIZE_VALVES = 5`) | `fv2/software/fluidics/control/controller.py:395-398`; `sf/software/fluidics/control/controller.py:396-399` | `fv2/software/tests/startup.py:18`, `fv2/software/tests/demo.py:50`; `sf/software/tests/hardware/startup.py:18`, `sf/software/tests/hardware/demo.py:50` |
| Bang-bang gain load (`INITIALIZE_BANG_BANG_PARAMS = 7`) | `fv2/software/fluidics/control/controller.py:399-442`; `sf/software/fluidics/control/controller.py:400-443`; firmware `sf/firmware/controller_teensy41.ino:721-766` | `fv2/software/tests/startup.py:76`, `fv2/software/tests/startup.py:77`, `fv2/software/tests/startup.py:97`; `sf/software/tests/hardware/startup.py:76`, `sf/software/tests/hardware/startup.py:77`, `sf/software/tests/hardware/startup.py:97` |
| PID gain load (`INITIALIZE_PID_PARAMS = 8`) | `fv2/software/fluidics/control/controller.py:443-501`; `sf/software/fluidics/control/controller.py:444-502`; firmware `sf/firmware/controller_teensy41.ino:767-825` | `fv2/software/tests/startup.py:87`, `fv2/software/tests/startup.py:88`, `fv2/software/tests/startup.py:98`; `sf/software/tests/hardware/startup.py:87`, `sf/software/tests/hardware/startup.py:88`, `sf/software/tests/hardware/startup.py:98` |
| Solenoid bank, bulk 16-bit (`SET_SOLENOID_VALVES = 9`) | `fv2/software/fluidics/control/controller.py:502-511`; `sf/software/fluidics/control/controller.py:503-512`; firmware `sf/firmware/controller_teensy41.ino:826-841` | `fv2/software/tests/startup.py:36`, `fv2/software/tests/startup.py:39`, `fv2/software/tests/startup.py:56`; `sf/software/tests/hardware/startup.py:36`, `sf/software/tests/hardware/startup.py:39`, `sf/software/tests/hardware/startup.py:56` |
| Solenoid bank, single output (`SET_SOLENOID_VALVE = 10`) | `fv2/software/fluidics/control/controller.py:512-522`; `sf/software/fluidics/control/controller.py:513-523`; firmware `sf/firmware/controller_teensy41.ino:843-866` | `fv2/software/tests/demo.py:58`, `fv2/software/tests/demo.py:67`; `sf/software/tests/hardware/demo.py:58`, `sf/software/tests/hardware/demo.py:67` |
| Closed-loop start (`BEGIN_CLOSED_LOOP = 13`) | `fv2/software/fluidics/control/controller.py:554-561`; `sf/software/fluidics/control/controller.py:555-562`; firmware `sf/firmware/controller_teensy41.ino:935-974` | [ABSENT: predicate=`rg -n "CMD_SET\\.BEGIN_CLOSED_LOOP" --glob '!**/control/controller.py'` scope=`fv2/software/`] [ABSENT: predicate=`rg -n "CMD_SET\\.BEGIN_CLOSED_LOOP" --glob '!**/control/controller.py'` scope=`sf/software/`] [ABSENT: predicate=`rg -n "CMD_SET\\.BEGIN_CLOSED_LOOP" --glob '!**/control/controller.py'` scope=`software/control/`] — no caller at all, including the hardware scripts, which reach the loops only through the volume composites below |
| Closed-loop stop (`STOP_CLOSED_LOOP = 14`) | `fv2/software/fluidics/control/controller.py:562-565`; `sf/software/fluidics/control/controller.py:563-566`; firmware `sf/firmware/controller_teensy41.ino:975-990` | [ABSENT: predicate=`rg -n "CMD_SET\\.STOP_CLOSED_LOOP" --glob '!**/control/controller.py'` scope=`fv2/software/`] [ABSENT: predicate=`rg -n "CMD_SET\\.STOP_CLOSED_LOOP" --glob '!**/control/controller.py'` scope=`sf/software/`] [ABSENT: predicate=`rg -n "CMD_SET\\.STOP_CLOSED_LOOP" --glob '!**/control/controller.py'` scope=`software/control/`] |
| Line clearing (`CLEAR_LINES = 15`) | `fv2/software/fluidics/control/controller.py:594-616`; `sf/software/fluidics/control/controller.py:595-617`; firmware `sf/firmware/controller_teensy41.ino:1043-1087` | `fv2/software/tests/startup.py:53`, `fv2/software/tests/startup.py:55`, `fv2/software/tests/startup.py:108`, `fv2/software/tests/startup.py:117`, `fv2/software/tests/startup.py:119`; `sf/software/tests/hardware/startup.py:53`, `sf/software/tests/hardware/startup.py:55`, `sf/software/tests/hardware/startup.py:108`, `sf/software/tests/hardware/startup.py:117`, `sf/software/tests/hardware/startup.py:119` |
| Load fluid to sensor (`LOAD_FLUID_TO_SENSOR = 16`) | `fv2/software/fluidics/control/controller.py:617-632`; `sf/software/fluidics/control/controller.py:618-633`; firmware `sf/firmware/controller_teensy41.ino:1088-1130` | `fv2/software/tests/startup.py:63`; `sf/software/tests/hardware/startup.py:63` |
| Volume-targeted load (`LOAD_FLUID_VOLUME = 17`) | `fv2/software/fluidics/control/controller.py:644-692`; `sf/software/fluidics/control/controller.py:645-693`; firmware `sf/firmware/controller_teensy41.ino:1151-1219` | `fv2/software/tests/startup.py:69`, `fv2/software/tests/startup.py:79`, `fv2/software/tests/startup.py:90`, `fv2/software/tests/startup.py:100`; `sf/software/tests/hardware/startup.py:69`, `sf/software/tests/hardware/startup.py:79`, `sf/software/tests/hardware/startup.py:90`, `sf/software/tests/hardware/startup.py:100` |
| Volume-targeted unload (`UNLOAD_FLUID_VOLUME = 18`) | `fv2/software/fluidics/control/controller.py:644-692`; `sf/software/fluidics/control/controller.py:645-693`; firmware `sf/firmware/controller_teensy41.ino:1220-1294` | `fv2/software/tests/startup.py:74`, `fv2/software/tests/startup.py:84`, `fv2/software/tests/startup.py:95`, `fv2/software/tests/startup.py:105`; `sf/software/tests/hardware/startup.py:74`, `sf/software/tests/hardware/startup.py:84`, `sf/software/tests/hardware/startup.py:95`, `sf/software/tests/hardware/startup.py:105` |
| Vent (`VENT_VB0 = 19`) | `fv2/software/fluidics/control/controller.py:693-709`; `sf/software/fluidics/control/controller.py:694-710`; firmware `sf/firmware/controller_teensy41.ino:1295-1315` | `fv2/software/tests/startup.py:60`, `fv2/software/tests/startup.py:65`, `fv2/software/tests/startup.py:120`; `sf/software/tests/hardware/startup.py:60`, `sf/software/tests/hardware/startup.py:65`, `sf/software/tests/hardware/startup.py:120` |
| Volume-integration setting (`VOL_INTEGRATE_SETTING = 20`) | `fv2/software/fluidics/control/controller.py:633-643`; `sf/software/fluidics/control/controller.py:634-644`; firmware `sf/firmware/controller_teensy41.ino:1131-1150` | [ABSENT: predicate=`rg -n "CMD_SET\\.VOL_INTEGRATE_SETTING" --glob '!**/control/controller.py'` scope=`fv2/software/`] [ABSENT: predicate=`rg -n "CMD_SET\\.VOL_INTEGRATE_SETTING" --glob '!**/control/controller.py'` scope=`sf/software/`] [ABSENT: predicate=`rg -n "CMD_SET\\.VOL_INTEGRATE_SETTING" --glob '!**/control/controller.py'` scope=`software/control/`] |
| Remove all medium (`REMOVE_ALL_MEDIUM = 21`) | `fv2/software/fluidics/control/controller.py:566-593`; `sf/software/fluidics/control/controller.py:567-594`; firmware `sf/firmware/controller_teensy41.ino:991-1042` | `fv2/software/tests/startup.py:113`; `sf/software/tests/hardware/startup.py:113` |
| Delay (`DELAY_MS = 22`) | `fv2/software/fluidics/control/controller.py:710-720`; `sf/software/fluidics/control/controller.py:711-721`; firmware `sf/firmware/controller_teensy41.ino:1316-1330` | `fv2/software/tests/startup.py:35`, `fv2/software/tests/startup.py:71`, `fv2/software/tests/startup.py:81`, `fv2/software/tests/startup.py:92`, `fv2/software/tests/startup.py:102`; `sf/software/tests/hardware/startup.py:35`, `sf/software/tests/hardware/startup.py:71`, `sf/software/tests/hardware/startup.py:81`, `sf/software/tests/hardware/startup.py:92`, `sf/software/tests/hardware/startup.py:102` |
| Eject medium (`EJECT_MEDIUM = 23`) | `fv2/software/fluidics/control/controller.py:566-593`; `sf/software/fluidics/control/controller.py:567-594`; firmware `sf/firmware/controller_teensy41.ino:991-1042` | `fv2/software/tests/startup.py:111`; `sf/software/tests/hardware/startup.py:111` |

So the entire closed-loop control surface of `§3.3` — five controllers implemented, tuned and run on
every firmware loop iteration — is reachable from no sequence: the two loop-selection opcodes have no
caller anywhere, and the composites that do carry a loop type and a setpoint are called only from a
hardware script. Neither operations class touches any of it; both use syringe chains plus the
open-loop disc pump only.
`FLA-F-016`
`FLA-F-017`

### 3.5 Temperature control per generation

| Subject | PINNED + anchor | SF@HEAD + anchor |
|---|---|---|
| Readback | `TCACTUALTEMP?` parsed by **fixed-offset slicing**, `float(response[17:])`, inside a bare `except:` that substitutes the **previous cached value** — so a dead or timing-out controller reports a plausible frozen temperature indefinitely (`fv2/software/fluidics/control/temperature_controller.py:59-68`). The cache is seeded to 0 (`fv2/software/fluidics/control/temperature_controller.py:22-23`). Setpoint readback slices `float(response[14:])` (`fv2/software/fluidics/control/temperature_controller.py:37-45`). Error detection is positional and raises `IndexError` on an empty response, since it indexes `response[:4]` before testing it (`fv2/software/fluidics/control/temperature_controller.py:29-35`) | Same fixed offsets, but the substitution is narrowed to `except ValueError` and indexed per channel (`sf/software/fluidics/control/temperature_controller.py:103-110`); channels become 0-indexed lists sized by a `channels` argument validated to 1 or 2 (`sf/software/fluidics/control/temperature_controller.py:16-21`, `sf/software/fluidics/control/temperature_controller.py:32-34`); output-enable state is readable and writable via `TCSW?`/`TCSW=` (`sf/software/fluidics/control/temperature_controller.py:75-79`, `sf/software/fluidics/control/temperature_controller.py:94-101`), which has no counterpart in the other generation |
| Stabilization wait | `OpenChamberOperations.set_temperature` loops on `abs(self.tc.t1 - target) <= 1 and abs(self.tc.t1 - target)` (`fv2/software/fluidics/open_chamber_operations.py:141-152`, condition at `fv2/software/fluidics/open_chamber_operations.py:147`). Channel 1 is tested **twice** — channel 2 is never tested — and the second conjunct is a bare truthiness test on a float, so it is false exactly when the difference is zero. Since the cached reading is never updated (row below), the loop can only exit through `TimeoutError` after the 300 s default (`fv2/software/fluidics/open_chamber_operations.py:149-150`) | `sequence_utils.set_temperature` sets every channel, then once a second re-reads **every** channel with `get_actual_temperature` and exits when all are within `tolerance_celsius`, raising `OperationError` past `stabilization_timeout_seconds` and returning early if the abort latch is set (`sf/software/fluidics/sequence_utils.py:8-34`). Defaults are 1.0 °C and 300 s (`sf/software/fluidics/control/temperature_controller.py:16-17`). Both operations classes route through it (`sf/software/fluidics/merfish_operations.py:31-32`; `sf/software/fluidics/open_chamber_operations.py:276-277`) |
| Constructed-but-unstarted thread | The 1 s poller thread is constructed as a daemon at `fv2/software/fluidics/control/temperature_controller.py:26` (and again in the simulation class at `fv2/software/fluidics/control/temperature_controller.py:88`) and **never started** — [ABSENT: predicate=`rg -n "actual_temp_updating_thread\.start\(\)"` scope=`fv2/software/`] [ABSENT: predicate=`rg -n "actual_temp_updating_thread\.start\(\)"` scope=`software/control/`]. So the cached readings stay 0 forever (`fv2/software/fluidics/control/temperature_controller.py:22-23`) and the callback at `fv2/software/fluidics/control/temperature_controller.py:76-78` never fires. `FLA-F-018` | The thread is constructed the same way (`sf/software/fluidics/control/temperature_controller.py:38-40`) and started from **exactly one** site, the standalone GUI's temperature pane (`sf/software/gui.py:1000`, callback wired the line before at `sf/software/gui.py:999`). No start exists on the command-line path — [ABSENT: predicate=`rg -n "actual_temp_updating_thread\.start\(\)"` scope=`sf/software/run_sequences.py`] [ABSENT: predicate=`rg -n "actual_temp_updating_thread\.start\(\)"` scope=`sf/software/fluidics/`] — so headless runs still have stale caches; the stabilisation wait above is unaffected because it re-reads the device rather than the cache |

_Provenance: recon-fluidics-v2.md §3, §4, §11; recon-fluidics.md §2.4._

## 4. Telemetry acquisition and disposition

### 4.1 Disposition of every acquired telemetry value

Complete with respect to the predicate and scope below, not asserted exhaustive.
[PREDICATE-COMPLETE: predicate=`rg -n "msg\[[0-9]+\]|getPlungerPos|getCurPort|TCACTUALTEMP|TCADJTEMP|TCSW" software/fluidics_v2/software/fluidics/control/ fluidics/software/fluidics/control/` scope=`**/fluidics/control/`]

`Disposition` is a set drawn from `in-memory-overwritten`, `returned-and-discarded`, `printed`,
`persisted-gated`, `never-populated`. `Gate` names the flag that makes `Persisted in production`
read `No`. Where a row's behaviour diverges the divergence is stated inside the cell and the row's
`Target` stays `BOTH`; the two gates are the same flag in both trees.

| Value | Source | Wire location | Decode anchor | Disposition | Persisted in production | Gate | Consumer | Target |
|---|---|---|---|---|---|---|---|---|
| Command UID echo | mcu-status-frame | 0-1 | `fv2/software/fluidics/control/controller.py:240`; `sf/software/fluidics/control/controller.py:242` | in-memory-overwritten, persisted-gated, printed | No | `log_measurements`, default `False` (`fv2/software/fluidics/control/controller.py:154`; `sf/software/fluidics/control/controller.py:154`) | [ABSENT: predicate=`rg -n "MCU_received_command_UID" --glob '!**/control/controller.py'` scope=`fv2/software/`] [ABSENT: predicate=`rg -n "MCU_received_command_UID" --glob '!**/control/controller.py'` scope=`sf/software/`] [ABSENT: predicate=`rg -n "MCU_received_command_UID" --glob '!**/control/controller.py'` scope=`software/control/`] — decoded, formatted into the CSV line, never read | BOTH |
| Command opcode echo | mcu-status-frame | 2 | `fv2/software/fluidics/control/controller.py:241`; `sf/software/fluidics/control/controller.py:243` | in-memory-overwritten, persisted-gated, printed | No | as above | [ABSENT: predicate=`rg -n "MCU_received_command\b" --glob '!**/control/controller.py'` scope=`fv2/software/`] [ABSENT: predicate=`rg -n "MCU_received_command\b" --glob '!**/control/controller.py'` scope=`sf/software/`] [ABSENT: predicate=`rg -n "MCU_received_command\b" --glob '!**/control/controller.py'` scope=`software/control/`] — the value that would detect desync, unread because the check is commented out (`§1.4`) | BOTH |
| Command execution status | mcu-status-frame | 3 | `fv2/software/fluidics/control/controller.py:242`; `sf/software/fluidics/control/controller.py:244` | in-memory-overwritten, returned-and-discarded, persisted-gated, printed | No | as above | PINNED: it is the return value of the status read and of the completion wait (`fv2/software/fluidics/control/controller.py:341`, `fv2/software/fluidics/control/controller.py:198`), discarded at every production call site — `fv2/software/fluidics/control/selector_valve.py:54`, `fv2/software/fluidics/control/selector_valve.py:58`, `fv2/software/fluidics/control/selector_valve.py:64` and `fv2/software/fluidics/control/disc_pump.py:14`, `fv2/software/fluidics/control/disc_pump.py:18`, `fv2/software/fluidics/control/disc_pump.py:22`. SF@HEAD: read inside the completion wait itself (`sf/software/fluidics/control/controller.py:195-197`), then the whole dict returned (`sf/software/fluidics/control/controller.py:342`) and dropped by callers | BOTH |
| MCU internal program (device state) | mcu-status-frame | 4 | `fv2/software/fluidics/control/controller.py:243`; `sf/software/fluidics/control/controller.py:245` | in-memory-overwritten, persisted-gated, printed | No | as above | [ABSENT: predicate=`rg -n "MCU_interal_program" --glob '!**/control/controller.py'` scope=`fv2/software/`] [ABSENT: predicate=`rg -n "MCU_interal_program" --glob '!**/control/controller.py'` scope=`sf/software/`] [ABSENT: predicate=`rg -n "MCU_interal_program" --glob '!**/control/controller.py'` scope=`software/control/`] | BOTH |
| Bubble/liquid sensor states 1 and 2 | mcu-status-frame | 5 | `fv2/software/fluidics/control/controller.py:245`; `sf/software/fluidics/control/controller.py:247` | in-memory-overwritten, persisted-gated, printed | No | as above | [ABSENT: predicate=`rg -n "bubble_sensor_states" --glob '!**/control/controller.py'` scope=`fv2/software/`] [ABSENT: predicate=`rg -n "bubble_sensor_states" --glob '!**/control/controller.py'` scope=`sf/software/`] [ABSENT: predicate=`rg -n "bubble_sensor_states" --glob '!**/control/controller.py'` scope=`software/control/`] | BOTH |
| Selector valve positions ×5 | mcu-status-frame | 6-10 | `fv2/software/fluidics/control/controller.py:247-251`; `sf/software/fluidics/control/controller.py:249-253` | in-memory-overwritten, persisted-gated, printed | No | as above | PINNED: [ABSENT: predicate=`rg -n "selector_valves_pos" --glob '!**/control/controller.py'` scope=`fv2/software/`]. SF@HEAD: the one telemetry field with a production reader — `sf/software/fluidics/control/selector_valve.py:28-29`, the move readback of `§2.3` | BOTH |
| Solenoid valve word D1–D16 | mcu-status-frame | 11-12 | `fv2/software/fluidics/control/controller.py:253`; `sf/software/fluidics/control/controller.py:255` | in-memory-overwritten, persisted-gated, printed | No | as above | [ABSENT: predicate=`rg -n "solenoid_valves" --glob '!**/control/controller.py'` scope=`fv2/software/`] [ABSENT: predicate=`rg -n "solenoid_valves" --glob '!**/control/controller.py'` scope=`sf/software/`] [ABSENT: predicate=`rg -n "solenoid_valves" --glob '!**/control/controller.py'` scope=`software/control/`] — and nothing sets these valves in production either (`§2.4`) | BOTH |
| Disc pump power | mcu-status-frame | 13-14 | `fv2/software/fluidics/control/controller.py:255`; `sf/software/fluidics/control/controller.py:257` | in-memory-overwritten, persisted-gated, printed | No | as above | [ABSENT: predicate=`rg -n "measurement_pump_power" --glob '!**/control/controller.py'` scope=`fv2/software/`] [ABSENT: predicate=`rg -n "measurement_pump_power" --glob '!**/control/controller.py'` scope=`sf/software/`] [ABSENT: predicate=`rg -n "measurement_pump_power" --glob '!**/control/controller.py'` scope=`software/control/`] | BOTH |
| Pressure sensors 1–4 | mcu-status-frame | 15-22 | `fv2/software/fluidics/control/controller.py:257-268`; `sf/software/fluidics/control/controller.py:259-270` | never-populated, in-memory-overwritten, persisted-gated, printed | No | as above | Only the hardware script reads them (`fv2/software/tests/startup.py:37`, `fv2/software/tests/startup.py:40`; `sf/software/tests/hardware/startup.py:37`, `sf/software/tests/hardware/startup.py:40`). `never-populated` because no sensor is compiled in — `§4.4`, `§4.5` | BOTH |
| Flow rate, sensor 1 | mcu-status-frame | 23-24 | `fv2/software/fluidics/control/controller.py:270`; `sf/software/fluidics/control/controller.py:272` | in-memory-overwritten, persisted-gated, printed | No | as above | [ABSENT: predicate=`rg -n "flowrates" --glob '!**/control/controller.py'` scope=`fv2/software/`] [ABSENT: predicate=`rg -n "flowrates" --glob '!**/control/controller.py'` scope=`sf/software/`] [ABSENT: predicate=`rg -n "flowrates" --glob '!**/control/controller.py'` scope=`software/control/`] | BOTH |
| Flow rate, sensor 2 | mcu-status-frame | 25-26 | `fv2/software/fluidics/control/controller.py:271`; `sf/software/fluidics/control/controller.py:273` | never-populated, in-memory-overwritten, persisted-gated, printed | No | as above | As above; the device hard-writes zero (`sf/firmware/controller_teensy41.ino:490-491`), yet the field decodes to `0.0` µL/min and occupies a CSV column indistinguishable from a real reading. `FLA-F-019` | BOTH |
| Seconds since command start | mcu-status-frame | 27 | `fv2/software/fluidics/control/controller.py:272`; `sf/software/fluidics/control/controller.py:274` | in-memory-overwritten, persisted-gated, printed | No | as above | [ABSENT: predicate=`rg -n "MCU_CMD_time_elapsed" --glob '!**/control/controller.py'` scope=`fv2/software/`] [ABSENT: predicate=`rg -n "MCU_CMD_time_elapsed" --glob '!**/control/controller.py'` scope=`sf/software/`] [ABSENT: predicate=`rg -n "MCU_CMD_time_elapsed" --glob '!**/control/controller.py'` scope=`software/control/`] | BOTH |
| Integrated volume | mcu-status-frame | 28-29 | `fv2/software/fluidics/control/controller.py:274`; `sf/software/fluidics/control/controller.py:276` | in-memory-overwritten, persisted-gated, printed | No | as above | [ABSENT: predicate=`rg -n "vol_ul" --glob '!**/control/controller.py'` scope=`fv2/software/`] [ABSENT: predicate=`rg -n "vol_ul" --glob '!**/control/controller.py'` scope=`sf/software/`] [ABSENT: predicate=`rg -n "vol_ul" --glob '!**/control/controller.py'` scope=`software/control/`] | BOTH |
| Syringe plunger position | syringe-pump | — | `fv2/software/fluidics/control/syringe_pump.py:40-43` over `fv2/software/fluidics/control/tecancavro/models.py:631`; `sf/software/fluidics/control/syringe_pump.py:40-43` | in-memory-overwritten | No | — | The standalone GUI's progress bar at 2 Hz, inside a bare `except Exception: pass` (`fv2/software/gui.py:636-641`, timer `fv2/software/gui.py:646`; `sf/software/gui.py:772-777`, timer `sf/software/gui.py:782`). Not read by the Squid-side facade — [ABSENT: predicate=`rg -n "get_plunger_position"` scope=`software/control/`] [ABSENT: predicate=`rg -n "get_plunger_position"` scope=`software/squid/`] | BOTH |
| Syringe speeds and current port | syringe-pump | — | Read once at construction (`fv2/software/fluidics/control/tecancavro/models.py:109-112`) then maintained by a *simulated* state copy (`fv2/software/fluidics/control/tecancavro/models.py:327-335`) whenever `minimal_reset=True`, which `execute` always passes (`fv2/software/fluidics/control/syringe_pump.py:65`) | in-memory-overwritten | No | — | The host's belief between executions is a projection, not a measurement. `FLA-F-020` | BOTH |
| Actual temperature per channel | temperature-controller | — | `fv2/software/fluidics/control/temperature_controller.py:59-68`; `sf/software/fluidics/control/temperature_controller.py:103-110` | in-memory-overwritten | No | — | PINNED: nothing — the poller is never started, so the cache stays 0 (`§3.5`). SF@HEAD: the GUI temperature pane via the callback (`sf/software/gui.py:999-1000` over `sf/software/fluidics/control/temperature_controller.py:113-122`), and the stabilisation wait, which re-reads the device rather than the cache (`sf/software/fluidics/sequence_utils.py:27`) | BOTH |
| Target temperature readback per channel | temperature-controller | — | `fv2/software/fluidics/control/temperature_controller.py:37-45`; `sf/software/fluidics/control/temperature_controller.py:71-73`, `sf/software/fluidics/control/temperature_controller.py:81-84` | in-memory-overwritten | No | — | Cached at construction and on each explicit read; consumed by the GUI pane only | BOTH |
| Output-enable state per channel | temperature-controller | — | `sf/software/fluidics/control/temperature_controller.py:75-79`, `sf/software/fluidics/control/temperature_controller.py:94-97` | in-memory-overwritten | No | — | GUI pane only; the capability does not exist in the other generation (`§3.5`) | SF@HEAD |

The shape of the whole table is one finding: every field on the wire is decoded into a dict that is
**rebuilt wholesale on each call**, so each sample overwrites the last
(`fv2/software/fluidics/control/controller.py:326-339`;
`sf/software/fluidics/control/controller.py:327-340`) {BOTH}, and the only production reader of any
field is one generation's valve readback. Pressures, flow rates, bubble-sensor states, valve
positions, pump power, elapsed time and integrated volume are read from the wire, decoded, formatted
into a CSV line, and discarded.
`FLA-F-021`

One consumer exists outside the committed trees and is recorded here rather than relied on: an HTTP
server module reads `recorded_data` and calls the status read directly
(`sf/software/server.py:221`, `sf/software/server.py:225`) {SF@HEAD}, but that file is **untracked** in its checkout and therefore
not part of the commit this label is bound to (`map-00 §1.2`, `§2.2`) — so it is not a production
consumer of the revision under description.
Carried as `FLA-U-039` in `map-08 §1`.

### 4.2 Sampling regime

Complete with respect to the predicate and scope below, not asserted exhaustive.
[PREDICATE-COMPLETE: predicate=`rg -n "get_mcu_status\(\)" software/fluidics_v2/software/ fluidics/software/ software/control/` scope=`the two fluidics software trees and the Squid-side control package`]

**Sampling is incidental to command execution, not scheduled** {BOTH}. There is no scheduler of any kind
driving telemetry acquisition — [ABSENT: predicate=`rg -n "APScheduler|threading\.Timer|sched\.scheduler|crontab"` scope=`fv2/software/`] [ABSENT: predicate=`rg -n "APScheduler|threading\.Timer|sched\.scheduler|crontab"` scope=`sf/software/`] [ABSENT: predicate=`rg -n "APScheduler|threading\.Timer|sched\.scheduler|crontab"` scope=`software/control/fluidics.py`] — and no periodic
timer or dedicated thread calls the status read: every host-side call site is inside a blocking wait,
as the table shows. The consequence is that the MCU is sampled at the maximum rate the port allows
*during* a command and **not at all between commands**.

| Call site | Loop shape | Buffer policy | Effective rate | Target |
|---|---|---|---|---|
| `FluidController.wait_for_completion` (`fv2/software/fluidics/control/controller.py:192-198`) | Unbounded busy-loop with no sleep; exits when the status byte leaves `IN_PROGRESS`, treating a `None` read as still-in-progress | `discard_buffer=True` (`fv2/software/fluidics/control/controller.py:210`): drain to the newest frame, discard the rest | As fast as the serial port yields frames, i.e. bounded above by the port and below by the device's transmit cadence; between commands, zero | PINNED |
| `FluidController.wait_for_completion` (`sf/software/fluidics/control/controller.py:192-198`) | Same shape; the `None` case moved inside the status read, which blocks instead of returning (`sf/software/fluidics/control/controller.py:212-214`) | `discard_buffer=True` (`sf/software/fluidics/control/controller.py:214`) | As above | SF@HEAD |
| `FluidController.delay(dt)` (`fv2/software/fluidics/control/controller.py:734-739`; `sf/software/fluidics/control/controller.py:735-740`) | Spin on the status read until `time() > tf` | As above | As above, for the duration of the delay | BOTH |
| `SelectorValve.get_current_position` (`sf/software/fluidics/control/selector_valve.py:27-29`) | One call per valve move | As above | One frame per valve move | SF@HEAD |
| GUI plunger timer (`fv2/software/gui.py:646`; `sf/software/gui.py:782`) | `QTimer` at 500 ms while the pane is visible | Not applicable — this is the direct syringe link, not the MCU frame stream | 2 Hz | BOTH |
| Temperature poller thread (`sf/software/fluidics/control/temperature_controller.py:113-122`, started at `sf/software/gui.py:1000`) | `while` loop with `time.sleep(1)` | Not applicable — direct serial ASCII link | 1 Hz, and only when the GUI pane exists | SF@HEAD |
| Hardware script pressure loops (`fv2/software/tests/startup.py:38`, `fv2/software/tests/startup.py:41`; `sf/software/tests/hardware/startup.py:38`, `sf/software/tests/hardware/startup.py:41`) | Spin on the status read until a pressure threshold is crossed | As above | Not a production path | BOTH |

**On-device intervals** {SF@HEAD}: the device reads sensors and advances its state
machine every `SENSOR_INTERVAL_MS = 20` ms and transmits a status frame every
`TX_INTERVAL_MS = 60` ms, unconditionally
(`sf/firmware/_defs.h:3-4`; `sf/firmware/controller_teensy41.ino:103-107`, `sf/firmware/controller_teensy41.ino:110-112`), with a
debounce window of `DEBOUNCE_TIME_MS = 150` ms on the latched sensor conditions
(`sf/firmware/_defs.h:6`; `sf/firmware/controller_teensy41.ino:136-176`). Neither interval is
verifiable for the other generation, which ships no firmware — the tree that would be required is
SF@HEAD, exactly as in `§1.5`; the host source there contains no tick or transmit interval at all.

The source itself records {BOTH} that the sampling regime does not meet the condition its own
disabled check requires: the comment introducing the commented-out mismatch block says it "should only be used when
get_mcu_status is executed at fixed interval (< 1s)"
(`fv2/software/fluidics/control/controller.py:310`; `sf/software/fluidics/control/controller.py:311`)
— and no call site establishes a fixed interval.
`FLA-F-022`

### 4.3 Persistence gating

Complete with respect to the predicate and scope below, not asserted exhaustive.
[PREDICATE-COMPLETE: predicate=`rg -n "FileHandler|to_csv|open\(os\.path\.join|\.csv" software/fluidics_v2/software/fluidics/ fluidics/software/fluidics/ software/control/fluidics.py` scope=`the two fluidics packages plus the Squid-side facade`]

The predicate returns three hits per tree; the third is a sequence-file *reader*
(`sf/software/fluidics/sequences.py:131`), not a telemetry sink. Two mechanisms remain, and both are
off by default.

| Mechanism | Default (+ anchor) | Production call sites | Path (+ anchor) | Flush/rotation | Timestamp resolution | Target |
|---|---|---|---|---|---|---|
| `FluidController` measurement CSV — 22 columns covering every status-frame field | `log_measurements=False` (`fv2/software/fluidics/control/controller.py:154`; `sf/software/fluidics/control/controller.py:154`) | [ABSENT: predicate=`rg -n "log_measurements\s*=\s*True" --glob '!**/tests/**'` scope=`fv2/software/`] [ABSENT: predicate=`rg -n "log_measurements\s*=\s*True" --glob '!**/tests/**'` scope=`sf/software/`] [ABSENT: predicate=`rg -n "log_measurements\s*=\s*True" --glob '!**/tests/**'` scope=`software/control/`] — every production construction site takes the default: `software/control/fluidics.py:95` {SQUID-SIDE}, `fv2/software/gui.py:705` and `fv2/software/run_sequences.py:54` {PINNED}, `sf/software/gui.py:1072` and `sf/software/run_sequences.py:56` {SF@HEAD}; the flag is set `True` only in the hardware scripts (`fv2/software/tests/startup.py:10`, `fv2/software/tests/demo.py:6`; `sf/software/tests/hardware/startup.py:10`, `sf/software/tests/hardware/demo.py:6`) | Hardcoded to the user's Downloads directory: `Path.home()/"Downloads"/"Fluidic Controller Logged Measurement_<%Y-%m-%d %H-%M-%S.%f>.csv"`, opened `"w+"` (`fv2/software/fluidics/control/controller.py:166`; `sf/software/fluidics/control/controller.py:166`); the header is written once at `sf/software/fluidics/control/controller.py:167` | Explicit `flush()` every 500 rows, counter reset each time (`fv2/software/fluidics/control/controller.py:302-305`; `sf/software/fluidics/control/controller.py:304-307`); **no rotation, no size cap, no retention policy**, and the file is closed only in the destructor (`fv2/software/fluidics/control/controller.py:184-190`; `sf/software/fluidics/control/controller.py:184-190`) | `%m/%d %H:%M:%S` — **no year and one-second granularity** (`fv2/software/fluidics/control/controller.py:278`; `sf/software/fluidics/control/controller.py:280`), so samples inside the same second are indistinguishable and the file cannot be ordered across a year boundary | BOTH |
| Tecan `XCaliburD` debug log — command strings, parsed responses, and error-handler activity including the silent replay of `§3.1` | `debug=False` on the pump model (`fv2/software/fluidics/control/tecancavro/models.py:44`) and on the wrapper (`fv2/software/fluidics/control/syringe_pump.py:12`; `sf/software/fluidics/control/syringe_pump.py:12`) | [ABSENT: predicate=`rg -n "debug\s*=\s*True" --glob '!**/tests/**'` scope=`fv2/software/`] [ABSENT: predicate=`rg -n "debug\s*=\s*True" --glob '!**/tests/**'` scope=`sf/software/`] [ABSENT: predicate=`rg -n "debug\s*=\s*True" --glob '!**/tests/**'` scope=`software/control/`] — no site passes it; the wrapper forwards its own default (`fv2/software/fluidics/control/syringe_pump.py:26`) | `debug_log_path.rstrip('/') + '/xcaliburd_debug.log'` (`fv2/software/fluidics/control/tecancavro/models.py:122-123`), with `debug_log_path='.'` supplied by the wrapper (`fv2/software/fluidics/control/syringe_pump.py:27`) — i.e. the **process working directory**, wherever that happens to be | `logging.FileHandler` with library defaults: append mode, handler-level flush per record, **no rotation and no retention** (`fv2/software/fluidics/control/tecancavro/models.py:123-127`) | `%(asctime)s` — stdlib default, millisecond granularity (`fv2/software/fluidics/control/tecancavro/models.py:124`) | BOTH |

Nothing on the Squid side persists fluidics telemetry either — [ABSENT: predicate=`rg -n "recorded_data"` scope=`software/control/`] [ABSENT: predicate=`rg -n "recorded_data"` scope=`software/squid/`] — so in production **no fluidics telemetry
value reaches any file** {BOTH}.
`FLA-F-023`
`FLA-F-024`

### 4.4 Sensor initialisation state

No production path initialises any sensor — [ABSENT: predicate=`rg -n "CMD_SET\.INITIALIZE_(PRESSURE_SENSOR|FLOW_SENSOR|BUBBLE_SENSORS|VALVES)" --glob '!**/tests/**' --glob '!**/control/controller.py'` scope=`fv2/software/`] [ABSENT: predicate=`rg -n "CMD_SET\.INITIALIZE_(PRESSURE_SENSOR|FLOW_SENSOR|BUBBLE_SENSORS|VALVES)" --glob '!**/tests/**' --glob '!**/control/controller.py'` scope=`sf/software/`] [ABSENT: predicate=`rg -n "CMD_SET\.INITIALIZE_(PRESSURE_SENSOR|FLOW_SENSOR|BUBBLE_SENSORS|VALVES)" --glob '!**/tests/**' --glob '!**/control/controller.py'` scope=`software/control/`]. The production initialisation sequence is
`CLEAR`, then `INITIALIZE_ROTARY` per valve, and — for the open-chamber application only —
`INITIALIZE_DISC_PUMP` (`software/control/fluidics.py:110-118` {SQUID-SIDE};
`fv2/software/gui.py:714-715` {PINNED}; `sf/software/gui.py:1099-1100` {SF@HEAD}). Completeness of the
sensor population is inherited from `§4.1`'s token rather than re-asserted here.

| Sensor | Init opcode | Initialised on a production path | Anchor or predicate | Consequence for field meaning | Target |
|---|---|---|---|---|---|
| Pressure sensors 1–4 (Honeywell SSCX, SPI) | `INITIALIZE_PRESSURE_SENSOR = 2` | No | As above; the callers, per `§3.4`, are `fv2/software/tests/startup.py:15-16` and `fv2/software/tests/demo.py:28-29`; `sf/software/tests/hardware/startup.py:15-16` and `sf/software/tests/hardware/demo.py:28-29` | [INFERENCE] Bytes 15-22 carry zero, and the host decodes zero as **−15 psi**, the bottom of the ±15 psi scale, not as "no reading" (basis: the transmit loop writes zero for every index from `SSCX_QTY` upward at `sf/firmware/controller_teensy41.ino:459-462` with `SSCX_QTY = 0` at `sf/firmware/_defs.h:40`, and `raw_to_psi` maps raw 0 to `_p_min = -15` by `fv2/software/fluidics/control/controller.py:262-263` over `fv2/software/fluidics/control/_def.py:11-14`). A logged pressure of −15.00 is therefore indistinguishable from a real full-vacuum reading | BOTH |
| Flow sensor 1 (Sensirion SLF3X, I²C) | `INITIALIZE_FLOW_SENSOR = 3` | No | As above; callers `fv2/software/tests/startup.py:17`, `fv2/software/tests/demo.py:39`; `sf/software/tests/hardware/startup.py:17`, `sf/software/tests/hardware/demo.py:39` | Bytes 23-24 are still **live**: the device reads the sensor in both its tick and its transmit path irrespective of the opcode (`sf/firmware/controller_teensy41.ino:131-132`, `sf/firmware/controller_teensy41.ino:485-488`) {SF@HEAD}. What the uninvoked opcode would have set is the medium and the CRC option (`sf/software/fluidics/control/controller.py:378-391`), so the reading is live but its medium calibration is whatever the firmware default is. For the other generation this is host-side-unverifiable — `§1.5` | BOTH |
| Flow sensor 2 | `INITIALIZE_FLOW_SENSOR = 3` | No | As above | Bytes 25-26 are hard-written to zero by the device (`sf/firmware/controller_teensy41.ino:490-491`) {SF@HEAD}; initialising it would change nothing. The field is structurally dead — `§4.1` | BOTH |
| Bubble/liquid detectors, front and back (TT OPX350, GPIO) | `INITIALIZE_BUBBLE_SENSORS = 4` | No | As above; callers `fv2/software/tests/startup.py:58`, `fv2/software/tests/demo.py:18`; `sf/software/tests/hardware/startup.py:58`, `sf/software/tests/hardware/demo.py:18` | Byte 5 is **live**: both detectors are read in the tick and again at transmit time regardless of the opcode (`sf/firmware/controller_teensy41.ino:116-117`, `sf/firmware/controller_teensy41.ino:431-433`) {SF@HEAD}. [INFERENCE] What the uninvoked opcode would have supplied is the calibration/threshold step, so the nibbles are readable but uncalibrated (basis: the opcode's only parameter is the detector index, `sf/software/fluidics/control/controller.py:392-395`, and the device-side handler is a `begin`-style bring-up) | BOTH |
| Solenoid valve bank (NXP MC33996, SPI) | `INITIALIZE_VALVES = 5` | No | As above; callers `fv2/software/tests/startup.py:18`, `fv2/software/tests/demo.py:50`; `sf/software/tests/hardware/startup.py:18`, `sf/software/tests/hardware/demo.py:50` | Bytes 11-12 report the driver's cached `local_state` (`sf/firmware/controller_teensy41.ino:444-445`) {SF@HEAD}, which is meaningful only after `valves.begin(...)` has run (`sf/firmware/controller_teensy41.ino:686`). [INFERENCE] Un-initialised, the word reports the driver's zero-initialised cache rather than the hardware (basis: the field is read from `valves.local_state`, a driver member, never from the device) | BOTH |

`FLA-F-025`

### 4.5 Hardware and configuration mismatches

| Mismatch | Configuration value + anchor | Consuming code + anchor | Consequence | Target |
|---|---|---|---|---|
| Four pressure fields in the frame against zero installed sensors | `SSCX_QTY 0` with `SSCX_MAX 4` and a four-entry chip-select table (`sf/firmware/_defs.h:40-42`) | Sensor array sized by the quantity (`sf/firmware/controller_teensy41.ino:53`), zero-length local array indexed at `[0]` and `[1]` (`sf/firmware/controller_teensy41.ino:125-129`, `sf/firmware/controller_teensy41.ino:185-186`), also `sf/firmware/controller_teensy41.ino:343`, `sf/firmware/controller_teensy41.ino:357-361`; transmit zero-fill `sf/firmware/controller_teensy41.ino:454-462` | [INFERENCE] Both pressure PIDs of `§3.3` and the peak-detection logic of the medium-removal composites are inoperative, and the two global readings the loops consume are read out of a zero-length array (basis: the array bound is literally `SSCX_QTY = 0`, while `sf/firmware/controller_teensy41.ino:185-186` indexes elements 0 and 1 of it unconditionally). Not runtime-verified — no hardware was attached | SF@HEAD |
| Three configured valve ids against two compiled-in valves | `valve_ids: [0, 1, 2]` (`sf/software/sample_config/flow_cell_config.yaml:17-20`) | `SELECTORVALVE_QTY 2` (`sf/firmware/_defs.h:30`) enforced at `sf/firmware/controller_teensy41.ino:879-883` for moves and `sf/firmware/controller_teensy41.ino:703-706` for initialisation | Valve id 2 is rejected `CMD_INVALID`. The host then either never notices (the initialisation call discards status) or surfaces it as a `RuntimeError` from the readback quoting whatever byte 8 held (`sf/software/fluidics/control/selector_valve.py:23-24`) — never as "this valve does not exist". `FLA-F-026` | SF@HEAD |
| Configured syringe waste port against a hardcoded literal | `waste_port` is `1` for the open-chamber application (`fv2/software/sample_config/open_chamber_config.json:9`) and `3` for the other (`fv2/software/sample_config/MERFISH_config.json:9`) | `waste_port=3` is passed as a literal at the construction sites `software/control/fluidics.py:100` {SQUID-SIDE}, `fv2/software/gui.py:701`, `fv2/software/gui.py:710`, `fv2/software/run_sequences.py:50` and `fv2/software/run_sequences.py:59` {PINNED}, and the configured key is read at none of them — [ABSENT: predicate=`rg -n "\['waste_port'\]"` scope=`fv2/software/`] [ABSENT: predicate=`rg -n "\['waste_port'\]"` scope=`software/control/`]. The other generation reads the key instead (`sf/software/gui.py:1062`, `sf/software/gui.py:1077`, `sf/software/run_sequences.py:46`, `sf/software/run_sequences.py:61`), so the defect does not survive the migration | The open-chamber configuration's declared waste port is silently overridden to 3, so waste is dispensed through the wrong port of the pump's own distribution valve while the configuration file says otherwise. `FLA-F-027` | PINNED |
| Host valve-position presets against firmware states | Eight entries in `VALVE_POSITIONS` (`fv2/software/fluidics/control/_def.py:74-82`; `sf/software/fluidics/control/_def.py:74-82`), the last two being `TEST_PRESSURE` and `TEST_VACUUM` (`fv2/software/fluidics/control/_def.py:81-82` and `sf/software/fluidics/control/_def.py:81-82`) | Six entries in `ValvesStates_t` (`sf/firmware/_defs.h:82-89`), consumed by the composite handlers, e.g. `sf/firmware/controller_teensy41.ino:1064`, `sf/firmware/controller_teensy41.ino:1102`, `sf/firmware/controller_teensy41.ino:1306` | Two host presets name bit patterns with no firmware state; they are sent as raw 16-bit words by the bulk opcode, so they would actuate but correspond to no named device state — `§2.2` | BOTH |
| Second flow-sensor field against one installed sensor | Single flow-sensor wiring, one `PERFORM_CRC` setting and one sensor object (`sf/firmware/_defs.h:34-37`; `sf/firmware/controller_teensy41.ino:131-132`) | Device zero-fill (`sf/firmware/controller_teensy41.ino:490-491`) decoded as a real value (`fv2/software/fluidics/control/controller.py:271`; `sf/software/fluidics/control/controller.py:273`) and written to the CSV column `f2` (`fv2/software/fluidics/control/controller.py:167`, `fv2/software/fluidics/control/controller.py:298`; `sf/software/fluidics/control/controller.py:167`, `sf/software/fluidics/control/controller.py:300`) | A permanently-zero column presented identically to a live one — `§4.1` | SF@HEAD |
| Five selector-valve position fields against two, then three, configured valves | Five fields in the frame (`§1.3` bytes 6-10) and a five-entry address table with two dummy entries (`sf/firmware/_defs.h:32`) | Transmit zero-fill for the uninstalled indices (`sf/firmware/controller_teensy41.ino:440-442`); host decodes the five fields unconditionally (`fv2/software/fluidics/control/controller.py:247-251`; `sf/software/fluidics/control/controller.py:249-253`) | Positions for valves that do not exist are reported as 0 — a value inside the legal position space rather than outside it, so a reader cannot tell "absent" from "at port 0" | SF@HEAD |

_Provenance: recon-fluidics-v2.md §5, §11; recon-fluidics.md §2.5._

<!-- NON-NORMATIVE:BEGIN owner=deferred-fluidics-remediation -->
## 5. Non-normative — not owned by this feature

Owner: `deferred-fluidics-remediation` — fluidics-correctness remediation has **no owning feature at
the time of writing**, which is why this block carries that owner value rather than a live
specification. Nothing in this block is a requirement, target, or recommendation of this feature; the
sections above describe only what the code does at the revisions recorded in `map-00 §2`.

- Making a dropped host→MCU command detectable **would require** re-enabling the correlation check
  the source already contains, which **would involve** first establishing the fixed sampling interval
  its own comment names as a precondition — see the finding tokens in `§1.4` and `§4.2`.
- Making any fluidics telemetry observable after the fact **would require** a persistence mechanism
  that is on by default, with a path that is not a user's Downloads directory and a timestamp that
  carries a year and sub-second resolution — see the finding tokens in `§4.3`.
- Making a logged pressure or flow value meaningful **would involve** initialising the corresponding
  sensors on a production path, and on the flow-cell board it **would require** hardware that is not
  compiled in at all — see the finding tokens in `§4.4` and `§4.5`.
<!-- NON-NORMATIVE:END -->
