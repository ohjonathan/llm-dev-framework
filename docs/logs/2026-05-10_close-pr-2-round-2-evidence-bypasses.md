---
id: log_20260510_close-pr-2-round-2-evidence-bypasses
type: log
status: active
event_type: fix
source: codex
branch: codex/bootstrap-development
created: 2026-05-10
concepts:
  - dispatch-provenance
  - review-board-remediation
  - authority-evidence
---

# close PR 2 round 2 evidence bypasses

## Summary

Closed the round-2 Claude review-board bypasses for PR #2's
cross-family substitution evidence layer. The round-1 fixes were real,
but the new resolver/scoping helpers still accepted unrelated markdown
paths, date-only reasons, fenced broad-waiver text, weak supplemental
provider evidence, and loosely scoped operator abort records.

## Root Cause

The first evidence hardening pass still made several context-free
decisions:

- authority path resolution checked file existence more than file
  relevance;
- reason scoping accepted any YYYY-MM-DD-shaped text;
- broad-waiver scanning stripped Markdown code spans before matching;
- provider-unavailable supplemental evidence accepted any small dict
  containing a provider-unavailable keyword;
- operator abort records reused the same date-only scoping helper.

## Fix Applied

The verifier now requires:

- `substitution_authority` to resolve under `docs/logs/` or
  `docs/decisions/`, or to a recorded decision id, whose backing file
  names the failed or substitute dispatch id.
- `substitution_reason` to name the failed dispatch id; date-only
  reasons no longer satisfy the scoping gate.
- broad-waiver text to be scanned in raw normalized text, including
  Markdown code spans.
- supplemental `provider_failure_evidence` to use an allowed source,
  an http(s) URL, detail text naming the failed dispatch id, and a
  concrete provider-unavailable phrase.
- `operator_abort_record` to use a stable operator id, an ISO-8601
  `aborted_at` timestamp within 24h of the failed attempt, and a reason
  naming the failed dispatch id.

Also widened invisible/format-character rejection to catch bidi and
other Unicode format controls directly.

## Testing

- `python3 examples/gemini-wrapper-maintenance-fixture.py`
- `bash scripts/verify-family-dispatch.sh`
- `python3 /tmp/pr-2-adv-r2/harness_r2.py`
- `python3 /tmp/pr-2-adv-r2/harness_r2b.py`
- `bash scripts/verify-all.sh`

## Key Decisions

- Require dispatch-id anchoring for authority and reasons instead of
  trying to validate free-form incident dates.
- Keep the authority path surface narrow (`docs/logs/`,
  `docs/decisions/`) so arbitrary tracked documentation cannot launder
  a substitution.
- Prefer primary wrapper stderr for provider-unavailable proof, and
  treat supplemental evidence as structured, dispatch-anchored support.

## Alternatives Considered

- Date-window validation for reasons; rejected because the failed
  dispatch id is a simpler and stronger anchor.
- Keeping broad-language stripping for code spans; rejected because the
  reason field is an audit field, not a place for formatted examples.

## Impacts

The R2 reproduced attacks now fail closed, including unrelated authority
paths such as `README.md`, date-only reasons, broad waiver words hidden
inside code fences, one-word `provider_failure_evidence`, stale or
unscoped operator abort records, and the compound authority/date/fenced
waiver sentinel.
