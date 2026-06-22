---
id: log_20260621_add-strict-p3-route-attestation-profile
type: log
status: active
event_type: address-pr-101-route-attestation-review
source: cli
branch: codex/model-routing-strict-p3-attestation
created: 2026-06-21
---

# PR 101 S6a route attestation review follow-up

## Summary

Addressed PR #101 review feedback for S6a strict-P3 route attestation. The
attested Neuralwatt/OpenCode GLM path now requires hash-bound external live
probe evidence, failed stored attestation clamps to `self-asserted-router`, and
non-strict lifecycle verification still hard-fails malformed explicit S6a
metadata.

## Goal

Close the trust-tier footgun and make S6a evidence truthfully external to the
dispatch/result row while keeping PR #101 draft until real Neuralwatt live
evidence exists.

## Implementation

- Required `route_attestation_evidence.live_probe` to name the live-probe
  producer, adopter-root-relative sidecar path, sidecar sha256, and the row
  binding fields.
- Added sidecar loading, sha recomputation, YAML parsing, tuple binding, stale
  capture, prompt hash, artifact hash, producer, and profile validation.
- Changed failed stored `attested-third-party` validation to return
  `effective_tier: self-asserted-router` while preserving all diagnostics.
- Updated `dispatch-family-review.sh` so successful S6a runs write
  `review-board/.route-attestation/<capture_id>.live-probe.yaml`, inject the
  path/hash into the result row, propagate it to appended lifecycle receipts,
  and let the Neuralwatt live probe verify that normal path.
- Tightened lifecycle verification so non-strict legacy attested-third-party
  remains non-gating, but explicit malformed S6a profile/evidence fields fail.
- Derived S6a receipt/result model ids from the active profile/model ref path
  instead of hardcoding `glm-5.2`.
- Updated docs, schema comments, profile metadata, and fixtures to describe the
  hash-consistency sidecar contract.

## Key Decisions

- Inline self-copied live-probe evidence is not strict-P3 eligible.
- A failed S6a attestation must be safe for consumers that only read the
  effective tier and forget to inspect diagnostics.
- Local sidecar evidence is hash-consistency-bound, not cryptographically
  tamper-proof; HMAC or GitHub attestation remains future hardening.
- PR #101 must remain draft because `NEURALWATT_BASE_URL` and
  `NEURALWATT_API_KEY` are not available for real live evidence.

## Alternatives Considered

- Keeping the row-local `live_probe` block was rejected because it allowed the
  dispatch/result row to attest to itself.
- Suppressing all route-attestation diagnostics outside strict mode was rejected
  because malformed explicit S6a metadata should be caught early.
- Hardcoding the profile model literal in emitters was rejected in favor of
  deriving it from the profile/model ref shape.

## Impacts

- Strict-P3 eligibility for the named Neuralwatt/OpenCode GLM route now depends
  on an external sidecar with a verified hash and matching tuple fields.
- Generic OpenCode, OpenAI-compatible, Claude Code Router, slash-laundered, and
  forged first-party routes remain non-strict or rejected.
- Family-only cardinality remains preserved: the S6a route counts as one GLM
  lineage slot when valid.

## Testing

- `git diff --check`
- `bash -n scripts/dispatch-family-review.sh && bash -n scripts/verify-family-dispatch.sh && bash -n scripts/verify-lifecycle.sh`
- `python3 -m py_compile scripts/_lib/route_attestation.py scripts/_lib/route_trust.py examples/model-routing-strict-p3-attestation-fixture.py examples/model-routing-neuralwatt-opencode-live-probe.py examples/model-routing-contract-gates-fixture.py`
- `python3 examples/model-routing-contract-gates-fixture.py`
- `python3 examples/model-routing-strict-p3-attestation-fixture.py`
- `python3 examples/model-routing-redaction-fixture.py`
- `python3 examples/model-routing-opencode-fixture.py`
- `python3 examples/model-routing-claude-code-router-fixture.py`
- `PATH="$HOME/.opencode/bin:$PATH" NEURALWATT_PROBE_FAMILY=glm python3 examples/model-routing-neuralwatt-opencode-live-probe.py`
  (skipped because `NEURALWATT_BASE_URL` and `NEURALWATT_API_KEY` were not set)
- `bash scripts/verify-frontmatter.sh`
- `bash scripts/verify-portability.sh`
- `bash scripts/verify-all.sh`
