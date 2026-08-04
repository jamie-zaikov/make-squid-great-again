# Fluidics & Logging Architecture Map — Squid-Side Integration

This artifact describes the seam between the parent repository and the fluidics stack: one facade
module, its lifecycle, the acquisition loop that drives it, the Qt widgets that expose it to an
operator, the state it leaves behind between acquisitions, and how far the repository's other drivers
of the instrument can reach it.

Conventions, target-label bindings, path roots and notation grammar are in `map-00 §1`; the revisions
each claim is stated against are in `map-00 §2.1`. Read `map-01` before this artifact: which fluidics
tree the facade below is written against, and what that costs, is `map-01`'s subject and is not restated
here — this artifact makes no claim about it in prose.

Almost everything below is a `SQUID-SIDE` claim, and `SQUID-SIDE` is generation-independent — the
files are in the parent repository and do not change when the submodule pin moves. Each `##` section
therefore carries a section-level scope line. Two claims reach past the seam and cannot inherit that
scope — the pump-attribute mismatch in `§1.1` and the module count in `§5.1` — and each carries brace
tokens rather than attributing a tree in prose. Both mix a parent-repository fact with a fluidics-tree
fact in one sentence, so each carries **two** tokens, not one: four brace tokens in total, and
`grep -oE '\{(PINNED|SF@HEAD|BOTH|SQUID-SIDE)\}'` over this file returns exactly those four.

---

## 1. The facade and its lifecycle

**Target scope: SQUID-SIDE.**

One module is the seam. `software/control/fluidics.py` holds one class, `Fluidics`
(`software/control/fluidics.py:21`), across 322 lines
[COUNT n=322 predicate=`wc -l software/control/fluidics.py` scope=`software/control/fluidics.py`],
and it reaches the fluidics package by mutating the import path rather than by declaring a
dependency: `sys.path.append("fluidics_v2/software")` at `software/control/fluidics.py:6`, followed by
package-qualified imports such as `software/control/fluidics.py:16`. The appended path is **relative**,
so it resolves against the process working directory and names `software/fluidics_v2/software/` only
when the process was started from `software/`.
[INFERENCE] Started from any other directory the append contributes a non-existent path and the imports at `software/control/fluidics.py:7-16` raise `ImportError` at module import time (basis: documented `sys.path` semantics for a relative entry, resolved against the process working directory at import; not observed on a running instrument, and no run was performed for this feature).
That is also why importing this module is a prerequisite the test suite cannot meet (§5.1).
`FLA-F-045`

The class wraps the whole stack. One object owns the microcontroller transport, the syringe pump, the
selector-valve system, the disc pump, the temperature controller, the operations object, the worker and
its thread — declared as instance slots at `software/control/fluidics.py:46-54` and populated by
`_initialize_hardware` (`software/control/fluidics.py:90-111`) and `_initialize_control_objects`
(`software/control/fluidics.py:113-123`). No other `SQUID-SIDE` module constructs a fluidics device
object directly.

### 1.1 The facade's public API

Complete with respect to the predicate and scope below, not asserted exhaustive.
[PREDICATE-COMPLETE: predicate=`grep -n '^    def ' software/control/fluidics.py` scope=`software/control/fluidics.py:21-322`]

The predicate searches the whole file while its scope is the class body, and the two coincide here: the
file declares one class [COUNT n=1 predicate=`grep -c '^class ' software/control/fluidics.py` scope=`software/control/fluidics.py`],
at `software/control/fluidics.py:21`, and the file ends at line 322, so every four-space-indented `def`
the predicate can match is a member of that class.

The predicate returns 24 method definitions in the class body
[COUNT n=24 predicate=`grep -c '^    def ' software/control/fluidics.py` scope=`software/control/fluidics.py`].
Sixteen are named without a leading underscore
[COUNT n=16 predicate=`grep -c '^    def [a-z]' software/control/fluidics.py` scope=`software/control/fluidics.py`],
three are dunders
[COUNT n=3 predicate=`grep -c '^    def __' software/control/fluidics.py` scope=`software/control/fluidics.py`],
and five are single-underscore internals
[COUNT n=5 predicate=`grep -c '^    def _[a-z]' software/control/fluidics.py` scope=`software/control/fluidics.py`]
— `_load_config`, `_initialize_hardware`, `_initialize_control_objects`, `_validate_sequences`,
`_validate_int_field` — which are not part of the surface a caller is offered.

