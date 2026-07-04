#!/usr/bin/env bash
# verify-run-state.sh — v2 Wave 0 Board A run-state + receipt-binding verifier.
#
# Self-contained, runnable from the repo root. It asserts the W0 run-state
# core contract and its receipt-binding wall WITHOUT modifying any engine:
#   1. manifest/run-state.schema.yaml parses as a valid draft-07 schema.
#   2. manifest/run-state.ddl.sql loads in `sqlite3 :memory:` (the structural
#      FK-spine / append-only / write-once constraints are well-formed).
#   3. The two Board-A python fixtures pass on current code:
#        - examples/v2-wave0-no-restamp-tamper-fixture.py
#        - examples/v2-wave0-run-state-redaction-fixture.py
#   4. The SC-7 grandfathered receipt fixture validates UNCHANGED against the
#      W0-edited lifecycle-receipt-inventory schema.
#
# Exit convention (house style):
#   0  = all checks passed
#   2  = SKIP — a required OPTIONAL dependency is missing (sqlite3 absent)
#   !0 = FAIL
#
# Hard dependencies (FAIL, not SKIP, if absent): check-jsonschema, python3.
# Silent-skip on those was removed framework-wide: an absent validator looks
# identical to a passing one.

set -euo pipefail

here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
bundle="$(cd "$here/.." && pwd)"

run_state_schema="$bundle/manifest/run-state.schema.yaml"
run_state_ddl="$bundle/manifest/run-state.ddl.sql"
run_state_triggers="$bundle/manifest/run-state.triggers.sql"
run_state_store="$bundle/scripts/_lib/run_state_store.py"
receipt_schema="$bundle/manifest/lifecycle-receipt-inventory.schema.yaml"
grandfathered_receipt="$bundle/examples/lifecycle-receipt-fixtures/receipts-schema-grandfathered-pre-l4.yaml"
tamper_fixture="$bundle/examples/v2-wave0-no-restamp-tamper-fixture.py"
redaction_fixture="$bundle/examples/v2-wave0-run-state-redaction-fixture.py"
c1_store_fixture="$bundle/examples/v2-wave1-c1-run-state-store-fixture.py"
# V2-C3 (Wave 3) recovery/retrieval/posture fixtures (S1 §4.1–§4.5, §6; W0-L5 #93).
c3_posture_fixture="$bundle/examples/v2-wave3-c3-recovery-posture-fixture.py"
c3_negative_fixture="$bundle/examples/v2-wave3-c3-recovery-negative-fixtures.py"
c3_retrieval_fixture="$bundle/examples/v2-wave3-c3-retrieval-cancel-versionlock-fixture.py"

skip_exit=2

# ---- Hard deps -----------------------------------------------------------
if ! command -v check-jsonschema >/dev/null 2>&1; then
  echo "verify-run-state: FAILED — check-jsonschema is not installed." >&2
  echo "install:  pip install check-jsonschema   (or pipx install check-jsonschema)" >&2
  exit 1
fi
if ! command -v python3 >/dev/null 2>&1; then
  echo "verify-run-state: FAILED — python3 is required to run the Board-A fixtures." >&2
  exit 1
fi

for f in "$run_state_schema" "$run_state_ddl" "$run_state_triggers" \
         "$run_state_store" "$receipt_schema" "$grandfathered_receipt" \
         "$tamper_fixture" "$redaction_fixture" "$c1_store_fixture" \
         "$c3_posture_fixture" "$c3_negative_fixture" "$c3_retrieval_fixture"; do
  if [[ ! -r "$f" ]]; then
    echo "verify-run-state: FAILED — required artifact missing: $f" >&2
    exit 1
  fi
done

# ---- 1. run-state schema is a valid draft-07 schema ----------------------
echo "verify-run-state: checking $run_state_schema is a valid draft-07 schema"
check-jsonschema --check-metaschema "$run_state_schema"
echo "verify-run-state: OK (run-state schema is a valid draft-07 metaschema)"

