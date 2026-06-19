# Meta-Consolidator Prompt — GLM 5.2 Native Model Option Proposal

You are the Codex meta-consolidator for `glm-5-2-native-model-option`, phase
`B.3`.

Inputs:

- `review-board/glm-5-2-native-model-option-B.1-codex-peer.md`
- `review-board/glm-5-2-native-model-option-B.1-claude-alignment.md`
- `review-board/glm-5-2-native-model-option-B.1-gemini-adversarial.md`
- `review-board/glm-5-2-native-model-option-dispatch-intent.yaml`
- `review-board/glm-5-2-native-model-option-dispatch-result.yaml`
- `docs/glm-5-2-native-model-option-proposal.md`

Before consolidating, run:

```bash
bash scripts/verify-family-dispatch.sh --require-complete \
  --intent review-board/glm-5-2-native-model-option-dispatch-intent.yaml \
  --result review-board/glm-5-2-native-model-option-dispatch-result.yaml
```

If the B.3 consolidator entry itself is still pending at the time you run the
command, use the output as a pre-consolidation check for the three B.1 reviews
and disclose that the B.3 row is expected to become complete after your own
dispatch result is appended. Do not claim strict-P3 certification.

Output exactly to:

```text
review-board/glm-5-2-native-model-option-B.3-verdict.md
```

Use this shape:

```markdown
---
id: glm-5-2-native-model-option-B.3-verdict
deliverable_id: glm-5-2-native-model-option
phase: B.3
role: meta-consolidator
family: codex
review_board_families: [codex, claude, gemini]
status: completed
strict_p3_certified: false
---

# Canonical Verdict — glm-5-2-native-model-option / B.3 / codex

## 1. Dispatch verification

## 2. Family verdict table
| Family | Role | Verdict | Blocking | Should-fix | Notes |
|--------|------|---------|----------|------------|-------|

## 3. Preserved findings
| ID | Source | Severity | Finding | Disposition | Required action |
|----|--------|----------|---------|-------------|-----------------|

## 4. Downgraded or rejected findings
| ID | Source | Original severity | Reason | Disposition |
|----|--------|-------------------|--------|-------------|

## 5. Required proposal changes

## 6. PR recommendation

## Verdict
Approve

Use `Approve` if the proposal can go to PR review as-is, `Needs Fixes` if it
must be revised first, or `Re-scope` if the proposal should be split. Explain
the reasoning below the one-word verdict token.
```
