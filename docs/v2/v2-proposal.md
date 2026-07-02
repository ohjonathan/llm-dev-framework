---
id: v2-master-proposal
type: spec
role: framework-scope-proposal
bundle: llm-dev-v2
status: proposed
target_release: v2.0.0
date: 2026-06-21
depends_on:
  - model-routing-and-tooling-abstraction-proposal
  - v1.9.2-model-family-restrictions-spec
  - meta-orchestrator-role-spec
  - v2-route-planner-proposal
canonical_sources:
  - docs/v2/route-planner-proposal.md
  - docs/v2/trackers/route-planner.md
  - docs/r28-r29-signed-provenance-design.md
---

# llm-dev-framework v2 Proposal

> **Status banner.** This is a proposal. It commits no engine and no FSM-engine wire/transport protocol (framework-local state schemas are in scope), and it leaves strict-P3's acceptance predicate and evidence meaning unchanged (dispatcher/verifier/state-storage implementations may change). v2 changes how state is **held**, never what strict-P3 **means**. One-liner: **"v2 names the state; v1 already proved the evidence."**
>
> **Amended by** `docs/v2/v2-addendum-1-post-wave-1.md` (2026-07-01); §15 Q8 is resolved there and Q6/Q9/Q10 are assigned owners. The body below is byte-stable.

## Table of contents

