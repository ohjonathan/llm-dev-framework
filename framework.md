---
id: framework
version: 1.0.0
role: doctrine
audience: [orchestrator, worker, human-operator]
---

# LLM Development Framework — Doctrine

This document defines the invariant principles of the framework. Templates
reference the principles below by number (e.g., "P3 applies"). Keep principles
small, unambiguous, and testable.

The framework runs on two foundational ideas:

- **Model diversity catches what single-model review misses.** Different
  model families produce different risk thresholds, not just more prose.
- **Evidence is the currency of consensus.** A verdict without file:line
  citations and reproduction is a preference, not a finding.

---

## Roles

| Role                 | Purpose                                                                      |
|----------------------|------------------------------------------------------------------------------|
| **Orchestrator**     | Owns phase state, branch hygiene, worker dispatch, gate validation, tracker. Never authors deliverable artifacts. |
| **Worker (Author)**  | Produces a deliverable artifact under a binding session contract.            |
| **Worker (Peer)**    | Reviews for quality: "Is this good?"                                         |
| **Worker (Alignment)**| Reviews for compliance: "Does this match approved docs?"                    |
| **Worker (Adversarial)**| Reviews for failure: "How does this fail?"                                |
| **Meta-Consolidator** | Adjudicates family verdicts into a canonical verdict. Preserves supported blockers; downgrades unsupported ones. |
| **Verifier**         | Confirms fixes did not regress and that the fix addresses the finding.       |
| **Final-Approval Gate** | Runs a structured yes/no prerequisite checklist before merge.             |

A single worker session holds exactly one role. Role fatigue and blind spots
emerge when one session carries more than one. See P10.

---

## Phase state machine

```
┌───────┐   ┌───────────┐   ┌───────────────┐   ┌─────────────┐   ┌─────────────┐   ┌─────────┐
│ 0 Scope│──▶│ A Spec     │──▶│ B Spec Review │──▶│ C Implement │──▶│ D Code Rev. │──▶│ E Retro │
└───────┘   └───────────┘   └───────────────┘   └─────────────┘   └─────────────┘   └─────────┘
                │                    │                    │                │
                │                    ▼                    │                ▼
                │              Needs-fixes ─────┐         │         Needs-fixes ─────┐
                │                                ▼        │                          ▼
                └─────────── re-scope ◀── re-spec         └─────────── re-implement ◀┘
```

**Entry / exit criteria (summary).** Full exit criteria live in each template.

| Phase | Entry                                   | Exit                                                       |
|-------|-----------------------------------------|------------------------------------------------------------|
| 0     | New request or roadmap item             | Scope lock: paths, forbidden paths, cardinality, gates     |
| A     | Scope lock                              | Spec v1.0 with all mandatory sections + diagrams           |
| B     | Spec v1.0                               | Canonical verdict == "Approve" or escalate to A            |
| C     | Spec vN (approved)                      | Pull request against target branch with worker session log |
| D     | Pull request                            | Canonical verdict + final-approval gate passes → merge     |
| E     | Merged deliverable                      | Retrospective report; learnings fed back to framework      |

Phases B and D both run the three-lens review board (P4).

---

## Principles

<!-- Each principle cites its source in a provenance comment. Reader-facing prose stays clean. -->

### P1 — Orchestrator / worker separation (anti-collapse)

The orchestrator is forbidden to author deliverable artifacts. Workers are
forbidden to take orchestrator-only actions (merge, tag, close). When a worker
cannot proceed without orchestrator action, it halts and reports.

<!-- Provenance: D2 report §3 anti-collapse stanza -->

### P2 — Evidence discipline

Every worker claim is labeled with one of four evidence classes:

- `direct-run` — the worker executed the check
- `orchestrator-preflight` — the orchestrator executed it and reported the result
- `static-inspection` — derived from reading the artifact, not running it
- `not-run` — the check was not performed

Blocking findings require `direct-run` or `orchestrator-preflight` evidence
with file:line citations and a reproduction. Unsupported claims are downgraded
at consolidation (P5).

<!-- Provenance: D2 report §3 evidence labels; playbook §9.3 role instructions -->

### P3 — Model diversity

Every review board uses at least two model families. The same model family may
not hold more than one role on the same artifact in the same round. The author
model family may not also review its own authored artifact in that phase.

<!-- Provenance: playbook §2 intentional model diversity -->

### P4 — Three-lens review

The review board is Peer (quality), Alignment (compliance with approved docs),
and Adversarial (how does this fail). Role instructions are not interchangeable.
Each lens carries a mandatory stance:

- Peer: "Your job is to find problems. If you find none, look harder."
- Alignment: "Deviations from approved documents are issues, not style choices."
- Adversarial: "Your default stance is skeptical. The author rated this
  [RISK LEVEL]. Prove them wrong."

<!-- Provenance: playbook §9.3 literal role instructions -->

### P5 — Evidence-weighted consensus

A single-family blocker with file:line evidence and a reproduction overrides
two approvals. Consolidation is not arithmetic voting. The meta-consolidator:

- preserves blockers that carry evidence (P2), regardless of family count
- downgrades blockers that do not carry evidence to should-fix
- separates contradictions (workers disagree on facts) from blockers
- separates should-fix findings from merge blockers

<!-- Provenance: D2 report §3 blocker preservation rule -->

