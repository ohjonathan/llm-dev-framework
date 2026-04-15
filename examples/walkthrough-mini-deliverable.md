---
id: walkthrough-currency-converter
version: 1.0.0
role: worked-example
---

# Walkthrough: The `currency-converter` Mini-Deliverable

An end-to-end mental walkthrough of the framework on a toy deliverable.
It uses the manifest at `manifest/example-manifest.yaml` and references
every template in the bundle. If a step cannot be completed with the
templates provided, the framework has a gap — the walkthrough is a
dogfood check.

**Scenario.** A project wants a pure-Python `currency-converter` module with
a 1-function public API, a fixed 20-entry ISO-4217 table, and no network I/O.
Three model families are available: Claude, Codex, Gemini. Claude and Codex
have full shell / git / test capability; Gemini can author artifacts and
consult a doc index but cannot run shell.

---

## Phase 0 — Scoping and manifest authoring

A human operator (or a scoping LLM) drafts the manifest
(`manifest/example-manifest.yaml`). The key commitments:

- **Allowed paths:** `src/currency/`, `tests/test_currency.py`.
- **Forbidden symbols:** `requests.`, `httpx.`, `import asyncio` — the
  module must be synchronous and dependency-free.
- **Cardinality:** table has exactly 20 entries; public API exports
  `convert` and `CURRENCIES`.
- **Model assignments:** Claude authors (A, C, D.4); Codex and Gemini
  rotate through Peer / Alignment / Adversarial across B and D.2; Codex
  consolidates and runs final approval; all three verify in D.5.
- **Gate prerequisites:** 10 items (G1–G10) with runnable verification.

The operator validates the manifest against
`deliverable-manifest.schema.yaml` (in v1, by eye — the v2 generator does
this mechanically).

---

## Phase A — Spec authoring

The orchestrator (loaded with `00-orchestrator-runbook.md`) dispatches a
Claude worker using `02-phase-dispatch-handoff.md` wrapped around a spec-
author template (a phase-A-author template — not a review template; the
bundle uses the session contract + dispatch preamble + a project-local
spec template when phase A runs; for v1 the spec template is
project-local).

The worker produces `docs/specs/currency-converter-spec.md` with 10
sections: Overview, Scope, Dependencies, Technical Design, Open Questions,
Test Strategy, Migration/Compatibility, Risk Assessment, Exclusion List,
Diagrams. Two text-based diagrams: architecture + state machine.

**Orchestrator exit gate (phase A).** All 10 sections present; diagrams
and prose agree; open questions resolved or deferred; no `<ANGLE_UPPER>`
stragglers; cardinality claims (20-entry table, 1 public function) are
testable.

---

## Phase B — Spec review

The orchestrator dispatches three workers in parallel:

- Codex as Peer (`03-review-board-peer.md`).
- Gemini as Alignment (`04-review-board-alignment.md`).
- Claude is the author and is excluded; adversarial role goes to the family
  that was not author. Per the manifest, Claude is also adversarial in
  B — which **violates P3**. The manifest generator (v2) would reject
  this; in v1 the operator catches it and rotates: Gemini → adversarial,
  Codex → alignment, and we add a secondary Peer. For the walkthrough we
  rotate as: Codex peer, Gemini alignment, Codex adversarial (two Codex
  sessions in distinct roles — also violates P10 one-role-per-session).
  The correct fix: accept that with only two non-author families we can
  run 2 of 3 lenses; skip the least critical lens (Peer for a small
  greenfield module) and run Alignment + Adversarial, noting the gap in
  the tracker.

Each produces a family verdict at
`docs/reviews/currency-converter-B-<family>-<role>.md`.

Codex then runs `06-meta-consolidator.md` and writes
`docs/reviews/currency-converter-B-verdict.md`. Say Codex (adversarial)
raised a blocker with file:line: "`CURRENCIES` is a module-level list,
exposing it to mutation by callers; the spec claims immutability." This
blocker has evidence and reproduction — it is preserved.

