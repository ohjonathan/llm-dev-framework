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
#   5. T7′ / RP-2 conformance: the LIVE W0-L3 records emitted by
#      scripts/model-capability-assess.py (--emit-capability-records) each
#      validate against capability-record.schema.yaml, AND a deliberately
#      non-conformant record is REJECTED (fail-closed). The flat
#      recommendations[] output stays a derived view; the W0-L3 records are
#      the canonical conformant shape.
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

# (5) T7′ / RP-2 conformance: the LIVE harness W0-L3 output validates against the
#     frozen schema, and a deliberately non-conformant record is REJECTED. This
#     drives the harness (fixture mode — deterministic, no paid probes) to emit
#     real capability-record-v1 records, then validates each against the schema;
#     finally it mutates a record off-lattice and asserts the schema rejects it.
echo "verify-capability: running T7′/RP-2 live-harness W0-L3 conformance check"
conformance_tmp="$(mktemp -d "${TMPDIR:-/tmp}/verify-capability-conformance.XXXXXX")"
trap 'rm -rf "$conformance_tmp"' EXIT

records_json="$conformance_tmp/capability-records.json"
python3 "$bundle/scripts/model-capability-assess.py" \
  --mode fixture \
  --repo-root "$conformance_tmp" \
  --framework-root "$bundle" \
  --report-root "reports" \
  --raw-root "raw" \
  --emit-capability-records "$records_json" >/dev/null

SCHEMA="$schema" RECORDS="$records_json" python3 - <<'PY'
import json
import os
import subprocess
import sys
import tempfile

schema = os.environ["SCHEMA"]
records = json.load(open(os.environ["RECORDS"], encoding="utf-8"))

if not records:
    print("verify-capability: FAILED — harness emitted no W0-L3 records", file=sys.stderr)
    sys.exit(1)


def validate(instance) -> subprocess.CompletedProcess:
    with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as fh:
        json.dump(instance, fh)
        path = fh.name
    try:
        return subprocess.run(
            ["check-jsonschema", "--schemafile", schema, path],
            capture_output=True,
            text=True,
            check=False,
        )
    finally:
        os.unlink(path)


failures = []

# (a) Every LIVE record validates against the frozen schema.
for i, rec in enumerate(records):
    rk = rec.get("route_key", {})
    label = f"{rk.get('family')}/{rk.get('model_id')}"
    proc = validate(rec)
    if proc.returncode == 0:
        print(f"  PASS live W0-L3 record [{i}] {label} conforms to capability-record.schema.yaml")
    else:
        print(f"  FAIL live W0-L3 record [{i}] {label} REJECTED: {proc.stdout}{proc.stderr}")
        failures.append(f"live-record-rejected:{label}")
    # Hard wall on the live output: no evidence_trust_tier key anywhere.
    if "evidence_trust_tier" in json.dumps(rec):
        print(f"  FAIL live W0-L3 record [{i}] {label} carries evidence_trust_tier")
        failures.append(f"live-record-evidence-tier:{label}")

# (b) A deliberately NON-conformant record (off-lattice composed reach) is REJECTED.
bad_reach = json.loads(json.dumps(records[0]))
bad_reach.setdefault("effective_route_capabilities", {})["composed_filesystem_access"] = "root-write"
proc = validate(bad_reach)
if proc.returncode != 0:
    print("  PASS non-conformant record (off-lattice composed_filesystem_access) is REJECTED")
else:
    print("  FAIL off-lattice composed_filesystem_access was NOT rejected")
    failures.append("non-conformant-reach-accepted")

# (c) A smuggled evidence_trust_tier key is REJECTED by additionalProperties:false.
smuggled = json.loads(json.dumps(records[0]))
smuggled["evidence_trust_tier"] = "first-party-native"
proc = validate(smuggled)
if proc.returncode != 0 and "evidence_trust_tier" in (proc.stdout + proc.stderr):
    print("  PASS smuggled evidence_trust_tier on a live record is REJECTED")
else:
    print(f"  FAIL smuggled evidence_trust_tier was NOT rejected: {proc.stdout}{proc.stderr}")
    failures.append("smuggled-evidence-tier-accepted")

if failures:
    print("verify-capability: FAILED — live W0-L3 conformance broken:", file=sys.stderr)
    for f in failures:
        print(f"  - {f}", file=sys.stderr)
    sys.exit(1)
print("verify-capability: OK (live W0-L3 harness output conforms; non-conformant rejected)")
PY

rm -rf "$conformance_tmp"
trap - EXIT

# (6) + (7) Re-assert SC-2 and SC-9 on the LIVE harness W0-L3 adapter output
#     (not just the schema file / trust-engine signature). Board D re-asserts
#     both walls against what the harness actually emits.
echo "verify-capability: running RP-2 SC-2 live-harness maximal-self-asserted-router fixture"
python3 "$bundle/examples/v2-wave1-rp2-cap-maximal-self-asserted-router-fixture.py"

echo "verify-capability: running RP-2 SC-9 live-harness identity-lookup fixture"
python3 "$bundle/examples/v2-wave1-rp2-identity-lookup-fixture.py"

echo "verify-capability: OK"
