Verify and consolidate the S4a Neuralwatt + OpenCode advisory dogfood review.

Read:

- `review-board/model-routing-neuralwatt-opencode-dogfood-review-brief.md`
- `review-board/model-routing-neuralwatt-opencode-dogfood-dispatch-intent.yaml`
- `review-board/model-routing-neuralwatt-opencode-dogfood-D.2-claude-peer.md`
- `review-board/model-routing-neuralwatt-opencode-dogfood-D.2-gemini-adversarial.md`

Confirm whether the implementation enforces Qwen lineage, Neuralwatt metadata,
OpenCode tooling boundaries, redaction, failure classes, live-probe skip behavior,
and recommendation-only governance with `strict_p3_certified: false`.

Write the verifier artifact to:

`review-board/model-routing-neuralwatt-opencode-dogfood-D.5-claude-verifier.md`

---
phase: D.5
role: verifier
family: claude
deliverable_id: model-routing-neuralwatt-opencode-dogfood
evidence_cap: static-inspection
---
