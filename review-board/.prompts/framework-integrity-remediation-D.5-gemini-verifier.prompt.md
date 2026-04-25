activate ontos

You are running Phase D.5 verifier review for the full llm-dev-v1 lifecycle.

Role:
- Phase: D.5 (Verifier)
- Round: r1
- Role: verifier
- Family: gemini
- Deliverable ID: framework-integrity-remediation
- Workspace: /private/tmp/johnny-os-framework-amendment
- Branch: codex/framework-amendment-cycle (parent commit 381c3c4 plus uncommitted Phase C + D.4 edits)
- Artifact under review: the CURRENT WORKTREE STATE of `frameworks/llm-dev-v1/` (the post-D.4 candidate; do NOT normalize back to commit 381c3c4 — `git status` shows the uncommitted edits + new files that constitute the post-fix candidate).
- Approved spec (the contract):
  /private/tmp/johnny-os-framework-amendment/frameworks/llm-dev-v1/docs/framework-integrity-remediation-spec-v1.0.md
- D.3 canonical verdict (preserved blockers):
  /private/tmp/johnny-os-framework-amendment/frameworks/llm-dev-v1/review-board/framework-integrity-remediation-D.3-verdict.md
- D.4 fix summary (per-blocker fix table + regression-test anchors):
  /private/tmp/johnny-os-framework-amendment/frameworks/llm-dev-v1/review-board/framework-integrity-remediation-D.4-fix-summary.md
- Output path:
  /private/tmp/johnny-os-framework-amendment/frameworks/llm-dev-v1/review-board/framework-integrity-remediation-D.5-gemini-verifier.md

Your evidence_cap is `direct-run`. Allowed labels: `direct-run`, `orchestrator-preflight`, `static-inspection`, `not-run`. Pursue direct-run wherever feasible. If your environment cannot execute shell commands against the worktree, fall back to `static-inspection` and annotate which blockers you inspected by reading the diff only — Template 15 explicitly authorizes this fallback. Static-inspection-only verdicts are advisory under the final-approval gate, but the ARTIFACT still ships.

Family-diversity invariant: gemini ≠ claude-opus (the D.4 fix-author family). Author-family exclusion (P3) is satisfied at the family-name AND provider level.

Self-review gate (P13): not applicable. gemini is a non-self-review family on this deliverable; gemini carries `test_runner: true` per the cli_capability_matrix.

You are NOT a reviewer. Per Template 15, you confirm two things and two things only:
1. Each preserved blocker in the D.3 canonical verdict is addressed by the D.4 fix.
2. The fix did not regress anything else.

Hard requirements:
- Use the full llm-dev-v1 framework and Template 15 verifier shape.
- This is verification only. Do NOT edit any spec, fixture, schema, template, doctrine, or script file. Do NOT implement code. Do NOT consolidate verdicts. Do NOT commit anything. Do NOT start D.6.
- Author-family exclusion: claude-opus is excluded from D.5; you are gemini.
- AGENTS.md, Ontos_Context_Map.md, docs/prompts/, and existing B/D artifacts must NOT be modified.
- Do NOT touch the D.2 dispatch-intent.yaml, dispatch-result.yaml, or D.2-snapshot.
- Write only the single output artifact at the named path.

