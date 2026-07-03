---
phase: D.4
role: fix-author
family: claude-opus
deliverable_id: eh-2-route-attestation-pins
status: completed
---

# EH-2 D.4 Fix Summary

## Trigger

EH-2 B.1 Codex found fixture-level pin-coverage blockers, not a module-level trust-predicate defect: the fixture did not directly pin every exact-match field in the `route_attestation.py` profile tuple, did not exercise manifest parser fail-closed cases for malformed profile manifests, and only partially pinned `required_provider_config_redacted` equality.

## Change

Updated `examples/route-attestation-profile-fixture.py` with additive pins for the current validator contract:

- non-list `profiles`, non-mapping profile entries, and entries missing `profile_id`;
- exact-match mismatch failures for all remaining profile tuple fields;
- `provider_config_redacted` provider/model fields and option equality mismatches.

## Scope

Fixture-only D.4 fix. No change to `scripts/_lib/route_attestation.py` or `scripts/_lib/route_trust.py`.

## Re-review Plan

Preserve the first B.1 review artifacts as `.r1.md`, reset only the EH-2 B.1 dispatch result and B.1 receipt entries, rerun the EH-2 fixture, and dispatch a fresh B.1 round before continuing to D.2 and D.5.
