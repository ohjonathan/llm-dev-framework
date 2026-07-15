---
id: v2-addendum-2-q6-vsm-ownership-ruling
type: spec
status: proposed
date: 2026-07-04
target_release: v2.0.0
depends_on:
  - v2-master-proposal
  - v2-addendum-1-post-wave-1
  - v2-wave4-s4-vsm-transition-table-spec
---

# v2 Addendum 2 — Q6 VSM-Ownership Ruling

## 1. Why this addendum exists

`docs/v2/v2-addendum-1-post-wave-1.md` §3 **assigned** open question **Q6** — *"who owns the VSM
workflow definition — llm-dev or fsm"* — to a maintainer ruling, to be made with the **S4 VSM
transition-table spec** in hand (S4 is the required input) and **before any V2-LCP / FSM-runtime
work opens**. S4 is now frozen (`v2-wave4-s4-vsm-transition-table-spec`, PR #166). This addendum
records the ruling, per the amendment-by-addendum convention (addendum-1 §4.2). The certified
proposal body is unchanged.

## 2. The ruling (maintainer, 2026-07-04)

**llm-dev owns the canonical VSM workflow definition.**

- **S4's state×event→state table is canonical** — the single source of truth for the workflow
  definition (the ten-state VSM of proposal §6.4). This matches how S4 was authored: its vocabulary
  is "authored here… the vocabulary the FSM engine would later **consume**" (§6.4), so no
  reconciliation debt against an external state set is created.
- **The `ohjonathan/fsm` engine is a runtime that consumes/executes llm-dev's definition.** The
  interface is one-directional: **llm-dev defines → fsm executes.** If the two ever disagree,
  llm-dev's definition wins and the engine conforms.

## 3. Invariants preserved (unchanged by this ruling)

- **strict-P3 gate meaning stays in llm-dev (§11; proposal §6.4).** The engine holds and advances
  state, but it never owns the strict-P3 predicate: at `waiting_on_gate` it *asks* the llm-dev
  semantics layer "is the gate satisfied?", answered by the existing verifiers
  (`verify-lifecycle.sh --mode strict-p3`, `verify-d6-gate.sh --strict-p3`). No change to
  `strict_p3_core` accept/reject meaning.
- **The C1 SQLite store remains the authoritative run-state/event store** (tracker invariant).
  *Which side owns the definition* (llm-dev, per this ruling) is orthogonal to *where run-state is
  held* (the C1 store) — the engine executing the definition does not thereby own the run-state.
- **The two systems stay separate (M-NA4).** This ruling sets the interface *direction*; it does
  **not** merge llm-dev and fsm into one system.

## 4. What it unblocks / gates

- **Dependency-unblocks V2-LCP / FSM-runtime work (post-spine):** that work builds the runtime
  layer that *consumes* llm-dev's canonical definition (S4). The which-side-owns-the-spec
  ambiguity is resolved. The canonical current-cycle sequencing tracker places the LCP/FSM design
  in Move 5 after all earlier rows; this ruling does not open it.
- **Does not affect Wave 4 / C4.** C4 (shadow-reconstruction equivalence) is state-store work, not
  FSM-runtime work; it did not depend on this ruling and proceeds under the Wave-4 orchestrator
  prompt.
- **`V2-FSM-GOV` (PR #74)** and `V2-LCP` remain post-spine backlog, currently scheduled in Move 5;
  this ruling is an input they consume when they open, not an authorization to open them.

## 5. What this addendum does NOT do

It does not modify the certified proposal body, any frozen contract, or S4/S5. It does not open any
V2-LCP/FSM-runtime work, does not pre-bless the C5 scheduling-authority flip, and does not change
`strict_p3_core`. It is revisable by a later board or maintainer ruling under the same amendment
convention.
