# Self-check — Task 6, `map-05-system-logging.md`

Every figure below was derived by running the stated command at the moment of recording, **after the
last edit to the artifact**, including the scope repair described in §C. Commands were run read-only
from the parent-repository root `/Users/jamie.zaikov/Projects/Squid`. `$F` denotes
`.specs/features/fluidics-logging-architecture/spec-memory/map-05-system-logging.md`.

## A. Artifact shape

| Property | Command | Result |
|---|---|---|
| Size | `wc -l $F` | 675 lines (design target ~470; the excess is table rows, see §N) |
| Top-level sections | `grep -c '^## ' $F` | 6 — `§1`…`§6`, numbered per `map-00 §1.8` |
| Provenance lines | `grep -c '^_Provenance:' $F` | 6 — one per `##` section, each the section's last line |
| Fenced blocks | `grep -c '^```' $F` | 0 — no fence anywhere, so no fenced token and no mention-shape ambiguity |
| Non-normative quarantine | `grep -c 'NON-NORMATIVE' $F` | 0 — nothing here is remediation or proposal, so no fence was opened |
| `SHALL` | `grep -c 'SHALL' $F` | 0 |
| `FLA-[FUE]-\d` literals | `grep -c 'FLA-[FUE]-[0-9]' $F` | 0 — the one illustrative form is written `FLA-F-NNN`, which `map-00 §1.5` says does not parse as a citation |
| `[MEASURED]` instances | `grep -c '\[MEASURED\]' $F` | 0, as expected: no measured platform value exists in the evidence base. The two prose mentions are written `` `MEASURED` `` without brackets, per `map-00 §1.4` |

## B. Table integrity — every cell pipe escaped, every row aligned

The failure mode this checks for is silent: a raw `|` inside a `predicate=` parses as a column
delimiter, turning an eleven-column row into thirteen and shifting two values into the wrong columns
while the prose still reads correctly.

Method: normalise `\|` to a placeholder, then for each table take the separator row's field count as
the table width and compare every row against it.

```
sed 's/\\|/@P@/g' $F | awk -F'|' '/^\|[-| :]+\|$/{w=NF;t++;if(prev!=w)print "HDR MISMATCH";next}
                                  /^\|/{if(w&&NF!=w)print "ROW MISMATCH line " NR}
                                  !/^\|/{w=0} {prev=NF}'
```

**Result: 17 tables, zero header mismatches, zero row mismatches.** Row counts per table:

| Table | Section | Width (cols) | Data rows |
|---|---|---|---|
| 1 | `§1.1` framework subjects | 3 | 21 |
| 2 | `§1.2` production configuring sites | 4 | 4 |
| 3 | `§1.2` entry points with no file sink | 3 | 5 |
| 4 | `§1.3` naming conventions | 4 | 7 |
| 5 | `§2.1` main-log attributes | 4 | 7 |
| 6 | `§2.2` record classes | 3 | 11 |
| 7 | `§3.1` text log sinks | 11 | 16 |
| 8 | `§3.2` structured record artifacts | 11 | 18 |
| 9 | `§3.3` user-initiated exports | 11 | 10 |
| 10 | `§3.4` absence classes | 5 | 12 |
| 11 | `§3.5` log-embedded instrumentation | 3 | 7 |
| 12 | `§4` bypass register | 11 | 15 |
| 13 | `§4.2` loggers outside the hierarchy | 5 | 9 |
| 14 | `§5.2` log-parsing consumers | 5 | 9 |
| 15 | `§6.1` threads | 3 | 26 |
| 16 | `§6.3` sink-resolution defects | 4 | 3 |
| 17 | `§6.4` runtime knobs | 5 | 11 |

Every width matches the column list `design.md` §4.4 / §4.6 / §4.10 specifies for that table, so V7's
per-table column check is pre-satisfied.

**Pipes inside table cells: 4 occurrences, all escaped `\|`** (`grep -c '\\|' $F` → 4), all in `wc -l`
pipelines. Pipes used as `rg` alternation appear only on standalone token lines, never in a cell. Where
alternation was needed inside a cell, repeated `-e` patterns are used instead — because in a cell `|`
ends the cell and `\|` is a *literal* pipe to `rg`'s regex engine, so neither form of alternation is
available there. That rule is stated in the artifact's conventions note and applied to every in-cell
predicate.

## C. The scope repair — 7 splits and 18 normalisations

Two classes of `scope=` defect were repaired after the design rule that `scope=` is single-valued.