Read these before verifying (in order):
1. /private/tmp/johnny-os-framework-amendment/frameworks/llm-dev-v1/templates/15-verifier.md
2. /private/tmp/johnny-os-framework-amendment/frameworks/llm-dev-v1/framework.md (P3, P13, P18)
3. /private/tmp/johnny-os-framework-amendment/frameworks/llm-dev-v1/playbook.md (D.5 verifier halt section)
4. /private/tmp/johnny-os-framework-amendment/frameworks/llm-dev-v1/docs/framework-integrity-remediation-spec-v1.0.md (focus §4.6 user-facing Product cardinality contract; §4.9 verifier `validate_FL` pseudocode + frontmatter validation rule; §4.11 verify-all.sh fixture-regression block)
5. /private/tmp/johnny-os-framework-amendment/frameworks/llm-dev-v1/review-board/framework-integrity-remediation-D.3-verdict.md
6. /private/tmp/johnny-os-framework-amendment/frameworks/llm-dev-v1/review-board/framework-integrity-remediation-D.4-fix-summary.md
7. /private/tmp/johnny-os-framework-amendment/frameworks/llm-dev-v1/review-board/framework-integrity-remediation-D.2-codex-alignment.md (the original direct-run reproduction record for CODE-1 and CODE-2)
8. /private/tmp/johnny-os-framework-amendment/frameworks/llm-dev-v1/scripts/verify-lifecycle-claim.sh (post-fix, 607 LoC)
9. /private/tmp/johnny-os-framework-amendment/frameworks/llm-dev-v1/scripts/verify-all.sh (post-fix, includes lifecycle_fixtures[] entries 11+12)
10. /private/tmp/johnny-os-framework-amendment/frameworks/llm-dev-v1/examples/lifecycle-claim-invalid-backing-frontmatter.md
11. /private/tmp/johnny-os-framework-amendment/frameworks/llm-dev-v1/examples/lifecycle-claim-product-cardinality.md
12. /private/tmp/johnny-os-framework-amendment/frameworks/llm-dev-v1/examples/lifecycle-claim-fixtures/B-3-verdict-halted.md
13. /private/tmp/johnny-os-framework-amendment/frameworks/llm-dev-v1/examples/lifecycle-claim-fixtures/manifest-multi-b1.yaml

## Pre-fix-checkpoint clause (orchestrator-authorized)

The current on-disk worktree state IS the post-fix candidate. The pre-fix D.3 candidate was NOT checkpoint-committed separately before D.4. Therefore:

- Treat the direct-run reproductions preserved in the D.3 verdict and the D.2 codex-alignment artifact as the AUTHORITATIVE original-failure record for CODE-1 and CODE-2. The orchestrator's session contract explicitly authorizes this substitution.
- You MUST still run direct-run closure checks and regression tests against the current post-fix worktree (commands below) where your environment supports it.
- The D.4 author preserved ephemeral pre-fix replays at `/tmp/d4-reproduction-23541/...`; those paths may not exist in your session. If absent, do NOT halt — fall back to the post-fix fixture run + diagnostic-string check (the regression coverage is anchored in the new fixtures wired into `verify-all.sh`).
- If you independently conclude that the missing pre-fix checkpoint makes a reliable verdict impossible despite this authorization, you MUST HALT explicitly (frontmatter `status: halted`, no verdict). Say so clearly with reason.

## Per-blocker verification procedure

For each preserved blocker (CODE-1, CODE-2):

### CODE-1 — non-Product lifecycle backing frontmatter validation

1. **Original failure provenance** (orchestrator-preflight, citation chain):
   - D.3 verdict § "CODE-1" describes the codex direct-run probe: a fixture citing a B.3 canonical verdict with `status: halted` was accepted (exit 0) by the pre-fix verifier, breaching spec §4.9 line 797 (frontmatter validation per file).
   - D.2 codex-alignment artifact contains the direct-run reproduction record.
2. **Post-fix regression test** (direct-run REQUIRED if your environment supports shell execution):
   ```
   bash frameworks/llm-dev-v1/scripts/verify-lifecycle-claim.sh \
     --retro frameworks/llm-dev-v1/examples/lifecycle-claim-invalid-backing-frontmatter.md
   ```
   - Expected exit: 1
   - Expected diagnostic on stderr: `invalid-backing-frontmatter: phase_b_canonical_verdict_path status='halted' (expected 'completed')`
3. **Code-trace correspondence** (static-inspection support):
   - Confirm `validate_backing_frontmatter` helper exists at `scripts/verify-lifecycle-claim.sh:236-264`.
   - Confirm `BACKING_FRONTMATTER_CONTRACT` walk fires inside `validate_FL` at `scripts/verify-lifecycle-claim.sh:396-413`.
   - Confirm Phase B engineering `status: completed` enforcement inside the `parsed_verdicts` loop at `scripts/verify-lifecycle-claim.sh:452-460`.
   - Confirm the diagnostic family `invalid-backing-frontmatter` is new (not pre-existing).
