# B.1 adversarial review — `i246-parent-owned-dispatch-wave`

**Seat:** glm (adversarial). **Family:** glm.
**Reviewed target:** `081e2b3a24b93b79ff5eb68845679afbf39edb72` (immutable). **Base:** `e6f914bb80c3666e9f0211f7498766068fd3ea50`.
**Artifact under review:** `docs/specs/i246-parent-owned-dispatch-wave-spec.md` (the Phase A **specification**, pre-implementation). `scripts/dispatch-wave.sh` does not exist yet.
**Evidence cap:** static-inspection. Read and reason only. No file modified. `git diff --stat` is empty.

---

## Summary

The design is directionally correct and the isolation argument (§1.1, the parent is not a seat) is sound.
But the spec carries **four P1 "absence is agreement" defects** — the exact shape `verify-dispatch-wave.sh`
has been burned by three times (P1-1, P2-4, P1-C in the verifier header) — plus a regression in the intent
digest bound, an un-anchored second operand on the headline property, a `partial`→`concurrent` coercion that
§13.1 overstates, and a failed-child wave that certifies `concurrent` because the field denoting failure is
neither required nor corroborated.

Each P1 below is accompanied by a concrete in-head counterexample: exact YAML that the §6.2 conjuncts as
*written* would accept.

---

## P1 — would let a degenerate input certify, or ship a false concurrency claim

### P1-1. `concurrent` has no explicit N≥2 floor; single-child is blocked only by a side-effect with a wrong diagnostic

§6.2 enumerates the `concurrent` conjuncts. Conjunct 2 is "`launch_seq` is a complete `0..N-1`
permutation." For N=1 that is `[0]` — trivially complete. Conjunct 5 inherits "#259's overlap proof … in
full" and then **enumerates** its sub-properties: "positive-duration windows, non-identical windows, a
common in-flight instant, receipt binding, …". The enumeration **omits the `>= 2` floor** that the shipped
verifier actually enforces (`verify-dispatch-wave.sh:403`: `overlap_all = len(child_windows) >= 2 and …`).

The only thing in the enumerated list that catches a single-child wave today is "non-identical windows",
implemented at `:431-442` as `len(distinct_windows) == 1 → refuse`. For N=1 that fires — but with the
diagnostic *"all 1 child windows are byte-identical … a frozen/mocked clock"*, which is the **wrong
reason** (the clock is fine; there is just one child). The §6.2 prose "non-identical windows" is ambiguous
between "not all identical" (the shipped impl, catches N=1 as a side-effect) and "pairwise non-identical"
(vacuously true for N=1). An implementer reading §6.2 literally, who writes the pairwise reading or who
"fixes" the frozen-clock check to only fire for N≥2, opens a single-child `concurrent` pass.

