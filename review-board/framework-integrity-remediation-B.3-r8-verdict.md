---
id: framework-integrity-remediation-B.3-r8-verdict
deliverable_id: framework-integrity-remediation
phase: B.3
round: r8
role: meta-consolidator
family: codex
families_consulted: [claude-sonnet, codex, gemini]
verdicts_consulted:
  - /private/tmp/johnny-os-framework-amendment/frameworks/llm-dev-v1/review-board/framework-integrity-remediation-B.1-r8-claude-sonnet-peer.md
  - /private/tmp/johnny-os-framework-amendment/frameworks/llm-dev-v1/review-board/framework-integrity-remediation-B.1-r8-codex-alignment.md
  - /private/tmp/johnny-os-framework-amendment/frameworks/llm-dev-v1/review-board/framework-integrity-remediation-B.1-r8-gemini-adversarial.md
preserved_blocker_ids: [SPEC-6]
evidence_labels_used: [direct-run, static-inspection]
evidence_cap: direct-run
status: completed
verify_family_dispatch_verified_by:
  family: codex
  session_id: codex-meta-consolidator-r8-20260425T180335Z
  at: 2026-04-25T18:03:35Z
  command_output_sha256: 8274e31f63bf02e18fa79ed80efa5c2e2636a1f04206a32ba4dda5a49918e2ee
  intent_file_used: frameworks/llm-dev-v1/review-board/framework-integrity-remediation-dispatch-intent-B.1-r8-snapshot.yaml
  agent_tool_peer_verified:
    artifact_path: frameworks/llm-dev-v1/review-board/framework-integrity-remediation-B.1-r8-claude-sonnet-peer.md
    artifact_sha256: 12df04d7fe4d7c44b74d2c77067d885a4b13140a77f4c28093ab7ef1461e0fe8
    frontmatter_family: claude-sonnet
    frontmatter_role: peer
    frontmatter_status: completed
---

# Canonical Verdict - framework-integrity-remediation / B.3 r8

## Context header
- **Phase:** B.3 (Spec Consolidation)
- **Date:** 2026-04-25
- **Spec under review:** `frameworks/llm-dev-v1/docs/framework-integrity-remediation-spec-v1.0.md`
- **User-facing:** false
- **Overall Status:** Needs Fixes
- **Reviewers:**

| Family | Posture | Lens |
|--------|---------|------|
| claude-sonnet | parallel | Peer |
| codex | parallel | Alignment |
| gemini | parallel | Adversarial |

No Product verdict participates because this deliverable is framework-only and not user-facing. No `watch_item` or `advisory_sidecars[]` section is present in the declared inputs, so both Template 06 optional sections are omitted.

## Family verdict table
| Family | Role | Verdict | Blocker count |
|--------|------|---------|---------------|
| claude-sonnet | Peer | Needs Fixes | 0 |
| codex | Alignment | Needs Fixes | 1 |
| gemini | Adversarial | Needs Fixes | 4 claimed, 0 preserved |

## Round history
| Round | Preserved IDs | Consolidator note |
|-------|---------------|-------------------|
| B.3 r7 | [SPEC-8] | Product verdicts could be authored by the deliverable author family. |
| B.3 r8 | [SPEC-6] | SPEC-8 is verified closed; SPEC-6 re-emerged as a regression in the current text. |

Circuit-breaker check: the r8 preserved set does not overlap r7 on `SPEC-8`, so the SPEC-8 stagnation circuit breaker does not trip. The re-emergence of `SPEC-6` is nevertheless a regression of prior closure work and is flagged explicitly below.

## Preserved blockers (merge-blocking)
- **ID:** SPEC-6
- **Raised by:** codex / alignment as A-1
- **Description:** The SPEC-6 role-set diagnostic contract is internally inconsistent. Section 4.9 says the `{peer, peer, alignment}` shape emits `duplicate-role`, while the fixture table, test strategy, and adversarial attack surface say the same missing-adversarial shape emits `missing-role`.
- **Location:** `frameworks/llm-dev-v1/docs/framework-integrity-remediation-spec-v1.0.md:813`, `frameworks/llm-dev-v1/docs/framework-integrity-remediation-spec-v1.0.md:1018`, `frameworks/llm-dev-v1/docs/framework-integrity-remediation-spec-v1.0.md:1278`, `frameworks/llm-dev-v1/docs/framework-integrity-remediation-spec-v1.0.md:1420`
- **Evidence:** direct-run - inspected the current spec with `nl -ba` at lines 805-829, 1008-1022, 1268-1285, and 1418-1430.
- **Reproduction:** Compare §4.9 role-set pseudocode against the fixture/test descriptions for a retro whose Phase B verdict roles are `{peer, peer, alignment}`. A Phase C implementation cannot both emit `duplicate-role` and `missing-role` for that same input shape.
- **Required action:** Normalize the diagnostic contract. Recommended: any role-set missing `peer`, `alignment`, or `adversarial` emits `missing-role`; `duplicate-role` is reserved for extra duplicate role entries when all required roles are already present, such as `{peer, peer, alignment, adversarial}`.

## Downgraded blockers (now should-fix)
- **G-X1:** Missing `family:` frontmatter on Product verdicts may bypass `author-family-in-product-review`.
  - **Downgrade reason:** Gemini evidence is static-inspection only and no same-finding direct-run lens corroborated it. Direct inspection shows §4.9 validates Product verdict path/role/status before parsing `family:` (`spec:858-879`), but the presence requirement for `family:` is not explicit. Treat as should-fix, not blocker.
