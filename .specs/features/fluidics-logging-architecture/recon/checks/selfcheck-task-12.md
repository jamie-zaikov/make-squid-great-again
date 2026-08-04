# Self-check — Task 12: build the check harness

**Task:** 12. Build the check harness — `spec-memory/checks/*` and the table-spec file.
**Scope of this task:** authoring the harness. **Running** the classes to green, adjudicating the
advisory lints and publishing `verification-report.md` are Tasks 13 and 14. Failures the harness
reports here are **Task 13's input, not this task's failure** (sub-task 12.11).

Every assertion below was executed read-only. The literal command is recorded beside each one.

---

## 1. Files delivered

| File | Lines | Role |
|---|---|---|
| `checks/table-spec.json` | 2,833 | Machine-readable transcription of `design.md` §4.1–§4.12. Drives V7. |
| `checks/v1_structure.py` | 228 | V1 existence and reachability, NFR-7 location and wiring |
| `checks/v2_anchors.py` | 260 | V2 anchor resolution; revision guard first; NFR-1 sample |
| `checks/v3_predicates.sh` | 400 | V3 predicate reproduction; revision guard first; exit status compared |
| `checks/v4_lint.py` | 759 | V4 rules (a)–(k) with per-rule counts |
| `checks/v5_registers.py` | 484 | V5 set-difference joins |
| `checks/v6_refs.py` | 244 | V6 cross-reference and identifier resolution |
| `checks/v7_tables.py` | 375 | V7 table validation, driven entirely by `table-spec.json` |
| `checks/v8_facts.py` | 227 | V8 repeated-fact table (scripted half) |
| `checks/v9_boundary.sh` | 487 | V9 boundary and discipline, clauses (a)–(f) |
| `checks/_common.py` | 1,114 | Shared parsing library. **Not a check.** |

`wc -l checks/table-spec.json checks/_common.py checks/v*.py checks/v*.sh` — 7,411 lines total.

**Why `_common.py` exists, since Task 12 names ten files and this is an eleventh.** The token-scope
rule, the fence definition, the markdown cell splitter, the section-window definition and the
path-root table are each needed by more than one check. Three of the nine ad-hoc greps this harness
replaces were wrong because each re-implemented one of them slightly differently. `_common.py` gives
each of those exactly one implementation, and the two shell checks reach it through a CLI
(`python3 _common.py predicates|tokens|revisions|headings`) rather than re-implementing the token
scanner in bash. It runs no external command except through one whitelist gate (§4 below).

---

## 2. `table-spec.json` covers every named table of `design.md` §4.1–§4.12

**53 spec entries.** Counted by `python3 -c "import json; print(len(json.load(open('table-spec.json'))['tables']))"`.

| Design section | Named tables | Spec entries | Notes |
|---|---|---|---|
| §4.1 Findings register | 1 + the printed `Class` vocabulary | 2 | `findings-register`, `class-vocabulary` |
| §4.2 Unknowns register | 1 | 1 | |
| §4.3 Errata register | 1 | 1 | |
| §4.4 Sink inventory | 3 (partitioned 3.1/3.2/3.3) | 3 | three entries, section-scoped — see §3 below |
| §4.5 Absence classes | 1 | 1 | |
| §4.6 Bypass register + §4.2 sub-table | 2 | 2 | |
| §4.7a–§4.7e Telemetry | 5 | 5 | |
| §4.8 Fluidics inventory | 1 | 1 | |
| §4.9 Lost-observability + FR-18.1 sub-table + FR-18.2 persisted-field table | 3 | 3 | |
| §4.10 catalogue | 33 rows | 31 | 2 rows are not tables — below |
| §4.11 OI reconciliation | 1 | 1 | |
| §4.12 Root notes | 2 (triage, determination) | 2 | |

**PASS.** The two uncovered §4.10 rows are uncovered **by §4.10's own counting rule** — "a row whose
`Columns` cell describes a list rather than columns … is still one block", and V7 validates columns:

- `map-01 §4.2` (FR-4.1) — "two explicit lists, each item anchored". No columns to validate.
- `map-04 §2.1` (FR-19.1) — "numbered anchored step list plus a stated round↔time-point relation".

