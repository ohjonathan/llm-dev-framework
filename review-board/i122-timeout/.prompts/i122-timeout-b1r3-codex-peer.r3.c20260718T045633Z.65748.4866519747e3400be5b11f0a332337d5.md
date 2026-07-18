You are the Codex peer reviewer for `i122-timeout` at phase B.1, **round 3 (terminal)** — a final
re-review after all prior findings were fixed. The maintainer will move forward only if you and the
GLM adversarial reviewer both concur.

## REVIEW TARGET — review THIS commit, not the current HEAD

```
2ac53441f261df4ce80838cf596ce14b17297a83
```

PR #235's current head (base `origin/main@70db7bfc60df292c8dabdcc7e5b6d59604ceb25d`). Review the tree
AT that commit via `git show <target>:<path>` / `git grep <pattern> <target> -- <path>`.

## OUTPUT — STDOUT IS THE ARTIFACT (read the format rules carefully)

**Emit the verdict artifact on stdout, exactly once. First byte `-`; first line exactly `---`
(YAML frontmatter). No preamble/narration/code-fence before the frontmatter.**

**The verdict MUST be a `## Verdict` heading followed (after a blank line) by a BARE verdict word on
its own line — one of `Approve`, `Concur`, `Approve with nits`, `Request changes`, `Reject`. Do NOT
wrap the verdict word in a code fence (```).** A fenced verdict fails the shape gate and wastes this
terminal round. Example:

```
## Verdict

Concur
```

(emit that WITHOUT the surrounding ``` — the fence here is only illustrative.)

You may additionally write `review-board/i122-timeout/B.1-codex-peer.r3.md` with the same bytes, but
stdout alone must be sufficient. Do not write any other file.

## YOU MUST ACTUALLY RUN THE SHELL

Inspect the frozen tree and reproduce what you can. The fixture uses `mktemp`; if your sandbox
blocks external directories, say so plainly and fall back to honest inspection — never claim
direct-run results you did not obtain.

## Redaction and honesty rules

- Never begin a line/bullet/cell with a word-then-colon-then-value; write a sentence.
- No API keys, tokens, absolute paths, or environment values.

Required frontmatter:
---
id: i122-timeout-B.1-codex-peer-r3
deliverable_id: i122-timeout
phase: B.1
role: peer
family: codex
evidence_labels_used: [direct-run]
status: completed
---

# B.1 Codex Peer Review (Round 3)

All six previously-found blockers are claimed fixed at this head. **Verify each is resolved**; only a
genuinely reproduced, in-scope, blocker-grade defect should block. Confirm:

- **B1** `scripts/_lib/process_timeout.py` — after the bounded grace the WHOLE process group is
  SIGKILLed unconditionally (even if the leader already exited), so a SIGTERM-ignoring descendant is
  reaped; the `process-timeout` diagnostic is written only after the group is killed + leader reaped.
- **B2** `timed_out` keys on the out-of-band `--marker` file, NOT `exit_code == 124` (a provider's
  own 124 is not mislabelled).
- **B3** a trailing/empty `--timeout` exits 64 before any provider execution.
- **B4** the grace deadline uses `time.monotonic()` (backward wall-clock step cannot prolong it).
- **P1a** `process_timeout.py` traps HUP/INT/TERM and reaps its child group before exiting, so
  signalling the helper cannot orphan the isolated child.
- **P1b** the OpenCode/glm route wires the requested `--timeout` into the capture supervisor (not the
  3600 s default) and reports a truthful `timed_out` on the supervisor deadline.

Also confirm the no-`--timeout` passthrough is byte-for-byte the prior behavior for codex/gemini/
claude/gpt, result fields are additive, and the frozen scope (RP-3 semantics, run_event_log, AGY
classification, #123 telemetry) is untouched.

## Verdict

`## Verdict` then a bare verdict word (see the format rules above). If the fixes hold and you find no
reproduced in-scope blocker, `Approve` or `Concur`.
