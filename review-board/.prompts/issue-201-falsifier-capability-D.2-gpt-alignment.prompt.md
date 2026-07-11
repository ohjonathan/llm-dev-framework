You are the GPT alignment code reviewer for Issue #201. Codex authored the
advisory-only falsifier capability benchmark. Review the current implementation
as written; do not edit files.

This is fresh D.2 round 17 on the PR #216 feedback closure: `e7d0c73f` and
`df1ff6cb` changed the assessor, shared authority matcher, falsification-loop
verifier, deterministic fixture, spec, and falsification corpus; `48892b00`
records that the prior review evidence is stale. Focus first on the new
boundaries: a correctness statement such as a contract that passes must not
earn seeded-defect credit; an unsafe input that passes still may; outer
falsity and “wrong to say” reversals must fail closed across scope/noun orders;
copular authority such as “Release authority is granted” must fail; every
fenced body must scan except the exact frozen request stance, while authority
text after an unchanged stance must fail. Confirm #199 local-negation and
no-authority coordination behavior remains safe. Also inspect the three
synthetic probes, exact scorer-owned repro correlation, all 100 rubric
points, non-viability caps, selection determinism, and the advisory data wall.
Also inspect the three synthetic probes, exact scorer-owned repro correlation,
all 100 rubric points, non-viability caps, selection determinism, and the
advisory data wall.

Read only these #201 surfaces:

- docs/v2/specs/issue-201-falsifier-capability-spec.md
- scripts/model-capability-assess.py
- scripts/_lib/falsification_authority.py
- examples/model-capability-assess-fixture.py
- scripts/verify-falsification-loop.sh
- examples/falsification-loop/

You may run the deterministic capability fixture, falsification corpus, and
capability verifier. Confirm no path promotes advisory output into generic
recommendations, route YAML, capability records, receipts, trust tiers,
strict-P3, D.5, D.6, or lifecycle approval. Report only reproducible findings.

The wrapper will save your final document to exactly
`review-board/issue-201-falsifier-capability-D.2-gpt-alignment.md` relative to
the repository root. Do not write or name any other artifact.

Output ONLY one F35 verdict-shaped artifact beginning with:

---
phase: D.2
role: alignment
family: gpt
deliverable_id: issue-201-falsifier-capability
status: completed
evidence_labels_used: [direct-run]
---
# Issue #201 D.2 GPT Alignment Code Review

## Findings

## Verdict

The first non-blank line under Verdict must be exactly Approve, Concur, Request
changes, or Reject. Do not claim certification, merge authority, or release
authority.
