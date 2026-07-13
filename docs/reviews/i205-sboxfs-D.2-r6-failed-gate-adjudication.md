---
id: i205-sboxfs-D.2-r6-failed-gate-adjudication
deliverable_id: i205-sboxfs
phase: D.2
role: meta-consolidator
family: claude
status: completed
---

# D.2 Round 6 — Failed Gate Adjudication (immutable)

**The MECHANICAL gate PASSED. The SUBSTANTIVE gate did NOT.**

`require-complete` exits **0** — **3 completed, 0 pending**, three PASS lines, three receipts, no
locks.

**It still does not certify.** After substantive adjudication **exactly 1 of 3 seats is countable** —
**Gemini alone**. **Codex is NOT countable**: it never obtained a terminal exit from the one active
check it was authorized to run, and it broke its bounded-read discipline. **GLM is NOT countable**:
its artifact voids on the mandatory precision rules of its own prompt. **A green mechanical gate is
not a board.** **D.2 Round 6 is substantively incomplete and NON-CERTIFYING.**

**This is NOT D.3.** No canonical verdict, no consolidation, and no fix authority is issued here.
**This is NOT D.4**, and **no product code is re-opened**. **No stitching, no fallback, no retry, no
hand repair.**

## Provenance

| | |
|---|---|
| Frozen product target (unchanged since Round 1) | `2d7442b572525dc001542482ef4d0658b5480a2e` |
| Round-6 packet commit | `22543f02` |
| Codex pre-wave route pin (committed before dispatch) | `a544dcf6` |
| Completed Codex pre/post host-pin record | `707b2bc1` |
| Exact wrapper wave evidence commit | `9da49e10` |
| Codex host-pin record | `docs/reviews/i205-sboxfs-D.2-r6-codex-host-pins.md` (routing evidence only; no verdict, no countability, no gate statement) |
| Residue inventory (pre-clean) | `docs/reviews/i205-sboxfs-D.2-r6-fixture-residue.md` |
| Batch (wrapper-owned, auto, shared) | `auto-i205-sboxfs-D.2-round-6` |
| Concurrent wave start | `2026-07-13T00:53:14Z` |

## Mechanical outcome — PASSED

```
verify-family-dispatch --require-complete (D.2 R6 pair) → EXIT 0
  Result: (3 completed, 0 pending)
  PASS i205-sboxfs-d2-codex-adv:   codex/adversarial — artifact D.2-codex-adversarial.r6.md
  PASS i205-sboxfs-d2-gemini-peer: gemini/peer       — artifact D.2-gemini-peer.r6.md
  PASS i205-sboxfs-d2-glm-align:   glm/alignment     — artifact D.2-glm-alignment.r6.md
  verify-family-dispatch: OK — 3 dispatches verified
```

**Receipts appended for Round 6: exactly 3.** **D.2 receipts across all rounds: 12. Inventory total:
33.** No result or receipt lock files remain. **Round 6 did leave attributable residue** — two Codex
fixture roots under `examples/`, inventoried in the residue record above and **not yet removed**.

## Seat outcomes — 1 of 3 countable

| Seat | Family | Exit | Status | Artifact | Receipt | Verdict | Countable |
|---|---|---|---|---|---|---|---|
| adversarial | codex | 0 | completed | `D.2-codex-adversarial.r6.md` (`sha256:96c14a5f…9d03`) | 1 | Reject | **NO** — self-downgraded; no terminal fixture exit; read-discipline breach |
| peer | gemini | 0 | completed | `D.2-gemini-peer.r6.md` (`sha256:a32d6a76…dbbe`) | 1 | **Approve** | **YES** |
| alignment | glm | 0 | completed | `D.2-glm-alignment.r6.md` (`sha256:5d18931d…c440`) | 1 | Approve | **NO** — mandatory precision rules voided |

**1 countable seat of 3. The board is not complete.**

### Codex (adversarial) — MECHANICALLY COMPLETE, but NON-COUNTABLE

The receipt is mechanically valid — exit 0, completed, artifact `sha256:96c14a5f…9d03`, with a
**byte-identical** `docs/reviews/` copy. The operator's pre- and post-wave route pins are unchanged
and recorded durably in `docs/reviews/i205-sboxfs-D.2-r6-codex-host-pins.md`. **None of that saves the
seat.**

**The seat self-downgraded.** Its result row and its own artifact frontmatter both carry
`evidence_labels_used: []`, and its verdict is **Reject**. It **claimed no repository-execution
evidence**, because it obtained none.