| Method | Anchor | Purpose |
|---|---|---|
| `__init__(config_path, simulation, worker_callbacks, log_callback)` | `software/control/fluidics.py:22-65` | Reads the JSON configuration and nothing else. Sets `port_list = None` (`:38`), leaves all device slots `None` (`:46-54`), installs print-based default worker callbacks when the caller passes none (`:57-62`), stores `log_callback` verbatim including `None` (`:63`), then calls `_load_config` (`:65`). Touches no hardware |
| `initialize()` | `software/control/fluidics.py:67-70` | The hardware-open call: `_initialize_hardware()` then `_initialize_control_objects()`. This is the phase that opens serial links (`:95-108`), calls `controller.begin()` (`:110`) and clears the MCU (`:111`) |
| `get_syringe_pump_volume()` | `software/control/fluidics.py:125-127` | Intended to report the pump's loaded volume. Returns `self.syringe_pump.volume_ul` (`:127`) {SQUID-SIDE}, but the pump class sets `self.volume` and defines no `volume_ul` {BOTH} — `fv2/software/fluidics/control/syringe_pump.py:28` and `sf/software/fluidics/control/syringe_pump.py:28`, one absence token per tree: [ABSENT: predicate=`grep -n 'self\.volume_ul' software/fluidics_v2/software/fluidics/control/syringe_pump.py` scope=`fv2/software/fluidics/control/syringe_pump.py`] [ABSENT: predicate=`grep -n 'self\.volume_ul' fluidics/software/fluidics/control/syringe_pump.py` scope=`sf/software/fluidics/control/syringe_pump.py`]. The facade's own validator reads `.volume` correctly (`software/control/fluidics.py:180`), so this method raises `AttributeError` whichever tree is behind the seam. No caller exists [ABSENT: predicate=`grep -rn '\.get_syringe_pump_volume(' --include='*.py' software/` scope=`software/`] `FLA-F-046` |
| `load_sequences(sequence_path)` | `software/control/fluidics.py:129-154` | Reads the sequence CSV, coerces numeric columns, filters on the `include` column, validates, and splits the frame around the `Imaging` sentinel row into the pre-imaging and post-imaging slices |
| `_validate_sequences()` | `software/control/fluidics.py:156-184` | Underscore-prefixed, listed because it is the input-validation site the two public run paths depend on: it whitelists sequence names per application and range-checks numeric fields through `_validate_int_field` (`:186-201`) |
| `priming(ports, last_port, volume_ul, flow_rate=5000)` | `software/control/fluidics.py:203-219` | Synthesises a one-row `Priming` frame and runs it |
| `clean_up(ports, last_port, volume_ul, repeat, flow_rate=10000)` | `software/control/fluidics.py:221-236` | Synthesises a one-row `Clean Up` frame and runs it |
| `manual_flow(port, flow_rate, volume_ul)` | `software/control/fluidics.py:238-252` | Synthesises a one-row `Flow Manually` frame and runs it |
| `empty_syringe_pump()` | `software/control/fluidics.py:254-258` | Dispenses to waste. Runs to completion on the calling thread — no worker, no thread (`:256-258`) |
| `run_before_imaging()` | `software/control/fluidics.py:260-265` | Runs the pre-imaging slice. Returns immediately if the e-stop latch is set (`:262-263`); otherwise calls `self.log_callback(...)` (`:264`) then `run_sequences` |
| `run_after_imaging()` | `software/control/fluidics.py:267-272` | Runs the post-imaging slice, same latch check (`:269-270`) and same unconditional `log_callback` call (`:271`) |
| `run_sequences(sequences)` | `software/control/fluidics.py:274-278` | Constructs an `ExperimentWorker` (`:276`), wraps it in a bare `threading.Thread` (`:277`) and starts it (`:278`). Returns without waiting |
| `emergency_stop()` | `software/control/fluidics.py:280-286` | Aborts the pump if present (`:282-283`), aborts the worker if present (`:284-285`), sets the `emergency_stop_called` latch (`:286`) |
| `reset_abort()` | `software/control/fluidics.py:288-289` | Clears the **pump's** abort state. It does not clear the facade's own `emergency_stop_called` latch — `set_rounds` does that (`:310`) |
| `wait_for_completion()` | `software/control/fluidics.py:291-294` | `self.thread.join()` (`:294`), guarded on the thread existing and nothing else: no timeout argument and no abort polling inside the join `FLA-F-047` |
| `update_port(index)` | `software/control/fluidics.py:296-306` | Rewrites the `fluidic_port` column of rows whose `sequence_name` is `Flow Probe` and whose port is `<= 24` (`:303`) to `self.port_list[index]` (`:306`), and calls `self.log_callback(...)` naming the port (`:305`) |
| `set_rounds(rounds)` | `software/control/fluidics.py:308-311` | Clears the e-stop latch (`:310`) and stores the round list as `self.port_list` (`:311`). This is the write that makes `update_port` usable at all, since `port_list` is `None` from construction (`:38`) |
| `close()` | `software/control/fluidics.py:313-316` | Closes the syringe pump (`:316`). See `§1.2` for the handles it leaves open |
| `__enter__` / `__exit__` | `software/control/fluidics.py:318-319`, `software/control/fluidics.py:321-322` | A context-manager protocol whose `__exit__` calls `close()`. No `with` statement anywhere in the repository binds a `Fluidics` object [ABSENT: predicate=`grep -rn 'with .*[Ff]luidics.*:$' --include='*.py' software/` scope=`software/`] `FLA-F-048` |

Two properties of this surface matter downstream. First, the two run paths a scheduler would use —
`run_before_imaging` and `run_after_imaging` — call `self.log_callback(...)` with no `None` guard, and
so does `update_port`; that is three unguarded call sites
[COUNT n=3 predicate=`grep -c 'self\.log_callback(' software/control/fluidics.py` scope=`software/control/fluidics.py`]
against a parameter whose default is `None` (`software/control/fluidics.py:63`). §4 records the
consequence. Second, the sequence name `update_port` masks on, `Flow Probe`, occurs at exactly one
place in the repository — the mask itself — and in no sequence CSV the repository ships
[COUNT n=1 predicate=`grep -rn 'Flow Probe' --include='*.py' --include='*.csv' software/ | wc -l` scope=`software/`].
An operator-supplied CSV outside the repository is outside that predicate, so this is a statement about
the shipped data, not about every possible input. `FLA-F-049`

### 1.2 Lifecycle sites — construction, hardware open, teardown

The phases live in different modules, and the hardware-open phase is the third row below — the two
above it touch no device.

| Phase | Anchor | `Released` vs `Leaked` handles |
|---|---|---|
| Import gate | `software/control/microscope.py:63-66` | — . The class name is bound conditionally: `from control.fluidics import Fluidics` when `control._def.RUN_FLUIDICS` is set, else `Fluidics = None` (`:66`). The gate defaults to `False` (`software/control/_def.py:1262`) with `FLUIDICS_CONFIG_PATH` alongside it (`software/control/_def.py:1263`), and two shipped instrument configurations turn it on [COUNT n=2 predicate=`grep -rln 'RUN_FLUIDICS = True' software/configurations/ \| wc -l` scope=`software/configurations/`] — `software/configurations/configuration_Squid+_H117_ORCA_LDI_Fluidics.ini:4` and `software/configurations/configuration_Squid+_H117_ORCA_Andor.ini:6` |
| Construct | `software/control/microscope.py:175-177` | — . Inside `MicroscopeAddons.build_from_global_config` (`software/control/microscope.py:98`): `fluidics = None`, then under the same gate `Fluidics(config_path=..., simulation=simulated)`. **No hardware is opened here** — the constructor reads configuration only (`§1.1`). The object is handed to the `MicroscopeAddons` constructor (`software/control/microscope.py:219`) as the `fluidics` parameter (`software/control/microscope.py:234`) and stored (`software/control/microscope.py:246`) |
| Open hardware | `software/control/fluidics.py:67-70`, invoked at `software/control/widgets.py:10090` | Acquires: `FluidController` (`software/control/fluidics.py:95`), `SyringePump` (`:96-101`), optionally `TCMController` (`:103-108`), `SelectorValveSystem` (`:115`), optionally `DiscPump` (`:118`). The repository holds two textual invocations [COUNT n=2 predicate=`grep -rn 'fluidics\.initialize()' --include='*.py' software/ \| wc -l` scope=`software/`] — the live one above, and the commented-out one at `software/control/widgets.py:9869` — so one live invocation remains, and it is a Qt button handler. `MicroscopeAddons.prepare_for_use` (`software/control/microscope.py:251-283`), which is where the other addons are brought up, has no fluidics branch; `software/control/microscope.py` never invokes a method on the facade at all [ABSENT: predicate=`grep -n 'self\.fluidics\.' software/control/microscope.py` scope=`software/control/microscope.py`] `FLA-F-050` |
| Teardown | `software/control/gui_hcs.py:2949-2957`, calling `software/control/fluidics.py:313-316` | **Released:** the syringe-pump handle (`software/control/fluidics.py:316`, `close(True)`). **Leaked:** the `FluidController` transport acquired at `software/control/fluidics.py:95`, the `TCMController` at `:103-108`, and the `DiscPump` at `:118` — `close()` names none of them [ABSENT: predicate=`grep -n 'controller\.close\|temperature_controller\.close\|disc_pump\.close' software/control/fluidics.py` scope=`software/control/fluidics.py`]. The `SelectorValveSystem` (`:115`) holds no link of its own; it drives the leaked `FluidController` `FLA-F-051` |

