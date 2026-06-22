---
id: log_20260622_address-pr-103-route-profile-adopter-default
type: log
status: active
event_type: address-pr-103-route-profile-adopter-default
source: cli
branch: codex/v2-route-profile-contract
created: 2026-06-22
---

# Address PR 103 route profile adopter default

## Goal

Address Claude's P1 review finding that no-argument route-profile validation
looked for `.llm-dev/routes.yaml` under the framework bundle instead of under
the adopter repository that owns the route profile.

## Key Decisions

- Resolve the no-argument default profile through the shared adopter-root
  helper pattern used by framework/adopter boundary checks.
- Keep explicit path validation unchanged; only the no-argument default path
  now resolves to `<adopter>/.llm-dev/routes.yaml`.
- Preserve the existing "OK (no .llm-dev/routes.yaml present)" behavior when
  the resolved adopter profile is absent.
- Add installed-framework fixture coverage that invokes the framework verifier
  from a synthetic adopter root and proves an invalid adopter-owned profile is
  actually validated instead of silently skipped.

## Alternatives Considered

- Hard-coding `$bundle/../..` for installed frameworks was rejected because it
  would bypass the existing adopter-root marker logic and self-test behavior.
- Changing schema or semantic route-profile rules was rejected because the
  review finding was only about default path resolution.
- Adding dispatcher or route-resolution behavior was rejected as outside
  RPUX-1a and PR #103 scope.

## Impacts

- Installed adopters can run the route-profile verifier without arguments and
  have their operator-owned `.llm-dev/routes.yaml` checked.
- Framework self-tests still skip cleanly when this repository has no default
  `.llm-dev/routes.yaml`.
- The change remains deterministic and offline, with no strict-P3,
  dispatcher, lifecycle receipt, or route-resolution behavior changes.

## Testing

- `python3 examples/route-profile-fixture.py`
- `bash scripts/verify-route-profile.sh examples/route-profile-fixtures/valid-minimal-first-party-native.yaml`
- `bash scripts/verify-route-profile.sh`
- `bash -n scripts/verify-route-profile.sh scripts/verify-all.sh`
- `python3 -m py_compile scripts/verify-route-profile.py examples/route-profile-fixture.py scripts/_lib/route_redaction.py`
- `git diff --check`
- `bash scripts/verify-frontmatter.sh`
- `bash scripts/verify-portability.sh`
- `bash scripts/verify-all.sh`
