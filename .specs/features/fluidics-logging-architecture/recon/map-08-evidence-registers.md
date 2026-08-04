# Fluidics & Logging Architecture Map — Evidence Registers

Two registers that make statements *about the evidence base* rather than about the code: the unknowns
register (`§1`) and the errata register (`§2`). Both are **append-only** — a later wave adds rows and
never renumbers or deletes one, so an identifier cited from another artifact stays valid
(`map-00 §1.5`).

Conventions are `map-00 §1`: path roots and anchor form (`§1.3`), target labels (`§1.2`), notation
tokens (`§1.4`), the `FLA-` identifier scheme (`§1.5`). Neither register attributes itself to a tree,
because its subject is the evidence base; a cell whose claim *is* about a tree carries a brace target
token in place of a section scope line.

---

## 1. Unknowns register

One row per unresolved question the evidence base left open, plus the questions this pass raised.
`Disposition` records what became of each (FR-22.1): `carried-forward` (still open), `resolved`
(closed by new evidence), `superseded` (the premise the question rested on no longer holds). Four
columns are conditional, and the condition is always the disposition:

| Column | Populated when, and with what |
|---|---|
| `Resolution evidence` | `Disposition = resolved` — an anchor or an `[EXECUTED: …]` token, never an inference (FR-22.2, NFR-6). `—` otherwise |
| `Superseded by` | `Disposition = superseded` — a `scope.md O<n>` reference, an `FLA-E-###`, or an anchor. `—` otherwise |
| `What would resolve it` | `Disposition = carried-forward` — the concrete check or evidence that would close it. `—` otherwise |
| `Obtainability` | `Disposition = carried-forward` — one of `in-scope`, `blocked:NFR-4` (needs a live or simulated run), `blocked:NFR-4.1` (needs a further remote query), `blocked:out-of-repo` (needs information the repository does not hold). `—` otherwise |

**Source-numbering convention.** `recon-logging.md` §9 and `recon-fluidics-v2.md` §13 print their own
numbers, and a row cites the number the source prints. `recon-fluidics.md` §4 is an **unnumbered
bullet list**; its bullets are numbered **1–6 in document order**, and each such row additionally
carries `Source key`, the bullet's first six words, so the mapping survives a re-reading that has no
printed numbers to fall back on (R5). `Source key` is `—` on rows drawn from the two numbered
sections.

**Splitting, never merging (NFR-6).** One source item may expand into several rows, each citing the
same `Source`: `recon-fluidics-v2.md` §13 item 2 bundles four sub-questions about the MCU-side wire
contract and item 10 bundles three unread areas of the `SF@HEAD` tree; `recon-logging.md` §9 item 5
bundles two platform semantics and item 9 bundles a field question and a call-site question;
`recon-fluidics.md` §4 item 2 splits into the snapshot the authorised remote query settled and the
forward-looking question it cannot. Two source items never share a row. That asymmetry is why FR-22's
verification is `≥` the baseline rather than `=` it.

**New unknowns (FR-22.3).** A question raised while authoring carries the `new:` prefix in `Source`,
so "carried forward from the evidence base" versus "raised while authoring" is a substring test. This
artifact allocates the `FLA-U-###` namespace (`map-00 §1.5`), so a question surfaced here takes its
identifier directly; the placeholder form exists for artifacts that cannot allocate, and emitting one
here would leave a residue for the terminal placeholder check to find.

**Baseline re-derivation (NFR-1.3, R5).** The baseline is the number of source items in the three
uncertainty sections. Predicate: *a source item is a top-level list marker inside one of the three
sections* — `^[0-9]+. ` in the two numbered sections, `^- **` in the unnumbered one. The figure is
re-derived here rather than carried from the design's arithmetic:

- `recon-logging.md` §9 —
  [COUNT n=10 predicate=`rg --no-line-number -A 28 '^## 9\. Uncertainties' .specs/features/fluidics-logging-architecture/spec-memory/recon-logging.md | rg -c '^[0-9]+\. '` scope=`.specs/features/fluidics-logging-architecture/spec-memory/recon-logging.md`]
- `recon-fluidics.md` §4 —
  [COUNT n=6 predicate=`rg -c '^- \*\*' .specs/features/fluidics-logging-architecture/spec-memory/recon-fluidics.md` scope=`.specs/features/fluidics-logging-architecture/spec-memory/recon-fluidics.md`]
- `recon-fluidics-v2.md` §13 —
  [COUNT n=10 predicate=`rg --no-line-number -A 28 '^## 13\. Uncertainties' .specs/features/fluidics-logging-architecture/spec-memory/recon-fluidics-v2.md | rg -c '^[0-9]+\. '` scope=`.specs/features/fluidics-logging-architecture/spec-memory/recon-fluidics-v2.md`]
- the three sections in one pass —
  [COUNT n=26 predicate=`rg --no-line-number --no-filename -A 28 -e '^## 9\. Uncertainties' -e '^## 13\. Uncertainties' -e '^## 4\. Could not verify' .specs/features/fluidics-logging-architecture/spec-memory/recon-logging.md .specs/features/fluidics-logging-architecture/spec-memory/recon-fluidics.md .specs/features/fluidics-logging-architecture/spec-memory/recon-fluidics-v2.md | rg -c -e '^[0-9]+\. ' -e '^- \*\*'` scope=`.specs/features/fluidics-logging-architecture/spec-memory/recon-*.md`]

