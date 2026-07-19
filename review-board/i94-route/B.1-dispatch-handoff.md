# i94-route — Board-C review handoff (B.1)

**Slice:** `i94-route` (Move 6, slice 1 of 7) — #94 route-state carryover half.
**Board:** C (runtime/verifier). **Author family:** Claude/Anthropic — **excluded from every certifying seat.**
**Branch:** `claude/i94-route`. **Base:** `origin/main` `1186e116d605668bada9887177df79aaa013dae6`.
**Reviewed head:** the `claude/i94-route` tip recorded in the draft PR.

## What to review (the transmitted packet)

- Spec: `docs/specs/i94-route-spec.md`
- Slice manifest (scope-lock + **sibling-object hardening register** + **Phase-C refinement section**): `manifests/i94-route.yaml`
- Production diff: `scripts/dispatch-family-review.sh`, `scripts/verify-family-dispatch.sh`, `scripts/verify-all.sh`
- Fixture (15 acceptance points + mutation): `examples/i94-route-fixture.sh`
- Tracker/log: `docs/trackers/i94-route.md`, `docs/logs/2026-07-18_i94-route.md`

## Frozen scope (do not expand)

Only the route-state carryover. The Wave-2 template-only #94 work (PR #146) is **not** reopened.
Frozen inputs: both `manifest/*.schema.yaml`, the W0-L4 hash recipe, `strict_p3_core`,
route-trust derivation, resolver selection/ranking, historical receipts, Template 02/24.

## Adversarial focus (what a reviewer should try to break)

1. Can a malformed `route_resolution_sha256` reach the provider, or produce a result/receipt? (must fail closed, exit 64, pre-provider)
2. Does any result writer — including the timeout/failure writer in `opencode_fail_closed_if_unstable()` — drop or alter the binding?
3. Is the `sha256:` prefix ever stripped/normalized on the receipt copy? (must be verbatim)
4. Can presence of the hash flip a failed dispatch to success, loosen a receipt-append predicate, or create a receipt where the gate withholds one?
5. Does the field influence `strict_p3_core`, cardinality, evidence trust tier, route-trust, certification, or capability scoring? (must not)
6. Is the W0-L4 resolution check truly read-only, never a false "resolved", and never a mandatory store dependency for legacy verification?
7. Is the binding ever established via `run_id` string equality instead of content hash?

## Roster (non-author certifying seats) + route feasibility

| seat | family | route | countability |
|---|---|---|---|
| peer/adversarial | codex (OpenAI/GPT) | Codex CLI | gated on route probe at dispatch time |
| alignment/peer | gemini (Google) | AGY | gated on approved AGY route + version at dispatch time |
| adversarial/alignment | glm (NeuralWatt) | OpenCode | countable only when route + attestation satisfy the current verifier |

Run `scripts/review-seats.sh --manifest manifests/i94-route.yaml` and the route feasibility
probes before author selection and before each certifying board. Preserve truthful route
failures; never silently substitute families/providers/trust tiers.

## External-transmission boundary

Dispatching this packet to the non-author model providers transmits private repository
content externally. That transmission is **held** pending one combined maintainer
authorization naming the recipients (Codex/OpenAI, Gemini/Google-via-AGY,
GLM/NeuralWatt-via-OpenCode). No external reviewer is dispatched before that grant.
