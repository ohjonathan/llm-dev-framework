---
id: eh14-spec
deliverable_id: eh14-spec
role: spec-author
family: codex
version: 1.0
status: active
depends_on:
  - v2-0-batch-kickoffs
  - review-harness-hardening-proposal
  - falsification-review-charter
  - engineering-health-proposal
  - v2-implementation-tracker
  - spec-author
  - phase-dispatch-handoff
  - review-board-peer
  - review-board-alignment
  - review-board-adversarial
  - meta-consolidator
  - tokens
  - framework
---

# Spec v1.0 - eh14-spec

## 1. Overview

**What this delivers.** This docs-only Phase A spec freezes EH-14, the
adversarial-slot asymmetry contract for future review-board prompts. EH-14
requires the future implementation slice to make the adversarial reviewer less
confirm-biased than Peer and Alignment by changing what preflight content that
seat receives.

**Target version.** No framework version, schema version, receipt format,
evidence label, verifier gate, fixture corpus, or `strict_p3_core` change is
made by this spec. The later EH-14 implementation slice ships code and template
edits against this frozen spec.

**Theme.** The board still certifies through the existing strict-P3 machinery,
but the adversarial lens gets a different prompt shape: operational logistics,
the artifact diff, and the governing spec, without prefilled substantive claims
about why the artifact is already correct.

**Risk level.** High. The motivating failure class is a board-passed,
pre-board-passed defect that an unstructured falsification pass caught with a
repro. The risk in EH-14 is not code volume; it is a fuzzy boundary between
"how to review" and "what answer to confirm." This spec resolves that boundary
with an allow-list and a default-deny rule.

**Review-question resolutions from the source proposal.**

| Question | EH-14 answer |
|---|---|
| Operational/substantive line; is "the suite passed" operational? | "The suite passed" is substantive and MUST NOT be rendered to Template 05. The operational fact is the command to run, not its result. Ambiguous preflight facts default to substantive. |
| Does repro-required adequately bound adversarial noise? | Yes, with the existing Template 05 blocker rule and Template 06 P5 preservation/downgrade rules. No second EH-14 evidence filter is introduced. |
| EH-15-A enforcement locus | Out of EH-14 scope. EH-14 MUST NOT decide whether EH-15-A uses a standalone verifier or D.6 conjunct. |
| EH-15-B corpus scope | Out of EH-14 scope. EH-14's hunt-list is prompt stance, not a fixture corpus. |
| EH-15-C lint promotion bar | Out of EH-14 scope. EH-14 MUST NOT promote hunt-list classes into global lints. |
| Meta-recursion | Split runtime config from this slice's rosters: runtime adversarial prefers `codex` when allowed; this docs spec review does not use the new Template 05; the later EH-14 implementation board does use the new Template 05 with `claude` as adversarial because `codex` is author-barred. |

## 2. Scope

**In scope for this Phase A PR:**

- [x] Create this spec at
      `docs/v2/specs/v2-eh14-adversarial-slot-asymmetry-spec.md`.
- [x] Define the operational/substantive boundary as an encodable template-slot
      classifier.
- [x] Specify the future Template 05 structure: operational-preflight slot,
      `{diff}` slot, `{spec}` slot, and no substantive-facts slot.
- [x] Specify that Templates 03 and 04 keep access to substantive preflight
      facts through the existing dispatch preamble/runtime-facts intake.
- [x] Freeze the generic adversarial falsification stance and bug-class
      hunt-list.
- [x] Specify repro-required-per-finding and how Template 06 uses that
      requirement as a consolidation noise filter.
- [x] Specify forward-only application to new boards.
- [x] Resolve the runtime adversarial-family config separately from EH-14's own
      reviewer rosters.
- [x] Update the EH-14 row in `docs/trackers/engineering-health.md`.

**Out of scope for this Phase A PR:**

- [ ] Editing `templates/03-review-board-peer.md`,
      `templates/04-review-board-alignment.md`,
      `templates/05-review-board-adversarial.md`, or
      `templates/06-meta-consolidator.md`.
- [ ] Editing prompt renderers, dispatch wrappers, verifiers, schemas, fixtures,
      manifests, receipts, or review-board artifacts.
- [ ] Adding a new evidence label, evidence path, receipt field, trust tier, or
      strict-P3 predicate.
- [ ] Rewriting historical boards or restamping historical review artifacts.
- [ ] Specifying EH-15-A/B/C enforcement, corpus, or lint-promotion choices.
- [ ] Certifying or merging EH-14. Freeze happens only on maintainer-authorized
      merge after the required docs review round.

