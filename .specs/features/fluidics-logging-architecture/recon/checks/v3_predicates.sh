#!/usr/bin/env bash
# V3 -- Predicate reproduction (design.md §6, V3 row).
#
# OBLIGATION
#   Extract predicate= / scope= / n= from every [ABSENT …] and [COUNT …] token,
#   reject any predicate whose command is outside the nine-command whitelist,
#   execute, compare. Counts must match exactly; absence claims must return zero
#   matches or exactly the recorded dev-tool-only matches. Also re-run the
#   COMMAND-form predicate of every [PREDICATE-COMPLETE …] token with the same
#   extractor and the same whitelist; an `enum:`-form token is skipped here and
#   routed to V5.
#
# DISCHARGES
#   NFR-1.2, NFR-1.3, FR-4, FR-11.1, FR-13.2, FR-14.2, FR-15, FR-16, FR-17.2,
#   FR-20.1, FR-20.2.
#
# REVISION GUARD -- evaluated FIRST, before any predicate is executed
#   V3 executes predicates against the working tree and asserts exact count
#   equality, so its results are meaningless against a different tree. Parent HEAD
#   must equal what map-00 §2.1 records, the software/fluidics_v2 gitlink must equal
#   the recorded pin, the submodule must actually be checked out, and fluidics/ must
#   be present at the recorded tip. Otherwise V3 reports BLOCKED -- not pass and not
#   fail -- and evaluates nothing further. A count mismatch caused by tree drift is
#   repaired by RESTORING THE TREE, never by correcting the count and never by
#   opening an erratum.
#
# TOKEN SCOPE (design.md §6)
#   Extraction runs on fence-stripped text with map-00 §1.4's definition region
#   removed, so a specimen's illustrative predicate is never executed and its
#   didactic value never compared against the live tree. The extractor is
#   _common.py's, shared with the Python checks, so the token-scope rule has one
#   implementation rather than two.
#
# EXIT STATUS IS PART OF THE COMPARISON, NOT NOISE
#   rg exits 0 on match, 1 on no match, and 2 on error -- and on error it still
#   prints matches from whichever paths were valid, so a predicate naming one
#   unresolvable path returns plausible non-empty output over a SUBSET of its
#   declared scope, and a naive comparison passes without ever searching the rest.
#   Therefore: exit 2, or any output on stderr, is a FAILED REPRODUCTION -- malformed
#   token or unresolved scope -- and is never treated as a result. Exit 1 with empty
#   stdout is a valid zero-match result for an [ABSENT …] claim. Exit 0 is a match
#   set. This subsumes the comma case and every other partial-error case without
#   enumerating syntaxes.
#
# SINGLE-VALUED FIELDS
#   Independently of the above, a scope= or predicate= containing a comma or " and "
#   is malformed and is REJECTED WITHOUT EXECUTION. That rule applies to the fields
#   this check executes -- command-form predicates and their scopes -- because its
#   rationale is that a multi-valued field does not execute as one path. It is NOT
#   applied to an `enum:` token, whose predicate is a list of evidence-base sections
#   by design (§2.14's own example carries three commas) and whose scope is a
#   population described in prose; those tokens are not executed here at all.
#
# WHITELIST
#   Every STAGE of a pipeline is validated, not merely the first:
#   rg, grep, git grep, git ls-files, fd, ls, wc, sort, uniq -- nine.
#
# CHECK-DESIGN RULE APPLIED TO THIS CHECK
#   Could a correct token fail?
#   - A predicate that already names its scope must not have the scope appended, or
#     rg would search the path twice and print it twice. Appending is therefore
#     conditional on the scope not already appearing in the predicate.
#   - A pipeline predicate cannot take an appended argument at all (it would land on
#     the last stage). If a pipeline does not already contain its scope, the token is
#     reported as not-reproducible-as-written rather than executed wrongly.
#   - What "the result" is depends on the command shape: a bare integer on stdout is
#     the value; a `-c`/`--count` predicate sums the per-file counts; anything else
#     counts output lines. All derivations are printed, and a value that matches a
#     secondary derivation but not the primary one is reported as a SHAPE MISMATCH
#     for adjudication -- never as a silent pass.
#
# READ-ONLY: git rev-parse / git ls-files -s for the guard, python3 for the shared
# extractor, and the whitelisted predicates themselves. Nothing writes.
#
# EXIT: 0 all reproduced, 1 at least one failure, 2 blocked, 3 could not run.

