---
id: i205-sboxfs-D.2-r9-incomplete-gate-adjudication
deliverable_id: i205-sboxfs
phase: D.2
role: meta-consolidator
family: claude
status: completed
---

# D.2 Round 9 — Incomplete Gate Adjudication (immutable)

**The MECHANICAL gate FAILED.** `require-complete` reports **1 completed, 2 pending**.

All three seats were dispatched and **all three reached their providers** — the Round-8 refusal
condition did not recur. But **two of the three seats produced no valid verdict artifact**, so
**Round 9 is mechanically incomplete and NON-CERTIFYING**.

**This is NOT D.3.** No canonical verdict, no consolidation, and no fix authority is issued here.
**This is NOT D.4**, and **no product code is re-opened by this round.** **No stitching, no fallback,
no same-wave retry, no late seat, no manual extraction, no relabelling, no hand repair.**

## Provenance

| | |
|---|---|
| Frozen merged-surface review target (unchanged) | `3849a742477177e721eac0971a94c9e8f36f821f` |
| Pre-product control base | `02436f567a530bbc0fd4f4b96d416facb7b2ab8a` |
| Packet commit (audited ACCEPT/DISPATCH before any provider call) | `05b49489` |
| Batch (wrapper-owned, auto) | `auto-i205-sboxfs-D.2-round-9` |
| Wave start / end | `2026-07-13T06:38:10Z` / `2026-07-13T06:50:18Z` |

## Mechanical outcome — FAILED (1 of 3 seats countable)

```
verify-family-dispatch --require-complete (D.2 R9 pair) → FAILED, 2 violations
  Result: (1 completed, 2 pending)
  PASS i205-sboxfs-d2-codex-adv:  codex/adversarial — artifact D.2-codex-adversarial.r9.md
  FAIL result-status: i205-sboxfs-d2-gemini-peer — result.status=failed
  FAIL result-status: i205-sboxfs-d2-glm-align   — result.status=failed
```

| Seat | Family | Dispatched | Exit | Wrapper status | Evidence labels | Artifact | Receipt | Countable |
|---|---|---|---|---|---|---|---|---|
| adversarial | codex | yes | 0 | **completed** | `[direct-run]` | `D.2-codex-adversarial.r9.md` | 1 | **NO — board incomplete** |
| peer | gemini | yes | 0 | **failed** | `[]` (empty) | failed `raw_stdout` bytes, preserved | none | **NO** |
| alignment | glm | yes | 0 | **failed** | `[]` (empty) | none (`artifact_sha256: missing`) | none | **NO** |

**Round-9 result rows: 3. Round-9 D.2 receipts: 1.** **One countable seat is not a three-family board.**

## Seat outcomes

### Codex (adversarial) — GENUINE DIRECT-RUN, valid, but NON-CERTIFYING alone

Completed with exit 0, `evidence_labels_used: [direct-run]`, `artifact_source:
raw_transcript_promoted`, receipt appended under batch `auto-i205-sboxfs-D.2-round-9` with
`strict_p3_candidate: true`, F35 `verdict_shaped`, secret-scan clean.

**Artifact sha256 `fb244aac55b74d259b3317c7da842275d61f470caaa78758ed54da704a811b3a`**, verified
first-hand against the result row.

Its verdict is **`Request changes`**. **It is NOT adjudicated as a product finding by this round**, and
**a single countable seat cannot constitute the three-family board D.2 requires**. Round 9 therefore
issues **no D.3, no canonical verdict, and no D.4 fix authority**. Its content is **not seeded into any
Round-10 prompt** and **does not carry into Round-10 countability**.

### Gemini (peer) — EXECUTED, but the artifact is NOT frontmatter-first ⇒ wrapper status `failed`

The seat **did execute** through AGY. Its immutable raw stdout, preserved unrepaired at
**sha256 `af27c3ac4e64f7bd90251bb631ce54ebfbd9090bd24593cc4e178d32abb34588`** (mode `0600`), **begins
with a narration sentence before the opening frontmatter**:

> "I have launched the fixture check (…) as a **background task**. Since it takes over two minutes to
> run, **I will now yield and wait** for the system to notify me when the execution completes."

F35 shape validation therefore **failed closed**, the wrapper set **`status: failed`**, and
**`evidence_labels_used` is `[]`**. No receipt was appended.

**Two distinct defects are visible, and both are PROMPT-CONTRACT defects, not provider failures:**

1. the artifact is **not frontmatter-first** (narration precedes the opening `---`); and
2. the seat **launched the long fixture as a background task and yielded**, rather than running it in
   **one foreground shell invocation to a terminal exit**.

**Disposition:** the bytes, the raw capture, the AGY transcript log, and the stderr capture are
**preserved exactly as produced**. **No verdict is extracted from them, none is counted, and none of
its content is adjudicated as a product finding.** The failed artifact is **not** copied to
`docs/reviews/`.

### GLM (alignment, attested) — EXECUTED direct-run, but no promotable artifact ⇒ wrapper status `failed`

