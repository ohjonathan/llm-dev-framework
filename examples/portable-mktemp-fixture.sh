#!/usr/bin/env bash
# portable-mktemp-fixture.sh — Wave 0 portability, cause 2.
#
# `mktemp -t <name>` is not portable:
#   * BSD/macOS     — `-t` is a filename PREFIX; mktemp appends randomness.
#   * GNU coreutils — `-t` is a TEMPLATE requiring >=3 trailing `X`s, and
#                     hard-fails otherwise ("too few X's in template").
#
# The three OpenCode-path call sites in scripts/dispatch-family-review.sh used
# the BSD form, so every OpenCode dispatch aborted on any GNU host. This is one
# of two PRODUCTION defects in the Wave 0 portability umbrella (the other is the
# `--model auto` probe ignoring --cli-binary), and it breaks every Linux adopter
# executing the affected OpenCode path. It is not a test artifact.
#
# This fixture:
#   1. Proves the platform divergence is real ON THIS HOST rather than assuming
#      it (GNU: old form fails / new form works; BSD: both work).
#   2. Exercises the REAL helper, extracted from the shipped script, including
#      its TMPDIR-rejection branches.
#   3. Guards against reintroduction anywhere under scripts/.
#
# Exit codes: 0 pass, 1 fail, 2 skip (house contract, scripts/_lib/common.sh).

set -uo pipefail

here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
bundle="$(cd "$here/.." && pwd)"
target="$bundle/scripts/dispatch-family-review.sh"

fail=0
pass() { echo "  PASS $1"; }
bad()  { echo "  FAIL $1"; fail=1; }

[[ -r "$target" ]] || { echo "portable-mktemp-fixture: SKIP (dispatch-family-review.sh unreadable)"; exit 2; }

# --- extract the REAL helper so we test shipped code, not a copy -------------
helper_src="$(awk '/^opencode_portable_mktemp\(\) \{$/{f=1} f{print} f&&/^\}$/{exit}' "$target")"
if [[ -z "$helper_src" ]]; then
  bad "could not extract opencode_portable_mktemp from dispatch-family-review.sh"
  echo "portable-mktemp-fixture: FAILED"
  exit 1
fi
eval "$helper_src"
pass "extracted opencode_portable_mktemp from the shipped script"

# --- 1. platform divergence is real, not assumed -----------------------------
# GNU mktemp answers --version; BSD mktemp does not.
if mktemp --version >/dev/null 2>&1; then
  flavor=GNU
else
  flavor=BSD
fi
echo "  (mktemp flavor on this host: $flavor)"

# LC_ALL=C pins the diagnostic to English so the "too few X" assertion below is
# not locale-dependent. Without it this fixture would fail on a localized GNU
# host purely because the message was translated. Pinning the locale keeps the
# stronger diagnostic assertion instead of weakening it to a bare exit-status
# check.
old_out="$(LC_ALL=C mktemp -t portable-mktemp-probe 2>&1)"; old_rc=$?
[[ $old_rc -eq 0 ]] && rm -f "$old_out"
if [[ "$flavor" == "GNU" ]]; then
  if [[ $old_rc -ne 0 ]] && printf '%s' "$old_out" | grep -qi "too few X"; then
    pass "GNU: the OLD \`mktemp -t <name>\` form fails as expected (regression is real here)"
  else
    bad "GNU: expected the OLD form to fail with 'too few X's'; rc=$old_rc out='$old_out'"
  fi
else
  if [[ $old_rc -eq 0 ]]; then
    pass "BSD: the OLD form succeeds (which is exactly why this bug was invisible on macOS)"
  else
    bad "BSD: expected the OLD form to succeed; rc=$old_rc out='$old_out'"
  fi
fi

# --- 2. the NEW helper works on THIS host, whatever the flavor ---------------
f="$(opencode_portable_mktemp portable-mktemp-selftest)"; rc=$?
if [[ $rc -eq 0 && -f "$f" ]]; then
  pass "new helper created a file on $flavor ($f)"
else
  bad "new helper failed on $flavor (rc=$rc, path='$f')"
fi
[[ "$f" == *XXXXXXXXXX* ]] && bad "template placeholders were not substituted: $f" \
                           || pass "template placeholders substituted (no literal X run left)"
perms="$(ls -l "$f" | cut -c1-10)"
[[ "$perms" == "-rw-------" ]] && pass "created 0600, unchanged from prior behaviour" \
                               || bad "expected 0600, got $perms"
rm -f "$f"

# --- 3. TMPDIR is honoured when safe ----------------------------------------
safe="$(mktemp -d "${TMPDIR:-/tmp}/pmf-safe.XXXXXX")"
f="$(TMPDIR="$safe" opencode_portable_mktemp lbl)"
[[ "$f" == "$safe/"* ]] && pass "a safe TMPDIR is honoured" || bad "safe TMPDIR ignored: $f"
rm -f "$f"

# --- 4. an unsafe TMPDIR is REJECTED, not sanitized --------------------------
# Negative cases: each must fall back to /tmp rather than write where TMPDIR points.
reject_case() {
  local label="$1" val="$2" out
  out="$(TMPDIR="$val" opencode_portable_mktemp lbl)"
  if [[ "$out" == /tmp/* ]]; then
    pass "rejected $label -> fell back to /tmp"
  else
    bad "did NOT reject $label; wrote to $out"
  fi
  rm -f "$out"
}
reject_case "relative TMPDIR"       "relative/dir"
reject_case "traversal TMPDIR"      "$safe/../../etc"
reject_case "nonexistent TMPDIR"    "$safe/does-not-exist"
reject_case "empty TMPDIR"          ""
rm -rf "$safe"

# --- 5. reintroduction guard -------------------------------------------------
# Any `mktemp -t` whose template lacks a 3+ X run is non-portable. This is the
# assertion that keeps cause 2 from coming back anywhere under scripts/.
# grep -n gives "path:line:content". Drop comment lines (content starting with
# `#`) so this fixture's own explanatory prose cannot trip its own guard, then
# keep only templates lacking a 3+ X run.
offenders="$(grep -rnE 'mktemp[[:space:]]+-t[[:space:]]' "$bundle/scripts" 2>/dev/null \
             | grep -vE '^[^:]+:[0-9]+:[[:space:]]*#' \
             | grep -vE 'mktemp[[:space:]]+-t[[:space:]]+[^[:space:]]*XXX' || true)"
if [[ -z "$offenders" ]]; then
  pass "no non-portable \`mktemp -t <name>\` remains in scripts/ code"
else
  bad "non-portable mktemp -t template(s) found:"
  printf '        %s\n' "$offenders"
fi

echo
if [[ $fail -ne 0 ]]; then
  echo "portable-mktemp-fixture: FAILED"
  exit 1
fi
echo "portable-mktemp-fixture: OK"
