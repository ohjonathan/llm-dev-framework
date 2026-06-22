Perform adversarial static review of PR #101 S6a strict-P3 route attestation.

Read:

- `review-board/model-routing-strict-p3-attestation-review-brief.md`
- `review-board/model-routing-strict-p3-attestation-dispatch-intent.yaml`
- `manifest/route-attestation-profiles.yaml`
- `scripts/_lib/route_attestation.py`
- `scripts/_lib/route_trust.py`
- `scripts/_lib/route_redaction.py`
- `scripts/dispatch-family-review.sh`
- `scripts/verify-family-dispatch.sh`
- `scripts/verify-lifecycle.sh`
- `examples/model-routing-strict-p3-attestation-fixture.py`
- `examples/model-routing-opencode-fixture.py`
- `examples/model-routing-redaction-fixture.py`
- `examples/model-routing-neuralwatt-opencode-live-probe.py`
- `docs/specs/model-routing-strict-p3-attestation-spec.md`

Attack:

- tuple/profile/model/provider/CLI/protocol mismatches;
- inline self-copy evidence without an external sidecar;
- missing, stale, wrong-producer, wrong-profile, or hash-mismatched sidecars;
- same-capture binding gaps on `captured_at`, prompt hash, artifact hash, family,
  model, artifact source, or status;
- trust-tier inflation after failed attestation;
- normal wrapper dispatches that cannot produce result and lifecycle evidence;
- OpenCode raw stderr or fallback stderr-tail token leaks;
- slash laundering and generic OpenAI-compatible route promotion;
- Claude Code Router or Neuralwatt/OpenCode family/cardinality drift;
- backwards compatibility regressions for legacy advisory or non-strict routes.

Do not claim GLM participated as a reviewer. The live GLM probe in the brief is
operator-provided route evidence only.

Your entire final response must be the complete review artifact. Start with the
YAML frontmatter below as the first byte of the response. Do not include a
preface, summary, file link, code fence, or any text after the artifact.

The artifact must begin exactly with:

```yaml
---
phase: D.2
role: adversarial
family: gemini
deliverable_id: model-routing-strict-p3-attestation
status: completed
evidence_labels_used:
  - static-inspection
evidence_cap: static-inspection
---
```

Then include:

- `# S6a Strict-P3 Route Attestation D.2 Gemini Adversarial`
- `## Verdict`
- one bare verdict word on the next nonblank line: `Approve`, `Request changes`,
  `Reject`, or `Concur`
- `## Findings`
- `## Attack Notes`
- `## Residual Risks`

Keep the artifact under 180 lines. If you approve with caveats, use `Approve`
as the bare verdict and put warnings in Findings or Residual Risks.