1. [Purpose and scope](#1-purpose-and-scope)
2. [Thesis: the implicit-state ceiling](#2-thesis-the-implicit-state-ceiling)
3. [Root causes and thematic groupings](#3-root-causes-and-thematic-groupings)
4. [What v1 proved: invariants to preserve](#4-what-v1-proved-invariants-to-preserve)
5. [Pillar I — Connector and model breadth (Goal 1)](#5-pillar-i--connector-and-model-breadth-goal-1)
6. [Pillar II — Prepare for FSM adoption (Goal 3)](#6-pillar-ii--prepare-for-fsm-adoption-goal-3)
7. [Pillar III — Resolve the open backlog (Goal 2)](#7-pillar-iii--resolve-the-open-backlog-goal-2)
8. [Integration: how the three pillars reinforce each other](#8-integration-how-the-three-pillars-reinforce-each-other)
9. [Provenance maturity](#9-provenance-maturity)
10. [Non-goals](#10-non-goals)
11. [Preserved invariants](#11-preserved-invariants)
12. [Anticipated objections](#12-anticipated-objections)
13. [Success criteria](#13-success-criteria)
14. [Independent workstreams](#14-independent-workstreams)
15. [Open questions for review](#15-open-questions-for-review)

---

## 1. Purpose and scope

This document proposes **v2** of the `llm-dev-framework`. v1 established the framework's **evidence layer**: hash-bound lifecycle receipts (prompt/raw/stderr/artifact sha256 entries in the `manifest/lifecycle-receipt-inventory.schema.yaml` inventory) plus verifier-derived trust (`scripts/_lib/route_trust.py`, the `scripts/verify-*.sh` family). v2 proposes the **state layer** that sits beneath that evidence: it makes the framework's lifecycle state — where a run is, what commit a review board actually covered, which framework version a slice is pinned to, and which route/connector resolved a dispatch — **explicit, durable, and queryable**, instead of reconstructed from bash, inventory YAML, and prose on every run.

v2 is organized around three goals: **G1** support multiple connectors and multiple open models (selection plus a running capability assessment); **G2** address all ten open GitHub issues; and **G3** prepare for FSM adoption. The unifying argument (Section 2): **v2 makes route resolution and run coordination explicit while preserving receipt-based certification.** One durable-state primitive resolves a genuine *class* of these problems (the implicit-lifecycle-state and provenance-coverage issues); the remainder are independent point-fixes handled honestly as themselves.

**Execution-handle rule.** v2 keeps docs canonical and uses GitHub issues as execution handles. Proposals, specs, trackers, manifests, review artifacts, and receipt inventories remain the source of truth for scope, invariants, acceptance criteria, and certification. GitHub issues are the agent-facing work packets that summarize one slice, blocker, or framework defect and link back to those canonical docs. If an issue and the docs disagree, the docs/tracker win and the issue is corrected; agents do not treat issue prose as authority to widen scope.

**Scope note — Codex vs OpenCode (verified).** OpenCode is NeuralWatt's documented coding-agent integration today. Current Codex custom providers require the Responses wire API, while NeuralWatt documents `/v1/chat/completions` but not `/v1/responses`; direct Codex-to-NeuralWatt use would therefore require a Responses-compatible bridge. Codex remains a *separate* first-party OpenAI route, not the target of the open-model integration — so OpenCode is the right call here, not the wrong one.

**This is a single self-contained proposal.** It absorbs and supersedes, for review purposes, the route-planner content of `docs/v2/route-planner-proposal.md` and the signed-provenance content of `docs/r28-r29-signed-provenance-design.md`: a reviewer needs no external reading to adjudicate it. Where those documents are cited, it is for provenance and exact terminology, not as a prerequisite. The proposal stays at **ideas altitude** — falsifiable claims a reviewer can check — and deliberately does not descend into a file-by-file implementation plan or a schema dump. Real repo paths appear only to anchor terms (e.g. `framework.md`, `scripts/verify-d6-gate.sh`, `scripts/grep-code-only.sh`, `scripts/dispatch-family-review.sh`).

**Who consumes this framework.** The framework is consumed as a governance/orchestration harness by hosts such as Johnny-OS and company-os, which wrap the lifecycle to drive approvals, runtime, and notifications around it. v2 specifies only the **boundary contract** those hosts consume (state schemas and semantics); it does not dictate their internals. Note explicitly: company-os internal patterns (e.g. its Tool Router, its proposal-lifecycle) are **not** the same thing as the `ohjonathan/fsm` seed engine referenced in G3, and this document never conflates the two.

### 1.1 What v2 preserves (non-negotiable)

v2 changes how state is **held**, never what strict-P3 **means**. The following v1 invariants are preserved verbatim and are out of scope for relaxation (Section 11 numbers them for individual testing):

- The **A/B/C/D/E** lifecycle plus **Phase 0** and the pre-A entry points (proposal / triage / validation).
- **strict-P3**: verified receipt evidence of **>=3 distinct non-author review families** across phases **B.1 / B.2 / D.2 / D.5**; no same-provider adversarial counted as strict-P3 evidence; no undeclared self-review (P13 caveat applies on overlap).
- The **five identity layers**: `family` (sole lineage/cardinality axis), `serving_provider` (data/compliance metadata, not cardinality), `execution_cli` (executable provenance, not cardinality), `wire_protocol` (transport metadata), and `evidence_trust_tier` (verifier-derived eligibility gate, never author-trusted; values `first-party-native | attested-third-party | self-asserted-router | legacy-unattested`).
- **P14** model-selection exclusion, **P10** one-role-per-session, **P1** orchestrator/worker separation, **P2** evidence discipline.
- **Receipts are the currency of consensus**; route profiles and capability scores are configuration/advisory and are **never** evidence. Capability assessment can never promote a `self-asserted-router` route to strict-P3.
- **Section P9** (`framework.md:560`) stays verbatim: local receipts remain "consistency-bound but unsigned" until a maintainer authorizes the CI-tier signing path.

### 1.2 What v2 explicitly does not do (non-goals)

No engine is embedded; no wire protocol is committed; no crypto/schema/signing verifier ships for the signed-provenance RFC (#66), and Section P9 text is unchanged. Connectors (OpenCode, Neuralwatt, claude-code-router, agy) are **not** model families. Capability/benchmark scores are never strict-P3 evidence, and route profiles are never a substitute for dispatch receipts. No AI-authored cross-family model pin bypasses P14, and no raw secrets live in route profiles or capability caches. The two FSMs introduced in G3 are not merged. There is no historical-receipt restamping, upgrade, or downgrade. v2 leaves strict-P3's acceptance predicate and evidence meaning unchanged — the dispatcher, verifier, and state-storage implementations may change — and it does not dictate Johnny-OS or Ontos internals, only the boundary contract. Section 10 enumerates the full non-goal list.

---

## 2. Thesis: the implicit-state ceiling

**Thesis: "v2 makes route resolution and run coordination explicit while preserving receipt-based certification."** Restated as the operating slogan: **"v2 names the state; v1 already proved the evidence."**

v1 hit a ceiling that is structural, not incidental. The framework's lifecycle **state** is never held as a first-class object; it is **reconstructed on every run** from three loosely-coupled sources — the bash verifiers, the lifecycle-receipt inventory YAML, and prose in `framework.md` / tracker artifacts. Because state is reconstructed rather than held, a genuine *class* of problems — the route planner (G1), running capability assessment (G1), FSM-readiness (G3), and the **implicit-state defect class** in the backlog (G2) — share the **same missing layer**. The durable-state primitive resolves that class. The thesis is deliberately scoped: v2 does **not** claim the entire backlog "collapses into one structural change." Several remaining issues (#87, #90, #91, #92, #94) are **independent point-fixes**, handled honestly as themselves rather than laundered through one mechanism (Sections 3 and 7).

### 2.1 The thesis as a falsifiable claim

A reviewer can check this claim directly:

> **Claim.** If lifecycle state is made (a) **durable** (held as named objects, not re-derived), (b) **tree-bound** (review coverage and version state are bound to a specific git tree, not assumed to cover HEAD), and (c) **two-ledgered** (every operational transition recorded in an append-only `run_event_log`, while `evidence_receipts` remain the ledger of evidence-producing transitions only), then FSM-readiness (G3), connector/model interoperability (G1), and the **implicit-lifecycle-state and provenance-coverage class** of the open backlog (G2 — #86, #88, #89, #93) resolve through **one structural change** — naming the state — while #66's authenticity rung is *prepared for* (the `unsigned-legacy` slot is named), not resolved: it needs an independent signing mechanism, so by Falsifier A it is prerequisite-adjacent, not subsumed. The claim is scoped to that class; the remaining backlog issues (#87, #90, #91, #92, #94) are independent point-fixes, not consequences of this change.

This is falsifiable two ways, each with a concrete reviewer-runnable test.

**Falsifier A** (the durable-state class is over-fitted): if any issue v2 attributes to RC-1 or RC-3 (the two genuine root causes in Section 3) cannot be expressed as a missing or implicit state object — i.e. it requires a genuinely independent mechanism — the durable-state claim is too strong and should be narrowed. *Test:* Section 3 maps every RC-1/RC-3 issue to a missing state object; a reviewer checks whether each one names a missing **state object** rather than an independent mechanism. (#91 is the deliberate boundary case: it is a missing *parser*, not a state object, so v2 treats it as an independent point-fix rather than subsuming it — see Sections 3.2 and 7.2.)

**Falsifier B** (state-naming changes strict-P3's meaning): the promise "changes how state is held, never what strict-P3 means" is about a precise predicate, **`strict_p3_core`** — the family/trust predicate v1 already enforces: verified receipt evidence of >=3 distinct non-author families across B.1/B.2/D.2/D.5, no same-provider adversarial, no undeclared self-review, with trust verifier-derived. **Its meaning is unchanged, and Falsifier B applies here:** if naming the state forces a change to what `strict_p3_core` *means* (not merely how it is *computed*), the promise is violated and the proposal must be rejected on invariant grounds. *Test (mechanical):* run the v1 strict-P3 verifier (`verify-lifecycle.sh --mode strict-p3`) over the fixture corpus and **require identical `strict_p3_core` accept/reject verdicts** between v1 and the v2-shadow path; "how it is computed" may change freely as long as that verdict set is identical. If any `strict_p3_core` verdict flips, Falsifier B has fired.

This is deliberately **separate from the #86 coverage binding.** v2 adds a NEW, ADDITIVE D.6 closure gate, **`coverage_complete`** (the #86 reviewed-tree binding). Overall D.6 closure becomes **`strict_p3_core AND coverage_complete`**, which is **stricter than v1** — it may *fail* a tree v1 would have passed when the reviewed code differs from the shipped code, but it can **never relax `strict_p3_core`**. SC-3 tests `coverage_complete`, NOT `strict_p3_core`, so deliberately rejecting a tree v1 accepts (reviewed code != shipped code) is added strictness, not a meaning change — and therefore does **not** fire Falsifier B. SC-7 (coverage context added via a backward-compatible receipt schema version or a hash-bound coverage manifest referenced by the existing receipt; existing receipts grandfathered, never restamped) is the compatibility check for how that additive gate is recorded; the identical-verdict requirement is scoped to `strict_p3_core` alone.

The crux is that v1's evidence layer is **sound but blind to its own state**: receipts faithfully prove that *what was checked* is consistent, but nothing durably records *what state the run was in* or *what tree the board covered* when those receipts were produced. v2 adds the state layer underneath and **preserves evidence semantics; extends the coverage binding.**

**D1: State vs Evidence layers.** v2 adds an explicit STATE layer beneath v1's evidence layer (its semantics preserved, its coverage binding extended); today's implicit state (the faded node) feeds the same gates by reconstruction, which is exactly the ceiling v2 removes.

```mermaid
flowchart TD
    subgraph TOP["Gates and strict-P3 certification"]
        G["Gates: B.1 B.2 D.2 D.5 D.6 strict-P3"]
    end
    subgraph MID["v1 EVIDENCE layer semantics preserved"]
        E["Hash-bound receipts plus verifier-derived trust"]
    end
    subgraph BOT["v2 explicit STATE layer NEW"]
        S1["Run state"]
        S2["Review-coverage state reviewed_tree_digest"]
        S3["Framework-version state"]
        S4["Route and capability state"]
    end
    IMP["Today implicit state reconstructed from bash plus inventory YAML plus prose"]
    S1 --> E
    S2 --> E
    S3 --> E
    S4 --> E
    E --> G
    IMP -. "reconstructed each run" .-> G
```

---

## 3. Root causes and thematic groupings

The backlog has two genuine **root causes** and two **thematic groupings of independent point-fixes**. The distinction is load-bearing, and v2 draws it deliberately rather than collapsing everything into one mechanism:

- **RC-1 — implicit lifecycle state** (-> #86/#88/#89/#93) and **RC-3 — provenance proves consistency, not coverage or authenticity** (-> #66/#86) are *genuine* root causes: each is a different face of "state is implicit," and the durable-state primitive resolves both as a class.
- **RC-2** and **RC-4** are *not* root causes; they are **thematic groupings** that organize a set of **independent point-fixes** (#87, #90, #91, #94). Each rides as itself — closed by its own mechanism — not as a consequence of naming the state. They are kept as groupings only because the theme aids navigation, not because one structural change resolves them.
- **#92** is an honest tactical exception that belongs to no grouping at all.

Pillar III (Section 7) consolidates the full disposition; this section establishes the taxonomy and is explicit about which entries are root causes versus groupings.

### 3.1 RC-1 — Implicit lifecycle state (genuine root cause; maps to G3)

Lifecycle state is reconstructed from artifacts on every run and never held durably. This single cause explains four issues:

- **#86** — strict-P3's D.6 gate (`scripts/verify-d6-gate.sh`) certifies a board with no `reviewed_tree_digest` binding receipts to the reviewed code (a tree binding, not commit-SHA equality), so late post-concurrence code can ship board-uncovered (a false-assurance, HIGH-severity face; also a coverage face under RC-3).
- **#88** — round-2+ review dispatch fails exit 64 unless the prompt re-cites `--artifact-path`, because the prior round's artifact binding is re-derived from prompt text rather than read from held run state.
- **#89** — D.6/E review dispatched through the wrapper self-collides with its own in-flight inventory entry, because there is no held registry distinguishing in-flight runs from completed inventory.
- **#93** — there is no repo-root `.framework-version` lock, so an in-progress framework submodule bump can leak into an unrelated slice commit.

Disposition: **#86** is FSM-prerequisite **and** v1-shippable; **#88** subsumed; **#89** subsumed/prerequisite; **#93** FSM-prerequisite.

### 3.2 RC-2 — A check decoupled from a structured description of what it runs over (thematic grouping of independent point-fixes; maps to G1)

RC-2 is **not a root cause** — it is a thematic grouping of two **independent point-fixes** that happen to share a shape: a check is authored blind to a structured model of the thing it acts on. The two members are distinct, independent, and named as such — #87 is the **decoupled-from-substrate** member; #91 is the **decoupled-from-structure** member. Neither is resolved by naming the state; each is closed by its own mechanism:

- **#87 (decoupled from substrate)** — the Google agy agentic substrate (the default Google substrate post consumer-cutoff) times out on suite-running review prompts; the lean-prompt mode it needs is not tied to the resolved route's effective execution capabilities and time budget. The missing model is the *substrate's* declared execution capabilities.
- **#91 (decoupled from structure)** — cardinality/keyword grep gates (`scripts/grep-code-only.sh` and peers) collide with descriptive comments because they grep whole files with no code-vs-comment model. The missing model is the *file's* program structure (an AST/comment-aware parse). Note this is a missing parser, not a missing state object — so #91 does not trigger Falsifier A (which is about state objects); it rides as a self-contained point-fix.

Disposition: **#87** subsumed (closes as derived behavior once the prompt shape is tied to the resolved route's effective EXECUTION capabilities and time budget); **#91** v2-owned point-fix (structural/AST or comment-aware introspection).

### 3.3 RC-3 — Provenance proves consistency, not authenticity or coverage (genuine root cause; maps to G1 + G3)

v1 provenance proves that what was checked is internally **consistent**; it does not prove the receipts are **authentic** (cryptographically attributable) or that the board's **coverage** equals the shipped tree:

- **#66** — receipts are consistency-bound but unsigned; the signed-dispatch-provenance RFC (R-28/R-29, `docs/r28-r29-signed-provenance-design.md`) is design-only.
- **#86** — reappears here as the **coverage** face: certifying a board says nothing about whether that board covered HEAD.

Disposition: **#66** design-only / prerequisite-adjacent (ships no crypto now; Section P9 preserved verbatim); **#86** coverage face (see RC-1 for the shippable fix).

### 3.4 RC-4 — Artifact-shape / handoff state has nowhere to live (thematic grouping of independent point-fixes; maps to G1)

RC-4 is **not a root cause** either — it is a thematic grouping of two **independent point-fixes** for state that has no declared home of the right shape. Neither falls out of the durable-state primitive; each gets its own dedicated structure:

- **#90** — there is no first-class retro artifact class, so retros are forced into the verdict shape; learned capability has no home.
- **#94** — the slice-handoff template drops selection state across handoffs (sibling-object hardening scope and mid-build Phase-C pivots are not carried).

Disposition: both **#90** and **#94** are v2-owned point-fixes (a `retro_shaped` class; a sibling-object hardening register plus a Phase-C refinement section).

### 3.5 The honest tactical exception: #92

**#92** (dispatch wrapper hangs when an external-CLI exec path inherits the runner's stdin; fix is uniform `</dev/null` detachment on every branch that does not deliver the prompt on stdin) is **not** forced under any root cause. It is a genuine tactical point-fix, and naming it as such is deliberate: padding a root-cause taxonomy with a defect that does not fit would weaken the doc against the "scope creep" objection, not strengthen it. #92 is v2-owned, low priority, and structurally honest as an exception.

**D2: Two genuine root causes, plus independent point-fixes (the "not scope creep" map).** RC-1 and RC-3 are genuine root causes whose issues resolve as a class through the durable-state primitive; RC-2 and RC-4 are thematic groupings of independent point-fixes (#87, #90, #91, #94); #92 stands alone as the one honest tactical point-fix. The left column shows what one structural change resolves; the right column shows what is handled honestly as itself.

```mermaid
flowchart LR
    subgraph ROOTS["Genuine root causes resolved by naming the state"]
      RC1["RC-1 Implicit lifecycle state -> G3"]
      RC3["RC-3 Provenance consistency not coverage or authenticity -> G1 plus G3"]
    end

    subgraph POINTFIX["Independent point-fixes handled as themselves"]
      G2["RC-2 grouping Check decoupled from structured description -> G1"]
      G4["RC-4 grouping Artifact-shape or handoff state has no home -> G1"]
      TAC["Tactical exception"]
    end

    I86["#86 reviewed_tree_digest coverage"]
    I88["#88 dispatch re-derived from prompt"]
    I89["#89 in-flight self-collision"]
    I93["#93 no framework-version lock"]
    I66["#66 unsigned receipts RFC"]

    I87["#87 agy timeout lean-prompt"]
    I91["#91 grep gates no code model"]
    I90["#90 no retro class"]
    I94["#94 handoff drops selection state"]
    I92["#92 wrapper stdin hang"]

    RC1 --> I86
    RC1 --> I88
    RC1 --> I89
    RC1 --> I93
    RC3 --> I66
    RC3 --> I86

    G2 --> I87
    G2 --> I91
    G4 --> I90
    G4 --> I94
    TAC --> I92
```

---

## 4. What v1 proved: invariants to preserve

v1 is not legacy to be migrated off of — it is the proven substrate v2 builds *on*. v1 demonstrated that a multi-LLM review pipeline can produce trust that is *derived*, not asserted: trust comes from hash-bound receipts a verifier can re-check, never from a model's say-so. v2 changes how lifecycle **state** is held; it changes nothing about what that evidence **means**. This section inventories the v1 assets that remain load-bearing and unmodified.

### 4.1 The lifecycle: Phase 0, pre-A entry points, and A/B/C/D/E

The framework's spine is the **A/B/C/D/E lifecycle** preceded by **Phase 0** (scope lock: paths, forbidden paths, cardinality, gates) and the **pre-A entry points** (proposal, triage, validation). These phases are the vocabulary every other invariant references — strict-P3 is defined over specific phases, receipts are emitted per phase, and the D.6 final-approval gate closes a deliverable. v2 does not add, remove, reorder, or redefine a single phase. When v2 later names the lifecycle as a workflow definition (Pillar II), it expresses *exactly these phases* — the lifecycle state machine is a new way to *hold* the lifecycle, not a new lifecycle.

### 4.2 strict-P3: the certifying standard

**strict-P3** = verified receipt evidence of **at least three distinct non-author review families** across phases **B.1 / B.2 / D.2 / D.5**, with **no same-provider adversarial** review and **no undeclared self-review** (the P13 caveat fires when families overlap). Provider, for the purpose of this adversarial-diversity rule, is the first hyphen-delimited segment of a **framework family token** — so `claude-opus` and `claude-sonnet` share a provider and cannot satisfy the adversarial-diversity rule against each other. This "first hyphen-delimited segment" rule is a property of *framework family tokens only*; it is **not** applied to catalog model identifiers (a discovered id like `zai-org/GLM-5.1-FP8` is never parsed for provider by string spelling — see Section 5.6). strict-P3 is the framework's single highest assurance bar, and `verify-lifecycle.sh --mode strict-p3` is its mechanical arbiter: it rejects self-attested D.6 completion by requiring one hash-bound execution receipt per expected `(phase, role, family)` tuple derived from the manifest.

**v2 never changes what strict-P3 means.** Every new v2 object — route plans, the compositional capability records, the capability cache — is explicitly *outside* the strict-P3 evidence path. This is the doc's central guarantee, restated structurally in Diagram D3 below (Section 5.9).

### 4.3 The five identity layers

v1 separates five orthogonal axes so that "which model reviewed this" can never be confused with "may we trust the review." Only the first is a cardinality axis.

| Layer | One-line meaning |
| --- | --- |
| `family` | **SOLE** lineage / cardinality axis — what counts toward the ">=3 distinct non-author families" requirement. |
| `serving_provider` | Data / compliance metadata (who served the bytes); **NOT** a cardinality axis. |
| `execution_cli` | Executable provenance (which CLI ran); **NOT** a cardinality axis. |
| `wire_protocol` | Transport metadata (how bytes moved); **NOT** a cardinality axis. |
| `evidence_trust_tier` | Verifier-derived eligibility gate; **NEVER** author-trusted. Values: `first-party-native` \| `attested-third-party` \| `self-asserted-router` \| `legacy-unattested`. |

The discipline here is what lets v2 onboard connectors and open models without diluting certification: a new connector adds an `execution_cli` or shifts a `serving_provider`, but it does not mint a new `family`, and its `evidence_trust_tier` is *derived*, never declared.

These five layers stay verbatim. v2 makes their identities **explicit and typed** rather than inferred from string spelling — it introduces a canonical typed-ID registry (`family_id`, `model_developer_id`, `serving_provider_id`, `execution_connector_id`, `wire_protocol_id`, `requested_model_id`, `resolved_model_id`, `model_revision`) detailed in Section 5.6. The registry is a clarification of *how the layers are named*, not a change to *what they mean*: `family_id` remains the sole cardinality axis, and developer/provider identity is read from the registry rather than parsed from a model id.

**A second axis the five layers do not capture: execution risk.** The identity layers govern *evidence trust* — may we count this review toward strict-P3. They say nothing about *execution risk* — what a route is permitted to touch when it runs (repo paths, network, shell, secrets). These are different axes: an advisory route can be evidence-untrusted yet still dangerous if it is allowed to run shell against the working tree. v2 keeps the five trust layers verbatim and adds execution risk as a **separate per-route policy** (Section 5.7), with a new preserved invariant capturing the separation (Section 11): **evidence trust and execution risk are different axes; advisory is not the same as safe to run shell.**

### 4.4 P14: model-selection exclusion

**P14** forbids any orchestrator from pinning a model for **another** family. External selection is `dispatch-family-review.sh --model auto` — delegating to the target CLI's default is the compliant path. Operator-owned pins (a human's local route choice) are kept distinguishable from AI-authored cross-family literal pins. v2's route plans (Section 5.3) are validated *as* P14-governed state, not as an escape from it.

### 4.5 Hash-bound receipts: the currency of consensus

A receipt binds prompt, raw output, stderr, and artifact by **sha256** in the **lifecycle-receipt inventory** (`manifest/lifecycle-receipt-inventory.schema.yaml`). Receipts are the only evidence the verifiers count. Route plans and capability scores are configuration and advice — they are **never** evidence, and v2 keeps that line absolute.

### 4.6 The verifier gates

The assurance is mechanical, not narrative. Two gates anchor it:

- **`scripts/verify-lifecycle.sh`** — the strict-P3 lifecycle receipt verifier; asserts D.6 closure is backed by a complete, hash-bound, multi-family review/verifier record, validating each receipt's hashes, frontmatter, and author-family exclusion.
- **`scripts/verify-d6-gate.sh`** — parses the D.6 final-approval gate artifact and asserts every Gate-table row is PASSED with an allowed evidence class (e.g. `test-pass`, `command-exit-0`), rejecting `static-inspection` and `not-run`.

These scripts are the contract. v2 adds new state objects *alongside* them and, where useful, new checks (e.g. the governed-path coverage rule of #86), but it does not rewrite the v1 verifiers in v2.0.

---

## 5. Pillar I — Connector and model breadth (Goal 1)

Goal 1 is to support **multiple connectors and multiple open models** — selecting routes deliberately and running a continuous capability assessment. The hard part is not wiring a new CLI; it is doing so without ever letting "this route is capable" leak into "this route may certify," and without letting "this route is advisory" leak into "this route is safe to run shell." Pillar I introduces a small set of durable objects and one derived behavior, all built to keep those walls intact.

The thesis line for this pillar is narrow and concrete: **v2 makes route resolution and run coordination explicit while preserving receipt-based certification.** The root cause this pillar primarily addresses is **RC-3** (provenance: consistency vs coverage vs authenticity), with the capability/substrate and selection-state concerns of **#87, #90, #94** handled honestly as independent point-fixes — each gets a first-class home here, but none is laundered into a single mechanism. The structural answer is to give "what a route can do" its own home, separate from `family`, separate from `evidence_trust_tier`, and separate from execution-risk policy.

### 5.1 route_plan and route_resolution: per-deliverable selection made explicit (idea 1.1)

A single route selected once, before Phase 0, **cannot represent different models per role** — a peer reviewer, an adversarial reviewer, a Phase-C implementer, and a D.2 code reviewer are different jobs that often want different routes. v2 replaces "one resolved route per deliverable" with two distinct concepts:

- **`route_plan`** — a per-deliverable mapping of **role/phase -> an ORDERED LIST of candidate routes**. The plan is durable operator state (Section 5.3). It says, declaratively, "for the B.1 peer role prefer route X then Y; for the B.2 adversarial role prefer route Z; for D.2 code review prefer a first-party certifying route."
- **`route_resolution`** — an **IMMUTABLE record of the single route selected for ONE dispatch ATTEMPT**. Every dispatch records its own `route_resolution_id`, which is carried into that dispatch's receipt. Switching models (a fallback, a retry, an operator override) creates a **NEW attempt + NEW `route_resolution`**; it never mutates a prior selection.

The thing that produces a `route_resolution` from a `route_plan` is the **route resolver**: a **deterministic function** of `(route_plan + live catalog + policy) -> ordered candidates`, from which the first eligible candidate is selected for the attempt. The resolver is a function, not a long-lived process — see Pillar II (Section 6.5) for where the per-attempt *dispatch-attempt state machine* lives.

**Concrete per-role example.** One lifecycle run can resolve different routes per role, each recording its own immutable `route_resolution`:

- **B.1 peer review** resolves to one open model (advisory, `self-asserted-router`).
- **B.2 adversarial review** resolves to a *different* open model (advisory, `self-asserted-router`).
- **C implementation** resolves to another route entirely.
- **D.2 code review** resolves to a first-party certifying route (`first-party-native`).

**No silent fallback.** A fallback that changes **family, serving provider, or trust tier** is a material event, not a transparent retry. Every such fallback is visible in two places: the `run_event_log` (the append-only operational ledger, Pillar II) records the attempt that failed and the new attempt that replaced it, and the **receipt** for the dispatch that actually produced evidence carries its own `route_resolution_id`. A reviewer can therefore always answer "which route actually ran, on which attempt, and did it cross a family/provider/trust boundary to get there?" from the recorded resolutions — never from prompt-text reconstruction.

The boundary the resolver enforces is the same one-directional shape v1 already implies (matching `docs/v2/route-planner-proposal.md`):

```text
role need -> candidate family -> serving provider -> execution connector
          -> model policy -> fallback policy -> trust / execution-evidence-class ceiling
```

Read it as three clean jobs: **roles** choose the *kind* of work; **route plans** choose *how* a family is executed and in what preference order; **receipts** prove *what actually happened*. The resolver preserves every v1 invariant verbatim — `family` stays the strict-P3 cardinality axis, `serving_provider`/`execution_cli`/`wire_protocol` stay metadata, `evidence_trust_tier` stays verifier-derived or clamped, and capability scores are not evidence. The resolver *recommends*; the verifiers *adjudicate*.

**D-plan: route_plan to route_resolution.** A per-deliverable `route_plan` maps each role/phase to an ordered candidate list; each dispatch attempt resolves the first eligible candidate into one immutable `route_resolution`, recorded with its own id and carried into the receipt.

```mermaid
flowchart TD
  PLAN["route_plan per deliverable<br/>role or phase to ordered candidates"]
  RES["route resolver deterministic function<br/>route_plan plus live catalog plus policy"]
  B1["B.1 peer -> open model A"]
  B2["B.2 adversarial -> open model B"]
  C["C implement -> route C"]
  D2["D.2 code review -> first-party certifying route"]
  RR1["route_resolution attempt 1 immutable id"]
  RR2["route_resolution new attempt on fallback immutable id"]
  REC["receipt carries route_resolution_id"]
  LOG["run_event_log records attempt and fallback"]

  PLAN --> RES
  RES --> B1
  RES --> B2
  RES --> C
  RES --> D2
  B1 --> RR1
  RR1 -->|"fallback crosses family or provider or tier"| RR2
  RR1 --> REC
  RR2 --> REC
  RR1 --> LOG
  RR2 --> LOG
```

### 5.2 Compositional capability records (idea 1.2)

Onboarding a connector or open model today means tacit knowledge about what that substrate can do. A single descriptor that lumps everything together repeats v1's mistake — it ends up mixing concerns owned by entirely different layers. v2 instead records capability as **compositional records by ownership layer**, each owned by the party that actually controls that property:

- **`model_capabilities`** — properties of the model / model API itself (e.g. context window, JSON mode, system-role support).
- **`protocol_capabilities`** — properties of the wire / API (e.g. streaming, tool-call protocol, chat vs responses surface).
- **`adapter_capabilities`** — properties of the adapter (e.g. prompt delivery shape: stdin vs argv).
- **`runner_capabilities`** — properties of the runner that executes shell / test suites (a runner property, *not* a model property).
- **`sandbox_capabilities`** — properties of the sandbox the route runs inside.
- **`policy_caps`** — the policy clamp the operator places on the above.

These compose into a single derived view, **`effective_route_capabilities`** — the COMPOSITION of `model_capabilities + protocol_capabilities + adapter_capabilities + runner_capabilities + sandbox_capabilities + policy_caps`. Onboarding an open model becomes a concrete task: **write or probe the capability records for each layer.** Crucially, tool-execution and suite-running are **OpenCode / sandbox / runner properties, not NeuralWatt-model properties** — they belong in `runner_capabilities` / `sandbox_capabilities`, never in `model_capabilities`. Putting "can run a test suite" on the model is the category error this decomposition exists to prevent.

**Evidence eligibility is NOT a capability.** The earlier single-descriptor draft carried an "evidence ceiling" *inside* the descriptor and used it to shape prompts — which reconnects the very layers this decomposition firewalls. v2 removes it: **evidence eligibility is not a capability field.** It is a **separate policy decision** (Section 5.5 / Section 5.9), derived from route lineage by the verifier. The capability records describe only what a route **CAN DO**; they carry no `evidence_trust_tier`, and declaring "I can run suites" does not raise any route's trust tier — that tier is verifier-derived from family lineage, `execution_cli`, `serving_provider`, and `wire_protocol` (`scripts/_lib/route_trust.py`), never from anything a capability record declares.

### 5.3 route_plan as durable operator state (idea 1.3)

The chosen routes should not be re-derived from prompt text on every run. v2 records **repo-level routing defaults and policy** as durable operator state in **`.llm-dev/routes.yaml`**: an operator-owned, **P14-governed** mapping of role/phase to ordered candidate routes plus connector policy, model policy, and fallback policy (operator-owned pins are legitimate; AI-authored cross-family literal pins are not). `routes.yaml` holds **defaults/policy, never secrets** — it references credentials and policy, it does not embed them. The **effective plan** for a given run is **snapshotted into that run** from these defaults at start, so a later edit to `routes.yaml` cannot retroactively change what a completed or in-flight run resolved against. The first-run UX collects these defaults before the first deliverable is scaffolded — **with non-interactive equivalents** so CI and fixtures can supply a plan without a prompt. (This is the same durability move that, at the lifecycle layer, kills the implicit-state defects — see Pillar II. The per-attempt `route_resolution` records, by contrast, are immutable run records, not operator-edited config; the authoritative run state lives in the run-state store, not in YAML — see the Storage note in Section 14.)

### 5.4 The capability assessment harness (idea 1.4)

Open models and new connectors mean the operator genuinely needs to know "is this route good enough for this role?" — a question v1 had no first-class home for. The **capability assessment harness** runs probes and emits **role-recommendation profiles**: a confidence level, an **execution-evidence-class CEILING** (the most this route is *allowed* to claim, never a floor), and an **expiry**.

**v1 of the assessment is deliberately small: three objective categories, not eight subjective dimensions.** The first version measures only what can be scored objectively from raw outputs:

1. **Protocol conformance** — streaming, tool calls, JSON output, system-role handling, malformed-response handling.
2. **Operational reliability** — latency, timeout rate, completion rate, tool-loop completion, context-limit behavior.
3. **Task quality** — versioned benchmark cases run with raw outputs retained and explicit scoring rules.

The richer subjective set (verdict-shape conformance, instruction-following, long-context alignment, code reasoning, adversarial sensitivity, product judgment, verification fit, operational fit) is the **eventual target**, not the first ship — those dimensions require judgment that is itself a review problem and are sequenced later.

**Every assessment is keyed by a full route fingerprint.** A result is valid only for the exact route it was measured on: `model_revision`, serving provider, adapter version, runner version, prompt-template version, sandbox config, and probe-suite version together form the fingerprint. **Any fingerprint change invalidates the result**; a TTL/expiry is a secondary, coarser backstop, not the primary invalidation mechanism. Mutable aliases (e.g. a `*-fast` alias) are fine for experimentation but are **not** a valid fingerprint component for a reproducible capability result.

**The schema-level wall.** The capability cache is **hard-walled from evidence by schema**: it has **NO `evidence_trust_tier` field** and **NO path into the lifecycle-receipt inventory**. The harness can recommend that a route is well-suited to an adversarial role; it can *cap* what that route may claim; it can **never promote** a route's trust tier. Eligibility for strict-P3 is the **verifier-derived `first-party-native` tier** keyed on route lineage (family + `execution_cli` + `serving_provider` + `wire_protocol`, per `scripts/_lib/route_trust.py`) — never a capability score. **Redaction proof is a separate, orthogonal gate**: it governs whether a secret-bearing route may be *configured into the plan at all* (the S2 redaction contract), not a term in the trust-tier derivation that decides strict-P3 eligibility. This is not a convention enforced by reviewers; it is enforced by the absence of a field.

### 5.5 Evidence eligibility is a separate policy decision (idea 1.5)

Two questions that the old single-descriptor draft conflated are kept strictly apart in v2:

- **What can this route DO?** Answered by `effective_route_capabilities` (Section 5.2) plus the time/latency budget.
- **What may this route's output COUNT AS?** Answered by an **evidence-eligibility policy** that is *not* part of the capability records — it is verifier-derived from route lineage and clamped by the execution-evidence-class ceiling.

The consequence is that **prompt shape depends on effective EXECUTION capabilities + time budget, not on evidence eligibility.** A substrate that cannot suite-run within its agentic timeout (the **agy** failure in **#87**) is dispatched a **lean-prompt** because its `runner_capabilities` / `sandbox_capabilities` and its time budget say it cannot run the suite — not because of any evidence ceiling. #87 closes as derived behavior: tie the dispatched prompt to the resolved route's *execution* capabilities and time budget, and the lean-prompt mode falls out without a manual flag. #87 is handled honestly here as a point-fix riding on `effective_route_capabilities`, not as a consequence of the durable-state core.

### 5.6 Canonical typed-ID registry (idea 1.6)

Identity must be **looked up, never spelled-out and parsed.** v2 introduces an explicit registry of typed identifiers so that no part of the system infers developer or provider identity from how a string happens to be written:

- `family_id` — the cardinality axis (unchanged in role).
- `model_developer_id` — who built the model.
- `serving_provider_id` — who serves the bytes.
- `execution_connector_id` — which connector executes the dispatch.
- `wire_protocol_id` — which transport/API surface is used.
- `requested_model_id` — what the operator/plan asked for.
- `resolved_model_id` — what the catalog actually resolved to.
- `model_revision` — the concrete revision behind the resolved id.

**Family-token vs model-id clarification (stated plainly).** The "provider = first hyphen-delimited segment" rule applies to **framework FAMILY TOKENS** (e.g. `claude-opus` -> provider `claude`), **NOT** to catalog model IDs like `zai-org/GLM-5.1-FP8`. Nothing in v2 parses a provider out of a catalog model id; provider identity comes from `serving_provider_id` in the registry. `family_id` remains the sole cardinality axis.

**Rename to de-collide the two `legacy-unattested` uses.** Two different concepts previously shared the string `legacy-unattested`: the route-eligibility tier and the receipt-signing status. v2 keeps the **route-eligibility tier** as `legacy-unattested` (a value of `evidence_trust_tier`, Section 4.3) and **renames the per-receipt signing status to `unsigned-legacy`**. The two no longer share a string: `evidence_trust_tier = legacy-unattested` answers "is this route's lineage eligible to certify?"; `unsigned-legacy` answers "does this receipt carry a valid signature?" (the #66 authenticity axis). This rename is used consistently throughout.

### 5.7 Execution-risk policy: a separate axis from evidence trust (idea 1.7)

"No raw secrets in route plans" is necessary but **not sufficient**. A route can be evidence-untrusted and still dangerous if it is permitted to run shell, reach the network, or read secret-bearing paths. v2 therefore attaches a **per-route execution-risk policy**, distinct from `evidence_trust_tier`, covering at least:

- data classification
- allowed repo paths
- redaction profile
- provider egress permission
- retention / training policy
- sandbox mode
- network access
- tool approval policy
- max command privileges

**Principle: ADVISORY is not the same as safe to run shell; EVIDENCE TRUST and EXECUTION RISK are different axes.** A route's evidence trust governs whether its output may count toward strict-P3; its execution-risk policy governs what it may touch when it runs. Neither implies the other.

**Defaults:**

- **External open-weight advisory reviewers** default to a **read-only workspace, no network tools, and no secret-bearing paths.**
- **Writing / shell** requires **explicit route permission plus a sandbox** — it is never implied by a route being advisory.
- **Certifying routes** are governed **separately, by evidence trust** — their execution-risk policy is set independently of their certification eligibility.

This axis is captured as a new preserved invariant in Section 11 (execution-risk / evidence-trust separation).

### 5.8 Open-model reach via a dynamic catalog: the *reason* this pillar exists

Capability assessment is not abstract machinery — it exists because the route surface is genuinely widening, and that surface is **discovered, not declared.**

**The catalog is discovered via a live `/v1/models` query, not hard-coded.** When the resolver runs, it records, per attempt: `requested_model_id` (what was asked for), `resolved_canonical_model_id` (what the catalog returned canonically), `catalog_snapshot_hash` (a hash of the catalog state at resolution time), and `provider_returned_model_id` (the raw id the provider reported). Mutable aliases (e.g. `*-fast`) are fine for experimentation but are **NOT** valid for reproducible capability results or for certification — only canonical, fingerprinted identities are.

- **Open models** such as **Qwen, GLM, Kimi (and DeepSeek)** are *examples* reachable **only if the authenticated catalog confirms them** via `/v1/models`; they are not permanent catalog facts. When present, they are reachable via **OpenCode + NeuralWatt**, resolve to `self-asserted-router`, and are therefore **advisory / dogfood only — never strict-P3**.
- **agy (Antigravity)** is the **default Google substrate** post consumer-cutoff; `agy` + `gemini` occupy **one** Google slot (they are one google slot, not two).

The advisory-vs-certifying line is the whole point: **open models expand the ADVISORY board, never the CERTIFYING board, until real attestation exists.** Capability assessment is how the operator gets real value from a Qwen or Kimi route — informed role recommendations — *without* that route ever counting toward the >=3 distinct non-author families of strict-P3. Connectors (OpenCode, NeuralWatt, claude-code-router, agy) are **not model families**; they are execution paths.

### 5.9 Diagram D3 — Compositional capability layers, and the policy wall

The capability-as-evidence objection ("if you can score a route, you can certify it") is answered structurally: capability and evidence eligibility live in *different objects*, and **no edge connects them**. Capability is the composition of ownership-layer records into `effective_route_capabilities`, which (together with the time budget) selects prompt shape. Evidence eligibility is a **separate policy box**, verifier-derived from route lineage; it has **no edge** from capability. The blocked relationship is the load-bearing part of this diagram.

```mermaid
flowchart TD
  subgraph Layers["Compositional capability layers - what a route CAN DO"]
    MC["model_capabilities"]
    PC["protocol_capabilities"]
    AC["adapter_capabilities"]
    RC["runner_capabilities tool exec and suite run"]
    SC["sandbox_capabilities"]
    POL["policy_caps operator clamp"]
    ERC["effective_route_capabilities composition"]
    MC --> ERC
    PC --> ERC
    AC --> ERC
    RC --> ERC
    SC --> ERC
    POL --> ERC
  end

  TB["time and latency budget"]
  SHAPE["prompt shape including lean-prompt"]
  ERC --> SHAPE
  TB --> SHAPE

  subgraph Policy["Evidence-eligibility policy - separate decision"]
    ETT["evidence_trust_tier verifier-derived from lineage"]
    P3["strict-P3 eligibility first-party-native only"]
    ETT --> P3
  end

  ERC -. "NO edge capability never sets eligibility" .-x ETT
```

*There is no edge from capability to evidence eligibility. Capability plus the time budget select prompt shape; evidence eligibility is a separate, verifier-derived policy. A high capability score recommends a role and caps a claim, but it cannot promote a `self-asserted-router` route to strict-P3 — enforced by schema, since the capability records have no trust-tier field and no path into the receipt inventory.*

---

## 6. Pillar II — Prepare for FSM adoption (Goal 3)

Goal 3 is the most easily over-read goal in this proposal, so it is bounded first by what it is *not*. v2 does **not** embed an engine, does **not** commit an FSM-engine wire/transport protocol, and does **not** rewrite the bash verifiers (`scripts/verify-d6-gate.sh`, `scripts/verify-lifecycle.sh`, `scripts/dispatch-family-review.sh`, et al.) onto a runtime in v2.0. v2's single Goal-3 deliverable is to make the framework's lifecycle **state expressible as a workflow definition** — explicit transitions, idempotency keys, gate-waits, and dispatch wait/result tracking — so that adoption *later* is a configuration step, not a rewrite. This is the same spine as Pillar I: **v2 makes route resolution and run coordination explicit while preserving receipt-based certification.** v2 names the state; v1 already proved the evidence.

### 6.1 Layering doctrine (idea 3.1)

Four systems sit in a stack, and v2 owns exactly one column of it. Conflating them is the single most common source of scope creep in FSM discussion, so the boundaries are stated as a contract before anything else.

| Layer | System | Owns | What it does NOT own |
|---|---|---|---|
| Control plane | Johnny-OS | host/runtime, approval rows, notifications, scheduling | workflow semantics; review verdicts |
| Durable engine | FSM (`ohjonathan/fsm` seed) | state persistence, transitions, retries, idempotency | what a phase *means*; what strict-P3 *proves* |
| Workflow semantics | **llm-dev (v2's column)** | phases, roles, gates, templates, receipts | the engine internals; the control plane internals |
| Doc graph | Ontos | document refs, dependency graph, context bundles | lifecycle execution; gate evaluation |

The `ohjonathan/fsm` seed engine is a generic durable state engine. It is **not** the company-os "Tool Router" or "proposal-lifecycle" pattern — those are different systems and must not be cited as the seed engine.

**Relationship to the open FSM-governance proposal ([#74](https://github.com/ohjonathan/llm-dev-framework/pull/74)).** PR #74 (policy-sovereign FSM governance) is a *complementary sibling*, not a dependency or competitor: it defines T0–T4 governance tiers bounding *how much authority* an adopted FSM may hold, while this proposal supplies the durable *state layer* such an engine would consume. The two are consistent — #74's "advisory classification + replay before durable execution" is the governance-tier expression of this proposal's shadow-before-authority migration, and both keep certification with receipts (the FSM never replaces strict-P3, D.5, D.6, or merge authority).

Two claims here have different citation strengths, and v2 keeps them separate. **The anti-merge firewall is normative and inherited verbatim.** The Meta-Orchestrator role spec's normative roles table (`docs/meta-orchestrator-role-spec-v1.0.md` §3.1) states the Meta-Orchestrator explicitly may **not** "merge `llm-dev` and FSM into one system"; v2 inherits *that* boundary verbatim and extends it to the schema layer. **The four-layer stack above is a proposal-level layering assumption, not ratified doctrine.** It corresponds to the source's §5.1 "Layer fence," which the source itself labels a "proposal-level layering claim, not as ratified pre-existing doctrine" (the underlying FSM-layering note is draft and is not present in this repo). v2 therefore adopts the four-layer stack as a layering *assumption* — matching the source's own framing — while treating only the anti-merge firewall as inherited verbatim. Under that assumption: llm-dev ships the **semantics** column; FSM adoption supplies the **engine** column; Johnny-OS supplies the **control-plane** column; Ontos supplies the **doc-graph** column.

**D4 — Layering stack** (arrows labeled by what crosses each boundary):

```mermaid
flowchart TD
  JOS["Johnny-OS control plane"]
  FSM["FSM durable engine seed"]
  LLM["llm-dev workflow semantics v2 deliverable column"]
  ONT["Ontos doc graph"]

  JOS -->|"approval rows"| LLM
  LLM -->|"transition events"| FSM
  FSM -->|"run_event_log operational transitions"| LLM
  LLM -->|"evidence_receipts evidence-producing transitions"| FSM
  LLM -->|"doc refs"| ONT
  ONT -->|"context bundles"| LLM
```

### 6.2 What "prepare for" means and does NOT (idea 3.2)

"Prepare for FSM adoption" has a precise, falsifiable definition and a matching list of explicit exclusions.

**It MEANS** producing four things that today do not exist as durable objects:

- **Explicit transitions** — every phase boundary named as a transition, not re-derived from artifacts on disk.
- **Idempotency keys** — a dispatch or transition can be replayed without double-counting (framework.md already references "exactly-once requires idempotency key"; v2 names where that key lives).
- **Gate-waits** — spec approval and merge approval modeled as waits on a gate condition, not as instantaneous side effects.
- **Dispatch wait/result tracking** — an in-flight dispatch is a tracked object with a pending/resolved status, not a grep over prompt text.

**It does NOT MEAN** any of the following, all of which are out of scope for v2.0:

- It does **not** embed the engine (`import fsm` is a non-goal).
- It does **not** fix or commit a wire protocol.
- It does **not** rewrite the v1 bash verifiers in v2.0 and does **not** change **strict-P3's acceptance predicate or what evidence proves** (verifier/dispatcher implementations may still change).
- It does **not** restamp, upgrade, or downgrade any historical receipt.

The test for "did v2 prepare correctly?" is simple and adversarially checkable: the v1 lifecycle must be expressible as a single workflow definition over a fixed, named state set **without** changing what any gate evaluates. If expressing it requires relaxing strict-P3, the preparation is wrong by construction.

### 6.3 The durable state objects v2 names (idea 3.3)

The "implicit-state defect class" is not abstract — it is four named objects that v1 reconstructs from artifacts every run and never holds. Naming them durably is what kills the issues, and each object maps to a concrete file/field rather than a vibe.

| State object | Durable home | Replaces (today) | Kills |
|---|---|---|---|
| **Run state** | per-run record (created -> ... -> terminal) | dispatch re-derived from prompt text; in-flight self-collision | #88, #89 |
| **Review-coverage state** | `reviewed_tree_digest` / `review_scope_digest` per round | board certified against a tree it may not cover | #86 |
| **Framework-version state** | repo-root `.framework-version` lock | submodule pointer drift leaking into a slice commit | #93 |
| **Route/capability state** | `.llm-dev/routes.yaml` + capability cache (Pillar I) | selection state lost on handoff; no home for "what a route can do" | #87 (via effective_route_capabilities), #94 (selection-drop aspect) |

The Route/capability state row's "Kills" column is restricted to the issues that genuinely live in `routes.yaml` / the capability cache: #87 (its lean-prompt shape is derived from the resolved route's effective EXECUTION capabilities and time budget) and the **selection-drop aspect** of #94's handoff. Two related issues do **not** live in route/capability state and are handled as separate point-fix homes, not as durable route state: **#90** (the `retro_shaped` artifact class — a new artifact shape, not a route/capability field) and **#91** (comment-aware/AST introspection on `scripts/grep-code-only.sh` — a parser, not stored state). #94 also has a non-selection aspect (the sibling-object hardening register + Phase-C refinement section) that is a handoff-template extension rather than `routes.yaml` state. Keeping these out of the table is what preserves the "each object maps to a concrete file/field rather than a vibe" promise above.

The review-coverage state (`reviewed_tree_digest` / `review_scope_digest`) deserves emphasis because it is both **FSM-prerequisite and v1-shippable**: it is the review-coverage state object, and `scripts/verify-d6-gate.sh` can fail when the governed code paths differ between the last round's reviewed tree and HEAD over the code-only pathspec (docs and `review-board/` excluded) — `git diff --quiet <reviewed_commit> HEAD -- <governed-code-pathspec>` — *today*, before any engine exists. This is the **`coverage_complete`** closure gate: D.6 closure becomes `strict_p3_core AND coverage_complete`, where `strict_p3_core` (the unchanged family/trust predicate) is **never relaxed** and `coverage_complete` only **adds** strictness on top of it (Section 2.1). It may fail a tree v1 would have passed when reviewed code differs from shipped code — added strictness, not a change to what `strict_p3_core` means. The other three objects are FSM-prerequisites: they make run identity, version pinning, and route selection durable so the lifecycle can be replayed deterministically.

### 6.4 The VSM: the lifecycle as one workflow definition over a proposed 10-state vocabulary (idea 3.4)

The **Vibing State Machine (VSM)** is the A/B/C/D/E lifecycle (plus Phase 0 and the optional pre-A entry points) expressed as **one** workflow definition over a generic ten-state vocabulary:

`created, ready, running, waiting_on_gate, waiting_on_dispatch, retry_scheduled, paused, completed, failed, cancelled`

This ten-state set is **v2's proposed canonical state vocabulary for the workflow definition** — authored here, not a property read off the `ohjonathan/fsm` seed engine. The seed's actual state set is not specified in any artifact this proposal can cite (the Meta-Orchestrator role spec §5 explicitly states the deliverable specifies no llm-dev/FSM RPC, API, schema, or wire format), so v2 does not assert the engine already has exactly these states. The claim is the inverse: this is the vocabulary the FSM engine would later **consume**, and a reviewer should evaluate it as a proposed mapping, not as a verified fact about the seed.

Three mappings are load-bearing and are the crux of "v2 changes how state is held, never what strict-P3 means":

- **Phases are not states.** A/B/C/D/E are *spans of work*; while a phase runs, the VSM is in `running`. The phase identity is a property of the run-state object, not a distinct engine state.
- **strict-P3 is a GATE CONDITION, not a phase and not a state.** It is the predicate evaluated at `waiting_on_gate` for merge approval: verified receipt evidence of >=3 distinct non-author review families across B.1/B.2/D.2/D.5, no same-provider adversarial, no undeclared self-review. The engine does not "know" strict-P3; it asks the llm-dev semantics layer "is the gate satisfied?" and the answer is computed by the existing verifiers (`verify-lifecycle.sh --mode strict-p3`, `verify-d6-gate.sh --strict-p3`). This is why FSM adoption cannot accidentally weaken strict-P3: the engine never owns the predicate.
- **Two ledgers, not one.** Operational transitions and evidence-producing transitions are recorded separately, and conflating them was the original over-claim. The **`run_event_log`** is an append-only ledger of *every* operational transition the VSM takes — dispatch attempts, retries, pauses, cancels, operator decisions. The **`evidence_receipts`** ledger records *only* evidence-producing dispatches and gates: each is a hash-bound receipt in the lifecycle-receipt inventory (`manifest/lifecycle-receipt-inventory.schema.yaml`), bound to prompt/raw/stderr/artifact sha256, exactly as in v1. The two ledgers are linked by `run_id` / `dispatch_id` / `attempt_id` / `route_resolution_id`. Evidence receipts are the ledger of **evidence-producing** transitions; the operational audit trail of *every* edge the VSM took lives in `run_event_log`, not in the receipt inventory. Neither ledger is configuration or advisory: the receipts remain the currency of consensus, and operational events are **never** strict-P3 evidence. (Section 6.5 makes this split structural with its own diagram.)

**Hash-binding the resolution, not just naming it.** Carrying a `route_resolution_id` in a receipt is not enough: a bare id binds nothing, so the audit metadata behind it could be altered independently of the prompt/raw/stderr/artifact hashes the receipt already binds. v2 therefore adds a **`route_resolution_sha256`** field to the receipt that references an **immutable dispatch manifest** containing: the plan digest, the policy digest, the catalog snapshot hash, the resolver version, the requested model, the selected catalog model ID, the provider-returned model ID, and the execution policy. This binds the resolution metadata to the evidence with the **same hash discipline** as the existing receipt fields — the resolution can no longer drift from the bytes it describes. The field is **additive and backward-compatible**: existing receipts are grandfathered (they carry no `route_resolution_sha256` and are never restamped), consistent with SC-7 and the forward-only provenance ladder. The dispatch manifest itself is an **immutable, content-addressed record in the run-state store** (the SQLite store of Section 6.4), keyed by its `route_resolution_sha256`; it is a run record, never an operator-edited file.

**D5 — VSM on the proposed ten-state vocabulary** (A/B/C/D/E + Phase 0 overlaid; spec/merge approval as `waiting_on_gate`, dispatch as `waiting_on_dispatch`, strict-P3 as a gate condition, terminals shown):

```mermaid
flowchart TD
  CREATED["created Phase 0 scope"]
  READY["ready"]
  RUN_A["running Phase A spec"]
  GATE_SPEC["waiting_on_gate spec_approval"]
  DISP_B["waiting_on_dispatch Phase B review"]
  RUN_C["running Phase C implement"]
  DISP_D["waiting_on_dispatch Phase D review"]
  GATE_MERGE["waiting_on_gate merge_approval D.6"]
  RUN_E["running Phase E retro"]
  RETRY["retry_scheduled"]
  PAUSED["paused"]
  DONE["completed"]
  FAIL["failed"]
  CANC["cancelled"]

  CREATED --> READY
  READY --> RUN_A
  RUN_A --> GATE_SPEC
  GATE_SPEC --> DISP_B
  DISP_B --> RUN_C
  RUN_C --> DISP_D
  DISP_D --> GATE_MERGE
  GATE_MERGE -->|"gate condition strict-P3 satisfied"| RUN_E
  GATE_MERGE -->|"gate condition not satisfied"| RUN_C
  RUN_E --> DONE
  DISP_B -.->|"dispatch error"| RETRY
  DISP_D -.->|"dispatch error"| RETRY
  RETRY -.-> DISP_B
  RETRY -.-> DISP_D
  GATE_SPEC -.-> PAUSED
  RUN_A -.-> FAIL
  READY -.-> CANC
```

The diagram shows strict-P3 as the **labeled condition on the edge out of `waiting_on_gate merge_approval`**, never as a node — that placement is the whole point.

### 6.5 Three distinct mechanisms: route resolver, dispatch-attempt state machine, lifecycle state machine (idea 3.5)

An earlier framing modeled route configuration as a pre-Phase-0 "route-resolution FSM." That conflated three genuinely different things into one long-lived machine, and the conflation is the bug. Route *selection* is not a long-lived state machine at all — it is a deterministic function evaluated per dispatch. Per-dispatch *execution* is a state machine, but it is the dispatch-attempt machine, not a setup machine. The lifecycle is the only machine that owns phases and gates. v2 separates them into three named mechanisms.

**1. The route resolver — a deterministic function, not an FSM.** The route resolver is a deterministic function: `route_plan + live catalog + policy -> ordered candidate routes`. It is evaluated *per dispatch*, not held as a long-lived machine with states it walks through over time. Given a `route_plan` (the per-deliverable mapping of role/phase -> an ordered list of candidate routes, from Pillar I) plus the live discovered catalog (Section 5) and the active policy, it returns the ordered candidates for *this* dispatch. Re-running it with the same inputs yields the same ordering; switching models is just re-running it (or advancing to the next candidate), never mutating a prior decision. The only residue of the old "setup FSM" worth keeping is a **thin setup state** for the genuine cases where first-run probing or an operator-decision wait must block before a route can be resolved at all (no profile yet, or a fallback that requires human sign-off). When neither applies, route configuration is *just the resolver function* — there is no machine to be in.

**2. The dispatch-attempt state machine — the second state machine.** Each dispatch is one **attempt**, and every attempt is **terminal**: it walks a small explicit state machine `selected, submitted, running` and then ends in exactly one of `succeeded | failed | cancelled`. There is **no `retrying` attempt state and no re-submission of the same attempt** — a failed attempt is never mutated back into flight. A logical DISPATCH may retry, but retry scheduling is owned by the **parent dispatch**, and **every** submission creates a **new `attempt_id` with its own `route_resolution`** — an immutable record of the single route selected for that one attempt. Switching to a different candidate route after a failure is just another such new attempt, never a mutation of the prior one. This terminality is deliberate: because no attempt is ever reused, each `attempt_id` maps to exactly one submission, which **simplifies idempotency and makes audit reconstruction unambiguous**. Every attempt records its own `route_resolution_id`, carried into its receipt; every operational transition of the attempt is appended to `run_event_log` (Section 6.4). A fallback that changes family, provider, or trust tier is therefore **visible** in `run_event_log` and in the receipt — and any *certifying* fallback that crosses a family, provider, or trust boundary requires **operator approval and a board-plan revision**, not merely a log entry (advisory fallbacks remain visible-in-log only). There is no silent fallback.

**3. The lifecycle state machine (the VSM).** The third mechanism is the Vibing State Machine of Section 6.4: it owns the A/B/C/D/E phases plus Phase 0, and the gate conditions including strict-P3. The lifecycle machine does not own route selection and does not own per-dispatch execution; it **consumes** the immutable `route_resolution` of each dispatch as an input fact and never reaches back to re-resolve, reconfigure a connector, or re-probe a model. This one-directionality is what prevents an active orchestrator from silently redirecting another family's substrate mid-lifecycle (P14), and it keeps route/capability state firewalled from the receipt inventory (capability scores are configuration/advisory, never evidence).

Why three mechanisms instead of one pre-Phase-0 FSM: today route resolution is *implicit and interacting* — smeared across dispatch wrappers and prompt text — while the lifecycle is reconstructed from artifacts. Implicit machines that interact through side effects are exactly the condition that produced #87, #88, #89, #94. Naming a **deterministic resolver function**, an **explicit dispatch-attempt state machine**, and the **lifecycle state machine** — with the lifecycle consuming an immutable per-dispatch `route_resolution` through one declared, one-directional interface — is strictly safer than the implicit tangle: selection becomes reproducible, per-dispatch execution becomes an inspectable set of named transitions, and fallbacks become visible operational events instead of emergent bugs.

**D6 — Resolver, dispatch-attempt machine, lifecycle machine** (the resolver function feeds each dispatch attempt; each attempt produces an immutable `route_resolution` the lifecycle consumes through one one-directional interface):

```mermaid
flowchart LR
  subgraph RES["Route resolver deterministic function"]
    RP["route_plan role or phase to ordered candidates"]
    POL["live catalog plus policy"]
    SETUP["thin setup state first-run probe or operator-decision wait"]
    ORD["ordered candidate routes"]
    RP --> ORD
    POL --> ORD
    SETUP -.-> ORD
  end

  subgraph ATT["Dispatch-attempt state machine every attempt terminal"]
    SEL["selected"]
    SUB["submitted"]
    RUNN["running"]
    SUCC["succeeded terminal"]
    AFAIL["failed terminal"]
    ACANC["cancelled terminal"]
    SEL --> SUB --> RUNN --> SUCC
    RUNN --> AFAIL
    RUNN --> ACANC
  end

  PDISP["parent dispatch owns retry scheduling"]
  AFAIL -->|"retry spawns NEW attempt_id new route_resolution"| PDISP
  PDISP -->|"new attempt"| SEL

  subgraph VL["Lifecycle state machine VSM phases"]
    P0["Phase 0 scope"]
    PA["A spec"]
    PB["B spec review"]
    PC["C implement"]
    PD["D code review"]
    PE["E retro"]
    P0 --> PA --> PB --> PC --> PD --> PE
  end

  ORD -->|"selected route per dispatch"| SEL
  SUCC -->|"per dispatch immutable route_resolution consumed by lifecycle"| PB
  SUCC -->|"per dispatch immutable route_resolution consumed by lifecycle"| PD
```

**D6b — Two ledgers** (every operational transition lands in `run_event_log`; only evidence-producing dispatches and gates also produce an `evidence_receipt`; the two are linked by shared ids):

```mermaid
flowchart LR
  ATTEMPT["dispatch attempt or gate transition"]
  REL["run_event_log append-only operational ledger"]
  EVR["evidence_receipts evidence-producing only hash-bound"]
  KEYS["linked by run_id dispatch_id attempt_id route_resolution_id"]

  ATTEMPT -->|"every operational transition"| REL
  ATTEMPT -->|"only if evidence-producing"| EVR
  REL --- KEYS
  EVR --- KEYS
```

The split is load-bearing: `run_event_log` is authoritative for **scheduling** (what the run did and may do next), while `evidence_receipts` plus the verifiers remain authoritative for **certification**. Operational events in `run_event_log` are never strict-P3 evidence.

### 6.6 Shadow/dual-run migration posture and its acceptance gate (idea 3.6)

v2 ships the state schemas and a **state-emitter** that produces engine-ready state, but it does **not** flip authority. Artifact reconstruction (the v1 way: rebuild lifecycle state from artifacts on disk) stays **authoritative for scheduling**; the state-emitter runs in **shadow** alongside it, emitting the same state projection in workflow-definition form without anyone trusting it yet. There is no `import fsm` and no committed FSM-engine wire protocol in this phase.

Authority flips only through one explicit **acceptance gate**: a strict-P3 board confirms that **shadow == reconstructed on a fixture corpus**. Only after that confirmation does the state-emitter become authoritative **for scheduling**, with artifact reconstruction **demoted to a fallback verifier** (a cross-check, not the source of truth). The flip is scoped precisely: the state projection becomes authoritative for **scheduling** — deciding where a run is and what it may do next — and is **never** authoritative for certification. Certification stays with `evidence_receipts` plus the verifiers at every rung; no state projection, shadow or promoted, can satisfy or weaken strict-P3. This makes the migration itself subject to the framework's own evidence discipline — the thing that decides whether the new scheduling layer is trustworthy is a strict-P3 board, not a benchmark or a vibe.

**D7 — Shadow/dual-run migration** (reconstruction authoritative for scheduling while emitter shadows; acceptance gate; authority flip scoped to scheduling, certification untouched):

```mermaid
flowchart LR
  RECON["artifact reconstruction AUTHORITATIVE for scheduling"]
  EMIT["state-emitter SHADOW engine-ready projection"]
  GATE{"acceptance gate shadow equals reconstructed on fixture corpus strict-P3 confirmed"}
  EMIT2["state-emitter AUTHORITATIVE for scheduling only"]
  RECON2["artifact reconstruction fallback verifier"]
  CERT["evidence_receipts plus verifiers AUTHORITATIVE for certification at every rung"]

  RECON --> GATE
  EMIT -.->|"compared against"| GATE
  GATE -->|"flip scheduling authority"| EMIT2
  GATE -->|"demoted"| RECON2
  EMIT2 -->|"cross-checked by"| RECON2
  EMIT2 -.->|"never certifies"| CERT
```

This completes the maturity ladder for Pillar II: from **implicit interacting state** (today) to **explicit shadow state** (v2 ships) to **state authoritative for scheduling** (post-acceptance-gate), with strict-P3 unchanged and certification still owned by `evidence_receipts` plus the verifiers at every rung — exactly the provenance-ladder discipline (consistency -> coverage -> authenticity, Section 9) applied to lifecycle state instead of to receipts.

---

## 7. Pillar III — Resolve the open backlog (Goal 2)

Goal 2 is to address all ten open GitHub issues. The temptation is to treat them as ten unrelated patches: a timeout here, an `exit 64` there, a missing lock file, a grep that trips over a comment. v2 also rejects the opposite over-reach — the claim that the whole backlog "collapses into one structural change." The honest middle is this: **two** genuine root causes — RC-1 (implicit lifecycle state) and RC-3 (provenance proves consistency, not coverage or authenticity) — name a real **class** of defects that a single durable-state primitive resolves. The remaining issues are **independent point-fixes handled honestly as themselves**. RC-2 and RC-4 are retained only as **thematic groupings** of those independent point-fixes (Section 3), not as load-bearing mechanisms: grouping them aids exposition but does not subsume them through one object.

This is the narrowed thesis applied to the backlog: **v2 makes route resolution and run coordination explicit while preserving receipt-based certification.** The durable-state primitive directly resolves #86, #88, #89, #93. #66's authenticity rung is *prepared for* — the `unsigned-legacy` slot is named — but **not resolved**: it requires an independent signing mechanism (HMAC/ed25519 + RFC + threat model), so by Falsifier A it is prerequisite-adjacent, not subsumed. The remaining issues — **#87, #90, #91, #92, #94** — are independent point-fixes; v2 fixes each as itself rather than laundering it through the primitive.

We group the ten issues into the four defect classes below. Each class gets a short preamble: the two RC-1/RC-3 classes explain why their issues are the **same defect in different clothes**; the two RC-2/RC-4 groupings explain only why their independent point-fixes are *thematically* related. A single consolidated table then maps every issue to its defect, its v2 mechanism, and its disposition tag (`subsumed`, `v2-owned point-fix`, or `FSM-prerequisite`).

### 7.1 Class 1 — Implicit lifecycle state (RC-1)

These issues all share one shape: the framework reconstructs "where am I in the lifecycle and what have I already done" from artifacts on every run, because that state is never **held** anywhere durable. #88 re-derives review dispatch parameters from prompt text and fails `exit 64` when the prompt forgets to re-cite `--artifact-path`; #89 lets a closure-phase dispatch self-collide with its own in-flight entry in the lifecycle-receipt inventory; #86 certifies a strict-P3 board with no `reviewed_tree_digest` binding receipts to the reviewed code (a tree binding, not commit-SHA equality); #93 has no repo-root `.framework-version` lock, so a framework submodule bump can leak into an unrelated slice. The same absence — no durable run-state object, no review-coverage-state object, no framework-version-state object — produces four different failures. Name the state objects (Pillar II, Section 6.3) and all four have a home.

### 7.2 Class 2 — Dispatched prompt/check decoupled from the resolved substrate (RC-2)

Here the defect is that a prompt or a gate check is authored *blind* to a structured description of the thing it runs over. RC-2 is two-sided by design (Section 3.2). #87 is the **decoupled-from-substrate** member: it fires a suite-running review prompt at the Google `agy` agentic substrate, which times out because the prompt shape is not coupled to the resolved route's effective EXECUTION capabilities and time budget — the missing model is the substrate's declared execution capabilities. #91 is the **decoupled-from-structure** member: it runs whole-file keyword/cardinality greps that collide with descriptive comments, because the gate has no model of code-versus-comment — the missing model is the file's program structure. The compositional capability records and execution-capability-tied prompt shaping (Pillar I, Section 5) close #87 as derived behavior. #91 is different in kind: it is a missing *parser*, not a missing state object, so it is not subsumed by the durable-state mechanism — it needs a small, self-contained structural-introspection fix on top of `scripts/grep-code-only.sh`, and is dispositioned as a v2-owned point-fix accordingly.

### 7.3 Class 3 — Provenance proves consistency, not authenticity or coverage (RC-3)

Today a receipt proves only that prompt, raw output, stderr, and artifact hash together — it proves **consistency**. It does not prove the board **covered the shipped governed code** (coverage), nor that the receipt was **produced by the claimed dispatcher** (authenticity). #86 is the coverage face: a strict-P3 D.6 board can certify a tree it never reviewed when late post-concurrence code ships board-uncovered. v2 closes this with the additive **`coverage_complete`** gate (D.6 closure = `strict_p3_core AND coverage_complete`): it only *adds* closure strictness and never relaxes the unchanged `strict_p3_core` family/trust predicate. The binding is to the reviewed **tree**, not to a commit SHA — commit identity is not code identity, since merges, rebases, and metadata-only commits change the SHA without changing the reviewed code. #66 is the authenticity face: receipts are unsigned, so a receipt's binding is only as trustworthy as the local tree that holds it. These are two rungs of one provenance ladder (Section 9), not two separate features.

### 7.4 Class 4 — Selection/communication state has nowhere to live (RC-4)

Capability ("what a route can do") and inter-slice communication state are conflated with, or dropped by, structures built for other purposes. #90 has no first-class retro artifact class, so retros are forced into the `## Verdict` shape they don't fit. #94's slice-handoff template silently drops two kinds of state: sibling-object hardening scope (other verbs that write the same governed object) and mid-build Phase-C architectural pivots. Both are state with no declared home — exactly the gap the capability cache and route profile fill for *selection* state (Pillar I), applied here to *artifact-shape* and *handoff* state.

### 7.5 Consolidated backlog disposition

| Issue | Defect | v2 mechanism | Disposition |
|-------|--------|--------------|-------------|
| #86 | strict-P3 D.6 certifies a board that may not cover the shipped governed code; no tree binding ties receipts to the reviewed code (coverage face of RC-3, and RC-1) | Review-coverage state: record `reviewed_tree_digest` / `review_scope_digest` (against `base_tree_digest` at `pathspec_version`) per round; add the `coverage_complete` closure gate so D.6 closure = `strict_p3_core AND coverage_complete` — fail unless the governed code paths are unchanged between the reviewed state and HEAD (e.g. `git diff --quiet <reviewed_commit> HEAD -- <governed-code-pathspec>`; `scripts/grep-code-only.sh` exclusions; docs/review-board excluded). `coverage_complete` only adds strictness and never relaxes `strict_p3_core`. The SHA-naming acknowledgment override must either trigger another review or downgrade the result from strict-P3 — never preserve strict certification while bypassing coverage | FSM-prerequisite (also v1-shippable) |
| #88 | round-2+ review dispatch fails `exit 64` unless the prompt re-cites `--artifact-path` (RC-1) | Run state holds the prior round's receipt; auto-bind artifact path from it; fire the guard only on genuine drift | subsumed |
| #89 | D.6/E dispatch through the wrapper self-collides with its own in-flight inventory entry (RC-1) | Run state separates in-flight registry from completed inventory; closure phases live outside the receipt-completeness check | subsumed (prerequisite-adjacent) |
| #93 | no repo-root `.framework-version` lock; an in-progress submodule bump leaks into an unrelated slice (RC-1) | Framework-version state: `.framework-version` lock file + per-slice verify that HEAD's submodule pointer matches the lock, with a dedicated bump escape hatch | FSM-prerequisite |
| #87 | Google `agy` substrate times out on suite-running review prompts; lean-prompt not tied to the resolved route's runner/sandbox execution capabilities and time budget (RC-2) | `effective_route_capabilities` (runner/sandbox) + time budget select the prompt shape; lean-prompt becomes derived behavior | subsumed |
| #91 | cardinality/keyword grep gates collide with descriptive comments (RC-2) | Comment-aware / structural (AST) introspection layered on `scripts/grep-code-only.sh` instead of whole-file grep | v2-owned point-fix |
| #66 | receipts are consistency-bound but unsigned; no authenticity (RC-3) | Signed dispatch provenance design (R-28/R-29): HMAC-SHA256 local tier, ed25519 CI tier, permissive->enforce migration, legacy grandfathering; ships NO crypto now; Section P9 preserved verbatim | design-only (prerequisite-adjacent) |
| #90 | no first-class retro artifact class; retros forced into the verdict shape (RC-4) | Add a `retro_shaped` artifact class (frontmatter + a retro section; no `## Verdict` requirement) | v2-owned point-fix |
| #94 | slice-handoff template drops sibling-object hardening scope and mid-build Phase-C pivots (RC-4) | Extend the handoff template with a sibling-object hardening register + a Phase-C refinement section | v2-owned point-fix |
| #92 | dispatch wrapper hangs when an external-CLI exec path inherits the runner's stdin (no root cause — honest tactical exception) | Uniform `</dev/null` detachment on every branch that does not deliver the prompt on stdin | v2-owned tactical point-fix (honest exception) |

### 7.6 Closing argument

v2 introduces a small number of primitives: durable **run state**, **review-coverage state** (`reviewed_tree_digest` / governed-path diff), **framework-version state** (`.framework-version`), the **compositional capability records** (`effective_route_capabilities`), and a couple of explicitly-named artifact classes. Most of the ten issues are not independent bugs — they are what the *absence* of those primitives looks like from several angles. The durable-state primitive directly resolves the **subsumed/FSM-prerequisite set: #86, #88, #89, #93** (lifecycle / coverage state) plus the selection-state lineage of Pillar I. #66 is *prepared for*, not resolved — its authenticity rung needs an independent signing mechanism (Falsifier A), so it is prerequisite-adjacent. The remaining four are **v2-owned point-fixes that ride alongside the mechanism, not through it**: #91 (a missing parser, RC-2's decoupled-from-structure member), #90 and #94 (homeless artifact-shape/handoff state, RC-4), and #92 (the genuine one-off wrapper stdin hang). Naming those four as separate — rather than forcing them through the primitive — is precisely what keeps the one-mechanism claim disciplined rather than over-fitted. Fix the primitives and the implicit-state class of the backlog drains; the four point-fixes are handled honestly as themselves.

---

## 8. Integration: how the three pillars reinforce each other

The three pillars are not three independent workstreams that happen to ship together. They are three views of **one mechanism**: a durable, tree-bound state model recorded across two complementary ledgers. Pillar I makes *selection* state durable as a per-deliverable `route_plan` whose per-dispatch `route_resolution` records are immutable; Pillar II makes *lifecycle* state expressible as a workflow definition; and Pillar III makes *coverage* a property of the **evidence_receipts** that record every evidence-producing transition (with authenticity *prepared for*, design-only), while every operational transition — including the #93 framework-version lock check — is recorded in the **run_event_log**. The cleanest way to see the reinforcement is to walk a single deliverable end-to-end.

### 8.1 One concrete end-to-end trace

Consider a deliverable that arrives with **no route plan** — a fresh repo, or a fixture corpus with `.llm-dev/routes.yaml` absent. The decisive point is that **a single route selected once before Phase 0 cannot represent different models per role**; v2 resolves a route **per dispatch**, not once for the whole run.

1. **Pillar I — the route resolver produces a per-deliverable route_plan, and each dispatch records its own route_resolution.** Because no plan exists, first-run setup probes available connectors against their compositional capability records and writes a durable **route_plan** to `.llm-dev/routes.yaml` (P14-validated as state, never an AI-authored cross-family pin, no raw secrets). The route_plan maps each role/phase to an **ordered list of candidate routes**, so different roles get different candidates — for example: **B.1 peer review** -> one open advisory model; **B.2 adversarial review** -> a different open model (different provider, so no same-provider adversarial); **C implementation** -> another route; **D.2 code review** -> a first-party certifying route. At dispatch time the **route resolver** — a deterministic function of `(route_plan + live catalog + policy)` — yields ordered candidates, and the chosen candidate is written as an **immutable `route_resolution`** carrying its own `route_resolution_id`. Each dispatch records its own resolution; switching models (a fallback) creates a **new dispatch attempt and a new route_resolution**, never a mutation of a prior one. Any fallback that changes family, provider, or trust tier is **visible in the run_event_log and in the receipt** — there is no silent fallback. Advisory fallbacks are visible-in-log; any **certifying** fallback that crosses a family, provider, or trust boundary additionally requires **operator approval and a board-plan revision** — visibility alone is not enough to keep certification. Every resolution carries a derived `effective_route_capabilities`, a derived `evidence_trust_tier`, and an execution-evidence-class **ceiling** — all advisory, never a promotion. Resolution is a function the lifecycle *consumes*; it never owns setup.

2. **Pillar II — the lifecycle state machine advances B/D as a workflow definition while the dispatch-attempt state machine tracks each dispatch.** With route_resolutions available per dispatch, the Vibing State Machine (Section 6.4) drives the A/B/C/D/E lifecycle as one workflow definition over v2's proposed ten-state vocabulary. Entering the Phase B review board, the run moves `ready -> running`; while it awaits a non-author family's dispatched verdict it sits in `waiting_on_dispatch`; while it awaits a strict-P3 quorum it sits in `waiting_on_gate`, where **strict-P3 is a gate condition, not a phase**. Each individual dispatch advances through the separate **dispatch-attempt state machine** (`selected -> submitted -> running` then terminally `succeeded`, `failed`, or `cancelled` — no `retrying` state; the parent dispatch spawns a **new attempt with a new `route_resolution`** on retry), and every such transition is appended to the **run_event_log**. The same machinery carries D.2/D.5/D.6. Crucially, the run-state and per-attempt records held here are exactly what closes #88 (artifact path auto-bound from the prior round's receipt — no `exit 64`) and #89 (in-flight registry distinct from completed inventory — no self-collision). The bugs disappear because the state the wrapper used to re-derive from prompt text is now *held*.

3. **Pillar III — operational transitions land in run_event_log; evidence-producing transitions land in evidence_receipts.** v2 keeps two ledgers, linked by `run_id` / `dispatch_id` / `attempt_id` / `route_resolution_id`. The **run_event_log** is the append-only record of every operational transition — dispatch attempts, retries, pauses, cancels, fallbacks, operator decisions — and is **not** strict-P3 evidence. The **evidence_receipts** ledger is the existing hash-bound receipt model, unchanged in meaning, recording only evidence-producing dispatches and gates: hash-bound over prompt/raw/stderr/artifact sha256. The state projection is authoritative for **scheduling**; receipts plus verifiers remain authoritative for **certification**. v2 extends the evidence receipts with a coverage binding now and prepares an authenticity binding — additions to the *records of transitions*, not to their meaning:
   - **Tree-binding (#86).** Each review round records `reviewed_tree_digest` / `review_scope_digest`. The D.6 gate (`scripts/verify-d6-gate.sh`) fails unless the governed code paths are unchanged between the reviewed state and HEAD over the code-only pathspec — so a board can no longer certify a tree it did not cover.
   - **Optional authenticity (#66).** When the signing path is authorized, the same receipt carries an HMAC-SHA256 (local) or ed25519 (CI) signature — design-only today, Section P9 preserved verbatim.

   **Framework-version state (#93) is operational, not a receipt property.** The transition that opens the slice compares HEAD's submodule pointer against the `.framework-version` lock and records the outcome in **run state / `run_event_log`**, so a framework bump cannot ride along invisibly. It lives on the operational ledger, not the evidence ledger — keeping receipt semantics untouched for what is fundamentally a lock check.

The diagram below shows the two ledgers touching all three goals: per-dispatch route_resolutions in, lifecycle and dispatch-attempt transitions across (operational into run_event_log), coverage/authenticity properties stamped onto the evidence receipts on the way out.

**D8 (integration view): One deliverable, three pillars, two linked ledgers.**

```mermaid
flowchart LR
  D["Deliverable, no route plan"] --> RP["route_plan in .llm-dev/routes.yaml"]
  RP --> RES["route resolver function: route_plan plus live catalog plus policy"]
  RES -->|"per dispatch immutable route_resolution"| VSM["Vibing lifecycle FSM Pillar II"]
  VSM -->|"operational transitions: attempts retries pauses cancels fallbacks"| REL["run_event_log operational"]
  VSM -->|"evidence-producing B.1 B.2 D.2 D.5 D.6 transitions"| LED["evidence_receipts hash-bound"]
  REL -. "linked by run_id dispatch_id attempt_id route_resolution_id" .- LED
  LED -->|"reviewed_tree_digest governed-path diff"| C86["Closes 86 coverage"]
  REL -->|"run state holds prior receipt"| C88["Closes 88 and 89"]
  REL -->|"framework-version lock in run state"| C93["Closes 93"]
  LED -.->|"optional HMAC or ed25519 design-only"| C66["66 authenticity design-only"]
```

The reinforcement is scoped precisely, not overclaimed. The durable-state primitive serves the **subsumed and FSM-prerequisite issues — #86, #88, #89, #93 — plus G1 route resolution through the same model**: the route_plan is just the first row of the same durable-state model whose later rows are run state and review-coverage state, and the evidence receipts that record evidence-producing transitions are the same receipts that carry the coverage binding (and, when authorized, the design-only authenticity binding). **#66's authenticity rung is *prepared for*, not subsumed** — design-only; see Section 9. The four **v2-owned point-fixes (#90, #91, #92, #94)** are deliberately **NOT** folded into the mechanism — they ride alongside it as named exceptions. That is the point: naming them as separate features is the same honesty discipline applied to #92 in Section 3.5, and it is what keeps the narrowed thesis disciplined rather than over-fitted. Make state a first-class object once, and Goals 1, 2, and 3 are reinforced by the same primitive for the issues that genuinely live in state — without laundering the point-fixes through it.

---

## 9. Provenance maturity

v2 changes how state is **held**, never what strict-P3 **means**. Provenance is the clearest place to keep that promise precise, because two of the open issues (#86, #66) are easy to conflate and must not be. We model provenance as a three-rung **maturity ladder**, where each rung is a strictly stronger property of a receipt and v2 advances the ladder by *at most one rung* without ever rewriting the rungs below it.

| Rung | Property | Status in v2 | Issue |
|------|----------|--------------|-------|
| 1. Consistency | A receipt's prompt, raw output, stderr, and artifact hashes agree with each other (hash-bound in the lifecycle-receipt inventory). | Already true today (v1). | — (baseline) |
| 2. Coverage | The certified board actually reviewed the governed code being shipped: per-round `reviewed_tree_digest` / `review_scope_digest`, and at D.6 the governed code paths are unchanged between the reviewed state and HEAD over the code-only pathspec (e.g. `git diff --quiet <reviewed_commit> HEAD -- <governed-code-pathspec>`) — a tree/path diff, not commit-SHA equality. This is the additive `coverage_complete` closure gate (D.6 closure = `strict_p3_core AND coverage_complete`). | Shipped in v2 (v1-compatible; adds closure strictness, never relaxes `strict_p3_core`). | #86 |
| 3. Authenticity | A receipt was demonstrably produced by the claimed dispatcher: HMAC-SHA256 local tier / ed25519 CI tier, `permissive`->`enforce` migration, legacy receipts grandfathered as `unsigned-legacy`. | **Design-only.** Ships no crypto in v2.0; Section P9 preserved verbatim. | #66 |

The single most important distinction this section makes: **tree-binding (#86) is a COVERAGE improvement, not an AUTHENTICITY claim.** Coverage is bound to the reviewed **tree**, not to a commit SHA: **commit identity is not code identity**, since merges, rebases, and metadata-only commits change the SHA without changing the reviewed code. Recording `reviewed_tree_digest` and failing D.6 unless the governed code paths are unchanged between the reviewed state and HEAD proves the board *saw the code it certified*. It says nothing about *who* produced the receipt — an attacker or a buggy local tree could still fabricate a coverage-correct receipt. That gap is rung 3, and rung 3 is #66, which v2 explicitly defers: the R-28/R-29 signed-provenance design (`docs/r28-r29-signed-provenance-design.md`) lands as design residuals only, the local default adds no dependency, and local receipts stay "consistency-bound but unsigned" exactly as Section P9 states.

The override is constrained accordingly. When governed code has changed but an operator names the SHA difference as benign, the acknowledgment **must either trigger another review of the changed paths or downgrade the result from strict-P3** — it must **never** preserve strict certification while bypassing coverage. A coverage gap is closed by re-review or by a lower certification tier, never by an unverified assertion.

Three rules govern climbing the ladder:

- **One rung at a time.** v2 takes rung 1 -> rung 2 (#86) for real, and prepares — but does not occupy — rung 3 (#66). No receipt is restamped, upgraded, or downgraded retroactively.
- **Lower rungs are never relaxed.** Adding coverage does not weaken consistency, and the `coverage_complete` gate never relaxes the `strict_p3_core` family/trust predicate — it only adds closure strictness on top of it; adding authenticity later will not weaken either. Capability scores and route profiles remain configuration/advisory and never become evidence at any rung.
- **Legacy is grandfathered, not rewritten.** When authenticity eventually ships, pre-existing receipts are classified `unsigned-legacy` as a **per-receipt signing-status** property rather than being re-signed or invalidated, and the verifier lands `permissive` (a no-op for everyone) before any `enforce` cutover.

> **Axis note — two uses of `legacy-unattested` that must not be conflated.** The #66 authenticity classification uses a *distinct* label, `unsigned-legacy`, precisely so it never shares a string with the route tier. It is a **per-receipt signing-status** property on the authenticity axis (does this receipt carry a valid signature?), **not** the **route-level `evidence_trust_tier`** value `legacy-unattested` derived by `scripts/_lib/route_trust.py` (does this route's lineage make it eligible to certify?). The two are different axes — receipt signing status (`unsigned-legacy`) vs. route eligibility (`legacy-unattested`) — and the authenticity label **never** feeds the strict-P3 cardinality/eligibility derivation.

**D9: The 3-rung provenance maturity ladder**, annotated with which issue occupies each rung.

```mermaid
flowchart TD
  R1["Rung 1 Consistency: hash-bound receipt v1 today"]
  R2["Rung 2 Coverage: reviewed_tree_digest governed-path diff unchanged at D.6 issue 86 ships in v2"]
  R3["Rung 3 Authenticity: signed receipt HMAC local or ed25519 CI issue 66 design-only"]
  R1 -->|"v2 advances here"| R2
  R2 -.->|"deferred, P9 preserved"| R3
  note["Coverage is tree and path diff, not commit-SHA equality - override re-reviews or downgrades from strict-P3"]
  R2 --- note
```

The maturity ladder is the governance contract for provenance: it lets reviewers check, at a glance, that v2 strengthens *what receipts attest to* (coverage) without touching *what strict-P3 requires* (>=3 distinct non-author review families, verified receipt evidence), and without prematurely claiming the authenticity it has only designed for.

---

## 10. Non-goals

v2 is deliberately bounded. The following are stated explicitly so reviewers can hold the proposal to them, and so no slice can quietly grow past the boundary.

- **No engine embedded.** v2 ships no `import fsm`, no runtime, no scheduler, no execution loop. The deliverable is the schema/semantics column only; the durable ENGINE remains `ohjonathan/fsm` and the host/control-plane remains Johnny-OS.
- **No FSM-engine wire protocol committed.** "No wire protocol committed" means no FSM-engine wire/transport protocol: v2 defines no over-the-wire dispatch/result transport for the durable engine, and the interface between the route resolver and the lifecycle state machine is described as a one-directional contract, not a serialized protocol. v2 DOES define framework-local config/state schemas — `route_plan`, the compositional capability records, and `run_event_log` — which are local config/state, not a committed engine transport.
- **No crypto, schema, or signing verifier shipped for #66.** R-28/R-29 signed dispatch provenance ships as DESIGN-ONLY. No ed25519 CI-tier or hmac-sha256 local-tier verifier lands in v2.0. **Section P9 text stays verbatim**; local receipts remain "consistency-bound but unsigned" until a maintainer authorizes the CI-tier signing path.
- **Connectors are NOT model families.** OpenCode, Neuralwatt, claude-code-router, and agy are connectors/substrate, not lineage families. Family stays the SOLE cardinality axis; a connector never adds, removes, or substitutes a family slot (`agy` + `gemini` remain ONE Google slot).
- **Capability/benchmark scores are NEVER strict-P3 evidence.** A capability score, confidence value, or probe result is configuration/advisory. It can recommend a route and set an execution-evidence-class CEILING; it can never satisfy a review-board requirement.
- **Route profiles are NEVER a substitute for dispatch receipts.** `.llm-dev/routes.yaml` and the capability cache are durable operator/advisory state. Consensus is still proven only by hash-bound receipts in the lifecycle-receipt inventory.
- **No AI-authored cross-family model pins bypass P14.** External selection is `--model auto`; operator-owned pins stay distinguishable from AI-authored cross-family literal pins. The route planner does not become a P14 loophole.
- **No raw secrets in route profiles or capability caches.** Route/capability state stores references and policy, never raw keys or tokens.
- **The state machines are NOT merged.** The deterministic route resolver, the dispatch-attempt state machine, and the lifecycle state machine stay distinct, with a one-directional interface (the lifecycle CONSUMES selected-route evidence; it never owns route configuration).
- **The two ledgers are NOT collapsed.** `run_event_log` (every operational transition — dispatch attempts, retries, pauses, cancels, operator decisions) and `evidence_receipts` (only evidence-producing dispatches and gates) stay distinct objects. Operational transitions are NOT strict-P3 evidence; the existing hash-bound receipt model remains the ledger of evidence-producing transitions only.
- **No historical-receipt restamping, upgrade, or downgrade.** No existing receipt is re-hashed, re-tiered, re-certified, or back-stamped with coverage context. Existing receipts are grandfathered; the provenance ladder advances forward-only.
- **Strict-P3's acceptance predicate and evidence MEANING remain unchanged; implementations may change.** Strict-P3's acceptance predicate and evidence MEANING remain unchanged; the dispatcher, verifier, and state-storage IMPLEMENTATIONS may change. v2 changes how state is HELD, not what evidence proves. The state projection is authoritative for SCHEDULING; receipts and verifiers remain authoritative for CERTIFICATION.
- **v2 does not dictate Johnny-OS or Ontos internals.** v2 specifies only the boundary contract (what state objects llm-dev emits and what the host may consume), not approval-row layout, runtime, notifications, or doc-graph structure.

---

## 11. Preserved invariants

Each invariant below is numbered and written to be individually testable: a reviewer should be able to point at any body section and check it against the corresponding item, and a verifier author should be able to write a fixture for each. v2 preserves all of them VERBATIM; none is relaxed.

1. **Strict-P3 is unchanged.** Strict-P3 still requires verified receipt evidence of **>=3 distinct non-author review families** across phases B.1 / B.2 / D.2 / D.5, with NO same-provider adversarial and NO undeclared self-review (P13 caveat if overlap). v2 adds no new path to strict-P3 and removes none of its requirements. A **certifying fallback** that crosses a family, provider, or trust boundary requires **operator approval and a board-plan revision** — never merely an entry in `run_event_log`; advisory fallbacks remain visible-in-log only, but no boundary-crossing fallback may silently keep certification.
2. **Family is the sole cardinality axis.** Lineage/cardinality is counted by `family` only. `serving_provider` (data/compliance metadata), `execution_cli` (executable provenance), and `wire_protocol` (transport metadata) NEVER contribute to board cardinality. Connectors and substrates do not mint family slots.
3. **`evidence_trust_tier` stays verifier-derived.** The tier is derived by the verifier (e.g. `scripts/_lib/route_trust.py`), NEVER author-asserted or author-trusted, with values `first-party-native | attested-third-party | self-asserted-router | legacy-unattested`. Today only `first-party-native` is strict-P3-eligible (`route_trust.py` `STRICT_P3_ELIGIBLE_TRUST_TIERS`); `attested-third-party` becomes eligible only once a named attestation mechanism exists (it is contingently, not categorically, ineligible — see O4), and `self-asserted-router` / `legacy-unattested` are never eligible through this field. A stored tier that overstates the verifier-derived tier is rejected.
4. **P14 is intact.** No orchestrator may pin a model for ANOTHER family; external selection is `--model auto` resolved mechanically at dispatch. Operator-owned pins remain distinguishable from AI-authored cross-family literal pins. The route planner is validated AS state under P14, not exempted from it.
5. **Receipts are the currency of consensus.** Consensus is proven only by hash-bound (prompt / raw / stderr / artifact sha256) receipts in the lifecycle-receipt inventory. Route profiles and capability scores are configuration/advisory and are NEVER evidence.
6. **Capability cannot promote trust.** Capability assessment can NEVER promote a self-asserted-router route to strict-P3. Eligibility is the verifier-derived `first-party-native` tier keyed on route lineage (family + `execution_cli` + `serving_provider` + `wire_protocol`, per `scripts/_lib/route_trust.py`) — never a capability score. Redaction proof is a separate, orthogonal gate governing whether a secret-bearing route may be configured at all (the S2 redaction contract), not a term in the eligibility derivation. By schema, the capability cache has NO `evidence_trust_tier` field and NO path into the receipt inventory (hard-walled).
7. **One-role-per-session, orchestrator/worker separation, evidence discipline.** P10 (one role per session), P1 (orchestrator/worker separation), and P2 (evidence discipline) hold unchanged. State objects do not let a session carry two roles, and an orchestrator still does not perform worker review.
8. **Section P9 unsigned-local boundary is preserved.** Local receipts stay "consistency-bound but unsigned" until a maintainer authorizes the CI-tier signing path. The P9 text is not edited by v2; #66 ships design-only and does not cross this boundary. When authenticity eventually ships, the per-receipt signing-status label is `unsigned-legacy` — a distinct string from the route-eligibility tier `legacy-unattested`, so receipt signing status and route eligibility never share a token.
9. **Execution risk and evidence trust are different axes.** "No raw secrets in profiles" is necessary but NOT sufficient: an ADVISORY route is not thereby safe to run shell. Every route carries per-route EXECUTION-RISK policy — data classification, allowed repo paths, redaction profile, provider egress permission, retention/training policy, sandbox mode, network access, tool approval policy, max command privileges — that is DISTINCT from its `evidence_trust_tier`. The two are never collapsed: evidence trust governs what a route may CERTIFY; execution risk governs what a route may DO to the workspace. Defaults: external open-weight advisory reviewers run read-only in the workspace, with no network tools and no secret-bearing paths; writing or shell access requires explicit route permission plus a sandbox; certifying routes are governed separately by evidence trust. A high evidence tier never grants execution privilege, and broad execution privilege never raises the evidence tier.
10. **Deterministic non-interactive installs are preserved.** Every first-run/route-setup UX has a non-interactive equivalent for CI and fixtures. Setup remains deterministic and reproducible; no interactive-only step becomes load-bearing for verification.

---

## 12. Anticipated objections

This section pre-empts the adversarial review by stating the strongest objection against each load-bearing claim and answering it on principle.

### O1 — Scope creep: why not just point-fix the 10 issues?

Because four of the ten share one root cause — implicit lifecycle state reconstructed from artifacts each run — and point-fixing them independently produces four incompatible bespoke mechanisms for the same missing object. v2 names ONE state layer beneath the existing evidence layer, and #86/#88/#89/#93 fall out of it as views. The honest exception is #92 (wrapper stdin hang), which v2 ships as a tactical point-fix and explicitly does NOT force under a root cause — that honesty is the boundary that proves this is not creep.

### O2 — Capability scores will be abused as strict-P3 evidence

The capability cache is hard-walled from evidence by schema, not by convention: it has no `evidence_trust_tier` field and no write path into the lifecycle-receipt inventory. A score can only lower an execution-evidence-class CEILING and recommend a route; it can never raise eligibility. Success criterion SC-2 ships a negative fixture proving a maximal score on a self-asserted-router route still resolves non-strict.

### O3 — FSM adoption breaks the receipt model

v2 does not adopt an FSM; it makes lifecycle state EXPRESSIBLE as a workflow definition. Operational transitions (dispatch attempts, retries, pauses, cancels, operator decisions) are recorded in the `run_event_log`; `evidence_receipts` remain the ledger of EVIDENCE-PRODUCING transitions only — the same hash-bound bytes, never restamped. Coverage context is added only via a backward-compatible receipt schema version or a hash-bound coverage manifest referenced by the existing receipt (SC-7); existing receipts are grandfathered. strict-P3 is modeled as a GATE CONDITION, not a phase, so its acceptance predicate and what evidence proves are unchanged.

### O4 — Open models can't be trusted for review

Correct, and v2 encodes that: open models (Qwen, GLM, Kimi via OpenCode+Neuralwatt) resolve to `self-asserted-router` and expand the ADVISORY/dogfood board only, never the CERTIFYING board. They cannot be promoted to strict-P3 by any capability score. They join the certifying board only if a **named attestation mechanism is designed, reviewed, and accepted by the board AND the verifier derives an eligible tier** — reaching `attested-third-party` is necessary but **not** sufficient. Merely labeling a route `attested-third-party` does not make it strict-P3-eligible: today that tier is explicitly non-eligible in `scripts/_lib/route_trust.py` (`ATTESTED_THIRD_PARTY_S1_PROBLEM`: it "has no S1 attestation mechanism and is not strict-P3 eligible"). This is a future, evidence-gated step, not a v2 claim.

### O5 — tree-binding (reviewed_tree_digest) breaks every historical receipt

It does not, because binding is forward-only and the D.6 check is scoped to a code-only pathspec (docs/review-board excluded) with an explicit SHA-naming acknowledgment override. No historical receipt is re-hashed or back-stamped (a stated non-goal). New rounds record the `reviewed_tree_digest` coverage binding; old rounds remain valid as-is and simply predate coverage-tier provenance.

### O6 — Splitting resolution from the lifecycle is over-engineering

Route resolution and the lifecycle are already entangled today — IMPLICIT and interacting through side effects — which is exactly why selection state is dropped on handoff (#94) and dispatch is re-derived from prompt text (#88). v2 makes the seam explicit: a deterministic route resolver (a function of `route_plan` + live catalog + policy), a dispatch-attempt state machine where every attempt is terminal (selected, submitted, running, then exactly one of succeeded, failed, or cancelled — no retrying state; retry spawns a new attempt under the parent dispatch), and the lifecycle state machine, with a one-directional interface (the lifecycle consumes selected-route evidence; it never owns route configuration). Three explicit objects with a declared interface are strictly safer than two implicit machines interacting through artifacts, and they are deliberately NOT merged.

### O7 — Signed provenance commits a crypto dependency the project has avoided

#66 ships as DESIGN-ONLY: no ed25519, no hmac-sha256, no signing verifier in v2.0. Section P9's "consistency-bound but unsigned" text is preserved verbatim. The design specifies a permissive->enforce migration with legacy grandfathering so that, if a maintainer ever authorizes signing, it lands as a no-op over every existing receipt first (the future #66 acceptance criterion in Section 14) — the dependency is described, not incurred.

### O8 — Shadow/dual-run doubles maintenance

Temporarily, and on purpose. Artifact-reconstruction stays AUTHORITATIVE for scheduling while a state-emitter produces engine-ready state in shadow. Authority flips only after a strict-P3 board confirms `shadow == reconstructed` on a fixture corpus (SC-4), and even then only for SCHEDULING — certification stays with receipts and verifiers. The duplication is a finite migration cost that buys a falsifiable cutover, instead of an unverifiable big-bang rewrite.

### O9 — If state becomes authoritative, a forged state object is a new attack surface

This is precisely why authority over certification never flips and why the provenance ladder exists: the state projection becomes authoritative only for SCHEDULING and only after reconstruction-equivalence is proven, while certification stays with `evidence_receipts` plus the verifiers. Authenticity (signed provenance, #66) is the named NEXT rung after coverage. Until then, the durable state object is a CACHE over receipts for scheduling, and the hash-bound receipt inventory remains the source of truth — forging state cannot manufacture consensus.

### O10 — OpenCode is the wrong connector for the open models; you meant Codex

No. OpenCode is NeuralWatt's documented coding-agent integration today. Current Codex custom providers require the Responses wire API, while NeuralWatt documents `/v1/chat/completions` but not `/v1/responses`; direct Codex-to-NeuralWatt use would therefore require a Responses-compatible bridge. The open-model breadth goal is reached over chat/completions via OpenCode + NeuralWatt; Codex remains a SEPARATE first-party OpenAI route on the Responses API, not the target of the open-model integration. So OpenCode is the right call here, not the wrong one.

---

## 13. Success criteria

These are checkable at proposal altitude. Each is falsifiable by a fixture or a verifier run; none requires reading implementation internals.

1. **SC-1 — One state primitive plus one additive gate close four issues via one fixture corpus.** A single durable run-state primitive resolves #88 (artifact re-binding), #89 (in-flight self-collision), and #93 (.framework-version lock); #86's coverage face additionally requires the **additive `coverage_complete` gate** (Section 2.1), not the run-state primitive alone — together proven against one shared fixture corpus, not bespoke patches.
2. **SC-2 — Capability cannot buy strict-P3 (negative fixture).** A negative fixture in which a self-asserted-router open-model route carries a MAXIMAL capability score still resolves non-strict and produces no strict-P3 receipt.
3. **SC-3 — D.6 fails when the governed code paths changed since review.** This tests `coverage_complete` (the additive D.6 closure gate), NOT `strict_p3_core` — it deliberately *rejects* a tree v1 would accept when reviewed code differs from shipped code, which is added closure strictness, not a change to what `strict_p3_core` means (Section 2.1). Coverage is bound to the TREE, not to commit-SHA equality (commit identity != code identity: merges, rebases, and metadata commits change the SHA without changing reviewed code). At D.6, `scripts/verify-d6-gate.sh` fails strict closure unless the governed code paths are unchanged between the reviewed state and HEAD — e.g. `git diff --quiet <reviewed_commit> HEAD -- <governed-code-pathspec>` over the code-only pathspec (docs/review-board excluded) — recording the `reviewed_tree_digest` / `review_scope_digest` / `base_tree_digest` / `pathspec_version` coverage binding. The SHA-acknowledgment override must NOT preserve strict certification while bypassing coverage: it either triggers another review or downgrades the result out of strict-P3.
4. **SC-4 — shadow == reconstructed.** On the fixture corpus, the shadow state-emitter's output is equivalent to artifact-reconstruction; reconstruction remains authoritative for scheduling and the equivalence is confirmable by a strict-P3 board before any authority flip. The flip, if taken, is scoped to scheduling only; certification stays with receipts and verifiers.
5. **SC-5 — Lean-prompt is route-derived, not flag-driven.** The substrate-aware lean-prompt mode (#87) is selected by the RESOLVED route's effective EXECUTION capabilities + time budget, not by a manual prompt-shape flag — demonstrable by changing only the resolved route and observing the prompt shape change.
6. **SC-6 — No engine, no wire protocol shipped.** A grep/inventory of v2.0 shows no embedded FSM runtime and no committed FSM-engine wire protocol; the FSM artifact is a schema/workflow-definition only.
7. **SC-7 — Coverage context is added compatibly; existing receipts are grandfathered; setup stays deterministic.** The #86 coverage binding (`reviewed_tree_digest` / coverage manifest referenced by the receipt) is added via a BACKWARD-COMPATIBLE receipt schema version OR a hash-bound coverage manifest REFERENCED by the existing receipt — not by re-stamping bytes; every existing receipt validates unchanged and is grandfathered, never restamped. ("Byte-untouched" is not a credible claim once evidence needs new coverage context.) Separately, every route/first-run setup step has a verified non-interactive equivalent that runs in CI without prompts.
8. **SC-8 — One run dispatches three roles to three models through one connector, advisory-only.** A single lifecycle run dispatches THREE roles to THREE different NeuralWatt models through ONE OpenCode connector, records each `route_resolution` independently (each with its own immutable `route_resolution_id` carried into its receipt), and produces NO strict-P3 evidence from those advisory routes — proving the multi-model goal without diluting certification.
9. **SC-9 — Identity is looked up, never parsed (negative fixture).** A negative fixture proves that no code path parses a provider or developer out of a catalog model id during the trust-tier derivation (`scripts/_lib/route_trust.py`); identity is taken only from the typed registry (Section 5.6), upholding the Section 4.2 first-hyphen clarification (which applies to framework family tokens, not catalog model ids). Analogous to SC-2's negative fixture.

---

## 14. Independent workstreams

The narrowed thesis (Sections 2-3) is honest that v2 has TWO genuine root causes — implicit lifecycle state (RC-1) and provenance that proves consistency but not coverage or authenticity (RC-3) — resolved by one durable-state core (multi-model `route_plan`/`route_resolution` plus the named state objects). The remaining work does NOT collapse into that core. It is a set of INDEPENDENT workstreams that ride alongside the core and are sequenced AFTER it, each handled honestly as itself rather than laundered through the primitive.

This section names them and orders them by DEPENDENCY, not by date. It deliberately commits no calendar; "after the core" means "depends on the core landing first," nothing more.

The independent workstreams, sequenced after the multi-model + durable-state core:

- **#66 — signed provenance (RFC + threat model).** The authenticity rung of the provenance ladder: an RFC plus an explicit threat model for HMAC-SHA256 (local) / ed25519 (CI) signing, with a `permissive`->`enforce` migration and legacy grandfathering. Ships no crypto in v2.0; Section P9 stays verbatim. Depends on the coverage rung being real first (coverage is rung 2, authenticity rung 3), so it follows the durable-state core. When it eventually ships, the per-receipt signing-status label is `unsigned-legacy`, kept distinct from the route-eligibility tier `legacy-unattested`. **Future acceptance criterion (when signing ships, not a v2.0 criterion):** the permissive signed-provenance verifier is a no-op on every existing receipt — exercised in a dry run, the permissive tier passes every receipt currently in the inventory, with zero existing receipts invalidated, restamped, or downgraded.
- **#90 — retro artifact shape.** A first-class `retro_shaped` artifact class (frontmatter plus a retro section; no `## Verdict` requirement) so retros stop being forced into the verdict shape. Independent of route resolution and of coverage binding; sequenced after the core only because it is lower priority, not because it depends on it.
- **#91 — structural/AST parser.** Comment-aware / AST introspection layered on `scripts/grep-code-only.sh` so cardinality/keyword grep gates stop colliding with descriptive comments. This is a missing PARSER, not a state object — it is explicitly not subsumed by the durable-state mechanism and rides as a self-contained point-fix.
- **#92 — stdin detachment.** Uniform `</dev/null` detachment on every dispatch branch that does not deliver the prompt on stdin, fixing the wrapper hang. The genuine tactical one-off; it sits under no root cause and depends on nothing in the core.
- **#94 — handoff-template change.** Extend the slice-handoff template with a sibling-object hardening register plus a Phase-C refinement section, so selection state and mid-build pivots survive handoffs. Its selection-drop aspect is informed by the durable-state core (it consumes `route_resolution` records), so it follows the core; its template aspect is independent.
- **FSM shadow migration.** The shadow-before-authority migration: ship the state schemas and a state-emitter that runs in shadow, flip authority (for scheduling only) only after a strict-P3 board confirms shadow equals reconstructed on a fixture corpus. This is the largest dependent workstream — it presupposes the durable state objects exist to be emitted — and is therefore last in dependency order. It never changes what strict-P3 means.

**Storage note (the run-state store is committed).** Several of these workstreams — and the durable-state core itself — require a run-state/event store with real concurrency guarantees, because the framework already runs concurrent sessions on repositioned branches. The store must provide **atomicity**, **compare-and-swap** (so a dispatch-attempt transition or a `route_resolution` write cannot race another session), and **monotonic ordering** (so `run_event_log` is a faithful append-only ledger). Mutable YAML offers none of the three and so cannot be the authoritative store. v2.0 therefore **chooses SQLite** for the run-state/event store: it supplies the atomicity, compare-and-swap, and monotonic ordering needed for `run_event_log` and `route_resolution` writes. **`.llm-dev/routes.yaml` remains repo-level routing defaults**, snapshotted per run (Section 5.3); the **authoritative run state lives in the SQLite store, not in YAML.** This makes the multi-model advisory criterion (SC-8) executable: a single run records each `route_resolution` independently in the store, with its own immutable `route_resolution_id` carried into its receipt.

```mermaid
flowchart TD
  CORE["Multi-model and durable-state core: route_plan, route_resolution, run state, coverage state"]
  I66["#66 signed provenance RFC and threat model"]
  I90["#90 retro artifact shape"]
  I91["#91 structural AST parser"]
  I92["#92 stdin detachment"]
  I94["#94 handoff-template change"]
  SHADOW["FSM shadow migration"]
  CORE --> I66
  CORE --> I94
  CORE --> SHADOW
  I90 -. "independent, lower priority" .-> CORE
  I91 -. "independent parser fix" .-> CORE
  I92 -. "independent tactical one-off" .-> CORE
```

---

## 15. Open questions for review

These are carried forward from `docs/v2/route-planner-proposal.md` and extended with cross-pillar questions that only arise once state, capability, and FSM-readiness are treated as one model. They are open ON PURPOSE — the proposal does not pre-decide them.

Carried from the route-planner proposal:

1. Which first-run setup prompts and non-interactive installer flags should populate the chosen `.llm-dev/routes.yaml` route-profile contract?
2. Which failure policies should ship first: halt-and-ask, next-connector, same-family fallback model, or explicit one-off override?
3. Which role-shaped probes are required before the planner can recommend a model for peer, alignment, adversarial, product, verifier, or authoring roles?
4. How should capability profiles expire when provider-hosted open-source model ids, connector behavior, or route configs change — TTL, fingerprint-change invalidation, or probe-on-drift?
5. How should first-run setup display recommendations without over-claiming strict-P3 eligibility?

New cross-pillar questions:

6. **Where does the VSM workflow definition live — llm-dev or fsm?** Is the Vibing State Machine's workflow definition owned by llm-dev (workflow semantics) and merely CONSUMED by the seed engine, or is it co-located with `ohjonathan/fsm`? v2's stated deliverable is the schema/semantics column only, which argues for llm-dev ownership — but the boundary needs an explicit ruling.
7. **Coverage binds to the TREE, not the commit (RESOLVED).** This question — whether #86 coverage binds to a commit SHA or the reviewed tree — is now resolved in favor of the TREE / governed-path diff. Commit identity is not code identity: merges, rebases, and metadata commits change the SHA without changing reviewed code, and concurrent-session branch repositioning makes SHA equality unreliable. Coverage is therefore the `reviewed_tree_digest` / `review_scope_digest` / `base_tree_digest` / `pathspec_version` binding plus a governed-path diff (`git diff --quiet <reviewed_commit> HEAD -- <governed-code-pathspec>`) at D.6, per SC-3. It is recorded here as a resolved decision rather than an open question.
8. **Where do the compositional capability records live?** Are the `model_capabilities` / `protocol_capabilities` / `adapter_capabilities` / `runner_capabilities` / `sandbox_capabilities` / `policy_caps` records manifest-adjacent schemas (alongside `manifest/lifecycle-receipt-inventory.schema.yaml`), `.llm-dev/` operator-state schemas, or connector-owned probe outputs? Their home determines whether onboarding an open model is a repo change or an operator-local action.
9. **Which dispatch-attempt failure policies ship first?** Question 2 above concerns the route resolver (the deterministic function over `route_plan` + live catalog + policy); this asks which transitions of the dispatch-attempt state machine (`selected -> submitted -> running` then terminally `succeeded | failed | cancelled`; retry spawns a new attempt under the parent dispatch rather than a `retrying` state) get concrete failure handling in v2.0 versus deferred — including which fallbacks that change family/provider/trust-tier surface in `run_event_log` and the receipt.
10. **How do capability profiles expire relative to the execution-evidence-class ceiling?** When a profile's fingerprint changes (or its TTL backstop fires), does the resolved route's execution-evidence-class ceiling tighten to a conservative default, or does the route become unselectable until re-probed? This is the cross-pillar version of question 4 — it ties capability state to dispatch behavior.

**Resolver-to-lifecycle interface (reprise of the Pillar II diagram), for grounding the questions above.** The deterministic route resolver runs per dispatch and feeds the dispatch-attempt state machine; the lifecycle state machine owns the phases. The interface is one-directional — the lifecycle CONSUMES selected-route evidence and never owns route configuration.

```mermaid
flowchart LR
  subgraph RR["route resolver and dispatch-attempt"]
    PLAN["route_plan ordered candidates"] --> RES["route resolver function"]
    RES --> SEL["selected route_resolution"]
    SEL --> SUB["dispatch-attempt: submitted running"]
    SUB --> SUCC["succeeded terminal"]
    SUB --> FAILED["failed terminal"]
    SUB --> CANC["cancelled terminal"]
    FAILED -->|"retry spawns new attempt_id"| PD["parent dispatch owns retry"]
    PD --> SEL
  end
  SEL -->|"selected-route evidence"| L
  subgraph VL["lifecycle state machine"]
    L["phase 0"] --> AE["phases A through E"]
    AE --> GATE["strict-P3 gate condition"]
  end
  RR -.->|"one-directional"| VL
```
