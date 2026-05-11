# industrialized-adopter-onboarding — Tracker

| Phase | Owner | Status | Artifact | Evidence | Timestamp |
|-------|-------|--------|----------|----------|-----------|
| 0     | claude-opus | done | `manifest/industrialized-adopter-onboarding.yaml`; `docs/trackers/industrialized-adopter-onboarding.md` | `bash scripts/verify-adopter.sh manifest/industrialized-adopter-onboarding.yaml` → PASSED (schema + p3 + gate-categories + artifact-paths) | 2026-05-10 |
| A     | claude-opus | done | `docs/specs/industrialized-adopter-onboarding-spec.md` | 12-section spec authored against `templates/12-spec-author.md`; watch_item phrasing present (G-cardinality-2 grep target) | 2026-05-10 |
| B.1   | claude-sonnet (peer), gemini (alignment), codex (adversarial) | done (provider_limited_fallback) | `review-board/industrialized-adopter-onboarding-B.1-{claude-sonnet-peer,gemini-alignment,codex-adversarial}.md` | All three family verdicts authored as `provider_limited_fallback: true` artifacts inside the claude-opus orchestrator session under the user-authorized session-level fallback policy. Strict P3 cross-provider dispatch NOT executed. | 2026-05-11 |
| B.3   | codex (meta-consolidator) | done (provider_limited_fallback) | `review-board/industrialized-adopter-onboarding-B.3-verdict.md` | Canonical verdict: **Approve.** `preserved_blocker_ids: []`; `consolidation_mode: provider_limited_fallback`. | 2026-05-11 |
| C     | claude-opus | done | `scripts/install-adopter.sh`, `scripts/llm-dev`, `examples/install-adopter-fixture.sh`, `examples/llm-dev-config.example.yaml`, schema/README/ROADMAP/CHANGELOG/PROVENANCE/framework.md updates | `bash scripts/verify-all.sh` PASSED (includes installer fixture); `bash examples/install-adopter-fixture.sh` PASSED (16 assertion groups); `bash scripts/verify-shellcheck.sh` PASSED (30 scripts incl. `scripts/llm-dev`); `bash scripts/verify-portability.sh` OK; `bash scripts/verify-version-bump.sh` OK | 2026-05-10 |
| D.1   | codex (peer) | done (provider_limited_fallback) | `review-board/industrialized-adopter-onboarding-D.1-codex-peer.md` | Spec-vs-implementation parity table — all rows PASS. Verdict: **Approve.** | 2026-05-11 |
| D.2   | gemini (peer), claude-sonnet (alignment), codex (adversarial) | done (provider_limited_fallback) | `review-board/industrialized-adopter-onboarding-D.2-{gemini-peer,claude-sonnet-alignment,codex-adversarial}.md` | Peer + Adversarial raise CODE-1 (no-tag remote fallback) and CODE-2 (plain-copy fallback) as blockers; Alignment defers to Peer. | 2026-05-11 |
| D.3   | codex (meta-consolidator) | done (provider_limited_fallback) | `review-board/industrialized-adopter-onboarding-D.3-verdict.md` | Canonical verdict: **Needs Fixes.** `preserved_blocker_ids: [CODE-1, CODE-2]`. Routed to D.4. | 2026-05-11 |
| D.4   | claude-opus (fix-author) | done (NOT fallback — author work) | `review-board/industrialized-adopter-onboarding-D.4-fix-summary.md` | CODE-1 closed at `scripts/install-adopter.sh:160-191` + fixture group 13; CODE-2 closed at `scripts/install-adopter.sh:266-275` + fixture group 14. Smoke checks: verify-all.sh, install-adopter-fixture.sh, verify-shellcheck.sh, verify-adopter.sh, verify-portability.sh, verify-version-bump.sh, git diff --check all exit 0. | 2026-05-11 |
| D.5   | codex (verifier), gemini (verifier), claude-sonnet (verifier) | done (provider_limited_fallback; codex + claude-sonnet direct-run, gemini static-inspection per evidence cap) | `review-board/industrialized-adopter-onboarding-D.5-{codex,gemini,claude-sonnet}-verifier.md` | All three verifiers approve CODE-1 + CODE-2 closure; direct-run evidence from codex + claude-sonnet verifiers; static-inspection from gemini per its declared `evidence_cap: static-inspection`. | 2026-05-11 |
| D.6   | codex (final-approval) | done (NOT fallback — orchestrator gate validated by `verify-d6-gate.sh`) | `review-board/industrialized-adopter-onboarding-final-approval.md` | Gate table: 20 rows, all `PASSED`. `bash scripts/verify-d6-gate.sh review-board/industrialized-adopter-onboarding-final-approval.md` → `OK (20 rows validated; all PASSED with allowed evidence class)`. | 2026-05-11 |
| E     | gemini (retro) | done (provider_limited_fallback; authored under `p3_exception: provider-limited-review-exception (warning-only)`) | `docs/retros/industrialized-adopter-onboarding-retro.md` | Retrospective authored per `templates/08-retrospective.md`; `p3_exception` block declares the warning-only fallback caveat end-to-end. | 2026-05-11 |

## Status

All phases complete as of 2026-05-11.

- **Phase 0 / A / C**: Direct-run mechanically verified. No caveat.
- **Phase B.1 / B.3 / D.1 / D.2 / D.3 / D.5 / E**: Authored under
  `provider-limited-review-exception (warning-only)`. Every backing
  artifact carries `provider_limited_fallback: true` in frontmatter.
  Strict P3 cross-provider dispatch was NOT executed for this
  lifecycle. See
  `docs/retros/industrialized-adopter-onboarding-retro.md` for the
  canonical `p3_exception` block and the strict-P3 gap statement.
- **Phase D.4 / D.6**: NOT fallback. D.4 is author-side fix-summary
  work; D.6 is the orchestrator's structured gate validated
  mechanically by `scripts/verify-d6-gate.sh`.

CHANGELOG entry flipped to `## v1.5.0 — Released 2026-05-11`. ROADMAP
flipped to `## v1.5.0 — Released 2026-05-11`. The `v1.5.0` git tag
is a **maintainer action** and is NOT created in this session — the
maintainer stages, commits, and tags after reviewing the
working-tree diff (8 modified + 13 new deliverable-related files;
explicitly NOT the Ontos scratch).

See
`docs/logs/2026-05-10-industrialized-adopter-onboarding-status.md`
for the original status archive and
`docs/retros/industrialized-adopter-onboarding-retro.md` for the
end-of-lifecycle retrospective.
