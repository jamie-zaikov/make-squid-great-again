# Fluidics & Logging Architecture Map — Fluidics Orchestration Layer

Conventions, target labels, path roots, notation tokens and the identifier scheme are bound in
`map-00 §1` and are not restated here. The generation divergence this artifact qualifies is
`map-01`. The device layer beneath it — transport, valves, actuation, telemetry acquisition and the
telemetry disposition table — is `map-02`; the Squid-side facade above it is `map-04`.

**A tooling note that bears on several predicates below.** `software/.gitignore:1` ignores `*.ini`,
so the tracked machine-configuration files under `software/configurations/` are invisible to a plain
`rg` invocation even though `git ls-files` lists them. Predicates in this artifact that need to
reach a machine `.ini` therefore use `git grep`, which is on the `map-00 §1.4.4` whitelist and does
not consult the ignore rules.

---

## 1. Sequence and protocol execution (FR-9)

### 1.1 How a sequence is defined — schema per generation

One table per generation. Complete with respect to the predicate and scope below, not asserted
exhaustive.
[PREDICATE-COMPLETE: predicate=`rg -n -e '^sequence_name,' -e '^    [a-z_]+: (Optional|int|float|bool|str|Literal)' --glob '**/sample_sequences/*.csv' --glob '**/fluidics/sequences.py'` scope=`/`]

One command over one scope, the repository root, with the two schema-definition sites selected by
glob rather than by a second `scope=` value: a compound scope would leave its second half unverified.
The predicate returns 21 lines across three files — two CSV header lines in `PINNED`, whose column
list is that generation's schema, and 19 pydantic field-declaration lines in `SF@HEAD`, carrying 10
distinct field names. `§1.5` inherits this token; it adds none of its own.

**Table 1 — `PINNED` sequence schema.** A sequence is an 8-column CSV row, loaded with
`pandas.read_csv` and handed to the worker as a `DataFrame`. The header is identical in the two
sample files (`fv2/software/sample_sequences/merfish-experiment.csv:1`,
`fv2/software/sample_sequences/open-chamber-experiment.csv:1`). There is no schema object, no
declared type, and no validation step between the file and the hardware call {PINNED}.

| Field | Type | Meaning | Anchor |
|---|---|---|---|
| `sequence_name` | str | Dispatch key. Matched by string prefix and equality, not against an enumeration — see below | `fv2/software/sample_sequences/merfish-experiment.csv:1`; consumed `fv2/software/fluidics/merfish_operations.py:15` |
| `fluidic_port` | int | Logical selector-valve port, 1-based; linearized across the cascade by the valve system | `fv2/software/fluidics/merfish_operations.py:16` |
| `flow_rate` | int | µL/min, converted to a Tecan speed code before use | `fv2/software/fluidics/merfish_operations.py:17`, converted at `:48` |
| `volume` | int | µL to move for this row | `fv2/software/fluidics/merfish_operations.py:18` |
| `incubation_time` | int | Minutes; the worker multiplies by 60 | `fv2/software/fluidics/merfish_operations.py:19`; used `fv2/software/fluidics/experiment_worker.py:80`, `:54-55` |
| `repeat` | int | Times to run the row; the inner loop bound | `fv2/software/fluidics/experiment_worker.py:73` |
| `fill_tubing_with` | int | Logical port to backfill the tubing from after the move; `0` disables, by falsiness | `fv2/software/fluidics/merfish_operations.py:20`, tested `:59` |
| `include` | int | `1` runs the row, `0` skips it. No reader inside `fv2/software/fluidics/` [ABSENT: predicate=`rg -n "'include'"` scope=`fv2/software/fluidics/`]; the filter sits in each entry point | `fv2/software/sample_sequences/merfish-experiment.csv:1`; filtered `fv2/software/run_sequences.py:86`, `fv2/software/gui.py:274`, `software/control/fluidics.py:140-141` |

Dispatch is string matching against literals inside two `if`/`elif` chains, so the set of accepted
names is a property of the code rather than of a declared type. `MERFISHOperations.process_sequence`
routes any name with the prefix `"Flow "` to `flow_reagent`, the exact strings `"Priming"` and
`"Clean Up"` to `priming_or_clean_up`, and raises `ValueError` otherwise
(`fv2/software/fluidics/merfish_operations.py:28-33`) {PINNED}.
`OpenChamberOperations.process_sequence` adds `"Add Reagent"`, `"Clear Tubings and Add Reagent"`,
`"Wash with Constant Flow"` and the prefix `"Set Temperature"`, whose numeric target is parsed out
of the dispatch string itself by `float(sequence_name.split()[-1])`
(`fv2/software/fluidics/open_chamber_operations.py:25-36`, parse at `:34`) {PINNED} — the target
temperature is carried in the dispatch key, not in a field.

A ninth field, `use_ports`, is not part of the CSV schema. It is read opportunistically inside a
nested bare `try/except` whose comment names the Squid widget as its source
(`fv2/software/fluidics/merfish_operations.py:21-24`), passed on at `:31` and consumed at `:70`,
`:81` {PINNED}. It is injected by the facade (`software/control/fluidics.py:216`, `:234`)
{SQUID-SIDE} and is declared by neither sample sequence file
[ABSENT: predicate=`rg -n 'use_ports' --glob '*.csv'` scope=`fv2/software/sample_sequences/`].

**Table 2 — `SF@HEAD` sequence schema.** A sequence is a pydantic model in a discriminated union
keyed on `type` (`sf/software/fluidics/sequences.py:65-76`), with `extra="forbid"` set on the shared
base (`:16`), so an unrecognised key is a validation error rather than an ignored column. Seven
concrete types are declared (`:32-62`); the type registry is derived from the union by `get_args`
rather than written out a second time (`:85-89`) {SF@HEAD}.

| Field | Type | Meaning | Anchor |
|---|---|---|---|
| `type` | `Literal[…]` | Discriminator. One of `flow_reagent`, `add_reagent`, `clear_and_add_reagent`, `wash_constant_flow`, `priming`, `clean_up`, `set_temperature` | `sf/software/fluidics/sequences.py:33`, `:38`, `:43`, `:48`, `:53`, `:57`, `:61`; discriminator bound `:75` |
| `name` | `Optional[str]`, default `None` | Free-text user label. Carries no dispatch meaning | `sf/software/fluidics/sequences.py:18` |
| `repeat` | `int`, `ge=1`, default `1` | Times to run the entry; the inner loop bound | `sf/software/fluidics/sequences.py:19`; used `sf/software/fluidics/experiment_worker.py:66` |
| `include` | `bool`, default `True` | Run/skip flag. Filtered by a helper, not by the worker | `sf/software/fluidics/sequences.py:20`; filtered `:227-229` |
| `incubation_time` | `float`, `ge=0`, default `0` | Minutes; the worker multiplies by 60 | `sf/software/fluidics/sequences.py:21`; used `sf/software/fluidics/experiment_worker.py:74-77` |
| `fluidic_port` | `int`, `ge=1` | Logical selector-valve port. Present on the six fluidic types, absent from `set_temperature` | `sf/software/fluidics/sequences.py:27` (on `FluidicSequence`, `:24-29`) |
| `flow_rate` | `int`, `gt=0` | µL/min | `sf/software/fluidics/sequences.py:28` |
| `volume` | `int`, `gt=0` | µL to move | `sf/software/fluidics/sequences.py:29` |
| `fill_tubing_with` | `Optional[int]`, default `None` | Backfill port. Declared on the four types anchored here, not on `priming`, `clean_up` or `set_temperature` | `sf/software/fluidics/sequences.py:34`, `:39`, `:44`, `:49` |
| `temperature` | `float` | Target °C, a required field of `set_temperature` alone. Replaces the pinned generation's parse of the dispatch string | `sf/software/fluidics/sequences.py:62` |

