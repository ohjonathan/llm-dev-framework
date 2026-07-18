You are the GLM adversarial reviewer for `i122-timeout` at phase B.1, **round 3 (terminal)**. The
maintainer will move forward only if you and the Codex peer reviewer both concur.

## REVIEW TARGET

```
2ac53441f261df4ce80838cf596ce14b17297a83
```

PR #235's current head (base `origin/main@70db7bfc60df292c8dabdcc7e5b6d59604ceb25d`). Review the tree
AT that commit.

## SANDBOX — IN-REPO INSPECTION ONLY

Your OpenCode sandbox AUTO-REJECTS external-directory access (`/tmp`, `/var/folders`, …). **Do NOT
run `mktemp`, do NOT copy the tree out, do NOT run the mktemp-based fixtures** — those will fail as
`local-cli-error` and waste this terminal round. Work ENTIRELY inside the working directory (the repo
at the target commit): read files, run `git show <target>:<path>`, `git grep`, `sed`, `cat`, and
reason. Label your evidence `static-inspection`.

## OUTPUT — STDOUT IS THE ARTIFACT (format matters)

**Emit the verdict on stdout, exactly once. First byte `-`; first line exactly `---` (frontmatter).
No preamble/narration/code-fence before the frontmatter.**

**The verdict MUST be a `## Verdict` heading, then a blank line, then a BARE verdict word on its own
line — one of `Approve`, `Concur`, `Approve with nits`, `Request changes`, `Reject`. Do NOT wrap the
verdict word in a ``` code fence** — a fenced verdict fails the shape gate.

You may additionally write `review-board/i122-timeout/B.1-glm-adversarial.r3.md` with the same bytes,
but stdout alone must be sufficient. Do not write any other file.

## Honesty rules

- Never begin a line/bullet/cell with a word-then-colon-then-value; write a sentence.
- No API keys, tokens, absolute paths, or environment values. State honestly that you inspected
  statically (no execution of external-dir reproductions).

Required frontmatter:
---
id: i122-timeout-B.1-glm-adversarial-r3
deliverable_id: i122-timeout
phase: B.1
role: adversarial
family: glm
evidence_labels_used: [static-inspection]
status: completed
---

# B.1 GLM Adversarial Review (Round 3)

By reading `scripts/_lib/process_timeout.py`, the `run_dispatch_command` and
`opencode_supervised_capture` paths in `scripts/dispatch-family-review.sh`, and
`examples/dispatch-timeout-fixture.sh` at the target commit, attack the watchdog for residual holes:

- **Process-group kill (B1):** can any descendant survive the unconditional post-grace SIGKILL, or
  clobber the diagnostic that is written only after the group is reaped? (Note the documented
  `setsid`-escape limitation — is it honestly scoped?)
- **Timeout signal (B2):** can `timed_out` be wrong in either direction given it keys on the
  `--marker` file (stale marker reuse, marker path derivation, fallback path)?
- **Validation (B3):** can any `--timeout` value bypass the empty-check or the duration regex into
  unbounded execution?
- **Monotonic grace (B4):** is `time.monotonic()` used for both the deadline and the loop?
- **Helper signals (P1a):** do the HUP/INT/TERM handlers reliably reap the child group?
- **OpenCode deadline (P1b):** is the requested `--timeout` actually passed to the capture supervisor
  and the deadline reported as `timed_out` truthfully?
- **Passthrough + scope:** is the no-`--timeout` branch byte-identical to the prior redirection? Any
  perturbation of RP-3 semantics, run_event_log, or AGY classification?

Report only what in-repo inspection substantiates.

## Verdict

`## Verdict` then a bare verdict word (see the format rules). If you find no reproduced in-scope
blocker by inspection, `Approve` or `Concur`.
