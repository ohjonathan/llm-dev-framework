---
phase: D.2
role: adversarial
family: codex
deliverable_id: v2-wave0-l1-readj
status: completed
---

# D.2 Schema/DDL Correctness Review

| id | location | severity | authority |
|---|---|---:|---|
| none | N/A | none | No new correctness blocker found in the frozen schema/DDL under the requested checklist. |

## Verdict

Approve

I verified the frozen files are byte-unchanged vs `origin/main`, read the L1/L4 specs, and ran live draft-07 + SQLite probes. The DDL rejected NULL text PKs, REAL/TEXT integer inserts, cross-run FK tuples, under-specified required event fields, and bad hash shapes. The L4 receipt field accepts well-formed dangling hashes, rejects malformed hashes, and enforces `coverage_manifest_sha256` -> `coverage_manifest_path`.

Only the already-adjudicated Wave-1/runtime residuals remain.
