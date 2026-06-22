---
id: model-routing-and-tooling-abstraction-tracker
deliverable_id: model-routing-and-tooling-abstraction
type: tracker
status: complete
date: 2026-06-20
depends_on:
  - model-routing-and-tooling-abstraction-proposal
---

# Model Routing And Tooling Abstraction Tracker

Proposal: `docs/model-routing-and-tooling-abstraction-proposal.md`
Review board: `review-board/model-routing-and-tooling-abstraction-B.3-verdict.md`
PR: https://github.com/ohjonathan/llm-dev-framework/pull/80

This tracker records the completed meta-orchestrator roadmap for implementing
PR #80. It preserves the advisory review board's obligations, the completed
S1-S6/S6a implementation slices, and the v1 trust-boundary invariants.

Future route-profile, connector fallback, route-resolution, and capability
assessment work belongs to the v2 route planner:
`docs/v2/route-planner-proposal.md` and
`docs/v2/trackers/route-planner.md`.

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
S1 Contract and gate (complete)
  -> S2 Redaction (complete)
       -> S3 OpenCode advisory substrate (complete)
            -> S4a Neuralwatt + OpenCode dogfood (complete)
            -> S4 GLM dogfood (complete)
       -> S5 Claude Code Router exploration (complete)
S6/S6a Strict-P3 route attestation (complete)
```

All v1 model-routing implementation slices are complete. Adopter route profiles,
first-run setup, route-resolution, connector/model fallback, and model
capability assessment remain out of scope for this tracker and have moved to the
dedicated v2 route planner under `docs/v2/`.

## Implementation Slices

| Slice | Purpose | Branch suggestion | Primary paths | Required evidence | Review gate | Exit criteria | Status |
| --- | --- | --- | --- | --- | --- | --- | --- |
| S1 Contract and gate | Add the receipt/schema/verifier vocabulary for `serving_provider` and `evidence_trust_tier` while preserving current strict-P3 behavior. | `codex/model-routing-contract-gates` | `manifest/`, `templates/02-phase-dispatch-handoff.md`, `scripts/verify-family-dispatch.sh`, `scripts/verify-lifecycle.sh`, fixtures, docs | Fixture matrix for legacy-missing fields, forged trust tier, trust/lifecycle mapping, family alias/cardinality constraints, and model-restriction keying. | Strict-P3-capable board required if verifier/lifecycle/schema behavior changes. | Existing receipts still verify; missing fields are display-only `legacy-unattested`; stored tier overstatements fail or clamp; cardinality remains family-derived. | Complete: contract gates closed CSF-4, CSF-5, CSF-7, CMN-2, and CMN-3. |
| S2 Redaction | Define detectable secret redaction and endpoint-origin audit/redaction contracts before accepting OpenAI-compatible provider config. | `codex/model-routing-redaction` | `scripts/verify-family-dispatch.sh`, redaction helpers, fixtures, templates, docs | Fixtures for API keys, bearer headers, env snapshots, high-entropy tokens, endpoint-origin hashes, public opt-out origins, stderr/raw/prompt/artifact leaks. | Strict-P3-capable board if verifier gates change; security-focused adversarial seat required. | Secret-bearing config cannot pass unredacted; endpoint audit remains possible through coarse labels/hashes without leaking internal URLs. | Complete: centralized redaction and endpoint-origin audit closed CSF-3 and CSF-6. |
| S3 OpenCode advisory substrate | Implement OpenCode as the first OpenAI-compatible execution CLI substrate, defaulting arbitrary provider routes to `self-asserted-router`. | `codex/opencode-advisory-substrate` | `scripts/dispatch-family-review.sh`, `scripts/verify-family-dispatch.sh`, `scripts/cli-probe.sh`, capability fixtures, docs | Closed in S3: mocked OpenAI-compatible provider fixture; headless prompt-to-stdout verdict shape; inline config isolation; secret redaction; auth/404/429/5xx/timeout/malformed-output classifications. | Strict-P3-capable board for allowlist/dispatch changes; no strict-P3 eligibility unless S6 later promotes. | Implemented: OpenCode dispatch produces advisory receipts with honest tuple metadata; `family: opencode` is rejected; provider cardinality does not derive from OpenCode or serving provider. | Complete. |
| S4a Neuralwatt + OpenCode dogfood | Add a Neuralwatt-served open-source model lineage through OpenCode as advisory/dogfood evidence. | `codex/neuralwatt-opencode-dogfood` | OpenCode dispatcher/verifier predicates, model family restrictions, fixtures, live probe docs, operator docs | Closed in S4a: mocked Qwen/Neuralwatt route fixture; live probe skipped unless Neuralwatt env is present; model id restriction; no reasoning/secret leakage; quota/timeout classification. | Provider-limited/recommendation-only board unless a true strict-P3-capable board is available; no strict-P3 eligibility unless S6 later promotes. | Implemented: `family: qwen` is represented honestly; `neuralwatt` is a serving provider, not a family; OpenCode remains tooling; evidence remains advisory. | Complete. |
| S4 GLM dogfood | Add GLM through one reviewed serving provider as advisory/dogfood evidence first. | `codex/glm-neuralwatt-opencode-dogfood` | `scripts/dispatch-family-review.sh`, `scripts/verify-family-dispatch.sh`, OpenCode fixtures, live probe docs, operator docs | Closed in S4: mocked GLM/Neuralwatt route fixture; live probe skipped unless Neuralwatt env is present; GLM lineage rejects slash laundering; no reasoning/secret leakage; quota/timeout classification. | Recommendation-only board; no strict-P3 eligibility unless S6 later promotes. | Implemented: `family: glm` is represented honestly; `neuralwatt` is a serving provider, not a family; OpenCode remains tooling; GLM evidence remains advisory unless S6 promotes. | Complete. |
| S5 Claude Code Router exploration | Probe router-mediated Claude Code as tooling while keeping it lower-trust. | `codex/claude-code-router-exploration` | probe docs, optional experimental fixtures, no default allowlist widening without named exception | Closed in S5: `router_substrate` defined as optional lower-trust metadata; static CCR route fixtures; redacted `ANTHROPIC_BASE_URL`/router/proxy probe helper; no strict-P3 promotion. | Proposal/advisory board for exploration; strict-P3-capable board for executable allowlist or eligibility changes. | Implemented: router-mediated Claude Code cannot inherit Anthropic/Claude trust; `family: claude-code-router` is rejected; S6 remains required for promotion. | Complete. |
| S6/S6a Strict-P3 route attestation | Promote only specific non-first-party/router routes after attestation, strict board review, and fixture proof. | `codex/model-routing-strict-p3-attestation` | `manifest/route-attestation-profiles.yaml`, `scripts/_lib/route_attestation.py`, `scripts/_lib/route_trust.py`, dispatch/lifecycle verifiers, fixtures, docs | Closed in S6a: named profile `neuralwatt-opencode-glm-5-2-v1`, same-capture external sidecar binding, forged endpoint/model/provider identity fixtures, and live-probe corpus. | Strict-P3-capable board mandatory, with adversarial cross-provider seat; PR #101 recorded board limitations and operator-provided live evidence. | Implemented: only the named GLM/Neuralwatt/OpenCode route may count as `attested-third-party`; generic OpenCode routes and Claude Code Router remain advisory/dogfood. | Complete. |

## Closed Obligations

| ID | Source | Required follow-up | Owning slice | Status |
| --- | --- | --- | --- | --- |
| CSF-3 | B.3 verdict | Replace literal secret value templates with detectable redaction rules: key-format regexes, known env-var names with non-redacted values, high-entropy heuristics, positive redaction markers, and structural parser-based env/config redaction. | S2 Redaction | closed in S2: `scripts/_lib/route_redaction.py` centralizes positive markers, key-name detection, bearer/JWT/token/high-entropy/secret URL checks, and parsed env/config validation; `examples/model-routing-redaction-fixture.py` pins happy redaction, env leak, bearer leak, high-entropy leak, secret-bearing URL, and file-surface leak cases. |
| CSF-4 | B.3 verdict | Define how `evidence_trust_tier` maps onto existing lifecycle statuses, including `strict_p3_review_complete`, `provider_limited_fallback_complete`, and `operator_judged_fallback_complete`. | S1 Contract and gate | closed in S1: `scripts/verify-lifecycle.sh` gates strict receipts on effective trust while provider-limited/operator-judged statuses remain category-boolean driven; see `examples/model-routing-contract-gates-fixtures/lifecycle-status-interactions.yaml`. |
| CSF-5 | B.3 verdict | Make absent `evidence_trust_tier` display as `legacy-unattested` only; do not retroactively gate, ungate, or restamp historical receipts. | S1 Contract and gate | closed in S1: optional schema fields plus verifier legacy classification; see `manifest/lifecycle-receipt-inventory.schema.yaml`, `scripts/verify-family-dispatch.sh`, and `examples/model-routing-contract-gates-fixtures/legacy-missing-fields.yaml`. |
| CSF-6 | B.3 verdict | Define endpoint-origin audit evidence alongside endpoint redaction, preserving compliance review without leaking tenant, internal host, region, or secret-bearing URL data. | S2 Redaction | closed in S2: dispatch/lifecycle verifiers require non-first-party/router route metadata to carry redacted endpoint-origin audit evidence or explicit public disclosure; fixtures pin redacted hash+label pass, raw endpoint leak fail, and public non-secret endpoint opt-out pass. |
| CSF-7 | B.3 verdict | Constrain admissible family values and GLM aliases so self-classing cannot split one lineage into multiple strict-P3 cardinality slots. | S1 Contract and gate | closed in S1: GLM-style aliases collapse only to GLM lineage in `scripts/_lib/provider_equivalence.py`; see `examples/model-routing-contract-gates-fixtures/glm-lineage-aliases.yaml`. |
| CMN-1 | B.3 verdict | Define `router_substrate` as an explicit receipt field or mark the Claude Code Router example as illustrative-only before implementation. | S5 Claude Code Router exploration | closed in S5: `router_substrate` is optional lower-trust receipt metadata for `execution_cli: claude` plus `router_substrate: claude-code-router`; it never adds family/cardinality or strict-P3 eligibility, and CCR examples are backed by static fixtures plus a redacted optional probe. |
| CMN-2 | B.3 verdict | State that model restrictions remain keyed by `family` or provider-stem lineage, not by `serving_provider`. | S1 Contract and gate | closed in S1: documented in `docs/model-routing-and-tooling-abstraction-proposal.md`, `manifest/deliverable-manifest.schema.yaml`, and `templates/02-phase-dispatch-handoff.md`; fixture `model-restrictions-family-keyed.yaml` proves serving-provider keys stay unknown. |
| CMN-3 | B.3 verdict | Move the Neuralwatt compliance conditional out of the `serving_provider` field definition and into operator review, compliance, or live-probe guidance. | S1 Contract and gate | closed in S1: `docs/model-routing-and-tooling-abstraction-proposal.md` moves the Neuralwatt data-path condition to live-probe/operator-review guidance. |

v2 route-profile and capability-assessment backlog items moved to
`docs/v2/trackers/route-planner.md`.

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

The following fixture classes were distributed across S1-S6/S6a instead of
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

## Meta-Orchestrator Stop Conditions

Stop a slice and return to proposal/review if any of the following happens:

- A proposed implementation makes `serving_provider` or `execution_cli` count
  toward strict-P3 cardinality.
- A route can store `evidence_trust_tier: first-party-native` without verifier
  derivation or clamping.
- A generic OpenAI-compatible or Anthropic-compatible endpoint becomes
  strict-P3 eligible without a named attestation profile.
- OpenCode, Claude Code Router, Z.ai, or Neuralwatt is represented as a model
  family.
- Historical receipts would need restamping to pass.
- A secret-bearing provider configuration is accepted without S2 redaction
  fixtures.
- A non-first-party implementation lacks a live provider probe or an explicit
  advisory-only label.

## Implementation Gate

S6a closes the first named non-first-party promotion path:
`neuralwatt-opencode-glm-5-2-v1`. Any future non-first-party or router-mediated
route that should count for strict-P3 must define a new named attestation
profile, provide direct fixture or live-probe evidence for that exact route, and
pass a strict-P3-capable board. Generic OpenAI-compatible and
Anthropic-compatible routers remain advisory/dogfood.

## Completion Record

S1-S6/S6a are complete. The v1 tracker is closed with PR #101's S6a route
attestation as the only implemented strict-P3 promotion path for a
non-first-party route.

- S1 added route identity/trust vocabulary without changing family-derived
  cardinality.
- S2 added secret redaction and endpoint-origin audit gates.
- S3 implemented OpenCode as an advisory OpenAI-compatible execution substrate.
- S4a and S4 dogfooded Neuralwatt-served Qwen and GLM routes as advisory
  OpenCode evidence.
- S4b hardened OpenCode artifact capture for written files, fenced stdout, and
  explicit output-location binding while preserving advisory-only trust.
- S5 defined Claude Code Router as lower-trust `router_substrate` metadata.
- S6/S6a implemented the named GLM/Neuralwatt/OpenCode attestation profile and
  kept all generic routers non-strict.

For detailed closeout evidence, see:

- `docs/logs/2026-06-22_finish-pr-101-s6a.md`
- `docs/logs/2026-06-22_merge-pr-101-s6a.md`

## Future Work

Use the v2 route planner for route-profile UX, first-run setup,
route-resolution, connector/model fallback, profile/cache secret hygiene, and
automatic model capability assessment:

- Proposal: `docs/v2/route-planner-proposal.md`
- Tracker: `docs/v2/trackers/route-planner.md`

Do not reopen this tracker for v2 planner implementation unless the work changes
the completed v1 route evidence or strict-P3 trust boundary.