### P6 — Scope lock as mechanical guard

Scope is expressed as explicit path allowlists, forbidden-path lists, and
cardinality assertions (e.g., "matrix is 16×4"; "module exports exactly 3
functions"). Scope is enforced by runnable checks (`rg` / grep patterns, count
assertions), not by prose. Scope violations are automatic blockers.

<!-- Provenance: D2 report §3 scope lock, playbook §7 scope section -->

### P7 — Generated-file conflict policy

If only auto-generated files (e.g., context maps, indexes, lockfiles with
deterministic regeneration) conflict during merge: regenerate from the target
branch state. If any non-generated file conflicts: halt and report.

<!-- Provenance: D2 report §3 generated-file conflict policy -->

### P8 — Fresh-clone merge safety

Never merge from a workspace that is not guaranteed clean. Create a fresh
clone or worktree, validate it, merge there, push from there. Use
`--no-ff` so branch history preserves the full review trail.

<!-- Provenance: D2 report §3 merge safety -->

### P9 — Structured final-approval gate

Final approval is a yes/no prerequisite table, not a prose verdict. The
template (`07-final-approval-gate.md`) mandates ≥10 concrete yes/no items
covering tests, scope, canonical artifacts, regression guards, and branch
hygiene. One `no` means the gate fails.

<!-- Provenance: D2 report §3 "final approval not a vibe" -->

### P10 — One role per session

A worker session is bound to exactly one role for exactly one phase. The
session contract (`01-worker-session-contract.md`) names the role in its
identity block. Switching roles mid-session voids the contract and invalidates
the output.

<!-- Provenance: playbook §9 role fatigue; D2 report §3 role ownership -->

### P11 — Tracker ownership

A single tracker (CSV, markdown table, or equivalent) is the source of truth
for phase state. Each row names its owner: orchestrator-only or worker-writable.
Writes outside ownership are reverted. Parallel phases use per-phase rows, not
shared state.

<!-- Provenance: D2 report §3 tracker ownership violations -->

### P12 — Prompts are software

Prompt suites are versioned, reviewed, and validated before dispatch. Copied
prompts inherit stale identifiers, stale smoke checks, and stale scope locks;
prompt-clone hygiene is a first-class requirement. The manifest-driven
generator (see `manifest/generator-spec.md`) exists to eliminate hand-cloning.

<!-- Provenance: D2 report §3 "prompt suites are software artifacts" -->

---

## Artifact contracts

| Artifact            | Produced in | Owner role           | Storage                               |
|---------------------|-------------|----------------------|---------------------------------------|
| Spec vN             | A           | Author               | `<SPEC_DIR>/<DELIVERABLE_ID>-spec.md` |
| Family verdict      | B, D        | Peer/Alignment/Adversarial per family | `<REVIEWS_DIR>/<DELIVERABLE_ID>-<phase>-<family>-<role>.md` |
| Canonical verdict   | B, D        | Meta-Consolidator    | `<REVIEWS_DIR>/<DELIVERABLE_ID>-<phase>-verdict.md` |
| Fix summary         | B, D        | Author               | `<REVIEWS_DIR>/<DELIVERABLE_ID>-<phase>-fix-summary.md` |
| Final-approval gate | D (final)   | Final-Approval Gate  | `<REVIEWS_DIR>/<DELIVERABLE_ID>-final-approval.md` |
| Retrospective       | E           | Retrospective author | `<RETRO_DIR>/<DELIVERABLE_ID>-retro.md` |
| Incident postmortem | ad hoc      | Investigator         | `<INCIDENTS_DIR>/<DATE>-<slug>.md`    |

Every artifact carries frontmatter: `id`, `deliverable_id`, `phase`, `role`,
`family`, `evidence_labels_used`, `status`.

---

## Failure modes and framework remediations

| Failure mode (observed)                | Framework remediation                                     |
|----------------------------------------|-----------------------------------------------------------|
| Hardcoded smoke assertions drift       | Manifest-driven prompt suite (P12); cardinality asserted in manifest, never inlined |
| Tool CLI drifts mid-deliverable        | Template references `<DOC_INDEX_TOOL>` and per-phase dispatch preambles carry live CLI facts |
| Workers can't execute shell/git/tests  | `01-worker-session-contract.md` requires evidence-class labels (P2); orchestrator runs gates |
| Generated files conflict on merge      | P7 + merge-safety preflight in `00-orchestrator-runbook.md` |
| Tracker ownership violations           | P11 + explicit per-row ownership column                   |
| Approvals without evidence             | P5 blocker-preservation + meta-consolidator template enforces |
| Scope creep during implementation      | P6 scope lock with runnable `rg` / count guards           |
| Copied prompts carry stale identifiers | P12 + manifest generator spec                             |

---

## Out of scope for this framework

- Language/stack-specific test harnesses. The framework declares `<SMOKE_CHECKS>`
  as a token; the project fills it in.
- CI/CD pipeline integration. The framework assumes a human or orchestrator LLM
  drives dispatch; wiring into CI is project-specific.
- Auto-activation hooks (e.g., CLAUDE.md, AGENTS.md). The framework is
  tool-agnostic; activation is a project concern.
- Generator implementation. `manifest/generator-spec.md` defines what a
  generator must emit; building it is a v2 task.
