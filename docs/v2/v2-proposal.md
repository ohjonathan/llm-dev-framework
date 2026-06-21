---
id: v2-master-proposal
type: spec
role: framework-scope-proposal
bundle: llm-dev-v2
status: proposed
target_release: v2.0.0
date: 2026-06-20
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

> **Status banner.** This is a proposal. It commits no engine, no wire protocol, and no change to v1 dispatch/verifier/strict-P3 behavior. v2 changes how state is **held**, never what strict-P3 **means**. One-liner: **"v2 names the state; v1 already proved the evidence."**

## Table of contents

1. [Purpose and scope](#1-purpose-and-scope)
2. [Thesis: the implicit-state ceiling](#2-thesis-the-implicit-state-ceiling)
3. [Root causes](#3-root-causes)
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
14. [Open questions for review](#14-open-questions-for-review)

---

## 1. Purpose and scope

This document proposes **v2** of the `llm-dev-framework`. v1 established the framework's **evidence layer**: hash-bound lifecycle receipts (prompt/raw/stderr/artifact sha256 entries in the `manifest/lifecycle-receipt-inventory.schema.yaml` inventory) plus verifier-derived trust (`scripts/_lib/route_trust.py`, the `scripts/verify-*.sh` family). v2 proposes the **state layer** that sits beneath that evidence: it makes the framework's lifecycle state — where a run is, what commit a review board actually covered, which framework version a slice is pinned to, and which route/connector resolved a dispatch — **explicit, durable, and queryable**, instead of reconstructed from bash, inventory YAML, and prose on every run.

v2 is organized around three goals: **G1** support multiple connectors and multiple open models (selection plus a running capability assessment); **G2** address all ten open GitHub issues; and **G3** prepare for FSM adoption. The unifying argument (Section 2) is that one structural change — naming the state — serves all three at once.

**This is a single self-contained proposal.** It absorbs and supersedes, for review purposes, the route-planner content of `docs/v2/route-planner-proposal.md` and the signed-provenance content of `docs/r28-r29-signed-provenance-design.md`: a reviewer needs no external reading to adjudicate it. Where those documents are cited, it is for provenance and exact terminology, not as a prerequisite. The proposal stays at **ideas altitude** — falsifiable claims a reviewer can check — and deliberately does not descend into a file-by-file implementation plan or a schema dump. Real repo paths appear only to anchor terms (e.g. `framework.md`, `scripts/verify-d6-gate.sh`, `scripts/grep-code-only.sh`, `scripts/dispatch-family-review.sh`).

**Who consumes this framework.** The framework is consumed as a governance/orchestration harness by hosts such as Johnny-OS and company-os, which wrap the lifecycle to drive approvals, runtime, and notifications around it. v2 specifies only the **boundary contract** those hosts consume (state schemas and semantics); it does not dictate their internals. Note explicitly: company-os internal patterns (e.g. its Tool Router, its proposal-lifecycle) are **not** the same thing as the `ohjonathan/fsm` seed engine referenced in G3, and this document never conflates the two.

### 1.1 What v2 preserves (non-negotiable)

v2 changes how state is **held**, never what strict-P3 **means**. The following v1 invariants are preserved verbatim and are out of scope for relaxation (Section 11 numbers them for individual testing):

- The **A/B/C/D/E** lifecycle plus **Phase 0** and the pre-A entry points (proposal / triage / validation).
- **strict-P3**: verified receipt evidence of **>=3 distinct non-author review families** across phases **B.1 / B.2 / D.2 / D.5**; no same-provider adversarial counted as strict-P3 evidence; no undeclared self-review (P13 caveat applies on overlap).
- The **five identity layers**: `family` (sole lineage/cardinality axis), `serving_provider` (data/compliance metadata, not cardinality), `execution_cli` (executable provenance, not cardinality), `wire_protocol` (transport metadata), and `evidence_trust_tier` (verifier-derived eligibility gate, never author-trusted; values `first-party-native | attested-third-party | self-asserted-router | legacy-unattested`).
- **P14** model-selection exclusion, **P10** one-role-per-session, **P1** orchestrator/worker separation, **P2** evidence discipline.
- **Receipts are the currency of consensus**; route profiles and capability scores are configuration/advisory and are **never** evidence. Capability assessment can never promote a `self-asserted-router` route to strict-P3.
- **Section P9** stays verbatim: local receipts remain "consistency-bound but unsigned" until a maintainer authorizes the CI-tier signing path.

### 1.2 What v2 explicitly does not do (non-goals)

No engine is embedded; no wire protocol is committed; no crypto/schema/signing verifier ships for the signed-provenance RFC (#66), and Section P9 text is unchanged. Connectors (OpenCode, Neuralwatt, claude-code-router, agy) are **not** model families. Capability/benchmark scores are never strict-P3 evidence, and route profiles are never a substitute for dispatch receipts. No AI-authored cross-family model pin bypasses P14, and no raw secrets live in route profiles or capability caches. The two FSMs introduced in G3 are not merged. There is no historical-receipt restamping, upgrade, or downgrade. v2 does not change v1 dispatch/verifier/lifecycle/strict-P3 behavior, and it does not dictate Johnny-OS or Ontos internals — only the boundary contract. Section 10 enumerates the full non-goal list.

---

## 2. Thesis: the implicit-state ceiling

**One-liner: "v2 names the state; v1 already proved the evidence."**

v1 hit a ceiling that is structural, not incidental. The framework's lifecycle **state** is never held as a first-class object; it is **reconstructed on every run** from three loosely-coupled sources — the bash verifiers, the lifecycle-receipt inventory YAML, and prose in `framework.md` / tracker artifacts. Because state is reconstructed rather than held, four things that look like unrelated features and one "bug pile" are actually the **same missing layer** viewed four ways: the route planner (G1), running capability assessment (G1), FSM-readiness (G3), and the entire **implicit-state defect class** in the backlog (G2).

### 2.1 The thesis as a falsifiable claim

A reviewer can check this claim directly:

> **Claim.** If lifecycle state is made (a) **durable** (held as named objects, not re-derived), (b) **tree-bound** (review coverage and version state are bound to a specific git tree, not assumed to cover HEAD), and (c) **transition-ledgered** (receipts read as the ledger of transitions between explicit states), then FSM-readiness (G3), connector/model interoperability (G1), and the majority of the open backlog (G2) collapse into **one structural change** — naming the state — rather than three independent feature tracks plus a set of point-fixes.

This is falsifiable two ways, each with a concrete reviewer-runnable test.

**Falsifier A** (root-cause taxonomy is over-fitted): if any of the four root causes in Section 3 cannot be expressed as a missing or implicit state object — i.e. it requires a genuinely independent mechanism — the "one structural change" claim is too strong and should be narrowed. *Test:* Section 3 maps every issue to a root cause; a reviewer checks whether each mapped issue names a missing **state object**. (#91 is the deliberate boundary case: it is a missing *parser*, not a state object, and is therefore named a point-fix rather than subsumed — see Sections 3.2 and 7.2.)

**Falsifier B** (state-naming changes strict-P3's meaning): if naming the state forces a change to what strict-P3 *means* (not merely how it is *computed*), the "changes how state is held, never what strict-P3 means" promise is violated and the proposal must be rejected on invariant grounds. *Test (mechanical):* "meaning" changes **iff** the strict-P3 verifier's accept/reject set over the fixture corpus changes; "how it is computed" may change freely as long as that set is identical. The concrete check is SC-8 (receipt model byte-untouched) plus running the v1 strict-P3 verifier (`verify-lifecycle.sh --mode strict-p3`) against the v2-shadow path on the fixture corpus and **requiring identical verdicts** — the strict-P3-specific application of SC-5's shadow-equivalence discipline. If any verdict flips, Falsifier B has fired.

The crux is that v1's evidence layer is **sound but blind to its own state**: receipts faithfully prove that *what was checked* is consistent, but nothing durably records *what state the run was in* or *what tree the board covered* when those receipts were produced. v2 adds the state layer underneath and leaves the evidence layer untouched.

**D1: State vs Evidence layers.** v2 adds an explicit STATE layer beneath v1's untouched EVIDENCE layer; today's implicit state (the faded node) feeds the same gates by reconstruction, which is exactly the ceiling v2 removes.

```mermaid
flowchart TD
    subgraph TOP["Gates and strict-P3 certification"]
        G["Gates: B.1 B.2 D.2 D.5 D.6 strict-P3"]
    end
    subgraph MID["v1 EVIDENCE layer UNTOUCHED"]
        E["Hash-bound receipts plus verifier-derived trust"]
    end
    subgraph BOT["v2 explicit STATE layer NEW"]
        S1["Run state"]
        S2["Review-coverage state reviewed_commit"]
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

## 3. Root causes

The backlog is not a pile of unrelated bugs. Nine of the ten open issues resolve to **four root causes**, each tied to a v2 goal; the tenth (#92) is an honest tactical exception. Naming the root causes is what lets v2 claim **one structural change**, not scope creep — each root cause is a different face of "state is implicit." Pillar III (Section 7) consolidates the full disposition; this section establishes the taxonomy.

### 3.1 RC-1 — Implicit lifecycle state (maps to G3)

Lifecycle state is reconstructed from artifacts on every run and never held durably. This single cause explains four issues:

- **#86** — strict-P3's D.6 gate (`scripts/verify-d6-gate.sh`) certifies a board with no `reviewed_commit` binding receipts to the git tree, so late post-concurrence code can ship board-uncovered (a false-assurance, HIGH-severity face; also a coverage face under RC-3).
- **#88** — round-2+ review dispatch fails exit 64 unless the prompt re-cites `--artifact-path`, because the prior round's artifact binding is re-derived from prompt text rather than read from held run state.
- **#89** — D.6/E review dispatched through the wrapper self-collides with its own in-flight inventory entry, because there is no held registry distinguishing in-flight runs from completed inventory.
- **#93** — there is no repo-root `.framework-version` lock, so an in-progress framework submodule bump can leak into an unrelated slice commit.

Disposition: **#86** is FSM-prerequisite **and** v1-shippable; **#88** subsumed; **#89** subsumed/prerequisite; **#93** FSM-prerequisite.

### 3.2 RC-2 — A check decoupled from a structured description of what it runs over (maps to G1)

RC-2 is deliberately two-sided: a check is authored blind to a structured model of the thing it acts on. The two members are distinct and named as such — #87 is the **decoupled-from-substrate** member; #91 is the **decoupled-from-structure** member:

- **#87 (decoupled from substrate)** — the Google agy agentic substrate (the default Google substrate post consumer-cutoff) times out on suite-running review prompts; the lean-prompt mode it needs is not tied to the resolved route's capability cap. The missing model is the *substrate's* declared capability (its CCD/evidence-cap).
- **#91 (decoupled from structure)** — cardinality/keyword grep gates (`scripts/grep-code-only.sh` and peers) collide with descriptive comments because they grep whole files with no code-vs-comment model. The missing model is the *file's* program structure (an AST/comment-aware parse). Note this is a missing parser, not a missing state object — so #91 does not trigger Falsifier A (which is about state objects); it rides as a self-contained point-fix.

Disposition: **#87** subsumed (closes as derived behavior once the prompt shape is tied to the resolved CCD/cap); **#91** v2-owned point-fix (structural/AST or comment-aware introspection).

### 3.3 RC-3 — Provenance proves consistency, not authenticity or coverage (maps to G1 + G3)

v1 provenance proves that what was checked is internally **consistent**; it does not prove the receipts are **authentic** (cryptographically attributable) or that the board's **coverage** equals the shipped tree:

- **#66** — receipts are consistency-bound but unsigned; the signed-dispatch-provenance RFC (R-28/R-29, `docs/r28-r29-signed-provenance-design.md`) is design-only.
- **#86** — reappears here as the **coverage** face: certifying a board says nothing about whether that board covered HEAD.

Disposition: **#66** design-only / prerequisite-adjacent (ships no crypto now; Section P9 preserved verbatim); **#86** coverage face (see RC-1 for the shippable fix).

### 3.4 RC-4 — Capability conflated with trust-eligibility (maps to G1)

There is no separate home for "what a route can do," so capability gets tangled with trust-eligibility:

- **#90** — there is no first-class retro artifact class, so retros are forced into the verdict shape; learned capability has no home.
- **#94** — the slice-handoff template drops selection state across handoffs (sibling-object hardening scope and mid-build Phase-C pivots are not carried).

Disposition: both **#90** and **#94** are v2-owned point-fixes (a `retro_shaped` class; a sibling-object hardening register plus a Phase-C refinement section).

### 3.5 The honest tactical exception: #92

**#92** (dispatch wrapper hangs when an external-CLI exec path inherits the runner's stdin; fix is uniform `</dev/null` detachment on every branch that does not deliver the prompt on stdin) is **not** forced under any root cause. It is a genuine tactical point-fix, and naming it as such is deliberate: padding a root-cause taxonomy with a defect that does not fit would weaken the doc against the "scope creep" objection, not strengthen it. #92 is v2-owned, low priority, and structurally honest as an exception.

**D2: Root causes to issues (the "not scope creep" map).** Four root causes explain nine issues; #92 stands alone as the one honest tactical point-fix. Each root cause is annotated with the goal it serves.

```mermaid
flowchart LR
    RC1["RC-1 Implicit lifecycle state -> G3"]
    RC2["RC-2 Check decoupled from structured description substrate or structure -> G1"]
    RC3["RC-3 Provenance consistency not authenticity or coverage -> G1 plus G3"]
    RC4["RC-4 Capability conflated with trust-eligibility -> G1"]

    I86["#86 reviewed_commit coverage"]
    I88["#88 dispatch re-derived from prompt"]
    I89["#89 in-flight self-collision"]
    I93["#93 no framework-version lock"]
    I87["#87 agy timeout lean-prompt"]
    I91["#91 grep gates no code model"]
    I66["#66 unsigned receipts RFC"]
    I90["#90 no retro class"]
    I94["#94 handoff drops selection state"]

    TAC["Tactical point-fix #92 wrapper stdin hang"]

    RC1 --> I86
    RC1 --> I88
    RC1 --> I89
    RC1 --> I93
    RC2 --> I87
    RC2 --> I91
    RC3 --> I66
    RC3 --> I86
    RC4 --> I90
    RC4 --> I94
```

---

## 4. What v1 proved: invariants to preserve

v1 is not legacy to be migrated off of — it is the proven substrate v2 builds *on*. v1 demonstrated that a multi-LLM review pipeline can produce trust that is *derived*, not asserted: trust comes from hash-bound receipts a verifier can re-check, never from a model's say-so. v2 changes how lifecycle **state** is held; it changes nothing about what that evidence **means**. This section inventories the v1 assets that remain load-bearing and unmodified.

### 4.1 The lifecycle: Phase 0, pre-A entry points, and A/B/C/D/E

The framework's spine is the **A/B/C/D/E lifecycle** preceded by **Phase 0** (scope lock: paths, forbidden paths, cardinality, gates) and the **pre-A entry points** (proposal, triage, validation). These phases are the vocabulary every other invariant references — strict-P3 is defined over specific phases, receipts are emitted per phase, and the D.6 final-approval gate closes a deliverable. v2 does not add, remove, reorder, or redefine a single phase. When v2 later names the lifecycle as a workflow definition (Pillar II), it expresses *exactly these phases* — the FSM is a new way to *hold* the lifecycle, not a new lifecycle.

### 4.2 strict-P3: the certifying standard

**strict-P3** = verified receipt evidence of **at least three distinct non-author review families** across phases **B.1 / B.2 / D.2 / D.5**, with **no same-provider adversarial** review and **no undeclared self-review** (the P13 caveat fires when families overlap). Provider is the first hyphen-delimited segment of a family name, so `claude-opus` and `claude-sonnet` share a provider and cannot satisfy the adversarial-diversity rule against each other. This is the framework's single highest assurance bar, and `verify-lifecycle.sh --mode strict-p3` is its mechanical arbiter: it rejects self-attested D.6 completion by requiring one hash-bound execution receipt per expected `(phase, role, family)` tuple derived from the manifest.

**v2 never changes what strict-P3 means.** Every new v2 object — route profiles, the Connector Capability Descriptor, the capability cache — is explicitly *outside* the strict-P3 evidence path. This is the doc's central guarantee, restated structurally in Diagram D3 below (Section 5.7).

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

### 4.4 P14: model-selection exclusion

**P14** forbids any orchestrator from pinning a model for **another** family. External selection is `dispatch-family-review.sh --model auto` — delegating to the target CLI's default is the compliant path. Operator-owned pins (a human's local route choice) are kept distinguishable from AI-authored cross-family literal pins. v2's route profiles (Section 5.3) are validated *as* P14-governed state, not as an escape from it.

### 4.5 Hash-bound receipts: the currency of consensus

A receipt binds prompt, raw output, stderr, and artifact by **sha256** in the **lifecycle-receipt inventory** (`manifest/lifecycle-receipt-inventory.schema.yaml`). Receipts are the only evidence the verifiers count. Route profiles and capability scores are configuration and advice — they are **never** evidence, and v2 keeps that line absolute.

### 4.6 The verifier gates

The assurance is mechanical, not narrative. Two gates anchor it:

- **`scripts/verify-lifecycle.sh`** — the strict-P3 lifecycle receipt verifier; asserts D.6 closure is backed by a complete, hash-bound, multi-family review/verifier record, validating each receipt's hashes, frontmatter, and author-family exclusion.
- **`scripts/verify-d6-gate.sh`** — parses the D.6 final-approval gate artifact and asserts every Gate-table row is PASSED with an allowed evidence class (e.g. `test-pass`, `command-exit-0`), rejecting `static-inspection` and `not-run`.

These scripts are the contract. v2 adds new state objects *alongside* them and, where useful, new checks (e.g. the `reviewed_commit == HEAD` rule of #86), but it does not rewrite the v1 verifiers in v2.0.

---

## 5. Pillar I — Connector and model breadth (Goal 1)

Goal 1 is to support **multiple connectors and multiple open models** — selecting routes deliberately and running a continuous capability assessment. The hard part is not wiring a new CLI; it is doing so without ever letting "this route is capable" leak into "this route may certify." Pillar I introduces four durable objects and one derived behavior, all built to keep that wall intact.

The root cause this pillar addresses is **RC-2** (the dispatched prompt/check is decoupled from the resolved substrate's capability and evidence cap -> #87, #91) with strong ties to **RC-4** (capability conflated with trust-eligibility -> #90, #94). The structural answer is to give "what a route can do" its own home, separate from family and from `evidence_trust_tier`.

### 5.1 The route-planner responsibility boundary (idea 1.1)

The route planner is the single place that turns inputs into a recommended dispatch route, with a strict, one-directional boundary (matching `docs/v2/route-planner-proposal.md`):

```text
role need -> candidate family -> serving provider -> execution CLI
          -> model policy -> fallback policy -> trust / evidence cap
```

Read it as three clean jobs: **roles** choose the *kind* of work; **route profiles** choose *how* a family is executed; **receipts** prove *what actually happened*. The planner preserves every v1 invariant verbatim — `family` stays the strict-P3 cardinality axis, `serving_provider`/`execution_cli`/`wire_protocol` stay metadata, `evidence_trust_tier` stays verifier-derived or clamped, and capability scores are not evidence. The planner *recommends*; the verifiers *adjudicate*.

### 5.2 The Connector Capability Descriptor (CCD) (idea 1.2)

Onboarding a connector or open model today means tacit knowledge about what that substrate can do. The **Connector Capability Descriptor (CCD)** makes it a schema. A CCD declares what a connector **CAN DO**, independent of *who* it is (`family`) and *whether it may certify* (`evidence_trust_tier`):

- tool execution (can it run shell/git?)
- suite-running (can it execute a test suite within a dispatch?)
- prompt delivery shape (stdin vs argv)
- headless verdict production (can it emit a verdict shape without interaction?)
- **evidence ceiling** (the *highest* evidence class this connector can produce — e.g. `direct-run` vs `static-inspection`)

Onboarding an open model becomes a concrete task: **write or probe a CCD.** Crucially, the CCD is a *capability* statement. It never carries an `evidence_trust_tier`, and declaring "I can run suites" does not raise a route's trust tier — that tier is verifier-derived from family lineage, `execution_cli`, `serving_provider`, and `wire_protocol` (`scripts/_lib/route_trust.py`), never from anything the CCD declares.

### 5.3 Route profile as durable operator state (idea 1.3)

The chosen route should not be re-derived from prompt text on every run. v2 records it as durable operator state in **`.llm-dev/routes.yaml`**: a local profile of connector policy, model policy, and fallback policy, **validated as P14-governed state** (operator-owned pins are legitimate; AI-authored cross-family literal pins are not). The first-run UX collects this profile before the first deliverable is scaffolded — **with non-interactive equivalents** so CI and fixtures can supply a profile without a prompt. Route profiles **never store raw secrets**; they reference credentials, they do not embed them. (This is the same durability move that, at the lifecycle layer, kills the implicit-state defects — see Pillar II.)

### 5.4 The capability assessment harness (idea 1.4)

Open models and new connectors mean the operator genuinely needs to know "is this route good enough for this role?" — a question v1 had no first-class home for (#90). The **capability assessment harness** runs probes and emits **role-recommendation profiles**: a confidence level, an **evidence-cap CEILING** (the most this route is *allowed* to claim, never a floor), and an **expiry** (recommendations go stale). It probes eight dimensions:

1. verdict-shape conformance
2. instruction-following
3. long-context alignment
4. code reasoning
5. adversarial sensitivity
6. product judgment
7. verification fit
8. operational fit

**The schema-level wall.** The capability cache is **hard-walled from evidence by schema**: it has **NO `evidence_trust_tier` field** and **NO path into the lifecycle-receipt inventory**. The harness can recommend that a route is well-suited to an adversarial role; it can *cap* what that route may claim; it can **never promote** a route's trust tier. Eligibility for strict-P3 is the **verifier-derived `first-party-native` tier** keyed on route lineage (family + `execution_cli` + `serving_provider` + `wire_protocol`, per `scripts/_lib/route_trust.py`) — never a capability score. **Redaction proof is a separate, orthogonal gate**: it governs whether a secret-bearing route may be *configured into the planner at all* (the S2 redaction contract), not a term in the trust-tier derivation that decides strict-P3 eligibility. This is not a convention enforced by reviewers; it is enforced by the absence of a field.

### 5.5 Open-model reach: the *reason* this pillar exists

Capability assessment is not abstract machinery — it exists because the route surface is genuinely widening:

- **Open models** (Qwen, GLM, Kimi) are reachable via **OpenCode + Neuralwatt**, but they all resolve to `self-asserted-router` and are therefore **advisory / dogfood only — never strict-P3**.
- **agy (Antigravity)** is the **default Google substrate** post consumer-cutoff; `agy` + `gemini` occupy **one** Google slot (they are one google slot, not two).

The advisory-vs-certifying line is the whole point: **open models expand the ADVISORY board, never the CERTIFYING board, until attestation exists.** Capability assessment is how the operator gets real value from a Qwen or Kimi route — informed role recommendations — *without* that route ever counting toward the >=3 distinct non-author families of strict-P3. Connectors (OpenCode, Neuralwatt, claude-code-router, agy) are **not model families**; they are execution paths.

### 5.6 Evidence-cap-tied lean-prompt shaping — closing #87 (idea 1.5)

Once the resolved route carries a CCD and an evidence cap, prompt shaping becomes *derived behavior* rather than a special case. The **resolved route's CCD + evidence cap selects the prompt shape**: a substrate that cannot suite-run within its agentic timeout (the **agy** failure in **#87**) is dispatched a **lean-prompt** coupled to its actual evidence ceiling, instead of a suite-running prompt it will time out on. #87 closes not as a one-off patch but as a consequence of tying the dispatched prompt to the resolved substrate's declared capability — exactly the RC-2 fix, made structural.

### 5.7 Diagram D3 — Three separate objects, and the wall between them

The capability-as-evidence objection ("if you can score a route, you can certify it") is answered structurally: capability and trust live in *different objects*, and **no edge connects them**. `family` is the cardinality axis; the CCD / capability cache says what a route CAN DO (recommendation only); `evidence_trust_tier` is verifier-derived and says what a route may CERTIFY. The blocked relationship is the load-bearing part of this diagram.

```mermaid
flowchart TD
  subgraph Cardinality["Cardinality axis"]
    FAM["family<br/>SOLE lineage and cardinality axis<br/>counts toward the 3 distinct non-author families"]
  end

  subgraph Capability["What a route CAN DO  -  recommendation only"]
    CCD["Connector Capability Descriptor<br/>tool exec, suite-run, stdin vs argv,<br/>headless verdict, evidence ceiling"]
    CAP["Capability cache<br/>role recommendations, confidence,<br/>evidence-cap CEILING, expiry<br/>NO evidence_trust_tier field"]
  end

  subgraph Trust["What a route may CERTIFY  -  verifier-derived"]
    ETT["evidence_trust_tier<br/>first-party-native, attested-third-party,<br/>self-asserted-router, legacy-unattested"]
    P3["strict-P3 eligibility<br/>verifier-derived first-party-native tier<br/>from route lineage; never a score"]
  end

  FAM --> CCD
  CCD --> CAP
  ETT --> P3
  CAP -. "NO promotion edge<br/>capability can never raise trust tier" .-x ETT
```

*The dashed, blocked relationship from the capability cache to `evidence_trust_tier` is the structural wall: a high capability score recommends a role and caps a claim, but it cannot promote a `self-asserted-router` route to strict-P3. The wall is enforced by schema — the capability cache has no trust-tier field and no path into the receipt inventory.*

---

## 6. Pillar II — Prepare for FSM adoption (Goal 3)

Goal 3 is the most easily over-read goal in this proposal, so it is bounded first by what it is *not*. v2 does **not** embed an engine, does **not** commit a wire protocol, and does **not** rewrite the bash verifiers (`scripts/verify-d6-gate.sh`, `scripts/verify-lifecycle.sh`, `scripts/dispatch-family-review.sh`, et al.) onto a runtime in v2.0. v2's single Goal-3 deliverable is to make the framework's lifecycle **state expressible as a workflow definition** — explicit transitions, idempotency keys, gate-waits, and dispatch wait/result tracking — so that adoption *later* is a configuration step, not a rewrite. This is the same spine as Pillar I: v2 names the state; v1 already proved the evidence.

### 6.1 Layering doctrine (idea 3.1)

Four systems sit in a stack, and v2 owns exactly one column of it. Conflating them is the single most common source of scope creep in FSM discussion, so the boundaries are stated as a contract before anything else.

| Layer | System | Owns | What it does NOT own |
|---|---|---|---|
| Control plane | Johnny-OS | host/runtime, approval rows, notifications, scheduling | workflow semantics; review verdicts |
| Durable engine | FSM (`ohjonathan/fsm` seed) | state persistence, transitions, retries, idempotency | what a phase *means*; what strict-P3 *proves* |
| Workflow semantics | **llm-dev (v2's column)** | phases, roles, gates, templates, receipts | the engine internals; the control plane internals |
| Doc graph | Ontos | document refs, dependency graph, context bundles | lifecycle execution; gate evaluation |

The `ohjonathan/fsm` seed engine is a generic durable state engine. It is **not** the company-os "Tool Router" or "proposal-lifecycle" pattern — those are different systems and must not be cited as the seed engine.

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
  FSM -->|"hash-bound receipts as transition ledger"| LLM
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
- It does **not** rewrite the v1 bash verifiers or change v1 dispatch/verifier/lifecycle/**strict-P3 behavior**.
- It does **not** restamp, upgrade, or downgrade any historical receipt.

The test for "did v2 prepare correctly?" is simple and adversarially checkable: the v1 lifecycle must be expressible as a single workflow definition over a fixed, named state set **without** changing what any gate evaluates. If expressing it requires relaxing strict-P3, the preparation is wrong by construction.

### 6.3 The durable state objects v2 names (idea 3.3)

The "implicit-state defect class" is not abstract — it is four named objects that v1 reconstructs from artifacts every run and never holds. Naming them durably is what kills the issues, and each object maps to a concrete file/field rather than a vibe.

| State object | Durable home | Replaces (today) | Kills |
|---|---|---|---|
| **Run state** | per-run record (created -> ... -> terminal) | dispatch re-derived from prompt text; in-flight self-collision | #88, #89 |
| **Review-coverage state** | `reviewed_commit` per round | board certified against a tree it may not cover | #86 |
| **Framework-version state** | repo-root `.framework-version` lock | submodule pointer drift leaking into a slice commit | #93 |
| **Route/capability state** | `.llm-dev/routes.yaml` + capability cache (Pillar I) | selection state lost on handoff; no home for "what a route can do" | #87 (via CCD/cap), #94 (selection-drop aspect) |

The Route/capability state row's "Kills" column is restricted to the issues that genuinely live in `routes.yaml` / the capability cache: #87 (its lean-prompt shape is derived from the resolved route's CCD/cap) and the **selection-drop aspect** of #94's handoff. Two related issues do **not** live in route/capability state and are handled as separate point-fix homes, not as durable route state: **#90** (the `retro_shaped` artifact class — a new artifact shape, not a route/capability field) and **#91** (comment-aware/AST introspection on `scripts/grep-code-only.sh` — a parser, not stored state). #94 also has a non-selection aspect (the sibling-object hardening register + Phase-C refinement section) that is a handoff-template extension rather than `routes.yaml` state. Keeping these out of the table is what preserves the "each object maps to a concrete file/field rather than a vibe" promise above.

`reviewed_commit` deserves emphasis because it is both **FSM-prerequisite and v1-shippable**: it is the review-coverage state object, and `scripts/verify-d6-gate.sh` can fail when the last round's `reviewed_commit != HEAD` over the code-only pathspec (docs and `review-board/` excluded) *today*, before any engine exists. The other three objects are FSM-prerequisites: they make run identity, version pinning, and route selection durable so the lifecycle can be replayed deterministically.

### 6.4 The VSM: the lifecycle as one workflow definition over a proposed 10-state vocabulary (idea 3.4)

The **Vibing State Machine (VSM)** is the A/B/C/D/E lifecycle (plus Phase 0 and the optional pre-A entry points) expressed as **one** workflow definition over a generic ten-state vocabulary:

`created, ready, running, waiting_on_gate, waiting_on_dispatch, retry_scheduled, paused, completed, failed, cancelled`

This ten-state set is **v2's proposed canonical state vocabulary for the workflow definition** — authored here, not a property read off the `ohjonathan/fsm` seed engine. The seed's actual state set is not specified in any artifact this proposal can cite (the Meta-Orchestrator role spec §5 explicitly states the deliverable specifies no llm-dev/FSM RPC, API, schema, or wire format), so v2 does not assert the engine already has exactly these states. The claim is the inverse: this is the vocabulary the FSM engine would later **consume**, and a reviewer should evaluate it as a proposed mapping, not as a verified fact about the seed.

Three mappings are load-bearing and are the crux of "v2 changes how state is held, never what strict-P3 means":

- **Phases are not states.** A/B/C/D/E are *spans of work*; while a phase runs, the VSM is in `running`. The phase identity is a property of the run-state object, not a distinct engine state.
- **strict-P3 is a GATE CONDITION, not a phase and not a state.** It is the predicate evaluated at `waiting_on_gate` for merge approval: verified receipt evidence of >=3 distinct non-author review families across B.1/B.2/D.2/D.5, no same-provider adversarial, no undeclared self-review. The engine does not "know" strict-P3; it asks the llm-dev semantics layer "is the gate satisfied?" and the answer is computed by the existing verifiers (`verify-lifecycle.sh --mode strict-p3`, `verify-d6-gate.sh --strict-p3`). This is why FSM adoption cannot accidentally weaken strict-P3: the engine never owns the predicate.
- **Receipts are the TRANSITION LEDGER.** Each hash-bound receipt in the lifecycle-receipt inventory (`manifest/lifecycle-receipt-inventory.schema.yaml`) records that a transition actually happened, bound to prompt/raw/stderr/artifact sha256. The receipts are not configuration and not advisory — they are the audit trail that the VSM took the edges it claims to have taken.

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
  RETRY -.-> DISP_D
  GATE_SPEC -.-> PAUSED
  RUN_A -.-> FAIL
  READY -.-> CANC
```

The diagram shows strict-P3 as the **labeled condition on the edge out of `waiting_on_gate merge_approval`**, never as a node — that placement is the whole point.

### 6.5 The two-FSM model and its one-directional interface (idea 3.5)

There are two state machines, not one, and keeping them separate is a safety property rather than an implementation convenience.

- **Route-resolution FSM** (Pillar I; precedes Phase 0): `unconfigured -> probed -> selected -> dispatched -> failed -> operator-decision -> redispatched`. It answers "which substrate runs this work?" — connectors, families, CCDs, capability assessment, P14-validated route profiles. It is **setup**, and its states are documented in `docs/v2/route-planner-proposal.md`.
- **Vibing lifecycle FSM** (the VSM of Section 6.4): owns the A/B/C/D/E phases and the gate conditions, including strict-P3.

The interface between them is **exactly one arrow, one-directional**: the lifecycle FSM **consumes** the route-resolution FSM's *selected-route evidence* and **never owns setup**. The lifecycle never reaches back to reconfigure a connector or re-probe a model; it takes a resolved, P14-clean route as an input fact. This one-directionality is what prevents an active orchestrator from silently redirecting another family's substrate mid-lifecycle (P14), and it keeps capability/route state firewalled from the receipt inventory (capability scores are configuration/advisory, never evidence).

The argument for two explicit FSMs: today these two machines **already exist**, but they are *implicit and interacting* — route resolution is smeared across dispatch wrappers and prompt text, and the lifecycle is reconstructed from artifacts. Two implicit machines that interact through side effects are exactly the condition that produced #87, #88, #89, #94. **Two EXPLICIT FSMs with one declared interface are strictly safer than two IMPLICIT ones interacting through artifacts** — the interface becomes inspectable, the directions become enforceable, and the failure modes become named transitions instead of emergent bugs.

**D6 — Two FSMs, one interface** (route-resolution on the left, Vibing lifecycle on the right, connected by exactly one labeled arrow):

```mermaid
flowchart LR
  subgraph RR["Route-resolution FSM setup"]
    UNCONF["unconfigured"]
    PROBED["probed"]
    SELECTED["selected"]
    DISPATCHED["dispatched"]
    RR_FAIL["failed"]
    OPDEC["operator-decision"]
    REDISP["redispatched"]
    UNCONF --> PROBED --> SELECTED --> DISPATCHED
    DISPATCHED --> RR_FAIL --> OPDEC --> REDISP --> DISPATCHED
  end

  subgraph VL["Vibing lifecycle FSM phases"]
    P0["Phase 0 scope"]
    PA["A spec"]
    PB["B spec review"]
    PC["C implement"]
    PD["D code review"]
    PE["E retro"]
    P0 --> PA --> PB --> PC --> PD --> PE
  end

  SELECTED -->|"selected-route evidence"| P0
```

### 6.6 Shadow/dual-run migration posture and its acceptance gate (idea 3.6)

v2 ships the state schemas and a **state-emitter** that produces engine-ready state, but it does **not** flip authority. Artifact reconstruction (the v1 way: rebuild lifecycle state from artifacts on disk) stays **authoritative**; the state-emitter runs in **shadow** alongside it, emitting the same state in workflow-definition form without anyone trusting it yet. There is no `import fsm` and no committed wire protocol in this phase.

Authority flips only through one explicit **acceptance gate**: a strict-P3 board confirms that **shadow == reconstructed on a fixture corpus**. Only after that confirmation does the state-emitter become authoritative, with artifact reconstruction **demoted to a fallback verifier** (a cross-check, not the source of truth). This makes the migration itself subject to the framework's own evidence discipline — the thing that decides whether the new state layer is trustworthy is a strict-P3 board, not a benchmark or a vibe.

**D7 — Shadow/dual-run migration** (reconstruction authoritative while emitter shadows; acceptance gate; authority flip with reconstruction demoted):

```mermaid
flowchart LR
  RECON["artifact reconstruction AUTHORITATIVE"]
  EMIT["state-emitter SHADOW engine-ready state"]
  GATE{"acceptance gate shadow equals reconstructed on fixture corpus strict-P3 confirmed"}
  EMIT2["state-emitter AUTHORITATIVE"]
  RECON2["artifact reconstruction fallback verifier"]

  RECON --> GATE
  EMIT -.->|"compared against"| GATE
  GATE -->|"flip authority"| EMIT2
  GATE -->|"demoted"| RECON2
  EMIT2 -->|"cross-checked by"| RECON2
```

This completes the maturity ladder for Pillar II: from **implicit interacting state** (today) to **explicit shadow state** (v2 ships) to **authoritative engine-ready state** (post-acceptance-gate), with strict-P3 unchanged at every rung — exactly the provenance-ladder discipline (consistency -> coverage -> authenticity, Section 9) applied to lifecycle state instead of to receipts.

---

## 7. Pillar III — Resolve the open backlog (Goal 2)

Goal 2 is to address all ten open GitHub issues. The temptation is to treat them as ten unrelated patches: a timeout here, an `exit 64` there, a missing lock file, a grep that trips over a comment. v2 rejects that framing. Nine of the ten issues are downstream symptoms of the **four root causes** named in Section 3, and the tenth (#92) is an honest tactical point-fix we decline to launder into a root cause. The argument of this section is structural: once v2 makes lifecycle state explicit, durable, and tree-bound (Pillars I and II), most of the backlog closes as *derived behavior* rather than as bespoke fixes.

We group the ten issues into the four defect classes below. Each class gets a short preamble explaining why its issues are the **same defect in different clothes**, and then a single consolidated table maps every issue to its defect, its v2 mechanism, and its disposition tag (`subsumed`, `v2-owned point-fix`, or `FSM-prerequisite`).

### 7.1 Class 1 — Implicit lifecycle state (RC-1)

These issues all share one shape: the framework reconstructs "where am I in the lifecycle and what have I already done" from artifacts on every run, because that state is never **held** anywhere durable. #88 re-derives review dispatch parameters from prompt text and fails `exit 64` when the prompt forgets to re-cite `--artifact-path`; #89 lets a closure-phase dispatch self-collide with its own in-flight entry in the lifecycle-receipt inventory; #86 certifies a strict-P3 board with no `reviewed_commit` binding receipts to the git tree; #93 has no repo-root `.framework-version` lock, so a framework submodule bump can leak into an unrelated slice. The same absence — no durable run-state object, no review-coverage-state object, no framework-version-state object — produces four different failures. Name the state objects (Pillar II, Section 6.3) and all four have a home.

### 7.2 Class 2 — Dispatched prompt/check decoupled from the resolved substrate (RC-2)

Here the defect is that a prompt or a gate check is authored *blind* to a structured description of the thing it runs over. RC-2 is two-sided by design (Section 3.2). #87 is the **decoupled-from-substrate** member: it fires a suite-running review prompt at the Google `agy` agentic substrate, which times out because the prompt shape is not coupled to the resolved route's evidence cap — the missing model is the substrate's declared capability. #91 is the **decoupled-from-structure** member: it runs whole-file keyword/cardinality greps that collide with descriptive comments, because the gate has no model of code-versus-comment — the missing model is the file's program structure. The Connector Capability Descriptor and evidence-cap-tied prompt shaping (Pillar I, Section 5) close #87 as derived behavior. #91 is different in kind: it is a missing *parser*, not a missing state object, so it is not subsumed by the durable-state mechanism — it needs a small, self-contained structural-introspection fix on top of `scripts/grep-code-only.sh`, and is dispositioned as a v2-owned point-fix accordingly.

### 7.3 Class 3 — Provenance proves consistency, not authenticity or coverage (RC-3)

Today a receipt proves only that prompt, raw output, stderr, and artifact hash together — it proves **consistency**. It does not prove the board **covered HEAD** (coverage), nor that the receipt was **produced by the claimed dispatcher** (authenticity). #86 is the coverage face: a strict-P3 D.6 board can certify a tree it never reviewed when late post-concurrence code ships board-uncovered. #66 is the authenticity face: receipts are unsigned, so a receipt's binding is only as trustworthy as the local tree that holds it. These are two rungs of one provenance ladder (Section 9), not two separate features.

### 7.4 Class 4 — Selection/communication state has nowhere to live (RC-4)

Capability ("what a route can do") and inter-slice communication state are conflated with, or dropped by, structures built for other purposes. #90 has no first-class retro artifact class, so retros are forced into the `## Verdict` shape they don't fit. #94's slice-handoff template silently drops two kinds of state: sibling-object hardening scope (other verbs that write the same governed object) and mid-build Phase-C architectural pivots. Both are state with no declared home — exactly the gap the capability cache and route profile fill for *selection* state (Pillar I), applied here to *artifact-shape* and *handoff* state.

### 7.5 Consolidated backlog disposition

| Issue | Defect | v2 mechanism | Disposition |
|-------|--------|--------------|-------------|
| #86 | strict-P3 D.6 certifies a board that may not cover HEAD; no `reviewed_commit` binds receipts to the git tree (coverage face of RC-3, and RC-1) | Review-coverage state: record `reviewed_commit` per round; D.6 fails if last-round `reviewed_commit` != HEAD over the code-only pathspec (`scripts/grep-code-only.sh` exclusions; docs/review-board excluded), with an explicit SHA-naming acknowledgment override | FSM-prerequisite (also v1-shippable) |
| #88 | round-2+ review dispatch fails `exit 64` unless the prompt re-cites `--artifact-path` (RC-1) | Run state holds the prior round's receipt; auto-bind artifact path from it; fire the guard only on genuine drift | subsumed |
| #89 | D.6/E dispatch through the wrapper self-collides with its own in-flight inventory entry (RC-1) | Run state separates in-flight registry from completed inventory; closure phases live outside the receipt-completeness check | subsumed (prerequisite-adjacent) |
| #93 | no repo-root `.framework-version` lock; an in-progress submodule bump leaks into an unrelated slice (RC-1) | Framework-version state: `.framework-version` lock file + per-slice verify that HEAD's submodule pointer matches the lock, with a dedicated bump escape hatch | FSM-prerequisite |
| #87 | Google `agy` substrate times out on suite-running review prompts; lean-prompt not tied to the evidence cap (RC-2) | CCD + evidence-cap-tied prompt shaping: the resolved route's CCD and cap select the prompt shape; lean-prompt becomes derived behavior | subsumed |
| #91 | cardinality/keyword grep gates collide with descriptive comments (RC-2) | Comment-aware / structural (AST) introspection layered on `scripts/grep-code-only.sh` instead of whole-file grep | v2-owned point-fix |
| #66 | receipts are consistency-bound but unsigned; no authenticity (RC-3) | Signed dispatch provenance design (R-28/R-29): HMAC-SHA256 local tier, ed25519 CI tier, permissive->enforce migration, legacy grandfathering; ships NO crypto now; Section P9 preserved verbatim | design-only (prerequisite-adjacent) |
| #90 | no first-class retro artifact class; retros forced into the verdict shape (RC-4) | Add a `retro_shaped` artifact class (frontmatter + a retro section; no `## Verdict` requirement) | v2-owned point-fix |
| #94 | slice-handoff template drops sibling-object hardening scope and mid-build Phase-C pivots (RC-4) | Extend the handoff template with a sibling-object hardening register + a Phase-C refinement section | v2-owned point-fix |
| #92 | dispatch wrapper hangs when an external-CLI exec path inherits the runner's stdin (no root cause — honest tactical exception) | Uniform `</dev/null` detachment on every branch that does not deliver the prompt on stdin | v2-owned tactical point-fix (honest exception) |

### 7.6 Closing argument

v2 introduces a small number of primitives: durable **run state**, **review-coverage state** (`reviewed_commit`), **framework-version state** (`.framework-version`), the **Connector Capability Descriptor**, and a couple of explicitly-named artifact classes. Most of the ten issues are not independent bugs — they are what the *absence* of those primitives looks like from several angles. The durable-state primitive directly resolves the **subsumed/FSM-prerequisite set: #86, #88, #89, #93, #66** (lifecycle / coverage / authenticity state) plus the selection-state lineage of Pillar I. The remaining four are **v2-owned point-fixes that ride alongside the mechanism, not through it**: #91 (a missing parser, RC-2's decoupled-from-structure member), #90 and #94 (homeless artifact-shape/handoff state, RC-4), and #92 (the genuine one-off wrapper stdin hang). Naming those four as separate — rather than forcing them through the primitive — is precisely what keeps the one-mechanism claim disciplined rather than over-fitted. Fix the primitives and the implicit-state class of the backlog drains; the four point-fixes are handled honestly as themselves.

---

## 8. Integration: how the three pillars reinforce each other

The three pillars are not three independent workstreams that happen to ship together. They are three views of **one mechanism**: a durable, tree-bound state ledger. Pillar I makes *selection* state durable, Pillar II makes *lifecycle* state expressible as a workflow definition, and Pillar III makes *coverage and authenticity* properties of the receipts that record every transition. The cleanest way to see the reinforcement is to walk a single deliverable end-to-end.

### 8.1 One concrete end-to-end trace

Consider a deliverable that arrives with **no route profile** — a fresh repo, or a fixture corpus with `.llm-dev/routes.yaml` absent.

1. **Pillar I — route-resolution FSM resolves a route.** Because no profile exists, the route-resolution FSM (Section 6.5) starts at `unconfigured`. It probes available connectors against their Connector Capability Descriptors, moves to `probed`, applies the role-need -> family -> serving provider -> execution CLI -> model policy -> fallback -> trust-cap boundary to reach `selected`, and emits a durable route profile to `.llm-dev/routes.yaml` (P14-validated as state, never an AI-authored cross-family pin, no raw secrets). The resolved route carries a derived `evidence_trust_tier` and an evidence-cap **ceiling** — both advisory, never a promotion. This FSM runs *before* Phase 0 and feeds dispatch through a one-directional interface: the lifecycle consumes selected-route evidence; it never owns setup.

2. **Pillar II — lifecycle FSM advances B/D as a workflow definition.** With a route resolved, the Vibing State Machine (Section 6.4) drives the A/B/C/D/E lifecycle as one workflow definition over v2's proposed ten-state vocabulary. Entering the Phase B review board, the run moves `ready -> running`; while it awaits a non-author family's dispatched verdict it sits in `waiting_on_dispatch`; while it awaits a strict-P3 quorum it sits in `waiting_on_gate`, where **strict-P3 is a gate condition, not a phase**. The same machine carries D.2/D.5/D.6. Crucially, the run-state object that this FSM holds is exactly what closes #88 (artifact path auto-bound from the prior round's receipt — no `exit 64`) and #89 (in-flight registry distinct from completed inventory — no self-collision). The bugs disappear because the state the wrapper used to re-derive from prompt text is now *held*.

3. **Pillar III — every transition writes a tree-bound (optionally signed) receipt.** Each FSM transition appends one receipt to the lifecycle-receipt inventory. Receipts remain the currency of consensus: hash-bound over prompt/raw/stderr/artifact sha256. v2 adds two properties to the *records of transitions*, not to their meaning:
   - **Tree-binding (#86).** Each review round records `reviewed_commit`. The D.6 gate (`scripts/verify-d6-gate.sh`) fails if the last round's `reviewed_commit` != HEAD over the code-only pathspec — so a board can no longer certify a tree it did not cover.
   - **Version-binding (#93).** The transition that opens the slice checks HEAD's submodule pointer against the `.framework-version` lock, so a framework bump cannot ride along invisibly.
   - **Optional authenticity (#66).** When the signing path is authorized, the same receipt carries an HMAC-SHA256 (local) or ed25519 (CI) signature — design-only today, Section P9 preserved verbatim.

The diagram below shows the single ledger touching all three goals: selection state in, lifecycle transitions across, coverage/authenticity properties stamped on the way out.

**D8 (integration view): One deliverable, three pillars, one tree-bound state ledger.**

```mermaid
flowchart LR
  D["Deliverable, no route profile"] --> RR["Route-resolution FSM (Pillar I)"]
  RR -->|"selected route + cap ceiling"| RP[".llm-dev/routes.yaml"]
  RP --> VSM["Vibing lifecycle FSM (Pillar II)"]
  VSM -->|"B.1 / B.2 / D.2 / D.5 / D.6 transitions"| LED["Lifecycle-receipt inventory (Pillar III)"]
  LED -->|"reviewed_commit == HEAD"| C86["Closes 86 coverage"]
  LED -->|"run state holds prior receipt"| C88["Closes 88 / 89"]
  LED -->|".framework-version lock"| C93["Closes 93"]
  LED -->|"optional HMAC / ed25519"| C66["66 authenticity, design-only"]
```

The reinforcement is scoped precisely, not overclaimed. The durable-state primitive serves the **subsumed and FSM-prerequisite issues — #86, #88, #89, #93, #66 — plus G1 route resolution through one ledger**: the route profile is just the first row of the same durable-state model whose later rows are run state and review-coverage state, and the receipts that record lifecycle transitions are the same receipts that carry coverage and authenticity. The four **v2-owned point-fixes (#90, #91, #92, #94)** are deliberately **NOT** folded into the mechanism — they ride alongside it as named exceptions. That is the point: naming them as separate features is the same honesty discipline applied to #92 in Section 3.5, and it is what keeps the one-mechanism claim disciplined rather than over-fitted. Make state a first-class object once, and Goals 1, 2, and 3 are reinforced by the same primitive for the issues that genuinely live in state — without laundering the point-fixes through it.

---

## 9. Provenance maturity

v2 changes how state is **held**, never what strict-P3 **means**. Provenance is the clearest place to keep that promise precise, because two of the open issues (#86, #66) are easy to conflate and must not be. We model provenance as a three-rung **maturity ladder**, where each rung is a strictly stronger property of a receipt and v2 advances the ladder by *at most one rung* without ever rewriting the rungs below it.

| Rung | Property | Status in v2 | Issue |
|------|----------|--------------|-------|
| 1. Consistency | A receipt's prompt, raw output, stderr, and artifact hashes agree with each other (hash-bound in the lifecycle-receipt inventory). | Already true today (v1). | — (baseline) |
| 2. Coverage | The certified board actually reviewed the tree being shipped: per-round `reviewed_commit` == HEAD over the code-only pathspec at D.6. | Shipped in v2 (v1-compatible; alters no strict-P3 meaning). | #86 |
| 3. Authenticity | A receipt was demonstrably produced by the claimed dispatcher: HMAC-SHA256 local tier / ed25519 CI tier, `permissive`->`enforce` migration, legacy receipts grandfathered as `legacy-unattested`. | **Design-only.** Ships no crypto in v2.0; Section P9 preserved verbatim. | #66 |

The single most important distinction this section makes: **tree-binding (#86) is a COVERAGE improvement, not an AUTHENTICITY claim.** Recording `reviewed_commit` and failing D.6 when it diverges from HEAD proves the board *saw the code it certified*. It says nothing about *who* produced the receipt — an attacker or a buggy local tree could still fabricate a coverage-correct receipt. That gap is rung 3, and rung 3 is #66, which v2 explicitly defers: the R-28/R-29 signed-provenance design (`docs/r28-r29-signed-provenance-design.md`) lands as design residuals only, the local default adds no dependency, and local receipts stay "consistency-bound but unsigned" exactly as Section P9 states.

Three rules govern climbing the ladder:

- **One rung at a time.** v2 takes rung 1 -> rung 2 (#86) for real, and prepares — but does not occupy — rung 3 (#66). No receipt is restamped, upgraded, or downgraded retroactively.
- **Lower rungs are never relaxed.** Adding coverage does not weaken consistency; adding authenticity later will not weaken either. Capability scores and route profiles remain configuration/advisory and never become evidence at any rung.
- **Legacy is grandfathered, not rewritten.** When authenticity eventually ships, pre-existing receipts are classified `legacy-unattested` as a **per-receipt signing-status** property rather than being re-signed or invalidated, and the verifier lands `permissive` (a no-op for everyone) before any `enforce` cutover.

> **Axis note — two uses of `legacy-unattested` that must not be conflated.** The #66 authenticity classification reuses the *label* `legacy-unattested` only by analogy. It is a **per-receipt signing-status** property on the authenticity axis (does this receipt carry a valid signature?), **not** the **route-level `evidence_trust_tier`** derived by `scripts/_lib/route_trust.py` (does this route's lineage make it eligible to certify?). The two are different axes — receipt signing status vs. route eligibility — and the authenticity label **never** feeds the strict-P3 cardinality/eligibility derivation. The route-trust enum and the receipt-signing classification share a string, nothing more.

**D9: The 3-rung provenance maturity ladder**, annotated with which issue occupies each rung.

```mermaid
flowchart TD
  R1["Rung 1 Consistency: hash-bound receipt (v1 today)"]
  R2["Rung 2 Coverage: reviewed_commit == HEAD at D.6 (issue 86, ships in v2)"]
  R3["Rung 3 Authenticity: signed receipt HMAC local / ed25519 CI (issue 66, design-only)"]
  R1 -->|"v2 advances here"| R2
  R2 -.->|"deferred, P9 preserved"| R3
  note["Tree-binding 86 is COVERAGE, not AUTHENTICITY"]
  R2 --- note
```

The maturity ladder is the governance contract for provenance: it lets reviewers check, at a glance, that v2 strengthens *what receipts attest to* (coverage) without touching *what strict-P3 requires* (>=3 distinct non-author review families, verified receipt evidence), and without prematurely claiming the authenticity it has only designed for.

---

## 10. Non-goals

v2 is deliberately bounded. The following are stated explicitly so reviewers can hold the proposal to them, and so no slice can quietly grow past the boundary.

- **No engine embedded.** v2 ships no `import fsm`, no runtime, no scheduler, no execution loop. The deliverable is the schema/semantics column only; the durable ENGINE remains `ohjonathan/fsm` and the host/control-plane remains Johnny-OS.
- **No wire protocol committed.** v2 defines no over-the-wire dispatch/result transport for the FSM. The two-FSM interface is described as a one-directional contract, not a serialized protocol.
- **No crypto, schema, or signing verifier shipped for #66.** R-28/R-29 signed dispatch provenance ships as DESIGN-ONLY. No ed25519 CI-tier or hmac-sha256 local-tier verifier lands in v2.0. **Section P9 text stays verbatim**; local receipts remain "consistency-bound but unsigned" until a maintainer authorizes the CI-tier signing path.
- **Connectors are NOT model families.** OpenCode, Neuralwatt, claude-code-router, and agy are connectors/substrate, not lineage families. Family stays the SOLE cardinality axis; a connector never adds, removes, or substitutes a family slot (`agy` + `gemini` remain ONE Google slot).
- **Capability/benchmark scores are NEVER strict-P3 evidence.** A capability score, confidence value, or probe result is configuration/advisory. It can recommend a route and set an evidence-cap CEILING; it can never satisfy a review-board requirement.
- **Route profiles are NEVER a substitute for dispatch receipts.** `.llm-dev/routes.yaml` and the capability cache are durable operator/advisory state. Consensus is still proven only by hash-bound receipts in the lifecycle-receipt inventory.
- **No AI-authored cross-family model pins bypass P14.** External selection is `--model auto`; operator-owned pins stay distinguishable from AI-authored cross-family literal pins. The route planner does not become a P14 loophole.
- **No raw secrets in route profiles or capability caches.** Route/capability state stores references and policy, never raw keys or tokens.
- **The two FSMs are NOT merged.** The route-resolution FSM and the Vibing lifecycle FSM stay distinct, with a one-directional interface (lifecycle CONSUMES selected-route evidence; it never owns setup).
- **No historical-receipt restamping, upgrade, or downgrade.** No existing receipt is re-hashed, re-tiered, re-certified, or back-stamped with a `reviewed_commit`. The provenance ladder advances forward-only.
- **v2 does not change v1 dispatch/verifier/lifecycle/strict-P3 behavior.** The bash verifiers, the dispatch wrapper semantics, the A/B/C/D/E lifecycle, and what strict-P3 MEANS are unchanged. v2 changes how state is HELD, not what evidence proves.
- **v2 does not dictate Johnny-OS or Ontos internals.** v2 specifies only the boundary contract (what state objects llm-dev emits and what the host may consume), not approval-row layout, runtime, notifications, or doc-graph structure.

---

## 11. Preserved invariants

Each invariant below is numbered and written to be individually testable: a reviewer should be able to point at any body section and check it against the corresponding item, and a verifier author should be able to write a fixture for each. v2 preserves all of them VERBATIM; none is relaxed.

1. **Strict-P3 is unchanged.** Strict-P3 still requires verified receipt evidence of **>=3 distinct non-author review families** across phases B.1 / B.2 / D.2 / D.5, with NO same-provider adversarial and NO undeclared self-review (P13 caveat if overlap). v2 adds no new path to strict-P3 and removes none of its requirements.
2. **Family is the sole cardinality axis.** Lineage/cardinality is counted by `family` only. `serving_provider` (data/compliance metadata), `execution_cli` (executable provenance), and `wire_protocol` (transport metadata) NEVER contribute to board cardinality. Connectors and substrates do not mint family slots.
3. **`evidence_trust_tier` stays verifier-derived.** The tier is derived by the verifier (e.g. `scripts/_lib/route_trust.py`), NEVER author-asserted or author-trusted, with values `first-party-native | attested-third-party | self-asserted-router | legacy-unattested`. Today only `first-party-native` is strict-P3-eligible (`route_trust.py` `STRICT_P3_ELIGIBLE_TRUST_TIERS`); `attested-third-party` becomes eligible only once a named attestation mechanism exists (it is contingently, not categorically, ineligible — see O4), and `self-asserted-router` / `legacy-unattested` are never eligible through this field. A stored tier that overstates the verifier-derived tier is rejected.
4. **P14 is intact.** No orchestrator may pin a model for ANOTHER family; external selection is `--model auto` resolved mechanically at dispatch. Operator-owned pins remain distinguishable from AI-authored cross-family literal pins. The route planner is validated AS state under P14, not exempted from it.
5. **Receipts are the currency of consensus.** Consensus is proven only by hash-bound (prompt / raw / stderr / artifact sha256) receipts in the lifecycle-receipt inventory. Route profiles and capability scores are configuration/advisory and are NEVER evidence.
6. **Capability cannot promote trust.** Capability assessment can NEVER promote a self-asserted-router route to strict-P3. Eligibility is the verifier-derived `first-party-native` tier keyed on route lineage (family + `execution_cli` + `serving_provider` + `wire_protocol`, per `scripts/_lib/route_trust.py`) — never a capability score. Redaction proof is a separate, orthogonal gate governing whether a secret-bearing route may be configured at all (the S2 redaction contract), not a term in the eligibility derivation. By schema, the capability cache has NO `evidence_trust_tier` field and NO path into the receipt inventory (hard-walled).
7. **One-role-per-session, orchestrator/worker separation, evidence discipline.** P10 (one role per session), P1 (orchestrator/worker separation), and P2 (evidence discipline) hold unchanged. State objects do not let a session carry two roles, and an orchestrator still does not perform worker review.
8. **Section P9 unsigned-local boundary is preserved.** Local receipts stay "consistency-bound but unsigned" until a maintainer authorizes the CI-tier signing path. The P9 text is not edited by v2; #66 ships design-only and does not cross this boundary.
9. **Deterministic non-interactive installs are preserved.** Every first-run/route-setup UX has a non-interactive equivalent for CI and fixtures. Setup remains deterministic and reproducible; no interactive-only step becomes load-bearing for verification.

---

## 12. Anticipated objections

This section pre-empts the adversarial review by stating the strongest objection against each load-bearing claim and answering it on principle.

### O1 — Scope creep: why not just point-fix the 10 issues?

Because four of the ten share one root cause — implicit lifecycle state reconstructed from artifacts each run — and point-fixing them independently produces four incompatible bespoke mechanisms for the same missing object. v2 names ONE state layer beneath the existing evidence layer, and #86/#88/#89/#93 fall out of it as views. The honest exception is #92 (wrapper stdin hang), which v2 ships as a tactical point-fix and explicitly does NOT force under a root cause — that honesty is the boundary that proves this is not creep.

### O2 — Capability scores will be abused as strict-P3 evidence

The capability cache is hard-walled from evidence by schema, not by convention: it has no `evidence_trust_tier` field and no write path into the lifecycle-receipt inventory. A score can only lower an evidence-cap CEILING and recommend a route; it can never raise eligibility. Success criterion SC-2 ships a negative fixture proving a maximal score on a self-asserted-router route still resolves non-strict.

### O3 — FSM adoption breaks the receipt model

v2 does not adopt an FSM; it makes lifecycle state EXPRESSIBLE as a workflow definition. Receipts become the TRANSITION LEDGER of that definition — the same hash-bound bytes, reinterpreted, never restamped. The receipt model stays byte-untouched (SC-8), and strict-P3 is modeled as a GATE CONDITION, not a phase, so nothing about what evidence proves changes.

### O4 — Open models can't be trusted for review

Correct, and v2 encodes that: open models (Qwen, GLM, Kimi via OpenCode+Neuralwatt) resolve to `self-asserted-router` and expand the ADVISORY/dogfood board only, never the CERTIFYING board. They cannot be promoted to strict-P3 by any capability score. They join the certifying board only if a **named attestation mechanism is designed, reviewed, and accepted by the board AND the verifier derives an eligible tier** — reaching `attested-third-party` is necessary but **not** sufficient. Merely labeling a route `attested-third-party` does not make it strict-P3-eligible: today that tier is explicitly non-eligible in `scripts/_lib/route_trust.py` (`ATTESTED_THIRD_PARTY_S1_PROBLEM`: it "has no S1 attestation mechanism and is not strict-P3 eligible"). This is a future, evidence-gated step, not a v2 claim.

### O5 — reviewed_commit binding breaks every historical receipt

It does not, because binding is forward-only and the D.6 check is scoped to a code-only pathspec (docs/review-board excluded) with an explicit SHA-naming acknowledgment override. No historical receipt is re-hashed or back-stamped (a stated non-goal). New rounds record `reviewed_commit`; old rounds remain valid as-is and simply predate coverage-tier provenance.

### O6 — Two FSMs is over-engineering

There are already two interacting state machines today — route resolution and the lifecycle — but they are IMPLICIT and entangled, which is exactly why selection state is dropped on handoff (#94) and dispatch is re-derived from prompt text (#88). Two EXPLICIT FSMs with a one-directional interface (lifecycle consumes selected-route evidence; it never owns setup) are strictly safer than two implicit ones, and they are deliberately NOT merged.

### O7 — Signed provenance commits a crypto dependency the project has avoided

#66 ships as DESIGN-ONLY: no ed25519, no hmac-sha256, no signing verifier in v2.0. Section P9's "consistency-bound but unsigned" text is preserved verbatim. The design specifies a permissive->enforce migration with legacy grandfathering so that, if a maintainer ever authorizes signing, it lands as a no-op over every existing receipt first (SC-4) — the dependency is described, not incurred.

### O8 — Shadow/dual-run doubles maintenance

Temporarily, and on purpose. Artifact-reconstruction stays AUTHORITATIVE while a state-emitter produces engine-ready state in shadow. Authority flips only after a strict-P3 board confirms `shadow == reconstructed` on a fixture corpus (SC-5). The duplication is a finite migration cost that buys a falsifiable cutover, instead of an unverifiable big-bang rewrite.

### O9 — If state becomes authoritative, a forged state object is a new attack surface

This is precisely why authority does not flip in v2 and why the provenance ladder exists: state stays advisory/shadow until reconstruction-equivalence is proven, and authenticity (signed provenance, #66) is the named NEXT rung after coverage. Until then, the durable state object is a CACHE over receipts, and the hash-bound receipt inventory remains the source of truth — forging state cannot manufacture consensus.

---

## 13. Success criteria

These are checkable at proposal altitude. Each is falsifiable by a fixture or a verifier run; none requires reading implementation internals.

1. **SC-1 — One state primitive closes four issues via one fixture corpus.** A single durable run-state/coverage-state primitive demonstrably resolves #86 (reviewed_commit binding), #88 (artifact re-binding), #89 (in-flight self-collision), and #93 (.framework-version lock) — proven against one shared fixture corpus, not four bespoke patches.
2. **SC-2 — Capability cannot buy strict-P3 (negative fixture).** A negative fixture in which a self-asserted-router open-model route carries a MAXIMAL capability score still resolves non-strict and produces no strict-P3 receipt.
3. **SC-3 — D.6 fails when reviewed_commit != HEAD.** Over the code-only pathspec (docs/review-board excluded), `scripts/verify-d6-gate.sh` fails strict closure when the last round's `reviewed_commit` does not match HEAD, unless the explicit SHA-naming acknowledgment override is present.
4. **SC-4 — Permissive signed-provenance verifier is a no-op on every existing receipt.** The #66 design's permissive tier, if exercised in a dry run, passes every receipt currently in the inventory — zero existing receipts are invalidated, restamped, or downgraded.
5. **SC-5 — shadow == reconstructed.** On the fixture corpus, the shadow state-emitter's output is equivalent to artifact-reconstruction; reconstruction remains authoritative and the equivalence is confirmable by a strict-P3 board before any authority flip.
6. **SC-6 — Lean-prompt is route-derived, not flag-driven.** The substrate-aware lean-prompt mode (#87) is selected by the RESOLVED route's CCD + evidence cap, not by a manual prompt-shape flag — demonstrable by changing only the resolved route and observing the prompt shape change.
7. **SC-7 — No engine, no wire protocol shipped.** A grep/inventory of v2.0 shows no embedded FSM runtime and no committed wire protocol; the FSM artifact is a schema/workflow-definition only.
8. **SC-8 — Receipt model byte-untouched; setup stays deterministic.** The lifecycle-receipt inventory schema and hashing behavior are unchanged, and every route/first-run setup step has a verified non-interactive equivalent that runs in CI without prompts.

---

## 14. Open questions for review

These are carried forward from `docs/v2/route-planner-proposal.md` and extended with cross-pillar questions that only arise once state, capability, and FSM-readiness are treated as one model. They are open ON PURPOSE — the proposal does not pre-decide them.

Carried from the route-planner proposal:

1. Should route profiles live in `.llm-dev/routes.yaml`, a versioned extension to `.llm-dev/config.yaml`, or both?
2. Which failure policies should ship first: halt-and-ask, next-connector, same-family fallback model, or explicit one-off override?
3. Which role-shaped probes are required before the planner can recommend a model for peer, alignment, adversarial, product, verifier, or authoring roles?
4. How should capability profiles expire when provider-hosted open-source model ids, connector behavior, or route configs change — TTL, config-hash invalidation, or probe-on-drift?
5. How should first-run setup display recommendations without over-claiming strict-P3 eligibility?

New cross-pillar questions:

6. **Where does the VSM workflow definition live — llm-dev or fsm?** Is the Vibing State Machine's workflow definition owned by llm-dev (workflow semantics) and merely CONSUMED by the seed engine, or is it co-located with `ohjonathan/fsm`? v2's stated deliverable is the schema/semantics column only, which argues for llm-dev ownership — but the boundary needs an explicit ruling.
7. **Does reviewed_commit bind to the merge commit or the reviewed tree?** #86's fix records `reviewed_commit` per round; review must decide whether that SHA names the reviewed working tree (pre-merge HEAD over the code-only pathspec) or the eventual merge commit, since the two differ under concurrent-session branch repositioning.
8. **Where does the CCD schema live?** Is the Connector Capability Descriptor a manifest-adjacent schema (alongside `manifest/lifecycle-receipt-inventory.schema.yaml`), a `.llm-dev/` operator-state schema, or a connector-owned probe output? Its home determines whether onboarding an open model is a repo change or an operator-local action.
9. **Which failure policies ship first for the route-resolution FSM specifically?** Question 2 above concerns the planner; this asks which transitions of the route-resolution FSM (`unconfigured -> probed -> selected -> dispatched -> failed -> operator-decision -> redispatched`) get concrete failure handling in v2.0 versus deferred.
10. **How do capability profiles expire relative to the evidence-cap ceiling?** When a profile expires, does the resolved route's evidence-cap ceiling tighten to a conservative default, or does the route become unselectable until re-probed? This is the cross-pillar version of question 4 — it ties capability state to dispatch behavior.

**Two-FSM interface (reprise of D6), for grounding the questions above.** Route-resolution FSM precedes Phase 0 and feeds dispatch; the Vibing lifecycle FSM owns phases. The interface is one-directional — the lifecycle CONSUMES selected-route evidence and never owns setup.

```mermaid
flowchart LR
  subgraph RR["route-resolution FSM"]
    U["unconfigured"] --> P["probed"]
    P --> S["selected"]
    S --> D["dispatched"]
    D --> F["failed"]
    F --> O["operator-decision"]
    O --> R["redispatched"]
    R --> D
  end
  S -->|"selected-route evidence"| L
  subgraph VL["Vibing lifecycle FSM"]
    L["phase 0"] --> AE["phases A through E"]
    AE --> GATE["strict-P3 gate condition"]
  end
  RR -.->|"one-directional"| VL
```
