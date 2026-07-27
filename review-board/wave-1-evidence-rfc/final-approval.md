---
id: wave-1-evidence-rfc-final-approval
deliverable_id: wave-1-evidence-rfc
phase: D.6
role: final-approval
family: claude
status: failed
gate_result: FAILED
blocker_open: true
failed_rows: ["9", "25"]
gate_failure_reason: >-
  TWO rows fail, in two different categories.

  ROW 25 (blocker-closure). templates/07-final-approval-gate.md defines the
  blocker-closure category as "No open / preserved blocker lines remain in any canonical
  verdict". One P1 remains OPEN in the terminal D.5 codex verdict; framework P5 makes a
  single evidence-carrying blocker override the other family's Concur. No reviewer closed
  it, and the author-side correction (RFC revision 4) is externally unreviewed. Row 25
  states that predicate and FAILS. An earlier revision of this artifact declared PASSED by
  redefining blocker-closure to mean "dispositioned on the record"; that redefinition is
  withdrawn.

  ROW 9 (test). manifests/wave-1-evidence-rfc.yaml gate_prerequisites[G-test-1] declares
  an exit-0 `bash scripts/verify-all.sh` AT THE TERMINAL HEAD. No such run exists, and
  none can be recorded in-band: a commit that records a suite run necessarily postdates
  the commit the run covered, so the terminal head is always one commit ahead of the
  newest recorded run. The prerequisite as the manifest declares it is therefore unproven
  at HEAD and the row is FAILED. An earlier revision kept row 9 PASSED by rewording it to
  a WEAKER prerequisite than the manifest declares — exit-0 at d3fa910 plus a proof that
  the later delta was markdown-only. That substitution is withdrawn: the round-2
  maintainer falsification re-review was right that row 25's honest failure does not make
  a second falsely-passed prerequisite harmless. FAILED here means "the prerequisite as
  declared is not proven at the terminal head". It does NOT mean the suite regresses on
  this delta; the suite's recorded exit-0 runs and the markdown-only nature of the delta
  are both preserved in the run table, as evidence, not as a pass.

  The two rows are independent. Neither is a consequence of the other, and closing row 25
  would not close row 9.
