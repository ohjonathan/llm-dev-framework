#!/usr/bin/env bash
# check-meta-orchestrator-handoff.sh — v1.5.x (issue #3)
#
# Mechanical lint for a one-shot implementation-orchestrator handoff
# prompt produced by a Meta Orchestrator session (Template 24 § 10.5
# output O7). Requires issue #188 Worktree Isolation plus the existing
# ten-field contract. Catches the v1.5.0 incident shape — a prompt that warns
# "do not fabricate evidence" but lacks the fallback continuation path,
# D.6/E continuation policy, and final-status language — by requiring
# ten fields with at least one substantive content marker each.
#
# Required sections / fields (Template 24 § 10.5):
#
#   W. Worktree Isolation      — section naming the shared/root checkout
#                                  path as meta/control-plane only, naming a
#                                  different dedicated slice worktree, banning
#                                  git checkout/switch in the shared/root
#                                  checkout, requiring git status before
#                                  long-running board/fallback/rebase/
#                                  push/lifecycle operations, routing
#                                  missing worktrees to git worktree add,
#                                  and treating lock files as secondary.
#
#   1. Deliverable id            — heading or labeled field with a
#                                  concrete `deliverable_id` token.
#   2. User goal                 — labeled paragraph stating success
#                                  for the user (not just the artifact
#                                  list).
#   3. Exact artifact list       — explicit reference to "Phase E"
#      through Phase E            and an artifact list.
#   4. Strict-provider path      — section + literal final-status
#                                  string `strict_p3_review_complete`.
#   5. Provider-limited          — section + literal final-status
#      fallback path               string
#                                  `provider_limited_fallback_complete`.
#   6. Stop-only path            — section explicitly listing
#                                  stop-only conditions (NOT "CLI
#                                  unavailable").
#   7. Validation commands       — section naming
#                                  `bash scripts/verify-all.sh` (or
#                                  the wrapper equivalent).
#   8. Commit / tag / push /     — section listing the release-action
#      merge / issue-closure        rows from Template 07's
#      policy                       Release-action split (commit, tag,
#                                  push, and at least one of
#                                  PR/merge/issue-closure) along with
#                                  a maintainer-deferred marker.
#   9. Final response status     — section + at least one of the two
#      language                     canonical final-status strings.
#  10. Lifecycle ownership /     — role split naming lifecycle
#      role split                   dispatcher/operator, implementation
#                                   author/fix-author, external
#                                   review/verifier/final-approval seats,
#                                   plus the own-family guard.
#
# Usage:
#   bash scripts/check-meta-orchestrator-handoff.sh [--explain-regex] <prompt-file>
#
# Exit codes:
#   0  — All eleven fields detected with their required content markers.
#   1  — At least one field missing or lacking its content marker.
#   64 — Usage error (missing or unreadable file).

set -u

explain_regex=0
require_concurrent_wave_contract=0
prompt_file=""
while [[ $# -gt 0 ]]; do
  case "$1" in
    --require-concurrent-wave-contract)
      require_concurrent_wave_contract=1
      shift
      continue
      ;;
    --explain-regex) explain_regex=1 ;;
    -h|--help)
      echo "usage: bash scripts/check-meta-orchestrator-handoff.sh [--explain-regex] <prompt-file>"
      exit 0
      ;;
    --*)
      echo "check-meta-orchestrator-handoff: unknown flag: $1" >&2
      exit 64
      ;;
    *)
      if [[ -z "$prompt_file" ]]; then
        prompt_file="$1"
      else
        echo "check-meta-orchestrator-handoff: unexpected positional arg: $1" >&2
        exit 64
      fi
      ;;
  esac
  shift || true
done

if [[ -z "$prompt_file" ]]; then
  echo "check-meta-orchestrator-handoff: <prompt-file> argument is required" >&2
  echo "usage: bash scripts/check-meta-orchestrator-handoff.sh [--explain-regex] <prompt-file>" >&2
  exit 64
fi

if [[ ! -r "$prompt_file" ]]; then
  echo "check-meta-orchestrator-handoff: $prompt_file is not readable" >&2
  exit 64
