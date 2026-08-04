# Self-check — Task 3: `map-02-fluidics-device-layer.md`

Every command in this file was executed against the working tree at the moment the file was written,
and every recorded figure is that execution's output. Nothing is transcribed from an earlier run or
from an evidence report. Commands run from `/Users/jamie.zaikov/Projects/Squid`. Path prefixes
expand per `map-00 §1.3`: `fv2/` → `software/fluidics_v2/`, `sf/` → `fluidics/`, no prefix → parent
repository root.

**This is the third revision.** Revision 2 recorded seven target-label defects and a multi-valued
`scope=` field as open items; both have now been repaired in `map-02` and every predicate has been
re-run from scratch. §5 documents the `scope=` defect, why it mattered, and the repair, because the
failure mode it created — a search that reports absence over a scope it never visited — is the exact
failure mode this feature exists to document.

---

## 1. Artifact size and section structure

```
$ wc -l .specs/features/fluidics-logging-architecture/spec-memory/map-02-fluidics-device-layer.md
676 .specs/features/fluidics-logging-architecture/spec-memory/map-02-fluidics-device-layer.md
```

**676 lines.** Headings, in file order:

- line 10: `## 1. Transport and packet format`
- line 12: `### 1.1 Framing, encoding, and link parameters`
- line 52: `### 1.2 Interaction model, command layout, and length discipline`
- line 91: `### 1.3 Status-frame field map`
- line 146: `### 1.4 Transport robustness properties`
- line 167: `### 1.5 Host-side-only transport claims`
- line 186: `## 2. Valve switching`
- line 188: `### 2.1 Rotary selector valves — topology, bus, command path, index space, initialisation`
- line 269: `### 2.2 Solenoid valve bank — topology, bus, command path`
- line 289: `### 2.3 Confirmation and error semantics per generation`
- line 309: `### 2.4 Valve classes with no production path`
- line 328: `## 3. Actuation`
- line 330: `### 3.1 The four actuation subsystems`
- line 375: `### 3.2 Command chaining and the coexisting unit systems`
- line 425: `### 3.3 Firmware closed-loop controllers`
- line 447: `### 3.4 Production opcode set and unreachable capabilities`
- line 513: `### 3.5 Temperature control per generation`
- line 523: `## 4. Telemetry acquisition and disposition`
- line 525: `### 4.1 Disposition of every acquired telemetry value`
- line 572: `### 4.2 Sampling regime`
- line 609: `### 4.3 Persistence gating`
- line 628: `### 4.4 Sensor initialisation state`
- line 646: `### 4.5 Hardware and configuration mismatches`
- line 660: `### 5. Non-normative — not owned by this feature`

`§1`–`§4` all present, with subsection sets `§1.1`–`§1.5`, `§2.1`–`§2.4`, `§3.1`–`§3.5`,
`§4.1`–`§4.5`. `### 5.` is the NFR-5 quarantine block and the artifact's last section, per
`map-00 §1.6` rule 1.

## 2. Sections and tables against the specified column sets

13 markdown tables, 111 body rows.

| Section | Specified by | Cols | Rows | Column set as written |
|---|---|---|---|---|
| `§1.3` | §4.10 (FR-5) | 5 | 20 | `Bytes`, `Field`, `Decode`, `Anchor`, `Target` |
| `§1.4` | §4.10 (FR-5.1) | 5 | 13 | `Property`, `Anchor`, `State`, `Observable consequence`, `Target` |
| `§1.5` | §4.10 (FR-5.2) | 3 | 7 | `Claim`, `Verifiable from`, `Tree required to verify` |
| `§2.3` | §4.10 (FR-6.1) | 3 | 4 | `Subject`, `PINNED + anchor`, `SF@HEAD + anchor` |
| `§2.4` | §4.10 (FR-6.2) | 4 | 3 | `Class`, `Wrapper`, `Production caller`, `Actual callers` |
| `§3.1` | §4.10 (FR-7) | 8 | 4 | `Subsystem`, `Device`, `Link + parameters`, `Through MCU?`, `Quantity commanded`, `Completion detection`, `Anchor`, `Target` |
| `§3.4` | §4.10 (FR-7.2) | 3 | 19 | `Capability`, `Encoder anchor`, `Only callers` |
| `§3.5` | §4.10 (FR-7.3) | 3 | 3 | `Subject`, `PINNED + anchor`, `SF@HEAD + anchor` |
| `§4.1` | §4.7a (FR-8) | 9 | 18 | `Value`, `Source`, `Wire location`, `Decode anchor`, `Disposition`, `Persisted in production`, `Gate`, `Consumer`, `Target` |
| `§4.2` | §4.7b (FR-8.1) | 5 | 7 | `Call site`, `Loop shape`, `Buffer policy`, `Effective rate`, `Target` |
| `§4.3` | §4.7c (FR-8.2) | 7 | 2 | `Mechanism`, `Default (+ anchor)`, `Production call sites`, `Path (+ anchor)`, `Flush/rotation`, `Timestamp resolution`, `Target` |
| `§4.4` | §4.7d (FR-8.3) | 6 | 5 | `Sensor`, `Init opcode`, `Initialised on a production path`, `Anchor or predicate`, `Consequence for field meaning`, `Target` |
| `§4.5` | §4.7e (FR-8.4) | 5 | 6 | `Mismatch`, `Configuration value + anchor`, `Consuming code + anchor`, `Consequence`, `Target` |

With `§3.4`'s enumerated five-opcode set, which `design.md` §4.10 counts as a block of its own, that
is **14 specified structured blocks** — the figure §4.10 records for `map-02`.

Cell-level checks over all 111 rows: no blank cells; `Disposition` inside its five-value set;
`Persisted in production` ∈ {`Yes`,`No`} (every row `No`); `State` ∈
{`absent`,`disabled`,`present`}; `Through MCU?` ∈ {`yes`,`no`};
`Initialised on a production path` ∈ {`Yes`,`No`} (every row `No`); `Target` inside the four-label
vocabulary with no compound value.

Unescaped `|` inside a `predicate=` in a table cell — the defect that silently shifts a row's
columns: **0**.

Violations found: **0**. **PASS**

## 3. The six mandatory `[PREDICATE-COMPLETE …]` sites

| # | Line | Section | Population claimed complete | Form | Placement |
|---|---|---|---|---|---|
| 1 | 96 | `§1.3` | the status-frame fields, field by field | command | below the caption under `### 1.3` |
| 2 | 312 | `§2.4` | the *only* callers of each wrapper-less or caller-less valve class | command | below the caption under `### 2.4` |
| 3 | 456 | `§3.4` | the exact opcode set exercised by production paths | command | below the caption introducing the five-opcode enumeration |
| 4 | 528 | `§4.1` | every telemetry value the stack acquires | command | below the caption under `### 4.1` |
| 5 | 575 | `§4.2` | the host-side call sites that drive sampling | command | below the caption under `### 4.2` |
| 6 | 612 | `§4.3` | every mechanism by which telemetry can be persisted | command | below the caption under `### 4.3` |

```
$ grep -c "PREDICATE-COMPLETE" .specs/features/fluidics-logging-architecture/spec-memory/map-02-fluidics-device-layer.md
6
```

**PASS** — exactly 6 tokens at the six listed sites, **no seventh site invented**, all command
form, all with populated fields (an elided payload at one of these sites would be a malformed
instance under `map-00 §1.4` containment rule 1, not a skipped mention).

**This count is what constrained the `scope=` repair.** The orchestrator's instruction was to split
every multi-valued `scope=` into one token per path root. Applied literally to the six completeness
tokens — all six of which spanned two or three roots — that would have produced sixteen tokens at six
sites, i.e. ten extra mandatory-site instances, breaking both `design.md` §2.14's per-artifact count
of six and its global total of 37. Those six were therefore repaired the other way: **the paths moved
into the `predicate=`, which makes each command runnable verbatim with no substitution at all**, and
`scope=` became a single glob where one exists (`**/fluidics/control/controller.py`,
`**/fluidics/control/`) or a population phrase where the roots are disjoint. §5.3 records this.

### 3.1 Allowlist confirmation

| Allowlisted site | §2.14's stated reason | Token? |
|---|---|---|
| `§1.4` | FR-5.1's properties are named-but-open ("including"); the obligation is per row, not a population claim | no |
| `§1.5` | FR-5.2's population is the claims *this map* makes, fixed by authoring rather than discovered | no |
| `§2.1` | fixed population: the two valve classes the requirement names | no |
| `§2.2` | fixed population: the two valve classes the requirement names | no |
| `§2.3` | fixed population: the two valve classes the requirement names | no |
| `§3.1` | fixed population: the four actuation subsystems the requirement names | no |
| `§3.2` | FR-7.1's three unit systems are named by the requirement | no |
| `§3.5` | FR-7.3's verification names three subjects | no |
| `§4.4` | FR-8.3 is a per-sensor classification over the sensor set `§4.1` enumerates; completeness inherited from that token | no |
| `§4.5` | FR-8.4 makes no population claim; each row is one anchored mismatch | no |

### 3.2 The three sections in neither §2.14 list

§2.14 states it completes `map-02`'s partition but names only sixteen sections. This artifact has
nineteen, because FR-5's **six** subjects do not fit `§1.3`–`§1.5` (framing/encoding plus link
parameters need `§1.1`; interaction model plus command layout and length discipline need `§1.2`) and
FR-7's firmware closed-loop controllers are a subsystem in their own right, needing `§3.3`. All
three were audited word by word and resolved to §2.14's **first** recorded outcome, *the word is not
in claim position*: `§1.1` has "framing **only**" (a property of COBS); `§1.2` has "**every** 60 ms",
"**every** 20 ms", "on **every** call" (temporal, not population); `§3.3` has "**All five** … on
**every** iteration" over a population fixed by an anchored declaration
(`sf/firmware/controller_teensy41.ino:26-30`). No completeness word was deleted to silence a hit.

