---
id: llm-dev-workflow-visualization
type: reference
status: active
scope: framework
created: 2026-05-04
concepts:
  - workflow-visualization
  - phase-state-machine
  - review-board
  - orchestrator-dispatch
  - model-diversity
depends_on:
  - llm-development-playbook
  - phase_1_orchestrator_runbook
---

# LLM-Dev Framework: End-to-End Workflow Visualization

> **Source documents:** `docs/reference/llm-development-playbook.md`, `frameworks/llm-dev-v1/framework.md`, `ops/phase-1-orchestrator-runbook.md`

---

## What It Is

The **llm-dev framework** is an adaptive multi-agent workflow for LLM-augmented software development. It uses **intentional model diversity** (Claude, Codex, Gemini) and **role differentiation** (Peer, Alignment, Adversarial) to catch issues that single-model workflows miss. Currently at **v1.4.2+**, the framework has been battle-tested across 8+ release cycles with hundreds of review artifacts.

### Core Design Principles

| # | Principle | One-Liner |
|---|-----------|-----------|
| P1 | Orchestrator/Worker Separation | Orchestrator dispatches, never authors artifacts |
| P2 | Evidence Discipline | Every claim needs `file:line` citations |
| P3 | Model Diversity (Strict) | ≥3 non-author model families per review board |
| P4 | Three-Lens Review | Peer + Alignment + Adversarial, never interchangeable |
| P5 | Evidence-Weighted Consensus | One evidence-backed blocker > two unsupported approvals |
| P10 | One Role Per Session | No role-switching mid-session |
| P14 | Model-Selection Exclusion | No orchestrator picks models for other families |

---

## End-to-End Phase State Machine

```mermaid
flowchart TD
    subgraph PreA["Pre-Phase A (Optional)"]
        direction TB
        PA1["🔍 -A.proposal<br/>Validate new direction"]
        PA2["📋 -A.triage<br/>Categorize findings pile"]
        PA3["👁 -A.validation<br/>Observe deployed code"]
    end

    P0["📐 Phase 0: Scope Lock<br/>Paths, forbidden paths, cardinality, gates"]

    subgraph PhaseA["Phase A: Spec Development"]
        A1["A.1 Gather Inputs<br/>Roadmap, architecture, prior decisions"]
        A2["A.2 Scope the Work<br/>5-15 files, 2-3 sentences, 0-3 open Qs"]
        A3["A.3 Research Open Questions<br/>Codebase investigation, prototypes"]
        A4["A.4 Write Spec v1.0<br/>Developer test: can they implement w/o questions?"]
        A5["A.5 Self-Review<br/>Structural checklist + 2 diagrams required"]
        A1 --> A2 --> A3 --> A4 --> A5
    end

    subgraph PhaseB["Phase B: Spec Review"]
        B1["B.1 Review Board (Parallel × 3 families)<br/>🟢 Peer  🔵 Alignment  🔴 Adversarial"]
        B2["B.2 Meta-Consolidation<br/>Canonical verdict from 3 family verdicts"]
        B3["B.3 CA Response<br/>Accept/Reject each blocker → Spec v1.1"]
        B4["B.4 Verification (conditional)<br/>Only if CA rejected recommendations"]
        B1 --> B2 --> B3 --> B4
    end

    GATE1{{"⛩️ GATE 1<br/>Spec Approved"}}

    subgraph PhaseC["Phase C: Implementation"]
        C0["C.0 CA Investigation (conditional)<br/>Verify assumptions vs. actual codebase"]
        C1["C.1 CA Writes Impl Prompt<br/>File-by-file instructions, test reqs"]
        C2["C.2 Developer Implements<br/>Follow prompt literally, commit at checkpoints"]
        C3["C.3 PR Created<br/>Title, description, all tests passing"]
        C0 --> C1 --> C2 --> C3
    end

    subgraph PhaseD["Phase D: Code Review"]
        D1["D.1 CA First-Pass<br/>Tests pass? Spec compliance? Scope creep?"]
        D2["D.2 Review Board (Parallel × 3 families)<br/>🟢 Peer  🔵 Alignment  🔴 Adversarial"]
        D3["D.3 Meta-Consolidation<br/>Canonical verdict + required actions for dev"]
        D4["D.4 Developer Fixes (if needed)<br/>One commit per logical fix"]
        D5["D.5 Adversarial Verification (× 3)<br/>Confirm fixes, check regressions"]
        D6["D.6 Final Approval Gate<br/>≥10 yes/no prerequisite items"]
        D1 --> D2 --> D3
        D3 -->|Needs Fixes| D4 --> D5 --> D6
        D3 -->|Ready to Merge| D6
    end

    GATE2{{"⛩️ GATE 2<br/>Merge Approved"}}

    subgraph PostMerge["Post-Merge"]
        M1["🔀 Merge (--no-ff)"]
        M2["🏷️ Tag"]
        M3["✅ Post-merge validation"]
        M4["📝 Closure log + tracker close"]
        M5["🧹 Worker branch cleanup"]
        M1 --> M2 --> M3 --> M4 --> M5
    end

    subgraph PhaseE["Phase E: Retrospective"]
        E1["📊 Retrospective Report<br/>Learnings fed back to framework"]
    end

    PA1 -->|Proceed| P0
    PA1 -->|Revise/Split| P0
    PA2 -->|In-scope work| P0
    PA3 -->|Revised plan| P0
    P0 --> PhaseA
    PhaseA --> PhaseB
    PhaseB --> GATE1
    GATE1 --> PhaseC
    PhaseC --> PhaseD
    PhaseD --> GATE2
    GATE2 --> PostMerge
    PostMerge --> PhaseE

    PhaseB -->|Major issues| PhaseA
    PhaseD -->|Major issues| PhaseC
```

