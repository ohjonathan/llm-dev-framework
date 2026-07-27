---
phase: D.5
role: verifier
family: glm
deliverable_id: i246-parent-owned-dispatch-wave
status: completed
---

# D.5 terminal verification — glm/static-inspection

**Worktree HEAD (confirmed):** `9a4024163833bec2fb28db7fd88f3eb5d52ac49c`.
**D.5-wave-ledger reviewed_sha:** `e28981050db373f4752971a259569aaca1a9ad99` (the D.3+D.4 head;
the D.5-prep commit `9a40241` adds only seat prompts and the D.2 round declaration on top).
**`git diff --stat`:** empty. No file was modified.

---

## 1. Were my four B.1 P1s and my D.2 P1 actually fixed?

**Yes — all five are fixed in the committed tree, not merely described as fixed.**

- **glm-B1-P1-1** (`exit_status` required and `== 0`): the ledger schema
  (`manifest/dispatch-wave-ledger.schema.yaml:187-193`) requires `exit_status` as a non-optional
  integer on every `observed_child`. `verify-dispatch-wave.sh:913-916` refuses `concurrent` when any
  child's `exit_status` is absent or non-zero. The fixture (`examples/parent-owned-dispatch-wave-fixture.sh`,
  CASE "exit_status absent must not read as success") asserts this refuses with
  `wave-child-not-successful`. **Fixed.**

- **glm-B1-P1-2** (`intent_sha256` over raw bytes): the schema
  (`:88-94`) and the implementation (`scripts/dispatch-wave.sh` `sha256_file_raw`) hash raw file
  bytes, not a canonical field subset. `prompt_sha256` is additionally restored to the digest set.
  The fixture asserts a post-seal prompt swap is detected (`wave-prompt-digest-mismatch`).
  **Fixed.**

- **glm-B1-P1-3** (absence is never agreement): every new field — `await_started_at`,
  `launch_barrier`, `exit_status`, `mutex_scope` — fails closed on absence. The fixture asserts
  absent `await_started_at` (`wave-await-stamp-absent`) and a missing barrier record
  (`wave-launch-barrier-absent`) are both refused. **Fixed.**

- **glm-B1-A2-P1-1** (N>=2 floor for concurrent): `verify-dispatch-wave.sh` refuses single-child
  concurrent with `wave-concurrency-single-child`. The fixture asserts this. Empty waves are refused
  at seal (`plan.children[] is required`). **Fixed.**

