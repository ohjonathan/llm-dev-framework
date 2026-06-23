#!/usr/bin/env bash
# verify-wave0-deterministic.sh — v2 Wave 0 recommendation-only merge-evidence gate.
#
# The full scripts/verify-all.sh is unrunnable-to-completion on hosts where the
# AGY/gemini auth environment is broken (issue #109 / F-D: cli-probe.sh's
# `agy auth status` hangs with no timeout, so the r27 fixture inside verify-all
# never returns). This wrapper runs ONLY the deterministic, hang-free subset that
# constitutes the Wave-0 recommendation-only green evidence — the same checks an
# external reviewer (ChatGPT, PR #106) ran independently:
#   verify-schema, verify-frontmatter, verify-run-state, verify-coverage
#   (incl. the L2 digest-injectivity fixture), verify-capability, and per-bundle
#   verify-family-dispatch --require-complete for the three v2-wave0 boards.
#
# Exit convention:
#   0 — every check verified green
#   1 — any check FAILED *or could not run* (a missing dependency is NOT silently
#       passed: "green" is only claimed when the checks actually ran)
#
# This is NOT a substitute for the full verify-all.sh once F-D (#109) is fixed; it
# is the honest, runnable evidence for the recommendation-only freeze in the
# meantime. Referenced by the G-test-1 gate of manifest/v2-wave0-L{1,2,3}.yaml.

set -uo pipefail

here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
bundle="$(cd "$here/.." && pwd)"
fail=0

run() {
  local label="$1"
  shift
  echo "::: $label :::"
  if "$@"; then
    echo "  OK — $label"
  else
    echo "  FAILED ($?) — $label" >&2
    fail=1
  fi
  echo
}

run "verify-schema.sh"          bash "$here/verify-schema.sh"
run "verify-frontmatter.sh"     bash "$here/verify-frontmatter.sh"
run "verify-run-state.sh"       bash "$here/verify-run-state.sh"
run "verify-coverage.sh"        bash "$here/verify-coverage.sh"
run "verify-capability.sh"      bash "$here/verify-capability.sh"

for n in 1 2 3; do
  run "verify-family-dispatch L$n (--require-complete)" \
    bash "$here/verify-family-dispatch.sh" --require-complete \
      --intent "$bundle/review-board/v2-wave0-L$n-dispatch-intent.yaml" \
      --result "$bundle/review-board/v2-wave0-L$n-dispatch-result.yaml"
done

if [[ "$fail" -ne 0 ]]; then
  echo "verify-wave0-deterministic: FAILED — at least one deterministic check did not verify green" >&2
  exit 1
fi
echo "verify-wave0-deterministic: OK (Wave-0 recommendation-only deterministic subset green)"
exit 0
