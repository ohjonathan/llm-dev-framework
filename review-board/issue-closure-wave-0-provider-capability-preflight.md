# Issue-Closure Wave 0 — Provider Capability Preflight

`deliverable_id: issue-closure-wave-0`
`base_sha: 66425afb32bf6f2e3290c342add691429e478477`
`external_transmission_authorization: granted_bounded_synthetic (2026-07-24)`
`date: 2026-07-23 (probes executed 2026-07-24)`

This preflight records local provider tooling state and, after the maintainer authorized bounded
synthetic probes (2026-07-24), the results of those probes. Only synthetic, non-secret data was
transmitted; no repository source, credential value, `.env`, or private configuration was sent. Per
Addendum 3 §1, route health is recorded **per account/provider/family/model/connector**; a
provider-wide or slice-wide availability boolean is forbidden and is not used here. Capability
probes are **not** lifecycle reviews and never count as strict-P3 evidence (SC-2: capability scores
never promote trust). **Terminal disposition: provider-limited** (maintainer-accepted 2026-07-24).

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
| `codex` | GPT / OpenAI (codex-cli) | (per board plan) | direct-exec via `codex` CLI | codex-cli 0.144.6 present | cli-probe: canonical flags confirmed; capability-assess is NeuralWatt-catalog-only so codex was not route-dispatched | **`cli_ready — route dispatch unverified`** |
| `gemini_via_agy` | Gemini | (per board plan) | `agy` CLI → `dispatch-family-review.sh` | AGY 1.0.8 (**< 1.1.1 gate**) | cli-probe HALT `google-family-agy-unavailable` (`agy_status=version_incompatible`); framework refuses receipt-bearing dispatch below 1.1.1 | **`blocked`** |
| `glm_via_opencode_neuralwatt` | GLM (attested-third-party; S6a profile `neuralwatt-opencode-glm-5-2-v1`) | glm-5.2 | `opencode` → NeuralWatt → `dispatch-family-review.sh` | `NEURALWATT_API_KEY` + `NEURALWATT_BASE_URL` configured | live-probe PASS: glm-5.2 produced a verdict + S6a sidecar via the supported path | **`route_ready`** |

Route-ready count = **1** (GLM). codex is CLI-ready but produced no board-dispatch evidence in this
bounded pass; AGY is `blocked` because the framework refuses receipt-bearing dispatch at 1.0.8 and
**no ≥1.1.1 build exists locally** (highest on disk is 1.1.0 — below the gate and the #198-buggy
build that was deliberately replaced by the 1.0.8 wrapper). Fewer than three eligible non-author
families are route-ready → strict-P3 quorum is **not met** (provider-limited).

Note: GLM's `route_ready` status is a *dispatch-path* signal (the live-probe verdict + S6a sidecar).
The advisory capability probe separately scores GLM's **falsifier role a failure**
(`5/avoid`, `fixture-workspace-mutated`, ×3) and **builder role a failure** (`39/avoid`,
`cli-missing`); it scores well only as orchestrator/reviewer/advisor (~81–90). Route-readiness ≠
role-capability, and advisory scores never count as strict-P3 evidence (SC-2). A reviewer/advisor
seat is the defensible GLM use; do not read `route_ready` as falsifier-capable.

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

## 6. Executed bounded probes (2026-07-24)

Maintainer authorized bounded synthetic probes; the following ran in the Wave-0 worktree. Only
synthetic, non-secret data was transmitted.

| Probe | Scope | Result |
|---|---|---|
| `scripts/cli-probe.sh` | local, no transmission | exit 1 — codex/opencode canonical flags OK; **AGY HALT `google-family-agy-unavailable` (`version_incompatible`)** |
| `examples/model-routing-neuralwatt-opencode-live-probe.py` | GLM/qwen via opencode→NeuralWatt (synthetic) | **exit 0 — glm-5.2 + S6a sidecar PASS**, qwen PASS |
| `scripts/llm-dev capability assess --mode live` | advisory NeuralWatt-catalog capability scoring | exit 0 — GLM/Kimi/Qwen ~90 (advisory); **falsification recommendation `unavailable`, 0/3 families** completed the seeded contracts. Report of record: `docs/reports/model-capability/cap-20260724T063514Z.md` (committed); raw `.json` + transcripts preserved locally under `.llm-dev/capability-runs/` (uncommitted). Note: the `llm-dev capability assess` run scaffolded untracked helper files `scripts/model-capability-cli.py` + `examples/model-capability-cli-fixture.py` — left untracked, out of Wave-0 scope. |

Advisory capability scores never promote trust (SC-2) and are not lifecycle evidence.

## 7. Disposition

`external_transmission_authorization: granted_bounded_synthetic`. GLM (`route_ready`) is the only
family with verifier-recognized route evidence; codex is CLI-ready but route-dispatch-unverified;
AGY is `blocked` (`version_incompatible`, no ≥1.1.1 available). **Fewer than three eligible
non-author families are route-ready → strict-P3 quorum is NOT met.** Per the maintainer decision
(2026-07-24), Wave 0 takes the **provider-limited** path: certification is HELD and all release
actions remain maintainer-deferred; no evidence was upgraded or relabeled. This is not
`input_missing` — provider unavailability was recorded, not treated as a halt. To make strict-P3
quorum feasible, a certifying AGY (≥1.1.1, with the #198 sandbox regression resolved) or a third
distinct eligible non-author route would be required.

**`verify-all.sh` reproducibility note.** `verify-all.sh` PASSED in this NeuralWatt-configured
environment, but `examples/model-routing-opencode-fixture.py` runs **un-gated** — it is not behind
`LLM_DEV_VERIFY_LIVE_PROBES=1` like its sibling `model-routing-neuralwatt-opencode-live-probe.py` —
so a default `verify-all.sh` makes a live network call and can hang on a host without provider
config. This is a **pre-existing framework robustness gap**, not introduced by Wave 0, and gating it
is product/harness code outside Wave 0's docs-only scope; recommended to track as its own issue.
