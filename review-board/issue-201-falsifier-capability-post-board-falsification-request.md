---
artifact_kind: post-board-falsification-request
stage: post_board
manifest_path: manifest/issue-201-falsifier-capability.yaml
lifecycle_effect: none
evidence_effect: none
strict_p3_evidence: false
status: ready
---
# Post Board Advisory Falsification Request

## Stance

```text
STANCE:
· Falsify, don't confirm. Assume a 3-family board already approved this and
  still missed something. Find it.
· Don't trust the description's claims. Re-derive the key invariant, try to break it.
· A finding needs a runnable repro (or the exact command you'd run).
  No repro = not a finding.
· Output: what you attacked + verdict + repro. Terse.
```

## Fluid ask

Attack the reviewed tree after the fixed-roster D.5 evidence. Re-derive the
advisory-only invariant and try to construct a compact answer or report path
that mis-scores a seed, control, or reproduction; leaks into routing, trust,
records, or receipts; asserts authority; or defeats global diversity selection.
Give an exact repro for any finding.

## Context

- Manifest: `manifest/issue-201-falsifier-capability.yaml`
- Deliverable: `issue-201-falsifier-capability`
- Manifest version: `2.1.0`
- Summary: Add an advisory falsifier capability benchmark with three diverse post-board attack-angle recommendations.

## Output

Post one terse paragraph: what you attacked, verdict, and any repro. Do not claim approval, concurrence, certification, D.6 approval, merge readiness, or release authority.