The seat **did execute** on the unchanged attested NeuralWatt/OpenCode `glm-5.2` route and **really ran
the bounded commands** (its raw transcript opens: *"I'll work through the required evidence protocol in
order, running each command and observing the actual results. **Step 1 — bind the target.** Toplevel
matches. Target is a commit and is an ancestor…"*).

Its **9,629-byte raw transcript does contain a complete verdict document** — valid frontmatter, an H1,
a `## Verdict` heading, and the bare word **`Approve`**.

**It is nonetheless NON-COUNTABLE.** The transcript carries **pre-verdict tool narration**, so
**raw-transcript promotion did not fire**; no `worker_file` was written; the result row records
`artifact_source: worker_file` with **`artifact_sha256: missing`**; the wrapper set **`status: failed`**
and **`evidence_labels_used: []`**; **no artifact file exists**, **no receipt was appended**, and
**no S6a route-attestation sidecar was produced** (zero D.2 Round-9 sidecars; the only Round-8 sidecar
in the inventory belongs to the **certified B.1** GLM seat and is untouched).

**The wrapper's own guidance is the correct remedy: "fix the prompt, not the bytes."**

**Disposition:** the raw transcript and the redacted stderr capture are **preserved exactly as
produced**. **Its `Approve` is NOT extracted, NOT promoted, NOT relabelled, and NOT counted**, and none
of its content is adjudicated as a product finding. **Manually lifting that Approve into an artifact
would be a prohibited normalization and a fabricated receipt tuple.**

## Post-wave state — clean

- **GLM's private outer XDG root was removed cleanly**; no residue remains.
- **The global GLM mutex is absent**; no wrapper process survives.
- **No result, receipt, or artifact lock remains.**
- **Route-redaction:** every Round-9 **artifact** and the GLM raw/redacted-stderr captures scan
  **clean**. The high-entropy tokens flagged in the Codex `stderr.txt` and the Gemini `agy.log` are
  **benign** — session UUIDs, bare commit identifiers, identifier constants, IDE paths, and the
  fixture's own synthetic high-entropy test literal. **No credential material exists in any Round-9
  evidence file**, and the attested-route (GLM) captures are clean.

## What was NOT done — and may not be done

- **No manual extraction.** The GLM `Approve` sits in its raw transcript and **stays there**.
- **No relabelling.** Both failed rows keep `status: failed` and `evidence_labels_used: []`.
- **No fabricated receipt or sidecar** for either failed seat.
- **No same-wave retry, no late seat, no cross-round stitching.**
- **No provider-limited fallback.** `fallback_models` is `[]` on all three Round-9 intent rows.
- **No D.3, no D.4, no product reopen, no canonical verdict.**

## Circuit breaker

The Gemini and GLM failures are **prompt/output-contract defects in the orchestrator-authored packet**,
surfaced honestly by the wrapper's fail-closed shape gate. Both seats **reached their providers and
executed**; neither is a provider or substrate halt.

## Decision

- **D.2 Round 9 FAILED its mechanical gate** and is preserved **incomplete and non-certifying**, with
  **one valid direct-run Codex seat** and **two seats whose output did not satisfy the stdout/artifact
  contract**.
- **Round 10 is required**: a full, fresh, **three-seat coordinated direct-run wave** against the
  **same unchanged frozen target**, with a Round-10 result seeded **byte-identically from the finalized
  Round-9 ledger**.
- **The remedy is the PROMPT, not the bytes.** Round 10 hardens only the **stdout/output contract**:
  no preamble, planning, reasoning narration, tool progress, wait/yield/status sentence, or postscript
  on stdout — **only the final F35 document may be stdout**. Gemini is explicitly forbidden from
  launching the fixture as a background task or yielding, and must run it in **one foreground shell
  invocation to a terminal exit**. GLM uses the proven no-tool-chatter contract while **retaining its
  direct-run commands**. Every Round-10 prompt cites its exact `.r10.md` artifact path.
- **No carryover and no stitching.** No Round-1 through Round-9 finding, verdict, approval, artifact,
  capture, receipt, or adjudication may be supplied to a Round-10 reviewer, seeded into a Round-10
  prompt, or counted for Round 10. **The Codex Round-9 `Request changes` and the GLM Round-9 unpromoted
  `Approve` both die at the round boundary.**

## Verdict

Mechanically incomplete — D.2 Round 9 dispatched all three seats and all three reached their providers,
but `require-complete` reports **1 completed, 2 pending**. Codex completed a **genuine direct-run**
(`Request changes`, artifact `fb244aac…`, receipt appended) and is preserved. **Gemini executed but its
immutable raw artifact begins with a narration sentence before the frontmatter** — it announced it had
launched the fixture as a **background task** and would **yield** — so F35 failed closed, `status:
failed`, `evidence_labels_used: []`. **GLM executed direct-run and its raw transcript contains a final
`Approve` document, but pre-verdict tool narration prevented raw promotion and no worker file existed**,
so `artifact_sha256: missing`, `status: failed`, `evidence_labels_used: []`, with no receipt and no S6a
sidecar. **Both failed seats are preserved byte-for-byte and neither verdict is extracted, repaired,
relabelled, or counted.** **One countable seat is not a three-family board.** Round 9 issues **no D.3,
no D.4, and no canonical verdict**. A full fresh three-seat Round 10 against the unchanged frozen
target is required, hardening only the stdout/output contract.
