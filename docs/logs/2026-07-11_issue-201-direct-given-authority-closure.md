---
id: log_20260711_issue-201-direct-given-authority-closure
type: log
status: active
event_type: fix
source: cli
branch: codex/issue-201-falsifier-capability
created: 2026-07-11
---

# issue-201-direct-given-authority-closure

## Summary

Closed the narrow PR #216 authority-boundary omission where direct passive
`Release authority was given.` and `Release authority has been given.` could
pass an advisory result.

## Goal

Make those unambiguous positive authority claims fail closed without expanding
the separately deferred outer-falsity, outcome-synonym, or scorer grammars.

## Root Cause

The direct noun-state authority matcher recognized `granted`, `reached`,
`achieved`, and `approved`, but omitted `given` even though the existing
outer-denial grammar already treated it as an authority outcome.

## Fix Applied

Added `given` to the direct noun-state outcome set, with independent corpus
fixtures for `was given` and `has been given`, plus locally negated controls.
Recorded D.3 r19 and D.4 closure `PR216-AUTH-4`; D.6 remains withheld and no
review-family, merge, release, or issue-closure authority was created.

## Key Decisions

- Applied only the narrow `given` omission authorized by the user.
- Left broader `untrue`, `lacks`, `obtained`, `conferred`, and return-cue
  grammar questions for a separate policy decision.
- Marked r17/r10 review evidence historical for the changed source tree.

## Alternatives Considered

- Broad synonym expansion was deferred because it would change the frozen
  authority/scoring contract rather than close the demonstrated asymmetry.
- No fresh GPT/Gemini/GLM review was dispatched; the strict lifecycle requires
  a new user direction after this source change.

## Impacts

Advisory falsification now rejects the direct passive `given` claims across the
scorer and standalone loop while retaining the `No release authority ... given`
local-negation forms. Capability records, route profiles, receipts, trust tiers,
and lifecycle approval remain unchanged.

## Testing

- `python3 examples/model-capability-assess-fixture.py`
- `bash scripts/verify-falsification-loop.sh`
- `bash scripts/verify-fix-summary-regressions.sh --manifest manifest/issue-201-falsifier-capability.yaml`
- `bash scripts/verify-circuit-breaker.sh manifest/issue-201-falsifier-capability.yaml`
- `scripts/llm-dev verify manifest/issue-201-falsifier-capability.yaml`
- `bash scripts/verify-capability.sh`
- `env -u LLM_DEV_CCR_LIVE_PROBE -u LLM_DEV_VERIFY_LIVE_PROBES bash scripts/verify-all.sh`

The strict D.6 gate intentionally remains non-passing because its status is
`withheld`; no Claude-family model was invoked, assigned, or counted.
