---
phase: "D.2"
role: "adversarial"
family: "codex"
deliverable_id: "v1-12-0-lib-consolidation"
status: "completed"
---
# D.2 Adversarial Review — v1-12-0-lib-consolidation

## Findings

ADV-1 — blocker — `scripts/append-supplemental-review.sh:218`

The extraction did not actually leave `PROVIDER_EQUIVALENCE` single-sourced. `append-supplemental-review.sh` still carries a full table and local `provider_of`/`same_provider` copy at lines 218-239, outside the `_lib` module. Concrete probe: `rg -n "PROVIDER_EQUIVALENCE = \\{" scripts` returns both `scripts/append-supplemental-review.sh:218` and `scripts/_lib/provider_equivalence.py:32`; the exact manifest cardinality command `grep -rl 'PROVIDER_EQUIVALENCE = {' scripts --include='*.sh' | wc -l | tr -d ' '` returns `1`, not the expected `0`. This fails spec §4 AC5 and leaves the drift class the slice was meant to remove.

ADV-2 — should-fix — `scripts/llm-dev:1456`

`verify-live-docs` prepends `framework/scripts/_lib` to `sys.path` but does not verify the imported module path. In a copied-wrapper adopter probe with `.llm-dev/config.yaml` pointing at a framework dir missing `scripts/_lib`, Python fell through to adopter-root modules. I placed local `visible_text.py`/`semver.py` shims in the adopter root and a stale README (`v0.0.0` while CHANGELOG declared `v9.8.7`); `scripts/llm-dev verify-live-docs` exited `0` with `verify-live-docs: PASS`. The good copied-wrapper layout with config pointing at this checkout also passed, so the happy path works, but the missing-library path is fail-open rather than fail-closed.

ADV-3 — should-fix — `scripts/verify-lifecycle-claim.sh:431`

The lifecycle-claim postmortem provider check now accepts non-string YAML scalars as provider-distinct families because `provider` is aliased to `_lib.provider_of`, which stringifies at `scripts/_lib/provider_equivalence.py:40`. Probe: a governing postmortem with `authoring_family: codex-cli` and `non_author_attestations: [{reviewer_family: 456}]` exits `0` on the new script (`verify-lifecycle-claim: OK postmortem`). The removed copy from `5c5c35a^` exits `1` with `AttributeError: 'int' object has no attribute 'split'`. That changes malformed family input from fail-closed to pass.

## Acceptance Criteria Runs

AC1 `python3 examples/lib-primitives-fixture.py`: PASS.  
AC2 `bash examples/p3-substitute-equivalence-fixture.sh`: PASS, including the NFKC pair and v1.10.3 historical pass.  
AC3 `bash examples/live-docs-version-fixture.sh`: PASS, 31/31.  
AC4 `bash scripts/verify-lifecycle.sh manifest/issue-5-lifecycle-receipts.yaml --mode strict-p3`: PASS, emitted `strict_p3_review_complete`.  
AC5 `bash scripts/verify-all.sh`: PASS, but the no-literal half fails as ADV-1 shows.

## Verdict

Request changes
