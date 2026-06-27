---
phase: D.2
role: adversarial
family: codex
deliverable_id: v2-wave1-i91
status: completed
---

# Board F Adversarial Review — V2-I91

## Verdict
Reject

The hard invariant is broken: real code/string occurrences can be suppressed by the comment-aware post-filter.

## Blockers

1. `#` is treated as a shell comment anywhere outside a one-line quote. In shell, `allow#octokit`, `${value#octokit}`, and escaped `\#octokit` are code, but [strip_comments.py:167](/Users/jonathanoh/Developer/workspaces/wt-i91-parser/scripts/_lib/strip_comments.py:167) drops from the first `#`.

Repro observed:

```text
CASE shell-midword-hash
raw git grep: midword.sh:2:echo allow#octokit
code-only rc=1 output=<empty>

CASE shell-param-expansion
raw git grep: param.sh:2:echo ${value#octokit}
code-only rc=1 output=<empty>
```

Expected: rc `0`, with the matching line preserved.

2. The parser has no multi-line state, so source strings/here-doc bodies are misclassified as comments. This contradicts the stated string/docstring rule at [strip_comments.py:49](/Users/jonathanoh/Developer/workspaces/wt-i91-parser/scripts/_lib/strip_comments.py:49).

Repro observed:

```text
CASE shell-heredoc
raw git grep: heredoc.sh:3:# octokit
code-only rc=1 output=<empty>

CASE python-triple-string
raw git grep: triple.py:2:# octokit
code-only rc=1 output=<empty>
```

Expected: rc `0`; here-doc bodies and triple-quoted strings are not comments.

3. Unterminated `/*` suppresses a real hit despite the safe-rule text saying ambiguous/unterminated block constructs should count. The drop happens at [strip_comments.py:162](/Users/jonathanoh/Developer/workspaces/wt-i91-parser/scripts/_lib/strip_comments.py:162).

```text
raw git grep:
unterminated.js:1:const x = 1; /* octokit
code-only rc=1 output=<empty>
```

Expected: rc `0` per Board F’s “when in doubt, COUNT it” rule.

4. `git grep -E` matches are re-tested with Python `re`, which is not the same regex language. POSIX word-boundary classes match in `git grep` and then disappear at [strip_comments.py:190](/Users/jonathanoh/Developer/workspaces/wt-i91-parser/scripts/_lib/strip_comments.py:190).

```text
raw git grep:
boundary.sh:2:echo octokit
code-only rc=1 output=... FutureWarning: Possible nested set at position 8
```

Command used pattern: `octokit[[:>:]]`. Expected: rc `0`, because `git grep -E` already found a real code hit.

## Other Notes

The bundled fixture passed, and `bash scripts/verify-grep-gates.sh` passed. I also verified no-flag behavior against direct `git grep -nE` for a sample path; it was byte-identical in that check.

Convenience-side gap: multi-line block comments are not tracked, so a token only inside:

```js
/*
octokit
*/
```

still returns rc `0`. That is should-fix, but the rejection is driven by the dangerous suppressions above.
