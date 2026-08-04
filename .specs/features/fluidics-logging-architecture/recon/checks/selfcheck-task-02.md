# Self-check — Task 2 (`map-01-divergence.md`)

Pre-harness verification log for Task 2, sub-task 2.7. **Re-derived in full after the code-review
repairs**, not edited in place: every figure below was produced by running the recorded command after
the last edit to `spec-memory/map-01-divergence.md`. Nothing here is carried from `design.md`, from a
reconnaissance report, or from an earlier run of this log.

**Subject:** `spec-memory/map-01-divergence.md`, 440 lines (`wc -l map-01-divergence.md` → `440`).
**Commands used:** `wc`, `grep`, `rg`, `git ls-files`, `ls`, plus one `python3` reader used only to
extract tokens and resolve anchors from the artifact's own text (it reads, never writes, and never
executes application code).

---

## A. Assertions required by Task 2's completion criterion

| # | Assertion | Command / method | Result | Pass |
|---|---|---|---|---|
| A1 | `§2` has exactly five point rows | extract rows matching `^\| \*\*\(` under heading `### 2.1` | `5` rows: `(a)`, `(b)`, `(c)`, `(d)`, `(e)` | pass |
| A2 | each `§2` row has the six specified columns | split each row on `\|` | `6` cells on each of the five rows | pass |
| A3 | every `Mechanical? = no` row has a non-empty `Why no supported path` | inspect cell 5 for `no`, then cell 6 | two `no` rows — `(d)` and `(e)` — both cell 6 non-empty and non-`—`; the three `yes` rows carry `—` | pass |
| A4 | the two non-mechanical rows are the two the evidence base establishes | compare against `recon-fluidics-v2.md` §12b(4) | `(d)` `"Imaging"` sentinel and `(e)` `use_ports` — matches | pass |
| A5 | `§3` has exactly four rows | extract rows matching `^\| \*\*\(` under heading `## 3` | `4` rows: `(1)`–`(4)` | pass |
| A6 | every `§3` row reads `verified`, with the four specified columns | inspect cells 1–4 | `` `verified` `` on all four; `4` cells on each | pass |
| A7 | `§3` sits under its own heading, visibly separated from `§2` | `grep -n '^## '` | `## 3.` at line 291, after `## 2.` at line 184 and before `## 4.` at line 319 | pass |
| A8 | one `_Provenance:` line per `##` heading, each the section's last line | `grep -c '^## '` → `4`; `grep -c '^_Provenance:'` → `4`; then walk each `##` section to its last non-blank, non-rule line | `4` and `4`; single source lines at 180, 287, 315, 416; each is its section's last content line | pass |
| A9 | at most one non-normative fence, and it is the last section | `grep -n 'NON-NORMATIVE'` | one `BEGIN` at line 418, one `END` at line 440 (last line); `owner=deferred-fluidics-remediation`; no heading follows the `END` | pass |
| A10 | zero `FLA-F-###` literals in the file | `grep -cE 'FLA-F-[0-9]{3}'` | `0`; `FLA-U-###` likewise `0`. `FLA-E-001` appears twice, which `map-00 §1.5` fixes in advance as a real identifier | pass |
| A11 | no occurrence of `submodule url` outside a cross-reference to `FLA-E-001` and the fence | `grep -in 'submodule url'` | two lines. Line 167 carries `FLA-E-001` on the same line (the §1.4 point-3 cross-reference). Line 427 is inside the fence (418–440). Neither asserts the URL must change | pass |
| A12 | every anchor resolves | for each backticked `path:line[-line]`, substitute the `map-00 §1.3` root, confirm the file exists, compare the cited line(s) against its newline count | `91` distinct anchors, `0` failures — no missing file, no out-of-range line, no reversed range | pass |
| A13 | every count token in `§4.1` was re-run and matched `n=` | see section B | `8` bracketed count strings in `§4.1`; `7` are instances and each was re-run with the output matching `n=`. The eighth is the table's `Columns`-header string, an elided payload and therefore a mention under `map-00 §1.4`'s token-scope rule, mandated verbatim by `design.md` §4.10 | pass |
| A14 | numbered sections `§1`–`§4` in order, plus one trailing fence | `grep -n '^## '` | `## 1.` (10), `## 2.` (184), `## 3.` (291), `## 4.` (319), then the fence | pass |
| A15 | no `SHALL` outside a quoted sibling-requirement reference | `grep -c 'SHALL'` | `0` occurrences anywhere | pass |
| A16 | `recon-` appears only in `_Provenance:` lines | `grep -n 'recon-'` cross-checked against lines starting `_Provenance:` | every occurrence is on a `_Provenance:` line; `0` violations | pass |
| A17 | no unqualified completeness word in claim position outside `design.md` §2.14's allowlist | scan each line for `complete`, `exhaustive`, `every`, `all`, `the exact set`, `only callers`, `sole` (word-bounded, case-insensitive) | `0` hits anywhere in the file | pass |
| A18 | **no token carries a compound field value** | extract every `[ABSENT …]` / `[COUNT …]` token and test each `scope=` and `predicate=` for a second backticked value joined by `and` | `0` compound tokens; `0` lines matching `` scope=`…` and ` `` | pass |
| A19 | **every `predicate=` path resolves from the repository root** | for each predicate naming a path, resolve it from `/Users/jamie.zaikov/Projects/Squid` | the six single-file / single-tree predicates (`ls` × 2, `rg -c 'pydantic'`, the four rooted `rg` logging predicates) resolve; the `git ls-files` predicates are repository-scoped by construction and run from their `scope=` directory, which §J records | pass |
| A20 | every `[INFERENCE]` carries a literal `basis:` on the same source line | scan for `[INFERENCE]` without `basis:` on that line | `0` | pass |

---

## B. `§4.1` count predicates, re-run verbatim

`git ls-files` predicates run from their `scope=` directory (see §J); `rg` predicates in `§4.1` run
from the scope root shown, and the two logging-configuration predicates carry a rooted path.

| Token | Predicate as recorded | Recorded `n=` | Output now | Pass |
|---|---|---|---|---|
| print sites, `PINNED` | `rg -o --glob '*.py' '\bprint\(' \| wc -l` (from `fv2/software/`) | 76 | `76` | pass |
| print sites, `SF@HEAD` checkout | `rg -o --glob '*.py' '\bprint\(' \| wc -l` (from `sf/software/`) | 100 | `100` | pass |
| print sites, `SF@HEAD` at commit | `rg -o --glob '*.py' --glob '!server.py' '\bprint\(' \| wc -l` | 99 | `99` | pass |
| `logging.getLogger`, `PINNED` | `rg -o --glob '*.py' 'logging\.getLogger' \| wc -l` | 1 | `1` | pass |
| `logging.getLogger`, `SF@HEAD` | `rg -o --glob '*.py' 'logging\.getLogger' \| wc -l` | 1 | `1` | pass |
| telemetry enablement, `PINNED` | `rg -o --glob '*.py' 'log_measurements\s*=\s*True' \| wc -l` | 2 | `2` | pass |
| telemetry enablement, `SF@HEAD` | `rg -o --glob '*.py' 'log_measurements\s*=\s*True' \| wc -l` | 2 | `2` | pass |

## C. `§1`, `§1.2` and `§3` count predicates, re-run verbatim

| Token | Predicate as recorded | Recorded `n=` | Output now | Pass |
|---|---|---|---|---|
| tracked files, `PINNED` | `git ls-files \| wc -l` | 27 | `27` | pass |
| tracked files, `SF@HEAD` | `git ls-files \| wc -l` | 76 | `76` | pass |
| tracked `*.py`, `PINNED` | `git ls-files '*.py' \| wc -l` | 21 | `21` | pass |
| tracked `*.py`, `SF@HEAD` | `git ls-files '*.py' \| wc -l` | 42 | `42` | pass |
| firmware files, `SF@HEAD` | `git ls-files 'firmware/*' \| wc -l` | 18 | `18` | pass |
| test paths, `SF@HEAD` | `git ls-files 'software/tests/*' \| wc -l` | 25 | `25` | pass |
| imports in the facade | `grep -c '^from fluidics' software/control/fluidics.py` | 9 | `9` | pass |
| canonical fields the facade validates (`§3` row 4) | `grep -c '_validate_int_field(row' software/control/fluidics.py` | 7 | `7` | pass |

## D. `[ABSENT …]` predicates, re-run verbatim

Eighteen instances. Each returns the asserted result. The pairs marked *(split)* were one compound
token before the code-review repair and are now one token per tree.

| Claim | Predicate | Output now | Pass |
|---|---|---|---|
| no firmware in `PINNED` | `git ls-files \| grep -c 'firmware/\|\.ino$\|\.cpp$\|\.h$'` | `0` | pass |
| no test suite in `PINNED` | `git ls-files \| grep -c 'test_.*\.py$\|conftest\.py$'` | `0` | pass |
| no CI in `PINNED` *(split)* | `git ls-files \| grep -ci '\.github/\|\.gitlab-ci\|\.circleci/\|workflow'` from `fv2/` | `0` | pass |
| no CI in `SF@HEAD` *(split)* | same predicate, from `sf/` | `0` | pass |
| no packaging metadata in `PINNED` *(split)* | `git ls-files \| grep -c 'setup\.py$\|setup\.cfg$\|requirements.*\.txt$\|Pipfile$\|poetry\.lock$'` from `fv2/` | `0` | pass |
| no packaging metadata in `SF@HEAD` *(split)* | same predicate, from `sf/` | `0` | pass |
| facade calls no `SF@HEAD` loader | `rg -c -e 'config\.load_config' -e 'convert_legacy_config' -e 'sequences\.load_sequences' software/control/fluidics.py` | no match | pass |
| `Imaging` absent from `SF@HEAD` Python | `rg -c 'Imaging' --glob '*.py'` in `fluidics/` | no match | pass |
| `use_ports` absent from the `SF@HEAD` sequence models | `rg -c 'use_ports' software/fluidics/sequences.py` | no match | pass |
| no readback in the `PINNED` selector valve | `rg -c -e 'get_current_position' -e 'get_mcu_status' software/fluidics/control/selector_valve.py` | no match | pass |
| no TEC output-enable in `PINNED` | `rg -c 'TCSW'` in `software/fluidics_v2/software/` | no match | pass |
| no `config.py` in `PINNED` — `§3` row 2 *(rooted)* | `ls software/fluidics_v2/software/fluidics/control/config.py` | `No such file or directory` | pass |
| no `config.py` in `PINNED` — `§4.2` *(rooted)* | `ls software/fluidics_v2/software/fluidics/control/config.py` | `No such file or directory` | pass |
| no schema library in `PINNED` *(rooted)* | `rg -c 'pydantic' software/fluidics_v2/` | no match | pass |
| no logging configuration in `PINNED` — `§4.1` *(split, rooted)* | `rg -c -e 'logging\.basicConfig' -e 'dictConfig' -e 'fileConfig' software/fluidics_v2/software/` | no match | pass |
| no logging configuration in `SF@HEAD` — `§4.1` *(split, rooted)* | `rg -c -e 'logging\.basicConfig' -e 'dictConfig' -e 'fileConfig' fluidics/software/` | no match | pass |
| no logging configuration in `PINNED` — `§4.2` *(split, rooted)* | as the `§4.1` `PINNED` row above | no match | pass |
| no logging configuration in `SF@HEAD` — `§4.2` *(split, rooted)* | as the `§4.1` `SF@HEAD` row above | no match | pass |

## E. Collection tokens emitted

Six `[FINDING: …]` slugs and two `[UNKNOWN: …]` questions. No `FLA-F-###` was invented.