Both are prose/list blocks; their content is V2's (anchors) and V10's (the read pass). The §4.10 row
count was re-derived rather than trusted, by parsing the catalogue's header row out of `design.md`:
33 rows, 31 + 2 = 33. **PASS.**

Also recorded in the spec, with authority, so a later reader does not have to re-derive them:

- **The two `Bypass` traps.** `map-05 §3.x`'s `Bypass` is conditional — non-dash **iff**
  `In main log = No` (`design.md:655`). `map-06 §1.1`'s `Bypass` carries **no** conditional; its whole
  specification is "slug into `map-05 §4`, or `—`" (`design.md:761`). They are separate entries and
  neither inherits the other's rule. Applying one to the other fails a correct artifact.
- **`Flows through logging framework`** is mandatory on `map-05 §3.2` only; the dash is permitted on
  §3.1 and §3.3 (`design.md:653`). That is why three tables with identical headers need three
  section-scoped entries.

---

## 3. Where the transcription had to interpret rather than copy

Recorded because a silent interpretation is indistinguishable from a mistake.

| # | Interpretation | Why the literal reading fails a correct artifact |
|---|---|---|
| 1 | `columns_mode: superset` for the §4.10 catalogue, `exact` for the §4.1–§4.9 registers | §4.10's `Columns` cell names required columns without claiming to be exhaustive. `map-03 §1.3` legitimately adds `Application mode` — §4.10 itself says "plus the stated primitive→application-mode mapping". |
| 2 | Column names matched after normalisation (backticks, `(+ anchor)`, `+ anchor`, en-dashes) | §4.7c writes `Path` (+ anchor); `map-02 §4.3` writes `Path (+ anchor)`. Same column. |
| 3 | `dash_ok_all` on the §4.10 entries | For those tables `design.md` states a column list but **no blank rule**, so there is nothing to "explicitly allow" against. A dash there is an authored not-applicable statement, not an omission: `map-01 §1`'s `PINNED value` and `map-04 §4`'s `Clearing paths` both carry one truthfully. Where a blank rule *is* stated (§4.1–§4.9, §4.11, §4.12) `dash_ok` is listed column by column. |
| 4 | `contains_any` rather than a closed vocabulary for `Target` where `design.md` names no value list | The sanctioned claim-level attribution form is a brace token, a row may attribute two halves to two generations, and a cell may carry a trailing finding identifier: `map-03 §2.2` reads `` `{PINNED}` and `{SQUID-SIDE}` `FLA-F-042` ``, which is exactly the construction §2.7 and `map-00 §1.4.1` prescribe. An exact vocabulary fails it. |
| 5 | Prefix rather than exact matching for `Result` (§4.5), `Evidence kind` (§4.10/`map-01 §3`) and `Reachable from a configuration file?` (§4.10) | Those cells answer the column and then qualify the answer: "`0 matches`. <what the claim rests on>", "`read` plus [EXECUTED: …]", "No — <why>". The answer is present and crisp; only punctuation follows. |
| 6 | `Note` in §4.12's triage table is a `value_pattern` admitting a `research/` prefix, not a closed vocabulary of three filenames | The three root notes were relocated into `research/` by an operator. `map-09 §2.4` records the byte-identity across the move and cites the current paths. A closed vocabulary of the bare filenames fails a correct triage table. |
| 7 | `conditional.otherwise = "dash"` only where `design.md` writes "otherwise `—`" in so many words | Elsewhere ("required iff `no`") the negative direction is left unconstrained: failing a row for carrying extra true information is not an obligation any requirement states. |
| 8 | `map-07 §2` resolved to §2's **subtree** (the register table sits at §2.2), `map-01 §2` to §2.1 | §4.1 and §4.10 name the parent section; the tables sit under numbered sub-headings. Recorded as `section_note` on both entries. |

---

## 4. Read-only, and whitelist-restricted

**Assertion: no script writes, creates, deletes or mutates `git` state.**

- `rg -n 'open\([^)]*["'"'"'](w\|a\|x)|\.write_text|shutil|os\.remove|unlink|mkdir|makedirs|rmtree' checks/*.py checks/*.sh`
  → **no file is opened for writing in any script**. The only writes in the harness are to stdout.
