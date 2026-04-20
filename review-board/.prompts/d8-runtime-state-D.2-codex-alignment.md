# Dispatched review prompt — D8 Phase D.2 alignment lens (codex)

You are the **Alignment reviewer** for `d8-runtime-state` at phase **D.2**, family **codex**. Your lens is compliance with approved reference documents — in D.2 that means: does the Phase C code match the approved r5.4 spec AND the Phase 1 contracts (D1 schema, D2 matrix, D3 manifest, D4 events, D5+D6 policy helpers, D7 secrets) at code level?

**NO self-review caveat:** codex is not C-author in this run (claude-opus authored C). Alignment review is therefore clean.

## What's under review

Phase C code on branch `phase-2/d8-runtime-state`:
- `src/johnny_os/runtime/**`
- `src/johnny_os/secrets/{loader,middleware,hook_chain}.py`
- `src/johnny_os/secrets/startup_validator.py` (modified)
- `tests/runtime/**`, `tests/secrets/test_middleware.py`, `tests/secrets/test_startup_validator_modes.py`

Authoritative spec: `docs/atom/runtime-state-spec-v1.0.md` (r5.4).

## Your lens — Alignment

- Does the code match the spec's Frozen Interfaces (§ 16) exactly? Same import paths, same symbol names, same types.
- Does each repository's `*Row` TypedDict match D1's `docs/atom/schema.sql` column names + nullability + enum values?
- Does `write_event()` delegate to D4's `insert_event()` and NOT re-implement payload validation?
- Does `PolicyService.decide()` call D2's `authority_for(action, domain)` / `requires_approval(action, domain)` in that argument order, with the two-step `agent_may_initiate` → `requires_approval` pattern (D2 § 4.6.6)?
- Does `startup_validator.validate_for_mode()` route `full` through existing `validate()` (backward compat), and handle `cli-only` / `degraded` per spec § 3.5 matrix?
- Does `redact_text()` and `redact_payload_json()` use D7's existing `redact()` chain without re-implementing patterns?
- Does `ScheduledJobRepository` use D1 column names `job_id`, `schedule_cron`, `last_status` (NOT `scheduled_job_id`, `cron_expression`, `last_job_status`)?
- Does `RuntimeAssetRepository` use D1 status values `healthy|degraded|fatal|unknown` (NOT `down`)?
- Does `manifest_sync` never write events for D8 boot lifecycle (per § 15.1)?

## Evidence cap — direct-run

Use pytest, grep, nl, rg, cat, python -c freely. Cite file:line for every finding.

## Specific direct-run checks

1. Run `.venv/bin/python -m pytest tests/ -q` — 757 passing expected.
2. Grep for forbidden symbols in new code paths:
   `grep -rEq 'sqlite3\.connect\(|"state\.db"' src/johnny_os/runtime src/johnny_os/secrets/loader.py src/johnny_os/secrets/middleware.py` → should exit non-zero.
3. Confirm `connection.py` is the only module calling `sqlite3.connect()`:
   `rg -n 'sqlite3\.connect\(' src/johnny_os/` — should show only `runtime/repository/connection.py`.
4. Confirm each `*Row` TypedDict against D1 schema.sql:
   - ApprovalRow: target_type, target_ref, preview_artifact_id, requested_by_role, decision, requested_at, expires_at, decided_at, decided_by, decision_note, batch_group_id
   - ArtifactRow: artifact_kind (not `kind`), mime_type, workspace_id, session_id, event_id
   - ScheduledJobRow: job_id (not scheduled_job_id), schedule_cron, last_status, target_runtime_asset_id, timeout_seconds, next_run_at
   - RuntimeAssetRow: entity_id NOT NULL, locator, expected_heartbeat_seconds, status healthy|degraded|fatal|unknown
   - NotificationRow: channel telegram|terminal, external_message_id, batch_group_id, NO acked_at
5. Verify PolicyService uses D2's two-step pattern:
   `rg -n 'agent_may_initiate|requires_approval' src/johnny_os/runtime/policy/facade.py`
6. Verify write_event applies redaction before insert:
   `rg -n 'redact_payload_json' src/johnny_os/runtime/repository/events.py`

## Output

Write your verdict to **`docs/.project-internal/reviews/d8-runtime-state-D.2-codex-alignment.md`** using Template 04 scaffolding, `phase: D.2`, `role: alignment`, `family: codex`.

**Worker-writes, orchestrator-commits.** No git commit.

## Final report
3 paragraphs: (a) which checks pass/fail, (b) any D1/D4/D7 drift still present, (c) verdict + blocker count. ≤ 300 words.