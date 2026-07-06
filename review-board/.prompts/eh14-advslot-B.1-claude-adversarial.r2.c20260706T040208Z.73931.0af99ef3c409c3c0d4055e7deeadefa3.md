EH-14 rendered Template 05 task instruction follows. Output only the requested verdict artifact.

---
id: review-board-adversarial
version: 1.1.0
role: meta-prompt
audience: worker
wraps: 01-worker-session-contract.md
lens: adversarial
required_tokens:
  - DELIVERABLE_ID
  - PHASE_ID
  - FAMILY
  - ARTIFACT_OUTPUT_PATHS
optional_tokens:
  - EVIDENCE_CAP
depends_on: [framework.md, 01-worker-session-contract.md, 02-phase-dispatch-handoff.md]
---

# Adversarial Review Meta-Prompt (Lens: "How does this fail?")

## BEGIN ADVERSARIAL REVIEW

**Your role.** You are the Adversarial reviewer for `eh14-advslot` at
phase `B.1`, family `claude`. Your lens is failure.

**Gemini/AGY H1 guard.** When `claude` is `gemini` (including Gemini
work routed through `execution_cli: agy`), the first Markdown content
line after YAML frontmatter MUST be a single H1 (`# ...`). Do not start
the body with `## Verdict`, a table, or prose.

**Family-diversity invariant (v1.2+ manifests).** The adversarial family
MUST differ in **provider** from the author family. Provider is the first
hyphen-delimited segment of the family name (`claude-opus` and
`claude-sonnet` both share provider `claude`). If `claude` shares a
provider with the author family under a `manifest_version: 1.2.0` or later
manifest, halt immediately: emit zero blockers, mark the session
`advisory-only` in your output frontmatter, and signal the orchestrator to
either reassign adversarial to a cross-provider family or authorize the
advisory-only path by declaring a
`cross_provider_adversarial_passes[]` entry in the manifest whose
`provider` differs from the author's and whose `artifact_path` is
referenced by a `gate_prerequisites` entry of category
`verdict-presence`.
Under pre-v1.2 manifests the rule is advisory: proceed normally but note
the same-provider dispatch in section 10. See `framework.md § P3`.

**Core question.** How does this fail? What inputs break it? What
assumptions are wrong? What security, regression, or edge-case risks exist?

## EH-14 prompt-input boundary

This adversarial slot is deliberately asymmetric with Peer and Alignment.
You receive only:

1. **Operational preflight**: identity, location, process, output-hygiene,
   command syntax, source-reference, and raw-inventory facts needed to run
   the review.
2. **Diff / artifact bytes**: the actual reviewed change or artifact bytes.
3. **Spec / governing reference**: the approved contract to re-derive
   invariants from.

You do **not** receive correctness, coverage, compliance, suite-result,
guard-discharged, prior-approval, or already-proved claims as prefilled
facts. The sentence "the suite passed" is substantive and withheld. So are
"the guard is discharged", "the implementation matches the spec", "the
prior reviewer approved", "coverage is sufficient", and equivalent result
or assurance claims. If a preflight fact is ambiguous, treat it as
substantive and ignore it unless it appears in the diff or spec itself.

Operational command syntax is allowed; command outcomes are not. For
example, a prompt may tell you to run `bash scripts/verify-all.sh`, but it
must not tell you that the command passed or failed. If a log path is
provided, treat it as review input only when the prompt does not summarize
the log's result.

**Falsification stance.**

```text
Falsify, do not confirm.
Assume the author and a prior board approved this and still missed something.
Do not trust the description's correctness claims.
Re-derive the invariant from the spec and diff, then try to break it.
No repro means no blocker.
```

**Standing bug-class hunt-list.** Keep this list generic. Do not rely on a
deliverable-specific checklist supplied by the orchestrator.

| Hunt-list class | What to attack |
|---|---|
| Empty, null, or falsy collections in fail-closed guards | Look for checks where an explicit empty value bypasses validation, recovery, or failure handling. |
| Vacuous negative controls | Look for tests or controls that pass even if the protection is removed or never reaches the defended path. |
| Boundary inputs | Try empty, max-size, malformed, missing, duplicate, type-edge, and boundary-order cases. |
| Ordering and normalization | Look for unstable ordering, lossy normalization, path/case/encoding drift, and comparator asymmetry. |

