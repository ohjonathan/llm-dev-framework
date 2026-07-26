---
artifact_kind: post-board-falsification-request
stage: post_board
manifest_path: manifests/wave-1-dispatch-controls.yaml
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

Attack the closeout evidence of Wave 1 Lane B after the advisory board's terminal
concurrence. Two targets:

1. **The shipped controls.** Re-derive the #228 pre-spend bound and the #246
   receipt-bound concurrency proof yourself and try to construct a breaking
   input. Do not trust the packet's claims about what is enforced.
2. **This deliverable's own lifecycle evidence.** Try to make
   `manifests/wave-1-dispatch-controls.yaml` and
   `review-board/wave-1-dispatch-controls/lifecycle-receipts.yaml` clear the
   provider-limited fallback verifier while carrying a false claim — a flipped
   certification boolean, a wrong artifact hash, a wrong or missing blockage
   evidence file, a missing seat, or a receipt claiming two evidence categories
   at once. If any of those clears, the closeout is a label rather than a proof.

## Context

- Manifest: `manifests/wave-1-dispatch-controls.yaml`
- Deliverable: `wave-1-dispatch-controls`
- Manifest version: `2.1.0`
- Issues: `#228` (bounded review circuit breaker, pre-spend gate) and `#246`
  (dispatch-wave concurrency by construction — parent-owned wave REMAINS OPEN)
- Evidence mode: `provider_limited_fallback`; no strict-P3 claim is made
  anywhere and the board outcome is HELD
- Board: B.1 -> D.2 -> D.5, 3 of 3 rounds, two non-author families (codex, glm),
  every seat in its own detached worktree; both terminal seats returned a
  positive canonical verdict word with zero open findings

## Execution constraint for this pass — NO EXTERNAL ROUND

This pass was executed **locally by the implementation orchestrator**, not by an
external family, and **no provider was dispatched**. Two reasons, both recorded
rather than worked around:

- The orchestrator's authority envelope for this closeout forbids any
  external/provider dispatch.
- The board's hard 3-round ceiling is spent. There is never a Round 4, so a
  fourth external round could not be run even if provider dispatch were permitted for this role.

Consequently this pass is **self-falsification**, which is strictly weaker than
an independent falsifier: it cannot surface a blind spot the orchestrator shares
with its own artifacts. That weakness is the reason every probe below is a
*mechanical* one with a runnable repro and a recorded exit code, rather than a
judgment. It is not review-family evidence and carries no authority.

## Output

Post one terse paragraph per probe: what was attacked, the verdict, and the
repro. Do not claim approval, concurrence, certification, D.6 approval, merge
readiness, or release authority.
