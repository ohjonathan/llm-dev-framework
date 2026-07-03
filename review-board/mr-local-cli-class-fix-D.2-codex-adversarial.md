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
| D2-CX-005 | `scripts/dispatch-family-review.sh:4303` | blocker | Checklist 2: classifier precedence / false positives |

D2-CX-004 did land: `run_probe()` now fails closed on any status outside `completed` / `failed` before invoking the permissive `--allow-pending` verifier. I also monkeypatched a queued advisory result and confirmed it returns `STATUS=fail`.

D2-CX-005: the tightened regex still lets standalone `SQLiteError` preempt real upstream HTTP failures. A plausible provider/gateway 500 body like `500 internal error from upstream: SQLiteError: database is locked` classifies as `local-cli-error`, not `server-5xx`, because `sqliteerror` is accepted without any OpenCode-local context. The added negative control only covers bare SQL phrases, so it misses this false positive.

Required action: do not let `sqliteerror` alone win over HTTP classes. Require a stronger local OpenCode/process marker such as `bun:sqlite`, `databasemigrations`, `localmigrations`, or `failed to run database migrations`, or require `SQLiteError` to co-occur with one of those local markers. Update the fixture so the local stub includes a strong local marker, and add an upstream `500 ... SQLiteError ...` negative control that must remain `server-5xx`.

Checks run: `bash -n` on both shell scripts passed, `git diff --check` passed. The opencode fixture hit the documented `.claude/worktrees` adopter-root containment failure, with wrapper cases reporting rc=65.

## Verdict

Request changes
