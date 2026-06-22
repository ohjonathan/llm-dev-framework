#!/usr/bin/env bash
# verify-route-profile.sh — validate `.llm-dev/routes.yaml` route profiles.
#
# With no arguments, validates the repo-local default profile only when it
# exists. With one argument, validates that explicit file. The check is
# deterministic and offline: JSON Schema covers structure, and the Python
# checker covers cross-field route-profile invariants.

set -euo pipefail

here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
bundle="$(cd "$here/.." && pwd)"
schema="$bundle/manifest/route-profile.schema.yaml"
profile="$bundle/.llm-dev/routes.yaml"

usage() {
  echo "usage: bash scripts/verify-route-profile.sh [route-profile.yaml]" >&2
}

if [[ $# -gt 1 ]]; then
  usage
  exit 64
fi

if [[ $# -eq 1 ]]; then
  profile="$1"
  if [[ ! -r "$profile" ]]; then
    echo "verify-route-profile: route profile is not readable: $profile" >&2
    exit 64
  fi
elif [[ ! -e "$profile" ]]; then
  echo "verify-route-profile: OK (no .llm-dev/routes.yaml present)"
  exit 0
fi

if ! command -v check-jsonschema >/dev/null 2>&1; then
  echo "verify-route-profile: FAILED — check-jsonschema is not installed." >&2
  echo "install: pip install check-jsonschema (or pipx install check-jsonschema)" >&2
  exit 1
fi

echo "verify-route-profile: validating $profile against $schema"
check-jsonschema --schemafile "$schema" "$profile"
python3 "$here/verify-route-profile.py" "$profile"
echo "verify-route-profile: OK"
