---
id: framework-integrity-remediation-B.3-r6-verdict
deliverable_id: framework-integrity-remediation
phase: B.3
round: r6
role: meta-consolidator
family: codex
families_consulted: [claude-sonnet, codex, gemini]
verdicts_consulted:
  - frameworks/llm-dev-v1/review-board/framework-integrity-remediation-B.1-r6-claude-sonnet-peer.md
  - frameworks/llm-dev-v1/review-board/framework-integrity-remediation-B.1-r6-codex-alignment.md
  - frameworks/llm-dev-v1/review-board/framework-integrity-remediation-B.1-r6-gemini-adversarial.md
preserved_blocker_ids: [SPEC-7]
evidence_labels_used: [direct-run, static-inspection]
status: completed
verify_family_dispatch_verified_by:
  family:                codex
  session_id:            019dc51a-d664-7b31-a0ab-9248d08a881c
  at:                    2026-04-25T14:47:52Z
  command_output_sha256: e0e8a2b1b6a694feb9a256ea235fd36d6cd8f6360400db297dfbf1cb341e8b48
  intent_file_used:      frameworks/llm-dev-v1/review-board/framework-integrity-remediation-dispatch-intent-B.1-r6-snapshot.yaml
  agent_tool_peer_verified:
    artifact_path:       frameworks/llm-dev-v1/review-board/framework-integrity-remediation-B.1-r6-claude-sonnet-peer.md
    artifact_sha256:     b89be5e82e421c1468dc2408c4b1f37a1751ce84f0b820a63804bf2880b2e32b
    frontmatter_family:  claude-sonnet
    frontmatter_role:    peer
    frontmatter_status:  completed
---

# Canonical Verdict — framework-integrity-remediation / B.3 r6

## Context header
- **Phase:** B.3 (Spec Consolidation)
- **Date:** 2026-04-25
- **Spec under review:** `frameworks/llm-dev-v1/docs/framework-integrity-remediation-spec-v1.0.md`
- **Reviewers:**
  | Family | Posture | Lens |
  |--------|---------|------|
  | claude-sonnet | parallel | Peer |
  | codex | parallel | Alignment |
  | gemini | parallel | Adversarial |
- **User-facing:** false
- **Overall Status:** Needs Fixes
- **Input inventory:** all three r6 B.1 verdict files are present, non-empty, readable, and have matching `family:` frontmatter. External codex/gemini dispatch verification exited 0 with two PASS lines; Claude Agent-tool peer was separately hash/frontmatter checked.
- **Evidence cap posture:** codex alignment is direct-run capped; gemini adversarial is static-inspection capped by the B.1 r6 snapshot intent. Gemini blockers are auto-downgraded unless corroborated by a same-finding direct-run citation from another lens.

## Family verdict table
| Family | Role | Verdict | Blocker count |
|--------|------|---------|---------------|
| claude-sonnet | Peer | Needs Fixes | 1 |
| codex | Alignment | Approve | 0 |
| gemini | Adversarial | Needs Fixes | 6 claimed, all downgraded |

## Round history
| Round | Preserved blocker IDs |
|-------|------------------------|
| B.3 r5 | SPEC-5, SPEC-6 |
| B.3 r6 | SPEC-7 |

SPEC-5 and SPEC-6 do not carry forward in r6. Both claude-sonnet and codex verified the current A-r6/A-r5-on-disk closures: Template 19 is now represented as a read-only external dependency, and Phase B backing validation now checks the engineering role-set plus adversarial-provider distinctness. The r6 preserved set has no overlap with prior r5 preserved IDs, so the preserved-blocker circuit-breaker stagnation signal does not fire.

## Preserved blockers (merge-blocking)
- **ID:** SPEC-7
- **Raised by:** claude-sonnet / peer (P-1)
- **Description:** The §10.1 architecture diagram and alignment list omit three prose-described Phase C modified files: `README.md`, `manifest/deliverable-manifest.schema.yaml`, and `manifest/example-user-facing-manifest.yaml`. Template 04 says diagram/prose mismatches are blocking.
- **Location:** `frameworks/llm-dev-v1/docs/framework-integrity-remediation-spec-v1.0.md:62`, `:94`, `:98`, `:359`, `:1029`, `:1686`, `:1729`, `:1735`, versus diagram/list at `:1794` and `:1868`; authority at `frameworks/llm-dev-v1/templates/04-review-board-alignment.md:93`.
- **Evidence:** direct-run — `rg -n "README\.md|manifest/deliverable-manifest\.schema\.yaml|manifest/example-user-facing-manifest\.yaml" frameworks/llm-dev-v1/docs/framework-integrity-remediation-spec-v1.0.md` returns the prose/allowlist hits above, while the same regex over `sed -n '1794,1865p'` and `sed -n '1868,1896p'` returns no hits.
- **Reproduction:** Read §2/§4.3/§4.12/§9 to confirm the files are in scope, then grep the §10.1 diagram and component-and-prose alignment list for those three paths; none appears there.
- **Required action:** Add the missing modified files to §10.1 and the alignment list, or explicitly narrow the diagram contract so those prose-described modified files are not architecture components. The fix must preserve bidirectional diagram/prose alignment.

