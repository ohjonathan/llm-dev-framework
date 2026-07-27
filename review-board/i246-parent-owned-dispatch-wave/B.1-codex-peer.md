---
id: i246-parent-owned-dispatch-wave-B.1-codex-peer
deliverable_id: i246-parent-owned-dispatch-wave
phase: B.1
role: peer
family: codex
status: completed
date: 2026-07-27
reviewed_sha: 081e2b3a24b93b79ff5eb68845679afbf39edb72
base_sha: e6f914bb80c3666e9f0211f7498766068fd3ea50
evidence_cap: direct-run
---

# B.1 peer review — i246 parent-owned dispatch wave

## Summary

Request changes. The containment pivot is sound: the proposed child wrapper invocation need not
address anything outside its own adopter root. The separate parent alone reads the N seat-local
intents/results and writes the parent ledger. That is exit (b) from the isolation handoff, not an
exemption from `adopter_root.py`.

The design nevertheless has two P1 defects. First, its new launch-all-before-await evidence is still
parent testimony and cannot exclude an early await followed by later launches. Second, its proposed
recognition of `historical_receipt_gaps` as the disposition for failed F37 checks is not constrained to
the five measured historical waves, so a current or future deliverable can label away the concurrency
gate. There are also bounded anti-drift, identity, and mutex-state defects that should be specified
before Phase C.

## Evidence

- The reviewed-input digest matched
  `61ac22424df715f61f0a4fcc32ec82fd0236cea87b0b2837739830933090872b`.
- `bash examples/dispatch-wave-fixture.sh` passed all 34 existing assertions unchanged.
- `scripts/dispatch-family-review.sh` and `scripts/_lib/adopter_root.py` confirm that containment is
  applied to paths addressed by each wrapper invocation. The design can invoke each wrapper with that
  seat's local intent/result and pass only scalar parent bindings (`dispatch_batch_id`, `wave_seal`);
  no seat wrapper needs the sibling intents or parent ledger path.
- Preflight necessarily spawns local utilities such as `git` (and, by the declared dependency
  contract, Python/PyYAML), but it can complete before any seat wrapper, provider binary, or wrapper
  capability probe. Thus exit 64 is achievable before a dispatch child/provider/probe, but not
  literally before *any operating-system child process*. The spec should use the narrower claim.

## Findings

### P1 — `await_started_at` does not prove the first await

Section 6.2 proves only that the parent *recorded* an await timestamp after its recorded launch
timestamps. Both `launched_at` and `parent.await_started_at` are parent-authored. Receipt-backed child
`started_at` bounds fabricated launch times from above, and the existing overlap proof shows a common
in-flight instant, but neither observes the parent's first `wait`, poll, join, or blocking read.

A violating parent can:

1. launch A;
2. begin awaiting or polling A while A remains in flight;
3. launch B before A ends, preserving receipt-backed overlap;
4. record truthful `launched_at(A) <= started_at(A)` and
   `launched_at(B) <= started_at(B)`, a complete `launch_seq`, and an
   `await_started_at` after B's launch.

Every §6.2 clause passes even though the parent began awaiting before all seats were launched. Fixture
15 only puts `launched_at` after the declared `await_started_at`; it does not exercise this undetectable
early-await shape. This would ship a false concurrency-by-construction claim.

Required change: make launch-before-await an enforced control-flow property of one small parent routine
and test/instrument the first await-capable operation independently of the parent-authored ledger
timestamp. At minimum, add a falsification fixture where an early await occurs while the first child
continues running and later child windows still overlap.

### P1 — `historical_receipt_gaps` becomes an unrestricted F37 opt-out

Section 8.3 proposes that `verify-lifecycle.sh` recognize `historical_receipt_gaps` as the
labeled-unattested disposition after changing F37 to `>= 1.7.0`. The existing schema and
`verify-historical-receipt-gaps.sh` require disclosure fields and literal
`strict_p3_certified: false`, but they do not prove that a gap is historical, pre-feature, one of the
five measured manifests, or ineligible to satisfy lifecycle completion. Any manifest may add
`accepted-non-blocking-debt` with free-form closure text.

If recognition suppresses the F37 problem—as it must to keep the five manifests passing—the same
mechanism lets a new deliverable with missing batch/caveat evidence opt out of the gate it should fail.
`strict_p3_certified: false` describes the gap item; it does not by itself stop the surrounding
lifecycle verifier or downstream authority checks from treating the deliverable as complete. This is
an exemption wearing a disclosure label and weakens strict-P3 unless eligibility is mechanically
closed and historical-only. The frozen scope forbids changing the manifest schema, so the current
allowlist does not contain an obvious place to establish that closed eligibility contract.

