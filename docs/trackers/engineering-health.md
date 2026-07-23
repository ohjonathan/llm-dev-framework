# Tracker — engineering-health

Proposal: `docs/engineering-health-proposal.md`
Register ids: `EH-1` … `EH-13` (P0/P1/P2 per the proposal §3)
Scope guard: NOW-slices restrict `allowed_paths` to `examples/` + the
`verify-all.sh` registration region (mechanically enforcing "additive fixtures
only"); fold-in items ride the owning v2 slice's scope-lock.

| item | scope | tier | sequencing | status | evidence |
|---|---|---|---|---|---|
| EH-1 route_trust derivation pins | `examples/route-trust-derivation-fixture.py` + registration | strict-P3-capable board | NOW; RP-3 entry criterion | board-ratified 2026-07-03 — board id `eh-1-route-trust-pins`; `strict_p3_review_complete` | PR #142; issue #133; `review-board/eh-1-route-trust-pins-D.2-verdict.md`; `review-board/eh-1-route-trust-pins-final-approval.md` |
| EH-2 route_attestation pins | `examples/route-attestation-profile-fixture.py` + registration | strict-P3-capable board | NOW; RP-3 entry criterion | board-ratified 2026-07-03 after PR #148 fixed issue #143 — board id `eh-2-route-attestation-pins-reratification`; `strict_p3_review_complete`; old 2026-07-02 halt remains historical record | issue #134; PR #148; `review-board/eh-2-route-attestation-pins-reratification-D.2-verdict.md`; `review-board/eh-2-route-attestation-pins-reratification-final-approval.md`; historical halt `review-board/eh-2-route-attestation-pins-B.1-codex-adversarial.md` |
| EH-3 route_redaction depth audit | gap pins inside RP-4 validation expectations | rides RP-4 board | fold-in → Wave-2 T2 | canonical status: v2 tracker **Wave-2 T2 (`V2-RP-4`) row** — no status kept here | — |
| EH-4 run_state_store gate-edge pins | C1-fixture extension + raw-connect closure pin | rides Wave-2 T1 board | fold-in → Wave-2 T1 | canonical status: v2 tracker **Wave-2 T1 (`V2-RP-2` cache) row** — no status kept here | — |
| EH-5 strip_comments pins | direct-import fixture + registration | lifecycle (light) | NOW | reviewed 2026-07-03 at register tier | PR #142; issue #135; `review-board/eh-5-strip-comments-pins-light-review.md`; `review-board/eh-5-strip-comments-pins-final-approval.md` |
| EH-6 duplication drift-pins | drift-extraction fixture + registration | fixture review | NOW | reviewed 2026-07-03 at register tier | PR #142; issue #136; `review-board/eh-6-fallback-enum-drift-pins-light-review.md`; `review-board/eh-6-fallback-enum-drift-pins-final-approval.md` |
| EH-7 common.sh + frontmatter.py | additive `_lib` helpers + own fixture + doctrine | docs/schema + fixture review | NOW (creation) | reviewed 2026-07-03 at register tier | PR #142; issue #137; `review-board/eh-7-lib-common-frontmatter-helpers-light-review.md`; `review-board/eh-7-lib-common-frontmatter-helpers-final-approval.md` |
| EH-8 _lib I/O hardening | exceptions-not-exits; I/O try/except | lifecycle board | fold-in → RP-3 + Wave-2 T1 | canonical status: v2 tracker **`V2-RP-3` + Wave-2 T1 rows** — no status kept here | — |
| EH-9 dispatch producer-path fixture | fake-CLI end-to-end receipt-append fixture | fixture review (no wrapper hook needed) | gap-analysis then one small fixture | **complete — merged via PR #241 (squash `664998a6`), 2026-07-19; #138 CLOSED completed. Implementation deliverable complete; lifecycle certification HELD (provider-limited INCOMPLETE; not strict-P3).** | spike 2026-07-01; issue #138 (CLOSED completed); PR #241 (squash `664998a6`); `examples/eh9-first-party-round-trip-fixture.py`; `manifests/eh9-eh12.yaml`; `docs/specs/eh9-eh12-spec.md` |
| EH-10 God-file decomposition | one extraction per touching slice | rides RP-3/C3 boards | opportunistic | standing checklist on Wave-3 rows | — |
| EH-11 capability-assess split | I/O-vs-scoring module split | rides owning slice | conditional fold-in | deferred | — |
| EH-12 verify-all registration ergonomics | table-driven fixture-runner array | lifecycle board | wave boundary 2→3 | **complete — merged via PR #241 (squash `664998a6`), 2026-07-19. Implementation deliverable complete; certification HELD (provider-limited INCOMPLETE; not strict-P3).** | PR #241 (squash `664998a6`); `scripts/verify-all.sh` `python_fixtures=()` runner; `examples/eh12-runner-order-fixture.sh`; `docs/specs/eh9-eh12-spec.md` |
| EH-13 arg-parse/dir-anchor migration | under EH-7 doctrine only | per touched verifier | opportunistic; never standalone | deferred | — |
| EH-14 adversarial-slot asymmetry | Template 05 (adversarial) drops the substantive-facts slot and bakes a fixed falsification stance + standing bug-class hunt-list + repro-required-per-finding; operational-only preflight; codex-adversarial rewrite. Forward-only (new boards). | strict-P3-capable board (shared review-harness change) | design-first; post-spine; after EH-15-A | implemented — board pending; spec `docs/v2/specs/v2-eh14-adversarial-slot-asymmetry-spec.md`; implementation manifest `manifest/eh14-advslot.yaml` | motivating incident: C4 board + pre-board pass both missed the `recovery_states={}` fail-closed bypass caught by PR #168; RP-3 Falsifier-B precedent |
| EH-15 review-catch → regression loop | (A) Template-14 mandatory Regression Coverage field + a `verify-*` and `verify-d6-gate` strict-mode conjunct so a D.4 fix-summary must name a present fixture the suite runs; (B) shared must-fire negative-controls corpus scoped by guard-class touched (same-source / before==after / empty-falsy / reimplemented-unit) plus folded-in C4 type/orderability fail-closed guards; (C) selective anti-pattern lints (V2-I125 precedent). Reproducible-input defects ship a regression; non-code findings documented. | strict-P3-capable board (A: light gate change; B/C: additive) | design-first; A first (post-spine), then B, then C selectively | A implemented; B implemented + strict-P3 reviewed; **C COMPLETE (i125-eh15c, MERGED via PR #253 squash `67c4d37`) — advisory board 3 rounds B.1→D.2→D.5 + PR-review P1–P5 corrections, certification HELD (quorum infeasible at AGY 1.0.8; codex+glm Approve/Approve at D.5)** | A evidence: `templates/14-fix-summary.md`, `scripts/verify-fix-summary-regressions.sh`, `scripts/verify-d6-gate.sh`, `examples/fix-summary-regression-fixtures/`, `scripts/verify-all.sh`; B evidence: `scripts/verify-eh15b-must-fire-corpus.sh`, `examples/eh15b-must-fire-corpus/`, `scripts/_lib/shadow_equivalence.py`, `manifest/eh15b-corpus.yaml`, `review-board/eh15b-corpus-final-approval.md`; closes the loop the C4 `{}` fix opened by hand; generalizes V2-I125; **C evidence (2026-07-23, `i125-eh15c` draft PR, advisory board ran 3 rounds, HELD): `scripts/verify-defense-in-isolation.sh`, `scripts/_lib/raw_sqlite_scan.py`, `manifest/raw-sqlite-connect-allowlist.tsv`, `examples/defense-in-isolation/`, `manifests/i125-eh15c.yaml`, `docs/specs/i125-eh15c-spec.md`; the crisp raw-`sqlite3.connect` guard is PROMOTED to a global lint, the fuzzy swallowed-capability-probe is REJECTED (per-deliverable fixture + convention)** |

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
review with author-family exclusion is required before any strict-P3-adjacent
EH pin is treated as ratified semantics. EH-1 and EH-2 are ratified. EH-2's
original 2026-07-02 board halted on EH2-B1-STOP-001 and remains historical
evidence under `eh-2-route-attestation-pins`; after PR #148 fixed #143, the
separate `eh-2-route-attestation-pins-reratification` board reached
`strict_p3_review_complete`.

EH-9 + EH-12 are implemented together in Move 6 slice 2 `eh9-eh12` (base
`origin/main` `d0119453`; branch `claude/eh9-eh12`). EH-9 confirms the spike's
ZERO-EDIT-FEASIBLE verdict — no production dispatch/verifier/schema/trust
surface is edited; the fixture exercises the designed `--cli-binary`/`--test-mode`
path and proves `verify-lifecycle --mode provider-limited-fallback` accepts the
appended first-party receipt (warning-only; **never** a strict-P3 claim). The
combined slice's controlling review tier is a **lifecycle board** (driven by
EH-12), not strict-P3 certification. Author family is `claude` (excluded from
every certifying seat; any Claude self-review is advisory-only). Both items are now **merged and
complete at the implementation-deliverable level** via PR #241 (squash `664998a6`,
2026-07-19); **issue #138 is CLOSED as completed**. The provider-limited lifecycle verifier
remained INCOMPLETE (exit 1, 11 issues) and certification remained HELD; no strict-P3 or D.5
completion was claimed, and no historical evidence was upgraded or altered.
