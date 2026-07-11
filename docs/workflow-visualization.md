---
id: workflow-visualization
type: reference
status: active
scope: framework
created: 2026-05-04
updated: 2026-07-09
concepts:
  - workflow-visualization
  - phase-state-machine
  - review-board
  - orchestrator-dispatch
  - model-diversity
  - antigravity-cli
  - provider-limited-fallback
  - blind-review-isolation
  - state-layer
  - route-resolution-fsm
  - shadow-equivalence
  - goal-cards
depends_on:
  - framework.md
  - playbook.md
  - templates/00-orchestrator-runbook.md
canonical_sources:
  - framework.md
  - playbook.md
  - README.md
  - CHANGELOG.md
---

# LLM-Dev Framework: End-to-End Workflow Visualization

> **Source documents:** [`framework.md`](../framework.md), [`playbook.md`](../playbook.md), [`README.md`](../README.md), [`CHANGELOG.md`](../CHANGELOG.md), plus [`templates/00-orchestrator-runbook.md`](../templates/00-orchestrator-runbook.md) and [`manifest/example-manifest.yaml`](../manifest/example-manifest.yaml).

> **Version context.** Current as of **v2.0.2** (released 2026-07-10; v2.0.1 released 2026-07-09; v2.0.0 "State layer, route planner & FSM-readiness" released 2026-07-06). The workflow *structure* is stable across releases; capabilities newer than a given release are labelled with the version that introduced them. Adopters pin a specific tag via `.llm-dev/config.yaml`; this doc tracks the canonical latest.

---

## What It Is

The **llm-dev framework** is an adaptive multi-agent workflow for LLM-augmented software development. It uses **intentional model diversity** and **role differentiation** (Peer, Alignment, Adversarial) to catch issues that single-model workflows miss. Review families are configurable — first-party **Claude, Codex, Gemini, GPT** plus (since v1.14.0) non-first-party **GLM** and **Qwen** served through OpenCode/Neuralwatt — of which at least three distinct non-author families staff every review board. The framework is consumed as a git-submodule adopter surface: `scripts/install-adopter.sh` adds `.llm-dev/framework` (pinned to a semver tag) and copies the repo-local `scripts/llm-dev` wrapper, which is the canonical entry point.

> **Substrate note.** *Family* (which model lineage produced the work) is the only strict-P3 cardinality axis, and is separate from how work is dispatched. Since **v1.10.0** the Gemini family dispatches through **Antigravity (`agy`)** by default; after Google's **2026-06-18** consumer/free Gemini-CLI serving cutoff (v1.12.1), `agy` is the normal path and `gemini -p` is the legacy/entitled path. AGY and Gemini-CLI still count as **one** `google` slot.
>
> **v1.14.0 routing tuple.** Route identity now separates `family` (lineage) from `serving_provider` (data/compliance boundary), `execution_cli` (receipt-producing tool), `wire_protocol`, and `evidence_trust_tier` (gates strict-P3 eligibility). **OpenCode**, **AGY**, **Claude Code Router**, **Z.ai**, and **Neuralwatt** are *substrates*, never families. Non-first-party routes are advisory by default; only a **named attestation profile** bound to a specific family can promote one to strict-P3. The first such profile, `neuralwatt-opencode-glm-5-2-v1`, promotes **GLM** only (`model glm-5.2`); **Qwen** stays advisory-only until a future Qwen profile exists. Operator route defaults live in `.llm-dev/routes.yaml` (`scripts/verify-route-profile.sh`) and are configuration, **not** lifecycle evidence.

### Core Design Principles

The canonical set is **P1–P18**. The originally-highlighted seven (P1–P5, P10, P14) are unchanged; the full set:

