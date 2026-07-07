---
id: review-harness-hardening-proposal
type: spec
role: framework-scope-proposal
bundle: llm-dev-engineering-health
status: proposed
date: 2026-07-05
depends_on:
  - engineering-health-proposal
  - v2-implementation-tracker
  - v2-wave4-s5-sc4-shadow-equivalence-spec
canonical_sources:
  - docs/trackers/engineering-health.md
  - docs/engineering-health-proposal.md
---

# Review-Harness Hardening Proposal — Adversarial Asymmetry + Regression Loop

Two Engineering-Health slices (**EH-14**, **EH-15**) that harden the strict-P3
review harness itself so it stops re-missing the class of defect that
un-structured PR reviews keep catching after the board has passed. Proposal
weight, not a full spec — the two slices are design-first and land as their own
spec'd EH work.

## 1. Provenance (the motivating incident)

V2-C4 (shadow-equivalence, board `v2-c4-shadoweq`) passed **Board E unanimously
— 9/9 Approve across B.1+D.2+D.5, three families**. It also passed a structured
**pre-board adversarial review** the orchestrator ran. Both missed a real P1: a
`recovery_states={}` fail-closed bypass in `compare_projections` (an explicit
empty map is falsy, so `if recovery_states:` silently skipped it — a byte-equal
`terminal-unrecoverable` store could pass and a partial store could look
complete). The **un-structured PR review** ("review PR #168 and leave a comment")
caught it, with a runnable repro.

This is not a one-off. It is the same shape as the Wave-3 RP-3 Falsifier-B
finding — a vacuous control the 3-family board *and* the orchestrator both
missed, caught by cross-provider PR review. The board is **necessary but not
sufficient**: its structure (needed for hash-bound, family-cardinality,
auditable certification) also narrows the lens and induces confirmation bias.

## 2. Diagnosis — why structured boards miss what loose reviews catch

Three structural properties of our current boards, all of which the loose review
lacks:

