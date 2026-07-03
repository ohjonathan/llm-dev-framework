---
phase: B.1
role: adversarial
family: codex
deliverable_id: v2-wave2-rp2
status: completed
---

# V2-RP-2 Capability Cache Write Path Design Review

| ID | Severity | Finding | Authority | Required action |
|---|---:|---|---|---|
| RP2-B1-CX-01 | Blocker | The durable cache does not enforce the full frozen W0-L3 record shape at the persistence boundary. `write_record()` runs the tier/secret firewall, validates only `route_key`/timestamps, then content-addresses and appends the whole body. A direct probe was accepted and read back with a root `route_resolution_sha256`, which W0-L3 §3 explicitly forbids as a run-state FK-shaped field. This means the cache can durably store non-W0-L3 bodies even though the design claims the cache preserves the hard wall before persistence. | Design claim: [review-board/v2-wave2-RP2-B.1-design.md](/Users/jonathanoh/Developer/workspaces/wt-rp2-capability/review-board/v2-wave2-RP2-B.1-design.md:75). W0-L3 hard wall: [docs/v2/specs/v2-wave0-l3-capability-record-contract-spec.md](/Users/jonathanoh/Developer/workspaces/wt-rp2-capability/docs/v2/specs/v2-wave0-l3-capability-record-contract-spec.md:202). Schema root `additionalProperties: false`: [manifest/capability-record.schema.yaml](/Users/jonathanoh/Developer/workspaces/wt-rp2-capability/manifest/capability-record.schema.yaml:46). Cache write path: [scripts/_lib/capability_cache.py](/Users/jonathanoh/Developer/workspaces/wt-rp2-capability/scripts/_lib/capability_cache.py:384). | Add a fail-closed W0-L3 schema gate, or an exact equivalent mirror of `capability-record-v1`, before any body file or index row is written. Do not edit the frozen schema. Add a regression fixture proving direct cache writes reject `run_id`, `dispatch_id`, `attempt_id`, `route_resolution_id`, `route_resolution_sha256`, and other unknown properties at every object level. |
| ADJ-1 | Pass | File store + append-only `index.jsonl` is the right persistence target for this wave. Avoiding SQLite is consistent with the EH-4 no-raw-connect discipline. | [review-board/v2-wave2-RP2-B.1-design.md](/Users/jonathanoh/Developer/workspaces/wt-rp2-capability/review-board/v2-wave2-RP2-B.1-design.md:1) | None. |
| ADJ-2 | Pass, contingent | Whole-body hash is the right interpretation of “reuse C1 canonicalization discipline” only if the persisted body is first guaranteed to be a frozen W0-L3 body. Without RP2-B1-CX-01, “field-selection is a no-op” is not true. | [review-board/v2-wave2-RP2-B.1-design.md](/Users/jonathanoh/Developer/workspaces/wt-rp2-capability/review-board/v2-wave2-RP2-B.1-design.md:63) | Fix RP2-B1-CX-01. |
| ADJ-3 | Pass | Self-derived route-key fingerprint is acceptable as a Wave-2 placeholder because there is no live registry fingerprint source yet. A future wave should thread a registry-supplied current fingerprint into `lookup`. | [docs/v2/specs/v2-wave0-l3-capability-record-contract-spec.md](/Users/jonathanoh/Developer/workspaces/wt-rp2-capability/docs/v2/specs/v2-wave0-l3-capability-record-contract-spec.md:183) | Future-wave follow-up, not a B.1 blocker. |
| ADJ-4 | Pass | `captured_at`/`expiry` provenance is now content-bound: divergent overrides are rejected and lookup keys freshness on the verified body’s own `expiry`. | [scripts/_lib/capability_cache.py](/Users/jonathanoh/Developer/workspaces/wt-rp2-capability/scripts/_lib/capability_cache.py:392), [scripts/_lib/capability_cache.py](/Users/jonathanoh/Developer/workspaces/wt-rp2-capability/scripts/_lib/capability_cache.py:506) | None. |
| ADJ-5 | Pass | Q10 read-time expiry is sound: miss on `now >= body.expiry` or fingerprint drift, freshness by supersession, no delete/restamp, tampered bodies inert on read. | [scripts/_lib/capability_cache.py](/Users/jonathanoh/Developer/workspaces/wt-rp2-capability/scripts/_lib/capability_cache.py:475) | None. |

Verified grounding: all five V2-RP-2 fixtures passed. The blocking finding comes from an additional direct write-boundary probe, not from a fixture failure.

## Verdict
Request changes

RP2-B1-CX-01 is a genuine design soundness hole against the frozen W0-L3 hard wall. The schema can remain byte-unchanged; the cache design/write path must enforce it before durable persistence.
