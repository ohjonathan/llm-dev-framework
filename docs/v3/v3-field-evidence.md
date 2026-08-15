---
id: v3-program-mode-field-evidence
type: reference
role: framework-research-evidence
bundle: llm-dev-v3
status: proposed
normative: false
date: 2026-08-15
depends_on:
  - v2-master-proposal
  - v2-loop-engineering-control-plane-proposal
  - meta-orchestrator-role-spec
canonical_sources:
  - framework.md
  - templates/24-meta-orchestrator-kickoff.md
  - manifest/run-state.ddl.sql
  - ROADMAP.md
  - docs/v2/v2-proposal.md
  - docs/v2/loop-engineering-control-plane-proposal.md
external_references:
  - https://github.com/ohjonathan/llm-dev-framework/commit/144b6f030354e751ae0befa60a4574ce45ccab18
  - https://github.com/ohjonathan/llm-dev-framework/commit/31dd5e50ae0808fe94ad5bbf2e3d2e5be1dc0c64
  - https://github.com/ohjonathan/company-os/commit/650bb8bd5a4196699a939d1bb593109f46dd336d
  - https://github.com/ohjonathan/company-os/commit/f7e29a0ac83a13eda67fa489bd5e8a126c44917b
  - https://github.com/ohjonathan/company-os/commit/c8f9a30c48f728ddc3f6ac592bb167e6f4e64566
  - https://github.com/ohjonathan/company-os/commit/de1684a1ade7ded6d1f321064aadfa5fe4b093d9
  - https://github.com/ohjonathan/company-os/commit/c491705a2e5397fb45b60e641f2a434874328d4d
  - https://github.com/ohjonathan/company-os/commit/332aaf358137580051f0aa0e91cf81b7be272869
  - https://github.com/ohjonathan/company-os/commit/50adad32604de4a8043afe507d175e0d1cc858d8
  - https://github.com/ohjonathan/company-os/blob/b8f1d639d35559868e66b44130261520f35adb71/docs/handoffs/company-os-phase4-s27-m2-slack-principal-binding-convergence-r1-implementation-orchestrator-prompt.md#L76-L85
  - https://github.com/ohjonathan/company-os/blob/2094dda7e1621b1ebefb84625fd673fbcdc51f2b/docs/trackers/company-os-phase4-s27-m2-slack-principal-binding-convergence-r1.md#L54-L55
  - https://github.com/ohjonathan/company-os/blob/2094dda7e1621b1ebefb84625fd673fbcdc51f2b/docs/logs/company-os-phase4-s27-m2-slack-principal-binding-convergence-r1-lifecycle.md#L1129-L1133
  - https://github.com/ohjonathan/company-os/blob/650bb8bd5a4196699a939d1bb593109f46dd336d/docs/.project-internal/incidents/2026-07-16_company-os-p4-s17-b1-review-loop.md#L57-L69
  - https://github.com/ohjonathan/company-os/blob/50adad32604de4a8043afe507d175e0d1cc858d8/docs/logs/company-os-phase4-s35-p2b-frozen-worktree-pty-harness-r1-lifecycle.md#L442-L477
  - https://github.com/ohjonathan/llm-dev-framework/issues/228
  - https://github.com/ohjonathan/llm-dev-framework/pull/259
  - https://github.com/ai-stanza/stanza-deployment-platform/pull/18
  - https://github.com/ai-stanza/stanza-deployment-platform/commit/96b5c1b1c98864edf7284385dcf7a48328cba33c
  - https://github.com/ai-stanza/stanza-deployment-platform/pull/19#issuecomment-5298567778
  - https://github.com/ai-stanza/stanza-deployment-platform/pull/19#issuecomment-5299492103
  - https://github.com/ai-stanza/stanza-deployment-platform/pull/26
  - https://github.com/ai-stanza/stanza-deployment-platform/commit/fcc66120256b2e2dce849891a8c5e668926d8d5f
  - https://github.com/ai-stanza/stanza-deployment-platform/commit/f7cce6ae39364aed7ca9aa95200f67dc96a5775b
  - https://github.com/ai-stanza/stanza-deployment-platform/commit/6ed8fceb01269360276d62407dcc74beb30a80a0
  - https://github.com/ai-stanza/stanza-deployment-platform/pull/26#issuecomment-5302610837
  - https://github.com/ai-stanza/stanza-deployment-platform/pull/26#issuecomment-5302753171
  - https://github.com/ai-stanza/stanza-deployment-platform/blob/f7cce6ae39364aed7ca9aa95200f67dc96a5775b/docs/reports/meta-stanza-phase2-demo-to-production-field-study/report.md#L63-L68
  - https://github.com/ai-stanza/stanza-deployment-platform/blob/c56fc9c8da4eceeecc8a27b4f2c1dc8d0d905674/manifests/phase-2-live-platform.yaml#L94-L101
  - https://github.com/ai-stanza/stanza-deployment-platform/blob/f7cce6ae39364aed7ca9aa95200f67dc96a5775b/docs/reports/meta-stanza-phase2-demo-to-production-field-study/evidence-index.md#L75-L84
  - https://github.com/ai-stanza/stanza-deployment-platform/blob/f7cce6ae39364aed7ca9aa95200f67dc96a5775b/docs/reports/meta-stanza-phase2-demo-to-production-field-study/report.md#L425-L430
  - https://github.com/ai-stanza/stanza-deployment-platform/commit/97056449b61008d0ce0532b7c2b2532ad20c9ce8
  - https://github.com/ai-stanza/stanza-deployment-platform/commit/496502528a2abc5c3f04d41cf077f6b4add04bc7
  - https://github.com/ai-stanza/stanza-deployment-platform/commit/e71039b7907b636bb2b00fb7a117cf04c0120821
  - https://github.com/ai-stanza/stanza-deployment-platform/commit/af11503c2c281cadd91c0d31b809e7d262265481
  - https://github.com/ai-stanza/stanza-deployment-platform/commit/739001f4531247d61b1d0b03e6660cc551831bb4
