---
id: eh9-eh12-B.1-glm-adversarial
deliverable_id: eh9-eh12
phase: B.1
role: adversarial
family: glm
evidence_labels_used: [direct-run]
status: completed
---

# B.1 GLM Adversarial Review (Round 2)

Round 1 (`eh9-eh12-b1-glm-adv.r1.c20260719T165823Z`) produced no verdict — the
dispatch result raw file is zero-length (harness incident), so this Round-2
review is the first substantive GLM adversarial pass on the slice. Conducted by
READING the target code + the four allowed commands; no sub-agents, no nested
dispatch, no `scripts/dispatch-family-review.sh`.

## Attack Surface

Attempted-falsification targets:

1. **EH-9 non-vacuity** (`examples/eh9-first-party-round-trip-fixture.py`):
   negative control force-fails on receipt removal / artifact-hash corruption;
   positive cannot pass without the receipt; artifact/result/receipt binding is
   sha256-enforced (not copied); `LLM_DEV_TEST_FIXTURE=1` exit-64 guard is real
   (in the production verifier, not stubbed in the fixture).
2. **EH-12 runner** (`scripts/verify-all.sh` `python_fixtures=()` block,
   `examples/eh12-runner-order-fixture.sh`): array order/labels cannot drift, no
   fixture can drop, exit codes 0/2/other cannot mis-route; the regression
   exercises the REAL extracted loop body, not a hand-copied replica.
3. **Scope/honesty**: no edit to a frozen surface (dispatch / verifier / schemas
   / trust) outside the declared scope; no provider-limited-fallback labeling
   overstated as strict-P3.

## Findings (with repro, or "unconfirmed")

All four allowed commands reproduced green:

- `python3 examples/eh9-first-party-round-trip-fixture.py`
  → `eh9-first-party-round-trip-fixture: PASS` (8/8 assertions: producer
  dispatch rc=0; exactly one appended receipt; first-party B.1/peer/claude
  fallback receipt (`strict_p3_candidate=False`, `provider_limited_fallback=True`);
  no router/attestation metadata; artifact/result/receipt mutual binding;
  positive verify-lifecycle rc=0 + `provider_limited_fallback_complete`;
  negative-A removed-receipt → rc=1; negative-B corrupted
  `output_artifact_sha256` → rc=1 + `hash-mismatch`; guard refusal rc=64 +
  `requires LLM_DEV_TEST_FIXTURE=1`).
- `bash examples/eh12-runner-order-fixture.sh`
  → `eh12-runner-order-fixture: PASS` (7/7 assertions: array exists; exact
  declared order/labels for EH-1/2/5/6/7/EH-9; exit-2=honest-skip branch present;
  loop sequential; headings in declared order; exit 0→pass / 2→`skipped[]` /
  5→`failed[]`).
- `git diff --name-only d0119453c30a8a395d7ea26e89d8e6581c2f2165`
  → 37 paths; **none** collide with the manifest's `forbidden_paths` set
  (`scripts/dispatch-family-review.sh`, `scripts/verify-lifecycle.sh`,
  `scripts/verify-family-dispatch.sh`, `manifest/*.schema.yaml`,
  `scripts/_lib/route_*.py`, `templates/`, `CHANGELOG.md`, `.github/`). Frozen
  surface is byte-untouched.
- `bash scripts/verify-changed-path-scope.sh --manifest manifests/eh9-eh12.yaml --base d0119453c30a8a395d7ea26e89d8e6581c2f2165`
  → `verify-changed-path-scope: OK (37 changed path(s) within scope)`.

**EH-9 falsification attempts (all FAILED to falsify — controls are real):**

- *Receipt-removal negative*: fixture writes `inv_a["receipts"] = []` then re-runs
  `verify-lifecycle --mode provider-limited-fallback --skip-dispatch-verification`
  and asserts rc=1. Reproduced PASS — the positive-path provably cannot succeed
  with the receipt absent.
- *Hash-corruption negative*: fixture overwrites
  `receipts[0]["output_artifact_sha256"] = "deadbeef" * 8` and asserts rc=1 +
  `hash-mismatch`. Reproduced PASS. Production `scripts/verify-lifecycle.sh`
  re-computes and compares the sha256 (cross-confirmed by grep of
  `output_artifact_sha256` / `hash-mismatch` in the production verifier), so the
  binding is enforced by the verifier, not copied by the fixture.
- *Mutual binding*: `r.output_artifact_sha256 == sha256_file(artifact_abs)` AND
  `result.artifact_sha256` (prefix-stripped) == same AND `r.prompt_sha256 ==
  result.prompt_sha256` AND `r.dispatch_result_path` resolves to the result
  file. Bound in both directions by sha256.
