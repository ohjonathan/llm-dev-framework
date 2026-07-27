---
id: wave-1-evidence-rfc-a12-post-board-disposition
deliverable_id: wave-1-evidence-rfc
phase: post-board
role: author-disposition
family: claude
status: completed
issue: 214
reviewed_sha: 0e8146d757b16d93950dde7462298abaebc12073
d5_verdicts:
  codex: Request changes
  glm: Concur
d5_verdict_preserved: true
round_4_run: false
externally_reviewed: advisory-only
externally_reviewed_detail: >-
  Changed from `false` in the section-0.7 pass, on evidence and not on authority. ONE
  maintainer-authorized advisory, NON-CERTIFYING codex verifier seat reviewed revision 4 at
  head 02c3540 and returned `Request changes` (section 11). It superseded the original A12
  blocker and filed TWO NEW P1 blockers. That is not a certifying review, it did not reopen
  the closed D.5 board, strict-P3 stays held, #214 stays open, and the section-0.7
  corrections it produced are themselves unreviewed. Every earlier statement in this document
  that revision 4 was externally unreviewed was TRUE WHEN WRITTEN and is left unedited.
terminal_re_review:
  seats: 1
  standing: advisory
  certifying: false
  verdict: Request changes
  original_a12_blocker: superseded
  new_p1_blockers: 2
  d6_row_25: FAILED
second_terminal_re_review:
  grant: separate maintainer grant, 2026-07-27; one seat; scoped to the two new P1s only
  pinned_target: 3cb660abe32d6b20f8d51f1bbe39f4ad36e51995
  seats: 1
  standing: advisory
  certifying: false
  verdict: Request changes
  p1_1_closed: false
  p1_2_closed: false
  both_p1_blockers_closed: false
  grant_consumed: true
  further_round_authorized: false
  third_seat_grant_exists: false
  consecutive_rounds_finding_a_defect_in_the_previous_fix: 4
  d6_row_25: FAILED
  d6_row_9: FAILED
classification: A-in-scope-design-blocker
remedy: retraction
---

# A12 — post-board disposition (#214, Lane D)

**Status of this record.** The D.5 board is **closed at its three-round ceiling**.
Its verdicts stand exactly as filed: **codex (verifier) `Request changes`**, **glm
(verifier) `Concur`**, both against `0e8146d`. This document and RFC revision 4 are
a **post-board author correction** under maintainer authority. They are **not** a
Round 4, **not** a dispatch, **not** a review, and **not** an external
re-approval. Nothing here upgrades the D.5 verdict, and no claim of external
approval of revision 4 is made or may be derived.

## 1. The finding

codex's one remaining P1, verbatim in substance:

> **§4.6 / A12 / §12.2: the claimed pre-publication origin anchor has no temporal
> or snapshot binding.** A12 proves only that `origin.commit` is reachable from a
> member of the product-ref set when verification occurs. It does not require that
> commit, or the ref state making it reachable, to predate evidence publication. A
> publisher (or collaborator) able to advance `main` or create a matching
> `refs/tags/v*` ref can first publish substituted bytes, then make a new commit
> containing those bytes at the receipt-recorded path and make that commit
> reachable. No receipt rewrite, history rewrite, or force-push is necessary. A12
> then passes. … The gap is especially material for the 1059 citations with no
> receipt sha256, for which the RFC calls A12 the only pre-existing byte binding.
> The design needs a normatively frozen, pre-publication product-ref
> snapshot/cutoff (and verification against it), or it must retract the
> pre-publication and publisher-unforgeability claims and acknowledge that A12 is
> only a verification-time history-existence check.

## 2. Classification: **(A) in-scope design blocker**

The finding names a **contradiction internal to the RFC** between a normative
acceptance condition and the security property claimed for it:

- A12 is normative. §8.1 accepts a relocated artifact **iff all of A1–A12 hold**,
  and A12's own cell requires only "`origin.commit` reachable from a declared
  product ref" — a predicate evaluated when the resolver runs.
- §4.6 (revision 3) claimed three things A12 does not verify: that the object
  "already existed in committed history **before publication**"; that forging the
  anchor costs "a history rewrite plus a force-push to a protected branch or tag";
  and that "within the substitution threat model this RFC addresses, the anchor is
  **publisher-unforgeable**." §13.1 repeated it ("Two bindings do predate
  publication"), §13.2 repeated it ("the committed object this repository's
  history **already holds**", "removes *publishing bytes that were never there*"),
  and §3, §4.4.1, §1 and §0.2 carried the same wording.

Why that is **in scope for a design-only lane** rather than deferrable:

1. It is a **claim/mechanism mismatch, not an implementation detail.** No
   implementation of H8 could repair it, because the property is absent from the
   specification A12 states. Deferring it would defer a false sentence, not a
   missing function.
2. **#214's acceptance contract is design-complete review of this RFC's stated
   properties.** The lane's whole board history — §7.1's crash-safety retraction,
   G6's retraction, the 1059/1743 self-report — is the enforcement of the rule
   that this document does not claim what it cannot verify. A surviving overclaim
   in the security section is exactly what that contract exists to catch.
3. It is **load-bearing**, not marginal. §4.6 itself designates A12 the only
   pre-existing byte binding for 1059 of 1743 slot citations.

Not **(B)**: a deferred implementation detail would leave the RFC internally
complete, and it did not. Not **(C)**: there is no architecture fork — both
dispositions the finding offers live inside the same architecture, and one of them
is fully specifiable now.

## 3. Independent verification of the attack

Reproduced against the RFC's own text rather than taken on trust:

- For the **1059** citations with no receipt sha256, the receipt constrains the
  **path only**. §4.6's `origin.legacy_path` MUST equal the receipt's recorded
  path — and that is the path the attacker writes to. There is nothing else to
  satisfy: no receipt-side hash exists to contradict the substituted bytes.
- Step (2) of the attack is an **ordinary fast-forward commit** on a declared ref.
  Revision 3's asserted forging cost (history rewrite + force-push + receipt
  rewrite) is simply not incurred. Its counter-argument — "that rewrite would have
  to rewrite the receipt file the anchor is compared against" — is true **only**
  where the receipt records a sha256, i.e. the 684 A11-evaluable citations. Those
  are precisely the rows where **A11 already pins the exact bytes** and A12 adds
  no substitution resistance.
- Therefore A12's marginal strength was concentrated **entirely** in the 1059 rows
  the withdrawn claim could not defend. The finding is not an edge case; it is the
  main case.

**Why glm's `Concur` did not reach it (and is not thereby wrong).** glm's
reasoning rested on §8.1's "Neither A11 nor A12 restores G6" (§8.1, and §4.6
line 1147 of revision 3) and on the observation that the RFC discloses A11/A12's
ineffectiveness against the byte-identical publisher. Both are true. But **G6 was
a different claim** — *production* provenance, i.e. which run produced
byte-identical bytes. Pre-publication existence and publisher-unforgeability were
a **separate, additional** claim about A12, and honest disclosure about G6 does
not discharge it. glm also wrote "once the path is fixed, `origin.blob` is fixed
by history, not by the publisher," which holds only if history is frozen; history
grows forward. codex's continuation was the correct call, exactly as it was at
D.2.

## 4. Remedy chosen: **retraction**, not a frozen cutoff

The cutoff option was evaluated first and rejected. Every candidate witness of
"before" is written by the same actor:

| Candidate | Why it fails at this rung |
| --- | --- |
| Product-ref tips snapshotted into the descriptor / `_index/MANIFEST.jcs` | Publisher-authored. Advance the ref first, record the advanced tip. |
| A separate fast-forward-only "cutoff" ref | Fast-forward is the attack's own motion, and the ref is updated by the publishing authority. |
| Git reflogs | Local-only, never fetched, not tamper-evident — invisible to a verifier. |
| Committer / author dates on `origin.commit` | Attacker-chosen strings. |

An unforgeable pre-publication ordering requires a **signed, independently
timestamped attestation over ref state** — the #66 rung, fenced out of this RFC by
§1, N3 and I4. A design-only RFC *can* write a cutoff down; it cannot write a
**sound** one at the unsigned/consistency rung, and writing an unsound one would
repeat the exact error the finding names. Retraction is the disposition the rung
supports — and it is the disposition the same verifier had already accepted in the
same review: *"P1a's honest retraction is an acceptable disposition."*

## 5. What changed in RFC revision 4

