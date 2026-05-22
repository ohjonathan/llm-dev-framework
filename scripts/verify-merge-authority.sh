#!/usr/bin/env bash
# verify-merge-authority.sh — v1.9.0 draft
#
# Enforces the merge-sensitive action grammar from adopter retro #10.
# Recommendation and spot-check language carry no merge authority. The only
# manifest shape that grants release authority is an explicit action grant
# with the exact action phrase:
#   yes, mark PR #N ready and merge via merge commit

set -euo pipefail

here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
bundle="$(cd "$here/.." && pwd)"

usage() {
  cat <<'USAGE'
usage: bash scripts/verify-merge-authority.sh [--manifest <path>]

Validates manifest.merge_authority. With no --manifest, bundled example
manifests are checked and usually pass with no authority block.
USAGE
}

manifests=()
if [[ "${1:-}" == "--manifest" ]]; then
  if [[ -z "${2:-}" || ! -r "$2" ]]; then
    usage >&2
    exit 64
  fi
  manifests=("$2")
elif [[ $# -eq 0 ]]; then
  manifests=(
    "$bundle/manifest/example-manifest.yaml"
    "$bundle/manifest/example-user-facing-manifest.yaml"
  )
else
  usage >&2
  exit 64
fi

python3 - "${manifests[@]}" <<'PY'
import re
import sys

import yaml

failures = []
checked = 0
exact_re = re.compile(r"^yes, mark PR #([1-9][0-9]*) ready and merge via merge commit$")

for path in sys.argv[1:]:
    try:
        with open(path) as f:
            manifest = yaml.safe_load(f) or {}
    except (OSError, yaml.YAMLError) as exc:
        failures.append(f"{path}: cannot read manifest: {exc}")
        continue

    authority = manifest.get("merge_authority")
    if authority in (None, ""):
        continue
    checked += 1
    if not isinstance(authority, dict):
        failures.append(f"{path}: merge_authority must be an object")
        continue

    mode = authority.get("mode")
    if mode not in {"recommendation_only", "operator_spot_check", "explicit_action_grant"}:
        failures.append(f"{path}: merge_authority.mode has unsupported value {mode!r}")
        continue

    action = str(authority.get("authorized_action") or "").strip()
    pr_number = authority.get("pr_number")
    merge_method = authority.get("merge_method")

    if mode != "explicit_action_grant":
        forbidden = [
            name for name in ("pr_number", "authorized_action", "merge_method", "authority_grant_ref")
            if authority.get(name)
        ]
        if forbidden:
            failures.append(
                f"{path}: merge_authority.mode={mode} carries no release authority; remove {', '.join(forbidden)}"
            )
        continue

    match = exact_re.match(action)
    if not match:
        failures.append(
            f"{path}: explicit_action_grant requires exact authorized_action "
            "'yes, mark PR #N ready and merge via merge commit'"
        )
        continue

    action_pr = int(match.group(1))
    if not isinstance(pr_number, int) or pr_number != action_pr:
        failures.append(f"{path}: pr_number must equal PR in authorized_action ({action_pr})")
    if merge_method != "merge commit":
        failures.append(f"{path}: merge_method must be 'merge commit'")
    if not str(authority.get("authority_grant_ref") or "").strip():
        failures.append(f"{path}: explicit_action_grant requires authority_grant_ref")

if failures:
    for failure in failures:
        print(f"verify-merge-authority: FAIL: {failure}", file=sys.stderr)
    sys.exit(1)

print(f"verify-merge-authority: OK ({checked} authority block(s) checked)")
PY
