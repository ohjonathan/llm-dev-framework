You are providing an ADVISORY verification for `eh9-eh12` at phase D.5, covering
the harness-blocked Gemini verifier seat.

IMPORTANT — AUTHOR-FAMILY (claude) ADVISORY verification: WARNING-ONLY and
NON-COUNTABLE. It does not satisfy the strict-P3 D.5 verifier seat; it stands in,
advisory-only, until the Gemini seat is re-adjudicated when AGY ≥1.1.1.

Output only one verdict-shaped Markdown artifact to
`review-board/eh9-eh12/D.5-claude-verifier.md` (stdout may mirror it). Do NOT
spawn sub-agents or nested dispatches; always end by writing the verdict.

Required frontmatter (note self_review + advisory flags):
---
id: eh9-eh12-D.5-claude-verifier
deliverable_id: eh9-eh12
phase: D.5
role: verifier
family: claude
evidence_labels_used: [static-inspection]
self_review: true
advisory_only: true
covers_blocked_family: gemini
status: completed
---

# D.5 Claude Advisory Verification (covering blocked Gemini)

Advisory verification that the eh9-eh12 acceptance gates pass at HEAD. You may run:
- `python3 examples/eh9-first-party-round-trip-fixture.py`
- `bash examples/eh12-runner-order-fixture.sh`
- `bash scripts/verify-schema.sh --manifest manifests/eh9-eh12.yaml`
- `bash scripts/verify-p3.sh --manifest manifests/eh9-eh12.yaml`
- `bash scripts/verify-changed-path-scope.sh --manifest manifests/eh9-eh12.yaml --base d0119453c30a8a395d7ea26e89d8e6581c2f2165`

Confirm the gates pass, the EH-9 negative controls + guard fire, and no frozen
surface changed. Warning-only; NOT strict-P3.

Use sections:
## Gates Checked
## Findings
## Verdict

Under `## Verdict`, the first nonblank line must be exactly one of: `Approve`,
`Request changes`, `Reject`, or `Concur`. (Advisory — non-countable.)
