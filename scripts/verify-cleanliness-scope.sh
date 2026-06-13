#!/usr/bin/env bash
# verify-cleanliness-scope.sh — v1.11.0
#
# Static linter for clean-tree branch gates (issue #64 item 1). In
# multi-session adopter repos a repo-wide `git status --porcelain`
# branch gate with expect `empty` trips on ambient untracked noise from
# sibling sessions (the company-os G-branch-2 incident). For
# manifest_version >= 1.11.0 manifests with non-empty
# sibling_deliverable_ids, an unscoped porcelain+empty branch gate is
# rejected; the fix is scripts/clean-tree-scoped.sh driven by
# scope.cleanliness. A declared scope.cleanliness block that no
# branch-category gate consumes is rejected as dead declarative weight
# (linkage-rule precedent: cross_provider_adversarial_passes).
#
# Usage:
#   bash scripts/verify-cleanliness-scope.sh [--manifest <path>]...
#
# With no --manifest, the bundled example manifests are checked.
#
# Exit codes:
#   0 — no violations (legacy unscoped shapes get an informational note)
#   1 — at least one violation
#   2 — python3/pyyaml missing
#   64 — usage error

set -euo pipefail

here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
bundle="$(cd "$here/.." && pwd)"

usage() {
  cat <<'USAGE'
usage: bash scripts/verify-cleanliness-scope.sh [--manifest <path>]...

Validates clean-tree branch gates against scope.cleanliness. With no
--manifest, bundled examples are checked.
USAGE
}

manifests=()
while [[ $# -gt 0 ]]; do
  case "$1" in
    --manifest)
      shift
      [[ -n "${1:-}" ]] || { echo "verify-cleanliness-scope: missing path after --manifest" >&2; exit 64; }
      [[ -r "$1" ]] || { echo "verify-cleanliness-scope: cannot read manifest: $1" >&2; exit 64; }
      manifests+=("$1")
      ;;
    -h|--help)
      usage
      exit 0
      ;;
    *)
      usage >&2
      exit 64
      ;;
  esac
  shift || true
done

if [[ ${#manifests[@]} -eq 0 ]]; then
  manifests=(
    "$bundle/manifest/example-manifest.yaml"
    "$bundle/manifest/example-user-facing-manifest.yaml"
  )
fi

if ! command -v python3 >/dev/null 2>&1; then
  echo "verify-cleanliness-scope: SKIP (python3 missing)" >&2
  exit 2
fi
if ! python3 -c "import yaml" >/dev/null 2>&1; then
  echo "verify-cleanliness-scope: SKIP (python3 pyyaml missing)" >&2
  exit 2
fi

python3 - "${manifests[@]}" <<'PY'
import re
import sys

import yaml

failures = []
checked = 0


def semver_tuple(raw):
    # 1.9.2 < 1.11.0 — string compare is WRONG; parse as int tuples.
    if not isinstance(raw, str):
        return (0, 0, 0)
    match = re.match(r"^(\d+)\.(\d+)(?:\.(\d+))?", raw.strip())
    if not match:
        return (0, 0, 0)
    return (int(match.group(1)), int(match.group(2)), int(match.group(3) or 0))


def is_unscoped_porcelain(command, expect):
    if expect != "empty":
        return False
    if "git status --porcelain" not in command:
        return False
    return " -- " not in command


for path in sys.argv[1:]:
    try:
        with open(path) as f:
            manifest = yaml.safe_load(f) or {}
    except (OSError, yaml.YAMLError) as exc:
        failures.append(f"{path}: cannot read manifest: {exc}")
        continue

    checked += 1
    version = semver_tuple(manifest.get("manifest_version"))
    enforced = version >= (1, 11, 0)
    siblings = manifest.get("sibling_deliverable_ids") or []
    cleanliness = (manifest.get("scope") or {}).get("cleanliness")
    gates = manifest.get("gate_prerequisites") or []

    branch_gates = [
        g for g in gates if isinstance(g, dict) and g.get("category") == "branch"
    ]

    for gate in branch_gates:
        gate_id = gate.get("id", "<no-id>")
        verification = gate.get("verification") or {}
        command = str(verification.get("command") or "")
        expect = str(verification.get("expect") or "")
        if not is_unscoped_porcelain(command, expect):
            continue
        if enforced and siblings:
            failures.append(
                f"{path}: gate {gate_id}: unscoped 'git status --porcelain' clean-tree gate "
                f"in a multi-session repo (sibling_deliverable_ids non-empty); "
                f"use scripts/clean-tree-scoped.sh --manifest {path} (scope.cleanliness)"
            )
        else:
            reason = (
                "legacy manifest, not enforced"
                if not enforced
                else "no sibling deliverables declared, not enforced"
            )
            print(
                f"verify-cleanliness-scope: note: {path}: gate {gate_id} uses an "
                f"unscoped 'git status --porcelain' clean-tree gate ({reason})"
            )

    if cleanliness is not None:
        consumed = any(
            "clean-tree-scoped.sh"
            in str(((g.get("verification") or {}).get("command")) or "")
            for g in branch_gates
        )
        if not consumed:
            failures.append(
                f"{path}: scope.cleanliness is declared but no branch-category gate "
                f"command references clean-tree-scoped.sh (dead declarative weight; "
                f"linkage-rule precedent: cross_provider_adversarial_passes)"
            )

if failures:
    for failure in failures:
        print(f"verify-cleanliness-scope: FAILED — {failure}", file=sys.stderr)
    sys.exit(1)

print(f"verify-cleanliness-scope: OK ({checked} manifest(s) checked)")
PY