## 3. Dependencies

**Source documents consumed unchanged:**

| Dependency id | Path | EH-14 use |
|---|---|---|
| `v2-0-batch-kickoffs` | `docs/v2/handoffs/2026-07-05_v2-0-batch-kickoffs.md` | Authoring scope, docs-only wall, review/freeze sequence, author-family wrinkle, and no-evidence-path/no-`strict_p3_core` wall. |
| `review-harness-hardening-proposal` | `docs/v2/review-harness-hardening-proposal.md` | EH-14 mechanism, sequencing, non-goals, and the six review questions. |
| `falsification-review-charter` | `docs/v2/falsification-review-charter.md` | Stance-only loose counterpart that EH-14 complements without turning it into a harness artifact. |
| `engineering-health-proposal` | `docs/engineering-health-proposal.md` | Engineering-health register context. |
| `v2-implementation-tracker` | `docs/v2/trackers/implementation.md` | v2 status context; no EH-14 row is added here. |
| `spec-author` | `templates/12-spec-author.md` | Required Phase A spec shape, section ordering, diagrams, self-review, and Section 11/Section 12 obligations. |
| `phase-dispatch-handoff` | `templates/02-phase-dispatch-handoff.md` | Existing dispatch preamble field `Preflight evidence already in the tracker: <PREFLIGHT_EVIDENCE?>`, typed `prompt_inputs[]`, and `ARTIFACT_UNDER_REVIEW` intake. |
| `review-board-peer` | `templates/03-review-board-peer.md` | Existing Peer `evidence_labels_used` frontmatter, `## 5. Issues found`, and `## 7. Verdict` shape. |
| `review-board-alignment` | `templates/04-review-board-alignment.md` | Existing Alignment `evidence_labels_used`, `reference_documents_consulted`, `## 8. Issues found`, and `## 9. Verdict` shape. |
| `review-board-adversarial` | `templates/05-review-board-adversarial.md` | Existing Adversarial `optional_tokens`, `evidence_labels_used`, `## 8. Issues found` reproduction columns, and same-provider halt. |
| `meta-consolidator` | `templates/06-meta-consolidator.md` | Existing P5 preservation/downgrade rules, `## Preserved blockers`, `## Downgraded blockers`, and agreement analysis. |
| `tokens` | `tokens.md` | Existing `<PREFLIGHT_EVIDENCE?>`, `<EVIDENCE_CAP?>`, `<AUTHOR_RISK_LEVEL?>`, and `<ARTIFACT_UNDER_REVIEW?>` meanings. |
| `framework` | `framework.md` | Existing author-family exclusion, adversarial-family invariant, and R-13 blind-review isolation for `prompt_inputs[]`. |

**Blockers and mitigations:**

| Blocker | Mitigation |
|---|---|
| The operational/substantive line might be too fuzzy to encode. | Resolved in Section 4.1 by an allow-list, outcome ban, and default-to-substantive rule. No halt is required. |
| The design might imply a new evidence path. | Section 4.6 explicitly reuses existing evidence labels and Template 06 P5 rules; no label, receipt, or trust-tier addition is specified. |
| The design might change `strict_p3_core`. | Section 7 and Section 9 state the certification predicate is unchanged; EH-14 changes prompt content only. |
| EH-14's own board could self-review with `codex`. | Section 4.7 separates runtime config from EH-14 rosters; codex is author-barred on EH-14's implementation board. |

## 4. Technical Design

> **Docs-only note.** This PR creates this spec and updates only the EH-14
> tracker row. Every template, renderer, verifier, fixture, manifest, and
> dispatch change below is owned by the future EH-14 implementation slice.

### 4.1 Operational vs substantive boundary

The future implementation MUST classify every preflight fact before rendering a
review prompt. A fact is an atomic sentence, row, or bullet that could be
rendered independently.

**Boundary rule.** A preflight fact is operational only if both tests pass:

1. **Allow-list test:** the fact fits one of the operational categories in the
   table below.
2. **Outcome test:** the fact does not assert, summarize, or imply whether the
   artifact under review is correct, covered, compliant, complete, certified,
   green, passing, guarded, discharged, independently derived, or already
   proved.

If either test fails, the fact is substantive. If a fact is ambiguous, the
future implementation MUST classify it as substantive and withhold it from
Template 05.

