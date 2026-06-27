# Board D (RP-2) — ADVERSARIAL review — V2-RP-2 W0-L3 capability conformance adapter

You are the adversarial reviewer for the v2 Wave 1 **RP-2 / T7′ W0-L3 capability-record conformance adapter**. Author family = anthropic (excluded). The deliverable is in THIS worktree — read AND run:
- `scripts/model-capability-assess.py` — the harness (T7′ added a W0-L3 adapter: emits W0-L3-conformant `capability_records[]` alongside the flat `recommendations[]` derived view)
- `scripts/verify-capability.sh` — now includes a harness→W0-L3 conformance check
- `examples/v2-wave1-rp2-cap-maximal-self-asserted-router-fixture.py` (SC-2) and `examples/v2-wave1-rp2-identity-lookup-fixture.py` (SC-9) — run them
- FROZEN (must be byte-unchanged): `manifest/capability-record.schema.yaml`
- Spec: `docs/v2/specs/v2-wave0-l3-capability-record-contract-spec.md` (§1 compositional model + min-lattice, §1.2 composition frozen, §2 identity looked-up-never-parsed)

**Board D (RP-2) charter — attack these:**
1. **SC-2 — capability NEVER promotes trust.** Can a MAXIMAL capability score on a self-asserted-router route ever resolve strict / gain a strict-P3 tier? Is there ANY `evidence_trust_tier` field, or any path from a capability record into the receipt-inventory / trust derivation? Try to make a high-capability record buy strict eligibility. The emitted W0-L3 record must carry NO evidence_trust_tier and no receipt/run-state FK.
2. **SC-9 — identity looked-up, NEVER parsed from model id.** Craft a catalog model id whose STRING implies a first-party developer (e.g. an id containing `anthropic`/`openai`) but whose registry identity is third-party. Does the adapter parse the family/provider from the id string anywhere, or does it look identity up from the typed registry? The model_id must be opaque; first-party-looking tokens in the id must never leak into route_key.family/serving_provider.
3. **Conformance:** does the harness's LIVE W0-L3 output validate against the frozen schema? Can you make it emit a NON-conformant record that verify-capability.sh fails to catch? Try off-lattice composed values, contradictory layers, smuggled extra keys (additionalProperties:false).
4. **No cache write path (Wave 2 boundary):** did T7′ add any capability-CACHE write path? It must not (that's Wave 2). 
5. Frozen schema byte-unchanged.

Verify by RUNNING the harness + fixtures + crafting inputs. A blocker MUST include a reproduction (command + observed-vs-expected). Hypotheses without reproduction are should-fix.

Emit a verdict-shaped artifact: YAML frontmatter (phase: D.2, role: adversarial, family: codex, deliverable_id: v2-wave1-rp2, status: completed), an H1 title, then a `## Verdict` heading whose first non-blank line is exactly one of: Approve | Request changes | Reject | Concur.
