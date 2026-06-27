---
phase: B.1
role: adversarial
family: codex
deliverable_id: v2-wave1-rp2
status: completed
---

# B.1 Adversarial Design Review - v2-wave1-rp2

| Finding | Severity | Assessment |
|---|---:|---|
| Frozen W0-L3 contract fidelity | None | The adapter produces `capability-record-v1` instances without changing `manifest/capability-record.schema.yaml` or the W0-L3 spec. Required root shape, closed object wall, route-key fields, timestamps, and `effective_route_capabilities` are preserved. |
| SC-2 trust-promotion wall | None | The design keeps capability records advisory: no `evidence_trust_tier`, no receipt/run-state FK, and route trust remains derived by `route_trust.py`, not by score or capability breadth. |
| SC-9 identity lookup wall | None | The emitted `route_key` uses reconciled route identity fields and carries `model_id` as opaque; forged first-party-looking catalog ids do not alter family/provider identity or strict eligibility. |
| Out-of-enum family handling | None | The prior adversarial leak is closed at the design level: out-of-frozen-enum families are excluded from canonical W0-L3 records and retained only in advisory views, with verifier coverage. This is the right consequence of a frozen enum. |
| Scope boundary | None | I did not find a Wave-2 cache path or L3-to-L1 evidence write path. Writes are reports, raw probe artifacts, recommendation snippets, and optional standalone emitted records for verification. |

## Verdict

Approve

The design faithfully realizes the frozen Wave-0 L3 intent as a conformance adapter over the shipped harness: canonical W0-L3 records are schema-valid, `recommendations[]` remains advisory, SC-2 and SC-9 are enforced against live adapter output, and the frozen schema is not reopened. The remaining limitation is inherent to the frozen enum boundary rather than a blocker: unknown families cannot be canonical W0-L3 records until a future contract revision, so retaining them only in advisory views is sound.