| Slug | Where |
|---|---|
| `tree-size-figures-rest-on-unstated-predicates` | `§1` |
| `first-failure-mode-misattributed-in-evidence-base` | `§2.0` |
| `imaging-sentinel-has-no-sf-head-counterpart` | `§2.1` |
| `use-ports-consumed-but-forbidden-by-sf-head-schema` | `§2.1` |
| `facade-depends-on-pin-staleness-for-runtime-compatibility` | `§3` |
| `pin-advance-decoupled-from-observability` | `§4.2` |

Unknowns: the predicate behind the evidence base's `PINNED` size figures (`§1`); whether the branches
present on one fluidics remote and not the other carry changes unreachable from `main` at `25ce11b…`
(`§1.4`, obtainability blocked by NFR-4.1).

## F. Adjudicated deviations, recorded rather than hidden

1. **`§1` has no `§1.1`, and `§2` has no `§2.2`–`§2.5`.** `design.md` §4.10 places the two-tree
   comparison table at `map-01 §1`, and the traceability rows fix `§1.2`/`§1.3`/`§1.4` and `§2.0`/`§2.6`
   for FR-2.1, FR-2.2, FR-2.3, FR-3 and FR-3.4. The numbering is requirement-keyed, so the gaps are
   inherited rather than omissions.
