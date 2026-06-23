# v2 Wave 0 Board A — verifier registration snippets

WORKER-authored registration note (Board A, run-state core + receipt
binding). The orchestrator HAND-MERGES the two snippets below; this worker
did NOT edit `scripts/verify-all.sh` or `scripts/verify-schema.sh`.

Two registrations are needed:

1. `scripts/verify-all.sh` — register the new `verify-run-state.sh` verifier.
2. `scripts/verify-schema.sh` — register the SC-7 grandfathered receipt
   fixture so it validates in the bundle regression sweep.

---

## 1. `scripts/verify-all.sh` — register `verify-run-state.sh`

`verify-run-state.sh` honors the exit-2 SKIP convention (it SKIPs when
`sqlite3` is absent, since it cannot exercise the DDL load). It therefore
must NOT go in the simple `checks=( ... )` array as a plain entry would lose
the SKIP-vs-FAIL distinction cleanly only if that loop is used — but a
bespoke `:::` body block is the safest fit and matches how the other
fixture-driven verifiers (`verify-d6-gate.sh (fixture)`,
`provider-limited-exception-fixture.py`, etc.) are registered.

### Option A (PREFERRED) — bespoke `:::` body block

Place this immediately AFTER the `redispatch-evidence-repair-fixture.py`
block (which currently ends around line 260, just before the
`# v1.5.x (issue #3) fixture loop` comment). Surrounding context for
placement:

```bash
echo "::: redispatch-evidence-repair-fixture.py :::"
if python3 "$bundle/examples/redispatch-evidence-repair-fixture.py"; then
  :
else
  status=$?
  if [[ $status -eq 2 ]]; then
    skipped+=("redispatch-evidence-repair-fixture.py")
  else
    failed+=("redispatch-evidence-repair-fixture.py")
  fi
fi
echo

# <<< INSERT THE NEW BLOCK HERE >>>

# v1.5.x (issue #3) fixture loop: confirm
# scripts/check-meta-orchestrator-handoff.sh detects the 9-field
```

The block to insert:

```bash
# v2 Wave 0 Board A: run-state core + receipt-binding verifier. Validates
# the run-state schema/DDL, the SC-7 grandfathered receipt, and the two
# Board-A fixtures (no-restamp tamper wall + no-secrets-in-state). SKIPs
# (exit 2) when sqlite3 is absent (DDL structural-load check unavailable).
echo "::: verify-run-state.sh :::"
if bash "$here/verify-run-state.sh"; then
  :
else
  status=$?
  if [[ $status -eq 2 ]]; then
    skipped+=("verify-run-state.sh")
  else
    failed+=("verify-run-state.sh")
  fi
fi
echo
```

### Option B (only if the orchestrator prefers the simple array)

`verify-run-state.sh` CAN be appended to the `checks=( ... )` array (around
line 84, after `"verify-advisory-stress-test.sh"`) because the generic
`for c in "${checks[@]}"` loop (lines 90-103) already classifies exit 2 as
`skipped` and other nonzero as `failed`:

```bash
  "verify-advisory-stress-test.sh"
  "verify-run-state.sh"
)
```

Either option preserves the SKIP-vs-FAIL semantics. Option A is preferred
for the explanatory comment and because Board A is fixture-driven like the
other bespoke blocks.

---

## 2. `scripts/verify-schema.sh` — register the grandfathered receipt fixture

The SC-7 grandfathered receipt
(`examples/lifecycle-receipt-fixtures/receipts-schema-grandfathered-pre-l4.yaml`)
is a POSITIVE fixture: a legacy-shape receipt inventory carrying NEITHER
`route_resolution_sha256` NOR the coverage refs, which must validate
UNCHANGED against the W0-edited
`manifest/lifecycle-receipt-inventory.schema.yaml` (proving the additive
optional fields do not restamp historical receipts).

Register it inside the existing `if [[ "$run_bundle_regressions" == "1" ]]`
block in `verify-schema.sh`, alongside the existing
`receipts-schema-endpoint-origin-false.yaml` positive regression. Current
surrounding context:

```bash
if [[ "$run_bundle_regressions" == "1" ]]; then
  invalid_receipt="$bundle/examples/lifecycle-receipt-fixtures/receipts-schema-dependency-missing-stderr-sha.yaml"
  explicit_false_receipt="$bundle/examples/lifecycle-receipt-fixtures/receipts-schema-endpoint-origin-false.yaml"
  echo "verify-schema: validating endpoint-origin explicit false acceptance for $explicit_false_receipt against $receipt_schema"
  check-jsonschema --schemafile "$receipt_schema" "$explicit_false_receipt"
  echo "verify-schema: OK (endpoint-origin explicit false regression accepted)"

  # <<< INSERT THE NEW LINES HERE >>>

  echo "verify-schema: validating dependency rejection for $invalid_receipt against $receipt_schema"
```

The lines to insert (defining the variable near the other receipt-fixture
vars at the top of the block, then the validation pair):

```bash
  grandfathered_receipt="$bundle/examples/lifecycle-receipt-fixtures/receipts-schema-grandfathered-pre-l4.yaml"
  echo "verify-schema: validating SC-7 grandfathered pre-L4 receipt $grandfathered_receipt against $receipt_schema"
  check-jsonschema --schemafile "$receipt_schema" "$grandfathered_receipt"
  echo "verify-schema: OK (SC-7 grandfathered pre-L4 receipt validates unchanged)"
```

(For tidiness the `grandfathered_receipt=` assignment may instead sit next
to the existing `invalid_receipt=` / `explicit_false_receipt=` declarations
at the top of the `if` block; the validation echo/`check-jsonschema` pair
goes at the insertion point shown above.)

NOTE: `verify-run-state.sh` ALSO validates this grandfathered fixture
independently, so even if the orchestrator defers the `verify-schema.sh`
registration, the SC-7 guarantee is still covered by Board A's own verifier.
This `verify-schema.sh` registration is the belt-and-suspenders placement
in the canonical receipt-schema regression sweep.
