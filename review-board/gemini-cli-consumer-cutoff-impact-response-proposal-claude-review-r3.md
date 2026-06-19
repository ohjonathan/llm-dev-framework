---
id: gemini-cli-consumer-cutoff-impact-response-proposal-claude-review-r3
deliverable_id: gemini-cli-consumer-cutoff-impact-response-proposal
phase: -A.proposal
role: proposal-reviewer
family: claude
proposal_doc: docs/gemini-cli-consumer-cutoff-impact-response-proposal.md
evidence_labels_used:
  - direct-run
  - static-inspection
status: completed
---

# Proposal Review - Gemini CLI Consumer Cutoff Impact Response

## Context Header

- **Proposal doc:** `docs/gemini-cli-consumer-cutoff-impact-response-proposal.md`
- **Date:** 2026-06-19
- **Reviewer family:** claude
- **Author family (excluded from this review):** codex
- **Round:** 3 (clean Claude redispatch; earlier attempts invalidated by
  artifact-materialization / concurrent-worktree issues per dispatch intent)
- **Evidence:** all repo-state claims below were checked by direct `grep`/`ls`
  against the working tree (`direct-run`); the external Google blog facts were
  taken from the proposal as written and are flagged as `static-inspection`.
- **Overall verdict:** Proceed to Phase A (emitted as `Approve` per the
  dispatch output contract).

## Feasibility

The proposal can become a Phase A docs/diagnostics spec in a single spec pass.
It is deliberately narrow: prose edits to already-existing files plus one
advisory, non-failing probe warning and a patch-line release note. No runtime
dispatch behavior changes, no schema changes, no new families.

I confirmed every scope-target named in §6 exists and that the quoted "current
state" claims are accurate:

- `docs/adopter-v1-10-0-upgrade-guide.md` does say "no immediate intent rewrite
  required" (heading, L68) and "You can stop here." (L83) — the two phrases the
  proposal wants to qualify.
- `tokens.md` defines `<CLI_AGY?>`, `<CLI_AGY_DISABLE?>`, `<CLI_AGY_TIMEOUT?>`,
  and `<CLI_GEMINI?>` (L175-178) and already records that AGY counts as
  `family: gemini` / `provider_equivalence_class: google` and cannot count
  toward strict-P3 — directly supporting the §9 "one provider slot" criterion.
- `scripts/verify-family-dispatch.sh` rejects `family: agy` (L2385-2396).
- `scripts/cli-probe.sh` already probes both AGY and Gemini CLI (L4-23).
- `scripts/llm-dev` has a `doctor` subcommand (L365 `cmd_doctor`), so §6.2's
  "thread through `scripts/llm-dev doctor`" is mechanically feasible.
- `docs/specs/reviewer-failure-modes-quickref.md` and
  `templates/02-phase-dispatch-handoff.md` exist as edit targets.

No capability, resource, or authority gaps. The only new surface
(`LLM_DEV_PROBE_DATE` test override) follows the existing `LLM_DEV_*`
convention (`LLM_DEV_AGY_DISABLE`, `LLM_DEV_AGY_TIMEOUT`, `LLM_DEV_TEST_FIXTURE`).

## Product-Lens Findings

Adversarial posture: is this the right thing to build?

| ID | Description | Location | Evidence | Disagreement with Technical lens? |
|----|-------------|----------|----------|------------------------------------|
| PR-P-1 | Strong problem-solution fit. The real gap is operator *guidance* drifting out of date, not runtime mechanics — the proposal correctly separates "schema compatibility" (stable) from "operational viability" (now stale). Building docs+diagnostics rather than a behavior change is the right altitude. | proposal §1, §4, §5 | direct-run | no |
| PR-P-2 | Review Question #1 (should the wrapper *refuse* new consumer/free Gemini-direct dispatch after cutoff?) is a genuine product fork left open. The proposal's implicit answer — docs+diagnostics only, with Non-Goal "no silent runtime promotion" — is the conservative, correct default, but it should be explicitly settled in the spec rather than left as a question. | proposal §7, §10.1 | direct-run | no |
| PR-P-3 | The entire proposal rests on a single external source (one Google blog URL) for a dated operational claim shipped to adopters. The cutoff date drives a date-gated code warning. A reviewer cannot confirm the date from the repo. Not direction-changing, but the spec must pin the date with an explicit access date and ideally a second corroborating reference. | proposal §2, frontmatter `external_references` | static-inspection | no |
| PR-P-4 | "Consumer/free AGY-required after June 18, 2026" risks over-stating for adopters whose individual Gemini CLI access is entitled through a non-consumer channel (Review Q3). The proposal already hedges ("treated as"), and §6.1 marks legacy controls as enterprise/paid — acceptable. Persona nuance is a defer, not a blocker. | proposal §5.2, §10.3 | static-inspection | no |

## Technical-Lens Findings

Alignment posture: is the approach sound and consistent with prior decisions?

