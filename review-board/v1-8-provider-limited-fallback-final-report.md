---
id: v1-8-provider-limited-fallback-final-report
deliverable_id: v1-8-provider-limited-fallback
type: final-report
status: draft
date: 2026-05-21
target_release: v1.8.0
issues:
  - https://github.com/ohjonathan/llm-dev-framework/issues/10
---

# v1.8.0 Provider-Limited Fallback — Final Implementation Report

## Branch + commits

- **Branch:** `codex/v1.8-provider-limited-fallback`
- **Base:** `main` at `3faafec` (Add v1.8 provider-limited fallback prompt)
- **Status:** D.6 gate signed by Jonathan Oh on 2026-05-21; commit
  staged on `codex/v1.8-provider-limited-fallback`; push to origin
  + PR creation pending explicit maintainer authorization.

## Files changed (grouped by category)

### Schemas (2)

- `manifest/deliverable-manifest.schema.yaml` — v1.8.0 enum entry
  +1, top-level fields (harness_blocked_families[],
  harness_blocked_providers[], fallback_evidence_mode,
  provider_limited_review_exception, re_adjudication_queue[]),
  three `allOf` cross-claim guards.
- `manifest/lifecycle-receipt-inventory.schema.yaml` —
  schema_version enum widened to [1, 2], two optional booleans
  (operator_judged, mechanical_stub), optional fallback_disclosure
  block, top-level `allOf` guarding v1 inventories against v2-only
  fields.

### Scripts (4)

- `scripts/verify-lifecycle.sh` — `--mode provider-limited-fallback`
  + manifest-side blockage evidence validation + supplemental
  non-canonical receipt validation + discharge cascade + 5 new
  recovery classes + new terminal statuses.
- `scripts/verify-re-adjudication.sh` — new; queue invariants
  validator (id uniqueness, artifact existence, blocked_family_ref
  resolution, status closure rules).
- `scripts/llm-dev` — `verify-lifecycle` accepts `--mode`; new
  `re-adjudication list|verify` subcommand; usage block updated.
- `scripts/verify-all.sh` — wires v1.8 fallback fixture loop + re-
  adjudication fixture loop.

### Templates (2)

- `templates/07-final-approval-gate.md` — one-of certification
  statement table; fallback-complete acceptance path added to the
  Forbidden D.6 / merge / closure claims section.
- `templates/08-retrospective.md` — fallback_evidence_mode +
  harness_blocked_families + re_adjudication_queue_open_items +
  re_adjudication_queue_closed_items + upgrade_path rows added to
  the Lifecycle backing artifacts section.

### Public docs (5)

- `framework.md` — new § F38 (Provider-limited fallback lifecycle
  mode) defining the four non-certified outcomes + manifest +
  receipt + tooling surface.
- `README.md` — title bumped to v1.8.0 (draft); status note added.
- `CHANGELOG.md` — v1.8.0 Draft entry above v1.7.1, with full
  workstream breakdown + honest-provenance note.
- `ROADMAP.md` — v1.8.0 section rewritten from reservation to draft;
  workstream summary + out-of-scope deferrals.
- `PROVENANCE.md` — new "Honest-provenance note: v1.8.0
  implementation lifecycle" section.

### Lifecycle artifacts (5)

- `manifest/v1.8-provider-limited-fallback.yaml` — deliverable
  manifest (stamps `manifest_version: "1.7.1"`; v1.5.1
  `p3_exception` warning-only bootstrap).
- `docs/specs/v1.8-provider-limited-fallback-spec.md` — new spec
  atom (7 sections + 3 watch-item anchors).
- `docs/trackers/v1-8-provider-limited-fallback.md` — phase tracker.
- `docs/retros/v1-8-provider-limited-fallback-retro.md` — Phase E
  retrospective with full Lifecycle backing artifacts section.
- `review-board/v1-8-provider-limited-fallback-D.5-claude-opus-verifier.md`
  — same-family self-verifier artifact.
- `review-board/v1-8-provider-limited-fallback-final-approval.md` —
  D.6 gate (draft; pending maintainer signature).

### Fixtures (~30 new files)

- `examples/v1_8-fallback-fixtures/` — 8 manifests + 8 receipts + 9
  artifacts + 9 transcripts + 2 blockage-evidence files + 1
  fixture-dispatch-intent + 1 fixture-dispatch-result + 1
  `_build_fixtures.py` regeneration helper.
- `examples/re-adjudication-fixtures/` — 5 manifests + 1 fixture
  artifact + 1 superseding artifact.

**Total: ~50 files changed / created across the slice.**

## Issue #10 coverage table

| Issue #10 bullet                                                | Status     |
|-----------------------------------------------------------------|------------|
| Formalize provider-limited fallback mode (first P0 bullet)      | COMPLETE   |
|   • harness_blocked_families[] manifest field                   | COMPLETE   |
|   • provider_limited_review_exception lifecycle mode            | COMPLETE   |
|   • verify-lifecycle distinguishes honest fallback              | COMPLETE   |
|   • Receipt categories: canonical/fallback/operator-judged/stub | COMPLETE   |
|   • Re-adjudication queue                                       | COMPLETE   |
| Add cross-repo dependency probes (P0)                            | DEFERRED   |
| Add merge-authority action grammar (P0)                          | DEFERRED   |
| Add review-family accounting and break-point rules (P1)          | DEFERRED   |
| Add Phase E live-doc hygiene gates (P1)                          | DEFERRED   |
| Add staging/path verification (P1)                               | DEFERRED (partially shipped in v1.7.1) |
| Add adversarial fresh-surface prompt requirement (P1)            | DEFERRED   |
| Add a closeout-proof deliverable type (P1)                       | DEFERRED   |
| Gate-only invariant metadata (P2)                                | DEFERRED   |
| Convergence metrics (P2)                                         | DEFERRED   |

