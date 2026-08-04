# Design: Fluidics & Logging Architecture Map

<!-- This file is owned by the design-agent. Do not edit manually during SDD workflow. -->

## Overview

This feature is **knowledge-artifacts-only** (`scope.md` O1, requirements Overview). Nothing
downstream writes production code, firmware, or configuration. Consequently this design specifies
**documents, section outlines, table schemas, notations, identifier namespaces, and check
mechanisms** — not modules, classes, or APIs. A "component" below is an artifact, a section, a
schema, or a convention.

The technical approach has four parts:

1. **A partitioned artifact set** of ten markdown files under
   `.specs/features/fluidics-logging-architecture/spec-memory/`, named `map-NN-<topic>.md` so that
   filesystem order equals reading order, with `map-00-index.md` as the FR-1 entry point.
2. **A notation layer** — a small set of literal, greppable tokens (`[ABSENT …]`, `[COUNT …]`,
   `[INFERENCE]`, `[EXECUTED …]`, `[DERIVED …]`, `[MEASURED]`, `[PREDICATE-COMPLETE …]`,
   `{PINNED}`) plus a path-root
   resolution table and an HTML-comment fence for the non-normative quarantine. Every evidence rule
   in NFR-1, NFR-2, NFR-3, NFR-5, and FR-14.3 is expressed as one of these tokens so that the
   validator greps rather than judges.
3. **Append-only, ID-keyed registers** joined to the subject artifacts by three — and only three —
   join keys: `FLA-*` identifiers, short slugs, and `map-NN §x.y` section references. This keeps
   cross-reference density low while making completeness a set-difference computation.
4. **A verification pass** driven by read-only scripts kept at `spec-memory/checks/`, which resolve
   anchors, re-run recorded predicates, validate closed vocabularies, and compute register
   completeness joins. The scripts are `spec-memory` artifacts; they are never repo tooling and are
   never wired into CI.

The evidence base is 2,040 anchored lines across three reconnaissance reports
(`spec-memory/recon-logging.md`, `recon-fluidics.md`, `recon-fluidics-v2.md`). This design does not
restate their content; it specifies where each subject lands, what shape it takes, and how each
*Verification* clause in `requirements.md` is exercised. Requirements are referenced by identifier
only.

Terminology used below:

| Term | Meaning in this design |
|---|---|
| **the deliverable** / **the artifact set** | exactly the files matching `spec-memory/map-*.md` |
| **supporting artifacts** | `spec-memory/checks/*` and `spec-memory/verification-report.md` — subject to NFR-7 but *not* part of the deliverable set |
| **subject artifact** | `map-01` … `map-06`, `map-09` — prose plus local tables |
| **register artifact** | `map-07`, `map-08` — ID-keyed, append-only |

---

## Architecture

### 1. Artifact map

#### 1.1 The set, with purpose, coverage, and size

Sizes are authoring targets in lines, not requirements. Total ≈ **2,830 lines** of deliverable
against 2,040 lines of evidence — expansion is expected because registers and inventories restate
anchored facts in tabular form, and NFR-9.1 forbids deferring a required claim to a recon report.

| # | Artifact | Purpose | Satisfies | Size |
|---|---|---|---|---|
| 0 | `map-00-index.md` | Entry point. Headline abstract, conventions, labels, path roots, identifier scheme, evidence basis, reader-question coverage index, artifact index, register index. | FR-1, FR-1.1, FR-1.2, FR-1.4, FR-1.5, FR-1.6, NFR-1.x/NFR-2.x definitions, NFR-3, NFR-4.1, NFR-5 fence definition, NFR-7, NFR-9 | ~220 |
| 1 | `map-01-divergence.md` | The headline finding: two-tree lineage, the five-way facade incompatibility, the four-point PINNED verification, logging-gap invariance, and the `scope.md` O8 lineage correction. | FR-2, FR-2.1, FR-2.2, FR-2.3, FR-3, FR-3.1, FR-3.2, FR-3.3, FR-3.4, FR-4, FR-4.1, NFR-3.1 | ~340 |
| 2 | `map-02-fluidics-device-layer.md` | Wire and device layer: transport and packet format, valve switching, actuation (syringe / disc / closed-loop / temperature), telemetry acquisition and disposition. | FR-5, FR-5.1, FR-5.2, FR-6, FR-6.1, FR-6.2, FR-7, FR-7.1, FR-7.2, FR-7.3, FR-8, FR-8.1, FR-8.2, FR-8.3, FR-8.4 | ~480 |
| 3 | `map-03-fluidics-orchestration.md` | Orchestration layer: sequence/protocol execution, operations primitives, error taxonomy, schema migration, configuration surface, gates, entry points, simulation. | FR-9, FR-9.1, FR-9.2, FR-9.3, FR-10, FR-10.1, FR-10.2 | ~300 |
| 4 | `map-04-squid-integration.md` | Squid-side integration: facade API and lifecycle, acquisition-loop coupling, GUI wiring, cross-boundary state defects, reach of other drivers and schedulers. | FR-19, FR-19.1, FR-19.2, FR-19.3, FR-20, FR-20.1, FR-20.2 | ~300 |
| 5 | `map-05-system-logging.md` | System-wide logging: framework and configuration, the main log, the full sink inventory, the bypass register, structured-versus-unstructured and log-derived consumers, concurrency and the runtime knob surface. | FR-11, FR-11.1, FR-11.2, FR-12, FR-12.1, FR-13, FR-13.1, FR-13.2, FR-13.3, FR-14, FR-14.1, FR-14.2, FR-14.3, FR-15, FR-15.1, FR-16, FR-16.1, FR-16.2 | ~470 |
| 6 | `map-06-fluidics-observability.md` | The intersection: fluidics-specific sink inventory with main-log reachability, the bridge's single path into the main log, the stream-destination mismatch, the register of lost observability. | FR-17, FR-17.1, FR-17.2, FR-18, FR-18.1, FR-18.2 | ~220 |
| 7 | `map-07-findings-register.md` | Findings register: defects, dead code, stubs, unfinished paths, forwarded security observations, source conflicts, promoted contradictions. Append-only. | FR-21, FR-21.1, FR-21.2, FR-21.3, FR-21.4 | ~180 |
| 8 | `map-08-evidence-registers.md` | Registers *about the evidence base*: the unknowns register and the errata register. Append-only. | FR-22, FR-22.1, FR-22.2, FR-22.3, NFR-6, NFR-10.1 | ~140 |
| 9 | `map-09-reconciliation.md` | Reconciliation against `operational-integrity` OI-LOG-001…004 and against the three root-level notes, including the auditable overlap-triage table. | FR-23, FR-23.1, FR-23.2, FR-23.3, FR-24, FR-24.1, FR-24.2, NFR-8 | ~180 |

Naming rule: the deliverable set is **exactly** `spec-memory/map-*.md`. This is load-bearing — it
gives every discipline check (FR-21.2, FR-23.3, NFR-4.1, NFR-5, NFR-7) a mechanically enumerable
scope, and it separates the deliverable from the `recon-*.md` inputs and the `checks/` scripts
living in the same directory.

#### 1.2 The entry point in detail (`map-00-index.md`)

Section order is normative, because FR-1.2 and NFR-3.1 are ordering requirements.

```
# Fluidics & Logging Architecture Map — Index

## 0. Headline finding (read first)
    8–10 bullets: generation divergence; the facade's import-time-vs-runtime split;
    the two non-mechanical incompatibilities; logging-gap invariance across generations;
    the scope.md O8 lineage correction. Every bullet carries an anchor or an in-place
    [INFERENCE] + basis (NFR-2.2). Each bullet ends with `→ map-01 §x`.
## 1. How to read this map
    1.1 Reading order and artifact index (file, purpose, section list)
    1.2 Target labels PINNED / SF@HEAD / BOTH / SQUID-SIDE, each bound to a commit or path,
        plus the banned-synonym list (FR-1.4)
    1.3 Path roots and anchor form (NFR-1, NFR-1.1)
    1.4 Evidence notation: [ABSENT], [COUNT], [INFERENCE], [EXECUTED], [DERIVED], [MEASURED],
        [PREDICATE-COMPLETE]; and the predicate-completeness caveat, stated globally here and
        repeated inline at every completeness claim per §2.14 (see R3)
    1.5 Identifier scheme FLA-F / FLA-U / FLA-E, slugs, and §-references (FR-1.5, NFR-9)
    1.6 The non-normative quarantine fence and its permitted owner values (NFR-5)
    1.7 What this map is not: no remediation, no prescription, sibling ownership (NFR-5, NFR-8)
## 2. Evidence basis (FR-1.6)
    parent-repo commit, submodule pin commit, fluidics/ tip commit; working-tree state notes
    (fluidics/ dirty — untracked server.py) so staleness is detectable; evidence-source list
    naming the three recon reports, the working tree, and exactly one authorised `git ls-remote`
    recorded as [EXECUTED …] citing scope.md O8 (NFR-4.1); cross-link to map-01 §1.3 (FR-2.2)
## 3. Coverage index — reader question to artifact section (FR-1.1)
    (a) how fluidics control is implemented and works  → map-02 §1–§4, map-03 §1–§2, map-04 §1–§5
    (b) how logging is performed system-wide           → map-05 §1–§6, map-06 §1–§2
    headline — generation divergence                   → map-00 §0, map-01 §1–§4
    findings, unknowns, errata, reconciliation         → map-07 §2–§3, map-08 §1–§2, map-09 §1–§2
    deliverable discipline                             → map-00 §1–§2
## 4. Register index
    pointers to the FLA-F / FLA-U / FLA-E namespaces and the slug tables, so a downstream feature
    can cite by identifier without opening a subject artifact (FR-1.5, NFR-9)
```

FR-1.2 is satisfied twice over: the divergence appears **as §0 of the entry point itself** (an
anchored abstract, not a pointer), and the divergence artifact is first in the reading order, ahead
of every fluidics control-path artifact. NFR-3.1 is satisfied additionally by the target label being
a structural column or scope line in every subject artifact rather than a trailing comparison
section.

#### 1.3 Partitioning decisions and their justification

**Why ten artifacts and not one.** A single file holding ~2,800 lines and ten register tables is
unnavigable, and it makes every check a whole-file scan. A finer split (one artifact per FR) would
make cross-references dominate: the join surface grows roughly with the square of the artifact
count, and NFR-9.1 already forbids the compensating move of deferring content elsewhere.

**Why the subject split falls where it does.** Reader question (a) is too large for one artifact —
FR-5 alone needs a 30-row byte-offset field map plus six subjects across two generations. It splits
at the seam the code itself has: the device/wire layer (`controller.py`, `selector_valve.py`,
`syringe_pump.py`, `disc_pump.py`, `temperature_controller.py`) versus the orchestration layer
(`experiment_worker.py`, the two operations modules, config and entry points) versus the Squid-side
bridge and its callers. Each of the three is authorable independently once the conventions exist.

**Why the divergence is a separate artifact with an abstract in the index.** FR-2/FR-3/FR-4 carry
~340 lines of tables (five incompatibility points with two anchors each, a four-point verification,
a generation comparison, a field-level migration cross-reference). Placing that body in the entry
point would push the FR-1.1 coverage index below the fold and destroy the index's usefulness.
Placing only a pointer would weaken FR-1.2 and NFR-3.1 to a mere ordering claim. The
abstract-plus-artifact arrangement satisfies both readings.

**Why the registers are two artifacts, not one or four.** `map-07` (findings) and `map-08` (unknowns
plus errata) split along a **dependency** seam, not a topical one. Unknowns and errata depend only
on the evidence base and on `scope.md` O5/O7/O8, so they are authorable in the first wave in
parallel with everything else. The findings register depends on every subject artifact, because
findings are discovered during authoring. Keeping unknowns and errata together is right because both
are statements *about* the evidence base rather than about the code, they share the same source-item
citation mechanism, and NFR-10.1's first entry is an erratum whose companion is an unknown
disposition.

**Why the sink / telemetry / bypass / lost-observability tables stay in their subject artifacts.**
FR-13, FR-14, FR-8, FR-17, and FR-18 are called inventories or registers, but each one's
completeness check is a *local join*: FR-14's verification is "every FR-13 row marked No has a
bypass entry", and FR-18's is "every loss class in two named recon sections appears". Co-locating
each pair makes those checks single-file operations and keeps the prose adjacent to the evidence it
summarises. Only the three genuinely cross-cutting, downstream-citable registers (findings,
unknowns, errata) are centralised.

---

### 2. Conventions — the mechanically checkable notation layer

Every convention below has a literal form. These are what the validator greps for.

#### 2.1 Path roots and anchors (NFR-1, NFR-1.1)

Three path roots, declared once in `map-00 §1.3` as a resolution table:

| Prefix | Resolves to | Example anchor |
|---|---|---|
| *(none)* | parent repository root | `` `software/squid/logging.py:196-198` `` |
| `fv2/` | `software/fluidics_v2/` — the PINNED tree root | `` `fv2/software/fluidics/control/controller.py:192-198` `` |
| `sf/` | `fluidics/` — the SF@HEAD tree root, which contains both `software/` and `firmware/` | `` `sf/firmware/controller_teensy41.ino:868-901` `` |

Anchor form: a backticked `path:line` or `path:line-line`. **A bare filename is never an anchor for
a behavioural claim** (NFR-1.1). Where a claim concerns a whole file's structure rather than its
behaviour — a module-inventory row, say — the row instead carries a `[COUNT …]` token for the line
count or the anchor of the file's first definition.

Rationale for the prefixes: the recon reports use three mutually inconsistent path conventions for
the two fluidics trees (`recon-fluidics.md` writes `fluidics/…` and `fluidics_v2@79c2914 …`;
`recon-fluidics-v2.md` writes paths relative to `software/fluidics_v2/software/`). Without one
declared mapping, anchors cannot be resolved mechanically and the same file appears under three
spellings, which breaks both anchor checking and internal-consistency checking.

#### 2.2 Absence claims (NFR-1.2)

```
No queue-based log funnel exists anywhere in the application.
[ABSENT: predicate=`rg -n "QueueHandler|QueueListener"` scope=`software/`]
```

Rule: an absence claim carries an `[ABSENT …]` token *in place of* a `file:line` anchor, and the
token contains both `predicate=` (a literal read-only search command or regex) and `scope=` (a path
or glob). Permitted predicate commands: `rg`, `grep`, `git grep`, `git ls-files`, `fd`, `ls`, `wc`, `sort`, `uniq` — nine. `sort` and `uniq` are admitted deliberately despite the whitelist otherwise staying narrow: V3 re-executes predicates and needs stable comparable output, and these two *increase* determinism rather than reducing it. They matter because NFR-1.3 requires the **claimed** number to be reproducible — with an enumerate-and-reduce predicate, `n=` is the enumeration count while the distinct figure the sentence asserts has no predicate at all. Enumerate-and-reduce stays valid as a fallback where a pipeline would be unwieldy, provided `n=` matches what the predicate actually returns. **V3 validates every stage of a pipeline against this whitelist, not merely the first.**
Nothing that writes, fetches, or executes application code.

#### 2.3 Counts (NFR-1.3)

```
`print()` is the entire observability baseline of the pinned tree.
[COUNT n=76 predicate=`rg -c --glob '*.py' '\bprint\('` scope=`fv2/software/`]
```

Rule: every numeric count in a claim sentence carries an adjacent `[COUNT …]` token with `n=`,
`predicate=`, and `scope=`. Where a count is a sum over a per-file table, the token sits on the
total row and the table is the derivation.

#### 2.4 Inference (NFR-2)

```
[INFERENCE] Records below WARNING on the unconfigured root logger are discarded outright
(basis: stdlib `logging` lastResort semantics, plus the absence of any root handler in production —
[ABSENT: predicate=`rg -n "logging.basicConfig"` scope=`software/` excluding software/tools/]).
```