## 4. Every predicate token, freshly re-run

**89 tokens**: 6 `[PREDICATE-COMPLETE …]`, 5 `[COUNT …]`, 78 `[ABSENT …]`. Each was extracted
mechanically from the artifact and executed. A token whose `scope=` is a real path had that path
appended as the single argument — **the scope value used verbatim, exactly as a re-runner would**. A
token whose `scope=` is a glob or a population phrase carries its paths inside the predicate and ran
as written.

- Absence predicates returning zero matches: **78/78** — PASS
- Count predicates reproducing their recorded `n`: **5/5** — PASS
- Completeness predicates enumerating their population: **6/6** — PASS
- **Commands that failed to resolve a path (`No such file or directory`): 0** — this is the
  check that revision 2 could not have passed; see §5.

### 4.1 Scope liveness — no absence claim is vacuous

An absence predicate over a scope containing no searchable files returns zero matches and looks like
a pass. Every distinct absence scope was therefore counted for searchable files:

| Absence scope | Tokens using it | Files `rg` would search |
|---|---|---|
| `fv2/` | 1 | 26 |
| `fv2/software/` | 22 | 25 |
| `fv2/software/fluidics/` | 2 | 16 |
| `fv2/software/fluidics/control/controller.py` | 2 | 1 |
| `sf/firmware/controller_teensy41.ino` | 1 | 1 |
| `sf/software/` | 19 | 56 |
| `sf/software/fluidics/` | 3 | 19 |
| `sf/software/fluidics/control/controller.py` | 2 | 1 |
| `sf/software/run_sequences.py` | 1 | 1 |
| `software/control/` | 22 | 101 |
| `software/control/fluidics.py` | 1 | 1 |
| `software/squid/` | 2 | 20 |

Scopes with zero searchable files: **0**. Every absence claim is therefore made over a
non-empty scope.

### 4.2 Positive control — the PINNED root really is searched

Liveness shows a scope is non-empty; a positive control shows the search reaches it. `Disc pump
initiated.` exists only in the PINNED tree (the other spells it `initialized`), so it is a control
that must be found if and only if that root is visited:

```
$ rg -n "Disc pump initiated" software/fluidics_v2/software/ fluidics/software/ software/control/
exit=0
software/fluidics_v2/software/fluidics/control/disc_pump.py:8:        print('Disc pump initiated.')
```

## 5. The `scope=` defect, its consequence, and the repair

### 5.1 What was wrong

Revision 2 wrote 37 of 39 `scope=` values as comma-separated path lists —
`scope=`fv2/software/, sf/software/, software/control/`` — against `map-00 §1.4.1`'s singular
`scope=<path-or-glob>`. Pasted literally into the command, as any re-runner would, `rg` errors on the
comma-suffixed path, **continues anyway**, and returns results covering only the remaining scopes:

```
$ rg -n "Disc pump initiated" software/fluidics_v2/software/, fluidics/software/, software/control/
exit=2
rg: software/fluidics_v2/software/,: No such file or directory (os error 2)
rg: fluidics/software/,: No such file or directory (os error 2)
```

The control that *does* exist in the PINNED tree is not found, and the exit status is non-zero while
the output is empty and plausible. An absence predicate in that shape reports absence over a scope it
never visited. **That is a vacuous check, and it is the same failure mode `§1.4` and `§4.2` of the
artifact document in the code** — a check whose result is independent of the thing it claims to
measure. Finding it inside the deliverable's own verification is worth recording plainly.

### 5.2 What it did and did not invalidate

Revision 2's recorded outputs were **not** produced by the literal-paste form. Its runner split the
scope on `,`, stripped each element, and quoted each as a separate argument, so no comma reached `rg`
and every declared root was searched. That is verifiable from the constructed command, and from the
positive control in §4.2 running through the same argument vector. So the recorded results were
sound — but they were sound **because of a property of one runner**, not because of anything the
token text guaranteed, and a token that only works when the harness happens to normalise it is a
defect whether or not it produced a wrong answer. Both statements belong in the record: the tokens
were wrong, and the figures they carried were nevertheless correct.

### 5.3 The repair

| Token class | Count | Repair | Why |
|---|---|---|---|
| `[ABSENT …]` | 28 multi-scope → 78 total | **Split, one token per path root**, predicate unchanged | Each absence claim is genuinely per-root, so splitting is meaning-preserving and strictly stronger: absence is now asserted, and checked, in each root separately |
| `[COUNT n=2 …]` (was `n=4`, the orphaned threshold constant) | 1 → 2 | Split per root, `n` recomputed per root, prose reworded from "four times across the two trees" to "twice in each tree" | The total was a sum over roots, so splitting preserves the fact and improves the prose |
| `[COUNT n=24 …]` (declared opcodes) | 1 → 2 | Split per root, `n=24` in each | The figure is per-tree already; the artifact says "declared identically in both trees" |
| `[COUNT n=5 …]` (production opcodes) | 1 | **Paths into the predicate**, scope a population phrase | `5` counts *distinct opcodes across the combined scope*; per root it is 5, 5 and 1, so splitting would change what the number counts |
| `[PREDICATE-COMPLETE …]` | 6 | **Paths into the predicate**, scope a glob or population phrase | Splitting would create ten extra mandatory-site instances and break §2.14's counts (§3) |

Result: **89 tokens, zero commas in any `scope=`**, 0 path-resolution failures, and every
predicate runnable either by appending its scope verbatim or as written.

```
$ grep -c 'scope=`[^`]*,[^`]*`' .specs/features/fluidics-logging-architecture/spec-memory/map-02-fluidics-device-layer.md
0
```

### 5.4 Per-token output

#### 5.4.1 line 96 — `[PREDICATE-COMPLETE]`  *(predicate self-contained)*

```
$ rg -n "msg\[[0-9]+\]" software/fluidics_v2/software/fluidics/control/controller.py fluidics/software/fluidics/control/controller.py
exit=0   matching lines=40
fluidics/software/fluidics/control/controller.py:242:        MCU_received_command_UID = (msg[0] << 8) + msg[1] 
fluidics/software/fluidics/control/controller.py:243:        MCU_received_command = msg[2]
fluidics/software/fluidics/control/controller.py:244:        MCU_command_execution_status = msg[3]
fluidics/software/fluidics/control/controller.py:245:        MCU_interal_program = msg[4]
fluidics/software/fluidics/control/controller.py:247:        bubble_sensor_1_state, bubble_sensor_2_state = split_byte(msg[5])
fluidics/software/fluidics/control/controller.py:249:        selector_valve_1_pos = msg[6]
fluidics/software/fluidics/control/controller.py:250:        selector_valve_2_pos = msg[7]
fluidics/software/fluidics/control/controller.py:251:        selector_valve_3_pos = msg[8]
fluidics/software/fluidics/control/controller.py:252:        selector_valve_4_pos = msg[9]
fluidics/software/fluidics/control/controller.py:253:        selector_valve_5_pos = msg[10]
fluidics/software/fluidics/control/controller.py:255:        solenoid_valves = np.int16((int(msg[11])<<8) + msg[12])
fluidics/software/fluidics/control/controller.py:257:        measurement_pump_power = MCU_CONSTANTS.TTP_MAX_PW * float((int(msg[13])<<8)+msg[14])/np.iinfo(np.uint16).max
fluidics/software/fluidics/control/controller.py:259:        _pressure_1_raw = (int(msg[15])<<8) + msg[16]
fluidics/software/fluidics/control/controller.py:260:        _pressure_2_raw = (int(msg[17])<<8) + msg[18]
fluidics/software/fluidics/control/controller.py:261:        _pressure_3_raw = (int(msg[19])<<8) + msg[20]
fluidics/software/fluidics/control/controller.py:262:        _pressure_4_raw = (int(msg[21])<<8) + msg[22]
fluidics/software/fluidics/control/controller.py:272:        flow_1 = float(np.int16((int(msg[23])<<8)+msg[24]))/MCU_CONSTANTS.SCALE_FACTOR_FLOW
fluidics/software/fluidics/control/controller.py:273:        flow_2 = float(np.int16((int(msg[25])<<8)+msg[26]))/MCU_CONSTANTS.SCALE_FACTOR_FLOW
fluidics/software/fluidics/control/controller.py:274:        MCU_CMD_time_elapsed = msg[27]
fluidics/software/fluidics/control/controller.py:276:        vol_ul = (float(np.int16((int(msg[28])<<8)+msg[29]))/np.iinfo(np.int16).max)*MCU_CONSTANTS.VOLUME_UL_MAX
software/fluidics_v2/software/fluidics/control/controller.py:240:        MCU_received_command_UID = (msg[0] << 8) + msg[1] 
software/fluidics_v2/software/fluidics/control/controller.py:241:        MCU_received_command = msg[2]
software/fluidics_v2/software/fluidics/control/controller.py:242:        MCU_command_execution_status = msg[3]
software/fluidics_v2/software/fluidics/control/controller.py:243:        MCU_interal_program = msg[4]
software/fluidics_v2/software/fluidics/control/controller.py:245:        bubble_sensor_1_state, bubble_sensor_2_state = split_byte(msg[5])
software/fluidics_v2/software/fluidics/control/controller.py:247:        selector_valve_1_pos = msg[6]
software/fluidics_v2/software/fluidics/control/controller.py:248:        selector_valve_2_pos = msg[7]
software/fluidics_v2/software/fluidics/control/controller.py:249:        selector_valve_3_pos = msg[8]
software/fluidics_v2/software/fluidics/control/controller.py:250:        selector_valve_4_pos = msg[9]
software/fluidics_v2/software/fluidics/control/controller.py:251:        selector_valve_5_pos = msg[10]
software/fluidics_v2/software/fluidics/control/controller.py:253:        solenoid_valves = np.int16((int(msg[11])<<8) + msg[12])
software/fluidics_v2/software/fluidics/control/controller.py:255:        measurement_pump_power = MCU_CONSTANTS.TTP_MAX_PW * float((int(msg[13])<<8)+msg[14])/np.iinfo(np.uint16).max
software/fluidics_v2/software/fluidics/control/controller.py:257:        _pressure_1_raw = (int(msg[15])<<8) + msg[16]
software/fluidics_v2/software/fluidics/control/controller.py:258:        _pressure_2_raw = (int(msg[17])<<8) + msg[18]
software/fluidics_v2/software/fluidics/control/controller.py:259:        _pressure_3_raw = (int(msg[19])<<8) + msg[20]
software/fluidics_v2/software/fluidics/control/controller.py:260:        _pressure_4_raw = (int(msg[21])<<8) + msg[22]
software/fluidics_v2/software/fluidics/control/controller.py:270:        flow_1 = float(np.int16((int(msg[23])<<8)+msg[24]))/MCU_CONSTANTS.SCALE_FACTOR_FLOW
software/fluidics_v2/software/fluidics/control/controller.py:271:        flow_2 = float(np.int16((int(msg[25])<<8)+msg[26]))/MCU_CONSTANTS.SCALE_FACTOR_FLOW
software/fluidics_v2/software/fluidics/control/controller.py:272:        MCU_CMD_time_elapsed = msg[27]
software/fluidics_v2/software/fluidics/control/controller.py:274:        vol_ul = (float(np.int16((int(msg[28])<<8)+msg[29]))/np.iinfo(np.int16).max)*MCU_CONSTANTS.VOLUME_UL_MAX
```