| Operational category | Allowed in Template 05 operational-preflight slot | Substantive examples withheld from Template 05 |
|---|---|---|
| Identity and location | Deliverable id, phase, role, family, branch, commit, worktree, PR URL, artifact path, diff path, spec path, hashes, changed-file inventory. | "The diff only touches allowed files"; "the scope lock is intact." |
| Process and output hygiene | Evidence cap value, output path, verdict shape reminders, no-fence/no-long-token notes, run-order logistics, allowed writes/no-touch paths. | "This board is already strict-P3 complete"; "the prior reviewer approved." |
| Command syntax | Exact command to run, required env vars, cwd, timeout, where stdout/stderr will be captured. | "The suite passed"; "the verifier failed only for an unrelated reason"; "coverage is sufficient." |
| Source references | Paths and ids of approved docs, specs, templates, and artifacts to read. | "The implementation matches Section 4"; "the guard is discharged"; "the golden is independent." |
| Raw uninterpreted inventory | List of files changed, line-count/diff-stat, prompt-input hashes, dispatch id, prompt path. | Any human interpretation of what that inventory proves. |

**Decision on "the suite passed."** The sentence "the suite passed" is
substantive because it is an outcome claim about the artifact's tested behavior.
Template 05 may receive "run `bash scripts/verify-all.sh` from repo root" as
operational command syntax. It may not receive "the suite passed," "the suite is
green," "the suite failed only because X is unrelated," or any equivalent
result summary. A raw log path is operational only when the slot does not state
or summarize the log's result; if the log is provided to Template 05, it is
review input, not preflight assurance, and must be declared as such through the
existing dispatch provenance mechanisms.

**Neutral names only.** Operational path, branch, artifact, and capture names
are allowed only when the name itself does not encode an outcome claim. A path
such as `logs/verify-all-passed.log`, a branch named `all-green`, or an artifact
alias containing `approved`, `passed`, `green`, `complete`, `certified`, or a
similar result word is substantive unless it is already an immutable historical
artifact identifier being reviewed as source input. The future implementation
SHOULD render neutral capture names or withhold the outcome-bearing alias from
Template 05.

**Existing contract citation.** The current generic dispatch preamble has
`Runtime facts` and renders `Preflight evidence already in the tracker:
<PREFLIGHT_EVIDENCE?>` in `templates/02-phase-dispatch-handoff.md`. `tokens.md`
defines `<PREFLIGHT_EVIDENCE?>` as tracker rows the orchestrator already filled.
EH-14 does not change that token globally. It specifies that future Template 05
rendering MUST NOT receive unsanitized `<PREFLIGHT_EVIDENCE?>`; it receives only
the classified operational subset.

### 4.2 Future Template 05 structure

The future EH-14 implementation MUST change Template 05 so the adversarial seat
has these renderable inputs:

| Template 05 input | Required? | Contents |
|---|---|---|
| `operational_preflight` | yes | Only facts that pass Section 4.1. |
| `{diff}` | yes | The reviewed artifact diff or artifact bytes under review, consistent with the existing `ARTIFACT_UNDER_REVIEW` dispatch preamble field. |
| `{spec}` | yes when a governing spec exists | The governing spec or approved reference artifact the reviewer should use to re-derive invariants. |
| `substantive_facts` | forbidden | No correctness, coverage, compliance, suite-result, guard-discharged, or prior-approval claims. |

The implementation MUST remove or narrow Template 05 language that asks the
orchestrator to pre-identify deliverable-specific "highest-risk surfaces" for
the adversarial reviewer. The replacement is the generic stance and hunt-list in
Section 4.5, plus the actual `{diff}` and `{spec}`. A reviewer can and should derive
specific risks from those inputs.

The implementation MUST preserve existing Template 05 contracts that remain
orthogonal to preflight asymmetry:

- `optional_tokens` currently includes `<AUTHOR_RISK_LEVEL?>` and
  `<EVIDENCE_CAP?>`. `<EVIDENCE_CAP?>` remains allowed because it is process
  and evidence-cap logistics. `<AUTHOR_RISK_LEVEL?>` may remain only if its
  value is visible in the artifact/spec under review or is otherwise classified
  as operational under Section 4.1; it MUST NOT be used to smuggle hidden substantive
  preflight into Template 05.
- The output frontmatter field `evidence_labels_used` remains unchanged.
- `## 8. Issues found` remains the finding surface and already includes
  `Reproduction` and `Observed vs expected` columns for blockers.
