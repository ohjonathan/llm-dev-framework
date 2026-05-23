---
id: v1-9-3-fallback-hash-binding-retro
deliverable_id: v1-9-3-fallback-hash-binding
type: retro
status: complete
date: 2026-05-23
target_release: v1.9.3
supersedes: v1-9-1-provider-limited-fallback-verifier-repair-retro
issues:
  - https://github.com/ohjonathan/llm-dev-framework/issues/28
  - https://github.com/ohjonathan/llm-dev-framework/pull/31
mode_label: framework lifecycle
author_family: claude
---

# v1.9.3 — Fallback Hash-Binding & Coverage (Retrospective)

## Context

[v1.9.1 PR #31](https://github.com/ohjonathan/llm-dev-framework/pull/31) introduced the receipt-category routing rule that addressed [issue #28](https://github.com/ohjonathan/llm-dev-framework/issues/28) at the lifecycle level. Adopter review on 2026-05-23 surfaced two findings the v1.9.1 D.5 verifier missed:

- **P1.** The new fallback branch only checked `dispatch_method` / `fallback_reason`; it did not bind the receipt's `prompt_sha256` / `output_artifact_sha256` / `output_artifact_path` to the matched dispatch-result entry. A mutated dispatch result still certified `provider_limited_fallback_complete`. Recreated the #28 failure shape in subtler form.
- **P2.** `verify-all.sh` did not exercise the new fallback path; the existing v1.8 fixture loop hard-coded `--skip-dispatch-verification`. The v1.9.1 retro item #1 named this exact gap, and the slice shipped without closing it — which is how P1 hid.

v1.9.1's D.6 certification was withdrawn ([PR #31 supersession comment](https://github.com/ohjonathan/llm-dev-framework/pull/31#issuecomment-4524133403)) and PR #31 converted to draft. v1.9.3 supersedes #31 in one bundled patch: carries v1.9.1's routing rule unchanged, adds the hash-binding (P1 fix), adds the verify-all coverage (P2 fix), plus closes two additional D.2 codex peer / adversarial findings that surfaced during v1.9.3's own D.2 (a missing-field bypass of the same class as the original P1).

## Lifecycle-backing inventory

| Phase | Artifact path | Author family |
| --- | --- | --- |
| 0 | [manifest/v1.9.3-fallback-hash-binding.yaml](../../manifest/v1.9.3-fallback-hash-binding.yaml) | claude |
| A | [docs/specs/v1.9.3-fallback-hash-binding-spec.md](../specs/v1.9.3-fallback-hash-binding-spec.md) | claude |
| C | [scripts/verify-lifecycle.sh](../../scripts/verify-lifecycle.sh) + [scripts/verify-all.sh](../../scripts/verify-all.sh) + [examples/v1_8-fallback-fixtures/_build_fixtures.py](../../examples/v1_8-fallback-fixtures/_build_fixtures.py) + live docs | claude |
| D.2 | [review-board/v1-9-3-fallback-hash-binding-D.2-codex-{peer,alignment,adversarial}.md](../../review-board/) | codex (3 roles); adversarial run was codex-prompt + operator-executed due to host classifier blocking `codex exec --dangerously-bypass-approvals-and-sandbox` |
| D.3 | [review-board/v1-9-3-fallback-hash-binding-D.3-verdict.md](../../review-board/v1-9-3-fallback-hash-binding-D.3-verdict.md) | claude (orchestrator-authored consolidation) |
| D.4 | [review-board/v1-9-3-fallback-hash-binding-D.4-fix-summary.md](../../review-board/v1-9-3-fallback-hash-binding-D.4-fix-summary.md) + verify-lifecycle.sh + _build_fixtures.py + manifest + live docs | claude |
| D.5 | [review-board/v1-9-3-fallback-hash-binding-D.5-claude-verifier.md](../../review-board/v1-9-3-fallback-hash-binding-D.5-claude-verifier.md) | claude (operator-judged) |
| E | this file | claude |

**Author family**: claude. **Mode label**: `framework lifecycle` with `merge_authority.mode: recommendation_only` (v1.9.0 / v1.9.1 precedent). Certification statement: `provider_limited_fallback_complete` — not strict-P3 certified because the D.5 verifier was operator-judged (claude same-family overlap) and codex / gemini / gpt verifier dispatch were not exercised on this host.

## Metrics

| Metric | Value |
| --- | --- |
| Phases executed | 0 → A → C → D.2 → D.3 → D.4 → D.5 → D.6 → E |
| Worker sessions | 1 (codex D.2 review, 3 lenses) + orchestrator (claude) for all other phases |
| Halts by class | 1 — codex adversarial dispatch blocked by host classifier; operator-executed reproduction with verdict authored from evidence (caveat recorded in D.2-codex-adversarial.md frontmatter) |
| Blockers raised in D.2 | 4 (F1-PEER + F1-ADV same root + F1-ALIGN + F2-ALIGN) |
| Should-fix raised in D.2 | 3 (F2-PEER + F3-PEER + F2-ADV) |
| Blockers closed by D.4 | 4 (F2-PEER closed organically by F1 fix) |
| Should-fix deferred to v1.9.3 | 2 (F3-PEER, F2-ADV) |
| Fix loops | 1 (D.4 once; verifier loop = 0) |
| Test deltas | +1 fixture (`manifest-v18-fallback-missing-artifact-sha.yaml`); existing v1.9.1 + first v1.9.3 fixture unchanged |
| Coverage delta | `verify-all.sh` gained `v1_9x_fallback_fixtures` loop covering 7 fixtures end-to-end without `--skip-dispatch-verification` (P2 fix) |
| Bugs caught by D.2 review | 4 blockers; without codex's review, the missing-field bypass would have shipped silently — exactly the v1.9.1 D.5 failure mode |

## What worked

- **D.5 ran the spec's reproduce-pre-fix protocol literally, not slice-defined gate commands.** That was the explicit lesson from the v1.9.1 retro: "the D.5 verifier ran the gate commands the slice defined, not the ones that would have probed dispatch binding." v1.9.3's D.5 reproduces vector (d) on the v1.9.1 tip (`4d5e49a`) to confirm EXIT=0 (bug) and on the D.4 HEAD to confirm EXIT=1 with `dispatch-entry-not-found`. Empirical proof beats narrative claims.
- **The v1.9.x_fallback_fixtures loop in `verify-all.sh` catches any future regression mechanically.** This was the v1.9.1 retro item #1 — adding the loop closes the silent-regression class that produced both #28 and the missing-field bypass. Now any drift surfaces in bundle conformance, not via adopter review.
- **Codex D.2 caught a P1-class bug the orchestrator missed.** The v1.9.3 first cut (Phase C) had the same shape of silent acceptance as v1.9.1 — `if r_X and e_X and r_X != e_X` short-circuits when `e_X` is `None`. Peer + adversarial lenses both surfaced it independently, with adversarial proving exploitability via vector (d). Without codex's review, the missing-field bypass would have shipped silently, repeating the v1.9.1 failure mode at v1.9.3.
- **Operator-executed codex adversarial worked as a fallback.** The host classifier blocked `codex exec --dangerously-bypass-approvals-and-sandbox`. Rather than skip the adversarial reproduction (which would have repeated v1.9.1's mistake), the orchestrator ran the literal commands and codex authored the verdict from the evidence. The caveat is declared in the verdict frontmatter and reflected in the manifest's `self_review_caveats`.

## What broke

1. **The v1.9.3 first cut (Phase C) had the same silent-acceptance shape as v1.9.1.** Root cause: I (the orchestrator) copied the strict-branch guard pattern verbatim (`if r_X and e_X and r_X != e_X`) without realizing it implicitly trusts the dispatch-result side to be present. The strict branch's invariant is "if any binding field is missing, the entry-not-found path catches it upstream." The fallback branch doesn't have that upstream guarantee — fallback entries may have partial fields. Mitigation: D.4 inverts the guard (`if r_X: if not e_X: dispatch-entry-not-found else if r_X != e_X: hash-mismatch`). Framework update: the v1.9.3 spec § 4 now spells out the binding logic with the missing-side handling explicit.

2. **Manifest cardinality_assertion greps for strings that don't exist in the implementation.** Root cause: when authoring Phase 0's manifest, I projected the new diagnostic name `fallback-dispatch-artifact-hash-mismatch` rather than checking what the spec § 4 actually mandated (reuse existing names per v1.9.1 D.2 F5). The grep returned 0 and the assertion silently failed its own cardinality check. Mitigation: D.4 updates the grep to `FALLBACK_STATUSES\|hash-binding for` — strings the implementation actually contains. Framework update: when authoring manifest assertions for a slice that explicitly reuses existing diagnostic names, grep for the implementation constants / comment phrases, not for projected names.

3. **Live-doc identifier typo (`v1.9.x_fallback_fixtures` vs `v1_9x_fallback_fixtures`).** Root cause: writing docs from memory of the bash array name rather than checking the literal. Mitigation: D.4 renames. Framework update: a future v1.10.0 candidate is a live-doc stale-phrase sweep (issue #27) that would catch this class of drift.

4. **Codex CLI's review subcommand doesn't accept custom prompts.** First-cut dispatch used `codex exec review --base main --sandbox workspace-write -o ... "<prompt>"`. Two failures: `--sandbox` is not a valid `review` subcommand flag (it's on the parent `codex exec`), and `--base <BRANCH>` is mutually exclusive with `[PROMPT]`. Working invocation: `codex exec -o ... "<prompt>"`. Framework update: the dispatch-family-review.sh wrapper's codex branch already uses `codex exec` (not `codex exec review`); future single-family review dispatches should follow that convention rather than reaching for the higher-level `review` subcommand.

## Surprises

- **The host classifier blocked `codex exec --dangerously-bypass-approvals-and-sandbox`, which is the framework's own canonical invocation.** `scripts/dispatch-family-review.sh:1507` uses that exact flag for codex non-interactive dispatch (necessary because codex's interactive approval prompts hang in background mode). The classifier reasonably reads it as a sandbox-escape risk; the framework reasonably needs it for non-interactive review. The operator-executed-reproduction + codex-authored-verdict workaround preserves D.2's intent (codex assesses the slice) without the classifier risk. Future framework consideration: document the `--dangerously-bypass-approvals-and-sandbox` requirement in the adopter onboarding so the classifier can be pre-allowlisted, OR build a shim that runs codex with narrower approvals.
- **Vector (d) (missing artifact_sha256) and vector (c) (extra wrong entry) both exposed lookup-ordering questions, but only (d) was exploitable.** (c) appends a wrong entry AFTER the correct one; first-match-wins means it's harmless. (d) removes the correct entry's hash; silent bypass becomes available. The lesson: "first-match-wins" is fragile but not exploitable as long as the matched entry is also hash-checked. After D.4, both vectors are safe (the matched entry must have a hash that agrees with the receipt). The v1.9.4 should-fix for (c) is defense-in-depth, not a blocker.
- **The v1.8 operator-judged-clean fixture intentionally diverges artifact paths between the covering receipt and the shared dispatch-result file.** That divergence broke my first attempt at making the covering-loop hash-binding unconditional. The right fix was to gate on `not skip_dispatch` — mirrors the rest of the dispatch-related tree's behavior, preserves v1.8 fixture semantics, and the P2 fix (verify-all loop without `--skip`) is what exercises the binding in CI.

## Token-fill friction

None. Templates 02, 07, 08, 15 were used as-is. No token substitution friction.

## Template gaps

- Template 08 (retro) and template 07 (final-approval-gate) don't have explicit guidance for "supersedes a previously withdrawn slice" framing. v1.9.3's D.6 and this retro had to invent the "Supersession of v1.9.1 PR #31" table format ad hoc. Documenting this in template 07 / 08 would help future patch slices that need to re-do work.

## Multi-family dispatch friction

- Author family is claude (operator). gpt family is harness-blocked on this host. codex was available and ran D.2 peer + alignment via `codex exec`; the adversarial reproduction was operator-executed and codex authored the verdict from evidence (caveat declared in [D.2-codex-adversarial frontmatter](../../review-board/v1-9-3-fallback-hash-binding-D.2-codex-adversarial.md)). gemini was not invoked. The v1.9.0 / v1.9.1 precedent (single-family `recommendation_only`) provided cover for using codex alone at D.2; re-adjudication for the codex single-family D.2 + claude self-D.5 overlap should re-run with gemini and/or gpt verifiers once their dispatch is unblocked.

## Verify-script accuracy

- `bash scripts/verify-all.sh` PASSED both pre-D.4 (with the missing-field bypass) and post-D.4 (with the fix). The new `v1_9x_fallback_fixtures` loop catches both the bypass and any future regression because it runs without `--skip-dispatch-verification` and includes the `manifest-v18-fallback-missing-artifact-sha.yaml` fixture. This is the v1.9.1 retro item #1 finally landed: any future change that re-introduces the silent-acceptance pattern fails the bundle conformance gate.

## Manifest ergonomics

- Manifest `cardinality_assertions` that grep the implementation for projected diagnostic names are brittle (see "What broke" #2). A future template/tooling improvement: a `cardinality_assertion` validator that runs each assertion against a known-good implementation and confirms it returns a non-zero match, surfacing dead assertions before they ship.

## Concrete v(N+1) recommendations (ranked)

1. **Address F3-PEER (lookup-order consistency) + F2-ADV (extra-entry precedence)** in v1.9.4. Both reduce to a shared `_match_dispatch_entry(result_entries, *, family, role, dispatch_id, prefer_hash=None)` helper that the expected-loop, covering-loop, and strict-loop call. Preferring entries that hash-match the receipt would close F2-ADV; consistent lookup ordering across all three would close F3-PEER.
2. **Framework-slice self-receipting (v1.9.4 candidate).** Adopter review post-merge (PR #34) surfaced that the slice's own `provider_limited_fallback_complete` certification is backed only by the manifest's `gate_prerequisites` (fixtures + cardinality + scope guards + verdict-presence + whitespace), not by a `lifecycle_receipt_inventory_path` on the slice's own manifest. `bash scripts/verify-lifecycle.sh manifest/v1.9.3-fallback-hash-binding.yaml --mode provider-limited-fallback` therefore exits non-zero with `status=review_pending`. This is consistent with v1.9.0, v1.9.1 PR #31, and v1.9.2 (model-restrictions) framework-slice precedent — none carries its own inventory. The D.6 gate now explicitly scopes the certification language to acknowledge this. The honest fix is a v1.9.4 patch that defines a `framework-slice-self-receipts` convention so a framework-slice manifest can ingest its own D.2/D.5 dispatch evidence and the verifier discharges `review_pending` natively.
3. **Address #26 (review-family chain-depth reporting)** in v1.10.0 (still deferred from v1.9.1 retro). v1.9.3's D.6 again declared "claude D.5 same-family + codex D.2 single-family = not strict-P3" narratively; a mechanical chain-depth report at D.6 would say it without prose.
4. **Address #27 (live-doc stale-phrase sweep)** in v1.10.0 (still deferred). Would have caught v1.9.3's `v1.9.x_fallback_fixtures` typo before D.2.
5. **Document the codex `--dangerously-bypass-approvals-and-sandbox` requirement** in the adopter onboarding doc so the host classifier can be pre-allowlisted, OR provide a wrapper script the classifier permits.
6. **Add a "supersedes" template section** to template 07 (final-approval-gate) and template 08 (retro) for slices that supersede a previously withdrawn slice. v1.9.3 invented the format ad hoc; codifying would help future patch slices. (Schema also needs a top-level `supersedes:` field — the v1.9.3 first cut tried to use it but the schema didn't accept it; that field was removed and the supersession is documented in comments + D.6 instead.)
7. **Schema additions queued for v1.9.4:** the schema-rejected fields that the v1.9.3 first cut tried to introduce — `supersedes:` (top-level), gate category `supersession`, and the `regression_guards` shape with `id/description/expect` — should be considered for the next schema bump. Either widen the schema and bump the enum, or document why each was rejected.

## Parallel-execution friction

The three D.2 codex reviews were dispatched in parallel via `run_in_background: true` and completed within a few minutes. The first two retries failed on bad CLI flags (`--sandbox` not valid for `codex exec review`); the second retry on `codex exec` (without `review` subcommand) succeeded for peer + alignment. The adversarial parallelism worked at the prompt-execution level even though the actual reproduction was operator-executed (codex authored from supplied evidence).

## Verification

- `python3 examples/v1_8-fallback-fixtures/_build_fixtures.py` — deterministic, no errors. Emits 7 v1.9.x fallback fixtures (1 positive + 4 v1.9.1 negatives + 2 v1.9.3 negatives).
- `bash scripts/verify-lifecycle.sh examples/v1_8-fallback-fixtures/manifest-v18-external-cli-fell-back-to-no-cli.yaml --mode provider-limited-fallback` → exit 0, `provider_limited_fallback_complete`. **This is the fix for #28.**
- `bash scripts/verify-lifecycle.sh examples/v1_8-fallback-fixtures/manifest-v18-external-cli-fell-back-to-no-cli.yaml --mode strict-p3 || echo REFUSED` → exit nonzero with `manifest_valid` (refuses certification).
- All 5 v1.9.x negative fixtures + the v1.9.3 D.4 missing-artifact-sha fixture fail with expected diagnostics.
- All existing v1.8 fixtures continue to pass / fail correctly under `LLM_DEV_TEST_FIXTURE=1 --skip-dispatch-verification`.
- `bash scripts/verify-all.sh` PASSED. The new `v1_9x_fallback_fixtures` loop runs end-to-end without `--skip-dispatch-verification`.
- `git diff --check` OK.
- Reproduce-pre-fix on vector (d) at `4d5e49a`: EXIT=0 (bug). Regression-post-fix at D.4 HEAD: EXIT=1 with `dispatch-entry-not-found` (fix). [Documented verbatim in D.5 verdict § "Reproduce-pre-fix (vector (d))".](../../review-board/v1-9-3-fallback-hash-binding-D.5-claude-verifier.md)

## Deferred follow-ups

- [#26](https://github.com/ohjonathan/llm-dev-framework/issues/26) (review-family chain-depth reporting) — DEFERRED to v1.10.0 (v1.9.1 retro item #2 + v1.9.4 retro item #2).
- [#27](https://github.com/ohjonathan/llm-dev-framework/issues/27) (live-doc stale-phrase sweep) — DEFERRED to v1.10.0 (v1.9.1 retro item #3 + v1.9.4 retro item #3).
- **F3-PEER** (lookup-order consistency) — DEFERRED to v1.9.4 with the shared `_match_dispatch_entry` helper refactor.
- **F2-ADV** (extra-entry precedence) — DEFERRED to v1.9.4 with the same refactor (the helper should prefer hash-matching entries).
- Refactor the v1.8 fixture's synthetic `fixture-dispatch-intent.yaml` / `fixture-dispatch-result.yaml` to satisfy both `verify-lifecycle.sh` and `verify-family-dispatch.sh` without `LLM_DEV_TEST_FIXTURE=1 --skip-dispatch-verification`. Out of scope for v1.9.3 (carried from v1.9.1 retro's deferred list).
- Re-run D.5 with gemini (or gpt when unblocked) for cross-family rigor. Re-adjudication queue item `ra-v193-claude-self-d5-verifier` documented in the manifest.
- Document the codex `--dangerously-bypass-approvals-and-sandbox` requirement so the host classifier can be pre-allowlisted (v(N+1) recommendation #5).
- **Framework-slice self-receipting** (v(N+1) recommendation #2) — define a `framework-slice-self-receipts` convention so a framework-slice manifest can carry its own `lifecycle_receipt_inventory_path` and the verifier discharges `review_pending` natively. Closes the gap surfaced by PR #34 adopter review where v1.9.3 (and v1.9.0 / v1.9.2 / v1.9.1) all exit non-zero with `status=review_pending` on their own manifests.
- **Schema bumps queued for v1.9.4** (v(N+1) recommendation #7): consider widening the deliverable-manifest schema to accept top-level `supersedes:`, a `supersession` gate category, and richer `regression_guards` shape (id/description/expect) — all rejected by the v1.9.3 schema during PR #34 review.
