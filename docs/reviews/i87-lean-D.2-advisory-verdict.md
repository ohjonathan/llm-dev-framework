---
id: i87-lean-D.2-advisory-verdict
type: review
status: advisory
source: claude
created: 2026-07-23
---

# i87-lean — D.2 ADVISORY, provider-limited review record (round 2 of ≤3)

> **ADVISORY, provider-limited — NOT strict-P3 certification.** Quorum remains
> structurally infeasible (Gemini certifying seat needs AGY ≥ 1.1.1; only 1.0.8 present).
> Certification **HELD**; none claimed. Author family Claude excluded from countable seats.

**Reviewed target (immutable):** `d4851c5` (B.1 corrections). **External rounds consumed:** 2 of 3.

## Per-seat route outcome (round 2, fresh per-seat resolution)

| Seat | Family / connector | Outcome |
|---|---|---|
| peer (code-review) | codex / codex-cli | **completed (ADVISORY)** — lean re-dispatch (first round-2 attempt hit the round-2 artifact-path-citation guard; corrected + re-dispatched); advisory **`Request changes`** (verbatim below; `review-board/i87-lean/advisory/.raw/D.2-codex.raw.txt`) |
| adversarial | glm / opencode→NeuralWatt | **route-blocked (carried forward)** — B.1 `auth-401-403` is a non-transient credential rejection; not re-dispatched (a fresh attempt with the same rejected key would 401 identically) |
| alignment | gemini / AGY 1.0.8 | **INFEASIBLE (re-confirmed)** — `agy --version` = 1.0.8 < certifying gate 1.1.1; not dispatched |

Only codex completed (advisory) → quorum NOT reached → **HELD**.

## codex (D.2) advisory verdict — verbatim recovery

> ## Verdict
> Request changes
>
> F1 is sound: normalizing `family` and `effective_cap` before comparison removes
> case/whitespace-dependent derivation. This assumes `via_agy` is already a strict
> boolean; if it can be a string, `"false"` is truthy and must be rejected or normalized …
>
> F2 does not fully bind the selected mode to the transmitted bytes. Stamp equality plus
> absence of a shared delimiter proves only that *some* rendering occurred. A renderer
> could remove the delimiter, stamp `agentic-lean`, but accidentally retain or insert the
> full envelope; the guard would pass … Compare the transmitted prompt with an
> independently rendered expected result, or include and validate a mode/version-specific
> marker or digest derived from the substituted region.
>
> The unrestricted fixed-string grep also introduces a false-positive path: quoted source,
> user content, or review material containing `LLM-DEV:EXEC-ENVELOPE` anywhere in the
> canonical prompt will fail despite correct rendering. Conversely, deletion or mutation of
> only the delimiter can false-negative …
>
> The dispatch-result-only, presence-gated recording described here raises no new firewall
> concern, and F1 itself is deterministic. The remaining determinism/integrity gap is F2's
> inability to distinguish the two rendered byte forms.

## Corrections applied (local PR-review corrections, NOT a new external round)

- **F1b — FIXED.** `derive_prompt_mode` now coerces `via_agy` to a STRICT truthy signal
  (`via_agy is True` or the strings `1`/`true`/`yes`); a falsey string (`"false"`/`"0"`)
  no longer selects lean via Python string-truthiness. Fixture regressions `[A-derive]
  D.2-fix` (both directions) added.
- **F2b — the buggy byte-grep was REVERTED.** codex correctly identified that the
  unrestricted `grep 'LLM-DEV:EXEC-ENVELOPE'` false-positives on any prompt that
  legitimately quotes the delimiter (e.g. a review OF this slice) and still does not fully
  bind bytes↔mode. The dispatch guard now keeps the stamp-vs-derived binding (which catches
  cap-strengthening / unrendered-prompt mismatches) and **documents the trust boundary
  honestly**: the orchestrator that renders + dispatches is trusted for the prompt bytes,
  and `prompt_render.render()` itself fails closed if an `EXEC-ENVELOPE` delimiter survives,
  so a renderer-produced prompt is structurally clean by construction. A true byte
  attestation (renderer-emitted digest of the rendered region, recomputed at dispatch) is
  recorded as **future work**. Fixture `[B-D2fix]` proves a prompt quoting the delimiter is
  no longer false-rejected.

Fixture now **114 PASS** (mutations non-vacuous). New immutable target for D.5 = the D.2
correction commit.