fi

if [[ ! -f "$prompt_file" ]]; then
  echo "check-meta-orchestrator-handoff: $prompt_file is not a regular file" >&2
  exit 64
fi

failures=()
regex_contract=()

check_field() {
  # Args: field-number field-label regex-marker [regex-content]
  # Reports PASS / FAIL. A field passes only if its marker pattern
  # matches at least once AND its (optional) content marker pattern
  # matches at least once.
  local num="$1"
  local label="$2"
  local marker="$3"
  local content="${4:-}"

  regex_contract+=("Field ${num} (${label}) marker /${marker}/i")
  [[ -n "$content" ]] && regex_contract+=("Field ${num} (${label}) content /${content}/i")

  if ! grep -qiE "$marker" "$prompt_file"; then
    failures+=("Field ${num} (${label}): missing — no match for regex '${marker}'")
    return
  fi

  if [[ -n "$content" ]]; then
    if ! grep -qiE "$content" "$prompt_file"; then
      failures+=("Field ${num} (${label}): marker present but content marker missing — no match for regex '${content}'")
      return
    fi
  fi
}

extract_section_by_marker() {
  # Print the first markdown/prose section whose marker matches, then stop at
  # the next markdown heading. Field 10 needs scoped checks so role-split tokens
  # scattered elsewhere in the prompt cannot satisfy the lifecycle section.
  local marker="$1"
  awk -v marker="$marker" '
    BEGIN { found = 0; active = 0; marker_lc = tolower(marker) }
    {
      line_lc = tolower($0)
      if (!found && line_lc ~ marker_lc) {
        found = 1
        active = 1
        print
        next
      }
      if (active && $0 ~ /^#{1,6}[[:space:]]+/) {
        exit
      }
      if (active) {
        print
      }
    }
  ' "$prompt_file"
}

check_field_section() {
  # Args: field-number field-label regex-marker regex-content...
  # Content markers are evaluated against the matched section flattened to one
  # line, so normal markdown wrapping and spaced slash forms are accepted while
  # unrelated-section token scatter is rejected.
  local num="$1"
  local label="$2"
  local marker="$3"
  shift 3
  local section section_flat content

  regex_contract+=("Field ${num} (${label}) section marker /${marker}/i")
  section="$(extract_section_by_marker "$marker")"
  if [[ -z "$section" ]]; then
    failures+=("Field ${num} (${label}): missing — no section match for regex '${marker}'")
    return
  fi

  section_flat="${section//$'\n'/ }"
  section_flat="${section_flat//$'\r'/ }"
  for content in "$@"; do
    regex_contract+=("Field ${num} (${label}) section content /${content}/i")
    if ! grep -qiE "$content" <<<"$section_flat"; then
      failures+=("Field ${num} (${label}): section present but content marker missing — no match for regex '${content}'")
    fi
  done
}

reject_section_content() {
  # Args: field-number field-label regex-marker regex-content diagnostic
  # Fails when a matched section contains a known semantic inversion.
  local num="$1"
  local label="$2"
  local marker="$3"
  local content="$4"
  local diagnostic="$5"
  local section section_flat

  regex_contract+=("Field ${num} (${label}) forbidden content /${content}/i")
  section="$(extract_section_by_marker "$marker")"
  if [[ -z "$section" ]]; then
    return
  fi

  section_flat="${section//$'\n'/ }"
  section_flat="${section_flat//$'\r'/ }"
  if grep -qiE "$content" <<<"$section_flat"; then
    failures+=("Field ${num} (${label}): forbidden inversion present — ${diagnostic}")
  fi
}

extract_first_backtick_path_after() {
  # Args: section regex-label
  local section="$1"
  local label="$2"
  local section_flat match

  section_flat="${section//$'\n'/ }"
  section_flat="${section_flat//$'\r'/ }"
  match="$(grep -oiE "$label"'.{0,220}`[^`]+`' <<<"$section_flat" | head -n 1 || true)"
  if [[ -z "$match" ]]; then
    return
  fi
  sed -E 's/^[^`]*`([^`]+)`.*/\1/' <<<"$match"
}

