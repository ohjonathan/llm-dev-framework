#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
FIXTURE_DIR="$ROOT/examples/v1_8-fallback-fixtures"
TMP_ROOT="${TMPDIR:-/tmp}/llm-dev-record-fallback-fixtures.$$"
FAILED_RESULT="examples/v1_8-fallback-fixtures/failed-dispatches/codex-B1-dispatch-result.yaml"
DISPATCH_ID="v18-generator-created-fallback-B-1-codex-adversarial-fallback"

cleanup() {
  rm -rf "$TMP_ROOT"
}
trap cleanup EXIT

copy_fixture_tree() {
  rm -rf "$TMP_ROOT/examples/v1_8-fallback-fixtures" "$TMP_ROOT/scripts"
  mkdir -p "$TMP_ROOT/examples"
  cp -R "$FIXTURE_DIR" "$TMP_ROOT/examples/v1_8-fallback-fixtures"
  rm -rf "$TMP_ROOT/examples/v1_8-fallback-fixtures/generated"
  mkdir -p "$TMP_ROOT/scripts"
  cp "$ROOT/scripts/llm-dev" "$TMP_ROOT/scripts/llm-dev"
  chmod +x "$TMP_ROOT/scripts/llm-dev"
}

run_positive() {
  copy_fixture_tree
  (
    cd "$TMP_ROOT"
    scripts/llm-dev record-fallback-receipt \
      --manifest examples/v1_8-fallback-fixtures/manifest-v18-generator-created-fallback.yaml \
      --inventory examples/v1_8-fallback-fixtures/generated/receipts-v18-generator-created-fallback.yaml \
      --phase B.1 \
      --role adversarial \
      --family codex \
      --from-failed-dispatch "$FAILED_RESULT" \
      --dispatch-id "$DISPATCH_ID"
    bash "$ROOT/scripts/verify-lifecycle.sh" \
      examples/v1_8-fallback-fixtures/manifest-v18-generator-created-fallback.yaml \
      --mode provider-limited-fallback
  )
}

missing_blockage() {
  copy_fixture_tree
  (
    cd "$TMP_ROOT"
    if scripts/llm-dev record-fallback-receipt \
      --manifest examples/v1_8-fallback-fixtures/manifest-v18-generator-created-fallback.yaml \
      --inventory examples/v1_8-fallback-fixtures/generated/missing-blockage.yaml \
      --phase B.1 \
      --role adversarial \
      --family gemini \
      --from-failed-dispatch "$FAILED_RESULT" \
      --dispatch-id "$DISPATCH_ID"; then
      echo "missing-blockage unexpectedly succeeded" >&2
      exit 1
    fi
  )
}

strict_request() {
  copy_fixture_tree
  (
    cd "$TMP_ROOT"
    if scripts/llm-dev record-fallback-receipt \
      --manifest examples/v1_8-fallback-fixtures/manifest-v18-generator-created-fallback.yaml \
      --inventory examples/v1_8-fallback-fixtures/generated/strict-request.yaml \
      --phase B.1 \
      --role adversarial \
      --family codex \
      --from-failed-dispatch "$FAILED_RESULT" \
      --dispatch-id "$DISPATCH_ID" \
      --strict-p3-candidate; then
      echo "strict-request unexpectedly succeeded" >&2
      exit 1
    fi
  )
}

tampered_evidence() {
  copy_fixture_tree
  (
    cd "$TMP_ROOT"
    python3 - <<'PY'
from pathlib import Path
p = Path("examples/v1_8-fallback-fixtures/manifest-v18-generator-created-fallback.yaml")
text = p.read_text()
text = text.replace(
    "83386dbfac5eab3a14484c954d780a132cb02e69ada1bc3ed590002533f6ba6e",
    "0" * 64,
)
p.write_text(text)
PY
    if scripts/llm-dev record-fallback-receipt \
      --manifest examples/v1_8-fallback-fixtures/manifest-v18-generator-created-fallback.yaml \
      --inventory examples/v1_8-fallback-fixtures/generated/tampered-evidence.yaml \
      --phase B.1 \
      --role adversarial \
      --family codex \
      --from-failed-dispatch "$FAILED_RESULT" \
      --dispatch-id "$DISPATCH_ID"; then
      echo "tampered-evidence unexpectedly succeeded" >&2
      exit 1
    fi
  )
}