#### 5.4.2 line 153 — `[ABSENT]`

```
$ rg -in "checksum" software/fluidics_v2/software/fluidics/control/controller.py
exit=1   matching lines=0
```

#### 5.4.3 line 153 — `[ABSENT]`

```
$ rg -in "checksum" fluidics/software/fluidics/control/controller.py
exit=1   matching lines=0
```

#### 5.4.4 line 153 — `[ABSENT]`

```
$ rg -in "checksum" fluidics/firmware/controller_teensy41.ino
exit=1   matching lines=0
```

#### 5.4.5 line 156 — `[COUNT n=2]`

```
$ rg -n "T_DIFF_COMPUTER_MCU_MISMATCH_FAULT_THRESHOLD_SECONDS" software/fluidics_v2/software/
exit=0   matching lines=2   derived n=2
software/fluidics_v2/software/fluidics/control/controller.py:318:                assert (dt < T_DIFF_COMPUTER_MCU_MISMATCH_FAULT_THRESHOLD_SECONDS), f"Command mismatch for {dt} seconds"
software/fluidics_v2/software/fluidics/control/_def.py:7:T_DIFF_COMPUTER_MCU_MISMATCH_FAULT_THRESHOLD_SECONDS = 3
```

#### 5.4.6 line 156 — `[COUNT n=2]`

```
$ rg -n "T_DIFF_COMPUTER_MCU_MISMATCH_FAULT_THRESHOLD_SECONDS" fluidics/software/
exit=0   matching lines=2   derived n=2
fluidics/software/fluidics/control/controller.py:319:                assert (dt < T_DIFF_COMPUTER_MCU_MISMATCH_FAULT_THRESHOLD_SECONDS), f"Command mismatch for {dt} seconds"
fluidics/software/fluidics/control/_def.py:7:T_DIFF_COMPUTER_MCU_MISMATCH_FAULT_THRESHOLD_SECONDS = 3
```

#### 5.4.7 line 165 — `[ABSENT]`

```
$ rg -in -e retry -e resend -e max_attempts software/fluidics_v2/software/fluidics/control/controller.py
exit=1   matching lines=0
```

#### 5.4.8 line 165 — `[ABSENT]`

```
$ rg -in -e retry -e resend -e max_attempts fluidics/software/fluidics/control/controller.py
exit=1   matching lines=0
```

#### 5.4.9 line 170 — `[ABSENT]`

```
$ rg --files -g '*.ino' -g '*.h' -g '*.cpp' software/fluidics_v2/
exit=1   matching lines=0
```

#### 5.4.10 line 312 — `[PREDICATE-COMPLETE]`  *(predicate self-contained)*

```
$ rg -n "CMD_SET\.SET_SOLENOID_VALVES?|CMD_SET\.INITIALIZE_VALVES|VALVE_POSITIONS\." software/fluidics_v2/software/ fluidics/software/ software/control/
exit=0   matching lines=20
software/fluidics_v2/software/fluidics/control/controller.py:395:        elif command == CMD_SET.INITIALIZE_VALVES:
software/fluidics_v2/software/fluidics/control/controller.py:502:        elif command == CMD_SET.SET_SOLENOID_VALVES:
software/fluidics_v2/software/fluidics/control/controller.py:512:        elif command == CMD_SET.SET_SOLENOID_VALVE:
fluidics/software/fluidics/control/controller.py:396:        elif command == CMD_SET.INITIALIZE_VALVES:
fluidics/software/fluidics/control/controller.py:503:        elif command == CMD_SET.SET_SOLENOID_VALVES:
fluidics/software/fluidics/control/controller.py:513:        elif command == CMD_SET.SET_SOLENOID_VALVE:
software/fluidics_v2/software/tests/demo.py:50:fc.send_command(CMD_SET.INITIALIZE_VALVES)
software/fluidics_v2/software/tests/demo.py:58:fc.send_command(CMD_SET.SET_SOLENOID_VALVE, True, 4)
software/fluidics_v2/software/tests/demo.py:67:fc.send_command(CMD_SET.SET_SOLENOID_VALVE, False, 4)
software/fluidics_v2/software/tests/startup.py:18:    fc.send_command_blocking(CMD_SET.INITIALIZE_VALVES)
software/fluidics_v2/software/tests/startup.py:36:    fc.send_command_blocking(CMD_SET.SET_SOLENOID_VALVES, VALVE_POSITIONS.TEST_PRESSURE)
software/fluidics_v2/software/tests/startup.py:39:    fc.send_command_blocking(CMD_SET.SET_SOLENOID_VALVES, VALVE_POSITIONS.TEST_VACUUM)
software/fluidics_v2/software/tests/startup.py:56:fc.send_command_blocking(CMD_SET.SET_SOLENOID_VALVES, VALVE_POSITIONS.FLUID_STOP_FLOW)
fluidics/software/tests/hardware/demo.py:50:fc.send_command(CMD_SET.INITIALIZE_VALVES)
fluidics/software/tests/hardware/demo.py:58:fc.send_command(CMD_SET.SET_SOLENOID_VALVE, True, 4)
fluidics/software/tests/hardware/demo.py:67:fc.send_command(CMD_SET.SET_SOLENOID_VALVE, False, 4)
fluidics/software/tests/hardware/startup.py:18:    fc.send_command_blocking(CMD_SET.INITIALIZE_VALVES)
fluidics/software/tests/hardware/startup.py:36:    fc.send_command_blocking(CMD_SET.SET_SOLENOID_VALVES, VALVE_POSITIONS.TEST_PRESSURE)
fluidics/software/tests/hardware/startup.py:39:    fc.send_command_blocking(CMD_SET.SET_SOLENOID_VALVES, VALVE_POSITIONS.TEST_VACUUM)
fluidics/software/tests/hardware/startup.py:56:fc.send_command_blocking(CMD_SET.SET_SOLENOID_VALVES, VALVE_POSITIONS.FLUID_STOP_FLOW)
```

#### 5.4.11 line 316 — `[ABSENT]`

```
$ rg -n "class .*Solenoid" software/fluidics_v2/software/fluidics/
exit=1   matching lines=0
```

#### 5.4.12 line 316 — `[ABSENT]`

```
$ rg -n "class .*Solenoid" fluidics/software/fluidics/
exit=1   matching lines=0
```

#### 5.4.13 line 316 — `[ABSENT]`

```
$ rg -n "CMD_SET\.SET_SOLENOID_VALVES?" --glob '!**/tests/**' --glob '!**/control/controller.py' software/fluidics_v2/software/
exit=1   matching lines=0
```

#### 5.4.14 line 316 — `[ABSENT]`

```
$ rg -n "CMD_SET\.SET_SOLENOID_VALVES?" --glob '!**/tests/**' --glob '!**/control/controller.py' fluidics/software/
exit=1   matching lines=0
```

#### 5.4.15 line 316 — `[ABSENT]`

```
$ rg -n "CMD_SET\.SET_SOLENOID_VALVES?" --glob '!**/tests/**' --glob '!**/control/controller.py' software/control/
exit=1   matching lines=0
```

#### 5.4.16 line 317 — `[ABSENT]`

```
$ rg -n "VALVE_POSITIONS\." --glob '!**/tests/**' software/fluidics_v2/software/
exit=1   matching lines=0
```

#### 5.4.17 line 317 — `[ABSENT]`

```
$ rg -n "VALVE_POSITIONS\." --glob '!**/tests/**' fluidics/software/
exit=1   matching lines=0
```

#### 5.4.18 line 317 — `[ABSENT]`

```
$ rg -n "VALVE_POSITIONS\." --glob '!**/tests/**' software/control/
exit=1   matching lines=0
```

#### 5.4.19 line 318 — `[ABSENT]`

```
$ rg -n "class .*Solenoid" software/fluidics_v2/software/fluidics/
exit=1   matching lines=0
```

#### 5.4.20 line 318 — `[ABSENT]`

```
$ rg -n "class .*Solenoid" fluidics/software/fluidics/
exit=1   matching lines=0
```

