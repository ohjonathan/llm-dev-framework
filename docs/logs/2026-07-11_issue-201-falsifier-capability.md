---
id: log_20260711_issue-201-falsifier-capability
type: log
status: active
event_type: fix
source: codex
branch: codex/issue-201-falsifier-capability
created: 2026-07-11
---

# issue-201-falsifier-capability

## Summary

Implemented Issue #201's advisory-only falsifier capability benchmark and
source-closed the valid PR #216 feedback. The original D.6/Phase E candidate
is historical: a one-shot fresh D.2 wave stopped after Gemini r10 Request
changes, so GLM/D.5/D.6 were not continued and merge is not ready.

## PR #216 feedback supersession

- Valid feedback fixed: correctness prose no longer earns seeded-defect credit;
  outer-denial and copular authority claims fail closed; arbitrary fenced
  authority prose is scanned except for the exact frozen request stance.
- GPT D.2 r17 approved the changed tree. Gemini D.2 r10 returned three
  reproducible requests, each rejected by D.3 as an intentional closed grammar
  or speculative authority-policy expansion rather than a source defect.
- The one-shot roster stopped before GLM r8 and D.5. D.6 is explicitly
  withheld; no retry, substitute family, merge, or issue closure occurred.

## Goal

Add the three-angle falsifier benchmark without allowing its output to become
routing, trust, receipt, lifecycle, merge, or release authority.

## Root Cause

The capability assessor had no canonical falsifier role. During review, GPT
D.2 also exposed four fail-closed gaps in authority normalization and literal
reproduction matching.

## Fix Applied

Added isolated seeded/control probes, compact untrusted advisory scoring,
deterministic diversity-first recommendation selection, and an explicit
no-promotion wall. Closed the four review findings by preserving #199's
clause-scoped behavior while covering internal-dash authority text,
scope-specific double negation, flattened `D_6: true` metadata, and raw exact
reproduction strings.

## Key Decisions

- Used only GPT, Gemini, and attested GLM for the strict-P3 reviewer roster.
- Treated the benchmark as deterministic fixture-only evidence; no paid live
  benchmark report was committed.
- Performed one user-approved GLM D.5 correction when the initial run omitted
  the wrapper-owned sibling artifact; the corrected dispatch promoted and
  hash-bound that artifact.
- Kept merge and Issue #201 closure outside the D.6 record until explicit user
  approval.

## Alternatives Considered

- A provider-limited downgrade or substitute reviewer family was rejected;
  the fixed roster was required for strict-P3.
- A second uncontrolled GLM retry was rejected; only the one approved
  artifact-binding correction was run.
- Broad authority negation changes were rejected in favor of narrow patterns
  that retain #199's locally-negated-clause behavior.

## Impacts

The assessor can now emit a separate advisory falsification recommendation
without creating capability records, route-profile YAML, trust-tier changes,
receipts, or lifecycle authority. Durable capability-cache and resolver work
remain deferred under the route-planner roadmap.

## Testing

- `python3 examples/model-capability-assess-fixture.py`
- `bash scripts/verify-capability.sh`
- `bash scripts/verify-falsification-loop.sh`
- `bash scripts/verify-fix-summary-regressions.sh --manifest manifest/issue-201-falsifier-capability.yaml`
- `bash scripts/verify-lifecycle.sh manifest/issue-201-falsifier-capability.yaml --mode strict-p3`
- Historical only: `bash scripts/verify-d6-gate.sh --strict-p3 --manifest manifest/issue-201-falsifier-capability.yaml review-board/issue-201-falsifier-capability-D.6-final-approval.md`
