---
phase: B.1
role: adversarial
family: glm
deliverable_id: wave-1-dispatch-controls
status: completed
---

# B.1 Adversarial Review — wave-1-dispatch-controls (#228, #246)

Static-inspection review of `git diff 55d6cf5 31a5417` (26 files, +1624/-54). Build
blocks for #228 and #246 exist and are directionally correct, but several of the
claimed guarantees are mechanized at the schema level only — not at the runtime
level the issue briefs require. The findings below explain why this is
"Request changes" rather than Approve.

## P1 findings

### P1-1. Without `--receipts`, the #246 concurrency proof is a label-only claim at a different layer
`scripts/verify-dispatch-wave.sh:142-158` parses the receipts inventory only when
`--receipts` is supplied; otherwise the overlap proof at `:289-292`
(`latest_start < earliest_end`) reads `started_at`/`ended_at` straight out of the
wave-ledger YAML (`:127-159`). A wave that asserted `concurrent` but did not
actually overlap can satisfy the rule merely by having overlapping timestamps
written into the ledger. That is structurally the same defect §4 of the brief
mandates removing: the pre-#246 attestation trusted a shared `dispatch_batch_id`
label; the post-#246 verifier without `--receipts` trusts self-written
overlapping-interval labels. `--receipts` adds an independent cross-check
(`:379-388` per-child ledger timestamps must equal receipt timestamps), but
(a) it is OPTIONAL — the verifier never requires it; (b) the receipts are
themselves written by the same dispatch-family-review.sh seat process
(`:3130` `started_at := $(date -u +%Y-%m-%dT%H:%M:%SZ)` at `:4082`), so a
coordinator that writes both the ledger child records AND the receipts with
matching overlapping timestamps still passes. There is no锚 to an external /
signed timestamp source. The truthfulness machine the brief asks for is
contingent on the operator always supplying `--receipts` against an unwritten
ledger; nothing in the verifier forces that posture.

### P1-2 (item 6 — design finding). The lane delivers concurrency-by-construction BUILDING BLOCKS only, not the mandated parent-owned wave operation, and it does not run before the first provider call
The brief asks whether the implementation delivers a parent-owned wave under
per-seat isolation. It does not — not mechanically. Three concrete observations:

1. The auto `dispatch_batch_id` derivation runs AT RECEIPT-WRITE TIME, well
   after the provider call. `scripts/dispatch-family-review.sh:6108-6118`
   (post-diff) computes
   `dispatch_batch_id="auto-...-inv-${wave_invocation_nonce}"` inside the
   receipt-append block. The wrapper's `started_at`/`ended_at` were captured
   at `:3130` and `:4082` — the provider call is over. There is NO PRE-FLIGHT
   that compares sibling intents or batch ids across seats before the first
   provider call.

2. Under per-seat isolation each worktree's `.git` FILE satisfies
   `(cur / ".git").exists()` in `scripts/_lib/adopter_root.py:146`, making each
   worktree its OWN adopter root. `v171_containment_check`
   (`scripts/dispatch-family-review.sh:1310-1324`) passes the worktree-rooted
   `$repo_root` to `assert_path_contained`, which rejects any candidate path
   that realpaths outside it. The wrapper's bash `find_adopter_root`
   (`:1261-1287`) uses bash `-d`, which would NOT match a worktree's `.git`
   file, and falls through to the `printf '%s\n' "$start"` fallback — the
   effect under both implementations is the same: per-worktree boundary.
   Verified: this seat's own `.git` is an 87-byte file pointing at
   `…/llm-dev-framework/.git/worktrees/wt-seat-b-d1-glm`; the worktree IS its
   own adopter root. A `--result-file` or `--artifact-path` pointing from seat
   A into seat B's worktree realpaths outside seat A's adopter root and is
   refused; `--result-file` must also be the intent's sibling.

