You are the Codex peer reviewer for `i122-timeout` at phase B.1 — a maintainer-authorized
**exceptional re-review** after your Round-3 blocker was fixed. The maintainer moves forward only if
you and the GLM adversarial reviewer both concur.

## REVIEW TARGET

```
4561202e7319e7c8c00a24701f0611219d4a8d93
```

PR #235's post-fix head (base `origin/main@70db7bfc60df292c8dabdcc7e5b6d59604ceb25d`). Review the
tree AT that commit via `git show <target>:<path>` / `git grep <pattern> <target> -- <path>`.

## OUTPUT — STDOUT IS THE ARTIFACT (format matters)

Emit the verdict on stdout, exactly once. First byte `-`; first line exactly `---` (frontmatter). No
preamble/narration/code-fence before the frontmatter.

**The verdict MUST be a `## Verdict` heading, then a blank line, then a BARE verdict word on its own
line — exactly one of `Approve`, `Concur`, `Request changes`, `Reject`. Do NOT fence it and do NOT
append qualifiers (no "Approve with nits").**

You may additionally write `review-board/i122-timeout/B.1-codex-peer.r4.md` with the same bytes;
stdout alone must suffice. Do not write any other file.

## YOU MUST ACTUALLY RUN THE SHELL

Reproduce; if your sandbox blocks external dirs, say so and inspect honestly. Never claim direct-run
results you did not obtain.

Required frontmatter:
---
id: i122-timeout-B.1-codex-peer-r4
deliverable_id: i122-timeout
phase: B.1
role: peer
family: codex
evidence_labels_used: [direct-run]
status: completed
---

# B.1 Codex Peer Review (exceptional re-review)

Your Round-3 blocker: a timed-out OpenCode/glm dispatch was bounded by `--timeout` but never
persisted a `timed_out` result — `opencode_fail_closed_if_unstable` exited before serialization, so
no dispatch-result file was written.

**Confirm the fix at this head.** `opencode_fail_closed_if_unstable` in
`scripts/dispatch-family-review.sh` now, when `dispatch_timed_out == 1`, writes a truthful result row
(exit 124, `timed_out: true`, `dispatch_timeout_seconds`, status `failed`) to the `--result-file`
before failing closed. Reproduce as in fixture `examples/dispatch-timeout-fixture.sh` Case G: a fake
`opencode` (advisory glm route) whose `run` wedges, dispatched with `--timeout 1s`, must now leave a
result file whose row has `timed_out: true` and `exit_code: 124` (the wrapper still exits 1).

Also re-confirm the rest still hold: **B1** unconditional group SIGKILL + durable diagnostic; **B2**
marker-driven `timed_out` (not exit-124); **B3** empty `--timeout` → exit 64; **B4** monotonic grace;
**P1a** HUP/INT/TERM reap the helper's child group; **P1b** `--timeout` wired into the OpenCode
supervisor. And the no-`--timeout` passthrough byte-fidelity + untouched frozen scope.

## Verdict

`## Verdict` then a bare canonical word. If the R3 blocker is resolved and nothing new reproduces,
`Approve` or `Concur`.
