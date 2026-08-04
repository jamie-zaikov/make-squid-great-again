# Self-check — Task 4 (`map-03-fluidics-orchestration.md`)

Pre-harness verification log for Task 4, sub-task 4.9. Every figure below was derived by running the
recorded command at the moment this file was written, after the last edit to
`spec-memory/map-03-fluidics-orchestration.md`. Nothing here is carried from `design.md`, from
`tasks.md`, from a reconnaissance report, or from the first revision of this file.

**Subject:** `spec-memory/map-03-fluidics-orchestration.md`, 520 lines
(`wc -l < map-03-fluidics-orchestration.md` → `520`).
**Commands used:** `wc`, `grep`, `rg`, `git grep`, `git ls-files`, `sed`, plus one `python3` runner
used only to extract tokens from the artifact's own text, execute each recorded `predicate=` against
its resolved `scope=`, count table columns and rows, and resolve anchors. It reads, never writes, and
never executes application code.

**Revision note.** This file was rewritten in full after the compound-scope repair (CF-6). Every
count and every line number below was re-derived after that repair; none is carried over.

---

## A. Assertions required by Task 4's completion criterion

| # | Assertion | Command / method | Result | Pass |
|---|---|---|---|---|
| A1 | numbered sections `§1`–`§2` present, in order | `grep -n '^## '` | `## 1.` at line 16, `## 2.` at line 358. `grep -c '^## '` → `2`; `grep -c '^### '` → `9` (`§1.1`–`§1.5`, `§2.1`–`§2.4`) | pass |
| A2 | the six specified structured blocks are present, and no seventh | `grep -c '^\|---'` → `6`; python walk of each table's header and data rows | `§1.1` two tables (4 cols / 8 rows and 4 cols / 10 rows), `§1.3` one (5 cols / 25 rows), `§1.5` one (4 cols / 23 rows), `§2.1` one (5 cols / 5 rows), `§2.2` one (5 cols / 6 rows). Six blocks, matching `design.md` §4.10's counting rule for `map-03`. `§1.2`, `§1.4`, `§2.3`, `§2.4` carry prose and lists, no table | pass |
| A3 | exactly five `[PREDICATE-COMPLETE …]` tokens | `grep -c 'PREDICATE-COMPLETE'` | `5`, and the count is the instance count: no fenced block exists (a scan for lines beginning with a triple-backtick or triple-tilde fence delimiter returns `0`) and no elided-payload form appears, so there is no mention to discount | pass |
| A4 | the five tokens sit at `§1.1`, `§1.3`, `§2.1`, `§2.2`, `§2.3` | python walk recording the enclosing `###` heading per token line | line 22 → `§1.1`; 196 → `§1.3`; 390 → `§2.1`; 440 → `§2.2`; 465 → `§2.3`. Five sites, one token each; no other section carries one | pass |
| A5 | every token well-formed, and **every `scope=` singular** | `grep -c 'scope=\`[^\`]*\` and \`'` → `0`; `grep -c 'scope=\`[^\`]*\`, \`'` → `0`; then inspect each of the 35 predicate-bearing tokens | all 35 have one backticked `predicate=` and exactly one backticked `scope=`. The five completeness tokens are command form, as `design.md` §2.14 requires at all five sites; none is an `enum:` form | pass |
| A6 | each completeness token sits on the line immediately below its caption | read lines *n*−3…*n*−1 per token | `§1.1` caption 20-21 → token 22; `§1.3` 193-195 → 196; `§2.1` 387-389 → 390; `§2.2` 437-439 → 440; `§2.3` 463-464 → 465 | pass |
| A7 | `§1.5` visibly inherits `§1.1`'s token rather than adding its own | `grep -n 'inherits'` | line 28 (`§1.1`): "`§1.5` inherits this token; it adds none of its own." Line 317 (`§1.5`): "This section inherits the token declared at `§1.1` and adds none of its own." `§1.5` carries no token of its own (A4) | pass |
| A8 | **every predicate re-run against its own scope, output matching the record** | see section B — 35 tokens executed as `<predicate> <resolved scope>` | `35` runs, `0` mismatches: 5 completeness (21, 25, 6, 40, 6 output lines), 20 absence (all empty), 10 count (each equal to its `n=`) | pass |
| A9 | `Change kind` values inside the closed vocabulary | count each permitted value as a whole cell | `renamed` 4, `renested` 4, `revalued` 6, `added` 5, `removed` 1, `strictness` 3 → `23`, equal to the `§1.5` data-row count. Every third cell is exactly one permitted value, backticked and alone | pass |
| A10 | FR-10.1's two anchor columns non-blank on every row | inspect the declaration cell and the reader/override cells of each of the six `§2.2` rows | row 1 `waste_port`: 2 declaration anchors, reader two `[ABSENT …]` (one per target), override three `[COUNT …]` plus five anchors. row 2 `ports_allowed`: 2 declaration anchors, reader 1 anchor + two `[ABSENT …]`. row 3 `use_temperature_controller`: 1 + 4 + 1. row 4 `temperature_controller`: 1 + 1. row 5 `tubing_fluid_amount_ul`: declaration `[ABSENT …]` standing in place of an anchor per `map-00 §1.4.2`, reader 1 anchor. row 6 `FLUIDICS_SEQUENCE_PATH`: 1 declaration anchor, reader `[ABSENT …]` + the override-loop anchor. No blank and no bare `—` in either mandatory position | pass |
| A11 | the telemetry disposition table does not appear here | grep for each of `design.md` §4.7a's nine column headers | `0` hits for `Wire location`, `Decode anchor`, `Disposition`, `Persisted in production`, `Consumer` as headers; the six actual headers are those in A2. The temperature-control comparison is cross-linked to `map-02 §3.5` (line 261), not restated | pass |
| A12 | no `FLA-U-###` or `FLA-F-###` literal | `grep -c 'FLA-'` | `0` — nothing dangles before Task 7 and Task 9 allocate | pass |
| A13 | FR-10.2's cross-link is an `[UNKNOWN …]` token, never a guessed identifier | `grep -n '\[UNKNOWN: '` | `2`, at lines 516 and 518, both in `§2.4`, each phrased as a question per `map-00 §1.5`, with `map-08 §1` named as the register that will carry them | pass |
| A14 | every anchor resolves | for each backticked `path:line[-line]`, substitute the `map-00 §1.3` root, confirm the file exists, compare the cited lines against its newline count | `266` anchors, `34` distinct files, `0` failures — no missing file, no out-of-range line, no reversed range | pass |
| A15 | one `_Provenance:` line per `##` heading, each the last line of its section | `grep -c '^## '` → `2`; `grep -c '^_Provenance:'` → `2` | line 354 closes `§1` (blank line and `---` rule follow, before `## 2.` at 358); line 520 closes `§2` and is the file's last line | pass |
| A16 | `recon-` appears only on `_Provenance:` lines | `grep -n 'recon-'` against `grep -n '^_Provenance:'` | two occurrences, both on those two lines. `0` violations of `map-00 §1.7` | pass |
| A17 | target labels throughout, **and each split token labelled with what it measures** | `grep -o '{PINNED}\|{SF@HEAD}\|{BOTH}\|{SQUID-SIDE}' \| wc -l` → `161`; then inspect the four split sites | `§1.3`'s and `§2.2`'s `Target` columns are populated on all 25 and 6 rows. At the four sites where one claim became two tokens, each token carries the label of its own scope: `temp-poller-never-started` → `{PINNED}` for `fv2/software/`, `{SQUID-SIDE}` for `software/control/`; `waste_port` reader → the same pair, and the row's `Target` cell reads `{PINNED}` and `{SQUID-SIDE}`; `ports_allowed` → `{PINNED}` + `{SQUID-SIDE}`, with the `Target` cell amended to say the declaration is `{PINNED}` and the second reader token `{SQUID-SIDE}`; the valve/disc-pump simulation absence → `{PINNED}` + `{SF@HEAD}` in place of the earlier single `{BOTH}` | pass |
| A18 | no banned attribution synonym in attributive position | `grep -inE 'the pin\b\|the old tree\|the sibling tree\|the new tree\|upstream'` | `0` hits. Every `HEAD` occurrence is inside the label `SF@HEAD`; `v2` occurs only in the `fv2/` root and in the quoted format name `config_version: '2.0'` | pass |
| A19 | no unqualified completeness word in claim position outside the five sites | word-bounded case-insensitive scan for `complete`, `completeness`, `exhaustive`, `every`, `all`, `only`, `sole`, `the exact set` | the only residual hits are the five site captions themselves (lines 20-21, 193-195, 387-389, 437-439, 463-464), each carrying its token on the next line. `grep -nw 'only'` → `0`. Two hits introduced by the CF-6 repair prose (lines 409, 413) were reworded rather than left to adjudication | pass |
| A20 | nothing prescriptive, and no fence | `grep -c 'SHALL'` → `0`; `grep -inE '\bshould\b\|\bmust\b\|would require\|would involve\|recommend'` → `0`; `grep -c 'NON-NORMATIVE'` → `0`; a triple-backtick / triple-tilde fence-delimiter scan → `0` | descriptive throughout; no non-normative block, which `map-00 §1.6` permits (at most one, not at least one); no remediation or edit instruction against any file outside `spec-memory/` | pass |
| A21 | each `[INFERENCE]` carries a `basis:` | `grep -o '\[INFERENCE\]' \| wc -l` → `5`; `grep -o 'basis:' \| wc -l` → `5` | one `basis:` per inference, in the same sentence or its parenthetical: the estimator `KeyError` (line 182), the temperature busy-spin (261), the pinned CLI `NameError` (427), the simulation-branch `KeyError` (449), the facade's unreachable temperature controller (450) | pass |
| A22 | collection tokens well-formed and slug-shaped | `grep -o '\[FINDING: ' \| wc -l` → `18`; distinct slugs → `17` | 18 instances over 17 lowercase-hyphen slugs. The repeated slug is `eta-missing-config-key`, cited in `§1.2` and in `§2.2` row 5 — one register row, two citing sites. `oc-priming-stub` reuses the slug `map-00 §1.5` uses in its own worked example, so both resolve to one row | pass |
| A23 | **no `\|` inside a `predicate=` that sits in a table cell, and every table row aligned to its header** | split each table row on unescaped `\|` and compare the cell count with the declared header; separately, scan each backticked span on a table row for an unescaped pipe; and check backtick parity per line | all six tables align: `4/8`, `4/10`, `5/25`, `4/23`, `5/5`, `5/6` (header cols / data rows), every row matching its header. `0` unescaped pipes inside a table cell. `0` odd-backtick lines. The two predicates that do contain an alternation pipe — `§1.1`'s `(Optional\|int\|float\|bool\|str\|Literal)` and `§2.3`'s `(SelectorValve\|DiscPump)` — both sit on their own prose lines, outside any table, and the four `wc -l` pipelines that had been in table cells were removed by the CF-6 repair, so no counting predicate ends in a pipe anywhere | pass |
| A24 | **`design.md` §2.14's section partition audited for this artifact** | list every `###` section, check membership in §2.14's mandatory-site list or its no-qualifier list, then scan each section for a completeness word in claim position | §2.14 names `map-03 §1.1`, `§1.3`, `§2.1`, `§2.2`, `§2.3` as mandatory sites, and accounts for `§1.5` inside the `§1.1` row's parenthetical ("FR-9.3's migration mapping in `§1.5` inherits this row's token"). Its no-qualifier list completes the partition for `map-02` explicitly (`design.md:453-459`) and names no `map-03` section, so **`§1.2`, `§1.4` and `§2.4` fall in neither list**. Each is adjudicated by §2.14's first recorded outcome — the word is not in claim position — on mechanical evidence: a per-section scan for `complete`, `completeness`, `exhaustive`, `every`, `all`, `only`, `sole` returns `0` hits in `§1.2` (lines 95-190), `0` in `§1.4` (270-314), `0` in `§1.5` (315-357) and `0` in `§2.4` (495-520), while the five token-bearing sections carry hits only in the caption line adjacent to their token. `design.md` §4.10 does name all three as prose sections that produce no structured block, so no subsection had to be created and the artifact's structure was not forced to fit the list | pass |

---

## B. Every predicate token, executed against its own scope

Composition rule used, taken from `map-00 §1.4.2`'s worked example, in which `predicate=` holds the
search command and `scope=` holds the search root that command is given: each token was run as
*predicate* followed by its resolved scope, from the repository root, with `fv2/` →
`software/fluidics_v2/`, `sf/` → `fluidics/`, and `/` → the repository root itself.

**Two runner defects found and fixed while building this table, both of which had produced false
passes.** They are recorded because the same traps will hit the Task 12 harness.

1. **A path-less `rg` predicate reads stdin in a non-interactive runner.** Executed with no path
   argument and a non-TTY stdin, `rg` searches standard input, finds nothing, and exits 1 — which an
   absence check reads as a confirmed absence. Every `[ABSENT …]` in this artifact "passed" that way
   in the first run. The scope must be passed to the command as its search root, as it is below.
2. **A predicate carrying its own path or pathspec is not composable.** Appending a scope to
   `ls fv2/…/config.py`, to `git grep -n … -- 'software/*.py'`, or to
   `git ls-files 'merfish_config/*' 'software/merfish_config/*'` changes what is searched. Those
   three were rewritten to composable forms (`rg --files --glob 'config.py'`,
   `rg -n … --glob '*.py'`, and two `git ls-files` tokens with the path in `scope=`), and the four
   predicates that piped into `wc -l` were replaced by per-file `rg -c` counts, since a scope cannot
   be appended past a pipe.

| Site / claim | Family | Predicate | Scope | Recorded | Output now | Pass |
|---|---|---|---|---|---|---|
| `§1.1` schema field set | `PREDICATE-COMPLETE` | `rg -n -e '^sequence_name,' -e '^    [a-z_]+: (Optional\|int\|float\|bool\|str\|Literal)' --glob '**/sample_sequences/*.csv' --glob '**/fluidics/sequences.py'` | `/` | 21 lines over 3 files: 2 CSV headers (8 columns) + 19 field declarations (10 distinct names) | `21` lines; the two CSV headers are identical and yield 8 columns; the 19 field lines yield 10 distinct names; the tables have 8 and 10 rows | pass |
| `§1.1` `include` unread in the pinned package | `ABSENT` | `rg -n "'include'"` | `fv2/software/fluidics/` | no match | empty | pass |
| `§1.1` `use_ports` undeclared in the CSVs | `ABSENT` | `rg -n 'use_ports' --glob '*.csv'` | `fv2/software/sample_sequences/` | no match | empty | pass |
| `§1.2` abort polling, pinned flow cell | `COUNT` | `rg -c 'is_aborted'` | `fv2/software/fluidics/merfish_operations.py` | `n=6` | `6` | pass |
| `§1.2` abort polling, pinned open chamber | `ABSENT` | `rg -c 'is_aborted'` | `fv2/software/fluidics/open_chamber_operations.py` | no match | empty | pass |
| `§1.2` abort polling, sibling flow cell | `COUNT` | `rg -c 'is_aborted'` | `sf/software/fluidics/merfish_operations.py` | `n=8` | `8` | pass |
| `§1.2` abort polling, sibling open chamber | `COUNT` | `rg -c 'is_aborted'` | `sf/software/fluidics/open_chamber_operations.py` | `n=29` | `29` | pass |
| `§1.2` abort polling, shared temperature helper | `COUNT` | `rg -c 'is_aborted'` | `sf/software/fluidics/sequence_utils.py` | `n=1` | `1` | pass |
| `§1.2` estimator key undeclared | `ABSENT` | `rg -n 'tubing_fluid_amount_ul' --glob '*.json'` | `fv2/software/sample_config/` | no match | empty | pass |
| `§1.3` operations method set | `PREDICATE-COMPLETE` | `rg -n '^    def ' --glob '**/fluidics/*_operations.py'` | `/` | 25 lines over 4 files (12 pinned, 13 sibling) | `25` lines; the table has 25 rows | pass |
| `§1.3` poller never started, pinned tree | `ABSENT` | `rg -n 'actual_temp_updating_thread\.start'` | `fv2/software/` | no match | empty | pass |
| `§1.3` poller never started, Squid side | `ABSENT` | `rg -n 'actual_temp_updating_thread\.start'` | `software/control/` | no match | empty | pass |
| `§1.3` no per-application whitelist in the pinned tree | `ABSENT` | `rg -n 'APPLICATION_SEQUENCES'` | `fv2/software/` | no match | empty | pass |
| `§2.1` entry points | `PREDICATE-COMPLETE` | `rg -n 'ExperimentWorker\(' --glob '*.py'` | `/` | 6 construction sites | `6` lines; the bullet list has 6 entries | pass |
| `§2.1` `RUN_FLUIDICS` reads, microscope | `COUNT` | `rg -c 'RUN_FLUIDICS'` | `software/control/microscope.py` | `n=2` | `2` | pass |
| `§2.1` `RUN_FLUIDICS` reads, HCS GUI | `COUNT` | `rg -c 'RUN_FLUIDICS'` | `software/control/gui_hcs.py` | `n=9` | `9` | pass |
| `§2.1` machine files enabling fluidics | `COUNT` | `git grep -l 'RUN_FLUIDICS = True'` | `software/configurations/` | `n=2` | `2` listed files — `configuration_Squid+_H117_ORCA_Andor.ini`, `configuration_Squid+_H117_ORCA_LDI_Fluidics.ini` | pass |
| `§2.1` no configuration module in the pinned tree | `ABSENT` | `rg --files --glob 'config.py'` | `fv2/software/fluidics/` | no match | empty (the same predicate over `sf/software/fluidics/` returns `control/config.py`, which is the contrast the claim draws) | pass |
| `§2.1` gate absent from the flow-cell config | `ABSENT` | `rg -n 'use_temperature_controller'` | `fv2/software/sample_config/MERFISH_config.json` | no match | empty | pass |
| `§2.2` declared config keys | `PREDICATE-COMPLETE` | `rg -n '^\s+"[a-z_]*[a-z]":' --glob '*.json'` | `fv2/software/sample_config/` | 40 declaration lines, 21 distinct keys | `40` lines; `rg --no-filename -o '"[a-z_]*[a-z]":' \| sort -u \| wc -l` → `21` | pass |
| `§2.2` `waste_port` unread, pinned tree | `ABSENT` | `rg -n "config\[.syringe_pump.\]\[.waste_port.\]"` | `fv2/software/` | no match | empty | pass |
| `§2.2` `waste_port` unread, Squid side | `ABSENT` | `rg -n "config\[.syringe_pump.\]\[.waste_port.\]"` | `software/control/` | no match | empty | pass |
| `§2.2` hardcoded `3`, pinned GUI | `COUNT` | `rg -c 'waste_port=3'` | `fv2/software/gui.py` | `n=2` | `2` | pass |
| `§2.2` hardcoded `3`, pinned CLI | `COUNT` | `rg -c 'waste_port=3'` | `fv2/software/run_sequences.py` | `n=2` | `2` | pass |
| `§2.2` hardcoded `3`, facade | `COUNT` | `rg -c 'waste_port=3'` | `software/control/fluidics.py` | `n=1` | `1` | pass |
| `§2.2` `ports_allowed` unread outside the pinned GUI | `ABSENT` | `rg -n 'ports_allowed' --glob '*.py' --glob '!gui.py'` | `fv2/software/` | no match | empty | pass |
| `§2.2` `ports_allowed` unread by the facade | `ABSENT` | `rg -n 'ports_allowed'` | `software/control/fluidics.py` | no match | empty | pass |
| `§2.2` top-level gate name never declared | `ABSENT` | `rg -n '^  "use_temperature_controller"' --glob '*.json'` | `fv2/software/sample_config/` | no match | empty | pass |
| `§2.2` estimator key undeclared (second citation) | `ABSENT` | `rg -n 'tubing_fluid_amount_ul' --glob '*.json'` | `fv2/software/sample_config/` | no match | empty | pass |
| `§2.2` `FLUIDICS_SEQUENCE_PATH` unread | `ABSENT` | `rg -n 'FLUIDICS_SEQUENCE_PATH' --glob '*.py'` | `software/` | no match | empty | pass |
| `§2.3` simulation classes | `PREDICATE-COMPLETE` | `rg -n '^class \w*Simulation' --glob '**/fluidics/control/*.py'` | `/` | 6 classes, 3 per tree | `6` lines | pass |
| `§2.3` no valve/disc-pump simulation, pinned | `ABSENT` | `rg -n '^class (SelectorValve\|DiscPump)\w*Simulation'` | `fv2/software/fluidics/` | no match | empty | pass |
| `§2.3` no valve/disc-pump simulation, sibling | `ABSENT` | `rg -n '^class (SelectorValve\|DiscPump)\w*Simulation'` | `sf/software/fluidics/` | no match | empty | pass |
| `§2.4` deployed config not tracked (root path) | `ABSENT` | `git ls-files` | `merfish_config/` | no output | empty | pass |
| `§2.4` deployed config not tracked (software path) | `ABSENT` | `git ls-files` | `software/merfish_config/` | no output | empty | pass |

`35` tokens, `0` mismatches, `0` compound scopes, `0` piped predicates.

**One claim deliberately carries no token.** `§2.1`'s statement that `sf/software/server.py` is
untracked at the recorded commit concerns tracked-ness in the *nested* checkout, which no command
composed against a scope in this repository can settle — `git ls-files` run from the parent root
returns nothing for any path under `sf/`, so a token there would pass for the wrong reason. The
statement instead cites `map-00 §2.2`, which records the working-tree state, and says in the text why
it carries no token.

---

## C. Scope discipline

| # | Assertion | Result |
|---|---|---|
| C1 | writes confined to `spec-memory/` | two files written: `spec-memory/map-03-fluidics-orchestration.md` and this file, both under the gitignored `spec-memory/` path (`.gitignore:20-21`), so neither appears in `git status --porcelain`. No file outside that directory was created or edited by this task; the modifications `git status` reports in the parent repository and in the nested checkout predate it and belong to other work |
| C2 | no material owned by another task restated | the telemetry disposition table (`map-02 §4`) is absent (A11); the per-generation temperature-control comparison is cross-linked to `map-02 §3.5`; the five-point facade incompatibility to `map-01 §2`; the facade API, GUI action map and acquisition coupling are left to `map-04` and referenced by section number. No other `map-*` artifact was read |
| C3 | requirement coverage | FR-9 → `§1.1`, `§1.2`; FR-9.1 → `§1.3`; FR-9.2 → `§1.4`; FR-9.3 → `§1.5`; FR-10 → `§2.1`, `§2.3`; FR-10.1 → `§2.2`; FR-10.2 → `§2.4`. FR-1.3 → the two `_Provenance:` lines; NFR-1.2 → 20 `[ABSENT …]` instances; NFR-1.3 → 10 `[COUNT …]`; NFR-2 → 5 `[INFERENCE]` with `basis:`; NFR-3 → the `map-01` pointer in the preamble |
| C4 | authoring targets | `design.md` §1.1 sizes `map-03` at ≈300 lines; the artifact is 520. The overrun sits in `§1.3` (25 anchored rows) and `§1.5` (23 rows), both populations fixed by a re-run predicate, plus the CF-6 split, which turned four single claims into eight tokens. Recorded, not repaired: trimming either table would break the predicate match asserted in A8 |
| C5 | convention gap logged upstream | the compound-scope rule this repair implements is stated in neither `map-00 §1.4` nor `design.md`; it is carried as CF-6 for Task 11. This artifact now models the intended form — one token per target, each with a singular `scope=` — at four sites, and states the reason inline at two of them |