---

# v3 Program Mode field evidence

> **Classification.** This is a non-normative research record supporting the
> v3 umbrella proposal. It preserves source coordinates, observations,
> attribution limits, and falsifiers. It grants no authority, changes no
> framework behavior, and is not a prerequisite for understanding the v3 board
> decision.

## 1. Method and evidence boundary

Research was performed on 2026-08-15 against exact local or remote Git
coordinates. Fast-moving branches are identified separately from mainline
truth. Repository history, committed artifacts, provider/run coordinates, and
explicit authority records are **observed**. Participant testimony and
reviewer attribution are **reported**. Prompt-causality and generalization are
**inferred**. The v3 mechanisms are **proposed**.

The two adopter studies came from related repositories and the same broader
operator context. They demonstrate duplicated program-layer machinery across
two repositories and satisfy the existing roadmap trigger, but they are not
independent controlled replications and do not certify strict-P3.

## 2. Framework baseline

The released v2.0.4 coordinate is `144b6f03`. The default-branch head inspected
for the proposal was `31dd5e50ae0808fe94ad5bbf2e3d2e5be1dc0c64`, seven
commits after that release coordinate. The audit covered current doctrine,
templates, durable run state, CLI surfaces, v2 proposals, and verification
scripts.

Observed framework facts:

- `framework.md` delegates one-shot implementation ownership across the named
  work-unit lifecycle while retaining merge and other authority boundaries.
- Template 24 carries a ten-field one-shot contract, explicit S1/S3 routing
  stops, and no automatic resumption after user routing.
- `manifest/run-state.ddl.sql` already supplies useful durable state and an
  append-only event log.
- the v2 loop-engineering proposal describes much of a deterministic
  per-lifecycle controller, while the shipping run-state verifier deliberately
  forbids importing an FSM, scheduler, or executor;
- the CLI has no program-level `drive`, `resume`, `status`, or `reconcile`
  surface, and the current handoff checker verifies prompt wording rather than
  continuous behavior.

The current assets are therefore a strong work-unit kernel, not an executable
program controller.

## 3. `company-os` evidence

### 3.1 Latest Phase E coordinates

The latest observed `company-os` main was
`650bb8bd5a4196699a939d1bb593109f46dd336d`, merging PR #514. The newest Phase E
content on that line was authored at
`f7e29a0ac83a13eda67fa489bd5e8a126c44917b` for the P4-S35/P2 build-input
ceremony. Its primary closeout records were:

- `docs/logs/company-os-phase4-s35-p2-build-input-ceremony-r1-lifecycle.md`;
- `docs/retros/company-os-phase4-s35-p2-build-input-ceremony-r1-retro.md`;
- `review-board/company-os-phase4-s35-p2-build-input-ceremony-r1-D.6-founder-acknowledgment.md`;
- `docs/handoffs/company-os-phase4-s35-greenfield-two-run-execution-r1-P2-subject-build-prerequisite-packet.md`.

The newest commit explicitly named Phase E was P4-S27-M2B at
`c8f9a30c48f728ddc3f6ac592bb167e6f4e64566`. At the 2026-08-15 14:29 PDT
refresh, `origin/codex/p4-s35-p2-bootstrap-build-operator-r1` was
`50adad32604de4a8043afe507d175e0d1cc858d8`; the D.5/D.6 lineage below includes
`a97b87b6...` and `332aaf358...`. This is active-branch evidence, not mainline
truth. The local checkout was stale and dirty, so source claims were read from
exact commits instead of ambient working-tree files.

