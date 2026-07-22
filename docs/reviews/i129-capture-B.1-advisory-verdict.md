---
id: i129-capture-B.1-advisory-verdict
type: review
status: complete
source: claude
created: 2026-07-22
---

# i129-capture — B.1 ADVISORY verdict (NOT strict-P3, NOT certification)

**Target SHA (immutable B.1):** `e4c3c75e380cb2a971e5459950d7f0cfadecb5e7` · PR #248 (draft).
**Round:** 1 of ≤3 · **Board tier:** C · **fallback_evidence_mode:** provider_limited_fallback.
**Strict-P3 certified:** **false — HELD.** Author family Claude/Anthropic is excluded from
countable certifying seats. Full record: [`review-board/i129-capture/advisory/B.1-provider-limited-record.yaml`](../../review-board/i129-capture/advisory/B.1-provider-limited-record.yaml).

## Route reality (observed 2026-07-22)

- **codex/openai** — liveness OK (~8s), but **route-degraded on the review workload**: two
  bounded attempts (full 99 KB packet @900s, trimmed core @780s) produced no promotable
  output. No verdict; not a countable seat this round.
- **gemini/AGY** (AGY 1.0.8) — **completed** an advisory review: **Request changes**
  ([`B.1-gemini-alignment.raw.txt`](../../review-board/i129-capture/advisory/.raw/B.1-gemini-alignment.raw.txt), sha `5aa08cdb…`).
- **glm/NeuralWatt** (opencode) — **route-blocked: credentials absent**. Not transmitted.

Only 1 route-ready non-author family completed → strict-P3's ≥3-family quorum is
**infeasible** this cycle. Substitution is default-denied; certification is HELD.

## Gemini/AGY findings → all addressed on the post-fix target

| # | Severity | Finding | Resolution |
|---|---|---|---|
| B1 | blocker | A *truncation-only* (non-`.gz`) capture whose receipt drops the `capture_hygiene` block isn't caught (the `.gz`-requires-metadata rule doesn't fire), so truncated evidence could read as complete. | `verify-lifecycle.sh:verify_capture_hygiene_block` now detects a well-formed truncation marker in the committed content and fails `capture-hygiene-undeclared-truncation` unless the receipt declares `truncated=true`. New helper `capture_hygiene.content_has_truncation_marker` (exact fixed-width marker regex, not a loose magic substring). |
| B2 | blocker | The marker's *embedded* counts/`original_sha256` were never cross-checked against the metadata block, so the in-artifact forensic numbers could be forged to disagree with the receipt. | `validate_capture_hygiene` now reconstructs the marker via `build_marker` from the declared counts + `original_sha256` and requires an exact match (`capture-hygiene-marker-inconsistent`); a truncated block without a 64-hex `original_sha256` is rejected (`-marker-unverifiable`). |
| N1 | nit | `verify-family-dispatch` re-scan used a 2 GiB decompress backstop → possible OOM on constrained hosts. | `ABS_MAX_DECOMPRESS_BYTES` lowered to 64 MiB and now hard-caps the bound even when a receipt declares a larger `final_uncompressed_bytes`. |
| N2 | nit | Negative byte counts weren't rejected in Python (only via schema `minimum:0`). | `validate_capture_hygiene` now rejects negative counts (and bool-as-int) with `capture-hygiene-negative-count`. |
| N3 | nit | `repair-redispatch` left `matching_row["transcript_or_log_sha256"]` unrefreshed on re-freeze. | The result row's `transcript_or_log_sha256` is now refreshed alongside `raw_output_hash`. |

New fixture controls pin each fix (`[B1]`, `[B2]`, `[N2]`); `verify-all` PASSED at the post-fix target.

## Posture

Advisory only — certifies nothing. Gemini's findings were addressed on a **new immutable
target** (the B.1-fixes commit). A future strict-P3 Board C (≥3 route-ready non-author
families) must run against a new target before any certification. Next: D.2 advisory pass
on the post-fix target; strict-P3 remains HELD pending codex review-workload recovery +
maintainer-provisioned NeuralWatt credentials.
