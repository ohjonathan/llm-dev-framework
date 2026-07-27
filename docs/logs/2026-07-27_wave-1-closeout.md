---
id: log_20260727_wave-1-closeout
type: log
status: active
event_type: decision
source: wave-1-closeout
branch: codex/wave-1-closeout
created: '2026-07-27'
---

# wave-1-closeout

## Context

Wave 1 finished merging on 2026-07-27 — `#258` (Lane A), `#259` (Lane B) and `#260` (Lane D) all
squash-merged, leaving `origin/main` at `1304b6a89a2cd24a7554a2b42de8e0a3e7058989`. The **code and
evidence landed; the control-plane history did not.** Three specific debts were open at the start of this
session, each verified rather than assumed:

1. **The row-25 maintainer waiver had no repository authority record.** `git grep -lni 'maintainer waiver'
   1304b6a` over `docs/`, `review-board/` and `manifests/` returned **nothing**. The waiver existed only
   in PR #260 comment `5087819340` and in `1304b6a`'s squash message.
2. **Seven Wave-1 control-plane artifacts were untracked** in the shared checkout — four `2026-07-24`
   handoffs, the merge-boundary continuation, the meta-orchestration log, and the 2026-07-27 decision log
   that downstream artifacts (including `final-approval.md` row 25 and `R25B-dispatch-intent.yaml`) cite
   **by name**.
3. **The #214 tracker reconciliation was still undelivered.**
   `docs/retros/wave-1-evidence-rfc-retro.md` § "Tracker reconciliation for #214" deliberately declined to
   edit a shared tracker from a concurrent lane branch and handed the content to "the integration layer",
   which is this closeout. Two parts of that content had since gone stale.

This session is control-plane and history reconciliation only. It ships no product code, no script, no
verifier, no schema, no template, no receipt and no evidence file.

## Decision

**1. The waiver is recorded as a merge-authority act, bound to the artifact — and D.6 is left alone.**

The authority record is bound to the comment that was actually read, not paraphrased from memory:
comment id `5087819340`, author `ohjonathan`, `2026-07-27T06:03:20Z`, waived head `62b4cf7`, merge
`1304b6a` (`2026-07-27T06:06:38Z`), `closingIssuesReferences` = `[]`.

`review-board/wave-1-evidence-rfc/final-approval.md` and `route-readiness.yaml` are **not edited**. Row 25
stays **FAILED** and `verify-d6-gate.sh` still exits **1** on rows 9 and 25. The disposition of record is
`maintainer_waiver` — **waived, not cured**; not reviewer closure; not gate closure; and not either of the
two `routes_to_closure` the board record enumerates.

**2. A blocking re-adjudication item now guards #214 implementation.**
`manifests/wave-1-evidence-rfc.yaml` → `re_adjudication_queue[ra-i214-implementation-blocked-on-external-readjudication]`,
`priority: blocking`, `status: pending`. It requires a freshly pinned external review, before
implementation starts, over a six-point scope.

**3. The two Wave-1 trackers and the Wave-0 ledger are reconciled forward, never rewritten.**

**4. Ontos scaffolding is excluded.** `AGENTS.md`, `Ontos_Context_Map.md`, `.ontos/` and `.ontos.lock` have
never been tracked in this repository, so a 2000-line generated context map does not enter a narrowly
scoped closeout PR. Ontos validation still ran (below).

## Rationale

**Why the waiver is recorded outside D.6.** `templates/07-final-approval-gate.md` sanctions **no waiver
representation for a FAILED row.** Its only non-passing shapes are `status: gated` and `status: withheld`,
and both require omitting *every* `PASSED` row — which does not describe a 35-row table with 33 passing.
`route-readiness.yaml` enumerates exactly two `routes_to_closure`: a fresh external review, or an explicit
maintainer override of the *gate semantics*. **The waiver is neither.** The maintainer did not redefine the
blocker-closure predicate; they accepted a failing gate as a merge precondition. Writing that into the D.6
artifact as though the gate had moved would be the **disposition-as-closure defect row 25 exists to
prevent** — the defect Amendment 1 already withdrew once and Amendment 2 caught a second time. So the row
stays FAILED, and the authority lives where authority lives.

**Why the unreviewed correction blocks implementation rather than certification.** The existing
`ra-a12-rev4-unreviewed` item covers the revision-4 A12 retraction, which two advisory seats did read. The
new item covers something strictly later and strictly unread: the §0.7/§0.8 corrections — §12.1.1 grown
from ten conjuncts to thirteen (AD11 corpus set-equality plus blob-oid match against the removal commit's
parent tree, AD12 per-condition `{condition, result, proof}` records recomputed rather than trusted, AD13
gate-re-derived proofs) and the fence-aware structural Markdown parsing that replaced the substring greps
behind rows 32 and 34. **No seat has read either.** They are the admissibility predicate for a
*destructive* removal gate, so the first thing built on them is the thing that deletes evidence.

**Why the review is judgment-bearing, and why that is not an excuse.** The second seat established that in
a design-only lane there is **no mechanical test for "this prose is not semantically weaker"** — an
insertion can weaken an invariant without deleting a byte, and it demonstrated exactly that with executed
counterexamples (an attacker-selected one-row `receipt_source` satisfying all ten AD conjuncts while
checking zero victim receipt rows; fenced-Appendix-only signatures and a retained-fragment weakening of
AD1 that rows 32 and 34 both admitted). The local AD13 non-vacuity harness — 6 flips of 6, 8 of 8 cases,
both legitimate artifacts still admitted, MUT-E through MUT-J all refused — is **evidence, not review**.
Judgment-bearing does not mean unreviewable; it means **the maintainer waiver did not substitute for it**.

