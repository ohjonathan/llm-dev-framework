---
id: engineering-health-proposal
type: spec
role: framework-scope-proposal
bundle: llm-dev-engineering-health
status: proposed
date: 2026-07-01
depends_on:
  - v2-implementation-tracker
  - v2-addendum-1-post-wave-1
canonical_sources:
  - docs/trackers/engineering-health.md
  - docs/trackers/v1-12-0-lib-consolidation.md
  - docs/retros/v1-12-0-lib-consolidation-retro.md
---

# Engineering-Health Workstream Proposal

> **Status banner.** Named workstream registration per the framework.md cap
> policy shape: a register of test-coverage and maintainability work, each item
> carrying its own scope guard (NOW-slices restrict `allowed_paths` to
> `examples/` plus the `verify-all.sh` registration region) and its own review
> tier. This proposal changes **no runtime behavior**: every NOW item is an
> additive fixture or an additive `_lib` helper. It does not compete with the
> v2 spine — fold-in items ride already-scheduled v2 boards, and anything
> touching dispatch or verifier behavior waits for its wave.

## 1. Provenance and honest corrections

This register comes from a 2026-07-01 code-quality audit of the executable
surface (~60 verifiers, `scripts/_lib/`, `scripts/llm-dev`, `verify-all.sh`,
~100 fixtures). Two initial audit claims were **corrected on spot-check** and
the corrections are recorded here so the register is not oversold:

- **"`_lib` has zero unit tests" is false.** 7 of 10 modules carry
  direct-import pins registered in `verify-all.sh`
  (`examples/lib-primitives-fixture.py`,
  `examples/v2-wave1-c1-run-state-store-fixture.py`,
  `examples/model-routing-redaction-fixture.py`, verdict_shape and
  adopter_root fixtures). The true gaps are narrower and worse-placed:
  **`route_attestation.py` has zero direct-import coverage anywhere** — and it
  owns strict-P3 promotion for attested third-party routes; **`route_trust.py`
  has only a negative-boundary pin** (run-state isolation) — the *positive*
  eligibility derivation is unpinned; **`strip_comments.py`** is black-box
  only (through the shell wrapper).
- **"`verify-lifecycle.sh` has no fixtures" is false** — a 17-fixture receipt
  suite runs in `verify-all.sh`. The real producer-coverage hole is
  **`scripts/dispatch-family-review.sh`'s main dispatch→receipt-append
  path** — the largest evidence-writer in the repo, exercised only live. This
  is the direct generalization of the v1.12.0 retro's ADV-R2-1 lesson ("the
  tool that writes the evidence was untested").

Verified duplication (drift risk, not integrity risk): the arg-parse loop in
~30 scripts (+9 in `scripts/llm-dev`); the dir-anchor idiom ~36×; frontmatter
parsing in awk plus three separate embedded-python blocks; and the
**cross-file** fallback reason-code enum pair — the wrapper's
`allowed_codes_enum` heredoc (`scripts/dispatch-family-review.sh` ~line 625)
vs the verifier's `ALLOWED_FALLBACK_REASON_CODES` frozenset
(`scripts/verify-family-dispatch.sh` line 323) — the same drift class the
embedded-python ceiling documents for `PROVIDER_EQUIVALENCE`. (A fourth
correction in the §1 spirit: the initially-claimed *intra-file* duplication of
`ALLOWED_FALLBACK_REASON_CODES` was false on spot-check — one definition, two
references; the real drift pair is the cross-file one above.)

## 2. Standing decisions (doctrine anchors)

1. **No pytest, no bats, no `tests/` directory.** The dependency posture is
   deliberately minimal (README Requirements; `route_redaction.py` is
   intentionally stdlib-only). The house unit-test pattern is board-ratified:
   plain-python `examples/*-fixture.py` with `check(label, cond)` and the
   0/1/2 exit convention, helpers in `examples/_fixture_lib.py`, registered in
   `verify-all.sh`. Unit pins live in `examples/` — `verify-portability.sh`
   already treats it as a normative path.
