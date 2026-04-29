---
id: meta-orchestrator-role-B.1-r2-claude-sonnet-peer
deliverable_id: meta-orchestrator-role
phase: B.1
round: 2
role: peer-reviewer
family: claude-sonnet
spec_doc: frameworks/llm-dev-v1/docs/meta-orchestrator-role-spec-v1.0.md
spec_revision: r2
prior_verdict: Approve with watch-items
evidence_labels_used: [direct-run, static-inspection]
status: completed
---

# B.1 Peer Review — meta-orchestrator-role (round 2)

## 1. Context header

- **Spec doc:** `frameworks/llm-dev-v1/docs/meta-orchestrator-role-spec-v1.0.md`
- **Spec revision:** r2; **prior verdict:** Approve with watch-items
- **Date:** 2026-04-28
- **Reviewer family:** claude-sonnet
- **Author family (excluded from this review):** claude-opus (non-self enforced at agent-instance level)
- **Lens:** peer (primary; internal coherence + clarity)
- **Sections re-read:** §2 Cluster F+G; §3.1; §3.2; §3.3 T5; §3.4.1; §3.5; §3.5.1; §3.7 O5; §3.8 S5+S7; §4 boundary table; §5; §6.2 sec 11; §8.1; §11 O-I 5; §13; §14 revision history

---

## 2. r1 findings — disposition table

| ID | r1 severity | r2 disposition | Evidence |
|----|-------------|---------------|---------|
| PEER-1 | should-fix | **Resolved.** §3.8 S5 now reads "a Meta Orchestrator session of **any family**" — the "Claude" qualifier is gone. Template 24 halt-catalog carry-forward (§12) will inherit the universalized text. | static-inspection: §3.8 S5 direct read |
| PEER-2 | should-fix | **Resolved.** §4 "Halt authority" row now explicitly names the circuit-breaker (3-round same-tuple limit) and states Meta Orchestrator's own meta-cycle is subject to it. The "User-routing requirement" row now reads "Halt only for stop conditions S1–S7 **plus** circuit-breaker triggers — i.e. 3-round-same-tuple meta-cycle halt — at which point user routing is mandatory." Both enforcement surfaces are now present in the boundary table. | static-inspection: §4 halt-authority and user-routing rows |
| PEER-3 | should-fix | **Resolved.** §3.7 O5 explicitly reads "A **cross-deliverable** scope-lock manifest — i.e. a manifest whose allowlist spans paths owned by ≥2 distinct deliverables. (A single-deliverable scope-lock manifest remains the per-deliverable Orchestrator's artifact per P11; PEER-3.)" §4 "Artifact authoring" row mirrors the distinction. The overlap is eliminated by the parenthetical clarification in O5 and the explicit labeling in §4. | static-inspection: §3.7 O5 and §4 artifact-authoring row |
| PEER-4 | should-fix | **Resolved.** §13 now carries an explicit paths table with exact file paths for every P18 backing artifact, including both D.5 verifier paths (`…-D.5-codex-verifier.md`; `…-D.5-gemini-verifier.md`). `verify-lifecycle-claim.sh` can operate mechanically on these. | static-inspection: §13 table |
| PEER-5 | nit | **Resolved.** §6.2 section 11 ("Final report schema reference") now enumerates 7 Meta-Orchestrator-specific fields verbatim: `meta_cycle_id`, `invocation_trigger_fired`, `spanning_deliverables`, `outputs_produced`, `routing_handoffs`, `circuit_breaker_state`, `release_line_decision`. Phase C author can implement Template 24 section 11 directly from this list. | static-inspection: §6.2 section 11 |
| PEER-6 | nit | **Resolved.** §3.2 now has a promoted normative paragraph ("Family rotation rule (normative, promoted from §3.1 table cell per PEER-6)") with the rule stated in prose, an enforcement mechanism (orchestrator preflight check at Template 24 kickoff time), and a halt-and-re-route consequence. §3.1's `Authored by` cell now cross-references "see family-rotation-rule." | static-inspection: §3.2 family-rotation-rule paragraph |
| PEER-7 | nit | **Resolved.** §2 clusters are now labeled with phase annotations ("Phase C work", "Phase A activity, recorded in §8", "produced across the full lifecycle") and `[ ]` checkboxes are removed from the non-Phase-C clusters. Cluster F is now the tokens.md update (Phase C work); old F is now G (Phase A audit); old G is now H (full-lifecycle backing). The cluster table no longer implies Phase A audit or full-lifecycle artifacts are Phase C implementation tasks. | static-inspection: §2 cluster list |
| M-NA4 (§4 audit) | coherence note | **Resolved.** §3.8 S7 now explicitly reads "any in-session attempt to violate M-NA1 / M-NA2 / M-NA3 / M-NA4 / M-NA5 halts immediately with a self-incident log entry." M-NA4 is in the enforcement set. | static-inspection: §3.8 S7 |

All 8 r1 items (4 should-fix + 3 nits + M-NA4 coherence note): **8 resolved, 0 partially-resolved, 0 not-resolved.**

---

## 3. New findings introduced by r2

