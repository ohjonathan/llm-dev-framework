You are writing an ALIGNMENT review document for the v2 Wave 1 I91 comment-aware code-only gate parser (#91). This is a pure text-generation task.

CRITICAL OUTPUT RULES (failure = rejected):
- Your reply's VERY FIRST character must be `-` (start of `---`). NOTHING before it — no preamble, no narration.
- Do NOT run any shell/bash command. Inspect by READING files only.
- Do NOT create/write/save any file. Your ENTIRE reply IS the document, streamed to stdout.

READ (file reads only):
- `scripts/grep-code-only.sh` — opt-in comment-aware mode
- `scripts/_lib/strip_comments.py` — comment-stripping helper
- `scripts/verify-grep-gates.sh` — verifier
- `examples/grep-code-only-comment-aware-fixture.sh`
- the existing `scripts/_lib/visible_text.py` (to confirm I91 added a NEW narrow helper rather than changing shared visible_text behavior)

ALIGNMENT lens — does I91 conform to its design intent + framework conventions, without collateral change?
1. **Backward-compat / no collateral change:** the DEFAULT (no-flag) behavior of `grep-code-only.sh` must be unchanged (the comment-awareness is opt-in). Confirm `scripts/_lib/visible_text.py` was NOT altered in behavior (I91 should add a narrow `strip_comments.py`, not change the shared Markdown helper).
2. **The hard invariant:** the design must guarantee comment/prose can NEVER suppress a genuine code-only gate hit (the dangerous direction). Confirm the implementation follows a "when in doubt, count it" safe rule (string-literals/shebang/flags/URLs treated as code).
3. **Convention conformance:** shell style, exit-code contract (0=hit, 1=no-hit, ≥2=error) preserved; the verifier integrates cleanly.
4. Flag any deviation from the design intent, backward-compat, or framework conventions with file:line authority.

Output ONLY the document, starting with `---`:

---
phase: D.2
role: alignment
family: gemini
deliverable_id: v2-wave1-i91
status: completed
---

# Board F Alignment Review — V2-I91 comment-aware code-only gate parser

(analysis: backward-compat + safe-rule + convention checks with file:line citations; deviations)

## Verdict

(first non-blank line EXACTLY one bare word: Approve OR Concur OR `Request changes` OR Reject)
