---
phase: D.2
role: peer
family: glm
deliverable_id: v2-wave1-c2
status: completed
---

# Board B Peer Review — V2-C2 additive `coverage_complete` D.6 gate (#86)

## Verdict

Request changes

The additive architecture is sound and the primary charter guarantees hold and
are well-tested (Falsifier B byte-identity, SC-3 drift, §7.2 tree-identity for
`reviewed_treeish`, absent `governed_code_pathspec`/`diff_quiet_predicate` ⇒
false, §6 override ⇒ false). Both example fixtures pass. But the Wave-1 gate is
**incomplete vs its own normative contract** in four bounded places — all
additive-only fixes (closing them only adds strictness, consistent with the
charter) — and the new coverage conjunct has no CI regression guard. Before this
can be certified as the Wave-1 closure engine it must (a) enforce the full §3.2
fail-closed matrix including `path_coverage`, (b) implement the §5 scope
validation, (c) extend §7.2 to `target_treeish`, and (d) wire the C2 fixtures
into `verify-all.sh`.

## What I ran

- `bash examples/v2-c2-coverage-gate-fixture.sh` → PASS (6/6 cases).
- `bash examples/v2-c2-falsifier-b-strict-core-fixture.sh` → PASS (strict_p3_core
  verdict set byte-identical v1↔v2; corpus is non-degenerate — exercises both
  accept and reject).
- Direct gate invocations against each committed fixture + several crafted
  manifests (liar / self-cancelling-scope / absent-`path_coverage` /
  commit-`target_treeish` / frontmatter `coverage_manifest_path` resolution).

## Strengths (design quality, clarity)

- **Clean additive separation.** `coverage_gate` returns 3 (not-applicable) when
  no coverage manifest is resolvable and falls through byte-for-byte to the
  pre-C2 `strict_p3_core` delegation. Falsifier B proves this *mechanically* by
  diffing v1-vs-v2 exit sets over a non-degenerate corpus — the strongest form
  of the guardrail. The coverage manifest is cleanly distinct from the
  deliverable/lifecycle `--manifest` (separate CLI flag + frontmatter key).
- **Derive-never-trust is correctly implemented for the diff face.** The gate
  recomputes `git diff --quiet <reviewed_treeish> HEAD -- <pathspec>` and ignores
  the self-asserted `coverage_complete` and the recorded `quiet`, surfacing
  `self_asserted_complete=… recorded_quiet=… — recomputed, not trusted` in the
  audit message. A *liar* manifest (`quiet: true` + `coverage_complete: true`
  over the empty tree, no override) is correctly DENIED — the strongest test of
  the principle, and it passes.
- **§6 override short-circuit is correctly ordered** — runs before the diff
  recompute, so `sha_ack_override` present ⇒ deny regardless of the diff. Tested.
- **§7.2 tree-identity for `reviewed_treeish`** — `git cat-file -t == tree`
  rejects commit-SHA without relying on the regex. Tested.
- **Failure messaging is specific and actionable** — each denial names the exact
  reason and cites the L2 section (`§3.2`, `§4`, `§6`, `§7.2`).
- **Security boundary holds** — the Reproduction column is never shelled out;
  manifest fields are read by a constrained python reader emitting a fixed
  tab-protocol; pathspecs are passed as data after `--`.
- Frontmatter `coverage_manifest_path` / `deliverable_manifest_path` resolution
  (relative to the artifact dir) works end-to-end.

## Request-changes findings

### F1 — §3.2 fail-closed matrix is incomplete: `path_coverage` is never read (material)

`path_coverage` appears nowhere in `scripts/verify-d6-gate.sh`. The COVPARSE
reader emits `governed_pathspec_present` and `diff_predicate_present` but has no
`path_coverage` channel, and the bash fail-closed gates check only those two.
The gate's own header (L46–47) enumerates the absent⇒false fields as
"`governed_code_pathspec`/`reviewed_tree_digest`/`diff predicate`" and **omits
`path_coverage`** — self-inconsistent with the L2 spec §3.2 matrix, which lists
`path_coverage[]` absent ⇒ "no path proven reviewed ⇒ **denied**", and §1.1's
unique-by-`path` invariant (a Wave-1 verifier rule).

