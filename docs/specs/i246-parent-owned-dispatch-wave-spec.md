---
id: i246-parent-owned-dispatch-wave-spec
deliverable_id: i246-parent-owned-dispatch-wave
type: spec
status: active
date: 2026-07-27
base_sha: e6f914bb80c3666e9f0211f7498766068fd3ea50
depends_on:
  - wave-1-dispatch-controls
  - per-seat-worktree-isolation-protocol
  - wave-1-closeout-report
---

# #246 — Parent-Owned Dispatch Wave: Specification

**Phase A of `deliverable_id: i246-parent-owned-dispatch-wave`.** Reviewed base
`e6f914bb80c3666e9f0211f7498766068fd3ea50`.

This specification is the artifact B.1 reviews. It freezes the Phase C path allowlist (§10) before
implementation. It certifies nothing and confers no authority.

---

## 1. The problem, stated precisely

A multi-model review wave asserts concurrency. Today that assertion is not proof.

PR #259 removed the worst version of the defect. Before it, `dispatch-family-review.sh` auto-derived
`auto-<deliverable>-<phase>-round-<n>` whenever neither concurrency flag was supplied — **byte-identical
across separate sequential invocations** — so two independent sequential runs collided on one batch id and
satisfied the F37 parallelism attestation. #259 added a per-invocation wave nonce that makes that
collision impossible, shipped `verify-dispatch-wave.sh` as a receipt-bound post-facto adjudicator, and
added cross-wave batch-id uniqueness.

What #259 did **not** ship, by its own explicit record
(`scripts/verify-dispatch-wave.sh`, header, "SCOPE OF #246 AS DELIVERED"):

> Steps i-iv are UNIMPLEMENTED. Only step v exists today.

The four missing properties:

1. **per-seat normalized intent digests** recorded before launch;
2. **a parent outside every external-seat root** that reads those intents by explicit path;
3. **one hash-bound parent ledger**;
4. **a complete preflight before the first provider call**.

And one more that #246's acceptance criteria require and no repository surface can currently express:

5. **proof that every eligible seat was launched before the orchestrator began awaiting any seat.**

`verify-dispatch-wave.sh` can prove that child *windows overlapped*. It cannot prove that the parent
*started them all before waiting* — which is the difference between a wave that was designed concurrent
and a wave that merely happened to overlap because seat 1 was still running when seat 2 was started by
hand.

### 1.1 Why this was blocked, and why it is not blocked now

The blocker was structural, not effort. `scripts/_lib/adopter_root.py` resolves the adopter root by
walking up to the first ancestor containing `.git` or `manifests/`. **A git worktree contains its own
`.git` file, so every per-seat worktree is its own adopter root.** The wrapper realpath-confines
`--intent-file` and `--result-file` to that root, and additionally requires `--result-file` to be the
intent's sibling ending in `-dispatch-result.yaml`. So a path from seat worktree A into sibling worktree
B escapes A's root and is refused — correctly.

Per-seat detached worktrees became **mandatory** on 2026-07-25 after the Lane A D.2 interference incident
(a `direct-run` seat mutated `dispatch-family-review.sh:3921` with `if false &&` while a
`static-inspection` seat was reading the same tree). So the shared-worktree configuration a single shared
ledger would otherwise need is exactly the one no longer permitted.

The isolation protocol names two exits. This specification takes **(b)**:

> (a) permit a declared shared wave ledger outside the per-seat root, with an explicit boundary exemption
> that cannot be abused for arbitrary path escape, or **(b) define the normalization step as the canonical
> wave assembly, with the parent wave record reconciling N per-seat intents/results into one hash-bound
> ledger.**

**The key observation that makes (b) sufficient: the parent is not a seat.** The parent process owns the
worktrees — it creates them with `git worktree add --detach` and it runs from a root outside all of them.
Reading N seat directories by explicit path is an ordinary filesystem read by the process that owns them.
It crosses no seat's containment boundary, because the containment boundary is a rule about what a *seat's
wrapper invocation* may address, not a rule about what any process on the machine may read.

**No path-boundary exemption is requested. `scripts/_lib/adopter_root.py` is in this deliverable's
`forbidden_paths` and is not touched.** Requirement 9 of the handoff asks B.1 to prove any proposed
exemption is narrowly typed; the answer here is that there is none to audit.

### 1.2 The live instance of the gap

Lane B's own board is the evidence. All three of its rounds provably overlapped, but **no
`dispatch_batch_id` was recorded at all**, so `verify-lifecycle` emitted `F37-info: sibling receipts have
no dispatch_batch_id` and the overlap had to be established by hand-comparing wrapper timestamps —
using neither the attestation field nor the verifier that same lane shipped. This deliverable's D.2 and
D.5 rounds must not repeat that.

---

## 2. Scope boundary — what this specification does NOT change

Non-negotiable, and B.1 should treat any violation as a P1:

| Invariant | Status |
|---|---|
| Family is the sole strict-P3 cardinality axis | unchanged |
| Author family excluded from every countable seat | unchanged |
| Trust cannot be promoted by route, capability, or ledger state | unchanged |
| A sequential exception can never satisfy a concurrent-wave claim | unchanged, and newly mechanical |
| D.5, D.6, merge, release, issue-closure authority | unchanged |
| Certification semantics; strict-P3 quorum ≥ 3 non-author families | unchanged |
| Repo-boundary containment / adopter-root resolution | unchanged, untouched |
| Per-seat detached worktree isolation | unchanged, mandatory, and now enforced by preflight |
| PR #259's fixture coverage | extended, never weakened; all 34 assertions keep passing |

This deliverable does not close #246. It implements the residual; closure is a maintainer act.

---

## 3. Child intent identity (property 1)

### 3.1 The normalized intent digest

Before any provider call, the parent authors one **dispatch intent** per planned child, inside that
child's own worktree, and records the canonical bytes and their SHA-256.

The digest is computed over a **canonical serialization** — sorted keys, UTF-8, LF line endings, no
trailing whitespace, explicit `null` never emitted — of exactly these fields:

| Field | Why it is bound |
|---|---|
| `reviewed_sha` | a seat reviewing a different commit is a different seat |
| `deliverable_id` | prevents cross-deliverable enrollment |
| `phase`, `round` | prevents stale-round enrollment |
| `role`, `family` | the seat identity; also the strict-P3 cardinality inputs |
| `evidence_cap` | `direct-run` vs `static-inspection` changes what the verdict may rest on |
| `artifact_path`, `result_path` | the child's declared outputs, so results cannot be substituted |
| `seat_root_id` | worktree identity (see §3.2) |
| `generated_at` | freshness, so a stale digest cannot be replayed into a new wave |

**`dispatch_batch_id` is deliberately absent.** Phase 1 of the two-phase binding (§5) cannot contain it:
the parent is the only writer that can allocate an id binding N seats, so a digest containing it would
have to be computed after the id exists, which is after the seal. The D.2 seat of PR #259's board caught
exactly this circularity in the first draft of the mechanism. The child instead **acknowledges** the
parent-allocated id in its receipt, so the id is parent-allocated and child-attested rather than
self-declared on either side.

### 3.2 Ephemeral filesystem spelling must not create identity ambiguity

Requirement 1 forbids the digest from depending on how a path happens to be spelled. Concretely, all of
these must produce the **same** `seat_root_id` for the same worktree:

- `/Users/Jonathan_Oh/Developer/wt-seat-i246-d2-codex`
- `/Users/Jonathan_Oh/Developer/wt-seat-i246-d2-codex/`
- `/Users/Jonathan_Oh/Developer/./wt-seat-i246-d2-codex`
- `/Users/Jonathan_Oh/Developer/wt-seat-i246-d5-glm/../wt-seat-i246-d2-codex`
- the same path reached through a symlinked parent directory
- `/private/var/...` vs `/var/...` (macOS `/var` is a symlink to `/private/var`)

**Rule.** `seat_root_id` is not a path. It is the pair
`(git_common_dir_relative_worktree_name, HEAD_sha)` — derived from
`git -C <seat> rev-parse --git-dir` and `--show-toplevel` after `realpath` resolution, then reduced to
the worktree's stable identity as git itself records it. Two spellings of one worktree yield one
`seat_root_id`; two genuinely different worktrees at the same SHA yield two.

**Corollary the fixture must prove:** the digest is stable under re-spelling and unstable under a real
change of worktree or target.

---

## 4. The parent, and the all-or-nothing preflight (property 2)

### 4.1 Parent placement

The parent MUST run from a root that is outside every external-seat root. Concretely
`realpath(parent_root)` must not be a prefix-path of, nor equal to, nor contained by, any
`realpath(seat_root)`. The dedicated implementation worktree
(`/Users/Jonathan_Oh/Developer/wt-i246-parent-wave`) satisfies this and serves as the parent controller
root. The parent **refuses to run** otherwise — this is a preflight check, not a convention.

### 4.2 Preflight is all-or-nothing and lands before the first marker

The parent reads **every** child intent by explicit path, validates **all** of them, and if **any** child
is invalid it refuses **the entire wave** — no child is launched, no provider is contacted.

The refusal must land **before the first provider marker AND before the first local-probe marker.** That
second clause is load-bearing and is inherited from #228's board: a gate that fires after the local
`--version`/`--help` capability probe has already run is a gate that has already executed the binary. The
fixture asserts both markers are absent.

Preflight checks:

| Check | Refusal reason |
|---|---|
| Parent root inside a seat root | `wave-parent-inside-seat-root` |
| Two children sharing one `seat_root_id` | `wave-seat-worktree-shared` |
| Duplicate `(role, family)` | `wave-duplicate-seat` |
| Duplicate `capture_id` | `wave-duplicate-capture` |
| `git -C <seat> rev-parse HEAD` ≠ `reviewed_sha` | `wave-target-disagreement` |
| Seat worktree not detached | `wave-seat-not-detached` |
| Any child's `reviewed_sha` differing from any other's | `wave-target-disagreement` |
| `round` behind the manifest's latest recorded round | `wave-stale-round` |
| `dispatch_batch_id` already present in any prior ledger | `wave-batch-id-reuse` |
| `generated_at` older than the freshness bound (default 3600s) | `wave-stale-intent` |
| Author family present among the children | `wave-author-family-seat` |
| Intent path is a symlink, or escapes its seat root | `wave-intent-path-invalid` |
| Intent bytes do not re-digest to the recorded SHA-256 | `wave-intent-digest-mismatch` |
| Seat worktree under `/private/tmp` or `/tmp` | `wave-seat-root-ephemeral` |

`wave-seat-root-ephemeral` encodes isolation-protocol item 4: the OS reaped all five Wave-1 worktrees
mid-cycle on 2026-07-24, and that reaping is the probable cause of a lane agent stall.

---

## 5. The two-phase binding and the hash-bound ledger (properties 3, 4)

### 5.1 Why two phases

Requirement 4: seal and validate the planned wave before the first provider call, then finalize results
and receipts **without allowing the child set or intent bytes to drift**. One phase cannot do both — the
results do not exist at seal time, and the batch id cannot exist at digest time (§3.1).

### 5.2 Phase 1 — seal

The parent writes a **sealed wave document** containing: schema version, deliverable, phase, round,
reviewed SHA, parent root id, the planned children (each with `role`, `family`, `evidence_cap`,
`seat_root_id`, `intent_path`, `intent_sha256`, `capture_id`, `mutex_scope`), the freshness bound, and
`sealed_at`. It then computes `wave_seal` = SHA-256 over the canonical serialization of that document.

`wave_seal` is the anti-drift anchor. Between seal and finalize, the child set and every intent's bytes
are fixed. Finalize recomputes the seal from the on-disk intents and **refuses on any mismatch** — which
is how mutation, substitution, deletion, and symlink replacement of a child intent after preflight are
all detected by one mechanism (§9, fixture 4).