| Surface | Change |
| --- | --- |
| §0.3 (new) | Records revision 4 as a post-board correction, names the preserved D.5 verdicts, states no Round 4 and no external re-approval. |
| §4.6 | Title changed from "Pre-publication origin anchor" to "Origin anchor (… SCOPE is RETRACTED in rev 4)". Explicit RETRACTED block quoting all three withdrawn claims. New `R4-A12-SCOPE` paragraph restating A12 as a verification-time history-existence check. The attack written out. The cutoff-rejection analysis. Residual force restated **conditionally** on authority separation. |
| §8.1 | "only pre-existing byte binding" → "only history-side byte binding"; new paragraph stating A12 is weaker than revision 3 said and that the G6 disclosure never covered this claim. |
| §12.2 | Eligibility bounded: the origin-anchor condition is a gate-time existence check, satisfiable by a post-publication commit for the 1059. |
| §13.1 | "Two bindings do predate publication" → **one** does (A11, because I5 forbids rewriting the receipt); A12 removed from that sentence with the correction stated. |
| §13.2 | G6′ restated ("a committed object that a declared product ref reaches … as observed at verification time"); the "removes publishing bytes that were never there" credit reassigned to A11 and bounded for A12; "no pre-publication anchor" → "no origin anchor" for `native`-kind. |
| §3 (G6′), §4.4.1, §1, §0.2, Appendix C.1 | Same correction applied; revision 3's reviewed wording retained where it is a historical record and marked corrected rather than silently edited. |
| §14 | **N12** (new): no temporal property and no publisher-unforgeability is claimed for A12; its residual force is conditional and assumed, not verified. |
| §15 | **H8** bounded (must not report a pre-publication ordering result). **H9** (new): publish-authority separation preflight — the probe that would establish the assumption N12 records. |
| §17 | D.5 outcome recorded with the verdict preserved; revision 4 marked externally unreviewed; the stale "transmission is not authorized" sentence retracted as factually wrong (transmission *was* authorized 2026-07-25 and three rounds ran). |
| Appendix D (new) | Full finding disposition, the cutoff-rejection table, what did not change, and the falsification pointer. |
| Frontmatter | `revision: 3` → `revision: 4`. |

Nothing else changed. The delta is **one document**: no evidence file moved, no
product code, resolver, ref tooling or verifier touched, no `verify-all` fixture
added. N6 and the lane's design-only discipline are intact.

## 6. Falsification evidence

