---
id: i205-sboxfs-D.2-r4-failed-gate-adjudication
deliverable_id: i205-sboxfs
phase: D.2
role: meta-consolidator
family: claude
status: completed
---

# D.2 Round 4 — Failed Gate Adjudication (immutable)

**D.2 Round 4 EXECUTED and FAILED its gate.** `require-complete` exits **1**. Two seats completed
mechanically and one failed, but after evidence adjudication **exactly one seat is countable**
(Codex). **The board did not reach three countable seats.**

**This is NOT D.3.** No canonical verdict, no consolidation, and no fix authority is issued here.
**This is NOT D.4**: the kickoff keeps D.4 closed until a **completed board and a D.3 consolidation**
exist, and neither does. **Phase C product code is NOT re-opened by this document** — no wrapper
evidence, product file, manifest, tracker, or kickoff byte is modified.

**Round 4 produced new, commit-scoped findings.** They are recorded below as **accepted
control-plane facts** — see *Accepted Codex findings*. **Round 3's findings do NOT carry into Round
4**: only the Round-4 facts below are live watch items.

## Provenance

| | |
|---|---|
| Frozen product target (unchanged since Round 1) | `2d7442b572525dc001542482ef4d0658b5480a2e` |
| Round-4 packet commit | `264ec021` |
| Exact wrapper wave evidence commit | `d28e6a4b` |
| Codex host-pin record | `docs/reviews/i205-sboxfs-D.2-r4-codex-host-pins.md` (routing evidence only; not a verdict, not a counted review, and no statement about this gate) |
| Batch (wrapper-owned, auto) | `auto-i205-sboxfs-D.2-round-4` |
| Concurrent wave start | `2026-07-12T23:29:54Z` |

## Mechanical outcome — FAILED

```
verify-family-dispatch --require-complete (D.2 R4 pair) → EXIT 1
  PASS i205-sboxfs-d2-codex-adv:  codex/adversarial — artifact D.2-codex-adversarial.r4.md
  PASS i205-sboxfs-d2-glm-align:  glm/alignment     — artifact D.2-glm-alignment.r4.md
  FAIL result-status: i205-sboxfs-d2-gemini-peer — result.status=failed
  verify-family-dispatch: FAILED — 1 violation(s) across 3 dispatches
```

**Exactly one violation: the Gemini result-status.** The **stored Round-4 rows are 2 completed and 1
failed** — the verifier's headline summary line counts the failed row as "pending", which is its
own presentation convention, not a third state. Nothing is pending; the Gemini seat ran and failed.

**Receipts appended for Round 4: exactly 2** (Codex, GLM), both `strict_p3_candidate: true` under
batch `auto-i205-sboxfs-D.2-round-4`. **D.2 receipts across all rounds: 6. Inventory total: 27.**
**No Gemini Round-4 receipt exists, and none may be created.** No result or receipt lock files
remain.

**Runtime residue.** **Round 4 added no attributable runtime root residue.** Three wrapper capture
roots exist under the temp parent, and all three **predate this wave** (created earlier the same day,
well before `23:29:54Z`). This adjudication makes **no claim of a globally empty root set** — only
that none of the surviving roots is attributable to Round 4.

## Seat outcomes

| Seat | Family | Exit | Wrapper status | Artifact | Receipt | Verdict | Countable |
|---|---|---|---|---|---|---|---|
| adversarial | codex | 0 | completed | `D.2-codex-adversarial.r4.md` (`sha256:e04ad0b4…3560`) | 1 | **Request changes** | **YES** |
| peer | gemini | 0 | **failed** | `D.2-gemini-peer.r4.md` (`sha256:a3da643e…3777`) | none | — | **NO** |
| alignment | glm | 0 | completed | `D.2-glm-alignment.r4.md` (`sha256:246f9fa2…dfc4`) | 1 | Approve | **NO** — internally inconsistent |

**1 countable seat of 3. The gate does not open.**

### Codex (adversarial) — COUNTABLE, Request changes

**The route held and the prompt boundary held.** The seat ran on the process-local **signed
ChatGPT.app Codex CLI with its adjacent code-mode host**, pinned pre- and post-wave and recorded in
`docs/reviews/i205-sboxfs-D.2-r4-codex-host-pins.md`. It ran `23:29:54Z` → `23:44:10Z`, exit 0,
`evidence_labels_used: ['direct-run']`, `evidence_cap_violations: 0`, `artifact_source:
raw_transcript_promoted`, artifact `sha256:e04ad0b4…3560`. Its `docs/reviews/` copy
`i205-sboxfs-D.2-codex-adversarial.r4.md` is **byte-identical**.

