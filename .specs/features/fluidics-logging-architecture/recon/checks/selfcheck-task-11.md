# Self-check — Task 11 (`map-00-index.md` §0, §3, §4, plus five carry-forward fixes)

**Run:** 2026-07-31, from `/Users/jamie.zaikov/Projects/Squid` unless a command says otherwise.
**Subject:** `spec-memory/map-00-index.md` — **816 lines** after this task, 543 before it.
**Method:** read-only commands from the §1.4.4 whitelist, plus `python3` for the two set-membership
scans (reference resolution and anchor resolution), which no single whitelisted command performs. The
harness does not exist yet (Task 12), so every assertion below was executed by hand and its literal
command is recorded with it.

Shorthand: `M=map-00-index.md`; commands run from
`.specs/features/fluidics-logging-architecture/spec-memory/` unless the path shown says otherwise.

**Every count in this file was derived at the moment it was written, after the last edit to the
artifact** — `wc -l` or `grep -c`, never carried from the task brief and never eyeballed. Three earlier
tasks failed review for stale recorded output, one of them Task 1, whose artifact this task extends;
§8.1 records the one place the brief's figures and the tree disagreed, with the tree winning.

**Result: every assertion below passes; none failed.** They span the five sub-task 11.5 obligations (§1–§5),
the register counts (§6), the two token invariants the brief made non-negotiable (§9), the discipline
lints (§10), and the boundary check (§11). No count is stated without the command that produced it, so an
auditor can re-derive each rather than trust the total. Five carry-forward items discharged (§7). Four
frictions recorded, three of them outside this task's scope to repair (§8). §12 states what this
self-check does **not** establish.

---

## 1. Sub-task 11.1 — §0 exists, sits first, and every bullet is anchored

| Assertion | Command | Output |
|---|---|---|
| §0 is the first section in the file | `grep -n '^## ' $M \| head -1` | `3:## 0. Headline finding (read first)` |
| Section order is 0, 1, 2, 3, 4 | `grep -o '^## [0-9]*\.' $M` | `## 0.` `## 1.` `## 2.` `## 3.` `## 4.` |
| §0 holds ten bullets, in the design's 8–10 band | bullet scan below | `bullets: 10` |
| Each bullet carries an anchor **or** `[INFERENCE]` + `basis:` | bullet scan below | 10/10; bullet 10 carries both |
| Each bullet carries a §1.2 brace token | bullet scan below | 10/10 |
| Each bullet ends with a `→ map-NN §x` pointer | bullet scan below | 10/10 |
| Brace-token distribution in §0 | `sed -n '3,84p' $M \| grep -o '{\(PINNED\|SF@HEAD\|BOTH\|SQUID-SIDE\)}' \| sort \| uniq -c` | `5 {BOTH}`, `2 {PINNED}`, `4 {SF@HEAD}`, `3 {SQUID-SIDE}` |

Bullet scan, run from the parent-repository root:

```
python3 - <<'PY'
import re
lines=open('.specs/features/fluidics-logging-architecture/spec-memory/map-00-index.md').read().split('\n')
sec0=lines[2:84]                      # §0 spans lines 3..84 inclusive
bul=[];cur=None
for i,l in enumerate(sec0,3):
    m=re.match(r'^(\d{1,2})\. ',l)
    if m:
        if cur: bul.append(cur)
        cur=[m.group(1),i,l]
    elif cur is not None and l.startswith('   '): cur[2]+=' '+l.strip()
if cur: bul.append(cur)
for num,i,txt in bul:
    a=bool(re.search(r'`[A-Za-z0-9_./-]+:\d+(-\d+)?`',txt))
    inf=('[INFERENCE]' in txt and 'basis:' in txt)
    br=bool(re.search(r'\{(PINNED|SF@HEAD|BOTH|SQUID-SIDE)\}',txt))
    pt=bool(re.search(r'→ `map-\d\d §',txt))
    print(f'bullet {num:>2}: anchor={a} inference+basis={inf} brace={br} pointer={pt}')
