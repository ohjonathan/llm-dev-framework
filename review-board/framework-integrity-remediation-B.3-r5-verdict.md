---
id: framework-integrity-remediation-B.3-r5-verdict
deliverable_id: framework-integrity-remediation
phase: B.3
round: r5
role: meta-consolidator
family: codex
families_consulted: [claude-sonnet, codex, gemini]
verdicts_consulted:
  - /private/tmp/johnny-os-framework-amendment/frameworks/llm-dev-v1/review-board/framework-integrity-remediation-B.1-r5-claude-sonnet-peer.md
  - /private/tmp/johnny-os-framework-amendment/frameworks/llm-dev-v1/review-board/framework-integrity-remediation-B.1-r5-codex-alignment.md
  - /private/tmp/johnny-os-framework-amendment/frameworks/llm-dev-v1/review-board/framework-integrity-remediation-B.1-r5-gemini-adversarial.md
preserved_blocker_ids: [SPEC-5, SPEC-6]
evidence_labels_used: [direct-run, static-inspection]
status: completed
verify_family_dispatch_verified_by:
  family:                codex
  session_id:            019dc301-9570-74b2-a112-79c1d6611a36
  at:                    2026-04-25T05:00:18Z
  command_output_sha256: 341f44b7f94f889cd24f3bb5f33ef1537e82601b30017a0a2285341ac68d6ddc
  intent_file_used:      frameworks/llm-dev-v1/review-board/framework-integrity-remediation-dispatch-intent-B.1-r5-snapshot.yaml
  agent_tool_peer_verified:
    artifact_path:       frameworks/llm-dev-v1/review-board/framework-integrity-remediation-B.1-r5-claude-sonnet-peer.md
    artifact_sha256:     97baa5477e38bab3ebdc9a2568578a0ca6c94e8d18598f8e2e27889385af33df
    frontmatter_family:  claude-sonnet
    frontmatter_role:    peer
    frontmatter_status:  completed
---

# Canonical Verdict — framework-integrity-remediation / B.3 r5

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

## Family verdict table

| Family | Role | Verdict | Blocker count |
|--------|------|---------|---------------|
| claude-sonnet | Peer | Needs Fixes | 0 |
| codex | Alignment | Needs Fixes | 2 |
| gemini | Adversarial | Needs Fixes | 6 |

## Preserved blockers (merge-blocking)

### SPEC-5

- **Raised by:** codex / alignment (A-1)
- **Description:** The spec prose lists `templates/19-review-board-product.md` as a read-only external consumed reference, but the architecture diagram omits that component and the external-component count still says there are only two external boxes.
- **Location:** `frameworks/llm-dev-v1/docs/framework-integrity-remediation-spec-v1.0.md:1524`, `frameworks/llm-dev-v1/docs/framework-integrity-remediation-spec-v1.0.md:1603`, `frameworks/llm-dev-v1/docs/framework-integrity-remediation-spec-v1.0.md:1623`
- **Evidence:** direct-run — Codex ran `sed -n '1524,1586p' ... | rg -n "templates/19|review-board-product|Product"` and found no Template 19 entry in the diagram; direct inspection confirms Template 19 appears only in the prose list at lines 1603-1611.
- **Reproduction:** Inspect the architecture diagram block at lines 1524-1586, then inspect the prose alignment list at lines 1588-1612 and external-box count at lines 1623-1626. Template 12 lines 64-74 make diagram/prose mismatches blocking.
- **Required action:** Add Template 19 to the architecture diagram as a visually distinct read-only external dependency, show the verifier's read/validation flow to it, and update the external-box count/prose.

### SPEC-6

