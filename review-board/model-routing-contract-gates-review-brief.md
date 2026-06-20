# PR #80 S1 Contract Gates Review Brief

Review the current working tree for the S1 model-routing contract-gate implementation. This is a narrow implementation slice. It must not add OpenCode, GLM runtime support, Z.ai/Neuralwatt/self-hosted provider support, endpoint config, API keys, or router runtime support.

Primary files to inspect:

- `scripts/verify-family-dispatch.sh`
- `scripts/verify-lifecycle.sh`
- `scripts/_lib/provider_equivalence.py`
- `manifest/lifecycle-receipt-inventory.schema.yaml`
- `manifest/deliverable-manifest.schema.yaml`
- `templates/02-phase-dispatch-handoff.md`
- `docs/model-routing-and-tooling-abstraction-proposal.md`
- `docs/trackers/model-routing-and-tooling-abstraction.md`
- `examples/model-routing-contract-gates-fixture.py`
- `examples/model-routing-contract-gates-fixtures/`
- `scripts/verify-all.sh`

Validation already run by the implementer before this board:

- `git diff --check`
- `bash scripts/verify-frontmatter.sh`
- `bash scripts/verify-portability.sh`
- `bash scripts/verify-family-dispatch.sh --allow-pending`
- `bash scripts/verify-lifecycle.sh --help >/dev/null`
- `python3 examples/model-routing-contract-gates-fixture.py`
- `bash scripts/verify-all.sh`

Challenge these points explicitly:

- Cardinality: `serving_provider`, `execution_cli`, and `wire_protocol` must not influence family/provider cardinality.
- Trust-tier derivation/clamping: stored `evidence_trust_tier` must never promote evidence; effective trust must derive from verifier-owned route evidence.
- Legacy behavior: missing new fields must display as `legacy-unattested` only and must not gate, ungate, or restamp historical receipts.
- Lifecycle status mapping: strict receipts with explicit ineligible tiers must fail; provider-limited and operator-judged statuses must remain driven by existing receipt booleans.
- Model-restriction keying: restrictions remain keyed by `family` or provider-stem lineage; `serving_provider` keys must fail as unknown policy keys.
- Runtime non-goals: no accidental OpenCode, GLM/router runtime enablement, endpoint config, API keys, or provider support should appear.

Return a markdown artifact with YAML frontmatter:

```yaml
---
phase: D.2
role: <peer|adversarial|verifier>
family: <claude|gemini>
status: completed
evidence_labels_used:
  - static-inspection
---
```

Use the repository F35 verdict vocabulary exactly: `Approve`, `Request changes`,
`Reject`, or `Concur`. If the artifact approves with caveats, use the bare
verdict word `Approve` and place warnings in Findings or Residual Risks.
Include findings first, then residual risks. Do not claim strict-P3
certification unless lifecycle and dispatch evidence satisfy repository rules.
