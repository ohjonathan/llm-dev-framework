---
id: i205-sboxfs-D.2-r8-incomplete-gate-adjudication
deliverable_id: i205-sboxfs
phase: D.2
role: meta-consolidator
family: claude
status: completed
---

# D.2 Round 8 — Incomplete Gate Adjudication (immutable)

**The MECHANICAL gate FAILED.** Round 8 was **never a three-seat coordinated board**. Only **one** of
three seats was ever dispatched.

**Round 8 is mechanically incomplete and NON-CERTIFYING.**

**This is NOT D.3.** No canonical verdict, no consolidation, and no fix authority is issued here.
**This is NOT D.4**, and **no product code is re-opened by this round.** **No stitching, no fallback,
no same-wave retry, no late seat, no hand repair.**

## Provenance

| | |
|---|---|
| Frozen merged-surface review target | `3849a742477177e721eac0971a94c9e8f36f821f` |
| Pre-product control base | `02436f567a530bbc0fd4f4b96d416facb7b2ab8a` |
| Packet commit (audited ACCEPT/DISPATCH before any provider call) | `99bbed59` |
| Batch (wrapper-owned, auto) | `auto-i205-sboxfs-D.2-round-8` |
| Wave start / end | `2026-07-13T06:17:23Z` / `2026-07-13T06:27:46Z` |

## Why Round 8 is incomplete — an ORCHESTRATOR AUTHORING DEFECT

The **Gemini** and **GLM** legs were **REFUSED BY THE WRAPPER with `rc 64`** at its round-2+
`prompt-artifact-path-drift` preflight:

```
dispatch-family-review: refusing — prompt-artifact-path-drift: round=8 expected artifact path
'review-board/i205-sboxfs/D.2-gemini-peer.r8.md' was not found in the canonical prompt
    (round-2+ redispatch prompts must cite the current --artifact-path before dispatch)
```

The wrapper requires every round-2-or-later prompt to **cite its own expected artifact path**. The
Round-8 Gemini and GLM prompts did not. **That is a defect in the orchestrator-authored launch
packet — not a provider, model, host, substrate, or contract failure, and not a review finding.**

**Stated exactly, and precisely.** The refusal occurred **before any provider call** and **before any
prompt was transmitted to a model**.

The wrapper **does** write a **canonical prompt snapshot** for each seat, because canonicalizing the
prompt is how it reads the text the artifact-path preflight then inspects. Those two snapshots
therefore **exist and are preserved** (`.prompts/i205-sboxfs-d2-gemini-peer.r8.*.md`, 9,384 bytes;
`.prompts/i205-sboxfs-d2-glm-align.r8.*.md`, 8,580 bytes). **They are wrapper-owned launch-packet
provenance, not reviewer evidence** — no model ever received them.

Beyond those snapshots, for those two seats **nothing exists**:

- **no raw or stderr capture** (0 `.raw/` files for either dispatch id);
- **no result row** and **no receipt**;
- **no artifact**;
- **no S6a route attestation and no sidecar** (0 D.2 Round-8 sidecars; the only Round-8 sidecar in the
  inventory belongs to the **certified B.1** GLM seat and is untouched);
- **no reviewer session, no verdict, no evidence label.**

**No dispatch row was fabricated for either seat, and none may be.** A synthesized row would invent a
capture that does not exist. The GLM leg's private outer XDG root was created and then **removed
cleanly**; no residue remains and the global GLM mutex was released.

This is the same failure class as the historical B.1 Round-6 GLM leg: a wrapper `rc 64` refusal
caused by an orchestrator authoring defect, **recorded, not repaired**.

## Mechanical outcome — FAILED (1 of 3 seats dispatched)

| Seat | Family | Dispatched | Exit | Artifact | Receipt | Verdict | Countable |
|---|---|---|---|---|---|---|---|
| adversarial | codex | **YES** | 0 | `D.2-codex-adversarial.r8.md` | 1 | Request changes | **NO — board incomplete** |
| peer | gemini | **NO** (refused pre-provider) | `rc 64` | none | none | none | **NO — never dispatched** |
| alignment | glm | **NO** (refused pre-provider) | `rc 64` | none | none | none | **NO — never dispatched** |

**Round-8 result rows: 1. Round-8 D.2 receipts: 1. One dispatched seat is not a three-family board.**

## The Codex seat — GENUINE DIRECT-RUN, preserved, but NON-CERTIFYING

The Codex seat **did** dispatch and completed a **genuine direct-run** against the frozen target. It
is preserved exactly as produced and is **immutable evidence**.

