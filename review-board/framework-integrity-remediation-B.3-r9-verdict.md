---
id: framework-integrity-remediation-B.3-r9-verdict
deliverable_id: framework-integrity-remediation
phase: B.3
round: r9
role: meta-consolidator
family: codex
families_consulted: [claude-sonnet, codex, gemini]
verdicts_consulted:
  - frameworks/llm-dev-v1/review-board/framework-integrity-remediation-B.1-r9-claude-sonnet-peer.md
  - frameworks/llm-dev-v1/review-board/framework-integrity-remediation-B.1-r9-codex-alignment.md
  - frameworks/llm-dev-v1/review-board/framework-integrity-remediation-B.1-r9-gemini-adversarial.md
preserved_blocker_ids: []
evidence_labels_used: [direct-run, static-inspection]
consolidation_mode: meta-consolidator
status: completed
verify_family_dispatch_verified_by:
  family: codex
  session_id: 019dc618-f50d-76b1-9afa-4541d48b00c6
  at: 2026-04-25T19:24:47Z
  command_output_sha256: a967136f6ccf60ee3254d68bb96066734ea0ee87dcd6706d766912178ba8674d
  intent_file_used: frameworks/llm-dev-v1/review-board/framework-integrity-remediation-dispatch-intent-B.1-r9-snapshot.yaml
  agent_tool_peer_verified:
    artifact_path: frameworks/llm-dev-v1/review-board/framework-integrity-remediation-B.1-r9-claude-sonnet-peer.md
    artifact_sha256: da976d6ee794dc8544d8d92a5c2053710f8d3b64b14be77e740b52a2ca360146
    frontmatter_family: claude-sonnet
    frontmatter_role: peer
    frontmatter_status: completed
---

# Canonical Verdict - framework-integrity-remediation / B.3 / r9

## Context header

- **Phase:** B.3 (Spec Consolidation)
- **Date:** 2026-04-25
- **Spec under review:** frameworks/llm-dev-v1/docs/framework-integrity-remediation-spec-v1.0.md
- **Reviewers:**

| Family | Posture | Lens |
|--------|---------|------|
| claude-sonnet | parallel | Peer |
| codex | parallel | Alignment |
| gemini | parallel | Adversarial |

- **User-facing:** false
- **Overall Status:** Approve

## Family verdict table

| Family | Role | Verdict | Blocker count |
|--------|------|---------|---------------|
| claude-sonnet | Peer | Approve | 0 |
| codex | Alignment | Approve | 0 |
| gemini | Adversarial | Needs Fixes | 1 |

## Pre-consolidation checks

- Input inventory: all three r9 B.1 verdicts exist, are non-empty, and declare the expected `phase`, `role`, `family`, and `status: completed` frontmatter.
- Dispatch verification: `verify-family-dispatch.sh --require-complete` passed for the B.1 r9 snapshot with two PASS rows, covering `codex/alignment` and `gemini/adversarial`. The captured output hash is recorded in frontmatter.
- Agent-tool peer verification: the Claude peer artifact exists, is non-empty, declares `family: claude-sonnet`, `role: peer`, `phase: B.1`, and `status: completed`, and its artifact hash is recorded in frontmatter.
- Quarantine check: none of the three consumed verdicts is under `review-board/_invalidated/`, and none declares `status: invalidated` or `do_not_consolidate: true`.
- Product lens: omitted because this deliverable is framework-only and not user-facing.
- Watch-item re-attestation: omitted because no manifest declares `watch_item` for this deliverable.
- Advisory stress-test: omitted because no `advisory_sidecars[]` are declared.
- Cardinality re-baseline: no deliverable manifest path with `cardinality_assertions` was supplied or found for `framework-integrity-remediation`; there are no assertion rows to re-baseline before this B.3 Approve verdict.

## Preserved blockers (merge-blocking)

None.

## Downgraded blockers (now should-fix)

### SPEC-6-UNHANDLED-ROLE

- **Raised by:** gemini / adversarial
- **Original severity:** blocker
- **Description:** Gemini argued that a cited engineering role set like `{peer, alignment, adversarial, unknown}` would evade `missing-role` and `duplicate-role`, allowing an unapproved fourth verdict to pass role-set validation.
- **Downgrade reason:** static-inspection only; no file:line citation; no direct-run or orchestrator-preflight evidence; no same-finding direct-run corroboration from Claude or Codex. The r9 prompt also explicitly caps uncorroborated Gemini blockers at should-fix.
- **Direct inspection:** the spec places per-file frontmatter validation before role-set validation (`frameworks/llm-dev-v1/docs/framework-integrity-remediation-spec-v1.0.md:797`, `frameworks/llm-dev-v1/docs/framework-integrity-remediation-spec-v1.0.md:2147`) and describes canonical engineering-role handling at `frameworks/llm-dev-v1/docs/framework-integrity-remediation-spec-v1.0.md:990`. That undercuts the unsupported claim that an arbitrary `unknown` role silently passes. The spec could still make invalid or extra role behavior more explicit.
- **Should-fix action:** clarify in section 4.9 that invalid `role:` enum values fail during frontmatter validation, and optionally add an explicit negative self-test for an extra invalid-role verdict if the author wants to close the ambiguity mechanically.

