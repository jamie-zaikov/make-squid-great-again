# Fluidics & Logging Architecture Map — Index

## 0. Headline finding (read first)

Three conclusions, stated here rather than pointed at (FR-1.2), as ten bullets in three groups: the
generation divergence (1–5), the fluidics observability bypass (6–8), and the invariance of that gap
across the two generations (9–10). Each bullet carries its own anchor, or an in-place `[INFERENCE]`
with a `basis:` clause (NFR-2.2), attributes its target with a brace token of §1.2, and ends with the
section that holds the evidence. The evidence is cited, not restated. §1.1's reading order
independently places `map-01` first among the subject artifacts, so a reader who follows the order
meets the divergence before any behaviour it qualifies.

1. **The recorded submodule pin is a generation behind, and that is why the Squid integration
   functions.** The `SQUID-SIDE` facade is written against `PINNED` contracts and reaches them by
   appending the submodule's inner `software/` directory to `sys.path`
   (`software/control/fluidics.py:6`) ahead of its import block (`software/control/fluidics.py:8-16`)
   {SQUID-SIDE}. That the contracts it is written against are `PINNED`'s is a verified determination,
   not an assumption drawn from the integration running. → `map-01 §2.0`, `map-01 §3`
2. **Against `SF@HEAD` the same facade is compatible at import time and incompatible at runtime, at
   five points** — the config object, the sequence container, the dispatch key, the `"Imaging"`
   sentinel row, and `use_ports` {SF@HEAD}. First contact is `software/control/fluidics.py:115`, which
   hands on the plain `dict` built by `json.load` (`software/control/fluidics.py:74-75`) to a component
   that reaches configuration by attribute access on a model
   (`sf/software/fluidics/control/selector_valve.py:38`) {SF@HEAD}. → `map-01 §2.0`, `map-01 §2.1`
3. **Two of the five have no supported path at `SF@HEAD`, so they are not a matter of arguments.** The
   sequence models are a discriminated union (`sf/software/fluidics/sequences.py:65-76`) whose shared
   base sets `extra="forbid"` (`sf/software/fluidics/sequences.py:16`), which leaves the facade's
   `"Imaging"` sentinel row with no member to validate against, and leaves `use_ports` a parameter the
   operations layer consumes (`sf/software/fluidics/open_chamber_operations.py:233`) while that schema
   forbids it {SF@HEAD}. The remaining three are mechanical in the narrow sense that a target shape
   exists to construct. → `map-01 §2.1`
4. **The converse determination was verified against `PINNED` rather than inferred.** Four points were
   put to the pinned tree and four came back confirmed: the worker requires a `pandas` `DataFrame`
   specifically (`fv2/software/fluidics/experiment_worker.py:38`), the config layer is a raw `dict`
   reached by subscript (`fv2/software/run_sequences.py:39-41`), the operations classes dispatch on
   `sequence_name` (`fv2/software/fluidics/merfish_operations.py:15`), and nothing rejects a
   `use_ports` key (`fv2/software/fluidics/merfish_operations.py:21-24`) {PINNED}. → `map-01 §3`
5. **The address recorded at `.gitmodules:3` is not stale; the recorded commit is.** That address
   resolves to `refs/heads/main` at the commit the `SF@HEAD` checkout holds, established by the single
   authorised remote query of §2.3 row 8 and recorded as `scope.md` O8 {BOTH}. The framing this
   feature's evidence base carried — that closing the gap involves changing the recorded address as
   well as advancing the pin — is superseded, and is registered as `FLA-E-001` in `map-08 §2` with
   `Propagation ban = yes`. → `map-01 §1.4`
6. **Fluidics is the largest observability bypass in the system.** The layer's diagnostic path is a
   bare `print()` helper that both generations carry at the identical line
   (`fv2/software/fluidics/control/controller.py:17`; `sf/software/fluidics/control/controller.py:17`)
   {BOTH}, and the bridge's own default worker callbacks are `print` lambdas
   (`software/control/fluidics.py:58-61`) {SQUID-SIDE}. The bypass register ranks that mechanism first
   by operational consequence and marks it `Largest by volume = yes` under the key
   `fluidics-print-to-stdout`; the package-level absence predicates behind it are at `map-06 §1.1`.
   → `map-05 §4`, `map-06 §1.1`
7. **What a fluidics round contributes to the main log is three bridge messages.** They are fired at
   `software/control/fluidics.py:264`, `software/control/fluidics.py:271` and
   `software/control/fluidics.py:305`, once per time point from the acquisition loop
   (`software/control/core/multi_point_worker.py:504-506`,
   `software/control/core/multi_point_worker.py:518`) {SQUID-SIDE}. The callback they go through
   defaults to `None` (`software/control/fluidics.py:27`), so the path exists when the GUI supplies it
   and not otherwise. → `map-06 §1.2`
8. **Telemetry is decoded and then discarded.** The command execution status is unpacked from the
   status frame (`fv2/software/fluidics/control/controller.py:242`;
   `sf/software/fluidics/control/controller.py:244`) and dropped at the production call sites that
   receive it (`fv2/software/fluidics/control/selector_valve.py:54`) {BOTH}, while the CSV that would
   persist the decoded frame sits behind a constructor parameter defaulting to `False`
   (`fv2/software/fluidics/control/controller.py:154`;
   `sf/software/fluidics/control/controller.py:154`) {BOTH}. → `map-02 §4.1`, `map-06 §1.1`
9. **The observability gap is invariant across the two generations.** Of the three measures the
   invariance comparison runs, the `logging.getLogger` figure is unchanged and resolves to the same
   vendored Tecan driver line
   (`fv2/software/fluidics/control/tecancavro/models.py:121`;
   `sf/software/fluidics/control/tecancavro/models.py:121`), and the telemetry-persistence gate is the
   same default-`False` constructor parameter at the same line
   (`fv2/software/fluidics/control/controller.py:154`;
   `sf/software/fluidics/control/controller.py:154`) {BOTH}. The `print()` measure is the one that
   moves, and it moves upward. → `map-01 §4.1`
10. [INFERENCE] **Advancing the pin therefore buys correctness, not logging.** A valve move is
    fire-and-forget {PINNED} (`fv2/software/fluidics/control/selector_valve.py:16-19`) and is
    confirmed by readback with a raise on mismatch {SF@HEAD}
    (`sf/software/fluidics/control/selector_valve.py:18-25`), while nothing on the logging axis
    changes (basis: the two anchors in this bullet for the correctness half, and `map-01 §4.1`'s three
    invariance measures for the logging half, of which only the `print()` figure moves and it moves
    the wrong way; not observed, NFR-4). → `map-01 §4.2`

_Provenance: `recon-fluidics.md` §1.1, §1.2, §1.4, §2.7; `recon-fluidics-v2.md` §9, §12, §12b;
`recon-logging.md` §3a, §7c; `scope.md` O8; the two trees at the revisions of §2.1._

---

## 1. How to read this map

Sections 1.1–1.8 are the conventions layer. Later artifacts in this set read this section rather than
the feature's `design.md`; where the two ever disagree, this section is what the checks grep and is
therefore what governs authoring.

