---
id: log_20260619_json-schema-draft07-uri-hygiene
type: log
status: complete
event_type: fix
source: codex
branch: codex/json-schema-draft07-uri-hygiene
created: 2026-06-19
---

# json-schema-draft07-uri-hygiene

## Summary

Corrected both framework JSON Schema draft-07 declarations to use the
canonical `http://json-schema.org/draft-07/schema#` URI and added a regression
fixture proving the lifecycle receipt `dependencies` block is active under
`check-jsonschema`.

## Goal

Remove false confidence from the lifecycle receipt schema: `dependencies:`
looked enforceable, but the non-canonical `https://` draft-07 URI caused
`check-jsonschema` to treat the schema as a newer dialect where
`dependencies` is ignored.

## Root Cause

JSON Schema dialect selection is exact-string based. The two schemas declared
`https://json-schema.org/draft-07/schema#`, while the canonical draft-07
metaschema URI is `http://json-schema.org/draft-07/schema#`. Under
`check-jsonschema 0.37.1`, the `https://` spelling falls through to the
default dialect and silently leaves draft-07 `dependencies` inert.

## Fix Applied

- Changed the `$schema` URI in `manifest/lifecycle-receipt-inventory.schema.yaml`
  and `manifest/deliverable-manifest.schema.yaml` from `https://` to `http://`.
- Added `examples/lifecycle-receipt-fixtures/receipts-schema-dependency-missing-stderr-sha.yaml`,
  an otherwise schema-valid inventory with `stderr_path` but no
  `stderr_sha256`.
- Extended `scripts/verify-schema.sh` default bundle checks to assert that the
  new invalid lifecycle receipt fixture is rejected with the exact
  `stderr_sha256` dependency diagnostic. The regression remains out of the
  `--manifest` adopter path so adopter-mode manifest validation keeps skipping
  bundle-only fixtures.

## Key Decisions

- Used the existing `stderr_path -> stderr_sha256` dependency edge because this
  branch is intentionally based on `origin/main`, before PR #82 route metadata
  fields land.
- Kept the change as a schema dialect correction plus regression fixture; no
  runtime verifier logic, schema fields, or public CLI behavior changed.
- Did not run a full review-board dispatch because this is a small hygiene fix
  restoring an already-declared schema invariant, not a new framework behavior
  slice.

## Alternatives Considered

- Rewriting `dependencies` to draft 2020-12 `dependentRequired` was rejected as
  unnecessary churn; the schemas are already draft-07-shaped.
- Using PR #82's `serving_provider -> evidence_trust_tier` edge for the
  regression was deferred until that branch merges into main.

## Impacts

- Existing deliverable manifests continue to validate.
- Lifecycle receipt inventories now fail closed when `stderr_path` is present
  without `stderr_sha256`, or when supersession repair metadata omits its paired
  fields.
- Future PR #82 route metadata dependencies will become enforceable after that
  branch is based on this fix.

## Testing

- Reproduced the dialect issue in `/tmp`: `https` schema exited 0 while the
  equivalent `http` schema exited 1 with the expected dependency diagnostic.
- Directly validated the new lifecycle receipt fixture against the fixed schema:
  rejected with `'stderr_sha256' is a dependency of 'stderr_path'`.
- Scanned tracked lifecycle receipt inventories: no `stderr_path` without
  `stderr_sha256`; no `supersession_repaired_at` without both required paired
  fields; no route metadata fields present on this independent main-based
  branch.
- `git diff --check`
- `bash scripts/verify-schema.sh`
- `bash scripts/verify-all.sh`