### NEW-1 (should-fix): §3.4.1(a) self-check references a `template:` frontmatter key that §6.1 does not define

**Location:** §3.4.1, enforcement point (a); §6.1 frontmatter schema.

**Finding:** §3.4.1(a) specifies: "the session reads back its own template identity from the kickoff document and halts (S7) if the template is not `24-meta-orchestrator-kickoff`." It describes the mechanism as verifying "the kickoff document's frontmatter declares `template: 24-meta-orchestrator-kickoff` (or equivalent path reference)."

§6.1's mandatory frontmatter schema, however, does **not** include a `template:` key. The normative frontmatter block lists: `id`, `version`, `role`, `audience`, `required_tokens`, `optional_tokens`, `depends_on`. There is no `template:` field.

A Phase C author implementing the self-check section in Template 24 is told to check for `template: 24-meta-orchestrator-kickoff` but given a frontmatter schema that carries no such key. The `id:` key (`id: meta-orchestrator-kickoff`) is the closest structural equivalent, but "24-meta-orchestrator-kickoff" differs from "meta-orchestrator-kickoff" as a value. The self-check would pass against `id:` but fail if literally checking for `template:`.

**Impact:** The doctrinal self-check (enforcement point a) is incoherent with the normative schema (§6.1). A Phase C author must either add an undocumented `template:` key to §6.1 or rewrite the self-check to target `id:`. Either resolution is acceptable, but the current state leaves an irreconcilable gap between the enforcement mechanism and the schema it checks. Because §3.4.1 is a normative section and the self-check is one of the three doctrinal ADV-1 mitigations, this is a should-fix rather than a nit.

**Evidence:** static-inspection: §3.4.1(a) vs §6.1 frontmatter block.