Validation runs at load time through one `TypeAdapter` (`sf/software/fluidics/sequences.py:78`),
invoked by the YAML loader (`:137-145`) and by the legacy CSV loader (`:148-202`), which maps the
old `sequence_name` strings through the inverted label map (`:115-117`, `:164-169`) and
regex-matches `"Set Temperature <number>"` into the `temperature` field (`:157-162`) {SF@HEAD}.
`APPLICATION_SEQUENCES` (`:101-111`) gates which types an application may use.

`use_ports` survives in this generation as a read without a declaration:
`sf/software/fluidics/merfish_operations.py:30` reads `sequence.get('use_ports')`, while the models
set `extra="forbid"` (`sf/software/fluidics/sequences.py:16`), so a `use_ports` key presented to
`load_sequences` is rejected at validation {SF@HEAD} `FLA-F-028`.

### 1.2 Execution engine, callback contract, abort, and polling points

`ExperimentWorker` is the engine in both generations, at the same module path and the same class
line (`fv2/software/fluidics/experiment_worker.py:4`, `sf/software/fluidics/experiment_worker.py:4`)
{BOTH}. Both constructors compute a time estimate synchronously and fire `on_estimate` from the
constructor, before any thread starts (`fv2/software/fluidics/experiment_worker.py:26-27`,
`sf/software/fluidics/experiment_worker.py:27-28`) {BOTH} — so a defect in the estimator surfaces on
the caller's thread at construction time, not inside the run.

**The loop and its ordering.** The pinned worker iterates a `DataFrame` with
`self.sequences.iterrows()` (`fv2/software/fluidics/experiment_worker.py:72`) {PINNED}; the sibling
iterates a `list[dict]` with `enumerate(self.sequences)`
(`sf/software/fluidics/experiment_worker.py:65`) {SF@HEAD}. Per row, per repeat, the order is
identical: increment the sequence counter, fire `update_progress(…, "Started")`, call
`experiment_ops.process_sequence(seq)` — one blocking call that performs the fluidic work — check
abort, then, when `incubation_time` is positive, fire `update_progress(…, "Incubating")` and wait,
then fire `update_progress(…, "Completed")` (`fv2/software/fluidics/experiment_worker.py:73-83`,
`sf/software/fluidics/experiment_worker.py:66-78`) {BOTH}. The index reported to the callback is the
outer loop's index; the repeat counter `r` reaches a consumer in one place, an error message
(`fv2/software/fluidics/experiment_worker.py:90`, `sf/software/fluidics/experiment_worker.py:85`)
{BOTH}, so a progress consumer cannot tell repeat 2 of 3 from repeat 3 of 3.

**The callback contract.** Four keys, dispatched through `_call_callback`, which looks the key up in
a dict and silently does nothing when it is missing or falsy
(`fv2/software/fluidics/experiment_worker.py:29-32`,
`sf/software/fluidics/experiment_worker.py:30-33`) {BOTH} — a caller that misspells a key loses that
channel with no diagnostic. The keys, their signatures and their firing sites:

- `on_estimate(time_to_finish, n_sequences)` — fired from the constructor
  (`fv2/software/fluidics/experiment_worker.py:27`, `sf/software/fluidics/experiment_worker.py:28`)
  {BOTH}. The pinned docstring names this key `'estimate_time'`
  (`fv2/software/fluidics/experiment_worker.py:17`) while the code reads `'on_estimate'`
  (`fv2/software/fluidics/experiment_worker.py:27`) {PINNED} `FLA-F-029`; the sibling docstring was corrected to `'on_estimate'`
  (`sf/software/fluidics/experiment_worker.py:17`) {SF@HEAD}.
- `update_progress(index, sequence_num, status)` — three sites, with the status strings `"Started"`,
  `"Incubating"` and `"Completed"` (`fv2/software/fluidics/experiment_worker.py:76`, `:81`, `:83`;
  `sf/software/fluidics/experiment_worker.py:69`, `:76`, `:78`) {BOTH}.
- `on_error(message: str)` — three sites (`fv2/software/fluidics/experiment_worker.py:86`, `:89-90`,
  `:94`; `sf/software/fluidics/experiment_worker.py:81`, `:84-85`, `:89`) {BOTH}. The channel is a
  single flat string; see `§1.4`.
- `on_finished()` — one site, in a `finally` (`fv2/software/fluidics/experiment_worker.py:96`,
  `sf/software/fluidics/experiment_worker.py:91`) {BOTH}, so it fires on the success path and on the
  failure path alike, with nothing in its signature to distinguish them.

**Abort.** The pinned mechanism is a plain bool set by `abort()`
(`fv2/software/fluidics/experiment_worker.py:61-62`) and read by `_check_abort`, which clears the
flag *before* raising `AbortRequested` (`fv2/software/fluidics/experiment_worker.py:64-67`)
{PINNED}, so the request is consumed by whichever check observes it first and a second waiter never
sees it `FLA-F-030`. The sibling replaced the bool with a
`threading.Event` created and cleared in the constructor
(`sf/software/fluidics/experiment_worker.py:24-25`), set by `abort()`
(`sf/software/fluidics/experiment_worker.py:59-60`), and tested in the loop
(`sf/software/fluidics/experiment_worker.py:71-72`) {SF@HEAD}; testing an `Event` does not consume
it.

**Polling points.** Three in each generation, and their granularity is the resolution of any abort:

1. After `process_sequence` returns — `fv2/software/fluidics/experiment_worker.py:78`,
   `sf/software/fluidics/experiment_worker.py:71-72` {BOTH}. Since `process_sequence` is one
   blocking call covering a whole fluidic choreography, this point cannot interrupt work in
   progress.
2. During incubation. The pinned wait is a busy loop of one-second sleeps that calls `_check_abort`
   on alternate iterations, giving a two-second worst case
   (`fv2/software/fluidics/experiment_worker.py:54-59`) {PINNED}. The sibling wait is
   `self._abort_event.wait(total_seconds)`, which returns as soon as the event is set
   (`sf/software/fluidics/experiment_worker.py:54-57`) {SF@HEAD}.
