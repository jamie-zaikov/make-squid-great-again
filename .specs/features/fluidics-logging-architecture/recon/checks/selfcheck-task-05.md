# Self-check — Task 5 (`map-04-squid-integration.md`)

Subject: `.specs/features/fluidics-logging-architecture/spec-memory/map-04-squid-integration.md`.
Every count below was derived by running the stated command at the time of writing, from the parent
repository root `/Users/jamie.zaikov/Projects/Squid`. No command outside the `map-00 §1.4.4` gathering
set was used; no network, no hardware, no application code executed.

**Revision:** this record was rewritten after the team lead's two repairs. Every count and line number
below is re-derived against the repaired artifact, not carried over. §12 and §13 record the repairs.

## 1. Artifact size

| Measure | Value | Command |
|---|---|---|
| Lines | 410 | `wc -l spec-memory/map-04-squid-integration.md` |
| Words | 6,137 | `wc -w spec-memory/map-04-squid-integration.md` |

Authoring target in `design.md §1.1` was ~300 lines. The overrun is the FR-19.3 table's per-row
`[INFERENCE] … basis:` clauses, FR-20's two-boolean split into per-module rows, and — after the
repairs — the token splits of §12, which trade brevity for re-runnability.

## 2. Completion criterion — sections and blocks

| Assertion | Result | Derivation |
|---|---|---|
| Numbered sections `§1`–`§5` present | PASS | `grep -c '^## '` → `5`; headings are `## 1.`…`## 5.` |
| Subsections as specified | PASS | `grep -n '^### '` → `1.1`, `1.2`, `2.1`, `5.1`, `5.2`, `5.3`. `§3` and `§4` are top-level with no subsection, per `design.md §4.10` |
| Seven specified structured blocks | PASS | `grep -c '^\|---'` → `6` markdown tables (`§1.1`, `§1.2`, `§3`, `§4`, `§5.1`, `§5.2`) plus `§2.1`'s numbered anchored step list, which `design.md §4.10` counts as one block though its `Columns` cell describes a list. 6 + 1 = 7 |
| No eighth block | PASS | `§5.3` is prose only, per `design.md §4.10` |
| One `_Provenance:` line per `##` heading | PASS | `grep -c '^_Provenance:'` → `5` against `grep -c '^## '` → `5` |
| No fenced block | PASS | `grep -c '^```'` → `0`. No non-normative quarantine was needed: the artifact makes no remediation claim |

## 3. Completeness qualifiers — four sites, five instances

| Assertion | Result | Derivation |
|---|---|---|
| Exactly five instances | PASS | `grep -o '\[PREDICATE-COMPLETE:' … \| wc -l` → `5` |
| Exactly four sites | PASS | `grep -n 'PREDICATE-COMPLETE'` → lines `49`, `220`, `322`, `323`, `359`. Lines 322–323 are the two tokens at the single `§5.1` site |
| `§1.1` — one, command form | PASS | Line 49: `predicate=`grep -n '^    def ' software/control/fluidics.py`` |
| `§3` — one, command form | PASS | Line 220: `predicate=`grep -n 'fluidics\.[a-z_]*(' software/control/widgets.py`` |
| `§5.1` — **two**, one `enum:` and one command | PASS | Line 322 begins `predicate=`enum:the four candidate drivers named at …requirements.md:650-651…``; line 323 is `predicate=`grep -rli fluidic --include='*.py' software/ \| grep -v software/fluidics_v2/`` |
| `§5.2` — one, `enum:` form | PASS | Line 359: `predicate=`enum:the scheduler-facing components named by …requirements.md:15-205 and by the four layers of Full Scheduling Stack.md:7, :82, :143, :212`` |
| **`§4` carries none** | PASS | `awk '/^## 4\./{f=1} /^## 5\./{f=0} f && /PREDICATE-COMPLETE/{print NR}'` → no output. `§4`'s opening paragraph states that it makes no population claim, matching `design.md §2.14`'s no-qualifier list, which names `map-04 §4` (FR-19.3) explicitly |
| Placement | PASS | Each token sits on the line immediately below its heading's caption line, per `map-00 §1.4.3` |

## 4. FR-20 — control and disable answered separately

Re-confirmed at the team lead's request, after the repairs.

