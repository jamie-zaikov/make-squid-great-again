# Carry-forward items — findings that belong to a later task

Non-functional working note, maintained by the main session during autonomous execution.
Each item was found by a validator or reviewer of one task but must be **acted on by a different
task**, so it is recorded here rather than left in a self-check the later task will not read.

Every item states: where it was found, which task owns the fix, and what "done" looks like.

---

## CF-1 — `map-00-index.md:528` cites the wrong section

**Found by:** Task 2 validator (non-blocking note 1).
**Owner:** whoever next edits `map-00`, i.e. **Task 11** (which completes `map-00` §0/§3/§4).

`map-00-index.md:528` reads "`map-01 §1.3` states the correction and its consequence". The O8
submodule-URL correction is at **`map-01 §1.4`**; `§1.3` is the scoping state change (FR-2.2).

It resolves to a real section, so V6's reference-resolution check **will not catch it** — a
citation that resolves but points at the wrong content is exactly the class V2's stated limitation
concedes it cannot detect. Fix the section number when `map-00` is next opened.

**Done when:** `map-00-index.md:528` cites `map-01 §1.4`.

---

## CF-2 — a misattributed evidence-base claim is heading for the wrong register

**Found by:** Task 2 validator (non-blocking note 2).
**Owner:** **Task 7** (`map-08` errata register) and **Task 9** (`map-07` findings register).

`map-01-divergence.md:229` records, as a `[FINDING: …]` slug, that the evidence base
misattributes the first failure mode of incompatibility point (a) — the underlying error is at
`recon-fluidics-v2.md:690`.

**That is an erratum, not a finding.** NFR-10.1 routes "the evidence base establishes a claim
wrongly" to the **errata register** (`map-08 §2`, `Kind = wrong`), not to the defects register.
Task 2 did not cite NFR-10.1 and had no mechanism to open an erratum from a Wave 1 artifact, so
emitting a slug was the only available action and is **not a Task 2 defect**.

Note Task 2 handled the comparable case correctly: the `§1` tree-size conflict got both a
`[FINDING:]` and an `[UNKNOWN:]` per sub-task 2.5.

**Done when:** Task 9's allocation pass recognises this slug as errata-bound and routes it to
`map-08 §2` as an `FLA-E-###` with `Kind = wrong` and its correcting anchor, rather than minting an
`FLA-F-###` for it in `map-07`. If both are warranted — an erratum for the source error plus a
finding for a consequence in the code — say so explicitly and cross-reference them.

---

## CF-3 — `map-01 §1` carries no explicit target-scope line

**Found by:** Task 2 validator (check 4). **Adjudicated acceptable**, recorded for the trail.
**Owner:** optional; **Task 2** if revisited, else note it in Task 14's advisory adjudications.

Nine of ten `map-01` sections carry a `**Target scope:**` line; `## 1.` does not. Its table
attributes by per-target value column and its prose names each tree in words, so no claim is
ambiguous — and V4 rule (i) is **advisory, human-adjudicated** by design (`design.md` rule (i)).

It is the file's single V4(i) hit, and `selfcheck-task-02.md`'s deviation list does not record it.
A one-line `**Target scope: BOTH.**` under `## 1.` would close it at no cost.

**Done when:** either the line is added, or Task 14's report records the adjudication explicitly so
the hit is not rediscovered as an unexplained lint failure.

---

## CF-4 — eight per-module print figures carry no `[COUNT …]` token

**Found by:** Task 2 validator (non-blocking note 3). **Values independently re-derived as correct.**
**Owner:** **Task 14** (advisory adjudication) or **Task 2** if revisited.

`map-01-divergence.md:314` states eight per-module `print()` figures (3→5, 1→4, 6, 2, 3, 1, 1, 1)
without `[COUNT …]` tokens, and they are not listed in `selfcheck-task-02.md` §I's "deliberately no
token" set. The validator re-derived all eight and they are accurate.

This is an **adjudication-trail gap**, not a wrong number: V4's numeric-literal heuristic is
advisory, so the hit needs a recorded verdict rather than a fix.

**Done when:** the figures are either tokenised or listed in the deliberately-untokenised set, or
Task 14 records the adjudication.

---

## CF-5 — `scope.md` O8 branch count: FIXED

**Found by:** Task 2 validator (non-blocking note 4). **Owner:** main session (`scope.md` is mine).

