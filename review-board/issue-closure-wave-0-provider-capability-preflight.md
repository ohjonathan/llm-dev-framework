# Issue-Closure Wave 0 — Provider Capability Preflight

`deliverable_id: issue-closure-wave-0`
`base_sha: 66425afb32bf6f2e3290c342add691429e478477`
`external_transmission_authorization: not_granted`
`date: 2026-07-23`

This preflight records **local** provider tooling state and prepares — but does **not** execute —
external capability probes. No prompt or repository content was transmitted to any provider. Per
Addendum 3 §1, route health is recorded **per account/provider/family/model/connector**; a
provider-wide or slice-wide availability boolean is forbidden and is not used here. Capability
probes are **not** lifecycle reviews and never count as strict-P3 evidence.

## 1. Local tooling inventory (versions; no credential values)

| Tool | Observed | Expected (kickoff) | Note |
|---|---|---|---|
| `agy --version` | **1.0.8** | ≥ 1.1.1 (prev. 1.1.5) | **Below the certifying gate.** AGY < 1.1.1 has repeatedly blocked certifying-seat eligibility this cycle (Move-6 slices). |
| `opencode --version` | **1.18.4** | present (prev. 1.17.18) | Present; newer than previously observed. |
| `codex --version` | **codex-cli 0.144.6** | present (prev. 0.144.4) | Present; newer than previously observed. |

Configuration presence (names only — values never read or printed):

| Variable | State |
|---|---|
| `NEURALWATT_API_KEY` | configured |
| `NEURALWATT_BASE_URL` | configured |
| `ANTHROPIC_BASE_URL` | configured |
| `OPENAI_API_KEY` | missing |
| `ANTHROPIC_API_KEY` | missing |

## 2. Local harness fixtures (harness readiness ONLY — not route readiness)

Run in the Wave-0 worktree at `66425af`. All exit 0. Local success demonstrates that the dispatch
harness and verifier predicates are wired correctly; it does **not** prove any provider route is
reachable or produces verifier-recognized evidence.

| Fixture | Exit | Result |
|---|---|---|
| `examples/model-routing-redaction-fixture.py` | 0 | OK (also the #218 evidence gate) |
| `examples/verdict-shape-predicate-fixture.py` | 0 | OK |
| `examples/grep-code-only-comment-aware-fixture.sh` | 0 | PASS |
| `examples/strip-comments-invariant-fixture.py` | 0 | PASS |
| `examples/fix-summary-regression-fixtures/issue-187-active-field-count-regression.sh` | 0 | PASS (correct path; the kickoff's `examples/issue-187-…` bare path does not exist) |

## 3. Per-route capability matrix

Status vocabulary: `route_ready` (supported dispatch path produced verifier-recognized evidence) ·
`blocked` (probed and failed with a recorded reason) · `unprobed_authorization_required` (not probed
because external transmission is unauthorized). A successful bare-CLI response alone is **not**
`route_ready`.

| Route key | Family | Model | Connector / dispatch path | Account/creds | Local health signal | Status |
|---|---|---|---|---|---|---|
| `codex` | GPT / OpenAI (codex-cli) | (per board plan) | direct-exec via `codex` CLI | `OPENAI_API_KEY` unset locally; codex-cli 0.144.6 present | CLI present; not exercised | **`unprobed_authorization_required`** |
| `gemini_via_agy` | Gemini | (per board plan) | `agy` CLI → `dispatch-family-review.sh` | AGY 1.0.8 (**< 1.1.1 gate**) | CLI present but version-gated | **`unprobed_authorization_required`** (readiness risk: version below certifying gate) |
| `glm_via_opencode_neuralwatt` | GLM (attested-third-party; S6a profile `neuralwatt-opencode-glm-5-2-v1`) | glm-5.2 | `opencode` → NeuralWatt → `dispatch-family-review.sh` | `NEURALWATT_API_KEY` + `NEURALWATT_BASE_URL` configured | opencode 1.18.4 present; creds present | **`unprobed_authorization_required`** |

Every external route is `unprobed_authorization_required` — **not** `unavailable`. The AGY version
shortfall is recorded as a readiness risk, not as the route's status, because the route was not
probed.

## 4. Prepared probe packet (NOT sent)

If bounded external transmission is later authorized, the minimal synthetic probe is:

- **Data transmitted:** a small **synthetic** review prompt over a fixed synthetic diff/artifact
  (no repository source, no secrets, no `.env`/config values, no unrelated repo data). The prompt
  asks for a structured verdict on the synthetic artifact only.
- **Exact destinations:**
  - `codex` → OpenAI (codex-cli default endpoint).
  - `gemini_via_agy` → Google/Gemini via the `agy` CLI.
  - `glm_via_opencode_neuralwatt` → NeuralWatt (`NEURALWATT_BASE_URL`) via `opencode`, model glm-5.2.
- **Evaluated per route (route-ready criteria):** process + auth readiness; structured
  final-message extraction; transcript/receipt provenance; verdict-shape compatibility; sandbox &
  filesystem behavior; and whether the supported dispatch path (`dispatch-family-review.sh`,
  `verify-family-dispatch.sh --require-complete`) produces verifier-recognized evidence with an
  S6a attestation profile + same-capture live-probe sidecar.

## 5. Strict-P3 seat eligibility (recorded, not asserted)

- A route becomes a **countable strict-P3 seat** only when (a) it is `route_ready` with
  verifier-recognized evidence, (b) it belongs to an eligible trust tier
  (`first-party-native` or `attested-third-party`), and (c) it is a **non-author** family for the
  slice under review. Author-family exclusion is universal.
- The implementation orchestrator may run external dispatches **as dispatcher only**; it must not
  count its own family as a review/verifier seat. Capability probes are not lifecycle rounds.
- Strict-P3 quorum requires **≥ 3 distinct route-ready non-author families**. With zero routes
  probed, quorum feasibility is **undetermined** (not "infeasible", not "feasible").

## 6. Disposition

`external_transmission_authorization: not_granted` → all three routes remain
`unprobed_authorization_required`; no probe was executed; strict-P3 quorum feasibility is
undetermined pending authorization. This is the authorization-limited path — provider unavailability
was **not** treated as `input_missing`.