`review-board/wave-1-evidence-rfc/post-board-evidence/a12-scope-retraction-falsification.txt`
records a whitespace-normalized, exact-substring predicate over the RFC with three
negative signatures (revision 3's operative claims, quoted from the text codex
filed against) and one positive signature (revision 4's replacement claim). It
**exits 0 at revision 4** and **exits 1 at revision 3 (`0e8146d`) on all four
signatures**. The correction is therefore mechanically distinguishable from the
reviewed text, not merely asserted. That evidence proves the retraction landed in
the text; it does not prove the design is correct and it is not review evidence.

## 7. Residual obligation

The RFC is internally consistent again and, on the A12 axis, states only what it
verifies. Two obligations remain and are queued rather than closed:

1. **Revision 4 is unreviewed.** Re-review requires a new board on a freshly
   pinned target under maintainer authorization
   (`re_adjudication_queue[ra-a12-rev4-unreviewed]`, priority `blocking`).
2. **A certifying board is still impossible.** The strict-P3 quorum needs a third
   route-ready non-author family; gemini/AGY is version-gated at 1.0.8
   (`re_adjudication_queue[ra-gemini-agy-version-gate]`, priority `blocking`).

Neither is an unresolved *design* obligation. Both are review-evidence
obligations, and both are recorded in `manifests/wave-1-evidence-rfc.yaml`.

## 8. This disposition does NOT close the blocker, and D.6 is FAILED (added post-board, 2026-07-26)

**Added after a maintainer falsification review of PR #260 (head `58412e3`) returned
`Request changes`.** Its first P1 was that the D.6 gate had been declared **PASSED** on
the strength of *this record* — by treating "the blocker is dispositioned on the record"
as satisfying the `blocker-closure` gate category. That was wrong, it is conceded without
rebuttal, and the correction is recorded here because this is the document that was
leaned on.

**What this record establishes:** that the author identified the finding as an in-scope
design blocker, conceded it rather than arguing it away, chose retraction over an
unachievable mechanism, and made the change mechanically distinguishable from the
reviewed text (§6).

**What this record does NOT establish, and never could:**

- **It is not closure.** `templates/07-final-approval-gate.md` defines the
  `blocker-closure` category as "**No open / preserved blocker lines remain in any
  canonical verdict**." The terminal D.5 codex verdict still reads `Request changes` with
  this P1 open. A disposition written by the author does not remove that line.
- **`framework.md` P5 is explicit.** "A blocker raised by a single reviewing family,
  carrying file:line evidence and a reproduction, **overrides two approvals** from the
  other families." codex's P1 carries both. glm's `Concur` does not outvote it, and
  neither does the author's agreement with it.
- **The falsification predicate (§6) proves the prose changed, not that the design is
  right.** §6 already said so; the D.6 gate nonetheless leaned on it as if it were
  closure evidence. It is not.
- **No external seat has read revision 4.** `ra-a12-rev4-unreviewed` remains `pending`
  at `priority: blocking`.

**Consequence, recorded in `review-board/wave-1-evidence-rfc/final-approval.md`:** D.6 is
**FAILED**, with row 25 carrying the canonical closure predicate and failing, and
`verify-d6-gate.sh` exiting **1**. The blocker closes only when a **fresh external
review** discharges it (a new board on a freshly pinned target — never a Round 4), or
when the **maintainer explicitly overrides the gate semantics on the record**. The
orchestrator may not grant either to itself. Certification stays **HELD**, and #214 stays
**OPEN** (`Refs #214`).

**Also corrected in the same pass** — two RFC defects the same review found, both
conceded, neither related to A12: §8.1's tier-1 predicate demanded a recorded **size**
that no receipt carries and a sha256 that 1059 of 1743 citations lack (mandatory and
unsatisfiable at once), and §12.1's migration preflight could pass entirely through the
still-present legacy tier it was about to delete. See RFC §0.4.

## 9. Round-2 maintainer falsification re-review — D.6 now fails on TWO rows (added 2026-07-26)

**A second maintainer falsification review of PR #260, against head `9bd52d8`, returned
`Request changes — do not merge` with two P1s.** Still **not** a Round 4: no provider
dispatched, no reviewer seat occupied, revision 4 still externally unreviewed,
certification still **HELD**. Both conceded.

**The reviewer credited §8's governance repair as holding** — D.6 honestly failing row 25,
the terminal blocker still open, `Refs #214` correct — and neither finding disturbs it.
Section 8 above stands unchanged.

- **Round-2 P1-A — a second falsely-passed prerequisite, which row 25's honest failure did
  not make harmless.** The D.6 gate table claimed the manifest declares **eight**
  `gate_prerequisites`; it declares **nine**. The ninth, `G-test-1`, requires an exit-0
  `bash scripts/verify-all.sh` **at the terminal head**, and row 9 had been **reworded** to
  a weaker prerequisite (exit-0 at `d3fa910` plus a markdown-only later delta) and marked
  `PASSED`. Conceded. Rows 1–9 are now the manifest's nine prerequisites with its own ids
  and commands, and **row 9 is FAILED**: no recorded run covers the terminal head, and none
  can, because a commit recording a run postdates the run. `verify-d6-gate.sh` now fails on
  **two** rows — **9 and 25** — and the frontmatter reads `failed_rows: ["9", "25"]`. The
  lesson for this record specifically: the same rounding-up impulse that produced the
  disposition-as-closure defect in §8 produced a reworded prerequisite two rows away, and
  both were found by a reviewer rather than by the author.
- **Round-2 P1-B — the RFC's own backfill violated its own no-restamping invariant.** RFC
  §8.1's hash/size backfill, the only route offered to make the **1059** unhashed tier-1
  citations byte-verifiable, instructed the implementer to write hash, size, commit and
  timestamp **into each historical receipt row** — contradicting **I5**, **§10.2**, the
  **§12.3** guarantee and **N5** in the same document, and reinstating the capability the
  B.1 board had already forced out of handle **H2** for exactly that reason. Conceded. The
  backfill now appends to a separate **hash-backfill sidecar**
  (`manifests/evidence-backfill/<deliverable_id>.<UTC>.jcs`, schema
  `evidence-hash-backfill/1`) keyed by `(run_id, slot)`, referencing the receipt by
  blob/commit oid only. **Option 1 of the reviewer's two, deliberately:** the sidecar is the
  shape I5 already mandates, so **no invariant is re-scoped and no new review debt is
  created**. Gate row 30 proves both halves — the sidecar text is new, and I5 / §10.2 /
  §12.3 / N5 are byte-identical to `9bd52d8`. See RFC §0.5. The residual is unchanged and
  still stated: the backfilled binding is weaker than a capture-time hash, the capture→`C`
  interval stays unbound for those 1059 citations, and only **#66** reaches capture-time
  binding.

## 10. MAINTAINER AUTHORITY DECISION — one advisory terminal re-review is authorized for row 25 (added 2026-07-26, supersedes forward only)

**Read the scope of this section before reading its content.** Sections 1–9 above are
**left exactly as written** and are not revised by this one. In particular, every statement
in them that **no Round 4 had run, that revision 4 was externally unreviewed, and that the
orchestrator may not grant itself closure** was **true when it was written** and remains the
correct description of the state at that time. This section records a **new maintainer
decision** that changes what may happen next. It **supersedes forward only**. Nothing above
is rewritten, and a reader comparing the two will find no contradiction — only a later grant.

### 10.1 The decision, recorded verbatim

> One Codex verifier re-review is authorized against a freshly pinned PR #260 target. It
> must review the original A12 blocker and the complete post-D.5 RFC delta. It is advisory
> and non-certifying: strict-P3 remains held, #214 remains open, and no further round is
> automatically authorized. A clean verdict may supersede the original Codex blocker for
> D.6 row 25. A new blocker or `Request changes` leaves row 25 failed.

The maintainer's own decision record is archived **outside this branch**, in the
maintainer's checkout, as
`docs/logs/2026-07-26_review-pr259-r4-pr262-merge-grant-pr260-row25-auth.md`. It is
referenced **by name only**: its contents are not reproduced, summarized or inferred here,
and nothing in this section may be read as a quotation from it beyond the verbatim grant
above.

### 10.2 Precedent

**#122 / PR #235**, where the maintainer authorized an **exceptional re-review beyond the
Round-3 ceiling**. That is the recognized shape being used here: a maintainer-authorized
single seat against a **freshly pinned** target, not a fourth round of a board that closed
at its ceiling. §8 above named "a fresh external review on a freshly pinned target (never a
Round 4)" as the first of exactly two closure routes for row 25. This grant is that route,
exercised in a bounded form.

