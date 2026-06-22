---
id: model-routing-strict-p3-attestation-spec
type: atom
status: active
date: 2026-06-22
depends_on:
  - model-routing-and-tooling-abstraction-proposal
  - model-routing-and-tooling-abstraction-tracker
---

# Model Routing Strict-P3 Attestation Spec

S6a introduces the first named route attestation gate for third-party
strict-P3 eligibility. It is not a blanket OpenCode, Neuralwatt, router,
or OpenAI-compatible promotion.

## Named Profile

The only S6a profile is:

```yaml
route_attestation_profile_id: neuralwatt-opencode-glm-5-2-v1
family: glm
serving_provider: neuralwatt
execution_cli: opencode
wire_protocol: openai-compatible
model_id: glm-5.2
evidence_trust_tier: attested-third-party
```

The profile is defined in
`manifest/route-attestation-profiles.yaml`. Verifiers must reject or
clamp any stored `attested-third-party` claim that does not match a
known active profile.

## Evidence Contract

The route must provide all of the following:

- exact tuple match for family, serving provider, execution CLI, wire
  protocol, model id, OpenCode provider id, and OpenCode model ref;
- endpoint-origin audit metadata using a coarse label/hash, never a raw
  secret-bearing endpoint;
- redacted `NEURALWATT_BASE_URL` and `NEURALWATT_API_KEY` env/config
  metadata with positive redaction markers;
- allowed artifact source: `worker_file`, `raw_transcript_promoted`, or
  `opencode_written_file_promoted`;
- `route_attestation_evidence.live_probe` produced by
  `dispatch-family-review.sh` during the same completed dispatch, with
  an adopter-root-relative `evidence_artifact_path` and
  `evidence_artifact_sha256` for the probe sidecar;
- sidecar payload and receipt/result row binding the same capture by
  producer, status, profile id, family, model id, artifact source,
  captured_at, prompt hash, and artifact hash.

## Non-Goals

S6a does not make generic OpenAI-compatible routes strict-P3 eligible.
It does not promote Claude Code Router, OpenCode as a family,
Neuralwatt as a family, Z.ai as a family, or serving-provider/execution
CLI metadata as cardinality. Strict-P3 diversity remains derived from
the `family` lineage; GLM served through Neuralwatt still contributes
at most one GLM slot.

## Review Gate

This mechanism touches strict-P3 eligibility and therefore requires a
strict-P3-capable review board before any PR can be considered
merge-ready. If live Neuralwatt evidence is unavailable, implementation
may remain as fixtures/docs in a draft PR but must not claim
`strict_p3_review_complete`.

The local sidecar is hash-consistency-bound evidence, not a
cryptographic attestation. HMAC or GitHub-attestation envelopes remain
future hardening before this mechanism may be described as tamper-proof.
The optional Neuralwatt live probe exercises this normal dispatcher path;
it must not repair result YAML after dispatch.
Attested OpenCode route evidence must bind sanitized stderr artifacts,
not raw secret-like child stderr streams.