- **G-X2:** Case-sensitive family/provider comparison may bypass author-family or adversarial-provider checks.
  - **Downgrade reason:** Gemini evidence is static-inspection only and no same-finding direct-run lens corroborated it. The spec describes equality checks and provider-segment comparison (`spec:797-829`, `spec:873-879`) without normalization language; this is a plausible hardening item but does not meet the blocker evidence bar.
- **G-X3:** Template 19 is drawn as an external dependency despite being physically inside the framework bundle.
  - **Downgrade reason:** Gemini evidence is static-inspection only and the finding is a judgment conflict, not a proven factual defect. Direct inspection shows the spec intentionally models Template 19 as a read-only consumed reference (`spec:2035-2048`, `spec:2084-2091`, `spec:2427`). No blocker preserved.
- **G-X4:** The mode router lists three mode labels without an explicit default/fallback failure branch.
  - **Downgrade reason:** Gemini evidence is static-inspection only and no same-finding direct-run lens corroborated it. Direct inspection confirms the diagram lists only the three named branches (`spec:779-785`); add an explicit unknown-mode failure as should-fix hardening.

## Should-fix findings
Original should-fix findings not already listed as downgraded blockers:

- **P-1 (claude-sonnet):** Clarify that `author-family-in-product-review` fires without requiring `--manifest` on user-facing FL retros; avoid implying it runs when `user_facing: false`.
- **P-2 (claude-sonnet):** Replace "Template 19 does not declare one" with wording that specifically refers to Template 19's output verdict frontmatter lacking a `lens:` field.
- **S-1 (gemini):** Consider making the Product-author bypass regression coverage a dedicated fixture, or at minimum clarify the temporary stub requirements in §6.
- **S-2 (gemini):** Consider hardening hollow-value rejection against comments, entities, and zero-width characters.

## Minor findings
- **P-3 (claude-sonnet):** The seventh negative self-test should state that the injected Product verdict path must resolve to a stub with `role: product`, `status: completed`, and `family: <author_family>` frontmatter.
- **P-4 (claude-sonnet):** The Template 19 citation chain for "non-author engineering reviewer families" should cite `framework.md` P3 directly or add a clarifying parenthetical.
- **M-1 (gemini):** The postmortem branch's Tier B transcript-evidence durability check is under-specified.

## Contradictions
- **Contradiction:** SPEC-6 regression status.
  - **Claude-sonnet says:** SPEC-6 is intact because diagnostic strings are present.
  - **Codex says:** SPEC-6 regressed because §4.9 and the fixture/test surfaces assign different diagnostics to `{peer, peer, alignment}`.
  - **Resolution:** Codex is correct by direct inspection. Claude's check verified string presence but not cross-surface diagnostic consistency. Preserve `SPEC-6`.

- **Contradiction:** Template 19 external-box placement.
  - **Gemini says:** Externalizing Template 19 is an A-r6/A-r7 architecture regression.
  - **Claude-sonnet and Codex say:** The Template 19 external read-only dependency treatment is preserved and intentional.
  - **Resolution:** Direct inspection supports the Claude/Codex reading. The spec explicitly classifies Template 19 as an external read-only consumed reference; Gemini's X-3 is not preserved.

No unresolved factual contradiction remains.

## Agreement analysis
- **Issues raised by >=2 families (high-confidence):** SPEC-8 closure is verified closed by all three families. Product-author regression coverage clarity appears in both Claude P-3 and Gemini S-1 as a should-fix-level concern.
- **Issues raised by 1 family with reproduction (evidence-preserved):** Codex A-1 / `SPEC-6`.
- **Issues raised by 1 family without blocker-grade evidence (downgraded):** Gemini X-1, X-2, X-3, and X-4 under the static-inspection evidence cap rule.

## Metrics (v1.2+)
| Counter | Value |
|---------|-------|
| Blockers claimed (all families) | 5 |
| Blockers preserved | 1 |
| Blockers downgraded to should-fix | 4 |
| Should-fix findings (total) | 8 |
| Minor findings (total) | 3 |

| Family | Claimed | Preserved | Downgraded | Evidence cap |
|--------|---------|-----------|------------|--------------|
| claude-sonnet | 0 | 0 | 0 | direct-run |
| codex | 1 | 1 | 0 | direct-run |
| gemini | 4 | 0 | 4 | static-inspection / r8 Gemini downgrade rule |

## Required actions for author
1. **Close SPEC-6:** Normalize the role-set diagnostic contract so the same missing-adversarial input shape cannot require both `duplicate-role` and `missing-role`. Update §4.9 or the fixture/test descriptions so §4.9, §4.10, §6, §8, and §11 agree.

## Smoke-check re-baseline implications (v1.3+)
| Blocker ID | Changes artifact shape? | Smoke-check(s) implicated | Re-baseline action |
|------------|-------------------------|---------------------------|--------------------|
| SPEC-6 | yes | None declared in the r8 consolidation prompt | If the author changes diagnostic strings or fixture expectations, re-check any future smoke regexes that consume `missing-role` or `duplicate-role`; no manifest smoke check was supplied for this B.3 consolidation. |

## Decision summary
Needs Fixes. A-r8 closes the prior `SPEC-8` blocker, and the r7 `SPEC-8` circuit breaker does not carry forward. However, Codex Alignment raised a blocker-grade direct-run finding that `SPEC-6` has regressed in the current spec text: the same `{peer, peer, alignment}` role set is assigned conflicting diagnostics across implementation and test surfaces. Gemini's four blockers are downgraded under the r8 evidence-cap rule because they are static-inspection-only and lack same-finding direct-run corroboration from another lens.
