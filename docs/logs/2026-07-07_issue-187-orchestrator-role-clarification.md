---
id: log_20260707_issue-187-orchestrator-role-clarification
type: log
status: active
event_type: fix
source: codex
branch: codex/issue-187-orchestrator-lifecycle
created: 2026-07-07
---

# issue-187-orchestrator-role-clarification

## Summary

Clarified issue #187 across the framework, meta-orchestrator role spec,
kickoff handoff template, playbook checklist, and handoff verifier fixtures:
a one-shot implementation-orchestrator handoff delegates the full slice
lifecycle by default, while Meta remains a control-plane role unless explicit
handoffs say otherwise.

## Goal

Run the full llm-dev-framework lifecycle for GitHub issue #187 and prepare a
scoped PR that resolves the orchestrator-role ambiguity exposed by Phase 4.

## Root Cause

The prior language blurred two distinct responsibilities:
dispatching/managing lifecycle work versus occupying an independent review or
verification seat. That ambiguity made it possible to read a one-shot
implementation-orchestrator handoff as requiring Meta to run the external
strict-P3 review boards, or as allowing the implementation orchestrator's own
agent family to satisfy the external reviewer/verifier requirement.

## Fix Applied

Updated canonical docs and templates to state that the implementation
orchestrator owns authoring, deterministic validation, external board dispatch
as lifecycle dispatcher/operator, findings fixes, redispatch, receipts, and
gates by default. Added the required role split to the meta handoff checklist:
lifecycle dispatcher/operator, implementation author/fix-author, and external
review/verifier/final-approval seats.

Updated the meta handoff checker and examples so canonical handoffs now require
10 fields, with an explicit guard that the implementation orchestrator may run
external board dispatches as dispatcher, but must not count its own family as a
review/verifier seat.

## Key Decisions

- Kept Meta's responsibility framed as control-plane setup and handoff hygiene
  unless explicit delegation says otherwise.
- Treated dispatching review as distinct from serving as review/verifier/final
  approval, matching issue #187's critical distinction.
- Extended the existing handoff checker instead of adding a parallel verifier,
  so future kickoff prompts enforce the clarification automatically.

## Alternatives Considered

- A docs-only clarification without checker changes was rejected because the
  ambiguity lives in reusable handoff output, not only prose.
- A larger role-taxonomy rewrite was deferred because issue #187 needs a narrow
  lifecycle ownership clarification and guardrail.

## Impacts

Meta-orchestrator handoffs now fail validation if they omit lifecycle ownership
and role-seat separation. Existing canonical fixtures were updated to the
10-field shape, while historical/template-only "mini" references were left
unchanged because they are not live STOPPED FOR MINI BOARD instructions.

## Testing

- `bash scripts/check-meta-orchestrator-handoff.sh examples/meta-orchestrator-handoff/good-full-checklist.md`
  passed with 10/10 fields.
- `bash scripts/check-meta-orchestrator-handoff.sh examples/meta-orchestrator-handoff/bad-no-fallback-continuation.md`
  failed as expected, missing fields 5,6,7,8,9,10.
- `python3 examples/v1_10_3-pr160-hardening-fixture.py` passed.
- `git diff --check` passed.
- `env -u NEURALWATT_BASE_URL -u NEURALWATT_API_KEY -u NEURALWATT_PROBE_FAMILY -u NEURALWATT_MODEL_ID -u NEURALWATT_GLM_MODEL_ID -u NEURALWATT_QWEN_MODEL_ID bash scripts/verify-all.sh`
  passed.
- The credentialed/local Neuralwatt live probe remained external-state
  sensitive in this environment: one full run reported malformed output and a
  direct isolated probe hung until interrupted.