print('bullets:',len(bul))
PY
```

Output:

```
bullet  1: anchor=True inference+basis=False brace=True pointer=True
bullet  2: anchor=True inference+basis=False brace=True pointer=True
bullet  3: anchor=True inference+basis=False brace=True pointer=True
bullet  4: anchor=True inference+basis=False brace=True pointer=True
bullet  5: anchor=True inference+basis=False brace=True pointer=True
bullet  6: anchor=True inference+basis=False brace=True pointer=True
bullet  7: anchor=True inference+basis=False brace=True pointer=True
bullet  8: anchor=True inference+basis=False brace=True pointer=True
bullet  9: anchor=True inference+basis=False brace=True pointer=True
bullet 10: anchor=True inference+basis=True brace=True pointer=True
bullets: 10
```

The single `[INFERENCE]` in §0 is bullet 10, which draws the "correctness, not logging" conclusion from
the two anchors in its own sentence plus `map-01 §4.1`'s three invariance measures. Its `basis:` clause
names both halves and closes with `not observed, NFR-4`.

## 2. Sub-task 11.1 — every §0 anchor resolves against the working tree

Path roots applied per §1.3: no prefix → parent-repository root, `fv2/` → `software/fluidics_v2/`,
`sf/` → `fluidics/`. Each anchor's file is `stat`ed and its highest cited line compared against
`wc -l`.

```
python3 - <<'PY'
import re,os
p='.specs/features/fluidics-logging-architecture/spec-memory/map-00-index.md'
lines=open(p).read().split('\n')
roots={'fv2/':'software/fluidics_v2/','sf/':'fluidics/'}
def res(a):
    for k,v in roots.items():
        if a.startswith(k): return v+a[len(k):]
    return a
n=bad=0
for l in lines[2:84]:
    for m in re.finditer(r'`([A-Za-z0-9_./-]+\.(?:py|md|ino)|\.gitmodules):(\d+)(?:-(\d+))?`',l):
        n+=1; f=res(m.group(1)); hi=int(m.group(3) or m.group(2))
        if not os.path.isfile(f) or hi>sum(1 for _ in open(f,errors='replace')):
            print('BAD',m.group(0)); bad+=1
print('§0 anchors:',n,'unresolved or out of range:',bad)
PY
```

Output: `§0 anchors: 33 unresolved or out of range: 0`

**Content was checked as well as range**, because V2's stated limitation is that a resolving line need
not say what is claimed. Each of the 33 was printed with `sed -n "<line>p"` and read before the bullet
was written. Two consequences worth recording:

- The four verification-point anchors of bullet 4 were confirmed to hold what `map-01 §3` says they
  hold: `fv2/software/fluidics/experiment_worker.py:38` is `for index, seq in self.sequences.iterrows()`,
  `fv2/software/fluidics/merfish_operations.py:15` is `sequence_name = sequence['sequence_name']`.
- `.gitmodules:3` is the `url = …` line, which is the claim bullet 5 makes about it.

## 3. Sub-task 11.2 and 11.3 — every `map-NN §x.y` reference in the file resolves

Set-membership test: extract every reference, extract every numbered heading from every artifact, assert
containment. This covers §0, §1.1, §3 and §4 together with the rest of the file, which is stricter than
the sub-task asks.

```
python3 - <<'PY'
import re,glob
head={}
for p in sorted(glob.glob('.specs/features/fluidics-logging-architecture/spec-memory/map-0*.md')):
    stem=re.search(r'(map-\d\d)',p).group(1); s=set()
    for line in open(p):
        m=re.match(r'^(#{2,4})\s+(\d+(?:\.\d+)*)\.?\s',line)
        if m: s.add(m.group(2))
    head[stem]=s
src=open('.specs/features/fluidics-logging-architecture/spec-memory/map-00-index.md').read().split('\n')
tot=0;bad=[]
for i,line in enumerate(src,1):
    for m in re.finditer(r'(map-\d\d)\s+§(\d+(?:\.\d+)*)',line):
        tot+=1
        if m.group(2) not in head.get(m.group(1),()): bad.append((i,m.group(0)))
