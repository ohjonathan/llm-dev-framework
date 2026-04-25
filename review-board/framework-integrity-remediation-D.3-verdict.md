---
id: framework-integrity-remediation-D.3-verdict
deliverable_id: framework-integrity-remediation
phase: D.3
round: r1
role: meta-consolidator
family: codex
families_consulted: [claude-sonnet, codex, gemini]
verdicts_consulted:
  - frameworks/llm-dev-v1/review-board/framework-integrity-remediation-D.2-claude-sonnet-peer.md
  - frameworks/llm-dev-v1/review-board/framework-integrity-remediation-D.2-codex-alignment.md
  - frameworks/llm-dev-v1/review-board/framework-integrity-remediation-D.2-gemini-adversarial.md
preserved_blocker_ids: [CODE-1, CODE-2]
evidence_labels_used: [direct-run, static-inspection]
consolidation_mode: meta-consolidator
status: completed
verify_family_dispatch_verified_by:
  family: codex
  session_id: 019dc692-8be7-7001-8d23-ad43f9716c04
  at: 2026-04-25T21:40:38Z
  command_output_sha256: 9e1fb964d076eec81526543612cc512612f8b673724c5e52cd013476c60a3481
  intent_file_used: frameworks/llm-dev-v1/review-board/framework-integrity-remediation-dispatch-intent-D.2-snapshot.yaml
  agent_tool_peer_verified:
    artifact_path: frameworks/llm-dev-v1/review-board/framework-integrity-remediation-D.2-claude-sonnet-peer.md
    artifact_sha256: 96e7c385ac2296a872fb87fc841e926002407182ba7a2da868c80d9eddd03845
    frontmatter_family: claude-sonnet
    frontmatter_role: peer
    frontmatter_status: completed
---

# Canonical Verdict - framework-integrity-remediation / D.3 / r1

## Context header

- **Phase:** D.3 (Code Consolidation)
- **Date:** 2026-04-25
- **Spec under review:** frameworks/llm-dev-v1/docs/framework-integrity-remediation-spec-v1.0.md; implementation under review: frameworks/llm-dev-v1/scripts/verify-lifecycle-claim.sh and the Phase C framework bundle.
- **Reviewers:**

| Family | Posture | Lens |
|--------|---------|------|
| claude-sonnet | parallel | Peer |
| codex | parallel | Alignment |
| gemini | parallel | Adversarial |

- **User-facing:** false
- **Overall Status:** Needs Fixes

## Family verdict table

| Family | Role | Verdict | Blocker count |
|--------|------|---------|---------------|
| claude-sonnet | Peer | Needs Fixes | 0 |
| codex | Alignment | Needs Fixes | 2 |
| gemini | Adversarial | Needs Fixes | 1 |

## Pre-consolidation checks

- Input inventory: consumed exactly the three requested D.2 verdict artifacts: `framework-integrity-remediation-D.2-claude-sonnet-peer.md`, `framework-integrity-remediation-D.2-codex-alignment.md`, and `framework-integrity-remediation-D.2-gemini-adversarial.md`. No other verdict artifact was consumed.
- Dispatch verification: `verify-family-dispatch.sh --require-complete` passed against the D.2 snapshot intent/result. The snapshot contains exactly two external entries (`codex/alignment`, `gemini/adversarial`), both completed with matching artifacts and no pending entries, provider mismatch, hash drift, missing artifact, or evidence-cap violation. Captured stdout sha256: `9e1fb964d076eec81526543612cc512612f8b673724c5e52cd013476c60a3481`.
- Agent-tool peer verification: the Claude peer verdict is supplied outside the external intent by Agent-tool dispatch. It exists at `frameworks/llm-dev-v1/review-board/framework-integrity-remediation-D.2-claude-sonnet-peer.md`, has sha256 `96e7c385ac2296a872fb87fc841e926002407182ba7a2da868c80d9eddd03845`, and declares `family: claude-sonnet`, `role: peer`, and `status: completed`.
- Quarantine check: none of the three consumed verdicts is under `review-board/_invalidated/`, and none declares `status: invalidated` or `do_not_consolidate: true`.
- Verdict count: the D.2 snapshot intent lists two external family verdicts, and the Agent-tool-dispatched Claude peer supplies the third. Total family verdicts: 3. No schema drift found.
- Product lens: omitted because this deliverable is framework-only and not user-facing.
- Watch-item re-attestation: omitted because the manifest declares no `watch_item`.
- Advisory stress-test: omitted because the manifest declares no `advisory_sidecars[]`.
- Cardinality re-baseline: info only. The deliverable manifest does not declare `cardinality_assertions`; the re-baseline step is skipped.

