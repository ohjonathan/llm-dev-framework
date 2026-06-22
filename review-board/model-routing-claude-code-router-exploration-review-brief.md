# S5 Claude Code Router Exploration Review Brief

## Scope

Review the S5 Claude Code Router exploration on branch
`codex/claude-code-router-exploration`.

This slice closes CMN-1 by defining `router_substrate` as optional lower-trust
receipt metadata. It is exploratory, recommendation-only, and
`self-asserted-router` evidence. It does not promote Claude Code Router,
generic Anthropic-compatible endpoints, or router-mediated Claude Code to
strict-P3 eligibility.

## Files To Inspect

- `scripts/_lib/route_trust.py`
- `scripts/verify-family-dispatch.sh`
- `scripts/verify-lifecycle.sh`
- `manifest/lifecycle-receipt-inventory.schema.yaml`
- `manifest/deliverable-manifest.schema.yaml`
- `examples/model-routing-claude-code-router-fixture.py`
- `examples/model-routing-claude-code-router-live-probe.py`
- `docs/model-routing-and-tooling-abstraction-proposal.md`
- `docs/trackers/model-routing-and-tooling-abstraction.md`

## Implementation Contract

The only implemented S5 route shape is:

```yaml
family: glm
expected_provider: glm
expected_cli: claude
serving_provider: zai
execution_cli: claude
router_substrate: claude-code-router
wire_protocol: anthropic-compatible
evidence_trust_tier: self-asserted-router
advisory_only: true
advisory_mode: route
```

`router_substrate` is metadata only. It must not affect provider equivalence,
strict-P3 cardinality, executable allowlists, model restrictions, or default
routing. Any non-empty `router_substrate` must prevent `first-party-native`
trust derivation unless S6 later defines an independent attestation mechanism.

Claude Code Router must never be accepted as `family: claude-code-router`.
Router-mediated Claude Code must not inherit Anthropic/Claude first-party-native
trust merely because `execution_cli: claude` or `wire_protocol:
anthropic-compatible` appears in the receipt.

Raw `ANTHROPIC_BASE_URL`, proxy/router endpoints, API keys, bearer tokens,
stderr, raw transcript, prompt, config, or artifact leaks must fail redaction
checks. The optional probe may report only coarse/redacted presence signals and
must skip cleanly when CCR is unavailable.

## Required Challenges

- Is `router_substrate` the right field, or should S6 consider a different
  executable-substrate model?
- Could CCR be better modeled later as `execution_cli: claude-code-router`, and
  what proof would be needed before that is safe?
- Can router-mediated Claude Code accidentally launder model family, serving
  provider, execution CLI, or strict-P3 cardinality?
- Can an Anthropic-compatible endpoint masquerade as first-party Anthropic?
- Does `router_substrate` reliably clamp trust below `first-party-native`?
- Do redaction checks catch raw `ANTHROPIC_BASE_URL`, secret-bearing endpoint
  URLs, bearer tokens, prompt/raw/stderr/artifact leaks, and coarse endpoint
  audit gaps?
- Does S5 leave enough information for S6 to design an independent attestation
  mechanism later?

## Validation Expected Before Board Dispatch

Implementation should run:

- `git diff --check`
- `bash -n scripts/dispatch-family-review.sh`
- `bash -n scripts/verify-family-dispatch.sh`
- `bash scripts/verify-frontmatter.sh`
- `bash scripts/verify-portability.sh`
- `python3 examples/model-routing-claude-code-router-fixture.py`
- `python3 examples/model-routing-claude-code-router-live-probe.py`
- `python3 examples/model-routing-opencode-fixture.py`
- `python3 examples/model-routing-redaction-fixture.py`
- `python3 examples/model-routing-contract-gates-fixture.py`
- `bash scripts/verify-all.sh`

Reviewers may use static inspection only. Do not treat this list as direct-run
reviewer evidence unless you rerun commands yourself.
