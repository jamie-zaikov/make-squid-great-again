# Verification report — `fluidics-logging-architecture`

**Scope.** The ten-class verification pass of `design.md` §6 over the ten-artifact deliverable
`spec-memory/map-00`…`map-09`. V1–V9 are scripted and were run by Task 13; V8's manual half and V10
are this pass. Every command below was read-only. Nothing was written outside
`.specs/features/fluidics-logging-architecture/spec-memory/`. No hardware, simulator, in-process run
or network access was used.

**This report is a supporting artifact.** It lives under `spec-memory/` and is not named `map-*.md`,
so it is outside the deliverable set and outside every check's glob. It is not linted by V4, not
scanned by V2, and not counted by V6.

**Read §2 first.** Two defects were found by the passes this report records, both repaired. Neither
was visible to any script, and one of them is the exact class the scripted anchor check cannot see by
construction.

---

## 1. Per-class final status

Set size at publication: **5,129 lines** over the ten artifacts (`wc -l`), up from 5,111 at the close
of Task 13 — the difference is this pass's two repairs. Every script was run from `/tmp`, so no result
depends on the caller's working directory.

| Class | Command | Verbatim summary line | Exit | Status |
|---|---|---|---|---|
| **V1** Existence and reachability | `python3 checks/v1_structure.py` | `Summary: PASS=12` | 0 | **pass** |
| **V2** Anchor resolution | `python3 checks/v2_anchors.py` | `Summary: PASS=8` | 0 | **pass** (resolution half; content half is V10 below) |
| **V3** Predicate reproduction | `bash checks/v3_predicates.sh` | `Summary: PASS=338 FAIL=0 SKIPPED(enum: form, routed to V5)=5 SCOPE-GRAMMAR=0 POPULATION-SCOPE=5` | 0 | **pass** |
| **V4** Marker discipline (lints) | `python3 checks/v4_lint.py` | `Summary: ADVISORY=3, PASS=13` | 0 | **pass** — zero failures on every non-advisory rule; 3 advisory censuses adjudicated in §4 |
| **V5** Register completeness joins | `python3 checks/v5_registers.py` | `Summary: MANUAL=2, PASS=12` | 0 | **pass**, with the 2 `MANUAL` outcomes resolved by the read pass in §3 |
| **V6** Cross-reference and identifier resolution | `python3 checks/v6_refs.py` | `Summary: PASS=8` | 0 | **pass** |
| **V7** Vocabulary and blank-cell validation | `python3 checks/v7_tables.py` | `Summary: PASS=54` | 0 | **pass** (53 spec entries, 802 rows) |
| **V8** Internal consistency | `python3 checks/v8_facts.py` **plus** the adversarial read pass of §2 | `Summary: MANUAL=1, PASS=4` | 0 | **pass** — scripted half green; manual half found **1 defect**, repaired (§2.1) |
| **V9** Boundary and discipline | `bash checks/v9_boundary.sh` | `Summary: PASS=11 FAIL=0 ADVISORY=2` | 0 | **pass**, with one operator-caused exception recorded in full at §5 |
| **V10** Sampled content review | manual, over V2's deterministic sample | 10/10 sampled claims verified; **1 defect** found and repaired (§2.1) | — | **pass** (§6) |

### 1.1 The two lists design §6 requires, stated even though both are empty

- **Unresolved-anchor list: empty.** `PASS unresolved [n=0]: every anchor resolves to an existing
  file`, over **2,249 anchor tokens on 1,246 anchored claim lines** in 10 artifacts. Also
  `out-of-range [n=0]`. Three bare `filename:line` tokens exist and are all on errata rows, where
  NFR-1.1 permits naming a superseded claim; each carries an `FLA-E-` identifier on the same line.
  One sibling-spec shorthand (`map-00:550`, `operational-integrity/requirements.md`) resolves by the
  documented `design.md` §4.11/§2.13 fallback. `relocated-paths [n=0]`.
- **Predicate-mismatch list: empty.** `PASS=338 FAIL=0`. Five `enum:`-form
  `[PREDICATE-COMPLETE …]` tokens are routed to V5 rather than executed, as design §6 specifies. Five
  tokens carry a `scope=` that names a population in words; each is recorded as a **census, not a
  rule**, because its own predicate names the paths it searches (`SCOPE-GRAMMAR=0`,
  `POPULATION-SCOPE=5`).

### 1.2 Invariants re-confirmed on the final set

| Invariant | Confirmed by | Result |
|---|---|---|
| 37 site-carried `[PREDICATE-COMPLETE …]` instances at the 36 mandatory sites, none at an allowlisted no-claim site | V4 (k1) | **36/36 sites, 37/37 instances**, 0 stray |
| Distribution `map-02` 6 · `map-03` 5 · `map-04` 5 · `map-05` 14 · `map-06` 5 · `map-08` 1 · `map-09` 1; `map-01` and `map-07` none | token census outside fences and outside `map-00 §1.4` | exactly as stated |
| 0 `[FINDING:` / `[UNKNOWN:` collection tokens outside fenced specimens | V6 | **0** residue, 3 specimens skipped |
| Register row counts, dense from 001 | V6 | **112** findings · **45** unknowns · **10** errata |
| 0 dangling `FLA-*` citations, 0 duplicated identifiers | V6 | 444 citations all resolve; 167 identifiers, none duplicated |
| all 8 FR-21.1 mandatory classes populated in `map-07` | V5 (4) | 8/8 |
| the three root notes byte-identical across the operator relocation | V9 (b) | 6/6 recorded blob hashes re-derived identical |
| no file under `checks/` is referenced from any CI config, `Makefile`, `pyproject.toml` or repo documentation | `rg` over the repository excluding `.specs/**` | **zero references**; `.github/workflows/` and `software/pyproject.toml` exist and name none of the scripts |

The errata count moved from 9 to 10 in this pass. That is not a count being corrected to fit a
claim — a row was **added** (§2.2), and `map-00 §4.1`'s `[COUNT …]` token, which re-derives the figure
by predicate, was updated to match the register it counts. V3 reproduces it. No `[COUNT …]` token was
deleted anywhere in this pass and no register identifier was renumbered: `map-07` still ends at
`FLA-F-112`, `map-08 §1` at `FLA-U-045`, and `map-08 §2` now ends at `FLA-E-010`.

---

## 2. V8 manual half — the adversarial read pass

One read pass over the assembled set, hunting what a scripted repeated-fact comparison cannot see:
the same fact asserted with **different anchors**, a claim that drifted in meaning between artifacts,
and a number that agrees while measuring a different population.

**The scripted half is green and is not the interesting part.** `v8_facts.py` reports 106 distinct
`(predicate, scope)` facts, 6 asserted more than once, 4 of those spanning artifacts, **every
repetition agreeing**; 3 register row counts matching; 8 full SHAs with 4 abbreviations each
prefixing exactly one full SHA; and 176 distinct absence claims, none contradicted by a non-zero count
over the same predicate and scope. Its fifth family is reported `MANUAL` and never as a pass:

> `MANUAL   (5) same-claim-same-anchor: 'the anchor cited for a given named claim' cannot be grouped mechanically: recognising that two artifacts assert the SAME named claim is a semantic judgement. This family is the adversarial read pass of V8's manual half (Task 14), and is never a pass here`

### 2.1 Defect found — a wrong line that resolves, so V2 could not fault it

**`map-06 §1.1` and `map-06 §1.3` cited `sf/software/fluidics/control/selector_valve.py:17` as the
`SF@HEAD` valve-move `print()` site. That line is blank. The call is at `:19`.**

This is the same shape as the instance found and fixed during Wave 3 — three artifacts citing
`selector_valve.py:19` as a `print()` site when the `print()` is at `:17` and `:19` is
`self.position = port`. It is the mirror image of it: the **`PINNED` line number carried onto the
`sf/` path**, in a claim that names both generations side by side.

The two generations place the same two calls at different lines:

