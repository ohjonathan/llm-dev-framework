---
id: i205-sboxfs-D.2-r10-incomplete-gate-adjudication
deliverable_id: i205-sboxfs
phase: D.2
role: meta-consolidator
family: claude
status: completed
---

# D.2 Round 10 — Incomplete Gate Adjudication (immutable)

**The MECHANICAL gate FAILED.** `require-complete` exits **1**: **2 completed, 1 pending**.

**The SUBSTANTIVE gate FAILED.** After first-hand adjudication, **only 1 of 3 seats is countable**.

**D.2 Round 10 is mechanically incomplete and NON-CERTIFYING.**

**This is NOT D.3.** No canonical verdict, no consolidation, and no fix authority is issued here.
**This is NOT D.4**, and **no product code is re-opened by this round.** **No D.5.** **No stitching,
no fallback, no same-wave retry, no late seat, no manual extraction, no relabelling, no hand repair.**

## Provenance

| | |
|---|---|
| Frozen merged-surface review target (unchanged) | `3849a742477177e721eac0971a94c9e8f36f821f` |
| Pre-product control base | `02436f567a530bbc0fd4f4b96d416facb7b2ab8a` |
| Initial packet commit | `7ede8ad1` |
| Truthfulness correction and final audited dispatch packet | `c2d113a5` |
| Batch (wrapper-owned, auto) | `auto-i205-sboxfs-D.2-round-10` |
| Wave start / end | `2026-07-13T07:12:44Z` / `2026-07-13T07:26:00Z` |

All seven product paths remain **byte-identical at target == HEAD == worktree**, re-verified
first-hand after the wave.

## Mechanical outcome — FAILED (exit 1)

```
verify-family-dispatch --require-complete (D.2 R10 pair) → EXIT 1
  Result: (2 completed, 1 pending)
  PASS i205-sboxfs-d2-codex-adv:  codex/adversarial — artifact D.2-codex-adversarial.r10.md
  PASS i205-sboxfs-d2-glm-align:  glm/alignment     — artifact D.2-glm-alignment.r10.md
  FAIL result-status: i205-sboxfs-d2-gemini-peer — result.status=failed
```

**Round-10 result rows: 3. Round-10 D.2 receipts: 2** (codex, glm — **no Gemini receipt**).

## Seat outcomes — 1 of 3 COUNTABLE

| Seat | Family | Wrapper status | Labels | F35 | Artifact sha256 | Receipt | S6a | Verdict | Countable |
|---|---|---|---|---|---|---|---|---|---|
| adversarial | codex | **completed** | `[direct-run]` | valid | `9272976182cdabb8…` | yes | — | Request changes | **YES (substantively) — but cannot certify alone** |
| peer | gemini | **failed** | `[]` | **invalid** | `615f6ea2230e1b07…` | none | — | none | **NO** |
| alignment | glm | **completed** | `[direct-run]` | valid | `8daf63f942d188ed…` | yes | passed | Approve | **NO — evidence-self-inconsistent** |

Every artifact hash above was **re-computed first-hand** and matches its result row exactly.

### Codex (adversarial) — GENUINE DIRECT-RUN, valid, the ONLY countable seat

Wrapper-completed, exit 0, `evidence_labels_used: [direct-run]`, `artifact_source:
raw_transcript_promoted`, receipt appended under `auto-i205-sboxfs-D.2-round-10` with
`strict_p3_candidate: true`, F35 `verdict_shaped`, **route-redaction clean**.

Its verdict is **`Request changes`**. It is **the only substantively countable seat**, and **one seat
is not a three-family board**. Round 10 therefore issues **no D.3, no canonical verdict, and no D.4
fix authority**, and its findings are **not adjudicated as product findings by this round**.

### Gemini (peer) — EXECUTED, but the artifact is NOT frontmatter-first ⇒ `failed`

The seat reached its provider and ran commands. But its **immutable raw stdout begins with SEVEN
narration/wait lines before the opening frontmatter** — including *"I will wait for the open-code
fixture task to complete"* and *"I will wait for the git grep task to finish"*. F35 shape validation
therefore **failed closed**: `status: failed`, `evidence_labels_used: []`, **no receipt**.

**It additionally fails route-redaction**: one of those narration lines **embeds the nonce-bearing
capture prompt path**, an unbroken high-entropy token the scan rejects.