**Class 1 — seven genuine multi-path scopes that did not execute.** Confirmed by test: `rg` errors on
the comma-suffixed path, *continues*, and returns matches from the remaining paths only — so a
re-runner pasting the token got a silently narrowed search with a plausible-looking result.

**The repair differs by family, because only completeness tokens are globally counted.** A
`[PREDICATE-COMPLETE …]` may not be split: `design.md` §2.14 fixes the deliverable total at 36 sites /
37 instances with `map-04 §5.1` the only site permitted two tokens, so a second token here would
inflate a figure eleven places in `design.md` and `tasks.md` depend on and Task 14 asserts. For those
four the **paths moved into the `predicate=`** and `scope=` names the population in words — the shape
Task 3 used at the same wall. `[ABSENT …]` and `[COUNT …]` have no fixed global count, so splitting
them is free and is the better fix.

| Site | Family | Repair | Fresh result, re-run verbatim |
|---|---|---|---|
| `§3.1` caption | completeness | one token; both paths in the predicate, `scope=`both trees the predicate searches`` | exit 0, no stderr, **714 hits** |
| `§3.2` caption | completeness | as above | exit 0, no stderr, **72 hits** |
| `§3.3` caption | completeness | as above | exit 0, no stderr, **10 hits** |
| `§4` caption | completeness | as above | exit 0, no stderr, **702 hits** |
| `§3.2` append-mode claim | absence | **split** into two `[ABSENT …]`, one per root | both 0 matches, exit 1, no stderr |
| `§6.4` config-key claim | absence | **split** into two `[ABSENT …]` (`software/configurations/`, `software/machine_configs/`) | both 0 matches, exit 1, no stderr |
| `§5.1` formatter count | count | **split** into three `[COUNT …]`, one per root | `software/squid/` **n=7**; `software/control/` **n=1**; `fv2/software/` **n=2** |

**On the scope-field form.** The four population phrases are deliberately conjunction-free —
`both trees the predicate searches`, not "the software tree and the fluidics tree" — because the rule
that makes a comma malformed makes ` and ` malformed too, so a phrase containing either would fail the
very check it is meant to satisfy. The phrase form itself relies on `design.md` §2.14 admitting a
`<path, glob, or population>`, which is wider than `map-00 §1.4.1`'s `<path-or-glob>`; that mismatch is
already with the design owner and is noted here because these four tokens depend on the wider form.
A single glob matching both roots was considered and rejected: any brace form (`{software,fluidics}/**`)
puts a comma back into the field.

`§5.1` is the case the whitelist cannot reduce to one number: with no `sort`, `uniq` or arithmetic
available, three per-root counts cannot become a single summed figure any command emits. The artifact
states the three tokens and says in the text that the reduction 7 + 1 + 2 = 10 is the reader's, not a
command's. **No `[COUNT …]` token in this artifact claims a distinct-set size**; all 28 are match
counts, occurrence counts via `rg -o … \| wc -l`, or a directory listing via `ls … \| wc -l`.

**Class 2 — eighteen descriptive scopes carrying prose exclusions**, e.g.
`scope=`software/, excluding software/tests/ and software/fluidics_v2/``. The exclusions were already
carried executably in the predicates as `--glob '!…'` flags, so the figures were sound; but under the
new rule the ` and ` and the comma make the token malformed. All eighteen were normalised to the bare
root — `scope=`software/`` — leaving the exclusions stated exactly once, in the executable place. No
predicate changed and no figure moved. Distribution of the eighteen: `§1.1` 1, `§1.2` 2, `§1.3` 6,
`§2.1` 1, `§2.2` 1, `§3.5` 1, `§5.2` 2, `§6.1` 2, `§6.2` 1, `§6.4` 1.

**Verification that no multi-valued scope remains:**

