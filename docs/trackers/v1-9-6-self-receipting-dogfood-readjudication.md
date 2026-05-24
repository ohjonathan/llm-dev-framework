---
id: v1-9-6-self-receipting-dogfood-readjudication-tracker
deliverable_id: v1-9-6-self-receipting-dogfood-readjudication
type: log
date: 2026-05-23
target_release: v1.9.6
---

# v1.9.6 — Self-Receipting Dogfood Re-Adjudication Tracker

| phase | owner   | status   | artifact | evidence | timestamp |
| ----- | ------- | -------- | -------- | -------- | --------- |
| 0     | claude  | complete | [manifest/v1.9.6-self-receipting-dogfood-readjudication.yaml](../../manifest/v1.9.6-self-receipting-dogfood-readjudication.yaml) | branch `slice/v1.9.6-self-receipting-dogfood-readjudication` cut from `main @ 8a2b28e`; manifest stamps `manifest_version: "1.9.6"` | 2026-05-23 |
| A     | claude  | complete | [docs/specs/v1.9.6-self-receipting-dogfood-readjudication-spec.md](../specs/v1.9.6-self-receipting-dogfood-readjudication-spec.md) | 6 Phase A answers recorded verbatim; provider-equality decision + Gemini probe evidence captured | 2026-05-23 |
| C.1   | claude  | complete | scripts/verify-lifecycle.sh | re-adjudication rule widened to provider-equality at line 3206 via `same_provider()`; version-gated on `_ver_tuple(manifest_version) >= (1, 9, 6)`; diagnostic wording updated | 2026-05-23 |
| C.2   | claude  | complete | manifest/deliverable-manifest.schema.yaml | `manifest_version` enum bumped to include `"1.9.6"`; descriptive comment block added | 2026-05-23 |
| C.3   | claude  | complete | [examples/v1_9_6-self-receipting-dogfood-fixtures/](../../examples/v1_9_6-self-receipting-dogfood-fixtures/) | 3 manifests + 3 receipt inventories + per-receipt dispatch pairs + artifacts/; `python3 _build_fixtures.py` deterministic | 2026-05-23 |
| C.4   | claude  | complete | scripts/verify-all.sh | v1.9.6 fixture loop added; all 3 fixtures green; v1.9.5 fixtures regression-clean | 2026-05-23 |
| C.5   | claude  | complete | docs/specs/v1.9.6-self-receipting-dogfood-readjudication-spec.md § 4 | frontmatter contract clarification (deliverable_id + phase validated; role + author_family intentionally not re-validated on artifact frontmatter) | 2026-05-23 |
| Rerun | gemini-3.1-pro-preview | TBD | [review-board/v1-9-5-framework-slice-self-receipting-D.5-gemini-verifier-rerun-v1.9.6.md](../../review-board/v1-9-5-framework-slice-self-receipting-D.5-gemini-verifier-rerun-v1.9.6.md) | cross-family rerun of v1.9.5 D.5; closes `ra-v195-claude-self-d5-verifier` if approved | 2026-05-23 |
| D.2   | codex (operator-executed) | TBD | review-board/v1-9-6-self-receipting-dogfood-readjudication-D.2-codex-{peer,alignment,adversarial}.md | three operator-executed codex lenses (host classifier carry-forward) | 2026-05-23 |
| D.3   | claude | TBD | review-board/v1-9-6-self-receipting-dogfood-readjudication-D.3-verdict.md | canonical verdict consolidating D.2 findings | 2026-05-23 |
| D.5   | gemini-3.1-pro-preview | TBD | review-board/v1-9-6-self-receipting-dogfood-readjudication-D.5-gemini-verifier.md | cross-family verifier for v1.9.6 lifecycle (preferred over fallback claude D.5) | 2026-05-23 |
| D.6   | claude | TBD | review-board/v1-9-6-self-receipting-dogfood-readjudication-D.6-orchestrator-gate.md | certification_statement; v1.9.5 caveat closure declaration | 2026-05-23 |
| E     | claude | TBD | docs/retros/v1-9-6-self-receipting-dogfood-readjudication-retro.md | retro with Concrete v(N+1) recommendations + Deferred v1.9.7 candidates | 2026-05-23 |
