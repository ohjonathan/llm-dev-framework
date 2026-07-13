---
id: i205-sboxfs-B.1-r5-gate-adjudication
deliverable_id: i205-sboxfs
phase: B.1
role: meta-consolidator
family: claude
status: completed
---

# B.1 Round 5 — Gate Adjudication (immutable)

**Round 5 completed mechanically — 3 of 3 seats landed — but it is NOT UNANIMOUS and therefore
NON-CERTIFYING.** **Phase C remains LOCKED.** A fresh strict **Round 6** is required.

**No contract defect was adjudicated.** **No provider-limited fallback is claimed, requested, or
authorized.**

Review target (frozen): `3d753a5f105551171e1c812d41d8dea3eb95fb77` (rev 11.3).

## Mechanical outcome — clean

All three wrappers exited **0** and appended receipts. All three artifacts are **F35-valid**.

```
verify-family-dispatch --require-complete (R5 pair) → EXIT 0
  Result: (3 completed, 0 pending)
  PASS i205-sboxfs-b1-codex-peer   — B.1-codex-peer.r5.md
  PASS i205-sboxfs-b1-gemini-align — B.1-gemini-alignment.r5.md
  PASS i205-sboxfs-b1-glm-adv      — B.1-glm-adversarial.r5.md
```

Receipt-inventory schema passes under the real validator
(`check-jsonschema --schemafile manifest/lifecycle-receipt-inventory.schema.yaml` → exit 0).
Protected pre-dispatch hashes remain exact. No locks remain. No fallback or substitution occurred.

## Seat outcomes

| Seat | Family | Capture ID | Exit | Verdict | Evidence |
|---|---|---|---|---|---|
| peer | codex | `i205-sboxfs-b1-codex-peer.r5.c20260712T035923Z.63363.061641d0a16f01b49e224e739e1e5776` | 0 | **Reject** | static-inspection |
| alignment | gemini | `i205-sboxfs-b1-gemini-align.r5.c20260712T035923Z.63361.100045f4c9a43e30e065c7f3f3f7fe31` | 0 | **Approve** | static-inspection |
| adversarial | glm | `i205-sboxfs-b1-glm-adv.r5.c20260712T035923Z.63407.992c84e1761f5d066f9a581c0b08d1b8` | 0 | **Approve** | direct-run, attested |

**Verdict split: 2 Approve / 1 Reject. Not unanimous → the gate does not open.**

The GLM seat carries a valid **S6a attestation sidecar**.

## The Codex Reject is an EVIDENCE failure, not a contract-defect finding

This distinction is load-bearing and is recorded exactly.

The Codex seat's **shell could not start**. Its stderr repeatedly records:

```
failed to spawn code-mode host
/opt/homebrew/Caskroom/codex/0.144.0/codex-code-mode-host: No such file or directory (os error 2)
```

Consequently **no repository command ran**. The seat reviewed only the dispatch text and correctly
labelled its evidence **`static-inspection`**, claiming no direct-run results. It states plainly:

- the **frozen tree at `3d753a5f` was not reached**, so active surfaces remain unchecked;
- the **exact 17-item fixture enumeration was not supplied** in the dispatch text, so its count,
  uniqueness, and cross-surface consistency could not be verified;
- the classifier arm, `OPENCODE_FAILURE_CLASSES`, changed-path set, schema result, and
  excluded-feature absence could not be inspected;
- **"This is an evidence failure, not an assertion that the unseen contract contains a defect. A
  strict Phase-C gate cannot receive approval without evidence from the frozen tree."**

It also records that the rev 11.3 summary it *was* given is **internally coherent** on the bounded
capture states, the pipe asymmetry, the same-UID residuals, both spool modes, the deliberate
`/dev/null` stdin handling, the temporal persistence boundary, best-effort cleanup, the marker
split, sanitization ordering, and XDG scope.

**Adjudication: NO contract defect is found or implied by this Reject.** The seat is rejecting for
want of evidence and **explicitly requires a functioning execution host** before it can count
toward unanimity. Its verdict is nonetheless a **legitimate, valid, countable-shape artifact**, is
preserved byte-identically, and **is copied into `docs/reviews/` like any other valid verdict — a
negative verdict is still lifecycle evidence.**

