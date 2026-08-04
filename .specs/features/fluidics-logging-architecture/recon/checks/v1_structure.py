#!/usr/bin/env python3
"""V1 -- Existence and reachability (`design.md` §6, V1 row).

Obligation
    Enumerate `spec-memory/map-*.md`; assert `map-00` exists; assert every
    relative link and every artifact named in `map-00 §1.1` resolves to a file in
    the set, and vice versa -- no orphan artifact, no dangling index row. Plus
    NFR-7: the harness and the deliverable are `spec-memory` supporting
    artifacts, never repo tooling and never repo documentation.

Discharges
    FR-1, FR-1.1 (section existence), NFR-7.

Check-design rule applied to this check
    Could a *correct* set fail?
    - The index row cites an artifact by filename; matching is on the filename as
      written, and a row that cites `map-05-system-logging.md` while the file is
      `map-05-system-logging.md` passes trivially. The failure modes it can
      actually catch are a renamed file and a row for a file never written.
    - NFR-7 is tested as three properties of *location and wiring* -- deliverable
      under `spec-memory/`, nothing tracked by git, no check script referenced
      from a CI or build file -- rather than as a count of the word "CI", which
      would fail an artifact that legitimately explains why it is not CI.

Read-only. Runs `git ls-files` and `rg` through the whitelist gate of `_common.run`.
Exit: 0 all pass, 1 at least one failure, 3 could not run.
"""

from __future__ import annotations

import re
import sys

import _common as C

CHECK = "V1 Existence and reachability -- checks/v1_structure.py"

# FR-1.1: the entry point's own top-level sections (map-00 §1.1 describes them).
MAP00_REQUIRED_SECTIONS = ("0", "1", "2", "3", "4")

# Files that would mean a check script had become repo tooling (D-13, NFR-7).
WIRING_GLOBS = (
    ".github/**",
    "Makefile",
    "makefile",
    "pyproject.toml",
    "setup.cfg",
    "setup.py",
    "tox.ini",
    "noxfile.py",
    ".pre-commit-config.yaml",
    "*.yml",
    "*.yaml",
    "*.cfg",
    "*.toml",
)

LINK_RE = re.compile(r"\[[^\]]*\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)")
MAPFILE_RE = re.compile(r"(map-\d\d[a-z0-9-]*\.md)")