## Downgraded blockers (now should-fix)
| Source ID | Raised by | Downgrade reason | Consolidated disposition |
|-----------|-----------|------------------|--------------------------|
| X-1 | gemini / adversarial | Gemini evidence cap is `static-inspection`; no same-finding direct-run corroboration. | Should-fix: consider rejecting markdown comments and HTML whitespace/entities in hollow-value validation. |
| X-2 | gemini / adversarial | Gemini evidence cap is `static-inspection`; no same-finding direct-run corroboration. | Should-fix: consider entity-unescape coverage before forbidden-phrase scanning if the verifier will operate on raw Markdown. |
| X-3 | gemini / adversarial | Gemini evidence cap is `static-inspection`; no same-finding direct-run corroboration. | Should-fix: consider making provider/family normalization explicit if case variants are in scope. |
| X-4 | gemini / adversarial | Gemini evidence cap is `static-inspection`; also conflicts with the spec's explicit §5.5/§11 deferral of Tier B durability mechanical enforcement. | Should-fix only if the author chooses to reopen the deferred postmortem durability scope. |
| X-5 | gemini / adversarial | No direct-run corroboration and the factual premise is resolved against the finding by direct inspection of Template 19's output schema. | Downgraded and dismissed as a blocker; optional wording clarity only. |
| X-6 | gemini / adversarial | Judgment about release semantics, not a directly reproduced spec defect; no direct-run corroboration. | Downgraded to non-blocking release-line advice. |

## Should-fix findings
| ID | Source | Finding | Evidence / location | Suggested action |
|----|--------|---------|---------------------|------------------|
| SF-1 | claude-sonnet P-2 | The `§validate-PRR` branch has no fixture coverage. | static-inspection; branch at `framework-integrity-remediation-spec-v1.0.md:864`, ten-fixture table at `:952` through `:963`. | Add at least one PRR fixture and wire it into §4.11. |
| SF-2 | claude-sonnet P-3 | The `--postmortem` branch has no fixture coverage. | static-inspection; branch at `framework-integrity-remediation-spec-v1.0.md:870`, fixture table at `:952` through `:963`. | Add a postmortem PASS/FAIL fixture pair or explicitly defer branch regression coverage. |
| SF-3 | claude-sonnet P-4 | WARN-vs-FAIL adopter/bundle behavior is under-specified. | static-inspection; arg parser says `--allow-warn` and default fails hard at `:755` through `:758`, while §7 says default FAIL/WARN differs by bundle/adopter at `:1403` through `:1407`. | State that WARN requires explicit `--allow-warn`, or define a concrete bundle/adopter detection mechanism. |
| SF-4 | gemini M-1 | Canonical role parsing is literal; case variants such as `role: Adversarial` fail as missing-role. | static-inspection; role-set validation uses canonical literal values at `:916` through `:925`. | Clarify that role values are intentionally case-sensitive, or normalize before validation. |
| SF-5 | gemini M-2 | The Template 19 data-flow prose could be clearer about read-only dependency direction. | static-inspection; read-only reference at `:1845` through `:1863`, data-flow prose at `:1898` through `:1907`. | Tighten wording if the author wants to avoid future arrow-direction misreads. |

## Minor findings
| ID | Source | Finding | Disposition |
|----|--------|---------|-------------|
| MIN-1 | claude-sonnet P-5 | OFW mode has only a happy-path fixture. | Minor; add an OFW failure fixture if test budget permits. |
| MIN-2 | claude-sonnet P-6 | §6 says §11 names forbidden-phrase allowlist contexts, but §11 does not enumerate them directly. | Minor wording fix: cite §5.3 or add a §11 note. |
| MIN-3 | claude-sonnet P-7 | Mode router lists three branches but no explicit unknown-`mode_label` else branch. | Minor clarity fix: define unknown mode as exit 64 or exit 1 with a named diagnostic. |