Rule: the token `[INFERENCE]` prefixes the statement, and the same sentence or its immediate
parenthetical contains a literal `basis:` clause naming what the inference derives from. No
`[INFERENCE]` without `basis:`.

#### 2.5 Executed checks (NFR-2.1)

```
[EXECUTED: read-only `git ls-remote` against both fluidics remotes, user-authorised, single
occurrence, result recorded as `scope.md` O8]
```

Rule: any claim established by running something rather than reading carries `[EXECUTED: …]`
describing what was run. The evidence base contains three classes to carry forward: the
`git ls-remote` (`scope.md` O8), the replica handler-stack run (`recon-logging.md` §6), and the
`enumerate(DataFrame)` and `git merge-base` checks (`recon-fluidics.md` §1.3b, §1.1). NFR-4.1 is
checked by asserting the deliverable contains exactly one `git ls-remote` occurrence and no other
network-tool token.

#### 2.6 Measured versus derived (FR-12, FR-14.3)

```
On Windows the watchdog's records are discarded in full.
[DERIVED: `pythonw.exe` platform semantics; not observed on a target machine]
```

`[MEASURED]` is reserved for a value read off a real system. The evidence base contains **no**
measured platform values, so the `platformdirs`-resolved paths (FR-12), systemd stderr capture, and
`pythonw` discard (FR-14.3) all take `[DERIVED: …]`. One token pair serves FR-12's
"convention-derived or measured" clause and FR-14.3's "measured or derived" clause; consolidating
them means one lint rule covers both.

#### 2.7 Target labels (NFR-3, NFR-3.1, FR-1.4)

Two accepted forms:

- **Section-level scope**, as the first line under a heading: `**Target scope: PINNED.**` — every
  claim in that section inherits it.
- **Claim-level**, a brace token in the sentence, or a `Target` table column:
  `Every valve move is fire-and-forget {PINNED}; the move is confirmed by readback {SF@HEAD}.`

Allowed values: `PINNED`, `SF@HEAD`, `BOTH`, `SQUID-SIDE`. Brace form avoids collision with the
bracket evidence tokens and is trivially greppable.

Banned synonyms (FR-1.4): "the pin", "the old tree", "the sibling tree", "upstream", "HEAD", "v2",
"the new tree" may appear in prose but **never as a target attribution**. Attribution is only ever a
brace token, a scope line, or a `Target` column.

#### 2.8 Provenance lines (FR-1.3)

Every top-level (`##`) section of every subject artifact ends with one line:

```
_Provenance: recon-fluidics-v2.md §5, §9; recon-fluidics.md §2.5._
```

The literal token `_Provenance:` is greppable, so the check counts one provenance line per `##`
heading.

#### 2.9 Section numbering and cross-references (NFR-9)

Headings are numbered — `## 1. Transport and packet format`, `### 1.2 Robustness properties` — and
cross-references are written `map-05 §3.2`. This resolves without a markdown renderer, matches the
`recon-*.md §n` idiom already in use, and makes reference resolution a set-membership test against
the extracted heading numbers.

#### 2.10 Collection tokens for findings and unknowns

Subject artifacts cannot cite an `FLA-F-###` before the register allocates it, so during authoring
they emit placeholders:

```
`OpenChamberOperations.priming_or_clean_up` raises unconditionally
(`fv2/software/fluidics/open_chamber_operations.py:137-138`) {PINNED} [FINDING: oc-priming-stub]
[UNKNOWN: whether any deployment enables the measurement CSV via a locally modified copy]
```

The findings-register task greps `[FINDING: <slug>]` across `map-01`…`map-06` and `map-08` — every Wave 1 artifact — allocates
one `FLA-F-###` per distinct slug, writes the register, then rewrites each token to its identifier. `map-09` is Wave 3, authored after the register exists, so it appends its findings directly and continues the sequence rather than emitting slugs for this pass.
Same mechanism for `[UNKNOWN: …]` into `map-08`. This is what lets the subject artifacts be authored
in parallel while identifiers stay centrally allocated and stable. After the rewrite pass, zero
`[FINDING:` / `[UNKNOWN:` tokens may remain — a terminal check.

#### 2.11 The non-normative quarantine (NFR-5)

Remediation, design proposals, and desired end states appear **only** inside this fence:

```markdown
<!-- NON-NORMATIVE:BEGIN owner=operational-integrity -->
## N. Non-normative — not owned by this feature

Owner: `operational-integrity` (`.specs/features/operational-integrity/requirements.md:139-165`).
Nothing in this block is a requirement, target, or recommendation of this feature.

- Closing the fluidics bypass **would require** … (see `FLA-F-012`).
<!-- NON-NORMATIVE:END -->
```

Rules, all checkable:

1. At most one fenced block per artifact, and it is always that artifact's **last** section.
2. `owner=` is exactly one of `operational-integrity` or `deferred-fluidics-remediation`. The second
   value covers fluidics-correctness remediation, which has no owning feature yet; the block text
   says so explicitly.
3. Inside the block: "would require" / "would involve" phrasing. The word `SHALL` is forbidden
   everywhere in the deliverable except inside a quoted sibling-requirement identifier reference.
4. Outside the block: no remediation, no patch, no diff hunk, no edit instruction against any file
   outside `spec-memory/` (FR-21.2).

The three requirements that depend on this boundary land as follows. FR-3.4's "work implied by
repointing" and FR-2.3's "what re-pinning would involve" both go in `map-01`'s fenced block under
`owner=deferred-fluidics-remediation`. FR-21.2 is enforced by the diff-hunk and edit-instruction
lints over the whole set. FR-2.3's stronger demand — that no artifact assert the submodule *URL*
must change — is enforced by the propagation ban on `FLA-E-001` (§4.3) plus check V9(e).

#### 2.12 Self-containment rule (NFR-9.1)

A `recon-*.md` reference may appear in exactly two places: a `_Provenance:` line, or a `Source` /
`Source item` column of a register. It may never be the object of a sentence carrying a required
claim — "see `recon-fluidics.md` §2.3 for the valve path" is forbidden; the claim must be stated.
Lint: flag any occurrence of `recon-` outside those two contexts.

#### 2.13 Sibling-specification citation rule (NFR-8)

Sibling requirements are cited as identifier plus path and line — `OI-LOG-001`,
`operational-integrity/requirements.md:139-147`. Requirement bodies are never copied. Where a table
must identify which annotation is under discussion, it uses a pointer of at most ten words, never
the annotation text.

#### 2.14 Inline completeness qualifier (R3, FR-13, FR-11.1, FR-14.2, and every other completeness claim)

`map-00 §1.4` discloses the predicate-complete narrowing globally. That disclosure is **not
sufficient on its own**: a reader who lands directly on `map-05 §3` must see the qualified promise
at the claim, without having read `map-00` and without opening this design. So every completeness
claim also carries the narrowing **inline**, as a token in the same greppable style as §2.2–§2.6.

Literal form:

```
[PREDICATE-COMPLETE: predicate=`<read-only command>|enum:<source enumeration>` scope=`<path, glob, or population>`]
```

The field grammar is deliberately identical to `[ABSENT …]` and `[COUNT …]` — `predicate=` plus
`scope=`, both backticked — so one extractor reads all three token families.

Example, search-derived population (the token sits directly under the table caption):

```
### 3.1 Text log sinks
Complete with respect to the predicate and scope below, not asserted exhaustive.
[PREDICATE-COMPLETE: predicate=`rg -n "FileHandler|RotatingFileHandler|StreamHandler" --glob '*.py'` scope=`software/`]
```

Example, enumeration-derived population:

```
[PREDICATE-COMPLETE: predicate=`enum:recon-logging.md §3a, §7c, §7d; recon-fluidics.md §2.7; recon-fluidics-v2.md §9` scope=`fluidics sinks named in the evidence base`]
```

Two predicate forms exist because completeness here has two provenances. A `predicate=` holding a
whitelisted read-only command is re-run by V3, exactly as for `[ABSENT …]` and `[COUNT …]`. A
`predicate=` beginning `enum:` names evidence-base sections or an anchored population instead; V3's
executor skips it (so the command whitelist is unchanged) and V5 computes the set-difference. Every
site below states which form it takes.

**Placement.** The token sits on the line immediately below the heading or table caption that
introduces the enumeration, or — for a prose completeness claim — inside the same sentence, adjacent
to the completeness word. It never lives only in `map-00`.

**Mandatory sites.** Exhaustive against the Requirement Traceability table below: every row whose
satisfaction rests on a *population-completeness* claim — an "every X", "complete inventory",
"the exact set", "only callers", or "sole" claim over a population that is **discovered** rather
than fixed by the requirement itself — appears here.