| # | Principle | One-Liner |
|---|-----------|-----------|
| P1 | Orchestrator/Worker Separation | Orchestrator dispatches and owns git authority; workers author artifacts and never merge/tag/close; a blocked worker halts and reports |
| P2 | Evidence Discipline | Every claim carries an evidence class (direct-run / orchestrator-preflight / static-inspection / not-run); blockers need direct-run or preflight with `file:line` + reproduction |
| P3 | Model Diversity (Strict) | ≥3 non-author model families per review board; author family excluded from reviewing its own artifact |
| P4 | Three-Lens Review | Peer + Alignment + Adversarial stances, never interchangeable |
| P5 | Evidence-Weighted Consensus | One evidence-backed blocker > two unsupported approvals; consolidation is not arithmetic voting |
| P6 | Scope Lock as Mechanical Guard | Scope = path allowlists, forbidden paths, cardinality assertions — enforced by runnable checks, not prose |
| P7 | Generated-File Conflict Policy | If only auto-generated files conflict, regenerate; any hand-authored conflict halts |
| P8 | Fresh-Clone Merge Safety | Merge from a fresh clone/worktree; `--no-ff` to preserve the review trail |
| P9 | Structured Final-Approval Gate | D.6 is a yes/no prerequisite table with ≥10 concrete items; one "no" fails the gate |
| P10 | One Role Per Session | A worker session is bound to one role for one phase; no role-switching mid-session |
| P11 | Tracker Ownership | One tracker is the source of truth; each row names its owner; out-of-ownership writes are reverted |
| P12 | Prompts Are Software | Prompt suites are versioned, manifest-generated, reviewed, and validated before dispatch |
| P13 | Self-Review Caveats *(v1.3+)* | Same-family-multi-role overlap must be mechanically declared (`self_review_caveats[]`) and flagged; the D.4 fix-author is excluded from overlap detection |
| P14 | Model-Selection Exclusion *(v1.3+)* | No orchestrator picks model versions for another provider family; resolved mechanically via `--model auto` |
| P15 | Watch-Item Carry-Forward *(v1.4+)* | A manifest may declare a NORMATIVE invariant the review chain re-attests (CLEAN/BREACHED) every round; BREACHED is blocker-grade |
| P16 | Escalation-Only Advisory-Adversarial *(v1.4+)* | Optional `advisory_sidecars[]` surface findings the formal lenses miss — advisory only, never a stealth formal seat |
| P17 | Two-Phase Commit for Lifecycle Services *(v1.4+)* | Services that mutate state + emit events use Phase 1 (atomic state+event) / Phase 2 (best-effort side effects), or document variance |
| P18 | Lifecycle-Backing Integrity *(v1.4.1+)* | A "framework lifecycle" claim must produce every backing artifact; `verify-lifecycle-claim.sh` rejects hollow/missing/under-diverse receipts |

> **P3 stays strict.** "≥3 non-author families" is the only **full** certification path. The sole exception is the named, **warning-only** `provider-limited-review-exception`, which requires explicit user authorization and never certifies strict P3.

---

## End-to-End Phase State Machine

The canonical machine is `0 → A → B → C → D → E`. Sub-step numbering below follows the role table and the canonical example manifest.

