---
phase: D.2
role: alignment
family: gemini
deliverable_id: v2-wave1-i91
status: completed
---

# Board F Alignment Review — V2-I91 comment-aware code-only gate parser

This review assesses the I91 comment-aware parser implementation against its design intent, ensuring that the hard invariant holds, backward compatibility is preserved, and framework conventions are respected.

## Analysis

### 1. Backward-Compat / No Collateral Change
* The default (no-flag) behavior of [grep-code-only.sh](file:///Users/jonathanoh/Developer/workspaces/wt-i91-parser/scripts/grep-code-only.sh) is preserved. If `--code-only` (or `--strip-comments`) is not passed, it executes legacy behavior via `exec git grep` directly ([grep-code-only.sh:L126-134](file:///Users/jonathanoh/Developer/workspaces/wt-i91-parser/scripts/grep-code-only.sh#L126-134)).
* The shared Markdown helper [visible_text.py](file:///Users/jonathanoh/Developer/workspaces/wt-i91-parser/scripts/_lib/visible_text.py) has not been modified or affected. A separate Python helper, [strip_comments.py](file:///Users/jonathanoh/Developer/workspaces/wt-i91-parser/scripts/_lib/strip_comments.py), has been added to isolate the code comment parsing logic.

### 2. The Hard Invariant ("When in doubt, count it")
* The implementation guarantees that comments or prose cannot suppress a genuine code hit.
* String literals, triple-quoted docstrings, and shell here-doc bodies are correctly treated as code/string content, not comments ([strip_comments.py:L577-580](file:///Users/jonathanoh/Developer/workspaces/wt-i91-parser/scripts/_lib/strip_comments.py#L577-580)).
* Interpreter shebangs (`#!`) are shebang-aware and treated as code ([strip_comments.py:L305-306](file:///Users/jonathanoh/Developer/workspaces/wt-i91-parser/scripts/_lib/strip_comments.py#L305-306)).
* Mid-word comment markers (e.g. `allow#octokit`) and parameter expansions (e.g. `${val#pattern}`) are treated as code, requiring a word boundary to qualify as a comment ([strip_comments.py:L373-387](file:///Users/jonathanoh/Developer/workspaces/wt-i91-parser/scripts/_lib/strip_comments.py#L373-387)).
* Backslash-escaped comment characters (e.g. `\#`) are preserved as code ([strip_comments.py:L337-341](file:///Users/jonathanoh/Developer/workspaces/wt-i91-parser/scripts/_lib/strip_comments.py#L337-341)).
* The implementation resolves the ERE-vs-Python regex dialect gap by executing the re-test on the code region using the POSIX-ERE `grep -E` command directly, protecting POSIX bracket classes like `[[:space:]]` from suppression ([strip_comments.py:L476-512](file:///Users/jonathanoh/Developer/workspaces/wt-i91-parser/scripts/_lib/strip_comments.py#L476-512)).
* Any subprocess failure, missing command, or regex compilation error during re-testing defaults to keeping the line ([strip_comments.py:L601-603](file:///Users/jonathanoh/Developer/workspaces/wt-i91-parser/scripts/_lib/strip_comments.py#L601-603)).

### 3. Convention Conformance
* The exit-code contract mirrors `git grep` (0 on match, 1 on no matches, >=2 on error), handled in [grep-code-only.sh:L157-169](file:///Users/jonathanoh/Developer/workspaces/wt-i91-parser/scripts/grep-code-only.sh#L157-169) and [strip_comments.py:L612-614](file:///Users/jonathanoh/Developer/workspaces/wt-i91-parser/scripts/_lib/strip_comments.py#L612-614).
* The regression test fixture [grep-code-only-comment-aware-fixture.sh](file:///Users/jonathanoh/Developer/workspaces/wt-i91-parser/examples/grep-code-only-comment-aware-fixture.sh) is integrated cleanly inside [verify-grep-gates.sh:L54-60](file:///Users/jonathanoh/Developer/workspaces/wt-i91-parser/scripts/verify-grep-gates.sh#L54-60).

## Deviations
* No deviations identified.

## Verdict

Approve
