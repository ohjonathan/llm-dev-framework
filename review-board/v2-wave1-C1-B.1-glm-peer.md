---
phase: B.1
role: peer
family: glm
deliverable_id: v2-wave1-c1
status: completed
evidence_mode: direct-run
---

# B.1 Design Review (peer) — v2-wave1-c1

Assesses whether the DESIGN of slice **v2-wave1-c1** soundly realizes its FROZEN Wave-0
contract and correctly/safely realizes the contract's intent. Frozen contract =
`manifest/run-state.ddl.sql` + `manifest/run-state.schema.yaml` (must be byte-unchanged).
Author family = anthropic (excluded).

| Aspect | Assessment | Evidence |
|---|---|---|
| Frozen contract byte-stable | Pass | `git diff 9879ec04 -- manifest/run-state.ddl.sql manifest/run-state.schema.yaml` → empty (W0 round-3 unchanged). |
| Scope correct (no Wave-2 surface) | Pass | No `evidence_receipts` table, no `evidence_trust_tier`/`strict_p3` column anywhere (two-ledger wall intact); shadow emitter is SELECT-projection-only (no `import fsm/scheduler/executor/wire` — SC-6); SC-7 grandfathering present. |
| Gate 1 — `route_resolutions` immutability + §4.1 content-address | Sound | BEFORE UPDATE/DELETE triggers `route_resolutions_no_update`/`_no_delete`; engine recomputes the §4.1 JCS preimage from an explicit included-field allowlist (hash field + denormalized spine ids excluded) and rejects a content↔hash mismatch. Accepted residual (unclosable): a raw `sqlite3.connect(file)` can persist a content-hash mismatch because SQLite has no `sha256`. |
| Gate 2 — `run_event_log` append-only + CAS + matrix | **Design claim unmet (closable defect)** | Append-only triggers `run_event_log_no_update`/`_no_delete` present; event-type matrix mirrored at engine + DDL; CAS INSERT trigger `run_event_log_cas_sequence` present. BUT the design claims the CAS trigger is the "single `next_sequence` authority" and "a raw gap insert is REJECTED" (`triggers.sql:220-223`) — the `runs` table has **no BEFORE UPDATE guard** (`SELECT name FROM sqlite_master WHERE type='trigger' AND tbl_name='runs'` → `[]`), so the CAS trigger's trusted anchor `runs.next_sequence` is freely mutable by a second authority. Independent reproduction below. |
| Gate 3 — JSON-text-blob scan + secret scan | Sound | Recursive NFKC-folded alphanumeric-skeleton forbidden-tier-key scan (`evidencetrusttier`/`strictp3`/`trusttier`) + framework secret scanner at the engine layer; DB-layer `json_tree` nested-key + `json_type!='object'` backstops. |
| Residual set is ONLY the known should-fix | **Fail** | The known should-fix (engine content-hash/secret-scan bypass via raw `sqlite3.connect(file)`, unclosable — no `sha256`/NFKC in SQL) is accepted. The CAS-anchor restamp gap is a SECOND residual that is SQL-**closable** but unenforced, so the residual set is broader than the known should-fix. |

### Independent reproduction (direct-run, this worktree)

The same threat actor the known residual names — a raw in-process
`sqlite3.connect(file)` external connection — defeats the gap-free ordering the design
claims to enforce at the DB layer:

```text
triggers_on_runs = []                                  # NO BEFORE UPDATE guard on runs
present_sequences = [0, 5]                             # UPDATE runs SET next_sequence=5; INSERT …sequence=5
next_sequence = 6                                      # CAS trigger advanced the restamped anchor (5 -> 6)
GAP present: [1, 2, 3, 4]                              # DB-consistent gap, NOT rejected
```

The BEFORE INSERT CAS trigger correctly checks `NEW.sequence == runs.next_sequence`, so a
raw INSERT against the **legit** head IS rejected; the defect is that the **anchor** is a
second, unguarded mutation authority. A raw writer restamps `runs.next_sequence` (ACCEPTED,
no guard) then inserts at the restamped head (ACCEPTED by the CAS trigger, N==N), persisting a
gap free of any P0/PK/CHECK error.

### Design-level diagnosis

- **Contract placement is sound at the engine layer.** The frozen contract explicitly defers
  the live CAS to Wave 1 and designates the engine as the authority; the engine path is
  gap-free (15 concurrent retrying writers → `0..14`, verified in D.2). So the contract's
  designated CAS authority is soundly realized.
- **The design's EXTRA DB-layer backstop is incomplete.** The design chose to add a DB-layer
  CAS trigger *beyond* the contract as defense-in-depth, and stated the invariant that the
  CAS trigger is the "single `next_sequence` authority" and "a raw gap insert is REJECTED."
  That stated invariant is not achieved: the anchor the trigger trusts is mutable by a second
  authority. This is a design-claim-fidelity gap, not merely a code-line nit.
- **This is NOT the accepted residual.** The accepted residual is unclosable because SQLite
  lacks `sha256`/NFKC — the content-hash/secret scan can ONLY run in Python. The anchor-restamp
  defect is the opposite: the defeated predicate (`NEW.sequence == runs.next_sequence`) IS
  SQL-expressible, and the anchor IS guardable at the SQL layer
  (`BEFORE UPDATE ON runs` denying direct `next_sequence` mutation; the CAS trigger's internal
  `UPDATE runs SET next_sequence = next_sequence + 1` fires from a BEFORE INSERT trigger and
  does not recurse without `PRAGMA recursive_triggers=ON`, which the engine does not set, so
  the合法 advance is unaffected). A closable, unenforced invariant is a design defect, not an
  accepted architectural limitation.
- **Converged finding.** Codex (gpt-5.5, direct-run) reproduced the identical `[0,5]` gap
  (`v2-wave1-C1-D.5-codex-verifier.md` / `dispatch-result.yaml`); the D.5 GLM verifier
  (direct-run) converged on the same reproduction and verdict. The sole Approve
  (`v2-wave1-C1-B.1-gemini-alignment.md`) was static-inspection and could not execute the
  probe — it is weaker evidence against a reproducible defect.

### Path to Approve

Add a `BEFORE UPDATE ON runs` trigger that denies direct mutation of `next_sequence` except
via the CAS-trigger path (documenting the `recursive_triggers=OFF` precondition so a future
caller enabling it cannot break the legit `+1` advance), plus a fixture case that restamps
`next_sequence` then inserts and asserts DB-layer rejection. Once the anchor is guarded so the
CAS trigger is genuinely the sole `next_sequence` authority, the residual reduces to the
accepted engine-layer content-hash/secret-scan bypass and the design soundly realizes the
contract.

## Verdict

Request changes

The frozen contract is byte-stable and the scope is correct (no Wave-2 surface), and Gates 1
and 3 are soundly realized at the engine layer with their accepted raw-file residual. However,
Gate 2's design-level claim that the DB-layer CAS trigger is the "single `next_sequence`
authority" and "a raw gap insert is REJECTED" is NOT achieved: the `runs` anchor has no
BEFORE UPDATE guard, so a raw `sqlite3.connect(file)` can restamp `next_sequence` and insert a
DB-consistent gap (`[0,5]`, `next_sequence=6`) — reproduced independently here and converged
with the codex + D.5 GLM direct-run reviewers. Unlike the accepted content-hash/secret-scan
residual, this defect is SQL-closable, so it is a closable design defect rather than an
accepted architectural limitation; the residual set is therefore broader than the known
should-fix. Closing the anchor guard flips the verdict to Approve.
