# Self-check — Task 13: run V1–V9, adjudicate the advisory lints, repair to green

**Task:** 13. Run V1–V9, adjudicate the advisory lints, repair to green.
**Scope of this task:** running the harness Task 12 built, triaging every failure, repairing it, and
recording the adjudications. V8's manual half, V10, and `verification-report.md` are Task 14.

Every command below was read-only. Nothing was written outside
`.specs/features/fluidics-logging-architecture/spec-memory/`.

---

## 1. Final per-class result

Every check run from `/tmp`, so no result depends on the caller's working directory.

| Class | Script | Exit | Final summary |
|---|---|---|---|
| **V1** Existence and reachability | `v1_structure.py` | 0 | `PASS=12` |
| **V2** Anchor resolution | `v2_anchors.py` | 0 | `PASS=8` — guard passes; 2,244 anchors, 0 unresolved, 0 out of range |
| **V3** Predicate reproduction | `v3_predicates.sh` | 0 | `PASS=338 FAIL=0 SKIPPED(enum:)=5 SCOPE-GRAMMAR=0 POPULATION-SCOPE=5` |
| **V4** Marker discipline | `v4_lint.py` | 0 | `ADVISORY=3, PASS=13` — zero failures on every non-advisory rule, both sub-rules of (k) included |
| **V5** Register completeness joins | `v5_registers.py` | 0 | `MANUAL=2, PASS=12` |
| **V6** Cross-reference and identifier resolution | `v6_refs.py` | 0 | `PASS=8` |
| **V7** Vocabulary and blank-cell validation | `v7_tables.py` | 0 | `PASS=54` (53 spec entries, 802 rows) |
| **V8** Internal consistency (scripted half) | `v8_facts.py` | 0 | `MANUAL=1, PASS=4` |
| **V9** Boundary and discipline | `v9_boundary.sh` | 0 | `PASS=11 FAIL=0 ADVISORY=2` |

**Task 13's completion criterion is met.** V1, V2 (resolution half), V3, V5, V6, V7 and V9 report zero
failures; V4 reports zero failures on every non-advisory rule including (k1) — **36/36 sites, 37/37
instances** — and (k2). Every advisory instance has a written verdict (§6). No check was weakened:
each of the three check repairs below made a predicate test its obligation where it was testing a
narrower shadow of it, and each is stated with the correct artifact it was failing. No `[COUNT …]`
token was deleted. No register identifier changed: `map-07` still ends at `FLA-F-112`, `map-08` at
`FLA-U-045` / `FLA-E-009`, and no erratum or finding was opened, for the reason given in §4.1.

### Known-true invariants, re-confirmed on the final set

| Invariant | Confirmed by | Result |
|---|---|---|
| 37 `[PREDICATE-COMPLETE:` instances at 36 sites, outside `map-00 §1.4` | V4 (k1) | **36/36 sites, 37/37 instances**, 0 stray |
| Distribution `map-02` 6 · `map-03` 5 · `map-04` 5 · `map-05` 14 · `map-06` 5 · `map-08` 1 · `map-09` 1; `map-01` and `map-07` none | token census over the set | exactly as stated |
| 0 `[FINDING:` / `[UNKNOWN:` collection tokens outside fenced specimens | V6 | **0** residue, 3 specimens skipped |
| 112 findings, 45 unknowns, 9 errata, each dense from 001 | V6 | **112 / 45 / 9** |
| 0 dangling `FLA-*` citations | V6 | 440 citations, all resolve |
| all 8 FR-21.1 mandatory classes populated in `map-07` | V5 (4) | 8/8, and they are the ordered prefix of `map-07 §1`'s 25 printed values |
| the three root notes byte-identical across the operator relocation | V9 (b) | 6/6 recorded blob hashes re-derived identical |

Set size after repair: **5,111 lines** over the ten artifacts (`wc -l`), up from 5,057.

---

## 2. What the first run reported, and how each failure was triaged

Nine failures/blocks on the first run. Every one is triaged below into exactly one of three
categories, and the category is stated before the repair.

| # | Class | Failure as reported | Category | Repair |
|---|---|---|---|---|
| 1 | V2 | `BLOCKED` — revision guard: parent HEAD `72896233`, `map-00 §2.1` records `e34dec3d` | **(a)** artifact | §3.1 |
| 2 | V3 | `BLOCKED` — the same guard | **(a)** artifact | §3.1 |
| 3 | V3 | `FAIL scope-grammar` ×4 — a population phrase in `scope=` on a family-1/2 token | **(b)** check | §4.2 |
| 4 | V3 | `FAIL map-02:457` — `n=5` is a de-duplicated figure; the predicate returns 19 | **(a)** artifact | §3.3 |
| 5 | V4 (c) | `map-01:404` `'should'` in prescriptive position | **(a)** artifact | §3.4 |
| 6 | V4 (c) | `map-05:211`, `map-07:39` | **(c)** recorded verdict | §5 |
| 7 | V4 (k2) | `map-05:348` (§4), `map-05:525` (§6.1) — a hit at a mandatory site whose token (k1) had just verified | **(b)** check | §4.1 |
| 8 | V4 (k2) | the other 11 hits | **(c)** recorded verdict | §5 |
| 9 | V9 (a) | the vanished-entry list under-reported by one, via a substring match | **(b)** check | §4.3 |

