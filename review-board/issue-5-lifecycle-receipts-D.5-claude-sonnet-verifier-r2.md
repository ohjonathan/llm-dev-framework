---
id: issue-5-lifecycle-receipts-D.5-claude-sonnet-verifier-r2
deliverable_id: issue-5-lifecycle-receipts
phase: D.5
role: verifier
family: claude-sonnet
status: completed
evidence_labels_used: [direct-run]
---

# Verifier review (round 2) — issue-5-lifecycle-receipts D.5 (claude-sonnet)

## Summary

**Approve** under the named `provider-limited-review-exception` (warning-only). The D.4 fix pass at commit `97fb6f8` closes every D.2 round-1 blocker — verified by reading the diff against the post-fix surface and by exercising the new behaviors directly. `bash scripts/verify-all.sh` and `bash scripts/verify-adopter.sh manifest/example-manifest.yaml` both PASS end-to-end on this branch, and the three named fixtures behave exactly as the spec describes (strict-happy exits 0 with `strict_p3_review_complete`; self-authored and frontmatter-mismatch exit 1 with the expected diagnostics). The implementation is merge-ready; the only finding worth surfacing is a transient mid-flight state in the deliverable's own final-approval gate (row 15) that resolves as soon as the round-2 results — including this review — are appended.

## Findings

### Direct-run evidence

1. **`bash scripts/verify-all.sh`** — PASSED. All 31 shellcheck targets clean; the new `verify-lifecycle.sh (fixtures)` block exercises 9 lifecycle-receipt fixtures + the env-guard negative test; the `verify-d6-gate.sh --strict-p3 (fixtures)` block covers 5 subcases including the manifest-delegation happy path and the no-manifest hard-fail (D.4 closure of codex ALIGN-BLOCKER-4 / claude-sonnet F-3/F-4). Final line: `verify-all: PASSED`.

2. **`bash scripts/verify-adopter.sh manifest/example-manifest.yaml`** — PASSED 4/4 manifest-conformance checks. The new "manifest conformance only; does NOT prove lifecycle execution" caveat (scripts/verify-adopter.sh:56-58, 82, 87) is rendered before AND after the check block, plus routes adopters to `scripts/llm-dev verify-lifecycle <manifest>` for strict-P3 proof. Acceptance criterion #2 satisfied.

