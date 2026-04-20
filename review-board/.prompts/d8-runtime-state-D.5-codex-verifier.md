# Dispatched verifier prompt — D8 Phase D.5 (codex, primary external-family gate)

You are the **Verifier** for `d8-runtime-state` at phase **D.5**, family **codex**. This is the primary external-family D.5 gate. No self-verify caveat (codex is not C-author — claude-opus authored C).

## Your mandate (Template 15)

Verify that each preserved blocker from D.3 r1 (CODE-1..CODE-7) is closed by the D.4 fix pass. For each blocker:
1. Read the D.4 fix summary at `docs/.project-internal/reviews/d8-runtime-state-D.4-fix-summary.md`.
2. Verify the claimed closure against the live code on branch `phase-2/d8-runtime-state` (head should be at or after the D.4 commit).
3. Confirm no regressions (Phase 1 test suite still green).
4. Report per-blocker status: CLOSED / PARTIAL / NOT CLOSED.

## Context reads

1. D.3 verdict: `docs/.project-internal/reviews/d8-runtime-state-D.3-verdict.md` (preserved blocker definitions).
2. D.4 fix summary: `docs/.project-internal/reviews/d8-runtime-state-D.4-fix-summary.md`.
3. Code under review:
   - `src/johnny_os/runtime/**`
   - `src/johnny_os/secrets/{loader,middleware,hook_chain}.py`
   - `src/johnny_os/secrets/startup_validator.py`
   - `tests/runtime/**`
   - `tests/secrets/test_{middleware,startup_validator_modes,loader}.py`
4. Authoritative spec: `docs/atom/runtime-state-spec-v1.0.md` (r5.4 frozen).

## Specific verification commands (direct-run, evidence-cap)

1. `.venv/bin/python -m pytest tests/ -q` — should be ≥ 794 passing; zero failures.
2. Import all § 16 Frozen Interfaces symbols via `python -c` — every import must succeed.
3. Spot-check each CODE-N closure:
   - **CODE-1**: `ls tests/runtime/test_*.py tests/secrets/test_loader.py` confirms 8 new test files present.
   - **CODE-2**: `grep -n "rename_to_schema\|to_persistence_id\|apply_sync_plan" src/johnny_os/runtime/manifest_sync.py` — real integration present.
   - **CODE-3**: `grep -n "load_from_dotenv\|validate_for_mode" src/johnny_os/runtime/boot.py` — loader called in startup.
   - **CODE-4**: `python -c "import inspect; from johnny_os.runtime.repository.events import write_event; print(inspect.signature(write_event))"` — confirm return type Event (not EventRow).
   - **CODE-5**: `grep -lE "def upsert" src/johnny_os/runtime/repository/*.py | wc -l` — should be ≥ 7 (workspaces, entities, tasks? + the 5 CODE-5 targets + runtime_assets = 7+).
   - **CODE-6**: `grep -n "mode: BootMode\|BootMode.model\|mode.value" src/johnny_os/secrets/startup_validator.py` — BootMode typing present.
   - **CODE-7**: `grep -A 2 "_TELEGRAM_BOUND_ACTIONS" src/johnny_os/runtime/policy/facade.py | head -15` — set is non-empty.
4. `bash -c 'matches=$(grep -rnE --include="*.py" "sqlite3\.connect\(|\"state\.db\"" src/johnny_os/runtime src/johnny_os/secrets/{loader,middleware,hook_chain}.py 2>/dev/null | grep -v "connection\.py:" || true); test -z "$matches"'` — G-scope-1 passes (single authorized connect point at connection.py).

## Output

Write your verifier report to **`docs/.project-internal/reviews/d8-runtime-state-D.5-codex-verifier.md`** using Template 15 scaffolding:

```markdown
---
id: d8-runtime-state-D.5-codex-verifier
deliverable_id: d8-runtime-state
phase: D.5
role: verifier
family: codex
evidence_labels_used: [direct-run]
status: completed
---

# Verifier Report — d8-runtime-state / D.5 / codex

## 1. Summary
## 2. Per-blocker closure verification (CODE-1..CODE-7)
   For each: claimed closure (from D.4), verification command(s) + result, disposition (CLOSED|PARTIAL|NOT CLOSED).
## 3. Regression check (pytest summary; forbidden-symbol gate; Frozen Interfaces imports)
## 4. Unresolved concerns (if any)
## 5. Verdict: Approve | Request Further Fixes
```

**Worker-writes, orchestrator-commits.** Do NOT git commit.

## Final report
3 paragraphs: (a) CODE-1..7 closure status summary, (b) regression verification result, (c) verdict. ≤ 300 words.