def main():
    arts = C.artifacts()
    if not arts:
        C.die_unrunnable(CHECK, f"no {C.ARTIFACT_GLOB} found under {C.SPEC_MEMORY}")

    rep = C.Report(
        CHECK,
        "the deliverable set is exactly spec-memory/map-*.md, map-00 exists, the "
        "index and the file system agree in both directions, every relative link "
        "resolves, and neither deliverable nor harness is wired into the repo",
        limitations=[
            "Reachability is a file-system property. That a row's *description* "
            "matches the artifact's content is V10's manual pass, not this check.",
        ],
    )
    names = [a.name for a in arts]

    # -- 1. the set, and the entry point -------------------------------
    rep.add("artifact-set", C.PASS if len(arts) == 10 else C.FAIL,
            f"{len(arts)} artifacts: {', '.join(names)}"
            + ("" if len(arts) == 10 else " -- map-00 §1.1 declares ten"),
            count=len(arts))
    index = C.artifact_by_name("map-00-index.md")
    if index is None:
        rep.add("entry-point", C.FAIL, "map-00-index.md is absent; the set has no entry point")
        rep.finish()
    rep.add("entry-point", C.PASS, "map-00-index.md exists")

    # -- 2. index row <-> file, both directions ------------------------
    win = index.section_subtree("1.1")
    if win is None:
        rep.add("index-table", C.FAIL, "map-00 §1.1 does not exist, so the index cannot be read")
        cited = set()
    else:
        cited = set()
        rows = 0
        for t in index.tables:
            if not (win[0] <= t.header_line <= win[1]):
                continue
            cols = [C.normalise_column(c) for c in t.columns]
            hits = [i for i, c in enumerate(cols) if c.startswith("artifact")]
            if not hits:
                continue
            col = hits[0]
            for lineno, cells in zip(t.row_lines, t.rows):
                if col >= len(cells):
                    continue
                rows += 1
                for m in MAPFILE_RE.finditer(cells[col]):
                    cited.add(m.group(1))
        rep.add("index-table", C.PASS if rows else C.FAIL,
                f"map-00 §1.1 index table read: {rows} rows, {len(cited)} artifacts cited",
                count=rows)
        dangling = sorted(cited - set(names))
        orphan = sorted(set(names) - cited)
        rep.add("no-dangling-index-row", C.PASS if not dangling else C.FAIL,
                "every artifact named in map-00 §1.1 exists" if not dangling
                else f"index rows naming no file: {dangling}", count=len(dangling))
        rep.add("no-orphan-artifact", C.PASS if not orphan else C.FAIL,
                "every artifact has an index row" if not orphan
                else f"files with no index row: {orphan}", count=len(orphan))

    # -- 3. relative links ---------------------------------------------
    bad_links = []
    n_links = 0
    for a in arts:
        for lineno, line in a.visible_lines(skip_fences=True, skip_region=False):
            for m in LINK_RE.finditer(line):
                target = m.group(1)
                if target.startswith(("http://", "https://", "mailto:", "#")):
                    continue
                n_links += 1
                path = target.split("#", 1)[0]
                if not path:
                    continue
                cand = (a.path.parent / path).resolve()
                if not cand.exists():
                    bad_links.append(f"{a.name}:{lineno} -> {target}")
    rep.add("relative-links", C.PASS if not bad_links else C.FAIL,
            (f"{n_links} relative link(s) resolve" if n_links
             else "the set carries no relative markdown link; cross-references are "
                  "the `map-NN §x.y` form, which V6 resolves")
            if not bad_links else f"{len(bad_links)} unresolved",
            details=bad_links[:20], count=n_links)

    # -- 4. backticked artifact filenames ------------------------------
    bad_refs = []
    for a in arts:
        for lineno, line in a.visible_lines(skip_fences=False, skip_region=False):
            for m in MAPFILE_RE.finditer(line):
                if m.group(1) not in names:
                    bad_refs.append(f"{a.name}:{lineno} names {m.group(1)}, which is not in the set")
    rep.add("artifact-filename-references", C.PASS if not bad_refs else C.FAIL,
            "every map-NN filename mentioned anywhere in the set resolves to a file"
            if not bad_refs else f"{len(bad_refs)} reference(s) to a non-existent artifact",
            details=bad_refs[:20], count=len(bad_refs))

    # -- 5. FR-1.1 section existence -----------------------------------
    missing = [s for s in MAP00_REQUIRED_SECTIONS
               if not any(h.number == s and h.level == 2 for h in index.headings)]
    rep.add("map-00-sections", C.PASS if not missing else C.FAIL,
            f"map-00 carries top-level §{', §'.join(MAP00_REQUIRED_SECTIONS)}"
            if not missing else f"map-00 is missing top-level section(s): {missing}")
    shapeless = []
    for a in arts:
        tops = [h for h in a.headings if h.level == 2]
        if not tops:
            shapeless.append(f"{a.name}: no numbered `##` heading")
        if not any(l.startswith("_Provenance:") for l in a.lines):
            shapeless.append(f"{a.name}: no `_Provenance:` line")
    rep.add("artifact-shape", C.PASS if not shapeless else C.FAIL,
            "every artifact carries numbered top-level headings and provenance"
            if not shapeless else "; ".join(shapeless), details=shapeless)

    # -- 6. NFR-7: location and wiring ---------------------------------
    outside = [a.name for a in arts if a.path.parent != C.SPEC_MEMORY]
    rep.add("nfr-7-location", C.PASS if not outside else C.FAIL,
            f"all artifacts live under {C.SPEC_MEMORY.relative_to(C.REPO_ROOT)}"
            if not outside else f"artifacts outside spec-memory/: {outside}")
    # The scaffolded `spec-memory/README.md` is tracked on purpose -- `.gitignore`
    # ignores `spec-memory/*` and re-includes exactly that one file -- so the
    # obligation is over the *deliverable and the harness*, not over the directory.
    try:
        rc, out, err = C.run(["git", "ls-files", "--",
                              f"{C.FEATURE_REL}/spec-memory/map-*.md",
                              f"{C.FEATURE_REL}/spec-memory/checks"])
    except C.NotWhitelisted as exc:
        rep.add("nfr-7-untracked", C.FAIL, f"could not run the check: {exc}")
    else:
        tracked = [l for l in out.split("\n") if l.strip()]
        rep.add("nfr-7-untracked", C.PASS if not tracked else C.FAIL,
                "no map-*.md and no checks/ path is tracked by git, so neither the "
                "deliverable nor the harness is committed as repo tooling or "
                "documentation (the scaffolded spec-memory/README.md is tracked by "
                "the framework's own .gitignore re-include and is out of scope)"
                if not tracked else f"{len(tracked)} tracked path(s): {tracked[:5]}",
                count=len(tracked))
    script_names = sorted(p.name for p in C.CHECKS_DIR.glob("v*.py")) + \
        sorted(p.name for p in C.CHECKS_DIR.glob("v*.sh")) + ["table-spec.json", "checks/"]
    # one rg per script name keeps the report attributable
    wired = []
    for name in script_names:
        c = ["rg", "-n", "--no-messages", "--fixed-strings"]
        for g in WIRING_GLOBS:
            c += ["--glob", g]
        c += [name, "."]
        try:
            rc, out, err = C.run(c)
        except C.NotWhitelisted as exc:
            wired.append(f"could not run the check: {exc}")
            break
        if rc == 2 and err.strip():
            wired.append(f"rg error while searching for {name}: {err.strip().splitlines()[0]}")
            continue
        for line in out.split("\n"):
            if line.strip():
                wired.append(f"{name} referenced at {line.strip()[:120]}")
    rep.add("nfr-7-not-wired", C.PASS if not wired else C.FAIL,
            "no check script or the checks/ directory is referenced from any CI "
            "workflow, Makefile, pyproject or pre-commit config" if not wired
            else f"{len(wired)} wiring reference(s)", details=wired[:20], count=len(wired))

    rep.finish()


if __name__ == "__main__":
    sys.exit(main())