| ID | Description | Location | Evidence | Disagreement with Product lens? |
|----|-------------|----------|----------|----------------------------------|
| PR-T-1 | Strongly aligned with the v1.10.0 AGY architecture. The single-Google-slot invariant is preserved and is an explicit acceptance criterion (§9). `tokens.md` L176 already encodes exactly this, so the doc edits reinforce rather than contradict the established model. Directly closes Review Q5. | proposal §9; tokens.md L176 | direct-run | no |
| PR-T-2 | The probe change is advisory and non-failing, gated on date + (AGY missing/unhealthy) + Gemini present. This is the correct conservative design: it cannot break entitled enterprise/paid Gemini CLI hosts, and it preserves cli-probe's 0-setup / no-billable-request posture (cli-probe.sh L4). The stated guard against "failing solely because of the date" is the right risk control (§8). | proposal §6.2, §8 | direct-run | no |
| PR-T-3 | `LLM_DEV_PROBE_DATE` for deterministic, clock-free testing is naming-consistent with existing `LLM_DEV_*` vars and the `LLM_DEV_TEST_FIXTURE` pattern. Sound and testable; satisfies the §9 "testable without changing the system clock" criterion. Spec should specify date format + parse-failure behavior (fall back to real date, never crash the probe). | proposal §6.2 | direct-run | no |
| PR-T-4 | **Provenance gap (structural).** §11 states Claude "returned Approve in `review-board/...-claude-review-r2.md`," but that file does **not** exist in the working tree. The dispatch intent's own scope says earlier attempts "were invalidated by artifact materialization," which is consistent with r2 never materializing — so §11 asserts an auditable prior verdict that cannot be audited. The spec/proposal should correct §11 to reflect the actual artifact state (this r3 is the first materialized Claude verdict) or drop the unverifiable claim. | proposal §11; `ls review-board/` | direct-run | no |

## Product-vs-Technical Disagreements

| Product lens says | Technical lens says | Resolution required before A? |
|-------------------|---------------------|------------------------------|
| (none) | (none) | No |

Both lenses agree: the direction is correct, the scope is conservative, and the
findings are should-fix refinements rather than direction-changers. The
highest-signal finding (PR-T-4) is a provenance/traceability issue, not a
product-vs-technical conflict.

## Scope Sanity

Sized correctly for a single deliverable. The only code change is one advisory
probe warning; everything else is prose edits across files that already exist,
plus a patch-line release note. The diagnostic and the docs are tightly
coupled — the probe warning operationally enforces the same guidance the docs
state — so splitting docs from diagnostics would fragment one coherent
"impact response" without benefit. No split recommended. No deliverable
boundaries are crossed (no runtime promotion, no provider-cardinality change,
no Gemini removal — all explicit Non-Goals in §7).

## Reviewer Diversity Check

Pre-A.proposal 2-lens configuration (playbook §13.4): this session applied both
the product (adversarial) and technical (alignment) lenses. Reviewer family is
`claude`; author family is `codex`. No self-review conflict — proceed. P3's
≥3-family floor does not apply at the pre-A decision point (Template 16 / P3
pre-A carve-out).

## Unknowns Worth Resolving Before Phase A

- **resolve-during-A** — Review Q1: docs+diagnostics only vs. a wrapper refusal
  of new consumer/free Gemini-direct dispatch. Proposal defaults to docs-only;
  record that decision explicitly in the spec (PR-P-2).
- **resolve-during-A** — External date pinning: the spec must cite the cutoff
  date with an explicit access date and, ideally, a corroborating source, since
  it gates shipped guidance and a code warning (PR-P-3).
- **resolve-during-A** — §11 provenance correction: align the proposal's
  "Review Status" with the artifacts that actually exist (PR-T-4).
- **resolve-during-A** — Review Q4: release line (v1.12.x vs next planned line).
  Pure sequencing; does not change spec content.
- **resolve-during-A** — `LLM_DEV_PROBE_DATE` date-format + parse-failure
  semantics (PR-T-3).
- **defer** — Review Q3 persona nuance for non-enterprise entitled individuals
  (PR-P-4). Hedged wording already handles it; not material to the spec.

No `must-resolve-pre-A` blockers: none of the above changes the proposed
direction or prevents writing the spec.

## Verdict
Approve

Justification:

Approve maps to Template 16's **Proceed to Phase A**. The proposal has clean
problem-solution fit (PR-P-1), is tightly aligned with the established v1.10.0
single-Google-slot AGY architecture (PR-T-1), and chooses a conservative,
non-breaking design — advisory probe warning plus prose, with runtime
compatibility explicitly preserved (PR-T-2, §7 Non-Goals). Every scope-target
file and every "current state" claim I checked verifies against the working
tree. The findings that remain are should-fix refinements tractable in a single
spec pass: the §11 provenance correction (PR-T-4, the one structural item),
explicit pinning of the external cutoff date (PR-P-3), and recording the
docs-only-vs-refusal decision (PR-P-2). None is a BUG-class blocker or a
product-vs-technical conflict, so the proposal is ready to advance with these
carried as `resolve-during-A` items.

## Notes

Round 3. Per playbook §13.5, this round is not an escalation candidate: the
review converged on an Approve with concrete, tractable §6 unknowns, so neither
Split nor Abandon applies. Findings were identifiable on the first pass, so the
Round-3 "no finding after two passes" halt condition does not trigger.

One artifact-hygiene note for the orchestrator beyond the proposal itself: the
proposal's §11 references `gemini-cli-consumer-cutoff-impact-response-proposal-claude-review-r2.md`,
which is absent from `review-board/`. This r3 artifact is the first materialized
Claude proposal verdict for this deliverable. The Gemini-via-AGY peer review
(`...-gemini-agy-review-r2`) remains pending in the dispatch intent; remember the
AGY ↔ F35 stdout-shape caveat for any verdict-shaped Gemini dispatch — if that
review must produce a verdict through AGY, prefer Gemini-direct
(`--expected-cli gemini` / `legacy_execution_cli_override_reason`) to avoid the
F35 gate.
