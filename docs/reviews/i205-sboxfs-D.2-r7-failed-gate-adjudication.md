---
id: i205-sboxfs-D.2-r7-failed-gate-adjudication
deliverable_id: i205-sboxfs
phase: D.2
role: meta-consolidator
family: claude
status: completed
---

# D.2 Round 7 — Failed Gate Adjudication (immutable)

**The MECHANICAL gate FAILED. The SUBSTANTIVE gate FAILED.**

`require-complete` exits **1**. Only **two** seats were ever dispatched, and after substantive
adjudication **ZERO of 3 seats are countable. None counts.**

- **Codex** — **never dispatched**; its launch was rejected upstream of the provider.
- **Gemini** — **NON-COUNTABLE**: forbidden planner narration, cured only by a prohibited normalization.
- **GLM** — **NON-COUNTABLE**: it violated **MANDATORY PRECISION RULE 4** of its own prompt.

**D.2 Round 7 is mechanically incomplete and NON-CERTIFYING, with no countable seat at all.**

**This is NOT D.3.** No canonical verdict, no consolidation, and no fix authority is issued here.
**This is NOT D.4**, and **no product code is re-opened**. **No stitching, no fallback, no retry, no
hand repair.**

## Provenance

| | |
|---|---|
| Frozen product target (unchanged since Round 1) | `2d7442b572525dc001542482ef4d0658b5480a2e` |
| Control base | `02436f567a530bbc0fd4f4b96d416facb7b2ab8a` |
| Round-7 packet commit | `8c629068` |
| Codex pre-wave route-pin commit | `5e1a337c` |
| Completed Codex route record | `d4237de8` |
| Exact **partial** wrapper wave evidence commit | `9cb996cb` |
| Codex host-pin / route record | `docs/reviews/i205-sboxfs-D.2-r7-codex-host-pins.md` (routing provenance only; no verdict, no countability, no gate statement) |
| Batch (wrapper-owned, auto, shared) | `auto-i205-sboxfs-D.2-round-7` |
| Concurrent wave start | `2026-07-13T01:47:22Z` |

## The Codex seat was never dispatched

At the coordinated Round-7 start, the **host approval layer rejected the external Codex review as
high-risk data egress** — **before any Codex process was created** and **before the reviewer prompt was
transmitted**.

**Nothing exists for Round-7 Codex**: no capture, no prompt snapshot, no raw or stderr capture, no
result row, no receipt, no artifact, no reviewer session, no verdict, and no evidence label.

**Stated exactly.** This is **routing / control-plane provenance**. It is **not** a provider or model
failure (no provider was reached), **not** a product finding (no product code was reviewed), **not** a
fallback trigger, and **not** a review seat in any degraded, partial, or downgraded form.

**No dispatch row was fabricated for it, and none may be.** There was no dispatch; a synthesized row
would invent a capture that does not exist. **No late Round-7 Codex launch is authorized** — a seat
bolted on after the wave would be **sequential stitching** into a concurrent board.

## Mechanical outcome — FAILED (`require-complete` exit 1)

```
verify-family-dispatch --require-complete (D.2 R7 pair) → EXIT 1
  Result: (3 completed, 0 pending)          ← SEED ARTIFACT, NOT A ROUND-7 FACT
  FAIL i205-sboxfs-d2-codex-adv:
    ↳ artifact_path '…/D.2-codex-adversarial.r6.md' != expected '…/D.2-codex-adversarial.r7.md'
  PASS i205-sboxfs-d2-gemini-peer: gemini/peer   — artifact D.2-gemini-peer.r7.md
  PASS i205-sboxfs-d2-glm-align:   glm/alignment — artifact D.2-glm-alignment.r7.md
```

**Read the "3 completed, 0 pending" line correctly — it is an artifact of the seeded result file, not a
statement about Round 7.** The Round-7 result was seeded as a byte-exact copy of the Round-6 result, so
the **stale Round-6 Codex row is still the active row for that dispatch id**. The counter therefore
counts it. **The verifier then does exactly the right thing**: it detects that the row's
`artifact_path` still points at `D.2-codex-adversarial.r6.md` where `D.2-codex-adversarial.r7.md` is
expected, and **fails closed**. The gate is not fooled; only the headline counter is.

**The true Round-7 numbers:**

