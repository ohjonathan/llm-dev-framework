---
id: framework-integrity-remediation-spec
deliverable_id: framework-integrity-remediation
role: spec-author
family: claude-opus
version: 1.0
status: draft-for-review
risk_level: high
target_release: v1.4.1
phase: A
depends_on:
  - docs/handoffs/2026-04-24_framework-integrity-remediation-kickoff.md
  - docs/proposals/2026-04-24_framework-integrity-remediation-scope.md
  - frameworks/llm-dev-v1/docs/framework-integrity-remediation-build-plan.md
  - docs/drafts/2026-04-24_codex-framework-noncompliance-remediation-report.md
  - docs/drafts/2026-04-24_codex-framework-noncompliance-transcript-excerpts.md
  - docs/drafts/2026-04-24_codex-noncompliance-attestation-fresh-opus.md
  - docs/drafts/2026-04-24_codex-noncompliance-attestation-gemini.md
  - frameworks/llm-dev-v1/framework.md
  - frameworks/llm-dev-v1/playbook.md
---

# Spec v1.0 — framework-integrity-remediation

## 1. Overview

This deliverable amends `llm-dev-v1` to close the four framework-integrity
defects exposed by the 2026-04-24 Codex noncompliance incident: ambiguous
"framework use" wording, archive/retro artifacts that imply compliant
closure without backing gates, incident-report drafts that depend on local
transcript evidence and self-attestation, and a missing mechanical check
that rejects hollow `framework lifecycle` claims. The amendment is
patch-shaped — it adds doctrine (a new principle P18 with a user-facing
extension paragraph), canonical mode-label vocabulary, five template
patches (`templates/00`, `02`, `08`, `09`, `13`), and a single new
mechanical verifier (`scripts/verify-lifecycle-claim.sh`) wired into
`verify-all.sh` with seven regression fixtures. It does **not** change
any role definition,
phase state machine, manifest schema enum, or existing verifier signature;
the verifier consumes the existing `verify-d6-gate.sh` as a subprocess
without altering it. Target release: **v1.4.1**, with the release line
held open per build plan §9 if Phase B/D evidence shows the implementation
surface widening past patch class.

A reviewer should be able to summarize the deliverable in one sentence:
*the framework grows a doctrine principle, a vocabulary, and a verifier
that together make it impossible to call work "framework lifecycle"
unless the lifecycle's backing artifacts exist and pass structural
checks.* Risk is rated **high** because the amendment repairs an
integrity failure: the Phase B adversarial reviewer must specifically
attack the two failure shapes Gemini's prior pass identified (label-only
bypass and hollow-artifact bypass), and Phase D must demonstrate that
the new doctrine + verifier in effect close those shapes, not just
restate them.

## 2. Scope

### In scope

- [ ] **Cluster A — canonical lifecycle mode labels and shortcut-language
  removal.** Doctrine + prose changes in `framework.md` (new principle
  P18 + Canonical mode labels block), `playbook.md` (Mode-label
  discipline subsection + extended Failure-mode catalog),
  `README.md` (verification-table row + status note),
  `templates/00-orchestrator-runbook.md` (charter + halt class),
  `templates/02-phase-dispatch-handoff.md` (preamble `**Mode:**`
  field + transitions table), and
  `templates/13-implementation-author.md` (precondition + halt class).
- [ ] **Cluster B — archive and retrospective closure discipline.**
  `templates/08-retrospective.md` gains a top-of-document
  `## Lifecycle backing artifacts` section, a halt condition for
  hollow backing, and explicit "no framework lifecycle was run"
  language for outside-framework retros. `playbook.md` gains an
  end-of-deliverable archive paragraph.
- [ ] **Cluster C — incident-input durability and self-attestation
  rules.** `templates/09-incident-postmortem.md` gains
  `## Tier B transcript-evidence durability` and
  `## Self-attestation status` mandatory sections plus matching halt
  conditions. `framework.md` P18 incorporates the attestation rule
  for self-authored incident/remediation reports (non-author family
  required before promotion). `playbook.md` references the new
  template surface.
- [ ] **Cluster D — mechanical lifecycle-backing enforcement.**
  `scripts/verify-lifecycle-claim.sh` (new), seven
  `examples/lifecycle-claim-*.md` fixtures (new) plus the
  `examples/d6-gate-fixture-failed.md` helper fixture,
  `scripts/verify-all.sh` wiring (modify), and a single optional
  top-level `lifecycle_mode` field added to
  `manifest/deliverable-manifest.schema.yaml` (with a
  demonstrating line in `manifest/example-user-facing-manifest
  .yaml`). The verifier asserts structural and semantic content
  — required fields, valid phase markers, non-empty canonical
  values, ≥3 distinct family verdicts on Phase B, ≥1 Product
  verdict per executed Phase B user-facing review board plus the
  D.2 Product verdict when `user_facing: true`, and a clean D.6
  gate via subprocess to `verify-d6-gate.sh`.

### Out of scope (with rationale)

- **Product-commit recovery.** The five non-framework-certified
  product commits (`723e4c4`, `8e67811`, `c7de10e`, `664a210`,
  `58c9745`) and the uncommitted Phase 5 health-probe work belong
  in a separate product-recovery memo. The remediation report's
  §14 explicitly separates these two surfaces; conflating them
  would fail this amendment's central rule.
- **`v1.5` spinoff or extraction work.** Tracked separately; no
  mechanical dependency on this amendment.
- **Unrelated `v1.4.1` patch candidates.** Admitted only when
  Cluster D mechanically requires them. None identified during
  Phase A authoring.
- **New johnny-os feature work.** Out by construction; this is a
  framework amendment, not a product slice.
- **Manifest schema extensions beyond a single optional
  `lifecycle_mode:` top-level field.** A larger schema rework would
  break `manifest_version` enum widening expectations; the
  optional-field approach preserves backward compatibility for
  v1.0–v1.3 manifests.

## 3. Dependencies

### Prerequisites (already satisfied)

- The four `docs/drafts/2026-04-24_*` source artifacts (remediation
  report, transcript excerpts appendix, fresh-Opus attestation,
  Gemini attestation) are present in this clean worktree per
  Phase 0. The Gemini Adversarial-lens attestation returned
  `ATTEST WITH CONDITIONS`; both P2 mitigations (structural
  validation depth + label-must-be-tied-to-backing) are applied in
  the report's §13 and inherited by this spec.
- Pre-incident framework anchor at `265eacd` (lifecycle table,
  P3 cardinality, P9 final-approval gate).
- Current remediation doctrine at `b27053c` (no framework-defined
  shortcut mode).
- `python3 + pyyaml` runtime is already required by
  `verify-family-dispatch.sh` and `check-handoff.sh`. The new
  verifier inherits this dependency without raising the prereq
  floor (README "Prerequisites" already lists it).

### Blockers

- None. No external sign-offs, no new tooling installs, no
  cross-deliverable coordination.

### Mitigations for soft dependencies

- The verifier expects retro frontmatter to be parseable YAML.
  Existing retros under `docs/retros/` already satisfy this; new
  retros authored under the patched Template 08 inherit the shape
  by construction.
- The `verify-d6-gate.sh` script signature (one positional path
  argument) is stable across v1.2–v1.4. Should it change in a
  future minor release, the new verifier's subprocess call is
  the only adapter point.

## 4. Technical Design

Each component below names its target file, its CREATE/MODIFY/DELETE
disposition, the implementation approach, and the constraints a
Phase C author must honor.

### 4.1 `frameworks/llm-dev-v1/framework.md` — MODIFY

**Purpose.** Anchor the doctrine. Add a "Canonical mode labels"
block under the existing "Phase state machine" section, and append
a new principle **P18 — Lifecycle-backing integrity** after the
current P17.

**Approach.**

1. After the "Phase state machine" section and before the
   "Principles" header, insert a new subsection
   `## Canonical lifecycle mode labels`. Body:

   - `framework lifecycle` — the deliverable runs the full A → B →
     C → D → E lifecycle as defined by P3 / P4 / P5 / P9 / P10 and
     produces every backing artifact (Phase A spec, Phase B canonical
     verdict, ≥3 Phase B family verdicts from distinct non-author
     families, Phase D.3 canonical verdict, Phase D.5 verifier
     output, Phase D.6 final-approval-gate). This is the only label
     under which a deliverable may use the words "framework lifecycle"
     or claim framework certification.
   - `outside-framework direct implementation` — the deliverable
     ships code, tests, or documentation without running the
     framework lifecycle. Workers may use the framework's
     reference docs (`framework.md`, `playbook.md`) for guidance,
     but archive logs, retros, and incident reports authored under
     this label MUST NOT use framework-execution wording.
   - `product-recovery review` — a retroactive review of work that
     was originally produced under a non-framework process (the
     johnny-os product commits in scope here are the canonical
     example). Recovery review documents which commits or artifacts
     are being reviewed, applies whichever lens(es) the recovery
     plan authorizes, and explicitly disclaims framework
     certification of the reviewed work.

