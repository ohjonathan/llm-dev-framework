# Changelog

All notable changes to the `llm-dev-v1` framework bundle are documented here.
Versioning is bundle-scoped (`llm-dev-vMAJOR.MINOR.PATCH`).

## v1.0.0 — Unreleased (pending LLM review board approval)

Initial extraction. Derived from an internal four-phase playbook and a
multi-model orchestration report. Contains:

- `framework.md` with 12 numbered doctrine principles
- 12 meta-prompt templates covering orchestrator, worker, phase dispatch,
  three-lens review board, meta-consolidation, final approval gate,
  retrospective, incident postmortem, infra bootstrap, and continuation
- A deliverable-manifest schema + example + generator spec (generator
  implementation deferred to v2)
- A worked end-to-end walkthrough

Breaking changes to any template contract or to the manifest schema will
bump the major version and move the bundle to `llm-dev-v2/`.
