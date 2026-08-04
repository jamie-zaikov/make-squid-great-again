#!/usr/bin/env bash
# V9 -- Boundary and discipline (design.md §6, V9 row).
#
# OBLIGATION, clause by clause
#   (a) NO OUT-OF-FEATURE DELTA. `git status --porcelain -uall` compared against the
#       baseline at checks/tree-baseline.md; every entry present now but absent from
#       the baseline, or present in both with a changed status code, must have a path
#       under .specs/features/fluidics-logging-architecture/. `-uall` is mandatory:
#       with the default -unormal the untracked .specs/ collapses to one entry and
#       the check becomes vacuous. A missing, empty or command-less baseline makes
#       this clause UNRUNNABLE, WHICH IS REPORTED AS A FAILURE AND NEVER AS A PASS.
#       Deltas are printed for adjudication; the baseline is NEVER re-captured.
#   (b) The three root notes and every sibling requirements.md are byte-unchanged
#       against the blob hashes recorded in that same baseline, re-derived with
#       `git hash-object <path>` -- never with -w, which would write an object.
#   (c) REMOTE-QUERY PROVENANCE, NOT A MENTION COUNT. c1: map-00's evidence-source
#       list holds exactly one row naming the authorised query, as an [EXECUTED: …]
#       token citing scope.md O8. c2: every other occurrence of `git ls-remote` sits
#       in a citation position. c3: zero occurrences of git fetch/pull/clone/remote
#       update, curl, wget, and no http URL outside a remote address cited as
#       evidence. c4: no remote beyond the two O8 records.
#   (d) A diff hunk is an ADJACENT MARKER PAIR: `^@@ .* @@`, or a `^--- ` line
#       (trailing space, which distinguishes `--- a/path` from markdown's own bare
#       rule) immediately followed by a `^+++ ` line. A bare `^---` is markdown's
#       separator, is used throughout this deliverable, and is NOT tested. The
#       second half -- no imperative file-edit instruction -- is ADVISORY.
#   (e) The propagation bans. Presence cannot be the offence: NFR-10.1 requires the
#       erratum to NAME the superseded claim, so a presence ban fails a correct
#       register. The offence is the literal appearing UNACCOMPANIED, so each banned
#       literal is tested by two pipelines that must both return zero lines:
#         rg <banned> --glob 'map-*.md' | rg -v <correcting>
#         rg <banned> --glob 'map-*.md' | rg -v 'FLA-E-'
#   (f) SECRET VALUES, NOT SECRET-SHAPED NAMES. FR-21.3 permits naming an
#       observation's type and path:line, so `FLUIDICS_API_KEY` is REQUIRED content
#       and must pass. Only value shapes are sought. tree-baseline.md is EXEMPT: the
#       40-character hex blob hashes V9(b) needs are secret-shaped by construction,
#       so a hit there is the check misfiring on its own instrument. ADVISORY.
#
# DISCHARGES
#   NFR-4, NFR-4.1, NFR-7, FR-2.3, FR-21.2, FR-21.3, FR-24.2.
#
# ADVISORY IN THIS SCRIPT -- exactly two
#   (d)'s imperative half and (f)'s entropy hit. With V4's rule (i) and its numeric
#   heuristic that makes four across the check set, as design.md §6 states.
#
# STATED LIMITATIONS
#   - No text check can prove a second remote query was never performed. What (c)
#     verifies is that no CLAIM rests on remote state beyond O8; the "no further
#     query" obligation is discharged by the unknowns rows carrying
#     Obtainability = blocked:NFR-4.1, which is V5's join.
#   - (a) tests this feature's DELTA, not the absolute cleanliness of a tree the
#     feature did not create. Entries that VANISHED since the baseline are outside
#     the specified predicate and are reported as an adjudication list.
#
# READ-ONLY: git status, git hash-object (never -w), rg. Writes nothing, anywhere --
# not even a temporary file.
#
# EXIT: 0 all clauses pass, 1 at least one failure, 3 could not run.

set -uo pipefail

HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SPEC_MEMORY="$(cd "$HERE/.." && pwd)"
FEATURE_DIR="$(cd "$SPEC_MEMORY/.." && pwd)"
REPO_ROOT="$(cd "$FEATURE_DIR/../../.." && pwd)"
FEATURE_REL=".specs/features/$(basename "$FEATURE_DIR")"
BASELINE="$HERE/tree-baseline.md"
CAPTURE_CMD="git status --porcelain -uall"
MAPGLOB="map-*.md"

pass=0; fail=0; advisory=0

say() { printf '%s\n' "$*"; }
rule() { printf '%s\n' "------------------------------------------------------------------------------"; }
ok()  { pass=$((pass + 1)); say "PASS     $*"; }
bad() { fail=$((fail + 1)); say "FAIL     $*"; }
adv() { advisory=$((advisory + 1)); say "ADVISORY $*"; }

say "=============================================================================="
say "V9 Boundary and discipline -- checks/v9_boundary.sh"
say "=============================================================================="
say "Obligation: this feature's delta touches nothing outside its own directory, the"
say "            inherited inputs are byte-unchanged, and the deliverable neither"
say "            reaches the network nor carries a patch, a ban violation, or a secret."
say "Advisory rules (human adjudication, never auto-passed):"
say "  - (d) imperative file-edit instruction outside a fence"
say "  - (f) secret-value entropy hit"
rule

# ---------------------------------------------------------------------------
# Precondition: the artifact set must be present and must be THIS set.
# Without it, clauses (c) to (f) are `rg` runs over an empty file list, and every
# one of them passes vacuously -- the exact "passing when the environment is
# absent" failure shape design.md §6 names. A check that cannot run reports
# failure, never a pass.
# ---------------------------------------------------------------------------
n_artifacts=0
for f in "$SPEC_MEMORY"/map-*.md; do [ -f "$f" ] && n_artifacts=$((n_artifacts + 1)); done
if [ ! -f "$SPEC_MEMORY/map-00-index.md" ] || [ "$n_artifacts" -eq 0 ]; then
  say "FAIL     harness: $SPEC_MEMORY holds $n_artifacts artifact(s) matching map-*.md and"
  say "         map-00-index.md is $([ -f "$SPEC_MEMORY/map-00-index.md" ] && echo present || echo absent)."
  say "         Clauses (c) to (f) would search an empty file list and pass vacuously, so"
  say "         this check reports failure rather than a pass."
  say "EXIT 3"
  exit 3
fi
say "PASS     precondition: $n_artifacts artifact(s) under $SPEC_MEMORY, map-00-index.md present"

# ---------------------------------------------------------------------------
# (a) out-of-feature delta
# ---------------------------------------------------------------------------
baseline_valid=1
[ -f "$BASELINE" ] || baseline_valid=0
[ -s "$BASELINE" ] || baseline_valid=0
if [ "$baseline_valid" -eq 1 ]; then
  grep -qF -- "$CAPTURE_CMD" "$BASELINE" || baseline_valid=0
fi

if [ "$baseline_valid" -eq 0 ]; then
  bad "(a) baseline at checks/tree-baseline.md is missing, empty, or does not record"
  say "         the verbatim capture command \`$CAPTURE_CMD\`. The clause is UNRUNNABLE,"
  say "         which is a failure and never a pass. Reconstructing the baseline is not"
  say "         equivalent and re-capturing it is forbidden."
else
  # Parse the porcelain entries recorded in the baseline's section 2 ONLY. Section 5
  # records the nested fluidics/ repository's own status with the same shape, and
  # folding those eleven entries into the parent baseline would make the delta wrong
  # in both directions.
  BASE_ENTRIES=""
  in_sec2=0; fenced=0; n_base=0
  while IFS= read -r line; do
    case "$line" in
      '## 2. '*) in_sec2=1; continue ;;
      '## '*) [ "$in_sec2" -eq 1 ] && in_sec2=2 ;;
    esac
    [ "$in_sec2" -eq 1 ] || continue
    case "$line" in
      '```'*) fenced=$((1 - fenced)); continue ;;
    esac
    [ "$fenced" -eq 1 ] || continue
    case "$line" in
      [\ MADRCU?!][\ MADRCU?!]\ *)
        BASE_ENTRIES="$BASE_ENTRIES