3. Inside the operations classes, which poll `self.sp.is_aborted` between chain steps rather than
   consulting the worker. The pinned generation polls in `MERFISHOperations`
   [COUNT n=6 predicate=`rg -c 'is_aborted'` scope=`fv2/software/fluidics/merfish_operations.py`] and
   nowhere in `OpenChamberOperations`
   [ABSENT: predicate=`rg -c 'is_aborted'` scope=`fv2/software/fluidics/open_chamber_operations.py`]
   {PINNED} `FLA-F-031`; the sibling polls in both classes and in the shared
   temperature helper
   [COUNT n=8 predicate=`rg -c 'is_aborted'` scope=`sf/software/fluidics/merfish_operations.py`],
   [COUNT n=29 predicate=`rg -c 'is_aborted'` scope=`sf/software/fluidics/open_chamber_operations.py`]
   and [COUNT n=1 predicate=`rg -c 'is_aborted'` scope=`sf/software/fluidics/sequence_utils.py`]
   {SF@HEAD}.

**The estimator, and why it can stop a run before hardware moves.** The pinned `get_time_to_finish`
(`fv2/software/fluidics/experiment_worker.py:34-52`) tests `seq['sequence_name'].startswith("Set Temperature")` and, when that matches, applies the volume-over-flow-rate formula, falling through to
a flat 60 s for anything else (`:39-47`) {PINNED}. The branches are the wrong way round: temperature
rows, which move no fluid, receive the flow estimate, and rows that do move fluid receive the
constant `FLA-F-032`. The taken branch also dereferences
`self.config['selector_valves']['tubing_fluid_amount_ul']` (`:42`), a key neither sample config
declares
[ABSENT: predicate=`rg -n 'tubing_fluid_amount_ul' --glob '*.json'` scope=`fv2/software/sample_config/`]
— the declared names are `tubing_fluid_amount_to_valve_ul` and `tubing_fluid_amount_to_port_ul`
(`fv2/software/sample_config/MERFISH_config.json:22`, `:67`). [INFERENCE] A `"Set Temperature"` row
with a truthy `fill_tubing_with` therefore raises `KeyError` inside the `ExperimentWorker`
constructor, before the worker thread is started and before any hardware is commanded (basis: the
dereference at `:42` sits under one guard, `if seq['fill_tubing_with']:` at `:41`, and the
constructor calls the estimator at `:26`, ahead of the `run()` call at each entry point) `FLA-F-033`. The sibling estimator inverted the test back
(`sf/software/fluidics/experiment_worker.py:39-47`), reads the declared
`config.reagent_selection.common_tubing_fluid_amount_ul` (`:44`), and guards each field read with
`.get` and a default {SF@HEAD}.

### 1.3 Operations primitives (FR-9.1)

Primitive, owning class and application mode, with anchors. The population is the method set of the
four operations-class bodies. Complete with respect to the predicate and scope below, not asserted
exhaustive.
[PREDICATE-COMPLETE: predicate=`rg -n '^    def ' --glob '**/fluidics/*_operations.py'` scope=`/`]

One command over one scope, the repository root, with the four operations modules selected by glob.
It returns 25 lines across those four files: 12 in the `PINNED` pair and 13 in the `SF@HEAD` pair.

| Primitive | Owning class | Application mode | Anchor | Target |
|---|---|---|---|---|
| `__init__` | `MERFISHOperations` | Flow cell | `fv2/software/fluidics/merfish_operations.py:5-10` | `{PINNED}` |
| `process_sequence` | `MERFISHOperations` | Flow cell | `fv2/software/fluidics/merfish_operations.py:12-33` | `{PINNED}` |
| `_empty_syringe_pump_on_full` | `MERFISHOperations` | Flow cell | `fv2/software/fluidics/merfish_operations.py:35-41` | `{PINNED}` |
| `flow_reagent` | `MERFISHOperations` | Flow cell | `fv2/software/fluidics/merfish_operations.py:43-68` | `{PINNED}` |
| `priming_or_clean_up` | `MERFISHOperations` | Flow cell | `fv2/software/fluidics/merfish_operations.py:70-101` | `{PINNED}` |
| `__init__` | `OpenChamberOperations` | Open chamber | `fv2/software/fluidics/open_chamber_operations.py:5-10` | `{PINNED}` |
| `process_sequence` | `OpenChamberOperations` | Open chamber | `fv2/software/fluidics/open_chamber_operations.py:12-36` | `{PINNED}` |
| `clear_and_add_reagent` | `OpenChamberOperations` | Open chamber | `fv2/software/fluidics/open_chamber_operations.py:38-70` | `{PINNED}` |
| `add_reagent` | `OpenChamberOperations` | Open chamber | `fv2/software/fluidics/open_chamber_operations.py:72-104` | `{PINNED}` |
| `wash_with_constant_flow` | `OpenChamberOperations` | Open chamber | `fv2/software/fluidics/open_chamber_operations.py:106-135` | `{PINNED}` |
| `priming_or_clean_up` | `OpenChamberOperations` | Open chamber — reachable and inert: the body raises `OperationError("priming_or_clean_up not implemented")` unconditionally | `fv2/software/fluidics/open_chamber_operations.py:137-138` | `{PINNED}` |
| `set_temperature` | `OpenChamberOperations` | Open chamber | `fv2/software/fluidics/open_chamber_operations.py:141-152` | `{PINNED}` |
| `__init__` | `MERFISHOperations` | Flow cell; also caches a temperature controller, which the pinned class does not accept | `sf/software/fluidics/merfish_operations.py:7-13` | `{SF@HEAD}` |
| `process_sequence` | `MERFISHOperations` | Flow cell | `sf/software/fluidics/merfish_operations.py:15-34` | `{SF@HEAD}` |
| `_empty_syringe_pump_on_full` | `MERFISHOperations` | Flow cell | `sf/software/fluidics/merfish_operations.py:36-42` | `{SF@HEAD}` |
| `flow_reagent` | `MERFISHOperations` | Flow cell | `sf/software/fluidics/merfish_operations.py:44-69` | `{SF@HEAD}` |
| `priming_or_clean_up` | `MERFISHOperations` | Flow cell | `sf/software/fluidics/merfish_operations.py:71-110` | `{SF@HEAD}` |
| `__init__` | `OpenChamberOperations` | Open chamber | `sf/software/fluidics/open_chamber_operations.py:6-22` | `{SF@HEAD}` |
| `process_sequence` | `OpenChamberOperations` | Open chamber | `sf/software/fluidics/open_chamber_operations.py:24-60` | `{SF@HEAD}` |
| `_empty_syringe_pump_on_full` | `OpenChamberOperations` | Open chamber | `sf/software/fluidics/open_chamber_operations.py:62-68` | `{SF@HEAD}` |
| `clear_and_add_reagent` | `OpenChamberOperations` | Open chamber | `sf/software/fluidics/open_chamber_operations.py:70-123` | `{SF@HEAD}` |
| `add_reagent` | `OpenChamberOperations` | Open chamber | `sf/software/fluidics/open_chamber_operations.py:125-186` | `{SF@HEAD}` |
| `wash_with_constant_flow` | `OpenChamberOperations` | Open chamber | `sf/software/fluidics/open_chamber_operations.py:188-231` | `{SF@HEAD}` |
| `priming_or_clean_up` | `OpenChamberOperations` | Open chamber — implemented here, with a `clean_up` flag selecting the variant | `sf/software/fluidics/open_chamber_operations.py:233-274` | `{SF@HEAD}` |
| `set_temperature` | `OpenChamberOperations` | Open chamber — a two-line delegation to the shared helper | `sf/software/fluidics/open_chamber_operations.py:276-277` | `{SF@HEAD}` |