### 5.3 Phase 2 — allocate, launch, finalize

1. Allocate `dispatch_batch_id` — unique per wave, collision-proof, and checked against prior ledgers.
2. Launch every eligible child (§6), each receiving `--dispatch-batch-id`.
3. `wait` for all children.
4. Finalize: recompute `wave_seal` from disk; collect per-child exit status, result path, receipt
   binding; determine the terminal disposition (§7); append one wave entry to the ledger.

### 5.4 The ledger is closed and versioned

`manifest/dispatch-wave-ledger.schema.yaml`, `additionalProperties: false` at every level, with a
`ledger_schema_version`. A closed schema is what makes an unknown key a refusal rather than a silently
ignored field — the failure mode that let a capture-id stub certify a seat in #259's round-2 board.

The ledger extends the shape `verify-dispatch-wave.sh` already consumes (`dispatch_waves[]`, each with
`dispatch_batch_id`, `declared_execution_state`, `expected_seats[]`, `children[]`, `parent{}`) with:

```yaml
dispatch_waves:
  - dispatch_batch_id: <unique>
    ledger_schema_version: 1
    declared_execution_state: concurrent   # see §7
    deliverable_id: i246-parent-owned-dispatch-wave
    phase: D.5
    round: 1
    reviewed_sha: <sha>
    wave_seal: <sha256 of the sealed document>
    sealed_at: <tz-aware>
    parent:
      root_id: <parent root identity>
      started_at: <tz-aware>
      await_started_at: <tz-aware>    # NEW — stamped after the LAST launch
      ended_at: <tz-aware>
      interrupted: false
    expected_seats:
      - {role: verifier, family: codex}
      - {role: verifier, family: glm}
    children:
      - role: verifier
        family: codex
        capture_id: <unique>
        seat_root_id: <stable worktree identity>
        intent_sha256: <sha256>
        launch_seq: 0                   # NEW — parent-assigned launch order
        launched_at: <tz-aware>         # NEW — when the parent started it
        started_at: <tz-aware>          # child's own, corroborated by receipt
        ended_at: <tz-aware>
        exit_status: 0
        mutex_scope: null               # NEW — or the substrate token
        mutex_wait_ms: 0                # NEW
```

**Child-authored concurrency labels are not trusted.** `declared_execution_state` is written by the
parent and adjudicated against parent events, child windows, and receipts. A child cannot declare its own
wave concurrent.

---

## 6. Launch-all-before-await, and bounded mutexes (property 5)

### 6.1 The launch discipline

The parent starts **every** eligible independent child before awaiting **any** child. In shell terms:
every child is backgrounded, then `await_started_at` is stamped, then `wait`. Not
`start; wait; start; wait`.

### 6.2 The mechanical proof

A `concurrent` claim requires **all** of:

1. `max(child.launched_at) < parent.await_started_at` — every child was started before the parent began
   waiting. **This is the new property.**
2. `launch_seq` is a complete `0..N-1` permutation with no gaps or duplicates.
3. Every `child.launched_at` lies inside `[parent.started_at, parent.await_started_at]`.
4. Every `child.launched_at ≤ child.started_at` — a child cannot report starting before it was launched.
5. The pre-existing §4 overlap proof from #259 still holds in full: positive-duration windows, non-identical
   windows, a common in-flight instant, receipt binding, one-to-one receipt reconciliation with per-field
   agreement, and parent-window corroboration against receipt-derived spans.

Explicitly insufficient, and each must fail in the fixture: a shared `dispatch_batch_id`; matching
`(deliverable, phase, round)` labels; overlapping untrusted prose in a verdict artifact; a `launch_seq`
that exists but whose `launched_at` values postdate `await_started_at`.

### 6.3 Bounded substrate mutex

A child may declare `mutex_scope: <substrate-token>`. Children sharing a token serialize against each
other. Children with a different token, or `null`, **never wait**.

**Critical placement rule: the mutex is acquired inside the child, after launch — never by the parent
before launching.** A parent that acquired the lock before backgrounding a child would serialize the
*launch*, breaking property 5. The parent launches all N children immediately; a constrained child then
blocks on the lock inside its own process while unrelated children proceed.

The lock is **bounded**: a timeout, after which the child fails honestly and the wave becomes `partial`
(§7) rather than hanging. Denial-of-budget is a B.1 review target: an unbounded mutex is a hang, and a
hang that consumes provider budget while holding a lock is worse than a refusal.

In this deliverable's composition GLM/OpenCode is the constrained substrate and there is one GLM seat per
wave, so the mutex is never contended in practice. The fixture proves the property directly rather than
resting on that.

---

## 7. Seven terminal dispositions, honestly distinct (properties 7, 8)

`verify-dispatch-wave.sh` currently admits four states. Three are added. **All seven must remain
distinguishable; none may be silently coerced into another.**

| State | Meaning | Concurrency claim |
|---|---|---|
| `concurrent` | every eligible seat launched before any await; overlap proven; receipt-bound | **yes** |
| `authorized-sequential` | every child carries a `sequential_dispatch_caveat.reason` | never |
| `one-seat-retry` | exactly one seat re-dispatched after an originally concurrent wave | never for the round |
| `partial` | **NEW** — a child failed or is missing; siblings' evidence preserved | never |
| `preflight-failed` | **NEW** — refused before any provider/local-probe marker | never |
| `parent-interrupted` | **NEW** — parent crashed or was signalled mid-wave | never |
| `legacy-unknown` | pre-feature wave; advisory, never a hard fail | never |

Rules that keep them distinct:

- **`partial` preserves artifacts.** A failed or missing child must prevent a completed-concurrent claim
  **without erasing successful sibling evidence** (requirement 8). Every successful child's result,
  artifact, capture and receipt survive; the wave records which child failed and why. A failed child is
  not permission to erase evidence or silently rerun the whole wave.