2. **The `§2` five-point table sits at `§2.1`.** `design.md` §4.10 names its home as `map-01 §2` while
   Task 2.2 also requires a `§2.0` subsection stating the central finding; a table cannot precede `§2.0`
   and still read as the section's conclusion. It is at `### 2.1`, inside `§2`, so `map-01 §2` resolves
   to it.
3. **The fence heading is `### 5.` with no `## 5.` parent.** `map-00 §1.6` and `design.md` §2.11 both
   specify a **`###`** heading for the quarantine block, numbered `N`; with `§1`–`§4` occupying the `##`
   level, `5` is the next free top-level number. Promoting it to `## 5.` would break the `##`-to-
   `_Provenance:` pairing A8 relies on, because a provenance line inside a non-normative block would
   attach evidence provenance to text that carries no evidence. Recorded as a convention consequence
   rather than repaired.
4. **Whole-tree line totals carry no count token.** Reproducing one needs `xargs`, which
   `map-00 §1.4.4` excludes from `predicate=`. FR-2 requires file counts, not line counts, so the line
   figures were dropped rather than recorded with a predicate the harness cannot re-run.
5. **The commit-distance figure (63) carries an executed-check token, not a count token,** because
   `git rev-list` is outside the `predicate=` whitelist.
6. **Two `§4.1` figures are given for the `SF@HEAD` print measure** (100 in the checkout, 99 at the
   commit), because `map-00 §2.2` records that tree as dirty and the untracked `sf/software/server.py`
   contributes one site.