- `## 9. Verdict` keeps the existing verdict-line discipline.
- The same-provider adversarial halt remains unchanged.
- Existing provider-limited fallback labeling remains allowed only as canonical
  warning-only review provenance. `provider_limited_fallback`,
  `canonical_p3_evidence: false`, `fallback_authorization_ref`, and a minimal
  `strict_p3_gap` disclosure are operational when they identify the review mode,
  evidence limitation, and user authorization without asserting artifact
  correctness, suite outcomes, prior approvals, or guard discharge. If the gap
  text contains outcome-bearing narrative, the implementation MUST either reduce
  it to neutral provenance or withhold that narrative from Template 05.

### 4.3 Templates 03 and 04 retained intake

EH-14 is asymmetric by role, not a global preflight purge. Peer and Alignment
may continue receiving substantive preflight facts because their jobs include
quality/completeness and fidelity to approved claims.

The future implementation MUST keep the existing substantive intake available
to Templates 03 and 04 through the current dispatch preamble/runtime-facts path
or its future equivalent. The existing fields to preserve include:

- Template 03 frontmatter `evidence_labels_used` and `## 5. Issues found`
  table with `Evidence` and `Reproduction` columns.
- Template 04 frontmatter `evidence_labels_used`,
  `reference_documents_consulted`, and `## 8. Issues found`.
- Template 02 runtime-facts field `Preflight evidence already in the tracker:
  <PREFLIGHT_EVIDENCE?>`.

This spec does not require Peer or Alignment to trust substantive facts. It only
allows those lenses to see them because confirmation against stated claims is
part of their role.

### 4.4 Dispatch and prompt provenance relationship

EH-14 does not edit `scripts/dispatch-family-review.sh`. That wrapper already
copies the rendered prompt to a canonical `.prompts/<capture-id>.md` path and
records `prompt_path` and `prompt_sha256` in dispatch results and receipts.
Therefore, the future EH-14 implementation should express the asymmetry in the
rendered prompt bytes and the declared `prompt_inputs[]`, not in wrapper
behavior.

For non-author external dispatches that opt into blind-review isolation, the
future implementation SHOULD declare the Template 05 prompt inputs using the
existing `prompt_inputs[]` kinds:

- `task_instruction` for the Template 05 rubric.
- `review_input` for `{diff}` and `{spec}` bytes.
- No `author_reasoning` to a non-author family.

This uses the existing R-13 structural isolation contract. It does not create a
new verifier, new receipt field, or new evidence path.

### 4.5 Fixed falsification stance and standing hunt-list

Template 05 MUST carry a fixed, deliverable-agnostic falsification stance. The
stance is inspired by the loose falsification-review charter but is embedded in
the structured adversarial slot without importing the loose charter as a
harness artifact.

Required stance:

```text
Falsify, do not confirm.
Assume the author and a prior board approved this and still missed something.
Do not trust the description's correctness claims.
Re-derive the invariant from the spec and diff, then try to break it.
No repro means no blocker.
```

Required standing bug-class hunt-list:

| Hunt-list class | Reviewer prompt intent |
|---|---|
| Empty, null, or falsy collections in fail-closed guards | Look for checks where an explicit empty value bypasses validation, recovery, or failure handling. |
| Vacuous negative controls | Look for tests or controls that pass even if the protection is removed or never reaches the defended path. |
| Boundary inputs | Try empty, max-size, malformed, missing, duplicate, type-edge, and boundary-order cases. |
| Ordering and normalization | Look for unstable ordering, lossy normalization, path/case/encoding drift, and comparator asymmetry. |

The hunt-list MUST stay generic. It MUST NOT mention a deliverable-specific
claim, file, function, fixture, or prior finding except as examples in source
documentation outside Template 05. Recurring crisp classes that deserve fixtures
or lints belong to EH-15, not EH-14.

### 4.6 Repro-required-per-finding and consolidation noise filter

Every Template 05 finding MUST include one of:

- a runnable repro command;
- exact steps and input bytes a shell-capable reviewer would run;
- or, for non-code/static-inspection findings, an explicit statement that no
  runnable repro exists and why.

For docs-only or static contract findings, a deterministic grep, parser, or
short script that checks the cited lines is a reproduction. A narrative assertion
that a citation is false, a slot is missing, or a normative statement is
inconsistent is not blocker-eligible unless it includes exact cited lines plus a
rerunnable proof or is corroborated by evidence the consolidator may preserve
under the existing P5 rules.

Blocker-grade adversarial findings MUST include a reproduction and must fit the
existing evidence labels. This is already aligned with Template 05's strict
evidence rule: an adversarial blocker must include a reproduction; a hypothesis
without reproduction is should-fix or minor. EH-14 extends that discipline to
every finding so the consolidator can sort signal from speculation.

Template 06 uses the existing P5 rules as the noise filter:

- `Preserve supported blockers` already preserves a blocker with file:line
  evidence and a reproduction even if only one family raised it.
- `Downgrade unsupported blockers` already moves blockers without
  `direct-run` or `orchestrator-preflight` evidence to should-fix, and also
  downgrades evidence-cap overclaims.
- `## Preserved blockers` already records `Location`, `Evidence`, and
  `Reproduction`.
- `## Downgraded blockers` already includes downgrade reasons such as no
  reproduction or no file:line.
- `## Agreement analysis` already separates issues raised by one family with a
  reproduction from issues raised by one family without a reproduction.

No second EH-14 filter is specified. Adding another filter would risk changing
consolidation semantics instead of prompt content. EH-14 also does not promote
`static-inspection` findings into blocker evidence. When a docs-only or
non-code issue is important but the reviewer is capped at `static-inspection`,
the consolidator should seek direct-run or orchestrator-preflight corroboration,
or retain the issue at the disposition allowed by existing Template 05 and
Template 06 rules.

### 4.7 Runtime adversarial-family config vs EH-14 reviewer rosters

EH-14 has two distinct family questions that MUST NOT be collapsed.

| Context | Author family | Adversarial family | Uses new Template 05? | Rule |
|---|---|---|---|---|
| Runtime default after EH-14 implementation merges | Varies by deliverable | Prefer `codex` when it is a valid non-author/cross-provider seat | Yes | Runtime config may prefer `codex` because it is shell/git/test capable and can run repros. |
| EH-14 Phase A docs freeze-review for this spec | `codex` | At least two non-author review families; recommended `claude` plus `gemini`; no GLM leg required | No | The new Template 05 does not exist yet. This is a cross-provider docs review, not EH-14 dogfooding. |
| Later EH-14 implementation certification board | `codex` | `claude` adversarial, with `gemini` alignment and `glm` peer per the batch roster | Yes | Codex is author-barred, so claude runs adversarial while dogfooding the new Template 05 contract on the implementation diff. |

The future implementation MUST document both settings wherever it declares
review assignments: runtime defaults are not permission for codex to review its
own EH-14 artifacts, and EH-14's implementation roster is not a rollback of the
runtime codex-adversarial preference.

### 4.8 Forward-only application

EH-14 applies only to review prompts rendered after the EH-14 implementation
merges. Existing review artifacts, dispatch prompts, receipts, tracker evidence,
and board verdicts are historical records and MUST NOT be rewritten or
restamped to appear EH-14-compliant.

## 5. Open Questions

All EH-14 questions are resolved by this spec.

| ID | Question | Options considered | Decision | Status |
|---|---|---|---|---|
| OQ-1 | Is "the suite passed" operational or substantive? | Operational because it is test logistics; substantive because it is an outcome claim. | Substantive. Template 05 may receive the command, not the result. | Resolved |
| OQ-2 | What happens to ambiguous facts? | Let orchestrators decide case-by-case; default-deny from Template 05. | Default to substantive and withhold from Template 05. | Resolved |
| OQ-3 | Is repro-required enough to bound adversarial noise? | Add a new consolidation filter; reuse Template 05/06 evidence discipline. | Reuse existing Template 05 strict evidence rule and Template 06 P5 preservation/downgrade rules; no new filter. | Resolved |
| OQ-4 | Does EH-14 dogfood itself? | Use new Template 05 for this docs spec; use it only once implemented. | This docs spec review does not use new Template 05; later EH-14 implementation board does, with claude adversarial. | Resolved |
| OQ-5 | Can runtime codex-adversarial coexist with codex author exclusion? | Collapse both into one rule; separate runtime config from slice roster. | Separate them. Runtime can prefer codex when non-author; EH-14's own implementation board uses claude adversarial. | Resolved |

## 6. Test Strategy

**Phase A docs checks for this PR:**

- `git diff --check`.
- `bash scripts/verify-frontmatter.sh`.
- `bash scripts/verify-portability.sh`.
- `bash scripts/verify-all.sh`.
- Manual `depends_on` id-resolution against the frontmatter ids of referenced
  docs and templates.
- Manual grep of existing template/contract slots cited by normative claims:
  `PREFLIGHT_EVIDENCE`, `ARTIFACT_UNDER_REVIEW`, `prompt_inputs`,
  `evidence_labels_used`, `## 8. Issues found`, `## 5. Issues found`,
  `Preserve supported blockers`, and `Downgrade unsupported blockers`.

**Future EH-14 implementation acceptance tests:**

