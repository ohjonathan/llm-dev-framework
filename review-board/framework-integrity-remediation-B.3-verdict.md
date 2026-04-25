---
id: framework-integrity-remediation-B.3-verdict
deliverable_id: framework-integrity-remediation
phase: B.3
role: meta-consolidator
family: codex
families_consulted: [claude-sonnet, codex, gemini]
verdicts_consulted:
  - frameworks/llm-dev-v1/review-board/framework-integrity-remediation-B.1-claude-sonnet-peer.md
  - frameworks/llm-dev-v1/review-board/framework-integrity-remediation-B.1-codex-alignment.md
  - frameworks/llm-dev-v1/review-board/framework-integrity-remediation-B.1-gemini-adversarial.md
preserved_blocker_ids: ["SPEC-1", "SPEC-2", "SPEC-3", "SPEC-4"]
consolidation_mode: meta-consolidated
verify_family_dispatch_verified_by:
  family:                codex
  session_id:            019dc28a-06e0-7d93-a7a4-1fad36fdeb83
  at:                    2026-04-25T02:49:44Z
  command_output_sha256: c1bc8b2e2e456b25efd36450273b28271f884d75fbc1f1bb59f5fd107bcc0ae0
  intent_file_used:      frameworks/llm-dev-v1/review-board/framework-integrity-remediation-dispatch-intent-B.1-snapshot.yaml
  agent_tool_peer_verified:
    artifact_path:       frameworks/llm-dev-v1/review-board/framework-integrity-remediation-B.1-claude-sonnet-peer.md
    artifact_sha256:     8fb53a339547773b8df0858fd0e9ca86651f572c6a4322c551bc08e19a8d6742
    frontmatter_family:  claude-sonnet
    frontmatter_role:    peer
    frontmatter_status:  completed
status: completed
---

# Canonical Verdict - framework-integrity-remediation / B.3

## Context header

- **Phase:** B.3 (B.1 = Spec Review | B.3 = Spec Consolidation | D.2 = Code Review | D.3 = Code Consolidation)
- **Date:** 2026-04-25
- **Spec / PR under review:** `frameworks/llm-dev-v1/docs/framework-integrity-remediation-spec-v1.0.md`
- **Input inventory:** all three B.1 family verdicts are present, non-empty, readable, and have matching `family:` frontmatter. No reviewed verdict is invalidated or marked `do_not_consolidate`.
- **Dispatch verification:** R-10 external-family verification passed against `framework-integrity-remediation-dispatch-intent-B.1-snapshot.yaml`; two external dispatches passed (`codex/alignment`, `gemini/adversarial`). The Agent-tool Claude peer artifact was spot-checked separately.
- **Reviewers:**

  | Family | Posture | Lens |
  |--------|---------|------|
  | claude-sonnet | parallel | Peer |
  | codex | parallel | Alignment |
  | gemini | parallel | Adversarial |

- **User-facing:** false
- **Overall Status:** Needs Fixes

## Family verdict table

| Family | Role | Verdict | Blocker count | Evidence notes |
|--------|------|---------|---------------|----------------|
| claude-sonnet | Peer | Needs Fixes | 0 | Raised three should-fix issues and two minor issues with direct-run/static-inspection evidence; no blocker-grade claim. |
| codex | Alignment | Needs Fixes | 4 | Four blocker claims carry direct-run/static-inspection evidence and are preserved. |
| gemini | Adversarial | Needs Fixes | 3 | Evidence cap is `static-inspection`; X-3 is preserved only because codex A-4 supplies same-finding direct-run evidence. X-1 and X-2 downgrade. |

## Preserved blockers (merge-blocking)