Two further lifecycle properties. The teardown call is itself gated on `RUN_FLUIDICS`
(`software/control/gui_hcs.py:2950`) and wrapped so a raising `close()` is logged rather than fatal
during a restart (`software/control/gui_hcs.py:2953-2957`). And there is no teardown path outside the
Qt window: the count of `fluidics.close()` call sites in the repository is one
[COUNT n=1 predicate=`grep -rn 'fluidics\.close()' --include='*.py' software/ | wc -l` scope=`software/`],
which — with the unused context manager of `§1.1` — means a process that constructs the facade without
building the GUI window releases nothing at exit.

_Provenance: `recon-fluidics.md` §3; `recon-fluidics-v2.md` §8; the parent repository at the revision of `map-00 §2.1`._

## 2. Acquisition-loop coupling

**Target scope: SQUID-SIDE.**

The facade is driven from the multipoint worker's outer time-point loop. The worker takes its
references at construction — `self.fluidics = scope.addons.fluidics`
(`software/control/core/multi_point_worker.py:109`) and
`self.use_fluidics = acquisition_parameters.use_fluidics`
(`software/control/core/multi_point_worker.py:110`) — so the object arrives through the addon
container of `§1.2` and the flag arrives through the acquisition-parameter dataclass
(`software/control/core/multi_point_utils.py:56`), which the controller populates at
`software/control/core/multi_point_controller.py:1008` from the sticky field of
`software/control/core/multi_point_controller.py:228`.

### 2.1 Ordering within a time point, and the round-to-time-point relation

The ordering below is the body of `while self.time_point < self.Nt`
(`software/control/core/multi_point_worker.py:489`). Steps 3–5 and 7–8 are the fluidics steps; the
others are given because they are what the fluidics steps are ordered against.

1. Abort check — `software/control/core/multi_point_worker.py:491-493`. A user abort breaks out of the
   loop before any fluidics call for this time point.
2. Laser-engine readiness gate — `software/control/core/multi_point_worker.py:498-501`, with its own
   abort re-check. Fluidics is entered after the laser engine is ready, not before.
3. Fluidics gate — `software/control/core/multi_point_worker.py:503`: `if self.fluidics and
   self.use_fluidics:`. Both an object and a flag are required, and the flag is the sticky one of §4.
4. `update_port(self.time_point)` — `software/control/core/multi_point_worker.py:504`. The loop index
   is passed straight through as the port-list index.
5. `run_before_imaging()` then `wait_for_completion()` —
   `software/control/core/multi_point_worker.py:506-507`. The first returns as soon as the worker
   thread starts (`software/control/fluidics.py:274-278`); the second blocks on
   `thread.join()` (`software/control/fluidics.py:294`). Imaging therefore never overlaps reagent
   delivery.
6. Abort re-check — `software/control/core/multi_point_worker.py:509-511`. The abort flag is polled
   only after the join returns, so an abort raised during a long incubation is not acted on until the
   sequence finishes.
7. Imaging — `software/control/core/multi_point_worker.py:513-514`,
   `run_single_time_point()` under a timer.
8. `run_after_imaging()` then `wait_for_completion()` —
   `software/control/core/multi_point_worker.py:516-519`, under a second evaluation of the same gate.
9. `self.time_point = self.time_point + 1` — `software/control/core/multi_point_worker.py:521`.
10. Interval handling — `software/control/core/multi_point_worker.py:522-533`. With `dt == 0` the loop
    continues immediately; otherwise a `while` loop **advances `time_point` without executing it** for
    every whole `dt` already elapsed (`software/control/core/multi_point_worker.py:527-529`), then
    breaks if `Nt` is reached (`software/control/core/multi_point_worker.py:532-533`).

**The round-to-time-point relation.** One fluidics round is one acquisition time point, and the port
for a round is `port_list[time_point]`: step 4 passes `self.time_point` into `update_port`, which
indexes `self.port_list[index]` (`software/control/fluidics.py:306`). There is no second index, no
round counter of the facade's own, and no bounds check on either side —
the facade compares `index` against neither `len(self.port_list)` nor any bound
[ABSENT: predicate=`grep -n 'len(self.port_list)\|IndexError' software/control/fluidics.py` scope=`software/control/fluidics.py`].
The relation is therefore an identity that holds only while `Nt` and the round list agree, and step 10
is a path that breaks the identity without touching either (§4).

**How the round list is produced and parsed.** The chain is entirely inside the fluidics multipoint
widget:

- The operator types into a free-text `Fluidics Rounds` field —
  `software/control/widgets.py:9525-9527`, in `MultiPointWithFluidicsWidget`
  (`software/control/widgets.py:9386`).
- `toggle_acquisition` parses it on both press and release —
  `software/control/widgets.py:9598-9599` calls `get_rounds()`.
- `get_rounds` (`software/control/widgets.py:9872-9916`) accepts comma-separated integers and
  hyphenated ranges, rejecting anything outside 1–24 at `software/control/widgets.py:9896` (range
  form) and `software/control/widgets.py:9904` (single form), and records the length as `self.nRound`
  (`software/control/widgets.py:9908`). Its docstring promises a list "sorted without duplicates"
  (`software/control/widgets.py:9880-9881`) and the body performs neither operation: values are
  appended and extended in input order (`software/control/widgets.py:9900`,
  `software/control/widgets.py:9906`) with no `sorted` and no `set`
  [ABSENT: predicate=`grep -n 'sorted(rounds)\|set(rounds)' software/control/widgets.py` scope=`software/control/widgets.py`].
  A repeated round is accepted and re-imaged. `FLA-F-052`
