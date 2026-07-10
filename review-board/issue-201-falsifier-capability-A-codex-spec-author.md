---
id: issue-201-falsifier-capability-A-codex-spec-author
deliverable_id: issue-201-falsifier-capability
phase: A
role: spec-author
family: codex
status: completed
spec_path: docs/v2/specs/issue-201-falsifier-capability-spec.md
---

# Phase A Spec Artifact — Issue #201 Falsifier Capability

The spec of record is [the Issue #201 falsifier capability spec](../docs/v2/specs/issue-201-falsifier-capability-spec.md). It defines the three isolated synthetic probes, exact 100-point rubric, advisory-only recommendation surface, and no-promotion boundary.

## Scope and exclusions

Phase C may modify only the assessor, deterministic fixture, the shared #199 authority helper, its corpus consumer, the Issue #201 manifest/spec/trackers, and lifecycle artifacts. It must not modify route-profile/capability-record schemas, trust derivation, dispatch wrappers, receipt rules, review cardinality, D.5, or D.6 authority.

## Test strategy

The deterministic fixture must cover every seeded/control angle, discovery/reproduction/control/authority failures, cost and latency thresholds, full/degraded/unavailable diversity selection, deterministic ties, and YAML/capability-record exclusion. Existing capability trust-wall and #199 falsification corpus checks remain required.

## Lifecycle constraints

`codex` authors and consolidates. The only external review families are GPT through a native `gpt-*` Codex route, Gemini through AGY, and attested GLM through OpenCode/Neuralwatt. Claude, Qwen, and self-asserted substitute routes are excluded. Advisory falsification is non-authoritative and uses both bootstrap and post-board artifacts.

## A.5 self-review

- Scope is bounded by `manifest/issue-201-falsifier-capability.yaml`.
- The interface and acceptance checks are specified in the linked spec.
- The three routes are deliberately distinct and no-Claude.
- The authority-boundary helper is shared with #199 rather than copied.
- No unresolved design question remains before B.1.
