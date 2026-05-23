---
id: v1-9-4-dispatch-entry-lookup-helper-D.6-orchestrator-gate
deliverable_id: v1-9-4-dispatch-entry-lookup-helper
phase: D.6
type: final-approval-gate
status: completed
date: 2026-05-23
mode_label: framework lifecycle
certification_statement: provider_limited_fallback_complete
supersedes: none
defers_to_v195:
  - framework-slice-self-receipting-convention
---

# D.6 Final-Approval Gate — v1.9.4 Dispatch-Entry Lookup Helper

## Certification statement

**`provider_limited_fallback_complete`** for the v1.9.4 dispatch-entry
lookup helper slice. Strict-P3 is NOT certified for this slice. Author
family is claude (operator); D.5 verifier is claude (same family);
codex was selected for D.2 peer + alignment + adversarial but
dispatch was blocked by the host classifier — all three lenses ran in
codex-prompt + operator-executed mode (the v1.9.3 sandbox-classifier
constraint extended from adversarial-only to all-three-lenses).
gemini / gpt verifier dispatch were not exercised. The v1.9.0 /
v1.9.1 / v1.9.2 / v1.9.3 `recommendation_only` precedent applies.
Re-adjudication queue item documented in
[manifest/v1.9.4-dispatch-entry-lookup-helper.yaml#self_review_caveats](../manifest/v1.9.4-dispatch-entry-lookup-helper.yaml).

This slice **does not supersede** any earlier slice. v1.9.3 closed
adopter-review issue #28 cleanly via PR #34; v1.9.4 closes the two
should-fix findings v1.9.3's D.2 codex review deferred (F3-PEER and
F2-ADV) without touching the v1.9.3 hash-binding semantics.

## Scope of certification (what `provider_limited_fallback_complete` covers in this slice)

The certification is bounded by what the manifest's `gate_prerequisites`
actually verify — the fixture matrix, scope guards, cardinality
assertions, verdict-presence checks, and whitespace/branch hygiene
listed in the gate table below. It explicitly does NOT claim that
this slice's own lifecycle artifacts (D.2 codex-prompt verdicts,
D.3 / D.4 / D.5 / D.6 verdicts, retro) are recorded in a lifecycle
receipt inventory.