- `rg -n '(^|[|;&(]|\$\()\s*(cut|head|cat|tr|sed|awk|mktemp|rm|rev|find|touch|tee|xargs) +[-"'"'"'$/a-z]' checks/*.sh checks/*.py`
  → **no hits.** V3 originally captured stderr through `mktemp` + `rm`; it now takes two read-only
  captures instead, so the harness writes **nothing anywhere — not even under `$TMPDIR`**. (The
  trailing character class matters: a first draft of this scan matched the *variable* `head=` in four
  places and reported hits for a command none of them invokes. A scan whose own false positives are
  indistinguishable from real ones is exactly the shape this harness exists to avoid.)
- `git hash-object` appears in exactly one executable position (`v9_boundary.sh:219`) and never with
  `-w`. `_common.run` refuses `-w` outright.

**Assertion: every external command invoked is inside the whitelist.** The harness runs commands in
three classes, and the classification is stated rather than blurred:

| Class | Commands | Authority |
|---|---|---|
| Repository queries | `rg`, `grep`, `git grep`, `git ls-files`, `git status`, `fd`, `ls`, `wc`, `sort`, `uniq`, `stat`, `git rev-parse`, `git hash-object` (never `-w`) | `design.md` §6's whitelist verbatim |
| Predicates re-executed by V3 | the nine of `map-00 §1.4.4`: `rg`, `grep`, `git grep`, `git ls-files`, `fd`, `ls`, `wc`, `sort`, `uniq` — validated **per pipeline stage** | §2.2, §1.4.4 |
| Harness plumbing, which touches no repository | `python3` (the interpreter of seven of the nine checks), and `printf` / `read` / `case` (bash builtins) | — |

`_common.run()` is the single gate for class 1 and **refuses** anything else. Demonstrated:

```
git hash-object -w README.md -> REFUSED: git hash-object -w would write to .git/objects
git commit                   -> REFUSED: git subcommand ['commit'] is not on the whitelist
sed -i x                     -> REFUSED: 'sed' is not on the harness whitelist
git rev-parse HEAD           -> ran, rc=0
```

Per-script external-command usage (repository-query class):

| Script | Commands used |
|---|---|
| `v1_structure.py` | `git ls-files`, `rg` (via `_common.run`) |
| `v2_anchors.py` | `git rev-parse`, `git ls-files -s` (guard). File existence and length are read in-process — `stat` and `wc -l` return the same two numbers and neither can write. |
| `v3_predicates.sh` | `git rev-parse`, `git ls-files -s`, `grep` (guard/report); `python3` (shared extractor); then each token's own whitelisted predicate |
| `v4_lint.py`, `v6_refs.py`, `v7_tables.py`, `v8_facts.py` | none — file reads only |
| `v5_registers.py` | none — file reads only, including the recon reports for the baseline re-derivation |
| `v9_boundary.sh` | `git status --porcelain -uall`, `git hash-object` (never `-w`), `rg`, `grep`, `sort` |

**PASS on all three assertions.**

**Assertion: no check script is referenced from any CI config, `Makefile`, `pyproject.toml` or repo
documentation.** V1's `nfr-7-not-wired` rule runs one `rg --fixed-strings` per script name over
`.github/**`, `Makefile`, `pyproject.toml`, `setup.cfg`, `setup.py`, `tox.ini`, `noxfile.py`,
`.pre-commit-config.yaml`, `*.yml`, `*.yaml`, `*.cfg`, `*.toml` → **0 references. PASS.**
V1 also asserts that no `map-*.md` and no `checks/` path is tracked by git
(`git ls-files -- <feature>/spec-memory/map-*.md <feature>/spec-memory/checks` → empty), so neither
the deliverable nor the harness is committed as repo tooling or documentation. The scaffolded
`spec-memory/README.md` **is** tracked, by the framework's own `.gitignore` re-include, and is
out of scope — the obligation is over the deliverable and the harness, not over the directory.

**Assertion: `v7_tables.py` reads its schema only from `table-spec.json`.** Every table name, column
name, vocabulary value, conditional and uniqueness constraint is data; the script implements only the
generic constraint kinds it reads back:

