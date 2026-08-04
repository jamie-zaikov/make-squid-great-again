# Fluidics & Logging Architecture Map — Generation Divergence

Read this artifact before any fluidics control-path artifact in the set. The two fluidics trees in
this working copy are the same repository at two points in its history, and which one a claim
describes changes the claim. Conventions, target-label bindings, path roots, and notation grammar are
in `map-00 §1`; the revisions each claim below is stated against are in `map-00 §2.1`.

---

## 1. Two trees, one history

**Target scope: BOTH.**

The fluidics code reachable from this working copy exists in two places at two different points in
one history. `PINNED` is the `software/fluidics_v2` submodule at the commit the parent repository
records; `SF@HEAD` is the nested `fluidics/` checkout. The label-to-commit bindings are in
`map-00 §1.2` and are not restated here; this section records what differs between the trees and what
each difference costs a reader who wants a claim verified.

| Attribute | PINNED value + anchor | SF@HEAD value + anchor | Bears on what can be verified |
|---|---|---|---|
| Remote address | `https://github.com/Alpaca233/fluidics_v2.git`, recorded in the parent repository (`.gitmodules:3`) | `https://github.com/Cephla-Lab/Squid-Fluidics.git`, held in the nested checkout's local config, which is not a tracked path, so the executed-check token in the paragraph below stands in place of an anchor | The two addresses look like different projects and are not. Anything that reasons from the address alone about lineage is reasoning from a rename, and §1.4 records the correction |
| Tip commit | `79c29140980b1232a0f04fd6915d05c3d5557f84` (gitlink recorded at `.gitmodules:1-2`'s path; mode `160000`) | `25ce11b537f4dab49855c54dd2604ad839c1b949` | Fixes the two revisions each anchor in this deliverable resolves against. A moved tip invalidates the anchors, not the finding |
| Tip date | `2025-03-31` (author date and commit date agree) | `2026-05-13` (author date and commit date agree) | The gap between the two dates is the window in which the incompatibilities of §2 accumulated |
| Tip subject | `check abort before executing` | `fix(temperature): write TCSW (not TCOE) for output enable (#7)` | The `SF@HEAD` subject names a firmware-facing register write, which is itself unverifiable from `PINNED` — see §1.2 |
| Ancestry | is an ancestor of `SF@HEAD`; the merge base of the two commits **is** the `PINNED` commit | descends from `PINNED`, which is its merge base with `PINNED` | Establishes one history rather than a fork or a vendored copy, so a `PINNED` behaviour that differs at `SF@HEAD` was changed rather than independently written |
| Distance | — | 63 commits ahead of `PINNED`, derived under the executed-check token below rather than by a count predicate, because `git rev-list` is outside the `map-00 §1.4.4` predicate whitelist | Sizes the divergence. It is a commit count, not a measure of behavioural change: §4.1 shows one behavioural axis that moved by nothing across those 63 commits |
| Status in the parent repository | submodule gitlink at the recorded pin — path declared at `.gitmodules:1-2`, pinned SHA held in the parent index and read with `git ls-files -s software/fluidics_v2` (mode `160000`) | untracked directory carrying its own `.git`, on no import path the parent repository constructs | `SQUID-SIDE` code can reach `PINNED` and cannot reach `SF@HEAD`. `sys.path.append("fluidics_v2/software")` (`software/control/fluidics.py:6`) is relative to the process working directory, so it resolves `software/fluidics_v2/software/` and never the root `fluidics/` checkout |
| Tracked files | 27 [COUNT n=27 predicate=`git ls-files \| wc -l` scope=`fv2/`] | 76 [COUNT n=76 predicate=`git ls-files \| wc -l` scope=`sf/`] | Sizes the readable surface of each tree. `PINNED` holds no directory outside `software/`; `SF@HEAD` adds `firmware/` (§1.2) |
| Tracked Python modules | 21 [COUNT n=21 predicate=`git ls-files '*.py' \| wc -l` scope=`fv2/`] | 42 [COUNT n=42 predicate=`git ls-files '*.py' \| wc -l` scope=`sf/`] | The host-side comparison in §2 and §4.1 runs over these files. Whole-tree *line* totals carry no count token here: reproducing one needs `xargs`, which the `map-00 §1.4.4` whitelist excludes, so a line figure could not be re-run by the harness |
| Working-copy state | clean at the pin, so an `fv2/` anchor describes the recorded commit exactly (`map-00 §2.2`) | dirty: two tracked files modified and an untracked `sf/software/server.py`, so an `sf/` anchor may describe the checkout rather than the commit (`map-00 §2.2`) | One measure in §4.1 is affected: the `SF@HEAD` print-site count differs by one between the checkout and the commit, and §4.1 states both |
| Role in this map (`scope.md` O7) | *What Squid's integration actually works against today.* | *What the fluidics system has become.* | This is the framing decision, not an inference from the code. It is why a `PINNED` claim is never treated as historical background: `PINNED` is the tree the shipped `SQUID-SIDE` facade is written against |

**The method that established ancestry.** Ancestry was not inferred from the matching package layout,
and it was not inferred from the remote addresses — which point the wrong way. It was established by
running git's own ancestry test inside the `fluidics/` checkout, which holds both commits as objects:
`git merge-base --is-ancestor 79c29140… 25ce11b…` exits `0`, and `git merge-base 79c29140… 25ce11b…`
returns `79c29140…` itself, meaning the older commit *is* the merge base rather than merely sharing
one with the newer.
[EXECUTED: `git merge-base --is-ancestor`, `git merge-base` and `git rev-list --count` over the two
commits, plus `git log -1 --format` and `git rev-parse HEAD` in each tree and `git remote get-url
origin` in `fluidics/`; each a read-only local object or config read, no network, no application code
executed, permitted because ancestry, tip metadata and the remote address cannot be read off a file
in either tree]

That local test proves descent within this working copy. It does **not** by itself prove the two
*remotes* are the same repository, because a local clone can hold objects from more than one remote.
The remote question was closed separately, once, by the authorised query recorded as `scope.md` O8 —
see §1.4.

**A size figure in the evidence base disagrees with the tree, and neither is preferred here.** This
feature's evidence base sizes the `PINNED` tree at 26 files and 4,228 lines. The re-derived tracked
count above is 27 files. The two are reconcilable by arithmetic — 27 tracked paths less the
dotfile `fv2/.gitignore` gives 26, and the tracked line total less that dotfile and less the four
sample-data files gives exactly 4,228 — but the predicate that produced the evidence-base figures is
not stated there, so the reconciliation is a reconstruction rather than a verification. Per `map-00`'s
source-conflict rule the disagreement is recorded rather than silently resolved in favour of either
side. `FLA-F-001`
Carried as `FLA-U-037` in `map-08 §1`.

### 1.2 Structural asymmetries, and what they make unverifiable

**Target scope: BOTH.**

The asymmetries below bear directly on what a reader can verify, and one of them is the reason this map
is dual-target rather than single-target.

- **Firmware.** `SF@HEAD` carries a Teensy 4.1 firmware tree of 18 tracked files
  [COUNT n=18 predicate=`git ls-files 'firmware/*' | wc -l` scope=`sf/`], entered at
  `sf/firmware/controller_teensy41.ino:84-93` (`setup()` then `loop()`), with per-peripheral drivers
  beside it — `sf/firmware/RheoLink.h:52` (rotary-valve command enum), `sf/firmware/TTP.h:25` (disc-pump
  register map), `sf/firmware/SLF3X.h:42` (flow-sensor signal flags). `PINNED` carries none.
  [ABSENT: predicate=`git ls-files | grep -c 'firmware/\|\.ino$\|\.cpp$\|\.h$'` returns `0` scope=`fv2/`]
- **Automated test suite.** `SF@HEAD` carries 25 tracked paths under `software/tests/`
  [COUNT n=25 predicate=`git ls-files 'software/tests/*' | wc -l` scope=`sf/`], of which the unit and
  integration modules carry real assertions — `sf/software/tests/unit/control/test_config.py:46`,
  `sf/software/tests/integration/test_merfish_operations.py:7` — over fixtures that include the legacy
  JSON and CSV inputs of the migration path (`sf/software/tests/fixtures/legacy_sequences.csv:1-2`).
  `PINNED`'s two files under `software/tests/` are assertion-free hardware scripts that construct a
  controller and print (`fv2/software/tests/demo.py:6`, `fv2/software/tests/startup.py:10`).
  [ABSENT: predicate=`git ls-files | grep -c 'test_.*\.py$\|conftest\.py$'` returns `0` scope=`fv2/`]
- **CI.** Neither tree carries a pipeline definition, so a claim about either tree is backed by no
  machine-enforced gate. One token per tree, because a `scope=` field holds a single path:
  [ABSENT: predicate=`git ls-files | grep -ci '\.github/\|\.gitlab-ci\|\.circleci/\|workflow'` returns `0` scope=`fv2/`]
  [ABSENT: predicate=`git ls-files | grep -ci '\.github/\|\.gitlab-ci\|\.circleci/\|workflow'` returns `0` scope=`sf/`]
- **Packaging and dependency metadata.** The asymmetry here is narrower than the file inventory
  suggests. `SF@HEAD` adds `sf/software/pyproject.toml:1-2`, but both of its lines configure pytest
  (`[tool.pytest.ini_options]`, `testpaths`); it declares no project, no dependencies, and no build
  backend. `PINNED` adds no such file. So the packaging asymmetry is a *test-runner*
  configuration, and the dependency set of each tree — `pandas`, `pyserial` and `PyQt5` among them — is
  discoverable in both only from import statements.
  [ABSENT: predicate=`git ls-files | grep -c 'setup\.py$\|setup\.cfg$\|requirements.*\.txt$\|Pipfile$\|poetry\.lock$'` returns `0` scope=`fv2/`]
  [ABSENT: predicate=`git ls-files | grep -c 'setup\.py$\|setup\.cfg$\|requirements.*\.txt$\|Pipfile$\|poetry\.lock$'` returns `0` scope=`sf/`]

**The consequence, stated explicitly because later artifacts build on it: any claim about the
host-to-firmware protocol contract is host-side-only when made from `PINNED`.** The `PINNED` tree
holds the host's side of the wire — the opcode table at `fv2/software/fluidics/control/_def.py:42` and
the packet assembly at `fv2/software/fluidics/control/controller.py:85-87` — and nothing that receives
it.
So from `PINNED` a reader can verify what the host *sends* and what byte layout it *expects back*, and
cannot verify what the microcontroller does with either. Claims of that second kind are verifiable
only from `SF@HEAD`, and a claim so verified is a claim about `SF@HEAD`'s firmware, which is not the
firmware any `PINNED`-era deployment was running. Where a downstream artifact needs the firmware side,
it labels the claim `{SF@HEAD}` and inherits this limit.

One asymmetry runs the other way and is worth recording because it bounds the divergence rather than
widening it: the protocol layer itself did not move. Six files are byte-identical across the two
trees — `fluidics/control/_def.py` and the five `fluidics/control/tecancavro/*` modules — verified by
comparing `git hash-object` output pairwise rather than by reading them.
[EXECUTED: `git hash-object` (never with `-w`) on each of the six paths in both trees, blob hashes
compared pairwise; read-only, no object written, permitted because byte identity is not a claim any
single-file read can establish]

### 1.3 The state change made during scoping

**Target scope: SQUID-SIDE.**

`software/fluidics_v2/` was an empty, uninitialised submodule when this feature was scoped, so the
directory the facade's import path points at held no code (`scope.md` O5). Initialising the submodule
at its already-recorded pin populated it. The pin itself was not moved: the SHA in the parent index
before and after the initialisation is the `PINNED` commit of `map-00 §2.1`.

That initialisation **changed the importability of `software/control/fluidics.py`**. The module's
first executable statement of consequence is `sys.path.append("fluidics_v2/software")`
(`software/control/fluidics.py:6`), followed by nine `from fluidics…` imports
(`software/control/fluidics.py:8-16`). With the submodule empty, that path resolved to a directory
holding no `fluidics` package and the import chain raised `ModuleNotFoundError`; with it populated at
the pin, each of the nine names resolves. The change is a property of the working copy, not of any
commit — no tracked parent-repository content was edited to produce it.

**The gate that kept the build green beforehand is `RUN_FLUIDICS`, declared `False` at
`software/control/_def.py:1262`.** The facade is not imported at module scope anywhere; both import
sites are guarded by that flag — `software/control/gui_hcs.py:107-108` and
`software/control/microscope.py:63-66`, the latter binding `Fluidics = None` on the else branch. With
the flag `False` the failing import was never reached, so an empty submodule produced no import error
at start-up and the breakage stayed latent. This matters beyond the scoping anecdote: the same flag is
what keeps the §2 runtime incompatibility latent today.

_The reachability of this gate from other components, and the rest of the configuration-gate surface,
belong to the orchestration and integration artifacts; this section records only the gate that FR-2.2
names._

### 1.4 The lineage correction to the evidence base

**Target scope: BOTH.**

Reconnaissance inferred the successor relationship from local ancestry and from the matching package
layout. One authorised remote query, performed once during scoping and recorded as `scope.md` O8,
replaced that inference with a verified determination and corrected the consequence drawn from it. The
correction has four points.

1. **The two remotes are the same repository, established by remote query rather than by local
   ancestry.** Both carry `refs/heads/main` at the identical commit
   `25ce11b537f4dab49855c54dd2604ad839c1b949`, with further branches matching SHA for SHA. The
   distinction matters because §1's local ancestry test cannot establish this: a single clone can hold
   objects fetched from more than one remote, so descent inside `fluidics/` is consistent with two
   distinct upstreams.
   [EXECUTED: the single authorised read-only `git ls-remote` against both fluidics remote addresses,
   performed once during scoping and recorded as `scope.md` O8; cited here, not re-run, and not
   re-runnable for the remainder of this feature under NFR-4.1]
2. **The address recorded at `.gitmodules:3` is therefore not stale — only the pin is.** That address
   resolves to `main` at the same commit the `SF@HEAD` checkout holds. Advancing the submodule to the
   current fluidics code is a matter of moving the recorded SHA; the recorded address already points at
   the tree that holds it.
3. **The framing carried in this feature's evidence base — that closing the gap involves changing the
   submodule URL and re-pinning — is superseded, and is registered as `FLA-E-001` in `map-08 §2` with
   `Propagation ban = yes`.** No artifact in this deliverable asserts it, in either the descriptive or
   the remediation voice. What the correction removes is one half of a two-part remediation story; what
   it leaves is point 4.
4. **The facade rewrite remains necessary and is unchanged by this correction.** The five
   incompatibility points of §2.1 are properties of the `SQUID-SIDE` facade against `SF@HEAD` contracts.
   None of them is a function of which address the submodule records, so correcting the address question
   to "no change needed" leaves each of the five exactly as it was. §2.6 states the consequence.

Carried as `FLA-U-038` in `map-08 §1`.

_Provenance: `recon-fluidics.md` §1.1, §1.4; `recon-fluidics-v2.md` §12, §12b; `scope.md` O5, O7, O8; the working tree at the revisions of `map-00 §2.1`._

---

## 2. Compatible at import time, incompatible at runtime

### 2.0 The central finding

**Target scope: SQUID-SIDE against SF@HEAD.**

The `SQUID-SIDE` facade `software/control/fluidics.py` is written against `PINNED` contracts. Against
`SF@HEAD` it is **compatible at import time and incompatible at runtime**. The two halves of that
sentence are established by different evidence and fail in different ways, which is why they are stated
separately.

**Import time: satisfied.** The facade appends one path (`software/control/fluidics.py:6`) and then
issues nine `from fluidics…` imports (`software/control/fluidics.py:8-16`)
[COUNT n=9 predicate=`grep -c '^from fluidics' software/control/fluidics.py` scope=`software/control/fluidics.py`].
Each of the nine names is bound at `SF@HEAD`: `FluidController` / `FluidControllerSimulation`
(`sf/software/fluidics/control/controller.py:153`, `:743`), `SyringePump` / `SyringePumpSimulation`
(`sf/software/fluidics/control/syringe_pump.py:5`, `:169`), `SelectorValveSystem`
(`sf/software/fluidics/control/selector_valve.py:32`), `DiscPump`
(`sf/software/fluidics/control/disc_pump.py:4`), `TCMController` / `TCMControllerSimulation`
(`sf/software/fluidics/control/temperature_controller.py:8`, `:140`), `MERFISHOperations`
(`sf/software/fluidics/merfish_operations.py:6`), `OpenChamberOperations`
(`sf/software/fluidics/open_chamber_operations.py:5`), `ExperimentWorker`
(`sf/software/fluidics/experiment_worker.py:4`), and `CMD_SET`
(`sf/software/fluidics/control/_def.py:42`). No module was renamed, split, or removed across the 63
commits, so nothing in the import block signals that anything has changed.

**Runtime: broken in five independent places**, enumerated in §2.1. Independence is the load-bearing
word: repairing one leaves the other four, because they sit on four different contracts — the config
object's access idiom, the sequence container's type, the dispatch key's name, and the sequence model's
strictness.

**Where the first failure lands, and why it is not where the evidence base places it.** Construction
itself succeeds. `Fluidics.__init__` calls only `_load_config` (`software/control/fluidics.py:65`), which
does its own `json.load` (`:74-75`) and never reaches `SF@HEAD` code. Of the three hardware constructors
`_initialize_hardware` then calls, two carry an unchanged signature and one changed without reaching the
facade's call site:

- `FluidController.__init__(serial_number, use_cobs=True, log_measurements=False, debug=False)` is
  identical {BOTH} (`fv2/software/fluidics/control/controller.py:154` and
  `sf/software/fluidics/control/controller.py:154`), so the single-positional call at
  `software/control/fluidics.py:95` binds the same way.
- `SyringePump.__init__(sn, syringe_ul, speed_code_limit, waste_port, num_ports=4, slope=14, debug=False)`
  is likewise identical (`fv2/software/fluidics/control/syringe_pump.py:12` and
  `sf/software/fluidics/control/syringe_pump.py:12`), and the facade passes it four keyword arguments
  (`software/control/fluidics.py:96-101`).
- `TCMController.__init__` **did change, and the change is not signature-preserving.** `PINNED` declares
  `(self, sn, baud_rate=57600, timeout=0.5)`
  (`fv2/software/fluidics/control/temperature_controller.py:10`); `SF@HEAD` declares
  `(self, sn, channels=2, tolerance_celsius=1.0, stabilization_timeout_seconds=300, baud_rate=57600, timeout=0.5)`
  (`sf/software/fluidics/control/temperature_controller.py:16-17`), inserting `channels` at position 2
  and shifting `baud_rate` and `timeout` two places right. What survives is narrower than signature
  stability: the facade's own call site is unaffected, because it passes one positional argument
  (`software/control/fluidics.py:108`) and the three inserted parameters are keyword-defaulted. A caller
  that had passed `baud_rate` positionally would now be setting `channels`. §4.2 records the behavioural
  half of the same change; this is its interface half, and the two are consistent.

[INFERENCE] The first failure in the lifecycle is therefore at `software/control/fluidics.py:115`, in `_initialize_control_objects`, where the raw dict is handed to `SelectorValveSystem`, whose `__init__` immediately does attribute access on it (`sf/software/fluidics/control/selector_valve.py:38`), so the exception is `AttributeError` on a `dict` (basis: `software/control/fluidics.py:115` and `sf/software/fluidics/control/selector_valve.py:38` plus Python's attribute-lookup semantics on `dict`; NFR-4 forbids running either tree, so nothing executed confirms it). That is point (a) of §2.1. The other four points sit further down the same lifecycle and are reached only once the one above it is repaired, which is what makes them independent rather than sequential.

That is **not** the `TypeError: 'FluidicsConfig' object is not subscriptable` that one determination in
this feature's evidence base names: that determination assumes the facade holds a `FluidicsConfig`, and
it never does, because it calls neither `SF@HEAD` loader.
[ABSENT: predicate=`rg -c -e 'config\.load_config' -e 'convert_legacy_config' -e 'sequences\.load_sequences'`
scope=`software/control/fluidics.py`] `FLA-E-004`

### 2.1 The five incompatibility points

**Target scope: SQUID-SIDE facade against SF@HEAD, in each row below.**

| Point (a–e) | Facade anchor | SF@HEAD anchor | Failure mode | Mechanical? | Why no supported path |
|---|---|---|---|---|---|
| **(a) Config object — subscripted `dict` versus attribute access on a model** | `software/control/fluidics.py:74-75` builds a plain `dict` by `json.load`; `:78-80`, `:95-99`, `:117` subscript it; `:115` passes it on unconverted | `sf/software/fluidics/control/selector_valve.py:11`, `:38`; `sf/software/fluidics/merfish_operations.py:12`; `sf/software/fluidics/open_chamber_operations.py:14-22` reach the config by attribute access on a `FluidicsConfig` | [INFERENCE] `AttributeError: 'dict' object has no attribute 'reagent_selection'`, raised inside `SelectorValveSystem.__init__` and reached from `software/control/fluidics.py:115` (basis: the two anchors in this row plus `dict` attribute-lookup semantics; not observed, NFR-4) | `yes` | — |
| **(b) Sequence container — `DataFrame` versus `list[dict]`** | `software/control/fluidics.py:131` builds a `DataFrame` with `pd.read_csv`; `:276` hands it to `ExperimentWorker` **synchronously on the calling thread**, before `:277-278` create and start the worker thread; the four ad-hoc builders at `:206-218`, `:223-235`, `:240-251` and the slices passed at `:265` and `:272` supply the same shape | `sf/software/fluidics/experiment_worker.py:27` calls `get_time_to_finish()` from `__init__`; that method at `:38-39` iterates `for seq in self.sequences` and subscripts `seq['type']`. The later run loop at `:65-66` iterates `enumerate(self.sequences)` and calls `seq.get('repeat', 1)` | [INFERENCE] First contact **for this point** is inside `ExperimentWorker.__init__`, not in the run loop — and it is reached only once point (a) is repaired, since `:115` fails earlier in the lifecycle. Iterating a `DataFrame` yields column *labels*, so `seq` is a `str` and `seq['type']` at `sf/software/fluidics/experiment_worker.py:39` raises `TypeError: string indices must be integers`. Because the construction at `software/control/fluidics.py:276` happens before the thread exists, the exception propagates to the caller on its own thread; it is not routed to the `on_error` callback (basis: the anchors in this row plus documented `pandas` iteration semantics — iterating a `DataFrame` yields its column labels; not observed, NFR-4) | `yes` | — |
| **(c) Dispatch key — `sequence_name` versus `type`** | `software/control/fluidics.py:140`, `:162`, `:208`, `:225`, `:242` carry a `sequence_name` field; `:156-174` validates against the `PINNED` name vocabulary | `sf/software/fluidics/merfish_operations.py:17` and `sf/software/fluidics/open_chamber_operations.py:26` both read `sequence['type']` before dispatching | [INFERENCE] `KeyError: 'type'` inside `process_sequence`, for a row of the shape the facade builds (basis: the facade anchors show no `type` field is written and the `SF@HEAD` anchors show it is read by subscript, not `.get()`; not observed, NFR-4) | `yes` | — |
| **(d) The `"Imaging"` sentinel row has no counterpart** | `software/control/fluidics.py:140` retains the sentinel in the frame, `:158` whitelists it, `:168-174` requires exactly one, `:146-153` uses its index to build the pre/post slices consumed at `:265` and `:272` | `sf/software/fluidics/sequences.py:65-76` is a discriminated union of seven members, none an imaging step; `:16` sets `extra="forbid"` on the shared base | [INFERENCE] The sentinel cannot be represented: no `type` literal matches it and the strict base rejects it as an unmodelled key, so the row is refused at validation instead of passed through, and the pre/post split that depends on its index has no equivalent (basis: the union membership and `extra="forbid"` anchors in this row plus documented pydantic discriminated-union and extra-field semantics; not observed, NFR-4) | `no` | The pre/post-imaging split is a `SQUID-SIDE` concept with no upstream counterpart, so there is nothing at `SF@HEAD` to configure or call. The union at `sf/software/fluidics/sequences.py:65-76` fixes the member set, `extra="forbid"` at `:16` closes the extra-key escape, and the string does not occur anywhere in the tree's Python [ABSENT: predicate=`rg -c 'Imaging' --glob '*.py'` returns no match scope=`sf/`]. Reintroducing it means new `SQUID-SIDE` structure — a local sentinel outside the models, or splitting one run into two calls — not a change of arguments |
| **(e) `use_ports` is consumed but unmodelled** | `software/control/fluidics.py:216` injects a `use_ports` column in `priming()` and `:233` in `clean_up()`, each holding a Python list per row; `:156-184` validates a fixed set of canonical columns, so nothing rejects it | `sf/software/fluidics/merfish_operations.py:30`, `:71`, `:88` and `sf/software/fluidics/open_chamber_operations.py:233`, `:252` read and act on `use_ports`; it is a field on no model (`sf/software/fluidics/sequences.py:15-62`) and `:16` sets `extra="forbid"` | [INFERENCE] A sequence dict carrying `use_ports` is rejected at validation, and one that comes through the validated loader can only yield `None` from `sequence.get('use_ports')`, so the facade's per-port filtering for Prime and Clean Up either fails validation or silently does nothing (basis: the absence of the field from the models and `extra="forbid"` at `sf/software/fluidics/sequences.py:16`, plus documented pydantic extra-field semantics; not observed, NFR-4) | `no` | The parameter is reachable at `SF@HEAD` only by bypassing the validated loader, which is what the facade does today — so the working behaviour depends on the bypass, not on a supported interface. `SF@HEAD` is internally inconsistent here: the operations layer consumes a parameter its own schema forbids [ABSENT: predicate=`rg -c 'use_ports'` scope=`sf/software/fluidics/sequences.py`], so there is no configuration, argument, or loader option that delivers it. Making it supported means adding the field to the models — an upstream schema change, not a facade change |

Two rows carry `Mechanical? = no`, and they are the two the evidence base establishes as such: (d) and
(e). `FLA-F-002`
`FLA-F-003`

The three `yes` rows are mechanical in a narrow sense worth stating, because "mechanical" is not
"small". Row (a) is mechanical because `SF@HEAD` ships the converter the facade would need and the
facade does not call it (`sf/software/fluidics/control/config.py:162-183`, with
`convert_legacy_config` at `:88`). Rows (b) and (c) are mechanical because the target shapes exist and
are constructible: a list of typed dicts keyed on `type`. Each still requires editing the facade.

### 2.6 What repointing the submodule would and would not settle

**Target scope: SQUID-SIDE.**

Stated as an observation, which is this artifact's whole register: **advancing the recorded pin is
necessary for the `SQUID-SIDE` facade to run against current fluidics code, and it is not sufficient.**
It is necessary because `sys.path.append("fluidics_v2/software")`
(`software/control/fluidics.py:6`) is relative to the process working directory and can resolve only
`software/fluidics_v2/software/`, so no `SQUID-SIDE` import path reaches the root `fluidics/` checkout
(§1). It is not sufficient because the five points of §2.1 are properties of the facade's own code —
its `json.load`, its `DataFrame` builders, its `sequence_name` vocabulary, its `"Imaging"` sentinel, its
`use_ports` column — and moving a recorded SHA changes none of them. Two of the five have no supported
path at `SF@HEAD` (§2.1 rows (d), (e)), so the gap is not closed by editing the facade alone either.

This artifact names the consequence and stops there. What the implied work would involve is in the
closing non-normative section, which is not owned by this feature.

_Provenance: `recon-fluidics.md` §1.2, §1.3, §1.4; `recon-fluidics-v2.md` §12, §12b; `scope.md` O7 and its central-finding section._

---

## 3. The four-point verification against PINNED

**Target scope: PINNED, except where a row names the `SQUID-SIDE` facade explicitly.**

This section is deliberately separate from §2. §2 is an analysis of what breaks against `SF@HEAD`;
this section is the **converse determination** — that the facade's contracts are the `PINNED` tree's
contracts — and it is reported as verified evidence rather than assumed from the fact that the
integration currently runs. Four points were put to the `PINNED` tree and four came back confirmed.
Each row's determination was additionally re-established here by reading the cited anchors, so the
`read` entries in the last column describe this artifact's own evidence, not a relayed conclusion.

| Point (1–4) | Determination | Anchor(s) | Evidence kind |
|---|---|---|---|
| **(1)** The `PINNED` worker requires a `pandas` `DataFrame` specifically, not merely a subscriptable sequence | `verified` | `fv2/software/fluidics/experiment_worker.py:38` and `:72` both iterate `self.sequences.iterrows()`; `:2` imports `pandas`; `:5` names the constructor parameter `df` and `:11` documents it as `df: DataFrame containing sequences`; rows are read by `Series` subscript, never `.get()` — `:39-45`, `:50`, `:73`, `:80`, `:82`. A `list[dict]` would satisfy the subscripts and would fail on `.iterrows()` | `read` |
| **(2)** The `PINNED` config layer is a raw `dict` reached by subscript, with no schema object anywhere | `verified` | Loading is bare `json.load` at `fv2/software/run_sequences.py:39-41` and `fv2/software/gui.py:30-32`, and on the `SQUID-SIDE` at `software/control/fluidics.py:74-75`. Consumers subscript it: `fv2/software/fluidics/control/selector_valve.py:10-11` (note the `str(valve_id)` cast, because JSON object keys are strings), `fv2/software/fluidics/merfish_operations.py:9-10`, `:36`, `fv2/software/fluidics/experiment_worker.py:42`. There is no `config.py` and no schema library in the tree — one token per predicate, each path rooted from the repository root so it resolves wherever it is run: [ABSENT: predicate=`ls software/fluidics_v2/software/fluidics/control/config.py` returns `No such file or directory` scope=`fv2/`] [ABSENT: predicate=`rg -c 'pydantic' software/fluidics_v2/` returns no match scope=`fv2/`] | `read` plus [EXECUTED: read-only `ls` and `rg` over the `PINNED` tree to establish the two absences, no network, no application code executed] |
| **(3)** The `PINNED` operations classes dispatch on `sequence_name`, and the `"Imaging"` sentinel works only because the facade routes around them | `verified` | Dispatch: `fv2/software/fluidics/merfish_operations.py:15` reads `sequence['sequence_name']`, `:28` and `:30` branch on its value, `:33` raises `ValueError` on anything else; `fv2/software/fluidics/open_chamber_operations.py:16` then `:25-33` and `:36` do the same. `"Imaging"` is not an accepted name in either class, so it would reach those `else` branches. It never does: the facade keeps the sentinel in the frame (`software/control/fluidics.py:140`), whitelists it in validation (`:158`), requires exactly one (`:168-174`), and splits the frame around its index (`:146-153`) so the sentinel row is in neither slice that `:265` and `:272` execute | `read` |
| **(4)** The `PINNED` tree accepts a `use_ports` key with nothing to reject it | `verified` | `fv2/software/fluidics/merfish_operations.py:21-24` reads it inside a nested bare `try/except` whose comment names the Squid widget as the source, passes it on at `:31`, and consumes it at `:70` and `:81`. Nothing validates it: the facade's `_validate_sequences` checks a fixed set of canonical fields (`software/control/fluidics.py:156-184`) [COUNT n=7 predicate=`grep -c '_validate_int_field(row' software/control/fluidics.py` scope=`software/control/fluidics.py`] and the `PINNED` CSV schema has no notion of an extra column to reject. `fv2/software/fluidics/open_chamber_operations.py:12-21` does not read it, and that class's `priming_or_clean_up` is a raising stub (`fv2/software/fluidics/open_chamber_operations.py:137-138`), so the facade's Prime and Clean Up paths are inert in Open Chamber mode irrespective of generation | `read` |

Taken together the four points support one determination, which is the reason this artifact leads the
set: **the staleness of the pin is what keeps the `SQUID-SIDE` integration functional.** The facade is
not accidentally compatible with `PINNED`; it is written to `PINNED`'s three now-superseded contracts —
raw-dict config, `DataFrame` sequences, and `sequence_name` dispatch with an out-of-band sentinel and an
unvalidated extra column. `FLA-F-004`

_Provenance: `recon-fluidics-v2.md` §12b; `recon-fluidics.md` §1.2, §1.3; the `PINNED` tree at the revision of `map-00 §2.1`._

---

## 4. The observability gap is invariant across the two generations

### 4.1 Invariance comparison

**Target scope: BOTH.**

The measures below were each re-derived by running its own predicate against the two trees in this
working copy, rather than carried from any other document. Where a figure differs from one in the evidence base, §1
records the disagreement.

| Measure | PINNED value | SF@HEAD value | `[COUNT …]` predicate | Anchor |
|---|---|---|---|---|
| `print()` call sites | 76 | 100 in the checkout, 99 at the recorded commit — the difference is the untracked `sf/software/server.py`, which contributes one site and is not part of commit `25ce11b537f4dab49855c54dd2604ad839c1b949` (`map-00 §2.2`) | [COUNT n=76 predicate=`rg -o --glob '*.py' '\bprint\(' \| wc -l` scope=`fv2/software/`] and [COUNT n=100 predicate=`rg -o --glob '*.py' '\bprint\(' \| wc -l` scope=`sf/software/`], with the commit-only figure [COUNT n=99 predicate=`rg -o --glob '*.py' --glob '!server.py' '\bprint\(' \| wc -l` scope=`sf/software/`] | The generations share a `print`-based log helper at the same line in both: `fv2/software/fluidics/control/controller.py:17` and `sf/software/fluidics/control/controller.py:17`. Density rose in two shared modules — `temperature_controller.py` 3 → 5 and `gui.py` 1 → 4 — and is unchanged in `controller.py` (6), `selector_valve.py` (2), `syringe_pump.py` (3), `disc_pump.py` (1), `merfish_operations.py` (1) and `open_chamber_operations.py` (1); the remaining rise is new modules `SF@HEAD` adds |
| `logging.getLogger` calls | 1 | 1 | [COUNT n=1 predicate=`rg -o --glob '*.py' 'logging\.getLogger' \| wc -l` scope=`fv2/software/`] and [COUNT n=1 predicate=`rg -o --glob '*.py' 'logging\.getLogger' \| wc -l` scope=`sf/software/`] | The same call in the same vendored driver at the same line in both: `fv2/software/fluidics/control/tecancavro/models.py:121` and `sf/software/fluidics/control/tecancavro/models.py:121`, creating logger `'XCaliburD'`. Neither tree configures a handler for it — one token per tree, each with a rooted path: [ABSENT: predicate=`rg -c -e 'logging\.basicConfig' -e 'dictConfig' -e 'fileConfig' software/fluidics_v2/software/` returns no match scope=`fv2/software/`] [ABSENT: predicate=`rg -c -e 'logging\.basicConfig' -e 'dictConfig' -e 'fileConfig' fluidics/software/` returns no match scope=`sf/software/`], so records emitted through it reach no sink either tree provides |
| Telemetry persistence | gated on a constructor parameter defaulting to `False`; enabled at 2 sites, neither a production entry point | gated identically; enabled at 2 sites, neither a production entry point | [COUNT n=2 predicate=`rg -o --glob '*.py' 'log_measurements\s*=\s*True' \| wc -l` scope=`fv2/software/`] and [COUNT n=2 predicate=`rg -o --glob '*.py' 'log_measurements\s*=\s*True' \| wc -l` scope=`sf/software/`] | Default `False` at `fv2/software/fluidics/control/controller.py:154` and `sf/software/fluidics/control/controller.py:154`; the CSV file and its header line are opened under the gate at `fv2/software/fluidics/control/controller.py:165-167` and `sf/software/fluidics/control/controller.py:165-167`; the per-packet writes sit under the same gate — `fv2/software/fluidics/control/controller.py:277` and `:300`, against `sf/software/fluidics/control/controller.py:279` and `:302`. The two enabling sites in each tree are the hardware scripts `fv2/software/tests/demo.py:6`, `fv2/software/tests/startup.py:10` and `sf/software/tests/hardware/demo.py:6`, `sf/software/tests/hardware/startup.py:10`. No production entry point passes it — not `gui.py`, not `run_sequences.py`, not the `SQUID-SIDE` facade, which constructs the controller with a single positional argument at `software/control/fluidics.py:95` |

The `print()` figure is the only one of the three that moves, and it moves **upward**. So on the axis
this feature exists to map, the 63 commits of §1 changed nothing that improves observability and made
the unstructured-output surface slightly larger.

### 4.2 What advancing the pin changes, and what it does not

**Target scope: BOTH.**

**Changes — correctness, not observability.** Each item is a behaviour that differs between the trees:

- **Valve moves become confirmed.** `sf/software/fluidics/control/selector_valve.py:18-25` sends,
  waits, reads the position back, and raises `RuntimeError` on a mismatch, using
  `get_current_position` at `:27-29`. `PINNED` sends and assigns without reading anything back
  (`fv2/software/fluidics/control/selector_valve.py:16-19`), and has no readback method
  [ABSENT: predicate=`rg -c -e 'get_current_position' -e 'get_mcu_status'` returns no match
  scope=`fv2/software/fluidics/control/selector_valve.py`].
- **The status call returns telemetry instead of a status integer.**
  `sf/software/fluidics/control/controller.py:208` blocks until a packet arrives and returns the
  recorded telemetry dict; `fv2/software/fluidics/control/controller.py:206` returns an execution-status
  integer and can return nothing. This is the change that makes the readback above possible.
- **The disc-pump aspirate becomes interruptible.** `sf/software/fluidics/control/disc_pump.py:21-24`
  waits on a `threading.Event` declared at `:8`, with `abort()` at `:13-16`;
  `fv2/software/fluidics/control/disc_pump.py:10-12` calls `time.sleep(time_s)`, which no abort can
  break into.
- **Abort becomes an `Event` rather than a self-clearing flag.**
  `sf/software/fluidics/experiment_worker.py:24-25` and `:60` use `threading.Event`;
  `fv2/software/fluidics/experiment_worker.py:24`, `:62` and `:64-66` use a boolean that
  `_check_abort` clears as it reads it.
- **Config gains a schema and a migration path.**
  `sf/software/fluidics/control/config.py:162-183` loads and validates, with
  `convert_legacy_config` at `:88` converting the `PINNED` JSON shape. `PINNED` has neither
  [ABSENT: predicate=`ls software/fluidics_v2/software/fluidics/control/config.py` returns `No such file or directory` scope=`fv2/`].
- **Temperature control gains output-enable control and a real stabilization wait.**
  `sf/software/fluidics/control/temperature_controller.py:76` and `:100` read and write the TEC
  output-enable register; the stabilization wait moves into
  `sf/software/fluidics/sequence_utils.py:8`, which checks each configured channel and raises on
  timeout. `PINNED` has no output-enable path [ABSENT: predicate=`rg -c 'TCSW'` returns no match
  scope=`fv2/software/`] and its stabilization logic sits inline at
  `fv2/software/fluidics/open_chamber_operations.py:141-152`, hard-coded to two channels.
- **An Open-Chamber primitive stops raising.**
  `sf/software/fluidics/open_chamber_operations.py:233` implements `priming_or_clean_up`;
  `fv2/software/fluidics/open_chamber_operations.py:137-138` raises `OperationError` unconditionally.

**Does not change — observability.** Each item holds identically in both trees:

- **The `print()` surface does not shrink.** 76 → 100 (99 at the commit), per §4.1's first row.
- **Logger creation stays at one inert logger,** at the same line of the same vendored driver in both
  (`fv2/software/fluidics/control/tecancavro/models.py:121`,
  `sf/software/fluidics/control/tecancavro/models.py:121`), with no handler configured in either tree
  (§4.1, row 2).
- **Telemetry persistence stays gated and unenabled in production,** default `False` at
  `fv2/software/fluidics/control/controller.py:154` and
  `sf/software/fluidics/control/controller.py:154` (§4.1, row 3).
- **No logging framework is adopted by either tree** — no configuration call of any kind. One token per
  tree, each with a rooted path, so each half is independently re-runnable:
  [ABSENT: predicate=`rg -c -e 'logging\.basicConfig' -e 'dictConfig' -e 'fileConfig' software/fluidics_v2/software/` returns no match scope=`fv2/software/`]
  [ABSENT: predicate=`rg -c -e 'logging\.basicConfig' -e 'dictConfig' -e 'fileConfig' fluidics/software/` returns no match scope=`sf/software/`].
- **The protocol layer is byte-identical,** across the six files of §1.2, so nothing about how the wire
  is driven — and therefore nothing about what a wire-level record would contain — differs between the
  generations.

**The decoupling, stated as the consequence FR-4.1 asks for: the question of advancing the recorded pin
and the question of fluidics observability are independent.** Advancing it buys correctness — confirmed
valve moves, interruptible waits, validated config, working temperature control, one fewer raising stub —
but "buys correctness" needs one qualification, because part of what it buys is that faults which
previously passed silently now **raise**. A valve that lands on the wrong port raises `RuntimeError`
(`sf/software/fluidics/control/selector_valve.py:23-24`) where `PINNED` recorded the requested position
and carried on (`fv2/software/fluidics/control/selector_valve.py:16-19`); a stabilization wait that times
out raises `OperationError` (`sf/software/fluidics/sequence_utils.py:30-35`); a malformed config is
rejected at load rather than subscripted into a `KeyError` later
(`sf/software/fluidics/control/config.py:162-183`). At the level of a running experiment that is a
behaviour change, not a pure gain: a run that would have finished while delivering the wrong fluid
becomes a run that stops. A fault that was silent becomes a fault that halts the run, and that is a
change a deployment has to be ready for.

What advancing the pin does **not** buy is observability: the print surface is larger, the logger count
is unchanged, telemetry stays behind an unenabled gate, and no framework is introduced on either side. A reader deciding whether to
advance the pin is therefore deciding a correctness question, and a reader deciding how to instrument
fluidics gets the same answer whichever generation is deployed.
`FLA-F-005`

_Provenance: `recon-fluidics-v2.md` §12 and its logging sub-section, §9; `recon-fluidics.md` §2.7; the two trees at the revisions of `map-00 §2.1`._

<!-- NON-NORMATIVE:BEGIN owner=deferred-fluidics-remediation -->
## 5. Non-normative — not owned by this feature

Owner: `deferred-fluidics-remediation`. This owner names no existing feature: fluidics-correctness
remediation has no owning specification yet, and this feature does not become its owner by describing
it. Nothing in this block is a requirement, target, or recommendation of this feature. It exists so that
§1.4 and §2.6 can state their consequences without stating work.

- Bringing the `SQUID-SIDE` facade onto current fluidics code **would involve** two separable pieces.
  Moving the recorded pin **would require** no change to the submodule URL — §1.4 point 2 and
  `FLA-E-001` in `map-08 §2` record why — only a new SHA in the parent index; and the facade
  **would require** rewriting against the contracts of §2.1, which is the part no re-pinning reaches.
- Of the five points in §2.1, three **would involve** calling interfaces that already exist at
  `SF@HEAD` — the config loader, a list of typed dicts, and `type`-keyed dispatch.
- The remaining two **would require** work with no `SF@HEAD` counterpart to call. Re-homing the
  pre/post-imaging split **would involve** new `SQUID-SIDE` structure, since the sentinel cannot be
  modelled under the strict schema. Restoring per-port filtering for Prime and Clean Up **would
  involve** an upstream schema change, because the parameter the operations layer consumes is a field
  on no model.
- Either sequencing decision — advancing the pin first or rewriting the facade first — **would involve**
  a window in which one side is ahead of the other, which is a question for whichever feature takes
  ownership.
<!-- NON-NORMATIVE:END -->