2. **Pins codify CURRENT behavior read from source, never aspirational
   behavior.** A pin that ratifies wrong behavior is worse than no pin; that is
   why the two strict-P3-adjacent fixtures (EH-1/EH-2) carry a
   strict-P3-capable review tier despite being fixture-only diffs.
3. **Forward-only dedup.** Migrating the ~30 existing arg-parse loops buys no
   certification integrity, churns byte-pinned fixture suites, and puts every
   touched verifier through a board — net negative mid-v2. NEW scripts must use
   the shared helpers once they land (EH-7); existing scripts migrate only when
   a deliverable already touches that code region (the embedded-python-ceiling
   rule, generalized).
4. **God-file decomposition is opportunistic-only** (framework.md
   embedded-python ceiling): each Wave-3+ slice that touches
   `dispatch-family-review.sh` / `verify-lifecycle.sh` carries exactly one
   extraction with the fixture suite as equivalence proof. No big-bang
   rewrites; no standalone refactor PRs.

## 3. The register

Tier legend: **strict-P3-capable board** (pins codify strict-P3 semantics) /
**lifecycle board** (gate infrastructure) / **fixture review** (additive pins) /
**docs review**. Sequencing legend: **NOW** = zero collision with Wave 2 files;
**fold-in** = rides an existing v2 slice; **wave-boundary** = between waves;
**opportunistic** = never standalone.

### P0 — certification-integrity coverage

| Id | Item | Scope | Tier | Sequencing |
|---|---|---|---|---|
| **EH-1** | `route_trust.py` positive eligibility-derivation pins | NEW `examples/route-trust-derivation-fixture.py`: tier enum, `STRICT_P3_ELIGIBLE_TRUST_TIERS` membership, token regex, effective-trust derivation across lineage/CLI/serving-provider/wire-protocol branches, fail-closed on unknown tiers, the `_load_route_attestation` dynamic-load handoff. +`verify-all.sh` registration. | strict-P3-capable board | NOW; entry criterion for Wave-3 RP-3 |
| **EH-2** | `route_attestation.py` direct pins | NEW `examples/route-attestation-profile-fixture.py`: fail-closed profile parsing, full-tuple match strictness, stored-tier-never-promotes, `SHA_RE`, same-capture live-evidence requirement, redaction-marker handling. Documents (does not fix) the `sys.exit()`-in-library hazard (→ EH-8). | strict-P3-capable board | NOW; entry criterion for Wave-3 RP-3 |
| **EH-3** | `route_redaction.py` depth audit + gap pins | Depth audit of entropy scoring, decode branches, URL-query scanning, endpoint-origin logic; adversarial false-negative pins. | rides RP-4's board | **fold-in → Wave-2 T2 (RP-4)** |
| **EH-4** | `run_state_store.py` gate-edge pins + raw-connect closure test | Extend the C1 fixture: JCS preimage edges (unicode/float), CAS sequence conflicts, event-type-matrix negatives; the raw-`sqlite3.connect` bypass pin ships with whatever closure mechanism Wave 2+ adopts (see `V2-I125`). | rides the Wave-2 cache slice board | **fold-in → Wave-2 T1** |

### P1 — high-value, mostly additive