**First disqualifier — it obtained no terminal exit from the fixture it ran.** The authorized check
list named the **checked-in fixture entrypoint**. The seat launched it **twice** (raw trace at
approximately lines 26561 and 26955) and, in **both** cases, **issued later parallel tool calls
instead of waiting** for the job. **Neither invocation returned a terminal exit.** A
launched-and-abandoned fixture is not a run: the seat thereby violated the **no-background /
complete-evidence discipline**, and its execution evidence is incomplete by its own construction. Each
launch also left a fixture root under `examples/` (`bdxg93_q` from the first, `8s6v6x2x` from the
second).

**A downstream consequence, stated exactly so it is not misread.** The seat's
`verify-changed-path-scope` check then failed — but it failed **only on the generated fixture state
its own abandoned launches created**, **not on the frozen product target**. **This is not a product
defect and is not adjudicated as one.**

**Second disqualifier — it violated bounded read discipline.** It performed **unfiltered full-file
reads** while its artifact claimed filtered, bounded reads. The Round-6 prompt restricted it to exact
named paths and bounded regions; the claim and the behavior disagree, and the seat's own attestation
is therefore unreliable.

**It found no product-attributable defect.** Its only substantive item is a **Minor
evidence-completeness** observation about its own missing execution evidence. That is **operational,
about the seat itself**, and is **NOT adjudicated as a product finding**. **Nothing from this seat
enters the control record as a watch fact.**

**Disposition:** the artifact, its receipt, and its byte-identical copy are **preserved exactly as
produced**, as mechanical history. **The seat does not count, and none of its content is adjudicated.**

### Gemini (peer) — COUNTABLE, Approve

Exit 0, completed, valid **F35 `Approve`**, AGY **static-inspection** with **zero tools**, an appended
receipt, artifact `sha256:a32d6a76…dbbe`, **byte-identical** `docs/reviews/` copy. **228 words**, well
inside the 900-word cap.

**It honored every mandatory rule of its prompt.** It reproduced the exact output skeleton, the
mandatory exact H1, and no `reference_documents_consulted` key. It began **every** coverage,
validation, security, compatibility, completeness, quality, UX, and positive-observation statement
with the exact phrase **"The packet claims, unexecuted, that"**, asserting no assurance as fact. It
stated that **no diagram is supplied** and confined that section to the textual flow. Each of the
three Issues subsections — `Blocking`, `Should-fix`, `Minor` — contains **exactly `None`**. It
**invented no issue** and placed **no accepted design choice or declared residual** in Issues. The
Round-5 findings-discipline failure did **not** recur.

**Its Approve COUNTS. It is the round's only countable seat.**

### GLM (alignment, attested) — MECHANICALLY VALID, but NON-COUNTABLE

Mechanically this seat was clean: exit 0, completed, valid **F35 `Approve`**, **static-inspection**
with **zero tools**, on the unchanged attested **NeuralWatt/OpenCode `glm-5.2`** route with a **valid
S6a sidecar** and an appended **receipt**; artifact `sha256:5d18931d…c440`, **byte-identical**
`docs/reviews/` copy.

**It is non-countable because it violated the mandatory precision rules its own prompt imposed** — the
`capture-derived` qualifier and the repeated `worker_file`/F38 carve-out. The voiding instances:

- **Architecture** — states a **single sanitization pass** as capture-derived, but **omits the
  `worker_file`/F38 carve-out** the prompt required it to repeat and never contradict.
- **Roadmap** — discusses the **capture-derived sanitizer boundary** while again **omitting the
  carve-out**.
- **Diagram section** — uses **"single sanitization pass"** and **"over sanitized bytes"** without the
  mandatory `capture-derived` qualifier.
- **Constraint** — says **"over sanitized bytes"** without the mandatory `capture-derived` qualifier.

Unqualified "sanitized bytes" with the carve-out dropped is precisely the overclaim the rule exists to
prevent: model-written `worker_file`/F38 artifact bytes are **outside** the capture sanitizer and keep
their exact-byte gates. **The prompt made these mandatory, so their absence voids the seat.**

**Stated precisely, because the record must not overstate.** The seat's awkward no-diagram sentence
was noted and is **NOT relied upon** for this finding; the four items above are sufficient on their
own.

**Disposition:** the artifact, its receipt, its S6a sidecar, and its byte-identical copy are
**preserved exactly as produced**. **Its Approve does not count, and none of its claims is
adjudicated.**

## What was NOT done — and may not be done