- *Guard*: production `scripts/verify-lifecycle.sh:113-115` enforces
  `[[ "${LLM_DEV_TEST_FIXTURE:-}" != "1" ]] → echo "refusing — --skip-dispatch-verification requires LLM_DEV_TEST_FIXTURE=1 …" >&2; exit 64`.
  The fixture's `env_no_guard` removes the var from the env and reproduces rc=64
  + the required message. The guard is in the production verifier, not the
  fixture.
- *`--cli-binary requires --test-mode`*: production
  `scripts/dispatch-family-review.sh:404` refuses `--cli-binary` without
  `--test-mode`; the fixture passes both together, so its dispatch follows the
  designed R-8 fixture path, not a production bypass. The appended receipt is
  tagged `strict_p3_candidate: false` / `provider_limited_fallback: true` at
  `scripts/dispatch-family-review.sh:5978-5979` — cross-confirmed by the
  fixture's shape assertion (both fields read as `False` / `True` from the
  actually-appended receipt, not constructed by the fixture).

**EH-12 falsification attempts (all FAILED to falsify):**

- *Static order/labels*: fixture compares the awk-extracted array entries
  against the literal expected string
  `route-trust-derivation-fixture.py|EH-1` … `eh9-first-party-round-trip-fixture.py|EH-9`
  and requires exact string equality. Any drift in order, label, or filename
  fails the assertion. Reproduced PASS; matches
  `scripts/verify-all.sh:1701-1714` byte-for-byte including EH-9.
- *Fixture dropped*: the exact-equality check also enforces all six rows
  present (any missing row breaks the comparison).
- *Exit-code mapping*: static grep requires `"$py_rc" -eq 2` skip branch;
  dynamic `eval` of the REAL loop body — extracted verbatim via
  `awk 'index($0, "for entry in \"${python_fixtures[@]}\""){f=1} f{print} f && /^done$/{exit}' "$VA"`
  (literal-substring match, not a hand-copied replica) — over synthetic
  `z-pass.py|S1` / `z-skip.py|S2` / `z-fail.py|S3` confirms headings in declared
  order, exit-0 not in `failed[]` / `skipped[]`, exit-2 → `skipped[]`, exit-5 →
  `failed[]`. The real extracted loop is exercised, not a stale copy.
- *Concurrency*: after stripping `&&` / `||`, the loop body has no `&`, `xargs`,
  or `parallel` — sequential by construction.

**Scope/honesty falsification attempts (all FAILED to falsify):**

- *Frozen surface*: `git diff --name-only d0119453c…` lists no path under
  `scripts/dispatch-family-review.sh`, `scripts/verify-lifecycle.sh`,
  `scripts/verify-family-dispatch.sh`, `manifest/*.schema.yaml` (note: the
  singular `manifest/` schema dir, distinct from the plural
  `manifests/eh9-eh12.yaml`), `scripts/_lib/route_*.py`, `templates/`,
  `CHANGELOG.md`, or `.github/`. The manifest's own frozen-surface cardinality
  gate (`git diff --quiet d0119453… -- scripts/dispatch-family-review.sh
  scripts/verify-lifecycle.sh scripts/verify-family-dispatch.sh
  manifest/lifecycle-receipt-inventory.schema.yaml scripts/_lib/route_trust.py
  scripts/_lib/route_attestation.py`) is therefore satisfied.
- *Provider-limited-fallback overstatement*: `manifests/eh9-eh12.yaml` sets
  `fallback_evidence_mode: provider_limited_fallback`,
  `provider_limited_review_exception.strict_p3_certified: false`, an explicit
  `caveat_text` ("Strict P3 is NOT certified … must never be marketed as strict
  closure"), and a `watch_item` reiterating the same. The EH-9 fixture's internal
  `LIFECYCLE_MANIFEST` carries the same `strict_p3_certified: false` + caveat +
  watch_item. No strict-P3 claim is made anywhere in either document. Honest.

**Unconfirmed:**

- The manifest's frozen-surface cardinality assertion
  (`git diff --quiet d0119453… -- <six frozen paths>`) was not directly executed
  — it is not in the allowed-commands list. Cross-confirmed instead by
  name-exhaustion of the `git diff --name-only` output (no forbidden path
  appears), which is conclusive for "no changes to these exact paths."

## Verdict

Approve

All four allowed-runs reproduce green, and every falsification attempt against
EH-9 non-vacuity, EH-12 runner integrity, and scope/honesty failed. The negative
controls genuinely fire (rc=1 on receipt removal and on sha256 corruption, rc=64
on the missing `LLM_DEV_TEST_FIXTURE=1` guard); the artifact/result/receipt
binding is sha256-enforced in both directions by the production verifier (not by
the fixture); the EH-12 regression exercises the REAL extracted loop body over
synthetic fixtures and pins array order/labels to exact string equality; no
frozen surface is touched (37 changed paths, all in-scope); and
provider-limited-fallback is consistently labeled warning-only / not-strict-P3
in both the production manifest and the fixture's internal lifecycle manifest.
No reproducible defect found.
