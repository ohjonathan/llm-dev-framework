---
id: i129-capture-D.2-advisory-verdict
type: review
status: complete
source: claude
created: 2026-07-22
---

# i129-capture — D.2 ADVISORY verdict (NOT strict-P3, NOT certification)

**Target SHA (immutable D.2):** `cfe6d0dc5d6ac66c3d4344c7d5297d03ddb6b124` (post-B.1-fixes) · PR #248 (draft).
**Round:** 2 of ≤3 · **Board tier:** C · **fallback_evidence_mode:** provider_limited_fallback.
**Strict-P3 certified:** **false — HELD.** Full record: [`review-board/i129-capture/advisory/D.2-provider-limited-record.yaml`](../../review-board/i129-capture/advisory/D.2-provider-limited-record.yaml).

## Route reality (observed 2026-07-22, unchanged from B.1)

- **gemini/AGY** (1.0.8, advisory direct-invocation) — **completed**: **Request changes** ([`.raw/D.2-gemini-adversarial.raw.txt`](../../review-board/i129-capture/advisory/.raw/D.2-gemini-adversarial.raw.txt), sha `49a505b0…`).
- **codex/openai** — **route-degraded** on the review workload (fresh D.2 attempt on a 9 KB fix-diff packet: rc 1, no stdout).
- **glm/NeuralWatt** — **route-blocked: credentials absent**.

Still only 1 route-ready non-author family → strict-P3 quorum infeasible → HELD.

## Fix verification (gemini) — all B.1 fixes confirmed correct + non-vacuous

`B1 → fixed-correctly` · `B2 → fixed-correctly` · `N1 → fixed-correctly` · `N2 → fixed-correctly` · `N3 → fixed-correctly`.

## New D.2 findings → all addressed on the post-D.2 target

| # | Severity | Finding | Resolution |
|---|---|---|---|
| D2-B1 | blocker | A receipt declaring `final_uncompressed_bytes: -1` drove the decompress bound to `-1` → `zlib.decompress(comp, 0)` = **unlimited** (max_length 0), bypassing the 64 MiB ceiling → OOM; `≤ -2` → unhandled `ValueError` crash. Reachable before the negative-count check. | `load_committed_capture` now only tightens the bound with a **non-negative** declared size and clamps the bound to ≥ 0; `_bounded_gunzip` defensively clamps too, so `max_length` is always ≥ 1 (never 0/unlimited or negative). The bad negative count is still separately rejected by `validate_capture_hygiene` (`capture-hygiene-negative-count`). |
| D2-N1 | nit | `content_has_truncation_marker` could false-positive on a (new) capture that merely *quotes* a well-formed marker, potentially false-rejecting a default-off capture. | Detection is now **structural**: it fires only when the content genuinely *is* a truncated artifact — a marker at its own declared `head` offset, `len(content) == head + marker + tail`, and declared `original > len(content)`. A quoted/embedded marker in a longer complete capture no longer matches. |

New fixture controls `[D.2-B]` and `[D.2-N]` pin both; `verify-all` PASSED at the post-D.2 target.

## Posture

Advisory only. Gemini confirmed the B.1 fixes hold and raised 1 blocker + 1 nit, both fixed
on a **new immutable target** (the D.2-fixes commit). This consumes external round 2 of 3.
Strict-P3 remains **HELD**. Next: D.5 verification (round 3, the ceiling) on the final
target, then halt.