**Why the retro's reconciliation text is not applied verbatim.** It anticipated a PASSED D.6 and a
closing-keyword PR body discharging #214. Neither happened: D.6 FAILED, and #260 merged with `Refs #214`.
Copying it verbatim would have written two false statements into the authoritative tracker and — in the
second case — put a closing keyword for a live issue into a document that later commit messages quote.

**Why `G-scope-1` was not widened.** Its exclusion set could have been extended to cover this closeout's
control-plane paths, which would have kept the command exiting 0 at any future head. That is precisely the
quiet gate-relaxation the row's own comment block was written to prevent, and it would make the row
unfalsifiable. Instead the row is disclosed for what it is: a **target-pinned historical assertion** about
PR #260's delta, satisfied at reviewed head `62b4cf7`, reproducible against that head and not against a
later `main`.

## Consequences

**Committed (11 files).** Seven previously-untracked control-plane artifacts, copied **byte-identically**
from the shared checkout (sha256 verified per file before staging), of which three carry additive
amendments; two new documents; and two tracked documents reconciled forward.

| File | Change |
|---|---|
| `docs/logs/2026-07-27_pr260-row25-second-seat-grant-shellcheck-install.md` | committed + `## Amendment — what actually happened to row 25`; Ontos frontmatter added; one closing-keyword quotation replaced by a description of it, disclosed inline |
| `docs/logs/2026-07-24_wave-1-meta-orchestration.md` | committed verbatim |
| `docs/v2/handoffs/2026-07-24_wave-1-base-pin.md` | committed verbatim |
| `docs/v2/handoffs/2026-07-24_wave-1-integration-plan.md` | committed verbatim |
| `docs/v2/handoffs/2026-07-24_wave-1-meta-orchestrator-prompt.md` | committed verbatim |
| `docs/v2/handoffs/2026-07-24_wave-1-execution-state.md` | committed + `## Terminal state (2026-07-27)`; `status: in_progress` → `complete` |
| `docs/v2/handoffs/2026-07-26_wave-1-merge-boundary-continuation.md` | committed + `## Terminal note (2026-07-27)`; `status: active` → `complete` |
| `docs/v2/handoffs/2026-07-27_wave-1-closeout-report.md` | **new** — the canonical closeout report |
| `docs/logs/2026-07-27_wave-1-closeout.md` | **new** — this session log |
| `manifests/wave-1-evidence-rfc.yaml` | new blocking re-adjudication item; `G-scope-1` disclosure comment (command **unchanged**) |
| `docs/v2/handoffs/2026-07-23_wave-0-issue-closure-execution-ledger.md` | `## Wave-1 reconciliation (2026-07-27)` + a forward-pointer note on the register; baseline rows **unedited** |
| `docs/logs/2026-07-26_wave-1-evidence-rfc-closeout.md` | `## Amendment 4` — forward pointer to the waiver authority record |

**Ontos.** `ontos activate` → `usable_with_warnings`, map refreshed, 606 documents loaded. `ontos
link-check` exits **1** at both `1304b6a` and this head — pre-existing, from invalid frontmatter enums
(`type: ledger`, `status: design|halted|failed|gated`), one duplicate id and 66 unallowlisted file
dependencies, **none of them attributable to this closeout**; no diagnostic names any file it touches.
**Broken references fell from 10 to 8**: committing the control-plane docs resolved
`per-seat-worktree-isolation-protocol → wave-1-meta-orchestrator-prompt` and
`→ wave-1-execution-state`, two dangling `depends_on` edges from an already-tracked protocol document into
files that had only ever existed untracked. Generated context files are **not** committed; the repository
has never tracked them.

**Verification.** Recorded in `docs/v2/handoffs/2026-07-27_wave-1-closeout-report.md` and, for the exact
committed head, published out-of-band in the closeout PR body — the same route row 9's terminal-head
evidence took, and for the same structural reason: recording a run requires a commit, and that commit
becomes the new head. `verify-d6-gate.sh` output at this head is **byte-identical** to its output at
`1304b6a`, which is the proof that no gate definition moved and no row was flipped to buy exit 0.

**Issue state, unchanged by this closeout.** `#228` CLOSED (by #259). **`#126`, `#214` and `#246` remain
OPEN.** Every commit message and the PR body carry only `Refs #126` / `Refs #214` / `Refs #246`, scanned
mechanically for `keyword → #number` pairs before committing and again before merging.

**Posture, unchanged and not claimed.** Certification **HELD**; `--mode strict-p3` exits **1** with
`status=manifest_valid`; no `strict_p3_review_complete` claim exists; `externally_reviewed: false`. The
design merge confers **no** implementation, relocation, migration or release authority.

**Remaining Wave-1 debt, named rather than closed.** #214 implementation is **blocked** on the fresh
external re-adjudication above; #214 design-complete closure remains a maintainer act at the declared
integration barrier; **Lane C (#126) never ran** —
`codex/wave-1-production-path-gate` @ `152f7af` is local-only, never pushed, no PR, verified **not** an
ancestor of `main`; #246's parent-owned-wave residual is unimplemented; strict-P3 stays structurally
infeasible while gemini/AGY is 1.0.8.