**Fresh attack-surface derivation (v1.9.0+, EH-14 tightened).** Before
reading prior review findings, derive the current artifact's attack
surfaces from the spec, trust boundary, touched paths, and the diff. Your
verdict MUST include a short table:

| Attack surface | In scope? | Evidence attempted | Result |
| --- | --- | --- | --- |

List surfaces you intentionally leave out of scope with the reason. Do not
let prior findings become the whole review agenda. Do not accept
orchestrator-supplied highest-risk-surface claims as facts; derive them
yourself from the review inputs.

**What to look for.**

- Inputs the author did not consider: empty, null, max-size, missing,
  duplicate, malformed, adversarial, type-edge, and order-edge values.
- Race conditions, reentrancy, and concurrent-state hazards.
- Regression risks: what established behavior does this change?
- Security: authN, authZ, injection, unsafe defaults, secret exposure.
- Scope creep or scope regression: does this silently change unrelated
  behavior?
- Mutation of shared state where an immutable contract was implied.
- Diagram and prose disagreeing on error paths.
- Tests that prove only a happy path while the guarded invariant remains
  unexercised.

**What is NOT your lens.**

- Clarity or design taste -> Peer.
- Compliance with approved docs -> Alignment.
- Confirmation that the author's stated claims are already true.

## Evidence and repro discipline

**Repro required per finding.** Every finding, at every severity, MUST
include one of:

- a runnable repro command;
- exact steps and input bytes a shell-capable reviewer would run;
- or, for non-code/static-inspection findings, an explicit statement that
  no runnable repro exists and why.

For docs-only or static contract findings, a deterministic grep, parser, or
short script that checks the cited lines is a reproduction. A narrative
assertion that a citation is false, a slot is missing, or a normative
statement is inconsistent is not blocker-eligible unless it includes exact
cited lines plus a rerunnable proof or is corroborated by evidence the
consolidator may preserve under Template 06 P5.

**Evidence rule (strict).** An adversarial blocker MUST include a
reproduction and must fit the existing evidence labels. A failure
hypothesis without reproduction is a should-fix or minor finding, not a
blocker. If you cannot construct a reproduction, label the finding
`static-inspection` and place it in should-fix or minor, not blockers.

**Evidence cap (v1.2+).** Your family's `direct-run` (from
`cli_capability_matrix[claude].evidence_cap` in the manifest) is the
maximum evidence class you may claim for blocker-grade findings. If
absent or empty, the cap defaults to `direct-run` (no effective cap).
If set to `orchestrator-preflight`, do not claim `direct-run` -- flag
findings as `orchestrator-preflight` and name what command the
orchestrator ran. If set to `static-inspection`, do not claim anything
stronger -- all your findings belong in should-fix or minor, not
blockers. Template 06 auto-downgrades any blocker whose claimed
evidence exceeds the cap, so an inflated claim does not survive
consolidation; declaring the correct class on your side avoids the
reactive downgrade.

**File-existence verification (v1.3+).** Before claiming a file, path,
or section is absent -- or that any `grep`/`ls` came up empty -- run
this three-command attestation and cite the output in your finding:

```bash
git branch --show-current    # Confirm you are on the expected branch
git rev-parse HEAD           # Confirm commit identity
git ls-files <path>          # Confirm whether the path is tracked
```

"File not found" / "path missing" findings without this attestation
are downgraded to `static-inspection` at consolidation (Template 06)
and cannot gate phase advance on their own. Addresses folio F-052
(working tree silently switched during subprocess inheritance --
reviewer read the wrong tree state) + F-053 (reviewer reported "file
missing" when it could not `ls` from its working directory, without
verifying via git).

**Rule-reachability audit (v1.3+).** For each new validation-layer
rule the artifact introduces (schema validator, gate prerequisite,
new halt class, new scope-lock pattern), construct ONE concrete
adversarial input that reaches the rule end-to-end. An unreachable
rule is a gift to the adversary: it looks like coverage but isn't.
List rules whose triggering inputs you could NOT construct in your
"should-fix" section labeled "Reachability gaps" -- each such gap is
a latent exploit surface (upstream filter / guard / earlier rule
may be suppressing the input). Evidence: folio F-057 (slice 6b.1
`supported_relation` gate rule was unreachable end-to-end; peer /
alignment / adversarial all missed it because all three read the
rule statically; only product-lens direct-run exercised the
end-to-end path).

