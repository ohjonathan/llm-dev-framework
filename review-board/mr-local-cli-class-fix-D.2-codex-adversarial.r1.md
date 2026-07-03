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
| D2-CX-001 | [scripts/dispatch-family-review.sh:4296](/Users/jonathanoh/Developer/workspaces/llm-dev-framework/.claude/worktrees/infallible-wescoff-892a4a/scripts/dispatch-family-review.sh:4296) | blocker | Checklist 2: classifier precedence / false positives |
| D2-CX-002 | [templates/02-phase-dispatch-handoff.md:1222](/Users/jonathanoh/Developer/workspaces/llm-dev-framework/.claude/worktrees/infallible-wescoff-892a4a/templates/02-phase-dispatch-handoff.md:1222) | blocker | Checklist 7 + Defect 1: qwen default pin blast radius |

D2-CX-001: The `local-cli-error` regex is too broad for a class that claims a LOCAL OpenCode runtime fault before any upstream request. Bare phrases like `no such column`, `no such table`, and `database is locked` now beat 404/429/5xx/auth when they appear anywhere in combined stdout/stderr. A genuine upstream 500/404 body such as `500 internal error: database is locked` or `404 model not found: no such table...` will be emitted as `local-cli-error`, not the upstream class. Narrow the branch to OpenCode-local evidence, e.g. require `sqliteerror`/`bun:sqlite`/migration/local-migration context rather than bare SQL phrases.

D2-CX-002: Template 02 still tells operators to use the removed Qwen model: `Qwen/Qwen3-Coder-480B-A35B-Instruct` and `neuralwatt/Qwen/Qwen3-Coder-480B-A35B-Instruct` also remains at lines 1229 and 1307. That is the exact stale pin Defect 1 says no longer exists in the NeuralWatt catalog, so the handoff template can still generate failing S4a dispatches even after the probe default was changed. Update the S4a tuple/example to the served replacement and keep it synchronized with the live-probe default.

Verification run: `bash -n scripts/dispatch-family-review.sh`, `bash -n scripts/verify-family-dispatch.sh`, and `git diff --check` passed. `python3 examples/model-routing-opencode-fixture.py` failed with the documented rc=65 worktree containment behavior before wrapper classifier legs could execute.

## Verdict

Request changes

Required actions: fix D2-CX-001 by tightening the local classifier so upstream failures containing generic SQLite text cannot become `local-cli-error`; fix D2-CX-002 by removing the dead Qwen pin from Template 02’s S4a tuple/examples.
