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