**Primitive → application-mode mapping.** The mapping is by owning class, and the owning class is
chosen from the config's `application` value at each entry point. In the pinned generation
`"MERFISH"` selects `MERFISHOperations` and `"Open Chamber"` selects `OpenChamberOperations`
(`fv2/software/run_sequences.py:97-100`, `fv2/software/gui.py:111-114`) {PINNED}; in the sibling the
same two classes are selected by `"Flow Cell"` and `"Open Chamber"`
(`sf/software/run_sequences.py:109-114`) {SF@HEAD}, with an explicit `ValueError` on an unrecognised
value (`:114`) that the pinned entry point does not have — there, an unrecognised `application`
leaves `experiment_ops` unbound (`fv2/software/run_sequences.py:97-100`) {PINNED}. The dispatch key
inside the class differs by generation: `sequence_name` string matching
(`fv2/software/fluidics/merfish_operations.py:28-33`,
`fv2/software/fluidics/open_chamber_operations.py:25-36`) {PINNED} against `sequence['type']`
snake_case equality (`sf/software/fluidics/merfish_operations.py:17-34`,
`sf/software/fluidics/open_chamber_operations.py:26-60`) {SF@HEAD}. The per-application type
whitelist exists as declared data in `SF@HEAD` (`sf/software/fluidics/sequences.py:101-111`) and has
no counterpart in the pinned tree [ABSENT: predicate=`rg -n 'APPLICATION_SEQUENCES'` scope=`fv2/software/`].

Two primitives behave differently from what their names suggest, and both matter to an observability
audit because the difference surfaces as an exception message and nowhere else.
`OpenChamberOperations.priming_or_clean_up` raises unconditionally in the pinned tree
(`fv2/software/fluidics/open_chamber_operations.py:137-138`) {PINNED} `FLA-F-034`.
And `OpenChamberOperations.set_temperature` in the same tree commands both channels and then
busy-waits on `self.tc.t1` (`fv2/software/fluidics/open_chamber_operations.py:141-152`) {PINNED},
whose convergence test is `if abs(self.tc.t1 - target) <= 1 and abs(self.tc.t1 - target):` (`:147`)
— a tolerance test conjoined with a truthiness test on the same float, which is false exactly when
the reading is on target, and which never examines channel 2 `FLA-F-035`. The reading it tests is never refreshed: `t1` and `t2` are
initialised to 0 (`fv2/software/fluidics/control/temperature_controller.py:22-23`) and their one
writer is `update_temperature` (`:71-80`), the target of a daemon thread that is constructed at
`:26` and never started
[ABSENT: predicate=`rg -n 'actual_temp_updating_thread\.start'` scope=`fv2/software/`] {PINNED}, and no
site on the Squid side starts it either
[ABSENT: predicate=`rg -n 'actual_temp_updating_thread\.start'` scope=`software/control/`] {SQUID-SIDE}
`FLA-F-036` — the per-generation temperature-control comparison is
`map-02 §3.5`. [INFERENCE] The wait can therefore terminate one way, through the timeout at
`:149-150`, and because the loop body contains no sleep it occupies a core continuously for the full
300 s default first (basis: `t1` stays at its initialiser with no started writer; the `while True`
body at `:146-150` contains two comparisons and no blocking call) {PINNED} `FLA-F-037`. The sibling routes both classes to one helper that sleeps 1 s per
iteration, polls the controller directly rather than a cached attribute, checks abort, tests
tolerance across the declared channel count, and raises `OperationError` on timeout
(`sf/software/fluidics/sequence_utils.py:8-35`, sleep at `:24`, abort at `:25-26`, tolerance at
`:28`, timeout at `:30-35`) {SF@HEAD}.

### 1.4 Error taxonomy (FR-9.2)

There is no error taxonomy {BOTH}. Faults are flattened to a string at a single kind
of site, and the same string channel carries user abort, so a consumer cannot classify what it is
told.

**The flattening point.** Each operations method wraps its body in `try/except Exception as e` and
re-raises `OperationError(f"…: {str(e)}")`: `fv2/software/fluidics/merfish_operations.py:41`, `:68`,
`:101` and `fv2/software/fluidics/open_chamber_operations.py:70`, `:104`, `:135` {PINNED};
`sf/software/fluidics/merfish_operations.py:42`, `:69`, `:110` and
`sf/software/fluidics/open_chamber_operations.py:68`, `:123`, `:186`, `:231`, `:274` {SF@HEAD}.
`str(e)` keeps the message text and discards the exception type, the `__cause__` chain and the
traceback, so a RheoLink status code, a serial timeout and a Tecan pump fault arrive at the worker
indistinguishable from one another `FLA-F-038`. `OperationError` itself
carries no fields — it is `class OperationError(Exception): pass` in both trees
(`fv2/software/fluidics/experiment_worker.py:101-102`,
`sf/software/fluidics/experiment_worker.py:96-97`) {BOTH} — so there is nowhere for a code, a
severity or a device identity to be attached even if the raising site had one.

The worker then flattens a second time. Its inner handler catches bare `Exception` and calls
`on_error(f"Error processing sequence {index} (repeat {r + 1}): {str(e)}")` before returning
(`fv2/software/fluidics/experiment_worker.py:88-91`,
`sf/software/fluidics/experiment_worker.py:83-86`) {BOTH}, and its outer handler calls
`on_error(str(e))` (`fv2/software/fluidics/experiment_worker.py:93-94`,
`sf/software/fluidics/experiment_worker.py:88-89`) {BOTH}. Both handlers abandon the run; neither
re-raises, so the exception object does not survive the callback boundary in any form.

**The abort channel, and the conflation.** `AbortRequested` is caught by the same inner handler and
reported through the same callback as a literal string, `on_error("Operation aborted by user")`
(`fv2/software/fluidics/experiment_worker.py:85-86`,
`sf/software/fluidics/experiment_worker.py:80-81`) {BOTH}. An operator cancellation and a hardware
failure therefore arrive on one channel, in one type, distinguishable by nothing but the text
`FLA-F-039`. `on_finished()` fires in the `finally` for both outcomes
(`fv2/software/fluidics/experiment_worker.py:96`, `sf/software/fluidics/experiment_worker.py:91`)
{BOTH}, so it does not disambiguate them either, and no callback in the contract of `§1.2` carries a
status or an exception argument.

