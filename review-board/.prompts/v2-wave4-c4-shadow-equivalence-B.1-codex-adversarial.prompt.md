You are the codex adversarial B.1 reviewer for deliverable v2-wave4-c4-shadow-equivalence. Author family is anthropic and excluded.

Review goal: certify whether the C4 shadow-equivalence harness DESIGN faithfully implements the frozen S5 protocol spec. This is a design certification, not a request to edit files.

Read:
- docs/v2/specs/v2-wave4-sc4-shadow-equivalence-protocol-spec.md, sections 4.1 through 4.5
- scripts/_lib/shadow_equivalence.py
- examples/v2-wave4-c4-shadow-equivalence-fixtures/corpus.py
- examples/v2-wave4-c4-shadow-equivalence-fixtures/README.md
- examples/v2-wave4-c4-shadow-equivalence-fixtures.py

Lens (does the DESIGN implement each frozen S5 rule?):
- Section 4.1 == reading: field-equal over a canonical projection; JCS/RFC-8785 canonical bytes; the exact compared field subset (run_id, sequence, event_type, emitted_at, optional dispatch_id, attempt_id, route_resolution_id); array sorted by (run_id, sequence); optional fields omitted, never serialized as null.
- Section 4.2 corpus: a nine-row corpus covering all four frozen S1 recovery classes plus retry/fallback chain-spine fixtures, at least one partial store, and a known-divergent negative pair.
- Section 4.3 divergence classification: blocker vs recorded-delta, with unclassified failing closed as a blocker.
- Section 4.4 SC-2 read-only wall: the harness reads both projections, mutates nothing, and its report is never receipt evidence, never a trust-tier source, and never a scheduling-authority flip; reconstruction stays scheduling-authoritative until C4 passes AND C5 is separately approved.
- Section 4.5 vacuity guard: the design does not discharge SC-4 by a same-source, before-equals-after, or locally re-derived control.
- The harness creates no evidence path and does not pre-bless C5.

You may run the C4 fixture suite (python3 examples/v2-wave4-c4-shadow-equivalence-fixtures.py). Do not edit files. If you find a design-level breach of a frozen contract, mark it STOP/escalate rather than proposing a code change.

Output a markdown verdict beginning with this exact frontmatter:
---
phase: B.1
role: adversarial
family: codex
deliverable_id: v2-wave4-c4-shadow-equivalence
status: completed
---

Include a concise findings table and a ## Verdict section whose first nonblank line is exactly Approve, Concur, Request changes, or Reject.
