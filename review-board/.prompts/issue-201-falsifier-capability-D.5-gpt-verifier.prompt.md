You are the GPT D.5 verifier for Issue #201. The deliverable is an
advisory-only falsifier capability benchmark authored and orchestrated by
Codex. This is a verification of completed evidence, not a new implementation.

The current D.3 r16 consolidation records a fresh fixed-source D.2 cycle:
GPT r16, Gemini r9 via AGY transcript-final, and attested GLM r7 all approved
after source closure `649e9f11`. Verify that current evidence, not a stale
historical review.

Read the B.1 and D.2 reviewer artifacts for Issue #201, the Issue #201 spec,
the assessor and fixture, and the authority matcher/corpus. You may run:

- python3 examples/model-capability-assess-fixture.py
- bash scripts/verify-falsification-loop.sh
- bash scripts/verify-capability.sh

Verify that review findings were resolved, the deterministic fixture and
authority corpus pass, all three probe angles retain their intended score and
viability guards, selection is deterministic and diversity-first, and the
advisory output cannot become generic routing, trust, receipt, strict-P3, D.6,
merge, or release authority. If a required artifact or check is absent, use
Request changes rather than inventing completion. Do not edit files.

Output ONLY one F35 verdict-shaped artifact, beginning with:

---
phase: D.5
role: verifier
family: gpt
deliverable_id: issue-201-falsifier-capability
status: completed
evidence_labels_used: [direct-run]
---
# Issue #201 D.5 GPT Verifier

## Checks

## Verdict

The first non-blank line under Verdict must be exactly Approve, Concur, Request
changes, or Reject. Do not claim certification, merge authority, or release
authority.