#### 5.4.21 line 318 — `[ABSENT]`

```
$ rg -n "CMD_SET\.INITIALIZE_VALVES" --glob '!**/tests/**' --glob '!**/control/controller.py' software/fluidics_v2/software/
exit=1   matching lines=0
```

#### 5.4.22 line 318 — `[ABSENT]`

```
$ rg -n "CMD_SET\.INITIALIZE_VALVES" --glob '!**/tests/**' --glob '!**/control/controller.py' fluidics/software/
exit=1   matching lines=0
```

#### 5.4.23 line 318 — `[ABSENT]`

```
$ rg -n "CMD_SET\.INITIALIZE_VALVES" --glob '!**/tests/**' --glob '!**/control/controller.py' software/control/
exit=1   matching lines=0
```

#### 5.4.24 line 452 — `[COUNT n=24]`

```
$ rg -c '^.{31}= [0-9]' software/fluidics_v2/software/fluidics/control/_def.py
exit=0   matching lines=1   derived n=24
24
```

#### 5.4.25 line 452 — `[COUNT n=24]`

```
$ rg -c '^.{31}= [0-9]' fluidics/software/fluidics/control/_def.py
exit=0   matching lines=1   derived n=24
24
```

#### 5.4.26 line 456 — `[PREDICATE-COMPLETE]`  *(predicate self-contained)*

```
$ rg -n -o "CMD_SET\.[A-Z_0-9]+" --glob '*.py' --glob '!**/tests/**' --glob '!**/control/controller.py' software/fluidics_v2/software/ fluidics/software/ software/control/fluidics.py
exit=0   matching lines=19
software/control/fluidics.py:111:CMD_SET.CLEAR
fluidics/software/gui.py:1100:CMD_SET.CLEAR
software/fluidics_v2/software/gui.py:715:CMD_SET.CLEAR
fluidics/software/fluidics/control/disc_pump.py:10:CMD_SET.INITIALIZE_DISC_PUMP
fluidics/software/fluidics/control/disc_pump.py:22:CMD_SET.SET_PUMP_PWR_OPEN_LOOP
fluidics/software/fluidics/control/disc_pump.py:25:CMD_SET.SET_PUMP_PWR_OPEN_LOOP
fluidics/software/fluidics/control/disc_pump.py:29:CMD_SET.SET_PUMP_PWR_OPEN_LOOP
fluidics/software/fluidics/control/disc_pump.py:34:CMD_SET.SET_PUMP_PWR_OPEN_LOOP
fluidics/software/fluidics/control/selector_valve.py:14:CMD_SET.INITIALIZE_ROTARY
fluidics/software/fluidics/control/selector_valve.py:20:CMD_SET.SET_ROTARY_VALVE
software/fluidics_v2/software/fluidics/control/disc_pump.py:7:CMD_SET.INITIALIZE_DISC_PUMP
software/fluidics_v2/software/fluidics/control/disc_pump.py:11:CMD_SET.SET_PUMP_PWR_OPEN_LOOP
software/fluidics_v2/software/fluidics/control/disc_pump.py:13:CMD_SET.SET_PUMP_PWR_OPEN_LOOP
software/fluidics_v2/software/fluidics/control/disc_pump.py:17:CMD_SET.SET_PUMP_PWR_OPEN_LOOP
software/fluidics_v2/software/fluidics/control/disc_pump.py:21:CMD_SET.SET_PUMP_PWR_OPEN_LOOP
software/fluidics_v2/software/fluidics/control/selector_valve.py:12:CMD_SET.INITIALIZE_ROTARY
software/fluidics_v2/software/fluidics/control/selector_valve.py:18:CMD_SET.SET_ROTARY_VALVE
software/fluidics_v2/software/run_sequences.py:64:CMD_SET.CLEAR
fluidics/software/run_sequences.py:72:CMD_SET.CLEAR
```

#### 5.4.27 line 457 — `[COUNT n=5]`  *(predicate self-contained)*

```
$ rg -n -o "CMD_SET\.[A-Z_0-9]+" --glob '*.py' --glob '!**/tests/**' --glob '!**/control/controller.py' software/fluidics_v2/software/ fluidics/software/ software/control/fluidics.py
exit=0   matching lines=19   derived n=5
software/control/fluidics.py:111:CMD_SET.CLEAR
fluidics/software/gui.py:1100:CMD_SET.CLEAR
software/fluidics_v2/software/gui.py:715:CMD_SET.CLEAR
fluidics/software/fluidics/control/disc_pump.py:10:CMD_SET.INITIALIZE_DISC_PUMP
fluidics/software/fluidics/control/disc_pump.py:22:CMD_SET.SET_PUMP_PWR_OPEN_LOOP
fluidics/software/fluidics/control/disc_pump.py:25:CMD_SET.SET_PUMP_PWR_OPEN_LOOP
fluidics/software/fluidics/control/disc_pump.py:29:CMD_SET.SET_PUMP_PWR_OPEN_LOOP
fluidics/software/fluidics/control/disc_pump.py:34:CMD_SET.SET_PUMP_PWR_OPEN_LOOP
fluidics/software/fluidics/control/selector_valve.py:14:CMD_SET.INITIALIZE_ROTARY
fluidics/software/fluidics/control/selector_valve.py:20:CMD_SET.SET_ROTARY_VALVE
software/fluidics_v2/software/fluidics/control/disc_pump.py:7:CMD_SET.INITIALIZE_DISC_PUMP
software/fluidics_v2/software/fluidics/control/disc_pump.py:11:CMD_SET.SET_PUMP_PWR_OPEN_LOOP
software/fluidics_v2/software/fluidics/control/disc_pump.py:13:CMD_SET.SET_PUMP_PWR_OPEN_LOOP
software/fluidics_v2/software/fluidics/control/disc_pump.py:17:CMD_SET.SET_PUMP_PWR_OPEN_LOOP
software/fluidics_v2/software/fluidics/control/disc_pump.py:21:CMD_SET.SET_PUMP_PWR_OPEN_LOOP
software/fluidics_v2/software/fluidics/control/selector_valve.py:12:CMD_SET.INITIALIZE_ROTARY
software/fluidics_v2/software/fluidics/control/selector_valve.py:18:CMD_SET.SET_ROTARY_VALVE
software/fluidics_v2/software/run_sequences.py:64:CMD_SET.CLEAR
fluidics/software/run_sequences.py:72:CMD_SET.CLEAR
```

#### 5.4.28 line 493 — `[ABSENT]`

```
$ rg -n "CMD_SET\\.BEGIN_CLOSED_LOOP" --glob '!**/control/controller.py' software/fluidics_v2/software/
exit=1   matching lines=0
```

#### 5.4.29 line 493 — `[ABSENT]`

```
$ rg -n "CMD_SET\\.BEGIN_CLOSED_LOOP" --glob '!**/control/controller.py' fluidics/software/
exit=1   matching lines=0
```

#### 5.4.30 line 493 — `[ABSENT]`

```
$ rg -n "CMD_SET\\.BEGIN_CLOSED_LOOP" --glob '!**/control/controller.py' software/control/
exit=1   matching lines=0
```

#### 5.4.31 line 494 — `[ABSENT]`

```
$ rg -n "CMD_SET\\.STOP_CLOSED_LOOP" --glob '!**/control/controller.py' software/fluidics_v2/software/
exit=1   matching lines=0
```

#### 5.4.32 line 494 — `[ABSENT]`

```
$ rg -n "CMD_SET\\.STOP_CLOSED_LOOP" --glob '!**/control/controller.py' fluidics/software/
exit=1   matching lines=0
```

#### 5.4.33 line 494 — `[ABSENT]`

```
$ rg -n "CMD_SET\\.STOP_CLOSED_LOOP" --glob '!**/control/controller.py' software/control/
exit=1   matching lines=0
```

#### 5.4.34 line 500 — `[ABSENT]`

```
$ rg -n "CMD_SET\\.VOL_INTEGRATE_SETTING" --glob '!**/control/controller.py' software/fluidics_v2/software/
exit=1   matching lines=0
```

#### 5.4.35 line 500 — `[ABSENT]`

```
$ rg -n "CMD_SET\\.VOL_INTEGRATE_SETTING" --glob '!**/control/controller.py' fluidics/software/
exit=1   matching lines=0
```

#### 5.4.36 line 500 — `[ABSENT]`

```
$ rg -n "CMD_SET\\.VOL_INTEGRATE_SETTING" --glob '!**/control/controller.py' software/control/
exit=1   matching lines=0
```

#### 5.4.37 line 519 — `[ABSENT]`

```
$ rg -n "actual_temp_updating_thread\.start\(\)" software/fluidics_v2/software/
exit=1   matching lines=0
```

#### 5.4.38 line 519 — `[ABSENT]`

```
$ rg -n "actual_temp_updating_thread\.start\(\)" software/control/
exit=1   matching lines=0
```

#### 5.4.39 line 519 — `[ABSENT]`

```
$ rg -n "actual_temp_updating_thread\.start\(\)" fluidics/software/run_sequences.py
exit=1   matching lines=0
```

#### 5.4.40 line 519 — `[ABSENT]`

```
$ rg -n "actual_temp_updating_thread\.start\(\)" fluidics/software/fluidics/
exit=1   matching lines=0
```

#### 5.4.41 line 528 — `[PREDICATE-COMPLETE]`  *(predicate self-contained)*

