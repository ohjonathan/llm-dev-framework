---
phase: D.2
role: adversarial
family: codex
deliverable_id: mr-local-cli-class-fix
status: completed
---

# mr-local-cli-class-fix D.2 Review

| id | location file:line | severity | authority |
|---|---:|---|---|
| D2-CX-003 | [examples/model-routing-neuralwatt-opencode-live-probe.py:295](/Users/jonathanoh/Developer/workspaces/llm-dev-framework/.claude/worktrees/infallible-wescoff-892a4a/examples/model-routing-neuralwatt-opencode-live-probe.py:295) | blocker | Checklist 3: probe gating semantics; brief contract that framework-side violations fail |

Round-1 fixes landed: the classifier no longer matches bare SQL phrases, the negative-control SQL-body 500 case is present, and Template 02 no longer recommends the retired Qwen pin as the active S4a tuple/example.

D2-CX-003: advisory failed receipts return `advisory-warn` before the verifier runs. A failed advisory row with any valid `opencode_dispatch_failure_class` bypasses verifier checks that still apply to failed OpenCode advisory receipts, such as route metadata, endpoint audit, artifact failure shape, and model-lineage checks in [scripts/verify-family-dispatch.sh:3216](/Users/jonathanoh/Developer/workspaces/llm-dev-framework/.claude/worktrees/infallible-wescoff-892a4a/scripts/verify-family-dispatch.sh:3216). I validated this with a synthetic failed Qwen receipt carrying `server-5xx` plus invalid `model_used: glm-5.2`: the verifier rejects it, but the probe branch would return non-gating before invoking the verifier.

## Verdict

Request changes

Required action: before softening an advisory `status: failed` result to `advisory-warn`, run `verify-family-dispatch.sh` against the receipt and return `fail` on verifier rejection. Keep provider-side failures non-gating only after the failed receipt itself has passed framework validation.

Verification run: `bash -n` on both shell scripts passed, `git diff --check` passed, direct classifier probes classify local SQLiteError as `local-cli-error` and SQL-body upstream 500 as `server-5xx`. The fixture run hit the documented `.claude/worktrees` containment failure.
