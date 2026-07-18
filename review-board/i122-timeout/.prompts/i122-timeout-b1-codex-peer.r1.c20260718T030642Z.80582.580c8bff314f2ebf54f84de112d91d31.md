You are the Codex peer reviewer for `i122-timeout` at phase B.1, **round 1** — one fresh
coordinated strict three-seat board (Board C, dispatch behavior). Its outcome recommends whether
the implemented diff is sound.

## REVIEW TARGET — review THIS commit, not the current HEAD

```
c4e07790280dc2ea4e543e5b6b9e3b128c0ff337
```

This is PR #235's head (base `origin/main@70db7bfc60df292c8dabdcc7e5b6d59604ceb25d`). The worktree
tip may be later. **Review the tree AT that commit**, using `git show <target>:<path>` and
commit-scoped `git grep <pattern> <target> -- <path>`. Do NOT review post-target edits.

## OUTPUT — STDOUT IS THE ARTIFACT

**Emit the verdict artifact on stdout. Do not rely on writing a file.**

**The first byte of your output must be `-`.** Your first line must be exactly `---` — the YAML
frontmatter block. No narration, no preamble, no "I will …" line, no code fence, nothing before or
after. Anything before the frontmatter invalidates the dispatch.

## YOU MUST ACTUALLY RUN THE SHELL

- **Execute repository commands and inspect the frozen tree directly.** This prompt is a summary,
  not evidence. Do not approve on the strength of this text.
- macOS has **no GNU `timeout(1)`** — do not use it. Build throwaway repos under `mktemp` to
  reproduce behavior.
- **If your shell fails, be honest and NON-APPROVING**: label evidence `static-inspection` and
  return `Request changes` or `Reject` on evidence grounds. Never claim direct-run results you did
  not obtain.

## Redaction and honesty rules (violating these fails the dispatch)

- Never begin a line, bullet, or table cell with a word followed by a colon and a value. Write a
  sentence instead.
- Do not paste API keys, bearer tokens, absolute filesystem paths, or environment values.
- Evidence honesty is mandatory.

## Fresh, independent review — no carryover

Judge the diff on its own. No prior board or approval exists for this slice; there is no same-round
retry — this is your one pass.

Required frontmatter:
---
id: i122-timeout-B.1-codex-peer-r1
deliverable_id: i122-timeout
phase: B.1
role: peer
family: codex
evidence_labels_used: [direct-run]
status: completed
---

# B.1 Codex Peer Review (Round 1)

This reviews **only issue #122's tactical dispatch-watchdog half** as implemented in the diff at the
target commit. The changed surface (verify with `git show <target> --stat`):

- `scripts/_lib/process_timeout.py` (new) — macOS-safe process-group timeout runner.
- `scripts/dispatch-family-review.sh` — new wrapper-owned `--timeout`, duration validation, a shared
  `run_dispatch_command` helper, and `timed_out`/`dispatch_timeout_seconds` result reporting.
- `examples/dispatch-timeout-fixture.sh` (new) + registration in `scripts/verify-all.sh`.
- `examples/v1_7_1-gemini-workspace-fixture.py`, `examples/i92-stdin-detachment-fixture.sh` — sibling
  fixtures updated to track the exec refactor.
- `docs/` control-history only (roadmap row + log).

## What the change claims — verify all of it at the target commit

1. **`process_timeout.py` primitive.** Runs a command in its own session
   (`subprocess.Popen(..., start_new_session=True)`); on `--timeout-seconds` it `os.killpg`s the
   whole group with SIGTERM, waits a bounded grace (~2s), then SIGKILL; returns **124**. Verify the
   diagnostic (`process-timeout: …`) is durably written and cannot be clobbered. Verify it needs no
   GNU `timeout(1)` and is POSIX-portable. Attack: can a descendant escape the group kill? Is the
   fd/handle discipline sound?
2. **Wrapper `--timeout`.** Parses `s`/`m`/`h`/bare-seconds durations and **validates before any
   provider execution** — an invalid value must exit **64** with a diagnostic and never reach a
   dispatch. Confirm.
3. **`run_dispatch_command` helper.** Routes the four direct-exec families (codex, gemini, claude,
   gpt) through `process_timeout.py` when `--timeout` is set, and is a **byte-for-byte passthrough**
   of the prior `cwd/stdin/stdout/stderr` redirection when it is not. The OpenCode/glm path keeps its
   own supervisor. Verify the no-`--timeout` path is unchanged (diff the pre/post exec forms). Attack
   divergences in stdin/cwd handling per family.
4. **Truthful reporting.** The dispatch-result row records `exit_code: 124`, `timed_out: true`, and
   `dispatch_timeout_seconds` — emitted **only** when `--timeout` is set, so legacy result shapes
   stay byte-compatible. Confirm additivity.
5. **Fixture.** `examples/dispatch-timeout-fixture.sh` is deterministic, local, no live provider. It
   must prove: whole process-group kill (grandchild marker never appears), `exit_code 124`,
   `timed_out: true`, `dispatch_timeout_seconds == 1.0`, and the surviving `process-timeout`
   diagnostic. **Run it.** Also run `bash scripts/verify-all.sh` (expect PASS; env skips: shellcheck
   unavailable, opt-in NeuralWatt probe).
6. **Frozen scope respected.** Confirm the diff does NOT reopen RP-3 `estimated_duration`/
   timeout-state semantics, change `run_event_log` transitions/schemas, alter the AGY
   `--print-timeout`/`is_agy_timeout` classification, or implement #123 wall-clock telemetry
   (`duration_seconds`). A scope breach is blocker-grade.

## Verdict

End with a single fenced verdict line the meta-consolidator can parse, exactly one of:
`Approve`, `Approve with nits`, `Request changes`, or `Reject`, with blocker-grade findings called
out explicitly and each tied to a file:line at the target commit and (where claimed) a reproduction.