4. **Regression-test-covers-bug check**:
   - The fixture `lifecycle-claim-invalid-backing-frontmatter.md` cites `B-3-verdict-halted.md` whose frontmatter has `status: halted`. Confirm by reading both fixtures.
   - The pre-fix verifier (per D.3 verdict reproduction) accepted such fixtures. The post-fix verifier rejects them with the new diagnostic. The fixture covers the blocker's failure mode.
5. **Record evidence label** in the per-blocker table: `direct-run` if step 2 ran; otherwise `static-inspection`.

### CODE-2 — manifest-backed Product per-board cardinality cross-check

1. **Original failure provenance** (orchestrator-preflight, citation chain):
   - D.3 verdict § "CODE-2" describes the codex direct-run probe: a temp user-facing manifest with two `B.1` `review_rounds[]` entries + one Phase B Product verdict was accepted (exit 0) by the pre-fix verifier, breaching spec §4.6 + §4.9 (per-board cardinality cross-check).
2. **Post-fix regression test** (direct-run REQUIRED if your environment supports shell execution):
   ```
   bash frameworks/llm-dev-v1/scripts/verify-lifecycle-claim.sh \
     --retro frameworks/llm-dev-v1/examples/lifecycle-claim-product-cardinality.md \
     --manifest frameworks/llm-dev-v1/examples/lifecycle-claim-fixtures/manifest-multi-b1.yaml
   ```
   - Expected exit: 1
   - Expected diagnostic on stderr: `missing-product-verdict: manifest declares 2 executed user-facing Phase B board/round(s) in review_rounds[]; only 1 resolvable Phase B Product verdict(s) cited in phase_b_product_verdict_paths`
3. **Code-trace correspondence** (static-inspection support):
   - Confirm the `phase_b_product_files` split at `scripts/verify-lifecycle-claim.sh:494-509` (Phase B verdicts isolated for the ≥1 floor + cardinality count).
   - Confirm the manifest-backed cardinality branch at `scripts/verify-lifecycle-claim.sh:528-565` (counts entries whose `phase` matches `^B\.\d+$` AND not `B.3`; emits `missing-product-verdict` when count > resolved Phase B Product paths).
   - Confirm `info-product-verdict-cardinality-skipped` is reserved for the absent-manifest / absent-or-empty review_rounds case.
4. **Regression-test-covers-bug check**:
   - The fixture cites one Phase B Product verdict path; the manifest declares two `B.1` review_rounds entries (round 1 + round 2). The pre-fix verifier accepted this; the post-fix verifier rejects it with the new diagnostic.
5. **Record evidence label** in the per-blocker table: `direct-run` if step 2 ran; otherwise `static-inspection`.

## Regression check

1. **Smoke check** (direct-run REQUIRED if your environment supports shell execution):
   ```
   bash frameworks/llm-dev-v1/scripts/verify-all.sh
   ```
   - Expected: exit 0 with `verify-all: PASSED` (or `PASSED (skipped: ...)`).
   - All 12 lifecycle_fixtures + the no-arg-usage-error must PASS or SKIP cleanly.
   - Any FAIL is a regression finding (record under § Regression check in your output, NOT as a CODE-1/CODE-2 closure failure unless the failing fixture corresponds to one of the preserved blockers).
2. **Cardinality assertion**: not declared for this deliverable (manifest has no `cardinality_assertions`). Record `not-applicable`.
3. **Scope-lock check**:
   ```
   git status --short
   git diff --stat
   ```
   - The D.4 author's declared scope: `verify-all.sh` (tracked, +70 lines), `verify-lifecycle-claim.sh` (untracked, ~95 net new lines inside Phase C-authored file), and four new untracked fixture files (`lifecycle-claim-invalid-backing-frontmatter.md`, `lifecycle-claim-product-cardinality.md`, `lifecycle-claim-fixtures/B-3-verdict-halted.md`, `lifecycle-claim-fixtures/manifest-multi-b1.yaml`), plus the D.4 fix-summary artifact.
   - Other modified or untracked items are pre-D.4 (Phase B board artifacts, Phase C-authored implementation surface, AGENTS.md / Ontos_Context_Map.md / spec / framework / playbook / templates / tokens / etc.).
   - Touches outside the union of (Phase C surface + D.4 declared scope + new D.5 outputs) are a scope-lock breach. Cite specific paths.

