---
id: i205-sboxfs-D.2-r5-failed-gate-adjudication
deliverable_id: i205-sboxfs
phase: D.2
role: meta-consolidator
family: claude
status: completed
---

# D.2 Round 5 — Failed Gate Adjudication (immutable)

**The MECHANICAL gate PASSED. The SUBSTANTIVE gate did NOT.**

`require-complete` exits **0** — **3 completed, 0 pending**, three PASS lines, three receipts, no
locks, no Round-5 capture-root residue. This is the first D.2 round to clear the wrapper's mechanical
bar.

**It still does not certify.** After substantive adjudication **exactly 2 of 3 seats are countable** —
Codex and GLM. **Gemini is NOT countable**: it broke the mandatory findings discipline of its own
prompt. **A green mechanical gate is not a board.** **D.2 Round 5 is substantively incomplete and
NON-CERTIFYING.**

**This is NOT D.3.** No canonical verdict, no consolidation, and no fix authority is issued here.
**This is NOT D.4**, and **no product code is re-opened**. **No stitching, no fallback, no retry.**

## Provenance

| | |
|---|---|
| Frozen product target (unchanged since Round 1) | `2d7442b572525dc001542482ef4d0658b5480a2e` |
| Round-5 packet commit | `e14f591e` |
| Exact wrapper wave evidence commit | `73f6cc9f` |
| Codex host-pin record | `docs/reviews/i205-sboxfs-D.2-r5-codex-host-pins.md` (routing evidence only; no verdict, no countability, no gate statement) |
| Batch (wrapper-owned, auto, shared) | `auto-i205-sboxfs-D.2-round-5` |
| Concurrent wave start | `2026-07-13T00:06:53Z` |

## Mechanical outcome — PASSED

```
verify-family-dispatch --require-complete (D.2 R5 pair) → EXIT 0
  Result: (3 completed, 0 pending)
  PASS i205-sboxfs-d2-codex-adv:   codex/adversarial — artifact D.2-codex-adversarial.r5.md
  PASS i205-sboxfs-d2-gemini-peer: gemini/peer       — artifact D.2-gemini-peer.r5.md
  PASS i205-sboxfs-d2-glm-align:   glm/alignment     — artifact D.2-glm-alignment.r5.md
  verify-family-dispatch: OK — 3 dispatches verified
```

**Receipts appended for Round 5: exactly 3**, all `strict_p3_candidate: true` under the shared batch
`auto-i205-sboxfs-D.2-round-5`. **D.2 receipts across all rounds: 9. Inventory total: 30.** No result
or receipt lock files remain. **Round 5 left no attributable capture-root residue** (the surviving
wrapper roots all predate this wave; no claim of a globally empty root set is made).

## Seat outcomes — 2 of 3 countable

| Seat | Family | Exit | Status | Artifact | Receipt | Verdict | Countable |
|---|---|---|---|---|---|---|---|
| adversarial | codex | 0 | completed | `D.2-codex-adversarial.r5.md` (`sha256:c5113fed…692a`) | 1 | **Request changes** | **YES** |
| peer | gemini | 0 | completed | `D.2-gemini-peer.r5.md` (`sha256:a9f40717…fe0b`) | 1 | Approve | **NO** — findings-discipline violation |
| alignment | glm | 0 | completed | `D.2-glm-alignment.r5.md` (`sha256:aec4c298…074e`) | 1 | **Approve** | **YES** |

**2 countable seats of 3. The board is not complete.**

### Codex (adversarial) — COUNTABLE, Request changes

Ran `00:06:53Z` → `00:21:27Z`, exit 0, `direct-run`, `evidence_cap_violations: 0`, artifact
`sha256:c5113fed…692a`, **byte-identical** `docs/reviews/` copy. The operator's process-local signed
ChatGPT.app CLI + adjacent code-mode host route, with the override unset and unchanged pre/post
hash/signature/team pins, is recorded durably in
`docs/reviews/i205-sboxfs-D.2-r5-codex-host-pins.md`. **The seat is countable because that durable
host record exists.** It used only authorized checks and reads, built **no bespoke reproduction**,
edited nothing, and did not inspect the installation.

**Disclosed process-boundary incident — assessed, seat remains countable.** The seat itself discloses
that **one auxiliary commit-scoped search was mistakenly scoped broadly**. The capture shows the
command was a commit-scoped `git ls-tree` over the target limited to **`specs`, `manifests`, and
`docs`**, piped to a text search. It returned **filenames only** — **no excluded Round-1–Round-4 D.2
names or content** — the work was **stopped and discarded**, and the producer audit was **repeated
with path-restricted reads**. **No excluded content was read or used.** The seat volunteered this and
asked that it be weighed. It is weighed here: the exclusion boundary held in substance, so **the seat
remains countable**. The Round-6 precondition below still tightens discovery preventively, including a
ban on broad `review-board/` discovery, so no such search can recur.

