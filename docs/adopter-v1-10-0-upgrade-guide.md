---
id: adopter-v1-10-0-upgrade-guide
type: reference
status: active
target_release: v1.10.0
date: 2026-05-25
audience: adopters
purpose: client-facing-upgrade-guide
---

# v1.10.0 Upgrade Guide

This guide walks an existing adopter through the v1.10.0 release —
the **Antigravity CLI Migration**. It covers what changes, what
stays the same, how to opt into the new AGY substrate, how to
declare an optional fallback policy, and the rollback knobs.

For the exact intent / receipt / result-field shapes and the full
verifier behavior, read the contract spec:

- [`docs/specs/v1.10.0-agy-fallback-contract-spec.md`](specs/v1.10.0-agy-fallback-contract-spec.md)

For the per-version release history, read
[`CHANGELOG.md`](../CHANGELOG.md).

## Who needs this guide?

- You already run an `llm-dev-framework` adopter install (`v1.7.x`,
  `v1.8.x`, or `v1.9.x`) and you want to know what — if anything —
  v1.10.0 requires from you.
- You want to opt into the new AGY (`agy`) execution substrate for a
  Gemini-family dispatch.
- You want graceful AGY → Gemini failover when AGY is unhealthy or
  missing on a particular host.
- You want to know what the v1.10.0 rollback knobs are and how to
  reach them.

If you are installing the framework for the first time, start with
the [README](../README.md) instead.

## What changes in v1.10.0?