**The string-matching consumer.** The REST server's `on_error` closure resolves the conflation by
inspecting the message text: `if "abort" in message.lower():` sets the run record's status to
`"aborted"`, else to `"error"` (`sf/software/server.py:169-175`, test at `:171`) {SF@HEAD}. The run
status a client polls is thus a function of a substring match on a human-readable sentence produced
two layers below. The other two entry points do not classify — the CLI prints the message
(`fv2/software/run_sequences.py:71-72` {PINNED}, `sf/software/run_sequences.py:79-80` {SF@HEAD}) and
the GUI surfaces it as text.

### 1.5 Schema and format migration (FR-9.3)

This section inherits the token declared at `§1.1` and adds none of its own. `Change kind` is drawn
from {`renamed`, `renested`, `revalued`, `added`, `removed`, `strictness`}. Anchors carry their
target label per cell.

| PINNED key | SF@HEAD key | Change kind | Anchor(s) |
|---|---|---|---|
| sequence file: 8-column CSV, no schema object | sequence file: YAML list validated against a pydantic discriminated union, `extra="forbid"` | `strictness` | `fv2/software/sample_sequences/merfish-experiment.csv:1` {PINNED}; `sf/software/fluidics/sequences.py:15-16`, `:65-76` {SF@HEAD} |
| `sequence_name` | `type` | `renamed` | `fv2/software/fluidics/merfish_operations.py:15` {PINNED}; `sf/software/fluidics/sequences.py:33` {SF@HEAD} |
| `sequence_name` values: `"Flow …"`, `"Priming"`, `"Clean Up"`, `"Add Reagent"`, `"Clear Tubings and Add Reagent"`, `"Wash with Constant Flow"`, `"Set Temperature <n>"` | `type` values: snake_case discriminators, seven of them | `revalued` | `fv2/software/fluidics/merfish_operations.py:28-33`, `fv2/software/fluidics/open_chamber_operations.py:25-36` {PINNED}; `sf/software/fluidics/sequences.py:91-99` {SF@HEAD} |
| target temperature embedded in the dispatch string, parsed by `float(sequence_name.split()[-1])` | `temperature: float`, a declared field; the parse disappears from the operations classes and remains in the legacy CSV loader | `added` | `fv2/software/fluidics/open_chamber_operations.py:34` {PINNED}; `sf/software/fluidics/sequences.py:62`, legacy parse at `sf/software/fluidics/sequences.py:157-162` {SF@HEAD} |
| `include` as `int` 0/1 | `include: bool` | `revalued` | `fv2/software/sample_sequences/merfish-experiment.csv:1` {PINNED}; `sf/software/fluidics/sequences.py:20`, CSV coercion `:194-197` {SF@HEAD} |
| `incubation_time` as `int` minutes | `incubation_time: float`, `ge=0` | `revalued` | `fv2/software/fluidics/merfish_operations.py:19` {PINNED}; `sf/software/fluidics/sequences.py:21` {SF@HEAD} |
| `fill_tubing_with` as `int`, `0` meaning disabled | `fill_tubing_with: Optional[int]`, `None` meaning disabled, `0` dropped at load | `revalued` | `fv2/software/fluidics/merfish_operations.py:59` {PINNED}; `sf/software/fluidics/sequences.py:34`, drop at `:180-181` {SF@HEAD} |
| *(no counterpart)* | `name` — free-text label | `added` | `sf/software/fluidics/sequences.py:18` {SF@HEAD} |
| `use_ports` — undeclared ninth column, read inside a bare `try/except` | `use_ports` — still undeclared, and now rejected by `extra="forbid"` if presented to the loader | `strictness` | `fv2/software/fluidics/merfish_operations.py:21-24` {PINNED}; `sf/software/fluidics/merfish_operations.py:30` with `sf/software/fluidics/sequences.py:16` {SF@HEAD} |
| config file: JSON consumed as a raw `dict` with subscript access, no schema and no validator | config file: YAML `config_version: '2.0'` parsed into `FluidicsConfig`, typed fields, `Field` bounds and a cross-field validator | `strictness` | `fv2/software/run_sequences.py:39-41` {PINNED}; `sf/software/fluidics/control/config.py:75-83`, bounds `:21`, `:26`, validator `:36-52` {SF@HEAD} |
| *(no counterpart)* | `config_version` | `added` | `sf/software/fluidics/control/config.py:76`, `sf/software/sample_config/flow_cell_config.yaml:1` {SF@HEAD} |
| `selector_valves` | `reagent_selection.selector_valves` | `renested` | `fv2/software/sample_config/MERFISH_config.json:14` {PINNED}; `sf/software/fluidics/control/config.py:55-57`, `sf/software/sample_config/flow_cell_config.yaml:15-16` {SF@HEAD} |
| `selector_valves.valve_ids_allowed` | `reagent_selection.selector_valves.valve_ids` | `renamed` | `fv2/software/sample_config/MERFISH_config.json:15` {PINNED}; `sf/software/fluidics/control/config.py:30`, conversion `:101` {SF@HEAD} |
| `selector_valves.reagent_name_mapping` | `reagent_selection.selector_valves.name_mapping` | `renamed` | `fv2/software/sample_config/MERFISH_config.json:28` {PINNED}; `sf/software/fluidics/control/config.py:33`, conversion `:123-128` {SF@HEAD} |
| `selector_valves.tubing_fluid_amount_to_port_ul` | `reagent_selection.selector_valves.tubing_fluid_amount_ul` | `renamed` | `fv2/software/sample_config/MERFISH_config.json:67` {PINNED}; `sf/software/fluidics/control/config.py:34`, conversion `:130-133` {SF@HEAD} |
| `selector_valves.tubing_fluid_amount_to_valve_ul` — absolute volume per valve | same name, now the delta above the shared leg; the shared leg is factored out into `reagent_selection.common_tubing_fluid_amount_ul` | `revalued` | `fv2/software/sample_config/MERFISH_config.json:22-27` (800/1000/1140) {PINNED}; `sf/software/fluidics/control/config.py:32`, `:57`, conversion `:112-121`, `sf/software/sample_config/flow_cell_config.yaml:25-28` (0/200/340) with `:87` (800) {SF@HEAD} |
| `tubing_fluid_amount_sv_to_sp_ul` — top level, open chamber configs | `reagent_selection.common_tubing_fluid_amount_ul` | `renested` | `fv2/software/sample_config/open_chamber_config.json:112` {PINNED}; `sf/software/fluidics/control/config.py:57`, conversion `:119`, `sf/software/sample_config/open_chamber_config.yaml:38` {SF@HEAD} |
| `tubing_fluid_amount_sp_to_oc_ul` — top level | `sample_selection_inlet.common_tubing_fluid_amount_ul` | `renested` | `fv2/software/sample_config/open_chamber_config.json:113` {PINNED}; `sf/software/fluidics/control/config.py:60-61`, conversion `:142-146`, `sf/software/sample_config/open_chamber_config.yaml:39-40` {SF@HEAD} |
| `chamber_volume_ul` — top level | `samples.chamber_volume_ul` | `renested` | `fv2/software/sample_config/open_chamber_config.json:111` {PINNED}; `sf/software/fluidics/control/config.py:64-65`, conversion `:148-150` {SF@HEAD} |
| `temperature_controller.use_temperature_controller` — a boolean gate | *(no counterpart)*; presence of the optional `temperature_controller` section is the gate | `removed` | `fv2/software/sample_config/open_chamber_config.json:108` {PINNED}; `sf/software/fluidics/control/config.py:82`, conversion `:152-154` {SF@HEAD} |
| *(no counterpart)* | `temperature_controller.channels`, `.tolerance_celsius`, `.stabilization_timeout_seconds` | `added` | `sf/software/fluidics/control/config.py:70-72`, consumed `sf/software/fluidics/sequence_utils.py:19`, `:28`, `:30` {SF@HEAD} |
| `application: "MERFISH"` | `application: "Flow Cell"`, and the field is a `Literal` of two values | `revalued` | `fv2/software/sample_config/MERFISH_config.json:107` {PINNED}; `sf/software/fluidics/control/config.py:83`, conversion `:91`, `:156`, `sf/software/sample_config/flow_cell_config.yaml:88` {SF@HEAD} |
| `selector_valves.tubing_fluid_amount_ul` — read by the estimator, declared nowhere | `reagent_selection.common_tubing_fluid_amount_ul` — declared and read | `added` | `fv2/software/fluidics/experiment_worker.py:42` {PINNED}; `sf/software/fluidics/experiment_worker.py:44` {SF@HEAD} |

