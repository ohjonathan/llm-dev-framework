Perform adversarial static review of the S4a Neuralwatt + OpenCode dogfood route.

Read:

- `review-board/model-routing-neuralwatt-opencode-dogfood-review-brief.md`
- `review-board/model-routing-neuralwatt-opencode-dogfood-dispatch-intent.yaml`

Attack forged `family: opencode` or `family: neuralwatt` claims, non-Qwen model
leakage, malformed slash-separated `opencode_model_ref` values, Neuralwatt env
metadata gaps, trust-tier inflation, raw endpoint/secret/config leaks,
invalid OpenCode failure states, and any strict-P3/cardinality promotion.

Write the verdict artifact to:

`review-board/model-routing-neuralwatt-opencode-dogfood-D.2-gemini-adversarial.md`

---
phase: D.2
role: adversarial
family: gemini
deliverable_id: model-routing-neuralwatt-opencode-dogfood
evidence_cap: static-inspection
---
