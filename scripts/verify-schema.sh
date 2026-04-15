#!/usr/bin/env bash
# verify-schema.sh — validate manifest/example-manifest.yaml against
# manifest/deliverable-manifest.schema.yaml.
#
# Dependency: `check-jsonschema` (https://check-jsonschema.readthedocs.io/).
# Install:    pip install check-jsonschema   (or: pipx install check-jsonschema)
#
# Exits 0 on success, non-zero on schema failure or missing dependency.

set -euo pipefail

here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
bundle="$(cd "$here/.." && pwd)"

schema="$bundle/manifest/deliverable-manifest.schema.yaml"
manifest="$bundle/manifest/example-manifest.yaml"

if ! command -v check-jsonschema >/dev/null 2>&1; then
  echo "verify-schema: check-jsonschema is not installed." >&2
  echo "install:  pip install check-jsonschema   (or pipx install check-jsonschema)" >&2
  exit 2
fi

echo "verify-schema: validating $manifest against $schema"
check-jsonschema --schemafile "$schema" "$manifest"
echo "verify-schema: OK"