### 10.3 The bounds, stated so they cannot be rounded up

| Property | Value |
| --- | --- |
| Seats authorized | **ONE** — a single Codex verifier seat. Not a board, not a quorum, not a pair. |
| Standing | **Advisory.** |
| Certifying? | **No.** strict-P3 stays **HELD**; it needs a third route-ready non-author family (gemini/AGY is still version-gated) and this grant does not touch that. |
| Is it a Round 4? | **No.** The closed D.5 board is not reopened; the seat reviews a **newly pinned** target. `round_4_run: false` in this document's frontmatter therefore remains accurate and is deliberately unchanged. |
| Review scope | The **original A12 blocker** *and* the **complete post-D.5 RFC delta** — both, not either. |
| Does it close #214? | **No.** #214 remains **OPEN**. |
| Does it authorize a further round? | **No.** "No further round is automatically authorized." If the seat files a new finding, the next step is a **maintainer decision**, not another seat. |
| Does it authorize the orchestrator to dispatch? | **No.** Dispatch is owned by the meta-orchestrator. This record is not a dispatch authority and no provider was contacted in the pass that wrote it. |

### 10.4 What it can and cannot do to row 25 — and row 25 is FAILED right now

- **A clean verdict MAY supersede the original codex blocker for D.6 row 25.** That is the
  maintainer's sentence and it is the **only** thing that may move the row.
- **`Request changes`, or any new blocker, LEAVES ROW 25 FAILED.** There is no partial
  credit, and a verdict that concurs "with observations" that carry blocker force is a new
  blocker.
- **Until that verdict is on the record, row 25 is FAILED.**
  `review-board/wave-1-evidence-rfc/final-approval.md` records
  `failed_rows: ["9", "25"]`, `gate_result: FAILED`, and `verify-d6-gate.sh` exits **1**.
  Pre-marking row 25 `PASSED` on the strength of the *authorization* would be the same
  error as §8's disposition-as-closure defect — treating permission to be reviewed as
  having been reviewed. It is not done here.
- **Row 9 is untouched by this grant and is also still FAILED.** It closes only on a
  published exit-0 `bash scripts/verify-all.sh` at the final head, which no in-band commit
  can produce (§9, round-2 P1-A). Closing row 25 would not close row 9, and this grant
  addresses only row 25.

### 10.5 Consequences for the record already written

`d5_verdict_preserved: true` stays true: the terminal D.5 verdicts (**codex `Request
changes`**, **glm `Concur`**, against `0e8146d`) are **not** altered, withdrawn or upgraded
by this grant, and they will not be altered by the authorized seat's verdict either — a
clean verdict would supersede the **blocker's effect on D.6 row 25**, not the D.5 record.
`externally_reviewed: false` also stays true as of this writing: authorization to be
reviewed is not review. Both frontmatter fields are therefore deliberately unchanged, and
both flip only on evidence, never on authority.

Also recorded in `review-board/wave-1-evidence-rfc/route-readiness.yaml`
(`d6_gate.row_25_terminal_re_review_authority`), in RFC §0.6.1, and in
`docs/retros/wave-1-evidence-rfc-retro.md`.

## 11. THE AUTHORIZED SEAT RAN — A12 is SUPERSEDED, the verdict is `Request changes`, and D.6 row 25 is STILL FAILED (added 2026-07-26, supersedes forward only)