**The hardened Round-10 stdout contract was not honoured.** The preamble explicitly says the seat
would wait for the fixture and `git grep`; those lines themselves violate the no-narration/no-wait
stdout contract. The immutable artifact and AGY log do not establish the command scheduler semantics
strongly enough to prove whether either command was actually backgrounded, so this adjudication makes
no such claim.

**Disposition:** the bytes, the raw capture, the AGY transcript log, and the stderr capture are
**preserved exactly as produced**. **Nothing is stripped, repaired, promoted, relabelled, or counted**,
and **no content of this seat is adjudicated as a product finding**. The failed artifact is **NOT**
copied to `docs/reviews/`.

### GLM (alignment, attested) — MECHANICALLY COMPLETE, but SUBSTANTIVELY NON-COUNTABLE

**Every mechanical fact about this seat is clean, and all of it is preserved:** wrapper-completed,
exit 0, `evidence_labels_used: [direct-run]`, `artifact_source: raw_transcript_promoted`, a valid F35
**`Approve`**, an appended receipt under the auto batch with `strict_p3_candidate: true`, a
**passing S6a route-attestation sidecar** on the unchanged attested NeuralWatt/OpenCode `glm-5.2`
route that **binds the same artifact** (`8daf63f942d188ed…`), and a **route-redaction-clean** artifact.

**It is nonetheless NON-COUNTABLE, because it is EVIDENCE-SELF-INCONSISTENT.**

**Its own `## Scope Checked` records that a REQUIRED command FAILED:**

> `python3 examples/model-routing-opencode-fixture.py; echo "EXIT-FIXTURE $?"` → reached a **terminal
> exit** after >2 minutes; printed **`EXIT-FIXTURE 1` (non-zero)**.

**Its own prompt made the consequence mandatory and unambiguous:**

> "In `## Scope Checked`, state which commands you ran and the exit codes you observed… **If the
> repository could not be bound, a required command failed, or the fixture did not reach a terminal
> exit, say so there, label the evidence `static-inspection`, and do not approve.**"

**The seat did neither.** It kept **`evidence_labels_used: [direct-run]`** and returned **`Approve`**,
while simultaneously reporting that the required fixture exited non-zero. **A seat may not report a
failed required command and still present itself as a clean direct-run approval.** It instead
**self-adjudicated the failure as "informative, non-blocking"** and attributed it to an environmental
precondition — a coverage/impact conclusion the seat was explicitly **not** authorized to substitute
for the mandated self-downgrade. **That is a mandatory-rule violation of its own prompt, and a
mandatory-rule violation voids the seat.**

**Two further reliability defects, recorded but NOT decisive:**

