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
            -> S4 GLM dogfood (implemented)
       -> S5 Claude Code Router exploration
S6 Strict-P3 promotion depends on S1-S5 plus independent attestation design.
```

`S1` is mandatory first. `S2` should land before any real secret-bearing
provider configuration. `S3` is implemented as the first OpenAI-compatible
substrate, directly against dispatch intents rather than route profiles. `S4`
can dogfood GLM only after the framework can represent advisory routed evidence
safely. `S5` may run in parallel only if it remains probe-only and lower-trust.
`S6` is last. Adopter route profiles, first-run setup, and model capability
assessment should not land as an S2.5 runtime slice. That backlog moved to the
dedicated v2 route planner under `docs/v2/`.

## Implementation Slices

| Slice | Purpose | Branch suggestion | Primary paths | Required evidence | Review gate | Exit criteria |
| --- | --- | --- | --- | --- | --- | --- |
| S1 Contract and gate | Add the receipt/schema/verifier vocabulary for `serving_provider` and `evidence_trust_tier` while preserving current strict-P3 behavior. | `codex/model-routing-contract-gates` | `manifest/`, `templates/02-phase-dispatch-handoff.md`, `scripts/verify-family-dispatch.sh`, `scripts/verify-lifecycle.sh`, fixtures, docs | Fixture matrix for legacy-missing fields, forged trust tier, trust/lifecycle mapping, family alias/cardinality constraints, and model-restriction keying. | Strict-P3-capable board required if verifier/lifecycle/schema behavior changes. | Existing receipts still verify; missing fields are display-only `legacy-unattested`; stored tier overstatements fail or clamp; cardinality remains family-derived. |
| S2 Redaction | Define detectable secret redaction and endpoint-origin audit/redaction contracts before accepting OpenAI-compatible provider config. | `codex/model-routing-redaction` | `scripts/verify-family-dispatch.sh`, redaction helpers, fixtures, templates, docs | Fixtures for API keys, bearer headers, env snapshots, high-entropy tokens, endpoint-origin hashes, public opt-out origins, stderr/raw/prompt/artifact leaks. | Strict-P3-capable board if verifier gates change; security-focused adversarial seat required. | Secret-bearing config cannot pass unredacted; endpoint audit remains possible through coarse labels/hashes without leaking internal URLs. |
| S3 OpenCode advisory substrate | Implement OpenCode as the first OpenAI-compatible execution CLI substrate, defaulting arbitrary provider routes to `self-asserted-router`. | `codex/opencode-advisory-substrate` | `scripts/dispatch-family-review.sh`, `scripts/verify-family-dispatch.sh`, `scripts/cli-probe.sh`, capability fixtures, docs | Closed in S3: mocked OpenAI-compatible provider fixture; headless prompt-to-stdout verdict shape; inline config isolation; secret redaction; auth/404/429/5xx/timeout/malformed-output classifications. | Strict-P3-capable board for allowlist/dispatch changes; no strict-P3 eligibility unless S6 later promotes. | Implemented: OpenCode dispatch produces advisory receipts with honest tuple metadata; `family: opencode` is rejected; provider cardinality does not derive from OpenCode or serving provider. |
| S4a Neuralwatt + OpenCode dogfood | Add a Neuralwatt-served open-source model lineage through OpenCode as advisory/dogfood evidence. | `codex/neuralwatt-opencode-dogfood` | OpenCode dispatcher/verifier predicates, model family restrictions, fixtures, live probe docs, operator docs | Mocked Qwen/Neuralwatt route fixture; live probe skipped unless Neuralwatt env is present; model id restriction; no reasoning/secret leakage; quota/timeout classification. | Provider-limited/recommendation-only board unless a true strict-P3-capable board is available; no strict-P3 eligibility unless S6 later promotes. | `family: qwen` is represented honestly; `neuralwatt` is a serving provider, not a family; OpenCode remains tooling; evidence remains advisory. |
| S4 GLM dogfood | Add GLM through one reviewed serving provider as advisory/dogfood evidence first. | `codex/glm-neuralwatt-opencode-dogfood` | `scripts/dispatch-family-review.sh`, `scripts/verify-family-dispatch.sh`, OpenCode fixtures, live probe docs, operator docs | Closed in S4: mocked GLM/Neuralwatt route fixture; live probe skipped unless Neuralwatt env is present; GLM lineage rejects slash laundering; no reasoning/secret leakage; quota/timeout classification. | Recommendation-only board; no strict-P3 eligibility unless S6 later promotes. | Implemented: `family: glm` is represented honestly; `neuralwatt` is a serving provider, not a family; OpenCode remains tooling; GLM evidence remains advisory unless S6 promotes. |
| S5 Claude Code Router exploration | Probe router-mediated Claude Code as tooling while keeping it lower-trust. | `codex/claude-code-router-exploration` | probe docs, optional experimental fixtures, no default allowlist widening without named exception | Closed in S5: `router_substrate` defined as optional lower-trust metadata; static CCR route fixtures; redacted `ANTHROPIC_BASE_URL`/router/proxy probe helper; no strict-P3 promotion. | Proposal/advisory board for exploration; strict-P3-capable board for executable allowlist or eligibility changes. | Implemented: router-mediated Claude Code cannot inherit Anthropic/Claude trust; `family: claude-code-router` is rejected; S6 remains required for promotion. |
| S6 Strict-P3 promotion | Promote only specific non-first-party/router routes after attestation, strict board review, and fixture proof. | `codex/model-routing-strict-p3-promotion` | attestation docs, verifier policy, lifecycle gates, provider equivalence/cardinality fixtures | Independent attestation design; named substrate exception schema; fixture matrix for forged endpoint/model/provider identity; live probe corpus. | Strict-P3-capable board mandatory, with adversarial cross-provider seat. | A narrow, named route may count for strict-P3; all generic routers remain advisory/dogfood. |

## Open Obligations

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
- A non-first-party implementation lacks a live provider probe or an explicit
  advisory-only label.

## Implementation Gate

Before any non-first-party or router-mediated route can count for strict-P3, the
implementation must provide direct fixture or live-probe evidence for the
relevant route and a strict-P3-capable board must confirm that all applicable
open obligations above are either closed or intentionally deferred with a
non-strict eligibility label.

## Current Next Action

S4 GLM + Neuralwatt + OpenCode advisory dogfood is implemented on
`codex/glm-neuralwatt-opencode-dogfood` as direct dispatch-intent routing for
the GLM lineage. It reuses the S4a Neuralwatt/OpenCode route machinery while
requiring `serving_provider: neuralwatt`, `opencode_provider_id: neuralwatt`,
`opencode_base_url_env: NEURALWATT_BASE_URL`,
`opencode_api_key_env: NEURALWATT_API_KEY`, `endpoint_origin_label:
neuralwatt`, and matching `provider_config_redacted` metadata for the GLM
route. GLM model ids remain clean lineage ids without slash-separated
laundering; `neuralwatt/glm-5.2` is valid only as the OpenCode provider/model
reference. The route remains `self-asserted-router` evidence and is not
strict-P3 eligible. S6 remains the only strict-P3 promotion slice. Keep Claude
Code Router in S5 exploration and keep v2 route-planner feedback in `docs/v2/`.
Residual notes: normalized trigger/raw-body asymmetry fails closed, and static
verification binds env names rather than runtime env values, preserving the
`self-asserted-router` strict-P3 boundary.

S4b OpenCode artifact-path dogfood fix is implemented on
`codex/opencode-artifact-path-dogfood-fix` as feature F38 (OpenCode advisory
written-file promotion). Live dogfood showed OpenCode, being an agentic CLI,
writing its verdict to a sibling file (e.g. `<dispatch-id>.review.md`) under the
adopter root while streaming only write-chatter to stdout, so the expected
`--artifact-path` stayed empty and the dispatcher classified the dispatch
`malformed-output` even though a valid verdict existed. F38 adds a narrow,
fail-closed recovery in `dispatch-family-review.sh` that fires only on an
OpenCode advisory route (`opencode_advisory_route==1`, i.e. the named `glm` and
`qwen` advisory families) when the CLI exited 0 and the expected artifact is
missing: it discovers the written file deterministically (explicit `Created
\`…\``/`Write …`/`Wrote …` stdout messages, then a bounded set of
`<dispatch-id>.review.md`/`<dispatch-id>.md` at the adopter root and the
expected artifact's own directory — no recursive scan), validates it for
verdict-shape, adopter-root containment, no-symlink (no-follow walk),
freshness (candidate mtime at/after dispatch start, so a stale leftover from a
re-dispatch reusing the id is never promoted), frontmatter↔intent family/role
parity, and secret redaction, and — after a destination-side no-follow re-walk
that refuses to write/delete through a parent symlink the agentic CLI may have
planted post-validation — only then copies it to the expected artifact path
with `artifact_source:
opencode_written_file_promoted` plus `opencode_promoted_artifact_path` and
`opencode_promoted_artifact_sha256` provenance. Any failed gate keeps the
existing fail-closed `malformed-output` behavior. `verify-family-dispatch.sh`
admits the new capture source in the R30-B cross-check and independently
re-asserts the route, provenance (including binding
`opencode_promoted_artifact_sha256` to `artifact_sha256`, since the promoted
file IS the final artifact), containment, and on-disk verdict-shape. The
route stays `self-asserted-router` and is never strict-P3 eligible — F38 also
hardens the `--append-receipt` gate to refuse OpenCode advisory routes so a
promoted (or directly written) verdict can never append a strict-P3 lifecycle
receipt. Verdict-shape validation is not weakened, OpenCode is not made a
family, historical receipts are not restamped, and the behavior is confined to
OpenCode advisory routes.

