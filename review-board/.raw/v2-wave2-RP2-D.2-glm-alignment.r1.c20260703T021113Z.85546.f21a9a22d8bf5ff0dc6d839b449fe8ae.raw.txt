---
phase: D.2
role: alignment
family: glm
deliverable_id: v2-wave2-rp2
status: completed
round: 1
---

# D.2 Code Correctness Review (alignment) — V2-RP-2 capability-cache write-path

## Findings

| id | location | severity | authority |
|---|---|---|---|
| A1 | capability_cache:97 | none | SC-2 — only import is `route_redaction`; NO `route_trust` and NO receipt-inventory import (AST-pinned by the no-promote fixture). No `evidence_trust_tier` write surface; the write path never authors such a key. |
| A2 | capability_cache:485 | none | SC-2 — `scan_record_body` runs forbidden-key walk (skeleton-normalized via `_normalize_key`, byte-mirroring run_state_store:252) + structured + serialized secret scan, fail-closed, BEFORE the body write (:539) and index append (:548). |
| A3 | capability_cache:344 | none | SC-9 — `normalize_route_key` requires the typed 5-field object; rejects extra/missing fields; `model_id` carried opaque, never split (AST-pinned by identity fixture). `route_key_fingerprint` hashes the tuple only. |
| A4 | capability_cache:240 | none | No-secrets — `validate_structured_redaction` + `scan_text_for_secrets` over the serialized body before persist; the no-secrets fixture pins 4 secret shapes (bearer value, URL creds, env-named key, tier key). |
| A5 | capability_cache:178 | none | Content-address — `canonical_record_bytes` uses JCS discipline (sort_keys, compact separators, ensure_ascii=False, UTF-8, no trailing newline), byte-mirroring `canonical_preimage_bytes`. `_load_verified_body` re-hashes RAW (:566) and CANONICAL (:575). |
| A6 | capability_cache:537 | none | Append-only — body written once via `if not os.path.exists: _atomic_write` (temp + os.replace); index appended (`"a"` mode); nothing mutated/deleted. NO `sqlite3` import anywhere (stdlib is hashlib/json/os/re/tempfile/unicodedata). |
| A7 | capability_cache:583 | none | Q10 — `lookup` skips route-mismatch + fingerprint-drift entries, skips a tampered body (`except ContentAddressMismatch: continue`), misses on `now >= body.expiry` (the BODY's own expiry, :626), returns freshest by captured_at then append order. |
| A8 | capability_cache:510 | none | RP2-B1-01 anti-restamp — a divergent captured_at/expiry override is REJECTED; the index freshly mirrors the body's own frozen fields; a forged future-expiry index row cannot revive an expired immutable body (expiry fixture e2 pins this). |
| A9 | capability_cache:310 | none | §3 hard wall — `validate_w0l3_shape` runs a full `additionalProperties:false` mirror at every object level (RP2-B1-CX-01), rejecting run-state FK fields (run_id/dispatch_id/attempt_id/...) and unknown props before persist; the shape fixture's mirror-drift guard pins the stdlib maps == frozen schema. |

## Verdict

Approve

The write-path + read-back conform to the Board-D charter and the C1 store discipline on every alignment axis: the cache is structurally NOT evidence (no `route_trust` / receipt-inventory import, no `evidence_trust_tier` write target, skeleton-normalized tier wall at any depth), the SC-9 typed-tuple identity is never parsed from `model_id`, raw-secrets and forbidden-tier keys are rejected fail-closed before any body or index byte is written, the content address byte-mirrors the `run_state_store` JCS discipline with raw+canonical re-hash on read-back, the store is append-only with NO `sqlite3` anywhere (EH-4), and Q10 read-time invalidation keys freshness on the verified body's own expiry (no restamp path). The six Wave-2 fixtures (no-promote, identity-lookup, no-secrets, expiry, eh4 gate-edges, w0l3-shape) each assert the reject path fail-closed; leg 8 of `verify-capability.sh` wires all six. (The brief's count of "five" is a descriptor miscount — six fixtures exist and are all exercised; not a code deviation.)