Required change: specify a fail-closed, non-self-asserted eligibility rule for the measured legacy
instances and prove that labeled waves cannot satisfy any current concurrent-wave requirement,
strict-P3 completion, D.5/D.6 gate, or authority consumer. Do not make arbitrary
`historical_receipt_gaps` entries suppress F37.

### P2 — the seal does not bind post-preflight result-path resolution

The intent digest binds the `result_path` string, and the seal catches changes to the intent bytes.
That does not catch a filesystem-object change at the unchanged path. A result path (or an ancestor)
can be replaced/repointed after preflight while the intent and seal remain byte-identical. Section 5.2
claims one mechanism detects mutation, substitution, deletion, and symlink replacement of the
*intent*, but §9 fixture 5e requires result substitution to fail without specifying the corresponding
finalize-time realpath, regular-file, containment, and receipt/hash binding checks.

Required change: define result-object validation at consumption time, including symlink/ancestor
resolution and binding the consumed result bytes to the child receipt. Add a post-preflight
result-path/symlink swap fixture, not only an intent swap fixture.

### P2 — `seat_root_id` is not globally discriminating

Realpath normalization handles trailing slashes, `.`/`..`, symlinked parents, and macOS
`/var`/`/private/var`. Git's registered worktree name also survives a normal `git worktree move`.
Within one common Git directory, distinct registered worktrees at the same SHA have distinct names.

But `(git_common_dir_relative_worktree_name, HEAD_sha)` omits the identity of the common Git
directory. Two independent clones can each contain (for example) registered worktree name `seat-1` at
the same SHA and therefore collide despite being different worktrees. Conversely, hand-editing a
`.git` file can alias two filesystem roots to one administrative worktree; the duplicate-id check
should refuse that case, not describe the filesystem paths as one benign worktree.

Required change: bind a canonical common-repository identity (without reintroducing spelling
ambiguity), and fixture independent clones plus a hand-edited gitfile alias.

### P2 — mutex timeout and interruption do not have a complete state transition

Acquiring a same-substrate mutex inside the already-launched child is the correct placement for
property 5; parent-side acquisition before backgrounding could serialize launches. A kernel-managed
advisory lock is released when its holder dies, but the spec does not require that lock primitive,
does not distinguish lock-wait timeout from provider timeout, and does not state how a signal during a
provider call releases/cleans up the lock.

A constrained child can consume the wave's provider budget while holding the lock; siblings sharing
that scope then time out. The honest terminal state is `partial`, never `concurrent`, even if all
processes launched and some windows overlapped. If the parent itself is signalled before finalization,
the state is `parent-interrupted`, not `partial`; this requires a durable pre-finalization record or
recovery rule because a crashed parent cannot author its own terminal ledger entry.

Required change: specify the lock primitive and cleanup/timeout transitions, a wave-level deadline,
and precedence between `parent-interrupted` and child `partial`. Test kill-while-held and
timeout-mid-provider-call.

## State and non-vacuity assessment

- `partial` cannot validly present as `concurrent` only if the verifier requires every expected child
  to have a successful, reconciled result in addition to overlap. Make that success condition explicit
  in §6.2; “receipt reconciliation” alone is not the same as success.
- `parent-interrupted` is otherwise vulnerable to presenting as `partial` after recovery because the
  interrupted parent cannot finalize. The durable recovery rule requested above is necessary.
- `one-seat-retry` is adequately separated if `retry_of`, original round, seat identity, and immutable
  original ledger entry are all verified rather than merely schema-checked.
- `authorized-sequential` must remain categorically ineligible wherever a concurrent wave is required.
- `legacy-unknown` is reachable for pre-feature evidence; `preflight-failed` is reachable when a
  durable refusal record is written before launch. The spec should identify where that record lives
  when no final ledger append occurs.
- Fixtures 13 and 16 are genuine positive controls, and fixture 2 is the important runtime positive
  control. The corpus is not refusal-only.

## Scope and strict-P3 invariants

Apart from the P1 historical-gap bypass, the design does not change family cardinality, author-family
exclusion, provider/route trust promotion, quorum size, or D.5/D.6/merge/release/closure authority.
The parent ledger is product-correctness evidence only and must never promote a route or family.

The implementation allowlist is broadly sufficient for the dispatcher, schema, wrapper handshake,
verifier, fixtures, doctrine, and measured manifest updates. It is not sufficient to add a closed
manifest-schema restriction for historical-gap eligibility because
`manifest/deliverable-manifest.schema.yaml` is forbidden. Phase C must not solve that by silently
widening scope; B.1 needs a revised mechanism or an explicitly re-reviewed allowlist.

## Verdict
Request changes
