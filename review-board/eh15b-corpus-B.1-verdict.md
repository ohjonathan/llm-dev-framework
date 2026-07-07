---
phase: B.1
role: consolidator
family: codex
deliverable_id: eh15b-corpus
status: completed
consolidation_mode: fast-path
---

# B.1 Canonical Verdict - eh15b-corpus

Design review of EH-15-B Tier B: guard-class scoped shared must-fire
negative-controls corpus plus folded-in additive C4 shadow-equivalence
fail-closed input validation. Author family `codex` excluded; reviewers were
claude adversarial, gemini via AGY alignment, and attested GLM via
OpenCode/Neuralwatt peer.

## Board outcome

| Phase | claude | gemini | glm |
|---|---|---|---|
| B.1 | Approve | Approve | Approve |

All three families approved the design. Gemini was routed through AGY. GLM
was routed through OpenCode with Neuralwatt attestation metadata and appended
a strict-P3-eligible attested-third-party receipt with
`route_attestation_profile_id: neuralwatt-opencode-glm-5-2-v1`.

## Preserved blockers

None.

## Should-fix / minor disposition

- **M1:** Addressed before D.2. The corpus metadata now records each
  control's owning verifier and the EH-15-B fixture asserts those verifiers are
  registered in `scripts/verify-all.sh`, avoiding path/needle-only evidence for
  referenced controls.
- **M2:** No action. Unknown string recovery classes retain blocker behavior,
  and non-string recovery classes return a `passed=False` blocker; enum
  membership is intentionally not enforced in `_validate_recovery_states`.

## Verdict

Approve