## G. Not checked here

The scripted V1–V10 harness does not exist until Task 12. This log covers Task 2's own assertions only.
Whole-set checks — the `map-*.md` glob inventory (V1), cross-artifact identifier resolution, the 36-site
`[PREDICATE-COMPLETE …]` totals, and V9's baseline comparison — are Task 13's and Task 14's.

## H. Token inventory, by section

Instances only; the one mention in `§4.1`'s table header is excluded, per `map-00 §1.4`.

| Section | `[COUNT …]` | `[ABSENT …]` | `[EXECUTED …]` | `[INFERENCE]` | `[FINDING: …]` | `[UNKNOWN: …]` |
|---|---|---|---|---|---|---|
| `§1` | 4 | 0 | 1 | 0 | 1 | 1 |
| `§1.2` | 2 | 6 | 1 | 0 | 0 | 0 |
| `§1.3` | 0 | 0 | 0 | 0 | 0 | 0 |
| `§1.4` | 0 | 0 | 1 | 0 | 0 | 1 |
| `§2.0` | 1 | 1 | 0 | 1 | 1 | 0 |
| `§2.1` | 0 | 2 | 0 | 5 | 2 | 0 |
| `§2.6` | 0 | 0 | 0 | 0 | 0 | 0 |
| `§3` | 1 | 2 | 1 | 0 | 1 | 0 |
| `§4.1` | 7 | 2 | 0 | 0 | 0 | 0 |
| `§4.2` | 0 | 5 | 0 | 0 | 1 | 0 |
| **Total** | **15** | **18** | **4** | **6** | **6** | **2** |