- **Raised by:** codex / alignment (A-2)
- **Description:** The lifecycle verifier's Phase B backing check is weaker than P3/P4. It checks `>=3` distinct non-author families and only "at least one provider-distinct family"; it does not require one `peer`, one `alignment`, and one `adversarial` verdict, and it does not require the adversarial provider itself to differ from the author provider.
- **Location:** `frameworks/llm-dev-v1/docs/framework-integrity-remediation-spec-v1.0.md:679`, `frameworks/llm-dev-v1/docs/framework-integrity-remediation-spec-v1.0.md:699`, `frameworks/llm-dev-v1/docs/framework-integrity-remediation-spec-v1.0.md:1047`, `frameworks/llm-dev-v1/docs/framework-integrity-remediation-spec-v1.0.md:1815`
- **Evidence:** direct-run — Codex cited the spec verifier pseudocode and governing doctrine. Direct inspection confirms the spec names family-count/provider-distinct checks without role-set validation, while `framework.md` P3/P4 require Peer/Alignment/Adversarial and P3's v1.2+ adversarial-provider invariant requires the adversarial provider to differ from the author provider.
- **Reproduction:** Construct three existing non-author Phase B verdict files with roles `{peer, peer, alignment}` or with a same-provider adversarial verdict plus a provider-distinct non-adversarial reviewer. Under the current spec text, the verifier can satisfy `>=3` distinct families and "at least one provider-distinct family" without satisfying P3/P4 board structure.
- **Required action:** Specify Phase B role-set validation for `phase_b_family_verdicts`: parse `role:` and require `peer`, `alignment`, and `adversarial` engineering verdicts from distinct non-author families. Require the `adversarial` verdict provider to differ from `author_family` for framework-lifecycle claims, and add regression coverage for missing-role and same-provider-adversarial cases.

## Downgraded blockers (now should-fix)

| Source ID | Raised by | Finding | Downgrade reason |
|-----------|-----------|---------|------------------|
| X-1 | gemini / adversarial | Hollow-artifact body-field bypass: §8 says verdict body fields are checked but §4.9 does not specify canonical verdict body parsing. | Gemini is capped at `static-inspection`; no same-finding direct-run citation from another lens. Keep as should-fix because direct inspection confirms tension between §8 lines 1267-1276 and §4.9 lines 679-733. |
| X-2 | gemini / adversarial | Tier B durability enforcement missing from `--postmortem` mode. | Static-inspection only and not corroborated. Direct inspection also shows §4.7 / §5.5 intentionally defer the promotion-gate mechanics, so this is not blocker-grade in this spec round. |
| X-3 | gemini / adversarial | Forbidden-phrase scanner may miss zero-width-space or markdown-comment splitting. | Static-inspection only and not corroborated by a direct-run lens. Preserve as should-fix coverage/hardening debt. |
| X-4 | gemini / adversarial | Label laundering via unvalidated `family:` strings. | Static-inspection only and not a same finding as SPEC-6. Preserve as should-fix hardening debt; SPEC-6 already blocks on role/provider P3/P4 parity. |
| X-5 | gemini / adversarial | Halted Product verdicts allegedly create a catch-22. | Static-inspection only, not corroborated, and direct inspection shows the spec deliberately narrows FL backing to `status: completed` at lines 488-495. |
| X-6 | gemini / adversarial | Case-sensitivity bypass in `family == author_family`. | Static-inspection only and not corroborated. Keep as should-fix normalization hardening. |

## Should-fix findings

| ID | Source | Finding | Disposition |
|----|--------|---------|-------------|
| P-r5-01 | claude-sonnet / peer | `--archive-log` artifact type remains undefined. | Should-fix; no r5 family preserved it as blocker, but implementation clarity is weak. |
| P-r5-02 | claude-sonnet / peer | No Product Recovery Review fixture covers `§validate-PRR`. | Should-fix test coverage gap. |
| P-r5-03 | claude-sonnet / peer | No `--postmortem` fixture covers provider-distinct attestation and `governing_input` / `docs/drafts/` checks. | Should-fix test coverage gap. |
| P-r5-04 | claude-sonnet / peer | `--allow-warn` / adopter-vs-bundle WARN-vs-FAIL behavior remains ambiguous. | Should-fix implementation ambiguity. |
| S-1 | gemini / adversarial | Product-family overlap should stay separated from engineering-family cardinality math. | Should-fix; already partly addressed in spec lines 778-784, but can be made more explicit if the author revises SPEC-6. |

Downgraded blocker IDs X-1 through X-6 above are also counted as should-fix items.

## Minor findings

| ID | Source | Finding |
|----|--------|---------|
| P-r5-05 | claude-sonnet / peer | README verification-table insertion instruction names `verify-watch-item.sh` and `verify-self-review-caveat.sh` rows that the current README does not contain. |
| P-r5-06 | claude-sonnet / peer | The `>=3 distinct non-author families` failure path has no isolated fixture; the existing author-family-bypass fixture can fail earlier depending on implementation order. |
| M-r5-01 | gemini / adversarial | Redundant wording in the Security surface section. |

## Contradictions

