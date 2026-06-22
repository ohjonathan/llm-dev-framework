---
phase: D.2
role: peer
family: claude
deliverable_id: model-routing-claude-code-router-exploration
status: completed
evidence_labels_used:
  - static-inspection
evidence_cap: static-inspection
---

# S5 Claude Code Router Exploration — D.2 Claude Peer Review

## Verdict

Approve

This is a peer/static review under a `static-inspection` evidence cap on a
slice whose board is explicitly `merge_authority: recommendation_only` with
`strict_p3_certified: false`. The approval is a recommendation that the S5
implementation faithfully closes CMN-1 and upholds every invariant in the
review brief; it is not a strict-P3 certification and confers no promotion
authority. The findings in §"Recommendation-only follow-ups" are
non-blocking hardening notes for S6, not change requests.

## Scope and method

I statically inspected the brief, the dispatch intent, `scripts/_lib/route_trust.py`,
`scripts/_lib/route_redaction.py`, the CCR-relevant logic in
`scripts/verify-family-dispatch.sh`, the executable fixture
`examples/model-routing-claude-code-router-fixture.py`, the optional
`examples/model-routing-claude-code-router-live-probe.py`, and §7–§9 of the
proposal plus the tracker rows for S5/CMN-1. I did not execute the validation
suite; I traced control flow against the contract and the fixture's
assert/needle expectations.

## Focus-area findings

**`router_substrate` as lower-trust metadata — upheld.**
`derive_route_trust_tier` (route_trust.py:70–104) returns
`self-asserted-router` for *any* non-empty `router_substrate` token before it
ever reaches a native-path check (lines 93–94). This is the load-bearing
clamp: it is family-agnostic, so it holds even outside the GLM path (e.g.
`family: claude` + `router_substrate: claude-code-router` cannot derive
`first-party-native`). `router_substrate` does not enter provider-equivalence,
cardinality, or the executable allowlist — it is read only as route metadata.
This is the correct field choice for CMN-1.

**Trust clamp below `first-party-native` — reliable, defense-in-depth.**
Three independent layers reject a forged tier: (1) the derivation clamp above;
(2) `validate_route_trust_tier` flags `first-party-native` that "overstates"
the derived tier (lines 166–170); (3) the CCR result branch adds the explicit
"cannot assert first-party-native trust" problem
(verify-family-dispatch.sh:3170–3171). The `forged-first-party-native` fixture
exercises this and expects both `first-party-native` and `self-asserted-router`
in the diagnostics. Any non-blank `router_substrate` that fails to tokenize
(`route_metadata_token` → `None`) also short-circuits to `self-asserted-router`
(lines 91–92), so a malformed substrate cannot escape the clamp.

**GLM/Z.ai CCR route-tuple honesty — tightly bound.**
The accepted shape is gated on the full conjunction in
`result_is_ccr_advisory_route` (3924–3939): `family == execution_provider ==
glm`, `execution_cli == claude`, `router_substrate == claude-code-router`,
`serving_provider == zai`, `wire_protocol == anthropic-compatible`,
`evidence_trust_tier == self-asserted-router`, plus endpoint-audit metadata.
Intent-side mirrors this (2138–2154), and `serving_provider != zai`,
non-`anthropic-compatible` wire, missing `router_substrate`, missing endpoint
label, and a non-lowercase serving token each have a dedicated FAIL path with a
matching fixture (`non-zai-serving-provider`, `wrong-wire-protocol`,
`missing-result-router-substrate`, `missing-endpoint-audit`,
`malformed-serving-provider`).

**Claude executable-stem handling — correct.**
For a GLM route through the `claude` binary the realpath stem is `claude`
while `execution_provider` is `glm`, so the stem≠provider guard would normally
fire (3932–4016). The `is_ccr_advisory_route` exception (3995–3998) is the
right shape: it requires `exp_prov == fam` *and* `accepted_stem == "claude"`
*and* the full `result_is_ccr_advisory_route` predicate. A `family: glm` +
`execution_cli: claude` receipt that is not an honestly-declared CCR route
fails the stem match — you cannot run a GLM review through the Claude binary
without committing to the entire lower-trust tuple. It mirrors the
`is_gpt_via_codex` / `is_gemini_via_agy_substrate` precedent rather than
widening the allowlist.

**Non-GLM / Claude model laundering — blocked on every surface I checked.**
The lineage sweep (3210–3234) runs `same_family_model("glm", …)` over
`expected_model`, `model_id`, `resolved_model`, `model_used`,
`primary_model_requested`, and every `model_candidate_list` entry; GLM lineage
requires `"/" not in m and (glm- prefix or == glm)` (route helper 699–700), so
`claude-3-5-sonnet`, a provider-prefixed `zai/…`, and a Claude entry smuggled
into the candidate list all fail with "is not in GLM lineage". The
`resolved-model-claude-launder` and `candidate-list-claude-launder` fixtures
confirm this. Critically, the block is gated on `ccr_advisory_route_intent OR
res.router_substrate` (3162), so a result that *asserts* `router_substrate`
without an honest intent still gets swept.

