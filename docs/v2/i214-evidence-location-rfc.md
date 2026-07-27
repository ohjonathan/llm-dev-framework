---
id: v2-i214-evidence-location-rfc
type: atom
role: design-rfc
bundle: llm-dev-v2
status: design
revision: 4
date: 2026-07-25
target_release: unassigned
ship_now: false
issue: 214
inputs:
  - docs/v2/v2-proposal.md
  - docs/review-board-archival-policy.md
  - docs/specs/i129-capture-spec.md
related:
  - v2-i66-signed-provenance-rfc
  - i129-capture-spec
---

# RFC (design-only): evidence location — relocating the lifecycle evidence corpus out of the product tree (#214)

> **Design-only. Ships no relocation, no resolver, and no product code in
> this lane.** This RFC records the design for moving the lifecycle evidence
> corpus (`review-board/` and its `.raw/`, `.prompts/`, `.route-attestation/`
> subtrees) out of the product tree while keeping it in-repo and mechanically
> verifiable. It moves **no** evidence file, changes **no** receipt, adds
> **no** `verify-all` fixture beyond this document, and claims **no** runtime
> migration. Implementation is contingent on explicit maintainer
> authorization. Until that authorization lands, `review-board/` remains the
> live, authoritative, product-tree evidence corpus and every existing
> verifier reads it exactly as today.

## 0. Revision history and board disposition

### 0.1 Revision 2 — B.1 advisory board disposition

Revision 1 (`bcf3bbe`) went to a B.1 advisory design board. **Both** non-author
seats returned `Request changes`. Two independent families identified
**receipt→artifact laundering** as P1 by *different* routes — codex via
historical SHA-only lookup, glm via duplicate-content join. That convergence is
treated here as a **confirmed structural hole**, not a difference of opinion.

Revision 2 makes five changes, of which two are outright retractions:

1. **§4–§5 — identity is now provenance-bound.** A content hash alone cannot
   bind a receipt to the artifact a specific dispatch produced. Identity is now
   an **occurrence** identity keyed by `(run_id, slot)` and sealed by a
   canonical descriptor that binds provenance *and* bytes. Resolver acceptance
   requires provenance agreement, not byte-equality. The laundering hole is
   closed at the acceptance criterion, not mitigated by convention.
   *(Superseded in part by §0.2: this closed the hole against a resolver and a
   receipt-holder, not against a publisher. G6 is retracted in revision 3.)*
2. **§7 — the absolute crash-safety guarantee is RETRACTED.** Revision 1's
   "orphan, never a dangling receipt" was not achievable as written. It is
   replaced by two precisely scoped properties plus an explicit residual-gap
   list. A weaker honest claim is strictly better than an unachievable strong
   one.
3. **§4/§5 — the false relocation invariant is RETRACTED.** Revision 1 claimed
   identical bytes yield byte-identical identity tuples. That was false (both
   seats, correctly). The true invariant is stated instead — and the
   *non*-invariance across re-publication is now load-bearing, because it is
   what makes laundering detectable.
4. **§12 — migration verification-preservation is bounded honestly.** Rollback
   is verification-preserving in full. Forward migration past product-tree
   removal is **not** old-verifier-compatible; that is stated plainly instead of
   promised. "Backward-compatible by construction" is retracted.
5. **§6 — namespace/retention claims are tied to a forge capability preflight**
   that must pass before migration is authorized, replacing declarative
   assertions about what a host enforces.

Findings dispositioned individually in **Appendix A**: 11 findings and nits
**fixed as filed**; 3 where the finding is accepted but the reviewer's proposed
*remedy* is rebutted as unworkable; 3 where a stated *premise* is rebutted with
code and corpus evidence (the finding still fixed); 1 where the *emphasis* is
corrected. Nothing is conceded reflexively and nothing is dismissed without
argument. §11 also records one obstacle **neither seat identified** (R3).
Measured corpus statistics that make these claims checkable are in
**Appendix B**; every number in this RFC is reproducible from the measurements
recorded there.

### 0.2 Revision 3 — D.2 board disposition

Revision 2 (`eee01b3`) went to a D.2 design board. The verdicts split: **glm
(alignment) returned `Concur`**, finding its own B.1 P1 and codex's P1-1
discharged and retracting three of its B.1 framings; **codex (peer) returned
`Request changes`** with two remaining P1s. codex accepted the crash-safety
retraction as "honest and materially complete," accepted the ref-topology, CAS,
fetch, and preflight corrections, accepted that R3's effective restriction is
sufficient, and confirmed design-only discipline holds. Where glm retracted, this
revision does not re-litigate.

**Both remaining P1s are conceded.** Neither is rebutted, because both are
correct, and one of them falsifies revision 2's strongest stated goal.