`SF@HEAD` ships a one-way converter for the whole of the above — `convert_legacy_config`
(`sf/software/fluidics/control/config.py:88-157`), reached automatically by `load_config` when
handed a `.json` path (`:162-183`, conversion at `:167-178`), plus a standalone CLI at
`sf/software/convert_config.py:20` {SF@HEAD}. The `SQUID-SIDE` facade does not use it: it calls
`json.load` directly (`software/control/fluidics.py:74`) and subscripts the resulting dict
{SQUID-SIDE}; the five-point runtime consequence is `map-01 §2`.

_Provenance: `recon-fluidics-v2.md` §7.1, §7.3, §7.4, §4; `recon-fluidics.md` §2.6, §1.3._

---

## 2. Configuration surface, gates, entry points, and simulation (FR-10)

### 2.1 Configuration files, loaders, gates, and entry points

**Files and loaders.** The pinned generation reads a JSON file into a plain dict — `json.load` in
the CLI loader (`fv2/software/run_sequences.py:39-41`, default `./config.json`) and the same
function in the GUI loader (`fv2/software/gui.py:30`, default `./config.json`), with two sample
files as the in-repo reference (`fv2/software/sample_config/MERFISH_config.json:1-108`,
`fv2/software/sample_config/open_chamber_config.json:1-115`). There is no configuration module in
that generation
[ABSENT: predicate=`rg --files --glob 'config.py'` scope=`fv2/software/fluidics/`]
{PINNED}. The sibling reads YAML or JSON through `load_config`
(`sf/software/fluidics/control/config.py:162-183`) into a `FluidicsConfig` model (`:75-83`), with
two YAML samples (`sf/software/sample_config/flow_cell_config.yaml:1-88`,
`sf/software/sample_config/open_chamber_config.yaml:1-43`); its GUI wrapper prefers `./config.yaml`
and falls back to `./config.json`, which auto-converts (`sf/software/gui.py:41-48`) {SF@HEAD}. On
the Squid side the path is a module constant read by the facade's own `json.load`
(`software/control/_def.py:1263`, `software/control/fluidics.py:71-74`) {SQUID-SIDE}.

**Gates.** Five flags decide whether fluidics runs, or whether a subsystem inside it does.

| Flag | Declaration anchor | Reader anchor | Default | Overridden where |
|---|---|---|---|---|
| `RUN_FLUIDICS` {SQUID-SIDE} | `software/control/_def.py:1262` | `software/control/microscope.py:63`, `:176`; `software/control/gui_hcs.py:107` [COUNT n=2 predicate=`rg -c 'RUN_FLUIDICS'` scope=`software/control/microscope.py`] and [COUNT n=9 predicate=`rg -c 'RUN_FLUIDICS'` scope=`software/control/gui_hcs.py`] | `False` | Machine `.ini` `[GENERAL] run_fluidics`, applied by the case-folding override loop at `software/control/_def.py:1343-1352`; set `True` in two tracked machine files [COUNT n=2 predicate=`git grep -l 'RUN_FLUIDICS = True'` scope=`software/configurations/`] — `software/configurations/configuration_Squid+_H117_ORCA_Andor.ini:6`, `software/configurations/configuration_Squid+_H117_ORCA_LDI_Fluidics.ini:4`. The loop sees just the files matched by `glob.glob("./configuration*.ini")` (`software/control/_def.py:1330`), relative to the working directory, so a file under `software/configurations/` applies once copied up; with no match the loader takes the legacy branch (`:1372`) and the default stands |
| `--simulation` {PINNED} | `fv2/software/run_sequences.py:31-36`; `fv2/software/gui.py:727` | `fv2/software/run_sequences.py:44`; `fv2/software/gui.py:695` | `False` | Not overridable from config; the facade's own `simulation` parameter is the `SQUID-SIDE` equivalent (`software/control/fluidics.py:100` construction context) |
| `--simulation` {SF@HEAD} | `sf/software/run_sequences.py:29-34`; `sf/software/gui.py:1119`; `sf/software/server.py:385-386` | `sf/software/run_sequences.py:40`; `sf/software/gui.py:1056` | `False` | The REST server propagates it to the environment as `FLUIDICS_SIMULATION` for a reloader subprocess (`sf/software/server.py:395-397`) |
| `temperature_controller.use_temperature_controller` {PINNED} | `fv2/software/sample_config/open_chamber_config.json:108` | `fv2/software/run_sequences.py:60`; `fv2/software/gui.py:702`, `:711`; `software/control/fluidics.py:104` | `false` in the one file that declares it; the key is absent from `fv2/software/sample_config/MERFISH_config.json` [ABSENT: predicate=`rg -n 'use_temperature_controller'` scope=`fv2/software/sample_config/MERFISH_config.json`] | The simulation branch of the CLI reads it at the wrong depth — `config['use_temperature_controller']`, top level (`fv2/software/run_sequences.py:51`) — against the nested read in the hardware branch (`:60`); see `§2.2` |
| presence of the `temperature_controller` section {SF@HEAD} | `sf/software/fluidics/control/config.py:82` (`Optional`, default `None`) | `sf/software/run_sequences.py:47`, `:62` | `None`, i.e. no controller | The legacy converter emits the section when the old boolean gate was true, and not otherwise (`sf/software/fluidics/control/config.py:152-154`), so a converted config carries the old decision forward |

**Entry points.** Every entry point that can start a sequence run constructs an `ExperimentWorker`,
so the construction sites are the population. Complete with respect to the predicate and scope
below, not asserted exhaustive.
[PREDICATE-COMPLETE: predicate=`rg -n 'ExperimentWorker\(' --glob '*.py'` scope=`/`]