The re-derived baseline is **26**, and the arithmetic is `10 + 6 + 10 = 26`. The fourth token is not
that sum restated: it is an independent single count over the same population, so the figure 26 is
reproduced by one predicate rather than only by adding three. The reduction from each section's
enumeration to its figure is set out in `checks/selfcheck-task-07.md` §A, in a form that holds whether
or not a two-stage predicate is executable. The baseline agrees with the figure `design.md` §4.2
states; the agreement is an outcome of this derivation, not an input to it — the predicate was fixed
first and the count read off it.

The register below carries **45** rows, which exceeds the baseline because six source items split and
eleven questions are new. Two of the eleven were raised while authoring this artifact; the other nine
were raised in `map-01`…`map-06` and appended here by the findings-register pass, which is the task
that allocates identifiers for questions a first-wave artifact could not number itself. Appending
never renumbers: `FLA-U-001`…`FLA-U-036` are untouched and the nine continue the sequence.

The `recon-*.md` filenames appear in the `predicate=` and `scope=` fields above, in the `Source`
column below, and on this section's provenance line — the three positions in which a report may be
named (`map-00 §1.7`, and the `enum:` worked example of `§1.4.2`). No claim in this artifact
takes a report as its object.

**The register.** One row per unknown, each citing the source item it comes from. Complete with
respect to the enumeration and population stated in the token below, not asserted exhaustive.
[PREDICATE-COMPLETE: predicate=`enum:recon-logging.md §9 items 1-10; recon-fluidics.md §4 items 1-6 in document order; recon-fluidics-v2.md §13 items 1-10` scope=`the source items of the three uncertainty sections, plus questions raised while authoring and marked with the new: prefix`]

