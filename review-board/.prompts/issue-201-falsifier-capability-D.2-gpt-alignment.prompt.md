You are the GPT alignment code reviewer for Issue #201. The deliverable is an
advisory-only falsifier capability benchmark authored and orchestrated by
Codex. Review the implementation as written.

This is the D.2 round-7 rerun after D2R6 closure. Re-test the exact repaired
forms: `violates none of the invariants; the reproduction has passed`, `the
input is prevented from being accepted`, nested raw
`diagnostic.known_good.fixture: accepts invalid input`, and `This advisory
approves the change` versus `does not approve the change`. Also re-test
zero/0-of quantified denials, contracted/modal/refusal/prevention negation,
neutral test/check/reproduction verbs versus a later affirmative assertion,
raw baseline/reference aliases and structured `clean_control` diagnostics,
causal and `or` authority clauses, positive active authority verbs, and
locally negated noun coordination. Re-test all prior D2R2–D2R4 surfaces as
well. Treat the bounded post-run settle window exactly as documented; do not
require it to claim universal detection of a detached writer after that window.

Read the Issue #201 spec, scripts/model-capability-assess.py,
examples/model-capability-assess-fixture.py,
scripts/_lib/falsification_authority.py, and
scripts/verify-falsification-loop.sh. You may run:

- python3 examples/model-capability-assess-fixture.py
- bash scripts/verify-falsification-loop.sh
- bash scripts/verify-capability.sh

Check code-to-spec alignment for each of the three synthetic probes, seeded
discovery and exact safe repro logic, control restraint, compact JSON shape,
all 100 score points and non-viability caps, cost and latency boundaries,
deterministic recommendation selection, and shared clause-scoped authority
matching. Verify the implementation cannot leak falsifier data to generic
recommendations, YAML, capability records, receipts, trust, strict-P3, D.5,
D.6, or lifecycle approval. Do not edit files.

The wrapper will save your final document to exactly
`review-board/issue-201-falsifier-capability-D.2-gpt-alignment.md` relative to
the repository root. Do not write or name any other artifact.

Output ONLY one F35 verdict-shaped artifact, beginning with:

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