## Should-fix findings

| ID | Raised by | Finding | Location | Disposition |
|----|-----------|---------|----------|-------------|
| P-1 | claude-sonnet / peer | The Product author-family check says it fires "unconditionally on user-facing FL retros"; the wording is technically qualified, but it can be misread as applying outside the `user_facing: true` branch. | `frameworks/llm-dev-v1/docs/framework-integrity-remediation-spec-v1.0.md:900`, `:1767`, `:2366`, `:2618`, `:2665` | Should-fix, not blocking. Replace with "without requiring `--manifest`, conditional on `user_facing: true`." |
| P-2 | claude-sonnet / peer | "Template 19 does not declare one" is ambiguous because Template 19's template frontmatter has `lens: product`; the intended target is Product verdict output frontmatter, not the template's own metadata. | `frameworks/llm-dev-v1/docs/framework-integrity-remediation-spec-v1.0.md:2059`; `frameworks/llm-dev-v1/templates/19-review-board-product.md:7` | Should-fix, not blocking. Reword to "Template 19's verdict output frontmatter does not carry `lens:`." |
| SPEC-6-UNHANDLED-ROLE | gemini / adversarial | Invalid or extra engineering-verdict role behavior is not spelled out as plainly as the role-set diagnostic contract. | `frameworks/llm-dev-v1/docs/framework-integrity-remediation-spec-v1.0.md:797`, `:990`, `:2147` | Downgraded to should-fix per P5 and the Gemini evidence-cap rule. |

## Minor findings

| ID | Raised by | Finding | Location | Disposition |
|----|-----------|---------|----------|-------------|
| P-3 | claude-sonnet / peer | The seventh negative self-test does not explicitly say the injected Product verdict must resolve to an on-disk stub with `role: product`, `status: completed`, and matching `family:` frontmatter. | `frameworks/llm-dev-v1/docs/framework-integrity-remediation-spec-v1.0.md:1375` | Minor. Add a parenthetical if a future prose-cleanup pass runs. |
| P-4 | claude-sonnet / peer | Template 19 line 18 is cited in the Product non-author discussion, but the non-author implication requires following the chain to framework P3 / playbook P3 prose. | `frameworks/llm-dev-v1/docs/framework-integrity-remediation-spec-v1.0.md:907`, `:973`; `frameworks/llm-dev-v1/templates/19-review-board-product.md:18` | Minor. Cite framework P3 directly or add a short parenthetical. |

## Contradictions

None. Claude and Codex both verified SPEC-6 closed. Gemini raised a new adversarial concern about invalid or extra role values; that is not a factual contradiction with the other two verdicts because neither other family claimed that exact shape was tested or impossible.

## Agreement analysis

- Issues raised by at least two families (high-confidence): none.
- Issues raised by one family with reproduction (evidence-preserved): none.
- Issues raised by one family without preservation-grade support (downgraded): `SPEC-6-UNHANDLED-ROLE`.
- Prior closure regression check: no r9 family verdict preserves SPEC-1, SPEC-2, SPEC-3, SPEC-4, SPEC-5, SPEC-6, SPEC-7, SPEC-8, DB-1, or DB-2 as current blockers.

## Round history

| Round | Preserved blocker IDs | Notes |
|-------|------------------------|-------|
| B.3 r8 | [SPEC-6] | Prior regression: `{peer, peer, alignment}` diagnostic mismatch. |
| B.3 r9 | [] | SPEC-6 is verified closed by Claude and Codex; Gemini's new `SPEC-6-UNHANDLED-ROLE` concern is downgraded and is not the same preserved r8 blocker. |

Circuit-breaker result: no overlap with the B.3 r8 preserved set. The r8 SPEC-6 circuit-breaker does not trip at r9, and the third-occurrence SPEC-6 escalation pattern is not triggered because SPEC-6 is not preserved in this verdict.

## Metrics

| Counter | Value |
|---------|-------|
| Blockers claimed (all families) | 1 |
| Blockers preserved | 0 |
| Blockers downgraded to should-fix | 1 |
| Should-fix findings (total) | 3 |
| Minor findings (total) | 2 |

| Family | Claimed | Preserved | Downgraded | Evidence cap |
|--------|---------|-----------|------------|--------------|
| claude-sonnet | 0 | 0 | 0 | not declared for Agent-tool peer |
| codex | 0 | 0 | 0 | direct-run |
| gemini | 1 | 0 | 1 | static-inspection |

## Required actions for author

None. There are no preserved blockers.

## Smoke-check re-baseline implications

| Blocker ID | Changes artifact shape? | Smoke-check(s) implicated | Re-baseline action |
|------------|-------------------------|---------------------------|--------------------|
| n/a | no | n/a | n/a |

No smoke-check re-baseline is required because no blocker is preserved.

## Decision summary

Approve. The r9 board verifies the A-r9 closure of the prior SPEC-6 regression: the `{peer, peer, alignment}` adversarial-absent shape now consistently maps to `missing-role`, while `duplicate-role` is reserved for duplicated roles after all required engineering roles are present. Gemini's only blocker is downgraded under P5 and the explicit Gemini evidence-cap rule, leaving no merge-blocking findings. The remaining should-fix and minor items are prose-clarity improvements that do not block Phase C dispatch.
