# D.2 Schema/DDL Correctness Review (adversarial) — v2-wave0-l1-readj (W0-L1 + W0-L4)

You are the **codex adversarial** D.2 reviewer. Author family = anthropic (EXCLUDED).

This is a **D.2 line-level correctness audit** of the FROZEN schema/DDL itself (strict-P3
re-adjudication for CERTIFICATION; the contracts were merged in Wave 0 / PR #106 under a codex-only
recommendation-only board). The frozen files are byte-unchanged vs origin/main — EXPECTED and
CORRECT; do NOT propose edits. Attack the schema/DDL as written: find a correctness hole the
codex-only Wave-0 board missed.

FILES UNDER REVIEW:
- `manifest/run-state.schema.yaml` (W0-L1 schema — draft-07 authority)
- `manifest/run-state.ddl.sql` (W0-L1 DDL — STRICT SQLite backstop)
- `manifest/lifecycle-receipt-inventory.schema.yaml` — the `route_resolution_sha256` field (W0-L4)
SPECS: `docs/v2/specs/v2-wave0-l1-run-state-contract-spec.md` (§3.1 event matrix, §4.1 preimage, §6
STRICT/JSON-text), `docs/v2/specs/v2-wave0-l4-receipt-resolution-binding-spec.md`.

CORRECTNESS CHECKLIST (try to break each):
1. **STRICT typing**: every `CREATE TABLE … STRICT`; `sequence` is `INTEGER NOT NULL` + `CHECK(... >= 0)`;
   no float/text sneaks into an integer column.
2. **NOT NULL text PKs**: `run_id`, `dispatch_id`, `attempt_id`, `route_resolution_sha256` are
   explicitly `NOT NULL` (non-integer PKs accept NULL otherwise).
3. **Composite FK spine + NULL-skip CHECKs**: `attempt_id IS NULL OR dispatch_id IS NOT NULL`;
   `route_resolution_id IS NULL OR (dispatch_id IS NOT NULL AND attempt_id IS NOT NULL)`; UNIQUE
   tuples at each level — verify a cross-run child tuple is structurally rejected.
4. **Event-type→required-field matrix** (DDL CHECKs vs spec §3.1): `route_resolved` requires the full
   spine; `attempt_*` require dispatch_id+attempt_id; `dispatch_created` requires dispatch_id;
   `operator_decision` requires its payload NOT NULL. Find any event type the matrix lets through
   under-specified.
5. **Hash shape**: `^sha256:[0-9a-f]{64}$` pattern in the YAML schema; the DDL GLOB backstop matches.
6. **L4 `route_resolution_sha256`**: correct pattern; the dangling-hash policy is accept-but-warn
   (never a hard schema failure, never restamped — SC-7); co-dependence rules (e.g.
   coverage_manifest_sha256 ↔ path) sound.
7. **Two-ledger wall**: zero `evidence_trust_tier` keys; `additionalProperties: false` on nested
   objects so a tier key can't validate.

KNOWN already-adjudicated residuals (NOT new blockers — do not re-raise): content↔hash binding +
append-only UPDATE/DELETE blocking are Wave-1 runtime triggers by design (declarative-DDL boundary);
the JSON-text blobs (`execution_policy`, `capability_record_ref`, `operator_decision`) are opaque
TEXT to SQL — the engine-layer scan for embedded tier/secret keys is a Wave-1 responsibility; the raw
external-`sqlite3.connect` bypass is an accepted limitation.

You MAY inspect files / run git. Emit a verdict-shaped artifact: YAML frontmatter (`phase: D.2`,
`role: adversarial`, `family: codex`, `deliverable_id: v2-wave0-l1-readj`, `status: completed`), H1
title, a findings table (each finding: id, location file:line, severity, authority), then a
`## Verdict` heading whose first non-blank line is exactly `Approve` (the schema/DDL is correct and
only the known residuals remain) or `Request changes` (a GENUINE new correctness blocker — a contract
re-open; give id + file:line + authority + required action).
