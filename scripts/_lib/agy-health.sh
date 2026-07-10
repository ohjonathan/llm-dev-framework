# shellcheck shell=bash
# Shared AGY health classifiers for cli-probe.sh and dispatch-family-review.sh.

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
  printf '%s' "$text" | grep -iqE 'auth(entication)?[ _-]?(expired|required|failed|unavailable)|login required|please (log[ -]?in|sign[ -]?in)|credential(s)? (unavailable|missing|invalid)|not (logged|signed) in|unauthenticated'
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

agy_classify_streams() {
  local text="" path
  for path in "$@"; do
    if [[ -n "$path" && -f "$path" ]]; then
      text="${text}
$(cat "$path")"
    fi
  done
  agy_classify_text "$text"
}

agy_status_requires_auth_login() {
  [[ "${1:-}" == "auth-unavailable" ]]
}