**Nested `provider_config_redacted` model metadata — covered.**
`model_id`, `resolved_model`, and `model_ref` inside
`provider_config_redacted` are independently lineage-checked (3184–3209), with
`model_ref` split on `/` before the check. The
`provider-config-claude-launder` fixture proves the nested
`provider_config_redacted.model_id` path is caught. This closes the most
plausible laundering channel (the router's own resolved-model echo).

**`family: claude-code-router` rejection — both directions.**
Rejected at intent parse (1538–1545) and on the result family field
(2752–2757), with `invalid-family-intent` and `invalid-family-result`
fixtures. `expected_provider` of both `claude` and `claude-code-router` is
rejected (2147–2150) — the Anthropic-compatible masquerade vector — and the
GLM execution_provider/expected_provider binding means a `family: glm` route
claiming `expected_provider: anthropic` cannot reach the accepted tuple.

**Endpoint / redaction coverage — strong on the contract's named vectors.**
`ANTHROPIC_BASE_URL` and `ANTHROPIC_AUTH_TOKEN` are in `SECRET_NAME_EXACT`, so
an unredacted value under those keys fails structured redaction
(`raw-anthropic-base-url` fixture). The file-surface scan catches bearer
tokens, `sk-`/JWT/high-entropy leaks across artifact/prompt/raw/stderr
(`file-surface-leak`). Missing endpoint-audit metadata fails via both
`result_is_ccr_advisory_route` falsification and
`route_requires_endpoint_audit` (`missing-endpoint-audit`). The CCR route
forces `endpoint_origin_*` audit metadata, so raw internal/private endpoint
URLs anywhere in the row are caught by the `endpoint_audit_asserted` walk
(route_redaction.py:994–1001).

**Optional probe — non-secret and skips cleanly.**
The live probe reports only `present-redacted`/`absent` coarse states, never a
value, requires explicit `LLM_DEV_CCR_LIVE_PROBE=1`, and skips with rc 0 when
`claude` is absent or no coarse CCR/router signal is present. It sends no model
request and states no router-mediated evidence is strict-P3 eligible. Matches
the brief.

**Recommendation-only governance boundary — intact.**
The dispatch intent declares `merge_authority: recommendation_only`,
`strict_p3_certified: false`, `strict_p3_capable_evidence: false`. The verifier
never promotes a router route: `STRICT_P3_ELIGIBLE_TRUST_TIERS` is
`{first-party-native}` only, and an `explicit_or_route` non-advisory row whose
effective tier is not in that set is failed (2893–2901). S6 is consistently
documented as the only promotion path.

## Recommendation-only follow-ups (non-blocking; for S6 design input)

1. **Delegated-model markers vs. the result-side lineage sweep.** At intent
   parse, `expected_model: auto` short-circuits before the CCR lineage check
   (verify-family-dispatch.sh:1631–1632), so an `auto`-delegated CCR route is
   accepted at intent. But the result sweep (3210) checks the intent's
   `expected_model` with no exemption for the delegation markers that
   `model_restriction_problem` honors (`auto`, `cli-default-unknown`,
   `cli-config-default`), so `same_family_model("glm","auto")` → False and the
   row fails with a misleading "is not in GLM lineage". The implemented
   fixtures always pin a literal `glm-*`, so this is latent, but the
   intent/result asymmetry should be resolved deliberately in S6: either
   reject `auto` at intent for router routes, or exempt the delegation markers
   in the lineage sweep (matching the brief's "logical `expected_model`"
   framing). This same asymmetry exists on the OpenCode advisory path.

2. **Public raw endpoint URL under a generic nested key.** The endpoint-leak
   walk only flags internal/private hosts (`_url_looks_like_raw_endpoint_leak`,
   route_redaction.py:761–768), and `_is_endpoint_field` recognizes only
   specific key names (`base_url`, `*_base_url`, `endpoint_url`, …) — not a
   generic `endpoint` key. A *public* raw URL placed at
   `provider_config_redacted.endpoint` (the fixture voluntarily sets it to
   `<redacted>`) would evade both, since there is no positive requirement that
   that nested key be a redaction marker. Low severity (a public serving host
   is coarse and `serving_provider: zai` is already disclosed), but it slightly
   undercuts the coarse-only endpoint discipline that `endpoint_origin_hash` /
   `endpoint_origin_label` exist to enforce. Recommend S6 require redaction-
   marker discipline on nested endpoint-bearing keys regardless of host class.

## Required-challenge responses

- **Right field, or different S6 executable-substrate model?** `router_substrate`
  as additive lower-trust metadata is the right CMN-1 closure. The proposal
  already reserves `execution_cli: claude-code-router` as a *separate*
  substrate requiring its own review and explicitly does not accept it as the
  default S5 shape (proposal §7, 451–458) — that is the correct place to defer
  the executable-substrate question.
- **Can CCR later be `execution_cli: claude-code-router`?** Yes, but only with
  a probe showing a distinct CCR executable surface, a named substrate
  exception schema, and a forged-identity fixture matrix (the S6 / S3-style
  precedent). S5 leaves enough scaffolding (the substrate-exception pattern,
  the lineage/endpoint fixtures) for that design.
- **Can router-mediated Claude launder family/provider/CLI/cardinality?** Not
  on the surfaces inspected — family rejection, provider/expected_provider
  binding, stem gating, and the lineage sweep each block a distinct vector.
- **Can an Anthropic-compatible endpoint masquerade as first-party Anthropic?**
  No — the `router_substrate` clamp and `expected_provider in {claude,
  claude-code-router}` rejection both fire.
- **Does S5 leave enough for S6 attestation?** Yes — the closed trust-tier
  enum, the `attested-third-party`-has-no-mechanism problem string, and the
  recommendation-only governance scaffolding give S6 a clean starting point.

## Confidence and caveats

Confidence is bounded by the `static-inspection` cap: I traced logic and
fixture expectations but did not run `verify-all.sh`, the fixtures, or the
probe. The verifier file is large and I read the CCR-relevant regions plus the
shared `_lib` modules end to end; I did not exhaustively audit unrelated
dispatch paths. The two follow-ups are hardening recommendations for S6, not
defects that should block the recommendation-only S5 board.
