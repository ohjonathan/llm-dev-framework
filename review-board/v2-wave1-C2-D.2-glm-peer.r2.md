---
phase: D.2
role: peer
family: glm
deliverable_id: v2-wave1-c2
status: completed
---

# Board B Peer Review — V2-C2 additive `coverage_complete` D.6 gate (#86), post-D.4

## Verdict

Request changes

The additive architecture is sound and every Board-B charter invariant holds and
is mechanically proven (Falsifier-B byte-identity, SC-3 drift ⇒ nonzero, §7.2
tree-identity on **both** endpoints, absent⇒false across the §3.2 matrix, §6
override⇒false). The D.4 round (commit `9ebb73aa`) cleanly closed the prior
codex/glm blockers — B1 `path_coverage` + explicit `coverage_complete`, B2
`target_treeish` tree-identity, B3 tree/scope digest recompute+verify + empty-
scope rejection. Both example fixtures and `verify-coverage.sh` pass green.
**But the headline `coverage_complete := diff_quiet AND NOT sha_ack_override`
guarantee — derive-never-trust — is exercised only on the happy path; no
fixture proves the recompute *catches* a lying `coverage_complete: true` on
genuine drift, and the committed "drift" fixture denies on the self-asserted
`false`, not on a recomputed drift.** Add the missing negative fixture, wire the
conjunct into CI, and close two residual §5/§1.1 verifier rules. All fixes are
additive-only — they can only make coverage stricter.

## What I ran

- `bash examples/v2-c2-coverage-gate-fixture.sh` → PASS (6/6 cases).
- `bash examples/v2-c2-falsifier-b-strict-core-fixture.sh` → PASS
  (strict_p3_core verdict set byte-identical v1↔v2; corpus non-degenerate;
  allowed-divergence block shows the drift DENY lives only on the coverage face).
- `bash scripts/verify-coverage.sh` → OK (schema valid draft-07, drift manifest
  validates, Falsifier-B + digest-injectivity pass, coverage-drift exits
  stable across the wave boundary).
- `git diff --exit-code -- manifest/coverage-manifest.schema.yaml` → byte-clean
  (FROZEN home untouched by Wave 1, as required).
- Direct gate invocations tracing the exact denial site of each fixture case
  (the basis for R1 below).

## Strengths (design quality, clarity)

- **Clean additive separation.** `coverage_gate()` ([scripts/verify-d6-gate.sh:388](scripts/verify-d6-gate.sh)) returns 3
  (not-applicable) when no coverage manifest is resolvable and falls through
  byte-for-byte to the pre-C2 `strict_p3_core` delegation. Falsifier B proves
  this *mechanically* by diffing the v1-vs-v2 exit sets over a non-degenerate
  corpus that mixes accept and reject — the strongest form of the guardrail.
  The coverage manifest is cleanly distinct from the deliverable/lifecycle
  `--manifest` (separate `--coverage-manifest` flag + `coverage_manifest_path`
  frontmatter key, resolved relative to the artifact dir).
- **Derive-never-trust is correctly *implemented* for the diff face.** The gate
  recomputes `git diff --quiet <reviewed_treeish> HEAD -- <pathspec>`
  ([scripts/verify-d6-gate.sh:799](scripts/verify-d6-gate.sh)) and ignores the
  self-asserted `coverage_complete` and the recorded `quiet`, surfacing
  `self_asserted_complete=… recorded_quiet=… — recomputed, not trusted` in the
  audit message ([scripts/verify-d6-gate.sh:815](scripts/verify-d6-gate.sh)).
- **§6 override short-circuit is correctly ordered** — runs *before* the diff
  recompute ([scripts/verify-d6-gate.sh:548](scripts/verify-d6-gate.sh)), so
  `sha_ack_override` present ⇒ deny regardless of the diff. Tested (case 4).
- **§7.2 tree-identity on BOTH endpoints** (B2 closed) —
  [scripts/verify-d6-gate.sh:590-605](scripts/verify-d6-gate.sh) type-checks
  `reviewed_treeish` and `target_treeish`; commit-SHA rejected (case 5).
- **B3 digest binding is recomputed, not trusted.**
  [scripts/verify-d6-gate.sh:615-791](scripts/verify-d6-gate.sh) recomputes
  `reviewed_tree_digest` + `review_scope_digest` from live git + the declared
  pathspec (NUL-delimited tree listing, length-prefixed scope — the §7.1
  injective preimages) and rejects a forged/empty scope before accepting the
  diff. This is a genuine strictness *addition* over the pre-D.4 gate.
