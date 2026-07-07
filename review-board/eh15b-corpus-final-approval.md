---
phase: D.6
role: final-approval
family: codex
deliverable_id: eh15b-corpus
status: completed
deliverable_manifest_path: ../manifest/eh15b-corpus.yaml
---

# Final-Approval Gate - eh15b-corpus

## Gate table

| # | Prerequisite | Result | Evidence class | Reproduction |
|---|--------------|--------|----------------|--------------|
| 1 | Shell and Python syntax checks pass | PASSED | command-exit-0 | `bash -n scripts/verify-all.sh scripts/verify-eh15b-must-fire-corpus.sh && python3 -m py_compile scripts/_lib/shadow_equivalence.py examples/eh15b-must-fire-corpus/corpus.py examples/eh15b-must-fire-corpus/fixture.py` |
| 2 | EH-15-B corpus verifier passes | PASSED | command-exit-0 | `bash scripts/verify-eh15b-must-fire-corpus.sh` |
| 3 | C4 shadow-equivalence verifier still passes | PASSED | command-exit-0 | `bash scripts/verify-c4-shadow-equivalence.sh` |
| 4 | D.4 regression coverage verified | PASSED | command-exit-0 | `bash scripts/verify-fix-summary-regressions.sh --manifest manifest/eh15b-corpus.yaml` |
| 5 | B.1 dispatch bundle verified | PASSED | command-exit-0 | `bash scripts/verify-family-dispatch.sh --require-complete --intent review-board/eh15b-corpus-B.1-dispatch-intent.yaml --result review-board/eh15b-corpus-B.1-dispatch-result.yaml --manifest manifest/eh15b-corpus.yaml` |
| 6 | D.2 dispatch bundle verified | PASSED | command-exit-0 | `bash scripts/verify-family-dispatch.sh --require-complete --intent review-board/eh15b-corpus-D.2-dispatch-intent.yaml --result review-board/eh15b-corpus-D.2-dispatch-result.yaml --manifest manifest/eh15b-corpus.yaml` |
| 7 | D.5 dispatch bundle verified | PASSED | command-exit-0 | `bash scripts/verify-family-dispatch.sh --require-complete --intent review-board/eh15b-corpus-D.5-dispatch-intent.yaml --result review-board/eh15b-corpus-D.5-dispatch-result.yaml --manifest manifest/eh15b-corpus.yaml` |
| 8 | B.1, D.2, and D.5 canonical verdicts preserve no blockers | PASSED | command-exit-0 | `python3 -c "from pathlib import Path; paths=['review-board/eh15b-corpus-B.1-verdict.md','review-board/eh15b-corpus-D.2-verdict.md','review-board/eh15b-corpus-D.5-verdict.md']; import sys; [sys.exit(1) for p in paths if '## preserved blockers\\n\\nnone' not in Path(p).read_text(encoding='utf-8').lower()]; print('no preserved blockers')"` |
| 9 | Forbidden surfaces untouched | PASSED | command-exit-0 | `test "$(git diff --name-only origin/main..HEAD -- scripts/_lib/strict_p3_core.py manifest/lifecycle-receipt-inventory.schema.yaml manifest/deliverable-manifest.schema.yaml templates/14-fix-summary.md | wc -l | tr -d ' ')" = "0"` |
| 10 | P3 manifest verification passes | PASSED | command-exit-0 | `bash scripts/verify-p3.sh --manifest manifest/eh15b-corpus.yaml` |
| 11 | Full credential-free verification suite passes | PASSED | command-exit-0 | `env -u NEURALWATT_API_KEY -u NEURALWATT_BASE_URL bash scripts/verify-all.sh` |
| 12 | Strict-P3 lifecycle receipts verified | PASSED | command-exit-0 | `bash scripts/verify-lifecycle.sh manifest/eh15b-corpus.yaml --mode strict-p3` |

## Gate outcome

Gate PASSED. EH-15-B is implemented and strict-P3 reviewed. Do not merge or
tag without maintainer authorization.
