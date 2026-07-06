You are the D.5 verifier for EH-14 adversarial-slot asymmetry. Author family is codex; codex is excluded from verifier seats.

Emit exactly one frontmatter-first verifier artifact on stdout for expected artifact path `review-board/eh14-advslot-D.5-gemini-verifier.md`. The first byte of your response must be `-` from the opening `---` frontmatter fence. Do not write any preamble, status note, analysis, "waiting" sentence, markdown fence, or postscript before or after the artifact. The first Markdown content line after frontmatter must be a single H1. Include a bare verdict word under `## Verdict`.

Inputs:
- Canonical verdict: `review-board/eh14-advslot-D.2-verdict.md`
- Fix summary: `review-board/eh14-advslot-D.4-fix-summary.md`
- Manifest: `manifest/eh14-advslot.yaml`
- B.1 dispatch intent/result: `review-board/eh14-advslot-B.1-dispatch-intent.yaml`, `review-board/eh14-advslot-B.1-dispatch-result.yaml`
- D.2 dispatch intent/result: `review-board/eh14-advslot-D.2-dispatch-intent.yaml`, `review-board/eh14-advslot-D.2-dispatch-result.yaml`

Static verifier scope:
1. Confirm the D.2 canonical verdict has no preserved blockers.
2. Confirm the D.4 fix summary addresses the D.2 should-fix guard hardenings and declares mutable-tree certification hygiene honestly.
3. Inspect the declared command list and report whether the commands are appropriate. Do not claim direct-run unless you actually ran the command.
4. Do not require `verify-lifecycle.sh` or `verify-d6-gate.sh` yet; D.5 receipts and final approval do not exist before this verifier artifact is dispatched.

Output shape:
---
phase: D.5
role: verifier
family: gemini
deliverable_id: eh14-advslot
status: completed
evidence_labels_used: [static-inspection]
evidence_mode: static-inspection
canonical_verdict_consumed: review-board/eh14-advslot-D.2-verdict.md
fix_summary_consumed: review-board/eh14-advslot-D.4-fix-summary.md
---

# D.5 Verification - eh14-advslot / gemini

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