### 1.1 Reading order and artifact map

Ten artifacts, all at `.specs/features/fluidics-logging-architecture/spec-memory/map-*.md`. The
deliverable set is **exactly** that glob — it is what gives each discipline check a mechanically
enumerable scope, and it separates the deliverable from the reconnaissance reports and the `checks/`
harness that live in the same directory.

| Order | Artifact (relative to `spec-memory/`) | Subject |
|---|---|---|
| 1 | `map-00-index.md` | Entry point. The headline abstract (§0), this conventions layer (§1), the evidence basis (§2), the reader-question coverage index (§3), and the register index (§4). |
| 2 | `map-01-divergence.md` | The headline finding: two-tree lineage, the five-way facade incompatibility, the four-point PINNED verification, logging-gap invariance across generations, and the `scope.md` O8 lineage correction. |
| 3 | `map-02-fluidics-device-layer.md` | Wire and device layer: transport and packet format, valve switching, actuation (syringe, disc, closed-loop, temperature), telemetry acquisition and disposition. |
| 4 | `map-03-fluidics-orchestration.md` | Orchestration layer: sequence and protocol execution, operations primitives, error taxonomy, schema migration, configuration surface, gates, entry points, simulation. |
| 5 | `map-04-squid-integration.md` | Squid-side integration: facade API and lifecycle, acquisition-loop coupling, GUI wiring, cross-boundary state defects, reach of other drivers and schedulers. |
| 6 | `map-05-system-logging.md` | System-wide logging: framework and configuration, the main log, the sink inventory, the bypass register, structured-versus-unstructured records and log-derived consumers, concurrency, and the runtime knob surface. |
| 7 | `map-06-fluidics-observability.md` | The intersection: fluidics-specific sink inventory with main-log reachability, the bridge's single path into the main log, the stream-destination mismatch, the register of lost observability. |
| 8 | `map-07-findings-register.md` | Findings register: defects, dead code, stubs, unfinished paths, forwarded security observations, source conflicts, promoted contradictions. Append-only. |
| 9 | `map-08-evidence-registers.md` | Registers *about the evidence base*: the unknowns register and the errata register. Append-only. |
| 10 | `map-09-reconciliation.md` | Reconciliation against the `operational-integrity` OI-LOG-001…004 annotations and against the three root-level notes, including the overlap-triage table. |

Two ordering properties are load-bearing. `map-01` is first among the subject artifacts, ahead of
every fluidics control-path artifact (FR-1.2, NFR-3.1) — the generation divergence is read before the
behaviour it qualifies. And the divergence also appears as an anchored abstract inside this entry
point (§0), not merely as a pointer.

Reading order is the numeric order above, which is not the authoring order: `map-08` is authored
early because unknowns and errata depend only on the evidence base, while `map-07` and `map-09`
depend on the subject artifacts. The set is now written: the ten rows above and the files matching
`spec-memory/map-*.md` correspond one-to-one in both directions, with no row lacking a file and no file
lacking a row. Check V1 re-derives that correspondence from the file system rather than trusting this
paragraph.

### 1.2 Target labels and the attribution rule

Four labels, bound here once. A label is bound to a commit or a path, never to a description.

| Label | Bound to |
|---|---|
| `PINNED` | The `software/fluidics_v2` submodule as pinned by the parent repository: commit `79c29140980b1232a0f04fd6915d05c3d5557f84`. Anchors into it carry the `fv2/` prefix. |
| `SF@HEAD` | The nested `fluidics/` checkout at commit `25ce11b537f4dab49855c54dd2604ad839c1b949`, which holds both `software/` and `firmware/`. Anchors into it carry the `sf/` prefix. |
| `BOTH` | A claim that holds identically in the two trees above. Not a third tree. |
| `SQUID-SIDE` | The parent repository outside `software/fluidics_v2/` and outside `fluidics/` — principally `software/squid/` and `software/control/`. Anchors into it carry no prefix. |

Two accepted attribution forms, and no others:

- **Section-level scope**, as the first line under a heading — `**Target scope: PINNED.**` — which
  each claim in that section inherits.
- **Claim-level**, either a brace token in the sentence or a `Target` table column:
  `Every valve move is fire-and-forget {PINNED}; the move is confirmed by readback {SF@HEAD}.`

The brace form is deliberate: it does not collide with the square-bracket evidence tokens of §1.4, so
one grep separates attribution from evidence.

**Banned attribution synonyms** (FR-1.4). These seven phrases may appear in prose, but never as a
target attribution: "the pin", "the old tree", "the sibling tree", "upstream", "HEAD", "v2", "the new
tree". Attribution is only ever a brace token, a section scope line, or a `Target` column — a phrase
in running prose never attributes a claim to a tree.

**Prose attribution is a defect, and it is the one no check catches.** A claim can name a generation in
words instead of with a token — "one generation sleeps uninterruptibly while the other waits on a
`threading.Event`", or "in either generation", or "the tree that confirms the move". Each of those
passes **both** mechanical guards: the banned-synonym list above finds no forbidden literal, and a
brace-token grep finds nothing missing, because the sentence carries no token that could be absent. The
correct form of the first example is two attributed halves — `sleeps uninterruptibly {PINNED}` and
`waits on a threading.Event {SF@HEAD}` — which is the same one-token-per-target construction §1.4.1
states for evidence tokens. The correct form of a claim that genuinely holds in both is a single
`{BOTH}`, never the words "either" or "both" doing the work. Because no regex settles whether a
sentence attributes in prose, this is the principal target of the advisory heading-scope lint and of
the human read pass, and an author is the cheapest place to catch it.

### 1.3 Path roots and anchor form

Three path roots. This table is the whole resolution mechanism (NFR-1).

| Prefix | Resolves to | Example anchor |
|---|---|---|
| *(none)* | parent repository root, `/Users/jamie.zaikov/Projects/Squid` | `` `software/squid/logging.py:196-198` `` |
| `fv2/` | `software/fluidics_v2/` — the `PINNED` tree root, a git submodule at pin `79c29140980b1232a0f04fd6915d05c3d5557f84` | `` `fv2/software/fluidics/control/controller.py:192-198` `` |
| `sf/` | `fluidics/` — the `SF@HEAD` tree root at commit `25ce11b537f4dab49855c54dd2604ad839c1b949`, containing both `software/` and `firmware/` | `` `sf/firmware/controller_teensy41.ino:868-901` `` |

**Anchor form:** a backticked `path:line` or `path:line-line`, where `path` begins with one of the
three roots above.

**A bare filename is never an anchor for a behavioural claim** (NFR-1.1). Where a row concerns a
whole file's structure rather than its behaviour — a module-inventory row, say — the row instead
carries a `[COUNT …]` token for the line count, or the anchor of the file's first definition.

**Why the prefixes exist.** The three reconnaissance reports that form part of this feature's
evidence base (named in section 2) use three mutually inconsistent path conventions for the two
fluidics trees: one writes parent-relative paths for the nested checkout and a `name@sha` form for
the submodule, another writes paths relative to the submodule's inner `software/` directory. Without
one declared mapping the same file appears under three spellings, which defeats both anchor
resolution and internal-consistency checking. The prefixes make each anchor resolvable by string
substitution alone.