```
$ rg -n "msg\[[0-9]+\]|getPlungerPos|getCurPort|TCACTUALTEMP|TCADJTEMP|TCSW" software/fluidics_v2/software/fluidics/control/ fluidics/software/fluidics/control/
exit=0   matching lines=68
fluidics/software/fluidics/control/syringe_pump.py:41:        position = self.syringe.getPlungerPos()
fluidics/software/fluidics/control/temperature_controller.py:72:        response = self.send_command("TCADJTEMP?", self._module(channel))
fluidics/software/fluidics/control/temperature_controller.py:76:        response = self.send_command("TCSW?", self._module(channel))
fluidics/software/fluidics/control/temperature_controller.py:87:        self.send_command(f"TCADJTEMP={t}", self._module(channel))
fluidics/software/fluidics/control/temperature_controller.py:91:        response = self.send_command("TCADJTEMP!", self._module(channel))
fluidics/software/fluidics/control/temperature_controller.py:100:        self.send_command(f"TCSW={1 if on else 0}", self._module(channel))
fluidics/software/fluidics/control/temperature_controller.py:104:        response = self.send_command("TCACTUALTEMP?", self._module(channel))
software/fluidics_v2/software/fluidics/control/syringe_pump.py:41:        position = self.syringe.getPlungerPos()
software/fluidics_v2/software/fluidics/control/temperature_controller.py:39:        response = self.send_command('TCADJTEMP?', channel)
software/fluidics_v2/software/fluidics/control/temperature_controller.py:49:        self.send_command('TCADJTEMP=' + str(t), channel)
software/fluidics_v2/software/fluidics/control/temperature_controller.py:56:        response = self.send_command('TCADJTEMP!', channel)
software/fluidics_v2/software/fluidics/control/temperature_controller.py:60:        response = self.send_command('TCACTUALTEMP?', channel)
fluidics/software/fluidics/control/tecancavro/models.py:110:        self.getPlungerPos()
fluidics/software/fluidics/control/tecancavro/models.py:111:        self.getCurPort()
fluidics/software/fluidics/control/tecancavro/models.py:322:                self.getCurPort()
fluidics/software/fluidics/control/tecancavro/models.py:323:                self.getPlungerPos()
fluidics/software/fluidics/control/tecancavro/models.py:631:    def getPlungerPos(self):
fluidics/software/fluidics/control/tecancavro/models.py:633:        self.logCall('getPlungerPos', locals())
fluidics/software/fluidics/control/tecancavro/models.py:675:    def getCurPort(self):
fluidics/software/fluidics/control/tecancavro/models.py:677:        self.logCall('getCurPort', locals())
software/fluidics_v2/software/fluidics/control/tecancavro/models.py:110:        self.getPlungerPos()
software/fluidics_v2/software/fluidics/control/tecancavro/models.py:111:        self.getCurPort()
software/fluidics_v2/software/fluidics/control/tecancavro/models.py:322:                self.getCurPort()
software/fluidics_v2/software/fluidics/control/tecancavro/models.py:323:                self.getPlungerPos()
software/fluidics_v2/software/fluidics/control/tecancavro/models.py:631:    def getPlungerPos(self):
software/fluidics_v2/software/fluidics/control/tecancavro/models.py:633:        self.logCall('getPlungerPos', locals())
software/fluidics_v2/software/fluidics/control/tecancavro/models.py:675:    def getCurPort(self):
software/fluidics_v2/software/fluidics/control/tecancavro/models.py:677:        self.logCall('getCurPort', locals())
fluidics/software/fluidics/control/controller.py:242:        MCU_received_command_UID = (msg[0] << 8) + msg[1] 
fluidics/software/fluidics/control/controller.py:243:        MCU_received_command = msg[2]
fluidics/software/fluidics/control/controller.py:244:        MCU_command_execution_status = msg[3]
fluidics/software/fluidics/control/controller.py:245:        MCU_interal_program = msg[4]
fluidics/software/fluidics/control/controller.py:247:        bubble_sensor_1_state, bubble_sensor_2_state = split_byte(msg[5])
fluidics/software/fluidics/control/controller.py:249:        selector_valve_1_pos = msg[6]
fluidics/software/fluidics/control/controller.py:250:        selector_valve_2_pos = msg[7]
fluidics/software/fluidics/control/controller.py:251:        selector_valve_3_pos = msg[8]
fluidics/software/fluidics/control/controller.py:252:        selector_valve_4_pos = msg[9]
fluidics/software/fluidics/control/controller.py:253:        selector_valve_5_pos = msg[10]
fluidics/software/fluidics/control/controller.py:255:        solenoid_valves = np.int16((int(msg[11])<<8) + msg[12])
fluidics/software/fluidics/control/controller.py:257:        measurement_pump_power = MCU_CONSTANTS.TTP_MAX_PW * float((int(msg[13])<<8)+msg[14])/np.iinfo(np.uint16).max
fluidics/software/fluidics/control/controller.py:259:        _pressure_1_raw = (int(msg[15])<<8) + msg[16]
fluidics/software/fluidics/control/controller.py:260:        _pressure_2_raw = (int(msg[17])<<8) + msg[18]
fluidics/software/fluidics/control/controller.py:261:        _pressure_3_raw = (int(msg[19])<<8) + msg[20]
fluidics/software/fluidics/control/controller.py:262:        _pressure_4_raw = (int(msg[21])<<8) + msg[22]
fluidics/software/fluidics/control/controller.py:272:        flow_1 = float(np.int16((int(msg[23])<<8)+msg[24]))/MCU_CONSTANTS.SCALE_FACTOR_FLOW
fluidics/software/fluidics/control/controller.py:273:        flow_2 = float(np.int16((int(msg[25])<<8)+msg[26]))/MCU_CONSTANTS.SCALE_FACTOR_FLOW
fluidics/software/fluidics/control/controller.py:274:        MCU_CMD_time_elapsed = msg[27]
fluidics/software/fluidics/control/controller.py:276:        vol_ul = (float(np.int16((int(msg[28])<<8)+msg[29]))/np.iinfo(np.int16).max)*MCU_CONSTANTS.VOLUME_UL_MAX
software/fluidics_v2/software/fluidics/control/controller.py:240:        MCU_received_command_UID = (msg[0] << 8) + msg[1] 
software/fluidics_v2/software/fluidics/control/controller.py:241:        MCU_received_command = msg[2]
software/fluidics_v2/software/fluidics/control/controller.py:242:        MCU_command_execution_status = msg[3]
software/fluidics_v2/software/fluidics/control/controller.py:243:        MCU_interal_program = msg[4]
software/fluidics_v2/software/fluidics/control/controller.py:245:        bubble_sensor_1_state, bubble_sensor_2_state = split_byte(msg[5])
software/fluidics_v2/software/fluidics/control/controller.py:247:        selector_valve_1_pos = msg[6]
software/fluidics_v2/software/fluidics/control/controller.py:248:        selector_valve_2_pos = msg[7]
software/fluidics_v2/software/fluidics/control/controller.py:249:        selector_valve_3_pos = msg[8]
software/fluidics_v2/software/fluidics/control/controller.py:250:        selector_valve_4_pos = msg[9]
software/fluidics_v2/software/fluidics/control/controller.py:251:        selector_valve_5_pos = msg[10]
software/fluidics_v2/software/fluidics/control/controller.py:253:        solenoid_valves = np.int16((int(msg[11])<<8) + msg[12])
software/fluidics_v2/software/fluidics/control/controller.py:255:        measurement_pump_power = MCU_CONSTANTS.TTP_MAX_PW * float((int(msg[13])<<8)+msg[14])/np.iinfo(np.uint16).max
software/fluidics_v2/software/fluidics/control/controller.py:257:        _pressure_1_raw = (int(msg[15])<<8) + msg[16]
software/fluidics_v2/software/fluidics/control/controller.py:258:        _pressure_2_raw = (int(msg[17])<<8) + msg[18]
software/fluidics_v2/software/fluidics/control/controller.py:259:        _pressure_3_raw = (int(msg[19])<<8) + msg[20]
software/fluidics_v2/software/fluidics/control/controller.py:260:        _pressure_4_raw = (int(msg[21])<<8) + msg[22]
software/fluidics_v2/software/fluidics/control/controller.py:270:        flow_1 = float(np.int16((int(msg[23])<<8)+msg[24]))/MCU_CONSTANTS.SCALE_FACTOR_FLOW
software/fluidics_v2/software/fluidics/control/controller.py:271:        flow_2 = float(np.int16((int(msg[25])<<8)+msg[26]))/MCU_CONSTANTS.SCALE_FACTOR_FLOW
software/fluidics_v2/software/fluidics/control/controller.py:272:        MCU_CMD_time_elapsed = msg[27]
software/fluidics_v2/software/fluidics/control/controller.py:274:        vol_ul = (float(np.int16((int(msg[28])<<8)+msg[29]))/np.iinfo(np.int16).max)*MCU_CONSTANTS.VOLUME_UL_MAX
```

#### 5.4.42 line 537 — `[ABSENT]`

```
$ rg -n "MCU_received_command_UID" --glob '!**/control/controller.py' software/fluidics_v2/software/
exit=1   matching lines=0
```

#### 5.4.43 line 537 — `[ABSENT]`

```
$ rg -n "MCU_received_command_UID" --glob '!**/control/controller.py' fluidics/software/
exit=1   matching lines=0
```

#### 5.4.44 line 537 — `[ABSENT]`

```
$ rg -n "MCU_received_command_UID" --glob '!**/control/controller.py' software/control/
exit=1   matching lines=0
```

#### 5.4.45 line 538 — `[ABSENT]`

```
$ rg -n "MCU_received_command\b" --glob '!**/control/controller.py' software/fluidics_v2/software/
exit=1   matching lines=0
```

#### 5.4.46 line 538 — `[ABSENT]`

```
$ rg -n "MCU_received_command\b" --glob '!**/control/controller.py' fluidics/software/
exit=1   matching lines=0
```

#### 5.4.47 line 538 — `[ABSENT]`

```
$ rg -n "MCU_received_command\b" --glob '!**/control/controller.py' software/control/
exit=1   matching lines=0
```

#### 5.4.48 line 540 — `[ABSENT]`

