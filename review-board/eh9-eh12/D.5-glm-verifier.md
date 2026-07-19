---
id: eh9-eh12-D.5-glm-verifier
deliverable_id: eh9-eh12
phase: D.5
role: verifier
family: glm
evidence_labels_used: [direct-run]
status: completed
---

# D.5 GLM Verification

Verifier: GLM seat (D.5 verifier assignment confirmed by `review-seats.sh --check manifestations/eh9-eh12.yaml`).
Branch/HEAD: `claude/eh9-eh12` @ `05770d3`. Verification base for path scope: `d0119453c30a8a395d7ea26e89d8e6581c2f2165`.
Evidence label: `direct-run` — every gate below was executed directly on the review host; exit statuses are the recorded truth, not inferred.

## Gates Run (command → result)

| # | command | exit | key output |
|---|---|---|---|
| 1 | `python3 examples/eh9-first-party-round-trip-fixture.py` | **0** | 8 PASS lines; final `eh9-first-party-round-trip-fixture: PASS`. Negative controls + guard fire (see findings). |
| 2 | `bash examples/eh12-runner-order-fixture.sh` | **0** | 8 PASS lines; final `eh12-runner-order-fixture: PASS`. |
| 3 | `python3 -m py_compile examples/eh9-first-party-round-trip-fixture.py` | **0** | (silent) — byte-compile clean. |
| 4 | `bash -n scripts/verify-all.sh` | **0** | (silent) — shell syntax valid after the EH-12 table edit. |
| 5 | `bash scripts/verify-schema.sh --manifest manifests/eh9-eh12.yaml` | **0** | `ok -- validation done` / `verify-schema: OK (1 manifests validated)` against `manifest/deliverable-manifest.schema.yaml`. |
| 6 | `bash scripts/verify-p3.sh --manifest manifests/eh9-eh12.yaml` | **0** | `verify-p3: OK — all manifests satisfy strict P3 (user-facing extension checked on 0 of 1 manifests)`. eh9-eh12 is user-facing=false, so this gate does not market a strict-P3 claim for the deliverable (see findings). |
| 7 | `bash scripts/verify-changed-path-scope.sh --manifest manifests/eh9-eh12.yaml --base d0119453c30a8a395d7ea26e89d8e6581c2f2165` | **0** | `verify-changed-path-scope: OK (77 changed path(s) within scope)`. |

Supporting cross-checks (also direct-run), all exit 0 / eq:1:
- `git diff --quiet d0119453c30a8a395d7ea26e89d8e6581c2f2165 -- scripts/dispatch-family-review.sh scripts/verify-lifecycle.sh scripts/verify-family-dispatch.sh manifest/lifecycle-receipt-inventory.schema.yaml scripts/_lib/route_trust.py scripts/_lib/route_attestation.py` → exit 0. **Frozen dispatch/verifier/schema/trust surfaces byte-unchanged.**
- `grep -c 'eh9-first-party-round-trip-fixture.py' scripts/verify-all.sh` → 1 (EH-9 fixture registered exactly once via the table-driven runner).
- `grep -c '^python_fixtures=(' scripts/verify-all.sh` → 1 (ordered python-fixture array exists; EH-12 efect).
- `git diff --check d0119453c30a8a395d7ea26e89d8e6581c2f2165` → exit 0 (no whitespace/conflict damage).
- `bash scripts/review-seats.sh --check manifests/eh9-eh12.yaml` → exit 0; assigns `glm:verifier` at D.5 (with codex:verifier, gemini:verifier); author family `claude` excluded from every counted seat; no advisory sidecars, no supplemental same-provider reviews; 9 reviewer/verifier worker sessions.

## Verification Findings

**All seven required D.5 acceptance gates fired exit-0 by direct run** — including both fixture cardinality assertions (8 + 8 PASS asserts), both syntax gates (`bash -n` / `py_compile`), the deliverable schema gate, the strict-P3 enumerability gate, and the changed-path scope gate over the exact base SHA.

**EH-9 negative controls + bypass guard fire correctly** (evidence from gate 1 output, end-to-end real `scripts/dispatch-family-review.sh` + `scripts/verify-lifecycle.sh --mode provider-limited-fallback` exercise):
- Negative control A: removing the appended first-party receipt makes `verify-lifecycle` FAIL. ✔ non-vacuous.
- Negative control B: corrupting the receipt's bound artifact hash makes `verify-lifecycle` FAIL. ✔ hash-binding non-vacuous.
- Production guard: `--skip-dispatch-verification` is refused unless `LLM_DEV_TEST_FIXTURE=1` is exported — the fixture cannot weaken the production guard. ✔ guard preserved.