**`bash scripts/verify-lifecycle.sh manifest/v1.9.4-dispatch-entry-lookup-helper.yaml --mode provider-limited-fallback` exits non-zero with `status=review_pending`.** That is by design and consistent with framework-slice precedent: neither v1.9.0 nor v1.9.2 nor v1.9.3 (and v1.9.1 PR #31 before its supersession) carried its own `lifecycle_receipt_inventory_path`. Framework slices verify themselves through the manifest's gate prerequisites + the canonical fixture matrix, not through receipt-inventoried self-dispatch.

The framework-slice self-receipting gap (a slice that runs its own D.2 / D.5 review-board dispatches AND records them in a `lifecycle_receipt_inventory` the verifier can ingest) is a recognized hole in framework discipline. It is queued as a **v1.9.5 candidate** via a continuation prompt at [docs/handoffs/2026-05-23-v1-9-5-framework-slice-self-receipting-orchestrator-prompt.md](../docs/handoffs/2026-05-23-v1-9-5-framework-slice-self-receipting-orchestrator-prompt.md). v1.9.4 does not close it; calling that out here is the honest version of the certification.

## Scope split — framework-slice self-receipting deferred

Per the [v1.9.4 orchestrator prompt's § "Scope Split Rule"](../docs/handoffs/2026-05-23-v1-9-4-dispatch-lookup-and-self-receipts-orchestrator-prompt.md):

> Split self-receipting to v1.9.5 if any are true:
> - It needs new lifecycle statuses.
> - It changes strict-P3 requirements.
> - It requires broad template rewrites.
> - It requires migration of old framework slice manifests.
> - It cannot be dogfooded honestly in this run.

Phase A judged that **three** split criteria applied:

1. **New lifecycle statuses.** Self-receipting framework slices need
   to model orchestrator-authored D.3 / D.4 / D.6 verdicts as receipts;
   these don't fit the existing strict-P3 `(phase, role, family, round)`
   receipt model cleanly.
2. **Broad template rewrites.** Templates 07 / 08 / 15 would need a
   "self-receipted framework slice" variant section.
3. **Cannot be dogfooded honestly.** The chicken-and-egg problem: the
   slice's own D.2 / D.5 review evidence must exist before it can be
   receipted. Bootstrapping inside one slice creates synthetic-success-
   status risk.

Per the orchestrator prompt's split-out rule, v1.9.4 ships the lookup
helper alone. The v1.9.5 continuation prompt lives at
[docs/handoffs/2026-05-23-v1-9-5-framework-slice-self-receipting-orchestrator-prompt.md](../docs/handoffs/2026-05-23-v1-9-5-framework-slice-self-receipting-orchestrator-prompt.md).
Manifest, spec, CHANGELOG, ROADMAP, README, framework.md, and the v1.8
spec amendment all carry the deferral note.

## Gate table

| Prerequisite | Category | Evidence class | Command | Result |
| --- | --- | --- | --- | --- |
| v1.8 + v1.9.x fallback fixture suite regenerates and `verify-all` passes (G-test-1) | test | command-exit-0 | `python3 examples/v1_8-fallback-fixtures/_build_fixtures.py && bash scripts/verify-all.sh` | **PASSED** |
| Positive lookup fixture (wrong-first/correct-second) PASSES (G-test-2) | test | command-exit-0 | `bash scripts/verify-lifecycle.sh examples/v1_8-fallback-fixtures/manifest-v18-fallback-lookup-wrong-first-correct-second.yaml --mode provider-limited-fallback` | **PASSED** (exit 0, `provider_limited_fallback_complete`) |
| Ambiguity fixture emits `dispatch-entry-not-found` (G-test-3) | test | command-exit-0 | `bash scripts/verify-lifecycle.sh examples/v1_8-fallback-fixtures/manifest-v18-fallback-lookup-no-match-ambiguous.yaml --mode provider-limited-fallback 2>&1 \| grep -c 'dispatch-entry-not-found'` | **PASSED** (≥1 match) |
| Covering-mirror lookup fixture PASSES (G-test-4) | test | command-exit-0 | `bash scripts/verify-lifecycle.sh examples/v1_8-fallback-fixtures/manifest-v18-fallback-lookup-covering-wrong-first.yaml --mode provider-limited-fallback` | **PASSED** (exit 0, F3-PEER symmetry confirmed) |
| v1.9.3 D.4 missing-artifact-sha fixture still rejects with `dispatch-entry-not-found.*artifact_sha256 is missing` (G-test-5) | test | command-exit-0 | grep | **PASSED** (≥1 match) |
| v1.9.1 positive fixture still PASSES (G-test-6) | test | command-exit-0 | `bash scripts/verify-lifecycle.sh examples/v1_8-fallback-fixtures/manifest-v18-external-cli-fell-back-to-no-cli.yaml --mode provider-limited-fallback` | **PASSED** |
| `verify-all.sh` exercises 4 v1.9.4 lookup fixtures (G-test-7) | test | command-exit-0 | grep | **PASSED** (4 matches: wrong-first/correct-second, no-match-ambiguous, covering-wrong-first, exact-failed-loose-completed) |
| PR #35 P1 fixture fails closed with `entry status='failed' not in recognized completion set` (G-test-8) | test | command-exit-0 | grep | **PASSED** (1 match — tier-terminal-on-structural-match closure) |
| `verify-family-dispatch.sh` remains strict for external-cli (G-scope-1) | scope | command-exit-0 | `grep -c 'provider-limited-fallback\|operator-judged-fallback' scripts/verify-family-dispatch.sh` returns `0` | **PASSED** (G-scope-1 invariant from v1.9.1 preserved) |
| Shared helper has single point of definition (G-scope-2) | scope | command-exit-0 | `grep -c '^def _match_dispatch_entry' scripts/verify-lifecycle.sh` returns `1` | **PASSED** |
| 11 v1.9.x fallback fixtures present, including PR #35 P1 fixture (G-cardinality-1) | cardinality | command-exit-0 | `ls examples/v1_8-fallback-fixtures/manifest-v18-external-cli-fell-back-to-no-cli.yaml examples/v1_8-fallback-fixtures/manifest-v18-fallback-*.yaml \| wc -l` returns `11` | **PASSED** |
| 3 `v1.9.4 lookup-helper call` sentinels (G-cardinality-2) | cardinality | command-exit-0 | `grep -c 'v1.9.4 lookup-helper call' scripts/verify-lifecycle.sh` returns `3` | **PASSED** (one each at strict / expected-fallback / covering-fallback sites) |
| Spec atom exists (G-verdict-1) | verdict-presence | command-exit-0 | `test -f docs/specs/v1.9.4-dispatch-entry-lookup-helper-spec.md` | **PASSED** |
| D.5 verifier verdict exists (G-verdict-2) | verdict-presence | command-exit-0 | `test -f review-board/v1-9-4-dispatch-entry-lookup-helper-D.5-claude-verifier.md` | **PASSED** |
| v1.9.5 continuation prompt exists (G-verdict-3) | verdict-presence | command-exit-0 | `test -f docs/handoffs/2026-05-23-v1-9-5-framework-slice-self-receipting-orchestrator-prompt.md` | **PASSED** (self-receipting split-out artifact) |
| No whitespace errors (G-blocker-1) | blocker-closure | command-exit-0 | `git diff --check` | **PASSED** |
| Repository is a git worktree (G-branch-1) | branch | command-exit-0 | `git rev-parse --is-inside-work-tree` returns `true` | **PASSED** |

All eighteen gate prerequisites pass (sixteen original + G-test-8 + new G-cardinality bump from 10 to 11 fixtures).

## D.2 findings — closure ledger

| D.2 finding | Severity | Closure phase | Evidence |
|---|---|---|---|
| F1-PEER (strict-loop discards `_strict_info`) | should-fix | D.4 | strict site now emits "multiple completed entries... none hash-match the strict receipt" flavor of `dispatch-entry-not-found` when `info["ambiguous"]` is True; no new diagnostic name |
| F1-ADV (same root as F1-PEER) | should-fix | D.4 | same fix as F1-PEER |
| F1-ALIGN (spec § 4.1 pseudocode arity) | should-fix | D.4 | spec § 4.1 pseudocode now uses positional `_select` calls + explicit `nonlocal rejected_status_first` callout |
| F2-ALIGN (stale `hash_match_score` in manifest assertion) | nit | D.4 | manifest cardinality_assertion `helper scores candidate hash-matches` now greps `_dispatch_entry_score` only |
| F2-PEER (helper docstring score-field exclusion comment) | nit | DEFERRED to retro | retro § Concrete v(N+1) recommendations |
| F3-PEER (`_select` unreachable fallthrough) | nit | DEFERRED to retro | retro § Concrete v(N+1) recommendations |
| F2-ADV (`_dispatch_entry_score` doesn't score `dispatch_method`) | nit | DEFERRED to retro | retro § Concrete v(N+1) recommendations |
| F3-ALIGN ("Released" tagging convention) | informational | NO FIX | retro § Concrete v(N+1) recommendations |

## D.2 blockers — none

No blockers. All three D.2 verdicts approve-with-fixes. The
adversarial pass caught all seven mandatory attack vectors + three
additional probes; the helper does not introduce a bypass or
weaken any v1.9.3 diagnostic.

## Reproduce-pre-fix evidence

F2-ADV positive case (V1 — wrong-first/correct-second on D.5):

```
PRE-FIX (v1.9.3 verifier): EXIT=1, dispatch-artifact-hash-mismatch + dispatch-artifact-path-mismatch
                            (BUG: first-match-wins picked Entry 1)
POST-FIX (v1.9.4 D.4 HEAD): EXIT=0, status=provider_limited_fallback_complete
                            (FIX: helper picks Entry 2 — score 3 > score 1)
```

F2-ADV failure case (V2 — no-match-ambiguous):

```
PRE-FIX (v1.9.3 verifier): EXIT=1, three diagnostics (prompt-mismatch + artifact-hash + artifact-path)
                            (FAIL but ordering-dependent and uninformative)
POST-FIX (v1.9.4 D.4 HEAD): EXIT=1, dispatch-entry-not-found ... multiple entries ... none hash-match
                            (FIX: single diagnostic, content-bound semantics, no new diagnostic name)
```

F3-PEER (V3 — covering-mirror, B.1 adversarial):

```
PRE-FIX (v1.9.3 verifier): EXIT=1, dispatch-artifact-hash-mismatch + dispatch-artifact-path-mismatch
                            (BUG: covering loop also first-match-wins; F3-PEER inconsistency
                             with expected loop preserved structurally even if invisible
                             on dispatch_id-aligned data)
POST-FIX (v1.9.4 D.4 HEAD): EXIT=0, status=provider_limited_fallback_complete
                            (FIX: covering loop uses the same helper as expected loop,
                             reaching the same decision)
```

F3-PEER structural source diff:

```
v1.9.3 expected loop: exact dispatch_id → family/role-only           (NO legacy_prefix tier)
v1.9.3 covering loop: exact dispatch_id → legacy_prefix → family/role
v1.9.4 (both loops): one call to _match_dispatch_entry(..., allow_legacy_prefix=True, allow_family_role_fallback=True)
```

See [D.5 verifier verdict](v1-9-4-dispatch-entry-lookup-helper-D.5-claude-verifier.md)
§ "Reproduce-pre-fix protocol" for the literal commands and full
output.

## Release-action split table

| Action | Performed in session? | Deferred to maintainer? | Notes |
| --- | --- | --- | --- |
| `git commit` (Phase 0/A + C bundled; D.2 + D.3 + D.4 follow) | Yes (orchestrator) | No | Phases committed incrementally on `slice/v1.9.4-dispatch-entry-lookup-helper`. |
| `git tag v1.9.4` | No | Yes | Maintainer to tag after merge to main. |
| `git push origin slice/v1.9.4-dispatch-entry-lookup-helper` | No | Yes | Maintainer to push for PR. |
| Open v1.9.4 PR | No | Yes | Maintainer authority. |
| GitHub release v1.9.4 | No | Yes | Maintainer to draft release notes from `CHANGELOG.md` v1.9.4 section. |
| Re-affirm deferral of #26, #27 | Yes | No | Recorded in CHANGELOG / ROADMAP v1.9.4 sections. |

## Self-review caveat (P13 declaration)

Author family = claude. D.5 verifier family = claude. Single-family
overlap declared in `manifest/v1.9.4-dispatch-entry-lookup-helper.yaml`
`self_review_caveats`. D.2 cross-family rigor came from codex-prompt-
shaped reviews; on this host all three D.2 lenses were operator-
executed because `codex exec` dispatch was blocked by the host
classifier (the v1.9.3 sandbox-classifier issue from § "Surprises"
extended from adversarial-only to all three lenses). The codex-prompt
+ operator-executed mode is honest under `recommendation_only`. The
raw codex prompts are preserved at
[`.scratch-v1-9-4/d2-{peer,alignment,adversarial}-prompt.md`](../.scratch-v1-9-4/).

Re-adjudication queue items:

- **id**: `ra-v194-claude-self-d5-verifier`
- **artifact_under_judgment**: `review-board/v1-9-4-dispatch-entry-lookup-helper-D.5-claude-verifier.md`
- **status**: pending — re-run D.5 with gemini or gpt verifier when
  available.

- **id**: `ra-v194-codex-d2-not-dispatched`
- **artifact_under_judgment**: `review-board/v1-9-4-dispatch-entry-lookup-helper-D.2-codex-{peer,alignment,adversarial}.md`
- **status**: pending — re-run codex D.2 dispatches when sandbox
  classifier issue is resolved (or via wrapper the classifier
  permits).

## PR #35 round-2 addendum — reviewer P1 closure (tier-terminal-on-structural-match)

After this gate's first cut (commit `70a54dd`), adopter review of
[PR #35](https://github.com/ohjonathan/llm-dev-framework/pull/35)
surfaced a soundness regression I introduced in this slice: an
exact-id dispatch entry with `status: failed` silently fell through
to the family/role tier, where an unrelated `completed` entry could
back the receipt (provider_limited_fallback_complete on a receipt
whose own dispatch entry failed).

Round-2 fix:

- `_match_dispatch_entry` refactored to use a `_tier_resolve`
  helper. Each tier collects structural matches FIRST (regardless of
  status); any structural match makes the tier terminal — no
  fallthrough to looser tiers. The status filter applies inside the
  fired tier; status-rejected structural matches return None with
  `rejected_status_first` populated (no new diagnostic name).
- Strict caller adds a `rejected_status_first` branch for symmetry
  with expected-fallback and covering-fallback.
- New regression fixture
  `manifest-v18-fallback-lookup-exact-failed-loose-completed.yaml`
  pins the bypass; wired into `v1_9x_fallback_fixtures`. Total
  fallback fixture count now 11 (was 10).
- New gate prerequisite `G-test-8` and regression guard
  `RG-pr35-p1-tier-terminal` mechanically enforce the closure.
- Spec § 4 / § 4.1 updated to document tier-terminal-on-structural-
  match.
- D.4 fix summary, D.5 verifier verdict, retro, and this gate
  updated with the round-2 narrative.

Verification: `verify-all: PASSED`; the bypass reproduction exits 1
with `dispatch-entry-not-found: ... entry status='failed' not in
recognized completion set ...`. See
[D.4 round 2](v1-9-4-dispatch-entry-lookup-helper-D.4-fix-summary.md#d4-round-2--pr-35-reviewer-p1-tier-terminal-on-structural-match)
and
[D.5 round 2](v1-9-4-dispatch-entry-lookup-helper-D.5-claude-verifier.md#round-2--pr-35-reviewer-p1-tier-terminal-on-structural-match).

Framework lesson (logged in the retro): the v1.9.4 D.2 adversarial
matrix's seven mandatory vectors + three additional probes did NOT
include the "tier with structural match but all status-rejected +
looser cover" vector class. Future D.2 adversarial probes should
include vectors that exercise the interaction between tier
fallthrough and per-tier status filtering.

## Verdict

**Approve for v1.9.4 release tag** with the certification statement
above. The PR #35 reviewer P1 bypass is closed in round 2 with full
documentation, regression pin, and mechanical gate enforcement.
Maintainer to push the round-2 commit to the existing PR branch,
review, merge, tag, and draft GitHub release.

v1.9.4 closes the two should-fix findings v1.9.3 deferred (F3-PEER +
F2-ADV) via a shared `_match_dispatch_entry` helper AND the PR #35
reviewer P1 bypass via tier-terminal-on-structural-match. No
blockers remain; no regressions; no new diagnostic names. Framework-
slice self-receipting deferred to v1.9.5 with a continuation prompt.