**There is no §9 fixture that falsifies single-child `concurrent`** (fixture #2 is explicitly three-child),
so even if the shipped floor survives Phase C, a future regression is silent.

Counterexample the §6.2 conjuncts as written accept (assuming pairwise reading of "non-identical"):

```yaml
dispatch_waves:
  - dispatch_batch_id: "wave-p1-1-single"
    declared_execution_state: concurrent
    expected_seats: [{role: verifier, family: codex}]
    parent:
      started_at: "2026-07-27T00:00:00Z"
      await_started_at: "2026-07-27T00:00:01Z"
      ended_at: "2026-07-27T00:00:30Z"
    children:
      - role: verifier
        family: codex
        capture_id: "single"
        launch_seq: 0
        launched_at: "2026-07-27T00:00:00Z"
        started_at: "2026-07-27T00:00:05Z"
        ended_at: "2026-07-27T00:00:20Z"
        exit_status: 0
```
1: `max([00:00:00]) = 00:00:00 < 00:00:01` ✓ · 2: `[0]` complete ✓ · 3: `00:00:00 ∈ [00:00:00, 00:00:01]` ✓ ·
4: `00:00:00 ≤ 00:00:05` ✓ · 5: positive duration ✓; "non-identical windows" pairwise-vacuous ✓; "common
in-flight instant" vacuous over one element ✓.

**Empty wave (N=0):** §6.2 conjunct 1 is `max(child.launched_at) < parent.await_started_at`. `max([])` is
undefined (a Python `ValueError`, or an implementer `if children:` guard that skips — absence as
agreement). §4.2's preflight table does **not** list "children[] empty" as a refusal; only the shipped
verifier's `:324-328` catches it. The spec's new parent preflight is not pinned to refuse it.

**Fix:** add `N ≥ 2 children` as an explicit named conjunct of `concurrent` in §6.2 (not inherited by
implication from "in full"); disambiguate "non-identical windows" to "not all identical, and N≥2"; add a
§9 fixture that refuses single-child and empty `children` `concurrent` with a correct diagnostic.

### P1-2. `parent.await_started_at` absent is not a §4.2 refusal and not bounded — absence-as-agreement on the headline property

§6.2 conjunct 1, the **new** property #246 exists to add, is
`max(child.launched_at) < parent.await_started_at`. §4.2 lists fourteen preflight refusal reasons; **none**
of them is "`await_started_at` absent / empty / non-tz-aware." §5.4 shows `await_started_at: <tz-aware>` in
the ledger example but does not state the verifier or preflight refuses its absence.

This is the P1-C shape ("absence treated as agreement") one layer up, on the load-bearing new operand. If
the Phase C implementer writes the conjunct defensively — `if parent.get("await_started_at"): <check>` —
an absent value **skips conjunct 1 entirely**. The wave passes conjuncts 2–5 on genuinely-overlapping,
receipt-backed children (real overlap) and conjunct 1 is satisfied vacuously. Property 5 is then unproven
on a `concurrent` verdict that claims to prove it.

Counterexample:

```yaml
dispatch_waves:
  - dispatch_batch_id: "wave-p1-2-no-await-ts"
    declared_execution_state: concurrent
    parent:
      started_at: "2026-07-27T00:00:00Z"
      ended_at: "2026-07-27T00:00:30Z"
      # await_started_at: ABSENT — not a §4.2 refusal
    children: [3 genuinely overlapping, receipt-backed children]
```

If the implementer instead lets `max([...]) < None` raise, the verifier **crashes** (no clean exit 64/3) —
failure-by-TypeError, which is not the same as the deliberate refusal §11 promises. Either failure mode is
wrong; only an explicit "required, tz-aware, fail-closed" rule fixes it.

**Fix:** add `wave-parent-await-timestamp-absent` to the §4.2 preflight table; state in §6.2 that
`await_started_at` is required, non-null, tz-aware, and that absent/blank/unparseable is a refusal, not a
skip. Add a §9 fixture for it (the prompt's "15th refusal" — it is the one that matters because it is on
the headline property).

### P1-3. The §3.1 digest dropped `prompt_hash`; non-digested intent fields are unprotected (regression vs the shipped design)

§3.1 binds exactly eleven fields. The shipped design the spec extends binds more. `verify-dispatch-wave.sh`
header, step **i** (lines 117–122):

> Digested fields: deliverable, phase, round, role, family, **prompt hash**, and — per the D.2 seat's second
> point — the TARGET IDENTITY and FRESHNESS …

The new §3.1 table has **no `prompt_hash` / `prompt_path`**. It adds `evidence_cap`, `artifact_path`,
`result_path` — useful — but drops the prompt hash.

Why this is exploitable, concretely. The parent-authored intent file (visible in
`examples/dispatch-wave-fixture.sh:229-249`) contains fields **not** in the §3.1 set: `prompt_path`,
`expected_cli`, `expected_model`, `expected_provider`, `review_mode`, `dispatch_method`, `status`. §3.1
says the digest is "over the canonical serialization … of exactly these fields", and §5.2 records
`intent_sha256` per child in the sealed document. So `intent_sha256` is the SHA of the **eleven-field
canonical subset**, not of the raw intent file, and `wave_seal` covers the sealed document which records
`intent_sha256`. The chain therefore protects the eleven fields and nothing else.

In-head attack: after seal, swap `prompt_path: review-board/.prompts/p.md` →
`review-board/.prompts/p-malicious.md` in the on-disk intent. The eleven digested fields are unchanged →
`intent_sha256` recomputes identically → `wave_seal` recomputes identically → finalize (which "recomputes
the seal from the on-disk intents" by re-canonicalizing the same eleven fields) **passes**. The child then
reads a different prompt than the one the parent sealed, and no mechanism in §5.2 catches it. The seat's
verdict rests on a prompt the sealed wave did not bind.

**Fix (one of):** (a) make `intent_sha256` the SHA-256 of the **raw intent file bytes** (not the canonical
subset) so any byte change is detected, AND state this unambiguously; or (b) add at minimum `prompt_hash`
(and the other dispatch-identity fields) to the §3.1 digested set. (a) is strictly stronger and removes
the whole class. The spec's current wording ("canonical bytes") implies the subset, which is the hole.

### P1-4. A failed child still certifies `concurrent`: `exit_status` is neither required nor corroborated

§7's first rule: "A failed or missing child must prevent a completed-concurrent claim **without erasing
successful sibling evidence**." This is the load-bearing distinction between `partial` and `concurrent`.
§6.2 enumerates the five `concurrent` conjuncts; **none of them is "every child is present and
`exit_status == 0`."** §4.2's preflight table has no `exit_status` refusal either — it is a finalize-time
field, so by construction it is not a preflight refusal. `exit_status` per child is parent-authored (§5.4
ledger example: `exit_status: 0`) and **no receipt corroborates it**: receipts carry `capture_id`,
`role`, `family`, `started_at`, `ended_at` (verifier `:661`), never `exit_status`. The shipped verifier
never reads `exit_status` at all.

So a wave in which one child genuinely crashed (non-zero exit) but the parent records `exit_status: 0`
for it — or **omits** `exit_status` entirely — and whose windows genuinely overlap and are
receipt-backed, satisfies every §6.2 conjunct and certifies `concurrent`. §7's promise is mechanically
unenforced: absence of `exit_status` reads as success (the P1-C shape), and a falsified `0` is
undetectable because there is no second writer for it.

Counterexample (child 2 actually exited 137; parent recorded `0`; windows genuinely overlap):

```yaml
dispatch_waves:
  - dispatch_batch_id: "wave-p1-4-hidden-failure"
    declared_execution_state: concurrent
    expected_seats:
      - {role: verifier, family: codex}
      - {role: verifier, family: glm}
    parent:
      started_at: "2026-07-27T00:00:00Z"
      await_started_at: "2026-07-27T00:00:01Z"
      ended_at: "2026-07-27T00:00:30Z"
    children:
      - role: verifier
        family: codex
        capture_id: "c1"
        launch_seq: 0
        launched_at: "2026-07-27T00:00:00Z"
        started_at: "2026-07-27T00:00:05Z"
        ended_at: "2026-07-27T00:00:20Z"
        exit_status: 0
      - role: verifier
        family: glm
        capture_id: "c2"
        launch_seq: 1
        launched_at: "2026-07-27T00:00:00Z"
        started_at: "2026-07-27T00:00:06Z"     # genuinely overlapped
        ended_at: "2026-07-27T00:00:21Z"
        exit_status: 0                          # the child actually crashed (137); parent recorded 0
```
Conjuncts 1–5 all pass (real overlap, receipt-backed captures, launch-all-before-await). §7's "failed
child → partial, never concurrent" is a prose promise with no conjunct behind it. This is distinct from
P2-5 (erasure): the failed child is *recorded in the ledger* (not erased) and the wave still certifies,
because the field that denotes failure is neither required, nor checked, nor receipt-anchored.

This is also the brief's explicit candidate — "exit_status absent on a child — does the wave still
finalize as complete?" — and the answer is **yes**, which is why it is P1.

**Fix:** add to §6.2 a conjunct "every child is present and `exit_status == 0`"; state in §5.4/§7 that
`exit_status` is required per child and that a non-zero or absent value routes the wave to `partial`,
never `concurrent` (and sibling evidence is preserved per §7's rule); add a §9 fixture where one child
exits non-zero and the wave must refuse `concurrent` while preserving the successful sibling's artifacts.

---

## P2 — real but bounded

### P2-1. `retry_of` is unvalidated; the "binding" is cosmetic

§7: `one-seat-retry` "binds to the original wave via `retry_of: <original dispatch_batch_id>` and cannot
relabel the round." §7's own thesis is "All seven must remain distinguishable; none may be silently
coerced into another." But the spec specifies **no validation** of `retry_of`:

- **absent** — a `one-seat-retry` with no `retry_of` at all;
- **non-existent** — `retry_of: "made-up-batch-id"` naming no wave in any ledger;
- **self-referential** — `retry_of` equal to the retry's own `dispatch_batch_id`;
- **cross-deliverable** — `retry_of` naming a wave under a different `deliverable_id`;
- **transitive chain** — wave B retries wave A, wave C retries wave B (C's "original" is itself a retry,
  not "an originally concurrent wave" as §7 requires).

The shipped verifier (`:513-517`) does not read `retry_of` at all — it only checks that `expected_seats`
has cardinality one and that all children match it. Every case above exits 0 with "ONE-SEAT-RETRY" today,
and the spec adds no rule that says the verifier must check.

This does not produce a false `concurrent` claim directly (one-seat-retry "never for the round"), but it
undermines §7's distinguishability thesis: a single sequential re-dispatch with no original can wear the
`one-seat-retry` label, which is the coercion §7 says must not happen.

**Fix:** §7 should specify: `retry_of` required for `one-seat-retry`; it must name a wave that exists
in the ledger under the same `deliverable_id`; that wave's `declared_execution_state` must be `concurrent`
("originally concurrent"); it must not equal the retry's own batch id; and transitive chaining is forbidden
(no `retry_of` whose target is itself a `one-seat-retry`). Add a §9 fixture.

### P2-2. `await_started_at` is the un-conceded, un-anchored second operand of conjunct 1 (the sixth residual)

§13.3 concedes "`launched_at` is parent-authored" and states the check is "bounded by receipt evidence" via
`launched_at ≤ started_at`. That corroboration bounds `launched_at` **from above**. It says nothing about
`await_started_at`, which is the **other** operand of conjunct 1 and is also parent-authored. There is no
parent-side receipt (conceded in §13.2) and no receipt-side anchor for `await_started_at` at all.

Consequence: a parent that does `start child1 &; sleep 5; start child2 &; await_started_at := now; wait`
with child1 long-running (so the windows genuinely overlap) passes conjunct 1, because both `launched_at`
values are `< await_started_at`. The `sleep` delay between launches is invisible — `await_started_at` is a
single self-declared point, and nothing bounds it from above. A parent can interleave non-`wait` delays
(sleep, poll) between launches and still prove "all launched before await." §13.3 concedes one operand and
claims the property is "bounded by receipt evidence"; it is not bounded for the other operand.

This is the **sixth residual** §13 does not admit. §13.3 is an understatement.

**Fix:** add to §13 a residual stating that `await_started_at` is parent-authored and has no receipt-side
upper bound; and consider the cheap mechanical mitigation `await_started_at ≤ min(child.ended_at)`
(concurrent children are receipt-backed, so `ended_at` is receipt-corroborated) — if the parent began
waiting after a child had already ended, it interleaved a wait with a launch. This does not close the
sleep-gap (a child may still be in flight during the delay) but it narrows the window using evidence the
spec already collects.

### P2-3. `mutex_scope: ""` vs `null` diverge; `mutex_scope` is child-authored and unvalidated

§6.3: "Children with a different token, or `null`, never wait." §3.1 canonicalization: "explicit `null`
never emitted" — so `null` is omitted from canonical bytes, `""` is emitted. They diverge in the digest.
But the mutex logic in §6.3 does not say whether `""` is a token (serializes against other `""` children)
or null-equivalent (never waits). An implementer using `if mutex_scope:` (truthy) treats `""` as null; one
using `if mutex_scope is not None:` treats `""` as a token.

Sharp edge: §5.4 says "Child-authored concurrency labels are not trusted" and `declared_execution_state`
is parent-written. But §6.3 says "**A child may declare** `mutex_scope: <substrate-token>`" — the scope is
**child-authored**, and §6.3 places the lock acquisition inside the child. A child that should carry
`mutex_scope: glm-substrate` can silently drop the lock by declaring `mutex_scope: ""` (or `null`), and
under a truthiness check the parent never knows. The spec does not say the parent validates `mutex_scope`
against a known substrate registry.

This does not produce a *false* concurrent verdict (the children did overlap) but it defeats the
containment purpose of the mutex for the constrained substrate, and it is child-controlled.

**Fix:** pin the canonical interpretation (`""` ≡ `null` ≡ "no scope", say so); require the parent to
record `mutex_scope` in the sealed document (§5.2 does list it but does not say it is parent-validated
against the child's declaration); and state whether a child-declared scope diverging from the sealed
document's scope is a refusal.

### P2-4. TOCTOU swap-and-restore: `wave_seal` is a snapshot, not a watch; §13.1 overstates the cost

`wave_seal` is verified at preflight and recomputed at finalize. Between the child reading its intent (at
launch) and finalize, the intent file is on disk and writable by any process with filesystem access.
Attack: seal → preflight verify → [attacker swaps intent bytes] → child reads swapped prompt → [attacker
restores original intent bytes] → finalize recomputes seal from restored bytes → **match**. The child read
the swapped version; finalize sees the restored version; no detection.

§13.1 concedes "A coordinator that fabricates the ledger, the intents, and the receipts consistently still
passes" and prices forgery at "N per-seat intents inside N real detached worktrees at the right SHA, with
digests that re-verify, plus a `wave_seal` consistent with all of them, plus wrapper-written receipts."
That price is for **consistent fabrication**. The swap-and-restore attacker does **not** fabricate: they use
the real worktrees, the real intents, the real receipts — they only transiently modify one file between
launch and finalize. §13.1 overstates the cost. An understated residual is a form of false claim; this is
the **seventh residual** §13 does not admit.

(Bounded because it requires write access to a seat worktree during the launch window; the per-seat
isolation protocol mitigates but does not remove the window. P2, not P1, because the attack requires
adversarial filesystem access within a worktree the parent controls.)

### P2-5. `partial` → `concurrent` coercion by child erasure; the manifest's dispatch roster is an unused anchor

§7 rule: "A failed or missing child must prevent a completed-concurrent claim **without erasing successful
sibling evidence**." This rule is only enforceable if the failed child is **recorded as missing** in the
ledger. But the parent authors both `expected_seats` and `children` (§5.4). A parent that simply omits a
failed child from **both** `expected_seats` and `children` (and produces no receipt for it) declares
`concurrent` on the N−1 genuinely-overlapping survivors. The `partial` state is never reached because the
failed child is erased, not recorded-missing. The §7 rule is bypassed, not violated.

The manifest already declares the expected dispatch roster per phase (`model_assignments`:
D.5 → codex/verifier, glm/verifier). This is an **external anchor** for `expected_seats` that the verifier
could cross-check (ledger `expected_seats` ⊇ manifest `model_assignments[phase]`). Neither §4.2 nor §6.2
nor the shipped verifier (`:313-322` validates shape only) cross-checks `expected_seats` against the
manifest. §13.1 concedes the "consistent forger passes," but erasure is **cheaper than fabrication** — zero
cost (delete a record) vs. "N worktrees at the right SHA." §13.1 overstates the cost for the erasure path.

**Fix:** the verifier should cross-check the ledger's `expected_seats` against the manifest's
`model_assignments[phase]` (or the dispatch intent's declared seats) and refuse if the ledger declares
fewer seats than the manifest roster. This makes erasure a refusal rather than a free coercion.

---

## P3 — nit

### P3-1. `historical_receipt_gaps` governance smell (adequately machine-locked, not self-serving in fact)

The same author writes the F37 gate (§8.2) and files the five-manifest waiver (§8.3). I checked
`scripts/verify-historical-receipt-gaps.sh` because the prompt is right to be suspicious of an author who
both writes the gate and files the waiver. It is not self-granting in practice: the validator at `:78`
hard-requires `strict_p3_certified is not False → FAIL`, so a waiver **cannot** self-certify by construction;
it requires non-empty `owner`, `evidence_summary`, `disposition`, and `closure_reason`; it enforces unique
ids. The five §8.3 manifests genuinely carry neither `dispatch_batch_id` nor
`sequential_dispatch_caveat`, so the "unknown ordering" label is accurate. Disclosure is adequate. No
mechanical defect; noting only that there is no separation-of-duties rule between gate-author and
waiver-filer, which a future author could abuse if the validator's `strict_p3_certified: false` lock were
ever relaxed.

### P3-2. Preflight `git -C <seat>` calls are reads, not markers, but the spec should say so

§4.2's preflight includes `git -C <seat> rev-parse HEAD`, `--git-dir`, `--show-toplevel` (to derive
`seat_root_id`) and a detached-HEAD check. These are `git` subprocesses into seat worktrees that execute
**before** the all-or-nothing decision. They are read-only and do not execute the provider binary or a
`--version`/`--help` probe, so they are not "markers" in the §4.2 sense. But the spec should state
explicitly that preflight `git` calls are side-effect-free reads and that no preflight check may mutate the
seat worktree (a `git fetch`, `git worktree repair`, or hook-triggering call would be a side effect). Low
risk today; pins the invariant against a future implementer who reaches for a mutating `git` call.

---

## Residuals §13 does not admit

§13 lists five. The design rests on more self-declared state than it concedes:

- **(6) `await_started_at` is un-anchored** (P2-2). §13.3 concedes `launched_at`; the other operand of
  conjunct 1 has no receipt-side bound. The §13.3 corroboration claim is overstated for the `await_started_at`
  side.
- **(7) The seal is a snapshot, not a watch** (P2-4). A swap-and-restore between launch and finalize defeats
  the seal without full fabrication; §13.1's forgery cost is overstated for this path.
- **(8) Erasure is cheaper than fabrication** (P2-5). A `partial` wave coerces to `concurrent` by dropping
  the failed child from both `expected_seats` and `children`; the manifest roster could anchor this and is
  not used. §13.1's cost claim covers fabrication but not erasure.

§13.4's concession that B.1 cannot dogfood is **adequately disclosed** (route-readiness.yaml blocker
`b1-cannot-dogfood-the-command-it-reviews`, manifest `hrg-i246-b1-manual-isolated-seats` +
`ra-i246-b1-cannot-dogfood-parent-command`, §13.4 itself). The B.1 round running on the pre-#246 standard
while reviewing the #246 mechanism is a real recursive-trust limitation, but it is disclosed in five places
and closed by D.2/D.5 dogfood evidence — not a self-serving exemption.

---

## Verdict

Request changes
