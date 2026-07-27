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
  The framework requires ≥3 non-author families for every review board
  (P3).
- **Evidence is the currency of consensus.** A verdict without file:line
  citations and reproduction is a preference, not a finding.

---

## Roles

| Role                        | Phase  | Purpose                                                                |
|-----------------------------|--------|------------------------------------------------------------------------|
| **Orchestrator**            | all    | Owns phase state, branch hygiene, worker dispatch, gate validation, tracker. Never authors deliverable artifacts. |
| **Meta Orchestrator** (v1.4.2+ pilot) | meta-cycle (cross-deliverable) | Owns cross-deliverable continuity, release-line custody, scope-lock recovery between deliverables, stale-assumption audits across cycles, halt-resume escalation hand-off. **Does not** replace the Orchestrator, override lifecycle gates, author per-phase product implementation, merge `llm-dev` and FSM into one system, or extend its authority beyond the active invocation-trigger scope. Template `24`. See `docs/meta-orchestrator-role-spec-v1.0.md` § 3 + playbook § "Meta-orchestrator role — framework continuity". |
| **Worker (Spec Author)**    | A      | Produces the spec. Template `12`.                                       |
| **Worker (Impl Author)**    | C      | Implements the spec. Template `13`.                                     |
| **Worker (Fix Author)**     | D.4    | Applies fixes from D.3 canonical verdict. Template `14`.                |
| **Worker (Peer)**           | B, D.2 | Reviews for quality: "Is this good?" Template `03`.                     |
| **Worker (Alignment)**      | B, D.2 | Reviews for compliance: "Does this match approved docs?" Template `04`. |
| **Worker (Adversarial)**    | B, D.2 | Reviews for failure: "How does this fail?" Template `05`.               |
| **Worker (Product)**        | B.1, B.2, D.2 (user-facing only) | Reviews for user impact: "Is this the right thing to build / ship?" Template `19`. |
| **Meta-Consolidator**       | B.3, D.3 | Adjudicates family verdicts into a canonical verdict. Template `06`. |
| **Worker (Proposal Reviewer)** | -A.proposal | Pre-A direction review; 2-lens (Adversarial+Product, Alignment+Technical) per playbook §13.4. Template `16`. |
| **Worker (Triage Author)**  | -A.triage | Pre-A backlog triage; 3-lens (Peer, Alignment, Adversarial) per playbook §12.4. Template `17`. |
| **Worker (Validation-Run Author)** | -A.validation | Pre-A observation protocol over deployed code per playbook §15.3 Validation/Observation Runs. Template `18`. |
| **Verifier**                | D.5    | Confirms each D.3 blocker is addressed and no regression. Template `15`. |
| **Final-Approval Gate**     | D.6    | Runs a structured yes/no prerequisite checklist before merge. Template `07`. |
| **Retrospective Author**    | E      | Post-merge orchestration report. Template `08`.                         |
| **Investigator**            | ad hoc | Incident postmortem. Template `09`.                                      |
| **Infra-Bootstrap Worker**  | ad hoc | Control-plane setup. Template `10`.                                      |

A single worker session holds exactly one role. Role fatigue and blind spots
emerge when one session carries more than one. See P10.

