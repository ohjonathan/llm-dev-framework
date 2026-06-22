---
id: log_20260621_bind-route-attestation-to-live-probe-sidecar
type: log
status: active
event_type: address-pr-101-wrapper-attestation-follow-up
source: cli
branch: codex/model-routing-strict-p3-attestation
created: 2026-06-21
---

# Bind route attestation to live probe sidecar

## Summary

Addressed PR #101 meta-orchestrator feedback that S6a attested dispatches
could not produce verifiable strict-P3 lifecycle receipts through the normal
wrapper path.

## Changes Made

- Moved S6a sidecar production into `dispatch-family-review.sh` for successful
  named GLM/Neuralwatt/OpenCode attested captures.
- Propagated `route_attestation_evidence.live_probe` into both dispatch result
  rows and appended lifecycle receipt entries.
- Updated the Neuralwatt live probe so it verifies dispatcher-produced sidecar
  evidence instead of post-editing result YAML.
- Added fixture coverage for a real wrapper `--append-receipt` S6a dispatch,
  including `verify-family-dispatch.sh --require-complete` and lifecycle
  verification of the appended receipt.
- Updated the S6a spec, proposal, tracker, handoff template, profile manifest,
  and receipt schema wording to name dispatcher-produced, hash-bound sidecars.

## Testing

- `git diff --check`
- `bash -n scripts/dispatch-family-review.sh && bash -n scripts/verify-family-dispatch.sh && bash -n scripts/verify-lifecycle.sh`
- `python3 -m py_compile scripts/_lib/route_attestation.py scripts/_lib/route_trust.py scripts/_lib/route_redaction.py examples/model-routing-strict-p3-attestation-fixture.py examples/model-routing-neuralwatt-opencode-live-probe.py examples/model-routing-contract-gates-fixture.py`
- `python3 examples/model-routing-strict-p3-attestation-fixture.py`
- `python3 examples/model-routing-contract-gates-fixture.py`
- `python3 examples/model-routing-redaction-fixture.py`
- `python3 examples/model-routing-opencode-fixture.py`
- `python3 examples/model-routing-claude-code-router-fixture.py`
- `PATH="$HOME/.opencode/bin:$PATH" NEURALWATT_PROBE_FAMILY=glm python3 examples/model-routing-neuralwatt-opencode-live-probe.py` (skipped: missing `NEURALWATT_BASE_URL` and `NEURALWATT_API_KEY`)
- `bash scripts/verify-family-dispatch.sh --allow-pending`
- `bash scripts/verify-frontmatter.sh`
- `bash scripts/verify-portability.sh`
- `bash scripts/verify-all.sh`

Live Neuralwatt evidence remains missing in this environment, so PR #101 must
stay draft until a credentialed live run produces dispatcher sidecar evidence.
