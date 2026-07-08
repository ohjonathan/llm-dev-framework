---
id: log_20260708_issue-188-glm-round2-feedback
type: log
status: active
event_type: fix
source: codex
branch: codex/issue-188-worktree-isolation
created: 2026-07-08
---

# issue-188-glm-round2-feedback

## Summary

Reviewed GLM's second PR feedback round on #192 and accepted three residual
checker gaps:

- Path equality escaped when the dedicated worktree used a `/.` suffix.
- Path equality escaped when the dedicated worktree token appeared on the line
  after the `dedicated slice worktree:` label.
- Positive-permission inversions escaped through terms such as `unnecessary`
  and `feel free to omit`.

## Root Cause

`normalize_path_token` only stripped trailing slashes, so lexically different
tokens could still denote the same checkout. `extract_first_backtick_path_after`
searched the original multi-line section while the main content checker searched
a flattened section, creating a path-comparison blind spot. The inversion regex
also still missed common "skip/omit/not needed" wording.

## Fix Applied

Key decisions:

- Flatten the section before extracting root/dedicated path tokens, matching
  `check_field_section` behavior.
- Lexically normalize path tokens by collapsing duplicate slashes, `.` path
  segments, and `..` path segments before comparing root and dedicated paths.
- Expand the Worktree Isolation inversion detector to cover `free to`,
  `feel free to`, `unnecessary`, `needless`, `redundant`, `not needed`,
  `not necessary`, and omitted/skipped variants.
- Add regression coverage for all three GLM round-2 bypass shapes.

Alternatives considered:

- Using filesystem `realpath` was rejected because handoff paths may be
  placeholders or future worktree paths that do not exist locally.
- Leaving multi-line extraction unsupported was rejected because the main
  marker engine already treats wrapped markdown as valid.

Impacts:

- `scripts/check-meta-orchestrator-handoff.sh` now handles same-directory path
  aliases and wrapped dedicated-worktree labels before accepting a one-shot
  handoff.
- `examples/v1_10_3-pr160-hardening-fixture.py` now covers 32 assertions,
  including all round-1 and round-2 GLM Worktree Isolation bypasses.

## Testing

- PASS: GLM round-2 `/.` repro now fails with shared/root equals dedicated path.
- PASS: GLM round-2 multi-line path repro now fails with shared/root equals dedicated path.
- PASS: GLM round-2 `unnecessary` / `feel free to omit` repro now fails with forbidden inversion.
- PASS: `bash scripts/check-meta-orchestrator-handoff.sh examples/meta-orchestrator-handoff/good-full-checklist.md`
- PASS: `python3 examples/v1_10_3-pr160-hardening-fixture.py`
- PASS: `bash scripts/verify-shellcheck.sh`
- PASS: `bash scripts/verify-frontmatter.sh`
- PASS: `git diff --check`