**It stayed inside its authority.** It bound the frozen target, used only the authorized read scope
and the named checked-in checks, built **no bespoke reproduction**, and **read no prior-D.2 content**.
The artifact is a valid Template 05 direct-run adversarial review.

**Verdict: Request changes.** Its findings are accepted below.

#### Accepted Codex findings — control-plane facts, NOT D.3 and NOT fix authority

These are **accepted as real watch facts in the control record** so that no later round can quietly
lose them. They are **not adjudicated findings of a completed board**, they **do not open D.4**, and
they **authorize no product edit now**: no product change may be made until a **completed board and
its D.3 consolidation** exist.

**Blocking — the producer persists a provably false fallback reason, and the fixture blesses it.**
When a non-empty fallback chain is declared **and** a local class is bound, the producer suppresses
the fallback attempts (correct) but still records `429_no_fallback_models` (false: models *were*
declared). The deterministic fixture explicitly blesses that combination — a declared chain of two
models together with that reason string — and the verifier does not require the declaration to be
empty when the reason claims it is. **The invariant is accepted; the exact fix is deliberately NOT
bound here.** The invariant: **`429_no_fallback_models` must imply an empty declared chain**, and
local-class suppression must be represented **truthfully** — either by an existing member of the
closed reason set that is actually true, or by an explicit, adjudicated contract decision. Choosing
between those is D.3/D.4 work, not this document's.

**Should-fix — two reachable signal windows the fixture does not cover.** A window exists in the
shell between pre-launch and supervisor publication, and a second in the Python path between `Popen`
and handler installation. Both are reachable, and the fixture exercises neither.

**Minor — the accepted-label vocabulary is host-derived, not frozen POSIX.** The label set is derived
from the host's `errno.errorcode`, so a Darwin host admits labels that are not POSIX-frozen.

### Gemini (peer) — FAILED, and non-countable on its substance too

**Mechanically failed.** `exit_code: 0` but wrapper `status: failed`, `evidence_labels_used: []`,
`artifact_source: raw_stdout`, artifact/raw `sha256:a3da643e…3777`. **No receipt was appended.**

**Why the wrapper failed it.** Its stdout **begins with valid frontmatter** — the R3 preamble defect
did not recur — but the document then **has no required H1 title** and opens its body directly with
`## 1. Completeness check`. Under the Gemini shape gate (which requires an H1) the artifact is
**terminally F35-invalid**. There is **no repair, no promotion, no copy, and no stitching**: the exact
invalid bytes stay in `review-board/` under `d28e6a4b`, and **no `docs/reviews/` copy exists or may be
created**.

**It is also non-countable on its substance**, so the shape failure is not the only bar:

- It **never uses the exact inline `Hypothetical` label** its prompt required — the token appears
  **zero times** in the artifact.
- It makes **unproved success and assurance claims** ("successfully cover…"), which a static,
  zero-tool seat cannot establish.
- It leaves its static concerns **unlabelled**, contrary to the required discipline.
- It **elevates supplied contract choices and declared residuals to blockers** without identifying any
  packet self-contradiction — i.e. it treats design decisions it was given as defects.

**Nothing in it is adjudicated.**

### GLM (alignment, attested) — MECHANICALLY COMPLETE, but SUBSTANTIVELY NON-COUNTABLE

**Everything mechanical went right.** Exit 0, `status: completed`, valid **F35 `Approve`**, **zero
tools** under the `static-inspection` cap, the **attested NeuralWatt/OpenCode GLM route** intact with
a **valid S6a sidecar** and an appended **receipt**, artifact `sha256:246f9fa2…dfc4`, and a
**byte-identical** `docs/reviews/` copy. The Round-3 narration, command-drift, provenance-falsehood,
and self-classification failure modes **all disappeared**.

**It is nonetheless non-countable, because its approval is internally inconsistent.**

The artifact asserts, **without qualification**, that *"sanitized bytes feed all persisted …
surfaces/hashes"* and that *"the sanitizer … and paired markers … prevent root leakage in persisted
artifacts."* **The packet says something narrower**: sanitation is scoped to **capture-derived**
surfaces, and **model-written `worker_file`/F38 bytes are explicitly left OUTSIDE** the capture
sanitizer. The same artifact **later acknowledges that carve-out** — *"worker-file exact-byte
integrity bindings and acceptance gates are preserved because model-written bytes stay outside the
capture sanitizer"* — which **contradicts its own unqualified leakage-prevention claim**. An approval
that both asserts blanket sanitation of persisted artifacts and concedes an unsanitized persisted
artifact class **cannot be counted**.

