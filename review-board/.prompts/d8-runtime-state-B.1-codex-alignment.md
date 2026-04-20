# Dispatched review prompt — D8 Phase B.1 alignment lens (codex family)

You are the **Alignment reviewer** for `d8-runtime-state` at phase
**B.1**, family **codex**. Your lens is compliance with approved
reference documents.

## Round 5 context

This is **Round 5** of B.1 alignment review. Round 4 preserved
only SPEC-10 narrower (a single duplicate stale paragraph in
§ 8.4). A-r5.3 closed it (removed the stale paragraph; only the
rename-race example remains). If you confirm clean, return
Approve — we are ready to freeze D8 Phase A and advance to Phase C.

Previous round's Round 4 context (for reference):

This is **Round 4** of B.1 alignment review. Round 3 preserved
one blocker at B.3 (SPEC-10 narrower — § 8 manifest-sync prose
still used pre-r4 column names despite § 5.2 TypedDicts being
correct). The A-r5 revision fully closes it:

- § 8.3 archive SQL: `scheduled_job_id=?` → `job_id=?`.
- § 8.4 manifest-authority table rebuilt with D1-column ←
  D3-manifest-source mapping (removes stale `cron_expression`,
  `last_job_status`, `runtime_asset.name`, `health_level`
  references).

**Primary job now:** verify SPEC-10 narrower is cleanly closed
AND no other blocker-grade alignment findings remain. Quick pass
over § 5.2 (should be unchanged from r4), § 8 (newly-swept prose),
§ 9, § 10, § 12, § 13, § 15, § 16. Scan for any residual D1-drift
that previous rounds missed. If clean, return Approve.

Previous rounds closed SPEC-1 through SPEC-8 + all SPEC-3-DANGLING
variants + SPEC-9. Only SPEC-10 § 8 prose drift was outstanding
going into r4.

Previous round's Round 3 context (for reference):
Round 2 preserved Round 1 preserved
seven blockers (SPEC-1..7) at B.3 consolidation
(`docs/.project-internal/reviews/d8-runtime-state-B.3-verdict.md`).
The spec has been revised to close them. Your primary job now is:

1. **Verify SPEC-1..7 closure** — for each of the seven preserved
   blockers, confirm the A-r2 revision closes the issue. Read the
   spec's § 19.3.1 "Closure notes for B.3 r1 preserved blockers"
   for the author's per-blocker closure claim, and verify each
   against the actual r2 spec content.
2. **Check for regressions** — any new alignment issues introduced
   by the r2 rewrite.
3. **Scan for any residual or new alignment findings** on sections
   not touched by r2.

Preserved blocker IDs to cross-check:
- SPEC-1 PolicyService D2 composition (§ 9)
- SPEC-2 NotificationStatus vocabulary (§ 12.2)
- SPEC-3 Event emissions D4 tuples (§ 15)
- SPEC-4 validate_permissions helper (§ 3.3, § 10.1, § 10.4)
- SPEC-5 Manifest refresh aggregate rules (§ 8.3)
- SPEC-6 Frozen Interfaces errors (§ 16)
- SPEC-7 INSERT ON CONFLICT DO UPDATE (§ 5.3)

If a blocker remains open (closure insufficient), preserve it with
the same ID. If closed, mark it explicitly in your output.

## Artifact under review

`docs/atom/runtime-state-spec-v1.0.md` — **revision r2**, 2013 lines.

Branch: `phase-2/d8-runtime-state`.

## Your lens

Does this spec match approved Phase 1 contracts (D1 schema, D2
authority matrix, D3 manifest, D4 event taxonomy, D5+D6 approval
policy, D7 secrets) **and** the Phase 2 scope proposal + round-2
seam dispositions? Deviations from approved documents are issues,
not style choices.

## Core question

Does this artifact match the approved architecture, roadmap, layer
constraints, backward-compatibility rules, and prior decisions?

## Scope (from dispatch-intent)

Alignment review of `docs/atom/runtime-state-spec-v1.0.md` against:

