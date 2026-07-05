You are the gemini alignment B.1 reviewer for deliverable v2-wave4-c4-shadow-equivalence. Author family is anthropic and excluded.

CRITICAL OUTPUT RULES:
- Your reply's first character must be - as the start of YAML frontmatter.
- Do not run shell commands.
- Do not create, save, or modify any file.
- Use file reading only.

Review goal: certify whether the C4 shadow-equivalence harness design aligns with the frozen S5 protocol spec and implies no change to any frozen contract. This is a design certification, not a rewrite.

Read:
- docs/v2/specs/v2-wave4-sc4-shadow-equivalence-protocol-spec.md, sections 4.1 through 4.5
- scripts/_lib/shadow_equivalence.py
- examples/v2-wave4-c4-shadow-equivalence-fixtures/corpus.py
- examples/v2-wave4-c4-shadow-equivalence-fixtures/README.md
- examples/v2-wave4-c4-shadow-equivalence-fixtures.py

Alignment checks:
- The design implements the section 4.1 == reading: field-equal over a canonical projection, JCS canonical bytes, the exact compared field subset, array sorted by (run_id, sequence), and optional fields omitted rather than serialized as null.
- The corpus covers the section 4.2 nine rows: all four frozen S1 recovery classes, retry and fallback chain-spine fixtures, at least one partial store, and a known-divergent negative pair.
- The design implements the section 4.3 divergence classification with unclassified failing closed.
- The design honors the section 4.4 read-only report wall: the harness mutates nothing and its report is never receipt evidence, never a trust-tier source, and never a scheduling-authority flip.
- The design honors the section 4.5 vacuity guard.
- The design does not imply a behavior change to any frozen contract and does not pre-bless C5; reconstruction stays scheduling-authoritative.

Output only the document:
---
phase: B.1
role: alignment
family: gemini
deliverable_id: v2-wave4-c4-shadow-equivalence
status: completed
evidence_mode: static-inspection
---

# C4 Alignment Review - B.1 Design

## Findings

## Verdict

The first nonblank line under Verdict must be exactly Approve, Concur, Request changes, or Reject.
