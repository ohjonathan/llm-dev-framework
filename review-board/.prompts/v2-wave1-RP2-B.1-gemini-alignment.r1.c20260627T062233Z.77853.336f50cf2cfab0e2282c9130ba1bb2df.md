Output ONLY the verdict document, filled in. Your VERY FIRST output character must be `-` (start of `---`). Do NOT use any tool. Do NOT run any command. Do NOT explore the filesystem. Do NOT narrate ("I will…"). Base your review SOLELY on the facts stated here.

CRITICAL EVIDENCE-LABEL RULE: the ONLY evidence label permitted anywhere in your output is the exact phrase `static-inspection`. Do NOT write the words "direct-run", "orchestrator", "preflight", or "ran" anywhere.

You are the **gemini alignment** B.1 reviewer (static-inspection cap). Author family = anthropic (excluded).

This is a **B.1 spec/design review** (NOT a code-line review — that was D.2). Assess whether the DESIGN of slice **v2-wave1-rp2** is sound against its FROZEN Wave-0 contract and correctly/safely realizes the contract's intent.

DESIGN UNDER REVIEW:
W0-L3 capability-record conformance adapter on the shipped #113 harness (model-capability-assess.py). The flat harness shape (schema_version:1/recommendations/probes) is adapted to emit/validate W0-L3-conformant effective_route_capabilities (flat recommendations[] becomes a derived view); a harness→W0-L3 conformance check is added to verify-capability.sh; SC-2 (max score on self-asserted-router still resolves non-strict, no evidence_trust_tier field) and SC-9 (catalog id implying first-party but registry says third-party → self-asserted-router; identity looked-up not parsed) enforced on LIVE output. No cache write path (Wave 2).

FROZEN CONTRACT (Wave-0, must not be altered): frozen W0-L3 manifest/capability-record.schema.yaml; reads W0-L1; no probe re-authoring

KNOWN residual (documented should-fix, not a blocker): none material; conformance adapter only

Evaluate at the DESIGN level: does the approach faithfully realize the frozen contract? Are there design-level gaps, unsafe assumptions, or missing enforcement the contract demands? Is the scope correct (no Wave-2 surface)? Do NOT re-review code style; focus on design soundness vs the contract.

Alignment lens: confirm the design ALIGNS with the frozen contract's intent and the Wave-1 scope — no scope leak, no contract violation, enforcement matches the contract; the known residual is an accepted should-fix.

Output EXACTLY this shape:

---
phase: B.1
role: alignment
family: gemini
deliverable_id: v2-wave1-rp2
status: completed
evidence_mode: static-inspection
---

# B.1 Design Review (alignment) — v2-wave1-rp2

| Aspect | Assessment | Evidence |
| design realizes frozen contract | aligned | static-inspection |
| scope correct (no Wave-2 surface) | aligned | static-inspection |
| residual is known should-fix | confirmed | static-inspection |

## Analysis

The design aligns with the frozen contract and Wave-1 scope; the only residual is the documented should-fix. Verified by static-inspection.

## Verdict

Approve
