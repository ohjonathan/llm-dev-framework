---
phase: D.2
role: peer
family: glm
deliverable_id: v2-wave1-c2
status: completed
---

# Board B Peer Review (round 3) — V2-C2 additive `coverage_complete` D.6 gate (#86)

## Verdict

Request changes

Round-3 reaffirms r2's **Request changes**: the only commit since r2 was reviewed
(`9ebb73aa`) is `3be9aa39` ("D.4 r2: VERIFY path_coverage, not just presence
(codex B4)") — the B4 per-path-coverage round. It is well-implemented and it
CLOSED r2's R4 (§1.1 unique-by-`path` invariant, now enforced via the `pc_dup`
check). But the headline r2 finding **R1 — derive-never-trust is exercised only
on the happy path; no fixture proves the `git diff` recompute CATCHES a lying/
stale `coverage_complete: true` on genuine drift, and the committed "drift"
fixture denies on the self-asserted `false`, not a recomputed drift — is still
open and untouched.** R2 (CI wiring), R3 (§5 code-only exclude-prefix rule), and
R5 (`base_tree_digest` / per-path `reviewed_blob_digest` unverified) likewise
carry forward. The architecture remains sound and every Board-B charter
invariant is mechanically proven (Falsifier-B byte-identity, SC-3 drift ⇒
nonzero, §7.2 tree-identity on both endpoints, absent⇒false, §6 override⇒false);
this is not a regression — it is a completeness closeout held over from r2.

## What I ran

- `bash examples/v2-c2-coverage-gate-fixture.sh` → **PASS** (6/6 cases: clean=0,
  drift=1, absent=1, override=1, commit-SHA=1, no-coverage-manifest=0).
- `bash examples/v2-c2-falsifier-b-strict-core-fixture.sh` → **PASS**
  (strict_p3_core verdict set byte-identical v1↔v2; corpus non-degenerate; the
  allowed-divergence block shows the drift DENY lives only on the coverage face).
- `bash examples/v2-c2-coverage-blocker-regressions.sh` → **PASS** (B1a/B1b/B2/
  B3a/B3b all v1=0→v2=1; B4a/B4b holes closed; B4c full-coverage accepted). This
  fixture is new since r2.
- `bash scripts/verify-coverage.sh` → **OK** (digest preimages injective;
  coverage-drift fixture shape + expected exits verified).
- `git diff --exit-code 9ebb73aa..HEAD -- manifest/coverage-manifest.schema.yaml`
  → **byte-clean** (FROZEN home untouched by Wave 1, as required).
- Direct gate invocations tracing the *actual* denial site of each committed
  case (basis for the R1 carry-forward table below).
- Schema invariant probes: B2 (override + `coverage_complete:true`) and B1
  (bare `true`; `true` + `quiet:false`) all correctly REJECTED by draft-07.

## Delta since r2 (round-2 → round-3)

`git log 9ebb73aa..HEAD -- scripts/verify-d6-gate.sh` shows exactly one commit:
`3be9aa39`. Its substance is the **B4 per-path coverage VERIFICATION** (not
mere presence) plus the codex Board-B blocker regression harness.

### R4 (carried from r2) — CLOSED by the B4 round

