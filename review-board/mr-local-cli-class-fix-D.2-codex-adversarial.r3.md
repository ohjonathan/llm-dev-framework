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
| D2-CX-004 | `examples/model-routing-neuralwatt-opencode-live-probe.py:290` | blocker | Checklist 3: probe gating semantics; framework-side bad receipts must fail |

D2-CX-003 landed: failed advisory receipts now call `receipt_verifies()` before returning `advisory-warn`, and verifier rejection remains fatal.

D2-CX-004: `run_probe()` does not require a terminal result status before accepting an advisory receipt. A row with `status: queued`/`pending`/any non-terminal value and no `opencode_dispatch_failure_class` skips the local `failed`/`completed` checks, then `receipt_verifies()` runs `verify-family-dispatch.sh --allow-pending`. The verifier treats that as informational pending and returns 0, after which the probe prints PASS and `main()` exits 0. That makes a framework-side bad live receipt non-gating.

I validated the verifier side with a synthetic Qwen advisory result containing only `status: queued` and `execution_cli: opencode`; `verify-family-dispatch.sh --allow-pending` returned `VERIFY_RC=0` with `INFO non-terminal`.

Other checks: `bash -n` passed for both shell scripts; `git diff --check` passed; `python3 examples/model-routing-opencode-fixture.py` hit the documented `.claude/worktrees` containment failure before wrapper classifier assertions could run. I found no spelling drift for `local-cli-error`.

## Verdict

Request changes

Required action D2-CX-004: make the live probe fail closed on any result status other than `completed` or `failed`, or run the live receipt verifier in `--require-complete` mode so non-terminal rows cannot pass as pending.