Claude consumes the canonical verdict and writes a fix: switch
`CURRENCIES` to a frozen tuple of tuples, update the spec's type claim.
Re-run B → Approve.

---

## Phase C — Implementation

The orchestrator dispatches Claude as implementation author. Output:
`src/currency/__init__.py` with `CURRENCIES: tuple[tuple[str, float], ...]`
and `def convert(amount: float, src: str, dst: str) -> float`. Tests at
`tests/test_currency.py`.

**Phase C smoke checks** (from manifest):

- `python -c 'import src.currency'` → exit 0.
- `pytest -xvs tests/test_currency.py` → exit 0.

Worker final report declares both pass with `direct-run` evidence.

---

## Phase D.2 — Code review

Same three-lens rotation, different family mix (manifest: Gemini peer,
Claude alignment, Codex adversarial). Family verdicts land. Codex
raises a finding: `convert` silently rounds to 2 decimal places, spec
says no rounding. `direct-run` evidence + reproduction: blocker.

## Phase D.3 — Consolidation

Codex meta-consolidator canonicalizes. One preserved blocker. Verdict:
Needs Fixes.

## Phase D.4 — Fix

Claude author removes the rounding. Adds a regression test: `convert(1.0,
"USD", "USD") returns 1.0` exactly (no float drift). Fix summary written.

## Phase D.5 — Verification

All three families verify the fix. Gemini can only `static-inspection`
the code; Gemini's verdict labels evidence accordingly. Claude and Codex
run tests (`direct-run`). All three confirm: fix addresses finding; no
regression. Test count: baseline + 1 regression test.

## Phase D.6 — Final-approval gate

Codex runs `07-final-approval-gate.md` against the 10 prerequisites.

| # | Prerequisite | Result | Evidence |
|---|--------------|--------|----------|
| G1 | Full test suite passes | yes | direct-run |
| G2 | No spec deviations | yes | direct-run (spec-coverage.sh) |
| G3 | No forbidden symbols | yes | direct-run (rg) |
| G4 | Table cardinality = 20 | yes | direct-run (python -c) |
| G5 | B verdict exists | yes | direct-run (test -f) |
| G6 | D.3 verdict exists | yes | direct-run |
| G7 | D.5 verification for 3 families | yes | direct-run (ls wc) |
| G8 | No open blockers | yes | direct-run (no-open-blockers.sh) |
| G9 | Working tree clean | yes | direct-run (git status) |
| G10 | Branch behind main by 0 | yes | direct-run (git rev-list) |

Gate: PASSED. Orchestrator merges per P8: fresh clone, `--no-ff`.

## Phase E — Retrospective

Gemini runs `08-retrospective.md`. Learnings include:
- P3 enforcement is manual in v1. The generator (v2) should reject
  assignments that violate it.
- With only two non-author families, one lens must be skipped or
  double-rolled. The framework should declare "minimum 2 of 3 lenses
  per review" explicitly; currently implicit.
- Gemini's static-inspection-only verifier was still valuable — it
  caught a docstring mismatch missed by test-runners. Keep no-shell
  families in the verifier pool.

Retrospective feeds the next deliverable's manifest.

---

## What this walkthrough tests in the framework

| Concern | Checked by |
|---------|-----------|
| Every template is reachable from an orchestration path | All 12 templates referenced above |
| Scope lock enforcement end-to-end | P6 via cardinality + forbidden symbols |
| Evidence discipline works with a no-shell family | Gemini's static-inspection labels in D.5 |
| Meta-consolidator preserves evidenced single-family blocker | Codex's rounding blocker in D.2/D.3 |
| Final-approval gate is structured, not vibes | 10-row yes/no table with direct-run evidence |
| Retrospective feeds framework improvements | P3 enforcement gap noted, routed to v2 |

If a future walkthrough reveals a path that cannot be executed with only
the bundle's templates, that is a framework gap and bumps a patch version.