- A renderer/template test proves Template 05 receives an
  operational-preflight slot plus `{diff}` and `{spec}` and does not receive a
  substantive-facts slot.
- A negative-control prompt fixture includes "the suite passed" in the source
  preflight bundle and proves Template 05 output omits it while Template 03/04
  output may include it.
- A boundary fixture proves command syntax such as
  `bash scripts/verify-all.sh` is allowed in Template 05 while command outcome
  text such as "verify-all passed" is withheld.
- A generic hunt-list fixture proves Template 05 contains the four standing
  hunt-list classes and no deliverable-specific fact injected by the
  orchestrator.
- A finding-shape fixture proves adversarial blocker rows still include
  `Reproduction` and that no-repro blocker claims are downgradable by existing
  Template 06 rules.
- A forward-only test or review assertion proves historical board artifacts are
  not rewritten.
- A roster/manifest review proves EH-14 implementation board dispatch maps
  `claude` to adversarial when the author family is `codex`.

No future test may add or require a new evidence label, receipt field,
trust-tier source, or `strict_p3_core` condition.

## 7. Migration / Compatibility

EH-14 is forward-only. It affects newly rendered review-board prompts after the
future implementation merges. Historical prompts, review artifacts, receipts,
and tracker rows remain authoritative as written.

Backward compatibility expectations:

- Existing Templates 03 and 04 behavior remains compatible because their
  substantive preflight intake is retained.
- Existing Template 06 consolidation semantics remain compatible because EH-14
  relies on current P5 rules instead of adding a new disposition.
- Existing dispatch wrapper behavior remains compatible because prompt bytes
  continue to be copied and hashed through the current wrapper path.
- Existing blind-review isolation remains compatible because EH-14 uses the
  existing `prompt_inputs[]` kinds rather than new provenance types.
- Existing strict-P3 acceptance remains compatible because EH-14 does not
  change `strict_p3_core`, family cardinality, trust tiers, receipt evidence,
  or D.6 gate semantics.

Rollback plan for the future implementation: revert the Template 05/rendering
changes and runtime adversarial-family default changes from the implementation
slice. No data migration or receipt repair is needed because EH-14 does not
write new persistent evidence shapes.

## 8. Risk Assessment

**Risk level: High.**

| Risk | Impact | Mitigation |
|---|---|---|
| Boundary fuzziness lets substantive claims leak into Template 05. | The adversarial seat confirms the author's answer instead of trying to break it. | Section 4.1 allow-list plus outcome test; ambiguous facts default to substantive. |
| The spec accidentally weakens Peer/Alignment by removing their facts. | Fidelity and completeness lenses lose useful context. | Section 4.3 keeps substantive preflight for Templates 03 and 04. |
| Adversarial output becomes noisy. | Consolidator spends time on speculation. | Section 4.6 requires repros and reuses Template 06 preservation/downgrade rules. |
| Runtime codex preference is mistaken for permission to self-review EH-14. | EH-14 certification board violates author-family exclusion. | Section 4.7 separates runtime config from slice rosters and assigns claude adversarial for EH-14 implementation. |
| The hunt-list becomes deliverable-specific. | EH-14 reintroduces leading prompts. | Section 4.5 requires generic classes only; deliverable-specific fixtures/lints route to EH-15. |
| Implementation tries to fix this in the dispatch wrapper. | Scope creep and hidden provenance changes. | Section 4.4 says asymmetry belongs in rendered prompt inputs, not wrapper behavior. |
| Historical boards are restamped. | Audit trail becomes misleading. | Section 4.8 and Section 7 prohibit historical rewrites. |

No halt condition is currently triggered. The operational/substantive line is
crisp enough to encode, and no provision changes `strict_p3_core` or adds an
evidence path.

## 9. Exclusion List

The future EH-14 implementation MUST NOT:

- Add or rename evidence labels beyond the existing
  `direct-run`, `orchestrator-preflight`, `static-inspection`, and `not-run`
  labels already used by review templates.
- Add receipt fields, result fields, artifact hashes, trust tiers, or evidence
  ledgers to support EH-14.
- Change `strict_p3_core`, family cardinality, author-family exclusion,
  adversarial-provider invariant, or D.6 gate semantics.
- Modify `scripts/dispatch-family-review.sh` to classify facts or enforce the
  asymmetry.
- Rewrite, regenerate, invalidate, or restamp historical board artifacts solely
  because they predate EH-14.
- Remove substantive preflight access from Template 03 or Template 04.
- Put deliverable-specific attack surfaces into Template 05's generic
  hunt-list.
