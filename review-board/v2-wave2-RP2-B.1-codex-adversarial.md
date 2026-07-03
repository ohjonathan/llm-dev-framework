---
phase: B.1
role: adversarial
family: codex
deliverable_id: v2-wave2-rp2
status: completed
---

# V2-RP-2 Capability Cache Design Review

| ID | Severity | Finding | Authority | Required action |
|---|---:|---|---|---|
| RP2-B1-NONE | None | No new design soundness blocker found. The current design realizes the Board-D charter: cache records do not become evidence, do not promote trust, reject SC-2 tier/secret payloads before persistence, key identity by the typed route tuple, and keep `model_id` opaque. | [design §3](/Users/jonathanoh/Developer/workspaces/wt-rp2-capability/review-board/v2-wave2-RP2-B.1-design.md:73), [W0-L3 §3](/Users/jonathanoh/Developer/workspaces/wt-rp2-capability/docs/v2/specs/v2-wave0-l3-capability-record-contract-spec.md:193), [cache write gate](/Users/jonathanoh/Developer/workspaces/wt-rp2-capability/scripts/_lib/capability_cache.py:484) | None. |
| ADJ-1 | Pass | File store + append-only `index.jsonl` is the right persistence target for this wave. Avoiding SQLite is consistent with EH-4: there is no raw DB connection to seal or abuse. | [design §1](/Users/jonathanoh/Developer/workspaces/wt-rp2-capability/review-board/v2-wave2-RP2-B.1-design.md:36), [cache store API](/Users/jonathanoh/Developer/workspaces/wt-rp2-capability/scripts/_lib/capability_cache.py:395) | None. |
| ADJ-2 | Pass | Whole-body hashing is the correct reading of “reuse C1 canonicalization discipline” for this record shape. C1’s field-selection step is not reused because the frozen capability body has no non-preimage hash/FK field; the cache also now rejects non-W0-L3 unknown/FK-shaped fields before hashing. | [design §2](/Users/jonathanoh/Developer/workspaces/wt-rp2-capability/review-board/v2-wave2-RP2-B.1-design.md:63), [canonical bytes](/Users/jonathanoh/Developer/workspaces/wt-rp2-capability/scripts/_lib/capability_cache.py:170), [W0-L3 shape gate](/Users/jonathanoh/Developer/workspaces/wt-rp2-capability/scripts/_lib/capability_cache.py:304) | None. |
| ADJ-3 | Pass | Self-derived route-key fingerprint is acceptable as a Wave-2 placeholder because there is not yet a live registry fingerprint source. It faithfully exercises the invalidation branch; a future wave should thread a registry-supplied current fingerprint into `lookup`, but that is not a B.1 blocker here. | [design §5.3](/Users/jonathanoh/Developer/workspaces/wt-rp2-capability/review-board/v2-wave2-RP2-B.1-design.md:177), [W0-L3 fingerprint scope](/Users/jonathanoh/Developer/workspaces/wt-rp2-capability/docs/v2/specs/v2-wave0-l3-capability-record-contract-spec.md:183), [fingerprint code](/Users/jonathanoh/Developer/workspaces/wt-rp2-capability/scripts/_lib/capability_cache.py:372) | None for V2-RP-2. |
| ADJ-4 | Pass | `captured_at`/`expiry` provenance is now content-bound. The index mirrors the verified body fields, divergent overrides fail closed, and lookup evaluates freshness from the body’s own `expiry`, closing the restamp path. | [design §5.4](/Users/jonathanoh/Developer/workspaces/wt-rp2-capability/review-board/v2-wave2-RP2-B.1-design.md:187), [write mirror](/Users/jonathanoh/Developer/workspaces/wt-rp2-capability/scripts/_lib/capability_cache.py:500), [lookup body expiry](/Users/jonathanoh/Developer/workspaces/wt-rp2-capability/scripts/_lib/capability_cache.py:614) | None. |
| ADJ-5 | Pass | Q10 is sound: read-time invalidation, miss on `now >= body.expiry` or fingerprint drift, freshness by supersession, no delete/restamp, and tampered bodies skipped on read are consistent with append-only immutability. | [design §4](/Users/jonathanoh/Developer/workspaces/wt-rp2-capability/review-board/v2-wave2-RP2-B.1-design.md:117), [lookup](/Users/jonathanoh/Developer/workspaces/wt-rp2-capability/scripts/_lib/capability_cache.py:583), [verifier leg 8](/Users/jonathanoh/Developer/workspaces/wt-rp2-capability/scripts/verify-capability.sh:343) | None. |
| VERIF | Pass | Direct evidence: `bash scripts/verify-capability.sh` passed, including all V2-RP-2 cache fixtures and the W0-L3 closed-shape regression. | [verify leg 8](/Users/jonathanoh/Developer/workspaces/wt-rp2-capability/scripts/verify-capability.sh:349) | None. |

## Verdict

Approve

The design is sound against the C1 content-address discipline, the frozen W0-L3 hard wall, and the SC-2 durable-cache firewall. Q10 is ratified as recorded.
