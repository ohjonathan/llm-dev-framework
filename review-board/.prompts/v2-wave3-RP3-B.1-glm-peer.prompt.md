# B.1 Design Review (peer) — v2-wave3-rp3 route-resolution FSM

You are the **glm peer** B.1 reviewer. Author family = anthropic (excluded).

This is a **B.1 spec/design review** (NOT a code-line review — that is D.2). Assess whether the DESIGN of slice **v2-wave3-rp3** is sound against the FROZEN S2 + S3 contracts and correctly/safely realizes their intent. This is a Board-C (Dispatch Behavior) strict-P3 slice.

DESIGN UNDER REVIEW (route-resolution FSM):
The deterministic route resolver + the dispatch-attempt state machine, shipped as **THREE SEPARATE mechanisms, deliberately NOT merged** (proposal §6.5): (1) the resolver is a deterministic PURE FUNCTION `resolve_routes(route_plan, catalog, policy, *, now)` — same inputs, same ordering, no state between calls; (2) the dispatch-attempt machine — every attempt is terminal (`selected -> submitted -> running` ending in `succeeded | failed | cancelled`), NO `retrying` state, a retry/fallback mints a NEW `attempt_id` with its OWN immutable `route_resolution`; (3) the A/B/C/D/E lifecycle VSM — owned elsewhere, and this module has NO import of and NO write path to it.

The slice also implements: S2 §4.1 five first-shipping failure policies over the FROZEN L1 event vocabulary (no new event types); the S2 writer-side dispatch-chain spine rule (a chain-participating `retry_scheduled`/`fallback_selected` must carry both `dispatch_id` and `attempt_id`); S2 §4.2 watchdog (`estimated_duration` is advisory operator-local input, NOT a run-state field; a timeout is `attempt_failed(reason=timeout)`); S2 §4.4 certifying-fallback (HALT-first, three ordered elements); S2 §4.5 Q10 (a stale/drifted profile TIGHTENS the recommendation ceiling to a conservative default, never makes the route unselectable); S3 §4.5 config->snapshot copy-step AC-CP-1..4 (copy the APPLIED post-Layer-2-clamp execution_risk into `route_resolutions.execution_policy`, exactly five keys, no tier key).

FROZEN CONTRACTS (must not be altered): `docs/v2/specs/v2-wave3-dispatch-failure-policy-and-certifying-fallback-spec.md` (S2) and `docs/v2/specs/v2-wave3-execution-risk-policy-schema-spec.md` (S3). Frozen framework libs the resolver only READS: `scripts/_lib/route_trust.py`, `manifest/route-profile.schema.yaml`, `manifest/run-state.schema.yaml`.

READ these files in this worktree (you MAY run shell/git/python to explore and exercise them):
- `scripts/_lib/route_resolver.py` — the resolver + dispatch-attempt machine + copy-step
- `scripts/verify-route-resolver.sh` — the Board-C acceptance verifier
- `examples/route-resolver-fixture.py` — the executable fixture corpus (S2 §6 negatives, S3 walls, RP-3 one-directionality, Falsifier-B, copy-step positives)
- `.llm-dev/routes.yaml`, `examples/route-profile-fixtures/valid-clamp-scope-3-of-5.yaml` — the conservative template + the 3-of-5 clamp-scope positive
- the two frozen specs above (S2, S3)

BOARD-C DESIGN DIMENSIONS to weigh (design-vs-spec at DESIGN altitude):
1. The THREE mechanisms stay SEPARATE (§6.5) — merging any two into one FSM is a design defect.
2. The resolver READS trust and NEVER widens it (SC-2): it calls `derive_route_trust_tier(...)` and annotates each candidate; it never raises a tier or turns a capability/route/run-state datum into receipt evidence.
3. Identity is looked up from the typed registry tuple, NEVER parsed from a model-id string (SC-9); the `model_id` is opaque.
4. The resolver->lifecycle interface is ONE-DIRECTIONAL — the resolver has no write path into `route_resolutions`; the lifecycle consumes an immutable resolution.
5. Certifying-fallback obeys the S2 three-element flow: an `operator_decision` on the SAME `dispatch_id` spine, sequence-BEFORE the replacement attempt; a re-issued operator-owned board plan / P14; trust re-derived from the new attempt's OWN lineage. `run_event_log` visibility ALONE never keeps certification.
6. Execution-risk is independent of evidence-trust (S3 §11.9): the copy-step reads execution_risk config only, emits exactly the five keys, no tier key; a Q10 ceiling only ever TIGHTENS.
7. Q10 correctness: a stale profile tightens the ceiling but keeps the route SELECTABLE; only a genuine hard block (harness-blocked family/provider -> v1.8) drops a candidate.

Evaluate at the DESIGN level: does the approach faithfully realize the two frozen specs and the Board-C invariants? Are there design-level gaps, unsafe assumptions, muddled responsibilities between the three mechanisms, or missing enforcement the contracts demand? Do NOT re-review code style; focus on design soundness vs the frozen specs.

Peer lens: as an engineering peer, is this design a sound, complete realization of the frozen S2 + S3 contracts and the Board-C invariants — would you approve this design approach?

VERDICT SHAPE (frontmatter-first; this exact shape avoids the F35 prose-narration shape-invalid failure): Begin your output with YAML frontmatter (phase: B.1, role: peer, family: glm, deliverable_id: v2-wave3-rp3, status: completed), then a single H1 title, then a brief assessment table (one row per Board-C dimension above with an Approve/Concern note), then a `## Verdict` heading whose FIRST non-blank line is exactly one bare word — `Approve` (or `Request changes` if the design has a real blocker). Enumerate any findings as numbered items under the verdict. Use `Approve` if the design soundly realizes both frozen specs and the Board-C invariants.

CRITICAL OUTPUT-FORMAT RULES (a prior attempt failed the shape gate — comply exactly):
1. The VERY FIRST characters of your entire response MUST be the three-dash line `---` that opens the YAML frontmatter. Do NOT emit ANY narration, preamble, "I'll read...", "Let me...", or "Here is my review" text before it. Do your reading/analysis silently and emit only the final artifact.
2. Do NOT wrap the frontmatter (or the whole artifact) in a ```yaml, ```markdown, or any other code fence. The frontmatter is delimited ONLY by the opening and closing `---` lines — no backticks anywhere around it.
