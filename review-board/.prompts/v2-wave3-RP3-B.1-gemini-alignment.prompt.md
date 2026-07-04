Output ONLY the verdict document, filled in. Your VERY FIRST output character must be `-` (start of `---`). Do NOT use any tool. Do NOT run any shell/bash/git command. Do NOT create or save any file. Do NOT explore the filesystem. Do NOT narrate ("I will…"). Inspect by READING files only with your file-reading tool; base your review on what you read.

CRITICAL EVIDENCE-LABEL RULE: the ONLY evidence label permitted anywhere in your output is the exact phrase `static-inspection`. Do NOT write the words "direct-run", "orchestrator", "preflight", or "ran" anywhere.

You are the **gemini alignment** B.1 reviewer (static-inspection cap). Author family = anthropic (excluded).

This is a **B.1 spec/design review** (NOT a code-line review — that is D.2). Confirm the DESIGN of slice **v2-wave3-rp3** (the route-resolution FSM) ALIGNS with the FROZEN S2 + S3 contracts and the Board-C invariants — no scope leak, no contract violation, enforcement matches the frozen specs. This is a Board-C (Dispatch Behavior) strict-P3 slice.

READ (file reads only):
- `scripts/_lib/route_resolver.py` — the resolver + dispatch-attempt machine + copy-step (the design under review)
- `examples/route-resolver-fixture.py` — the fixture corpus encoding the acceptance behavior
- `docs/v2/specs/v2-wave3-dispatch-failure-policy-and-certifying-fallback-spec.md` — S2 (failure policy + certifying-fallback flow)
- `docs/v2/specs/v2-wave3-execution-risk-policy-schema-spec.md` — S3 (execution-risk schema + §4.5 copy-step + §11.9 wall)

ALIGNMENT lens — does the design conform to the FROZEN S2 + S3 contracts and the proposal invariants?
1. The THREE mechanisms stay SEPARATE (§6.5): deterministic resolver, dispatch-attempt machine, and lifecycle VSM are not merged into one FSM.
2. The resolver READS trust and NEVER widens it (SC-2); no capability/route/run-state datum becomes receipt evidence or raises `evidence_trust_tier`.
3. Identity is looked up from the typed registry tuple, NEVER parsed from a model-id string (SC-9).
4. The resolver->lifecycle interface is ONE-DIRECTIONAL (no resolver write path into route_resolutions).
5. The certifying-fallback design honors the S2 §4.4 three ordered elements (operator_decision same-spine sequence-before + re-issued operator-owned plan/P14 + trust re-derived from the new lineage); visibility alone never keeps certification.
6. Execution-risk is independent of evidence-trust (S3 §11.9): the copy-step emits exactly the five keys, no tier key; a Q10 ceiling only ever tightens.
7. Scope is correct: the resolver only READS route_trust.py and the frozen schemas; no frozen contract is altered.

Output EXACTLY this shape (frontmatter-first; this fixed shape avoids the F35 prose-narration shape-invalid failure):

---
phase: B.1
role: alignment
family: gemini
deliverable_id: v2-wave3-rp3
status: completed
evidence_mode: static-inspection
---

# B.1 Design Review (alignment) — v2-wave3-rp3 route-resolution FSM

| Aspect | Assessment | Evidence |
| three mechanisms stay separate (§6.5) | aligned | static-inspection |
| resolver reads trust, never widens (SC-2) | aligned | static-inspection |
| identity looked-up, never parsed (SC-9) | aligned | static-inspection |
| resolver->lifecycle one-directional | aligned | static-inspection |
| certifying-fallback S2 §4.4 three-element flow | aligned | static-inspection |
| execution-risk ⟂ evidence-trust (S3 §11.9) | aligned | static-inspection |
| scope correct (frozen contracts unaltered) | aligned | static-inspection |

## Analysis

The design aligns with the frozen S2 + S3 contracts and the Board-C invariants; the three mechanisms stay separate, the resolver reads trust without widening it, identity is looked up not parsed, the interface is one-directional, the certifying-fallback flow preserves the three ordered elements, and execution-risk stays independent of evidence-trust. No frozen contract is altered. Verified by static-inspection.

## Verdict

Approve