#### Accepted Codex findings — CONTROL WATCH FACTS ONLY

These are **accepted as watch facts in the control record**. They are **not D.3 findings**, they
**carry no fix authority**, and **no product edit is authorized now**. Invariants are stated; **exact
fixes are deliberately NOT bound** here.

**Blocking 1 — a caught signal inside the helper can cross the pre-first-write guarantee.** The
helper's signal latch is checked **once**, before the spool reads, the classification, and both
writes. A signal caught **inside that helper interval** therefore arrives **before the first
capture-derived persistence write** yet does not prevent it. **Invariant: no capture-derived
persistence may occur after a caught signal that precedes the first persistence write** — the guard
must hold across the helper's whole **read → classify → write** sequence, not at a single point
before it.

**Scoped exactly.** The accepted blocker is **the helper race and nothing else**. A signal caught in
the outer shell **after** persistence has begun is a **separate, non-blocking observation**: it falls
under the contract's already-declared post-persistence / **no-rollback** bound, and it is **not part
of this blocker**.

**Blocking 2 — the verifier's row-wide local-class flag over-suppresses.** The verifier uses **one
row-wide flag** to suppress **every** exit-0 substantive fallback success, rather than only the
**terminal** local-class attempt. The producer would stop at an earlier success, so an
**impossible** sequence — an earlier success followed by a later local class — can pass the verifier.
This **exceeds the two declared verifier additions**, and the fixture's negative control is
**string-presence only**. **Invariant: the verifier's suppression must bind only the terminal
local-class attempt, must not accept producer-impossible sequences, and must stay inside the declared
verifier additions, with a non-vacuous negative control.**

**Should-fix — accepted with these precisions (the precision matters; do not overstate them):**

1. **Only a whitespace-only declared inventory** is a concrete, schema-valid fail-open. `null`,
   `false`, and empty values are **schema-invalid** and **must not be claimed** as fail-open.
2. A **trapped signal can interrupt one Bash `wait`**; the wrapper **does not resume** it, and the
   stability reset then **gates cleanup off**.
3. Child directories are **umask-sensitive**. **Positive infinity** can make timers **unbounded**;
   **NaN errors** rather than necessarily producing an unbounded timer.
4. Cleanup **closes the verified descriptor before the pathname `rmdir`**, leaving an identity gap.
5. **Dynamic provider environment names can overwrite the mandatory XDG markers**, causing the
   producer to emit an unverifiable state — **the verifier later rejects it**, so this is **not a
   verifier fail-open**.
6. A **pipe-read `OSError` is treated as EOF**, and an **`os.write` short count is ignored**.

**Minor:** host-derived errno names; fixture coverage gaps.

**Round 6 must re-derive all of this FRESH.** None of this text may be carried into any Round-6
prompt or seat.

### GLM (alignment, attested) — COUNTABLE, Approve

Exit 0, completed, valid **F35 `Approve`**, `static-inspection` with **zero tools**, on the unchanged
attested **NeuralWatt/OpenCode `glm-5.2`** route with a **valid S6a sidecar** and an appended
**receipt**; artifact `sha256:aec4c298…074e`, **byte-identical** `docs/reviews/` copy.

**It honored every mandatory rule of its prompt**: the exact H1; the no-diagram statement with
textual-flow-only cross-reference; the **capture-derived** qualifiers throughout; the explicit
**model-written `worker_file`/F38 carve-out outside the capture sanitizer** with its exact-byte
gates; the **bounded** runtime-root claim (preventing the wrapper-owned data/state log-open condition
within the stated environment boundary, as a packet claim rather than executed proof); the stated
residuals kept as residuals; the `Hypothetical:` discipline; and **no hypothetical ranked Blocking**.
The R4 overclaim did not recur.

**Its Approve COUNTS.**

### Gemini (peer) — MECHANICALLY VALID, but NON-COUNTABLE

Mechanically this seat was clean: exit 0, completed, valid **F35 `Approve`**, AGY **static** with
**zero tools**, an appended receipt, artifact `sha256:a9f40717…fe0b`, **byte-identical**
`docs/reviews/` copy.

**It is non-countable because it violated the mandatory findings discipline its prompt imposed.**

**First violation — it reported explicit design choices and declared residuals as Issues.** The
disqualifying items are these **four**:

- **Should-fix (both of them):** best-effort cleanup and its **declared residue**; and the
  **`worker_file`/F38 carve-out outside the capture sanitizer**.
- **Minor (two of them):** **historical neither-marker compatibility**; and the **fail-closed
  inventory**.

Each of those four is a **stated design decision or a declared residual in the packet it was given**,
not a defect, and its prompt named them explicitly as barred from Issues. Prefixing them
`Hypothetical:` does not cure it: the rule was that such items **must not appear in Issues at all**.