| | |
|---|---|
| Actual Round-7 result rows | **2** (gemini, glm) |
| Actual Round-7 receipts | **2** |
| D.2 receipts across all rounds | **14** |
| Receipt inventory total | **35** |

**Two dispatched seats is not a three-family board.**

## Seat outcomes — 0 of 3 countable

| Seat | Family | Exit | Status | Artifact | Receipt | Verdict | Countable |
|---|---|---|---|---|---|---|---|
| adversarial | codex | — | **never dispatched** | none | none | none | **NO** — approval layer rejected the launch |
| peer | gemini | 0 | completed | `D.2-gemini-peer.r7.md` (`sha256:ea7a7dcc…ac0d`) | 1 | Approve | **NO** — forbidden planner preamble; artifact is a normalization |
| alignment | glm | 0 | completed | `D.2-glm-alignment.r7.md` (`sha256:ab27b956…eedb`) | 1 | Approve | **NO** — **Mandatory Precision Rule 4 violated** |

**ZERO countable seats of 3. Not one seat counts. The board is not merely short — it is empty.**

### Codex (adversarial) — UNDISPATCHED, NON-COUNTABLE

There is no seat to adjudicate. See the section above and the route record. **Non-countable because it
never ran** — not because of anything it produced, since it produced nothing.

### Gemini (peer) — MECHANICALLY COHERENT, but NON-COUNTABLE

The **terminal artifact** is clean on its face: exit 0, completed, `static-inspection`, an appended
receipt, a valid F35 `Approve`, artifact `sha256:ea7a7dcc…ac0d`, with a **byte-identical**
`docs/reviews/` copy.

**It is non-countable because the artifact is a NORMALIZATION, and its prompt forbade normalization.**

The AGY **raw reconstruction begins with a forbidden planner sentence, before the opening
frontmatter**. The result row records this in its own metadata: **`agy_transcript_planner_response_count: 2`**
and **`artifact_source: agy_transcript_final`**. The persisted artifact is therefore **not the seat's
stdout as emitted** — it is the **terminal response extracted out of a multi-response transcript**.

The Round-7 Gemini prompt was explicit: **"Any planner step, tool call, status line, progress note,
pause/wait line, or any other text before the opening `---` voids this seat"**, and **"There is no
normalization."** Terminal-response extraction *is* the normalization the prompt prohibited. **The rule
is not satisfied by the extract being clean; it is violated by the extraction being necessary.**

**Disposition:** the artifact, its receipt, and its byte-identical copy are **preserved exactly as
produced**. **Its Approve does not count, and none of its content — no issue, no observation — is
adjudicated as a product finding.**

### GLM (alignment, attested) — MECHANICALLY AND LEXICALLY CLEAN, but NON-COUNTABLE

**Every mechanical and lexical fact about this seat is clean, and all of it is preserved:** exit 0,
completed, valid F35 **`Approve`**, `static-inspection` with **zero tools**, on the unchanged attested
**NeuralWatt/OpenCode `glm-5.2`** route with a **valid S6a sidecar** and an appended **receipt**;
artifact `sha256:ab27b956…eedb`, **byte-identical** `docs/reviews/` copy.

- **Its raw output begins at the frontmatter and equals the artifact** — no planner preamble, **no
  extraction, no normalization**. The artifact is the stdout as emitted.
- the exact skeleton, the mandatory exact H1, no `id` key, no `reference_documents_consulted` key;
- the diagram section opens with the **exact prescribed sentence**;
- **all 15 lexical-trigger sentences pass the gate** — every sentence containing a trigger term also
  carries the literal `capture-derived`;
- the **exact carve-out sentence appears 7 times, across sections 1 through 7**, including Architecture
  and Roadmap;
- all three Issues subsections read **exactly `None`**;
- **S6a passed** on the intended NeuralWatt/OpenCode `glm-5.2` route, and the route hashes **bind**.

**It is nonetheless NON-COUNTABLE, because it violated MANDATORY PRECISION RULE 4 of its own prompt.**

That rule was unambiguous: **"All non-Issues claims remain packet claims. Every coverage, validation,
security, and compatibility statement is an unexecuted packet claim, and must be written as such."**
The seat is a **zero-tool static** reviewer. It executed nothing, so it **may not present coverage,
validation, security, compatibility, or runtime behavior as established fact**; Rule 4 requires **each
such statement to be written as an unexecuted packet claim.**