### 1.4 Notation tokens

Seven token families. Each has a literal grammar and is greppable.

**Mentions versus instances — the token-scope rule.** Writing a token down is not the same as making a
claim with it. A token that is a **mention** is skipped by every token-extracting and token-counting
check — the `predicate=` extractor and re-runner, the completeness-qualifier lints, the zero-remaining
collection-token assertion, and the whole-set token totals alike. A token that is an **instance** is a
live claim and is checked.

A token is a mention in **exactly three** shapes:

| Shape | Definition |
|---|---|
| (i) **Fenced** | Inside a fenced code block — a specimen. A fence is delimited by paired lines whose first non-space characters are ``` or `~~~`, and extraction runs on the fence-stripped text |
| (ii) **In the notation-definition region** | Inside `§1.4` and its subsections, **and nothing else**. Deliberately not the whole of this file: sections 0, 3 and 4 make live claims that must stay in scope |
| (iii) **Elided payload** | A bracket token whose required fields are replaced by `…` or by an angle-bracketed `<name>`, which references the family rather than asserting anything, since the grammar requires populated fields |

Shape (ii) exists because a fence cannot carry a rendered grammar table: §1.4.1 presents the families
as a markdown table, and fencing it would destroy the rendering that makes a grammar reference useful.
Shape (iii) exists because the container criterion cannot reach **payload-less** families at all —
`MEASURED` and `INFERENCE` have no fields, so writing one down is textually identical to using one.

**Two containment rules stop shape (iii) becoming a way to avoid the work.** Both matter to any author
working a mandatory completeness site:

1. At any of `design.md` §2.14's 36 listed sites, an elided payload is a **malformed instance and
   fails** — never a skipped mention. `[PREDICATE-COMPLETE: predicate=… scope=…]` is not shorthand that
   discharges a site; it is a defect at one.
2. The no-unqualified-completeness-word lint is discharged **only by a token with populated fields**, so
   an elided form sitting next to a completeness word does not satisfy the qualifier obligation.

**Prose in a subject artifact naming a payload-less family writes it without brackets** — `` `MEASURED` ``,
not `[MEASURED]`; `` `INFERENCE` ``, not `[INFERENCE]` — because the bracket form is reserved for
instances. This binds the **subject artifacts**, which is where the risk lives: a `map-02` row reading
"platform-conditional rows carry `[MEASURED]`" would create an unfenced instance outside the definition
region, on a row that is not platform-conditional, and the platform-conditional lint would fire on work
that is otherwise correct. Note the asymmetry: inside `§1.4` you are in the exempt region, so the
grammar table below legitimately shows the bracketed form. Elsewhere, prose does not.

**Skipping is per-check, never global.** The identifier-resolution scan skips neither fences nor the
definition region, because a dangling `FLA-*` citation inside a quarantine block is a real defect — see
§1.5 on why an illustrative citation is written `FLA-F-NNN`.

Two further consequences an author needs:

1. **Completeness-qualifier site coverage counts positively, by site** — each of the 36 mandatory sites
   in `design.md` §2.14 must carry a well-formed token at the stated placement (37 site-carried
   instances). Mentions are out of scope by construction rather than by exclusion, and a token found
   outside a listed site and outside a mention shape is routed to §2.14's three-outcome adjudication.
2. **A fenced block containing a notation token is permitted only here in §1, or inside an NFR-5
   quarantine block.** Anywhere else it is a finding. The fence is not a place to hide a live claim.

Every example below is accordingly a mention, and shows the exact string an author types.

#### 1.4.1 The seven families

| # | Family | Literal grammar |
|---|---|---|
| 1 | Absence (NFR-1.2) | `[ABSENT: predicate=<cmd> scope=<path-glob-or-population>]` |
| 2 | Count (NFR-1.3) | `[COUNT n=<int> predicate=<cmd> scope=<path-glob-or-population>]` |
| 3 | Inference (NFR-2) | `[INFERENCE]` prefixing the statement, plus a literal `basis:` clause in the same sentence or its immediate parenthetical |
| 4 | Executed check (NFR-2.1) | `[EXECUTED: <what was run, and why it was permitted>]` |
| 5 | Measured value (FR-12, FR-14.3) | `[MEASURED]` — bare, no payload |
| 6 | Derived value (FR-12, FR-14.3) | `[DERIVED: <what it is derived from; that it was not observed>]` |
| 7 | Predicate-scoped completeness (FR-13, FR-11.1, FR-14.2) | `[PREDICATE-COMPLETE: predicate=<cmd-or-enum> scope=<path-glob-or-population>]` |

In families 1, 2 and 7 the value of `predicate=` and of `scope=` is itself backticked in use, as the
worked examples in §1.4.2 show. Note that family 2 takes **no colon** after the keyword, while
families 1, 4, 6 and 7 do; the forms above are literal in that respect.

Families 5 and 6 are a complementary pair, and one lint rule covers both: `MEASURED` is reserved
for a value read off a real system, and `DERIVED` for a value obtained from documented platform
or library semantics. This feature's evidence base contains **no** measured platform values, so the
`platformdirs`-resolved paths, systemd stderr capture, and the `pythonw` discard behaviour each take
`[DERIVED: …]`.

Families 1, 2 and 7 share the `predicate=` plus `scope=` grammar, both fields backticked, so a single
extractor reads all three.

**One token per target, and adjacent tokens are correct.** A claim that compares the two generations
carries **one well-formed token per target**, and two or more such tokens sitting side by side on a
single line or in a single table cell are the intended construction, not a defect. What is malformed is
a **compound field value inside one token** — a single `scope=` or `predicate=` naming two paths. The
design already names one instance of the multi-token form, `map-04 §5.1`, which carries an `enum:` form
over the named candidate drivers plus a command form over the open scheduler-component claim; the rule
generalises to any paired-target claim, and a per-generation comparison in a subject artifact is such a
claim. A claim written as a target comparison in **prose** rather than with a brace token is a distinct
defect, described in §1.2.

**Why `scope=` is single-valued, which the grammar above states but does not explain.** A multi-valued
field **does not execute as one path**. Given a comma-joined or `and`-joined list, `rg` errors on the
malformed element, **continues**, and returns plausible non-empty output over a **subset** of the
declared scope — so a re-runner compares a real-looking result against the recorded value while having
searched less than the claim asserts, and an absence claim reports zero matches over a scope that was
never reached. The failure is silent in both directions, which is why the rule is a grammar rule rather
than a matter of style. The design closes the hole from the other side: exit status **2**, or any
output on stderr, is a **failed reproduction** — malformed token or unresolved scope — and is never
treated as a result, and a `scope=` or `predicate=` containing a comma or ` and ` is rejected without
being executed at all. A claim spanning two scopes is therefore two adjacent tokens, one per scope, and
any total is a sum shown in the self-check with each addend carrying its own token.

**The one case that split cannot express, and what families 1 and 2 do instead.** The split above
presumes the figure is a **sum** over the scopes. Where it is instead a **cardinality over their
union** — "exactly five of the twenty-four opcodes are exercised by production paths" is five *distinct*
opcodes across three roots, and per-root counts do not sum to it — one token per scope produces three
numbers none of which is the claim, and a comma-joined `scope=` does not execute. So in that case the
predicate names its own paths, staying single-valued and runnable verbatim, and `scope=` names the
population in words. `design.md` §2.14 states the three field-carrying families share one grammar
*deliberately*, so one extractor reads all three, and admits `scope=<path, glob, or population>`; the
same latitude therefore reaches families 1 and 2, and the grammar row above says so. The bound has not
gone anywhere — it has moved into the predicate, which is where a re-runner reads it. What remains
forbidden is the case that has no bound at all: a population phrase over a predicate naming **no** path,
which searches the whole repository while reading as though it were scoped. That is the shape V3's
scope-grammar clause fails, and it is the offence rather than the prose. Family 7 already carries this
construction, and `map-05 §3` explains it for the four scope fields of that artifact; in families 1 and
2 it is carried at `map-02 §3.4` (twice), `map-06 §1.2`, and `map-09 §2` (twice) — listed rather than
counted, since no whitelisted predicate distinguishes a population scope from a path.

#### 1.4.2 Worked examples

Absence — the token stands **in place of** a `file:line` anchor:

```
No queue-based log funnel exists anywhere in the application.
[ABSENT: predicate=`rg -n "QueueHandler|QueueListener"` scope=`software/`]
```

Count — every numeric value in a claim sentence carries an adjacent token. Where a count is a sum
over a per-file table, the token sits on the total row and the table is the derivation:

```
`print()` is the entire observability baseline of the pinned tree.
[COUNT n=76 predicate=`rg -c --glob '*.py' '\bprint\('` scope=`fv2/software/`]
```

Inference — no `INFERENCE` without a `basis:`:

```
[INFERENCE] Records below WARNING on the unconfigured root logger are discarded outright
(basis: stdlib `logging` lastResort semantics, plus the absence of any root handler in production —
[ABSENT: predicate=`rg -n "logging.basicConfig"` scope=`software/` excluding software/tools/]).
```

Executed check — for a claim established by running something rather than by reading:

```
[EXECUTED: replica handler-stack construction under the production configuration, read-only,
no instrument attached]
```

Derived — a value obtained from documented platform or library semantics:

```
On Windows the watchdog's records are discarded in full.
[DERIVED: `pythonw.exe` platform semantics; not observed on a target machine]
```

Measured — the counterpart form, for a value read off a real system. Its shape is shown for
completeness of the grammar; this feature's evidence base contains no such value, so no artifact in
this set emits it:

```
<the property> is <the value read off the running system>. [MEASURED]
```

Predicate-scoped completeness, command form — the token sits on the line directly below the heading
or table caption that introduces the enumeration (the heading line is shown here as a caption rather
than as a live markdown heading, so that this example does not register as a section of this file):

```
(heading) 3.1 Text log sinks
Complete with respect to the predicate and scope below, not asserted exhaustive.
[PREDICATE-COMPLETE: predicate=`rg -n "FileHandler|RotatingFileHandler|StreamHandler" --glob '*.py'` scope=`software/`]
```

Predicate-scoped completeness, `enum:` form — for a population fixed by an enumeration in the
evidence base rather than by a search:

```
[PREDICATE-COMPLETE: predicate=`enum:recon-logging.md §3a, §7c, §7d; recon-fluidics.md §2.7; recon-fluidics-v2.md §9` scope=`fluidics sinks named in the evidence base`]
```

#### 1.4.3 The predicate-complete narrowing, disclosed globally

No population claim in this deliverable is an exhaustiveness claim. Where an artifact says a
population is complete, the claim is: *complete with respect to the stated predicate over the stated
scope, at the revisions recorded in section 2*. A construct the predicate cannot see — a dynamic
attribute lookup, a string-assembled call, a locally modified deployment copy — is outside the claim,
not contradicting it.

**This global disclosure is not sufficient on its own.** A reader who lands directly on `map-05 §3`
must see the qualified promise at the claim itself, without having read this file. So the narrowing is
**repeated inline at each completeness claim**, as a `[PREDICATE-COMPLETE …]` token in the same
greppable style as the other families. The token never lives only here.

**Placement.** The token sits on the line immediately below the heading or table caption that
introduces the enumeration, or — for a prose completeness claim — inside the same sentence, adjacent
to the completeness word.

**Two predicate forms, because completeness here has two provenances.** A `predicate=` holding a
whitelisted read-only command is re-runnable and is re-run by the harness, exactly as for `[ABSENT …]`
and `[COUNT …]`. A `predicate=` beginning `enum:` names evidence-base sections or an anchored
population instead; the harness's command executor skips it, leaving the command whitelist unchanged,
and the set-difference check consumes it. Each mandatory site states which form it takes.

**Mandatory sites are enumerated once, in `design.md` §2.14** — 36 sites carrying 37 token instances,
with `map-04 §5.1` the single site carrying two tokens (an `enum:` form over the four named candidate
drivers plus a command form over the open "any scheduler component" claim). That table also records
the sites which deliberately carry no qualifier because they make no population claim. A site in
neither list is an unadjudicated hit — neither a pass nor a failure — and must be resolved and the
resolution recorded, as exactly one of: the word is not in claim position; or the claim is real over a
discovered population, in which case §2.14's table gains a row; or the claim is real over a population
a requirement itself fixes, in which case it joins the no-qualifier list with its reason.

#### 1.4.4 Command whitelist for `predicate=`

A `predicate=` field may contain a read-only search command drawn only from this list of nine:

`rg`, `grep`, `git grep`, `git ls-files`, `fd`, `ls`, `wc`, `sort`, `uniq`

Nothing that writes, nothing that reaches the network, nothing that executes application code. The
alternative to a command is the `enum:` form of §1.4.2. Where a predicate is a pipeline, **each stage**
is drawn from the list, not merely the first.

**`sort` and `uniq` are in the list because they increase determinism**, which is why they sit in an
otherwise deliberately narrow set: the harness re-executes a predicate and compares its output, and both
commands make that output stable and comparable rather than less so. They are there to serve one
recurring shape. A **distinct-set count** — how many *distinct* opcodes, keys, or identifiers a
population holds — does not reduce to a single number under a bare search, so it takes either a pipeline
(`rg -o <pattern> <path> | sort -u | wc -l`) or an **enumerating** predicate whose output the reader
reduces, with the reduction shown in the self-check. What is not permitted either way is a summed or
de-duplicated figure that no predicate reproduces: `n=` states what the predicate **actually returns**,
so under the enumerate-and-reduce form `n=` is the enumeration count and the reduced figure is derived
in the self-check beside it, never silently substituted for it.

This whitelist is narrower than the set of commands an author or a check script may run while
*gathering* evidence, which additionally admits `git status`, `git rev-parse`, `git hash-object`
(never with `-w`), and `stat`. The distinction is deliberate: a `predicate=` is re-executed
mechanically and its output compared, so it is restricted to commands whose output is a stable,
comparable search result.

#### 1.4.5 Adjudication note for this section

The quantifiers in §1.1–§1.8 ("seven families", "three path roots", "four labels", "the seven banned
synonyms") range over a **fixed, authored** population — the convention set fixed by `design.md`
§2.1–§2.14 and §3 — not over a population discovered by search. They are therefore not
population-completeness claims, which is why this section is not among §2.14's mandatory sites and
carries no `[PREDICATE-COMPLETE …]` token of its own.

### 1.5 Identifier scheme

Three namespaces, all prefixed `FLA-`, all pure sequences with no embedded semantics:

| Namespace | Form | Contents |
|---|---|---|
| Findings | `FLA-F-001` … | one row per finding in `map-07 §2` |
| Unknowns | `FLA-U-001` … | one row per unknown in `map-08 §1` |
| Errata | `FLA-E-001` … | one row per erratum in `map-08 §2` |

Rules:

- **Zero-padded to three digits**, allocated in ascending order at first authoring.
- **Semantically inert.** The number encodes nothing — not severity, not target, not class — so a
  register can be re-sorted or re-grouped without renumbering.
- **Unique within the deliverable**, per namespace. The check is a duplicate scan over each register's
  ID column plus a scan for citations that resolve to no row.
- **Stable and append-only.** An ID is never reassigned. A withdrawn row is not deleted: it keeps its
  ID and gains `Status = withdrawn:<reason>`. This is what lets `map-09`, authored last, append
  findings without disturbing IDs already cited by `map-01`…`map-06`.
- **Downstream citation without quoting.** A later feature cites `FLA-F-NNN` plus the artifact path;
  the register index (§4) makes that discoverable.

The three `…-001` forms in the table above are written as real identifiers deliberately: each is the
first allocation in its namespace and each resolves to a register row once `map-07` and `map-08` exist,
so the ID-resolution scan is satisfied. An **illustrative** citation is written `FLA-F-NNN` instead,
which does not match `FLA-[FUE]-\d{3}` and so never parses as a citation. That distinction matters
because the ID-resolution scan skips neither fenced blocks nor the notation-definition region — a
dangling `FLA-*` inside a quarantine block is a real defect, so an ID scan that skipped fences would
miss it.

`FLA-E-001` is fixed in advance: it is the `scope.md` O8 lineage correction (FR-2.3, named by
NFR-10.1 as the first entry of its class).

**Two key namespaces are deliberately *not* identifier namespaces:** bypass slugs and loss keys.
Both are short lowercase-hyphen slugs used as local join keys inside a single artifact. Promoting
them to `FLA-` namespaces would double the uniqueness- and resolution-checking surface for keys no
downstream feature needs to cite.

**Collection-token protocol.** A subject artifact cannot cite an `FLA-F-###` before the register
allocates it, so during authoring it emits a placeholder instead. Two placeholder forms exist, written
below as specimens under §1.4's token-scope rule — the literal strings an author types, with the
zero-remaining check skipping this fence because a documented grammar is a mention, not a residue:

