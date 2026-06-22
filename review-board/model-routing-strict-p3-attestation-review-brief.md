# S6a Strict-P3 Route Attestation Review Brief

## Scope

Review PR #101 on branch `codex/model-routing-strict-p3-attestation`.

This slice implements the narrow S6a attestation gate for the exact route:

```yaml
family: glm
serving_provider: neuralwatt
execution_cli: opencode
wire_protocol: openai-compatible
model_id: glm-5.2
route_attestation_profile_id: neuralwatt-opencode-glm-5-2-v1
```

S6a promotes only this named profile to `attested-third-party` strict-P3
eligibility when same-capture live probe evidence validates. Generic OpenCode,
Claude Code Router, Neuralwatt-as-family, slash-laundered model refs, and
self-asserted router records must remain non-strict or rejected.

This board reviews the implementation. It must not claim GPT participation, and
it must not claim GLM participated as a reviewer. The live GLM/Neuralwatt/
OpenCode probe is separately labeled operator-provided route evidence unless a
reviewer actually reruns it with Neuralwatt credentials.

## Files To Inspect

- `manifest/route-attestation-profiles.yaml`
- `scripts/_lib/route_attestation.py`
- `scripts/_lib/route_trust.py`
- `scripts/_lib/route_redaction.py`
- `scripts/dispatch-family-review.sh`
- `scripts/verify-family-dispatch.sh`
- `scripts/verify-lifecycle.sh`
- `scripts/verify-all.sh`
- `examples/model-routing-strict-p3-attestation-fixture.py`
- `examples/model-routing-opencode-fixture.py`
- `examples/model-routing-redaction-fixture.py`
- `examples/model-routing-neuralwatt-opencode-live-probe.py`
- `manifest/lifecycle-receipt-inventory.schema.yaml`
- `templates/02-phase-dispatch-handoff.md`
- `docs/specs/model-routing-strict-p3-attestation-spec.md`
- `docs/trackers/model-routing-and-tooling-abstraction.md`

## Implementation Contract

The only strict-P3-eligible third-party route profile is
`neuralwatt-opencode-glm-5-2-v1`. It binds:

```yaml
family: glm
serving_provider: neuralwatt
execution_cli: opencode
wire_protocol: openai-compatible
allowed_model_ids:
  - glm-5.2
opencode_provider_id: neuralwatt
opencode_model_ref: neuralwatt/glm-5.2
endpoint_origin_label: neuralwatt
required_redacted_env:
  - NEURALWATT_BASE_URL
  - NEURALWATT_API_KEY
allowed_artifact_sources:
  - worker_file
  - raw_transcript_promoted
  - opencode_written_file_promoted
```

`attested-third-party` is strict-P3 eligible only after profile and live-evidence
validation. If stored `attested-third-party` fails validation, route trust must
clamp the effective tier to `self-asserted-router` while still reporting the
attestation problems.

The live evidence must be external and hash-bound:

- `route_attestation_evidence.live_probe.producer` must be
  `dispatch-family-review.sh`.
- `evidence_artifact_path` must point to an adopter-root-relative sidecar.
- `evidence_artifact_sha256` must be `sha256:<64-hex>` and recomputed by the
  verifier.
- The sidecar payload must match the dispatch/result row for `profile_id`,
  `family`, `model_id`, `artifact_source`, `captured_at`, `prompt_sha256`,
  `artifact_sha256`, and `status: passed`.
- Inline self-copied evidence without a sidecar must fail strict attestation.

The dispatch wrapper must produce and propagate S6a route-attestation evidence
for the normal OpenCode route path, including appended lifecycle receipts. The
optional live probe may post-edit its own test result, but production wrapper
dispatches must not rely on manual YAML surgery.

OpenCode route stderr must be safe to persist. Raw OpenCode stderr may be used
only transiently for 429 detection, F38 artifact discovery, and failure-class
classification. Result and receipt evidence must point at sanitized stderr
bytes through the existing `stderr_path` and hash fields. The redaction
verifiers must stay strict and keep rejecting forged/static records whose
`stderr_path` contains raw secrets or generic high-entropy token leaks.

Lifecycle verification must remain tolerant for legacy non-strict routes only
where appropriate. If a non-strict receipt includes S6a attestation fields, it
must still enforce structural `route-attestation:` errors such as unknown
profile, missing sidecar, stale probe, and hash mismatch.

Family-only strict-P3 cardinality must be preserved. `serving_provider`,
`execution_cli`, `opencode_provider_id`, `wire_protocol`, and endpoint labels
must not add review-family cardinality.

## Mechanical Validation Already Run

The orchestrator shell has `NEURALWATT_BASE_URL` and `NEURALWATT_API_KEY`
missing, so it did not rerun the live Neuralwatt probe. The local shell did run:

- `git diff --check`
- `bash -n scripts/dispatch-family-review.sh scripts/verify-family-dispatch.sh scripts/verify-lifecycle.sh`
- `python3 examples/model-routing-strict-p3-attestation-fixture.py`
- `python3 examples/model-routing-opencode-fixture.py`
- `python3 examples/model-routing-redaction-fixture.py`
- `bash scripts/verify-frontmatter.sh`
- `bash scripts/verify-portability.sh`
- `bash scripts/verify-all.sh`

All passed. In the local `verify-all` run,
`examples/model-routing-neuralwatt-opencode-live-probe.py` skipped because the
Neuralwatt environment variables were absent.

The operator separately reported live route evidence on PR #101 head:

```text
PASS neuralwatt-opencode-live-probe[glm] glm-5.2 (worker_file) + S6a sidecar
PASS neuralwatt-opencode-live-probe (glm)
```

Treat that as operator-provided live evidence, not as a GLM review-board seat.

## Required Challenges

- Can any route other than the exact named GLM/Neuralwatt/OpenCode tuple become
  `attested-third-party` strict-P3 eligible?
- Can stored `attested-third-party` inflate trust when sidecar/profile
  validation fails?
- Can a self-copied inline live-probe object satisfy strict attestation without
  loading and hashing an external sidecar?
- Can sidecars be stale, missing, wrong-producer, wrong-profile, wrong-hash, or
  mismatched on prompt/artifact hashes without failing closed?
- Can the normal dispatch wrapper produce strict-P3-verifiable result and
  appended lifecycle receipt evidence without manual post-processing?
- Can OpenCode raw stderr or fallback stderr tails persist secret-like tokens?
- Did the stderr fix preserve 429/auth/not-found/timeout/failure-class
  evidence while keeping route-redaction strict?
- Can `family: opencode`, `family: neuralwatt`, Claude Code Router, generic
  OpenAI-compatible routes, or slash-laundered refs bypass family and model
  lineage checks?
- Does lifecycle verification still preserve family-only cardinality and reject
  malformed S6a attestation fields even on non-strict receipts?
- Is the spec honest that sidecar evidence is hash-consistency-bound under the
  framework's self-asserted receipt model, not tamper-proof until future HMAC or
  GitHub-attestation envelopes exist?