v1.10.0 closes the multi-slice Antigravity CLI Migration workstream
from
[PR #39](https://github.com/ohjonathan/llm-dev-framework/pull/39).
It adds **AGY** as an execution CLI substrate for Gemini-family
dispatch. Google now positions Antigravity CLI (`agy`) as the
preferred Google-family terminal substrate; v1.10.0 makes it usable
inside the framework's existing `family: gemini` dispatch lane,
under an intent-driven opt-in.

Key invariants that did **not** change:

- AGY is not a new review family. There is no `family: agy` and no
  `cli_capability_matrix.agy`.
- AGY and Gemini CLI continue to count as **one** `google`/`gemini`
  provider slot for strict-P3 cardinality. A review board cannot use
  AGY for one role and Gemini CLI for another and claim two distinct
  families.
- Gemini CLI is not removed. The legacy Gemini-direct dispatch path
  is preserved bit-for-bit.
- AGY plugin install, plugin import, skill activation, and hook
  output are still **not** lifecycle evidence.
- All v1.7.x / v1.8.x / v1.9.x manifests, dispatch results, lifecycle
  receipts, and committed fixtures continue to validate unchanged;
  every v1.10.0 schema addition is additive and optional.

## Existing Gemini CLI users: compatibility preserved

If your dispatch intents declare `intent.expected_cli: gemini` (or
omit the field entirely), v1.10.0 does **nothing** to your dispatch
path. Ordinary `--family gemini` dispatches continue to hit Gemini
CLI under the legacy code path, with identical receipts and result
shapes to v1.9.x.

After June 18, 2026, that compatibility guarantee is no longer the
same thing as consumer/free operational viability. Google ended
consumer/free Gemini CLI request serving on that date; new
consumer/free Google-family work should use AGY. Gemini CLI direct
dispatch remains supported by the framework for legacy, enterprise,
paid, and API-key entitled hosts.

To pick up the latest v1.10 patch without changing anything else:

```bash
scripts/llm-dev update --to latest     # resolves to v1.10.3 once published
scripts/llm-dev doctor
```

You can stop here only if your Gemini CLI context is still entitled
to serve requests, or if this upgrade is purely a schema-compatible
intermediate step before moving consumer/free Google-family work to
AGY.

## Opt into AGY for a deliverable

To run a deliverable's Gemini-family dispatch through the AGY
substrate instead of Gemini CLI:

1. Update the dispatch intent to declare the substrate:

   ```yaml
   dispatches:
     - phase: B.1
       role: peer
       family: gemini
       expected_cli: agy
       # ...
   ```

2. Install AGY locally. The framework probes for minimum version
   `1.0.2`; install per Google's Antigravity CLI documentation.

3. Run your normal dispatch flow. You **do not** need to pass
   `--expected-cli agy` on the command line when the intent already
   declares the substrate — the wrapper consults
   `intent.expected_cli` first.

4. Verify the dispatch landed through AGY:

   ```bash
   scripts/llm-dev verify-lifecycle <manifest>
   ```

   The receipt's `execution_cli` field will read `agy`.

## Declare a fallback policy for entitled legacy Gemini hosts

By default, an AGY intent with no fallback policy halts
`expected-cli-unavailable` when AGY is missing or unhealthy — the
same exact-check semantics as v1.9.x for explicit `--expected-cli`
dispatches. If the host's Gemini CLI credentials are still entitled
through a legacy, enterprise, paid, or API-key path, and you want the
wrapper to fall back to Gemini CLI on classified AGY health failures,
declare an `execution_cli_fallback` block on the dispatch intent:

```yaml
dispatches:
  - phase: B.1
    role: peer
    family: gemini
    expected_cli: agy
    execution_cli_fallback:
      allowed: true
      allowed_clis:
        - gemini
      allowed_reason_codes:
        - agy-disabled
        - agy-missing
        - agy-unhealthy
        - agy-flag-drift
        - agy-auth-unobservable
```

When the wrapper falls back, the dispatch result records five
additional fields so the verifier can mechanically distinguish a
policy-authorized fallback from an undeclared mismatch:

- `preferred_execution_cli: agy`
- `fallback_from_execution_cli: agy`
- `fallback_policy_applied: true`
- `fallback_reason_code: <one of the allowed codes>`
- `fallback_reason_detail: "<human-readable detail>"`

The contract is narrow on purpose:

- `allowed_clis` is hard-restricted to `[gemini]`. Other targets
  fail at intent-parse time. After June 18, 2026, this is an
  entitlement-aware legacy fallback, not a consumer/free fallback.
- `allowed_reason_codes` is a closed enum. Unknown codes fail at
  intent-parse time.
- Active `model_restrictions` continue to fail closed under
  fallback. The `intent_model_restrictions` snapshot is keyed on
  intent's `expected_cli` (the preferred CLI), so a forged receipt
  that drops the snapshot or claims a denied model is rejected.

For the full grammar and the verifier behavior, see
[`docs/specs/v1.10.0-agy-fallback-contract-spec.md`](specs/v1.10.0-agy-fallback-contract-spec.md).

## Rollback knobs

| Knob | Effect |
|---|---|
| `--expected-cli gemini` (command line) | One-shot entitled legacy override. Dispatches the current `--family gemini` invocation through Gemini CLI even if the intent declares AGY. The result records override provenance (`expected_cli_override_applied`, `expected_cli`, `intent_expected_cli`) and emits **no** fallback fields. |
| `LLM_DEV_AGY_DISABLE=1` (env var) | Entitled legacy kill switch. When the intent declares an `execution_cli_fallback` policy that permits `agy-disabled`, the wrapper routes to Gemini CLI and records `fallback_reason_code: agy-disabled`. Without a permitting policy, the wrapper halts `expected-cli-unavailable` (legacy F17 behavior preserved). |
| Revert the intent | Set `intent.expected_cli: gemini` (or remove the field) on the affected dispatch only for a legacy/enterprise/paid/API-key Gemini CLI context. The wrapper returns to the legacy Gemini-direct path immediately on the next dispatch. |
| Pin to an earlier framework tag | `scripts/llm-dev update --to v1.9.6` (or any earlier semver tag). The v1.10.0 schema additions are optional, so older framework checkouts continue to validate v1.10.0-era manifests as long as you remove any AGY-specific fields. |

Run `scripts/llm-dev doctor --intent <dispatch-intent.yaml>` to surface
the non-failing `post-cutoff-legacy-gemini-warning` advisory when a
post-cutoff host or intent still points at legacy Gemini CLI.

## Validation commands

Run these against the upgrade to confirm everything is healthy:

```bash
# Adopter wrapper self-check (framework checkout, config, CLI fleet)
scripts/llm-dev doctor

# Manifest-scoped conformance (per deliverable)
scripts/llm-dev verify <manifest-path>

# Lifecycle-receipt verification (per deliverable)
scripts/llm-dev verify-lifecycle <manifest-path>

# Pre-commit / pre-D.6 staging check (per deliverable)
scripts/llm-dev verify-staging --manifest <manifest-path>
```

For framework-bundle maintainers (running checks against the
framework checkout itself rather than an adopter deliverable):

```bash
bash scripts/verify-frontmatter.sh
bash scripts/verify-schema.sh
bash scripts/verify-version-bump.sh
bash scripts/verify-all.sh
```

## Known limitations

- **Strict-P3 not certified for the framework slice.** The v1.10.0
  release ships under `provider_limited_fallback_complete`. A single
  Claude session has only two distinct non-author review families
  (codex, gemini), which cannot satisfy strict-P3's ≥3-family
  cardinality on its own. Strict-P3 certification for **adopter
  deliverables** is unchanged and remains achievable when the
  adopter's CLI fleet provides ≥3 distinct non-author families.
- **F-AUTH deferred.** AGY 1.0.x ships no `auth` subcommand, so the
  framework cannot observe AGY credential state directly. The
  fallback contract treats `agy-auth-unobservable` as a permissible
  reason code, but a proper credential-class probe is deferred until
  AGY 1.1.x ships a real `auth` subcommand. Tracked in the v1.10.0
  retro deferred items.
- **`allowed_clis` is hard-restricted to `[gemini]`.** v1.10.0 does
  not generalize the fallback contract to other CLI pairs. A future
  slice that introduces a second substrate (e.g., another family's
  alternate CLI) must run its own architecture + spec arc rather
  than widening the v1.10.0 contract.
- **AGY plugin / skill / hook activity is non-evidence.** Runtime
  overlays generated for AGY (`scripts/llm-dev generate-overlays
  --target agy`) stamp `evidence_role: none` and
  `strict_p3_evidence: false`. Do not claim them as lifecycle
  evidence.

## Where to go next

- Read [`CHANGELOG.md`](../CHANGELOG.md) for the per-version detail
  on every v1.10.0 slice.
- Read
  [`docs/specs/v1.10.0-agy-fallback-contract-spec.md`](specs/v1.10.0-agy-fallback-contract-spec.md)
  for the exact intent / receipt / result-field grammar.
- Read [`framework.md`](../framework.md) for the numbered doctrine,
  phase state machine, and review-board design.
- Read [`playbook.md`](../playbook.md) for the operator workflow.
- File issues at
  <https://github.com/ohjonathan/llm-dev-framework/issues>.
