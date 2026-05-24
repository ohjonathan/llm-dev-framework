---
id: v1-10-0-antigravity-cli-migration-dispatch-verifier-D.2-codex-adversarial
deliverable_id: v1-10-0-antigravity-cli-migration-dispatch-verifier
phase: D.2
role: adversarial
family: codex
author_family: claude
status: blocked
provider_limited_fallback: true
blocker_reason: single-session-strict-p3-dispatch-unavailable
captured_at: 2026-05-24T18:00:00Z
---

# D.2 Adversarial Review — v1-10-0-antigravity-cli-migration-dispatch-verifier (codex adversarial) — BLOCKED

**Status:** `blocked` under provider-limited fallback. The Slice 2
implementation session is a single Claude session; a genuine codex
adversarial-lens review dispatch is not possible without the
operator driving a separate codex CLI session.

## What this artifact represents

A canonical placeholder for the codex adversarial-lens review of
the Slice 2 implementation. The adversarial lens probes for:

- bypass paths: can a result entry with `family: agy` slip past the
  rejection guard via casing tricks (`Agy`, `AGY`)? does the
  predicate accept a forged stem when intent and result coincide
  but the realpath stem is something else (e.g., symlink-laundered
  `agy → bash`)?
- substrate confusion: can `--family codex --expected-cli agy`
  produce a passing receipt? (Wrapper allowlist refuses; verify the
  verifier also refuses.)
- restriction-evasion: can a receipt with active restrictions and
  `credential_class: unknown` find a path to "pass" via
  `credential_class: ""` (empty) or alternate spellings (`Unknown`,
  `UNKNOWN`)?
- DC-19 bypass: can the verdict-shape gate be tricked by submitting
  a normalized stdout that is verdict-shaped but bound to a raw
  stdout that is not (path/hash drift)?
- kill-switch bypass: does setting `LLM_DEV_AGY_DISABLE=true` /
  `=yes` / `=0` correctly force the AGY-targeted dispatch to halt?
  (Slice 2's check is "non-empty"; verify alignment.)

## Deferred review prompt

```
deliverable_id: v1-10-0-antigravity-cli-migration-dispatch-verifier
phase: D.2
role: adversarial
family: codex
adversarial_lens_focus:
  - family: agy casing/whitespace bypass attempts
  - substrate confusion (--family codex --expected-cli agy etc.)
  - credential_class alternate-spelling evasion
  - DC-19 raw-vs-normalized path/hash binding integrity
  - LLM_DEV_AGY_DISABLE non-empty interpretation edge cases
  - ALLOW_RE regression: does the agy stem widening break any
    pre-Slice-2 dispatch?
```

## Maintainer follow-up

```bash
bash scripts/dispatch-family-review.sh \
  --deliverable v1-10-0-antigravity-cli-migration-dispatch-verifier \
  --phase D.2 \
  --role adversarial \
  --family codex
```

When the dispatch lands, replace this stub with the verdict-shaped
artifact.

## Strict-P3 closure pathway

See
[D.6 orchestrator gate](v1-10-0-antigravity-cli-migration-dispatch-verifier-D.6-orchestrator-gate.md).
