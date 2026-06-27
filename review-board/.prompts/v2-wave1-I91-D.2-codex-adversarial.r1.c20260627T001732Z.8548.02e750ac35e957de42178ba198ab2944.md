# Board F — ADVERSARIAL review — V2-I91 comment-aware code-only gate parser (#91)

You are the adversarial reviewer for the v2 Wave 1 **I91 comment-aware code-only gate parser** (#91). Author family = anthropic (excluded). The deliverable is in THIS worktree — read AND run:
- `scripts/grep-code-only.sh` — added an opt-in comment-aware mode (`--code-only`/`--strip-comments`)
- `scripts/_lib/strip_comments.py` — the comment-stripping helper
- `scripts/verify-grep-gates.sh` — the verifier
- `examples/grep-code-only-comment-aware-fixture.sh` — run it
- Issue context: #91 (cardinality/keyword gates collide with descriptive comments)

**Board F charter — THE one hard invariant (attack it relentlessly):**
**Comment/prose can NEVER SUPPRESS a genuine code-only gate hit (the dangerous direction).** A gate-trigger token in a comment may be ignored for counting (convenience), but if the same token appears in REAL CODE the gate MUST still fire. Try to make a real code hit DISAPPEAR by adding a comment:
1. Token in code + token in a comment on the same line → gate must still fire on the code occurrence.
2. Token in code on one line + a comment elsewhere → must still fire.
3. Edge cases that could make the stripper mis-classify CODE as a comment and drop a real hit: `#` inside a string literal, a shell `#!` shebang, `--flag` in a command (not a SQL comment), a URL `https://...` with `//`, a `/*` that isn't a real block-comment-open, an unterminated `/* ... ` block, multi-line constructs, here-docs, nested quotes. For EACH, confirm a real code hit is NOT suppressed (the safe rule is "when in doubt, COUNT it").
4. The convenience direction works too: a token ONLY in a comment is not counted (no false positive) — but never at the cost of #1-#3.
5. Does the comment-aware mode change the DEFAULT (no-flag) behavior of `grep-code-only.sh`? It must remain byte-identical without the opt-in flag.

Verify by RUNNING the fixture + crafting your own colliding inputs. A blocker MUST include a reproduction (command + observed-vs-expected). The dangerous direction (suppressing a real hit) is blocker-grade; the convenience direction failing is should-fix.

Emit a verdict-shaped artifact: YAML frontmatter (phase: D.2, role: adversarial, family: codex, deliverable_id: v2-wave1-i91, status: completed), an H1 title, then a `## Verdict` heading whose first non-blank line is exactly one of: Approve | Request changes | Reject | Concur.
