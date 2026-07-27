---
phase: D.2
role: alignment
family: glm
deliverable_id: i246-parent-owned-dispatch-wave
status: completed
---

# D.2 alignment — `i246-parent-owned-dispatch-wave` (glm, static-inspection)

**Verdict up front: Request changes.** All four of my B.1 P1s are genuinely fixed
(mechanically, each with a falsification fixture). The adjudicated split is fairly
represented. The record is *almost* honest about what is and isn't proven — but one
localized spot contradicts the rest of the tree: the ledger schema's `wave_seal`
description states the deferred child-attests-the-seal mitigation as a present-tense
fact, directly contradicting spec R2-7 and the wrapper (zero `wave_seal` code). That is
a P1 misleading claim and the lone blocker. Two P2s and three P3s follow.

Base `e6f914bb`, target `8415f820`. Static inspection only; no fixture run, tree
unmodified.

---

## 1. Were my four B.1 P1s actually fixed?

**glm-P1-1 (`exit_status` required and `== 0`) — FIXED.** The schema requires
`exit_status` in `observed_child` (`dispatch-wave-ledger.schema.yaml` `required:` list
includes `exit_status`). The verifier refuses both absence and non-zero:

```python
# verify-dispatch-wave.sh, concurrent + PARENT_TIER block
ex = c.get("exit_status")
if not isinstance(ex, int):
    bad_exit.append((k, "absent"))
elif ex != 0:
    bad_exit.append((k, ex))
if bad_exit:
    escalate(3)   # wave-child-not-successful
```

Fixture case at `parent-owned-dispatch-wave-fixture.sh` (Part D) pops `exit_status`
from a concurrent ledger and asserts exit 3 / `wave-child-not-successful`. A crashed
child can no longer certify `concurrent`.

**glm-P1-2 (`wave_seal` over RAW intent bytes; `prompt_sha256` restored) — FIXED.**

```python
# dispatch-wave.sh, PY_COMMON
def sha256_file_raw(path):
    """SHA-256 of RAW FILE BYTES. ... Hashing raw bytes removes that entire class
    rather than patching one field back in."""
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()
```

`intent_sha256 = sha256_file_raw(ip_abs)` at seal; re-digested at preflight and again at
finalize (anti-drift). `prompt_sha256` is restored: defined in the schema, set at seal
when `prompt_path` is present, re-checked at preflight. Fixture case 4e swaps
`board/p.md` post-seal and asserts `wave-prompt-digest-mismatch`. The whole class of
post-seal field swaps (prompt_path, expected_model, etc.) is closed because the digest
is over the file, not a subset of its fields.

**glm-P1-3 (every new field fails closed on absence) — FIXED, field by field.** Inside
the `concurrent` + `PARENT_TIER` block of `verify-dispatch-wave.sh`, each field is
checked and refuses on absence/blank/malformed:

| Field | Refusal on absence | Diagnostic tag |
|---|---|---|
| `await_started_at` | `to_dt(...) is None` → escalate(3) | `wave-await-stamp-absent` |
| `launch_barrier` (record) | `not isinstance(lb, dict)` → escalate(3) | `wave-launch-barrier-absent` |
| `children_blocked_before_release` | `not isinstance(blocked, int)` | `wave-launch-barrier-uncounted` |
| `exit_status` | `not isinstance(ex, int)` | `wave-child-not-successful` (absent) |
| `mutex_scope` | `"mutex_scope" not in c` | `wave-mutex-scope-absent` |
| `launch_seq` | `not isinstance(sq, int)` | `wave-launch-seq-absent` |
| `launched_at` | `to_dt(...) is None` | `wave-launch-stamp-absent` |