Operator note: OpenCode may write its verdict to a `<dispatch-id>.review.md`
file instead of the exact `--artifact-path`. The wrapper now promotes that file
**only** after verdict-shape, adopter-root containment, no-symlink,
frontmatter-parity, and redaction checks pass; the promoted route remains
advisory `self-asserted-router` evidence and is never strict-P3 eligible. When
`NEURALWATT_BASE_URL`/`NEURALWATT_API_KEY` and the `opencode` binary are
available, validate with
`PATH="$HOME/.opencode/bin:$PATH" python3 examples/model-routing-neuralwatt-opencode-live-probe.py`
(the probe covers both the `glm`/`glm-5.2` and `qwen` Neuralwatt targets and
skips cleanly without the env).

S4b live-dogfood follow-up (fenced stdout): the real OpenCode 1.17.9 +
Neuralwatt + GLM-5.2 run did **not** write a sibling file — it exited 0 and
streamed a valid GLM verdict to stdout wrapped in a whole-artifact
` ```markdown ` code fence. F36 raw-stdout promotion classified with
`strip-preamble`, which does not strip code fences, so the fenced stdout read as
`shape_invalid`; F38 then found no sibling and recorded `malformed-output`. Fix:
for the OpenCode advisory route, F36 now classifies (and promotes) the raw
stdout with `strip-gemini-fence,strip-preamble`, so OpenCode's whole-artifact
markdown fence is stripped and the **de-fenced** verdict is promoted as
`artifact_source: raw_transcript_promoted` (sibling-file F38 promotion is
unchanged). The promoted bytes are written by the same classifier+modes that
accepted them (`classify_verdict_shape_file` gained an optional output-path arg),
so the on-disk artifact equals the bytes that passed the gate and the hashes bind
to it. Non-verdict stdout still fails closed; Gemini, strict-P3, and non-OpenCode
families are unchanged. `raw_stdout_normalized_path` (the DC-19 fence-normalized
stdout path, now populated for fenced OpenCode stdout) was added to the redaction
path-field allowlist so a long repo path is not mistaken for a high-entropy
secret. Validate with
`PATH="$HOME/.opencode/bin:$PATH" NEURALWATT_PROBE_FAMILY=glm python3 examples/model-routing-neuralwatt-opencode-live-probe.py`.

S4b OpenCode output-location contract: OpenCode is an agentic CLI and its default
`build` agent is permitted to write to its own global temp scratch dir
(`$TMPDIR/opencode/…`). Given an unbound prompt ("return a markdown artifact"),
real OpenCode 1.17.9 + GLM-5.2 wrote the verdict to that temp file — **outside
the adopter root** — and the framework correctly refused to promote it
(containment is fail-closed; `status: failed`,
`opencode_dispatch_failure_class: malformed-output`). The fix is the contract,
not the promotion: an OpenCode advisory prompt MUST bind the output location to
the expected artifact path under `--dir` (the wrapper passes `--dir =` the
adopter root). The supported good outcomes are a direct write to the expected
path (`artifact_source: worker_file`), an adopter-contained sibling
(`opencode_written_file_promoted`), or stdout (`raw_transcript_promoted`); any
write outside the adopter root fails closed and is never promoted. The live probe
`examples/model-routing-neuralwatt-opencode-live-probe.py` now instructs OpenCode
to write the complete artifact to the exact relative artifact path under `--dir`
and to use no temporary/scratch directory.

S5 Claude Code Router exploration is implemented on
`codex/claude-code-router-exploration` as an explicit lower-trust metadata
choice for CMN-1. `router_substrate` is now optional receipt metadata; the only
implemented value is `claude-code-router`, and it clamps router-mediated Claude
Code away from `first-party-native` trust. The static fixture proves
`family: glm` + `execution_cli: claude` + `router_substrate:
claude-code-router` can pass only as advisory `self-asserted-router` evidence,
while `family: claude-code-router`, forged `first-party-native` claims,
non-advisory router routes, missing endpoint audit metadata, and raw
`ANTHROPIC_BASE_URL`/secret leaks fail closed. The optional probe reports only
coarse/redacted router signals and skips cleanly unless an operator opts into
live probing. Claude Code Router is not a model family, not a serving-provider
cardinality source, and not a default route. S6 remains the only path for any
strict-P3 promotion of router-mediated evidence.

S6a strict-P3 route attestation is implemented on
`codex/model-routing-strict-p3-attestation` as a named-profile gate for the
single GLM/Neuralwatt/OpenCode tuple
`neuralwatt-opencode-glm-5-2-v1`. The profile lives in
`manifest/route-attestation-profiles.yaml`; `scripts/_lib/route_attestation.py`
matches the exact tuple, redacted Neuralwatt env/config metadata, endpoint
audit data, allowed artifact source, and same-capture live-probe bindings from
a hash-checked external sidecar produced by `dispatch-family-review.sh`.
`route_trust.py` treats
`attested-third-party` as strict-P3 eligible only when that profile validation
succeeds and clamps failed attestation back to `self-asserted-router`; stored
trust-tier claims without a valid profile still fail or remain advisory.
`dispatch-family-review.sh` may append strict receipts only for the attested
profile, while generic OpenCode routes and Claude Code Router remain
`self-asserted-router`. Fixture coverage is in
`examples/model-routing-strict-p3-attestation-fixture.py`. Live Neuralwatt
evidence is still environment-gated; if `NEURALWATT_BASE_URL`,
`NEURALWATT_API_KEY`, or `opencode` is unavailable, the PR must remain draft
and must not claim `strict_p3_review_complete`.
