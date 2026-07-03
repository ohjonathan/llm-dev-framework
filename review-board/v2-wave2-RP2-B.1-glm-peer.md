---
phase: B.1
role: peer
family: glm
deliverable_id: v2-wave2-rp2
status: completed
round: 1
---

# V2-RP-2 B.1 design review (peer) — durable capability-cache write-path + read-back

## Scope

B.1 design-vs-contract review (not D.2 line audit) of the durable, append-only,
content-addressed cache of W0-L3 record BODIES behind the shipped W0-L3 adapter.
Read: the design note (§4 records Q10 verbatim; §5 surfaces four adjudication
points), the cache module, the frozen L3 contract (§3 hard wall), and the C1
run-state store (canonicalization + key-skeleton discipline the cache mirrors).

## Findings

| # | Lens / point | Finding | Disposition |
|---|---|---|---|
| 1 | Cache NEVER becomes evidence; no promote path | Module imports no receipt inventory and never imports `route_trust`. No `evidence_trust_tier` WRITE target — `_FORBIDDEN_KEY_SUBSTRINGS` matches the bare alphanumeric skeleton, so the code path holds no literal write target. No FK / receipt write anywhere. | Pass |
| 2 | SC-2 re-asserted on the durable cache (write-time firewall, fail-closed, before persist) | `scan_record_body` runs first in `write_record` (before any body file or index line is touched). Tier wall via `_scan_forbidden_keys` + `_normalize_key` mirrors the C1 `_normalize_key` NFKC-fold + non-alnum strip exactly, so camelCase/dotted/spaced/zero-width variants collapse. Secret wall via the same `scan_text_for_secrets` + `validate_structured_redaction` pair `scan_json_blob` uses. Plus an additional full W0-L3 closed-shape gate (`validate_w0l3_shape`, RP2-B1-CX-01) that rejects an unknown / run-state-FK property at any object level before persist — the §3 hard wall holds at the persistence boundary, not just in the schema. | Pass |
| 3 | SC-9 identity looked-up, not parsed (typed 5-tuple as given; `model_id` never split) | `normalize_route_key` takes the typed tuple; rejects extra/missing field. `model_id` is one opaque component; no `model_id.split(...)` path. Two records differing only in `serving_provider` are distinct keys. | Pass |
| 4 | No raw secrets in the cache | Structured scan + serialized-bytes scan in `scan_record_body`, fail-closed via `SecretInRecordError` before persist. | Pass |
| 5 | Content-address mirrors C1 canonicalization discipline | `canonical_record_bytes` is byte-identical in serialization (`sort_keys=True`, separators `(",",":")`, `ensure_ascii=False`, UTF-8, no trailing newline) to `run_state_store.canonical_preimage_bytes`. Address shape `"sha256:"+hex`. | Pass |
| A | Adjudication 1 — file store vs SQLite | Chose content-addressed file store + append-only JSONL index to honor the EH-4 no-raw-connect discipline. No `sqlite3` import / connect anywhere in the module (grep-clean). A stronger form of the C1 closuring effort (nothing to seal because there is no database). JSONL ledger is fit for an append-only, line-per-write intent. | Ratify |
| B | Adjudication 2 — whole-body hash vs C1 allowlist preimage | C1 hashes an explicit allowlisted subset (hash field + denormalized spine ids excluded). The frozen record is `additionalProperties:false` at every object level — every property IS a preimage field, so the field-selection step is a no-op and the *serialization discipline* is byte-identical. "Reuse the canonicalization discipline" reading is the only reading consistent with a content address that round-trips the full body; RP2-B1-CX-01 makes that no-op structural (no extra prop can land). | Ratify |
| C | Adjudication 3 — self-derived fingerprint | `route_key_fingerprint` is a stable sha256 over the canonical typed tuple, computed from the tuple by construction (a stored entry always matches its own key). The note honestly models the registry-drift path by drifting the stored index fingerprint, and flags the future-wave enhancement of threading a registry-supplied fingerprint into `lookup` rather than recompute. For a Wave-2 cache that does not yet own a live registry fingerprint source, this faithfully models "registry identity changed." | Ratify (note's future-wave flag is sound, not a Wave-2 defect) |
| D | Adjudication 4 — captured_at/expiry provenance (RP2-B1-01) | Already adjudicated and fixed: index `captured_at`/`expiry` are a content-derived mirror; `write_record` rejects a divergent override fail-closed; `lookup` loads + verifies the body FIRST and evaluates TTL from the VERIFIED body's own `expiry`, never the index row. A forged future-expiry index row cannot restamp an expired immutable body into a fresh hit. The no-restamp property is now structural (read-back is content-bound as defense-in-depth). | Ratify |
| Q10 | Cache-side expiry — read-time invalidation, append-only, no delete/restamp | Miss iff `now >= expiry` (coarse TTL backstop) OR fingerprint drift (registry-owned primary); both evaluated in `lookup`. Freshness by supersession: newer probe appends new entry, read-back returns freshest valid by `(captured_at, seq)`. No delete / no restamp: stale entries persist immutably but inert. Tamper-inert on read: a body failing re-hash is caught (`ContentAddressMismatch`) and skipped, so a corrupted freshest entry falls back to the freshest *valid* one. Matches the frozen schema's framing that expiry is secondary to fingerprint invalidation, an external invariant owned by the registry. | Ratify |

## Verdict

Approve
