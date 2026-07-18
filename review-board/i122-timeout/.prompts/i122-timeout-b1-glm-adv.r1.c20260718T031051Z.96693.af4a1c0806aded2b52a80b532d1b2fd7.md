You are the GLM adversarial reviewer for `i122-timeout` at phase B.1, **round 1** — one fresh
coordinated strict three-seat board (Board C, dispatch behavior). Attack the implemented diff; try
to make it fail.

## REVIEW TARGET — review THIS commit, not the current HEAD

```
c4e07790280dc2ea4e543e5b6b9e3b128c0ff337
```

PR #235 head (base `origin/main@70db7bfc60df292c8dabdcc7e5b6d59604ceb25d`). Review the tree AT that
commit via `git show <target>:<path>` / `git grep <pattern> <target> -- <path>`. Do NOT review
post-target edits.

## OUTPUT — STDOUT IS THE ARTIFACT

**Emit the verdict on stdout. The first byte must be `-`; the first line exactly `---` (frontmatter).**
No narration, preamble, or code fence before/after. Anything before the frontmatter invalidates the
dispatch.

## YOU MUST ACTUALLY RUN THE SHELL

Execute repository commands; reproduce attacks in throwaway `mktemp` repos. macOS has **no GNU
`timeout(1)`** — do not use it. If your shell fails, be honest and NON-APPROVING (`static-inspection`
+ `Request changes`/`Reject`). Never claim direct-run results you did not obtain.

## Redaction and honesty rules (violating these fails the dispatch)

- Never begin a line/bullet/cell with a word-then-colon-then-value. Write a sentence.
- No API keys, tokens, absolute paths, or environment values. Evidence honesty is mandatory.

## Fresh, independent review — no carryover. No same-round retry; this is your one pass.

Required frontmatter:
---
id: i122-timeout-B.1-glm-adversarial-r1
deliverable_id: i122-timeout
phase: B.1
role: adversarial
family: glm
evidence_labels_used: [direct-run]
status: completed
---

# B.1 GLM Adversarial Review (Round 1)

Scope: **only issue #122's tactical dispatch-watchdog half.** Changed surface (`git show <target>
--stat`): `scripts/_lib/process_timeout.py` (new), `scripts/dispatch-family-review.sh`,
`examples/dispatch-timeout-fixture.sh` (new), `scripts/verify-all.sh`,
`examples/v1_7_1-gemini-workspace-fixture.py`, `examples/i92-stdin-detachment-fixture.sh`, plus docs.

## Attack surface — try to break each; a reproduced failure is blocker-grade

1. **Process-group escape.** Can a wedged child or descendant survive the deadline? Attack
   `start_new_session=True` + `os.killpg`: a double-fork daemon, a child that `setsid`s itself, a
   child that traps/ignores SIGTERM (does the bounded grace → SIGKILL still reap the group?), a fast
   grandchild. Build a fixture that spawns a grandchild and confirm/deny it is killed.
2. **Diagnostic durability.** Can the `process-timeout` diagnostic be lost or clobbered (a child
   still writing to the stderr fd; buffering; the append-vs-write handle ordering)? Can `exit_code`
   124 be misattributed to a non-timeout failure, or a real 124 from the child be misread as a
   timeout?
3. **Passthrough fidelity.** With no `--timeout`, does `run_dispatch_command` reproduce the prior
   `cwd/stdin/stdout/stderr` redirection **byte-for-byte** for codex, gemini, claude, and gpt? Find
   any divergence (stdin source, cwd, redirect order, symlink handling).
4. **Validation bypass.** Can an invalid/hostile `--timeout` value (`0`, negative, `1e9`, `abc`,
   `10x`, huge, unicode, injection) slip past validation into provider execution instead of failing
   `exit 64` before exec?
5. **Scope creep / collateral.** Does the diff silently perturb the OpenCode/glm supervised-capture
   path, RP-3 timeout-state semantics, `run_event_log`, the AGY `--print-timeout`/`is_agy_timeout`
   classification, or #123 wall-clock telemetry? Any of these is a scope-breach blocker.
6. **Fixture non-vacuity.** Does `examples/dispatch-timeout-fixture.sh` actually prove the kill (not
   a false PASS)? Mutate the wrapper/primitive and confirm the fixture FAILS (non-vacuous). Run
   `bash scripts/verify-all.sh`.

## Verdict

End with a single fenced verdict line — exactly one of `Approve`, `Approve with nits`,
`Request changes`, `Reject` — with each blocker tied to a file:line at the target commit and a
reproduction.