set -uo pipefail

HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SPEC_MEMORY="$(cd "$HERE/.." && pwd)"
REPO_ROOT="$(cd "$SPEC_MEMORY/../../../.." && pwd)"
CHECK="V3 Predicate reproduction -- checks/v3_predicates.sh"
SUBMODULE_WITNESS="software/fluidics_v2/software/fluidics/control/controller.py"

pass=0; fail=0; skipped=0; grammar=0; population=0; seen_vals=""
GRAMMAR_LIST=""
POPULATION_LIST=""

bar() { printf '%s\n' "=============================================================================="; }
say() { printf '%s\n' "$*"; }

header() {
  bar; say "$CHECK"; bar
  say "Obligation: every [ABSENT …] and [COUNT …] instance, and every command-form"
  say "            [PREDICATE-COMPLETE …], reproduces against the working tree."
  say "Stated limitations:"
  say "  - Reproduction proves the predicate returns what the token records. That the"
  say "    predicate is the RIGHT predicate for the sentence is V10's read pass."
  say "  - A pipeline predicate that does not name its own scope cannot be executed"
  say "    faithfully and is reported, not guessed at."
  printf '%s\n' "------------------------------------------------------------------------------"
}

# --------------------------------------------------------------------------
# Revision guard
# --------------------------------------------------------------------------
revision_guard() {
  local recorded_parent="" recorded_pinned="" recorded_sf="" head gitlink sf_head problems=0
  local revs line
  revs="$(cd "$REPO_ROOT" && python3 "$HERE/_common.py" revisions 2>/dev/null)"
  # Field extraction in bash rather than with `cut`, so that every external command
  # this script runs is on design.md §6's whitelist without exception.
  local key val
  while IFS= read -r line; do
    key="${line%%$'\t'*}"; val="${line#*$'\t'}"
    case "$key" in
      parent) recorded_parent="$val" ;;
      pinned) recorded_pinned="$val" ;;
      sf)     recorded_sf="$val" ;;
    esac
  done <<< "$revs"
  recorded_parent="${recorded_parent:-}"; recorded_pinned="${recorded_pinned:-}"
  recorded_sf="${recorded_sf:-}"

  if [ -z "$recorded_parent" ] || [ -z "$recorded_pinned" ] || [ -z "$recorded_sf" ]; then
    say "BLOCKED  revision-guard: map-00 §2.1 does not yield all three revisions;"
    say "         the guard has nothing to compare the tree against"
    return 1
  fi

  head="$(cd "$REPO_ROOT" && git rev-parse HEAD)"
  gitlink="$(cd "$REPO_ROOT" && git ls-files -s software/fluidics_v2)"
  gitlink="${gitlink#* }"; gitlink="${gitlink%% *}"

  say "         guard detail:"
  say "           parent HEAD           = $head"
  say "           map-00 §2.1 records   = $recorded_parent"
  say "           fluidics_v2 gitlink   = ${gitlink:-<none>}"
  say "           recorded pin          = $recorded_pinned"

  [ "$head" = "$recorded_parent" ] || {
    say "         FAIL parent HEAD differs from the revision map-00 §2.1 records"
    problems=$((problems + 1))
  }
  [ "$gitlink" = "$recorded_pinned" ] || {
    say "         FAIL submodule gitlink differs from the recorded pin"
    problems=$((problems + 1))
  }
  if [ -f "$REPO_ROOT/$SUBMODULE_WITNESS" ]; then
    say "           submodule checked out = yes"
  else
    say "           submodule checked out = NO -- every fv2/ predicate would fail at once"
    problems=$((problems + 1))
  fi
  if [ -d "$REPO_ROOT/fluidics" ]; then
    sf_head="$(cd "$REPO_ROOT/fluidics" && git rev-parse HEAD)"
    say "           fluidics/ HEAD        = $sf_head (recorded $recorded_sf)"
    [ "$sf_head" = "$recorded_sf" ] || {
      say "         FAIL fluidics/ is not at the recorded tip"
      problems=$((problems + 1))
    }
  else
    say "           fluidics/             = ABSENT -- every sf/ predicate would fail at once"
    problems=$((problems + 1))
  fi
  [ "$problems" -eq 0 ]
}