normalize_path_token() {
  local path="$1"
  awk -v path="$path" '
    BEGIN {
      gsub(/\/+/, "/", path)
      absolute = path ~ /^\//
      n = split(path, parts, "/")
      top = 0
      for (i = 1; i <= n; i++) {
        part = parts[i]
        if (part == "" || part == ".") {
          continue
        }
        if (part == "..") {
          if (top > 0 && stack[top] != "..") {
            delete stack[top]
            top--
          } else if (!absolute) {
            top++
            stack[top] = part
          }
          continue
        }
        top++
        stack[top] = part
      }
      out = absolute ? "/" : ""
      for (i = 1; i <= top; i++) {
        if (absolute) {
          out = out (i == 1 ? "" : "/") stack[i]
        } else {
          out = out (i == 1 ? "" : "/") stack[i]
        }
      }
      if (out == "") {
        out = absolute ? "/" : "."
      }
      print out
    }
  '
}

reject_matching_worktree_paths() {
  # Args: field-number field-label regex-marker diagnostic
  # Fails when a section names the shared/root checkout itself as the
  # dedicated worktree.
  local num="$1"
  local label="$2"
  local marker="$3"
  local diagnostic="$4"
  local section root_path dedicated_path normalized_root normalized_dedicated
  local root_label dedicated_label

  root_label='((shared|root)[[:space:]/-]+checkout|shared/root checkout)'
  dedicated_label='(dedicated[ -]?(slice )?(git )?worktree|slice[ -]?worktree)'
  regex_contract+=("Field ${num} (${label}) path inequality root != dedicated")
  section="$(extract_section_by_marker "$marker")"
  if [[ -z "$section" ]]; then
    return
  fi

  root_path="$(extract_first_backtick_path_after "$section" "$root_label")"
  dedicated_path="$(extract_first_backtick_path_after "$section" "$dedicated_label")"
  if [[ -z "$root_path" || -z "$dedicated_path" ]]; then
    return
  fi

  normalized_root="$(normalize_path_token "$root_path")"
  normalized_dedicated="$(normalize_path_token "$dedicated_path")"
  if [[ "$normalized_root" == "$normalized_dedicated" ]]; then
    failures+=("Field ${num} (${label}): shared/root checkout path equals dedicated worktree path — ${diagnostic}")
  fi
}

# Field 1: deliverable id (heading or labeled field with a concrete token)
check_field 1 "deliverable id" \
  '(^|[^a-z])deliverable[ _-]?id[ :]' \
  'deliverable[ _-]?id[ :].*[a-z0-9]'

# Field 2: user goal (labeled section or sentence-shape — match
# heading-style "## User goal" as well as "user goal:" labeled lines).
check_field 2 "user goal" \
  '(user[ -]?goal)' \
  ''

# Field 3: exact artifact list through Phase E
check_field 3 "exact artifact list through Phase E" \
  '(artifact[ -]?list|artifacts? through phase e|phase[ -]?e )' \
  '[Pp]hase[ -]?E'

# Field 4: strict-provider path + canonical final-status string
check_field 4 "strict-provider path" \
  '(strict[ -]?(p3 |provider )?path|strict[ -]?p3 dispatch)' \
  'strict_p3_review_complete'

# Field 5: provider-limited fallback path + canonical final-status string
check_field 5 "provider-limited fallback path" \
  '(provider[ -]?limited[ -]?fallback[ -]?path|provider[ -]?limited[ -]?review[ -]?exception)' \
  'provider_limited_fallback_complete'

# Field 6: stop-only path (must distinguish from "CLI unavailable" as stop)
check_field 6 "stop-only path" \
  '(stop[ -]?only|stop[ -]?conditions?|conditions? under which.*stop)' \
  '(prerequisite|prerequisites? missing|work prerequisite|CLI unavailable is NOT|missing prerequisite)'