```
[FINDING: <slug>]
[UNKNOWN: <one-sentence question>]
```

`<slug>` is a short lowercase-hyphen slug naming the finding; `<one-sentence question>` is the open
question, phrased as a question. In use, both sit adjacent to the claim they attach to:

```
`OpenChamberOperations.priming_or_clean_up` raises unconditionally
(`fv2/software/fluidics/open_chamber_operations.py:137-138`) {PINNED} [FINDING: oc-priming-stub]
```

The findings-register task greps the first form across `map-01`…`map-06` and `map-08`, allocates one
`FLA-F-###` per distinct slug, writes the register, then rewrites each placeholder to its identifier.
The same mechanism carries the second form into `map-08`. This is what lets subject artifacts be
authored independently while identifiers stay centrally allocated and stable. `map-09` is authored
after the register exists, so it appends its findings directly and continues the sequence rather than
emitting placeholders.

**After that rewrite pass (Task 9), zero placeholders of either form may remain outside a fenced
block** — a terminal check. The specimens above are exempt by the token-scope rule, and they are the
only permitted residue in the finished deliverable. Writing a literal `FLA-F-###` into a first-wave
artifact is a defect in the other direction: the identifier does not exist yet.

### 1.6 Non-normative quarantine

Remediation, design proposals, and desired end states appear **only** inside this fence (whose own
heading is a live numbered `##` heading in the artifact that carries it — rendered as a caption here
so this example does not register as a section of this file):

