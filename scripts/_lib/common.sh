# shellcheck shell=bash
# Shared shell helpers for NEW framework scripts (engineering-health EH-7).
# Sourced, never executed — no shebang by design.
#
# Forward-only by doctrine (framework.md, "Shared shell/frontmatter
# helpers"): NEW scripts source this from day one; EXISTING scripts
# migrate only when a deliverable already touches that code region.
# Bulk migration is forbidden (EH-13) — it churns byte-pinned fixture
# suites for zero behavior gain.
#
# Usage from a script in scripts/:
#   source "$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)/_lib/common.sh"
#   llm_dev_anchor            # sets: here, bundle
#   llm_dev_require_cmd yq "yq is needed to parse the manifest"
#
# Exit-code convention (house style, verify-all contract):
#   0 = pass, 1 = fail, 2 = skip (missing optional prerequisite).

# llm_dev_die MESSAGE...
# Print "<script>: MESSAGE" to stderr and exit 1 (a check FAILURE).
llm_dev_die() {
  echo "${0##*/}: $*" >&2
  exit 1
}

# llm_dev_skip MESSAGE...
# Print "<script>: SKIP: MESSAGE" to stderr and exit 2 (the verify-all
# skip convention for missing optional prerequisites).
llm_dev_skip() {
  echo "${0##*/}: SKIP: $*" >&2
  exit 2
}

# llm_dev_require_cmd CMD [WHY]
# Exit 2 (skip) when CMD is not on PATH — a missing optional tool is a
# skip, never a silent pass and never a hard failure.
llm_dev_require_cmd() {
  command -v "$1" >/dev/null 2>&1 || llm_dev_skip "$1 not available${2:+ — $2}"
}

# llm_dev_anchor
# Set the canonical directory anchors used across the verifier family:
#   here   — the directory of the CALLING script
#   bundle — the framework bundle root (parent of scripts/)
# Callers keep using the variables exactly as the existing idiom does.
llm_dev_anchor() {
  # shellcheck disable=SC2034  # here/bundle are the caller's variables
  here="$(cd "$(dirname "${BASH_SOURCE[1]}")" && pwd)"
  # shellcheck disable=SC2034
  bundle="$(cd "$here/.." && pwd)"
}