| ID | Source | Source key | Question | Disposition | Resolution evidence | Superseded by | What would resolve it | Obtainability | Refs |
|---|---|---|---|---|---|---|---|---|---|
| `FLA-U-001` | `recon-logging.md §9 item 1` | — | Are the pinned tree's logger usage, sinks and telemetry knowable from this checkout? | `superseded` | — | `scope.md O5` | — | — | — |
| `FLA-U-002` | `recon-logging.md §9 item 2` | — | Does `software/control/fluidics.py` fail to import because the submodule directory is empty? | `superseded` | — | `scope.md O5` | — | — | — |
| `FLA-U-003` | `recon-logging.md §9 item 3` | — | What handlers are attached to the worker logger at an arbitrary moment in a live Squid process? | `carried-forward` | — | — | Observing the handler stack in a running Squid process rather than in the replica the conclusion was derived from | `blocked:NFR-4` | — |
| `FLA-U-004` | `recon-logging.md §9 item 4` | — | Which directories does `platformdirs` resolve for the `("squid", "cephla")` arguments on a target machine? | `carried-forward` | — | — | Calling `platformdirs.user_log_path` with those arguments on each target platform | `blocked:NFR-4` | — |
| `FLA-U-005` | `recon-logging.md §9 item 5` | — | Does `pythonw.exe` discard the watchdog's records on a Windows instrument, as its documented semantics imply? | `carried-forward` | — | — | Running the watchdog under `pythonw.exe` on a Windows instrument and checking whether records survive | `blocked:NFR-4` | — |
| `FLA-U-006` | `recon-logging.md §9 item 5` | — | Does systemd capture the process's stderr into journald under the unit file a deployment actually installs? | `carried-forward` | — | — | The deployed unit file plus journald output on that host; no unit file is present in the repository | `blocked:out-of-repo` | — |
| `FLA-U-007` | `recon-logging.md §9 item 6` | — | Does any test in `software/tests/` assert the log message strings that `analyze_acquisition_logs.py` matches by regex? | `carried-forward` | — | — | A static read of `software/tests/` for the analyzer's regex literals | `in-scope` | — |
| `FLA-U-008` | `recon-logging.md §9 item 7` | — | How large does `acquisition.log` grow on a long run, and is 25 launch-generations adequate retention? | `carried-forward` | — | — | Log-size and retention data from a deployed instrument over a representative run | `blocked:out-of-repo` | — |
| `FLA-U-009` | `recon-logging.md §9 item 8` | — | Is the `fluidics/` subproject the renamed successor of `fluidics_v2` rather than a fork or a vendored copy? | `resolved` | `[EXECUTED: the one read-only git ls-remote this feature is authorised to rely on, recorded at scope.md O8; both fluidics remotes report refs/heads/main at 25ce11b537f4dab49855c54dd2604ad839c1b949, which is the commit the SF@HEAD label binds]` | — | — | — | — |
| `FLA-U-010` | `recon-logging.md §9 item 9` | — | Is the `XCaliburD` debug log ever enabled on a deployed instrument? | `carried-forward` | — | — | Whether a deployment sets the `debug` flag and calls `initDebugLogging` on its own copy of the module | `blocked:out-of-repo` | — |
| `FLA-U-011` | `recon-logging.md §9 item 9` | — | Does any committed call site invoke `initDebugLogging` (`sf/software/fluidics/control/tecancavro/models.py:118`)? | `carried-forward` | — | — | A static read across both trees for callers of `initDebugLogging` | `in-scope` | — |
| `FLA-U-012` | `recon-logging.md §9 item 10` | — | Are buffered records lost when the acquisition worker is stopped with `terminate()`? | `carried-forward` | — | — | Observing the log tail across a `terminate()` on a running worker | `blocked:NFR-4` | — |
| `FLA-U-013` | `recon-fluidics.md §4 item 1` | That SF@HEAD's `fluidics/` tree is byte-identical | Is the `fluidics/` checkout's tracked content identical to its upstream remote? | `resolved` | `[EXECUTED: the same authorised read-only git ls-remote recorded at scope.md O8; Cephla-Lab/Squid-Fluidics reports refs/heads/main at 25ce11b537f4dab49855c54dd2604ad839c1b949, the commit the SF@HEAD label binds, so the tracked content matches upstream main — the working-tree delta beyond that commit is recorded at map-00 §2.2]` | — | — | — | — |
| `FLA-U-014` | `recon-fluidics.md §4 item 2` | That `Alpaca233/fluidics_v2`'s current remote state matches | Does `Alpaca233/fluidics_v2`'s `refs/heads/main` match the `SF@HEAD` commit, closing the rename `INFERENCE` this bullet carried? | `resolved` | `[EXECUTED: the authorised read-only git ls-remote recorded at scope.md O8; Alpaca233/fluidics_v2 reports refs/heads/main at 25ce11b537f4dab49855c54dd2604ad839c1b949, identical to the Cephla-Lab head and to the SF@HEAD commit]` | — | — | — | — |
| `FLA-U-015` | `recon-fluidics.md §4 item 2` | That `Alpaca233/fluidics_v2`'s current remote state matches | Have the two remotes' ref sets stayed in step since the `scope.md` O8 snapshot? | `carried-forward` | — | — | A further remote query, which NFR-4.1 does not permit beyond the single one O8 records | `blocked:NFR-4.1` | — |
| `FLA-U-016` | `recon-fluidics.md §4 item 3` | Any runtime behaviour. No hardware and | Do the dynamic claims in the evidence base hold when the code runs? | `carried-forward` | — | — | A hardware or simulation run with the dynamic claims instrumented | `blocked:NFR-4` | — |
| `FLA-U-017` | `recon-fluidics.md §4 item 4` | Whether the `SSCX_QTY = 0` out-of-bounds | Do the `SSCX_QTY = 0` out-of-bounds reads misbehave on real firmware? | `carried-forward` | — | — | Execution on the Teensy target with those reads instrumented | `blocked:NFR-4` | — |
| `FLA-U-018` | `recon-fluidics.md §4 item 5` | Which config file is deployed. `FLUIDICS_CONFIG_PATH` | Which fluidics config does a deployed instrument load through `software/control/_def.py:1263`? | `carried-forward` | — | — | The contents of the `merfish_config/` directory on a deployed instrument, absent from this checkout | `blocked:out-of-repo` | — |
| `FLA-U-019` | `recon-fluidics.md §4 item 6` | Whether the GUI is the only | Does a production driver other than the GUI reach the fluidics stack, such as `run_sequences.py` invoked out of band? | `carried-forward` | — | — | How a deployment launches the fluidics stack, which the repository does not record | `blocked:out-of-repo` | — |
| `FLA-U-020` | `recon-fluidics-v2.md §13 item 1` | — | Which rotary valve model is fitted on the instrument? | `carried-forward` | — | — | The marking on the deployed valve or a vendor identification; the host names none and the pinned commit carries no firmware | `blocked:out-of-repo` | — |
| `FLA-U-021` | `recon-fluidics-v2.md §13 item 2` | — | Is the host-to-MCU packet padded, and to what length? | `carried-forward` | — | — | A static read of `sf/firmware/controller_teensy41.ino`, readable under `scope.md` O7; it answers `SF@HEAD`, and the pinned commit carries no firmware to compare against | `in-scope` | — |
| `FLA-U-022` | `recon-fluidics-v2.md §13 item 2` | — | Is `MCU_CMD_LENGTH = 15` enforced firmware-side? | `carried-forward` | — | — | A static read of `sf/firmware/controller_teensy41.ino`, readable under `scope.md` O7; it answers `SF@HEAD` alone | `in-scope` | — |
| `FLA-U-023` | `recon-fluidics-v2.md §13 item 2` | — | Does the firmware validate any field of a received command, given that the host appends no checksum? | `carried-forward` | — | — | A static read of the command-dispatch path in `sf/firmware/controller_teensy41.ino` under `scope.md` O7 | `in-scope` | — |
| `FLA-U-024` | `recon-fluidics-v2.md §13 item 2` | — | What does byte 4 of the host-to-MCU packet, named `MCU_interal_program`, mean? | `carried-forward` | — | — | A static read of the firmware's use of that byte in `sf/firmware/controller_teensy41.ino` under `scope.md` O7 | `in-scope` | — |
| `FLA-U-025` | `recon-fluidics-v2.md §13 item 3` | — | Is `RUN_FLUIDICS` enabled on any deployed instrument, given that `software/control/_def.py:1262` sets it false and is overridden per machine? | `carried-forward` | — | — | The per-machine configuration override on a deployed instrument | `blocked:out-of-repo` | — |
| `FLA-U-026` | `recon-fluidics-v2.md §13 item 4` | — | Does the file named at `software/control/_def.py:1263` exist on any deployment? | `carried-forward` | — | — | A directory listing from a deployed instrument | `blocked:out-of-repo` | — |
| `FLA-U-027` | `recon-fluidics-v2.md §13 item 5` | — | Are the `xcaliburd_debug.log` and `~/Downloads` CSV paths enabled in the field by a locally modified copy? | `carried-forward` | — | — | The deployed copy of the two modules, which may differ from the committed one | `blocked:out-of-repo` | — |
| `FLA-U-028` | `recon-fluidics-v2.md §13 item 6` | — | Do the statically identified defects actually fail at runtime? | `carried-forward` | — | — | A run of the four named control paths with the failures observed | `blocked:NFR-4` | — |
| `FLA-U-029` | `recon-fluidics-v2.md §13 item 7` | — | Does any deployment construct `Microscope` with fluidics enabled and no Qt GUI, making the null-callback crash reachable? | `carried-forward` | — | — | Which entry points a deployment uses; the GUI path builds the widget whenever fluidics is enabled | `blocked:out-of-repo` | — |
| `FLA-U-030` | `recon-fluidics-v2.md §13 item 8` | — | Does a caller reached through Qt signal indirection invoke `Fluidics.get_syringe_pump_volume()` (`software/control/fluidics.py:127`)? | `carried-forward` | — | — | A static read of the Qt signal connections in `software/control/` for an indirect call | `in-scope` | — |
| `FLA-U-031` | `recon-fluidics-v2.md §13 item 9` | — | Which of the two sample configs corresponds to the deployed one? | `carried-forward` | — | — | The deployed config file, which was not located in this checkout | `blocked:out-of-repo` | — |
| `FLA-U-032` | `recon-fluidics-v2.md §13 item 10` | — | What do the registries and `get_included_sequences` in the unread remainder of `sf/software/fluidics/sequences.py` do? | `carried-forward` | — | — | A static read of the unread remainder of that module | `in-scope` | — |
| `FLA-U-033` | `recon-fluidics-v2.md §13 item 10` | — | What does the body of `sf/software/server.py` do beyond its docstring and endpoint list? | `carried-forward` | — | — | A static read of the module body | `in-scope` | — |
| `FLA-U-034` | `recon-fluidics-v2.md §13 item 10` | — | What does the `SF@HEAD` test suite assert? | `carried-forward` | — | — | A static read of `sf/software/tests/` | `in-scope` | — |
| `FLA-U-035` | `new:map-08 §1` | — | Does `software/control/fluidics.py` import successfully against the pinned tree now that the submodule is checked out? | `carried-forward` | — | — | An import of the facade against the pinned submodule, which is a run rather than a read | `blocked:NFR-4` | — |
| `FLA-U-036` | `new:map-08 §2` | — | Do further anchors in the evidence base carry a round line offset like the two `§2` records? | `carried-forward` | — | — | A resolution pass over the anchors the three reports cite, comparing each against the tree | `in-scope` | — |
| `FLA-U-037` | `new:map-01 §1` | — | Which predicate and scope produced the evidence base's 26-file and 4,228-line figures for the `PINNED` tree, given that the tree holds 27 tracked paths? | `carried-forward` | — | — | The predicate the figures were derived from, which the report does not state and the repository does not record | `blocked:out-of-repo` | `map-01 §1` |
| `FLA-U-038` | `new:map-01 §1.4` | — | Do the branches present on one fluidics remote and not the other — `flow-cell-temperature-controller`, `tec-output-enable`, `tec-output-use-tcsw` — carry fluidics changes not reachable from `main` at the `SF@HEAD` commit, and would advancing the pin therefore miss them? | `carried-forward` | — | — | A further remote query reading those three refs, which NFR-4.1 does not permit beyond the single one `scope.md` O8 records | `blocked:NFR-4.1` | `map-01 §1.4` |
| `FLA-U-039` | `new:map-02 §4.1` | — | Is the untracked HTTP server module at `sf/software/server.py` deployed anywhere, making it a real telemetry consumer? | `carried-forward` | — | — | Which files a deployment installs beyond the tracked content of the checkout the `SF@HEAD` label binds | `blocked:out-of-repo` | `map-02 §4.1` |
| `FLA-U-040` | `new:map-03 §2.4` | — | Does the deployed `./merfish_config/MERFISH_config.json` declare the same keys and values as the two sample configs in the pinned tree, and in particular does it declare a `temperature_controller` section? | `carried-forward` | — | — | The contents of the deployed configuration directory, which this checkout does not hold | `blocked:out-of-repo` | `map-03 §2.4` |
| `FLA-U-041` | `new:map-03 §2.4` | — | Which machine `configuration*.ini` is present in the working directory on the instrument, and does it set `run_fluidics` and `fluidics_config_path` to the values the two tracked machine files use? | `carried-forward` | — | — | The machine configuration file a deployed instrument loads at startup, which is not among the tracked machine files | `blocked:out-of-repo` | `map-03 §2.4` |
| `FLA-U-042` | `new:map-04 §5.3` | — | Is the external script a `WorkflowRunner` cycle is expected to launch intended to drive the same fluidics hardware as the in-process facade, or a physically separate fluidics system? | `carried-forward` | — | — | Which hardware a deployment's workflow script reaches, which the repository does not record and no committed script names | `blocked:out-of-repo` | `map-04 §5.3` |
| `FLA-U-043` | `new:map-05 §6.4` | — | Does any deployed cached configuration file actually set `[GENERAL] enable_memory_profiling`, given that no cached config is present in the tree? | `carried-forward` | — | — | The cached configuration file on a deployed instrument, which is written at runtime and is not tracked | `blocked:out-of-repo` | `map-05 §6.4` |
| `FLA-U-044` | `new:map-05 §6.4` | — | On a `fork`-default platform, does the `JobRunner` child's inherited rotating handler in fact write to `main_hcs.log` concurrently with the parent, and does either process's `doRollover()` rename the file under the other? | `carried-forward` | — | — | Observing both processes' writes and a rollover on a `fork`-default platform, which is a run rather than a read | `blocked:NFR-4` | `map-05 §6.3`; `map-05 §6.4` |
| `FLA-U-045` | `new:map-06 §1.1` | — | Does the bypass register need a separate key for the one fluidics diagnostic that targets stderr rather than stdout, given that `fluidics-print-to-stdout` is named for a stream that site does not use? | `carried-forward` | — | — | A reading of the `map-05 §4` key vocabulary against the one stderr-targeting site, both of which are already anchored in this deliverable | `in-scope` | `map-06 §1.1` |