```mermaid
flowchart TD
    subgraph PreA["Pre-Phase A (Optional, v1.1+)"]
        direction TB
        PA1["🔍 -A.proposal<br/>Validate a new direction"]
        PA2["📋 -A.triage<br/>Categorize a findings pile"]
        PA3["👁 -A.validation<br/>Observe deployed code"]
    end

    P0["📐 Phase 0: Scope Lock<br/>Paths, forbidden paths, cardinality, gates"]

    subgraph PhaseA["Phase A: Spec Development (Template 12)"]
        A1["A.1 Gather Inputs<br/>Roadmap, architecture, prior decisions"]
        A2["A.2 Scope the Work<br/>Tight path/file budget, open questions"]
        A3["A.3 Research Open Questions<br/>Codebase investigation, prototypes"]
        A4["A.4 Write Spec v1.0<br/>10 mandatory sections + ≥2 diagrams"]
        A5["A.5 Self-Review<br/>Five-criterion self-review block"]
        A1 --> A2 --> A3 --> A4 --> A5
    end

    subgraph PhaseB["Phase B: Spec Review"]
        B1["B.1 Review Board (parallel × 3 families)<br/>🟢 Peer 🔵 Alignment 🔴 Adversarial<br/>+ 🟣 Product if user-facing"]
        B3["B.3 Meta-Consolidation<br/>Canonical verdict (or orchestrator fast-path if unanimous)"]
        BR["Author addresses blockers → Spec v1.1"]
        B2["B.2 Re-review round (conditional)<br/>After the spec incorporates B.1 findings"]
        B1 --> B3 --> BR
        BR -->|Needs another round| B2 --> B3
    end

    GATE1{{"⛩️ GATE 1<br/>Spec Approved"}}

    subgraph PhaseC["Phase C: Implementation (Template 13)"]
        C1["Impl Author = author family<br/>Verify assumptions vs codebase, implement spec,<br/>commit at checkpoints"]
        C2["PR created<br/>Tests passing + worker session log"]
        C1 --> C2
    end

    subgraph PhaseD["Phase D: Code Review"]
        D1["D.1 First-Pass (optional)<br/>Single peer-lens reviewer: tests pass? spec compliance? scope creep?"]
        D2["D.2 Review Board (parallel × 3 families)<br/>🟢 Peer 🔵 Alignment 🔴 Adversarial (+ 🟣 Product)"]
        D3["D.3 Meta-Consolidation<br/>Canonical verdict + required actions"]
        D4["D.4 Fix Author = author family<br/>One commit per logical fix"]
        D5["D.5 Verifiers (× 3 non-author families)<br/>Confirm each blocker closed, check regressions"]
        D6["D.6 Final-Approval Gate<br/>≥10 yes/no items across 6 mandatory categories; one 'no' fails"]
        D1 --> D2 --> D3
        D3 -->|Needs Fixes| D4 --> D5 --> D6
        D3 -->|Ready to Merge| D6
    end

    GATE2{{"⛩️ GATE 2<br/>Merge Approved"}}

    subgraph PostMerge["Post-Merge / Release"]
        M1["🔀 Merge --no-ff from a fresh clone/worktree (P8)"]
        M2["🏷️ Release actions (default: deferred to maintainer)<br/>git commit / tag / push / GitHub release / issue closure"]
        M3["🧹 Doc-index archive + tracker close"]
        M1 --> M2 --> M3
    end

    subgraph PhaseE["Phase E: Retrospective (Template 08)"]
        E1["📊 Retrospective Report<br/>Learnings fed back to the framework"]
    end

    PA1 -->|Proceed / Revise / Split| P0
    PA2 -->|In-scope work| P0
    PA3 -->|Revised plan| P0
    P0 --> PhaseA
    PhaseA --> PhaseB
    BR -->|Approved| GATE1
    GATE1 --> PhaseC
    PhaseC --> PhaseD
    PhaseD --> GATE2
    GATE2 --> PostMerge
    PostMerge --> PhaseE

    PhaseB -->|Spec-defect loop| PhaseA
    PhaseD -->|Major issues| PhaseC
```

> **A *round*** is one full board pass on a single artifact version: three family verdicts (Peer/Alignment/Adversarial) from three distinct non-author families, plus one canonical verdict. A phase may contain multiple rounds; `B.2`/`D` re-rounds are conditional, not mandatory.

---

## Review Board Detail: How the Three-Lens Model Works

```mermaid
flowchart LR
    subgraph Input
        SPEC["Artifact Under Review<br/>(Spec or PR Diff)"]
    end

    subgraph Board["Review Board (Parallel Dispatch)"]
        direction TB
        PEER["🟢 PEER<br/>'Is this good?'<br/><br/>Completeness, quality,<br/>UX, clarity<br/><br/>(example seat: Codex)"]
        ALIGN["🔵 ALIGNMENT<br/>'Does this match approved docs?'<br/><br/>Architecture, roadmap,<br/>constraints, compatibility<br/><br/>(example seat: Gemini)"]
        ADV["🔴 ADVERSARIAL<br/>'How does this fail?'<br/><br/>Edge cases, security,<br/>assumptions, regressions<br/><br/>(example seat: Claude-Sonnet)"]
    end

    subgraph Consolidation["Meta-Consolidation (B.3 / D.3)"]
        META["🟡 META-CONSOLIDATOR<br/>(non-author family, or orchestrator fast-path)<br/><br/>Evidence-weighted adjudication:<br/>• 1 evidence-backed blocker > 2 approvals<br/>• Unsupported blockers → should-fix<br/>• Contradictions resolved by reading source"]
    end

    subgraph Output
        VERDICT["📋 Canonical Verdict<br/>Blocking / Should-Fix / Minor<br/>+ Required Actions"]
    end

    SPEC --> PEER & ALIGN & ADV
    PEER --> META
    ALIGN --> META
    ADV --> META
    META --> VERDICT
```