## Preserved blockers (merge-blocking)

### CODE-1

- **Raised by:** codex / alignment (`A-1`)
- **Description:** `verify-lifecycle-claim.sh` accepts invalid or halted frontmatter for non-Product lifecycle backing artifacts. The implementation checks that required paths exist and parses Phase B family verdict `family` / `role`, but it does not enforce the approved `role` / `phase` / `status: completed` contract for Phase A, Phase B canonical, Phase B engineering verdict, D.3 canonical, or D.5 verifier artifacts before accepting a framework-lifecycle claim.
- **Location:** `frameworks/llm-dev-v1/scripts/verify-lifecycle-claim.sh:346`; `frameworks/llm-dev-v1/scripts/verify-lifecycle-claim.sh:395`
- **Evidence:** direct-run + static-inspection. Codex direct-run probes changed cited B.3 canonical and B.1 alignment artifacts to `status: halted`; the verifier still exited 0. Direct inspection confirms general path handling at lines 346-363 and Phase B verdict parsing at lines 395-412, while Product-only status validation exists separately at lines 454-459.
- **Reproduction:** Construct an otherwise valid FL retro that cites a Phase B canonical verdict or Phase B engineering verdict whose frontmatter has `status: halted`; run `bash frameworks/llm-dev-v1/scripts/verify-lifecycle-claim.sh --retro <fixture>`. Observed: exit 0. Expected: exit 1 with frontmatter validation diagnostics.
- **Required action:** Add explicit frontmatter validation for every required lifecycle backing artifact, with expected `role`, `phase`, and `status: completed` where applicable. The validator must run before accepting the lifecycle claim and must cover non-Product artifacts as well as the existing Product branch.

### CODE-2

- **Raised by:** codex / alignment (`A-2`)
- **Description:** `--manifest` with `review_rounds[]` does not trigger the required per-executed-board Product verdict cardinality cross-check. For user-facing FL retros, the implementation enforces the `>=1` Product verdict floor and D.2 Product path, but when manifest review rounds are present it performs no additional count/shape check before returning OK.
- **Location:** `frameworks/llm-dev-v1/scripts/verify-lifecycle-claim.sh:431`; `frameworks/llm-dev-v1/scripts/verify-lifecycle-claim.sh:463`
- **Evidence:** direct-run + static-inspection. Codex direct-run used a temp user-facing manifest with two B.1 review rounds and one Phase B Product verdict; the verifier exited 0. Direct inspection confirms the Product branch starts at line 431 and only emits the cardinality-skipped info line when manifest data is absent at lines 463-464; there is no branch that counts manifest `review_rounds[]` when it is present.
- **Reproduction:** Run `verify-lifecycle-claim.sh --retro <user-facing-retro> --manifest <manifest-with-two-B.1-review_rounds-and-one-Phase-B-product-verdict>`. Observed: exit 0. Expected: exit 1 with `missing-product-verdict` or equivalent cardinality diagnostic.
- **Required action:** Implement the manifest-backed Product cardinality branch in `validate_FL`: count executed user-facing Phase B boards/rounds from `review_rounds[]`, require corresponding resolvable Phase B Product verdict paths, and reserve `info-product-verdict-cardinality-skipped` for absent manifest/review-round data only.

## Downgraded blockers (now should-fix)

### ADV-01

