---
id: eh9-eh12-lifecycle-review-held
type: review
status: in_progress
source: claude
created: 2026-07-18
---

# eh9-eh12 — lifecycle-board status (AUTHORIZED + RUNNING; provider-limited fallback)

> Supersedes the earlier "HELD / external transmission unauthorized" state. The
> maintainer authorized external transmission and the provider-limited-fallback
> board (Gemini harness-blocked), then explicitly authorized claude-sonnet
> ADVISORY covering fallbacks for the blocked Gemini seats. This record and the
> other slice records (`route-feasibility.md`, `docs/trackers/eh9-eh12.md`,
> `docs/logs/2026-07-18_eh9-eh12.md`) are reconciled to that running state
> (addresses the codex B.1 finding #1 record-inconsistency).

## Authorization + tier

- **External review transmission: AUTHORIZED** by the maintainer (2026-07-19).
- **Board composition: provider-limited fallback**, maintainer-authorized —
  codex + glm hold the two route-ready non-author seats; the Gemini seats
  (B.1 alignment, D.2 peer, D.5 verifier) are harness-blocked (AGY 1.0.8 <
  required 1.1.1; see `blockage-evidence/agy-version-incompatible.txt`, hash-bound
  in the manifest) and COVERED by **claude-sonnet ADVISORY** fallback receipts —
  author-family, warning-only, NON-COUNTABLE — per explicit maintainer
  authorization 2026-07-19.
- **Tier: lifecycle board, NOT strict-P3 certification.** No strict-P3 claim.
  Hard review-round ceiling = 3; never a Round 4. Driven to **D.5** (D.6 /
  certification is out of scope for this run).

## Reviewed target (content-addressed; no stale pinned anchor)

The reviewed target is the eh9-eh12 deliverable on the live PR
[#241](https://github.com/ohjonathan/llm-dev-framework/pull/241) branch
(`claude/eh9-eh12`) at each round's immutable commit. This record intentionally
does NOT pin a fixed manifest blob (the earlier pinned `73ab70e…` went stale when
the fallback composition landed — codex B.1 finding #1); the authoritative
per-round content anchors are the dispatch-result + lifecycle-receipt records
under `review-board/eh9-eh12/` (each receipt carries `input/output_artifact_sha256`
and `prompt_sha256`). The nine implementation/doc reviewed-path blob IDs and the
canonical diff/content fingerprints for the pre-board deliverable remain recorded
in git history (commit `07e6aef`: `--full-index` diff `fb6661a0…`; content-only
`f1a83909…`).

## Board progress

- **B.1 round 1:** codex peer → COMPLETED, verdict "Request changes" (approved the
  implementation; flagged metadata reconciliation — now addressed). glm
  adversarial → operational failure (opencode rejected a nested-dispatch tool
  call; retried with a hardened prompt). Gemini alignment → claude-sonnet advisory
  covering fallback.
- Subsequent rounds/phases (B.1 r2, D.2, D.5) recorded as they run.
- **Review rounds CLOSED so far: 0** (B.1 not yet consolidated clean).

## Re-adjudication

The Gemini seats are covered by advisory (author-family, non-countable) fallbacks
only; they are queued for re-adjudication to a real Gemini review when AGY is
repaired to ≥1.1.1 (`re_adjudication_queue[].id: ra-gemini-eh9-eh12`). Full
verify-lifecycle (D.6) certification would require either that real Gemini
re-adjudication or a maintainer certification decision — out of scope for this
D.5-bounded run.

## Guardrails

No provider-wide availability boolean; no silent substitution beyond the
explicitly-authorized claude-advisory coverage; no evidence upgrade; capability
scores are never review/certification evidence. provider-limited fallback is
warning-only and is never marketed as strict-P3 closure.
