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
(`claude/eh9-eh12`), content-addressed per-round via the dispatch-result +
lifecycle-receipt records under `review-board/eh9-eh12/` (each receipt carries
input/output_artifact_sha256 + prompt_sha256), not by a mutable head SHA.
**Routes PROBED (UTC):** 2026-07-19T07:31:08Z; external transmission AUTHORIZED
(maintainer, 2026-07-19) and the board is RUNNING — real codex + glm dispatches
have executed (see the outcome section + the review-board round records).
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
| B.1 peer, D.2 adversarial, D.5 verifier | codex | ChatGPT auth (live) | openai | codex CLI default (--model auto) | codex CLI `codex-cli 0.144.5` | **route-ready; DISPATCHED** | real B.1 peer dispatches completed (r1 + r2), verdicts + receipts appended; auth + egress confirmed live | 2026-07-19 (dispatched) | re-verify per round |
| B.1 alignment, D.2 peer, D.5 verifier | gemini | not resolved | google | not resolved | AGY `agy 1.0.8` | **INFEASIBLE** | `agy 1.0.8` is **version-incompatible** — the framework requires stable AGY ≥1.1.1 for the `--print @file` receipt contract; direct Gemini CLI dispatch is RETIRED post 2026-06-18 consumer cutoff with NO legacy fallback. cli-probe terminal: `HALT google-family-agy-unavailable (agy_status=version_incompatible)`. `LLM_DEV_AGY_DISABLE` unset. | 2026-07-19T07:31:08Z | **operator action required:** repair/upgrade AGY to ≥1.1.1, then re-probe |
| B.1 adversarial, D.2 alignment, D.5 verifier | glm | NeuralWatt (env-provisioned) | neuralwatt (attested-third-party) | neuralwatt/glm-5.2 | OpenCode `opencode 1.18.3` + NeuralWatt env creds (`NEURALWATT_BASE_URL`/`NEURALWATT_API_KEY`) | **route-credentialed; DISPATCHED** | real dispatch executed — B.1 r1 ran but opencode refused a nested-dispatch tool call so no verdict was written; retried r2 with a hardened prompt (no nested dispatch; always emit verdict) | 2026-07-19 (dispatched) | monitor opencode tool-permission behavior |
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
