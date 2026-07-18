You are the GLM adversarial reviewer for `i122-timeout` at phase B.1 — a maintainer-authorized
**exceptional re-review**. The maintainer moves forward only if you and the Codex peer reviewer both
concur.

## REVIEW TARGET

```
4561202e7319e7c8c00a24701f0611219d4a8d93
```

PR #235's post-fix head (base `origin/main@70db7bfc60df292c8dabdcc7e5b6d59604ceb25d`).

## SANDBOX — IN-REPO INSPECTION ONLY

Your OpenCode sandbox AUTO-REJECTS external directories (`/tmp`, `/var/folders`). **Do NOT run
`mktemp`, copy the tree out, or run the mktemp-based fixtures** — they fail as `local-cli-error`.
Work ENTIRELY inside the working directory: `git show <target>:<path>`, `git grep`, `sed`, `cat`,
and reason. Label evidence `static-inspection`.

## OUTPUT — STDOUT IS THE ARTIFACT (format matters — this cost the last round)

Emit the verdict on stdout, exactly once. First byte `-`; first line exactly `---` (frontmatter). No
preamble/narration/code-fence before the frontmatter.

**The verdict MUST be a `## Verdict` heading, then a blank line, then a BARE verdict word on its own
line — EXACTLY one of these four: `Approve`, `Concur`, `Request changes`, `Reject`. Do NOT write
"Approve with nits" or any qualifier or variant, and do NOT fence it.** If you have only
non-blocking nits, the correct verdict word is `Approve` (put the nits in the body prose).

You may additionally write `review-board/i122-timeout/B.1-glm-adversarial.r4.md` with the same bytes;
stdout alone must suffice. Do not write any other file.

## Honesty rules

- Never begin a line/bullet/cell with a word-then-colon-then-value; write a sentence.
- No API keys, tokens, absolute paths, or environment values.

Required frontmatter:
---
id: i122-timeout-B.1-glm-adversarial-r4
deliverable_id: i122-timeout
phase: B.1
role: adversarial
family: glm
evidence_labels_used: [static-inspection]
status: completed
---

# B.1 GLM Adversarial Review (exceptional re-review)

By in-repo inspection of `scripts/_lib/process_timeout.py`, the `run_dispatch_command`,
`opencode_supervised_capture`, and `opencode_fail_closed_if_unstable` paths in
`scripts/dispatch-family-review.sh`, `scripts/_lib/opencode_capture.py`, and
`examples/dispatch-timeout-fixture.sh` at the target commit, re-attack the watchdog:

- **B1–B4 + P1a/P1b** for any residual hole (group-kill escape, diagnostic clobber, exit-124 vs
  marker, `--timeout` validation bypass, monotonic grace, helper-signal reap, opencode deadline
  wiring).
- **R3 fix:** `opencode_fail_closed_if_unstable` now persists a truthful `timed_out` result row
  (exit 124, `dispatch_timeout_seconds`) before failing closed — is that persistence correct, and is
  it confined to a genuine `dispatch_timed_out == 1`?
- **Passthrough + scope:** no-`--timeout` byte-fidelity; no perturbation of RP-3 semantics,
  run_event_log, or AGY classification.

Report only what in-repo inspection substantiates.

## Verdict

`## Verdict` then a bare canonical word (`Approve` | `Concur` | `Request changes` | `Reject`). If no
reproduced in-scope blocker, `Approve` or `Concur`.