```
entry.get(...) keys: closed, columns, columns_mode, conditional, contains_any, dash_ok,
                     dash_ok_all, dense_int_unique, exactly_one, match, max_tables,
                     min_tables, non_blank, row_count, section, section_scope, unique,
                     value_pattern
```

A programmatic diff of every string datum in the spec against the source of `v7_tables.py` returns
only incidental English words in comments and error messages (`present`, `absent`, `JSON`, `value`,
`scope`) — no table name, no vocabulary value, no column list. **PASS.**

---

## 5. Each script executes and produces a report

Run once against the current set, from an unrelated working directory (`cd /tmp`) to prove no check
depends on the caller's cwd:

| Check | Exit | Summary |
|---|---|---|
| V1 `v1_structure.py` | 0 | `PASS=12` |
| V2 `v2_anchors.py` | 2 | `BLOCKED=1` — revision guard; see §7 |
| V3 `v3_predicates.sh` | 2 | `BLOCKED=1` — revision guard; see §7 |
| V4 `v4_lint.py` | 1 | `PASS=11, FAIL=2, ADVISORY=3` |
| V5 `v5_registers.py` | 0 | `PASS=12, MANUAL=2` |
| V6 `v6_refs.py` | 0 | `PASS=8` |
| V7 `v7_tables.py` | 0 | `PASS=54` |
| V8 `v8_facts.py` | 0 | `PASS=4, MANUAL=1` |
| V9 `v9_boundary.sh` | 0 | `PASS=11, FAIL=0, ADVISORY=2` |

Exit codes are uniform across the nine: **0** all mechanical rules passed, **1** at least one
failure, **2** blocked (a precondition does not hold, so the result would be meaningless), **3** the
check could not run — which is reported as a failure and never as a pass. `ADVISORY` and `MANUAL`
outcomes never set a failing status on their own; they are always printed and always counted.

**PASS: all nine execute and emit a report.**

### Known-true invariants the harness confirmed rather than discovered

These were stated in the task assignment; the harness reproduces each independently, which is the
strongest evidence available that the extractor implements the token-scope rule correctly.

| Invariant | Confirmed by | Result |
|---|---|---|
| 37 `[PREDICATE-COMPLETE:` instances outside `map-00 §1.4`'s definition region | V4 (k1) | 36/36 sites, **37/37 instances**, 0 stray |
| 0 `[FINDING:` / `[UNKNOWN:` collection tokens outside fenced specimens | V6 | **0** residue, 3 specimens skipped |
| 112 findings, 45 unknowns, 9 errata | V6, V8 | **112 / 45 / 9**, each dense `001..n`, none duplicated |
| zero dangling `FLA-*` citations | V6 | 440 citations, **all resolve**; 5 illustrative `FLA-?-NNN` forms correctly do not parse as citations |
| 5,057 lines under check | `wc -l` over the ten artifacts | 5,057 |

---

## 6. Which rules are advisory — exactly four across the harness

`design.md` §6 fixes the count at four and names them. The two scripts that carry them say so in
their own headers and in their reports.

| Rule | Script | Why no regex settles it |
|---|---|---|
| **(i) target-scope attribution** | `v4_lint.py` | Its **principal adjudication target is prose attribution**: "one generation … while the other …" passes both FR-1.4's banned-synonym list (no forbidden literal) and a brace-token grep (no token is missing, because the sentence carries none). Invisible to every mechanical rule by construction. Reported in two parts: sections lacking a scope line, and candidate prose-attribution phrases. |
| **numeric-literal-without-`[COUNT …]`** | `v4_lint.py` | Whether a numeral is a claim or an incidental figure is a judgement. |
| **(d) imperative half of V9** | `v9_boundary.sh` | Imperative mood over a file path is not greppable. The diff **signature** half of (d) is mechanical and non-advisory. |
| **(f) secret-value entropy hit** | `v9_boundary.sh` | Entropy heuristics false-positive, so a hit is adjudicated and recorded — never auto-failed, never silently dropped. |

**Rule (k) is not among them.** Both sub-rules are non-advisory: (k1) counts positively by site
against §2.14's table, and (k2) has an *adjudication path* rather than a threshold — a hit is
resolved by recording one of §2.14's three outcomes in `checks/lint-adjudications.tsv`
(`rule <TAB> artifact <TAB> line <TAB> outcome <TAB> reason`). That file **does not exist yet**, and
it is deliberately not created here: pre-populating it would be this task adjudicating Task 13's
findings. Absent the file every hit stands as a failure, which is the intended default — waving a hit
through, or silencing it by deleting the word, is forbidden. Rule (c) uses the same ledger.