---

## Review Board Detail: How the Three-Lens Model Works

```mermaid
flowchart LR
    subgraph Input
        SPEC["Artifact Under Review<br/>(Spec or PR Diff)"]
    end

    subgraph Board["Review Board (Parallel Dispatch)"]
        direction TB
        PEER["🟢 PEER<br/>Claude Sonnet<br/><br/>Is this good?<br/>Completeness, quality,<br/>UX, clarity"]
        ALIGN["🔵 ALIGNMENT<br/>Codex<br/><br/>Does this follow rules?<br/>Architecture, roadmap,<br/>constraints, compatibility"]
        ADV["🔴 ADVERSARIAL<br/>Gemini<br/><br/>How does this fail?<br/>Edge cases, security,<br/>assumptions, regressions"]
    end

    subgraph Consolidation["Meta-Consolidation"]
        META["🟡 META-CONSOLIDATOR<br/>Codex<br/><br/>Evidence-weighted adjudication:<br/>• 1 evidence-backed blocker > 2 approvals<br/>• Unsupported blockers → should-fix<br/>• Contradictions resolved by reading source"]
    end

    subgraph Output
        VERDICT["📋 Canonical Verdict<br/>Blocking / Should-Fix / Minor<br/>with Required Actions"]
    end

    SPEC --> PEER & ALIGN & ADV
    PEER --> META
    ALIGN --> META
    ADV --> META
    META --> VERDICT
```

---

## Orchestrator Dispatch Architecture

```mermaid
sequenceDiagram
    participant User as 👤 Jonathan
    participant Orch as 🎯 Orchestrator<br/>(Claude Code)
    participant Claude as ☁️ Claude<br/>(claude -p)
    participant Codex as 🔧 Codex<br/>(codex exec)
    participant Gemini as 💎 Gemini<br/>(gemini -p)
    participant Git as 🔀 Git/GitHub

    Note over Orch: Auth Preflight (§7)
    Orch->>Claude: claude --version ✓
    Orch->>Codex: codex --version ✓
    Orch->>Gemini: gemini -p "echo ok" ✓
    Orch->>Git: gh auth status

    Note over Orch: Phase A: Spec
    Orch->>Claude: Dispatch spec-author prompt
    Claude-->>Orch: Spec v1.0 artifact
    Orch->>Orch: Validate (wc -l, rg sections, ≥2 mermaid)

    Note over Orch: Phase B: Parallel Spec Review
    par 3 model families
        Orch->>Claude: B.1 Peer review prompt
        Orch->>Codex: B.1 Alignment review prompt
        Orch->>Gemini: B.1 Adversarial review prompt
    end
    Claude-->>Orch: Verdict-claude.md
    Codex-->>Orch: Verdict-codex.md
    Gemini-->>Orch: Verdict-gemini.md

    Orch->>Codex: B.2 Meta-consolidation prompt
    Codex-->>Orch: Canonical verdict.md

    Orch->>Claude: B.3 CA Response prompt
    Claude-->>Orch: Spec v1.1 + Response

    Note over Orch: ⛩️ GATE 1 — Spec Approved

    Note over Orch: Phase C: Implementation
    Orch->>Claude: C.0 Investigation (verify assumptions)
    Claude-->>Orch: Investigation findings
    Orch->>Codex: C.1 Implementation prompt
    Codex-->>Orch: Code + Tests
    Orch->>Git: Create Draft PR

    Note over Orch: Phase D: Parallel Code Review
    Orch->>Claude: D.1 CA First-Pass
    Claude-->>Orch: Ready for Review Board

    par 3 model families
        Orch->>Claude: D.2 Peer code review
        Orch->>Codex: D.2 Alignment code review
        Orch->>Gemini: D.2 Adversarial code review
    end

    Orch->>Codex: D.3 Code Meta-consolidation
    Codex-->>Orch: Canonical code verdict

    alt Needs Fixes
        Orch->>Codex: D.4 Fix prompt
        Codex-->>Orch: Fix commits
        par D.5 Verification × 3
            Orch->>Claude: D.5 Verify
            Orch->>Codex: D.5 Verify
            Orch->>Gemini: D.5 Verify
        end
    end

    Orch->>Claude: D.6 Final Approval Gate
    Claude-->>Orch: ≥10 yes/no items → APPROVED

    Note over Orch: ⛩️ GATE 2 — Merge Approved

    Orch->>Git: Merge (--no-ff) + Tag
    Orch->>Orch: Post-merge validation + cleanup
```

