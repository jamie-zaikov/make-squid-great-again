# Fluidics Observability — Sink Inventory and Lost Observability

The intersection of the two preceding artifacts: which fluidics output exists, which of it reaches the
main log, and what the stack produces and then destroys. Conventions, target labels, path roots and
notation are bound in `map-00 §1`. The system-wide sink inventory and the bypass register this file
joins to are `map-05 §3` and `map-05 §4`; the disposition of each acquired telemetry value is
`map-02 §4.1` and is not restated here.

---

## 1. Fluidics observability inventory and the path into the main log

### 1.1 Fluidics sink inventory (FR-17)

One row per emission channel of the fluidics stack or of its Squid-side bridge. `In main log` answers
FR-17's reachability question for the *information* a channel carries rather than for the artifact it
produces: the on-screen pane and its manual export both read `Yes` because `log_status` mirrors each
line it appends into logger `squid.FluidicsWidget` (`software/control/widgets.py:10276`, logger built
at `:9927`) {SQUID-SIDE}. `Bypass` takes a `Key` from `map-05 §4` or `—`; a channel whose
non-reachability is a records-not-logs classification rather than a logging-framework bypass carries
`—` here and is classified at `map-05 §3.2` with its `exempt:` string instead, because this column's
vocabulary admits no `exempt:` value.

Complete with respect to the enumeration and scope below, not asserted exhaustive.
[PREDICATE-COMPLETE: predicate=`enum:recon-logging.md §3a, §7c, §7d; recon-fluidics.md §2.7; recon-fluidics-v2.md §9` scope=`fluidics sinks named in the evidence base`]