print('refs:',tot,'unresolved:',len(bad),bad)
PY
```

Output: `refs: 108 unresolved: 0 []`

Per-section distribution, from the same extraction: **§0 → 17**, **§3 → 76**, **§4 → 6**, remainder in
§1 and §2. §1.1 carries **0** section references by design — its table cites filenames, and the
ordering paragraph now writes the local form `(§0)` rather than `map-00 §0`.

## 4. Sub-task 11.4 — §1.1 and the file set agree in both directions

```
comm -3 <(ls map-*.md | sort) <(grep -o 'map-0[0-9][a-z0-9-]*\.md' $M | sort -u)
```

Output: empty — no file missing from the table, no table row without a file. Ten files, ten rows:

```
ls map-*.md | wc -l          → 10
grep -c '^| [0-9]* | `map-' $M → 10
```

Row 1's parenthetical "(from Task 11)" was replaced with the section list it now describes, and the
paragraph that said rows for unwritten artifacts were expected now records the set as complete and
defers the correspondence to V1 rather than asserting it in prose alone.

## 5. Sub-task 11.3 — each namespace and each slug table is pointed at exactly once in §4

§4 spans lines 762–816. Extracted with `sed -n '762,816p' $M > /tmp/sec4.txt`, then:

| Pointer | Command | Count |
|---|---|---|
| Findings namespace | `grep -c -- 'FLA-F-###' /tmp/sec4.txt` | 1 |
| Unknowns namespace | `grep -c -- 'FLA-U-###' /tmp/sec4.txt` | 1 |
| Errata namespace | `grep -c -- 'FLA-E-###' /tmp/sec4.txt` | 1 |
| Bypass keys row | `grep -c 'Bypass keys' /tmp/sec4.txt` | 1 |
| Bypass keys owner | `grep -o 'map-05 §4' /tmp/sec4.txt \| wc -l` | 1 |
| Loss keys row | `grep -c 'Loss keys' /tmp/sec4.txt` | 1 |
| Loss keys owner | `grep -o 'map-06 §2.1' /tmp/sec4.txt \| wc -l` | 1 |

**Interpretation recorded, because "exactly once" admits two readings.** The unit counted is the
**namespace**, not the section pointer: §4.1 gives one row per namespace and each namespace's `###` form
occurs once in the section. The findings row names two locations — `map-07 §2.2` for the register and
`map-07 §3` for the forwarded observations of FR-21.3 — because `FLA-F` rows genuinely live in both, and
a row that named only the first would send a reader to the wrong place for a forwarded observation. Under
the stricter reading (one section pointer per namespace) that row carries two; the looser reading is the
one taken, and it is the one that makes the index correct.

§4.3's downstream-citation guidance deliberately uses the **illustrative** form `FLA-F-NNN`, which §1.5
defines as not matching `FLA-[FUE]-\d{3}`, so the guidance does not become a second pointer at the
findings namespace and does not add a citation the ID scan must resolve.

## 6. Register counts in §4 — the three `[COUNT …]` predicates reproduce

Run verbatim from the parent-repository root, at the moment the tokens were written:

| Token | Command | Returned |
|---|---|---|
| findings | `rg -c '^\| .FLA-F-[0-9]{3}.' …/map-07-findings-register.md` | **112** |
| unknowns | `rg -c '^\| .FLA-U-[0-9]{3}.' …/map-08-evidence-registers.md` | **45** |
| errata | `rg -c '^\| .FLA-E-[0-9]{3}.' …/map-08-evidence-registers.md` | **9** |

Each `n=` equals what the predicate returns. The findings predicate is **byte-identical to the one
already carried at `map-07 §2.2`**, so V8's repeated-fact table sees one value derived one way rather
than two spellings of the same fact.

Numbering is dense, which is what licenses the "`FLA-F-001` through `FLA-F-112`" range statement:

```
rg -o 'FLA-F-[0-9]{3}' …/map-07-findings-register.md | sort -u | wc -l   → 112
rg -o 'FLA-F-[0-9]{3}' …/map-07-findings-register.md | sort -u | tail -1  → FLA-F-112
```

distinct count equals the maximum, so no gap exists. The same reduction on `FLA-U` gives 45 with maximum
`FLA-U-045`, and on `FLA-E` gives 9 with maximum `FLA-E-009`. **This pipeline is itself the shape CF-10(a)
now documents** — a distinct-set figure reached by `rg … | sort -u | wc -l`, with the reduction shown
here rather than asserted in the artifact.

Every `FLA-` identifier written into `map-00` resolves to a register row:

```
for id in $(grep -o 'FLA-[FUE]-[0-9]\{3\}' $M | sort -u); do
  printf '%s -> %s\n' "$id" "$(grep -c "^| \`$id\`" map-07-findings-register.md map-08-evidence-registers.md | cut -d: -f2 | paste -sd+ - | bc)"
done
```

Output: `FLA-E-001 -> 1`, `FLA-E-009 -> 1`, `FLA-F-001 -> 1`, `FLA-F-112 -> 1`, `FLA-U-001 -> 1`,
`FLA-U-045 -> 1`. Six real citations, six resolving rows, no duplicates.

## 7. The five carry-forward items

