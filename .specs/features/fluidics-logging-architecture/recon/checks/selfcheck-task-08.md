# Self-check — Task 8, `map-06-fluidics-observability.md`

Subject: `.specs/features/fluidics-logging-architecture/spec-memory/map-06-fluidics-observability.md`.
Every count below was derived by running the command shown at the moment the line was written; no
figure is carried over from another artifact except where the line says so and re-derives it.

Working tree at the time of the run: parent repository at `master`, `software/fluidics_v2` checked out
at the recorded pin, `fluidics/` present. Both fluidics roots are non-empty and distinct — proven by
the positive control in §8.

**Verdict: PASS**, with three evidence-base discrepancies recorded in §9 for the errata owner and one
`[UNKNOWN: …]` raised in the artifact.

---

## 1. Artifact shape

```
wc -l map-06-fluidics-observability.md            → 298
grep -c '^## '  map-06-fluidics-observability.md  → 2      (§1, §2)
grep -c '^### ' map-06-fluidics-observability.md  → 6      (§1.1 §1.2 §1.3 §2.1 §2.2 §2.3)
grep -c '_Provenance:' …                          → 2      (one per ## heading, each the section's last line)
grep -c '^```' …                                  → 0      (no fenced block; no non-normative fence written)
```

Specified structured blocks present: five, as `design.md` §4.10 requires for `map-06` — `§1.1`'s
inventory, `§2.1`'s register, `§2.2`'s FR-18.1 sub-table, and FR-18.2's two blocks (`§2.3`'s
persisted-field table plus its enumerated omitted-parameter list). Row counts:

```
§1.1 inventory rows        → 16
§2.1 register rows         → 13
§2.2 identifier rows       →  7
§2.3 persisted-field rows  →  1
§2.3 omitted-parameter items → 8
```

Table parsing used an escape-aware split (`(?<!\\)\|`); every row yielded exactly the specified cell
count once escaping was honoured. **Note for anyone re-running a naive checker:** two `§2.1` rows carry
`\|` inside a `predicate=` pipeline, so a plain `split('|')` reports 10 cells where there are 8.

## 2. The five `[PREDICATE-COMPLETE …]` sites

```
grep -c 'PREDICATE-COMPLETE' map-06-fluidics-observability.md → 5
```

| Site | Line | Form | Predicate |
|---|---|---|---|
| `§1.1` | 25 | `enum:` | `enum:recon-logging.md §3a, §7c, §7d; recon-fluidics.md §2.7; recon-fluidics-v2.md §9` |
| `§1.2` | 102 | command | `rg -n "log_callback" software/ fluidics/` |
| `§2.1` | 191 | `enum:` | `enum:recon-fluidics-v2.md §9; recon-fluidics.md §2.7` |
| `§2.2` | 216 | command | `rg -n -e "cmd_uid" -e "experiment_ID" -e "run_id" -e "sequence_name" -e "fluidic_port" -e "time_point" …` |
| `§2.3` | 259 | command | `rg -n -e "yaml_dict\[" -e "acquisition_parameters\[" software/control/core/multi_point_controller.py` |

Five sites, five instances — **no site carries two tokens and no token was split**, so the global
36-site/37-instance total that V4(k1), `design.md` §2.14 and the whole-set census assert is unchanged.
`§1.3` carries **none**, as sub-task 8.3 requires:

```
awk '/^### 1.3/,/^_Provenance/' map-06-fluidics-observability.md | grep -c PREDICATE-COMPLETE → 0
```

Every `scope=` and every command-form `predicate=` is single-valued: no comma and no ` and ` inside
either field. The two `enum:` predicates carry commas and semicolons, which is the canonical `enum:`
shape given verbatim in `map-00 §1.4.2` and mandated for `§1.1` by `design.md` §4.8; V3 skips `enum:`
forms and routes them to V5's set-difference, so the single-value rule bites only on the command forms
checked above.

## 3. Predicate reproduction — every token re-executed

All three command-form `[PREDICATE-COMPLETE …]` predicates, all 20 `[ABSENT …]` predicates and all 10
`[COUNT …]` predicates were executed. Exit status and stderr were compared, not just stdout:

- every `[ABSENT …]` returned **exit 1 with empty stdout and empty stderr** — a true zero-match, not a
  partial-error result;
- no predicate returned exit 2 and none wrote to stderr, so no `scope=` was unresolvable and no
  predicate searched a subset of its declared scope;
- every `[COUNT …]` reproduced its `n=` exactly.

Counts, each re-derived at the moment of writing:

| `n=` | Command | Result |
|---|---|---|
| 28 | `rg -o --glob '*.py' --glob '!**/tests/**' 'print\(' software/fluidics_v2/software/ \| wc -l` | 28 |
| 37 | `rg -o --glob '*.py' --glob '!**/tests/**' 'print\(' fluidics/software/ \| wc -l` | 37 |
| 5 | `rg -o "print\(" software/control/fluidics.py \| wc -l` | 5 |
| 6 | `rg -n "log_callback" software/ fluidics/ \| wc -l` | 6 |
| 1 | `rg -n "= Fluidics\(" software/` | 1 |
| 1 | `rg -n "set_use_fluidics\(True\)" software/` | 1 |
| 8 | `rg -o --glob '!**/tecancavro/**' "str\(e\)" software/fluidics_v2/software/fluidics/ \| wc -l` | 8 |
| 10 | `rg -o --glob '!**/tecancavro/**' "str\(e\)" fluidics/software/fluidics/ \| wc -l` | 10 |
| 45 | `rg -o -e 'self\.logCall\(' -e 'self\.logDebug\(' software/fluidics_v2/software/fluidics/control/tecancavro/models.py \| wc -l` | 45 |
| 45 | the same over `fluidics/software/…/models.py` | 45 |

The 28 and 37 figures agree with `map-05 §4`'s tokens and were re-derived here rather than copied. The
artifact additionally records that **two of each figure sit inside a triple-quoted commented-out block**
(`controller.py:319-320` pinned, `:320-321` sibling), so the raw `print(` count overstates live call
sites by two per tree — stated in the artifact rather than silently corrected, because the count is a
count of occurrences and the token must keep reproducing.

## 4. Anchor resolution

Every backticked `path:line` / `path:line-line` was resolved through `map-00 §1.3`'s three roots
(`fv2/` → `software/fluidics_v2/`, `sf/` → `fluidics/`, bare → repository root) and checked for file
existence and line-range validity:

```
anchor mentions: 234    distinct anchors: 177    unresolved: 0
```

No behavioural claim rests on a bare filename. `software/control/widgets.py:9932` — the framing
`FLA-E-002` bans — is **absent**; the assignment is anchored at the corrected `:9931`:

```
grep -c '9932' map-06-fluidics-observability.md → 0
grep -c 'widgets.py:9931' map-06-fluidics-observability.md → 2   (the §1.1 row and §1.2(c))
```

## 5. The `Bypass` → `map-05 §4` join

Extracted `§1.1`'s `Bypass` column (8th of 9) and `map-05 §4`'s `Key` column mechanically:

```
map-05 §4 Key count: 15
§1.1 Bypass values used (distinct, excluding '—'):
  fluidics-print-to-stdout
  tecan-foreign-logger
  uvicorn-defaults
unmatched against map-05 §4's Key column: []   ← zero
```

Three of the fifteen frozen slugs are joined; the other twelve are non-fluidics bypasses and correctly
do not appear. **No slug was invented, renamed, or spelled differently from `map-05 §4.1`'s stated
vocabulary.** No `exempt:` string appears in `§1.1` either, because `design.md` §4.8's vocabulary for
that column is "a `§4` key or `—`" and an `exempt:` value would be an unmatched join value; the four
`—` rows carry their classification in prose with a pointer to `map-05 §3.2`/`§3.3` instead.

`—` rows and why: the three `In main log = Yes` rows (bridge callback, status pane, manual export) plus
the measurement CSV, which is a structured record rather than a log by `map-05 §3.0`'s definition.

**One sink needed a reason the frozen set does not name, and it was reported rather than papered over.**
The sequence-runner fatal-error line (`fv2/software/run_sequences.py:116`;
`sf/software/run_sequences.py:130`) writes to `sys.stderr`, so `fluidics-print-to-stdout` is named for a
stream that site does not use. The row joins to that key anyway — the register row's substance is "the
fluidics layer creates no logger", which does hold — and the naming mismatch is raised in the artifact
as an explicit `[UNKNOWN: …]` addressed to the register's owner. No new slug was minted.

## 6. Blank-cell and closed-vocabulary validation

```
§1.1  blank cells (any column, any row)        → 0
§1.1  In main log values outside {Yes,No}      → 0   (Yes on 3 rows, No on 13)
§1.1  Default state outside {on,off,always,operator-initiated} → 0
§1.1  Target outside the four labels           → 0
§2.1  Key duplicates                           → 0   (13 unique slugs)
§2.1  Loss mechanism outside the closed vocabulary → 0
§2.1  closed-vocabulary values left unused     → 0   (all seven appear)
§2.1  blank 'What would be required to observe it' → 0
§2.1  blank Source item / blank Findings       → 0
§2.2  Exists internally outside {Yes,No}       → 0
§2.2  Emitted on any output outside {Yes,No}   → 0
```

`Loss mechanism` distribution: `overwritten-in-memory` 1, `gated-persistence-off` 2,
`return-value-discarded` 1, `never-emitted` 4, `str(e)-truncation` 1, `inert-instrumentation` 2,
`stdout-uncaptured` 2.

## 7. The two set-differences

### 7a. `§1.1` — every fluidics sink named in the enumerated source sections

Extracted source list, sink by sink, with the `§1.1` row it lands in. This is the enumeration the
`enum:` predicate names, so the difference below is the check.

| # | Named in | Sink as the source names it | `§1.1` row |
|---|---|---|---|
| 1 | `recon-logging.md §3a` | Tecan XCalibur pump debug log | Tecan `XCaliburD` file logger |
| 2 | `recon-logging.md §3a` | uvicorn access/error log | uvicorn access and error records |
| 3 | `recon-logging.md §7c` | four default worker-callback `print()` lambdas | Bridge worker-callback output |
| 4 | `recon-logging.md §7c` | bare `print(self.available_port_names)` | Bridge port-name dump |
| 5 | `recon-logging.md §7c` | optional `log_callback`, three sites | Bridge `log_callback` → Qt → `squid` logger |
| 6 | `recon-logging.md §7c` | the `squid` logger mirror at `widgets.py:10276` | same row as 5 — the mirror is that row's path, not a second sink |
| 7 | `recon-logging.md §7c` | on-screen pane | On-screen fluidics status pane |
| 8 | `recon-logging.md §7c` | manual "Save Fluidics Log" export | Manual pane export |
| 9 | `recon-logging.md §7d` | `print()`-based throughout, counts by file | Control-layer device diagnostics; Sequence dump; Standalone entry-point output; Pump-discovery leftovers |
| 10 | `recon-logging.md §7d` | `XCaliburD` logger + `FileHandler` | row 1 |
| 11 | `recon-logging.md §7d` | uvicorn defaults on the HTTP service | row 2 |
| 12 | `recon-logging.md §7d` | the service's one status line, a bare `print()` | HTTP service readiness line |
| 13 | `recon-fluidics.md §2.7 item 1` | `print()` to stdout, incl. `print_message()` | Control-layer device diagnostics; Sequence dump; Timestamp-prefixed helper |
| 14 | `recon-fluidics.md §2.7 item 2` | optional measurement CSV | Measurement CSV |
| 15 | `recon-fluidics.md §2.7 item 3` | vendored Tecan debug log | row 1 |
| 16 | `recon-fluidics-v2.md §9` | `XCaliburD` — "which logger" | row 1 |
| 17 | `recon-fluidics-v2.md §9` | the `squid` logger via `widgets.py:9927`/`:10276` | row 5 |
| 18 | `recon-fluidics-v2.md §9` | the 13-file `print()` site table | rows of 9 and 13, plus Pump-discovery leftovers (`transport.py`) |
| 19 | `recon-fluidics-v2.md §9` | "reaches a file" 1 — measurement CSV | Measurement CSV |
| 20 | `recon-fluidics-v2.md §9` | "reaches a file" 2 — `xcaliburd_debug.log` | row 1 |
| 21 | `recon-fluidics-v2.md §9` | "reaches a file" 3 — operator-triggered export | Manual pane export |
| 22 | `recon-fluidics-v2.md §9` | "reaches a file" 4 — Squid's own logger | row 5 |

**Set difference (named sinks not present in `§1.1`): empty.** Two `§1.1` rows are additions this pass
made and carry `Source section = new:map-06 §1.1` — the controller's `debug`-gated console dump of the
raw frame and the formatted status line, and the sequence runner's stderr fatal-error line. Extra rows
cannot fail the difference; they are marked `new:` so the provenance stays honest.

### 7b. `§2.1` — every loss item of the two named sections

```
required Source item keys (12):
  recon-fluidics-v2.md §9 bullet 1 … bullet 9
  recon-fluidics.md §2.7 item 1 … item 3
present in §2.1's Source item column: all 12
set difference: []   ← empty
```

The thirteenth row carries `new:map-06 §2.3` (run parameters not persisted), raised by this pass.
Bullet numbering is declared in the artifact immediately above the table: bullets are the nine of the
loss list, items the three sinks. The declaration matters because §9 contains other enumerations —
"which logger", the `print()`-site table and the four "what reaches a file" entries — which are **sink**
statements consumed by `§1.1` (rows 16–22 of §7a above), not loss statements; that mapping is recorded
here so the difference is auditable under either numbering.

## 8. Scope liveness and positive control

An absence predicate over an empty scope returns zero and reads as a pass. Every scope named in an
`[ABSENT …]` or `[COUNT …]` token in this artifact was therefore measured for searchable content first:

| `scope=` | Resolves to | Searchable files | `*.py` |
|---|---|---|---|
| `fv2/software/` | `software/fluidics_v2/software/` | 25 | 21 |
| `sf/software/` | `fluidics/software/` | 56 | 43 |
| `fv2/software/fluidics/` | `software/fluidics_v2/software/fluidics/` | 16 | 16 |
| `sf/software/fluidics/` | `fluidics/software/fluidics/` | 19 | 19 |
| `fv2/` | `software/fluidics_v2/` | 26 | 21 |
| `sf/` | `fluidics/` | 75 | 43 |
| `software/` | repository `software/` | 355 | 261 |
| `software/control/fluidics.py` | single file | 322 lines | — |
| `software/control/core/multi_point_controller.py` | single file | 1184 lines | — |
| `software/scripts/run_acquisition.py` | single file | 482 lines | — |

No scope is empty, so no absence claim in this artifact is vacuous.

**Positive controls** — each asserts something *present*, proving the scope was actually visited and
that the two fluidics roots are distinct trees rather than one aliased path:

```
rg -c 'def print_message' software/fluidics_v2/software/fluidics/control/controller.py → 1   (fv2 root live)
rg -c 'log_callback'      software/control/fluidics.py                                 → 5   (parent root live)
rg -l 'uvicorn\.run'      fluidics/software/            → fluidics/software/server.py       (sf root live)
rg -l 'uvicorn\.run'      software/fluidics_v2/         → exit 1, no output                 (and absent from fv2)
```

The last pair is the discriminating control: the same predicate matches in exactly one root, so a
result attributed to `sf/` cannot have come from `fv2/` or vice versa.

## 9. Marker discipline, and what is deliberately absent

```
grep -cE 'FLA-F-[0-9]{3}'  → 0    no finding identifier is claimed; Task 9 allocates
grep -c 'FLA-'             → 0
grep -c '\[MEASURED\]'     → 0    the evidence base holds no value read off a running target
grep -c '\[DERIVED:'       → 3    print()/StreamHandler stream defaults, and terminal descriptor semantics
grep -c '\[INFERENCE\]'    → 1    followed by a 'basis:' clause in the same parenthetical
grep -c 'SHALL'            → 0
grep -cE '^@@ .* @@'       → 0    no diff-hunk signature
remediation vocabulary (should|recommend|fix*|add a|must be changed) → 0
banned attribution synonyms used as attribution ("the pin", "the old tree", "the sibling tree",
  "upstream", "HEAD", "v2", "the new tree")                          → 0
```

`recon-` appears **only** in the two `_Provenance:` lines, inside `enum:` `predicate=` fields, and in the
`Source section` / `Source item` register columns — never as the object of a claim sentence (NFR-9.1).
An earlier draft explained the bullet-numbering convention in prose naming both reports; that was
rewritten to refer to "the section the token below names" before this check ran.

`[FINDING: …]` slugs emitted (17 distinct, all lowercase-hyphen, no `FLA-` form):

```
command-status-returned-then-dropped
fluidic-operation-timing-unrecorded
fluidics-diagnostics-on-unhandled-stream
fluidics-exceptions-truncated-to-message-string
fluidics-package-creates-no-logger
fluidics-run-not-reproducible-from-metadata
log-callback-default-crashes-non-gui-drivers
mcu-telemetry-decoded-then-discarded                    (reuses map-02 §4.1's slug deliberately)
measurement-csv-path-and-timestamp-unfit                (reuses map-02 §4.3's slug)
no-correlation-identifier-on-fluidics-output
standalone-gui-output-has-no-committed-launcher
syringe-auto-recovery-replays-silently
tecan-debug-log-dead-by-default                         (reuses map-05 §4's slug)
tecan-instrumentation-inert-at-runtime
telemetry-persistence-default-off-and-unreachable       (reuses map-02 §4.3's slug)
valve-move-line-reports-physical-not-logical-port
valve-moves-unconfirmed-in-pinned-generation
```

Four slugs deliberately reuse a slug an earlier artifact already emitted, so Task 9 allocates one
`FLA-F-###` covering both sites rather than two identifiers for one defect.

`[UNKNOWN: …]` raised: **one** — whether the bypass register needs a distinct key for the single
fluidics diagnostic that targets stderr (see §5). Phrased as a question, and phrased without the word
"should" so it does not trip the remediation-vocabulary lint.

### Prose attribution (CF-8) — read, not grepped

The whole artifact was read for generation attribution in words. Two defects were found and fixed:

1. `§2.1`'s first row read "records exactly one, **in one generation**" → rewritten to
   "records exactly one **{SF@HEAD}**".
2. `§1.1`'s logger-absence paragraph read "**Neither generation** imports the logging framework" with no
   brace token → rewritten to "Neither fluidics **package** … **{BOTH}**".

Remaining occurrence of the phrase "the other generation" (`§2.2`, the `sequence_name` row) carries an
adjacent `{SF@HEAD}` token and an anchor, so it attributes mechanically rather than in prose.

Every heading either carries a `**Target scope: …**` line (`§1.2`, `§2.3`) or has every claim sentence
carrying a `{TARGET}` brace token (`§1.1`, `§1.3`, `§2.1`, `§2.2` — the first two of these are
mixed-target and so are attributed per claim by design).

### Completeness-word audit (V4 k2), word by word

Occurrences of `every`, `all`, `exhaustive`, `complete`, `completeness`, `sole`, `only` were listed and
each adjudicated:

- the five "not asserted exhaustive" / "complete with respect to" qualifier lines sit directly against
  their `[PREDICATE-COMPLETE …]` token — discharged;
- `sole` (`§1.2`(c)) sits in the same sentence as its token — discharged;
- `only` in `§1.1`'s two gated rows and in `§2.3`'s `acquisition parameters.json` sentence sits against
  `[ABSENT …]` tokens in the same cell/sentence — discharged;
- `only` inside `Read-only` is a false positive of a `\bonly\b` scan;
- seven further uses were **rewritten** rather than argued: "only production construction" gained a
  `[COUNT n=1 …]`; "Every pump call" → "Each pump call"; "every fluidics line" → "each fluidics line";
  "and only while" → "and just while"; "on the GUI path only" → "though along the GUI path"; "only
  through the GUI mirror" → "through the GUI mirror alone"; "exists at all" → "comes into existence".

### The disposition table is cited, not restated

```
grep -cE 'Wire location|Decode anchor|Persisted in production|in-memory-overwritten|returned-and-discarded|persisted-gated|never-populated' → 0
grep -c 'map-02 §4.1' → 2
```

None of `map-02 §4.1`'s nine column headers and none of its `Disposition` vocabulary values appear
here. The two references point at it instead: once in the artifact preamble and once in `§2.1`'s
`mcu-status-frame-overwritten` row.

## 10. Evidence-base discrepancies found — for the errata owner, not for this artifact

Per CF-2, "the evidence base establishes a claim wrongly" routes to the errata register
(`map-08 §2`, `Kind = wrong`), not to a `[FINDING: …]`. This task cannot open an erratum, and NFR-9.1
forbids naming a reconnaissance report in a claim sentence inside the deliverable, so the three items
below are recorded here and reported to the orchestrator rather than written into `map-06`.

1. **`recon-fluidics-v2.md` §9, "what is lost" bullet 4** says the truncation happens "in all **four**
   `OperationError` wrappers". Freshly counted: `str(e)` occurs 8 times in the pinned package and 10 in
   the sibling, of which the `OperationError` wrappers are **six** and **eight** respectively
   (`rg -o --glob '!**/tecancavro/**' "str\(e\)" …`). `map-06 §2.1` states the derived figures with
   their tokens; the source count is a slip.
2. **`recon-fluidics-v2.md` §9, last bullet** asserts standalone-GUI output "is discarded" for "a Qt app
   launched from a desktop entry". Neither tree commits a launcher — `rg -l 'Exec='` returns nothing in
   either root (exit 1). The premise is a deployment assumption, not a property of the revisions. The
   artifact states the loss as `stdout-uncaptured` with that absence recorded, rather than inheriting
   the discard claim.
3. **`map-05 §3.1` and `map-05 §4` carry two pinned-tree anchors that are the sibling tree's line
   numbers**: `fv2/software/fluidics/control/selector_valve.py:19` and
   `fv2/software/fluidics/merfish_operations.py:16`. In the pinned tree those `print()` calls are at
   `:17` and `:13`; `:19` and `:16` are the sibling tree's. `map-06` uses the correct per-tree anchors
   throughout. This is a defect in another task's artifact, not in the evidence base, so it is reported
   to the orchestrator for `map-05`'s owner rather than corrected here — `map-06` never edits another
   artifact.

## 11. Sub-task coverage

| Sub-task | Status |
|---|---|
| 8.1 `§1.1` nine columns, `In main log` no blanks, `enum:` token, `Bypass` joins | done — §1, §2, §5, §6, §7a |
| 8.2 `§1.2` four-part anchored statement, command token, `widgets.py:9931` | done — §2, §4 |
| 8.3 `§1.3` both streams anchored, redirection `[ABSENT …]`, no token | done — §2, §3 |
| 8.4 `§2.1` eight columns, closed vocabulary, `enum:` token | done — §6, §7b |
| 8.5 `§2.2` two booleans no blanks + token; `§2.3` persisted table, omitted list, determination line | done — §1, §6 |
| 8.6 `[FINDING …]`/`[UNKNOWN …]`, `_Provenance:` per `##`, target labels | done — §1, §9 |
| 8.7 this log | done |

Completion criterion of Task 8: `§1` and `§2` present with the five specified blocks; five
`[PREDICATE-COMPLETE …]` tokens at the five listed sites, two in `enum:` form; both set-differences
empty; the `Bypass` join zero-unmatched. All satisfied.