| Sink | Mechanism | Anchor | Trigger condition | Default state | In main log | Target | Bypass | Source section |
|---|---|---|---|---|---|---|---|---|
| Control-layer device diagnostics | `print()` → `sys.stdout` | Valve move `fv2/software/fluidics/control/selector_valve.py:17`, valve init `fv2/software/fluidics/control/selector_valve.py:14`, disc pump `fv2/software/fluidics/control/disc_pump.py:8`, syringe pump `fv2/software/fluidics/control/syringe_pump.py:18` and `fv2/software/fluidics/control/syringe_pump.py:38`, temperature write `fv2/software/fluidics/control/temperature_controller.py:57`, temperature callback failure `fv2/software/fluidics/control/temperature_controller.py:80` and `fv2/software/fluidics/control/temperature_controller.py:115` {PINNED}; the same channel at `sf/software/fluidics/control/selector_valve.py:19`, `sf/software/fluidics/control/selector_valve.py:16`, `sf/software/fluidics/control/disc_pump.py:11`, `sf/software/fluidics/control/syringe_pump.py:18`, `sf/software/fluidics/control/temperature_controller.py:92`, `sf/software/fluidics/control/temperature_controller.py:122`, `sf/software/fluidics/control/temperature_controller.py:209`, `sf/software/fluidics/sequence_utils.py:16` {SF@HEAD} | One line per valve move, one per device at construction, one per target-temperature write, one per failed temperature callback | `always` | No | `BOTH` | `fluidics-print-to-stdout` | `recon-fluidics.md §2.7` item 1; `recon-fluidics-v2.md §9`; `recon-logging.md §7d` |
| Sequence dump | `print()` of a whole pandas `Series` → `sys.stdout` | `fv2/software/fluidics/merfish_operations.py:13`, `fv2/software/fluidics/open_chamber_operations.py:14` {PINNED}; `sf/software/fluidics/merfish_operations.py:16`, `sf/software/fluidics/open_chamber_operations.py:25` {SF@HEAD} | Once per sequence entering `process_sequence`, i.e. once per row of the sequence table per round | `always` | No | `BOTH` | `fluidics-print-to-stdout` | `recon-fluidics.md §2.7` item 1; `recon-fluidics-v2.md §9` |
| Timestamp-prefixed helper | `print_message()`, a `print()` wrapper prepending `%m/%d %H:%M:%S` | Definition `fv2/software/fluidics/control/controller.py:13-17`, its one call site `fv2/software/fluidics/control/controller.py:72` {PINNED}; definition `sf/software/fluidics/control/controller.py:13-17`, call site `sf/software/fluidics/control/controller.py:72` {SF@HEAD} | Once per controller connection, on the `Teensy connected` line | `always` | No | `BOTH` | `fluidics-print-to-stdout` | `recon-fluidics.md §2.7` item 1; `recon-fluidics-v2.md §9` |
| Controller debug console dump | `print()` of the raw status bytes and of the formatted 22-field status line → `sys.stdout` | Raw frame `fv2/software/fluidics/control/controller.py:238`, status line `fv2/software/fluidics/control/controller.py:307`, flag default `debug=False` at `fv2/software/fluidics/control/controller.py:154` {PINNED}; `sf/software/fluidics/control/controller.py:240`, `sf/software/fluidics/control/controller.py:309`, `sf/software/fluidics/control/controller.py:154` {SF@HEAD} | Every status read, but only when the controller is constructed with `debug=True`, which no production site passes — [ABSENT: predicate=`rg -n "debug\s*=\s*True" --glob '!**/tests/**' software/fluidics_v2/software/` scope=`fv2/software/`] [ABSENT: predicate=`rg -n "debug\s*=\s*True" --glob '!**/tests/**' fluidics/software/` scope=`sf/software/`] | `off` | No | `BOTH` | `fluidics-print-to-stdout` | `new:map-06 §1.1` |
| Standalone entry-point output | `print()` → `sys.stdout` from the standalone GUI, the port lister, the sequence runner's progress callbacks and the config converter | `fv2/software/gui.py:538`, `fv2/software/list_controllers.py:4-8`, `fv2/software/run_sequences.py:69-78` {PINNED}; `sf/software/gui.py:674`, `sf/software/gui.py:941`, `sf/software/gui.py:957`, `sf/software/gui.py:1089`, `sf/software/list_controllers.py:4-8`, `sf/software/run_sequences.py:77-86`, `sf/software/convert_config.py:41`, `sf/software/convert_config.py:48` {SF@HEAD} | Whenever a fluidics tree is driven by its own entry points rather than through the Squid bridge | `always` | No | `BOTH` | `fluidics-print-to-stdout` | `recon-fluidics-v2.md §9`; `recon-logging.md §7d` |
| Sequence-runner fatal-error line | `print(..., file=sys.stderr)` — the one fluidics diagnostic that targets stderr | `fv2/software/run_sequences.py:116` {PINNED}; `sf/software/run_sequences.py:130` {SF@HEAD} | Once, on the top-level `except` of the CLI sequence runner | `always` | No | `BOTH` | `fluidics-print-to-stdout` | `new:map-06 §1.1` |
| Pump-discovery leftovers | `print('1')` / `print('2')` → `sys.stdout` inside the vendored Tecan transport's auto-discovery loop | `fv2/software/fluidics/control/tecancavro/transport.py:97` and `fv2/software/fluidics/control/tecancavro/transport.py:100` {PINNED}; `sf/software/fluidics/control/tecancavro/transport.py:97` and `sf/software/fluidics/control/tecancavro/transport.py:100` {SF@HEAD} | Twice per candidate serial port per pump address during discovery | `always` | No | `BOTH` | `fluidics-print-to-stdout` | `recon-fluidics-v2.md §9` |
| Bridge worker-callback output | `print()` → `sys.stdout` from the four default `worker_callbacks` lambdas | `software/control/fluidics.py:58-61`; replaced wholesale when the GUI installs its own dictionary at `software/control/widgets.py:10096-10103` | Sequence progress, worker error, worker completion and time estimate — one line each, whenever the facade is driven without a caller-supplied callback dictionary | `always` | No | `SQUID-SIDE` | `fluidics-print-to-stdout` | `recon-logging.md §7c`; `recon-fluidics-v2.md §9` |
| Bridge port-name dump | `print()` → `sys.stdout` of the assembled reagent-port name list | `software/control/fluidics.py:88`, inside `_load_config` called from the constructor at `software/control/fluidics.py:65` | Once per facade construction, i.e. once per process that enables fluidics | `always` | No | `SQUID-SIDE` | `fluidics-print-to-stdout` | `recon-logging.md §7c`; `recon-fluidics-v2.md §9` |
| Measurement CSV | 22-column CSV file written per status read | Opened `fv2/software/fluidics/control/controller.py:166`, header `fv2/software/fluidics/control/controller.py:167`, row `fv2/software/fluidics/control/controller.py:301`, flush at 500 rows `fv2/software/fluidics/control/controller.py:302-305`, gate default `fv2/software/fluidics/control/controller.py:154` {PINNED}; the same sink at `sf/software/fluidics/control/controller.py:166-167` and `sf/software/fluidics/control/controller.py:303-307` {SF@HEAD} | One row per `get_mcu_status()` call, but only when the controller is constructed with `log_measurements=True`, which no production site passes — [ABSENT: predicate=`rg -n "log_measurements\s*=\s*True" --glob '!**/tests/**' software/fluidics_v2/software/` scope=`fv2/software/`] [ABSENT: predicate=`rg -n "log_measurements\s*=\s*True" --glob '!**/tests/**' fluidics/software/` scope=`sf/software/`] | `off` | No | `BOTH` | `—` | `recon-fluidics.md §2.7` item 2; `recon-fluidics-v2.md §9`; `recon-logging.md §3a` |
| Tecan `XCaliburD` file logger | `logging.FileHandler` on a top-level logger named `XCaliburD`, outside `squid.*` | Logger and handler `fv2/software/fluidics/control/tecancavro/models.py:118-127`, reached from the guard at `fv2/software/fluidics/control/tecancavro/models.py:97-98`, instrumentation `fv2/software/fluidics/control/tecancavro/models.py:129-139`, wrapper defaults `fv2/software/fluidics/control/syringe_pump.py:12` and `fv2/software/fluidics/control/syringe_pump.py:26-27` {PINNED}; identical at `sf/software/fluidics/control/tecancavro/models.py:118-127` {SF@HEAD} | Each pump call and response, and requires the pump model to be constructed with `debug=True`, which no production site passes — the predicates of the row above cover the same flag | `off` | No | `BOTH` | `tecan-foreign-logger` | `recon-fluidics.md §2.7` item 3; `recon-fluidics-v2.md §9`; `recon-logging.md §3a`, `§7d` |
| Bridge `log_callback` → Qt → `squid` logger | Optional callable invoked with a message string, wired to a Qt signal whose slot mirrors into logger `squid.FluidicsWidget` | Declaration `software/control/fluidics.py:27`, store `software/control/fluidics.py:63`, call sites `software/control/fluidics.py:264`, `software/control/fluidics.py:271`, `software/control/fluidics.py:305`; assignment `software/control/widgets.py:9931`; mirror `software/control/widgets.py:10276` | Three messages per fluidics round, and just while the object holding the assignment exists — `§1.2` | `on` | Yes | `SQUID-SIDE` | `—` | `recon-logging.md §7c`; `recon-fluidics-v2.md §9` |
| On-screen fluidics status pane | Read-only `QTextEdit`, one `[hh:mm:ss] message` line per call | Widget `software/control/widgets.py:10039-10041`, append `software/control/widgets.py:10271`, mirror `software/control/widgets.py:10276`; further feeders `software/control/widgets.py:10089`, `software/control/widgets.py:10122-10134`, `software/control/widgets.py:10145-10183`, `software/control/widgets.py:10236`, `software/control/widgets.py:10246`, `software/control/widgets.py:10249` | Each `log_status` call, whether from the bridge callback or from GUI-local operator actions | `on` | Yes | `SQUID-SIDE` | `—` | `recon-logging.md §7c`; `recon-fluidics-v2.md §9` |
| Manual pane export | `QFileDialog` save of the pane's plain text to an operator-chosen `.txt` | `software/control/widgets.py:10278-10287`, dialog `software/control/widgets.py:10280`, write `software/control/widgets.py:10284` | Operator presses the save button; never automatic | `operator-initiated` | Yes | `SQUID-SIDE` | `—` | `recon-logging.md §7c`; `recon-fluidics-v2.md §9` |
| uvicorn access and error records | uvicorn's built-in logging configuration on `sys.stderr`; `uvicorn.run` is called with no `log_config` | `sf/software/server.py:400` | Each HTTP request and each server-side error, whenever the fluidics HTTP service runs | `always` | No | `SF@HEAD` | `uvicorn-defaults` | `recon-logging.md §3a`, `§7d` |
| HTTP service readiness line | `print()` → `sys.stdout` | `sf/software/server.py:251` | Once per service start | `always` | No | `SF@HEAD` | `fluidics-print-to-stdout` | `recon-logging.md §7d` |

