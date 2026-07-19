---
id: eh9-eh12-D.2-glm-alignment
deliverable_id: eh9-eh12
phase: D.2
role: alignment
family: glm
evidence_labels_used: [direct-run]
status: completed
---

# D.2 GLM Alignment Review (implementation)

Target: the DELIVERED implementation on branch `claude/eh9-eh12`. Lifecycle board
(provider-limited fallback), NOT strict-P3.

Alignment lens — does the delivered implementation align with its governing
contract (manifests/eh9-eh12.yaml + docs/specs/eh9-eh12-spec.md)?

## Alignment Assessment

### EH-9 (issue #138) — first-party producer round-trip fixture

`python3 examples/eh9-first-party-round-trip-fixture.py` → rc=0, all 8
assertions PASS (direct-run evidence):

- `PASS producer dispatch rc=0 (--cli-binary + --test-mode + --append-receipt)`
- `PASS appended receipt is a first-party B.1/peer/claude fallback receipt`
- `PASS receipt carries no attested-third-party/router route metadata (plain first-party)`
- `PASS artifact/result/receipt are mutually bound (output + prompt sha256, result path)`
- `PASS verify-lifecycle accepts the appended receipt (provider-limited-fallback)`
- `PASS negative control A: removing the appended receipt makes verification FAIL`
- `PASS negative control B: corrupting the receipt's bound artifact hash makes verification FAIL`
- `PASS production guard intact: --skip-dispatch-verification refused without LLM_DEV_TEST_FIXTURE=1`

Contract alignment (examples/eh9-first-party-round-trip-fixture.py vs spec §EH-9
acceptance matrix rows 1–8):

1. Real production entrypoints — fixture shells out to
   `scripts/dispatch-family-review.sh` (eh9-first-party-round-trip-fixture.py:187)
   and `scripts/verify-lifecycle.sh` (eh9-first-party-round-trip-fixture.py:207);
   no hand-rolled replica.
2. Synthetic/local only — local `bin/claude` stub (CLAUDE_STUB) via
   `--cli-binary`; `--test-mode` (run_producer cmd, lines 199).
3. Designed `--cli-binary`/`--test-mode` path exercised with `--append-receipt`
   (cmd line 197–199).
4. Plain first-party — `ROUTER_KEYS` denylist
   (`evidence_trust_tier`, `serving_provider`, `wire_protocol`,
   `route_attestation_profile_id`, `opencode_*`) asserted absent from the
   receipt (lines 63–71, 260–265).
5. Mutual binding — `receipt.output_artifact_sha256 == sha256_file(artifact) ==
   result.artifact_sha256`; prompt sha256 match; `dispatch_result_path` resolves
   to the result file (lines 267–288).
6. Appended receipt consumed —
   `verify-lifecycle --mode provider-limited-fallback` accepts (rc=0) and reports
   `status=provider_limited_fallback_complete` (lines 290–299).
7. Non-vacuous negative controls — (A) remove receipts → rc=1; (B) corrupt
   `output_artifact_sha256` → rc=1 with `hash-mismatch` diagnostic
   (lines 301–328).
8. Bypass guard preserved — `--skip-dispatch-verification` refused with rc=64
   unless `LLM_DEV_TEST_FIXTURE=1` (lines 330–339).

Spec matrix rows 1–8 map one-for-one to the fixture's 8 PASS assertions.
Declares `strict_p3_candidate: false` / `provider_limited_fallback: true` and
accepts via `--mode provider-limited-fallback` (not strict-p3) — warning-only, no
certification claim, matching the manifest's `fallback_evidence_mode` and
watch_item.

### EH-12 — table-driven ordered runner

`bash examples/eh12-runner-order-fixture.sh` → rc=0, 8 assertions PASS
(direct-run evidence):

- `PASS ordered python_fixtures=() array exists`
- `PASS migrated EH-1/2/5/6/7 + EH-9 rows retain exact declared order and labels`
- `PASS runner maps exit 2 = honest skip`
- `PASS runner loop is sequential (no background jobs / concurrency)`
- `PASS loop emits headings in declared array order (sequential)`
- `PASS exit 0 -> pass (not recorded in failed[]/skipped[])`
- `PASS exit 2 -> honest skip (recorded in skipped[])`
- `PASS exit 5 -> failure (recorded in failed[])`

Contract alignment (scripts/verify-all.sh:1701–1728 vs spec §EH-12 acceptance
matrix + before/after order proof):

- `python_fixtures=()` array present exactly once
  (`grep -c '^python_fixtures=(' scripts/verify-all.sh` = 1).
- Declared order matches the spec's BEFORE/AFTER proof byte-for-byte:
  EH-1 → EH-2 → EH-5 → EH-6 → EH-7 → EH-9. EH-9 is the only new row, appended
  after EH-7 (verify-all.sh:1713).
