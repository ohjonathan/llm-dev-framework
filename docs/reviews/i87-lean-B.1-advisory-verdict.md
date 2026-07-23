---
id: i87-lean-B.1-advisory-verdict
type: review
status: advisory
source: claude
created: 2026-07-22
---

# i87-lean — B.1 ADVISORY, provider-limited review record (round 1 of ≤3)

> **This is an ADVISORY, provider-limited review record — NOT a strict-P3 certification.**
> Strict-P3's ≥3 route-ready non-author-family quorum is **structurally infeasible this
> session** (the Gemini certifying seat requires AGY ≥ 1.1.1 and only AGY 1.0.8 is
> installed). Certification is **HELD**; none is claimed. No `strict_p3_review_complete`
> is emitted. Author family Claude is excluded from countable seats.

**Reviewed target (immutable):** `f1439fa1f4d3218b00c361f8213913b8e8cbca3e` (base `cc13ee8…`).
**External rounds consumed:** 1 of 3 (ceiling 3; never a Round 4).

## Per-seat route outcome (fresh probe, per exact family/provider/connector)

| Seat | Family / provider / connector | Outcome |
|---|---|---|
| peer | codex / OpenAI / codex-cli 0.144.6 | **completed (ADVISORY)** — first attempt timed out (exit 124) on the full-review workload (the #87 failure mode); a **lean** re-dispatch completed with a verdict (recovered from raw stdout; not promoted as an F35 artifact because the lean prompt did not require full verdict frontmatter). Model `gpt-5.6-sol`. |
| adversarial | glm / NeuralWatt / opencode 1.18.3 | **route-blocked** — OpenCode advisory (self-asserted-router) route connected but `opencode_dispatch_failure_class: auth-401-403` (NeuralWatt key present in env + opencode credential configured, but rejected by the endpoint). No verdict. |
| alignment | gemini / Google / AGY 1.0.8 | **INFEASIBLE** — AGY 1.0.8 < certifying gate 1.1.1; not a certifying seat. AGY 1.0.8 direct advisory also blocked (non-interactive host: `agy auth status` → "could not open TTY") and not separately authorized. Not dispatched. |

**Quorum:** 0 route-ready non-author **certifying** families this session (only codex
produced an **advisory** verdict) → strict-P3 quorum NOT reached → **HELD**.

## codex (peer) advisory verdict — verbatim recovery

> ## Verdict
> Request changes
>
> 1. Empty/`None` capability correctly defaults to `full`. However, derivation is
>    case-sensitive and whitespace-sensitive: `Gemini`, `STATIC-INSPECTION`, or padded
>    values silently select `full`. … normalize or reject non-canonical inputs.
> 2. The guard binds the derived mode only to the stamp's assertion, not to the actual
>    prompt bytes. A full prompt carrying an `agentic-lean` stamp would pass … There is
>    also a prompt-file check/use TOCTOU window. Bind a digest of the exact transmitted
>    bytes, validate the rendered structure, or transmit the already-validated bytes …
> 3. Result-row-only, presence-gated enum validation is an appropriate advisory
>    boundary. Its soundness still depends on receipt/evidence serializers and trust
>    calculations explicitly excluding these fields …

(Full verbatim raw capture preserved in-scope: `review-board/i87-lean/advisory/.raw/B.1-codex-peer.raw.txt`.)

## Corrections applied (local PR-review corrections, NOT a new external round)

- **F1 (finding 1) — FIXED.** `derive_prompt_mode` now normalizes the resolved family/cap
  (`strip().lower()`) so non-canonical casing/whitespace cannot silently mis-derive to
  `full`. Never widens the predicate (only canonical values match after normalization).
  Fixture regression `[A-derive] B.1-fix` added.
- **F2 (finding 2) — FIXED (structural bind added; trust boundary documented).** The
  dispatch guard now also refuses (exit 1, before provider execution) when a
  prompt_mode-declared transmitted prompt retains a raw `EXEC-ENVELOPE` delimiter — the
  applied mode is bound to the actual transmitted bytes' structure, not only the stamp's
  self-assertion. Fixture regression `[B-F2]` added. Residual (documented, not a defect):
  the orchestrator that renders + dispatches is trusted for the prompt bytes themselves;
  a malicious orchestrator controls the prompt content regardless of `prompt_mode`, so
  the stamp+structural bind is an advisory-strength integrity check against honest
  mis-renders and cap-strengthening mismatches, not a cryptographic byte attestation.
- **F3 (finding 3) — CONFIRMED by design + the frozen-surface gate.** `prompt_mode` is
  written only on the dispatch-result row (block 1), never on the lifecycle receipt
  (block 2), and B9.1 keeps it out of the evidence-label scan; the capability / trust /
  receipt / run-state / route schemas + verifiers are byte-unchanged vs base
  (G-frozen-1). No downstream serializer consumes `prompt_mode`.

New immutable target for D.2 (round 2) = the correction commit.