- **`one-seat-retry` binds to the original wave** via `retry_of: <original dispatch_batch_id>` and cannot
  relabel the round. The original wave's own state is untouched by the retry.
- **`authorized-sequential` is truthful but never sufficient.** It satisfies its own state and can never
  satisfy a concurrent-wave requirement. `--allow-sequential` remains an honesty mechanism, not an
  alternate default and not a path to claim concurrency.
- **`parent-interrupted` is claimable only with `parent.interrupted: true` and no `ended_at`.** A crashed
  parent cannot produce a `concurrent` claim even if the children that did run happened to overlap.
- **`legacy-unknown` stays readable and advisory.** Historical receipts are never retro-certified.

---

## 8. Historical receipts and manifest-version coverage (properties 10, 11)

### 8.1 Never retro-certify

Historical receipts remain readable and are labeled unknown/unattested unless they already carry
mechanically sufficient proof. `legacy-unknown` never hard-fails.

### 8.2 The exact-version condition is the defect

`scripts/verify-lifecycle.sh:1699` reads `if manifest_version == "1.7.0":`. The schema enum
(`manifest/deliverable-manifest.schema.yaml:17`) admits **nineteen** values, 1.7.0 through 1.14.0, and
deliverable manifests in `manifests/` additionally use 2.0.0 and 2.1.0. So the intended fail-closed rule
fires for exactly one of them and every later version receives informational behavior — #246 item C.

**Fix:** replace the equality with a semver comparison `>= 1.7.0` across all supported versions. No
version-keyed exemption replaces it; that would re-create the same defect one layer down.

### 8.3 The measured blast radius, and how it is handled

`verify-lifecycle.sh --mode strict-p3` was run across every manifest at `>= 1.7.0`. **Exactly five
manifests, seven sibling phases** flip from informational to gated:

| Manifest | `manifest_version` | Phases |
|---|---|---|
| `manifests/i205-sboxfs.yaml` | 2.1.0 | 1 |
| `manifest/eh-2-route-attestation-pins-reratification.yaml` | 1.14.0 | 1 |
| `manifest/eh14-advslot.yaml` | 1.14.0 | 3 |
| `manifest/v2-wave1-C2.yaml` | 1.14.0 | 1 |
| `manifest/v2-wave3-C3.yaml` | 1.14.0 | 1 |

Their receipts carry neither a `dispatch_batch_id` nor a `sequential_dispatch_caveat`, so their real
ordering is genuinely unknown. The disposition is to **label** them, using the **existing**
`historical_receipt_gaps` schema surface rather than a new key:

- its `strict_p3_certified` property is an enum admitting only `false`, so an entry **cannot** claim
  certification;
- `disposition: accepted-non-blocking-debt` states the posture explicitly;
- `verify-historical-receipt-gaps.sh` already validates it and already requires a `closure_reason`;
- it requires an `owner` and an `evidence_summary`, so labeling is disclosure by construction.

Rejected alternatives: retro-attesting those receipts (fabricates ordering evidence for waves whose
ordering nobody knows) and exempting them by manifest version (the defect being fixed).

---

## 9. Required falsification fixtures

`examples/parent-owned-dispatch-wave-fixture.sh`. **Runs real child processes with deterministic markers.
Concurrency is never "proven" solely by feeding a handcrafted passing ledger to the verifier.** Each child
is a real backgrounded process that touches a marker file with a timestamp; the parent's launch discipline
is observed from those markers, not asserted.

| # | Property | Expected |
|---|---|---|
| 1 | Three sequential children sharing a hand-added/deterministic ID | **FAIL** concurrency attestation |
| 2 | Real parent-launched three-child wave | **PASS**, and prove launch-all-before-await |
| 3 | One invalid child intent | all-or-nothing refusal, **no provider marker AND no local-probe marker** |
| 4a | Child intent **mutated** after preflight | detected via `wave_seal` |
| 4b | Child intent **substituted** after preflight | detected |
| 4c | Child intent **deleted** after preflight | detected |
| 4d | Child intent **replaced by a symlink** after preflight | detected |
| 5a | Duplicate seat `(role, family)` | FAIL |
| 5b | Duplicate `capture_id` | FAIL |
| 5c | Missing receipt for a declared child | FAIL |
| 5d | Mismatched family/role between ledger and receipt | FAIL |
| 5e | Result substitution | FAIL |
| 5f | Parent-window violation | FAIL |
| 6a | Zero-duration child window | cannot prove overlap |
| 6b | Non-advancing (byte-identical) windows | cannot prove overlap |
| 6c | Malformed timestamp | cannot prove overlap |
| 6d | Missing timestamp | cannot prove overlap |
| 7a | Parent crash/interruption | artifacts preserved, **no** completed-concurrent claim |
| 7b | Partial child failure | siblings' evidence preserved, **no** completed-concurrent claim |
| 8 | One-seat retry after a concurrent wave | bound to the original; cannot relabel the round |
| 9 | Authorized sequential exception | truthful, but **cannot** satisfy a concurrent-wave requirement |
| 10 | Same-substrate mutex | serializes only the constrained children; unrelated provider starts without waiting |
| 11 | Historical receipts | readable as unknown/unattested |
| 12 | Manifest-version coverage | gate fires across **every** supported version, not one literal |
| 13 | Valid structure | **ACCEPTED** — non-vacuity control |
| 14a | Generic repo-boundary traversal (`../outside`) | **refused** |
| 14b | In-repo symlink escaping the allowed root | **refused** |
| 15 | `launch_seq` present but `launched_at` postdates `await_started_at` | FAIL — the "backgrounded but actually serialized" case |
| 16 | Digest stability under path re-spelling (§3.2) | same `seat_root_id`; different worktree ⇒ different id |

Non-vacuity (13, 16) matters as much as the refusals: a verifier that refuses everything is not a fix.