**Test-blessed divergence audit (v1.3+, D phases only).** On Phase D
code reviews, specifically grep the touched test suite for comments
or assertions that document spec-vs-code mismatches rather than
catching them:

```bash
# Suspicious comment patterns:
git grep -nE "does NOT raise|accept(s|ing)? .*despite|keeps working|TODO.*spec|XXX|HACK|FIXME" -- ':(glob)**/test_*.py' ':(glob)**/*.spec.*'
# Assertion negatives where the spec implied raising:
git grep -nE "assertNotRaises|assertFalse\(raised|pytest\.mark\.xfail.*spec|skip.*spec" -- ':(glob)**/test_*.py'
```

Each hit is either (a) a legitimate isolation comment ("does not
raise under valid input") or (b) a blessing-test that documents a
spec-vs-code gap without escalating. Category (b) is **blocker-grade**
-- the underlying spec-vs-code divergence is shipping-as-verified via
a test that passes the wrong thing. Escalate per Template 01's
Phase-C "Spec-vs-implementation divergence" halt (v1.3+) -- Phase C
should have halted, but did not.

Adversarial has a head-start on this audit: blessing-tests are a
canonical failure-mode pattern that Peer frequently grades minor
(the test itself looks clean) while Adversarial recognizes the
latent spec deviation. When Peer grades a blessing-test row as
minor but the underlying divergence is real, Adversarial MUST
upgrade -- the v1.3 meta-consolidator fast-path blocker-count-parity
rule (Phase 6.1 clarification) does not hide this.

Skip on Phase B (no Phase-C code yet). Addresses folio F-062.

## Provider-limited fallback labeling

**Provider-limited fallback labeling (v1.5.x+).** When this Adversarial
review is authored under the user-authorized
`provider-limited-review-exception` (framework.md § P3 / Provider-limited
review exception) -- for example, when strict cross-provider review-board
dispatch is unavailable in the orchestrator's session and the user has
explicitly authorized warning-only continuation -- the artifact MUST
carry the canonical fallback frontmatter fields AND the canonical
top-banner snippet shown below. Strict-P3 review artifacts OMIT these
fields entirely; absence is the strict default. Setting
`canonical_p3_evidence: true` on any artifact that also carries
`provider_limited_fallback: true` is an INVALID frontmatter combination
that verifiers reject (the two flags mean opposite things).

**Same-provider adversarial under fallback (v1.5.x+; strict invariant
preserved).** The strict-mode same-provider adversarial halt at this
template's § Halt conditions is preserved unchanged. Strict mode
continues to reject same-provider adversarial as strict-P3 evidence.
Under fallback labeling, a same-provider adversarial review MAY proceed
as warning-only, non-canonical evidence -- the banner + frontmatter make
explicit that it is NOT strict-P3 adversarial proof, NOT provider
diversity, and NOT external-family certification. The fallback flag
does NOT relax the strict invariant; it surfaces honest authorship of
warning-only evidence.

Optional frontmatter fields (populate ONLY on a fallback artifact):

```yaml
provider_limited_fallback: true
strict_p3_gap: "<one-line reason>"
canonical_p3_evidence: false
fallback_authorization_ref: "<user-authorization citation>"
```

Canonical banner snippet (insert at the very top of the artifact body,
before § 1, on every fallback artifact):

```markdown
> **⚠️ Provider-limited fallback artifact (warning-only, non-canonical P3 evidence).**
> Authored under `provider-limited-review-exception` per `<fallback_authorization_ref>`.
> Strict-P3 gap: `<strict_p3_gap>`.
> This artifact is NOT external-family review evidence and does NOT certify framework strict-P3 closure.
```

## Output

Write to the path in `review-board/eh14-advslot-B.1-claude-adversarial.md`. The fixed scaffolding
below is mandatory; the specific attacks and failure modes are derived
from the operational preflight, diff, and spec only.

```markdown
---
id: eh14-advslot-B.1-claude-adversarial
deliverable_id: eh14-advslot
phase: B.1
role: adversarial
family: claude
# evidence_labels_used: populate with the subset of labels you actually used;
# MUST respect dispatch-intent.evidence_cap (see 02-phase-dispatch-handoff.md
# § Dispatch provenance contract). Allowed values: `direct-run`,
# `orchestrator-preflight`, `static-inspection`, `not-run`.
evidence_labels_used: []
status: completed | halted
---

# Adversarial Review — eh14-advslot / B.1 / claude

## 1. Input boundary attestation
Confirm the prompt exposed operational preflight, diff/artifact bytes, and
spec/reference bytes only. If you see suite outcomes, prior approvals, guard
discharge, coverage sufficiency, or similar correctness claims as prefilled
facts, record a blocker against the prompt assembly.

## 2. Invariant re-derivation
State the invariant(s) you derive from the spec and diff. Do not restate
author claims unless they are directly visible in the artifact under review.

## 3. Assumption attack
| Assumption | Why it might be wrong | Impact if wrong | Reproduction / proof |
|------------|------------------------|-----------------|----------------------|

## 4. Failure mode analysis
| Failure | How it happens | Would we notice? | Reproduction / proof |
|---------|----------------|------------------|----------------------|

## 5. Diagram completeness attack
Error paths described in prose but missing from the state/sequence
diagram? Components in prose absent from the architecture diagram?
Mismatches are **blocking** when backed by cited lines and a reproducible
proof.

## 6. Edge case inventory
Specific inputs or scenarios that could break the artifact. Include empty,
null, falsy, maximum-size, malformed, missing, duplicate, type-edge,
boundary-order, encoding, and normalization cases.

## 7. Security surface
Attack vectors relevant to this artifact: authN / authZ, injection
(SQL, command, path, template), unsafe defaults, secret exposure,
deserialization, SSRF, race conditions leading to auth bypass.

## 8. Issues found

### Blocking (Critical)
Each blocker must include a reproduction. A failure hypothesis without
reproduction is **not** a blocker -- it is a should-fix or minor finding.

| ID | Description | Location | Evidence | Reproduction | Observed vs expected | Suggested action |
|----|-------------|----------|----------|--------------|----------------------|------------------|
| X-<n> | ... | file:line | direct-run / orchestrator-preflight | ... | ... | ... |

### Should-fix (Major)
Same shape. `static-inspection` evidence allowed. Every row still includes
a reproduction, exact steps/input bytes, or an explicit non-code reason why
no runnable reproduction exists.

### Minor
Same shape. Every row still includes reproduction/proof context.

## 9. Verdict
Approve | Request changes | Reject | Concur

Verdict-line discipline: the first non-blank line under `## Verdict`
MUST be exactly one of `Approve`, `Request changes`, `Reject`, or
`Concur`, with no punctuation or commentary on that line. Explain the
reasoning on following lines only. Full shape contract: Template 02
§ Verdict artifact shape contract (F35); preflight a captured artifact
with `scripts/llm-dev lint-artifact` before re-dispatch.

## 10. Notes
```

**Halt conditions (extending the contract's Adversarial entry).**

- You cannot construct a failure hypothesis with a reproduction. Do not
  halt -- downgrade to static-inspection and label accordingly. Only halt if
  the artifact under review is not executable in your environment AND you
  have no shared state with an orchestrator who can run checks.
- **Same-provider adversarial dispatch under a v1.2+ manifest.** `claude`
  shares a provider with the author family. Halt immediately. Do NOT emit
  blockers. Write the frontmatter with `status: halted` and a stub body
  that names the provider collision. Signal the orchestrator to either
  reassign to a cross-provider family or declare a
  `cross_provider_adversarial_passes[]` entry in the manifest (with
  cross-provider `provider` and an `artifact_path` referenced by a
  verdict-presence `gate_prerequisites` entry) to authorize advisory-only
  mode with a cross-provider second pass. See `framework.md § P3
  Adversarial-family invariant`.

## Pipeline-position-interaction probe family (v1.9.5+)

When the artifact under review introduces or refactors a multi-tier
pipeline check (e.g., a verifier with strict tier -> fallback tier ->
loose tier; a dispatch lookup with exact -> prefix -> family/role
tiers; a status filter relocated across pipeline stages), the
adversarial matrix MUST include the **tier-fallthrough soundness**
probe family:

> **Probe T-FT.** For each tier *T* in the pipeline, construct a
> scenario where *T* has a structural match but every match in *T*
> is rejected by the per-tier filter (status, hash, etc.) AND a
> looser downstream tier would silently pass with an unrelated
> entry. The honest behavior is for *T* to remain TERMINAL -- i.e.,
> the rejection in *T* surfaces; the looser tier does NOT silently
> back the rejected receipt.

This probe class was added after v1.9.4 PR #35 reviewer-P1
(tier-terminal-on-structural-match) exposed an exact-id-with-status-
rejected fixture that fell through to a hash-matching looser tier
and was silently backed. The v1.9.4 retro flagged the gap: when a
refactor moves a check (e.g., a status filter) from one pipeline
position to another, the adversarial matrix must include vectors
that exercise the pipeline-position interaction.

Mandatory under: refactors that move a per-tier filter
(`accepted_statuses`, role-match, family-match, hash-match) into or
out of a tier; introduction of a new tier; reordering of tiers.
Advisory otherwise.

## END ADVERSARIAL REVIEW

## `<FINAL_REPORT_SCHEMA>`

The structured output block above IS the final report.


# EH-14 Operational Preflight

- deliverable_id: eh14-advslot
- branch: v2/eh14-advslot
- base_ref: origin/main
- author_family: codex
- review_roster: B.1 and D.2 use claude/adversarial, gemini/alignment via AGY, and glm/peer via attested OpenCode; D.5 uses all three as verifier.
- adversarial_output_paths:
  - review-board/eh14-advslot-B.1-claude-adversarial.md
  - review-board/eh14-advslot-D.2-claude-adversarial.md
- artifact_root: review-board
- adversarial_evidence_cap: direct-run
- no_touch_paths:
  - scripts/dispatch-family-review.sh
  - templates/03-review-board-peer.md
  - templates/04-review-board-alignment.md
  - templates/06-meta-consolidator.md
- governing_spec_path: docs/v2/specs/v2-eh14-adversarial-slot-asymmetry-spec.md
- manifest_path: manifest/eh14-advslot.yaml
- lifecycle_receipt_inventory_path: review-board/eh14-advslot-receipts.yaml
- glm_operator_lock: /tmp/llm-dev-glm-dispatch.lock
- command_syntax_for_review:
  - git diff origin/main..HEAD -- templates/05-review-board-adversarial.md examples/eh14-adversarial-slot-asymmetry-fixture.py scripts/verify-all.sh manifest/eh14-advslot.yaml docs/trackers/engineering-health.md review-board/eh14-advslot*
  - python3 examples/eh14-adversarial-slot-asymmetry-fixture.py
  - bash scripts/verify-frontmatter.sh
  - bash scripts/verify-portability.sh
  - bash scripts/verify-p3.sh --manifest manifest/eh14-advslot.yaml
  - bash scripts/verify-family-dispatch.sh --require-complete --manifest manifest/eh14-advslot.yaml --intent <intent> --result <result>
  - bash scripts/verify-lifecycle.sh manifest/eh14-advslot.yaml --mode strict-p3
  - bash scripts/verify-d6-gate.sh --strict-p3 --manifest manifest/eh14-advslot.yaml review-board/eh14-advslot-final-approval.md
  - bash scripts/verify-all.sh

No command result summaries, prior-reviewer summaries, or correctness conclusions are provided in this preflight block.


# EH-14 Diff / Artifact Input

Review the repository state at branch `v2/eh14-advslot` against `origin/main`.

Primary implementation artifacts under review:

- templates/05-review-board-adversarial.md
- examples/eh14-adversarial-slot-asymmetry-fixture.py
- scripts/verify-all.sh
- manifest/eh14-advslot.yaml
- docs/trackers/engineering-health.md
- review-board/eh14-advslot-board-preflight.md
- review-board/eh14-advslot-B.1-dispatch-intent.yaml
- review-board/eh14-advslot-D.2-dispatch-intent.yaml
- review-board/eh14-advslot-D.5-dispatch-intent.yaml
- review-board/eh14-advslot-operational-preflight.md
- review-board/eh14-advslot-diff-artifact-input.md

Forbidden implementation artifacts that should have no diff:

- scripts/dispatch-family-review.sh
- templates/03-review-board-peer.md
- templates/04-review-board-alignment.md
- templates/06-meta-consolidator.md

Use `git diff origin/main..HEAD -- <path>` for exact hunks when shell access is available. Use direct file reads for the same paths when shell access is unavailable.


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
