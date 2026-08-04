#!/usr/bin/env python3
"""V2 -- Anchor resolution (`design.md` §6, V2 row; revision guard applies).

Obligation
    Extract backticked `path:line[-line]` tokens, apply `map-00 §1.3`'s path-root
    table, `stat` the file, compare the cited line against `wc -l`. Emit
    unresolved and out-of-range anchors. Draw NFR-1's ten-claim content sample
    deterministically and print it so it is re-drawable.

Discharges
    NFR-1, NFR-1.1, and every "anchored" clause.

STATED LIMITATION -- the one that matters most about this check
    **It proves the cited line exists. It does not prove the line says what the
    claim says.** A line number in a ~10,000-line file resolves whether or not
    the content behind it was ever read, and it keeps resolving after the file
    changes. Content correctness is V10's sampled manual pass over the sample
    this script prints; the two seeded errata of `design.md` §4.3 exist precisely
    because a wrong anchor passed a resolution check.

Revision guard (`design.md` §6, evaluated FIRST)
    V2 asserts something about the *environment*, so before any anchor is
    resolved: parent HEAD equals what `map-00 §2.1` records, the
    `software/fluidics_v2` gitlink equals the recorded pin, the submodule is
    actually checked out, and `fluidics/` is present at the recorded tip. If any
    of those fails, V2 reports **blocked** -- not pass and not fail -- and
    evaluates nothing further, because its results are meaningless against a
    different tree.

Check-design rule applied to this check
    Could a *correct* deliverable fail?
    - A bare `filename:line` is never an anchor (NFR-1.1) and appears
      legitimately on an errata row as the *superseded* claim. Those are reported
      as a separate class, and an occurrence accompanied by an `FLA-E-`
      identifier is not counted as an unresolved anchor.
    - `operational-integrity/requirements.md:139-147` is the citation form
      `design.md` §4.11 mandates, and it is not one of §1.3's three roots. It is
      resolved by a documented sibling-spec fallback and reported as such.
    - The three root notes were relocated into `research/` by an operator
      (`map-09 §2.4` records the byte-identity across the move). Anchors are
      retried there and reported as `relocated`, never silently passed.

Read-only. File existence and length are read in-process; `stat` and `wc -l`
would return the same two numbers, and neither can write.
Exit: 0 all pass, 1 at least one failure, 2 blocked, 3 could not run.
"""

from __future__ import annotations

import re
import sys

import _common as C

CHECK = "V2 Anchor resolution -- checks/v2_anchors.py"

# A known file inside the submodule, used to prove it is actually checked out
# rather than an empty gitlink directory.
SUBMODULE_WITNESS = "software/fluidics_v2/software/fluidics/control/controller.py"
SAMPLE_MIN = 10