```markdown
<!-- NON-NORMATIVE:BEGIN owner=operational-integrity -->
(heading) N. Non-normative — not owned by this feature

Owner: `operational-integrity` (`.specs/features/operational-integrity/requirements.md:139-165`).
Nothing in this block is a requirement, target, or recommendation of this feature.

- Closing the fluidics bypass **would require** … (see `FLA-F-NNN`).
<!-- NON-NORMATIVE:END -->
```

Five rules, each checkable:

1. **At most one fenced block per artifact**, and it is always that artifact's **last** section. It is a
   `##`-level heading, **numbered next in that artifact's own top-level sequence** — an artifact whose
   last numbered section is `§4` gives its block `## 5.` — so the number cannot read as a child of the
   section above it, and the block cannot be mistaken for normative content nested inside one.
2. **`owner=` is exactly one of `operational-integrity` or `deferred-fluidics-remediation`.** The
   second value covers fluidics-correctness remediation, which has no owning feature yet; a block
   using it says so in its own text.
3. **Inside the block: "would require" / "would involve" phrasing.** The word `SHALL` is forbidden
   everywhere in the deliverable except inside a quoted sibling-requirement identifier reference.
4. **Outside the block: no remediation, no patch, no diff hunk, no edit instruction** against any
   file outside `spec-memory/` (FR-21.2).
5. **The block is exempt from §1.8's `_Provenance:` rule.** Provenance for content this feature does not
   own is meaningless — the block cites the owning requirement instead, by identifier and line, which is
   what rule 2's `owner=` and the block's own first line already carry. The provenance count is one line
   per `##` heading with this block subtracted, so the preceding section's provenance line is the last
   line before the fence opens and the block adds none of its own.

### 1.7 What this map is not

- **Not a remediation plan and not prescriptive** (NFR-5). This deliverable describes what the code
  does at the revisions in section 2. It does not say what should be done about it. Anything that
  reads as a proposal belongs in a §1.6 fence or nowhere.
- **Not an owner of sibling work** (NFR-8). A sibling requirement is cited as identifier plus path
  and line — `OI-LOG-001`, `operational-integrity/requirements.md:139-147`. Requirement bodies are
  never copied. Where a table must identify which annotation is under discussion it uses a pointer of
  at most ten words, never the annotation text.
- **Not a pointer to its own evidence** (NFR-9.1). A reconnaissance-report reference may appear in
  exactly two places: a `_Provenance:` line, or a `Source` / `Source item` column of a register. It
  may never be the object of a sentence carrying a required claim — "see the reconnaissance report for
  the valve path" is forbidden; the claim itself must be stated here, with its anchor.

