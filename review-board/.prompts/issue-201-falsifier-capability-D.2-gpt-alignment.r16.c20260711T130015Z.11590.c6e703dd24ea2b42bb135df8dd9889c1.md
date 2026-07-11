You are the GPT alignment code reviewer for Issue #201. Codex authored the
advisory-only falsifier capability benchmark. Review the current implementation
as written; do not edit files.

This is fresh D.2 round 16 after source closure `649e9f11` for the valid GPT
r15 findings. Focus on the boundary matrix and regressions: interleaved
eight-round raw Unicode decoding and format normalization; joined versus
hidden-word-boundary and dash-separated-token controls; strict compact
clean-control scanning under format/dash laundering; token-internal ASCII and
nonbreaking dashes versus a whitespace-dash clause boundary; affirmative
`cannot not`, `never not`, `not never`, `never`, and `without` forms versus
safe local denials; flattened `D_6` positive and false metadata; literal
ASCII scorer-owned repro commands; draft versus final adjudication gates; and
a same-route, same-score/cost/latency selector tie with different rubric maps.
Confirm the #199 local-negation and no-authority coordination behavior remains
safe, plus the prior literal compact JSON contract and malformed-loop-manifest
gates.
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
