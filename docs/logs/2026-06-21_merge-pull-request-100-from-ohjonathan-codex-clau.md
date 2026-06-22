---
id: log_20260621_merge-pull-request-100-from-ohjonathan-codex-clau
type: log
status: active
event_type: s6a-strict-p3-route-attestation
source: cli
branch: codex/model-routing-strict-p3-attestation
created: 2026-06-21
---

# S6a Strict-P3 Route Attestation

## Goal

Implement a narrow strict-P3 attestation gate for exactly the
GLM/Neuralwatt/OpenCode/OpenAI-compatible `glm-5.2` route, while keeping
generic OpenCode and Claude Code Router routes advisory.

## Key Decisions

- Added framework-owned attestation profile
  `neuralwatt-opencode-glm-5-2-v1` in
  `manifest/route-attestation-profiles.yaml`.
- Added `scripts/_lib/route_attestation.py` and wired
  `attested-third-party` trust through `route_trust.py`, lifecycle
  verification, family dispatch verification, and dispatch result/receipt
  emission.
- Required same-capture live evidence to bind profile id, family, model id,
  artifact source, capture timestamp, prompt hash, and artifact hash.
- Preserved family-only cardinality: Neuralwatt remains serving metadata, not
  a review-family slot.
- Documented S6a in the model-routing proposal, tracker, handoff template, and
  a dedicated spec.

## Alternatives Considered

- Promoting all OpenAI-compatible OpenCode routes to `attested-third-party` was
  rejected because it would launder generic router evidence into strict-P3
  eligibility.
- Treating Neuralwatt as its own review family was rejected because it would
  violate family-only cardinality.
- Accepting stored `attested-third-party` claims without live evidence was
  rejected because S6a requires same-capture attestation.

## Impacts

- Strict-P3 eligibility for `attested-third-party` is now possible only through
  the named S6a profile and evidence contract.
- Generic OpenCode routes remain advisory `self-asserted-router` routes.
- Missing Neuralwatt live credentials still block merge-ready strict-P3
  completion; local fixtures can validate the static contract, but live
  evidence is pending.

## Testing

- `git diff --check`
- `bash -n scripts/dispatch-family-review.sh`
- `bash -n scripts/verify-family-dispatch.sh`
- `bash -n scripts/verify-lifecycle.sh`
- `bash scripts/verify-frontmatter.sh`
- `bash scripts/verify-portability.sh`
- `python3 examples/model-routing-contract-gates-fixture.py`
- `python3 examples/model-routing-redaction-fixture.py`
- `python3 examples/model-routing-opencode-fixture.py`
- `python3 examples/model-routing-strict-p3-attestation-fixture.py`
- `python3 examples/model-routing-claude-code-router-fixture.py`
- `PATH="$HOME/.opencode/bin:$PATH" NEURALWATT_PROBE_FAMILY=glm python3 examples/model-routing-neuralwatt-opencode-live-probe.py`
  skipped because `NEURALWATT_BASE_URL` and `NEURALWATT_API_KEY` are unset.
- `bash scripts/verify-all.sh`