- The parsed list is pushed into two places in adjacent statements —
  `self.multipointController.set_Nt(len(rounds))` (`software/control/widgets.py:9656`) and
  `self.multipointController.fluidics.set_rounds(rounds)` (`software/control/widgets.py:9657`). This
  adjacency is the whole mechanism keeping `Nt` equal to the port-list length; the pair is not
  revalidated afterwards, and no consistency check between them exists in the controller, in the
  worker, or in the facade — one token per file, each independently re-runnable:
  [ABSENT: predicate=`grep -n 'len(self.port_list)\|len(port_list)' software/control/core/multi_point_controller.py` scope=`software/control/core/multi_point_controller.py`]
  [ABSENT: predicate=`grep -n 'len(self.port_list)\|len(port_list)' software/control/core/multi_point_worker.py` scope=`software/control/core/multi_point_worker.py`]
  [ABSENT: predicate=`grep -n 'len(self.port_list)\|len(port_list)' software/control/fluidics.py` scope=`software/control/fluidics.py`].
  The second call also reaches through the controller to the facade rather than going through a
  controller setter.
- `set_rounds` stores the list as `port_list` and clears the e-stop latch
  (`software/control/fluidics.py:308-311`).

The widget also drives progress display from the same count —
`Nt = self.nRound` (`software/control/widgets.py:9750`) and a `Round n/N` label
(`software/control/widgets.py:9779-9780`) — so an operator sees round numbering derived from the
parsed field rather than from what the worker actually executed.

_Provenance: `recon-fluidics.md` §3; `recon-fluidics-v2.md` §8; the parent repository at the revision of `map-00 §2.1`._

## 3. GUI wiring — operator actions, signals, and instantiation gating

**Target scope: SQUID-SIDE.**

Complete with respect to the predicate and scope below, not asserted exhaustive.
[PREDICATE-COMPLETE: predicate=`grep -n 'fluidics\.[a-z_]*(' software/control/widgets.py` scope=`software/control/widgets.py`]

The predicate returns 11 widget-side calls into the facade
[COUNT n=11 predicate=`grep -c 'fluidics\.[a-z_]*(' software/control/widgets.py` scope=`software/control/widgets.py`],
of which one is commented out, leaving ten live. They are distributed across two widget classes:
`MultiPointWithFluidicsWidget` (`software/control/widgets.py:9386`), which owns the acquisition, and
`FluidicsWidget` (`software/control/widgets.py:9920`), which owns manual fluidics operation. Anchors
into `software/control/widgets.py` are four- and five-digit line numbers in a 17,156-line file
[COUNT n=17156 predicate=`wc -l software/control/widgets.py` scope=`software/control/widgets.py`];
each was resolved by reading the cited line, not by arithmetic.