mutated_generated_receipt() {
  copy_fixture_tree
  (
    cd "$TMP_ROOT"
    scripts/llm-dev record-fallback-receipt \
      --manifest examples/v1_8-fallback-fixtures/manifest-v18-generator-created-fallback.yaml \
      --inventory examples/v1_8-fallback-fixtures/generated/receipts-v18-generator-created-fallback.yaml \
      --phase B.1 \
      --role adversarial \
      --family codex \
      --from-failed-dispatch "$FAILED_RESULT" \
      --dispatch-id "$DISPATCH_ID"
    python3 - <<'PY'
from pathlib import Path
import yaml

p = Path("examples/v1_8-fallback-fixtures/generated/receipts-v18-generator-created-fallback.yaml")
doc = yaml.safe_load(p.read_text())
doc["receipts"][0]["fallback_disclosure"]["blocked_evidence_sha256"] = "a" * 64
p.write_text(yaml.safe_dump(doc, sort_keys=False))
PY
    if bash "$ROOT/scripts/verify-lifecycle.sh" \
      examples/v1_8-fallback-fixtures/manifest-v18-generator-created-fallback.yaml \
      --mode provider-limited-fallback; then
      echo "mutated-generated-receipt unexpectedly verified" >&2
      exit 1
    fi
  )
}

completed_dispatch_refused() {
  copy_fixture_tree
  (
    cd "$TMP_ROOT"
    python3 - <<'PY'
from pathlib import Path
p = Path("examples/v1_8-fallback-fixtures/failed-dispatches/codex-B1-dispatch-result.yaml")
text = p.read_text()
text = text.replace("status: failed", "status: completed")
text = text.replace("exit_code: 1", "exit_code: 0")
p.write_text(text)
PY
    if scripts/llm-dev record-fallback-receipt \
      --manifest examples/v1_8-fallback-fixtures/manifest-v18-generator-created-fallback.yaml \
      --inventory examples/v1_8-fallback-fixtures/generated/completed-dispatch.yaml \
      --phase B.1 \
      --role adversarial \
      --family codex \
      --from-failed-dispatch "$FAILED_RESULT" \
      --dispatch-id "$DISPATCH_ID"; then
      echo "completed-dispatch unexpectedly succeeded" >&2
      exit 1
    fi
  )
}

exit_zero_failed_status_refused() {
  copy_fixture_tree
  (
    cd "$TMP_ROOT"
    python3 - <<'PY'
from pathlib import Path
p = Path("examples/v1_8-fallback-fixtures/failed-dispatches/codex-B1-dispatch-result.yaml")
text = p.read_text()
text = text.replace("exit_code: 1", "exit_code: 0")
p.write_text(text)
PY
    if scripts/llm-dev record-fallback-receipt \
      --manifest examples/v1_8-fallback-fixtures/manifest-v18-generator-created-fallback.yaml \
      --inventory examples/v1_8-fallback-fixtures/generated/exit-zero-failed-status.yaml \
      --phase B.1 \
      --role adversarial \
      --family codex \
      --from-failed-dispatch "$FAILED_RESULT" \
      --dispatch-id "$DISPATCH_ID"; then
      echo "exit-zero-failed-status unexpectedly succeeded" >&2
      exit 1
    fi
  )
}

nonfailed_status_refused() {
  copy_fixture_tree
  (
    cd "$TMP_ROOT"
    python3 - <<'PY'
from pathlib import Path
p = Path("examples/v1_8-fallback-fixtures/failed-dispatches/codex-B1-dispatch-result.yaml")
text = p.read_text()
text = text.replace("status: failed", "status: succeeded")
p.write_text(text)
PY
    if scripts/llm-dev record-fallback-receipt \
      --manifest examples/v1_8-fallback-fixtures/manifest-v18-generator-created-fallback.yaml \
      --inventory examples/v1_8-fallback-fixtures/generated/nonfailed-status.yaml \
      --phase B.1 \
      --role adversarial \
      --family codex \
      --from-failed-dispatch "$FAILED_RESULT" \
      --dispatch-id "$DISPATCH_ID"; then
      echo "nonfailed-status unexpectedly succeeded" >&2
      exit 1
    fi
  )
}