| Assertion | Result | Derivation |
|---|---|---|
| `§5.1` has **two distinct** boolean columns, not one conflated column | PASS | Header row reads `Module \| Can control fluidics? \| Can disable fluidics? \| Evidence`. Table parsed programmatically: 10 rows, `Can control` ∈ {`` `Yes` ``, `` `No` ``} and `Can disable` ∈ {`` `Yes` ``, `` `No` ``} on every row, no blanks, no value outside the enum, no parentheticals |
| The two answers actually differ where the code differs | PASS | `software/control/core/multi_point_worker.py` is `Yes`/`No` — it executes rounds but cannot suppress them. `software/control/_def.py` is `No`/`Yes` — it can disable at deployment time and can direct nothing. A single conflated column could express neither |
| The four requirement-named candidates each have a row | PASS | `software/mcp_microscope_server.py`, `software/control/microscope_control_server.py`, `software/control/workflow_runner.py`, "Any scheduler component" — rows 1–4, each `No`/`No` |
| Each row's `Evidence` cell holds an anchor or an `[ABSENT …]` | PASS | Rows 1–4 and row 10 carry `[ABSENT …]`; rows 5–9 carry `file:line` anchors |
| `§5.2` `Exists as code?` column is enum-clean | PASS | 12 rows, each ∈ {`` `Yes` ``, `` `No` ``} |
| A search predicate accompanies each `§5.2` absence | PASS | The four `No` rows each carry an `[ABSENT …]` token |

## 5. Banned anchor literals (V9(e))

| Assertion | Result | Derivation |
|---|---|---|
| Neither superseded literal appears | PASS | `grep -c 'widgets\.py:9932\|widgets\.py:9096-9103'` → `0` |

Both superseded anchors name lines that really exist, which is why this is checked textually rather
than by anchor resolution. The correcting anchors are used instead: `software/control/widgets.py:9931`
for the `log_callback` assignment (verified by reading the line: `self.fluidics.log_callback =
self.log_message_signal.emit`), and `software/control/widgets.py:10096-10103` for the worker-callback
map (verified by reading `def set_sequence_callbacks` at `:10096` through
`self.fluidics.worker_callbacks = callbacks` at `:10103`). The line at `:9932` is
`self.set_sequence_callbacks()` — a real line, deliberately never cited, so no substring of a cited
range can be mistaken for the banned form.

## 6. Anchor resolution

| Assertion | Result | Derivation |
|---|---|---|
| Every `path:line` anchor resolves | PASS | 207 distinct line-bearing anchors over 21 distinct files, extracted by regex — with `fv2/` → `software/fluidics_v2/` and `sf/` → `fluidics/` substituted per `map-00 §1.3` — and checked against each file's real length: `0` missing files, `0` out-of-range lines, `0` inverted ranges |
| `widgets.py` anchors checked against the file's real length | PASS | `wc -l software/control/widgets.py` → `17156`. Every cited `widgets.py` line is ≤ 17156, and each was resolved by reading the line rather than by arithmetic — the off-by-1000 failure mode the task names is exactly what produced the two seeded errata |
| The two cross-tree anchors added by Repair 2 resolve | PASS | `fv2/software/fluidics/control/syringe_pump.py:28` in a 235-line file; `sf/software/fluidics/control/syringe_pump.py:28` in a 238-line file |
| No bare filename used as a behavioural anchor (NFR-1.1) | PASS | Bare filenames present: `recon-fluidics.md` / `recon-fluidics-v2.md` (in `_Provenance:` lines only), and `main_hcs.py` / `run_acquisition.py` in `§5.2`, quoting the name the sibling spec uses with the resolvable anchor in the adjacent column. Whole-file existence rows carry a first-definition anchor or a `[COUNT …]`, per `map-00 §1.3` |

## 7. Predicate re-execution

Every `predicate=` field holding a command was re-executed and its result compared to the claim.

| Assertion | Result | Derivation |
|---|---|---|
| `[ABSENT …]` re-run, all returning empty | 29 / 29 | Each produced no stdout |
| `[COUNT …]` re-run, `n` matching | 24 / 24 | The asserted integer appears in the command's output |
| `[PREDICATE-COMPLETE …]` command forms re-run | 3 / 3 | Non-empty populations as claimed |
| `enum:` forms skipped by the executor | 2 | `§5.1`'s first token and `§5.2`'s |
| Commands writing to **stderr** | `0` | Checked explicitly this pass — this is what Repair 1 was about |
| Commands outside the `map-00 §1.4.4` whitelist | `0` | Every predicate head is `grep` or `wc` |
| Failures | `0` | — |