- **Raised by:** gemini / adversarial
- **Original severity:** Critical blocker
- **Description:** Gemini argues that `is_hollow()` does not call `normalize()`, so strings such as `t\u200bbd` or zero-width-space-only values can bypass hollow-value rejection.
- **Location:** `frameworks/llm-dev-v1/scripts/verify-lifecycle-claim.sh:137`
- **Evidence:** static-inspection
- **Downgrade reason:** Gemini's declared evidence cap is `static-inspection`; no direct-run or orchestrator-preflight evidence was provided, and no direct-run family corroborated the finding. Template 06 P5 downgrades blockers lacking preservation-grade evidence. Direct inspection resolves the factual part: `normalize()` is defined at lines 132-134 and used by `scan_forbidden()` at lines 225-227, while `is_hollow()` at lines 137-142 uses only `strip().lower()`. The stronger normative claim that hollow-value rejection must be NFKC-normalized is not as explicit as the forbidden-phrase NFKC requirement in the spec.
- **Should-fix action:** Either call `normalize(value)` inside `is_hollow()` and add a regression fixture for invisible-codepoint hollow values, or document that hollow rejection is limited to literal empty/whitespace/TBD/TODO/none/n/a values while forbidden-phrase scanning owns NFKC normalization.

## Should-fix findings

| ID | Raised by | Finding | Location | Disposition |
|----|-----------|---------|----------|-------------|
| P-1 | claude-sonnet / peer | No regression fixture covers the implemented `engineering-cardinality-floor` validation path where all three engineering roles are present but fewer than three distinct non-author families are cited. | `frameworks/llm-dev-v1/scripts/verify-lifecycle-claim.sh:427`; `frameworks/llm-dev-v1/scripts/verify-all.sh:75` | Should-fix. Add a dedicated fixture and wire it into `lifecycle_fixtures[]` with expected exit 1. |
| P-2 | claude-sonnet / peer | `scan_forbidden` rejects quoted or cited forbidden phrases in retro body prose, including negative/disclaiming mentions. | `frameworks/llm-dev-v1/scripts/verify-lifecycle-claim.sh:225`; `frameworks/llm-dev-v1/playbook.md:545` | Should-fix. Either narrow the scan for quote/disclaimer context or document that operators must paraphrase forbidden phrases in retros/archive logs. |
| ADV-01 | gemini / adversarial | `is_hollow()` does not normalize invisible codepoints before comparing against `HOLLOW_VALUES`. | `frameworks/llm-dev-v1/scripts/verify-lifecycle-claim.sh:137` | Downgraded from blocker to should-fix under P5 and the Gemini evidence cap. |

## Minor findings

| ID | Raised by | Finding | Location | Disposition |
|----|-----------|---------|----------|-------------|
| P-3 | claude-sonnet / peer | `verify-d6-gate.sh` exit 2 is reported as `d6-gate-failed`, which can blur "gate failed" versus "gate target was unreadable or skipped." | `frameworks/llm-dev-v1/scripts/verify-lifecycle-claim.sh:478` | Minor. Distinguish return code 2 or pre-check directories before subprocess dispatch. |
| P-4 | claude-sonnet / peer | `lifecycle-claim-hollow-artifact.md` names the D.6 FAILED-row fixture, while `lifecycle-claim-label-bypass.md` names the hollow-field fixture. | `frameworks/llm-dev-v1/examples/lifecycle-claim-hollow-artifact.md`; `frameworks/llm-dev-v1/examples/lifecycle-claim-label-bypass.md` | Minor. Consider a later clarity rename only if the spec fixture table is updated with it. |
| P-5 | claude-sonnet / peer | SKIP messaging for missing `pyyaml` does not include an install hint. | `frameworks/llm-dev-v1/scripts/verify-all.sh:99`; `frameworks/llm-dev-v1/scripts/verify-lifecycle-claim.sh:80` | Minor. Add a concise dependency hint to the SKIP path. |

## Contradictions

- **Contradiction:** Claude reports no mandatory validation surface is absent; Codex reports missing non-Product frontmatter validation and missing manifest-backed Product cardinality enforcement.
  - **Claude says:** all five required FL validation paths are covered; no mandatory-validation surface is absent.
  - **Codex says:** non-Product lifecycle artifacts are accepted without required `role` / `phase` / `status` validation, and manifest `review_rounds[]` does not drive Product per-board cardinality validation.
  - **Resolution:** Codex is correct for both facts. Direct inspection shows non-Product path existence and partial Phase B role/family parsing without general frontmatter validation at `verify-lifecycle-claim.sh:346` and `:395`, and no positive cardinality branch after the Product info-line condition at `:463`.