Two further defects were found *while* triaging, not reported by any check, and repaired as (a):
`map-05 §4.1` asserted "the two tokens at `§4`" where `§4` carries one (§3.5), and three genuine
prose attributions surfaced during the rule (i) adjudication (§6.1). One advisory hit was closed by
adding a token rather than by a verdict (§6.2, `map-08:195`).

Nothing else failed. V1, V6 and V7 were green on the first run and stayed green.

---

## 3. Category (a) — repairs to the deliverable

### 3.1 `map-00 §2.1`: the recorded parent revision was stale, which blocked V2 and V3

This is the one repair with real consequences, so the reasoning is recorded in full.

**What the guard reported.** `git rev-parse HEAD` is `7289623335a3053427eea5451610f4314f88e92e`;
`map-00 §2.1` recorded `e34dec3dfd9021420436b975bfb21c3076f8537d`. The submodule pin, the submodule
checkout and `fluidics/`'s tip all matched. V2 and V3 therefore reported `BLOCKED` — not pass and not
fail — and evaluated nothing, exactly as `design.md` §6 specifies.

**The out-of-band adjudication step, which §6 says this needs.** `design.md` §6 offers two
resolutions: restore the tree, or — since the guard *reads* `map-00 §2.1` rather than a literal —
re-derive the recorded revision. Deciding between them needs
`git diff --name-only e34dec3d..HEAD`, which is outside the check whitelist. Run read-only, it returns
six paths:

```
.specs/features/fluidics-logging-architecture/design.md
.specs/features/fluidics-logging-architecture/input-data/README.md
.specs/features/fluidics-logging-architecture/requirements.md
.specs/features/fluidics-logging-architecture/scope.md
.specs/features/fluidics-logging-architecture/spec-memory/README.md
.specs/features/fluidics-logging-architecture/tasks.md
```

`git log --oneline e34dec3d..HEAD` names them: `73c1e3ba docs(specs): add
fluidics-logging-architecture spec set` and `72896233 docs(specs): fix five conventions defects found
during Wave 1 authoring`. The drift is **this feature's own planning documents being committed to its
own branch**, on the branch only — `master` is still at `e34dec3d`, and
`git rev-list --count master..HEAD` is now `2` where `§2.1` claimed `0`.

**Why the repair is the artifact and not the tree.** Restoring the tree would mean discarding two
commits that hold this feature's spec set — destructive, outward-facing, and pointless here: not one
of `software/`, `software/fluidics_v2/`, `fluidics/`, `research/` or a sibling `requirements.md`
appears in that diff, so every anchor and every predicate in the deliverable resolves **identically**
at both revisions. The recorded revision is re-derived, not re-based: it names the same tree under the
name that tree now answers to. `design.md` §6's prohibition — "a count mismatch caused by drift is
repaired by restoring the tree, **never** by correcting the count or opening an erratum" — is
untouched: no count was corrected and no erratum opened. What changed is the revision *record* that
FR-1.6 asks `map-00 §2` to carry, which is what the guard reads.

**Edits.** The `Parent repository` row now records `7289623335a3053427eea5451610f4314f88e92e` /
`72896233`. The branch paragraph states the two commits and the new `rev-list` value, keeps the
superseded SHA in full so the move is auditable and so V8(3)'s abbreviation check still resolves
`e34dec3d`, lists the six diff paths rather than quantifying over them, and carries an
`[EXECUTED: …]` token recording the three commands and the fact that `git diff --name-only` is an
out-of-band step no check runs. `§2.2` gained one paragraph stating that its three bullets describe the
tree **as inherited** — not a running status — and pointing at `tree-baseline.md` §7 and at `§2.1`.

**`tree-baseline.md` was not touched.** §1 still records `e34dec3d` as the revision at capture. Its
own prohibition on re-capture, and `design.md` §6's, both hold.

**Residual fragility, recorded because it will recur.** The guard binds the deliverable to a HEAD SHA.
Any further commit on this branch — including the commit that eventually carries Task 13's own
output — re-blocks V2 and V3 until `§2.1` is re-derived again. That is the guard working as designed,
but it means V2/V3 must be re-run *after* the last commit of the feature, which Task 15.7 already
requires.

### 3.2 Verification that V2 and V3 then ran

V2: guard PASS, **2,244 anchor tokens over 1,245 anchored claim lines**, 0 unresolved, 0 out of range,
2 bare `filename:line` tokens correctly exempt on errata rows, 1 sibling-spec shorthand resolved by
the documented fallback, `relocated-paths [n=0]`, and the NFR-1 sample drawn at *k*=124. V3: 338
tokens reproduced, 5 `enum:` forms routed to V5.