```
$ rg -n "MCU_interal_program" --glob '!**/control/controller.py' software/fluidics_v2/software/
exit=1   matching lines=0
```

#### 5.4.49 line 540 — `[ABSENT]`

```
$ rg -n "MCU_interal_program" --glob '!**/control/controller.py' fluidics/software/
exit=1   matching lines=0
```

#### 5.4.50 line 540 — `[ABSENT]`

```
$ rg -n "MCU_interal_program" --glob '!**/control/controller.py' software/control/
exit=1   matching lines=0
```

#### 5.4.51 line 541 — `[ABSENT]`

```
$ rg -n "bubble_sensor_states" --glob '!**/control/controller.py' software/fluidics_v2/software/
exit=1   matching lines=0
```

#### 5.4.52 line 541 — `[ABSENT]`

```
$ rg -n "bubble_sensor_states" --glob '!**/control/controller.py' fluidics/software/
exit=1   matching lines=0
```

#### 5.4.53 line 541 — `[ABSENT]`

```
$ rg -n "bubble_sensor_states" --glob '!**/control/controller.py' software/control/
exit=1   matching lines=0
```

#### 5.4.54 line 542 — `[ABSENT]`

```
$ rg -n "selector_valves_pos" --glob '!**/control/controller.py' software/fluidics_v2/software/
exit=1   matching lines=0
```

#### 5.4.55 line 543 — `[ABSENT]`

```
$ rg -n "solenoid_valves" --glob '!**/control/controller.py' software/fluidics_v2/software/
exit=1   matching lines=0
```

#### 5.4.56 line 543 — `[ABSENT]`

```
$ rg -n "solenoid_valves" --glob '!**/control/controller.py' fluidics/software/
exit=1   matching lines=0
```

#### 5.4.57 line 543 — `[ABSENT]`

```
$ rg -n "solenoid_valves" --glob '!**/control/controller.py' software/control/
exit=1   matching lines=0
```

#### 5.4.58 line 544 — `[ABSENT]`

```
$ rg -n "measurement_pump_power" --glob '!**/control/controller.py' software/fluidics_v2/software/
exit=1   matching lines=0
```

#### 5.4.59 line 544 — `[ABSENT]`

```
$ rg -n "measurement_pump_power" --glob '!**/control/controller.py' fluidics/software/
exit=1   matching lines=0
```

#### 5.4.60 line 544 — `[ABSENT]`

```
$ rg -n "measurement_pump_power" --glob '!**/control/controller.py' software/control/
exit=1   matching lines=0
```

#### 5.4.61 line 546 — `[ABSENT]`

```
$ rg -n "flowrates" --glob '!**/control/controller.py' software/fluidics_v2/software/
exit=1   matching lines=0
```

#### 5.4.62 line 546 — `[ABSENT]`

```
$ rg -n "flowrates" --glob '!**/control/controller.py' fluidics/software/
exit=1   matching lines=0
```

#### 5.4.63 line 546 — `[ABSENT]`

```
$ rg -n "flowrates" --glob '!**/control/controller.py' software/control/
exit=1   matching lines=0
```

#### 5.4.64 line 548 — `[ABSENT]`

```
$ rg -n "MCU_CMD_time_elapsed" --glob '!**/control/controller.py' software/fluidics_v2/software/
exit=1   matching lines=0
```

#### 5.4.65 line 548 — `[ABSENT]`

```
$ rg -n "MCU_CMD_time_elapsed" --glob '!**/control/controller.py' fluidics/software/
exit=1   matching lines=0
```

#### 5.4.66 line 548 — `[ABSENT]`

```
$ rg -n "MCU_CMD_time_elapsed" --glob '!**/control/controller.py' software/control/
exit=1   matching lines=0
```

#### 5.4.67 line 549 — `[ABSENT]`

```
$ rg -n "vol_ul" --glob '!**/control/controller.py' software/fluidics_v2/software/
exit=1   matching lines=0
```

#### 5.4.68 line 549 — `[ABSENT]`

```
$ rg -n "vol_ul" --glob '!**/control/controller.py' fluidics/software/
exit=1   matching lines=0
```

#### 5.4.69 line 549 — `[ABSENT]`

```
$ rg -n "vol_ul" --glob '!**/control/controller.py' software/control/
exit=1   matching lines=0
```

#### 5.4.70 line 550 — `[ABSENT]`

```
$ rg -n "get_plunger_position" software/control/
exit=1   matching lines=0
```

#### 5.4.71 line 550 — `[ABSENT]`

```
$ rg -n "get_plunger_position" software/squid/
exit=1   matching lines=0
```

#### 5.4.72 line 575 — `[PREDICATE-COMPLETE]`  *(predicate self-contained)*

```
$ rg -n "get_mcu_status\(\)" software/fluidics_v2/software/ fluidics/software/ software/control/
exit=0   matching lines=12
software/fluidics_v2/software/fluidics/control/controller.py:194:        status = self.get_mcu_status()
software/fluidics_v2/software/fluidics/control/controller.py:196:            status = self.get_mcu_status()
software/fluidics_v2/software/fluidics/control/controller.py:738:            self.get_mcu_status()
fluidics/software/fluidics/control/selector_valve.py:28:        data = self.fc.get_mcu_status()
fluidics/software/fluidics/control/controller.py:194:        mcu_data = self.get_mcu_status()
fluidics/software/fluidics/control/controller.py:197:            mcu_data = self.get_mcu_status()
fluidics/software/fluidics/control/controller.py:739:            self.get_mcu_status()
software/fluidics_v2/software/tests/startup.py:38:        fc.get_mcu_status()
software/fluidics_v2/software/tests/startup.py:41:        fc.get_mcu_status()
fluidics/software/tests/hardware/startup.py:38:        fc.get_mcu_status()
fluidics/software/tests/hardware/startup.py:41:        fc.get_mcu_status()
fluidics/software/server.py:225:        return {"live": True, "data": self.controller.get_mcu_status()}
```

#### 5.4.73 line 578 — `[ABSENT]`

```
$ rg -n "APScheduler|threading\.Timer|sched\.scheduler|crontab" software/fluidics_v2/software/
exit=1   matching lines=0
```

#### 5.4.74 line 578 — `[ABSENT]`

```
$ rg -n "APScheduler|threading\.Timer|sched\.scheduler|crontab" fluidics/software/
exit=1   matching lines=0
```

#### 5.4.75 line 578 — `[ABSENT]`

```
$ rg -n "APScheduler|threading\.Timer|sched\.scheduler|crontab" software/control/fluidics.py
exit=1   matching lines=0
```

#### 5.4.76 line 612 — `[PREDICATE-COMPLETE]`  *(predicate self-contained)*

```
$ rg -n "FileHandler|to_csv|open\(os\.path\.join|\.csv" software/fluidics_v2/software/fluidics/ fluidics/software/fluidics/ software/control/fluidics.py
exit=0   matching lines=5
fluidics/software/fluidics/control/tecancavro/models.py:123:        hdlr = logging.FileHandler(fp)
software/fluidics_v2/software/fluidics/control/tecancavro/models.py:123:        hdlr = logging.FileHandler(fp)
fluidics/software/fluidics/control/controller.py:166:            self.measurement_file = open(os.path.join(Path.home(),"Downloads","Fluidic Controller Logged Measurement_" + datetime.now().strftime('%Y-%m-%d %H-%M-%S.%f') + ".csv"), "w+")
software/fluidics_v2/software/fluidics/control/controller.py:166:            self.measurement_file = open(os.path.join(Path.home(),"Downloads","Fluidic Controller Logged Measurement_" + datetime.now().strftime('%Y-%m-%d %H-%M-%S.%f') + ".csv"), "w+")
fluidics/software/fluidics/sequences.py:131:    elif path.endswith(".csv"):
```

#### 5.4.77 line 620 — `[ABSENT]`

```
$ rg -n "log_measurements\s*=\s*True" --glob '!**/tests/**' software/fluidics_v2/software/
exit=1   matching lines=0
```

#### 5.4.78 line 620 — `[ABSENT]`

```
$ rg -n "log_measurements\s*=\s*True" --glob '!**/tests/**' fluidics/software/
exit=1   matching lines=0
```

#### 5.4.79 line 620 — `[ABSENT]`

```
$ rg -n "log_measurements\s*=\s*True" --glob '!**/tests/**' software/control/
exit=1   matching lines=0
```

#### 5.4.80 line 621 — `[ABSENT]`

```
$ rg -n "debug\s*=\s*True" --glob '!**/tests/**' software/fluidics_v2/software/
exit=1   matching lines=0
```

#### 5.4.81 line 621 — `[ABSENT]`

```
$ rg -n "debug\s*=\s*True" --glob '!**/tests/**' fluidics/software/
exit=1   matching lines=0
```

#### 5.4.82 line 621 — `[ABSENT]`

```
$ rg -n "debug\s*=\s*True" --glob '!**/tests/**' software/control/
exit=1   matching lines=0
```

#### 5.4.83 line 623 — `[ABSENT]`

```
$ rg -n "recorded_data" software/control/
exit=1   matching lines=0
```

#### 5.4.84 line 623 — `[ABSENT]`

```
$ rg -n "recorded_data" software/squid/
exit=1   matching lines=0
```

#### 5.4.85 line 630 — `[ABSENT]`

```
$ rg -n "CMD_SET\.INITIALIZE_(PRESSURE_SENSOR|FLOW_SENSOR|BUBBLE_SENSORS|VALVES)" --glob '!**/tests/**' --glob '!**/control/controller.py' software/fluidics_v2/software/
exit=1   matching lines=0
```

#### 5.4.86 line 630 — `[ABSENT]`

