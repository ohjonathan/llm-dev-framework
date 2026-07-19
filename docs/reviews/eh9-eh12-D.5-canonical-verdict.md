---
id: eh9-eh12-D.5-canonical-verdict
deliverable_id: eh9-eh12
phase: D.5
role: meta-consolidator
consolidation_mode: fast-path
status: superseded
---

# D.5 Canonical Verdict (fast-path) — eh9-eh12

> **STATUS SUPERSEDED — board outcome is provider-limited INCOMPLETE.** The
> reviewer verdicts recorded below are real, but `verify-lifecycle.sh --mode
> provider-limited-fallback` does NOT pass (exit 1, 11 issues), so D.5 verification
> is NOT complete and this canonical does NOT close the phase or certify anything.
> Authoritative outcome: [`review-board/eh9-eh12/lifecycle-review-held.md`](../../review-board/eh9-eh12/lifecycle-review-held.md).
> "verification complete / D.5 REACHED" below is retracted.

## Consolidated verdict

**Reviewers positive; lifecycle evidence INCOMPLETE** — provider-limited-fallback
board, warning-only, NOT strict-P3 and NOT certified.

All three D.5 seats returned positive verdicts, but the underlying receipts fail
the canonical verifier (missing Gemini fallback coverage + mixed-provider dispatch
bundles), so this is NOT completed verification. See held.md.

## Verdict set consumed (reviewed target `05770d3`)

| seat | family | role | round | verdict | countable evidence? | evidence |
|---|---|---|---|---|---|---|
| verifier | codex | verifier | 1 | **Approve** | yes — direct-run | `review-board/eh9-eh12/D.5-codex-verifier.md` |
| verifier | glm (neuralwatt/glm-5.2, attested-third-party) | verifier | 1 | **Approve** | yes — direct-run (all 7 gates green at HEAD) | `review-board/eh9-eh12/D.5-glm-verifier.md` |
| verifier (Gemini seat) | claude-sonnet | verifier | 1 | **Concur** | NO — author-family ADVISORY, warning-only, covering the harness-blocked Gemini verifier seat | `review-board/eh9-eh12/D.5-claude-verifier.md` |

D.5 floor: ≥3 verifier families with ≥1 carrying countable evidence. Here **2
counted non-author verifiers (codex + glm) both carry countable direct-run
evidence**; the third seat is advisory-only (Gemini harness-blocked). The strict
≥3-non-author floor is not met — this is a warning-only provider-limited-fallback
verification, never strict-P3 closure.

## Verification result

Both counted verifiers independently ran the eh9-eh12 acceptance gates by direct
run at HEAD and found them green: EH-9 fixture (positive accept + both non-vacuous
negative controls + the `LLM_DEV_TEST_FIXTURE=1` guard all fire), EH-12 runner
regression (order/labels/exit-semantics preserved), `verify-schema`, `verify-p3`,
changed-path scope, and the frozen dispatch/verifier/schema/trust surfaces
byte-unchanged vs base `d0119453`. No blocker or change-request from any lens.

## Fast-path rationale

1. **Manifest version:** `2.1.0` (≥1.2.0); `consolidation_mode: fast-path`.
2. **Verdict set:** the three D.5 artifacts above (codex Approve, glm Approve,
   claude-sonnet Concur advisory).
3. **No cross-lens conflict:** all positive → no external meta-consolidator
   dispatch required.
4. **Dispatch verification:** receipts in
   `review-board/eh9-eh12/lifecycle-receipts.yaml` + `D.5-dispatch-result.yaml`
   (codex + glm non-author, countable; claude-sonnet author-family advisory, not
   counted).
5. **Authoring orchestrator:** claude, fast-path at reviewed target `05770d3`.
   Advisory consolidation of a warning-only fallback board; certifies nothing;
   grants no merge/release authority.

## Disposition — reviews positive, lifecycle evidence INCOMPLETE (SUPERSEDED)

Every D.5 seat returned a positive verdict, but the board did **not** reach a
completed verification: `verify-lifecycle.sh --mode provider-limited-fallback`
exits 1 with 11 issues (3× `fallback-receipt-missing` for the Gemini seats — the
claude receipts are strict, not covering fallback; 3× `p14-model-pin-mixed-bundle`
+ 3× `dispatch-verify-failed`; 2× benign `route-redaction`). Fixing the missing
Gemini coverage would require a forbidden Round 4 or receipt flag-flipping, so the
outcome is **provider-limited INCOMPLETE, certification HELD**. **D.6 / final
approval / certification is NOT performed** (out of scope, and the author family
cannot self-certify). Gemini seats stay queued for re-adjudication when AGY ≥1.1.1
(`re_adjudication_queue[].id: ra-gemini-eh9-eh12`). No strict-P3 claim; the PR
remains draft and NOT ready; any merge is a maintainer override with certification
held. Authoritative record: `review-board/eh9-eh12/lifecycle-review-held.md`.