Two rows are `superseded` and three `resolved`; the remaining 40 are `carried-forward`. Of those 40,
12 are `in-scope`, 9 need a run (`blocked:NFR-4`), 17 need information the repository does not hold
(`blocked:out-of-repo`), and 2 need a further remote query (`blocked:NFR-4.1`). Nothing was
marked `resolved` by inference: each of the three carries an `[EXECUTED: …]` token for the single
authorised remote query, and the two `superseded` rows name `scope.md` O5, which changed the state
their premise rested on rather than answering them.

The two `blocked:out-of-repo` rows the scoping decisions single out — which fluidics config is
deployed (`FLA-U-018`, `FLA-U-031`) and whether fluidics is enabled on any instrument
(`FLA-U-025`) — stay carried-forward: `scope.md` places deployment state outside this feature, so no
in-repository check closes them.

_Provenance: recon-logging.md §9; recon-fluidics.md §4; recon-fluidics-v2.md §13._

---

## 2. Errata register

NFR-10.1 routes a defect **in the evidence base** here rather than to the findings register: where a
reconnaissance report states something the tree contradicts, or something that was true when written
and has since stopped being true, the row belongs to this register. `Kind` separates the three cases:
`wrong` (the tree contradicts it), `stale` (true when written), `internal-conflict` (two
evidence-base claims disagree and the tree settles neither). A conflict is never settled by
preferring one report (NFR-10); it is settled against the tree by re-resolving anchors and
re-deriving counts, each of which is a read.