- **Failure messaging is specific and actionable** — each denial names the exact
  reason, names the objects, and cites the L2 section (`§3.2`, `§4`, `§6`,
  `§7.1`, `§7.2`), so an adopter can map a DENY to its remediation directly.
- **Security boundary holds** — the Reproduction column is never shelled out;
  manifest fields are read by a constrained python reader emitting a fixed
  tab-protocol; pathspecs are passed as data after `--`; the B3 reader takes
  `ls-tree` bytes via temp files (NUL survives), never via eval.

## Request-changes findings

### R1 — derive-never-trust NEGATIVE is unexercised; "drift" fixture mislabels its denial cause (material)

This is the central property of the design (L2 §3: "Closure is the recomputed
result, never the stored bit"), and it is only tested on the happy path. I
traced all six `v2-c2-coverage-gate-fixture.sh` cases to their *actual* denial
site:

| Case | Denies at (gate step) | Reaches diff-quiet recompute? |
|---|---|---|
| 1 CLEAN (`coverage_complete: true`, quiet) | — (derives true) | **yes — happy path only** |
| 2 DRIFT (`coverage_complete: false`) | self-assertion check, [verify-d6-gate.sh:562](scripts/verify-d6-gate.sh) | no |
| 3 ABSENT (no `coverage_complete`) | absent-check, [:558](scripts/verify-d6-gate.sh) | no |
| 4 OVERRIDE (`sha_ack_override` present) | override short-circuit, [:548](scripts/verify-d6-gate.sh) | no |
| 5 COMMIT-SHA (commit OID) | tree-identity, [:594](scripts/verify-d6-gate.sh) | no |
| 6 CONTROL (no coverage manifest) | n/a (returns 3) | no |

The diff-quiet recompute ([:799-808](scripts/verify-d6-gate.sh)) runs only in
case 1, where `self_asserted == derived == true`. **No fixture supplies
`coverage_complete: true` over a genuinely drifted tree to prove the recompute
*CATCHES* a lying/stale `true`** — i.e. the one scenario derive-never-trust
exists for is unexercised. The drift manifests make this worse, not better:

- [examples/v2-c2-coverage-manifest-drift.yaml:57](examples/v2-c2-coverage-manifest-drift.yaml) self-asserts `coverage_complete: false`, so the
  gate denies at the self-assertion check and **never runs `git diff`**.
- That manifest's header claims "Self-asserted false (and the engine DERIVES
  false too)" ([v2-c2-coverage-manifest-drift.yaml:56](examples/v2-c2-coverage-manifest-drift.yaml)) — but the engine does *not* derive
  false here; it short-circuits on the self-asserted `false`. The documented
  causal story (`:13` "⇒ NOT quiet ⇒ coverage_complete=false") does not match
  the actual denial reason emitted (`coverage_complete is not true (L2 §3.2)`).
- The gate fixture's case-2 label "drift (empty tree vs HEAD)" + comment
  ([v2-c2-coverage-gate-fixture.sh:13-16](examples/v2-c2-coverage-gate-fixture.sh)) implies the denial is the recomputed diff;
  it is not.

Fix (additive-only): add a case that self-asserts `coverage_complete: true`
(schema-B1-valid: `quiet: true` recorded + proof fields), carries **correct**
§7.1 digests recomputed over a drifted `reviewed_treeish` (e.g. the canonical
empty tree `4b825dc6…`), and asserts the gate **denies at the diff-quiet
recompute** (the `diff NOT quiet ⇒ coverage_complete:false` message,
[:806](scripts/verify-d6-gate.sh)). This is the only negative that reaches the
recompute, so it is the only fixture that actually *proves* derive-never-trust.
Then correct the two misleading drift comments to state the real denial cause
(honest about *which* gate step fired). Without this, a future regression that
made the recompute trust the stored bit would pass every committed case.

### R2 — CI wiring still absent; the coverage conjunct has no regression guard (material, carried from prior round, NOT addressed by D.4)