> **Seats rotate per manifest.** The framework pins *constraints*, not a fixed family-per-lens: P3 cardinality (≥3 non-author families), author-family exclusion, one role per family per phase, and the **adversarial-provider invariant** — the adversarial family must not share a provider with the author (`claude`/`openai`/`google`; `codex` and `gpt` collapse to `openai`). The example seats above are the canonical `model_assignments` for B.1; D.2 deliberately flips them.
>
> **Adversarial Google work → AGY.** When the adversarial (or any) seat is the Gemini family, it dispatches via `agy` by default (see Dispatch).
>
> **Blind-review isolation (R-13, v1.13.0).** An opt-in structural check: a dispatch may declare typed `prompt_inputs[]` (author *reasoning* is disallowed to a non-author family), and `scripts/verify-blind-review.sh` asserts each input's `sha256` appears verbatim with no unlabelled residual — refusing "reasoning laundering" with exit 64. It does **not** blind reviewers to each other; it hardens the dispatched prompt's contents.

---

## Orchestrator Dispatch Architecture

```mermaid
sequenceDiagram
    participant User as 👤 Operator
    participant Orch as 🎯 Orchestrator<br/>(Claude Code)
    participant Claude as ☁️ Claude family<br/>(Agent-tool dispatch)
    participant Codex as 🔧 Codex<br/>(codex exec …)
    participant Gemini as 💎 Gemini family<br/>(agy --sandbox --print @prompt-file)
    participant Git as 🔀 Git/GitHub

    Note over Orch: CLI Preflight — scripts/cli-probe.sh
    Orch->>Claude: probe (Agent tool runs Claude)
    Orch->>Codex: codex --version + flag check
    Orch->>Gemini: agy --version + agy auth status (AGY health)
    Note over Orch: gpt routes via the codex substrate (no gh-auth step)

    Note over Orch: Phase A — Spec (author family)
    Orch->>Claude: Dispatch spec-author prompt (Template 12)
    Claude-->>Orch: Spec v1.0 (10 sections + ≥2 diagrams)
    Orch->>Orch: Validate (sections, diagram/prose alignment)

    Note over Orch: Phase B.1 — Parallel Spec Review (seats per manifest)
    par 3 non-author families
        Orch->>Codex: Peer review prompt
        Orch->>Gemini: Alignment review prompt
        Orch->>Claude: Adversarial review prompt (cross-provider vs author)
    end
    Codex-->>Orch: Peer verdict
    Gemini-->>Orch: Alignment verdict
    Claude-->>Orch: Adversarial verdict

    Orch->>Codex: B.3 Meta-consolidation (or orchestrator fast-path)
    Codex-->>Orch: Canonical verdict
    Orch->>Claude: Author addresses blockers → Spec v1.1

    Note over Orch: ⛩️ GATE 1 — Spec Approved

    Note over Orch: Phase C — Implementation (author family)
    Orch->>Claude: Implement approved spec
    Claude-->>Orch: Code + tests
    Orch->>Git: Create PR (tests passing)

    Note over Orch: Phase D — Code Review
    Orch->>Codex: D.1 First-pass (single peer lens, optional)
    Codex-->>Orch: Ready for board
    par 3 non-author families
        Orch->>Gemini: D.2 Peer code review
        Orch->>Claude: D.2 Alignment code review
        Orch->>Codex: D.2 Adversarial code review
    end
    Orch->>Codex: D.3 Code meta-consolidation
    Codex-->>Orch: Canonical code verdict

    alt Needs Fixes
        Orch->>Claude: D.4 Fix (author family)
        Claude-->>Orch: Fix commits
        par D.5 Verifiers × 3 (non-author families)
            Orch->>Codex: D.5 Verify
            Orch->>Gemini: D.5 Verify
            Orch->>Claude: D.5 Verify
        end
    end

    Orch->>Codex: D.6 Final-Approval Gate (≥10 yes/no, 6 categories)
    Codex-->>Orch: All-yes → APPROVED

    Note over Orch: ⛩️ GATE 2 — Merge Approved
    Orch->>Git: Merge --no-ff from clean workspace + release-line tag
    Orch->>Orch: Doc-index archive + tracker close
```

