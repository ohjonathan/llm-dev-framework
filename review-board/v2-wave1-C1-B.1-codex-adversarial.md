---
phase: B.1
role: adversarial
family: codex
deliverable_id: v2-wave1-c1
status: completed
---

# B.1 Adversarial Design Review — v2-wave1-c1

| ID | Severity | Finding | Evidence |
|---|---:|---|---|
| B1-CAS-1 | Blocker | DB-level CAS is not actually sealed: `runs.next_sequence` is externally mutable, so a raw SQLite writer can restamp the CAS anchor and insert a later `run_event_log.sequence`, creating a gap while satisfying the trigger. | [run-state.triggers.sql](/Users/jonathanoh/Developer/workspaces/wt-c1-state/manifest/run-state.triggers.sql:77) says no trigger blocks `runs.next_sequence`; [run-state.triggers.sql](/Users/jonathanoh/Developer/workspaces/wt-c1-state/manifest/run-state.triggers.sql:230) trusts that value; [run-state.ddl.sql](/Users/jonathanoh/Developer/workspaces/wt-c1-state/manifest/run-state.ddl.sql:100) only checks `>= 0`. Direct probe: `UPDATE runs SET next_sequence=5`, then insert event `sequence=5` succeeded. |
| B1-FROZEN | Pass | Frozen W0 contract files are byte-unchanged in this worktree. | `git diff --exit-code -- manifest/run-state.ddl.sql manifest/run-state.schema.yaml` returned 0. |
| B1-SCOPE | Pass | The design does not add Wave-2 surfaces; shadow projection remains read-only/schema-facing and the two-ledger wall is structurally preserved. | No `evidence_receipts` table or trust-tier column in run-state; SC-6/SC-7 checks are in the C1 fixture/verifier path. |

## Verdict

Request changes

The design does not yet faithfully realize Gate 2’s append-only/CAS intent. This is not the accepted residual about engine-only content-hash/secret scanning via raw `sqlite3.connect(file)`: the CAS gap is SQL-expressible and closable. The design needs a DB-level guard that makes the CAS trigger the only authority allowed to advance `runs.next_sequence`, plus a regression fixture for the restamp-then-insert gap.
