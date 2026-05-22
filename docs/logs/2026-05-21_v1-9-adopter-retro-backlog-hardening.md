---
id: log_20260521_v1-9-adopter-retro-backlog-hardening
type: log
status: active
event_type: v1-9-adopter-retro-backlog-hardening
source: cli
branch: codex/v1.9-adopter-retro-backlog
created: 2026-05-21
---

# v1.9.0 adopter-retro backlog hardening

## Summary

Goal: address the remaining GitHub adopter-retro issues (#10 and #11)
as one v1.9 release slice, without redoing work already
completed in v1.7.1 and v1.8.0.

Outcome: added manifest/schema, verifier, wrapper, docs, and fixture
coverage for the shared mechanical backlog surface: cross-repo
dependency probes, merge-authority grammar, historical receipt-gap
disposition, generated strict-P3 command blocks, grep-gate self-match
linting, and declarative closeout/gate/convergence metadata.

## Changes Made

- Added `manifest_version: "1.9.0"` and optional manifest fields:
  `deliverable_type`, `cross_repo_dependencies[]`,
  `merge_authority`, `historical_receipt_gaps[]`,
  `required_dispatch_bundles[]`, `gate_only_invariants[]`, and
  `convergence_metrics[]`.
- Added verifiers:
  `scripts/verify-cross-repo-dependencies.sh`,
  `scripts/verify-merge-authority.sh`,
  `scripts/verify-historical-receipt-gaps.sh`, and
  `scripts/verify-grep-gates.sh`.
- Added `scripts/emit-strict-p3-commands.sh` and
  `scripts/llm-dev strict-p3-commands <manifest>`.
- Added `examples/v1_9_backlog_hardening_fixture.py` and wired the
  new checks into `scripts/verify-all.sh`.
- Added v1.9 spec / tracker / manifest docs and updated README,
  ROADMAP, CHANGELOG, framework doctrine, and Templates 05 / 07 / 08.
- Follow-up D.2 review hardening: strengthened `verify-grep-gates.sh`
  for shell wrappers, xargs, absolute/noslash narrative paths, equals
  options, and `grep -e`; added `verify-v1-9-metadata.sh`; tightened
  cross-repo dependency state/path validation and merge-authority field
  validation; emitted top-level and warning-only dispatch bundles
  explicitly; expanded fixture reachability and docs enumeration.
- Follow-up D.2-r2 review hardening: normalized grep targets through
  dot segments; replaced narrative path substring matching with
  tokenized path checks; rejected subshell and `find -exec` narrative
  grep wrappers; preserved legitimate adopter paths such as
  `src/myproj/docs/specs/`; required exact `gate_only_invariant:<id>`
  references for gate-only invariants; changed merge-authority
  forbidden-field checks to field presence; and aligned the schema
  with non-`explicit_action_grant` merge-authority restrictions.
- Release finalization: marked v1.9 docs as released/complete,
  recorded the retrospective, and committed D.2 / D.2-r2 external
  review artifacts for PR #23 provenance.

## Key Decisions

- Treat #10 + #11 as one coherent v1.9 slice because their remaining
  overlap is lifecycle governance rather than product code.
- Keep full review-family chain-depth accounting and live-doc
  stale-phrase sweeps out of this slice; the new metadata leaves room
  for them without blocking the current mechanical improvements.
- Preserve strict-P3 honesty: historical gaps record
  `strict_p3_certified: false`; provider-limited fallback remains
  distinct from strict certification.

## Alternatives Considered

- Closing #10 and #11 purely by documentation was rejected: the slice
  adds verifiers and fixtures so future lifecycles can fail early.
- Folding the entire issue backlog into one giant implementation was
  rejected: it would mix already-closed v1.7.1/v1.8.0 surfaces with
  still-separable follow-up work.

## Testing

- `bash scripts/verify-all.sh` -> PASS.
- `python3 examples/v1_9_backlog_hardening_fixture.py` -> PASS.
- `bash scripts/verify-schema.sh --manifest manifest/v1.9-adopter-retro-backlog-hardening.yaml` -> PASS.
- `git diff --check` -> PASS.
- Follow-up after D.2 should-fix pass: `bash scripts/verify-all.sh`
  -> PASS.
- Follow-up after D.2-r2 should-fix pass:
  `python3 examples/v1_9_backlog_hardening_fixture.py` -> PASS.
- D.2-r2 targeted manifest checks:
  `bash scripts/verify-schema.sh --manifest manifest/v1.9-adopter-retro-backlog-hardening.yaml`,
  `bash scripts/verify-grep-gates.sh --manifest manifest/v1.9-adopter-retro-backlog-hardening.yaml`,
  `bash scripts/verify-v1-9-metadata.sh --manifest manifest/v1.9-adopter-retro-backlog-hardening.yaml`,
  and `bash scripts/verify-merge-authority.sh --manifest manifest/v1.9-adopter-retro-backlog-hardening.yaml`
  -> PASS.
- D.2-r2 full verification: `bash scripts/verify-all.sh` -> PASS.
- D.2-r2 whitespace verification: `git diff --check` -> PASS.

## Impacts

Adopters can now encode and verify the highest-risk remaining retro
items before Phase A / D.6 instead of relying on issue archaeology or
operator memory. GitHub issues #10 and #11 can close with v1.9.0;
the remaining chain-depth and live-doc sweep ideas are explicitly
deferred follow-up candidates rather than blockers for this release.