### 1.8 Section numbering, cross-references, and provenance lines

**Numbered headings.** Top-level headings are `## 1. Transport and packet format`; second-level are
`### 1.2 Robustness properties`. Numbering resolves without a markdown renderer and makes reference
resolution a set-membership test against the extracted heading numbers.

**Cross-reference form.** `map-05 §3.2` — artifact stem, space, section glyph, dotted number. This
matches the `§n` idiom already used for the evidence base.

**Provenance lines** (FR-1.3). Every top-level (`##`) section of every **subject** artifact ends with
one line naming the evidence-base sections that section rests on. The example below is indented inside
its fence so that it does not itself count as one of this file's provenance lines; in use the line
begins at column zero:

```
  _Provenance: recon-fluidics-v2.md §5, §9; recon-fluidics.md §2.5._
```

The literal token `_Provenance:` is greppable, so the check counts one such line per `##` heading, and
the line is the last line of the section. Note that this is the one context, alongside a register's
`Source` / `Source item` column, in which a reconnaissance-report filename may appear at all (§1.7).

The rule's scope is the subject artifacts; this index is not a subject artifact, but carries one line
per `##` heading anyway — this one and the line closing section 2 — so that a check applied uniformly
across `map-*.md` finds no gap here.

_Provenance: `design.md` §1.1–§1.3 (artifact set and partitioning), §2.1–§2.14 (conventions), §3
(identifier scheme)._

---

## 2. Evidence basis

Everything in this deliverable is stated as of the three revisions below. They are recorded so that
staleness is detectable: if any one moves, the claims anchored against that tree need re-verification
rather than silent trust.

### 2.1 Revisions

Each SHA was re-derived by a read-only command in this feature's own session and is **not** copied
from `design.md`. The commands were run from the parent-repository root
`/Users/jamie.zaikov/Projects/Squid` (or the noted subdirectory) and their results are recorded in
full at `spec-memory/checks/tree-baseline.md`.

| Tree | Revision | Command used to derive it |
|---|---|---|
| Parent repository (`SQUID-SIDE`) | `7289623335a3053427eea5451610f4314f88e92e`, abbreviated `72896233`, on branch `docs/fluidics-logging-architecture` | `git rev-parse HEAD`; branch by `git branch --show-current` |
| `software/fluidics_v2` submodule pin (`PINNED`) | `79c29140980b1232a0f04fd6915d05c3d5557f84`, abbreviated `79c29140` | `git ls-files -s software/fluidics_v2` — gitlink mode `160000`; cross-checked with `git rev-parse HEAD` inside the checkout |
| Nested `fluidics/` checkout (`SF@HEAD`) | `25ce11b537f4dab49855c54dd2604ad839c1b949`, abbreviated `25ce11b` | `git rev-parse HEAD` run in `fluidics/` |

The feature branch `docs/fluidics-logging-architecture` was created from `master` during scoping
(`scope.md` O4). It was empty when `spec-memory/checks/tree-baseline.md` was captured: its tip was
then identical to `master`'s at `e34dec3dfd9021420436b975bfb21c3076f8537d`, abbreviated `e34dec3d`,
and `git rev-list --count master..HEAD` returned `0`. It now carries **two commits** and that command
returns `2`; `master` is still at `e34dec3d`. Read the branch from the symbolic ref, with
`git branch --show-current` or `git rev-parse --abbrev-ref HEAD`; both return the branch here.

**Why the recorded parent revision moved, and why no claim below moved with it.** The two commits are
this feature's own planning documents being committed to its own branch. The diff between the two
revisions is six paths, listed here rather than quantified: `requirements.md`, `design.md`,
`tasks.md`, `scope.md`, `input-data/README.md` and `spec-memory/README.md`, each under
`.specs/features/fluidics-logging-architecture/`. None of the path roots this map anchors into —
`software/`, `software/fluidics_v2/`, `fluidics/`, `research/`, or a sibling feature's
`requirements.md` (`§1.3`) — appears in that diff, so no `path:line` anchor and no `predicate=` count
in this deliverable resolves differently at `e34dec3d` than at `72896233`. The revision recorded above
is therefore **re-derived, not re-based**: it names the same tree it named before, under the name that
tree now answers to. The superseded SHA is kept here rather than overwritten so the move is auditable,
and `tree-baseline.md` §1 still records `e34dec3d` as the revision at capture — that file is never
re-taken.

[EXECUTED: `git rev-parse HEAD`, `git rev-list --count master..HEAD`, and
`git diff --name-only e34dec3dfd9021420436b975bfb21c3076f8537d..HEAD`, run read-only in the parent
repository during verification, to establish the full scope of the drift before the revision above was
re-derived. The third is an out-of-band adjudication step: it is not on the check whitelist, so no
check runs it and the result is recorded here as content]

Two commands do **not** yield an unambiguous branch under that identity, which is why the derivation is
named explicitly rather than left to the reader:

| Command | Output here |
|---|---|
| `git branch --contains HEAD` | two lines — `* docs/fluidics-logging-architecture` then `  master`. `master` is present, so reading the wrong line yields it |
| `git name-rev --name-only HEAD` | `remotes/origin/master` — resolves the commit to a `master` name outright |

[EXECUTED: the four branch-derivation commands above and in the preceding paragraph, run read-only in
the parent repository, to establish which reliably reports the checked-out branch while the feature
branch is empty]

The label bindings for `PINNED`, `SF@HEAD`, `BOTH` and `SQUID-SIDE` are stated once, in §1.2; the
path prefixes that resolve anchors into each tree are in §1.3. This table records only the revisions.

The two abbreviations in circulation for the pin — `79c2914` from `git rev-parse --short` and
`79c29140` as written in this feature's planning documents — are both prefixes of the same full SHA
above. Anchors use the full SHA or the eight-character form.

### 2.2 Working-tree state

Recorded because the trees are **not** clean, and a claim anchored into a dirty tree is a claim about
the working copy rather than about the commit.

- **Parent repository:** `.gitignore` modified; 31 untracked paths. These comprise the `/sdd-init`
  scaffolding (`.claude/`, `.github/`, `.specs/steering/`, `scripts/git-hooks/`), eight root-level
  `.md` notes, two `.puml` files, `MICROSCOPE_COMMANDS.md`, three sibling feature `requirements.md`
  files, the nested `fluidics/` tree, and this feature's own spec documents. None of it is a
  modification this feature made to tracked parent-repo content.
- **`software/fluidics_v2`:** checked out at the pin and **clean** — `git status --porcelain -uall`
  inside it returns no output. Anchors prefixed `fv2/` therefore describe the pinned commit exactly.
- **`fluidics/`:** **dirty**. Two tracked files modified (`.gitignore`, `README.md`) and an untracked
  `software/server.py`, alongside an untracked `.specs/` tree of its own. `sf/software/server.py` is
  the case that matters: it exists in the working copy but not at commit `25ce11b`, so any claim
  anchored there is a claim about the checkout, and says so at the point of use.

The inherited state of both trees is captured verbatim, with blob hashes for the three root notes and
the three sibling `requirements.md` files, at `spec-memory/checks/tree-baseline.md`. That capture was
taken before any other line of this deliverable was written and is never re-taken.