```
$ rg -n "CMD_SET\.INITIALIZE_(PRESSURE_SENSOR|FLOW_SENSOR|BUBBLE_SENSORS|VALVES)" --glob '!**/tests/**' --glob '!**/control/controller.py' fluidics/software/
exit=1   matching lines=0
```

#### 5.4.87 line 630 — `[ABSENT]`

```
$ rg -n "CMD_SET\.INITIALIZE_(PRESSURE_SENSOR|FLOW_SENSOR|BUBBLE_SENSORS|VALVES)" --glob '!**/tests/**' --glob '!**/control/controller.py' software/control/
exit=1   matching lines=0
```

#### 5.4.88 line 652 — `[ABSENT]`

```
$ rg -n "\['waste_port'\]" software/fluidics_v2/software/
exit=1   matching lines=0
```

#### 5.4.89 line 652 — `[ABSENT]`

```
$ rg -n "\['waste_port'\]" software/control/
exit=1   matching lines=0
```

## 6. The opcode-count re-derivation, in full

`design.md` §4.3 records a three-way discrepancy: `recon-fluidics-v2.md` §2 and §11 say "exactly 4"
then list five, while `scope.md` says "only 5 of 24". Per NFR-1.3 a count discrepancy is settled by
stating a predicate and a scope and re-deriving, never by preferring a source.

**Denominator.** `CMD_SET` is declared at `fv2/software/fluidics/control/_def.py:42-66` and
`sf/software/fluidics/control/_def.py:42-66`. The predicate keys on the alignment column unique to
that class body (`=` at column 32); `COMMAND_STATUS`, `VALVE_POSITIONS` and `MCU_CONSTANTS` members
in the same file align differently and are excluded. Now one token per tree:

```
$ rg -c '^.{31}= [0-9]' software/fluidics_v2/software/fluidics/control/_def.py
exit=0
24
```
```
$ rg -c '^.{31}= [0-9]' fluidics/software/fluidics/control/_def.py
exit=0
24
```

**24 per tree**, contiguous `CLEAR = 0` … `EJECT_MEDIUM = 23`, which `§3.4` accounts for exactly:
five production opcodes plus nineteen unreachable-capability rows.

**Numerator.** `**/control/controller.py` is excluded because every opcode appears there by
construction as an encoder arm; `**/tests/**` is excluded because the hardware scripts are not
production paths. This is the one count whose scope cannot be split without changing the figure:

```
$ rg -n -o "CMD_SET\.[A-Z_0-9]+" --glob '*.py' --glob '!**/tests/**' --glob '!**/control/controller.py' software/fluidics_v2/software/ fluidics/software/ software/control/fluidics.py
exit=0   matching lines=19   distinct opcodes=5
software/control/fluidics.py:111:CMD_SET.CLEAR
fluidics/software/gui.py:1100:CMD_SET.CLEAR
software/fluidics_v2/software/gui.py:715:CMD_SET.CLEAR
fluidics/software/fluidics/control/disc_pump.py:10:CMD_SET.INITIALIZE_DISC_PUMP
fluidics/software/fluidics/control/disc_pump.py:22:CMD_SET.SET_PUMP_PWR_OPEN_LOOP
fluidics/software/fluidics/control/disc_pump.py:25:CMD_SET.SET_PUMP_PWR_OPEN_LOOP
fluidics/software/fluidics/control/disc_pump.py:29:CMD_SET.SET_PUMP_PWR_OPEN_LOOP
fluidics/software/fluidics/control/disc_pump.py:34:CMD_SET.SET_PUMP_PWR_OPEN_LOOP
fluidics/software/fluidics/control/selector_valve.py:14:CMD_SET.INITIALIZE_ROTARY
fluidics/software/fluidics/control/selector_valve.py:20:CMD_SET.SET_ROTARY_VALVE
software/fluidics_v2/software/fluidics/control/disc_pump.py:7:CMD_SET.INITIALIZE_DISC_PUMP
software/fluidics_v2/software/fluidics/control/disc_pump.py:11:CMD_SET.SET_PUMP_PWR_OPEN_LOOP
software/fluidics_v2/software/fluidics/control/disc_pump.py:13:CMD_SET.SET_PUMP_PWR_OPEN_LOOP
software/fluidics_v2/software/fluidics/control/disc_pump.py:17:CMD_SET.SET_PUMP_PWR_OPEN_LOOP
software/fluidics_v2/software/fluidics/control/disc_pump.py:21:CMD_SET.SET_PUMP_PWR_OPEN_LOOP
software/fluidics_v2/software/fluidics/control/selector_valve.py:12:CMD_SET.INITIALIZE_ROTARY
software/fluidics_v2/software/fluidics/control/selector_valve.py:18:CMD_SET.SET_ROTARY_VALVE
software/fluidics_v2/software/run_sequences.py:64:CMD_SET.CLEAR
fluidics/software/run_sequences.py:72:CMD_SET.CLEAR
```

Distinct opcodes: **5** — `CLEAR`, `INITIALIZE_DISC_PUMP`, `INITIALIZE_ROTARY`, `SET_PUMP_PWR_OPEN_LOOP`, `SET_ROTARY_VALVE`. The same five in each
generation: the `software/fluidics_v2/` rows plus `software/control/fluidics.py:111`, and the
`fluidics/` rows, each cover exactly those five.

**Determination: 5 of 24 per generation** — agrees with `scope.md`, disagrees with
`recon-fluidics-v2.md`'s "exactly 4". Since `scope.md` is **not** shown wrong, no scope-owner note
was written; `tasks.md` sub-task 3.3 conditions it on exactly that. The recon wording is an
evidence-base contradiction for the errata register in `map-08 §2`; `map-02` states the re-derived
figure with its predicate and never restates the superseded one.

## 7. Anchor resolution

- Anchors extracted and resolved: **748**
- Unresolvable: **0**
- Bare filenames used as an anchor for a behavioural claim (NFR-1.1): **0**
- Relative `` `:NNN` `` references, which would not resolve standalone: **0**

**PASS** — 748/748.

## 8. FR-5.2 — protocol claims from PINNED alone, declared host-side-only

The PINNED tree ships no firmware, so no protocol claim about the device side can be a direct read
there. The absence is itself an anchored claim:

```
$ rg --files -g '*.ino' -g '*.h' -g '*.cpp' software/fluidics_v2/
exit=1   matching lines=0
```

`§1.5` carries the FR-5.2 declaration table — **7 rows**, columns `Claim`, `Verifiable from`,
`Tree required to verify` — every row naming SF@HEAD as the tree required: the 30-byte frame layout
as *transmitted*; the 60 ms transmit and 20 ms tick intervals; exact-size command validation; the
identity of the on-device rotary-valve driver; the collapse of device-level valve fault detail; that
the pressure and flow fields carry values from installed sensors; and that a dropped command reads as
a stale success. Four sections point back to it at the point of claim:

