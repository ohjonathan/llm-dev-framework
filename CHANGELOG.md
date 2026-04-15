# Changelog

All notable changes to the `llm-dev-v1` framework bundle are documented here.
Versioning is bundle-scoped (`llm-dev-vMAJOR.MINOR.PATCH`).

## v1.0.0 — Unreleased (pending focused re-review)

Initial extraction, revised against the LLM review board's v1.0.0
verdict (7 blockers + 11 should-fix). Derived from an internal
four-phase playbook and a multi-model orchestration report. Contains:

- `framework.md` with 12 numbered doctrine principles (P3 strict ≥3
  non-author families; no degraded modes).
- 16 meta-prompt templates covering orchestrator, worker contract,
  phase dispatch, three-lens review board (§9.3-shaped scaffolding),
  meta-consolidation, final-approval gate, retrospective, incident
  postmortem, infra bootstrap, continuation, spec author,
  implementation author, fix-summary author, and verifier.
- `tokens.md` with a normative Grammar section (no pseudo-computed
  tokens, frontmatter-coverage invariant, optional/list rendering
  rules).
- `manifest/deliverable-manifest.schema.yaml` with phase_id and
  role_label enums, expectation grammar, canonical/family verdict path
  split, category-based gate minimums.
- `manifest/example-manifest.yaml` validates against the schema;
  4-family configuration satisfies strict P3.
- `manifest/generator-spec.md` with 14 invariants, each mapped to a
  `scripts/verify-*.sh` script.
- `scripts/verify-all.sh` conformance suite: schema, tokens,
  frontmatter, P3, gate-categories, portability.
- `examples/walkthrough-mini-deliverable.md` dogfoods the bundle
  end-to-end with 4 families and strict P3.
- `PROVENANCE.md` distinguishes normative from non-normative files;
  `review-board/` and `docs/v1-build-plan.md` are provenance only.

Breaking changes to any template contract or to the manifest schema
will bump the major version and move the bundle to `llm-dev-v2/`.