- **ID:** SPEC-1
- **Raised by:** codex / alignment A-1; corroborated by claude-sonnet / peer P-03
- **Description:** The spec declares a `v1.4.1` release while saying the manifest schema enum does not change, contrary to framework release discipline.
- **Location:** `frameworks/llm-dev-v1/docs/framework-integrity-remediation-spec-v1.0.md:9`, `:37`, `:781`, `:1174`; authority at `frameworks/llm-dev-v1/framework.md:823`; current schema enum at `frameworks/llm-dev-v1/manifest/deliverable-manifest.schema.yaml:187`
- **Evidence:** direct-run/static-inspection - codex A-1; meta-consolidator direct inspection confirmed the spec excludes enum widening while framework.md requires every bundle-version bump to add the new version string.
- **Reproduction:** Release the bundle as `v1.4.1` with a CHANGELOG release row while the schema enum remains capped at `"1.4.0"`; `verify-version-bump.sh` will reject the bundle per `framework.md:835`.
- **Required action:** Add explicit Phase C instructions to widen `manifest_version` with `"1.4.1"`, update the compatibility note that currently says enum membership is unaffected, and cover the release-stamp expectation in tests or verification notes.

- **ID:** SPEC-2
- **Raised by:** codex / alignment A-2
- **Description:** The Product-verdict verifier contract requires `role: review-board-product` and `lens: product`, but Template 19 actually emits `role: product` and no `lens` frontmatter.
- **Location:** spec at `frameworks/llm-dev-v1/docs/framework-integrity-remediation-spec-v1.0.md:448`, `:642`, `:724`, `:1299`, `:1525`; authority at `frameworks/llm-dev-v1/templates/19-review-board-product.md:118`
- **Evidence:** direct-run/static-inspection - codex A-2; meta-consolidator direct inspection confirmed the Template 19 frontmatter scaffold.
- **Reproduction:** Validate a Product verdict generated from Template 19. The valid artifact has `role: product` and no `lens`, so the verifier described by the spec rejects the framework's own Product artifact shape.
- **Required action:** Change the verifier contract, fixtures, diagrams, and helper-divergence row to accept Template 19's real shape, or explicitly add a Template 19 contract change to this spec's scope with governing authority.

- **ID:** SPEC-3
- **Raised by:** codex / alignment A-3
- **Description:** The §11 contract enumeration uses non-approved anchor types, so it does not satisfy Template 12 / Template 04.
- **Location:** spec table at `frameworks/llm-dev-v1/docs/framework-integrity-remediation-spec-v1.0.md:1418`; examples at `:1422`, `:1437`, `:1479`, `:1480`, `:1488`; authority at `frameworks/llm-dev-v1/templates/12-spec-author.md:146` and `frameworks/llm-dev-v1/templates/04-review-board-alignment.md:41`
- **Evidence:** direct-run/static-inspection - codex A-3; meta-consolidator direct inspection confirmed anchor types such as `doc-section`, `doc-list-item`, `fixture`, `diagnostic`, and `script-line`, none of which are in Template 12's allowed set.
- **Reproduction:** Apply Template 04's §11 enumeration audit to the spec. Rows whose anchor type is not one of `function`, `class`, `method`, `cli-flag`, `exception`, `schema-field`, `test`, or `deferred` fail the governing checklist.
- **Required action:** Rewrite §11 so every row uses approved anchor types; for documentation-only changes, anchor enforcement through tests/schema fields or mark true non-implementation follow-ons as `deferred` with §9 links. If broader doc anchors are desired, amend Template 12 separately.

- **ID:** SPEC-4
- **Raised by:** codex / alignment A-4; corroborated by gemini / adversarial X-3
- **Description:** The lifecycle verifier does not enforce P3's author-family exclusion for Phase B family verdicts.
- **Location:** spec intent at `frameworks/llm-dev-v1/docs/framework-integrity-remediation-spec-v1.0.md:174`; weaker verifier rule at `:627`; fixture wording at `:719`; §11 anchor at `:1473`; authority at `frameworks/llm-dev-v1/framework.md:125` and `frameworks/llm-dev-v1/playbook.md:536`
- **Evidence:** codex direct-run/static-inspection, corroborated by gemini static-inspection. Gemini's own blocker claim is capped, but the same finding is preserved through codex's direct-run evidence.
- **Reproduction:** Author family `gemini`; Phase B verdict list contains `gemini` adversarial, `claude-sonnet` peer, and `codex` alignment. The verifier's specified `>=3 distinct families/providers` check passes, but P3 requires all three review families to be non-author.
- **Required action:** Give the verifier an authoritative `author_family` source, preferably from the manifest or cited Phase A spec/frontmatter, and fail if any Phase B family verdict uses the author family. Add a regression fixture for the same-provider/author-family bypass or delegate the check to `verify-p3.sh` when a manifest is available.