- **glm-D2-P1-1** (the schema stated a deferred mitigation as present fact): the `wave_seal`
  description (`manifest/dispatch-wave-ledger.schema.yaml:283-300`) now reads:

  > "THE MITIGATION FOR THAT IS NOT IMPLEMENTED. The PLANNED fix — each child re-verifying its own
  > intent digest at read time and binding it into its receipt … requires editing
  > scripts/dispatch-family-review.sh and was deferred; see spec § R2-7 and
  > re_adjudication_queue[ra-i246-toctou-child-attests-seal-deferred]. Until then the
  > swap-and-restore residual is OPEN."

  It even records the history of the fix ("this description previously stated the mitigation in
  the present tense"). **Fixed — and truthfully so.** I re-read every field description in the
  schema; no other field states a deferred thing as done.

---

## 2. THE CENTRAL CLAIM — is the corrected characterisation honest and complete?

**The verifier and the ledger schema are honest. Two doctrine surfaces are not.**

The verifier (`scripts/verify-dispatch-wave.sh:883-896`) prints two separate statements:

```
verify-dispatch-wave: <label>: CONCURRENT — N seats overlap on [...] (RECEIPT-BOUND, proven)
verify-dispatch-wave: <label>: launch-all-before-await ATTESTED by the parent's barrier record
  (N/N children blocked at release, enforced=true) — PARENT-AUTHORED, not independently witnessed.
  The barrier makes an early-awaiting launcher DEADLOCK rather than pass, so a conforming launcher
  cannot produce this record by accident; a dishonest one still can by construction.
```

The internal comment (`:881`) even says: *"Saying 'proven' of it would be the same overclaim, one
layer up, that #246 exists to remove."* The fixture asserts both strings. **The verifier is
correct.**

**But two doctrine surfaces still say "proven"/"proves" of the launch discipline:**

### P1-2a — `framework.md:1530-1538` (F37)

> **Launch-all-before-await cannot be proven from parent timestamps at all.** … So the
> **property is enforced by CONTROL FLOW and proven by DEADLOCK**: each child blocks on a release
> barrier the parent opens only after the last fork, so an early-awaiting parent cannot terminate.
> The verifier requires the barrier to have been enforced with every child blocked at release;
> timestamps are corroborating only.

"The property" is launch-all-before-await (the bold heading's subject). The framework says this
property is "proven by DEADLOCK." It does **not** mention that the barrier record is
parent-authored, that the launch discipline is ATTESTED not witnessed, or that a dishonest ledger
can assert it falsely. A reader of F37 would conclude the launch discipline is proven — which is
exactly the overclaim codex-D2-P1-1 corrected and the verifier explicitly avoids.

### P1-2b — `playbook.md:1313-1315`

> Use `scripts/dispatch-wave.sh run …` instead — it validates every child intent before the first
> provider call, starts every eligible seat before awaiting any, and authors a hash-bound ledger
> **whose launch barrier is what actually proves the ordering**. Then reconcile with
> `scripts/verify-dispatch-wave.sh …`.

"Proves the ordering" = proves launch-all-before-await. Same omission: no attested-not-witnessed
caveat. The playbook presents the barrier as proof, full stop.

**These are P1s by the prompt's explicit criterion: "One surface still saying 'proven' of the
launch discipline is a P1."** I found two. The spec (R3-1), the D.3 record, the D.4 fix summary,
the verifier output, the fixture pass strings and the ledger schema `launch_barrier` description
all correctly separate overlap-proven from launch-discipline-attested; framework.md and playbook.md
do not agree.

---

## 3. THE LOAD-BEARING EVIDENCE — does the D.5 ledger reconcile?

**No. The reconciliation does not hold. The acceptance evidence for #246 is absent.**

### P1-1 — The D.5 wave is `partial`, and no D.5 receipts exist

`waves/D.5-wave-ledger.yaml` records:

```yaml
declared_execution_state: partial          # line 4
# ...
children:
- role: verifier
  family: codex
  exit_status: 3                           # line 58
  capture_id: i246-d5-codex-verifier       # line 34 (PLANNED, not wrapper-minted)
- role: verifier
  family: glm
  exit_status: 3                           # line 87
  capture_id: i246-d5-glm-verifier         # line 63 (PLANNED, not wrapper-minted)
```

Both children exited 3 within ~2 seconds of launch (codex: 22:01:24.811→22:01:26.835; glm:
22:01:24.905→22:01:27.052). The parent finalized as `partial` (parent.ended_at set,
`interrupted: false`). The terminal disposition note reads: "Recorded PARTIAL because at least one
child failed, deadlocked or is missing evidence."

### `lifecycle-receipts.yaml` contains ZERO D.5 receipts

The canonical inventory (229 lines) carries four receipts: two B.1 (codex peer, glm adversarial)
and two D.2 (codex adversarial, glm alignment). **There are no D.5 receipts.** The capture ids the
ledger declares — `i246-d5-codex-verifier`, `i246-d5-glm-verifier` — are the PLANNED ids from the
sealed document, not wrapper-minted ones. Every real receipt's `capture_id` has the form
`<dispatch_id>.r1.c<timestamp>.<pid>.<hash>` (e.g.
`i246-parent-owned-dispatch-wave-d2-codex-adversarial.r1.c20260727T213153Z.20127.44d8758f…`).
The planned ids match **nothing**.

### The verification command would not exit 0

Gate G-dogfood-1 (`manifests/i246-parent-owned-dispatch-wave.yaml:558-567`) declares:

```yaml
command: "bash scripts/verify-dispatch-wave.sh
  --ledger review-board/i246-parent-owned-dispatch-wave/D.5-wave-ledger.yaml
  --receipts review-board/i246-parent-owned-dispatch-wave/lifecycle-receipts.yaml"
expect: "exit-0"
```

Static inspection: the ledger is `partial` (not `concurrent`), so the verifier would report
PARTIAL and exit 3 — not 0. Even if the state were `concurrent`, the capture ids would not
reconcile because no D.5 receipts exist. `D.5-dispatch-result.yaml` does not exist either.

### `children_blocked_before_release`

`launch_barrier.children_blocked_before_release: 2` (line 24) equals the child count (2). This is
the barrier record — but it is parent-authored (attested, not witnessed), as codex-D2-P1-1
established and R3-1 accepted. The barrier count is consistent with a conforming launch; it is not
independent evidence that the launch discipline held.

### The tree's own words

`waves/D.5-wave-plan.yaml:1-5`:
> "This is where a CLEAN reconciliation must be demonstrated: D.2's ledger did not reconcile … If
> this ledger does not reconcile one-to-one against the canonical inventory, #246's load-bearing
> acceptance evidence is absent and D.6 must say so."

The reconciliation does not hold. **The load-bearing acceptance evidence for #246 is absent.** The
prompt says: "If the reconciliation does not hold, #246's acceptance evidence is absent and a Concur
verdict would be wrong."

The D.5-dispatch-intent rationale (line 17-18) says "with the finalized ledger reconciled against
the canonical receipt inventory" — present tense. The D.5-wave-ledger contradicts this: the wave is
`partial` and the ledger does not reconcile. The gap between the dispatch-intent's description and
the actual wave state is the finding.

---

## 4. The declared scope expansion

**Adequate and not minimising.** The expansion to
`examples/lifecycle-receipt-fixtures/**` and `examples/v1_8-fallback-fixtures/**` is:

- Declared in the manifest (`:130-134`, with a full comment block at `:307-338`).
- Explained in `D.3-provider-limited-record.yaml:231-251` and `D.4-fix-summary.md:195-210`.
- Named in the D.5 prompt as something the terminal round must judge.

The reason is legitimate: the Phase 0 blast-radius measurement scanned `manifests/` and `manifest/`
but never `examples/`, so 29 fixture inventories at 1.8.0/1.11.0/2.0.0/2.1.0 that the exact-version
condition had exempted began failing correctly. Attesting synthetic fixture evidence is not
fabricating a real wave's ordering — each fixture comment block says so explicitly:

> "Attesting a SYNTHETIC fixture is not fabricating a real wave's ordering — it makes the fixture
> represent a conformant deliverable, which is what it is for."

`receipts-parallel-batch-missing.yaml` is confirmed still unattested: the file exists (8685 bytes)
and contains **no** `dispatch_batch_id` field. Five other fixture files carry a comment naming it
as deliberately unattested. **The refusal fixture is intact.** No laundering of the gate's blast
radius.

---

## 5. Field 11 behind a flag

**Acceptable as disclosed.** `scripts/check-meta-orchestrator-handoff.sh` gates the concurrent-wave
contract behind `--require-concurrent-wave-contract`. The manifest comment (`:330-338`) and D.4
(`:205-210`) disclose this as "a real partial weakening of #246's acceptance criterion" — the
canonical checker rejects "dispatch all three" only when the flag is passed.

The flag IS passed on the canonical path: `verify-all.sh` passes it for the #246 corpus, and gate
`G-handoff-1` passes it. The `bad-dispatch-all-three-only.md` fixture exercises the refusal (exit 1
on field 11) and `good-full-checklist.md` exercises the pass. The negation-aware regex (line 4616-4628)
catches the "does not say to start every seat" inversion that AF-1 found.

The weakening is real but scoped: outside the expanded allowlist, three fixtures build synthetic
handoffs and assert exit 0 without field 11. Making field 11 unconditional would fail them. The
declaration names this and asks D.5 to judge. **Acceptable** — the criterion holds on the canonical
path and the weakening is disclosed rather than hidden. If a future slice widens the allowlist to
cover those three fixtures, field 11 should become unconditional.

---

## 6. Posture

**An adopter reading only the tree cannot conclude strict-P3, conflate overlap-proven with
launch-discipline-proven, or mistake the advisory board for strict-P3 — EXCEPT via the two
doctrine surfaces in P1-2.**

What the tree states clearly everywhere:
- strict-P3 NOT certified; `strict_p3_certified: false` in D.3, the manifest, and every receipt. ✓
- Two of three families (codex, glm); gemini version-gated. ✓
- Certification HELD; #246 REMAINS OPEN. ✓
- Two blocking residuals: `ra-i246-barrier-second-writer`, `ra-i246-toctou-child-attests-seal-deferred`. ✓
- Parent-owned ledger ≠ legacy ledger (the verifier explicitly distinguishes the tiers). ✓

Adopter confusion risk: framework.md F37 and playbook.md (P1-2) say "proven"/"proves" of the launch
discipline. An adopter reading only those two surfaces would not learn that the barrier is
attested, not witnessed — and could conflate overlap-proven with launch-discipline-proven. The
verifier's own output corrects this, but a reader who consults the doctrine rather than the
verifier's runtime strings would be misled.

---

## 7. Anything the author still has not admitted

**The residuals list (R2-6, R3-1) appears complete at this head.** I checked:

- R2-6 lists residuals (6) `await_started_at` parent-authored, (7) the seal is a snapshot not a
  watch, (8) erasure cheaper than fabrication. ✓
- R3-1 discloses the barrier-attested residual and queues `ra-i246-barrier-second-writer`. ✓
- R3-4 maps the three wrapper items individually (batch id DONE, sealed intent DONE, wave_seal
  NOT DONE). ✓
- `ra-i246-toctou-child-attests-seal-deferred` is queued. ✓
- `ra-i246-b1-cannot-dogfood-parent-command` is queued. ✓

**One item the tree does not yet admit explicitly:** the D.5 wave itself is `partial` with both
children failing (exit 3), and the reconciliation it was supposed to demonstrate does not hold.
The D.5-wave-plan and the D.3/D.4 records set up the expectation ("D.5 is where a clean
reconciliation must be shown"), and the D.5-wave-ledger honestly records `partial` — but no surface
yet states "the D.5 wave did not reconcile; the acceptance evidence is absent; D.6 must say so."
That admission belongs in D.6, not here, so it is not an undisclosed residual at this head — but
the gap between the dispatch-intent's "finalized ledger reconciled" and the ledger's actual
`partial` state is a live finding.

---

## Other verification (lower severity, noted for completeness)

- **codex-D2-P2-1** (wave_deadline enforced): `dispatch-wave.sh` enforces it with a monotonic wait
  loop that `TERM`s the child's process group. ✓
- **codex-D2-P2-2** (failure outranks retry/sequential): `verify-dispatch-wave.sh` handles this. ✓
- **codex-D2-P2-3** (full-receipt-content pin hashing): `verify-lifecycle.sh:1720` uses
  `_F37_LEGACY_UNATTESTED_PINS` with `_f37_receipt_content_hash`. ✓
- **glm-D2-P2-2** (file modes): all three scripts confirmed `100755` in the committed tree. ✓
- **glm-D2-P3-7** (unused allowlist entry): removed; the manifest comment explains why. ✓
- **glm-D2-P3-8** (SKIP vs PASS): the fixture exits 2 on missing dependency. ✓
- **Scope / `adopter_root.py`**: untouched (in `forbidden_paths`); gate G-scope-1's `git diff`
  command confirms no forbidden path was touched. ✓
- **PR #259 fixture coverage**: `examples/dispatch-wave-fixture.sh` is unchanged in this delta. ✓

---

## Summary of P1s

| # | Finding | Surface |
|---|---|---|
| P1-1 | The D.5 wave is `partial` (both children exit 3); no D.5 receipts exist; the declared capture ids match nothing; the reconciliation does not hold; gate G-dogfood-1 would not exit 0. The load-bearing acceptance evidence for #246 is absent. | `waves/D.5-wave-ledger.yaml`, `lifecycle-receipts.yaml` |
| P1-2a | framework.md F37 says "the property is … proven by DEADLOCK" of the launch discipline without the attested-not-witnessed caveat. | `framework.md:1534-1535` |
| P1-2b | playbook.md says "whose launch barrier is what actually proves the ordering" without the attested caveat. | `playbook.md:1315` |

The tree is honest about the D.5 wave being partial (the ledger records it truthfully, and the
D.3/D.4 records honestly say "if D.5 does not reconcile, the evidence is absent"). But the acceptance
evidence *is* absent, and two doctrine surfaces still say "proven" of the launch discipline.

## Verdict

Request changes
