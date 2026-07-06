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

D.5 verifier lens (family `glm`; author family `codex` excluded from verifier
seats per `manifest/eh14-advslot.yaml § model_assignments[D.5]` = claude/gemini/glm
verifier, no codex seat). Evidence mode is `direct-run`: every check below was
executed in this worktree by the attested OpenCode/Neuralwatt GLM-5.2 route.
Static inspection of the consumed D.2 verdict and D.4 fix summary supported the
two scope confirmations.

## Scope confirmations

1. **D.2 canonical verdict has no preserved blockers.** `review-board/eh14-advslot-D.2-verdict.md`
   declares `## Preserved blockers (merge-blocking)` = `None.` and
   `## Downgraded blockers` = `None.` The manifest `G-blocker-closure` gate
   (which fails on canonical bullet rows, `- ID:` rows, and table-shaped
   preserved-blocker rows) was run directly over the verdict and matched zero
   blocker rows (exit-nonzero = pass corroboration). No merge-blocking item is
   preserved through consolidation.
2. **D.4 fix summary addresses the D.2 should-fix guard hardenings and declares
   mutable-tree certification hygiene honestly.** The D.4 should-fix table maps
   `B1-SF-G-blocker-closure` and `D2-SF-G-verdict-presence` to
   `addressed` (table-row + exact-roster counting), `D2-SF-mutable-tree` to
   `deferred-to-release-hygiene`, and `D2-SF-no-machine-classifier` to
   `accepted-by-spec`. The D.4 `Commits` row is `pending-final-commit-or-maintainer-stage`
   and explicitly states no merge/tag/release-completion. `git status` confirms
   the EH-14 slice is still uncommitted/untracked on branch `v2/eh14-advslot`
   (EH-15-A merge at HEAD; no EH-14 commit, no tag), so the board-pending /
   mutable-tree disclosure is honest and not overclaiming a stable release
   action.

## Checks

| Check | Result | Evidence |
|-------|--------|----------|
| `git diff --check` | PASS | exit 0; no whitespace/conflict markers in the working tree |
| `python3 examples/eh14-adversarial-slot-asymmetry-fixture.py` | PASS | exit 0; full run, all sub-assertions PASS incl. `G-verdict-presence` (3: exact roster, ignores non-roster md, counts exactly three), `G-blocker-closure` (4: missing-verdict fail, missing-heading fail, table-shaped row, empty-section accept), zero-residual blind review `--max-residual-bytes 0`, and asymmetric substantive-preflight strip (Template 05 omits canonical substantive source; Template 03/04 fixture intake retains it) |
| `bash scripts/verify-frontmatter.sh` | PASS | exit 0; "verify-frontmatter: OK (frontmatter ⇔ body for all templates)" |
| `bash scripts/verify-portability.sh` | PASS | exit 0; "verify-portability: OK (no host-project strings in normative files)" |
| `bash scripts/verify-p3.sh --manifest manifest/eh14-advslot.yaml` | PASS | exit 0; "verify-p3: OK — all manifests satisfy strict P3"; B.1/D.2/D.5 map to three non-author families |
| `bash scripts/verify-family-dispatch.sh --require-complete --manifest manifest/eh14-advslot.yaml --intent review-board/eh14-advslot-B.1-dispatch-intent.yaml --result review-board/eh14-advslot-B.1-dispatch-result.yaml` | PASS | exit 0; 3 dispatches verified (claude/adversarial, gemini/alignment, glm/peer); 3 completed, 0 pending |
| `bash scripts/verify-family-dispatch.sh --require-complete --manifest manifest/eh14-advslot.yaml --intent review-board/eh14-advslot-D.2-dispatch-intent.yaml --result review-board/eh14-advslot-D.2-dispatch-result.yaml` | PASS | exit 0; 3 dispatches verified (claude/adversarial, gemini/alignment, glm/peer); 3 completed, 0 pending |
| `bash scripts/verify-blind-review.sh --intent review-board/eh14-advslot-B.1-dispatch-intent.yaml --result review-board/eh14-advslot-B.1-dispatch-result.yaml --base-dir . --max-residual-bytes 0` | PASS | exit 0; claude adversarial prompt covered by declared `prompt_inputs` (task_instruction + operational_preflight + diff + spec) with zero non-whitespace undeclared residue; gemini/glm opt-in blind-review skipped (declare no `prompt_inputs`) per opt-in policy |
| `bash scripts/verify-blind-review.sh --intent review-board/eh14-advslot-D.2-dispatch-intent.yaml --result review-board/eh14-advslot-D.2-dispatch-result.yaml --base-dir . --max-residual-bytes 0` | PASS | exit 0; claude adversarial prompt covered by declared `prompt_inputs` with zero non-whitespace undeclared residue; gemini/glm opt-in blind-review skipped per opt-in policy |

Additional corroboration (direct-run): the manifest `G-blocker-closure` gate
command run over `review-board/eh14-advslot-D.2-verdict.md` matched zero blocker
rows (exit-nonzero = pass); and `git status --porcelain` shows the EH-14 slice
(template/fixture/scripts/manifest/tracker/board artifacts) uncommitted and
untracked with no tag pointing at HEAD, consistent with the D.4
mutable-tree/release-hygiene deferral. `verify-lifecycle.sh` and
`verify-d6-gate.sh` are deliberately not required here: D.5 dispatch receipts
and final approval do not exist before this verifier artifact is dispatched.

## Findings

### Blocking

| ID | Description | Evidence | Required action |
|----|-------------|----------|-----------------|
| — | No blocking findings. All nine required checks pass exit 0; D.2 records no preserved/downgraded blockers; D.4 addresses both guard hardenings and defers mutable-tree hygiene honestly; no merge/tag/release-completion is claimed. | direct-run checks + D.2 verdict + D.4 fix summary | None. |

### Should-fix

None. The two D.2 guard hardenings (`G-blocker-closure` table-row coverage,
`G-verdict-presence` exact-roster counting) are exercised green by the EH-14
fixture and addressed in D.4; `D2-SF-mutable-tree` is an honest release-hygiene
defer (not an implementation defect) to be closed at maintainer commit/stage;
`D2-SF-no-machine-classifier` is accepted-by-spec (EH-14 encodes asymmetry in
Template 05 rendered bytes and declared `prompt_inputs[]`, not wrapper behavior).

## Verdict

Approve
