---
id: model-routing-and-tooling-abstraction-tracker
deliverable_id: model-routing-and-tooling-abstraction
type: tracker
status: active
date: 2026-06-20
depends_on:
  - model-routing-and-tooling-abstraction-proposal
---

# Model Routing And Tooling Abstraction Tracker

Proposal: `docs/model-routing-and-tooling-abstraction-proposal.md`
Review board: `review-board/model-routing-and-tooling-abstraction-B.3-verdict.md`
PR: https://github.com/ohjonathan/llm-dev-framework/pull/80

This tracker is the meta-orchestrator roadmap for implementing PR #80. It
preserves the advisory review board's remaining obligations and converts the
proposal's rollout slices into implementation-ready work packages.

The implementation must keep the PR #80 north-star tuple intact:

```yaml
family: <model lineage>
serving_provider: <data/compliance boundary>
execution_cli: <receipt-producing tool>
wire_protocol: <transport metadata>
evidence_trust_tier: <strict-P3 eligibility gate>
```

## Meta-Orchestrator Contract

The meta-orchestrator owns slice order, scope boundaries, handoff quality, and
review-board escalation. It must not allow implementation slices to collapse
the four identity layers back into a single family/provider/CLI shortcut.

Non-negotiable invariants:

- `family` remains the sole lineage/cardinality axis.
- `serving_provider` is compliance/data-boundary metadata, not cardinality.
- `execution_cli` is executable provenance, not model lineage.
- `wire_protocol` is transport metadata, not provenance or cardinality.
- `evidence_trust_tier` is verifier-derived or clamped, never author-trusted.
- Adopter route profiles are operator configuration, not evidence; they may
  select approved routes but cannot promote trust tier, add cardinality, or let
  an active orchestrator bypass P14 by pinning another provider's model.
- Historical receipts are not restamped, retroactively upgraded, or
  retroactively downgraded.
- New non-first-party or router-mediated routes start advisory/dogfood unless a
  strict-P3-capable board approves an attestation mechanism and fixture matrix.

## Board Posture

- The PR #80 board was advisory and non-strict-P3 by construction.
- The Gemini adversarial blockers were downgraded for proposal-only scope; the
  same issues become executable risks once verifier, schema, allowlist, or
  cardinality code changes.
- Any implementation touching `provider_equivalence.py`,
  `verify-family-dispatch.sh` executable allowlists, or strict-P3 provider
  cardinality requires a strict-P3-capable review board.
- Advisory, non-cardinality substrate allowlist widening may use the available
  provider-limited board strength when the author family makes true strict-P3
  impossible, but it must declare `strict_p3_certified: false` and
  `merge_authority: recommendation_only`.
- Implementation PRs may use proposal/advisory review for docs-only planning,
  but runtime/schema/verifier changes must not merge on advisory evidence alone.

## Slice Dependency Graph

```text
S1 Contract and gate
  -> S2 Redaction
       -> S3 OpenCode advisory substrate (implemented)
            -> S4a Neuralwatt + OpenCode dogfood (implemented)
            -> S4 GLM dogfood
       -> S5 Claude Code Router exploration
S6 Strict-P3 promotion depends on S1-S5 plus independent attestation design.
```

`S1` is mandatory first. `S2` should land before any real secret-bearing
provider configuration. `S3` is implemented as the first OpenAI-compatible
substrate, directly against dispatch intents rather than route profiles. `S4`
can dogfood GLM only after the framework can represent advisory routed evidence
safely. `S5` may run in parallel only if it remains probe-only and lower-trust.
`S6` is last. Adopter route profiles and first-run setup should not land as an
S2.5 runtime slice; they belong in the v2.0 route planner because they affect
role capability matching, model policy, connector fallback, and operator
failure choices.

## Implementation Slices

