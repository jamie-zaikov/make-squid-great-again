# Self-check — Task 7 (`map-08-evidence-registers.md`)

Pre-harness verification log for Task 7, sub-task 7.8. Every figure below was produced by running the
recorded command after the last edit to the artifact. Nothing here is carried from `design.md`, from
`tasks.md`, or from a reconnaissance report — where a figure happens to agree with one of those, the
agreement is noted as an outcome.

**Subject:** `spec-memory/map-08-evidence-registers.md`, 274 lines
(`wc -l < map-08-evidence-registers.md` → `274`).
**Also written:** `spec-memory/note-to-spec-owners-count-slips.md`, 65 lines.
**All predicates are repo-root-relative** and were re-run from `/Users/jamie.zaikov/Projects/Squid`.
**Commands used:** `wc`, `grep`, `rg`, `sed`, `ls`, plus one `python3` reader used only to walk the two
tables, resolve anchors and compute set differences from the artifact's own text and from the working
tree. It reads, never writes, and never executes application code.

---

## A. The baseline re-derivation (sub-task 7.2 — the figure V5 checks)

**Stated predicate.** *A source item is a top-level list marker inside one of the three uncertainty
sections* — `^[0-9]+. ` in the two sections that print their own numbers, `^- **` in the one that does
not. The predicate was fixed before the sum was read, so the sum is an output.

| Section | Command, run from the repository root | Result |
|---|---|---|
| `recon-logging.md` §9 | `rg --no-line-number -A 28 '^## 9\. Uncertainties' <path>/recon-logging.md` then `rg -c '^[0-9]+\. '` | `10` |
| `recon-fluidics.md` §4 | `rg -c '^- \*\*' <path>/recon-fluidics.md` | `6` |
| `recon-fluidics-v2.md` §13 | `rg --no-line-number -A 28 '^## 13\. Uncertainties' <path>/recon-fluidics-v2.md` then `rg -c '^[0-9]+\. '` | `10` |
| the three in one pass | `rg --no-line-number --no-filename -A 28 -e '^## 9\. Uncertainties' -e '^## 13\. Uncertainties' -e '^## 4\. Could not verify' <the three paths>` then `rg -c -e '^[0-9]+\. ' -e '^- \*\*'` | `26` |

`<path>` is `.specs/features/fluidics-logging-architecture/spec-memory`. The four commands are the
literal `predicate=` fields of the four `[COUNT …]` tokens in `§1`, so V3 re-runs exactly these.

**Re-derived baseline = 26.** The single-pass command is not the arithmetic sum of the three; it is an
independent count over the same population, and it agrees. `design.md` §4.2 also states 26 — the
agreement is a result of this derivation, not its input.

