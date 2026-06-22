#!/usr/bin/env bash
# verify-route-profile.sh — validate `.llm-dev/routes.yaml` route profiles.
#
# With no arguments, validates the adopter-owned default profile when it
# exists: <adopter>/.llm-dev/routes.yaml. With one argument, validates that
# explicit file. The check is deterministic and offline: JSON Schema covers
# structure, and the Python checker covers cross-field route-profile
# invariants.

set -euo pipefail

here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
bundle="$(cd "$here/.." && pwd)"
schema="$bundle/manifest/route-profile.schema.yaml"
profile=""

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
else
  if ! command -v python3 >/dev/null 2>&1; then
    echo "verify-route-profile: FAILED — python3 is required to resolve the adopter route profile." >&2
    exit 1
  fi
  profile="$(
    python3 - "$bundle" <<'PY'
import sys
from pathlib import Path

bundle = Path(sys.argv[1])
sys.path.insert(0, str(bundle / "scripts" / "_lib"))
from adopter_root import resolve_adopter_root  # noqa: E402

adopter_root = resolve_adopter_root(Path.cwd())
print(adopter_root / ".llm-dev" / "routes.yaml")
PY
  )"
  if [[ ! -e "$profile" ]]; then
    echo "verify-route-profile: OK (no .llm-dev/routes.yaml present)"
    exit 0
  fi
  if [[ ! -r "$profile" ]]; then
    echo "verify-route-profile: route profile is not readable: $profile" >&2
    exit 64
  fi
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
