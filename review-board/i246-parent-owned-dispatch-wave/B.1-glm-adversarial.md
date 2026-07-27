---
phase: B.1
role: adversarial
family: glm
deliverable_id: i246-parent-owned-dispatch-wave
status: completed
---
# B.1 adversarial review — `i246-parent-owned-dispatch-wave` (design, pre-implementation)

Reviewed SHA `081e2b3a24b93b79ff5eb68845679afbf39edb72` (immutable) at base
`e6f914bb80c3666e9f0211f7498766068fd3ea50`. Evidence cap `static-inspection`: read
and reasoned only; no file modified, no fixture executed (the sandbox forbids the
`mktemp`-based `examples/dispatch-wave-fixture.sh`), no `verify-all.sh` run. All
counterexamples below are constructed in-head against the committed spec and the
shipped `scripts/verify-dispatch-wave.sh`.

My remit is to break the *design* so Phase C does not build a defect. The
verifier has been broken three times by the same shape — a check that *looks* like
it binds evidence but accepts a degenerate input as agreement. I found that shape
again, three ways, in this spec.

---

## P1-1 — `exit_status` is absent from the §6.2 concurrency proof, so a wave with a crashed child certifies `concurrent`

This is the direct descendant of P1-C ("absence treated as agreement"). P1-C made a
receipt that *omitted* a field read as agreement. Here the spec makes a *child* that
omits a clean exit read as success.

§6.2 lists five conjuncts required for `concurrent`. None of them reference
`exit_status`. §7 defines `partial` as "a child failed or is missing" and states
as a rule: "A failed or missing child must prevent a completed-concurrent claim
without erasing successful sibling evidence (requirement 8)." That rule is
declared in §7 but **not mechanized in §6.2.** The receipt reconciliation that
P1-C hardened checks `role`, `family`, `started_at`, `ended_at` — it does **not**
check `exit_status`, and the shipped receipts (`dispatch-wave-fixtures/
concurrent-proven-receipts.yaml`) carry no `exit_status` field at all. So nothing
in the adjudication path ever reads a child's exit.

Construct the wave (exact ledger fragment):

```yaml
dispatch_waves:
  - dispatch_batch_id: "wave-i246-D.5-r1-20260727T000000Z-def"
    declared_execution_state: concurrent
    expected_seats:
      - {role: verifier, family: codex}
      - {role: verifier, family: glm}
    parent:
      started_at: "2026-07-27T00:00:00Z"
      await_started_at: "2026-07-27T00:00:05Z"   # NEW §5.4 field
      ended_at: "2026-07-27T00:01:00Z"
      interrupted: false
    children:
      - role: verifier
        family: codex
        capture_id: "cap-codex"
        launch_seq: 0
        launched_at: "2026-07-27T00:00:01Z"
        started_at: "2026-07-27T00:00:02Z"
        ended_at:   "2026-07-27T00:00:40Z"
        exit_status: 0
        mutex_scope: null
      - role: verifier
        family: glm
        capture_id: "cap-glm"
        launch_seq: 1
        launched_at: "2026-07-27T00:00:02Z"
        started_at: "2026-07-27T00:00:04Z"
        ended_at:   "2026-07-27T00:00:30Z"
        exit_status: 137          # SIGKILL'd after the wrapper wrote its receipt
        mutex_scope: null
```

Receipts (present, non-empty, four-field-complete per P1-C, exit_status untouched):

```yaml
receipts:
  - {dispatch_batch_id: "wave-i246-D.5-r1-20260727T000000Z-def", capture_id: "cap-codex", role: verifier, family: codex, started_at: "2026-07-27T00:00:02Z", ended_at: "2026-07-27T00:00:40Z"}
  - {dispatch_batch_id: "wave-i246-D.5-r1-20260727T000000Z-def", capture_id: "cap-glm",   role: verifier, family: glm,   started_at: "2026-07-27T00:00:04Z", ended_at: "2026-07-27T00:00:30Z"}
```

Walk the §6.2 conjuncts: (1) `max(launched_at)=00:00:02 < await_started_at=00:00:05` ✓;
(2) `launch_seq={0,1}` complete 0..1 permutation ✓; (3) both `launched_at` inside
`[00:00:00, 00:00:05]` ✓; (4) `launched_at ≤ started_at` for both ✓; (5) overlap on
`[00:00:04, 00:00:30]`, positive-duration, non-identical, receipt-bound, one-to-one,
four-field agreement ✓. The glm seat is **dead** (`exit_status: 137`) and is still
counted as a certifying seat in a `concurrent` verdict. §7 says this must be
`partial`. §6.2 has no gate that makes it so. The implementation will pick one, and
§6.2 is the one written as the proof.