provider_scoped_without_affected() {
  copy_fixture_tree
  (
    cd "$TMP_ROOT"
    python3 - <<'PY'
from pathlib import Path
import yaml

p = Path("examples/v1_8-fallback-fixtures/manifest-v18-generator-created-fallback.yaml")
doc = yaml.safe_load(p.read_text())
entry = dict(doc.pop("harness_blocked_families")[0])
entry.pop("family", None)
entry.pop("affected_role", None)
doc["harness_blocked_providers"] = [entry]
p.write_text(yaml.safe_dump(doc, sort_keys=False))
PY
    scripts/llm-dev record-fallback-receipt \
      --manifest examples/v1_8-fallback-fixtures/manifest-v18-generator-created-fallback.yaml \
      --inventory examples/v1_8-fallback-fixtures/generated/receipts-v18-generator-created-fallback.yaml \
      --phase B.1 \
      --role adversarial \
      --family codex \
      --from-failed-dispatch "$FAILED_RESULT" \
      --dispatch-id "$DISPATCH_ID"
    bash "$ROOT/scripts/verify-lifecycle.sh" \
      examples/v1_8-fallback-fixtures/manifest-v18-generator-created-fallback.yaml \
      --mode provider-limited-fallback
  )
}

inventory_mismatch_no_artifacts() {
  copy_fixture_tree
  (
    cd "$TMP_ROOT"
    mkdir -p examples/v1_8-fallback-fixtures/generated
    python3 - <<'PY'
from pathlib import Path
import yaml

p = Path("examples/v1_8-fallback-fixtures/generated/wrong-deliverable.yaml")
p.write_text(yaml.safe_dump({
    "schema_version": 2,
    "deliverable_id": "wrong-deliverable",
    "receipts": [],
}, sort_keys=False))
PY
    if scripts/llm-dev record-fallback-receipt \
      --manifest examples/v1_8-fallback-fixtures/manifest-v18-generator-created-fallback.yaml \
      --inventory examples/v1_8-fallback-fixtures/generated/wrong-deliverable.yaml \
      --phase B.1 \
      --role adversarial \
      --family codex \
      --from-failed-dispatch "$FAILED_RESULT" \
      --dispatch-id "$DISPATCH_ID"; then
      echo "inventory-mismatch unexpectedly succeeded" >&2
      exit 1
    fi
    if [[ -d examples/v1_8-fallback-fixtures/generated/fallback-receipts ]]; then
      echo "inventory-mismatch left generated fallback artifacts" >&2
      exit 1
    fi
  )
}

case "${1:-all}" in
  positive) run_positive ;;
  missing-blockage) missing_blockage ;;
  strict-request) strict_request ;;
  tampered-evidence) tampered_evidence ;;
  mutated-generated-receipt) mutated_generated_receipt ;;
  completed-dispatch) completed_dispatch_refused ;;
  exit-zero-failed-status) exit_zero_failed_status_refused ;;
  nonfailed-status) nonfailed_status_refused ;;
  provider-scoped-no-affected) provider_scoped_without_affected ;;
  inventory-mismatch-no-artifacts) inventory_mismatch_no_artifacts ;;
  all)
    run_positive
    missing_blockage
    strict_request
    tampered_evidence
    mutated_generated_receipt
    completed_dispatch_refused
    exit_zero_failed_status_refused
    nonfailed_status_refused
    provider_scoped_without_affected
    inventory_mismatch_no_artifacts
    ;;
  *)
    echo "usage: $0 [positive|missing-blockage|strict-request|tampered-evidence|mutated-generated-receipt|completed-dispatch|exit-zero-failed-status|nonfailed-status|provider-scoped-no-affected|inventory-mismatch-no-artifacts|all]" >&2
    exit 2
    ;;
esac