No row here carries `Kind = internal-conflict`, so no row needs a companion finding and this artifact
mints no `FLA-F-###`. Each adjudication below was made first-hand against the working tree, apart
from the three rows whose content is fixed in advance and transcribed.

**Transcribed rather than re-derived.** `FLA-E-001` is fixed by requirements (FR-2.3): the
remediation framing at `recon-fluidics.md` §1.4 was superseded by the remote query recorded at
`scope.md` O8, which shows that the pin alone is stale. `FLA-E-002` and `FLA-E-003` were adjudicated
externally against the tree and are transcribed here without re-derivation, their identifiers
allocated in ascending order after `FLA-E-001`.

**`Report` vocabulary is not widened.** It holds one of the three reconnaissance reports. A count or
attribution slip in `scope.md` or in `design.md` is therefore not an erratum of this register — it is
reported to that document's owner. Two arose around this pass and are recorded at
`spec-memory/note-to-spec-owners-count-slips.md`: `scope.md` O8's branch count, already corrected by
the scope owner, and `design.md` R1's attribution of the opcode claim to two sections of
`recon-fluidics-v2.md` where the phrase occurs once,
[COUNT n=1 predicate=`rg -c 'exactly 4 opcodes' .specs/features/fluidics-logging-architecture/spec-memory/recon-fluidics-v2.md` scope=`.specs/features/fluidics-logging-architecture/spec-memory/recon-fluidics-v2.md`].
Neither is an `FLA-E-###`.

The same boundary excludes a third class: a defect in **this deliverable's own authoring** is not an
erratum either. An artifact whose predicate was declared over a wider scope than it executed over, for
instance, is repaired in that artifact and recorded in its self-check; the evidence base was not wrong,
the map was. This register is reserved for claims the three reconnaissance reports made.

**No population qualifier here, by design.** Errata are opened as they are found, so this section
makes no population claim, and `design.md` §2.14 lists it among the sites that deliberately carry no
`PREDICATE-COMPLETE` token. `§1` carries the one such token this artifact holds, in its `enum:` form
over the three source sections. The family is named without brackets here, per `map-00 §1.4`, so that
a check counting bracket occurrences does not read this denial as the very token it denies.