O8 said Cephla-Lab carries "four additional branches" and then named three. The `git ls-remote`
result supports **three** (`flow-cell-temperature-controller`, `tec-output-enable`,
`tec-output-use-tcsw`); the five shared heads include `main`.

**Corrected in `scope.md` O8.** `map-01:173-175`'s UNKNOWN names exactly the three and avoids
repeating the count, which was the right call and needs no change.

**Status: done.** Recorded so the erratum trail shows the evidence-base slip was in `scope.md`,
not in a recon report — and therefore is *not* an `FLA-E-###`, since the errata `Report` vocabulary
covers only the three recon reports. A `scope.md` defect is reported to the scope owner, per §4.3.

---

## CF-6 — the grammar never says a claim may carry more than one token, and a reviewer mis-flagged correct work because of it

**Found by:** main session, while adjudicating Task 2's code review.
**Owner:** **Task 11** (next edit to `map-00`). **Also affects every reviewer of Tasks 3–10 — see the workaround.**

Task 2's reviewer reported `map-01-divergence.md:315` as a malformed compound token. It is **not**:
it is **two complete, well-formed `[COUNT …]` tokens** joined by the word "and", each with its own
singular `scope=` — one per generation. That is the correct construction, and it is the very pattern
the same review asked the executor to adopt at `:83`, `:91` and `:373`, where the tokens genuinely
*are* compound (`scope=`fv2/` and `sf/``).

**Root cause: the general rule is unstated.** Searching `map-00 §1.4` and `design.md` for any
statement about multiple or adjacent tokens returns only the one *specific* case — `map-04 §5.1`
carries two tokens (`map-00:266`, `design.md:406`). Nothing says the general thing: **a claim that
compares two targets carries one well-formed token per target, and adjacent tokens on a single line
are correct rather than compound.**

This will recur constantly. Every per-generation comparison in `map-02`, `map-03` and `map-05`
naturally wants one token per tree on one table row, so each artifact and each of its reviewers will
relitigate the same point.

**Workaround while `map-00` is unchanged:** every review brief for Tasks 3–10 pre-declares that
adjacent well-formed tokens are valid and only a *single token with a compound field value* is
malformed. The main session is doing this.

**Done when:** `map-00 §1.4` states the general rule — one token per target, adjacent tokens
permitted, a compound field value inside one token forbidden — with `map-04 §5.1` cited as the
instance the design already names. Task 1 is deliberately **not** reopened for this: it would cost a
full validate-plus-review cycle on a complete task, and Task 11 edits `map-00` anyway.

---

## CF-7 — a comma-separated `scope=` silently measures half its declared scope

**Found by:** Task 3's author (as a grammar question); **escalated to blocking by the main session**
after testing it. **Affected:** `map-02` (37 tokens), `map-04` (4), `map-08` (2). All being repaired.
**Owner:** **Task 11** for the `map-00` fix; **Task 12** for the check.

`map-00 §1.4.1` gives the grammar as `scope=<path-or-glob>` — singular — but says nothing about why.
Three independent authors wrote comma-separated path lists. Tested against the tree:

```
rg -c 'print\(' software/fluidics_v2/software/, fluidics/software/
  rg: software/fluidics_v2/software/,: No such file or directory (os error 2)
  fluidics/software/gui.py:4          <- then silently searches only the SECOND path
```

`rg` errors on the comma-suffixed path, **continues**, and returns a plausible non-empty result
covering **one** of the declared scopes. Exit status is non-zero; output is not empty. So V3 re-runs
the predicate, gets output, compares, and passes — having never examined the skipped tree. For an
`[ABSENT …]` predicate it is worse: zero matches is reported without the skipped scope being searched.

**CORRECTION, and it matters for how this item is cited.** The main session initially inferred that
Task 3's own verification must therefore have been vacuous — "27/27 absence predicates return zero
matches" measured over half the declared scope. **That inference was wrong**, and Task 3's author
refuted it with evidence. Its verification harness normalised the scope before running:
`scope.split(',')` → `.strip()` → `shlex.quote()` per element, so **no comma ever reached `rg`**. The
constructed command for a real token contains zero commas, and it added a **positive control** —
`Disc pump initiated.` exists only in the PINNED tree, the other spelling `initialized` — which is
found through that same argument vector, proving the PINNED root was genuinely searched rather than
merely declared.

