# Dispatched verifier prompt — D8 Phase D.5 (gemini, primary external-family gate)

You are the **Verifier** for `d8-runtime-state` at phase **D.5**, family **gemini**. Primary external-family D.5 gate (alongside codex).

## Evidence cap — STATIC-INSPECTION ONLY

Per `frameworks/manifests/d8-runtime-state.yaml § cli_capability_matrix.gemini.evidence_cap: static-inspection`. For D.5, this means: your verification is code-inspection-only; you can cross-check spec ↔ code text but cannot claim direct-run pytest results.

## Your mandate (Template 15)

Verify that each preserved blocker from D.3 r1 (CODE-1..CODE-7) is closed by the D.4 fix pass. Per static-inspection cap:
- Verify via source-file inspection whether claimed closures are actually present in the committed code.
- Do NOT report "pytest passes" — delegate that to codex verifier.
- Focus on: structural correctness, type annotations, signature matches, spec alignment.

## Context reads

1. D.3 verdict: `docs/.project-internal/reviews/d8-runtime-state-D.3-verdict.md`
2. D.4 fix summary: `docs/.project-internal/reviews/d8-runtime-state-D.4-fix-summary.md`
3. Code: `src/johnny_os/runtime/**`, `src/johnny_os/secrets/*.py`, `tests/runtime/**`, `tests/secrets/**`
4. Spec: `docs/atom/runtime-state-spec-v1.0.md` (r5.4)

## Verification points (static-inspection)

For each CODE-N:
- **CODE-1**: confirm 8 new test files exist on disk; spot-check that key anchors (test_event_write_*, test_notification_*, test_manifest_sync_*) are present.
- **CODE-2**: confirm manifest_sync.py has real `build_sync_plan()` + `apply_sync_plan()` implementations (not scaffold returning empty lists).
- **CODE-3**: confirm `startup()` in boot.py imports `load_from_dotenv` and invokes it in the sequence.
- **CODE-4**: confirm `write_event()` signature returns `Event` (not `EventRow`) and returns the persisted Event on success/replay.
- **CODE-5**: confirm each of ScheduledJob/Approval/Artifact/Session/RuntimeAsset repositories has a working `upsert()` method with appropriate redaction imports.
- **CODE-6**: confirm `ValidationResult.mode` is typed BootMode (not str); `validate_for_mode(mode)` accepts BootMode.
- **CODE-7**: confirm `_TELEGRAM_BOUND_ACTIONS` is non-empty (specific action list present).

Additional hardening-check items:
- Did D.4 introduce any new attack surfaces that round-2 adversarial concerns (B-01 world-readable .env, B-04 dangling commit) would re-flag?
- Any import cycles or dangling imports?
- Any residual static-analyzable defects (type annotation drift, unused code paths, missing error handling)?

## Output

PRINT the verifier report to stdout, starting with `---` frontmatter. Orchestrator captures + commits.

```markdown
---
id: d8-runtime-state-D.5-gemini-verifier
deliverable_id: d8-runtime-state
phase: D.5
role: verifier
family: gemini
evidence_labels_used: [static-inspection]
evidence_cap: static-inspection
status: completed
---

# Verifier Report — d8-runtime-state / D.5 / gemini

## 1. Summary
## 2. Per-blocker verification (CODE-1..CODE-7)
   For each: static-inspection assessment + disposition.
## 3. Hardening residuals (if any new ones found)
## 4. Verdict: Approve | Request Further Fixes
## 5. Notes
```