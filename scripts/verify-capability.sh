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
#   5b. T7′ / RP-2 unknown-family conformance (Board-D D.4 regression): the
#      adapter is run against an ACCEPTED catalog row whose family is OUTSIDE
#      the frozen W0-L3 family enum (codex's `neuralwatt/...mistral-7b`,
#      family `mistral`). This leg does NOT rely on --mode fixture's built-in
#      catalog (which only contains schema-accepted families); it drives the
#      hostile catalog through --api-catalog-json/--opencode-catalog and
#      asserts (a) EVERY emitted capability_records[] route_key.family is in
#      the frozen enum, (b) every emitted record validates against the schema,
#      and (c) the unknown-family row is EXCLUDED from capability_records[]
#      (never emitted non-conformant) while remaining in the advisory
#      availability[] view. Fail-closed: a single out-of-enum emitted record
#      fails this leg.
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

# (5b) T7′ / RP-2 unknown-family conformance regression (Board-D D.4).
#      Drive the adapter against an ACCEPTED catalog row whose family is OUTSIDE
#      the frozen W0-L3 enum (codex's `neuralwatt/...mistral-7b`, family
#      `mistral`) via --api-catalog-json/--opencode-catalog (NOT --mode fixture,
#      whose built-in catalog only holds schema-accepted families). Assert no
#      out-of-enum record is ever emitted: the unknown-family row is excluded
#      from capability_records[] while remaining in the advisory availability[]
#      view. Fail-closed.
echo "verify-capability: running T7′/RP-2 unknown-family conformance regression (codex repro)"
unknown_tmp="$(mktemp -d "${TMPDIR:-/tmp}/verify-capability-unknown-family.XXXXXX")"
trap 'rm -rf "$unknown_tmp"' EXIT

unknown_records_json="$unknown_tmp/capability-records.json"
python3 "$bundle/scripts/model-capability-assess.py" \
  --mode inventory \
  --repo-root "$unknown_tmp/out" \
  --framework-root "$bundle" \
  --report-root "reports" \
  --raw-root "raw" \
  --api-catalog-json "$bundle/examples/v2-wave1-rp2-unknown-family-api-catalog.json" \
  --opencode-catalog "$bundle/examples/v2-wave1-rp2-unknown-family-opencode-catalog.txt" \
  --emit-capability-records "$unknown_records_json" >/dev/null

SCHEMA="$schema" RECORDS="$unknown_records_json" OUT="$unknown_tmp/out" python3 - <<'PY'
import glob
import json
import os
import subprocess
import sys
import tempfile

schema = os.environ["SCHEMA"]
records = json.load(open(os.environ["RECORDS"], encoding="utf-8"))
out = os.environ["OUT"]

# The frozen W0-L3 family enum (manifest/capability-record.schema.yaml).
FROZEN_FAMILY_ENUM = {"claude", "gemini", "codex", "gpt", "qwen", "glm", "kimi"}
UNKNOWN_FAMILY = "mistral"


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

# (a) NO emitted capability_records[] record carries an out-of-enum family, and
#     each emitted record validates against the frozen schema (fail-closed: this
#     is the leg codex's repro previously slipped past).
for i, rec in enumerate(records):
    fam = rec.get("route_key", {}).get("family")
    if fam not in FROZEN_FAMILY_ENUM:
        print(f"  FAIL emitted W0-L3 record [{i}] has out-of-enum family {fam!r}")
        failures.append(f"emitted-out-of-enum-family:{fam}")
    proc = validate(rec)
    if proc.returncode == 0:
        print(f"  PASS emitted W0-L3 record [{i}] family {fam!r} conforms to schema")
    else:
        print(f"  FAIL emitted W0-L3 record [{i}] family {fam!r} REJECTED: {proc.stdout}{proc.stderr}")
        failures.append(f"emitted-record-rejected:{fam}")

# (b) The unknown-family row is EXCLUDED from capability_records[] (never emitted
#     non-conformant).
if any(r.get("route_key", {}).get("family") == UNKNOWN_FAMILY for r in records):
    print(f"  FAIL unknown-family row ({UNKNOWN_FAMILY}) leaked into capability_records[]")
    failures.append("unknown-family-in-records")
