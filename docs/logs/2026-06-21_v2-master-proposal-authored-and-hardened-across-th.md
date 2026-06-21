---
id: log_20260621_v2-master-proposal-authored-and-hardened-across-th
type: log
status: active
event_type: feature
source: cli
branch: codex/v2-master-proposal
created: 2026-06-21
---

# v2 master proposal authored and hardened across three LLM review rounds; PR #96 approved for merge

## Summary

Authored the canonical, self-contained v2 proposal at `docs/v2/v2-proposal.md`
and registered it in `docs/v2/README.md` above the route-planner pillar
([PR #96](https://github.com/ohjonathan/llm-dev-framework/pull/96)). The
proposal unifies the three v2 goals — multi-connector/multi-open-model support
(with capability assessment), addressing all ten open GitHub issues
(#66, #86–#94), and FSM-adoption readiness — under one falsifiable thesis:
**"v2 makes route resolution and run coordination explicit while preserving
receipt-based certification"** ("v2 names the state; v1 already proved the
evidence"). Two genuine root causes (RC-1 implicit lifecycle state; RC-3
provenance: consistency vs coverage vs authenticity) plus two thematic
groupings of independent point-fixes (RC-2, RC-4) and one honest tactical
exception (#92).

## Implementation

- Master proposal (~17.7k words, 13 validated Mermaid diagrams) built and
  revised by multi-agent workflows (draft → assemble → adversarial review →
  finalize), with independent verification each round.
- Key design decisions that survived review: `route_plan` (role/phase → ordered
  candidates) + immutable per-dispatch `route_resolution` (hash-bound via
  `route_resolution_sha256` to an immutable dispatch manifest in the SQLite
  run-state store); route resolver (function) + dispatch-attempt state machine
  (terminal attempts) + lifecycle state machine; two ledgers (`run_event_log`
  operational vs `evidence_receipts` certifying); coverage bound to
  `reviewed_tree_digest` / governed-path diff (not commit-SHA equality) via an
  additive `coverage_complete` D.6 gate that never relaxes `strict_p3_core`;
  decomposed capability layers → `effective_route_capabilities` with evidence
  eligibility held in policy; execution-risk as a separate axis from evidence
  trust; canonical typed identifiers; dynamic `/v1/models` catalog.
- Invariants preserved verbatim: strict-P3 core, `family` as sole cardinality
  axis, P14, verifier-derived `evidence_trust_tier`, capability never promotes
  trust, §P9 (`framework.md:560`) unsigned-local boundary.

## Testing

- All 13 Mermaid diagrams validated via `@mermaid-js/mermaid-cli`.
- Verified all ten issues present and dispositioned; SC-1..SC-9 sequential with
  consistent cross-references; the four wording contradictions resolved; #66
  consistently framed as *prepared-for, not subsumed* (passes Falsifier A);
  #93 routed through run state, not `evidence_receipts` (two-ledger consistency).
- Branch rebased on `main` after #95 merged (README add/add conflict resolved);
  `mergeable: MERGEABLE / CLEAN`.

## Documentation

- `docs/v2/v2-proposal.md` (new) and `docs/v2/README.md` (registration).
- Three external LLM review rounds plus the maintainer's PR review incorporated;
  point-by-point resolutions recorded as PR comments on #96.
- One factual correction landed via review: OpenAI Codex custom providers
  require the Responses wire API (`wire_api` supports only `responses`, no
  chat/completions deprecation date), so OpenCode remains the correct connector
  for NeuralWatt open models.