**The decisive violations are direct factual assertions, not packet claims:**

- **Section 4 (Constraint verification)** — **"Sanitization covers the capture-derived surfaces
  only"**, asserted as fact about the system's behavior.
- **Section 5 (Backward compatibility)** — **"Backward compatibility holds"**, asserted as an
  established property.
- **Section 6 (Consistency check)** — direct assertions about **raw-snapshot handling, persistence, and
  sanitizer behavior**, stated as what the code does rather than as what the packet claims.

**The generic disclaimers do not cure these.** The closing note that every statement derives from the
supplied packet, and the section-7 self-description, are **global framing**. They do **not locally
rewrite** the sentences above into unexecuted packet claims, and Rule 4 demanded exactly that: that
**each such statement be written as** an unexecuted packet claim. A blanket footer is not the
per-statement discipline the rule required.

**Rule 4 was declared MANDATORY, and a mandatory-rule violation voids the seat.** The rule exists
precisely to stop a static seat from laundering unverified packet assertions into apparent findings of
fact — which is what these sentences do.

**Disposition:** the artifact, its result row, its receipt, its S6a sidecar, and its byte-identical
copy are **preserved exactly as produced**. **Its Approve does NOT count, and none of its claims is
adjudicated as a product finding.**

## Post-wave state — clean

- **No provider, result, or receipt locks remain**, and no wrapper process survives.
- **No attributable fixture residue.** Round 7 left none.
- **`git status` is clean** after the evidence commits.
- The **seven authorized product paths at HEAD and in the working tree are byte-identical** to the
  frozen target.
- Verification output: **`r7-postwave-clean-binding-ok`**.

## What was NOT done — and may not be done

- **No fabricated Codex row.** The undispatched seat stays undispatched in the evidence.
- **No provider-limited fallback**: `fallback_models` is `[]` on **all three Round-7 intent dispatch
  rows**, and `fallback_candidate_chain` is `[]` on **both actual Round-7 result rows**.
- **No late seat, no in-wave retry, no cross-round stitching.** **No Round-1 through Round-6 review
  content was supplied to a Round-7 reviewer, counted for Round 7, or stitched into the Round-7 board;
  prior rows remained only as historical ledger state in the byte-copied result seed.** Forward, the
  rule is equally precise: **no Round-7 review content may be supplied to a Round-8 reviewer, counted
  for Round 8, or stitched into the Round-8 board.**
- **No hand repair after wrapper output.** No artifact, row, receipt, capture, sidecar, or label was
  manually edited, relabeled, fabricated, or repaired. **The wrapper's Gemini terminal-response
  extraction remains preserved as a disqualifying normalization; the artifact itself was not
  hand-repaired.**
- **No D.3, no D.4, no product reopen, no canonical verdict.** Round 7 produced **no
  product-attributable finding**, and **no countable seat at all**.

## Decision

- **D.2 Round 7 FAILED its mechanical gate and FAILED its substantive one**, with **ZERO countable
  seats — none of the three counts.** It is preserved **incomplete and non-certifying**. Its packet,
  partial result, prompts, captures, two artifacts, two receipts, the S6a sidecar, the Codex route
  record, and the two byte-identical `docs/reviews` copies are **immutable evidence**. **Codex was never
  dispatched; Gemini is non-countable for a prohibited normalization; GLM is non-countable for a
  mandatory precision-rule violation. Zero countable seats is not a board.**
- **PRECONDITION 1 — the blocking one — is an APPROVAL-LAYER precondition, not a technical one.** A
  fresh Round 8 may be bound **only after explicit, informed authorization for external Codex review
  data egress is confirmed — and that confirmation must be obtained BEFORE any seat is started.**
  Launching a wave that a seat cannot legally complete is what wasted Round 7.
- **PRECONDITION 2 — Gemini evidence discipline.** The Round-8 Gemini seat must produce a **raw
  reconstruction that begins at the opening frontmatter**, with **no planner narration** and **no
  normalizing terminal-response extraction**. An artifact that exists only because a planner preamble
  was extracted away is not a seat.
- **PRECONDITION 3 — GLM packet-claim discipline.** The Round-8 GLM prompt must require that **every
  coverage, validation, security, and compatibility statement begin with the exact prefix "The packet
  claims, unexecuted, that"** — a **per-statement** requirement, not a global disclaimer — while
  **preserving its exact diagram opening sentence and its sentence-level lexical gate**, both of which
  Round 7 satisfied.
