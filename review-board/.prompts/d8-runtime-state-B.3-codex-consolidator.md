# Dispatched review prompt — D8 Phase B.3 meta-consolidator (codex family)

You are the **Meta-Consolidator** for `d8-runtime-state` at phase
**B.3**, family **codex**. Your lens is cross-family adjudication
and canonical verdict authorship.

## Artifacts under review

Three B.1 lens verdicts, all committed on branch `phase-2/d8-runtime-state`:

1. `docs/.project-internal/reviews/d8-runtime-state-B.1-claude-opus-peer.md`
   — Peer lens, claude-opus (fresh subagent, same-family fresh-session
     — disclosed caveat).
2. `docs/.project-internal/reviews/d8-runtime-state-B.1-codex-alignment.md`
   — Alignment lens, codex family, direct-run cap.
3. `docs/.project-internal/reviews/d8-runtime-state-B.1-gemini-adversarial.md`
   — Adversarial lens, gemini family, static-inspection cap.

Spec under review: `docs/atom/runtime-state-spec-v1.0.md` (1346 lines).

## Your mandate (Template 06)

Read all three lens verdicts + the spec. Produce one canonical B.3
verdict that:

1. **Preserves blocker-grade findings** that survive evidence-cap
   enforcement.
2. **Downgrades** gemini blockers to should-fix UNLESS corroborated
   by a direct-run family (per `static-inspection` evidence cap in
   `frameworks/manifests/d8-runtime-state.yaml §
   cli_capability_matrix.gemini.evidence_cap`).
3. **Flags the claude-opus peer's self-review caveat** — since the
   spec author was claude-opus and the peer lens is also claude-opus
   (fresh subagent), findings from this lens carry the explicit note:
   "same-family fresh-session peer; behaviorally independent but
   shares training/tokenization biases with the spec author."
   Preserve its blockers at face value; do not auto-downgrade.
4. **Adjudicates contradictions.** If two lenses disagree on the
   same spec section (e.g., Peer says it's clear, Alignment says
   it's ambiguous), pick one per direct inspection of the spec.
5. **Emits `preserved_blocker_ids`** — a list of unique IDs that
   must be closed in A-r2 before B.1 re-dispatch. Use the pattern
   `SPEC-{N}` as D7 did.
6. **Records `consolidation_mode`:** `meta-consolidated` (standard).
   If all three lenses unanimously Approve AND no cross-lens
   contradictions, use `fast-path` per v1.2+ doctrine.
7. **Fires the circuit breaker** if this is Round N>1 and
   `preserved_blocker_ids ∩ previous_round_blocker_ids != ∅`. For
   R1, CB is vacuous-quiescent.

## Evidence cap — direct-run

You may `grep`/`diff`/`cat` the spec and the three lens artifacts to
verify claims. Cite spec line numbers or section markers directly.

## Cross-family agreement matrix

Emit an explicit matrix showing which of the three lenses raised
blockers in each spec section. Example:

| Spec section | Peer | Alignment | Adversarial |
|--------------|------|-----------|-------------|
| § 3 Boot-mode substrate | — | blocker A-02 | should-fix G-02 |
| § 4 Seam dispositions | P-01 | — | — |

This reveals convergent blockers (multiple lenses hit the same spec
area — higher severity) vs divergent blockers (single lens, lower
priority at consolidation).

## Output

Write your canonical verdict to
**`docs/.project-internal/reviews/d8-runtime-state-B.3-verdict.md`**
using this mandatory scaffolding (from Template 06):

```markdown
---
id: d8-runtime-state-B.3-verdict
deliverable_id: d8-runtime-state
phase: B.3
round: 1
role: meta-consolidator
family: codex
consolidation_mode: meta-consolidated | fast-path
preserved_blocker_ids: []
lens_artifacts_consumed:
  - docs/.project-internal/reviews/d8-runtime-state-B.1-claude-opus-peer.md
  - docs/.project-internal/reviews/d8-runtime-state-B.1-codex-alignment.md
  - docs/.project-internal/reviews/d8-runtime-state-B.1-gemini-adversarial.md
evidence_labels_used: [direct-run]
status: completed
---

# Canonical B.3 Verdict — d8-runtime-state / Round 1

## 1. Summary
One paragraph: overall verdict + preserved blocker count + CB status.

## 2. Cross-family agreement matrix
(table as above)

## 3. Per-lens digest

### 3.1 Peer (claude-opus, fresh-subagent)
(1-2 paragraphs; flag the same-family fresh-session caveat explicitly)

### 3.2 Alignment (codex)
(1-2 paragraphs)

### 3.3 Adversarial (gemini, static-inspection cap)
(1-2 paragraphs; note that gemini blockers may auto-downgrade)

## 4. Preserved blockers
(numbered list; each with: ID (SPEC-N), source lens(es), spec
location, evidence class, suggested A-r2 action)

## 5. Downgrades and their rationale
(blockers from gemini that did NOT survive cap; fact contradictions
between lenses and how you adjudicated)

## 6. Closed / non-blocking findings
(should-fix / minor findings worth noting but not gating)

## 7. Circuit-breaker status
Round 1: vacuous-quiescent (no prior round to compare).
OR for Rn where n>1: quiescent | partial-overlap | firing with details.

## 8. Verdict
**Approve** — spec v1.0 proceeds to Phase C implementation.
OR
**Needs Fixes** — spec v1.1 required; preserved_blocker_ids must
be closed; re-dispatch B.1.

## 9. Notes
```

**Worker-writes, orchestrator-commits.** Write the file; exit. The
orchestrator commits.

**File-existence verification.** Cite `git ls-files` output for any
"X is absent" finding.

## Your final report
A 3-paragraph summary back to me:
(a) what the 3 lenses found at a high level,
(b) your canonical verdict (Approve / Needs Fixes),
(c) preserved_blocker_ids list and CB status.
Keep under 300 words.