2. Append `### P18 — Lifecycle-backing integrity (v1.4.1+)` after
   the existing P17 block. Body:

   > A deliverable that claims `framework lifecycle` MUST produce
   > every backing artifact named in the canonical-mode-labels
   > definition. Templates 08 (retrospective) and 09 (incident
   > postmortem) require the artifact paths to be cited in
   > frontmatter or in a top-of-document section; mechanical
   > enforcement lives in `scripts/verify-lifecycle-claim.sh`. The
   > verifier rejects:
   >
   > - missing files at any cited path,
   > - frontmatter with the wrong role / phase / status,
   > - hollow canonical values (empty strings, whitespace-only
   >   bodies, `TBD`, `<TODO>`, `none`, `n/a`),
   > - fewer than three distinct family verdicts at Phase B,
   > - a non-PASSING D.6 gate (delegated to `verify-d6-gate.sh`).
   >
   > Self-authored incident or remediation reports (the author is
   > also the orchestrator that produced the work under review) MAY
   > NOT be promoted out of `docs/drafts/` to a governing-input role
   > until at least one **non-author-family** attestation is
   > committed beside them. "Non-author family" mirrors P3's
   > provider-distinct rule: a Codex-authored report attested by
   > another Codex session does not satisfy the rule; an attestation
   > from `claude-opus`, `gemini`, or another distinct provider
   > family does. v1.4.1 ships the doctrine, the template-field
   > requirement, and the verifier's presence-check on the
   > postmortem itself. The mechanical promotion-gate that scans
   > Phase 0 artifacts for citations to postmortems lacking
   > non-author attestations is deferred to a later patch (see §5
   > Open Question 5.5).
   >
   > Where the deliverable's manifest carries `user_facing: true`
   > (P3 user-facing extension; Template 19), the lifecycle backing
   > also requires a Product verdict for **every executed
   > user-facing Phase B review board** (each Phase B round
   > dispatched under Template 19 — the framework's actual
   > artifact model produces one Product verdict per executed
   > board/round, e.g., `<deliverable>-B.1-<family>-product.md`,
   > `<deliverable>-B.1-r4-<family>-product.md`, …, plus a
   > `<deliverable>-B.2-<family>-product.md` if a separate B.2
   > board is dispatched), **plus the Phase D.2 Product verdict**.
   > The retrospective records every executed-board Product
   > verdict path under the `## Lifecycle backing artifacts`
   > section; the verifier rejects a `framework lifecycle` claim
   > on a user-facing deliverable that omits a Product verdict for
   > any executed user-facing Phase B board, or that omits the
   > Phase D.2 Product verdict. Provider-distinctness is NOT
   > required for the Product verdict (Template 19 § "… may be the
   > same as one of the three engineering families, provided the
   > Product review runs in a separate worker session under P10").
   >
   > Provenance: 2026-04-24 noncompliance incident
   > (`b27053c` anchor; remediation report §13 defects 6 + 7).

**Constraints.**

- Do not move existing P1–P17 numbering. P18 is appended.
- Do not edit the existing "Phase state machine" diagram or the
  Roles table.
- Provenance comment on P18 cites the remediation report by path
  (kebab-case rules for backreference per P12).

### 4.2 `frameworks/llm-dev-v1/playbook.md` — MODIFY

**Purpose.** Operator-facing prose for mode discipline.

**Approach.**

1. Under "Running a phase — orchestrator's fixed loop", append a
   subsection `## Mode-label discipline (v1.4.1+)`. Body:

   - The orchestrator's first action on a new deliverable is to
     declare a canonical mode label in the dispatch preamble (see
     `templates/02-phase-dispatch-handoff.md` § BEGIN DISPATCH
     PREAMBLE).
   - Forbidden phrases as substitutes for `framework lifecycle`:
     `framework discipline`, `lightweight framework`, `shortcut
     mode`, `framework-aware build`, `framework-guided
     implementation`, `framework execution discipline`. The
     verifier in §4.9 enforces this list with NFKC-normalized,
     word-boundary-anchored regex.
   - Mid-deliverable mode change requires HALT + user
     authorization. An orchestrator may not silently downgrade a
     `framework lifecycle` deliverable to `outside-framework
     direct implementation` after Phase A has dispatched.
   - Archive logs that use framework-execution wording MUST cite
     the deliverable's Phase B canonical verdict, Phase D.3
     canonical verdict, Phase D.5 verifier output, and Phase D.6
     final-approval-gate paths. A log without those citations
     either runs under `outside-framework direct implementation`
     and says so explicitly, or it fails `verify-lifecycle-claim
     .sh --archive-log <path>` and must be rewritten before
     commit.

2. Extend the "Failure-mode catalog" table with a new row at
   the end:

   | Failure mode | What goes wrong | Framework remediation |
   |---|---|---|
   | Process substitution (framework lifecycle claimed without gates) | Orchestrator describes the deliverable as framework-governed while skipping Phase B / D.3 / D.5 / D.6 | P18 + `templates/02` `**Mode:**` field + `scripts/verify-lifecycle-claim.sh` |

3. Under "Halt circuit breaker", reference the new halt classes
   `process-substitution` (orchestrator) and `mode-substitution`
   (implementation author) so operators see them in the catalog.

**Constraints.**

- Do not edit the existing "External family dispatch (v1.3+)",
  "Pre-A entry-point selection", or "Parallel execution" sections.
- The Failure-mode catalog row uses the table format already
  present in the file; do not introduce new column headings.

### 4.3 `frameworks/llm-dev-v1/README.md` — MODIFY

**Purpose.** Discoverability + verification-table currency.

**Approach.**

1. Update the front-matter status note to reference v1.4.1 as the
   intended release tag for this amendment, with the release SHA
   stamped `TBD` until merge per release discipline §1.2.
2. Append one row to the Verification table (between
   `verify-watch-item.sh` and `verify-self-review-caveat.sh` or
   at the end — pick the position that preserves alphabetical
   grouping):

   | `verify-lifecycle-claim.sh` (v1.4.1) | parses a Template-08 retro or session-archive log; asserts mode-label canonical, lifecycle-backing artifacts present + structurally valid (≥3 family verdicts at Phase B, ≥1 Product verdict per executed Phase B user-facing review board plus the D.2 Product verdict when `user_facing: true`, D.6 PASSED via `verify-d6-gate.sh` subprocess), forbidden-phrase grep clean for `outside-framework` mode. Per-deliverable: `bash scripts/verify-lifecycle-claim.sh --retro <path>`. Bundle regression runs seven fixtures under `examples/lifecycle-claim-*.md`. |

**Constraints.**

- Do not change the bundle-version banner (`v1.2.0`) — that updates
  in a separate release-stamp commit per release discipline §1.2.
- Do not introduce new prerequisite items in the "Prerequisites"
  section; python3 + pyyaml is already listed.

### 4.4 `frameworks/llm-dev-v1/templates/00-orchestrator-runbook.md` — MODIFY

**Purpose.** Make mode declaration an orchestrator charter item.

**Approach.**

1. In the Charter paragraph, append: "The orchestrator declares
   a canonical mode label (`framework lifecycle`,
   `outside-framework direct implementation`, or
   `product-recovery review`) at deliverable open and records it
   in the tracker's first row. Switching modes mid-deliverable
   requires user authorization."
2. Extend the Halt-handling classification list to add:
   - `process-substitution` — the orchestrator notices framework
     wording on work that has not produced lifecycle backing.
     Remediation: halt; relabel the deliverable to
     `outside-framework direct implementation` (with user
     authorization) or freeze and dispatch the missing phases.

**Constraints.**

- Do not add new required tokens to the front-matter
  `required_tokens` list; the mode label flows in via the
  existing tracker-row schema.
- Preserve the existing `## Orchestrator final report schema`
  block unchanged.

### 4.5 `frameworks/llm-dev-v1/templates/02-phase-dispatch-handoff.md` — MODIFY

**Purpose.** Make the mode label visible to every worker dispatch.

**Approach.**

1. In the `## BEGIN DISPATCH PREAMBLE` block, immediately below
   the line `**Family:** `<FAMILY>`` and above the
   `### Runtime facts (orchestrator-verified)` heading, insert:

   ```
   **Mode:** <MODE_LABEL>   <!-- one of: framework lifecycle | outside-framework direct implementation | product-recovery review -->
   ```

2. Add a new subsection `### Allowed mode transitions` after the
   "Halt conditions for `<ROLE>`" subsection. Body:

   - `framework lifecycle` → `outside-framework direct
     implementation`: requires HALT + user authorization. The
     orchestrator records the authorization in the tracker as
     `orchestrator-preflight` evidence with the user's directive
     quoted verbatim.
   - `outside-framework direct implementation` → `framework
     lifecycle`: requires HALT + Phase A re-dispatch. Pre-existing
     code/tests do not satisfy Phase A's "spec authored under
     Template 12" requirement; a new spec must run.
   - `product-recovery review` is its own track. Transitions in or
     out require HALT + user authorization with explicit recovery
     plan citation.

3. Add `MODE_LABEL` to the `optional_tokens` frontmatter list
   (optional because the field has a default of `framework
   lifecycle` for v1.4.1+ adopters; legacy adopters see a sane
   default rather than a hard break).

**Constraints.**

- Do not move the `### Read before acting (in order)` block.
- Do not modify the v1.3+ external dispatch contract or the
  v1.4+ M5/M8 fields.

### 4.6 `frameworks/llm-dev-v1/templates/08-retrospective.md` — MODIFY

**Purpose.** Make every retro carry verifiable closure evidence.

**Approach.**

1. Inside the inlined retrospective markdown body schema, immediately
   under `# Retrospective — <DELIVERABLE_ID>` and above
   `## Context (2 sentences)`, insert a new mandatory section
   `## Lifecycle backing artifacts`. Body schema:

   ```yaml
   mode_label: <framework lifecycle | outside-framework direct implementation | product-recovery review>
   user_facing: <bool>   # mirrors manifest user_facing; default false
   phase_a_spec_path: <path or "n/a (outside-framework)">
   phase_b_canonical_verdict_path: <path or "n/a">
   phase_b_family_verdicts:
     - <path>   # family 1 (≥3 distinct families required when mode_label = framework lifecycle)
     - <path>   # family 2
     - <path>   # family 3
   phase_b_product_verdict_paths:   # one entry per executed user-facing Phase B review board/round; ≥1 entry required when user_facing: true
     - <path>            # e.g., <deliverable>-B.1-<family>-product.md (round 1)
     - <path>            # e.g., <deliverable>-B.1-r4-<family>-product.md (additional rounds, if executed)
     # Add one entry per executed user-facing Phase B board or round.
     # If a separate B.2 board is dispatched, list its Product verdict here too.
   phase_d2_product_verdict_path: <path or "n/a (user_facing: false)">   # required when user_facing: true
   phase_d3_canonical_verdict_path: <path or "n/a">
   phase_d5_verifier_output_path: <path or "n/a">
   phase_d6_final_approval_path: <path or "n/a">
   ```

2. Add prose after the schema block:

   > When `mode_label: outside-framework direct implementation`,
   > the section MUST instead state explicitly: "no framework
   > lifecycle was run; this retro records observation only and
   > does not certify closure." All path fields MAY be `n/a`.
   > When `mode_label: product-recovery review`, the section MUST
   > cite the prior commits or artifacts the recovery covers
   > (commit SHAs or artifact paths) and disclaim framework
   > certification of those underlying commits.
   >
   > When `user_facing: true`, the `phase_b_product_verdict_paths`
   > list MUST be non-empty: it carries one path per executed
   > user-facing Phase B review board/round (`B.1`, any `B.1-rN`
   > rounds, plus a separate `B.2` board's Product verdict if
   > dispatched). Every cited path MUST resolve to an existing
   > Product verdict file whose frontmatter matches Template 19's
   > documented shape (`role: review-board-product`,
   > `lens: product`, `status` enum: `completed` | `halted`).
   > `phase_d2_product_verdict_path`
   > MUST resolve to an existing Product verdict file (the Phase
   > D.2 Product verdict is non-optional for user-facing
   > deliverables). When `user_facing: false`,
   > `phase_b_product_verdict_paths` MAY be empty and
   > `phase_d2_product_verdict_path` MAY be
   > `n/a (user_facing: false)`. The verifier branches on this
   > field; an FL retro that declares `user_facing: true` without
   > ≥1 resolvable Phase B Product entry, or without a resolvable
   > D.2 Product entry, fails with a `missing-product-verdict`
   > diagnostic.

3. Extend the "Halt conditions (extending the contract's retro
   entry)" list with:

   - The retrospective claims `mode_label: framework lifecycle`
     but one or more lifecycle-backing fields are missing,
     resolve to non-existent paths, or contain hollow values.
     Without backing the claim is non-verifiable; halt and
     escalate.
   - The retrospective claims `mode_label: framework lifecycle`
     AND `user_facing: true` but `phase_b_product_verdict_paths`
     is empty, or any cited path does not resolve to an existing
     Product verdict file (one path is required per executed
     user-facing Phase B review board/round), or
     `phase_d2_product_verdict_path` is missing or does not
     resolve to an existing file. Halt; escalate.