def revision_guard(rep):
    """Evaluate the guard. Returns True when V2 may proceed."""
    recorded = C.recorded_revisions()
    if not recorded.get("parent") or not recorded.get("pinned") or not recorded.get("sf"):
        rep.add("revision-guard", C.BLOCKED,
                f"map-00 §2.1 does not yield all three revisions (got {sorted(recorded)}); "
                "the guard has nothing to compare the tree against")
        return False

    problems = []
    details = []

    try:
        rc, out, err = C.run(["git", "rev-parse", "HEAD"])
    except C.NotWhitelisted as exc:
        rep.add("revision-guard", C.BLOCKED, f"could not run the guard: {exc}")
        return False
    head = out.strip()
    details.append(f"parent HEAD          = {head}")
    details.append(f"map-00 §2.1 records  = {recorded['parent']}")
    if head != recorded["parent"]:
        rc2, out2, _ = C.run(["git", "rev-parse", "--verify", "--quiet",
                              recorded["parent"] + "^{commit}"])
        still = "yes" if out2.strip() else "no"
        problems.append(
            f"parent HEAD is {head[:8]}, map-00 §2.1 records {recorded['parent'][:8]} "
            f"(recorded commit still present in this repository: {still})")
        details.append(
            "Resolution, per design.md §6: restore the tree to the recorded revision, "
            "or -- a spec-owner decision, recorded, not a harness override -- re-derive "
            "and update map-00 §2.1, which is the table this guard reads. Determining "
            "whether the drift touched any anchored path needs `git diff --name-only "
            "<recorded> HEAD`, which is outside the check whitelist and is therefore an "
            "out-of-band adjudication step.")

    try:
        rc, out, err = C.run(["git", "ls-files", "-s", "software/fluidics_v2"])
    except C.NotWhitelisted as exc:
        rep.add("revision-guard", C.BLOCKED, f"could not run the guard: {exc}")
        return False
    m = re.search(r"^160000\s+([0-9a-f]{40})\s", out.strip())
    gitlink = m.group(1) if m else None
    details.append(f"fluidics_v2 gitlink  = {gitlink}")
    if gitlink != recorded["pinned"]:
        problems.append(f"submodule gitlink is {gitlink}, recorded pin is {recorded['pinned']}")

    witness = C.REPO_ROOT / SUBMODULE_WITNESS
    details.append(f"submodule checked out= {witness.exists()} ({SUBMODULE_WITNESS})")
    if not witness.exists():
        problems.append("the software/fluidics_v2 submodule is not checked out; every "
                        "`fv2/` anchor would fail at once")

    sf_root = C.REPO_ROOT / "fluidics"
    if not sf_root.is_dir():
        problems.append("fluidics/ is absent; every `sf/` anchor would fail at once")
        details.append("fluidics/ HEAD       = <absent>")
    else:
        rc, out, err = C.run(["git", "rev-parse", "HEAD"], cwd=sf_root)
        sf_head = out.strip()
        details.append(f"fluidics/ HEAD       = {sf_head}")
        if sf_head != recorded["sf"]:
            problems.append(f"fluidics/ is at {sf_head}, recorded tip is {recorded['sf']}")

    if problems:
        rep.add("revision-guard", C.BLOCKED,
                f"{len(problems)} guard assertion(s) fail; V2 evaluates nothing further",
                details=problems + ["--- guard detail ---"] + details)
        return False
    rep.add("revision-guard", C.PASS,
            "parent HEAD, submodule pin, submodule checkout and fluidics/ tip all "
            "match map-00 §2.1", details=details)
    return True


