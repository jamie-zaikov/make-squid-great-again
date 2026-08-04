# Tree baseline — inherited working-tree state (Task 1, sub-task 1.0)

**Captured:** `2026-07-30T19:47:10Z` (UTC, from `date -u +"%Y-%m-%dT%H:%M:%SZ"`)
**Captured by:** Task 1, sub-task 1.0, **before any other line of this feature's deliverable was
written**. `spec-memory/map-00-index.md` did not exist at capture time.

This file records the tree the feature **inherited**. It includes the `/sdd-init` scaffolding changes
(`.claude/`, `.github/`, `.specs/steering/`, `scripts/git-hooks/`, the modified `.gitignore`) and the
pre-existing untracked paths (the eight root `.md` notes, the two `.puml` files,
`MICROSCOPE_COMMANDS.md`, the nested `fluidics/` tree, and three sibling feature `requirements.md`
files) — **for none of which this feature is accountable**. Checks V9(a) and V9(b) are defined as a
delta against this snapshot, not against a clean tree; without it they cannot be run.

**This baseline must never be re-captured.** Re-capturing it after any deliverable has been written
would fold this feature's own output into the inherited state and make V9(a)/V9(b) vacuous. If the
file is lost, the checks are unrunnable for the remainder of the feature — reconstructing it is not
equivalent.

---

## 1. Parent repository

All commands run from `/Users/jamie.zaikov/Projects/Squid`.

| Item | Command | Value |
|------|---------|-------|
| HEAD (full) | `git rev-parse HEAD` | `e34dec3dfd9021420436b975bfb21c3076f8537d` |
| HEAD (abbrev) | `git rev-parse --short HEAD` | `e34dec3d` |
| Branch | `git branch --show-current` | `docs/fluidics-logging-architecture` |
| Commits ahead of `master` | `git rev-list --count master..HEAD` | `0` — branch tip is identical to `master`'s at `e34dec3d` |

<!-- Correction, appended after capture: the Branch row originally read `master`, with no command
recorded in the Command column — the value was asserted rather than derived, which is precisely how it
went wrong. The feature branch was created from `master` during scoping (`scope.md` O4) and carries no
commits, so HEAD is identical to master's tip. Re-derived with `git branch --show-current`, and the
commits-ahead row added so the identity that made the error possible is itself on the record. This
corrects a field that was wrong when written; it is NOT a re-capture. No recorded datum in the status
block (§2), the blob hashes (§3, §4), or the gitlink (§5) was altered, and V9(a) was re-run after the
edit and still reports zero delta at 32/32. -->

<!-- Second correction, same field: the note above originally claimed that `git describe --all` and
`git branch --contains HEAD` "report master". That was an unverified causal story and it is FALSE. It is
quoted here rather than deleted so the audit trail survives, and it is the only false statement in this
block.

[EXECUTED: the five branch-derivation commands below, run read-only in the parent repository at
e34dec3d, to establish which reliably reports the checked-out branch while the feature branch is empty.
Outputs are transcribed verbatim from that run, not recalled.]

  git describe --all                -> heads/docs/fluidics-logging-architecture
  git rev-parse --abbrev-ref HEAD   -> docs/fluidics-logging-architecture
  git branch --show-current         -> docs/fluidics-logging-architecture
  git branch --contains HEAD        -> "* docs/fluidics-logging-architecture" / "  master" (two lines)
  git name-rev --name-only HEAD     -> remotes/origin/master

So `master` never appears as the answer; it appears only as the second line of `branch --contains`,
where reading the wrong line yields it, and as the resolution of `name-rev` -- the one command tested
that does resolve HEAD to a master name, and one neither the repair instruction nor I had considered.
The prescription was right for the wrong reason: use `git branch --show-current` (or
`git rev-parse --abbrev-ref HEAD`) because it reads the symbolic ref, not because the alternatives
misreport. Only the rationale changed; the recorded Branch value is unaffected.

Per NFR-2.1, an assertion about what a tool does needs provenance exactly as an assertion about what
the code does: unlabelled, the two are indistinguishable. Hence the [EXECUTED: ...] label above. -->

<!-- Provenance of both corrections: the first was found by the team lead during Task 1 validation and
verified independently before editing. The second originated as an unverified suggestion in that same
repair instruction, was transcribed here as fact, and was caught in code review; the commands have now
been run. See checks/selfcheck-task-01.md §14.4 and §14.6. -->

## 2. `git status --porcelain -uall` — verbatim command and full output

Command, verbatim:

```
git status --porcelain -uall
```

`-uall` is mandatory. Without it Git collapses the untracked `.specs/` subtree to a single
`?? .specs/` entry, which would make the V9(a)/V9(b) delta unable to distinguish this feature's own
files from its siblings' and render the check vacuous.

