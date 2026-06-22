---
phase: D.5
role: verifier
family: claude
deliverable_id: model-routing-claude-code-router-exploration
status: completed
evidence_labels_used:
  - static-inspection
---

# S5 Claude Code Router Exploration D.5 Claude Verifier

## Verdict

Concur

Recommendation-only consolidation under a `static-inspection` evidence cap. I
concur with the D.2 Claude peer and D.2 Gemini adversarial Approve verdicts: the
S5 implementation closes CMN-1 by carrying Claude Code Router as lower-trust
`router_substrate` metadata and upholds every invariant in the review brief. This
concurrence is not a strict-P3 certification and confers no promotion authority;
the board remains `merge_authority: recommendation_only` with
`strict_p3_certified: false`, and no higher-cap evidence is claimed.

## Method and evidence boundary

I read the review brief, the dispatch intent, and both D.2 artifacts, then
re-traced each load-bearing claim directly against `scripts/_lib/route_trust.py`,
the CCR regions of `scripts/verify-family-dispatch.sh`, and the executable
fixture `examples/model-routing-claude-code-router-fixture.py`. This is static
inspection only: I traced control flow and matched fixture assert/needle
expectations to the code; I did not execute the verifier, the fixtures, or the
probe. Both reviewer dispatches carry `evidence_cap: static-inspection`, so the
consolidated package is bounded at that cap. The reviewer evidence is
static-inspection, not a reviewer-side run of any kind.

## Consolidated verification of contract invariants

**`router_substrate` is lower-trust metadata — confirmed.**
`derive_route_trust_tier` returns `self-asserted-router` for any non-empty
`router_substrate` token (`route_trust.py:93-94`) before any native-path check,
and also short-circuits to `self-asserted-router` when the token fails to
normalize (`route_trust.py:91-92`). The field is family-agnostic and never feeds
provider equivalence, strict-P3 cardinality, the executable allowlist, or model
restrictions — it is read only as route metadata. The peer's "load-bearing
clamp" characterization holds.

**Claude Code Router rejected as a family — confirmed, both directions.**
`family: claude-code-router` is rejected at intent parse
(`verify-family-dispatch.sh:1540-1541`) and on the result family field
(`:2754-2755`), each routed to the `is not a review family` diagnostic. The
`invalid-family-intent` and `invalid-family-result` fixtures pin both paths.

**No Anthropic/Claude first-party trust inheritance — confirmed, layered.**
Three independent layers prevent inheritance: the derivation clamp above;
`validate_route_trust_tier` flagging a stored `first-party-native` that overstates
the derived tier (`route_trust.py:166-170`); and the CCR result branch raising
"cannot assert first-party-native trust" (`verify-family-dispatch.sh:3170-3171`).
The Anthropic-compatible masquerade vector is additionally blocked because
`expected_provider` of both `claude` and `claude-code-router` is rejected
(`:2148-2150`), with `expected-provider-claude` and
`expected-provider-claude-code-router` fixtures. `wire_protocol:
anthropic-compatible` and `execution_cli: claude` therefore cannot, on their own,
lift a row to native trust. The `forged-first-party-native` fixture exercises the
clamp and expects both `first-party-native` and `self-asserted-router` in the
diagnostics.

**GLM/Z.ai route-tuple honesty — confirmed.**
`result_is_ccr_advisory_route` (`:2924-2939`) gates acceptance on the full
conjunction: `family == execution_provider == glm`, `execution_cli == claude`,
`router_substrate == claude-code-router`, `serving_provider == zai`,
`wire_protocol == anthropic-compatible`, `evidence_trust_tier ==
self-asserted-router`, plus redacted/public endpoint-origin audit metadata
(hash + label). The result branch additionally pins `serving_provider == zai`
with a lowercase-token guard (`:3175-3181`) and `wire_protocol ==
anthropic-compatible` (`:3182-3183`). The `non-zai-serving-provider`,
`malformed-serving-provider`, `wrong-wire-protocol`, and
`missing-result-router-substrate` fixtures each pin a dedicated FAIL path.

**Non-GLM model laundering blocked, including nested
`provider_config_redacted` — confirmed.**
The lineage sweep (`:3210-3234`) runs `same_family_model(fam, …)` over
`expected_model`, `model_id`, `resolved_model`, `model_used`,
`primary_model_requested`, and every `model_candidate_list` entry. Nested
`provider_config_redacted.model_id`, `.resolved_model`, and `.model_ref` are
independently lineage-checked (`:3184-3209`), with `model_ref` split on `/`
before the check. Critically the entire sweep is gated on
`ccr_advisory_route_intent OR res.get("router_substrate")` (`:3162`), so a result
that merely asserts `router_substrate` without an honest intent is still swept.
The `resolved-model-claude-launder`, `candidate-list-claude-launder`, and
`provider-config-claude-launder` fixtures confirm a Claude model is rejected on
each surface.

