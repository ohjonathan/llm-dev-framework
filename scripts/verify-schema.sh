#!/usr/bin/env bash
# verify-schema.sh — validate both example manifests against
# manifest/deliverable-manifest.schema.yaml:
#   1. example-manifest.yaml (v1.0.0 shape; backward-compat guard)
#   2. example-user-facing-manifest.yaml (v1.1 shape; user_facing + pre_a)
#   3. examples/falsification-loop/pass/manifest-v210-clear.yaml
#      (v2.1.0 advisory_falsification shape)
#
# Dependency: `check-jsonschema` (https://check-jsonschema.readthedocs.io/).
# Install:    pip install check-jsonschema   (or: pipx install check-jsonschema)
#
# Exits 0 on success, non-zero on schema failure or missing dependency.

set -euo pipefail

here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
bundle="$(cd "$here/.." && pwd)"

schema="$bundle/manifest/deliverable-manifest.schema.yaml"
receipt_schema="$bundle/manifest/lifecycle-receipt-inventory.schema.yaml"
run_bundle_regressions=1

# v1.2: accept `--manifest <path>` to validate a single adopter manifest.
# Default (no args): validate the two bundled example manifests.
if [[ "${1:-}" == "--manifest" ]]; then
  if [[ -z "${2:-}" || ! -r "$2" ]]; then
    echo "usage: verify-schema.sh [--manifest <path>]" >&2
    exit 1
  fi
  manifests=("$2")
  run_bundle_regressions=0
else
  manifests=(
    "$bundle/manifest/example-manifest.yaml"
    "$bundle/manifest/example-user-facing-manifest.yaml"
    "$bundle/examples/falsification-loop/pass/manifest-v210-clear.yaml"
  )
fi

if ! command -v check-jsonschema >/dev/null 2>&1; then
  echo "verify-schema: FAILED — check-jsonschema is not installed." >&2
  echo "verify-schema: this check is required (v1.1.1). Silent-skip was removed" >&2
  echo "verify-schema: because an absent validator looks identical to a passing one." >&2
  echo "install:  pip install check-jsonschema   (or pipx install check-jsonschema)" >&2
  exit 1
fi

for manifest in "${manifests[@]}"; do
  echo "verify-schema: validating $manifest against $schema"
  check-jsonschema --schemafile "$schema" "$manifest"
done

