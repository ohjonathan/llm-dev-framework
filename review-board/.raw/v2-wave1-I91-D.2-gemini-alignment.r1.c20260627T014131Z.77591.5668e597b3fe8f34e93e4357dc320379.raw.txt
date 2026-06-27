---
phase: D.2
role: alignment
family: gemini
deliverable_id: v2-wave1-i91
status: completed
---

# Board F Alignment Review — V2-I91 comment-aware code-only gate parser

This review evaluates the alignment of the Wave 1 I91 comment-aware code-only gate parser implementation with the design intent, backward compatibility requirements, safety invariants, and framework conventions of the LLM developer framework.

## 1. Backward Compatibility & Isolation of Collateral Change

* **Opt-in Comment-Awareness**: The default behavior of [grep-code-only.sh](file:///Users/jonathanoh/Developer/workspaces/wt-i91-parser/scripts/grep-code-only.sh) is strictly preserved. If neither `--code-only` nor `--strip-comments` is passed as an option, the script defaults to the legacy whole-line matching behavior. This is implemented via an explicit legacy check at lines [L126-134](file:///Users/jonathanoh/Developer/workspaces/wt-i91-parser/scripts/grep-code-only.sh#L126-L134) which executes `git grep` directly, ensuring exact compatibility with previous versions:
  ```bash
  if [[ "$code_only" -eq 0 ]]; then
    if [[ ${#extra_paths[@]} -eq 0 ]]; then
      exec git grep -nE "$pattern" -- "${exclusions[@]}"
    else
      exec git grep -nE "$pattern" -- "${extra_paths[@]}" "${exclusions[@]}"
    fi
  fi
  ```
* **No Collateral Shared Behavior Modification**: The shared Markdown text-rendering helper [visible_text.py](file:///Users/jonathanoh/Developer/workspaces/wt-i91-parser/scripts/_lib/visible_text.py) remains entirely unaltered (matching line-for-line and byte-for-byte with the main branch). I91 correctly isolates the comment-stripping logic within a new narrow helper module, [strip_comments.py](file:///Users/jonathanoh/Developer/workspaces/wt-i91-parser/scripts/_lib/strip_comments.py), without risk of breaking other Markdown parser dependencies.

## 2. Hard Invariant Verification ("Fail-Safe" toward Counting)

The Board F charter requires that comment/prose stripping must never suppress a genuine code-level gate hit (the "dangerous direction"). The implementation enforces this safe rule through several mechanisms:

* **String Literal Protection**: Any string literal is treated as code. Inside [find_code_region](file:///Users/jonathanoh/Developer/workspaces/wt-i91-parser/scripts/_lib/strip_comments.py#L272) (lines [L329-347](file:///Users/jonathanoh/Developer/workspaces/wt-i91-parser/scripts/_lib/strip_comments.py#L329-L347)), single-line quotes are scanned. Inside string regions, any potential comment character (like `#` or `--`) is emitted to the output code region, meaning it is kept. Furthermore, multi-line string regions (Python triple-quoted strings and shell here-docs) are scanned top-to-bottom across the physical file by [precompute_line_states](file:///Users/jonathanoh/Developer/workspaces/wt-i91-parser/scripts/_lib/strip_comments.py#L437) (lines [L437-496](file:///Users/jonathanoh/Developer/workspaces/wt-i91-parser/scripts/_lib/strip_comments.py#L437-L496)). If a match resides within such a region, the line is preserved immediately in `main` at line [L615](file:///Users/jonathanoh/Developer/workspaces/wt-i91-parser/scripts/_lib/strip_comments.py#L615).
* **Shebang Handling**: Interpreter directive lines starting with `#!` in shell/Python are explicitly skipped from comment stripping at lines [L310-313](file:///Users/jonathanoh/Developer/workspaces/wt-i91-parser/scripts/_lib/strip_comments.py#L310-L313), meaning they always count as code.
* **Mid-Word Comment Guarding & Shell Parameter Expansion**: Mid-word `#` characters are prevented from acting as comment leaders using a boundary set check at lines [L404-425](file:///Users/jonathanoh/Developer/workspaces/wt-i91-parser/scripts/_lib/strip_comments.py#L404-L425). Shell parameter expansions such as `${#var}` (length operator) and `${var#pat}` (prefix strip) are protected using a brace depth counter at lines [L353-365](file:///Users/jonathanoh/Developer/workspaces/wt-i91-parser/scripts/_lib/strip_comments.py#L353-L365); while `param_depth > 0`, hash characters are treated as code.
* **Regex Engine Parity**: The code-region re-test is executed using the exact same engine the gate fires under—POSIX ERE via `grep -E` (invoked via [ere_matches](file:///Users/jonathanoh/Developer/workspaces/wt-i91-parser/scripts/_lib/strip_comments.py#L514)). Re-testing with `grep -E` rather than Python's `re` prevents dialect mismatches (such as different behaviors for POSIX classes like `[[:space:]]`) from erroneously dropping a match.
* **Error Fallback**: If the `grep -E` subprocess fails or is unavailable, or if any disk read errors occur while parsing line states, the logic defaults to keeping the line (lines [L639-641](file:///Users/jonathanoh/Developer/workspaces/wt-i91-parser/scripts/_lib/strip_comments.py#L639-L641)).

## 3. Convention Conformance & Framework Integration

* **Exit Code Contract**: The exit status behavior mirrors `git grep` exactly (0 for hits, 1 for no hits, >=2 for errors). If all matching lines were comment-only, [strip_comments.py](file:///Users/jonathanoh/Developer/workspaces/wt-i91-parser/scripts/_lib/strip_comments.py) exits with 1 (preserved via [grep-code-only.sh](file:///Users/jonathanoh/Developer/workspaces/wt-i91-parser/scripts/grep-code-only.sh#L169)).
* **Linter and Test Suite Integration**: The verifier [verify-grep-gates.sh](file:///Users/jonathanoh/Developer/workspaces/wt-i91-parser/scripts/verify-grep-gates.sh) integrates the new behavior cleanly:
  * It runs [grep-code-only-comment-aware-fixture.sh](file:///Users/jonathanoh/Developer/workspaces/wt-i91-parser/examples/grep-code-only-comment-aware-fixture.sh) at lines [L54-60](file:///Users/jonathanoh/Developer/workspaces/wt-i91-parser/scripts/verify-grep-gates.sh#L54-L60) to test these invariants dynamically during static checks.
  * It updates the linter at line [L397](file:///Users/jonathanoh/Developer/workspaces/wt-i91-parser/scripts/verify-grep-gates.sh#L397) to allow commands calling `grep-code-only.sh` to bypass raw grep rules.

No deviations from the design specification or framework conventions were found.

## Verdict

Approve
