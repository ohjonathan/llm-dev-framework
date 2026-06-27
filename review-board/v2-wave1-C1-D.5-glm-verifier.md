---
phase: D.5
role: verifier
family: glm
deliverable_id: v2-wave1-c1
status: completed
evidence_mode: direct-run
---

# D.5 Verifier — v2-wave1-c1 / glm

Narrow scope (Template 15; author family = anthropic, excluded): confirm the Board-A findings (D.2) remain addressed after the D.4 fix rounds and there is NO regression. Not a fresh review.

Verification command run directly: `python3 examples/v2-wave1-c1-run-state-store-fixture.py && bash scripts/verify-run-state.sh` -> both exited 0 (fixture `... OK (all 3 gates + SC-6/SC-7 fail-closed)`; `verify-run-state: OK (all run-state Board-A + Wave-1 C1 checks passed)`). Frozen W0 contracts byte-unchanged vs origin/main (`git diff --exit-code -- manifest/run-state.ddl.sql manifest/run-state.schema.yaml` = 0); the Wave-1 enforcement layer lives in the unfrozen `manifest/run-state.triggers.sql` + `scripts/_lib/run_state_store.py`.

| Check | Result | Evidence |
|---|---:|---|
| Verification command | GREEN | direct-run — fixture OK (3 gates + SC-6/SC-7) and `verify-run-state.sh` OK across schema metaschema, DDL+Wave-1 trigger load, W0 no-restamp/redaction fixtures, SC-7 grandfathered receipt, C1 gates, SC-6 grep |
| No regression | Pass | direct-run — every prior gate still green; frozen W0 DDL/schema byte-unchanged vs origin/main; engine is schema/projection-only (SC-6 grep clean) |
| Board findings remain fixed | Fixed | direct-run — §4.1 preimage allowlist (B/B2/B3), durable reopen (B1), string-blob coercion (B-r2-1), raw-SQL CAS gap (B-r2-2), boolean-sequence rejection (B-r2-3), closure-sealed unreachable connection (B-r3-1), no reachable write-capable handle (B-r4-1), GLM-004/codex#5/GLM-005 — all PASS in the fixture |
| Frozen contracts | Unchanged | direct-run — `git diff origin/main -- manifest/run-state.ddl.sql manifest/run-state.schema.yaml` produces no output (exit 0) |
| Residual | Known only | direct-run — the ONLY residual is the documented should-fix: a determined in-process raw `sqlite3.connect(file)` external-connection bypass of the engine-layer content-hash/secret scan (SQL has no sha256/NFKC); accepted architectural limitation, not a new blocker |

## Verdict

Approve

The command passes with no regression. The board's real findings remain fixed (B1/B2/B3, B-r2-1/2/3, B-r3-1, B-r4-1, GLM-004, codex#5, GLM-005). The only residual is the known documented should-fix described above.