1. **Leading prompts.** Board prompts enumerate what to check ("confirm S5
   §4.1–4.5; confirm the vacuity guard is discharged"). Reviewers confirm what
   they are pointed at; nobody probes the invariant the author already believes
   is closed.
2. **Confirm-biasing preflight facts.** The orchestrator injects an
   "orchestrator-preflight facts" block that mixes two kinds of content — *how to
   review* (paths, run-commands, output hygiene) and *the claims under test*
   ("the goldens are independent; the fields match §4.1"). The second kind hands
   the adversarial reviewer the answer.
3. **Read-and-confirm scoping.** The board's evidence-cap and F35 hygiene push
   reviewers toward static inspection, not toward constructing a counterexample
   and running it.

The loose PR review avoided all three: no leading checklist, no preflight facts,
and it *ran a repro*.

## 3. Recommendation

Adopt two EH slices, design-first, post-spine. **Do not** template the loose PR
review to look like a board (that rebuilds the confirm-bias that blunts it).
Instead:

- **EH-14 (Move 1)** gives the *board* internal adversariality.
- **EH-15 (Move 2)** gives the *board* memory, so every catch — loose or
  structured — becomes a permanent, cross-deliverable control.

Two instruments: the board proves it is right; the loose review tries to prove it
is wrong. EH-14/EH-15 make the board progressively stop re-missing classes, while
the un-structured review stays as the cheap, fresh, unaccountable backstop.

## 4. EH-14 — Adversarial-slot asymmetry (Move 1)

**Split preflight content and gate the substantive half away from the
adversarial slot.** Two kinds of preflight:

- *Operational* — run-commands, file locations, output hygiene (frontmatter-first,
  no long tokens). Safe for every slot.
- *Substantive* — the claims under test (correctness, coverage, "the guard is
  discharged"). Confirm-biasing for the slot whose job is to break things.

**Mechanism (encode the asymmetry in the template structure, not orchestrator
discipline):**

1. Template 05 (adversarial) has an *operational-preflight* slot and a
   `{diff}`/`{spec}` slot, and **no substantive-facts slot** — so the
   orchestrator physically cannot leak the claims in. Templates 03 (peer) / 04
   (alignment) keep the substantive slot; their job is fidelity against stated
   claims.
2. Bake a fixed **falsification stance** + a standing **bug-class hunt-list**
   into 05: assume the author *and* a prior board approved this and still missed
   something; re-derive the invariants; prioritize fail-closed paths, vacuous
   negative controls, boundary inputs (empty/null/falsy collections),
   ordering/normalization. The C4 `{}` bypass is a generic "empty collection
   treated as falsy in a fail-closed guard" — not a C4-specific claim.
3. **Repro-required per finding** — a real bug ships a runnable repro or a
   precise "what I'd run"; this is the noise filter the consolidator (Template
   06) leans on.

**Assignment help.** Adversarial already sits on **codex** (shell/git/test-capable,
no GLM read-narration flake), so it can *run* the repro; GLM sits on **peer**,
where substantive facts are both operationally necessary and role-appropriate.
So EH-14 is mostly a rewrite of the codex-adversarial template/prompt.

**Tradeoffs.** More adversarial output, some noise → more consolidation burden
(bounded by repro-required). The operational/substantive line has a gray zone
("the suite passed" mildly vouches for the happy path) the spec must pin down.

## 5. EH-15 — Review-catch → regression loop (Move 2)

**Every reproducible catch becomes a permanent control.** Discovery
(un-structured) feeds certification memory (structured). Three tiers, shipped in
order:

- **A · Mandatory regression, mechanically enforced (cheap; do first).** The D.4
  fix-summary template (14) gains a required **Regression** field naming the
  fixture(s) that now fail-closed for the defect. A `verify-*` check (or a
  `verify-d6-gate` conjunct) asserts: *if a `<id>-D.4-fix-summary.md` exists, it
  must name a fixture that exists and the suite runs it.* You then cannot certify
  a fix round without a regression — generalizing the discipline applied by hand
  for the C4 `{}` fix (`terminal-unrecoverable via {}` must raise).
- **B · Shared "must-fire" negative-controls corpus (the standing asset).**
  Generalize the V2-I125 defense-in-isolation convention into a small imported
  set every relevant board exercises: same-source derivation, before==after
  no-op, empty-collection-falsy fail-closed, locally-reimplemented-unit. The RP-3
  Falsifier-B lesson and the C4 `{}` lesson both become permanent,
  cross-deliverable controls.
- **C · Promote crisp classes to global `verify-*` lints (selective).** The
  framework already does this once — V2-I125 ships "a `verify-*` check catching
  raw `sqlite3.connect` outside the store API." A growing anti-pattern-lint
  library is the endgame, but promote a class only when it is crisp and
  low-false-positive; a naive `if <collection>:` lint would fire on every
  legitimate non-fail-closed use and train reviewers to ignore it. Fuzzy classes
  stay per-deliverable fixtures (tier B), not global lints.

**Tradeoff / boundary.** Not every catch is a fixture-able code bug (the C4
`verify_all` claim-precision finding had no runnable repro). Rule:
**reproducible-input defects ship a regression; non-code findings are
documented** — do not over-mechanize tier A into forcing fixtures for prose
fixes.

## 6. Non-goals

- **Do not** make the loose PR review a board phase, or make it certifiable — its
  power is that it is cheap, fresh, and unaccountable. EH-14 supplies the
  board's internal adversariality instead. The loose instrument has its own
  human-invoked, non-harness home: the **falsification review**
  (`docs/v2/falsification-review-charter.md`).
- **Not a rewrite of existing boards.** Forward-only: EH-14 applies to new
  boards; EH-15-A applies to new fix rounds. (Same doctrine as EH-7 "new scripts
  must use them; existing opportunistic-only.")
- **No new evidence path / no strict-P3 semantics change.** These slices harden
  *how* review is prompted and *what* regressions are required; they do not touch
  `strict_p3_core`, the trust-tier machinery, or receipt evidence.

## 7. Sequencing

1. **EH-15-A** first — cheapest, pure integrity win, tiny surface (template 14 +
   one gate conjunct).
2. **EH-14** — higher leverage; needs the spec to nail the operational/substantive
   line and the bug-class list before touching the shared review templates.
3. **EH-15-B**, then **EH-15-C selectively** — the standing corpus, then lints
   for crisp classes only.

All design-first, all through a strict-P3-capable board — including the
recursion that a change to the board machinery is itself reviewed by a board.

## 8. Review questions (for the reviewing families)

1. **Operational/substantive line (EH-14).** Is the split crisp enough to encode
   in template slots? Where does it blur — is "the suite passed" operational or
   substantive? Propose the boundary test.
2. **Adversarial noise (EH-14).** Does repro-required adequately bound
   false-positive burden on the consolidator, or is a second filter needed?
3. **Enforcement locus (EH-15-A).** Should the mandatory-regression check be a
   standalone `verify-*` or a `verify-d6-gate` conjunct? Which fails more safely?
4. **Corpus scope (EH-15-B).** Resolved by the EH-15-B implementation: scope by
   guard-class touched, not by deliverable-class. A board exercises corpus
   controls for each fail-closed-critical construct the diff adds or modifies:
   comparator/equality, fail-closed input guard, `verify-*` gate vacuity, or
   reimplemented-unit. Docs-only/spec-only slices and deliverables touching none
   of those constructs are exempt by construction; no static exemption list is
   maintained.
5. **Lint promotion bar (EH-15-C).** What is the objective test for "crisp and
   low-false-positive" that gates a class from tier B (fixture) to tier C
   (global lint)?
6. **Meta-recursion.** Do these two slices' own boards need a special provision
   to avoid the very confirm-bias they diagnose (i.e., must EH-14 be dogfooded on
   EH-14's own review)?