## Contradictions
- **Contradiction:** Template 19 frontmatter shape.
- **Family A says:** gemini X-5 says the spec contradicts Template 19 because Template 19's own file frontmatter has `role: meta-prompt` and Product artifacts may have `lens: product`.
- **Family B says:** codex alignment says Template 19's output artifact contract is `role: product`, `status`, no `lens`, and the spec matches it.
- **Resolution:** codex is correct. Direct inspection shows Template 19 metadata at `templates/19-review-board-product.md:1` through `:13` is the meta-prompt's own frontmatter, while the mandated Product verdict output scaffold at `:118` through `:130` declares `role: product`, `family`, `evidence_labels_used`, and `status`. The spec validates Product verdict artifacts, not the Template 19 meta-prompt file itself, at `framework-integrity-remediation-spec-v1.0.md:838` through `:844`. No halt.

- **Contradiction:** Diagram data-flow direction.
- **Family A says:** gemini M-2 says the diagram simultaneously implies templates feed the verifier and the verifier points to Template 19, creating an arrow-direction contradiction.
- **Family B says:** codex alignment treats the read-only Template 19 validation flow as shown and aligned.
- **Resolution:** direct inspection resolves this as a wording/diagram clarity issue, not a factual contradiction. The diagram explicitly labels a read-only frontmatter-validation dependency at `framework-integrity-remediation-spec-v1.0.md:1845` through `:1849`, and data-flow prose says the verifier reads Template 19 as a consumed reference at `:1902` through `:1907`. No halt.

## Agreement analysis
- Issues raised by >=2 families (high-confidence): no current blocker. SPEC-5 and SPEC-6 closure is positively corroborated by claude-sonnet and codex.
- Issues raised by 1 family with reproduction (evidence-preserved): SPEC-7 / claude-sonnet P-1.
- Issues raised by 1 family without direct-run reproduction (downgraded): gemini X-1 through X-6.
- Non-blocking implementation risks: PRR fixture gap, postmortem fixture gap, WARN-vs-FAIL detection ambiguity, role/provider normalization edge cases.

## Metrics (v1.2+)
| Counter | Value |
|---------|-------|
| Blockers claimed (all families) | 7 |
| Blockers preserved | 1 |
| Blockers downgraded to should-fix | 6 |
| Should-fix findings (total) | 11 (6 downgraded blockers + 5 standalone should-fix rows) |
| Minor findings (total) | 3 |

| Family | Claimed | Preserved | Downgraded | Evidence cap |
|--------|---------|-----------|------------|--------------|
| claude-sonnet | 1 | 1 | 0 | direct-run (Agent-tool peer; not wrapper-capped) |
| codex | 0 | 0 | 0 | direct-run |
| gemini | 6 | 0 | 6 | static-inspection |

## Required actions for author
1. **SPEC-7:** Reconcile §10.1's architecture diagram and component-and-prose alignment list with all prose-described modified Phase C files, especially `README.md`, `manifest/deliverable-manifest.schema.yaml`, and `manifest/example-user-facing-manifest.yaml`.

## Smoke-check re-baseline implications (v1.3+)
| Blocker ID | Changes artifact shape? | Smoke-check(s) implicated | Re-baseline action |
|------------|-------------------------|---------------------------|--------------------|
| SPEC-7 | yes, the spec's architecture diagram/list changes | none provided in the B.3 r6 inputs | No known smoke regex re-baseline is required. If a later manifest smoke/cardinality check counts diagram boxes or named components, update that check with the SPEC-7 fix. |

## Decision summary
Needs Fixes. The current spec closes the prior r5 SPEC-5 and SPEC-6 blockers, and no r6 family carries those IDs forward. One new direct-run, file:line-reproducible blocker remains: the architecture diagram/list is not symmetric with the prose and Phase C allowlists for three modified files. Gemini's blockers are static-inspection capped and lack same-finding direct-run corroboration, so they are downgraded under Template 06 P5 and the r6 evidence-cap rule. No unresolved factual contradiction or missing evidence condition requires a halt.

## Notes
- Product verdict participation is omitted because this deliverable is framework-only and user-facing is false.
- Watch-item re-attestation and advisory stress-test sections are omitted because no `watch_item` or `advisory_sidecars[]` declaration applies to this deliverable.
- The canonical verdict intentionally uses only the three r6 B.1 artifacts named in the dispatch and ignores prior un-suffixed and r5 review-board artifacts.
