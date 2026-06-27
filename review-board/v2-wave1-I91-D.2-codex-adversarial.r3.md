---
phase: D.2
role: adversarial
family: codex
deliverable_id: v2-wave1-i91
status: completed
---

# Board F Adversarial Review - V2-I91 Comment-Aware Code-Only Gate Parser

## Verdict
Reject

The hard invariant is still broken. A real shell code occurrence can be suppressed by `--code-only`.

## Blocker

`[scripts/_lib/strip_comments.py](/Users/jonathanoh/Developer/workspaces/wt-i91-parser/scripts/_lib/strip_comments.py:158)` includes `{` in the shell hash boundary set, and `[scripts/_lib/strip_comments.py](/Users/jonathanoh/Developer/workspaces/wt-i91-parser/scripts/_lib/strip_comments.py:381)` treats a `#` after `{` as a comment leader. That misclassifies shell parameter length expansion as a comment:

```sh
echo ${#octokit}
```

That is real shell code. The gate must fire.

Reproduction:

```sh
tmp=$(mktemp -d)
repo="$tmp/repo"
git init -q "$repo"
git -C "$repo" config user.email adversarial@example.invalid
git -C "$repo" config user.name Adversarial
printf 'echo ${#octokit}\n' > "$repo/param-length.sh"
git -C "$repo" add -A
git -C "$repo" commit -qm seed

(cd "$repo" && git grep -nE 'octokit' -- param-length.sh)
(cd "$repo" && bash /Users/jonathanoh/Developer/workspaces/wt-i91-parser/scripts/grep-code-only.sh --code-only 'octokit' param-length.sh)
```

Observed:

```text
git grep:       param-length.sh:1:echo ${#octokit}   rc=0
--code-only:    no output                            rc=1
```

Expected:

```text
--code-only:    param-length.sh:1:echo ${#octokit}   rc=0
```

This is the dangerous direction: the post-filter drops a genuine code hit.

## Checks Run

Passed:

```sh
bash examples/grep-code-only-comment-aware-fixture.sh
bash scripts/verify-grep-gates.sh
```

Additional probes passed for code plus same-line comment, code plus comment elsewhere, `#` inside strings, shebangs, `--flag`, URL `//` inside a string, `/* ... */` inside a string, unterminated `/*`, heredocs, nested quotes, comment-only convenience, and no-flag byte parity against direct `git grep`.

The blocker should be fixed by recognizing `${#name}` as shell code, then adding this exact regression to the fixture.