| Operator action | Widget anchor | Facade method + anchor | Gating note |
|---|---|---|---|
| Press **Initialize** | `software/control/widgets.py:10074` → handler `software/control/widgets.py:10087-10094` | `initialize()` — `software/control/fluidics.py:67-70`, called at `software/control/widgets.py:10090` | The one hardware-open path (§1.2). Disables its own button afterwards (`software/control/widgets.py:10091`) and emits `fluidics_initialized_signal` (`software/control/widgets.py:10094`) |
| Press **Load Sequences** | `software/control/widgets.py:10075` → handler `software/control/widgets.py:10115-10133` | `load_sequences(path)` — `software/control/fluidics.py:129-154`, called at `software/control/widgets.py:10124` | File-dialog driven. This is the path by which the sequence CSV enters the system; no configuration key supplies one — the `FLUIDICS_SEQUENCE_PATH` key an instrument configuration declares is read by no Python [ABSENT: predicate=`grep -rn 'FLUIDICS_SEQUENCE_PATH' --include='*.py' software/` scope=`software/`] |
| Press **Start** (Prime Ports) | `software/control/widgets.py:10076` → handler `software/control/widgets.py:10136-10148` | `priming(...)` — `software/control/fluidics.py:203-219`, called at `software/control/widgets.py:10146` | Swaps to manual callbacks first (`software/control/widgets.py:10137`) and swaps back at `software/control/widgets.py:10148` — immediately after `priming` has spawned its thread, not on its completion, so the restored set is in force while the manual operation is still running |
| Press **Start** (Clean Up) | `software/control/widgets.py:10077` → handler `software/control/widgets.py:10150-10163` | `clean_up(...)` — `software/control/fluidics.py:221-236`, called at `software/control/widgets.py:10161` | Same swap pattern (`software/control/widgets.py:10151`, `software/control/widgets.py:10163`) |
| Press **Manual Flow** | `software/control/widgets.py:10079` → handler `software/control/widgets.py:10165-10177` | `manual_flow(...)` — `software/control/fluidics.py:238-252`, called at `software/control/widgets.py:10175` | Wired and shown for MERFISH configurations; hidden when the configuration's `application` is `Open Chamber` (`software/control/widgets.py:10004`, `software/control/widgets.py:10012-10013`). Same swap pattern (`software/control/widgets.py:10166`, `software/control/widgets.py:10177`) |
| Press **Empty Syringe To Waste** | `software/control/widgets.py:10080` → handler `software/control/widgets.py:10179-10182` | `empty_syringe_pump()` — `software/control/fluidics.py:254-258`, called at `software/control/widgets.py:10182` | Blocks the Qt thread: the facade method runs the pump synchronously rather than on a worker (`§1.1`) |
| Press **Emergency Stop** | `software/control/widgets.py:10081` → handler `software/control/widgets.py:10186-10187` | `emergency_stop()` — `software/control/fluidics.py:280-286`, called at `software/control/widgets.py:10187` | Ungated by acquisition state |
| Press **Save Log** | `software/control/widgets.py:10082` → handler `software/control/widgets.py:10278` | — (no facade method; writes the widget's own text buffer) | The operator-visible fluidics log is this widget's buffer, fed by `log_callback` (`software/control/widgets.py:9931`) and by `update_progress` (`software/control/widgets.py:10234-10236`) |
| Press **Start Acquisition** | `software/control/widgets.py:9580` → handler `software/control/widgets.py:9598` | `set_rounds(rounds)` — `software/control/fluidics.py:308-311`, called at `software/control/widgets.py:9657`; the run itself proceeds through `run_acquisition()` (`software/control/widgets.py:9667`) into the loop of §2.1 | Also the site that sets `use_fluidics` true (`software/control/widgets.py:9654`) and `Nt` (`software/control/widgets.py:9656`). Refuses to start on an empty round list (`software/control/widgets.py:9616-9617`) |
| Press **Stop Acquisition** | same button, release branch `software/control/widgets.py:9668-9671` | `emergency_stop()` — `software/control/fluidics.py:280-286`, called at `software/control/widgets.py:9671` | Guarded on the controller holding a facade object (`software/control/widgets.py:9670`). This is the one acquisition-side path that stops fluidics; the error-driven abort path does not (§4) |
| — (dead) | `software/control/widgets.py:9867-9870` | `initialize()` — commented out at `software/control/widgets.py:9869` | `init_fluidics` is the slot the initialised-signal is wired to, and its body enables the Start button (`software/control/widgets.py:9870`) without initialising anything `FLA-F-053` |

**Signal wiring.** Three connections in `software/control/gui_hcs.py:1483-1488` join the two widgets:
acquisition-start to `toggleAcquisitionStart` (`software/control/gui_hcs.py:1483`), acquisition-start
to `fluidicsWidget.set_acquisition_running` (`software/control/gui_hcs.py:1484-1485`, whose handler is
`software/control/widgets.py:10263`), and `fluidics_initialized_signal` to
`multiPointWithFluidicsWidget.init_fluidics` (`software/control/gui_hcs.py:1487`) — the dead slot
above. The window also holds the facade itself (`software/control/gui_hcs.py:636`) and slots for both
widgets (`software/control/gui_hcs.py:726`, `software/control/gui_hcs.py:730`).

**The gating inconsistency.** The whole block above sits behind `RUN_FLUIDICS` at three places —
widget construction (`software/control/gui_hcs.py:1024-1025`), the image-display tab
(`software/control/gui_hcs.py:1269-1270`) and the record tab
(`software/control/gui_hcs.py:1279-1280`) — but `MultiPointWithFluidicsWidget` is constructed
**unconditionally** at `software/control/gui_hcs.py:1075-1082`, outside any `RUN_FLUIDICS` test. On an
instrument with the gate off, the acquisition-side fluidics widget object exists and is merely never
added to a tab, while the manual-control widget does not exist at all. The signal wiring at
`software/control/gui_hcs.py:1483-1488` is itself inside the gated branch, so the constructed-but-not
-wired widget is what the process carries.
`FLA-F-054`

**Hardcoded ranges in the widget.** The reagent-port surface is bounded by literals rather than by the
configuration the facade already loaded: the fill-tubing combos are pre-selected to index `25 - 1`
(`software/control/widgets.py:9967`, `software/control/widgets.py:9986`) and `get_port_list` rejects
anything outside 1–28 (`software/control/widgets.py:10213`,
`software/control/widgets.py:10221`) — while the same method's empty-input branch derives its default
from `len(self.fluidics.available_port_names)` (`software/control/widgets.py:10203`), so the two
branches of one parser disagree about where the port range comes from. Independently,
`get_rounds` bounds rounds at 1–24 (§2.1), a third literal.
`FLA-F-055`

_Provenance: `recon-fluidics.md` §3; `recon-fluidics-v2.md` §8; the parent repository at the revision of `map-00 §2.1`._

## 4. State that persists across acquisitions

**Target scope: SQUID-SIDE.**

This section records the cross-boundary state items encountered while mapping the seam. It makes no
population claim and carries no completeness qualifier: the population is what was found, not a
searched-out set, and a further item may exist.

The shape shared by the first two rows is worth naming before the table. The multipoint controller is
a long-lived object holding acquisition settings as mutable attributes
(`software/control/core/multi_point_controller.py:205-232`), and each widget that starts an acquisition
writes the settings it cares about immediately before starting. A setting one widget writes and
another never writes therefore survives from the first widget's run into the second's. The controller
itself documents the pattern and the risk in a comment about a different sticky field, naming the
fluidics widget and the TCP control server as the entry points that would inherit it
(`software/control/core/multi_point_controller.py:689-693`) — but the mitigation there is applied to
the laser-AF offsets, not to the two fields below.

| State | Mechanism | Clearing paths + anchors | Non-clearing paths + anchors | Consequence |
|---|---|---|---|---|
| `MultiPointController.use_fluidics` | Boolean attribute, initialised `False` at construction (`software/control/core/multi_point_controller.py:228`), written through `set_use_fluidics` (`software/control/core/multi_point_controller.py:434-435`), copied into the run's parameters at `software/control/core/multi_point_controller.py:1008` and read by the worker gate at `software/control/core/multi_point_worker.py:503`. `MultiPointWithFluidicsWidget` sets it true at `software/control/widgets.py:9654` and no fluidics path sets it false | Four non-fluidics widgets defensively set it false as they start [COUNT n=4 predicate=`grep -c 'set_use_fluidics(False)' software/control/widgets.py` scope=`software/control/widgets.py`] — `software/control/widgets.py:6507`, `software/control/widgets.py:6953`, `software/control/widgets.py:8877`, `software/control/widgets.py:9042`. The comment on the setting line itself records that this is expected ("may be set to False from other widgets", `software/control/widgets.py:9654`) | `MultiPointWithFluidicsWidget.acquisition_is_finished` (`software/control/widgets.py:9713-9725`) re-enables the UI and clears `is_current_acquisition_widget` without touching the flag. `software/control/microscope_control_server.py:674` (`_cmd_run_acquisition`) and `software/control/microscope_control_server.py:1126` (`_cmd_run_acquisition_from_yaml`) never write it [ABSENT: predicate=`grep -n 'set_use_fluidics' software/control/microscope_control_server.py` scope=`software/control/microscope_control_server.py`] | [INFERENCE] A remotely started acquisition following a GUI fluidics run executes fluidics rounds it did not request, against the previous run's `port_list`; and where its `Nt` exceeds that list's length, `update_port` raises `IndexError` on the worker thread at `software/control/fluidics.py:306` (basis: the flag is never reset between the two runs, the gate at `software/control/core/multi_point_worker.py:503` reads only the flag and the object, and `update_port` indexes `port_list` with no bounds check — see §2.1) `FLA-F-056` |
| `MultiPointController.deltat` | Float attribute, initialised `0` (`software/control/core/multi_point_controller.py:212`), written through `set_deltat` (`software/control/core/multi_point_controller.py:403-404`), copied to the parameters at `software/control/core/multi_point_controller.py:1000` and read by the worker as `self.dt` (`software/control/core/multi_point_worker.py:121`) | Two non-fluidics widgets write it from their own interval field on start (`software/control/widgets.py:6501`, `software/control/widgets.py:8871`) and two set it to `0` (`software/control/widgets.py:6948`, `software/control/widgets.py:9037`) | `MultiPointWithFluidicsWidget` never writes it. The file holds four calls to the setter [COUNT n=4 predicate=`grep -c 'multipointController.set_deltat(' software/control/widgets.py` scope=`software/control/widgets.py`] — `software/control/widgets.py:6501`, `software/control/widgets.py:6948`, `software/control/widgets.py:8871`, `software/control/widgets.py:9037` — and none falls inside the widget class body, which spans `software/control/widgets.py:9386-9918` | [INFERENCE] A fluidics acquisition inherits whatever interval the last non-fluidics run left, and a non-zero inherited `dt` lets the skip loop at `software/control/core/multi_point_worker.py:527-529` advance `time_point` past rounds that are never executed — shifting each remaining round onto the wrong reagent port, since the port is `port_list[time_point]` (basis: the widget writes no interval, the skip loop increments `time_point` without entering the fluidics gate at `software/control/core/multi_point_worker.py:503`, and §2.1's port relation is indexed by that variable) `FLA-F-057` |
| `Fluidics.port_list` | Instance attribute, `None` from construction (`software/control/fluidics.py:38`), written by `set_rounds` (`software/control/fluidics.py:311`) | `set_rounds` overwrites it on each GUI start (`software/control/widgets.py:9657`) | Nothing resets it to `None` at the end of a run: the file holds one such assignment [COUNT n=1 predicate=`grep -c 'port_list = None' software/control/fluidics.py` scope=`software/control/fluidics.py`] and it is the constructor's, at `software/control/fluidics.py:38`. The facade outlives the acquisition because it is owned by the addon container (`software/control/microscope.py:246`) | [INFERENCE] The stale list is what the sticky flag above runs against — the two defects compose rather than being alternatives, since neither the flag nor the list is cleared by any run-completion path (basis: no clearing site in either the widget finish handler at `software/control/widgets.py:9713-9725` or the facade) |
| `Fluidics.emergency_stop_called` | Latch set by `emergency_stop` (`software/control/fluidics.py:286`) and read as an early return by both run paths (`software/control/fluidics.py:262`, `software/control/fluidics.py:269`) | `set_rounds` clears it at the start of each GUI acquisition (`software/control/fluidics.py:310`) | `reset_abort` (`software/control/fluidics.py:288-289`) clears the **pump's** abort state and not this latch, and the widget's `on_finish` calls exactly that method (`software/control/widgets.py:10245`) | [INFERENCE] After an emergency stop, the manual buttons re-enable and the pump is reset, while both acquisition run paths remain silent no-ops until an acquisition start calls `set_rounds` — a stop is therefore fully cleared by starting a new acquisition and by nothing shorter (basis: the two early returns read the latch, and the file's five references to it [COUNT n=5 predicate=`grep -c 'emergency_stop_called' software/control/fluidics.py` scope=`software/control/fluidics.py`] are the constructor's initialiser at `software/control/fluidics.py:54`, the two reads, the `True` write at `software/control/fluidics.py:286` and the `False` write at `software/control/fluidics.py:310`) |
| Fluidics error state, relative to imaging | The worker callback map installed by `FluidicsWidget.set_sequence_callbacks` (`software/control/widgets.py:10096-10103`) binds `on_error` to the same handler as `on_finished` — `self.on_finish` (`software/control/widgets.py:10098-10099`) | `on_finish` (`software/control/widgets.py:10238-10245`) logs a status line and re-enables the controls | The imaging side's internal-error abort, `_abort_due_to_error` (`software/control/core/multi_point_worker.py:432-440`), sets an error cause and requests abort without calling into fluidics, across eight call sites [COUNT n=8 predicate=`grep -c '_abort_due_to_error()' software/control/core/multi_point_worker.py` scope=`software/control/core/multi_point_worker.py`], and reaches no facade method [ABSENT: predicate=`grep -n 'emergency_stop' software/control/core/multi_point_worker.py` scope=`software/control/core/multi_point_worker.py`] | [INFERENCE] The interlock is one-directional and open at both ends: a failing fluidics sequence is reported as a completed one and imaging proceeds to the next step on schedule, while an imaging error aborts the run leaving pump and valves in whatever state the sequence reached (basis: `on_error` and `on_finished` resolve to one handler that only logs and re-enables, and the abort path holds no fluidics call) `FLA-F-058` |
| `Fluidics.log_callback` | Constructor parameter stored verbatim, default `None` (`software/control/fluidics.py:63`), invoked with no guard at three sites (`software/control/fluidics.py:264`, `software/control/fluidics.py:271`, `software/control/fluidics.py:305`) | The Qt widget assigns it a bound signal emitter in its constructor (`software/control/widgets.py:9931`) | The parent repository holds two assignments to the name [COUNT n=2 predicate=`grep -rn 'log_callback =' --include='*.py' software/control \| wc -l` scope=`software/control/`] — the constructor's own store (`software/control/fluidics.py:63`) and the widget's (`software/control/widgets.py:9931`) — so the widget is the one site that supplies a callable. Construction at `software/control/microscope.py:177` passes `config_path` and `simulation` and neither callback argument | [INFERENCE] A driver that constructs the facade without building `FluidicsWidget` raises `TypeError: 'NoneType' object is not callable` at the first `run_before_imaging` of the first time point (basis: the default is `None`, the call sites carry no guard, and the one assigning site is a Qt widget constructor) `FLA-F-059` |
| Run parameters recorded to `acquisition.yaml` | The controller writes one fluidics key: `yaml_dict["fluidics"] = {"enabled": params.use_fluidics}` (`software/control/core/multi_point_controller.py:150-152`) | — | The round list, the port mapping and the sequence-file path are not written [ABSENT: predicate=`grep -n 'port_list\|rounds\|sequence_path' software/control/core/multi_point_controller.py` scope=`software/control/core/multi_point_controller.py`], and the sequence file's identity exists nowhere outside the file dialog that loaded it (`software/control/widgets.py:10115-10124`) | [INFERENCE] A completed fluidics run is not reproducible from its own metadata: the record distinguishes "fluidics ran" from "fluidics did not run" and preserves nothing about which reagents reached the sample in which order (basis: one boolean is persisted, and the three parameters that determine the chemistry are held only in widget state) `FLA-F-060` |
| The `fluidics=` argument to `QtMultiPointController` | `software/control/gui_hcs.py:892` passes `fluidics=self.fluidics`; the parameter is declared at `software/control/gui_hcs.py:242` | — | The constructor's delegation to `MultiPointController.__init__` (`software/control/gui_hcs.py:245-270`) omits the argument, and the forward that would carry it appears nowhere [ABSENT: predicate=`grep -n 'fluidics=fluidics' software/control/gui_hcs.py` scope=`software/control/gui_hcs.py`]. The base controller instead reads the facade from the addon container (`software/control/core/multi_point_controller.py:190`) | [INFERENCE] The argument is inert: it is accepted and discarded, and the object the controller uses is the addon one regardless of what a caller passes — so a caller that passed a different facade would be silently ignored rather than refused (basis: the parameter is bound and never read, and the base constructor sources the facade itself) `FLA-F-061` |

_Provenance: `recon-fluidics.md` §3; `recon-fluidics-v2.md` §8; the parent repository at the revision of `map-00 §2.1`._

## 5. Reach of other modules

**Target scope: SQUID-SIDE.**

### 5.1 Driver reach — control and disable, answered separately

The two questions are kept in separate columns because they have different answers for the same
module: a driver that cannot switch fluidics on may still cause it to run, by inheriting the sticky
flag of §4. `Can control fluidics?` asks whether the module can cause or direct fluidics activity by
its own action — reaching a facade method, or writing the gate. `Can disable fluidics?` asks whether
the module can prevent fluidics activity that would otherwise occur.

Two tokens carry this section's population, because it has two provenances: the four candidate drivers
are fixed by a requirement, while "any scheduler component" is an open claim that only a search can
bound. Their union is the row set below.
[PREDICATE-COMPLETE: predicate=`enum:the four candidate drivers named at .specs/features/fluidics-logging-architecture/requirements.md:650-651 — the MCP server, the TCP control server, the workflow runner, and any scheduler component` scope=`the candidate drivers of the instrument`]
[PREDICATE-COMPLETE: predicate=`grep -rli fluidic --include='*.py' software/ | grep -v software/fluidics_v2/` scope=`software/`]

The command predicate's search root is `software/` and its second stage drops the modules under
`software/fluidics_v2/`, so the population it returns is the parent repository's. Before that filter it
returns 20 matching modules
[COUNT n=20 predicate=`grep -rli fluidic --include='*.py' software/ | wc -l` scope=`software/`],
of which 6 lie under `software/fluidics_v2/` {PINNED}
[COUNT n=6 predicate=`grep -rli fluidic --include='*.py' software/ | grep -c software/fluidics_v2/` scope=`software/`]
and are outside this artifact's subject, leaving 14 that mention fluidics at all {SQUID-SIDE}
[COUNT n=14 predicate=`grep -rli fluidic --include='*.py' software/ | grep -vc software/fluidics_v2/` scope=`software/`],
and 13 of the 14 appear in a row below, either named in the `Module` column or cited in an `Evidence`
cell. The one that does not is `software/control/fluidics.py` itself, which is the subject of this
artifact rather than a driver of it.

| Module | Can control fluidics? | Can disable fluidics? | Evidence |
|---|---|---|---|
| `software/mcp_microscope_server.py` | `No` | `No` | The module holds no fluidics reference of any kind, across 191 lines [ABSENT: predicate=`grep -in fluidic software/mcp_microscope_server.py` scope=`software/mcp_microscope_server.py`]. It can neither start a round nor suppress one |
| `software/control/microscope_control_server.py` (TCP control server) | `No` | `No` | Likewise no fluidics reference [ABSENT: predicate=`grep -in fluidic software/control/microscope_control_server.py` scope=`software/control/microscope_control_server.py`]. Its two acquisition commands, `_cmd_run_acquisition` (`software/control/microscope_control_server.py:674`) and `_cmd_run_acquisition_from_yaml` (`software/control/microscope_control_server.py:1126`), write neither the gate nor the round list [ABSENT: predicate=`grep -n 'set_use_fluidics\|set_rounds' software/control/microscope_control_server.py` scope=`software/control/microscope_control_server.py`]. Both answers are `No` for the same reason, and the `No` in the second column is the consequential one: a run started here inherits the sticky flag of §4 and may execute rounds the caller cannot switch off |
| `software/control/workflow_runner.py` | `No` | `No` | Does not import or reference the facade; its single fluidics mention is a docstring example for a conda-environment name (`software/control/workflow_runner.py:39`), echoed in placeholder text at `software/control/widgets_workflow.py:81` and `software/control/widgets_workflow.py:116`. It launches external processes and holds no reference to the microscope or the multipoint controller [ABSENT: predicate=`grep -n 'microscope\|multipointController\|acquisition_in_progress' software/control/workflow_runner.py` scope=`software/control/workflow_runner.py`] |
| Any scheduler component | `No` | `No` | No scheduler class exists in the repository [ABSENT: predicate=`grep -rn 'class .*Scheduler' --include='*.py' software/` scope=`software/`]; §5.2 gives the per-component determination for the components sibling specifications and root notes name |
| `software/control/widgets.py` (Qt widgets) | `Yes` | `Yes` | Ten live calls into the facade (§3), including the one `initialize()` invocation (`software/control/widgets.py:10090`), `set_rounds` (`software/control/widgets.py:9657`) and `set_use_fluidics(True)` (`software/control/widgets.py:9654`). Four non-fluidics widgets can disable it (`software/control/widgets.py:6507`, `software/control/widgets.py:6953`, `software/control/widgets.py:8877`, `software/control/widgets.py:9042`) |
| `software/control/core/multi_point_worker.py` | `Yes` | `No` | Executes the rounds — `update_port`, `run_before_imaging`, `run_after_imaging` and two joins at `software/control/core/multi_point_worker.py:504-519`. It cannot disable: it reads the gate (`software/control/core/multi_point_worker.py:110`) and never writes it, and its error-abort path reaches no facade method (§4) |
| `software/control/core/multi_point_controller.py` | `Yes` | `Yes` | Owns the gate: `set_use_fluidics` (`software/control/core/multi_point_controller.py:434-435`) and the facade reference (`software/control/core/multi_point_controller.py:190`). It is a library object rather than a driver: its writes arrive from the rows above |
| `software/control/_def.py` | `No` | `Yes` | `software/control/_def.py:1262` declares the gate and defaults it off, which disables fluidics before the facade is imported at all (`software/control/microscope.py:63-66`) — a deployment-time disable rather than a runtime one, and the one disable a non-GUI deployment has |
| `software/control/microscope.py`, `software/control/gui_hcs.py`, `software/control/core/multi_point_utils.py` | `No` | `No` | Construction, teardown and parameter plumbing (§1.2, §2): `software/control/microscope.py:175-177`, `software/control/gui_hcs.py:2949-2957`, `software/control/core/multi_point_utils.py:56`. They read the gate and never write it |
| `software/tests/control/test_MultiPointController.py`, `software/tests/control/test_per_region_laser_af_offset.py`, `software/tests/control/test_workflow_runner.py`, `software/tests/files/test_workflow_script.py` | `No` | `No` | The remaining four modules the predicate returns are tests, and none exercises the facade: their fluidics references are `use_fluidics=False` filler (`software/tests/control/test_MultiPointController.py:373`, `software/tests/control/test_MultiPointController.py:406`, `software/tests/control/test_per_region_laser_af_offset.py:41`) and a script-path string in a workflow-runner test (`software/tests/control/test_workflow_runner.py:272`). No test imports the facade [ABSENT: predicate=`grep -rn 'control.fluidics\|import fluidics' software/tests/` scope=`software/tests/`] and the GUI test stubs provide no fluidics stub [ABSENT: predicate=`grep -in fluidic software/tests/control/gui_test_stubs.py` scope=`software/tests/control/gui_test_stubs.py`], which — with the import seam of §1 — is why the module is not exercisable as written `FLA-F-062` |

**The determination the first four rows add up to.** Fluidics is a GUI-attached subsystem: it is
neither remotely controllable nor remotely disableable, and the asymmetry is the hazard — a remote
caller has no way to switch fluidics on, no way to switch it off, and no way to observe that it is on,
while the sticky flag of §4 can make its acquisition drive reagent hardware.
`FLA-F-063`

### 5.2 Existence of the scheduler components named by siblings and root notes

Complete with respect to the enumeration and scope below, not asserted exhaustive.
[PREDICATE-COMPLETE: predicate=`enum:the scheduler-facing components named by .specs/features/scheduler-instrument-api/requirements.md:15-205 and by the four layers of Full Scheduling Stack.md:7, :82, :143, :212` scope=`scheduler-related components named by a sibling specification or a root-level note`]

Sibling requirements are cited by identifier plus path and line, per `map-00 §1.7`; no requirement
text is reproduced.

| Component named by | Exists as code? | Anchor or `[ABSENT …]` |
|---|---|---|
| `SIA-CONN` — transport endpoint (`.specs/features/scheduler-instrument-api/requirements.md:15`) | `Yes` | `software/control/microscope_control_server.py:404` (`_cmd_ping`) and the command surface around it |
| `SIA-LIFE-001` — lifecycle entry point (`.specs/features/scheduler-instrument-api/requirements.md:28`) | `No` | No lifecycle command handler exists [ABSENT: predicate=`grep -rn 'def _cmd_initialize\|def _cmd_reset' --include='*.py' software/` scope=`software/`] |
| `SIA-METH-001`…`003` — method registry (`.specs/features/scheduler-instrument-api/requirements.md:55`, `:60`, `:64`) | `No` | No method-registry command exists [ABSENT: predicate=`grep -rn 'def _cmd_run_method\|method_registry' --include='*.py' software/` scope=`software/`] |
| `SIA-ACQ-002` — YAML-driven acquisition (`.specs/features/scheduler-instrument-api/requirements.md:80`) | `Yes` | `software/control/microscope_control_server.py:1126` (`_cmd_run_acquisition_from_yaml`) |
| `SIA-LAB` — labware-format query (`.specs/features/scheduler-instrument-api/requirements.md:132`) | `No` | The backing data file exists — `software/objective_and_sample_formats/sample_formats.csv` — but the component the sibling names is the query, and no command exposes it [ABSENT: predicate=`grep -rn 'def _cmd_get_labware_formats' --include='*.py' software/` scope=`software/`] |
| The GUI entry point the sibling spec names (`main_hcs.py`) | `Yes` | `software/main_hcs.py:19-20`, where it imports the Qt window and the gate flags; 457 lines [COUNT n=457 predicate=`wc -l software/main_hcs.py` scope=`software/main_hcs.py`] |
| The batch entry point the sibling spec names (`run_acquisition.py`) | `Yes` | `software/scripts/run_acquisition.py:22` (`SequenceType`) — the file sits under `software/scripts/`, not at the repository root the sibling spec's bare filename implies |
| `research/Full Scheduling Stack.md:7` — Layer 0, `WorkflowRunner` | `Yes` | `software/control/workflow_runner.py:98` (`class Workflow`) and the runner around it; it does not reach fluidics (§5.1) |
| `research/Full Scheduling Stack.md:82` — Layer 1, `MultiPointWorker` | `Yes` | `software/control/core/multi_point_worker.py:489` — the loop of §2.1 is this layer |
| `research/Full Scheduling Stack.md:143` — Layer 2, per-FOV acquisition loop | `Yes` | `software/control/core/multi_point_worker.py:514` (`run_single_time_point`) and below |
| `research/Full Scheduling Stack.md:212` — Layer 3, per-image hardware orchestration | `Yes` | Reached from the same worker and below the fluidics interlock: the worker's 11 fluidics references [COUNT n=11 predicate=`grep -c fluidic software/control/core/multi_point_worker.py` scope=`software/control/core/multi_point_worker.py`] lie between `software/control/core/multi_point_worker.py:109` and `software/control/core/multi_point_worker.py:519`, so none is inside the per-image path |
| A scheduler process or class of its own, in either source | `No` | [ABSENT: predicate=`grep -rn 'class .*Scheduler' --include='*.py' software/` scope=`software/`] |

The pattern: the layers the root note describes exist because the note documents code that is there,
while the commands the sibling specification requires are the ones that do not yet exist. Neither the
existing layers nor the missing commands give fluidics a remote surface —
`research/Full Scheduling Stack.md:3` characterises Layer 1's fluidics behaviour as sequential and joined,
which is what §2.1 anchors, and no layer writes the gate.

### 5.3 Concurrent drivers, and whether any cross-check prevents them

**Target scope: SQUID-SIDE.**

Two independent paths can operate fluidics hardware in one instrument session. The in-process path is
the facade of §1, driven from the Qt widgets and the multipoint worker. The out-of-process path is
`software/control/workflow_runner.py`, which launches an operator-named external script per cycle —
optionally in a named conda environment whose documented example is `"fluidics_env"`
(`software/control/workflow_runner.py:39`), with the same string offered as widget placeholder text
(`software/control/widgets_workflow.py:116`).

**No cross-check prevents the two from running simultaneously.** The workflow runner holds no
reference to the microscope, the multipoint controller or the facade, and no interlock or
acquisition-in-progress test appears in it
[ABSENT: predicate=`grep -n 'microscope\|multipointController\|acquisition_in_progress\|threading.Lock' software/control/workflow_runner.py` scope=`software/control/workflow_runner.py`];
symmetrically, the facade holds no lock and no semaphore of its own
[ABSENT: predicate=`grep -n 'Lock()\|Semaphore\|RLock' software/control/fluidics.py` scope=`software/control/fluidics.py`].
The one serialisation the in-process path carries is the `thread.join()` of
`software/control/fluidics.py:294`, which orders fluidics against imaging inside a single worker and
says nothing about a second process. The two paths would contend for the same serial devices — the
`FluidController` and `SyringePump` handles of `software/control/fluidics.py:95-101` — with the
outcome determined by whichever process opened the port first.
`FLA-F-064`
Carried as `FLA-U-042` in `map-08 §1`.

_Provenance: `recon-fluidics.md` §3; `recon-fluidics-v2.md` §8; `.specs/features/scheduler-instrument-api/requirements.md`; `research/Full Scheduling Stack.md`; the parent repository at the revision of `map-00 §2.1`._
