---
id: example-final-approval-failed
deliverable_id: example
role: final-approval
status: failed
---

# Final-Approval Gate — example (deliberately failed)

Companion fixture for `scripts/verify-lifecycle-claim.sh` regression
testing of the `lifecycle-claim-hollow-artifact.md` fixture. Mirrors
`d6-gate-fixture.md`'s shape but flips row #1 to `FAILED` so
`verify-d6-gate.sh <this-path>` returns non-zero.

## Gate table
| # | Prerequisite | Result | Evidence class | Reproduction |
|---|--------------|--------|----------------|--------------|
| 1 | Full test suite passes. | FAILED | test-pass | `pytest -xvs` |
| 2 | Scope lock intact: forbidden symbols absent from allowed paths. | PASSED | grep-empty | `! grep -rE 'requests\.\|httpx\.\|import asyncio' src/example/` |

## Failure diagnosis

Row #1 deliberately FAILED so the lifecycle-claim hollow-artifact
fixture exercises the `verify-d6-gate.sh` non-zero path.

## Gate outcome

FAILED (1 of 2 rows did not satisfy PASSED).
