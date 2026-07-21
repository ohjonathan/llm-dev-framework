---
id: i124-fb-B.1-advisory-verdict
type: review
status: active
source: claude
created: 2026-07-21
---

# i124-fb — B.1 ADVISORY verdict (provider-limited; NOT strict-P3)

**This is an advisory, provider-limited review record — not a strict-P3
certification and not certification evidence.** Maintainer-authorized external
Board-C transmission was attempted against frozen target
`41b7d766bb5db9a1e3adf02da7dd487089130feb`. Of the three B.1 seats declared in the
manifest (`codex:peer`, `gemini:alignment`, `glm:adversarial`):

- **codex (peer, OpenAI/`gpt-5.5`) — completed.** Real external review; delivered
  8 findings (raw: `review-board/i124-fb/advisory/B.1-codex-peer.raw.txt`).
- **gemini (alignment, Google/AGY) — route-blocked (timeout).** A minimal probe
  hung ~14 min and was stopped — the gemini-AGY mid-lifecycle death #124 is about.
- **glm (adversarial, NeuralWatt/OpenCode/`glm-5.2`) — route-degraded.**
  Authenticated (minimal probe returned `ok`) but stalled on the full review
  packet (~33 min, no output) and was stopped.

**Outcome:** strict-P3 is unreachable (only 1 of ≥3 required non-author certifying
families completed; substitution default-denied; advisory coverage never fills a
missing certifying seat). **Certification is HELD.** External review rounds
consumed: **1** of 3. See `review-board/i124-fb/advisory/B.1-provider-limited-record.yaml`
(+ its `re_adjudication_queue`) for the mechanical record.

## codex advisory findings (all addressed on the R4 head)

Codex's peer review found 7 real code issues + 1 doc issue; **all were fixed** in
correction round **R4** on a new immutable target (see the implementation log),
each with an added fixture regression `[F1]`..`[F7]`:

1. **[F1]** flat filenames with the phase not the last token split the cross-phase
   seat → deliverable derivation now strips the phase token anywhere.
2. **[F2]** competing successors (`A.superseded_by=B` while another `supersedes:[A]`)
   were accepted → now fail closed (`competing_successors`).
3. **[F3]** supersession edges were ignored when ordering on a timestamp tie → a
   chain-rank tiebreak now orders predecessor before successor.
4. **[F4]** id-less rows tie-broke on row index (input-order-dependent) → synthetic
   identity is now content-addressed (order-independent).
5. **[F5]** `default=str` let distinct non-JSON-native values collapse in the
   conflict signature → now type-tagged.
6. **[F6]** an empty-string `supersedes_capture_ids` element was silently dropped →
   now fails closed.
7. **[F7]** an invalid-UTF-8 file produced a traceback (exit 1) → now caught and
   failed closed (exit 65).
8. (doc) unrelated i123-tele control-history drift (R1/R2 → "R1/R2/R3") → reverted.

Codex found **no** hidden write, provider-wide availability boolean, route-selection
behavior, certification/trust claim, or frozen-surface modification.