### Metadata nuance — the result-side `direct-run` label is a FALSE POSITIVE

The two evidence-label surfaces for this seat **disagree**, and the artifact is the authoritative one.

- The **artifact frontmatter** declares **only** `static-inspection` — which is **correct**, and
  matches what the seat actually did.
- The **wrapper result row** records `['direct-run', 'static-inspection']`.

The spurious `direct-run` arises because the wrapper's label scanner matched the phrase
**inside a negation**: the artifact body states that the review *"claims **no direct-run results**."*
The scanner saw the token, not the negation.

**This result-side `direct-run` label is a false positive and MUST NOT be cited as repository-level
evidence.** No repository command ran in Round 5. Where the two surfaces conflict, the **artifact
frontmatter governs**, and the seat's evidence is **static-inspection**.

**The wrapper evidence is NOT edited.** The row is preserved byte-identically, exactly as produced.
This is recorded as **non-gating wrapper metadata debt, outside this slice** — it did not affect the
gate outcome (the seat's Reject is non-certifying regardless of how its labels are spelled), and
changing the scanner is product work i205 is not authorized to perform.

### Failure mode — no streak asserted

At **Round 5** the codex seat **failed repository inspection because its code-mode execution host
was missing**. No cross-round streak is asserted: the round-4 codex seat failed for a **different**
reason (a **usage limit**, producing **no artifact at all**), so these are **not** the same failure
and **not** a consecutive host-failure count. Local Codex-host diagnosis is proceeding separately
and is **not** part of this slice.

## Result / receipt supersession — exact

**Result rows.** The latest attempt for every dispatch ID is now its **R5** row, all `completed`.

**Receipts.** All three R5 seats appended receipts (13 total in the inventory). The latest
non-superseded receipt for every family is now **round 5**. The supersession chains differ, and the
difference is exactly what the R4 failure implies:

| Family / role | R5 receipt supersedes | Reason |
|---|---|---|
| codex / peer | **R3** | R4 appended **no** codex receipt (that seat failed) |
| gemini / alignment | **R3** | R4 appended **no** gemini receipt (that seat failed) |
| glm / adversarial | **R4** | R4 **did** append a GLM receipt (the only R4 seat that landed) |

So Codex and Gemini advance **R3 → R5**, skipping R4 entirely, while GLM advances **R4 → R5**. All
supersession fields are **wrapper-owned**; no row was hand-edited.

**On the R4 divergence — convergence, NOT closure.** Because R5 appended receipts for all three
seats, the **latest result pointer and the latest receipt pointer now converge at R5** for every
dispatch ID. That is a statement about the **current** pointers only. The **R4 divergence itself is
neither closed nor repaired**: the R4 rows are **preserved exactly**, the failed R4 Codex and Gemini
seats still have **no receipts**, and that gap **remains historical and intentional** — it is the
fail-closed record of a failed round, and nothing may reconcile it away.

## Preservation

Nothing wrapper-created is modified. Preserved byte-for-byte: all three R5 wrapper-owned prompt
captures, all R5 raw/stderr/log captures, all three R5 result rows, all three R5 artifacts, the GLM
S6a attestation sidecar, and all three R5 receipts.

**No fabrication, substitution, deletion, normalization, manual artifact repair, fallback, or
rerun has occurred.**

All **three** valid F35 artifacts — **including the Codex Reject** — are copied byte-identically
into `docs/reviews/`.

## Decision

- **Round 5 is preserved COMPLETE but NON-UNANIMOUS and NON-CERTIFYING** (2 Approve / 1 Reject).
- **No contract defect is adjudicated.** The single Reject is an **evidence failure** caused by a
  missing local Codex execution host, not a finding against the contract.
- **Phase C remains LOCKED.**
- **A fresh strict Round 6 is required** — same frozen target `3d753a5f`, same three counted seats
  and dispatch IDs at `--round 6`, `fallback_models: []`, **no provider-limited fallback**. It must
  not be dispatched until the Codex execution host is functional, or the codex seat will simply
  fail for evidence again.
- **Round 6 is not prepared or dispatched by this commit.**

## Verdict

Complete but non-unanimous — Phase C locked; Round 6 reroute required
