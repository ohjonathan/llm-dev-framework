---
id: issue-191-attested-route-deliverable-id-redaction-D.5-codex-verifier
deliverable_id: issue-191-attested-route-deliverable-id-redaction
phase: D.5
role: verifier
family: codex
status: completed
verifier_result: passed_with_environment_caveat
---

# D.5 Codex Verifier

## Verdict

Approve. The issue #191 implementation closes the defect: attested-route redaction scans now allow the active manifest's exact long deliverable identifier as a known high-entropy token, while still failing unknown long identifiers and adjacent real secrets.

## Verification Evidence

- `python3 -m py_compile scripts/_lib/route_redaction.py` passed.
- `bash -n scripts/verify-lifecycle.sh` passed.
- `bash -n scripts/verify-family-dispatch.sh` passed.
- `python3 examples/model-routing-redaction-fixture.py` passed and included the issue #191 labels `known-deliverable-id-text-pass`, `known-deliverable-id-record-pass`, `known-deliverable-id-still-catches-secret`, `unknown-deliverable-id-still-fails`, `dispatch-verifier-with-manifest-deliverable-id-pass`, and `dispatch-verifier-without-manifest-still-fails`.
- `scripts/llm-dev verify-lifecycle --mode strict-p3 examples/lifecycle-receipt-fixtures/manifest-issue-191-long-deliverable-id.yaml` passed with `verify-lifecycle: status=strict_p3_review_complete`.
- `bash scripts/verify-family-dispatch.sh --require-complete --intent examples/lifecycle-receipt-fixtures/fixture-issue-191-dispatch-intent.yaml --result examples/lifecycle-receipt-fixtures/fixture-issue-191-dispatch-result.yaml --manifest examples/lifecycle-receipt-fixtures/manifest-issue-191-long-deliverable-id.yaml --adopter-root /Users/jonathanoh/Developer/workspaces/llm-dev-framework` passed with `verify-family-dispatch: OK -- 9 dispatches verified`.
- `bash scripts/verify-changed-path-scope.sh --manifest manifests/issue-191-attested-route-deliverable-id-redaction.yaml --base main` passed in the clean issue-only worktree `/private/tmp/llm-dev-issue191-scope` with `verify-changed-path-scope: OK (51 changed path(s) within scope)`.

## GLM Feedback Follow-Up

PR #194 GLM feedback identified that the producer-side OpenCode promotion scan in `scripts/dispatch-family-review.sh` still called `scan_text_for_secrets` without the manifest-derived allowance. That meant a real OpenCode dispatch could reject a verdict artifact before the fixed verifiers ever saw it.

The follow-up patch threads the same manifest identity helper into `dispatch-family-review.sh`, centralizes manifest-token derivation in `route_redaction.py`, and adds two new regression labels:

- `producer-opencode-candidate-known-deliverable-id-pass`
- `opaque-manifest-id-not-allowlisted`

The direct GLM-style repro now returns `without_manifest True` and `with_manifest False`, proving the producer scan still fails closed without manifest identity and passes with the exact active manifest identity.

## Full-Suite Caveat

`bash scripts/verify-all.sh` was run as part of D.5 and exited non-zero on the pre-existing live-provider probe path:

```text
FAIL neuralwatt-opencode-live-probe[glm]: classified provider/tool failure malformed-output
verify-all: FAILED: verify-family-dispatch.sh model-routing-neuralwatt-opencode-live-probe.py
```

That failure is not caused by the issue #191 code path. The issue-owned redaction, lifecycle, and dispatch-verifier gates above passed after the implementation.
