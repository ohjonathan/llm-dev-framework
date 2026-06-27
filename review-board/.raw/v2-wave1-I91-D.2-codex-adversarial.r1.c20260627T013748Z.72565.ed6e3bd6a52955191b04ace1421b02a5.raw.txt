---
phase: D.2
role: adversarial
family: codex
deliverable_id: v2-wave1-i91
status: completed
---

# Board F Adversarial Review: I91 Comment-Aware Gate Parser

## Verdict

Request changes

**Blocker:** comment stripping can suppress real code hits inside ordinary multi-line string literals.

At [scripts/_lib/strip_comments.py](/Users/jonathanoh/Developer/workspaces/wt-i91-parser/scripts/_lib/strip_comments.py:318), quote state is line-local. The multi-line precompute path at [scripts/_lib/strip_comments.py](/Users/jonathanoh/Developer/workspaces/wt-i91-parser/scripts/_lib/strip_comments.py:437) tracks Python triples, shell here-docs, and C/SQL block comments, but not shell multi-line single/double quotes or JavaScript template literals. As a result, real string content on later physical lines can be misread as comments and dropped.

Reproduction I ran:

```bash
bash examples/grep-code-only-comment-aware-fixture.sh
bash scripts/verify-grep-gates.sh
```

Both passed. Then this custom matrix found the blocker:

```text
FAIL MULTILINE-SHELL-STRING       expected=0 observed=1 output=<empty>
FAIL JS-TEMPLATE-URL              expected=0 observed=1 output=<empty>
FAIL JS-TEMPLATE-BLOCK-MARKER     expected=0 observed=1 output=<empty>
```

The failing inputs were:

```sh
msg='
# octokit inside a real multiline shell string
'
```

```js
const url = `
https://example.invalid/octokit
`;
```

```js
const text = `
/* octokit inside a real template string */
`;
```

Expected: `--code-only octokit <file>` returns `0` and reports the matching line, because these are real string literals and the fixture already defines string literal occurrences as code.

Observed: return code `1`, empty output. That is the dangerous direction: a real code/string hit disappears.

Other checks passed: same-line code+comment, code line plus comment elsewhere, `#` inside one-line string, shebang token, `--flag` command usage, one-line URL string, `/*` inside one-line string, unterminated `/*`, here-doc body, comment-only convenience, and default no-flag byte-identical behavior against direct `git grep`.

Fix direction: carry conservative multi-line string/template state for supported languages, or fail toward counting whenever an unmatched quote/backtick could make the next matched line string content.
