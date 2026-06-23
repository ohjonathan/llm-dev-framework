#!/usr/bin/env bash
# verify-capability.sh — v2 Wave 0 Board D capability-firewall verifier.
#
# Validates the capability-record schema and runs the two firewall
# fixtures. The capability record is NOT evidence and NOT a strict-P3
# promotion surface; this check asserts that wall STRUCTURALLY:
#
#   1. manifest/capability-record.schema.yaml parses as draft-07 JSON
#      Schema (--check-metaschema).
#   2. The schema declares NO `evidence_trust_tier` property anywhere AND
#      sets `additionalProperties: false` at every object level (so no
#      evidence_trust_tier / receipt FK can ever validate).
#   3. examples/v2-wave0-capability-no-promote-fixture.py passes (SC-2:
#      a maximal capability record on a self-asserted-router route still
#      resolves NON-strict).
#   4. examples/v2-wave0-identity-lookup-fixture.py passes (SC-9: identity
#      is looked-up from the registry, never parsed from the id string).
#
# Dependency: `check-jsonschema` (https://check-jsonschema.readthedocs.io/).
# Install:    pip install check-jsonschema   (or pipx install check-jsonschema)
#
# Exit convention: 0 on success; 2 when a required dependency is absent
# (skip, not fail — mirrors the verify-all.sh exit-2 contract); non-zero
# otherwise (fail-closed: the wall is broken).

set -euo pipefail

here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
bundle="$(cd "$here/.." && pwd)"
schema="$bundle/manifest/capability-record.schema.yaml"

if [[ ! -r "$schema" ]]; then
  echo "verify-capability: FAILED — schema is not readable: $schema" >&2
  exit 1
fi

if ! command -v python3 >/dev/null 2>&1; then
  echo "verify-capability: SKIP — python3 is required for fixtures." >&2
  exit 2
fi

if ! command -v check-jsonschema >/dev/null 2>&1; then
  echo "verify-capability: SKIP — check-jsonschema is not installed." >&2
  echo "install: pip install check-jsonschema (or pipx install check-jsonschema)" >&2
  exit 2
fi

# (1) Schema parses as draft-07.
echo "verify-capability: checking $schema is a valid draft-07 schema"
check-jsonschema --check-metaschema "$schema"

# (2) Structural wall: NO evidence_trust_tier property + additionalProperties:false
#     at every object level. Asserted directly over the parsed schema doc.
echo "verify-capability: asserting no evidence_trust_tier + additionalProperties:false everywhere"
python3 - "$schema" <<'PY'
import sys
import yaml

schema_path = sys.argv[1]
text = open(schema_path, encoding="utf-8").read()
doc = yaml.safe_load(text)

problems = []

# `evidence_trust_tier` must not appear as a declared property key anywhere.
def walk_props(node, path):
    if isinstance(node, dict):
        props = node.get("properties")
        if isinstance(props, dict) and "evidence_trust_tier" in props:
            problems.append(f"evidence_trust_tier declared at {path}.properties")
        for k, v in node.items():
            walk_props(v, f"{path}.{k}")
    elif isinstance(node, list):
        for i, v in enumerate(node):
            walk_props(v, f"{path}[{i}]")

# Every object-typed schema node must set additionalProperties:false.
def walk_closed(node, path):
    if isinstance(node, dict):
        if node.get("type") == "object" or "properties" in node:
            if node.get("additionalProperties") is not False:
                problems.append(f"object at {path} is not additionalProperties:false")
        for k, v in node.items():
            walk_closed(v, f"{path}.{k}")
    elif isinstance(node, list):
        for i, v in enumerate(node):
            walk_closed(v, f"{path}[{i}]")

walk_props(doc, "$")
walk_closed(doc, "$")

if problems:
    print("verify-capability: FAILED — capability firewall is broken:", file=sys.stderr)
    for p in problems:
        print(f"  - {p}", file=sys.stderr)
    sys.exit(1)
print("verify-capability: OK (no evidence_trust_tier; additionalProperties:false everywhere)")
PY

# (3) + (4) Run the two firewall fixtures (each fail-closed).
echo "verify-capability: running SC-2 capability-no-promote fixture"
python3 "$bundle/examples/v2-wave0-capability-no-promote-fixture.py"

echo "verify-capability: running SC-9 identity-lookup fixture"
python3 "$bundle/examples/v2-wave0-identity-lookup-fixture.py"

echo "verify-capability: OK"
