# Dispatched review prompt — D8 Phase D.2 peer lens (claude-sonnet formal peer of record)

You are the **Peer reviewer** for `d8-runtime-state` at phase **D.2**, family **claude-sonnet**. This is the **formal peer of record** — sibling-variant independence from the claude-opus Phase A+C author.

## What's under review

**Phase C code** implementing the approved D8 spec. Branch: `phase-2/d8-runtime-state`. Head commit should be recent (post-`11e003d`).

**Code surfaces to review:**
- `src/johnny_os/runtime/` — entire new package (boot, identity, status, manifest_sync, policy/*, repository/*)
- `src/johnny_os/secrets/loader.py` — NEW
- `src/johnny_os/secrets/middleware.py` — NEW
- `src/johnny_os/secrets/hook_chain.py` — NEW
- `src/johnny_os/secrets/startup_validator.py` — MODIFIED (mode-aware; added `validate_for_mode`, `ValidationResult`, `FULL_MODE_REQUIRED_KEYS` rename with `ALWAYS_REQUIRED_KEYS` deprecated alias)
- `tests/runtime/` — new test modules
- `tests/secrets/test_middleware.py`, `tests/secrets/test_startup_validator_modes.py` — new

**Authoritative spec:** `docs/atom/runtime-state-spec-v1.0.md` (r5.4, frozen at B.3 r5 Approve).

## Your lens — Peer (Template 03)

Quality, completeness, design, clarity, implementability, test-strategy completeness. NOT alignment (that's codex), NOT adversarial (that's gemini), NOT scope-gate enforcement (mechanical gates).

Specifically for D.2 (code phase):
- Does the code match the spec's Frozen Interfaces (§ 16) exactly? Check imports, method signatures, parameter names, return types.
- Is the code readable, maintainable, and implementable without extra questions?
- Is test coverage adequate for the shipped surfaces? (Some repositories have stub upserts and minimal tests — flag as appropriate.)
- Are the § 18 test anchors actually present as named tests? Spot-check.
- Are docstrings adequate and do they reference the spec section they implement?

## Evidence cap

direct-run. You may `pytest`, `grep`, `git log`, `git show`, `cat` freely. Blockers require direct-run evidence with file:line citations.

## Specific direct-run checks you should perform

1. `.venv/bin/python -m pytest tests/runtime/ tests/secrets/test_middleware.py tests/secrets/test_startup_validator_modes.py -v` — should be 38 passing.
2. `.venv/bin/python -m pytest tests/ -q` — full regression should be 757 passing.
3. Import the Frozen Interfaces listed in § 16 of the spec and confirm they're all reachable:
   ```python
   from johnny_os.runtime.boot import BootMode, RuntimeStatus, startup, determine_boot_mode, InvalidBootModeError
   from johnny_os.runtime.status import RuntimeStatusService
   from johnny_os.runtime.policy import PolicyService, Actor, PolicyContext, Decision, UnknownActionError
   from johnny_os.runtime.identity import ManifestId, PersistenceId, to_persistence_id, to_manifest_id, record_alias, IdentityError, AmbiguousAliasError
   from johnny_os.runtime.repository.connection import open_connection, transaction, get_db_path, build_upsert_sql, RuntimeConnectionError, MissingIdError, NotFoundError
   from johnny_os.runtime.repository.workspaces import WorkspaceRepository, WorkspaceRow
   from johnny_os.runtime.repository.entities import EntityRepository, EntityRow
   from johnny_os.runtime.repository.tasks import TaskRepository, TaskRow
   from johnny_os.runtime.repository.sessions import SessionRepository, SessionRow
   from johnny_os.runtime.repository.events import EventRepository, EventRow, write_event, EventReplayMismatchError
   from johnny_os.runtime.repository.approvals import ApprovalRepository, ApprovalRow
   from johnny_os.runtime.repository.notifications import NotificationService, NotificationRow, InvalidNotificationTransitionError
   from johnny_os.runtime.repository.artifacts import ArtifactRepository, ArtifactRow, ArtifactChunk, ARTIFACT_READ_DEFAULT_CHUNK_BYTES, ARTIFACT_READ_MAX_CHUNK_BYTES
   from johnny_os.runtime.repository.scheduled_jobs import ScheduledJobRepository, ScheduledJobRow
   from johnny_os.runtime.repository.runtime_assets import RuntimeAssetRepository, RuntimeAssetRow
   from johnny_os.runtime.manifest_sync import build_sync_plan, apply_sync_plan, SyncPlan, SyncWarning, InvalidManifestSyncError
   from johnny_os.secrets.loader import load_from_dotenv
   from johnny_os.secrets.middleware import default_redaction_chain, redact_payload_json, redact_text, compose_middleware
   from johnny_os.secrets.hook_chain import HookChain
   from johnny_os.secrets.startup_validator import ValidationResult, StartupValidator, FULL_MODE_REQUIRED_KEYS
   ```
   Any ImportError is a blocker.
4. Smoke-check the Phase C cardinality gate:
   `ls src/johnny_os/runtime/repository/*.py | grep -vE '__init__|connection|schema_extensions' | wc -l` — should be ≥ 10.
5. Forbidden-symbol gate:
   `grep -rEq 'sqlite3\.connect\(|"state\.db"' src/johnny_os/runtime src/johnny_os/secrets/loader.py src/johnny_os/secrets/middleware.py` — should return non-zero (no matches).

## Known Phase C scope gaps (NOT blockers — disclosed)

- `manifest_sync.py` is a scaffold (Phase C v1.0 stub; full field polish deferred to D.4).
- Some repositories (tasks, sessions, approvals, notifications beyond create/mark_*, scheduled_jobs, runtime_assets) have get/list only; their upsert methods are not implemented in v1.0.
- `DefaultNotificationService.list_for_actor` uses a simplified filter (no join to resolve actor_id); v1.0 limitation.

Treat these as known should-fix for D.4 or later, not as D.2 blockers.

## Output

Write your verdict to **`docs/.project-internal/reviews/d8-runtime-state-D.2-claude-sonnet-peer.md`** using Template 03 scaffolding, `phase: D.2`, `role: peer`, `family: claude-sonnet`.

**Worker-writes, orchestrator-commits.** Write the file; do NOT git commit.

## Final report
3 paragraphs: (a) import/test/gate smoke checks pass? (b) design + clarity + test-strategy assessment, (c) verdict (Approve / Needs Fixes / Re-scope) and blocker count. ≤ 300 words.