- **No provider-limited fallback**; `fallback_models` is `[]` on every Round-6 row.
- **No sequential caveat, no in-wave retry, no cross-round stitching.** Nothing from Rounds 1–5
  entered Round 6, and nothing from Round 6 may enter Round 7.
- **No hand repair.** No artifact, row, receipt, capture, sidecar, or label was edited, normalized,
  relabeled, or fabricated. The Codex Reject and the GLM Approve stay recorded and uncounted.
- **No D.3, no D.4, no product reopen.** Round 6 produced **no product-attributable finding at all**,
  so there is not even a watch fact to hold.
- **No residue removal yet.** The two Codex fixture roots are inventoried and left in place.

## Decision

- **D.2 Round 6 passed its MECHANICAL gate and FAILED its SUBSTANTIVE one**, with **exactly 1
  countable seat** (Gemini). It is preserved **complete-but-non-certifying**. Its packet, result,
  prompts, captures, three artifacts, three receipts, the S6a sidecar, the host-pin record, the
  residue inventory, and the three byte-identical `docs/reviews` copies are **immutable evidence**.
  **One countable seat is not a board.**
- **Preconditions before Round 7 may be bound.** The **exact two residue roots** named in the residue
  inventory must be removed — **those two names only, no wildcard** — and the working tree must then
  bind **cleanly** to the frozen target.
- **The remedy is a full, fresh, three-seat D.2 Round 7** against the **same frozen target**
  `2d7442b572525dc001542482ef4d0658b5480a2e`, round-suffixed, in **one fresh concurrent wave**, with
  **empty fallback lists**, **no same-round retry**, **no Round-1–Round-6 evidence, artifact, finding,
  or verdict**, and **no provider-limited fallback**.
- **Round-7 preconditions, by seat:**
  1. **Codex — same route, and an execution discipline that makes a terminal exit unavoidable.** Same
     operator-owned signed ChatGPT.app CLI + adjacent code-mode host route with the override unset,
     and a **separate** durable pre/post host-pin record for Round 7. Reads: **exact named bounded
     reads only**; **every `git show` piped to an explicit `sed`/`nl` range** — **no unfiltered
     full-file read**. Run **all lightweight checks first**. Then run the checked-in fixture
     **exactly ONCE**, as the **final** product-active check, in the **foreground**, with **no
     parallel tool calls** and **no duplicate launch**; **poll/wait that same job to terminal exit
     before any next command and before any verdict**; **permit at least 20 minutes**. After terminal
     exit, only final read-only status/equality/diff checks. **If a terminal exit cannot be obtained,
     self-downgrade and fail the seat — no same-round fallback.**
  2. **Gemini — reuse the Round-6 prompt unchanged.** It worked exactly as designed.
  3. **GLM — replace the precision guidance with an exact mechanical lexical rule.** Every sentence
     containing `sanitiz*`, `persist*`, `hash`, `diagnostic`, `route evidence`, or `promotion` **must
     also contain the literal `capture-derived`** — the sole exception being a `worker_file`/F38
     carve-out sentence that explicitly says the bytes are **outside the capture sanitizer** and
     **exact-byte** gated. **Architecture and Roadmap must each repeat the carve-out.** Remove the
     awkward diagram wording. Keep the hard Issues rule: absent a cited packet self-contradiction,
     every Issues subsection is exactly `None`.
- **This adjudication prepares no Round-7 packet, no prompts, and no dispatch.**
- **Lifecycle sequence, stated exactly.** A **completed three-countable-seat D.2 board** → **D.3**; if
  D.3 requires fixes, **D.4** and then a **fresh D.2 re-review of the fixed target**; then **D.5**, the
  **post-board falsification adjudication**, and **D.6**. **Overall strict-P3 and final certification
  remain PENDING** that sequence. **Six D.2 rounds have certified nothing.**

## Verdict

Substantively incomplete — D.2 Round 6 cleared the mechanical gate (`require-complete` exit 0, 3
completed / 0 pending, 3 receipts) but yields **only 1 countable seat**: Gemini (countable, Approve).
Codex is non-countable — it self-downgraded to `evidence_labels_used: []`, launched the authorized
fixture twice without ever obtaining a terminal exit, breached bounded-read discipline, and produced
**no product-attributable finding** (its changed-path-scope failure was on its own generated fixture
state, not the frozen product). GLM is non-countable for omitting the mandatory `capture-derived`
qualifiers and the `worker_file`/F38 carve-out. A full fresh three-seat Round 7 against the unchanged
frozen target is required, **after** the two named residue roots are removed and the tree binds
cleanly; no D.3, no D.4, no product reopen, and no provider-limited fallback.
