---
id: log_20260708_merge-pr-194-issue-191-deliverable-id-redaction
type: log
status: active
event_type: release
source: cli
branch: codex/issue-191-deliverable-id-redaction
created: 2026-07-08
---

# merge-pr-194-issue-191-deliverable-id-redaction

## Summary

Archived the issue #191 closeout after PR #194 received approval to merge. The PR contains the full lifecycle evidence through D.5, the GLM feedback follow-up for producer-side OpenCode promotion, and the manifest-bound redaction hardening for active deliverable identifiers.

## Goal

Merge PR #194 after approval and preserve a final Ontos closeout record that captures what shipped, why it is safe, and which validation signals were used.

## Changes Made

- PR #194 ships exact-token manifest identity allowances for attested-route redaction scans.
- The allowance is centralized in `route_redaction.py` and used by lifecycle verification, family-dispatch verification, and producer-side OpenCode sibling promotion in `dispatch-family-review.sh`.
- GLM feedback was addressed with a producer-gate regression and an opaque-manifest-id guard.
- Lifecycle artifacts, tracker updates, fixture receipts, and D.5 verification evidence are included on the PR branch.

## Key Decisions

- Merge with the PR branch as approved after the GLM follow-up commit.
- Keep unrelated local untracked logs/reports/prompts out of the merge.
- Let GitHub delete the remote topic branch during merge and clean the local branch afterward.

## Alternatives Considered

- Squashing the PR was avoided so the GLM follow-up remains visible as a separate corrective commit.
- Adding any further behavioral changes after approval was avoided; the final archive commit is documentation-only.

## Impacts

Real OpenCode dispatch promotion and verifier replay now agree on the same manifest-bound deliverable-id redaction behavior. A long active deliverable slug no longer blocks attested-route evidence, while unknown high-entropy values and opaque operator-supplied ids continue to fail closed.

## Testing

- `python3 -m py_compile scripts/_lib/route_redaction.py`
- `bash -n scripts/dispatch-family-review.sh`
- `bash -n scripts/verify-lifecycle.sh`
- `bash -n scripts/verify-family-dispatch.sh`
- `python3 examples/model-routing-redaction-fixture.py`
- `scripts/llm-dev verify-lifecycle --mode strict-p3 examples/lifecycle-receipt-fixtures/manifest-issue-191-long-deliverable-id.yaml`
- `bash scripts/verify-family-dispatch.sh --require-complete --intent examples/lifecycle-receipt-fixtures/fixture-issue-191-dispatch-intent.yaml --result examples/lifecycle-receipt-fixtures/fixture-issue-191-dispatch-result.yaml --manifest examples/lifecycle-receipt-fixtures/manifest-issue-191-long-deliverable-id.yaml --adopter-root /Users/jonathanoh/Developer/workspaces/llm-dev-framework`
- Clean worktree scope gate passed for the GLM follow-up branch state with 64 changed paths in scope.
