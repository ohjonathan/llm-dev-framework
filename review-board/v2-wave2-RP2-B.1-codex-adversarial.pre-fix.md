---
phase: B.1
role: adversarial
family: codex
deliverable_id: v2-wave2-rp2
status: completed
---

# V2-RP-2 Capability-Cache Write-Path Design Review

| ID | Severity | Finding | Authority / Evidence | Required Action |
|---|---:|---|---|---|
| RP2-B1-01 | Blocker | The cache design lets `captured_at` / `expiry` become index metadata independent of the content-addressed body. Because `write_record(..., captured_at=..., expiry=...)` can override the body’s frozen fields and `lookup()` evaluates freshness from the index row, an expired immutable body can be restamped into a fresh hit without changing its body hash. That contradicts Q10’s “no delete/restamp” and the adjudication point that freshness keys on the body’s own `expiry`. | W0-L3 makes `captured_at` and `expiry` required root body fields; design §4 says no restamp; implementation stores overrideable index values and reads them for TTL. Direct probe: body `expiry=2026-02-01T00:00:00Z`, index override `expiry=2026-12-31T00:00:00Z`, lookup at `2026-03-01T00:00:00Z` returned the body. | Remove the override path or require overrides to equal the body fields. Treat index `captured_at` / `expiry` as a content-derived mirror only, and on read either validate index values against the loaded body before returning or compute freshness from the verified body itself. |
| RP2-B1-02 | None | File store + append-only `index.jsonl` is the right persistence target for this slice. Avoiding SQLite avoids a raw connection surface and fits the append-only, content-addressed cache goal. | `capability_cache.py` has no `sqlite3.connect`; verifier leg 8 passes. | No change. |
| RP2-B1-03 | None | Whole-body hash is consistent with the C1 canonicalization discipline for this record shape. The C1 allowlist selection step is not reused because the capability record has no hash/self-excluded field. | C1 §4.1 canonical bytes match the serialization discipline; W0-L3 body is closed by `additionalProperties:false`. | No change. |
| RP2-B1-04 | Advisory | Self-derived tuple fingerprint is acceptable as a Wave-2 placeholder because no live registry fingerprint source exists here, but it is not the full future capability-result fingerprint described by the proposal. | Proposal §5.4 says full fingerprints include model revision, adapter, runner, prompt template, sandbox, and probe suite. | Non-blocking: future wave should thread a registry-supplied/current fingerprint into `lookup`. |

## Verdict
Request changes

The SC-2 firewall, no-receipt path, no trust promotion, secret scan, and SC-9 typed tuple lookup are sound. The blocker is narrower: read-back freshness is not fully content-bound while timestamp overrides exist. Fix that before approving Q10 as append-only/no-restamp.

Verification run: `bash scripts/verify-capability.sh` passed. The `--write-cache` CLI smoke also wrote the expected content-addressed body files plus `index.jsonl`.