Two further outcomes are neither passes nor advisory rules, and are labelled `MANUAL` so they cannot
be mistaken for either: V5(7b) and V8(5). Both are joins whose source side is natural language; §8
below explains why neither could be written soundly and where each is discharged instead.

---

## 7. V2 and V3 report BLOCKED on this tree — the guard, working as specified

The revision guard is evaluated **first** in both, before any anchor is resolved or any predicate
executed. Three of its four assertions hold; the first does not:

```
parent HEAD           = 7289623335a3053427eea5451610f4314f88e92e
map-00 §2.1 records   = e34dec3dfd9021420436b975bfb21c3076f8537d   <-- differs
fluidics_v2 gitlink   = 79c29140980b1232a0f04fd6915d05c3d5557f84   == recorded pin
submodule checked out = yes
fluidics/ HEAD        = 25ce11b537f4dab49855c54dd2604ad839c1b949   == recorded tip
```

`BLOCKED` — **not pass and not fail** — and nothing further is evaluated, because a count asserted
against a different tree is meaningless. The recorded commit is still present in the repository
(`git rev-parse --verify` resolves it), so the drift is two commits forward, not a rewritten history.

This is **the harness reporting correctly, not a harness defect**, and it is escalated to the
orchestrator rather than worked around. Per `design.md` §6 the repair is to restore the tree to the
recorded revision; if the drift is itself legitimate, the recorded revision in `map-00 §2.1` is
re-derived and updated by its owner — the guard **reads that table**, so it needs no override and
none exists. Determining whether the drift touched any anchored path needs
`git diff --name-only <recorded> HEAD`, which is outside the check whitelist and is therefore an
out-of-band adjudication step, recorded as such in the blocked report.

**The body of both checks was exercised separately** with the guard stubbed, to prove the harness
would work once the precondition holds (a stubbed run is a test of the script, never a check result):

- V2: **2,244 anchors** over 1,245 anchored claim lines — 0 unresolved, 0 out of range. The two bare
  `widgets.py:9932` / `widgets.py:9096` tokens are on errata rows and correctly exempt under NFR-1.1.
  The deterministic NFR-1 sample drew 10 claims at *k*=124 and printed them, re-drawable.
- V3: **335 of 341** executable tokens reproduced; 5 `enum:`-form tokens routed to V5; 1 count
  mismatch and 4 scope-grammar observations remain, all substantive (§9).

---

## 8. Checks that could not be written soundly, and what carries them instead

Recorded here rather than passed silently. In each case a *correct* artifact could fail the
mechanical predicate, so per the check-design rule the predicate is wrong and no threshold repairs it.

1. **V5(7) — "every fluidics sink named anywhere in the evidence base appears in `map-06 §1.1`".**
   The source side is recon **prose**; sink names cannot be extracted from it mechanically. The
   mechanical half is checked non-advisorily: every source section named in the site's `enum:`
   predicate appears in at least one `Source section` cell (7 of 7). The set difference itself is
   reported `MANUAL` with the seven sections to read, and is discharged by the Task 14 read pass.
2. **V8 — "the anchor cited for a given named claim".** Recognising that two artifacts assert the
   *same named claim* is semantic. Grouping by the numeral would equate every unrelated 12; grouping
   by prose equates nothing. The four families that *are* identifiable by derivation are checked
   (`[COUNT …]` agreement by (predicate, scope), register row counts claimed vs derived, SHA
   prefix consistency, absence-vs-count contradiction); the semantic family is `MANUAL` and belongs
   to V8's own manual half.
