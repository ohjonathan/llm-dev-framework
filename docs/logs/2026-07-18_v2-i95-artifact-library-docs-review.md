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

## Round 2 — target = the fixed head

Re-dispatch codex + glm on the hardened head to confirm resolution and obtain the
GLM seat. Outcome recorded on completion. Rounds 1–3 only; Round 4 forbidden. This
review certifies nothing; merge, #236/#122 closure, tagging, and release remain
maintainer actions.