Three consequences of the table, each stated as its own claim.

**The fluidics package creates no logger.** Neither fluidics package imports the logging framework outside the vendored Tecan directory {BOTH} — [ABSENT: predicate=`rg -n -e "import logging" -e "getLogger" -e "squid\.logging" --glob '!**/tecancavro/**' software/fluidics_v2/software/fluidics/` scope=`fv2/software/fluidics/`] [ABSENT: predicate=`rg -n -e "import logging" -e "getLogger" -e "squid\.logging" --glob '!**/tecancavro/**' fluidics/software/fluidics/` scope=`sf/software/fluidics/`] — and neither does the
Squid-side bridge: [ABSENT: predicate=`rg -n -e "import logging" -e "logger" -e "getLogger" software/control/fluidics.py` scope=`software/control/fluidics.py`].
The `print(` population the bridge and the two packages present is
[COUNT n=28 predicate=`rg -o --glob '*.py' --glob '!**/tests/**' 'print\(' software/fluidics_v2/software/ \| wc -l` scope=`fv2/software/`]
[COUNT n=37 predicate=`rg -o --glob '*.py' --glob '!**/tests/**' 'print\(' fluidics/software/ \| wc -l` scope=`sf/software/`]
[COUNT n=5 predicate=`rg -o "print\(" software/control/fluidics.py \| wc -l` scope=`software/control/fluidics.py`].
Two occurrences per tree are inside a triple-quoted, commented-out mismatch block
(`fv2/software/fluidics/control/controller.py:319-320` {PINNED};
`sf/software/fluidics/control/controller.py:320-321` {SF@HEAD}), so the raw figures overstate live
call sites by two per tree; the block itself is `map-02 §1.4`.
`FLA-F-095`

**One row is the automatic path into the main log.** It is the `log_callback` row {SQUID-SIDE}, and it
carries three messages per fluidics round. The pane row and the export row read `Yes` because they
carry that same mirrored text, not because either adds a second path: both are downstream of the one
`self._log.info(message)` call at `software/control/widgets.py:10276` {SQUID-SIDE}, whose reachability
`§1.2` establishes.

**The whole stack is behind a default-off constant.** `RUN_FLUIDICS = False`
(`software/control/_def.py:1262`) gates the one production construction of the facade
(`software/control/microscope.py:176-177`) —
[COUNT n=1 predicate=`rg -n "= Fluidics\(" software/` scope=`software/`] {SQUID-SIDE}, so on a stock configuration none of these
channels comes into existence.

The one row whose `Bypass` key mis-describes its own mechanism is the sequence-runner fatal-error line:
it writes to `sys.stderr`, whereas `fluidics-print-to-stdout` is named for the stdout case. The key is
nonetheless the correct join target, because what that register row records is the absence of a logging
framework in the fluidics layer rather than the choice of stream, and `map-05 §4` owns the vocabulary.
Carried as `FLA-U-045` in `map-08 §1`.

### 1.2 The bridge's path into the main log — the `log_callback` seam (FR-17.1)

**Target scope: SQUID-SIDE.** The seam lives entirely in the parent repository; neither fluidics tree
references it — the search below returns six hits, none of them under a fluidics tree root.
[COUNT n=6 predicate=`rg -n "log_callback" software/ fluidics/` scope=`the callback-attribute population the predicate searches`]

Four parts, each anchored.

**(a) The default is `None`.** The facade's constructor declares
`log_callback: Optional[Callable] = None` (`software/control/fluidics.py:27`) and stores the parameter
unchanged at `software/control/fluidics.py:63`. No default callable, no null-object substitute and no
guard is installed at either line.