### 3.2 Continuous authority and typed boundaries

The P4-S35 founder-authorization excerpt separated continuously authorized
repository actions from withheld secrets, cloud/project/billing, image
publication, Terraform, and production effects. The S27-M2 implementation
handoff separately declared `TASK_LEVEL_PERMISSION_REQUIRED=false`; its tracker
and lifecycle records declared `AUTHORITY_MODE=CONTINUOUS_PROGRAM`. The source
trail matters: those two facts do not come from the same file.

The records directed continuation through ordinary implementation choices,
test failures, review findings, and bounded remediation. A declared external
dependency retained authority and allowed automatic resumption. An exact set
of authority, custody, secret, live, destructive, and irreconcilable-scope
boundaries remained stops.

The most useful live correction occurred during P2A. Repeated exact-head CI
failures were initially described locally as a program stop. The lifecycle
later retracted that classification because the external program authority
treated program-owned CI/evidence failure as a continuation event. The failed
P2A work unit remained closed and exhausted; a distinct, externally
preauthorized P2B successor received a fresh lifecycle. The issue supplied
identity and accounting, not authority.

P2B reached provider-limited D.5, rejected an advisory artifact that failed its
verifier, and advanced to D.6 readiness without inventing strict-P3 or live
authority. At `a97b87b6...`, a legacy `NEXT_EXACT_ACTION` field still named D.2
after the phase table had advanced. Direct child `332aaf358...` corrected the
field while binding D.6 readiness. This is direct evidence that narrative
state needs mechanical reconciliation.

The first D.6 final head `332aaf358...` then had company-os CI run
`31905609090` cancelled after a stale S18 assertion, while release
qualification `31905798173` passed. At `50adad326...`, the branch records a
bounded post-D.5 D.6 assertion/records correction: the product target and
exhausted provider-review budget remain frozen; corrected exact-head hosted
convergence and founder disposition remain pending.

Phase E recorded an externally supplied exact-SHA founder disposition for the
named ordinary merge. Phase E did not grant that authority, and the local
acknowledgment explicitly added none. Live effects stayed withheld. Separate
subject, readiness, hosted-run, and final-record coordinates avoided requiring
a commit to contain provider run IDs that could exist only after that commit.

### 3.3 Bounded autonomy and issue #228

The P4-S17 review incident recorded 21 review iterations and 84 internal agent
seats. At the checkpoint the branch had 33 commits and zero production-code
files. The whole deliverable span was 27h52m47s; the repetitive 21-iteration
loop itself was 11h26m12s. Treating the whole span as loop duration is
inaccurate.

The incident became `llm-dev-framework` issue #228. That issue was closed by PR
#259 and its controls shipped in v2.0.4: transactional pre-spend accounting,
append-only attempt reconciliation, mandatory governing manifests, and
machine-actionable refusal for exhausted review spend. The v3 proposal does
not claim to invent those controls. It extends them across program/work-unit
boundaries, profiles, successor grants, and non-review resources while
preserving the shipped v2 enforcement as the work-unit baseline.

The adopter's standing invariants add the complementary lessons: target rounds
and tuple attempts are different counters; failed/aborted/no-verdict attempts
that cross the durable claim boundary count; provider-free readiness/capability
refusals before that boundary do not; finding names never reset attempt
budgets; budget state is reported before and after dispatch; and a one-round
exception is externally sourced, non-renewing, exactly scoped, and retired
after use.

## 4. `stanza-deployment-platform` PR #18

PR #18 was observed as an open draft at
`96b5c1b1c98864edf7284385dcf7a48328cba33c`, parent
`79e017cf4a8a503dc70cf279f44bfa26bc367790`. Its documentation package freezes
a mid-program Slice 4 coordinate, `713cc99`; the program later completed.

The report's central architecture is the clearest field observation: the
initiating directive acted as a program controller while `llm-dev-framework`
acted as the governed work-unit kernel. Continuity came from a terminal
objective, a predeclared DAG, broad repository latitude inside a narrow
authority envelope, local-versus-program stop classification, bounded repair,
exact checkpoints, and separate product, assurance, strict-P3/countability,
CI-replay, and live-launch states. PR #18 does not define an integration-state
axis; later Phase 2/PR #26 work adds that dimension.

The exact initiating directive and canonical plan were host-local and are
represented only by hashes, so any claim that a particular phrase caused the
behavior remains inference.

## 5. `stanza-deployment-platform` PR #26

PR #26 merged at `6ed8fceb01269360276d62407dcc74beb30a80a0`. Its evidence
structure is reusable:

1. immutable participant testimony at
   `fcc66120256b2e2dce849891a8c5e668926d8d5f`, parent `c56fc9c8...`;
2. separate synthesis as direct child
   `f7cce6ae39364aed7ca9aa95200f67dc96a5775b`;
