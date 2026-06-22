---
phase: D.2
role: adversarial
family: gemini
deliverable_id: model-routing-claude-code-router-exploration
status: completed
evidence_labels_used:
  - static-inspection
---
# S5 Claude Code Router Exploration D.2 Gemini Adversarial

## Verdict

Approve

## Findings

1. **Laundering via Custom Provider Config Keys**: The lineage sweep in `scripts/verify-family-dispatch.sh` only audits specific keys (`model_id`, `resolved_model`, `model_ref`) in `provider_config_redacted`. If the router or operator uses custom keys (e.g., `underlying_model`, `base_model`, `options.model`) to specify a Claude model, this check is bypassed, allowing non-GLM model leakage.
2. **Unchecked Command Argument Leakage**: The validation completely ignores `command_argv_redacted` for lineage verification. An attacker could specify `model_id: glm-5.2` while executing `claude --model claude-3-5-sonnet`, bypassing lineage restrictions.
3. **Brittle Serving Provider Pinning**: Enforcing a strict case-insensitive check of `serving_provider: zai` on both intent and result sides protects against provider drift but prevents legitimate regional host names or alternative provider routing under the CCR substrate.
4. **Trust Clamp Robustness**: The verifier correctly clamps the trust tier. If `router_substrate` is set, `derive_route_trust_tier` in `scripts/_lib/route_trust.py` returns `self-asserted-router`, neutralizing attempts to inflate the trust tier to `first-party-native`.
5. **Masquerading Prevention**: Attempts to forge `expected_provider` as `claude` or `claude-code-router` under the CCR intent are caught and blocked during intent validation.

## Attack Notes

1. **Masquerading via Redacted Endpoints**: Because the actual endpoint URL is redacted under `endpoint_origin_redacted: true` and replaced with a hash, static inspection cannot determine whether the endpoint points to a legitimate Z.ai boundary or an attacker-controlled masquerading reverse proxy.
2. **Substrate Omission Bypass**: An attacker might omit `router_substrate: claude-code-router` to bypass the trust clamp. However, doing so forces the verifier to treat it as a standard Claude route. With `family: glm`, this immediately triggers a provider mismatch since GLM and Claude map to different provider equivalence classes.

## Residual Risks

1. **Unattested Intermediate Proxies**: Since S5 is recommendation-only and defaults to `self-asserted-router`, there is no cryptographic guarantee that the model results were not manipulated by intermediate proxies. S6 attestation is required to mitigate this.
2. **Model Restriction Key Asymmetry**: Model restrictions remain family-keyed. If an operator attempts to key restrictions by `serving_provider` or `wire_protocol`, the verifier treats them as unknown keys, leaving the route unrestricted.