# ---- 2. run-state DDL loads in sqlite3 :memory: (SKIP if sqlite3 absent) --
if command -v sqlite3 >/dev/null 2>&1; then
  echo "verify-run-state: loading $run_state_ddl into sqlite3 :memory:"
  ddl_out="$(mktemp "${TMPDIR:-/tmp}/verify-run-state-ddl.XXXXXX")"
  trap 'rm -f "$ddl_out"' EXIT
  if sqlite3 ":memory:" ".read $run_state_ddl" ".read $run_state_triggers" >"$ddl_out" 2>&1; then
    echo "verify-run-state: OK (run-state DDL + Wave-1 triggers load clean in sqlite3 :memory:)"
  else
    echo "verify-run-state: FAILED — run-state DDL/triggers did not load in sqlite3 :memory:" >&2
    sed 's/^/  /' "$ddl_out" >&2
    exit 1
  fi
  rm -f "$ddl_out"
  trap - EXIT
else
  echo "verify-run-state: SKIP — sqlite3 not present; cannot exercise run-state DDL load." >&2
  echo "verify-run-state: (install sqlite3 to enable the DDL structural-load check)" >&2
  exit "$skip_exit"
fi

# ---- 3. Board-A python fixtures pass on current code ---------------------
echo "verify-run-state: running $tamper_fixture"
python3 "$tamper_fixture"
echo "verify-run-state: OK (no-restamp tamper fixture passed)"

echo "verify-run-state: running $redaction_fixture"
python3 "$redaction_fixture"
echo "verify-run-state: OK (run-state redaction fixture passed)"

# ---- 4. SC-7 grandfathered receipt validates unchanged -------------------
echo "verify-run-state: validating SC-7 grandfathered receipt $grandfathered_receipt"
check-jsonschema --schemafile "$receipt_schema" "$grandfathered_receipt"
echo "verify-run-state: OK (grandfathered pre-L4 receipt validates unchanged)"

# ---- 5. Wave-1 C1 runtime enforcement gates (3 gates + SC-6/SC-7) --------
# Proves the three runtime gates the frozen DDL defers to Wave 1 are ENFORCED:
#   G1 route_resolution immutability triggers + §4.1 content-address check;
#   G2 run_event_log append-only triggers + CAS sequence + event-type matrix;
#   G3 JSON-text-blob scan (embedded tier/strict-P3 key + secret scan).
echo "verify-run-state: running $c1_store_fixture (Wave-1 C1 enforcement gates)"
python3 "$c1_store_fixture"
echo "verify-run-state: OK (C1 runtime enforcement gates fail-closed)"

# ---- 6. SC-6: read-only shadow emitter — no FSM/scheduler/executor/wire ---
# The C1 engine tree must carry NO runtime FSM/scheduler/executor/async import
# and NO committed wire protocol. Grep the engine + fixture import surface.
echo "verify-run-state: SC-6 grep — C1 tree has no FSM/scheduler/executor runtime import"
if grep -rnE '^[[:space:]]*(import|from)[[:space:]]+(fsm|scheduler|executor|asyncio|threading|concurrent|multiprocessing)([[:space:]]|\.|$)' \
     "$run_state_store" "$c1_store_fixture"; then
  echo "verify-run-state: FAILED — SC-6 breached: C1 tree imports a runtime FSM/scheduler/executor." >&2
  exit 1
fi
echo "verify-run-state: OK (SC-6 — C1 engine is schema/projection only, read-only shadow)"

# ---- 7. V2-C3 (Wave 3) recovery / retrieval / posture (S1 §4.1–§4.5, §6) --
# Proves the C3 read-only recovery layer built on the frozen C1 store:
#   §4.1 recovery classifier (four states) + determinism + read-only;
#   §4.3 verify-all posture PASS / REPORTED-PARTIAL (no-silent-green) / FAIL;
#   §4.5 (#89) cross-run in-flight registry partition;
#   §6 the six mandatory negative fixtures (all fail-closed);
#   §4.4 retrieval walk + §4.2 forced-cancel + W0-L5 #93 version-lock check.
echo "verify-run-state: running $c3_posture_fixture (C3 classifier + posture)"
python3 "$c3_posture_fixture"
echo "verify-run-state: OK (C3 recovery classifier + verify-all posture)"

echo "verify-run-state: running $c3_negative_fixture (C3 §6 negative fixtures)"
python3 "$c3_negative_fixture"
echo "verify-run-state: OK (C3 six §6 negative fixtures fail-closed)"

echo "verify-run-state: running $c3_retrieval_fixture (C3 retrieval + cancel + #93)"
python3 "$c3_retrieval_fixture"
echo "verify-run-state: OK (C3 retrieval + forced-cancel + version-lock check)"

echo "verify-run-state: OK (all run-state Board-A + Wave-1 C1 + Wave-3 C3 checks passed)"