# Field 7: validation commands (verify-all.sh is the canonical floor)
check_field 7 "validation commands" \
  '(validation[ -]?commands?|validation[ -]?commands? to run)' \
  '(scripts/verify-all\.sh|scripts/llm-dev verify|verify-frontmatter\.sh)'

# Field 8: commit / tag / push / merge / issue-closure policy
check_field 8 "commit/tag/push/merge/issue-closure policy" \
  '(commit.*tag.*push|release[ -]?action|maintainer[ -]?deferred|tag/push|tag,? push)' \
  '(commit|tag|push).*(maintainer|deferred|out of scope)'

# Field 9: final response status language (one of the canonical strings)
check_field 9 "final response status language" \
  '(final[ -]?(response[ -]?)?status[ -]?(language|string)?)' \
  '(strict_p3_review_complete|provider_limited_fallback_complete)'

# Field 10: lifecycle ownership + role split + own-family guard
check_field_section 10 "lifecycle ownership and role split" \
  '(role[ -]?split|lifecycle[ -]?(ownership|dispatcher)|board[ -]?dispatch ownership)' \
  'implementation[ -]?orchestrator.{0,120}owns.{0,80}(slice )?lifecycle.{0,80}end[ -]?to[ -]?end' \
  'meta[ -]?orchestrator.{0,160}(control[ -]?plane|does not run the board|authored this handoff).{0,160}(unless|explicitly delegates|delegates)' \
  '(lifecycle[ -]?dispatcher[[:space:]]*/[[:space:]]*operator|lifecycle[ -]?dispatcher)' \
  'implementation[ -]?author[[:space:]]*/[[:space:]]*fix[ -]?author' \
  'external[ -]?review[[:space:]]*/[[:space:]]*verifier[[:space:]]*/[[:space:]]*final[ -]?approval' \
  '((must[[:space:]-]+not|cannot|can[[:space:]-]+not|may[[:space:]-]+not|does[[:space:]-]+not)[[:space:]]+(count|counting)|forbidden[[:space:]-]+(to[[:space:]]+)?count|prohibit(s|ed)?[[:space:]]+(count|counting)).{0,100}(own|same).{0,30}family.{0,100}review[[:space:]]*/[[:space:]]*verifier.{0,60}seat'