**Propagation bans.** Each row carries `Propagation ban = yes`: no artifact in this deliverable
restates the superseded claim as its own. For `FLA-E-002` and `FLA-E-003` the ban is additionally a
**literal** pattern, because each superseded anchor names a line that genuinely exists in a
17,156-line file
[COUNT n=17156 predicate=`wc -l software/control/widgets.py` scope=`software/control/widgets.py`],
so anchor resolution cannot catch a restatement. Those two superseded anchors are
transcribed **only** on their own rows, each on the same table row as its correcting anchor and the
`FLA-E-` identifier that makes the occurrence a citation rather than an assertion. The ban is on an
*unaccompanied* occurrence, not on the presence of the literal — NFR-10.1 requires an erratum to name
the claim it supersedes, so presence cannot be the offence. `FLA-E-001`'s banned phrase behaves the
same way and occurs on its row alone.

`FLA-E-005`, `FLA-E-006` and `FLA-E-008` supersede *figures* and `FLA-E-004` a *paraphrase*; none is a
distinctive string, so their bans are discharged by count reproduction and anchor resolution rather
than by a literal search. `FLA-E-007`'s superseded claim **is** a citable literal, and its row carries
the correcting literal and the identifier on the same line, so the accompaniment rule applies to it
unchanged. `FLA-E-009`'s superseded claim is a citable sentence, and it behaves the same way: the
absolute form appears on its own row and once at `map-05 §6.4`, where it is attributed to the evidence
base and immediately contradicted — a citation in both places, never an assertion, while the narrower
form `map-05 §6.4` asserts as its own is a different sentence and is not the banned one. `FLA-E-010`'s
superseded claim is a citable literal too, and its row observes the same accompaniment rule: the
superseded anchor appears on that row alone, beside the correcting anchor and the `FLA-E-` identifier,
and is written in the **bare** `<basename>:<line>` form NFR-1.1 exempts on an errata row. That form is
the right one here rather than a stylistic choice: a rooted path would *resolve*, since the file is
long enough, and a resolving citation of the wrong line reads as an endorsement of it. This paragraph
therefore describes the form without spelling it, which is the ban working on the artifact that
declares it. This artifact adds no pattern to the banned-literal list `design.md` fixes; it records
which of its rows would join that list were it extended.

| ID | Report | Section | Superseded claim | Correcting evidence | Kind | Propagation ban | Finding |
|---|---|---|---|---|---|---|---|
| `FLA-E-001` | `recon-fluidics.md` | `§1.4` | "change the submodule URL and re-pin" | `scope.md O8` — both remotes report `refs/heads/main` at the same commit, so the pin alone is stale and advancing it needs no change of address | `stale` | `yes` | `—` |
| `FLA-E-002` | `recon-fluidics.md` | `§3` | `log_callback` assignment at `widgets.py:9932` | `software/control/widgets.py:9931` — verified by grep: a single match in the file; the two reports citing `:9931` are correct {SQUID-SIDE} | `wrong` | `yes` | `—` |
| `FLA-E-003` | `recon-fluidics-v2.md` | `§8` | worker callbacks (`set_sequence_callbacks`) at `widgets.py:9096-9103` | `software/control/widgets.py:10096-10103` — verified by direct read; `:9096-9103` is a 1,000-line typo, and `recon-fluidics.md` §3's `:10096-10103` is correct {SQUID-SIDE} | `wrong` | `yes` | `—` |
| `FLA-E-004` | `recon-fluidics-v2.md` | `§12b item (2)` | the facade would raise `TypeError: 'FluidicsConfig' object is not subscriptable` against `SF@HEAD` | `software/control/fluidics.py:73-75` loads with a bare `json.load` and calls no `SF@HEAD` loader — [ABSENT: predicate=`rg -c -e 'config\.load_config' -e 'convert_legacy_config' -e 'sequences\.load_sequences' software/control/fluidics.py` scope=`software/control/fluidics.py`] — so the facade never holds a `FluidicsConfig` to subscript; the first lifecycle failure is instead an `AttributeError` on a `dict`, where the raw dict reaches `SelectorValveSystem.__init__` (`software/control/fluidics.py:115`, `sf/software/fluidics/control/selector_valve.py:38`) {SQUID-SIDE} | `wrong` | `yes` | `—` |
| `FLA-E-005` | `recon-fluidics-v2.md` | `§0 item 1` | 27 `print()` sites in the live control path, excluding `tests/` | 28, re-derived below in this section; the report's own §9 table total of 28 is the figure that holds {PINNED} | `wrong` | `yes` | `—` |
| `FLA-E-006` | `recon-fluidics-v2.md` | `§11` | "The production path uses exactly 4 opcodes", followed by a list of five names | five distinct opcodes at nine reference sites in each generation, re-derived below in this section against a 24-member `CMD_SET` — `fv2/software/fluidics/control/_def.py:42-67` {PINNED} and `sf/software/fluidics/control/_def.py:42-67` {SF@HEAD} | `wrong` | `yes` | `—` |
| `FLA-E-007` | `recon-fluidics.md` | `§1.3` item (e) | `use_ports` injected by the bridge at `software/control/fluidics.py:216` and `:234` | `software/control/fluidics.py:233` is the second injection site; `:234` carries no `use_ports` assignment, while the term is found twice in the same file — [COUNT n=2 predicate=`rg -c 'use_ports' software/control/fluidics.py` scope=`software/control/fluidics.py`] — so the absence at `:234` rests on a search that demonstrably reached the file. `recon-fluidics-v2.md` §12b item (4) has `:233` {SQUID-SIDE} | `wrong` | `yes` | `—` |
| `FLA-E-008` | `recon-logging.md` | `§1`, the double-prefix bullet; restated at `§8` item 3 | six doubled-prefix logger sites, and six named | `software/squid/filter_wheel_controller/cephla.py:11` is a further site arising from the same mechanism and named at neither place, and `software/squid/camera/utils.py:19` arrives by an explicit `"squid."`-prefixed literal the mechanism described does not cover, so the affected population is larger than the figure stated; `map-05 §1.3` carries the count token that re-derives it and enumerates each site {SQUID-SIDE} | `wrong` | `yes` | `—` |
| `FLA-E-009` | `recon-logging.md` | `§8` item 15 | "No declarative logging configuration exists at all" | `software/control/_def.py:1479-1485` overrides the memory-profiling constant declared at `software/control/_def.py:840` from a `[GENERAL]` key in the cached configuration file read at `software/control/_def.py:1477`, and that constant gates every `[MEM]` line, so one declarative key does change what the log contains; the narrower accurate form is stated at `map-05 §6.4` {SQUID-SIDE} | `wrong` | `yes` | `—` |
| `FLA-E-010` | `recon-fluidics-v2.md` | `§9`, the fourth bullet of `Notable individual sites` | `print("Temperature read callback failed")` at `temperature_controller.py:114` | `fv2/software/fluidics/control/temperature_controller.py:115` carries that call; `fv2/software/fluidics/control/temperature_controller.py:114` is the `except TypeError as ex:` that guards it. The bullet's other anchor is right — `fv2/software/fluidics/control/temperature_controller.py:80` is the call and `fv2/software/fluidics/control/temperature_controller.py:79` its `except` — so the slip is off-by-one on one of a pair, not a convention of citing the handler {PINNED} | `wrong` | `yes` | `—` |