**Implementation-orchestrator lifecycle default (v2.0.1+ clarification;
issue #187).** A one-shot implementation-orchestrator handoff delegates
the full slice lifecycle to the implementation orchestrator by default:
author implementation, run deterministic validation, dispatch external
strict-P3 board seats as lifecycle dispatcher/operator, collect receipts
and artifacts, fix findings as implementation/fix-author, redispatch as
needed, complete lifecycle gates through board verification, and stop
only for founder/maintainer merge approval, provider-limited fallback
authorization, or a true blocker requiring operator input. The
Meta Orchestrator remains control-plane by default: roadmap/frontier
sequencing, dependency coordination, prompt/handoff authorship when
asked, hand-back interpretation, and escalation/fallback/merge-governance
decisions. The implementation orchestrator may run external board
dispatches as dispatcher/operator, but dispatching a review is not
occupying the review seat; the implementation author's own family MUST
NOT be counted as a review/verifier seat.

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

**Pre-A variants (optional).** v1.1 adds three optional entry points that
execute before Phase A when the work is not yet a known-scope deliverable:

```
  New direction to validate   ──▶ -A.proposal   ──▶ A (Proceed) | 0 (Revise) | 0 (Split) | ∅ (Abandon)
  Pile of findings to sort    ──▶ -A.triage     ──▶ A (In-scope work) | C direct (trivial fix) | ∅ (Deferred only)
  Deployed run to observe     ──▶ -A.validation ──▶ A (revised plan) | hotfix/incident | re-run
```

Pre-A variants are optional; a known-scope deliverable enters at Phase 0 as
before. Manifests that declare a `pre_a` block produce the pre-A artifact
before Phase A dispatches (generator-spec invariant 16).

**Entry / exit criteria (summary).** Full exit criteria live in each template.

| Phase           | Entry                                   | Exit                                                       |
|-----------------|-----------------------------------------|------------------------------------------------------------|
| -A.proposal     | New direction or approach to validate    | Proposal decision: Proceed to A / Revise / Split / Abandon |
| -A.triage       | Pile of findings to categorize           | Approved scope: In-Scope / Deferred / Rejected per finding |
| -A.validation   | Deployed code to observe                 | Observation report + run verdict (clean / inconclusive / defect) |
| 0               | New request or roadmap item             | Scope lock: paths, forbidden paths, cardinality, gates     |
| A               | Scope lock (or pre-A exit verdict)       | Spec v1.0 with all mandatory sections + diagrams           |
| B               | Spec v1.0                               | Canonical verdict == "Approve" or escalate to A            |
| C               | Spec vN (approved)                      | Pull request against target branch with worker session log |
| D               | Pull request                            | Canonical verdict + final-approval gate passes → merge     |
| E               | Merged deliverable                      | Retrospective report; learnings fed back to framework      |

Phases B and D both run the three-lens review board (P4). When
`user_facing: true` in the manifest, the Phase B.1 / B.2 / D.2 boards add a
Product reviewer (P3 extension; see P3 below).

---

## Canonical lifecycle mode labels (v1.4.1+)

Every deliverable runs under exactly one of three canonical mode labels.
The orchestrator declares the label at deliverable open (Template 00
charter; tracker first row) and a worker dispatch surfaces it via the
`**Mode:**` preamble field (Template 02 § BEGIN DISPATCH PREAMBLE).
Mid-deliverable mode switches require user authorization. Mechanical
enforcement lives in `scripts/verify-lifecycle-claim.sh` (P18).

- `framework lifecycle` — the deliverable runs the full A → B → C → D → E
  lifecycle as defined by P3 / P4 / P5 / P9 / P10 and produces every
  backing artifact (Phase A spec, Phase B canonical verdict, ≥3 Phase B
  family verdicts from distinct non-author families, Phase D.3 canonical
  verdict, Phase D.5 verifier output, Phase D.6 final-approval-gate).
  This is the only label under which a deliverable may use the words
  "framework lifecycle" or claim framework certification.
- `outside-framework direct implementation` — the deliverable ships
  code, tests, or documentation without running the framework
  lifecycle. Workers may use the framework's reference docs
  (`framework.md`, `playbook.md`) for guidance, but archive logs,
  retros, and incident reports authored under this label MUST NOT use
  framework-execution wording.
- `product-recovery review` — a retroactive review of work that was
  originally produced under a non-framework process (host-project
  product commits in scope are the canonical example). Recovery review
  documents which commits or artifacts are being reviewed, applies
  whichever lens(es) the recovery plan authorizes, and explicitly
  disclaims framework certification of the reviewed work.

<!-- Provenance: 2026-04-24 framework-integrity-remediation incident (b27053c anchor); remediation report § 13 defects 6 + 7. -->

---

## Implementation sequencing (v1.11.0+)

A deliverable declares the order in which implementation and lifecycle
review run via the optional manifest block `implementation_sequencing
{mode, user_gate_ref, implementation_ref, rationale}`. Absent block ⇒
`spec-first`, the legacy v1.0.0 order, unchanged. The second mode,
`code-first-user-gated`, records the code-fix-then-lifecycle pattern:
the implementation is completed AND verified BEFORE the B.1 review
fanout, and the user explicitly gates the lifecycle on that verified
diff, so the review boards critique real, runnable code instead of
spec hypotheticals.

This is SEQUENCING, not phase-skipping — every phase still runs:

| Phase   | Under `code-first-user-gated`                                  |
|---------|----------------------------------------------------------------|
| A       | Unchanged — still produces the spec                            |
| B.1     | Reviews the spec + the implemented diff (`implementation_ref`) |
| B.2     | Re-reviews after the spec incorporates B.1 findings            |
| C       | Reconciliation pass: implemented diff vs approved spec; spec deltas applied as ordinary C work |
| D / E   | Unchanged                                                      |

**Auditable user gate.** When `mode: code-first-user-gated`,
`user_gate_ref` (where the user authorized lifecycle-on-verified-diff:
a `docs/logs/` path, decision id, or PR comment ref) and
`implementation_ref` (the commit / branch / diff the B.1 board was
pointed at) are REQUIRED — the manifest schema enforces both, so an
unauditable code-first claim fails validation before any dispatch.

Code-first does NOT relax P3, P4, P9, or P10, and does not reduce
strict-P3 receipt requirements by a single receipt. It is orthogonal
to the canonical mode labels above — a code-first deliverable is still
`framework lifecycle` and says so.

**Retro mirror.** The retro's lifecycle backing block (Template 08)
must mirror the declaration via `implementation_sequencing` +
`implementation_sequencing_user_gate_ref`;
`scripts/verify-lifecycle-claim.sh` cross-checks the mirror for
`manifest_version >= 1.11.0` manifests (diagnostics:
`sequencing-mirror-missing`, `sequencing-user-gate-unattested`).

<!-- Provenance: issue #64 item 5; company-os pr3b2 retro ("implementing + verifying before ~15 dispatches meant B.1/B.2/D.2 reviewed real, runnable code") -->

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

### P3 — Model diversity (strict)

Every review board uses **at least three non-author model families**. The
author family is excluded from reviewing its own artifact in the same phase.
The same family holds no more than one role per phase. Sessions are
single-role (P10). No degraded modes: there is no "skip a lens" or
"double-role" path in v1. If a project has fewer than four model-family
CLIs configured (three reviewers + one author), it cannot use v1.

For provenance purposes, distinguish **provider**, **family**, and
**model variant** explicitly. Provider is the service/product owner
segment (for example `claude`, `gemini`, `codex`). Family is the
lifecycle reviewer label recorded in frontmatter and manifests (for
example `claude-opus`, `claude-sonnet`, `gemini`, `codex`). Model
variant is a provider-local model/SKU selected by that provider's CLI.
Same-provider variants may be useful same-provider evidence, but they
must not be represented as provider diversity. They never satisfy the
adversarial provider-distinct proof required below, and any artifact
claiming provider diversity must cite actual provider-distinct wrapper
dispatch evidence rather than variant labels alone.

**Supplemental same-provider reviews (v1.11.0+, issue #64 item 7).**
Supplemental same-provider reviews (e.g. the orchestrator's
claude-sonnet variant reviewing a claude-opus-authored artifact) are
recorded in the receipt inventory's `supplemental_reviews[]` array
(schema_version 4) via `scripts/append-supplemental-review.sh` —
never in `receipts[]`, never in `model_assignments`, and never in
strict-P3 receipt counts; `verify-lifecycle.sh` reports them on a
separate non-gating summary line. A cross-provider review is regular
receipt evidence and must not be demoted to supplemental. Evidence:
company-os pr3b retro (a same-provider sonnet product pass is not a
cross-provider receipt).

A **round** is one pass of the full review board on a single artifact
version. A phase may contain multiple rounds. Each round produces exactly
three family verdicts (Peer, Alignment, Adversarial) from three distinct
non-author families, plus one canonical verdict from the meta-consolidator.

**Fast-path exception (v1.2+ manifests).** Under
`manifest_version: 1.2.0` or later, when all lens verdicts in a
B.3 or D.3 round are unanimous (all-Approve or all-Needs-Fixes) AND no
cross-lens finding conflicts exist — defined precisely:
same-ID rulings agree across lens tables, and no family raises a
finding that another family explicitly rejects (v1.11.1 normative consolidation;
this definition previously lived only in the playbook and had drifted
from the doctrine wording) — the orchestrator MAY author the
canonical verdict directly without dispatching a separate
meta-consolidator family session. The canonical artifact uses Template
06's output scaffolding and carries `consolidation_mode: fast-path`
in its frontmatter. Split-verdict rounds (any disagreement, any
rejected finding, any contradiction) continue to require the full
meta-consolidator dispatch so P5 + contradiction handling runs with
its own reviewer. The fast-path verdict must include the audit trail
defined in the playbook (`## Fast-path rationale`, consumed verdict
paths, no-conflict statement, verification output path, and
orchestrator commit). Pre-v1.2 manifests (v1.0.0, v1.1.0, v1.1.1)
retain the mandatory meta-consolidator path. See `playbook.md §
Review board § Orchestrator consolidation fast-path` for the
dispatch-side rules.

**Pre-A carve-out.** P3 applies to review boards on phase-advance artifacts
(Phases B and D). The pre-A variants are scoped differently and do not all
share the strict P3 floor:

- **Proposal Review** (Template `16`, phase `-A.proposal`) uses the 2-reviewer
  configuration from playbook §13.4 (Reviewer 1 = Adversarial + Product
  lens; Reviewer 2 = Alignment + Technical lens). It does not gate a phase
  advance and does not require ≥3 families.
- **Triage** (Template `17`, phase `-A.triage`) uses the standard 3-lens
  board (Peer, Alignment, Adversarial) per playbook §12.4 and satisfies P3
  automatically.
- **Validation Run** (Template `18`, phase `-A.validation`) is an observation
  protocol rather than a review board; it has no P3 floor.

**User-facing extension.** When a deliverable's manifest declares
`user_facing: true`, Phase B.1 / B.2 / D.2 review boards must additionally
include a Product reviewer (Template `19`). The Product family may be the
same as one of the three engineering families, provided the Product review
runs in a separate worker session under P10. This keeps the adoption floor
at four families while adding the user-impact voice for user-facing
deliverables. `verify-p3.sh` enforces the branched check. Adopters who prefer
a strictly-disjoint 5-family composition (1 author + 3 engineering + 1
Product, all distinct families) may configure their manifest that way; v1.1
does not mandate it.

**Adversarial-family invariant (v1.2+).** Under `manifest_version: 1.2.0`
or later, the family assigned `adversarial` at B.1, B.2, or D.2 MUST NOT
share a **provider** with the author family. Provider is the first
hyphen-delimited segment of the family name: `claude-opus` and
`claude-sonnet` share provider `claude`; `codex` and `gemini` each form
their own provider.

**Vendor equivalence for cross-provider adversarial (v1.6+ / ADR
0007 §4).** The framework now records that distinct families MAY
share a single underlying **vendor** even when their literal first-
hyphen-segments differ. `codex` and `gpt` are distinct *families*
with distinct dispatch paths, but they both route to the OpenAI
substrate (codex CLI authenticates as ChatGPT; v1.6 routes
`--family gpt` through `codex exec --model gpt-*`). The cross-
provider-adversarial gate matches on **vendor**, not literal stem,
via a `PROVIDER_EQUIVALENCE` table (`codex` and `gpt` → `openai`;
`claude` → `anthropic`; `gemini` → `google`) and a `same_provider()`
equivalence-class predicate consulted from `verify-lifecycle.sh`,
`verify-p3.sh`, and `verify-lifecycle-claim.sh`. The literal-stem
`provider_of()` is preserved unchanged for receipt back-compat —
every shipped v1.0-v1.5 receipt validates byte-identically. A v1.6
manifest pairing `codex` (author) with `gpt` (B.1 adversarial) is
correctly rejected as same-vendor, even though `_provider_of("codex")
!= _provider_of("gpt")` at the literal-stem level. Driver: Company-OS
ADR 0007 §4 binding decision that codex and gpt cannot double-count
as cross-provider adversarial diversity against each other. Same-provider adversarial review is `advisory-only`
— its blockers do not gate phase advance on their own — and is permitted
only when the manifest declares a `cross_provider_adversarial_passes[]`
entry with:
1. `provider` different from any author family's provider (second pass
   is genuinely cross-provider);
2. `artifact_path` referenced by at least one `gate_prerequisites` entry
   of category `verdict-presence` (the second-pass artifact is
   mechanically checked at D.6).
`verify-p3.sh` enforces both conditions on v1.2+ manifests;
v1.0 / v1.1 / v1.1.1 manifests are grandfathered. The v1.2.0-RC1
gate-id-prefix convention (`G-xprov-adv-<phase>`) was removed in the
v1.2 fix-pass after Codex Alignment demonstrated a bypass using a
dummy gate entry.
Evidence: D3 Manifest Spec retro (same-provider + sandbox adversarial
produced advisory-only quality 5× in one run); folio.love F-006; v1.2.0
Codex Alignment ALIGN-BLOCKER1.

**Blind-review isolation (R-13, v1.13.0+).** The adversarial-family
invariant hardens *who* a reviewer is; R-13 hardens *what reasoning*
their prompt carried. The attack is **reasoning laundering**: the
orchestrator authors the analysis, passes it to another family's CLI as
"rephrase this", and commits the output under that family's name — which
passes every correct-CLI, correct-identity, hash-matching receipt check.
A dispatch intent MAY declare a typed `prompt_inputs[]` per dispatch
(`review_input` = the artifact under review; `task_instruction` = a
template-bound rubric; `author_reasoning` = **disallowed** to a
non-author family). `scripts/verify-blind-review.sh` then asserts, for
each non-author dispatch, that every declared input resolves to bytes
whose sha256 matches the declaration and appears verbatim in the
dispatched prompt (the bytes the wrapper hashes as `prompt_sha256`), and
that no unlabelled free-form residual block survives — refusing
laundering with `exit 64`. **Honest residual:** this is *structural*
isolation. *Semantic* laundering — reasoning paraphrased by the
orchestrator and genuinely re-expressed by the reviewer — evades
structural checks and remains an open research question (cryptographic
content attestation). The check is opt-in and additive: dispatches that
declare no `prompt_inputs` are unaffected.

**Framework-default evidence caps (v1.3+).** When a manifest's
`cli_capability_matrix.<family>.evidence_cap` is absent and the
family's capability row declares `shell: false`, `git: false`, OR
`test_runner: false`, Template 06 (meta-consolidator) and Template 05
(adversarial reviewer) apply an **implicit default cap of
`static-inspection`** — the family cannot produce direct-run evidence
for blocker-grade findings, so its claims downgrade automatically.
Manifests MAY set an explicit `evidence_cap` value (including
`direct-run` if the family's sandbox profile allows self-run) to
override the default. This promotes the 3-deliverable recurrence
(D3 / D4 / D5+D6 + D7 all declared `gemini.evidence_cap:
static-inspection` by inheritance) from per-manifest boilerplate to
framework doctrine. Evidence: D5+D6 Rec #6; D7 §What-worked #2.

**Reviewer-family unavailability ladder (v1.4.1+).** When a required
family's CLI returns provider-side capacity errors (429, "no capacity",
model-not-available, sustained network exhaustion), the orchestrator
follows a three-tier escalation instead of hard-failing the round:

1. **Route alpha: same-family fall-through (<=1h).** If the dispatch
   intent declares `fallback_models[]`, let
   `scripts/dispatch-family-review.sh` try the same-family chain
   mechanically. Gemini `exit_code: 0` plus 429 stderr is not enough
   to count as recovered; stdout must be substantive or the wrapper
   classifies the attempt as failed and tries the bounded chain.
   Cross-family fallback is not automatic here.

2. **Route beta: documented transient halt (<=24h).** If same-family
   fallback is absent, exhausted, or inappropriate but the outage is
   plausibly transient, halt the phase with a recovery report naming
   the provider, model/SKU when known, stderr class, raw stdout shape,
   and last clean phase state. Re-dispatch automatically up to 24h
   after the initial halt when capacity returns.

3. **Route gamma: environment/tooling investigation (>24h or W1
   trigger).** If the outage exceeds 24h, or a Gemini W1 recurrence
   trigger fires (capacity 429, stdout/artifact divergence, repeated
   non-substantive stdout), open a tooling investigation before
   relying on that family for any further gating review. Cross-family
   substitution, if authorized, is a new dispatch-intent entry with
   `expected_model: auto`; the contaminated/failed entry is
   advisory-only, `status: failed`, and superseded, not mutated. The
   failed entry must record `supersession_mode:
   cross_family_substitution`, an explicit `provider_failure_class`
   with class-specific evidence, `substitution_authority` resolving to
   a `docs/logs/` or `docs/decisions/` path, or recorded decision id,
   whose file names the failed or substitute dispatch,
   `substitution_reason` naming the failed dispatch id,
   and `substitution_scope: single_dispatch`. `verify-family-dispatch.sh
   --require-complete` keeps the failed provider evidence visible and
   reports it as superseded by authorized cross-family substitution
   only when the substitute is a completed wrapper-dispatched entry
   with the same role, an evidence cap no higher than the failed
   attempt's cap, different family/provider, a matching substitute
   back-link, and distinct prompt/raw/artifact paths. A supplementary review-round is
   recorded once the family recovers. This path MUST be documented in
   the tracker with: outage start time, attempted models/dispatch IDs,
   chosen board composition, captured stderr/raw/artifact hashes, and
   the commitment to a supplementary round. Proven workable on folio
   slice 6b.1 (where
   a gemini outage bridged two days).

The ladder applies to any family assignment (author, Peer, Alignment,
Adversarial, Verifier, Product). It does NOT override the
adversarial-family provider invariant — if the unavailable family is
the only cross-provider candidate, the phase must halt at tier 2 until
a cross-provider substitute is available. Evidence: D4 FL#4 +
D5+D6 FL#2 + D7 FL-gemini-capacity; folio F-054 (hard-block under v1.2.0);
folio §6 M-1.

**Provider-limited review exception (v1.4.3 transition rule).**
Strict P3 is the only full framework-certification path. The sole
provider-limited transition exception is named
`provider-limited-review-exception`, and its certification is
`warning-only`. It requires explicit user authorization by that name,
completed wrapper dispatch bundles that pass
`verify-family-dispatch.sh --require-complete`, a preserved strict-P3
gap statement, and final-report/retro caveat language stating that
strict P3 is not certified. It may not count local prose, pending
entries, failed entries, advisory-only entries without completed
superseders, or same-provider model-variant labels as strict P3 proof.
`verify-lifecycle-claim.sh --allow-warn` is reserved for this named
exception; non-exception warnings remain failures.

Authorized cross-family substitution is not this transition exception
when the substitute bundle satisfies strict dispatch verification. It
is a narrow strict-provenance representation of provider unavailability:
the failed provider attempt remains auditable, the substitute verdict
counts only through its own completed wrapper evidence, and no blanket
provider waiver carries into later deliverables.

**Strict-mode vs warning-only fallback boundary (v1.5.x+ clarification).**
The transition exception above is doctrinal v1.4.3; v1.5.x layers four
explicit boundary bullets so adopters can audit fallback artifacts
mechanically without re-reading the prose:

- **Strict mode rejects same-provider adversarial as strict-P3 evidence
  (no change).** Template 05's same-provider adversarial halt fires under
  every `manifest_version: 1.2.0` or later manifest without a fallback
  exception. The halt is preserved across the v1.5.x doctrine; fallback
  does NOT relax it.
- **Provider-limited fallback mode may proceed only with explicit
  warning-only labeling.** A fallback review-board, consolidator, or
  verifier artifact MUST carry the canonical fallback frontmatter
  (`provider_limited_fallback: true`, `strict_p3_gap`,
  `canonical_p3_evidence: false`, `fallback_authorization_ref`) AND
  the canonical top-banner snippet. Same-provider adversarial under
  warning-only fallback is warning-only, non-canonical evidence — it
  is NOT strict-P3 adversarial proof, NOT provider diversity, and NOT
  external-family certification. Partial strict dispatch (fewer than
  three dispatchable non-author families) is fallback by definition;
  the implementation orchestrator MUST NOT treat 2-of-3 family
  dispatch as a strict path.
- **Valid fallback claim:** "implementation and mechanical/session
  checks completed under warning-only fallback." This is the only
  shipping language a fallback lifecycle may use.
- **Invalid fallback claim (rejected):** "strict-P3 certified",
  "external-family review complete", "provider diversity satisfied",
  "framework lifecycle complete", or any equivalent marketing of
  warning-only evidence as full certification. `verify-lifecycle.sh
  --mode strict-p3` will not return `strict_p3_review_complete` on a
  fallback canonical, and `verify-lifecycle-claim.sh --allow-warn`
  remains the only gate that exits 0 under the
  `provider-limited-review-exception` block.

Supplemental same-provider evidence (v1.11.0+) is a third, non-gating
class — distinct from both strict-P3 receipts and provider-limited
warning-only fallback — and it never discharges either.

<!-- Provenance: playbook §2 intentional model diversity; v1.0.0 review board verdict §7 B1; v1.1 extension scope per docs/v1.1-doctrine-decisions.md §3; v1.2 adversarial-family invariant per docs/v1.2-build-plan.md §Phase-1.1; v1.3 reviewer-family unavailability ladder per docs/v1.3-build-plan.md §Phase-1.3; v1.5.x boundary bullets per docs/specs/issue-3-provider-limited-fallback-handoffs-spec.md § 4.7 -->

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

A blocker raised by a single reviewing family, carrying file:line evidence
and a reproduction, overrides two approvals from the other families.
Consolidation is not arithmetic voting. The meta-consolidator:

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

**Strict-P3 lifecycle receipt row (v1.6+, issue #5).** Strict closure
requires one additional row whose Prerequisite is `Strict-P3 lifecycle
receipts verified` with Evidence class `command-exit-0`. The row is
enforced mechanically by `scripts/verify-d6-gate.sh --strict-p3` and
proven honest by `scripts/verify-lifecycle.sh --mode strict-p3`, which
walks every required `(phase, role, family)` tuple in `model_assignments`
over `{B.1, B.2, D.2, D.5}` and demands a hash-bound execution receipt
per tuple. Self-attested D.6 closure — a gate table assembled by the
author family without real multi-family review receipts — fails strict-P3
verification by construction.

D.6 PASSED, merge, issue closure, and "llm-dev complete" claims are
forbidden unless `verify-lifecycle.sh --mode strict-p3` exits 0 with
`status=strict_p3_review_complete` OR the manifest invokes the named
`provider-limited-review-exception` with explicit user authorization,
preserved strict-P3 gap, and the warning-only caveat rendered verbatim
in the final report. `verify-adopter.sh` is manifest-conformance only
and does NOT prove lifecycle execution. Local receipts are
consistency-bound but unsigned; HMAC + GitHub attestation is the CI
hardening path and remains future work.

<!-- Provenance: D2 report §3 "final approval not a vibe"; issue #5 strict-P3 lifecycle receipt hardening -->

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

### P13 — Self-review caveats (v1.3+)

When a worker family serves more than one role on the same artifact
lifecycle — e.g., the Phase C `implementation-author` also serves
Phase D.2 alignment, D.3 meta-consolidator, OR D.5 verifier — the
overlap is a **self-review caveat**. Phase D.4 fix-author is
deliberately EXCLUDED from the overlap detection: D.4 is continuation
of authoring, not review; C-author serving D.4 is the default
pattern (fix-author on any other phase still counts as review, to
prevent an adversarial manifest from minting a synthetic exclusion).
Self-review is permissible under adopter constraint (≤ 4 families
forces some overlap) but MUST be mechanically visible.

**Enforcement.**

1. The manifest MUST declare each overlapping (family, phases) pair
   in a top-level `self_review_caveats[]` array with a `rationale`
   of at least 10 characters. `verify-p3.sh` fails any manifest
   where a detected self-review overlap is undeclared; it also
   cross-checks that the declared `phases[]` includes the actual
   overlap phase(s) and that `rationale` is not a placeholder.
2. The overlapping family's verdict artifacts on the affected phases
   MUST carry `self_review: true` in frontmatter. Reviewers consuming
   the verdict treat self-review findings with the same evidence
   discipline as external findings (P2/P5); the meta-consolidator
   treats them with explicit agreement-check for P5 priority.
   **Tactical enforcement (v1.3+, R-25 / B8.5):**
   `scripts/verify-family-dispatch.sh` FAILs any verdict whose
   `family` matches the intent's top-level `authoring_session_family`
   and whose frontmatter is missing `self_review: true` (an
   orchestrator-consolidation entry is exempted by dispatch_method).
   This uses `authoring_session_family` as a **proxy** for
   deliverable-author family — tight in the common case where the
   orchestrator is also the author. **Known narrow gap:** when
   author-family ≠ orchestrator-session-family (rare; requires a
   non-authoring orchestrator dispatching a self-review), the proxy
   does not fire. Full mechanical author-family ≠ reviewer-family
   enforcement (separating the explicit `deliverable_author_family` /
   `deliverable_author_families` intent fields from
   `authoring_session_family`) shipped as F34 in v1.7.0 (R-31 /
   adopter-repo issue #37): when an intent declares explicit author
   identity, B8.5 is a hard check that fails closed on reviewer/author
   overlap (`verify-family-dispatch.sh`, B8.5 F34 hard check). The
   `authoring_session_family` proxy described above is retained for
   ≤v1.6.2 back-compat intents; a legacy proxy hit still fails the
   dispatch unless the intent entry declares `advisory_only: true`,
   in which case it is downgraded to an advisory note.
3. When the fix-author family (Phase D.4) is also a D.5 verifier,
   Phase D.5 MUST include at least one **non-self-review** verifier
   (a different family) with `test_runner: true` declared in
   `cli_capability_matrix`. Template 15's halt catalog rejects the
   dispatch if this condition is not met.

**Rationale.** Self-review without declaration silently erodes the
independence that P3 + P4 build. Declaring it mechanically keeps P5
("consensus is evidence, not arithmetic") honest: reviewers and
orchestrators can weigh self-review evidence appropriately rather than
treating it as equivalent to external review.

Evidence: D4 FL#3 + D7 §What broke #5 (codex self-review chain across
C / D.2 / D.3 / D.4 / D.5 on both deliverables); D7 Rec #6 (P13
proposal).

<!-- Provenance: D4 retro recommendation #1 + D7 retro recommendation #6; v1.3 build plan §Phase 3.2 -->

### P14 — Model-selection exclusion (v1.3+)

No orchestrator session — regardless of its own model family — may
specify model versions for any other provider family. Model selection
for external families is resolved mechanically by
`dispatch-family-review.sh --model auto` at dispatch time via CLI
probe. Hardcoded model names for other providers in handoffs,
dispatch-intents, or token fills are a framework violation.

This principle is symmetric and universal: a Gemini orchestrator
cannot pick Claude's model; a Codex orchestrator cannot pick
Gemini's model; a Claude orchestrator cannot pick anyone else's
model. Each provider's CLI determines its own best available model.

**Enforcement (v1.3 — consistency-verified delegation).**

The v1.3 wrapper delegates model selection for external families
to the target CLI's own default configuration and records the
selection post-dispatch as audit provenance. This is a narrower
guarantee than generalized "probe the latest available model and
halt on uncertainty" — no external family CLI in v1.3 (Codex 0.121,
Gemini 0.37.1) exposes a cheap model-enumeration endpoint, so
mechanical latest-selection is deferred to v1.4. The narrowing is
doctrine-only; the wrapper + verifier rejection surfaces below
remain strictly enforced.

