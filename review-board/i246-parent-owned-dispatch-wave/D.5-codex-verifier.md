---
phase: "D.5"
role: "verifier"
family: "codex"
deliverable_id: "i246-parent-owned-dispatch-wave"
status: "completed"
---
# Terminal Verification — i246-parent-owned-dispatch-wave

Reviewed pinned target `9a4024163833bec2fb28db7fd88f3eb5d52ac49c` against base
`e6f914bb80c3666e9f0211f7498766068fd3ea50`. The reviewed input is
`review-board/i246-parent-owned-dispatch-wave/reviewed-input-d5-9a4024163833bec2fb28db7fd88f3eb5d52ac49c.diff`,
with SHA-256 `07a6428bcd97508404b6cabf2358d0e5663bcb762fc7f374bcb8f8f60b66752e`.

## Findings

### codex-D5-P1-1 — P1 — the load-bearing D.5 evidence does not reconcile

The required command exits 3:

`bash scripts/verify-dispatch-wave.sh --ledger review-board/i246-parent-owned-dispatch-wave/waves/D.5-wave-ledger.yaml --receipts review-board/i246-parent-owned-dispatch-wave/lifecycle-receipts.yaml`

The ledger is `partial`. Both declared children have exit status 3; neither
`i246-d5-codex-verifier` nor `i246-d5-glm-verifier` has a matching receipt under batch
`i246-parent-owned-dispatch-wave-D.5-r1-eed516459b47`; cardinality is two declared captures and zero
receipt captures. The verifier consequently reports `WAVE-STATE=untruthful`.

D.3 and D.4 explicitly make clean D.5 reconciliation the load-bearing acceptance evidence and say
that its absence precludes approval. That evidence does not exist at the reviewed target.

### codex-D5-P1-2 — P1 — deadline TERM does not reach a descendant

The deadline is now read and enforced, and a hung direct child is finalized `partial` with
`wave-deadline-exceeded`. The stronger process-group claim is false, however. I ran a one-second
wave whose child executed `sleep 300 & echo $! > <pidfile>; wait`. On expiry the launcher printed
`WAVE DEADLINE EXCEEDED`, terminated the backgrounded dispatch subshell, and finalized `partial`,
but `kill -0` confirmed the recorded `sleep` PID was still alive. I terminated that descendant in
test cleanup.

The backgrounded shell is not placed into a new process group. Therefore
`kill -TERM -"${PIDS[$k]}"` has no child process group to address and the fallback signals only the
subshell PID. D.4's claim that a descendant holding descriptors “goes too” is not implemented, and
a hung descendant does not terminate at the declared deadline.

### codex-D5-P1-3 — P1 — the pinned delta exceeds its declared scope

The commit `9a402416` adds the large generated tree `.agy-substrate-fixture-20yjo_kc/**`.
No such path appears in `scope.allowed_paths`. It was introduced by the D.5 prep commit itself and
contains fixture binaries, prompts, raw captures, results, transcripts, and symlinks. No forbidden
path is touched, and `scripts/_lib/adopter_root.py` is unchanged, but the required allowed-path
invariant is false.

`verify-changed-path-scope.sh` exits 0 only while printing that `scope.allowed_path_patterns` is
empty and glob scope-lock is opt-in, so it enforces nothing. That success cannot override the
manifest's explicit `scope.allowed_paths`.

### codex-D5-P2-1 — P2 — an active manifest surface still overclaims launch discipline

The verifier output is corrected truthfully: overlap is `RECEIPT-BOUND, proven`, while
launch-all-before-await is `ATTESTED` and `PARENT-AUTHORED, not independently witnessed`. The ledger
schema also now discloses the deferred child seal attestation.

However, `manifests/i246-parent-owned-dispatch-wave.yaml` still names its fixture as
“launch-all-before-await proven on a 3-child parent-launched wave.” That active verification claim
contradicts Revision 3's accepted ceiling. Historical Revision 2 text and older commit messages are
identifiable as superseded history; the current manifest entry is not.

### codex-D5-P2-2 — P2 — field 11 is not a canonical default

The deliberately bad `bad-dispatch-all-three-only.md` exits 0 under the canonical checker's default
invocation and exits 1 only with `--require-concurrent-wave-contract`. Thus a caller following the
default interface can pass a handoff that lacks the #246 acceptance contract. Checking the flag in
the #246 corpus and one gate does not make the contract canonical for other callers. Because field
11 is the acceptance criterion this deliverable exists to add, the partial weakening is not
acceptable; it must be unconditional or the default must require it with an explicitly named
legacy opt-out.

## Accepted fixes and judgments

- Failure precedence is fixed. Direct failed `retry_of` and failed
  `sequential_authorization` waves both finalized `partial`; their labels did not outrank failure.
- Full-content legacy pinning defeats label restoration. The unmodified i205 D.2 evidence emitted
  `F37-legacy-unattested`; adding a non-label field to a latest-round D.2 receipt while leaving
  `run_id`, role, family, and round unchanged emitted `f37-legacy-pin-stale`.
- The declared fixture expansion is legitimate and adequately disclosed. Attesting synthetic
  positive fixtures is appropriate because those inventories are executable gate test inputs, not
  product certification evidence. The negative
  `receipts-parallel-batch-missing.yaml` inventory remains unattested and strict-P3 verification
  refused it with exit 1 and three `parallelism-attestation-missing` diagnostics. The expansion
  does not excuse the unrelated committed `.agy-substrate-fixture-*` tree.
- The posture is otherwise honest: strict-P3 is not certified, only two of three non-author
  families are present, certification is held, both
  `ra-i246-barrier-second-writer` and
  `ra-i246-toctou-child-attests-seal-deferred` remain blocking/open, and #246 remains open. I found
  no strict-P3 invariant moved.

## Direct-run and non-vacuity evidence

- `bash examples/dispatch-wave-fixture.sh`: exit 0, 34 PASS assertions. The file is byte-unchanged
  from the base.
- `bash examples/parent-owned-dispatch-wave-fixture.sh`: exit 0, 42 PASS assertions.
- Neutering finalize's `any_deadlock or any_missing or any_failed` guard in a detached temporary
  worktree made the parent-owned corpus exit 1: the early-await case incorrectly became
  `concurrent`, and the failed-child assertion observed `concurrent` instead of `partial`.
- The field-11 negative fixture, receipt-pin mutation, missing-batch inventory, hand-relabelling
  cases, and required ledger reconciliation each independently fail their matching assertions.
  I found no named assertion that is structurally incapable of failing. The PR #259 corpus does
  not itself exercise the new parent finalize failure-precedence branch; that coverage is supplied
  by the parent-owned corpus and the direct failed retry/sequential constructions.
- Tree modes are `100755` for `scripts/dispatch-wave.sh`,
  `scripts/verify-dispatch-wave.sh`, and
  `examples/parent-owned-dispatch-wave-fixture.sh`.
- `scripts/verify-all.sh` was not run, as required.

The worktree's tracked diff before writing this artifact was empty; all adversarial mutations ran
in temporary files or detached temporary worktrees and were removed. The acceptance-evidence
failure and three additional live defects make a terminal approval impossible.

## Verdict

Request changes