Neither `examples/v2-c2-coverage-gate-fixture.sh` nor
`examples/v2-c2-falsifier-b-strict-core-fixture.sh` is invoked from
`scripts/verify-all.sh` (no `v2-c2` string appears there). The
`d6_strict_fixtures` loop ([verify-all.sh:1177-1185](scripts/verify-all.sh)) registers drift/passing/missing-row entries but **none
supply `--coverage-manifest`**, so the coverage conjunct is inert in every CI
case: the `d6-strict-fixture-coverage-drift.md|--strict-p3|1` entry's exit 1
comes from the frontmatter-resolved `coverage-drift-manifest.yaml`, which
self-asserts `coverage_complete: false` and denies at the self-assertion check
(§3.2) — not from the recomputed coverage face. An adopter running
`bash scripts/verify-all.sh` therefore never exercises the conjunct that is the
whole point of #86, and a coverage-face regression would be silent in CI.

Fix: invoke both C2 fixtures from `verify-all.sh`; and add at least one
`--coverage-manifest` entry to the `d6_strict_fixtures` loop (a CLEAN manifest
expecting exit 0, plus the drift manifest expecting exit 1) so the coverage face
is regression-guarded alongside `strict_p3_core`.

### R3 — §5 code-only exclude-prefix rule still unenforced (should-fix, partial close from prior round)

D.4 added empty-scope rejection ([:779-782](scripts/verify-d6-gate.sh), good), but
the §5 normative Wave-1 verifier rules at
[docs/v2/specs/v2-wave0-l2-coverage-state-contract-spec.md §5](docs/v2/specs/v2-wave0-l2-coverage-state-contract-spec.md)
are otherwise unimplemented: the gate does not (a) confirm `docs/` and
`review-board/` are each covered by some `exclude` entry (accepting
`:(exclude)`/`:!` and trailing-slash spellings), or (b) flag an over-broad
exclude that removes governed code. The digest binding means a *declared* scope
is enforced against its digests, but the *mandatory code-only shape* is not —
a manifest that drops the `review-board/**` exclude (so review-board drift
could flip coverage) still validates if its digests are self-consistent.

Severity is low on the relaxation axis: omitting a required exclude makes
coverage **more** sensitive to non-code drift (over-fires), never less, so it
cannot relax `strict_p3_core`. But it is a normative MUST rule left
unenforced, and over-firing on docs/review-board changes is exactly the
ergonomic failure §5 exists to prevent.

### R4 — §1.1 unique-by-`path` invariant unenforced (should-fix)

The COVPARSE reader emits only `path_coverage_present` (a non-empty list check,
[verify-d6-gate.sh:503-504](scripts/verify-d6-gate.sh)); the gate never enforces
the §1.1 Wave-1 verifier rule that no two `path_coverage` records share a
`path`. Two records with the same `path` (one `reviewed: true`, one `false`)
would both pass. The schema's `uniqueItems: true` only rejects whole-object
duplicates (the strongest draft-07 can do), so the by-`path` uniqueness is the
verifier's job, and it isn't done. Low blast radius (doesn't itself grant
`coverage_complete: true`; the proof fields + quiet diff still gate closure),
but it is a stated MUST rule and a correctness-of-coverage-records gap.

### R5 — `base_tree_digest` + per-path `reviewed_blob_digest` still unverified (low)

D.4 closed B3 for `reviewed_tree_digest` + `review_scope_digest`. `base_tree_digest`
(required, frozen spine) and per-path `reviewed_blob_digest` are still surfaced
as data only and never recomputed. Neither is a closure input (the live diff is
the sole live guarantee), so functional risk is low; note for completeness so
the diagnostic surface doesn't imply verification that isn't happening.

## Summary

**Architecture: approve.** The additive separation (Falsifier B), override
short-circuit, tree-identity on both endpoints, B3 digest recompute, and the
derive-never-trust diff face are well-designed, clearly implemented, and behave
as specified on the cases that reach them. **Implementation completeness:
request changes** — R1 (derive-never-trust negative unexercised + mislabeled
drift fixture) is the headline gap: the design's central guarantee is asserted in
prose and code but not *proven* by any negative fixture, and the committed
"drift" case denies on the self-asserted `false`, not a recomputed drift. R2
leaves the conjunct with no CI guard. R3/R4 are residual §5/§1.1 MUST rules. R5
is low-priority. All fixes are additive-only (they can only make coverage
stricter, never relax `strict_p3_core`) and require no architectural rework.
Add the R1 negative fixture + correct the drift comments and wire R2 into CI
before certifying this as the Wave-1 closure engine.