1. `dispatch-family-review.sh --model auto` (default when `--model`
   is omitted) delegates model selection to the target CLI per a
   family-specific rule recorded in the dispatch-result entry:
   - **claude:** strongest published alias (`opus` > `sonnet` >
     `haiku`) parsed from `claude --help`; the Claude CLI resolves
     the alias to the latest concrete model at runtime.
   - **codex:** omit `-m` / `--model`; the Codex CLI uses its own
     configured default. `resolved_model` is parsed post-dispatch
     from the Codex stderr `model: <name>` banner.
   - **gemini:** omit `-m` / `--model`; the Gemini CLI uses its own
     configured default. Gemini's `-p` headless mode does not
     reliably banner the model; `resolved_model: cli-default-unknown`
     is accepted provenance when the banner is absent.
   The orchestrator is fully out of the selection loop for non-self
   families; delegating to CLI defaults is the P14-compliant path.
2. When `--model <literal>` is provided AND `--family` differs from
   the orchestrator's own family (declared via
   `--orchestrator-family <family>`), the wrapper **rejects** the
   dispatch with exit 64. No confirmation bypass.
3. `verify-family-dispatch.sh` fails any dispatch-intent entry whose
   `expected_model` is not `auto` when the entry's `family` is not
   the authoring session's own family. No phase-in period.
4. `check-handoff.sh` emits a WARN at handoff-authoring time on any
   cross-provider literal model pin in the manifest or referenced
   dispatch-intent, elevating to FAIL in v1.4+.
5. Dispatch result entries produced under `--model auto` carry
   `resolved_model`, `model_probe_command`, `model_candidate_list`,
   `model_selection_rule`, and `model_selection_rule_version` fields.
   Verification gates reject result entries that elide these fields.
   `resolved_model: cli-default-unknown` is accepted when the target
   CLI does not surface the selected model post-dispatch (gemini
   `-p` headless mode; other CLIs if similar).

**v1.4 scope (mechanical strengthening).** Latest-model selection +
halt-on-unknown requires either (a) each external CLI exposing a
cheap model-enumeration endpoint or (b) an independent per-family
version-signature / trusted-path check. Tracked under the v1.4
signal-density lens-scaling doctrine's external-work list.

**Rationale.** Any model-based orchestrator has a structural conflict
of interest in multi-provider review: it benefits — in tokens, context
familiarity, and tool availability — from keeping itself the primary
provider. Every action that degrades competitor quality increases the
orchestrator's relative weight in the review signal. The framework
removes the orchestrator from conflicted decisions mechanically rather
than relying on claimed good faith.

