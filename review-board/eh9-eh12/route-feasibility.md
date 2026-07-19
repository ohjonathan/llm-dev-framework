---
id: eh9-eh12-route-feasibility
type: review
status: in_progress
source: claude
created: 2026-07-18
---

# eh9-eh12 — lifecycle-board route-feasibility record

**Reviewed target SHA:** `cf3dc6eb8877f7e3c23ad5d7f4d9a2a48cdcb5ab` (branch
`claude/eh9-eh12`, 3 commits ahead of `origin/main` `d0119453`).
**Observation time (UTC):** 2026-07-19T05:59:48Z.
**Review tier:** lifecycle board (driven by EH-12) — NOT strict-P3 certification.

## Author-family exclusion (evaluated before author selection and required again
## before any certifying board)

- Deliverable author family: **claude** (Claude/Anthropic). Declared in
  `manifests/eh9-eh12.yaml` `authorship.deliverable_author_families: [claude]`.
- Claude is **excluded from every certifying seat**. Claude/Anthropic therefore
  **cannot supply a countable non-author certifying seat** on this board. A
  Claude self-review would be **advisory-only** and is labeled as such; it
  certifies nothing and grants no merge/release authority.
- Offline seat-plan (`scripts/review-seats.sh --check manifests/eh9-eh12.yaml`):
  no GAP lines — B.1/D.2 peer+alignment+adversarial and D.5 ≥3 verifier families
  are populated by non-author families; `fast-path` consolidation (no B.3/D.3
  meta-consolidator seat required).

## Required family/provider composition (proposed) and per-seat route readiness

Route readiness is recorded per **exact account / provider / family / model /
connector** — never a provider-wide or slice-wide availability boolean. All seats
below are **UNPROBED**: external review transmission is **not authorized** by the
kickoff, and no credentialed live probe is required or was run. Substitutions
outside a pre-authorized envelope are **default-deny**.

| phase | role | family | provider (class) | model | connector | readiness | reason | observed (UTC) | retry/expiry |
|---|---|---|---|---|---|---|---|---|---|
| B.1 | peer | codex | openai | (resolve at dispatch) | codex CLI (PATH stem allowlist) | UNPROBED | external transmission unauthorized; no credentialed probe run/required | 2026-07-19T05:59:48Z | re-probe at dispatch under maintainer authorization |
| B.1 | alignment | gemini | google | (resolve at dispatch) | approved AGY route | UNPROBED | external transmission unauthorized; no credentialed probe run/required | 2026-07-19T05:59:48Z | re-probe at dispatch under maintainer authorization |
| B.1 | adversarial | glm | (serving provider) | (resolve at dispatch) | OpenCode + serving provider (attestation required to be countable) | UNPROBED | external transmission unauthorized; no credentialed probe run/required | 2026-07-19T05:59:48Z | re-probe at dispatch; countable only if route+attestation satisfy the current verifier |
| D.2 | adversarial | codex | openai | (resolve at dispatch) | codex CLI | UNPROBED | as above | 2026-07-19T05:59:48Z | re-probe at dispatch |
| D.2 | peer | gemini | google | (resolve at dispatch) | approved AGY route | UNPROBED | as above | 2026-07-19T05:59:48Z | re-probe at dispatch |
| D.2 | alignment | glm | (serving provider) | (resolve at dispatch) | OpenCode + serving provider | UNPROBED | as above | 2026-07-19T05:59:48Z | re-probe at dispatch |
| D.5 | verifier | codex | openai | (resolve at dispatch) | codex CLI | UNPROBED | as above | 2026-07-19T05:59:48Z | re-probe at dispatch |
| D.5 | verifier | gemini | google | (resolve at dispatch) | approved AGY route | UNPROBED | as above | 2026-07-19T05:59:48Z | re-probe at dispatch |
| D.5 | verifier | glm | (serving provider) | (resolve at dispatch) | OpenCode + serving provider | UNPROBED | as above | 2026-07-19T05:59:48Z | re-probe at dispatch |

## Rules honored

- No provider-wide or slice-wide availability boolean is used; each seat carries
  its own exact route line.
- No family/provider/trust-tier/board-composition substitution is made; any such
  substitution is default-deny pending explicit maintainer authorization.
- Capability scores are **never** treated as review or certification evidence.
- The route readiness above must be re-evaluated (re-probed) at dispatch time —
  before author selection and again before any certifying board round.

## Failed routes

None recorded — no route was probed or dispatched (external transmission
unauthorized; see `lifecycle-review-held.md`).