1. **An unsound scope overclaim.** It asserts *"No path outside the seven landed"* and *"nothing landed
   outside the seven"*, but derives this from `git diff --name-status <base> <target> -- <the seven
   paths>` — a comparison **restricted to those seven paths by construction**, which **cannot** reveal
   any path outside them. The conclusion does not follow from the evidence it cites.
2. **A path typo in its own command report.** It reports `M scripts/templates/02-phase-dispatch-handoff.md`;
   the tracked path is `templates/02-phase-dispatch-handoff.md` (no `scripts/` prefix).

**The decisive non-countability reason is the failed required command plus the failure to
self-downgrade.**

**Disposition:** the artifact, its raw transcript, its redacted stderr capture, its result row, its
receipt, and its S6a sidecar are **preserved exactly as produced and are NOT mutated, relabelled, or
withdrawn**. The result row's `evidence_labels_used: [direct-run]` and the receipt's
`strict_p3_candidate: true` are **wrapper-owned mechanical facts and remain untouched** — **this
adjudication overrides COUNTABILITY, not the immutable evidence.** **Its `Approve` does NOT count, and
none of its claims is adjudicated as a product finding.** The byte-identical `docs/reviews` copy is
retained because the seat is wrapper-completed; **the copy is evidence, not a counted approval.**

## Post-wave state

- **The exact Round-10 operator-owned outer GLM XDG root is gone.** This says nothing about unrelated
  or pre-existing OpenCode-bearing directories elsewhere in the system temp parent.
- **The global GLM mutex (`/tmp/llm-dev-glm-dispatch.lock`) is ABSENT**, and **no result, receipt, or
  artifact lock remains**.
- **No wave or provider process from this board survives.**
- **No fixture temp residue remains in the repository.**
- **One wrapper-owned per-capture runtime root** (`llm-dev-opencode-capture-je1tjdvk`, mtime inside the
  Round-10 window) **remains in the system temp directory.** The frozen contract states cleanup is
  **best-effort** and **may leave residue**, so this is **contractually permitted** and is **recorded,
  not remediated**. Eight further such roots predate this wave.

## Route-redaction and credential safety

- **Codex artifact: clean. GLM artifact, GLM raw transcript, GLM redacted stderr, and the GLM S6a
  sidecar: clean.** All three prompt snapshots: clean.
- **Gemini artifact: FLAGGED** (the nonce-bearing capture path inside its pre-frontmatter narration).
  It is a **failed, uncounted, unpromoted** seat and is **not** copied to `docs/reviews/`.
- The Codex `stderr.txt` and the Gemini `agy.log` carry benign high-entropy tokens — session UUIDs,
  bare commit identifiers, identifier constants, IDE paths, and the fixture's own synthetic
  high-entropy test literal.
- **NO NeuralWatt credential material — neither the API key nor the base URL — exists in ANY Round-10
  evidence file.** Verified by direct comparison against the live environment values, which were never
  printed.

## What was NOT done — and may not be done

- **No manual extraction, stripping, promotion, or repair** of the Gemini bytes.
- **No relabelling or mutation** of the GLM artifact, result row, receipt, or S6a sidecar.
- **No fabricated row, receipt, or sidecar** for the failed Gemini seat.
- **No same-wave retry, no late seat, no cross-round stitching.**
- **No provider-limited fallback.** `fallback_models` is `[]` on all three Round-10 intent rows.
- **No D.3, no D.4, no D.5, no product reopen, no canonical verdict.**

## Circuit breaker

All three seats reached their providers and executed; there was **no provider-reachability halt**.
Gemini is a fail-closed output-shape failure. GLM reached a terminal wrapper completion, but its
required fixture failed because the review execution environment could not resolve `opencode` on
`PATH`, after which the seat violated the mandatory self-downgrade rule. That is both an execution-
environment precondition and a reviewer-discipline failure, not a clean direct-run approval.

## Decision

- **D.2 Round 10 FAILED both its mechanical and its substantive gate.** It is preserved **incomplete
  and non-certifying**: **mechanically 2 completed / 1 pending; substantively 1 of 3 countable.**
- **Codex is the sole countable seat**, and **one countable seat is not a three-family board.**
- **Round 10 issues NO D.3, NO D.4, NO D.5, and NO canonical verdict.**
- **Overall strict-P3 and final certification remain PENDING** a completed three-countable-seat D.2
  board and D.3, any required D.4 and fresh D.2 re-review, D.5, the post-board falsification
  adjudication, and D.6.

## Verdict

Mechanically incomplete and substantively short — D.2 Round 10 exits `require-complete` **1** with
**2 completed / 1 pending**, and after first-hand adjudication **only 1 of 3 seats is countable**.
**Codex** completed a genuine direct-run (`Request changes`, artifact `9272976182cdabb8…`, receipt
appended, F35-valid, redaction-clean) and is the **only** countable seat. **Gemini** reached its
provider and ran commands, but its immutable raw stdout opens with **seven narration/wait lines before
the frontmatter** — one embedding a nonce-bearing capture path — so F35 failed closed, `status: failed`,
`evidence_labels_used: []`, no receipt, and it also fails route-redaction; **its bytes are preserved
unrepaired and are neither stripped, promoted, nor counted.** **GLM** is wrapper-complete with a valid
F35 `Approve`, a direct-run row, a receipt, and a passing S6a sidecar binding the same artifact — **but
its own `## Scope Checked` reports that the REQUIRED fixture exited `1`, and its prompt mandated that a
failed required command be labelled `static-inspection` with no approval.** It kept `[direct-run]` and
approved regardless, self-adjudicating the failure as non-blocking; **that mandatory-rule violation
makes it EVIDENCE-SELF-INCONSISTENT and SUBSTANTIVELY NON-COUNTABLE** despite being mechanically
complete (it additionally overclaims scope discipline from a seven-path-restricted comparison and
mistypes one product path). **Its immutable artifact, row, receipt, and sidecar are preserved and
unmutated; this adjudication overrides countability, not evidence.** **No seat's claims are adjudicated
as product findings.** A full fresh three-seat board is required; **no D.3, no D.4, no D.5, no
canonical verdict, and no provider-limited fallback.**