| Item | Where discharged | Line(s) after the edit | Assertion |
|---|---|---|---|
| **CF-1** — wrong section cited for the O8 correction | §2.3 | **661** | `grep -c 'map-01 §1.3' $M` → **0**; `grep -n 'map-01 §1.4` states the correction' $M` → 661. `map-01 §1.4` is *The lineage correction to the evidence base*; `§1.3` is *The state change made during scoping*, confirmed by `grep -n '^### 1\.[34]' map-01-divergence.md` → `114:### 1.3`, `143:### 1.4` |
| **CF-6** — the one-token-per-target rule was unstated | §1.4.1 | **269–277** | States that a two-target claim carries one well-formed token per target, that adjacent tokens on one line or in one cell are the intended construction, and that only a **compound field value inside a single token** is malformed. Cites `map-04 §5.1` as the instance the design already names, and points at §1.2 for the prose-attribution case |
| **CF-7** — `scope=` is singular but the reason was unstated | §1.4.1 | **279–290** | States the mechanism: a multi-valued field does not execute as one path — `rg` errors on the malformed element, **continues**, and returns plausible output over a **subset** of the declared scope, so a re-runner measures less than the claim asserts and an absence claim reports zero over a scope never reached. Records the design's counter-measure: exit **2** or any stderr is a **failed reproduction**, and a comma or ` and ` is rejected without execution |
| **CF-8** — prose attribution evades every mechanical check | §1.2 | **152–163** | Named as a defect with the two recorded examples ("one generation … while the other …", "in either generation") plus a third ("the tree that confirms the move"), together with **why** each passes both guards: no banned literal for FR-1.4, and no token for a brace grep to find missing. Gives the corrected form and states that this is the principal target of the advisory heading-scope rule and of the human read pass |
| **CF-10(a)** — no `sort`/`uniq`, so distinct-set counts had no honest form | §1.4.4 | **389–402** | Whitelist is now the **nine** of `design.md` §2.2, with `sort` and `uniq` justified on the ground that they *increase* determinism; states that a distinct-set count takes either a pipeline or an enumerating predicate whose reduction is shown in the self-check, and that `n=` states what the predicate **actually returns**. Adds the design's pipeline rule: every stage is drawn from the list, not merely the first |
| **CF-10(b)** — quarantine heading level versus the provenance rule | §1.6 | **491–493**, **508–511**, **521–525** | Heading is now `##`, **numbered next in the artifact's own top-level sequence** so it cannot read as a child; a fifth rule states the block is **exempt** from §1.8's `_Provenance:` obligation, because provenance for content this feature does not own is meaningless, and fixes the count as one line per `##` heading with the block subtracted |

CF-6 and CF-7 sit in §1.4.1 rather than in a new §1.4.6 because §1.4.2–§1.4.5 are cited by other
artifacts — `grep -rno 'map-00 §1\.4\.[0-9]' map-0[1-9]*.md | sort -u` returns citations of `§1.4.1`
(four, in `map-05`) and `§1.4.4` (three, in `map-01` and `map-03`) — so inserting a subsection would have
renumbered live references, and appending one after the section's own adjudication note would have read
as an afterthought.

## 8. Frictions and deviations

### 8.1 The brief's register and line figures were stale; the tree was used instead

The task brief gave **108** findings and stated the figures were verified. The register holds **112**:

```
rg -c '^\| .FLA-F-[0-9]{3}.' …/map-07-findings-register.md   → 112
rg -o  'FLA-F-[0-9]{3}' …/map-07-findings-register.md | sort -u | wc -l → 112
```

and `map-07 §2.2` already carries `[COUNT n=112 …]` with the same predicate, so 112 is the value two
independent derivations and the owning artifact agree on. **112 is what §4 records.** Unknowns (45) and
errata (9) matched the brief exactly. Two line counts in the brief were also stale — `map-07` is 363
lines, not 359; `map-08` is 304, not 302; `map-09` is **538**, not ~122 — none of which this artifact
records, so nothing propagated. `wc -l map-0*.md` was the derivation.

### 8.2 Two artifacts carry their quarantine block at `###`, which the rule now written at §1.6 does not permit

```
grep -n '^#\+ [0-9]*\. *Non-normative' map-0*.md
  map-01-divergence.md:416:### 5. Non-normative — not owned by this feature
  map-02-fluidics-device-layer.md:660:### 5. Non-normative — not owned by this feature
```