def main():
    if not C.artifacts():
        C.die_unrunnable(CHECK, f"no {C.ARTIFACT_GLOB} found under {C.SPEC_MEMORY}")

    rep = C.Report(
        CHECK,
        "every backticked path:line anchor in the set resolves through map-00 §1.3 "
        "to a file that exists, and the cited line is within that file",
        limitations=[
            "It proves the line EXISTS, not that the line SAYS what the claim says. "
            "Content correctness is the V10 manual pass over the sample printed below.",
            "The sibling-spec citation form (`<feature>/requirements.md:<range>`) is "
            "not one of §1.3's roots; it is resolved by a documented fallback and "
            "counted separately.",
            "Anchors resolved only under `research/` are reported as `relocated`: the "
            "bytes are the recorded ones (map-09 §2.4) but the path in §1.3's terms "
            "no longer exists.",
        ],
    )

    if not revision_guard(rep):
        rep.finish()

    unresolved, out_of_range, bare, sibling, relocated = [], [], [], [], []
    anchored_claims = []  # (artifact, line, text) in document order, deduplicated
    total = 0
    lengths = {}

    for a in C.artifacts():
        for lineno, line in a.visible_lines(skip_fences=False, skip_region=False):
            hits = list(C.ANCHOR_RE.finditer(line))
            if not hits:
                continue
            claim_recorded = False
            for m in hits:
                raw_path, start, stop = m.group(1), int(m.group(2)), m.group(3)
                if "/" not in raw_path and "." not in raw_path:
                    continue  # not path-shaped: `§3.2`-like noise cannot reach here anyway
                total += 1
                target, how = C.resolve_anchor_path(raw_path)
                where = f"{a.name}:{lineno}"
                if how == "unresolved":
                    if "/" not in raw_path:
                        # NFR-1.1: a bare filename is never an anchor. On an errata
                        # row it is the superseded claim being named, which NFR-10.1
                        # requires, so it is not a defect there.
                        if "FLA-E-" in line:
                            bare.append(f"{where} `{raw_path}:{start}` (errata row, exempt)")
                        else:
                            bare.append(f"{where} `{raw_path}:{start}` (bare filename, "
                                        f"no errata identifier on the line)")
                            unresolved.append(f"{where} `{raw_path}:{start}`")
                    else:
                        unresolved.append(f"{where} `{raw_path}:{start}` -> {target}")
                    continue
                if how == "sibling":
                    sibling.append(f"{where} `{raw_path}` -> {target.relative_to(C.REPO_ROOT)}")
                elif how == "relocated":
                    relocated.append(f"{where} `{raw_path}` -> {target.relative_to(C.REPO_ROOT)}")
                key = str(target)
                if key not in lengths:
                    try:
                        with open(target, "rb") as fh:
                            lengths[key] = sum(1 for _ in fh)
                    except OSError as exc:
                        lengths[key] = -1
                        unresolved.append(f"{where} `{raw_path}` unreadable: {exc}")
                n = lengths[key]
                if n < 0:
                    continue
                last = int(stop) if stop else start
                if start < 1 or last > n or last < start:
                    out_of_range.append(f"{where} `{raw_path}:{m.group(2)}"
                                        f"{'-' + stop if stop else ''}` but the file has {n} lines")
                if not claim_recorded:
                    anchored_claims.append((a.name, lineno, line.strip()[:150]))
                    claim_recorded = True

    rep.add("anchors-extracted", C.PASS, f"{total} anchor token(s) over "
            f"{len(anchored_claims)} anchored claim line(s) in {len(C.artifacts())} artifacts",
            count=total)
    rep.add("unresolved", C.PASS if not unresolved else C.FAIL,
            "every anchor resolves to an existing file" if not unresolved
            else f"{len(unresolved)} anchor(s) resolve to no file",
            details=unresolved[:40], count=len(unresolved))
    rep.add("out-of-range", C.PASS if not out_of_range else C.FAIL,
            "every cited line is within its file" if not out_of_range
            else f"{len(out_of_range)} anchor(s) cite a line past end of file",
            details=out_of_range[:40], count=len(out_of_range))
    rep.add("bare-filename-anchors", C.PASS if not [b for b in bare if "exempt" not in b] else C.FAIL,
            f"{len(bare)} bare `filename:line` token(s), all on errata rows (NFR-1.1 "
            f"permits naming a superseded claim there)" if not [b for b in bare if "exempt" not in b]
            else f"{len(bare)} bare `filename:line` token(s), some outside an errata row",
            details=bare[:20], count=len(bare))
    rep.add("sibling-shorthand", C.PASS,
            f"{len(sibling)} citation(s) resolved by the `<feature>/requirements.md` "
            f"fallback of design.md §4.11/§2.13", details=sibling[:10], count=len(sibling))
    rep.add("relocated-paths", C.PASS if not relocated else C.MANUAL,
            "no anchor depends on the research/ relocation" if not relocated
            else f"{len(relocated)} anchor(s) resolve only under research/ -- "
                 "operator-caused relocation, adjudicated in map-09 §2.4",
            details=relocated[:20], count=len(relocated))

    # -- NFR-1's deterministic ten-claim sample ------------------------
    n = len(anchored_claims)
    if n == 0:
        rep.add("nfr-1-sample", C.FAIL, "no anchored claim found, so no sample can be drawn")
    else:
        k = max(1, n // SAMPLE_MIN)
        sample = anchored_claims[k - 1::k]
        while len(sample) < SAMPLE_MIN and k > 1:
            k -= 1
            sample = anchored_claims[k - 1::k]
        rep.add("nfr-1-sample", C.PASS,
                f"deterministic sample: every {k}th anchored claim in document order, "
                f"{len(sample)} claims drawn from {n} (re-draw with k={k})",
                details=[f"{i + 1}. {name}:{lineno}  {text}"
                         for i, (name, lineno, text) in enumerate(sample)],
                count=len(sample))
    rep.finish()


if __name__ == "__main__":
    sys.exit(main())