So the recorded figures were **correct**; the tokens were nevertheless **defective**. As its author
put it: a token that only works because the harness happens to normalise it is a defect regardless of
whether it produced a wrong answer. The repair is justified on that ground alone and does not need
the vacuity claim. **Do not cite this item as "Task 3's verification was vacuous."**

This is the same class as V9(a) (absolute state vs delta) and V9(c) (mentions vs acts): a predicate
that does not match its obligation and returns a plausible answer. It is the third independent
instance inside this feature.

**Done when:** (a) `map-00 §1.4` states that `scope=` is singular **and why** — a multi-valued field
does not execute as one path and silently narrows the search; a claim over two scopes carries two
adjacent tokens (see CF-6); and (b) **Task 12's V3 script rejects a `scope=` containing a comma or
`" and "` as malformed rather than executing it**. A grammar rule nobody can violate accidentally is
better than a rule three authors violated independently.

---

## CF-8 — prose attribution evades every mechanical check

**Found by:** Task 3's author — the most valuable single finding of Wave 1.
**Owner:** every author and reviewer; **Task 11** to state it in `map-00`; **Task 12** for a lint.

A claim can attribute a generation **in prose** instead of with a brace token: "one generation sleeps
uninterruptibly … while the other waits on a `threading.Event`", or "in either generation".

This passes **both** existing guards. FR-1.4's banned-synonym list finds no forbidden literal, and a
brace-token grep finds nothing missing — the sentence simply has no token to count. Only reading
catches it.

Task 3 found 7 genuine label defects in `map-02` this way, two of them prose attribution, and marked
its own verdict **FAIL** rather than assert a false PASS. A candidate sweep for the obvious phrases
finds 12 further candidates in `map-02` and 2 in `map-03` — candidates, not confirmed defects, since
a paragraph under a section-level `**Target scope:**` line is legitimately unlabelled.

**Done when:** (a) `map-00 §1.4` names prose attribution as a defect with examples; and (b) Task 12
adds an **advisory** V4 rule flagging generation-comparison phrasing without an adjacent brace token
— advisory because "attributes in prose" is a judgement no regex settles, exactly as V9(d)'s
imperative half is.

---

## CF-9 — `design.md` §2.14's `map-02` partition is incomplete by three sections

**Found by:** Task 3's author. **Owner:** design (`design.md` §2.14).

§2.14 claims to complete `map-02`'s partition "so that every one of its sections is in exactly one of
the two lists", naming sixteen. But FR-5's six subjects do not fit `§1.3`–`§1.5` — framing/encoding
and link parameters need `§1.1`, interaction model and command layout need `§1.2` — and FR-7's four
subsystems make the firmware closed-loop controllers a subject needing `§3.3`.

Task 3 created the three sections and adjudicated their completeness words through §2.14's **own
first recorded outcome — "the word is not in claim position"** — with a word-by-word audit in its
self-check, replacing risky phrasings with enumerated anchored statements rather than deleting words.
That is the E1 adjudication path being used correctly, by an author, unprompted.

**Done when:** the design owner decides whether §2.14 gains the three rows, or whether the
adjudication stands as recorded. **Tasks 4 and 6 have been told to do the same if their artifact
needs a subsection §2.14 does not name.**

---

## CF-10 — two smaller conventions gaps

**Found by:** Task 3's author. **Owner:** **Task 11** (`map-00`).

1. **The `predicate=` whitelist has no `sort`/`uniq`** (`map-00 §1.4.4` admits `rg`, `grep`,
   `git grep`, `git ls-files`, `fd`, `ls`, `wc`), so a **distinct-set** count cannot reduce to a
   single number by one command. The honest form is an **enumerating** predicate whose output the
   reader reduces, with the reduction shown in the self-check. Task 3 and Task 7 both did this. Worth
   one line in the conventions so the next author does not invent a summed figure no predicate
   reproduces.
2. **`map-00 §1.6`'s `###` quarantine heading collides with §1.8's provenance rule.** §1.6 puts the
   block at `###` and last in the artifact; §1.8 requires each `##` section to end with a
   `_Provenance:` line. A `###` block after that line is textually inside that `##` section. Task 3
   numbered it `### 5.` — a number that cannot read as a child of `§4`, whose children are `4.1`–`4.5`
   — and placed `§4`'s provenance line immediately before it. Reviewers should apply one reading
   consistently across all ten artifacts.