| Slice | Purpose | Branch suggestion | Primary paths | Required evidence | Review gate | Exit criteria |
| --- | --- | --- | --- | --- | --- | --- |
| S1 Contract and gate | Add the receipt/schema/verifier vocabulary for `serving_provider` and `evidence_trust_tier` while preserving current strict-P3 behavior. | `codex/model-routing-contract-gates` | `manifest/`, `templates/02-phase-dispatch-handoff.md`, `scripts/verify-family-dispatch.sh`, `scripts/verify-lifecycle.sh`, fixtures, docs | Fixture matrix for legacy-missing fields, forged trust tier, trust/lifecycle mapping, family alias/cardinality constraints, and model-restriction keying. | Strict-P3-capable board required if verifier/lifecycle/schema behavior changes. | Existing receipts still verify; missing fields are display-only `legacy-unattested`; stored tier overstatements fail or clamp; cardinality remains family-derived. |
| S2 Redaction | Define detectable secret redaction and endpoint-origin audit/redaction contracts before accepting OpenAI-compatible provider config. | `codex/model-routing-redaction` | `scripts/verify-family-dispatch.sh`, redaction helpers, fixtures, templates, docs | Fixtures for API keys, bearer headers, env snapshots, high-entropy tokens, endpoint-origin hashes, public opt-out origins, stderr/raw/prompt/artifact leaks. | Strict-P3-capable board if verifier gates change; security-focused adversarial seat required. | Secret-bearing config cannot pass unredacted; endpoint audit remains possible through coarse labels/hashes without leaking internal URLs. |
| S3 OpenCode advisory substrate | Implement OpenCode as the first OpenAI-compatible execution CLI substrate, defaulting arbitrary provider routes to `self-asserted-router`. | `codex/opencode-advisory-substrate` | `scripts/dispatch-family-review.sh`, `scripts/verify-family-dispatch.sh`, `scripts/cli-probe.sh`, capability fixtures, docs | Closed in S3: mocked OpenAI-compatible provider fixture; headless prompt-to-stdout verdict shape; inline config isolation; secret redaction; auth/404/429/5xx/timeout/malformed-output classifications. | Strict-P3-capable board for allowlist/dispatch changes; no strict-P3 eligibility unless S6 later promotes. | Implemented: OpenCode dispatch produces advisory receipts with honest tuple metadata; `family: opencode` is rejected; provider cardinality does not derive from OpenCode or serving provider. |
| S4a Neuralwatt + OpenCode dogfood | Add a Neuralwatt-served open-source model lineage through OpenCode as advisory/dogfood evidence. | `codex/neuralwatt-opencode-dogfood` | OpenCode dispatcher/verifier predicates, model family restrictions, fixtures, live probe docs, operator docs | Mocked Qwen/Neuralwatt route fixture; live probe skipped unless Neuralwatt env is present; model id restriction; no reasoning/secret leakage; quota/timeout classification. | Provider-limited/recommendation-only board unless a true strict-P3-capable board is available; no strict-P3 eligibility unless S6 later promotes. | `family: qwen` is represented honestly; `neuralwatt` is a serving provider, not a family; OpenCode remains tooling; evidence remains advisory. |
| S4 GLM dogfood | Add GLM through one reviewed serving provider as advisory/dogfood evidence first. | `codex/glm-dogfood-routing` | model family restrictions, dispatch fixtures, provider probe docs, GLM docs/examples | Live provider probe; mocked failure matrix; model id restriction for chosen provider; no reasoning/secret leakage; quota/timeout classification. | Strict-P3-capable board if adding family/cardinality support; advisory board acceptable only for docs/probe notes. | `family: glm` is represented honestly; `zai`/`neuralwatt` are serving providers, not families; GLM evidence remains advisory unless S6 promotes. |
| S5 Claude Code Router exploration | Probe router-mediated Claude Code as tooling while keeping it lower-trust. | `codex/claude-code-router-exploration` | probe docs, optional experimental fixtures, no default allowlist widening without named exception | Probe route detection; `ANTHROPIC_BASE_URL`/router/proxy detection notes; verdict-shape capture; lower-trust receipts. | Proposal/advisory board for exploration; strict-P3-capable board for executable allowlist or eligibility changes. | Router-mediated Claude Code cannot inherit Anthropic/Claude trust; `router_substrate` is defined or examples remain illustrative-only. |
| S6 Strict-P3 promotion | Promote only specific non-first-party/router routes after attestation, strict board review, and fixture proof. | `codex/model-routing-strict-p3-promotion` | attestation docs, verifier policy, lifecycle gates, provider equivalence/cardinality fixtures | Independent attestation design; named substrate exception schema; fixture matrix for forged endpoint/model/provider identity; live probe corpus. | Strict-P3-capable board mandatory, with adversarial cross-provider seat. | A narrow, named route may count for strict-P3; all generic routers remain advisory/dogfood. |

## Open Obligations