`examples/dispatch-wave-fixture.sh` (PR #259, 34 assertions) must keep passing **unchanged**.

---

## 10. Frozen Phase C path allowlist

Implementation may touch **only** these paths. Anything broader requires written justification and a
fresh B.1 review of the expanded scope.

### New

| Path | Purpose |
|---|---|
| `scripts/dispatch-wave.sh` | the canonical parent command: `seal` / `preflight` / `launch` / `finalize` / `run` |
| `manifest/dispatch-wave-ledger.schema.yaml` | closed, versioned ledger schema |
| `examples/parent-owned-dispatch-wave-fixture.sh` | the §9 corpus |
| `examples/parent-owned-dispatch-wave-fixtures/**` | its fixture data |

### Extended (additive; existing behavior preserved)

| Path | Change |
|---|---|
| `scripts/verify-dispatch-wave.sh` | `wave_seal` verification; launch-all-before-await; 3 new states; `mutex_scope`; also make it executable (it ships `rw-r--r--` while every sibling verifier is `rwxr-xr-x`) |
| `scripts/verify-lifecycle.sh` | F37 semver gate (§8.2); recognize `historical_receipt_gaps` as the labeled-unattested disposition |
| `scripts/dispatch-family-review.sh` | accept the parent-sealed intent; acknowledge the parent-allocated batch id; record `wave_seal`. **No containment relaxation, no new escape seam.** |
| `scripts/llm-dev` | `dispatch-wave` entry point |
| `scripts/verify-all.sh` | register the new fixture (0/1/2 exit contract) |
| `scripts/check-meta-orchestrator-handoff.sh` | field 11, the concurrent-wave contract (#246 item D) |
| `examples/meta-orchestrator-handoff/**` | update the PASS and FAIL corpus for field 11 |
| `examples/dispatch-wave-fixture.sh`, `examples/dispatch-wave-fixtures/**` | additions only |
| `templates/00-orchestrator-runbook.md`, `templates/02-phase-dispatch-handoff.md`, `templates/24-meta-orchestrator-kickoff.md` | concurrent-wave contract; §10.5 becomes 11 fields; the lifecycle concurrency/fan-in matrix |
| `framework.md`, `playbook.md` | F37 doctrine update + the fan-out/fan-in matrix |
| the five §8.3 manifests | `historical_receipt_gaps` labeling |
| this deliverable's own lifecycle surface | manifest, spec, handoff, ledger entry, retro, `review-board/i246-parent-owned-dispatch-wave/**` |

### Forbidden (in the manifest, and load-bearing)

`scripts/_lib/adopter_root.py` · `scripts/_lib/run_state*` · `scripts/_lib/route_trust.py` ·
`scripts/_lib/agy-health.sh` · `scripts/verify-d6-gate.sh` · `scripts/verify-coverage.sh` ·
`manifest/deliverable-manifest.schema.yaml` · `manifest/lifecycle-receipt-inventory.schema.yaml` ·
`manifest/route-attestation-profiles.yaml` · `manifest/route-profile.schema.yaml`

`adopter_root.py` heads that list deliberately: the whole design rests on **not** needing to change it.

### 10.1 Two docs-truth defects fixed in passing

Both are stale in `main` right now and both concern this exact feature:

1. `templates/02-phase-dispatch-handoff.md` §"v1.7.0 wrapper flags" states *"v1.10.3 wrapper receipts
   auto-fill a deterministic batch id for B.1/B.2/D.2/D.5 sibling phases"*. PR #259 replaced that
   determinism with a per-invocation nonce precisely because it was the collision.
2. `framework.md` F37 states *"Full wrapper-owned `--batch` fan-out … is intentionally deferred to
   v1.8."* This deliverable ships it.

---

## 11. Interface: `scripts/dispatch-wave.sh`

```
dispatch-wave.sh seal      --plan <plan.yaml> --out <sealed.yaml>
dispatch-wave.sh preflight --sealed <sealed.yaml>
dispatch-wave.sh launch    --sealed <sealed.yaml> --ledger <ledger.yaml>
dispatch-wave.sh finalize  --sealed <sealed.yaml> --ledger <ledger.yaml>
dispatch-wave.sh run       --plan <plan.yaml> --ledger <ledger.yaml>   # seal→preflight→launch→finalize
```

Exit codes, matching the repository's established contract:

| Code | Meaning |
|---|---|
| 0 | success |
| 1 | usage / schema violation |
| 2 | missing dependency (`python3` / PyYAML) — SKIP under `verify-all` |
| 3 | a wave claim is false |
| 64 | **preflight refusal** — the wave was refused before any provider or local-probe marker |

`64` is distinct from `3` on purpose: a refused wave and a false claim are different events, and
conflating them would make `preflight-failed` indistinguishable from a lie.

---

## 12. Acceptance evidence

`verify-all` alone is **not** sufficient and no success claim may rest on it. The load-bearing evidence is:

1. `examples/parent-owned-dispatch-wave-fixture.sh` exits 0 with every §9 assertion.
2. `examples/dispatch-wave-fixture.sh` exits 0 **unchanged**.
3. The terminal D.2 and D.5 waves were **launched by the parent command itself**, and
   `scripts/verify-dispatch-wave.sh --ledger <parent-authored ledger> --receipts <canonical inventory>`
   exits 0 reporting `CONCURRENT proven` and `receipts reconciled`.
4. Exactly one lifecycle terminal check, matching the evidence — expected
   `--mode provider-limited-fallback`.

Item 3 is what separates this deliverable from PR #259: the primitive is not merely callable, it
adjudicated a real board round that it also launched.

---

## 13. Known residuals, stated plainly

Honesty about what this does **not** make unforgeable:

1. **A coordinator that fabricates the ledger, the intents, and the receipts consistently still passes.**
   Inherited from #259 and not solved here. There is no signed or externally anchored time source in this
   repo. The parent ledger raises the cost — a forger must now also produce N per-seat intents inside N
   real detached worktrees at the right SHA, with digests that re-verify, plus a `wave_seal` consistent
   with all of them, plus wrapper-written receipts. It is not unforgeable.
2. **A parent window wider than reality still passes.** There is no parent-side receipt to bind it to.
   Documented in #259, unchanged.
3. **`launched_at` is parent-authored.** Property 5 rests on the parent's own timestamps, corroborated by
   the constraint `launched_at ≤ started_at` against receipt-backed child starts. A parent that lies about
   `launched_at` while its children genuinely overlapped produces a true `concurrent` verdict by a false
   route. The check is bounded by receipt evidence, not anchored to it.
4. **B.1 cannot dogfood the command it reviews** (§1.2 of `route-readiness.yaml`). One of three rounds is
   proven concurrent by the pre-#246 standard.
5. **Two of three families.** Everything here is advisory. strict-P3 is HELD.

These belong in the B.1 review's attack surface, not hidden from it.

---

# Revision 2 — corrections applied after the B.1 board (2026-07-27)

Both B.1 seats returned **Request changes**. Six P1s and nine P2/P3s were raised; **every one was
accepted**. This section records what changed, so a reader comparing revision 1 against the
implementation is not left inferring it. The reviewed target for B.1 was
`5f6122dd03551cb4c2135e1efda9e998fcfa2e77`; consolidation is in
`review-board/i246-parent-owned-dispatch-wave/B.3-provider-limited-record.yaml`.

## R2-1 — §6.2 is replaced: launch-before-await is a control-flow property, not a predicate

**codex-B1-P1-1.** Revision 1 proved the property with `max(child.launched_at) <
parent.await_started_at`. That predicate only proves the parent *recorded* an await stamp after its
launch stamps. The seat's counterexample: launch A; begin polling A while A is in flight; launch B
before A ends. Truthful `launched_at` values, a complete `launch_seq`, an `await_started_at` after
B's launch — **every conjunct passes on a parent that awaited early.**

The property is now enforced structurally and proven by **deadlock**. Each child writes its start
marker and then blocks on a release token. The parent forks every child in a loop containing no
await-capable operation, stamps `await_started_at`, releases, and only then waits once. A parent
that awaits before launching every child cannot terminate: the child it waits on never finishes,
because release comes only after the last fork.

The verifier requires `launch_barrier.enforced` literally true and
`children_blocked_before_release == N`. A parent that released early shows fewer blocked children
than it launched — the observable signature no timestamp comparison can produce. **Timestamps are
now corroborating; the barrier is the proof.** Measured: the conforming 3-child wave reports 3/3
blocked; the violating parent reports 2/3, burns the barrier timeout, and finalizes `partial`.

Also narrowed, per both seats: preflight completes before any **dispatch child, provider binary or
wrapper capability probe** — not before any OS child process, since preflight itself runs `git`.
Revision 1 overclaimed.

## R2-2 — `historical_receipt_gaps` gets ZERO gate effect

**codex-B1-P1-2.** Revision 1 §8.3 proposed recognizing the manifest's own
`historical_receipt_gaps` as the disposition for a failing F37 phase. That is an unrestricted
opt-out: nothing proves an entry is historical or pre-feature, so any manifest could add
`disposition: accepted-non-blocking-debt` with free-form text and escape the gate.
`strict_p3_certified: false` describes the gap *item*, not the surrounding lifecycle verdict. I was
pleased with that reuse; the seat was right that it was an exemption wearing a disclosure label.

Suppression now lives in a **closed, content-hash-bound, non-self-asserted pin table inside
`scripts/verify-lifecycle.sh`** — already in the frozen allowlist, so no scope widening. A manifest
cannot add itself; only a reviewable code change can. Each of the 7 entries pins the sha256 of the
sibling receipt identities in that phase, so re-dispatching **invalidates** the pin
(`f37-legacy-pin-stale`) rather than inheriting it. Pinned phases report `F37-legacy-unattested` and
can never satisfy a concurrent-wave requirement, strict-P3 completion, or a D.5/D.6 gate.

Proven structurally rather than asserted: the only two mentions of `historical_receipt_gaps` inside
the F37 code region are comments. The gate cannot consult a field it never reads.

## R2-3 — `intent_sha256` covers RAW FILE BYTES

**glm-B1-P1-2, the most consequential finding of the round.** Revision 1 §3.1 digested exactly
eleven fields, so `prompt_path`, `expected_cli`, `expected_model`, `expected_provider`,
`review_mode`, `dispatch_method` and `status` were unprotected. A post-seal `prompt_path` swap
recomputed the subset digest identically, re-sealed identically, finalize passed — **and the child
reviewed a prompt the sealed wave never bound.** That directly falsified revision 1's §5.2 claim
that one mechanism catches mutation, substitution, deletion and symlink replacement.

`intent_sha256` is now the SHA-256 of the raw intent file bytes, which removes the class rather
than patching one field back in. `prompt_sha256` is additionally restored to the digest set, since
`verify-dispatch-wave.sh`'s own step *i* always specified a prompt hash and revision 1 dropped it.

## R2-4 — other accepted findings, now mechanical

| Finding | Correction |
|---|---|
| glm-P1-1 | `exit_status` required and `== 0` for every child. A concurrent wave is a COMPLETED wave; reconciliation is not success. |
| glm-P1-3 | Every new field fails closed on absence — `await_started_at`, the barrier record, `exit_status`, `mutex_scope`. |
| glm-A2-P1-1 | `N >= 2` is an explicit named floor for `concurrent`, reported on its own terms instead of as a "frozen clock" artifact. Empty child sets are refused at seal. |
| codex-P2-1 | Result objects validated at consumption: realpath, regular-file, and `result_sha256` over the bytes actually read. |
| codex-P2-2 | `seat_root_id` carries `repo_id` = sha256(realpath of git-common-dir + root-commit oid), so two clones with a same-named worktree at one SHA no longer collide. |
| codex-P2-3 | Kernel-managed advisory lock; lock-wait timeout distinct from provider timeout; wave-level deadline; `parent-interrupted` outranks `partial`; durable pre-finalization record makes a crashed parent recoverable and is where `preflight-failed` lives. |
| glm-P2-2 | `retry_of` resolved: self-reference, dangling reference and depth > 3 all fire. |
| glm-P2-3 | `mutex_scope` parent-authored, `""` normalized to `null`. |
| glm-P2-5 | `expected_seats` reconciled against the manifest roster; a `partial` wave declaring no failed child fires, because erasure is cheaper than fabrication. |
| glm-P3-2 | Preflight `git` calls documented as side-effect-free reads. |

## R2-5 — the adjudicated split

The seats disagreed on `historical_receipt_gaps` severity: codex **P1**, glm **P3** ("adequately
machine-locked, not self-serving in fact"). **Adjudicated toward codex.** glm verified that the
*existing* `verify-historical-receipt-gaps.sh` validates a gap entry's shape, which is true; codex
evaluated the *proposed change*, where consulting that field to suppress F37 lets any manifest
escape. The disputed artifact is the proposed mechanism, so codex's framing governs — and the fix
preserves glm's disclosure concern, so no evidence is lost by siding with codex.

## R2-6 — residuals, corrected and newly admitted

Revision 1 §13 listed five. glm found three the design did not admit; all are now on the record.

1. **(6) `await_started_at` is parent-authored on both sides.** Largely *dissolved* by R2-1: once
   the barrier is the proof, the stamp is corroborating. The remainder is disclosed rather than
   described as corroborated.
2. **(7) The seal is a snapshot, not a watch.** A swap-and-restore between launch and finalize
   defeats it without full fabrication, so revision 1's §13.1 forgery-cost claim was overstated for
   that path. **The planned mitigation is NOT implemented** — see R2-7.
3. **(8) Erasure is cheaper than fabrication.** Addressed by roster reconciliation and the
   partial-without-failure refusal, but the underlying asymmetry stands: removing evidence is
   cheaper than forging it.

## R2-7 — DEFERRED, and why: the wrapper-side seal echo

Revision 1 §10 listed `scripts/dispatch-family-review.sh` for "narrowly necessary integration". The
parent-allocated `dispatch_batch_id` already flows through the existing `--dispatch-batch-id` flag
and is recorded on both the dispatch result and the receipt — verified in this deliverable's own B.1
round — so no wrapper change was needed for that.

The **child-attests-the-seal** mitigation for residual (7) — each child re-verifying its own intent
digest at read time and binding it into its receipt — **is not implemented.** Adding it means
editing a 379 KB production wrapper that governs every dispatch in the repository, for a mitigation
that narrows one already-disclosed residual. That is disproportionate risk for this slice.

Stated plainly so it is not mistaken for done: **the TOCTOU swap-and-restore residual is open, and
the second-writer attestation that would narrow it is future work.** It is queued in the manifest
rather than left in prose.

## R2-8 — findings against my own work, found by self-testing rather than by the board

Recorded because they belong in the same ledger as the board's findings.

- **AF-1.** My B.1 launcher stamped `launched_at` inside the backgrounded unit, so
  `await_started_at` preceded both children's stamps by ~19 ms on a genuinely concurrent wave. `foo
  &` forks before the function body runs, so a child-side stamp records scheduling, not launch. The
  parent now stamps pre-fork. Superseded in severity by codex-P1-1, which showed the timestamp
  approach cannot prove the property at all.
- **`flock(1)` does not exist on macOS.** The mutex path failed with "command not found", the child
  exited 98, and the wave honestly recorded `partial`. The state machine was right; the lock was
  broken. Now uses `fcntl.flock` on the inherited fd, preserving kernel-release-on-death portably.
- **The run directory was shared across waves.** Derived from the sealed-document path, so two
  waves from one plan leaked child markers between runs — a prior run's `failure_reason` surfaced on
  a later wave's child. Now keyed on the wave seal and swept before launch.
- **Two fixture assertions passed vacuously** when the ledger was missing ("state != concurrent" is
  trivially true of a nonexistent file). Both now require the ledger to exist and name a state.
- **My checker accepted a NEGATED contract.** The field-11 positive regex matched "does not say to
  start every seat before awaiting any seat". Assertion (a) is now negation-aware. This is the same
  absence-as-agreement defect the board kept finding in the design — this time in my test of it.
- **#228 bootstrapping deadlock (out of scope, recorded).** Its `canonical-inventory-missing` gate
  requires the declared inventory to exist, while the inventory schema requires `receipts` non-empty
  — so a new deliverable's first dispatch needs an intentionally schema-invalid placeholder. Lane B
  never hit this because the check was added by Lane B's own round-2 correction.
  `manifest/lifecycle-receipt-inventory.schema.yaml` is in this deliverable's `forbidden_paths`.

---

# Revision 3 — corrections applied after the D.2 board (2026-07-27)

Both D.2 seats returned **Request changes**: codex (adversarial) with 1 P1 + 3 P2, glm (alignment)
with 1 P1 + 4 P2 + 3 P3. **Every finding accepted.** Consolidation is in
`review-board/i246-parent-owned-dispatch-wave/D.3-provider-limited-record.yaml`; fixes in
`D.4-fix-summary.md`.

## R3-1 — the launch barrier is ATTESTED, not witnessed (codex-D2-P1-1)

The most consequential finding of the deliverable, and it changes what may be claimed. Revision 2
replaced an unprovable timestamp predicate with a launch barrier and treated the barrier as the
proof. But `launch_barrier.enforced` and `children_blocked_before_release` are both authored by the
same principal that decides when to fork, await and release, and neither is bound into a child
receipt. A non-conforming parent can write N barrier markers, declare `enforced: true`, and supply
receipt-backed overlapping windows; the verifier cannot distinguish that from the shipped launcher.

In the seat's words: *"materially equivalent to the timestamp evidence it replaced: harder for the
supplied launcher to get wrong accidentally, but no harder for the ledger author to assert
falsely."*

**Accepted without argument.** The verifier no longer prints "CONCURRENT proven (parent-owned)". It
now states two things separately:

- **overlap is PROVEN** — receipt-bound, one-to-one, per-field;
- **launch-all-before-await is ATTESTED, not witnessed** — parent-authored; the barrier makes a
  *conforming* launcher unable to get the ordering wrong by accident, because an early-awaiting
  parent deadlocks (proven by fixture), but it does not stop a dishonest ledger from asserting it.

The fixture asserts both strings, so re-inflating the attestation into a proof breaks the corpus.
Closing the gap needs a second writer and is queued
(`ra-i246-barrier-second-writer`, priority **blocking**). **This is the honest ceiling of what
#246 delivers, and it is lower than revision 2 claimed.**

## R3-2 — the schema stated a DEFERRED mitigation as fact (glm-D2-P1-1)

`manifest/dispatch-wave-ledger.schema.yaml`'s `wave_seal` description read "…which is why each child
re-verifies its own intent digest at read time and binds it into its receipt" — present tense,
active, unhedged. Spec R2-7, R2-6 and the manifest queue all say that mitigation is **not
implemented**, and `scripts/dispatch-family-review.sh` contains **zero** references to `wave_seal`.

As the seat put it: the tree was honest three times and misleading once, and a reader consulting the
field definition to learn what `wave_seal` guarantees would have concluded the TOCTOU residual was
mitigated. **This was the fourth docs-truth defect** — the one I asked the seat to look for and did
not find myself. Reworded to state the deferral, name the residual as OPEN, and point at R2-7.

## R3-3 — the remaining accepted findings

| Finding | Correction |
|---|---|
| codex-D2-P2-1 | `wave_deadline_seconds` was sealed, recorded, and **never read**. A declared bound that is not enforced is worse than none, because a reader trusts it. Now enforced by a monotonic wait loop that TERMs the child's process **group** on expiry, records `wave-deadline-exceeded` per child, and notes it in the pre-finalization record. |
| codex-D2-P2-2 | Failure lost precedence to the `one-seat-retry` and `authorized-sequential` labels, so completed FAILED work could wear an honest-looking label. Failure now outranks both; only `parent-interrupted` sits above it. |
| codex-D2-P2-3 | The legacy pins hashed four editable identity labels, so restoring `run_id\|role\|family\|round` revived a stale pin regardless of every other field. My "bound to the exact historical evidence" claim was too strong. Pins now hash full canonical receipt content; all seven recomputed. |
| glm-D2-P2-2 | `verify-dispatch-wave.sh` was still mode 100644 while every sibling verifier is 100755. §10 committed to fixing it and I reported it done; `git add -A` had silently reset the index mode because the filesystem `chmod` was unavailable. Set via `git update-index --chmod=+x` and verified to survive the commit. |
| glm-D2-P3-7 | The `examples/parent-owned-dispatch-wave-fixtures/**` allowlist entry was never used — the corpus builds its repo and worktrees at runtime. Removed rather than left as a false signal. |
| glm-D2-P3-8 | The new fixture returned 0 on a missing dependency, so `verify-all` could not tell SKIP from PASS. It now exits 2 and `verify-all` records it as skipped. Reporting a skipped corpus as passing claims coverage that never ran. |

## R3-4 — glm-D2-P2-3: the wrapper items, mapped individually

Revision 1 §10 listed `scripts/dispatch-family-review.sh` for three things. Revision 2 folded them
into one deferral without mapping them, which the seat correctly called out. Item by item:

1. **"echo the parent-allocated batch id into the receipt" — DONE, and it required no wrapper
   change.** The existing `--dispatch-batch-id` flag already records the id on both the dispatch
   result and the receipt. Verified in this deliverable's own B.1 and D.2 rounds.
2. **"accept the parent-sealed intent" — DONE, also with no wrapper change.** The wrapper already
   takes `--intent-file`; the parent authors that file, so a parent-sealed intent is consumed by
   construction. Nothing needed adding.
3. **"record `wave_seal`" — NOT DONE, and it is the second-writer mitigation.** This is the only
   one of the three that requires editing the wrapper, and it is deferred. Tracked by
   `ra-i246-toctou-child-attests-seal-deferred` and, for the barrier, `ra-i246-barrier-second-writer`.

## R3-5 — glm-D2-P2-5: the pin table is data-in-code, accepted with the tradeoff stated

Seven SHA-256 values live as a literal Python dict in `scripts/verify-lifecycle.sh`. The seat notes
this is data-in-code, extensible only by a maintainer, and will rot. All true. It is accepted
deliberately: **non-self-assertion is the property that matters**, and any configuration-file
mechanism would hand the manifest — or an adopter — a way to add its own key, which is exactly the
unrestricted opt-out codex-B1-P1-2 rejected. Rot is bounded because the pins cover seven historical
phases that will not grow, and a stale pin fails **closed** with a named diagnostic rather than
silently passing.

## R3-6 — glm-D2-P2-4: D.2 provenance, and the scope expansion

D.2 ran across three SHAs before settling (`dfe33177` → `8415f820` → `57bf517c`), because two
#228 binding refusals and one of my own errors each required a fix before the board could dispatch.
The seat is right that this was not consolidated to the "scaffolding-only" standard B.1 met. The
full sequence, with the reason for each re-pin, is recorded in
`D.3-provider-limited-record.yaml` → `provenance_disclosures` rather than left for a reader to
reconstruct.

**The declared allowlist expansion** (`examples/lifecycle-receipt-fixtures/**`,
`examples/v1_8-fallback-fixtures/**`) is documented in the manifest above `historical_receipt_gaps`
and is named in the D.5 prompt as something the terminal round must judge. It exists because my
Phase 0 blast-radius measurement scanned `manifests/` and `manifest/` and **never scanned
`examples/`** — so 29 fixture inventories at 1.8.0/1.11.0/2.0.0/2.1.0 that the exact-version
condition had exempted began failing correctly. Field 11 is gated behind
`--require-concurrent-wave-contract` for the same reason, which is a real partial weakening of
#246's acceptance criterion and is disclosed as such.