if [[ "$require_concurrent_wave_contract" == "1" ]]; then
  # ---------------------------------------------------------------------------
  # Field 11: the CONCURRENT-WAVE CONTRACT (V2-I246 / #246 item D).
  #
  # #246's acceptance criteria require that "the canonical implementation-orchestrator
  # template/checker rejects a handoff that says only 'dispatch all three' without the explicit
  # start-all-before-awaiting contract". That wording is the whole point: "dispatch all three" lets
  # an orchestrator run three commands sequentially and still produce otherwise-valid receipts,
  # which is exactly how a sequential board acquires the appearance of a concurrent one.
  #
  # Checked against the WHOLE DOCUMENT rather than one section, deliberately. In the canonical
  # prompt the contract is legitimately spread across two places — the design requirements name the
  # substrate mutex and the fan-in boundaries, while the board-execution section carries the
  # start-all-before-awaiting instruction — and a single-section check both misses that and matches
  # the first incidental prose mention of "concurrent wave" instead. Each element is a SEPARATE
  # assertion so a partial regression cannot hide behind the others.
  #
  # (a) the explicit start-all-before-awaiting instruction.
  #
  # NEGATION-AWARE, because the naive form was satisfiable by text DENYING the contract. Found by
  # my own fixture: a document containing "does not say to start every seat before awaiting any
  # seat" matched the positive pattern and passed. A checker that accepts a sentence asserting the
  # contract's ABSENCE is worse than no checker, so the instruction must appear at least once
  # WITHOUT a negator in front of it.
  concurrent_wave_instruction='(start|launch)[a-z]*[[:space:]]+(every|all)[^.]{0,90}(seat|child|sibling)[^.]{0,90}before[^.]{0,50}await'
  concurrent_wave_negated='(not|never|without|no need to|fails to|omits to|does[[:space:]-]*n.t|lacks|missing)[^.]{0,40}'"$concurrent_wave_instruction"
  regex_contract+=("Field 11 (concurrent-wave contract: start-all-before-awaiting) instruction /${concurrent_wave_instruction}/i")
  if ! grep -qiE "$concurrent_wave_instruction" "$prompt_file"; then
    failures+=("Field 11 (concurrent-wave contract: start-all-before-awaiting): missing — no match for regex '${concurrent_wave_instruction}'")
  elif ! grep -iE "$concurrent_wave_instruction" "$prompt_file" | grep -qivE "$concurrent_wave_negated"; then
    failures+=("Field 11 (concurrent-wave contract: start-all-before-awaiting): every occurrence of the start-all-before-awaiting instruction is NEGATED; the handoff describes the contract's absence rather than stating it")
  fi

  # (b) which phases fan OUT concurrently
  check_field 11 "concurrent-wave contract: fan-out phases named" \
    '(B\.1|D\.2|D\.5)' \
    '(B\.1[^.]{0,80}D\.[25]|D\.2 and D\.5|fan[ -]?out)'

  # (c) which boundaries fan IN — the dependent stages that must NOT be parallelized
  check_field 11 "concurrent-wave contract: fan-in boundary named" \
    '(fan[ -]?in|consolidat|dependent stage|sequential lifecycle boundar|after terminal|before D\.6)' \
    '(consolidat|fan[ -]?in|dependent stage|after terminal D\.5|before D\.6)'

  # (d) a named, scope-bounded substrate mutex
  check_field 11 "concurrent-wave contract: bounded substrate mutex" \
    '(mutex|substrate)' \
    'mutex[^.]{0,160}(must not|cannot|not prevent|bounded|constrained substrate)'

  # (e) ordinary sequential execution is not pre-authorized
  check_field 11 "concurrent-wave contract: sequential not pre-authorized" \
    '(sequential)' \
    '(sequential[^.]{0,120}(exception|not pre-authorized|authoriz)|authorized sequential exception)'

  # A handoff must not INVERT the contract while nominally containing it — the same
  # semantic-inversion guard issue #188 established for Worktree Isolation.
  concurrent_wave_inversion='((sequential|one[ -]at[ -]a[ -]time)[[:space:]-]+(execution[[:space:]-]+)?(is[[:space:]-]+)?(fine|ok|okay|acceptable|permitted|allowed|the[[:space:]-]+default|pre[ -]?authorized)|(may|can|feel[[:space:]-]+free[[:space:]-]+to)[[:space:]-]+(run|execute|dispatch)[^.]{0,60}sequentially[^.]{0,40}without[^.]{0,30}authoriz|await[^.]{0,40}(each|one)[^.]{0,40}before[^.]{0,40}(launching|starting)[^.]{0,20}the[^.]{0,20}next)'
  regex_contract+=("Field 11 (concurrent-wave contract) inversion /${concurrent_wave_inversion}/i")
  if grep -qiE "$concurrent_wave_inversion" "$prompt_file"; then
    failures+=("Field 11 (concurrent-wave contract): the contract is INVERTED — the handoff authorizes ordinary sequential execution or await-then-launch ordering")
  fi
fi

# Issue #188: dedicated worktrees are the parallel slice execution boundary.
worktree_guard_target='(git[[:space:]]+(checkout|switch)|git status --short --branch|git worktree add)'
worktree_guard_inversion='((do[[:space:]-]+not[[:space:]-]+forbid|need[[:space:]-]+not|no[[:space:]-]+need|not[[:space:]-]+required[[:space:]-]+to).{0,120}'"$worktree_guard_target"'|(may|can|could).{0,40}(skip|omit|bypass).{0,80}'"$worktree_guard_target"'|(fine[[:space:]-]+to|ok[[:space:]-]+to|okay[[:space:]-]+to|free[[:space:]-]+to|feel[[:space:]-]+free[[:space:]-]+to|permitted[[:space:]-]+to|allowed[[:space:]-]+to|encouraged[[:space:]-]+to).{0,120}'"$worktree_guard_target"'|'"$worktree_guard_target"'.{0,120}(is[[:space:]-]+)?(permitted|allowed|optional|encouraged|fine|ok|okay|unnecessary|needless|redundant|not[[:space:]-]+needed|not[[:space:]-]+necessary|may[[:space:]-]+be[[:space:]-]+skipped|can[[:space:]-]+be[[:space:]-]+skipped|may[[:space:]-]+be[[:space:]-]+omitted|can[[:space:]-]+be[[:space:]-]+omitted))'