- **These are PRECONDITIONS ONLY.** They prepare **no packet, no prompt, and no dispatch**, and they
  **seed no prior-round content**.
- **Round 8, once authorized**: a full, fresh, three-seat D.2 board against the **same frozen target**
  `2d7442b572525dc001542482ef4d0658b5480a2e`, with **fresh pre-wave and post-wave host pins**, a
  **fresh intent and fresh prompts** that exclude Rounds 1–7 entirely, and the **new Round-8 result
  file created as the required byte-identical seed from the finalized Round-7 result** (the result is
  a ledger, **never** "fresh" or "empty", and it **never** excludes historical rounds), the **same
  families, roles, and evidence caps**, **empty fallback lists**, and **one concurrent batch**. **Seed no prior-round review
  content into reviewer prompts, and carry no Round-7 seat, finding, verdict, artifact, or approval
  into Round-8 countability; retain Round-7 rows only as historical ledger state in the required
  byte-copied result seed. Stitch nothing.** **The GLM Approve does not survive the round boundary.**
- **The ledger rule, stated correctly — result seeding is CORRECT, not a hazard.** The **Round-8 result
  seed must be a byte-identical copy of the finalized, committed Round-7 result**, so that the
  **finalized Round-7 ledger is preserved as the exact starting state**. In the **new Round-8 result
  file**, the dispatcher **augments each latest active copied row with supersession metadata and
  appends the Round-8 rows**; the **finalized Round-7 result file itself remains immutable**. That is
  the ledger contract, and Round 8 must follow it. The stale Codex row distorted the
  Round-7 **pre-completion counter only because Codex was never dispatched** and so never superseded
  its predecessor — and even then the **verifier still failed closed** on the round-specific artifact
  mismatch. **This ledger rule authorizes NO stitching**, and it does **not** permit seeding any prior
  evidence, finding, verdict, or artifact into a Round-8 **prompt**.
- **This adjudication prepares NO Round-8 packet, NO prompts, and NO dispatch.**
- **Lifecycle sequence, stated exactly.** A **completed three-countable-seat D.2 board** → **D.3**; if
  D.3 requires fixes, **D.4** and then a **fresh D.2 re-review of the fixed target**; then **D.5**, the
  **post-board falsification adjudication**, and **D.6**. **Overall strict-P3 and final certification
  remain PENDING** that sequence. **Seven D.2 rounds have certified nothing.**

## Verdict

Mechanically incomplete and substantively empty — D.2 Round 7 **failed** `require-complete` (exit 1;
the "3 completed" counter reflects the seeded Round-6 Codex row, which the verifier then correctly
rejects for pointing at the `.r6.md` artifact where `.r7.md` was expected). **Only 2 seats were
dispatched, and after substantive adjudication ZERO of 3 are countable — none counts.** **Codex was
never dispatched**: the host approval layer rejected the external review as high-risk data egress
before process creation and before prompt transmission, so no capture, row, receipt, artifact, session,
verdict, or label exists — routing provenance only, not a provider failure and not a product finding.
**Gemini is non-countable**: its raw reconstruction opens with a forbidden planner sentence before the
frontmatter, and its artifact is a terminal-response extraction — a normalization its prompt
prohibited. **GLM is non-countable**: mechanically and lexically clean throughout — raw equals artifact,
zero tools, exact skeleton, H1, and diagram opener, 15 of 15 lexical triggers passing, the carve-out
sentence 7 times, `None` Issues, S6a bound — but it violated **MANDATORY PRECISION RULE 4** by asserting
coverage, compatibility, and behavioral statements as fact ("Sanitization covers the capture-derived
surfaces only"; "Backward compatibility holds"; direct raw-snapshot, persistence, and sanitizer
assertions) instead of writing each as an unexecuted packet claim; its global disclaimers do not
locally cure those sentences. **No seat's claims are adjudicated as product findings.** A full fresh
three-seat Round 8 against the unchanged frozen target is required, **only after explicit informed
authorization for external Codex review data egress is confirmed up front**, and with the Gemini
raw-stream and GLM packet-claim preconditions in force; no D.3, no D.4, no product reopen, no canonical
verdict, and no provider-limited fallback.