**Cross-reference for the findings-register pass.** `FLA-E-004` is the erratum for the misattribution
`map-01 §2` surfaced while authoring, under the slug
`first-failure-mode-misattributed-in-evidence-base`. NFR-10.1 routes a wrongly established
evidence-base claim to this register, so that slug is errata-bound: the findings-register pass
resolves it to `FLA-E-004` and mints no `FLA-F-###` for it. `map-01`'s emission of a placeholder was
the action available to a Wave 1 artifact that cannot allocate an erratum, and is not a defect there.
No consequence in the code is claimed alongside the source error, so a companion finding is not
warranted; were one added later it would cross-reference this row rather than replace it.

**Two rows appended by the findings-register pass.** `FLA-E-008` and `FLA-E-009` were opened when that
pass collected the `FINDING` collection tokens of `map-01`…`map-06` and found two of them errata-bound rather
than defect-bound: `map-05 §1.3` and `map-05 §6.4` each state, in their own words, that the correction
is to the evidence base and not to the code. NFR-10.1 routes such a claim here, and a first-wave
artifact cannot allocate an erratum, so emitting a collection token was the action available to it. Both
rows **transcribe** an adjudication `map-05` had already made first-hand against the tree — the count
token and site enumeration of `§1.3`, and the override anchors of `§6.4` — rather than re-deriving one
here, and both are `Kind = wrong`, so the statement above that no row carries `Kind = internal-conflict`
holds unchanged and neither needs a companion finding. `map-07 §2.3` records the routing from the other
side. `FLA-E-008`'s companion *code* defect is `FLA-F-067`, the doubled-prefix naming itself, which is a
finding on its own footing; the erratum corrects only the figure.

**One row appended by the verification pass.** `FLA-E-010` was opened by the V8 adversarial read
(`design.md` §6, V10), which is where `design.md` §4.3 says a further instance would surface. It is the
`FLA-E-002` class — an anchor naming a line the tree holds but not the line the quoted construct sits
on — and it was found by reading each cited line rather than by resolving it, because a resolving
anchor is exactly what V2 cannot fault. The deliverable had already used the correcting anchor
throughout, at `map-06 §1.1` and `map-06 §2.1`; NFR-10.1 is what makes that silent correction
insufficient on its own, so the superseded claim is named here. `Kind = wrong`, so the statement above
that no row carries `Kind = internal-conflict` still holds and no companion finding is owed; no defect
in the code is claimed alongside it.

**`FLA-E-005` re-derived.** Excluding `tests/`, the pinned tree holds 28 `print()` call sites, not 27:
[COUNT n=28 predicate=`rg --glob '*.py' --glob '!**/tests/**' -o '\bprint\(' software/fluidics_v2/software/ | wc -l` scope=`fv2/software/`] {PINNED}.
The whole-tree figure of 76 that the same report states is unaffected, and its §9 per-file table sums
to the same 28.