Repro (manifest with `governed_code_pathspec` + quiet `diff_quiet_predicate`
against live `HEAD^{tree}` + `coverage_complete: true`, but **no `path_coverage`**):

```
LLM_DEV_TEST_FIXTURE=1 bash scripts/verify-d6-gate.sh --strict-p3 \
  --skip-dispatch-verification \
  --manifest examples/lifecycle-receipt-fixtures/manifest-strict-happy.yaml \
  --coverage-manifest <manifest-above> examples/d6-strict-fixture-passing.md
```

Observed: `coverage_complete=true (DERIVED …)`, exit `0`.
Expected: exit `1` (absent `path_coverage` ⇒ no per-path proof ⇒ fail-closed).

Fix: in COVPARSE, emit `path_coverage_present` (and enforce unique-by-`path`,
§1.1); add `path_cov_present != 1 ⇒ return 1` alongside the existing
`govern_present`/`diff_present` checks. This only adds strictness.

(Independently corroborated by the codex adversarial review, blocker 1.)

### F2 — §5 scope validation is unimplemented: degenerate pathspec ⇒ vacuous pass (material)

The gate passes `include[]`/`exclude[]` verbatim to `git diff` after `--` and
trusts the result. It does not (a) confirm `docs/**` and `review-board/**` are
each covered by an exclude entry, (b) flag over-broad excludes that remove
governed code, or (c) detect a degenerate/empty governed set. Spec §5 marks all
three as **Wave-1 MUST verifier rules**.

Repro (manifest with `include: ["scripts/**"]` + `exclude: [":(exclude)scripts/**", …]`,
`reviewed_treeish` = canonical git empty tree, `quiet: true`, `coverage_complete: true`):

Observed: `coverage_complete=true (DERIVED from live git: reviewed tree
4b825dc6… == HEAD over governed pathspec …)`, exit `0`.

The exclude cancels the include → the pathspec matches the empty set →
`git diff --quiet <empty-tree> HEAD -- <empty-set>` is **vacuously quiet** →
coverage falsely derived `true` against the empty tree, certifying strict-P3
over a tree with no governed code. This is a coverage-face relaxation the §5
rules exist to prevent. (The simpler `include: ["nonexistent/**"]` reaches the
same vacuous-quiet outcome.)

Fix: before the diff, assert the resolved pathspec is non-empty against
`reviewed_treeish` (e.g. `git ls-tree --name-only -z <rt> -- <pathspec>` yields ≥1
entry), confirm `docs/` and `review-board/` are each covered by an exclude entry
(accepting `:(exclude)`/`:!` and trailing-slash spellings per §5), and reject an
exclude that fully cancels an include. Closing this only adds strictness.

(Independently corroborated by the codex adversarial review, blocker 3.)

### F3 — §7.2 is half-implemented: `target_treeish` is never type-checked (material)

The gate runs `git cat-file -t <reviewed_treeish> == tree` (L541–549) but never
type-checks `target_treeish` — it is parsed (L467, L508) and then unused (the
diff always uses live HEAD, which is correct under derive-never-trust). Spec §7.2
normatively applies to **both** endpoints ("commit object IDs are rejected"),
and the schema description for `target_treeish` restates "Tree identity enforced
by the Wave-1 verifier (`git cat-file -t == tree`)".

Repro (`reviewed_treeish = HEAD^{tree}` (a tree) + `target_treeish = HEAD` (a
commit OID), quiet predicate, `coverage_complete: true`):

Observed: `coverage_complete=true (DERIVED …)`, exit `0`.
Expected: exit `1` (`target_treeish` is a commit, not a tree — §7.2).

Fix: apply the same `git cat-file -t == tree` check to `target_treeish`. Since
the diff already uses live HEAD as the target, the recorded `target_treeish`
is reproducibility/audit data — but the §7.2 contract says it must be a tree,
so an invalid recorded value should be rejected, not silently accepted.

