#!/usr/bin/env bash
# verify-shellcheck.sh — v1.3
#
# Run shellcheck over every .sh under scripts/ and examples/, plus the
# extensionless repo-local wrapper scripts/llm-dev. Fails on warning-level
# or error-level findings; info-level hints are non-fatal (opt-in via
# --severity info for stricter linting).
#
# Soft-skip (exit 2) when shellcheck is not installed — lets the
# outer verify-all.sh harness surface the missing-tool dependency
# without failing the full suite. Install via:
#   brew install shellcheck   # macOS
#   apt install shellcheck    # Debian/Ubuntu
#
# Addresses v1.2-build-retro #13 (day-one.sh `sed -e` bug family
# caught by end-to-end test; shellcheck would have caught it at
# conformance time).
#
# Exit codes:
#   0 — all scripts clean at the chosen severity level.
#   1 — at least one script has findings at the severity threshold.
#   2 — shellcheck not installed (soft-skip for verify-all harness).

set -u

here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
bundle="$(cd "$here/.." && pwd)"

if ! command -v shellcheck >/dev/null 2>&1; then
  echo "verify-shellcheck: shellcheck not installed — skip (install via \`brew install shellcheck\`)" >&2
  exit 2
fi

# Collect .sh files under scripts/ and examples/, plus extensionless
# executable wrappers that are still bash scripts.
targets=()
for f in "$bundle/scripts"/*.sh "$bundle/examples"/*.sh "$bundle/scripts/llm-dev"; do
  [[ -r "$f" ]] && targets+=("$f")
done

if [[ ${#targets[@]} -eq 0 ]]; then
  echo "verify-shellcheck: no shell targets found under scripts/ or examples/"
  exit 0
fi

# `--severity=warning` means info-level hints do NOT fail the check.
# Intentional: info-level hints (SC2086 word-splitting reminders, style
# suggestions) are frequently intentional in bash scripts and would
# otherwise require inline shellcheck-disable comments on nearly every
# iteration. Warning+ findings are real bugs (return-value masking,
# unused variables, undefined-behavior patterns).
if shellcheck --severity=warning "${targets[@]}"; then
  echo "verify-shellcheck: OK (${#targets[@]} scripts clean at severity=warning)"
  exit 0
else
  echo "verify-shellcheck: FAILED — see shellcheck output above" >&2
  exit 1
fi