The single advisory, non-certifying codex verifier re-review authorized in §10 has run. Its
artifact is `review-board/wave-1-evidence-rfc/R25-codex-verifier.md`
(`sha256:3d69c3cefab5868aebfbb467cdf4feffc6da66979c666cbd8e07f295037b2ca0`), normalized into
this board directory with its dispatch intent, dispatch result, prompt and raw transcript.
Every wrapper-recorded hash recomputes over the copied bytes.

### 11.1 The original A12 blocker is SUPERSEDED

Verbatim, from the seat's own artifact:

> My original A12 blocker is **superseded**. The retraction is complete and internally
> consistent.

It confirmed, specifically: §4.6 withdraws all three challenged properties — pre-publication
existence, a rewrite-plus-force-push forging cost, and publisher-unforgeability; the
fast-forward attack is stated explicitly rather than implied; the **1059-row** boundary is
carried into §§4.4.1, 8.1, 12.2, 13.2, N12, H8 and H9; and the cutoff-unspecifiability
reasoning of §§4.6/D.2 is **sound** under this RFC's consistency-only threat model. It went
looking for an overlooked in-repo ordering witness — a descriptor field, a manifest, a
same-authority ref, a commit date, a reflog — and found **none**; an external
transparency/timestamp service or a signed independently timestamped attestation would supply
one, and both belong to **#66**, explicitly outside #214.

**This is the remedy of §4 being accepted by the seat that filed the finding.** It is recorded
here because it is a real result, and it is recorded *next to* what follows because it does not
carry D.6 row 25.

### 11.2 The verdict is `Request changes`, with TWO NEW P1 blockers

| # | New P1 | Disposition |
|---|---|---|
| P1-1 | RFC §12.1 step 5 / §12.1.1: the removal gate — the one destructive step in the design — was admissible on an artifact declaring `rows_total: 0`, `rows_checked: 0`, `slots_total: 0`, `slots_checked: 0`, an empty `outcomes` array and all-zero error totals while naming the current `ref_tip`. Every normative equality passed, **no receipt row was checked**, and step 5 would have admitted the commit that deletes the legacy evidence. `accepted: false` outcomes with empty errors were not prohibited either. The seat's summary of why §0.6's fix was not enough: naming the artifact converted prose into a file, but did not bind that file to the asserted property. | **CONCEDED.** §12.1.1 now states admissibility as a **closed ten-conjunct predicate AD1–AD10**; §12.1 step 5 gates on it by name. New D.6 row **34** pins it. Reference-evaluator refusals in `post-board-evidence/r25-p1-falsification.txt`. |
| P1-2 | D.6 rows 30 and 32 normalized whole documents and tested only that selected sentence fragments occurred in both revisions, never extracting or comparing the four invariant sections; and they allowed the closure signatures to occur only in §0.6 revision prose. **Row 30's byte-identity claim was also FALSE** — all four surfaces gained the §0.5 sidecar annotations. | **CONCEDED, both halves.** Row 30 restated to the true insertion-only property with sha256-pinned additions and rewritten to extract and diff the surfaces; row 32 restated to a byte comparison; both restricted to the operative body with §0 excised. RFC §0.6's restatement of the false claim corrected in place. |

**Also recorded, per the seat.** D.6 rows 26–27 prove preservation and agreement **between the
committed documents**, not that the wrapper emitted the complete original row: the hash
inventory and the preserved files were committed together, with no independent wrapper-owned
attestation over the pre-copy bytes. Both rows' prose is corrected so it no longer rounds
document agreement up to wrapper-origin or wrapper-completeness evidence.

### 11.3 Row 25 is STILL FAILED, and the corrections do not change that

The grant quoted in §10 is explicit: **"A new blocker or `Request changes` leaves row 25
failed."** Both conditions fired. So:

- **Row 25 is FAILED at this head.** `final-approval.md` carries `failed_rows: ["9","25"]`,
  `gate_result: FAILED`, and `verify-d6-gate.sh` exits **1** naming rows 9 and 25 and no
  others.
- **Correcting the two new blockers does not close the row.** The grant authorized **one**
  seat; that seat is consumed; the grant states that **no further round is automatically
  authorized**. Fixing a finding is not having the fix reviewed. Reading a self-authored
  correction as closure is exactly the disposition-as-closure defect §8 exists to correct, and
  it is refused here for the third time.
- **A further maintainer-authorized seat is required to move row 25** — against a freshly
  pinned target carrying the §0.7 corrections — or an explicit maintainer override of the gate
  semantics on the record. The orchestrator may grant itself neither.