---

## Model Family Assignment Matrix

The default assignment pattern, calibrated across 8+ deliverables:

| Phase | Role | Default Family | CLI Command | Why |
|-------|------|---------------|-------------|-----|
| A | CA Spec Author | **Claude** | `claude -p --effort high` | Strong reasoning, synthesis, planning |
| B.1 (Peer) | Reviewer | **Claude** | `claude -p` | Quality, completeness assessment |
| B.1 (Alignment) | Reviewer | **Codex** | `codex exec --full-auto` | Constraint checking, consistency |
| B.1 (Adversarial) | Reviewer | **Gemini** | `gemini -p --approval-mode auto_edit` | Edge cases, breaking, independent perspective |
| B.2 | Meta-Consolidator | **Codex** | `codex exec --full-auto` | Strong adjudication, depth |
| B.3 | CA Response | **Claude** | `claude -p` | Decision synthesis |
| C | Implementer | **Codex** | `codex exec --full-auto` | Implementation, code generation |
| D.1 | CA First-Pass | **Claude** | `claude -p` | Quick pass review |
| D.2 | Code Review Board | Claude/Codex/Gemini | (parallel × 3) | Cross-model code review |
| D.3 | Code Meta-Consolidator | **Codex** | `codex exec` | Code verdict adjudication |
| D.4 | Fix Worker | **Codex** | `codex exec` | Apply fixes from verdict |
| D.5 | Adversarial Verifier | Claude/Codex/Gemini | (parallel × 3) | Confirm fixes, check regressions |
| D.6 | Final Approval | **Claude** | `claude -p --effort high` | Structured gate checklist |

---

## Lifecycle Mode Labels

Every deliverable runs under exactly one mode:

```mermaid
flowchart TD
    DEC{"What kind of work?"}
    
    FL["🏛️ framework lifecycle<br/>Full A → B → C → D → E<br/>All backing artifacts produced<br/>Only label that can claim<br/>framework certification"]
    
    OD["🚀 outside-framework<br/>direct implementation<br/>Ships code without lifecycle<br/>May reference framework docs<br/>MUST NOT use framework<br/>execution wording"]
    
    PR["🔄 product-recovery review<br/>Retroactive review of<br/>non-framework work<br/>Explicitly disclaims<br/>framework certification"]
    
    DEC -->|"Known-scope deliverable"| FL
    DEC -->|"Quick ship, no lifecycle"| OD
    DEC -->|"Reviewing existing commits"| PR
```

---

## Branch & Worktree Architecture

```mermaid
gitgraph
    commit id: "main (baseline)"
    branch phase-1/deliverable-NN-slug
    checkout phase-1/deliverable-NN-slug
    commit id: "Phase A: spec v1.0"
    
    branch phase-1/deliverable-NN-slug-b-claude
    commit id: "B.1 Claude verdict"
    
    checkout phase-1/deliverable-NN-slug
    branch phase-1/deliverable-NN-slug-b-codex
    commit id: "B.1 Codex verdict"
    
    checkout phase-1/deliverable-NN-slug
    branch phase-1/deliverable-NN-slug-b-gemini
    commit id: "B.1 Gemini verdict"
    
    checkout phase-1/deliverable-NN-slug
    commit id: "B.2 Canonical verdict"
    commit id: "B.3 Spec v1.1"
    commit id: "Phase C: implementation"
    
    branch phase-1/deliverable-NN-slug-d2-claude
    commit id: "D.2 Claude code review"
    
    checkout phase-1/deliverable-NN-slug
    branch phase-1/deliverable-NN-slug-d2-codex
    commit id: "D.2 Codex code review"
    
    checkout phase-1/deliverable-NN-slug
    branch phase-1/deliverable-NN-slug-d2-gemini
    commit id: "D.2 Gemini code review"
    
    checkout phase-1/deliverable-NN-slug
    commit id: "D.3 Code verdict"
    commit id: "D.4 Fixes (if needed)"
    commit id: "D.6 Final approval"
    
    checkout main
    merge phase-1/deliverable-NN-slug id: "Merge (--no-ff)" tag: "phase-1-dNN-slug"
```