3. **V5(2) — "every `recon-fluidics-v2.md §9` bullet".** §9 prints no numbering and holds **two**
   top-level list shapes (14 `-` items and 4 numbered items), so what "§9 bullet *n*" counts is an
   authoring convention, not a fact of the file — unlike `recon-fluidics.md §4`, whose numbering
   `design.md` §4.2 fixes explicitly. Coverage against a guessed base would fail a correct register.
   Split into (2a) non-advisory **density** — a gap below the highest cited index is a skipped item
   however the list is numbered — and (2b) the population comparison, `MANUAL`, printing both list
   shapes. **(2b) currently diverges** (highest cited 9, section holds 18 items) and needs Task 13/14
   to either read §9 or state the numbering convention in `map-06 §2.1`.
4. **V6 — bare `§x.y` reference resolution.** `design.md` §6 scopes V6 to the `map-NN §x.y` form, and
   deliberately so: a bare `§` resolves through a **discourse** antecedent that may be a filename, a
   `map-NN` stem, a phrase like "the same report", and may sit in an earlier paragraph
   ("Conventions are `map-00 §1`: path roots (`§1.3`), target labels (`§1.2`)"). No lexical predicate
   settles it. Reported as a census: 557 bare references, 336 resolving within their own artifact,
   221 in paragraphs naming another document, **0 resolving neither way**. Residual gap, stated
   rather than papered over: a *mistyped* self-reference is caught by the read pass, not mechanically.
5. **V4(g) — `recon-` containment.** `design.md` §2.12's literal form ("flag any occurrence outside
   two contexts") fails three kinds of required content: an errata `Report` cell must name the wrong
   report (NFR-10.1), `map-08 §1` must state the source-numbering convention that makes FR-22's 26
   reproducible (§4.2), and an `enum:` predicate names recon sections outright (§2.14). The rule
   therefore tests NFR-9.1's actual offence — **delegation**, a pointer phrase whose object is the
   report — and the mention census (17 of 125 outside the canonical contexts) is printed beside it as
   data, not as a rule. This is the one place the harness narrows a rule the design states more
   broadly; it is flagged for the orchestrator rather than settled here.
6. **V9(c4) — "no remote name beyond the two O8 records".** The authorised set is not machine-readable
   anywhere in the checked set, so it is read from `scope.md`, where O8 is recorded. `scope.md` yields
   one address while the set names two; the clause therefore reports the census of distinct addresses
   and defers to (c3b), whose predicate is the **act** (a URL in a fetch instruction) rather than the
   mention — because FR-2.3 obliges `map-01` to state both remotes, so a mention-keyed predicate fails
   a correct artifact.

---

## 9. What the harness reports on the current set — Task 13's input, not this task's result

Recorded so Task 13 starts from a list rather than a re-run.

| Check | Finding | Class |
|---|---|---|
| V4 (c) | 3 unadjudicated remediation-vocabulary hits (`map-01:404`, `map-05:211`, `map-07:39`) after quoted, negated and code-span mentions are excluded | repair or record an adjudication |
| V4 (k2) | 13 unadjudicated completeness words in claim position, in sections outside §2.14's two lists (e.g. `map-00 §2.3`, `map-04 §2.1`, `map-05 §3`) | §2.14's three-outcome adjudication |
| V4 (i) | 39 sections without a scope line and 43 candidate prose attributions | advisory |
| V4 numeric | 77 claim lines with a bare numeral and no adjacent `[COUNT …]` | advisory |
| V5 (2b) | `recon-fluidics-v2.md §9`: highest cited bullet 9, section holds 18 top-level items | manual |
| V5 (7b) | sink-name set difference over 7 recon sections | manual |
| V8 (5) | repeated-fact table: 5 (predicate, scope) groups asserted more than once, 3 across artifacts | manual |
| V3 | `map-02:457` — `n=5` is a **de-duplicated** figure (19 occurrences, 5 distinct match texts). `map-00 §1.4.4`: `n=` states what the predicate actually returns, so this needs a `\| sort -u \| wc -l` reduce stage or the enumeration count | substantive |
| V3 | 4 `[ABSENT …]`/`[COUNT …]` tokens carry a **population description** where `map-00 §1.4.1`'s grammar for families 1 and 2 says `<path-or-glob>` (`map-06:82`, `map-09:344`, `map-09:351`, +1). Their predicates reproduce; the grammar is the defect, reported separately so the two are never conflated | substantive |
| V2, V3 | BLOCKED on the revision guard (§7) | escalated |
| V9 (a) | 17 baseline entries no longer reported by `git status` — the three root notes and five other root files relocated into the now-ignored `research/`, and this feature's own spec documents committed. Outside the specified predicate (which tests entries that are **new or changed**), so it does not fail the clause, but it is printed for adjudication | adjudicate |
| V9 (b) | The three root notes resolve only under `research/`. Blob hashes are **byte-identical** to the baseline, which is what the clause obliges; the relocation is reported, never silently accepted | recorded |

