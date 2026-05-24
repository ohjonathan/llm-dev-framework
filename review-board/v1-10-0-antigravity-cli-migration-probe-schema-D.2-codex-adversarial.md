---
id: v1-10-0-antigravity-cli-migration-probe-schema-D.2-codex-adversarial
deliverable_id: v1-10-0-antigravity-cli-migration-probe-schema
phase: D.2
role: adversarial
family: codex
author_family: claude
status: blocked
provider_limited_fallback: true
blocker_reason: single-session-strict-p3-dispatch-unavailable
captured_at: 2026-05-24T15:32:53Z
---

# D.2 Adversarial Review — v1-10-0-antigravity-cli-migration-probe-schema (codex adversarial) — BLOCKED

**Status:** `blocked` under provider-limited fallback. Sibling of the
codex peer + codex alignment stubs; closure requires the same
maintainer multi-CLI dispatch.

## What this artifact represents

A canonical placeholder for the codex adversarial-lens review of the
Slice 1 implementation surface. Adversarial focuses on:

- whether the `propertyNames` constraint actually blocks
  `cli_capability_matrix.agy` under the installed `check-jsonschema`
  version (negative-case verification);
- whether the AGY fixture-provenance loop's email-leak guard is
  evadable (e.g., by URL-encoded `@` or unicode look-alikes);
- whether the probe's `auth state` check is meaningful when AGY
  exposes only a presence signal (not a class) under non-interactive
  flags;
- whether the schema additive branch could break a downstream
  generator-spec consumer that expects `cli_capability_matrix.*` to
  carry only the v1.9.6 property set.

## Deferred review prompt

When the maintainer dispatches this review, the canonical prompt
target is `D.2-codex-adversarial` with the same artifact-under-review
list as the peer stub, plus the adversarial probes above.

## Maintainer follow-up

```bash
bash scripts/dispatch-family-review.sh \
  --deliverable v1-10-0-antigravity-cli-migration-probe-schema \
  --phase D.2 \
  --role adversarial \
  --family codex
```

## Strict-P3 closure pathway

See
[D.6 orchestrator gate](v1-10-0-antigravity-cli-migration-probe-schema-D.6-orchestrator-gate.md).
