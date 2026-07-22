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

## Round 2 (limited 2-family) — target `07a0a40`, external round 2 of 3

gemini/AGY still unavailable; the maintainer approved a **limited 2-family**
(codex + glm) review against the R4 head `07a0a40`. **codex/peer completed**
(`r2-B.1-codex-peer.raw.txt`); **glm/adversarial again timed out** on the full
packet (~21 min, stopped) — glm/NeuralWatt cannot complete the full-size review
packet on this route. Still **NOT strict-P3**, certification **HELD**;
`r2-B.1-provider-limited-record.yaml` records the re-adjudication.

codex confirmed the R4 fixes are correct **narrowly** and found **9 more findings**
(7 major + 2 minor) — valid robustness edge cases with **low practical impact on the
real corpus** (uniform, well-formed YAML with `Z` timestamps + `capture_id`s):

1. **[#9, fixed]** committed codex raw files carried markdown trailing whitespace →
   broke `git diff --check` (manifest `G-branch-1`). **Fixed** here (whitespace
   stripped; content preserved; gate green again).
2. two byte-identical id-less **failed** rows hash to one identity (content-addressed
   from R4-F4) → undercounts the "N timeouts" and conflicts with the "id-less rows are
   unique" spec text.
3. ordering uses `isoformat()` lexically, not the instant → mixed-timezone timestamps
   (e.g. `+00:00` vs `-05:00`) mis-order; chain-rank only covers exact ties + not the
   unknown-time-predecessor case.
4. `supersedes`-direction edges aren't time-checked (successor-before-predecessor
   passes); a duplicate-snapshot collapse can drop one linkage direction and hide a
   cycle.
5. type-tagged signature still collapses `{1:x}` vs `{'1':x}` (int vs str dict key),
   and `repr(set)` is `PYTHONHASHSEED`-dependent (non-deterministic).
6. `round: null` (present-but-null) is treated as missing (graceful) rather than
   malformed; duplicate YAML keys are silently last-wins.
7. blockage is reported `declared` when any trailing obs (not just the final) declares
   a block.
8. contradictory target aliases (`reviewed_target_sha` vs `target_sha`) are
   precedence-selected instead of failing closed.
9. `model_used` is an undocumented third model-identity fallback (spec allows only
   `model_id`, `resolved_model`).

Codex again found **no** hidden write, availability boolean, route selection, trust
upgrade, certification claim, or frozen-surface change. **Disposition (R6): ALL nine
findings are fixed** (maintainer chose "fix, then merge-override with certification
held"), each with a fixture regression `[G1]`..`[G8]` (plus the `[#9]` whitespace-gate
fix), fixture **56 → 74 assertions**:

1. **[#9]** committed-whitespace gate break → whitespace stripped (content preserved).
2. **[G1]** id-less identity is unique-per-row again (no undercount of identical
   id-less failures); input-order independence comes from a content-hash order
   tiebreak, not the identity.
3. **[G2]** ordering is by the actual **instant** (POSIX timestamp), not lexical
   `isoformat()`; chain rank precedes the instant so a supersession predecessor
   (even with unknown time) is never ordered after its successor.
4. **[G3a/G3b]** the `supersedes` direction is time-checked too, and duplicate-snapshot
   linkage is **unioned** on collapse so no edge is dropped (a cycle hidden across
   snapshots is caught).
5. **[G4a/G4b]** the conflict signature is a type-preserving, order-stable **canonical**
   form: int vs str dict keys no longer collapse, and set-valued fields are
   deterministic across `PYTHONHASHSEED`.
6. **[G5a/G5b]** `round: null` (present-but-null) and duplicate YAML keys fail closed.
7. **[G6]** blockage reflects the **final** observation (`observed-failures` when the
   last trailing record declares no block).
8. **[G7]** contradictory reviewed-target aliases fail closed.
9. **[G8]** `model_used` is no longer a model-identity fallback (spec: `model_id`,
   then `resolved_model`).

Re-verified after R6: fixture **74/0**; real corpus unchanged (55 deliverables / 271
seats / 568 observations, exit 0, byte-identical across runs). Still provider-limited,
**NOT** strict-P3, certification **HELD**.
