---
id: v2-route-profile-contract-D.6-orchestrator-gate
deliverable_id: v2-route-profile-contract
phase: D.6
role: final-approval
author_family: codex
status: passed
certification_statement: framework_slice_complete; strict P3 not certified; recommendation_only
strict_p3_certified: false
merge_authority_mode: recommendation_only
source_base_commit: 1046b96d836205f1b0c74ab3b01b136de4ac98a2
source_reviewed_commit: 13f9fd378e43c930e80473032a32e2cc16d93e60
pr: 103
captured_at: 2026-06-22T19:46:26Z
---

# D.6 Final-Approval Gate - v2 Route Profile Contract

## Certification Statement

**`framework_slice_complete; strict P3 not certified; merge_authority:
recommendation_only`** for PR #103, the RPUX-1a route-profile contract slice.

This D.6 gate does not merge, tag, close, or mark the PR ready. It records
recommendation-only readiness for the narrow contract/validation/examples/docs
slice on branch `codex/v2-route-profile-contract`.

RPUX-1a defines and validates `.llm-dev/routes.yaml`; it does not implement
route resolution, dispatcher selection, lifecycle receipt behavior, capability
assessment, or strict-P3 eligibility.

## Evidence Posture

| Slot | Family / source | Evidence |
|---|---|---|
| Author and implementation | codex | Branch `codex/v2-route-profile-contract`; base commit `1046b96d836205f1b0c74ab3b01b136de4ac98a2`; reviewed commit `13f9fd378e43c930e80473032a32e2cc16d93e60`. |
| Advisory review feedback | Claude review on PR #103 | Follow-up fixes landed for valid pinned model IDs, schema-derived families, semantic fixture coverage, operator slug entropy suppression, and adopter-root no-arg verifier resolution. |
| Mechanical validation | local shell | Full suite and targeted route-profile fixtures passed on this branch. |

Strict-P3 is **not** certified. This branch has deterministic route-profile
validation and advisory review feedback closure, but no lifecycle receipt
inventory claiming a full strict-P3 board.

## Blocker Closure Record

| Finding | Closure |
|---|---|
| Valid operator-owned Qwen pinned model IDs were rejected as high-entropy secrets. | Closed with context-aware redaction scanning for recognized model identifier fields while retaining raw API key, bearer token, secret URL, env assignment, and non-model high-entropy rejection. |
| Cross-field semantic checker invariants were under-tested. | Closed with diagnostic-substring assertions and schema-valid semantic negative fixtures for boundary fallback, execution risk, duplicate routes, disabled families, unknown preferences, and preference-family mismatch. |
| `VALID_FAMILIES` drifted between schema and semantic checker. | Closed by deriving the semantic family set from `manifest/route-profile.schema.yaml`. |
| Schema-constrained operator slugs such as `profile_id` could fail the high-entropy heuristic unpredictably. | Closed by suppressing only high-entropy diagnostics for route-profile slug fields while keeping concrete secret signatures fail-closed. |
| No-argument route-profile verifier looked under the framework bundle instead of the adopter repository. | Closed by resolving the adopter root for no-arg validation and checking `<adopter>/.llm-dev/routes.yaml`; fixture coverage now proves an installed-framework layout validates the adopter profile instead of skipping it. |

## Gate table

| # | Prerequisite | Result | Evidence class | Reproduction |
|---|--------------|--------|----------------|--------------|
| 1 | Full conformance suite passes. | PASSED | test-pass | `bash scripts/verify-all.sh` |
| 2 | Targeted route-profile validation passes for the minimal native fixture and the full positive/negative route-profile harness. | PASSED | test-pass | `bash scripts/verify-route-profile.sh examples/route-profile-fixtures/valid-minimal-first-party-native.yaml && python3 examples/route-profile-fixture.py` |
| 3 | Shared S2 redaction regression coverage passes after route redaction helper changes. | PASSED | test-pass | `python3 examples/model-routing-redaction-fixture.py` |
| 4 | Whitespace, frontmatter, portability, shell syntax, and Python syntax checks pass. | PASSED | command-exit-0 | `git diff --check && bash scripts/verify-frontmatter.sh && bash scripts/verify-portability.sh && bash -n scripts/verify-route-profile.sh scripts/verify-all.sh && python3 -m py_compile scripts/verify-route-profile.py examples/route-profile-fixture.py scripts/_lib/route_redaction.py` |
| 5 | Scope is limited to the RPUX-1a route-profile contract, verifier, fixtures, v2 docs, session logs, and this final-approval gate. | PASSED | orchestrator-preflight | `git diff --name-only origin/main...HEAD` was reviewed against the RPUX-1a scope; no dispatcher, lifecycle receipt, strict-P3, route resolver, or provider-cardinality behavior changed. |
| 6 | Advisory review findings raised on PR #103 are addressed without adding dispatcher, strict-P3, route-resolution, or capability-assessment behavior. | PASSED | orchestrator-preflight | Commits through `13f9fd378e43c930e80473032a32e2cc16d93e60` address the Claude findings listed in the blocker closure record. |
| 7 | PR #103 is open, draft, mergeable, and points at the reviewed branch. | PASSED | command-exit-0 | `gh pr view 103 --json number,url,title,headRefName,isDraft,state,mergeable,baseRefName` returned `state:OPEN`, `isDraft:true`, `mergeable:MERGEABLE`, `headRefName:codex/v2-route-profile-contract`, `baseRefName:main`. |

## Failure Diagnosis

All rows Result=PASSED with allowed evidence-class tags. No failure diagnosis
is required.

## Gate Outcome

PASSED (7 rows, all PASSED, all evidence-class tags from the allowed set).

## Release-action Split (v1.5.x+)

D.6 PASSED means the lifecycle / session gate passed. It does NOT mean release
operations happened. This session does not merge, tag, create a GitHub release,
or close issues.

| Action | Performed in session? | Deferred to maintainer? | Evidence reference |
|---|---|---|---|
| `git commit` | yes | no | User requested implementation and follow-up fixes on PR #103; D.6 artifact commit is part of this run. |
| `git tag` | no | yes | No release tag authorization was requested. |
| `git push` | yes | no | User requested PR branch delivery; branch `codex/v2-route-profile-contract` is pushed to PR #103. |
| GitHub release | no | yes | No GitHub release authorization was requested. |
| Issue closure | no | yes | No issue-closure authorization was requested. |

## Recommended Next Action for Orchestrator

Keep PR #103 in draft or move it forward only after maintainer spot-check of
the recommendation-only gate. Do not claim strict-P3 certification for RPUX-1a.