**Attack vector:** B-A6 (verifier-gap risk); B-A2 (scope-creep — a broken self-check reduces Template 24's ability to enforce its own authority surface).

---

### NEW-2 (nit): §14 ADV-2 disposition summary ("at manifest commit time") is inconsistent with §3.5.1 body ("before any edit is attempted")

**Location:** §14 ADV-2 entry; §3.5.1 enforcement paragraph.

**Finding:** §14 states the ADV-2 disposition as: "S2 enforcement now happens **at manifest commit time**, not edit time." §3.5.1's enforcement paragraph reads: "MUST check each entry against F-1–F-4 **BEFORE the manifest is committed**. Any forbidden entry triggers S2 + S7 with a self-incident log entry, and the session halts **before any edit is attempted**."

The body text is unambiguous and correct: the check occurs before commit AND before any edit is attempted. The §14 summary phrase "at manifest commit time" could be misread as "as part of the commit step" rather than "as a precondition to the commit." A reader consulting §14 alone might infer a later enforcement point than the body intends.

This is a nit because §3.5.1 body is authoritative and clearly states "before any edit is attempted." §14 is a summary and does not override body text. However, a Phase C author scanning §14 for the ADV-2 fix summary could carry away a subtly weaker mental model of when enforcement fires.

**Evidence:** static-inspection: §14 ADV-2 vs §3.5.1 enforcement paragraph.

**Attack vector:** coherence (§14 summary vs §3.5.1 body); not a B-A* primary attack.

---

### NEW-3 (nit): §6.2 section count ambiguity — "1.1 Template self-check" makes 13 items but §12 implies 12

**Location:** §6.2 section list; §12 ("Halt catalog").

**Finding:** The r2 addition of section "1.1. Template self-check" introduces 13 numbered items in §6.2 (1, 1.1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12). §12 ("Halt catalog") continues to read: "Phase C implementation MUST encode these halts verbatim in Template 24's halt catalog section." The spec describes Template 24 as having sections without explicitly saying "12 mandatory sections," but the section numbering (1–12 with a fractional 1.1) creates structural ambiguity: is 1.1 a subsection of section 1 (Charter) or a top-level section? Template house style (Templates 02, 08, 16) uses flat top-level section numbering; a fractional section is an anomaly that a Phase C author could reasonably implement as a subsection heading within Charter or as a separate top-level section — with different structural results. If 1.1 is a subsection of 1, the template has 12 top-level sections. If 1.1 is treated as a separate section, it has 13.

This is a nit because the content of both Charter and Template self-check is clear regardless of nesting level, and the self-check logic itself is unambiguous. However, Template house-style conformance (§6.1: "follows the existing template house style") depends on consistent structural handling.

**Evidence:** static-inspection: §6.2 section list structure.

**Attack vector:** coherence; implementability.

---

## 4. r2 attack-vector coverage matrix

| Vector | Attacked? | Findings from r2 re-attack | Net posture change from r1 |
|--------|-----------|---------------------------|---------------------------|
| B-A1 paper-distinction | Yes | PEER-6 resolved (rotation rule promoted to normative §3.2). §3.4.1 Template 24 mandate now adds a doctrinal third enforcement layer against the paper-distinction failure shape. No new findings. **Stronger than r1.** | Improved |
| B-A2 scope-creep | Yes | PEER-3 resolved. §3.5.1 F-1..F-4 forbidden-paths constraint now closes the manifest-whitelist loophole (ADV-2). NEW-1 partially weakens the self-check (should-fix). The scope-creep surface is tighter in §3.5.1 but the broken self-check in §3.4.1 leaves a doctrinal gap. **Mostly improved; residual gap at NEW-1.** | Improved with residual |
| B-A3 authority-block | Yes | PEER-1 resolved (S5 universalized). ADV-6 fix (§3.2 M-A1 now forbids Meta Orchestrator from halting sibling Meta Orchestrators) closes the authority-deadlock loop. M-NA4 now in S7. Authority block is internally consistent across §3.2, §3.8 S7, §4. No new findings. **Materially stronger than r1.** | Improved |
| B-A4 layer-fence | Yes | §5 / §5.1 unchanged in r2 in any way that affects the layer-fence honesty finding (r1 was clean here). ADV-5 fix (§5 "is intended to own" → "is the natural owner candidate when") makes the conditional framing more explicit. The "operating assumption" label is still present. Still clean. | Unchanged (clean) |
| B-A5 decision-procedure | Yes | PEER-2 resolved. §4 boundary table now carries circuit-breaker routing. §3.3 T5 tightened with 3-part test (ADV-3) eliminates the self-escalation abuse path. Two new negative worked examples in §3.5 (ADV-4 fix) reduce false-positive risk. §3.6 N6 tracker-routing rule adds precision. Decision procedure is measurably tighter. No new findings on this vector. **Stronger than r1.** | Improved |
| B-A6 verifier-gap | Yes | PEER-4 resolved (§13 explicit paths). §8.1 corrected to honestly describe `verify-frontmatter.sh` coverage limits (ALIGN-2 fix). O-I 5 added. NEW-1 is partly a B-A6 finding: the self-check references a non-existent frontmatter field, which means the self-check cannot function as described. The doctrinal enforcement chain (a)+(b)+(c) is weakened at point (a) until NEW-1 is fixed. **PEER-4 and ALIGN-2 fixes improve coverage; NEW-1 is a should-fix gap.** | Improved with residual |

---

## 5. Verdict

**Approve with watch-items**

The r2 fix-pass cleanly resolves all 8 r1 items (4 should-fix + 3 nits + M-NA4 coherence note). No r1 finding survives into r2 in unresolved or partially-resolved form. The spec's structural architecture — decision procedure (§3.4 Q1/Q2/Q3), authority surface (§3.2 M-A1..M-NA5), boundary table (§4), Template 24 schema (§6), P18 backing inventory (§13) — is sound and the attack vectors B-A1, B-A3, B-A4, B-A5 are stronger or unchanged relative to r1.

One new should-fix (NEW-1) is introduced by the ADV-1 self-check mechanism: §3.4.1(a) directs Phase C to build a self-check against a `template:` frontmatter key that §6.1 does not define. This incoherence must be resolved before Phase C to avoid building a broken self-check into Template 24. The fix is simple (either add `template: 24-meta-orchestrator-kickoff` as an explicit key to §6.1's normative frontmatter schema, OR rewrite §3.4.1(a) to target the existing `id:` key with the value `meta-orchestrator-kickoff`). Either resolution is consistent with the rest of the spec.

Two nits (NEW-2, NEW-3) are low-risk and do not block Phase C implementation: NEW-2 is a §14 summary wording inconsistency with no logic error in the body, and NEW-3 is a section-numbering structural anomaly that a competent Phase C author will resolve in practice.

Rationale for Approve (not Needs Fixes): NEW-1 is real, but the ADV-1 mitigation has two other legs ((b) playbook mandate and (c) P18 backing requirement) that continue to function independently of the broken self-check. The spec's overall anti-paper-distinction and scope-creep defenses are not undone by NEW-1. A Phase C author alerted to NEW-1 can resolve it before authoring Template 24's section 1.1 without revisiting any other part of the spec. Phase C should not start until NEW-1 is resolved.

---

## 6. Notes (round 2)

- Author family is claude-opus; this reviewer is claude-sonnet. Non-self enforced at agent-instance level. No halt conditions triggered during review.
- No inherited assumptions were falsified. Spec document was present and complete.
- The r2 revision correctly re-labels the B.1 adversarial reviewer as gemini and notes the r1 gemini 429 retry event. The tracker entry for `B.1 adversarial (r1)` is marked `failed-capacity`; a separate `meta-orchestrator-role-B.1-gemini-adversarial.md` file exists in the review-board directory per the file listing, which suggests the r2 gemini dispatch completed. The B.3 canonical path is correctly set to `…-B.3-verdict.md` with role `meta-consolidator` / phase `B.3` — consistent with ALIGN-3 fix.
- NEW-1 resolution suggestion for the Phase C author: extend §6.1's frontmatter block with an explicit `template: 24-meta-orchestrator-kickoff` key (making the self-check field unambiguous), OR restate §3.4.1(a) as "the session verifies `id: meta-orchestrator-kickoff` in the frontmatter." The latter avoids adding a non-standard key to the template schema and is consistent with how other templates identify themselves via `id:`.
- The spec does not declare a `watch_item:` (P15 discipline), consistent with pilot-role status and non-user-facing nature. This remains appropriate at r2.