check_field_section W "worktree isolation" \
  '^#{1,6}[[:space:]]+.*worktree[ -]?isolation' \
  '((shared|root)[[:space:]/-]+checkout|shared/root checkout)[[:space:]:]+`(/|<WORKSPACE>|<ROOT_CHECKOUT>|<[^>]*(ROOT|WORKSPACE)[^>]*>|[.][.]/|[.]/|~/)[^`]*`.{0,160}(meta[[:space:]]*/[[:space:]]*control[ -]?plane|control[ -]?plane)' \
  '(dedicated[ -]?(slice )?(git )?worktree|slice[ -]?worktree)[[:space:]:]+`(/|<WORKTREE_ROOT>|<[^>]*WORKTREE[^>]*>|[.][.]/|[.]/|~/)[^`]*`' \
  '((do|must)[[:space:]-]+not[[:space:]-]+run.{0,100}git[[:space:]]+(checkout|switch).{0,140}(shared|root)|git[[:space:]]+(checkout|switch).{0,140}(shared|root).{0,100}(is[[:space:]-]+)?forbidden)' \
  'git status --short --branch' \
  '(confirm|verify).{0,120}(expected[ -]?)?(branch/head|branch|head)' \
  'before.{0,240}(board dispatch|provider[ -]?limited fallback|provider fallback|rebase|push/force-push|force-push|push|lifecycle verification).{0,240}run.{0,40}git status --short --branch' \
  'board dispatch' \
  'provider[ -]?limited fallback|provider fallback' \
  'rebase' \
  'push/force-push|force-push|push' \
  'lifecycle verification' \
  'git worktree add' \
  '(lock files?.{0,160}(coordinate|help|secondary|not).{0,80}boundary|dedicated worktrees?.{0,120}boundary)'

reject_section_content W "worktree isolation" \
  '^#{1,6}[[:space:]]+.*worktree[ -]?isolation' \
  "$worktree_guard_inversion" \
  "Worktree Isolation must not invert the checkout ban, status checkpoint, or git-worktree-add requirement"

reject_matching_worktree_paths W "worktree isolation" \
  '^#{1,6}[[:space:]]+.*worktree[ -]?isolation' \
  "Worktree Isolation must name a dedicated worktree path distinct from the shared/root checkout path"

if [[ ${#failures[@]} -eq 0 ]]; then
  if [[ "$explain_regex" == "1" ]]; then
    echo "check-meta-orchestrator-handoff: regex contract"
    for r in "${regex_contract[@]}"; do
      echo "  - $r"
    done
  fi
  if [[ "$require_concurrent_wave_contract" == "1" ]]; then
    echo "check-meta-orchestrator-handoff: OK ($prompt_file — Worktree Isolation + 11/11 fields detected, concurrent-wave contract REQUIRED)"
  else
    echo "check-meta-orchestrator-handoff: OK ($prompt_file — Worktree Isolation + 10/10 fields detected; field 11 (concurrent-wave contract) NOT checked — pass --require-concurrent-wave-contract to require it)"
  fi
  exit 0
fi

echo "check-meta-orchestrator-handoff: FAILED ($prompt_file — ${#failures[@]} field(s) missing)" >&2
for f in "${failures[@]}"; do
  echo "  - $f" >&2
done
if [[ "$explain_regex" == "1" ]]; then
  echo "" >&2
  echo "Regex contract:" >&2
  for r in "${regex_contract[@]}"; do
    echo "  - $r" >&2
  done
fi
echo "" >&2
echo "See templates/24-meta-orchestrator-kickoff.md § 10.5 for the canonical Worktree Isolation + 11-field handoff checklist." >&2
exit 1