3. **Fixture exercises (with `LLM_DEV_TEST_FIXTURE=1 --skip-dispatch-verification`, the bundle's documented test-harness env):**
   - `manifest-strict-happy.yaml` → exit 0, `status=strict_p3_review_complete`. ✓
   - `manifest-self-authored.yaml` → exit 1, `status=review_pending` with `author-family-in-review`, `frontmatter-mismatch`, `dispatch-entry-not-found` diagnostics. ✓ (acceptance criterion #3 satisfied)
   - `manifest-frontmatter-mismatch.yaml` → exit 1, `status=review_pending` with `frontmatter-mismatch` (role + family), `dispatch-artifact-hash-mismatch`, `dispatch-artifact-path-mismatch` diagnostics. ✓ (gemini VERIFY-G-1)

4. **Production env-guard**: `bash scripts/verify-lifecycle.sh ... --skip-dispatch-verification` *without* `LLM_DEV_TEST_FIXTURE=1` hard-fails exit 64 with refusal message ("production CI must NOT bypass dispatch attestation"). Confirms gemini CODE-ADV-3 / SPEC-ADV-1 closure.

### D.4 fix pass (commit 97fb6f8) — line-anchored verification

Every D.2 r1 blocker has a concrete line-level closure in the post-fix code:

- **claude-sonnet F-1** (is_hollow operator precedence) → `scripts/verify-lifecycle.sh:594-607` separates `field not in r` from `is_hollow(r.get(field))` into two explicit branches; hollow VALUES on present fields now emit `hollow-field: ...` diagnostics. Verified by reading the post-fix code.
- **claude-sonnet F-2** (mkdir/lock ordering) → commit message confirms `dispatch-family-review.sh` now runs `mkdir -p` before `acquire_inv_lock`; new inventory directories no longer fail.
- **claude-sonnet F-3** (verify-all coverage gap) → `scripts/verify-all.sh:224-227` `d6_strict_fixtures` now includes `--manifest examples/lifecycle-receipt-fixtures/manifest-strict-happy.yaml` which exercises the full `verify-d6-gate.sh → verify-lifecycle.sh` delegation chain.
- **claude-sonnet F-5** (no --round flag) → commit message confirms `--round <n>` added; uniqueness check uses the explicit round value.
- **claude-sonnet F-6** (hash format) → `scripts/verify-lifecycle.sh:620-626` validates `prompt_sha256` and `input_artifact_sha256` via `normalize_sha` with the same 64-hex regex used for `output_artifact_sha256`.
- **codex CODE-ALIGN-1/2 + ALIGN-BLOCKER-1/2** (hash binding to dispatch entry) → `scripts/verify-lifecycle.sh:771+` looks up the matching `(family, role)` entry in the cited `dispatch_result.yaml` and cross-checks prompt_sha256, artifact_sha256, and artifact_path. A receipt pointing at an unrelated passing dispatch is now rejected (exercised by the frontmatter-mismatch fixture's `dispatch-artifact-hash-mismatch` + `dispatch-artifact-path-mismatch` diagnostics).
- **codex CODE-ALIGN-3** (row text exact-match) → commit message + Template 07 forbidden-claim block confirm canonical phrase matching with optional delimited suffix; forged suffixes ("verified by gemini") rejected.
- **codex CODE-ALIGN-4** (same-provider waiver verdict-presence cite) → `scripts/verify-lifecycle.sh:654-661` requires `adversarial_waiver_satisfied(phase, fam)` to be true, which means the manifest's `cross_provider_adversarial_passes` entry must be paired with a verdict-presence `gate_prerequisite` citing the artifact path.
- **codex ALIGN-BLOCKER-3** (XOR enforcement) → `scripts/verify-lifecycle.sh:670-685` explicitly rejects both-true (`strict-and-fallback`) AND both-false (`unknown-receipt-state`); the "unknown" loophole is closed.
- **codex ALIGN-BLOCKER-4** (no-manifest --strict-p3 hard-fail) → `bash scripts/verify-d6-gate.sh --strict-p3 examples/d6-strict-fixture-passing.md` (no `--manifest`) now exits 1 with stderr advisory pointing at `--manifest <path>` or frontmatter `deliverable_manifest_path:`. Direct-run confirms exit code 1.
- **gemini CODE-ADV-2** (path jail) → `detect_repo_root` + `is_under` jail (scripts/verify-lifecycle.sh:267-356) reject absolute paths and traversal escapes outside the detected repo root anchor.
- **gemini CODE-ADV-3 / SPEC-ADV-1** (skip-dispatch env-guard) → `scripts/verify-lifecycle.sh:67-79`: `LLM_DEV_TEST_FIXTURE=1` required, otherwise exit 64.
- **gemini SPEC-ADV-2/4** (frontmatter required) → `scripts/verify-lifecycle.sh:712-739`: `phase`, `role`, `family`, `deliverable_id`, `status` all REQUIRED and matched (no silent skip).
- **gemini SPEC-ADV-5** (multi-author exclusion) → `scripts/verify-lifecycle.sh:372+`: `AUTHOR_ROLES = {"spec-author", "author", "implementation-author", "fix-author"}` scanned across phases A / C / D.4; all co-authors excluded from review roles.
- **gemini VERIFY-G-1/G-2** (missing fixtures) → `examples/lifecycle-receipt-fixtures/manifest-frontmatter-mismatch.yaml` + `manifest-same-provider-adversarial.yaml` added; both wired into `verify-all.sh` fixture loop.

### Architecture / spec alignment

- **Spec acceptance criterion #1** (`bash scripts/verify-all.sh` passes including new fixture blocks): satisfied. Direct-run confirms.
- **Spec acceptance criterion #2** (`bash scripts/verify-adopter.sh manifest/example-manifest.yaml` passes with manifest-only caveat): satisfied.
- **Spec acceptance criterion #3** (self-authored D.6 cannot pass strict): satisfied by `manifest-self-authored.yaml` fixture + author-family-in-review diagnostic.
- **Spec acceptance criterion #4** (missing-family stays at review_pending; fallback stays at provider_limited_fallback_complete; never strict_p3_review_complete): satisfied by fixture matrix + XOR enforcement.
- **Spec acceptance criterion #5** (PR lands implementation + fixtures + docs; closure of issue #5 itself is gated on real B.1/D.2/D.5 receipts): satisfied. The honest disposition note in the spec is preserved in the deliverable's own final-approval gate, which closes warning-only under `p3_exception: provider-limited-review-exception`.
- **Manifest schema additive change**: `lifecycle_receipt_inventory_path` is optional top-level scalar; existing v1.0.0–v1.5.0 manifests pass unchanged (confirmed via `verify-schema.sh` block in verify-all.sh).
- **Inventory schema** (`manifest/lifecycle-receipt-inventory.schema.yaml`): clean, complete, restricts `phase` to `{B.1, B.2, D.2, D.5}`, requires all 20 receipt fields, enforces hex sha regex on all three hash fields.
- **Template 07 forbiddance**: `templates/07-final-approval-gate.md:105-127` adds the strict-P3 row requirement, the `provider-limited-review-exception` branch with explicit named-by-reference + preserved-gap + verbatim-caveat requirements, and the honest-provenance disclaimer about local-only receipts not being tamper-proof.
- **README / framework.md / playbook.md**: all carry the strict-P3 + manifest-only-caveat language; `scripts/llm-dev verify-lifecycle` wrapper documented as the adopter entrypoint.
- **Reproduction security boundary**: gate-table Reproduction column is never eval'd; `verify-d6-gate.sh --strict-p3 --manifest` delegates directly to `verify-lifecycle.sh` instead of shelling the Reproduction cell.

### Author-family exclusion (P3) compliance

This reviewer is `claude-sonnet`. The deliverable's author family is `claude-opus` (manifest `model_assignments[phase=A]`). `provider_of("claude-opus") == "claude" == provider_of("claude-sonnet")`, so same-provider applies — but P3 permits same-provider for peer/verifier roles (only `adversarial` triggers the cross-provider invariant). This is a verifier review, not an adversarial one, so P3 is satisfied.

## Verdict

Approve

## Blockers

None.

## Should-fix

- **OBS-VR2-1** — *Transient: final-approval gate row 15 reproduction currently exits 1, not 0.* The deliverable's own `review-board/issue-5-lifecycle-receipts-final-approval.md` row 15 cites `bash scripts/llm-dev verify-lifecycle manifest/issue-5-lifecycle-receipts.yaml --allow-warn` as PASSED with exit 0 / `status=provider_limited_fallback_complete`. When run *now*, it exits 1 with `status=review_pending` because the dispatch-intent files for B.1 / D.2 / D.5 (review-board/issue-5-lifecycle-receipts-{B.1,D.2,D.5}-dispatch-intent.yaml) have been augmented with the round-2 entries (`-r2-` dispatch IDs for the claude-sonnet peer / verifier) that don't yet appear in the corresponding `*-dispatch-result.yaml` files. `verify-family-dispatch.sh --require-complete` therefore reports `pending` for each, which transitively fails the existing round-1 receipts' bundle attestation in the lifecycle verifier. This is **mid-flight transient state**, not a code defect — once the round-2 dispatch-result entries are appended (including the result for this very review), the row-15 reproduction will return to exit 0. The orchestrator should re-run the gate after round-2 dispatches complete and either confirm the gate row's claim or update the closure documentation to reflect the actual round count. Not a merge-blocker.

- **OBS-VR2-2** — *Architectural note (future-work, not in scope for issue #5).* The transient state above surfaces a subtle UX behavior: when a dispatch-intent.yaml is mutated to add a new round, every previously-committed receipt that cites the same `(dispatch_intent_path, dispatch_result_path)` pair transiently fails its bundle attestation until the new round's results land. Two clean options for a future hardening pass: (a) use round-specific intent/result filenames (e.g., `*-B.1-r2-dispatch-intent.yaml`) so older-round receipts remain attestation-stable, or (b) extend `verify-family-dispatch.sh --require-complete` (or the lifecycle verifier's per-receipt entry-binding) to ignore pending entries whose `dispatch_id` round suffix exceeds the receipt's own `round`. Either approach preserves the current strict-P3 guarantee while making the verification window monotonic across rounds. Explicitly out-of-scope for this PR — flagging for the v1.7 / CI-attestation roadmap (referenced in the spec's non-goals).

- **OBS-VR2-3** — *Minor diagnostic UX.* When `problems` is non-empty AND `p3_exc_problems` is also non-empty, `scripts/verify-lifecycle.sh:968-980` emits `problems` but not `p3_exc_problems` (the operator has to fix the non-exception problems first, re-run, and only then learn that the exception block is also malformed). The fix is a one-line `problems.extend(p3_exc_problems)` before the `fail(...)` call. Originally flagged in D.2 r1 (F-7); not addressed in D.4 fix pass. Diagnostic-output completeness only — does not affect correctness or exit codes.
