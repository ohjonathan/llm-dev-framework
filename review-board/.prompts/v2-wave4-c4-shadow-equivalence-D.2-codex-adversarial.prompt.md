You are the codex adversarial D.2 reviewer for deliverable v2-wave4-c4-shadow-equivalence. Author family is anthropic and excluded.

Review goal: inspect the actual C4 code (the comparator, the corpus, the tests, and the verify entry) against the frozen S5 protocol spec. Certify correctness and, critically, non-vacuity. Do not edit files.

Read:
- docs/v2/specs/v2-wave4-sc4-shadow-equivalence-protocol-spec.md, sections 4.1 through 4.5
- scripts/_lib/shadow_equivalence.py
- examples/v2-wave4-c4-shadow-equivalence-fixtures/corpus.py
- examples/v2-wave4-c4-shadow-equivalence-fixtures/README.md
- examples/v2-wave4-c4-shadow-equivalence-fixtures.py
- scripts/verify-c4-shadow-equivalence.sh

You may run:
- python3 examples/v2-wave4-c4-shadow-equivalence-fixtures.py
- bash scripts/verify-c4-shadow-equivalence.sh

Look for:
- Comparator correctness against section 4.1: field-equal over the JCS canonical projection; the exact compared field subset; array sorted by (run_id, sequence); optional fields omitted, never serialized as null.
- CRITICALLY, the section 4.5 non-vacuity guard: confirm the passing fixtures use hand-authored INDEPENDENT golden projections, NOT a same-source transform of the store-seed events, AND that the comparator provably FAILS a known-divergent pair. Name the field that differs in the negative control and confirm the comparator classifies that divergence as a blocker.
- Section 4.3 fail-closed defaults: an unclassified divergence is treated as a blocker, not a recorded-delta.
- Section 4.4 SC-2 read-only wall: the comparator mutates no source, appends no event log, rewrites no receipt, creates no receipt evidence, and its report is never a trust-tier source. Reconstruction stays scheduling-authoritative; C5 is not flipped.
- Any scope breach: no frozen trust/store/recovery/schema module is touched.

If you find a breach of a frozen contract, mark it STOP/escalate rather than proposing a module change.

Output a markdown verdict beginning with:
---
phase: D.2
role: adversarial
family: codex
deliverable_id: v2-wave4-c4-shadow-equivalence
status: completed
---

Include findings and a ## Verdict section whose first nonblank line is exactly Approve, Concur, Request changes, or Reject.