> **Dispatch substrate, verbatim** (Codex form set in v1.6, Gemini/AGY in v1.10.0, OpenCode routes in v1.14.0):
> - **Claude family** — Agent-tool dispatch (the wrapper's `claude -p` form is a rare external-CLI fallback only). No `--effort` flag exists anywhere in the framework.
> - **Codex** — `codex exec --dangerously-bypass-approvals-and-sandbox --sandbox workspace-write --skip-git-repo-check -` (prompt on stdin). `--full-auto` was retired in Codex CLI 0.130.0.
> - **Gemini family (default)** — `agy --sandbox --print-timeout <duration> --print @<canonical-prompt-file> </dev/null` (prompt-file reference; stdin detached); wrapper-owned argv, stable AGY `1.1.1+`, and `intent.expected_cli: agy` for `manifest_version ≥ 1.10.1`.
> - **Gemini family (legacy)** — `gemini -p "<prompt>"`; requires `expected_cli: gemini` **plus** a `legacy_execution_cli_override_reason`, else the wrapper refuses (exit 64). No `--approval-mode` flag.
> - **GPT** — routed through the codex substrate (`codex exec [--disable code_mode_host when advertised] … --output-last-message <artifact> --model <gpt-*>`). Codex 0.143+ advertises that host feature, so the wrapper disables it to prevent final-message artifact races; older supported CLIs predate the host and retain the prior argv. GPT shares vendor `openai` with Codex, so the two cannot count as cross-provider diversity.
> - **GLM / Qwen (v1.14.0, non-first-party)** — `--family glm|qwen --expected-cli opencode` through the **OpenCode** (OpenAI-compatible) substrate, `serving_provider: neuralwatt`; advisory by default. **GLM** reaches strict-P3 only under the named attestation profile `neuralwatt-opencode-glm-5-2-v1` (`model glm-5.2`), which binds live-probe sidecar evidence; **Qwen** has no attestation profile yet, so it stays advisory-only (`advisory_only`). `family: opencode` is rejected — OpenCode is a substrate, not a family.

---

## Model Family Assignment

The framework does **not** hard-assign a family to each phase. It fixes only the P3 constraints; the concrete family-to-role mapping is declared per-deliverable in the manifest's `model_assignments` and read by `scripts/review-seats.sh`.

**Canonical example rotation** (`manifest/example-manifest.yaml`) — author family is `claude-opus`; the other three rotate through the lenses so the adversarial seat stays cross-provider:

| Phase | Role | Example Seat | Notes |
|-------|------|-------------|-------|
| A | Spec Author | **claude-opus** | Author family |
| B.1 | Peer / Alignment / Adversarial | **codex / gemini / claude-sonnet** | 3 distinct non-author families |
| B.3 | Meta-Consolidator | **codex** | Non-author family (or orchestrator fast-path) |
| C | Implementation Author | **claude-opus** | Author family (P13 default) |
| D.1 | First-Pass (peer) | **codex** | Optional single-lens pass |
| D.2 | Peer / Alignment / Adversarial | **gemini / claude-sonnet / codex** | Flipped vs B.1 |
| D.3 | Meta-Consolidator | **codex** | Code verdict adjudication |
| D.4 | Fix Author | **claude-opus** | Author family (P13 default) |
| D.5 | Verifiers (× 3) | **codex / gemini / claude-sonnet** | Hard-required strict-P3 phase |
| D.6 | Final-Approval | **codex** | Non-author gate operator |
| E | Retrospective | **gemini** | Post-merge report |

**Per-family dispatch substrate** (how each is launched — see Dispatch for verbatim argv):

| Family | Provider (strict-P3 axis) | Execution CLI / substrate | Trust tier |
|--------|----------|---------------------------|------------|
| Claude | `anthropic` | Agent-tool dispatch | first-party |
| Codex | `openai` | `codex exec …` (stdin) | first-party |
| Gemini | `google` | `agy --sandbox --print @prompt-file` (legacy `gemini -p`) | first-party |
| GPT | `openai` (shares with Codex) | via codex substrate (`--model gpt-*`) | first-party |
| GLM | `glm` (own slot) | `opencode` (serving: Neuralwatt) | attested via `neuralwatt-opencode-glm-5-2-v1`, else advisory |
| Qwen | `qwen` (own slot) | `opencode` (serving: Neuralwatt) | advisory |

---

## Lifecycle Mode Labels

Every deliverable runs under exactly one of **three** canonical mode labels (unchanged since v1.4.1), mechanically enforced by `scripts/verify-lifecycle-claim.sh` (P18), which rejects any other string as `unknown-mode-label`:

```mermaid
flowchart TD
    DEC{"What kind of work?"}

    FL["🏛️ framework lifecycle<br/>Full A → B → C → D → E<br/>All backing artifacts produced<br/>Only label that may claim<br/>framework certification"]

    OD["🚀 outside-framework<br/>direct implementation<br/>Ships code without the lifecycle<br/>May reference framework docs<br/>MUST NOT use framework<br/>execution wording"]

    PR["🔄 product-recovery review<br/>Retroactive review of<br/>non-framework work<br/>Explicitly disclaims<br/>framework certification"]

    DEC -->|"Known-scope deliverable"| FL
    DEC -->|"Quick ship, no lifecycle"| OD
    DEC -->|"Reviewing existing commits"| PR
```

> **Not a mode label.** v1.13.0 "Mechanical Consumers" wires verification scripts to four previously declarative-only manifest fields — it adds no lifecycle path. Likewise, **provider-limited fallback** (v1.8.0) is a *certification outcome* (`provider_limited_fallback_complete`) **inside** `framework lifecycle`, not a fourth mode.

---

## v2 State Layer (v2.0.0+)

v2 adds a **durable state layer beneath v1's evidence layer** — *"v2 names the
state; v1 already proved the evidence."* Lifecycle state (where a run is, what
tree a board covered, which framework version a slice is pinned to, which
route/connector resolved a dispatch) becomes explicit, durable, and queryable
instead of reconstructed each run. **None of it is receipt evidence**: route,
run-state, capability, and goal-card metadata never promote trust tier, family
cardinality, or strict-P3 eligibility — receipts and the D.6 gate remain the
sole certification surface, and artifact **reconstruction stays
scheduling-authoritative** over any state projection.