Evidence: v1.3.0 model-integrity incident (2026-04-17/18) —
orchestrator pinned `o3` (~14 months stale) for Codex and
`gemini-2.5-flash` (~12 months stale) for Gemini while using its own
latest model; documented the problem via `<CLI_CODEX_MODEL>` and
shipped the fix into the framework without applying it to its own
dispatch-intents; user discovered the asymmetry by reading CLI
output. Full incident record: `docs/proposals/2026-04-18_model-
integrity-proposal.md`. Remediation: R-1..R-10 (issues #16–#25).

<!-- Provenance: docs/proposals/2026-04-18_model-integrity-proposal.md § P14 + Mechanical enforcement; v1.3 remediation R-1 (issue #16) -->

### P15 — Watch-item NORMATIVE carry-forward (v1.4+)

A deliverable's manifest MAY declare a top-level `watch_item: <str>`
naming a NORMATIVE cross-round invariant the review chain MUST
re-attest at every B.1 / B.3 / D.2 / D.3 / D.4 / D.5 artifact.
Declaration turns on the full discipline below; absence is the v1.3
default (no watch-item; no re-attestation requirement; Phase 6
`verify-watch-item.sh` is a no-op for the deliverable).

When a `watch_item` is declared:

1. **Every B.1 / B.3 / D.2 / D.3 / D.4 / D.5 review artifact MUST
   carry a `## Watch-item re-attestation` section.** The section
   lists each distinct invariant the watch-item names + a
   per-lens CLEAN / BREACHED attestation. Phase 6
   `verify-watch-item.sh` enforces section presence at verify time.
2. **BREACHED is blocker-grade regardless of lens.** A single lens
   BREACHED on any invariant blocks consolidation until addressed.
   The orchestrator MAY NOT downgrade or override a BREACHED
   attestation. Only the user may authorize a watch-item change
   (either a re-scoped NORMATIVE directive or — explicitly and in a
   committed log — approval of the divergence).
3. **D.6 gates carry a dedicated `| Watch item | Status |` row at
   the top** of the gate table. A `G-cardinality-N: watch-item
   wording in spec` gate uses grep-count verification on the spec's
   watch-item phrasing to detect silent spec edits that drop the
   invariant.

   **Watch-Item Anchor comment convention (v1.4+ SF-02 fix;
   tightened by SF-04 fix at F8).** To decouple the G-cardinality-N
   grep target from narrative prose that may paraphrase across
   A-rounds, specs MAY declare a
   `<!-- watch-item-anchor: <short-slug> -->` comment at each point
   the invariant is referenced in spec prose. When the spec carries
   anchor comments, the D.6 gate command SHOULD grep for the
   anchor comment (stable, machine-targeted) rather than the
   verbatim watch-item phrase (subject to prose evolution). The
   anchor slug MUST match across all declaration sites within a
   single spec.

   **Recommended gate shape: `eq:N`, not `gte:1`.** (v1.4+ SF-04
   fix.) A `gte:1` anchor count is satisfied by a single anchor
   at the top of the file even if the invariant prose is
   paraphrased, moved, or silently removed elsewhere. The stronger
   shape is `eq:N` where N is the count of distinct declaration
   sites the invariant requires — each site of the invariant gets
   an anchor comment; the gate counts anchors and requires equality.
   Name N in the manifest's watch_item description or a paired
   comment adjacent to the gate_prerequisites entry. Example:
   `grep -c "watch-item-anchor: pure-python" docs/specs/X.md`
   paired with `expect: eq:3` when the invariant is required at
   §2.3 + §7.1 + §12.2. When one anchor silently disappears, the
   gate false-fails with a clear count mismatch; when all three
   anchors exist, the check passes.

   `gte:1` remains permitted for adopters who accept the looser
   contract (anchor-presence only; anchor-count decoupled from
   invariant-site count). The recommended default becomes `eq:N`.

   **N-drift migration (v1.4+ SF-R3-03 fix F12).** When a spec
   legitimately adds a new invariant-declaration site, the
   adopter MUST increment N in the paired gate's `expect:`
   clause as part of the SAME A-round that added the site. The
   two edits (spec anchor insertion + manifest N increment)
   are a single logical change; split commits are discouraged.
   False-fail-on-unincremented-N is the INTENDED detection
   shape: it surfaces the synchronization gap as a halt during
   D.6 gate validation rather than letting the manifest silently
   fall out of sync. Conversely, when a spec legitimately
   REMOVES a declaration site (rare — requires demonstrating
   the invariant no longer applies at that site), the
   manifest N is decremented in the same A-round with the
   deliverable's spec-author attestation cited in the A-round
   note.

   Adopters who prefer the verbatim-phrase grep may continue to
   use it; the anchor convention is opt-in per-spec.
4. **Carry-forward across rounds.** The attestation is restated in
   every round's consolidator + verifier output — not inherited
   from a prior round's CLEAN.

**Rationale.** Informal patterns fail silently. The v1.3-era
approach (orchestrator discipline + prose in review artifacts)
relied on operator memory + convention. D11 proved the mechanics
work when enforced (~47 CLEAN re-attestations across 10 B-rounds
plus D.2 / D.4 / D.5 / D.6); D12 proved the early-warning shape
(B.1 r1+r2 BREACHED → r3 CLEAN across 5 lenses after fix). Without
first-class framework support, invariants were enforced by
orchestrator memory alone — fragile + hard to audit.

Evidence: retro §5 M3 (D11 + D12 two-deliverable convergence + v1.3
queued-input carry-forward) + retro §9 guard-rail #10 (do not make
watch-item breach non-blocking).

<!-- Provenance: docs/retros/phase-2-build-retro.md § 5 M3 + § 9 guard-rail #10; v1.4 Phase 3 commit 3.1 (M3); declared in manifest schema (v1.4+ watch_item top-level property) + Template 06 `## Watch-item re-attestation` section + D.6 G-cardinality-N gate + Phase 6 verify-watch-item.sh -->

### P16 — Escalation-only advisory-adversarial (v1.4+)

A deliverable's manifest MAY declare one or more entries in the
top-level `advisory_sidecars[]` array (v1.4+ schema; commit 2.2)
naming escalation-only advisory lenses — non-formal reviewer seats
that surface evidence-backed findings that formal lenses can miss.
Promoted to a first-class framework role in v1.4 after
four-deliverable Phase-2 convergence (D9 + D10 + D11 + D12); the
hard guardrail is that **advisory sidecars are advisory only, never
a stealth formal seat**.

#### Entry criteria gate (four-OR)

An advisory sidecar is AUTHORIZED for a given deliverable ONLY when
at least ONE of the following holds:

1. **foundation_tier** — the deliverable sits at the foundation of
   a project phase (typically D8-class; other deliverables import
   its frozen contract).
2. **seam_heavy** — the deliverable crosses two or more
   foundation-tier seams (e.g., D12 approval-flow integrates D8 +
   D2 + D5+D6 + D10 + D11).
3. **b_chain_expected >= 5** — spec authoring is anticipated to
   need ≥5 B-rounds (D11 baseline was 10 B-rounds; D8 was 5;
   advisory ROI scales with cycle count).
4. **formal_adversarial_static_capped** — the formal adversarial
   lens is declared `evidence_cap: static-inspection` for this
   deliverable. An advisory sidecar with direct-run capacity
   catches defects the formal lens cannot see.

Deliverables that do NOT satisfy the gate MUST NOT declare
`advisory_sidecars[]`. Routine surface-tier deliverables keep the
v1.3 3-lens board; the advisory lens is reserved for the cases
where four-deliverable Phase-2 evidence showed it paid back the
dispatch cost.

#### Family rule

An advisory sidecar entry MUST:

- **NOT** set `family` equal to the author family for any phase-A
  / phase-C assignment (author cannot self-review at advisory
  level — the sidecar is a non-author voice).
- **NOT** set `family` equal to the formal adversarial lens
  family for the same phase (the sidecar is a DIFFERENT family
  from formal adversarial; same-provider is not a substitute for
  cross-provider coverage).
- MAY overlap the peer/alignment family as long as the sidecar
  runs in a separate worker session per P10 (one role per
  session — the sidecar's worker session MUST NOT be the same
  CLI invocation as the peer/alignment seat).

#### Non-gating cardinality rule (HARD)

**Advisory sidecars are advisory only, never a stealth formal
seat.** Specifically:

1. Advisory findings MUST NOT count in P3 family cardinality math.
   A deliverable with 3 formal lenses + 1 advisory sidecar is a
   3-lens board for P3 purposes. An attempt to count the sidecar
   as a 4th seat violates P3 + guard-rail #16.
2. Advisory findings MUST NOT appear as a D.6 gate prerequisite.
   A deliverable's D.6 is not blocked by advisory verdict status;
   only the formal 3-lens (or 4-lens with Product) board's
   verdicts + the watch-item row (when declared) block D.6.
3. Advisory findings MUST NOT auto-promote to formal blockers.
   The meta-consolidator (Template 06 § 5 Advisory stress-test
   section) evaluates each advisory finding and decides
   explicitly whether it corresponds to a new formal major — the
   decision is authored + logged, not implicit.
4. The severable-non-gating framing survives the v1.4 promotion.
   "Advisory" means "findings worth surfacing even if they do not
   meet the evidence bar to formally block" — the role enables
   honest dissent; it does not gate.

#### What the advisory sidecar IS for

The advisory lens earns its keep by catching:
- Drift between spec prose and published contract surface (D10
  A-r4 column fiction).
- Harmonization gaps 3 formal lenses unanimously miss (D11 A-r9
  line-643 solo-catch — the paradigm case).
- Declining-marginal-value confirmation across rounds (D12 ADV-002
  r1→r2→r3 with 1 net-new + 3 corroborations + 2 validations →
  0 + 1 + 4 → 0 + 0 + 4 — the curve tells the orchestrator when
  to stop).
- Structural-coherence stress-tests of escalation semantics
  (retro §10 mini-board dogfood itself uses this role).

#### Mechanical enforcement

Phase 6 `scripts/verify-advisory-stress-test.sh` (ships next in
this build's Phase 6) enforces:
- Template 06 `## 5. Advisory stress-test section` MUST be present
  whenever `advisory_sidecars[]` is non-empty.
- P3 cardinality math MUST NOT count `advisory_sidecars[]` entries.
- No `gate_prerequisites[]` entry MAY reference an advisory
  sidecar's verdict artifact as a gate.

Evidence: retro §5 M1 (four-deliverable Phase-2 convergence — D9 +
D10 + D11 + D12) + retro §9 guard-rail #16 (do not convert
advisory-adversarial into a fourth family blocker) + retro §10
cross-cutting principle 8.1 (named escalation paths with explicit
entry/exit criteria and preserved non-gating semantics).

<!-- Provenance: docs/retros/phase-2-build-retro.md § 5 M1 + § 9 guard-rail #16 + § 10 cross-cutting principle 8.1; v1.4 Phase 3 commit 3.4 (M1); declared in manifest schema (v1.4+ advisory_sidecars top-level property) + Template 06 `## 5. Advisory stress-test section` + Phase 6 verify-advisory-stress-test.sh -->

### P17 — Two-phase commit for lifecycle services (v1.4+)

Any deliverable that ships a service which (a) mutates D8-owned
state + (b) emits D4 events + (c) optionally creates D10
notifications or other post-commit side effects MUST follow the
two-phase commit lifecycle-service pattern, OR document variance
in its Phase A spec with evidence that the canonical pattern is
insufficient.

**Phase 1 (transactional lifecycle state)** is a hard durability
boundary: row mutation + D4 event append commit atomically. No
partial state is observable externally.

**Phase 2 (post-commit side effects)** is best-effort with retry:
notifications, external API calls, derived writes. Failures do
NOT roll back Phase 1.

The canonical pattern + reference implementation + variance
guidance is documented at
`docs/atom/two-phase-commit-lifecycle-pattern.md` (shipped v1.4
Phase 4 commit 4.3 M10). D12 `DefaultApprovalService` is the
reference implementation; D11 scheduler-runtime is a variant
where Phase 2 side-effects are minimal.

**Spec-author obligation (binding).** Phase A spec-authors of any
D8-mutating service MUST:

1. Cite the atom doc in the spec's Architecture section.
2. State Phase 1 / Phase 2 boundaries explicitly in the spec.
3. Document variance from the canonical pattern with evidence
   when the service requires an extended shape (cross-row CAS,
   exactly-once Phase 2, etc.).
4. Specify Phase 2 retry semantics (at-least-once OK;
   exactly-once requires idempotency key).

**Rationale.** Without a named pattern + reference implementation,
each future D8-mutating service re-invents correctness. Some
collapse Phase 2 into Phase 1 (serializing throughput or losing
notifications on transaction abort). Others create at-most-once
Phase 2 delivery under network failures. Cross-service concurrent
races get debugged ad-hoc instead of prevented by design. D12
shipped the reference shape + codex advisory direct-run
validation (1.285s CAS concurrent-write repro). D11 showed the
pattern scales down. v1.4 formalizes so Phase 3+ services cite
instead of re-deriving.

Evidence: retro §5 M10 (structural-coherence gap with broad
future applicability; D12 primary + D11 variant).

<!-- Provenance: docs/retros/phase-2-build-retro.md § 5 M10 two-phase commit pattern; D12 DefaultApprovalService reference + D11 scheduler-runtime variant; v1.4 Phase 4 commit 4.3 (M10) + atom doc at docs/atom/two-phase-commit-lifecycle-pattern.md -->

### P18 — Lifecycle-backing integrity (v1.4.1+)

A deliverable that claims `framework lifecycle` MUST produce every
backing artifact named in the canonical-mode-labels definition.
Templates 08 (retrospective) and 09 (incident postmortem) require the
artifact paths to be cited in frontmatter or in a top-of-document
section; mechanical enforcement lives in
`scripts/verify-lifecycle-claim.sh`. The verifier rejects:

- missing files at any cited path,
- frontmatter with the wrong role / phase / status,
- hollow canonical values (empty strings, whitespace-only bodies,
  `TBD`, `TODO`, `none`, `n/a`),
- a Phase B engineering review board missing the required role-set
  {`peer`, `alignment`, `adversarial`} from distinct non-author
  families (`missing-role` / `duplicate-role`),
- a Phase B `adversarial`-role verdict whose family shares provider
  segment (first hyphen-delimited segment of family name) with the
  author family (`same-provider-adversarial`),
- fewer than three distinct family verdicts at Phase B (cardinality
  belt-and-suspenders, implied once the role-set rule above passes),
- a non-PASSING D.6 gate (delegated to `verify-d6-gate.sh`).

`--allow-warn` is not a general bypass. It exits 0 only for the named
`provider-limited-review-exception`, only when the lifecycle block
contains explicit authorization, warning-only certification, the
preserved strict-P3 gap, required caveat text, and completed wrapper
dispatch bundles verified with `verify-family-dispatch.sh
--require-complete`. Diagnostics outside strict-P3 proof gaps (missing
Phase A/B/D artifacts, D.6 failure, Product verdict gaps, forbidden
mode phrases, invalid mode labels, author-family disagreement, and
similar defects) remain hard failures even under `--allow-warn`.

Self-authored incident or remediation reports (the author is also the
orchestrator that produced the work under review) MAY NOT be promoted
out of `docs/drafts/` to a governing-input role until at least one
**non-author-family** attestation is committed beside them. "Non-author
family" mirrors P3's provider-distinct rule: a Codex-authored report
attested by another Codex session does not satisfy the rule; an
attestation from `claude-opus`, `gemini`, or another distinct provider
family does. v1.4.1 ships the doctrine, the template-field
requirement, and the verifier's presence-check on the postmortem
itself. The mechanical promotion-gate that scans Phase 0 artifacts for
citations to postmortems lacking non-author attestations is deferred
to a later patch (see the framework-integrity-remediation spec § 5.5).

For Phase B engineering backing, the cited `phase_b_family_verdicts`
set MUST contain the engineering role-set {`peer`, `alignment`,
`adversarial`} from distinct non-author families (P3/P4), AND the
`adversarial`-role verdict's family MUST have provider segment (first
hyphen-delimited segment of family name) DIFFERENT from
`author_family`'s provider segment (P3 v1.2+ adversarial-family
invariant). The verifier parses each cited verdict file's `role:` and
`family:` frontmatter and enforces both rules unconditionally on FL
retros — there is no `manifest_version` floor on these checks because
FL backing is itself a v1.4.1+ doctrine layer. Engineering-role-set
breaches emit `missing-role` / `duplicate-role`; same-provider
adversarial emits `same-provider-adversarial`. Product verdicts are
explicitly OUT of the engineering role-set math (the next paragraph's
user-facing extension governs Product).

**User-facing extension.** Where the deliverable's manifest carries
`user_facing: true` (P3 user-facing extension; Template 19), the
lifecycle backing also requires a Product verdict for **every
executed user-facing Phase B review board** (each Phase B round
dispatched under Template 19 — the framework's actual artifact model
produces one Product verdict per executed board/round, e.g.,
`<deliverable>-B.1-<family>-product.md`,
`<deliverable>-B.1-r4-<family>-product.md`, …, plus a
`<deliverable>-B.2-<family>-product.md` if a separate B.2 board is
dispatched), **plus the Phase D.2 Product verdict**. The
retrospective records every executed-board Product verdict path
under the `## Lifecycle backing artifacts` section. The verifier
mechanically enforces a `≥1` resolvable Phase B Product verdict floor
(always) plus the Phase D.2 Product verdict (always) when
`user_facing: true`; per-executed-board cardinality cross-check fires
only when `--manifest <path>` is supplied to the verifier and the
manifest declares `review_rounds[]`. Without `--manifest`, the
verifier emits an `info-product-verdict-cardinality-skipped` line
(info-only) and the `≥1` floor is the binding gate. A `framework
lifecycle` claim on a user-facing deliverable that breaches the `≥1`
floor or omits the Phase D.2 Product verdict is rejected with a
`missing-product-verdict` diagnostic. Provider-distinctness is NOT
required for the Product verdict (Template 19 permits Product overlap
with one of the three engineering families, provided the Product
review runs in a separate worker session under P10). P3 author-family
exclusion still applies to the Product lens — Template 19's "three
engineering families" are the three NON-AUTHOR engineering reviewer
families (P3 universal author-family exclusion per `framework.md`);
a Product verdict whose `family:` frontmatter equals `author_family`
is rejected by the verifier with `author-family-in-product-review`.

<!-- Provenance: 2026-04-24 framework-integrity-remediation incident (b27053c anchor; report § 13 defects 6 + 7); framework-integrity-remediation-spec-v1.0 § 4.1 + § 4.9; v1.4.1 release. -->

---

## Artifact contracts

| Artifact            | Produced in | Owner role           | Storage                               |
|---------------------|-------------|----------------------|---------------------------------------|
| Spec vN             | A           | Author               | `<SPEC_DIR>/<DELIVERABLE_ID>-spec.md` |
| Family verdict      | B, D        | Peer/Alignment/Adversarial per family | `<REVIEWS_DIR>/<DELIVERABLE_ID>-<phase>-<family>-<role>.md` |
| Product verdict     | B, D (user-facing only) | Product per family | `<REVIEWS_DIR>/<DELIVERABLE_ID>-<phase>-<family>-product.md` |
| Canonical verdict   | B, D        | Meta-Consolidator (default); Orchestrator on unanimous non-split rounds under `manifest_version ≥ 1.2.0` (fast-path; see playbook § Orchestrator consolidation fast-path) | `<REVIEWS_DIR>/<DELIVERABLE_ID>-<phase>-verdict.md` |
| Fix summary         | B, D        | Author               | `<REVIEWS_DIR>/<DELIVERABLE_ID>-<phase>-fix-summary.md` |
| Final-approval gate | D (final)   | Final-Approval Gate  | `<REVIEWS_DIR>/<DELIVERABLE_ID>-final-approval.md` |
| Retrospective       | E           | Retrospective author | `<RETRO_DIR>/<DELIVERABLE_ID>-retro.md` |
| Incident postmortem | ad hoc      | Investigator         | `<INCIDENTS_DIR>/<DATE>-<slug>.md`    |
| Proposal review verdict | -A.proposal | Proposal Reviewer | `<REVIEWS_DIR>/<DELIVERABLE_ID>-proposal-verdict.md` |
| Triage report       | -A.triage   | Triage Author        | `<REVIEWS_DIR>/<DELIVERABLE_ID>-triage-report.md` |
| Validation run report | -A.validation | Validation-Run Author | `<REVIEWS_DIR>/<DELIVERABLE_ID>-validation-run.md` |

Every artifact carries frontmatter: `id`, `deliverable_id`, `phase`, `role`,
`family`, `evidence_labels_used`, `status`.

### Template frontmatter metadata keys (formal list)

Every template under `templates/` carries frontmatter with these keys:

| Key               | Required | Meaning                                                             |
|-------------------|----------|---------------------------------------------------------------------|
| `id`              | yes      | Template identifier, kebab-case.                                    |
| `version`         | yes      | Semver, tied to bundle version.                                     |
| `role`            | yes      | Always `meta-prompt` for templates in this bundle.                   |
| `audience`        | yes      | One of: `orchestrator`, `worker`, `[orchestrator, worker]`, `human-operator`. |
| `wraps`           | no       | When set, names the template this one composes with (typically `01-worker-session-contract.md`). Enforces composition order. |
| `lens`            | no       | For review-board templates: `peer`, `alignment`, `adversarial`, `product`, `verifier`, `author`. |
| `phase`           | no       | The phase id this template is dispatched in. Used by the generator to pick templates per manifest `model_assignments`. |
| `required_tokens` | yes      | List of `<TOKEN>` forms that must be substituted before dispatch.   |
| `optional_tokens` | no       | List of `<TOKEN?>` forms that may be substituted.                    |
| `depends_on`      | no       | Other bundle files this template expects to be present.             |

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

## Compatibility with source playbook (v1 scope map)

This framework derives from a source LLM-development playbook. Not every
source construct lands in v1. The table below makes the gap explicit.