# --------------------------------------------------------------------------
# Whitelist validation -- every STAGE of a pipeline, not merely the first.
# The nine permitted commands are named here, in this script, deliberately: the
# whitelist is the property a reader of V3 must be able to check by eye.
# --------------------------------------------------------------------------
WHITELIST="rg grep fd ls wc sort uniq"      # single-word commands
GIT_WHITELIST="grep ls-files"                # permitted `git` subcommands

stage_allowed() {
  local stage="$1" first second
  local IFS=$' \t\n'                        # never inherit the caller's IFS
  set -- $stage
  first="${1:-}"; second="${2:-}"
  case " $WHITELIST " in *" $first "*) return 0 ;; esac
  if [ "$first" = "git" ]; then
    case " $GIT_WHITELIST " in *" $second "*) return 0 ;; esac
  fi
  return 1
}

record_fail() {
  fail=$((fail + 1))
  say "FAIL     $1"
}

main() {
  header

  if ! revision_guard; then
    printf '%s\n' "------------------------------------------------------------------------------"
    say "BLOCKED  V3 evaluates nothing further: its results would be meaningless against"
    say "         a different tree. Per design.md §6 the repair is to RESTORE THE TREE to"
    say "         the recorded revision -- never to correct a count and never to open an"
    say "         erratum. If the drift is itself legitimate, the recorded revision in"
    say "         map-00 §2.1 is re-derived and updated by its owner; this guard reads"
    say "         that table, so it needs no override and none exists."
    say "Summary: BLOCKED=1"
    say "EXIT 2"
    exit 2
  fi
  say "PASS     revision-guard: tree matches map-00 §2.1"

  local rows
  rows="$(cd "$REPO_ROOT" && python3 "$HERE/_common.py" predicates 2>/dev/null)"
  if [ -z "$rows" ]; then
    say "FAIL     harness: the shared extractor returned no predicate -- this check could not run"
    say "EXIT 3"
    exit 3
  fi

  local US=$'\x1f' RS=$'\x1e'
  local family artifact line n scope cwd cmd stages disposition problem
  while IFS="$US" read -r family artifact line n scope cwd cmd stages disposition problem; do
    [ -n "$family" ] || continue
    local where="$artifact:$line [$family]"

    if [ -n "$problem" ]; then
      case "$problem" in
        enum-form*) skipped=$((skipped + 1)) ;;
        *) record_fail "$where $problem -- scope=$scope" ;;
      esac
      continue
    fi

    # Whitelist every stage. A non-whitelisted stage is a FAILURE, never a skip.
    local bad="" stage
    local oldifs="$IFS"
    IFS="$RS"
    for stage in $stages; do
      IFS="$oldifs"
      [ -n "$stage" ] || continue
      if ! stage_allowed "$stage"; then
        local w
        local IFS=$' \t\n'; set -- $stage; w="${1:-<empty>}"; IFS="$oldifs"
        bad="$bad $w"
      fi
      IFS="$RS"
    done
    IFS="$oldifs"
    if [ -n "$bad" ]; then
      record_fail "$where non-whitelisted command(s):$bad -- $cmd"
      continue
    fi

    # map-00 §1.4.1: families 1, 2 and 7 share one `predicate=`/`scope=` grammar,
    # and `scope=` admits a path, a glob, or -- where the claimed figure is a
    # cardinality over a union of roots rather than a sum, so the one-token-per-scope
    # split cannot express it -- a population named in words. The offence is therefore
    # NOT the prose: it is a population scope over a predicate that names no path of
    # its own, which leaves the claim unbounded while reading as though it were
    # bounded. A prose scope whose predicate names its own paths is permitted content
    # and is recorded as a census, never failed. Reported separately from a
    # reproduction failure either way: the predicate still runs and is still compared.
    case "$disposition" in
      population-unscoped)
        case "$family" in
          ABSENT|COUNT) grammar=$((grammar + 1)); GRAMMAR_LIST="$GRAMMAR_LIST
           $where scope= names a population in words and the predicate names no path of its own, so the search is unbounded: $scope" ;;
        esac ;;
      population)
        case "$family" in
          ABSENT|COUNT) population=$((population + 1)); POPULATION_LIST="$POPULATION_LIST
           $where scope=\`$scope\` (predicate names its own paths)" ;;
        esac ;;
    esac

    local rundir="$REPO_ROOT"
    [ -z "$cwd" ] || rundir="$REPO_ROOT/$cwd"

    # Two captures rather than a temporary file, so that this harness writes
    # NOTHING anywhere -- not even under $TMPDIR. Both runs are read-only searches
    # over an unchanged tree, so they are identical by construction.
    # `</dev/null` matters: a predicate ending in `sort`/`uniq`/`wc` with no file
    # argument would otherwise read the token list this loop is iterating over and
    # swallow the rest of the run.
    local out rc stderr_text
    out="$(cd "$rundir" && eval "$cmd" </dev/null 2>/dev/null)"
    rc=$?
    stderr_text="$(cd "$rundir" && eval "$cmd" </dev/null 2>&1 >/dev/null)"
    local shown="$cmd"
    [ -z "$cwd" ] || shown="(cd $cwd && $cmd)"

    # `ls` is the one whitelisted command that signals ABSENCE through its exit
    # status: `ls <missing>` exits non-zero with "No such file or directory" on
    # stderr, and for an [ABSENT …] claim that IS the positive result. Treating it as
    # a failed reproduction fails a correct token. rg is unaffected -- its exit 2
    # means error, which is why the general rule stays.
    if [ "$family" = "ABSENT" ] && [ -z "$out" ] \
       && printf '%s' "$cmd" | grep -qE '^[[:space:]]*ls( |$)' \
       && printf '%s' "$stderr_text" | grep -q 'No such file or directory'; then
      pass=$((pass + 1))
      say "PASS     $where absence confirmed by \`ls\` exiting $rc with \"No such file or directory\" -- $shown"
      continue
    fi

    # Exit status and stderr are part of the comparison, not noise.
    if [ "$rc" -ge 2 ] || [ -n "$stderr_text" ]; then
      record_fail "$where FAILED REPRODUCTION (exit=$rc${stderr_text:+, stderr: ${stderr_text%%$'\n'*}}) -- $shown"
      continue
    fi

    local lines
    if [ -z "$out" ]; then lines=0; else lines="$(printf '%s\n' "$out" | wc -l)"; lines="${lines//[^0-9]/}"; fi

    case "$family" in
      ABSENT)
        # A pipeline ending in a counting stage reports absence as a printed 0, not
        # as empty output: `git ls-files | grep -c 'pattern'` prints "0" on one line.
        if [ "$lines" -eq 1 ] && printf '%s' "$out" | grep -qE '^[[:space:]]*[0-9]+[[:space:]]*$'; then
          local counted
          counted="${out//[^0-9]/}"
          if [ "$counted" = "0" ]; then
            pass=$((pass + 1))
            say "PASS     $where zero matches (counting predicate printed 0) -- $shown"
          else
            record_fail "$where asserts absence but the counting predicate printed $counted -- $shown"
          fi
        elif [ "$lines" -eq 0 ]; then
          pass=$((pass + 1))
          say "PASS     $where zero matches (exit $rc, empty stdout) -- $shown"
        else
          local devonly="yes" hit
          while IFS= read -r hit; do
            case "$hit" in
              *tools/*|*tests/*|*test_*|*_test*|*/doc/*|*/docs/*) ;;
              *) devonly="no" ;;
            esac
          done <<< "$out"
          if [ "$devonly" = "yes" ]; then
            record_fail "$where returned $lines match(es), ALL under a dev-tool, test or doc path. design.md §6 permits 'exactly the recorded dev-tool-only matches', a figure the token does not itself carry -- adjudicate against the Result cell of map-05 §3.4. First: ${out%%$'\n'*}"
          else
            record_fail "$where asserts absence but the predicate returned $lines match(es) -- $shown. First: ${out%%$'\n'*}"
          fi
        fi
        ;;
      COUNT)
        local primary shape total row v
        if [ "$lines" -eq 1 ] && printf '%s' "$out" | grep -qE '^[[:space:]]*[0-9]+[[:space:]]*$'; then
          primary="${out//[^0-9]/}"; shape="single integer on stdout"
        elif [ "$lines" -eq 1 ] && printf '%s' "$cmd" | grep -qE '(^| )wc( |$)'; then
          # `wc -l <file>` prints "  322 path", so the value is the FIRST integer, not
          # the line count of the output and not every digit concatenated.
          primary="${out#"${out%%[0-9]*}"}"; primary="${primary%%[^0-9]*}"
          shape="first integer of wc output"
        elif printf '%s' "$cmd" | grep -qE '(^| )(-c|--count)( |$)'; then
          total=0
          while IFS= read -r row; do
            v="${row##*:}"
            case "$v" in
              ''|*[!0-9]*) ;;
              *) total=$((total + v)) ;;
            esac
          done <<< "$out"
          primary="$total"; shape="sum of per-file counts (-c predicate)"
        else
          primary="$lines"; shape="output line count"
        fi
        if [ "$primary" = "$n" ]; then
          pass=$((pass + 1))
          say "PASS     $where n=$n reproduced ($shape; $lines output line(s)) -- $shown"
        elif [ "$lines" = "$n" ]; then
          record_fail "$where SHAPE MISMATCH: n=$n equals the output line count, but the primary derivation ($shape) gives $primary -- adjudicate which figure the sentence asserts. $shown"
        else
          local distinct dvals row v
          distinct="$(printf '%s\n' "$out" | sort | uniq | wc -l)"; distinct="${distinct//[^0-9]/}"
          # Distinct MATCH TEXTS as well as distinct lines: with `rg -n -o` every
          # line carries its own line number, so 19 occurrences of 5 opcodes are 19
          # distinct lines but 5 distinct values. Computed in bash, no extra command.
          dvals=0; seen_vals=" "
          while IFS= read -r row; do
            v="${row##*:}"
            case "$seen_vals" in *" $v "*) ;; *) seen_vals="$seen_vals$v "; dvals=$((dvals + 1)) ;; esac
          done <<< "$out"
          if { [ "$distinct" = "$n" ] || [ "$dvals" = "$n" ]; } && [ "$n" != "$primary" ]; then
            record_fail "$where n=$n equals a DE-DUPLICATED figure ($distinct distinct lines, $dvals distinct match texts) but the predicate returns $primary ($shape). map-00 §1.4.4: n= states what the predicate ACTUALLY returns, so a de-duplicated figure needs a reduce stage in the predicate (\`| sort -u | wc -l\`) or the enumeration count recorded instead -- $shown"
          else
            record_fail "$where n=$n but the predicate returns $primary ($shape; $lines output line(s), $distinct distinct) -- $shown"
          fi
        fi
        ;;
      PREDICATE-COMPLETE)
        pass=$((pass + 1))
        say "PASS     $where command form runs clean (exit $rc, $lines line(s)); the population it defines is joined to the rows by V5/V7 -- $shown"
        ;;
    esac
  done <<< "$rows"

  printf '%s\n' "------------------------------------------------------------------------------"
  if [ "$grammar" -gt 0 ]; then
    say "FAIL     scope-grammar: $grammar [ABSENT …]/[COUNT …] token(s) name a population in"
    say "         words over a predicate that names no path of its own, so the recorded"
    say "         scope does not bound the search. Their predicates reproduced (or failed)"
    say "         on their own merits above; this is the grammar defect, reported separately:"
    printf '%s\n' "$GRAMMAR_LIST"
  else
    say "PASS     scope-grammar: every [ABSENT …]/[COUNT …] scope= is a path, a glob, or a population its own predicate bounds"
  fi
  if [ "$population" -gt 0 ]; then
    say "         NOTE, census not a rule: $population family-1/2 token(s) name the population in"
    say "         words, each with a predicate that names its own paths -- the construction"
    say "         map-00 §1.4.1 admits where the figure is a cardinality over a union of roots"
    say "         and the one-token-per-scope split therefore cannot express it:$POPULATION_LIST"
  fi
  say "Summary: PASS=$pass FAIL=$fail SKIPPED(enum: form, routed to V5)=$skipped SCOPE-GRAMMAR=$grammar POPULATION-SCOPE=$population"
  if [ "$fail" -gt 0 ] || [ "$grammar" -gt 0 ]; then say "EXIT 1"; exit 1; fi
  say "EXIT 0"; exit 0
}

main "$@"
