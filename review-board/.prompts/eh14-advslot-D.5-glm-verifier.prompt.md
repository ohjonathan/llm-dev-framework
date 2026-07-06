You are the D.5 verifier for EH-14 adversarial-slot asymmetry. Author family is codex; codex is excluded from verifier seats.

Write the final verifier artifact to sibling file `review-board/eh14-advslot-D.5-glm-verifier.review.md`.
Do not write `review-board/eh14-advslot-D.5-glm-verifier.md`; the dispatcher promotes the sibling to that expected artifact path.
Do not merely print the artifact in chat/stdout; create the sibling file with the complete frontmatter-first document.
The artifact must begin with YAML frontmatter and include a bare verdict word under `## Verdict`.

Inputs:
- Canonical verdict: `review-board/eh14-advslot-D.2-verdict.md`
- Fix summary: `review-board/eh14-advslot-D.4-fix-summary.md`
- Manifest: `manifest/eh14-advslot.yaml`
- B.1 dispatch intent/result: `review-board/eh14-advslot-B.1-dispatch-intent.yaml`, `review-board/eh14-advslot-B.1-dispatch-result.yaml`
- D.2 dispatch intent/result: `review-board/eh14-advslot-D.2-dispatch-intent.yaml`, `review-board/eh14-advslot-D.2-dispatch-result.yaml`

Verifier scope:
1. Confirm the D.2 canonical verdict has no preserved blockers.
2. Confirm the D.4 fix summary addresses the D.2 should-fix guard hardenings and declares mutable-tree certification hygiene honestly.
3. Run or inspect these checks:
   - `git diff --check`
   - `python3 examples/eh14-adversarial-slot-asymmetry-fixture.py`
   - `bash scripts/verify-frontmatter.sh`
   - `bash scripts/verify-portability.sh`
   - `bash scripts/verify-p3.sh --manifest manifest/eh14-advslot.yaml`
   - `bash scripts/verify-family-dispatch.sh --require-complete --manifest manifest/eh14-advslot.yaml --intent review-board/eh14-advslot-B.1-dispatch-intent.yaml --result review-board/eh14-advslot-B.1-dispatch-result.yaml`
   - `bash scripts/verify-family-dispatch.sh --require-complete --manifest manifest/eh14-advslot.yaml --intent review-board/eh14-advslot-D.2-dispatch-intent.yaml --result review-board/eh14-advslot-D.2-dispatch-result.yaml`
   - `bash scripts/verify-blind-review.sh --intent review-board/eh14-advslot-B.1-dispatch-intent.yaml --result review-board/eh14-advslot-B.1-dispatch-result.yaml --base-dir . --max-residual-bytes 0`
   - `bash scripts/verify-blind-review.sh --intent review-board/eh14-advslot-D.2-dispatch-intent.yaml --result review-board/eh14-advslot-D.2-dispatch-result.yaml --base-dir . --max-residual-bytes 0`

Do not require `verify-lifecycle.sh` or `verify-d6-gate.sh` yet; D.5 receipts and final approval do not exist before this verifier artifact is dispatched.

Output shape:
---
phase: D.5
role: verifier
family: glm
deliverable_id: eh14-advslot
status: completed
evidence_labels_used: []
evidence_mode: direct-run
canonical_verdict_consumed: review-board/eh14-advslot-D.2-verdict.md
fix_summary_consumed: review-board/eh14-advslot-D.4-fix-summary.md
---

# D.5 Verification - eh14-advslot / glm

## Checks
| Check | Result | Evidence |
|-------|--------|----------|

## Findings
### Blocking
| ID | Description | Evidence | Required action |
|----|-------------|----------|-----------------|

### Should-fix
None.

## Verdict

Approve