- **Row 9 is untouched and also still FAILED.**

### 11.4 What the seat confirmed as sound

The phantom `A4-legacy` closure; `E_CONDITION_UNEVALUATED`'s per-context split, which does
**not** launder a tier-1 non-pass into byte-verified coverage; the tier-1 **684 / 1059**
boundary and its placement at the acceptance predicate; the backfill sidecar's non-mutating
design and its honest "unchanged since `C`" limit; `relocated-only` genuinely disabling tier 1
with no surviving fallback or tie-break; the row-31 delimiter repair; row 33's
fourteen-ancestor check; and the `G-scope-1` integration-base re-pin, whose excluded-path set
is identical and therefore no weaker. None of these is disturbed by the §0.7 pass.

### 11.5 Consequences for the record already written

`d5_verdict_preserved: true` **stays true**: the terminal D.5 verdicts (codex `Request
changes`, glm `Concur`, against `0e8146d`) are untouched — this advisory seat reviewed a newly
pinned target and did not reopen the closed board, so `round_4_run: false` also stays
accurate. `externally_reviewed` moves from `false` to **`advisory-only`**, on evidence: one
external seat did review revision 4, advisorily and non-certifyingly. §10.5's statement that
`externally_reviewed: false` "stays true as of this writing" was true when written and is left
unedited; this section supersedes it forward.

Also recorded in `review-board/wave-1-evidence-rfc/route-readiness.yaml`
(`d6_gate.row_25_terminal_re_review_outcome`), in RFC §0.7, in
`review-board/wave-1-evidence-rfc/final-approval.md` (the §0.7 pass section and rows 25–27,
30, 32, 34), and in `post-board-evidence/r25-p1-falsification.txt`.

## 12. THE SECOND AUTHORIZED SEAT RAN — BOTH P1s CAME BACK OPEN, and D.6 row 25 is STILL FAILED (added 2026-07-27, supersedes forward only)

### 12.1 The second grant, and why it existed

The first grant authorized **one** seat, was consumed, and stated that no further round was
automatically authorized. The corrections at `3cb660a` therefore could not move row 25 without a
new maintainer decision. The meta-orchestrator did not infer one: it presented three options —
authorize another seat, record row 25 as waived-FAILED, or leave #260 unmerged — and the
maintainer authorized another seat, **with the risk on the record** that three consecutive rounds
had each found a real defect in the previous round's fix and a third seat plausibly finds a third.

The grant, verbatim: *"One further authorized seat, reviewing only the two new P1 blockers raised
by the first terminal re-review, and the corrections made to them."* Bounds carried verbatim into
`R25B-dispatch-intent.yaml`: `seats_authorized: 1`, `standing: advisory`, `certifying: false`,
`is_round_4: false`, `strict_p3_hold` unchanged (HELD), `issue_214_state: open`,
`further_round_authorized: false`, `row_9_effect: none`. Pinned target
`3cb660abe32d6b20f8d51f1bbe39f4ad36e51995`. The original A12 blocker was **out of scope and could
not be relitigated as a blocker**. The outcome rule was stated before the seat ran: **if either P1
remains open, row 25 stays FAILED.** The maintainer's own decision record is archived outside this
branch as `docs/logs/2026-07-27_pr260-row25-second-seat-grant-shellcheck-install.md` and is
referenced by name.

### 12.2 The verdict: `Request changes`. NEITHER P1 IS CLOSED.

The artifact is `review-board/wave-1-evidence-rfc/R25B-codex-verifier.md`, with dispatch intent,
dispatch result, prompt and raw transcript normalized alongside it; D.6 row **35** recomputes all
five sha256 values its own wrapper result records.

**P1-1 is not closed.** The narrow all-zero bypass genuinely closed, and the seat reproduced both
legs — AD1 refuses the zero declarations against a real corpus, AD8 against a genuinely empty one,
AD5 refuses `accepted: false` with empty errors — and AD3 genuinely refuses one real row padded
with fabricated siblings. But the seat ran the attack the ten conjuncts had no answer for: **the
artifact selected its own source.** A real, reachable, **irrelevant** one-row receipt file named
as `receipt_source`, with `1/1` coverage, one unique accepted outcome carrying empty errors and
all twelve condition names, reconciling totals, the literal mode and the correct publication tuple,
satisfied **every one of AD1–AD10 while checking zero rows of the deliverable step 6 deletes.** And
`E_CONDITION_UNEVALUATED` was still launderable at the artifact boundary, because AD6 proves twelve
**names** occur once each and records no per-condition **result** or proof. The seat's continuing-P1
statement is quoted verbatim in `route-readiness.yaml` →
`d6_gate.row_25_second_terminal_re_review_outcome.p1_1_continuing_statement_verbatim`.