(Independently corroborated by the codex adversarial review, blocker 2.)

### F4 — §7.1 content digests are surfaced for diagnostics only; never verified (should-fix)

`review_scope_digest`, `base_tree_digest`, and `reviewed_blob_digest` are never
read by the gate; `reviewed_tree_digest` is read only for a diagnostic line.
The derive-never-trust diff covers *code drift*, so forged digests do not let a
drift pass (the diff still catches it) — functional risk is low. But §7.1
defines canonical byte preimages "so a Wave-1 implementer can independently
produce/verify byte-identical values," and the gate performs no such
verification, so the digest bindings are unverified audit data at gate time.

Fix (lower priority): optionally recompute `reviewed_tree_digest` /
`review_scope_digest` over `reviewed_treeish` and the recorded pathspec and
assert equality; or explicitly document that the live diff is the sole
live guarantee and the digests are advisory (then drop the diagnostic line so
it does not imply verification that isn't happening).

(Independently corroborated by the codex adversarial review, blocker 3.)

### F5 — CI completeness: the C2 coverage conjunct has no regression guard (should-fix)

Neither `examples/v2-c2-coverage-gate-fixture.sh` nor
`examples/v2-c2-falsifier-b-strict-core-fixture.sh` is wired into
`scripts/verify-all.sh` (no `v2-c2` string appears there). The `d6_strict_fixtures`
loop (verify-all.sh:1177–1185) registers drift/passing/missing-row entries but
**none supply `--coverage-manifest`**, so the coverage conjunct is inert in
every CI case — the `coverage-drift|--strict-p3|1` entry's exit 1 comes from the
pre-C2 "manifest required" hard-fail, not the coverage face. Result: an adopter
running `bash scripts/verify-all.sh` never exercises the new conjunct, and a
future regression of the coverage face would be silent in CI.

Fix: invoke both C2 fixtures from `verify-all.sh`; and add at least one
`--coverage-manifest` entry to the `d6_strict_fixtures` loop (e.g. the committed
drift manifest with expected exit 1, and a clean manifest with expected exit 0)
so the coverage conjunct is regression-guarded alongside strict_p3_core.

## Note on the absent-`coverage_complete` reading (clarification, not a blocker)

The §3.2 matrix row for `coverage_complete` (absent ⇒ `false` ⇒ denied) and the
§3 derive-never-trust rule (closure = the *recomputed* result, "never the stored
bit") are in mild tension for the case where the self-asserted
`coverage_complete` is **absent but the proof fields are present and the live
diff is quiet**: §3 says derive (⇒ true ⇒ pass), §3.2's literal text says absent
closure input ⇒ denied. The gate currently derives (⇒ pass), and the codex
adversarial review flags this as a violation. I read §3 as controlling (derive,
never trust the stored bit), so deriving `true` from present proof fields + a
quiet diff is defensible **provided F1 is fixed** (so *all* proof fields,
including `path_coverage`, are required present). Recommend the author add one
sentence to the spec reconciling the two readings (e.g. "the §3.2
`coverage_complete` absent row governs the *stored* bit only when the gate would
otherwise trust it; under derive-never-trust the derived result, computed only
from present proof fields, is the closure value") so adopters aren't left to
infer it.

## Summary

Architecture: approve. Additive separation, derive-never-trust diff, override
short-circuit, and Falsifier-B byte-identity proof are well-designed and behave
as specified. Implementation completeness: request changes — F1 (§3.2
`path_coverage`), F2 (§5 scope validation), F3 (§7.2 `target_treeish`) are
normative MUST rules left unimplemented, F5 leaves no CI guard, and F4 is a
lower-priority §7.1 verification gap. All fixes are additive-only (they can only
make coverage stricter, never relax `strict_p3_core`), so they fit cleanly into
the existing design with no architectural rework. The committed fixtures should
be extended with negative cases for F1–F3 (absent `path_coverage`,
self-cancelling pathspec, commit-`target_treeish`) before re-review.
