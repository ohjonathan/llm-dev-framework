# Board F — PEER review — V2-I91 comment-aware code-only gate parser (#91)

You are the peer reviewer for the v2 Wave 1 **I91 comment-aware code-only gate parser** (#91). Author family = anthropic (excluded). The deliverable is in THIS worktree — read and run:
- `scripts/grep-code-only.sh` — opt-in comment-aware mode
- `scripts/_lib/strip_comments.py` — the comment-stripping helper
- `scripts/verify-grep-gates.sh` — the verifier
- `examples/grep-code-only-comment-aware-fixture.sh` — run it

**Board F charter:** comment/prose can NEVER suppress a genuine code-only gate hit (dangerous direction); a comment-only token isn't counted (convenience); string-literal/shebang/flag/URL count as code (when-in-doubt-count); default no-flag behavior unchanged.

**PEER lens:** Is the comment-awareness well-designed, complete, and implementable without follow-up? Is `strip_comments.py` clear and its language coverage (bash/python `#`, SQL `--`/`/* */`) coherent? Is the safe rule ("when in doubt, count it") implemented consistently so a real code hit is never dropped? Is the opt-in cleanly separated from the unchanged default? Run the fixture and confirm behavior. Focus on design quality / completeness, not hostile attacks.

Emit a verdict-shaped artifact: YAML frontmatter (phase: D.2, role: peer, family: glm, deliverable_id: v2-wave1-i91, status: completed), an H1 title, then a `## Verdict` heading whose first non-blank line is exactly one of: Approve | Request changes | Reject | Concur.