This is not theoretical: a seat that crashes after its wrapper has stamped
`started_at`/`ended_at` (e.g. a post-response assertion failure, an OOM kill, a
provider-side truncation the wrapper records then exits non-zero on) produces
exactly this shape. Requirement 8 is stated but unenforced. **Fix:** add a sixth
conjunct — "every child's `exit_status` is present and `0`" — and require
`exit_status` in the receipt field set so the gate is receipt-backed, not
ledger-only. Without it, a degenerate input (a dead seat) certifies.

---

## P1-2 — `wave_seal` binds only the §3.1 digested fields, not "every intent's bytes"; a substituted intent with matching digested fields is undetected

§5.2 claims: "Between seal and finalize, the child set and every intent's bytes
are fixed … mutation, substitution, deletion, and symlink replacement of a child
intent after preflight are all detected by one mechanism." §9 fixture 4a–4d
asserts the same coverage.

The mechanism does not do what the prose claims. `wave_seal` is SHA-256 over the
*sealed document*. The sealed document records `intent_sha256` per child (§5.2).
`intent_sha256` is computed "over a canonical serialization … of exactly these
fields" — the §3.1 table of eleven: `reviewed_sha, deliverable_id, phase, round,
role, family, evidence_cap, artifact_path, result_path, seat_root_id,
generated_at`. The actual dispatch-intent file as it exists in this repo carries
more (see `examples/dispatch-wave-fixture.sh:236–248` `make_repo`:
`expected_provider, expected_cli, expected_model, expected_artifact, prompt_path,
dispatch_method, status`, plus `manifest_version`, `authoring_session_family`,
`meta_orchestrator_family`). None of those are in the §3.1 digest set.

So: substitute the on-disk intent file after preflight with one whose eleven
digested fields are byte-identical but whose `expected_model` is
`"gpt-3.5-turbo"` (not the sealed `"gpt-4o"`), or whose `prompt_path` points at a
different prompt. At finalize, `intent_sha256` recomputes over the eleven fields →
identical. `wave_seal` recomputes over a sealed document whose `intent_sha256` is
unchanged → identical. **No mismatch. No refusal.** The child reviewed a different
prompt/model than the one that was validated, and the anti-drift anchor vouches
for it.

This is the P1-C shape one layer up: a binding that *looks* like it fixes the
intent but accepts a degenerate (field-substituted) input as agreement. `expected_model`
and `prompt_path` are identity-affecting — §3.1 itself argues `evidence_cap`
belongs in the digest because it "changes what the verdict may rest on"; by the
same logic the model and prompt the seat actually ran on are at least as
load-bearing. The §9 fixture set has no case that mutates a non-digested field, so
the coverage claim is not just overstated but unfalsified.

**Fix (one of):** (a) make `intent_sha256` the digest of the *entire intent file
bytes*, not a canonicalized eleven-field subset — then any byte change is caught;
or (b) if the eleven-field subset is intentional, restate §5.2/§9 as "mutation of
any *digested* field is detected" and add a §9 case mutating `expected_model` to
make the boundary explicit. As written the spec is false, and Phase C will build a
fixture that passes by only mutating digested fields while the prose claims more.

Note the narrower but real TOCTOU consequence: the seal is verified at *finalize*
(post-run), not at *launch*. A post-preflight mutation is therefore detected only
after the child has already run on the mutated intent — for digested fields the
wave is (correctly) refused at finalize; for non-digested fields it is not refused
at all. "Detected by one mechanism" is, at best, "detected after the budget was
spent, and only for eleven fields."

---

## P1-3 — The new §6.2 fields have no specified fail-closed behavior for absence

The three fields this deliverable exists to add — `launched_at`, `await_started_at`,
`launch_seq` — are the load-bearing inputs to property 5. The spec never states
what happens when one is missing. After P1-C, "absence treated as agreement" is a
named defect class in this repo; the design must say "missing ⇒ refuse" for every
field it relies on, and it does not.

- `parent.await_started_at` absent entirely. §6.2 conjunct 1 is
  `max(child.launched_at) < parent.await_started_at`. If `await_started_at` is
  `null`/omitted, a natural-language reader of §6.2 cannot tell whether the check
  fails closed (refuse) or is skipped. The shipped verifier's pattern for the
  *old* parent fields is `to_dt(...) is None ⇒ escalate(1)` (`verify-dispatch-wave.sh:385`),
  but that pattern is for `started_at`/`ended_at`, not the new `await_started_at`.
  An implementer following §6.2 as a checklist, with the receipt side carrying no
  `await_started_at` at all (receipts have `started_at`/`ended_at` only), can
  trivially ship a skip-on-absent path. A wave with `await_started_at: null` then
  passes conjunct 1 vacuously — exactly P1-C.
- `launch_seq` absent on every child. Conjunct 2 is "a complete `0..N-1`
  permutation with no gaps or duplicates." Over an empty set of *present* values
  (all children `launch_seq: null`), a skip-null implementation reads "no gaps, no
  duplicates" as vacuously satisfied. The spec does not say `launch_seq` is
  required, nor that absence is a refusal. The existing verifier's own
  duplicate-capture laundering history is the precedent for why "skip the absent"
  is the wrong default.

This dissolves to P3 *only if* Phase C independently re-derives "missing ⇒ refuse"
from §2's invariants. The spec should not rely on that; it should state it. The
class of bug this round is hired for is the one where the prose describes a forbiddance
but does not forbid it mechanically.

---

## P2-1 — `await_started_at` is parent-authored on both sides, with zero receipt corroboration; this is the sixth residual §13 does not admit

§13 residual 3 concedes "`launched_at` is parent-authored," and spends its honesty
budget on the `launched_at ≤ started_at` corroboration. It says nothing about
`await_started_at`. But `await_started_at` is the **right-hand side of conjunct 1**
— the entire headline property of this deliverable ("launch-all-before-await") — and
it is parent-authored, parent-stamped, and present in no receipt. `launched_at` at
least has a receipt-derived upper bound (`started_at`); `await_started_at` has none.
A parent that started children strictly sequentially (`start A; wait A; start B;
wait B`) stamps `launched_at` for both before a single `await_started_at`, and
nothing in the evidence contradicts it. This is strictly weaker than the overlap
proof, which is receipt-bound.

This is either a sixth residual or an understatement of residual 3. Either way it
belongs in §13, named, because property 5 is the new property and its weakest link
is the one the spec is quietest about. Relatedly, residual 1's framing of the forgery
cost — "N per-seat intents inside N real detached worktrees at the right SHA" —
overstates the hurdle: the parent *is* the worktree owner and creates those
worktrees as normal operation, so producing them is not a marginal cost to a forger
who is the parent. For a parent/maintainer forger, the cost collapses to "edit one
ledger plus N receipts consistently," which is residual 1's actual floor, not the
"raised cost" the prose implies.

---

## P2-2 — `retry_of` is unvalidated; dangling, self-referential, and chained retries are unspecified

§7: "`one-seat-retry` binds to the original wave via `retry_of: <original
dispatch_batch_id>` and cannot relabel the round." The spec does not say the
verifier must (a) refuse when `retry_of` names a `dispatch_batch_id` absent from
the ledger, (b) refuse when it names itself (`retry_of` == the wave's own
`dispatch_batch_id`), (c) refuse when it names another retry (chained retries),
or (d) refuse when it names a wave in a different `deliverable_id`. Each is a
one-line edit to a retry ledger entry, and none is forbidden by §7's prose — it is
*described* as bound, not *enforced* as bound. Bounded harm (one-seat-retry can
never certify `concurrent`), so P2, but the state-machine "cannot relabel the
round" claim rests on a binding that is asserted, not checked.

---

## P2-3 — The 15th preflight refusal: a child omitting a required sealed-doc field, and a malformed/empty `mutex_scope`

§4.2 lists fourteen refusals. They check *duplicates* among present values
(`wave-duplicate-seat`, `wave-duplicate-capture`) and *disagreement* among present
values (`wave-target-disagreement`), but never **presence** of the per-child
required fields. A sealed child with `intent_sha256: null` (or `capture_id` null,
or `seat_root_id` null) passes every listed check: it is not a duplicate of
anything, its (absent) digest cannot "mismatch" because re-digestion has nothing
to compare, and `wave-intent-digest-mismatch` presupposes a recorded SHA to
re-digest against. The absence is silent. This is the absence-as-agreement hole
at the preflight layer — the same class as P1-C, one stage earlier. The needed
15th: `wave-child-field-absent` (each child must carry all of the §5.2 sealed-doc
fields, non-empty, before preflight can pass).

Also missing: `mutex_scope` well-formedness. §6.3 says `null` means "never wait"
but is silent on the empty string. `mutex_scope: ""` vs `mutex_scope: null` — do
two children with `""` serialize against each other or not? The spec doesn't say,
and no preflight check normalizes or refuses it. Under a "present ⇒ shared token"
reading, two `""` children serialize (one waits), which can mask a serialized
launch; under a "empty ⇒ null" reading they don't. The verifier should not get to
pick.

---

## P3-1 — `wave_seal` TOCTOU: detection is post-run, not preventive

Covered under P1-2's TOCTOU note. Even for *digested* fields, the seal is recomputed
at finalize (§5.3 step 4), which is after every child has already executed. A
post-preflight mutation therefore runs the child on the wrong intent and refuses
the wave only after the provider budget is spent. For the concurrency *label* this
is safe (the wave is refused, not certified). For the "preflight is all-or-nothing
before the first marker" framing it is not: the all-or-nothing decision is
technically made at finalize, not preflight. The preflight all-or-nothing claim
holds for *launch* (no child launches if preflight refuses); it does not hold for
*detection of post-preflight tampering*.

---

## P3-2 — On the board's self-service and the B.1 dogfood gap

The deliverable ships the machinery that will govern later certification waves,
and its own B.1 round cannot use that machinery. This is disclosed in three places
(§13 residual 4; the manifest's `hrg-i246-b1-manual-isolated-seats`; route-readiness
blocker `b1-cannot-dogfood-the-command-it-reviews`), and the schema forces
`strict_p3_certified: false` so the gap cannot self-certify. The *labeling* is
honest. The soft spot is that `disposition: accepted-non-blocking-debt` is a
self-granted non-blocking status, filed by the author who also writes the gate, and
its `closure_reason` defers closure to D.2/D.5 rounds the same author orchestrates
and which are `PENDING` at review time. That is a real but bounded conflict of
interest; it does not undermine the design under review, but the closure should be
treated as aspirational until D.2/D.5 actually dogfood and reconcile. I do not
treat `historical_receipt_gaps` as a hidden exemption — it is the labeled-unattested
disposition §8.3 requires, and the schema prevents it from becoming a
certification. Inadequately disclosed? No. Adequately *closed*? Not yet.

---

## Summary of findings

| # | Sev | Finding |
|---|---|---|
| P1-1 | P1 | `exit_status` absent from §6.2; a crashed child with an overlapping, receipt-complete window certifies `concurrent` against §7's own `partial` rule |
| P1-2 | P1 | `wave_seal` binds 11 digested fields, not "every intent's bytes"; substitution with matching digested fields (e.g. `expected_model`) is undetected; §5.2/§9 coverage claim is false as written |
| P1-3 | P1 | `await_started_at` / `launched_at` / `launch_seq` absence has no specified fail-closed behavior — the P1-C "absence as agreement" shape, restated for the new fields |
| P2-1 | P2 | `await_started_at` is parent-authored with zero receipt corroboration — the sixth residual §13 omits; residual 1's "raised cost" is overstated for a parent/maintainer forger |
| P2-2 | P2 | `retry_of` validation unspecified (dangling/self/chained/cross-deliverable) |
| P2-3 | P2 | 15th preflight refusal missing: per-child required-field presence and `mutex_scope` well-formedness (empty-string vs `null`) |
| P3-1 | P3 | `wave_seal` detection is post-run (finalize), not preventive (launch) |
| P3-2 | P3 | B.1 dogfood gap is honestly labeled but its closure is deferred to PENDING rounds the same author orchestrates |

The design is largely sound and the inheritance from #259's receipt-bound adjudicator
is correct in spirit. But the three P1s are each the named defect class this round
exists to catch: a gate that looks like it binds but accepts a degenerate input
(dead seat, field-substituted intent, absent timestamp/seq) as agreement. Phase C
should not build to this spec until §6.2 enforces exit_status, §5.2's coverage claim
matches its mechanism (or the mechanism digests whole-file bytes), and every new
§6.2 field states "missing ⇒ refuse."

## Verdict

Request changes
