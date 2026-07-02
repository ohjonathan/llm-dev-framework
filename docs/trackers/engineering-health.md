# Tracker — engineering-health

Proposal: `docs/engineering-health-proposal.md`
Register ids: `EH-1` … `EH-13` (P0/P1/P2 per the proposal §3)
Scope guard: NOW-slices restrict `allowed_paths` to `examples/` + the
`verify-all.sh` registration region (mechanically enforcing "additive fixtures
only"); fold-in items ride the owning v2 slice's scope-lock.

| item | scope | tier | sequencing | status | evidence |
|---|---|---|---|---|---|
| EH-1 route_trust derivation pins | `examples/route-trust-derivation-fixture.py` + registration | strict-P3-capable board | NOW; RP-3 entry criterion | authored — board pending | PR pending |
| EH-2 route_attestation pins | `examples/route-attestation-profile-fixture.py` + registration | strict-P3-capable board | NOW; RP-3 entry criterion | authored — board pending | PR pending |
| EH-3 route_redaction depth audit | gap pins inside RP-4 validation expectations | rides RP-4 board | fold-in → Wave-2 T2 | canonical status: v2 tracker **Wave-2 T2 (`V2-RP-4`) row** — no status kept here | — |
| EH-4 run_state_store gate-edge pins | C1-fixture extension + raw-connect closure pin | rides Wave-2 T1 board | fold-in → Wave-2 T1 | canonical status: v2 tracker **Wave-2 T1 (`V2-RP-2` cache) row** — no status kept here | — |
| EH-5 strip_comments pins | direct-import fixture + registration | lifecycle (light) | NOW | authored — review pending | PR pending |
| EH-6 duplication drift-pins | drift-extraction fixture + registration | fixture review | NOW | authored — review pending | PR pending |
| EH-7 common.sh + frontmatter.py | additive `_lib` helpers + own fixture + doctrine | docs/schema + fixture review | NOW (creation) | authored — review pending | PR pending |
| EH-8 _lib I/O hardening | exceptions-not-exits; I/O try/except | lifecycle board | fold-in → RP-3 + Wave-2 T1 | canonical status: v2 tracker **`V2-RP-3` + Wave-2 T1 rows** — no status kept here | — |
| EH-9 dispatch producer-path fixture | fake-CLI end-to-end receipt-append fixture | per spike result | spike NOW | spike result recorded below | — |
| EH-10 God-file decomposition | one extraction per touching slice | rides RP-3/C3 boards | opportunistic | standing checklist on Wave-3 rows | — |
| EH-11 capability-assess split | I/O-vs-scoring module split | rides owning slice | conditional fold-in | deferred | — |
| EH-12 verify-all registration ergonomics | table-driven fixture-runner array | lifecycle board | wave boundary 2→3 | deferred | — |
| EH-13 arg-parse/dir-anchor migration | under EH-7 doctrine only | per touched verifier | opportunistic; never standalone | deferred | — |

## EH-9 spike result

- (recorded when the feasibility spike completes; verdict =
  ZERO-EDIT-FEASIBLE / HOOK-NEEDED / INFEASIBLE + recipe or blocking evidence)

## Honest-status notes

Author family for the authored fixtures is `claude` (anthropic); board
review with author-family exclusion is required before any EH pin is treated
as ratified semantics. Until the EH-1/EH-2 boards run, the pins document
current behavior but do not certify it.
