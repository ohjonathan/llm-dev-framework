---
id: i94-route-B1-feasibility-halt
type: review
status: halted
source: claude
created: 2026-07-18
---

# i94-route — Board-C B.1 feasibility halt (2026-07-18)

**Outcome: strict-P3/Board-C certification HELD — the certifying board cannot be assembled on this host.**
Rounds consumed: **0**. This is a reproduced route infeasibility, not a defect in the slice.
Recorded per the mandatory pre-board feasibility/readiness gate; no families, providers, trust
tiers, or board composition were substituted, and no advisory evidence was upgraded.

## Readiness snapshot (`scripts/cli-probe.sh`, 2026-07-18)

| Certifying seat | Family / route | Status | Detail |
|---|---|---|---|
| peer/adversarial | **codex** (OpenAI/GPT) | FEASIBLE | `codex-cli 0.144.5`; `~/.codex/auth.json` present. |
| alignment/peer | **gemini** (Google via AGY) | **INFEASIBLE** | `agy 1.0.8` → `agy-version-incompatible`. Receipt-bearing AGY dispatch requires **stable AGY 1.1.1+** for the `--print @file` contract; older versions are refused. Direct Gemini CLI dispatch is **retired** after the consumer cutoff — **no legacy fallback is attempted**. `cli-probe: HALT google-family-agy-unavailable (agy_status=version_incompatible)`. |
| adversarial/alignment | **glm** (NeuralWatt via OpenCode) | UNWIRED | `opencode 1.18.3` present; `NEURALWATT_API_KEY` set, but `OPENCODE_BASE_URL` / `OPENCODE_API_KEY` unset — the OpenCode **attested-third-party** route (`route_attestation_profile_id: neuralwatt-opencode-glm-5-2-v1`) is not fully wired. The advisory OpenCode route (`self-asserted-router`) is **not** strict-P3 eligible. |

## Why certification is held

strict-P3 requires **≥3 distinct non-author families** across peer + alignment + adversarial
(author family Claude/Anthropic is excluded). The **Gemini/AGY certifying seat is unavailable**
(AGY version-incompatible; no legal substitute), so the 3-family board cannot be assembled.
Substituting another family, counting the advisory OpenCode route as strict-P3 evidence, or
dispatching a partial board and presenting it as certification would each violate the review
contract. The honest disposition is therefore **certification held** with the evidence preserved.

## Remediation (to enable a real Board-C later)

1. Upgrade **AGY to ≥1.1.1** on the review host (restores the Gemini certifying seat), and/or
2. Wire the **OpenCode attested-third-party** GLM route (`OPENCODE_BASE_URL` + `OPENCODE_API_KEY`
   + NeuralWatt attestation satisfying the verifier) for the adversarial seat.
3. Re-run `scripts/review-seats.sh --check manifests/i94-route.yaml` and the route feasibility
   probes, then dispatch B.1 → D.2 → D.5 within the 3-round ceiling. Certification is recorded
   **only** if `verify-lifecycle --mode strict-p3` emits it.

## Implementation status (independent of the board)

Implementation is verified and locally green: the dedicated fixture passes 31/31 assertions
across all 15 acceptance points (incl. a non-vacuous mutation test), and `scripts/verify-all.sh`
passes (environment skips only). The slice is delivered as **draft PR #239** with #94 OPEN.