---

## Artifact Flow Through Phases

| Phase | Input Artifacts | Output Artifacts | Location |
|-------|----------------|-----------------|----------|
| **0** | Roadmap, requirements | Scope lock (paths, forbidden, cardinality) | Project memory |
| **A** | Scope lock, architecture, prior specs | `*-spec-v1.0.md` (≥2 diagrams) | `docs/atom/` |
| **B.1** | Spec v1.0 | 3× family verdicts + 9 reviewer drafts | `docs/reviews/` |
| **B.2** | 3× family verdicts | Canonical verdict (`*-B-verdict.md`) | `docs/reviews/` |
| **B.3** | Canonical verdict | Spec v1.1 + CA Response | `docs/atom/` |
| **C** | Spec v1.1 | Implementation code + tests | Source tree |
| **D.1** | PR diff | CA first-pass review | PR comments |
| **D.2** | PR diff | 3× code family verdicts | `docs/reviews/` |
| **D.3** | 3× code verdicts | Canonical code verdict + fix list | `docs/reviews/` |
| **D.4** | Fix list | Fix commits + fix summary | PR branch |
| **D.5** | Fix commits | 3× verifier reports | `docs/reviews/` |
| **D.6** | All artifacts | Final approval (≥10 yes/no items) | `docs/reviews/` |
| **E** | Merged deliverable | Retrospective report | `docs/retros/` |

---

## Decision Matrix: When Issues Survive Review

```mermaid
flowchart TD
    ISSUE["Issue surfaces at D.5<br/>(after Round 2 fixes)"]
    
    TYPE{"Issue Type?"}
    
    FACTUAL["Factual error<br/>by reviewer"]
    LEGIT["Legitimate<br/>bug/gap found"]
    STYLE["Style/preference<br/>disagreement"]
    SCOPE["Scope expansion<br/>request"]
    
    OVERRIDE["Override with evidence<br/>(any severity)"]
    CRIT_FIX["Fix (back to D.4)"]
    CA_DEC["CA decides<br/>(10-min gut check)"]
    NOTE["Note and proceed"]
    REJECT["Reject"]
    ESCALATE["⚠️ Escalate to Phase A<br/>(problem is scope, not execution)"]
    
    ISSUE --> TYPE
    TYPE --> FACTUAL --> OVERRIDE
    TYPE --> LEGIT
    LEGIT -->|Critical| CRIT_FIX
    LEGIT -->|Major| CRIT_FIX
    LEGIT -->|Minor| CA_DEC
    TYPE --> STYLE --> NOTE
    TYPE --> SCOPE --> REJECT
    
    CRIT_FIX -->|"Still unresolved<br/>after Round 2"| ESCALATE
```

---

## Key Innovation: Evidence-Weighted Consensus (P5)

The framework's meta-consolidation step is **not** a vote counter. This is the critical differentiator:

```mermaid
flowchart LR
    subgraph Verdicts["3 Family Verdicts"]
        V1["✅ Claude: APPROVE"]
        V2["✅ Codex: APPROVE"]
        V3["❌ Gemini: BLOCKER<br/>file:line evidence +<br/>reproduction steps"]
    end
    
    subgraph Meta["Meta-Consolidator Decision"]
        CHECK{"Evidence<br/>attached?"}
        KEEP["🛑 BLOCKER PRESERVED<br/>Evidence > arithmetic"]
        DOWN["⬇️ Downgrade to Should-Fix<br/>No evidence = preference"]
    end
    
    V3 --> CHECK
    CHECK -->|"Yes: file:line +<br/>reproduction"| KEEP
    CHECK -->|"No evidence"| DOWN
    
    style KEEP fill:#ff4444,color:white
    style DOWN fill:#ffaa00,color:black
```

> **A valid single-team blocker can override two approvals. Consensus is evidence, not arithmetic.**

---

## Summary

The llm-dev framework orchestrates a **4-phase lifecycle** (Spec → Review → Implement → Code Review) with two hard gates, enforced by a dedicated orchestrator that dispatches headless CLI workers across **3 model families** (Claude, Codex, Gemini). The core value proposition is that **model diversity + role differentiation + evidence discipline** catches issues that any single-model workflow would miss — validated across 700+ documents and 8+ release cycles in the johnny-os project.