All seven fail closed. `launch_barrier` is optional in the schema's `wave.required`
(which can't easily express "required iff concurrent AND parent-tier"), but the
*verifier* is the gate and it fails closed — which is the correct division. The fixture
exercises await-absent, barrier-absent, and launch_seq-duplicate directly. The
absence-as-agreement defect did not recur a third time.

**glm attempt-2 P1-1 (`N >= 2` floor, named diagnostic) — FIXED.** Seal refuses an
empty `children[]` (`plan.children[] is required and must be non-empty`). The verifier
checks the floor first inside `concurrent`, with its own diagnostic rather than a
"frozen clock" artifact:

```python
if len(child_windows) < 2:
    escalate(3)
    problem(f"... wave-concurrency-single-child — a concurrent wave requires at least 2 "
            f"children in flight together (got {len(child_windows)}... neither is a "
            f"frozen clock, so this is refused on its own terms...")
```

Fixture Part D crafts a 1-child ledger and asserts `wave-concurrency-single-child`.

**All four P1s are fixed in code, not just in prose.** The codex seat may find deeper
attack-surface issues this round, but none of my four B.1 P1s remains open.

---

## 2. The adjudicated split — was it resolved honestly?

**Yes, as far as my finding is concerned.** R2-5 states my P3 framing ("adequately
machine-locked, not self-serving in fact") and codex's P1 framing accurately, and
resolves by observing we answered different questions: I verified the *existing*
`verify-historical-receipt-gaps.sh` shape; codex evaluated the *proposed* F37
suppression mechanism. The disputed artifact was the proposed mechanism, so codex's
framing governs. That is a fair reading — I does not misrepresent what I said, and the
resolution preserves my disclosure concern: `historical_receipt_gaps` retains ZERO gate
effect (pure disclosure).

The resulting pin table (`verify-lifecycle.sh`):

```python
_F37_LEGACY_UNATTESTED_PINS = {
    ("i205-sboxfs", "D.2"): "2b35adb...",
    ("eh-2-route-attestation-pins-reratification", "D.5"): "bd1e7d2...",
    ("eh14-advslot", "B.1"): "c1856ae...",
    ("eh14-advslot", "D.2"): "ecb4817...",
    ("eh14-advslot", "D.5"): "cbb3d61...",
    ("v2-wave1-c2", "D.2"): "598aaa5...",
    ("v2-wave3-c3", "D.2"): "61be95b...",
}
```

is non-self-asserted (a manifest cannot add itself), content-hash-bound (re-dispatch
invalidates the pin via `f37-legacy-pin-stale`), fail-closed, and never certifying. It
meets codex's requirement.

**Did siding with codex introduce a NEW problem?** A real but bounded one — **P2.**
Seven content hashes live as a Python dict *inside* a verifier script ("data in code"),
extensible only by reviewable code change. That is exactly what codex asked for (audit
trail), but it has a maintenance cost the field-based approach didn't: if a pinned
legacy phase is legitimately re-dispatched *without* the parent command (a hand-assembled
ledger), `_f37_legacy_pin_matches` appends `f37-legacy-pin-stale` AND returns False,
which then *also* trips the plain F37 failure — two problems for one event. The escape
hatch is "re-dispatch through `scripts/dispatch-wave.sh`," which is the desired nudge,
so the rot risk is bounded to legacy phases that predate the feature. Not a defect in
the headline property; a maintenance coupling worth noting.

---

## 3. Honesty of the record

### 3a. P1 — the schema description claims the deferred TOCTOU mitigation is implemented

This is the headline finding. `manifest/dispatch-wave-ledger.schema.yaml`, `wave_seal`
description:

```yaml
wave_seal:
  description: >-
    SHA-256 over the canonical serialization of the sealed document. ... Honest limit
    (B.1 glm-P3-1): this is a snapshot, not a watch — a swap-and-restore between launch
    and finalize is not caught by the seal alone, which is why each child re-verifies its
    own intent digest at read time and binds it into its receipt.
```

"each child re-verifies ... and binds" — present tense, active voice, no hedge. It
presents the child-attests-the-seal mitigation as the *existing* reason the snapshot
limit is acceptable. But:

- spec R2-7: "The **child-attests-the-seal** mitigation ... — each child re-verifying
  its own intent digest at read time and binding it into its receipt — **is not
  implemented.**"
- spec R2-6 item 2: "**The planned mitigation is NOT implemented** — see R2-7."
- manifest `re_adjudication_queue[ra-i246-toctou-child-attests-seal-deferred]`:
  "is NOT IMPLEMENTED ... The residual is OPEN."
- `scripts/dispatch-family-review.sh`: `grep -c wave_seal` returns **0**. The wrapper
  records no seal and re-verifies nothing.

The tree is honest *three times over* (R2-7, R2-6, the manifest queue) and dishonest
*once* (the schema description). A reader consulting the schema field definition to
understand what `wave_seal` guarantees would conclude the TOCTOU residual is mitigated,
when it is openly deferred. This is exactly the "misleading claim in the tree" the
constraint defines as P1. **Fix:** reword to "...which is why the *planned* (not yet
implemented, see spec R2-7) mitigation is for each child to re-verify its own intent
digest at read time and bind it into its receipt; until then the swap-and-restore
residual is OPEN." This is also the **fourth docs-truth defect** (see §5).

### 3b. Spec R2-7 / R2-8 self-found defects

R2-7's "NOT implemented / TOCTOU open" is accurate *as a statement* (modulo the schema
contradiction above). R2-8's self-found list: I verified each.

