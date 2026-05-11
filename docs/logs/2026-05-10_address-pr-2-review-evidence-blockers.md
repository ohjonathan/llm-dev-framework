---
id: log_20260510_address-pr-2-review-evidence-blockers
type: log
status: active
event_type: fix
source: codex
branch: codex/bootstrap-development
created: 2026-05-10
concepts:
  - dispatch-provenance
  - review-board-remediation
  - provider-failure-evidence
---

# address PR 2 review evidence blockers

## Summary

Addressed the PR #2 Claude review-board verdict: six reproducible
blockers, high-confidence fixture reachability gaps, and the main
should-fix/minor prose mismatches around the new cross-family
substitution evidence layer.

## Root Cause

The first implementation made cross-family substitution mechanically
available, but several fields were presence checks rather than evidence
checks. Authority was free-form text, broad waiver language was guarded
mainly by a small deny-list, several provider failure classes had no
class-specific evidence, substitute back-links were optional, and
`provider_cli_error` accepted non-integer/missing exit codes.

## Fix Applied

The verifier now fails closed for cross-family substitution unless:

- `substitution_authority` is trimmed printable text resolving to a
  `docs/logs/` or `docs/decisions/` path, or recorded decision id, whose
  file names the failed or substitute dispatch.
- `substitution_reason` is printable, names the failed dispatch id, and
  avoids broad provider-wide/future waiver language.
- `substitution_scope: single_dispatch` is present.
- every `provider_failure_class` has class-specific evidence checks.
- `provider_cli_error` uses a strict integer nonzero failed exit code.
- the substitute carries a matching `substituted_for_dispatch_id` or
  `failed_dispatch_ids[]` back-link.
- adversarial substitutions declare `authoring_session_family` so the
  provider-distinct invariant can fail closed.

The fixture now covers all six provider failure classes positively plus
negative cases for the review-board bypasses. Documentation and
templates were aligned with the stricter contract, and the v1.4.x scope
candidate ledger now cites issue #1 and authorizes bundling the
bundle-root portability fix with PR #2.

## Testing

- `bash -n scripts/verify-family-dispatch.sh scripts/dispatch-family-review.sh scripts/verify-watch-item.sh scripts/verify-advisory-stress-test.sh scripts/verify-self-review-caveat.sh`
- `python3 -m py_compile examples/gemini-wrapper-maintenance-fixture.py examples/provider-limited-exception-fixture.py examples/m8-artifact-root-fixture.py`
- `python3 examples/gemini-wrapper-maintenance-fixture.py`
- `python3 examples/provider-limited-exception-fixture.py`
- `bash scripts/verify-family-dispatch.sh`
- `bash scripts/verify-tokens.sh`
- `bash scripts/verify-frontmatter.sh`
- `bash scripts/verify-portability.sh`
- `bash scripts/verify-all.sh`
- `git diff --check`

## Key Decisions

- Prefer positive structural scope proof over relying on an unbounded
  natural-language deny-list.
- Keep `provider_unavailable` in the allowed enum, but require concrete
  unavailable/outage evidence in primary stderr or supplemental
  provider-failure evidence.
- Allow substitute evidence caps to be no higher than the failed
  attempt's cap, rather than forcing exact equality.
- Preserve historical `frameworks/llm-dev-v1/` path compatibility while
  also accepting runtime bundle-name prefixes.

## Alternatives Considered

- Removing the evidence-free provider failure classes entirely; rejected
  because issue #1 specifically needs provider-unavailability support.
- Keeping free-form operator authorization; rejected because it launders
  unverifiable authority into strict provenance.
- Splitting bundle-root detection into a separate PR; rejected for this
  follow-up because the scope ledger now records the joint ship and the
  fix is required by the fixture layout.

## Impacts

PR #2 now rejects the review-board bypasses for fake/unresolved
authority, control-character injection, blanket paraphrases,
evidence-free provider-unavailable claims, malformed provider CLI exit
codes, missing substitute back-links, cross-family fields on same-family
advisory entries, and adversarial substitutions without author-family
context.
