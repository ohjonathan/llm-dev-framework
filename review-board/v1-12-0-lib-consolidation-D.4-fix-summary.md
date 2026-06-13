---
phase: "D.4"
role: "fix-author"
family: "claude"
deliverable_id: "v1-12-0-lib-consolidation"
status: "completed"
---
# D.4 Fix Summary — v1-12-0-lib-consolidation

Fix round for the D.3 canonical verdict (Request changes; blocker
D3-1). All five findings addressed in one round.

| D.3 ID | Source | Fix |
|---|---|---|
| D3-1 (blocker) | peer/align/adv | The FOURTH provider-equivalence copy — in `scripts/append-supplemental-review.sh` — is wired to `scripts/_lib/provider_equivalence.py` (the slice's own AC5/G-cardinality-1 missed it; the board caught it three ways). `grep -rl 'PROVIDER_EQUIVALENCE = {' scripts` now returns exactly the `_lib` module. |
| D3-2 (should-fix) | alignment | Archival policy narrowed to the real `rebind-artifact` contract: it rebinds dispatch-RESULT rows only; lifecycle receipts bind paths independently and no receipt-rebinding command exists yet, so receipt-cited artifacts are documented as not-yet-archivable. |
| D3-3 (should-fix) | adversarial | `verify-live-docs` `_lib` import is fail-closed: it refuses if the framework `_lib` modules are missing and asserts the imported modules resolve INSIDE the framework `_lib` (the board smuggled adopter-root shims past the old fall-through). |
| D3-4 (should-fix) | adversarial | `verify-lifecycle-claim.sh` validates `reviewer_family` is a string with a named `malformed-reviewer-family` diagnostic — the shared `provider_of()` stringifies input the old per-file copy crashed on, which would have flipped malformed input from fail-closed to pass. |
| D3-5 (nit) | peer | `examples/_fixture_lib.py` now has its first consumer + self-pins in `lib-primitives-fixture.py` (bundle_root, sha256_file, run_expect). |

## Verification after fixes

`python3 examples/lib-primitives-fixture.py` PASS (now exercises
`_fixture_lib`); malformed-family probe fails closed with the named
diagnostic; `grep -rl 'PROVIDER_EQUIVALENCE = {' scripts` returns 1;
shellcheck clean; `bash scripts/verify-all.sh` PASS end-to-end.

## Round 2 (ADV-R2-1)

The round-2 closure check confirmed D3-2/D3-3/D3-4/D3-5 closed but
caught a real bug the D.4 wiring introduced AND a coverage gap that
hid it: the fourth-copy rewrite imported `provider_of`/`same_provider`
but dropped the `_equivalence_class` name that two call sites
(`scripts/append-supplemental-review.sh:327,460`) still use, so the
append tool's SUCCESS path crashed with `NameError` — and `verify-all`
passed anyway because nothing ran the append tool to a successful
append (the v1.11.0 supplemental feature shipped with only
pre-built-inventory validation, never a success-path smoke).

| ID | Fix | Regression pin |
|---|---|---|
| ADV-R2-1 (blocker) | Import `equivalence_class as _equivalence_class` alongside the other two symbols, restoring both call sites. | NEW `examples/append-supplemental-smoke-fixture.sh` (wired into verify-all) — runs the append tool to a successful same-provider append AND asserts the cross-provider path refuses with its named diagnostic (no NameError), closing the success-path coverage gap permanently. |

The lesson generalizes: a fixture that only validates static artifacts
does not cover the TOOL that produces them. The D.5 verifier (Approve,
all five ACs) and the structural single-source cardinality both still
hold.

## Verdict

Concur

All findings through round 2 closed; round-3 closure check requested
as the final gate before D.6.