deliverable_manifest_path: manifests/wave-1-evidence-rfc.yaml
reviewed_head: 0e8146d757b16d93950dde7462298abaebc12073
base_sha: 4e3330cc8d0ad4a7a98478dfafcab2afebf0507a
integration_base_sha: 35c23207fd2be2ab44d2d80d538234f4eaeca6fa
integration_base_note: >-
  base_sha above is the WAVE base and is NOT edited — it is the SHA every board prompt named.
  On 2026-07-26 this lane merged origin/main at 35c2320 (PR #262), a merge and never a rebase,
  so all thirteen prior lane commits remain ancestors. Rows 1 and 24 are re-pinned to the
  integration base because the pre-merge range now contains 63 files belonging to OTHER lanes;
  the excluded-path sets are unchanged, so neither row is weaker or narrower. See row 1.
row_25_re_review_authorized: true
row_25_re_review_note: >-
  One advisory, NON-CERTIFYING codex verifier re-review is authorized by the maintainer
  against a freshly pinned PR #260 target (precedent #122 / PR #235). Row 25 is STILL FAILED
  and stays FAILED unless that seat returns clean; `Request changes` or any new blocker leaves
  it failed. Authorization is not review. Recorded in A12-post-board-disposition.md section 10,
  route-readiness.yaml d6_gate.row_25_terminal_re_review_authority, RFC 0.6.1, and the retro.
row_25_re_review_outcome: request_changes
row_25_second_re_review_authorized: true
row_25_second_re_review_outcome: request_changes
row_25_second_re_review_note: >-
  A SECOND, separate maintainer grant (2026-07-27) authorized ONE further advisory,
  NON-CERTIFYING codex verifier seat, scoped to ONLY the two P1 blockers the first re-review
  raised and the corrections made to them, against the pinned target 3cb660a. THAT SEAT RAN.
  Verdict `Request changes`. NEITHER P1 IS CLOSED: P1-1 because the ten conjuncts still admitted
  an artifact naming a real-but-IRRELEVANT receipt_source and checking zero rows of the
  deliverable step 6 deletes, and because condition NAMES are not condition RESULTS; P1-2 because
  rows 32 and 34 tested substring presence and admitted a fenced Appendix-only signature set
  (MUT-E) and a maintainer-exception sentence appended to AD1 (MUT-F). ROW 25 REMAINS FAILED. Two
  findings came back POSITIVE and are recorded: row 30's new factual claim was independently
  verified TRUE with all four sha256 digests recomputed as matching, and row 32's 9bd52d8 ->
  d2739e5 re-base was challenged as a tautology, tested and CLEARED. Both continuing P1s are
  FIXED in the section-0.8 pass and that CANNOT move row 25: the second grant authorized ONE
  seat, it is CONSUMED, and no further round is automatically authorized, so a THIRD seat needs a
  FRESH maintainer grant that does not exist. This is the FOURTH consecutive round in which a
  review found a real defect in the previous round's fix. Artifact: R25B-codex-verifier.md
  (hash-bound by row 35); outcome record: route-readiness.yaml
  d6_gate.row_25_second_terminal_re_review_outcome; also A12-post-board-disposition.md section 12
  and RFC 0.8. Rows 9 and 25 are BOTH still FAILED.
row_25_re_review_outcome_note: >-
  THE AUTHORIZED SEAT RAN (section-0.7 pass). Verdict `Request changes`. It SUPERSEDED the
  original A12 blocker — verbatim "My original A12 blocker is superseded. The retraction is
  complete and internally consistent." — and filed TWO NEW P1 blockers: the removal gate was
  admissible on an all-zero artifact (RFC 12.1 step 5 / 12.1.1), and D.6 rows 30 and 32 did
  not execute the claims printed in their prerequisite cells, one of which was factually
  false. Per the grant, `Request changes` or any new blocker leaves ROW 25 FAILED, and no
  further round is automatically authorized. Both new blockers are CORRECTED in this pass and
  that does NOT close the row: fixing a finding is not having the fix reviewed. A FURTHER
  MAINTAINER-AUTHORIZED SEAT IS REQUIRED. Rows 9 and 25 are BOTH still FAILED. Artifact:
  R25-codex-verifier.md; outcome record: route-readiness.yaml
  d6_gate.row_25_terminal_re_review_outcome; also A12-post-board-disposition.md section 11
  and RFC 0.7.
rows_total: 35
rows_passed: 33
fallback_evidence_mode: provider_limited_fallback
merge_authority: recommendation_only
---

# D.6 Final-Approval Gate — wave-1-evidence-rfc (#214) — **FAILED**

## Read this first: this gate FAILED, and that is the correct terminal state

**`bash scripts/verify-d6-gate.sh review-board/wave-1-evidence-rfc/final-approval.md`
exits 1**, naming **two** rows: **row 25** (`blocker-closure`) and **row 9** (`test` — the
manifest's declared exit-0 `verify-all` at the terminal head is not proven). That non-zero
exit is the intended, honest outcome of this lane, not a defect to be engineered around.
**Row 25 as of the §0.7 pass:** the one maintainer-authorized advisory re-review has now run.
It **superseded** the original A12 blocker and returned **`Request changes` with two new P1
blockers**, both corrected in that pass. Under the grant — "a new blocker or `Request changes`
leaves row 25 failed" — the row stays FAILED, and correcting the findings does not close it,
because the grant authorized one seat and no further round is automatically authorized. **A
further maintainer-authorized seat is required.** See the `## §0.7 pass` section below. Row 9 was `PASSED` until correction pass 3; it had been
rewritten to state a weaker prerequisite than the manifest declares, and that rewrite is
withdrawn.

An earlier revision of this artifact declared **PASSED** while admitting, in the same
document, that D.5 remained `Request changes`, that no reviewer had closed the P1, that
RFC revision 4 was externally unreviewed, and that the corresponding re-adjudication
queue item was `priority: blocking`. It reached PASSED by **redefining** the
`blocker-closure` gate category to mean "dispositioned on the record with its verdict
preserved". That redefinition is **withdrawn**. It contradicted two things at once:

- **`templates/07-final-approval-gate.md`** — the category table defines
  `blocker-closure` as "**No open / preserved blocker lines remain in any canonical
  verdict**". Disposition is not closure; the template's own loop-back map even says a
  `blocker-closure` failure means "reopen the finding at D.2".
- **`framework.md` P5 — Evidence-weighted consensus** — "A blocker raised by a single
  reviewing family, carrying file:line evidence and a reproduction, **overrides two
  approvals** from the other families." codex's terminal P1 carries both. glm's `Concur`
  does not outvote it, and the author conceding it afterwards is not a reviewer closing
  it.

**This is a governance judgment and it is conceded, not rebutted.** Template 07 and P5
do not permit a disposition-based PASS. The two available routes to closure — a fresh
external review, or an explicit maintainer override of the gate semantics — are recorded
under **Gate outcome** below. Neither is available to the orchestrator by self-assertion.

**Certification statement (v1.8.0 one-of, per templates/07-final-approval-gate.md):**

> **not complete (D.6 fails)**

This is the **single** certification line for this deliverable. It is the template's own
row for a failing gate — "`not complete` (D.6 fails) — any verifier exits non-zero" — and
`verify-d6-gate.sh` exits **1**. No strict-P3 certification language appears anywhere in
this artifact, and none may be derived from it.

**An earlier revision of this artifact carried
`provider-limited fallback complete (v1.8.0); strict-P3 NOT certified` as the
certification line. That is corrected here, and the template's own tension is recorded
rather than resolved silently.** `templates/07-final-approval-gate.md` says two things
that pull apart when a fallback lifecycle is complete *and* the gate fails:

- its **condition 3** says that when the manifest declares a non-`strict_p3`
  `fallback_evidence_mode` and `verify-lifecycle.sh --mode provider-limited-fallback`
  exits 0, the certification statement **MUST** read one of the two fallback lines;
- its **one-of table** gives `not complete` for "any verifier exits non-zero", and
  forbids two simultaneous certification statements.

Both antecedents hold here. The **conservative** reading is taken: `not complete`
asserts strictly less, and carrying "fallback complete" as the headline certification of
a **failed** gate is precisely the rounding-up this correction pass exists to remove. The
template gap — no sanctioned line for "the fallback lifecycle is complete AND the gate
failed" — is recorded in the Phase E retro alongside the gate-script gap.

**The fallback lifecycle status is preserved, as a status and not as a certification.**
`manifests/wave-1-evidence-rfc.yaml` declares
`fallback_evidence_mode: provider_limited_fallback`, and
`bash scripts/verify-lifecycle.sh manifests/wave-1-evidence-rfc.yaml --mode
provider-limited-fallback` exits **0** with `status=provider_limited_fallback_complete`
(rows 8 and 10, unchanged and not regressed). That status records the **provenance and
completeness of the fallback lifecycle** — six seats, all six receipt-attested, two
families, the third family's quorum structurally infeasible — and asserts nothing about
whether the design was approved or whether this gate passed. It did not.

## What this gate does and does not say about the board

Read this section before the table. This lane's board **did not end in
concurrence**, and this gate does not pretend otherwise.

- The D.5 **terminal** verdicts of record are **codex (verifier) `Request
  changes`** and **glm (verifier) `Concur`**, both against `0e8146d`. Both stand
  as filed.
- The board **closed with one P1 OPEN** — codex's finding that §4.6 / A12's
  claimed pre-publication origin anchor has no temporal or snapshot binding. That
  is the designed outcome of a hard three-round ceiling, not an anomaly.
- That P1 was conceded **after** the board closed, by **retraction** in RFC
  revision 4. The concession is a **post-board author correction**: **no Round 4
  was run, dispatched, or requested**, no provider was contacted, and **revision 4
  has been reviewed by no external seat.**
- This D.6 gate therefore reports **lifecycle-side completeness under the fallback
  evidence mode only**, and it **does not pass**. It does not certify the design, does
  not represent external approval of revision 4, and does not upgrade any verdict.

## Post-board correction pass 2 — maintainer falsification review of PR #260

A **maintainer falsification review** of PR #260 (head `58412e3`) returned `Request
changes` with four P1s and one P2. Like the RFC revision-4 concession, this is a
**post-board correction, NOT a Round 4**: no provider was dispatched, no reviewer seat
was occupied, and revision 4 remains externally unreviewed. All five findings are
**conceded**; none is rebutted.

| # | Finding | Disposition | Where the fix lives |
|---|---------|-------------|---------------------|
| P1-A | D.6 declared PASSED while the canonical P1 remained open, by redefining `blocker-closure` to mean "dispositioned on the record" | **Conceded** | This artifact: frontmatter `status: failed`, new row **25** FAILED, `## Gate outcome` rewritten, `## Failure diagnosis` rewritten |
| P1-B | RFC §8.1's tier-1 predicate required recorded sha256 **and size** to match, while receipts record no size at all (0 of 1743) and 1059 of 1743 citations carry no sha256 — mandatory and unsatisfiable together | **Conceded** | `docs/v2/i214-evidence-location-rfc.md` §0.4, §8.1, §12.2, §12.3, §13.1 |
| P1-C | RFC §12.1 verified migration **before** deleting the legacy path while resolver order prefers that path, so preflight could pass entirely through tier 1 | **Conceded** | RFC §0.4, §8.2 (`E_RELOCATED_UNRESOLVED`), §12.1 steps 4–6, new §12.1.1 |
| P1-D | Row 17's reconciliation bound only three fields to pre-merge attestations and did not preserve or bind the original per-seat result **rows** | **Conceded** | Six per-seat originals committed verbatim; `per-seat-normalization.yaml` → `original_per_seat_dispatch_results[]`; new rows **26** and **27** |
| P2 | `route-readiness.yaml` cited a path absent at HEAD; row 24's bare `git diff --check` was vacuous | **Conceded, both parts verified** | `route-readiness.yaml` → `per_seat_isolation.protocol_ref`; rows **24**, **28**, **29** |

**What the reviewer credited as already correct, and which this pass does not touch:**
strict-P3 mode mechanically refusing this manifest (row 11); `provider_limited_fallback_complete`
being framed as a provenance/completeness status rather than an approval; and `Refs #214`
as the correct disposition, with **#214 staying open**.

**One recommendation in this artifact was wrong and is superseded.** An earlier revision
recommended `Closes #214` for the PR body. The maintainer has confirmed **`Refs #214`**
as the disposition of record: #214 stays OPEN, and no closing keyword is added for it.
See `## Recommended next action for orchestrator` item 3.

## Post-board correction pass 3 — ROUND-2 maintainer falsification re-review of PR #260

A **second maintainer falsification review** of PR #260, against head `9bd52d8`,
returned `Request changes — do not merge` with **two P1s**, both internal-consistency
blockers. As with passes 1 and 2 this is a **post-board correction, NOT a Round 4**: no
provider was dispatched, no reviewer seat was occupied, RFC revision 4 remains
externally unreviewed, and certification stays **HELD**. Both findings are **conceded**;
neither is rebutted.

| # | Finding | Disposition | Where the fix lives |
|---|---------|-------------|---------------------|
| P1-A | This artifact's D.6 substituted a **different, weaker** test prerequisite than the manifest declares: it said the manifest has **eight** prerequisites when the manifest declares **nine**, and its row 9 marked `G-test-1` PASSED on a run at `d3fa910` plus a markdown-only delta ending at `64c8bc6` — not on the manifest's declared exit-0 `verify-all` at the **terminal head**. | **Conceded** | This artifact: frontmatter `failed_rows: ["9","25"]`; gate-table preamble corrected to **nine** manifest rows (1–9); **row 9 restated from the manifest and marked FAILED**; `## Category coverage`, `## Failure diagnosis`, `## Gate outcome` and the row-9 residual rewritten to a **two-row** failure set |
| P1-B | RFC §8.1's backfill — the only route offered to make the **1059** unhashed tier-1 citations byte-verifiable — wrote hash/size/commit/timestamp **into each historical receipt row**, contradicting **I5**, **§10.2**, the **§12.3** guarantee and **N5** in the same document, and reinstating the capability the B.1 board forced out of handle **H2**. | **Conceded** | `docs/v2/i214-evidence-location-rfc.md`: new **§0.5**; **§8.1** backfill rewritten onto an append-only **hash-backfill sidecar** (`manifests/evidence-backfill/<deliverable_id>.<UTC>.jcs`, schema `evidence-hash-backfill/1`); **§3 I5**, **§8.2**, **§10.2**, **§12.2**, **§12.3**, **§14 N5**, **§15 H2** made explicitly consistent. New gate row **30** proves the change mechanically |

**On P1-B the reviewer offered two routes; option 1 was taken, decisively.** The backfill
moves into a separately bound append-only sidecar — the shape **I5 already mandates**
("computed at verification time or recorded in a separate append-only artifact") and the
shape **§10.3** already established for the migration binding index. **No contract is
re-scoped**, so no guarantee the board relied on is weakened and no fresh review debt is
created. Option 2 — re-scoping I5, §10.2, §12.3 and N5 — was rejected: it reopens a
non-negotiable invariant in order to avoid adding one sidecar that the invariant already
asked for. A sidecar can carry the binding because the binding is keyed by **occurrence
identity** `(run_id, slot)`, not by location; nothing about it needs to live on the row.
What does **not** change is the honest residual: the backfilled binding is still weaker
than a capture-time hash, the capture→`C` interval is still unbound for those 1059
citations, and only **#66** reaches capture-time binding.

**On P1-A the reconciliation is mechanical, and it costs this gate a second failed row.**
The manifest declares **nine** `gate_prerequisites` — `G-scope-1`, `G-scope-2`,
`G-verdict-presence-1`, `G-verdict-presence-2`, `G-blocker-closure-1`,
`G-blocker-closure-2`, `G-cardinality-1`, `G-branch-1`, `G-test-1` — and this table now
carries all nine as rows 1–9, each with the manifest's own id and command. Row 9 is
`G-test-1`, whose declared requirement is an exit-0 `bash scripts/verify-all.sh` at the
terminal head. **That is not proven, so the row is FAILED.** It is not reworded down to
what the evidence supports. See **Row 9: why it is FAILED** below for the structural
reason no in-band run can discharge it, and for what the recorded runs do prove.

**What the reviewer credited as already fixed, and which this pass does not regress:**
D.6 honestly failing row 25 with the terminal blocker still open; `Refs #214` as the
disposition of record; the in-lane protocol reference resolving at HEAD (row 29); and the
original per-seat result hash and deep-equality checks (rows 26–27), which still
reproduce.

## §0.7 pass — the AUTHORIZED TERMINAL RE-REVIEW returned `Request changes`; A12 is superseded; rows 9 and 25 are still FAILED

The **one** advisory, non-certifying codex verifier re-review the maintainer authorized
(row 25; `route-readiness.yaml` → `d6_gate.row_25_terminal_re_review_authority`) has run.
Its artifact is `review-board/wave-1-evidence-rfc/R25-codex-verifier.md`, normalized into
this board directory together with `R25-dispatch-intent.yaml`, `R25-dispatch-result.yaml`,
its prompt under `.prompts/` and its raw transcript and stderr under `.raw/`. Every
wrapper-recorded hash in `R25-dispatch-result.yaml` recomputes over the copied bytes.

**Two outcomes came back together, and this gate records both without letting either hide
the other.**

| | Outcome | Effect on this gate |
|---|---|---|
| **Superseded** | The seat's original A12 blocker — the one that has kept row 25 FAILED since the §0.4 pass — is **superseded**, verbatim: "My original A12 blocker is **superseded**. The retraction is complete and internally consistent." It confirmed §4.6 withdraws all three challenged properties, the fast-forward attack is stated explicitly, the 1059-row boundary is carried into §§4.4.1, 8.1, 12.2, 13.2, N12, H8 and H9, and the cutoff-unspecifiability reasoning is **sound** — it searched for an overlooked in-repo ordering witness and found none. | **Recorded, and it does not move row 25.** |
| **`Request changes`, two NEW P1 blockers** | The removal gate was admissible on an all-zero artifact; and rows 30 and 32 of this table did not execute the claims printed in their prerequisite cells, one of which was factually false. | **Row 25 REMAINS FAILED**, per the grant: "A new blocker or `Request changes` leaves row 25 failed." |

| # | New P1 finding | Disposition | Where the fix lives |
|---|---|---|---|
| P1-1 | RFC §12.1 step 5 / §12.1.1 did not mechanically establish complete successful relocated coverage. The admissibility test checked four equalities an artifact declaring nothing at all satisfies — `rows_total: 0`, `rows_checked: 0`, `slots_total: 0`, `slots_checked: 0`, an empty `outcomes` array, all-zero error totals, the current `ref_tip` — so **no receipt row was checked and step 5 admitted the commit that destroys the legacy evidence**. `accepted: false` outcomes with empty errors were also not prohibited. | **Conceded** | `docs/v2/i214-evidence-location-rfc.md`: **§12.1.1** admissibility restated as a **closed ten-conjunct predicate AD1–AD10** (derived totals; unique outcome per cited `(run_id, slot)`; cardinality bound to coverage; every outcome `accepted: true` with empty `errors`; every required condition exactly once; totals reconciled; a non-zero floor; a literal `relocated-only` mode no default-mode run can satisfy; the authoritative publication; and an explicit closure clause). **§12.1 step 5** rewritten to gate on that conjunction by name. New gate row **34** pins it. |
| P1-2 | Gate rows 30 and 32 normalized whole documents and tested only that selected sentence fragments occurred in both revisions. They never extracted or compared the four invariant sections, so a weakening sentence appended to I5, §10.2, the §12.3 row or N5 passed while every searched fragment was retained; and they allowed the closure signatures to occur only in §0.6 revision prose. **Row 30's literal byte-identity claim was also FALSE** — all four surfaces gained the §0.5 sidecar annotations. | **Conceded, both halves** | This artifact: **row 30** now asserts the weaker **true** property (insertion-only since `9bd52d8`, additions pinned by sha256) and tests it by extracting and diffing the surfaces; **row 32** keeps byte-identity, which does hold across `d2739e5`..HEAD, and now proves it by byte comparison; **both** require the closure signatures in the **operative** body with §0 excised. RFC **§0.6**'s restatement of the false claim is corrected in place. Refusals recorded in `post-board-evidence/r25-p1-falsification.txt`. |

**Also recorded, per the seat, and it costs rows 26–27 some of their reach.** Rows 26–27
prove preservation and agreement **between the committed documents** — not that the wrapper
emitted the complete original row. The hash inventory and the preserved files were committed
together, and no independent wrapper-owned attestation binds the pre-copy bytes. Both rows'
prose is corrected so it no longer rounds document agreement up to wrapper-origin or
wrapper-completeness evidence. Closing that gap needs a capture-time wrapper hash, which is a
wrapper change and out of scope for this design-only lane.

**Correcting these findings does NOT pass row 25, and this pass makes no attempt to read it
that way.** The grant authorized **one** seat; that seat is consumed; the grant states that
**no further round is automatically authorized**. Fixing a finding is not having the fix
reviewed. **A further maintainer-authorized seat is required to move row 25.** Row 9 is
independent of all of it and is also still FAILED.

**What the seat confirmed as sound, and this pass therefore leaves alone:** the phantom
`A4-legacy` closure; `E_CONDITION_UNEVALUATED`'s per-context split (it does not launder a
tier-1 non-pass into byte-verified coverage); the tier-1 684/1059 boundary and its placement
at the acceptance predicate; the backfill sidecar's non-mutating design and its honest
"unchanged since `C`" limit; `relocated-only` genuinely disabling tier 1; the row-31 delimiter
repair (contiguous numbering, nine manifest prerequisites reconciled); row 33's
fourteen-ancestor check; and the `G-scope-1` integration-base re-pin, whose excluded-path set
is identical and therefore no weaker.

## Fallback disclosure (v1.8.0, Issue #10)

- **strict-P3 gap preserved.** Only two distinct non-author families (`codex`,
  `glm`) ever occupied review seats. The `gemini`/AGY family was version-gated at
  1.0.8 against a required `>= 1.1.1` certifying gate in every round, under the
  standing maintainer no-AGY-upgrade ruling of 2026-07-17 (reaffirmed 07-18,
  hardened 07-23, never reversed), and no valid `>= 1.1.1` build exists locally.
  The strict-P3 `>= 3`-distinct-non-author-family quorum was therefore
  **structurally infeasible**, not merely unmet. Board outcome is **HELD**.
- **All six seats that ran are receipt-attested — after a correction worth reading.**
  An earlier revision of this gate reported only **three** receipts and disposed the
  three glm seats as a permanent evidence gap. **There was no gap.** Under per-seat
  worktree isolation each seat writes its own `<phase>-dispatch-result.yaml`, and the
  meta-orchestrator's normalization step copied with an `if not tgt.exists()` guard —
  so codex, processed first, won each filename and glm's result files were **silently
  skipped**. The real wrapper-owned glm results were in the seat worktrees the whole
  time. They were merged into the canonical result files; the per-seat intents were
  merged symmetrically (per-seat originals preserved as
  `<phase>-dispatch-intent.<seat>.yaml`, and required, or every merged result entry
  became an `orphan-result` under `--require-complete`); and the inventory now carries
  **six** receipts. Rows 7, 13–15 and 17 gate the corrected state.
- **Why the correction is believable rather than self-certifying.** A merge performed
  by the same actor that wrote the normalization bug proves nothing on its own. Every
  merged glm value was therefore cross-checked against evidence **already committed at
  `3daa350`** — before the merge existed: the wrapper-owned route attestations under
  `.route-attestation/` (producer `dispatch-family-review.sh`) and the committed `.raw`
  captures. `prompt_sha256`, `artifact_sha256` and `ended_at`/`captured_at` agree
  exactly for all three seats, every referenced path is present in `3daa350`, and **no
  codex entry was mutated or dropped**. That is this RFC's own **A11** condition applied
  to its own evidence: compare against a binding the rewriter did not author. Row 17
  gates it.
- **No receipt and no dispatch result was ever hand-authored.** When the glm results
  appeared to be missing, the gap was disclosed rather than filled, because fabricating
  wrapper-owned evidence to turn a verifier green is exactly the receipt→artifact
  laundering this RFC describes. The gap disposition was the right call on the
  information then available; it is retired because better information exists, not
  because the standard moved.
- **Two receipt-attested families is still two.** Six receipts do not make three
  families. The strict-P3 quorum remains structurally infeasible.
- **Caveat preserved by reference, not restated.**
  `manifests/wave-1-evidence-rfc.yaml` →
  `provider_limited_review_exception.caveat_text` is the canonical caveat and is
  unmodified by this gate.
- **Authorization cited by reference.**
  `provider_limited_review_exception.authorization_ref` — maintainer authorization
  2026-07-25 for external transmission of Wave-1 review material to codex/OpenAI
  and glm/NeuralWatt for an ADVISORY board with certification HELD, executed under
  the standing maintainer 2-family ruling of 2026-07-17 recorded at
  `docs/trackers/post-v2.0.1-sequencing-roadmap.md:129`. **No transmission of RFC
  revision 4 is authorized.**
- **Round history.** B.1 @ `bcf3bbe` (2 of 3 countable, both `Request changes`),
  D.2 @ `eee01b3` (2 of 3, split), D.5 @ `0e8146d` (2 of 3, terminal, split).
  Three rounds consumed against a hard ceiling of three; there was no Round 4.
- **Re-adjudication queue.** Two items, both `status: pending`, both
  `priority: blocking` — `ra-gemini-agy-version-gate` and
  `ra-a12-rev4-unreviewed`.

## Gate table

The manifest declares no top-level `watch_item:`, so no row 0 watch-item row is
present (v1.4+ behavior preserved).

**Prerequisite lists, reconciled mechanically (round-2 P1-A).**
`manifests/wave-1-evidence-rfc.yaml` declares **nine** `gate_prerequisites`, and
**rows 1–9 are those nine**, in id order, each carrying the manifest's own `id` and its
declared `verification.command`: `G-scope-1`, `G-scope-2`, `G-verdict-presence-1`,
`G-verdict-presence-2`, `G-blocker-closure-1`, `G-blocker-closure-2`, `G-cardinality-1`,
`G-branch-1`, `G-test-1`. Rows **10–35** are the additional D.6-side prerequisites this
fallback lifecycle requires — rows 25–29 added by correction pass 2, rows 30–31 by
correction pass 3, rows 32–33 by the final pre-review pass, row **34** by the §0.7 pass
that acts on the first authorized terminal re-review's findings, and row **35** by the §0.8
pass that records the SECOND one. **Row 31 gates this reconciliation
mechanically and pins the row total**, so the claim in this paragraph is checked by the table
rather than trusted. Counts and ids are checkable in
both directions:

```
$ grep -c '^  - id: G-' manifests/wave-1-evidence-rfc.yaml
9
$ grep -o '^  - id: G-[a-z0-9-]*' manifests/wave-1-evidence-rfc.yaml
  - id: G-scope-1
  - id: G-scope-2
  - id: G-verdict-presence-1
  - id: G-verdict-presence-2
  - id: G-blocker-closure-1
  - id: G-blocker-closure-2
  - id: G-cardinality-1
  - id: G-branch-1
  - id: G-test-1
```

An earlier revision of this preamble said **eight** and described row 9 as a D.6-side
addition. That was wrong, and it was the cover under which row 9 came to state a weaker
prerequisite than the manifest declares. Both are corrected.

Rows 1–8 and 10–35 were executed locally with `LLM_DEV_VERIFY_LIVE_PROBES` unset. No
`static-inspection` and no `not-run` evidence appears in this table.

**TWO rows are `FAILED`: row 9 (`test`) and row 25 (`blocker-closure`).** Both are real
rows with real reproductions, not placeholders, and either one alone fails this gate.
They are independent: closing one would not close the other. Rows 26–29 exist because
correction pass 2 showed rows 17 and 24 were weaker than they read; rows 30–31 exist
because correction pass 3 required the RFC's backfill contract and this table's own
agreement with the manifest to be mechanically, not merely verbally, checkable. **Rows
32–33 exist because the final pre-review pass has to be checkable on the same terms as the
passes before it** — row 32 pins its three RFC closures against the pre-pass head and
re-proves the four invariants across it, and row 33 pins the whole preserved commit chain
after this branch merged `origin/main`, which is the mechanical form of "a merge, never a
rebase". **Row 34 exists because the §0.7 pass corrected a destructive gate in the RFC and
"prose does not gate" applies to that correction too** — it pins the removal gate's
ten-conjunct admissibility predicate in the operative section and proves the four-equality
formulation an all-zero artifact satisfied is gone. **Rows 30 and 32 were rewritten in the
same pass** because the terminal re-review showed they did not execute the claims printed in
their prerequisite cells, and row 30's claim was false; their correction paragraphs say so
in the rows themselves.

**Rows 32 and 34 were rewritten AGAIN in the §0.8 pass, and row 30's conclusion was narrowed,
because the SECOND authorized re-review broke all three.** It ruled P1-2 **not closed**: the
"operative body" test was everything after the first `## 1. Status and scope`, so it included
§§14–17 and every Appendix and parsed no Markdown structure — its MUT-E moved the four closure
signatures into a fenced block under the Appendices and **row 32 admitted it** — and row 34 pinned
prose by substring, so its MUT-F kept every heading and fragment, appended one
maintainer-exception sentence to AD1, and **row 34 admitted it**. Patching the substring tests was
not an option; both rows now call a committed **structural** predicate,
`post-board-evidence/rfc-structure.py`, whose sha256 each row's Reproduction verifies first, and
row 34 additionally **pins every AD conjunct body by sha256**. Row 30's *claim* was independently
verified TRUE with all four digests recomputed as matching — recorded in the row — and its
*conclusion* is narrowed to what bytes can prove. **Row 35 was added** to hash-bind the second
re-review's normalized evidence and read its verdict and both open P1s out of the artifact. **None
of this moves row 25**, and row 25 says why.

| # | Prerequisite | Result | Evidence class | Reproduction |
|---|--------------|--------|----------------|--------------|
| 1 | G-scope-1 (scope) — design-only discipline holds across the whole lane: the cumulative delta from the **integration base** SHA (`origin/main` at `35c2320`, merged into this branch) touches only the RFC document, this manifest, the board evidence directory, the Phase-E retro and this lane's Ontos closeout log. No product code, no resolver, no ref tooling, no verifier, no receipt schema, no shared tracker, and no evidence file outside this lane's own board directory. **BASE RE-PINNED in the final pre-review pass, and disclosed rather than done quietly.** This row measured its delta from the *wave* base `4e3330cc`. After this lane merged `origin/main` at `35c2320` (PR #262 — a merge, never a rebase), that range contains **63 files belonging to other lanes** (Lane A's route-reliability board, `.gitattributes`, `examples/` fixtures, `scripts/_lib/`), so the row as written **would now FAIL**, while attributing other lanes' work to this one. Re-pinning the base to the integration commit is the fix. **The excluded-path set is byte-identical to the pre-merge form** — the row is neither weaker nor narrower; it measures this lane instead of the whole wave. The wave base is preserved unedited as `route-readiness.yaml` → `base_sha`, which every board prompt cites. The manifest's `G-scope-1` command was changed identically in the same commit, because row 31 requires this cell to carry it verbatim. | PASSED | command-exit-0 | `test -z "$(git diff --name-only 35c23207fd2be2ab44d2d80d538234f4eaeca6fa HEAD -- . ':(exclude)docs/v2/i214-evidence-location-rfc.md' ':(exclude)manifests/wave-1-evidence-rfc.yaml' ':(exclude)review-board/wave-1-evidence-rfc' ':(exclude)docs/retros/wave-1-evidence-rfc-retro.md' ':(exclude)docs/logs/2026-07-26_wave-1-evidence-rfc-closeout.md')"` |
| 2 | G-scope-2 (scope) — the three immutable review targets are all still ancestors of HEAD: `bcf3bbe` (B.1), `eee01b3` (D.2) and `0e8146d` (D.5) were never amended, rebased or force-updated, so every verdict in this board still describes a commit in this branch's history. | PASSED | command-exit-0 | `git merge-base --is-ancestor bcf3bbe4ae80ec48cfcbb73b4de9b723c62f12fc HEAD && git merge-base --is-ancestor eee01b398a28eedbee18a2a2b5edb96b8e2e9626 HEAD && git merge-base --is-ancestor 0e8146d757b16d93950dde7462298abaebc12073 HEAD` |
| 3 | G-verdict-presence-1 (verdict-presence) — the board-outcome record exists and states HELD, and the terminal D.5 verdict artifact is present and F35 verdict-shaped. | PASSED | command-exit-0 | `grep -q 'board_outcome: HELD' review-board/wave-1-evidence-rfc/route-readiness.yaml && bash scripts/llm-dev lint-artifact --family codex review-board/wave-1-evidence-rfc/D.5-codex-verifier.md` |
| 4 | G-verdict-presence-2 (verdict-presence) — the terminal D.5 verdict is preserved verbatim and is NOT laundered into an approval: the codex verifier artifact still ends in `Request changes`, and the board record still declares one open finding at the terminal round. | PASSED | command-exit-0 | `grep -qx 'Request changes' review-board/wave-1-evidence-rfc/D.5-codex-verifier.md && grep -q 'open_findings_at_terminal: 1' review-board/wave-1-evidence-rfc/route-readiness.yaml` |
| 5 | G-blocker-closure-1 (blocker-closure) — **DISPOSITION RECORDED, WHICH IS NOT CLOSURE.** The single P1 open at the terminal round is dispositioned in writing as a post-board correction that preserves the D.5 verdict: the disposition record exists, classifies the finding, and records `d5_verdict_preserved: true` with `round_4_run: false`. This row asserts the disposition exists. It does **not** assert the blocker is closed — see row 25, which states the canonical closure predicate and FAILS. | PASSED | command-exit-0 | `grep -q 'd5_verdict_preserved: true' review-board/wave-1-evidence-rfc/A12-post-board-disposition.md && grep -q 'round_4_run: false' review-board/wave-1-evidence-rfc/A12-post-board-disposition.md && grep -q 'classification: A-in-scope-design-blocker' review-board/wave-1-evidence-rfc/A12-post-board-disposition.md` |
| 6 | G-blocker-closure-2 (blocker-closure) — the A12 correction is mechanically falsifiable, not merely asserted: a four-signature predicate over the RFC text passes at revision 4 and fails against `0e8146d`, the exact blob the D.5 board reviewed. **Scope of this row, stated because the earlier revision leaned on it too hard:** it proves the *author changed the prose in the specific way claimed*. It does **not** independently verify the corrected design, and it is not closure evidence. | PASSED | command-exit-0 | `python3 -c "import re,subprocess as s;n=lambda b:re.sub(r'\s+',' ',b);a=n(open('docs/v2/i214-evidence-location-rfc.md').read());b=n(s.run(['git','show','0e8146d:docs/v2/i214-evidence-location-rfc.md'],capture_output=True,text=True).stdout);N=['### 4.6 Pre-publication origin anchor (new in rev 3)','**already existed in committed history before publication**','the anchor is publisher-unforgeable; against an actor who can rewrite protected history'];P='A12 is a **verification-time history-existence check**';assert all(x not in a for x in N) and P in a;assert all(x in b for x in N) and P not in b;print('a12-scope-retraction: OK')"` |
| 7 | G-cardinality-1 (cardinality) — the lifecycle receipt inventory carries exactly the **six** seats that ran: codex peer/peer/verifier and glm adversarial/alignment/verifier across B.1, D.2 and D.5 — three receipts per family, none claiming strict-P3 candidacy. Six receipts across **two** families is not the three distinct non-author families strict-P3 requires. **Read this row only together with rows 26–27**, which bind those six seats to the wrapper's own byte-preserved per-seat output before the count is credited; counting receipts against a merge bound on three fields was the P1-D defect. | PASSED | count-eq | `test "$(grep -c '^  - run_id:' review-board/wave-1-evidence-rfc/lifecycle-receipts.yaml)" = 6 && test "$(grep -c '^    family: codex$' review-board/wave-1-evidence-rfc/lifecycle-receipts.yaml)" = 3 && test "$(grep -c '^    family: glm$' review-board/wave-1-evidence-rfc/lifecycle-receipts.yaml)" = 3 && ! grep -q 'strict_p3_candidate: true' review-board/wave-1-evidence-rfc/lifecycle-receipts.yaml` |
| 8 | G-branch-1 (branch) — the provider-limited fallback lifecycle verifier exits 0 with status `provider_limited_fallback_complete` (NOT `review_pending`, NOT `strict_p3_review_complete`), and template frontmatter remains consistent. | PASSED | command-exit-0 | `bash scripts/verify-lifecycle.sh manifests/wave-1-evidence-rfc.yaml --mode provider-limited-fallback && bash scripts/verify-frontmatter.sh` |
| 9 | **G-test-1 (test) — the manifest's declared prerequisite, quoted, not paraphrased:** "The full self-conformance suite passes **at the terminal head** with live probes gated off (`LLM_DEV_VERIFY_LIVE_PROBES` unset). This lane adds no fixture of its own (RFC N6), so the suite is exercised as a no-regression gate over a docs-and-evidence delta." Declared command: `bash scripts/verify-all.sh`, `expect: exit-0`. **It is not proven at the terminal head, so this row is FAILED.** An earlier revision marked it PASSED after rewording the prerequisite to a weaker one — exit-0 at `d3fa910` plus a proof that the later delta was markdown-only. That rewording is **withdrawn**: a D.6 row may not declare a prerequisite the manifest does not, and row 25's honest failure does not license a second falsely-passed row. **FAILED here means the declared prerequisite is unproven at the terminal head. It does NOT mean the suite regresses on this delta** — see **Row 9: why it is FAILED**, which records every run, the exit-0 runs among them, and the structural reason no in-band commit can discharge this row. | **FAILED** | no-exit-0-at-terminal-head | `bash scripts/verify-all.sh` — the manifest's command verbatim; `expect: exit-0`, at the terminal head. No completed run satisfies it there. Failure witness (exits 0, so the failure is demonstrated rather than asserted): `test "$(git rev-parse HEAD)" != "$(git rev-parse d3fa910)"` — the newest **exit-0** run recorded in this artifact ran at `d3fa910`, which is **not** HEAD. Every run is in the run table below. |
| 10 | Provider-limited lifecycle status token present — the verifier's own stdout carries the literal `status=provider_limited_fallback_complete`, so the fallback outcome is read from verifier output rather than asserted by this gate. | PASSED | grep-match | `bash scripts/verify-lifecycle.sh manifests/wave-1-evidence-rfc.yaml --mode provider-limited-fallback > "${TMPDIR:-/tmp}/vl-status-i214.log" 2>&1 && grep -qF 'status=provider_limited_fallback_complete' "${TMPDIR:-/tmp}/vl-status-i214.log"` |
| 11 | Strict-P3 mode mechanically refuses this manifest — the hold on certification is enforced by the verifier, not merely asserted in prose. `--mode strict-p3` exits non-zero and emits `status=manifest_valid`, never `strict_p3_review_complete`. | PASSED | command-exit-nonzero | `! bash scripts/verify-lifecycle.sh manifests/wave-1-evidence-rfc.yaml --mode strict-p3` |
| 12 | No receipt claims strict-P3 candidacy — every receipt is categorised `strict_p3_candidate: false` / `provider_limited_fallback: true`, so no receipt can be mistaken for certifying evidence. | PASSED | grep-empty | `! grep -q 'strict_p3_candidate: true' review-board/wave-1-evidence-rfc/lifecycle-receipts.yaml` |
| 13 | B.1 wrapper dispatch bundle is complete for **both** seats — the merged intent and merged result each carry the codex peer and glm adversarial entries, with matching provider/CLI/model, existing artifacts and hash agreement. Before the intents were merged symmetrically this failed with `orphan-result`. | PASSED | command-exit-0 | `bash scripts/verify-family-dispatch.sh --require-complete --intent review-board/wave-1-evidence-rfc/B.1-dispatch-intent.yaml --result review-board/wave-1-evidence-rfc/B.1-dispatch-result.yaml` |
| 14 | D.2 wrapper dispatch bundle is complete for **both** seats — codex (two round-1 captures: the first `failed` and marked `superseded_by_capture_id`, left visible rather than pruned; the second completed and receipt-bound) plus glm alignment. | PASSED | command-exit-0 | `bash scripts/verify-family-dispatch.sh --require-complete --intent review-board/wave-1-evidence-rfc/D.2-dispatch-intent.yaml --result review-board/wave-1-evidence-rfc/D.2-dispatch-result.yaml` |
| 15 | D.5 wrapper dispatch bundle is complete for **both** terminal verifier seats — codex and glm, with matching provider/CLI/model, existing artifacts and hash agreement. | PASSED | command-exit-0 | `bash scripts/verify-family-dispatch.sh --require-complete --intent review-board/wave-1-evidence-rfc/D.5-dispatch-intent.yaml --result review-board/wave-1-evidence-rfc/D.5-dispatch-result.yaml` |
| 16 | gemini/AGY blockage evidence is hash-bound — the on-disk evidence file recomputes to the `blockage_evidence_sha256` declared in `harness_blocked_families[0]`. | PASSED | command-exit-0 | `test "$(shasum -a 256 review-board/wave-1-evidence-rfc/blockage-evidence/gemini-agy-version-gated.txt \| cut -d' ' -f1)" = "bc2244c73df55794ae83c8dc62496f49635890b9ae6ab7e4ab1e3ac88821694f"` |
| 17 | **THREE-FIELD pre-merge cross-check — retained, but NO LONGER the load-bearing binding (see rows 26–27).** The glm normalization correction is independently cross-checked rather than self-certified — every merged glm result entry agrees with the wrapper-owned route attestation committed at `3daa350` (i.e. before the merge existed) on `prompt_sha256`, `artifact_sha256` and `ended_at`/`captured_at`; every codex entry committed at `3daa350` survives the merge unmutated; and glm is still never declared a `harness_blocked_families[]` entry. This is the RFC's own A11 condition applied to its own evidence. | PASSED | command-exit-0 | `python3 -c "import yaml,pathlib,subprocess as s;R=pathlib.Path('review-board/wave-1-evidence-rfc');n=lambda x:(x or '').replace('sha256:','');g=lambda ph:[x for x in yaml.safe_load(open(R/(ph+'-dispatch-result.yaml')))['results'] if x['family']=='glm'][0];a=lambda e:yaml.safe_load(open(R/'.route-attestation'/(e['capture_id']+'.live-probe.yaml')));old=lambda ph:yaml.safe_load(s.run(['git','show','3daa350:review-board/wave-1-evidence-rfc/'+ph+'-dispatch-result.yaml'],capture_output=True,text=True).stdout)['results'];cur=lambda ph:{(x['dispatch_id'],x['capture_id']):x for x in yaml.safe_load(open(R/(ph+'-dispatch-result.yaml')))['results']};P=('B.1','D.2','D.5');assert all(n(g(p)['prompt_sha256'])==n(a(g(p))['prompt_sha256']) and n(g(p)['artifact_sha256'])==n(a(g(p))['artifact_sha256']) and g(p)['ended_at']==a(g(p))['captured_at'] for p in P);assert all(cur(p).get((o['dispatch_id'],o['capture_id']))==o for p in P for o in old(p));print('glm-merge-verified')" && ! grep -qE '^[[:space:]]*- family: glm' manifests/wave-1-evidence-rfc.yaml` |
| 18 | The `historical_receipt_gaps[]` block is **retired** — the manifest declares no gap disposition, because there was no gap. The verifier confirms zero dispositions rather than a `replay-required` one, and the manifest carries the normalization-defect note in its place. | PASSED | command-exit-0 | `bash scripts/verify-historical-receipt-gaps.sh --manifest manifests/wave-1-evidence-rfc.yaml && ! grep -q 'hrg-glm-dispatch-result-not-normalized:' manifests/wave-1-evidence-rfc.yaml && grep -q 'historical_receipt_gaps: RETIRED' manifests/wave-1-evidence-rfc.yaml` |
| 19 | Re-adjudication queue is structurally valid and non-empty — two blocking items, each with an artifact under judgment, a blocked-family ref, an owner, a rerun trigger and an expected rerun command. | PASSED | command-exit-0 | `bash scripts/verify-re-adjudication.sh manifests/wave-1-evidence-rfc.yaml` |
| 20 | The unreviewed-revision-4 obligation is queued rather than waived — the queue carries `ra-a12-rev4-unreviewed` at priority `blocking`, so the post-board correction cannot be mistaken for reviewed work. | PASSED | count-gte | `test "$(grep -c 'ra-a12-rev4-unreviewed' manifests/wave-1-evidence-rfc.yaml)" -ge 1 && grep -q 'externally_reviewed: false' review-board/wave-1-evidence-rfc/A12-post-board-disposition.md` |
| 21 | Merge authority is `recommendation_only` — this gate confers no authority to push, open or merge a PR, tag, release, or close #214. | PASSED | command-exit-0 | `bash scripts/verify-merge-authority.sh --manifest manifests/wave-1-evidence-rfc.yaml` |
| 22 | The deliverable manifest validates against the frozen deliverable-manifest schema at `manifest_version: "2.1.0"`, and every `gate_prerequisites[]` category is in the allowed set. | PASSED | command-exit-0 | `bash scripts/verify-schema.sh --manifest manifests/wave-1-evidence-rfc.yaml && bash scripts/verify-gate-categories.sh --manifest manifests/wave-1-evidence-rfc.yaml` |
| 23 | The Phase E retrospective exists at the manifest's declared `artifacts.retro` path, and the A12 falsification evidence exists at the path Appendix D cites. | PASSED | file-exists | `test -f docs/retros/wave-1-evidence-rfc-retro.md && test -f review-board/wave-1-evidence-rfc/post-board-evidence/a12-scope-retraction-falsification.txt` |
| 24 | Branch hygiene over the **COMMITTED RANGE** — no trailing whitespace and no conflict markers anywhere in `<integration base>..HEAD`, with exactly one explicitly named exemption: `review-board/wave-1-evidence-rfc/.diff.txt`, the verbatim archival capture of the reviewed diff (rewriting its bytes would destroy the evidence — row 28 proves they are unrewritten). An earlier revision used a bare `git diff --check`, which is **vacuous on a clean checkout** and is the defect this row now fixes; the bare form over the committed range exits **2** on that one archival file and on nothing else. **Base re-pinned to `35c2320` in the final pre-review pass, for the reason row 1 records.** Disclosed: this row exits **0 on either base** (checked both), so unlike row 1 the re-pin was not load-bearing here — it is applied for coherence, so the two hygiene/scope rows measure the same range. | PASSED | command-exit-0 | `git diff --check 35c23207fd2be2ab44d2d80d538234f4eaeca6fa..HEAD -- . ':(exclude)review-board/wave-1-evidence-rfc/.diff.txt'` |
| 25 | **G-blocker-closure-canonical (blocker-closure) — the predicate `templates/07-final-approval-gate.md` actually defines: NO OPEN / PRESERVED BLOCKER LINE REMAINS IN ANY CANONICAL VERDICT.** It does not hold. The terminal D.5 codex verifier artifact still ends in `Request changes`, and the board record still declares `open_findings_at_terminal: 1`. Under framework P5 that single evidence-carrying blocker overrides glm's `Concur`. The closure assertion below exits non-zero; the inverse (proving the blocker is still open) exits 0. **This row is FAILED BY DESIGN and must stay FAILED** until a fresh external review closes the finding or the maintainer explicitly overrides the gate semantics on the record. **UPDATE, final pre-review pass — an advisory re-review is now AUTHORIZED, and this row is still FAILED.** The maintainer has authorized **one** advisory, **non-certifying** codex verifier re-review against a freshly pinned PR #260 target, covering the original A12 blocker and the complete post-D.5 RFC delta (precedent **#122 / PR #235**; the grant is quoted verbatim in `A12-post-board-disposition.md` §10 and `route-readiness.yaml` → `d6_gate.row_25_terminal_re_review_authority`). That is the **first of the two routes above being exercised — not its outcome.** Per the grant: a **clean verdict may supersede** the original codex blocker for this row; **`Request changes`, or any new blocker, leaves this row FAILED.** No further round is automatically authorized. **The row is recorded FAILED at this head and stays FAILED until that seat's verdict is on the record**; marking it `PASSED` on the strength of the *authorization* would be the disposition-as-closure defect a third time — permission to be reviewed is not review. **UPDATE, §0.7 pass — THE AUTHORIZED SEAT'S VERDICT IS NOW ON THE RECORD, AND THIS ROW IS STILL FAILED.** The seat ran; its artifact is `review-board/wave-1-evidence-rfc/R25-codex-verifier.md`, with dispatch intent, dispatch result, prompt and raw transcript normalized alongside it. Two facts came back together and neither is allowed to hide the other. **(a) The original A12 blocker is SUPERSEDED** — verbatim: "My original A12 blocker is **superseded**. The retraction is complete and internally consistent." The seat confirmed that §4.6 withdraws all three challenged properties, that the fast-forward attack is stated explicitly, that the 1059-row boundary is carried into §§4.4.1, 8.1, 12.2, 13.2, N12, H8 and H9, and that the cutoff-unspecifiability reasoning is **sound** — it went looking for an overlooked in-repo ordering witness and found none. **(b) The verdict is `Request changes`, with TWO NEW P1 blockers** — the §12.1 removal gate was admissible on an all-zero artifact, and rows 30 and 32 of this very table did not execute the claims printed in their prerequisite cells, one of which (row 30's byte-identity claim) was **factually false**. Per the grant, already quoted in this cell: **"A new blocker or `Request changes` leaves this row FAILED."** So it does. **Both new P1s are corrected in the §0.7 pass, and that does NOT pass this row.** The grant authorized **one** seat and it is consumed, and it states that **no further round is automatically authorized**. Fixing a finding is not having the fix reviewed — this row exists because that distinction was collapsed twice before. **A further maintainer-authorized seat is required to move this row.** Row 9 is independent and also still FAILED. **UPDATE, §0.8 pass — A SECOND AUTHORIZED SEAT RAN, BOTH ASSIGNED P1s CAME BACK OPEN, AND THIS ROW IS STILL FAILED.** The maintainer issued a **second, separate grant on 2026-07-27** — recorded in `docs/logs/2026-07-27_pr260-row25-second-seat-grant-shellcheck-install.md` in the maintainer's own checkout, referenced by name and carried verbatim into `R25B-dispatch-intent.yaml` and `route-readiness.yaml` → `d6_gate.row_25_second_terminal_re_review_authority` — for **one** further advisory, **non-certifying** codex verifier seat, scoped to **only** the two new P1 blockers and the corrections made to them, against the freshly pinned target `3cb660abe32d6b20f8d51f1bbe39f4ad36e51995`, with `seats_authorized: 1`, `certifying: false`, `is_round_4: false`, `further_round_authorized: false`, `row_9_effect: none`, and the original A12 blocker explicitly **out of scope**. The outcome rule was stated before the seat ran: **if either P1 remains open, row 25 stays FAILED.** The seat ran. Its artifact is `review-board/wave-1-evidence-rfc/R25B-codex-verifier.md`, with dispatch intent, dispatch result, prompt and raw transcript normalized alongside it and every wrapper-recorded sha256 recomputing over the copied bytes (row 35). **Verdict: `Request changes`. NEITHER P1 IS CLOSED.** Its continuing-P1 statements, verbatim: **P1-1** — "RFC §12.1 step 5 and §12.1.1 must bind `receipt_source.{path,blob_oid,commit_oid}` to the independently determined complete authoritative receipt corpus for `deliverable_id`, and the gate must derive acceptance from condition results rather than trusting the artifact's `accepted`, `conditions_evaluated`, and empty-error assertions. Otherwise a self-consistent irrelevant artifact admits deletion." **P1-2** — "final-approval row 32 does not establish that closure definitions are operative, because fenced Appendix-only signatures pass. Row 34 repeats the fragment-presence failure mode and admits a direct weakening of AD1. Row 30's insertion/digest calculation is correct, but its 'not weakened' conclusion remains a reviewed semantic judgment rather than the mechanical property the row says is load-bearing." **THE ROW REMAINS FAILED**, and the open-blocker witness below now binds this re-review too. **Two findings came back POSITIVE and are recorded rather than dropped:** row 30's new factual claim was **independently verified TRUE at this head with all four sha256 digests recomputed as matching** (see row 30); and row 32's re-base from `9bd52d8` to `d2739e5` was specifically challenged as a possible tautology, **tested, and CLEARED** as appropriate and disclosed (see row 32). Four brief checks came back **clean**: rows 26–27's corrected wording is honest; `open_findings_at_terminal: 1` honestly preserves the immutable D.5 board count with the two new P1s recorded separately and not netted against the superseded finding; `externally_reviewed: advisory-only` is evidence-supported and correctly not rounded up to strict-P3; and gate integrity held at 34 rows / 32 passing with only rows 9 and 25 failed — with the seat's own caveat kept: **a passing gate total does not cure the class defect in rows 32 and 34**, which is why those two rows are rewritten rather than defended. **Both continuing P1s are fixed in the §0.8 pass, and that CANNOT move this row.** The second grant authorized **one** seat; that seat is **CONSUMED**; and it states that **no further round is automatically authorized**, so a **THIRD seat requires a FRESH maintainer grant that does not exist**. Stated plainly, because it is the fact that governs this row: **this is the FOURTH CONSECUTIVE ROUND in which a review found a real defect in the previous round's fix.** Fixing a finding is not having the fix reviewed. Row 9 is independent and also still FAILED. | **FAILED** | command-exit-nonzero | closure assertion (**exits 1 — the row's failure evidence**): `! grep -qx 'Request changes' review-board/wave-1-evidence-rfc/D.5-codex-verifier.md && ! grep -qx 'Request changes' review-board/wave-1-evidence-rfc/R25-codex-verifier.md && ! grep -qx 'Request changes' review-board/wave-1-evidence-rfc/R25B-codex-verifier.md && grep -q 'open_findings_at_terminal: 0' review-board/wave-1-evidence-rfc/route-readiness.yaml` — and the open-blocker witness (exits 0, so the failure is demonstrated rather than asserted, and it now binds BOTH authorized re-review verdicts and BOTH continuing P1s): `grep -qx 'Request changes' review-board/wave-1-evidence-rfc/D.5-codex-verifier.md && grep -qx 'Request changes' review-board/wave-1-evidence-rfc/R25-codex-verifier.md && grep -qx 'Request changes' review-board/wave-1-evidence-rfc/R25B-codex-verifier.md && grep -qF '**P1-1 is not closed.**' review-board/wave-1-evidence-rfc/R25B-codex-verifier.md && grep -qF '**P1-2 is not closed.**' review-board/wave-1-evidence-rfc/R25B-codex-verifier.md && grep -q 'open_findings_at_terminal: 1' review-board/wave-1-evidence-rfc/route-readiness.yaml && grep -q 'verdict: Request changes' review-board/wave-1-evidence-rfc/route-readiness.yaml && grep -q 'both_p1_blockers_closed: false' review-board/wave-1-evidence-rfc/route-readiness.yaml` |
| 26 | The **original per-seat wrapper output files are committed BYTE-FOR-BYTE and hash-bound** — all six `<phase>-dispatch-result.<seat>.yaml` files recompute to the sha256 recorded in `per-seat-normalization.yaml` → `original_per_seat_dispatch_results[]`. These are the per-seat result files as copied from the read-only seat worktrees with no re-serialization; the canonical merged files are a *derived* view of them. **WHAT THIS ROW DOES NOT PROVE, corrected in the §0.7 pass on the terminal re-review's finding.** The hash inventory in `per-seat-normalization.yaml` and the preserved files were **committed together**, by the same actor, so this row proves the committed files match the committed inventory — **preservation and agreement between committed documents.** There is **no independent wrapper-owned hash or attestation binding the pre-copy bytes**, so this row is **not** evidence of wrapper origin and **not** evidence that the wrapper emitted a complete row. An earlier wording called these "the wrapper's own per-seat results", which rounds document agreement up to wrapper provenance; that is withdrawn. The honest bound: *these bytes have not changed since they were committed, and they agree with the inventory committed beside them.* | PASSED | command-exit-0 | `python3 -c "import yaml,hashlib,pathlib;R=pathlib.Path('review-board/wave-1-evidence-rfc');E=yaml.safe_load(open(R/'per-seat-normalization.yaml'))['original_per_seat_dispatch_results'];assert len(E)==6;B={e['preserved_verbatim_as']:(R/e['preserved_verbatim_as']).read_bytes() for e in E};assert all(hashlib.sha256(B[e['preserved_verbatim_as']]).hexdigest()==e['sha256'] and len(B[e['preserved_verbatim_as']])==e['bytes'] for e in E);print('per-seat-originals-hash-bound:',len(E))"` |
| 27 | The merge is **COMPLETE-RECORD bound, not three-field bound** — for all six seats, **every field of every record** in the byte-preserved per-seat original is deep-equal to its canonical merged counterpart, keyed by `(dispatch_id, capture_id)`: `status`, `started_at`/`ended_at`, `exit_code`, `execution_cli`/`resolved_executable`/`cli_version`, `model_id`/`resolved_model`, `raw_output_path`/`raw_output_hash`, `stderr_path`/`stderr_hash`, the `fallback_attempts[]` sub-record and every route-attestation field — 7 records across 3 phases (D.2 codex carries two captures). And **no canonical record lacks a per-seat preserved counterpart**, so the merge invented nothing. This is strictly stronger than row 17, which compared only three fields — but **it is still an agreement property between two committed documents, and the §0.7 pass corrects the wording that rounded it up.** What this row proves: the canonical merged record and the preserved per-seat record are **field-for-field identical**, in both directions, so the merge neither dropped nor invented a field. What it does **not** prove: that the wrapper **emitted** that complete row. Both documents were committed together with no independent wrapper-owned attestation over the pre-copy bytes, so **completeness relative to what the wrapper actually wrote is not established by rows 26–27** and must not be cited as if it were. An earlier wording said "three agreeing fields cannot prove the wrapper emitted the complete row", implying this row can; it cannot, and that implication is withdrawn. Closing this gap needs a wrapper-side hash recorded **at capture time**, which is a wrapper change and outside this design-only lane. | PASSED | command-exit-0 | `python3 -c "import yaml,pathlib;R=pathlib.Path('review-board/wave-1-evidence-rfc');L=lambda p:yaml.safe_load(open(R/p))['results'];E=yaml.safe_load(open(R/'per-seat-normalization.yaml'))['original_per_seat_dispatch_results'];K=lambda r:(r['dispatch_id'],r['capture_id']);C={p:{K(x):x for x in L(p+'-dispatch-result.yaml')} for p in ('B.1','D.2','D.5')};O={e['preserved_verbatim_as']:(e['phase'],L(e['preserved_verbatim_as'])) for e in E};assert all(K(r) in C[ph] and C[ph][K(r)]==r for ph,rs in O.values() for r in rs),'field-drift-or-missing';S={p:set() for p in C};[S[ph].add(K(r)) for ph,rs in O.values() for r in rs];assert all(S[p]==set(C[p]) for p in C),'canonical record with no per-seat original';N=sum(len(rs) for _,rs in O.values());assert N==7,N;print('complete-record-deep-equal:',N)"` |
| 28 | **The archival capture exempted by row 24 was NOT rewritten** — `review-board/wave-1-evidence-rfc/.diff.txt` is byte-identical (same blob oid) at `3daa350`, where it first entered history, and at HEAD. The whitespace finding is exempted, never "fixed in place". | PASSED | command-exit-0 | `test "$(git rev-parse 3daa350:review-board/wave-1-evidence-rfc/.diff.txt)" = "$(git rev-parse HEAD:review-board/wave-1-evidence-rfc/.diff.txt)"` |
| 29 | **No board artifact cites a protocol path that is absent at HEAD** — the per-seat isolation protocol reference in `route-readiness.yaml` resolves to a path present in the HEAD tree, and its bytes match the recorded sha256. The earlier value named an untracked control-plane file under `docs/v2/handoffs/`, unresolvable for any reader of this branch. | PASSED | command-exit-0 | `python3 -c "import yaml,hashlib,subprocess as s;d=yaml.safe_load(open('review-board/wave-1-evidence-rfc/route-readiness.yaml'))['per_seat_isolation'];p=d['protocol_ref'];assert s.run(['git','cat-file','-e','HEAD:'+p]).returncode==0,'absent at HEAD';assert hashlib.sha256(open(p,'rb').read()).hexdigest()==d['protocol_ref_sha256'],'sha mismatch';print('protocol-ref-resolves-at-HEAD:',p)"` |
| 30 | **The RFC's hash/size backfill no longer writes into a historical receipt, and no invariant was weakened to permit it** (round-2 P1-B; **the CLAIM and the PREDICATE were both corrected in the §0.7 pass — see the correction paragraph below**). A four-part predicate over the RFC text: (a) the append-only **sidecar** signatures are present in the **operative body** (the whole of §0, the revision history, is excised before the check) and absent at `9bd52d8`, the reviewed head — `3. **Append** an entry to a **hash-backfill sidecar**`, `schema: "evidence-hash-backfill/1"`, and "Backfill is therefore **not** a receipt-schema change"; (b) the receipt-writing signatures are absent now and present at `9bd52d8` — `3. Write both into the receipt row as backfilled fields` and "Backfill is a receipt-schema change and is out of scope for this lane"; (c) **the four invariant surfaces changed by INSERTION ONLY since `9bd52d8`** — I5 (§3), §10.2, the §12.3 guarantee row and N5 are **extracted from both revisions by anchor** and diffed character-by-character; every opcode must be `equal` or `insert`, so **no character present at `9bd52d8` was deleted or modified**; each surface must carry **exactly one** inserted run; that run must mention `sidecar`; and the four runs must hash to four **pinned sha256 values**. This is the strongest byte-level property available here: no character present at `9bd52d8` was deleted or modified, and the four additions are fixed exactly. (d) The only two surviving mentions of writing into the receipt row are past-tense concessions, never an instruction. **CORRECTION, §0.7 pass — the claim this row used to print was FALSE, and its predicate could not have caught that.** It asserted that all four invariant statements were **byte-identical** in both revisions. They are not: `git diff 9bd52d8 HEAD` shows the §0.5 pass added the sidecar annotation to **all four** — §3 I5 gained the exhaustive two-artifact clauses, §10.2 the sidecar annotation, the §12.3 guarantee row the backfill annotation, and N5 the sidecar clause. Their invariant *meaning* is preserved; their bytes are not identical, and **a substring-presence test can prove neither byte identity nor semantic non-weakening** — appending a weakening sentence to any of the four while retaining every searched fragment passed the old predicate. Both halves are fixed: the claim is now the weaker **true** insertion-only property, and the predicate extracts and compares the surfaces instead of grepping for fragments. **An earlier meta-orchestrator 'confirmation' of this row used a fragment-presence grep — structurally the same defect. That confirmation was unsound and is cited as corroboration nowhere.** **CORRECTION, §0.8 pass — the CLAIM was verified true and the CONCLUSION was too strong.** The second authorized re-review independently extracted all four surfaces from `9bd52d8` and HEAD, normalized them as this row does, computed character opcodes, found only `equal` plus **exactly one** `insert` per surface, confirmed each inserted run mentions `sidecar`, and **recomputed all four sha256 digests as matching the pins above.** That is recorded here as independently confirmed, not asserted. But it also ruled, correctly, that **"insertion only" is not by itself a semantic non-weakening property** — an appended exception can weaken a prohibition without deleting a character. So this row's earlier conclusion, that the structural fact *proves* the invariants were not re-scoped, is **withdrawn**: the insertion-only property and the four pinned digests are **true evidence about bytes**, and the step from those four pinned strings to "no invariant was re-scoped" is a **reviewed human reading**, not a mechanical proof. The predicate is unchanged and still correct; only the claim it is cited for is narrowed. Refusal evidence: `review-board/wave-1-evidence-rfc/post-board-evidence/r25-p1-falsification.txt`; the §0.8 verification and this narrowing: `review-board/wave-1-evidence-rfc/post-board-evidence/r25b-p1-falsification.txt`. | PASSED | command-exit-0 | `python3 -c "import re,difflib,hashlib,subprocess as s;Q=chr(34);P=chr(124);N=chr(10);R='docs/v2/i214-evidence-location-rfc.md';n=lambda x:re.sub(r'\s+',' ',x).strip();a=open(R).read();b=s.run(['git','show','9bd52d8:'+R],capture_output=True,text=True).stdout;sub=lambda t,x,y:t[t.index(x):t.index(y,t.index(x)+len(x))];SP=[('**Preserved invariants (non-negotiable).**',N+N),('### 10.2 ',N+'### '),('- **N5.**',N+'- **N6')];SUR=lambda t:[sub(t,x,y) for x,y in SP]+[[l for l in t.splitlines() if l.startswith(P+' No receipt is rewritten')][0]];PIN=['87fbada9010f22fafe44f09025bda22b6f2800512d15a5f8dec719fd491aeec7','b72e316b45df0b2a80a82f74a7904acc63b963b89e2680c21e027a36e263877b','4a5041b543f030695ee4429df5a0f3889fca973f77914cee1d0e1154e8636fc0','bb277d768ca9bdfa4379e86cea1ad8969f8d1ccca5dc27c2cb6148aba20220a0'];opv=n(a[a.index(N+'## 1. Status and scope'):]);NEW=['3. **Append** an entry to a **hash-backfill sidecar**','schema: '+Q+'evidence-hash-backfill/1'+Q,'Backfill is therefore **not** a receipt-schema change'];OLD=['3. Write both into the receipt row as backfilled fields','Backfill is a **receipt-schema change and is out of scope for this lane** (N1, N6)'];assert all(x in opv for x in NEW) and all(x not in n(b) for x in NEW),'sidecar-signatures-must-be-OPERATIVE-and-new';assert all(x not in n(a) for x in OLD) and all(x in n(b) for x in OLD),'receipt-write-signatures';assert 'round-2 maintainer falsification re-review' in n(a),'pass-marker';X=SUR(a);Y=SUR(b);D=[difflib.SequenceMatcher(None,n(Y[i]),n(X[i]),autojunk=False).get_opcodes() for i in range(4)];I=[[n(X[i])[o[3]:o[4]] for o in D[i] if o[0]=='insert'] for i in range(4)];assert all(o[0] in ('equal','insert') for d in D for o in d),'a surface DELETED or MODIFIED text present at 9bd52d8';assert all(len(v)==1 and 'sidecar' in v[0] for v in I),'surface additions are not exactly one sidecar annotation each: '+repr(I);assert [hashlib.sha256(v[0].encode()).hexdigest() for v in I]==PIN,'a surface carries text beyond its enumerated annotation: '+repr(I);assert n(a).count('into the receipt row')==2 and 'said '+Q+'write both into the receipt row as backfilled fields' in n(a) and 'it wrote into the receipt row and so violated I5' in n(a),'residual-mentions-must-be-past-tense-concessions';print('i5-surfaces-insert-only-since-9bd52d8: 4 surfaces, 0 deletions, 0 modifications, 4 sha256-pinned annotations')"` |
| 31 | **The manifest's prerequisite list and this gate table are MECHANICALLY reconciled, not reconciled in prose** (round-2 P1-A). The predicate reads `gate_prerequisites[]` out of the manifest and rows 1–9 out of this table's own markdown, then asserts: the manifest declares exactly **9** prerequisites; row numbering is contiguous from 1 with no gaps; and for each `i` in 1–9, row `i`'s Prerequisite cell contains the manifest's `id` **and** row `i`'s Reproduction cell contains the manifest's declared `verification.command` **verbatim** after whitespace normalization. This is the row that makes P1-A non-recurrable: the earlier defect was a preamble claiming "eight … verbatim" over a table whose ninth row stated a different prerequisite, and **prose cannot catch that — a diff of the two lists can.** **TWO defects in this row's own predicate, found and fixed in the final pre-review pass, and disclosed because a self-checking row that cannot see the whole table is worse than no row.** (i) It sectioned the table by splitting on the bare strings `## Gate table` / `## Category coverage`, **both of which occur inside this very reproduction cell** — so the section ended mid-way through this row and **every row after it was invisible** to the contiguity check. Rows 32–33 would have been added unchecked. The split is now anchored at a line start (`chr(10)` prefix), which the in-cell occurrences cannot match. (ii) The predicate never pinned the row **total**, so `route-readiness.yaml` → `d6_gate.rows_total` had silently drifted to `30`/`28` while the table carried 31 rows. An `assert len(c)==34` is added, and the mirror is corrected; the count is now mechanically pinned in the artifact that owns it. **Re-pinned from 33 to 34 in the §0.7 pass, when row 34 was added** — which is this row working as designed: a new row cannot be added without the total being updated here and in `route-readiness.yaml`. | PASSED | command-exit-0 | `python3 -c "import yaml,re;P=chr(124);B=chr(92);N=chr(10);n=lambda s:re.sub(r'\s+',' ',s).strip();m=yaml.safe_load(open('manifests/wave-1-evidence-rfc.yaml'))['gate_prerequisites'];t=open('review-board/wave-1-evidence-rfc/final-approval.md').read();sec=t.split(N+'## Gate table')[1].split(N+'## Category coverage')[0];rows=[l.strip() for l in sec.splitlines() if l.strip().startswith(P) and l.strip().strip(P).split(P)[0].strip().isdigit()];c=[l.split(P) for l in rows];assert [x[1].strip() for x in c]==[str(i) for i in range(1,len(c)+1)],'row numbering not contiguous from 1';assert len(m)==9,len(m);assert all(m[i]['id'] in n(c[i][2]) and n(m[i]['verification']['command']) in n(c[i][5]).replace(B+P,P) for i in range(9)),'rows 1-9 do not carry the manifest ids+commands';assert len(c)==35,len(c);print('manifest-d6-prereq-reconciled: 9 of 9; rows total',len(c))"` |
| 32 | **The final pre-review pass's three RFC closures are DEFINED IN THE SECTIONS THAT MUST DEFINE THEM, are distinguishable from the pre-pass head `d2739e5`, and moved no invariant** (§0.6; **predicate REPLACED in the §0.8 pass — it no longer greps**). **CORRECTION, §0.8 pass — the second authorized re-review broke this row's predicate, and patching the substring test was not an option.** Its MUT-E removed the four closure signatures from every pre-Appendix operative definition and appended them **only inside a fenced `text` block under the Appendices**; the literal §0.7 predicate returned `ADMITTED`, and the invariant byte comparisons still passed. The cause: "operative" was defined as *everything after the first `## 1. Status and scope`*, which **includes §§14–17 and every Appendix**, and the predicate parsed no Markdown structure at all — not fences, not comments, not headings, not the section a signature is defined in. The seat's deeper point is the one this row now acts on: **patching a substring predicate keeps failing this way.** So the predicate is replaced by a committed structural one, `post-board-evidence/rfc-structure.py`, and this row's Reproduction **pins that script by sha256** before running it, so the row is bound to the exact predicate bytes it prints. What it now tests: (a) the RFC is parsed into a real section tree that is **fence-aware** (a ``` or `~~~` block is not prose, and a `#` line inside one is not a heading) and **comment-stripped** (an `<!-- … -->` region is not prose); (b) each closure signature must appear in **the OWN prose of the specific section that defines it** — `**A3-sidecar**` in §8.1, `E_CONDITION_UNEVALUATED` in **both** §8.2 and §12.1.1, and both the schema id `evidence-relocated-only-verification/1` and the path `manifests/evidence-relocated-only/<deliverable_id>.<UTC>.jcs` in §12.1.1 — and must **also** lie in an operative region defined **structurally** as the subtrees of top-level §§1–13, so §0, §§14–17 and every Appendix are genuinely excluded rather than approximately excluded by one string index; (c) every signature is **absent at `d2739e5`**; (d) the phantom step-5 sentence `5. A3-legacy and A4-legacy then become mandatory-and-evaluable` is absent now and present at `d2739e5`; (e) the four invariant surfaces — I5 (§3), §10.2, the §12.3 guarantee row and N5 — are extracted by anchor from both revisions and compared **byte-for-byte**. **The `9bd52d8`→`d2739e5` re-base was challenged as a tautology, tested, and CLEARED.** The re-review was specifically directed to check whether byte-identity became true only because the base moved past the commit that changed the bytes. It checked and cleared it: `d2739e5` is **after** the sidecar changes row 30 separately measures from `9bd52d8`, the claim this row makes is the narrower "the later §0.6 closure pass moved none of those invariants", and the row no longer claims the broader thing. **Non-vacuity:** MUT-E and three further mutants (MUT-G, an HTML comment; MUT-I, the conjunct list moved to a new §12.1.2; MUT-J, `E_CONDITION_UNEVALUATED` defined in §17 instead of the §8.2 taxonomy) are constructed and run against BOTH the literal §0.7 predicate — read out of this file's own blob at `3cb660a` and run through bash, not paraphrased — and this one, in `review-board/wave-1-evidence-rfc/post-board-evidence/r25b-p1-falsification.txt`. The old predicate ADMITTED all four; this one REFUSES MUT-E, MUT-G and MUT-J, and row 34 refuses MUT-I. MUT-F is correctly still admitted **here** — it touches no signature and no invariant surface — and is row 34's to refuse. | PASSED | command-exit-0 | `python3 -c "import hashlib;p='review-board/wave-1-evidence-rfc/post-board-evidence/rfc-structure.py';d=hashlib.sha256(open(p,'rb').read()).hexdigest();assert d=='b2380d255eda97527e4260ba5b35f1739b7798d2c74bada6616cfe5172089c18','the structural predicate this row prints has been EDITED: '+d" && python3 review-board/wave-1-evidence-rfc/post-board-evidence/rfc-structure.py row32` |
| 33 | **The `origin/main` update was a MERGE, not a rewrite — all thirteen prior lane commits plus the integration commit are ancestors of HEAD.** Row 2 pins only the three immutable *review* targets; this row pins the **whole preserved chain** the lane is required to keep: `bcf3bbe`, `eee01b3`, `0e8146d`, `3daa350`, `132aa73`, `56a32b2`, `869d001`, `3d6d9be`, `58412e3`, `d3fa910`, `64c8bc6`, `9bd52d8`, `d2739e5`, `35c2320` (`origin/main` at PR #262), **and — added in the §0.8 pass, additively and disclosed — `02c3540` (the §0.7 integration commit), `eab95d1` (its `origin/main` merge) and `3cb660a` (the target the SECOND authorized re-review pinned)**. **Seventeen** ancestor assertions, all of which must hold. The expected count moved 14 → 17 because this pass adds a commit to the chain and pinning the reviewed target is the point of the row; nothing was removed. This is the mechanical form of "additive commits only; never amend, rebase or force-update", and it is the row that would catch a merge having silently become a rebase. | PASSED | command-exit-0 | `python3 -c "import subprocess as s;C='bcf3bbe eee01b3 0e8146d 3daa350 132aa73 56a32b2 869d001 3d6d9be 58412e3 d3fa910 64c8bc6 9bd52d8 d2739e5 35c23207fd2be2ab44d2d80d538234f4eaeca6fa 02c3540 eab95d1 3cb660abe32d6b20f8d51f1bbe39f4ad36e51995'.split();assert all(s.run(['git','merge-base','--is-ancestor',c,'HEAD']).returncode==0 for c in C),'non-ancestor';print('all-preserved-ancestors:',len(C))"` |
| 34 | **The removal gate's admissibility test is a CLOSED THIRTEEN-CONJUNCT PREDICATE in the RFC text, each conjunct PINNED BY SHA256, and the four-equality formulation it replaces is gone** (§0.7 P1-1, extended by §0.8). **CORRECTION, §0.8 pass — this row was largely CEREMONIAL and the re-review proved it.** Its MUT-F retained every `AD` heading and every phrase this row searched for, and appended one sentence to AD1 — "However, a maintainer exception MAY substitute artifact-declared totals." — and **row 34 ADMITTED it.** A fragment grep pins nothing: it detects the *disappearance* of named bullets and selected phrases and cannot detect a **weakening sentence that retains its fragments**. The predicate is therefore replaced by the committed structural one, `post-board-evidence/rfc-structure.py`, whose sha256 this row's Reproduction verifies before running it. What it now tests, all of it a property of the **document**: (a) §12.1.1 defines `AD1`…`AD13` — thirteen, after the §0.8 pass added AD11–AD13 — **as structural list items inside §12.1.1's own fence-free, comment-free prose**, exactly once each, in order, with each `**ADk — ` marker occurring exactly once in the whole document; (b) **each conjunct's whitespace-normalized body hashes to a pinned sha256** — thirteen pins, plus one for the closure paragraph and one for §12.1's step-5 list item — so **any** edit to a conjunct, including a pure append that retains every fragment, changes a digest and is REFUSED; (c) a **second, deliberately non-load-bearing layer** rejects escape-hatch vocabulary (`MAY substitute`, `maintainer exception`, `unless`, `waive`, `need not`, …) in any conjunct, the closure clause or step 5, so the refusal reason is legible rather than just "a digest moved" — the digests run **first**, and MUT-F is refused by the digest; (d) §12.1.1 states each required property, now including the three §0.8 ones — the corpus is determined by the **gate** and never selected by the artifact (AD11), acceptance is **derived** from per-condition results and never read off the artifact (AD12), and every result carries a **proof the gate recomputes** (AD13); (e) the pre-fix sentence `Step 5 is admissible **only** when` is absent now and present at `02c3540`; (f) step 5 gates on the **thirteen** conjuncts **by name** and carries all four non-gating clauses, including the two §0.8 added — an artifact self-consistent over a corpus **it** selected does not gate, and an outcome that names conditions without carrying their results does not gate. **What this row still does NOT claim, and the §0.8 pass sharpens rather than softens it.** It proves the RFC *states* these conditions; it proves **no implementation enforces them**, because this lane ships no resolver, no CLI and no verification mode (N1, N2, N6) — and §12.1.1 now says that in the document too, because the re-review was right that the closure clause is a **requirement, not a mechanism**, in a design-only lane. A sha256 pin also proves only that the reviewed bytes **did not move**: it refuses a strengthening edit exactly as it refuses a weakening one, and a legitimate future edit must re-pin and be re-reviewed. There is no mechanical test here for "this prose is not semantically weaker". **Non-vacuity:** MUT-F, MUT-E, MUT-G, MUT-H (AD11 deleted, every other conjunct and fragment retained) and MUT-I (the whole conjunct list moved out of §12.1.1 into a new §12.1.2) are constructed and run against both the literal §0.7 predicate at `3cb660a` and this one in `review-board/wave-1-evidence-rfc/post-board-evidence/r25b-p1-falsification.txt`; the old predicate ADMITTED MUT-E, MUT-F, MUT-G and MUT-I, and this one REFUSES all five. The AD1–AD13 conditions themselves are falsified against constructed artifacts — including the re-review's attacker-selected-source counterexample and an all-names-no-results outcome — in the same file, via `post-board-evidence/ad13-admissibility-harness.py`. | PASSED | command-exit-0 | `python3 -c "import hashlib;p='review-board/wave-1-evidence-rfc/post-board-evidence/rfc-structure.py';d=hashlib.sha256(open(p,'rb').read()).hexdigest();assert d=='b2380d255eda97527e4260ba5b35f1739b7798d2c74bada6616cfe5172089c18','the structural predicate this row prints has been EDITED: '+d" && python3 review-board/wave-1-evidence-rfc/post-board-evidence/rfc-structure.py row34` |
| 35 | **The SECOND authorized terminal re-review's evidence is NORMALIZED AND HASH-BOUND, and its verdict and both open P1s are read from the artifact rather than from prose** (§0.8). Six files were copied from the read-only seat worktree `wt-seat-d-r25b-codex` with no re-serialization — `R25B-codex-verifier.md`, `R25B-dispatch-intent.yaml`, `R25B-dispatch-result.yaml`, `prompts/R25B-codex-verifier.prompt.md`, `.prompts/<capture_id>.md` and the `.raw/` raw and stderr captures — and this row **recomputes, at the canonical location, every sha256 the WRAPPER recorded in `R25B-dispatch-result.yaml`**: `artifact_sha256`, `prompt_sha256`, `stdin_sha256`, `raw_output_hash` and `stderr_hash`. It then requires the artifact to carry a bare `Request changes` verdict line and **both** literal continuing-P1 sentences, and requires the declared `prompt_path` of the intent and the declared paths of the result to **resolve at HEAD**. **What this row proves and does not prove — the same honest bound rows 26–27 carry.** It proves the copied bytes agree with the hashes the wrapper's own result file records, and that the paths that file declares exist. It does **not** establish wrapper origin independently: the result file and the copies were committed together by the same actor, and closing that gap needs a wrapper-side attestation recorded **at capture time**, which is a wrapper change and outside this design-only lane. **This row is not evidence that row 25 may move.** It is evidence that the artifact keeping row 25 FAILED is present, unaltered relative to its own dispatch record, and says what row 25 quotes it as saying. | PASSED | command-exit-0 | `python3 -c "import yaml,hashlib,pathlib;R=pathlib.Path('review-board/wave-1-evidence-rfc');r=yaml.safe_load(open(R/'R25B-dispatch-result.yaml'))['results'][0];h=lambda p:'sha256:'+hashlib.sha256((R.parent.parent/p).read_bytes()).hexdigest();assert h(r['artifact_path'])==r['artifact_sha256'],'artifact';assert h(r['prompt_path'])==r['prompt_sha256'],'prompt';assert h(r['stdin_path'])==r['stdin_sha256'],'stdin';assert h(r['raw_output_path'])==r['raw_output_hash'],'raw';assert h(r['stderr_path'])==r['stderr_hash'],'stderr';i=yaml.safe_load(open(R/'R25B-dispatch-intent.yaml'))['dispatches'][0];assert (R.parent.parent/i['prompt_path']).is_file(),'intent prompt_path missing';a=(R/'R25B-codex-verifier.md').read_text();assert a.rstrip().endswith('Request changes'),'verdict';assert '**P1-1 is not closed.**' in a and '**P1-2 is not closed.**' in a,'both P1s must be recorded OPEN';print('r25b-evidence-hash-bound: 5 wrapper hashes recomputed, verdict Request changes, both P1s open')"` |

## Category coverage

| Category | Rows | Category result |
|----------|------|-----------------|
| test | **9** | **FAILED** — the manifest's `G-test-1` requires exit-0 `verify-all` at the terminal head; no completed run covers it. This category has exactly one prerequisite, so the category fails outright. |
| scope | 1, 2 | passed |
| cardinality | 7, 12, 20 | passed |
| verdict-presence | 3, 4, 13, 14, 15 | passed |
| blocker-closure | 5, 6, **25** | **FAILED** — row 25, the canonical predicate, does not hold. Rows 5 and 6 record disposition and falsifiability, which are not closure. |
| branch | 8, 24 | passed |
| fallback disclosure (v1.8.0) | 10, 11, 16, 17, 18, 19, 21 | passed |
| manifest / artifact integrity | 22, 23, **31** | passed |
| evidence-provenance binding (added post-board) | 26, 27, 28, 29, 30 | passed |
| correction-pass integrity (added in the final pre-review pass; rows 32/34 REBUILT structurally in the §0.8 pass) | 32, 33 | passed |
| removal-gate integrity (added in the §0.7 pass; extended to AD1–AD13 in the §0.8 pass) | **34** | passed |
| re-review evidence binding (added in the §0.8 pass) | **35** | passed |

**Category coverage is satisfied and TWO of the six mandatory categories fail.** All six
mandatory categories carry at least one prerequisite, as the template requires — coverage
is a *structural* requirement on the table and it is met. The template also requires each
prerequisite to be "reproducibly yes — one no fails the gate. Do not round up." **Rows 9
and 25 are both a no**, so `test` and `blocker-closure` both fail. Coverage is not a
substitute for the rows passing, and a category with a single prerequisite has no
surviving row to fall back on.

**An earlier revision recorded `test | 9 | passed`.** It did so on a rewritten,
weaker prerequisite. That is corrected: the category is only as strong as the manifest's
declared requirement, and this table now reports it failing.

The manifest declares no `cardinality_assertions[]` block; rows 7, 12 and 20 are
the D.6-side cardinality prerequisites and are counted directly from the receipt
inventory, the manifest, and the post-board disposition record.

## Rows deliberately NOT present

- **No strict-P3 receipts row.** The canonical row that `verify-d6-gate.sh
  --strict-p3` matches by exact Prerequisite text (v1.6+, issue #5) is absent by
  design. This lifecycle runs in provider-limited fallback mode and cannot carry
  that row honestly, so it is omitted rather than written with borrowed evidence.
  Consequently this artifact must be validated with
  `bash scripts/verify-d6-gate.sh review-board/wave-1-evidence-rfc/final-approval.md`
  and **not** with `--strict-p3`.
- **No `Advisory falsification blockers resolved` row.** The v2.1.0 advisory
  falsification loop (V2-I127) is a strict-P3 closure prerequisite. No post-board
  advisory falsification *stage* was run for this deliverable and none is claimed.
  Row 6's predicate is a targeted A12 retraction check authored for this lane; it
  is deliberately **not** presented as the V2-I127 stage, and inventing that row
  would assert an unrun stage.
- **No `verify-artifact-paths.sh` row.** That verifier requires a `<phase>`
  placeholder in `artifacts.canonical_verdict`, and this lane's canonical verdict
  is a single board-level `route-readiness.yaml` with no per-phase form. The
  verifier exits 1 on this manifest for that structural reason. That is the honest
  state; it is recorded here rather than worked around by inventing a per-phase
  canonical-verdict path that no seat produced. (The same shape passed Lane A's
  D.6, which likewise carries no such row.)
- **No `verify-gate-commands.sh` row.** It executes every declared gate command,
  including row 9's `verify-all.sh`, so as a D.6 row it would nest a multi-minute
  suite inside a gate. Each non-`test` gate command was instead executed
  individually and appears as its own row above.
- **No `historical_receipt_gaps` disposition row.** An earlier revision of this gate
  carried one, asserting `replay-required` for the glm seats. It is retired: there was
  no gap, only a normalization filename collision. Row 18 now asserts the block is
  **absent** and that the manifest carries the normalization-defect note in its place —
  a retired disposition is verified as retired, not silently dropped.
- **No F37 parallelism-attestation row.** The seats provably overlapped in all three
  rounds (see Verifier output notes), but no `dispatch_batch_id` exists, so the
  mechanical attestation cannot be claimed. The overlap is reported as a measurement
  rather than gated as an attestation.
- **No self-receipting rows (G-self-receipt-1..5).** The receipt inventory is
  `schema_version: 2` and declares no `orchestrator_artifacts[]`, so the v1.9.5
  framework-slice self-receipting rows do not apply.

## Verifier output notes

`verify-lifecycle.sh --mode provider-limited-fallback` exits 0 and emits three
advisory info lines:

```
  ↳ F37-info: phase='B.1' sibling receipts have no dispatch_batch_id / sequential_dispatch_caveat (manifest_version='2.1.0'; advisory under strict-P3 for v1.7.0+)
  ↳ F37-info: phase='D.2' sibling receipts have no dispatch_batch_id / sequential_dispatch_caveat (manifest_version='2.1.0'; advisory under strict-P3 for v1.7.0+)
  ↳ F37-info: phase='D.5' sibling receipts have no dispatch_batch_id / sequential_dispatch_caveat (manifest_version='2.1.0'; advisory under strict-P3 for v1.7.0+)
verify-lifecycle: status=provider_limited_fallback_complete
```

All three are advisory under strict-P3 for v1.7.0+ and none changes the exit
status. They are honest: the wrapper recorded **no** `dispatch_batch_id` for any
phase, and no receipt carries a `sequential_dispatch_caveat`, so the **mechanical**
parallelism attestation is absent.

**Correction to an earlier revision of this gate.** It stated that no F37 lines
appeared "because no phase has more than one receipt-bearing engineering seat" and
that "concurrency is therefore not claimed for any round." Both statements were
artefacts of the three-receipt undercount and are now wrong. With all six seats
receipt-attested, every phase has two sibling receipts, and the seats **did
demonstrably overlap** in all three rounds — computed from wrapper-owned timestamps:

| Phase | codex window | glm window | Overlap |
|---|---|---|---|
| B.1 | 02:43:01–02:44:47Z | 02:43:09–02:45:58Z | **98 s** |
| D.2 | 03:41:38–03:45:00Z | 03:36:54–03:43:14Z | **96 s** |
| D.5 | 04:35:25–04:37:22Z | 04:35:34–04:38:13Z | **108 s** |

So concurrency is **factually true and demonstrable**, but it is **not mechanically
attested**, because no `dispatch_batch_id` exists to bind the siblings into one wave.
This gate therefore records the overlap as a measurement and does **not** claim the
F37 attestation. Establishing it required hand-comparing wrapper timestamps — the same
gap Lane A recorded, and further concrete input for #246.

## Row 9: why it is FAILED, and every `verify-all` run

**The failure is structural, and it is not about the delta.** The manifest declares
`G-test-1` as an exit-0 `bash scripts/verify-all.sh` **at the terminal head**. No
completed run satisfies that, and — stated plainly rather than discovered later — **no
run recorded in this branch ever can**: recording a run requires a commit, and that
commit becomes the new terminal head, one commit ahead of the run it records. The
newest recorded run is therefore always one commit behind HEAD, by construction. There
are exactly three honest responses to that, and only the third is available here:

1. Reword the prerequisite down to what a recorded run can prove. **This is what the
   earlier revision did, and it is withdrawn** — a D.6 row may not declare a weaker
   prerequisite than the manifest it reports against. That was round-2 P1-A.
2. Have the maintainer run `bash scripts/verify-all.sh` at the published head and record
   the result outside this branch. **Available to the maintainer, not to the
   orchestrator**, and not claimable here.
3. **Mark the row FAILED and say exactly what is and is not proven.** Taken.

**What FAILED does and does not assert.** It asserts the manifest's prerequisite is
unproven at the terminal head. It does **not** assert that the suite fails on this
delta — the evidence below is that it does not: the suite reached exit 0 at the commit
carrying every substantive change in this lane, with zero `FAIL` lines, and the delta
after that commit is markdown only, with nothing under `scripts/` touched in the entire
lane. Those facts are recorded as evidence, and they are no longer laundered into a
`PASSED`. A maintainer looking for the one action that discharges this row wants option 2
above.

**Flake disclosure (host load, not the delta).** `bash scripts/verify-all.sh`
was run **ten** times across this lane — five during the original closeout, four in
correction pass 2, and one in correction pass 3. **All ten are disclosed**, including the
five that failed and the one that never finished. Every failure was in one fixture —
`dispatch-timeout-fixture.sh` — and in no other.

| Run | Tree | 1-min load | Exit | Result |
|---|---|---|---|---|
| 1 | pre-commit working tree | 13.40 | **1** | `verify-all: FAILED: dispatch-timeout-fixture.sh` — case A (`FAIL A grandchild survived`, `FAIL A result/diagnostic assertions`) |
| 2 | pre-commit working tree | ~6.9 | **0** | `verify-all: PASSED (skipped: verify-shellcheck.sh model-routing-neuralwatt-opencode-live-probe.py)` |
| 3 | committed `132aa73` | 25.77 | **1** | same fixture, cases A + E (`FAIL E helper-signal: rc=1 (want 143)`) |
| 4 | committed `132aa73` | ~10.8 | **0** | `verify-all: PASSED (skipped: verify-shellcheck.sh model-routing-neuralwatt-opencode-live-probe.py)` |
| 5 | committed `3d6d9be` | ~7.8 | **0** | `verify-all: PASSED`, same two skips — `dispatch-timeout-fixture: PASS` on the first attempt |
| 6 | working tree of the correction pass | 17.59 | **n/a — no verdict** | **ABORTED by the orchestrator's own 10-minute tool timeout, not by the suite.** It had reached `pre-a-schema-gating-fixture` (all PASS to that point) when it was killed. Recorded as an incomplete run: it is **not** counted as a pass and **not** counted as a failure. |
| 7 | committed `d3fa910` (correction) | 10.55 → 18.71 | **1** | `verify-all: FAILED: dispatch-timeout-fixture.sh` — case **E** only (`FAIL E helper-signal: rc=143 (want 143) survivor=YES marker=no`). Every other check in the suite passed. |
| 8 | committed `d3fa910` (carries every substantive change) | 16.20 → 14.47 | **0** | `verify-all: PASSED (skipped: verify-shellcheck.sh model-routing-neuralwatt-opencode-live-probe.py)` — `dispatch-timeout-fixture: PASS`, and **zero** `FAIL` lines anywhere in the run. **This is row 9's evidence.** |
| 9 | committed `64c8bc6` | 19.72 → 46.65 (peak **52.27**) | **1** | same fixture, case **E**, with the named cause printed: `os.killpg(pgid, signal.SIGKILL)` → `PermissionError: [Errno 1] Operation not permitted` → `FAIL E helper-signal: rc=1 (want 143) survivor=no marker=no`. One assertion; everything else in the suite passed. Load was **higher than the 40.13** at which this same cause was first captured during closeout. |
| 10 | committed `d8b0280` (correction pass 3; **clean tree, run SOLO**) | **9.54** → 45.18 | **1** | **The quietest start of any run in this lane, and it still failed.** Deliberately deferred: the run waited through **31 load polls** (host between 19 and 72, driven by another session on the same machine) until the 1-minute average fell to **9.54**, then ran alone against a clean tree (`TREE_DIRTY=0`). Duration 20:45:45Z→21:02:24Z (**16m 39s**). Exit **1** with exactly **3 `FAIL` lines**, all in `dispatch-timeout-fixture.sh`: `FAIL A grandchild survived`, `FAIL A result/diagnostic assertions`, and `FAIL E helper-signal: rc=1 (want 143) survivor=YES marker=no` — the same `os.killpg(pgid, signal.SIGKILL)` → `PermissionError: [Errno 1] Operation not permitted` cause, printed again. Load had climbed to **45.18** by the end. Every other check in the suite passed. |

**Two further standalone reproductions of the fixture during the correction pass, both
disclosed:**

| Standalone | 1-min load | Exit | Failing case | Diagnostic |
|---|---|---|---|---|
| A | 17.32 → 19.14 | **1** | **E** | `PermissionError: [Errno 1] Operation not permitted` from `os.killpg` in `scripts/_lib/process_timeout.py` — the named host process-signalling condition |
| B | ~15.2 → 15.21 | **1** | **A** (case **E** PASSED this time) | different case, same fixture, same run of the same code |

Standalone B is the most informative result of the three failures: **the failing case
moved** between two back-to-back runs of identical code on the same tree. A deterministic
regression does not migrate between assertions; a contention-sensitive deadline does. Run
8 then passed the whole suite with zero failures at the same commit. Taken together, the
diagnosis is host contention, not this delta — and the delta remains markdown and YAML
under `docs/`, `manifests/` and `review-board/` only, with **nothing under `scripts/`
changed**.

**Run 10 is the strongest test of that diagnosis, and it is reported without spin.** It
was run **solo**, against a **clean tree**, after deliberately waiting out 31 load polls
for the quietest window in the whole session — a 1-minute average of **9.54**, comparable
to the loads at which runs 2, 4, 5 and 8 all passed. **It still failed**, on the same
fixture, with cases **A and E** both failing. Two honest readings, and the artifact does
not pick one for the reader:

- **Contention still explains it.** Load at the *start* is not load *during*: the host
  climbed to **45.18** by the end of a 16-minute run, because the other workload on this
  machine was bursty throughout (polls ranged 19→72). The failing case **migrated again**
  — A and E this time, E-only in runs 7 and 9, A-only in standalone B — and a
  deterministic regression does not wander between assertions. The printed cause is a
  host process-signalling refusal (`os.killpg` → `PermissionError: Operation not
  permitted`), not a behavioural assertion.
- **What weakens the contention story.** Every earlier failure could be waved at a
  visibly loaded host at start; this one cannot. That is worth stating rather than
  burying, and it is why the fixture's flakiness is escalated below rather than merely
  disclosed again.

**What neither reading changes.** This lane's delta is markdown and YAML under `docs/`,
`manifests/` and `review-board/` only; **nothing under `scripts/` changed anywhere in the
lane** (`git diff --name-only <base> HEAD -- scripts/` is empty), and nothing under
`scripts/` reads any of these files. The fixture cannot be reached by this delta by any
path. **Row 9 was already FAILED before run 10 and stays FAILED after it** — run 10 does
not alter the gate outcome; it removes the last reason to imagine an exit-0 terminal-head
run was one quiet host away.

**Escalated, not just disclosed: `dispatch-timeout-fixture.sh` is unreliable on this host
class and now blocks a gate row that nothing in this lane can fix.** Five failures across
ten runs, three distinct failing-case combinations, one recurring printed cause. This is
the second lane to disclose it. It is out of scope here — `scripts/` is in this manifest's
`scope.forbidden_paths` — and it is carried to the Phase E retro as a framework-level
follow-up, because a load-sensitive fixture that cannot be re-run to green on a busy
machine makes the `test` gate category unreachable for **every** deliverable on that
machine, not just this one.

`dispatch-timeout-fixture.sh` was also run **standalone** three times. It passed all
12 assertions on the pre-commit tree and again at the committed `132aa73`
(`DTF_STANDALONE_AT_132aa73_EXIT=0`). The one standalone failure happened at load
average **40.13** and surfaced the underlying cause explicitly:
`PermissionError: [Errno 1] Operation not permitted` from `os.killpg` in
`scripts/_lib/process_timeout.py:86`. That is a host process-signalling condition
under extreme contention, not an assertion about behaviour.

This deliverable's delta cannot affect that fixture: the delta is markdown and YAML
under `docs/`, `manifests/` and `review-board/` only — **nothing under `scripts/`
changed**, and nothing under `scripts/` reads any of these files. It is also the same
load-sensitive fixture Lane A disclosed for the same reason. The four failures and the one
aborted run are recorded rather than filtered out, and repeated in the Phase E
retrospective. A maintainer re-running `verify-all.sh` on a loaded host should expect this
class of failure and re-run the named fixture standalone on a quiet host before treating
it as a regression.

**What the runs prove, and what they do not.** The strongest claim this evidence supports
is:

1. the suite exits **0** at `d3fa910`, the commit that carries **every substantive change
   in this lane** (run 8, zero `FAIL` lines); and
2. the commits after it add markdown only — for `64c8bc6`, proven rather than asserted by
   `test -z "$(git diff --name-only d3fa910 64c8bc6 -- . ':(exclude)*.md')" && test -z "$(git diff --name-only d3fa910 64c8bc6 -- scripts/)"`, which exits 0.

**Neither of those is the manifest's prerequisite, which is why row 9 is FAILED and not
PASSED.** (1) is an exit-0 run at a commit that is not the terminal head. (2) requires the
reader to accept an inference — that a markdown-only delta cannot change suite behaviour —
which is very likely true, is *not* what the manifest asked for, and is not something a
gate row may substitute for the declared requirement. An earlier revision reworded row 9
to exactly the conjunction (1)+(2) and marked it PASSED; the round-2 maintainer
falsification re-review named that as a second falsely-passed prerequisite, and it is
conceded.

**On the precedent that was cited for the earlier handling.** Commit `58412e3` ("record
verify-all run 5 at the terminal commit") did the same thing, so the repo has accepted this
shape before. That is now recorded as a **pattern to fix, not a precedent to lean on** — it
is the same rounding-up in an older commit, and it is carried to the Phase E retro as a
framework gap: the `test` gate category cannot be discharged in-band by any deliverable,
and the framework offers no sanctioned way to record "verified at the head the maintainer
sees". Two lanes have now papered over that gap in prose instead of naming it.

Two skips are disclosed rather than counted as passes in every run: `shellcheck` is
not installed on this host, and the NeuralWatt live probe is opt-in and stayed off
because `LLM_DEV_VERIFY_LIVE_PROBES` is unset. Neither skip is a failure and neither
is claimed as coverage.

Two **untracked** directories under `examples/` are fixture residue and are neither
staged nor committed. `examples/.model-routing-opencode-nnetv3vv/` predates this
closeout: it is residue from a killed local fixture run, absent from all three
reviewed commits (both D.5 seats independently confirmed this) and absent from the
closeout commit; a cleanup `rm` was denied by the local permission system and the
denial was not worked around. `examples/.model-routing-opencode-7q3k0zkn/` appeared
during the two `verify-all.sh` runs above and is residue of the same class. Neither
is staged, neither is in any commit, and neither is scope creep. Only explicit paths
were staged for the closeout commit, so no `git add -A` could have captured them.

## Failure diagnosis

**TWO rows are FAILED: row 25 (`blocker-closure`) and row 9 (`test`).** They are
independent; neither causes the other, and closing row 25 would leave row 9 failing.

### Row 9 — category `test`

- **What failed.** The manifest's `G-test-1`: an exit-0 `bash scripts/verify-all.sh` **at
  the terminal head**. No completed run covers the terminal head.
- **Why it is not repairable inside this lane.** The template's loop-back for a `test`
  failure is a **D.4 fix pass**, which presupposes something in the delta to fix. There is
  nothing to fix: the suite reached exit 0 at the commit carrying every substantive change,
  and this lane changes nothing under `scripts/`. The obstruction is structural — any commit
  that records a run postdates the run, so the terminal head is permanently one commit
  ahead of the newest recorded run. **A D.4 fix pass cannot discharge this row; only a run
  by the maintainer at the published head can.**
- **What was NOT done.** The prerequisite was not reworded down to what the recorded runs
  prove; that rewording is exactly round-2 P1-A and it is withdrawn. No run was claimed
  that was not completed. The manifest was not weakened to match the evidence.
- **What is preserved.** Every one of the nine `verify-all` runs, including the four
  failures and the one aborted run, and the proof that the post-`d3fa910` delta is markdown
  only. See **Row 9: why it is FAILED**.

### Row 25 — category `blocker-closure`

- **What failed.** The canonical template-07 predicate: no open / preserved blocker
  line remains in any canonical verdict. `review-board/wave-1-evidence-rfc/D.5-codex-verifier.md`
  still ends in `Request changes` and `route-readiness.yaml` still declares
  `open_findings_at_terminal: 1`.
- **Why it is not repairable inside this lane.** The template's loop-back map for a
  `blocker-closure` failure is **"reopen the finding at D.2"** — i.e. another review
  round. This board consumed all three rounds against a hard ceiling; **there is no
  Round 4**, and none may be invented. So the loop-back is not executable here: it
  requires a *new* board on a freshly pinned target, which is exactly what
  `ra-a12-rev4-unreviewed` queues at `priority: blocking`.
- **Why the author's concession does not close it.** RFC revision 4 retracts the
  overclaimed A12 property, and row 6 proves the prose changed as claimed. But an author
  correcting their own document is not a reviewer discharging a finding, and no external
  seat has read revision 4. Under P5, the blocker persists until a reviewer with evidence
  releases it — or the maintainer overrides the rule.
- **What was NOT done.** The gate term was not redefined; the D.5 verdict was not
  upgraded; no row was deleted to make the table clean; and the artifact was not switched
  to `status: gated` to obtain exit 0 (see the note under **Gate outcome**).

For completeness, the rest of the loop-back map: `scope` failure → D.4 fix pass;
`verdict-presence` failure → re-dispatch the missing reviewer / verifier; `branch` failure
→ branch hygiene pass; fallback-disclosure failure → repair the manifest's
`harness_blocked_families[]` / `re_adjudication_queue[]` evidence. None of those fired.
The `test` loop-back (D.4 fix pass) **did** fire nominally and is **not executable** for
the reason given under row 9 — recorded rather than performed as theatre.

## Gate outcome

**FAILED on TWO rows.** 33 of 35 rows carry `Result = PASSED` with an evidence class in
the allowed set. **Rows 9 and 25 are FAILED**, so the gate is failed twice over. Per
`templates/07-final-approval-gate.md`: "Each must be reproducibly yes. One no fails the
gate. **Do not round up.**"

The count moved from "28 of 29, one failure" to "29 of 31, two failures" for three separate
reasons, all corrections rather than drift: rows **30** and **31** were added (the RFC
backfill / I5 consistency predicate, and the mechanical manifest↔gate-table reconciliation),
and row **9** flipped `PASSED` → `FAILED` because the weaker prerequisite it had been
rewritten to state is withdrawn (round-2 P1-A).

It moved again, to **31 of 33**, in the final pre-review pass: rows **32** and **33** were
added (the pass's own RFC closures pinned against the pre-pass head with the four invariants
re-proved across it, and the fourteen-ancestor check that proves the `origin/main` update was
a merge and not a rewrite). **Neither failing row changed, and neither may be read as
improving:** row 9 is still FAILED — the merge of PR #262 makes the `dispatch-timeout`
fixture deterministic again, which removes the *cause* of the flaky runs but produces no
published exit-0 run at the final head, which is what the prerequisite declares. Row 25 is
still FAILED — an advisory re-review is now authorized, which is permission, not a verdict.
**Also corrected here:** `route-readiness.yaml` → `d6_gate.rows_total`/`rows_passed` had
silently drifted to `30`/`28` while this table carried 31 rows. Row 31's predicate could not
catch that, because it pinned no total and could not see past its own reproduction cell; both
defects are fixed in row 31 and disclosed there.

**It moved a third time, to 32 of 34, in the §0.7 pass — and the two failures are the same
two.** Row **34** was added (the removal gate's ten-conjunct admissibility predicate pinned
in §12.1.1, with the four-equality formulation proved gone), and rows **30** and **32** were
**rewritten rather than re-run**: the authorized terminal re-review showed both were passing
documents that lacked their asserted properties, and that row 30's byte-identity claim was
factually false. **Neither failing row moved, and the row-25 outcome must not be read as an
improvement.** The authorized seat returned `Request changes` with two new P1 blockers. Its
supersession of the original A12 blocker is real and is recorded, and under the maintainer's
grant — "A new blocker or `Request changes` leaves row 25 failed" — **it does not carry the
row.** Correcting the two new blockers in this pass does not carry it either: the grant
authorized one seat, that seat is consumed, and it states that no further round is
automatically authorized. **A further maintainer-authorized seat is required.** Row 9 is
untouched by all of this and still FAILED.

**It moved a fourth time, to 33 of 35, in the §0.8 pass — and the two failures are STILL the
same two.** Row **35** was added (the second authorized re-review's evidence normalized and
hash-bound against the five sha256 values its own wrapper result records, with the verdict and
both open P1s read out of the artifact), and rows **32** and **34** were **rewritten rather than
re-run for the second time**: the SECOND authorized terminal re-review demonstrated that both
were substring tests, admitted a fenced Appendix-only signature set and a maintainer-exception
sentence appended to AD1, and said plainly that patching a substring predicate keeps failing this
way. Row **30**'s conclusion was narrowed to what its bytes can prove, after its *claim* was
independently verified TRUE with all four digests recomputed as matching. **Neither failing row
moved, and the second row-25 outcome must not be read as an improvement — it is worse news than
the first.** The second authorized seat returned `Request changes` with **both** assigned P1s
still open. Under that grant's own outcome rule — if either P1 remains open, row 25 stays FAILED
— **it does not carry the row**, and correcting both P1s in this pass does not carry it either:
that grant authorized one seat, the seat is consumed, and no further round is automatically
authorized. **A THIRD maintainer-authorized seat is required and no grant for one exists.** This
is the **fourth consecutive round** in which a review found a real defect in the previous round's
fix. Row 9 is untouched by all of this and still FAILED.

```
$ bash scripts/verify-d6-gate.sh review-board/wave-1-evidence-rfc/final-approval.md
verify-d6-gate: …/final-approval.md:317: row #9 ("**G-test-1 (test) — the manifest's
  declared prerequisite, quoted, not paraphrased:** …"):
  Result is '**FAILED**', expected 'PASSED'
verify-d6-gate: …/final-approval.md:333: row #25 ("**G-blocker-closure-canonical
  (blocker-closure) — the predicate …"):
  Result is '**FAILED**', expected 'PASSED'
verify-d6-gate: FAILED — 2 row(s) did not satisfy PASSED + allowed-evidence-class.
  See row-level diagnostics above.
$ echo $?
1
```

(The line numbers are this artifact's row-9 and row-25 lines at the correction commit; the
row numbers `#9` / `#25`, the two-row count, and the diagnostics are the stable part.)

**Exit 1 is the correct terminal signal for this lane, and it is reported rather than
engineered around.**

**The gate script cannot express "failed by design", and that is recorded here rather
than worked around.** `verify-d6-gate.sh` has exactly two non-error outcomes: exit 0 with
every gate-table row `PASSED`, or — with frontmatter `status: gated`/`withheld` plus
`--allow-gated` and a `halt_reason` — exit 0 as `GATED`. The second path explicitly
requires that the artifact carry **no `PASSED` gate-table rows at all**
(`scripts/verify-d6-gate.sh:217-223`). Using it would mean deleting the honest record of
the 32 rows that genuinely do pass, in order to obtain a zero exit. That trade is
refused. This artifact therefore declares frontmatter `status: failed`, keeps every
passing row visible, and accepts **exit 1**. A gate vocabulary that can say "this row
failed and here is why" without erasing the passing rows is a framework gap worth closing
— recorded in the Phase E retro, and it is the same shape of gap as the missing
`dispatch_batch_id` (#246).

**Row 9's route to closure is separate and much smaller:** a maintainer runs `bash
scripts/verify-all.sh` at the published head on a quiet host and records the exit code
where a reader can see it. That is one command. It is unavailable to the orchestrator only
because the orchestrator cannot produce a record that postdates its own last commit — not
because of any authority question. Row 9 and row 25 must both be discharged; neither
substitutes for the other.

**Row 25's two routes to closure, neither available to the orchestrator:**

1. **A fresh external review closes the blocker.** A NEW board on a freshly pinned
   target carrying RFC revision 4, under maintainer authorization — queued as
   `ra-a12-rev4-unreviewed`, `priority: blocking`. This is never a Round 4 of the closed
   board.
2. **The maintainer explicitly overrides the gate semantics on the record** — naming
   `templates/07-final-approval-gate.md`'s `blocker-closure` definition and
   `framework.md` P5's overriding-blocker rule, and accepting a disposition-based closure
   for this deliverable. That is a maintainer act. The orchestrator cannot grant it to
   itself, and the earlier PASSED amounted to doing exactly that.

### Validation after the correction pass (honest exit codes; `LLM_DEV_VERIFY_LIVE_PROBES` unset)

| Command | Exit | Note |
|---|---|---|
| `bash scripts/verify-frontmatter.sh` | **0** | template frontmatter ⇔ body for all templates |
| `bash scripts/verify-schema.sh --manifest manifests/wave-1-evidence-rfc.yaml` | **0** | schema `2.1.0` |
| `bash scripts/verify-lifecycle.sh … --mode provider-limited-fallback` | **0** | `status=provider_limited_fallback_complete`; not regressed |
| `bash scripts/verify-lifecycle.sh … --mode strict-p3` | **1** | `status=manifest_valid` — certification mechanically refused; not regressed |
| `bash scripts/verify-d6-gate.sh … final-approval.md` | **1** | **Rows 9 AND 25 FAILED — two rows, not one.** It named only row 25 before correction pass 3; row 9 is now reported as well. Exit 1 is the intended outcome and the row count is the honest part. |
| `git diff --check 4e3330cc…..HEAD` | **2** | **Reported, not suppressed.** Every finding is trailing whitespace inside the one archival capture `review-board/wave-1-evidence-rfc/.diff.txt`, and nothing else. Row 24 exempts that path by name; row 28 proves its bytes are unrewritten. |
| `git diff --check 4e3330cc…..HEAD -- . ':(exclude)review-board/wave-1-evidence-rfc/.diff.txt'` | **0** | row 24 as now written |
| `bash scripts/verify-family-dispatch.sh --require-complete` × B.1 / D.2 / D.5 | **0 / 0 / 0** | not regressed |
| `bash scripts/verify-historical-receipt-gaps.sh --manifest …` | **0** | retirement still verified as retirement |
| `bash scripts/verify-re-adjudication.sh …` | **0** | two `blocking` items still pending |
| `bash scripts/verify-merge-authority.sh --manifest …` | **0** | `recommendation_only` |
| `bash scripts/verify-gate-categories.sh --manifest …` | **0** | all six categories covered |
| `bash scripts/verify-all.sh` | **run 6: aborted (no verdict) · run 7: 1 · run 8: 0 · run 9: 1 · run 10: 1** | All five disclosed in the run table below, plus two standalone fixture reproductions. Run 8 at `d3fa910` exits 0 with zero `FAIL` lines. Runs 7, 9 and 10 failed only on the documented load-sensitive `dispatch-timeout-fixture.sh`, each printing the `os.killpg` / `PermissionError` cause. **Run 10 is correction pass 3's run: solo, clean tree, at commit `d8b0280`, deliberately deferred through 31 load polls to a 1-min load of 9.54 — and it still exited 1** (3 `FAIL` lines, cases A+E; load 45.18 by the end of a 16m39s run). **There is still no exit-0 run at the terminal head, which is why row 9 is FAILED** rather than reworded. |
| `test -z "$(git diff --name-only d3fa910 64c8bc6 -- . ':(exclude)*.md')" && test -z "$(git diff --name-only d3fa910 64c8bc6 -- scripts/)"` | **0** | The delta after the suite-verified commit is four markdown files and nothing under `scripts/`. Retained as **evidence that the suite result is not stale**, no longer as a conjunct of row 9's prerequisite. |
| `python3 -c "…backfill-sidecar-i5-consistent…"` (row 30) | **0** | RFC backfill now lands in an append-only sidecar; I5 / §10.2 / §12.3 / N5 byte-identical to `9bd52d8`, so no invariant was re-scoped |
| `grep -c '^  - id: G-' manifests/wave-1-evidence-rfc.yaml` | **9** | Manifest prerequisite count, reconciled against gate rows 1–9 (round-2 P1-A) |

### Validation after the FINAL PRE-REVIEW PASS (`LLM_DEV_VERIFY_LIVE_PROBES` unset; run after merging `origin/main` at `35c2320`)

Every command in the maintainer's validation sequence, with its **observed** exit code at
this head. Two non-zero exits are **expected and correct**, and are labelled as such.

| Command | Exit | Note |
|---|---|---|
| `bash scripts/verify-frontmatter.sh` | **0** | `OK (frontmatter ⇔ body for all templates)` |
| `bash scripts/verify-schema.sh --manifest manifests/wave-1-evidence-rfc.yaml` | **0** | `OK (1 manifests validated)` against the frozen `2.1.0` schema |
| `bash scripts/verify-lifecycle.sh manifests/wave-1-evidence-rfc.yaml --mode provider-limited-fallback` | **0** | `status=provider_limited_fallback_complete`; three advisory F37-info lines, unchanged |
| `bash scripts/verify-lifecycle.sh manifests/wave-1-evidence-rfc.yaml --mode strict-p3` | **1** | **EXPECTED.** `status=manifest_valid` — certification mechanically refused because `fallback_evidence_mode='provider_limited_fallback'`. Never `strict_p3_review_complete`. |
| `bash scripts/verify-d6-gate.sh review-board/wave-1-evidence-rfc/final-approval.md` | **1** | **EXPECTED.** `FAILED — 2 row(s)`, naming **row #9** and **row #25** and no others. Both still FAILED after this pass; neither was pre-marked on the strength of the merge (row 9) or the authorization (row 25). |
| `bash scripts/verify-re-adjudication.sh manifests/wave-1-evidence-rfc.yaml` | **0** | `PASS — queue has 2 item(s)`; both still `blocking`, both still pending |
| `git diff --check origin/main..HEAD` | **2** | **Reported, not suppressed.** **63** `trailing whitespace` diagnostics (126 output lines — each finding prints a diagnostic plus the offending line), and every one of them is inside the single archival capture `review-board/wave-1-evidence-rfc/.diff.txt`. **No other file appears**, verified by extracting the path from every diagnostic line and reducing to a distinct set of exactly one. Row 24 exempts that path by name; row 28 proves its bytes are unrewritten. |
| `git diff --check origin/main..HEAD -- . ':(exclude)review-board/wave-1-evidence-rfc/.diff.txt'` | **0** | row 24 as now written, at the re-pinned base |
| row 1 predicate at the re-pinned base `35c2320` | **0** | The lane's delta touches only the five allowed paths. At the old base it returns **63 files** belonging to other lanes — which is why the base was re-pinned rather than the exclude list widened. |
| row 6 predicate (`a12-scope-retraction`) | **0** | Re-run after this pass's RFC edits: the A12 retraction signatures are intact and still fail against `0e8146d` |
| row 30 predicate (`backfill-sidecar-i5-consistent`) | **0** | **The invariant proof still holds after this pass**: I5 / §10.2 / §12.3 / N5 byte-identical to `9bd52d8`, and `into the receipt row` still occurs exactly twice, both past-tense concessions |
| row 31 predicate (`manifest-d6-prereq-reconciled`) | **0** | `9 of 9; rows total 33` — with the corrected line-anchored split and the new `len(c)==33` assertion |
| row 32 predicate (`rev4-final-pass-closures`) | **0** | The three §0.6 closures are present now and absent at `d2739e5`; the phantom `A4-legacy` promotion is gone; the four invariants unchanged across this pass |
| row 33 predicate (`all-preserved-ancestors`) | **0** | 14 of 14 — thirteen prior lane commits plus `35c2320` |
| `bash scripts/verify-all.sh` | **NOT RUN in this pass — deliberately** | Per the maintainer's sequence, the suite runs at the **final published head** after the review concludes. Running it here would burn 15+ minutes on a head that is about to move, and recording the result would create another commit that moves it again — the exact in-band impossibility row 9 documents. **Row 9 therefore stays FAILED.** The ten runs recorded in the run table below are unchanged and are not re-credited. |

### Validation after the §0.7 PASS (`LLM_DEV_VERIFY_LIVE_PROBES` unset; the terminal re-review's two P1s corrected)

The maintainer's validation sequence again, with its **observed** exit code at this head.
Two non-zero exits are **expected and correct**. **`verify-d6-gate` still names rows 9 and
25 and no others**, which is the honest terminal state after a `Request changes` verdict.

| Command | Exit | Note |
|---|---|---|
| `bash scripts/verify-frontmatter.sh` | **0** | `OK (frontmatter ⇔ body for all templates)` |
| `bash scripts/verify-schema.sh --manifest manifests/wave-1-evidence-rfc.yaml` | **0** | `OK (1 manifests validated)`; the manifest is unchanged in this pass |
| `bash scripts/verify-lifecycle.sh manifests/wave-1-evidence-rfc.yaml --mode provider-limited-fallback` | **0** | `status=provider_limited_fallback_complete`; three advisory F37-info lines, unchanged. The R25 advisory seat adds **no** receipt and is **not** counted as a lifecycle seat. |
| `bash scripts/verify-lifecycle.sh manifests/wave-1-evidence-rfc.yaml --mode strict-p3` | **1** | **EXPECTED.** `status=manifest_valid` — certification still mechanically refused. |
| `bash scripts/verify-d6-gate.sh review-board/wave-1-evidence-rfc/final-approval.md` | **1** | **EXPECTED.** `FAILED — 2 row(s)`, naming **row #9** and **row #25** and no others, over **34** rows. Row 25 is FAILED on the seat's `Request changes`, not on the absence of a verdict. **The row-30/32 corrections did not cost any other row**: every reproduction command in the table was re-run at this head and rows 1–8 and 10–34 all exit 0. |
| `bash scripts/verify-re-adjudication.sh manifests/wave-1-evidence-rfc.yaml` | **0** | `PASS — queue has 2 item(s)`; both still `blocking`, both still pending |
| `git diff --check origin/main..HEAD` | **2** | **Reported, not suppressed.** **63** `trailing whitespace` diagnostics, every one inside the single archival capture `review-board/wave-1-evidence-rfc/.diff.txt` — path set reduced to exactly one, unchanged by this pass. This pass's own additions are clean: `git diff --check --cached` over the staged §0.7 delta exits **0**, and the new R25 raw transcript sits under `.raw/`, which `.gitattributes` already exempts. |
| `git diff --check origin/main..HEAD -- . ':(exclude)review-board/wave-1-evidence-rfc/.diff.txt'` | **0** | row 24 as written |
| row 30 predicate (`i5-surfaces-insert-only-since-9bd52d8`) | **0** | **Rewritten in this pass.** `4 surfaces, 0 deletions, 0 modifications, 4 sha256-pinned annotations` |
| row 31 predicate (`manifest-d6-prereq-reconciled`) | **0** | `9 of 9; rows total 34` — the total re-pinned from 33 when row 34 was added, which is this row working as designed |
| row 32 predicate (`rev4-closures-operative`) | **0** | **Strengthened in this pass.** `4 invariant surfaces byte-identical to d2739e5`, closure signatures required in the operative body |
| row 33 predicate (`all-preserved-ancestors`) | **0** | `14` of 14 — all thirteen prior lane commits plus `35c2320`. **No ancestor was lost; this pass is additive only.** |
| row 34 predicate (`removal-gate-conjunction-closed`) | **0** | **New in this pass.** `10 conjuncts, each defined once in 12.1.1; step 5 gates on it` |
| row 25 closure assertion / open-blocker witness | **1 / 0** | Both as designed, and the witness now binds the **terminal re-review** verdict as well as the D.5 verdict |
| P1-1 reference evaluators (OLD vs AD1–AD10) | **0** | 7 of 8 constructed artifacts — including the seat's all-zero artifact — are **admitted by the pre-fix test and refused by AD1–AD10**; the 8th, the legitimate complete artifact, is admitted by both. `post-board-evidence/r25-p1-falsification.txt` |
| P1-2 bypass mutants (MUT-A weakening sentence, MUT-B signatures moved into §0.6) | **0 / 1** | Both **admitted by the pre-fix rows 30/32 and refused by the rewritten ones**; two further mutants (MUT-C, MUT-D) show row 34 is non-vacuous. Same file. |
| `bash scripts/verify-all.sh` | **NOT RUN in this pass — deliberately** | Unchanged reasoning: the suite runs at the **final published head**, and recording a run in-band moves the head again. **Row 9 stays FAILED.** No run is re-credited. |

**On the `git diff --check` exit 2.** It is left in the record deliberately. The durable
repo-level fix would be a recursive `.gitattributes` whitespace exemption for the archival
capture class (`review-board/**/.diff.txt`), matching the precedent this repo already has
for `review-board/**/*.md`, `*.yaml`, `.raw/*` and `.prompts/*`. That was **not** taken
here: `.gitattributes` is repo-wide configuration outside this design-only lane's
scope-lock (`scope.allowed_paths`), and widening the lane to change global hygiene policy
to make one of its own rows greener is the wrong trade. The exemption is instead named
explicitly in row 24, where a reader can see it. The `.gitattributes` change is recorded as
a follow-up in the Phase E retro.

**Still true after merging `origin/main` at `35c2320`, and checked rather than assumed.**
That merge brings in Lane A's `.gitattributes` additions, which include recursive
`review-board/**/*.diff -whitespace` exemptions. Those do **not** cover this file: the
archival capture is named `.diff.txt`, which the `*.diff` glob does not match. The exit code
is therefore still **2**, from the same single file, and the follow-up remains open.

**What FAILED here does and does not mean.** It means the D.6 lifecycle/session gate did
not pass, so nothing downstream of D.6 is unlocked: no merge authority, no closure of
#214, no upgrade of the evidence mode, no strict-P3 certification, no external approval
of revision 4. It does **not** invalidate the lifecycle evidence: the
provider-limited fallback lifecycle is still complete and receipt-attested (rows 8, 10,
13–15, 26, 27), strict-P3 is still mechanically refused (row 11), and the D.5 verdicts of
record still stand as filed. Certification stays **HELD**.

## Release-action split (v1.5.x+)

**D.6 FAILED, so there is even less here than usual.** A passed D.6 would have meant
only that the lifecycle / session gate passed; a failed one means not even that. Either
way it does NOT mean release operations happened. The session author and orchestrator are forbidden from
committing, tagging, pushing, opening / merging PRs, creating GitHub releases, or
closing issues unless the user has explicitly authorized those actions for this
deliverable.

| Action | Performed in session? | Deferred to maintainer? | Evidence reference |
|-----------------|------------------------|--------------------------|--------------------|
| `git commit` | yes | no | Local commits only on `codex/wave-1-evidence-rfc`: the three reviewed targets `bcf3bbe` (revision 1), `eee01b3` (revision 2) and `0e8146d` (revision 3), plus additive closeout commits — `3daa350` (RFC revision 4 + lifecycle artifacts + this file), `132aa73` (Ontos closeout log + scope-lock widening), `56a32b2` (four-run `verify-all` disclosure), `869d001` (D.6 commit-provenance row), `3d6d9be` (receipts 3 → 6), `58412e3` (`verify-all` run 5 at the terminal commit), `d3fa910` + `64c8bc6` + `9bd52d8` (correction pass 2, answering the maintainer falsification review of PR #260 at `58412e3`), and the commits carrying this row — **correction pass 3**, answering the **round-2** maintainer falsification re-review at `9bd52d8`. Every one is **additive**: all three review targets and the whole closeout chain remain ancestors of HEAD (row 2); nothing was amended, rebased or force-updated, and `--no-verify` was never used. Authorized by the Lane D orchestrator prompt. |
| `git tag` | no | yes | Not authorized; no tag exists for this deliverable. |
| `git push` | no | yes | Explicitly forbidden by the Lane D orchestrator prompt; the branch is local-only. |
| GitHub release | no | yes | Not authorized; no release drafted. |
| Issue closure | no | yes | **⚠ A CLOSING KEYWORD FOR #214 ALREADY EXISTS IN A PRESERVED ANCESTOR'S COMMIT MESSAGE — see `## Closing-keyword hazard in commit 3daa350` below. Merging this branch could auto-close #214 against every instruction in this lane. The orchestrator cannot repair it; the maintainer must choose a merge strategy that does not carry that message onto the default branch.** #214 remains OPEN. `manifests/wave-1-evidence-rfc.yaml` → `provider_limited_review_exception.caveat_text` and `route-readiness.yaml` → `next_authority_required` both record closure as maintainer-deferred. RFC §12.5 makes design-complete disposition a maintainer act at the declared integration barrier. |
| External dispatch / transmission | no | yes | No provider was contacted during closeout. RFC revision 4 is externally unreviewed; `ra-a12-rev4-unreviewed` is queued at priority `blocking`. |

## Closing-keyword hazard in commit `3daa350` (found during correction pass 3; NOT one of the two P1s)

**This was not in either maintainer review. I found it while verifying that no commit
message on this branch carries a closing keyword for #214, and it is reported because it
contradicts the single most repeated instruction in this lane.**

**Two commits are affected, and I created the second one while documenting the first.**
`1f17cb9`, the commit that added this very section, quoted `3daa350`'s offending sentence
verbatim in its own commit message — and so reproduced the keyword it was warning about.
That is precisely the mistake retro lesson 20 states, committed in the same breath as the
lesson. It is disclosed rather than amended, because amend/rebase/force-update are forbidden
for this lane without exception, regardless of push state. The practical consequence is
nil — the recommended recovery below is a squash-merge, which is unaffected by whether there
are one or two occurrences — but the record must say two, and it must say who added the
second.

`3daa3509345e5e59a4758b79544c17d22333fd35` — one of the twelve preserved ancestors, already
**published** — carries this in its commit message:

> Recommendation for the PR body is `` `Closes #214` `` on the design-only acceptance
> contract; the reasoning and the fairly-stated counter-argument are in the retro's
> `## Issue disposition`.

It was written as a *recommendation about* the PR body, in backticks. It is nonetheless the
literal closing keyword, in a commit message, on a branch destined for a PR.

**Why this is a live hazard and not cosmetic.** GitHub's documentation on linking a pull
request to an issue states: "You can also use closing keywords in a commit message. The
issue will be closed when you merge the commit into the default branch, but the pull request
that contains the commit will not be listed as a linked pull request." The documentation says
**nothing** about keywords inside backticks being ignored, and a commit message is plain
text — backticks are literal characters there, not a code span, so they do not break the
word boundary before `Closes`. **This must be treated as capable of auto-closing #214 on
merge** unless the maintainer establishes otherwise.

**Why the orchestrator cannot fix it.** Repair requires rewriting the message of a
published ancestor — `git commit --amend` / rebase / force-push — all explicitly forbidden
here, and `3daa350` must remain an ancestor (D.6 row 2 gates exactly that). **No additive
commit can retract a keyword in an earlier commit message**, because GitHub evaluates each
commit in the PR independently. This is genuinely unreachable from this lane.

**Options, for the maintainer to choose:**

1. **Squash-merge with a hand-edited squash message that omits the keyword.** Only the
   curated squash commit lands on the default branch, so neither affected message reaches
   it. No history rewrite, branch and ancestry intact, and **unaffected by there being two
   occurrences.** **Recommended.**
2. Merge-commit or rebase-merge — **both carry the affected messages onto the default branch
   and leave the hazard live**, now in two commits rather than one.
3. Accept the auto-closure and immediately reopen #214 — loses the "never closed" property
   this lane asserts throughout.
4. Rewrite `3daa350`'s message and force-push — maintainer-only, and it breaks the
   preserved-ancestor guarantee that D.6 row 2 gates.

**Scope note.** No gate row is added for this. A row asserting "no commit message contains a
closing keyword for #214" would **FAIL**, and it would fail on a defect that is unfixable
from inside this lane — which is a third permanently-red row carrying no information the
maintainer cannot act on more directly from this section. The honest state is recorded here
and in `route-readiness.yaml` → `closing_keyword_hazard` instead.

## Merge-authority action grammar (v1.9.0+)

`merge_authority.mode: recommendation_only` (row 21). This artifact is a
recommendation only: no authority to mark a PR ready, merge, push, tag, release,
or close issues. The board's terminal record is **codex `Request changes` / glm
`Concur` with one P1 open**, conceded post-board by the author. That is neither a
certification nor an authorization. A future merge requires the
repository-recognized explicit grant naming the exact PR.

## Honest provenance

The lifecycle receipts in
`review-board/wave-1-evidence-rfc/lifecycle-receipts.yaml` are consistency-bound
and locally generated: sha256 ties each recorded execution to specific bytes, but
the receipts themselves are unsigned. They are not tamper-proof. HMAC-signed
receipts and GitHub-attestation envelopes remain the CI hardening path and are
future work — which is, with some irony, the same rung boundary (#66) that this
RFC's own A12 retraction turns on.

The codex seats carry `evidence_cap: direct-run`. The glm seats carry
`evidence_cap: static-inspection` with `evidence_trust_tier:
attested-third-party` under route attestation profile
`neuralwatt-opencode-glm-5-2-v1`, and each glm receipt now carries the full S6a
route-attestation block — `opencode_model_ref`, `endpoint_origin_hash`,
`command_env_redacted`, `provider_config_redacted` and a
`route_attestation_evidence.live_probe` bound to the wrapper's own attestation file —
every field transcribed programmatically from wrapper-owned evidence rather than typed.
No seat's cap was rounded up, and the attested-third-party tier is **not** promoted by
the presence of that block: the verifier derives and clamps the effective tier itself. The gate rows above are the orchestrator's own
direct-run evidence and do not inherit any seat's evidence cap.

## Recommended next action for orchestrator

1. Treat the deliverable as **design work with a D.6 gate FAILING ON TWO ROWS and an open
   terminal blocker**. Do **not** describe it as design-review-complete: an earlier revision
   of this item did, on the strength of the redefined `blocker-closure` row, and that is
   withdrawn. Certification stays **HELD**.
   1a. **The single cheapest action available to the maintainer is to run
   `bash scripts/verify-all.sh` alone, on a quiet host, at the published head, and record
   the exit code.** That is the only route that discharges row 9 (`G-test-1`). It is
   independent of row 25.
   1b. **UPDATED after the §0.7 pass. The authorized terminal re-review is spent, and row 25
   is still FAILED.** The seat returned `Request changes` with two new P1 blockers, having
   **superseded** the original A12 blocker. Both new blockers are corrected here. What row 25
   now needs is a **maintainer decision**: either authorize a **further** seat against a
   freshly pinned target carrying the §0.7 corrections, or explicitly override the gate
   semantics on the record. The grant that produced the last seat is exhausted and states that
   no further round is automatically authorized, so **the orchestrator cannot dispatch another
   seat and does not claim the corrections close the row.**
2. Surface to the maintainer, for a decision, the three things this gate cannot settle:
   whether the A12 retraction is the disposition they want; whether RFC revision 4 must be
   re-boarded before #214 is dispositioned design-complete; and **which of the two
   closure routes above they choose for the failed D.6** — a new external board, or an
   explicit on-the-record override of the gate semantics.
3. PR wording: **`Refs #214`** — confirmed by the maintainer as the disposition of
   record. **#214 stays OPEN**, and no closing keyword is added for it. **⚠ But see
   `## Closing-keyword hazard in commit 3daa350`: a closing keyword for #214 is already
   present in a published ancestor's commit message, so keeping the PR body clean is NOT
   sufficient. Choose a squash-merge with a curated message, or #214 may auto-close on
   merge.** An earlier
   revision of this item recommended `Closes #214` on the theory that the design-only
   acceptance contract was satisfied; with D.6 failed and the terminal P1 open, that
   recommendation is **superseded and withdrawn**. The reasoning and its counter-argument
   remain readable in `docs/retros/wave-1-evidence-rfc-retro.md` → `## Issue disposition`,
   now marked with the decision.
4. Keep #214 OPEN. Nothing in this session closes it, and nothing should.
5. Leave both `re_adjudication_queue[]` items pending. There is no
   `historical_receipt_gaps[]` item to leave — it is retired (row 18), because there
   was no receipt gap, only a normalization filename collision that has been corrected
   with independent verification. Upgrading this evidence toward strict-P3 requires a
   genuine AGY `>= 1.1.1` build, a reversal of the 2026-07-17 no-upgrade ruling, a
   freshly re-pinned target, and a Gemini seat across B.1 / D.2 / D.5 — see
   `docs/retros/wave-1-evidence-rfc-retro.md` → `upgrade_path`. Six receipts across two
   families does not shorten that list.
6. Carry the normalization lesson to #246 before the next multi-seat wave: reconcile
   per-seat evidence by merging on `(dispatch_id, capture_id)`, symmetrically across
   intents and results, failing the wave on any missing per-seat file. Copy-if-absent
   loses evidence silently under per-seat isolation.