## Downgraded blockers (now should-fix)

| ID | Source | Finding | Downgrade reason | Required action |
|----|--------|---------|------------------|-----------------|
| DB-1 | gemini X-1 | `verify-all.sh` integration may invoke `verify-lifecycle-claim.sh` with no arguments while the spec describes a flag-required parser. | Gemini is explicitly capped at `static-inspection`, and no implemented script exists to execute; no direct-run or orchestrator-preflight evidence supports blocker preservation. | Specify a zero-argument bundle mode, remove the new verifier from the generic `checks=()` array and keep it in the fixture block, or change `verify-all.sh` wiring so the script is invoked only with explicit fixture paths. |
| DB-2 | gemini X-2 | The "one Product verdict per executed Phase B board/round" rule cannot be proven from only self-reported retro paths. | Gemini is capped at `static-inspection`, and no direct-run/orchestrator-preflight evidence demonstrates the bypass against an implemented verifier. | Either cross-check review-board dispatch history to discover executed Product rounds, or narrow the rule to the enforceable `>=1` Product verdict claim. |

## Should-fix findings

| ID | Source | Description | Evidence | Suggested action |
|----|--------|-------------|----------|------------------|
| SF-1 | claude-sonnet P-01 | `--archive-log` is named as a verifier mode, but no governed archive-log artifact type, schema, path, or template owner is defined. | direct-run/static-inspection; spec mentions `--archive-log` at `framework-integrity-remediation-spec-v1.0.md:617`, `:763`, `:1465`; `rg "archive.*log|archive-log" frameworks/llm-dev-v1/templates` found no governing template surface. | Define the artifact shape and owner, or remove `--archive-log` from this deliverable and track it later. |
| SF-2 | claude-sonnet P-02 plus peer reachability audit | `product-recovery review` and `--postmortem` verifier branches are not fixture-covered despite being named branches. | direct-run/static-inspection; branch definitions at `framework-integrity-remediation-spec-v1.0.md:665` and `:671`; fixture table at `:717` through `:725`; test strategy at `:871` through `:891`. | Add PRR and postmortem fixtures, including failure paths for missing PRR disclaimer and same-provider self-attestation. |
| SF-3 | claude-sonnet P-05 | WARN-vs-FAIL migration behavior is internally unclear: the arg parser says default fails hard, while §7 says adopter retros WARN for one release. | static-inspection; `framework-integrity-remediation-spec-v1.0.md:617` through `:619` versus `:971` through `:978`. | Make adopter/bundle selection explicit, or state that adopter WARN behavior requires `--allow-warn`. |
| SF-4 | gemini X-4 | Hollow-value rejection is too literal and can miss semantically hollow values such as "Not applicable". | static-inspection; reject list is limited at `framework-integrity-remediation-spec-v1.0.md:630`. | Use a stricter path-shape check and/or broader hollow-value regex. |

## Minor findings

| ID | Source | Description | Evidence | Suggested action |
|----|--------|-------------|----------|------------------|
| M-1 | claude-sonnet P-04 | README insertion instructions reference `verify-watch-item.sh` and `verify-self-review-caveat.sh` rows that the README table does not currently contain. | direct-run/static-inspection; spec instruction at `framework-integrity-remediation-spec-v1.0.md:319`; README grep found only the existing verification rows ending at `verify-all.sh`. | Change the instruction to append at the end of the verification table or specify the current concrete insertion point. |
| M-2 | claude-sonnet reachability audit | The `>=3 distinct families` failure path lacks an isolated fixture, separate from the all-hollow label-bypass fixture. | static-inspection; `framework-integrity-remediation-spec-v1.0.md:719` through `:724`. | Add a same-family-triplet fixture after SPEC-4 defines author-family enforcement. |
| M-3 | claude-sonnet reachability audit | The Unicode-normalized forbidden-phrase bypass is named for Phase D attack but has no static fixture. | static-inspection; `framework-integrity-remediation-spec-v1.0.md:947` through `:950`. | Add a zero-width-space forbidden-phrase fixture if the verifier's NFKC scan is intended to be regression-covered in `verify-all.sh`. |

