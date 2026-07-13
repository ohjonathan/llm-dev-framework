# B.1 adversarial review — i198-readj

You are the attested GLM adversarial reviewer. Review target `75a37e3f` for
deliverable `i198-readj`. Codex is excluded. Your seat is direct-run.

## Output rules

Write the complete review only to:
`review-board/i198-readj/B.1-glm-adversarial.md`

Begin the file at byte zero with this mapping:

```markdown
---
id: i198-readj-B.1-glm-adversarial
deliverable_id: i198-readj
phase: B.1
role: adversarial
family: glm
evidence_labels_used:
  - direct-run
status: completed
---

# Adversarial Review — i198 / B.1 / GLM
```

Include literal `## Verdict`; first nonblank line is exactly `Approve`,
`Request changes`, `Reject`, or `Concur`. Emit no process narration. Do not
print the artifact to stdout. In the artifact, do not paste any token longer
than 24 characters: use short commit refs and short file labels.

## Bounded reads

Read the new spec and manifest, the kickoff, old issue-198 spec/tracker/D.6,
and the fourteen governed paths listed by the new spec. Inspect the old PR diff
`a2832fb3..ec6674b9` and maintenance delta `ec6674b9..75a37e3f` only on those
paths. Do not read review verdicts or claims packets.

## Attack surface

Attack each issue-198 invariant with bounded read-only checks:

1. exact `--print` matching versus the `--print-timeout` near miss;
2. auth-status absent versus advertised, including false broken-auth output;
3. wrapper-owned log use when advertised;
4. listener over sandbox over auth precedence and unmatched negatives;
5. auth-login advice on non-auth output;
6. recovery markers before or after the final log failure, plus fatal stream
   auth despite a recovered log;
7. canonical at-file prompt, detached stdin, and version gate;
8. direct Gemini and AGY fallback retirement.

Also attack the charter: current blob freeze, history immutability, delta
scoping, provider capability truth, and non-vacuity of tests. Run only focused
syntax/compile/fixture or Git-object commands. Do not run the full suite.

For each blocker give a short location, exact bounded command/result, attack
input, and required action. Include positive observations. If no attack
succeeds, say so plainly.

Do not change HEAD or index. Modify only the expected review file. Read it back
and verify frontmatter, H1, verdict heading, and bare verdict before exit.