- **Contradiction:** Claude treated Template 19 as acceptable annotation-only prose, while Codex treated the prose-listed Template 19 dependency as a diagram/prose mismatch.
  - **Claude says:** No blocking diagram mismatch; Template 19 is correctly handled as an annotation note.
  - **Codex says:** The diagram omits a prose-listed external consumed reference and says only two external boxes exist.
  - **Resolution:** Codex is correct. Direct inspection shows Template 19 is prose-listed at spec lines 1603-1611 but absent from the diagram block at lines 1524-1586, and the external-count prose at lines 1623-1626 still says there are two external boxes. Template 12 lines 64-74 makes this blocking.

- **Contradiction:** Claude validated SPEC-4 closure as complete; Codex found a remaining P3/P4 lifecycle-verifier gap.
  - **Claude says:** Author-family exclusion is now enforced and SPEC-4 is closed.
  - **Codex says:** Author-family exclusion is closed, but the verifier still does not enforce required Phase B role set or adversarial-provider distinctness.
  - **Resolution:** Both can be partly true; the original SPEC-4 author-family bypass is closed, but Codex's broader P3/P4 gap remains. Direct inspection of §4.9 confirms no `role:` set validation and only an "at least one provider-distinct family" check.

## Agreement analysis

- **Issues raised by >=2 families (high-confidence):** No identical r5 blocker was independently preserved by two direct-run lenses. Claude and Codex both discuss P3 closure, but Codex's SPEC-6 is a distinct residual gap beyond Claude's validated SPEC-4 closure.
- **Issues raised by 1 family with reproduction (evidence-preserved):** SPEC-5 and SPEC-6.
- **Issues raised by 1 family without direct-run corroboration (downgraded):** Gemini X-1 through X-6.

## Metrics

| Counter | Value |
|---------|-------|
| Blockers claimed (all families) | 8 |
| Blockers preserved | 2 |
| Blockers downgraded to should-fix | 6 |
| Should-fix findings (total) | 11 |
| Minor findings (total) | 3 |

| Family | Claimed | Preserved | Downgraded | Evidence cap |
|--------|---------|-----------|------------|--------------|
| claude-sonnet | 0 | 0 | 0 | direct-run |
| codex | 2 | 2 | 0 | direct-run |
| gemini | 6 | 0 | 6 | static-inspection |

## Required actions for author

1. Close SPEC-5 by adding Template 19 to the architecture diagram as a visually distinct read-only external dependency and correcting the external-component count/prose.
2. Close SPEC-6 by adding Phase B role-set validation and adversarial-provider distinctness to the lifecycle verifier contract, then adding regression coverage for missing-role and same-provider-adversarial bypasses.

## Smoke-check re-baseline implications

| Blocker ID | Changes artifact shape? | Smoke-check(s) implicated | Re-baseline action |
|------------|-------------------------|---------------------------|--------------------|
| SPEC-5 | yes | Spec diagram/prose readers only; no manifest smoke regex identified in the r5 inputs. | n/a |
| SPEC-6 | yes | Lifecycle-claim fixture regression block in §4.10 / §6 and future `verify-all.sh` wiring. | Add or adjust fixture expectations for missing-role and same-provider-adversarial cases when the spec is revised. |

## Round history

| Round | Preserved IDs | Notes |
|-------|---------------|-------|
| Prior B.3 (informational) | SPEC-1, SPEC-2, SPEC-3, SPEC-4 | Current spec claims A-r4 closures; r5 family verdicts do not preserve these IDs. |
| B.3 r5 | SPEC-5, SPEC-6 | No overlap with prior preserved set; the preserved-blocker circuit-breaker overlap is not triggered. |

## Notes

- R-10 independent verification passed in this Codex session against the B.1-only snapshot intent. The captured verifier output hash is recorded in frontmatter.
- The Agent-tool Claude peer was spot-checked separately: artifact exists, is non-empty, and declares `phase: B.1`, `role: peer`, `family: claude-sonnet`, `status: completed`.
- Watch-item re-attestation is omitted because no manifest declares `watch_item` for this deliverable.
- Advisory stress-test is omitted because no `advisory_sidecars[]` are declared.
- Product verdict is omitted from the family table because this deliverable is framework-only and not user-facing.
- Prior un-suffixed B.1 / B.3 artifacts were not used as consolidation inputs.

## Decision summary

Needs Fixes. The current r5 spec successfully closes the prior preserved SPEC-1 through SPEC-4 set, but two new direct-run alignment blockers remain: the Template 19 external dependency is inconsistent between diagram and prose, and the lifecycle verifier's Phase B backing validation still falls short of P3/P4 role/provider requirements. Gemini's blockers are capped at static-inspection and lack same-finding direct-run corroboration, so they are downgraded to should-fix rather than preserved.
