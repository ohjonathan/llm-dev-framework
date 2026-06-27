# B.1 Design Review (adversarial) — v2-wave1-i91

You are the **codex adversarial** B.1 reviewer. Author family = anthropic (excluded).

This is a **B.1 spec/design review** (NOT a code-line review — that was D.2). Assess whether the DESIGN of slice **v2-wave1-i91** is sound against its FROZEN Wave-0 contract and correctly/safely realizes the contract's intent.

DESIGN UNDER REVIEW:
Comment-aware code-only gate parser (strip_comments.py, 26KB) wired into grep-code-only.sh (--code-only/--strip-comments) and verify-grep-gates.sh: a gate token inside a comment is not counted, but a real code/string hit is never suppressed. Handles shell word-boundary #, ${#var} expansion, here-docs, triple-strings, POSIX-class ERE via the gate's own engine; safe-rule full-line pretest; multi-line state machine.

FROZEN CONTRACT (Wave-0, must not be altered): the gate's own ERE engine semantics; dangerous-direction proof (a real code hit must never be suppressed by a comment)

KNOWN residual (documented should-fix, not a blocker): multi-line shell strings / JS template literals (deep tokenization edge; common cases hold)

Evaluate at the DESIGN level: does the approach faithfully realize the frozen contract? Are there design-level gaps, unsafe assumptions, or missing enforcement the contract demands? Is the scope correct (no Wave-2 surface)? Do NOT re-review code style; focus on design soundness vs the contract.

Adversarial lens: try to find a DESIGN flaw — a way the design fails to honor the frozen contract, an enforcement gap, an unsafe assumption, or a scope leak. You MAY inspect files in this worktree.

Emit a verdict-shaped artifact: YAML frontmatter (phase: B.1, role: adversarial, family: codex, deliverable_id: v2-wave1-i91, status: completed), an H1 title, a brief findings table, then a `## Verdict` heading whose first non-blank line is exactly `Approve` (or `Request changes` if the design has a real blocker). Use `Approve` if the design soundly realizes the contract and the only residual is the known should-fix.
