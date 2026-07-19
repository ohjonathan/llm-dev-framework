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
(maintainer, 2026-07-19); real codex + glm dispatches executed through D.5. **Board
outcome: provider-limited INCOMPLETE / certification HELD** — reviewers positive
but the lifecycle verifier fails (see the outcome section + `lifecycle-review-held.md`).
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

## Feasibility outcome — provider-limited INCOMPLETE / certification HELD

> **TERMINAL (2026-07-19).** Supersedes the earlier "AUTHORIZED + RUNNING /
> driven to D.5" wording. The board was dispatched and every reviewer returned a
> positive verdict, but `verify-lifecycle.sh --mode provider-limited-fallback`
> FAILS (exit 1, 11 issues), so verification is **NOT** complete. Authoritative
> outcome record: [`lifecycle-review-held.md`](lifecycle-review-held.md).

The strict ≥3-non-author-family floor cannot be met (Gemini down):

- **Codex seat: route-ready, dispatched** (`codex-cli 0.144.5`) — real B.1/D.2/D.5
  verdicts (codex-peer reached the r3 ceiling, then Approve).
- **GLM seat: route-credentialed, dispatched** — NeuralWatt creds in env; real
  B.1/D.2/D.5 verdicts (B.1 r1 hit an opencode nested-dispatch refusal; hardened
  r2 produced a full Approve).
- **Gemini seat: HARD-BLOCKED and UNCOVERED** (AGY 1.0.8 < 1.1.1; direct Gemini
  retired). The claude-sonnet advisory dispatches were executed as **strict
  receipts** (`strict_p3_candidate: true`), so they do **NOT** function as covering
  `provider_limited_fallback` receipts — the blocked Gemini seats (B.1 alignment,
  D.2 peer, D.5 verifier) remain **undischarged** (`fallback-receipt-missing` ×3).
  Queued for re-adjudication to a real Gemini review when AGY ≥1.1.1 is restored.

So the board carries two real non-author reviews (codex + glm) plus **advisory-only**
author-family reviews that do not cover the Gemini seats. **Board outcome:
provider-limited INCOMPLETE, certification HELD.** Warning-only and NEVER a
strict-P3 claim; the run did **not** complete provider-limited verification and did
**not** close D.5. Moving forward requires either Gemini re-adjudication (AGY
repair + a fresh board round) or a maintainer merge-override with certification
explicitly held — both maintainer decisions.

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