The produced/receipted artifact is correctly plain FIRST-PARTY: PASS line "receipt carries no attested-third-party/router route metadata (plain first-party)" + "artifact/result/receipt are mutually bound (output + prompt sha256, result path)". No third-party claim is smuggled into the round-trip.

**EH-12 runner-order invariant preserved**: the 8 PASS asserts cover (a) the `python_fixtures=()` ordered array exists, (b) the migrated EH-1/2/5/6/7 + EH-9 rows retain exact declared order and labels, (c) sequential execution (no background jobs/concurrency), (d) exit semantics preserved (`0`=pass / `2`=honest-skip [recorded in `skipped[]`] / `5`=failure [recorded in `failed[]`]). EH-12 was constrained to table-driven conversion — it is not a test-runner redesign, no parallelism was introduced, exit semantics intact, matching `watch_item` in `manifests/eh9-eh12.yaml:256`.

**Frozen surface unchanged**: direct run of the manifest's frozen-surface cardinality assertion (git diff --quiet against the exact base on `scripts/dispatch-family-review.sh`, `scripts/verify-lifecycle.sh`, `scripts/verify-family-dispatch.sh`, `manifest/lifecycle-receipt-inventory.schema.yaml`, `scripts/_lib/route_trust.py`, `scripts/_lib/route_attestation.py`) → exit 0. No forbidden path in `manifests/eh9-eh12.yaml:57-70` (`templates/`, `CHANGELOG.md`, `.github/`, route-trust/attestation/redaction libs, schema files) appears in the 77 in-scope changed paths. The deliverable is genuinely fixture+manifest+docs-only.

**Provider-limited-fallback board (warning-only, NOT strict-P3)** — verified directly from the manifest, not represented as strict closure:
- `manifests/eh9-eh12.yaml:213` declares `fallback_evidence_mode: provider_limited_fallback`.
- `manifests/eh9-eh12.yaml:230-237` sets `provider_limited_review_exception.strict_p3_certified: false` and pins `strict_p3_roles_unsatisfied: [alignment, peer, verifier]`.
- `manifests/eh9-eh12.yaml:216-247` records Gemini harness-blocked (AGY 1.0.8 < 1.1.1; google-family cli_unavailable) for B.1/D.2/D.5 seats, with `fallback_route` = claude-sonnet ADVISORY (author-family, warning-only, non-countable) and a re-adjudication queue entry `ra-gemini-eh9-eh12` (status `pending`).
- The `verify-p3.sh` gate result text (`user-facing extension checked on 0 of 1 manifests`) is consistent with eh9-eh12 being user-facing=false; it does not assert a strict-P3 certification for the deliverable.
- `review-seats.sh --check` confirms the three route-ready non-author seats are codex/gemini/glm and reports "supplemental same-provider reviews (NOT strict-P3 receipts): none"; Gemini seats are harness-blocked and covered by author-family ADVISORY (non-countable).

**Scope/object-integrity of the D.5 verifier action**: this verifier ran only the seven mandated gates plus cardinally-related cross-checks rooted in the manifest's own `cardinality_assertions`; no nested `dispatch-family-review.sh` was constructed or invoked, no sub-agents were spawned, and `D.5-dispatch-intent.yaml` was not modified. The D.6 forward gate `G-verdict-1` and `G-blocker-1`'s D.6 concern (full verify-lifecycle discharge of blocked Gemini seats with a covering fallback receipt per blocked phase/role) are intentionally out of scope here — manifest lines 183-186 and 210-211 explicitly mark them D.6.

## Verdict

Approve

All seven mandated D.5 acceptance gates are green by direct run at HEAD `05770d3` on `claude/eh9-eh12`. The EH-9 first-party round-trip positive path, both non-vacuous negative controls, and the production `--skip-dispatch-verification` guard all fire as specified; the EH-12 table-driven sequential runner preserves declared order/labels and exit semantics (0/2/5). Frozen dispatch/verifier/schema/trust surfaces are byte-unchanged vs the exact base `d0119453…`; the 77 changed paths are all within the declared scope. Provider-limited-fallback board posture is warning-only (manifest sets `strict_p3_certified: false`); Gemini seats are harness-blocked with claude-sonnet ADVISORY (author-family, non-countable) coverage and queued for re-adjudication — NOT represented as strict-P3 closure.