**(b) Three call sites use it, and their identity is determined.** `run_before_imaging` fires it with
`"Running sequences before imaging"` (`software/control/fluidics.py:264`); `run_after_imaging` fires it
with `"Running sequences after imaging"` (`software/control/fluidics.py:271`); `update_port` fires it
with `f"Running fluidics round for Probe Port {self.port_list[index]}"`
(`software/control/fluidics.py:305`). The acquisition loop calls `update_port` then
`run_before_imaging` before imaging and `run_after_imaging` after it, once per time point
(`software/control/core/multi_point_worker.py:504-506`, `software/control/core/multi_point_worker.py:518`),
so a fluidics round contributes three messages and no more.

**(c) The sole assigning site is the GUI**, and the reading sites are the three of (b) — complete with
respect to the predicate and scope below, not asserted exhaustive.
[PREDICATE-COMPLETE: predicate=`rg -n "log_callback" software/ fluidics/` scope=`the callback-attribute population the predicate searches`]
`FluidicsWidget.__init__` executes
`self.fluidics.log_callback = self.log_message_signal.emit` at `software/control/widgets.py:9931`, on
the signal declared at `software/control/widgets.py:9922` and connected to `log_status` at
`software/control/widgets.py:9936`. `log_status` appends the line to the on-screen pane
(`software/control/widgets.py:10271`) and mirrors the unprefixed message into the widget's logger
(`software/control/widgets.py:10276`), which is `squid.FluidicsWidget`, built at
`software/control/widgets.py:9927`. That assignment is the one write to the attribute outside the
facade's own module.