Token occurrence totals (`grep -o … | wc -l`, so multi-token lines count correctly):
`[ABSENT:` → `29`; `[COUNT ` → `24`; `[PREDICATE-COMPLETE:` → `5`; `[INFERENCE]` → `9`;
`[FINDING:` → `20`; `[UNKNOWN:` → `1`; `[MEASURED]` → `0`; `[DERIVED` → `0`; `[EXECUTED` → `0`.

No `MEASURED` is correct — `map-00 §1.4.1` records that this feature's evidence base holds no measured
platform value. No `EXECUTED` is correct — nothing here needed a run; every claim rests on reading or
on whitelisted search.

`[INFERENCE]` discipline: `grep -n '\[INFERENCE\]' … | grep -vc 'basis:'` → `0`. All nine carry a
literal `basis:` clause on the same physical line.

## 8. Collection tokens

| Assertion | Result | Derivation |
|---|---|---|
| Zero `FLA-` literals | PASS | `grep -c 'FLA-'` → `0` |
| `[FINDING: …]` tokens | 20, all distinct | `grep -o '\[FINDING: [a-z0-9-]*\]' … \| wc -l` → `20`; `… \| sort -u \| wc -l` → `20` |
| `[UNKNOWN: …]` tokens | 1 | `grep -c '\[UNKNOWN:'` → `1`, phrased as a question per `map-00 §1.5` |

Slugs emitted, sorted:

`acquisition-yaml-records-one-boolean-and-no-fluidics-round-parameters`,
`deltat-is-sticky-and-skipped-time-points-shift-rounds-onto-wrong-ports`,
`facade-close-releases-pump-and-leaks-controller-tcm-discpump`,
`facade-context-manager-never-used`,
`fluidics-errors-never-abort-imaging-and-imaging-aborts-never-stop-fluidics`,
`fluidics-import-seam-depends-on-process-cwd`,
`fluidics-is-neither-remotely-controllable-nor-remotely-disableable`,
`get-rounds-docstring-promises-sorting-and-dedup-body-does-neither`,
`get-syringe-pump-volume-reads-undefined-attribute`,
`hardware-open-reachable-from-gui-button-alone`,
`init-fluidics-slot-has-its-initialize-call-commented-out`,
`log-callback-defaults-to-none-and-is-called-without-a-guard`,
`multipoint-with-fluidics-widget-constructed-outside-the-run-fluidics-gate`,
`no-cross-check-prevents-the-workflow-runner-and-the-facade-from-driving-fluidics-at-once`,
`no-test-exercises-the-fluidics-facade-or-the-fluidics-acquisition-path`,
`port-and-round-ranges-hardcoded-in-widget-not-derived-from-config`,
`qtmultipointcontroller-accepts-a-fluidics-argument-and-drops-it`,
`update-port-mask-matches-no-shipped-sequence-name`,
`use-fluidics-flag-is-sticky-across-acquisitions`,
`wait-for-completion-is-an-untimed-join`.

Three were not in the task brief and came out of verification:
`get-rounds-docstring-promises-sorting-and-dedup-body-does-neither`,
`update-port-mask-matches-no-shipped-sequence-name`,
`multipoint-with-fluidics-widget-constructed-outside-the-run-fluidics-gate`.

## 9. Target attribution — the prose-attribution audit (Repair 2)

| Assertion | Result | Derivation |
|---|---|---|
| Section-level scope lines | 6 | `grep -n 'Target scope:'` → lines `25`, `124`, `217`, `278`, `309`, `387`. Five are one per `##` heading; the sixth is on `§5.3`, redundant under `§5`'s scope but not a violation |
| Brace tokens | 4 | `grep -noE '\{(PINNED\|SF@HEAD\|BOTH\|SQUID-SIDE)\}'` → `71:{SQUID-SIDE}`, `71:{BOTH}`, `329:{PINNED}`, `331:{SQUID-SIDE}` |
| Claims reaching past the seam carry a token, not prose | PASS after repair | Two such claims exist; both mix a parent-repository fact with a fluidics-tree fact in one sentence and therefore carry **two** tokens each |
| Banned attribution synonyms not used as attribution (FR-1.4) | PASS | `grep -oniE 'the pin\b\|the old tree\|the sibling tree\|upstream\|\bHEAD\b\|\bv2\b\|the new tree'` returns hits only for the substring `v2` inside `recon-fluidics-v2.md` on the five `_Provenance:` lines, which is the one context `map-00 §1.8` permits |