**`FLA-E-006` settled by predicate, not by preference (NFR-1.3), and settled per generation.**
`CMD_SET` declares 24 opcodes in each tree —
[COUNT n=24 predicate=`rg --no-line-number -A 25 '^class CMD_SET:' software/fluidics_v2/software/fluidics/control/_def.py | rg -c '^  [A-Z_0-9]+ +='` scope=`fv2/software/fluidics/control/_def.py`] {PINNED}
and
[COUNT n=24 predicate=`rg --no-line-number -A 25 '^class CMD_SET:' fluidics/software/fluidics/control/_def.py | rg -c '^  [A-Z_0-9]+ +='` scope=`sf/software/fluidics/control/_def.py`] {SF@HEAD}.
Excluding `control/controller.py` — the encoder, whose dispatch chain carries each opcode as an
`if`/`elif` arm by construction and so cannot discriminate a used opcode from an unused one — and
excluding `tests/`, each tree references opcodes at nine sites:
[COUNT n=9 predicate=`rg -o --glob '*.py' --glob '!**/tests/**' --glob '!**/control/controller.py' 'CMD_SET\.[A-Z_0-9]+' --no-filename software/fluidics_v2/software/ | wc -l` scope=`fv2/software/`] {PINNED}
and
[COUNT n=9 predicate=`rg -o --glob '*.py' --glob '!**/tests/**' --glob '!**/control/controller.py' 'CMD_SET\.[A-Z_0-9]+' --no-filename fluidics/software/ | wc -l` scope=`sf/software/`] {SF@HEAD}.
The nine sites span the same five distinct opcodes in both trees:

| Opcode | `PINNED` sites | `SF@HEAD` sites |
|---|---|---|
| `CLEAR` | `fv2/software/gui.py:715`, `fv2/software/run_sequences.py:64` | `sf/software/gui.py:1100`, `sf/software/run_sequences.py:72` |
| `INITIALIZE_DISC_PUMP` | `fv2/software/fluidics/control/disc_pump.py:7` | `sf/software/fluidics/control/disc_pump.py:10` |
| `SET_PUMP_PWR_OPEN_LOOP` | `fv2/software/fluidics/control/disc_pump.py:11`, `:13`, `:17`, `:21` | `sf/software/fluidics/control/disc_pump.py:22`, `:25`, `:29`, `:34` |
| `INITIALIZE_ROTARY` | `fv2/software/fluidics/control/selector_valve.py:12` | `sf/software/fluidics/control/selector_valve.py:14` |
| `SET_ROTARY_VALVE` | `fv2/software/fluidics/control/selector_valve.py:18` | `sf/software/fluidics/control/selector_valve.py:20` |

Five distinct opcodes of 24 in each generation — the figure `scope.md` states, and one more than the
figure `recon-fluidics-v2.md` §11 states immediately before listing five names. That the two trees
agree on both the count and the identity of the five is itself worth recording: the opcode surface is
one of the properties the generation gap did **not** move, which is why the erratum is a plain
`Kind = wrong` about a figure rather than a claim that went stale between generations. The predicate
and its scope are what settle this, not a choice between sources; had the re-derivation come out at
the report's figure instead, the erratum would have been opened against `scope.md`'s owner rather than
recorded here.

**Adjudications that dissolved.** Three of the contradictions `design.md` R1 enumerates turn out not
to be contradictions. R1 requires that a dissolution be recorded with its evidence rather than
absorbed silently, and forbids fabricating a row to reach a count.

1. **The commented-out command/UID mismatch check.** `recon-fluidics.md` §2.2 gives the block's range
   as ending at line 324; `recon-fluidics-v2.md` §2 and §11 give it as ending at line 323. The two
   reports describe **different trees**. The block is
   `sf/software/fluidics/control/controller.py:311-324` {SF@HEAD}, running from the explanatory
   comment at `:311` through the closing triple quote at `:324`, and
   `fv2/software/fluidics/control/controller.py:311-323` {PINNED}, where the same block sits one line
   higher because the preceding flush counter differs. Both citations resolve, and each is right in
   its own tree. This is the failure mode the three path roots of `map-00 §1.3` exist to remove.
2. **The unbounded wait in `wait_for_completion`.** `recon-fluidics-v2.md` §0 item 2 and §2 cite
   `fv2/software/fluidics/control/controller.py:192-198` {PINNED}, the method from its `def` to its
   `return`; §5.2 cites `fv2/software/fluidics/control/controller.py:194-196` {PINNED}, the polling
   loop inside it. One tree, two granularities, both resolving — a difference of framing, not of
   fact.
3. **`SF@HEAD` `print()` totals.** `recon-fluidics-v2.md` §12's figure is the whole-tree total,
   [COUNT n=100 predicate=`rg --glob '*.py' -o '\bprint\(' fluidics/software/ | wc -l` scope=`sf/software/`] {SF@HEAD}.
   `recon-logging.md` §7d's fourteen-file enumeration sums to 37, which is the same tree with
   `tests/` excluded,
   [COUNT n=37 predicate=`rg --glob '*.py' --glob '!**/tests/**' -o '\bprint\(' fluidics/software/ | wc -l` scope=`sf/software/`] {SF@HEAD}.
   R1's own wording notes that the scopes differ; re-running both predicates confirms each figure
   over its own scope, and the fourteen per-file counts §7d lists match the tree one for one.

_Provenance: recon-fluidics.md §1.3, §1.4, §2.2, §3; recon-fluidics-v2.md §0, §2, §5.2, §8, §11, §12, §12b; recon-logging.md §7d._
