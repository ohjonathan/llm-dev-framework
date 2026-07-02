# Tracker — engineering-health

Proposal: `docs/engineering-health-proposal.md`
Register ids: `EH-1` … `EH-13` (P0/P1/P2 per the proposal §3)
Scope guard: NOW-slices restrict `allowed_paths` to `examples/` + the
`verify-all.sh` registration region (mechanically enforcing "additive fixtures
only"); fold-in items ride the owning v2 slice's scope-lock.

| item | scope | tier | sequencing | status | evidence |
|---|---|---|---|---|---|
| EH-1 route_trust derivation pins | `examples/route-trust-derivation-fixture.py` + registration | strict-P3-capable board | NOW; RP-3 entry criterion | authored (38 pins green) — board pending | PR #132; issue #133 |
| EH-2 route_attestation pins | `examples/route-attestation-profile-fixture.py` + registration | strict-P3-capable board | NOW; RP-3 entry criterion | authored (32 pins green) — board pending | PR #132; issue #134 |
| EH-3 route_redaction depth audit | gap pins inside RP-4 validation expectations | rides RP-4 board | fold-in → Wave-2 T2 | canonical status: v2 tracker **Wave-2 T2 (`V2-RP-4`) row** — no status kept here | — |
| EH-4 run_state_store gate-edge pins | C1-fixture extension + raw-connect closure pin | rides Wave-2 T1 board | fold-in → Wave-2 T1 | canonical status: v2 tracker **Wave-2 T1 (`V2-RP-2` cache) row** — no status kept here | — |
| EH-5 strip_comments pins | direct-import fixture + registration | lifecycle (light) | NOW | authored (30 pins green) — review pending | PR #132; issue #135 |
| EH-6 duplication drift-pins | drift-extraction fixture + registration | fixture review | NOW | authored (green) — review pending | PR #132; issue #136 |
| EH-7 common.sh + frontmatter.py | additive `_lib` helpers + own fixture + doctrine | docs/schema + fixture review | NOW (creation) | authored (21 pins green) — review pending | PR #132; issue #137 |
| EH-8 _lib I/O hardening | exceptions-not-exits; I/O try/except | lifecycle board | fold-in → RP-3 + Wave-2 T1 | canonical status: v2 tracker **`V2-RP-3` + Wave-2 T1 rows** — no status kept here | — |
| EH-9 dispatch producer-path fixture | fake-CLI end-to-end receipt-append fixture | fixture review (no wrapper hook needed) | gap-analysis then one small fixture | **spike done — ZERO-EDIT-FEASIBLE; see below** | spike 2026-07-01; issue #138 |
| EH-10 God-file decomposition | one extraction per touching slice | rides RP-3/C3 boards | opportunistic | standing checklist on Wave-3 rows | — |
| EH-11 capability-assess split | I/O-vs-scoring module split | rides owning slice | conditional fold-in | deferred | — |
| EH-12 verify-all registration ergonomics | table-driven fixture-runner array | lifecycle board | wave boundary 2→3 | deferred | — |
| EH-13 arg-parse/dir-anchor migration | under EH-7 doctrine only | per touched verifier | opportunistic; never standalone | deferred | — |

## EH-9 spike result (2026-07-01)

**Verdict: ZERO-EDIT-FEASIBLE — and the audit's "producer path untested"
claim was a third overclaim** (recorded per the proposal-§1 honesty rule):

- The wrapper has a DESIGNED test path: `--cli-binary <path>` +
  `--test-mode` (R-8, `dispatch-family-review.sh` §header ~line 147/369),
  which tags the result entry `test_mode: true` (refused by
  `verify-family-dispatch.sh --require-complete` by design).
- Six fixtures already use it; two exercise the receipt-append producer
  path end-to-end: `examples/model-routing-strict-p3-attestation-fixture.py`
  drives `dispatch-family-review.sh ... --append-receipt` with synthetic
  binaries (its `wrapper-append-receipt` case), and
  `examples/f36-wrapper-integration-fixture.py` covers the four
  strict-P3-hardening recovery paths with exit-code + result-entry +
  artifact-byte assertions.
- **Remaining gap (small):** the attestation fixture's append path runs
  the S6a/GLM shape; a plain first-party dispatch → receipt append →
  `verify-lifecycle` accepts-the-appended-receipt round-trip is not
  separately pinned. Scope EH-9 down to that one fixture; fixture-review
  tier; no wrapper hook, no board.

## Honest-status notes

Author family for the authored fixtures is `claude` (anthropic); board
review with author-family exclusion is required before any EH pin is treated
as ratified semantics. Until the EH-1/EH-2 boards run, the pins document
current behavior but do not certify it.