---

## 10. Assertion summary

| # | Assertion | Command / method | Result |
|---|---|---|---|
| 1 | All ten deliverables plus `_common.py` exist under `spec-memory/checks/` | `ls -l checks/` | PASS |
| 2 | `table-spec` covers every named table of §4.1–§4.12 | §2, with the §4.10 row count re-derived from `design.md` | PASS |
| 3 | The two `Bypass` specifications are kept apart | `table-spec.json` `_traps` + two separate entries | PASS |
| 4 | No script writes, creates, deletes or mutates `git` state | `rg` for write modes and write-capable commands; zero hits | PASS |
| 5 | Every external command invoked is inside the whitelist | per-script census in §4; `_common.run` refuses the rest, demonstrated | PASS |
| 6 | No check script is referenced from CI, a build file or repo documentation | V1 `nfr-7-not-wired`, one `rg` per script name | PASS |
| 7 | Neither deliverable nor harness is tracked by git | V1 `nfr-7-untracked`, `git ls-files` | PASS |
| 8 | `v7_tables.py` carries no hardcoded schema | programmatic diff of spec data against the source | PASS |
| 9 | Each of the nine executes and emits a report, from any cwd | run from `/tmp` | PASS |
| 10 | `v4_lint.py` implements (a)–(k) with per-rule counts and marks exactly the two advisory rules | V4's report header and per-rule lines | PASS |
| 11 | Exactly four advisory rules across the harness, and rule (k) is not one | §6 | PASS |
| 12 | V2 and V3 evaluate the revision guard first and report blocked, not pass and not fail | §7 | PASS |
| 13 | Every unrunnable path reports failure, never a pass | executed, three ways — §11 | PASS |
| 14 | V9 refuses to run against an absent artifact set | precondition added after the test in §11 found (c)–(f) passing vacuously | PASS |
| 15 | The known-true invariants reproduce | §5 | PASS |

**Every assertion of this self-check passes.** The failures and blocks the harness reports are its
output, not its defects, and are enumerated in §9 as Task 13's input.

---

## 11. The unrunnable paths were tested, not assumed

"A check that cannot run reports failure, never a pass" is the one property that cannot be verified by
a passing run, so each branch was exercised.

| Test | Method | Result |
|---|---|---|
| V9(a)/(b) with a missing baseline | a copy of the script with `BASELINE` pointed at a nonexistent path, `HERE` still the real `checks/` | `FAIL (a) … is missing, empty, or does not record the verbatim capture command`; `FAIL (b) unrunnable`. Clauses (c)–(f) still ran and passed on their own merits, which is correct: they do not depend on the baseline. `EXIT 1`. |
| V9 with an empty artifact directory | a copy with `HERE=/tmp/fakechecks` | `FAIL harness: /tmp holds 0 artifact(s) matching map-*.md`, `EXIT 3`. |
| V7 with no `table-spec.json` | a copy with `SPEC_PATH` pointed at a nonexistent file | `FAIL harness: this check could not run -- … is absent -- V7 has no schema to run against`, `EXIT 3`. |

**The second test found a real defect in this harness and it was repaired.** Before the fix, V9 with an
absent artifact set reported `PASS (c1) map-00 carries 0 git ls-remote occurrences`,
`PASS (c2) all 0 occurrences sit in a citation position`, `PASS (c3a) zero occurrences of git
fetch …` — six clauses passing over an empty file list. That is precisely the *passing vacuously when
the environment is absent* shape `design.md` §6 names as one of V9's two latent failure modes, and it
had reproduced itself inside the check written to catch it. `v9_boundary.sh` now asserts the artifact
set as a precondition and exits 3 when it is absent. The seven Python checks already had the
equivalent guard through `_common.die_unrunnable`, and V3 exits 3 when the shared extractor returns no
tokens.
