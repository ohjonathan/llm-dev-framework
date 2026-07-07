You are the claude adversarial D.2 reviewer for deliverable eh15b-corpus. Author family is codex and is excluded.

CRITICAL OUTPUT RULES:
- Output only the verdict artifact.
- Your first output bytes must be the YAML frontmatter block, starting with ---.
- Do not save, create, or modify files.
- If you run commands, use read-only inspection or tests only.

Review goal: adversarially review the implementation diff against origin/main for EH-15-B. The B.1 board approved the design and preserved no blockers; M1 was addressed before this review by adding owning-verifier registration assertions.

Inspect:
- review-board/eh15b-corpus-B.1-verdict.md.
- review-board/eh15b-corpus-D.4-fix-summary.md.
- git diff against origin/main.
- manifest/eh15b-corpus.yaml.
- examples/eh15b-must-fire-corpus/.
- scripts/verify-eh15b-must-fire-corpus.sh.
- scripts/_lib/shadow_equivalence.py.
- scripts/verify-all.sh.
- docs/v2/review-harness-hardening-proposal.md §8 Q4.
- docs/trackers/engineering-health.md EH-15 row.

Try to run or reason about these checks:
- `bash -n scripts/verify-all.sh scripts/verify-eh15b-must-fire-corpus.sh`
- `python3 -m py_compile scripts/_lib/shadow_equivalence.py examples/eh15b-must-fire-corpus/corpus.py examples/eh15b-must-fire-corpus/fixture.py`
- `bash scripts/verify-eh15b-must-fire-corpus.sh`
- `bash scripts/verify-c4-shadow-equivalence.sh`
- `bash scripts/verify-fix-summary-regressions.sh --manifest manifest/eh15b-corpus.yaml`
- `bash scripts/verify-p3.sh --manifest manifest/eh15b-corpus.yaml`
- `git diff --name-only origin/main..HEAD -- scripts/_lib/strict_p3_core.py manifest/lifecycle-receipt-inventory.schema.yaml manifest/deliverable-manifest.schema.yaml templates/14-fix-summary.md`

Adversarial questions:
- Can a malformed projection `run_id`, compare-run `run_id`, or recovery-state key/value still leak bare `TypeError` before a fail-closed error or blocker?
- Did the implementation validate every public callable that reaches hash/sort/set/dict construction at its own entry?
- Did it change C4 comparison semantics, selected-field equality, JCS canonicalization, or S5 contract behavior?
- Is the corpus verifier genuinely must-fire for the added fail-closed guards?
- Is the corpus scope rule encoded as guard-class touched and not deliverable-class?
- Is the D.4 regression summary accepted by the EH-15-A regression-row verifier?
- Can D.6 cite the EH-15-B verifier as a suite-exercised runnable fixture?
- Did the implementation touch forbidden surfaces or overclaim EH-15-C?

Output exactly this shape:
---
phase: D.2
role: adversarial
family: claude
deliverable_id: eh15b-corpus
status: completed
evidence_labels_used: []
---

# Adversarial Review - eh15b-corpus / D.2 / claude

## Attack surfaces

| Attack surface | In scope? | Evidence attempted | Result |
| --- | --- | --- | --- |

## Findings

### Blocking

| ID | Description | Evidence | Reproduction | Suggested action |
|----|-------------|----------|--------------|------------------|

### Should-fix

### Minor

## Verdict

Approve

The first nonblank line under Verdict must be exactly Approve, Request changes, Reject, or Concur.