- **AF-1 (child-side `launched_at` stamp):** parent now stamps pre-fork
  (`LAUNCHED[$i]="$(stamp)"` before the `( ... ) &`), schema says so explicitly.
  Superseded by codex-P1-1's barrier, but the stamp itself is also fixed. ✓
- **`flock(1)` absent on macOS:** now `fcntl.flock` on inherited fd 9 via a python
  helper; kernel-release-on-death preserved. ✓
- **shared run directory:** rundir is keyed on `wave_seal[:12]` and swept before launch
  (`find "$rundir" ... -name 'child.*' -delete`). ✓
- **two vacuous assertions:** the early-await case now guards on the ledger existing AND
  naming a state before asserting `!= concurrent` (non-vacuity guard). ✓
- **negated-contract checker:** `check-meta-orchestrator-handoff.sh` field 11 is
  negation-aware — it requires at least one non-negated occurrence of the
  start-all-before-await instruction, plus an inversion guard. ✓

The list is complete as far as I can find; I do not see a sixth unrecorded self-found
defect. (The `dispatch_command`-found-by-dogfooding and batch-id-at-seal fixes are
recorded in commit messages and the seal code, not hidden.)

### 3c. B.3 (B.1) disclosures — adequate, not minimising

The B.3 record's three provenance disclosures are adequate:

- **reviewed-sha-stated-in-artifacts (081e2b3 vs 5f6122d):** B.3 verifies
  `git diff --stat 081e2b3 5f6122d -- docs/specs/ scripts/ manifests/` is EMPTY (board
  scaffolding only) and states the canonical sha. That is the right standard —
  verified, not asserted.
- **glm-attempt-2-not-independent:** disclosed, attempt-2 retained as non-receipted,
  attempt-3 is the canonical independent verdict. Adequate.
- **glm-prompt-corrected-mid-round:** disclosed as mechanical shape only, added no
  findings. Adequate.
- **non-receipted adopted blocker (glm-B1-A2-P1-1):** labelled
  `non_receipted_finding_adopted`, sourced from the attempt-2 shape-invalid artifact,
  explicitly NOT counted as strict-P3 evidence. Adequate.