else:
    print(f"  PASS unknown-family row ({UNKNOWN_FAMILY}) excluded from capability_records[]")

# (c) The unknown-family row is NOT lost — it remains in the advisory
#     availability[] view of the full report (the flat view carries no frozen
#     family enum). This proves "skip from records, keep in advisory".
report_files = glob.glob(os.path.join(out, "reports", "*.json"))
if not report_files:
    print(f"  FAIL could not locate the harness report under {out}/reports")
    failures.append("report-missing")
else:
    report = json.load(open(report_files[0], encoding="utf-8"))
    avail_families = [a.get("route_key", {}).get("family") for a in report.get("availability", [])]
    if UNKNOWN_FAMILY in avail_families:
        print(f"  PASS unknown-family row ({UNKNOWN_FAMILY}) retained in advisory availability[]")
    else:
        print(f"  FAIL unknown-family row ({UNKNOWN_FAMILY}) dropped from advisory availability[]: {avail_families}")
        failures.append("unknown-family-dropped-from-advisory")
    # capability_records[] in the report must equal the emitted set (here: empty).
    if report.get("capability_records"):
        rep_fams = [r.get("route_key", {}).get("family") for r in report["capability_records"]]
        if any(f not in FROZEN_FAMILY_ENUM for f in rep_fams):
            print(f"  FAIL report capability_records[] carries out-of-enum family: {rep_fams}")
            failures.append("report-records-out-of-enum")

if failures:
    print("verify-capability: FAILED — unknown-family conformance regression broken:", file=sys.stderr)
    for f in failures:
        print(f"  - {f}", file=sys.stderr)
    sys.exit(1)
print("verify-capability: OK (unknown-family row excluded from W0-L3 records; advisory view retained)")
PY

rm -rf "$unknown_tmp"
trap - EXIT

# (6) + (7) Re-assert SC-2 and SC-9 on the LIVE harness W0-L3 adapter output
#     (not just the schema file / trust-engine signature). Board D re-asserts
#     both walls against what the harness actually emits.
echo "verify-capability: running RP-2 SC-2 live-harness maximal-self-asserted-router fixture"
python3 "$bundle/examples/v2-wave1-rp2-cap-maximal-self-asserted-router-fixture.py"

echo "verify-capability: running RP-2 SC-9 live-harness identity-lookup fixture"
python3 "$bundle/examples/v2-wave1-rp2-identity-lookup-fixture.py"

# (8) V2-RP-2 (Wave 2): the durable capability-cache write-path + read-back
#     fixtures. Each fails CLOSED. These exercise scripts/_lib/capability_cache.py
#     (SC-2 durable firewall, SC-9 typed-tuple read-back, no-secrets write gate,
#     Q10 read-time invalidation) plus the EH-4 run-state gate-edge regression
#     pins (run_state_store imported READ-ONLY; NOT modified). They need only
#     python3 (already required above); check-jsonschema is not used here.
echo "verify-capability: running V2-RP-2 SC-2 durable cache-no-promote fixture"
python3 "$bundle/examples/v2-wave2-rp2-cache-no-promote-fixture.py"

echo "verify-capability: running V2-RP-2 SC-9 durable cache identity-lookup fixture"
python3 "$bundle/examples/v2-wave2-rp2-cache-identity-lookup-fixture.py"

echo "verify-capability: running V2-RP-2 cache no-secrets write-gate fixture"
python3 "$bundle/examples/v2-wave2-rp2-cache-no-secrets-fixture.py"

echo "verify-capability: running V2-RP-2 Q10 cache expiry/invalidation fixture"
python3 "$bundle/examples/v2-wave2-rp2-cache-expiry-fixture.py"

echo "verify-capability: running V2-RP-2 EH-4 run-state gate-edges regression fixture"
python3 "$bundle/examples/v2-wave2-rp2-eh4-run-state-gate-edges-fixture.py"

echo "verify-capability: running V2-RP-2 W0-L3 closed-shape gate fixture (RP2-B1-CX-01)"
python3 "$bundle/examples/v2-wave2-rp2-cache-w0l3-shape-fixture.py"

echo "verify-capability: OK"
