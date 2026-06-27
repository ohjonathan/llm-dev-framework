---
phase: D.2
role: alignment
family: gemini
deliverable_id: v2-wave1-i91
status: completed
---

# Board F Alignment Review — V2-I91 comment-aware code-only gate parser

This document presents the alignment review for the comment-aware code-only gate parser implementation under issue #91. The review evaluates the implementation against the four core alignment lenses: backward-compatibility, invariant safety, convention conformance, and documentation integrity.

## Analysis

### 1. Backward-Compatibility & Isolation
- **Default Behavior Unchanged:** The default (no-flag) invocation of the script remains identical to its legacy counterpart. In [scripts/grep-code-only.sh:L126-134](file:///Users/jonathanoh/Developer/workspaces/wt-i91-parser/scripts/grep-code-only.sh#L126-134), the script checks if `code_only` is false, and if so, performs a direct `exec git grep -nE` with the default path exclusions. This guarantees that existing workflows calling this helper will not experience any change in execution paths or exit codes.
- **Shared Helper Preservation:** The implementation strictly isolates the new comment-stripping parser from Markdown document validation. The shared Markdown rendered-text helper [scripts/_lib/visible_text.py](file:///Users/jonathanoh/Developer/workspaces/wt-i91-parser/scripts/_lib/visible_text.py) is completely unaltered (retaining its `v1.12.0` consolidation behavior). Comment parsing for code files is delegated entirely to a new, dedicated helper: [scripts/_lib/strip_comments.py](file:///Users/jonathanoh/Developer/workspaces/wt-i91-parser/scripts/_lib/strip_comments.py).

### 2. The Hard Invariant (Safe Rule)
The Board F charter requires that comment or prose can never suppress a genuine code hit. The post-filter implementation in [scripts/_lib/strip_comments.py](file:///Users/jonathanoh/Developer/workspaces/wt-i91-parser/scripts/_lib/strip_comments.py) strictly adheres to the "when in doubt, count it" rule to prevent false negatives (dangerous direction):
- **String and Here-Doc Preservation:** Multi-line string literal regions (Python triple quotes, Bash here-docs) are tracked across line boundaries in [scripts/_lib/strip_comments.py:L520-526](file:///Users/jonathanoh/Developer/workspaces/wt-i91-parser/scripts/_lib/strip_comments.py#L520-526) and are treated strictly as code.
- **Regex Dialect Mismatches:** If the Python `re` engine fails to compile the ERE pattern parsed by `git grep`, or fails to find a match on the full line due to dialect differences (e.g. POSIX character classes), the post-filter defaults to keeping the line ([scripts/_lib/strip_comments.py:L542-557](file:///Users/jonathanoh/Developer/workspaces/wt-i91-parser/scripts/_lib/strip_comments.py#L542-557)).
- **Unfinished Constructs:** Unclosed multi-line block comments (such as `/*` without a terminating `*/` on subsequent lines) default to keeping the matched line ([scripts/_lib/strip_comments.py:L345-351](file:///Users/jonathanoh/Developer/workspaces/wt-i91-parser/scripts/_lib/strip_comments.py#L345-351)).
- **Shebangs & Shell Syntax Boundary Safeguards:** Shebangs are preserved explicitly in [scripts/_lib/strip_comments.py:L295-296](file:///Users/jonathanoh/Developer/workspaces/wt-i91-parser/scripts/_lib/strip_comments.py#L295-296). Shell mid-word comment tokens (e.g., `allow#token`) and parameter prefix removals (`${value#token}`) are protected from false stripping by word-boundary checks in [scripts/_lib/strip_comments.py:L363-377](file:///Users/jonathanoh/Developer/workspaces/wt-i91-parser/scripts/_lib/strip_comments.py#L363-377).
- **IO Fallback:** If a target source file cannot be read from disk (binary, deleted, permission block), state precomputation gracefully yields `None` and falls back to a line-local heuristic that fails toward counting ([scripts/_lib/strip_comments.py:L414-418](file:///Users/jonathanoh/Developer/workspaces/wt-i91-parser/scripts/_lib/strip_comments.py#L414-418)).

### 3. Convention Conformance
- **Exit Code Parity:** The exit-code contract of `git grep` is preserved in the wrapper: `0` for match, `1` for no matches, and `&ge;2` for errors. In [scripts/grep-code-only.sh:L164](file:///Users/jonathanoh/Developer/workspaces/wt-i91-parser/scripts/grep-code-only.sh#L164), the wrapper exits with the status returned by the Python post-filter (which uses exit code `1` when all matched lines are filtered out as comments).
- **Linter Integration:** The linter [scripts/verify-grep-gates.sh:L54-60](file:///Users/jonathanoh/Developer/workspaces/wt-i91-parser/scripts/verify-grep-gates.sh#L54-60) hooks the behavioral fixture [examples/grep-code-only-comment-aware-fixture.sh](file:///Users/jonathanoh/Developer/workspaces/wt-i91-parser/examples/grep-code-only-comment-aware-fixture.sh) directly into default runs, confirming all parser invariants dynamically.

No deviations from design intent or coding conventions were identified.

## Verdict

Approve