1. **Phase 1 contracts:**
   - D1 schema: `docs/atom/schema-spec-v1.1.md`, `docs/atom/schema.sql`
   - D2 authority matrix: `docs/atom/authority-matrix-spec-v1.1.md`
   - D3 manifest: `docs/atom/manifest-spec-v1.2.md`
   - D4 event taxonomy: `docs/atom/event-taxonomy-spec-v1.0.md`
   - D5+D6 approval policy: `docs/atom/approval-policy-spec-v1.0.md`
   - D7 secrets: `docs/atom/secrets-management-spec-v1.0.md`

2. **Phase 2 scope proposal:**
   `docs/proposals/2026-04-19_johnny-os-phase-2-scope.md` §§ 1, 2, 3.

3. **D8 orchestration handoff (six seam dispositions):**
   `docs/handoffs/2026-04-19_d8-runtime-state-v1.3-orchestration.md`
   § "D8 must-resolve seam dispositions" — normative.

## Specific alignment checks

Focus on whether the spec correctly:

- Composes D2 via the `PolicyService` facade (§ 9 of the spec);
  does D2's `normalize_domain`, `authority_for`, `is_applicable`,
  `requires_approval` get composed faithfully?
- Respects D1 FK/CHECK constraints in the repository layer
  (§ 5 of the spec); no silent column additions or rename conflicts
  on existing tables.
- Honors D4 `validate_event_payload_shape` in the event write path
  (§ 6); does D8 re-implement or consume?
- Preserves D7 credential inventory + rotation semantics in the
  secrets runtime-hook core (§ 10); does D8 override D7's
  `required_at_boot=always` semantics through a mode matrix, and
  is the override scoped cleanly to D8-owned code (not edits to
  D7 spec)?
- Preserves D7 security intent in the boot-mode matrix (§ 3.5);
  does `cli-only` genuinely skip Telegram enforcement without
  introducing downgrade attacks?
- Respects Phase 1 row-model ULID invariants in identity translation
  (§ 11); does the hybrid derive+alias approach preserve
  `workspaces.py` / `entities.py` ULID contract?
- Matches the six seam dispositions verbatim (§ 4): cross-check
  each of the 6 `### Seam N` sections against the handoff's
  `## D8 must-resolve seam dispositions` section.

**(v1.2+ Surface enumeration audit.)** Confirm § 16 Frozen
Interfaces exists and every D8-owned contract surface is listed
with an import path. Missing surfaces are blocker-grade.

## Evidence cap

`direct-run`. You may `grep`/`diff`/`cat` any file in the repo and
run the Phase A smoke checks listed in
`frameworks/manifests/d8-runtime-state.yaml` § `smoke_checks` entry
`"A"`. Blocker-grade findings require `direct-run` evidence with
file:line citations.

## Output

Write your verdict to **`docs/.project-internal/reviews/d8-runtime-state-B.1-codex-alignment.md`**.

Use this mandatory scaffolding (from Template 04):

```markdown
---
id: d8-runtime-state-B.1-codex-alignment
deliverable_id: d8-runtime-state
phase: B.1
role: alignment
family: codex
evidence_labels_used: []
reference_documents_consulted: []
status: completed
---

# Alignment Review — d8-runtime-state / B.1 / codex

## 1. Architecture compliance
## 2. Diagram-architecture cross-reference
## 3. Roadmap alignment
## 4. Backward-compatibility
## 5. Prior-decision overrides
## 6. Naming-convention drift
## 7. Surface enumeration audit
## 8. Issues found
### Blocking (Critical)
| ID | Description | Approved-doc cite | Artifact loc | Evidence | Suggested action |
|----|-------------|-------------------|--------------|----------|------------------|
### Should-fix (Major)
### Minor
## 9. Positive observations
## 10. Verdict
Approve | Needs Fixes | Re-scope

## 11. Notes
```

**Worker-writes, orchestrator-commits (v1.3+).** Write the file and
exit. Do NOT `git commit` — the orchestrator will commit your
verdict alongside the other B.1 lens verdicts.

**File-existence verification (v1.3+).** Before claiming any file
or section is absent, run `git branch --show-current; git rev-parse
HEAD; git ls-files <path>` and cite the output.

**Output.** One file at the path above. No other edits. No
auto-commits.