| Source playbook construct          | v1 status                                          |
|-----------------------------------|----------------------------------------------------|
| Four-phase lifecycle (A / B / C / D) | Shipped (framework.md § Phase state machine)    |
| Three-lens review board            | Shipped (templates `03` / `04` / `05`)             |
| Meta-consolidation to canonical verdict | Shipped (template `06`)                        |
| Fix / Verify loop                  | Shipped (templates `14` / `15`)                     |
| Final-approval gate                | Shipped (template `07`)                             |
| Retrospective                      | Shipped (template `08`)                             |
| Ten-section spec                   | Shipped (template `12`)                             |
| One-revision cap                   | Shipped as a halt circuit breaker (three halts on same deliverable/phase/role/family → escalate). See `playbook.md` § Halt circuit breaker. |
| Spec deviation protocol            | Shipped (template `14` requires deviation declaration with authority citation). |
| Proposal Review pre-phase          | Shipped in v1.1 (template `16`; playbook §13-aligned). |
| Product lens                       | Shipped in v1.1 as an optional Phase B / D reviewer on user-facing deliverables (template `19`; see extension note below). |
| Triage pre-phase variant           | Shipped in v1.1 (template `17`; playbook §12-aligned). |
| Validation / Observation Run       | Shipped in v1.1 (template `18`; playbook §15.3 Validation/Observation Runs aligned). |

**v1.1 extension note.** Source playbook §13.4 scopes the Product lens to
Proposal Review only. v1.1 extends Product as an optional fourth reviewer
on Phase B.1 / B.2 / D.2 when `user_facing: true` in the manifest. This is
a deliberate framework extension, not a port. Rationale: user-facing
regressions surface at code time, not proposal time, and the 3-lens board
does not have a designated user-impact voice. The doctrine decisions
behind this and other v1.1 additions are recorded in
`docs/v1.1-doctrine-decisions.md`.

## Release discipline (v1.3+)

Every bundle-version bump (patch / minor / major) obeys two
mechanical invariants beyond the usual CHANGELOG / ROADMAP stamp:

1. **Schema `manifest_version` enum widening.** The
   `manifest/deliverable-manifest.schema.yaml` `manifest_version`
   enum MUST include the newly-released version string. Without
   this, adopters cannot declare `manifest_version: "X.Y.Z"` in
   their own manifests and any version-gated invariants (e.g., the
   v1.2 adversarial-family provider rule gated on
   `manifest_version >= 1.2.0`) remain dead-letter for the new
   release. `scripts/verify-version-bump.sh` enforces this at
   conformance time: it parses CHANGELOG.md's latest
   `## vX.Y.Z — Released ...` entry and asserts membership in the
   schema enum. v1.2-build-retro #17 recorded the regression this
   prevents (v1.1.1 shipped without widening the enum; the v1.2
   adversarial-invariant was gated on a version adopters couldn't
   stamp).
2. **Release stamp on merge SHA, not pre-merge.** CHANGELOG /
   ROADMAP entries are stamped `TBD` on the working branch and
   rewritten with the real merge SHA in a separate post-merge
   commit. Pre-merge stamping collides under parallel execution
   (playbook § Parallel execution) and produces stale SHAs on the
   branch history.

**Cap amendment policy.** ROADMAP release caps are doctrine, not advisory
defaults. A cap amendment requires a named workstream, framework-level peer
review, and an enforcement mechanism that limits the amendment to that
workstream: a scope-lock pattern, verifier rule, manifest schema constraint, or
equivalent mechanical guard. A cap-amendment PR may carry the proposal and
ROADMAP entry that define the exception, but implementation work that benefits
from the exception MUST wait until that cap-amendment PR has landed on `main`
and the ROADMAP entry has been restamped from `TBD` to the merge SHA. Future
workstreams MUST NOT cite an earlier cap amendment as blanket permission; each
additional exception needs its own named amendment and guard.
The post-merge restamping commit is mechanical-only: it may update only
ROADMAP status/merge-SHA lines and proposal metadata fields explicitly marked
`TBD`; it MUST NOT carry verifier, schema, template, token, script, or payload
changes.

<!-- Provenance: v1.2-build-retro friction #17 (enum widening) + #20 (Phase-completeness silent deferral); v1.3 build plan §Phase 5.4 -->

### Embedded-python ceiling (v1.12.0)

New embedded Python inside a shell heredoc that exceeds roughly 30
lines goes in `scripts/_lib/` as a real module (resolved via the
bundle path, per the `verdict_shape.py` precedent) — not in the
heredoc. Rationale, demonstrated twice in the v1.11.1 boards: heredoc
logic is invisible to shellcheck, untestable in isolation, and gets
COPIED between verifiers where the copies drift independently
(`PROVIDER_EQUIVALENCE` existed three times; the substitute-path copy
missed the normalization fix the direct-path copy received). The three
v1.12.0 extractions (`provider_equivalence.py`, `semver.py`,
`visible_text.py`) carry their own unit fixture
(`examples/lib-primitives-fixture.py`). Existing giant heredocs
migrate opportunistically: each future fix touching one moves the
touched logic to `_lib` in the same deliverable, with the fixture
suite as the equivalence proof — no big-bang rewrites.

**Shared shell/frontmatter helpers (engineering-health).** The same
forward-only rule applies to the shared shell helpers
(`scripts/_lib/common.sh` public names: `llm_dev_anchor` for the
`here`/`bundle` dir anchoring, `llm_dev_die`, `llm_dev_skip`, and
`llm_dev_require_cmd` with the exit-2 skip convention) and the
frontmatter helper
(`scripts/_lib/frontmatter.py`), registered by the
engineering-health workstream (`docs/engineering-health-proposal.md`,
EH-7): NEW scripts use them from day one; existing scripts migrate
ONLY when a deliverable already touches that code region — bulk
migration churns byte-pinned fixture suites for zero behavior gain
and is explicitly forbidden (EH-13).

## Industrialized adopter surface (v1.5.0+)

v1.5.0 ships a canonical adopter-side public interface so any repo
can install, pin, refresh, and auto-detect `llm-dev-framework`
through deterministic paths and a repo-local wrapper. This section
states the surface as doctrine; the bundle-side implementation
lives in `scripts/install-adopter.sh` (installer), `scripts/llm-dev`
(wrapper, copied verbatim into adopters), and
`examples/llm-dev-config.example.yaml` (config example). The
fixture under `examples/install-adopter-fixture.sh` is the
mechanical regression.

**Canonical adopter-side paths (load-bearing; renaming any of
these is a breaking change that requires a major bump).**

- `.llm-dev/config.yaml` — adopter-side framework config. Required
  key: `framework_path` (relative). Optional keys:
  `framework_repo_url`, `framework_ref`, `manifest_dir`. All paths
  in this file MUST be repo-relative; absolute paths are a
  portability defect.
- `.llm-dev/framework` — default adopter-side framework checkout
  (a git submodule pinned to a release ref by the installer).
- `scripts/llm-dev` — repo-local wrapper. Resolves the framework
  checkout from `.llm-dev/config.yaml`. Commands: `doctor`,
  `new <deliverable-id>`, `verify <manifest-path>`,
  `update --to latest|vX.Y.Z|<ref>`, `agents install`.
- AGENTS.md managed block — between the canonical markers
  `<!-- llm-dev-framework:start -->` and
  `<!-- llm-dev-framework:end -->`. Block content is overwritten
  on every `agents install`; surrounding user-custom content is
  preserved. If AGENTS.md already has a preserved
  `<!-- USER CUSTOM -->` / `<!-- /USER CUSTOM -->` section, the managed
  block lives inside that section so the owning generator keeps it;
  reruns move any older llm-dev block from outside the section into it.
  USER CUSTOM markers tolerate leading/trailing whitespace and CRLF
  line endings; canonical llm-dev start/end markers are matched with
  the same tolerance while the emitted block keeps canonical marker
  spelling. Marker examples inside fenced code blocks are ignored, and
  symlinked AGENTS.md files keep the symlink while updating the target.
  Invalid AGENTS.md paths (directories, unreadable or empty symlink
  targets, missing symlink targets, directory symlink targets, and
  non-writable resolved targets) are refused with a diagnostic.

**Agent activation rule (canonical, doctrinal).**

- If `.llm-dev/config.yaml` exists in a repo, an agent should
  activate the framework (run `scripts/llm-dev doctor`, then use
  the wrapper) before planning implementation work.
- If absent, an agent should activate the framework only when the
  user explicitly asks for `llm-dev-framework`, `/llm-dev`, or
  framework installation.