One command over one scope, the repository root, so no construction site in any of the three trees
falls outside the claim. It returns six sites, in six distinct callers:

- CLI `fv2/software/run_sequences.py` — `main` at `:80-122`, worker built at `:109`, run on a
  `threading.Thread` and joined (`:110-113`); the four callbacks are `print` functions (`:68-78`)
  {PINNED}.
- GUI `fv2/software/gui.py` — `SequencesWidget` at `:98`, worker built at `:320`, thread started at
  `:326`; the window is `FluidicsControlGUI` (`:660`), entered from `:725-731` {PINNED}.
- CLI `sf/software/run_sequences.py` — `main` at `:88-139`, worker at `:123` {SF@HEAD}.
- GUI `sf/software/gui.py` — `SequencesWidget` at `:159`, worker at `:446`, entered from
  `:1117-1123`; it adds `TemperatureControlWidget` (`:982`), which the pinned GUI does not have
  {SF@HEAD}.
- REST `sf/software/server.py` — a FastAPI application; `RunManager.start_run` at `:137-201` builds
  the worker at `:199`, one run at a time behind a lock with HTTP 409 on contention (`:343-347`),
  and `POST /runs/{id}/abort` at `:364-372` reaches `worker.abort()` via `:203-216`. It reuses the
  CLI's `initialize_hardware`, validates the requested types against `APPLICATION_SEQUENCES` with
  HTTP 422 (`:326-334`), and binds `127.0.0.1` by default (`:387`) {SF@HEAD}. This file is untracked
  at the recorded commit, which is why its anchors are checkout anchors rather than commit
  anchors; the working-tree state that establishes it is recorded in `map-00 §2.2`. The claim carries
  no absence token deliberately: tracked-ness in the nested checkout cannot be settled by a command
  composed against a scope in this repository, and a `git ls-files` run from the parent root would
  return nothing for any path under `sf/`, passing for the wrong reason.
- Facade `software/control/fluidics.py` — worker at `:276`, driven by the acquisition loop and the
  GUI wiring described in `map-04` {SQUID-SIDE}.

The two CLI entry points differ in how much of the hardware they hand on.
`fv2/software/run_sequences.py:66` returns a 2-tuple, so the temperature controller constructed at
`:52` or `:61` is discarded and `OpenChamberOperations` is built without one (`:100`); with
`self.tc` `None`, `set_temperature` takes the `if self.tc:` branch and does nothing
(`fv2/software/fluidics/open_chamber_operations.py:142`) {PINNED} `FLA-F-040`. The sibling returns a 3-tuple and passes the controller into
both operations classes (`sf/software/run_sequences.py:74`, `:110`, `:112`) {SF@HEAD}. The pinned
GUI, by contrast, does retain it (`fv2/software/gui.py:703`, `:712`, passed at `:685`) {PINNED}, so
the same config produces temperature control under the GUI and silent no-ops under the CLI. Two
further defects sit on the pinned CLI's own paths: the simulation branch reads the gate at the wrong
depth (`fv2/software/run_sequences.py:51`), and the `except` block tests `thread` (`:117`), which
the `try` binds at `:110` and nowhere earlier. [INFERENCE] A failure earlier than `:110` — config
load, hardware open, or the estimator `KeyError` of `§1.2` — therefore raises `NameError` from
inside the handler and replaces the real diagnostic (basis: `thread` has no binding before `:110`
and the handler at `:115-119` does not guard the name) {PINNED} `FLA-F-041`.
Both are fixed in the sibling, which pre-binds `thread = None` and tests it explicitly
(`sf/software/run_sequences.py:93`, `:131`) {SF@HEAD}.

### 2.2 Dead and unread configuration keys (FR-10.1)

Declared keys whose reader is absent, whose reader is somewhere unexpected, or whose declared value
is overridden by a literal — plus the inverse case, a key read but never declared. The population is
the declared key set of the two pinned sample configs. Complete with respect to the predicate and
scope below, not asserted exhaustive.
[PREDICATE-COMPLETE: predicate=`rg -n '^\s+"[a-z_]*[a-z]":' --glob '*.json'` scope=`fv2/software/sample_config/`]

The predicate returns 40 declaration lines carrying 21 distinct key names; the rows below are the
subset whose read status is not a plain match, plus one row for a read with no declaration.

| Key | Declaration anchor | Reader | Overriding literal + anchor | Target |
|---|---|---|---|---|
| `syringe_pump.waste_port` | `fv2/software/sample_config/MERFISH_config.json:9` (3); `fv2/software/sample_config/open_chamber_config.json:9` (1) | [ABSENT: predicate=`rg -n "config\[.syringe_pump.\]\[.waste_port.\]"` scope=`fv2/software/`] {PINNED} and [ABSENT: predicate=`rg -n "config\[.syringe_pump.\]\[.waste_port.\]"` scope=`software/control/`] {SQUID-SIDE} | `waste_port=3` at four construction sites in the pinned tree — [COUNT n=2 predicate=`rg -c 'waste_port=3'` scope=`fv2/software/gui.py`] and [COUNT n=2 predicate=`rg -c 'waste_port=3'` scope=`fv2/software/run_sequences.py`] — and one on the Squid side [COUNT n=1 predicate=`rg -c 'waste_port=3'` scope=`software/control/fluidics.py`]: `fv2/software/run_sequences.py:50`, `:59`; `fv2/software/gui.py:701`, `:710`; `software/control/fluidics.py:100`. The literal contradicts the open-chamber declaration of `1`, and the parameter is the port `dispense_to_waste` targets (`fv2/software/fluidics/control/syringe_pump.py:12`, `:24`) | `{PINNED}` and `{SQUID-SIDE}` `FLA-F-042` |
| `syringe_pump.ports_allowed` | `fv2/software/sample_config/MERFISH_config.json:8`; `fv2/software/sample_config/open_chamber_config.json:8` | `fv2/software/gui.py:470`, a combo-box population, and nowhere else on the CLI, worker, operations or facade paths [ABSENT: predicate=`rg -n 'ports_allowed' --glob '*.py' --glob '!gui.py'` scope=`fv2/software/`] {PINNED} and [ABSENT: predicate=`rg -n 'ports_allowed'` scope=`software/control/fluidics.py`] {SQUID-SIDE} | *(none)* — the key is not overridden, it is simply unenforced: a sequence naming a syringe port outside the list is not rejected | `{PINNED}` declaration, with the second reader token `{SQUID-SIDE}` |
| `temperature_controller.use_temperature_controller` | `fv2/software/sample_config/open_chamber_config.json:108` | `fv2/software/run_sequences.py:60`; `fv2/software/gui.py:702`, `:711`; `software/control/fluidics.py:104` | `fv2/software/run_sequences.py:51` reads `config['use_temperature_controller']` at the top level instead, a key absent from both sample configs [ABSENT: predicate=`rg -n '^  "use_temperature_controller"' --glob '*.json'` scope=`fv2/software/sample_config/`]. [INFERENCE] The simulation branch therefore raises `KeyError` for a config that has a `temperature_controller` section, since `:51`'s first clause requires the section to be present (basis: the two clauses at `:51` read different depths, and neither sample file declares the top-level name) | `{PINNED}` `FLA-F-043` |
| `temperature_controller` (section) | `fv2/software/sample_config/open_chamber_config.json:107-110`; absent from `fv2/software/sample_config/MERFISH_config.json` | `software/control/fluidics.py:103-104` via `self.config.get("temperature_controller", {})` | *(none)*. [INFERENCE] With `FLUIDICS_CONFIG_PATH` naming a MERFISH-shaped file (`software/control/_def.py:1263`), the `.get` returns `{}`, the gate is falsy and the facade's temperature controller stays `None` (`software/control/fluidics.py:50`) — the read is defensive and the subsystem is unreachable on that path (basis: the flow-cell sample file declares no such section, and the facade has no other assignment to `self.temperature_controller`) | `{SQUID-SIDE}` |
| `selector_valves.tubing_fluid_amount_ul` | [ABSENT: predicate=`rg -n 'tubing_fluid_amount_ul' --glob '*.json'` scope=`fv2/software/sample_config/`] — read but never declared | `fv2/software/fluidics/experiment_worker.py:42` | *(none)*; the declared neighbours are `tubing_fluid_amount_to_valve_ul` (`fv2/software/sample_config/MERFISH_config.json:22`) and `tubing_fluid_amount_to_port_ul` (`:67`). The consequence is the constructor-time `KeyError` of `§1.2` | `{PINNED}` `FLA-F-033` |
| `FLUIDICS_SEQUENCE_PATH` | `software/configurations/configuration_Squid+_H117_ORCA_Andor.ini:8` | [ABSENT: predicate=`rg -n 'FLUIDICS_SEQUENCE_PATH' --glob '*.py'` scope=`software/`] — and, having no module-level counterpart in `software/control/_def.py`, it is not even a candidate for the override loop at `software/control/_def.py:1343-1352`, which reassigns names that already exist and creates none | *(none)*; the facade's `load_sequences` takes its path as a call argument instead (`software/control/fluidics.py:129-131`) | `{SQUID-SIDE}` `FLA-F-044` |