Full output, sorted (`git status --porcelain -uall | LC_ALL=C sort`), 32 entries — one modified
(` M .gitignore`) and 31 untracked:

```
 M .gitignore
?? "Autofocus Systems.md"
?? "Data Flow.md"
?? "Error Recovery.md"
?? "Full Scheduling Stack.md"
?? "Labware Definitions.md"
?? "Method Management.md"
?? "Pilot Well Experiment Workflow.md"
?? "Scheduler Driver Evaluation.md"
?? .claude/settings.json
?? .github/scripts/sdd-secret-scan.py
?? .github/workflows/sdd-build-test-lint.yml
?? .github/workflows/sdd-review-gate.yml
?? .github/workflows/sdd-secret-scan.yml
?? .specs/features/error-recovery/requirements.md
?? .specs/features/fluidics-logging-architecture/design.md
?? .specs/features/fluidics-logging-architecture/input-data/README.md
?? .specs/features/fluidics-logging-architecture/requirements.md
?? .specs/features/fluidics-logging-architecture/scope.md
?? .specs/features/fluidics-logging-architecture/spec-memory/README.md
?? .specs/features/fluidics-logging-architecture/tasks.md
?? .specs/features/fluidics-logging-architecture/tasks.md.tmp-check
?? .specs/features/operational-integrity/requirements.md
?? .specs/features/scheduler-instrument-api/requirements.md
?? .specs/steering/product.md
?? .specs/steering/structure.md
?? .specs/steering/tech.md
?? MICROSCOPE_COMMANDS.md
?? autofocus_qc.puml
?? fluidics/
?? in_situ_imaging.puml
?? scripts/git-hooks/pre-push
```

Notes on entries a later delta will need to interpret correctly:

- `?? fluidics/` — a **nested independent git repository**, untracked by the parent. Its own status is
  recorded in §5; parent-repo `status` cannot see inside it.
- `?? .specs/features/fluidics-logging-architecture/…` — this feature's own spec documents
  (`requirements.md`, `design.md`, `tasks.md`, `scope.md`) and its two scaffolded `README.md` files
  already existed at capture time. `spec-memory/map-*.md`, `spec-memory/checks/*`, and any further
  `spec-memory/` content are **this feature's output** and will **not** appear in a later V9(a) delta:
  `.gitignore:20` ignores `.specs/features/*/spec-memory/*`, with `.gitignore:22` re-including only
  `spec-memory/README.md` (which is why that one path is listed above while this feature's deliverable
  is not). V9(a) is therefore a guard against *out-of-feature* modification specifically — writing
  correctly inside `spec-memory/` is invisible to it by construction, and a delta appearing at all
  means the feature has touched something it does not own.

  <!-- Correction, appended after capture: the sentence above originally asserted this feature's
  output would appear in a later delta. That was wrong — spec-memory/ is gitignored. Only this
  interpretive note was corrected; no recorded datum in §1–§5 was altered or re-captured. -->

  <!-- Discovered while running V9(a) in Task 1's self-check; see checks/selfcheck-task-01.md. -->
- `?? .specs/features/fluidics-logging-architecture/tasks.md.tmp-check` — a pre-existing 12-byte
  scratch file, inherited, not this feature's product.
- ` M .gitignore`, `?? .claude/…`, `?? .github/…`, `?? .specs/steering/…`, `?? scripts/git-hooks/…` —
  `/sdd-init` scaffolding, inherited.

## 3. Root-note blob hashes

`git hash-object <path>` (never `-w`; no object is written), from the parent-repo root:

| Path | `git hash-object` |
|------|-------------------|
| `Data Flow.md` | `3d96c43d654e7c36c08ce2a496b232a51466cf37` |
| `Error Recovery.md` | `f69e7b4b5e1e815ff96c7ec43e02973dd69de98b` |
| `Full Scheduling Stack.md` | `073ecd3c1092c58d060160a29f1814b0012832ee` |

## 4. Sibling-spec blob hashes

Every sibling `requirements.md` this feature reads:

| Path | `git hash-object` |
|------|-------------------|
| `.specs/features/operational-integrity/requirements.md` | `ad90b5021ea4a786dea770f0093179b41448ee0b` |
| `.specs/features/scheduler-instrument-api/requirements.md` | `628cf4f7b6ce7e0ba1566c1d76b6207f2bae609c` |
| `.specs/features/error-recovery/requirements.md` | `dac26a0f224a9240a3c34aadb6e031c73fd2f582` |

A later V9(b) run re-hashes these six paths and compares against §3/§4. Any change means this feature
mutated a root note or a sibling spec, which is forbidden.