**What the audit found.** Reading at paragraph and table-row granularity rather than per physical line,
as instructed, turned up **two prose attributions** plus one unfulfilled promise:

1. **The opening paragraph attributed a generation in prose.** It read: "the facade described here is
   written against one of the two fluidics generations, and `map-01` records which." No banned synonym
   appears and no brace token is missing — the sentence simply had none, which is precisely the class
   that evades both mechanical checks. Repaired by removing the generation claim outright: the paragraph
   now points at `map-01` as the owner and states that this artifact makes no such claim in prose. That
   is the right resolution rather than adding a token, because the claim is `map-01`'s to make.
2. **`§1.1`'s `get_syringe_pump_volume` row asserted a fluidics-tree fact with no attribution.** The row
   claimed the pump object "does not define" `volume_ul`. `SyringePump` lives in the fluidics tree, so
   that claim is generation-specific and was being made under a `SQUID-SIDE` section scope it cannot
   inherit. Verified in both trees before attributing: `self.volume = syringe_ul` at
   `fv2/software/fluidics/control/syringe_pump.py:28` and at
   `sf/software/fluidics/control/syringe_pump.py:28`, with `self.volume_ul` absent from each. The claim
   holds identically in both, so it is `{BOTH}`, and the row now carries `{SQUID-SIDE}` on the facade
   half and `{BOTH}` on the pump half — two tokens, one sentence — plus one `[ABSENT …]` per tree
   instead of an unattributed assertion.
3. **The opening paragraph promised brace tokens the artifact did not contain.** It said "the few claims
   that depend on which fluidics generation is behind the seam carry their own brace token" while
   `grep -oE '\{(PINNED|SF@HEAD|BOTH|SQUID-SIDE)\}'` returned nothing. A promise of a token is not a
   token. The paragraph now names both token-bearing claims, states the count, and gives the grep that
   confirms it.

**One case examined and deliberately left as a section-scope claim.** `§5.1`'s module count now carries
`{PINNED}` on the 6 modules under `software/fluidics_v2/` and `{SQUID-SIDE}` on the 14 in the parent
repository, because those are two counts over two trees in one sentence. By contrast the
`sys.path.append` claim in `§1` names `software/fluidics_v2/software/` as what a relative path resolves
to; that is path arithmetic over a parent-repository source line and asserts nothing about the tree's
contents, so it stays under the section scope. Recorded so the decision is auditable rather than silent.

## 10. Self-containment and quarantine rules

| Assertion | Result | Derivation |
|---|---|---|
| `recon-` appears only in `_Provenance:` lines (NFR-9.1) | PASS | `grep -n 'recon-' … \| grep -v '^[0-9]*:_Provenance:'` → no output |
| No `SHALL` | PASS | `grep -c SHALL` → `0` |
| No remediation outside a fence (FR-21.2, NFR-5) | PASS | No fence exists; no "should", "would require", patch, diff or edit instruction appears against any file outside `spec-memory/`. Consequence statements are `[INFERENCE]` with a basis and describe what the code does |
| Writes confined to `spec-memory/` | PASS | Two files: `spec-memory/map-04-squid-integration.md`, `spec-memory/checks/selfcheck-task-05.md` |

## 11. Sibling-specification citation rule (NFR-8)

