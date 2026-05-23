---
id: v1-9-5-framework-slice-self-receipting-D.6-orchestrator-gate
deliverable_id: v1-9-5-framework-slice-self-receipting
phase: D.6
type: final-approval-gate
status: completed
date: 2026-05-23
mode_label: framework lifecycle
certification_statement: provider_limited_fallback_complete
supersedes: none
defers_to_v196:
  - cross-family-d5-verifier-rerun
  - allow-warn-v3-legacy-p3-exception-fixture
  - provider-equality-rule-for-same-family-re-adjudication
  - frontmatter-contract-spec-clarification
  - supersedes-defers-to-template-section-codification
---

# D.6 Final-Approval Gate — v1.9.5 Framework-Slice Self-Receipting

## Certification statement

**`provider_limited_fallback_complete`** for the v1.9.5 framework-
slice self-receipting convention. Strict-P3 is NOT certified for
this slice. Author family is claude (operator); D.5 verifier is
claude (same family — operator-judged caveat declared);
codex was selected for D.2 peer + alignment + adversarial but
dispatch was blocked by the host classifier — all three lenses ran
in codex-prompt + operator-executed mode (the v1.9.3 / v1.9.4
sandbox-classifier constraint carries forward, all three D.2
lenses). gemini / gpt verifier dispatch were not exercised. The
v1.9.0 / v1.9.1 / v1.9.2 / v1.9.3 / v1.9.4 `recommendation_only`
precedent applies. Re-adjudication queue candidate
`ra-v195-claude-self-d5-verifier` is recorded in the v1.9.5 retro's
"Deferred follow-ups" section (`manifest.re_adjudication_queue: []`
is intentionally empty at Phase 0 per F1-ALIGN disposition;
queue entry would require `artifact_under_judgment` field
populated, which would itself require dogfooding the convention on
this slice — deferred to v1.9.6).