if [[ "$run_bundle_regressions" == "1" ]]; then
  invalid_receipt="$bundle/examples/lifecycle-receipt-fixtures/receipts-schema-dependency-missing-stderr-sha.yaml"
  explicit_false_receipt="$bundle/examples/lifecycle-receipt-fixtures/receipts-schema-endpoint-origin-false.yaml"
  echo "verify-schema: validating endpoint-origin explicit false acceptance for $explicit_false_receipt against $receipt_schema"
  check-jsonschema --schemafile "$receipt_schema" "$explicit_false_receipt"
  echo "verify-schema: OK (endpoint-origin explicit false regression accepted)"

  grandfathered_receipt="$bundle/examples/lifecycle-receipt-fixtures/receipts-schema-grandfathered-pre-l4.yaml"
  echo "verify-schema: validating SC-7 grandfathered pre-L4 receipt $grandfathered_receipt against $receipt_schema"
  check-jsonschema --schemafile "$receipt_schema" "$grandfathered_receipt"
  echo "verify-schema: OK (SC-7 grandfathered pre-L4 receipt validates unchanged)"

  # Issue #129 (opt-in capture hygiene) — additive receipt fields.
  hygiene_pass_receipt="$bundle/examples/lifecycle-receipt-fixtures/receipts-schema-capture-hygiene-pass.yaml"
  echo "verify-schema: validating capture-hygiene positive receipt $hygiene_pass_receipt against $receipt_schema"
  check-jsonschema --schemafile "$receipt_schema" "$hygiene_pass_receipt"
  echo "verify-schema: OK (capture-hygiene transcript_or_log_sha256 + capture_hygiene block accepted)"

  hygiene_missing_receipt="$bundle/examples/lifecycle-receipt-fixtures/receipts-schema-capture-hygiene-missing-committed-bytes.yaml"
  echo "verify-schema: validating capture-hygiene required-field rejection for $hygiene_missing_receipt against $receipt_schema"
  hygiene_missing_output="$(mktemp "${TMPDIR:-/tmp}/verify-schema-hygiene-missing.XXXXXX")"
  trap 'rm -f "$hygiene_missing_output"' EXIT
  set +e
  check-jsonschema --schemafile "$receipt_schema" "$hygiene_missing_receipt" >"$hygiene_missing_output" 2>&1
  hygiene_missing_status=$?
  set -e
  if [[ "$hygiene_missing_status" -eq 0 ]]; then
    echo "verify-schema: FAILED — capture_hygiene entry missing committed_bytes was accepted." >&2
    exit 1
  fi
  if ! grep -Fq "'committed_bytes' is a required property" "$hygiene_missing_output"; then
    echo "verify-schema: FAILED — capture-hygiene required-field regression did not emit the expected diagnostic." >&2
    sed 's/^/  /' "$hygiene_missing_output" >&2
    exit 1
  fi
  rm -f "$hygiene_missing_output"
  trap - EXIT
  echo "verify-schema: OK (capture_hygiene required-field regression rejected)"

  hygiene_unknown_receipt="$bundle/examples/lifecycle-receipt-fixtures/receipts-schema-capture-hygiene-unknown-key.yaml"
  echo "verify-schema: validating capture-hygiene closed-object rejection for $hygiene_unknown_receipt against $receipt_schema"
  hygiene_unknown_output="$(mktemp "${TMPDIR:-/tmp}/verify-schema-hygiene-unknown.XXXXXX")"
  trap 'rm -f "$hygiene_unknown_output"' EXIT
  set +e
  check-jsonschema --schemafile "$receipt_schema" "$hygiene_unknown_receipt" >"$hygiene_unknown_output" 2>&1
  hygiene_unknown_status=$?
  set -e
  if [[ "$hygiene_unknown_status" -eq 0 ]]; then
    echo "verify-schema: FAILED — capture_hygiene entry with an undeclared field was accepted." >&2
    exit 1
  fi
  if ! grep -Fq "Additional properties are not allowed ('bogus_undeclared_field' was unexpected)" "$hygiene_unknown_output"; then
    echo "verify-schema: FAILED — capture-hygiene closed-object regression did not emit the expected diagnostic." >&2
    sed 's/^/  /' "$hygiene_unknown_output" >&2
    exit 1
  fi
  rm -f "$hygiene_unknown_output"
  trap - EXIT
  echo "verify-schema: OK (capture_hygiene closed-object regression rejected)"

  hygiene_nohash_receipt="$bundle/examples/lifecycle-receipt-fixtures/receipts-schema-capture-hygiene-block-without-hash.yaml"
  echo "verify-schema: validating capture-hygiene block-without-hash rejection for $hygiene_nohash_receipt against $receipt_schema"
  hygiene_nohash_output="$(mktemp "${TMPDIR:-/tmp}/verify-schema-hygiene-nohash.XXXXXX")"
  trap 'rm -f "$hygiene_nohash_output"' EXIT
  set +e
  check-jsonschema --schemafile "$receipt_schema" "$hygiene_nohash_receipt" >"$hygiene_nohash_output" 2>&1
  hygiene_nohash_status=$?
  set -e
  if [[ "$hygiene_nohash_status" -eq 0 ]]; then
    echo "verify-schema: FAILED — a capture_hygiene.transcript block without transcript_or_log_sha256 was accepted." >&2
    exit 1
  fi
  if ! grep -Fq "transcript_or_log_sha256" "$hygiene_nohash_output"; then
    echo "verify-schema: FAILED — capture-hygiene block-without-hash regression did not name transcript_or_log_sha256." >&2
    sed 's/^/  /' "$hygiene_nohash_output" >&2
    exit 1
  fi
  rm -f "$hygiene_nohash_output"
  trap - EXIT
  echo "verify-schema: OK (capture_hygiene block-without-hash P1-1 regression rejected)"

  # Issue #129 R2-2 (second maintainer falsification re-review) — the stderr half
  # of P1-1: a capture_hygiene.stderr sub-block (+ stderr_sha256) without
  # stderr_path must be rejected (schema allOf + reverse dependency).
  hygiene_stderr_receipt="$bundle/examples/lifecycle-receipt-fixtures/receipts-schema-capture-hygiene-stderr-without-path.yaml"
  echo "verify-schema: validating capture-hygiene stderr-without-path rejection for $hygiene_stderr_receipt against $receipt_schema"
  hygiene_stderr_output="$(mktemp "${TMPDIR:-/tmp}/verify-schema-hygiene-stderr.XXXXXX")"
  trap 'rm -f "$hygiene_stderr_output"' EXIT
  set +e
  check-jsonschema --schemafile "$receipt_schema" "$hygiene_stderr_receipt" >"$hygiene_stderr_output" 2>&1
  hygiene_stderr_status=$?
  set -e
  if [[ "$hygiene_stderr_status" -eq 0 ]]; then
    echo "verify-schema: FAILED — a capture_hygiene.stderr block without stderr_path was accepted." >&2
    exit 1
  fi
  if ! grep -Fq "stderr_path" "$hygiene_stderr_output"; then
    echo "verify-schema: FAILED — capture-hygiene stderr-without-path regression did not name stderr_path." >&2
    sed 's/^/  /' "$hygiene_stderr_output" >&2
    exit 1
  fi
  rm -f "$hygiene_stderr_output"
  trap - EXIT
  echo "verify-schema: OK (capture_hygiene stderr-without-path R2-2 regression rejected)"

  echo "verify-schema: validating dependency rejection for $invalid_receipt against $receipt_schema"
  dependency_output="$(mktemp "${TMPDIR:-/tmp}/verify-schema-dependency.XXXXXX")"
  trap 'rm -f "$dependency_output"' EXIT
  set +e
  check-jsonschema --schemafile "$receipt_schema" "$invalid_receipt" >"$dependency_output" 2>&1
  dependency_status=$?
  set -e
  if [[ "$dependency_status" -eq 0 ]]; then
    echo "verify-schema: FAILED — lifecycle receipt dependency regression was accepted." >&2
    echo "verify-schema: expected stderr_path without stderr_sha256 to be rejected." >&2
    exit 1
  fi
  if ! grep -Fq "'stderr_sha256' is a dependency of 'stderr_path'" "$dependency_output"; then
    echo "verify-schema: FAILED — lifecycle receipt dependency regression did not emit the expected diagnostic." >&2
    echo "verify-schema: expected stderr_path without stderr_sha256 to be the rejection cause." >&2
    sed 's/^/  /' "$dependency_output" >&2
    exit 1
  fi
  rm -f "$dependency_output"
  trap - EXIT
  echo "verify-schema: OK (lifecycle receipt dependency regression rejected)"

  invalid_advisory="$bundle/examples/falsification-loop/fail/manifest-v210-malformed-advisory.yaml"
  echo "verify-schema: validating advisory_falsification malformed block rejection for $invalid_advisory against $schema"
  advisory_output="$(mktemp "${TMPDIR:-/tmp}/verify-schema-advisory.XXXXXX")"
  trap 'rm -f "$advisory_output"' EXIT
  set +e
  check-jsonschema --schemafile "$schema" "$invalid_advisory" >"$advisory_output" 2>&1
  advisory_status=$?
  set -e
  if [[ "$advisory_status" -eq 0 ]]; then
    echo "verify-schema: FAILED — malformed advisory_falsification fixture was accepted." >&2
    echo "verify-schema: expected non-boolean post_board.required to be rejected." >&2
    exit 1
  fi
  if ! grep -Fq "required" "$advisory_output"; then
    echo "verify-schema: FAILED — advisory_falsification regression did not name the malformed required field." >&2
    sed 's/^/  /' "$advisory_output" >&2
    exit 1
  fi
  rm -f "$advisory_output"
  trap - EXIT
  echo "verify-schema: OK (malformed advisory_falsification block rejected)"
fi
echo "verify-schema: OK (${#manifests[@]} manifests validated)"