- Promote the loose falsification-review charter into a harness-rendered
  template or certifiable phase.
- Decide EH-15-A/B/C enforcement, corpus, or lint-promotion questions.
- Let `codex` sit on any EH-14 review seat or consolidator when `codex` authored
  the artifact under review.

This Phase A PR MUST NOT edit any file other than this spec and
`docs/trackers/engineering-health.md`.

## 10. Diagrams

### 10.1 Architecture / Component Diagram

```text
External contracts:
  tokens.md
    - PREFLIGHT_EVIDENCE
    - ARTIFACT_UNDER_REVIEW
    - EVIDENCE_CAP
  templates/02-phase-dispatch-handoff.md
    - Runtime facts
    - prompt_inputs[]
  scripts/dispatch-family-review.sh
    - prompt_path / prompt_sha256 capture (unchanged)

Internal future EH-14 prompt assembly:

  Orchestrator preflight bundle
        |
        v
  +----------------------------------------------+
  | Preflight classifier                         |
  | - allow-list test                            |
  | - outcome test                               |
  | - ambiguous => substantive                   |
  +----------------------+-----------------------+
                         |
           +-------------+-------------+
           |                           |
           v                           v
  Operational facts            Substantive facts
           |                           |
           |                           +-------------------------+
           |                                                     |
           v                                                     v
  Template 05 render                                  Template 03 / 04 render
  - operational_preflight                             - existing runtime facts
  - diff/spec review_input                            - substantive preflight
  - generic hunt-list                                 - existing issue tables
  - no substantive facts
           |
           v
  Adversarial verdict
  - evidence_labels_used
  - Issues found with Reproduction
           |
           v
  Template 06 consolidation
  - preserve reproduced blockers
  - downgrade unsupported blockers
```

Every component named here appears in Section 4: tokens and Template 02 in Section 4.1/Section 4.4,
the preflight classifier in Section 4.1, Template 05 in Section 4.2/Section 4.5, Templates 03/04 in
Section 4.3, the dispatch wrapper in Section 4.4, and Template 06 in Section 4.6.

### 10.2 Classification and Consolidation Sequence

```text
Start future B.1/D.2 review prompt assembly
        |
        v
Collect branch/path/command/preflight facts
        |
        v
For each fact:
        |
        +--> Fits operational allow-list?
        |          |
        |          +-- no --> classify substantive
        |          |
        |          +-- yes --> asserts correctness / coverage / compliance /
        |                       suite result / prior approval?
        |                         |
        |                         +-- yes --> classify substantive
        |                         |
        |                         +-- no --> classify operational
        |
        v
Render review prompts
        |
        +--> Peer / Alignment: operational + substantive preflight allowed
        |
        +--> Adversarial: operational preflight + diff + spec only
                     |
                     v
              Reviewer attacks invariant
                     |
                     v
              Finding has repro?
                     |
          +----------+----------+
          |                     |
          v                     v
   yes: blocker-eligible   no: should-fix/minor
          |                     |
          +----------+----------+
                     |
                     v
          Template 06 consolidation
                     |
          +----------+----------+
          |                     |
          v                     v
  preserved blocker       downgraded finding
  if file:line + repro     if no repro, weak evidence,
  + valid evidence         or evidence cap exceeded
```

Error paths are explicit: ambiguous facts are substantive, suite outcomes are
substantive, no-repro findings are downgraded, and evidence-cap overclaims are
handled by existing Template 06 rules.

## 11. Contract enumeration checklist

Rows use Template 12's closed anchor-type set: `function`, `class`, `method`,
`cli-flag`, `exception`, `schema-field`, `test`, or `deferred`. Rows marked
`deferred` either name a future EH-14 implementation anchor or cite an existing
contract that this docs-only Phase A PR consumes unchanged. The future
implementation slice must turn the deferred EH-14 behavior rows into concrete
template, renderer, or test anchors.

