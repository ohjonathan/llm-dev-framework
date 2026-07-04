# B.1 Design Review (adversarial) — v2-wave3-rp3 route-resolution FSM

You are the **codex adversarial** B.1 reviewer. Author family = anthropic (excluded).

This is a **B.1 spec/design review** (NOT a code-line review — that is D.2). Try to find a DESIGN flaw: a way the design fails to honor the FROZEN S2 + S3 contracts or the Board-C invariants. This is a Board-C (Dispatch Behavior) strict-P3 slice.

DESIGN UNDER REVIEW (route-resolution FSM):
The deterministic route resolver + the dispatch-attempt state machine, shipped as **THREE SEPARATE mechanisms, deliberately NOT merged** (proposal §6.5): (1) the resolver is a deterministic PURE FUNCTION `resolve_routes(...)` — same inputs, same ordering, no state between calls; (2) the dispatch-attempt machine — every attempt terminal (`selected -> submitted -> running` ending in `succeeded | failed | cancelled`), NO `retrying` state, a retry/fallback mints a NEW `attempt_id` with its OWN immutable `route_resolution`; (3) the A/B/C/D/E lifecycle VSM — owned elsewhere; this module has NO import of and NO write path to it. Plus S2 §4.1 five failure policies over the FROZEN L1 event vocabulary, the S2 writer-side dispatch-chain spine rule, S2 §4.2 watchdog, S2 §4.4 certifying-fallback, S2 §4.5 Q10, and the S3 §4.5 copy-step.

FROZEN CONTRACTS (must not be altered): S2 `docs/v2/specs/v2-wave3-dispatch-failure-policy-and-certifying-fallback-spec.md`; S3 `docs/v2/specs/v2-wave3-execution-risk-policy-schema-spec.md`. Frozen libs the resolver only READS: `scripts/_lib/route_trust.py`, `manifest/route-profile.schema.yaml`, `manifest/run-state.schema.yaml`.

SPARINGLY-READ FILE LIST (read these first; other files remain accessible via grep — you MAY run shell/git/python):
- `scripts/_lib/route_resolver.py` — the design under review (resolver + attempt machine + copy-step)
- `examples/route-resolver-fixture.py` — the fixture corpus that encodes the acceptance behavior
- `docs/v2/specs/v2-wave3-dispatch-failure-policy-and-certifying-fallback-spec.md` — S2 (§4.4/§4.5/§6 the sharp edges)
- `docs/v2/specs/v2-wave3-execution-risk-policy-schema-spec.md` — S3 (§4.5 copy-step, §11.9 wall)

PRE-DECLARED FAILURE CATEGORIES the board wants audited (produce a row per category, even if "no issue surfaced"):
1. **Merged-mechanism** — any place the design lets the deterministic resolver, the dispatch-attempt machine, or the lifecycle VSM bleed into one FSM (a `retrying` state, an attempt re-submission, an import of the lifecycle layer). A merge is a `spec-defect` vs §6.5.
2. **Trust widening (SC-2)** — any design path where a capability record / route profile / run-state datum becomes receipt evidence or RAISES `evidence_trust_tier`; any place the resolver derives its OWN tier instead of reading `route_trust`.
3. **Identity parsing (SC-9)** — any design that would parse family/provider from a model-id string rather than looking identity up from the typed registry tuple.
4. **Certifying-fallback bypass (S2 §4.4)** — a fallback crossing family/provider/tier WITHOUT an `operator_decision` on the SAME `dispatch_id` spine sequence-before the replacement; a decision on the WRONG dispatch_id treated as governing (the fixture case `wrong-dispatch-id`); an AI/orchestrator-authored cross-family pin with no governing decision (P14); trust carried over from the failed route. Confirm `run_event_log` visibility alone never keeps certification.
5. **Execution-risk wall (S3 §11.9) + one-directionality** — any design where execution-risk feeds evidence-trust or vice-versa; a Q10 ceiling that WIDENS rather than only tightens; a tier key leaking into `execution_policy`; ANY resolver write path into `route_resolutions` (the interface must be one-directional — a lifecycle write is rejected by the verifier, not by convention).

Do NOT re-review code style; focus on design soundness vs the frozen specs. A design blocker should name the spec clause it violates and a concrete input/scenario that reaches it (cite a short fixture case name like `wrong-dispatch-id`, not a long file+line-range token).

VERDICT SHAPE (frontmatter-first; this exact shape avoids the F35 prose-narration shape-invalid failure): Begin your output with YAML frontmatter (phase: B.1, role: adversarial, family: codex, deliverable_id: v2-wave3-rp3, status: completed), then a single H1 title, then a findings table (one row per pre-declared failure category with Description / Location / Result), then a `## Verdict` heading whose FIRST non-blank line is exactly one bare word — `Approve` (or `Request changes` if the design has a real blocker). Use `Approve` if the design soundly realizes both frozen specs and the Board-C invariants.