Two keys the sibling generation retired are recorded in `§1.5` rather than here, because in that
tree they are absent from the model rather than declared-and-unread: `use_temperature_controller`
(`removed`) and the flat `chamber_volume_ul` (`renested`). And the sibling's `waste_port` is read
from the config at each construction site (`sf/software/run_sequences.py:46`, `:61`;
`sf/software/gui.py:1062`, `:1077`; cached at `sf/software/fluidics/open_chamber_operations.py:17`
and used at `:160`), so the row above is not a `{BOTH}` claim {SF@HEAD}.

### 2.3 Per-component simulation classes

Simulation is per component and by class substitution, chosen at hardware-initialisation time rather
than injected. Complete with respect to the predicate and scope below, not asserted exhaustive.
[PREDICATE-COMPLETE: predicate=`rg -n '^class \w*Simulation' --glob '**/fluidics/control/*.py'` scope=`/`]

One command over one scope, the repository root, with the two control packages selected by glob. It
returns six classes, three per tree, at the same three components:
`FluidControllerSimulation` (`fv2/software/fluidics/control/controller.py:742`,
`sf/software/fluidics/control/controller.py:743`), `SyringePumpSimulation`
(`fv2/software/fluidics/control/syringe_pump.py:166`,
`sf/software/fluidics/control/syringe_pump.py:169`) and `TCMControllerSimulation`
(`fv2/software/fluidics/control/temperature_controller.py:82`,
`sf/software/fluidics/control/temperature_controller.py:140`) {BOTH}. `SelectorValveSystem` and
`DiscPump` have no simulation counterpart in either tree, one token per tree since a compound scope
would leave the second half unchecked — both issue their commands through the controller, so
substituting the controller substitutes them
[ABSENT: predicate=`rg -n '^class (SelectorValve|DiscPump)\w*Simulation'` scope=`fv2/software/fluidics/`]
{PINNED} and
[ABSENT: predicate=`rg -n '^class (SelectorValve|DiscPump)\w*Simulation'` scope=`sf/software/fluidics/`]
{SF@HEAD}. The substitution sites are the `if simulation:` branches of the four hardware initialisers
named in `§2.1` (`fv2/software/run_sequences.py:44-52`, `fv2/software/gui.py:694-703`,
`sf/software/run_sequences.py:40-54`, `sf/software/gui.py:1055-1070`) and the facade's own class
selection {SQUID-SIDE}.

Because the classes are substituted rather than wrapped, a simulated run exercises the orchestration
layer above them unchanged — the same worker, the same operations methods, the same callbacks —
while the pinned `TCMControllerSimulation` returns fixed readings that its own stabilization wait
cannot accept: setpoint 10.0 and actual 12.0
(`fv2/software/fluidics/control/temperature_controller.py:95`, `:104`), two degrees apart against
the 1 °C tolerance hard-coded at `fv2/software/fluidics/open_chamber_operations.py:147` {PINNED}.
The sibling's simulation takes its channel count, tolerance and timeout from the config like the
real class (`sf/software/run_sequences.py:49-54`) {SF@HEAD}.

### 2.4 Deployed-configuration availability (FR-10.2)

The configuration this repository can be read against is the four sample files named in `§2.1` plus
the two tracked machine `.ini` files named in `§2.1`'s gate table. The configuration the instrument
actually runs is not in the repository: the module constant and both machine files name
`./merfish_config/MERFISH_config.json` (`software/control/_def.py:1263`,
`software/configurations/configuration_Squid+_H117_ORCA_Andor.ini:7`,
`software/configurations/configuration_Squid+_H117_ORCA_LDI_Fluidics.ini:5`), and no such directory
or file is tracked
[ABSENT: predicate=`git ls-files` scope=`merfish_config/`] and
[ABSENT: predicate=`git ls-files` scope=`software/merfish_config/`]
{SQUID-SIDE}. The same holds for the sequence file the second `.ini` names,
`./merfish_config/merfish-imaging.csv`.

Each claim in `§2.1` and `§2.2` about a declared key, a declared value or a gate default is
therefore a claim about the in-repo sample and machine files at the revisions in `map-00 §2`, not
about the deployed instrument. Where a deployed file differs — a different `waste_port`, a
`temperature_controller` section present where the sample has none, `RUN_FLUIDICS` set from a
machine file that is not tracked — the row's reader and override anchors still hold, since those are
code, but its declared value does not. Two questions stay open for the unknowns register in `map-08 §1`:

Carried as `FLA-U-040` in `map-08 §1`.

Carried as `FLA-U-041` in `map-08 §1`.

_Provenance: `recon-fluidics-v2.md` §7.2, §7.5, §4; `recon-fluidics.md` §2.6, §1.3._