3. separately recorded falsification and recomputation;
4. append-only integration after source and synthesis coordinates froze.

The report measured 145 PR-head authoring commits, 44 caller deploy workflows,
32 successful Cloud Builds, 18 successful caller workflows, seven mainline PR
results, and ten production workflow dispatches. Those are native operational
grains, not proof of prompt causality or independent certification.

The decisive lessons were:

- one-shot means one umbrella directive, not one attempt, generation, commit,
  build, or human-free run;
- repository latitude does not grant operational authority;
- repository receipts cannot override provider truth;
- terminal handback reconciles Git, PR, tracker, provider, approval, and
  residual-risk state;
- a live drift check is only meaningful when every required provider field is
  represented in a versioned coverage surface. This is useful adapter/adopter
  guidance, but v3 core need not ship a provider-specific drift registry.

Reviewer-family provenance for the PR #26 falsification pass was recorded but
not independently authenticated through separate GitHub identities. The study
does not establish strict-P3.

## 6. Stanza Phase E and falsification evidence

At the 2026-08-15 14:29 PDT refresh, the latest observed stanza main was
`739001f4531247d61b1d0b03e6660cc551831bb4`. It is one Phase-3-docs commit after
`637b4793...` and does not change the cited Phase E or formal-gap findings. The
relevant Phase E chain was:

- Slice 4 guarded self-service retro at `97056449...`;
- Slice 5 extension-framework retro at `49650252...`;
- repository-integration retro at `e71039b7...`;
- Phase 1 falsification-remediation retro at `af11503c...`.

Together the retros show that important controls need planted failures; repair
should fix mechanisms rather than reviewer examples; parsers and evidence
harnesses are product-grade boundaries; historical evidence should be replayed
over its original range; accepted-red conditions must stay red; environments
are part of evidence; and individually green controls do not prove their
composed transaction boundary.

The Phase 2 manifest's formal `review_rounds` ledger is empty and no canonical
D.3 record exists. PR #26 materials expose the empty ledger and missing
canonical verdict. The separately missing expected
`final-approval-gate.md` and `phase-e-retrospective.md` paths are findings from
this proposal's direct repository audit, not claims made by PR #26.

Two comment-based falsification rounds are preserved at PR #19 comments
[`5298567778`](https://github.com/ai-stanza/stanza-deployment-platform/pull/19#issuecomment-5298567778)
and
[`5299492103`](https://github.com/ai-stanza/stanza-deployment-platform/pull/19#issuecomment-5299492103);
they do not satisfy the manifest lifecycle or strict-P3 apparatus. PR #26's
evidence-index audit also confirmed that the remediation record cited absent
`docs/logs/2026-08-14_pr-19-falsification-rereview-move-on-verdict.md` at
`c56fc9c8...`, a second concrete example of narrative/repository divergence.
Product progress and formal lifecycle closure are therefore separate states.

## 7. Evidence limits

- PR #18 freezes a mid-program report and lacks the exact umbrella directive.
- PR #26 lacks the exact umbrella prompt and full execution transcript.
- Both studies are uncontrolled and related; prompt-causality remains inferred.
- Provider-limited records cannot certify strict-P3.
- The full founder-source attachment referenced by `company-os` was no longer
  present at its recorded host path. The research relies on the repository-owned
  authorization excerpt and exact lifecycle records.
- Newer `company-os` P2A/P2B evidence was active-branch evidence when inspected.
- Historical documents and manifests can themselves be stale or incomplete;
  exact repository/provider coordinates and negative witnesses outrank their
  narrative claims.

## 8. Evidence-to-design map

| Observed problem | Existing control | Proposed program-level extension |
|---|---|---|
| Ordinary failure mislabeled as program stop | Prompt-level authority prose | Typed event table and deterministic routing over a governed event stream |
| Authority record confused with authority grant | External founder/steward records | Agent-inaccessible trust anchor plus separate activation and anti-replay verification |
| Review treadmill | v2.0.4 issue #228 controls | Cumulative program/profile ceilings, successor accounting, and bounded infrastructure retries |
| Tracker next action stale | Manual reconciliation | Event-source-derived state and terminal reconciliation |
| Provider-limited route | Named exception and dedicated gate | Separate assurance axes; no synthesized fallback or strict-P3 relabeling |
| Failed workflow mutated state | Provider inspection and repair | Typed effect result, uncertainty, reconciliation, and compensation |
| Phase E narrative did not change recurrence | Retrospective templates | Candidate register, reviewed promotion, and recurrence-key measurement |
| Bespoke controller duplicated across adopters | Repository-specific prompts/trackers | Framework-owned program semantics with host-owned adapters |

No row proves the proposed mechanism is the only solution. Each supplies a
falsifiable reason to test it in shadow mode before changing defaults.