1. **§§3, 4.4, 8.1, 13.1–13.2 — publisher-side laundering. G6 is RETRACTED.**
   codex showed that all three "independent barriers" of revision 2 bind **the
   descriptor**, and the descriptor is authored by the publisher — so whoever
   *mints* it satisfies all three by construction, and A1–A10 pass for a
   publisher that copies A's byte-identical blob to B's derived address and mints
   B's descriptor. This is right. Revision 2's B.1 fix closed resolver-side and
   receipt-side substitution; it never constrained a malicious or buggy
   *publisher*. G6 ("a receipt can never be satisfied by an artifact of different
   provenance, even when the bytes are identical") is **not achievable at the
   unsigned/consistency rung** and is withdrawn (§3, §4.4). It is replaced by a
   bounded claim: identical-byte origin is **declared and cross-checked, never
   proven** (§13.2). Revision 3 additionally adds the two cross-checks that
   revision 2 was missing — a receipt-side byte comparison (A11) and a
   **pre-publication origin anchor** rooted in committed history that a publisher
   cannot forge (§4.6, A12). Those close the *adjacent* cases — a declared hash
   diverging from the receipt's own, and bytes that were **never** at the row's
   recorded path at all — and they explicitly do **not** close the byte-identical
   case itself. §4.4.1 walks all twelve conditions and shows the publisher passing
   every one; §4.6 states why no byte-rooted anchor can ever separate
   byte-identical origins. G6 is not restored.
2. **§§2.1, 4.1–4.2, 5.3, 10.2 — forward occurrence uniqueness.** codex is right
   that a snapshot measurement was being used as a forward invariant. The
   measured `run_id` 353/353 and `(run_id, slot)` 1743/1743 are now scoped
   explicitly to **bounded historical migration eligibility** over a frozen,
   enumerated legacy corpus (§2.1, §10.2, U5). Forward uniqueness is specified as
   a normative contract in the new **§4.5**: globally fresh `run_id` allocation
   with a CSPRNG nonce (U1), a declared and fully enumerable uniqueness domain
   whose incompleteness aborts rather than narrows (U2), collision refusal before
   receipt creation (U3), and an explicit decision that **re-execution is a new
   occurrence** while **re-publication is the same occurrence and must be
   idempotent** (U4). codex's point that "A10 failing closed is not uniqueness"
   is conceded verbatim in U5.

Revision 3 also fixes §11/§13.6/§15/A.3's "truncated capture" to
"**hygiene-bearing** capture" (codex §6, glm P2-2 — the same defect from two
seats), and labels §7.2's non-atomic publication procedure **informative and
non-normative**, since §6.3's preflight never selects it (codex §3).

Two further defects were found while adjudicating these, and **neither seat
raised either**: revision 2 never compared a descriptor's `content.hash` against
the **receipt's own recorded sha256** (A11 closes it), and 1059 of 1743 slot
citations carry **no receipt-recorded sha256 at all**, which is why the §4.6
anchor is load-bearing rather than decorative (Appendix B.6).

Findings are dispositioned individually in **Appendix C**. D.5 is the terminal
round for this lane: there is no Round 4, so anything still open at D.5 ends the
board with open findings and a maintainer decision.

*(Corrected in revision 4 — see §0.3. Item 1 above describes §4.6/A12 as a
"**pre-publication** origin anchor rooted in committed history that a publisher
cannot forge." That characterisation is **withdrawn**: A12 is a verification-time
history-existence check with no ordering guarantee. Revision 3's text is left
standing as the reviewed record; §4.6's `R4-A12-SCOPE` paragraph and Appendix D
are the correction.)*

### 0.3 Revision 4 — post-board correction (NOT a fourth round)

Revision 3 (`0e8146d`) went to the **D.5 terminal** board. **glm (verifier)
returned `Concur`. codex (verifier) returned `Request changes`** with one
remaining P1: §4.6/A12's claimed pre-publication origin anchor has no temporal or
snapshot binding. Three rounds is the hard ceiling; **there is no Round 4**, so
that verdict stands as filed and is not superseded by this revision.

Revision 4 is a **post-board author correction** made under maintainer authority
after the board closed. It is **not** a review round, it was **not** dispatched
to any provider, and it carries **no** external re-approval. The D.5 record
remains: **codex `Request changes`, glm `Concur`**.

**The single change:** the D.5 P1 is **conceded and dispositioned by retraction**
of the overclaim, not by adding a mechanism. §4.6's title, its "already existed
in committed history before publication" framing, its "history rewrite plus a
force-push" forging cost, and its "publisher-unforgeable" conclusion are all
withdrawn. A12 is restated as a **verification-time history-existence check**
(`R4-A12-SCOPE`, §4.6) whose residual force holds only against an actor lacking
write authority over the declared product-ref set — recorded as a non-claim
(N12) and a bounded preflight handle (H9), never as a verified property. §4.6
also records why a frozen pre-publication cutoff is *not* specifiable at this
rung: every candidate witness of "before" is authored by the same actor, and an
unforgeable one requires the #66 signed/timestamped rung.

This is the third retraction in this RFC's history and the same move each time:
§7.1's crash-safety guarantee (revision 2), G6 (revision 3), and now A12's scope
(revision 4). An honest bounded claim beats an unachievable strong one — and the
D.5 verifier said so directly ("P1a's honest retraction is an acceptable
disposition"), which is the precedent this correction follows.

Surfaces corrected: §0.2 (note above), §1 in-scope wording, §3 G6′, §4.4.1, §4.6,
§8.1's A12 availability prose, §12.2, §13.2, N12 (§14), H8/H9 (§15), §17, and
Appendix C.1's note. Appendix D dispositions the finding in full. Revision 3's
reviewed text is retained wherever it is a historical record and is marked
corrected rather than silently edited.

### 0.4 Revision 4 (continued) — maintainer falsification-review corrections (still NOT a round)

A **maintainer falsification review of PR #260** (head `58412e3`) returned `Request
changes` on the closeout, with two findings against this document. Like §0.3 these
are **post-board author corrections under maintainer authority**: **no Round 4 was
run**, no provider was contacted, and revision 4 remains externally unreviewed. Both
findings are **conceded**; neither is rebutted, because both are correct and both
were self-inflicted overclaims of the same kind §0.3 already retracted once.

1. **§8.1 tier 1 — a predicate that was simultaneously mandatory and unsatisfiable.**
   Revision 3 required "**A3, A4** — recorded sha256 and size match" at tier 1 and
   called the contract "unchanged". But receipts record **no size field at any slot on
   any row** (A4 satisfiable by 0 of 1743 citations), and **1059 of 1743** slot
   citations carry no receipt sha256 (A3 satisfiable by 684). As written, mandatory
   A3/A4 **reject the entire historical corpus** — the corpus this RFC exists to
   migrate. §8.1 now states the legacy predicate honestly: **A4 is removed from the
   tier-1 predicate**; **A3-legacy is mandatory wherever a hash exists and reported
   `unevaluated` where none does**; the two row classes and what each does **not**
   prove are tabulated; the claim that A11 is subsumed at tier 1 is corrected to
   *subsumed only where A3-legacy is evaluable*; and a recorded **hash/size backfill**
   procedure is specified as the route that makes the 1059 rows byte-verifiable, with
   §12.2 forbidding any row from being counted byte-verified on a hash it does not
   have. **This pass's own backfill procedure was itself defective — it wrote into the
   receipt row and so violated I5 — and is corrected in §0.5. Read §8.1, not this
   summary, for the procedure of record.** Conditionality at tier 1 does not reopen the §4.4.1 substitution gap — that
   gap is *cross-address*, and tier 1 admits exactly one address — and A3/A4 stay
   unconditionally mandatory at tiers 2–3.
2. **§12.1 — migration preflight could pass entirely through the tier it is about to
   delete.** Step 4 verified "every receipt row resolves under A1–A12" *before* the
   legacy copies were removed, while §8.1's resolution order puts the still-present
   legacy path **first**. So every row could resolve at tier 1, where A5–A8, A11 and
   A12 are never exercised, and the first relocated-tier failure would surface only
   **after** deletion removed the fallback. §12.1 now requires step 4 to run in a new
   **`relocated-only` verification mode** (§12.1.1) that disables tier 1 outright,
   treats tier-1-only resolvability as `E_RELOCATED_UNRESOLVED`, and treats any
   `unevaluated` condition as a failure; and a new **step 5 removal gate** admits the
   deletion commit only against a recorded relocated-only result covering 100% of
   rows and slots with zero failures. A default-mode run does not gate.

Surfaces corrected in this pass: **§8.1** (tier-1 acceptance predicate, the two row
classes, the backfill procedure, the narrowed A11-subsumption claim), **§8.2** (new
`E_RELOCATED_UNRESOLVED`), **§12.1** (steps 4–6 plus new **§12.1.1**), **§12.2** (the
byte-verified coverage condition, and the retracted "remains fully verifiable there"),
and **§13.1** (the tamper-evidence `sha256` + `size` binding is now explicitly scoped to
tiers 2–3, because no receipt records a size). No goal is restored, no non-claim is
withdrawn, and the design remains **design-only** — `relocated-only`, the backfill
procedure and the removal gate are requirements on whoever implements migration, not
behavior this lane ships (N1, N2, N6).

### 0.5 Revision 4 (continued) — round-2 maintainer falsification re-review (still NOT a round)

A **second maintainer falsification review of PR #260**, against head `9bd52d8`,
returned `Request changes` with two P1s. One of them is against this document, and it
is a **self-inflicted internal contradiction introduced by the §0.4 pass itself** —
the fix broke an invariant while repairing a predicate. Same posture as §0.3 and
§0.4: **post-board author correction under maintainer authority, no Round 4 run, no
provider contacted, revision 4 still externally unreviewed.** Conceded, not rebutted.

**The finding.** §8.1's backfill — the *only* route this document offered to make the
**1059** unhashed tier-1 citations byte-verifiable — instructed the implementer to
write hash, size, commit and timestamp **into each historical receipt row**. That
contradicts four places in this same document: **I5** (§3), **§10.2**, the **§12.3**
guarantee row, and **N5**. It also reinstated, in a new place, precisely the
capability the B.1 board forced out of handle **H2** for the same reason. A
non-negotiable invariant cannot have a silent exception buried in the procedure that
depends on it.

**The correction, and why it is option 1 of the two available.** The backfill now
lands in a **separate append-only sidecar** —
`manifests/evidence-backfill/<deliverable_id>.<UTC>.jcs`, schema
`evidence-hash-backfill/1` — keyed by the §4.2 occurrence key `(run_id, slot)`,
referencing the receipt file **by blob and commit oid only**, with the receipt's blob
oid provably unchanged across the operation. **No contract is re-scoped**: I5 already
mandated "computed at verification time or recorded in a separate append-only
artifact", §10.3 already established the non-mutating index shape this reuses, and H2
was already defined as a tool that never writes into a receipt. The alternative —
re-scoping I5 and every guarantee that depends on it (§10.2, §12.3, N5) — was
**rejected**: it would reopen a non-negotiable invariant, invalidate a guarantee the
board relied on, and require fresh external review of a weaker contract, all to avoid
adding one sidecar that the invariant already asked for. A sidecar carries the binding
perfectly well, because the binding is keyed by occurrence identity and not by
location. Nothing about the **strength** of the backfilled binding changes: it is
still weaker than a capture-time hash, the interval between capture and `C` is still
unbound for those 1059 citations, and only **#66** reaches capture-time binding.

Surfaces corrected in this pass: **§8.1** (the backfill procedure and its sidecar
schema/rules), **§3 I5** (the two append-only artifacts named exhaustively), **§8.2**
(`E_BINDING_CONFLICT` widened to the sidecar), **§10.2** (backfill named as
receipt-non-mutating), **§12.2** (a sha256 must be *available to the gate*, from the
row or the sidecar, and the gate must record which), **§12.3** (guarantee row
annotated), **§14 N5** and **§15 H2** (clause d). No goal is restored, no non-claim is
withdrawn, no invariant is re-scoped, and the design remains **design-only** (N1, N2,
N6).

### 0.6 Revision 4 (continued) — final pre-review pass, and a maintainer-authorized terminal re-review (still NOT a round)

**Posture, unchanged from §0.3–§0.5.** Post-board author correction under maintainer
authority. No Round 4 of the closed D.5 board was run, dispatched or requested, no
provider was contacted in this pass, and revision 4 is externally unreviewed as this pass
is written. `revision: 4` is deliberately **not** bumped: this is the same revision being
made internally consistent before it is pinned, not a new one.

**Why there is a fourth correction pass at all.** The §0.4 and §0.5 passes each repaired a
reviewer-found defect and each left a smaller one behind in the text it added. This pass is
a self-audit of exactly those two additions, and it found three internal defects — all of
the same family as the findings that produced §0.4 and §0.5: a condition asserted that no
predicate defines, a class the document leans on but never types, and an artifact a
destructive gate depends on but never names. None was reported by a reviewer. None is a new
claim; each is a hole in a claim already made.

1. **A phantom `A4-legacy` in the backfill procedure (§8.1).** Step 5 said "A3-legacy and
   A4-legacy then become mandatory-and-evaluable". **There is no `A4-legacy` condition
   anywhere in this document** — §8.1 *removes* A4 from the tier-1 predicate in the same
   section, because no receipt records a size for any slot on any row. The §0.4 pass deleted
   the condition and the §0.5 pass then promoted it back to mandatory, six paragraphs away.
   That is the §0.4 defect recurring in the §0.5 text. Corrected: the post-backfill
   condition is named **A3-sidecar**, defined where the tier-1 predicate is defined, marked
   explicitly weaker than A3-legacy, and **backfill does not reinstate A4 at tier 1** — the
   sidecar's `size` is a cheap pre-filter over the same bytes the hash already covers, never
   an acceptance condition the receipt could not carry.
2. **`unevaluated` was load-bearing in three places and typed in none (§8.2).** §8.1's
   A3-legacy, §12.1.1's `relocated-only` mode and §12.2's eligibility gate all turn on it,
   and §8.2 — this document's "typed, fail-closed" taxonomy — had no entry for it. The class
   that decides whether **1059 of 1743** citations count as byte-verified cannot be an
   untyped English word in prose. Corrected: **`E_CONDITION_UNEVALUATED`** is added to §8.2,
   with its disposition stated **per context**, because it honestly is not the same outcome
   in all three and collapsing them would be its own overclaim.
3. **The `relocated-only` result artifact gates a deletion and had no name (§12.1.1).**
   §12.1 step 5 admits the removal commit only against "a recorded `relocated-only`
   verification result", and §12.1.1 described that artifact's contents while giving it no
   path, no schema and no owning handle — unlike its two siblings, the §10.3 binding index
   and the §8.1 backfill sidecar, which have all three. A gate on an unnamed artifact is a
   gate on prose. Corrected: the artifact is
   `manifests/evidence-relocated-only/<deliverable_id>.<UTC>.jcs`, schema
   `evidence-relocated-only-verification/1`, and **H1** is named as the handle that emits it.

**No invariant moved in this pass, and that is mechanically checked rather than asserted.**
**I5** (§3), **§10.2**, the **§12.3** guarantee row and **N5** are byte-identical to
`d2739e5`, the head this pass started from; D.6 gate row 32 extracts all four surfaces from
both revisions and compares their bytes, so the claim is checked rather than trusted.
**Corrected in the §0.7 pass — the earlier wording of this paragraph was false.** It said
the same four surfaces were byte-identical to **`9bd52d8`**. They are not: the §0.5 pass had
already added the hash-backfill-sidecar annotation to every one of them, so their bytes
differ from `9bd52d8` by construction. What actually holds across `9bd52d8`..HEAD is the
weaker and **true** property D.6 gate row 30 now states and tests: **no character of any of
the four surfaces was deleted or modified, and the total addition to each is exactly one
enumerated sidecar annotation, pinned by sha256.** That is still enough to prove option 1
was taken (fix the procedure) and not option 2 (re-scope the invariants) — it is simply the
claim the evidence supports. No goal is restored, no non-claim is withdrawn, no condition is
weakened, and the design stays **design-only** (N1, N2, N6).

**One mechanical consequence that changes a gate row rather than the design.** This pass
merges `origin/main` at `35c2320` into the lane branch — a **merge**, never a rebase, so
every prior commit remains an ancestor. The lane's D.6 scope predicate measured its delta
from the pre-merge wave base `4e3330cc`, which after the merge attributes 63 files
belonging to other lanes to this one. The predicate is re-based onto the integration commit
`35c2320` so that it measures this lane's delta and nothing else; the excluded-path set is
unchanged, so the row is no weaker. See `review-board/wave-1-evidence-rfc/final-approval.md`
row 1.

#### 0.6.1 The maintainer's exceptional terminal re-review authority (recorded verbatim)

D.6 row 25 has been **FAILED** since the §0.4 pass, on the canonical `blocker-closure`
predicate: the terminal D.5 codex verdict still carries an open P1, and §8 of
`review-board/wave-1-evidence-rfc/A12-post-board-disposition.md` records that only a fresh
external review or an explicit maintainer override of the gate semantics can close it. The
maintainer has now granted the first of those routes in a **deliberately bounded** form.
The grant, verbatim:

> One Codex verifier re-review is authorized against a freshly pinned PR #260 target. It
> must review the original A12 blocker and the complete post-D.5 RFC delta. It is advisory
> and non-certifying: strict-P3 remains held, #214 remains open, and no further round is
> automatically authorized. A clean verdict may supersede the original Codex blocker for
> D.6 row 25. A new blocker or `Request changes` leaves row 25 failed.

**Precedent.** #122 / PR #235, where the maintainer authorized an exceptional re-review
beyond the Round-3 ceiling. That is the recognized shape for this: an authorized single
seat against a freshly pinned target, never a fourth round of a closed board.

**What it is, stated so it cannot be rounded up.** **One** seat. **Advisory.**
**Non-certifying.** It does not create a Round 4 — the closed D.5 board is not reopened and
the seat reviews a newly pinned target, so `round_4_run: false` remains accurate in the A12
disposition record. It does not lift the strict-P3 hold, which requires a third route-ready
non-author family and is untouched here. It does not close #214. It authorizes no follow-on
seat: if the authorized seat files a new finding, the next step is a maintainer decision,
not another round.

**What it can and cannot do to row 25.** A **clean verdict may supersede the original codex
blocker for D.6 row 25** — that is the maintainer's sentence, and it is the only thing that
may move the row. **`Request changes`, or any new blocker, leaves row 25 FAILED.** Row 25 is
recorded **FAILED at this head** and stays that way until the authorized seat's verdict is
on the record; marking it otherwise in advance is precisely the overclaim §0.4 exists to
correct. **Row 9 is independent of all of this and also remains FAILED** — it closes only on
a published exit-0 `verify-all` run at the final head.

**Where this is recorded, and what is deliberately *not* rewritten.** The decision is
recorded in `review-board/wave-1-evidence-rfc/A12-post-board-disposition.md` §10, in
`review-board/wave-1-evidence-rfc/route-readiness.yaml` under
`d6_gate.row_25_terminal_re_review_authority`, and in
`docs/retros/wave-1-evidence-rfc-retro.md`. The maintainer's own decision record is archived
outside this branch as
`docs/logs/2026-07-26_review-pr259-r4-pr262-merge-grant-pr260-row25-auth.md` in the
maintainer's checkout; it is referenced by name, and its contents are neither reproduced nor
paraphrased here. Every earlier statement in this document that **no Round 4 had run** was
true when written and is **left standing unedited** — this record supersedes forward only,
and says so rather than quietly revising what those statements said.

### 0.7 Revision 4 (continued) — the authorized terminal re-review returned `Request changes`; its two new P1s are corrected here and row 25 stays FAILED (still NOT a round)

**What came back.** The single maintainer-authorized advisory codex verifier re-review of
§0.6.1 ran, and it is on the record verbatim as
`review-board/wave-1-evidence-rfc/R25-codex-verifier.md`, with its dispatch intent, dispatch
result, prompt and raw transcript alongside it. Two things happened at once, and neither is
permitted to obscure the other:

1. **The original A12 blocker is SUPERSEDED.** The seat's own words: "My original A12
   blocker is **superseded**. The retraction is complete and internally consistent." It
   confirmed that §4.6 withdraws all three challenged properties — pre-publication
   existence, a rewrite-plus-force-push forging cost, and publisher-unforgeability — that
   the fast-forward attack is now stated explicitly, that the 1059-row boundary is carried
   into §§4.4.1, 8.1, 12.2, 13.2, N12, H8 and H9, and that the cutoff-unspecifiability
   reasoning is **sound**: it went looking for an in-repo ordering witness against an actor
   able both to publish and to fast-forward the declared product refs, and found none.
2. **The verdict is `Request changes`, with two NEW P1 blockers.** Under the maintainer's
   grant — "A new blocker or `Request changes` leaves row 25 failed" — **D.6 row 25 remains
   FAILED**, and **no further round is authorized**. Supersession of the original finding
   does not carry the row; the verdict carries the row, and the verdict is
   `Request changes`.

**Both new P1s are corrected in this pass, and correcting them does NOT pass row 25.** The
grant authorized **one** seat and that seat has been consumed. Fixing a finding is not the
same as having the fix reviewed — this lane has now been wrong about exactly that
distinction twice (§0.4, and the disposition-as-closure defect §8 of the A12 disposition
corrects). **Row 25 moves only on a further seat the maintainer authorizes.** Row 9 is
independent and also remains FAILED.

1. **The deletion gate was bypassable by an empty artifact (§12.1 step 5, §12.1.1).** The
   admissibility test checked four equalities that an artifact declaring nothing at all
   satisfies: `rows_total: 0`, `rows_checked: 0`, `slots_total: 0`, `slots_checked: 0`, an
   empty `outcomes` array, all-zero error totals and the current `ref_tip` passed every one
   of them while checking **not one receipt row** — and step 5 would then have admitted the
   commit that **destroys the legacy evidence**. The seat's summary of why the §0.6 fix was
   not enough is exact: naming the artifact converted prose into a file, but did not bind
   that file to the asserted property. **Corrected:** §12.1.1 now states admissibility as a
   **closed ten-conjunct predicate AD1–AD10** — independently derived totals (AD1), one
   unique `accepted: true` outcome with empty `errors` per cited `(run_id, slot)` (AD3–AD5),
   outcome cardinality bound to coverage (AD4), every required condition evaluated exactly
   once (AD6), totals reconciled to the outcomes (AD7), a non-zero floor so an empty corpus
   cannot pass vacuously (AD8), a literal `relocated-only` mode no default-mode run can ever
   satisfy (AD9), and the publication about to become authoritative (AD10). Step 5 is
   rewritten to gate on that conjunction rather than on the phrase "covers 100%".
2. **Two D.6 gate rows did not execute the claims printed in their prerequisite cells
   (rows 30 and 32).** Both normalized whole documents and tested only that selected
   sentence fragments occurred in both revisions. They never extracted and compared the four
   invariant surfaces, so a weakening sentence appended to I5, §10.2, the §12.3 guarantee row
   or N5 passed unnoticed while every searched fragment was retained; and they allowed the
   closure signatures to occur **only** in this revision-history section rather than in the
   operative predicate, taxonomy and gate. **And row 30's literal claim was false** — so was
   this document's §0.6 restatement of it, corrected above. **Corrected in
   `final-approval.md`:** both rows now extract the four named surfaces from both revisions
   and compare them structurally; row 30 asserts the weaker **true** property (no character
   deleted or modified since `9bd52d8`, additions exactly one sha256-pinned annotation per
   surface) and row 32 keeps byte-identity, which does hold across `d2739e5`..HEAD; and both
   now require the closure signatures in **operative** locations, with the whole of §0
   excised before the check.

**Also recorded, per the seat, without rounding it up.** D.6 rows 26–27 prove preservation
and agreement **between the committed documents** — that the six preserved per-seat files
hash to the recorded inventory and that their records deep-equal the canonical merged
records. They do **not** prove the wrapper emitted the complete original row: the hash
inventory and the preserved files were committed together, and no independent wrapper-owned
attestation binds the pre-copy bytes. The gate prose is corrected so it no longer rounds
document agreement up to wrapper-origin or wrapper-completeness evidence.

**What the seat confirmed as sound, and this pass therefore does not touch.** The phantom
`A4-legacy` closure; `E_CONDITION_UNEVALUATED`'s per-context split (it does not launder a
tier-1 non-pass into byte-verified coverage); the tier-1 684/1059 boundary and its placement
at the acceptance predicate; the backfill sidecar's non-mutating design and its honest
"unchanged since `C`" limit; `relocated-only` genuinely disabling tier 1 with no surviving
fallback or tie-break; the row-31 delimiter repair (33 rows, contiguous, nine manifest
prerequisites reconciled); row 33's fourteen-ancestor check; and the `G-scope-1`
integration-base re-pin, whose excluded-path set is identical and therefore no weaker.

**Posture, unchanged.** No Round 4 was run: the closed D.5 board is not reopened and the
re-review seat reviewed a newly pinned target. `revision: 4` is not bumped. Strict-P3 remains
held, #214 remains open, and **D.6 rows 9 and 25 are both FAILED**.

### 0.8 Revision 4 (continued) — a SECOND authorized re-review returned `Request changes`; BOTH §0.7 corrections were still defective, are fixed here, and row 25 stays FAILED (still NOT a round)

**What came back.** The maintainer issued a **second**, separate grant on 2026-07-27 — one
further seat, scoped to **only** the two P1 blockers the first re-review raised and the
corrections made to them, pinned to `3cb660a`, advisory, non-certifying, `is_round_4: false`,
`further_round_authorized: false`. That seat ran. Its artifact is
`review-board/wave-1-evidence-rfc/R25B-codex-verifier.md`, with dispatch intent, dispatch
result, prompt and raw transcript normalized alongside it and every wrapper-recorded sha256
recomputing over the copied bytes. **Verdict: `Request changes`. Neither P1 was closed.** Under
the grant's own outcome rule — if either P1 remains open, row 25 stays FAILED — **D.6 row 25
remains FAILED**, this second grant is now **consumed**, and **no further round is
automatically authorized**. This is the **fourth consecutive round in which a review found a
real defect in the previous round's fix**, and the fix in this section does not and cannot move
row 25: fixing a finding is not having the fix reviewed.

1. **P1-1 was NOT closed: the ten conjuncts still admitted an artifact that checked nothing
   that matters.** The narrow all-zero bypass genuinely closed — the seat reproduced both legs
   (AD1 refuses the zero declarations against a real corpus; AD8 refuses them against a
   genuinely empty one; AD5 refuses `accepted: false` with empty errors) — and AD3 genuinely
   refuses one real row padded with fabricated siblings. But the seat ran a different attack
   and it worked: **the artifact SELECTED ITS OWN SOURCE.** With a victim deliverable whose
   rows are about to be deleted, an artifact naming a real, reachable, **irrelevant** one-row
   receipt file as `receipt_source`, `1/1` coverage, one unique outcome for that irrelevant
   `(run_id, slot)` marked `accepted: true` with `errors: []` and all twelve condition names,
   reconciling totals, the literal mode and the correct publication tuple, satisfied **every
   one of AD1–AD10 while checking zero rows of the victim.** AD1 and AD7 are mechanically
   different but not independent: both reconcile an attacker-coherent view without ever
   establishing that the selected source is the deletion target's complete corpus. Separately,
   `E_CONDITION_UNEVALUATED` remained **launderable at the artifact boundary**, because AD6
   proves twelve *names* occur once each and records no per-condition *result* or proof.
   **Corrected:** §12.1.1 is now a **closed thirteen-conjunct predicate AD1–AD13**. AD11 makes
   the gate enumerate the receipt corpus for `deliverable_id` **itself**, from the
   deliverable's manifest in the tree of the removal commit's parent, and requires **set
   equality** with `receipt_source[]` plus a blob-oid match per entry. AD12 requires a
   per-outcome `conditions[]` record — one `{ condition, result, proof }` per A1–A12 — and
   makes the gate **recompute** `accepted` and `errors[]` from those results, with
   `conditions[]` governing over `conditions_evaluated`. AD13 requires each result to carry a
   proof the gate **re-derives** from git objects and receipt bytes, and treats an
   unrecomputable proof as `unevaluated`, which AD12 turns into a refusal. §12.1 step 5 gates
   on the thirteen by name and adds two explicit non-gating shapes: a self-consistent artifact
   over a self-selected corpus, and an outcome naming conditions without carrying results.
2. **P1-2 was NOT closed: rows 32 and 34 tested substring presence, and substrings are
   bypassable.** The seat cleared two of this row-set's three parts, and both clearances are
   recorded rather than dropped. **Row 30's new factual claim is TRUE at this head,
   independently verified** — the seat extracted I5, §10.2, N5 and the §12.3 guarantee row from
   `9bd52d8` and HEAD, normalized as the row does, computed character opcodes, found only
   `equal` plus exactly one `insert` per surface, confirmed each inserted run mentions
   `sidecar`, and recomputed all four SHA-256 digests as matching the row's pins. **And row
   32's re-basing from `9bd52d8` to `d2739e5` was specifically tested for tautology and
   CLEARED** — `d2739e5` is after the sidecar changes row 30 separately measures, the claim row
   32 now makes is the narrower "the later §0.6 closure pass moved none of those invariants",
   and row 32 no longer claims the broader thing. What was still open is the **operative-body
   test**: it defined "operative" as everything after the first `## 1. Status and scope`, so it
   included §§14–17 and every Appendix, and it did not parse Markdown structure, fences,
   comments, headings, or the section a signature is defined in. The seat's **MUT-E** removed
   the four closure signatures from every pre-Appendix definition and appended them only inside
   a fenced `text` block under the Appendices; row 32 **admitted** it. Its **MUT-F** kept every
   AD heading and searched fragment and appended one weakening sentence to AD1; row 34
   **admitted** it. The seat's deeper point is the one that matters: patching a substring
   predicate keeps failing this way. **Corrected in `final-approval.md`:** rows 32 and 34 no
   longer grep. Both parse the document into fence-aware, comment-stripped sections and require
   each closure signature in the **specific section that defines it**, and row 34 additionally
   extracts each AD conjunct as a structural list item inside §12.1.1 and **pins its normalized
   body by sha256**, so an appended exception changes a digest and is refused rather than
   retained-and-ignored. Row 30's *conclusion* is also corrected: insertion-only plus pinned
   digests is **true evidence about bytes**, and the step from there to "no invariant was
   re-scoped" is a **reviewed human reading of four pinned strings**, not a mechanical proof;
   the row now says so.

**What the seat confirmed clean, recorded because it is evidence.** Rows 26–27's corrected
wording is honest and no longer claims wrapper-origin or wrapper-completeness.
`open_findings_at_terminal: 1` honestly preserves the immutable D.5 board count, with the two
new P1s recorded separately rather than netted against the superseded finding. Moving the
revision-4 disposition from `externally_reviewed: false` to `advisory-only` is supported by the
recorded artifact, intent, result, hashes and verdict, and is correctly **not** rounded up to
strict-P3. Gate integrity held — 34 rows, 32 passing, only rows 9 and 25 failed;
provider-limited lifecycle 0; strict-P3 1 with `manifest_valid`; re-adjudication 0 — with the
seat's own caveat retained here: **a passing gate total does not cure the class defect in rows
32 and 34**, which is why those two rows are rewritten rather than defended. Design-only
discipline held: no evidence relocated, no product code, no resolver or ref tooling, no
`verify-all` fixture, no runtime-migration claim, N1/N2/N6 real, handles bounded.

**Posture, unchanged.** Still no Round 4: the closed D.5 board is not reopened and this seat
reviewed a pinned target under a separate grant. `revision: 4` is not bumped. Strict-P3 remains
held, #214 remains open, **D.6 rows 9 and 25 are both FAILED**, and a **third** seat would
require a **fresh maintainer grant** that does not exist.

## 1. Status and scope

- **Status:** `design`. `ship_now: false`. `target_release: unassigned` —
  no implementation is scheduled by this lane; scheduling is a maintainer
  decision downstream of this RFC's design-complete disposition.
- **Issue:** #214 (framework, enhancement). Design-complete acceptance:
  this RFC is reviewed to design-complete; **no** evidence file is relocated
  by this lane; the issue is closed design-complete only under maintainer
  authority at the declared integration barrier.
- **In scope (design only):** the evidence identity model; the occurrence
  allocation, collision-refusal, and retry/replay contract (§4.5); the
  verification-time origin anchor and its stated limits (§4.6); canonical logical
  path grammar and derivation; the protected and fetchable reference
  namespaces and their forge preflight; the publication protocol and its
  honest crash-safety envelope; resolver acceptance/failure behavior;
  retention, garbage collection, and orphan cleanup; historical dual-read
  without rewriting evidence; composition with #129; migration and rollback
  boundaries; security and trust properties; explicit non-goals; and bounded
  implementation handles.
- **Out of scope (hard):** relocating or moving any evidence file; shipping
  any product code, resolver, or wrapper; adding a `verify-all` fixture beyond
  this doc; any claim that runtime migration shipped.

## 2. Problem and root cause

Lifecycle evidence is stored **inside the product tree** at fixed working-tree
paths, and receipts bind those paths by value. A receipt row in
`review-board/<deliverable>-receipts.yaml` pins, per run,
`output_artifact_path` + `output_artifact_sha256`, `stderr_path` +
`stderr_sha256`, `transcript_or_log_path`, and `dispatch_intent_path` /
`dispatch_result_path`. `scripts/verify-lifecycle.sh` requires each cited path to
**exist in the working tree**, and hash-matches it against the recorded sha256
**where the row records one**; `scripts/verify-family-dispatch.sh
--require-complete` recomputes sha256 over the declared capture paths.

**Byte pinning is partial, and that is measured, not assumed** (Appendix B.6).
Of the five slots, only two are hash-pinned by the receipt: `output_artifact`
(353/353 rows) and `stderr` (331/331 rows citing it). `transcript_or_log_sha256`
*is* accepted by `verify-lifecycle.sh` but is carried by **0 of 353** rows, and
`dispatch_intent_path` / `dispatch_result_path` have **no** sha256 field in the
receipt schema at all. So **1059 of 1743** slot citations pin a *path* and no
bytes. This matters later: for those citations the receipt supplies no
independent byte binding whatsoever, so anything a relocation design says about
byte integrity for them must come from somewhere other than the receipt (§4.6).

This produces the recurring **receipt↔evidence-drift** failure class:

- Evidence is append-only and grows by dozens of files per deliverable
  (650+ tracked files by v1.12.0; ~437 files / ~14 MB in one adopter per #129).
  In evidence-heavy adopter repos the corpus becomes ~94% of a PR's changed
  lines, drowning the reviewable product diff.
- Because path **and** hash are pinned by value, evidence **cannot be moved,
  archived, compressed, or pruned** without breaking mechanical
  re-verification. `docs/review-board-archival-policy.md` records the current
  tooling boundary exactly: `scripts/llm-dev rebind-artifact` rebinds
  *dispatch-result* rows only; **no receipt-rebinding command exists**, so any
  bulk move of receipt-cited paths fails `verify-lifecycle`.
- The product tree and the evidence corpus therefore share one namespace and
  one mutation surface, so routine evidence growth is indistinguishable, at the
  VCS layer, from product change.

**Root cause:** evidence identity is *location-coupled* (a mutable working-tree
path) rather than *occurrence-coupled*. The fix class is to give evidence a
**relocation-invariant occurrence identity** and a **resolver** that maps that
identity to bytes, so evidence can live outside the product tree while every
receipt stays mechanically verifiable and byte-stable.

### 2.1 Why content-addressing alone is not the fix (measured)

Revision 1 assumed sha256 could serve as the relocation join key. That
assumption is **empirically false on this repo's own corpus**. Measured over
`review-board/` at this commit (Appendix B):

| Property | Measurement |
| --- | --- |
| Evidence files scanned | 3965 |
| Distinct sha256 values | 2733 |
| sha256 classes containing **more than one** file | **745** |
| Files inside a multi-member class | **1977** (≈50% of the corpus) |
| Largest class: the **empty file** (`e3b0c442…b855`) | **293 files** |
| Receipt rows citing an `stderr_path` | 331 |
| Of those, rows whose `stderr_sha256` **is** the empty hash | **110** |
| `stderr_sha256` values shared across more than one run | 7 (max **110** runs on one hash) |

Half the corpus is content-ambiguous, and the single largest ambiguity class is
110 receipts deep. A sha256-keyed join is therefore not a narrow edge case — it
is ambiguous for the *typical* artifact. Empty stderr on a successful dispatch
is the **normal** case, not an anomaly, and it must stay permitted (§13.4).

Two facts make the fix tractable, and both are measured rather than assumed:

| Property | Measurement |
| --- | --- |
| Receipt rows in the historical corpus | 353 (41 receipt files) |
| Distinct `run_id` values | **353 — zero duplicates** |
| Occurrence keys `(run_id, slot)` | **1743 — zero duplicates** |
| Rows missing any of `run_id`/`deliverable_id`/`phase`/`round` | **0** |
| Distinct `transcript_or_log_path` / rows | 353 / 353 — **zero sharing** |
| Distinct `stderr_path` / rows citing one | 331 / 331 — **zero sharing** |

So the corpus is **content-ambiguous but occurrence-unique**. Identity must key
on the occurrence, and the data needed to do so is *already present in every
historical receipt row* — which is what lets §10 close the hole with **no
restamping and no re-hashing**.

**Scope of this measurement (corrected in revision 3, codex D.2 P1).** The
uniqueness numbers above are a **snapshot over an explicitly enumerated, frozen
legacy corpus**. They are evidence for exactly one thing: **bounded historical
migration eligibility** — a migration gate can freeze that corpus and verify
uniqueness over it once, before publishing (§12.2). They are **not** a forward
invariant, and revision 2 wrongly used them as one. Nothing in a measurement can
establish that a future retry, replay, or re-dispatch will not reuse
`(run_id, slot)`; only an allocation rule can, and revision 2 specified none.
Forward uniqueness is therefore specified normatively in **§4.5** (U1–U5) and is
the *only* basis on which this RFC claims it. Wherever this document calls
`run_id` "primary" or "unique," it means "primary under §4.5, and measured unique
over the frozen legacy corpus" — never "unique by nature."

## 3. Design goals and preserved invariants

**Goals.** (G1) Evidence identity survives relocation. (G2) The product PR diff
no longer carries the evidence corpus. (G3) Every existing certified lifecycle
remains verifiable byte-for-byte, with no receipt rewrite and no evidence
rewrite — **bounded** by §12.3: pre-removal, by any verifier; post-removal, by a
resolver-aware verifier only. (G4) A single resolver is the one source of truth
for producer and verifier. (G5) Rollback is always available and never destroys
evidence.

**(G6 — RETRACTED in revision 3.)** Revision 2 claimed: "A receipt can never be
satisfied by an artifact of different provenance, even when the bytes are
identical." codex falsified it at D.2 and was right. All three barriers of §4.4
bind **the descriptor**; the descriptor is authored by the publisher; so a
publisher that copies A's byte-identical blob to B's derived address and mints
B's descriptor satisfies every barrier and every one of A1–A10 by construction.
An absolute non-substitution guarantee is not obtainable without authenticity,
which this RFC explicitly reserves to #66 (I4). The claim is withdrawn rather than
weakened by adjective.

**(G6′, replacement — the claim actually delivered.)** A receipt is satisfied
only by an artifact whose **declared** provenance equals the receipt's, at the
address **derived** from that provenance, and only when that artifact
additionally agrees with (a) every byte binding the receipt itself already
records (A11) and (b) for a migrated legacy row, a committed object that a
declared product ref reaches at the receipt's **own recorded path** at
verification time (§4.6, A12 — no pre-publication ordering is claimed; see
`R4-A12-SCOPE` and N12).
Where two runs produced byte-identical bytes, this RFC **cannot prove** which run
produced the bytes it serves. Identical-byte origin is **declared and
cross-checked, never proven.** Proving it requires signed capture-time
attestation (#66).

G6′ is strictly weaker than G6 and strictly stronger than revision 2 actually
was. That trade is deliberate: revision 2's §7.1 crash-safety retraction
established that an honest bounded claim beats an unachievable strong one, and the
same standard is applied here to the RFC's own headline security goal.

**Preserved invariants (non-negotiable).** (I1) Nothing is deleted; archival is
relocation-with-rebinding, never loss (archival policy Rule 1). (I2) sha256
binds committed bytes *as stored*; verification never hashes a decompressed or
re-derived representation (consistency rung; #129). (I3) The author family is
never a countable review seat, and no relocation scheme changes seat counting.
(I4) Receipts stay unsigned/consistency-bound in this RFC — authenticity
(signing) is the separate #66 rung and is explicitly **not** introduced here.
**(I5, new) No historical receipt is rewritten, restamped, re-hashed, or
re-pointed. Every binding this RFC adds is computed at verification time or
recorded in a separate append-only artifact.** There are exactly **two** such
artifacts and no third: the **§10.3 migration binding index** and the **§8.1
hash-backfill sidecar**. Both reference the receipt file by blob/commit oid only,
and neither writes into it. Any procedure in this document that would put a new
field on a historical receipt row is a **defect in that procedure**, not an
exception to I5 — revision 4's first draft of the §8.1 backfill was exactly such a
defect and is corrected there.

## 4. Evidence identity model (occurrence identity)

### 4.1 Occurrence identity, not content identity — stated once, unambiguously

Revision 1 claimed both at once. **This RFC defines an *occurrence*
identity.** An occurrence is "the bytes that *this* run produced for *this*
artifact slot." Content identity (`sha256`) remains a *component* of the
occurrence identity and continues to bind bytes as stored (I2), but it is never
the identity and never the join key.

The consequence is deliberate and is the mechanism behind G6′ (§3):

- Two runs that produce byte-identical artifacts have **two distinct
  occurrence identities**. Revision 1 called this a bug in its own model; it is
  the property that makes *resolver-side* substitution detectable. It does **not**
  make publisher-side minting detectable — the two identities are distinct only
  because the two *declarations* differ, and the publisher writes both (§4.4.1).
- **RETRACTED (revision 1, §4):** "Two receipts citing the same bytes produce
  byte-identical `evidence_id` tuples regardless of storage location — this is
  the relocation invariant." This was false, as both seats found: re-publication
  changes `commit`, and a second logical path changes `path`.
- **Replacement invariant (true, and the only one claimed):** for a *fixed
  occurrence*, the occurrence id `aid` is invariant under (a) relocation of any
  working-tree copy, (b) republication of the same descriptor into any number of
  additional commits, trees, refs, mirrors, or repositories, and (c) fetch by
  any client. `aid` is **not** invariant across occurrences and **must not be** —
  see §4.4.

### 4.2 The evidence descriptor

Every published artifact is accompanied by a **descriptor**: a small canonical
document that binds provenance to bytes. The descriptor is itself published as a
blob (§5.4), so it is immutable, content-addressed, and fetchable by the same
mechanism as the artifact.

```
evidence_descriptor := {
  schema:      "evidence-descriptor/1"

  provenance: {                       # WHO the publisher DECLARES produced these
                                      # bytes, and as what (declared, not proven —
                                      # §13.2)
    run_id:          <str>            # PRIMARY occurrence key; freshness and
                                      # collision contract in §4.5 (U1–U4)
    slot:            <enum>           # WHICH artifact of that run (§5.2)
    deliverable_id:  <str>
    phase:           <str>            # e.g. "B.1"
    round:           <int>
    role:            <str>            # alignment | peer | adversarial | verifier | ...
    family:          <str>
    dispatch_id:     <str>|null       # null for pre-#61 rows (§12.2)
    capture_id:      <str>|null       # null for pre-#61 rows (§12.2)
  }

  content: {                          # WHAT the bytes are
    hash:            "sha256:<64-hex>"  # sha256 of committed bytes AS STORED (I2)
    size:            <int>              # exact committed byte length
    format:          identity | gzip    # #129 storage format; descriptive only
    suffix_chain:    <str>              # canonical filename suffix (§5.3)
    hygiene_sha256:  "sha256:<64-hex>"|null  # seal over the #129 sub-block (§11)
  }

  location: {                         # WHERE it lives inside the evidence tree
    logical_path:    <str>            # DERIVED, never free-form (§5.3)
  }

  git: {                              # object-graph binding
    blob:            <hex>            # git blob object id of the artifact
    object_format:   sha1 | sha256    # git object hash algorithm in use
  }

  origin: {                           # PRE-PUBLICATION anchor (§4.6, new in rev 3)
    kind:            migration | native
    legacy_path:     <str>|null       # the path THE RECEIPT ITSELF records for
                                      # this slot — never publisher-chosen
    commit:          <hex>|null       # a commit reachable from a DECLARED product
                                      # ref (§9.2 corpus set)
    blob:            <hex>|null       # blob oid at legacy_path in that commit
  }
}

aid := sha256(canonical_bytes(evidence_descriptor))
```

`aid` (**a**rtifact **i**dentity) is the occurrence identity. It is a single
64-hex string, so it is cheap to record, index, log, and compare.

### 4.3 Canonical serialization (so `aid` is reproducible)

Revision 1 defined no canonical form, so `aid` would not have been reproducible.
Canonicalization is now specified exactly:

- `canonical_bytes` is **RFC 8785 JSON Canonicalization Scheme (JCS)**: UTF-8,
  lexicographic key ordering by UTF-16 code unit, no insignificant whitespace,
  shortest round-tripping number form.
- All integers are JSON numbers with no fraction and no exponent; a value that
  cannot be represented exactly as such is a fatal
  `E_DESCRIPTOR_MALFORMED`. **No floats appear in a descriptor.**
- Absent optional fields are serialized as explicit `null`, never omitted, so
  two producers cannot disagree on presence.
- All string values are NFC-normalized before serialization. Because
  `logical_path` is pure ASCII by construction (§5.3), normalization can never
  alter it — the Unicode alias class both seats raised is eliminated rather
  than merely checked.
- Unknown fields are **rejected**, not ignored (`E_DESCRIPTOR_MALFORMED`). A
  descriptor is a closed schema; forward compatibility comes from bumping
  `schema`.

### 4.4 What the occurrence model closes, and what it does not

The laundering attack — in both the codex form (historical SHA-only lookup) and
the glm form (duplicate-content join) — requires that a receipt be satisfiable
by *any* object with matching bytes. **On the resolver side and the receipt side
that is closed**, because `aid` binds `provenance.run_id` and
`provenance.slot`. **On the publisher side it is not**, and revision 2 claimed
otherwise. Both halves are stated below in that order.

Worked against glm's own scenario (A-stderr vs B-stderr, both empty, both
`e3b0c442…b855`, size 0):

| Step | Revision 1 | Revision 2 |
| --- | --- | --- |
| Join key | `sha256` | `aid` over `(run_id, slot)` + bytes |
| A's identity | `e3b0c442…` | `aid_A` = f(run_id **A**, `stderr`, empty-hash, …) |
| B's identity | `e3b0c442…` — **identical to A** | `aid_B` ≠ `aid_A` (run_id differs) |
| A's logical path | not derived | `…/A-run/stderr.txt` |
| B's logical path | not derived | `…/B-run/stderr.txt` — **a different path** |
| B unpublished, tiers 1–2 miss | tier 3 returns **A's object**; **silent green** | lookup at B's path finds nothing → **`E_NOT_PUBLISHED`**, fail-closed |
| A's object offered for B | accepted (bytes match) | descriptor's `run_id` = A ≠ B → **`E_PROVENANCE_MISMATCH`** |

Three barriers, each individually sufficient **against a resolver or a
receipt-holder**:

1. **Address barrier.** Lookup is by `(tree, logical_path)` derived from B's own
   provenance. A's bytes are not at B's address. Absence is a typed failure.
2. **Seal barrier.** The descriptor beside the bytes names A's `run_id`. Serving
   it for B fails provenance comparison.
3. **Identity barrier.** `aid_B` is not computable from A's descriptor, so no
   `aid`-keyed index can return A for B.

**Byte-equality is demoted from a success criterion to a necessary
condition.** Revision 1's "byte-equal is byte-equal … indistinguishable to the
verifier" (§7.1) presented the trust hole as a virtue; glm was right to name
that. It is deleted. The replacement rule is in §8.1: *provenance-equal AND
byte-equal, at the derived address.*

#### 4.4.1 The barriers are NOT independent of the publisher (codex D.2 P1)

**RETRACTED (revision 2, §4.4):** "Three independent barriers, each individually
sufficient." They are not independent, and the reason is structural: **all three
bind the descriptor, and the descriptor is authored by the publisher.** Whoever
*mints* the descriptor therefore satisfies all three by construction. codex's
walkthrough is reproduced because it is correct and because burying it would
repeat revision 1's mistake:

| Barrier | Why a publisher passes it |
| --- | --- |
| Address | Git deduplicates identical bytes to **one blob**; §5.2 says so itself. The publisher adds a tree entry for that blob at B's derived `logical_path`. A1 now holds. |
| Seal | The publisher writes a *new* `.evd` over those same bytes asserting **B's** receipt fields. The descriptor is publisher-authored, not an attestation from the producing run. A6/A7 now hold. |
| Identity | `aid_B` is `sha256` of that newly minted descriptor. It proves consistency with the assertion, never that B produced the bytes. |

Walked end to end against revision 2's own acceptance list, with A and B having
equal recorded hash, size, format, and suffix: **A1** ✓ (entry placed there),
**A2** ✓ (`100644`), **A3** ✓ (bytes hash to the declared `content.hash`),
**A4** ✓, **A5** ✓ (same blob object, so the oid matches trivially), **A6** ✓
(minted descriptor canonicalizes to the requested `aid`), **A7** ✓ (asserted
provenance equals the receipt's, field for field), **A8** ✓, **A9** ✓ (the seal
is computed by the same publisher), **A10** ✓ (exactly one candidate). Every
condition passes.

**And revision 3's two new conditions do not stop it either — stated here rather
than left for a reader to discover.** **A11** ✓: the premise of the attack is that
A and B have *equal recorded* hashes, so comparing the bytes against B's own
recorded sha256 succeeds. **A12** ✓: byte-identical artifacts are **one** Git
object, so the object committed at B's own historical path *is* the object being
served. A11 and A12 remove the adjacent cases — a declared hash diverging from the
receipt's, and bytes that were never at B's path at all — and they do **not** remove
this one. That is the whole reason G6 is retracted instead of patched, and why §4.6
states the limit in terms rather than claiming a fix.

Revision 2's §13.2 already conceded the enabling fact — "an
actor authorized to publish can write a descriptor asserting any provenance" —
and calling that "fabrication" did not reconcile it with G6's absolute wording
or with §13.1's claim that provenance mutation is detected. It does not.

What revision 2 actually established is **declared-provenance consistency**, not
production provenance. G6 is retracted (§3) and §13.2 is corrected accordingly.

Two consequences are drawn rather than deferred:

- **§13.1's tamper-evidence claim is scoped.** A6/A7/A9 detect provenance and
  hygiene mutation **after** publication. They cannot detect provenance
  **minted at** publication, because there is no earlier state to compare
  against. Tamper-evidence is not origin-evidence.
- **A cross-check is still available, and revision 2 omitted it.** Two bindings
  exist that a publisher does *not* author: the sha256 the receipt itself already
  recorded (A11), and a committed object a declared product ref reaches at the
  receipt's own recorded path (§4.6, A12). Neither proves production provenance.
  A11 removes the case that actually matters operationally — publishing bytes that
  were *never* at B's path — for the 684 citations that carry a receipt sha256,
  and that case is not hypothetical: with the empty-file hash spanning **110**
  receipt rows (§2.1), a buggy migration could otherwise satisfy a row from any
  unrelated empty file and report "every row resolves" (§12.1 step 4).
  **Corrected in revision 4:** revision 3 credited A12 with the same removal
  unconditionally for the other 1059 citations. It does not hold unconditionally
  — an actor able to write a declared product ref can create the anchor commit
  after publishing (§4.6 `R4-A12-SCOPE`, N12). A12's removal is conditional on
  publish authority being separated from product-ref write authority, which this
  design assumes rather than verifies (H9).

### 4.5 Occurrence allocation, collision refusal, retry semantics (new in rev 3)

codex's second D.2 P1 is conceded in full: revision 2 called `run_id` primary and
unique but specified **no allocation rule, no uniqueness domain, no create-time
collision check, and no retry/replay/re-dispatch semantics**. A key with no
allocation contract is not a key. The contract follows. It is normative for the
forward protocol and is a §12.2 eligibility condition for migration.

**U1 — freshness by construction.** Every `run_id` MUST embed at least **128 bits
of CSPRNG entropy drawn at dispatch time**, and MUST NOT be a pure function of
`(deliverable_id, phase, family, role, round)` or of any other tuple that can
recur. Measured against the code, the two generators in this repo differ:

- **Normal capture path — already conformant.**
  `scripts/dispatch-family-review.sh:1466` builds
  `capture_id = f"{dispatch_id}.r{round}.c{stamp}.{pid}.{secrets.token_hex(16)}"`
  (128 bits of `secrets` entropy), and `:6079` sets
  `receipt_run_id = "${capture_id}-${lens}"`. So `run_id` inherits the nonce and
  U1 holds by construction.
- **Fallback path — NOT conformant.** `scripts/llm-dev:1295` builds
  `run_id = f"{deliverable_id}-{phase}-{family}-{role}-fallback-r{receipt_round}"`
  and `capture_id = f"{dispatch_id}.generated-r{receipt_round}"`. **Neither carries
  any nonce**, and both are deterministic per tuple. A retried fallback dispatch on
  the same tuple therefore regenerates *the same* `run_id` **and** the same
  `capture_id` — so `capture_id` cannot rescue it either, which is exactly the
  hole codex identified. glm independently flagged this generator at D.2.

Closing U1 requires a bounded change to the fallback generator, recorded as **H7**
(§15) and **not shipped by this lane**. Until it ships, rows produced by the
fallback path are **not migration-eligible** (§12.2). That is a real, stated
restriction, not a promise.

**U2 — the uniqueness domain is declared and must be fully enumerable.** A
`run_id` must be fresh with respect to the union of:

1. every `*receipts.yaml` reachable from the **declared product-ref set** of §9.2
   (default `refs/heads/main` plus every `refs/tags/v*`);
2. every `_index/MANIFEST.jcs` reachable from any `refs/evidence/pub/*`;
3. every migration binding index (§10.3).

A producer or publisher that **cannot enumerate the whole declared domain aborts**
with `E_DOMAIN_INCOMPLETE`. It never proceeds over the visible subset. This is
codex's requirement that GC state and incomplete ref discovery must not determine
which occurrence is observed: discovery incompleteness is a **typed abort**, never
a silent narrowing, and never a tiebreak.

**U3 — collision refusal before receipt creation.** Before S3 writes a receipt row
(§7.2), the producer MUST verify that `run_id` appears nowhere in the U2 domain,
and that `(run_id, slot)` appears nowhere for any slot the row is about to cite.
The publisher MUST repeat the check at S2, because S2 precedes S3. A hit is a fatal
`E_RUN_ID_REUSE`. It is **never** resolved by appending a suffix, by overwriting,
by preferring the newer row, or by first-match. Refusal is the only outcome.

**U4 — retry versus replay, decided rather than left open.**

- **Re-execution is a NEW occurrence.** A retry, a re-dispatch, or a
  `repair-redispatch` re-run produces bytes from a *different execution*, so it
  MUST allocate a **fresh** `run_id` under U1 and MUST NOT reuse the prior one.
  Supersession is recorded through the additive fields the corpus already carries —
  `superseded_by_run_id` (97 rows), `supersedes_run_ids` (91), `superseded_at`
  (97) — never by mutating `run_id`, which I5 forbids.
- **Re-publication is the SAME occurrence and MUST be idempotent.** Publishing an
  already-finalized occurrence again (no re-execution) MUST recompute a
  **byte-identical descriptor** and therefore an identical `aid`. Any difference is
  `E_PUBLICATION_CONFLICT` (§7.2), never a force-update.
- **`repair-redispatch` is constrained on both ends.**
  `scripts/llm-dev repair-redispatch --old-run-id … --new-run-id …` substitutes one
  `run_id` for another in place. Under U4, (a) the supplied `--new-run-id` MUST
  itself satisfy U1 and U3 — freshly allocated with a nonce and collision-checked,
  never hand-composed from the tuple — and (b) the substitution is permitted **only**
  while no publication ref and no binding index cites the old `run_id`. Once an
  occurrence is published, an in-place rename is a re-point of a published
  occurrence and is forbidden by I5; the correct action is a new occurrence plus a
  supersession record. Enforcing both ends is part of H7.

**U5 — what the measurement is, and what A10 is not.** §2.1's 353/353 and
1743/1743 are scoped to bounded historical migration eligibility (§2.1). codex's
sharpest sentence is adopted verbatim: **A10 failing closed is not uniqueness.**
The two reuse shapes are named, because A10 covers neither as a uniqueness
property:

| Reuse shape | Behaviour without U1–U4 | Why A10 is not the answer |
| --- | --- | --- |
| `(run_id, slot)` reused, **different** bytes | Two competing descriptors at one derived address | `E_AMBIGUOUS` fails closed, which is *correct* but leaves the occurrence **unresolvable** — the receipt cannot be verified at all, so the row is lost rather than protected |
| `(run_id, slot)` reused, **identical** bytes and otherwise identical provenance | One descriptor, one `aid`; two claimed-distinct occurrences **collapse into one** | No error fires at all. The corpus silently under-counts occurrences |

The second row also corrects revision 2's own reasoning. glm's D.2 §2 read that
case as "a harmless re-publish"; that reading holds only if the two runs are the
*same* occurrence. When they are genuinely distinct executions it is a silent
merge, and no typed failure exists to catch it. glm recorded this as P2-1 asking
for exactly this qualification, and the qualification is adopted here. Under U3 the
case never reaches publication: it is `E_RUN_ID_REUSE` at receipt-creation time.

### 4.6 Origin anchor (new in rev 3; its SCOPE is RETRACTED in rev 4)

G6 is retracted and is not restored by this section. §4.6 adds a cross-check over
a binding the publisher does not author, states precisely what it proves, and
states precisely what it does not.

**RETRACTED (revision 4, post-board).** Revision 3 titled this section the
"pre-publication origin anchor" and made three claims about it: that the
descriptor's `origin` block binds the served bytes to an object that "already
existed in committed history before publication"; that forging a different
`origin.commit` requires "a history rewrite plus a force-push to a protected
branch or tag"; and that "within the substitution threat model this RFC
addresses, the anchor is publisher-unforgeable." **All three are withdrawn.**
A12 as specified verifies none of them. The D.5 codex verifier filed exactly this
as its one remaining P1 and was right; the finding is dispositioned in Appendix D
and the correction is recorded in §0.3.

R4-A12-SCOPE: A12 is a **verification-time history-existence check**. What it
verifies is that the served bytes are a Git object which some commit reachable
from a declared product ref (§9.2) carries at the receipt's own recorded path,
**evaluated at the moment verification runs**. It establishes **no ordering
whatsoever** relative to publication, and it is **not unforgeable** against an
actor whose write authority reaches the declared product-ref set.

**The attack the withdrawn claim did not survive.** History grows forward. An
actor that can publish evidence *and* land an ordinary commit on a declared
product ref can (1) publish substituted bytes at the derived address with a
minted descriptor, then (2) commit those same bytes at the receipt's recorded
`legacy_path` on `main` or any other declared ref, then (3) point `origin.commit`
at that commit. A12 then passes. No receipt is rewritten, no history is
rewritten, and no force-push occurs — step (2) is a fast-forward. The gap is
material exactly where A12 is load-bearing: for the **1059 of 1743** slot
citations that carry no receipt sha256, the receipt constrains only the *path*,
and the path is by construction the one the attacker writes to. Where the receipt
*does* record a sha256 (684 citations), **A11** already pins the exact bytes and
is untouched by this finding — so A12's marginal strength was concentrated
precisely in the rows the withdrawn claim could not defend. Revision 3's
counter-argument ("that rewrite would have to rewrite the receipt file the anchor
is compared against") holds only for those 684 A11-evaluable rows, which is why
it did not save the claim.

**Why a frozen pre-publication cutoff is not specifiable at this rung.** The
alternative disposition would be a normatively frozen, pre-publication
product-ref snapshot verified against. It was considered and rejected, because
every candidate witness of "before" is written by the same actor:

- A snapshot of product-ref tips recorded in the publication descriptor or in
  `_index/MANIFEST.jcs` is *publisher-authored*. The attacker advances the ref
  first and records the advanced tip. The check moves; the gap does not.
- A separate fast-forward-only "cutoff" ref does not help: fast-forward is
  exactly the motion the attack uses, and at this rung that ref is updated by the
  same authority that publishes.
- No verifiable in-repo ordering fact exists to appeal to. Reflogs are local,
  are never fetched, and are not tamper-evident. Committer and author dates are
  attacker-chosen strings.

An unforgeable "this existed before publication" therefore requires a signed,
independently timestamped attestation over ref state — the #66 rung (I4, §13.2),
fenced out of this RFC by §1 and N3. Consistent with §7.1's crash-safety
retraction and §3's G6 retraction, the disposition is the bounded claim, not a
mechanism dressed up as a proof.

**The anchor (mechanics — unchanged from revision 3, and still exactly what A12
checks).** For a `migration`-kind publication, the descriptor's `origin` block
binds the served bytes to a committed object as follows:

- `origin.legacy_path` MUST equal, by exact string comparison, the path **the
  receipt row itself records** for this slot (`output_artifact_path`,
  `transcript_or_log_path`, `stderr_path`, `dispatch_intent_path`, or
  `dispatch_result_path`). The publisher does not choose it; the receipt does.
- `origin.commit` MUST be a commit **reachable from at least one ref in the
  declared product-ref set of §9.2**.
- The tree of `origin.commit` MUST map `origin.legacy_path` to `origin.blob` at
  mode `100644`.
- The resolved bytes' Git blob oid MUST equal `origin.blob`.
- Where the receipt records a sha256 for the slot, `sha256(bytes)` MUST equal
  **that recorded value** (A11), which pins *which* historical blob is acceptable
  when a path held different bytes at different commits.

Verification is A12 (§8.1); the tooling that would perform it is bounded handle
**H8** (§15) and is not authorized or shipped by this lane. For a `native`-kind
publication `origin` fields are explicit `null`, A12 is not evaluable, and §13.2
says so plainly.

**What residual force the anchor keeps, and under exactly what condition.**
`origin.legacy_path` is receipt-determined, so the publisher cannot point the
anchor at a path of its choosing; it must produce a product-ref-reachable commit
carrying its bytes at *that* path. Against an actor whose write authority is
confined to the evidence namespace (`refs/evidence/pub/*`, create-only, §6.1) and
does **not** reach the declared product-ref set of §9.2, that is a genuine
barrier: the actor cannot manufacture the anchor commit, so A12 still removes
publishing bytes that no declared product ref ever carried at the row's path.
That authority separation is an **assumption about the deployment**, not a
property this design verifies. It is recorded as a non-claim (N12) and as a
bounded preflight handle (H9, §15), and it is the honest replacement for
revision 3's unconditional "publisher-unforgeable."

**What it proves.** The bytes served for a migrated row are a Git object that a
commit reachable from a declared product ref carries at that row's own recorded
path, as observed **when verification runs**. For the **1059 of 1743** slot
citations that carry no receipt sha256 at all (§2, Appendix B.6), this is the
only history-side byte binding in the design — which is why A12 is load-bearing
rather than decorative, and equally why the revision-3 overclaim about it
mattered enough to retract rather than soften.

**What it does NOT prove — stated because it is the whole point of the G6
retraction.** It does **not** prove that the run named in `provenance` produced
the bytes. When two runs produced byte-identical output, Git stores **one** object,
so the anchor is satisfied by that shared object and **cannot separate the two
origins**. No anchor rooted in bytes ever can: for byte-identical artifacts there
is no byte-level fact that distinguishes origin. Only a capture-time signature over
provenance would, and that is #66. This is exactly why the honest disposition is
retraction plus cross-check, not a stronger mechanism dressed up as a proof.

It also does **not** prove *when* the anchor commit came into being relative to
publication (R4-A12-SCOPE above, N12). Revision 3 claimed it did. It does not.

**Measured availability, including where it fails** (Appendix B.6). Of 1743 slot
citations, **1741** are present at `HEAD` and **2** are not (both `.raw/` captures
of one run). Of the 683 citations that both carry a receipt sha256 and are present
at `HEAD`, **641 hash-match at `HEAD` and 42 do not** — across **15 distinct
paths**, affecting **42 rows**. Those 42 are precisely the same-path-
different-bytes drift §5.2 identified: rounds overwrote one working-tree path, so
`HEAD` holds only the last round's bytes.

Two design consequences follow, and both are restrictions:

1. **The anchor cannot be rooted at `HEAD`.** It is an *existence* check over
   history **as history stands at verification time** — some commit reachable from
   a declared product ref whose tree maps the receipt's recorded path to a blob
   whose sha256 equals the receipt's recorded value, where the receipt records
   one. Rooting it at `HEAD` would strand 42 rows.
2. **A citation with no anchor commit makes its deliverable ineligible.** If no
   such commit exists — as for the 2 absent citations, unless a history-resident
   commit carries them — resolution is `E_ORIGIN_UNVERIFIABLE` and the deliverable
   is **not migrated** (§12.2). It stays in the product tree and stays fully
   verifiable there.

The cost of that history search is a genuine open question, recorded as Q7 (§16).

## 5. Logical paths: grammar, slots, derivation, layout

### 5.1 Why the path is derived, never free-form

If `logical_path` were free-form, a publisher could place any bytes at any
address and the address barrier of §4.4 would evaporate. The path is therefore a
**pure function of provenance**, recomputable by any verifier from the receipt
row alone. This is what makes historical receipts resolvable without restamping
(§10) — the verifier *derives* what revision 1 would have had to *store*.

Note the honest bound (§4.4.1): derivation stops a publisher from choosing an
*arbitrary* address, but it does not stop one from placing arbitrary bytes at the
*derived* address, because the publisher also mints the descriptor that address is
checked against. Derivation's real load-bearing role is enabling A12: because the
address and the expected provenance are both receipt-determined, the origin anchor
can be pinned to the receipt's own recorded path rather than to anything the
publisher supplies (§4.6).

### 5.2 Slot enumeration

`slot` is a closed enum naming which artifact of a run is meant. The five slots
present in the historical corpus, with measured citation counts (Appendix B):

| `slot` | Receipt field | Rows citing |
| --- | --- | --- |
| `output_artifact` | `output_artifact_path` | 353 |
| `transcript` | `transcript_or_log_path` | 353 |
| `stderr` | `stderr_path` | 331 |
| `dispatch_intent` | `dispatch_intent_path` | 353 |
| `dispatch_result` | `dispatch_result_path` | 353 |

Reserved for future receipt fields, not used by any historical row:
`prompt`, `agy_final`, `agy_binding`, `agy_log`, `route_attestation`. An
unrecognized slot is `E_SLOT_UNKNOWN`, never a silent skip.

**Shared artifacts are shared occurrences, not one occurrence.** Measured, one
`dispatch_intent_path` is cited by up to 14 rows, and one
`output_artifact_path` by up to 13. Under per-run derivation each citing run
gets its own logical path and its own `aid`. This is correct, not wasteful:
Git content-addresses blobs, so N logical paths over identical bytes cost **one
blob** plus N tree entries. Each run's descriptor truthfully asserts that run's
own provenance over the shared bytes.

This also repairs a real drift case revision 1 did not notice. One
`output_artifact_path` is cited by 13 rows, but `(dispatch_id, round,
output_artifact_sha256)` is unique 353/353 — i.e. **rounds overwrote the same
working-tree path with different bytes**, so the on-disk file can only satisfy
the last round. Per-run derivation gives every round its own address, so
relocation *repairs* this class instead of freezing it.

### 5.3 Path grammar (canonical, ASCII, case-fold-safe)

```
logical_path := <deliverable_id>/<phase>/r<round>/<run_id>/<slot><suffix_chain>
```

Every segment is produced by the canonical encoder **E**:

- **E1 — injective encoding.** Each byte of the UTF-8 encoding of the input is
  emitted verbatim if it matches `[A-Za-z0-9._-]`, else as `%XX` with
  **uppercase** hex. This is injective and reversible.
  `scripts/dispatch-family-review.sh` already sanitizes ids with
  `re.sub(r"[^A-Za-z0-9._-]", "-", capture_id)`; that substitution is **lossy**
  and therefore unusable as an identity component — two distinct ids can collapse
  to one. E1 is the injective replacement.
- **E2 — ASCII by construction.** After E1 every segment is pure ASCII, so
  NFC/NFD aliasing cannot arise. Measured: all 1743 derived paths for the
  current corpus are ASCII.
- **E3 — case-fold collision check.** Before publication, the encoder computes
  `casefold()` over every path in the **whole** evidence tree being published and
  over every path already reachable from the deliverable's refs. Any collision is
  a fatal `E_PATH_COLLISION`. This is the macOS guard: `B.1/x` and `b.1/x`
  cannot both be materialized on a case-insensitive filesystem, so publication
  refuses rather than letting rollback overwrite or strand an artifact.
  macOS is a supported dev platform here, so this check is mandatory, not
  advisory. Measured: 0 case-fold collisions in the current corpus.
- **E4 — segment rejection.** A segment must be non-empty; must not be `.` or
  `..`; must not end in `.` or a space; and must not case-insensitively match a
  Windows reserved device name (`CON`, `PRN`, `AUX`, `NUL`, `COM1`–`COM9`,
  `LPT1`–`LPT9`). Violation is `E_PATH_INVALID`.
- **E5 — length caps.** Encoded segment ≤ 160 bytes; encoded total ≤ 512 bytes.
  Measured maxima for the current corpus: 136 (a `run_id` segment) and 207 —
  both inside the caps with headroom, so no historical row is excluded by E5.
- **E6 — entry type and mode.** Every evidence entry is a **regular
  non-executable blob, mode `100644`**. Symlinks (`120000`), gitlinks
  (`160000`), executables (`100755`), and subtree surprises are rejected at
  publication and at resolution (`E_ENTRY_TYPE`). This forecloses the
  symlink-redirect class that `dispatch-family-review.sh` already defends
  against in the working tree (its F22 guard).
- **E7 — `suffix_chain`.** The grammar is
  `[".redacted"] <media> [".gz"]` with
  `media ∈ {.md, .txt, .yaml, .json, .log}`. The chain is taken from the #129
  hygiene sub-block when present (`extension`, plus `.gz` when
  `compression == gzip`), else it is the **longest suffix of the cited basename
  that matches the grammar**. Longest-suffix matching is required because
  `capture_id` and `run_id` themselves contain `.`, so naive
  split-on-dot parsing of a basename is ambiguous. No match is
  `E_EXT_UNSUPPORTED`. Measured: the grammar covers **100%** of the historical
  corpus (0 unsupported), with chains `.yaml` (706), `.txt` (589), `.md` (356),
  `.redacted.txt` (92).
  This is not cosmetic: `validate_capture_hygiene` compares
  `sub["extension"]` against `Path(committed_path).suffix` and requires
  `.gz` for `compression == gzip`, so the suffix must survive relocation for
  #129's checks to remain runnable (§11).

### 5.4 Evidence tree layout

Each published artifact contributes **two** entries:

```
<logical_path>            # the artifact bytes, mode 100644
<logical_path>.evd        # its canonical descriptor blob, mode 100644
```

Plus one tree-level index per publication:

```
_index/aid/<aa>/<rest>.evd   # descriptor addressed by aid (aa = first 2 hex)
_index/MANIFEST.jcs          # canonical list of {aid, logical_path, hash, size}
```

`_index/` is a reserved first segment; a `deliverable_id` encoding to `_index`
is `E_PATH_INVALID`. The `aid` index makes `aid`-keyed lookup O(1) without a
tree walk; `MANIFEST.jcs` makes the publication set enumerable and diffable.
Both are derived, so they can be rebuilt and cross-checked against the tree —
a disagreement is `E_INDEX_INCONSISTENT`.

## 6. Reference namespaces and forge capability preflight

### 6.1 Ref topology: create-only publication refs plus a fast-forward index ref

Revision 1 left topology unspecified. glm correctly showed the resulting
contradiction: §5 forbade force-update, but an unchained advance was the only way
described to add a second publication, so retention depended on an unstated
assumption. The topology is now specified, and it is chosen to eliminate the
"later ref advancement" hole outright rather than to manage it:

- **Publication refs — `refs/evidence/pub/<deliverable_id>/<pub_id>`.**
  Each publication creates **exactly one new ref that is never updated,
  never advanced, and never deleted** outside audited GC. `pub_id` is
  `<UTC-timestamp>-<aid-of-MANIFEST.jcs, first 16 hex>`, so it is unique and
  self-describing. Because the ref is **create-only**, no subsequent
  publication can make an earlier publication's objects unreachable. codex's
  "Phase 2 proves reachability at one instant, a later advance can remove it"
  attack does not apply: there is no advance.
- **Index ref — `refs/evidence/index/<deliverable_id>`.** A discovery
  convenience, updated **fast-forward-only** (each new commit's first parent is
  the previous tip), so ancestry retains every prior index commit. A
  fast-forward update is *not* a force-update, so this does not conflict with
  the protection policy. If the index ref is lost, it is fully rebuildable
  from the publication refs — it is never the sole retention root.
- **Retention follows from topology, not from hope.** Every published object is
  reachable from a create-only ref, so ordinary `git gc` cannot collect it.
  glm's "C1's objects become unreachable when C2 lands" scenario is structurally
  impossible here, and with it the coupling glm identified — retention failure
  degrading silently into the substitution tier — is severed at both ends (the
  substitution tier is also gone, §8.1).

### 6.2 Fetch configuration (non-forcing, separate destination)

**RETRACTED (revision 1, §5):** the example refspec
`+refs/evidence/*:refs/evidence/*`. codex is right that it is actively
dangerous — the leading `+` forces, and the identical destination lets a remote
overwrite local evidence refs. Replaced by:

```
fetch = refs/evidence/*:refs/evidence/remotes/<remote>/*
```

No `+`, and a **separate local destination namespace**. Consequences: a remote
can never overwrite a local publication ref; local and remote views are
independently inspectable and diffable; and a non-fast-forward divergence
surfaces as a fetch failure instead of silent replacement. Verifiers fetch
read-only.

Because `refs/evidence/*` is outside `refs/heads/*`, evidence never appears as a
branch, never enters a product PR diff, and never merges into `main` — which is
the mechanism delivering G2 while keeping every byte in-repo and fetchable (G3).

### 6.3 Forge capability preflight (a gate, not an assertion)

codex's objection stands: "protected" was a server-specific assertion and the
design must not assume it. Revision 2 makes host capability an **executable
preflight whose failure blocks migration**. Migration is authorized only if
every probe passes on every supported forge, with results recorded as a dated
artifact:

| # | Probe | Requirement |
| --- | --- | --- |
| P1 | Push a commit to `refs/evidence/pub/...` | Accepted |
| P2 | Re-push a *different* oid to the same ref | **Rejected** by server |
| P3 | Delete that ref as a non-admin | **Rejected** by server |
| P4 | `git push --atomic` two refs, one invalid | **Neither** ref moves |
| P5 | `ls-remote` from a fresh clone | Ref advertised |
| P6 | `fetch` that ref from a **shallow** clone (`--depth 1`) | Full closure delivered |
| P7 | Host-side GC / repo maintenance | Does **not** prune non-branch refs |
| P8 | Fetch by explicit ref from a **partial** clone (`--filter=blob:none`) | Blobs delivered on demand |

Notes on what is actually enforceable, stated as scope rather than assumption:
branch-protection features on common forges are generally scoped to
`refs/heads/*` (and tags), so P2/P3 for a custom namespace typically require a
**server-side pre-receive hook**, which is available on self-hosted/enterprise
installations but not on all hosted plans. This RFC does **not** assert what any
named vendor does today; the preflight determines it per forge and per plan, and
the result is recorded.

**Failure posture (codex's ask, adopted).** A forge that fails any probe **fails
migration**. It does not silently take a weaker fallback.

**Q3 resolved — the same-repo evidence branch fallback is REJECTED.** codex
correctly noted it contradicts the promise that evidence never enters branch
history: a branch lives in `refs/heads/*`, so it re-enters the namespace whose
exclusion delivers G2 and the protection model. The only permitted fallback is a
**separate evidence repository** carrying the same create-only topology and its
own passing preflight. Absent that, the deliverable stays in the product tree —
an explicitly acceptable outcome, since the pre-migration state is fully
verifiable.

## 7. Publication protocol and its honest crash-safety envelope

### 7.1 RETRACTION

**RETRACTED (revision 1, §6):** "A crash between phases leaves a durable,
fetchable object with **no** referring receipt — an *orphan*, never a dangling
receipt."

Both seats falsified this, and they were right on every count. Specifically:
objects written before the ref update are neither durable nor fetchable (glm:
fetch follows refs; unreferenced loose objects are ordinary `git gc` fodder);
concurrent publishers could lose an update without compare-and-swap (codex);
reachability proven at one instant could be undone by a later advance (codex);
server acceptance of a receipt commit and of an evidence ref were not atomic
(codex); and re-running a partially-completed publication could skip the
ref-advance and convert a recoverable orphan into an unreachable object (glm).

A weaker claim that is true is worth more than a strong claim that is not. The
protocol below is designed to make as much of the guarantee real as Git permits,
and §7.4 states precisely what is **not** claimed.

### 7.2 The protocol

**S1 — build (no ref, no receipt).** Finalize artifact bytes (reusing #129
`finalize` where hygiene is enabled), compute `{hash, size, format,
suffix_chain}`, derive `logical_path` (§5.3), build each descriptor and its
`aid`, run the E1–E7 checks including the whole-tree case-fold check, then write
the blob, `.evd`, `_index/`, tree, and commit objects. Nothing is reachable yet.
*A crash here leaves **pre-publication residue** (§7.3), not an orphan.*

**S2 — publish locally (one transaction).** In a **single**
`git update-ref --stdin` invocation — which is transactional, all updates or
none:

```
start
create refs/evidence/pub/<deliverable_id>/<pub_id> <commit>
verify refs/evidence/index/<deliverable_id> <old-tip-or-zero>
update refs/evidence/index/<deliverable_id> <new-index-commit> <old-tip-or-zero>
prepare
commit
```

`create` fails if the ref already exists, and `verify` with the expected old oid
is compare-and-swap; a zero oid asserts the ref does not currently exist. So the
publication ref is create-only and the index ref advances only from the tip the
publisher actually observed. codex's lost-update race is closed by construction.

**S2d — prove durability and closure before any receipt exists.** With
`core.fsync` including `objects,refs` (and a suitable `core.fsyncMethod`), then:
`git fsck --connectivity-only` over the new commit, and
`git rev-list --objects --missing=print <commit>` to prove **no missing
objects** in the closure. Re-read every published blob via
`git cat-file --batch` and re-check `sha256`, `size`, and blob oid. Only a clean
result permits S3.

**S3 — bind the receipt (locally).** Only now — with the evidence locally
reachable from a create-only ref and closure-verified — is the receipt row
written, carrying the `aid` (and, for convenience, `hash`/`size`), and committed.
The product-tree commit contains only the receipt: small and reviewable, never
the evidence bytes. Completing S3 is what establishes **P-local** (§7.4).

**S4 — publish remotely, atomically.** The evidence refs and the receipt commit
are pushed in **one** `git push --atomic`, so the server either takes all of them
or none:

```
git push --atomic origin \
  refs/evidence/pub/<deliverable_id>/<pub_id>:refs/evidence/pub/<deliverable_id>/<pub_id> \
  refs/evidence/index/<deliverable_id>:refs/evidence/index/<deliverable_id> \
  HEAD:refs/heads/<branch>
```

This is the direct answer to codex's non-atomicity finding, and preflight P4
verifies the forge honors it.

> **INFORMATIVE (non-normative) — never selected under the §6.3 gate.** codex
> noted at D.2 that the following non-atomic procedure is described but is
> unreachable for any authorized migration, because §6.3 makes failure of probe
> P4 (atomic push) block migration outright. That is correct, so the procedure is
> **explicitly labelled informative** rather than deleted: it documents why the
> §7.3 row-9 and §7.4 item-2 residual exist and what a future forge-support slice
> would have to implement, and deleting it would leave those two disclosures
> without their referent. It specifies **no** authorized behaviour.
>
> Where a forge does not advertise atomic push, publication would have to (a) push
> the evidence refs first and require acknowledgement, then (b) push the receipt
> commit, with (c) a server-side pre-receive hook rejecting a receipt commit citing
> an `aid` not already reachable on the server. Absent both atomic push and such a
> hook, the residual gap in §7.4 item 2 applies. **Under §6.3 as written, all three
> of these branches are outside authorized migration**: a forge that fails P4 fails
> migration and does not take this path.

Note the deliberate asymmetry: the receipt is written **locally** before any
push (S3), because local reachability is provable and is the property that
matters at write time. Remote binding is a separate, later step (S4) with its own
weaker, conditional claim. Revision 1 collapsed these two into one "phase 2" and
inherited the strength of neither.

**Idempotency covers the ref step, not just the objects.** glm's re-run hazard
is closed explicitly: a re-run recomputes every `aid` and then checks *ref
state*. If the publication ref is absent it is created even when all objects
already exist — "objects already present" is never grounds to skip S2. If the
ref exists, the publisher compares the existing `MANIFEST.jcs` `aid` with its
own: equal → adopt and continue (idempotent success); unequal →
`E_PUBLICATION_CONFLICT`, never a force-update. Concurrent same-evidence
publication therefore converges; concurrent *different*-evidence publication
under one `pub_id` fails loudly.

### 7.3 Crash-safety envelope (per window, stated honestly)

| Crash window | Object state | Receipt state | Claim |
| --- | --- | --- | --- |
| During S1 | Unreachable loose objects — **pre-publication residue**. *Not* durable, *not* fetchable, ordinary-`gc`-collectable | None | **Safe.** No receipt exists, so no receipt can dangle. Explicitly **not** an orphan. |
| S1→S2 | Same as above | None | **Safe**, same reason. Residue is discardable by design; a re-run reproduces it byte-for-byte (content-addressed) and then completes S2. |
| During S2 | Transaction is atomic: refs all-moved or none-moved | None | **Safe.** Partial ref state is not reachable. |
| S2→S2d, S2d→S3 | Locally reachable, durable, fetchable **from this repo** | None | **Orphan** (§9.3) — the property revision 1 claimed, now true because it is scoped to post-S2. |
| During S3 | Locally reachable | Receipt commit incomplete or absent | **Safe.** An uncommitted receipt is not a receipt; re-run re-derives it. |
| S3→S4 | Locally reachable | Written locally, not pushed | **Bound locally, unpublished.** No dangling receipt: the cited objects are reachable in the same repository as the receipt. |
| During S4, atomic push | Server takes evidence refs and receipt, or neither | Matches | **Safe.** No cross-push window. |
| During S4, non-atomic forge, evidence acked first | Evidence pushed, receipt not | Local only | **Orphan** on the remote. |
| During S4, non-atomic forge, receipt lands but evidence push fails | Not on remote | On remote | **DANGLING RECEIPT — the one residual failure mode.** Mitigated by ordering + pre-receive hook; not eliminated. See §7.4 item 2. |
| After S4 | Reachable both sides | Written | **Bound.** |

### 7.4 What is claimed and what is not

**Claimed (P-local).** No receipt row is ever *written* citing an `aid` whose
objects are not already reachable from a create-only publication ref in the
local repository, durable across process crash, and closure-verified (S2d).

**Claimed (P-remote), conditional.** On a forge advertising atomic push, no
receipt is ever *published* without the same push making its evidence refs
reachable on that remote.

**Explicitly NOT claimed:**

1. **Durability or fetchability of S1 objects.** Pre-ref-update objects are
   neither. Revision 1 said otherwise; that is retracted.
2. **Cross-push atomicity on forges lacking atomic push.** Git offers no
   mechanism; ordering plus a pre-receive hook is a mitigation, not a proof.
   Absent both, a dangling receipt is *possible* on remote-side partial failure,
   and this RFC says so rather than claiming otherwise.
3. **Protection against a mis-authorized GC.** An operator with GC authority who
   runs it against a stale corpus snapshot can delete referenced objects (§9.2
   constrains this; it does not make it impossible). Retention is guaranteed
   against **ordinary** `git gc`, not against an authorized destructive act —
   exactly as today's evidence is not protected from `git push --force` by an
   authorized operator.
4. **Verifier-side clone completeness.** A shallow or partial clone, a broken
   promisor, or a remote advertising a ref without delivering its closure are
   verifier-side conditions the publisher cannot prevent. They are **detected**
   and typed (`E_INCOMPLETE_CLOSURE`, §8.2), never silently absorbed.
5. **Any authenticity property.** Nothing here proves *who* published. That is
   #66 (I4, §13.2).

## 8. Resolver contract

### 8.1 Acceptance (provenance-bound)

The resolver is the single source of truth mapping `aid` → bytes for producer
and verifiers alike (mirroring #129's single-source design, where
`capture_hygiene` serves producer and verifier alike).

Resolution order for a receipt row and slot:

1. **Working tree / legacy path** (dual-read, §10) — the cited product-tree
   path, when it still exists.
2. **Local object store** — `(tree, logical_path)` from local objects, where
   `tree` comes from a publication ref reachable locally.
3. **Fetch** — fetch the deliverable's publication refs read-only (§6.2), then
   resolve `(tree, logical_path)`.

**Acceptance is defined per tier, because tier 1 has no published descriptor.**
Conflating them would be incoherent: an unmigrated artifact sits at its legacy
product-tree path with no publication ref and no `.evd` sibling, so the
relocated-tier conditions are not evaluable against it.

**Tier 1 — legacy, unmigrated.** Accept iff all of:

- **A1-legacy** — the bytes are read from the *literal path the receipt itself
  recorded*, and from nowhere else.
- **A2-legacy** — that path is a regular file, not a symlink, directory, or
  device (the working-tree analogue of A2, matching the symlink guard
  `dispatch-family-review.sh` already applies).
- **A3-legacy** — **where the receipt row records a sha256 for this slot**,
  `sha256(bytes)` MUST equal that recorded value. Where the row records no sha256
  for the slot, the condition is **not evaluable** and MUST be reported as
  `unevaluated`, never as satisfied. Mandatory wherever a hash exists; never
  optional where one exists.
- **A3-sidecar** (new in the §0.6 pass, and it is the condition step 5 of the backfill
  procedure below actually creates) — **where the row records no sha256 for the slot but
  the §8.1 hash-backfill sidecar carries an entry for this `(run_id, slot)` and the
  verifier reads that sidecar**, `sha256(bytes)` MUST equal the entry's
  `backfilled.sha256`, with `backfilled.size` compared first as a cheap pre-filter.
  Mandatory for a sidecar-reading verifier wherever such an entry exists. It is
  **strictly weaker than A3-legacy** — it binds "unchanged since the frozen product
  commit `C`", not "the bytes the run emitted" — so a verifier MUST record which of the
  two it evaluated, and MUST NOT report A3-sidecar as A3-legacy. Where neither a row
  sha256 nor a sidecar entry exists, the condition stays `unevaluated`
  (`E_CONDITION_UNEVALUATED`, §8.2), never satisfied. **A3-sidecar does not reinstate A4
  at tier 1:** `backfilled.size` is a pre-filter over the same bytes the hash already
  covers, not an acceptance condition of its own. No receipt records a size, so making
  one mandatory at this tier would recreate exactly the simultaneously-mandatory-and-
  unsatisfiable condition the §0.4 pass removed.
- **A9** — where a #129 hygiene sub-block is present, `validate_capture_hygiene`
  passes. At tier 1 this is directly invocable, because a filesystem path exists
  (contrast R3, §11).

A5–A8 do not apply: there is no descriptor and no `content` block to compare
against, and format/extension consistency is already enforced inside A9 by
#129's own compression/extension checks.

**A4 is NOT in the tier-1 predicate, and revision 3 was wrong to put it there
(corrected in rev 4, post-board maintainer falsification review).** Revision 3
wrote "**A3, A4** — recorded sha256 and size match" and called the tier-1 contract
"unchanged". Both halves erred in the same direction — they made the predicate look
stronger than the corpus can support:

- **No receipt records a size, for any slot, on any row.** The receipt schema has
  no size field at all (§2.1, Appendix B.6) — contrast the *relocated* descriptor,
  whose `content.size` exists precisely because §5.4 mints it. A mandatory A4 at
  tier 1 is therefore satisfiable by **0 of 1743** citations: it would reject the
  entire historical corpus. It is removed from the tier-1 predicate rather than
  left standing as a condition that is simultaneously mandatory and unsatisfiable.
- **A3 is evaluable for 684 of 1743 slot citations, not all of them.** 353
  `output_artifact` + 331 `stderr` citations carry a receipt sha256; the other
  **1059** (`transcript`, `dispatch_intent`, `dispatch_result`) carry none, and
  `transcript_or_log_sha256` — which `verify-lifecycle.sh` does accept — appears on
  **0 of 353** rows. An unconditional A3 would likewise reject 61% of the corpus.

**What tier 1 therefore proves, and what it does not:**

| Row class | Count | Bound by | NOT proven |
| --- | --- | --- | --- |
| Slot citations carrying a receipt sha256 | **684 of 1743** | A1-legacy + A2-legacy + A3-legacy (mandatory and evaluable) + A9 where present | Production provenance (§4.6, §13.2). Size is unbound, because no size was ever recorded. |
| Slot citations carrying no receipt sha256 | **1059 of 1743** | A1-legacy + A2-legacy **only** | **Nothing binds the bytes now at that path to the bytes the run produced.** In-place rewriting of the file at its own recorded path is undetectable for these rows. |
| The same 1059 **after** a hash-backfill sidecar exists **and** the verifier reads it | **0 of 1743 today** — no sidecar has been produced for any deliverable, and none can be, because backfill is unimplemented in this lane (N2, N6) | A1-legacy + A2-legacy + **A3-sidecar** (§8.1 step 5) | **Still not the bytes the run emitted.** A3-sidecar binds only "unchanged since the frozen product commit `C`". The capture→`C` interval carries **no** byte binding, and no design at this rung can manufacture one (§8.1 "What remains unproven"; §4.6 `R4-A12-SCOPE`). Size remains unbound as an *acceptance* condition: `backfilled.size` is a pre-filter, not A4. |

The second row is the honest legacy predicate and it is **today's** state for every one of
those citations: the third row describes a state that **no deliverable is in**, and the
count is 0 rather than a projection, so the table cannot be read as crediting coverage that
backfill has not yet produced. Neither is **a gap this RFC introduces** — the second row is
the measured state of today's contract, which is why §2.1 counts it. What revision 4
retracts is the *claim* that the tier-1 predicate covered it.

**Conditionality here does not reopen the same-path substitution gap, and the
distinction is the whole point.** The gap A11 and §4.4.1 close is *cross-address*
substitution: serving bytes from an address the receipt never named. Tier 1 is
immune to that by construction — A1-legacy admits exactly one address, the
receipt's own recorded string, and A2-legacy forbids redirecting it through a
symlink. What A3-legacy's conditionality leaves open is *same-address*
substitution for the 1059 unhashed rows, which is open **today** and cannot be
closed by predicate wording, because there is no recorded hash to compare against.
It closes only by backfill (below). And it must **never** be used to justify making
A3 or A4 conditional at **tiers 2–3**, where the descriptor supplies both
`content.hash` and `content.size`: there both stay unconditionally mandatory, with
A11 the independent receipt-side comparison on top.

**Backfill — the route that makes the 1059 rows byte-verifiable at tier 1, and it
never touches a receipt.** A deliverable MAY require, and the migration eligibility
gate (§12.2) MUST require for any row it treats as byte-verified, a recorded
**hash/size backfill**.

**Corrected in revision 4, second correction pass — this procedure violated I5 as
first written, and the violation is conceded, not argued.** Revision 4's first draft
of step 3 said "write both into the receipt row as backfilled fields, each carrying
`C` and the backfill timestamp". That is a receipt rewrite. It contradicts **I5**
(§3: *no historical receipt is rewritten, restamped, re-hashed, or re-pointed*),
**§10.2** (*no receipt field is added, changed, restamped, or re-hashed*), the
**§12.3** guarantee (*no receipt is rewritten, restamped, or re-hashed, ever, in
either direction*), and **N5**. Worse, it silently reinstated the exact capability
the board already killed: codex's B.1 finding that the original **H2**
receipt-rebinder "contradicts N5/I5 by rewriting the very receipt the RFC calls
immutable" (§15 H2, Appendix A.2). The only route this RFC offered to make legacy
rows byte-verifiable cannot be a route that breaks the document's own non-negotiable
invariant. The procedure is corrected to the shape **I5 already mandates** — a
separate append-only artifact — which needs no contract change and reopens nothing:

1. Freeze a named product commit `C` (a commit, never a working tree).
2. For each slot citation lacking a receipt sha256, read the blob at the receipt's
   own recorded legacy path in `C`'s tree and compute `sha256` and `size`.
3. **Append** an entry to a **hash-backfill sidecar** — a new artifact, never the
   receipt — at `manifests/evidence-backfill/<deliverable_id>.<UTC>.jcs`:

```
{ schema: "evidence-hash-backfill/1",
  deliverable_id, generated_at, tool_version,
  frozen_product_commit: C,                          # a commit oid, never a working tree
  receipt_source: { path, blob_oid, commit_oid },     # the receipt file BY OID — never edited
  entries: [ {
      run_id, slot,                                   # the §4.2 occurrence key, never the hash
      legacy: { path, git_blob_oid, git_mode },       # the receipt's OWN recorded path, in C
      backfilled: { sha256, size },
      binding_kind: "backfilled-at-verification-time" # NOT recorded by the wrapper at capture
  } ] }
```

4. The receipt is referenced **by blob and commit oid only**, exactly as the §10.3
   binding index references it (§10.3, "Non-mutating"). **No receipt byte changes, no
   receipt field is added, and the receipt file's blob oid after backfill equals its
   blob oid before** — mechanically checkable, and it is the acceptance test for any
   implementation of this step.
5. **A3-sidecar** (defined with the tier-1 predicate above) then becomes
   mandatory-and-evaluable for those rows **for a verifier that reads the sidecar**, and
   only against the sidecar's values. A verifier that does not read it still sees no hash
   on the row and MUST report those citations `unevaluated`
   (`E_CONDITION_UNEVALUATED`, §8.2; §12.2) — **fail-closed, never a vacuous pass**.
   **Corrected in the §0.6 pass:** this step previously read "A3-legacy and A4-legacy then
   become mandatory-and-evaluable", which asserted two conditions this document does not
   have. A4 is **not** in the tier-1 predicate (removed in the §0.4 pass, because no
   receipt records a size), and there was never any `A4-legacy` to promote; A3-legacy is
   by definition the *row-recorded* comparison, so it cannot be the condition a sidecar
   satisfies. Backfill creates a **new, explicitly weaker** condition, and it is now named
   and defined as one instead of borrowing the name of a stronger one.

**Sidecar rules, inherited from §10.3 rather than invented.** Append-only, never
edited. **Collision refusal:** if one `(run_id, slot)` key maps to non-identical
`sha256`/`size` values the run aborts with `E_BINDING_CONFLICT`; never first-match.
**Completeness before reliance:** a partial sidecar does not upgrade the rows it
omits. **Independently recomputable:** any party can recompute every
`backfilled.sha256` from `C` plus the receipt row's own recorded path and confirm the
sidecar agrees; a disagreement is fatal. **Retention:** reachable from the
deliverable's publication ref and covered by the §9.2 GC corpus, so it cannot be
collected as unreferenced. Emitting and auditing it is added to handle **H2** (§15),
which is already defined as a non-mutating tool that "never writes into a receipt" —
the correct home for this by construction.

Backfill is therefore **not** a receipt-schema change; that is the point of the
correction. It is a **new sidecar artifact plus verifier support**, and both are out
of scope for this lane (N2, N6): recorded here as an obligation on whoever implements
migration, not as a mechanism this RFC ships.

**What remains unproven for the 1059 rows, unchanged by this correction.** The
sidecar is **weaker than a capture-time hash**, and moving the binding out of the
receipt does not improve its strength — only its legality under I5. It proves the
bytes have not changed since `C`; it does **not** prove they are the bytes the run
emitted. For the interval between capture and `C` there is **no byte binding at all**,
and this design cannot manufacture one retroactively: every candidate witness of that
interval is authored by the same actor whose bytes are in question — the same
reasoning that forced the A12 retraction (§4.6 `R4-A12-SCOPE`). Before backfill those
citations carry no byte binding whatsoever and are `unevaluated`; after backfill they
carry a verification-time binding, labelled as such in `binding_kind` and never
promoted. The only rung that reaches capture-time binding is **#66** (§13.2), and
nothing here anticipates it.

**Where A11 and A12 stand at tier 1.** A12 is **inapplicable**: nothing has been
relocated, so the bytes are still at the very path an origin anchor would point to.
A11 is **subsumed only where A3-legacy is evaluable** — for the 684 hashed
citations, A3-legacy *is* the receipt-side comparison A11 restores for tiers 2–3.
Revision 3 said A11 was subsumed at tier 1 full stop; that is false for the 1059
unhashed citations, where **neither** A3-legacy nor A11 binds anything and only
A1-legacy's single-address property remains. Correcting this weakens no tier-2/3
condition. **And backfill does not change that half either (§0.6 pass):** A3-sidecar is
not a receipt-side comparison, because the sidecar is not a receipt — it is a separate
artifact written at verification time. So a backfilled row gains a byte binding without
gaining A11, and the sidecar MUST NOT be counted as A11 anywhere.

Tier 1 needs no provenance *seal* because **the address is the receipt's own
recorded string**: cross-address laundering requires serving bytes from an address
the receipt did not name, and here the receipt names exactly one. This is why the
laundering hole only ever existed for tiers 2–3 — precisely as glm scoped it
("whenever tiers 1 and 2 both miss"). Pre-migration verifier behavior is
**unchanged** by this RFC (§12.3): today's verifier already compares only the
hashes that exist, and A3-legacy states that behavior honestly instead of
overstating it.

**Tiers 2–3 — relocated.** Accept iff **ALL** of A1–A12 hold. Byte-equality
alone is never sufficient.

| # | Condition | Failure |
| --- | --- | --- |
| A1 | Entry exists at exactly the **derived** `logical_path` (§5.3) in a tree reachable from a create-only publication ref | `E_NOT_PUBLISHED` |
| A2 | Entry is a regular blob, mode `100644` | `E_ENTRY_TYPE` |
| A3 | `sha256(bytes) == content.hash` | `E_HASH_MISMATCH` |
| A4 | `len(bytes) == content.size` (checked **before** hashing) | `E_SIZE_MISMATCH` |
| A5 | Git blob oid == `git.blob`, under the declared `object_format` | `E_OID_MISMATCH` |
| A6 | Sibling `<logical_path>.evd` exists, parses, and canonicalizes to bytes whose sha256 == the requested `aid` | `E_DESCRIPTOR_MISSING` / `E_DESCRIPTOR_MALFORMED` / `E_AID_MISMATCH` |
| A7 | Descriptor `provenance` **equals field-for-field** the provenance the receipt row asserts (`run_id`, `slot`, `deliverable_id`, `phase`, `round`, `role`, `family`, and `dispatch_id`/`capture_id` where non-null) | `E_PROVENANCE_MISMATCH` |
| A8 | `content.format` recognized, and consistent with `suffix_chain` | `E_FORMAT_UNSUPPORTED` |
| A9 | Where the receipt carries a #129 hygiene sub-block: `hygiene_sha256` matches its seal **and** `validate_capture_hygiene` passes on the resolved bytes (§11) | `E_HYGIENE_INCONSISTENT` |
| A10 | Exactly **one** candidate satisfies every other condition (A1–A9, A11–A12) | `E_AMBIGUOUS` |
| A11 | Where the **receipt row itself** records a sha256 for this slot, `sha256(bytes)` equals **that recorded value** — not merely the descriptor's `content.hash` | `E_RECEIPT_HASH_MISMATCH` |
| A12 | For a `migration`-kind publication, the §4.6 origin anchor verifies in full: receipt-determined `legacy_path`, `origin.commit` reachable from a declared product ref, that tree mapping the path to `origin.blob` at mode `100644`, and the resolved bytes' blob oid equal to `origin.blob` | `E_ORIGIN_MISSING` / `E_ORIGIN_UNREACHABLE` / `E_ORIGIN_UNBOUND` / `E_ORIGIN_MISMATCH` / `E_ORIGIN_UNVERIFIABLE` |

A10 is the criterion revision 1 lacked. glm's nit — "§7.1's failure taxonomy
lacks `E_AMBIGUOUS`, by design, which is the P1 in one line" — was exactly
right, and it is now a fatal error class. **Ambiguity is never resolved by
first-match.**

**A11 and A12 are new in revision 3, and A11 closes a gap neither D.2 seat
raised.** A3 compares the bytes to `content.hash` — a field **inside the
descriptor the publisher authored** — so A1–A10 are self-certifying on bytes: a
publisher could declare a `content.hash` that differs from the receipt's own
recorded sha256 and every condition would still pass. A11 is the independent
receipt-side comparison, and it is the reason the §4.4.1 attack is confined to
genuinely byte-identical cases rather than merely *declared*-identical ones.

Availability is bounded and measured (Appendix B.6): A11 is evaluable for **684 of
1743** slot citations (353 `output_artifact` + 331 `stderr`) and is **vacuous for
the other 1059** (`transcript`, `dispatch_intent`, `dispatch_result` carry no
receipt sha256; `transcript_or_log_sha256` is accepted by `verify-lifecycle.sh` but
appears on **0 of 353** rows). For those 1059, A12 is the only history-side byte
binding — see §4.6. A condition that is vacuous for 61% of citations is stated as
such rather than counted as coverage.

**Neither A11 nor A12 restores G6.** Both are cross-checks against bindings the
publisher did not author. Neither proves that the run named in `provenance`
produced the bytes, and for byte-identical artifacts neither can (§4.6).

**And A12 is weaker than revision 3 said (rev 4).** A12 is a verification-time
history-existence check: it fixes no ordering relative to publication, so for the
1059 no-sha256 citations it binds only against an actor that cannot write a
declared product ref (§4.6 `R4-A12-SCOPE`, N12, H9). "Neither A11 nor A12
restores G6" was true and remains true, but it was never the whole disclosure —
the pre-publication/unforgeability claim was a *separate* claim about A12, and it
is the one now retracted.

### 8.2 Failure taxonomy (typed, fail-closed)

Beyond A1–A12:

| Error | Meaning |
| --- | --- |
| `E_REF_MISSING` | The deliverable's publication ref is not present locally or remotely |
| `E_REF_ADVERTISED_NO_CLOSURE` | Remote advertised the ref but did not deliver its object closure |
| `E_INCOMPLETE_CLOSURE` | Shallow/partial clone or broken promisor; required objects absent (`rev-list --missing=print` non-empty) |
| `E_OBJECT_CORRUPT` | Object unreadable, wrong type, or malformed tree |
| `E_FETCH_FAILED` | Network, auth, or protocol failure — distinct from absence |
| `E_PATH_INVALID` / `E_PATH_COLLISION` | Grammar violation (E4) or case-fold collision (E3) |
| `E_SLOT_UNKNOWN` | Receipt cites an artifact slot the resolver does not know |
| `E_INDEX_INCONSISTENT` | `_index/` disagrees with the tree it describes |
| `E_PUBLICATION_CONFLICT` | Same `pub_id`, different manifest (§7.2) |
| `E_BINDING_CONFLICT` | Migration binding index maps one legacy key to non-identical candidates (§10.3), **or** the hash-backfill sidecar maps one `(run_id, slot)` to non-identical `sha256`/`size` values (§8.1) |
| `E_RECEIPT_HASH_MISMATCH` | Bytes hash-match the descriptor but not the sha256 the **receipt** recorded (A11) |
| `E_ORIGIN_MISSING` | A `migration`-kind descriptor omits any `origin` field (§4.6) |
| `E_ORIGIN_UNREACHABLE` | `origin.commit` is not reachable from any declared product ref (§9.2 set) |
| `E_ORIGIN_UNBOUND` | `origin.commit`'s tree does not map `origin.legacy_path` to `origin.blob` at mode `100644` |
| `E_ORIGIN_MISMATCH` | Resolved bytes' blob oid ≠ `origin.blob`, or `origin.legacy_path` ≠ the receipt's own recorded path |
| `E_ORIGIN_UNVERIFIABLE` | No commit reachable from a declared product ref carries the receipt's recorded path with its recorded bytes (§4.6) |
| `E_RUN_ID_REUSE` | `run_id` or `(run_id, slot)` already present in the U2 uniqueness domain (§4.5 U3) |
| `E_DOMAIN_INCOMPLETE` | The U2 uniqueness domain could not be fully enumerated; the run aborts rather than narrowing to what is visible (§4.5 U2) |
| `E_RELOCATED_UNRESOLVED` | In `relocated-only` verification mode (§12.1.1) the row did not satisfy A1–A12 through the relocated tier — including the case where it would have resolved at tier 1. Tier-1 resolvability is never a pass in that mode (new in rev 4) |
| `E_CONDITION_UNEVALUATED` | A **named** acceptance condition could not be evaluated for this row/slot, so it is neither satisfied nor violated: no sha256 exists to compare against (A3-legacy with no row hash and no sidecar entry, §8.1), no `.evd` descriptor exists (A5–A8), `origin.commit` is unreachable, or a hygiene-bearing row has no R3 entry point (§11). Carries the condition name and the reason; **never reported as satisfied** (added in the §0.6 pass — the class was load-bearing in §8.1, §12.1.1 and §12.2 and had no type) |

**`E_CONDITION_UNEVALUATED` is the one entry in this table whose disposition is
context-dependent, and it is written that way because it genuinely is.** Collapsing the
three contexts into one verdict would be an overclaim in one direction or a false failure in
the other:

- **At tier 1, in the resolver's default mode (§8.1):** it is a **recorded non-pass, not a
  row rejection.** Tier 1 accepts on A1-legacy + A2-legacy + A3-legacy/A3-sidecar *where
  evaluable* + A9 where present, so an unevaluable A3 does not reject the row — it means the
  row resolved with **no byte binding**, which is the honest measured state of 1059 of 1743
  citations today. Reporting it as a failure would claim today's verifier rejects that
  corpus; it does not (§12.3).
- **In `relocated-only` verification mode (§12.1.1):** it is a **failure**. That mode has no
  "not applicable" outcome, and the removal gate it feeds is destructive.
- **In the §12.2 migration eligibility gate:** it is a **failure of the byte-verified
  classification** for that citation — the citation MUST NOT be counted toward
  byte-verified coverage — while the deliverable may still be declared eligible under an
  explicitly recorded reduced-coverage disposition.

In every context the same two rules hold without exception: it MUST be emitted with the
condition name attached, and it MUST NOT be silently upgraded to satisfied. Whether a
resolver invocation exits non-zero on it is fixed by the mode it was invoked in, and the
mode is always recorded alongside the outcome.

codex's specific requirement is adopted: **`E_NOT_FOUND` is removed** as a
catch-all. It collapsed "ordinary absence," "ref present but object missing,"
and "fetch failed" into one signal, which is precisely the conflation that lets
an infrastructure failure read as benign. Those are now three distinct errors.

Every failure is **non-zero exit + typed reason**, propagated so
`verify-lifecycle.sh` / `verify-family-dispatch.sh` fail closed. A resolver that
cannot satisfy A1–A12 **MUST fail**; it MUST NOT substitute, repair, or
approximate evidence.

**How `E_CONDITION_UNEVALUATED` sits inside that rule, stated to remove an apparent
contradiction (§0.6 pass).** "Cannot satisfy A1–A12" is a statement about the **relocated**
predicate, and every relocated context — tiers 2–3, `relocated-only` mode, the §12.2
byte-verified classification — treats the code as a failure, so the rule is absolute there.
Tier 1 is not an exception carved into that rule; it is a **different predicate** (§8.1),
which A5–A8, A11 and A12 are not part of and which never claimed to bind bytes without a
recorded hash. What is forbidden everywhere, and is the actual content of the rule, is
**reporting an unevaluable condition as satisfied**. A tier-1 row that resolves with
`E_CONDITION_UNEVALUATED` on A3 is accepted *as an unbound row and labelled as one* — it is
not repaired, not approximated, and not counted as verified by any gate (§12.2).

## 9. Retention, garbage collection, orphan cleanup

### 9.1 Retention

Any object referenced by any receipt is retained (I1). This now follows from
§6.1's create-only topology rather than from an unstated assumption: every
published object is reachable from a ref that is never advanced or deleted
outside audited GC, so ordinary `git gc` cannot collect it.

### 9.2 GC (authorized only, with a defined corpus and a quiesce)

Revision 1's "no receipt in the entire receipt corpus references it" was not
operationally defined. Definitions:

- **The authoritative receipt corpus** is the union, over an explicitly
  enumerated set of product refs (default: `refs/heads/main` plus every
  `refs/tags/v*`, declared in the GC invocation and recorded in its audit
  entry), of every `*receipts.yaml` reachable from those refs — **plus** every
  migration binding index (§10.3). A GC run that cannot enumerate its full
  declared set **aborts**.
- **Quiesce.** GC records the corpus snapshot oid it scanned. Before deleting,
  it re-verifies that no publication ref and no product ref in the declared set
  has moved since that snapshot (compare-and-swap on the observed oids). Any
  movement **aborts** the run. This closes codex's stale-snapshot race for
  well-behaved runs; per §7.4 item 3 it does not make a mis-authorized run
  impossible.
- **Authority.** GC is the *single* authorized mutation of the protected
  namespace, and requires an audit-logged reason and two-person/maintainer
  authority. GC never touches a referenced object.

### 9.3 Orphans and residue (now distinguished)

Revision 1 conflated two states glm correctly separated:

- **Orphan** — a *reachable*, durable, fetchable object with no referring
  receipt (arises S2→S3, §7.3). Safe by construction; the only GC-eligible
  class. Cleanup is reporting-first: list, prove non-reference against the
  §9.2 corpus, then collect under GC authority. No orphan is deleted merely for
  being old.
- **Pre-publication residue** — *unreachable* loose objects from a crash during
  S1. Not an orphan, not fetchable, not durable. Reclaimed by ordinary `git gc`
  with no audit requirement, because by construction no receipt can reference
  it: receipts are written only at S3.

## 10. Historical dual-read (no restamping, no re-hashing)

### 10.1 What revision 1 got wrong

Revision 1 §8 said: "**The sha256 is the join key** across old and new
location." Given §2.1's measurements — 745 ambiguous hash classes, one of them
110 receipts deep — that sentence is the laundering hole in literal form. It is
**deleted**.

### 10.2 The replacement: derive, don't restamp

A legacy receipt row already carries everything the derivation of §5.3 needs.
Measured over all 353 historical rows: `run_id`, `deliverable_id`, `phase`, and
`round` are present in **100%** of rows; `run_id` is unique **353/353**; and
`(run_id, slot)` is unique **1743/1743** with zero collisions.

Therefore, for a legacy row and slot the verifier **computes**
`logical_path` and the expected provenance block, then resolves under §8.1. The
join key is the derived occurrence address, never the hash. Concretely:

- No receipt field is added, changed, restamped, or re-hashed (I5). The
  derivation is a *pure function evaluated at verification time*. This holds for
  the §8.1 hash/size backfill too: it appends to a separate sidecar keyed by
  `(run_id, slot)` and leaves the receipt's blob oid unchanged.
- The recorded `sha256` keeps its existing role: condition A3, a necessary check
  on the bytes — never the address.
- Legacy `capture_id`/`dispatch_id` may be `null` (§12.2); the descriptor
  records them as explicit `null` and A7 compares only non-null fields, so
  pre-#61 rows resolve on `run_id` alone, which is measurably sufficient.

**Coexistence, not equivalence.** Historical receipts keep their literal
recorded paths. The relocated corpus is a *superset addressing* of the same
bytes, never a replacement — mirroring the v1→v2 run-id coexistence posture:
assert coexistence, never equivalence; disjoint addressing, no restamping.

### 10.3 Migration binding index (append-only, non-mutating)

codex asked for a versioned append-only index binding each historical receipt
identity to exactly one evidence object. Adopted, with one deliberate
difference: the index is a **witness**, not a **substitute** for derivation.
Derivation is authoritative; the index records what a specific migration run
actually did, so the act is auditable and reversible.

`manifests/evidence-migration/<deliverable_id>.<UTC>.jcs` — append-only, never
edited, published as a blob and reachable from the deliverable's publication ref
(so it is retained under the same protection as the evidence):

```
{ schema: "evidence-migration/1",
  deliverable_id, generated_at, tool_version,
  receipt_source: { path, blob_oid, commit_oid },   # the literal receipt file, by oid
  entries: [ {
      run_id, slot,
      legacy: { path, sha256, git_blob_oid, git_mode },  # ORIGINAL pathname AND mode
      target: { aid, logical_path, hash, size, format },
      reverse: { restore_path, restore_mode }            # for rollback (§12.4)
  } ] }
```

Rules:

- **Collision refusal.** If one legacy key maps to non-identical candidates, the
  run **aborts** with `E_BINDING_CONFLICT`. Never first-match.
- **Completeness before mutation.** A full dry run must produce an entry for
  every cited artifact of every row. Missing, duplicate, ambiguous, or
  non-regular entries abort **before anything is removed**.
- **Non-mutating.** The index references the receipt file by blob/commit oid. It
  never writes into it. This is why H2 had to be redefined (§15).
- **Authorization and retention.** Generated only under the same maintainer
  authority as migration; retained forever as part of the evidence closure;
  covered by the §9.2 GC corpus so its targets can never be GC'd as
  unreferenced.
- **Verifiable independently.** Any party can recompute every `target.aid` from
  the receipt row plus the published bytes and confirm the index agrees. A
  disagreement is fatal.

## 11. Composition with #129 (capture hygiene)

`scripts/_lib/capture_hygiene.py` (V2-I129, Move 6 slice 5) governs *how bytes
are finalized before hashing* (deterministic head/tail truncation + fixed
container gzip, default-off). This RFC governs *where the finalized bytes live
and how their identity survives relocation*. #129 behavior is unchanged and
unconditioned by this RFC.

Revision 1 asserted orthogonality and left it there. glm showed that
orthogonality at byte-finalization does not by itself carry #129's
redaction-honesty contract through *verification*. The premise that the RFC
"drops" #129's fields is rebutted in Appendix A.3 — those fields live in the
receipt's hygiene sub-block, which this RFC never proposed touching. But the
underlying gap was real and unstated. Three rules close it:

- **R1 — the hygiene sub-block is retained verbatim.** A new-format receipt row
  MUST carry the #129 hygiene sub-block **unchanged and complete**, alongside
  the `aid`. `aid` is **additive**; it replaces no existing receipt field.
  Dropping or thinning the sub-block is a schema violation, not an optimization.
- **R2 — the seal.** `content.hygiene_sha256` is the sha256 of the canonical
  (JCS, §4.3) serialization of that sub-block. It is inside the descriptor, so
  it is inside `aid`. A sub-block edited after publication therefore breaks A6
  or A9. This binds redaction metadata to the occurrence with the same strength
  as the bytes.
- **R3 — the resolver must be able to run #129's checks, which requires a new
  entry point.** `validate_capture_hygiene(sub, committed_path, content_bytes)`
  takes a **filesystem path** and calls `Path(committed_path).is_file()` /
  `.stat().st_size` / `.suffix` / `is_gzip_file(p)`. A resolver returning bytes
  from a Git object has **no such path**, so as written the function cannot be
  invoked on relocated evidence at all. H1/H4 MUST therefore add a
  bytes-and-metadata entry point (or materialize to a temp path whose
  `suffix_chain` is preserved per E7) so every hygiene check — committed size,
  compression/extension agreement, count consistency, marker reconstruction
  from `original_sha256`, marker placement at the declared head offset, and
  final-size agreement — runs unchanged on resolved bytes. Until that entry
  point exists, migrating a **hygiene-bearing** capture is **not authorized**.

  **Wording corrected in revision 3 (codex D.2 §6, glm D.2 P2-2 — same defect,
  two seats).** Revision 2 wrote "*truncated* capture" here, which was narrower
  than the §12.2 gate's "hygiene-bearing row" and narrower than the actual
  dependency: the path-derived committed-size, compression/extension, and gzip
  probes apply to **untruncated** hygiene-bearing rows too, and A9 invokes
  `validate_capture_hygiene` whenever a #129 sub-block is present regardless of
  `truncated`. Both seats reached the same stricter bound; it is adopted, and §12.2
  is now the *matching* bound rather than the stricter one. Currently moot —
  **0 of 353** rows carry a #129 sub-block of any kind — so this is a forward
  correction, which is exactly why it needed fixing before it stopped being moot.

This is a genuine finding neither seat stated in this form: the obstacle is not
missing metadata, it is an API shape that assumes a working-tree file. Naming it
prevents H4 shipping a resolver path that silently skips A9.

Rule 3 of `docs/review-board-archival-policy.md` (`.prompts/` and `.raw/` move
with their round) is preserved: a round's artifacts share one evidence
publication, and per-run derivation (§5.2) keeps each round's bytes separately
addressable.

## 12. Migration and rollback

### 12.1 Migration is maintainer-gated and out of scope for this lane

When authorized, migration is per-deliverable and monotonic:

1. **Preflight** (§6.3) passes on the target forge; **eligibility** (§12.2)
   passes for the deliverable.
2. **Dry run** produces a complete binding index (§10.3) with zero conflicts.
3. **Publish** to `refs/evidence/pub/...` via §7.2, closure-verified.
4. **Verify in `relocated-only` resolution mode** (§12.1.1) that **every** receipt
   row resolves under §8.1 A1–A12 — including A9 for hygiene-bearing rows, A11
   wherever the receipt records a sha256, and A12's origin anchor for every cited
   slot. A run in the resolver's **default** mode does **not** satisfy this step.
5. **Removal gate** — the removal commit is admissible only if a recorded
   `relocated-only` verification result from step 4 — the named artifact
   `manifests/evidence-relocated-only/<deliverable_id>.<UTC>.jcs`, schema
   `evidence-relocated-only-verification/1` (§12.1.1) — satisfies **every one of the
   thirteen admissibility conjuncts AD1–AD13 of §12.1.1**. Those conjuncts are what "covers
   **100%** of the deliverable's receipt rows and slots" has to mean mechanically:
   totals **recomputed from the receipt corpus** rather than read off the artifact (AD1);
   one unique `accepted: true` outcome, with an empty `errors` array, for **every** cited
   `(run_id, slot)` (AD3–AD5); every required condition evaluated **exactly once** per
   outcome (AD6); aggregate totals **reconciled** to the outcomes rather than declared
   (AD7); a **non-zero floor**, so an empty corpus cannot pass vacuously (AD8); a literal
   `relocated-only` mode that **no default-mode run can ever satisfy** (AD9); the
   publication that is about to become authoritative (AD10); a receipt corpus **the gate
   enumerates for itself** for `deliverable_id`, set-equal to what the artifact declares, so
   the artifact cannot choose a real-but-irrelevant source (AD11); acceptance **recomputed
   from per-condition results**, never read off `accepted` / `conditions_evaluated` / an
   empty `errors` array (AD12); and every condition result carrying a **proof the gate
   re-derives** from git objects and receipt bytes it reads itself (AD13). Partial coverage
   does not gate; **an empty or all-zero artifact does not gate**; **an artifact that is
   self-consistent over a corpus it selected for itself does not gate**; **an outcome that
   names conditions without carrying their results does not gate**; a default-mode run can
   never gate; **prose does not gate** — the gate reads that file *and recomputes what it
   claims*.
6. **Only then** remove the product-tree copies in a separate, reviewable commit.

Bytes exist under a create-only protected ref, and every row is proven resolvable
**through the relocated tier**, before any working-tree copy is removed.

#### 12.1.1 `relocated-only` verification mode (new in rev 4, and it fixes a real ordering defect)

**The defect, stated plainly (post-board maintainer falsification review).**
Revision 3's step 4 ran *before* deletion, and §8.1's resolution order puts
**tier 1 — the still-present legacy product-tree path — first**. So every row could
satisfy "resolves under A1–A12" by resolving at tier 1, where the relocated-tier
conditions are *by definition not evaluable* (§8.1) and A5–A8, A11 and A12 are
never exercised at all. Migration could therefore pass its own pre-deletion
verification without a single byte being read through the published descriptor —
and the first relocated-tier failure would surface only **after** step 6 deleted the
fallback. That inverts the whole point of verifying before deleting.

**The mode.** `relocated-only` is a resolver *verification* mode, not a new tier and
not a change to the default resolution order:

- **Tier 1 is disabled outright.** The working-tree/legacy path is not consulted,
  not as a fallback and not as a tie-breaker, even when it exists and even when the
  relocated resolution fails. A row that resolves only at tier 1 is a **failure** in
  this mode, typed `E_RELOCATED_UNRESOLVED`.
- **Every accepted row must satisfy the full relocated predicate** — A1–A12, no
  exemptions, including A6's `.evd` descriptor, A7's field-for-field provenance
  equality, A10's uniqueness, A11 wherever the receipt records a sha256, and A12's
  origin anchor for every cited slot.
- **`unevaluated` is a failure, not a pass.** A condition that cannot be evaluated
  (a missing descriptor, an unreachable origin commit, a hygiene-bearing row with no
  R3 entry point per §11) fails the row, typed `E_CONDITION_UNEVALUATED` (§8.2). This
  mode has no "not applicable" outcome: that outcome exists only at tier 1, which is
  disabled.
- **The result is a recorded artifact, and it is named here (§0.6 pass) rather than
  described.** Step 5's removal gate is the one destructive step in this design, and it
  was gating on an artifact with no path, no schema and no owning handle — unlike its two
  siblings, the §10.3 binding index and the §8.1 backfill sidecar, which have all three.
  The artifact is `manifests/evidence-relocated-only/<deliverable_id>.<UTC>.jcs`, schema
  `evidence-relocated-only-verification/1`:

```
{ schema: "evidence-relocated-only-verification/1",
  deliverable_id, generated_at, tool_version,
  mode: "relocated-only",                   # literal; a default-mode run MUST NOT emit this schema
  publication: { pub_id, ref, ref_tip },    # the publication about to become authoritative
  receipt_source: [ { path, blob_oid, commit_oid } ],  # the COMPLETE corpus. AD11 set-equates
                                            # it to the gate's OWN enumeration, and refuses a
                                            # source the ARTIFACT selected
  coverage: { rows_total, rows_checked, slots_total, slots_checked },
  outcomes: [ { run_id, slot, accepted: bool,
                conditions_evaluated: [ "A1", … , "A12" ],
                conditions: [ { condition, result, proof } ],   # result ∈ pass|fail|unevaluated.
                                            # AD12 RECOMPUTES accepted from these results and
                                            # AD13 RECOMPUTES each proof; a NAME is not a RESULT
                errors: [ { code, condition } ] } ],   # code ∈ §8.2, incl. E_RELOCATED_UNRESOLVED
  totals: { accepted, e_relocated_unresolved, e_condition_unevaluated, other_errors } }
```

  **Rules, inherited from §10.3 rather than invented:** append-only and never edited;
  produced only under the same maintainer authority as migration; reachable from the
  deliverable's publication ref and covered by the §9.2 GC corpus; independently
  recomputable by re-running the mode against the same `ref_tip`.

  **Admissibility, restated as a closed thirteen-conjunct predicate (AD1–AD13): ten written
  after the FIRST authorized terminal re-review (§0.7), and AD11–AD13 added after the SECOND
  (§0.8), which showed the ten were still bypassable.** The earlier formulation of this paragraph
  admitted step 5 on four equalities — `rows_checked == rows_total`,
  `slots_checked == slots_total`, a matching `ref_tip`, and zero error totals — **every one
  of which an artifact declaring nothing at all satisfies.** An artifact with
  `rows_total: 0`, `rows_checked: 0`, `slots_total: 0`, `slots_checked: 0`, an empty
  `outcomes` array, all-zero `totals` and the current `ref_tip` passed all four while
  checking **not one receipt row**, and step 5 would have admitted, on that artifact, the
  commit that **destroys the legacy evidence**. Naming the artifact in the §0.6 pass turned
  prose into a file; it did not bind that file to the property the gate asserts. Because
  step 5 authorizes the one destructive act in this design, a vacuous pass is its **worst
  possible failure mode**.

  **The second re-review then showed that ten was still not enough, and AD11–AD13 close what
  it found (§0.8).** Two holes, both of them in what the ten conjuncts *believed*: (i) every
  one of AD1–AD10 derived its counts from the `receipt_source` **the artifact itself named**,
  and nothing bound that source to the corpus of the deliverable whose evidence step 6
  deletes — so an artifact naming a real, reachable, **irrelevant one-row** receipt file
  satisfied all ten with `1/1` coverage while checking **zero rows of the victim
  deliverable**; and (ii) `conditions_evaluated` carries condition **names**, never condition
  **results**, so an outcome could assert all twelve names, set `accepted: true` and
  `errors: []`, and satisfy AD5/AD6 without any condition ever having been evaluated. Both
  counterexamples are constructed and refused in the falsification evidence for the §0.8
  pass. The gate is therefore specified as **thirteen** conjuncts, **all** of which must hold:

  - **AD1 — totals are derived, never believed.** The gate MUST recompute `rows_expected`
    and `slots_expected` **itself**, over the corpus AD11 binds — every entry of
    `receipt_source[]`, each read at its own `blob_oid` / `commit_oid` — and MUST require
    `coverage.rows_total == rows_expected` and
    `coverage.slots_total == slots_expected`. The artifact's declared totals are an *input
    to a comparison*, never the basis of one. AD2–AD13 are evaluated against the derived
    counts. **Deriving over a source the artifact chose is not derivation:** AD1 is evidence
    only in conjunction with AD11, which fixes *which* corpus it derives over.
  - **AD2 — full sweep.** `coverage.rows_checked == coverage.rows_total` and
    `coverage.slots_checked == coverage.slots_total` — retained, now over derived totals.
  - **AD3 — one outcome per cited slot, no more and no fewer.** The set of
    `(run_id, slot)` pairs over `outcomes[]` MUST equal, **exactly**, the set enumerated
    from the AD11-bound corpus: no omitted slot, no unrecognized slot, and **no duplicate
    pair** (a repeated pair is a refusal, not a re-check).
  - **AD4 — cardinality binds coverage to outcomes.**
    `len(outcomes) == coverage.slots_checked == slots_expected`. A coverage number no
    outcome supports is inadmissible.
  - **AD5 — every outcome accepted, with an empty `errors` array.** `accepted: true` for
    **every** entry and `errors: []` for **every** entry. `accepted: false` is a refusal to
    delete whether or not it carries an error; an `accepted: true` entry carrying a
    non-empty `errors` array is self-contradictory and equally inadmissible. **AD5 checks the
    SHAPE of an assertion and cannot check its truth** — `accepted` and `errors` are only
    admissible after AD12 has recomputed both from per-condition results.
  - **AD6 — every required condition evaluated exactly once.** For every outcome,
    `conditions_evaluated` MUST contain each condition this mode requires — A1–A12, no
    exemptions — **exactly once**: no omission, no duplicate, no unrecognized entry.
    **A NAME IS NOT A RESULT:** AD6 proves twelve names occur once each and proves nothing
    about whether any condition ran. That is AD12/AD13's job, and AD6 is inadmissible
    evidence of evaluation on its own.
  - **AD7 — totals reconcile to the outcomes.** `totals.accepted` MUST equal the number of
    outcomes with `accepted: true`, and each of `totals.e_relocated_unresolved`,
    `totals.e_condition_unevaluated` and `totals.other_errors` MUST equal the count
    recomputed from `outcomes[].errors[].code`. Under AD5 that makes `accepted` equal
    `slots_expected` and every error total zero — but those zeros are **derived and
    cross-checked**, never asserted.
  - **AD8 — non-zero floor: an empty corpus can never satisfy this gate.**
    `rows_expected >= 1` and `slots_expected >= 1`. A deliverable with no receipt rows or
    no cited slots has nothing to relocate and is not migration-eligible under §12.2, so it
    cannot reach step 5 at all; if it somehow does, the floor refuses it. **Vacuous truth is
    not coverage.**
  - **AD9 — the mode is literal, and no default-mode run can ever satisfy this gate.**
    `mode` MUST be the literal string `relocated-only`. A default-mode run **MUST NOT emit
    this schema at all**, so it is refused twice over: by the literal check, and by there
    being no artifact for it to present. No number of default-mode runs substitutes for one
    `relocated-only` run, and a default-mode run **cannot** satisfy step 4 either.
  - **AD10 — the publication is the one about to become authoritative.**
    `publication.ref_tip` MUST equal the tip of the publication ref that step 6's removal
    makes the sole source, and `publication.pub_id` / `publication.ref` MUST name that same
    publication — retained.
  - **AD11 — the receipt corpus is determined by the GATE, never selected by the artifact.**
    AD1–AD10 all derive from `receipt_source[]`, so an artifact that picks its own source can
    satisfy every one of them over a real, reachable, **irrelevant** file while checking not
    one row of the deliverable step 6 deletes. The gate MUST therefore enumerate the corpus
    **before, and independently of, reading the artifact**: from
    `manifests/<deliverable_id>.yaml` → `artifacts.lifecycle_receipts`, together with every
    other path that manifest declares receipt-bearing for `deliverable_id`, resolved in the
    tree of `commit_oid_expected` — the **parent of the removal commit**, which is the tree
    step 6 is about to change. It MUST then require **set equality, not containment**, between
    `{ e.path for e in receipt_source }` and that enumeration: no missing file, no extra file,
    no substitute file. For every entry it MUST require that `blob_oid` is the oid git reports
    for that `path` at that `commit_oid`, and that every `commit_oid` equals
    `commit_oid_expected`. **A source the artifact chose is not evidence about a deliverable
    the artifact did not check.** A corpus that cannot be enumerated at all fails the gate
    under the closure clause below, exactly as a violated conjunct does.
  - **AD12 — acceptance is DERIVED from per-condition results, never read off the artifact.**
    `accepted`, `conditions_evaluated` and an empty `errors` array are **assertions**, and
    AD5/AD6 check only their shape: an outcome may name all twelve conditions, declare
    `accepted: true` and `errors: []` with no condition ever evaluated. Every outcome MUST
    therefore carry `conditions[]` holding **exactly one** record per condition A1–A12, each
    `{ condition, result, proof }` with `result` one of `pass`, `fail`, `unevaluated`. The
    gate MUST compute `accepted_derived` as "every one of the twelve results is `pass`", MUST
    require `outcome.accepted == accepted_derived`, and MUST require `errors[]` to equal the
    error list **it recomputes** from the non-`pass` results — an `unevaluated` result
    recomputing to `E_CONDITION_UNEVALUATED` (§8.2) and never to a pass, an omission or a "not
    applicable", which this mode does not have. `conditions_evaluated` survives only as a
    redundant restatement and MUST equal the `condition` multiset of `conditions[]`; where the
    two disagree, **`conditions[]` governs and the artifact is refused**. An outcome missing a
    `conditions[]` record for any required condition is refused as `unevaluated`, whatever it
    declares. **This is where `E_CONDITION_UNEVALUATED` stops being launderable at the
    artifact boundary.**
  - **AD13 — every condition result carries a proof the gate RECOMPUTES.** AD12 on its own
    still reads results out of the artifact, so each `conditions[]` record MUST carry a
    `proof` the gate can re-derive **without trusting the record**: for A6 the descriptor blob
    oid read; for A7 the provenance tuple compared and the descriptor it was read from; for
    A10 the competing candidates rejected; for A11 the sha256 recorded in the receipt row and
    the blob oid it was recomputed over; for A12 the origin commit and the slot path anchored
    in it. The gate MUST recompute each proof and MUST require agreement. A record whose proof
    is absent, malformed, or does not recompute is **`unevaluated`**, which AD12 turns into a
    refusal; a `pass` asserted with no recomputable proof is refused, not believed. This is
    the conjunct that makes the other twelve resistant to a self-consistent fabrication: the
    artifact must agree with **git objects and receipt bytes the gate reads for itself**, over
    a corpus **the gate** chose.

  A missing, partial, stale, vacuous, self-inconsistent, self-sourced, result-free or
  default-mode artifact is a **refusal to delete**, never a warning. **The conjunction is
  closed:** an implementation MUST NOT admit step 5 on any weaker predicate, and MUST NOT
  treat an unevaluatable conjunct as satisfied — an admissibility conjunct that cannot be
  evaluated (an unreachable `receipt_source` entry, a corpus that cannot be enumerated, or a
  proof that cannot be recomputed) fails the gate exactly as a violated conjunct does.
- **It never runs on the deletion commit's tree.** The mode is defined so that the
  legacy copies are still present on disk while it runs — it *declines* to read them.
  Verification must never depend on deletion having already happened; that ordering
  would be non-monotonic and would leave no fallback if it failed.

**Why not simply delete first and then verify.** Because then a failure has no
recovery path short of a revert, and the RFC's monotonicity property (§12) would be
lost. Disabling tier 1 for the duration of the check achieves the same evidential
force — the relocated tier must stand on its own — while keeping the legacy bytes on
disk as a rollback (§12.4) until step 6.

**Design-only.** No resolver, no CLI flag, and no verification mode is implemented in
this lane (N1, N2, N6). `relocated-only` is a **requirement on the migration
implementation**, and `E_RELOCATED_UNRESOLVED` is added to §8.2's taxonomy as part of
that requirement, not as shipped behavior. **Ownership named in the §0.6 pass:** the mode
and the artifact above belong to handle **H1** (§15), which already owns acceptance A1–A12
and the §8.2 taxonomy — so no new handle is created and nothing here becomes authorized or
shipped. A requirement with no owning handle is a requirement nobody has been asked to
implement, which is why it is assigned rather than left implicit.

**And the closure clause is a REQUIREMENT, not a mechanism — stated plainly because the
second authorized re-review was right to say so (§0.8).** "An implementation MUST NOT admit
step 5 on any weaker predicate" binds a future conforming implementation. In *this* lane it
enforces nothing, because this lane ships nothing: there is no code path that reads an
`evidence-relocated-only-verification/1` artifact, so no sentence in this document can refuse
one. What AD1–AD13 buy here is that the obligation is **complete and closed on paper** before
anyone writes the destructive step, and that each conjunct names the computation it requires
rather than the assertion it will accept. Whoever implements H1 must make AD1–AD13 executable;
until then the removal gate is specified, not enforced, and no D.6 row in this lane may claim
otherwise.

**Step 4 is not self-certifying, and revision 2 read as though it were.** Before
A11/A12, "every row resolves" was satisfiable by descriptors the migration itself
minted — including from bytes that were never at the row's own path, which the
110-row empty-hash class made concretely reachable (§4.4.1). With A11 and A12, step
4 additionally proves receipt-side byte agreement where a hash exists and
history-side object agreement for every cited slot. With `relocated-only` it
additionally proves that the agreement was reached **through the published
descriptor rather than through the copy that is about to be deleted**. It still does
**not** prove production provenance (§4.6, §13.2).

### 12.2 Eligibility gate (and the measured pre-#61 subset)

A deliverable is **migration-eligible** iff, for every receipt row: `run_id`,
`deliverable_id`, `phase`, `round` are present; every cited slot is recognized;
every derived path satisfies E1–E7; the derived paths are collision-free under
E3; and every hygiene-bearing row can be validated through the R3 entry point.

**Four conditions added in revision 3**, each traceable to a D.2 P1:

- **Frozen-corpus uniqueness, verified rather than assumed.** The migration gate
  MUST freeze the enumerated legacy corpus and verify `run_id` and
  `(run_id, slot)` uniqueness over it at gate time. §2.1's 353/353 and 1743/1743
  are what makes this *expected to pass*; they are not a substitute for running it
  (§2.1, U5).
- **No fallback-generated rows until H7.** A row whose `run_id` was produced by
  the non-conformant fallback generator (`scripts/llm-dev:1295`, no nonce — §4.5
  U1) is **not eligible**, because its key can recur by construction. This
  restriction lifts only when H7 ships.
- **Origin anchor resolvable for every cited slot.** Every citation must have a
  commit reachable from a declared product ref (§9.2) whose tree carries the
  receipt's own recorded path with bytes matching the receipt's recorded sha256
  where one exists (§4.6). Any citation without such a commit is
  `E_ORIGIN_UNVERIFIABLE` and makes the deliverable ineligible. **Bounded in
  revision 4:** this is an existence check at gate time only. For the 1059
  citations with no receipt sha256 it is satisfied by *any* product-ref-reachable
  commit carrying the path, including one created after publication, so it is not
  evidence of pre-publication existence (§4.6 `R4-A12-SCOPE`, N12).
- **U2 domain fully enumerable.** If the uniqueness domain cannot be completely
  enumerated, the gate aborts with `E_DOMAIN_INCOMPLETE` rather than proceeding
  over the visible subset.

**One condition added in revision 4** (post-board maintainer falsification review),
which is the §8.1 tier-1 correction carried into the gate:

- **No row may be treated as byte-verified on a hash it does not have.** For every
  slot citation the gate classifies as byte-verified, a sha256 for that slot MUST be
  **available to the gate** — either recorded in the receipt row by the wrapper at
  capture time, **or** carried in the §8.1 append-only **hash-backfill sidecar**
  bound to that row by `(run_id, slot)` (frozen product commit `C`,
  `binding_kind: backfilled-at-verification-time`). The gate MUST NOT expect the
  backfilled value on the receipt row and MUST NOT write it there: the receipt is
  never modified (I5, N5, §12.3). The gate MUST record which of the two sources it
  used per citation, because they are not equally strong — a capture-time hash binds
  the bytes the run emitted (**A3-legacy**), a backfilled one binds only "unchanged since
  `C`" (**A3-sidecar**, §8.1; the two conditions are named separately as of the §0.6 pass
  precisely so a gate cannot report one as the other).
  Citations with neither MUST be reported
  as `unevaluated` — typed **`E_CONDITION_UNEVALUATED`** (§8.2) — in the gate's own output
  and MUST NOT be counted toward
  byte-verified coverage. Measured today that is **1059 of 1743** citations, so a
  deliverable that requires full byte-verified coverage is **not migration-eligible
  until backfill runs**. The gate may still declare such a deliverable eligible under
  an explicitly recorded reduced-coverage disposition — which MUST state the
  `E_CONDITION_UNEVALUATED` count it is accepting, so the disposition cannot be recorded
  without naming its own size; what it may not do is call
  those rows verified.

Measured against the current corpus, **the origin-anchor condition is the only one
of the four that actually binds**, and it does not hold at `HEAD`: 2 of 1743
citations are absent from `HEAD`, and 42 citations across 15 paths do not hash-match
at `HEAD` (Appendix B.6). Those 42 are the §5.2 round-overwrite drift and require a
history-resident anchor commit; the 2 absent captures require one as well, or their
deliverable does not migrate. This is a real restriction on real rows, recorded
rather than smoothed over.

The fallback exclusion, by contrast, is currently **vacuous**: measured, **0 of 353**
rows carry a `run_id` matching the fallback pattern (`…-fallback-r<N>`) and **0**
carry a `.generated-r<N>` `capture_id` (Appendix B.7). So today it strands nothing —
it is a forward guard against a generator that would otherwise produce recurring
keys, in the same posture as the R3 restriction (§11), which is also currently moot
at 0 of 353 rows. Both are stated as forward guards rather than counted as
present-day coverage.

On field presence and uniqueness, all 353 rows pass. Note the one boundary case,
since it disproves a
tempting simpler design: the 22 rows in
`review-board/issue-5-lifecycle-receipts-lifecycle-receipts.yaml` are pre-#61
and carry **neither `capture_id` nor `dispatch_id`**. A `capture_id`-keyed
derivation would have stranded exactly those rows. `run_id`-keyed derivation
covers them, which is why `run_id` is the primary key in §4.2. Their descriptors
record both fields as explicit `null`, and A7 compares non-null fields only.

An ineligible deliverable is **not migrated**; it stays in the product tree and
remains verifiable there **to exactly the extent tier 1 verifies it** — which, per
§8.1, is A1-legacy + A2-legacy for every row, plus A3-legacy for the 684 of 1743
citations that carry a receipt sha256, and no byte binding at all for the other 1059
until backfill runs. Revision 3 said "fully verifiable"; that overstated tier 1 in
the same way the tier-1 predicate did, and it is corrected here (rev 4).
Ineligibility is a recorded outcome, never a downgrade to a weaker check.

### 12.3 Verification preservation, bounded honestly

**RETRACTED (revision 1, §8):** "this RFC is backward-compatible by
construction." codex and glm both showed the property holds only *until*
relocation is authorized and breaks exactly when the value proposition
activates. Precisely:

| Claim | Status |
| --- | --- |
| No receipt is rewritten, restamped, or re-hashed, ever, in either direction | **Guaranteed in full** (I5) — including the §8.1 hash/size backfill, which appends to a separate sidecar and leaves the receipt's blob oid unchanged. Revision 4's first draft wrote the backfill into the row and broke this guarantee; corrected in §8.1. |
| Pre-removal (evidence still at legacy paths): every existing verifier passes unchanged | **Guaranteed in full** |
| Post-removal: receipts remain verifiable | **Guaranteed only for a resolver-aware verifier** shipping H1 + H4, at or above the version that introduces them |
| Post-removal: a verifier predating the resolver still passes | **NOT guaranteed — it FAILS.** Stated plainly, not promised away |
| Rollback restores old-verifier operation byte-exactly | **Guaranteed in full** (§12.4) |

The post-removal failure mode is **fail-closed**: an old verifier reports a
missing path and exits non-zero. It does not pass vacuously. A migrated
lifecycle therefore declares a **minimum verifier version**, recorded in the
binding index (`tool_version`); running below it is an error, not a silent
downgrade.

### 12.4 Rollback (symmetric and verification-preserving)

codex correctly noted that revision 1's rollback restored old-verifier operation
only if logical paths mapped bijectively back to original byte-exact Git paths,
and that this mapping was unspecified. The binding index (§10.3) is that
mapping: `legacy.path` + `legacy.git_mode` + `reverse.restore_path` +
`reverse.restore_mode` record every original pathname **and mode** per entry,
and `legacy.git_blob_oid` pins the original object.

Rollback replays the index in reverse: for each entry, materialize
`target.aid`'s bytes to `reverse.restore_path` with `reverse.restore_mode`, then
revert the removal commit. Because every entry records the original pathname and
mode, and because bytes are byte-identical by A3–A5, the restored tree is
**byte-exact** and old verifiers operate again with no restamp and no re-hash.

Rollback is complete only when **both** verifiers pass: the resolver-aware
verifier and a verifier predating the resolver. Rollback never deletes evidence
(I1, G5) — it stops nothing and restores tracking. Migration is therefore always
reversible.

### 12.5 Barriers

No migration step, ref creation, server-policy change, preflight execution, or
product-tree removal is performed by this lane. The integration barrier for #214
is design-complete disposition under maintainer authority.

## 13. Security and trust properties

### 13.1 Tamper-evidence — and its boundary (corrected in revision 3)

**At tiers 2–3** identity binds provenance **and** `sha256` + `size` + blob oid over
stored bytes. Any byte mutation flips A3/A5; any provenance mutation flips A6/A7; any
hygiene-metadata mutation flips A9. All fail closed (§8.2). **The tier qualifier is
new in revision 4 and it matters:** the `size` half of that binding exists only
because the relocated descriptor mints `content.size` (§5.4). No receipt records a
size, so at **tier 1** there is no size binding at all, and no byte binding whatever
for the 1059 of 1743 citations carrying no receipt sha256 (§8.1).

**The boundary revision 2 failed to state.** Those conditions detect mutation
**after** publication, by comparing a later state against a sealed earlier one.
They cannot detect provenance **minted at** publication, because in that case
there is no earlier state to compare against — the seal and the assertion are
created together by the same actor. Revision 2's flat claim that "any provenance
mutation flips A6/A7" therefore read as an origin guarantee and was not one;
codex was right to name it alongside G6. **Tamper-evidence is not
origin-evidence.**

**One** binding demonstrably predates publication and is checked: the receipt's
own recorded sha256 (A11, evaluable for 684 of 1743 citations) — the receipt was
written before the publication it is compared against, and I5 forbids rewriting
it. **Corrected in revision 4:** revision 3 put A12 in that same sentence. It does
not belong there. A12's anchor commit is only required to be product-ref-reachable
*at verification time*, so it may postdate publication (§4.6 `R4-A12-SCOPE`, N12).
Both are cross-checks, not attestations. Origin-evidence requires signing
(#66, I4).

### 13.2 Trust boundary (corrected in revision 2, corrected again in revision 3)

Revision 1 claimed "consistency + coverage (the bytes are what the receipt says,
resolvable from an immutable object graph)." glm was right that this
overstated: revision 1 delivered consistency plus only *per-hash* coverage, and
never disclaimed the gap it actually had. The boundary now reads:

**RETRACTED (revision 2, §13.2):** "Byte-identical artifacts of different
provenance are **distinguishable** and are not interchangeable." They are
distinguishable only by their **declared** provenance, which the publisher writes.
codex showed at D.2 that a publisher satisfies every barrier and every acceptance
condition by minting the declaration, so the sentence asserted a property the
design does not have. Revision 2 also framed the residual as *only* "fabrication,"
which understated it: minting a descriptor over an **existing** artifact's bytes at
another row's derived address is substitution wearing a declaration, and revision 2
disclaimed the former while claiming to have removed it.

The corrected boundary — the claim actually delivered (G6′, §3):

> This RFC binds a receipt to **declared-provenance consistency** at a derived
> address: the descriptor's provenance must equal the receipt's field for field,
> the bytes must hash-match the descriptor, they must hash-match **the receipt's
> own recorded sha256 where the receipt records one** (A11), and for a migrated
> legacy row they must be **a committed object that a declared product ref reaches
> at the receipt's own recorded path, as observed at verification time** (A12,
> §4.6 — corrected in revision 4; revision 3 said "already holds," which asserted
> an ordering A12 does not verify).
>
> It does **not** provide **authenticity**, and it does **not** prove
> **production provenance**. Nothing here proves *who* wrote a descriptor, and
> nothing here proves that the run named in a descriptor produced the bytes it
> covers. Where two runs produced byte-identical bytes, Git stores one object and
> **origin cannot be established at all** — it is *declared and cross-checked,
> never proven*. An actor authorized to publish can mint a descriptor asserting any
> provenance. **Corrected in revision 4:** revision 3 continued "the §4.6 anchor
> constrains it to bytes already committed at the receipt's own path, which removes
> *publishing bytes that were never there*." That removal is **A11's**, and only for
> the 684 citations that carry a receipt sha256. A12 does not deliver it
> unconditionally: an actor whose write authority reaches a declared product ref can
> put the bytes at the row's path *after* publishing and A12 still passes (§4.6
> `R4-A12-SCOPE`, N12, H9). What is *not* removed either way is *declaring the wrong
> producer for bytes that were there*.
>
> For a `native`-kind (forward, first-time) publication there is **no** origin
> anchor at all: the bytes, the descriptor, and the receipt are all produced inside
> one flow, so `origin` is `null`, A12 is not evaluable, and the guarantee is
> declared-provenance consistency alone. This is stated plainly rather than left to
> be inferred.
>
> Closing any of this requires signing — the separate #66 signed-provenance rung
> (I4). No key material, signing, or attestation schema is introduced here.

The `native`-kind paragraph is the disclosure **neither** seat asked for and
revision 2 did not make: the anchor that helps migration does not exist going
forward, so forward publication sits at the weakest rung of the three.

### 13.3 Hash-algorithm posture (and a correction to codex's emphasis)

codex raised deliberate SHA-256 collision as an attack path. Partially rebutted
(Appendix A.4): no SHA-256 collision is publicly known, so it is not the live
risk here. The live risk is the opposite one — **Git's own object naming**.
Where `object_format` is `sha1`, `git.blob` is a SHA-1 name, and SHA-1 collisions
*are* demonstrated (SHAttered, 2017). Therefore:

- `git.blob` is **not** claimed as a strengthening of `content.hash`. The
  authoritative content binding is always the sha256; the blob oid is a
  cross-check on object-graph consistency.
- `object_format` is recorded explicitly in every descriptor so a reader always
  knows which algorithm a blob oid is under. Git's `sha1dc` collision detection
  (default since 2.13) rejects known-technique collisions but is not a proof.
- Where a repository is `--object-format=sha256`, A5 becomes a genuine second
  cryptographic binding. This is preferred but cannot be required, since SHA-256
  repositories do not interoperate with SHA-1 ones.

Regardless of algorithm, codex's operational requirement is adopted in full: a
collision or any contradictory metadata is a **dedicated fatal ambiguity**
(`E_AMBIGUOUS` / `E_BINDING_CONFLICT`), never first-match success.

### 13.4 Zero-byte evidence is permitted (codex's remedy rebutted)

codex asked whether zero-byte evidence should be permitted and suggested not
accepting "any empty blob." Measured: **110 of 331** receipt rows citing an
`stderr_path` record the empty hash, because empty stderr on a successful
dispatch is the normal outcome. Forbidding or specially casing zero-byte
evidence would invalidate a third of the corpus and would misdiagnose the
problem: the defect was never the emptiness, it was the content-only join.
Empty artifacts are ordinary artifacts, bound by ordinary provenance-anchored
`(tree, logical_path)` addressing under A1–A12, which is exactly the
"ordinary exact-object/path binding" codex asked for.

### 13.5 Namespace integrity and transmission

`refs/evidence/*` is create-only and force-update/delete protected, subject to
the §6.3 preflight actually demonstrating it per forge. Fetch is read-only and
non-forcing into a separate destination namespace (§6.2), so no remote can
overwrite local evidence refs. Publication is local object writes plus a ref
transaction; this RFC authorizes no external transmission.

### 13.6 Redaction honesty

Where truncation was applied, omitted bytes are absent by construction and
recorded truthfully (#129). Under R1–R3 the resolver **runs** #129's honesty
checks on resolved bytes rather than assuming them, and refuses to migrate
**hygiene-bearing** captures until the R3 entry point exists. The resolver never
presents a reconstructed middle as complete evidence.

## 14. Non-goals (explicit)

- **N1.** Not relocating any evidence file in this lane (design-only).
- **N2.** Not shipping a resolver, wrapper, ref tooling, server policy, forge
  preflight, or any product code.
- **N3.** Not introducing authenticity/signing (that is #66).
- **N4.** Not changing #129 capture-hygiene behavior or coupling to it at
  runtime. (R3 names a *future* additive entry point; it changes nothing now.)
- **N5.** Not rewriting, restamping, re-pointing, or back-migrating any
  historical receipt or evidence artifact (I5). This covers the §8.1 hash/size
  backfill: it lands in an append-only sidecar keyed by `(run_id, slot)`, never in
  the receipt row. A backfill that wrote into the row would violate this non-claim,
  which is why the revision-4 draft that did so is corrected rather than kept.
- **N6.** Not adding a `verify-all` fixture beyond this document; not modifying
  the existing verifier gates.
- **N7.** Not claiming strict-P3 certification or that runtime migration
  shipped.
- **N8.** Not changing seat-counting, review-round ceilings, or the author-seat
  exclusion.
- **N9.** Not claiming any crash-safety property beyond §7.4, and not claiming
  old-verifier compatibility past product-tree removal (§12.3).
- **N10 (new, rev 3).** Not claiming that the run named in a descriptor's
  `provenance` block **produced** the bytes. G6 is retracted (§3); what is
  delivered is declared-provenance consistency plus the A11/A12 cross-checks.
  Identical-byte origin is **not provable** at this rung, only declared and
  cross-checked (§4.6, §13.2).
- **N11 (new, rev 3).** Not claiming forward `(run_id, slot)` uniqueness from the
  corpus measurement. Forward uniqueness rests solely on §4.5's U1–U4 contract,
  which is **not implemented** by this lane; the non-conformant fallback generator
  (`scripts/llm-dev:1295`) is named, not fixed (H7).
- **N12 (new, rev 4).** Not claiming any **temporal** property for A12, and not
  claiming it is publisher-unforgeable. A12 is a verification-time
  history-existence check (§4.6 `R4-A12-SCOPE`). It does **not** establish that
  `origin.commit`, or the ref state making it reachable, predates publication; an
  actor whose write authority reaches the declared product-ref set can create the
  anchor commit afterwards by fast-forward. A12's residual force is **conditional**
  on publish authority being separated from product-ref write authority, and this
  design **assumes** that separation rather than verifying it (H9). Revision 3
  claimed the strong form; that claim is retracted (§0.3, Appendix D).

## 15. Bounded implementation handles

Each handle is a *future*, maintainer-gated slice — none is authorized or
shipped by this lane:

- **H1 — resolver library.** Single source of truth for producer + verifiers,
  implementing derivation (§5.3), acceptance A1–A12, and the typed taxonomy
  (§8.2). The natural sibling of `scripts/_lib/capture_hygiene.py`. **Scope clarified in
  the §0.6 pass:** H1 additionally owns (a) the tier-1 predicate's conditional conditions
  A3-legacy and **A3-sidecar**, keeping them distinguishable in its output rather than
  merged, (b) `E_CONDITION_UNEVALUATED` with the per-context disposition §8.2 states, and
  (c) the **`relocated-only` verification mode** of §12.1.1 together with the
  `evidence-relocated-only-verification/1` result artifact that §12.1 step 5's removal gate
  consumes. Those were requirements on "the migration implementation" with no named owner
  until this pass; they are H1's because H1 is where acceptance and the taxonomy live.
  **Extended in the §0.8 pass:** H1 also owns the AD11–AD13 obligations — enumerating the
  receipt corpus for `deliverable_id` **itself** rather than reading `receipt_source[]`,
  emitting a per-condition `conditions[]` record with a `result` and a recomputable `proof`
  for each of A1–A12, and recomputing `accepted` and `errors[]` from those results. Those are
  the three places where the gate must **compute** rather than **believe**, so they belong to
  the handle that owns acceptance.
- **H2 — receipt *resolution* sidecar (REDEFINED).** Revision 1 proposed a
  "receipt-rebinding command … so a receipt's path can be re-pointed to a
  relocated object *iff* `sha256`/`size` match." Both seats hit this: codex
  noted it contradicts N5/I5 by rewriting the very receipt the RFC calls
  immutable; glm noted its bound is the exact insufficient bound, making it a
  documented substitution primitive. **Both are right, and the capability is
  withdrawn as specified.** H2 becomes a **non-mutating** tool that (a)
  derives the expected `logical_path` and `aid` for existing rows, (b) reports
  resolvability, (c) emits or audits a §10.3 binding index, and (d) emits or audits
  the §8.1 **hash-backfill sidecar** (`evidence-hash-backfill/1`) — added in
  revision 4's second correction pass, because the backfill needed a non-mutating
  home and this handle is already defined as exactly that. It **never
  writes into a receipt.** Rebinding-by-content does not exist in this design.
  glm's proposed tightening — additionally require `(commit, tree, path)` to
  match — is rebutted in Appendix A.2: it is self-defeating for a rebinder.
- **H3 — publication tooling** implementing §7.2 (S1 / S2 / S2d / S3 / S4), the
  `update-ref --stdin` transaction, and atomic push.
- **H4 — verifier integration.** `verify-lifecycle.sh` /
  `verify-family-dispatch.sh` gain a resolver read path behind a default-off
  flag, preserving legacy dual-read (§10) until a lifecycle is migrated.
  Requires the R3 hygiene entry point before **hygiene-bearing** captures may
  migrate.
- **H5 — GC/orphan tooling** implementing §9.2's declared corpus, quiesce, and
  reporting-first audited collection, and distinguishing orphans from
  pre-publication residue (§9.3).
- **H6 — forge capability preflight** implementing probes P1–P8 (§6.3) and
  emitting a dated capability artifact that migration consumes as a gate.
- **H7 — occurrence allocator and collision refusal (new, rev 3).** Implements
  §4.5: a `run_id` generator carrying ≥128 bits of CSPRNG entropy on **every**
  path — which requires changing the non-conformant fallback generator at
  `scripts/llm-dev:1295`, where neither `run_id` nor `capture_id` carries a nonce
  today; U2 domain enumeration with `E_DOMAIN_INCOMPLETE` on partial visibility;
  U3 pre-receipt collision refusal (`E_RUN_ID_REUSE`); and the U4 bound on
  `repair-redispatch --old-run-id/--new-run-id` so an in-place rename is refused
  once the occurrence is published. **Until H7 ships, fallback-generated rows are
  migration-ineligible** (§12.2).
- **H8 — origin-anchor verifier (new, rev 3).** Implements §4.6 and A12: the
  history-resident anchor search over the declared product-ref set, the
  receipt-determined `legacy_path` comparison, and A11's receipt-side hash check,
  with the `E_ORIGIN_*` / `E_RECEIPT_HASH_MISMATCH` taxonomy. Must handle the
  measured boundary cases — 42 citations across 15 paths that do not hash-match at
  `HEAD`, and 2 citations absent from `HEAD` (Appendix B.6) — by searching history
  rather than by relaxing the check. **Bounded in rev 4:** H8 implements an
  existence search evaluated at verification time and MUST NOT report or imply a
  pre-publication ordering result (§4.6 `R4-A12-SCOPE`, N12).
- **H9 — publish-authority separation preflight (new, rev 4).** A12's residual
  force depends on the publishing identity being unable to write the declared
  product-ref set of §9.2. H9 is the probe that would *establish* that separation
  for a given deployment — a §6.3-style forge capability check asserting that the
  identity holding create-only authority over `refs/evidence/pub/*` has no write
  authority over any declared product ref, emitting a dated capability artifact
  that migration consumes as a gate. Until H9 ships and passes, the separation is
  an assumption (N12) and A12 must be read as the bare existence check it is.

Each handle ships only under its own review lifecycle with explicit maintainer
authorization.

## 16. Open questions

Revision 1's Q1 and Q3 are **closed** by this revision (Q1 by §6.1's
create-only-plus-index topology; Q3 by §6.3's rejection of the same-repo branch
fallback in favor of a separate evidence repository). Remaining:

- **Q2.** Whether the fetch refspec (§6.2) ships default-on for adopters or
  stays opt-in during the coexistence window. Bounded either way: it is
  non-forcing into a separate namespace, so default-on cannot damage local refs.
- **Q4.** Whether a resolver may keep a local, non-authoritative cache mapping
  `aid` → object location to avoid repeated tree walks. Must be a pure cache:
  discardable, never consulted for acceptance, never a substitute for A1–A12.
- **Q5.** Publication granularity within a deliverable: one publication per
  round versus one per deliverable-phase. Affects ref count and fetch cost only;
  retention and identity are unaffected because publication refs are create-only.
- **Q6.** Whether `_index/MANIFEST.jcs` should additionally carry a Merkle root
  over its entries, to let a verifier check manifest completeness without
  fetching every blob. Purely additive.
- **Q7 (new, rev 3).** The cost model for A12's origin-anchor search. Rooting the
  anchor at `HEAD` is cheap but strands 42 measured citations (§4.6), so the check
  is an existence search over commits reachable from the declared product-ref set.
  Open: whether that search is bounded per-path via `git log -- <path>` at
  migration time and its result then **recorded** in the §10.3 binding index (so
  later verification reads `origin.commit` directly and never re-searches), or
  whether a verifier must be able to re-derive it independently. Bounded either
  way: the recorded form is faster but makes re-derivation optional, and the
  derived form is slower but keeps every binding independently recomputable —
  the same authority trade §10.3 already makes for derivation versus witness.

## 17. Provider posture and review disposition

This lane is provider-limited: the strict-P3 quorum is unavailable and
certification is **HELD**. This RFC is **not** certified strict-P3 and makes no
such claim. Revision 2 responds to a **B.1 advisory** design board (two
non-author seats, both `Request changes`); revision 3 responds to the **D.2**
board (glm alignment `Concur`; codex peer `Request changes`, two P1s, both
conceded). Advisory review is not certification, and a split verdict is not a
pass. **D.5 is the terminal round: there is no Round 4**, so any finding still
open at D.5 closes the board with open findings and a maintainer decision rather
than with an author revision.

**D.5 outcome, and the status of revision 4 (rev 4).** D.5 returned **glm verifier
`Concur`** and **codex verifier `Request changes`** with one remaining P1 — §4.6 /
A12's missing temporal binding. **That verdict stands as filed.** The board is
closed at its three-round ceiling and **no Round 4 was run, dispatched, or
requested.** Revision 4 is a **post-board author correction** that concedes the P1
by retraction (§0.3, Appendix D). It has been reviewed by **no** external seat and
carries **no** re-approval: the terminal board record for this RFC remains
`codex: Request changes` / `glm: Concur` against `0e8146d`. Any statement that this
RFC is externally approved, or that its D.5 verdict was upgraded, would be false.
Re-review of revision 4 requires a **new** board on a freshly pinned target under
maintainer authorization; a *certifying* one additionally requires a third
route-ready non-author family. Both are recorded as re-adjudication items in
`manifests/wave-1-evidence-rfc.yaml`.

**Transmission (corrected in rev 4).** Revision 3 still said external adversarial
review "would require transmission, which is **not** authorized in this lane."
That was true when revision 1 was drafted and is **no longer accurate**:
transmission of Wave-1 review material to codex/OpenAI and glm/NeuralWatt for an
ADVISORY board with certification HELD was authorized by the maintainer on
2026-07-25, and three rounds (B.1, D.2, D.5) ran under that authorization. The
sentence is retracted. What remains unauthorized is any *further* transmission,
including a review of revision 4. The terminal state for the lane is: this RFC
authored and revised through revision 4, a three-round advisory board consumed
against its ceiling with one open P1 conceded post-board, the doc-set validation
gates run at honest exit codes, and scoped local commits. Design-complete
disposition, issue closure, merge, tag, release, and any further transmission
remain maintainer-deferred.

---

## Appendix A — B.1 finding disposition

Every finding is dispositioned. Where a reviewer is rebutted, the reasoning and
the evidence are given; where a reviewer is right, the fix is pointed to. No
finding is dismissed without argument, and none is conceded reflexively.

### A.1 — Fixed as filed

| Finding | Disposition |
| --- | --- |
| **codex P1-1** — historical SHA-only lookup can launder evidence; no verifiable immutable binding | **Fixed.** Identity is provenance-bound (§4.2); the derived-address join replaces the hash join (§10.2); append-only binding index with collision refusal (§10.3); ambiguity is fatal (A10). |
| **codex P1-2** — two phases do not guarantee the orphan property under races, later advancement, or GC | **Fixed and partly retracted.** CAS/create-only ref transaction (§7.2 S2) removes lost updates; create-only topology removes later-advancement (§6.1); atomic push removes the cross-push window (§7.2 S4); GC gains a declared corpus and quiesce (§9.2); the unachievable part of the guarantee is retracted (§7.1) with an explicit non-claim list (§7.4). |
| **codex P1-3** — migration/rollback cannot preserve old verification as written | **Fixed by scoping honestly.** §12.3 states plainly that post-removal verification requires a resolver-aware verifier and that an older verifier fails closed; "backward-compatible by construction" retracted. Rollback is made byte-exact and symmetric via recorded original pathnames **and modes** (§12.4), and is complete only when both verifiers pass. |
| **codex P2-1** — identity not canonical, not relocation-invariant, unsafe on case-insensitive macOS | **Fixed.** Occurrence identity declared unambiguously (§4.1); false invariant retracted; RFC 8785 canonicalization (§4.3); injective ASCII path encoder, whole-tree case-fold check, reserved-name and length rules, mode/type restriction (§5.3 E1–E7); blob oid + `object_format` added to acceptance (A5). |
| **codex P2-2** — retention/namespace underspecified for real Git hosting | **Fixed.** Dangerous `+refs/evidence/*:refs/evidence/*` refspec retracted for a non-forcing separate-destination refspec (§6.2); ref topology specified (§6.1); eight-probe forge preflight gates migration and **fails** rather than falling back (§6.3); same-repo branch fallback rejected (Q3). |
| **glm P1** — receipt→artifact laundering via duplicate-content join | **Fixed for the resolver-side route; PARTLY SUPERSEDED in revision 3.** Confirmed and quantified against the corpus (§2.1: 745 ambiguous hash classes; the empty-stderr class is 110 receipts deep). §7.1's "byte-equal is byte-equal … indistinguishable to the verifier" is deleted. §8 disambiguated as glm demanded: tier 3 queries the **derived** `(tree, logical_path)`, never a hash. glm confirmed this discharged at D.2. But revision 2's claim that the three barriers are **independent** is retracted (§4.4.1): they all bind the publisher-authored descriptor, so the publisher-side route remains open and G6 is withdrawn (§3, Appendix C.1). |
| **glm P2** — retention guarantee depends on unspecified ref topology | **Fixed.** §6.1 specifies create-only publication refs plus a fast-forward-only index ref, so the C1/C2 unreachability scenario is structurally impossible. glm's observation that the failure "degrades silently into the substitution tier" was the sharpest point in either review: both ends are now severed, since the substitution tier no longer exists. |
| **glm P2** — §6 crash safety overstates the pre-ref-update window | **Fixed and retracted.** Exactly right on both counts: pre-ref-update objects are neither durable nor fetchable. §7.3 tabulates every window; §9.3 introduces "pre-publication residue" as distinct from an orphan; §7.2 makes the ref step part of the idempotent unit, so a re-run that finds objects present still performs S2. |
| **glm P2** — §4 identity invariant violated by re-publication / differing path | **Fixed.** The invariant is retracted (§4.1) and replaced with a true one. glm's diagnosis that §4 conflated "storage location" with "publication context" is precisely correct and is why identity moved to a descriptor-sealed occurrence key rather than a location tuple. |
| **glm nit** — no `E_AMBIGUOUS`; no type for declared-gzip-over-non-gzip | **Fixed.** A10 makes ambiguity fatal. Format/suffix consistency is A8, and #129's own `capture-hygiene-gzip-malformed` path is reachable through A9/R3. |
| **glm nit** — "backward-compatible by construction" overstates | **Fixed**, retracted at §12.3. |

### A.2 — Fixed, but the reviewer's proposed remedy is rebutted

**glm's H2 tightening.** glm proposed H2's bound be tightened "to also require
`(commit, tree, path)` match for the re-pointed tuple, or it remains the P1
substitution primitive." The *diagnosis* is right; the *remedy* is
self-defeating. H2's stated purpose is to re-point a receipt whose recorded
location no longer holds the bytes. If `(commit, tree, path)` must already
match, then the receipt already resolves and there is nothing to re-point — the
tightened command is a no-op on every input it exists to handle, and a refusal
on every other. A content-addressed rebinder cannot be repaired by adding the
location equality whose absence is its trigger.

The defect is the capability, not its bound. H2 is therefore **withdrawn as
specified** and redefined as a non-mutating derive/report/audit tool (§15),
which also resolves codex's separate observation that H2 contradicted N5/I5.
Receipt rebinding-by-content does not exist in this design.

**codex's "specify whether zero-byte evidence is permitted; do not accept any
empty blob."** The concern is right and is closed by A1–A12, but a restriction
on empty artifacts would be wrong: **110 of 331** rows citing `stderr_path`
record the empty hash, because empty stderr on success is normal. Empty
artifacts stay permitted and are bound by ordinary provenance-anchored
addressing (§13.4).

**codex's "corpus-wide hash search" remedy framing.** codex asked for an index
binding legacy identity to one evidence object, implying storage is required
because the legacy receipt lacks the needed fields. Adopted as an *audit
witness* (§10.3) but **not** as the authority, because the fields are already
present: `run_id` is unique 353/353 and `(run_id, slot)` unique 1743/1743
(§2.1). Derivation is authoritative and the index witnesses it. This matters
because a stored-index-as-authority design would make correctness depend on the
index's integrity, whereas derivation lets any party recompute the binding from
the receipt alone — a strictly stronger position, and one that needs no
restamping (I5).

### A.3 — Premise rebutted with evidence (finding still fixed)

**glm: "Legacy receipts (per §2) carry `path + sha256` only — no evidence-tree
`(commit, tree)` and no logical evidence path. They cannot carry `(tree,
path)`."**

The conclusion drawn from this — that a provenance-bound join is impossible for
legacy receipts without restamping — is **factually incorrect**. Historical
receipt rows carry a full provenance tuple today: `run_id`, `dispatch_id`,
`capture_id`, `deliverable_id`, `phase`, `round`, `role`, `family`,
`actual_executed_family`, `provider`, `template_id`, `started_at`, `ended_at`,
`exit_code`, and more. Measured: `run_id`, `deliverable_id`, `phase`, and
`round` are present in **100% of 353 rows**; `run_id` is unique **353/353**;
`capture_id` is present on 331 rows and unique on all of them. Moreover the
legacy `.raw/` pathnames **embed the `capture_id`** — by design, per issue #61,
whose comment in `scripts/dispatch-family-review.sh` records the reason:
"Earlier versions named prompt/raw/stderr files by bare dispatch_id, so a
redispatch could overwrite bytes referenced by an older receipt."

So a legacy receipt does not *carry* an evidence-tree path, but it **determines
one**, because the logical path is a pure function of fields it already has
(§5.3). That distinction is load-bearing: it is why the fix needs no restamping
and no re-hashing (I5), and why glm's "either legacy receipts are sound but
`refs/evidence/*` is pointless for them, or laundering is live" dilemma is a
false one — the third option is derive-and-verify, which is what §10.2 does.

The *spec defect* glm identified is nonetheless entirely real and is fixed:
revision 1 §8 literally said "**The sha256 is the join key**," and §7.1 literally
said success is defined "*only* by content, never by location." Given 745
ambiguous hash classes, those two sentences were the hole. Both are deleted.
glm's demand that "§8 must disambiguate which object `(tree, path)` tier-3
queries" is met explicitly (§8.1, A1).

**glm: `refs/evidence/*` is redundant for legacy receipts because "the
historical commit already retains the bytes."**

Half right. Retention for legacy bytes is indeed provided by history — objects
reachable from `refs/heads/main` and release tags are not GC-eligible — so
`refs/evidence/*` adds nothing to *retention* for those artifacts. That is a
fair correction to revision 1's framing. But "pointless" does not follow: the
namespace is required for **availability**, which is a different property.
glm's own scenario is the proof — a shallow clone (`--depth 1`) does not have
the historical commit, which is exactly why tier 2 fails there. Post-removal, a
verifier on a shallow or partial clone can obtain the bytes only by fetching an
explicit ref that advertises them (preflight P6/P8, §6.3). Availability under
shallow/partial clone, not retention, is the role of `refs/evidence/*` for
legacy receipts. §8.1's tier list and §8.2's `E_INCOMPLETE_CLOSURE` reflect
this.

**glm: the RFC "drops *every other* field `validate_capture_hygiene` needs."**

The framing is incorrect. Those fields (`truncated`, `original_sha256`,
`marker`, `omitted_bytes`, `head_bytes`, `tail_bytes`,
`final_uncompressed_bytes`, `retained_bytes`, `extension`, `committed_bytes`,
`compression`) live in the **receipt's hygiene sub-block**. Verified against the
signature and body: `validate_capture_hygiene(sub, committed_path,
content_bytes)` reads every one of them from `sub` — the receipt sub-block —
not from any path-derived or identity-derived source. Revision 1's
`evidence_id` was **additive**; it never proposed removing or replacing the
sub-block, so nothing was "dropped."

The underlying gap was real, though, and is fixed: revision 1 never *stated*
that the sub-block must be retained, and never required the resolver to invoke
`validate_capture_hygiene` at all. R1 and R2 (§11) make retention mandatory and
seal the sub-block into `aid`.

Investigating this finding also surfaced a concrete obstacle **neither seat
stated**, which is now recorded as R3 (§11): `validate_capture_hygiene` takes a
**filesystem path** and calls `Path(committed_path).is_file()`,
`.stat().st_size`, `.suffix`, and `is_gzip_file(p)`. A resolver returning bytes
from a Git object has no such path, so the function **cannot be invoked at all**
on relocated evidence as currently written. The blocker is API shape, not
missing metadata. H1/H4 must add a bytes-based entry point (or materialize to a
suffix-preserving temp path), and migrating **hygiene-bearing** captures is
unauthorized until it exists (wording corrected in revision 3; revision 2 said
"truncated," which was narrower than the dependency and than §12.2's gate).

### A.4 — Emphasis rebutted

**codex: an attacker could "deliberately exploit a SHA-256 collision."**

No SHA-256 collision is publicly known, and none is expected to be reachable by
an adopter-scale adversary; treating it as a design-relevant attack path
misallocates the concern. The materially weaker binding in revision 1 was the
**opposite** one — Git's own object naming. Under `object_format: sha1`, blob
oids are SHA-1 names, and SHA-1 collisions **are** demonstrated (SHAttered,
2017; Git mitigates known techniques with `sha1dc` collision detection by
default since 2.13, which is a mitigation, not a proof). Revision 1 implied the
Git object graph was the strong anchor; the honest ordering is that sha256 over
stored bytes is authoritative and the blob oid is a consistency cross-check
(§13.3), with `object_format` recorded so a reader always knows which algorithm
applies.

codex's *operational* requirement is adopted without reservation: a collision,
or any contradictory metadata, is a dedicated fatal ambiguity
(`E_AMBIGUOUS` / `E_BINDING_CONFLICT`) and never first-match success.

### A.5 — Confirmations recorded

Both seats independently confirmed the design-only scope of `bcf3bbe`
(`git diff --stat 4e3330cc8 bcf3bbe` = one added 385-line file, no product
code, no evidence file, no verifier fixture, no runtime migration), and both
cross-checked the #129 orthogonality claim against
`scripts/_lib/capture_hygiene.py`. codex's confirmation that #129 finalizes
bytes before receipt append, hashes stored bytes, uses fixed-container gzip, and
does not choose evidence location is accepted and is why §11 keeps #129
behavior untouched while adding R1–R3 at the verification boundary. Revision 2
preserves the same design-only posture.

## Appendix B — measured corpus statistics (reproduction)

Every quantitative claim in this RFC derives from the read-only measurements
below, taken against `review-board/` at this commit. They are recorded so any
reviewer can re-derive them; none of them is a live-probe result and none
requires network access or provider dispatch.

**B.1 — content ambiguity.** Walk `review-board/`, sha256 every regular file,
group by digest.

| Metric | Value |
| --- | --- |
| Files scanned | 3965 |
| Distinct sha256 | 2733 |
| Digests with >1 file | 745 |
| Files in a multi-member class | 1977 |
| Largest class (empty file, `e3b0c442…`) | 293 |
| Next classes | 20, 12, 10, 7, 7 |

**B.2 — receipt corpus shape.** Parse every `review-board/**/*receipts.yaml`
(top-level `receipts:` list).

| Metric | Value |
| --- | --- |
| Receipt files / rows | 41 / 353 |
| Distinct `run_id` / duplicates | 353 / **0** |
| Distinct `capture_id` / duplicates | 331 / **0** |
| Rows missing `run_id`, `deliverable_id`, `phase`, or `round` | **0** |
| Rows missing `capture_id` | 22 (all in `issue-5-lifecycle-receipts-lifecycle-receipts.yaml`, pre-#61) |
| Occurrence keys `(run_id, slot)` / duplicates | **1743 / 0** |

**B.3 — cited-path sharing (per slot).**

| Slot | Distinct paths | Paths cited by >1 run | Max runs on one path |
| --- | --- | --- | --- |
| `transcript` | 353 | 0 | 1 |
| `stderr` | 331 | 0 | 1 |
| `output_artifact` | 309 | 17 | 13 |
| `dispatch_intent` | 108 | 92 | 14 |
| `dispatch_result` | 108 | 92 | 14 |

**B.4 — recorded-hash sharing across runs.**

| Field | Distinct hashes | Hashes on >1 run | Max runs on one hash |
| --- | --- | --- | --- |
| `stderr_sha256` | 194 | 7 | **110** |
| `output_artifact_sha256` | 351 | 2 | 2 |
| `prompt_sha256` | 346 | 4 | 4 |

Rows citing `stderr_path`: 331, of which **110** record the empty-file hash.
`(dispatch_id, round, output_artifact_sha256)` is unique 353/353, evidencing the
same-path-different-bytes drift discussed in §5.2.

**B.5 — derived-path feasibility (§5.3 E1–E7).** Applying the encoder to all
1743 occurrence keys:

| Metric | Value |
| --- | --- |
| Derived paths | 1743 |
| Non-ASCII paths | **0** (E2 holds by construction) |
| Case-fold collisions | **0** (E3 satisfied) |
| `E_EXT_UNSUPPORTED` (E7 grammar misses) | **0** |
| Max encoded total length | 207 bytes (cap 512) |
| Max encoded segment length | 136 bytes (cap 160) — a `run_id` |
| Suffix chains observed | `.yaml` 706, `.txt` 589, `.md` 356, `.redacted.txt` 92 |

So the grammar and its caps are satisfiable by the entire historical corpus with
headroom, and **no historical row is excluded by E1–E7**. The longest derived
path in the corpus is:

```
eh-2-route-attestation-pins-reratification/B.1/r1/
  eh-2-route-attestation-pins-reratification-B.1-codex-adversarial.r1
  .c20260703T190539Z.95328.7040c01b67f0272062660b1c5a347e28-adversarial/
  dispatch_intent.yaml
```

(shown wrapped for legibility; it is a single 207-byte path with four separators).

**B.6 — receipt-side byte pinning and origin-anchor availability (new, rev 3).**
For every receipt row and every cited slot: is the cited path present in `HEAD`'s
tree, does the receipt record a sha256 for that slot, and does the `HEAD` blob's
sha256 equal the recorded value? Read-only: `git ls-tree -r HEAD` plus
`git cat-file blob`, no mutation, no network.

| Slot | Cited | Absent at `HEAD` | Receipt records a sha256 | Hash mismatch at `HEAD` |
| --- | --- | --- | --- | --- |
| `output_artifact` | 353 | 0 | 353 | **42** |
| `transcript` | 353 | 1 | **0** | 0 |
| `stderr` | 331 | 1 | 330 (of those present) | 0 |
| `dispatch_intent` | 353 | 0 | **0** | 0 |
| `dispatch_result` | 353 | 0 | **0** | 0 |
| **Total** | **1743** | **2** | **683** checked | **42** |

Two counts differ by one and are used for different purposes: **684** citations
carry a receipt sha256 *field* (353 `output_artifact` + 331 `stderr`) — that is
A11's evaluability domain (§8.1) — while **683** could actually be *checked against
`HEAD`*, because one `stderr` citation is absent from `HEAD` and so has no `HEAD`
blob to compare.

Derived facts, each load-bearing somewhere above:

- **1059 of 1743 citations (60.8%) carry no receipt-recorded sha256 at all** —
  every `transcript`, `dispatch_intent`, and `dispatch_result` citation. The
  receipt schema has **no** sha256 field for the two dispatch slots, and
  `transcript_or_log_sha256` — which `verify-lifecycle.sh:2110` *does* accept — is
  carried by **0 of 353** rows. So A11 is vacuous for those citations and A12 is
  their only pre-existing byte binding (§2, §4.6, §8.1).
- **42 citations across 15 distinct paths, affecting 42 rows, do not hash-match
  at `HEAD`.** All are `output_artifact`. This is the §5.2 round-overwrite drift,
  quantified here for the first time: one working-tree path was rewritten across
  rounds, so `HEAD` holds only the last round's bytes. It is why §4.6's anchor is
  an existence search over history and not a `HEAD` lookup.
- **2 citations are absent from `HEAD`** — the `.raw.txt` transcript and
  `.stderr.txt` of one run
  (`issue-201-falsifier-capability-B.1-gpt-peer.r2.c20260710T050447Z.58107.…`).
  Under §12.2 they need a history-resident anchor commit or their deliverable is
  not migration-eligible.
- **0 of 353 rows carry a #129 hygiene sub-block** of any kind, which is why the
  §11 R3 wording fix is forward-looking rather than currently blocking.

**B.7 — `run_id` generator conformance to §4.5 U1 (new, rev 3).** Read from source,
not inferred:

| Path | Construction | ≥128-bit nonce? |
| --- | --- | --- |
| Normal capture — `dispatch-family-review.sh:1466` → `:6079` | `capture_id = "{dispatch_id}.r{round}.c{stamp}.{pid}.{secrets.token_hex(16)}"`; `run_id = "${capture_id}-${lens}"` | **Yes** (`secrets.token_hex(16)`) |
| Fallback — `scripts/llm-dev:1295` | `run_id = "{deliverable_id}-{phase}-{family}-{role}-fallback-r{round}"`; `capture_id = "{dispatch_id}.generated-r{round}"` | **No — neither field carries any nonce** |

The fallback row is the concrete forward-collision route: a retry on the same
tuple regenerates the identical `run_id` **and** the identical `capture_id`, so
`capture_id` provides no disambiguation either. H7 fixes it; until then §12.2
excludes fallback-generated rows.

Measured incidence in the current corpus: **0 of 353** rows carry a `run_id`
matching `…-fallback-r<N>`, and **0** carry a `.generated-r<N>` `capture_id`. The
§12.2 exclusion therefore strands **no** existing row — it is a forward guard, and
is described as one rather than as coverage already achieved.

---

## Appendix C — D.2 finding disposition

### C.1 — codex (peer, `Request changes`): both P1s conceded

| Finding | Disposition |
| --- | --- |
| **P1 — §§3, 4.4, 8.1, 13.1–13.2.** A publisher can copy A's byte-identical blob to B's derived address and mint B's descriptor/`aid`; all three barriers and A1–A10 pass | **Conceded; G6 RETRACTED.** codex's remedy option 2 is taken as the primary disposition: G6 is withdrawn (§3) and replaced by G6′, declared-provenance consistency, with the explicit statement that legacy identical-byte origin **cannot be proven, only declared and cross-checked**. §4.4.1 reproduces the walkthrough condition by condition and retracts "three independent barriers." §13.1 scopes tamper-evidence away from origin-evidence; §13.2 retracts "distinguishable and not interchangeable." Additionally — **not** as a way to keep G6 — revision 3 adds the two cross-checks revision 2 lacked: A11 (receipt-side hash) and A12 + §4.6 (origin anchor over a commit reachable from a declared product ref, with `legacy_path` receipt-determined so a publisher cannot aim it). §4.6 states in terms why the anchor **cannot** separate byte-identical origins and therefore does not restore G6. **Corrected in revision 4:** revision 3's wording here called A12 a "pre-publication origin anchor rooted in committed history"; that ordering claim is withdrawn (§0.3, §4.6 `R4-A12-SCOPE`, Appendix D). |
| **P1 — §§2.1, 4.1–4.2, 5.3, 10.2.** Snapshot uniqueness treated as a forward invariant with no generation/collision/retry contract | **Conceded; contract specified.** New **§4.5**: U1 requires ≥128-bit CSPRNG entropy in every `run_id` and names the two generators — normal path conformant (`dispatch-family-review.sh:1466`/`:6079`), fallback path **not** (`scripts/llm-dev:1295`, no nonce in `run_id` **or** `capture_id`); U2 declares the uniqueness domain and makes incomplete enumeration a typed abort (`E_DOMAIN_INCOMPLETE`) so GC state and ref-discovery gaps never pick a winner; U3 requires collision refusal (`E_RUN_ID_REUSE`) before receipt creation and again at S2; U4 decides the semantics — **re-execution = new occurrence with a fresh `run_id`**, **re-publication = same occurrence, byte-identical descriptor required**, and `repair-redispatch` renames refused once published; U5 concedes "A10 failing closed is not uniqueness" verbatim and tabulates both reuse shapes. §2.1 and §10.2 now scope the measurement to bounded historical migration eligibility. N11 records that U1–U4 are **not implemented** by this lane. |
| **§6 — R3's §11 wording is narrower than the dependency** | **Fixed as filed.** "truncated capture" → "hygiene-bearing capture" at §11 R3, §13.6, §15 H4, and A.3. glm filed the same defect as P2-2; one fix closes both. |
| **§3 — §7.2's non-atomic-plus-hook procedure is never selected under §6.3** | **Fixed by explicit labelling**, taking codex's second option. The block is marked **INFORMATIVE (non-normative)** and states that all three of its branches are outside authorized migration under §6.3. Retained rather than deleted because §7.3 row 9 and §7.4 item 2 disclose the residual it explains; deleting it would leave those disclosures without a referent. |
| §1 receipt→artifact laundering closed at the resolver; §3 crash-safety retraction "honest and materially complete"; §4 ref topology / CAS / fetch / preflight sound; §5 rebuttals of B.1 framings accepted; §7 residual scope discipline intact | **Accepted, no change.** Recorded so the D.5 board can see what is settled and need not be re-adjudicated. |

**Rebuttals: none.** Both P1s are correct, and one of them falsifies revision 2's
headline goal. codex was right about the resolver-side hole at B.1 and is right
about the publisher-side hole now; asserting infeasibility here would have required
showing a condition the publisher fails, and there is none. §4.4.1 walks **all
twelve** conditions — the ten of revision 2 and the two revision 3 adds — and the
publisher passes every one. A11 and A12 are recorded as narrowing the adjacent
cases, explicitly **not** as closing this one.

### C.2 — glm (alignment, `Concur`)

glm concurred and **retracted three of its own B.1 framings** (legacy-receipt
field coverage; the "#129 fields dropped" framing; the H2 tightening being
self-defeating). Those retractions are accepted and **not re-litigated** here.
Its two open minors are both closed:

| Finding | Disposition |
| --- | --- |
| **P2-1 — forward `(run_id, slot)` uniqueness is documented as measurement, not invariant**; §2.1 should defer explicitly rather than read as a guarantee | **Fixed, and subsumed by codex's P1.** §2.1 now scopes the measurement to bounded historical migration eligibility, and §4.5 supplies the normative contract glm noted was missing. glm independently identified the same non-conformant fallback generator (`scripts/llm-dev:1295`), which is now cited in U1, B.7, H7, and §12.2. One qualification of glm's reasoning, offered as correction rather than dispute: glm read the identical-bytes reuse case as "a harmless re-publish," which holds only when the two runs are the *same* occurrence — for genuinely distinct executions it is a **silent merge** with no typed failure, which is why U3 refuses it at receipt-creation time rather than relying on collapse (U5 table, row 2). |
| **P2-2 — §11 R3's restriction wording is narrower than §12.2's gate** | **Fixed as filed**, same edit as codex §6. §12.2 is now the matching bound rather than the stricter one. |

### C.3 — Self-found in revision 3 (neither seat raised)

| Finding | Disposition |
| --- | --- |
| **A1–A10 were self-certifying on bytes.** A3 compares bytes to `content.hash`, a field *inside the publisher-authored descriptor*. Nothing compared them to the sha256 **the receipt itself recorded**, so a descriptor could declare a hash differing from the receipt's and every condition would pass | **Fixed:** A11, `E_RECEIPT_HASH_MISMATCH` (§8.1). This is what confines §4.4.1's attack to genuinely byte-identical cases rather than merely declared-identical ones. |
| **Receipt-side byte pinning is partial, and §2 misstated it.** Revision 2 wrote "`transcript_or_log_path` + its sha." Measured: **1059 of 1743** citations carry no receipt sha256 at all; the two dispatch slots have no such field in the schema; `transcript_or_log_sha256` is accepted by `verify-lifecycle.sh` but present on **0 of 353** rows | **Fixed:** §2 corrected, Appendix B.6 added. This is why A12 is load-bearing for 61% of citations rather than a redundancy on top of A11. |
| **The §5.2 overwrite drift was acknowledged but never quantified**, and it determines whether an origin anchor can be rooted at `HEAD` | **Measured:** 42 citations across 15 paths do not hash-match at `HEAD`, plus 2 citations absent from `HEAD` (B.6). §4.6 therefore specifies an existence search over commits reachable from the declared product-ref set, and §12.2 makes an unanchorable citation an eligibility failure rather than a relaxation. |
| **Forward (`native`-kind) publication has no anchor at all** — bytes, descriptor, and receipt are produced in one flow | **Disclosed:** §13.2's third paragraph. The anchor that helps migration does not exist going forward, so forward publication sits at the weakest of the three rungs. Neither seat asked for this; stating it is the point of the G6 retraction. |

---

## Appendix D — D.5 finding disposition (post-board, revision 4)

D.5 was the **terminal** round of a hard three-round ceiling. **glm (verifier)
returned `Concur`; codex (verifier) returned `Request changes`** with one open P1.
Both verdicts are final as filed. Everything below is a **post-board author
correction** made under maintainer authority after the board closed — **not** a
Round 4, **not** externally reviewed, and **not** a re-approval.

### D.1 — the open P1, and why it is conceded

| Finding | Disposition |
| --- | --- |
| **codex P1 — §4.6 / A12 / §12.2: the claimed pre-publication origin anchor has no temporal or snapshot binding.** A12 proves only that `origin.commit` is reachable from a member of the product-ref set *when verification occurs*. It does not require that commit, or the ref state making it reachable, to predate evidence publication. A publisher (or collaborator) able to advance `main` or create a matching `refs/tags/v*` ref can publish substituted bytes first and then make a commit containing those bytes at the receipt-recorded path reachable — no receipt rewrite, no history rewrite, no force-push. A12 then passes. This contradicts §4.6's "already existed in committed history before publication," its "history rewrite plus force-push" forging cost, and its publisher-unforgeability conclusion, and the gap is especially material for the **1059** citations with no receipt sha256, for which the RFC calls A12 the only pre-existing byte binding. The design needs a normatively frozen pre-publication product-ref snapshot/cutoff (and verification against it), or it must retract the pre-publication and publisher-unforgeability claims and acknowledge that A12 is only a verification-time history-existence check. | **CONCEDED IN FULL; the retraction option is taken.** The finding is correct as stated and correct in its reasoning. Verified independently: the attack needs only a *fast-forward* commit at the receipt's own recorded path, because for the 1059 no-sha256 citations the receipt constrains the path and nothing else — and the path is by construction the one the attacker writes to. Revision 3's counter ("the rewrite would have to rewrite the receipt the anchor is compared against") is true **only** for the 684 A11-evaluable citations, which is exactly where A11 already pins the bytes and A12 adds no substitution resistance. So the withdrawn claim was weakest precisely where A12 was load-bearing. §4.6 now retracts the title, the ordering claim, the forging-cost claim, and the unforgeability claim, and restates A12 as `R4-A12-SCOPE`: a **verification-time history-existence check**. N12 records the non-claim; H9 records the preflight that would establish the authority separation A12's residual force depends on; §8.1, §12.2, §13.1, §13.2, §3, §4.4.1, §1 and §0.2 are corrected to match. |

### D.2 — why retraction rather than a frozen cutoff

The finding offers two dispositions. The cutoff was evaluated first and rejected,
because no candidate witness of "before" survives an actor who both publishes and
can write a declared product ref:

| Candidate cutoff mechanism | Why it fails at this rung |
| --- | --- |
| Product-ref tips snapshotted into the publication descriptor or `_index/MANIFEST.jcs` | Publisher-authored. Advance the ref first, record the advanced tip. The check moves; the gap does not. |
| A separate fast-forward-only "cutoff" ref | Fast-forward is the exact motion the attack uses, and the cutoff ref is updated by the same authority that publishes. |
| Git reflogs | Local-only, never fetched, not tamper-evident. Not a verifier-visible fact at all. |
| Committer / author dates on `origin.commit` | Attacker-chosen strings. |

An unforgeable pre-publication ordering therefore requires a signed, independently
timestamped attestation over ref state, which is the **#66** rung — fenced out of
this RFC by §1, N3 and I4. A design-only RFC *can* specify a cutoff; it cannot
specify one that is sound, and specifying an unsound one would repeat the exact
error this finding names. The retraction is the disposition the consistency rung
can actually support, and it is the same disposition the D.5 verifier accepted for
P1a in the same review ("P1a's honest retraction is an acceptable disposition").

### D.3 — what did NOT change, and what the seats concurred on

- **A11 is untouched.** The finding does not reach it: the receipt predates the
  publication it is compared against and I5 forbids rewriting it.
- **A12 is not removed.** It keeps conditional force against an actor confined to
  the evidence namespace, and it still catches honest migration bugs — including
  the 110-row empty-hash class §4.4.1 names. What is removed is the claim that it
  holds against a *product-ref-writing* publisher.
- **The G6 retraction stands** and was accepted by both seats at D.5. glm
  additionally recorded that its own D.2 `Concur` had discharged P1a prematurely.
- **§8.1's "Neither A11 nor A12 restores G6" was always true** and is retained. It
  was not, however, a disclosure of *this* gap: pre-publication existence and
  publisher-unforgeability were a **separate** claim about A12, asserted in §4.6
  and repeated in §13.1–§13.2, and honest disclosure about G6 did not cover it.
  That is why glm's D.5 reasoning — honest as far as it went — did not reach the
  finding codex filed.
- **Design-only discipline holds.** Revision 4 changes one document. No evidence
  file is moved, no product code, resolver, ref tooling, or verifier changes, and
  no `verify-all` fixture is added.

### D.4 — mechanical falsification of the correction

The correction is checkable rather than asserted. A single prose-tolerant predicate
over the RFC text (whitespace-normalized, exact-substring), with three negative
signatures quoted verbatim from the text codex filed against and one positive
signature for the replacement claim:

1. **N1** — revision 3's §4.6 heading, in its full "Pre-publication origin
   anchor" form including the parenthesised revision marker, must be **absent**;
2. **N2** — revision 3's operative bolded assertion that the bound object already
   existed in committed history before publication must be **absent**;
3. **N3** — revision 3's operative assertion concluding that the anchor is
   publisher-unforgeable, in its full clause including the "against an actor who
   can rewrite protected history" continuation, must be **absent**;
4. **P1** — revision 4's bolded replacement claim naming A12 a verification-time
   history-existence check must be **present**.

The three negative signatures are deliberately the longer *operative* forms, so
that §4.6's RETRACTED block — which does quote the withdrawn wording, as honesty
requires — does not itself trip them. The exact signature strings are recorded once,
in the evidence file below, rather than reproduced here where they would falsify
the predicate they define. The predicate **exits 0 at revision 4** and **exits 1
against revision 3 (`0e8146d`) on all four signatures**. The runs, commands and
exit codes are recorded in
`review-board/wave-1-evidence-rfc/post-board-evidence/a12-scope-retraction-falsification.txt`,
and the disposition narrative is
`review-board/wave-1-evidence-rfc/A12-post-board-disposition.md`.