```mermaid
flowchart TB
    subgraph EVIDENCE["v1 evidence layer (unchanged, certifying)"]
        RCPT["Hash-bound receipts + review-board/ artifacts"]
        D6["D.6 final-approval gate (strict-P3)"]
    end

    subgraph STATE["v2 state layer (durable, queryable, NEVER evidence)"]
        C1["C1 run-state store<br/>SQLite (STRICT), scripts/_lib/run_state_store.py<br/>CAS writes · immutability triggers g1–g3 ·<br/>two-ledger wall (no evidence keys in state blobs)"]
        C3["C3 route-resolution FSM<br/>deterministic resolver + dispatch-attempt machine ·<br/>execution-risk wall · derived-trust certifying halt ·<br/>certifying-fallback predicate · one-directional<br/>resolver→route_resolutions"]
        C4["C4 shadow equivalence (SC-4)<br/>read-only shadow_projection(run_id) ==<br/>artifact reconstruction · VSM transition table (S4)"]
        CAP["Capability cache<br/>.llm-dev/capability-cache/ (content-addressed,<br/>append-only, read-time invalidation) · advisory only"]
        GC["Goal cards<br/>scripts/llm-dev goal-card + boundary verifier ·<br/>.llm-dev/goal-cards/ (operator-local)"]
    end

    C1 --> C3 --> C4
    RCPT --> D6
    C4 -. "read-only projection<br/>(reconstruction stays authoritative)" .-> RCPT
    CAP -. advisory .-> C3
```