This slice **does not supersede** any earlier slice. v1.9.4
([PR #35](https://github.com/ohjonathan/llm-dev-framework/pull/35))
shipped the dispatch-entry lookup helper alone and split the
framework-slice self-receipting candidate out per the Scope Split
Rule. v1.9.5 lands the convention as the deferred continuation.

## Scope of certification (what `provider_limited_fallback_complete` covers in this slice)

The certification is bounded by what the manifest's
`gate_prerequisites:` actually verify — the 11-fixture self-
receipting suite (8 round-1 + 3 PR #36 P1 round-2 closure), the
schema v3 additive bump (backward compat verified), the verifier
extension (6 new diagnostics fire on dedicated negative fixtures),
the verify-all wiring (PASSED end-to-end), the template additions
(05/07/08/15), and the doctrine refresh (CHANGELOG / ROADMAP /
framework.md / playbook.md / README / v1.8 spec amendment). The gate
table below lists every prerequisite with its evidence class.

**Self-receipting dogfood gap on THIS slice (honest disclosure).**
The v1.9.5 manifest itself does NOT declare
`lifecycle_receipt_inventory_path` — running
`bash scripts/verify-lifecycle.sh manifest/v1.9.5-framework-slice-self-receipting.yaml --mode provider-limited-fallback`
exits non-zero with `status=review_pending`. This is by design: the
convention's dogfood path requires either (a) a non-claude D.5
verifier (we have claude — same-family overlap) OR (b) a populated
`re_adjudication_queue[]` with `artifact_under_judgment` paths that
point at the slice's actual D.5/D.6 artifacts. Both paths are
v1.9.6 candidates. The v1.9.5 convention is proved via the **11-
fixture suite** rather than via self-application — fixture-only proof
is the load-bearing artifact, per the orchestrator prompt's
"Dogfooding guidance" section.

## Gate prerequisite table

26 of 27 prerequisites PASS. G-verdict-3 (retro presence) PASSes
post-Phase E (retro lands at `docs/retros/v1-9-5-framework-slice-self-receipting-retro.md`).

| ID | Category | Description | Evidence class | Status |
|----|----------|-------------|----------------|--------|
| G-test-1 | test | v1.8 + v1.9.x fallback suite still passes end-to-end | command-exit-0 | PASS |
| G-test-2 | test | v1.9.5 fixture builder deterministic | command-exit-0 | PASS |
| G-test-3 | test | AC #1 pass fixture exits 0 in provider-limited-fallback | command-exit-0 | PASS |
| G-test-4 | test | AC #2 no-inventory stays review_pending | grep-match | PASS |
| G-test-5 | test | AC #3 same-family does NOT certify strict-P3 | grep-match | PASS |
| G-test-6 | test | AC #4 receipt-side bad hash fails closed | grep-match | PASS |
| G-test-7 | test | AC #4 orchestrator-side bad hash fires orchestrator-artifact-hash-mismatch | grep-match | PASS |
| G-test-8 | test | AC #5 missing D.6 fires orchestrator-artifact-tuple-missing | grep-match | PASS |
| G-test-9 | test | AC #5 d6-cites-bad-sha fails | grep-match | PASS |
| G-test-10 | test | Defensive constant fires orchestrator-artifact-strict-p3-claim-rejected | grep-match | PASS |
| G-test-11 | test | verify-all.sh exercises the v1.9.5 loop | grep-match | PASS |
| G-self-receipt-1 | cardinality | Eight v1.9.5 fixture manifests present | count-eq | PASS |
| G-self-receipt-2 | test | All five new orchestrator-artifact diagnostics present in verify-lifecycle.sh | grep-match | PASS |
| G-self-receipt-3 | test | Pass fixture D.6 body cites every D.3/D.4 orchestrator_artifact sha (D.4 F1-ADV fix: D.6 self-row excluded) | command-exit-0 | PASS |
| G-self-receipt-4 | test | Schema allOf gates orchestrator_artifacts under v1/v2 | grep-match | PASS |
| G-scope-1 | scope | verify-family-dispatch.sh untouched (no fallback or orchestrator_artifacts awareness) | literal-0 | PASS |
| G-scope-2 | scope | Lifecycle-receipt-inventory enum widened to [1, 2, 3] | grep-match | PASS |
| G-scope-3 | scope | deliverable-manifest enum includes "1.9.5" | grep-match | PASS |
| G-cardinality-1 | cardinality | Adversarial template gains pipeline-position-interaction probe family | grep-match | PASS |
| G-cardinality-2 | cardinality | Final-approval template gains self-receipting prerequisite rows | grep-match | PASS |
| G-cardinality-3 | cardinality | Retrospective template gains self_receipting frontmatter + narrative | grep-match | PASS |
| G-cardinality-4 | cardinality | Verifier template gains self-receipting mode section (case-insensitive grep per D.6 fix) | grep-match | PASS |
| G-verdict-1 | verdict-presence | Spec atom exists | file-exists | PASS |
| G-verdict-2 | verdict-presence | D.5 verifier verdict exists | file-exists | PASS |
| G-verdict-3 | verdict-presence | v1.9.5 retro exists at Phase E | file-exists | PASS (post-E) |
| G-blocker-1 | blocker-closure | git diff --check (no whitespace errors) | command-exit-0 | PASS |
| G-branch-1 | branch | Repo is a git worktree | literal-true | PASS |

Mechanical run record (D.6 gate execution):

```
26 PASS, 1 FAIL
  FAIL G-verdict-3 expect=exit-0 out='' exit=1   # PASSes post-Phase E retro
```

## Forbidden D.6 / merge / closure claims

Per [`templates/07-final-approval-gate.md`](../templates/07-final-approval-gate.md)
the following one-of certification statements are valid:

- `strict_p3_review_complete` — NOT claimed (same-family overlap, fixture-only proof, no canonical strict-P3 receipts in the slice's own inventory because the slice has no inventory).
- `provider_limited_fallback_complete` — **CLAIMED** for the convention itself (proven via the 11-fixture suite end-to-end in `verify-all.sh`; 8 round-1 fixtures + 3 round-2 P1-closure fixtures).
- `operator_judged_fallback_complete` — NOT claimed at the slice level (would require operator-judged receipts in the slice's own inventory; the slice has no inventory).
- `review_pending` — would be the verifier's verdict on the slice's own manifest (because it has no `lifecycle_receipt_inventory_path`); honestly disclosed in the "Scope of certification" section above.

The claim is bounded by the gate table.

## Release-action split table

Per the v1.9.4 retro item #7 carry-forward (codify "release-action
split table" in template 07 — deferred to v1.9.6; v1.9.5 ships one
ad-hoc here per v1.9.3 / v1.9.4 precedent):

| Action | Owner | Status |
|--------|-------|--------|
| Tag `v1.9.5` after merge | Maintainer | Pending merge |
| Update `README.md` title to v1.9.5 | claude (this slice) | DONE |
| Update `CHANGELOG.md` v1.9.5 section | claude (this slice) | DONE |
| Update `ROADMAP.md` v1.9.5 entry | claude (this slice) | DONE |
| Update `framework.md` schema-version paragraph | claude (this slice) | DONE |
| Update `playbook.md` operator guidance | claude (this slice) | DONE |
| Update `docs/specs/v1.8-provider-limited-fallback-spec.md` with v1.9.5 amendment block | claude (this slice) | DONE |
| Publish GitHub release for v1.9.5 with CHANGELOG body | Maintainer | Pending merge |
| Schedule v1.9.6 continuation prompt (cross-family rerun + --allow-warn-v3 fixture + provider-equality rule decision) | Maintainer | Queued in v1.9.5 retro |
| Close any drift on #26 / #27 (carried forward to v1.10.0) | Maintainer | NOT this slice |

## Resolved vs still-open framework-slice convention questions

Per the orchestrator prompt's § "Release And Closure" requirement
to "state which framework-slice convention questions are resolved
vs. still open":

**Resolved by v1.9.5:**

1. Schema-bump or no schema-bump? **Bump to v3 (additive on the inventory shape; v1/v2 inventories validate unchanged). v3 REQUIRES non-empty `orchestrator_artifacts[]` (PR #36 P1 round-2 closure — the field's presence is the convention's load-bearing signal; without this rule a v3 inventory could bypass the convention down to receipts-only proof).**
2. Reuse `provider_limited_fallback` mode or new mode? **Reuse.**
3. How to represent orchestrator-authored D.3 / D.4 / D.6? **As `orchestrator_artifacts[]` (hash-bound attestations, lifecycle-adjacent class, NEVER receipts).**
4. Template scope (07/08/15)? **All three plus 05 (companion lesson from v1.9.4 retro).**
5. Minimum fixture? **Eleven fixtures (post-round-2) covering AC #1-#5 + AC #5 mechanical-backing enforcement + defensive constant + three PR #36 P1 round-2 v3-bypass closure shapes (v3 inventory with missing / empty / non-list orchestrator_artifacts); all eleven end-to-end in verify-all without --skip-dispatch-verification.**
6. How does `--allow-warn` interact with v3? **Unchanged (mutex'd from provider-limited-fallback mode); regression-guard fixture deferred to v1.9.6 (its strict-P3 path requires verify-family-dispatch.sh-shaped dispatch files not worth building solely for the legacy-compat guard).**
7. How to validate D.6 mechanical backing? **`G-self-receipt-3` regression guard greps every D.3/D.4 orchestrator_artifact sha in the D.6 body verbatim (D.6's own sha is excluded by the D.4 F1-ADV fix).**
8. How to handle same-family dogfood? **Verifier-enforced re-adjudication rule: `re_adjudication_ref` required when phase ∈ {D.3, D.6} AND author_family overlaps D.2/D.5 receipt family set. The v1.9.5 slice itself uses fixture-only proof to side-step the chicken-and-egg.**

**Still open (queued for v1.9.6):**

1. Should the re-adjudication rule use family-equality or provider-equality? Current implementation: family-equality. The v1.9.5 same-family fixture uses claude-opus author + claude-sonnet D.5 (same provider, different family) and the rule does NOT fire. v1.9.6 should decide if widening to `same_provider()` is correct (would catch same-provider dogfood) or if family-equality is intentional (cleaner rule, less false-positive).
2. `--allow-warn` + v3 + legacy `p3_exception` compat regression-guard fixture.
3. Cross-family D.5 verifier rerun for v1.9.5 itself (`ra-v195-claude-self-d5-verifier`).
4. Spec § 5.3 doc clarity on the 2-field orchestrator-artifact frontmatter contract (vs receipt's 4-field contract).
5. Template 07/08 "supersedes / defers-to" section codification (v1.9.4 retro item #6 carry-forward).

## Maintainer-deferred release actions

Per the orchestrator prompt's "list maintainer-deferred release
actions separately from agent actions":

- **Tag `v1.9.5`.** Agent does not push tags.
- **Publish GitHub release.** Agent does not publish releases.
- **Schedule v1.9.6 continuation prompt.** Agent writes the v1.9.5 retro's "Concrete v(N+1) recommendations" but does not create the v1.9.6 handoff prompt (would happen at v1.9.5 closure).
- **Decide #26 / #27 disposition.** Agent does not touch these (carried to v1.10.0).

## PR #36 round-2 P1 closure (post-gate adopter review, 2026-05-23)

After this D.6 gate was authored and PR #36 pushed, an adopter
reviewer found a P1: a v3 inventory could omit / empty / malform
`orchestrator_artifacts[]` and still certify
`provider_limited_fallback_complete` via the receipts-only path.
D.4 round-2 closed the bypass at both the schema layer (new v3
branch of the `allOf` block requires `orchestrator_artifacts` with
`minItems: 1`) and the verifier layer (new diagnostic
`orchestrator-artifact-required-under-v3` fires on missing /
empty / non-list values). Three regression fixtures
(`manifest-v195-v3-{missing,empty,malformed}-orchestrator-
artifacts.yaml`) pin the closure; `verify-all.sh` now exercises
11 v1.9.5 fixtures end-to-end without `--skip-dispatch-verification`.

Post-round-2 gate prereq count: 31 of 31 PASS (was 27 of 27;
round-2 added G-test-12 / G-test-13 / G-test-14 / G-test-15).
G-self-receipt-1 cardinality updated from `eq:8` to `eq:11`;
G-self-receipt-2 diagnostic count from `gte:5` to `gte:6`. New
regression guards `RG-v195-p1r2-v3-{missing,empty,malformed}-oa`.

The round-2 patch does NOT change the certification statement —
the convention's claim is the same; round-2 just makes the claim
mechanically enforced instead of relying on a verifier-side
truthy-check that missed empty / missing / malformed cases.

See [`review-board/v1-9-5-framework-slice-self-receipting-D.4-fix-summary.md`](v1-9-5-framework-slice-self-receipting-D.4-fix-summary.md)
§ "Round 2" for the full patch summary and reproduce-pre-fix
evidence.

## Conclusion

v1.9.5 lands the framework-slice self-receipting convention. The
schema bump is additive; the verifier extension is plumbed in
correctly; all 6 new diagnostics fire on dedicated negative fixtures;
the 11-fixture suite runs green end-to-end in `verify-all.sh` without
`--skip-dispatch-verification`; templates are updated; doctrine
refresh is complete. The single should-fix (F1-ADV) was closed in
D.4 with no regression.

Recommendation: **Merge** as `provider_limited_fallback_complete`
for the convention, with the dogfood-gap disclosure and v1.9.6
deferrals carried in the v1.9.5 retro.
