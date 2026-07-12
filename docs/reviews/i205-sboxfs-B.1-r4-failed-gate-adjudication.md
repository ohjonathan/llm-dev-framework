---
id: i205-sboxfs-B.1-r4-failed-gate-adjudication
deliverable_id: i205-sboxfs
phase: B.1
role: meta-consolidator
family: claude
status: completed
---

# B.1 Round 4 — Failed-Gate Adjudication (immutable)

**Round 4 did not reach a countable strict-P3 board.** It is preserved **failed and
non-countable**. **Phase C remains locked.** A fresh **Round 5** strict reroute is required.

**No provider-limited fallback is claimed, requested, or authorized.**

Review target (frozen): `3d753a5f105551171e1c812d41d8dea3eb95fb77` (rev 11.3).

## Seat outcomes

| Seat | Family | Capture ID | Exit | Wrapper status | Countable |
|---|---|---|---|---|---|
| peer | codex | `i205-sboxfs-b1-codex-peer.r4.c20260712T033040Z.31967.47e2be9595083b86cf659e1fab345a2f` | 1 | **failed** | **no** |
| alignment | gemini | `i205-sboxfs-b1-gemini-align.r4.c20260712T033040Z.31968.c295961f884aadc88bb8ac273e97ad0c` | 0 (CLI) | **failed** (F35) | **no** |
| adversarial | glm | `i205-sboxfs-b1-glm-adv.r4.c20260712T033040Z.32014.b23187a69cd2f10a8f89741911fbd3a5` | 0 | completed | yes (1 of 3) |

**One of three counted seats landed. Two of three did not. Strict-P3 requires three.**

## Exact causes

### Codex — usage limit; no output, no artifact, no receipt

The Codex account hit its **usage limit**. The process exited **1** with **zero bytes of raw
stdout**. **No verdict artifact and no receipt exist**, and **none has been fabricated**. There is
nothing to adjudicate on the merits: the seat produced no review.

### Gemini — F35 shape failure: narration before frontmatter

The AGY CLI exited **0**, but the wrapper correctly recorded **`status: failed`**. The raw output
begins with **two planner-narration lines** before the YAML frontmatter:

```
I will list the current permissions to see if I have access to the file specified in the prompt.
I will now view the file provided by the user to understand the goal and scope of the task.
---
```

A valid `Approve` artifact follows those two lines, but **F35 requires frontmatter as the first
bytes**. The artifact therefore **fails lint and is not countable evidence**. Its bytes are
**preserved exactly as produced** — they are **not** normalized, trimmed, repaired, or promoted.
**The Approve verdict inside it carries no weight and is not counted.**

**Contributing framework cause, recorded:** the wrapper additionally reported **transcript-final
recovery unavailable** because the **R4 intent rows omitted `phase: B.1`**. Intent-owned phase
authority is what enables AGY transcript-final recovery. This is an **authoring defect in the R4
intent that I produced**, and it is the one issue this round surfaced that is directly fixable.
**R5 adds `phase: B.1` inside every dispatch row.**

### GLM — clean

Completed with a valid **S6a attestation sidecar**, a valid **F35** artifact, an **Approve**
verdict, and **one appended receipt** (`strict_p3_candidate: true`). Preserved untouched.

## Verifier outcome

```
bash scripts/verify-family-dispatch.sh --require-complete \
  --manifest manifests/i205-sboxfs.yaml \
  --intent review-board/i205-sboxfs/B.1.r4-dispatch-intent.yaml \
  --result review-board/i205-sboxfs/B.1.r4-dispatch-result.yaml \
  --adopter-root "$PWD"
```

**Exit 1.**

```
FAIL result-status: i205-sboxfs-b1-codex-peer   — result.status=failed
FAIL result-status: i205-sboxfs-b1-gemini-align — result.status=failed
verify-family-dispatch: FAILED — 2 violation(s) across 3 dispatches
Result: (1 completed, 2 pending)
PASS i205-sboxfs-b1-glm-adv: glm/adversarial — artifact B.1-glm-adversarial.r4.md
```

Receipt-inventory schema validation **passes** under the real validator —
`check-jsonschema --schemafile manifest/lifecycle-receipt-inventory.schema.yaml
review-board/i205-sboxfs/lifecycle-receipts.yaml` → **exit 0** (not a bare YAML parse). Frozen
pre-R4 anchor hashes **pass**. **No locks remain.**

## Preservation

Nothing wrapper-created is modified. Preserved byte-for-byte:

- all three R4 wrapper-owned prompt captures under `.prompts/`;
- all R4 raw / stderr / AGY-log captures under `.raw/`;
- all three R4 result rows, including the two **failed** rows;
- the GLM artifact, its S6a attestation sidecar, and its receipt;
- **the invalid Gemini artifact bytes**, retained in `review-board/` only — it is **not** copied
  to `docs/reviews/` and is **not** counted.

**No fabrication, substitution, deletion, normalization, manual artifact repair, fallback, or
same-round rerun has occurred.**

**Precise preservation statement (corrected).** The standalone **r1–r3 intents, results, prompts,
and artifacts remain byte-identical**, and all **frozen anchors** verify exactly. The **shared
lifecycle receipt inventory was legitimately wrapper-mutated** at R4 and is **not** byte-identical:
the r3 GLM receipt underwent an **add / add / overwrite** transition: `superseded_by_run_id` was
**ADDED**, `superseded_at` was **ADDED**, and the **already-present** `supersession_reason` was
**OVERWRITTEN** from `redispatch round 3` to `redispatch round 4`. A **new R4 GLM receipt was
appended**. The **failed Codex and Gemini seats produced no receipts at all**, so no r3 Codex or
Gemini receipt was superseded. All of this is **wrapper-owned**; no row was hand-edited.

Only the **legitimately valid** GLM artifact is copied to `docs/reviews/` per lifecycle
convention. The Codex seat has no artifact to copy. The Gemini artifact is **deliberately not
copied**, because copying it would present F35-invalid bytes as lifecycle evidence.

## Result / receipt supersession divergence — dispositioned, NOT repaired

The R4 **result** supersession backlinks make the **failed** R4 Codex and Gemini rows the **latest
attempts** for their dispatch IDs, and the **successful** R4 GLM row the latest GLM attempt:

| Dispatch id | Latest **result** row | Status |
|---|---|---|
| `i205-sboxfs-b1-codex-peer` | round 4 | **failed** |
| `i205-sboxfs-b1-gemini-align` | round 4 | **failed** |
| `i205-sboxfs-b1-glm-adv` | round 4 | completed |

**Receipt** supersession advances **only GLM**, because **only GLM appended an R4 receipt**:

| Family / role | Latest **receipt** |
|---|---|
| codex / peer | round **3** |
| gemini / alignment | round **3** |
| glm / adversarial | round **4** |

**This divergence is expected and fail-closed**, and it is **not repaired**. A failed dispatch
appends no receipt, so the receipt inventory cannot advance for that seat — while the result row
correctly records the failed latest attempt. The consequence is exactly the one the gate wants:
**`require-complete` remains exit 1**, and no seat can be counted on stale round-3 receipt evidence.
No row, result, or receipt is edited to reconcile the two views.

## Codex failed-row metadata oddity — recorded, non-gating, not repaired

The Codex R4 failed row carries an internally inconsistent field:

- raw stdout is **0 bytes**, and **`raw_output_hash`** records the **SHA-256 of the empty stream**
  (there is **no** field named `raw_output_sha256`);
- `artifact_sha256` is **`sha256:missing`** and `status` is **`failed`**;
- yet **`fallback_attempts[0].stdout_substantive` is `true`** — this is the oddity.

That `true` comes from the wrapper's **default for non-Gemini / non-OpenCode families**, which does
not compute substantiveness from the captured stream. **The `raw_output_hash` (empty-stream), the
artifact state, and the status are authoritative**; the `stdout_substantive` flag is not. **The row
is preserved unedited.**

This is logged as **non-gating wrapper metadata debt, outside this slice** — it did not affect the
gate outcome (the seat failed on exit 1 with no artifact regardless), and correcting the wrapper
default is product work that i205 is not authorized to perform.

## Decision

- **Round 4 is preserved as FAILED and NON-COUNTABLE.** It is not "pending" and it is not
  "final-success-capable".
- **Round 3 remains historical** (2 Approve / 1 Request changes). Its **board outcome** and its
  **standalone intent, result, prompt, and artifact anchors remain unchanged and byte-identical**.
  The **shared r3 GLM receipt row** did change, exactly as described above (add
  `superseded_by_run_id`, add `superseded_at`, overwrite `supersession_reason`
  `redispatch round 3` → `redispatch round 4`) — a legitimate wrapper mutation, not an edit.
- **Phase C remains LOCKED.**
- **A fresh Round 5 strict reroute is required**, against the same frozen target
  `3d753a5f`, with the same three counted seats and dispatch IDs at `--round 5`,
  `fallback_models: []`, and **no provider-limited fallback**.
- The R5 intent **adds `phase: B.1` to every dispatch row**, correcting the R4 authoring defect.

## Verdict

Failed gate — Phase C locked; Round 5 reroute required