3. The "single parent-owned wave operation" the brief asks about is therefore
   not constructed by this code. The lane provides: (a) `verify-dispatch-wave.sh`
   as a parent-callable primitive; (b) the per-invocation wave nonce
   (`:283` post-diff) as a collision-prevention source; (c) the cross-wave
   uniqueness check inside the verifier. The actual owning operation — a
   parent that decides a wave id, passes it to each seat's
   `--dispatch-batch-id`, reads each seat's receipt file via the filesystem
   (not through the wrapper's containment-checked path), aggregates those
   receipts into a parent-authored wave-ledger sitting somewhere the parent
   CAN write (outside any seat's worktree), and runs
   `verify-dispatch-wave.sh` — is a CONVENTION the orchestrator must follow.
   It runs AFTER provider spend on every seat, so the §6 goal ("validating all
   sibling intents before the first provider call") is not mechanically
   delivered.

Judgment on item 6: the lane delivers the parent-owned wave ONLY as an
out-of-band orchestration convention, running post-hoc; under per-seat
isolation the wave is feasible (parent reads receipts via the filesystem,
writes the ledger outside any seat's worktree) but it is not the construction
the brief calls for, and it does not gate provider spend.

## P2 findings

### P2-1. The override is stateless across verifier runs — "non-renewing" is a convention enforced by operator bookkeeping, not by the verifier
`scripts/verify-circuit-breaker.sh:158-164` recomputes the grant each
invocation: `consumed: True → override_grant = 0`; `consumed: False (or
missing) → override_grant = grants`. The verifier does not write or audit the
manifest. If the operator runs the verifier once for round N+1 with
`consumed: false`, the grant applies; if the operator runs it again for round
N+2 against the SAME manifest (still `consumed: false`), the grant applies
AGAIN. The transformation `consumed: false → true` is an out-of-band operator
responsibility. There is no monotonic audit log, no hash chain, no signed
single-use token. Item 2 of the brief asks whether the override can be
consumed twice — strictly mechanically, yes: as long as the manifest keeps
`consumed: false`, every verifier run re-grants. Attributable: yes
(`authorized_by` and `reason` are required non-empty strings at `:149-154`).
Forgeable: yes, by anyone with write access to the manifest YAML. Renewed
across rounds: yes, against an unchanged `consumed: false` record — the
verifier has no memory of past grants. "Non-renewing" is the operator's claim,
not the verifier's guarantee.

### P2-2. Single override BROADCASTS across all (phase, role, family) tuples in a manifest — the EFFECT is N × grant, not one extension
`scripts/verify-circuit-breaker.sh:181-190` computes
`eff_cycle_budget = cycle_budget + override_grant` ONCE per file, OUTSIDE the
per-tuple loop at `:270`. That effective budget is then applied to EVERY
`(phase, role, family)` tuple in the manifest. The schema check ("exactly one
override") at `:139-141` enforces "single block per document" but the runtime
effect for N tuples is N extensions of `grants_additional_cycles` each. A
reviewer reading "exactly one narrow, attributable, non-renewing human override
may extend it once" would expect one extension per manifest — instead one block
grants +k cycles per tuple. There is no per-tuple override scoping and no test
in the corpus covers a multi-tuple manifest with one override block (every
fixture has at most one tuple per manifest).

### P2-3. Parent window is self-declared in the ledger and OUTSIDE the receipt cross-check
`scripts/verify-dispatch-wave.sh:271-287` reads
`parent.started_at`/`parent.ended_at` from the ledger YAML and enforces the
envelope `ps <= min_start AND pe >= max_end`. The receipts reconciliation
cross-checks ONLY per-CHILD timestamps (`:379-388`) and per-CHILD capture_ids;
the PARENT window is not cross-checked against any receipt. A ledger author
can write `parent.started_at` early enough and `parent.ended_at` late enough to
envelope any children, real or fabricated; the parent-window check passes
because the constraint only compares declared values against each other.

### P2-4. Non-advancing / identical timestamps produce false-positive concurrency
`scripts/verify-dispatch-wave.sh:289-292` defines
`overlap_all = len(child_windows) >= 2 and latest_start < earliest_end`. Two
sequential invocations whose timestamps do not actually advance (frozen VM,
mocked `date`, identical-second baseline collapsing `started_at`/`ended_at`
across runs) yield shared or overlapping intervals and are recorded — and
mechanically proven — as `concurrent`. There is no monotonic-wall-clock
progression check, no nonce-bound-to-timestamp, no minimum-window floor. The
"non-advancing clock" state §5(d) of the brief is therefore NOT distinguished
from genuine concurrency; it is mechanically conflated.

### P2-5. `LLM_DEV_WAVE_NONCE_OVERRIDE` is a silent production escape hatch that reproduces the exact collision #246 is meant to prevent
`scripts/dispatch-family-review.sh:283` (post-diff) honors
`LLM_DEV_WAVE_NONCE_OVERRIDE` unconditionally. Two separate sequential
invocations pinned to the same env value get byte-identical
`wave_invocation_nonce` → byte-identical auto `dispatch_batch_id` → the
collision the fix is designed to eliminate. The fixture's Part B "control"
case (`examples/dispatch-wave-fixture.sh:174-180`) USES this as the
discriminator. There is no detect-and-refuse in production: the env var is
honored silently. The verifier's cross-wave uniqueness catches residual
collisions only if both waves are recorded in a wave-ledger the verifier
sees, which an operator who runs the wrapper but never invokes the verifier
evades entirely.

## P3 findings

### P3-1. Vacuity sweep (item 7)
The corpus is largely NON-VACUOUS — every FIRE-case fixture would actually
fail its assertion if its specific guard were reverted:

- `treadmill-unbounded-new-ids.yaml`: completed_cycles=4 ≥ 3 AND latest
  unresolved → exit 3. Revert the cycle-budget gate → exit 0.
  **NON-VACUOUS.**
- `treadmill-attempt-budget.yaml`: attempts=9 ≥ 6 → exit 3. Revert
  attempt-budget accounting → exit 0. **NON-VACUOUS.**
- `override-consumed-non-renewing.yaml`: `consumed=true` grants 0; 3 cycles
  ≥ 3 budget → exit 3. Revert the consumed check → grant 1; 3 < 4 → exit 0.
  **NON-VACUOUS.**
- `override-multiple-rejected.yaml`: list → exit 1. Revert list rejection →
  exit 0. **NON-VACUOUS.**
- `converged-past-ceiling.yaml` is **NON-VACUOUS**: deleting the
  `if converged: continue` short-circuit at `verify-circuit-breaker.sh:332`
  flips exit 0 → exit 3 (4 ≥ 3 budget, latest unresolved because the budget
  gate then runs).
- `false-concurrency.yaml`, `batch-id-collision.yaml`, `seat-mismatch.yaml`,
  `parent-window-violation.yaml`, `one-seat-retry-multi-seat.yaml`,
  `authorized-sequential-missing-caveat.yaml`, `receipts-recon-mismatch.yaml`
  all flip if their respective guard is reverted. **NON-VACUOUS.**

The HAPPY-PATH fixtures in the dispatch-wave corpus are vacuous w.r.t. their
OWN specific guard — `concurrent-proven.yaml` would still pass if the overlap
check were removed (it has overlapping timestamps regardless);
`authorized-sequential.yaml` would still pass if the caveat check were
removed; `one-seat-retry.yaml` passes under any state machine that accepts
the declared state; `legacy-unknown.yaml` is advisory for anything
schema-valid. Each is paired with a corresponding FIRE fixture, so deletion
of the guard is caught by the FIRE fixture, not the happy-path one. The
corpus AS A WHOLE is non-vacuous; no individual uncatchably-vacuous
assertion was found.

### P3-2. Receipt reconciliation silently skips empty/missing `capture_id`
`scripts/verify-dispatch-wave.sh:354` (`for cap in declared_caps: if cap and
cap not in receipt_caps:`) and `:361` (`for cap in receipt_caps: if cap and
cap not in declared_caps:`) — both branches use `cap and`, so a child
declared without `capture_id` (or with `capture_id: ""`) is silently SKIPPED
in reconciliation. A wave entry could declare a child that is never reconciled
against any receipt. Likely intended for legacy cases, but unpackaged as an
escape hatch.

### P3-3. `authorized-sequential` admits overlap and has no negative-overlap assertion
`scripts/verify-dispatch-wave.sh:317-329` declares `AUTHORIZED-SEQUENTIAL`
happy iff every child carries a non-empty
`sequential_dispatch_caveat.reason`. There is no check that the seats DID
NOT overlap. A genuinely concurrent wave (welcome overlap) can be relabeled
`authorized-sequential` and bypass the `concurrent` overlap proof entirely —
the only cost is supplying a caveat string. Probably intentional (sequential
with accidental overlap = still sequential), but it means
`authorized-sequential` doubles as an escape from the harder concurrency
proof. A fixture that asserts this DOES fire on concurrent-with-caveat-not-
sequential would close the gap; there isn't one.

## Item 1 (#228 bound reality)
The bound is REAL and STRUCTURAL, not a relabel. The per-tuple counter is
`completed_cycles = len(entries)` at `verify-circuit-breaker.sh:294` — a
function of recorded rounds, NOT of blocker-ID matching. The classic
stagnation rule (`:312-329`) still matches sets to surface the
"CB FIRES (stagnation)" line for overlap cases, but the bound rule
(`:341-346`) is purely count-based. Therefore:
- Renamed / re-prefixed / case-shifted / whitespace-differing / reordered
  blocker IDs cannot reset the count — they never enter the count.
- A round boundary does not reset (count is len(entries), not max round).
- A phase / role / family boundary does restart the budget, but it is a
  different `(phase, role, family)` tuple key (`:265-268`) — legitimately a
  different review.

What the bound does NOT do: it has no tamper-evidence. An operator who
edits OUT past rounds from `review_rounds[]` reduces `len(entries)` and
defeats the bound. No signature, no hash chain, no append-only ledger. The
#228 bug class (all-new IDs treadmill) is fixed; the memory-hole attack
class is not addressed. Not a P1 against #228 as filed, but worth flagging
because the bound's strength is fully contingent on manifest honesty.

## Item 5 (batch-id semantics across four states)
The four-state machine (`verify-dispatch-wave.sh:89`, `:302-339`) is well-formed:

- Same `deliverable+phase+round` dispatched twice sequentially WITHOUT
  `LLM_DEV_WAVE_NONCE_OVERRIDE` → each invocation gets a unique
  `wave_invocation_nonce` (`dispatch-family-review.sh:283`) → distinct auto
  `dispatch_batch_id`s → no collision at the verifier side. Each becomes
  its own wave; depending on declaration, that is one-seat-retry (single
  seat) or authorized-sequential (multi-seat with caveats). Correctly
  distinguished.
- Two genuinely concurrent siblings — parent passes a shared
  `--dispatch-batch-id`; both receipts share the batch id; the parent
  aggregates them into one wave with N children; the overlap proof
  (`:289-292`) accepts IF they actually overlapped. Correctly proven.
- Retry — `one-seat-retry` state requires exactly one expected seat and
  every child must match it (`:254-268`). Misuse (multi-seat) correctly
  fires `one-seat-retry-multi-seat`.
- Legacy-unknown — advisory, only schema checks. Acceptable.
- Non-advancing clock — see P2-4: NOT distinguished from genuine concurrency.

`authorize-sequential` and `concurrent` both check ONLY the declared state's
invariant; there is no "you said X but the OTHER invariant holds too"
constraint. This means a wave that did overlap but declared
`authorized-sequential` is acceptable (see P3-3), and a wave that did NOT
overlap but declared `legacy-unknown` is acceptable (advisory).

## Verdict
Request changes