**The three bullets above describe the tree as inherited, which is what they are for; they are not a
running status.** Two changes have since been made by hands other than this feature's, and both are
recorded rather than folded in. The operator moved the root-level notes into `research/` and extended
`.gitignore` to ignore `research/` and `.claude/`, so those paths dropped out of `git status`
entirely — adjudicated as operator-caused at `spec-memory/checks/tree-baseline.md` §7, with the
three root notes' bytes re-verified unchanged across the move. This feature's own planning documents
were then committed to its branch, which is the drift `§2.1` re-derives above. Neither change touches
a path this map anchors into, and the untracked-path count in the first bullet is the count at
capture.

### 2.3 Evidence sources

| # | Source item | Kind | Role |
|---|---|---|---|
| 1 | `recon-logging.md` | reconnaissance report, this feature's `spec-memory/` | System-wide logging framework, sinks, bypasses, log-derived consumers, concurrency |
| 2 | `recon-fluidics.md` | reconnaissance report, this feature's `spec-memory/` | The `SF@HEAD` fluidics tree and the Squid-side integration surface |
| 3 | `recon-fluidics-v2.md` | reconnaissance report, this feature's `spec-memory/` | The `PINNED` submodule tree |
| 4 | The working tree at the three revisions of §2.1 | direct read plus read-only search | Anchor verification, counts, absence predicates |
| 5 | `scope.md` O1–O8 and D1–D2 | this feature's scoping record | Resolved open questions and recorded discrepancies, including the O8 lineage correction |
| 6 | `.specs/features/operational-integrity/requirements.md`, `.specs/features/scheduler-instrument-api/requirements.md`, `.specs/features/error-recovery/requirements.md` | sibling specifications | Cited by identifier and line only, per §1.7 |
| 7 | `research/Data Flow.md`, `research/Error Recovery.md`, `research/Full Scheduling Stack.md` | root-level design notes, parent repository | Reconciliation subjects for `map-09` |
| 8 | One authorised remote query, recorded by the token below | executed check | Closed the two-tree lineage inference; result recorded as `scope.md` O8 |

Row 8's token, stated once — **unfenced deliberately**, because this is a live instance and not a
specimen. Under §1.4's token-scope rule a fenced token is skipped by every token-extracting check, so
fencing this one would discharge NFR-2.1's executed-check record with a mention instead of an
instance, and it would be invisible to the whole-set totals:

[EXECUTED: read-only `git ls-remote` against both fluidics remotes, user-authorised, single
occurrence, result recorded as `scope.md` O8]

Row 8 is the **only** row of its kind, and the token above holds the single permitted
occurrence of that command anywhere in this deliverable. What it established, per `scope.md` O8: both
remotes carry `refs/heads/main` at the identical commit `25ce11b537f4dab49855c54dd2604ad839c1b949`,
plus four further branches at identical SHAs — which closes the lineage inference and establishes that
the submodule **URL** is not stale, only the pin is. `map-01 §1.4` states the correction and its
consequence.

**That query is spent.** NFR-4.1 forbids any new network query for the remainder of this feature: it
must not be re-run, not to confirm it, not to extend it, and not to check whether a remote has moved
since. Any claim that would need a fresh remote read is instead opened as an unknown in `map-08 §1`.
No live run, simulation, or hardware access is used anywhere in this feature either (NFR-4);
`PINNED`-tree behavioural claims rest on reading and on read-only search over the whitelist of
§1.4.4.

Row 5's O5 records why the `PINNED` tree is readable at all: `software/fluidics_v2/` was an empty,
uninitialised submodule at scoping time, so the scoping decision to map it initially pointed at zero
code. It was populated by initialising the submodule at its recorded pin, leaving the pin unchanged.

_Provenance: `scope.md` O1–O8, D1–D2; the working tree at the revisions of §2.1;
`spec-memory/checks/tree-baseline.md`._

---

## 3. Coverage index — reader question to artifact section

This deliverable exists to answer two reader questions (FR-1.1): **how fluidics control is implemented
and works**, and **how logging is performed system-wide — what logs exist, and what reaches the main
log**. The tables below map each question, broken into the sub-questions a reader actually arrives with,
onto the sections that answer it. References are the `map-NN §x.y` form of §1.8, and each resolves to a
numbered heading that exists; check V6 re-derives that from the headings rather than trusting the table.

Three properties of the index are worth stating, because they determine what a row means. A row names
where an answer **is stated**, not where it is summarised — §1.7's self-containment rule keeps the claim
and its anchor in the cited section, so no row sends a reader onward to a reconnaissance report. Where a
question has a different answer in the two generations, the cited section carries the target attribution
of §1.2 and the index does not restate it. And where the answer to a question is that something does not
exist, the cited section carries the absence predicate, not prose.

### 3.1 Reader question (a) — how fluidics control is implemented and works

| Sub-question | Answered in |
|---|---|
| How a command is framed, encoded, and put on the wire | `map-02 §1.1`, `map-02 §1.2` |
| What the status frame carries, field by field | `map-02 §1.3` |
| What the transport does and does not guarantee, and which claims are host-side only | `map-02 §1.4`, `map-02 §1.5` |
| How a valve is switched, and whether the move is confirmed | `map-02 §2.1`, `map-02 §2.2`, `map-02 §2.3` |
| Which valve classes have no production path | `map-02 §2.4` |
| How the actuation subsystems are commanded, and in which unit systems | `map-02 §3.1`, `map-02 §3.2`, `map-02 §3.5` |
| What the firmware closes a control loop on | `map-02 §3.3` |
| Which opcodes the production path reaches, and which capabilities it does not | `map-02 §3.4` |
| What telemetry is acquired, where each value ends up, and how often it is sampled | `map-02 §4.1`, `map-02 §4.2`, `map-02 §4.3` |
| Sensor initialisation state, and hardware-versus-configuration mismatches | `map-02 §4.4`, `map-02 §4.5` |
| How a sequence is defined, and how the engine executes and aborts one | `map-03 §1.1`, `map-03 §1.2` |
| The operations primitives a sequence dispatches to | `map-03 §1.3` |
| How a fluidics error is classified and propagated | `map-03 §1.4` |
| Schema and format migration between the generations | `map-03 §1.5` |
| Which configuration loads, which keys are read, which entry points exist, and what is deployed | `map-03 §2.1`, `map-03 §2.2`, `map-03 §2.4` |
| What simulation replaces, per component | `map-03 §2.3` |
| The facade's public API and its lifecycle sites | `map-04 §1.1`, `map-04 §1.2` |
| Where fluidics sits inside an acquisition, and how a round relates to a time point | `map-04 §2.1` |
| How the GUI drives fluidics, and what gates the facade into existence | `map-04 §3` |
| State that persists across acquisitions | `map-04 §4` |
| Which drivers, schedulers, or concurrent callers can reach fluidics | `map-04 §5.1`, `map-04 §5.2`, `map-04 §5.3` |

### 3.2 Reader question (b) — how logging is performed, what logs exist, what reaches the main log