| ID | Source | Required follow-up | Owning slice | Status |
| --- | --- | --- | --- | --- |
| CSF-3 | B.3 verdict | Replace literal secret value templates with detectable redaction rules: key-format regexes, known env-var names with non-redacted values, high-entropy heuristics, positive redaction markers, and structural parser-based env/config redaction. | S2 Redaction | closed in S2: `scripts/_lib/route_redaction.py` centralizes positive markers, key-name detection, bearer/JWT/token/high-entropy/secret URL checks, and parsed env/config validation; `examples/model-routing-redaction-fixture.py` pins happy redaction, env leak, bearer leak, high-entropy leak, secret-bearing URL, and file-surface leak cases. |
| CSF-4 | B.3 verdict | Define how `evidence_trust_tier` maps onto existing lifecycle statuses, including `strict_p3_review_complete`, `provider_limited_fallback_complete`, and `operator_judged_fallback_complete`. | S1 Contract and gate | closed in S1: `scripts/verify-lifecycle.sh` gates strict receipts on effective trust while provider-limited/operator-judged statuses remain category-boolean driven; see `examples/model-routing-contract-gates-fixtures/lifecycle-status-interactions.yaml`. |
| CSF-5 | B.3 verdict | Make absent `evidence_trust_tier` display as `legacy-unattested` only; do not retroactively gate, ungate, or restamp historical receipts. | S1 Contract and gate | closed in S1: optional schema fields plus verifier legacy classification; see `manifest/lifecycle-receipt-inventory.schema.yaml`, `scripts/verify-family-dispatch.sh`, and `examples/model-routing-contract-gates-fixtures/legacy-missing-fields.yaml`. |
| CSF-6 | B.3 verdict | Define endpoint-origin audit evidence alongside endpoint redaction, preserving compliance review without leaking tenant, internal host, region, or secret-bearing URL data. | S2 Redaction | closed in S2: dispatch/lifecycle verifiers require non-first-party/router route metadata to carry redacted endpoint-origin audit evidence or explicit public disclosure; fixtures pin redacted hash+label pass, raw endpoint leak fail, and public non-secret endpoint opt-out pass. |
| CSF-7 | B.3 verdict | Constrain admissible family values and GLM aliases so self-classing cannot split one lineage into multiple strict-P3 cardinality slots. | S1 Contract and gate | closed in S1: GLM-style aliases collapse only to GLM lineage in `scripts/_lib/provider_equivalence.py`; see `examples/model-routing-contract-gates-fixtures/glm-lineage-aliases.yaml`. |
| CMN-1 | B.3 verdict | Define `router_substrate` as an explicit receipt field or mark the Claude Code Router example as illustrative-only before implementation. | S5 Claude Code Router exploration | open |
| CMN-2 | B.3 verdict | State that model restrictions remain keyed by `family` or provider-stem lineage, not by `serving_provider`. | S1 Contract and gate | closed in S1: documented in `docs/model-routing-and-tooling-abstraction-proposal.md`, `manifest/deliverable-manifest.schema.yaml`, and `templates/02-phase-dispatch-handoff.md`; fixture `model-restrictions-family-keyed.yaml` proves serving-provider keys stay unknown. |
| CMN-3 | B.3 verdict | Move the Neuralwatt compliance conditional out of the `serving_provider` field definition and into operator review, compliance, or live-probe guidance. | S1 Contract and gate | closed in S1: `docs/model-routing-and-tooling-abstraction-proposal.md` moves the Neuralwatt data-path condition to live-probe/operator-review guidance. |
| RPUX-1 | Operator feedback 2026-06-20 | Define first-run setup questions for model families, connector choices, auto-vs-pinned model policy, failure choices, and role capability matching; decide whether the durable profile lives in `.llm-dev/routes.yaml`, a versioned `.llm-dev/config.yaml` extension, or both. | v2.0 route planner | deferred to v2.0 |

## Closed In Proposal Text

| ID | Closure |
| --- | --- |
| CSF-1 | `evidence_trust_tier` is now explicitly verifier-derived or clamped from route evidence, never author-trusted. |
| CSF-2 | `serving_provider` is now explicitly separated from the existing wrapper-produced `execution_provider` contract. |

## Slice Handoff Requirements

Each implementation slice handoff must include:

- Scope statement and explicit non-goals.
- Allowed path set and forbidden path set.
- Mapping from PR #80 invariant to concrete code/docs touched.
- Fixture matrix with positive, negative, forged, and legacy cases.
- Review-board plan naming whether the slice is advisory or strict-P3-capable.
- Validation commands, including `git diff --check`, targeted family-dispatch
  verification when dispatch receipts are touched, and full `verify-all.sh`.
- Rollback strategy or feature flag for any new dispatch path.
- Confirmation that unrelated worktree changes are not included.

Runtime slices must additionally name:

- How stored receipt fields are derived, verified, redacted, or rejected.
- Which fields are author-supplied versus wrapper-produced.
- How historical receipts remain byte-identical and semantically non-upgraded.
- What failure classes are introduced or reused.

Setup/profile slices must additionally name:

- Which prompts are interactive-only and what deterministic defaults or flags
  preserve CI, fixture, and one-prompt installs.
- Which profile fields are operator-owned versus generated by the wrapper.
- How raw secrets are excluded from framework-managed config.
- How P14 rejects AI-authored cross-family model pins while allowing
  human/operator-owned connector defaults or pins.

## Global Fixture Themes

The following fixture classes should be distributed across S1-S6 instead of
being deferred to the end:

- **Legacy compatibility:** old receipts without new fields continue under
  existing gates.
- **Stored-field forgery:** self-reported `serving_provider`,
  `evidence_trust_tier`, endpoint, model, or family cannot promote evidence.
- **Cardinality preservation:** `family`/lineage remains the only diversity
  input; `serving_provider`, `execution_cli`, and `wire_protocol` do not add
  slots.
- **Secret hygiene:** no keys, bearer headers, base URLs with secrets, config
  snapshots, or stderr/raw/prompt/artifact leakage.
- **Verdict shape:** new CLIs must produce or be wrapped into the existing
  frontmatter/H1/`## Verdict` contract.
- **Provider failures:** auth, endpoint, rate limit, timeout, server error,
  invalid JSON/markdown, prompt echo, and non-verdict output are classified.
- **Operator clarity:** advisory/dogfood receipts are visibly non-strict and do
  not masquerade as first-party-native evidence.
- **Setup compatibility:** first-run prompts have non-interactive equivalents,
  no raw secrets are stored, and route profiles cannot substitute for dispatch
  receipts.

## Meta-Orchestrator Stop Conditions

Stop a slice and return to proposal/review if any of the following happens:

- A proposed implementation makes `serving_provider` or `execution_cli` count
  toward strict-P3 cardinality.
- A route can store `evidence_trust_tier: first-party-native` without verifier
  derivation or clamping.
- A generic OpenAI-compatible or Anthropic-compatible endpoint becomes
  strict-P3 eligible without S6's attestation design.
- OpenCode, Claude Code Router, Z.ai, or Neuralwatt is represented as a model
  family.
- Historical receipts would need restamping to pass.
- A secret-bearing provider configuration is accepted before S2 redaction
  fixtures land.
- A route profile stores raw secrets or secret-bearing endpoint URLs.
- A route profile lets an active orchestrator pin or silently downgrade another
  provider's model in violation of P14.
- A non-first-party implementation lacks a live provider probe or an explicit
  advisory-only label.

## Implementation Gate

Before any non-first-party or router-mediated route can count for strict-P3, the
implementation must provide direct fixture or live-probe evidence for the
relevant route and a strict-P3-capable board must confirm that all applicable
open obligations above are either closed or intentionally deferred with a
non-strict eligibility label.

## Current Next Action

S4a Neuralwatt + OpenCode advisory dogfood is implemented on
`codex/neuralwatt-opencode-dogfood` as direct dispatch-intent routing for the
Qwen lineage. It generalizes the S3 OpenCode predicate from GLM-only to the
named advisory families `glm` and `qwen`, while requiring the Qwen route to use
`serving_provider: neuralwatt`, `opencode_provider_id: neuralwatt`, and
redacted Neuralwatt env/config metadata. The route remains
`self-asserted-router` evidence and is not strict-P3 eligible. S4 GLM dogfood
through a reviewed serving provider remains separate, and S6 remains the only
strict-P3 promotion slice. Keep Claude Code Router in S5 exploration and
collect route-profile, first-run setup, role capability matching, and
connector/model fallback feedback into a v2.0 route-planner track rather than
shipping it as S2.5 in v1.x.