- line 63: claim is declared host-side-only there — see `§1.5`.
- line 199: generation the bus and driver identity are host-side-unverifiable — `§1.5`.
- line 296: | Device-level fault detail | No firmware in this tree to preserve or collapse anything; the host's fault vocabulary is the four `COMMAND_STATUS` valu
- line 427: **Target scope: SF@HEAD.** The other generation ships no firmware (`§1.5`), so nothing in this
- line 600: SF@HEAD, exactly as in `§1.5`; the host source there contains no tick or transmit interval at all.
- line 639: | Flow sensor 1 (Sensirion SLF3X, I²C) | `INITIALIZE_FLOW_SENSOR = 3` | No | As above; callers `fv2/software/tests/startup.py:17`, `fv2/software/tests

Mechanical check — no claim carrying `{PINNED}` rests on a firmware anchor:

```
$ grep "sf/firmware/" .specs/features/fluidics-logging-architecture/spec-memory/map-02-fluidics-device-layer.md | grep -c "{PINNED}"
0
$ grep "sf/firmware/" .specs/features/fluidics-logging-architecture/spec-memory/map-02-fluidics-device-layer.md | grep -c "{BOTH}"
0
```

Zero on both. **PASS** — no firmware-anchored claim is attributed to PINNED, and none to BOTH, which
would silently assert the firmware half for a tree that has none.

## 9. Firmware-side versus host-side provenance of the telemetry and sensor claims

Of the **90 lines** citing an `sf/firmware/` anchor, 13 carry an explicit `{SF@HEAD}` brace on the
same line; the rest are table rows whose `Target` or per-generation column supplies the label, or
continuation lines of a sentence labelled at its opening (§10 audits at paragraph granularity, the
unit `map-00 §1.2` binds).

| Claim | Rests on | Attribution | PINNED status |
|---|---|---|---|
| `SSCX_QTY = 0` while the firmware indexes `pressure_results[0]` and `[1]` | firmware only — `sf/firmware/_defs.h:40-41`, `sf/firmware/controller_teensy41.ino:53`, `:125-129`, `:185-186`, `:454-462` | `{SF@HEAD}` in prose, `Target = SF@HEAD` in the `§4.5` row | **not claimed for PINNED** — sensor population is a compile-time firmware constant, hence row 6 of `§1.5` |
| The consequence: pressure/vacuum PIDs and peak detection inoperative, globals reading out of a zero-length array | the firmware anchors above plus an explicit `[INFERENCE]` with `basis:`; not runtime-verified, no hardware attached | `{SF@HEAD}` | not claimed for PINNED |
| Five closed-loop controllers exist and run every loop iteration | firmware only — `sf/firmware/controller_teensy41.ino:26-30`, `:96-100`, `:327`, `:505-515`, `:935-990` | `§3.3` opens with `**Target scope: SF@HEAD.**`, the artifact's only section-level scope line | **not claimed for PINNED** — `§3.3`'s second sentence says so and cites only the PINNED host-side encoder |
| The controllers are unreachable from the sequence layer | **host-side in both trees** — reachability is a search over host code, which is why `§3.4`'s `[ABSENT …]` rows for `BEGIN_CLOSED_LOOP` and `STOP_CLOSED_LOOP` are scoped to `fv2/software/`, `sf/software/` and `software/control/`, never to firmware | anchors carry both prefixes; `§3.4` has no `Target` column per §4.10 | claimed for **both** generations — the one half of the closed-loop story PINNED can support |

The same split governs the sampling intervals: `§4.2` states the 20 ms tick and 60 ms transmit as
SF@HEAD-only and then says, in the same paragraph, that neither is verifiable for the other
generation and that its host source contains no interval at all.

## 10. Target labelling — paragraph-level audit

`map-00 §1.2` admits three attribution forms: a section-level scope line, a brace token in the
sentence, or a `Target` table column. The audit unit is the paragraph or table row, not the physical
line.

- Brace-form claim-level labels: **79**
- Section-level scope lines: **1** — `**Target scope: SF@HEAD.**` at `§3.3`
- Tables with a `Target` column: `§1.3`, `§1.4`, `§3.1`, `§4.1`, `§4.2`, `§4.3`, `§4.4`, `§4.5` — every
  row populated and inside the four-label vocabulary (§2)
- Tables whose per-generation split *is* the schema: `§2.3`, `§3.5` (`PINNED + anchor` /
  `SF@HEAD + anchor`) and `§1.5` (`Tree required to verify`)
- Banned attribution synonyms (FR-1.4) used as an attribution: **0**

### 10.1 The seven defects of revision 2, now repaired

| # | Section | Was | Now |
|---|---|---|---|
| 1 | `§2.2` | No token anywhere in the paragraph, which mixes a firmware fact with a both-trees host fact | `{SF@HEAD}` on the firmware clause, `{BOTH}` on the host clause |
| 2 | `§3.1` | **Prose attribution**: "one generation sleeps uninterruptibly … while the other waits on a `threading.Event`" | Rewritten as two clauses carrying `{PINNED}` and `{SF@HEAD}` |
| 3 | `§4.1` | Untracked-`server.py` paragraph unlabelled | `{SF@HEAD}` |
| 4 | `§4.2` | Scheduler-absence claim had an `[ABSENT …]` token but no attribution | `{BOTH}` on the heading sentence |
| 5 | `§4.2` | Target given as the prose phrase `` `Target = SF@HEAD` only `` | `{SF@HEAD}` brace token |
| 6 | `§4.2` | "sampling regime defeats its own disabled check" cited both trees with no token | `{BOTH}` |
| 7 | `§4.3` | Concluded "in either generation" — prose attribution | `{BOTH}` |

Two of the seven attributed by **prose phrase**. That evades FR-1.4's banned-synonym list, which
lists literals, *and* a brace-token grep, which counts tokens: there is no forbidden word and no
missing token. Any artifact comparing two generations in prose is exposed to it.

### 10.2 Residual detector hits, classified

The paragraph detector — any paragraph containing an anchor, carrying no brace token, in a section
without a scope line — flags **5** blocks. All 5 are non-claims and owe no attribution:

| Section | Line | What it is |
|---|---|---|
| `§preamble` | 3 | Preamble pointing at `map-00-index.md` §1 for the conventions; asserts nothing about either tree |
| `§1.3` | 93 | Caption plus the `[PREDICATE-COMPLETE …]` token; the paths it contains sit inside `predicate=`, not in a claim |
| `§1.3` | 98 | Table legend explaining that the `Anchor` column lists `fv2/` then `sf/`; the claims are the rows, each with a `Target` cell |
| `§3.2` | 392 | Numbered continuation of the sentence two lines above, "Three unit systems coexist in the pump path {BOTH}:" |
| `§4.3` | 614 | Commentary on the caption predicate's own output — that its third hit is a sequence-file reader, not a telemetry sink |

## 11. Notation-token census

| Token / literal | Count |
|---|---|
| `PREDICATE-COMPLETE` | 6 |
| `[ABSENT:` | 78 |
| `[COUNT n=` | 5 |
| `[INFERENCE]` | 6 |
| `basis:` | 6 |
| `[FINDING:` | 22 |
| `[UNKNOWN:` | 1 |
| `[MEASURED]` | 0 |
| `[DERIVED:` | 0 |
| `[EXECUTED:` | 0 |
| `_Provenance:` | 4 |
| `FLA-` | 0 |
| `SHALL` | 0 |

- `[INFERENCE]` **6**, literal `basis:` **6** — one per inference, NFR-2 satisfied.
- `[MEASURED]` and `[DERIVED: …]` **0 each**; no prose writes a payload-less family name in bracket
  form, which `map-00 §1.4` forbids outside its definition region.
- `[EXECUTED: …]` **0** — every claim rests on a read or a read-only search.
- `_Provenance:` **4**, one per `##` section, each its section's last line:
  - `184:_Provenance: recon-fluidics-v2.md §2, §5, §6; recon-fluidics.md §2.2._`
  - `326:_Provenance: recon-fluidics-v2.md §2, §11; recon-fluidics.md §2.3._`
  - `521:_Provenance: recon-fluidics-v2.md §3, §4, §11; recon-fluidics.md §2.4._`
  - `657:_Provenance: recon-fluidics-v2.md §5, §11; recon-fluidics.md §2.5._`
- **`FLA-` identifiers: 0.** Every finding is a collection token for Task 9.
- `SHALL` **0**.

## 12. Collection tokens for Task 9

**22 distinct `[FINDING: <slug>]`**, each used once:

- `closed-loop-surface-unreachable-from-sequences`
- `declared-command-length-contradicted`
- `frame-fields-overloaded-by-inert-debug-branch`
- `mcu-telemetry-decoded-then-discarded`
- `measurement-csv-path-and-timestamp-unfit`
- `nineteen-of-twenty-four-opcodes-have-no-production-caller`
- `pinned-disc-pump-dwell-uninterruptible`
- `pinned-temperature-poller-never-started`
- `pinned-valve-id-is-enumerate-index`
- `production-paths-initialise-no-sensors`
- `sampling-regime-defeats-the-disabled-integrity-check`
- `second-flow-sensor-column-is-fictional`
- `solenoid-bank-has-no-production-path`
- `syringe-flow-rate-unit-mismatch`
- `syringe-silent-replay-recovery`
- `syringe-state-is-projected-not-measured`
- `syringe-waitready-timeout-unreachable`
- `telemetry-persistence-default-off-and-unreachable`
- `third-valve-not-compiled-in`
- `valve-position-presets-drifted`
- `wait-for-stop-untimed`
- `waste-port-config-key-overridden-by-literal`

**1 `[UNKNOWN: …]`**, in question form:

- Is the untracked HTTP server module at sf/software/server.py deployed anywhere, making it a real telemetry consumer?

## 13. Quarantine block

- One `<!-- NON-NORMATIVE:BEGIN owner=deferred-fluidics-remediation -->` block, which
  `map-00 §1.6` rule 2 admits and whose own text states the owning feature does not yet exist.
- The artifact's last section (`### 5.`), per rule 1, and the only one.
- "would require" / "would involve" phrasing only; no `SHALL`.
- Outside it: no remediation, patch, diff hunk or edit instruction against any file outside
  `spec-memory/` (FR-21.2). No markdown code fence exists anywhere in the artifact.

## 14. Still open, for the design owner

- **`design.md` §2.14's `map-02` partition is incomplete by three sections** — §3.2. Adjudicated to
  §2.14's own first outcome; `design.md` untouched.
- **`map-00 §1.6`'s `###` quarantine heading collides with §1.8's provenance rule** — a `###` block
  after the last `##` section's provenance line is textually inside that section. Numbered `### 5.`
  here so it cannot read as a child of `§4`.
- **The `predicate=` whitelist has no `sort`/`uniq`**, so a distinct-set count cannot reduce to one
  number; the `n=5` opcode token is an enumerating predicate with the reduction shown in §6.
- **`scope=` as a glob or population phrase**, used for the seven tokens of §5.3 that could not be
  split. `map-00 §1.4.1` says `<path-or-glob>` while `design.md` §2.14 says
  `<path, glob, or population>`; this artifact relies on the wider form. Worth reconciling.

## 15. Verdict

| Assertion | Result |
|---|---|
| `§1`–`§4` present with the specified subsections | PASS |
| Fourteen specified structured blocks with their exact column sets | PASS |
| Exactly six `[PREDICATE-COMPLETE …]` tokens at the six listed sites, well-formed | PASS |
| No seventh completeness site invented, including through the `scope=` repair | PASS |
| The ten allowlisted sites carry none | PASS |
| Sections in neither §2.14 list adjudicated and recorded | PASS |
| Every `[ABSENT …]` a token with a freshly run search returning zero matches | PASS (78/78) |
| Every `[COUNT …]` reproduces its recorded `n` | PASS (5/5) |
| No predicate fails to resolve a path; no `scope=` holds a comma | PASS (0 failures, 0 commas) |
| No absence claim vacuous through an empty scope | PASS (0 empty scopes) |
| Opcode-set re-derivation shown in full | PASS (§6) |
| Every anchor resolves | PASS (748/748) |
| No blank cells in the columns `design.md` §4.7 marks non-blank | PASS |
| Closed vocabularies respected | PASS |
| Every protocol claim from PINNED alone marked host-side-only; no `{PINNED}` claim on a firmware anchor | PASS (§8) |
| Firmware versus host provenance of the telemetry and sensor claims stated explicitly | PASS (§9) |
| Every claim carries a target label in one of the three admitted forms | PASS — 5 detector hits, all classified non-claims (§10.2) |
| Zero `FLA-` identifiers; findings emitted as `[FINDING: <slug>]` | PASS |

No open failures. Four items in §14 are questions for the design owner, not defects in this artifact.