r2 R4 ("§1.1 unique-by-`path` invariant unenforced") is now satisfied. The
COVPARSE reader emits `pc_dup` for any repeat `path`
([verify-d6-gate.sh:531](scripts/verify-d6-gate.sh)) and the gate denies on it
([:615](scripts/verify-d6-gate.sh)). The B4 enumeration
([:843–921](scripts/verify-d6-gate.sh)) also closes the deeper codex round-2
hole: a governed code FILE that is absent from `path_coverage` OR present with
`reviewed:false` now denies at [:919](scripts/verify-d6-gate.sh) ("governed code
path '…' is not proven reviewed"), with a positive control (B4c) proving a
fully-covered quiet manifest is *accepted*. The B4 enumeration deliberately
uses `git diff --name-only` (which honors `:(exclude)` magic natively) rather
than the `ls-tree` used for the §7.1 digest — and [:855–862](scripts/verify-d6-gate.sh)
justifies exactly why (`ls-tree` would under-enumerate `dir/**` to the single
tree node). Clean, well-commented; no new defect introduced.

## Carry-forward from r2 (all OPEN, all additive-only fixes)

### R1 — derive-never-trust NEGATIVE still unexercised; "drift" fixture still mislabels its denial cause (material, headline)

Unchanged from r2. The `git diff --quiet <reviewed_treeish> HEAD` recompute at
[verify-d6-gate.sh:929](scripts/verify-d6-gate.sh), whose `diff NOT quiet ⇒
coverage_complete:false` deny at [:936](scripts/verify-d6-gate.sh) is the entire
point of derive-never-trust (L2 §3: "Closure is the recomputed result, never the
stored bit"), runs only where `self_asserted == derived == true`. I traced every
coverage fixture case to its *actual* denial site:

| Case | Denies at (gate step) | Reaches §4 recompute? |
|---|---|---|
| CLEAN (`coverage_complete:true`, quiet) | — derives true | yes — **happy path only** |
| DRIFT (`coverage_complete:false`) | self-assertion, [:595](scripts/verify-d6-gate.sh) | no |
| ABSENT (no `coverage_complete`) | absent-check, [:591](scripts/verify-d6-gate.sh) | no |
| OVERRIDE (`sha_ack_override` present) | override short-circuit, [:581](scripts/verify-d6-gate.sh) | no |
| COMMIT-SHA (commit OID) | tree-identity, [:634](scripts/verify-d6-gate.sh) | no |
| CONTROL (no coverage manifest) | n/a (returns 3) | no |
| blocker B1a/B1b | presence/absent checks | no |
| blocker B2/B3a/B3b | tree-identity / B3 forging / empty-scope | no |
| blocker B4a/B4b | per-path check, [:919](scripts/verify-d6-gate.sh) | no (tree==HEAD, would be quiet) |
| blocker B4c (full coverage) | — derives true | yes — happy path only |

**No fixture supplies `coverage_complete: true` over a genuinely drifted tree**
(i.e. `reviewed_treeish` ≠ HEAD's tree over the governed pathspec, but with
correct §7.1 digests + a full `reviewed:true` `path_coverage` so all earlier
checks pass). That is the one scenario derive-never-trust exists to catch, and it
is still unproven. I confirmed the branch is reachable (a runtime probe asserting
`coverage_complete:true` against an older tree correctly denies — currently via the
B3 forging message when the digests are placeholders; with real §7.1 digests it
would reach [:936](scripts/verify-d6-gate.sh) "governed code drifted"). The drift
showcases keep denying *before* the recompute:

- [examples/v2-c2-coverage-manifest-drift.yaml:57](examples/v2-c2-coverage-manifest-drift.yaml)
  self-asserts `coverage_complete: false` → denies at [:595](scripts/verify-d6-gate.sh),
  never running `git diff`. The header's causal story ("⇒ NOT quiet ⇒
  coverage_complete=false") still does not match the actual emitted denial
  (`coverage_complete is not true (L2 §3.2)`).
- [v2-c2-coverage-gate-fixture.sh:13–16](examples/v2-c2-coverage-gate-fixture.sh)
  case-2 label/comment still implies the denial is the recomputed diff; it is not.

Fix (additive-only, as r2 proposed): add a case that self-asserts
`coverage_complete: true` (schema-B1-valid: `quiet:true` + proof fields), carries
**correct** §7.1 digests recomputed over a drifted `reviewed_treeish` (e.g. a
real older tree, enumerated by the same `compute_digests`/`emit_full_path_coverage`
machinery the fixture already has), and asserts the gate **denies at the §4
recompute** (the `diff NOT quiet ⇒ coverage_complete:false` message,
[:936](scripts/verify-d6-gate.sh)). Then correct the two misleading drift
comments to state the real denial cause. Without it, a future regression that
made the recompute trust the stored bit would still pass every committed case.

### R2 — CI wiring still absent; the coverage conjunct has no regression guard (material, carried from r2)

Unchanged. Neither `v2-c2-coverage-gate-fixture.sh`,
`v2-c2-falsifier-b-strict-core-fixture.sh`, nor the new
`v2-c2-coverage-blocker-regressions.sh` is invoked from
`scripts/verify-all.sh` (no `v2-c2` / `--coverage-manifest` string appears
there). The `d6_strict_fixtures` loop's drift entry still resolves a manifest
that self-asserts `coverage_complete:false` and denies at the self-assertion
check — the coverage face is inert in CI. Fix: invoke the three C2 fixtures from
`verify-all.sh` and add a `--coverage-manifest` CLEAN (exit 0) + drift (exit 1)
pair to `d6_strict_fixtures`.

### R3 — §5 code-only exclude-prefix rule still unenforced (should-fix, carried from r2)

Unchanged. The gate assembles and uses the include/exclude pathspec verbatim but
still does not (a) confirm `docs/` and `review-board/` are each covered by some
`exclude` entry (accepting `:(exclude)`/`:!` and trailing-slash spellings), or
(b) flag an over-broad exclude that removes governed code. Severity stays low on
the relaxation axis (dropping a required exclude makes coverage *more* sensitive
to non-code drift — over-fires, never relaxes `strict_p3_core`), but it is a
normative §5 MUST rule left unenforced, and over-firing on docs/review-board
changes is the ergonomic failure §5 exists to prevent.

### R5 — `base_tree_digest` + per-path `reviewed_blob_digest` still unverified (low, carried from r2)

Unchanged. D.4-r2 closed B3/B4 for `reviewed_tree_digest`/`review_scope_digest`
and per-path `reviewed` proof; `base_tree_digest` (required, frozen spine) and
optional per-path `reviewed_blob_digest` remain surfaced as data only, never
recomputed. Neither is a closure input (the live diff is the sole live
guarantee), so functional risk is low; note for completeness so the diagnostic
surface doesn't imply verification that isn't happening.

## Strengths re-confirmed (design quality, clarity)

- **Additive separation (Falsifier B)** — `coverage_gate()` returns 3 when no
  coverage manifest resolves and falls through byte-for-byte to the pre-C2
  `strict_p3_core` delegation ([:388](scripts/verify-d6-gate.sh)); Falsifier B
  proves it *mechanically* over a non-degenerate accept/reject corpus.
- **§6 override short-circuit** ordered before the diff recompute ([:581](scripts/verify-d6-gate.sh)).
- **§7.2 tree-identity on BOTH endpoints** ([:630–645](scripts/verify-d6-gate.sh)),
  commit-SHA rejected (case 5).
- **B3 digest recompute-never-trust** ([:668–841](scripts/verify-d6-gate.sh))
  via the §7.1 NUL-delimited / length-prefixed injective preimages; forged and
  empty scopes denied.
- **`coverage_complete := diff_quiet AND NOT sha_ack_override`** is clear in
  *structure* and the override/diff ordering is correct; failure messaging names
  the reason, the objects, and cites the L2 section on every denial.
- **Security boundary** — Reproduction column never shelled; manifest fields via
  a constrained python tab-protocol; pathspecs as data after `--`.

## Summary

**Architecture: approve** (unchanged). **Implementation completeness: request
changes** (unchanged from r2). The B4 round (`3be9aa39`) was good work: it
closed r2's R4 and the codex Board-B per-path blocker, with a clean positive
control, and introduced no regression. But the central derive-never-trust
guarantee is still asserted in prose and code and *not proven* by any negative
fixture — R1 is the single load-bearing unexercised branch
([:929–936](scripts/verify-d6-gate.sh)), and the drift showcase still denies on
the self-asserted `false` rather than a recomputed drift. R2 leaves the conjunct
with no CI guard. Add the R1 negative fixture + correct the drift comments, wire
R2 into CI, and close R3/R5 — all additive-only — before certifying this as the
Wave-1 closure engine.
