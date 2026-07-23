---
id: i87-lean-D.5-advisory-verdict
type: review
status: complete
source: claude
created: 2026-07-23
---

# i87-lean — D.5 ADVISORY, provider-limited verifier record (round 3 of 3 — CEILING)

> **ADVISORY, provider-limited verifier verdict — NOT strict-P3 certification.** Quorum
> remained structurally infeasible (Gemini certifying seat needs AGY ≥ 1.1.1; only 1.0.8
> present). Certification **HELD**; none claimed. A `static-inspection` verifier verdict is
> advisory by construction and does not count toward the verifier-participation floor.
> Author family Claude excluded from countable seats.

**Reviewed target (immutable):** `5f82d3f` (B.1 + D.2 corrections). **External rounds
consumed:** 3 of 3 — **CEILING reached; no Round 4.**

## Per-seat route outcome (round 3, fresh per-seat resolution)

| Seat | Family / connector | Outcome |
|---|---|---|
| verifier | codex / codex-cli | **completed (ADVISORY)** — lean dispatch; advisory **`Approve`** (verbatim below; `review-board/i87-lean/advisory/.raw/D.5-codex.raw.txt`) |
| verifier | glm / opencode→NeuralWatt | **route-blocked (carried forward)** — B.1 `auth-401-403` (non-transient credential rejection); not re-dispatched |
| verifier | gemini / AGY 1.0.8 | **INFEASIBLE (re-confirmed)** — 1.0.8 < certifying gate 1.1.1; not dispatched |

Only codex completed (advisory) → quorum NOT reached → **HELD**.

## codex (D.5 verifier) advisory verdict — verbatim recovery

> ## Verdict
> Approve
>
> Based solely on the supplied excerpts:
> - **B.1-F1 / D.2-F1b:** Addressed. `family` and `effective_cap` are whitespace-trimmed and
>   case-normalized. `via_agy` accepts only boolean `True` or explicitly recognized normalized
>   strings, eliminating generic string truthiness. Requested modes remain enum-strict.
> - **B.1-F2 / D.2-F2b:** Addressed within the documented trust model. The transmitted renderer
>   stamp must exist and match the dispatch-derived mode; absence or mismatch fails closed.
>   Reverting the unreliable byte-grep avoids false assurance.
> - **B.1-F3:** Addressed. Prompt-mode metadata is confined to declared-intent dispatch-result
>   rows, excluded from lifecycle receipts and evidence labels, and guarded by B9.1 plus
>   unchanged frozen surfaces.
>
> No regression is apparent from the normalization, grep reversion, or conditional recording.
> Legacy rows remain byte-unchanged, and invalid or inconsistent mode data fails validation.
>
> The residual is honestly scoped: stamp equality binds declared renderer mode to dispatch
> mode, but does not cryptographically attest all prompt bytes. That limitation is explicit,
> rests on a stated orchestrator trust boundary, and identifies byte-digest attestation as
> future work rather than implying protection that is not present.
>
> Advisory only; this verdict certifies nothing.

## Board outcome (terminal)

Lifecycle complete: **B.1 (round 1) → D.2 (round 2) → D.5 (round 3), ceiling reached, no
Round 4.** codex advisory arc: B.1 `Request changes` → corrections → D.2 `Request changes`
→ corrections → D.5 **`Approve`**. Across all three rounds, only ONE route-ready non-author
family (codex, advisory) ever completed — glm/NeuralWatt `auth-401-403` (non-transient
credential rejection) and gemini/AGY 1.0.8 (< certifying gate 1.1.1) throughout — so
strict-P3's ≥3 route-ready non-author-family quorum was **never reached**. The canonical
lifecycle verifier emits no `strict_p3_review_complete`; **certification is HELD and none is
claimed.** All advisory findings were fixed (F1/F1b) or correctly resolved (F2→F2b revert +
documented trust boundary) and confirmed by the D.5 verifier; the fixture is 114 PASS with
non-vacuous production mutations. A future strict-P3 board requires a valid NeuralWatt
credential + AGY ≥ 1.1.1 + codex review-workload recovery, against a fresh immutable target.