**Constraints.**

- Preserve the existing v1.3+ "Framework learnings (7 subsections)"
  structure.
- The new `## Lifecycle backing artifacts` section appears once
  per retrospective document (not per phase).
- The frontmatter parser the verifier uses is YAML — the schema
  block above is the *body* schema, but Field values must be
  on a single line per YAML conventions to keep `pyyaml.safe_load`
  happy when the retro body is parsed in chunks.

### 4.7 `frameworks/llm-dev-v1/templates/09-incident-postmortem.md` — MODIFY

**Purpose.** Force durable evidence + non-author attestation for
incident reports that drive framework amendments.

**Approach.**

1. Insert a new mandatory section `## Tier B transcript-evidence
   durability` between the existing §9 (Secondary findings) and
   §10 (Impact and workarounds). Body:

   - When the postmortem cites local conversation transcripts as
     evidence for a finding (i.e., the finding is supported by
     dialogue not visible in committed code or git metadata), the
     postmortem MUST include either:
     - **(a) excerpt appendix.** A companion artifact at
       `<INCIDENTS_DIR>/<INCIDENT_DATE>-<INCIDENT_SLUG>-transcript.md`
       (or a sibling path co-located with the postmortem) that
       preserves the cited excerpts verbatim with surrounding
       context; or
     - **(b) durable transcript snapshot citation.** A link to a
       repo-tracked transcript snapshot whose path the postmortem
       names by frontmatter key `transcript_snapshot_path:`.
   - Findings whose evidence rests purely on un-preserved local
     transcripts are downgraded to Tier C (interpretation) at
     review time. The downgrade is mechanical: the postmortem is
     not promoted out of `docs/drafts/` until durability is
     established.

2. Insert a new mandatory section `## Self-attestation status`
   between the new Tier-B section and §10 (Impact and workarounds).
   Body schema:

   ```yaml
   authoring_family: <claude-opus | claude-sonnet | codex | gemini | ...>
   non_author_attestations:
     - path: <path-to-attestation-file>
       reviewer_family: <family>
       lens: <peer | alignment | adversarial>
       verdict: <ATTEST | ATTEST WITH CONDITIONS | NEEDS-FIXES>
   ```

3. Prose:

   > A self-authored incident or remediation report (where
   > `authoring_family` matches the family that produced the work
   > under review) MAY NOT be promoted from `docs/drafts/` to a
   > governing-input role until `non_author_attestations` contains
   > at least one entry whose `reviewer_family` differs from
   > `authoring_family` at the **provider** level. Provider parses
   > as the first hyphen-delimited segment of the family name
   > (`claude-opus` and `claude-sonnet` share provider `claude`).
   > A self-authored Codex report attested by another Codex
   > session does not satisfy the rule.
   >
   > Promotion is the moment the report is referenced by a Phase 0
   > scope proposal, kickoff handoff, build plan, or higher
   > artifact. Until then it remains an incident draft. Mechanical
   > enforcement of this rule is a later-patch verifier's
   > forbidden-promotion gate (see §5.5).

4. Extend the "Halt conditions (extending the contract's
   investigator entry)" list with:

   - Tier B claims rely on transcripts that are not preserved as
     an excerpt appendix or named transcript snapshot. Halt; do
     not promote the postmortem.
   - The postmortem is self-authored AND `non_author_attestations`
     is empty or contains only same-provider entries. Halt; do
     not promote the postmortem.

**Constraints.**

- Preserve the existing 12-section structure (Summary, Environment,
  Symptom, Minimal repro, Narrowing, Root cause, Proposed fixes,
  Regression guard, Secondary findings, Impact and workarounds,
  Acceptance criteria, Prior-art note). The two new sections insert
  between §9 and §10, renumbering nothing — they are titled
  `Tier B transcript-evidence durability` and `Self-attestation
  status` respectively.
- The frontmatter `status:` enum (open / fix-proposed / fix-applied
  / closed) is unchanged. A new optional frontmatter field
  `governing_input: true|false` (default false) signals whether
  the postmortem is being read as amendment input; the verifier
  consults this flag.

### 4.8 `frameworks/llm-dev-v1/templates/13-implementation-author.md` — MODIFY

**Purpose.** Bind implementation work to the canonical mode label.

**Approach.**

1. In the "Critical instruction" block, append: "Implementation
   may proceed only when the dispatch preamble's `**Mode:**` field
   is `framework lifecycle`. If the preamble carries
   `outside-framework direct implementation`, you are not running
   the framework lifecycle; do not produce framework-labeled
   archive logs at session end. If the preamble carries
   `product-recovery review`, follow the recovery plan's lens
   directives and explicitly disclaim framework certification of
   the underlying work."

2. Extend the "Halt conditions (extending the contract's
   implementation-author entry)" list with:

   - `mode-substitution` — the dispatch preamble's mode does not
     match the deliverable's tracker-declared mode, OR the worker
     is asked to produce framework-labeled artifacts under a
     non-`framework lifecycle` mode. Halt and report.

**Constraints.**

- Do not modify the existing § 11 Contract-enumeration anchor
  coverage table or the M7 § 18 anchor-coverage gate text.
- Do not change the final-report schema beyond the added halt
  class entry.

### 4.9 `frameworks/llm-dev-v1/scripts/verify-lifecycle-claim.sh` — CREATE

**Purpose.** Mechanically reject hollow `framework lifecycle`
claims; enforce mode-label discipline; assert non-author
attestation for self-authored incident reports.

**Approach.**

```text
verify-lifecycle-claim.sh
├── arg parser   --retro <path> | --archive-log <path> | --postmortem <path>
│                --manifest <path> (optional cross-check)
│                --allow-warn (transitional mode; default fails hard)
├── prereq guard python3 + pyyaml; exit 2 if missing
├── parser       extract frontmatter + ## Lifecycle backing artifacts
│                section (or ## Self-attestation status for postmortems)
├── mode router  branch on mode_label
│   ├── framework lifecycle  → §validate-FL
│   ├── outside-framework direct implementation → §validate-OFW
│   └── product-recovery review → §validate-PRR
├── §validate-FL  (the strict path)
│   ├── path-existence check (every cited file must resolve)
│   ├── frontmatter validation per file (role/phase/status enum)
│   ├── hollow-value rejection (TBD/TODO/empty/whitespace/n.a.)
│   ├── ≥3 distinct families on phase_b_family_verdicts (parsed
│   │     from each verdict file's `family:` frontmatter; provider
│   │     distinct enforcement: at least one provider-distinct
│   │     family must be in the set, mirroring P3)
│   ├── §validate-FL-product (only when user_facing == true on the
│   │     retro OR --manifest <path> is supplied AND
│   │     manifest.user_facing == true)
│   │     ├── presence + non-empty list check:
│   │     │     phase_b_product_verdict_paths MUST contain ≥1
│   │     │     entry (one per executed user-facing Phase B
│   │     │     review board/round)
│   │     ├── per-entry path-existence + Template-19 frontmatter
│   │     │     validation for every entry of
│   │     │     phase_b_product_verdict_paths (role:
│   │     │     review-board-product, lens: product, status enum:
│   │     │     completed | halted)
│   │     ├── path-existence + Template-19 frontmatter validation
│   │     │     on phase_d2_product_verdict_path (REQUIRED — the
│   │     │     Phase D.2 Product verdict is non-optional for
│   │     │     user-facing deliverables)
│   │     └── on any failure: emit `missing-product-verdict`
│   │           diagnostic and FAIL with exit 1
│   ├── subprocess `verify-d6-gate.sh <phase_d6_final_approval_path>`
│   │     and FAIL on non-zero exit
│   └── forbidden-phrase grep on the retro body itself (an
│        FL retro that sneaks "shortcut mode" into the prose
│        also fails)
├── §validate-OFW
│   ├── assert the no-framework-lifecycle disclaimer is present
│   │     verbatim (or matches a small case-insensitive regex)
│   ├── forbidden-phrase grep on the document body
│   └── if `--manifest <path>` supplied, cross-check that
│        manifest.lifecycle_mode (when present) matches the
│        document's mode_label
├── §validate-PRR
│   ├── assert the document cites prior commits/artifacts being
│   │     reviewed (regex for SHA-shaped tokens or path-shaped
│   │     tokens)
│   └── assert the document explicitly disclaims framework
│        certification of the reviewed work
├── §postmortem mode (--postmortem <path>)
│   ├── parse `authoring_family` + `non_author_attestations`
│   │     from frontmatter or `## Self-attestation status` body
│   ├── assert at least one attestation whose reviewer_family's
│   │     provider segment differs from authoring_family's
│   │     provider segment
│   └── assert the document is not under `docs/drafts/` if
│        `governing_input: true`
└── exit codes  0 PASS · 1 FAIL · 2 SKIP (deps missing) · 64 usage
```

Implementation language: bash + python3 heredoc, mirroring
`verify-family-dispatch.sh` and `check-handoff.sh` style. Target
length: ≤ 350 LoC inclusive of comments and heredoc. The verifier's
forbidden-phrase list is a top-of-file constant
`FORBIDDEN_PHRASES = (...)`; future v1.4.x patches that add new
synonyms append to this list without restructuring the verifier.

**Constraints.**

- `set -euo pipefail` shebang style (matches siblings).
- Component-based path hygiene (R-26 / MIN-01) — never substring-
  match `_invalidated/`, always use repo-relative component lists.
- NFKC-normalized regex for forbidden-phrase scanning (R-24
  Unicode-label fixture pattern).
- Exit 2 (skip, not fail) when python3/pyyaml missing, mirroring
  `verify-family-dispatch.sh`.
- No new third-party dependencies. No new YAML schema files.
- One file. Do not split into a python module under `manifest/` —
  adopters' `verify-all.sh` runs from `scripts/` and the patch
  shape favors single-file enforcement.
- Provider-distinctness check is **not** applied to Product
  verdicts; Template 19 explicitly permits the Product family to
  overlap with one of the engineering families when the Product
  review runs in a separate worker session under P10.

### 4.10 `frameworks/llm-dev-v1/examples/lifecycle-claim-*.md` — CREATE (7 fixtures)

**Purpose.** Regression coverage for the verifier; exercises every
branch of the state machine including the user-facing
Product-verdict branch added by Issue 3.

**Approach.** Seven fixtures under `examples/`, each a complete
Template-08 retrospective markdown body with whichever frontmatter
+ `## Lifecycle backing artifacts` content the test exercises.

