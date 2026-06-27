---
phase: D.2
role: alignment
family: gemini
deliverable_id: v2-wave1-i91
status: completed
---

# Board F Alignment Review — V2-I91 comment-aware code-only gate parser

This document reviews the alignment of the v2 Wave 1 I91 comment-aware code-only gate parser implementation against its design intent, backward compatibility requirements, and framework conventions.

## 1. Backward Compatibility & Non-Collateral Change
- **No-flag default behavior:** In [grep-code-only.sh](file:///Users/jonathanoh/Developer/workspaces/wt-i91-parser/scripts/grep-code-only.sh#L126-L134), the legacy whole-line scanning behavior is preserved exactly. If the `--code-only` (or `--strip-comments`) flag is not set, it executes the legacy `git grep` with path exclusions, preserving the v1.3 contract.
- **Shared helper isolation:** The shared Markdown helper [visible_text.py](file:///Users/jonathanoh/Developer/workspaces/wt-i91-parser/scripts/_lib/visible_text.py) has not been altered in any way. Its behavior remains completely untouched, preventing side-effects on existing documentation gate checks.
- **New narrow helper:** Comment-stripping logic is isolated inside the new [strip_comments.py](file:///Users/jonathanoh/Developer/workspaces/wt-i91-parser/scripts/_lib/strip_comments.py) post-filter.

## 2. Hard Invariant Verification ("When in doubt, count it")
- **Dangerous Direction Protection:** If a forbidden token appears in both a comment and actual code (either on the same line or different lines), the gate still fires. This is because [strip_comments.py](file:///Users/jonathanoh/Developer/workspaces/wt-i91-parser/scripts/_lib/strip_comments.py#L211-L216) re-evaluates the regex match on the extracted code region.
- **String Literals:** String literals are identified using quotes `'"\`` in [strip_comments.py](file:///Users/jonathanoh/Developer/workspaces/wt-i91-parser/scripts/_lib/strip_comments.py#L86). Inside quotes, backslash escapes are honored (lines 132-137), ensuring comment characters like `#` inside strings are treated as code.
- **Interpreter Shebangs:** Interpreter directives (e.g. `#!/usr/bin/env bash`) are explicitly preserved in [strip_comments.py](file:///Users/jonathanoh/Developer/workspaces/wt-i91-parser/scripts/_lib/strip_comments.py#L120-L121) using the `shebang_aware` flag, ensuring they are not stripped as comments.
- **Unknown File Types:** If a file has an unknown extension, [strip_comments.py](file:///Users/jonathanoh/Developer/workspaces/wt-i91-parser/scripts/_lib/strip_comments.py#L90-L93) treats it as having no known comment syntax, returning the entire line as code.
- **Parsing Robustness:** In [strip_comments.py](file:///Users/jonathanoh/Developer/workspaces/wt-i91-parser/scripts/_lib/strip_comments.py#L203-L208), if a matched line has an unexpected format (less than three `:`-separated parts), it fails toward counting by keeping the line.

## 3. Convention Conformance & Integration
- **Exit Code Contract:** The exit behavior mirrors `git grep` conventions. [grep-code-only.sh](file:///Users/jonathanoh/Developer/workspaces/wt-i91-parser/scripts/grep-code-only.sh#L152-L164) propagates `git grep` errors ($\ge 2$) or empty matches ($1$), and routes matches to the Python post-filter, which exits `0` if any non-comment match survives, `1` if all matches are comment-only, and `2` on internal errors.
- **Linter Integration:** The static gate linter [verify-grep-gates.sh](file:///Users/jonathanoh/Developer/workspaces/wt-i91-parser/scripts/verify-grep-gates.sh#L54-L60) has been updated to automatically run the behavioral fixture [grep-code-only-comment-aware-fixture.sh](file:///Users/jonathanoh/Developer/workspaces/wt-i91-parser/examples/grep-code-only-comment-aware-fixture.sh) in default mode.

## Verdict

Approve
