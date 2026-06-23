# v2 Wave 0 Board B — verify-all.sh registration note

Hand-merge target: `scripts/verify-all.sh`. Board B does NOT edit
`verify-all.sh` (engine guardrail) — the orchestrator applies the two
snippets below. Wave 0 freezes the coverage SCHEMA + fixture SHAPE; the
D.6 gate WIRING that computes/enforces `coverage_complete` is Wave 1.

Deliverables registered:

- `scripts/verify-coverage.sh` — coverage schema/fixture verifier
  (exit 0 pass / 2 dep-missing-skip / 1 fail).
- `examples/d6-strict-fixture-coverage-drift.md` — SC-3a coverage-drift
  SHAPE fixture (+ companion `examples/coverage-drift-manifest.yaml`).
- `examples/v2-wave0-falsifier-b-coverage-fixture.py` — SC-3b Falsifier-B
  (run by `verify-coverage.sh`; no separate verify-all block needed, but
  may be registered standalone if the orchestrator prefers — see note 3).

---

## Snippet 1 — new `:::` body block for verify-coverage.sh

`verify-coverage.sh` follows the verify-all exit convention (0 pass /
2 skip / 1 fail), so it is registered as a standalone body block (NOT in
the top-of-file `checks=()` array, to keep its dedicated SKIP/FAIL
messaging visible). Insert this block near the other coverage/lifecycle
fixture blocks — e.g. immediately AFTER the
`::: verify-d6-gate.sh --strict-p3 (fixtures) :::` block (after its
trailing `echo`), so the coverage verifier sits next to the D.6 gate it
extends:

```bash
echo "::: verify-coverage.sh (v2 Wave 0 SC-3 coverage schema/fixtures) :::"
cov_got=0
bash "$here/verify-coverage.sh" || cov_got=$?
if [[ $cov_got -eq 0 ]]; then
  :
elif [[ $cov_got -eq 2 ]]; then
  skipped+=("verify-coverage.sh")
else
  failed+=("verify-coverage.sh")
fi
echo
```

## Snippet 2 — `d6_strict_fixtures` loop entry (coverage-drift)

Add this entry to the existing `d6_strict_fixtures=( ... )` array (the
`fixture|flags|expected_exit` convention). It mirrors the existing
`d6-strict-fixture-missing-row.md|--strict-p3|1` shape — expected exit 1
under `--strict-p3`:

```bash
  "examples/d6-strict-fixture-coverage-drift.md|--strict-p3|1"
```

Optionally also add the plain-mode companion (exit 0), mirroring the
`d6-strict-fixture-passing.md||0` shape, to pin that plain mode is NOT a
coverage concern:

```bash
  "examples/d6-strict-fixture-coverage-drift.md||0"
```

Resulting array (additions marked `# Board B`):

```bash
d6_strict_fixtures=(
  "examples/d6-strict-fixture-passing.md||0"
  "examples/d6-strict-fixture-passing.md|--strict-p3|1"
  "examples/d6-strict-fixture-passing.md|--strict-p3 --skip-dispatch-verification --manifest examples/lifecycle-receipt-fixtures/manifest-strict-happy.yaml|0"
  "examples/d6-strict-fixture-missing-row.md||0"
  "examples/d6-strict-fixture-missing-row.md|--strict-p3|1"
  "examples/d6-strict-fixture-coverage-drift.md||0"          # Board B (SC-3a, plain-mode passes)
  "examples/d6-strict-fixture-coverage-drift.md|--strict-p3|1"  # Board B (SC-3a, expected nonzero)
)
```

---

## Notes for the orchestrator (Wave boundary)

1. **Expected exit is stable across the wave boundary.** Today (UNCHANGED
   engine, Wave 0) the `--strict-p3` entry yields exit 1 because
   `verify-d6-gate.sh --strict-p3` hard-fails WITHOUT a `--manifest`
   (codex ALIGN-BLOCKER-4). Wave 1 wires the `coverage_complete` closure
   gate, which reads the fixture frontmatter (`coverage_complete: false`,
   `coverage_manifest_path`) and fails on the coverage-drift face at the
   SAME expected exit 1. Only the FAILING REASON migrates; the registered
   `expected_exit` does not change.

2. **No engine edits in Board B.** `verify-coverage.sh` itself records the
   coverage-drift fixture's expected nonzero strict-P3 exit (check #4), so
   the loop entry in Snippet 2 is a convenience mirror of the existing D.6
   loop; if the orchestrator omits Snippet 2, `verify-coverage.sh` still
   asserts the same expected exit.

3. **Falsifier-B is already exercised by `verify-coverage.sh`** (check #3),
   so no separate `:::` block for
   `examples/v2-wave0-falsifier-b-coverage-fixture.py` is required. If a
   standalone block is preferred for transcript visibility, mirror the
   `model-routing-contract-gates-fixture.py` block:

   ```bash
   echo "::: v2-wave0-falsifier-b-coverage-fixture.py :::"
   if python3 "$bundle/examples/v2-wave0-falsifier-b-coverage-fixture.py"; then
     :
   else
     failed+=("v2-wave0-falsifier-b-coverage-fixture.py")
   fi
   echo
   ```

4. **Dependencies.** `verify-coverage.sh` requires `python3` and
   `check-jsonschema`; either absent -> exit 2 -> verify-all records SKIP
   (not FAIL), matching the suite's optional-dependency policy.
