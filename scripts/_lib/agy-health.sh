# shellcheck shell=bash
# Shared AGY health classifiers for cli-probe.sh and dispatch-family-review.sh.

# Kept as one value so the line-ordered AGY-log recovery rule below uses the
# exact same failure language as the ordinary stream classifier.
AGY_AUTH_UNAVAILABLE_PATTERN='auth(entication)?[ _-]?(expired|required|failed|unavailable)|login required|please (log[ -]?in|sign[ -]?in)|credential(s)? (unavailable|missing|invalid)|not (logged|signed) in|unauthenticated'

# AGY 1.1.1 made `--print` require an explicit prompt value.  The
# framework's receipt-bearing substrate passes a canonical `@file` reference
# and therefore has one stable, fail-closed minimum version rather than
# attempting to infer argument semantics from the still-ambiguous --help text.
AGY_PRINT_FILE_REFERENCE_MIN_VERSION='1.1.1'

# Return zero only for a stable (non-prerelease) AGY semver that supports the
# wrapper's `--print @<canonical-prompt-file>` delivery form.  Version strings
# may include a product prefix (for example `agy 1.1.1`), but prereleases are
# intentionally refused: their command-line behavior has not been attested by
# the deterministic substrate fixture.
agy_version_supports_print_file_reference() {
  local version_text="${1:-}" major minor patch
  if [[ ! "$version_text" =~ (^|[^0-9A-Za-z.+-])v?(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)($|[^0-9A-Za-z.+-]|[+][0-9A-Za-z-]+([.][0-9A-Za-z-]+)*($|[^0-9A-Za-z.+-])) ]]; then
    return 1
  fi
  major="${BASH_REMATCH[2]}"
  minor="${BASH_REMATCH[3]}"
  patch="${BASH_REMATCH[4]}"
  if (( 10#$major > 1 )); then
    return 0
  fi
  if (( 10#$major < 1 )); then
    return 1
  fi
  if (( 10#$minor > 1 )); then
    return 0
  fi
  if (( 10#$minor < 1 )); then
    return 1
  fi
  (( 10#$patch >= 1 ))
}

agy_help_has_flag() {
  local help_text="$1" flag="$2"
  # Match a standalone long flag. This deliberately prevents --print-timeout
  # from satisfying the bare --print contract.
  printf '%s' "$help_text" | grep -qE "(^|[^A-Za-z0-9_-])${flag}($|[^A-Za-z0-9_-])"
}

agy_help_advertises_auth_status() {
  local help_text="$1"
  printf '%s' "$help_text" | grep -iqE '(^|[[:space:]])auth[[:space:]-]+status($|[[:space:]])'
}

agy_help_advertises_log_file() {
  agy_help_has_flag "$1" "--log-file"
}

agy_text_matches_local_listener_blocked() {
  local text="$1"
  printf '%s' "$text" | grep -iqE 'listen tcp .*127[.]0[.]0[.]1.*bind: (operation not permitted|permission denied)|listen tcp .*localhost.*bind: (operation not permitted|permission denied)|bind: (operation not permitted|permission denied)'
}

agy_text_matches_sandbox_filesystem_denied() {
  local text="$1"
  printf '%s' "$text" | grep -iqE '([.]gemini/antigravity-cli/(log|logs|crash|crashes)|antigravity-cli/(log|logs|crash|crashes)).*(operation not permitted|permission denied)|failed to redirect output for cli|failed to initialize crash reporter'
}

agy_text_matches_auth_unavailable() {
  local text="$1"
  printf '%s' "$text" | grep -iqE "$AGY_AUTH_UNAVAILABLE_PATTERN"
}

# AGY v1.1.0 can write unauthenticated background-startup messages before it
# silently recovers credentials from the keyring.  This exception is narrowly
# limited to the wrapper-owned AGY log: direct stdout/stderr auth failures
# remain fatal, and a later auth failure in the log still wins.  The recovery
# ordered keyring → silent-auth pair must occur after the final auth-failure
# line. Generic "auth succeeded" and bare token-load messages are not enough.
agy_log_auth_recovered_after_failure() {
  local text="$1"
  printf '%s\n' "$text" | awk -v auth_pattern="$AGY_AUTH_UNAVAILABLE_PATTERN" '
    {
      line = tolower($0)
      if (line ~ auth_pattern) {
        last_failure = NR
      }
      if (line ~ /chainedauth: authenticated via keyring/) {
        last_keyring_auth = NR
      }
      if (line ~ /print mode: silent auth succeeded/) {
        last_silent_auth = NR
      }
    }
    END {
      exit !(last_failure > 0 &&
             last_keyring_auth > last_failure &&
             last_silent_auth > last_keyring_auth)
    }
  '
}

agy_classify_text() {
  local text="$1"
  if agy_text_matches_local_listener_blocked "$text"; then
    printf 'local-listener-blocked'
    return 0
  fi
  if agy_text_matches_sandbox_filesystem_denied "$text"; then
    printf 'sandbox-filesystem-denied'
    return 0
  fi
  if agy_text_matches_auth_unavailable "$text"; then
    printf 'auth-unavailable'
    return 0
  fi
  return 1
}

agy_classify_log_text() {
  local text="$1"
  if agy_text_matches_local_listener_blocked "$text"; then
    printf 'local-listener-blocked'
    return 0
  fi
  if agy_text_matches_sandbox_filesystem_denied "$text"; then
    printf 'sandbox-filesystem-denied'
    return 0
  fi
  if agy_text_matches_auth_unavailable "$text" \
     && ! agy_log_auth_recovered_after_failure "$text"; then
    printf 'auth-unavailable'
    return 0
  fi
  return 1
}

# Input provenance for a captured stdout stream (i198-remediation).
#
# Startup-auth classification is a question about STARTUP DIAGNOSTICS, so it may
# only read streams that could carry them. For an AGY review dispatch, stdout is
# the transported review itself: a completed review that merely DISCUSSES
# `auth unavailable` / `auth-unavailable` is not a startup diagnostic, and
# admitting it produced the shipped issue-198 false positive.
#
# The caller — never the model, and never an ambient environment variable —
# declares the provenance from facts it owns. Only the exact literal
# `completed-response` withdraws stdout's auth eligibility; every other value,
# including the default and any unknown value, keeps the historical behavior, so
# the boundary is fail-closed by construction and 3-argument callers (the
# ordinary preflight classifier in cli-probe.sh and dispatch-family-review.sh)
# are unaffected. stderr and the wrapper-owned log are startup-diagnostic
# channels regardless of stdout provenance and are never suppressed by it.
AGY_STDOUT_PROVENANCE_STARTUP_DIAGNOSTIC='startup-diagnostic'
AGY_STDOUT_PROVENANCE_COMPLETED_RESPONSE='completed-response'

agy_classify_streams() {
  local stdout_path="${1:-}" stderr_path="${2:-}" log_path="${3:-}"
  local stdout_provenance="${4:-$AGY_STDOUT_PROVENANCE_STARTUP_DIAGNOSTIC}"
  local stdout_text="" stderr_text="" log_text="" combined_text auth_stdout_text
  if [[ -n "$stdout_path" && -f "$stdout_path" ]]; then
    stdout_text="$(cat "$stdout_path")"
  fi
  if [[ -n "$stderr_path" && -f "$stderr_path" ]]; then
    stderr_text="$(cat "$stderr_path")"
  fi
  if [[ -n "$log_path" && -f "$log_path" ]]; then
    log_text="$(cat "$log_path")"
  fi

  # Preserve the global #198 precedence across every captured stream. A
  # startup listener or sandbox denial is more specific than a concurrent
  # auth-shaped line and must not be masked by source ordering.
  combined_text="${stdout_text}
${stderr_text}
${log_text}"
  if agy_text_matches_local_listener_blocked "$combined_text"; then
    printf 'local-listener-blocked'
    return 0
  fi
  if agy_text_matches_sandbox_filesystem_denied "$combined_text"; then
    printf 'sandbox-filesystem-denied'
    return 0
  fi

  # Do not let a later success marker in the AGY diagnostic log suppress an
  # auth failure emitted directly by the command itself. The recovery rule is
  # available only to the wrapper-owned log.
  #
  # A stdout stream the caller has proven to be the completed response carries
  # no startup diagnostics, so it is not auth-classification input. An
  # error-shaped stdout that never passed that boundary keeps its eligibility
  # and stays fatal.
  auth_stdout_text="$stdout_text"
  if [[ "$stdout_provenance" == "$AGY_STDOUT_PROVENANCE_COMPLETED_RESPONSE" ]]; then
    auth_stdout_text=""
  fi
  if agy_text_matches_auth_unavailable "$auth_stdout_text" \
     || agy_text_matches_auth_unavailable "$stderr_text"; then
    printf 'auth-unavailable'
    return 0
  fi
  if agy_classify_log_text "$log_text"; then
    return 0
  fi
  return 1
}

agy_status_requires_auth_login() {
  [[ "${1:-}" == "auth-unavailable" ]]
}