## Contradictions

None requiring halt.

- The peer verdict's "no blocking issues" conclusion conflicts with codex/gemini blocker labels only as a judgment, not as a factual contradiction. P5 preserves the codex blockers because they carry direct-run evidence.
- Gemini X-1 and X-2 are plausible design risks, but the dispatch intent caps Gemini at `static-inspection`; under Template 06 they downgrade rather than halting or blocking.
- The Product-verdict mismatch is a spec-versus-authority conflict resolved by direct inspection of Template 19, not an unresolved family contradiction.

## Agreement analysis

- **Issues raised by >=2 families (high-confidence):** SPEC-1 release enum widening (claude-sonnet P-03 + codex A-1); SPEC-4 P3 author-family enforcement gap (codex A-4 + gemini X-3).
- **Issues raised by 1 family with reproduction (evidence-preserved):** SPEC-2 Product verdict shape mismatch; SPEC-3 invalid §11 anchor types.
- **Issues raised by 1 family without blocker-grade evidence (downgraded):** Gemini X-1 and X-2.
- **Should-fix but not merge-blocking by themselves:** SF-1 through SF-4 and M-1 through M-3.

## Metrics (v1.2+)

| Counter | Value |
|---------|-------|
| Blockers claimed (all families) | 7 raw claims; 6 distinct findings |
| Blockers preserved | 4 distinct blocker IDs |
| Blockers downgraded to should-fix | 2 distinct blocker claims |
| Should-fix findings (total) | 6 including downgraded blockers |
| Minor findings (total) | 3 |

| Family | Claimed | Preserved | Downgraded | Evidence cap |
|--------|---------|-----------|------------|--------------|
| claude-sonnet | 0 | 0 | 0 | direct-run/orchestrator-preflight/static-inspection declared in artifact |
| codex | 4 | 4 | 0 | direct-run |
| gemini | 3 | 1 (corroborated as SPEC-4) | 2 | static-inspection |

## Required actions for author

1. Close SPEC-1 by adding `v1.4.1` manifest-version enum widening and correcting the compatibility/release notes that currently deny enum impact.
2. Close SPEC-2 by aligning all Product-verdict validation text and fixtures with Template 19's actual `role: product` frontmatter, or by explicitly expanding this spec's scope to change Template 19.
3. Close SPEC-3 by rewriting §11 anchor types to the Template 12 approved set.
4. Close SPEC-4 by requiring an authoritative author-family source and rejecting Phase B verdict sets that include the author family; add a regression fixture for that bypass.

## Smoke-check re-baseline implications (v1.3+)

No deliverable manifest with `smoke_checks` was provided in the B.3 inputs. Closing all preserved blockers changes only the Phase A spec text and, for SPEC-1, the future manifest schema instruction; no regex re-baseline can be identified from the current dispatch artifacts.

| Blocker ID | Changes artifact shape? | Smoke-check(s) implicated | Re-baseline action |
|------------|-------------------------|---------------------------|--------------------|
| SPEC-1 | yes | none declared in B.3 inputs | n/a |
| SPEC-2 | yes | none declared in B.3 inputs | n/a |
| SPEC-3 | yes | none declared in B.3 inputs | n/a |
| SPEC-4 | yes | none declared in B.3 inputs | n/a |

## Notes

- Watch-item re-attestation is omitted because the dispatch intent states no `watch_item` is declared.
- Advisory stress-test is omitted because no `advisory_sidecars[]` are declared.
- Product verdict intake is omitted because the deliverable is framework-only and `USER_FACING=false`.
- B.3 Approve-only cardinality re-baseline is not reached because the verdict is Needs Fixes.

## Decision summary

Needs Fixes. The spec should not advance to Phase C until SPEC-1 through SPEC-4 are corrected and re-reviewed. The run is not halted: dispatch verification passed, all expected B.1 artifacts are present with matching frontmatter, no invalidated verdict was consumed, and all factual disagreements were resolvable by direct inspection.