### 3.3 `map-02 §3.4`: `n=5` did not state what its predicate returns

V3 reported `n=5` against a predicate returning 19 lines: five *distinct* opcode names over nineteen
call sites. `map-00 §1.4.4` requires `n=` to state what the predicate actually returns, and NFR-1.3
requires the claimed number to be reproducible — a re-runner got 19. The check prescribes the repair
and the repair was taken: the token's predicate gained a `\| sort -u \| wc -l` reduce stage (both
stages whitelisted, both validated), and the nineteen-occurrence figure is now carried by its own
`[COUNT n=19 …]` beside it, so the de-duplication is explicit rather than silent. No count was
deleted; one was added. The claim sentence is unchanged.

### 3.4 `map-01 §4.2`: a prescriptive clause outside the quarantine block

"It is the direction correctness should move" is this feature expressing a preference about the
subject system, which NFR-5 confines to the non-normative block. Rewritten to the fact it rests on: "A
fault that was silent becomes a fault that halts the run, and that is a change a deployment has to be
ready for." Nothing was deleted to silence the word — the sentence still says the behaviour change is
not a pure gain, which is the substance.

### 3.5 `map-05 §4.1`: "the two tokens at `§4`" where `§4` carries one

Found while triaging the (k2) hit at the same line. `§4` carries exactly one
`[PREDICATE-COMPLETE …]`, at line 356; the plural is a survival from a two-token formulation that
`map-05 §3` explains was deliberately collapsed to one so the global instance total stays at 37.
Corrected to "the single token at `§4`". Had it been left, the sentence would have contradicted both
`§4` and the 37-instance invariant.

### 3.6 `map-00 §1.4.1`: the families-1/2 `scope=` grammar

Paired with the check repair at §4.2; the reasoning is there.

---

## 4. Category (b) — repairs to the checks, because a correct artifact was failing

Three. In each case the predicate tested a narrower shadow of its obligation, so an artifact that
satisfies the obligation failed — the shape `design.md` §6's check-design rule forbids, and one that
no threshold-tuning repairs.

### 4.1 V4 (k2) fired at a mandatory site whose token (k1) had just verified

**Reported:** `map-05:348` (§4, "Every path whose output does not reach the main log") and
`map-05:525` (§6.1, "All threads in the main process log to the same `squid` root logger").

**Why the artifact is correct.** Both are §2.14 **mandatory sites**, and (k1) reports both as carrying
a well-formed token — at lines 356 and 533. §2.14's placement rule puts the token "on the line
immediately below the heading **or table caption** that introduces the enumeration". At both sites the
caption follows a paragraph of prose, so the token legitimately sits *below* the claim sentence. The
qualifier is present, at the placement the design prescribes, and the check's own sibling rule says so.

**Why the predicate was wrong.** (k2) looked for a qualifier in the claim unit, in the six lines below
the heading, and in a ±4-line window — three proximity windows, none of which reaches line 356 or 533.
Widening a window would be exactly the threshold-tuning §6 rules out, and would still be a proxy.

**Repair.** Before recording a hit, (k2) now treats a completeness word as qualified when the section
it sits in **is a §2.14 mandatory site that (k1) resolved** — the mandatory-site table *is* the record
that the section's completeness claim carries a predicate. Deliberately the section's own number and
not its ancestors: a subsection making a *different* completeness claim must still be adjudicated,
which is why `map-05 §4.1`'s three hits survived the repair and went to the ledger instead. The rule's
teeth are unchanged everywhere they matter — at sections named in neither of §2.14's lists.

### 4.2 V3's scope-grammar clause failed a claim no path-or-glob scope can express

**Reported:** four family-1/2 tokens whose `scope=` names a population in words
(`map-02:457`, `map-06:82`, `map-09:344`, `map-09:351`).

**Why the artifacts are correct, and why the prescribed split cannot be applied.** `map-02 §3.4`'s
`[COUNT n=5 …]` sits *adjacent to* a `[PREDICATE-COMPLETE …]` carrying the identical `predicate=` and
the identical `scope=`; §2.14 admits `scope=<path, glob, or population>` for that family and states
that the three field-carrying families share one grammar **deliberately**, so one extractor reads all
three. Splitting the `[COUNT …]` per root while its twin keeps the population phrase would make the
two disagree about the same population — and splitting the twin is impossible, because it would add a
38th `[PREDICATE-COMPLETE …]` instance. Worse, the split cannot express the claim at all: five
*distinct* opcodes across three roots is a **cardinality over a union**, and per-root counts do not sum
to it. `design.md` §6's one-token-per-scope rule presumes the total is a sum.

**What the real obligation is.** A `scope=` exists so a re-runner knows what was searched. A prose
scope is harmless when the predicate names its own paths, and dangerous only when it does not — run
from the repository root a pathless `rg` searches the whole repository while the claim reads as
though it were bounded. The offence is the missing bound, not the prose.