Six `[INFERENCE]` instances appear — one in `§2.0`, one per row of `§2.1`'s `Failure mode` column —
because a predicted runtime exception is a determination from reading, not an observation, and NFR-4
forbids executing either tree to confirm one. Each carries a literal `basis:` clause on the same source
line as its token (A20).

No `[DERIVED …]`, `[MEASURED]` or `[PREDICATE-COMPLETE …]` instance appears. This feature's evidence
base holds no measured platform value and no derived platform semantics this artifact needs, and the
three sections here that make population claims — `§2`, `§3`, `§4.1` — are on `design.md` §2.14's
no-completeness-claim list.

## I. Numeric values deliberately carrying no count token

Recorded so the NFR-1.3 scan has an adjudication trail rather than a silent gap.

- **The commit distance (63) and the six byte-identical protocol files** rest on `git rev-list --count`
  and on pairwise `git hash-object` comparison. Neither command is on `map-00 §1.4.4`'s `predicate=`
  whitelist, so both figures sit under an `[EXECUTED: …]` token naming the command and why it was
  permitted.
- **The eight per-module `print()` figures in `§4.1`'s first-row anchor cell** —
  `temperature_controller.py` 3 → 5, `gui.py` 1 → 4, and `controller.py` 6, `selector_valve.py` 2,
  `syringe_pump.py` 3, `disc_pump.py` 1, `merfish_operations.py` 1, `open_chamber_operations.py` 1
  unchanged — carry no individual token. They are the per-file decomposition of that row's own
  `[COUNT n=76 …]` and `[COUNT n=100 …]` tokens, reproduced by the same predicate run with `rg -c`
  instead of `rg -o … | wc -l`, and each was re-derived while writing this log. Tokenising eight figures
  inside one table cell would make the row unreadable for no verification gain, since the total is
  already tokenised and the parts sum to it.
- **Self-referential quantifiers over this artifact's own structure** — "two rows carry
  `Mechanical? = no`", "two of the five have no supported path" — range over a table printed directly
  above the sentence and enumerate their members inline, so they are not counts over a searched
  population. Bare numerals that did *not* enumerate their members inline ("four asymmetries", "three
  measures") were reworded away rather than tokenised.
- **Tip dates and commit subjects** are not counts and carry the `§1` executed-check token that records
  how they were read.

## J. Where a `predicate=` runs

Stated because two conventions coexist in this artifact and a re-runner needs to know which applies.

- **Repository-scoped git predicates** (`git ls-files …`) run **from the directory named in `scope=`** —
  `software/fluidics_v2/` for `scope=`fv2/``, `fluidics/` for `scope=`sf/``. A `git` command must run
  inside the repository it interrogates, so the scope directory is the mechanism rather than a
  convenience.
- **Single-file and single-tree search predicates** (`ls …`, `rg -c 'pydantic' …`, the four logging
  predicates) carry a **path rooted at the parent repository root** `/Users/jamie.zaikov/Projects/Squid`
  and run from there, so each resolves independently of the working directory. The code-review repair
  converted these to that form: before it, `ls software/fluidics/control/config.py` returned the correct
  answer only when run from the submodule root, and when run from the repository root it returned the
  right answer for the wrong reason — the absence of a path that names no file in either tree, rather
  than the absence of `config.py` from `PINNED`.
- **`§4.1`'s three measure predicates** run from the scope root recorded in the token
  (`fv2/software/`, `sf/software/`), which is what makes the two generations' figures comparable.
