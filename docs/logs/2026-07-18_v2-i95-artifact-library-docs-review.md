---
id: log_20260718_v2-i95-artifact-library-docs-review
type: log
status: complete
event_type: review
source: claude
branch: claude/i95-artifacts
created: 2026-07-18
---

# v2-i95-artifact-library-docs-review

Advisory docs/template review of the V2-I95 Artifact Library slice (PR #237,
issue #236). **NOT strict-P3; recommendation-only; certifies nothing; grants no
merge/release authority.** Maintainer-authorized external transmission;
maintainer-authorized composition **codex + glm**. Gemini/AGY excluded as
infeasible on this host (AGY 1.0.8 < required 1.1.1); no AGY upgrade and no
silent route/trust change. Claude is the implementation author and holds no
review seat. No strict-P3 receipts were produced (no `--append-receipt`).

## Round 1 — target `claude/i95-artifacts@5d471208…`

**codex (peer)** via the mandated `scripts/dispatch-family-review.sh` wrapper,
`--timeout 540`. Provider codex-cli 0.144.5, resolved model `gpt-5.6-sol`, exit 0,
41,654 tokens. The seat recorded `status: failed` ONLY on the F35 verdict-shape
contract (the advisory prompt did not request an F35-shaped artifact), so its
substantive output is preserved as ADVISORY evidence (mirrors the i122-timeout
codex advisory precedent); raw capture
`sha256:d9d6153fa2b3d042118fabef4c99a249240eb81c1253e91ad6a46a55620a4b7f`.

**glm (adversarial)**: attempted in Round 2 on the fixed head (see below).

### Findings (codex, verbatim summary)

Two BLOCKERs, both reproduced by codex running the verifier itself:

1. **BLOCKER** — `scripts/verify-artifact-library.sh` made `evidence_effect` and
   `strict_p3_evidence` optional; deleting both from `pr-description.md` still
   produced `OK` (exit 0), permitting a second (7-key) metadata dialect against
   the documented, shipped nine-key contract.
2. **BLOCKER** — `CORE_MUST_NOT_CLAIM` enforced only four prohibitions; deleting
   the other seven (`evidence creation`, `evidence upgrade`, `strict-P3
   certification`, `D.6 approval`, `merge authority`, `issue closure authority`,
   `tag authority`) from a template still produced `OK`, so materially weakened
   boundary metadata could pass.

Otherwise codex confirmed: the six templates are internally consistent (ids match
stems, nine-key dialect, valid categories, no `artifact_type`, neutral prose,
duplicate YAML keys rejected, mutation battery passes) and the diff does not touch
lifecycle templates `00`–`24`, receipts, verdict/dispatch/D.6/certification
semantics, or release authority.

### Disposition — both FIXED (verifier hardening)

1. `evidence_effect` and `strict_p3_evidence` are now REQUIRED fields (present +
   value-pinned `none`/`false`), closing the second-dialect gap. All ten shipped
   templates already carry them, so the four falsification accelerators and the
   six new templates still pass.
2. A `BOUNDARY_SIX_MUST_NOT_CLAIM` set (the full eleven-token prohibition list) is
   now enforced for the six V2-I95 filenames, while the four already-shipped
   falsification accelerators keep validating under the smaller universal core.

`--selftest` was extended with three mutations proving the new gates fire (dropped
`evidence_effect`; `strict_p3_evidence: true`; a removed boundary-six-only
prohibition `tag authority`). Real library still passes (10 templates); selftest
rejects all mutations; `verify-all` PASSED.

## Round 2 — target `claude/i95-artifacts@7c14e313…` (hardened head)

Both maintainer-authorized families reviewed the hardened head via the wrapper
(advisory route; `--timeout 540`; no strict-P3 receipts).

- **codex (peer)** — model `gpt-5.6-sol`, exit 0. Wrote `docs-review-codex.r2.md`
  (preserved advisory; the F35 verdict shape was not requested, so the seat is
  recorded `status: shape_invalid`). **No in-scope BLOCKER.** Independently
  mutation-tested both R1 fixes (deleting `evidence_effect`/`strict_p3_evidence`
  rejected; all 11 boundary-six token removals rejected; the four falsification
  accelerators still pass under the universal core) and confirmed missing-`python3`
  and missing-PyYAML both hard-fail and `git diff --check` is clean.
- **glm (adversarial)** — self-asserted advisory OpenCode/NeuralWatt route, model
  `glm-5.2`, exit 0. Wrote `docs-review-glm.r2.md` (advisory; `status:
  shape_invalid`; the dispatch also carried an `opencode … timeout` marker, but the
  full review was written). **No in-scope BLOCKER.** Independently reproduced the
  R1-fix rejections (including dropping `evidence creation`, a boundary-six token
  the built-in selftest does not cover) and confirmed the neutrality/scope boundary
  (`git diff --name-only` filtered for `00`–`24`/manifest/receipt/verdict/D.6/
  certification returned empty; the only governed edit is the `verify-all`
  registration).

GLM's config required pre-provider corrections (result-file naming; P14
literal-model; S6a attested-vs-advisory; `advisory_mode: route` +
`self-asserted-router` trust tier) — all exit-64 setup rejections **before any
provider call**, so none consumed a review round; the GLM seat then produced its
review on the corrected advisory route.

### Non-blocking findings (→ follow-ups; no Round 3)

Both families returned **no blocker**, so Round 3 is not justified (the ceiling
rule permits a further round only for a reproduced, in-scope blocker). Three
non-blocking notes:

1. (codex + glm) `verify-artifact-library.sh` requires the nine keys but does not
   reject unknown additional top-level keys (an added `artifact_type` passes).
   Explicitly "not a defect" — the proposal frames the contract as a minimum.
   Recorded as a **follow-up** (close the schema only if the dialect is later made
   closed); not changed here.
2. (glm) The index documented only the four universal `must_not_claim` tokens, not
   the enforced eleven-token boundary-six set. **Fixed** post-review as a
   doc-accuracy addition to `docs/v2/artifact-library.md` (no behavior change).
3. (glm) Scope observation: the additive `#122`/PR #235 source-head note is a
   tracker-doc edit, not a governed gate; the "only governed edit = `verify-all`
   registration" claim holds. GLM: "no change required." Acknowledged.

## Status

Advisory docs/template review **complete after 2 of 3 permitted rounds**: R1 codex
found two verifier blockers (both fixed); R2 codex + glm both clean, both
independently confirming the fixes by mutation. **No blocker outstanding; this is
NOT strict-P3 and NOT certified.** Merge, #236/#122 closure, tagging, and release
remain maintainer actions.