| Fixture | Mode label | Expected verifier outcome | What it exercises |
|---|---|---|---|
| `lifecycle-claim-happy-path.md` | `framework lifecycle` | exit 0 | All paths resolve; ≥3 distinct family verdicts; D.6 gate PASSED; no forbidden phrases. |
| `lifecycle-claim-hollow-artifact.md` | `framework lifecycle` | exit 1 | D.6 path declared, file exists, but the gate has a `FAILED` row — verifier subprocess to `verify-d6-gate.sh` returns non-zero; verifier reports the failed row. |
| `lifecycle-claim-missing-artifact.md` | `framework lifecycle` | exit 1 | Phase B canonical verdict path declared but the file does not exist; verifier emits `missing-artifact` diagnostic with the absent path. |
| `lifecycle-claim-label-bypass.md` | `framework lifecycle` | exit 1 | All paths set to `TBD`, empty strings, or whitespace; verifier emits `hollow-field` diagnostics row by row. |
| `lifecycle-claim-outside-framework.md` | `outside-framework direct implementation` | exit 0 | Disclaimer present verbatim; no forbidden phrases; all path fields `n/a`. |
| `lifecycle-claim-user-facing.md` | `framework lifecycle` | exit 0 | `user_facing: true`; `phase_b_product_verdict_paths` lists ≥1 user-facing Phase B Product verdict (e.g., a `B.1` round artifact under Template 19) AND `phase_d2_product_verdict_path` resolves to a D.2 Product verdict; all Template-19 frontmatter checks pass (role: review-board-product, lens: product, status enum: completed \| halted); ≥3 distinct engineering families on Phase B; D.6 gate PASSED. |
| `lifecycle-claim-missing-product-verdict.md` | `framework lifecycle` | exit 1 | `user_facing: true`; one of: empty `phase_b_product_verdict_paths`, an unresolvable Phase B Product verdict path, or a missing / unresolvable `phase_d2_product_verdict_path`; verifier emits `missing-product-verdict` diagnostic. |