```
perl -ne 'while (/scope=`([^`]*)`/g) { print "MALFORMED: $1\n" if $1 =~ /,| and / }' $F
```

→ **no output. All 63 scope fields are single-valued** — no comma and no ` and ` in any of them.

One incidental fix from this check: a prose sentence contained the literal string `` scope=` `` while
explaining the rule, which a naive occurrence counter reads as a 68th token field. Reworded to "a
scope field", so the count of that literal now equals the number of real tokens exactly.

## D. Token inventory, re-run under exit-code discipline

Extraction requires the full `predicate=` … `scope=` … `]` shape, so a malformed token is not silently
skipped. Each command runs with `\|` unescaped to a shell pipe, stdin closed, stderr captured
separately. Under the new rule: **exit 2 or any stderr is a failed reproduction, never a result; exit 1
with empty stdout is a valid zero-match.**

| Family | Occurrences | Pass criterion | Result |
|---|---|---|---|
| `[ABSENT: …]` | 21 | exit 1, zero lines, zero stderr bytes | all 21 pass |
| `[COUNT n=… …]` | 28 | exit 0, and `n` equals the line count or the emitted number | all 28 pass |
| `[PREDICATE-COMPLETE: …]` | 14 | exit 0, at least one hit (a zero-hit completeness predicate would bound an empty population) | all 14 pass |
| **Total** | **63** | — | **0 failures, 0 stderr bytes anywhere** |

Non-predicate families: `[DERIVED: …]` 16 (15 in `§4`'s `Evidence kind`, 1 on `§2.1`'s per-platform
path row), `[INFERENCE]` 14 with `grep -o 'basis:'` → 14 so every instance carries its basis,
`[EXECUTED: …]` 0, `[MEASURED]` 0.

## E. Scope liveness — no vacuous absence claim

An `[ABSENT …]` over a scope containing no searchable file returns zero and reads as a pass. Searchable
files per distinct absence scope, via `rg --files`:

| Occurrences | Absence scope | Searchable files |
|---|---|---|
| 8 | `software/` | 355 |
| 2 | `software/acquisition_watchdog/` | 8 |
| 2 | `software/mcp_microscope_server.py` | 1 |
| 2 | `software/scripts/run_acquisition.py` | 1 |
| 1 | `fluidics/` | 75 |
| 1 | `software/machine_configs/` | 5 |
| 1 | `software/configurations/` | 12 with `--no-ignore`; **0 without** — see below |
| 1 | `software/acquisition_watchdog/systemd/` | 1 |
| 1 | `software/acquisition_watchdog/alerts.py` | 1 |
| 1 | `software/control/fluidics.py` | 1 |
| 1 | `software/control/processing_handler.py` | 1 |

**This check caught a real vacuous predicate.** `software/configurations/` is ignored, so
`rg --files software/configurations/` returns **0** and a default `rg` visited none of its twelve files.
Two claims were scoped there — the `§3.4` "no log-related key in a shipped configuration file" row and
the `§6.4` `ENABLE_PER_ACQUISITION_LOG` non-configurability claim — and both were returning zero
*because nothing was searched*, not because the word was absent. Both predicates now carry
`--no-ignore`, and both conclusions survive: 0 matches for `log`, 0 for `per_acquisition`, across all
twelve files. The `§3.4` row states in-line that `--no-ignore` is load-bearing there.

## F. Positive controls — proof each scope was visited

For every absence scope, a string known to be present in it, asserted to be found. A zero here would
mean the scope was declared but not searched.

| Scope | Control | Hits |
|---|---|---|
| `software/` | `rg -c _squid_root_logger_name software/` | 2 files |
| `fluidics/` | `rg -c XCaliburD fluidics/` | 3 files |
| `software/acquisition_watchdog/` | `rg -c get_logger …` | 2 files |
| `software/acquisition_watchdog/systemd/` | `rg -c ExecStart …` | 1 |
| `software/acquisition_watchdog/alerts.py` | `rg -c def …` | 1 |
| `software/configurations/` | `rg -c --no-ignore objective …` | 9 files, 42 lines |
| `software/machine_configs/` | `rg -c camera …` | 2 files |
| `software/control/fluidics.py` | `rg -c log_callback …` | 1 |
| `software/control/processing_handler.py` | `rg -c queue …` | 1 |
| `software/mcp_microscope_server.py` | `rg -c stdio_server …` | 1 |
| `software/scripts/run_acquisition.py` | `rg -c print …` | 1 |

**All eleven controls found their string. Zero vacuous scopes remain.**

**Robustness re-test.** Because `software/` hides 39 files from a default `rg` (12 in the ignored
`software/configurations/`, 27 in a vendored Daheng camera SDK) and `fluidics/` hides 21, every
`software/`- and `fluidics/`-scoped absence predicate was additionally re-run with `--no-ignore` over
the full 394- and 96-file sets: **every one still returns zero.** The absence claims therefore do not
depend on the ignore rules at all — a stronger statement than the tokens themselves make.

## G. `§3` inventory and the FR-13↔FR-14 join

44 sink rows (`§3.1` 16, `§3.2` 18, `§3.3` 10) plus `§4`'s 15 register rows. Column scans normalise
`\|` first so field splitting does not shift on the one row that carries an escaped pipe.

- **`In main log` is `Yes`/`No` with no blanks**: all 44 rows carry one of the two literals. A
  blank-cell scan over every table row, every column, reports **no empty cell anywhere**.
- **`Bypass` is non-`—` iff `In main log = No`**: **36 rows are `No` and all 36 carry a non-`—` value;
  8 rows are `Yes` and all 8 carry `—`. Zero unmatched rows in either direction.**
- **Every non-`exempt:` `Bypass` resolves to a `§4` `Key`**: 9 distinct keys across 10 rows
  (`fluidics-print-to-stdout` twice); `comm` against the 15 declared keys returns **no unmatched key**.
  The other six keys appear only in `§4`, correctly: they are paths that are not sinks, and the join
  obligation runs `§3` → `§4`.
- **`exempt:` strings**: `exempt:record-not-log` 18 (all of `§3.2`),
  `exempt:configuration-not-diagnostic-output` 5, `exempt:user-initiated-export` 3. Each states its
  reason in the string.
- **`Flows through logging framework`**: `No` on all 18 rows of `§3.2` (mandatory there), `—` on `§3.1`
  and `§3.3`.
- **Closed vocabularies**: `Format` ∈ {`free-text(baseline)`, `free-text(other)`, `CSV`, `JSON`,
  `YAML`, `zarr-attrs`, `image`, `zero-byte-marker`, `in-memory-tuple`, `uvicorn-default`}; `Role` ∈
  {`main-log`, `peer-handler`, `derived-record`, `export`, `foreign-logger`}; `Target` ∈
  {`SQUID-SIDE`, `PINNED`, `SF@HEAD`, `BOTH`}. No out-of-set value.

## H. `§4` register integrity

- **`Key` unique**: 15 keys, `sort -u` → 15.
- **`Consequence rank` dense and unique**: extracted ranks are exactly 1…15, each once.
- **`Largest by volume`**: `yes` on exactly one row (`fluidics-print-to-stdout`), `no` on fourteen.
  Stated as an `[INFERENCE]` with its basis, since no byte count was measured — NFR-4 admits no run.
- **`Output ends up`** ∈ {`nowhere` ×4, `stderr:lastResort`, `stderr:console-only` ×3,
  `stdout:uncaptured` ×3, `file:<path>` ×2, `journald`, `discarded:pythonw`} — all inside
  `design.md` §4.6's closed vocabulary, and `nowhere` is used.
- **`Platform`** ∈ {`all` ×13, `launch:pythonw`, `launch:systemd`}.
- **`Evidence kind`**: `[DERIVED: …]` on all 15, each naming the library or platform semantics relied
  on. No `[MEASURED]`.
- **`§4.2`**: 9 rows; `Termination` = `both` on all nine; `Evidence kind` = `[INFERENCE] basis:<…>` on
  all nine. The header carries both the `[COUNT n=9 …]` and a `[PREDICATE-COMPLETE …]` over the same
  predicate and scope.

## I. The final bypass slug vocabulary — for Task 8 and check V5

Fifteen keys, lowercase-hyphen, unique, **fixed**. A rename after this point breaks a downstream join,
not merely a cross-reference.

```
fluidics-print-to-stdout
unconfigured-root-logger
pythonw-discard
watchdog-no-file-sink
worker-separate-process-file
tcp-command-not-logged
mcp-no-logging
run-acquisition-print-only
traceback-print-exc
watchdog-config-silent-default
watchdog-no-crash-hooks
xeryon-print-console
tecan-foreign-logger
uvicorn-defaults
processing-handler-silent
```

Ranked, with what each stands for:

| Rank | Key | Stands for |
|---|---|---|
| 1 | `fluidics-print-to-stdout` | The fluidics layer and its bridge emit through `print()` to stdout; nothing redirects stdout into the framework. **Largest by volume.** |
| 2 | `unconfigured-root-logger` | Nine `control/` modules create a logger on the unconfigured Python root |
| 3 | `pythonw-discard` | The Windows watchdog runs under `pythonw.exe`, which discards both streams |
| 4 | `watchdog-no-file-sink` | The watchdog package never attaches a file handler; journald capture is its only durability, and only on Linux |
| 5 | `worker-separate-process-file` | The `JobRunner` subprocess opens its own file, derived from the wrong handler |
| 6 | `tcp-command-not-logged` | The control server does not log a received command |
| 7 | `mcp-no-logging` | The MCP server contains no logging at all |
| 8 | `run-acquisition-print-only` | The CLI acquisition script has no logger; 55 `print()` lines |
| 9 | `traceback-print-exc` | Five `traceback.print_exc()` sites write tracebacks to bare stderr |
| 10 | `watchdog-config-silent-default` | Alerting-config read errors are swallowed and defaulted with no record |
| 11 | `watchdog-no-crash-hooks` | Only `main_hcs.py` installs the crash hooks |
| 12 | `xeryon-print-console` | The Xeryon driver reports through a `print()` wrapper |
| 13 | `tecan-foreign-logger` | The vendored Tecan driver logs to `'XCaliburD'`, outside `squid.*`, and is dead by default |
| 14 | `uvicorn-defaults` | The fluidics HTTP service leaves uvicorn's stderr defaults in place |
| 15 | `processing-handler-silent` | The processing and upload queue threads emit nothing at all |

Three `exempt:` strings complete the `Bypass` value set: `exempt:record-not-log`,
`exempt:user-initiated-export`, `exempt:configuration-not-diagnostic-output`.

Four keys are **extensions** beyond `design.md` §4.6's eleven examples, each forced by evidence:
`watchdog-config-silent-default`, `watchdog-no-crash-hooks`, `xeryon-print-console`,
`processing-handler-silent`. No example slug was dropped: all eleven appear above.

## J. Fourteen `[PREDICATE-COMPLETE …]` sites, fourteen instances

`grep -o 'PREDICATE-COMPLETE' $F | wc -l` → **14**. Distinct sections carrying one → **14**. Stated
explicitly because Task 13 checks this against `design.md` §2.14, whose per-artifact figure for
`map-05` is 14 and whose deliverable total is 36 sites / 37 instances with `map-04 §5.1` the only
two-token site.

**14 sites, 14 instances, one token per site, no site carrying two.**

| Site | Instances | Hits on re-run | Site | Instances | Hits on re-run |
|---|---|---|---|---|---|
| `§1.1` | 1 | 11 | `§3.3` | 1 | 10 |
| `§1.2` | 1 | 14 | `§3.5` | 1 | 15 |
| `§1.3` | 1 | 131 | `§4` | 1 | 702 |
| `§2.1` | 1 | 4 | `§4.2` | 1 | 9 |
| `§2.2` | 1 | 131 | `§5.2` | 1 | 7 |
| `§3.1` | 1 | 714 | `§6.1` | 1 | 32 |
| `§3.2` | 1 | 72 | `§6.4` | 1 | 49 |

An earlier revision split the four two-root captions (`§3.1`, `§3.2`, `§3.3`, `§4`) into eight tokens,
which held the site count at 14 but raised instances to 18. That was reverted: the paths now sit inside
each `predicate=` and the scope field names the population, so each of the four bounds its two-root
population with a single token. §C records the reasoning and the fresh output of all four.

**The allowlisted sites carry none**: no `PREDICATE-COMPLETE` line falls inside `§3.4` or `§6.3`, and
`§3.4` states in one line that its class list is open.

Three predicates are deliberately broad because the population they bound is reached by several
mechanisms: `§3.1` and `§4` sweep handler construction, foreign-logger creation, `print()` and
`print_exc()`; `§6.4` sweeps environment reads, CLI flags and module constants. In each case the
artifact names the hits that fall outside the population, so the narrowing from hits to rows is
auditable in the text rather than asserted.

## K. `design.md` §2.14's section partition does not cover this artifact — adjudications

§2.14 names fourteen `map-05` sections as mandatory sites and two (`§3.4`, `§6.3`) plus `§2.1`'s
seven-attribute list as deliberately unqualified. Nine sections of this artifact are in **neither**
list: `§1`, `§2`, `§3`, `§3.0`, `§4.1`, `§5`, `§5.1`, `§6`, `§6.2`. A completeness-word audit was run
over each; §2.14 requires a recorded verdict rather than a pass. `§4.1` is not in the design's partition
at all — it was created because the task requires the slug vocabulary stated in one place in `§4`, and
per instruction the subject was kept and the adjudication recorded rather than the structure distorted.

| Section | Word in claim position | Verdict |
|---|---|---|
| `§1` | "every record that reaches a Squid log file passes through the hub" | **Real claim, bounded by inheritance.** The sentence now says so explicitly: bounded by `§1.1` (handler classes and the one filter) and `§1.2` (attachment sites), asserting nothing beyond them. Same mechanism §2.14 uses for `map-02 §4.4` |
| `§1` | "both `basicConfig` call sites … are development tools" | **Real claim, now tokenised at the claim**: a `[COUNT n=2 predicate=`rg -n "logging\.basicConfig\(" software/` …]` was added, re-run, passing |
| `§2` | — | No completeness word in claim position |
| `§3` | "Two conventions apply to all three", "one question for every row" | **Not in claim position** — quantifies over this artifact's own table rows, a population fixed by authoring, not discovered by search |
| `§3.0` | "nothing in `§3.2` …", "none of it …", "`No` on every row of it" | **Not in claim position** — quantifies over `§3.2`'s rows, whose population `§3.2`'s two tokens bound |
| `§4.1` | "the complete, fixed vocabulary of this register" | **Real claim, bounded by inheritance**, now stated in the text: complete with respect to `§4`'s own rows, whose population the two tokens at `§4` bound |
| `§5` | — | No completeness word in claim position |
| `§5.1` | "Every `Formatter` constructed anywhere in the tree" | **Real claim over a discovered population** — the closest thing here to an unlisted mandatory site. Reworded to "Every `Formatter` construction the three count tokens below reach — and the claim is bounded by them", so the completeness word is qualified inline by tokens with populated fields, which is what `map-00 §1.4` requires of the qualifier obligation. FR-15 asks for "a supporting search predicate"; three now sit adjacent to the claim |
| `§5.1` | "the only program that reads it" | **Real claim, bounded by inheritance** from `§5.2`'s token, whose predicate is exactly "which module reads a log" |
| `§6` | — | No completeness word in claim position |
| `§6.2` | "No queue-based log funnel exists anywhere", "no start method is set anywhere" | **Real claims, each already carrying its own `[ABSENT …]` token** with predicate and scope. No further qualifier is owed |

No completeness word anywhere in the artifact is left unqualified: each is either tokenised at the
claim, explicitly bounded by a named site's token, or quantifies over this artifact's own rows.

## L. Anchors

228 distinct `path:line` anchors extracted and resolved, mapping `fv2/` → `software/fluidics_v2/` and
`sf/` → `fluidics/` per `map-00 §1.3`, then checking file existence and that the highest cited line is
within the file:

- **files missing: 0**
- **line numbers out of range: 0**
- **resolved: 228 / 228**

Anchor-form compliance (NFR-1.1): no bare filename anchors a behavioural claim. The one row whose
subject is a whole file — the CLI acquisition script's stdout in `§3.1` — carries both its first
`print()` site and a `[COUNT …]` token. Bare module paths appear only in `§4`'s `Affected modules`
column, where `design.md` §4.6 explicitly permits an explicit list.

Three anchors point at content whose status is stated at the point of use: `sf/software/server.py:400`
(present in the `SF@HEAD` working copy but not at commit `25ce11b`, per `map-00 §2.2`), and the
`fv2/…/controller.py:166-167` / `sf/…/controller.py:166-167` pair, labelled `BOTH` because the lines
are identical in the two trees.

## M. Collection tokens emitted

`grep -o '\[FINDING: [a-z0-9-]*\]' $F` → 39 emission sites, **32 distinct slugs**. A slug emitted twice
is one finding with two anchoring sites; the register task allocates one identifier per distinct slug.

```
acquisition-parameters-json-filename-and-write
alerted-json-grows-unbounded
analyzer-coupled-to-log-wording
double-prefixed-squid-logger-names
evidence-base-overstates-absence-of-declarative-config
evidence-base-undercounts-double-prefix-sites
flat-logger-namespace
fluidics-bridge-has-no-logger
fluidics-layer-has-no-logging-framework
fluidics-telemetry-persistence-disabled-by-default
fork-inherited-main-log-handler
image-count-derived-by-counting-log-lines
mcp-server-zero-logging
models-layer-logs-into-void
network-commands-not-logged
per-acquisition-log-not-configurable
photometrics-temperature-thread-commented-out
processing-handler-no-instrumentation
qt-logging-handler-never-attached
run-acquisition-no-logger
run-json-is-a-single-global-file
slack-token-written-without-mode-restriction
tecan-debug-log-dead-by-default
track-csv-header-row-mismatch
traceback-print-exc-bypasses-log-files
watchdog-config-errors-swallowed
watchdog-crash-hooks-not-installed
watchdog-logs-unpersisted
watchdog-windows-output-discarded
worker-log-misrouted-to-user-log-dir
worker-log-name-collision
xeryon-driver-no-logger
```

**Two are errata-bound, not defect-bound**, and say so at the point of emission so Task 9 routes them
to `map-08 §2` rather than minting an `FLA-F` (the situation `carry-forward.md` CF-2 records):

- `evidence-base-undercounts-double-prefix-sites` — the evidence base names six double-prefixed logger
  sites; eight exist. Seven arise from the mechanism it describes, so one of those
  (`software/squid/filter_wheel_controller/cephla.py:11`) is unnamed there, and the eighth
  (`software/squid/camera/utils.py:19`) arrives by an explicit `"squid."`-prefixed literal the
  description does not cover.
- `evidence-base-overstates-absence-of-declarative-config` — the evidence base states no declarative
  logging configuration exists **at all**; `[GENERAL] enable_memory_profiling`, read at
  `software/control/_def.py:1479-1485`, toggles the whole `[MEM]` instrumentation stream from a file.

`slack-token-written-without-mode-restriction` is a **forwarded security observation**, not a logging
defect, and is labelled as such in `§3.2`. The token value itself was not read.

`grep -c '\[UNKNOWN:' $F` → **2**, both question-form per `map-00 §1.5`: whether any deployed cached
configuration sets `[GENERAL] enable_memory_profiling`, and whether a `fork`-default platform really
has parent and child writing one `main_hcs.log` concurrently.

## N. Deviations and adjudications

1. **Scope fields as population phrases at four sites.** `§3.1`, `§3.2`, `§3.3` and `§4` bound a
   two-root population, so their scope field is a conjunction-free phrase rather than a path, with the
   roots carried in the predicate — see §C and §J. This relies on `design.md` §2.14's
   `<path, glob, or population>`, which is wider than `map-00 §1.4.1`'s `<path-or-glob>`; the mismatch
   between the two is already with the design owner. No count figure departs from any stated total.
2. **Size.** 675 lines against a ~470-line target, entirely tabular: `§3` holds 44 rows across three
   eleven-column tables, `§4` fifteen, `§6.1` twenty-six. `design.md` §1.1 states sizes are targets.
3. **`Findings` column values.** `design.md` §4.4/§4.6 specify a `FLA-F-###` list or `—`; Wave 1 cannot
   mint an identifier, so the column carries `[FINDING: …]` collection tokens per `map-00 §1.5`, stated
   once under the `§3` preamble. `map-00` governs authoring where the two differ.
4. **`§6.1`'s population.** The evidence base lists six threads that log; the predicate returns 32
   thread-creation sites and reading each target shows far more than six emit. The table enumerates
   thread *kinds* (sites sharing a target are one row) with `Logger name` `—` where the target emits
   nothing, making "threads that log" a readable partition of a complete list. Two of the evidence
   base's six — the processing and upload queue threads — log nothing at all, recorded as
   `processing-handler-silent`.
5. **Numeric literals without a `[COUNT …]` token**, listed so V4's advisory numeric heuristic has a
   recorded adjudication (the gap `carry-forward.md` CF-4 describes): the four production configuring
   call sites in `§1.2` (a partition of the tokenised 14, itemised row by row below the claim); the
   seven main-log attributes in `§2.1` (allowlisted by §2.14); the fifteen keys and ranks 1…15 in `§4`
   (the register's rows are the derivation); the row count of `§5.2` (several patterns share a row, and
   the pattern count *is* tokenised at n=14); and `backupCount=25`, `maxBytes=0`,
   `MAX_BUFFERED_MESSAGES = 1000`, the 5.0 s heartbeat interval and the 500-row flush interval, each a
   value read from one anchored line rather than a population.
   One reconciliation a reviewer will attempt: `§1.3`'s per-convention counts are
   32 + 61 + 24 + 3 + 10 = 130, and the section's own predicate returns 131 — the 131st line is the
   `def get_logger` at `software/squid/logging.py:68`. The bypass (9) and corrective (2) rows use
   `logging.getLogger`, a different predicate with its own stated scope, so they are not part of that
   sum.
6. **`§3.4` predicates are not tokens.** Per `design.md` §4.5 each row *is* an absence claim with the
   token's fields expanded into `Predicate` / `Scope` / `Result` columns, so a `predicate=` extractor
   does not see them. All twelve were re-run by hand and all twelve return zero — the
   `software/configurations/` row only after `--no-ignore` was added (§E).
7. **`§4`'s `Evidence kind` for code-read rows.** `design.md` §4.6 admits only `[MEASURED]` or
   `[DERIVED: …]`, and this feature has no measured value. Rows concluded by reading code use
   `[DERIVED: …]` while naming the library semantics actually relied on — stdlib `lastResort`,
   `FileHandler` subclassing, stream targeting, exception handling. One row
   (`processing-handler-silent`) says outright that no library semantics are involved.
8. **`§6.3` row three is new**, not inherited from the evidence base: with no start method set
   anywhere, a `fork`-default platform leaves parent and child holding the same `main_hcs.log` handler.
   FR-16.1 covers sinks "resolved **or shared** under concurrency", so it belongs there; it is marked
   `static-read`, its inference carries a basis, and the matching open question is one of the two
   `[UNKNOWN: …]` tokens.
9. **`replica-run` is inherited evidence.** `§6.3` row one records `replica-run` because the
   handler-selection logic was executed against a replica handler stack during reconnaissance. NFR-4
   admits no run inside this feature, so it was not re-executed; the row says so, and the conclusion
   does not depend on the run because attachment order is fixed by two anchors.

## O. Requirement coverage

| Requirement | Where satisfied |
|---|---|
| FR-11 | `§1`, `§1.1` — every named subject anchored, format string quoted verbatim |
| FR-11.1 | `§1.2` — four production configuring sites plus five entry points with no file sink, with the completeness predicate |
| FR-11.2 | `§1.3` — seven naming conventions with prevalence and consequence, plus the double-prefix defect |
| FR-12 | `§2.1` — seven attributes; per-platform paths `[DERIVED: …]`; uniqueness claim tokenised |
| FR-12.1 | `§2.2` — eleven record classes plus the `sys.exit(1)` startup-requirement claim with its failure behaviour |
| FR-13 | `§3.1`–`§3.3` — three partitioned tables, 44 rows, eleven columns, boolean with no blanks |
| FR-13.1 | `§3.0` definition; `Flows through logging framework` mandatory on `§3.2` |
| FR-13.2 | `§3.4` — twelve absence classes, six mandatory plus six further, list declared open |
| FR-13.3 | `§3.5` — seven producers with emitted formats |
| FR-14 | `§4` — fifteen keys with mechanism, anchor, affected modules, destination including `nowhere` |
| FR-14.1 | `§4` — dense unique ranks 1…15, exactly one `Largest by volume = yes` |
| FR-14.2 | `§4.2` — nine modules, termination and evidence kind per row, count plus completeness token on one predicate |
| FR-14.3 | `§4` — `Platform` and `Evidence kind` on every row; `launch:pythonw` and `launch:systemd` are the platform-conditional rows |
| FR-15 | `§5.1` — determination bounded by three formatter-count tokens plus two absence tokens |
| FR-15.1 | `§5.2` — patterns, producing anchors, consequence of rewording, with the silent-failure inference |
| FR-16 | `§6.1` threads; `§6.2` the absence of a funnel and the six-step subprocess derivation |
| FR-16.1 | `§6.3` — three defects with mechanism, resulting path or collision, verification method |
| FR-16.2 | `§6.4` — eleven knobs; `hardcoded-constant` + `No` rows are the not-configurable markings |
| FR-1.3 | six `_Provenance:` lines, one per `##` section |
| NFR-1, NFR-1.1 | §L — 228 / 228 anchors resolve; no bare filename anchors a behavioural claim |
| NFR-1.2, NFR-1.3 | §D — 21 absence and 28 count tokens, all re-run, zero failures, zero stderr |
| NFR-2 | §D — 14 `[INFERENCE]` instances, 14 `basis:` clauses |

## P. Verdict

All assertions pass. **63 tokens** re-run with zero failures and zero stderr bytes; **14 completeness
sites carrying 14 instances**; 228 anchors resolve; the FR-13↔FR-14 join closes with zero unmatched
rows; all 17 tables column-aligned; every scope field single-valued and every absence scope proven live
by a positive control; the bypass slug vocabulary fixed at 15 keys.

Two items for later tasks: the two errata-bound slugs in §M, and the `§6.1` population adjudication in
§N item 4. Nothing in this artifact now departs from a stated count.
