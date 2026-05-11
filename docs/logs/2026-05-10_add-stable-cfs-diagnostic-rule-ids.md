---
id: log_20260510_add-stable-cfs-diagnostic-rule-ids
type: log
status: active
event_type: merge-pr-2-cross-family-substitution
source: cli
branch: codex/bootstrap-development
created: 2026-05-10
---

# Merge PR 2 cross-family substitution

## Goal

Close PR #2 after review-board approval, preserving the final state of
the cross-family substitution work and its follow-up cleanup in the Ontos
session archive before merging.

## Summary

PR #2 now contains the strict `cross_family_substitution` verifier path,
round-1 and round-2 review-board hardening, stable `[CFS-NN]` diagnostic
tokens, fixture coverage, and matching framework/template documentation.
The head commit at merge approval was `5b13d93`.

## Key Decisions

- Merge the approved PR as-is after archiving this final session note.
- Keep manifest schema entries for `provider_failure_evidence`,
  `stdout_substantive`, and `operator_abort_record` deferred to the
  release-stamping cycle per SC-1.4.x-09.
- Keep the authority allow-list narrow by default (`docs/logs`,
  `docs/decisions`) and make adopter-fork changes explicit rather than
  environment-driven.
- Treat the operator-abort stale-disjunct follow-up as already closed by
  the prior round-2 hardening.

## Alternatives Considered

- Add another schema/version-stamping commit before merge; deferred to
  avoid expanding the release contract outside the approved scope.
- Make CFS authority roots configurable through environment variables;
  rejected because CI and reviewer behavior should not depend on ambient
  state.

## Impacts

The PR merges a fail-closed provider-substitution path while preserving
audit visibility for failed provider attempts. Review-board harnesses can
now assert stable CFS rule tokens without coupling to diagnostic prose.

## Testing

- `python3 /tmp/pr-2-adv-r2/harness_r2.py`
- `python3 /tmp/pr-2-adv-r2/harness_r2b.py`
- `bash scripts/verify-family-dispatch.sh`
- `bash scripts/verify-all.sh`
- `git diff --check`
