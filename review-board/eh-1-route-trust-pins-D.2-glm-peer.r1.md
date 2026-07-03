---
phase: D.2
role: peer
family: glm
deliverable_id: eh-1-route-trust-pins
status: completed
---

# EH-1 Peer Review - D.2 Fixture Code

## Findings

**Pin accuracy** — Every assertion traces to a specific line in `route_trust.py`:
- Closed enums (`EVIDENCE_TRUST_TIERS`, `STRICT_P3_ELIGIBLE_TRUST_TIERS`) mirror source lines 19–25 exactly.
- `route_metadata_token` cases map to the four exit branches of the function (blank→""; non-str→None; upper/regex-fail→None; valid→token).
- All six `derive_route_trust_tier` first-party-native lineages (anthropic/claude, google/agy, google/gemini, openai/codex, openai/gpt-via-codex, empty-wire native) match the provider_class/stem/cli gates at lines 118–123. Header explicitly states "CURRENT behavior read from source (2026-07-01)"; no aspirational pins observed.

**Fail-closed negative coverage** — both required flavors present:
- *Router / self-asserted-derived*: router_substrate, serving mismatch, non-native wire, CLI mismatch, uppercase serving token, GLM-via-opencode, unknown provider class (7 cases) — all collapse to `self-asserted-router`.
- *Overstated stored tier*: `first-party-native` over a router route flagged via "overstates verifier-derived" problem; `attested-third-party` without a claim downgrades and carries the S1 problem string; unknown profile id also downgrades. The `effective != "first-party-native" or problems` dual-check correctly tolerates either rejection signal.

**Attestation handoff** — Meaningful, not shallow:
- Existence-of-callable checks (`rt._ra.validate_attestation_record`, `rt._pe.norm_equivalence_class`) pin the dynamic-load wiring (lines 53, 72) that `verify_route_trust_tier` actually invokes at lines 106 and 221.
- `attested_bad_claim` exercises `validate_attestation_record` end-to-end through the S6a handoff, not just import resolution.

**Fixture registration** — Present at `verify-all.sh:1521-1529` with header echo, `python3` invocation, and `failed+=()` on nonzero. The script only exits 0/1 (no exit-2 skip path expected), so the simplified gate is correct.

**Module-level trust** — No STOP/escalate. `_load_provider_equivalence` / `_load_route_attestation` use `Path(__file__).with_name(...)` restricted to the sibling `_lib/` directory and `sys.exit` refuse-to-import when missing (fail-closed at import). `importlib.util.spec_from_file_location` is namespaced under `_llmdev_lib_route_trust_*`; no path-injection surface.

Minor (non-blocking): `honest_self` doesn't explicitly assert that a stored `self-asserted-router` cannot promote above a derived `first-party-native`, but the case it pins has derived=self-asserted-router already, so the no-promotion invariant is implied and not a strict-P3 surface gap.

## Verdict

Approve
