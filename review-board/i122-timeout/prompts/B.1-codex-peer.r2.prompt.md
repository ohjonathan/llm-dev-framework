You are the Codex peer reviewer for `i122-timeout` at phase B.1, **round 2** — a re-review of the
implemented diff after the Round-1 blocker fixes.

## REVIEW TARGET — review THIS commit, not the current HEAD

```
e1a458569d95c5750bae556de0e9a8953a2155b8
```

PR #235's post-fix head (base `origin/main@70db7bfc60df292c8dabdcc7e5b6d59604ceb25d`). Review the
tree AT that commit via `git show <target>:<path>` / `git grep <pattern> <target> -- <path>`. Do NOT
review post-target edits.

## OUTPUT — STDOUT IS THE ARTIFACT

**Emit the verdict on stdout. The first byte must be `-`; the first line exactly `---` (YAML
frontmatter). Emit it EXACTLY ONCE — do not repeat the document.** No narration, preamble, or code
fence before/after — anything before the frontmatter, or a duplicated body, invalidates the dispatch.

You may additionally write `review-board/i122-timeout/B.1-codex-peer.r2.md` with the same bytes, but
**stdout alone must be sufficient**. Do not write any other file.

## YOU MUST ACTUALLY RUN THE SHELL

Execute repository commands and reproduce against the frozen tree. macOS has **no GNU `timeout(1)`** —
do not use it; build throwaway `mktemp` repos. If your shell fails, be honest and NON-APPROVING
(`static-inspection` + `Request changes`/`Reject`). Never claim direct-run results you did not obtain.

## Redaction and honesty rules (violating these fails the dispatch)

- Never begin a line/bullet/cell with a word-then-colon-then-value; write a sentence.
- No API keys, tokens, absolute paths, or environment values. Evidence honesty is mandatory.

## No same-round retry — this is your one pass.

Required frontmatter:
---
id: i122-timeout-B.1-codex-peer-r2
deliverable_id: i122-timeout
phase: B.1
role: peer
family: codex
evidence_labels_used: [direct-run]
status: completed
---

# B.1 Codex Peer Review (Round 2)

Round 1 (advisory) found three reproduced blockers; this head claims to fix all three. **Verify each
fix actually holds at the target commit, reproducing it**, then do a fresh independent review.

1. **B1 — whole-process-group kill + diagnostic durability.** `scripts/_lib/process_timeout.py`
   `terminate_group` must now SIGKILL the entire group after the bounded grace **even when the group
   leader exited first on SIGTERM** — so a SIGTERM-ignoring descendant is still reaped and cannot
   run or clobber the stderr diagnostic (the diagnostic is written only after the group is killed +
   leader reaped). Reproduce: a wedged leader whose descendant does `trap '' TERM` — confirm the
   descendant does NOT survive and `process-timeout` remains in stderr.
2. **B2 — out-of-band timeout signal.** `timed_out` must key on the `--marker` file (written ONLY on
   a deadline kill), NOT on `exit_code == 124`. Reproduce: a command that natively `exit 124` under a
   generous `--timeout` must complete WITHOUT the marker and WITHOUT `timed_out: true`.
3. **B3 — empty `--timeout` rejected.** A trailing `--timeout` with no value (and `--timeout ''`)
   must `exit 64` before any provider execution, never a silent unbounded run.

Also confirm: the no-`--timeout` passthrough is still byte-for-byte the prior behavior for
codex/gemini/claude/gpt; result fields are additive; and the frozen scope (RP-3 semantics,
run_event_log, AGY `--print-timeout` classification, #123 telemetry) is untouched. Run
`examples/dispatch-timeout-fixture.sh` and `bash scripts/verify-all.sh`.

## Verdict

End with a single fenced verdict line — exactly one of `Approve`, `Approve with nits`,
`Request changes`, `Reject` — each remaining blocker tied to a file:line at the target commit with a
reproduction.
