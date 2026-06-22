---
id: log_20260622_address-route-profile-review-feedback
type: log
status: active
event_type: address-pr-103-route-profile-slug-redaction
source: cli
branch: codex/v2-route-profile-contract
created: 2026-06-22
---

# Address route profile review feedback

## Goal

Address follow-up feedback that schema-valid operator slugs such as
`acme-prod-routing-defaults-fy2026` were still rejected by the generic
high-entropy scanner when used as route-profile identifiers.

## Key Decisions

- Treat schema-constrained route-profile identifier fields as slugs for the
  high-entropy heuristic only; concrete secret detectors still run.
- Cover top-level `profile_id`, route `route_id`, route tuple token fields,
  endpoint-origin `label`, and preference `route_order` entries.
- Keep raw `sk-...` token rejection proven in a schema-valid profile-id
  fixture.

## Alternatives Considered

- Removing the route-profile-wide scalar scan was rejected because credential
  refs, endpoint URLs, and free-text ownership reasons still need secret
  hygiene coverage.
- Suppressing all scanner diagnostics for identifier fields was rejected; only
  high-entropy noise is suppressed, while specific token and URL signatures
  remain failures.

## Impacts

- Valid operator-named route-profile slugs no longer fail unpredictably on
  entropy threshold behavior.
- Existing semantic negative fixtures now assert that unrelated `profile_id`
  high-entropy diagnostics do not mask their intended cross-field failures.

## Testing

- `bash scripts/verify-route-profile.sh examples/route-profile-fixtures/valid-operator-slugs.yaml`
- `bash scripts/verify-route-profile.sh examples/route-profile-fixtures/invalid-schema-token-secret-profile-id.yaml` (expected failure)
- `python3 examples/route-profile-fixture.py`
- `git diff --check`
- `bash scripts/verify-frontmatter.sh`
- `bash scripts/verify-portability.sh`
- `python3 -m py_compile scripts/verify-route-profile.py examples/route-profile-fixture.py`
- `bash scripts/verify-all.sh`
