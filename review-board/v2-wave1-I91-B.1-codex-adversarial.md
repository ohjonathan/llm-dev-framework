---
phase: B.1
role: adversarial
family: codex
deliverable_id: v2-wave1-i91
status: completed
---

# B.1 Adversarial Design Review - v2-wave1-i91

| ID | Severity | Finding | Contract impact |
|---|---:|---|---|
| B1-CX-1 | Blocker | `--code-only` uses raw `git grep -nE` as a mandatory preselector before comment stripping in [grep-code-only.sh](/Users/jonathanoh/Developer/workspaces/wt-i91-parser/scripts/grep-code-only.sh:154). That is not an over-approximation of ERE matches over stripped code regions. | Violates dangerous-direction proof for anchored or deletion-sensitive EREs. |
| B1-CX-2 | Should-fix | Multi-line shell strings / JS template literals remain the documented residual. | Non-blocking per charter. |

## Verdict

Request changes

A trailing comment can suppress a real code-region hit before `strip_comments.py` ever sees the line:

```sh
printf 'octokit_call()  # trailing note\n' > anchored.sh
pattern='octokit_call\(\)[[:space:]]*$'
```

The stripped code region is `octokit_call()  `, which matches the frozen ERE. But raw `git grep -nE "$pattern"` returns `1` on the unstripped line, so `grep-code-only.sh --code-only` also returns `1`.

That is a design flaw, not a code-style issue: post-filtering raw grep matches can only remove false positives; it cannot prove “real code hit is never suppressed” for the full ERE contract. The design needs either to run the ERE over computed code regions as the primary search surface, or to prove/use a preselector that cannot miss any stripped-code match.