- **C1 — run-state spine** (Wave 1, PR #118): SQLite STRICT store with
  compare-and-swap writes, runtime immutability triggers, and the two-ledger
  wall — no run-state JSON blob may carry evidence keys.
- **C3 — route-resolution FSM + recovery** (Wave 3, PR #160/#161): a
  deterministic route resolver and a dispatch-attempt state machine as three
  separate mechanisms (recursive execution-risk wall; derived-trust certifying
  halt; certifying-fallback approval predicate), plus prior-round artifact
  rebinding, an in-flight dispatch registry, the repo-root
  `.framework-version` lock, and a recovery classifier/posture.
- **C4 — shadow equivalence capstone** (Wave 4, PR #168): proves the emitter's
  read-only `shadow_projection(run_id)` equals an artifact reconstruction over
  a fixture corpus (frozen S5 protocol; S4 VSM transition table). Per the Q6
  ruling, **llm-dev owns the canonical VSM definition**; any external FSM
  engine consumes it, and strict-P3 gate evaluation stays in llm-dev.
- **Operator surfaces** (v2.0.0 release batch + v2.0.x patches): `llm-dev goal-card`
  (V2-I96) with a structural boundary verifier;
  `llm-dev record-fallback-receipt` (v2.0.1, #190) generating the fail-closed
  `provider_limited_fallback` receipt; review-harness hardening (EH-14
  adversarial-slot asymmetry, EH-15-A/B regression-coverage and must-fire
  corpora); and the advisory falsification review loop (V2-I127, released in
  v2.0.2 — advisory-only; for `manifest_version >= 2.1.0` strict-P3 D.6
  requires a resolved post-board falsification adjudication).

---

## Branch & Worktree Architecture

Branch naming is **token-driven** (`<BRANCH_CONVENTION>` off `<DEFAULT_BRANCH>`, per the orchestrator runbook) — there are no per-reviewer git branches. Review lenses run in parallel **worktrees**; reviewers emit verdict *artifacts*, not branches.

```mermaid
gitGraph
    commit id: "main (DEFAULT_BRANCH)"
    branch feat/deliverable-slug
    checkout feat/deliverable-slug
    commit id: "A: Spec v1.0"
    commit id: "B.3: Spec v1.1"
    commit id: "C: implementation"
    commit id: "D.4: fixes"
    commit id: "D.6: final-approval gate"
    checkout main
    merge feat/deliverable-slug id: "Merge --no-ff" tag: "v2.0.2"
```

```mermaid
flowchart LR
    DEFAULT["main / DEFAULT_BRANCH"] --> WT["WORKTREE_ROOT/DELIVERABLE_ID/"]
    WT --> WR1["…/peer-codex (worktree)"]
    WT --> WR2["…/alignment-gemini (worktree)"]
    WT --> WR3["…/adversarial-claude (worktree)"]
    WR1 --> ART["📋 Verdict artifacts<br/>(no reviewer branches)"]
    WR2 --> ART
    WR3 --> ART
```

> **Tags are release-line tags** (`vMAJOR.MINOR.PATCH`), not per-deliverable phase tags. The `git tag` rows in the templates are merge-authority *permissions*, not a naming convention. The framework's own branches use `feat/<slug>`, `codex/<slug>`, `docs/<slug>` merged via GitHub PRs.

---

## Artifact Flow Through Phases

Paths are manifest-driven placeholders (`<SPEC_DIR>`, `<REVIEWS_DIR>`, `<RETRO_DIR>`); the conventional defaults are shown. Raw evidence (lens verdicts, dispatch intents/results, lifecycle receipts, immutable `.prompts/` and `.raw/` captures) lives in the append-only top-level **`review-board/`** store, distinct from `docs/reviews/`.

| Phase | Input Artifacts | Output Artifacts | Default Location |
|-------|----------------|-----------------|----------|
| **0** | Roadmap, requirements | Scope lock (paths, forbidden, cardinality) | Manifest / tracker |
| **A** | Scope lock, architecture, prior specs | `*-spec.md` (10 sections, ≥2 diagrams) | `docs/specs/` |
| **B.1** | Spec v1.0 | 3× family verdicts (+ Product if user-facing) | `docs/reviews/` + `review-board/` |
| **B.3** | 3× family verdicts | Canonical verdict | `docs/reviews/` + `review-board/` |
| **B (author)** | Canonical verdict | Spec v1.1 (blockers addressed) | `docs/specs/` |
| **C** | Spec vN (approved) | Implementation code + tests | Source tree |
| **D.1** | PR diff | First-pass review (single peer lens) | `docs/reviews/` |
| **D.2** | PR diff | 3× code family verdicts | `docs/reviews/` + `review-board/` |
| **D.3** | 3× code verdicts | Canonical code verdict + fix list | `docs/reviews/` + `review-board/` |
| **D.4** | Fix list | Fix commits + fix summary | PR branch / `docs/reviews/` |
| **D.5** | Fix commits | 3× verifier reports | `docs/reviews/` + `review-board/` |
| **D.6** | All artifacts | Final-approval gate (≥10 yes/no items) | `docs/reviews/` |
| **E** | Merged deliverable | Retrospective report | `docs/retros/` |

> **Self-receipting.** When the framework reviews *itself*, this evidence lands in `review-board/` rather than `docs/reviews/` (v1.9.5+); the v1.12.0 archival policy relocates-with-rebinding to `review-board/archive/<release-line>/` and never deletes.

---

## Decision Matrix: When Issues Survive Review

There is no flat "after Round 2" counter. Two mechanisms govern loops: the **3-halt circuit breaker** (escalate after three halts on the same `(deliverable, phase, role, family)` tuple — do not dispatch a fourth time) and the **D.5 verifier-halt triage** (a round-1 external-family disagreement is triaged *before* dispatching D.5 r2).

```mermaid
flowchart TD
    ISSUE["Issue surfaces at D.5<br/>(external-family disagreement, r1)"]

    TYPE{"Issue Type?"}

    SPECAMB["Spec-wording<br/>ambiguity"]
    LEGIT["Legitimate<br/>code defect"]
    CAPPED["Same-class finding<br/>below blocker severity"]
    SCOPE["Scope expansion<br/>request"]

    D31["D.3.1 Scope-refinement<br/>(user-authorized; NOT an override)"]
    D4FIX["Re-enter D.4<br/>(fix-author round)"]
    QUEUE["Severity-capped queue ruling<br/>→ queued-hardening + reproductions<br/>(v1.11.1)"]
    REJECT["Reject (P6 scope lock:<br/>violations are automatic blockers)"]

    ESC{"3 halts on the same tuple?"}
    CLASS["Class-specific escalation:<br/>scope-loop → Phase 0 ·<br/>capability-loop → reassign family ·<br/>spec-defect → Phase A ·<br/>framework-defect → record & stop"]

    ISSUE --> TYPE
    TYPE --> SPECAMB --> D31
    TYPE --> LEGIT --> D4FIX
    TYPE --> CAPPED --> QUEUE
    TYPE --> SCOPE --> REJECT
    D4FIX --> ESC
    ESC -->|Yes| CLASS
```

> **Non-fix clause (HARD).** D.3.1 scope-refinement must never be used to "explain away" a real defect — that is a framework violation. "Escalate to Phase A" applies **only** to the spec-defect class.

---

## Key Innovation: Evidence-Weighted Consensus (P5)

The meta-consolidation step is **not** a vote counter — the critical differentiator:

```mermaid
flowchart LR
    subgraph Verdicts["3 Family Verdicts"]
        V1["✅ Family A: APPROVE"]
        V2["✅ Family B: APPROVE"]
        V3["❌ Family C: BLOCKER<br/>file:line evidence +<br/>reproduction steps"]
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

> **A blocker raised by a single family — carrying `file:line` evidence and a reproduction — overrides two approvals. Consolidation is evidence, not arithmetic.** (Unanimous, no-conflict rounds may take the v1.2+ orchestrator fast-path; any disagreement forces the full meta-consolidator dispatch so P5 runs with its own reviewer.)

---

## Summary

The llm-dev framework orchestrates a **4-phase lifecycle** (Spec → Spec Review → Implement → Code Review) with two hard gates, enforced by a dedicated orchestrator that dispatches headless workers across model families — first-party **Claude, Codex, Gemini, GPT** plus non-first-party **GLM/Qwen** routes (v1.14.0) — of which **≥3 distinct non-author families** staff every review board. The core value proposition: **model diversity + role differentiation + evidence discipline + hash-bound execution receipts** catch issues a single-model workflow would miss. The Gemini family dispatches through **Antigravity (`agy`)** since v1.10.0, and v1.14.0 adds the **OpenCode** substrate with a named GLM attestation route; framework slices ship under honest **provider-limited fallback** rather than claiming strict-P3 certification they can't reach single-session. v2.0.0 adds the **durable state layer** (C1 run-state spine → C3 route-resolution FSM → C4 shadow equivalence) beneath the evidence layer — explicit, queryable lifecycle state that never becomes receipt evidence. Current as of **v2.0.2**.