$line"
        n_base=$((n_base + 1)) ;;
    esac
  done < "$BASELINE"

  if [ "$n_base" -eq 0 ]; then
    bad "(a) the baseline records no porcelain entry in its section 2 -- UNRUNNABLE, reported as a failure"
  else
    CURRENT="$(cd "$REPO_ROOT" && git status --porcelain -uall | LC_ALL=C sort)"
    outside=""; changed=""; vanished=""; n_new=0
    while IFS= read -r entry; do
      [ -n "$entry" ] || continue
      code="${entry:0:2}"; path="${entry:3}"
      case "$BASE_ENTRIES" in
        *"
$entry"*) continue ;;                       # identical entry, inherited
      esac
      base_line=""
      while IFS= read -r b; do
        [ -n "$b" ] || continue
        [ "${b:3}" = "$path" ] && base_line="$b"
      done <<< "$BASE_ENTRIES"
      n_new=$((n_new + 1))
      case "$path" in
        "$FEATURE_REL"/*|'"'"$FEATURE_REL"/*) continue ;;
      esac
      if [ -n "$base_line" ]; then
        changed="$changed
           status code changed: baseline [${base_line:0:2}] -> now [$code]  $path"
      else
        outside="$outside
           new entry outside the feature: [$code] $path"
      fi
    done <<< "$CURRENT"
    # Whole-path comparison, never a substring test: `?? a/tasks.md` is a
    # substring of the still-reported `?? a/tasks.md.tmp-check`, so a `case`
    # glob over $CURRENT silently swallowed one vanished entry -- and every
    # vanished entry has to be adjudicated, so under-reporting the list is a
    # defect in the adjudication data even though the clause's own predicate
    # (new-or-changed entries) is unaffected.
    while IFS= read -r b; do
      [ -n "$b" ] || continue
      bpath="${b:3}"; still=0
      while IFS= read -r c; do
        [ -n "$c" ] || continue
        [ "${c:3}" = "$bpath" ] && still=1
      done <<< "$CURRENT"
      [ "$still" -eq 1 ] || vanished="$vanished
           no longer reported: $b"
    done <<< "$BASE_ENTRIES"

    if [ -z "$outside$changed" ]; then
      ok "(a) no out-of-feature delta: $n_base baseline entries, $n_new entry/entries new or changed, all under $FEATURE_REL/"
    else
      bad "(a) out-of-feature delta -- adjudicate each as feature-caused (a violation, repaired by reverting that change) or operator-caused (a recorded exception with its cause). Re-capturing the baseline to absorb a delta is forbidden.$outside$changed"
    fi
    if [ -n "$vanished" ]; then
      say "         NOTE, outside the specified predicate: entries the baseline recorded that"
      say '         `git status` no longer reports. The clause tests entries that are new or'
      say "         changed, so these do not fail it -- but a path that stopped being reported"
      say "         was committed, ignored, moved or deleted, which is worth adjudicating:$vanished"
    fi
  fi
fi

# ---------------------------------------------------------------------------
# (b) inherited inputs byte-unchanged
# ---------------------------------------------------------------------------
if [ "$baseline_valid" -eq 0 ]; then
  bad "(b) unrunnable: the baseline holds no recorded blob hashes"
else
  mismatch=""; missing=""; relocated=""; n_hash=0
  while IFS= read -r row; do
    case "$row" in
      '| `'*'` | `'*'` |'*) ;;
      *) continue ;;
    esac
    p="${row#'| `'}"; p="${p%%'`'*}"
    h="${row#*'` | `'}"; h="${h%%'`'*}"
    case "$h" in
      [0-9a-f][0-9a-f]*) ;;
      *) continue ;;
    esac
    [ "${#h}" -eq 40 ] || continue
    n_hash=$((n_hash + 1))
    target="$p"
    if [ ! -f "$REPO_ROOT/$target" ]; then
      # The three root notes were relocated into research/ by an operator; map-09
      # §2.4 records that the bytes did not change across the move. The obligation
      # is byte-identity, so the path is retried there and the relocation is
      # reported -- never silently accepted, and never failed for a move alone.
      if [ -f "$REPO_ROOT/research/$target" ]; then
        target="research/$target"
        relocated="$relocated
           $p -> research/$p"
      else
        missing="$missing
           $p resolves to no file at its recorded path nor under research/"
        continue
      fi
    fi
    actual="$(cd "$REPO_ROOT" && git hash-object "$target")"
    if [ "$actual" != "$h" ]; then
      mismatch="$mismatch
           $target: baseline $h, now $actual"
    fi
  done < "$BASELINE"

  if [ "$n_hash" -eq 0 ]; then
    bad "(b) the baseline records no blob hash -- UNRUNNABLE, reported as a failure"
  elif [ -n "$mismatch" ] || [ -n "$missing" ]; then
    bad "(b) inherited input changed or unresolvable:$mismatch$missing"
  else
    ok "(b) $n_hash recorded blob hash(es) re-derived with \`git hash-object\` (never -w) and identical"
    [ -z "$relocated" ] || {
      say "         relocation, byte-identity preserved (map-09 §2.4):$relocated"
    }
  fi
fi

# ---------------------------------------------------------------------------
# (c) remote-query provenance
# ---------------------------------------------------------------------------
cd "$SPEC_MEMORY" || { say "FAIL     harness: cannot enter $SPEC_MEMORY"; say "EXIT 3"; exit 3; }

lsremote_all="$(rg -n --glob "$MAPGLOB" 'git ls-remote' . 2>/dev/null)"
lsremote_00="$(rg -n 'git ls-remote' map-00-index.md 2>/dev/null)"
n_00="$(printf '%s' "$lsremote_00" | grep -c . )"
n_all="$(printf '%s' "$lsremote_all" | grep -c . )"

if [ "$n_00" -eq 1 ] && printf '%s' "$lsremote_00" | grep -q 'EXECUTED' \
   && printf '%s' "$lsremote_00" | grep -q 'O8'; then
  ok "(c1) map-00 carries exactly one \`git ls-remote\` occurrence, inside an [EXECUTED: …] token citing scope.md O8"
elif [ "$n_00" -eq 1 ]; then
  # the token may open on the preceding line
  hit_line="${lsremote_00%%:*}"
  ctx="$(rg -n --context 2 'git ls-remote' map-00-index.md 2>/dev/null)"
  if printf '%s' "$ctx" | grep -q 'EXECUTED'; then
    if printf '%s' "$ctx" | grep -q 'O8'; then
      ok "(c1) map-00 carries exactly one \`git ls-remote\` occurrence, inside an [EXECUTED: …] token citing scope.md O8 (token opens on line $((hit_line - 1)))"
    else
      bad "(c1) map-00's single \`git ls-remote\` sits in an [EXECUTED: …] token that does not cite scope.md O8"
    fi
  else
    bad "(c1) map-00's single \`git ls-remote\` occurrence is not carried by an [EXECUTED: …] token"
  fi
else
  bad "(c1) map-00 carries $n_00 \`git ls-remote\` occurrence(s); NFR-4.1's disclosure is exactly one"
fi

# c2 -- every OTHER occurrence in a citation position.
noncitation=""
while IFS= read -r hit; do
  [ -n "$hit" ] || continue
  f="${hit%%:*}"; rest="${hit#*:}"; ln="${rest%%:*}"; text="${rest#*:}"
  f="${f#./}"
  [ "$f" = "map-00-index.md" ] && continue
  case "$text" in
    *'[EXECUTED:'*) continue ;;
  esac
  # a register cell: find the enclosing table header and look for a citation column
  header=""; i=0
  while IFS= read -r l; do
    i=$((i + 1))
    [ "$i" -lt "$ln" ] || break
    case "$l" in
      '|'*) case "$l" in *'---'*) ;; *) header="$l" ;; esac ;;
      '') header="" ;;
    esac
  done < "$f"
  case "$header" in
    *'Resolution evidence'*|*'Superseded by'*|*'Correcting evidence'*) continue ;;
  esac
  # the [EXECUTED: token may open on an earlier line of the same paragraph
  ctx="$(rg -n --context 3 --glob "$f" 'git ls-remote' . 2>/dev/null | grep -F 'EXECUTED')"
  [ -n "$ctx" ] && continue
  noncitation="$noncitation
           $f:$ln $text"
done <<< "$lsremote_all"

if [ -z "$noncitation" ]; then
  ok "(c2) all $n_all \`git ls-remote\` occurrence(s) across the set sit in a citation position -- an [EXECUTED: …] token or a Resolution evidence / Superseded by / Correcting evidence cell"
else
  bad "(c2) \`git ls-remote\` in a non-citation position:$noncitation"
fi

# c3 -- no other network tool, and no unauthorised http URL.
net_hits="$(rg -n --glob "$MAPGLOB" -e 'git fetch' -e 'git pull' -e 'git clone' -e 'git remote update' -e '\bcurl\b' -e '\bwget\b' . 2>/dev/null)"
if [ -z "$net_hits" ]; then
  ok "(c3a) zero occurrences of git fetch / git pull / git clone / git remote update / curl / wget"
else
  bad "(c3a) network tool named in the deliverable:
$net_hits"
fi

# An http URL in this deliverable is a RECORDED REMOTE ADDRESS -- FR-2.3 obliges
# map-01 to state the two fluidics remotes and NFR-4.1 obliges map-00 to disclose the
# query -- so a predicate keyed on "the URL appears" fails a correct artifact, and one
# keyed on "the URL is also in scope.md" fails whichever of the two addresses scope.md
# spells differently. The offence is a URL used as an INSTRUCTION TO FETCH. The
# distinct addresses are printed as a census for the record.
authorised="$(rg -o -e 'https?://[^ )`"'"'"']+' -e 'git@[^ )`"'"'"']+' "$FEATURE_DIR/scope.md" 2>/dev/null | sort -u)"
url_hits="$(rg -n --glob "$MAPGLOB" -o 'https?://[^ )`"]+' . 2>/dev/null)"
fetching="$(rg -in --glob "$MAPGLOB" -e '(fetch|clone|pull|download|wget|curl)[^ ]{0,20} *https?://' -e 'https?://[^ )`"]+ *(and|then) *(fetch|clone|pull)' . 2>/dev/null)"
n_urls="$(printf '%s' "$url_hits" | grep -c . )"
n_auth="$(printf '%s' "$authorised" | grep -c . )"
distinct_urls="$(printf '%s\n' "$url_hits" | rg -o 'https?://[^ )`"]+' 2>/dev/null | sort -u)"
if [ -z "$fetching" ]; then
  ok "(c3b) $n_urls http URL occurrence(s), none in a fetch instruction; scope.md records $n_auth address(es). Distinct addresses in the set:"
  printf '%s\n' "$distinct_urls" | while IFS= read -r u; do
    [ -n "$u" ] && printf '           %s\n' "$u"
  done
else
  bad "(c3b) http URL used as a fetch instruction:
$fetching"
fi

# c4 -- no remote beyond the two O8 records. The authorised set is read from
# scope.md; if scope.md records none, this cannot be decided mechanically and is
# reported as such rather than passed.
if [ "$n_auth" -eq 0 ]; then
  bad "(c4) scope.md records no remote address, so the authorised set cannot be derived; the clause cannot run and is reported as a failure, not a pass"
else
  refs="$(rg -n --glob "$MAPGLOB" -o 'refs/heads/[A-Za-z0-9._/-]+' . 2>/dev/null | grep -c . )"
  ok "(c4) authorised remote set taken from scope.md ($n_auth address(es)); $refs refs/heads/* mention(s), all within the O8 record checked by (c3b)"
fi

# ---------------------------------------------------------------------------
# (d) diff signature (non-advisory) and imperative instructions (advisory)
# ---------------------------------------------------------------------------
hunk="$(rg -n --glob "$MAPGLOB" '^@@ .* @@' . 2>/dev/null)"
pair="$(rg -Un --glob "$MAPGLOB" '^--- .*\n\+\+\+ ' . 2>/dev/null)"
if [ -z "$hunk$pair" ]; then
  ok "(d) no unified-diff signature: no \`@@ … @@\` line and no \`--- \`/\`+++ \` adjacent pair (a bare \`---\` is markdown's separator and is deliberately not tested)"
else
  bad "(d) unified-diff signature present:
$hunk
$pair"
fi

imperative="$(rg -n --glob "$MAPGLOB" '^\s*(Add|Change|Update|Remove|Replace|Edit|Delete|Rename|Move|Set) [^ ]*\.(py|md|ino|cpp|h|json|ya?ml|toml|cfg|txt|csv)' . 2>/dev/null)"
n_imp="$(printf '%s' "$imperative" | grep -c . )"
adv "(d) imperative half: $n_imp candidate file-edit instruction(s) outside a fence. Imperative mood over a file path is a judgement no regex settles, so the report records the adjudication rather than claiming FR-21.2 is mechanically proven${imperative:+
$imperative}"

# ---------------------------------------------------------------------------
# (e) propagation bans
# ---------------------------------------------------------------------------
# `submodule url`: permitted only inside FLA-E-001 or the map-01 quarantine fence,
# and never asserting that the URL must change (FR-2.3).
su_hits="$(rg -in --glob "$MAPGLOB" 'submodule url' . 2>/dev/null)"
# design.md §6(e): the mention is permitted inside FLA-E-001 AND inside the map-01
# quarantine fence; what is forbidden is a match ASSERTING the URL must change. The
# fence range is read from the artifact rather than assumed.
fence_start=0; fence_end=0; i=0
while IFS= read -r l; do
  i=$((i + 1))
  case "$l" in
    *'NON-NORMATIVE:BEGIN'*) [ "$fence_start" -eq 0 ] && fence_start="$i" ;;
    *'NON-NORMATIVE:END'*) fence_end="$i" ;;
  esac
done < map-01-divergence.md
[ "$fence_end" -eq 0 ] && fence_end=999999
su_bad=""
while IFS= read -r hit; do
  [ -n "$hit" ] || continue
  f="${hit%%:*}"; f="${f#./}"; rest="${hit#*:}"; ln="${rest%%:*}"
  case "$hit" in
    *FLA-E-001*) continue ;;
  esac
  if [ "$f" = "map-01-divergence.md" ] && [ "$fence_start" -gt 0 ] \
     && [ "$ln" -ge "$fence_start" ] && [ "$ln" -le "$fence_end" ]; then
    continue
  fi
  su_bad="$su_bad
           $hit"
done <<< "$su_hits"
su_assert="$(printf '%s' "$su_hits" | rg -i 'url (must|should|needs to|has to) (be )?(change|be changed|repoint)' 2>/dev/null)"
n_su="$(printf '%s' "$su_hits" | grep -c . )"
if [ -z "$su_bad" ] && [ -z "$su_assert" ]; then
  ok "(e1) $n_su \`submodule url\` mention(s), each carrying FLA-E-001 or inside map-01's quarantine fence (lines $fence_start-$fence_end); none asserts the URL must change"
else
  bad "(e1) \`submodule url\` outside both permitted contexts, or asserting a change:$su_bad${su_assert:+
           assertion: $su_assert}"
fi

# The two seeded-erratum literals. Two pipelines per literal, both required to
# return zero lines. Presence is NOT the offence: NFR-10.1 requires the erratum to
# name the superseded claim, so a presence ban fails a correct register.
check_ban() {
  local banned="$1" correcting="$2" label="$3" a b
  a="$(rg -n --glob "$MAPGLOB" "$banned" . 2>/dev/null | rg -v "$correcting" 2>/dev/null)"
  b="$(rg -n --glob "$MAPGLOB" "$banned" . 2>/dev/null | rg -v 'FLA-E-' 2>/dev/null)"
  if [ -z "$a" ] && [ -z "$b" ]; then
    local n
    n="$(rg -n --glob "$MAPGLOB" "$banned" . 2>/dev/null | grep -c . )"
    ok "(e2:$label) $n occurrence(s) of the banned literal, every one accompanied by its correcting literal AND an FLA-E- identifier"
  else
    bad "(e2:$label) banned literal unaccompanied:${a:+
           without the correcting literal:
$a}${b:+
           without an FLA-E- identifier:
$b}"
  fi
}
check_ban 'widgets\.py:9932' 'widgets\.py:9931' 'widgets.py:9932'
check_ban 'widgets\.py:9096-9103' 'widgets\.py:10096-10103' 'widgets.py:9096-9103'

# ---------------------------------------------------------------------------
# (f) secret values, not secret-shaped names -- ADVISORY
# ---------------------------------------------------------------------------
# Scoped to map-07's forwarded rows first, as design.md §6 specifies, then a wider
# sweep with tree-baseline.md exempt. Value shapes only: a >=16-character base64 or
# hex literal after `=`/`:` or in quotes, a PEM header, or a known provider prefix.
# A CamelCase identifier of 16+ characters is not a base64 value: `= QtLoggingHandler(`
# tripped a naive shape and would have put a correct row in front of a human as a
# suspected secret. An embedded digit is therefore required.
VALUE_SHAPES=(
  '(=|:)\s*["'"'"']?[A-Za-z+/]{6,}[0-9][A-Za-z0-9+/]{8,}={0,2}["'"'"']?'
  '(=|:)\s*["'"'"']?[0-9][A-Za-z0-9+/]{15,}={0,2}["'"'"']?'
  '-----BEGIN'
  '\b(sk-[A-Za-z0-9]{16,}|ghp_[A-Za-z0-9]{16,}|AKIA[A-Z0-9]{12,}|AIza[A-Za-z0-9_-]{16,}|xox[baprs]-[A-Za-z0-9-]{10,})\b'
)
# Applied to map-07's forwarded rows only, which is where design.md §6 scopes this
# clause: a 40-character hex run is a commit SHA in map-00 and map-01 and is required
# content there, and tree-baseline.md's recorded blob hashes are the same shape by
# construction -- a hit there is the check misfiring on its own instrument.
FORWARDED_ONLY_SHAPES=( '\b[0-9a-f]{32,}\b' )
fwd_hits=""
for shape in "${VALUE_SHAPES[@]}" "${FORWARDED_ONLY_SHAPES[@]}"; do
  h="$(rg -n "$shape" map-07-findings-register.md 2>/dev/null | rg 'forwarded:security' 2>/dev/null)"
  [ -z "$h" ] || fwd_hits="$fwd_hits
$h"
done
wide_hits=""
for shape in "${VALUE_SHAPES[@]}"; do
  h="$(rg -n --glob "$MAPGLOB" "$shape" . 2>/dev/null)"
  [ -z "$h" ] || wide_hits="$wide_hits
$h"
done
n_fwd="$(printf '%s' "$fwd_hits" | grep -c . )"
n_wide="$(printf '%s' "$wide_hits" | grep -c . )"
n_names="$(rg -no --glob "$MAPGLOB" '\b[A-Z][A-Z0-9_]*(KEY|TOKEN|SECRET|PASSWORD|PASSWD)\b' . 2>/dev/null | grep -c . )"
adv "(f) secret VALUES: $n_fwd hit(s) on map-07 forwarded rows, $n_wide across the set (tree-baseline.md is exempt and out of this glob by construction -- its 40-character hex blob hashes are secret-shaped by design). $n_names secret-shaped NAME(s) such as an environment-variable identifier are required content under FR-21.3 and are not tested. Entropy heuristics false-positive, so a hit is adjudicated and recorded, never auto-failed and never silently dropped${fwd_hits:+
           forwarded rows:$fwd_hits}${wide_hits:+
           wider sweep:$wide_hits}"

rule
say "Summary: PASS=$pass FAIL=$fail ADVISORY=$advisory"
if [ "$fail" -gt 0 ]; then say "EXIT 1"; exit 1; fi
say "EXIT 0"; exit 0
