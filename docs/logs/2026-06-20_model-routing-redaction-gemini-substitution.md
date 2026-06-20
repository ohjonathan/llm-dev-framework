---
id: log_20260620_model-routing-redaction-gemini-substitution
type: log
status: active
event_type: review_evidence
source: codex
branch: codex/model-routing-redaction
created: 2026-06-20
---

# model-routing-redaction Gemini Substitution

This log is the scoped authority for substituting only
`model-routing-redaction-D.2-gemini-adversarial` with
`model-routing-redaction-D.2-claude-substitute-adversarial`.

The Gemini adversarial seat has wrapper-recorded failed evidence. AGY attempts
timed out or produced non-verdict stdout, and direct Gemini CLI failed with the
installed provider client error. The substitution scope is
`single_dispatch`; it is not a blanket Gemini-provider waiver and does not
change S2 route-trust, schema, cardinality, or runtime support.