| Sub-question | Answered in |
|---|---|
| How logging is configured, and where a sink is created | `map-05 §1.1`, `map-05 §1.2` |
| What a logger name means, and which loggers sit outside the configured hierarchy | `map-05 §1.3`, `map-05 §4.2` |
| What the main log is, and what reaches it | `map-05 §2.1`, `map-05 §2.2` |
| Which sinks exist, and which artifacts are records rather than logs | `map-05 §3.0`, `map-05 §3.1`, `map-05 §3.2`, `map-05 §3.3` |
| What is absent, and what instrumentation is embedded in the log itself | `map-05 §3.4`, `map-05 §3.5` |
| Which output bypasses the framework, by what mechanism, and under which key | `map-05 §4`, `map-05 §4.1` |
| Whether records are structured, and which consumers parse them | `map-05 §5.1`, `map-05 §5.2` |
| Which threads log, what a subprocess inherits, and where sink resolution breaks | `map-05 §6.1`, `map-05 §6.2`, `map-05 §6.3` |
| Which runtime knobs change logging behaviour | `map-05 §6.4` |
| Which fluidics sinks exist, and which of them reach the main log | `map-06 §1.1` |
| The automatic path from fluidics into the main log, and the stream it targets | `map-06 §1.2`, `map-06 §1.3` |
| What observability is lost, whether output can be correlated, and whether a run can be reconstructed | `map-06 §2.1`, `map-06 §2.2`, `map-06 §2.3` |

### 3.3 The headline, the registers, and this deliverable's own discipline

| What the reader is after | Answered in |
|---|---|
| The headline finding, as an anchored abstract | `map-00 §0` |
| The generation divergence in full — lineage, the incompatibility points, the verification, the invariance | `map-01 §1`, `map-01 §2`, `map-01 §3`, `map-01 §4` |
| Defects, dead code, stubs, unfinished paths, and forwarded observations | `map-07 §1`, `map-07 §2`, `map-07 §3` |
| What could not be established, and what the evidence base got wrong | `map-08 §1`, `map-08 §2` |
| How this reconciles against the `operational-integrity` annotations and the three root-level notes | `map-09 §1`, `map-09 §2` |
| Deliverable discipline — the conventions, the notation, the evidence basis | `map-00 §1`, `map-00 §2` |

**Adjudication note for this section.** The three tables range over the ten-artifact set fixed by §1.1
and by FR-1.1, not over a population discovered by search, so this section is not among `design.md`
§2.14's mandatory sites and carries no `[PREDICATE-COMPLETE …]` token of its own — it is the third of
§2.14's three recorded outcomes, a claim over a population a requirement itself fixes. This section also
makes no behavioural claim about either tree, so it carries no target scope line and no claim in it is
left unattributed.

_Provenance: this deliverable's own artifact set as enumerated in §1.1, and the numbered headings of
those ten files; `design.md` §1.2 for this section's shape. No reconnaissance section underlies an index
of section numbers._

---

## 4. Register index

Three identifier namespaces and two slug vocabularies, each with the artifact and section that owns its
rows. This section exists so that a downstream feature can cite a finding, an unknown, an erratum, a
bypass mechanism, or a loss class **by identifier** without opening a subject artifact (FR-1.5, NFR-9).

### 4.1 The three identifier namespaces

| Namespace | Form | Owning artifact and section | What one row asserts |
|---|---|---|---|
| Findings | `FLA-F-###` | `map-07 §2.2`, with the forwarded security observations at `map-07 §3` | A defect, dead path, stub, unfinished path, source conflict, or promoted contradiction, with its class, anchor, target label and severity |
| Unknowns | `FLA-U-###` | `map-08 §1` | A question this feature's read-only method could not close, with its obtainability, disposition, and — where resolved — the evidence that closed it |
| Errata | `FLA-E-###` | `map-08 §2` | A defect in the **evidence base** rather than in the code: `wrong`, `stale`, or `internal-conflict`, each with its correcting anchor |

Row counts as of the revisions of §2.1, each re-derived by the predicate beside it rather than read off
a table of contents:

- The findings register carries **112** rows, so its identifiers run `FLA-F-001` through `FLA-F-112`.
  [COUNT n=112 predicate=`rg -c '^\| .FLA-F-[0-9]{3}.' .specs/features/fluidics-logging-architecture/spec-memory/map-07-findings-register.md` scope=`.specs/features/fluidics-logging-architecture/spec-memory/map-07-findings-register.md`]
- The unknowns register carries **45** rows, `FLA-U-001` through `FLA-U-045`.
  [COUNT n=45 predicate=`rg -c '^\| .FLA-U-[0-9]{3}.' .specs/features/fluidics-logging-architecture/spec-memory/map-08-evidence-registers.md` scope=`.specs/features/fluidics-logging-architecture/spec-memory/map-08-evidence-registers.md`]
- The errata register carries **10** rows, `FLA-E-001` through `FLA-E-010`.
  [COUNT n=10 predicate=`rg -c '^\| .FLA-E-[0-9]{3}.' .specs/features/fluidics-logging-architecture/spec-memory/map-08-evidence-registers.md` scope=`.specs/features/fluidics-logging-architecture/spec-memory/map-08-evidence-registers.md`]

Numbering is dense and ascending within each namespace, and an identifier is never reassigned (§1.5), so
a citation made against this deliverable stays valid as the registers grow.

### 4.2 The two slug vocabularies

Neither is an `FLA-` namespace, for the reason §1.5 gives: both are local join keys inside a single
artifact, and promoting them would double the uniqueness- and resolution-checking surface for keys no
downstream feature needs to cite. They are indexed here because a **join** across them is exactly what a
downstream reader does.

| Vocabulary | Owning artifact and section | Key form | What it joins |
|---|---|---|---|
| Bypass keys | `map-05 §4` | lowercase-hyphen slug, unique within the register | a sink-inventory row that does not reach the main log → the mechanism by which its output escapes the framework |
| Loss keys | `map-06 §2.1` | lowercase-hyphen slug, unique within the register | a class of lost fluidics observability → the anchors where it is lost, and the finding that records it |

### 4.3 Citing this deliverable from a downstream feature

A citation is the identifier plus the artifact path — the identifier alone is not resolvable outside this
directory, and the path alone is not stable against a register that grows. Requirement bodies, register
rows and claim text are cited, never copied (§1.7). An **illustrative** citation is written `FLA-F-NNN`,
which does not match the identifier pattern and so never parses as a live reference; a real citation
carries three digits.

**Adjudication note for this section.** As in §3, the quantifiers here — three namespaces, two slug
vocabularies — range over the convention set fixed by §1.5, not over a discovered population, so this
section is not among `design.md` §2.14's mandatory sites and carries no `[PREDICATE-COMPLETE …]` token.
The three row counts are a different matter: each is a discovered figure and each therefore carries its
own `[COUNT …]` token above.

_Provenance: this deliverable's own registers — `map-07` and `map-08` — and the two key vocabularies of
`map-05` and `map-06`; `design.md` §3 for the identifier scheme and §1.2 for this section's shape._