**P1-2 is not closed.** The operative-body test defined "operative" as everything after the first
`## 1. Status and scope`, so it included §§14–17 and every Appendix and parsed no Markdown
structure. **MUT-E** moved the four closure signatures into a fenced block under the Appendices and
**row 32 admitted it**; **MUT-F** kept every AD heading and searched fragment, appended one
maintainer-exception sentence to AD1, and **row 34 admitted it**. Row 34 was largely ceremonial.

### 12.3 Two findings came back POSITIVE, and they are recorded rather than dropped

- **Row 30's new factual claim is TRUE at this head, independently verified.** The seat extracted
  all four invariant surfaces from `9bd52d8` and HEAD, normalized them as the row does, computed
  character opcodes, found only `equal` plus exactly one `insert` per surface, confirmed each
  inserted run mentions `sidecar`, and **recomputed all four sha256 digests as matching** the row's
  pins.
- **Row 32's re-base from `9bd52d8` to `d2739e5` was challenged as a tautology, tested, and
  CLEARED.** The seat was specifically directed to check whether byte-identity became true only
  because the base moved past the commit that changed the bytes. It did not: `d2739e5` is after
  those sidecar changes, and the claim row 32 makes is the narrower one about the later §0.6 pass.
  Appropriate and disclosed.

Four brief checks came back **clean**: rows 26–27's corrected wording is honest;
`open_findings_at_terminal: 1` honestly preserves the immutable D.5 board count without netting
the two new P1s against the superseded finding; `externally_reviewed: advisory-only` is
evidence-supported and correctly not rounded up to strict-P3; and gate integrity held at the
reviewed head — with the seat's caveat kept, that **a passing gate total does not cure the class
defect in rows 32 and 34**.

### 12.4 What this does to row 25 — nothing, and it says so

- **Row 25 is FAILED.** The grant's outcome rule is explicit and both P1s remain open.
- **Both continuing P1s are FIXED in the §0.8 pass, and that cannot move the row.** The second
  grant authorized one seat, that seat is **consumed**, and it states that no further round is
  automatically authorized. **A third seat requires a fresh maintainer grant, and none exists.**
  Fixing a finding is not having the fix reviewed — this document's §8 exists because that
  distinction was collapsed once, and §11.3 refused it a third time. This is the **fourth
  consecutive round** in which a review found a real defect in the previous round's fix.
- **Row 9 is untouched and also still FAILED.**

### 12.5 What was fixed, and what is left open and disclosed

Fixed: RFC §12.1.1 is now a closed **thirteen**-conjunct predicate AD1–AD13, adding AD11 (the
**gate** enumerates the receipt corpus, set-equal to `receipt_source[]`, blob-oid matched, at the
removal commit's parent), AD12 (acceptance **recomputed** from a per-outcome `conditions[]` record
per A1–A12, with `conditions[]` governing) and AD13 (each result carrying a proof the gate
**re-derives**); §12.1 step 5 gates on the thirteen by name. D.6 rows 32 and 34 stop grepping and
call a committed structural predicate whose sha256 each row verifies, with every conjunct body
pinned. Row 30's conclusion is narrowed to what bytes can prove.

**Left open and disclosed rather than papered over:** AD11's enumeration is only as authoritative
as the deliverable manifest it reads, and this design does not verify manifest authority; a sha256
pin proves the reviewed bytes did not **move** and cannot distinguish weakening from strengthening,
so there is no mechanical test here for "this prose is not semantically weaker"; and AD1–AD13
remain a **requirement**, not a **mechanism**, because this lane ships no resolver, CLI or
verification mode (N1, N2, N6) — which RFC §12.1.1 now states in the document.

`d5_verdict_preserved: true` and `round_4_run: false` both **stay true**: this seat also reviewed a
newly pinned target under a separate grant and did not reopen the closed board.
`externally_reviewed` stays **`advisory-only`** — two advisory seats are still not a certifying
review, and both returned `Request changes`.

Also recorded in `review-board/wave-1-evidence-rfc/route-readiness.yaml`
(`d6_gate.row_25_second_terminal_re_review_authority` and `…_outcome`), in RFC §0.8, in
`review-board/wave-1-evidence-rfc/final-approval.md` (rows 25, 30, 32, 33, 34, 35), and in
`post-board-evidence/r25b-p1-falsification.txt`.