- An agent must never hard-code an absolute framework path; the
  path is resolved from `.llm-dev/config.yaml` (or from the
  wrapper's `LLM_DEV_CONFIG` override). Hard-wired
  maintainer-machine paths are a portability defect and a
  generator-spec invariant violation.

**Backward-compatibility.** The v1.2 manual onboarding flow
(verbatim copy + `tokens.local.md` + `examples/day-one.sh`) remains
supported as a fallback for adopters who do not want a submodule.
Adopters using the manual flow do not gain the `scripts/llm-dev`
wrapper or the managed AGENTS.md block by default; they may opt in
later by running `scripts/install-adopter.sh --force` against an
existing checkout.

<!-- Provenance: v1.5.0 industrialized-adopter-onboarding deliverable; manifest at manifest/industrialized-adopter-onboarding.yaml; spec at docs/specs/industrialized-adopter-onboarding-spec.md -->

## Strict-P3 hardening surface (v1.7.0+)

v1.7.0 closes four connected strict-P3 failure classes that adopters
hit when coordinating real cross-family review waves
(GitHub issues #16, #17, #18). All additions are optional at the
schema level; every v1.0.0–v1.6.2 manifest, dispatch result, lifecycle
receipt, and existing fixture continues to validate unchanged.

### F34 — Dispatch identity split (Issue #18)

Pre-v1.7.0 dispatch intents carried a single
`authoring_session_family` field that overloaded three semantically
distinct identities:

- The **orchestrator session** authoring or selecting dispatch intent.
- The **deliverable author** that actually produced the artifact
  under review.
- The **reviewer/verifier** family (`dispatches[].family`).

When a Claude-authored artifact was routed for adversarial review
through a GPT-family meta-orchestrator session, the legacy proxy
incorrectly classified it as self-review and tripped
[`scripts/verify-family-dispatch.sh`](scripts/verify-family-dispatch.sh)
B8.5 even though no true author/reviewer overlap existed.

v1.7.0 adds three optional top-level intent fields
([`templates/02-phase-dispatch-handoff.md`](templates/02-phase-dispatch-handoff.md)):

- `meta_orchestrator_family` — the session authoring or selecting
  this dispatch intent. MUST NOT be used as a self-review proxy by
  downstream consumers.
- `deliverable_author_family` — the worker family that authored the
  artifact under review (single-author case).
- `deliverable_author_families` — list form for multi-author
  deliverables (M5 fallback chain, fix-author overlap). When set,
  takes precedence; declaring both is permitted.

[`scripts/verify-family-dispatch.sh`](scripts/verify-family-dispatch.sh)
B8.5 (around line 2312) is rewritten: when the new fields are
present, B8.5 hard-fails on reviewer-family overlap with the explicit
author set (advisory_ok=False); when only the legacy proxy is
present, B8.5 stays advisory. The diagnostic names all four
identities so operators can distinguish substrate routing from true
self-review.

The lifecycle receipt schema
([`manifest/lifecycle-receipt-inventory.schema.yaml`](manifest/lifecycle-receipt-inventory.schema.yaml))
adds matching optional receipt fields so the receipt inventory
records the identity split for downstream verification and audit.

### F35 — Shared strict-P3 verdict-shape predicate (Issues #17, #18)

Pre-v1.7.0 the dispatcher and verifier inspected artifact shape
through duplicated inline heuristics (length thresholds, presence
checks). Three call sites
([`scripts/dispatch-family-review.sh`](scripts/dispatch-family-review.sh),
[`scripts/verify-family-dispatch.sh`](scripts/verify-family-dispatch.sh),
[`scripts/verify-lifecycle.sh`](scripts/verify-lifecycle.sh)) made
slightly different decisions, so a wrapper-accepted artifact could
still be rejected by the verifier as frontmatter-mismatch.

v1.7.0 introduces a single shared module at
[`scripts/_lib/verdict_shape.py`](scripts/_lib/verdict_shape.py)
exposing one function:

```python
classify_verdict_shape(text) -> {
    "shape": "verdict_shaped" | "shape_invalid",
    "frontmatter": dict | None,
    "missing": [str, ...],
    "verdict_vocab": "approve" | "request_changes" | "reject" | "concur" | None,
    "reason": str,
}
```

A `verdict_shaped` artifact requires:

1. `---`-bounded YAML frontmatter (leading blank lines tolerated).
2. Frontmatter is a mapping with non-empty `phase`, `role`, `family`,
   `deliverable_id`, and `status` ∈ {`completed`, `approved`}.
3. At least one ATX heading outside the frontmatter.
4. A `## Verdict` heading (case-insensitive on the word "Verdict").
5. The first non-blank line beneath `## Verdict` parses to one of
   {`Approve`, `Request changes`, `Reject`, `Concur`} —
   case-insensitive, trailing punctuation tolerated.

The predicate is imported via the F32 pattern — the bash caller
passes the framework `bundle` path (NOT `repo_root`) and the embedded
Python heredoc inserts `<bundle>/scripts/_lib` into `sys.path`. This
resolves correctly under both the self-test layout and the
`.llm-dev/framework/` adopter layout.

A new `artifact_status: shape_invalid` dispatch-result enum value
signals a predicate rejection distinct from `failed`. The
`--append-receipt` gate refuses to write a strict-P3 receipt for any
artifact that fails the predicate (defense-in-depth even when the
status was somehow flipped back to `completed`).

### F36 — Raw-transcript promotion + Gemini stderr-429 shape-gating (Issues #17, #18)

Two recovery paths layered on the F35 predicate, both in
[`scripts/dispatch-family-review.sh`](scripts/dispatch-family-review.sh)
around the artifact-status decision block:

**Raw-transcript promotion.** When `exit_code == 0` AND the artifact
is missing or shape_invalid AND the raw transcript itself classifies
as `verdict_shaped`, the wrapper atomic-writes raw → artifact and
records provenance:

- `artifact_source: raw_transcript_promoted`
- `raw_transcript_sha256` (computed at promotion time)
- `promoted_artifact_sha256` (computed post-write; equals
  `output_artifact_sha256` unless the artifact is further edited)
- `recovery_caveat` naming the prior failure mode (e.g.,
  `raw_transcript_promoted: artifact was shape_invalid (...)`)

Non-verdict raw content fails closed — the wrapper does NOT
fabricate. This is honest recovery: the bytes on disk after promotion
equal the raw transcript bytes, both hashes are recorded, and the
caveat names the prior failure.

**Gemini stderr-429 shape-gating.** Pre-v1.7.0 the wrapper failed
closed whenever Gemini stderr matched a 429/capacity marker, even
when stdout was verdict-shaped. v1.7.0 records
`gemini_429_caveat: stderr_throttle_warning` and proceeds whenever a
429 marker was detected AND the dispatch ultimately completed with a
verdict-shaped artifact. Empty stdout / non-verdict stdout + 429
stderr still fails — the throttle is only "recoverable" when the
provider gave us usable evidence.

Both provenance sets land on the dispatch-result entry AND the
lifecycle receipt when `--append-receipt` is in use, so downstream
verifiers and adopter retros see honest provenance without consulting
the raw transcript directly.

### F37 — Parallel sibling-slot dispatch attestation (Issue #16)

Pre-v1.7.0 receipts had no way to attest whether the three B.1
reviewers ran as a coordinated parallel wave (the normal case) or
sequentially (a one-slot retry / capacity-constrained workaround).
The strict-P3 lifecycle treated all three receipts identically, so
adopters couldn't distinguish honest parallel evidence from a
sequential "I retried each one" workflow.

v1.7.0 adds two wrapper flags to
[`scripts/dispatch-family-review.sh`](scripts/dispatch-family-review.sh):

- `--dispatch-batch-id <id>` — stable identifier shared by one
  coordinated sibling dispatch wave. The orchestrator passes the same
  id to every sibling dispatch.
- `--allow-sequential <reason>` — explicit operator authorization
  for sequential execution or a one-slot retry. Records
  `sequential_dispatch_caveat: {reason, timestamp}` on the receipt.

[`scripts/verify-lifecycle.sh`](scripts/verify-lifecycle.sh) enforces,
for `manifest_version: "1.7.0"` only, that each strict-P3 sibling
phase with more than one engineering-role receipt satisfies ONE of:

- All receipts share one non-empty `dispatch_batch_id`, OR
- Every receipt carries a non-empty `sequential_dispatch_caveat`.

Sibling phases include the engineering-review phases (B.1, B.2, D.2,
each with peer/alignment/adversarial roles) AND multi-verifier D.5
when more than one family carries `role: verifier`. The rule fires
only when the phase has more than one engineering-role receipt at the
latest round; single-slot phases are never subject to the attestation
check.

Failure is `parallelism-attestation-missing` with a precise diagnostic
naming the offending phase + receipts. Legacy ≤v1.6.2 manifests get
an informational note at most; no existing fixture or adopter
inventory regresses.

**SUPERSEDED BY V2-I246 (#246).** Two statements above were true of
v1.7.0 and are no longer true of the shipped tree.

*First*, the gate is no longer version-pinned. `manifest_version ==
"1.7.0"` covered exactly one of the nineteen versions the schema enum
admits (and none of the 2.x deliverable manifests), so the intended
fail-closed rule almost never fired. It now applies to **every supported
manifest version at or above 1.7.0**.

*Second*, wrapper-owned fan-out is no longer deferred. It ships as
[`scripts/dispatch-wave.sh`](scripts/dispatch-wave.sh), the parent-owned
wave operation: `seal` records a per-seat intent digest over raw file
bytes before any provider call; `preflight` validates every child and
refuses the ENTIRE wave (exit 64) before any dispatch child, provider
binary or wrapper capability probe; `launch` starts every eligible seat
before awaiting any; `finalize` authors one closed, hash-bound ledger
that [`scripts/verify-dispatch-wave.sh`](scripts/verify-dispatch-wave.sh)
adjudicates.

**A shared batch id was never proof of coordination, and the receipt
inventory could not prove it.** Two things follow. The auto-derived id
`auto-<deliverable>-<phase>-round-<n>` was byte-identical across separate
sequential invocations, so two independent runs collided on one id and
satisfied this attestation — fixed in PR #259 by a per-invocation nonce.
And even a genuine shared id proves only grouping, never overlap.

**Launch-all-before-await cannot be proven from parent timestamps at
all.** A parent may launch A, begin polling A while A is in flight, then
launch B before A ends, and record truthful launch stamps, a complete
launch order, and a later await stamp. Every timestamp comparison passes
on a parent that awaited early. So the property is enforced by CONTROL
FLOW: each child blocks on a release barrier the parent opens only after
the last fork, so an early-awaiting parent cannot terminate.

**But the barrier record is ATTESTED, not independently witnessed, and
this distinction is load-bearing.** `launch_barrier.enforced` and
`children_blocked_before_release` are authored by the same process that
decides when to fork, await and release, and neither is bound into a
child receipt. A non-conforming parent can write N barrier markers,
declare `enforced: true`, and supply receipt-backed overlapping windows;
the verifier cannot distinguish that from the shipped launcher. So the
barrier makes a CONFORMING launcher unable to get the ordering wrong by
accident — an early-awaiting parent genuinely deadlocks, which the
fixture proves — while a dishonest ledger can still assert it.

Therefore the two halves of a `concurrent` claim carry different
strengths, and
[`scripts/verify-dispatch-wave.sh`](scripts/verify-dispatch-wave.sh)
prints them separately:

- **overlap is PROVEN** — receipt-bound, one-to-one, per-field against
  independently written receipts;
- **launch-all-before-await is ATTESTED** — parent-authored, not
  independently witnessed. Same trust class as the
  fabricate-both-artifacts residual #259 already documented.

Closing that gap needs a SECOND WRITER: each child binding its own
barrier observation into its wrapper-written receipt. That is queued and
is NOT implemented.

Seven terminal dispositions stay mutually exclusive — `concurrent`,
`authorized-sequential`, `one-seat-retry`, `partial`, `preflight-failed`,
`parent-interrupted`, `legacy-unknown`. Only the first may support a
concurrency claim. Historical waves stay readable and are labeled
unattested under a closed, content-hash-bound pin; nothing is
retro-certified.

### `--explain-recovery` recovery diagnostics

[`scripts/verify-lifecycle.sh`](scripts/verify-lifecycle.sh) (and
[`scripts/llm-dev`](scripts/llm-dev) `verify-lifecycle`) gain a
diagnostic-only `--explain-recovery` flag that classifies each
strict-P3 failure into one of eight recovery classes plus a
next-action hint:

| Recovery class | Next action |
|---|---|
| `missing-receipt` | Re-dispatch the missing (phase, role, family) tuple via `dispatch-family-review.sh --append-receipt`. |
| `failed-dispatch-raw-verdict-candidate-available` | Inspect raw transcript; if verdict-shaped, re-run the dispatch — F36 will promote raw → artifact. If raw is non-verdict, fix the prompt and re-dispatch. |
| `receipt-present-artifact-frontmatter-invalid` | Re-dispatch to regenerate the artifact with correct frontmatter, or correct in place and update `output_artifact_sha256`. |
| `stderr-throttle-valid-artifact` | Recoverable throttle: no action required; review the `stderr_throttle_warning` caveat for transparency. |
| `artifact-summary-stub` | Fix the worker output to match Template 02 § GPT/Gemini output contracts and re-dispatch. |
| `true-no-evidence` | Investigate — the strict-P3 path has no recorded evidence. Likely manifest or inventory misconfiguration. |
| `dispatch-attestation-failed` | Run `verify-family-dispatch.sh --require-complete` for the precise diagnostic; re-dispatch if hashes mismatch. |
| `parallelism-attestation-missing` | Coordinate the sibling-slot wave with `--dispatch-batch-id <id>` on every sibling, OR authorize sequential execution with `--allow-sequential <reason>`. |

The flag does not mutate artifacts, receipts, or dispatch results.
Exit code is unaffected (still 0 on pass, non-zero on any unresolved
problems).

### Honesty preserved

v1.7.0 does NOT weaken any strict-P3 invariant:

- Provider diversity, hash binding, transcript binding, and
  author-family exclusion remain enforced.
- `codex` and `gpt` are still distinct families but the same OpenAI
  vendor for cross-provider adversarial diversity (ADR 0007 §4
  unchanged).
- Raw-transcript promotion is honest recovery, not fabrication —
  bytes match, both hashes are recorded, the caveat names the prior
  failure.
- Local receipts remain consistency-bound (sha256 ties execution to
  bytes); HMAC / signed attestation is still future work — adopters
  should not market local-only receipts as tamper-proof.

<!-- Provenance: v1.7.0 strict-P3 hardening (Issues #16, #17, #18); handoff at docs/handoffs/2026-05-21-v1.7-strict-p3-hardening-orchestrator-prompt.md; CHANGELOG v1.7.0 section -->

## Adopter-path & evidence integrity surface (v1.7.1+)

v1.7.1 hardens five operator-experience gaps in the v1.7.0 strict-P3
path. None of the v1.7.0 invariants change; v1.7.1 adds defenses
around them so an adopter operating from inside a
`<adopter>/.llm-dev/framework` install layout cannot accidentally
write artifacts under the submodule, cannot smuggle hygiene fixes
through receipt-pinned bytes, and cannot learn the strict-P3 hard-
required phase contract by failing live.

**Adopter-root realpath containment.** Every dispatcher output path
(`--artifact-path`, `--result-file`) is now realpath-contained inside
the adopter repo before the existing F19/F23 rb_lexical canonicalization
runs. In adopter mode (`adopter_root != framework_root`), paths whose
realpath lies under the framework checkout are rejected as
"adopter-owned deliverable cannot write under framework submodule".
In self-test mode (`adopter_root == framework_root`), the framework-
submodule rejection is a no-op so every existing in-framework
fixture continues to pass. Symlink escapes are rejected after
`Path.resolve(strict=False)` traverses the parents. The diagnostic
shape is a 6-line operator-facing block: resolved adopter root,
resolved framework root (only if different), offending path as
provided, offending after realpath, expected containment root,
source (manifest field or CLI flag). The single source of truth is
[`scripts/_lib/adopter_root.py`](scripts/_lib/adopter_root.py);
bash callers invoke it via the F32 heredoc pattern (`sys.path.insert(0,
str(Path(bundle) / "scripts" / "_lib"))`).

**Gemini workspace cwd anchored at adopter root.** Gemini external-
CLI dispatches now run with cwd pinned to `$repo_root` so the
prompt body's tool-use blocks anchor in the adopter repo rather
than wherever the operator launched the wrapper. The v1.7.0
verdict-shape predicate ([`scripts/_lib/verdict_shape.py`](scripts/_lib/verdict_shape.py))
and stderr-429 caveat (F36) are unchanged; workspace correctness is
an additional precondition layered on top of artifact shape, not a
replacement for it.

**Receipt-safe artifact hygiene policy.** Receipt-pinned artifact
bytes are immutable evidence. Once
[`manifest/lifecycle-receipt-inventory.schema.yaml`](manifest/lifecycle-receipt-inventory.schema.yaml)
binds an `output_artifact_sha256` to an `output_artifact_path`,
the orchestrator MUST NOT silently auto-format or whitespace-fix
those bytes. When the bytes fail a hygiene gate (trailing whitespace,
final-newline, mixed line endings), the orchestrator chooses one of:

1. **Preserve + exempt.** Add a single entry to the manifest's new
   `hygiene_exemptions[]` field naming exactly one
   `artifact_path`, exactly one `artifact_sha256`, the exact
   `receipt_path_or_item_id` that pinned it, the
   `gate_rule` being bypassed (closed enum:
   `trailing-whitespace` | `final-newline` | `mixed-eol`), the
   `reason`, and a `final_approval_disposition` describing how D.6
   will handle the carry. Globs, directories, and rule wildcards
   are rejected.
2. **Redispatch.** Re-run the dispatcher to generate fresh bytes
   and a fresh receipt. The old receipt becomes historical evidence
   debt unless explicitly superseded.
3. **Supersede.** Record a later canonical artifact that
   substantively replaces the old one; PROVENANCE.md
   §"Hygiene-exemption audit trail" describes the supersession
   contract.

Mechanical enforcement lives in
[`scripts/verify-hygiene-exemptions.sh`](scripts/verify-hygiene-exemptions.sh).
The script recomputes each exemption's sha256, asserts the named
receipt exists, asserts the receipt's `output_artifact_sha256`
matches the exemption's `artifact_sha256`, and rejects broad or
hash-mismatched entries. Changing a receipt-pinned artifact after
receipt creation invalidates the receipt unless a new receipt is
generated from the changed bytes.

**Strict-P3 hard-required phase clarity.** Three strict-P3 phases
are hard-required for receipt-bound proof and v1.7.1 makes them
visible in docs and diagnostics:

- **B.1 — spec-review family.** At least one `peer` /
  `alignment` / `adversarial` engineering role under
  `phase: B.1` in `model_assignments`.
- **D.2 — code-review family.** Same engineering roles under
  `phase: D.2`.
- **D.5 — verifier role.** At least one family with
  `role: verifier` under `phase: D.5`.

B.3 and D.3 consolidation absence is permitted only when
`consolidation_mode: fast-path` is declared (orchestrator
consolidates directly on unanimous rounds; see the consolidation
fast-path subsection in [`playbook.md`](playbook.md)). D.6 is the
final-approval gate and is required before merge but is NOT a
substitute for family-dispatch or verifier evidence — D.6 alone
cannot collapse to `strict_p3_review_complete`.

For `manifest_version: "1.7.1"`,
[`scripts/verify-lifecycle.sh`](scripts/verify-lifecycle.sh)
emits per-phase named diagnostics that explicitly say which phase is
missing and which receipt category satisfies it. For
`manifest_version < "1.7.1"`, the v1.7.0 collapsed message is
preserved exactly so every existing fixture exit code and stderr
match string holds.

**Staging + path verifier.** New
[`scripts/verify-staging.sh`](scripts/verify-staging.sh) (also
`scripts/llm-dev verify-staging`) inspects git index + working tree
state against expected paths, forbidden paths, untracked review
artifacts inside the framework submodule, and submodule branch
agreement BEFORE commit and before D.6 final approval. The default
forbid list auto-includes the framework submodule path when the
install layout is `<adopter>/.llm-dev/framework`, so adopter
lifecycles cannot accidentally stage artifacts under the submodule.
Optional flags: `--expect`, `--forbid`, `--forbid-unstaged`,
`--summary-untracked`, `--allow-submodule-untracked`,
`--branch-check`, `--max-untracked`.

**What v1.7.1 does NOT do.** Receipt schema unchanged (receipts
remain immutable). v1.7.0 strict-P3 invariants — F34 dispatch
identity split, F35 shared verdict-shape predicate, F36 raw-
transcript promotion + Gemini stderr-429 shape-gating, F37 parallel
sibling-slot attestation — preserved verbatim. Provider-limited
fallback lifecycle mode (Issue #10) deferred to v1.8.0; broader #10
and #11 backlog (provider-limited fallback semantics, cross-repo
dependency probes, merge-authority action grammar, full review-
family chain-depth reporting, adversarial fresh-surface prompt,
closeout-proof deliverable type, gate-only invariant metadata,
convergence metrics, full historical receipt-gap replay /
disposition workflow, self-contradicting grep-gate linter)
intentionally out of scope per the v1.7.1 handoff.

<!-- Provenance: v1.7.1 adopter path + evidence integrity hardening (Issues #10, #11); handoff at docs/handoffs/2026-05-21-v1.7.1-adopter-path-evidence-integrity-orchestrator-prompt.md; CHANGELOG v1.7.1 section -->

### F38 — Provider-limited fallback lifecycle mode (v1.8.0, Issue #10)

v1.8.0 formalizes **provider-limited fallback** as a first-class
lifecycle outcome distinct from strict-P3 certification. The motivation
is FW-DEFICIENCY-001: codex-exec and other dispatches were
harness-blocked across ten consecutive adopter lifecycles, forcing
nominal Codex/Gemini seats to fall back to Claude-family reviewers
while the tooling could not represent that state honestly. The result
was either misleading "strict-P3 complete" closure language or
unprincipled retro narratives. v1.8.0 closes that gap.

**Distinct non-certified lifecycle outcomes (v1.8.0+).** A deliverable
ends in exactly one of these states:

1. **strict-P3 certified** — `verify-lifecycle.sh --mode strict-p3`
   exits 0; every required (phase, role, family) tuple has a canonical
   strict-P3 receipt with hash-bound evidence and a verified dispatch
   bundle. The original P3 guarantees from v1.0.0 forward.
2. **provider-limited fallback complete** — `verify-lifecycle.sh --mode
   provider-limited-fallback` exits 0 with
   `status=provider_limited_fallback_complete`. Every strict-P3 gap is
   discharged by a matching `harness_blocked_families[]` /
   `harness_blocked_providers[]` entry with hash-bound evidence AND a
   covering `provider_limited_fallback` receipt; the manifest declares
   `provider_limited_review_exception` with explicit non-certification.
3. **operator-judged fallback complete** — same as (2) except at least
   one covering receipt is `operator_judged: true` (recording explicit
   maintainer judgment when no dispatched-CLI evidence could be
   produced). The covering receipt's `fallback_disclosure` block names
   the operator identity, the judgment scope, and a
   `re_adjudication_ref` pointing at a queued rerun item.
4. **mechanical stub only** — a (phase, role) tuple has only a
   `mechanical_stub` receipt with no substantive companion. Always
   fails fallback completion; mechanical stubs document that a wrapper
   ran but produced no review evidence.
5. **incomplete / not certified** — any other state. The verifier's new
   recovery classes (`blocked-family-evidence-missing`,
   `fallback-receipt-missing`, `re-adjudication-missing`,
   `mechanical-stub-only`, `provider-limited-fallback-incomplete`) plus
   the eight v1.7.0 classes give precise next-action diagnostics under
   `--explain-recovery`. A covering receipt's
   `fallback_disclosure.blocked_family_ref` MUST name the missing
   family or its provider; mismatches surface as
   `fallback-disclosure-family-mismatch` mapped to
   `fallback-receipt-missing` (post-PR soundness fix 2026-05-21).

**Manifest surface (v1.8.0+).** Adopters opt into fallback mode by
setting `fallback_evidence_mode: provider_limited_fallback` (or
`operator_judged` / `mechanical_stub_only`) and declaring:

- `harness_blocked_families[]` — each entry names family + provider +
  affected_phases + blockage_category +
  blockage_evidence_path/sha256 + first_observed +
  re_adjudication_owner; mechanical consumers verify the evidence
  file exists and the sha256 matches.
- `harness_blocked_providers[]` — provider-scoped variant when
  family-scoped declaration is too narrow.
- `provider_limited_review_exception` — richer sibling of the legacy
  v1.5.1 `p3_exception` block; names scope, strict-P3 roles
  unsatisfied, fallback roles used, evidence_type, an explicit
  `strict_p3_certified: false`, authorization_ref, and caveat_text.
  Mutually exclusive with `p3_exception` on a single manifest.
- `re_adjudication_queue[]` — judgment-bearing fallback artifacts
  queued for rerun when blockage clears. Each entry carries id,
  artifact_under_judgment, blocked_family_ref, reason, rerun_trigger,
  owner, priority, expected_rerun_command, and status
  (`pending|ready|rerun-dispatched|superseded|accepted-debt|closed`);
  closures require an explicit reason; superseded items require a
  back-reference to the superseding evidence.

The legacy v1.5.1 `p3_exception` block remains valid for adopters who
only need the lightweight warning-only authorization. The two blocks
are mutually exclusive on a single manifest (schema `allOf` guard).

**Receipt surface (v1.8.0+).** Lifecycle receipt inventory
`schema_version: 2` adds two optional booleans (`operator_judged`,
`mechanical_stub`) and an optional `fallback_disclosure` block on
non-canonical receipts. Each receipt belongs to exactly one of four
categories — canonical / provider_limited_fallback / operator_judged /
mechanical_stub — derived from the boolean flags (XOR enforced by the
verifier). Every non-canonical receipt MUST cite blocked_family_ref +
blocked_evidence_path + blocked_evidence_sha256;
operator_judged receipts additionally cite operator_identity,
judgment_scope, and re_adjudication_ref. Pre-v1.8.0 receipts on
`schema_version: 1` inventories validate unchanged.

**Tooling surface (v1.8.0+).**

- `scripts/verify-lifecycle.sh --mode provider-limited-fallback` —
  honest fallback verifier; mutually exclusive with `--allow-warn`;
  emits `provider_limited_fallback_complete` or
  `operator_judged_fallback_complete` on clean discharge.
- `scripts/verify-re-adjudication.sh <manifest>` — queue invariants
  validator; wired into `scripts/verify-all.sh`.
- `scripts/llm-dev verify-lifecycle --mode provider-limited-fallback` —
  adopter wrapper.
- `scripts/llm-dev re-adjudication list|verify <manifest>` —
  table-render + delegated queue verifier.

**Strict-P3 boundary preserved.** Same-provider variants remain
same-provider; cross-provider diversity claims still require distinct
provider equivalence classes (`framework.md` § P3 + ADR 0007 §4).
Provider-limited fallback receipts NEVER count as strict-P3 evidence;
the verifier's `--mode strict-p3` rejects any manifest whose
`fallback_evidence_mode != strict_p3`. D.6 closure language (Template
07) MUST choose exactly one certification statement and may not
combine strict-P3 with fallback.

**v1.5.1 fallback frontmatter doctrine preserved.** Templates 03 / 04
/ 05 / 06 / 15 / 24 retain their canonical `provider_limited_fallback:
true` frontmatter and warning-only banner (v1.5.0 + v1.5.1). v1.8.0
extends the lifecycle-level mode (manifest + receipts + verifier
exit + D.6 certification statement) WITHOUT changing the per-artifact
disclosure pattern those templates already establish.

<!-- Provenance: v1.8.0 provider-limited fallback lifecycle mode (Issue #10 P0 cluster, first bullet); handoff at docs/handoffs/2026-05-21-v1.8-provider-limited-fallback-orchestrator-prompt.md; CHANGELOG v1.8.0 section; spec at docs/specs/v1.8-provider-limited-fallback-spec.md -->

### F39 — Adopter-retro backlog hardening (v1.9.0, Issues #10 + #11)

v1.9.0 turns the remaining adopter-retro issue backlog into explicit
manifest and verifier surfaces. The goal is not to close historical
debt by prose; it is to make the next lifecycle halt or disclose at
the point where the risk enters.

**Cross-repo dependency probes.** A manifest that depends on sibling or
external repo behavior MAY declare `cross_repo_dependencies[]`. Each
entry records the checkout path, remote URL, branch/SHA, PR state,
readiness (`type-only` vs `behavior-ready`), supersession risk, and
expected exported symbols. `scripts/verify-cross-repo-dependencies.sh`
halts open, closed-unmerged, superseded, high-risk, or type-only
dependencies unless `waiver_ref` is explicit.

**Merge authority grammar.** `merge_authority.mode` distinguishes
`recommendation_only`, `operator_spot_check`, and
`explicit_action_grant`. The first two carry no release authority. The
explicit grant must use the exact phrase
`yes, mark PR #N ready and merge via merge commit`, backed by
`authority_grant_ref`; `scripts/verify-merge-authority.sh` enforces the
grammar.

**Historical receipt gaps.** `historical_receipt_gaps[]` records
pre-receipt-era evidence debt without pretending strict-P3 is green.
Every item must state `strict_p3_certified: false` and choose one
disposition: `replay-required` with a replay command, `superseded`
with superseding evidence, or `accepted-non-blocking-debt` with a
closure reason.

**Verifier-command generation and grep-gate linting.**
`scripts/emit-strict-p3-commands.sh` emits the canonical final
verification block (`verify-family-dispatch`, `verify-lifecycle
--mode strict-p3`, `verify-d6-gate`) from manifest fields.
`scripts/verify-grep-gates.sh` rejects negative grep / rg gates that
scan narrative artifact roots, the self-matching failure pattern
observed in adopter lifecycles.

**v1.9 metadata verification.** `deliverable_type: closeout-proof`,
`gate_only_invariants[]`, and `convergence_metrics[]` make
proof/reconciliation slices, gate-only claims, and repeated finding
clusters visible in the manifest and retrospective. Mechanical
enforcement lives in `scripts/verify-v1-9-metadata.sh`: closeout-proof
deliverables need proof, zero-product-code, and live-doc reconciliation
gates; gate-only invariant IDs must be anchored in D.6 gate rows;
multi-family convergence counts must name the participating families.

**Fresh adversarial attack surfaces.** Template 05 now requires
adversarial reviewers to derive fresh attack surfaces from the current
spec, trust boundary, and touched paths before reading prior findings.
This prevents prior-review fixation from replacing current surface
analysis.

<!-- Provenance: v1.9.0 adopter-retro backlog hardening (Issues #10 + #11); CHANGELOG v1.9.0 released section -->

### F40 — Provider-limited fallback verifier repair + dispatch hash-binding (v1.9.3, Issue #28, supersedes v1.9.1 PR #31)

v1.9.3 delivers the full repair of the v1.8.0 provider-limited fallback
verification path. v1.9.1 (PR #31) introduced the receipt-category
routing rule but shipped with two adopter-review findings (P1: fallback
hash-binding gap; P2: `verify-all.sh` coverage gap) that the v1.9.1 D.5
verifier missed. v1.9.1's D.6 certification was withdrawn; v1.9.3
supersedes it.

**Receipt-category routing rule** (carried from v1.9.1, unchanged):

- **Strict-P3 candidate receipts** (`strict_p3_candidate: true`) go to
  `verify-family-dispatch.sh --require-complete`. The strict external-CLI
  attestation surface is unchanged.
- **Provider-limited fallback** (`provider_limited_fallback: true`) and
  **operator-judged** (`operator_judged: true`) receipts take an
  in-process fallback provenance check that validates `dispatch_method`
  consistency between the dispatch-intent and dispatch-result YAMLs.
  An `external-cli → no-CLI` transition without a `fallback_reason` fails
  with `fallback-intent-mismatch-no-reason`. Unrecognized
  `dispatch_method` values fail with `fallback-dispatch-method-unrecognized`.
- **Mechanical-stub** receipts take no dispatch attestation path.

**Fallback dispatch hash-binding (v1.9.3 P1 fix).** The fallback branch
now binds the receipt to its matched dispatch-result entry via the same
cross-checks the strict branch already runs at `:1438-1462`:

- Status must be in `{completed, provider-limited-fallback-complete,
  operator-judged-fallback-complete}` (`dispatch-entry-not-found` if not).
- `receipt.prompt_sha256` must agree with `entry.prompt_sha256`
  (`dispatch-prompt-hash-mismatch` if not).
- `receipt.output_artifact_sha256` must agree with `entry.artifact_sha256`
  (`dispatch-artifact-hash-mismatch` if not).
- `receipt.output_artifact_path` basename must agree with
  `entry.artifact_path` basename (`dispatch-artifact-path-mismatch` if not).

Reuses existing diagnostics (no new names per v1.9.1 D.2 F5). All hash
comparisons go through `normalize_sha`, so the v1.7.1+ YAML int-parse
bypass guard continues to apply uniformly. The check fires on both the
expected per-receipt loop AND the covering-receipt loop; the covering
loop's binding is gated on `not --skip-dispatch-verification` so v1.8
fixtures (which intentionally use a shared dispatch-result file with
divergent operator-judged artifact paths under the fixture-only
`LLM_DEV_TEST_FIXTURE=1` env guard) continue to pass.

**`verify-all.sh` coverage (v1.9.3 P2 fix).** A new
`v1_9x_fallback_fixtures` loop exercises the v1.9.1 positive case + 4
v1.9.1 negatives + 1 v1.9.3 negative end-to-end **without**
`--skip-dispatch-verification`. Closes the silent regression class that
hid P1 in v1.9.1: the v1.9.1 retro item #1 explicitly named this
coverage gap as v(N+1) work, and the slice shipped without closing it.
Any future degradation of the fallback dispatch-method / binding /
provenance branch surfaces here on every `verify-all` run.

**New negative fixture**
(`examples/v1_8-fallback-fixtures/manifest-v18-fallback-dispatch-artifact-mismatch.yaml`)
pins the P1 regression: the D.5 verifier dispatch-result records
`artifact_sha256: deadbeef…` and `artifact_path:
artifacts/not-the-receipt-artifact.md` while the receipt continues to
reference the real artifact. Pre-v1.9.3 the bundle silently passed;
v1.9.3 rejects it with both hash and path mismatch diagnostics.

**Preserved invariants** (all carried from v1.9.1; v1.9.3 strengthens
none, weakens none): `verify-family-dispatch.sh` unchanged (G-scope-1).
Mechanical stubs never satisfy completion alone. Receipt 4-way XOR
remains the first line of defense. `fallback_evidence_mode` cross-mode
guard remains. `--allow-warn` remains incompatible with `--mode
provider-limited-fallback`. Gemini raw-stdout canonical check still
only fires for real Gemini `external-cli` receipts.

**Lesson encoded into the framework** (v1.9.3 retro item):
when a slice introduces a new verifier branch that bypasses an existing
check, the slice's D.6 gate prerequisites MUST include a positive AND a
negative regression test for the bypassed surface — wired into
`verify-all.sh` so future bundle conformance catches any drift. v1.9.1's
D.6 prerequisites validated only the slice-defined gate commands (which
all routed through `--skip-dispatch-verification`), not the surface the
slice was supposed to protect; v1.9.3's gate prerequisites name the
`v1_9x_fallback_fixtures` loop directly.

<!-- Provenance: v1.9.3 fallback verifier repair + hash-binding (Issue #28, supersedes v1.9.1 PR #31); CHANGELOG v1.9.3 section -->

### F41 — Dispatch-entry lookup helper (v1.9.4, closes v1.9.3 D.2 F3-PEER + F2-ADV)

v1.9.4 lands the v1.9.3 retro's primary v(N+1) recommendation: a shared
`_match_dispatch_entry` helper inside the embedded Python of
`scripts/verify-lifecycle.sh` that the strict, expected-fallback, and
covering-fallback dispatch-result entry lookup sites all delegate to.
Pre-v1.9.4 the three sites duplicated tier logic with subtle
asymmetries (the expected-fallback path lacked the legacy-prefix tier
that the covering-fallback path used; the v1.9.3 D.2 codex peer
F3-PEER finding), and all three sites used first-match-wins inside the
`(family, role)`-only tier (the v1.9.3 D.2 codex adversarial F2-ADV
finding — vector (c) "extra-entry-precedence: ordering-dependent
silent acceptance").

**Helper API.** `_match_dispatch_entry(result_entries, *, family, role,
run_id, dispatch_id=None, capture_id=None, accepted_statuses,
receipt_prompt_sha=, receipt_artifact_sha=, receipt_artifact_path=,
allow_legacy_prefix=, allow_family_role_fallback=)`. Lookup tier order:
`exact capture_id → exact dispatch_id → (optional) legacy_prefix
(longest wins) → (optional) family_role`. Missing `capture_id` is
legacy-compatible and falls back to the pre-v1.10.1 `run_id` /
`dispatch_id` matching behavior. Status filtering happens inside the
helper via `accepted_statuses`. When a tier yields multiple
candidates, the helper scores each by how many of `prompt_sha256` /
`artifact_sha256` / `artifact_path basename` agree with the receipt
side and selects the highest-scoring entry; when the max score is 0
(multiple candidates, none hash-match), the helper returns None with
`ambiguous=True` and the caller emits the existing
`dispatch-entry-not-found` diagnostic (no new diagnostic names —
v1.9.1 D.2 F5 invariant preserved).

**Caller settings.**

| Call site | accepted_statuses | allow_legacy_prefix | allow_family_role_fallback |
|---|---|---|---|
| Strict entry-binding | `{"completed"}` | True | False |
| Expected fallback    | `FALLBACK_STATUSES` (3-element frozenset) | True | True |
| Covering fallback    | `FALLBACK_STATUSES` (3-element frozenset) | True | True |

**Fixtures (3 new, wired into `v1_9x_fallback_fixtures` loop).**

1. `manifest-v18-fallback-lookup-wrong-first-correct-second.yaml`
   (POSITIVE) — D.5 verifier dispatch result has two same-`(family,
   role, dispatch_id)` entries: first wrong, second matches receipt.
   Pre-v1.9.4 picks first → fires `dispatch-artifact-hash-mismatch`;
   post-v1.9.4 picks second (score 3 > score 1) → PASS.
2. `manifest-v18-fallback-lookup-no-match-ambiguous.yaml` (NEGATIVE) —
   same shape but neither entry hash-matches; helper refuses to
   choose; FAIL with `dispatch-entry-not-found ... multiple entries...
   none hash-match`.
3. `manifest-v18-fallback-lookup-covering-wrong-first.yaml`
   (POSITIVE) — same shape on the B.1 adversarial slot, exercising
   the same helper on a different `(phase, role)` covering receipt.

**Tier-terminal-on-structural-match (PR #35 round-2 closure).** Post-
adopter-review of the v1.9.4 PR, a reviewer surfaced a soundness
bypass: an exact-id dispatch entry with `status: failed` silently fell
through to the family/role tier, where an unrelated `completed` entry
could back the receipt. The round-2 fix introduces a `_tier_resolve`
helper that collects structural matches FIRST (regardless of status)
and treats any tier with structural matches as terminal — status
filter applies inside the fired tier; status-rejected structural
matches return None with `rejected_status_first` populated; the caller
emits the v1.9.3-style `dispatch-entry-not-found: entry status=X not
in recognized completion set` diagnostic. **No fallthrough on
all-rejected.** Regression fixture
`manifest-v18-fallback-lookup-exact-failed-loose-completed.yaml`
pins the closure; gate prerequisite `G-test-8` and regression guard
`RG-pr35-p1-tier-terminal` enforce mechanically.

**Preserved invariants.** All v1.9.3 hash-binding semantics carry
forward unchanged. `scripts/verify-family-dispatch.sh` remains
untouched (G-scope-1). Strict-P3 stays strict. The v1.9.1 D.2 F5 "no
new diagnostic names" invariant holds.

**Lessons encoded into the framework.**

1. When the same lookup logic must hold in N sites, centralize before
   N=4. v1.9.3 stopped at N=3 with three slightly-asymmetric copies;
   the asymmetry was structural (the expected-fallback path was
   missing the legacy_prefix tier), and only the v1.9.3 D.2 codex
   peer caught it because adopter-shape fixtures didn't exercise the
   divergence. Future slices that add a fourth dispatch-result-entry
   call site MUST use the helper; the v1.9.4 gate prerequisite
   `G-cardinality-2` pins exactly three "v1.9.4 lookup-helper call"
   sentinels so any new call site fails bundle conformance until it
   joins the helper.
2. **(v1.9.4 PR #35 reviewer P1)** When a refactor moves an existing
   check from one position to another in the pipeline (here: status
   filter moved from "after lookup" in v1.9.3 to "inside tier loop"
   in v1.9.4 first cut), the adversarial matrix MUST include vectors
   that exercise the pipeline-position interaction. Specifically:
   for any per-tier filter, probe "filter rejects this entry; is
   there a looser tier that would silently cover via an unrelated
   entry?" The reviewer's vector ("exact-id status-rejected +
   looser-tier completed cover") fell outside v1.9.4 D.2's 7
   mandatory vectors and 3 additional probes. v1.9.5+ D.2 adversarial
   prompts must explicitly probe this vector class.

**Scope split.** The orchestrator prompt for v1.9.4 listed a secondary
candidate (framework-slice self-receipting convention) but
intentionally encoded a split rule that triggers when the secondary
work needs new lifecycle statuses, broad template rewrites, or
honest-dogfood infeasibility. All three criteria applied for v1.9.4:
self-receipting is deferred to v1.9.5 via
[docs/handoffs/2026-05-23-v1-9-5-framework-slice-self-receipting-orchestrator-prompt.md](docs/handoffs/2026-05-23-v1-9-5-framework-slice-self-receipting-orchestrator-prompt.md).

<!-- Provenance: v1.9.4 dispatch-entry lookup helper (closes v1.9.3 D.2 F3-PEER + F2-ADV); CHANGELOG v1.9.4 section -->

### v1.9.5 — Framework-slice self-receipting (schema v3 additive)

The lifecycle-receipt-inventory schema bumps to **v3** (additive
on the inventory shape; v1 / v2 inventories validate unchanged).
v3 adds a top-level array `orchestrator_artifacts[]` that hash-
binds orchestrator-authored D.3 / D.4 / D.6 decision artifacts
(canonical-consolidator / fix-author / final-approval roles) to
declared sha256 values. **`orchestrator_artifacts[]` is REQUIRED on
v3 inventories** (PR #36 round-2 P1 closure, 2026-05-23) — the
field's presence is the convention's load-bearing signal. A v3
inventory without it would be a category error and is rejected at
both the schema layer (via the `allOf` block's v3 branch) and the
verifier layer (via diagnostic
`orchestrator-artifact-required-under-v3`). Adopters who do NOT
want the self-receipting convention stay on `schema_version: 2`. Framework slices that produce honest D.3 /
D.4 / D.6 artifacts can now declare
`lifecycle_receipt_inventory_path` at a v3 inventory and have
`scripts/verify-lifecycle.sh --mode provider-limited-fallback`
discharge `review_pending` via the new
`_validate_orchestrator_artifact` code path. Receipts side is
unchanged: the closed `B.1 / B.2 / D.2 / D.5` phase enum, the 4-way
XOR over canonical / fallback / operator_judged / mechanical_stub,
and strict-P3 semantics all carry forward.

**Strict-P3 invariant preserved.** Orchestrator artifacts NEVER
discharge a missing receipt tuple and NEVER certify strict-P3 (the
defensive `counts_toward_strict_p3: false` constant hard-fails on
`true` regardless of mode with
`orchestrator-artifact-strict-p3-claim-rejected`). The receipts side
remains the sole basis for strict-P3 closure; orchestrator artifacts
are a `provider_limited_fallback`-mode discharge mechanism only.

**Same-family dogfood discipline.** When a framework slice's D.5
verifier family overlaps the orchestrator's author family (the
common dogfood case), the verifier enforces a re-adjudication rule:
`orchestrator_artifacts[]` items at phase D.3 / D.6 MUST declare a
`re_adjudication_ref` that resolves in
`manifest.re_adjudication_queue[]` (missing →
`orchestrator-artifact-re-adjudication-missing`). This makes the
honest cross-family rerun a first-class queue item rather than a
prose disclaimer.

See
[docs/specs/v1.9.5-framework-slice-self-receipting-spec.md](docs/specs/v1.9.5-framework-slice-self-receipting-spec.md)
for the convention, the v1.9.5 amendment block in
[docs/specs/v1.8-provider-limited-fallback-spec.md](docs/specs/v1.8-provider-limited-fallback-spec.md)
for the schema rationale, and
[examples/v1_9_5-self-receipting-fixtures/](examples/v1_9_5-self-receipting-fixtures/)
for the eleven fixtures exercising all five acceptance criteria, plus
the defensive constant and the PR #36 P1 round-2 v3-bypass closure
fixtures (all eleven run end-to-end in `scripts/verify-all.sh`
without `--skip-dispatch-verification`).

<!-- Provenance: v1.9.5 framework-slice self-receipting convention; CHANGELOG v1.9.5 section -->

### v1.10.1 — Redispatch evidence repair (Issue #61)

Redispatch is additive evidence, not an overwrite. New wrapper
executions generate a per-execution `capture_id` before prompt capture
and use that id for `.prompts/<capture-id>.md`,
`.raw/<capture-id>.raw.txt`, and `.raw/<capture-id>.stderr.txt`.
Dispatch results record `capture_id`, `round`, `stderr_path`, and
`stderr_hash`; receipts may record `dispatch_id`, `capture_id`,
`stderr_path`, `stderr_sha256`, and explicit supersession fields.
Legacy rows without `capture_id` remain valid and are interpreted as
`capture_id == dispatch_id`. Dispatch-result rows supersede by
`capture_id`; lifecycle receipt rows supersede by `run_id`.

Verifier doctrine:

- `verify-family-dispatch.sh` allows multiple rows for one
  `dispatch_id` only when capture ids are unique and at most one row is
  active; older rows must carry `superseded_by_capture_id`, point to an
  existing target capture, avoid cycles, and have a target back-link via
  `supersedes_capture_ids`.
- `verify-lifecycle.sh` matches receipts by explicit `capture_id` /
  `dispatch_id` first, then legacy run-id fallback, and excludes
  `superseded_by_run_id` receipts from strict-P3 tuple selection.
- Supersession must point to a present, later-round receipt for the
  same deliverable, phase, role, and family. Self-supersession and
  cycles fail closed.
- Stderr evidence is hash-bound whenever present on either result or
  receipt surfaces.

Canonical recovery: redispatch with `--round N`, verify the dispatch
and lifecycle inventory, then run
`scripts/llm-dev repair-redispatch --manifest <path> --old-run-id <id>
--new-run-id <id> --reason <text> --issue-ref <ref>
[--freeze-new-captures]` only for pre-fix/shared-path histories.
Repair tooling locks the inventory, records the issue reference and
repair metadata, may mark old evidence as superseded, and may freeze
the new capture to immutable prompt/raw/stderr paths, but it must not
reconstruct overwritten old bytes or invent hashes for them.

<!-- Provenance: v1.10.1 redispatch evidence repair (Issue #61); CHANGELOG v1.10.1 section -->

## Out of scope for this framework

- Language/stack-specific test harnesses. The framework declares `<SMOKE_CHECKS>`
  as a token; the project fills it in.
- CI/CD pipeline integration. The framework assumes a human or orchestrator LLM
  drives dispatch; wiring into CI is project-specific.
- Tool-specific auto-activation hooks (e.g., agent configuration files). The
  framework is tool-agnostic; activation is a project concern.
- Generator implementation. `manifest/generator-spec.md` defines what a
  generator must emit; building it is a v2 task.
