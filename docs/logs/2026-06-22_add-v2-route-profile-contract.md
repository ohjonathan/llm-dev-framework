---
id: log_20260622_add-v2-route-profile-contract
type: log
status: active
event_type: address-pr-103-claude-feedback
source: cli
branch: codex/v2-route-profile-contract
created: 2026-06-22
---

# Address PR 103 Claude feedback

## Goal

Address Claude's PR #103 review findings against the RPUX-1a route-profile
contract without changing dispatcher behavior, strict-P3 eligibility, or route
resolution.

## Key Decisions

- Reused the existing S2 model-identifier classifier for route-profile
  `model_policy.pin.model_id` values instead of adding a route-profile-only
  allowlist.
- Kept `scripts/verify-route-profile.sh` schema-first; semantic branch coverage
  now uses schema-valid cross-field fixtures and direct Python semantic checks
  for guardrails that the schema intentionally catches first.
- Derived route-profile semantic family validation from
  `manifest/route-profile.schema.yaml` to avoid a duplicated verifier enum.

## Alternatives Considered

- Loosening the JSON Schema to let schema-invalid fixtures reach Python was
  rejected because the public contract should still fail closed at the
  structural layer.
- Skipping all secret scans for `model_id` was rejected because bearer tokens,
  raw API keys, and secret-bearing URLs must still fail even in identifier
  fields.

## Impacts

- Valid operator-owned pinned Qwen model IDs now pass route-profile validation.
- Negative route-profile fixtures now assert specific diagnostics, including
  P14 cross-family/AI-owned pin failures and semantic-only guardrails.
- Existing redaction and route-profile checks retain the raw-secret and
  endpoint-origin protections.

## Testing

- `bash scripts/verify-route-profile.sh examples/route-profile-fixtures/valid-operator-pinned-qwen.yaml`
- `python3 examples/route-profile-fixture.py`
- `python3 examples/model-routing-redaction-fixture.py`
- `git diff --check`
- `bash scripts/verify-frontmatter.sh`
- `bash scripts/verify-portability.sh`
- `bash scripts/verify-all.sh`
