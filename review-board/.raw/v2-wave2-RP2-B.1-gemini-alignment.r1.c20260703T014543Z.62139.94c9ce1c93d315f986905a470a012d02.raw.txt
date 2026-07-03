---
phase: B.1
role: alignment
family: gemini
deliverable_id: v2-wave2-rp2
status: completed
evidence_mode: static-inspection
---

# Board D (V2-RP-2) Alignment Review — cache-write-path design vs contract

## 1. Constraint Verification

This review verifies the alignment of the Wave 2 durable capability-cache write-path and lookup implementation against the frozen Wave 0 L3 contract, the C1 run-state store conventions, and the SC-2 / SC-9 firewalls. 

The verification is based on `static-inspection` of the design documentation and source code:
* [v2-wave2-RP2-B.1-design.md](file:///Users/jonathanoh/Developer/workspaces/wt-rp2-capability/review-board/v2-wave2-RP2-B.1-design.md) (design note)
* [capability_cache.py](file:///Users/jonathanoh/Developer/workspaces/wt-rp2-capability/scripts/_lib/capability_cache.py) (active module)
* [v2-wave0-l3-capability-record-contract-spec.md](file:///Users/jonathanoh/Developer/workspaces/wt-rp2-capability/docs/v2/specs/v2-wave0-l3-capability-record-contract-spec.md) (frozen contract)
* [run_state_store.py](file:///Users/jonathanoh/Developer/workspaces/wt-rp2-capability/scripts/_lib/run_state_store.py) (C1 state store reference)
* Stated fact: The frozen W0-L3 contract `manifest/capability-record.schema.yaml` is byte-unchanged vs `origin/main`.

### Constraint Verification Table

| Alignment Lens & Invariants | Verification Status | Implementation Reference | Contract / Spec Authority (doc:section) |
| :--- | :--- | :--- | :--- |
| **1. No Evidence / No Trust Promotion**<br>The cache must never write to lifecycle-receipt inventories, never import `route_trust.py`, and never promote a route's trust tier. | **Verified** | `capability_cache.py` imports no receipt tools and lacks any DB foreign keys or `route_trust.py` dependencies. `scan_record_body` rejects `evidence_trust_tier` fields. | [v2-wave0-l3-capability-record-contract-spec.md:§3](file:///Users/jonathanoh/Developer/workspaces/wt-rp2-capability/docs/v2/specs/v2-wave0-l3-capability-record-contract-spec.md#L193) ("The HARD WALL"); [v2-wave2-RP2-B.1-design.md:§3](file:///Users/jonathanoh/Developer/workspaces/wt-rp2-capability/review-board/v2-wave2-RP2-B.1-design.md#L73) |
| **2. SC-2 Durable Firewall**<br>Write-time firewall must reject forbidden tier keys (using skeleton normalization matching C1) and raw secrets, failing closed. | **Verified** | `capability_cache.py`: `_normalize_key` (lines 192-202) folds/strips non-alphanumeric chars; `scan_record_body` (lines 223-247) checks for keys (`evidencetrusttier`, `strictp3`, `trusttier`) and uses `route_redaction.scan_text_for_secrets` to reject raw secrets. | [v2-wave0-l3-capability-record-contract-spec.md:§3](file:///Users/jonathanoh/Developer/specs/v2-wave0-l3-capability-record-contract-spec.md#L193) ("The HARD WALL"); [v2-wave2-RP2-B.1-design.md:§3](file:///Users/jonathanoh/Developer/workspaces/wt-rp2-capability/review-board/v2-wave2-RP2-B.1-design.md#L73) |
| **3. Looked-Up Identity (SC-9)**<br>Identity must use the typed 5-tuple `route_key` taken as-is; `model_id` must never be split or parsed. | **Verified** | `capability_cache.py`: `normalize_route_key` (lines 344-369) strictly validates the 5-field tuple. `model_id` is handled as an opaque string without splitting. | [v2-wave0-l3-capability-record-contract-spec.md:§2](file:///Users/jonathanoh/Developer/specs/v2-wave0-l3-capability-record-contract-spec.md#L162) ("The route_key"); [v2-wave2-RP2-B.1-design.md:§3](file:///Users/jonathanoh/Developer/workspaces/wt-rp2-capability/review-board/v2-wave2-RP2-B.1-design.md#L108) |
| **4. Raw Secret Scan**<br>The body must be run through the framework secret scanner prior to persistence. | **Verified** | `capability_cache.py`: `scan_record_body` calls `validate_structured_redaction` and `scan_text_for_secrets` (lines 240-242) on serialized bytes. | [v2-wave0-l3-capability-record-contract-spec.md:§3](file:///Users/jonathanoh/Developer/specs/v2-wave0-l3-capability-record-contract-spec.md#L193) ("The HARD WALL"); [v2-wave2-RP2-B.1-design.md:§3](file:///Users/jonathanoh/Developer/workspaces/wt-rp2-capability/review-board/v2-wave2-RP2-B.1-design.md#L89) |
| **5. Content-Address Discipline**<br>Address hashes must mirror the C1 canonicalization (`json.dumps(sort_keys=True, separators=(",",":"), ensure_ascii=False)`). | **Verified** | `capability_cache.py`: `canonical_record_bytes` (lines 161-178) implements JCS-equivalent canonical serialization with no trailing newline. | [run_state_store.py:§4.1](file:///Users/jonathanoh/Developer/workspaces/wt-rp2-capability/scripts/_lib/run_state_store.py#L189) (`canonical_preimage_bytes`); [v2-wave2-RP2-B.1-design.md:§2](file:///Users/jonathanoh/Developer/workspaces/wt-rp2-capability/review-board/v2-wave2-RP2-B.1-design.md#L43) |
| **6. Closed-Shape Gate (RP2-B1-CX-01)**<br>Write path must enforce W0-L3 shape boundaries, rejecting run-state FKs or metadata. | **Verified** | `capability_cache.py`: `validate_w0l3_shape` (lines 304-338) mirrors `additionalProperties: false` to structurally block non-W0-L3 fields. | [v2-wave0-l3-capability-record-contract-spec.md:§3](file:///Users/jonathanoh/Developer/specs/v2-wave0-l3-capability-record-contract-spec.md#L193) ("The HARD WALL"); [v2-wave2-RP2-B.1-design.md:§3](file:///Users/jonathanoh/Developer/workspaces/wt-rp2-capability/review-board/v2-wave2-RP2-B.1-design.md#L87) |

---

## 2. Adjudication Points & Q10 Expiry Decision

The four adjudication points defined in [v2-wave2-RP2-B.1-design.md:§5](file:///Users/jonathanoh/Developer/workspaces/wt-rp2-capability/review-board/v2-wave2-RP2-B.1-design.md#L164) and the verbatim Q10 read-time expiry decision are evaluated below:

### Q10 Cache-Side Expiry Decision (Verbatim Evaluation)
* **Design Decision:** Invalidation is deferred to lookup time (`now >= expiry` or fingerprint mismatch). Updates write a new entry with a fresh `captured_at` (supersession) without mutating or deleting older entries.
* **Ratification:** **Approved**. Deferring invalidation to read-time matches the immutable, append-only nature of the store, ensuring historical integrity. Tamper-resistance is structurally asserted because any entry that fails integrity checks on read-back is ignored.

### Point 1: Persistence-Target Shape (File-Store vs. SQLite)
* **Adjudication:** Selecting a content-addressed directory format (`<sha256-hex>.json` files and an `index.jsonl` ledger) instead of SQLite.
* **Ratification:** **Approved**. Under the EH-4 raw-connect closure discipline, SQLite connections present an injection risk. Replacing SQLite entirely with a plain file store eliminates the need to seal SQLite handles, creating a stronger security invariant.

### Point 2: Whole-Body Hash vs. C1's Allowlist Preimage
* **Adjudication:** The cache hashes the entire capability-record body, whereas C1 only hashes a predefined allowlist subset of fields.
* **Ratification:** **Approved**. The C1 store excludes denormalized database spine columns (e.g. `run_id`, `dispatch_id`) and the hash column itself. Since the capability record schema contains no database metadata columns and has `additionalProperties: false` enforced at every level, the entire record body represents the canonical preimage. 

### Point 3: Fingerprint as a Self-Consistent Hash of the Stored Tuple
* **Adjudication:** The fingerprint is computed from the typed `route_key` tuple, and registry drift is simulated via computed fingerprint mismatches during lookup.
* **Ratification:** **Approved**. Since the Wave-2 cache does not own a live registry interface, re-evaluating identity drift based on the tuple hash is a clean abstraction. 

### Point 4: `captured_at`/`expiry` Provenance (RP2-B1-01 Mitigation)
* **Adjudication:** The index-ledger timestamps must strictly mirror the record body's fields, and `lookup()` must read the expiry time from the verified record body instead of the index row.
* **Ratification:** **Approved**. This mitigation effectively blocks temporal tampering (no-restamp property). If `lookup()` read the expiry directly from the index, a compromised or malformed `index.jsonl` could extend the TTL of an expired record body without altering the body's JCS content hash. Moving the source-of-truth expiry evaluation to the validated body file preserves strict cryptographic alignment.

---

## 3. Deviations

No deviations from the frozen W0-L3 contract, C1 canonicalization principles, or the SC-2/SC-9 firewall invariants have been identified in the active [capability_cache.py](file:///Users/jonathanoh/Developer/workspaces/wt-rp2-capability/scripts/_lib/capability_cache.py) codebase. The closed-shape verification successfully blocks any run-state foreign keys or receipt properties at the persistence boundary.

---

## Verdict

Approve