**Stated precisely, because a blanket claim would be false:** **not every Minor is a mere restatement
of a design choice.** Its remaining two Minors — a **status-channel** concern (a denial not being
reported back if pipe EOF precedes serialization of the closed-enum class) and an **overly-broad
local-class** concern (a generic classifier masking localized errors) — are **speculative novel
risks**, not packet design choices. They are **left unadjudicated** here, and they are **not needed
for the non-countability finding**.

**Second violation — it stated unexecuted packet assurances as fact**: that the fixture and live probe
*provide coverage*, that the fail-closed inventory *ensures* security, and that the markers *maintain*
integrity. A zero-tool static seat executed nothing and can assure nothing. **This violation stands
independently.**

**Disposition:** the artifact, its receipt, and its byte-identical copy are **preserved exactly as
produced**. **Its Approve does not count, and none of its claims is adjudicated.**

## What was NOT done — and may not be done

- **No provider-limited fallback**; `fallback_models` is `[]` on every Round-5 row.
- **No sequential caveat, no in-wave retry, no cross-round stitching.** Nothing from Rounds 1–4
  entered Round 5, and nothing from Round 5 may enter Round 6.
- **No hand repair.** No artifact, row, receipt, capture, sidecar, or label was edited, normalized,
  relabeled, or fabricated. The Gemini Approve stays recorded and uncounted.
- **No D.3, no D.4, no product reopen.** The accepted Codex findings are held here as watch facts
  only.

## Decision

- **D.2 Round 5 passed its MECHANICAL gate and FAILED its SUBSTANTIVE one**, with **exactly 2
  countable seats** (Codex, GLM). It is preserved **complete-but-non-certifying**. Its packet, result,
  prompts, captures, three artifacts, three receipts, the S6a sidecar, the host-pin record, and the
  three byte-identical `docs/reviews` copies are **immutable evidence**. **Two countable seats are not
  a board.**
- **The remedy is a full, fresh, three-seat D.2 Round 6** against the **same frozen target**
  `2d7442b572525dc001542482ef4d0658b5480a2e`, round-suffixed, in **one fresh concurrent wave**, with
  **empty fallback lists**, **no same-round retry**, **no prior-round evidence**, and **no
  provider-limited fallback**.
- **Round-6 preconditions:**
  1. **Codex — keep the route and boundary; close the discovery hole.** Same operator-owned signed
     ChatGPT.app CLI + adjacent host route and the same authorized boundary, with the **durable pre/post
     host record written immediately**. **Restrict discovery and reads to the named target paths**;
     **never broad-search `specs/`, `manifests/`, `docs/`, or — preventively — `review-board/`.**
     Exclude all Round-1–Round-5 evidence, findings, and adjudications, and re-derive everything fresh.
  2. **Gemini — zero-tool static, exact skeleton and H1, and a hard Issues rule.** If there is **no
     cited packet self-contradiction**, then **every** `Blocking`, `Should-fix`, and `Minor` subsection
     must be **exactly `None`**. **Inventing hypothetical issues is prohibited.** Explicitly forbid
     placing these **accepted design choices and declared residuals** in Issues: best-effort
     cleanup/residue; the `worker_file`/F38 carve-out; historical neither-marker rows; the fail-closed
     inventory; the closed five-phrase grammar; runtime-root reuse; local/generic precedence and
     gating; and any declared residual. Every coverage, validation, security, or compatibility
     statement must be phrased **"The packet claims, unexecuted, that …"** — **no assurance stated as
     fact**.
  3. **GLM — reuse the Round-5 prompt**, and add the same Issues rule: with **no cited packet
     contradiction**, all issue subsections are **exactly `None`**, and future-maintenance observations
     about the accepted closed grammar, carve-outs, or residuals **stay out of Issues**.
- **This adjudication prepares no Round-6 packet, no prompts, and no dispatch.**
- **Lifecycle sequence, stated exactly.** A **completed three-countable-seat D.2 board** → **D.3**; if
  D.3 requires fixes, **D.4** and then a **fresh D.2 re-review of the fixed target**; then **D.5**, the
  **post-board falsification adjudication**, and **D.6**. **Overall strict-P3 and final certification
  remain PENDING** that sequence. **Five D.2 rounds have certified nothing.**

## Verdict

Substantively incomplete — D.2 Round 5 cleared the mechanical gate (`require-complete` exit 0, 3
completed / 0 pending, 3 receipts) but yields **only 2 countable seats**: Codex (countable, Request
changes; findings accepted as control watch facts, not D.3 and not fix authority) and GLM (countable,
Approve); Gemini is non-countable for reporting accepted design choices and declared residuals as
Issues and for stating unexecuted assurances as fact. A full fresh three-seat Round 6 against the
unchanged frozen target is required; no D.3, no D.4, no product reopen, and no provider-limited
fallback.