| | `fv2/…/selector_valve.py` | `sf/…/selector_valve.py` |
|---|---|---|
| valve init — `print(f"Selector valve id = {valve_id} initialized.")` | `:14` | `:16` |
| valve move — `print("open", self.id, port)` | `:17` | **`:19`** |
| (`sf`'s `:17`) | — | blank line |

`sf/…/selector_valve.py` is long enough that `:17` **resolves**, so V2 passed it — this is precisely
V2's stated limitation biting. V3 could not see it either: the claim is anchored, not counted, so no
predicate covers it. V4 saw a well-formed anchor. Only reading the cited line finds it.

**How it was found.** For every anchor in the set whose claim unit mentions `print()`, stdout, an
emission or a diagnostic, the cited line range was read and tested for an actual `print(` call.
208 such anchors were read; 72 land directly on a `print(`, and the remainder were triaged by hand
(most legitimately cite a guard, a default, a definition or a call site rather than the call itself).
One cited a blank line.

**Repair — the deliverable, not the check.** Both occurrences corrected to `:19`:

| Site | Was | Now |
|---|---|---|
| `map-06 §1.1`, the `Control-layer device diagnostics` row | `sf/…/selector_valve.py:17` in the valve-move slot | `sf/…/selector_valve.py:19` |
| `map-06 §1.3`, the `sys.stdout` destination claim | `sf/…/selector_valve.py:17` | `sf/…/selector_valve.py:19` |

**No erratum is owed for this one, and that was checked rather than assumed.** NFR-10.1 covers a
claim wrong *in the evidence base*. The evidence base has it **right**: `recon-fluidics.md` §2.7
item 1 cites `selector_valve.py:19` for this tree, and §5 cites `:19` again. `map-06` mis-transcribed
a correct source. `map-08 §2` states the boundary itself — "a defect in **this deliverable's own
authoring** is not an erratum either … repaired in that artifact and recorded in its self-check" — so
the repair is the anchor and the record is here and in `checks/selfcheck-task-14.md`.

**Every other anchor in the same claim was verified, not just the failing one.** All seven remaining
`{PINNED}` anchors and all seven remaining `{SF@HEAD}` anchors in the `map-06 §1.1` row land on a real
`print()` call: `fv2` `disc_pump.py:8`, `syringe_pump.py:18`, `:38`, `temperature_controller.py:57`,
`:80`, `:115`, `selector_valve.py:14`; `sf` `selector_valve.py:16`, `disc_pump.py:11`,
`syringe_pump.py:18`, `temperature_controller.py:92`, `:122`, `:209`, `sequence_utils.py:16`.

### 2.2 Conflict found inside the evidence base — `FLA-E-010`, appended

**`recon-fluidics-v2.md` §9 attributes `print("Temperature read callback failed")` to
`temperature_controller.py:114`. In the pinned tree `:115` carries that call; `:114` is the
`except TypeError as ex:` that guards it.**

The bullet gives two anchors for the two occurrences of one call, and the other is right — `:80` is
the call and `:79` its `except`. So this is an off-by-one on one of a pair, not a convention of citing
the handler.

**Why it is an erratum and not a framing difference.** `map-08 §3` records a genuine framing case —
the same method cited once from `def` to `return` and once as the loop inside it, "two granularities,
both resolving". This is not that: a single-line citation is attached to a quoted literal that sits on
the next line, which is `FLA-E-002`'s class exactly (`widgets.py:9932` for a call at `:9931`).

**Why it had to be recorded rather than quietly fixed.** The deliverable was already using the
correct anchor — `map-06 §1.1` and `map-06 §2.1` both cite `:115`. NFR-10.1 names that disposition as
the forbidden one: an evidence-base claim established as wrong is recorded "rather than propagating
the claim silently or **dropping it silently**". `design.md` §4.3 anticipates this pass specifically:
"any further instance the verification pass surfaces".

Appended as **`FLA-E-010`**, `Report = recon-fluidics-v2.md`, `Section = §9`, `Kind = wrong`,
`Propagation ban = yes`, `Finding = —`. `Kind = wrong` rather than `internal-conflict`, so no
companion `FLA-F-###` is owed and `map-08 §2`'s standing statement that no row carries
`internal-conflict` holds unchanged. No defect in the code is claimed alongside it. **No conflict in
this report is resolved by preferring one source over another**: this one is settled against the
working tree by reading the two lines.

The superseded anchor is written in the **bare** `basename:line` form on its own row, because a rooted
path would *resolve* and a resolving citation of the wrong line reads as an endorsement of it. That
choice interacted with the checks in a way worth recording: the paragraph explaining the row
originally spelled the bare literal in prose, and V2 correctly failed it —
`FAIL bare-filename-anchors [n=4]: … (bare filename, no errata identifier on the line)`. The
**artifact** was repaired, not the check: the paragraph now describes the form without spelling it.
That is the accompaniment rule working on the artifact that declares it.

### 2.3 What the pass looked for and did not find

Each of these was searched deliberately; an empty result is stated as empty.

| Hunted | Method | Result |
|---|---|---|
| **the same claim carrying a different anchor in another artifact** | every `map-07` finding row's `Anchor` tested against the artifact its `Refs` names; 14 of 112 do not echo the anchor verbatim, each read by hand | **no defect.** All 14 are a register citing one representative anchor where the detail site cites a different granularity, which `design.md` §4.1 permits. Four were verified line by line: `FLA-F-076` `acquisition_state.py:24` is `RUN_FILE_NAME = "run.json"`, the single fixed filename the finding is about; `FLA-F-078` `core.py:709` is the `track.csv` header string; `FLA-F-090` `analyze_acquisition_logs.py:134` is the wording-coupled regex; `FLA-F-091` `camera_photometrics.py:85-92` is the triple-quoted block holding the thread creation |
| **the valve-move print, the most-cited single fact in the set** | all seven sites citing it | **consistent.** `map-05 §3.1`, `map-05 §4`, `map-05 §5`, `map-06 §1.1`, `map-06 §1.3`, `map-06 §2.2`, `map-07 §2.2` (`FLA-F-081`, `FLA-F-107`) all cite `fv2/…/selector_valve.py:17`. Same claim, same anchor. The only two sites that gave an `SF@HEAD` counterpart are the two of §2.1 |
| **cross-generation anchor pairs that do not correspond** | 150 pairs where one artifact line anchors the same file basename in both trees; the cited text compared | **no defect.** 27 flagged by similarity, all triaged: most are claims whose whole point is that the two generations *differ* (e.g. `map-02 §2.1`'s readback row deliberately anchors "no readback" against "readback present"). Two apparent hits were artifacts of the instrument pairing the wrong two anchors on a multi-anchor line; both re-verified correct (`map-02 §2.0`'s contribution/pass-through pair, `map-06 §2.2`'s `cmd_uid` triple) |
| **a number that agrees while measuring a different population** | all 6 repeated `(predicate, scope)` groups | **none.** Each repetition is the same predicate over the same scope, so the same population by construction: `n=112` (`map-00`/`map-07`), `n=17156` (`map-04`/`map-08`), `n=55` (`map-05` ×2), `n=9` (`map-05` ×3), `n=28` and `n=37` (`map-05`/`map-06`) |
| **numbers that differ while measuring populations a reader would conflate** | the `print()` totals, the most likely place for it | **handled correctly by the deliverable.** 76/100 (whole tree) against 28/37 (excluding `tests/`) are different populations, and `map-08 §3` item 3 reconciles them explicitly by re-running both predicates over their own scopes. Separately, `76` appears as the `SF@HEAD` **tracked-file** count at `map-01 §1` and as the `PINNED` **print-site** count at `map-01 §4.1` — a numeral coincidence, not a conflict; V8(1) groups by `(predicate, scope)` and correctly does not merge them |
| **FR-4's invariance counts (sub-task 14.4)** | `map-01 §4.1`'s three measures re-derived against both trees | **all agree.** `print()` sites 76 / 100 (99 at the recorded commit); `logging.getLogger` 1 / 1; telemetry persistence gated `False` with 2 non-production enabling sites in each tree. The eight per-module densities also reproduce exactly: `controller.py` 6→6, `selector_valve.py` 2→2, `syringe_pump.py` 3→3, `disc_pump.py` 1→1, `merfish_operations.py` 1→1, `open_chamber_operations.py` 1→1, `temperature_controller.py` 3→**5**, `gui.py` 1→**4** |
| **a claim that drifted in meaning between artifacts** | read pass | **one phrase noted, no defect.** `map-05 §3.1` says the fluidics stdout sink appears "at the same call sites" in the sibling tree. That is true of the call *sites* and false of the line *numbers*, and it is the sentence under which the §2.1 slip was able to survive. It asserts nothing wrong, so it is recorded as an observation rather than repaired |

---

## 3. The three `MANUAL` outcomes inherited from Task 13, resolved

`checks/selfcheck-task-13.md` §8 records three outcomes that are Task 14's by construction. None was
treated as a pass there, and none is recorded as a pass here without the read.

### 3.1 V5 (2b) loss-source-population — **pass on the read**

> `MANUAL   (2b) loss-source-population [n=1]: 1 source section(s) whose population is not settled mechanically`
> `recon-fluidics-v2.md §9: highest cited bullet is 9 but the section holds 18 top-level list items {'-': 14, 'N.': 4} -- read §9 and record whether the uncited items are loss classes, or state the numbering convention in map-06 §2.1`

**Read.** `recon-fluidics-v2.md` §9 holds three sub-blocks, and its 18 top-level items are their sum:
`Notable individual sites` (5 `-` bullets), `What reaches a file` (4 `N.` items), and `What is lost`
(9 `-` bullets). `map-06 §2.1`'s `bullet <n>` indexes the **third** block, and the mapping is
one-to-one, in order, and complete:

| `§9` "What is lost" bullet | `map-06 §2.1` `Key` |
|---|---|
| 1 every MCU status packet | `mcu-status-frame-overwritten` |
| 2 every command's execution status | `command-execution-status-discarded` |
| 3 every valve-move confirmation | `valve-move-confirmation-never-produced` |
| 4 every exception traceback | `exception-detail-truncated-to-str` |
| 5 every syringe-pump command and response | `syringe-command-stream-inert` |
| 6 every auto-recovery event | `auto-recovery-replay-unrecorded` |
| 7 all timing | `operation-timing-never-recorded` |
| 8 correlation | `correlation-identifiers-never-emitted` |
| 9 standalone-GUI output | `standalone-gui-output-uncaptured` |

**The nine uncited items are not loss classes**, which is the question the check asks. Five are
`print()`-site descriptions, whose home is `map-06 §1.1`'s sink inventory, not the loss register; four
are `What reaches a file` — sinks that *do* persist, the opposite of a loss. FR-18's population is
loss, so their exclusion is correct rather than an omission.

**And the convention is already stated in the deliverable**, which resolves the check's second
branch: `map-06 §2.1`'s preamble reads "`bullet <n>` numbers the nine bullets of the first named
section's loss list, `item <n>` the three sinks the second named section enumerates, and `new:` marks
a loss class this pass raised." No edit was made. **(2b) is a check-side limitation, not an artifact
gap** — the check counts §9's top-level items across all three sub-blocks where the citation indexes
one of them, and no threshold repairs that. Recorded in §7 as such.

### 3.2 V5 (7b) sink-name set difference — **pass on the read; the difference is empty**

FR-17's source side is recon prose, so the names cannot be extracted mechanically. `(7a)` proves all
seven cited source sections appear in a `Source section` cell; the set difference is this read. All
five distinct sections were read in full: `recon-logging.md` §3a, §7c, §7d; `recon-fluidics.md` §2.7;
`recon-fluidics-v2.md` §9.

| Source section | Fluidics sinks it names | `map-06 §1.1` row |
|---|---|---|
| `recon-fluidics.md` §2.7 | `print()` to stdout (the primary mechanism) | Control-layer device diagnostics; Sequence dump; Timestamp-prefixed helper; Standalone entry-point output; Sequence-runner fatal-error line; Pump-discovery leftovers; Bridge port-name dump; HTTP service readiness line |
| | optional measurement CSV, gated `log_measurements=True` | Measurement CSV |
| | vendored Tecan debug log `xcaliburd_debug.log` | Tecan `XCaliburD` file logger |
| `recon-fluidics-v2.md` §9 | `getLogger('XCaliburD')` + `FileHandler` | Tecan `XCaliburD` file logger |
| | the squid-side mirror at `widgets.py:10276` | Bridge `log_callback` → Qt → `squid` logger |
| | the `print()` population (76 / 28) | the eight print rows above, plus Controller debug console dump |
| | `What reaches a file` 1 — `~/Downloads/…csv` | Measurement CSV |
| | `What reaches a file` 2 — `./xcaliburd_debug.log` | Tecan `XCaliburD` file logger |
| | `What reaches a file` 3 — operator-triggered export | Manual pane export |
| | `What reaches a file` 4 — squid's own logger | Bridge `log_callback` → Qt → `squid` logger |
| | the bridge's five prints (`fluidics.py:58-61`, `:88`) | Bridge worker-callback output; Bridge port-name dump |
| `recon-logging.md` §3a | Tecan XCalibur pump debug log | Tecan `XCaliburD` file logger |
| | uvicorn access/error log | uvicorn access and error records |
| | Fluidics status log export | Manual pane export |
| `recon-logging.md` §7c | four default worker-callback `print()` lambdas | Bridge worker-callback output |
| | `print(self.available_port_names)` | Bridge port-name dump |
| | `log_callback` → Qt signal → on-screen pane | On-screen fluidics status pane |
| | the mirror into `squid.FluidicsWidget` | Bridge `log_callback` → Qt → `squid` logger |
| | manual GUI export | Manual pane export |
| `recon-logging.md` §7d | `print()`-based throughout, 14 files | the print rows above |
| | the `XCaliburD` logger | Tecan `XCaliburD` file logger |
| | `server.py` uvicorn with no `log_config` | uvicorn access and error records |
| | `server.py`'s bare `print()` status line | HTTP service readiness line |

**Set difference source → inventory: empty.** Nothing named in the evidence base is missing from
`map-06 §1.1`.

The remaining `recon-logging.md` §3a sinks — console, main log, per-acquisition log, worker subprocess
log, GUI warning panel, Qt-signal handler, systemd journal — are **squid-side system** sinks, not
fluidics sinks, and belong to `map-05 §3` under FR-13. Their exclusion from `map-06 §1.1` is correct.

In the other direction, two of the 16 inventory rows carry `new:map-06 §1.1` as their source —
Controller debug console dump and Sequence-runner fatal-error line — which are sinks this pass's
authoring discovered. FR-17 requires the inventory to cover the evidence base, not to be limited to
it, so this direction is not a defect and the `new:` marker is what makes it auditable.

### 3.3 V8 (5) same-claim-same-anchor — **resolved by the read; one defect found**

The scripted half establishes that the 6 repeated `(predicate, scope)` groups agree on value. The
semantic family — does the same claim carry the same anchor everywhere, or does one site cite a
different line for the same fact? — is the adversarial read of §2, which found the
`selector_valve.py:17` defect (§2.1) and confirmed consistency everywhere else (§2.3).

---

## 4. The four advisory rules, with their recorded verdicts

`design.md` §6 fixes the count at **four**: V4 rule (i), V4's numeric-literal heuristic, V9(d)'s
imperative half, and V9(f)'s entropy hit. **These four are adjudicated by a human, not proven.** All
four have a written verdict; none is left open; an empty census is stated as empty rather than
omitted. The verdicts below are Task 13's, transcribed.

Two further rules — V4 (c) remediation vocabulary and V4 (k2) unqualified completeness word — are
**non-advisory** and are resolved not by a threshold but by a recorded adjudication in
`checks/lint-adjudications.tsv`: **13 entries, 2 for (c) and 11 for (k2)**, outcome distribution
(c) 2 `false-positive`; (k2) 6 `false-positive`, 5 `fixed-population`, and **0 `discovered-population`**.
Because none is `discovered-population`, `design.md` §2.14's mandatory-site table needs no new row and
the 36-site / 37-instance totals are untouched by the ledger. Ledger entries are keyed to a line
number, so an edit above a listed line re-opens the hit; this pass made no edit above one.

### 4.1 V4 rule (i) — target-scope and prose attribution

> `ADVISORY (i) target-attribution [n=39]: 39 section(s) in the five fluidics artifacts lack a scope line and carry unattributed claim lines -- human adjudication`
> `ADVISORY (i) prose-attribution [n=40]: 40 candidate prose attribution(s) -- rule (i)'s principal target, invisible to every other mechanical rule`

**Rule (i)'s principal adjudication target is prose attribution**, and that is the half that found
real defects rather than merely censusing them. A sentence attributing a generation in words — "in
either generation", "one generation … while the other …" — passes FR-1.4's banned-synonym list and
passes a brace-token grep, so it is invisible to every mechanical rule by construction.

**Half one — 39 sections, all accounted for:** 3 false positives where the section *does* carry an
accepted scope line the rule's regex cannot match because it is compound (`map-01 §2.0`, `§2.1`, `§3`);
5 where attribution is inherited from the parent `##` section's scope line (`map-04 §1.1`, `§1.2`,
`§2.1`, `§5.1`, `§5.2`); 2 outside the rule's obligation because they are NFR-5 quarantine blocks
carrying no claim of this feature (`map-01 §5`, `map-02 §5`); 27 where attribution is claim-level
throughout via a `{TARGET}` token or a `Target` column, and the units the rule counts as unattributed
are captions, column definitions, method notes, finding identifiers and separators rather than claims;
and **2 genuine defects, repaired** (`map-02 §3.2`, `map-03 §1.4`).

**Half two — 40 prose candidates, every one classified, three repaired:** 34 where an accepted
attribution form is present and the phrase restates it rather than performing it; 3 where `the pin`
appears in ordinary prose denoting the gitlink itself, which FR-1.4 permits; 1 where the sentence is
*about* the attribution (`map-02 §4.2`, "`Target` stays `BOTH`"); and **3 genuine prose attributions,
repaired** by replacing prose with the sanctioned brace token:

| Site | Was | Now |
|---|---|---|
| `map-01 §2.0` | "identical in both trees" | "identical `{BOTH}`" |
| `map-02 §3.2` | "overridden by a hardcoded literal **in one generation**" | "… `{PINNED}`" |
| `map-03 §1.4` | "There is no error taxonomy **in either generation**." | "There is no error taxonomy `{BOTH}`." |

`map-03 §1.4`'s was verbatim one of the examples `map-00 §1.2` names as invisible to every mechanical
rule. It is the clearest evidence in the pass that rule (i) earns its place as an advisory rule rather
than a censused one.

### 4.2 V4 numeric-literal-without-`[COUNT …]` heuristic

> `ADVISORY numeric-literal-heuristic [n=76]: 76 claim line(s) carry a bare numeral >= 2 with no [COUNT …] in the claim unit -- human adjudication`

One repair first, which is why the census is 76 and not 77: `map-08 §2`'s "a line that genuinely
exists in a 17,156-line file" was the one hit whose figure is a countable population with no token,
and a matching `[COUNT n=17156 …]` was added. V3 now reproduces both assertions of that figure and
V8(1) sees them agree.

All 76 remaining are assigned to exactly one class, every instance named in
`checks/selfcheck-task-13.md` §6.2, none left unadjudicated:

| Class | Verdict | Count |
|---|---|---|
| **N1** structural index — a numeral pointing into this deliverable's own numbering (bullet, row, step, rule, item, task, table) | a pointer, not a measurement; no population exists for a predicate to count, so no token is owed | 30 |
| **N2** source literal read at the cited anchor — a constant, baud rate, byte offset, timeout, return code, bound, speed code or unit factor quoted from the anchored line | anchored, not counted; the anchor is the evidence and V2 resolves it. A `[COUNT …]` here would count occurrences of a string, which is not what the sentence asserts | 26 |
| **N3** a figure an adjacent token or in-place arithmetic already carries, restated in prose one unit outside the check's claim unit | already qualified | 19 |
| **N4** a claim about the *inherited* tree | evidenced by `tree-baseline.md` §2's verbatim 32-entry capture and marked a capture-time figure by `map-00 §2.2`; not re-derivable, because the tree has since changed (§5) | 1 |

### 4.3 V9 (d) imperative half — census empty

> `ADVISORY (d) imperative half: 0 candidate file-edit instruction(s) outside a fence. Imperative mood over a file path is a judgement no regex settles, so the report records the adjudication rather than claiming FR-21.2 is mechanically proven`

**Verdict: nothing to adjudicate — 0 candidates.** Stated as empty rather than omitted. The
mechanical half of (d) is green and non-advisory: `PASS (d) no unified-diff signature`, no `@@ … @@`
line and no adjacent `--- `/`+++ ` pair. A bare `---` is markdown's own separator, used throughout the
deliverable, and is deliberately not tested — testing it would flag every artifact.

**FR-21.2 is not claimed mechanically proven.** The deliverable's non-prescriptiveness rests on this
empty census plus rule (c), whose two surviving hits are adjudicated in the ledger: `map-05 §1.3`,
where `fix` is the transitive verb "to settle a value", and `map-07 §1.1`, where a modal describes the
subject code's own intended semantics inside the definition of the `inverted-branch` finding class.

### 4.4 V9 (f) entropy hit — census empty

> `ADVISORY (f) secret VALUES: 0 hit(s) on map-07 forwarded rows, 0 across the set (tree-baseline.md is exempt and out of this glob by construction -- its 40-character hex blob hashes are secret-shaped by design). 0 secret-shaped NAME(s) … are required content under FR-21.3 and are not tested. Entropy heuristics false-positive, so a hit is adjudicated and recorded, never auto-failed and never silently dropped`

**Verdict: nothing to adjudicate — no forwarded row carries a value shape.** The rule tests value
shapes only: a ≥ 16-character base64 or hex literal following `=` or `:` or in quotes, a PEM
`-----BEGIN` header, or a known provider key prefix. A secret-shaped **name** such as an
environment-variable identifier is *required* content under FR-21.3 and is deliberately not tested — a
predicate keyed on name shapes would fail a correct row. `checks/tree-baseline.md` is exempt by
construction: the blob hashes V9(b) requires are 40-character hex, so a hit there is the check
misfiring on its own instrument.

---

## 5. V9 boundary check, and the operator-caused exception in full

> `PASS     (a) no out-of-feature delta: 32 baseline entries, 0 entry/entries new or changed, all under .specs/features/fluidics-logging-architecture/`
> `PASS     (b) 6 recorded blob hash(es) re-derived with 'git hash-object' (never -w) and identical`

V9(a) compares `git status --porcelain -uall` against the baseline at `checks/tree-baseline.md`,
captured by Task 1 before any deliverable line was written. `-uall` is mandatory, not stylistic: the
default `-unormal` collapses `.specs/` to one untracked entry, which would both fail the path test and
render the check vacuous by hiding every feature write. **Zero out-of-feature deltas exist**, so
nothing here is a violation. What follows is the adjudication design §6 requires of the 18 baseline
entries `git status` no longer reports.

### 5.1 The exception: the operator relocated three root notes after capture

**The operator deliberately moved `Data Flow.md`, `Error Recovery.md` and `Full Scheduling Stack.md`
into `research/` after `tree-baseline.md` was captured**, together with several other top-level notes,
and `.gitignore:25` now ignores `research/`. The operator confirmed the move was deliberate and the
new location permanent. It is documented at **`checks/tree-baseline.md` §7**, which states the delta,
the adjudication, and each consequence.

**The baseline was not re-captured.** `design.md` §6 forbids absorbing a delta that way, and
`tree-baseline.md` §7 gives the reason in its own words: rewriting the baseline to match a later
change would destroy the only evidence distinguishing "the feature touched something it does not own"
from "the operator reorganised their own notes". `tree-baseline.md` §1 still records `e34dec3d` as the
revision at capture. Both prohibitions hold and neither was approached.

**Nine affected citations were re-pointed and content-verified.** Three in `map-00-index.md` and six
in `map-04-squid-integration.md` predated the move; each was re-pointed to `research/` and each cited
line was verified to resolve at the new path **and to carry the content the claim asserts** — for
example `research/Full Scheduling Stack.md:7` is `## Layer 0 — WorkflowRunner` and `:82` is
`## Layer 1 — MultiPointWorker`, as cited. `map-09-reconciliation.md` was authored after the move and
already cites `research/…` throughout. V2 confirms the result: `relocated-paths [n=0]` — no anchor now
depends on the relocation.

**Byte identity was proven independently, not assumed.** V9(b) re-derived all six recorded blob hashes
with `git hash-object` (never `-w`, which would write to `.git/objects`), the three root notes
resolving under `research/<name>`, and found them **identical**. The bytes are the recorded bytes and
only the path moved. A mismatch would have been a genuine content change and a real finding; there was
none.

### 5.2 All 18 vanished baseline entries, adjudicated

| # | Entries | Cause | Adjudication |
|---|---|---|---|
| 11 | the eight root `.md` notes, `MICROSCOPE_COMMANDS.md`, `autofocus_qc.puml`, `in_situ_imaging.puml` | the operator moved them into `research/`, which `.gitignore:25` now ignores | **operator-caused**, recorded at `tree-baseline.md` §7. This feature wrote nothing outside its own directory |
| 1 | `.claude/settings.json` | `.gitignore:24` now ignores `.claude/` — the same operator `.gitignore` edit | **operator-caused.** The entry's own status code is unchanged (` M .gitignore`), so V9(a)'s predicate cannot see the edit; it is recorded here instead |
| 6 | this feature's `design.md`, `requirements.md`, `scope.md`, `tasks.md`, `input-data/README.md`, `spec-memory/README.md` | committed to the feature branch | **not a violation.** Every path is under `.specs/features/fluidics-logging-architecture/`, which is exactly what V9(a) permits |

The vanished list reads 18 rather than 17 because Task 13 repaired a substring match in the check: the
test asked `case "$CURRENT" in *"$bpath"*`, and
`?? …/tasks.md` is a substring of the still-reported `?? …/tasks.md.tmp-check`, so `tasks.md` was
silently treated as still reported. The clause's own predicate — entries **new or changed** — uses
exact comparison and was never affected, but the adjudication data must be complete, so the comparison
is now whole-path.

### 5.3 The rest of V9

`(c1)` `map-00`'s evidence-source list carries exactly one `git ls-remote` occurrence, inside an
`[EXECUTED: …]` token citing `scope.md` O8. `(c2)` all 5 occurrences across the set sit in a citation
position. `(c3a)` zero occurrences of `git fetch`, `git pull`, `git clone`, `git remote update`, `curl`
or `wget`. `(c3b)` 2 `http` URL occurrences, none in a fetch instruction. `(c4)` no remote name beyond
what O8 records. `(e1)` 3 `submodule url` mentions, each carrying `FLA-E-001` or inside `map-01`'s
quarantine fence, none asserting the URL must change. `(e2)` both seeded banned literals occur once
each, each accompanied by its correcting literal **and** an `FLA-E-` identifier.

---

## 6. V10 — sampled content review

**The sample is V2's, drawn deterministically by `checks/v2_anchors.py`, not drawn fresh here.** The
rule is *every k-th anchored claim in document order*, with `k` chosen as
`max(1, n // 10)` so the draw yields at least ten claims across the set. At publication
**n = 1,246 anchored claim lines** and **k = 124**, giving **10 claims** at ordinals
123, 247, 371, … (0-indexed `anchored_claims[k-1::k]`). Re-draw with:

```
cd /tmp && python3 <feature>/spec-memory/checks/v2_anchors.py     # look for: nfr-1-sample
```

`v2_anchors.py` prints the sample verbatim, so the draw is reproducible without this report.

**One caveat that makes the sample honest.** The sample is positional, not line-keyed. The
`FLA-E-010` row of §2.2 added one anchored claim line in `map-08`, which precedes `map-09` in document
order, so the tenth entry shifted one ordinal earlier: it was `map-09:463` (the `pythonw.exe` claim)
before the repair and is `map-09:460` after. **Both were verified**; the pre-repair entry is recorded
at 6.2 so the earlier draw is auditable too.

### 6.1 The final sample, with per-claim verdicts

For each: read the cited file at the cited line and confirm the source says what the claim asserts
(NFR-1); confirm inference is labelled with a basis where the claim is not directly readable from its
anchor (NFR-2); confirm target attribution is present and correct (NFR-3); confirm no evidence-base
conflict is resolved by preference (NFR-10).

| # | Sampled claim | Cited line reads | NFR-1 | NFR-2 | NFR-3 | NFR-10 |
|---|---|---|---|---|---|---|
| 1 | `map-02:37` — "the status read passes that flag in each tree" (`discard_buffer=True`), `fv2/…/controller.py:210`; `sf/…/controller.py:214` | `fv2:210` `msg = self.read_received_packet_nowait(discard_buffer=True)`; `sf:214` the same call inside `while msg is None:` | **pass** | n/a — read directly | **pass** — `{BOTH}` on the preceding clause, per-tree anchors here | **pass** |
| 2 | `map-02:274` — "the bank is brought up by `INITIALIZE_VALVES`", `sf/firmware/controller_teensy41.ino:679-690` | `case INITIALIZE_VALVES:` … `valves.begin(VALVES_CS, VALVES_PWM, VALVES_RST, VALVES_SPI);` | **pass** | n/a | **pass** — `{SF@HEAD}` on the topology claim, `{BOTH}` on the host-side packing that follows | **pass** |
| 3 | `map-02:593` — "GUI plunger timer … `QTimer` at 500 ms while the pane is visible", `fv2/software/gui.py:646`; `sf/software/gui.py:782` | both are `self.plunger_timer.start(500)` inside `showEvent`; `hideEvent` follows | **pass** — "while the pane is visible" is readable from the `showEvent`/`hideEvent` pair | n/a | **pass** — `Target` column `BOTH` | **pass** |
| 4 | `map-03:285` — "`OperationError` … is `class OperationError(Exception): pass` in both trees", `fv2/…/experiment_worker.py:101-102`; `sf/…:96-97` | `fv2:101-102` and `sf:96-97` are each exactly `class OperationError(Exception):` / `pass` | **pass** — verbatim | n/a | **pass** — `{BOTH}` in the claim unit | **pass** |
| 5 | `map-04:151` — "`run_before_imaging()` then `wait_for_completion()`", `software/control/core/multi_point_worker.py:506-507` | `:506` `self.fluidics.run_before_imaging()`; `:507` `self.fluidics.wait_for_completion()` | **pass**. The two supporting anchors on the same claim also verified: `fluidics.py:274-278` starts the worker thread, `:294` is `self.thread.join()` | n/a | **pass** — `map-04 §2`'s `**Target scope: SQUID-SIDE.**` | **pass** |
| 6 | `map-05:90` — "`uvicorn.run(app, …)` with no `log_config`; the module creates no logger", `sf/software/server.py:400` | `:400` `uvicorn.run(app, host=args.host, port=args.port)` — no `log_config` argument. `rg` for `import logging` / `getLogger` / `get_logger` / `logger` over the file returns nothing | **pass** — both halves | n/a | **pass** — `{SF@HEAD}`, with the file's absence at commit `25ce11b` stated in the same cell | **pass** |
| 7 | `map-05:457` — "one is the `_CustomFormatter` class definition at `software/squid/logging.py:23`" | `:23` `class _CustomFormatter(py_logging.Formatter):` | **pass** | n/a. The claim's arithmetic ("7 + 1 + 2 is the reader's, not a figure any single command emits") is stated in place, which is the §2.6 measured-versus-derived discipline | **pass** — `SQUID-SIDE` by section scope | **pass** |
| 8 | `map-06:198` — `valve-move-confirmation-never-produced`: "the command is sent and the local `position` attribute is assigned from the request, with no readback", `fv2/…/selector_valve.py:18-19`; counterpart `sf/…:27-29` | `fv2:18` `self.fc.send_command(CMD_SET.SET_ROTARY_VALVE, self.id, port)`, `:19` `self.position = port`; `sf:27-29` is `def get_current_position` reading `data['selector_valves_pos'][self.id]` | **pass** | n/a | **pass** — `{PINNED}` on the point of loss, `{SF@HEAD}` on the counterpart, `Target` column `PINNED` | **pass** |
| 9 | `map-07:238` — `FLA-F-099` "Pinned valve moves are recorded from the request, not a readback", `fv2/…/selector_valve.py:18-19` | as row 8 | **pass**, and **same claim, same anchor** as row 8 — the V8(5) family holding | n/a | **pass** — `Target` column `PINNED` | **pass** |
| 10 | `map-09:460` — "the acquisition watchdog's poll loop is guarded by its own `try`", `software/acquisition_watchdog/monitor.py:123` | `:120` `try:`, `:121` `self.check_once(...)`, `:122` `except Exception as e:`, `:123` `_log.exception(f"Watchdog poll error: {e}")` | **pass, with a granularity note** — see below | n/a | **pass** — `SQUID-SIDE` | **pass** |

**Row 10's granularity note, recorded rather than repaired.** The claim asserts a `try` guard; the
cited line is the guard's *handler body*, and the `try` itself is at `:120`. `:123` is nonetheless the
line that makes the claim's substance true — the escape is consumed by a local `_log.exception` rather
than propagating to the framework, which is what "nothing routes an escape through the framework" in
the same sentence asserts. `map-05 §4`'s `watchdog-no-crash-hooks` row cites the identical anchor for
the identical claim, so **same-claim-same-anchor holds**, and `map-08 §3` records the precedent for
exactly this shape: "One tree, two granularities, both resolving — a difference of framing, not of
fact." Tightening one site and not the other would break the agreement; tightening both would be a
stylistic change to two artifacts for an anchor that is inside the construct it cites. Recorded as an
observation.

### 6.2 The pre-repair tenth entry, also verified

`map-09:463` — "On Windows that process runs under `pythonw.exe`, which has no console and discards
both streams", `software/acquisition_watchdog/windows/install.ps1:10-12`. The cited lines are
`New-ScheduledTaskAction -Execute "pythonw.exe" -Argument "-m acquisition_watchdog"`, which carries
the "runs under `pythonw.exe`" half directly. **NFR-2 pass:** the discard semantics is a platform
derivation, not a read, and it is labelled — `map-05 §4`'s `pythonw-discard` row, which the sentence
names by key, carries `[DERIVED: pythonw.exe platform semantics; not observed on a target machine]`,
and the open question is additionally an unknowns row (`FLA-U-005`, `Obtainability = blocked:NFR-4`).
**NFR-1, NFR-3, NFR-10: pass.**

### 6.3 NFR-2.2 — `map-00 §0`'s headline bullets

Sub-task 14.3 additionally requires that `map-00 §0`'s bullets each carry an anchor or an in-place
inference, because NFR-2.2 forbids a headline conclusion whose labelling lives only in the detail
section. **Measured over all ten bullets, and all ten pass:** every bullet carries at least one
`path:line` anchor (2, 3, 3, 4, 1, 3, 6, 5, 4 and 2 respectively) and every bullet carries a §1.2 brace
target token, so NFR-3 holds at the headline too. Bullet 10 additionally carries an in-place derivation
marker, which is the only `§0` bullet whose conclusion is not wholly readable from its anchors.

One thing this check deliberately does **not** count: the `[DERIVED: pythonw.exe platform semantics…]`
and sibling markers inside `map-00 §1.4.1` and `§1.4.2` are **specimens** of the grammar, in the
notation-definition region, not live claims — the token-scope rule of `design.md` §6 skips them and so
does this reading. The live instance of that derivation is the `pythonw-discard` row of `map-05 §4`,
verified at 6.2.

---

## 7. Checks judged unsound, or sound only with a stated limitation

Transcribed from `checks/selfcheck-task-13.md` §9 so this report carries them rather than leaving them
to be rediscovered. **Four are checks whose predicate is narrower than its obligation** — items 1–4,
of which 1 and 2 are two narrownesses in the same rule — and the remaining three are limitations of
sound checks, carried in §8.

1. **Rule (i)'s scope-line regex is unsound.** `SCOPE_LINE_RE` requires `**Target scope: <LABEL>.**`
   with the label terminated immediately, so it does not match `map-01`'s three **compound** scope
   lines (e.g. `**Target scope: SQUID-SIDE against SF@HEAD.**`), which are accepted section-level
   attributions a divergence artifact needs. It inflates the (i) census by three sections.
   **Deliberately not repaired:** rule (i) is advisory, it fails nothing, and the sanctioned treatment
   is a recorded verdict rather than a rewrite. The three sections are verdicted false positives in
   §4.1. No advisory predicate was altered by either pass.
2. **Rule (i) counts lines where the obligation is over claims.** A three-line sentence carrying one
   `{TARGET}` token reports its other two lines as unattributed. Advisory. Re-measured at paragraph
   granularity the 39 sections hold 79 unattributed units, and §4.1's classification accounts for all
   but three — which is why the adjudication rests on the paragraph unit, not the line.
3. **Rule (k2) does not skip the NFR-5 quarantine block**, unlike rule (c), so non-normative text
   generates hits; `map-02 §5` is one. Resolved by the ledger rather than by narrowing (k2), because
   that hit was independently a false positive (the intensifier idiom "at all").
4. **V9(c4) reports a census and defers.** It reads its authorised remote set from `scope.md`, which
   yields one address while the set names two, so the clause reports a census and defers to (c3b),
   whose predicate is the act rather than a mention count. Carried forward from Task 12 unchanged; the
   substantive obligation is discharged by the unknowns rows (§8).
5. **V5 (2b) counts the wrong enumeration** — added by this pass. It counts `recon-fluidics-v2.md`
   §9's 18 top-level items across three sub-blocks where `map-06 §2.1`'s citation indexes one of them
   (the nine-bullet loss list). A correct artifact therefore reports `MANUAL` forever, and no
   threshold repairs it. The deliverable already states the convention (§3.1), so this is a
   check-side narrowness, not an artifact gap. Advisory in effect — `(2b)` is `MANUAL`, never a
   failure — so it is deliberately not repaired, consistent with items 1–3.
6. **V6's bare-`§` census is a census, not a rule** — 557 references, 0 resolving neither way. A
   mistyped self-reference is caught by the read pass, not mechanically.
7. **The revision guard binds the deliverable to a HEAD SHA.** Any further commit on this branch —
   including the commit that carries this report — re-blocks V2 and V3 until `map-00 §2.1` is
   re-derived. That is the guard working as designed, but it means **V2 and V3 must be re-run after
   the last commit of the feature, not before it**, which Task 15.7 already requires. Task 13
   re-derived `§2.1` once for exactly this reason, keeping the superseded SHA in full so the move is
   auditable; no count was corrected and no erratum opened.

---

## 8. Stated limitations

Not buried. Each of these bounds what this report claims.

1. **V2 proves a cited line exists. It does not prove the line says what the claim says.** A line
   number in a ~10,000-line file resolves whether or not the content behind it was ever read, and it
   keeps resolving after the file changes. That gap is closed only over V10's sample — **10 of 1,246
   anchored claim lines, k = 124**. The residual is explicit: **1,236 anchored claim lines were
   resolved but not content-verified by this pass.** §2.1 is the proof that the gap is real and not
   theoretical: a wrong line that resolved sat in the set through every scripted class, and the two
   seeded errata of `design.md` §4.3 exist because a wrong anchor passed a resolution check before.
2. **V9(c) cannot prove that a second network query was never performed.** No text check can. What is
   verified is that no *claim* rests on remote state beyond `scope.md` O8: (c1) exactly one authorised
   occurrence in the evidence-source list, (c2) every other occurrence in citation position, (c3) zero
   fetch-family commands. **The "no further query" obligation is actually discharged by the unknowns
   register**, where every remote-state question O8 does not answer is a row with
   `Obtainability = blocked:NFR-4.1`, checked by V5. That is where NFR-4.1 lives, not in a count.
3. **Four rules are advisory and are adjudicated by a human, not proven** — V4 rule (i), V4's
   numeric-literal heuristic, V9(d)'s imperative half, V9(f)'s entropy hit (§4). Consequently
   **FR-21.2 is not claimed mechanically proven**; its non-prescriptiveness rests on (d)'s empty
   census plus rule (c)'s two adjudicated hits. Two further rules, (c) and (k2), are non-advisory but
   resolved by a recorded adjudication in `checks/lint-adjudications.tsv` rather than by a threshold.
4. **V8's scripted half identifies facts by `(predicate, scope)`.** A quantitative fact asserted in
   prose with no token is invisible to it. That is what V4's numeric heuristic flags and what §2's
   read pass exists for.
5. **V5 (7b) and V8 (5) have natural-language source sides.** Sink names cannot be extracted from
   recon prose mechanically, and recognising that two artifacts assert the same named claim is a
   semantic judgement. Both are discharged by the read passes of §3.2 and §3.3, and neither is
   reported as a scripted pass.
6. **`[DERIVED …]` claims were not observed on a target machine, by design.** NFR-4 forbids a live
   run. Platform-conditional behaviour — `platformdirs` path resolution, systemd stderr capture,
   `pythonw.exe` stream discard — is labelled at the point of presentation and carried as an unknowns
   row where it matters.
7. **The scripted classes were green at publication and are not self-executing.** They are supporting
   artifacts, never repo tooling, never wired into CI (§1.2). A future reader who wants the guarantee
   must re-run them, and must re-derive `map-00 §2.1` first if the branch has moved (§7 item 7).

---

## 9. Reconciliation of the per-task self-check logs against the scripted results

Twelve authoring tasks, twelve self-check logs at `checks/selfcheck-task-01.md` …
`selfcheck-task-12.md`, plus Task 13's harness-run log. The question sub-task 14.6 asks is: **is there
any assertion a task claimed to pass that the harness now fails?**

**No. Zero.** Every non-advisory rule across V1–V9 reports zero failures, so no self-check claim
stands contradicted at publication. What follows is the audit trail of claims that *were* contradicted
when the harness first ran, called out by task number, so the record is not silently clean.

| Task | Artifact | What the harness contradicted | Category | Disposition |
|---|---|---|---|---|
| **1** | `map-00 §1`–`§2` | `§2.1`'s recorded parent revision was stale, blocking V2 and V3 | artifact | Not a Task 1 error: the drift is two later commits carrying this feature's own planning documents. `§2.1` re-derived, superseded SHA kept in full, `[EXECUTED …]` token added recording the three commands and the out-of-band `git diff --name-only` step no check runs |
| **2** | `map-01` | V4 (c): `§4.2`'s "the direction correctness should move" is a preference about the subject system, which NFR-5 confines to the quarantine block | artifact | Rewritten to the fact it rests on. Nothing was deleted to silence the word — the sentence still says the behaviour change is not a pure gain |
| **2** | `map-01` | V4 (i) prose attribution: `§2.0` attributed a generation in words | artifact | `{BOTH}` token |
| **3** | `map-02` | V3: `§3.4`'s `[COUNT n=5 …]` did not reproduce — the predicate returns 19 lines for five *distinct* opcodes | artifact | Predicate gained a `\| sort -u \| wc -l` reduce stage (both stages whitelisted) and the nineteen-occurrence figure now has its own `[COUNT n=19 …]` beside it. **No count was deleted; one was added** |
| **3** | `map-02` | V4 (i) prose attribution: `§3.2` said "in one generation" | artifact | `{PINNED}` token |
| **4** | `map-03` | V4 (i) prose attribution: `§1.4` said "in either generation" | artifact | `{BOTH}` token. This was verbatim one of the forms `map-00 §1.2` names as invisible to every mechanical rule |
| **6** | `map-05` | `§4.1` asserted "the two tokens at `§4`" where `§4` carries one | artifact — **found while triaging, reported by no check** | Corrected to "the single token at `§4`". Left standing it would have contradicted both `§4` and the 37-instance invariant |
| **7** | `map-08` | V4 numeric heuristic: `§2`'s "17,156-line file" was a countable population with no token | artifact | `[COUNT n=17156 …]` added, matching the one `map-04 §2.2` already carried |
| **8** | `map-06` | **V8 manual, this pass:** `§1.1` and `§1.3` cited `sf/…/selector_valve.py:17`, a blank line | artifact | Both corrected to `:19` (§2.1). No scripted class could have caught it |
| **7 / 8** | `map-08 §2`, `map-06` | **V8 manual, this pass:** the evidence base's `temperature_controller.py:114` slip was silently corrected in the map rather than recorded | artifact | `FLA-E-010` appended (§2.2). Neither task could have opened it without the read pass |
| **12** | `checks/` | Three predicates tested a narrower shadow of their obligation, so a **correct** artifact failed: V4 (k2) fired at a mandatory site whose token (k1) had just verified; V3's scope-grammar clause failed a claim no path-or-glob scope can express; V9(a)'s vanished-entry list under-reported by one via a substring match | check | All three repaired to test the obligation. **No check was weakened**: each repair made a predicate stricter or better-targeted, and each is recorded with the correct artifact it had been failing |
| **1, 3, 5, 6, 9, 11** | various | 13 non-advisory lint hits under rules (c) and (k2) | recorded verdict | `checks/lint-adjudications.tsv`, 13 entries, each with its reason. 0 `discovered-population`, so the 36-site / 37-instance totals are untouched |

Two observations from that trail are worth carrying forward. First, **every check-side repair was
forced by a correct artifact failing** — the shape `design.md` §6's check-design rule names — and none
was a threshold adjustment. Second, **the three defects no script found** (`map-05 §4.1`'s plural,
and this pass's two) were all found by reading, which is the argument for V8's manual half and V10
existing at all.

---

## 10. Verbatim final re-run

Nine scripts, run from `/tmp` after this pass's repairs (sub-task 14.7). Summary and exit line of
each, verbatim:

```
v1_structure.py      Summary: PASS=12 EXIT 0
v2_anchors.py        Summary: PASS=8 EXIT 0
v3_predicates.sh     Summary: PASS=338 FAIL=0 SKIPPED(enum: form, routed to V5)=5 SCOPE-GRAMMAR=0 POPULATION-SCOPE=5 EXIT 0
v4_lint.py           Summary: ADVISORY=3, PASS=13 EXIT 0
v5_registers.py      Summary: MANUAL=2, PASS=12 EXIT 0
v6_refs.py           Summary: PASS=8 EXIT 0
v7_tables.py         Summary: PASS=54 EXIT 0
v8_facts.py          Summary: MANUAL=1, PASS=4 EXIT 0
v9_boundary.sh       Summary: PASS=11 FAIL=0 ADVISORY=2 EXIT 0
```

The rule lines that this pass's repairs bear on, verbatim on the final run:

```
PASS     anchors-extracted [n=2249]: 2249 anchor token(s) over 1246 anchored claim line(s) in 10 artifacts
PASS     unresolved [n=0]: every anchor resolves to an existing file
PASS     out-of-range [n=0]: every cited line is within its file
PASS     bare-filename-anchors [n=3]: 3 bare `filename:line` token(s), all on errata rows (NFR-1.1 permits naming a superseded claim there)
PASS     nfr-1-sample [n=10]: deterministic sample: every 124th anchored claim in document order, 10 claims drawn from 1246 (re-draw with k=124)
PASS     register-E [n=10]: map-08 §2: 10 FLA-E-### row(s), numbering dense 001..010
PASS     no-duplicate-ids [n=167]: 167 identifier(s) allocated across the three namespaces, none duplicated
PASS     citation-resolution [n=444]: 444 FLA-* citation(s), every one resolving to a register row
PASS     (k1) mandatory-site-coverage [n=37]: 36/36 sites carry a well-formed token; 37/37 instances
PASS     (k1) no-stray-token [n=0]: every well-formed [PREDICATE-COMPLETE …] instance sits at a listed site
PASS     (k2) no-unqualified-completeness-word [n=0]: no unadjudicated completeness word in claim position (11 previously adjudicated in lint-adjudications.tsv)
PASS     (a) no out-of-feature delta: 32 baseline entries, 0 entry/entries new or changed, all under .specs/features/fluidics-logging-architecture/
PASS     (b) 6 recorded blob hash(es) re-derived with `git hash-object` (never -w) and identical
```

---

## 11. Files this pass changed

| File | Change |
|---|---|
| `spec-memory/map-06-fluidics-observability.md` | `§1.1` and `§1.3`: the `SF@HEAD` valve-move anchor corrected from `selector_valve.py:17` to `:19` (§2.1) |
| `spec-memory/map-08-evidence-registers.md` | `§2`: `FLA-E-010` appended; one paragraph recording that the verification pass opened it; the literal-accompaniment paragraph extended to cover it (§2.2) |
| `spec-memory/map-00-index.md` | `§4.1`: errata row count and its `[COUNT …]` token moved 9 → 10 to match the register they re-derive |
| `spec-memory/verification-report.md` | this file |
| `spec-memory/checks/selfcheck-task-14.md` | the self-check for this pass |

`map-01`, `map-02`, `map-03`, `map-04`, `map-05`, `map-07`, `map-09`, every check script,
`table-spec.json`, `tree-baseline.md` and `lint-adjudications.tsv` are **unchanged by this pass**. No
check was weakened, no `[COUNT …]` token deleted, no completeness word silenced, and no register
identifier renumbered.

---

## 12. Requirement-coverage closure (Task 15)

The audit `design.md` §6's consistency gate and the whole-feature review perform by inference, made
explicit and auditable. Every population below is **derived by a stated predicate**, never read off a
table of contents, and every number in this section was re-derived at publication rather than carried
from an earlier task's log. Where the derivation disagreed with a recorded figure, the disagreement is
stated rather than reconciled silently.

### 12.1 The audit population — 106 identifiers

**Predicate**, exactly as sub-task 15.1 fixes it:

```
rg -n '^#{3,4} (FR|NFR)-[0-9.]+' requirements.md          -> 106
rg -o -N '^#{3,4} ((FR|NFR)-[0-9.]+)' -r '$1' | sort -u   -> 106   (no duplicate, no malformed id)
```

**106 identifiers**: 87 `FR-*` (24 top-level `FR-1`…`FR-24` plus 63 sub-requirements) and 19 `NFR-*`
(10 top-level `NFR-1`…`NFR-10` plus 9 sub-requirements). The population is derived from the heading
structure, so a requirement stated only in prose would be invisible to it — the counter-check is the
row set of the traceability table below, which was authored from the requirement bodies and agrees
exactly.

**The traceability table's row set is identical to the population.** Extracted mechanically from
`design.md:917-1023`:

```
rg -o '^\| ((FR|NFR)-[0-9.]+) \|' -r '$1'   -> 106 rows, 106 unique
comm -23 requirements-ids traceability-ids   -> empty   (nothing in requirements.md is unplaced)
comm -13 requirements-ids traceability-ids   -> empty   (nothing in the table is invented)
```

Sub-task 15.2 asks for any identifier present in one and absent from the other. **There is none.**

### 12.2 Every discharging section named by the design exists as built

Every `map-NN §x.y` reference in the traceability table's Component column was resolved against the
numbered headings of the ten artifacts as built:

```
sections named in the Component column that do not exist as built  ->  none
```

Twenty-eight rows name no section, because they are discharged by a **convention** or by a **column**
rather than by a section. Both forms were checked as built rather than accepted on the design's word:

- **Fourteen conventions** all have an as-built home in `map-00 §1`: design §2.1 → `map-00 §1.3`;
  §2.2–§2.6 → `map-00 §1.4.1` families 1–6; §2.7 → `map-00 §1.2`; §2.8 and §2.9 → `map-00 §1.8`;
  §2.10 → `map-00 §1.5`; §2.11 → `map-00 §1.6`; §2.12 and §2.13 → `map-00 §1.7`; §2.14 →
  `map-00 §1.4.3`.
- **Fourteen column discharges** were resolved against `checks/table-spec.json`, and every one is
  present **with a constraint**, not merely present: `consequence rank`, `largest by volume`,
  `platform`, `evidence kind`, `target`, `disposition`, `resolution evidence`, `source`,
  `determination`, `supporting anchor`, `finding` (×2), `flows through logging framework`. Thirteen
  of the fourteen carry a closed vocabulary or a conditional on top of non-blank.

### 12.3 Per-identifier discharge and verifying check class

One row per identifier. The Component column is the design's, re-verified as built (§12.2); the check
column is derived from the harness as it actually runs — `table-spec.json`'s own requirement tags for
V7, the per-section token and anchor census for V2/V3, and each script's rule set for V1, V4–V9.
**`(V7 …)` names the table-spec entry that carries the requirement's tag.** Advisory and `MANUAL`
outcomes are labelled as such and are never presented as scripted passes.

| Requirement | Discharging artifact section as built | Verifying check class(es) |
|---|---|---|
| FR-1 | `map-00-index.md`; artifact set `map-*.md` | V1 (artifact-set, entry-point, index-table, no-dangling-index-row, no-orphan-artifact, map-00-sections) |
| FR-1.1 | `map-00 §3` | V1 (index-table); V6 (cross-references — every `map-NN §x.y` in §3 resolves) |
| FR-1.2 | `map-00 §0` + the reading-order rule (§1.1) | V1 (map-00-sections: §0 present; index-table: `map-01` first among subject artifacts); V10 §6.3 (headline bullets read) |
| FR-1.3 | Convention §2.8 — `_Provenance:` line per `##` section | V4 (h) provenance-per-section [n=0] |
| FR-1.4 | `map-00 §1.2` | V4 (i) target-attribution + prose-attribution — **advisory**; V8-manual / V10 read pass |
| FR-1.5 | Identifier scheme §3; `map-00 §1.5`, `§4` | V6 (register-F/U/E dense, no-duplicate-ids, citation-resolution, zero-collection-tokens) |
| FR-1.6 | `map-00 §2` | V2/V3 revision-guard clause (reads `§2.1`, compares parent HEAD, submodule gitlink, submodule checkout and `fluidics/` tip against the live tree); V8 (3) sha-consistency [8 full SHAs, 4 abbreviations] |
| FR-2 | `map-01 §1` two-tree comparison | V7 (map-01 §1); V2 (anchors); V3 (10 `[COUNT …]`/`[ABSENT …]` tokens in §1) |
| FR-2.1 | `map-01 §1.2` | V7 (map-01 §1); V3 (§1.2 asymmetry tokens); V2 |
| FR-2.2 | `map-01 §1.3` | V2 (`§1.3` `RUN_FLUIDICS` gate anchor); V6 (`FLA-*` citation resolves) |
| FR-2.3 | `map-01 §1.4` + `FLA-E-001` (`map-08 §2`) + `map-01` non-normative block | V7 (map-08 §2); V9 (e1) submodule-url mentions; V6 (`FLA-E-001` resolves) |
| FR-3 | `map-01 §2.0` | V2 (§2.0 anchors); V3 (§2 `[ABSENT …]` tokens) |
| FR-3.1 | `map-01 §2` five-point table | V7 (map-01 §2.1); V2; V3 |
| FR-3.2 | `map-01 §2`, rows with `Mechanical? = no` | V7 (map-01 §2.1); V2; V3 |
| FR-3.3 | `map-01 §3` | V7 (map-01 §3); V2; V3 |
| FR-3.4 | `map-01 §2.6` + `map-01` fence (`owner=deferred-fluidics-remediation`) | V4 (b) no-unquoted-SHALL, (c) remediation-vocabulary-quarantined, (d) one-block-and-last, (e) owner-vocabulary |
| FR-4 | `map-01 §4.1` invariance table | V7 (map-01 §4.1); V3 (`[COUNT …]` per measure); V8 (1) count-token-agreement; V8-manual |
| FR-4.1 | `map-01 §4.2` | V2 (per-item anchors); V3 |
| FR-5 | `map-02 §1`, incl. `§1.3` field map | V7 (map-02 §1.3); V3 (§1.3 command token); V2 |
| FR-5.1 | `map-02 §1.4` | V7 (map-02 §1.4); V2; V3 |
| FR-5.2 | `map-02 §1.5` | V7 (map-02 §1.5); V3 (§1.5 per-claim tokens); V2 |
| FR-6 | `map-02 §2.1`–`§2.2` | V2 (`§2.1`–`§2.2` caller→wire anchors); V6 (`FLA-F-008` resolves) |
| FR-6.1 | `map-02 §2.3` | V7 (map-02 §2.3); V4 (a) inference-has-basis; V2 |
| FR-6.2 | `map-02 §2.4` | V7 (map-02 §2.4); V3 (§2.4 `[ABSENT …]` + command token); V2 |
| FR-7 | `map-02 §3.1` | V7 (map-02 §3.1); V2; V6 (`FLA-F-011`…`FLA-F-014` resolve) |
| FR-7.1 | `map-02 §3.2` | V2 (`§3.2` conversion anchors); V6 (`FLA-F-015` resolves) — **no other class reaches this section** |
| FR-7.2 | `map-02 §3.4` | V7 (map-02 §3.4); V3 (§3.4 two-stage opcode token, `n=5`/`n=19`); V2 |
| FR-7.3 | `map-02 §3.5` | V7 (map-02 §3.5); V2; V3 |
| FR-8 | `map-02 §4.1` | V7 (map-02 §4.1); V3 (§4.1 command token); V2 |
| FR-8.1 | `map-02 §4.2` | V7 (map-02 §4.2); V3 (§4.2 `[ABSENT …]` scheduler claim); V2 |
| FR-8.2 | `map-02 §4.3` | V7 (map-02 §4.3); V3 (§4.3 command token); V2 |
| FR-8.3 | `map-02 §4.4` | V7 (map-02 §4.4); V4 (a) inference-has-basis; V2 |
| FR-8.4 | `map-02 §4.5` | V7 (map-02 §4.5); V2 (both anchor columns) |
| FR-9 | `map-03 §1.1`–`§1.2` | V7 (map-03 §1.1); V3 (§1.1 command token); V2 |
| FR-9.1 | `map-03 §1.3` | V7 (map-03 §1.3); V3 (§1.3 class-scoped token); V2 |
| FR-9.2 | `map-03 §1.4` | V2 (§1.4 flattening point + abort channel) |
| FR-9.3 | `map-03 §1.5` | V7 (map-03 §1.5); V2 (§1.5 old→new mapping) |
| FR-10 | `map-03 §2.1`, `§2.3` | V7 (map-03 §2.1); V3 (§2.1, §2.3 command tokens); V2 |
| FR-10.1 | `map-03 §2.2` | V7 (map-03 §2.2); V3 (§2.2 command token); V2 |
| FR-10.2 | `map-03 §2.4` + cross-link to `FLA-U-###` rows | V6 (cross-link to `FLA-U-###` rows resolves) |
| FR-11 | `map-05 §1.1` | V7 (map-05 §1.1); V3 (§1.1 command token); V2 |
| FR-11.1 | `map-05 §1.2` | V4 (k1); V3 (§1.2 command token) |
| FR-11.2 | `map-05 §1.3` | V7 (map-05 §1.3); V3 (§1.3 prevalence `[COUNT …]`); V2 |
| FR-12 | `map-05 §2.1` | V7 (map-05 §2.1); V4 (j) platform-rows-labelled; V4 (k1); V3 (§2.1 command token); **Task 15 §12.4** (token pair shared with FR-14.3) |
| FR-12.1 | `map-05 §2.2` | V4 (k1); V3 (§2.2 command token); V2 |
| FR-13 | `map-05 §3.1`–`§3.3` | V7 (map-05 §3.1, map-05 §3.2, map-05 §3.3); V4 (k1) three partition captions; V5 (3) sink-bypass-join; V3 |
| FR-13.1 | `map-05 §3.0` + `Flows through logging framework` column | V7 (map-05 §3.1, map-05 §3.2, map-05 §3.3); V7 (`flows through logging framework` non-blank + closed vocabulary on all three partition tables) |
| FR-13.2 | `map-05 §3.4` | V7 (map-05 §3.4); V3 (per-row `[ABSENT …]`) |
| FR-13.3 | `map-05 §3.5` | V7 (map-05 §3.5); V4 (k1); V3 (§3.5 command token) |
| FR-14 | `map-05 §4` | V7 (map-05 §4); V5 (bypass-vocabulary [n=15], (3) sink-bypass-join [n=36]); V4 (k1) |
| FR-14.1 | `Consequence rank` + `Largest by volume` columns | V7 (map-05 §4); V7 dense/unique ranking + exactly one `yes` |
| FR-14.2 | `map-05 §4.2` | V7 (map-05 §4.2); V4 (k1); V3 (§4.2 header `[COUNT …]`) |
| FR-14.3 | `Platform` + `Evidence kind` columns; convention §2.6 | V7 (map-05 §4); V4 (j) platform-rows-labelled [n=2]; **Task 15 §12.4** |
| FR-15 | `map-05 §5.1`, `§5.2` | V7 (map-05 §5.2); V3 (§5.1 supporting predicate); V2 |
| FR-15.1 | `map-05 §5.2` | V7 (map-05 §5.2); V2 (producing anchors); V4 (a) |
| FR-16 | `map-05 §6.1`, `§6.2` | V7 (map-05 §6.1); V3 (§6.1 command token, §6.2 funnel `[ABSENT …]`); V2 |
| FR-16.1 | `map-05 §6.3` | V7 (map-05 §6.3); V7 closed vocabulary on `verification method` |
| FR-16.2 | `map-05 §6.4` | V7 (map-05 §6.4); V4 (k1); V3 (§6.4 command token) |
| FR-17 | `map-06 §1.1` | V7 (map-06 §1.1); V5 (7a) source-section-coverage [n=7], (7b) **MANUAL** → read pass §3.2; (3b) fluidics-bypass-join [n=12]; V4 (k1) |
| FR-17.1 | `map-06 §1.2` | V4 (k1); V3 (§1.2 `[COUNT n=6 …]`); V2 |
| FR-17.2 | `map-06 §1.3` | V3 (§1.3 three `[ABSENT …]` tokens); V2 |
| FR-18 | `map-06 §2.1` | V7 (map-06 §2.1); V5 (2a) loss-source-density, (2b) **MANUAL** → read pass §3.1; V4 (k1) |
| FR-18.1 | `map-06 §2.2` | V7 (map-06 §2.2); V4 (k1); V3 (§2.2 command token) |
| FR-18.2 | `map-06 §2.3` | V7 (map-06 §2.3); V4 (k1); V3 (§2.3 command token) |
| FR-19 | `map-04 §1.1`, `§1.2` | V7 (map-04 §1.1, map-04 §1.2); V2 (construct/initialise/teardown anchors); V4 (k1); V3 |
| FR-19.1 | `map-04 §2.1` | V2 (§2.1 ordered step anchors) |
| FR-19.2 | `map-04 §3` | V7 (map-04 §3); V4 (k1); V3 (§3 command token); V2 |
| FR-19.3 | `map-04 §4` | V7 (map-04 §4); V4 (a) inference-has-basis; V2 |
| FR-20 | `map-04 §5.1` | V7 (map-04 §5.1); V4 (k1) two tokens at one site; V3 (command half); V5-adjacent `enum:` half read at §3 |
| FR-20.1 | `map-04 §5.2` | V7 (map-04 §5.2); V4 (k1); V3 (`enum:` form routed past the executor) |
| FR-20.2 | `map-04 §5.3` | V3 (§5.3 cross-check predicate); V2 |
| FR-21 | `map-07 §2` | V7 (map-07 §2); V5 (4) mandatory-class-coverage; V6 (register-F dense 001..112) |
| FR-21.1 | `map-07 §1` `Class` vocabulary + the V5 enum check | V7 (map-07 §1, map-07 §2); V5 (4) [n=8], (4b) printed-vocabulary [n=25] |
| FR-21.2 | Convention §2.11 rule 4 + diff-hunk / edit-instruction lints | V7 (map-07 §2); V4 (f) no-diff-signature [n=0]; V9 (d) no unified-diff signature + imperative half **advisory** |
| FR-21.3 | `map-07 §3` + `Forwarded` column | V7 (map-07 §2); V9 (f) secret-VALUES census [n=0] **advisory**; V2 (`path:line` only) |
| FR-21.4 | `Target` column | V7 (map-07 §2); V7 closed vocabulary, non-blank |
| FR-22 | `map-08 §1` | V7 (map-08 §1); V5 (1a) baseline-re-derivation [n=26], (1b) row-count [n=45]; V8 (2) register-row-counts; V6 (register-U dense) |
| FR-22.1 | `Disposition` column | V7 (map-08 §1); V7 closed vocabulary `carried-forward|resolved|superseded` |
| FR-22.2 | `Resolution evidence` column | V7 (map-08 §1); V7 conditional on `disposition = resolved` |
| FR-22.3 | `Source` column `new:` prefix | V7 (map-08 §1); V7 closed prefixes incl. `new:map-` |
| FR-23 | `map-09 §1` | V7 (map-09 §1); V7 row_count = 4 primary rows; V2 (sibling-shorthand resolves); **Task 15 §12.6** (≤10-word pointers re-derived) |
| FR-23.1 | `Determination` + `Supporting anchor` columns | V7 (map-09 §1); V7 closed vocabulary + non-blank |
| FR-23.2 | `Finding` column, mandatory on `contradicts` | V7 (map-09 §1); V5 (5) contradicts-has-finding [n=4]; V7 conditional |
| FR-23.3 | Convention §2.11 rule 3 + §2.13 | V4 (b) no-unquoted-SHALL [n=1]; **Task 15 §12.6** (no-copied-body shingle test) |
| FR-24 | `map-09 §2` | V7 (map-09 §2.1, map-09 §2.2); V7 (2.1/2.2 triage + determination tables); V3 (§2 heading-enumeration command token) |
| FR-24.1 | Determination table | V7 (map-09 §2.1, map-09 §2.2); V7 closed vocabulary + non-blank |
| FR-24.2 | `Finding` column + the V9 working-tree diff check | V7 (map-09 §2.2); V5 (5)/(6) finding joins; V9 (a)/(b) notes provably unmodified |
| NFR-1 | Convention §2.1 + check V2 | V2 (unresolved [n=0], out-of-range [n=0], 2,249 anchors / 1,246 claim lines); V10 sample 10/10 |
| NFR-1.1 | Convention §2.1 | V2 (bare-filename-anchors [n=3], all errata-exempt) |
| NFR-1.2 | Convention §2.2 `[ABSENT …]` | V3 (every `[ABSENT …]` re-run); V8 (4) absence-vs-count [n=176] |
| NFR-1.3 | Convention §2.3 `[COUNT …]` | V3 (every `[COUNT …]` re-run); V8 (1) count-token-agreement; V4 numeric-literal heuristic **advisory** |
| NFR-2 | Convention §2.4 `[INFERENCE]` + `basis:` | V4 (a) inference-has-basis [n=56] |
| NFR-2.1 | Convention §2.5 `[EXECUTED: …]` | V9 (c1)/(c2) `[EXECUTED: …]` token carries the one authorised query |
| NFR-2.2 | `map-00 §0` authoring rule | V10 §6.3 (manual — every `map-00 §0` bullet anchored or `[INFERENCE]`+basis) |
| NFR-3 | Convention §2.7 | V7 `Target` columns non-blank + closed; V4 (i) **advisory** |
| NFR-3.1 | `map-00 §0` + `map-01`'s position + `Target` columns throughout | V1 (index-table order); V4 (i) **advisory** |
| NFR-4 | Read-only method; scripts restricted to a read-only command whitelist; check V9 | V9 (a) no out-of-feature delta, (c3a) zero fetch-family commands; V3 whitelist by construction |
| NFR-4.1 | `map-00 §2` evidence-source list + V9 network-token check | V9 (c1)/(c2)/(c4); V7 `obtainability` closed vocabulary incl. `blocked:NFR-4.1` |
| NFR-5 | Convention §2.11 fence | V4 (c) remediation-vocabulary-quarantined, (d) one-block-and-last [n=2], (e) owner-vocabulary [n=2] |
| NFR-6 | `map-08 §1` splitting rule + V5 set-difference | V7 (map-08 §1); V5 (1b) `≥` baseline, (1c) source-key-coverage [n=0], (7a) source-section-coverage |
| NFR-7 | Artifact map §1.1 (all paths under `spec-memory/`) + V9 | V1 (nfr-7-location, nfr-7-untracked, nfr-7-not-wired); V9 (a) |
| NFR-8 | Convention §2.13 | V2 (sibling-shorthand [n=1]); V7 `annotation pointer` non-blank; **Task 15 §12.6** — the ≤10-word limit and the no-copied-body rule are verified **only** here |
| NFR-9 | Convention §2.9 + identifier scheme §3 + V6 | V6 (cross-references [n=489], no-duplicate-ids [n=167], citation-resolution [n=444]) |
| NFR-9.1 | Convention §2.12 | V4 (g) no-delegation-to-the-evidence-base [n=126] + recon-mention census [n=17] |
| NFR-10 | Check V8 + `Class = source-conflict` findings | V8 (1) count-token-agreement, (5) **MANUAL** → read pass §2.2; V7 `source-conflict` in the `Class` vocabulary |
| NFR-10.1 | `map-08 §2` errata register | V7 (map-08 §2); V6 (register-E dense 001..010); V9 (e2) banned-literal accompaniment; V5 (6) internal-conflict-has-finding |

**No identifier is without a discharging artifact section, and no identifier is without a verifying
check class.** Twenty-four identifiers rest on a single class; that is a property of the check
design, not a gap — a closed vocabulary on a mandatory column is the whole of what a column-based
discharge can be verified against.

**Four discharges are verified only by an advisory census or by a read pass, and are named here
rather than counted as mechanically proven.** This extends `§8` item 3 to the requirement level:

| Requirement | What is not mechanically proven | Where it is actually discharged |
|---|---|---|
| FR-1.4 | that no claim attributes a target **in prose** instead of with a token | V4 (i) advisory census (39 sections / 40 candidates, adjudicated at `§4.1`) plus the `§2` read pass. `map-00 §1.2` states this limitation **at the point of its own discharge** — "Prose attribution is a defect, and it is the one no check catches" — so the deliverable discloses it rather than this report discovering it |
| FR-21.2 | that no sentence is *prescriptive* over a file (the imperative half) | V4 (f) and V9 (d) prove no unified-diff signature non-advisorily; the imperative half is V9 (d)'s advisory census, empty, adjudicated at `§4.3` |
| FR-21.3 | that no forwarded row carries a secret **value** | V9 (f) advisory entropy census, empty, adjudicated at `§4.4`; V2 proves the rows carry `path:line` form |
| NFR-2.2 | nothing scripted reaches it | V10 `§6.3`, a manual read of all ten `map-00 §0` bullets |

Three further identifiers inherit a `MANUAL` clause — FR-17 (V5 7b), FR-18 (V5 2b) and NFR-10
(V8 5) — each resolved by a read pass already recorded at `§3.2`, `§3.1` and `§2.2` respectively, and
each `MANUAL` by construction rather than by a threshold (`§7` items 5 and 6).

### 12.4 The two deliberate placements, confirmed as built

`design.md:1025-1029` names two placements as deliberate rather than obvious. Both hold.

**(1) FR-12 and FR-14.3 share one evidence-kind token pair.** Confirmed at the definition and at both
use sites. `map-00 §1.4.1` lists the seven notation families, and families **5** and **6** are tagged
`(FR-12, FR-14.3)` in the table itself — one pair serving both requirements, and `map-00:260-264`
states they are "a complementary pair, and one lint rule covers both". No second evidence-kind
notation exists: a set-wide scan of bracketed uppercase token families returns exactly the seven of
`§1.4.1`, with no competing `[OBSERVED …]`-style form. At the use sites, FR-12's per-platform path row
(`map-05 §2.1`) carries `[DERIVED: documented platformdirs conventions …]` and the section states in
one line that **no** attribute in the table is `MEASURED`; FR-14.3's `Evidence kind` column
(`map-05 §4`) carries `[DERIVED: …]` on all fifteen rows. One rule verifies both:
`V4 (j) platform-rows-labelled [n=2]`, PASS.

**(2) FR-1.2 is satisfied redundantly.** Both discharges are physically present. The in-index headline
is `map-00 §0`, whose opening sentence cites FR-1.2 explicitly and which V1 (`map-00-sections`)
confirms exists; and `map-00 §1.1`'s ordering table places `map-01-divergence.md` at order 2 — first
among the **subject** artifacts, `map-00` being the entry point — with the paragraph beneath it naming
FR-1.2 and NFR-3.1 as the reason. Either reading of "reading order" is satisfied, which is the point
of the redundancy.

A correction to how this pair is sometimes described: **FR-12 is not discharged by convention.** Its
Component is the section `map-05 §2.1`; what it *shares* with FR-14.3 is the notation, not the
placement. The rows discharged by convention are the fourteen enumerated in §12.2.

### 12.5 §2.14's site list, re-derived: 36 sites, 37 instances

Two predicates, stated before they were run.

**Instances.** A *token instance* is a literal `[PREDICATE-COMPLETE:` occurrence.

```
rg -o '\[PREDICATE-COMPLETE:' spec-memory/map-0*.md | wc -l          -> 41
of which in map-00 (the definition region, §1.4 spans :189-:438)      ->  4
   :216 and :254  grammar specimens with `…` placeholders (not well-formed tokens)
   :362 and :369  worked examples inside fences
site-carried instances outside the definition region                  -> 37
```

Per artifact: `map-02` 6 · `map-03` 5 · `map-04` 5 · `map-05` 14 · `map-06` 5 · `map-08` 1 ·
`map-09` 1 = **37**. `map-01` and `map-07` carry none. Exactly the distribution `§1.2` records.

**Sites.** A *site* is one (artifact, enclosing numbered heading) pair holding at least one instance —
the heading being the nearest preceding `##`/`###`/`####`.

```
distinct (artifact, enclosing heading) pairs holding >= 1 instance    -> 36
```

The single site/instance divergence is `map-04 §5.1`, which carries two tokens on adjacent lines
(`:322` `enum:` over the four named candidate drivers, `:323` command over the open "any scheduler
component" claim) exactly as §2.14 predicts, with the reason stated in the three lines above them.
37 − 36 = 1. No other site carries two.

**Against the design table as built.** The mandatory-site table at `design.md:393-428` holds
**36 rows** (`rg -c '^\| \`map-'`). Set comparison with the 36 derived sites: **identical up to one
granularity refinement.** The design's row reads `map-09 §2`; the token as built sits at `map-09 §2.1`,
the caption of the overlap-triage table, which is where §2.14's own **Placement** rule puts it — "the
line immediately below the heading or table caption that introduces the enumeration". `§2.1` is a
subsection of `§2`, the population claimed is the same one the design's row names, and the as-built
position is the stricter of the two. Recorded as a refinement, **not** as a missing site and not as a
row the table gained.

**So the count is 36/37 and the design is correct.** E1's three-outcome rule permits the table to gain
a row during authoring, and this closure establishes that it did **not** need to: the eleven
completeness words that fired at unlisted sites were all adjudicated under the rule, and
`checks/lint-adjudications.tsv` records **0 `discovered-population`** outcomes — the one outcome that
would have incremented the totals. `V4 (k1)` re-derives the whole invariant independently:
`36/36 sites carry a well-formed token; 37/37 instances`, with `no-stray-token [n=0]`.

The no-claim allowlist (`design.md:441-468`) is accounted for by the same rule: `(k1) no-stray-token`
proves no allowlisted site acquired a token, and `(k2) no-unqualified-completeness-word [n=0]` proves
no allowlisted site makes an unqualified claim. Both PASS.

### 12.6 Two obligations no check class reaches, discharged here

Sub-task 15.2 makes an unverified requirement a finding of this task. Two were found — neither is a
defect in the deliverable, both are gaps in the *harness's* reach — and both were closed by running
the missing check here rather than by asserting coverage.

**NFR-8's ≤ 10-word annotation pointers.** `table-spec.json` constrains `map-09 §1`'s
`annotation pointer` column as `non_blank` only; no constraint kind expresses a word limit, so no
scripted class tests the limit itself. Re-derived over all six rows of `map-09 §1`
(`OI-LOG-001`…`004` plus the two `inline` sub-rows): word counts 8, 6, 9, 7, 7, 6 — **maximum 9,
limit 10, PASS**.

**NFR-8's no-copied-requirement-bodies rule.** Likewise untested by any class. A 12-word shingle
overlap between the ten artifacts and all three sibling `requirements.md` files this feature reads
returns **0 shared verbatim runs**, so no requirement body was copied into the deliverable. PASS.

Both results are recorded here as the verifying evidence for NFR-8, and both are named in the check
column of §12.3 as verified *only* at this section — a reader re-running the harness will not
reproduce them and should not conclude they were never done.

### 12.7 The four observations carried in from the Task 8/9 validation

**(1) `checks/selfcheck-task-08.md:54` records `map-06 §2.3`'s token at line 259; it is at 262.** The
line is right about the token and wrong about its position. The characterisation matters, so: this is
**not a transcription slip**. The same informational table's other four entries — `§1.1`:25,
`§1.2`:102, `§2.1`:191, `§2.2`:216 — are all still exact, and only the last has drifted, by +3. That
is the signature of an insertion between `:216` and the `§2.3` token, and Task 9's rewrite put exactly
that there: the two standalone finding citations `FLA-F-104` (`:235`) and `FLA-F-107` (`:241`) in
`§2.2`. `spec-memory/` is gitignored, so whether `259` was exact when written cannot be re-derived
from history; the defensible record is **superseded by Task 9's rewrite**, the same category as (2)
below. Either way it is an informational table that no check consumes, the token count it reports
(five sites, five instances in `map-06`) is still correct, and the global 36/37 invariant it defends is
independently re-derived by `V4 (k1)`. No erratum is opened: `FLA-E-###` records defects in the
**evidence base**, and a self-check log is neither the evidence base nor a `map-*.md` artifact.

**(2) `checks/selfcheck-task-08.md:259-260`'s `grep -c 'FLA-' → 0` no longer reproduces.**
`map-06` now holds **21** `FLA-` citations over 18 distinct identifiers. Recorded as **superseded, not
rot**: the assertion was true when written — Task 8 correctly claimed no finding identifier, because
Task 9 is the task that allocates them, and the line says so on its face ("no finding identifier is
claimed; Task 9 allocates"). Task 9 then did what that line anticipated. The citations all resolve:
`V6 citation-resolution [n=444]`, PASS.

**(3) `map-00` holds three collection-token literals inside `§1.5`, and V6 is right to report zero
violations.** Confirmed and recorded so it is not "fixed" later. The three literals are at
`map-00:484`, `:485` and `:493`; all three are **inside fences** (`:483-:486` and `:491-:494`), and
they are the documented grammar specimens for `[FINDING: …]` and `[UNKNOWN: …]`. V6's asymmetry is
per-clause and deliberate, and its own source states it (`checks/v6_refs.py:8-19`):

> The ID-resolution scan skips **neither** fenced blocks **nor** the region … a dangling identifier
> inside a fenced block is a real defect, so an ID scan that skipped fences would miss it. The
> zero-remaining collection-token assertion DOES skip fences and the region.

So `zero-collection-tokens [n=0]` with "3 specimen(s) … which the token-scope rule skips" is the
correct output, and `citation-resolution [n=444]` deliberately does see inside fences. **Narrowing the
ID scan to skip fences, or widening the residue scan to fail on the specimens, would each weaken a
check.** Neither is a defect to repair.

**(4) `FLA-U-045` is `Obtainability = in-scope` and stays open — with a reason, not by omission.**
The question is whether the bypass register needs a separate key for the one fluidics diagnostic that
targets stderr rather than stdout, given that `fluidics-print-to-stdout` is named for a stream that
site does not use. The site is the CLI sequence runner's top-level `except`
(`fv2/software/run_sequences.py:116` {PINNED}; `sf/software/run_sequences.py:130` {SF@HEAD}), and
`map-06 §1.1:72-76` already states the determination: the key is the correct join target, because what
the register row records is the **absence of a logging framework** in the fluidics layer rather than
the choice of stream.

It stays `carried-forward` because this register's own conventions do not permit closing it.
`map-08 §1:18-27` defines `resolved` as "closed by **new evidence**", and constrains
`Resolution evidence` to "an anchor or an `[EXECUTED: …]` token, **never an inference** (FR-22.2,
NFR-6)". Nothing new is available: both facts were already anchored before the question was raised,
and what settles the question is a **judgement about this deliverable's own vocabulary**, not evidence.
Nor is it `superseded` — the premise, that the key names a stream the site does not use, still holds.
`Obtainability = in-scope` is therefore truthful and consistent: the reading needs no run, no remote
query and nothing outside the repository, and it has been performed and recorded. What it does not
produce is an anchor that could legitimately fill `Resolution evidence`.

Marking it `resolved` would require writing an inference into a column the register forbids
inferences in, and `V7`'s conditional on `disposition = resolved` would then require that cell
non-blank. **Recording it as deliberately open is the accurate outcome; closing it would be the
defect.** No register cell was changed, so `FLA-U-045` remains the last row of `map-08 §1` and no
identifier was renumbered.

### 12.8 Boundary, and the final green run

**Boundary (sub-task 15.6).** `V9 (a)`: `32 baseline entries, 0 entry/entries new or changed, all
under .specs/features/fluidics-logging-architecture/`. `V9 (b)`: the six recorded blob hashes — the
three root notes and the three sibling `requirements.md` files — re-derived with `git hash-object`
(never `-w`) and **identical**, including across the operator relocation adjudicated at `§5`.

One honesty note on the sub-task's own wording. 15.6 asks that this feature's `requirements.md`,
`design.md` and `scope.md` be confirmed byte-unchanged **"verified against `checks/tree-baseline.md`"**
— but the baseline records blob hashes for only the six paths of its `§3`/`§4`, and those three are not
among them; the baseline records them as `??` status entries, not as content. That verification was
therefore performed here by a different route, and is reported as such rather than claimed from a
check that does not cover it: all three (and `tasks.md`) are now **tracked**, their working-tree
content is identical to their `HEAD` blob (`git diff --quiet HEAD` clean on each), the only commits
touching them are `73c1e3ba` and `72896233`, and every mtime — `requirements.md` 2026-07-29 11:14,
`design.md` 2026-07-30 17:10, `scope.md` 2026-07-30 16:18, `tasks.md` 2026-07-30 14:19 — **predates
the baseline capture** (`tree-baseline.md`, 2026-07-31 11:21). So the bytes the baseline saw are the
bytes present now. Task 15 modified none of them; it wrote only `spec-memory/verification-report.md`
(this section) and `spec-memory/checks/selfcheck-task-15.md`.

**Final V1–V9 run (sub-task 15.7).** Nine scripts, run from `/tmp` at the close of Task 15, after the
parent repository advanced to `72896233`. Summary lines verbatim:

```
v1_structure.py      Summary: PASS=12                                                                                    EXIT 0
v2_anchors.py        Summary: PASS=8                                                                                     EXIT 0
v3_predicates.sh     Summary: PASS=338 FAIL=0 SKIPPED(enum: form, routed to V5)=5 SCOPE-GRAMMAR=0 POPULATION-SCOPE=5      EXIT 0
v4_lint.py           Summary: ADVISORY=3, PASS=13                                                                         EXIT 0
v5_registers.py      Summary: MANUAL=2, PASS=12                                                                           EXIT 0
v6_refs.py           Summary: PASS=8                                                                                      EXIT 0
v7_tables.py         Summary: PASS=54                                                                                     EXIT 0
v8_facts.py          Summary: MANUAL=1, PASS=4                                                                            EXIT 0
v9_boundary.sh       Summary: PASS=11 FAIL=0 ADVISORY=2                                                                   EXIT 0
```

Identical to `§10`'s run in every field. The `§7` item 7 revision guard is worth noting as *working*:
the parent HEAD moved from `e34dec3d` to `72896233` between the design's authoring and this pass, and
V2's `revision-guard` PASSES because `map-00 §2.1` was re-derived to `7289623335a3053427eea5451610f4314f88e92e`
and now matches the live tree. The consequence is that `design.md`'s FR-1.6 row still names the
superseded `e34dec3d`; the deliverable, which is what the guard tests, names the current one. The
design is a frozen planning document and is not corrected for this — the divergence is recorded here.

**Set size re-derived**, since `§1` states it: `wc -l` over the ten artifacts = **5,129 lines** —
`map-00` 864 · `map-01` 437 · `map-02` 680 · `map-03` 520 · `map-04` 410 · `map-05` 676 · `map-06` 298
· `map-07` 377 · `map-08` 324 · `map-09` 543. Register counts re-derived by `V6`: **112** findings,
**45** unknowns, **10** errata, dense from 001, `167` identifiers with none duplicated. `map-07` still
ends at `FLA-F-112`, `map-08 §1` at `FLA-U-045`, `map-08 §2` at `FLA-E-010`.

### 12.9 Closing statement

Every one of the 106 identifiers has a discharging artifact section that exists as built and a
verifying check class that ran. No identifier is silent, and silence was not treated as coverage
anywhere in this section. Four discharges rest on an advisory census or a read pass and are named
individually in §12.3 rather than folded into a total; two obligations that no scripted class reaches
were discharged by running the missing check here (§12.6) and are labelled so a re-runner is not
misled; one unknown stays deliberately open with the register convention that keeps it open quoted
(§12.7); and the two counts this closure exists to defend — 36 sites, 37 instances — were re-derived
from the artifacts and agree with both `design.md` §2.14 and `V4 (k1)`.
