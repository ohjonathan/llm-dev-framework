---
id: eh9-eh12-route-feasibility
type: review
status: in_progress
source: claude
created: 2026-07-18
---

# eh9-eh12 — lifecycle-board route-feasibility record

**Reviewed implementation target:** the eh9-eh12 deliverable content on the live
PR [#241](https://github.com/ohjonathan/llm-dev-framework/pull/241) branch
(`claude/eh9-eh12`), identified by the reviewed-path blob + diff hashes recorded
in `lifecycle-review-held.md` (content-addressed; not by a mutable head SHA).
**Routes PROBED (UTC):** 2026-07-19T07:31:08Z (external transmission was
authorized by the maintainer; route probing performed; no reviewer dispatched —
see outcome).
**Review tier:** lifecycle board (driven by EH-12) — NOT strict-P3 certification.

## Author-family exclusion — SATISFIED (not an infeasibility)

Deliverable author family `claude` (declared in
`manifests/eh9-eh12.yaml`) is excluded from every certifying seat; exclusion is
satisfied by the planned non-author Codex/Gemini/GLM bench. A Claude self-review,
if produced, is advisory-only and never counted.

## Per-seat route readiness (PROBED via scripts/cli-probe.sh @ 2026-07-19T07:31:08Z)

Recorded per exact **account / provider / family / model / connector**. No
provider-wide/slice-wide availability boolean; no silent substitution.

| phase/role(s) | family | account | provider | model | connector (observed) | readiness | reason | observed (UTC) | retry/expiry |
|---|---|---|---|---|---|---|---|---|---|
| B.1 peer, D.2 adversarial, D.5 verifier | codex | not resolved | openai | not resolved | codex CLI `codex-cli 0.144.5` (binary healthy) | **binary healthy; dispatch/auth not completed** | board halted on the Gemini seat before any dispatch; account/auth not confirmed | 2026-07-19T07:31:08Z | re-probe + auth-confirm at dispatch under maintainer authority |
| B.1 alignment, D.2 peer, D.5 verifier | gemini | not resolved | google | not resolved | AGY `agy 1.0.8` | **INFEASIBLE** | `agy 1.0.8` is **version-incompatible** — the framework requires stable AGY ≥1.1.1 for the `--print @file` receipt contract; direct Gemini CLI dispatch is RETIRED post 2026-06-18 consumer cutoff with NO legacy fallback. cli-probe terminal: `HALT google-family-agy-unavailable (agy_status=version_incompatible)`. `LLM_DEV_AGY_DISABLE` unset. | 2026-07-19T07:31:08Z | **operator action required:** repair/upgrade AGY to ≥1.1.1, then re-probe |
| B.1 adversarial, D.2 alignment, D.5 verifier | glm | NeuralWatt (env-provisioned) | neuralwatt (serving provider; attested-third-party) | not resolved (`opencode run --model <provider/model>` at dispatch) | OpenCode `opencode 1.18.3` substrate healthy + NeuralWatt creds PRESENT in env (`NEURALWATT_BASE_URL`/`NEURALWATT_API_KEY` set; values not printed) | **route-credentialed; live verdict not yet probed** | CORRECTION: creds are provisioned via env (global `~/.config/llm-dev/neuralwatt.env`); my earlier file-based "not established" was a FALSE NEGATIVE. A live opencode→NeuralWatt verdict + route-attestation remain to confirm at dispatch. | creds re-checked 2026-07-19T14:20:49Z | live-probe + attest at dispatch |
| author seat (A/C/D.6) | claude | n/a | anthropic | n/a | Claude Code `2.1.215` | excluded from certifying seats | author family — advisory-only if ever self-reviewing | 2026-07-19T07:31:08Z | n/a |

## Feasibility outcome — provider-limited fallback board, AUTHORIZED + RUNNING

The strict ≥3-non-author-family floor cannot be met (Gemini down). The maintainer
authorized (2026-07-19) a **provider-limited-fallback** board:

- **Codex seat: route-ready** (`codex-cli 0.144.5`) — real dispatches (verified:
  B.1 codex peer produced a genuine verdict).
- **GLM seat: route-credentialed** — NeuralWatt creds present in env; real
  dispatch (glm's B.1 attempt hit an opencode nested-dispatch permission refusal;
  retried with a hardened prompt).
- **Gemini seat: HARD-BLOCKED** (AGY 1.0.8 < 1.1.1; direct Gemini retired) →
  **covered by claude-sonnet ADVISORY** fallback receipts (author-family,
  warning-only, NON-COUNTABLE) per explicit maintainer authorization, and queued
  for re-adjudication to a real Gemini review when AGY ≥1.1.1 is restored.

So the board runs with two real non-author reviews (codex + glm) plus an advisory
author-family covering fallback for the blocked Gemini seat, driven to **D.5**.
This is warning-only and NEVER a strict-P3 claim; full D.6 certification would
require the Gemini re-adjudication (AGY repair) or a maintainer certification
decision — out of scope for this D.5-bounded run.

## Rules honored

- No provider-wide or slice-wide availability boolean; each seat carries its own
  exact observed state.
- No silent substitution of family/provider/trust-tier/board-composition —
  default-deny pending explicit maintainer authorization.
- No evidence upgrade; capability scores are NEVER review or certification
  evidence.
- Before any transmission each countable seat must carry an exact
  account/provider/family/model/connector + observation time + retry/expiry.

## Failed routes

- **gemini / google / AGY** — `agy_status=version_incompatible` (`agy 1.0.8` <
  required `≥1.1.1`); `HALT google-family-agy-unavailable`; observed
  2026-07-19T07:31:08Z; retry after AGY repair to ≥1.1.1.