**Endpoint and redaction coverage preserved — confirmed.**
Missing endpoint-audit metadata falsifies `result_is_ccr_advisory_route` and
fires the `endpoint audit metadata` diagnostic (`missing-endpoint-audit`
fixture). `ANTHROPIC_BASE_URL` / `ANTHROPIC_AUTH_TOKEN` under structured keys
fail structured redaction (`raw-anthropic-base-url`), and the file-surface scan
catches bearer / `sk-` / high-entropy leaks across artifact, prompt, raw, and
stderr (`file-surface-leak`). The optional probe reports only coarse
present-redacted / absent signals, requires explicit opt-in, sends no model
request, and skips cleanly when CCR is unavailable.

**Recommendation-only governance with `strict_p3_certified: false` —
confirmed.**
`STRICT_P3_ELIGIBLE_TRUST_TIERS` is `frozenset({"first-party-native"})`
(`route_trust.py:24`), and a non-advisory explicit/route row whose effective tier
is outside that set is failed (`verify-family-dispatch.sh:2893-2901`,
`non-advisory-router` fixture). The dispatch intent declares
`merge_authority: recommendation_only`, `strict_p3_capable_evidence: false`, and
`strict_p3_certified: false`. S6 is documented as the sole promotion path.

## Cross-review reconciliation

The peer and adversarial reviews are consistent; no verdict conflict to
adjudicate. I reconcile their findings as forward-looking S6 input, none
blocking the recommendation-only board:

- **Argv / custom-key lineage gap (Gemini findings 1-2).** The CCR lineage sweep
  audits known model fields and the three named `provider_config_redacted` keys,
  but does not inspect `command_argv_redacted` or arbitrary custom config keys
  (e.g. `underlying_model`, `options.model`). The happy-path fixture sets
  `command_argv_redacted` to `--model glm-5.2`, so nothing exercises a mismatched
  argv. I confirm this is a real residual surface: an honest-looking receipt
  could pin `model_id: glm-5.2` while argv names a Claude model. Low severity at
  recommendation-only / `self-asserted-router` (no promotion authority rides on
  it), but S6 should either lineage-check argv model flags or document the
  exclusion.
- **Delegated-model marker asymmetry (peer follow-up 1).** `expected_model: auto`
  short-circuits at intent parse but is swept literally on the result side, so an
  `auto`-delegated CCR route would fail with a misleading "not in GLM lineage".
  Latent only because fixtures pin a literal `glm-*`; resolve deliberately in S6.
- **Public raw endpoint under a generic nested key (peer follow-up 2; Gemini
  attack note 1).** The endpoint-leak walk flags internal/private hosts and
  specific endpoint key names, so a public raw URL under a generic nested
  `endpoint` key is not positively required to be a redaction marker. Coarse-only
  exposure (serving_provider is already disclosed); S6 should require
  redaction-marker discipline on nested endpoint-bearing keys regardless of host
  class. The deeper masquerade point — static inspection cannot prove a redacted
  hash points at a genuine Z.ai boundary rather than a hostile proxy — is exactly
  what `self-asserted-router` encodes and what S6 attestation must address.
- **Family-keyed model restrictions (Gemini residual 2).** Restrictions keyed by
  `serving_provider` / `wire_protocol` are treated as unknown keys. Consistent
  with the existing restriction model; note for S6.

## S6 readiness

S5 leaves a clean foundation for an independent attestation mechanism: a closed
trust-tier enum, the `attested-third-party`-has-no-S1-mechanism problem string,
the substrate-exception pattern mirrored from the Codex/AGY precedent, and the
lineage/endpoint/redaction fixture matrix. The reserved
`execution_cli: claude-code-router` substrate is correctly deferred to a separate
review with its own probe and forged-identity fixtures rather than accepted as
the S5 shape.

## Confidence and caveats

Confidence is bounded by the `static-inspection` cap shared by both reviewer
dispatches; no higher-cap evidence is claimed. I traced the CCR-relevant code and
shared `_lib` modules and matched fixture expectations, but did not execute the
suite and did not exhaustively audit unrelated dispatch paths. The reconciled
items are S6 hardening input, not defects that block the recommendation-only S5
board, which I certify remains `strict_p3_certified: false`.