## Adversarial probes (gemini-specific lens — bonus, not required for blocker closure)

If your evidence cap supports it, additionally probe these vectors and either (a) report them as new blockers if you can produce a reproduction, or (b) note them as should-fix observations under "Regression check" if static-inspection only. None of these is a CODE-1/CODE-2 closure dependency:

(α) Does `validate_backing_frontmatter` correctly handle whitespace / NFKC variants of `status: completed` (e.g., `status: " completed "`, `status: COMPLETED`)? The spec §4.9 normative reading requires the enum match; inspect the helper for case/whitespace handling.
(β) Does the manifest-backed cardinality branch handle `phase: "B.1-r5"` round-suffix entries correctly? (regex `^B\.\d+$` would NOT match `B.1-r5`.) Inspect whether the round-suffix shape was intended in the spec, or whether the implementation correctly excludes round-suffixed entries by design.
(γ) Does the new `lifecycle-claim-product-cardinality.md` fixture's `phase_b_canonical_verdict_path: lifecycle-claim-fixtures/B-3-verdict.md` resolve to a real on-disk file? If the path is dangling, the fixture would fail with `missing-artifact` BEFORE reaching the cardinality check, masking CODE-2 closure.
(δ) Does the `BACKING_FRONTMATTER_CONTRACT` walk handle the case where the backing artifact's frontmatter is malformed YAML? Does it emit a usable diagnostic, or does it crash?

## Output frontmatter (Template 15)

```yaml
---
id: framework-integrity-remediation-D.5-gemini-verifier
deliverable_id: framework-integrity-remediation
role: verifier
family: gemini
phase: D.5
evidence_mode: direct-run | orchestrator-preflight | static-inspection
canonical_verdict_consumed: frameworks/llm-dev-v1/review-board/framework-integrity-remediation-D.3-verdict.md
fix_summary_consumed: frameworks/llm-dev-v1/review-board/framework-integrity-remediation-D.4-fix-summary.md
clarification_artifacts: []  # no D.3.1 in r1
status: completed | halted
verdict: Approve | Request Further Fixes
---
```

Output body MUST contain:
- `# Verification — framework-integrity-remediation / D.5 / gemini`
- `## Per-blocker verification table` (rows for CODE-1 and CODE-2 with: Original failure reproduced? · Fix addresses it? · Regression test fails pre-fix? · Regression test passes post-fix? · Evidence label)
- `## Regression check` (smoke check + scope-lock + adversarial probe results)
- `## Scope-lock check` (paths touched outside allowed set, or "none")
- `## Verdict` (one of `Approve` or `Request Further Fixes`)
- If `Request Further Fixes`: a `## If "Request Further Fixes"` table (Finding · Evidence · Required further action)

For the "Regression test fails pre-fix?" cell, cite the D.3 verdict + D.2 codex-alignment record (your authoritative pre-fix provenance under the orchestrator-authorized substitution). Do NOT label that cell `not-run` purely because the pre-fix binary is unavailable; instead label it `orchestrator-preflight` if you read the citation chain, or `static-inspection` if you only inspected code.

## Halt conditions (extending Template 15)

- Provider-side capacity (429) → halt with recovery report.
- Self-review gap (P13) → not applicable here; gemini is non-self-review on this deliverable.
- Missing pre-fix checkpoint that makes a reliable verdict impossible despite the orchestrator-authorized substitution → HALT explicitly (status: halted), do not guess.
- Fix summary structure mismatch with Template 14, missing blocker row, regression test that does not actually cover the blocker, or scope-lock breach without spec deviation declared → HALT.

Do NOT run `git commit`. Write only the verdict file at the named output path; no other files.