**Issue #10 remains OPEN.** v1.8.0 closes the first P0 bullet only.
Per the orchestrator prompt §"Final Report Requirements": "The
report must not say #10 is closed unless the full issue body is
satisfied or the maintainer has split the remaining scope."

## Backward-compatibility statement

Every v1.0.0 – v1.7.1 manifest, dispatch result, lifecycle receipt,
adopter fixture, and committed example continues to validate
unchanged:

- `manifest_version` enum widened additively (no prunes).
- `lifecycle-receipt-inventory.schema_version` enum widened
  additively from `[1]` to `[1, 2]`; v1 receipts cannot carry
  v2-only fields (schema enforces).
- All new manifest fields are optional.
- All new receipt fields (operator_judged, mechanical_stub,
  fallback_disclosure) are optional and require schema_version: 2
  to be set.
- The legacy v1.5.1 `p3_exception` block remains valid for adopters
  who do not need the v1.8.0 surface; mutually exclusive with the
  new `provider_limited_review_exception` block (one or the other,
  not both, on a single manifest).
- `verify-lifecycle.sh --mode strict-p3` preserves every v1.7.x
  exit code and stderr match string byte-for-byte; the new mode is
  opt-in.
- All 12 existing lifecycle-receipt fixtures preserve their
  declared exit codes (verified by `scripts/verify-all.sh`).

## Validation output summary

```
$ bash scripts/verify-shellcheck.sh
verify-shellcheck: OK (38 scripts clean at severity=warning)

$ bash scripts/verify-version-bump.sh
verify-version-bump: OK (CHANGELOG latest '1.5.1' ∈ enum [...]; all 10 historical version(s) preserved)

$ bash scripts/verify-all.sh
... (38 checks pass) ...
verify-all: PASSED

$ git diff --check
git diff --check: clean

$ LLM_DEV_TEST_FIXTURE=1 bash scripts/verify-lifecycle.sh \
    examples/v1_8-fallback-fixtures/manifest-v18-valid-fallback.yaml \
    --mode provider-limited-fallback --skip-dispatch-verification
verify-lifecycle: status=provider_limited_fallback_complete

$ ! LLM_DEV_TEST_FIXTURE=1 bash scripts/verify-lifecycle.sh \
    examples/v1_8-fallback-fixtures/manifest-v18-valid-fallback.yaml \
    --mode strict-p3 --skip-dispatch-verification
verify-lifecycle: status=manifest_valid (rejected — fallback_evidence_mode != strict_p3)
```

## Strict-P3 disclosure

**This implementation slice does NOT carry strict-P3 certification.**
The v1.8 manifest stamps `manifest_version: "1.7.1"` and uses the
v1.5.1 warning-only `p3_exception` block (bootstrap path). Codex was
harness-blocked (FW-DEFICIENCY-001) and was NOT dispatched; Gemini
was NOT invoked. The canonical B.1 / B.3 / D.2 / D.3 / D.5 multi-
family review board did NOT run. The D.5 verifier
(`review-board/v1-8-provider-limited-fallback-D.5-claude-opus-verifier.md`)
is a same-family same-session self-verifier carrying explicit
`provider_limited_fallback: true` frontmatter + warning-only banner.

Mechanical verifiers (verify-all.sh, verify-shellcheck.sh, verify-
version-bump.sh, git diff --check, the 16 new fixture cases) cover
correctness of the wrapper / verifier / schema / template / doc
changes. No cross-family review attests to the implementation
choices. The v1.5.1 `p3_exception` block makes this state explicit;
adopters running v1.8.0+ can use the richer
`provider_limited_review_exception` block in their own manifests
(this lifecycle cannot dogfood it — bootstrap problem).

See PROVENANCE.md § "Honest-provenance note: v1.8.0 implementation
lifecycle" for the canonical statement.

## Remaining risks

1. **Same-provider self-verifier judgment.** The D.5 verifier is
   author-family (claude-opus). The implementation could carry
   undetected blind spots that a cross-family verifier would have
   caught. Mitigation: 16 fixture cases exercise the verifier-mode
   behavior end-to-end; backward-compat is mechanically verified
   against 12 v1.7.x fixtures byte-for-byte. Residual risk: any
   design issue NOT exercised by the fixture matrix.
2. **Bootstrap dogfooding.** The v1.8 fields cannot be used by the
   v1.8 manifest itself. First adopter manifest stamping
   `manifest_version: "1.8.0"` will be the first true exercise of
   the schema-level validation; if a corner case surfaces there,
   a v1.8.1 patch slice may be needed.
3. **FW-DEFICIENCY-001 unchanged.** v1.8.0 formalizes honest
   handling of codex blockage but does NOT restore codex CLI
   access. Subsequent slices that depend on real codex dispatch
   will need the underlying harness issue addressed.
4. **Re-adjudication queue is one-way.** A queue item marked
   superseded must reference superseding evidence; the verifier
   does NOT cross-check that the superseding evidence actually
   covers the same (phase, role) that the original judgment
   covered. Mitigation: maintainer review at close time.

## Recommended next slice

Per the orchestrator prompt §"Suggested Next Slice After v1.8.0":
**cross-repo dependency probes** + **merge-authority action grammar**
(the next P0 cluster from #10). These are the two remaining P0
bullets and address recurring failure modes from the company-os
Phase 1 retro (PR #14 against superseded ontology-engine PR #5;
ambiguous "mark ready and merge when satisfied" prompts).

Keep them together only if scope stays focused; otherwise split
into separate v1.9.0 and v1.10.0 releases.