**Repair, in two halves.** `_common.py` gained `predicate_is_self_scoping()`, which tests the
predicate's own arguments by **resolution against the tree** rather than by word shape (a shape test
cannot tell a path from a regex containing a slash) and skips the word after `-e` / `--glob` and
friends, so `rg -e software` is not mistaken for a scope. `_cli_predicates` now reports
`population-unscoped` for the unbounded case. V3 fails that case for families 1 and 2 and records the
bounded case as a **census, not a rule**. `map-00 §1.4.1`'s grammar row for families 1 and 2 was
corrected to `<path-glob-or-population>` with a paragraph stating the union-cardinality case, the
authority (§2.14's shared grammar), and what stays forbidden. The single-valuedness rule — a comma or
` and ` in `scope=` or `predicate=` makes the token malformed and rejected without execution — is
untouched; that is the rule with the executability teeth.

**The repaired clause was shown to have teeth** on seven synthetic predicates: pathless `rg -n "x"`,
`rg -e software`, `rg -n "a/b"` and a glob-only `rg -o --glob "*.py"` are all rejected as unscoped;
`software/ fluidics/`, `'research/Data Flow.md'` and `software/fluidics_v2/software/` are accepted.

### 4.3 V9 (a)'s vanished-entry list under-reported by one

**Reported:** 17 vanished baseline entries, where 32 baseline entries less 14 current is 18.

**Why it was wrong.** The vanished test asked `case "$CURRENT" in *"$bpath"*` — a substring match.
`?? .specs/features/fluidics-logging-architecture/tasks.md` is a substring of the still-reported
`?? .specs/features/fluidics-logging-architecture/tasks.md.tmp-check`, so `tasks.md` was silently
treated as still reported. The clause's own predicate — entries **new or changed** — uses exact
comparison and was never affected, but Task 13 and Task 14 must *adjudicate every vanished entry*, so
a list that hides one is a defect in the adjudication data.

**Repair.** Whole-path comparison. The list now reports **18**, `tasks.md` included, and it is
adjudicated in §7.

### 4.4 One check-narrowness left deliberately unrepaired

Rule (i)'s `SCOPE_LINE_RE` requires `**Target scope: <LABEL>.**` — the label terminated immediately.
It therefore does not match `map-01`'s three **compound** scope lines
("`**Target scope: SQUID-SIDE against SF@HEAD.**`" and two others), which are accepted section-level
attributions a divergence artifact needs. Rule (i) is **advisory**: it fails nothing, and the sanctioned
treatment is a recorded verdict, not a rewrite. The three sections are verdicted as false positives in
§6.1 and the narrowness is recorded here as a residual, not repaired, so no advisory predicate was
altered by this task.

---

## 5. Category (c) — recorded verdicts: `checks/lint-adjudications.tsv`

Rules (c) and (k2) are **non-advisory** and are resolved by a recorded adjudication rather than by a
threshold — Task 12 deliberately left the ledger uncreated so that pre-populating it would not be the
harness author adjudicating their own output. It exists now, at
`checks/lint-adjudications.tsv`, format `rule <TAB> artifact <TAB> line <TAB> outcome <TAB> reason`,
with **13 entries: 2 for rule (c) and 11 for rule (k2)**. Each entry's reason is in the file; the
outcome distribution is:

| Rule | `false-positive` | `fixed-population` | `discovered-population` |
|---|---|---|---|
| (c) | 2 | — | — |
| (k2) | 6 | 5 | **0** |

**No hit was `discovered-population`,** so §2.14's mandatory-site table needs no new row and the
36-site / 37-instance totals are untouched by the ledger. That was checked, not assumed: had any hit
been a real claim over a discovered population, it would have required a `design.md` edit this task
may not make, and would have been escalated instead of adjudicated.

Three recurring shapes account for the `false-positive` verdicts, and each is a property of the word
list rather than of the artifacts:

- **the "at all" idiom** — `map-00:719`, `map-02:679`, `map-05:469` all match `\ball\b` inside the
  intensifier "at all", which quantifies nothing;
- **a distributive pronoun** — `map-05:390`'s "…, and the FR-13↔FR-14 join **all** consume them" ranges
  over three consumers named in the same sentence;
- **a quantifier inside read source semantics** — `map-04:165`'s "for **every** whole `dt` already
  elapsed" describes a `while` loop at the cited anchor.

The `fixed-population` verdicts are all one shape, and it is the shape §2.14 itself records for
`map-02 §4.4`: **completeness inherited from an already-qualified sibling site**. `map-05 §3`, `§3.0`,
`§4.1` each quantify over the row set of `§3.1`–`§3.3` or of `§4`, every one of which is a mandatory
site carrying its own token, with the per-row values verified by V7 and V5(3). `map-00 §2.3`'s
surviving hit quantifies over this feature's own check set, which `§1.4`'s token-scope rule fixes.

**`map-00 §2` is not in §2.14's (k2) allowlist although §1, §3 and §4 are**, and its populations are
fixed by authoring in exactly the way those three are. Rather than edit the check's allowlist — which
would be an undocumented widening — the two surviving §2.3 hits are adjudicated per instance in the
ledger. Recorded here because §2.14 says a resolution recorded under the three-outcome rule is as
authoritative as a row in its lists, and because a future author adding prose to `map-00 §2` will hit
this again.

**Ledger entries are keyed to a line number, so an edit above a listed line re-opens the hit.** That
happened once during this task and is worth recording as a working note: a two-line insertion in
`map-00 §1.4.1` moved the two §2.3 hits from 696/717 to 698/719 and V4 went red again until the ledger
was updated. It is the intended behaviour — an adjudication is recorded against a line of text, not
against a file — and the ledger's header says so.

---

## 6. The four advisory rules, adjudicated

`design.md` §6 fixes the count at four: V4 rule (i), V4's numeric-literal heuristic, V9(d)'s
imperative half, and V9(f)'s entropy hit. All four are adjudicated below; none is left open, and an
empty census is stated as empty rather than omitted.

### 6.1 V4 (i) target-scope attribution — 39 sections + 40 prose candidates

Rule (i) reports in two halves. Its **principal target is prose attribution**, and that half found
real defects, which were repaired rather than merely recorded.

**Half one — 39 sections in the five fluidics artifacts with no scope line and unattributed claim
lines.** Verdict per section, all 39 accounted for:

| Verdict | Sections | Reason |
|---|---|---|
| false positive — the section **does** carry an accepted section-level scope line, which the rule's regex does not match because the scope is compound (§4.4) | `map-01 §2.0`, `§2.1`, `§3` (3) | e.g. `map-01:185` is `**Target scope: SQUID-SIDE against SF@HEAD.**` |
| false positive — attribution inherited from the parent `##` section's scope line, which `map-00 §1.2` makes an accepted form and which `map-04`'s preamble states explicitly | `map-04 §1.1`, `§1.2`, `§2.1`, `§5.1`, `§5.2` (5) | `map-04 §1`, `§2`, `§5` each carry `**Target scope: SQUID-SIDE.**` |
| out of the rule's obligation — the NFR-5 non-normative quarantine block carries no claim of this feature | `map-01 §5`, `map-02 §5` (2) | `owner=deferred-fluidics-remediation` |
| false positive — attribution is claim-level throughout (`{TARGET}` token or a `Target` table column), and the units the rule counts as unattributed are qualifier captions, column definitions, method notes, finding identifiers and separators rather than claims | `map-02 §1.1`–`§1.5`, `§2.1`–`§2.4`, `§3.1`, `§3.4`, `§4.1`–`§4.4`; `map-03 §1.1`–`§1.3`, `§1.5`, `§2.1`–`§2.4`; `map-06 §1.1`, `§1.3`, `§2.1`, `§2.2` (27) | measured at paragraph-unit granularity rather than the rule's line granularity |
| **genuine defect, repaired** | `map-02 §3.2`, `map-03 §1.4` (2) | see below |

The line-versus-claim granularity matters and is the second residual worth recording: the rule counts a
*line* with no `{TARGET}` token, so a three-line sentence carrying one token reports its other two
lines as unattributed. Re-measured at paragraph granularity the 39 sections hold 79 unattributed units,
of which the classification above accounts for all but three.

**Half two — 40 prose-attribution candidates. Every one classified; three repaired.**
`map-00 §1.2` is explicit that a claim naming a generation in words is a defect and that "the correct
form of a claim that genuinely holds in both is a single `{BOTH}`, never the words 'either' or 'both'
doing the work". Each candidate was tested for the presence of an **accepted** attribution form —
a `{TARGET}` token in its claim unit, a `Target` table column, a section-level scope line on the
section or an ancestor, or the phrase sitting inside a token's own payload:

| Verdict | Count | Instances |
|---|---|---|
| accepted form present; the phrase restates the attribution rather than performing it | 34 | 17 in `map-01` (§1, §1.2, §1.3, §1.4, §2.0, §4.1, §4.2 — all under a `BOTH` or `SQUID-SIDE` scope line), 13 in `map-02`, 2 in `map-03`, 4 in `map-06`; `map-01:110` and `map-01:237` sit inside an `[EXECUTED …]` / `[INFERENCE]` payload |
| `the pin` in ordinary prose — FR-1.4 bans the phrase as an *attribution*, and permits it in prose; in each of these it denotes the gitlink itself, whose staleness or advancement is the subject | 3 | `map-01:307`, `map-01:434` (quarantine block), and `map-01:31` (also a `Target`-column row) |
| the sentence is *about* the attribution, naming the token value it explains | 1 | `map-02:537` — "`Target` stays `BOTH`; the two gates are the same flag in both trees" |
| **genuine prose attribution — repaired** | 3 | below |

The three repairs, each replacing prose with the sanctioned brace token:

| Site | Was | Now |
|---|---|---|
| `map-01 §2.0` | "identical in both trees (`fv2/…:154` and `sf/…:154`)" | "identical `{BOTH}` (…)" |
| `map-02 §3.2` | "whose `waste_port` is overridden by a hardcoded literal **in one generation**" | "… `{PINNED}`" — the generation `§4.5`'s `Target` column names |
| `map-03 §1.4` | "There is no error taxonomy **in either generation**." | "There is no error taxonomy `{BOTH}`." |

`map-03 §1.4`'s was verbatim one of the examples `map-00 §1.2` names as invisible to every mechanical
rule, and it is the clearest evidence in this task that rule (i) earns its place as an advisory rule
rather than a censused one. The prose-attribution count fell from 43 to 40 as a result.

### 6.2 V4 numeric-literal-without-`[COUNT …]` — 76 claim lines

One repair, then a verdict for every remaining instance. All 76 are assigned to exactly one class and
every instance is named, so none is left unadjudicated.

**Repaired first (so the census is 76 and not 77).** `map-08 §2`'s "a line that genuinely exists in a
17,156-line file" was the one hit whose figure is a countable population with no token, and
`map-04 §2.2` already carried `[COUNT n=17156 predicate=`wc -l software/control/widgets.py`]` for the
same fact. A matching token was added at `map-08:195`; V3 reproduces both and V8(1) now sees the two
assertions agree.

| Class | Verdict | Count | Instances (`artifact:line`) |
|---|---|---|---|
| **N1** structural index — a numeral pointing into this deliverable's own numbering (bullet, row, step, rule, item, task, table, value range, evidence source). A pointer, not a measurement; there is no population for a predicate to count | not a claim; no token owed | 30 | `map-00:6`, `:7`, `:40`, `:182`, `:503`, `:540`, `:581`, `:697`, `:705`, `:719`; `map-01:381`, `:384`, `:424`; `map-03:65`; `map-04:139`, `:169`, `:174`; `map-05:606`; `map-07:65`, `:69`; `map-08:31`, `:37`, `:38`, `:39`, `:40`; `map-09:143`, `:210`, `:436`, `:451`, `:537` |
| **N2** source literal read at the cited anchor — a constant, baud rate, byte offset, timeout, return code, HTTP status, bound, speed code or unit factor quoted from the line the claim anchors | anchored, not counted; the anchor is the evidence and V2 resolves it. A `[COUNT …]` here would count occurrences of a string, which is not what the sentence asserts | 26 | `map-01:230`; `map-02:14`, `:47`, `:131`, `:137`, `:218`, `:220`, `:224`, `:225`, `:302`, `:340`, `:369`, `:399`, `:401`, `:402`, `:410`, `:418`; `map-03:115`, `:175`, `:253`, `:263`, `:405`, `:408`; `map-04:186`, `:267`, `:271` |
| **N3** a figure an adjacent token or an in-place arithmetic derivation already carries, restated in prose that falls outside the check's claim unit | already qualified; the token is present, one unit away | 19 | `map-01:52`, `:53`, `:54`, `:55`, `:333`, `:377`; `map-02:241`, `:245`; `map-03:26`, `:27`, `:199`, `:442`; `map-08:64`, `:65`, `:72`, `:135`, `:136`, `:137`, `:272` |
| **N4** a claim about the *inherited* tree, evidenced by the baseline capture rather than by a re-runnable predicate | evidenced by `tree-baseline.md` §2's verbatim 32-entry capture, and now explicitly marked a capture-time figure by `§2.2`'s new paragraph. Not re-derivable: the tree has since changed (§7) | 1 | `map-00:658` ("31 untracked paths") |

### 6.3 V9 (d) imperative half — census empty

**0 candidate file-edit instructions outside a fence.** Verdict: nothing to adjudicate. The mechanical
half of (d) — the unified-diff signature — is green and non-advisory. Stated as empty rather than
omitted, and FR-21.2 is **not** claimed mechanically proven: the deliverable's non-prescriptiveness
rests on this empty census plus rule (c), whose two surviving hits are adjudicated in the ledger.

### 6.4 V9 (f) entropy hit — census empty

**0 secret-value hits** on `map-07`'s forwarded rows and 0 across the set. `tree-baseline.md` is
exempt by construction — the blob hashes V9(b) requires are 40-character hex, so a hit there would be
the check misfiring on its own instrument. Secret-shaped *names* are not tested, because FR-21.3
requires them as content. Verdict: nothing to adjudicate; no forwarded row carries a value shape.

---

## 7. V9(a)'s vanished entries — the operator-caused exception, adjudicated

V9(a)'s specified predicate — entries **new or changed** — reports `0 entry/entries new or changed,
all under .specs/features/fluidics-logging-architecture/`, over 32 baseline entries. **PASS.** No
out-of-feature delta exists, so nothing here is repaired; what follows is the adjudication `design.md`
§6 requires of the 18 baseline entries `git status` no longer reports, now that the list is complete
(§4.3).

| # | Entries | Cause | Adjudication |
|---|---|---|---|
| 11 | the eight root `.md` notes, `MICROSCOPE_COMMANDS.md`, `autofocus_qc.puml`, `in_situ_imaging.puml` | the operator moved them into `research/`, and `.gitignore:25` now ignores `research/` | **operator-caused.** Recorded at `tree-baseline.md` §7, which the operator confirmed. This feature wrote nothing outside its own directory |
| 1 | `.claude/settings.json` | `.gitignore:24` now ignores `.claude/` — the same operator `.gitignore` edit | **operator-caused.** The entry's status code is unchanged (` M .gitignore`), so V9(a)'s own predicate cannot see the edit; it is recorded here |
| 6 | this feature's `design.md`, `requirements.md`, `scope.md`, `tasks.md`, `input-data/README.md`, `spec-memory/README.md` | committed to the feature branch by the two commits of §3.1 | **not a violation.** Every path is under `.specs/features/fluidics-logging-architecture/`, which is what V9(a) permits; the same two commits are the drift `map-00 §2.1` re-derives |

**The baseline was not re-captured**, and `design.md` §6's prohibition on absorbing a delta that way
was not approached. V9(b) independently re-derived all six recorded blob hashes with
`git hash-object` (never `-w`) and found them **identical**, the three root notes resolving under
`research/<name>`: the bytes are the recorded bytes and only the path moved. A mismatch would have
been a genuine content change and a real finding; there was none.

V2 reports `relocated-paths [n=0]` — the nine citations in `map-00` and `map-04` that predated the
move had already been re-pointed to `research/`, so no anchor now depends on the relocation.

---

## 8. Outcomes that are neither passes nor advisory rules

Three `MANUAL` outcomes are Task 14's, by construction, and none is treated as a pass here:

| Outcome | What is outstanding |
|---|---|
| V5 (2b) loss-source-population | `recon-fluidics-v2.md` §9's highest cited bullet is 9 while the section holds 18 top-level items in two list shapes (14 `-`, 4 `N.`). Task 14 reads §9 or `map-06 §2.1` states the numbering convention. The **density** half (2a) is non-advisory and green |
| V5 (7b) sink-name set difference | FR-17's source side is recon prose. The seven source sections are all cited (7a, green); the set difference is the Task 14 read pass |
| V8 (5) same-claim-same-anchor | 6 `(predicate, scope)` groups asserted more than once, 4 across artifacts, all agreeing (V8(1)); the semantic family is the adversarial read pass |

---

## 9. Checks I judge still unsound, or sound only with a stated limitation

Recorded so Task 14 transcribes them rather than rediscovering them.

1. **Rule (i)'s scope-line regex** does not match a compound section scope line, inflating its census by
   three `map-01` sections (§4.4). Advisory, so it fails nothing; deliberately not repaired.
2. **Rule (i) counts lines where the obligation is over claims** (§6.1). Advisory; the paragraph-level
   re-measurement is recorded above so the adjudication rests on the right unit.
3. **Rule (k2) does not skip the NFR-5 quarantine block**, unlike rule (c), so non-normative text
   generates hits — `map-02:679` is one. Resolved by ledger rather than by narrowing (k2), since the
   hit was independently a false positive.
4. **V9(c4)** reads its authorised remote set from `scope.md`, which yields one address while the set
   names two, so the clause reports a census and defers to (c3b), whose predicate is the act. Carried
   forward from Task 12 unchanged; the substantive obligation is discharged by the unknowns rows.
5. **V2's stated limitation** stands: it proves the cited line exists, not that it says what is
   claimed. That is V10's sampled read pass, at *k*=124 over 1,245 anchored claim lines.
6. **V6's bare-`§` census** (557 references, 0 resolving neither way) is a census, not a rule: a
   mistyped self-reference is caught by the read pass, not mechanically.
7. **The revision guard binds the deliverable to a HEAD SHA** (§3.1). Any further commit re-blocks V2
   and V3 until `map-00 §2.1` is re-derived. Task 15.7's final re-run must therefore run after the last
   commit, not before it.

---

## 10. Verbatim clean re-run

Nine checks, run from `/tmp` after the last repair. Summary and exit line of each, verbatim:

```
v1_structure.py    Summary: PASS=12 EXIT 0
v2_anchors.py      Summary: PASS=8 EXIT 0
v3_predicates.sh   Summary: PASS=338 FAIL=0 SKIPPED(enum: form, routed to V5)=5 SCOPE-GRAMMAR=0 POPULATION-SCOPE=5 EXIT 0
v4_lint.py         Summary: ADVISORY=3, PASS=13 EXIT 0
v5_registers.py    Summary: MANUAL=2, PASS=12 EXIT 0
v6_refs.py         Summary: PASS=8 EXIT 0
v7_tables.py       Summary: PASS=54 EXIT 0
v8_facts.py        Summary: MANUAL=1, PASS=4 EXIT 0
v9_boundary.sh     Summary: PASS=11 FAIL=0 ADVISORY=2 EXIT 0
```

The rule lines that carried a failure or a block on the first run, verbatim on the final run:

```
PASS     revision-guard: parent HEAD, submodule pin, submodule checkout and fluidics/ tip all match map-00 §2.1
PASS     scope-grammar: every [ABSENT …]/[COUNT …] scope= is a path, a glob, or a population its own predicate bounds
PASS     map-02-fluidics-device-layer.md:457 [COUNT] n=5 reproduced (single integer on stdout; 1 output line(s)) -- rg -o --no-filename --no-line-number "CMD_SET\.[A-Z_0-9]+" --glob '*.py' --glob '!**/tests/**' --glob '!**/control/controller.py' software/fluidics_v2/software/ fluidics/software/ software/control/fluidics.py | sort -u | wc -l
PASS     (c) remediation-vocabulary-quarantined [n=8]: 8 occurrence(s): 3 quoted/negated mention(s), 2 recorded in lint-adjudications.tsv, the rest inside a NON-NORMATIVE block or a quoted sibling requirement
PASS     (k1) mandatory-site-coverage [n=37]: 36/36 sites carry a well-formed token; 37/37 instances
PASS     (k1) no-stray-token [n=0]: every well-formed [PREDICATE-COMPLETE …] instance sits at a listed site
PASS     (k2) no-unqualified-completeness-word [n=0]: no unadjudicated completeness word in claim position (11 previously adjudicated in lint-adjudications.tsv)
PASS     (a) no out-of-feature delta: 32 baseline entries, 0 entry/entries new or changed, all under .specs/features/fluidics-logging-architecture/
PASS     (b) 6 recorded blob hash(es) re-derived with `git hash-object` (never -w) and identical
```

The three advisory lines that remain, verbatim, each adjudicated in §6:

```
ADVISORY (i) target-attribution [n=39]: 39 section(s) in the five fluidics artifacts lack a scope line and carry unattributed claim lines -- human adjudication
ADVISORY (i) prose-attribution [n=40]: 40 candidate prose attribution(s) -- rule (i)'s principal target, invisible to every other mechanical rule
ADVISORY numeric-literal-heuristic [n=76]: 76 claim line(s) carry a bare numeral >= 2 with no [COUNT …] in the claim unit -- human adjudication
ADVISORY (d) imperative half: 0 candidate file-edit instruction(s) outside a fence. Imperative mood over a file path is a judgement no regex settles, so the report records the adjudication rather than claiming FR-21.2 is mechanically proven
ADVISORY (f) secret VALUES: 0 hit(s) on map-07 forwarded rows, 0 across the set (tree-baseline.md is exempt and out of this glob by construction -- its 40-character hex blob hashes are secret-shaped by design). 0 secret-shaped NAME(s) such as an environment-variable identifier are required content under FR-21.3 and are not tested. Entropy heuristics false-positive, so a hit is adjudicated and recorded, never auto-failed and never silently dropped
```

---

## 11. Files this task changed

| File | Change |
|---|---|
| `spec-memory/map-00-index.md` | §2.1 revision re-derived with its adjudication and an `[EXECUTED …]` token; §2.2 inherited-state paragraph; §1.4.1 families-1/2 `scope=` grammar plus the union-cardinality paragraph |
| `spec-memory/map-01-divergence.md` | §4.2 prescriptive clause rewritten; §2.0 `{BOTH}` attribution |
| `spec-memory/map-02-fluidics-device-layer.md` | §3.4 `n=5` reduce stage plus a `[COUNT n=19 …]`; §3.2 `{PINNED}` attribution |
| `spec-memory/map-03-fluidics-orchestration.md` | §1.4 `{BOTH}` attribution |
| `spec-memory/map-05-system-logging.md` | §4.1 "the two tokens" → "the single token" |
| `spec-memory/map-08-evidence-registers.md` | §2 `[COUNT n=17156 …]` for the file-length figure |
| `spec-memory/checks/_common.py` | `predicate_is_self_scoping()`; `population-unscoped` disposition; `shlex` import |
| `spec-memory/checks/v3_predicates.sh` | scope-grammar clause tests the missing bound, not the prose; population census |
| `spec-memory/checks/v4_lint.py` | (k2) treats a §2.14 mandatory site's own resolved token as the qualifier |
| `spec-memory/checks/v9_boundary.sh` | vanished-entry list uses whole-path comparison |
| `spec-memory/checks/lint-adjudications.tsv` | created — 13 recorded adjudications |
| `spec-memory/checks/selfcheck-task-13.md` | this file |

`map-04`, `map-06`, `map-07`, `map-09`, `table-spec.json`, `tree-baseline.md` and all seven other
check scripts are unchanged. No file outside
`.specs/features/fluidics-logging-architecture/spec-memory/` was written, and no hardware, simulator,
in-process run or network access was used.