| Assertion | Result | Derivation |
|---|---|---|
| Citations are identifier plus path and line | PASS | Seven citations of the form `` `SIA-…` … (`.specs/features/scheduler-instrument-api/requirements.md:NN`) `` at lines `15`, `28`, `55`, `60`, `64`, `80`, `132` |
| No requirement body copied | PASS | Each cited line is the identifier line itself (`sed -n '15p;28p;…'` returns `**SIA-CONN**`, `**SIA-LIFE-001**`, …), so no body could have been transcribed. Each ≤ 10-word pointer was also grepped against the sibling file: `transport endpoint` → 0, `lifecycle entry point` → 0, `YAML-driven acquisition` → 0, `labware-format query` → 0, `GUI entry point` → 0, `batch entry point` → 0 |
| Pointers ≤ 10 words | PASS | Longest is `method registry` (2 words). It does occur in the sibling file (`grep -ic` → `3`) because it is that document's own section title; a section title used as a pointer is what the rule prescribes |
| Root notes cited by heading anchor | PASS | `Full Scheduling Stack.md:7`, `:82`, `:143`, `:212` (the four layer headings) and `:3`. The file has 649 lines |

## 12. Repair 1 — the four comma-bearing `scope=` values

The lead's diagnosis is correct in mechanism and it applies here, though the specific `rg` silent-partial
failure did not: `grep -noE 'predicate=`[^`]*`' … | grep ','` shows that **no command-form predicate in
this artifact ever contained a comma**. The only commas inside a `predicate=` field are in the two
`enum:` forms, which the executor skips by construction. So nothing was silently searching a partial
scope. What was wrong is the `scope=` side: four values were multi-valued against
`map-00 §1.4.1`'s singular `<path-or-glob>`, and one of the four declared a scope the command did not
actually cover — which is the same defect arriving by a different route.

| Was | Problem | Now | Fresh output |
|---|---|---|---|
| `scope=`the Fluidics class body, software/control/fluidics.py:21-322`` (`§1.1` `[PREDICATE-COMPLETE …]`) | Prose label plus an anchor in one value | `scope=`software/control/fluidics.py:21-322``, with a new sentence justifying why a whole-file predicate is sound for a class-body scope, backed by `[COUNT n=1 predicate=`grep -c '^class ' software/control/fluidics.py`]` | `grep -c '^class '` → `1`, at `:21`; file ends at 322, so every four-space `def` the predicate matches is a member of that class |
| `scope=`the controller, the worker and the facade`` (`§2.1` `[ABSENT …]`) | One token, three files, prose scope | **Split into three adjacent `[ABSENT …]` tokens**, one file per token, each with a single-path predicate | Each re-run independently and each returns empty: `software/control/core/multi_point_controller.py` → 0 lines; `software/control/core/multi_point_worker.py` → 0; `software/control/fluidics.py` → 0. The original combined claim was correct, but only now is each third verifiable on its own |
| `scope=`software/, excluding software/fluidics_v2/`` (`§5.1` `[PREDICATE-COMPLETE …]`) | **Real mismatch:** the predicate was `grep -rli fluidic --include='*.py' software/`, which searches the submodule too, while the scope claimed it excluded it | Predicate now carries the exclusion where it executes — `grep -rli fluidic --include='*.py' software/ \| grep -v software/fluidics_v2/` — and `scope=`software/`` | Returns the 14 parent-repository modules the `§5.1` rows are drawn from |
| `scope=`software/, excluding software/fluidics_v2/`` (`§5.1` `[COUNT n=14 …]`) | Exclusion was already in the command; the scope restated it as a second value | `scope=`software/`` | `grep -rli fluidic --include='*.py' software/ \| grep -vc software/fluidics_v2/` → `14` |

**Two new `[COUNT …]` tokens were added so the 14 is decomposable rather than asserted:** 20 matching
modules under `software/` before the filter
(`grep -rli fluidic --include='*.py' software/ | wc -l` → `20`) and 6 of them under
`software/fluidics_v2/` (`… | grep -c software/fluidics_v2/` → `6`). 20 − 6 = 14, and each figure now has
its own re-runnable predicate.

**Result:** `grep -noE 'scope=`[^`]*`' … | grep ','` returns nothing. 58 `scope=` values, none
multi-valued. All 53 executable predicates re-run with zero stderr and zero mismatches (§7).

**One convention decision, recorded because it looks inconsistent on purpose.** The two cross-tree
`[ABSENT …]` tokens added by Repair 2 use real filesystem paths in `predicate=`
(`software/fluidics_v2/software/…`, `fluidics/software/…`) but the `map-00 §1.3` prefix form in `scope=`
(`fv2/…`, `sf/…`). A predicate must be executable as written; a scope must be resolvable by the §1.3
substitution table. Those are different requirements and the fields are allowed to differ.

## 13. Errors found in my own drafting, and fixed

Recorded because each was a real defect the checks caught.

1. **A miscount in `§1.1`.** The draft said 19 method definitions; `grep -c '^    def '` returns `24`
   (16 public + 3 dunder + 5 single-underscore). The 19 was a subtotal mislabelled as the total.
2. **Four `[ABSENT …]` predicates whose scope was a line range but whose command searched a whole
   file**, so a re-run would return matches outside the scope and read as a contradiction. Each was
   replaced with either a genuinely empty whole-file predicate (`grep -n 'self\.fluidics\.'
   software/control/microscope.py`, `grep -n 'sorted(rounds)\|set(rounds)' …`, `grep -n
   'fluidics=fluidics' software/control/gui_hcs.py`) or a `[COUNT …]` over the whole file with the
   matching line numbers enumerated so range membership is checkable.
3. **Two `[COUNT …]` values wrong by one.** `fluidics.initialize()` occurs twice, not once — the second
   is the commented-out call at `software/control/widgets.py:9869`. `log_callback =` occurs twice in
   `software/control/`, not once. Both now state the true count and identify each occurrence.
4. **A predicate that could not return empty by construction:** `grep -rn 'get_syringe_pump_volume'`
   matches the definition. Narrowed to `\.get_syringe_pump_volume(`, which matches a call, not a `def`.
5. **Two `∈ {Yes, No}` cells carried a parenthetical.** The `§5.1` row bundling four modules was split
   into two rows with distinct booleans; `§5.2`'s `SIA-LAB` row now reads `` `No` `` with the nuance in
   the anchor column.
6. **An `[INFERENCE]` whose `basis:` had wrapped onto the next line**, invisible to a line-oriented
   check. Reflowed.
7. **A token wrapped in backticks.** The first draft of Repair 2's cross-tree citation wrote
   `` `[ABSENT: …]` `` inside a table cell, which nests backticks inside the token's own backticked
   fields and would defeat the extractor. Unwrapped.

## 14. Friction to pass upstream

1. **`\|` is ambiguous inside a `predicate=` field, and this is now load-bearing.** A markdown table cell
   must escape a shell pipe as `\|`, and grep BRE alternation is *also* `\|`. My first re-runner
   unescaped every `\|` and silently broke ten alternation patterns into invalid shell fragments — the
   same failure shape the lead found with comma-suffixed paths, and for the same reason: the command
   still ran and still produced plausible output. This artifact avoids the collision by never combining
   both in one predicate (a table-cell predicate uses `\|` for exactly one purpose; prose predicates use
   a bare `|` for the shell pipe), but the harness needs an explicit rule, because `map-01 §1` already
   ships `git ls-files \| wc -l` as an escaped shell pipe and nothing distinguishes the two uses
   textually. **Suggested rule for Task 12: unescape `\|` to `|` only when the following token is a
   whitelisted command name.**
2. **A predicate that writes to stderr but still exits with output must be treated as a failure.** This
   is the general form of the lead's `rg` finding. My re-runner now captures stderr and fails on any
   non-empty stderr; the harness should do the same, because both the comma-path case and the
   broken-alternation case above produce output *and* a diagnostic.
3. **`wc -l <path>` prints the count *and* the path.** A strict "compare stdout to `n`" comparator fails
   a correct token. The comparison must extract the numeric field. Three tokens here use that form and
   `map-01` uses it too.
4. **`design.md §4.10` sizes `map-04` at ~300 lines**; a faithful FR-19.3 table with a per-row basis
   clause, FR-20's two-boolean split, and the Repair 1 token splits lands at 410. Size is an authoring
   target, not a requirement, so this is recorded rather than treated as a defect.
5. **An evidence-base anchor for a dead configuration key does not resolve where the report puts it.**
   `recon-fluidics.md §3` places `FLUIDICS_SEQUENCE_PATH` in
   `configuration_Squid+_H117_ORCA_LDI_Andor.ini:8`; the key is actually at
   `software/configurations/configuration_Squid+_H117_ORCA_Andor.ini:8` (no `LDI_`). The dead-key claim
   belongs to `map-03 §2.2`, so this artifact cites neither spelling as a behavioural anchor — it states
   only that no Python reads the key, with a predicate. Passing the discrepancy to whoever owns
   `map-08 §2`.
6. **`recon-fluidics.md §3` under-counts `_abort_due_to_error` call sites** as two (`:552`, `:1082`).
   `grep -c '_abort_due_to_error()' software/control/core/multi_point_worker.py` → `8`. The finding is
   unaffected — none of the eight reaches a facade method — but this artifact records `8` with its
   predicate.
7. **`recon-fluidics-v2.md §8` describes `get_port_list` as hardcoding 1–28 "rather than deriving it
   from the config".** Both halves are true of different branches of the same method: the empty-input
   branch derives its default from `len(self.fluidics.available_port_names)`
   (`software/control/widgets.py:10203`) while the parsing branches use the literal `28` (`:10213`,
   `:10221`). Stated here as the branch disagreement it is.

## 15. Completeness-word adjudication

`map-00 §1.4.3` routes a completeness word found outside a mandatory site to a three-outcome
adjudication. A scan for `every|all|only|sole|complete|exhaustive|none|nothing|no other` returns 32
hits in the repaired artifact:

- **3 are the mandatory-site captions themselves** — `exhaustive` in "not asserted exhaustive" on the
  caption line above each of `§1.1`, `§3` and `§5.2`'s tokens. In claim position and qualified.
- **11 are population claims carrying an adjacent `[ABSENT …]` or `[COUNT …]` token on the same line**,
  which makes each predicate-scoped at the point of use even where the site is not one of
  `design.md §2.14`'s.
- **18 are not in claim position over a discovered population** — readings of a named code body (for
  example "`close()` names none of them", scoped to a four-line function), loop or ordering descriptions
  ("every whole `dt` already elapsed"), conditionals ("holds only while", "names … only when"), or
  disclaimers ("not about every possible input"). Lines: 33, 53, 69 (×3), 83, 85, 98, 108, 118, 156,
  165, 174, 259, 320, 331, 346, 404. One of these — "releases nothing at exit", line 118 — is a
  population claim whose `[COUNT n=1 …]` sits on the line immediately above rather than the same line,
  so it is qualified in fact though not by a same-line grep.

3 + 11 + 18 = 32, which accounts for the scan in full.

**Five sentences were reworded** during the first self-check rather than left to adjudication, because
they asserted a discovered-population claim with no adjacent token: the lifecycle intro ("only the
middle one touches hardware" → the phases are named), the round-list paragraph ("nothing revalidates
the pair" → passive, plus the three `[ABSENT …]` tokens of Repair 1), the e-stop latch consequence (now
backed by `[COUNT n=5 …]` over `emergency_stop_called`), `§5.1`'s controller row ("every write comes
from one of the rows above" → "its writes arrive from the rows above"), and `§5.3`'s serialisation
sentence ("the only serialisation anywhere" → "the one serialisation the in-process path carries"). The
`Load Sequences` row additionally gained an `[ABSENT …]` for `FLUIDICS_SEQUENCE_PATH`.

No hit is left unadjudicated, and none requires a new row in `design.md §2.14` — which this task may
not modify in any case.

## 16. Overall

**PASS.** All completion-criterion assertions hold, and both of the team lead's repairs are applied and
verified rather than asserted:

- Sections `§1`–`§5` with the seven specified blocks; `§5.3` prose.
- Four `[PREDICATE-COMPLETE …]` sites carrying five instances, `§5.1` holding both an `enum:` and a
  command form; **`§4` carries none**.
- **FR-20 answered separately:** two distinct boolean columns, both populated and enum-clean on all ten
  `§5.1` rows, with three rows where the two answers differ.
- Zero occurrences of either banned anchor literal; zero `FLA-` literals; zero `SHALL`.
- 207 line-bearing anchors resolved against their files' real lengths, `fv2/` and `sf/` prefixes
  substituted.
- 53 executable predicates re-run: zero stderr, zero non-empty absences, zero count mismatches.
- Zero multi-valued `scope=` values across 58 tokens (Repair 1).
- Two prose attributions found and repaired, one unfulfilled token promise made true; four brace tokens
  now present where none existed (Repair 2).

No verdict in this record is marked FAIL, and no defect was left unfixed. The seven items in §14 are
friction and evidence-base discrepancies owned by other tasks, not unrepaired defects in this artifact.