| Enum table (Section ref) | Enum value | Implementation anchor | Anchor type |
|---|---|---|---|
| Section 4.1 preflight class | `operational` | Future preflight classifier and Template 05 `operational_preflight` render slot. | deferred |
| Section 4.1 preflight class | `substantive` | Future preflight classifier withholds from Template 05; may render to Template 03/04 through existing Template 02 runtime facts. | deferred |
| Section 4.1 preflight class | `ambiguous-as-substantive` | Future classifier default-deny branch; negative fixture for ambiguous fact. | test |
| Section 4.1 operational category | `identity-and-location` | Future classifier allow-list category. | deferred |
| Section 4.1 operational category | `process-and-output-hygiene` | Future classifier allow-list category; consumes existing Template 05 `evidence_labels_used` and Template 02 allowed writes/no-touch prompt sections unchanged. | deferred |
| Section 4.1 operational category | `command-syntax` | Future classifier allow-list category; negative fixture separates command from outcome. | test |
| Section 4.1 operational category | `source-references` | Future classifier allow-list category; consumes Template 02 `ARTIFACT_UNDER_REVIEW` / approved-reference intake unchanged. | deferred |
| Section 4.1 operational category | `raw-uninterpreted-inventory` | Future classifier allow-list category; consumes existing prompt/result hash surfaces such as dispatch wrapper `prompt_sha256`. | deferred |
| Section 4.2 Template 05 input | `operational_preflight` | Future Template 05 slot. | deferred |
| Section 4.2 Template 05 input | `{diff}` | Future Template 05 review input declared through existing `prompt_inputs[]` kind `review_input`. | deferred |
| Section 4.2 Template 05 input | `{spec}` | Future Template 05 review input declared through existing `prompt_inputs[]` kind `review_input`. | deferred |
| Section 4.2 Template 05 forbidden input | `substantive_facts` | Future Template 05 absence assertion and negative fixture proving substantive facts are omitted. | test |
| Section 4.5 hunt-list class | `empty-null-falsy-collections-in-fail-closed-guards` | Future Template 05 generic hunt-list text. | deferred |
| Section 4.5 hunt-list class | `vacuous-negative-controls` | Future Template 05 generic hunt-list text. | deferred |
| Section 4.5 hunt-list class | `boundary-inputs` | Future Template 05 generic hunt-list text. | deferred |
| Section 4.5 hunt-list class | `ordering-and-normalization` | Future Template 05 generic hunt-list text. | deferred |
| Section 4.6 evidence label | `direct-run` | Existing review-template `evidence_labels_used` allowed value; future implementation must preserve the label without redefining it. | deferred |
| Section 4.6 evidence label | `orchestrator-preflight` | Existing review-template `evidence_labels_used` allowed value; future implementation must preserve the label without redefining it. | deferred |
| Section 4.6 evidence label | `static-inspection` | Existing review-template `evidence_labels_used` allowed value; future implementation must preserve the label without redefining it. | deferred |
| Section 4.6 evidence label | `not-run` | Existing review-template `evidence_labels_used` allowed value; future implementation must preserve the label without redefining it. | deferred |
| Section 4.7 roster context | `runtime-default` | Future runtime assignment/config documentation; codex allowed only when non-author/cross-provider constraints permit. | deferred |
| Section 4.7 roster context | `eh14-spec-docs-freeze-review` | This spec's review plan: cross-provider docs review, >=2 non-author families, not codex, no new Template 05. | deferred |
| Section 4.7 roster context | `eh14-implementation-certification-board` | Future EH-14 implementation manifest/dispatch roster: claude adversarial because codex is author-barred. | deferred |
| Section 7 compatibility mode | `forward-only` | Future implementation must not rewrite historical boards. | test |

No enum value in Section 1-Section 10 lacks an anchor. Values that introduce future behavior
anchor to the EH-14 implementation slice; values that consume existing
contracts cite existing template fields, template sections, or dispatch fields
while using only Template 12's allowed anchor-type values.

## 12. Helper-divergence disclosure

This spec introduces no helper dependency and does not import, wrap, fork, or
extend a code helper family in this Phase A PR.

| Helper (path / signature) | Existing consumer shape | New consumer need | Disposition | Rationale |
|---|---|---|---|---|
| None | None | None | None | EH-14 Phase A is docs-only. The future implementation may touch prompt rendering/template helpers, but any helper extension or divergence must be documented in that implementation slice's own review. |

## A.5 Self-Review Summary

- No TBD or placeholder content: PASS. All open questions in Section 5 are resolved.
- Implementable by a new engineer: PASS. Section 4 specifies the classifier, Template
  05 structure, Template 03/04 asymmetry, hunt-list, repro rule,
  consolidation behavior, roster split, and forward-only boundary.
- Diagrams present and aligned: PASS. Section 10.1 and Section 10.2 name the same components
  and paths as Section 4.
- Existing paths checked: PASS. Referenced templates, docs, tracker, token
  registry, framework doc, and dispatch wrapper exist in this worktree. This PR
  creates only this spec and edits only the EH-14 tracker row.
- Risk assessment honest: PASS. Section 8 rates the slice high-risk because the
  operational/substantive boundary is the load-bearing design decision.