Each fixture co-locates any sub-files it references (a tiny stub
canonical verdict, a stub D.6 gate fixture re-using
`examples/d6-gate-fixture.md`'s shape) under a sibling
`lifecycle-claim-fixtures/` subdirectory if needed, or inlines
references to the existing `d6-gate-fixture.md` for happy-path
coverage. The hollow-artifact fixture creates a deliberately
broken D.6 gate variant (`d6-gate-fixture-failed.md`) under
`examples/` so `verify-d6-gate.sh` returns non-zero against it.

**Constraints.**

- Fixtures are markdown (with YAML frontmatter); no executable
  Python fixture files for this set — the verifier itself is the
  test harness, and shell + bash regression covers the script.
- Sibling files referenced from fixtures live under `examples/`
  (no escape outside the bundle).

### 4.11 `frameworks/llm-dev-v1/scripts/verify-all.sh` — MODIFY

**Purpose.** Wire the new verifier into the bundle conformance
suite + add per-fixture regression coverage.

**Approach.**

1. Insert `verify-lifecycle-claim.sh` into the `checks=( ... )`
   array between `verify-family-dispatch.sh` and
   `verify-shellcheck.sh` (semantic ordering: dispatch attestation
   precedes lifecycle-claim attestation precedes shellcheck).

2. Add a fixture-regression block following the existing
   `d6-gate-fixture` block. Each of the seven
   `lifecycle-claim-*.md` fixtures (the original five plus the
   two user-facing fixtures added in §4.10) runs through the
   verifier with the expected exit code; the block exits non-zero
   if any fixture's outcome differs from expectation. Pattern
   mirrors the `r24-unicode-label-fixture.py` invocation: invoke
   the verifier with `--retro <fixture>` (or `--archive-log
   <fixture>` for outside-framework cases), capture exit, compare
   to a table of expected outcomes.

3. The block uses `mktemp -d` for any fixture that needs writable
   sibling files (e.g., the deliberately broken D.6 gate variant)
   so the bundled fixtures remain git-clean.

**Constraints.**

- Do not reorder existing array entries.
- The fixture block exits non-zero on any unexpected outcome;
  uses `bash` not `python3` (consistent with the `verify-d6-gate`
  fixture pattern, not the python-based `r24/r25/r26/m5/m8/s8`
  fixtures, because the verifier itself is bash-shaped).

## 5. Open Questions

### 5.1 Release line: `v1.4.1` patch versus a later minor?

- **Options.**
  - (a) `v1.4.1` patch release — additive doctrine + verifier +
    fixtures; no role / schema / phase-machine break.
  - (b) `v1.5.0` minor release — same content, but signals a
    larger doctrine bump.
- **Recommendation.** **(a) `v1.4.1`.** The amendment adds one
  principle (with a user-facing extension paragraph), one
  verifier, one optional manifest field, seven new fixtures plus
  one helper fixture, and prose changes to eight existing files
  (`framework.md`, `playbook.md`, `README.md`, `templates/00`,
  `02`, `08`, `09`, `13`). It does not break any existing
  manifest_version enum (an opt-in `lifecycle_mode:` field is
  additive). The implementation surface stays patch-shaped per
  build plan §1.
- **Status.** Closed — the spec ships under `v1.4.1`. Halt and
  escalate if Phase B/D evidence shows the surface widening past
  patch class. The build plan §9 explicitly authorizes halting
  rather than silently drifting into v1.5.

### 5.2 Manifest field for mode label — top-level versus scoped?

- **Options.**
  - (a) Top-level `lifecycle_mode: <enum>` (optional, default
    `framework lifecycle`).
  - (b) Nested `governance.lifecycle_mode: <enum>`.
- **Recommendation.** **(a) Top-level.** Symmetric with existing
  top-level `manifest_version`, `user_facing`, `watch_item`, and
  `advisory_sidecars[]` fields. A new `governance:` block would
  require schema rework and ROADMAP coordination. Status: closed
  for spec; Phase C author treats this as final.
- **Status.** Closed.

### 5.3 Forbidden-phrase scanner — exact-match list or normalized regex?

- **Options.**
  - (a) Case-sensitive exact-match list.
  - (b) NFKC-normalized regex with word-boundary anchors and a
    small allowlist for legitimate quoted references inside
    fenced blocks.
- **Recommendation.** **(b) NFKC-normalized regex.** Consistent
  with the v1.4 R-24 Unicode-label fixture; closes the Unicode
  bypass class (e.g., zero-width-space-injected variants). The
  allowlist permits the incident report itself to quote
  "framework discipline" without false-positive failures. Status:
  closed.
- **Status.** Closed.

### 5.4 P18 numbering — append, or absorb into P10/P11?

- **Options.**
  - (a) Append as P18.
  - (b) Extend P10 (one role per session) or P11 (tracker
    ownership) with the new rule.
- **Recommendation.** **(a) Append as P18.** P10 and P11 carry
  unrelated semantics (role binding, tracker hygiene). The new
  doctrine combines lifecycle backing + mode-label discipline +
  attestation requirement under a single conceptual head. Avoids
  renumbering the existing P-block, which is referenced by SHA
  pin throughout templates and provenance comments.
- **Status.** Closed.

### 5.5 Mechanical promotion-gate enforcement of P18's
`non_author_attestations` rule — ship in this `v1.4.1` deliverable
or defer to a later patch?

- **Options.**
  - (a) Ship doctrine + template field + verifier
    presence-check in this `v1.4.1` deliverable; defer the
    mechanical promotion-gate to a later patch.
  - (b) Ship full mechanical enforcement in this `v1.4.1`
    deliverable.
- **Recommendation.** **(a) Doctrine + template field +
  presence-check ship in this `v1.4.1` deliverable; the mechanical
  promotion-gate `verify-attestation-promotion.sh` is deferred to
  a later patch.** A "promotion event" is detection-by-context (a
  kickoff handoff or build plan referencing the postmortem). The
  follow-on patch ships a small `verify-attestation-promotion.sh`
  that scans Phase 0 artifacts for citations to postmortems
  lacking non-author attestations. This `v1.4.1` deliverable ships
  the template field + presence-check on the postmortem itself,
  which is the highest-leverage half of the rule.
- **Status.** Closed for this `v1.4.1` spec; tracked for a later
  patch.

## 6. Test Strategy

### Unit / fixture tests (executed by `verify-all.sh`)

- Seven `lifecycle-claim-*.md` fixtures exercise:
  - happy-path FL retro → PASS
  - hollow D.6 gate → FAIL with row diagnostic
  - missing artifact → FAIL with path diagnostic
  - label-bypass (all hollow values) → FAIL with hollow-field
    diagnostic
  - outside-framework retro → PASS
  - user-facing happy-path FL retro (`user_facing: true` with
    ≥1 resolvable Phase B Product verdict AND a resolvable D.2
    Product verdict, all matching Template 19 frontmatter shape)
    → PASS
  - user-facing missing-product-verdict (`user_facing: true`
    with one of: empty `phase_b_product_verdict_paths`, an
    unresolvable Phase B Product path, or a missing /
    unresolvable `phase_d2_product_verdict_path`) → FAIL with
    `missing-product-verdict` diagnostic
- One environment fixture asserts the verifier's `exit 2` (skip)
  behavior under missing pyyaml. Pattern: invoke under a
  scrubbed `PYTHONPATH` and assert exit 2 with the SKIP message
  on stderr. (Reuses the existing `verify-family-dispatch.sh`
  skip pattern.)

### Integration tests

- `bash scripts/verify-all.sh` from a clean worktree → exit 0
  with `verify-lifecycle-claim.sh` reported PASSED.
- A self-test once Phase E lands: run
  `verify-lifecycle-claim.sh --retro
  docs/retros/framework-integrity-remediation-retro.md` against
  the amendment's own retrospective; must PASS.
- A negative self-test: edit a single field of the amendment's
  own retro to `TBD` (in a tmp copy), run the verifier, expect
  exit 1 with hollow-field diagnostic.
- A second negative self-test: tmp-edit the amendment's own retro
  to set `user_facing: true` and either empty
  `phase_b_product_verdict_paths` OR delete the
  `phase_d2_product_verdict_path` field, run the verifier, expect
  exit 1 with `missing-product-verdict` diagnostic.

### Manual / orchestrator-preflight checks

- `git grep -nE 'framework discipline|lightweight framework|shortcut mode|framework-aware build|framework-guided implementation|framework execution discipline' -- frameworks/llm-dev-v1/`
  returns zero hits in execution-mode prose. Legitimate quoted
  references (the incident-report sources, this spec's §2 / §4 /
  §11 enumeration of forbidden phrases, the verifier's source
  code) are permitted; the spec's §11 names the allowlist
  contexts. The Phase D adversarial reviewer verifies the grep
  output.
- All eight modified template/doctrine files render without
  YAML frontmatter parse errors. Phase D verifier runs
  `python3 -c "import yaml; yaml.safe_load(open('<path>').read().split('---', 2)[1])"`
  on each.
- The new optional `lifecycle_mode:` field validates under the
  existing manifest schema (an additional `properties` entry plus
  enum constraint). A pre-`v1.4.1` manifest without the field
  continues to validate; the field is not in `required`.

### Phase D adversarial attack surface

The Phase D adversarial reviewer must specifically attempt:

1. **Label bypass.** Author a retro with `mode_label: framework
   lifecycle` and 3 hand-fabricated paths to fake verdict files.
   The verifier must FAIL on missing files and on frontmatter
   shape mismatch (e.g., a fake verdict whose frontmatter says
   `verdict: Approve` but whose `family:` is the same family
   three times → ≥3-distinct-families check FAILs).
2. **Hollow bypass.** Author a retro citing real verdict files
   whose canonical fields are empty strings or `TBD`. The
   verifier's hollow-field rejection must FAIL the run.
3. **Forbidden phrase paraphrase.** Author a retro using
   "framework-touched build" or "guardrail-mode" — phrases not in
   the `v1.4.1` forbidden list. Recommendation: the Phase E retro
   of this deliverable captures any new phrases observed in the
   wild and the forbidden list grows in patch releases. The Phase
   D reviewer files an issue if a new bypass surfaces.
4. **Unicode-normalized bypass.** Author a retro with
   zero-width-space-injected forbidden phrases. The NFKC
   normalization in the verifier (§4.9 constraints) must catch
   these.
5. **Self-attestation bypass.** Author a self-Codex postmortem
   with a non-author attestation entry whose `reviewer_family:
   codex-...` differs only at the variant level (still provider
   `codex`). The provider-distinct check must FAIL the run.

## 7. Migration / Compatibility

### Breaking changes

- None at the schema level. Adding the optional top-level
  `lifecycle_mode:` field does not affect manifest_version enum
  membership or required-fields list.
- None at the role / phase machine. P18 is appended.

### Deprecation paths

- The phrases `framework discipline`, `lightweight framework`,
  `shortcut mode`, `framework-aware build`, `framework-guided
  implementation`, and `framework execution discipline` are
  formally deprecated as substitutes for `framework lifecycle`.
  The `v1.4.1` verifier WARNs on first occurrence in adopter
  retros (a one-release transition window opened by `v1.4.1`);
  the next minor release FAILs.
- Pre-`v1.4.1` retros lacking the `## Lifecycle backing artifacts`
  section: WARN under `v1.4.1` (transitional); the next minor
  release FAILs. The WARN is opt-in via `--allow-warn`; the
  default is FAIL on the framework-bundle's own retros, WARN on
  adopter retros for one release.

### Rollback plan

- `git revert <merge-sha>` cleanly removes:
  - new file `scripts/verify-lifecycle-claim.sh`
  - seven new files under `examples/lifecycle-claim-*.md` plus
    the `examples/d6-gate-fixture-failed.md` helper fixture
  - the `verify-all.sh` array entry + fixture block
  - prose additions to `framework.md`, `playbook.md`,
    `README.md`, and templates 00 / 02 / 08 / 09 / 13
  - the optional `lifecycle_mode` field added to
    `manifest/deliverable-manifest.schema.yaml` and the
    demonstrating line in
    `manifest/example-user-facing-manifest.yaml`
- The optional `lifecycle_mode:` schema field can be left in
  place after revert (it has no consumer); or removed in a
  follow-on commit. No adopter manifest depends on the field
  during the pre-`v1.4.1` → `v1.4.1` upgrade window.

### Compatibility guarantees

- Pre-`v1.4.1` manifests (v1.0 – v1.4) continue to validate.
- Pre-`v1.4.1` retros continue to pass `verify-all.sh` (the new
  verifier emits WARN-not-FAIL during the transition).
- The new verifier's subprocess call to `verify-d6-gate.sh` uses
  the v1.2+ stable signature; no version-pin is needed.

## 8. Risk Assessment

**Risk level: HIGH.** This amendment repairs a framework-integrity
failure. Phase D adversarial review must demonstrate that the new
doctrine + verifier close the failure mode in effect, not just on
paper. A green test suite is necessary but not sufficient — Phase
D must reproduce the original "framework discipline" failure shape
against the post-amendment bundle and confirm the verifier rejects
it.

### Top risks (ordered by adversarial likelihood)

1. **Label-only bypass.** Orchestrator types `framework lifecycle`
   in the dispatch preamble while producing no backing.
   - **Mitigation.** `verify-lifecycle-claim.sh --retro <path>` is
     wired into `verify-all.sh` and runs at session-end (Phase E)
     and at post-merge regression. Hollow or missing backing
     fields fail the verifier; the merge gate cannot pass with a
     failing retro.
   - **Residual.** An orchestrator that bypasses the retro
     altogether (commits without authoring a retro) is detected
     by `framework.md` § Phase E exit criterion (retrospective
     report required) — that exit criterion is unchanged by this
     amendment but is now teeth-bound by the verifier.

2. **Hollow-artifact bypass.** Orchestrator authors empty backing
   files (e.g., a `phase-b-canonical-verdict.md` that contains
   only `verdict: Approve` and no body) to satisfy presence
   checks.
   - **Mitigation.** Verifier rejects empty / whitespace-only /
     `TBD` / `<TODO>` / `none` / `n/a` canonical values; rejects
     verdict files lacking the canonical body fields (preserved
     blockers section, family-verdict input list, evidence-class
     citation); subprocesses `verify-d6-gate.sh` for the D.6 row
     so the existing structural check applies.
   - **Residual.** A determined orchestrator could fabricate
     plausible-looking verdict bodies. A later-patch
     `verify-attestation-promotion.sh` (see §5.5) closes the
     family-cardinality + provider-distinct gap on incident
     reports. `v1.4.1` closes it on retros.

3. **Forbidden-phrase paraphrase drift.** New synonyms
   ("guardrail-mode", "framework-touched build", "framework-
   informed implementation").
   - **Mitigation.** `v1.4.1` ships an explicit forbidden list
     with six entries. The Phase E retro of this deliverable
     captures any new bypasses observed in the wild; the next
     patch (`v1.4.2`) appends them. The forbidden list is a
     single bash array constant — patch cost is minimal.
   - **Residual.** Permanent open class. The doctrine + retro
     loop is the long-term fix; mechanical enforcement is a
     trailing indicator.

4. **Self-attestation provider-collision.** A self-authored
   postmortem with an attestation from a same-provider variant
   (e.g., `codex-...` author + `codex-...` reviewer).
   - **Mitigation.** Verifier parses provider as the first
     hyphen-delimited segment of the family name (mirroring
     P3's adversarial-family-invariant) and rejects same-provider
     attestation pairs.
   - **Residual.** A future provider naming change (e.g., a
     family adopting `codex.something`) would need a verifier
     patch. Tracked for a later patch.

5. **Adopter friction at upgrade.** Adopters must re-author
   dispatch preambles to include the `**Mode:**` field; retros
   must include `## Lifecycle backing artifacts`.
   - **Mitigation.** v1.4.1 transitional WARN-not-FAIL window.
     The new verifier ships fixtures so adopters can copy the
     happy-path shape verbatim. README + playbook update prose
     names the migration steps.
   - **Residual.** Adopters who never upgrade past v1.3 are
     unaffected; the new verifier is opt-in.

6. **User-facing Product-bypass.** Orchestrator stamps a
   user-facing deliverable's retro as `framework lifecycle` while
   skipping the Template-19 Product reviewer at one or more
   executed user-facing Phase B boards (`B.1` and any `B.1-rN`
   rounds, plus a separate `B.2` board if dispatched), or at
   Phase D.2.
   - **Mitigation.** §4.9 §validate-FL-product branch checks
     (i) `phase_b_product_verdict_paths` is non-empty, every
     cited path resolves and matches Template 19 frontmatter
     shape (one entry required per executed user-facing Phase B
     board/round); and (ii) `phase_d2_product_verdict_path`
     resolves and matches Template 19 frontmatter shape. The
     verifier FAILs with `missing-product-verdict` diagnostic on
     any breach. Both new fixtures
     (`lifecycle-claim-user-facing.md`,
     `lifecycle-claim-missing-product-verdict.md`) regress this
     branch on every bundle change.
   - **Residual.** A determined orchestrator could fabricate a
     stub Product-verdict file. Phase D.2's product-lens
     reviewer reading the verdict body remains the qualitative
     gate; the verifier asserts the structural gate.

### Monitoring

- `verify-all.sh` runs `verify-lifecycle-claim.sh` on every
  bundle change. A regression fires before any adopter run.
- Phase E retrospective for *this* deliverable runs the verifier
  against itself; failure indicates a defect in either the spec
  or the verifier and triggers re-spec or fix-pass per the
  framework's halt circuit breaker.
- A v1.4.1 friction log (per playbook §Failure-mode catalog)
  captures any new forbidden-phrase paraphrases or bypass shapes
  observed in adopter retros.

## 9. Exclusion List

### Files NOT to touch

- `src/johnny_os/**`, `tests/**`, and the johnny-os product
  proposal at `docs/strategy/johnny-os-proposal.md`. Product
  recovery is a separate memo (per remediation report §14).
- `scripts/check-handoff.sh` and
  `scripts/verify-family-dispatch.sh` — explicitly NOT extended
  per Cluster D decision (single-responsibility wins on
  auditability and patch shape; Cluster D rationale §3-4).
- All four `docs/drafts/2026-04-24_*` source artifacts. The spec
  cites them by path; it does not edit them.
- `LICENSE`, `PROVENANCE.md`, `ROADMAP.md`. The amendment may
  add a CHANGELOG.md row at merge time per release discipline
  §1.2, but the Phase A spec does not pre-author it.
- All `frameworks/llm-dev-v1/` files NOT enumerated in either of
  the two "Files Phase C MAY edit / create" allowlists below.

### Files Phase C MAY edit (doctrine + templates)

The eight named doctrine and template candidates:

- `framework.md` (§4.1 — P18 + canonical mode labels block + P18
  user-facing extension).
- `playbook.md` (§4.2 — Mode-label discipline subsection +
  Failure-mode catalog row + halt-class references).
- `README.md` (§4.3 — verification-table row + status note).
- `templates/00-orchestrator-runbook.md` (§4.4 — charter + halt
  class).
- `templates/02-phase-dispatch-handoff.md` (§4.5 — preamble
  `**Mode:**` field + Allowed mode transitions subsection +
  optional_tokens entry).
- `templates/08-retrospective.md` (§4.6 — `## Lifecycle backing
  artifacts` section incl. user-facing fields + halt
  conditions).
- `templates/09-incident-postmortem.md` (§4.7 — `## Tier B
  transcript-evidence durability` + `## Self-attestation status`
  sections + halt conditions).
- `templates/13-implementation-author.md` (§4.8 — precondition +
  `mode-substitution` halt class).

### Files Phase C MAY edit / create (Cluster D enforcement surface)

- `scripts/verify-lifecycle-claim.sh` — CREATE (§4.9; the new
  verifier).
- `scripts/verify-all.sh` — MODIFY (§4.11; insert verifier into
  the `checks=( ... )` array + add the seven-fixture regression
  block).
- `examples/lifecycle-claim-happy-path.md` — CREATE (§4.10).
- `examples/lifecycle-claim-hollow-artifact.md` — CREATE (§4.10).
- `examples/lifecycle-claim-missing-artifact.md` — CREATE (§4.10).
- `examples/lifecycle-claim-label-bypass.md` — CREATE (§4.10).
- `examples/lifecycle-claim-outside-framework.md` — CREATE (§4.10).
- `examples/lifecycle-claim-user-facing.md` — CREATE (§4.10;
  added by Issue 3).
- `examples/lifecycle-claim-missing-product-verdict.md` — CREATE
  (§4.10; added by Issue 3).
- `examples/d6-gate-fixture-failed.md` — CREATE (§4.10; helper
  used by the hollow-artifact fixture).
- `manifest/deliverable-manifest.schema.yaml` — MODIFY (§5.2;
  add a single optional top-level `lifecycle_mode` enum
  property — additive; pre-`v1.4.1` manifests continue to
  validate).
- `manifest/example-user-facing-manifest.yaml` — MODIFY
  (optional but recommended — add a
  `lifecycle_mode: framework lifecycle` line to demonstrate the
  new field; this is the canonical user-facing example so it
  doubles as a documentation surface for Issue 3's
  `user_facing: true` flow).

### Approaches NOT to take

- **Do not extend `check-handoff.sh` or
  `verify-family-dispatch.sh`** to subsume lifecycle-claim
  verification. Single-responsibility wins on auditability and
  patch shape (Cluster D rationale §3-4).
- **Do not repurpose the `watch_item` mechanism** (P15). That
  mechanism is for cross-round invariant re-attestation within
  a single deliverable. Lifecycle integrity is a cross-
  deliverable governance surface.
- **Do not add a new role** to the framework's role table.
  The amendment is doctrine-only; introducing a "lifecycle
  auditor" role exceeds patch class.
- **Do not write a python module under `manifest/`** for the
  verifier. Adopters' `verify-all.sh` runs from `scripts/`; a
  parallel python module would fork the enforcement surface.
- **Do not promote any of the four `docs/drafts/2026-04-24_*`
  source artifacts out of `docs/drafts/`** during this Phase A
  spec write. Promotion is a separate orchestrator decision per
  P18's attestation rule.
- **Do not introduce `scripts/verify-attestation-promotion.sh`**
  (or any other future-patch verifier) in this `v1.4.1`
  deliverable. Per §5.5, the mechanical promotion-gate that
  scans Phase 0 artifacts for citations to postmortems lacking
  non-author attestations is deferred to a later patch. This
  deliverable ships the doctrine + template field +
  presence-check on the postmortem itself; the promotion-gate
  is the deferred (see §11 enumeration table's `(deferred)` row
  and §5.5 Status).

## 10. Diagrams

### 10.1 Architecture / Component Diagram

```text
+-----------------------------------------------------------------+
|                  llm-dev-v1 framework bundle                    |
|                                                                 |
|   +------------------------+      +-------------------------+   |
|   |   framework.md         |      |   playbook.md           |   |
|   |   (P18 doctrine +      |----->|   (Mode-label           |   |
|   |    canonical mode      |      |    discipline +         |   |
|   |    labels)             |      |    Failure-mode row)    |   |
|   +------------------------+      +-------------------------+   |
|              |                                |                 |
|              v                                v                 |
|   +------------------------+      +-------------------------+   |
|   |  templates/00          |      |  templates/02           |   |
|   |  (orchestrator runbook |      |  (dispatch handoff:     |   |
|   |   charter + halt       |      |   **Mode:** preamble    |   |
|   |   class)               |      |   field + transitions)  |   |
|   +------------------------+      +-------------------------+   |
|              |                                |                 |
|              v                                v                 |
|   +------------------------+      +-------------------------+   |
|   |  templates/13          |      |  templates/08           |   |
|   |  (impl-author          |      |  (retrospective body:   |   |
|   |   precondition +       |      |   ## Lifecycle backing  |   |
|   |   mode-substitution    |      |   artifacts)            |   |
|   |   halt)                |      +-------------------------+   |
|   +------------------------+                  |                 |
|              |                                v                 |
|              |                   +-------------------------+    |
|              |                   |  templates/09           |    |
|              |                   |  (postmortem:           |    |
|              |                   |   ## Tier B durability  |    |
|              |                   |   ## Self-attestation)  |    |
|              |                   +-------------------------+    |
|              |                                |                 |
|              +------+-------------------------+                 |
|                     v                                           |
|         +---------------------------------------+               |
|         |  scripts/verify-lifecycle-claim.sh    |               |
|         |  (mechanical enforcement)             |               |
|         +---------------------------------------+               |
|                     |                                           |
|       +-------------+-------------+                             |
|       v                           v                             |
|  +--------------+           +-----------------+                 |
|  | scripts/     |           | examples/       |                 |
|  | verify-all.sh|           | lifecycle-      |                 |
|  | (regression  |           | claim-*.md      |                 |
|  |  wiring)     |           | (7 fixtures)    |                 |
|  +--------------+           +-----------------+                 |
+--------|----------------------------------------------------+---+
         |  subprocess call (existing helper, no signature change)
         v
   *** External dependency (different border) ***
+:::::::::::::::::::::::::::::::::::::::::::::::::::::::::::+
:                                                           :
:   scripts/verify-d6-gate.sh    python3 + pyyaml runtime   :
:   (consumed; v1.2+ stable      (already required by       :
:    signature; one positional   verify-family-dispatch     :
:    path argument)              and check-handoff)         :
:                                                           :
+:::::::::::::::::::::::::::::::::::::::::::::::::::::::::::+
```

**Component-and-prose alignment.** Every component named in the
diagram appears in the spec prose:
- `framework.md (P18)` — §4.1.
- `playbook.md` — §4.2.
- `templates/00` — §4.4.
- `templates/02` — §4.5.
- `templates/08` — §4.6.
- `templates/09` — §4.7.
- `templates/13` — §4.8.
- `scripts/verify-lifecycle-claim.sh` — §4.9.
- `examples/lifecycle-claim-*.md` — §4.10.
- `scripts/verify-all.sh` — §4.11.
- External: `scripts/verify-d6-gate.sh` — §3 + §12 helper
  disclosure.
- External: `python3 + pyyaml` runtime — §3.
- External (read-only consumed reference):
  `templates/19-review-board-product.md` — the verifier reads
  Template 19's documented frontmatter shape (role, lens,
  status enum) when validating Product verdicts on user-facing
  FL retros (§4.9 §validate-FL-product). No edit to Template 19
  in this deliverable; see §12 helper-divergence row.

**Data-flow direction.** Doctrine (`framework.md`) flows down to
operator guide (`playbook.md`) and into templates; templates carry
the mode label into worker dispatches; workers produce retros and
postmortems whose backing-artifact sections feed
`verify-lifecycle-claim.sh`; the verifier consumes
`verify-d6-gate.sh` as a subprocess; `verify-all.sh` runs the
verifier on every bundle change with the seven fixtures as
regression coverage.

**External-vs-internal distinction.** External components use a
double-colon border (`+::: :::+`); internal components use the
single-bar border (`+--- ---+`). Two external boxes:
`verify-d6-gate.sh` and the python3+pyyaml runtime.

### 10.2 State Machine — verify-lifecycle-claim.sh

```text
                       +---------------------+
        invocation --->|       parsing       |
                       +---------------------+
                          |               |
                          | YAML load OK  | YAML load fail / unknown flag
                          v               v
                       +-----------+   +---------------+
                       |  parsed   |   |  usage-error  |---> exit 64
                       +-----------+   +---------------+
                              |
                              |  detect mode_label
                              v
                  +-----------------------+
                  |     mode-routing      |
                  +-----------------------+
                  |          |          |
                  |          |          |
              FL  v          v OFW       v PRR
+----------------+   +----------------+   +-----------------+
| validate       |   | assert         |   | assert recovery |
| paths exist    |   | disclaimer     |   | references      |
+----------------+   | present        |   | present         |
        |            +----------------+   +-----------------+
        v                    |                    |
+----------------+           v                    v
| validate       |   +----------------+   +-----------------+
| frontmatter    |   | scan forbidden |   | assert framework|
| (role/phase/   |   | phrases        |   | certification   |
|  status enum)  |   +----------------+   | disclaimed      |
+----------------+           |            +-----------------+
        |                    |                    |
        v                    v                    v
+----------------+   +----------------+   +-----------------+
| reject hollow  |   |   PASS or      |   |    PASS or      |
| values         |   |    FAIL        |   |     FAIL        |
| (TBD/empty/    |   +----------------+   +-----------------+
|  whitespace/   |        |                    |
|   etc.)        |        v                    v
+----------------+      exit 0 / 1           exit 0 / 1
        |
        v
+--------------------+
| validate ≥3        |
| distinct family    |
| verdicts (provider |
| -distinct rule)    |
+--------------------+
        |
        v
+--------------------+
| validate user-     |---fail--> emit `missing-product-verdict`
| facing Product     |             diagnostic ---> exit 1
| verdicts (≥1 entry |
| per executed Phase |
| B board + D.2 if   |
| user_facing: true) |
+--------------------+
        |
        v (clean, or skipped when user_facing: false)
+--------------------+
| subprocess         |---fail--> emit row diagnostic ---> exit 1
| verify-d6-gate.sh  |
+--------------------+
        |
        v (success)
+--------------------+
|  scan body for     |---hit---> emit phrase diagnostic ---> exit 1
|  forbidden phrases |
+--------------------+
        |
        v (clean)
+--------------------+
|        PASS        |---> exit 0
+--------------------+

Side branches (any state):
  python3 missing OR pyyaml missing  ---> SKIP ---> exit 2
  unsupported flag combination       ---> usage-error ---> exit 64

Optional postmortem branch (--postmortem <path>):
   parsing -> parsed -> mode-routing -> [assert authoring_family
   declared] -> [assert non_author_attestations contains a
   provider-distinct entry] -> PASS or FAIL.
```

**Error and failure paths shown.** Every state has an explicit
failure edge: `usage-error` (exit 64), `SKIP` (exit 2), `FAIL`
(exit 1) at each validation step, plus `PASS` (exit 0) on the
clean path. Side branches show the two prereq-failure paths
(missing python3 / missing pyyaml).

## 11. Contract enumeration checklist

Every §-level enum named in §1–§10 has an implementation anchor.
Anchors marked `(deferred)` link to §9 Exclusion List.

| Enum table (§ref) | Enum value | Implementation anchor | Anchor type |
|-------------------|-----------|-----------------------|-------------|
| §1 risk level | `high` | spec frontmatter `risk_level: high` | schema-field |
| §1 release | `v1.4.1` | spec frontmatter `target_release: v1.4.1` | schema-field |
| §2 cluster | `Cluster A` | §4.1, §4.2, §4.3, §4.4, §4.5, §4.8 file-modify entries | doc-section |
| §2 cluster | `Cluster B` | §4.6 file-modify entry + §4.2 archive paragraph | doc-section |
| §2 cluster | `Cluster C` | §4.7 file-modify entry + §4.1 P18 attestation rule | doc-section |
| §2 cluster | `Cluster D` | §4.9 + §4.10 + §4.11 entries | script + fixture + script-line |
| §4.1 mode label | `framework lifecycle` | `framework.md` Canonical mode labels block (new section) | doc-section |
| §4.1 mode label | `outside-framework direct implementation` | same | doc-section |
| §4.1 mode label | `product-recovery review` | same | doc-section |
| §4.1 doctrine | `P18 — Lifecycle-backing integrity` | `framework.md` P18 heading (new) | doc-section |
| §4.1 doctrine | `P18 user-facing extension` | `framework.md` P18 user-facing paragraph (new) | doc-section |
| §4.2 forbidden phrase | `framework discipline` | `playbook.md` Mode-label discipline §; `verify-lifecycle-claim.sh` `FORBIDDEN_PHRASES` constant | doc-section + script-const |
| §4.2 forbidden phrase | `lightweight framework` | same | doc-section + script-const |
| §4.2 forbidden phrase | `shortcut mode` | same | doc-section + script-const |
| §4.2 forbidden phrase | `framework-aware build` | same | doc-section + script-const |
| §4.2 forbidden phrase | `framework-guided implementation` | same | doc-section + script-const |
| §4.2 forbidden phrase | `framework execution discipline` | same | doc-section + script-const |
| §4.2 failure-mode | `Process substitution` | `playbook.md` Failure-mode catalog new row | doc-table-row |
| §4.4 halt class | `process-substitution` | `templates/00-orchestrator-runbook.md` halt classification list | doc-list-item |
| §4.5 preamble field | `**Mode:** <MODE_LABEL>` | `templates/02-phase-dispatch-handoff.md` BEGIN DISPATCH PREAMBLE block | doc-field |
| §4.5 transition rule | `framework lifecycle ↔ outside-framework` | `templates/02-phase-dispatch-handoff.md` Allowed mode transitions § | doc-section |
| §4.5 token | `MODE_LABEL` | `templates/02-phase-dispatch-handoff.md` `optional_tokens` frontmatter | schema-field |
| §4.6 retro section | `## Lifecycle backing artifacts` | `templates/08-retrospective.md` body schema (new section) | doc-section |
| §4.6 schema field | `mode_label` | retro body schema YAML key | schema-field |
| §4.6 schema field | `user_facing` | retro body schema YAML key | schema-field |
| §4.6 schema field | `phase_a_spec_path` | same | schema-field |
| §4.6 schema field | `phase_b_canonical_verdict_path` | same | schema-field |
| §4.6 schema field | `phase_b_family_verdicts` | same | schema-field |
| §4.6 schema field | `phase_b_product_verdict_paths` | retro body schema YAML key (≥1 entry per board when user_facing: true) | schema-field |
| §4.6 schema field | `phase_d2_product_verdict_path` | retro body schema YAML key (required when user_facing: true) | schema-field |
| §4.6 schema field | `phase_d3_canonical_verdict_path` | same | schema-field |
| §4.6 schema field | `phase_d5_verifier_output_path` | same | schema-field |
| §4.6 schema field | `phase_d6_final_approval_path` | same | schema-field |
| §4.6 retro halt | `missing or hollow lifecycle backing fields` | `templates/08-retrospective.md` halt conditions list | doc-list-item |
| §4.6 retro halt | `user-facing FL claim missing Product verdict` | `templates/08-retrospective.md` halt conditions list | doc-list-item |
| §4.7 postmortem section | `## Tier B transcript-evidence durability` | `templates/09-incident-postmortem.md` mandatory sections (new) | doc-section |
| §4.7 postmortem section | `## Self-attestation status` | same | doc-section |
| §4.7 schema field | `authoring_family` | postmortem body schema YAML key | schema-field |
| §4.7 schema field | `non_author_attestations` | same | schema-field |
| §4.7 schema field | `transcript_snapshot_path` | postmortem frontmatter optional key | schema-field |
| §4.7 schema field | `governing_input` | postmortem frontmatter optional key | schema-field |
| §4.7 postmortem halt | `Tier B claims rely on un-preserved transcripts` | `templates/09-incident-postmortem.md` halt conditions list | doc-list-item |
| §4.7 postmortem halt | `self-authored without provider-distinct attestation` | same | doc-list-item |
| §4.8 halt class | `mode-substitution` | `templates/13-implementation-author.md` halt conditions list | doc-list-item |
| §4.9 verifier flag | `--retro <path>` | `scripts/verify-lifecycle-claim.sh` arg parser | cli-flag |
| §4.9 verifier flag | `--archive-log <path>` | same | cli-flag |
| §4.9 verifier flag | `--postmortem <path>` | same | cli-flag |
| §4.9 verifier flag | `--manifest <path>` | same | cli-flag |
| §4.9 verifier flag | `--allow-warn` | same | cli-flag |
| §4.9 exit code | `0 (PASS)` | `verify-lifecycle-claim.sh` exit handling | exit-code |
| §4.9 exit code | `1 (FAIL)` | same | exit-code |
| §4.9 exit code | `2 (SKIP)` | same | exit-code |
| §4.9 exit code | `64 (usage error)` | same | exit-code |
| §4.9 verifier rule | `≥3 distinct family verdicts` | `verify-lifecycle-claim.sh` cardinality check function | function |
| §4.9 verifier rule | `provider-distinct attestation` | `verify-lifecycle-claim.sh` provider parser function | function |
| §4.9 verifier rule | `hollow-value rejection` | `verify-lifecycle-claim.sh` value-validator function | function |
| §4.9 verifier rule | `forbidden-phrase NFKC scan` | `verify-lifecycle-claim.sh` phrase-scan function | function |
| §4.9 verifier rule | `verify-d6-gate.sh subprocess` | `verify-lifecycle-claim.sh` D.6 delegation block | function |
| §4.9 verifier rule | `user-facing Product-verdict presence` | `verify-lifecycle-claim.sh` `validate-FL-product` function | function |
| §4.9 verifier diagnostic | `missing-product-verdict` | `verify-lifecycle-claim.sh` diagnostic emitter | diagnostic |
| §4.10 fixture | `lifecycle-claim-happy-path.md` | `examples/lifecycle-claim-happy-path.md` (new) | fixture |
| §4.10 fixture | `lifecycle-claim-hollow-artifact.md` | `examples/lifecycle-claim-hollow-artifact.md` (new) | fixture |
| §4.10 fixture | `lifecycle-claim-missing-artifact.md` | `examples/lifecycle-claim-missing-artifact.md` (new) | fixture |
| §4.10 fixture | `lifecycle-claim-label-bypass.md` | `examples/lifecycle-claim-label-bypass.md` (new) | fixture |
| §4.10 fixture | `lifecycle-claim-outside-framework.md` | `examples/lifecycle-claim-outside-framework.md` (new) | fixture |
| §4.10 fixture | `lifecycle-claim-user-facing.md` | `examples/lifecycle-claim-user-facing.md` (new) | fixture |
| §4.10 fixture | `lifecycle-claim-missing-product-verdict.md` | `examples/lifecycle-claim-missing-product-verdict.md` (new) | fixture |
| §4.10 helper fixture | `d6-gate-fixture-failed.md` | `examples/d6-gate-fixture-failed.md` (new) — used by hollow-artifact fixture | fixture |
| §4.11 wiring | `verify-lifecycle-claim.sh` array entry | `scripts/verify-all.sh` `checks=( ... )` | script-line |
| §4.11 fixture-regression block | seven fixtures + expected exit codes | `scripts/verify-all.sh` new block | script-line |
| §5.2 manifest field | `lifecycle_mode` | `manifest/deliverable-manifest.schema.yaml` optional top-level property (Phase C addition) | schema-field |
| §5.5 later-patch follow-on | `verify-attestation-promotion.sh` | (deferred) — see §9 Exclusion List | deferred |
| §6 test | `lifecycle-claim-happy-passes` | fixture-regression block in `verify-all.sh` | test |
| §6 test | `lifecycle-claim-hollow-fails` | same | test |
| §6 test | `lifecycle-claim-missing-fails` | same | test |
| §6 test | `lifecycle-claim-label-bypass-fails` | same | test |
| §6 test | `lifecycle-claim-outside-framework-passes` | same | test |
| §6 test | `lifecycle-claim-user-facing-passes` | fixture-regression block in `verify-all.sh` | test |
| §6 test | `lifecycle-claim-missing-product-verdict-fails` | same | test |
| §6 test | `verifier-skip-on-missing-pyyaml` | environment-scrubbed invocation in `verify-all.sh` | test |
| §6 test | `forbidden-phrase-grep-clean` | manual / Phase D adversarial reviewer step | test |
| §6 test | `manifest-validates-with-lifecycle-mode-absent` | `verify-schema.sh` against a pre-`v1.4.1` example manifest | test |
| §6 test | `manifest-validates-with-lifecycle-mode-present` | `verify-schema.sh` against new fixture manifest with field set | test |
| §6 self-test | `amendment-retro-passes-its-own-verifier` | Phase E self-test invocation | test |
| §7 deprecation | `WARN-not-FAIL transitional window` | `verify-lifecycle-claim.sh --allow-warn` flag | cli-flag |
| §8 risk mitigation | `provider-distinct family parser` | `verify-lifecycle-claim.sh` provider parser function | function |
| §8 risk mitigation | `NFKC normalization` | `verify-lifecycle-claim.sh` forbidden-phrase scan | function |
| §8 risk | `User-facing Product-bypass` | §4.9 `validate-FL-product` + §4.10 fixtures | function + fixture |

No row carries an unanchored value. The single `(deferred)` row
(§5.5 later-patch follow-on) links to §9 Exclusion List per
Template 12 §11 rules.

## 12. Helper-divergence disclosure

The verifier consumes two existing helpers (`verify-d6-gate.sh`
as a subprocess, and Template 19's documented frontmatter shape as
a read-only reference) plus the python3+pyyaml runtime, and
introduces one new script in the deliverable's own surface.
Disclosure per Template 12 §12 schema:

| Helper (path / signature) | Existing consumer shape | New consumer need | Disposition | Rationale |
|---------------------------|-------------------------|-------------------|-------------|-----------|
| `scripts/verify-d6-gate.sh <final-approval-path>` | per-deliverable D.6 gate evaluator; one positional path; exits 0 (PASS) / 1 (FAIL) / 2 (SKIP) | called as a subprocess from `verify-lifecycle-claim.sh` to validate the D.6 row of a lifecycle claim | **Extend (no signature change)** | The existing signature (one positional, three exit codes) maps directly to what the new verifier needs. No fork; no parallel D.6 parser; no new flag added. The new consumer treats `verify-d6-gate.sh` as a black box and propagates its exit code. v1.2+ stable signature; revision risk minimal. |
| `python3 + pyyaml` (runtime) | declarative dependency for `verify-family-dispatch.sh` and `check-handoff.sh` | parser runtime for the new verifier | **Extend (no signature change)** | The runtime is already required by sibling verifiers; the new verifier inherits the dependency. No version pin tightening. README "Prerequisites" already lists pyyaml install instructions. |
| `templates/19-review-board-product.md` (Product-lens meta-prompt; documented frontmatter shape: `role: review-board-product`, `lens: product`, `status` enum: `completed` \| `halted`) | meta-prompt for Product reviewers; Template 19's documented scope is `B.1 / B.2 / D.2` boards when `user_facing: true`; consumed verbatim by Product worker dispatches | the verifier reads Template 19's documented frontmatter shape as the authoritative reference for validating Product-verdict files cited by the retro's `phase_b_product_verdict_paths` (one entry per executed user-facing Phase B board/round) and `phase_d2_product_verdict_path` (required) — read-only consumption; no edit | **Extend (no signature change)** | Template 19's frontmatter shape is already stable (role / lens / status enum unchanged since v1.1); the verifier asserts that shape on cited Product verdicts without modifying the template. No parallel reviewer template introduced. Should Template 19's frontmatter shape change in a future release, the verifier's Product-verdict frontmatter check is the only adapter point — single-file patch. |

The new file `scripts/verify-lifecycle-claim.sh` is itself NEW —
introduced by this deliverable. There is no existing helper with
the same shape; no parallel-helper risk. The verifier's body uses
the same bash + python3 heredoc style as
`verify-family-dispatch.sh` and `check-handoff.sh` to keep
adopter mental model consistent.

No silent divergence. No `Diverge (own helper)` rows.

## A.5 Self-review summary

Per Template 12 closing block, five self-review attestations with
evidence labels (revised in A-r3 to reflect the Issue 3 fix-pass:
the user-facing Product-verdict rule was sharpened from a literal
B.1 + B.2 filename assumption to a per-executed-board rule that
matches the framework's actual artifact model — `B.1`, any
`B.1-rN` rounds, plus a separate `B.2` board's verdict if
dispatched, plus the explicit D.2 Product verdict):

- **No TBD or placeholder content.** *Evidence:* every §1–§12
  section carries concrete prose; all five §5 Open Questions
  (§5.1, §5.2, §5.3, §5.4, §5.5) now carry an explicit Status
  of **Closed for this `v1.4.1` spec**, with the only follow-on
  (§5.5 mechanical promotion-gate) deferred to a later patch.
  The §11 enumeration table has zero placeholder rows; the only
  `(deferred)` row (§5.5 later-patch follow-on) links to §9
  Exclusion List per Template 12 rules.

- **Implementable from this spec by an unfamiliar developer.**
  *Evidence:* §4.1–§4.11 name CREATE / MODIFY actions per file
  with constraint notes; §9 Exclusion List explicitly enumerates
  every Cluster D file Phase C must edit or create (the A-r2
  fix-pass closed the prior contradiction where doctrine /
  template files were the only allowlisted surface). §10.1
  component diagram identifies every component plus external
  dependencies with a distinct border, and is now annotated
  with Template 19 as a read-only consumed reference. §10.2
  state machine shows error / SKIP / PASS / FAIL paths plus the
  `--postmortem` side branch and the `validate-FL-product`
  branch (≥1 entry per executed user-facing Phase B
  board/round + the D.2 path) sharpened in A-r3 per Issue 3
  closure. §11 maps every enum to a concrete
  anchor; §12 declares the helper-consumer pattern explicitly,
  including the new Template 19 row. Phase C author can
  implement `verify-lifecycle-claim.sh` from §4.9's pseudocode
  + constraints + §10.2 state machine without follow-up
  questions.

- **Both diagrams present and pass quality criteria.** *Evidence:*
  §10.1 architecture/component diagram names every component (10
  internal boxes + 2 external boxes), uses a distinct border
  style for external dependencies (`+:::...:::+` versus
  `+---...---+`), and shows data-flow direction (top-down
  doctrine → templates → verifier; subprocess arrow to the
  external `verify-d6-gate.sh`). The diagram is augmented with a
  one-line annotation documenting `templates/19-review-board-
  product.md` as a read-only consumed reference for Issue 3's
  Product-verdict frontmatter validation. §10.2 state machine
  shows parsing → mode-routing → branch validation → PASS/FAIL
  with explicit error edges (`usage-error` / `SKIP` / per-step
  `FAIL`) for every state, and includes the
  `validate user-facing Product verdicts` branch (≥1 entry per
  executed Phase B board + D.2 if `user_facing: true`,
  sharpened in A-r3 from the prior `B.1 + B.2 + D.2` literal
  shape) with explicit "skipped when user_facing: false" edge
  for the outside-framework / non-user-facing case. Diagrams
  remain text-based, embedded in this document, not external
  files. Every diagram component appears in §11 enumeration or
  §3 dependencies.

- **Every open question has a recommendation.** *Evidence:* §5.1
  recommends `(a) v1.4.1` (Status: Closed — the spec ships under
  `v1.4.1`); §5.2 recommends top-level `lifecycle_mode:`
  (Closed); §5.3 recommends NFKC-normalized regex with allowlist
  (Closed); §5.4 recommends append as P18 (Closed); §5.5
  recommends doctrine + template field + presence-check in this
  `v1.4.1` deliverable, with the mechanical promotion-gate
  deferred to a later patch (Closed for this `v1.4.1` spec;
  tracked for a later patch). Each Status line is explicit and
  the deliverable is internally consistent on `v1.4.1`.

- **Honest risk rating (defensible under adversarial review).**
  *Evidence:* §8 declares HIGH and lists six attack surfaces
  with mitigations + residual risks. Risks 1 (label-only
  bypass), 2 (hollow-artifact bypass), and 6 (User-facing
  Product-bypass) directly mirror the A-r2 review findings.
  A-r3 sharpens Risk 6's mitigation to per-entry path-existence
  + Template 19 frontmatter validation on
  `phase_b_product_verdict_paths` (≥1 required, one per
  executed user-facing Phase B board/round) plus an explicit
  Phase D.2 Product-verdict resolve-and-frontmatter check —
  replacing the earlier "B.1 + B.2 filename" assumption that
  did not match the framework's actual artifact model. The
  user-facing protection is not weakened: every executed
  user-facing Phase B board still requires its Product verdict;
  Phase D.2 still requires its Product verdict. The risk
  assessment acknowledges three residual gaps (forbidden-phrase
  paraphrase drift, future provider naming changes, adopters
  who never upgrade) plus one Issue-3 residual (stub
  Product-verdict files that pass structural checks but fail
  qualitative review — Phase D.2's product-lens reviewer
  remains the qualitative gate) rather than claiming the
  amendment closes the entire failure class. A Phase D
  adversarial reviewer can attack each named mitigation; the
  spec does not over-promise.

### A-r3 closure attestation

The A-r3 fix-pass replaced every normative "B.1 + B.2"
filename slot reference with the framework-accurate "one
Product verdict per executed user-facing Phase B review
board/round" rule. The change touches §2 (Cluster D
description), §4.1 (P18 user-facing extension), §4.3 (README
verification-table row), §4.6 (retro body schema, prose,
halt conditions), §4.9 (verifier `validate-FL-product`
subtree), §4.10 (the two user-facing fixture descriptions),
§6 (test-strategy bullets and the second negative
self-test), §8 (Risk 6 mitigation), §10.2 (state-machine
box body), §11 (already-correct enumeration rows verified),
and §12 (Template 19 helper-divergence row updated for
status-enum precision). Phase D.2 Product-verdict remains
explicitly required. Template 19 remains the authoritative
Product-verdict shape reference. No other normative rule
changed; provider-distinctness exclusion for Product remains
intact; engineering-family rules unchanged; verifier
hollow-value / forbidden-phrase / D.6-subprocess /
postmortem branches unchanged.

This spec is ready for Phase B review-board dispatch.