- **Contradiction:** Claude states NFKC normalization is applied correctly and early, while Gemini states `is_hollow()` omits normalization.
  - **Claude says:** `normalize()` strips Unicode lookalike/invisible codepoints before pattern matching and closes the Unicode bypass vector.
  - **Gemini says:** `is_hollow()` uses only `strip().lower()`, allowing invisible-codepoint variants to evade hollow-value checks.
  - **Resolution:** Both are partly true, but Gemini is correct about `is_hollow()`. Direct inspection shows `normalize()` is used by `scan_forbidden()`, not by `is_hollow()`. The finding is downgraded rather than preserved because it is static-inspection only and the spec's explicit NFKC language is tied to forbidden-phrase scanning.

## Agreement analysis

- Issues raised by >=2 families (high-confidence): none. The board is split by lens, not by duplicated findings.
- Issues raised by 1 family with reproduction: `CODE-1` and `CODE-2` are preserved because Codex supplied direct-run reproductions plus exact script/spec locations. Claude `P-1` and `P-2` are retained as should-fix because they include direct-run reproductions but are not merge-blocking contract failures.
- Issues raised by 1 family without preservation: Gemini `ADV-01` is downgraded to should-fix due to static-inspection-only evidence under a static-inspection cap; Claude `P-3` through `P-5` remain minor.
- Prior-round closure regression check against `SPEC-1` through `SPEC-8`: no D.2 verdict preserves any prior B-phase blocker ID as a current D-phase blocker. The B.3 r9 verdict preserved zero IDs, and the reviewed implementation still preserves the A-r9 `SPEC-6` role-set normalization according to all three D.2 lenses. `CODE-2` is adjacent to the user-facing Product surface that previously involved `SPEC-8`, but it is a new manifest-backed cardinality implementation gap, not a regression of Product author-family exclusion.

## Round history

| Round | Preserved blocker IDs | Notes |
|-------|------------------------|-------|
| D.3 r1 | [CODE-1, CODE-2] | First D.3 consolidation round. Previous-round overlap is n/a; B-phase preserved IDs do not carry forward. |

## Metrics

| Counter | Value |
|---------|-------|
| Blockers claimed (all families) | 3 |
| Blockers preserved | 2 |
| Blockers downgraded to should-fix | 1 |
| Should-fix findings (total) | 3 |
| Minor findings (total) | 3 |

| Family | Claimed | Preserved | Downgraded | Evidence cap |
|--------|---------|-----------|------------|--------------|
| claude-sonnet | 0 | 0 | 0 | not declared for Agent-tool peer |
| codex | 2 | 2 | 0 | direct-run |
| gemini | 1 | 0 | 1 | static-inspection |

## Required actions for author

1. Close `CODE-1`: add general lifecycle backing frontmatter validation for non-Product artifacts, with expected phase/role/status checks before accepting FL backing.
2. Close `CODE-2`: implement the `--manifest` + `review_rounds[]` Product verdict per-board cardinality cross-check for user-facing FL retros.

## Smoke-check re-baseline implications

| Blocker ID | Changes artifact shape? | Smoke-check(s) implicated | Re-baseline action |
|------------|-------------------------|---------------------------|--------------------|
| CODE-1 | no | n/a | n/a |
| CODE-2 | no | n/a | n/a |

No manifest smoke-check regex re-baseline is indicated by these preserved blockers. The D.4 author may add regression fixtures, but no declared smoke-check shape needs re-baselining based on this verdict.

## Decision summary

Needs Fixes. The Phase C implementation is broadly in place and the prior B-phase blocker history does not recur, but two direct-run Codex alignment findings show framework-lifecycle false negatives against the approved P18 contract: missing non-Product frontmatter validation and missing manifest-backed Product cardinality enforcement. Gemini's Unicode hollow-value concern is real enough to keep as should-fix, but static-inspection evidence under a static cap is not blocker-preservation grade under Template 06.