`design.md` §2.11 shows the block at `##`, V4(h) describes it as "a `##` sibling numbered next in the
artifact's sequence", and the brief directed the `##` form, so §1.6 now says `##`. `map-01` and `map-02`
are the two artifacts holding a real block and both use `###`. The number (`5.`) is already correct in
both — it cannot read as a child of `§4` — so the deviation is one character per file. **Not repaired
here: both artifacts are outside this task's scope.** Note that the per-artifact provenance balance holds
either way, since rule 5 exempts the block:

```
for f in map-0*.md; do printf '%s ##=%s prov=%s\n' $f $(grep -c '^## ' $f) $(grep -c '^_Provenance:' $f); done
```

returns `##` equal to `prov` for all ten today, and promoting the two headings would make `##` exceed
`prov` by one in each — which rule 5 permits and V4(h) expects.

### 8.3 An anchor cited for a `print()` claim in `map-05 §4` and `map-06 §1.1` is two lines off

While selecting §0's anchors I resolved `fv2/software/fluidics/control/selector_valve.py:19`, which both
`map-05 §4`'s `fluidics-print-to-stdout` row and `map-06 §1.1`'s "Fluidics tree stdout" row cite as a
`print()` site. Line 19 is `self.position = port`; the `print()` is at **:17**:

```
sed -n '16,19p' software/fluidics_v2/software/fluidics/control/selector_valve.py
      def open(self, port):
          print("open", self.id, port)
          self.fc.send_command(CMD_SET.SET_ROTARY_VALVE, self.id, port)
          self.position = port
```

This is exactly V2's stated limitation — the line resolves, so no scripted check catches it. **§0 cites
neither spelling**, using the `print()` helper at `fv2/…/controller.py:17` and `sf/…/controller.py:17`
plus the bridge callbacks at `software/control/fluidics.py:58-61` instead, so this task introduces no
second spelling for V8 to flag. Repair belongs to whoever owns `map-05` and `map-06`.

### 8.4 §3 and §4 make population-shaped statements and carry no completeness token, deliberately

Both sections end with an adjudication note taking §2.14's **third** recorded outcome: the tables range
over a population a requirement itself fixes — the ten artifacts of §1.1 and FR-1.1 for §3, the three
namespaces and two key vocabularies of §1.5 for §4 — not over a population discovered by search. So
neither section is a mandatory site and neither carries a `[PREDICATE-COMPLETE …]` token. The notes also
record that §3 and §4 make no behavioural claim about either tree, which is why neither carries a target
scope line and no claim in them is left unattributed.

The three row counts in §4 are the exception and are treated as such: each is a **discovered** figure and
each carries its own `[COUNT …]` token (§6 above).

## 9. Token invariants — the 37 total and the zero-collection-token assertion both hold

Derived after the last edit:

```
grep -o '\[PREDICATE-COMPLETE:' map-0*.md | wc -l                  → 41
grep -c '\[PREDICATE-COMPLETE:' map-00-index.md                    → 4
grep -n  'PREDICATE-COMPLETE'   map-00-index.md | cut -d: -f1      → 216 254 345 352 365 420 751 811
grep -n '^### 1\.4 \|^### 1\.5 ' map-00-index.md                   → 189:### 1.4 …  422:### 1.5 …
```

41 raw occurrences minus `map-00`'s 4 = **37 instances**, unchanged. All four of `map-00`'s
colon-form tokens (216, 254, 345, 352) fall inside §1.4's definition region, lines 189–421, so they are
**specimens** under the token-scope rule and out of scope for the totals by construction. Per-file
distribution, unchanged from before this task:

```
for f in map-0*.md; do printf '%s=%s ' $f $(grep -o '\[PREDICATE-COMPLETE:' $f | wc -l); done
  map-00=4 map-01=0 map-02=6 map-03=5 map-04=5 map-05=14 map-06=5 map-07=0 map-08=1 map-09=1
```

which sums to 37 across the nine subject artifacts. **No token was added, removed, split or reworded
anywhere.** The four remaining `PREDICATE-COMPLETE` hits (365, 420, 751, 811) are the elided form
`[PREDICATE-COMPLETE …]` — no colon, so they do not match the extractor's pattern and are mentions under
shape (iii). Two of the four are new, one in each adjudication note of §8.4; both are references to the
family in a sentence stating that the section carries no token, which is the use shape (iii) exists for
and which §1.4.5 already set the precedent for at line 420.

Collection tokens:

```
grep -o '\[FINDING:\|\[UNKNOWN:' map-0*.md | wc -l          → 3
grep -n '\[FINDING:\|\[UNKNOWN:' map-00-index.md            → 467, 468, 476
grep -c '\[FINDING:\|\[UNKNOWN:' map-0[1-9]*.md             → 0 for all nine
```

All three are inside §1.5's two fenced specimen blocks — `grep -n '^```' $M` gives the delimiters at
466/469 and 474/477, and the tokens sit at 467, 468 and 476 — which are the
documented grammar and the only permitted residue. **Zero exist outside a fence, in this file or any
other, and none was introduced by this task.**

## 10. Discipline lints over the new content

§0, §3 and §4 extracted to `/tmp/new034.txt` with
`{ sed -n '3,84p' $M; sed -n '680,816p' $M; } > /tmp/new034.txt`, then:

| Rule | Command | Result |
|---|---|---|
| No remediation vocabulary | `grep -nE '\b(should\|recommend\|must be changed)\b\|\badd a\b\|\bfix\b' /tmp/new034.txt` | no match |
| No diff-hunk signature | `grep -cE '^@@ .* @@\|^--- ' $M` | 0 |
| No unqualified completeness word | `grep -noE '\b(complete\|completeness\|exhaustive\|every\|all\|the exact set\|only callers\|sole)\b' /tmp/new034.txt` | no match — the new sections contain none of the eight literals at all |
| `SHALL` | `grep -c 'SHALL' $M` | 1, unchanged from Task 1 — it is §1.6 rule 3 stating the prohibition, not an obligation |
| `recon-` only in provenance or a register source column | `grep -n 'recon-' $M` | 7 lines: 83–84 (§0's provenance), 352 and 556 (fenced specimens in §1.4.2 and §1.8), 640–642 (§2.3's `Source item` column). §3's provenance line names no report and says so |
| Banned attribution synonyms not used as attribution | `grep -noE 'the pin\b\|the old tree\|the sibling tree\|upstream\|\bHEAD\b\|\bv2\b\|the new tree' /tmp/new034.txt` | every `HEAD` hit is inside the label `SF@HEAD` (`grep -noE '(^\|[^@])\bHEAD\b'` → no match); every `v2` hit is inside an `fv2/`-prefixed anchor or the filename `recon-fluidics-v2.md`; the two `the pin` hits are §0 bullets 5 and 10, where the phrase is the subject of a sentence whose claims carry `{BOTH}`, `{PINNED}` and `{SF@HEAD}` tokens — permitted explicitly by §1.2 |

`_Provenance:` count: `grep -c '^_Provenance:' $M` → **5**, one per `##` heading, at lines 83, 567, 675,
756, 815, each the last line of its section. §0, §3 and §4 each gained one; §3's and §4's name this
deliverable's own artifact set and registers plus `design.md`, since no reconnaissance section underlies
an index of section numbers.

## 11. Boundary — nothing outside the feature changed

```
git status --porcelain | grep -v '^??'        →  M .gitignore
```

The one tracked modification is the pre-existing baseline delta `map-00 §2.2` records; it is not this
task's. Among the ten artifacts only `map-00-index.md` has a new mtime:

```
ls -lT …/spec-memory/map-0*.md
  map-00-index.md   Jul 31 08:00:40 2026     ← this task
  map-01 … map-09   Jul 31 06:40–07:51       ← untouched
```

Writes were confined to `spec-memory/map-00-index.md` and `spec-memory/checks/selfcheck-task-11.md`.

## 12. What this self-check does not establish

- **That a resolving anchor says what the bullet claims.** All 33 were read, and §2 records the two
  cases where reading mattered — but reading is not a scripted assertion, and §8.3 is the class of defect
  it catches that no script does.
- **That §3's sub-question wording is the wording a reader would use.** Reference resolution proves the
  cited sections exist, not that they answer the question as phrased. That is a V10 judgement.
- **That the prose-attribution rule now stated at §1.2 is obeyed by the nine subject artifacts.** CF-8's
  own point is that no regex settles it. This task stated the rule; the sweep belongs to Task 14.
- **That §0's ten bullets are the right ten.** The design fixes the band (8–10) and names five subjects,
  all five of which appear (divergence, the import-versus-runtime split, the two non-mechanical points,
  the invariance, the O8 correction). Which conclusions lead is an editorial judgement, recorded here as
  a judgement rather than as a passing check.
