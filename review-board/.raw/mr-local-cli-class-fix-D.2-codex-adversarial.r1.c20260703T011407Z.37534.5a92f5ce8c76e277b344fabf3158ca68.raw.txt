---
phase: D.2
role: adversarial
family: codex
deliverable_id: mr-local-cli-class-fix
status: completed
---

# D.2 Correctness Review: mr-local-cli-class-fix

| id | location | severity | authority |
|---|---:|---|---|
| D2-CX-009 | `scripts/dispatch-family-review.sh:4307` | blocker | D2-CX-005/D2-CX-008 strong process-local marker invariant; adversarial checklist 2 |

## Verdict

Request changes

D2-CX-009: D2-CX-008’s required action did land for generic migration prose: `500 internal error: failed to run database migrations` now classifies as `server-5xx`. But the remaining local regex still lets an upstream 500 body containing `bun:sqlite` preempt the HTTP classifier because it runs first over combined stdout+stderr:

```text
500 internal error from upstream: at prepare (bun:sqlite:12:9)
=> local-cli-error
```

`bun:sqlite` is not intrinsically process-local to OpenCode; a provider/proxy implemented with Bun could leak that stack text in its upstream 500 body. Required action: make the local classifier require OpenCode-local provenance, for example by limiting this marker to the local stdout server-log stream or adding a stricter co-occurrence condition, and add an upstream `500 ... bun:sqlite ...` negative-control fixture that must stay `server-5xx`.

Other checks: enum spelling is synchronized, Template 02 uses `qwen3.5-397b`, `bash -n` passes for both shell scripts, `git diff --check` passes. The full fixture run hit the documented `.claude/worktrees` rc=65 containment failure.
