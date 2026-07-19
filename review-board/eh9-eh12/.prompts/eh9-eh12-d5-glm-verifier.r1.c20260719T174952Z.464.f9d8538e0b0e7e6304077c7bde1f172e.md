You are the GLM verifier for `eh9-eh12` at phase D.5 (verification).

Output only one verdict-shaped Markdown artifact to
`review-board/eh9-eh12/D.5-glm-verifier.md` (stdout may mirror it). Do NOT run or
construct nested `dispatch-family-review.sh` invocations or spawn sub-agents. Your
FINAL action MUST be to write the verdict — if a command is refused, note it and
continue.

Required frontmatter:
---
id: eh9-eh12-D.5-glm-verifier
deliverable_id: eh9-eh12
phase: D.5
role: verifier
family: glm
evidence_labels_used: [direct-run]
status: completed
---

# D.5 GLM Verification

Verify (by DIRECT RUN — countable evidence) the eh9-eh12 acceptance gates at HEAD
on branch `claude/eh9-eh12`. Run each and record exit status / key output:
- `python3 examples/eh9-first-party-round-trip-fixture.py`  (expect 0; 8 asserts)
- `bash examples/eh12-runner-order-fixture.sh`  (expect 0; 8 asserts)
- `python3 -m py_compile examples/eh9-first-party-round-trip-fixture.py`  (expect 0)
- `bash -n scripts/verify-all.sh`  (expect 0)
- `bash scripts/verify-schema.sh --manifest manifests/eh9-eh12.yaml`  (expect 0)
- `bash scripts/verify-p3.sh --manifest manifests/eh9-eh12.yaml`  (expect 0)
- `bash scripts/verify-changed-path-scope.sh --manifest manifests/eh9-eh12.yaml --base d0119453c30a8a395d7ea26e89d8e6581c2f2165`  (expect 0)

Confirm each gate, that the EH-9 negative controls + guard fire, and that no
frozen surface changed. Provider-limited-fallback board (warning-only, NOT
strict-P3) — do not represent as strict closure.

Use sections:
## Gates Run (command → result)
## Verification Findings
## Verdict

Under `## Verdict`, the first nonblank line must be exactly one of: `Approve`,
`Request changes`, `Reject`, or `Concur`.