| | |
|---|---|
| Artifact sha256 | `f05daea6fa5f7d27a66a0ab969e4c95aebfb26d6c2b5d1608f93be1077d3031f` |
| Evidence labels | `[direct-run]` |
| Artifact source | `raw_transcript_promoted` |
| Receipt | appended, batch `auto-i205-sboxfs-D.2-round-8`, `strict_p3_candidate: true` |
| F35 shape | `verdict_shaped` (request_changes) |
| Secret scan | clean |

It bound the repository toplevel, resolved the target and reported `ANCESTOR-OK`, produced the
bounded six-modified/one-added name-status result over exactly the seven product paths, reported
`BOUND` for all seven paths before any active check, read only commit-scoped bounded ranges, and drove
the shell-syntax check, the manifest schema check, and the deterministic fixture **each exactly once,
in the foreground, to a terminal exit**, reporting the exit codes it observed. It derived the
fixture's assertion counts itself.

**Its verdict is `Request changes`, and it is NOT adjudicated as a product finding by this round.**
A single seat cannot constitute the three-family board that D.2 requires, so **Round 8 issues no D.3,
no canonical verdict, and no D.4 fix authority**. Its content is **not seeded into any Round-9
prompt**, and **its verdict does not carry over into Round-9 countability**.

## What was NOT done — and may not be done

- **No fabricated Gemini or GLM row.** The undispatched seats stay undispatched in the evidence.
- **No same-wave retry and no late seat.** Repairing the two prompts and re-launching them into the
  Round-8 batch would be a **same-wave cure / sequential stitching** into a concurrent board, which is
  forbidden. **The remedy is never a late seat.**
- **No in-flight seat was killed.** The live Codex provider call was allowed to complete
  non-destructively; aborting it to obtain a tidier record would have destroyed genuine evidence.
- **No provider-limited fallback.** `fallback_models` is `[]` on all three Round-8 intent rows.
- **No hand repair.** No artifact, row, receipt, capture, or label was edited, relabeled, fabricated,
  or repaired.
- **No D.3, no D.4, no product reopen, no canonical verdict.**

## Circuit breaker

The Gemini and GLM `rc 64` refusals are **orchestrator authoring defects**, **not provider halts**.
They do **not** consume the three-halt circuit-breaker budget for their
`(deliverable, phase, role, family)` tuples. The Codex seat completed normally and is not a halt.

## Decision

- **D.2 Round 8 FAILED its mechanical gate.** It is preserved **incomplete and non-certifying**, with
  **one genuine direct-run Codex seat** and **two seats that were never dispatched**.
- **Round 9 is required**: a full, fresh, **three-seat coordinated direct-run wave** against the
  **same unchanged frozen target** `3849a742477177e721eac0971a94c9e8f36f821f`, with fresh prompts that
  each cite their own expected artifact path, a fresh intent, and a Round-9 result file created as the
  **byte-identical seed of the finalized Round-8 result ledger** (the wrapper alone adds supersession
  metadata and appends the Round-9 rows).
- **No carryover and no stitching.** No Round-1 through Round-8 finding, verdict, approval, artifact,
  capture, receipt, or adjudication may be supplied to a Round-9 reviewer, seeded into a Round-9
  prompt, or counted for Round 9. **The Codex Round-8 `Request changes` does not survive the round
  boundary.**
- **Prevention.** Every subsequent wave is gated by a **pre-dispatch wrapper-guard rehearsal** that
  replicates the wrapper's refusal predicates — artifact-path drift, P14 model/orchestrator-family,
  the AGY `--model auto` rule, result-file suffix, symlink and `_invalidated/` checks, and receipt-key
  uniqueness. It was validated by confirming it reproduces exactly the two Round-8 refusals, and
  Round 9 passes it.

## Verdict

Mechanically incomplete — D.2 Round 8 dispatched **one of three** seats. Gemini and GLM were refused
by the wrapper with `rc 64` for an orchestrator prompt-artifact-path authoring defect, **before any
provider call**, so no capture, row, receipt, artifact, sidecar, session, verdict, or evidence label
exists for them and none was fabricated. The Codex seat completed a **genuine direct-run** and is
preserved immutably, but **one seat is not a three-family board**: Round 8 is **non-certifying**, issues
**no D.3, no D.4, and no canonical verdict**, and its verdict is **not carried into Round 9**. A full
fresh three-seat Round 9 against the unchanged frozen target is required.
