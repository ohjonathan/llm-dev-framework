---
phase: D.2
role: adversarial
family: gemini
deliverable_id: v2-wave2-rp2
status: completed
evidence_mode: static-inspection
---

# Board D (V2-RP-2) Adversarial Review — cache-write-path code correctness

This adversarial review evaluates the correctness of the durable **capability-cache write-path** under the D.2 lens (code correctness). Grounded on the frozen W0-L3 contract schema `manifest/capability-record.schema.yaml` and spec `docs/v2/specs/v2-wave0-l3-capability-record-contract-spec.md`, we analyze the implementation in `scripts/_lib/capability_cache.py` and its integration in `scripts/model-capability-assess.py`.

### Findings & Verification Table

| File & Line Reference | Authority | Objective / Control | Verification Details |
| :--- | :--- | :--- | :--- |
| [capability_cache.py:87-98](file:///Users/jonathanoh/Developer/workspaces/wt-rp2-capability/scripts/_lib/capability_cache.py#L87-L98) | `v2-wave0-l3-spec` §3 | **Evidence / Trust Promotion** | No imports of `route_trust` or receipt modules. The cache does not write to the receipt inventory and carries no FK fields. |
| [capability_cache.py:205-222](file:///Users/jonathanoh/Developer/workspaces/wt-rp2-capability/scripts/_lib/capability_cache.py#L205-L222) | `v2-wave0-l3-spec` §3 | **SC-2 Firewall (Keys)** | Recursively scans keys; rejects `evidence_trust_tier`, `strict_p3`, and `trust_tier` in record bodies using alphanumeric skeleton matching. |
| [capability_cache.py:223-247](file:///Users/jonathanoh/Developer/workspaces/wt-rp2-capability/scripts/_lib/capability_cache.py#L223-L247) | `v2-wave0-l3-spec` §3 | **SC-2 Firewall (Secrets)** | Integrates structured and text secret scanners on record bodies before persistence. |
| [capability_cache.py:484-493](file:///Users/jonathanoh/Developer/workspaces/wt-rp2-capability/scripts/_lib/capability_cache.py#L484-L493) | `v2-wave0-l3-spec` §3 | **Fail-Closed Write Gate** | Both `scan_record_body` and `validate_w0l3_shape` run before file and index write operations. |
| [capability_cache.py:344-370](file:///Users/jonathanoh/Developer/workspaces/wt-rp2-capability/scripts/_lib/capability_cache.py#L344-L370) | `v2-wave0-l3-spec` §2 | **SC-9 Identity (Structure)** | Keys on the typed 5-tuple. Rejects missing or extra fields. `model_id` is treated as opaque. |
| [capability_cache.py:372-383](file:///Users/jonathanoh/Developer/workspaces/wt-rp2-capability/scripts/_lib/capability_cache.py#L372-L383) | `v2-wave0-l3-spec` §2 | **SC-9 Identity (No split)** | Uses AST-verified methods where `model_id` is never split or parsed. |
| [capability_cache.py:444-449](file:///Users/jonathanoh/Developer/workspaces/wt-rp2-capability/scripts/_lib/capability_cache.py#L444-L449) | `v2-wave0-l3-spec` §2, §6 | **Append-Only Immutability** | `_append_index` uses append mode `"a"`. Stored body files are written only if absent, preventing mutations. |
| [capability_cache.py:82-85](file:///Users/jonathanoh/Developer/workspaces/wt-rp2-capability/scripts/_lib/capability_cache.py#L82-L85) | `v2-wave0-l3-spec` §6 | **No Database Connection** | Pure stdlib file-store. Contains no `sqlite3` imports or connections. |
| [capability_cache.py:556-582](file:///Users/jonathanoh/Developer/workspaces/wt-rp2-capability/scripts/_lib/capability_cache.py#L556-L582) | `v2-wave0-l3-spec` §1.2, §5 | **Content-Address Correctness** | Verification loads file bytes, checks raw hash, and verifies canonical re-serialization hash. |
| [capability_cache.py:603-634](file:///Users/jonathanoh/Developer/workspaces/wt-rp2-capability/scripts/_lib/capability_cache.py#L603-L634) | `v2-wave0-l3-spec` §2 | **Q10 Invalidation** | Enforces `now >= expiry` (lexicographical timestamp comparison) and invalidates drift. |

---

### Adversarial Analysis & Attack Vectors

#### 1. Evidence Promotion Vector
*   **Attack Strategy:** Persisting a custom body containing `evidence_trust_tier` or receipt indicators to trigger automated promotion down the pipeline.
*   **Defense Mechanism:** Checked [capability_cache.py:304-338](file:///Users/jonathanoh/Developer/workspaces/wt-rp2-capability/scripts/_lib/capability_cache.py#L304-L338), which executes `validate_w0l3_shape`. This method mirrors the frozen schema's `additionalProperties: false` rule at all levels and blocks any L1 run-state FKs (`run_id`, `dispatch_id`, etc.) or custom keys.

#### 2. SC-2 Firewall Bypass Vector
*   **Attack Strategy:** Key obfuscation (e.g., `evidencetrust​tier` containing zero-width space `\u200b` or `evidence.trust.tier`) to escape detection in `scan_record_body` while resolving downstream.
*   **Defense Mechanism:** [capability_cache.py:192-203](file:///Users/jonathanoh/Developer/workspaces/wt-rp2-capability/scripts/_lib/capability_cache.py#L192-L193) runs `_normalize_key` using NFKC normalization and strips all non-alphanumeric characters, reducing obfuscated variants to the base skeleton `evidencetrusttier`.

#### 3. SC-9 Identity Separation Vector
*   **Attack Strategy:** Sub-routing collision by forging `model_id` (e.g., `anthropic/claude-opus-5` on a `glm` route) or passing a string instead of a typed dictionary.
*   **Defense Mechanism:** [capability_cache.py:344-370](file:///Users/jonathanoh/Developer/workspaces/wt-rp2-capability/scripts/_lib/capability_cache.py#L344-L370) strictly validates the `route_key` structure. Changing only `model_id` produces a distinct fingerprint, avoiding collisions. The registry-supplied tuple is kept completely opaque.

#### 4. Immutability & Append-only Integrity Vector
*   **Attack Strategy:** Corrupting the file-hash mappings or truncating/rewriting the index file via the cache interface.
*   **Defense Mechanism:** No delete/overwrite APIs exist in [capability_cache.py](file:///Users/jonathanoh/Developer/workspaces/wt-rp2-capability/scripts/_lib/capability_cache.py). Bodies are written atomically to their hex paths only if `os.path.exists(body_path)` evaluates to `False`.

#### 5. Content-Address Tampering Vector
*   **Attack Strategy:** Mutating the on-disk JSON file contents after a valid write (e.g. inject an unauthorized capability) while maintaining the original file name.
*   **Defense Mechanism:** [capability_cache.py:556-582](file:///Users/jonathanoh/Developer/workspaces/wt-rp2-capability/scripts/_lib/capability_cache.py#L556-L582) re-computes and checks both raw bytes hash and canonical deserialization hash at read-time, immediately raising a `ContentAddressMismatch` on drift.

#### 6. Q10 Cache Invalidation & Restamp Vector
*   **Attack Strategy:** Forging an index row with a future expiration date to force the cache to serve an expired immutable body.
*   **Defense Mechanism:** [capability_cache.py:625-627](file:///Users/jonathanoh/Developer/workspaces/wt-rp2-capability/scripts/_lib/capability_cache.py#L625-L627) loads the verified body and evaluates the `expiry` timestamp from the content-addressed body itself rather than the index row metadata.

---

## Verdict

Approve