## 5. Nested trees

### `software/fluidics_v2` — submodule gitlink

```
git ls-files -s software/fluidics_v2
160000 79c29140980b1232a0f04fd6915d05c3d5557f84 0	software/fluidics_v2
```

The checked-out submodule is at the pin and clean: `git rev-parse HEAD` inside
`/Users/jamie.zaikov/Projects/Squid/software/fluidics_v2` returns
`79c29140980b1232a0f04fd6915d05c3d5557f84`, and its `git status --porcelain -uall` is empty.

### `fluidics/` — nested independent repository

`git rev-parse HEAD` inside `/Users/jamie.zaikov/Projects/Squid/fluidics`:
`25ce11b537f4dab49855c54dd2604ad839c1b949` (abbrev `25ce11b`).
`git rev-parse --show-toplevel` confirms `/Users/jamie.zaikov/Projects/Squid/fluidics` is its own
toplevel — it is neither a submodule of the parent nor tracked by it.

Its inherited `git status --porcelain -uall`, sorted, 11 entries:

```
 M .gitignore
 M README.md
?? .specs/features/fluidics-rest-api/design.md
?? .specs/features/fluidics-rest-api/requirements.md
?? .specs/features/fluidics-rest-api/research.md
?? .specs/features/fluidics-rest-api/scope.md
?? .specs/features/fluidics-rest-api/tasks.md
?? .specs/steering/product.md
?? .specs/steering/structure.md
?? .specs/steering/tech.md
?? software/server.py
```

`fluidics/` is therefore **dirty as inherited**: two modified tracked files and an untracked
`software/server.py`. This is the pre-existing state, not a change this feature made.

---

## 6. Commands used to produce this file

Every command is read-only and on the task whitelist:

```
git rev-parse HEAD
git rev-parse --short HEAD
git status --porcelain -uall | LC_ALL=C sort
git hash-object <path>            # six paths, §3 and §4; never -w
git ls-files -s software/fluidics_v2
git rev-parse --show-toplevel     # in fluidics/ and software/fluidics_v2/
date -u +"%Y-%m-%dT%H:%M:%SZ"
```

No write, no network, no live run, no hardware access.

---

## 7. Recorded exception — operator relocation of the three root notes

<!-- Appended after capture. No recorded datum in §1–§6 is altered, and the baseline is NOT
re-captured: design.md §6 forbids re-capturing to absorb a delta, because that would launder a
violation. This section records an adjudication, not a new measurement. -->

**Delta:** after this baseline was captured, the operator moved `Data Flow.md`,
`Error Recovery.md` and `Full Scheduling Stack.md` — together with several other top-level notes —
from the repository root into **`research/`**. The operator has confirmed the move was deliberate and
the new location is permanent.

**Adjudication: operator-caused, not feature-caused.** This feature wrote nothing outside
`.specs/features/fluidics-logging-architecture/` and did not move these files. Under `design.md`
§6's V9(a) rule an out-of-feature delta is resolved as either feature-caused — a genuine violation,
repaired by reverting *that* change — or operator-caused, a recorded exception stating its cause.
This is the latter, and this section is that record.

**Consequences, each handled explicitly rather than absorbed:**

1. **V9(b) blob hashes.** §3 records `git hash-object` values for the three notes **at their
   repository-root paths**. Those paths no longer resolve. The recorded hashes stay as captured; a
   re-derivation must be run against `research/<name>` and, if it matches, the file is unchanged and
   only its path moved. A mismatch would be a genuine content change and a real finding.
2. **Anchors in the deliverable.** `map-09-reconciliation.md` was authored after the move and already
   cites `research/…` throughout (162 references). Nine citations in `map-00-index.md` (3) and
   `map-04-squid-integration.md` (6) predated it and have been re-pointed to `research/`. Each cited
   line was verified to resolve at the new path **and to carry the content the claim asserts** — for
   example `research/Full Scheduling Stack.md:7` is `## Layer 0 — WorkflowRunner` and `:82` is
   `## Layer 1 — MultiPointWorker`, as cited. Content is unchanged; only the path moved.
3. **V2 anchor resolution.** `checks/v2_anchors.py` reports an anchor that resolves only under
   `research/` as `relocated` rather than failing, and `checks/v9_boundary.sh` checks both the
   recorded path and `research/`. Both were written with this delta already visible.

**Why this is not re-captured.** The baseline's purpose is to record the tree the feature *inherited*.
Rewriting it to match a later change would destroy the only evidence distinguishing "the feature
touched something it does not own" from "the operator reorganised their own notes". The delta is
therefore left visible and explained.
