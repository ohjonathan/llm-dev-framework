---
id: i246-parent-owned-dispatch-wave-post-board-falsification-request
deliverable_id: i246-parent-owned-dispatch-wave
type: review
status: active
date: 2026-07-27
lifecycle_effect: none
evidence_effect: none
strict_p3_evidence: false
---

# Post-Board Falsification Request (V2-I127 advisory loop)

> **This pass confers no authority and is not external-seat evidence.** It is run by the
> implementation orchestrator (author family `claude`) against its own terminal head, after terminal
> D.5 and before D.6. It is **never** an external seat, a countable family, a D.5 verifier, or
> strict-P3 evidence. `lifecycle_effect: none`, `evidence_effect: none`,
> `strict_p3_evidence: false`.
>
> The board's three-round ceiling is spent. Nothing found here may be used to claim a fourth round
> ran, and any finding that changes the terminal head does **not** inherit the D.5 verdict — it must
> be disclosed as a post-D.5 correction in D.6.

## Why this pass exists at all

Three rounds of external review found sixteen accepted findings, and **five more defects were found
by dogfooding rather than by review** — including one (`capture_id` is wrapper-allocated) that only
appeared when the parent ledger was checked against real receipts. That ratio is the argument for
this pass: the mechanisms that caught the most in this deliverable were execution and reconciliation,
not reading.

So this request targets the things a reader cannot check by reading, plus the specific class of
defect this board kept finding: **a claim in the tree that is stronger than the evidence behind it.**

## Attack surface, in priority order

### 1. The central claim, one last time

The verifier separates **overlap (RECEIPT-BOUND, proven)** from **launch-all-before-await (ATTESTED,
PARENT-AUTHORED, not independently witnessed)**. That wording exists because `codex-D2-P1-1` showed
the barrier is parent testimony.

- Does **every** surface agree? Spec, `framework.md` F37, `playbook.md`, `templates/02`,
  `templates/24` §10.5, the ledger schema field descriptions, the manifest `summary`, the fixture's
  pass strings, `D.3`, `D.4`, and every commit message on the branch.
- The glm seat found exactly one contradiction at D.2 (a schema description in present tense). **Find
  the next one, or establish that there is none.**

### 2. Does the terminal reconciliation actually hold?

`D.3` and `D.4` state plainly that the **D.2 ledger does not reconcile**, and that D.5 is where a
clean reconciliation must be shown. Verify at the terminal head:

```
bash scripts/verify-dispatch-wave.sh \
  --ledger review-board/i246-parent-owned-dispatch-wave/waves/D.5-wave-ledger.yaml \
  --receipts review-board/i246-parent-owned-dispatch-wave/lifecycle-receipts.yaml
```

If this does not exit 0 with a receipt-reconciled result, **#246's load-bearing acceptance evidence
is absent** and D.6 must record that, not soften it.

### 3. The declared scope expansion

29 fixture receipt inventories across two newly-allowed directories gained a shared
`dispatch_batch_id`. Attack the legitimacy: is attesting synthetic fixture evidence honest, or does it
launder the F37 gate's blast radius so the tree looks green? Confirm
`receipts-parallel-batch-missing.yaml` is still unattested and still refuses. Confirm no fixture that
is supposed to FAIL now passes for the wrong reason.

### 4. Field 11 behind a flag

`--require-concurrent-wave-contract` makes #246's acceptance criterion conditional. Is the disclosure
adequate, or does the tree read as if the criterion were fully met?

### 5. The two blocking residuals

`ra-i246-barrier-second-writer` and `ra-i246-toctou-child-attests-seal-deferred`. Are they stated
consistently everywhere, with nothing implying either is done? Is `priority: blocking` right, or is
one of them actually fatal to the deliverable's central claim?

### 6. Non-vacuity, by mutation

Neuter each new guard in `dispatch-wave.sh` and `verify-dispatch-wave.sh` and confirm the matching
assertion fails. Name any assertion in the 42-assertion corpus that cannot fail. Two were vacuous in
an earlier draft and one checker assertion accepted a **negated** contract, so this class is live in
this deliverable specifically.

### 7. The things I got wrong that might have siblings

Each of these was mine, not the board's. Look for the same mistake elsewhere:

- a blast-radius measurement that scanned two directories and not a third;
- an `open(p,"w").write(open(p).read())` ordering bug that truncated a file to zero and got committed;
- 186 stray fixture-scratch files swept in by `git add -A`;
- an index mode reset by `git add -A` after `update-index --chmod=+x`;
- reading a pipeline's exit code (`tail`'s) as the suite's;
- conflating a lifecycle round ordinal with a per-seat dispatch counter.

### 8. Posture

strict-P3 **not** certified; two of three families; certification **HELD**; `#246` stays **OPEN**;
merge and closure require a later maintainer grant for an exact reviewed head. Could any reader of
this tree alone conclude otherwise?

## Required output

`review-board/i246-parent-owned-dispatch-wave/post-board-falsification-adjudication.md`, with every
finding adjudicated **explicitly** — accepted, rejected with reasoning, or accepted-with-tradeoff. No
finding may be left unaddressed, and none may be silently downgraded.