| Id | Item | Scope | Tier | Sequencing |
|---|---|---|---|---|
| **EH-5** | `strip_comments.py` direct pins | Fail-toward-firing invariant (ambiguity → keep), `grep -E` engine parity, unterminated `/*`, mid-token `#`, subprocess-error → keep. | lifecycle board (light) | NOW |
| **EH-6** | Duplication drift-pins | Fixture extracts the **cross-file** fallback reason-code enum pair (the wrapper's `allowed_codes_enum` heredoc vs the verifier's `ALLOWED_FALLBACK_REASON_CODES` frozenset) at test time, FAILS when the copies diverge, and cross-checks the canonical v1.10.0 fallback contract spec §3 — zero edits to either file. Precedent: `examples/adopter-root-anchoring-bash-fixture.sh` extracts real wrapper text at test time. | fixture review | NOW |
| **EH-7** | `scripts/_lib/common.sh` + `scripts/_lib/frontmatter.py`, forward-only | `common.sh` public names: `llm_dev_anchor` (sets `here`/`bundle`), `llm_dev_die`, `llm_dev_skip`, `llm_dev_require_cmd` (the 0-1-2 exit convention). `frontmatter.py`: extract + safe_load + JSON out, with its own fixture (three of the four frontmatter re-implementations are already python blocks). Doctrine: NEW scripts must use them; existing scripts opportunistic-only. | docs/schema + fixture review; first wiring into an existing verifier inherits that verifier's board | NOW (creation); wiring later |
| **EH-8** | `_lib` I/O hardening | Replace `sys.exit()` in `route_attestation.py` library paths with raised exceptions; try/except around file I/O in `adopter_root.py` / `route_attestation.py`; `run_state_store.py` hardening folds into Wave-2 T1. Robustness, not integrity (current failure mode is fail-closed-but-ugly). | lifecycle board | **fold-in → RP-3 (Wave 3) + Wave-2 T1** |
| **EH-9** | `dispatch-family-review.sh` producer-path fixture | End-to-end: fake provider CLI on PATH → one dispatch → successful receipt append → the appended receipt validates. Feasibility spike result recorded in the tracker; if zero-edit → fixture review; if a wrapper hook is needed → strict-P3-capable board, rides Wave-3 RP-3. | per spike result | spike NOW; implementation per result |

### P2 — deferred / opportunistic-only

| Id | Item | Scope | Sequencing |
|---|---|---|---|
| **EH-10** | God-file decomposition (`dispatch-family-review.sh` 5.2k, `verify-family-dispatch.sh` 4.2k, `verify-lifecycle.sh` 4.1k, `llm-dev` 2.2k) | One extraction per touching slice, fixture suite as equivalence proof (embedded-python-ceiling mechanism). Standing checklist line on Wave-3+ slice rows, not scheduled refactor PRs. | opportunistic; rides RP-3/C3 boards |
| **EH-11** | `model-capability-assess.py` (1.8k lines) I/O-vs-scoring split | ONLY if a Wave-2+ slice already restructures its emit path; never standalone. | conditional fold-in |
| **EH-12** | `verify-all.sh` registration ergonomics | Additive table-driven python-fixture runner array (same shape as `lifecycle_fixtures=()`) so a new fixture registers as one line; existing blocks untouched; **no parallelization** (sequential ordered output is the operator surface). | wave boundary (2→3); lifecycle board |
| **EH-13** | Arg-parse / dir-anchor migration of existing scripts | Under the EH-7 doctrine only. | opportunistic; never standalone |

## 4. Review-tier budget

Only EH-1, EH-2 (and EH-9 if it needs a wrapper hook) consume
strict-P3-capable board bandwidth, and each is a small fixture-only diff.
Everything else is fixture review, light lifecycle review, or rides an
already-scheduled v2 board. The workstream therefore does not compete with the
v2 spine for the expensive review resource.

## 5. Non-goals

- No framework rewrite, no God-file refactor PRs, no test-framework
  dependency, no `tests/` directory, no bulk migration of working scripts.
- No change to `strict_p3_core`, route trust derivation, dispatch behavior, or
  any verifier's accept/reject surface. A pin that would require changing
  behavior to pass is a finding to surface, not a change to make.
- No collision with Wave-2 sole-writer files: EH NOW-slices touch only
  `examples/` and the `verify-all.sh` registration region; EH-3/EH-4/EH-8
  fold into the slices that own the affected files.

## 6. Validation expectations

Every EH slice runs `git diff --check`, `bash scripts/verify-frontmatter.sh`,
`bash scripts/verify-portability.sh`, its own fixture(s) directly, and
`bash scripts/verify-all.sh` (deterministic subset without credentials).
Fixture-only slices additionally prove: removing the pinned behavior from a
scratch copy of the module makes the fixture FAIL (the fixture actually
fires — the `V2-I125` defense-in-isolation discipline applied to the pins
themselves).
