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
stays the same, how to use the AGY substrate, and how to interpret
the issue #198 AGY health classes.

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
- You want to know why Gemini fallback and direct Gemini CLI rollback
  are now refused.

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
- Direct Gemini CLI dispatch is retired for new wrapper dispatches.
  Google-family work runs through AGY or halts with a classified AGY
  health reason.
- AGY plugin install, plugin import, skill activation, and hook
  output are still **not** lifecycle evidence.
- All v1.7.x / v1.8.x / v1.9.x manifests, dispatch results, lifecycle
  receipts, and committed fixtures continue to validate unchanged;
  every v1.10.0 schema addition is additive and optional.

## Existing Gemini CLI users: action required

If your dispatch intents declare `intent.expected_cli: gemini` (or omit the
field entirely), update them to `intent.expected_cli: agy`. The wrapper now
refuses `--expected-cli gemini` and `intent.expected_cli: gemini` instead of
dispatching through the retired Gemini CLI path.

Google ended consumer/free Gemini CLI request serving on June 18, 2026; new
Google-family work should use AGY. Enterprise or paid Gemini CLI entitlement
does not re-enable framework fallback.

To pick up the latest v1.10 patch without changing anything else:

```bash
scripts/llm-dev update --to latest     # resolves to v1.10.3 once published
scripts/llm-dev doctor
```

You can stop here only after your Google-family dispatch intents name
`expected_cli: agy`.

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

2. Install stable AGY `1.1.1` or later. The wrapper uses
   `--print @<canonical-prompt-file>` with detached stdin and refuses older
   or unparseable versions; operators do not supply that argv themselves.

3. Run your normal dispatch flow. You **do not** need to pass
   `--expected-cli agy` on the command line when the intent already
   declares the substrate — the wrapper consults
   `intent.expected_cli` first.

4. Verify the dispatch landed through AGY:

   ```bash
   scripts/llm-dev verify-lifecycle <manifest>
   ```

   The receipt's `execution_cli` field will read `agy`.

## AGY health diagnostics

The wrapper no longer treats every unobservable auth state as broken AGY:

| Health observation | Meaning | Operator action |
|---|---|---|
| `UNOBSERVABLE_NO_STATUS_COMMAND` | AGY help did not advertise a stable `auth status` command. The wrapper did not invoke it. | Continue; do not run auth repair based on this alone. |
| `auth-unavailable` | Captured output is auth/login-shaped. | Re-run `agy auth login`, then retry. |
| `local-listener-blocked` | AGY could not bind its local listener. | Fix sandbox/network listener permissions; do not run auth login for this class. |
| `sandbox-filesystem-denied` | AGY log/crash paths were denied by the sandbox. | Keep wrapper-owned `--log-file` enabled and fix filesystem sandbox permissions. |
| `flag-drift` | AGY help no longer advertises required wrapper flags. | Re-derive the AGY invocation contract before dispatching. |

When AGY advertises `--log-file`, the wrapper passes a capture-owned path under
`review-board/.raw/` and records `agy_log_path` / `agy_log_hash` in the result.

## Retired knobs

| Knob | Effect |
|---|---|
| `--expected-cli gemini` | Refused with `gemini-cli-retired`. |
| `LLM_DEV_AGY_DISABLE=1` | Halts `expected-cli-unavailable`; it does not route to Gemini. |
| `execution_cli_fallback.allowed: true` | Refused at dispatch parse time. |
| `intent.expected_cli: gemini` | Refused; update to `expected_cli: agy`. |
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
- **Auth status may be unobservable.** When AGY does not advertise a
  stable `auth status` command, the framework records
  `UNOBSERVABLE_NO_STATUS_COMMAND` and does not call it. This is not
  an auth failure.
- **Execution fallback is retired.** `execution_cli_fallback.allowed:
  true` is refused. A future alternate substrate must run its own
  architecture + spec arc rather than widening the retired v1.10.0
  fallback contract.
- **AGY plugin / skill / hook activity is non-evidence.** Runtime
  overlays generated for AGY (`scripts/llm-dev generate-overlays
  --target agy`) stamp `evidence_role: none` and
  `strict_p3_evidence: false`. Do not claim them as lifecycle
  evidence.

## Where to go next

- Read [`CHANGELOG.md`](../CHANGELOG.md) for the per-version detail
  on every v1.10.0 slice.
- Read
  [`docs/specs/v1.10.0-agy-google-dispatch-spec.md`](specs/v1.10.0-agy-google-dispatch-spec.md)
  for the current AGY dispatch contract. The fallback-contract spec is
  historical context for old receipts only.
- Read [`framework.md`](../framework.md) for the numbered doctrine,
  phase state machine, and review-board design.
- Read [`playbook.md`](../playbook.md) for the operator workflow.
- File issues at
  <https://github.com/ohjonathan/llm-dev-framework/issues>.