It additionally states that the runtime root *"removes the original failure mode"* — a **removal**
claim that packet-only evidence cannot support.

**Disposition:** the artifact, its receipt, its S6a sidecar, and its byte-identical copy are
**preserved exactly as produced**. **Its Approve does not count**, and none of its claims is
adjudicated.

## What was NOT done — and may not be done

- **No provider-limited fallback** was invoked, authorized, or claimed; `fallback_models` is `[]` on
  every Round-4 row.
- **No sequential caveat, no in-wave retry of any seat, and no cross-round stitching.** Nothing from
  Rounds 1–3 carried into Round 4, and nothing from Round 4 may be carried into Round 5.
- **No hand repair.** No artifact, row, receipt, capture, or label was edited, normalized, relabeled,
  or fabricated. The Gemini invalid bytes stay invalid and uncopied; the GLM Approve stays recorded
  and uncounted.
- **No D.3 and no D.4**, and **no product reopen**. The accepted Codex findings are held here as
  watch facts only.

## Result / receipt divergence — expected, not repaired

Three Round-4 result rows; **exactly 2** Round-4 receipts. Receipts are appended only for a
completed, verdict-shaped dispatch, so the failed Gemini seat has none. This is correct wrapper
behavior, preserved as produced, and must not be "reconciled".

## Decision

- **D.2 Round 4 FAILED its gate and is preserved FAILED and NON-CERTIFYING**, with **exactly one
  countable seat**. Its packet, result, prompts, captures, the three emitted artifacts, the two
  receipts, the S6a sidecar, the host-pin record, and the two byte-identical `docs/reviews` copies are
  **immutable evidence**. **One countable seat is not a board.**
- **The remedy is a full, fresh, three-seat D.2 Round 5** against the **same frozen product target**
  `2d7442b572525dc001542482ef4d0658b5480a2e`, round-suffixed, in **one fresh concurrent wave**, with
  **empty fallback lists**, **no same-round retry**, **no prior-round evidence**, and **no
  provider-limited fallback**.
- **Round-5 preconditions, each traceable to a Round-4 outcome:**
  1. **Codex — keep what worked.** Same pinned signed route and the same successful prompt boundary.
     Exclude **all** Round-1 through Round-4 evidence, adjudications, and findings — including the
     accepted findings above — and require the seat to **re-derive everything fresh** from the frozen
     target.
  2. **Gemini — fix the shape and the discipline.** The frontmatter must be followed **immediately by
     the exact required H1**, and the prompt must supply an **output skeleton that includes that H1**.
     Keep zero tools and the static cap. **Every finding that is not a packet self-contradiction must
     literally begin with `Hypothetical:`.** Ban unproved success/assurance language, and ban treating
     explicit design choices or declared residuals as defects absent a packet contradiction. No
     reference-document provenance claims.
  3. **GLM — keep the form, close the overclaim.** Stay zero-tool and static on the **same attested
     NeuralWatt/OpenCode route**. **Explicitly prohibit** unqualified "all persisted surfaces",
     "persisted artifacts", and "the root removes the failure mode" claims; **require** the
     capture-derived qualifier and an **explicit `worker_file`/F38 carve-out** wherever sanitation is
     discussed; and require a **final consistency self-check** before the verdict. No
     reference-document provenance claims.
- **This adjudication prepares no Round-5 packet, no prompts, and no dispatch.** Round 5 requires its
  own authorization.
- **Overall strict-P3 and final certification remain PENDING** a completed **three-countable-seat**
  D.2 board and **D.3**; if D.3 requires fixes, **D.4** and a **fresh completed three-countable-seat
  D.2 re-review of the fixed target**; then **D.5**, the **post-board falsification adjudication**, and
  **D.6**. **Four failed D.2 rounds certify nothing.**

## Verdict

Failed gate — D.2 Round 4 is non-certifying with **only 1 countable seat**: Codex is countable and
returns **Request changes** (its findings accepted here as control-plane watch facts, not D.3 and not
fix authority); Gemini is terminally F35-invalid and substantively non-countable; GLM is mechanically
clean but its Approve is internally inconsistent and does not count. A full fresh three-seat Round 5
against the unchanged frozen target is required; no D.3, no D.4, no product reopen, and no
provider-limited fallback.