- EH-9 registered via exactly one declarative line
  (`grep -c 'eh9-first-party-round-trip-fixture.py' scripts/verify-all.sh` = 1).
- Sequential `for entry in "${python_fixtures[@]}"` loop; no `&`/`xargs`/`parallel`
  (eh12 fixture statically asserts this; loop body verify-all.sh:1715–1728).
- Exit handling preserved: `0 = pass`, `2 = honest skip → skipped+=`, other →
  `failed+=` (verify-all.sh:1720–1726); matches the manifest watch_item's
  `0=pass / 2=honest-skip / other=failure` contract.
- Headings preserved: loop emits `::: <name> (<label>) :::` in declared order.
- Only homogeneous standalone `python3 examples/<f>.py` EH-1/2/5/6/7 fixtures
  migrated; EH-9 added; specialized blocks (live-probe, expected-failure,
  absent-file skip, custom-arg, glob/bash-prefixed) left untouched — confirmed
  by the single contiguous `@@ -1679,56 +1679,65 @@` hunk cited in the spec.

### Frozen-scope contract

`bash scripts/verify-changed-path-scope.sh --manifest manifests/eh9-eh12.yaml
--base d0119453c30a8a395d7ea26e89d8e6581c2f2165` → rc=0:
`OK (58 changed path(s) within scope)` (direct-run evidence).

- No production dispatch/verifier/schema/trust/certification surface modified:
  `git diff --stat <base> -- scripts/dispatch-family-review.sh
  scripts/verify-lifecycle.sh scripts/verify-family-dispatch.sh
  manifest/lifecycle-receipt-inventory.schema.yaml
  manifest/deliverable-manifest.schema.yaml manifest/route-profile.schema.yaml
  manifest/run-state.schema.yaml scripts/_lib/route_trust.py
  scripts/_lib/route_attestation.py scripts/_lib/route_redaction.py templates/
  CHANGELOG.md .github/` → empty output, rc=0 (byte-unchanged).
- All 58 changed paths fall within the declared scope lock
  (`scope.allowed_paths` ∪ `scope.allowed_path_patterns` globs
  `review-board/eh9-eh12/**` and `docs/reviews/eh9-eh12-*.md`);
  `scope.forbidden_paths` untouched.
- The changed set is confined to the in-slice allow-list: `examples/eh9-*`,
  `examples/eh12-*`, `scripts/verify-all.sh`, `manifests/eh9-eh12.yaml`,
  `docs/specs/eh9-eh12-spec.md`, `docs/trackers/*`, `docs/logs/*`,
  `docs/reviews/*`, and `review-board/eh9-eh12/**`.

### Spec acceptance matrices + before/after order proof

The spec's EH-9 acceptance matrix (8 rows), EH-12 acceptance matrix (10 rows),
and the mechanical BEFORE/AFTER order-preservation proof
(docs/specs/eh9-eh12-spec.md:57–147) all match the delivered code in
examples/eh9-first-party-round-trip-fixture.py,
examples/eh12-runner-order-fixture.sh, and scripts/verify-all.sh:1701–1741.

### Lifecycle-board framing

This is a provider-limited-fallback lifecycle board (per manifest
`fallback_evidence_mode: provider_limited_fallback`,
`provider_limited_review_exception.strict_p3_certified: false`,
`merge_authority.mode: recommendation_only`), NOT strict-P3. The Gemini seats are
harness-blocked and re-adjudication-queued; GLM holds the D.2 alignment seat
(non-author). This review asserts alignment only — no strict-P3 certification,
no merge authority.

## Concerns (if any)

None. All three required commands pass with rc=0; the frozen production surfaces
are byte-unchanged vs the exact base; the EH-9 fixture's negative controls are
non-vacuous (both fire on removal and on hash corruption, and the bypass guard
stays refused without `LLM_DEV_TEST_FIXTURE=1`); the EH-12 runner preserves
order, headings, and exit semantics; and the spec's acceptance matrices +
before/after proof match the code one-for-one.

## Verdict

Approve

The delivered implementation on `claude/eh9-eh12` aligns with its governing
contract (manifest + spec) on all four alignment-lens axes: EH-9 first-party
round-trip (real entrypoints, non-vacuous negatives, preserved guard, accepted
by `verify-lifecycle --mode provider-limited-fallback`), EH-12 ordered/sequential
table-driven runner with preserved headings + exit handling + one-line EH-9
registration, frozen-scope lock with zero production-surface edits, and spec
acceptance matrices + before/after order proof matching the code. Provider-limited
fallback, warning-only, non-strict-P3 — no merge authority asserted.