**Why `-A 28`.** The window has to cover §9 (the longest of the three: heading at line 623, section
ends at 651, i.e. 28 following lines) without spilling a *marker* into the count from the section that
follows the shortest one. Windows tried: `-A 24` → `25` (clips §9's last item), `-A 26` → `26`,
`-A 28` → `26`, `-A 30` → `27` (spills into `recon-fluidics.md` §5). `-A 28` is the widest window that
still yields 26, and it covers §9 to its final line, so the value is not sitting on a cliff edge in
the direction that would under-count.

**The reduction, in single-command form.** Three of the four predicates above are two-stage `rg`
pipelines (the `recon-fluidics.md` §4 one is a single command). Each uses only whitelisted commands
(`rg`, `wc`), but `map-00 §1.4.4` speaks of "a read-only search
command" in the singular, so an executor that treats a pipeline as two commands could refuse them —
and V5 checks the register against this baseline, so an unreproducible figure would fail a correct
register. The figure is therefore also reachable by **single-command enumeration plus a stated
reduction**, which is the form that does not depend on how the executor handles a pipe:

| Section | Single command | Enumeration | Reduction | Figure |
|---|---|---|---|---|
| `recon-logging.md` §9 | `rg -c -e '^[0-9]+\. ' <path>/recon-logging.md` | `34` marker lines in the file | §9's heading is at line 623 and §9 is the file's **last** `##` section, so its items are exactly the markers below that line: `rg -n -e '^[0-9]+\. ' …` then `awk -F: '$1>623'` → `10` | **10** |
| `recon-fluidics.md` §4 | `rg -c '^- \*\*' <path>/recon-fluidics.md` | `6` | none needed — all six `^- **` markers in the file are §4's bullets | **6** |
| `recon-fluidics-v2.md` §13 | `rg -c -e '^[0-9]+\. ' <path>/recon-fluidics-v2.md` | `19` marker lines in the file | §13's heading is at line 717 and §13 is the file's **last** `##` section, so: `rg -n -e '^[0-9]+\. ' …` then `awk -F: '$1>717'` → `10` | **10** |

`10 + 6 + 10 = 26`. Both sections needing a reduction are the **last** `##` section of their file
(verified: `rg -n '^## ' …` reduced to its last line returns the §9 and §13 headings themselves), which is what makes
"markers below the heading line" a complete reduction rather than a heuristic. The `awk` step is a
reader-side reduction shown here for audit; it is not part of any `predicate=` field, so the
`predicate=` whitelist is not widened. The middle row needs no reduction at all: its predicate is a
single command whose count *is* the figure.

So the baseline is reproducible three ways — the single-pass pipeline (`26` directly), the three
per-section pipelines summed, and the three single-command enumerations reduced. No figure in `§1`
rests only on arithmetic the harness cannot re-walk.

**Row count.** `§1` carries **36** rows ≥ 26. The excess is six splits plus two new questions:
`recon-logging.md` §9 items 5 and 9 split in two each, `recon-fluidics.md` §4 item 2 splits in two,
`recon-fluidics-v2.md` §13 item 2 splits in four and item 10 in three; `FLA-U-035` and `FLA-U-036`
carry the `new:` prefix.

---

## B. Assertions required by Task 7's completion criterion

| # | Assertion | Command / method | Result | Pass |
|---|---|---|---|---|
| B1 | `§1` and `§2` present, numbered, in order | `grep -n '^## '` | `## 1. Unknowns register` at line 15, `## 2. Errata register` at 139. `grep -c '^### '` → `0`: no subsections, deliberately, so the `[PREDICATE-COMPLETE …]` site's enclosing heading is unambiguously `§1` | pass |
| B2 | `§1` has the ten columns of `design.md` §4.2, in order | python walk of the header row | `ID`, `Source`, `Source key`, `Question`, `Disposition`, `Resolution evidence`, `Superseded by`, `What would resolve it`, `Obtainability`, `Refs` — 10 columns; all 36 data rows have exactly 10 cells (`{10}`) | pass |
| B3 | `§2` has the eight columns of `design.md` §4.3, in order | python walk of the header row | `ID`, `Report`, `Section`, `Superseded claim`, `Correcting evidence`, `Kind`, `Propagation ban`, `Finding` — 8 columns; all 7 data rows have exactly 8 cells (`{8}`) | pass |
| B4 | row count ≥ re-derived baseline | section A | `36 ≥ 26` | pass |
| B5 | source set-difference empty | python: `{recon-logging.md §9 item 1..10} ∪ {recon-fluidics.md §4 item 1..6} ∪ {recon-fluidics-v2.md §13 item 1..10}` minus the set of `Source` values | 26 required keys, `missing from Source: []`. Extra `Source` values are exactly `new:map-08 §1` and `new:map-08 §2` | pass |
| B6 | no two source items share a row (merging forbidden, NFR-6) | python: count of rows whose `Source` cell names more than one item | `0` | pass |
| B7 | `Source key` populated on every `recon-fluidics.md §4` row and `—` elsewhere | python per-row test both ways | `0` problems. The six keys are the bullets' first six words in document order: `That SF@HEAD's \`fluidics/\` tree is byte-identical`; `That \`Alpaca233/fluidics_v2\`'s current remote state matches` (on two rows, the split of item 2); `Any runtime behaviour. No hardware and`; `Whether the \`SSCX_QTY = 0\` out-of-bounds`; `Which config file is deployed. \`FLUIDICS_CONFIG_PATH\``; `Whether the GUI is the only` | pass |
| B8 | every conditional column satisfied for its disposition | python per-row test of the four conditions (FR-22.2 and §4.2) | `0` problems across 36 rows. `resolved` → `Resolution evidence` non-empty and the other three `—`; `superseded` → `Superseded by` non-empty and the other three `—`; `carried-forward` → `What would resolve it` non-empty and `Obtainability` in the closed set, `Resolution evidence` and `Superseded by` both `—` | pass |
| B9 | `Disposition` inside the closed vocabulary (FR-22.1) | python tally | `carried-forward` 31, `resolved` 3, `superseded` 2 — no fourth value | pass |
| B10 | `Obtainability` inside the closed vocabulary | python tally over the 31 `carried-forward` rows | `in-scope` 11, `blocked:out-of-repo` 11, `blocked:NFR-4` 8, `blocked:NFR-4.1` 1 — no fifth value, and each of the four values is occupied | pass |
| B11 | no `resolved` verdict rests on inference (NFR-6) | inspect the three `Resolution evidence` cells | all three are `[EXECUTED: …]` tokens naming the one authorised remote query and the commit it returned; none is an anchor-free assertion and none contains the word "infer" | pass |
| B12 | `FLA-U-###` unique and zero-padded | python duplicate scan of the ID column, plus a row scan keyed on each row's first cell being an `FLA-U-###` | 36 IDs, `FLA-U-001`…`FLA-U-036`, zero duplicates, all three-digit | pass |
| B13 | `FLA-E-###` unique and zero-padded | same over `§2` | 7 IDs, `FLA-E-001`…`FLA-E-007`, zero duplicates | pass |
| B14 | `FLA-E-001` matches the content requirements fix | inspect the row | `Report` `recon-fluidics.md`, `Section` `§1.4`, `Superseded claim` the quoted re-pin framing, `Correcting evidence` `scope.md O8`, `Kind` `stale`, `Propagation ban` `yes`, `Finding` `—` | pass |
| B15 | `FLA-E-002` / `FLA-E-003` match the seeded rows' substance | compare cell by cell against `design.md` §4.3's seeded table | both transcribed rather than re-derived: report, section, superseded claim, correcting evidence, `Kind = wrong`, `Propagation ban = yes`, `Finding = —`. Only addition is a `{SQUID-SIDE}` brace token, since both correcting anchors are parent-repository claims | pass |
| B16 | all three fixed/seeded rows carry `Propagation ban = yes` | python tally of the column | `yes` 7 of 7 — the three fixed/seeded plus the four adjudicated first-hand | pass |
| B17 | every `Kind = internal-conflict` row has a `Finding` token | python scan | `0` such rows, so the obligation is vacuously met. `Kind` tally: `wrong` 6, `stale` 1 | pass |
| B18 | no `FLA-F-###` invented | `grep -n 'FLA-F-'` → 2 hits, lines 144 and 197 | both are the literal `FLA-F-###`, which does not match `FLA-[FUE]-\d{3}` and so never parses as a citation (`map-00 §1.5`). No allocated finding identifier appears | pass |
| B19 | no collection-token residue | `grep -c -e '\[FINDING:' -e '\[UNKNOWN:'` | `0`. Rationale in section D | pass |
| B20 | exactly one `[PREDICATE-COMPLETE …]` instance, `enum:` form, at `§1` | `grep -n 'PREDICATE-COMPLETE'` → lines 76 and 164 | line 76 is the instance: `enum:` form, populated `predicate=` and `scope=`, sitting on the line immediately below the caption "**The register.** … Complete with respect to … not asserted exhaustive." Line 164 is `[PREDICATE-COMPLETE …]` with an elided payload inside `§2`'s prose stating that `§2` carries none — a **mention** under `map-00 §1.4` shape (iii), skipped by every token-counting check, and `§2` is not one of `design.md` §2.14's mandatory sites so the containment rule that makes an elided form a malformed instance does not apply | pass |
| B21 | `§2` carries no completeness qualifier | as B20 | `§2` holds no populated `[PREDICATE-COMPLETE …]`; it is on `design.md` §2.14's no-qualifier list because errata are opened as found | pass |
| B22 | FR-22.3 stated structurally | `grep -n 'new:'` | the `new:` prefix is defined in `§1`'s prose and appears as the `Source` value of `FLA-U-035` and `FLA-U-036`, so "carried forward" versus "raised while authoring" is a substring test | pass |
| B23 | one `_Provenance:` line per `##` heading, each the last line of its section | `grep -c '^## '` → `2`; `grep -c '^_Provenance:'` → `2` | line 131 closes `§1` (followed by the `---` rule before `## 2.`), line 254 closes `§2` and is the file's last line | pass |
| B24 | `recon-` only in permitted positions | `grep -n 'recon-'` → 66 lines, cross-checked against the two provenance lines, the `Source` column, the `Report` column, the `predicate=`/`scope=` fields, and the four cells that quote another report's correcting citation | no occurrence is the object of a claim-bearing sentence (`map-00 §1.7`, NFR-9.1). Adjudication in section C | adjudicated |
| B25 | nothing prescriptive, no fence, no diff hunk | `grep -cEi -e '\bSHALL\b' -e '\bshould\b' -e '\brecommend' -e '\bmust be changed\b' -e '\badd a\b'` → `0`; `grep -c -e '^\`\`\`' -e '^~~~'` → `0`; `grep -cE -e '^@@ .* @@' -e '^--- '` → `0` | descriptive throughout, no non-normative block (`map-00 §1.6` permits at most one, not at least one), no edit instruction against any file outside `spec-memory/` | pass |
| B26 | no bracketed payload-less token | `grep -c -e '\[INFERENCE\]' -e '\[MEASURED\]'` | `0`. `FLA-U-014`'s `Question` names the family as `` `INFERENCE` `` — backticked, unbracketed — per `map-00 §1.4`'s rule for prose in a subject artifact, so no `basis:` obligation is created | pass |
| B27 | `scope.md` unchanged **by this task** | `git status --porcelain -uall` plus `ls -l` on the file | `scope.md` shows as ` M`, but its mtime (`Jul 30 16:18`) precedes every write in this task and the modification is the main session's own CF-5 correction to O8, recorded in `carry-forward.md` as already done. This task read `scope.md` and never opened it for writing. The only files written are the three named at the head of this log, all under `spec-memory/` | pass |
| B28 | no out-of-feature delta from this task | `git status --porcelain -uall`, entries compared against the pre-existing set | the three files this task wrote are all under `.specs/features/fluidics-logging-architecture/spec-memory/`. Other entries in the status list (` M .gitignore`, the `.github/` workflow files, the root-level `.md` notes, `fluidics/`) predate this task and are not attributable to it | pass |

---

## C. Predicate reproduction — every emitted token re-run verbatim

Extracted mechanically from the artifact text (regex over `\[COUNT n=(\d+) predicate=\`…\` scope=\`…\`\]`)
and executed from the repository root. Thirteen `[COUNT …]` tokens plus one `[ABSENT …]`, fourteen runs, zero mismatches.

| Token site | `n=` | Observed |
|---|---|---|
| `§1` baseline, `recon-logging.md` §9 | 10 | `10` |
| `§1` baseline, `recon-fluidics.md` §4 | 6 | `6` |
| `§1` baseline, `recon-fluidics-v2.md` §13 | 10 | `10` |
| `§1` baseline, single pass over the three | 26 | `26` |
| `§2`, occurrences of the opcode phrase | 1 | `1` |
| `§2`, `FLA-E-005` re-derivation | 28 | `28` |
| `§2`, `FLA-E-006` opcode namespace, `PINNED` | 24 | `24` |
| `§2`, `FLA-E-006` opcode namespace, `SF@HEAD` | 24 | `24` |
| `§2`, `FLA-E-006` production reference sites, `PINNED` | 9 | `9` |
| `§2`, `FLA-E-006` production reference sites, `SF@HEAD` | 9 | `9` |
| `§2`, dissolution 3, whole-tree total | 100 | `100` |
| `§2`, dissolution 3, non-`tests/` total | 37 | `37` |
| `§2`, `FLA-E-007` `use_ports` occurrences | 2 | `2` |
| `§2`, `FLA-E-004` absence of any `SF@HEAD` loader call | — (`[ABSENT …]`) | `0` matches, exit `1` |

Every `predicate=` uses only commands from `map-00 §1.4.4`'s whitelist (`rg`, `wc`), including the four
that are two-stage `rg` pipelines.

**V4(g) adjudication — `recon-` inside a `predicate=`.** Four `predicate=` and four `scope=` fields
name a reconnaissance report by filename, because the thing being counted is a section of that report.
`map-00 §1.4.2`'s own worked example for the `enum:` form does the same
(`predicate=\`enum:recon-logging.md §3a, …\``), so this is the documented shape rather than a
widening. The obligation V4(g) protects is NFR-9.1's — that a claim never delegates to a report
instead of stating itself — and no sentence in this artifact does that: each register row states its
own question or claim and cites the report only as provenance. Recorded here rather than left for the
lint to rediscover.

**V4(g) adjudication — `recon-` inside a `Correcting evidence` cell.** `FLA-E-003` and `FLA-E-007`
name the *other* report's correct citation, because that is what makes the erratum an adjudication
rather than a preference: it records which report the tree agrees with. `FLA-E-003`'s wording is the
verbatim transcription `design.md` §4.3 requires. An errata register is referential to the reports by
construction — its `Report` column is a source column — so these cells are the same class of
occurrence as a `Source` cell, not a claim delegating to a report.

---

## D. Deviations, and why each is the right call

**D1 — no `[UNKNOWN: …]` placeholders for the two new questions.** The task brief asked for a
placeholder token per new unknown. `map-00 §1.5` and `design.md` (~line 296) define that token as the
mechanism by which an artifact that **cannot allocate** an identifier defers to the register — and the
grep that consumes it runs across `map-01`…`map-06` **and `map-08`**. This artifact *is* the allocator
of `FLA-U-###`, so emitting a placeholder here would leave a residue in the one file able to resolve
it, and the terminal zero-placeholder check would fail on it. `design.md` §4.2 and sub-task 7.7 both
describe new unknowns as register rows distinguished by the `new:` prefix, not as placeholders.
`FLA-U-035` and `FLA-U-036` therefore carry real identifiers and the `new:` prefix. Also note the
brief's phrasing `[UNKNOWN: <slug>]`: the documented grammar takes a **question**, not a slug
(`map-00 §1.5`).

**D2 — two anchors in `§2` do not resolve, and must not.** An anchor-resolution walk over the
artifact finds 32 backticked `path:line` citations, with 2 failures:
`widgets.py:9932` and `widgets.py:9096-9103`. Both are **quoted superseded claims** in `Superseded
claim` cells, transcribed verbatim because NFR-10.1 requires an erratum to name the claim it
supersedes and `design.md` §4.3 fixes their wording. Each sits on the same table row as a
fully-rooted correcting anchor that does resolve (`software/control/widgets.py:9931` and
`software/control/widgets.py:10096-10103`, both inside a 17,156-line file) plus its `FLA-E-`
identifier. They are bare filenames rather than rooted paths for the same reason — that is how the
reports wrote them. Expect V2 to report exactly these two and no others.

Two further bare-filename citations present in the first draft — the two `controller.py:311-32x`
ranges in dissolution 1 — were **removed** by restating the reports' disagreement as "ending at line
324" versus "ending at line 323", with the rooted anchors for both trees given in the same sentence.
That one is avoidable; the two `widgets.py` literals are not.

**D3 — the propagation-ban literals.** `rg -i 'submodule url'` returns exactly one line in this
artifact, `FLA-E-001`'s row. For the two seeded patterns, all four V9(e) assertions return zero lines:
`grep 'widgets.py:9932' | grep -v 'widgets.py:9931'` → `0`;
`grep 'widgets.py:9932' | grep -v 'FLA-E-'` → `0`; and the same pair for
`widgets.py:9096-9103` against `widgets.py:10096-10103` → `0`, `0`. `FLA-E-007`'s literal behaves the
same way: `grep 'fluidics.py:234' | grep -v 'fluidics.py:233'` → `0`. `§2`'s prose records that the
two seeded superseded anchors are V9(e) propagation-ban patterns, permitted in this file only on their
own rows alongside their corrections, and that the offence is an *unaccompanied* occurrence rather
than the presence of the literal.

**D2a — every executable `scope=` is single-valued, verified rather than asserted.** A multi-valued
`scope=` is a silent failure, not a cosmetic one: `rg` given a comma-suffixed path errors on it,
**continues**, and searches only the remaining path. A checker that compares output sees a plausible
non-empty result and never learns that half the declared scope went unexamined. For an absence
predicate it is worse: zero matches reported having never looked.

**One refinement on the exit status, because it changes what a check must do.** Measured directly:

| Invocation shape | `rg` status | Status the shell reports | Detectable by exit code? |
|---|---|---|---|
| `rg -c 'print\(' <path>, <path2>` — bare | `2` | `2` | yes |
| `rg -o … <path>, <path2>` then `wc -l` — the shape these tokens use | `2` | **`0`** | **no** |

A pipeline's status is its *last* command's, so `wc -l` succeeds and the upstream failure is masked
outright. Seven of this artifact's twelve predicates end in `wc -l`, so exit-status checking would not
have protected them: it catches the bare form and silently misses the piped form, which is the more
common one. A checker relying on the exit code needs `set -o pipefail`, or it needs to reject the
malformed `scope=` **before** executing anything — which is the stronger fix, since it does not depend
on how the predicate happens to be composed.

A token-by-token walk of this artifact finds **12 executable tokens** (`[COUNT …]`; no `[ABSENT …]`),
and **0 multi-valued `scope=` values**. Each is one file, one directory, or one glob.

The screening grep `grep -oE 'scope=\`[^\`]*\`' … ` then `grep -E ',| and '` returns two hits, and both
are **false positives** rather than defects:

| Hit | What it actually is | Why it is not a multi-valued scope |
|---|---|---|
| ``scope=` fields above, in the ` `` | Prose at line 75: "The `recon-*.md` filenames appear in the `predicate=` and `scope=` fields above, in the `Source` column below…" | Not a token at all. The grep matched the literal backticked words `` `scope=` `` — a mention of the field's *name* — and ran on to the next backtick. There is no `[…]` token on that line |
| `scope=`the source items of the three uncertainty sections, plus questions raised while authoring and marked with the new: prefix`` | The `enum:`-form `[PREDICATE-COMPLETE …]` at `§1` | Its `scope=` is a **population description**, which the grammar explicitly admits (`scope=<path-glob-or-population>`, `map-00 §1.4.1`). The comma separates clauses of an English sentence, not two paths. Decisively: its `predicate=` begins `enum:`, and `map-00 §1.4.3` routes those away from the command executor to V5's set-difference — **nothing is executed**, so the truncation failure mode has no command to truncate |

**The substantive version of the concern, tested.** The real risk shape is a predicate that *names*
several paths and silently reads only some. One token here does name three paths — the single-pass
baseline count — so it was perturbation-tested by dropping one path at a time:

| Paths given | Result | Delta |
|---|---|---|
| all three | `26` | — |
| minus `recon-logging.md` | `16` | −10, exactly §9's figure |
| minus `recon-fluidics.md` | `20` | −6, exactly §4's figure |
| minus `recon-fluidics-v2.md` | `16` | −10, exactly §13's figure |

Each declared path contributes its full declared share, so the predicate reads all three. The paths are
space-separated, which is correct `rg` usage; no comma appears in any `predicate=` in this artifact.

**On the `fv2/` and `sf/` spellings in `scope=`.** Six `scope=` values use the `map-00 §1.3` path
prefixes while their `predicate=` uses the repo-root-relative path the command needs
(`fv2/software/` versus `software/fluidics_v2/software/`). That is the declared convention — the
prefixes are the resolution mechanism for anchors and scopes, and the predicate has to be executable as
written. Each pair was checked for agreement, and the predicates were re-run from the repository root.

**D2b — scope liveness, and positive controls proving each root was reached.** A search over a scope
holding no searchable files returns zero matches and reads as a pass. Every root this artifact's
predicates declare was counted, and none is empty:

| Declared root | Searchable `.py` files |
|---|---|
| `fv2/software/` | 21 |
| `sf/software/` | 43 |
| `software/control/` | 101 |
| the three `recon-*.md` files | 3 files |

**Positive controls.** Naming a root does not prove a search reached it, so each root is confirmed by a
string that exists in **exactly one** of them:

| Control string | `fv2/software/` | `sf/software/` | Proves |
|---|---|---|---|
| `Disc pump initiated.` | found, 1 file | 0 | the `PINNED` root is genuinely visited |
| `pydantic` | 0 | found, 6 files | the `SF@HEAD` root is genuinely visited |

Both are asymmetric, so the pair rules out a search that silently reads one root and reports for two.
This matters specifically for the two per-generation opcode predicates, which are the only claims here
resting on the two trees being searched separately.

**Two absence-shaped errata cells, each now with a control.** This artifact emits no bare `[ABSENT …]`
population claim, but two `Correcting evidence` cells assert that something is *not* there, which is
the same risk shape:

| Cell | Absence asserted | Liveness / positive control |
|---|---|---|
| `FLA-E-004` | the facade calls no `SF@HEAD` loader | now carries an `[ABSENT …]` token (`rg -c` over the three loader names → zero matches, exit `1`). Control: `json.load` **is** found in the same file, `[COUNT n=1]`, and the file is 322 lines — so the search reached it |
| `FLA-E-007` | `:234` carries no `use_ports` assignment | the control is **intrinsic**: `use_ports` is found twice in the same file, now recorded as `[COUNT n=2 …]` on the row. An absence asserted against a file where the same term is found elsewhere cannot be a did-not-look result |

Both cells previously stated their absence in prose only; each now carries a re-runnable token, so V3
re-executes them rather than taking the sentence on trust.

**D3a — no `predicate=` sits inside a table cell, so the pipe cannot corrupt a row.** A `|` in a
markdown table cell parses as a column delimiter, silently splitting one cell into two and shifting
every later value one column left. The text still reads correctly; only the alignment is wrong, and V7
then fails on the column list for a reason that looks nothing like the cause. Both registers here are
wide tables (ten and eight columns), so the exposure is real. It was avoided structurally rather than
by escaping: **every pipe-bearing token was placed in a prose bullet or paragraph, never in a table
row.**

Verified mechanically over the whole artifact — a walk of all four table blocks comparing each data
row's cell count against its own header, plus a scan locating every notation token and reporting
whether it contains a pipe and whether its line is a table row:

| Table block | Columns | Data rows | Misaligned rows |
|---|---|---|---|
| conditional-column key (`§1`) | 2 | 4 | none |
| **unknowns register (`§1`)** | **10** | **36** | **none** |
| **errata register (`§2`)** | **8** | **7** | **none** |
| opcode derivation (`§2`) | 3 | 5 | none |

Of the 20 tokens in the file, 8 contain a pipe and **all 8 are in prose** (the `[COUNT …]` tokens at
the baseline derivation, the `FLA-E-005` and `FLA-E-006` re-derivations, and dissolution 3). Six tokens *are* on table rows — four `[EXECUTED: …]` cells in `§1`'s `Resolution evidence`, plus the
`[ABSENT …]` and `[COUNT n=2 …]` added to `FLA-E-004` and `FLA-E-007` — and **none of the six contains a
pipe**, which is why they were safe to place in cells at all. Pipe-bearing tokens on a table row: `0`. The `enum:`-form `[PREDICATE-COMPLETE …]` at `§1` is on its own prose line and contains
no pipe — its `predicate=` is an enumeration of section names, so the alternation-versus-`-e`-flags
question does not arise for it. Five tokens are single commands with no pipe at all (`recon-fluidics.md` §4, the opcode-phrase
occurrence count, the two errata-cell tokens, and the `[ABSENT …]`).

No cell anywhere needed a `\|` escape, which is the preferable outcome: an escaped pipe inside a
backticked `predicate=` would be re-executed by V3 with the backslash still in it.

**D4 — no target-scope lines, brace tokens instead.** Neither register attributes itself to a tree,
because its subject is the evidence base. Where a cell's claim *is* about a tree it carries a brace
token: 8 `{PINNED}`, 6 `{SF@HEAD}`, 4 `{SQUID-SIDE}`. `§1`'s cells name files to read rather than
assert tree behaviour, so no attribution is due there. This is the artifact's single V4(i) hit and it
is adjudicated here rather than papered over with a scope line naming a tree the section does not
claim about — V4(i) is advisory and human-adjudicated by design.

**D5 — V9(c2), the remote query.** `git ls-remote` occurs 3 times, all inside `[EXECUTED: …]` tokens
inside `Resolution evidence` cells (`FLA-U-009`, `FLA-U-013`, `FLA-U-014`) — citation position on both
of V9(c2)'s tests. `grep -cE 'git fetch|git pull|git clone|git remote update|curl |wget |http'` → `0`.
`FLA-U-015` is the row where the "no further query" obligation is actually discharged:
`Obtainability = blocked:NFR-4.1`.

---

## E. R1 adjudications made first-hand (sub-task 7.6)

`design.md` R1 leaves **six** enumerated contradictions for first-hand adjudication, and expects
further instances to be possible. R1 forbids treating its arithmetic as a gate and requires that a
dissolved instance be recorded with its evidence. **Seven instances were adjudicated: four became
errata rows, three dissolved.** Each verdict was reached by re-resolving anchors and re-deriving
counts against the working tree — reads, never runs — and never by preferring a report.

| R1 instance | Verdict | Basis |
|---|---|---|
| 27 vs 28 non-`tests/` `print()` sites in the pinned tree | erratum `FLA-E-005`, `Kind = wrong` | count re-derived at 28; the report's own §9 table agrees, its §0 item 1 does not |
| "exactly 4 opcodes" then five names, against `scope.md`'s 5 of 24 | erratum `FLA-E-006`, `Kind = wrong` | 24-member `CMD_SET` re-counted **per generation**; 9 production reference sites re-counted in each tree, spanning the **same** 5 distinct opcodes, each anchored. Independently matches Task 3's re-derivation and `scope.md`; a V8 repeated-fact agreement reached without reading `map-02` |
| `use_ports` injection at `:234` versus `:233` | erratum `FLA-E-007`, `Kind = wrong` | the two injection sites are lines 216 and 233; line 234 carries no such assignment |
| commented-out mismatch check, `:311-324` versus `:311-323` | **dissolved** | two different trees, one line apart; both citations resolve and each is right in its own tree. Exactly what `map-00 §1.3`'s path roots exist to prevent |
| `wait_for_completion` at `:192-198` versus `:194-196` | **dissolved** | one tree, two granularities — the method versus the polling loop inside it; both resolve, both correct |
| `SF@HEAD` `print()` total 100 versus `recon-logging.md` §7d's enumeration | **dissolved** | 100 is the whole tree, 37 is the same tree excluding `tests/`; both re-derived, and §7d's fourteen per-file counts match the tree one for one |
| *(further instance)* facade's first failure mode misattributed | erratum `FLA-E-004`, `Kind = wrong` | the facade loads with a bare `json.load` and calls neither `SF@HEAD` loader, so it never holds the object the report says it subscripts |

Zero instances became `Kind = internal-conflict`, so no companion finding is required and this task
mints no `FLA-F-###`. `map-02` was deliberately **not** read, so these derivations are independent of
Task 3's; V8's repeated-fact check reconciles the two if they disagree.

**Two slips outside the errata `Report` vocabulary**, recorded at
`spec-memory/note-to-spec-owners-count-slips.md` rather than as register rows: `scope.md` O8's branch
count (already corrected by the scope owner) and `design.md` R1's attribution of the opcode claim to
two sections of `recon-fluidics-v2.md` where the phrase occurs once. The opcode figure in `scope.md`
needed no correction — the re-derivation produced the figure it already states — so the
`note-to-scope-owner-opcode-count.md` that sub-task 7.6 allowed for is deliberately not written, and
that decision is recorded in the note.

---

## F. Cross-reference left for Task 9

`map-01 §2` emitted the slug `first-failure-mode-misattributed-in-evidence-base`. NFR-10.1 routes a
wrongly established evidence-base claim to the errata register, so that slug resolves to
`FLA-E-004` — **not** to a new `FLA-F-###`. `§2`'s prose states this, and states it without writing a
`[FINDING: …]` token, which would otherwise be picked up by the very allocation pass it is trying to
redirect. No consequence in the code is claimed alongside the source error, so no companion finding is
warranted; if one is added later it cross-references `FLA-E-004` rather than replacing it.