| Site | Requirement | Population claimed complete | Predicate form |
|---|---|---|---|
| `map-02 §1.3` | FR-5 | status-frame fields, field-by-field | command (decoder read + `rg` over the decode function) |
| `map-02 §2.4` | FR-6.2 | the *only* callers of each wrapper-less or caller-less valve class | command |
| `map-02 §3.4` | FR-7.2 | the exact opcode set exercised by production paths; the *only* callers of each unreachable capability | command |
| `map-02 §4.1` | FR-8 | every telemetry value the stack acquires | command |
| `map-02 §4.2` | FR-8.1 | the host-side call sites that drive sampling | command |
| `map-02 §4.3` | FR-8.2 | every mechanism by which telemetry can be persisted | command |
| `map-03 §1.1` | FR-9 | the sequence-schema field set per generation (FR-9.3's migration mapping in `§1.5` inherits this row's token) | command |
| `map-03 §1.3` | FR-9.1 | the primitives offered by each operations class | command (scoped to the class bodies) |
| `map-03 §2.1` | FR-10 | every entry point that can start fluidics | command |
| `map-03 §2.2` | FR-10.1 | the declared config keys no code reads | command |
| `map-03 §2.3` | FR-10 | the per-component simulation classes | command |
| `map-04 §1.1` | FR-19 | the facade's public method set | command (scoped to the facade class) |
| `map-04 §3` | FR-19.2 | the GUI widgets that drive fluidics and the actions each exposes | command |
| `map-04 §5.1` | FR-20 | the candidate drivers of the instrument | `enum:` (four named candidates) **and** command for "any scheduler component" — **two tokens at this one site** |
| `map-04 §5.2` | FR-20.1 | the scheduler components named by sibling specs and root notes | `enum:` |
| `map-05 §1.1` | FR-11 | every handler class and filter defined | command |
| `map-05 §1.2` | FR-11.1 | the configuring call sites (FR-11.1's own "predicate that establishes completeness") | command |
| `map-05 §1.3` | FR-11.2 | the logger-naming conventions in use | command |
| `map-05 §2.1` | FR-12 | that exactly one file is the main log | command (handler-creating sites) |
| `map-05 §2.2` | FR-12.1 | the classes of record that reach the main log | command |
| `map-05 §3.1` | FR-13 | the text-log-sink partition of the sink inventory | command |
| `map-05 §3.2` | FR-13 | the structured-record-artifact partition of the sink inventory | command |
| `map-05 §3.3` | FR-13 | the user-initiated-export partition of the sink inventory | command |
| `map-05 §3.5` | FR-13.3 | the producers of log-embedded instrumentation | command |
| `map-05 §4` | FR-14 | every path whose output does not reach the main log | command, plus the V5 join from `§3` |
| `map-05 §4.2` | FR-14.2 | the modules creating a logger outside the configured hierarchy | command (the existing `[COUNT …]` header predicate) |
| `map-05 §5.2` | FR-15 | every consumer that derives data by parsing log text | command |
| `map-05 §6.1` | FR-16 | the threads that log | command |
| `map-05 §6.4` | FR-16.2 | every runtime knob that changes logging behaviour | command |
| `map-06 §1.1` | FR-17 | every fluidics sink named anywhere in the evidence base | `enum:` |
| `map-06 §1.2` | FR-17.1 | the *sole* assigning site, and the number and identity of the message sites using the callback | command |
| `map-06 §2.1` | FR-18 | every loss class in the two named recon sections | `enum:` |
| `map-06 §2.2` | FR-18.1 | the internal correlation identifiers that exist without being emitted | command |
| `map-06 §2.3` | FR-18.2 | the omitted-parameter enumeration | command |
| `map-08 §1` | FR-22 | the unknowns carried forward from the three source sections (baseline 26) | `enum:` |
| `map-09 §2` | FR-24 | every H1–H3 heading of the three root notes, recorded in the triage table | command (`rg -n '^#{1,3} '`) |

That is **36 sites** and **37 token instances**. A *site* is one heading or table caption — one row
of the table above — so the site count is the row count, and every site carries exactly one token
save one: `map-04 §5.1` carries two, because the token grammar admits a single `predicate=` while
FR-20's population needs both an `enum:` form over the four named candidate drivers and a command
form over the open "any scheduler component" claim. That is the **only** site/instance divergence.
FR-13's three partition captions are three *sites* with one token each — not one site with three
tokens — since each partition table has its own caption, its own population, and its own scope
(§4.4); FR-13's word is "complete", so each of the three captions must carry the qualifier. Per
artifact: `map-02` 6, `map-03` 5, `map-04` 4 sites / 5 instances, `map-05` 14, `map-06` 5,
`map-08` 1, `map-09` 1.

**Sites that deliberately carry no qualifier, because they make no completeness claim.** Recorded so
the site list above is auditable as exhaustive rather than merely long: `map-05 §3.4` (FR-13.2 is
explicitly "including but not limited to" — each row is already an `[ABSENT …]` claim, and the
section states in one line that the class list is open); `map-07 §2` (FR-21's population is the
defects *encountered*, so the register asserts no completeness — the same reason it may be appended
to in Wave 3); `map-05 §6.3` (FR-16.1), `map-04 §4` (FR-19.3), `map-02 §4.5` (FR-8.4) and
`map-08 §2` (errata are opened as found); and the fixed-population enumerations whose members the
requirements themselves name — `map-01 §2` (five incompatibility points), `map-01 §3` (four
verification points), `map-01 §4.1` (three named measures, each already `[COUNT …]`),
`map-02 §3.1` (four actuation subsystems), `map-02 §2.1`–`§2.3` (two valve classes), the seven
main-log attributes listed in `map-05 §2.1` (as distinct from that section's single-main-log
uniqueness claim, which is a mandatory site above), and `map-09 §1` (four `OI-LOG-*` rows).
Completing `map-02` **as adjudicated to date.** This list and the mandatory table are a record of
sites **already adjudicated — not a claim that the two together partition any artifact's sections**,
which the design cannot assert: sections are created while authoring, so the population is discovered,
and §2.14's own discipline forbids a completeness claim over a discovered population without a
predicate. An author who creates a section named in neither list is *following* this section, not
departing from it; the three-outcome rule below is what covers the remainder, and a resolution recorded
under it is as authoritative as a row here. `map-02 §1.4` (FR-5.1's properties are named-but-open —
"including" — and the obligation is per row, an anchor plus a consequence, not a population claim);
`map-02 §1.5` (FR-5.2's population is the claims *this map* makes, fixed by authoring rather than
discovered); `map-02 §3.2` (FR-7.1's three unit systems are named by the requirement); `map-02 §3.5`
(FR-7.3's verification names three subjects); `map-02 §4.4` (FR-8.3 is a per-sensor classification over
the sensor set `§4.1` already enumerates, so completeness is inherited from that site's token rather
than re-asserted); and, added during authoring, `map-02 §1.1` and `§1.2` (FR-5's six subjects need two
sections beyond `§1.3`–`§1.5` — framing and encoding with link parameters, then the interaction model
and command layout — each a per-subject anchored statement over no discovered population) and
`map-02 §3.3` (FR-7's fourth subsystem, the firmware closed-loop controllers, likewise per-subject).

**A site in neither list is an unadjudicated hit — not a pass, not a failure.** V4(k2) is
non-advisory, so a completeness word firing at a site named in neither list must be resolved, and the
resolution recorded in `verification-report.md`, as exactly one of three outcomes: the word is not in
claim position (a false positive, recorded as such); or the claim is real over a **discovered**
population, in which case §2.14's mandatory table gains a row and its totals increment — the table is
authoritative but not frozen; or the claim is real over a population the requirement itself fixes, in
which case the site joins the list above with its reason. Waving the hit through, or silencing it by
deleting the word, is forbidden. This is what gives (k2) an adjudication path without making every
uncatalogued section a mandatory site.

---

### 3. Identifier scheme (FR-1.5, NFR-9)

Three namespaces, all prefixed `FLA-` (the feature's initials), all pure sequences with no embedded
semantics:

| Namespace | Form | Contents |
|---|---|---|
| Findings | `FLA-F-001` … | one row per finding in `map-07 §2` |
| Unknowns | `FLA-U-001` … | one row per unknown in `map-08 §1` |
| Errata | `FLA-E-001` … | one row per erratum in `map-08 §2` |

Rules:

- **Zero-padded to three digits**, allocated in ascending order at first authoring.
- **Semantically inert.** The number encodes nothing — not severity, not target, not class — so the
  register can be re-sorted or re-grouped without renumbering.
- **Unique within the deliverable** per namespace. The check is a duplicate scan over each register's
  ID column plus a scan for citations that resolve to no row.
- **Stable and append-only.** An ID is never reassigned. A withdrawn row is not deleted; it keeps its
  ID and gains `Status = withdrawn:<reason>`. This is what lets `map-09`, authored last, append
  findings without disturbing IDs already cited by `map-01`…`map-06`.
- **Downstream citation without quoting**: a later feature writes `FLA-F-017` plus the artifact path.
  `map-00 §4` is the register index that makes this discoverable.

`FLA-E-001` is fixed by requirements: the `scope.md` O8 lineage correction demanded by FR-2.3 and
named by NFR-10.1 as the first entry of its class.

A fourth key namespace exists and is deliberately *not* an ID namespace: **bypass slugs** (§4.6) and
**loss keys** (§4.9) are short lowercase-hyphen slugs used as local join keys. Adding two more
`FLA-` namespaces would double the uniqueness and resolution checking surface for keys no downstream
feature needs to cite.

---

### 4. Register and table schemas

Every column is specified with meaning and, where closed, its full vocabulary. "No blanks" means the
column is validated non-empty for every row. `—` is the literal not-applicable marker and counts as
populated only where explicitly allowed.

#### 4.1 Findings register — `map-07 §2` (FR-21, FR-21.1–21.4)

| Column | Meaning | Allowed values / rules |
|---|---|---|
| `ID` | stable identifier | `FLA-F-###`, unique, no blanks |
| `Title` | ≤ 12-word noun phrase | free text, no blanks |
| `Class` | classification | closed vocabulary below; exactly one value; no blanks |
| `Target` | generation attribution (FR-21.4) | exactly one of `PINNED`, `SF@HEAD`, `BOTH`, `SQUID-SIDE`; no blanks |
| `Anchor` | primary evidence | an anchor per §2.1, or an `[ABSENT …]` token where the finding *is* an absence; no blanks |
| `Consequence` | observable consequence | free text, **no blanks**, must state an observable effect; may carry `[INFERENCE]` + `basis:` |
| `Severity` | optional ordering aid | `high` \| `medium` \| `low` \| `—`; **never a substitute for `Consequence`** — this is how FR-21's "no entry classified by severity alone" is enforced |
| `Verification` | how the finding was established | `static-read` \| `executed-check:<what>` \| `replica-run` \| `remote-query` \| `derived-semantics`; no blanks |
| `Forwarded` | FR-21.3 | `no` \| `forwarded:security` |
| `Status` | lifecycle | `open` \| `withdrawn:<reason>` |
| `Refs` | where described in prose | ≥ 1 `map-NN §x.y` reference; no blanks |

`Class` vocabulary — extension requires adding the value to the vocabulary list printed in
`map-07 §1`, which is what the enum check validates against:

`raising-stub`, `thread-never-started`, `inverted-branch`, `unreachable-branch`,
`assert-only-validation`, `unreachable-capability`, `unrunnable-script`, `missing-config-key`,
`dead-code`, `silent-discard`, `no-readback`, `unbounded-wait`, `disabled-check`, `hardcoded-path`,
`hardcoded-override`, `sticky-state`, `unit-mismatch`, `doc-code-mismatch`, `qty-mismatch`,
`bypass`, `observability-loss`, `security-forwarded`, `source-conflict`, `oi-contradiction`,
`note-contradiction`.

FR-21.1's mandatory classes are **exactly the first eight values** printed above, in that order:
`raising-stub`, `thread-never-started`, `inverted-branch`, `unreachable-branch`,
`assert-only-validation`, `unreachable-capability`, `unrunnable-script`, `missing-config-key`. The
vocabulary is ordered so that the mandatory set is a **prefix** — membership is positional, and no
value from `dead-code` onward is mandatory. FR-21.1 names seven clauses but mandates these eight
classes because its "inverted or unreachable branches" clause splits into two slugs: an inverted
branch and an unreachable branch are different defects and are classified separately. Any check that
enumerates the mandatory set takes these eight and no others. `source-conflict` serves NFR-10;
`oi-contradiction` and `note-contradiction` serve FR-23.2 and FR-24.2; `security-forwarded` serves
FR-21.3.

`map-07 §3` is a forwarded-observations subsection listing every `Forwarded = forwarded:security`
row with its name, anchor, and an explicit "not actioned in this feature; no owning feature named"
sentence (FR-21.3, consistent with OQ-2 as resolved). Rule: secret *values* never appear anywhere in
the deliverable — a forwarded secret observation records type and `path:line` only.

#### 4.2 Unknowns register — `map-08 §1` (FR-22, FR-22.1–22.3, NFR-6)

| Column | Meaning | Allowed values / rules |
|---|---|---|
| `ID` | identifier | `FLA-U-###`, unique, no blanks |
| `Source` | provenance | `recon-logging.md §9 item <1-10>` \| `recon-fluidics.md §4 item <1-6>` \| `recon-fluidics-v2.md §13 item <1-10>` \| `new:map-NN §x.y`; no blanks |
| `Source key` | first six words of the source bullet | required for `recon-fluidics.md §4` rows, whose bullets are unnumbered; `—` elsewhere |
| `Question` | the unresolved question | one sentence, no blanks |
| `Disposition` | FR-22.1 | exactly one of `carried-forward` \| `resolved` \| `superseded`; no blanks |
| `Resolution evidence` | FR-22.2 | non-empty anchor or `[EXECUTED: …]` **iff** `Disposition = resolved`; otherwise `—` |
| `Superseded by` | provenance of supersession | `scope.md O<n>` \| `FLA-E-###` \| anchor, **iff** `Disposition = superseded`; otherwise `—` |
| `What would resolve it` | FR-22 | non-empty **iff** `carried-forward`: the concrete evidence or check that would close it |
| `Obtainability` | why it is still open | `in-scope` \| `blocked:NFR-4` (needs a live or simulated run) \| `blocked:NFR-4.1` (needs a further network query) \| `blocked:out-of-repo` (needs information from outside the repository); required iff `carried-forward` |
| `Refs` | where surfaced in prose | `map-NN §x.y` list or `—` |

**Source-numbering convention, fixed here so the FR-22 count is reproducible.** `recon-logging.md`
§9 and `recon-fluidics-v2.md` §13 are already numbered 1–10 each. `recon-fluidics.md` §4 is an
**unnumbered bullet list**; its items are numbered **1–6 in document order**, and each row also
records `Source key` so the mapping survives any future re-reading. Baseline sum = **10 + 6 + 10 =
26**. The register must have **≥ 26 rows**, and the implementation must re-derive the 26 with a
stated predicate rather than trusting this design's arithmetic (NFR-1.3).

**Splitting rule (NFR-6).** One source item may expand into several rows — `recon-fluidics-v2.md`
§13 item 2 bundles four sub-questions and item 10 bundles three unread areas. Each child row cites
the same `Source`. **Merging is forbidden**: two source items may never share a row. This is exactly
why FR-22's verification is `≥` rather than `=`.

FR-22.3 is satisfied structurally: new unknowns are distinguishable by the `new:` prefix in
`Source`, so "carried forward from the evidence base" versus "raised while authoring" is a substring
test.

#### 4.3 Errata register — `map-08 §2` (NFR-10.1, FR-2.3)

| Column | Meaning | Allowed values / rules |
|---|---|---|
| `ID` | identifier | `FLA-E-###`, unique, no blanks |
| `Report` | which evidence document | `recon-logging.md` \| `recon-fluidics.md` \| `recon-fluidics-v2.md`; no blanks |
| `Section` | where in it | `§n` plus item number or table row; no blanks |
| `Superseded claim` | the wrong or stale claim | short paraphrase or ≤ 15-word quote; no blanks |
| `Correcting evidence` | what supersedes it | anchor, `[EXECUTED: …]`, or `scope.md O<n>`; no blanks |
| `Kind` | nature of the error | `wrong` (contradicted by the tree) \| `stale` (true when written, no longer true) \| `internal-conflict` (two evidence-base claims disagree and neither is preferred) |
| `Propagation ban` | may the claim be restated? | `yes` \| `no`. `yes` means no deliverable artifact may assert the superseded claim — FR-2.3 requires `yes` for the "change the submodule URL" framing |
| `Finding` | companion finding | `FLA-F-###`, **required** when `Kind = internal-conflict` (NFR-10 makes the conflict a finding); otherwise `—` |

`FLA-E-001` is fixed: `recon-fluidics.md` §1.4, "change the submodule URL and re-pin",
`Kind = stale`, corrected by `scope.md` O8, `Propagation ban = yes`.

**Seeded entries — externally adjudicated, transcribe rather than re-derive.** Two of R1's eight enumerated
evidence-base contradictions have already been adjudicated directly against the tree by the team
lead. Their content is fixed below; their IDs are allocated in authoring order after `FLA-E-001`,
because the ascending-allocation rule in §3 owns numbering. The implementation phase **transcribes**
these two rows and does not re-derive them:

| `Report` | `Section` | `Superseded claim` | `Correcting evidence` | `Kind` | `Propagation ban` | `Finding` |
|---|---|---|---|---|---|---|
| `recon-fluidics.md` | §3 | `log_callback` assignment at `widgets.py:9932` | `software/control/widgets.py:9931` — verified by grep: a single match in the file; the two reports citing `:9931` are correct | `wrong` | `yes` | `—` |
| `recon-fluidics-v2.md` | §8 | worker callbacks (`set_sequence_callbacks`) at `widgets.py:9096-9103` | `software/control/widgets.py:10096-10103` — verified by direct read; `:9096-9103` is a 1,000-line typo, and `recon-fluidics.md` §3's `:10096-10103` is correct | `wrong` | `yes` | `—` |

Both carry `Propagation ban = yes`. Because each superseded anchor names a line that really exists
in a ~10,000-line file, V2 cannot catch a restatement, so V9(e) treats `widgets.py:9932` and
`widgets.py:9096-9103` as banned literals — permitted **only** on an errata row carrying its correction.

**Every remaining R1 contradiction still requires first-hand adjudication** — the six enumerated in
R1 that are not adjudicated above, plus any further instance the verification pass surfaces — and no
verdict is pre-recorded for any of them here. One of them is substantive rather than a typo:
`recon-fluidics-v2.md` §2 and §11 say "exactly 4 opcodes" and then list five, while `scope.md` says
"only 5 of 24". That is a **count** discrepancy, so per NFR-1.3 it is settled by stating a predicate
and a scope and re-deriving the figure — a `[COUNT …]` token plus the `map-02 §3.4`
`[PREDICATE-COMPLETE …]` token of §2.14 — never by preferring one source over another. If the tree
shows that `scope.md`'s "5 of 24" is the wrong figure, that is **reported back to the scope owner**
in a `spec-memory/` note for them to fix; the map does not work around it, does not silently restate
it, and does not absorb it as an errata row — the `Report` column's vocabulary covers only the three
recon reports and this design does not widen it.

#### 4.4 Sink inventory — `map-05 §3` (FR-13, FR-13.1)

Three partitioned tables, as FR-13 mandates: **3.1 text log sinks**, **3.2 structured record
artifacts**, **3.3 user-initiated exports**. Each of the three captions carries its own
`[PREDICATE-COMPLETE …]` token per §2.14, because FR-13's word is "complete".

| Column | Meaning | Allowed values / rules |
|---|---|---|
| `Sink` | name | no blanks |
| `Destination` | resolved path or non-file destination | a path, or `in-memory`, `sys.stderr`, `sys.stdout`, `journald`; no blanks |
| `Writer` | FR-13 | anchor per §2.1; no blanks |
| `Format` | FR-13 | `free-text(baseline)` \| `free-text(other)` \| `CSV` \| `JSON` \| `YAML` \| `zarr-attrs` \| `image` \| `zero-byte-marker` \| `in-memory-tuple` \| `uvicorn-default`; no blanks |
| `In main log` | FR-13's boolean | **`Yes` \| `No` only, no blanks.** Predicate: *does the information this sink carries also land in `main_hcs.log` when the main log is configured?* |
| `Qualifier` | caveats on the boolean | free text, may be blank (e.g. the console is INFO+ while the file handler is DEBUG+) |
| `Role` | disambiguates self-reference | `main-log` \| `peer-handler` \| `derived-record` \| `export` \| `foreign-logger`; no blanks |
| `Flows through logging framework` | FR-13.1 | `Yes` \| `No`, no blanks — **mandatory on table 3.2**; `—` permitted on 3.1 and 3.3 |
| `Target` | attribution | `SQUID-SIDE` \| `PINNED` \| `SF@HEAD` \| `BOTH`; no blanks (the Tecan and uvicorn sinks are tree-specific) |
| `Bypass` | join key into the bypass register | non-`—` **iff** `In main log = No`: a slug from `map-05 §4`, or `exempt:<reason>`; otherwise `—` |
| `Findings` | companion findings | `FLA-F-###` list or `—` |

The `In main log` / `Role` split honours FR-13's "boolean-valued with no blanks" without losing the
"n/a — is a peer sink" nuance the evidence base records: the boolean answers one crisply worded
question for every row, and `Role` carries the structural nuance.

FR-13.1's records-versus-logs *definition* is stated in `map-05 §3.0` prose; the per-artifact
determination is the `Flows through logging framework` column, which is why that column is mandatory
on table 3.2.

#### 4.5 Absence classes — `map-05 §3.4` (FR-13.2)

| Column | Rules |
|---|---|
| `Absence class` | no blanks |
| `Predicate` | literal search command; no blanks |
| `Scope` | path or glob; no blanks |
| `Result` | `0 matches`, or `matches only in <path>` for dev-tool-only hits |
| `Target` | one of the four labels |

Mandatory rows, from FR-13.2's "including but not limited to": packet or serial trace files, crash
or core dumps, syslog/journald handlers, remote log shipping, append-mode writes, declarative
logging configuration. Further rows the evidence base supports: JSON formatter / JSON-lines log,
metrics exporter, `QueueHandler`/`QueueListener` funnel, stdout-to-logging redirection. Each row is
formally an `[ABSENT …]` claim; the table is that token's fields expanded into columns.

#### 4.6 Bypass register — `map-05 §4` (FR-14, FR-14.1–14.3)

| Column | Meaning | Allowed values / rules |
|---|---|---|
| `Key` | join slug | lowercase-hyphen, unique, no blanks. Examples: `unconfigured-root-logger`, `watchdog-no-file-sink`, `pythonw-discard`, `fluidics-print-to-stdout`, `mcp-no-logging`, `tcp-command-not-logged`, `traceback-print-exc`, `worker-separate-process-file`, `tecan-foreign-logger`, `uvicorn-defaults`, `run-acquisition-print-only` |
| `Mechanism` | FR-14 | free text naming the mechanism; no blanks |
| `Anchor` | FR-14 | anchor, or `[ABSENT …]` where the bypass *is* an absence; no blanks |
| `Affected modules` | FR-14 | explicit list, or a `[COUNT …]` token plus predicate where the set is established by search; no blanks |
| `Output ends up` | FR-14, including "nowhere" | `nowhere` \| `stderr:lastResort` \| `stderr:console-only` \| `stdout:uncaptured` \| `file:<path>` \| `journald` \| `in-memory-only` \| `discarded:pythonw`; no blanks |
| `Consequence rank` | FR-14.1 | integer 1..n, 1 = greatest operational consequence; dense and unique |
| `Largest by volume` | FR-14.1 | `yes` on **exactly one** row, `no` elsewhere |
| `Platform` | FR-14.3 | `all` \| `linux` \| `windows` \| `macos` \| `launch:pythonw` \| `launch:systemd` |
| `Evidence kind` | FR-14.3 | `[MEASURED]` \| `[DERIVED: <semantics named>]` |
| `Target` | attribution | one of the four labels |
| `Findings` | companion findings | `FLA-F-###` list or `—` |

**FR-14's completeness verification becomes a mechanical join**: every `map-05 §3` row with
`In main log = No` must carry a `Bypass` value that either exists as a `Key` here or begins with
`exempt:`. That is FR-14's "explicit exemption reason" escape hatch, made greppable.

**Sub-table `map-05 §4.2` — loggers outside the configured hierarchy (FR-14.2):**

| Column | Rules |
|---|---|
| `Module` | no blanks |
| `Anchor` | anchor; no blanks |
| `Logger name produced` | no blanks |
| `Termination` | `root:lastResort(WARNING+)` \| `discarded(<WARNING)` \| `both`; no blanks |
| `Evidence kind` | `read` \| `[INFERENCE] basis:<…>` — FR-14.2 requires the termination behaviour be labelled per NFR-2 where inferred |

The table header carries the completeness tokens — `[COUNT n=… predicate=`rg -n
"logging.getLogger\(__name__\)"` scope=`software/`]` for the size of the set, and the §2.14
`[PREDICATE-COMPLETE …]` token over the same predicate and scope for the completeness claim itself —
which together are what FR-14.2's "complete against the search predicate given" means operationally.

#### 4.7 Telemetry disposition — `map-02 §4` (FR-8, FR-8.1–8.4)

**4.7a Disposition table (FR-8):**

| Column | Meaning | Allowed values / rules |
|---|---|---|
| `Value` | the telemetry quantity | no blanks |
| `Source` | where it comes from | `mcu-status-frame` \| `syringe-pump` \| `temperature-controller`; no blanks |
| `Wire location` | byte offset or range | `<n>` or `<n>-<m>` for frame values; `—` otherwise |
| `Decode anchor` | anchor | no blanks |
| `Disposition` | FR-8's four-way question, as a set | one or more of `in-memory-overwritten`, `returned-and-discarded`, `printed`, `persisted-gated`, `never-populated`; no blanks |
| `Persisted in production` | crisp boolean | `Yes` \| `No`; no blanks |
| `Gate` | what makes it `No` | flag name + default + anchor, or `—` |
| `Consumer` | who reads it | anchor of the reader, or an `[ABSENT …]` token; no blanks |
| `Target` | attribution | `PINNED` \| `SF@HEAD` \| `BOTH`; no blanks |

**4.7b Sampling regime (FR-8.1):** prose plus a table of driving call sites — `Call site` (anchor),
`Loop shape`, `Buffer policy`, `Effective rate`, `Target` — and an explicit scheduler
presence/absence claim carrying an `[ABSENT …]` token. On-device tick and transmit intervals are
`Target = SF@HEAD` only, with an FR-5.2-style unverifiability note for PINNED.

**4.7c Persistence gating (FR-8.2):** one row per mechanism, with all six FR-8.2 attributes as
columns — `Mechanism`, `Default` (+ anchor), `Production call sites` (list or `[ABSENT …]`), `Path`
(+ anchor), `Flush/rotation`, `Timestamp resolution`, `Target`. No blanks in any column.

**4.7d Sensor initialisation (FR-8.3):** `Sensor`, `Init opcode`, `Initialised on a production path`
∈ {`Yes`,`No`} (no blanks), `Anchor or predicate`, `Consequence for field meaning` (carrying
`[INFERENCE]` + `basis:` where inferred, as FR-8.3's verification demands), `Target`.

**4.7e Hardware/configuration mismatches (FR-8.4):** `Mismatch`, `Configuration value + anchor`,
`Consuming code + anchor`, `Consequence`, `Target`. Both anchor columns are non-blank — that is
FR-8.4's "anchors on both sides".

#### 4.8 Fluidics observability inventory — `map-06 §1.1` (FR-17)

| Column | Rules |
|---|---|
| `Sink` | no blanks |
| `Mechanism` | no blanks — `print()`, measurement CSV, Tecan file logger, `log_callback`→Qt→`squid` logger, on-screen pane, manual export, uvicorn stderr |
| `Anchor` | anchor; no blanks |
| `Trigger condition` | no blanks |
| `Default state` | `on` \| `off` \| `always` \| `operator-initiated`; no blanks |
| `In main log` | `Yes` \| `No`; **no blanks** (FR-17: "the reachability column has no blanks") |
| `Target` | `PINNED` \| `SF@HEAD` \| `BOTH` \| `SQUID-SIDE`; no blanks |
| `Bypass` | slug into `map-05 §4`, or `—` |
| `Source section` | the evidence-base section that named this sink |

`Source section` makes FR-17's "every fluidics sink named anywhere in the evidence base" checkable:
the section header records the source enumeration (`recon-logging.md §3a, §7c, §7d`;
`recon-fluidics.md §2.7`; `recon-fluidics-v2.md §9`) and the check is a set-difference of sinks named
there against rows here. That same enumeration is the `enum:` predicate of the section's
`[PREDICATE-COMPLETE …]` token (§2.14).

`map-06 §1.2` covers FR-17.1 as a four-part anchored statement: the callback's default, its call
sites, its sole assigning site, and the failure mode when unassigned. `map-06 §1.3` covers FR-17.2:
both stream destinations anchored, plus a redirection `[ABSENT …]` claim.

#### 4.9 Lost-observability register — `map-06 §2.1` (FR-18, FR-18.1–18.2)

| Column | Rules |
|---|---|
| `Key` | lowercase-hyphen slug, unique, no blanks |
| `Information lost` | no blanks |
| `Point of loss` | anchor; no blanks |
| `Loss mechanism` | closed vocabulary: `str(e)-truncation` \| `return-value-discarded` \| `overwritten-in-memory` \| `gated-persistence-off` \| `never-emitted` \| `stdout-uncaptured` \| `inert-instrumentation`; no blanks |
| `What would be required to observe it` | no blanks (FR-18) |
| `Target` | one of the four labels; no blanks |
| `Source item` | `recon-fluidics-v2.md §9 bullet <n>` \| `recon-fluidics.md §2.7 item <n>` \| `new:map-NN §x.y`; no blanks |
| `Findings` | `FLA-F-###` list or `—` |

`Source item` makes FR-18's verification — every loss class in `recon-fluidics-v2.md` §9 and
`recon-fluidics.md` §2.7 appears — a set-difference, exactly as in the unknowns register.

**FR-18.1 sub-table:** `Identifier`, `Exists internally` ∈ {`Yes`,`No`}, `Anchor`, `Emitted on any
output` ∈ {`Yes`,`No`}, `Where it would appear if emitted`. No blanks in the two booleans.

**FR-18.2 sub-section:** a persisted-field table (`Field`, `Anchor`), an enumerated omitted-parameter
list, and one explicit determination line — *reconstructible from its own metadata* ∈
{`Yes`,`No`,`Partial`} with a stated reason.

#### 4.10 Other structured tables in the subject artifacts

Smaller, but specified so the tasks phase knows what to produce.

**Counting rule, stated because `table-spec` (V7) is built from this section and a miscount fails a
correct artifact.** A *specified structured block* is one row of the table below, or one block
specified by §4.1–§4.9, **except** where a row explicitly specifies more than one: `map-03 §1.1` is
one table per generation (two blocks) and `map-02 §3.4` is an enumerated set plus an
unreachable-capability table (two blocks). A row whose `Columns` cell describes a list rather than
columns (`map-01 §4.2`, `map-04 §2.1`) is still one block. A section this table does not catalogue
produces no block — `map-02 §3.2`, `map-03 §1.2`, `§1.4`, `§2.3`, `§2.4` and `map-04 §5.3` are prose
or plain lists. On that rule `map-01` has five blocks, `map-02` fourteen (nine here plus §4.7's five),
`map-03` six, `map-04` seven, `map-05` fourteen (eight here plus §4.4's three, §4.5, §4.6 and
§4.6's sub-table), `map-06` **five** — §4.8's inventory, §4.9's register, §4.9's FR-18.1 sub-table,
and FR-18.2's sub-section, which specifies **two** blocks (a persisted-field table plus an enumerated
omitted-parameter list; its determination line is a sentence, not a block) — `map-07` three (§4.1's
register, `§1`'s printed `Class` vocabulary, `§3`'s forwarded-observations list), `map-08` two (§4.2,
§4.3), and `map-09` three (§4.11, plus §4.12's triage and determination tables).

| Table | Artifact | Columns |
|---|---|---|
| Two-tree comparison (FR-2, FR-2.1) | `map-01 §1` | `Attribute`, `PINNED value + anchor`, `SF@HEAD value + anchor`, `Bears on what can be verified` |
| Five incompatibility points (FR-3.1, FR-3.2) | `map-01 §2` | `Point (a–e)`, `Facade anchor`, `SF@HEAD anchor`, `Failure mode`, `Mechanical?` ∈ {`yes`,`no`}, `Why no supported path` (required iff `no`) |
| Four-point PINNED verification (FR-3.3) | `map-01 §3` | `Point (1–4)`, `Determination` (= `verified`), `Anchor(s)`, `Evidence kind` ∈ {`read`, `[EXECUTED …]`} — under its own heading, visibly separated from §2 |
| Invariance comparison (FR-4) | `map-01 §4.1` | `Measure`, `PINNED value`, `SF@HEAD value`, `[COUNT …]` predicate, `Anchor` |
| Changes / does-not-change (FR-4.1) | `map-01 §4.2` | two explicit lists, each item anchored |
| Status-frame field map (FR-5) | `map-02 §1.3` | `Bytes`, `Field`, `Decode`, `Anchor`, `Target` |
| Transport robustness (FR-5.1) | `map-02 §1.4` | `Property`, `Anchor`, `State` ∈ {`absent`,`disabled`,`present`}, `Observable consequence`, `Target` — the `State` enum enforces FR-5.1's "disabled checks distinguished from absent ones" |
| Host-side-only declarations (FR-5.2) | `map-02 §1.5` | `Claim`, `Verifiable from`, `Tree required to verify` |
| Valve confirmation semantics (FR-6.1) | `map-02 §2.3` | `Subject` (readback / mismatch / status consumption / fault detail), `PINNED + anchor`, `SF@HEAD + anchor` |
| Valve classes without a production path (FR-6.2) | `map-02 §2.4` | `Class`, `Wrapper` (anchor or `[ABSENT …]`), `Production caller` (anchor or `[ABSENT …]`), `Actual callers` |
| Actuation subsystems (FR-7) | `map-02 §3.1` | `Subsystem`, `Device`, `Link + parameters`, `Through MCU?` ∈ {`yes`,`no`}, `Quantity commanded`, `Completion detection`, `Anchor`, `Target` |
| Production opcode set (FR-7.2) | `map-02 §3.4` | enumerated set + `[COUNT …]`, plus an unreachable-capability table: `Capability`, `Encoder anchor`, `Only callers` |
| Temperature control per generation (FR-7.3) | `map-02 §3.5` | `Subject` (readback / stabilization wait / unstarted thread), `PINNED + anchor`, `SF@HEAD + anchor` |
| Sequence schema per generation (FR-9) | `map-03 §1.1` | one table per generation: `Field`, `Type`, `Meaning`, `Anchor` |
| Operations primitives (FR-9.1) | `map-03 §1.3` | `Primitive`, `Owning class`, `Anchor`, plus the stated primitive→application-mode mapping — FR-9.1's verification requires each primitive named with its anchor and its owning class |
| Schema migration mapping (FR-9.3) | `map-03 §1.5` | `PINNED key`, `SF@HEAD key`, `Change kind` ∈ {`renamed`,`renested`,`revalued`,`added`,`removed`,`strictness`}, `Anchor(s)` |
| Configuration gates (FR-10) | `map-03 §2.1` | `Flag`, `Declaration anchor`, `Reader anchor`, `Default`, `Overridden where` |
| Dead / unread config keys (FR-10.1) | `map-03 §2.2` | `Key`, `Declaration anchor`, `Reader` (anchor or `[ABSENT …]`), `Overriding literal + anchor`, `Target` |
| Facade public API (FR-19) | `map-04 §1.1` | `Method`, `Anchor`, `Purpose` |
| Lifecycle sites (FR-19) | `map-04 §1.2` | `Phase` (construct / open hardware / teardown), `Anchor`, `Released` vs `Leaked` handles |
| Acquisition-loop ordering (FR-19.1) | `map-04 §2.1` | numbered anchored step list plus a stated round↔time-point relation |
| GUI action map (FR-19.2) | `map-04 §3` | `Operator action`, `Widget anchor`, `Facade method + anchor`, `Gating note` |
| Cross-boundary state defects (FR-19.3) | `map-04 §4` | `State`, `Mechanism`, `Clearing paths + anchors`, `Non-clearing paths + anchors`, `Consequence` (`[INFERENCE]` where inferred) |
| Driver reach (FR-20) | `map-04 §5.1` | `Module`, `Can control fluidics?` ∈ {`Yes`,`No`}, `Can disable fluidics?` ∈ {`Yes`,`No`}, `Evidence` (anchor or `[ABSENT …]`) — two separate booleans enforce FR-20's "answered separately". FR-20.2's `§5.3` is a single cross-check claim carrying a predicate or an anchor, so it is prose and adds no block |
| Scheduler component existence (FR-20.1) | `map-04 §5.2` | `Component named by`, `Exists as code?` ∈ {`Yes`,`No`}, `Anchor or [ABSENT …]` |
| Logging framework subjects (FR-11) | `map-05 §1.1` | `Concern`, `Anchor`, `Detail` — format string quoted verbatim |
| Logger-naming conventions (FR-11.2) | `map-05 §1.3` | `Convention`, `Example anchors`, `Prevalence` (`[COUNT …]`), `Consequence for hierarchy filtering` |
| Main-log attributes (FR-12) | `map-05 §2.1` | `Attribute` (per-platform path / creating handler / level / encoding / rotation policy / retention / duplicate guard), `Value`, `Anchor`, `Evidence kind` ∈ {`read`, `[DERIVED …]`, `[MEASURED]`} |
| Log-embedded instrumentation (FR-13.3) | `map-05 §3.5` | `Producer`, `Anchor`, `Emitted format` |
| Log-parsing consumers (FR-15, FR-15.1) | `map-05 §5.2` | `Consumer`, `Anchor`, `Pattern`, `Producing anchor`, `Consequence of rewording` (`[INFERENCE]` where inferred) |
| Threads that log (FR-16) | `map-05 §6.1` | `Thread`, `Anchor`, `Logger name` |
| Sink-resolution defects (FR-16.1) | `map-05 §6.3` | `Defect`, `Mechanism`, `Resulting path or collision`, `Verification method` ∈ {`static-read`,`replica-run`,`observation`} |
| Runtime knobs (FR-16.2) | `map-05 §6.4` | `Knob`, `Kind` ∈ {`env-var`,`cli-flag`,`hardcoded-constant`}, `Default`, `Reader anchor`, `Reachable from a configuration file?` ∈ {`Yes`,`No`} — a `hardcoded-constant` row with `No` is FR-16.2's "marked as not-configurable" |

#### 4.11 OI reconciliation table — `map-09 §1` (FR-23, FR-23.1, FR-23.2)

| Column | Rules |
|---|---|
| `OI ID` | `OI-LOG-001` … `OI-LOG-004`; exactly four primary rows |
| `Requirement line` | `operational-integrity/requirements.md:<range>`; no blanks |
| `Gap-table row` | a line within `operational-integrity/requirements.md:188-191`; no blanks |
| `Annotation pointer` | ≤ 10 words identifying which annotation, **not its text** (NFR-8) |
| `Determination` | exactly one of `confirms` \| `refines` \| `contradicts`; no blanks |
| `Supporting anchor` | this map's anchor for the determination; no blanks |
| `Map ref` | `map-NN §x.y` where the supporting evidence is stated; no blanks |
| `Finding` | `FLA-F-###`, **required iff** `Determination = contradicts` (FR-23.2); otherwise `—` |

Annotation-set convention, fixed here because FR-23.1 says "each annotation" while its verification
says "four determinations": the annotation set is **the four gap-table rows at `:188-191`**, one per
`OI-LOG-*`. Two of the four requirements additionally carry an inline confirmed-gap note (`:145-147`
and `:164-165`); where an inline note differs in substance from its table row, the primary row takes
the determination for the table row and a sub-row (`OI-LOG-00n inline`) takes a second
determination. The table therefore always has exactly four primary rows — satisfying the
verification clause — without dropping an annotation.

FR-23.3 is a discipline check, not a table: no prescriptive `SHALL` about desired system logging
behaviour attributed to this feature may appear anywhere in the deliverable (§2.11 rule 3, checked
by the `SHALL` lint).

#### 4.12 Root-notes reconciliation — `map-09 §2` (FR-24, FR-24.1, FR-24.2)

Two tables. The first is the **overlap-triage table**, which is what makes "how overlapping claims
get identified" auditable rather than asserted:

| Column | Rules |
|---|---|
| `Note` | `Data Flow.md` \| `Error Recovery.md` \| `Full Scheduling Stack.md` |
| `Heading` | verbatim heading text |
| `Line` | heading line number |
| `Verdict` | `overlapping` \| `non-overlapping`; no blanks |
| `Topic` | when `overlapping`, one value from the fixed topic list in §5 below; `—` otherwise |

The second is the **determination table**:

| Column | Rules |
|---|---|
| `Claim key` | `DF-##` \| `ER-##` \| `FS-##`, sequential in note order, unique |
| `Note line` | line or range in the note; no blanks |
| `Claim` | ≤ 20 words; no blanks |
| `Determination` | exactly one of `agrees` \| `extends` \| `contradicts`; no blanks |
| `Map anchor` | this map's supporting anchor; no blanks |
| `Map ref` | `map-NN §x.y`; no blanks |
| `Target` | one of the four labels where the claim is fluidics-specific; `—` otherwise |
| `Finding` | `FLA-F-###`, **required iff** `contradicts` (FR-24.2); otherwise `—` |

The `Target` column matters here: several root-note claims describe the CSV / `sequence_name`
sequence model, i.e. they describe PINNED and are silent on SF@HEAD. The correct outcome for those is
`agrees` with `Target = PINNED` plus a separate `extends` row — not `contradicts`. §5 states this
rule explicitly so the pass does not manufacture contradictions out of generation drift.

---

## Requirement Traceability

Every FR and NFR in `requirements.md`, including FR-2.3, NFR-4.1, and NFR-10.1. "Convention" in the
Component column means the requirement is satisfied by a notation or authoring rule rather than by a
section; the convention is named.

| Requirement | Component(s) | Notes |
|---|---|---|
| FR-1 | `map-00-index.md`; artifact set `map-*.md` | Ten artifacts under `spec-memory/`; `map-00 §1.1` indexes all others by relative path |
| FR-1.1 | `map-00 §3` | Coverage-index table: reader question → artifact sections |
| FR-1.2 | `map-00 §0` + the reading-order rule (§1.1) | Headline abstract physically in the entry point *and* `map-01` first in reading order; numeric filename prefixes make the order mechanical |
| FR-1.3 | Convention §2.8 — `_Provenance:` line per `##` section | One line per top-level section in every subject artifact |
| FR-1.4 | `map-00 §1.2` | Labels bound to commit/path once; banned-synonym list; attribution only via the §2.7 forms |
| FR-1.5 | Identifier scheme §3; `map-00 §1.5`, `§4` | `FLA-F/U/E-###`, semantically inert, append-only |
| FR-1.6 | `map-00 §2` | Parent commit `e34dec3d`, submodule pin `79c29140`, `fluidics/` tip `25ce11b`, plus the dirty-working-tree note so staleness is detectable |
| FR-2 | `map-01 §1` two-tree comparison | Remotes, tips, dates, ancestry, file counts, the O7 role sentences, and the method that established ancestry |
| FR-2.1 | `map-01 §1.2` | Firmware / test suite / CI / packaging asymmetries; the explicit host-side-only statement that feeds FR-5.2 |
| FR-2.2 | `map-01 §1.3` | Submodule-init state change; the `RUN_FLUIDICS` gate with anchor |
| FR-2.3 | `map-01 §1.4` + `FLA-E-001` (`map-08 §2`) + `map-01` non-normative block | Four points; `Propagation ban = yes` makes "no artifact asserts the URL must change" a lint (V9e); the re-pinning mechanics sit inside the fence |
| FR-3 | `map-01 §2.0` | Import-time versus runtime compatibility stated as the central finding |
| FR-3.1 | `map-01 §2` five-point table | Two anchors and a named failure mode per point |
| FR-3.2 | `map-01 §2`, rows with `Mechanical? = no` | Exactly the points established in `recon-fluidics-v2.md` §12b; `Why no supported path` mandatory on those rows |
| FR-3.3 | `map-01 §3` | Own heading, own table, `Evidence kind` column — visibly separated from §2 |
| FR-3.4 | `map-01 §2.6` + `map-01` fence (`owner=deferred-fluidics-remediation`) | Observation outside the fence, implied work inside it; enforced by the `SHALL` and remediation-vocabulary lints |
| FR-4 | `map-01 §4.1` invariance table | Print-site counts, logger-creation counts, telemetry gating, each with a `[COUNT …]` predicate |
| FR-4.1 | `map-01 §4.2` | Explicit "changes" and "does not change" lists, each item anchored |
| FR-5 | `map-02 §1`, incl. `§1.3` field map | Six subjects; status-frame fields enumerated with byte offsets |
| FR-5.1 | `map-02 §1.4` | `State` enum separates `disabled` from `absent`; consequence column mandatory |
| FR-5.2 | `map-02 §1.5` | Per-claim host-side-only declaration naming the tree required to verify |
| FR-6 | `map-02 §2.1`–`§2.2` | Both valve classes; topology and bus; command path caller→wire; index translation; initialisation; on-device handling where evidence permits |
| FR-6.1 | `map-02 §2.3` | Per-generation table over the four subjects |
| FR-6.2 | `map-02 §2.4` | Absence claim per NFR-1.2 plus the actual callers |
| FR-7 | `map-02 §3.1` | Four subsystems × five attributes |
| FR-7.1 | `map-02 §3.2` | Chaining model; three unit systems with conversion anchors; API/docstring/UI mismatch |
| FR-7.2 | `map-02 §3.4` | Enumerated production opcode set plus unreachable-capability table naming only callers |
| FR-7.3 | `map-02 §3.5` | Per-generation over readback, stabilization-wait semantics, and the never-started thread |
| FR-8 | `map-02 §4.1` | Every value, anchored destination, crisp persisted boolean |
| FR-8.1 | `map-02 §4.2` | Driving call sites anchored; scheduler absence as an `[ABSENT …]` claim; on-device intervals `SF@HEAD` only |
| FR-8.2 | `map-02 §4.3` | All six attributes as mandatory columns; defaults anchored |
| FR-8.3 | `map-02 §4.4` | Initialised/not classification per sensor; consequence carries `[INFERENCE]` + `basis:` |
| FR-8.4 | `map-02 §4.5` | Both anchor columns mandatory |
| FR-9 | `map-03 §1.1`–`§1.2` | Per generation: schema field-by-field, validation, execution loop and ordering, callback/progress contract, abort mechanism and polling points |
| FR-9.1 | `map-03 §1.3` | Primitive → owning class → anchor; application-mode mapping |
| FR-9.2 | `map-03 §1.4` | Flattening point and abort channel anchored; the string-matching consumer named |
| FR-9.3 | `map-03 §1.5` | Two-column old→new mapping with a `strictness` change kind |
| FR-10 | `map-03 §2.1`, `§2.3` | Config files and loaders; gates and readers; entry points; per-component simulation classes |
| FR-10.1 | `map-03 §2.2` | Dead keys, keys read elsewhere, hardcoded overrides — declaration and reader/override anchors both mandatory |
| FR-10.2 | `map-03 §2.4` + cross-link to `FLA-U-###` rows | Availability statement plus the cross-link the verification requires |
| FR-11 | `map-05 §1.1` | Every listed subject; format string quoted verbatim with its anchor |
| FR-11.1 | `map-05 §1.2` | Configuring call sites enumerated with the completeness predicate in NFR-1.2 form; entry points with no file sink named |
| FR-11.2 | `map-05 §1.3` | Conventions, prevalence `[COUNT …]`, consequence per convention |
| FR-12 | `map-05 §2.1` | One file named; seven attributes — FR-12's six clauses with rotation policy and retention count separated, since they are separately anchored values and seven ⊇ six satisfies its verification; per-platform paths carry `[DERIVED …]` |
| FR-12.1 | `map-05 §2.2` | Record classes reaching the main log; hard-startup-requirement claim anchored with the failure behaviour |
| FR-13 | `map-05 §3.1`–`§3.3` | Three partitions; four mandatory fields; `In main log` boolean with no blanks |
| FR-13.1 | `map-05 §3.0` + `Flows through logging framework` column | Definition in prose; per-artifact determination in the column |
| FR-13.2 | `map-05 §3.4` | Predicate and scope per row; mandatory row list in §4.5 |
| FR-13.3 | `map-05 §3.5` | Producers anchored, emitted format described |
| FR-14 | `map-05 §4` | Mechanism, anchor, affected modules, where output ends up (incl. `nowhere`) |
| FR-14.1 | `Consequence rank` + `Largest by volume` columns | Dense unique ranking; exactly one `yes` |
| FR-14.2 | `map-05 §4.2` | Completeness predicate in the header; termination labelled per NFR-2 where inferred |
| FR-14.3 | `Platform` + `Evidence kind` columns; convention §2.6 | `[MEASURED]` / `[DERIVED …]` token shared with FR-12 |
| FR-15 | `map-05 §5.1`, `§5.2` | Determination with a supporting predicate; each log-parsing consumer anchored |
| FR-15.1 | `map-05 §5.2` | Patterns, producing anchors, rewording consequence labelled where inferred |
| FR-16 | `map-05 §6.1`, `§6.2` | Thread inventory anchored; queue-funnel absence claim; subprocess sink derivation traced end to end |
| FR-16.1 | `map-05 §6.3` | `Verification method` enum is exactly the three values the clause names |
| FR-16.2 | `map-05 §6.4` | Three attributes per knob; hardcoded-only rows carry `Reachable = No` |
| FR-17 | `map-06 §1.1` | Five fields per sink across both generations and the bridge; `Source section` drives the completeness check |
| FR-17.1 | `map-06 §1.2` | Callback default, call sites, sole assigning site, failure mode — each anchored |
| FR-17.2 | `map-06 §1.3` | Both streams anchored; redirection absence claim in `[ABSENT …]` form |
| FR-18 | `map-06 §2.1` | Information, anchored point of loss, what would be required to observe it; `Source item` drives completeness |
| FR-18.1 | `map-06 §2.2` | Two booleans with no blanks; internal identifiers anchored |
| FR-18.2 | `map-06 §2.3` | Persisted field set anchored; omitted parameters enumerated; explicit reconstructibility determination |
| FR-19 | `map-04 §1.1`, `§1.2` | Public API list; construct/initialise/teardown anchors; released versus leaked handles |
| FR-19.1 | `map-04 §2.1` | Anchored ordered step list; round↔time-point relation; round-list production and parsing |
| FR-19.2 | `map-04 §3` | Action → facade method with both anchors; gating inconsistency noted |
| FR-19.3 | `map-04 §4` | Clearing and non-clearing paths both anchored; consequences labelled where inferred |
| FR-20 | `map-04 §5.1` | Separate `Can control` / `Can disable` booleans; anchor or `[ABSENT …]` per module |
| FR-20.1 | `map-04 §5.2` | Exists / does-not-exist per named component, with a predicate for each absence |
| FR-20.2 | `map-04 §5.3` | Cross-check claim with a predicate or an anchor |
| FR-21 | `map-07 §2` | Six mandatory fields present as columns |
| FR-21.1 | `map-07 §1` `Class` vocabulary + the V5 enum check | Each named class has ≥ 1 row; checked as a set-difference over the vocabulary |
| FR-21.2 | Convention §2.11 rule 4 + diff-hunk / edit-instruction lints | No patch, diff, or edit instruction anywhere in `map-*.md` |
| FR-21.3 | `map-07 §3` + `Forwarded` column | Marked forwarded, named, anchored, explicitly not actioned; no secret values — type and `path:line` only |
| FR-21.4 | `Target` column | Exactly one of the four values, no blanks |
| FR-22 | `map-08 §1` | Source-numbering convention fixed (§4.2); baseline 26; `≥ sum` rule, 1:N split allowed, N:1 forbidden |
| FR-22.1 | `Disposition` column | Exactly one of the three values |
| FR-22.2 | `Resolution evidence` column | Conditionally mandatory when `resolved` |
| FR-22.3 | `Source` column `new:` prefix | New unknowns distinguishable by substring test |
| FR-23 | `map-09 §1` | Four identifiers cited by ID and line; annotation pointers ≤ 10 words |
| FR-23.1 | `Determination` + `Supporting anchor` columns | Exactly four primary determinations; inline-note sub-rows where they differ |
| FR-23.2 | `Finding` column, mandatory on `contradicts` | Promotion is a join check into `map-07`; the row's `Class` is `oi-contradiction` and its consequence notes that the annotation predates this map |
| FR-23.3 | Convention §2.11 rule 3 + §2.13 | `SHALL` lint plus the no-copied-body rule |
| FR-24 | `map-09 §2` | All three notes addressed by filename via the triage table |
| FR-24.1 | Determination table | One of three values plus an anchor per identified overlap |
| FR-24.2 | `Finding` column + the V9 working-tree diff check | Contradictions become findings (`Class = note-contradiction`); notes provably unmodified |
| NFR-1 | Convention §2.1 + check V2 | Anchors resolve to existing files at existing lines; sampled content spot-check |
| NFR-1.1 | Convention §2.1 | Bare filenames rejected as anchors for behavioural claims |
| NFR-1.2 | Convention §2.2 `[ABSENT …]` | Predicate and scope mandatory inside the token |
| NFR-1.3 | Convention §2.3 `[COUNT …]` | `n`, predicate, and scope mandatory |
| NFR-2 | Convention §2.4 `[INFERENCE]` + `basis:` | Both parts checked |
| NFR-2.1 | Convention §2.5 `[EXECUTED: …]` | Names what was executed |
| NFR-2.2 | `map-00 §0` authoring rule | Every headline bullet carries an anchor or an in-place `[INFERENCE]` + basis |
| NFR-3 | Convention §2.7 | Scope line or brace token; `Target` columns on every fluidics table |
| NFR-3.1 | `map-00 §0` + `map-01`'s position + `Target` columns throughout | Divergence is a structural axis, not a trailing section |
| NFR-4 | Read-only method; scripts restricted to a read-only command whitelist; check V9 | No run, no simulation, no hardware; working-tree diff confined to this feature directory |
| NFR-4.1 | `map-00 §2` evidence-source list + V9 network-token check | Exactly one `git ls-remote`, disclosed as `[EXECUTED …]` citing `scope.md` O8; further remote questions become `map-08 §1` rows with `Obtainability = blocked:NFR-4.1` |
| NFR-5 | Convention §2.11 fence | One block per artifact, last section, restricted `owner=`, "would require" phrasing, `SHALL` banned |
| NFR-6 | `map-08 §1` splitting rule + V5 set-difference | No source item dropped or merged away |
| NFR-7 | Artifact map §1.1 (all paths under `spec-memory/`) + V9 | Deliverable and supporting artifacts both confined |
| NFR-8 | Convention §2.13 | Citation by ID and line; ≤ 10-word annotation pointers; no requirement bodies |
| NFR-9 | Convention §2.9 + identifier scheme §3 + V6 | Every `map-NN §x.y` and every `FLA-*` citation resolves; IDs unique |
| NFR-9.1 | Convention §2.12 | `recon-` permitted only in `_Provenance:` lines and register source columns |
| NFR-10 | Check V8 + `Class = source-conflict` findings | Conflicts stated, flagged as findings, never resolved by preference |
| NFR-10.1 | `map-08 §2` errata register | Report, section, superseded claim, correcting evidence as mandatory columns; `FLA-E-001` fixed; two seeded, externally adjudicated entries transcribed per §4.3 |

No requirement is unplaced. Two placements are deliberate rather than obvious. FR-12 and FR-14.3
share one evidence-kind token pair (§2.6) rather than two notations. And FR-1.2 is satisfied
redundantly — in-index headline *and* first-in-order artifact — because its verification clause is
written against "reading order", and the redundancy makes the check unambiguous either way that
phrase is read.

Additionally, and without changing any row above: every row of this table whose satisfaction rests
on a population-completeness claim also carries the inline `[PREDICATE-COMPLETE …]` qualifier at the
claim itself. §2.14 holds the exhaustive site list — 36 sites across `map-02`…`map-06`, `map-08` and
`map-09`, 37 token instances — together with the list of sites that deliberately make no
completeness claim, so the mapping between this table and the qualifier is auditable in one place
rather than inferred row by row.

---

## 5. Method: the reconciliation passes

### 5.1 FR-23 — against `operational-integrity/requirements.md:139-191`

1. **Fix the annotation set.** Read `:139-165` (OI-LOG-001…004) and `:188-191` (the four gap-table
   rows). The annotation set is the four table rows; the inline confirmed-gap notes at `:145-147`
   and `:164-165` are additional annotations attached to OI-LOG-001 and OI-LOG-004.
2. **Locate this map's counterpart evidence** for each, by following the coverage index:
   OI-LOG-001 → `map-05 §1.1` (context enrichment actually present); OI-LOG-002 → `map-05 §4` and
   `map-04 §5` (command logging on receipt, GUI actions, autonomous decisions); OI-LOG-003 →
   `map-05 §5` and `map-06 §2` (reconstruction from the log alone); OI-LOG-004 → `map-05 §2.1`
   (rotation policy, retention, indexing).
3. **Determine** `confirms` / `refines` / `contradicts`, using the decision rule stated in
   `map-09 §1.0` so the outcome is reproducible rather than a matter of taste:
   - `confirms` — this map's evidence asserts the same status with no material addition.
   - `refines` — the same status, but this map narrows, quantifies, or anchors it (for example an
     annotation saying "rotating file exists" where this map establishes the rotation is
     launch-based rather than size-based).
   - `contradicts` — this map's evidence asserts a materially different status.
4. **Promote contradictions.** Every `contradicts` row emits `[FINDING: oi-<slug>]`, which the
   findings-register task turns into an `FLA-F-###` row with `Class = oi-contradiction` and a
   consequence noting that the annotation predates this map's evidence (FR-23.2).
5. **Open no change request** against the sibling file (OQ-1, resolved-deferred). The reconciliation
   records; it does not act.

The pass is deliberately *not* symmetric with §5.2: `OI-LOG-*` are prescriptive `SHALL` statements,
and NFR-8 and FR-23.3 forbid restating them. Only their *gap annotations* — which are descriptive
status claims — are reconciled.

### 5.2 FR-24 — against `Data Flow.md`, `Error Recovery.md`, `Full Scheduling Stack.md`

The hard part is identifying overlapping claims in the first place. A three-step, recorded method.

**Step 1 — section-level triage (recorded, therefore auditable).** Enumerate every H1–H3 heading of
each note with the predicate `rg -n '^#{1,3} ' '<note>'`. Record **every** heading in the triage
table (§4.12) with a verdict against this fixed topic list:

`logging-framework`, `main-log-identity`, `sinks-and-records`, `bypasses`, `fluidics-control-path`,
`fluidics-sequence-schema`, `fluidics-acquisition-coupling`, `telemetry-persistence`,
`error-handling-observability`, `scheduler-reach`.

Recording the `non-overlapping` verdicts too is what makes the selection reproducible: a reviewer
re-runs the predicate and checks that no heading was silently skipped. Triage seeds already
identified from the notes' heading structure — a starting set, not the answer:

- `Error Recovery.md` — `## Logging System` (`:9`), `### Configuration` (`:13`),
  `### Global Exception Hooks` (`:28`), `### Log Level Conventions` (`:35`), `## Known Gaps` (`:434`).
- `Data Flow.md` — `### 3. Metadata Written Per Format` (`:183`),
  `### 4. Acquisition-Wide Metadata (acquisition.yaml)` (`:253`),
  `### 5. Per-Timepoint Position Log (coordinates.csv)` (`:312`),
  `### What is NOT captured` (`:341`).
- `Full Scheduling Stack.md` — `## Layer 0 — WorkflowRunner` (`:7`),
  `### What WorkflowRunner does NOT do` (`:72`),
  `## Layer 1 — MultiPointWorker (per-timepoint, fluidics interlock)` (`:82`),
  `## Fluidics Component` (`:331`), `### Sequence definition (CSV)` (`:345`),
  `### Per-round port selection` (`:365`), `### Execution model` (`:377`),
  `### MERFISH Limitations in Current Implementation` (`:629`).

**Step 2 — claim extraction.** Within each `overlapping` heading, extract each atomic claim that
asserts a property this map also asserts. Assign `DF-##` / `ER-##` / `FS-##` in note order with the
note line number. A claim enters the table only if this map makes a counterpart assertion; an
`overlapping` heading that yields no claim rows is a legitimate outcome and is recorded as such.

**Step 3 — determination.** `agrees` / `extends` / `contradicts`, plus this map's anchor and section
reference. Two decision rules, stated in `map-09 §2.0`:

- **Generation drift is not contradiction.** `Full Scheduling Stack.md` `:345` documents the
  8-column CSV sequence schema, which describes PINNED. The correct outcome is an `agrees` row with
  `Target = PINNED` plus a separate `extends` row recording that the note is silent on SF@HEAD.
  `contradicts` is reserved for claims that are wrong about the generation they describe.
- **Silence is not contradiction.** A note omitting something this map documents yields `extends`.

`contradicts` rows emit `[FINDING: note-<slug>]` with `Class = note-contradiction` (FR-24.2). The
notes are never edited; `map-09 §2.4` states this and the check is the V9 working-tree diff.

---

## 6. Verification approach

Every *Verification* clause in `requirements.md` falls into one of ten classes. Scripts live at
`spec-memory/checks/` and are **supporting artifacts — never repo tooling, never wired into CI**.
They are read-only and restricted to a command whitelist (`rg`, `grep`, `git grep`, `git ls-files`,
`git status`, `fd`, `ls`, `wc`, `stat`, `git rev-parse`, `git hash-object` — the last never with `-w`, which would write to `.git/objects`) so that running a check cannot itself violate NFR-4.

**Check-design rule, because three checks in this design got it wrong the same way.** A check tests
the *obligation*, never a textual shadow of it. Three failure shapes, each found and repaired here:
counting **mentions** where the obligation concerns an **act** — V9(c), since a deliverable that
documents its own evidence necessarily names the tools that produced it; testing **absolute state**
where the obligation concerns **this feature's delta** — V9(a); and testing **presence** where the
obligation concerns presence **unaccompanied by a required qualifier** — V9(e), and V9(c2) and V9(d)
after repair. The accompaniment shape generalises: wherever a string is *required* somewhere and
*forbidden* as a claim, the predicate is "permitted only when accompanied by the marker that makes it
a citation", never "absent". Before writing a check, state the obligation, then ask what a **correct**
artifact looks like under the proposed predicate — if a correct artifact can fail, the predicate is
wrong, and no threshold-tuning repairs it. Where the obligation is an act rather than a property of
the text, the check tests the **provenance of claims** and records the limitation; it never silently
substitutes a count. A check that cannot run reports failure, never a pass.

**Token scope: specimens versus instances.** A notation token inside a fenced code block is a
**specimen** — a mention of the grammar — not an **instance** of a claim. `map-00 §1` must document
every token family, including the `[FINDING: …]` / `[UNKNOWN: …]` collection protocol (Task 1.5), so
the conventions layer necessarily contains specimens of everything the deliverable uses; a check that
counts them fails the one file whose job is to define them. Therefore **every token-extracting or
token-counting check skips fenced blocks and the notation-definition region defined below**: V3's `predicate=` extractor (which would otherwise
*execute* a specimen's illustrative predicate and assert its didactic value against the live tree),
V4(k1) and (k2), V6's zero-remaining assertion, and Task 14's totals. A fenced block is delimited by
paired lines whose first non-space characters are ``` or ~~~, and extraction runs on the
fence-stripped text. Two consequences. First, V4(k1) counts **positively, by site** — each of §2.14's
36 sites carries a well-formed token at the stated placement, 37 site-carried instances in total — so
specimens are out of scope by construction rather than by exclusion, and any token found outside a
listed site and outside a fence is routed to §2.14's three-outcome adjudication. Second, to keep the
fence from becoming a place to hide a live claim, a fenced block containing a notation token is
permitted **only** in `map-00 §1` (specimens) or inside an NFR-5 quarantine block; anywhere else it is
a finding. This is the same use-versus-mention line NFR-5's fence and the `SHALL` ban already draw.

**Three mention shapes, because a fence cannot carry a rendered grammar table.** `map-00 §1.4.1`
presents the token families as a markdown table with placeholder payloads, and fencing it would
destroy the rendering that makes a grammar reference useful — so the container criterion alone is
insufficient, and it cannot cover payload-less tokens at all: `[MEASURED]` and `[INFERENCE]` have no
fields, so writing one down is textually identical to using one. A token is therefore a **mention**,
skipped by every extracting check, in exactly three cases. (i) **Fenced** — a specimen, as above.
(ii) **Inside the notation-definition region**, which is `map-00 §1.4` and its subsections and nothing
else; the region is declared here so the skip is a section test against the numbered headings V6
already extracts, and it is deliberately *not* the whole of `map-00`, whose §0, §3 and §4 are authored
in Wave 3 and make live claims that must remain in scope. (iii) **Elided payload** — a bracket token
whose required fields are replaced by `…` or by an angle-bracketed `<name>` is a reference to the
family rather than an assertion, since the grammar requires populated fields. Two containment rules
stop (iii) becoming a way to hide a claim: at any of §2.14's 36 listed sites an elided payload is a
**malformed instance and fails**, never a skipped mention; and **V4(k2) is discharged only by a token
with populated fields**, so an elided form adjacent to a completeness word does not satisfy the
qualifier obligation. Prose in a subject artifact naming a payload-less family writes it **without
brackets** — `` `MEASURED` ``, not `[MEASURED]` — since the bracket form is reserved for instances.
Fence- and region-skipping are **per-check** properties, never global: the §3 ID-resolution scan
deliberately does **not** skip either, because a dangling `FLA-*` citation inside a quarantine block is
a real defect.

**Revision guard — a precondition of V2 and V3, stated once here and referenced by both.** These are
the only checks that assert something about the **environment** rather than the text: V2 resolves every
`path:line` against the working tree through §2.1's path roots, and V3 *executes* predicates against it
and asserts exact count equality. Two of the three path roots are not ordinary directories. `fv2/` is
`software/fluidics_v2`, a **git submodule** that was empty and uninitialized until `scope.md` O5 — in
any checkout lacking `--recurse-submodules` every `fv2/` anchor fails at once. `sf/` is `fluidics/`,
which has **zero tracked files** and so is absent from any clone, taking every `sf/` anchor with it.
Both V9 failure shapes are therefore latent: *failing when the environment is absent*, and *passing
vacuously when it has drifted*, since a line number in a ~10,000-line file still resolves after the
file changes. FR-1.6 records the three revisions in `map-00 §2` as content, but nothing asserts the
tree still matches them at verification time.

Before any anchor or predicate is evaluated, assert: the parent repo is at the commit `map-00 §2`
records (`git rev-parse HEAD`); the `software/fluidics_v2` gitlink matches the recorded pin
(`git ls-files -s software/fluidics_v2`); the submodule is actually checked out (a known file inside it
resolves); and `fluidics/` is present at the recorded tip. If any assertion fails, V2 and V3 report
**blocked** — not pass and not fail — because their results are meaningless against a different tree,
and a count mismatch caused by drift is repaired by **restoring the tree, never** by correcting the
count or opening an erratum.

| Class | Clauses discharged | Mechanism |
|---|---|---|
| **V1 Existence and reachability** | FR-1, FR-1.1 (section existence), NFR-7 | `checks/v1_structure.py`: enumerate `spec-memory/map-*.md`; assert `map-00` exists; assert every relative link and every artifact named in `map-00 §1.1` resolves to a file in the set, and vice versa — no orphan artifact, no dangling index row |
| **V2 Anchor resolution** (revision guard applies) | NFR-1, NFR-1.1, and every "anchored" clause | `checks/v2_anchors.py`: extract backticked `path:line[-line]` tokens, apply the §2.1 path-root table, `stat` the file, compare the cited line against `wc -l`. Emits unresolved and out-of-range anchors. **Stated limitation: it proves the line exists, not that it says what is claimed.** Content correctness is a sampled manual step — NFR-1's "any ten claims" sample is drawn deterministically (every *k*-th anchored claim in document order, *k* chosen to yield ≥ 10 across the set) so the sample is reproducible |
| **V3 Predicate reproduction** (revision guard and token-scope rule apply) | NFR-1.2, NFR-1.3, FR-4, FR-11.1, FR-13.2, FR-14.2, FR-15, FR-16, FR-17.2, FR-20.1, FR-20.2 | `checks/v3_predicates.sh`: extract `predicate=` / `scope=` / `n=` from every `[ABSENT …]` and `[COUNT …]` token; reject any predicate whose command is outside the whitelist; execute; compare. Counts must match exactly; absence claims must return zero matches or exactly the recorded dev-tool-only matches. A mismatch is resolved by correcting the count **or** by opening an `FLA-E-###` erratum — never by deleting the count. **Also re-runs the command-form predicates of `[PREDICATE-COMPLETE …]` (§2.14)**, using the same extractor and the same whitelist; a token whose `predicate=` begins `enum:` is skipped here and routed to V5. **Exit status and stderr are part of the comparison, not noise.** `rg` exits 0 on match, 1 on no match, and **2 on error** — and on error it still prints matches from whichever paths were valid, so a predicate naming one unresolvable path returns plausible non-empty output over a *subset* of its declared scope and a naive comparison passes without ever searching the rest. Therefore: exit **2**, or any stderr output, is a **failed reproduction** — malformed token or unresolved scope — and is never treated as a result; exit **1** with empty stdout is a valid zero-match result for an `[ABSENT …]` claim; exit **0** is a match set. This subsumes the comma case and every other partial-error case without enumerating syntaxes. Independently, `scope=` and `predicate=` are **single-valued**: a comma or ` and ` inside either makes the token malformed, rejected **without execution**, and failed non-advisorily by V4. A claim spanning both trees carries **one token per scope, adjacent**, and any total is a sum shown in the self-check with each addend as its own token — the rule §2.3 already applies to per-file sums. Every stage of a pipeline predicate is validated against the whitelist, not merely the first |
| **V4 Marker discipline (lints)** | NFR-1.1, NFR-2, NFR-2.1, NFR-2.2, NFR-3, NFR-5, NFR-9.1, FR-14.3, FR-21.2, FR-23.3, plus the §2.14 completeness-qualifier discipline (FR-13, FR-11.1, FR-14.2 and the other 31 sites) | `checks/v4_lint.py`, one rule per check with per-rule counts: (a) every `[INFERENCE]` is followed by `basis:`; (b) no `SHALL` outside a quoted sibling identifier; (c) remediation vocabulary (`should`, `recommend`, `fix`, `add a`, `must be changed`) only inside a `NON-NORMATIVE` fence; (d) ≤ 1 fence per artifact and it is the last section; (e) `owner=` ∈ {`operational-integrity`, `deferred-fluidics-remediation`}; (f) no diff-hunk **signature** — a line matching `^@@ .* @@`, or a `^--- ` line (trailing space, which distinguishes `--- a/path` from markdown's bare section rule) immediately followed by a `^+++ ` line; a bare `^---` is markdown's own separator and is **not** tested, for the reason given at V9(d); (g) `recon-` only in `_Provenance:` lines or register source columns; (h) one `_Provenance:` line per `##` heading, **except the non-normative quarantine block**, which is exempt: provenance for content this feature does not own is meaningless, and the block is a `##` sibling numbered next in the artifact's sequence (§2.11) so it cannot read as a child of the preceding section; (i) every heading in a fluidics artifact carries a target scope line, or all its claim sentences carry a `{TARGET}` token; (j) platform-conditional rows carry `[MEASURED]` or `[DERIVED …]`; **(k) the inline completeness qualifier — two sub-rules, both non-advisory, both under §6's token-scope rule (fenced specimens excluded; (k1) counts positively by site). (k1) *Site coverage:* every site in §2.14's mandatory-site table carries a well-formed `[PREDICATE-COMPLETE: predicate=… scope=…]` token at the specified placement; a missing or malformed token fails, exactly as a severity-only findings row fails V7. (k2) *No unqualified completeness word:* any claim sentence or table caption containing `complete`, `completeness`, `exhaustive`, `every`, `all`, `the exact set`, `only callers`, or `sole` in claim position, without an adjacent `[PREDICATE-COMPLETE …]`, `[ABSENT …]`, or `[COUNT …]` token, fails — unless the site is named in §2.14's no-completeness-claim list, which is the rule's allowlist.** Rule (i)'s **principal adjudication target is prose attribution**: a sentence attributing a generation in words — "one generation … while the other …", "in either generation" — passes both FR-1.4's banned-synonym list (no forbidden literal appears) and a brace-token grep (the sentence carries no token that could be missing), so it is invisible to every mechanical rule and is exactly what the human pass exists to catch. Rule (i) and a numeric-literal-without-`[COUNT …]` heuristic are **advisory** and require human adjudication; with V9(d)'s imperative half and V9(f)'s entropy hit that makes **four** advisory rules across the check set. The report says which rules are advisory. Rule (k) is not among them |
| **V5 Register completeness joins** | FR-13↔FR-14, FR-17, FR-18, FR-21.1, FR-22, FR-23.2, FR-24.2, NFR-6, NFR-10.1 | `checks/v5_registers.py`, set-difference computations: (1) `map-08 §1` row count ≥ 26 and every source-item key in {`recon-logging.md §9 item 1..10`, `recon-fluidics.md §4 item 1..6`, `recon-fluidics-v2.md §13 item 1..10`} appears ≥ once in `Source`; (2) every `recon-fluidics-v2.md §9` bullet and `recon-fluidics.md §2.7` item appears in `map-06 §2.1`'s `Source item`; (3) every `map-05 §3` row with `In main log = No` has a `Bypass` value present as a `Key` in `map-05 §4` or prefixed `exempt:`; (4) each of the eight FR-21.1 mandatory classes enumerated in §4.1 appears ≥ once in `map-07`'s `Class`; (5) every `contradicts` row in `map-09` has a non-empty `FLA-F-###` that exists in `map-07`; (6) every `Kind = internal-conflict` erratum has a companion finding; (7) every fluidics sink named in the enumerated source sections appears in `map-06 §1.1`. Each `enum:`-form `[PREDICATE-COMPLETE …]` token (§2.14) is one such set-difference: its `predicate=` names the source enumeration and its site supplies the row set |
| **V6 Cross-reference and identifier resolution** | NFR-9, FR-1.5 | `checks/v6_refs.py`: extract all `map-NN §x.y` references and all numbered headings, assert every reference resolves; extract all `FLA-[FUE]-\d{3}` citations and all register ID cells, assert every citation resolves and no ID is duplicated; assert zero remaining `[FINDING:` / `[UNKNOWN:` collection tokens **outside fenced blocks** (§6's token-scope rule: `map-00 §1`'s documented grammar is a specimen, not a residue) |
| **V7 Vocabulary and blank-cell validation** | FR-8.2, FR-8.3, FR-13, FR-13.1, FR-14.1, FR-16.1, FR-16.2, FR-17, FR-18.1, FR-21, FR-21.4, FR-22.1, FR-22.2, FR-23.1, FR-24.1 | `checks/v7_tables.py`, driven by a table-spec file transcribed from §4 of this design: per named table, the column list, which columns are non-blank, which are closed vocabularies with their value sets, which are conditionally mandatory (`Resolution evidence` iff `Disposition = resolved`; `Why no supported path` iff `Mechanical? = no`; `Finding` iff `contradicts`), and which are uniqueness-constrained (`ID`, `Key`, `Consequence rank`, exactly one `Largest by volume = yes`). This is the highest-yield check, because most *Verification* clauses reduce to "field populated with an allowed value" |
| **V8 Internal consistency** | NFR-10, and the honesty of FR-4's counts | Partly scripted, partly manual. Scripted: `checks/v8_facts.py` builds a repeated-fact table — the same quantitative fact asserted in more than one artifact (print counts, opcode-set size, commit SHAs, the anchor cited for a given named claim) — and asserts identical values. Manual: one adversarial read pass over the assembled set. **A conflict discovered inside the evidence base becomes an `FLA-E-###` (`Kind` = `wrong` or `internal-conflict`) plus, for `internal-conflict`, an `FLA-F-###`; it is never resolved by preferring one report** (NFR-10) |
| **V9 Boundary and discipline** | NFR-4, NFR-4.1, NFR-7, FR-2.3, FR-21.2, FR-21.3, FR-24.2 | `checks/v9_boundary.sh`: (a) **no out-of-feature delta.** `git status --porcelain -uall` is compared against the baseline at `spec-memory/checks/tree-baseline.md` — captured by Task 1 *before any deliverable line is written*, recording the parent-repo HEAD SHA, the verbatim capture command, and the full sorted status list — and every entry present now but absent from the baseline, or present in both with a changed status code, must have a path under `.specs/features/fluidics-logging-architecture/`. `-uall` is mandatory, not stylistic: the default `-unormal` collapses an untracked directory to one entry, and since `.specs/` is itself untracked the whole feature reports as `?? .specs/`, which both fails the path test and renders the check vacuous by hiding every feature write. NFR-4's obligation is over *this feature's delta*, not over the absolute cleanliness of a working tree the feature did not create. An out-of-feature delta is never waved through: each is adjudicated in the report as feature-caused (a genuine violation, repaired by reverting that change and never by editing anything else outside the feature) or operator-caused (a recorded exception with its cause). Re-capturing the baseline to absorb a delta is forbidden. A missing, empty, or command-less baseline makes this clause **unrunnable, which is reported as a failure and never as a pass**; (b) the three root notes and every sibling `requirements.md` are byte-unchanged **against blob hashes recorded in that same baseline**, re-derived with `git hash-object <path>` and compared — necessary because the root notes are untracked and therefore have no git-recorded blob for a diff to use; (c) **remote-query provenance, not a mention count.** NFR-4.1 obliges the deliverable to *disclose* the authorised query, so a correct artifact names `git ls-remote` in several places — `map-00`'s evidence-source list (FR-1.6), `map-01`'s O8 four points (FR-2.3), and any `Resolution evidence` cell for an unknown O8 closed (§4.2) — and a count therefore fails a correct deliverable. The tests are: (c1) `map-00`'s evidence-source list holds **exactly one** row naming the authorised query, carried as an `[EXECUTED: …]` token citing `scope.md` O8; (c2) every other occurrence of `git ls-remote` in `map-*.md` sits in a **citation position** — inside an `[EXECUTED: …]` token, or in a `Resolution evidence`, `Superseded by`, or `Correcting evidence` cell — and none in instruction or proposal position; (c3) zero occurrences of `git fetch`, `git pull`, `git clone`, `git remote update`, `curl`, or `wget`, and no `http` URL outside a remote address cited as evidence; (c4) no remote name beyond the two fluidics remotes O8 records. **Stated limitation: no text check can prove a second query was never performed.** What is verified is that no *claim* rests on remote state beyond O8; every remote-state question O8 does not answer is an unknowns row with `Obtainability = blocked:NFR-4.1` (V5), which is where the "no further query" obligation is actually discharged; (d) **a diff hunk is an adjacent marker pair, and "imperative" is not greppable.** `^---` in isolation is markdown's own section separator, used throughout this deliverable, so testing that marker alone flags every artifact. The mechanical, non-advisory test is the unified-diff *signature*: a line matching `^@@ .* @@`, or a `^--- ` line (trailing space included, which distinguishes `--- a/path` from a bare rule) immediately followed by a `^+++ ` line. Quoting a superseded anchor beside its correction is a citation, not a hunk, and passes. The second half — no imperative file-edit instruction outside a fence — is **advisory and human-adjudicated**, exactly as V4's remediation-vocabulary rule is, because imperative mood over a file path is a judgement no regex settles; the report records the adjudication rather than claiming FR-21.2 is mechanically proven; (e) the propagation bans — `rg -i 'submodule url'` matches only inside `FLA-E-001` and the `map-01` fence, with no match asserting the URL must change (FR-2.3), plus the two seeded-erratum patterns `widgets.py:9932` and `widgets.py:9096-9103` (§4.3), each permitted in `map-*.md` **only on an errata-register row that carries its own correction** — presence cannot be the offence, since NFR-10.1 requires the erratum to name the superseded claim, so the offence is the literal appearing *unaccompanied*. An occurrence passes iff its line also contains the correcting literal (`widgets.py:9931`, `widgets.py:10096-10103`) **and** an `FLA-E-` identifier; the assertions are `rg <banned> --glob 'map-*.md' | rg -v <correcting>` and `rg <banned> --glob 'map-*.md' | rg -v 'FLA-E-'`, both required to return zero lines. This is the general rule for any `Propagation ban = yes` erratum of `Kind = wrong`, so a later seeded erratum needs no new carve-out; (f) **secret *values*, not secret-shaped *names*.** FR-21.3 explicitly permits naming an observation's type and `path:line`, so an identifier such as `FLUIDICS_API_KEY` is *required* content and must pass; a predicate keyed on name shapes fails a correct row. Scoped to `map-07`'s forwarded rows, the test looks for value shapes only: a literal of ≥ 16 characters from the base64 or hex alphabet following an `=` or `:` or enclosed in quotes, a PEM `-----BEGIN` header, or a known provider key prefix. A bare identifier with no adjacent literal is a name and passes. `spec-memory/checks/tree-baseline.md` is **exempt**: the blob hashes V9(b) requires are 40-character hex by construction, so a hit there is the check misfiring on its own instrument. Entropy heuristics false-positive, so a hit is **adjudicated and recorded** — never auto-failed, never silently dropped |
| **V10 Sampled content review** | NFR-1 ("sampling any ten claims"), NFR-2, NFR-3, NFR-10 | Human pass over the deterministic V2 sample, plus the V8 manual read. Recorded in `spec-memory/verification-report.md` together with the sample list, so the sample is auditable and re-drawable |

The pass produces `spec-memory/verification-report.md`: per-class pass/fail, the unresolved-anchor
list, the predicate-mismatch list, advisory-lint adjudications, and the deterministic sample. A
failure is repaired by correcting the deliverable or by opening an erratum — never by weakening a
check.

---

## Sequence Flows — build order and dependency seams

The seams below are what the tasks phase slices. "Independent" means authorable with no input beyond
the evidence base and the conventions.

**Wave 0 — foundations. Blocks everything.**

1. `map-00-index.md` §1 and §2 only: conventions, path roots, label bindings, notation tokens,
   identifier scheme, evidence basis, fence definition. §0 (headline abstract), §3 (coverage index),
   and §4 (register index) are deliberately deferred — they reference sections that do not yet exist.

**Wave 1 — independent authoring, parallelisable; each depends only on Wave 0.**

2. `map-01-divergence.md` — FR-2, FR-3, FR-4. Evidence: `recon-fluidics.md` §1,
   `recon-fluidics-v2.md` §12 and §12b, `scope.md` O7 and O8.
3. `map-02-fluidics-device-layer.md` — FR-5…FR-8.
4. `map-03-fluidics-orchestration.md` — FR-9, FR-10.
5. `map-04-squid-integration.md` — FR-19, FR-20.
6. `map-05-system-logging.md` — FR-11…FR-16. Must fix the bypass slug vocabulary
   (`map-05 §4`'s `Key` column), because Wave 2 joins to it.
7. `map-08-evidence-registers.md` — FR-22 unknowns and NFR-10.1 errata. Independent: its inputs are
   the three uncertainty sections plus `scope.md` O5/O7/O8, together with the two seeded, already
   adjudicated errata of §4.3, which are transcribed rather than re-derived. Authoring it early is
   deliberate — it front-loads the register with the strictest completeness rule and captures the
   errata that Waves 1–3 must not propagate. Appended to later via `[UNKNOWN: …]` collection.

Every Wave 1 artifact emits `[FINDING: <slug>]` and `[UNKNOWN: <slug>]` tokens instead of
identifiers, and no Wave 1 artifact reads another Wave 1 artifact.

**Wave 2 — first-order dependents.**

8. `map-06-fluidics-observability.md` — FR-17, FR-18. Depends on #6 for the bypass slugs and on #3
   for the telemetry disposition table, which it must not restate.
9. `map-07-findings-register.md` — FR-21. Depends on #2–#6 and #8 having emitted their
   `[FINDING: …]` tokens. Collects all tokens, allocates `FLA-F-###` in one pass, writes the
   register, then rewrites tokens to identifiers across the set. Also appends to `map-08` the
   unknowns raised via `[UNKNOWN: …]`.

**Wave 3 — last-order dependents.**

10. `map-09-reconciliation.md` — FR-23, FR-24. Depends on every subject artifact (it cites their
    anchors as supporting evidence) and on #9, to which it appends new findings, continuing the
    `FLA-F` sequence — safe because the register is append-only.
11. `map-00-index.md` §0, §3, §4 — headline abstract, coverage index, register index. Depends on
    every section number existing.

**Wave 4 — verification.**

12. Write `spec-memory/checks/*` and the table-spec file; run V1–V9; adjudicate the advisory lints;
    perform the V8 and V10 manual passes; repair failures by correcting the deliverable or opening
    errata; re-run to green; publish `spec-memory/verification-report.md`.

Three properties make this ordering robust: registers are **append-only**, so late waves never
disturb earlier identifiers; identifiers are allocated in **exactly one place**, so parallel
authoring cannot collide; and the only cross-artifact couplings are the three declared join keys.

---

## Dependencies

**Inputs — read-only, all present on disk.**

- `spec-memory/recon-logging.md`, `recon-fluidics.md`, `recon-fluidics-v2.md` — the 2,040-line
  evidence base.
- The working tree at the three revisions named by FR-1.6: parent repo `e34dec3d`, submodule pin
  `79c29140` (checked out per `scope.md` O5), `fluidics/` at `25ce11b` with an untracked
  `server.py`, which the evidence-basis section must record.
- `.specs/features/operational-integrity/requirements.md:139-191` for FR-23, and
  `.specs/features/scheduler-instrument-api/requirements.md` for FR-20.1.
- Root notes `Data Flow.md`, `Error Recovery.md`, `Full Scheduling Stack.md` for FR-24 — read-only.
- `scope.md` O1–O8 and D1–D2.

**Tooling.** Read-only search utilities only (`rg`, `grep`, `git grep`, `git ls-files`,
`git status`, `fd`, `ls`, `wc`, `stat`, `git rev-parse`, `git hash-object` — the last never with `-w`, which would write to `.git/objects`). The check scripts may be Python or shell; either way they
are `spec-memory` artifacts. **No new library, framework, service, or repo tooling is introduced.**
`.specs/steering/` holds empty templates, so there is no project convention to honour or conflict
with; the conventions in §2 are therefore self-declared inside `map-00`.

**Explicit non-dependencies.** No network access (NFR-4.1 — the single authorised query is already
spent and is cited, not repeated). No hardware, no simulator, no in-process run (NFR-4 — the
relaxation was offered and declined). No CI integration.

---

## Risks and Mitigations

**R1 — The evidence base contradicts itself in at least eight already-visible places, and NFR-10
forbids resolving by preference.** The enumeration below is a **floor, not an exhaustive set**: no
reproducible predicate can decide what counts as a contradiction, so per §2.14's own discipline this
design asserts no completeness over it and states no total that a later pass must match.
Instances already visible: `recon-fluidics-v2.md` §0 item 1 says 27 non-test print
sites while its own §9 table totals 28 excluding `tests/`; §2 and §11 both say "exactly 4 opcodes"
and then list five, while `scope.md` says "only 5 of 24"; the `use_ports` injection site is
`fluidics.py:234` in `recon-fluidics.md` §1.3e and `:233` in `recon-fluidics-v2.md` §12b(4); the
`log_callback` assignment is `widgets.py:9932` in `recon-fluidics.md` §3 and `:9931` in both other
reports; `recon-fluidics-v2.md` §8 cites worker callbacks at `widgets.py:9096-9103` where
`recon-fluidics.md` §3 has `:10096-10103`; the commented-out mismatch check is
`controller.py:311-324` in one report and `:311-323` in another; `recon-fluidics-v2.md` §0 item 2
cites `controller.py:192-198` where §5.2 cites `:194-196`; and SF@HEAD print totals are 100 in
`recon-fluidics-v2.md` §12 versus a per-file enumeration in `recon-logging.md` §7d that sums to a
different figure over a different scope.
*Mitigation:* V2 re-resolves every anchor against the tree and V3 re-runs every count, which
converts most of these from "conflict" into "one report was wrong, here is the correcting anchor" —
an `FLA-E-###` with `Kind = wrong`. Only where the tree cannot settle it does the row become
`Kind = internal-conflict`, which mandates a companion `FLA-F-###` with `Class = source-conflict`.
Re-resolving an anchor is a read, not a run, so NFR-4 holds. **Two of the eight enumerated instances
are already adjudicated externally** — the `log_callback` assignment (`widgets.py:9931`) and the
worker-callbacks block (`widgets.py:10096-10103`) — and are recorded as seeded errata rows in §4.3
for transcription, not re-derivation. **Every remaining instance requires first-hand
adjudication**: the six enumerated above that are not yet adjudicated, plus any further instance V2,
V3, or V8 surfaces. That figure is deliberately **not a gate**. A pass that finds more instances than
are enumerated here is correct and simply opens more errata rows; a pass that finds fewer must record
which enumerated instance dissolved and on what evidence. Neither outcome is ever satisfied by
fabricating a row to reach a number. §4.3 also records why the opcode-count instance is settled by a
stated predicate (NFR-1.3) rather than by source preference, and what happens if the wrong figure
turns out to be `scope.md`'s.

**R2 — PINNED has no firmware, so a large class of FR-5 and FR-6 claims is host-side-only.**
*Mitigation:* FR-5.2's declaration mechanism, implemented as `map-02 §1.5` plus the `Target` column.
The cost is high labelling density: nearly every transport and valve claim needs a target label and
some need an unverifiability note. Accepted — the alternative is silently presenting SF@HEAD
firmware behaviour as PINNED behaviour, which is exactly the error the dual-target axis exists to
prevent.

**R3 — "Complete inventory" (FR-13) and "complete against the search predicate" (FR-11.1, FR-14.2)
are the most expensive requirements in the set, because completeness is not provable by reading.**
*Mitigation:* every completeness claim is stated as *predicate-complete* — complete with respect to
predicate P over scope S, with P and S recorded so V3 can reproduce it (or, for enumeration-derived
populations, so V5 can compute the set-difference). The narrowing is disclosed **twice, at two
different granularities**: globally in `map-00 §1.4`, and **inline at each completeness claim** via
the `[PREDICATE-COMPLETE: predicate=… scope=…]` token of §2.14, so a reader landing directly on
`map-05 §3` or `map-06 §1.1` sees the qualified promise without having read `map-00` and without
opening this design. The inline form is **machine-enforced**: V4 rule (k) fails a mandatory site
whose token is missing or malformed, and fails an unqualified completeness word, in the same
non-advisory way a severity-only findings row fails V7. This is a deliberate weakening of the plain
reading of FR-13, made visible rather than quiet — and now visible at the point of every claim, not
only in one conventions section.

**R4 — Unknowns whose disposition may have changed since the recon.** `recon-logging.md` §9 items 1,
2, and 8, and `recon-fluidics.md` §4 items 1 and 2, are all plausibly `resolved` or `superseded`
given `scope.md` O5, O7, and O8. This design fixes the *rule* — FR-22.2's `resolved` requires a new
anchor or an `[EXECUTED …]` check; O8 is such a check; the submodule initialisation plus
`recon-fluidics-v2.md` supplies anchors — but deliberately does not pre-decide any per-item verdict,
because that requires reading the specific item against the specific evidence.
*Risk if mishandled:* marking an item `resolved` on the strength of inference violates NFR-6.
*Mitigation:* the conditionally mandatory `Resolution evidence` column, enforced by V7.

**R5 — `recon-fluidics.md` §4's items are unnumbered, so FR-22's "≥ sum of source items" is ambiguous
until the numbering is fixed.** *Mitigation:* the numbering convention in §4.2 (document order, 1–6)
plus a `Source key` column carrying each bullet's first six words, so the mapping survives
re-reading. The baseline of 26 is recorded but must be re-derived with a stated predicate rather than
trusted from this design.

**R6 — Absence claims inherited from the recon sometimes lack a recorded predicate.** For example
`recon-logging.md` §3c asserts that `microcontroller.py` performs zero file writes without stating
the search. *Mitigation:* an inherited absence claim must be re-expressed in `[ABSENT …]` form; where
the recon recorded no predicate, the implementation supplies one by re-running a read-only search.
That is static reading and stays inside NFR-4.

**R7 — NFR-5 boundary pressure.** FR-2.3 and FR-3.4 both require the map to name what re-pinning
would involve, which is remediation-adjacent by construction. *Mitigation:* the fenced block with a
restricted `owner=` value, "would require" phrasing, the `SHALL` ban, and the V4 and V9 lints. The
residual risk is stylistic drift in the fence's neighbourhood, which the advisory
remediation-vocabulary lint surfaces for human adjudication.

**R8 — Size and cross-reference load.** Ten artifacts, ~2,830 lines, three join-key namespaces.
*Mitigation:* the join surface is deliberately minimal (`FLA-*` identifiers, bypass and loss slugs,
`map-NN §x.y`), registers are append-only, and NFR-9.1's self-containment rule prevents the
artifacts from degenerating into a pointer graph. V6 makes reference rot detectable rather than
latent.

**R9 — Severity creep in the findings register.** FR-21 forbids classifying an entry by severity
alone. *Mitigation:* `Severity` is optional while `Consequence` is non-blank-validated by V7, so a
severity-only row fails mechanically.

**R10 — Advisory lints are not proofs.** The target-scope rule, the numeric-literal rule, V9(d)'s imperative half and V9(f)'s entropy hit — four in all — are
heuristics; a clean lint run does not prove NFR-3 or NFR-1.3 hold. *Mitigation:* the verification
report marks which rules are advisory and records the human adjudication, so the check's strength is
not overstated.

---

## Design Decisions

**D-1 — Ten artifacts, split by subject and by dependency seam.** Alternatives considered: a single
file (rejected — unnavigable at ~2,800 lines, and every check becomes a whole-file scan); one
artifact per FR (rejected — the join surface grows with the square of the artifact count, and
NFR-9.1 blocks the compensating shortcut of deferring content). The chosen split follows the seams
the code itself has — device layer, orchestration layer, Squid bridge — and the seams the *authoring
dependency graph* has: evidence-base registers early, findings register late, reconciliation last.

**D-2 — Headline abstract in the index plus a separate divergence artifact.** Alternatives: put the
whole divergence body in the entry point (rejected — pushes the FR-1.1 coverage index below ~350
lines of tables and destroys the index's usefulness); make the index a pure pointer list (rejected —
weakens FR-1.2 and NFR-3.1 to a mere ordering claim). The chosen arrangement satisfies both readings
of FR-1.2's verification clause.

**D-3 — Registers split two ways, not one or four.** The split is along the dependency seam —
evidence-base registers in Wave 1, findings in Wave 2 — which is what makes parallel authoring
possible. Merging all three into one artifact would serialise Wave 1 behind Wave 2; splitting into
four would add a third and fourth ID-resolution surface for no reader benefit.

**D-4 — Subject-local inventories stay local.** FR-8, FR-13, FR-14, FR-17, and FR-18 are inventories
whose completeness checks are *local joins*. Centralising them would turn each single-file check into
a cross-file one and separate every table from the prose explaining it. Only the three genuinely
cross-cutting, downstream-citable registers are centralised.

**D-5 — Bracket tokens rather than prose conventions.** `[ABSENT …]`, `[COUNT …]`, `[INFERENCE]`,
`[EXECUTED …]`, `[DERIVED …]`, `[MEASURED]`, `[PREDICATE-COMPLETE …]` and the brace target tokens
exist so that NFR-1.2,
NFR-1.3, NFR-2, NFR-2.1, NFR-3, FR-12, and FR-14.3 become *grep* rules rather than *judgement*
rules. The alternative — "state the predicate in prose" — is unenforceable across ~2,800 lines and
several hundred claims.

**D-6 — One `[MEASURED]` / `[DERIVED …]` pair serving both FR-12 and FR-14.3.** Two notations for the
same distinction would double the lint surface for no gain. Because the evidence base contains no
measured platform value, in practice every occurrence will be `[DERIVED …]` — itself an honesty win,
since it makes the absence of measurement visible.

**D-7 — Collection tokens with centralised ID allocation.** Alternative: let each subject artifact
allocate its own identifiers from a reserved range (rejected — ranges either collide or leave gaps,
and both break the no-duplicates and every-citation-resolves checks). The token mechanism lets six
artifacts be authored in parallel while allocation stays single-threaded, and the terminal
"zero remaining tokens" check proves the rewrite pass completed.

**D-8 — Semantically inert identifiers.** Encoding class, target, or severity into the identifier
(e.g. `FLA-F-PINNED-STUB-003`) was rejected: such identifiers must be renumbered whenever a
classification is corrected, which breaks the FR-1.5 stability guarantee downstream features depend
on.

**D-9 — Bypass and loss keys are slugs, not a fourth identifier namespace.** They are local join
keys, not citation targets. Slugs keep the join readable inside a table cell and avoid doubling the
uniqueness and resolution checking surface.

**D-10 — A boolean `In main log` column plus a separate `Role` column.** FR-13's verification demands
a boolean with no blanks, while the evidence base naturally wants to say "n/a — peer sink". The split
preserves both: a crisp boolean answering one precisely worded question, and a `Role` column carrying
the structural nuance.

**D-11 — The overlap-triage table records `non-overlapping` verdicts too.** FR-24 does not require
it. It is included because otherwise "which claims overlap" is an unfalsifiable authoring choice; a
recorded triage over a reproducible heading enumeration makes the selection auditable, which is what
FR-24.1's per-overlap determination presupposes.

**D-12 — Determination rules for both reconciliation passes are written into the artifacts, not left
to the author.** `map-09 §1.0` and `§2.0` state the `confirms`/`refines`/`contradicts` and
`agrees`/`extends`/`contradicts` rules, including "generation drift is not contradiction" and
"silence is not contradiction". Without them, FR-23.2 and FR-24.2 would promote findings
inconsistently and the resulting register would be noise.

**D-13 — Check scripts are `spec-memory` artifacts, never repo tooling.** They are not committed as
repo documentation or tooling (`scope.md` O3, NFR-7), not added to CI, and restricted to a read-only
command whitelist so that running a check cannot itself violate NFR-4. A check that would need to
execute application code is not written; the corresponding claim stays an unknown instead.

**D-14 — The §2.14 site count is the row count of its mandatory-site table: 36 sites, 37 token
instances.** The confirmed draft stated **32 sites / 34 token instances** over a table holding 33
rows, and justified the site/instance gap with FR-13's three partition captions. Both figures were
wrong, for two independent reasons. (1) Two rows each covered more than one heading —
`map-03 §2.1`/`§2.3` and `map-05 §3.1`/`§3.2`/`§3.3` — so the row count was not the site count, even
though §2.14's placement rule defines a site as one heading or table caption. Those rows are now
split, one row per heading, which is what makes V4 rule (k1) a straight iteration over the table.
(2) The gap was attributed to the wrong site: FR-13's three captions are three sites with one token
each (§4.4) and contribute nothing to it, while the one genuine gap — `map-04 §5.1`, which needs an
`enum:` token and a command token because the grammar admits one `predicate=` each — was never
counted. Corrected totals are 36 sites and 37 instances (`map-02` 6, `map-03` 5, `map-04` 4 sites /
5 instances, `map-05` 14, `map-06` 5, `map-08` 1, `map-09` 1). Nothing moved between the mandatory
list and the no-completeness-claim allowlist, and no artifact, section number, check ID, identifier,
or risk changed. The two downstream restatements of the total — the Requirement Traceability
postscript and V4 rule (k)'s "and the other N sites" — are corrected with it, because a stale
duplicate of the total is the same defect in a second location.

**D-15 — Five of six V9 clauses tested a textual shadow of their obligation, and the repair is a rule,
not six patches.** V9(a) tested absolute working-tree cleanliness where NFR-4 constrains this
feature's delta, and was simultaneously *vacuous* because `git status --porcelain` collapses the
untracked `.specs/` to one entry. V9(b) asserted byte-identity with no baseline to compare against and
no hashing tool in the whitelist. V9(c) counted mentions of `git ls-remote` where NFR-4.1 *requires*
the deliverable to disclose that query in several places. V9(d) tested `^---`, markdown's own section
separator. V9(f) tested secret-shaped strings where FR-21.3 requires naming an env-var. Each conflated
a mention with an act, or an absolute with a relative, or a name with a value — so each failed a
*correct* artifact by construction, and every one was non-advisory. The general repair is the
check-design rule in §6: state the obligation, then ask whether a correct artifact can fail the
predicate. The alternative considered and rejected was carving per-case exceptions, which is how V9(e)
reached six restatements of one ban; exceptions accumulate, a corrected predicate does not.