**However — the same class of provenance issue recurs in D.2 and is not yet
consolidated (P2, mid-round).** The D.2 wave ledger carries `reviewed_sha:
dfe331777922ed0cbd2dd75a0ca650f74c162b4e` and seat `head_sha: dfe33177...`; the
D.2-dispatch-intent names `review_target_commit: 57bf517...`; the actual review target
is `8415f820`. Three different SHAs. `57bf517` ("D.2 board scaffolding: retarget seat
prompts...") is **not an ancestor** of `8415f820`. The delta
`dfe33177..8415f820` is **not** scaffolding-only — it includes a 40-line code change
to `scripts/dispatch-wave.sh` (the "allocate the batch id at SEAL" dogfood fix) plus the
D.2 prompts and wave evidence. So the seats ran against the pre-fix `dispatch-wave.sh`
while the reviewed-input diff (and canonical target) is the post-fix version.

This is not (yet) a false claim — there is no D.2 consolidation record to be false in,
D.2 is mid-round, and the reviewed-input diff I was directed to read IS the `8415f820`
state, so my verdict is about the right bytes. But the wave ledger's `reviewed_sha`
field is stale relative to the target, the intent's `review_target_commit` names a
non-ancestor, and nothing yet applies the B.1 standard ("verify the delta is
scaffolding-only") to D.2. The pending D.3/B.3-style consolidation must address this,
including the fact that the delta contains a code change. Flagging now so it is not
forgotten.

### 3d. Manifest claim: five F37-affected manifests deliberately not edited — AGREE

`manifests/i246-parent-owned-dispatch-wave.yaml` `historical_receipt_gaps` states "The
five manifests themselves are NOT edited: the labeling is mechanical in the verifier."
Verified: none of `i205-sboxfs.yaml`, `eh-2-route-attestation-pins-reratification.yaml`,
`eh14-advslot.yaml`, `v2-wave1-C2.yaml`, `v2-wave3-C3.yaml` appear in the 17-file
implementation diff. The mechanism changed (R2-2 moved suppression into the in-verifier
pin table), so editing five unrelated historical manifests would indeed be churn with
no benefit. Honest and accurate.

### 3e. Commit-message spot-check

"PR #259's 34 assertions still pass **unchanged**" — the "unchanged" half is verifiable
and TRUE: `git diff --stat base 8415f820 -- examples/dispatch-wave-fixture.sh
examples/dispatch-wave-fixtures/` is empty (byte-identical). The "still pass" half is a
runtime claim I cannot verify under `evidence_cap: static-inspection`; the verifier's
legacy overlap-proof path is preserved additively (the diff is purely additive above
the existing `VALID_STATES`/`concurrent` block), so it is plausible but unproven by me.
The "42 assertions pass again" claim in the part-3 commit is likewise unverifiable
statically; the fixture source is internally consistent with the implementation.

---

## 4. Frozen allowlist conformance

All 17 implementation files are within `scope.allowed_paths`; none touch
`scope.forbidden_paths`. `scripts/_lib/adopter_root.py` is untouched
(`G-scope-1`'s verification command passes). The manifest's `allowed_paths` lists
`templates/00-orchestrator-runbook.md`, `scripts/dispatch-family-review.sh`, and
`examples/dispatch-wave-fixtures/**` — all three left untouched:

- **`templates/00-orchestrator-runbook.md`:** has no concurrency/batch/fan-out text to
  stale-fix (grep found only an unrelated "deferred" in a spec-completeness row). Leaving
  it untouched is correct; no commitment unmet. P3 — the allowlist entry is
  speculative and could be pruned, but harmless.
- **`examples/dispatch-wave-fixtures/**` (PR #259's):** spec said "additions only";
  none were needed, none made. PR #259 coverage is extended (new parent-owned fixture)
  not weakened. OK.
- **`scripts/dispatch-family-review.sh`:** this is the one with a real gap. Spec §10
  (frozen revision 1) listed it for "accept the parent-sealed intent; acknowledge the
  parent-allocated batch id; record `wave_seal`. No containment relaxation." The
  implementation did NOT edit it (0 lines in the diff; `grep -c wave_seal` = 0).

  R2-7 discloses the deferral: the batch id flows through the existing
  `--dispatch-batch-id` flag (verified — the sealed `dispatch_command` in
  `D.2-wave-ledger.yaml` passes `--dispatch-batch-id $LLM_DEV_WAVE_BATCH_ID`, which
  `do_launch` exports), so that item genuinely needed no change; and the
  child-attests-the-seal mitigation (the stronger form of "record wave_seal") is
  deferred as disproportionate-risk for a 379 KB production wrapper. **This is honest
  scope management at the mitigation level.** The gap is that §10's weaker "record
  wave_seal" and "accept the parent-sealed intent" items are not *explicitly* named as
  deferred — they are folded into the stronger mitigation's deferral without an
  explicit mapping. A careful reader can infer it; the mapping is not stated. **P2** —
  bounded, and the TOCTOU residual is openly on the record in three places (R2-7,
  R2-6, manifest queue), so no one is misled into thinking the wrapper integration
  shipped — *except* via the schema description (the P1 in §3a).

### P2 — `verify-dispatch-wave.sh` not made executable

Spec §10 explicitly committed: "also **make it executable** (it ships `rw-r--r--`
while every sibling verifier is `rwxr-xr-x`)."` At target `8415f820`:

```
git ls-tree 8415f820 scripts/verify-dispatch-wave.sh  ->  100644 blob 113985d...
git ls-tree 8415f820 scripts/verify-lifecycle.sh      ->  100755 blob 5456a15...
git ls-tree 8415f820 scripts/verify-all.sh            ->  100755 blob f07a69b...
git ls-tree 8415f820 scripts/verify-d6-gate.sh       ->  100755 blob 603af0c...
```

Still `100644`; every sibling is `100755`. The commitment is unmet and undisclosed in
R2. Functionally harmless (every call site invokes it via `bash
scripts/verify-dispatch-wave.sh`, never directly), so not a broken invariant — but it is
a frozen spec commitment that silently didn't land. **P2.**

---

## 5. Doctrine consistency

The three claimed docs-truth fixes are all real:

1. **`templates/02-phase-dispatch-handoff.md`** — the stale "v1.10.3 wrapper receipts
   auto-fill a deterministic batch id" text (the pre-#259 collision) is replaced with a
   DOCS-TRUTH CORRECTION explaining the deterministic id was byte-identical and was
   replaced by a per-invocation nonce, plus a pointer to the canonical parent command.
   ✓
2. **`framework.md` F37** — "Full wrapper-owned `--batch` fan-out ... is intentionally
   deferred to v1.8" is replaced with a SUPERSEDED block stating both the version-pin
   fix and that fan-out ships as `dispatch-wave.sh`, with the barrier/deadlock proof
   described accurately. ✓
3. **`playbook.md`** — "For `manifest_version: "1.7.0"`" corrected to "For every
   supported manifest version at or above 1.7.0 (not just 1.7.0 — that exact-version
   condition was the #246 defect)", plus a "prefer the canonical parent command" note.
   ✓

`templates/24-meta-orchestrator-kickoff.md` §10.5 becomes 11 fields with the
concurrent-wave contract; `check-meta-orchestrator-handoff.sh` field 11 enforces it with
five separate assertions (start-all-before-await [negation-aware], fan-out phases,
fan-in boundaries, bounded mutex, sequential-not-pre-authorized) plus an inversion
guard. The four docs are mutually consistent and consistent with the code.

**The fourth docs-truth defect (unfixed) is the schema `wave_seal` description** (§3a).
It still describes the old/intended behavior — the child-attests-the-seal mitigation as
present — exactly the class of stale text the other three fixes corrected. It was missed
because it lives in a schema `description:` rather than in `framework.md`/`playbook.md`/
`templates/02` where the author was looking. This is the same defect, one file over.

I found no fifth doctrine inconsistency.

---

## 6. Would an adopter be misled about what is proven?

**No, with one exception (the P1 above).** The three distinctions the prompt names are
kept clean mechanically:

- **Overlap-proven vs launch-all-before-await-proven:** the verifier names the tier in
  its output (`CONCURRENT proven (parent-owned)` vs `CONCURRENT proven` [legacy]) and,
  for legacy ledgers, prints an explicit `SCOPE OF THAT CLAIM` line: "this is a legacy
  (non-parent-authored) ledger, so overlap is proven but launch-all-before-await is
  NOT." The fixture (Part D, case 11) asserts that line appears. No blur.
- **Parent-owned ledger vs legacy ledger:** `ledger_tier` is decided by the presence of
  `ledger_schema_version`; the legacy tier is adjudicated exactly as PR #259 adjudicated
  it (receipt-bound overlap), with the narrower claim. A legacy ledger cannot satisfy
  the parent-owned checks.
- **Advisory 2-family board vs strict-P3:** disclosed everywhere — B.3
  (`strict_p3_certified: false`, `quorum.status: structurally_infeasible`), the manifest
  (`strict_p3_certified: false`, `harness_blocked_families`), and the lifecycle-receipts
  header ("Two of three is not strict-P3"). The D.2 wave ledger is honestly `partial`
  (both children `exit_status: 3`), not `concurrent`, so the D.2 dogfood wave makes no
  concurrency claim.

The one exception is the schema description (§3a): an adopter reading *only* the schema
to understand `wave_seal`'s guarantees would believe the TOCTOU swap-and-restore
residual is mitigated by child-side re-verification, when it is openly deferred. That is
a localized misleading claim about what is proven, and it is why the verdict is not
Approve.

### P3 — lifecycle-receipts header vs receipt data

`lifecycle-receipts.yaml` header comment: "All receipts are provider_limited_fallback,
NOT strict_p3_candidate." But both B.1 receipts carry `strict_p3_candidate: true`,
`provider_limited_fallback: false`. These are not contradictory at the board level
(`strict_p3_candidate` is a per-seat "this seat is clean" field, not a board-quorum
claim; the authoritative B.3 says `strict_p3_certified: false`), but the header prose
overstates. Board scaffolding, not an implementation file; no gate consults the
comment. P3 nit.

---

## Other findings

- **P3 — `examples/parent-owned-dispatch-wave-fixtures/**`** is in `allowed_paths`
  (spec §10 "New") but never created; the fixture uses `mktemp` and reuses
  `examples/dispatch-wave-fixtures/` for legacy ledgers. Harmless (allowlist is
  permissive, not mandatory) but the entry is dead.
- **P3 — verify-all 0/1/2 SKIP contract:** spec §11 defines exit 2 = SKIP under
  verify-all for `dispatch-wave.sh`, but `verify-all.sh` registers the new fixture with
  a plain `if bash ...; then :; else failed+=(...); fi` that treats exit 2 as failure.
  The fixture itself SKIPs cleanly on missing python3/PyYAML/git (exits 0), so this
  doesn't bite in practice, but the 0/1/2 contract isn't wired through. Bounded.

---

## Summary

| # | Finding | Sev |
|---|---|---|
| 1 | Schema `wave_seal` description states the deferred child-attests-the-seal mitigation as present-tense fact; contradicts R2-7, R2-6, manifest queue, and the wrapper (0 `wave_seal` refs). The fourth docs-truth defect. | **P1** |
| 2 | `verify-dispatch-wave.sh` still mode 100644; §10 committed to make it executable; every sibling verifier is 100755. Unmet, undisclosed. | P2 |
| 3 | §10's wrapper items "record wave_seal" / "accept parent-sealed intent" not explicitly named as deferred — folded into the stronger mitigation's deferral without mapping. | P2 |
| 4 | D.2 provenance: three SHAs (ledger `dfe33177`, intent `review_target_commit 57bf517` (non-ancestor), target `8415f820`); delta includes a 40-line code change. Not yet consolidated to the B.1 "scaffolding-only" standard. | P2 |
| 5 | F37 pin table: 7 hardcoded hashes in Python (data-in-code, maintainer-only extension, stale-pin produces double diagnostics). Bounded to legacy phases. | P2 |
| 6 | lifecycle-receipts header prose `strict_p3_candidate` vs receipt data tension. | P3 |
| 7 | `examples/parent-owned-dispatch-wave-fixtures/**` allowlist entry unused. | P3 |
| 8 | verify-all 0/1/2 SKIP contract not wired for the new fixture. | P3 |

All four glm B.1 P1s fixed. The adjudicated split is fair. Allowlist clean. The single
P1 is a one-line reword of a schema `description:` — the implementation itself does not
need to change, only the tree's claim about what the seal mitigates.

## Verdict

Request changes