**(d) Unassigned, the seam raises.** The attribute is called without a callability check, so on the
first of the three sites reached it raises `TypeError: 'NoneType' object is not callable`
[INFERENCE] (basis: stdlib call semantics on `None` at `software/control/fluidics.py:264`, together
with (a)'s default and the absence of any guard between the two lines; no run was made — NFR-4). The
production construction site supplies neither callback argument:
`Fluidics(config_path=control._def.FLUIDICS_CONFIG_PATH, simulation=simulated)`
(`software/control/microscope.py:177`), behind the `RUN_FLUIDICS` gate at
`software/control/microscope.py:176`.

**Reachability of (d), stated precisely.** The acquisition-loop coupling is itself guarded by
`use_fluidics` (`software/control/core/multi_point_worker.py:503`,
`software/control/core/multi_point_worker.py:516`, initialised `False` at
`software/control/core/multi_point_controller.py:228`), and the flag is set true at one site, the same
GUI that performs the assignment (`software/control/widgets.py:9654`) —
[COUNT n=1 predicate=`rg -n "set_use_fluidics\(True\)" software/` scope=`software/`]. So under the
shipped entry points the raise is **latent**: whenever the loop can reach a call site, the assignment
has already happened. It becomes live for any consumer that takes the facade off the microscope
(`software/control/core/multi_point_controller.py:190`) and drives `update_port`,
`run_before_imaging` or `run_after_imaging` itself without constructing the widget. No committed
non-GUI driver does so today — the repository's headless acquisition script references the fluidics
stack nowhere: [ABSENT: predicate=`rg -n "fluidic" software/scripts/run_acquisition.py` scope=`software/scripts/run_acquisition.py`] — so the defect is a property of the seam rather than of a
present caller.
`FLA-F-096`

The seam's other consequence is silent rather than loud: a non-GUI driver that never reaches a call
site also never installs the mirror at `software/control/widgets.py:10276`, so the fluidics messages
that a GUI run would place in the main log are not merely reformatted but absent.

### 1.3 Stream-destination mismatch (FR-17.2)

Two streams, one direction of travel, and no bridge between them.

**The fluidics diagnostics target `sys.stdout`.** The `print()` sites of `§1.1` pass no `file=`
argument — `fv2/software/fluidics/control/selector_valve.py:17` and
`fv2/software/fluidics/merfish_operations.py:13` {PINNED};
`sf/software/fluidics/control/selector_valve.py:19` and `sf/software/fluidics/merfish_operations.py:16`
{SF@HEAD}; `software/control/fluidics.py:58-61` and `software/control/fluidics.py:88` {SQUID-SIDE} —
so the destination is the process's standard output.
[DERIVED: stdlib `print()` semantics, whose `file` parameter defaults to `sys.stdout`; not observed on a target machine]

**The squid console handler targets `sys.stderr`.** `software/squid/logging.py:55` constructs a bare
`StreamHandler()` with no stream argument, sets it to `INFO` at `software/squid/logging.py:62`, and
attaches it to the squid root logger at `software/squid/logging.py:63` {SQUID-SIDE}.
[DERIVED: stdlib `logging.StreamHandler` semantics, whose stream defaults to `sys.stderr` when the argument is omitted; not observed on a target machine]

**One fluidics site is on the other stream.** The CLI sequence runner's top-level handler passes
`file=sys.stderr` explicitly (`fv2/software/run_sequences.py:116` {PINNED};
`sf/software/run_sequences.py:130` {SF@HEAD}). It shares a stream with the console handler and still
enters no formatter, no level and no file, because it is a `print()` rather than a log record.

**Nothing redirects one stream into the other.** No stream reassignment and no redirection context
manager exists in the parent repository or in either fluidics tree.
[ABSENT: predicate=`rg -n -e "sys\.stdout\s*=" -e "redirect_stdout" software/` scope=`software/`]
[ABSENT: predicate=`rg -n -e "sys\.stdout\s*=" -e "redirect_stdout" software/fluidics_v2/software/` scope=`fv2/software/`]
[ABSENT: predicate=`rg -n -e "sys\.stdout\s*=" -e "redirect_stdout" fluidics/software/` scope=`sf/software/`]
The consequence is that the fluidics diagnostics are on a stream no handler reads, so they are shaped
by no formatter, carry no level, and land in no file — the console the operator watches shows them
interleaved with squid's stderr output because a terminal merges the two descriptors into one view,
while a launcher capturing one descriptor and not the other separates them again.
[DERIVED: POSIX stream semantics — an interactive terminal is the same device on both descriptors, and a redirection of one leaves the other unaffected; not observed on a target machine]
`FLA-F-097`

_Provenance: `recon-logging.md` §3a, §7c, §7d; `recon-fluidics.md` §2.7; `recon-fluidics-v2.md` §9._

## 2. Lost observability

### 2.1 Lost-observability register (FR-18)

Information the fluidics stack produces or receives and then destroys. `Key` is a local join slug,
unique within this register. `Loss mechanism` is drawn from the closed vocabulary of seven values
`str(e)-truncation`, `return-value-discarded`, `overwritten-in-memory`, `gated-persistence-off`,
`never-emitted`, `stdout-uncaptured`, `inert-instrumentation`. `What would be required to observe it`
describes the condition under which the information would survive; it is a statement of fact about the
code as it stands, not a proposal. `Source item` cites the evidence-base item each row answers, in the
form the token below establishes: `bullet <n>` numbers the nine bullets of the first named section's loss
list, `item <n>` the three sinks the second named section enumerates, and `new:` marks a loss class
this pass raised.

Complete with respect to the enumeration and scope below, not asserted exhaustive.
[PREDICATE-COMPLETE: predicate=`enum:recon-fluidics-v2.md §9; recon-fluidics.md §2.7` scope=`loss classes named in the evidence base`]

| Key | Information lost | Point of loss | Loss mechanism | What would be required to observe it | Target | Source item | Findings |
|---|---|---|---|---|---|---|---|
| `mcu-status-frame-overwritten` | Each decoded status frame in full — pressures, flow rates, bubble-sensor nibbles, five valve positions, solenoid word, pump power, elapsed time, integrated volume | `fv2/software/fluidics/control/controller.py:326-339` {PINNED}; `sf/software/fluidics/control/controller.py:327-340` {SF@HEAD} — the dict is rebuilt wholesale per call, so each sample replaces the last | `overwritten-in-memory` | A consumer that reads the dict between two status reads, of which the disposition table at `map-02 §4.1` records exactly one {SF@HEAD} | `BOTH` | `recon-fluidics-v2.md §9 bullet 1` | `FLA-F-021` |
| `measurement-csv-gated-off` | The persisted 22-column form of that same frame | Gate default `fv2/software/fluidics/control/controller.py:154`, open `fv2/software/fluidics/control/controller.py:166`, row write `fv2/software/fluidics/control/controller.py:301` {PINNED}; `sf/software/fluidics/control/controller.py:154` and `sf/software/fluidics/control/controller.py:166` {SF@HEAD} | `gated-persistence-off` | A production construction passing `log_measurements=True`; and for the file to be usable, a path other than the hardcoded `~/Downloads` and a timestamp carrying the year and sub-second digits, which the format at `fv2/software/fluidics/control/controller.py:278` omits | `BOTH` | `recon-fluidics.md §2.7 item 2` | `FLA-F-023` `FLA-F-024` |
| `command-execution-status-discarded` | The per-command execution-status byte, the one field that says whether the device accepted and completed the command | Returned at `fv2/software/fluidics/control/controller.py:198` and `fv2/software/fluidics/control/controller.py:341`, dropped at `fv2/software/fluidics/control/selector_valve.py:54`, `fv2/software/fluidics/control/selector_valve.py:58`, `fv2/software/fluidics/control/selector_valve.py:64`, `fv2/software/fluidics/control/disc_pump.py:14`, `fv2/software/fluidics/control/disc_pump.py:18`, `fv2/software/fluidics/control/disc_pump.py:22` {PINNED}; returned as a dict at `sf/software/fluidics/control/controller.py:342` and dropped by its callers {SF@HEAD} | `return-value-discarded` | A caller that binds the return value and branches on it, or an emission at the return point itself | `BOTH` | `recon-fluidics-v2.md §9 bullet 2` | `FLA-F-098` |
| `valve-move-confirmation-never-produced` | Whether a valve reached the requested port; the host records the request as its own state | `fv2/software/fluidics/control/selector_valve.py:18-19` — the command is sent and the local `position` attribute is assigned from the request, with no readback {PINNED} | `never-emitted` | A position readback after the move of the kind the other generation performs at `sf/software/fluidics/control/selector_valve.py:27-29` {SF@HEAD}, plus an emission of the compared result | `PINNED` | `recon-fluidics-v2.md §9 bullet 3` | `FLA-F-099` |
| `exception-detail-truncated-to-str` | Traceback, exception type and chained cause for each fluidics failure; what survives is one interpolated message string | `fv2/software/fluidics/experiment_worker.py:90` and `fv2/software/fluidics/experiment_worker.py:94`, plus the six `OperationError` wrappers at `fv2/software/fluidics/merfish_operations.py:41`, `fv2/software/fluidics/merfish_operations.py:68`, `fv2/software/fluidics/merfish_operations.py:101`, `fv2/software/fluidics/open_chamber_operations.py:70`, `fv2/software/fluidics/open_chamber_operations.py:104`, `fv2/software/fluidics/open_chamber_operations.py:135` — [COUNT n=8 predicate=`rg -o --glob '!**/tecancavro/**' "str\(e\)" software/fluidics_v2/software/fluidics/ \| wc -l` scope=`fv2/software/fluidics/`] {PINNED}; the same shape at `sf/software/fluidics/experiment_worker.py:85` and `sf/software/fluidics/experiment_worker.py:89` with eight wrappers — [COUNT n=10 predicate=`rg -o --glob '!**/tecancavro/**' "str\(e\)" fluidics/software/fluidics/ \| wc -l` scope=`sf/software/fluidics/`] {SF@HEAD}. Two temperature-callback failures discard the exception object outright, reporting a constant string (`fv2/software/fluidics/control/temperature_controller.py:80` and `fv2/software/fluidics/control/temperature_controller.py:115` {PINNED}; `sf/software/fluidics/control/temperature_controller.py:122` and `sf/software/fluidics/control/temperature_controller.py:209` {SF@HEAD}) | `str(e)-truncation` | An emission that takes the exception object rather than its `str()`; the traceback module is imported nowhere in either tree — [ABSENT: predicate=`rg -n "traceback" software/fluidics_v2/software/` scope=`fv2/software/`] [ABSENT: predicate=`rg -n "traceback" fluidics/software/` scope=`sf/software/`] | `BOTH` | `recon-fluidics-v2.md §9 bullet 4` | `FLA-F-100` |
| `syringe-command-stream-inert` | Each pump command string and each parsed response — the instrumentation exists and is wired through the pump driver | Guard `fv2/software/fluidics/control/tecancavro/models.py:132` and `fv2/software/fluidics/control/tecancavro/models.py:138`, flag set at `fv2/software/fluidics/control/tecancavro/models.py:96`, model default `fv2/software/fluidics/control/tecancavro/models.py:44`, wrapper default `fv2/software/fluidics/control/syringe_pump.py:12` {PINNED}; identical at `sf/software/fluidics/control/tecancavro/models.py:132` {SF@HEAD}. The instrumented population is [COUNT n=45 predicate=`rg -o -e "self\.logCall\(" -e "self\.logDebug\(" software/fluidics_v2/software/fluidics/control/tecancavro/models.py \| wc -l` scope=`fv2/software/fluidics/control/tecancavro/models.py`] [COUNT n=45 predicate=`rg -o -e "self\.logCall\(" -e "self\.logDebug\(" fluidics/software/fluidics/control/tecancavro/models.py \| wc -l` scope=`sf/software/fluidics/control/tecancavro/models.py`] | `inert-instrumentation` | `debug=True` at the wrapper, which forwards its own default and which no production site overrides (`fv2/software/fluidics/control/syringe_pump.py:26`) | `BOTH` | `recon-fluidics-v2.md §9 bullet 5` | `FLA-F-101` |
| `tecan-debug-log-gated-off` | The file that would receive those calls, plus its own timestamps at millisecond resolution | Creation guard `fv2/software/fluidics/control/tecancavro/models.py:97-98`, logger and handler `fv2/software/fluidics/control/tecancavro/models.py:118-127` {PINNED}; identical at `sf/software/fluidics/control/tecancavro/models.py:118-127` {SF@HEAD} | `gated-persistence-off` | The same flag; and the file would still sit outside `squid.*` on a logger named `XCaliburD`, at whatever the process working directory happens to be (`fv2/software/fluidics/control/syringe_pump.py:27`) | `BOTH` | `recon-fluidics.md §2.7 item 3` | `FLA-F-087` |
| `auto-recovery-replay-unrecorded` | That the pump faulted on code 7, 9 or 10, was re-initialised, and had its previous command replayed against the fluidic path | Handler `fv2/software/fluidics/control/tecancavro/models.py:733`, last command captured `fv2/software/fluidics/control/tecancavro/models.py:737`, re-init `fv2/software/fluidics/control/tecancavro/models.py:741`, resend `fv2/software/fluidics/control/tecancavro/models.py:752`; the would-be record is the inert `logDebug` at `fv2/software/fluidics/control/tecancavro/models.py:734`, `fv2/software/fluidics/control/tecancavro/models.py:740` and `fv2/software/fluidics/control/tecancavro/models.py:750` {PINNED}; identical at `sf/software/fluidics/control/tecancavro/models.py:733-752` {SF@HEAD} | `inert-instrumentation` | The same flag as the row above; without it a replayed dispense is indistinguishable from a single dispense in any surviving artifact | `BOTH` | `recon-fluidics-v2.md §9 bullet 6` | `FLA-F-102` |
| `operation-timing-never-recorded` | Start time, end time and measured duration of each fluidic operation | `fv2/software/fluidics/control/tecancavro/models.py:286` reads the accumulated estimate and `fv2/software/fluidics/control/tecancavro/models.py:289` consumes it to size a sleep; the estimate returned at `fv2/software/fluidics/control/tecancavro/models.py:225` is an estimate rather than a measurement {PINNED}; identical at `sf/software/fluidics/control/tecancavro/models.py:286-289` {SF@HEAD} | `never-emitted` | A timestamped emission at operation entry and exit; the estimate is accumulated per chained command (`fv2/software/fluidics/control/tecancavro/models.py:457`, `fv2/software/fluidics/control/tecancavro/models.py:487`) and never compared against elapsed time | `BOTH` | `recon-fluidics-v2.md §9 bullet 7` | `FLA-F-103` |
| `correlation-identifiers-never-emitted` | Run, experiment, sequence and command identity on fluidics output, enumerated in `§2.2` | `fv2/software/fluidics/control/controller.py:349` increments the command UID and `fv2/software/fluidics/control/controller.py:202-203` writes it to the wire, while the CSV column at `fv2/software/fluidics/control/controller.py:167` is the one place it is formatted for output {PINNED}; `sf/software/fluidics/control/controller.py:350` and `sf/software/fluidics/control/controller.py:204-205` {SF@HEAD} | `never-emitted` | An identifier argument on the emission path, and an identifier crossing the bridge — the facade takes none: [ABSENT: predicate=`rg -n -e "experiment_ID" -e "experiment_id" -e "run_id" software/control/fluidics.py` scope=`software/control/fluidics.py`] | `BOTH` | `recon-fluidics-v2.md §9 bullet 8` | `FLA-F-104` |
| `standalone-gui-output-uncaptured` | Each diagnostic of a session driven by a fluidics tree's own GUI | `fv2/software/gui.py:538` {PINNED}; `sf/software/gui.py:1089`, `sf/software/gui.py:941`, `sf/software/gui.py:957` {SF@HEAD} | `stdout-uncaptured` | A launcher that captures the process's standard output. Neither tree commits one — [ABSENT: predicate=`rg -l "Exec=" software/fluidics_v2/` scope=`fv2/`] [ABSENT: predicate=`rg -l "Exec=" fluidics/` scope=`sf/`] — so what happens to the stream is a property of the operator's invocation rather than of the code | `BOTH` | `recon-fluidics-v2.md §9 bullet 9` | `FLA-F-105` |
| `bridge-and-layer-print-uncaptured` | Each fluidics diagnostic produced during a Squid-driven run: valve moves, sequence dumps, device initialisation, worker progress and worker errors | `software/control/fluidics.py:58-61` and `software/control/fluidics.py:88` {SQUID-SIDE}; the control-layer sites tabulated in `§1.1` {BOTH} | `stdout-uncaptured` | A handler on the stream these lines target, or a logger in place of `print()` — `§1.3` shows the stream carries no handler | `BOTH` | `recon-fluidics.md §2.7 item 1` | `FLA-F-095` |
| `run-parameters-not-persisted` | Which reagent ports ran in which order, which sequence file drove them, and which sequences ran before versus after imaging | `software/control/core/multi_point_controller.py:150-151` — the acquisition record carries one boolean and no other fluidics field {SQUID-SIDE} | `never-emitted` | The fields enumerated in `§2.3` written into the acquisition record at the same point the boolean is | `SQUID-SIDE` | `new:map-06 §2.3` | `FLA-F-106` |

### 2.2 Correlation identifiers (FR-18.1)

`Exists internally` asks whether the identifier is constructed and held somewhere in the running
system; `Emitted on any output` asks whether it appears on a fluidics line that survives the call —
a log record, a printed line, or a written row. Neither column is blank on any row.

Complete with respect to the predicate and scope below, not asserted exhaustive.
[PREDICATE-COMPLETE: predicate=`rg -n -e "cmd_uid" -e "experiment_ID" -e "run_id" -e "sequence_name" -e "fluidic_port" -e "time_point" software/control/fluidics.py software/fluidics_v2/software/fluidics/ fluidics/software/fluidics/` scope=`the identifier population the predicate searches across the bridge plus the two fluidics packages`]

| Identifier | Exists internally | Anchor | Emitted on any output | Where it would appear if emitted |
|---|---|---|---|---|
| `cmd_uid` — the host's per-command counter | Yes | Initialised `fv2/software/fluidics/control/controller.py:170`, written into bytes 0-1 of each command at `fv2/software/fluidics/control/controller.py:202-203`, incremented `fv2/software/fluidics/control/controller.py:349` {PINNED}; `sf/software/fluidics/control/controller.py:170`, `sf/software/fluidics/control/controller.py:204-205`, `sf/software/fluidics/control/controller.py:350` {SF@HEAD} | No | Beside the echoed value in the measurement CSV, which is default-off (`§2.1` key `measurement-csv-gated-off`), and in the mismatch report inside the commented-out block at `fv2/software/fluidics/control/controller.py:320` |
| `MCU_received_command_UID` — the device's echo of that counter | Yes | Decoded `fv2/software/fluidics/control/controller.py:240`, interpolated into the CSV row at `fv2/software/fluidics/control/controller.py:279` {PINNED}; `sf/software/fluidics/control/controller.py:242` {SF@HEAD} | No | The `rx_uid` column declared in the CSV header at `fv2/software/fluidics/control/controller.py:167` — the one place in either tree where a command identifier is formatted for an artifact |
| `experiment_ID` — the Squid run's directory-bearing identity | Yes | `software/control/core/multi_point_controller.py:454` {SQUID-SIDE} | No | The three bridge messages of `§1.2` and each fluidics line of `§1.1`; it does not cross the bridge — [ABSENT: predicate=`rg -n -e "experiment_ID" -e "experiment_id" -e "run_id" software/control/fluidics.py` scope=`software/control/fluidics.py`] |
| `run_id` — the watchdog heartbeat's UUID for the run | Yes | `software/squid/acquisition_state.py:90` {SQUID-SIDE} | No | As above; the fluidics stack is not a party to the heartbeat record |
| `time_point` — the round index driving the port selection | Yes | Passed into the facade at `software/control/core/multi_point_worker.py:504` {SQUID-SIDE} | No | The round message at `software/control/fluidics.py:305`, which interpolates the selected port name and drops the index that selected it |
| `sequence_name` — the identity of the sequence being executed | Yes | Read at `fv2/software/fluidics/merfish_operations.py:15` {PINNED}; the Squid-side reader is `software/control/widgets.py:10236` {SQUID-SIDE}. The other generation keys the same concept `type` instead (`sf/software/fluidics/merfish_operations.py:17`) {SF@HEAD}, so the Squid-side reader names a column that generation's schema does not define — the schema difference itself is `map-03 §1.1` | Yes | Already emitted, though along the GUI path: `software/control/widgets.py:10236` interpolates it into a status message that reaches the main log through `software/control/widgets.py:10276` {SQUID-SIDE} |
| `fluidic_port` — the reagent port a sequence targets | Yes | Rewritten per round at `software/control/fluidics.py:306` {SQUID-SIDE} | Yes | Already emitted as a port name in the round message at `software/control/fluidics.py:305`, and printed as a physical valve index at `fv2/software/fluidics/control/selector_valve.py:17` {PINNED} — two spellings of the same port, neither carrying the other |

**The determination.** No identifier that identifies a *run* — `experiment_ID`, `run_id`, or the round
index — appears on any fluidics line produced by the two packages {BOTH}, and none appears on any line
produced by the bridge {SQUID-SIDE}. The two identifiers that do appear are per-sequence and per-port,
and reach an artifact through the GUI mirror alone {SQUID-SIDE}; the two command-level identifiers exist
on the wire and are formatted for exactly one artifact, the default-off CSV {BOTH}. The practical consequence is that
a fluidics line found in the main log cannot be attributed to a run, a round, or a command without the
surrounding timestamps, and two concurrent processes' lines are indistinguishable.
`FLA-F-104`

The physical-versus-logical mismatch on the last row is its own defect: the valve-move line reports the
valve id and the port index within that valve, while the operator selected a logical reagent port from
the name list built at `software/control/fluidics.py:83-87`, so the two cannot be joined without
re-deriving the valve topology {BOTH}.
`FLA-F-107`

### 2.3 Run reproducibility from persisted metadata (FR-18.2)

**Target scope: SQUID-SIDE.** The acquisition record is written by the Squid side; neither fluidics
package references it —
[ABSENT: predicate=`rg -n -e "acquisition\.yaml" -e "acquisition parameters" software/fluidics_v2/software/` scope=`fv2/software/`]
[ABSENT: predicate=`rg -n -e "acquisition\.yaml" -e "acquisition parameters" fluidics/software/` scope=`sf/software/`]

What the acquisition record carries about fluidics:

| Field | Anchor |
|---|---|
| `fluidics.enabled` — a single boolean, the value of the controller's `use_fluidics` flag | `software/control/core/multi_point_controller.py:150-151`, written into `acquisition.yaml` at `software/control/core/multi_point_controller.py:154-158` |

That is the whole fluidics contribution to the record. The sibling artifact `acquisition parameters.json`
carries no fluidics key at all — [ABSENT: predicate=`rg -n "acquisition_parameters\[.fluidic" software/control/core/multi_point_controller.py` scope=`software/control/core/multi_point_controller.py`] — and its writer is
`software/control/core/multi_point_controller.py:501-503`.

The parameters a fluidics run consumes and the record omits, complete with respect to the predicate and
scope below, not asserted exhaustive:
[PREDICATE-COMPLETE: predicate=`rg -n -e "yaml_dict\[" -e "acquisition_parameters\[" software/control/core/multi_point_controller.py` scope=`the field set of the acquisition-record writer in the multi-point controller`]

1. **The round list** — which reagent ports ran, and in which order. Supplied by the GUI at
   `software/control/widgets.py:9657` and stored at `software/control/fluidics.py:311`; the record
   receives no field derived from it.
2. **The port-to-reagent name mapping** — which reagent each port held. Built at
   `software/control/fluidics.py:83-87` from the configuration file's `reagent_name_mapping`; not
   serialised, so a recorded port number does not resolve to a reagent afterwards.
3. **The sequence file** — its path and its contents, which set flow rates, volumes, incubation times
   and repeat counts. Read at `software/control/fluidics.py:129` from a path the operator chooses at
   `software/control/widgets.py:10122-10124`; neither the path nor a digest of the file is recorded.
4. **The before-versus-after partition** — which sequences ran before imaging and which after, derived
   at `software/control/fluidics.py:149-150` from the position of the `Imaging` row.
5. **The fluidics configuration file** — its path and contents, holding valve topology, port counts and
   pump parameters. Defaulted at `software/control/_def.py:1263` and consumed at
   `software/control/microscope.py:177`.
6. **The waste-port override** — passed as the literal `3` at `software/control/fluidics.py:100`
   irrespective of the configured value, so the record would misdescribe the run even if it carried the
   configuration file.
7. **The observability flags themselves** — whether telemetry persistence or pump debug logging were
   active. Defaults at `fv2/software/fluidics/control/controller.py:154` {PINNED} and
   `fv2/software/fluidics/control/syringe_pump.py:12` {PINNED}; nothing records which values a run used.
8. **Per-round timing** — when each round started and finished, per `§2.1` key
   `operation-timing-never-recorded`.

**Reconstructible from its own metadata: `No`.** The reason is that the record's fluidics content is one
boolean, so a reader can establish that fluidics ran and nothing about what it did. One field comes
close and does not close the gap: `nt`, the time-point count
(`software/control/core/multi_point_controller.py:94`), equals the number of rounds on the fluidics path
because the same GUI handler sets it from the round list (`software/control/widgets.py:9656`). It
therefore bounds how many rounds occurred, but it is a generic imaging field rather than a fluidics one,
its equality with the round count holds for that one caller and nowhere else, and it names no reagent, no port and
no sequence. The determination is `No` rather than `Partial` for that reason — nothing in the record
identifies fluidic content.
`FLA-F-106`

_Provenance: `recon-fluidics-v2.md` §9; `recon-fluidics.md` §2.7, §5; `recon-logging.md` §7c._
