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
mechanical verifier (`scripts/verify-lifecycle-claim.sh`) exercised by
ten regression fixtures wired into `verify-all.sh`. It does **not**
change any role definition, phase state machine, or existing verifier
signature; the `manifest_version` enum is widened by exactly one entry
(`"1.4.1"`) per release-discipline §1 (`framework.md`), additively, with
no impact on v1.0.0–v1.4.0 manifest validity. The verifier consumes the
existing `verify-d6-gate.sh` as a subprocess without altering it. Target
release: **v1.4.1**, with the release line held open per build plan §9
if Phase B/D evidence shows the implementation surface widening past
patch class.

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
  `scripts/verify-lifecycle-claim.sh` (new), ten
  `examples/lifecycle-claim-*.md` fixtures (new — enumerated in
  §4.10; `lifecycle-claim-author-family-bypass.md` was added in
  A-r4 to close B.3 SPEC-4; `lifecycle-claim-missing-role.md`
  and `lifecycle-claim-same-provider-adversarial.md` were added
  in A-r6 to close B.3 r5 SPEC-6) plus the
  `examples/d6-gate-fixture-failed.md` helper fixture,
  `scripts/verify-all.sh` wiring (modify), and two additive edits
  to `manifest/deliverable-manifest.schema.yaml`: (a) appending
  `"1.4.1"` to the `manifest_version` enum per release-discipline
  §1 (added in A-r4 to close B.3 SPEC-1) and (b) adding a single
  optional top-level `lifecycle_mode` field (with a demonstrating
  line in `manifest/example-user-facing-manifest.yaml`). The
  verifier asserts structural and semantic content — required
  fields, valid phase markers, non-empty canonical values, P3
  author-family exclusion on Phase B family verdicts, ≥3 distinct
  non-author family verdicts on Phase B, ≥1 resolvable Phase B
  Product verdict (per-executed-board cross-check when
  `--manifest` supplied) plus the D.2 Product verdict when
  `user_facing: true`, and a clean D.6 gate via subprocess to
  `verify-d6-gate.sh`.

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
- **Manifest schema extensions beyond (a) the single optional
  `lifecycle_mode:` top-level field and (b) the additive `"1.4.1"`
  entry on the `manifest_version` enum required by release-discipline
  §1.** A larger schema rework would exceed patch class. The two
  additive changes preserve backward compatibility for v1.0.0–v1.4.0
  manifests; pre-v1.4.1 adopters continue to validate unchanged.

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
   > - a Phase B engineering review board missing the required
   >   role-set {`peer`, `alignment`, `adversarial`} from
   >   distinct non-author families (`missing-role` /
   >   `duplicate-role`),
   > - a Phase B `adversarial`-role verdict whose family shares
   >   provider segment (first hyphen-delimited segment of
   >   family name) with the author family
   >   (`same-provider-adversarial`),
   > - fewer than three distinct family verdicts at Phase B
   >   (cardinality belt-and-suspenders, implied once the
   >   role-set rule above passes),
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
   > For Phase B engineering backing, the cited
   > `phase_b_family_verdicts` set MUST contain the engineering
   > role-set {`peer`, `alignment`, `adversarial`} from distinct
   > non-author families (P3/P4), AND the `adversarial`-role
   > verdict's family MUST have provider segment (first
   > hyphen-delimited segment of family name) DIFFERENT from
   > `author_family`'s provider segment (P3 v1.2+
   > adversarial-family invariant). The verifier parses each
   > cited verdict file's `role:` and `family:` frontmatter and
   > enforces both rules unconditionally on FL retros — there is
   > no `manifest_version` floor on these checks because FL
   > backing is itself a v1.4.1+ doctrine layer.
   > Engineering-role-set breaches emit `missing-role` /
   > `duplicate-role`; same-provider adversarial emits
   > `same-provider-adversarial`. Product verdicts are explicitly
   > OUT of the engineering role-set math (the next paragraph's
   > user-facing extension governs Product). (Added in A-r6 to
   > close B.3 r5 SPEC-6.)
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
   > section. The verifier mechanically enforces a `≥1`
   > resolvable Phase B Product verdict floor (always) plus the
   > Phase D.2 Product verdict (always) when `user_facing: true`;
   > per-executed-board cardinality cross-check fires only when
   > `--manifest <path>` is supplied to the verifier and the
   > manifest declares `review_rounds[]`. Without `--manifest`,
   > the verifier emits an
   > `info-product-verdict-cardinality-skipped` line (info-only)
   > and the `≥1` floor is the binding gate. A `framework
   > lifecycle` claim on a user-facing deliverable that breaches
   > the `≥1` floor or omits the Phase D.2 Product verdict is
   > rejected with a `missing-product-verdict` diagnostic.
   > Provider-distinctness is NOT required for the Product verdict
   > (Template 19 § "… may be the
   > same as one of the three engineering families, provided the
   > Product review runs in a separate worker session under P10").
   > P3 author-family exclusion still applies to the Product
   > lens — Template 19's "three engineering families" are the
   > three NON-AUTHOR engineering reviewer families (P3 universal
   > author-family exclusion per `framework.md`); a Product
   > verdict whose `family:` frontmatter equals `author_family`
   > is rejected by the verifier with
   > `author-family-in-product-review`. (Added in A-r8 to close
   > B.3 r7 SPEC-8.)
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

   | `verify-lifecycle-claim.sh` (v1.4.1) | parses a Template-08 retro or session-archive log; asserts mode-label canonical, lifecycle-backing artifacts present + structurally valid (Phase B engineering role-set {peer, alignment, adversarial} from distinct non-author families with adversarial provider != author provider, ≥3 distinct non-author families implied; ≥1 resolvable Phase B Product verdict (per-executed-board cross-check requires `--manifest`) plus the D.2 Product verdict when `user_facing: true`; D.6 PASSED via `verify-d6-gate.sh` subprocess), forbidden-phrase grep clean for `outside-framework` mode. Per-deliverable: `bash scripts/verify-lifecycle-claim.sh --retro <path>`. Bundle regression runs ten fixtures under `examples/lifecycle-claim-*.md`. |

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
   author_family: <claude-opus | claude-sonnet | codex | gemini | ...>   # author family for this deliverable; mirrors manifest model_assignments[phase: A] author entry AND the cited Phase A spec frontmatter `family:`. Required when mode_label = framework lifecycle. Source-of-truth for P3 author-family exclusion enforcement on phase_b_family_verdicts.
   phase_a_spec_path: <path or "n/a (outside-framework)">
   phase_b_canonical_verdict_path: <path or "n/a">
   phase_b_family_verdicts:
     # Engineering reviewer verdicts (peer / alignment / adversarial).
     # When mode_label = framework lifecycle, the cited set MUST contain
     # one peer + one alignment + one adversarial verdict from distinct
     # non-author families (P3/P4 engineering role-set) AND the verdict
     # carrying `role: adversarial` MUST have provider != author_family's
     # provider (P3 v1.2+ adversarial-family invariant). verify-lifecycle-
     # claim.sh parses each verdict file's `role:` and `family:` frontmatter
     # and enforces both rules. P3 author-family exclusion is also enforced
     # against author_family above. ≥3 distinct non-author families is the
     # belt-and-suspenders cardinality floor (implied once role-set is met).
     # Product verdicts are NOT in this list — see phase_b_product_verdict_paths.
     - <path>   # family 1 (one of: peer / alignment / adversarial)
     - <path>   # family 2 (distinct family, distinct role)
     - <path>   # family 3 (distinct family, distinct role)
   phase_b_product_verdict_paths:   # one entry per executed user-facing Phase B review board/round; ≥1 resolvable entry is the mechanically enforced floor when user_facing: true; per-board cardinality cross-check requires --manifest <path> at verify time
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
   > When `mode_label: framework lifecycle`, `author_family` MUST
   > be declared. The verifier uses this field as the source of
   > truth for P3's author-family exclusion: every entry in
   > `phase_b_family_verdicts` whose verdict-file frontmatter
   > carries `family: <author_family>` is rejected with the
   > `author-family-in-review` diagnostic. The declared
   > `author_family` MUST agree with both (a) the manifest's
   > `model_assignments[phase: A].assignments` author entry when
   > `--manifest <path>` is supplied to the verifier, and (b) the
   > cited Phase A spec frontmatter's `family:` field resolved via
   > `phase_a_spec_path`. Disagreement between the retro field and
   > either source emits the `author-family-disagreement`
   > diagnostic and FAILs.
   >
   > When `mode_label: framework lifecycle`, the cited
   > `phase_b_family_verdicts` set MUST satisfy the engineering
   > role-set + adversarial-provider invariants directly mirroring
   > `framework.md` P3/P4 (engineering review board) and P3 v1.2+
   > (adversarial-family invariant). Specifically:
   > (i) parsing each cited verdict file's `role:` frontmatter, the
   > set MUST contain at least one `peer`, one `alignment`, and one
   > `adversarial` engineering verdict; any role-set missing one or
   > more of {`peer`, `alignment`, `adversarial`} emits
   > `missing-role` and FAILs (including the case where another
   > role is duplicated in place of a missing required role —
   > e.g., {peer, peer, alignment} with adversarial absent →
   > `missing-role`); `duplicate-role` is reserved for role-sets
   > where all three required roles are already present and one
   > or more roles are duplicated (e.g.,
   > {peer, peer, alignment, adversarial} → `duplicate-role`);
   > (ii) the three required-role verdicts MUST come from distinct
   > non-author families (each family's frontmatter `family:` is
   > parsed and the role-bearing-family triple checked for
   > distinctness); and
   > (iii) the verdict carrying `role: adversarial` MUST have
   > provider segment (first hyphen-delimited segment of family
   > name; `claude-opus` → `claude`, `claude-sonnet` → `claude`,
   > `codex` → `codex`, `gemini` → `gemini`) DIFFERENT from
   > `author_family`'s provider segment; same-provider adversarial
   > emits `same-provider-adversarial` and FAILs. Product verdicts
   > are explicitly OUT of this engineering role-set math —
   > Product is its own role recorded in
   > `phase_b_product_verdict_paths` (Template 19 permission to
   > overlap one **non-author** engineering reviewer family in a
   > separate P10 worker session; P3 author-family exclusion
   > still applies — the Product family MUST NOT equal
   > `author_family`, and the verifier emits
   > `author-family-in-product-review` when it does). Verifier
   > rules live in §4.9 and the state machine in §10.2.
   >
   > When `user_facing: true`, the `phase_b_product_verdict_paths`
   > list MUST be non-empty: `≥1` resolvable Phase B Product
   > verdict is the mechanically enforced floor. The framework's
   > normative expectation is one Product verdict per executed
   > user-facing Phase B review board/round (`B.1`, any `B.1-rN`
   > rounds, plus a separate `B.2` board's Product verdict if
   > dispatched); the per-board cardinality cross-check requires
   > a manifest with `review_rounds[]` declared and is performed
   > only when `--manifest <path>` is supplied to the verifier.
   > Without `--manifest`, the verifier enforces the `≥1` floor
   > and emits an `info-product-verdict-cardinality-skipped` line
   > (info-only; does not change exit status). Every cited path
   > MUST resolve to an existing Product verdict file whose
   > frontmatter matches Template 19's documented shape (`role:
   > product`, `status: completed`; the `id` field follows the
   > `<DELIVERABLE_ID>-<PHASE_ID>-<FAMILY>-product` pattern). Phase
   > B Product verdicts cited as backing for a `framework
   > lifecycle` claim MUST carry `status: completed` — a `halted`
   > status indicates the Product reviewer halted before
   > completing the review and does not constitute valid backing.
   > `phase_d2_product_verdict_path` MUST resolve to an existing
   > Product verdict file (the Phase D.2 Product verdict is
   > non-optional for user-facing deliverables). When
   > `user_facing: false`, `phase_b_product_verdict_paths` MAY be
   > empty and `phase_d2_product_verdict_path` MAY be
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
     is empty (`≥1` floor breach), or any cited path does not
     resolve to an existing Product verdict file, or
     `phase_d2_product_verdict_path` is missing or does not
     resolve to an existing file. Halt; escalate.
   - The retrospective claims `mode_label: framework lifecycle`
     AND `user_facing: true` AND any cited Phase B Product
     verdict OR the cited Phase D.2 Product verdict carries
     `family: <author_family>` in its frontmatter (P3
     author-family exclusion breach for the Product lens —
     Template 19 permits Product overlap with one of the three
     non-author engineering reviewer families, not with the
     author family). Halt; escalate. (Added in A-r8 to close
     B.3 r7 SPEC-8.)
   - The retrospective claims `mode_label: framework lifecycle`
     but `author_family` is missing, OR any entry in
     `phase_b_family_verdicts` carries `family: <author_family>`
     in its frontmatter (P3 author-family exclusion breach), OR
     the declared `author_family` disagrees with the cited Phase
     A spec frontmatter `family:` field or (when `--manifest`
     supplied) with the manifest's
     `model_assignments[phase: A].assignments` author entry.
     Halt; escalate.
   - The retrospective claims `mode_label: framework lifecycle`
     but `phase_b_family_verdicts` does NOT contain the required
     engineering role-set {`peer`, `alignment`, `adversarial`}
     parsed from each cited verdict's `role:` frontmatter (P3/P4
     engineering review-board breach). Any role-set missing one
     or more of {`peer`, `alignment`, `adversarial`} → emit
     `missing-role` diagnostic (including the case where a role
     is duplicated in place of a missing required role — e.g.,
     {peer, peer, alignment} with adversarial absent →
     `missing-role`); a role-set where all three required roles
     are already present and one or more roles are duplicated
     → emit `duplicate-role` diagnostic. Halt; escalate. (Added
     in A-r6 to close B.3 r5 SPEC-6; diagnostic semantics
     normalized in A-r9.)
   - The retrospective claims `mode_label: framework lifecycle`
     but the verdict carrying `role: adversarial` has provider
     segment (first hyphen-delimited segment of family name)
     EQUAL to `author_family`'s provider segment (P3 v1.2+
     adversarial-family invariant breach). Emit
     `same-provider-adversarial` diagnostic. Halt; escalate.
     (Added in A-r6 to close B.3 r5 SPEC-6.)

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
│   ├── author-family resolution: take author_family from the
│   │     retro's ## Lifecycle backing artifacts section. Cross-
│   │     check against (a) --manifest <path>.model_assignments
│   │     [phase: A] author entry when --manifest is supplied;
│   │     (b) the cited phase_a_spec_path frontmatter `family:`.
│   │     Any disagreement emits an `author-family-disagreement`
│   │     diagnostic and FAILs. Missing author_family on an FL
│   │     retro emits `author-family-unattested` and FAILs.
│   ├── author-family exclusion (P3 enforcement): for every entry
│   │     in phase_b_family_verdicts, parse the verdict file's
│   │     `family:` frontmatter; FAIL with `author-family-in-review`
│   │     diagnostic if ANY entry's family equals author_family.
│   │     When a manifest is supplied, MAY delegate this check to
│   │     verify-p3.sh; the in-script check is canonical so the
│   │     bundle remains self-contained when no manifest is
│   │     available.
│   ├── role-set validation (P3/P4 engineering review-board): parse
│   │     each cited Phase B verdict file's `role:` frontmatter;
│   │     the cited set MUST contain at least one `peer`, one
│   │     `alignment`, and one `adversarial` engineering verdict,
│   │     and the three required-role verdicts MUST come from
│   │     distinct non-author families (each role-bearing family
│   │     is parsed from the verdict's `family:` frontmatter and
│   │     the triple checked for distinctness). Diagnostic
│   │     contract: any role-set missing one or more of
│   │     {`peer`, `alignment`, `adversarial`} → emit
│   │     `missing-role` diagnostic and FAIL — this includes the
│   │     case where another role appears multiple times in place
│   │     of the missing required role (e.g.,
│   │     {peer, peer, alignment} → adversarial absent →
│   │     `missing-role`). `duplicate-role` is reserved for
│   │     role-sets where all three required roles are already
│   │     present and one or more roles are duplicated (e.g.,
│   │     {peer, peer, alignment, adversarial} → all required
│   │     roles present + duplicate peer → `duplicate-role`).
│   │     Product verdicts are explicitly OUT of this set — they
│   │     are recorded in phase_b_product_verdict_paths and
│   │     validated under §validate-FL-product. (Added in A-r6
│   │     to close B.3 r5 SPEC-6; diagnostic semantics
│   │     normalized in A-r9 to close B.3 r8 SPEC-6 regression.)
│   ├── adversarial-provider distinctness (P3 v1.2+ invariant):
│   │     the family carrying `role: adversarial` (located via
│   │     the role-set step above) MUST have provider segment
│   │     (first hyphen-delimited segment of family name;
│   │     `claude-opus` and `claude-sonnet` share provider
│   │     `claude`; `codex` and `gemini` each form their own
│   │     provider) DIFFERENT from author_family's provider
│   │     segment. Same-provider adversarial → emit
│   │     `same-provider-adversarial` diagnostic and FAIL. The
│   │     check is enforced unconditionally on FL retros — this
│   │     spec amends FL backing for v1.4.1+ adopters; pre-v1.2
│   │     manifest grandfathering (framework.md P3 v1.2+
│   │     paragraph) does NOT apply to FL backing because FL is
│   │     a v1.4.1+ doctrine layer. (Added in A-r6 to close B.3
│   │     r5 SPEC-6.)
│   ├── ≥3 distinct non-author families on phase_b_family_verdicts
│   │     (after author-family exclusion + role-set validation
│   │     above; parsed from each verdict file's `family:`
│   │     frontmatter). Cardinality is implied once the role-set
│   │     + adversarial-provider rules above pass — preserved as
│   │     belt-and-suspenders coverage so a malformed retro that
│   │     somehow bypasses the role-set walk still fails the
│   │     count. The prior "at least one provider-distinct
│   │     family" weak rule is superseded by the stricter
│   │     adversarial-provider distinctness check above.
│   │     (Refactored in A-r6 for B.3 r5 SPEC-6.)
│   ├── §validate-FL-product (only when user_facing == true on the
│   │     retro OR --manifest <path> is supplied AND
│   │     manifest.user_facing == true)
│   │     ├── presence + non-empty list check (≥1 floor;
│   │     │     mechanically enforced regardless of manifest):
│   │     │     phase_b_product_verdict_paths MUST contain ≥1
│   │     │     resolvable entry. Per-board cardinality cross-check
│   │     │     fires only when --manifest is supplied AND the
│   │     │     manifest declares review_rounds[]; without
│   │     │     manifest, emit `info-product-verdict-cardinality-
│   │     │     skipped` (info-only; does not change exit status).
│   │     ├── per-entry path-existence + Template-19 frontmatter
│   │     │     validation for every entry of
│   │     │     phase_b_product_verdict_paths (role: product,
│   │     │     status: completed; the `id` field follows the
│   │     │     <DELIVERABLE_ID>-<PHASE_ID>-<FAMILY>-product
│   │     │     pattern; no `lens` field is checked — Template 19
│   │     │     does not declare one)
│   │     ├── path-existence + Template-19 frontmatter validation
│   │     │     on phase_d2_product_verdict_path (REQUIRED — the
│   │     │     Phase D.2 Product verdict is non-optional for
│   │     │     user-facing deliverables; same `role: product`,
│   │     │     `status: completed` contract)
│   │     ├── on any presence/T19-frontmatter failure: emit
│   │     │     `missing-product-verdict` diagnostic and FAIL with
│   │     │     exit 1
│   │     └── author-family exclusion for Product (P3
│   │           enforcement): for every entry in
│   │           phase_b_product_verdict_paths AND for
│   │           phase_d2_product_verdict_path, parse the Product
│   │           verdict file's `family:` frontmatter; FAIL with
│   │           `author-family-in-product-review` diagnostic if
│   │           ANY Product verdict's family equals author_family
│   │           (sourced from the FL author-family resolution
│   │           step earlier in this branch). The check fires
│   │           unconditionally on user-facing FL retros — no
│   │           `--manifest` required. Product MAY overlap a
│   │           non-author engineering reviewer family per
│   │           Template 19's permission; author-family overlap
│   │           is rejected because P3 excludes the author family
│   │           from reviewing its own artifact in any lens
│   │           (framework.md P3 + user-facing extension;
│   │           templates/19-review-board-product.md:18;
│   │           playbook.md:536). (Added in A-r8 to close B.3 r7
│   │           SPEC-8.)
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
  overlap with one of the three non-author engineering reviewer
  families when the Product review runs in a separate worker
  session under P10. The v1.2+ adversarial-family
  provider-distinctness invariant is specific to the adversarial
  role and does not extend to Product.
- Author-family exclusion (P3) **IS** applied to every cited
  Product verdict — both each entry in
  `phase_b_product_verdict_paths` and the
  `phase_d2_product_verdict_path`. P3 excludes the author family
  from reviewing its own artifact in any lens (`framework.md:127`
  + the P3 user-facing extension at `framework.md:167`); Template
  19's "may be the same as one of the three engineering families"
  (`templates/19-review-board-product.md:18`) refers to the three
  **non-author** engineering reviewer families per
  `playbook.md:536-557`. `§validate-FL-product` parses each Product
  verdict file's `family:` frontmatter and emits
  `author-family-in-product-review` (FAIL) when any Product
  verdict's family equals `author_family`. Product MAY overlap a
  non-author engineering reviewer family in a separate P10 worker
  session; Product MUST NOT equal the author family. (Added in
  A-r8 to close B.3 r7 SPEC-8.)
- Author-family exclusion (P3) IS applied to every Phase B family
  verdict in the engineering review board (peer / alignment /
  adversarial / verifier). The `author_family` source-of-truth is
  the retro's `## Lifecycle backing artifacts` section, cross-
  checked against the manifest's `model_assignments[phase: A]`
  author entry (when `--manifest` is supplied) and the cited Phase
  A spec frontmatter `family:` field. Disagreement between sources
  emits `author-family-disagreement` and FAILs.
- Engineering role-set validation parses each cited Phase B
  verdict file's `role:` frontmatter literally; only the canonical
  Template-03/04/05 values (`peer`, `alignment`, `adversarial`)
  count toward the engineering role-set. Verdicts whose `role:`
  is `verifier`, `meta-consolidator`, `author`, or `product` are
  OUT of the engineering role-set math (Product is recorded in
  `phase_b_product_verdict_paths` and validated under
  §validate-FL-product). Missing `role:` frontmatter on any
  cited verdict file FAILs with `missing-role` (the file cannot
  be classified into the role-set walk). (Added in A-r6 to close
  B.3 r5 SPEC-6.)
- Adversarial-provider distinctness (P3 v1.2+ invariant) is
  enforced unconditionally on FL retros — there is no `manifest_
  version` floor on this check because FL backing is itself a
  v1.4.1+ doctrine layer. Provider parsing is the first
  hyphen-delimited segment of the `family:` string. (Added in
  A-r6 to close B.3 r5 SPEC-6.)

### 4.10 `frameworks/llm-dev-v1/examples/lifecycle-claim-*.md` — CREATE (10 fixtures)

**Purpose.** Regression coverage for the verifier; exercises every
branch of the state machine including the user-facing
Product-verdict branch added by Issue 3 and the engineering
role-set + adversarial-provider distinctness branches added in
A-r6 to close B.3 r5 SPEC-6.

**Approach.** Ten fixtures under `examples/`, each a complete
Template-08 retrospective markdown body with whichever frontmatter
+ `## Lifecycle backing artifacts` content the test exercises. The
ten fixtures are enumerated in the table below;
`lifecycle-claim-author-family-bypass.md` was added in A-r4 to
close B.3 SPEC-4, and `lifecycle-claim-missing-role.md` +
`lifecycle-claim-same-provider-adversarial.md` were added in A-r6
to close B.3 r5 SPEC-6 (engineering role-set + adversarial-
provider distinctness regression).

| Fixture | Mode label | Expected verifier outcome | What it exercises |
|---|---|---|---|
| `lifecycle-claim-happy-path.md` | `framework lifecycle` | exit 0 | All paths resolve; `author_family` declared and absent from `phase_b_family_verdicts`; ≥3 distinct non-author family verdicts; D.6 gate PASSED; no forbidden phrases. |
| `lifecycle-claim-hollow-artifact.md` | `framework lifecycle` | exit 1 | D.6 path declared, file exists, but the gate has a `FAILED` row — verifier subprocess to `verify-d6-gate.sh` returns non-zero; verifier reports the failed row. |
| `lifecycle-claim-missing-artifact.md` | `framework lifecycle` | exit 1 | Phase B canonical verdict path declared but the file does not exist; verifier emits `missing-artifact` diagnostic with the absent path. |
| `lifecycle-claim-label-bypass.md` | `framework lifecycle` | exit 1 | All paths set to `TBD`, empty strings, or whitespace; verifier emits `hollow-field` diagnostics row by row. |
| `lifecycle-claim-outside-framework.md` | `outside-framework direct implementation` | exit 0 | Disclaimer present verbatim; no forbidden phrases; all path fields `n/a`. |
| `lifecycle-claim-user-facing.md` | `framework lifecycle` | exit 0 | `user_facing: true`; `author_family` declared and absent from engineering board; `phase_b_product_verdict_paths` lists ≥1 user-facing Phase B Product verdict (e.g., a `B.1` round artifact under Template 19) AND `phase_d2_product_verdict_path` resolves to a D.2 Product verdict; all Template-19 frontmatter checks pass (`role: product`, `status: completed`; no `lens` field is checked); fixture is invoked WITHOUT `--manifest` so per-board cardinality cross-check is skipped (info-only line emitted; `≥1` floor satisfied); ≥3 distinct non-author engineering families on Phase B; D.6 gate PASSED. |
| `lifecycle-claim-missing-product-verdict.md` | `framework lifecycle` | exit 1 | `user_facing: true`; one of: empty `phase_b_product_verdict_paths` (`≥1` floor breach), an unresolvable Phase B Product verdict path, or a missing / unresolvable `phase_d2_product_verdict_path`; verifier emits `missing-product-verdict` diagnostic. |
| `lifecycle-claim-author-family-bypass.md` | `framework lifecycle` | exit 1 | `author_family: gemini`; `phase_b_family_verdicts` lists three distinct families {`gemini` adversarial, `claude-sonnet` peer, `codex` alignment} that satisfy the prior-spec's "≥3 distinct families" check AND the prior weak "at least one provider-distinct family" rule, but include the author family (`gemini`) in the engineering review set; verifier emits `author-family-in-review` diagnostic and FAILs (this fires before the new role-set + adversarial-provider checks under the §4.9 ordering). Regresses the SPEC-4 P3 author-family-exclusion bypass. |
| `lifecycle-claim-missing-role.md` | `framework lifecycle` | exit 1 | `author_family: claude-opus`; `phase_b_family_verdicts` cites three verdicts from distinct non-author families with role frontmatter `{peer, peer, alignment}` (e.g., `codex` peer, `gemini` peer, `claude-sonnet` alignment) — the engineering role-set is missing the required `adversarial` role; verifier emits `missing-role` diagnostic and FAILs. Regresses the SPEC-6 P3/P4 engineering role-set bypass. The companion shape `{peer, alignment, alignment}` (missing peer/adversarial mirror) is covered by a §6 negative self-test rather than a separate fixture; the duplicate-role variant `{peer, peer, alignment, adversarial}` (4 entries; all roles satisfied; duplicate peer) is also covered by a §6 negative self-test. (Added in A-r6 to close B.3 r5 SPEC-6.) |
| `lifecycle-claim-same-provider-adversarial.md` | `framework lifecycle` | exit 1 | `author_family: claude-opus`; `phase_b_family_verdicts` cites `{codex peer, gemini alignment, claude-sonnet adversarial}` — the engineering role-set is complete and the three reviewers are distinct non-author families, but the adversarial reviewer's provider segment (`claude` from `claude-sonnet`) equals `author_family`'s provider segment (`claude` from `claude-opus`); verifier emits `same-provider-adversarial` diagnostic and FAILs. Regresses the SPEC-6 P3 v1.2+ adversarial-family invariant bypass. (Added in A-r6 to close B.3 r5 SPEC-6.) |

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

1. Do **NOT** insert `verify-lifecycle-claim.sh` into the generic
   `checks=( ... )` array. The verifier requires an explicit input
   flag (`--retro <path>`, `--archive-log <path>`, or
   `--postmortem <path>`) and emits exit 64 (usage-error) when
   invoked with no arguments — the generic `checks=( ... )` driver
   passes no arguments and would surface a spurious usage-error
   under the bundle conformance suite. The verifier is exercised
   exclusively by the new fixture-regression block (step 2 below),
   which invokes it with explicit fixture paths. The
   `checks=( ... )` array is unchanged in this deliverable. (DB-1
   closure from B.3.)

2. Add a fixture-regression block following the existing
   `d6-gate-fixture` block. Each of the ten
   `lifecycle-claim-*.md` fixtures (the original five plus the
   two user-facing fixtures added in A-r3 plus the A-r4
   author-family-bypass fixture plus the two A-r6 SPEC-6
   fixtures — `lifecycle-claim-missing-role.md` and
   `lifecycle-claim-same-provider-adversarial.md` — added in
   §4.10) runs through the verifier with the expected exit
   code; the block exits non-zero if any fixture's outcome
   differs from expectation. Pattern mirrors the
   `r24-unicode-label-fixture.py` invocation: invoke the
   verifier with `--retro <fixture>` (or `--archive-log
   <fixture>` for outside-framework cases), capture exit,
   compare to a table of expected outcomes.

3. The block uses `mktemp -d` for any fixture that needs writable
   sibling files (e.g., the deliberately broken D.6 gate variant)
   so the bundled fixtures remain git-clean.

**Constraints.**

- Do not reorder existing array entries; do not add a new entry
  for `verify-lifecycle-claim.sh` (per step 1 above).
- The fixture block exits non-zero on any unexpected outcome;
  uses `bash` not `python3` (consistent with the `verify-d6-gate`
  fixture pattern, not the python-based `r24/r25/r26/m5/m8/s8`
  fixtures, because the verifier itself is bash-shaped).

### 4.12 `frameworks/llm-dev-v1/manifest/deliverable-manifest.schema.yaml` — MODIFY

**Purpose.** Two additive schema edits required for the v1.4.1
release: (a) widen the `manifest_version` enum per release-discipline
§1; (b) add the optional top-level `lifecycle_mode` field promised
in §5.2. Added in A-r4 to close B.3 SPEC-1 (release-discipline
internal consistency).

**Approach.**

1. Append `"1.4.1"` to the `enum:` list at the `manifest_version`
   property (current enum:
   `["1.0.0", "1.1.0", "1.1.1", "1.2.0", "1.3.0", "1.4.0"]`). This
   is a release-discipline §1 requirement for any bundle-version
   bump (`framework.md` § Release discipline at line 823;
   `verify-version-bump.sh` rejects a release whose CHANGELOG
   version is missing from the schema enum). The append is purely
   additive — the six existing entries remain in their current
   order and continue to validate pre-v1.4.1 adopter manifests
   unchanged.

2. Update the `manifest_version` property's `description:` block
   prose to mention v1.4.1 in the version-additions narrative.
   Sample wording, consistent with the existing v1.0..v1.4 voice:

   > v1.4.1 widens the enum additively to accept `"1.4.1"` stamps
   > from adopters opting into `verify-lifecycle-claim.sh`
   > (P18) enforcement. No other enforcement is layered at the
   > schema level for v1.4.1; the optional top-level
   > `lifecycle_mode` field is the only other v1.4.1 additive
   > change.

3. Add the optional top-level `lifecycle_mode` property (the
   §5.2 promise). Schema fragment:

   ```yaml
   lifecycle_mode:
     description: |
       (v1.4.1+) Canonical mode label for the deliverable.
       `framework lifecycle` (default) — runs the full A → B → C
       → D → E lifecycle and produces every backing artifact;
       `outside-framework direct implementation` — workers may
       use the framework's reference docs but produce no
       framework-labeled archive artifacts; `product-recovery
       review` — retroactive review of work originally produced
       under a non-framework process. Set by the orchestrator at
       deliverable open; switching modes mid-deliverable requires
       user authorization (framework.md § P18). Optional;
       absent / null defaults to `framework lifecycle` for v1.4.1+
       adopters and is omitted for pre-v1.4.1 manifests.
     type: string
     enum: [framework lifecycle, outside-framework direct implementation, product-recovery review]
     default: framework lifecycle
   ```

   Place the new property anywhere within the existing
   `properties:` block; conventional placement is alongside
   sibling top-level invariants like `watch_item` and
   `anchor_parity_strict`.

**Constraints.**

- Pre-v1.4.1 manifests (those stamping `manifest_version` `"1.0.0"`
  through `"1.4.0"`) MUST continue to validate against the v1.4.1
  schema. The `required:` list is unchanged; both edits are
  additive only.
- Do not edit any existing `manifest_version` enum entry (no
  reordering, no removal). The six existing entries are
  load-bearing for adopters per release-discipline §1.
- Do not introduce a `required: lifecycle_mode` invariant —
  pre-v1.4.1 manifests must validate without the field.
- No `allOf:` cross-field invariants are added for
  `lifecycle_mode` in this deliverable; mechanical mode-vs-retro
  cross-checks live in `verify-lifecycle-claim.sh --manifest`,
  not in the schema.

## 5. Open Questions

### 5.1 Release line: `v1.4.1` patch versus a later minor?

- **Options.**
  - (a) `v1.4.1` patch release — additive doctrine + verifier +
    fixtures; no role / schema / phase-machine break.
  - (b) `v1.5.0` minor release — same content, but signals a
    larger doctrine bump.
- **Recommendation.** **(a) `v1.4.1`.** The amendment adds one
  principle (with a user-facing extension paragraph), one
  verifier, one optional manifest field, ten new fixtures plus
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

- Ten `lifecycle-claim-*.md` fixtures exercise:
  - happy-path FL retro (`author_family` declared, absent from
    `phase_b_family_verdicts`; engineering role-set
    {peer, alignment, adversarial} present from distinct
    non-author families; adversarial provider != author
    provider) → PASS
  - hollow D.6 gate → FAIL with row diagnostic
  - missing artifact → FAIL with path diagnostic
  - label-bypass (all hollow values) → FAIL with hollow-field
    diagnostic
  - outside-framework retro → PASS
  - user-facing happy-path FL retro (`user_facing: true` with
    ≥1 resolvable Phase B Product verdict AND a resolvable D.2
    Product verdict, all matching Template 19 frontmatter shape:
    `role: product`, `status: completed`; no `lens` field
    checked) → PASS
  - user-facing missing-product-verdict (`user_facing: true`
    with one of: empty `phase_b_product_verdict_paths`, an
    unresolvable Phase B Product path, or a missing /
    unresolvable `phase_d2_product_verdict_path`) → FAIL with
    `missing-product-verdict` diagnostic
  - author-family bypass (`author_family` declared,
    `phase_b_family_verdicts` includes the author family in the
    engineering board) → FAIL with `author-family-in-review`
    diagnostic. Regresses the SPEC-4 P3 bypass surfaced in B.3.
  - missing-role engineering board (`{peer, peer, alignment}`
    cited; adversarial absent) → FAIL with `missing-role`
    diagnostic. Regresses the SPEC-6 P3/P4 engineering
    role-set bypass. (Added in A-r6.)
  - same-provider adversarial (`author_family: claude-opus`;
    adversarial verdict's family `claude-sonnet` shares
    provider `claude` with the author) → FAIL with
    `same-provider-adversarial` diagnostic. Regresses the
    SPEC-6 P3 v1.2+ adversarial-family invariant bypass.
    (Added in A-r6.)
- One environment fixture asserts the verifier's `exit 2` (skip)
  behavior under missing pyyaml. Pattern: invoke under a
  scrubbed `PYTHONPATH` and assert exit 2 with the SKIP message
  on stderr. (Reuses the existing `verify-family-dispatch.sh`
  skip pattern.)

### Schema / release-discipline tests

- `bash scripts/verify-version-bump.sh` asserts the v1.4.1
  CHANGELOG row maps into the `manifest_version` enum after
  Phase C's release-stamp commit. Without `"1.4.1"` in the enum,
  this verifier rejects the release per `framework.md`
  § Release discipline (line 823). Added to test coverage in A-r4
  to close B.3 SPEC-1.
- `manifest-validates-with-manifest_version-1.4.1`: a fixture
  manifest stamping `manifest_version: "1.4.1"` passes
  `verify-schema.sh` against the v1.4.1 schema.
- `manifest-validates-with-pre-1.4.1-versions`: pre-v1.4.1
  fixture manifests stamping `"1.0.0"` through `"1.4.0"` continue
  to validate against the v1.4.1 schema (regression coverage for
  additive enum widening — no existing entry reordered or
  removed).

### Integration tests

- `bash scripts/verify-all.sh` from a clean worktree → exit 0;
  the lifecycle-claim regression block (ten fixtures) reports
  each fixture's expected exit code matched. The verifier itself
  is NOT in the generic `checks=( ... )` array (see §4.11
  step 1, DB-1 closure); the regression block is its sole
  invocation surface.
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
- A third negative self-test: tmp-edit the amendment's own retro
  to set `author_family` to one of the families already listed in
  `phase_b_family_verdicts` (e.g., the family of the actual peer
  reviewer); run the verifier, expect exit 1 with
  `author-family-in-review` diagnostic. Added in A-r4 to close
  B.3 SPEC-4.
- A fourth negative self-test: tmp-edit the amendment's own
  retro to substitute the adversarial verdict entry with a
  duplicate of the peer entry (or remove it entirely), yielding
  `{peer, peer, alignment}` or `{peer, alignment}` cited
  verdicts; run the verifier, expect exit 1 with `missing-role`
  diagnostic. Added in A-r6 to close B.3 r5 SPEC-6.
- A fifth negative self-test: tmp-edit the amendment's own
  retro to add a fourth verdict entry duplicating the peer
  family/role (yielding `{peer, peer, alignment, adversarial}`
  with all required roles present); run the verifier, expect
  exit 1 with `duplicate-role` diagnostic. Added in A-r6 to
  close B.3 r5 SPEC-6.
- A sixth negative self-test: tmp-edit the amendment's own
  retro to substitute the adversarial verdict's `family:`
  frontmatter with a value sharing provider segment with
  `author_family` (e.g., if author = `claude-opus`, set
  adversarial = `claude-sonnet`; both share provider `claude`);
  run the verifier, expect exit 1 with
  `same-provider-adversarial` diagnostic. Added in A-r6 to
  close B.3 r5 SPEC-6.
- A seventh negative self-test: tmp-edit the amendment's own
  retro to set `user_facing: true` AND inject a Product verdict
  whose `family:` frontmatter equals `author_family` (cited in
  either `phase_b_product_verdict_paths` or
  `phase_d2_product_verdict_path`); run the verifier, expect
  exit 1 with `author-family-in-product-review` diagnostic.
  Added in A-r8 to close B.3 r7 SPEC-8.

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
6. **Author-family bypass.** Author a retro whose `author_family`
   equals one of the three families in `phase_b_family_verdicts`
   (e.g., `author_family: gemini` plus a `gemini`-authored peer
   verdict). The verifier must FAIL with `author-family-in-review`.
   Or: omit `author_family` entirely on an FL retro; verifier
   must FAIL with `author-family-unattested`. Or: declare
   `author_family` that disagrees with the cited Phase A spec
   frontmatter `family:`; verifier must FAIL with
   `author-family-disagreement`. Closes the SPEC-4 P3 bypass
   shape preserved at B.3 (added in A-r4).
7. **Engineering role-set bypass.** Author a retro whose
   `phase_b_family_verdicts` cites three distinct non-author
   families that pass the cardinality + author-exclusion checks
   but whose role frontmatter is `{peer, peer, alignment}` (no
   adversarial), `{peer, alignment, alignment}` (no adversarial,
   duplicate alignment), or any other role-set missing one of
   {peer, alignment, adversarial}. The verifier must FAIL with
   `missing-role`. Or: cite four entries `{peer, peer, alignment,
   adversarial}` (all required roles present, peer doubled);
   verifier must FAIL with `duplicate-role`. Closes the SPEC-6
   P3/P4 engineering role-set bypass shape preserved at B.3 r5
   (added in A-r6).
8. **Same-provider adversarial.** Author a retro with
   `author_family: claude-opus` and adversarial verdict from
   `claude-sonnet` (different family, same provider `claude`).
   The set passes the prior weak "at least one provider-distinct
   family" check (via the peer/alignment reviewers from other
   providers) but violates the strict P3 v1.2+ adversarial-
   family invariant. Verifier must FAIL with
   `same-provider-adversarial`. Closes the SPEC-6 P3 v1.2+
   adversarial-family invariant bypass shape preserved at B.3
   r5 (added in A-r6).
9. **Product author-family bypass.** Author a `user_facing:
   true` retro whose `author_family` equals the family of a
   cited Product verdict (Phase B or D.2). The set passes the
   engineering board's P3 author-family exclusion (no
   engineering verdict carries the author family) AND the
   Template-19 frontmatter check (Product verdict shape is
   correct: `role: product`, `status: completed`). Template 19
   permits Product overlap with one of the three engineering
   reviewer families, but P3 still excludes the author family
   from reviewing its own artifact in any lens. Verifier must
   FAIL with `author-family-in-product-review`. Closes the
   SPEC-8 P3 author-family-exclusion bypass shape preserved at
   B.3 r7 (added in A-r8).

## 7. Migration / Compatibility

### Breaking changes

- None at the schema level: the `manifest_version` enum is
  widened additively (`"1.4.1"` appended; the six existing
  `"1.0.0"`–`"1.4.0"` entries unchanged) and the optional
  top-level `lifecycle_mode:` field carries no required-fields
  impact. Pre-v1.4.1 manifests continue to validate; v1.4.1+
  adopters MAY stamp `manifest_version: "1.4.1"` to opt into
  the new `verify-lifecycle-claim.sh` (P18) enforcement.
  (Updated in A-r4 to close B.3 SPEC-1.)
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
  - ten new files under `examples/lifecycle-claim-*.md` plus
    the `examples/d6-gate-fixture-failed.md` helper fixture
  - the `verify-all.sh` fixture-regression block (the generic
    `checks=( ... )` array is unchanged in this deliverable
    per §4.11 step 1, so no array-entry revert is needed)
  - prose additions to `framework.md`, `playbook.md`,
    `README.md`, and templates 00 / 02 / 08 / 09 / 13
  - the optional `lifecycle_mode` field added to
    `manifest/deliverable-manifest.schema.yaml` AND the
    `"1.4.1"` entry appended to the `manifest_version` enum
    (both v1.4.1 schema additions revert in the same
    `git revert`). The demonstrating line in
    `manifest/example-user-facing-manifest.yaml` reverts with
    them.
- The optional `lifecycle_mode:` schema field can be left in
  place after revert (it has no consumer); or removed in a
  follow-on commit. No adopter manifest depends on the field
  during the pre-`v1.4.1` → `v1.4.1` upgrade window.
- The `"1.4.1"` `manifest_version` enum entry can also be left
  in place after revert without functional impact (no v1.4.1+
  adopter manifest exists yet at revert time); or removed in
  the same revert.

### Compatibility guarantees

- Pre-`v1.4.1` manifests stamping `manifest_version` of `"1.0.0"`
  through `"1.4.0"` continue to validate against the v1.4.1
  schema; the `"1.4.1"` enum addition is additive only (no
  existing entry reordered or removed).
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
   - **Mitigation.** §4.9 §validate-FL-product branch checks:
     (i) `phase_b_product_verdict_paths` is non-empty (`≥1`
     resolvable Phase B Product verdict is the mechanically
     enforced floor regardless of manifest), every cited path
     resolves and matches Template 19 frontmatter shape (`role:
     product`, `status: completed`; no `lens` field — the prior
     spec's `role: review-board-product, lens: product` contract
     was a Template-19 mismatch closed in A-r4 per B.3 SPEC-2);
     (ii) per-executed-board cardinality cross-check fires only
     when `--manifest <path>` is supplied AND the manifest
     declares `review_rounds[]`; without manifest, an
     `info-product-verdict-cardinality-skipped` line is emitted
     (info-only) and the `≥1` floor is the binding gate (DB-2
     scope narrowing); (iii) `phase_d2_product_verdict_path`
     resolves and matches Template 19 frontmatter shape. The
     verifier FAILs with `missing-product-verdict` diagnostic on
     any breach. Both fixtures
     (`lifecycle-claim-user-facing.md`,
     `lifecycle-claim-missing-product-verdict.md`) regress this
     branch on every bundle change.
   - **Residual.** A determined orchestrator could fabricate a
     stub Product-verdict file. Phase D.2's product-lens
     reviewer reading the verdict body remains the qualitative
     gate; the verifier asserts the structural gate. The
     per-executed-board cardinality check requires a manifest
     with `review_rounds[]` declared — without that, the
     verifier accepts the `≥1` floor; per-board enforcement on
     manifest-less retros is deferred to a later patch.

7. **Author-family-in-review bypass.** Orchestrator declares
   `framework lifecycle` and lists three distinct family
   verdicts, one of which is the author family — satisfies the
   prior-spec's "≥3 distinct families" check AND the
   adversarial-family provider-distinct invariant, but violates
   P3 author-family exclusion. Reproduction surfaced at B.3:
   author family `gemini` + reviewer set {`gemini` adversarial,
   `claude-sonnet` peer, `codex` alignment}.
   - **Mitigation.** §4.9 author-family-resolution +
     author-family-exclusion bullets enforce P3 mechanically.
     `author_family` is sourced from the retro's
     `## Lifecycle backing artifacts` section and cross-checked
     against the manifest (when `--manifest` supplied) and the
     cited Phase A spec frontmatter; any entry in
     `phase_b_family_verdicts` whose `family:` matches
     `author_family` triggers `author-family-in-review` FAIL.
     New fixture `lifecycle-claim-author-family-bypass.md`
     regresses the bypass; optional delegation to
     `verify-p3.sh` when a manifest is supplied. Added in A-r4
     to close B.3 SPEC-4.
   - **Residual.** A retro that declares an `author_family` that
     does not match the cited Phase A spec frontmatter is
     detected by the cross-check
     (`author-family-disagreement` diagnostic); a retro that
     omits both the cited spec and the manifest cannot have its
     `author_family` attested mechanically against an external
     source and downgrades to FAIL with
     `author-family-unattested`. P3 author-family exclusion
     applies to the Product lens as well (mechanized at Risk
     #10 via §4.9 `§validate-FL-product`'s author-family-
     exclusion sub-step); Template 19 permits Product overlap
     with one of the three NON-AUTHOR engineering reviewer
     families, not with the author family. (Risk #7 residual
     wording corrected in A-r8 alongside SPEC-8 closure.)

8. **Engineering role-set bypass.** Orchestrator stamps
   `framework lifecycle` and cites three distinct non-author
   families on `phase_b_family_verdicts` that pass the
   cardinality + author-exclusion checks but whose `role:`
   frontmatter set is `{peer, peer, alignment}` (no adversarial),
   `{peer, alignment, alignment}` (no adversarial, duplicate
   alignment), or any other set missing one of the engineering
   roles {peer, alignment, adversarial}. The prior-spec's
   "≥3 distinct non-author families" check accepts this shape
   even though P3/P4 require all three roles. Reproduction
   shape preserved at B.3 r5: cite `{peer, peer, alignment}`
   from distinct non-author families and skip the adversarial
   reviewer entirely.
   - **Mitigation.** §4.9 role-set validation walks each cited
     verdict's `role:` frontmatter and asserts the engineering
     role-set {peer, alignment, adversarial} is present at
     least once with each role from a distinct non-author
     family. Missing required role → `missing-role`; duplicate
     role with all required roles already present → 
     `duplicate-role`. New fixture
     `lifecycle-claim-missing-role.md` regresses the bypass on
     every bundle change; the `duplicate-role` shape is also
     covered by a §6 negative self-test. Added in A-r6 to
     close B.3 r5 SPEC-6.
   - **Residual.** A fabricated verdict file whose frontmatter
     `role:` is mislabeled (e.g., a peer-shaped review whose
     frontmatter is hand-edited to declare `role: adversarial`)
     passes the structural role-set check but is detected only
     by the qualitative Phase B reviewer reading the verdict
     body. The verifier asserts the structural gate — body
     fidelity remains the qualitative reviewer's responsibility.

9. **Same-provider adversarial relative to author.**
   Orchestrator stamps `framework lifecycle` with
   `author_family: claude-opus` and cites an adversarial
   verdict whose family is `claude-sonnet` (different family,
   same provider `claude`). The set passes the prior-spec's
   weak "at least one provider-distinct family" check via the
   peer/alignment reviewers from other providers, but the
   adversarial reviewer is provider-collapsed with the author —
   directly violating P3 v1.2+ ("the family assigned
   adversarial at B.1, B.2, or D.2 MUST NOT share a provider
   with the author family").
   - **Mitigation.** §4.9 adversarial-provider distinctness
     bullet locates the adversarial-role-bearing family via
     the role-set walk and asserts its provider segment (first
     hyphen-delimited segment of family name) differs from
     `author_family`'s provider segment. Same-provider →
     `same-provider-adversarial` FAIL. New fixture
     `lifecycle-claim-same-provider-adversarial.md` regresses
     the bypass; the §6 sixth negative self-test covers the
     same shape against the amendment's own retro. Added in
     A-r6 to close B.3 r5 SPEC-6.
   - **Residual.** Provider parsing assumes hyphen-delimited
     family names; future provider naming conventions (e.g.,
     dot-separated or unconventional vendor variants) would
     need a verifier patch. Tracked as a v1.4.x candidate if
     and when a new provider-naming pattern surfaces.

10. **Product author-family bypass.** Orchestrator stamps a
    user-facing deliverable's retro as `framework lifecycle`
    with `author_family: <X>` and cites a Product verdict
    (Phase B or D.2) whose `family:` matches `<X>`. The
    engineering board's P3 author-family exclusion does not
    catch this (Product verdicts are tracked separately in
    `phase_b_product_verdict_paths` and
    `phase_d2_product_verdict_path`, not
    `phase_b_family_verdicts`); Template 19 permits Product
    overlap with one of the three engineering reviewer
    families but P3 still excludes the author family from
    reviewing its own artifact in any lens (`framework.md`
    P3 universal author-family exclusion + P3 user-facing
    extension). Reproduction shape preserved at B.3 r7:
    `author_family: <X>` plus a `phase_d2_product_verdict_path`
    pointing to a Product verdict whose `family: <X>`
    frontmatter matches.
   - **Mitigation.** §4.9 `§validate-FL-product`'s new
     author-family-exclusion sub-step parses each Product
     verdict's `family:` frontmatter (every entry of
     `phase_b_product_verdict_paths` plus
     `phase_d2_product_verdict_path`) and FAILs with
     `author-family-in-product-review` if any equals
     `author_family`. The check fires unconditionally on
     user-facing FL retros — no `--manifest` required.
     Provider-distinctness remains OFF for Product (the
     v1.2+ adversarial invariant is specific to the
     adversarial role). Regression coverage is the §6
     seventh negative self-test (no new fixture; fixture
     count unchanged at ten). Added in A-r8 to close B.3
     r7 SPEC-8.
   - **Residual.** Same body-fidelity gap as the
     engineering role-set check (Risk #8 residual): a
     fabricated Product verdict whose `family:` frontmatter
     is hand-edited away from the actual reviewing family
     passes the structural check. The Phase D.2 product-lens
     qualitative reviewer remains the body-fidelity gate.
     The verifier asserts the structural gate.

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
- `scripts/verify-all.sh` — MODIFY (§4.11; add the ten-fixture
  regression block ONLY — do NOT insert `verify-lifecycle-claim.sh`
  into the generic `checks=( ... )` array, per §4.11 step 1
  (DB-1 closure)).
- `examples/lifecycle-claim-happy-path.md` — CREATE (§4.10).
- `examples/lifecycle-claim-hollow-artifact.md` — CREATE (§4.10).
- `examples/lifecycle-claim-missing-artifact.md` — CREATE (§4.10).
- `examples/lifecycle-claim-label-bypass.md` — CREATE (§4.10).
- `examples/lifecycle-claim-outside-framework.md` — CREATE (§4.10).
- `examples/lifecycle-claim-user-facing.md` — CREATE (§4.10;
  added by Issue 3).
- `examples/lifecycle-claim-missing-product-verdict.md` — CREATE
  (§4.10; added by Issue 3).
- `examples/lifecycle-claim-author-family-bypass.md` — CREATE
  (§4.10; added in A-r4 to close B.3 SPEC-4 — regresses P3
  author-family exclusion).
- `examples/lifecycle-claim-missing-role.md` — CREATE (§4.10;
  added in A-r6 to close B.3 r5 SPEC-6 — regresses P3/P4
  engineering role-set bypass).
- `examples/lifecycle-claim-same-provider-adversarial.md` —
  CREATE (§4.10; added in A-r6 to close B.3 r5 SPEC-6 —
  regresses P3 v1.2+ adversarial-family invariant bypass).
- `examples/d6-gate-fixture-failed.md` — CREATE (§4.10; helper
  used by the hollow-artifact fixture).
- `manifest/deliverable-manifest.schema.yaml` — MODIFY
  (§4.12 + §5.2; two additive edits — (a) append `"1.4.1"` to
  the `manifest_version` enum per release-discipline §1 (added
  in A-r4 to close B.3 SPEC-1) and (b) add the single optional
  top-level `lifecycle_mode` enum property; pre-`v1.4.1`
  manifests continue to validate).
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
- **Do not edit any `manifest_version` enum entry** other than
  appending `"1.4.1"`. The six existing entries (`"1.0.0"`
  through `"1.4.0"`) are load-bearing for adopters and MUST NOT
  be reordered or removed in this patch
  (release-discipline §1 invariant; added in A-r4 alongside the
  SPEC-1 enum-widening fix).
- **Do not insert `verify-lifecycle-claim.sh` into the generic
  `checks=( ... )` array** in `verify-all.sh`. The verifier
  requires an explicit input flag and would surface a spurious
  usage-error under the no-argument bundle conformance call
  (DB-1 closure; see §4.11 step 1).
- **Do not amend `templates/19-review-board-product.md`.** SPEC-2
  was closed in A-r4 by aligning the spec's verifier contract to
  Template 19's actual `role: product` shape (no `lens` field);
  the template itself is not edited. Amending Template 19 to add
  the prior spec's invented `lens: product` field would exceed
  patch class and break adopter Product-verdict shapes already
  in flight.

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
|  |  wiring)     |           | (10 fixtures)   |                 |
|  +--------------+           +-----------------+                 |
|                                                                 |
|   *** Modified documentation + manifest surfaces ***            |
|                                                                 |
|   +-----------------------------------------------------------+ |
|   |  README.md (verification-table row + v1.4.1 status note;  | |
|   |   verification table cites verify-lifecycle-claim.sh)     | |
|   +-----------------------------------------------------------+ |
|                                                                 |
|   +-----------------------------------------------------------+ |
|   |  manifest/deliverable-manifest.schema.yaml                | |
|   |  (additive: append "1.4.1" to manifest_version enum +     | |
|   |   add lifecycle_mode optional top-level field; consumed   | |
|   |   by verifier when --manifest <path> supplied)            | |
|   +-----------------------------------------------------------+ |
|                                  |                              |
|                                  | demonstrates                 |
|                                  v                              |
|   +-----------------------------------------------------------+ |
|   |  manifest/example-user-facing-manifest.yaml               | |
|   |  (lifecycle_mode demo line)                               | |
|   +-----------------------------------------------------------+ |
|                                                                 |
+--------|----------------------------------------------------+---+
         |  subprocess call to verify-d6-gate.sh
         |    (existing helper, no signature change)
         |  read-only frontmatter validation against
         |    templates/19-review-board-product.md
         |    (T19 shape consumed; no edit)
         v
   *** External dependencies (different border) ***
+:::::::::::::::::::::::::::::::::::::::::::::::::::::::::::+
:                                                           :
:   scripts/verify-d6-gate.sh    python3 + pyyaml runtime   :
:   (subprocess consumed;        (already required by       :
:    v1.2+ stable signature;     verify-family-dispatch     :
:    one positional path arg)    and check-handoff)         :
:                                                           :
:   templates/19-review-board-product.md                    :
:   (read-only consumed reference; documented frontmatter   :
:    shape `role: product`, `status: completed | halted`;   :
:    no `lens` field — verifier validates Product verdicts  :
:    cited as FL backing without modifying Template 19)     :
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
- `README.md` — §4.3 (modified peripheral documentation surface;
  internal box in the §10.1 sub-cluster `*** Modified documentation +
  manifest surfaces ***`; no edit to the runtime enforcement path).
- `manifest/deliverable-manifest.schema.yaml` — §4.12 (modified
  peripheral manifest surface; internal box in the §10.1 sub-cluster;
  consumed by the verifier when the optional `--manifest <path>` flag
  is supplied for the per-executed-board user-facing Product-verdict
  cardinality cross-check).
- `manifest/example-user-facing-manifest.yaml` — §4.12 (modified
  peripheral manifest surface; internal box in the §10.1 sub-cluster;
  documentation companion that demonstrates the additive
  `lifecycle_mode` field declared in the schema above).
- External: `scripts/verify-d6-gate.sh` — §3 + §12 helper
  disclosure.
- External: `python3 + pyyaml` runtime — §3.
- External (read-only consumed reference):
  `templates/19-review-board-product.md` — present as a third
  external box in the architecture diagram above with the same
  `+:::...:::+` distinct-border style as the other external
  dependencies; the verifier reads Template 19's documented
  frontmatter shape (`role: product`, `status` enum:
  `completed | halted`; no `lens` field — Template 19 does not
  declare one, contrary to the prior spec's incorrect contract)
  when validating Product verdicts on user-facing FL retros
  (§4.9 §validate-FL-product); for FL backing, `status` is
  narrowed to `completed`. No edit to Template 19 in this
  deliverable; see §12 helper-divergence row. (Updated in A-r4
  to close B.3 SPEC-2; promoted from prose-only annotation to
  first-class diagram component in A-r6 to close B.3 r5 SPEC-5.)
- (A-r7 closure note: the three internal modified peripheral surfaces
  above — `README.md`, `manifest/deliverable-manifest.schema.yaml`, and
  `manifest/example-user-facing-manifest.yaml` — were promoted from
  prose-only mention to first-class internal diagram components in
  A-r7 to close B.3 r6 SPEC-7. They sit in the
  `*** Modified documentation + manifest surfaces ***` sub-cluster
  below the regression-wiring row of §10.1's architecture diagram and
  use the existing internal `+--- ---+` border style.)

**Data-flow direction.** Doctrine (`framework.md`) flows down to
operator guide (`playbook.md`) and into templates; templates carry
the mode label into worker dispatches; workers produce retros and
postmortems whose backing-artifact sections feed
`verify-lifecycle-claim.sh`; the verifier consumes
`verify-d6-gate.sh` as a subprocess AND reads
`templates/19-review-board-product.md`'s documented frontmatter
shape as a read-only consumed reference when validating Product
verdicts cited as FL backing on user-facing retros (no edit to
Template 19 — read-only consumption); `verify-all.sh` runs the
verifier on every bundle change with the ten fixtures as
regression coverage. The three modified documentation + manifest
surfaces sit alongside the regression-wiring row in their own
sub-cluster: `README.md` documents the verifier (its
verification-table row cites `scripts/verify-lifecycle-claim.sh`);
`manifest/deliverable-manifest.schema.yaml` defines the manifest
format the verifier consumes via the optional `--manifest <path>`
flag for the per-executed-board user-facing Product-verdict
cardinality cross-check (absence of `--manifest` falls back to the
unconditional `≥1` floor in `--validate-FL-product`); and
`manifest/example-user-facing-manifest.yaml` is a documentation
companion demonstrating the additive `lifecycle_mode` field. None
of the three is in the runtime enforcement path — they are
documentation + data-format surfaces that the verifier reads,
never writes.

**External-vs-internal distinction.** External components use a
double-colon border (`+::: :::+`); internal components use the
single-bar border (`+--- ---+`). Three external boxes:
`scripts/verify-d6-gate.sh` (subprocess consumed; v1.2+ stable
signature), the `python3 + pyyaml` runtime (already required by
sibling verifiers), and `templates/19-review-board-product.md`
(read-only consumed reference for Product-verdict frontmatter
validation; no edit to Template 19 in this deliverable). Internal
boxes total **thirteen**: the ten primary doctrine + template +
verifier + regression boxes (unchanged from A-r6) plus three
modified peripheral documentation + manifest surfaces (`README.md`,
`manifest/deliverable-manifest.schema.yaml`,
`manifest/example-user-facing-manifest.yaml`) added to the §10.1
diagram in A-r7 to close B.3 r6 SPEC-7; the three peripheral
surfaces use the same internal `+--- ---+` border style as the ten
primary boxes (no new border style introduced).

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
| resolve author-    |---fail--> emit `author-family-disagreement`
| family + cross-    |             OR `author-family-unattested`
| check vs manifest  |             diagnostic ---> exit 1
| + cited Phase A    |
| spec frontmatter   |
+--------------------+
        |
        v
+--------------------+
| author-family      |---fail--> emit `author-family-in-review`
| exclusion (P3):    |             diagnostic ---> exit 1
| reject any verdict |
| with family ==     |
| author_family      |
+--------------------+
        |
        v
+--------------------+
| role-set valid-    |---fail--> emit `missing-role` OR
| ation (P3/P4):     |             `duplicate-role` diagnostic
| parse each verdict |             ---> exit 1
| `role:` frontmatter|
| MUST contain peer +|
| alignment +        |
| adversarial from   |
| distinct non-author|
| families           |
+--------------------+
        |
        v
+--------------------+
| adversarial-       |---fail--> emit
| provider distinct  |             `same-provider-adversarial`
| (P3 v1.2+):        |             diagnostic ---> exit 1
| family carrying    |
| role: adversarial  |
| MUST have provider |
| (1st hyphen segment|
| of family name) != |
| author_family      |
| provider           |
+--------------------+
        |
        v
+--------------------+
| validate ≥3        |
| distinct NON-      |
| author family      |
| verdicts (cardin-  |
| ality belt-and-    |
| suspenders; the    |
| strict provider-   |
| distinctness rule  |
| is now the box     |
| above)             |
+--------------------+
        |
        v
+--------------------+
| validate user-     |---fail--> emit `missing-product-verdict`
| facing Product     |             diagnostic ---> exit 1
| verdicts (≥1 floor;|
| per-board cardin-  |
| ality cross-check  |
| only when --mani-  |
| fest given; T19    |
| shape role:product,|
| status: completed) |
+--------------------+
        |
        v (clean, or skipped when user_facing: false)
+--------------------+
| Product author-    |---fail--> emit
| family exclusion   |             `author-family-in-product-review`
| (P3): parse each   |             diagnostic ---> exit 1
| Product verdict    |
| (Phase B + D.2)    |
| `family:` frontmat-|
| ter; FAIL if any   |
| equals author_     |
| family. Fires un-  |
| conditionally on   |
| user-facing FL     |
| retros (no manifest|
| required).         |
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
Anchors use only the Template 12 approved set: `function`,
`class`, `method`, `cli-flag`, `exception`, `schema-field`,
`test`, `deferred`. Anchors marked `(deferred)` link to §9
Exclusion List per Template 12 §11 rules. Rewritten in A-r4 to
close B.3 SPEC-3 (the prior table contained `doc-section`,
`doc-list-item`, `doc-field`, `doc-table-row`, `fixture`,
`script-line`, `script-const`, `exit-code`, `diagnostic`,
`function + fixture`, and `script + fixture + script-line`
anchors — none of which are in Template 12's allowlist).

| Enum table (§ref) | Enum value | Implementation anchor | Anchor type |
|-------------------|-----------|-----------------------|-------------|
| §1 risk level | `high` | spec frontmatter `risk_level: high` | schema-field |
| §1 release | `v1.4.1` | spec frontmatter `target_release: v1.4.1` | schema-field |
| §1 release discipline | `manifest_version "1.4.1" entry` | `manifest/deliverable-manifest.schema.yaml` `manifest_version` enum (§4.12; added in A-r4 to close B.3 SPEC-1) | schema-field |
| §2 cluster | `Cluster A` | (deferred) — Cluster names are §9 organizational labels (each Cluster A doctrine/template file is individually anchored in subsequent rows) | deferred |
| §2 cluster | `Cluster B` | (deferred) — see §9 (each Cluster B file individually anchored below) | deferred |
| §2 cluster | `Cluster C` | (deferred) — see §9 (each Cluster C file individually anchored below) | deferred |
| §2 cluster | `Cluster D` | (deferred) — see §9 (each Cluster D file individually anchored below — verifier function rows, fixture test rows, schema-field rows) | deferred |
| §4.1 mode label | `framework lifecycle` | `verify-lifecycle-claim.sh` mode-router function (literal-string branch) | function |
| §4.1 mode label | `outside-framework direct implementation` | `verify-lifecycle-claim.sh` mode-router function (literal-string branch) | function |
| §4.1 mode label | `product-recovery review` | `verify-lifecycle-claim.sh` mode-router function (literal-string branch) | function |
| §4.1 doctrine | `P18 — Lifecycle-backing integrity` | (deferred) — `framework.md` P18 prose; mechanical enforcement is the verifier function rows below | deferred |
| §4.1 doctrine | `P18 user-facing extension` | (deferred) — `framework.md` P18 user-facing paragraph; mechanical enforcement is the `validate-FL-product` function row | deferred |
| §4.2 forbidden phrase | `framework discipline` | `verify-lifecycle-claim.sh` `phrase-scan` function (consumes `FORBIDDEN_PHRASES` constant) | function |
| §4.2 forbidden phrase | `lightweight framework` | `verify-lifecycle-claim.sh` `phrase-scan` function | function |
| §4.2 forbidden phrase | `shortcut mode` | `verify-lifecycle-claim.sh` `phrase-scan` function | function |
| §4.2 forbidden phrase | `framework-aware build` | `verify-lifecycle-claim.sh` `phrase-scan` function | function |
| §4.2 forbidden phrase | `framework-guided implementation` | `verify-lifecycle-claim.sh` `phrase-scan` function | function |
| §4.2 forbidden phrase | `framework execution discipline` | `verify-lifecycle-claim.sh` `phrase-scan` function | function |
| §4.2 failure-mode | `Process substitution` | (deferred) — `playbook.md` Failure-mode catalog row (template-prose; mechanical enforcement is the `phrase-scan` and `mode-router` function rows above) | deferred |
| §4.4 halt class | `process-substitution` | (deferred) — `templates/00-orchestrator-runbook.md` halt-classification list (template-prose; orchestrator-side halt class) | deferred |
| §4.5 preamble field | `**Mode:** <MODE_LABEL>` | (deferred) — `templates/02-phase-dispatch-handoff.md` BEGIN DISPATCH PREAMBLE block (template-prose) | deferred |
| §4.5 transition rule | `framework lifecycle ↔ outside-framework` | (deferred) — `templates/02-phase-dispatch-handoff.md` Allowed mode transitions § (template-prose) | deferred |
| §4.5 token | `MODE_LABEL` | `templates/02-phase-dispatch-handoff.md` `optional_tokens` frontmatter | schema-field |
| §4.6 retro section | `## Lifecycle backing artifacts` | `verify-lifecycle-claim.sh` parser function (locates and parses this section header from retros) | function |
| §4.6 schema field | `mode_label` | retro body schema YAML key | schema-field |
| §4.6 schema field | `user_facing` | retro body schema YAML key | schema-field |
| §4.6 schema field | `author_family` | retro body schema YAML key (added in A-r4 for SPEC-4 author-family-exclusion source-of-truth) | schema-field |
| §4.6 schema field | `phase_a_spec_path` | retro body schema YAML key | schema-field |
| §4.6 schema field | `phase_b_canonical_verdict_path` | retro body schema YAML key | schema-field |
| §4.6 schema field | `phase_b_family_verdicts` | retro body schema YAML key | schema-field |
| §4.6 schema field | `phase_b_product_verdict_paths` | retro body schema YAML key (≥1 floor when `user_facing: true`; per-board cardinality cross-check requires `--manifest`) | schema-field |
| §4.6 schema field | `phase_d2_product_verdict_path` | retro body schema YAML key (required when `user_facing: true`) | schema-field |
| §4.6 schema field | `phase_d3_canonical_verdict_path` | retro body schema YAML key | schema-field |
| §4.6 schema field | `phase_d5_verifier_output_path` | retro body schema YAML key | schema-field |
| §4.6 schema field | `phase_d6_final_approval_path` | retro body schema YAML key | schema-field |
| §4.6 retro halt | `missing or hollow lifecycle backing fields` | `lifecycle-claim-missing-artifact.md` + `lifecycle-claim-label-bypass.md` fixture-regression tests | test |
| §4.6 retro halt | `user-facing FL claim missing Product verdict` | `lifecycle-claim-missing-product-verdict.md` fixture-regression test | test |
| §4.6 retro halt | `author-family declared in review board` | `lifecycle-claim-author-family-bypass.md` fixture-regression test (added in A-r4 for SPEC-4) | test |
| §4.7 postmortem section | `## Tier B transcript-evidence durability` | (deferred) — `templates/09-incident-postmortem.md` mandatory section (template-prose; Tier B durability is not enforced by a Phase C function in this deliverable; promotion-gate verifier deferred per §5.5) | deferred |
| §4.7 postmortem section | `## Self-attestation status` | `verify-lifecycle-claim.sh` `--postmortem` parser function (locates and parses this section header) | function |
| §4.7 schema field | `authoring_family` | postmortem body schema YAML key | schema-field |
| §4.7 schema field | `non_author_attestations` | postmortem body schema YAML key | schema-field |
| §4.7 schema field | `transcript_snapshot_path` | postmortem frontmatter optional key | schema-field |
| §4.7 schema field | `governing_input` | postmortem frontmatter optional key | schema-field |
| §4.7 postmortem halt | `Tier B claims rely on un-preserved transcripts` | (deferred) — `templates/09-incident-postmortem.md` halt-condition prose (no Phase C function in this deliverable; deferred per §5.5) | deferred |
| §4.7 postmortem halt | `self-authored without provider-distinct attestation` | `verify-lifecycle-claim.sh` `--postmortem` provider-distinct attestation function | function |
| §4.8 halt class | `mode-substitution` | (deferred) — `templates/13-implementation-author.md` halt-conditions list (template-prose; worker-side halt class) | deferred |
| §4.9 verifier flag | `--retro <path>` | `scripts/verify-lifecycle-claim.sh` arg parser | cli-flag |
| §4.9 verifier flag | `--archive-log <path>` | `scripts/verify-lifecycle-claim.sh` arg parser | cli-flag |
| §4.9 verifier flag | `--postmortem <path>` | `scripts/verify-lifecycle-claim.sh` arg parser | cli-flag |
| §4.9 verifier flag | `--manifest <path>` | `scripts/verify-lifecycle-claim.sh` arg parser | cli-flag |
| §4.9 verifier flag | `--allow-warn` | `scripts/verify-lifecycle-claim.sh` arg parser | cli-flag |
| §4.9 exit code | `0 (PASS)` | `lifecycle-claim-happy-path-passes` + `-outside-framework-passes` + `-user-facing-passes` regression tests | test |
| §4.9 exit code | `1 (FAIL)` | `lifecycle-claim-hollow-fails` + `-missing-fails` + `-label-bypass-fails` + `-missing-product-verdict-fails` + `-author-family-bypass-fails` + `-missing-role-fails` + `-same-provider-adversarial-fails` regression tests (the last two added in A-r6 for B.3 r5 SPEC-6) | test |
| §4.9 exit code | `2 (SKIP)` | `verifier-skip-on-missing-pyyaml` environment-fixture test (§6) | test |
| §4.9 exit code | `64 (usage error)` | dedicated regression assertion in `verify-all.sh` (no-flag invocation expected to exit 64; consistent with DB-1 closure that keeps the verifier out of the generic `checks=( ... )` array) | test |
| §4.9 verifier rule | `≥3 distinct non-author family verdicts` | `verify-lifecycle-claim.sh` cardinality check function (post-author-family-exclusion + role-set validation; belt-and-suspenders coverage; the prior "at least one provider-distinct family" weak rule is superseded by the adversarial-provider-distinctness function row below; refactored in A-r6 for B.3 r5 SPEC-6) | function |
| §4.9 verifier rule | `author-family resolution + cross-check` | `verify-lifecycle-claim.sh` author-family-resolution function (added in A-r4 for SPEC-4; cross-checks retro vs manifest vs cited Phase A spec frontmatter) | function |
| §4.9 verifier rule | `author-family-in-review rejection (P3)` | `verify-lifecycle-claim.sh` author-family-exclusion function (added in A-r4 for SPEC-4) | function |
| §4.9 verifier rule | `engineering role-set validation (peer + alignment + adversarial)` | `verify-lifecycle-claim.sh` role-set-validation function (added in A-r6 for B.3 r5 SPEC-6) | function |
| §4.9 verifier rule | `adversarial-provider distinctness (P3 v1.2+)` | `verify-lifecycle-claim.sh` adversarial-provider-distinctness function (added in A-r6 for B.3 r5 SPEC-6) | function |
| §4.9 verifier rule | `provider-distinct attestation` | `verify-lifecycle-claim.sh` provider parser function (post-A-r6: the postmortem `--postmortem` provider parser; the engineering Phase B adversarial-provider check has its own dedicated function above) | function |
| §4.9 verifier rule | `hollow-value rejection` | `verify-lifecycle-claim.sh` value-validator function | function |
| §4.9 verifier rule | `forbidden-phrase NFKC scan` | `verify-lifecycle-claim.sh` phrase-scan function | function |
| §4.9 verifier rule | `verify-d6-gate.sh subprocess` | `verify-lifecycle-claim.sh` D.6 delegation block (function) | function |
| §4.9 verifier rule | `user-facing Product-verdict presence` | `verify-lifecycle-claim.sh` `validate-FL-product` function | function |
| §4.9 verifier rule | `Template 19 frontmatter check (role: product, status: completed)` | `verify-lifecycle-claim.sh` `validate-FL-product` function (Template 19 alignment; added in A-r4 for SPEC-2) | function |
| §4.9 verifier rule | `Product author-family exclusion (P3)` | `verify-lifecycle-claim.sh` `validate-FL-product` author-family-exclusion sub-function (parses each Product verdict's `family:` frontmatter and rejects `family == author_family`; fires unconditionally on user-facing FL retros; added in A-r8 to close B.3 r7 SPEC-8) | function |
| §4.9 verifier diagnostic | `missing-product-verdict` | `verify-lifecycle-claim.sh` `validate-FL-product` emitter | function |
| §4.9 verifier diagnostic | `author-family-in-product-review` | `verify-lifecycle-claim.sh` `validate-FL-product` author-family-exclusion emitter (added in A-r8 to close B.3 r7 SPEC-8) | function |
| §4.9 verifier diagnostic | `author-family-in-review` | `verify-lifecycle-claim.sh` author-family-exclusion emitter (added in A-r4 for SPEC-4) | function |
| §4.9 verifier diagnostic | `author-family-disagreement` | `verify-lifecycle-claim.sh` author-family-resolution emitter (added in A-r4 for SPEC-4) | function |
| §4.9 verifier diagnostic | `author-family-unattested` | `verify-lifecycle-claim.sh` author-family-resolution emitter (added in A-r4 for SPEC-4) | function |
| §4.9 verifier diagnostic | `missing-role` | `verify-lifecycle-claim.sh` role-set-validation emitter (added in A-r6 for B.3 r5 SPEC-6) | function |
| §4.9 verifier diagnostic | `duplicate-role` | `verify-lifecycle-claim.sh` role-set-validation emitter (added in A-r6 for B.3 r5 SPEC-6) | function |
| §4.9 verifier diagnostic | `same-provider-adversarial` | `verify-lifecycle-claim.sh` adversarial-provider-distinctness emitter (added in A-r6 for B.3 r5 SPEC-6) | function |
| §4.9 verifier diagnostic | `info-product-verdict-cardinality-skipped` | `verify-lifecycle-claim.sh` `validate-FL-product` info emitter (added in A-r4 for DB-2 narrowing) | function |
| §4.10 fixture | `lifecycle-claim-happy-path.md` | `lifecycle-claim-happy-path-passes` regression test | test |
| §4.10 fixture | `lifecycle-claim-hollow-artifact.md` | `lifecycle-claim-hollow-fails` regression test | test |
| §4.10 fixture | `lifecycle-claim-missing-artifact.md` | `lifecycle-claim-missing-fails` regression test | test |
| §4.10 fixture | `lifecycle-claim-label-bypass.md` | `lifecycle-claim-label-bypass-fails` regression test | test |
| §4.10 fixture | `lifecycle-claim-outside-framework.md` | `lifecycle-claim-outside-framework-passes` regression test | test |
| §4.10 fixture | `lifecycle-claim-user-facing.md` | `lifecycle-claim-user-facing-passes` regression test | test |
| §4.10 fixture | `lifecycle-claim-missing-product-verdict.md` | `lifecycle-claim-missing-product-verdict-fails` regression test | test |
| §4.10 fixture | `lifecycle-claim-author-family-bypass.md` | `lifecycle-claim-author-family-bypass-fails` regression test (added in A-r4 for SPEC-4) | test |
| §4.10 fixture | `lifecycle-claim-missing-role.md` | `lifecycle-claim-missing-role-fails` regression test (added in A-r6 for B.3 r5 SPEC-6) | test |
| §4.10 fixture | `lifecycle-claim-same-provider-adversarial.md` | `lifecycle-claim-same-provider-adversarial-fails` regression test (added in A-r6 for B.3 r5 SPEC-6) | test |
| §4.10 helper fixture | `d6-gate-fixture-failed.md` | consumed by `lifecycle-claim-hollow-fails` regression test | test |
| §4.11 wiring | `verify-lifecycle-claim.sh` fixture-regression block | `bash scripts/verify-all.sh` integration test (§6); the verifier is NOT in the generic `checks=( ... )` array per §4.11 step 1 (DB-1 closure) | test |
| §4.12 schema field | `lifecycle_mode` | `manifest/deliverable-manifest.schema.yaml` optional top-level property (Phase C addition; ships in A-r4 alongside the SPEC-1 enum widening) | schema-field |
| §5.5 later-patch follow-on | `verify-attestation-promotion.sh` | (deferred) — see §9 Exclusion List | deferred |
| §6 test | `lifecycle-claim-happy-passes` | fixture-regression block in `verify-all.sh` | test |
| §6 test | `lifecycle-claim-hollow-fails` | fixture-regression block in `verify-all.sh` | test |
| §6 test | `lifecycle-claim-missing-fails` | fixture-regression block in `verify-all.sh` | test |
| §6 test | `lifecycle-claim-label-bypass-fails` | fixture-regression block in `verify-all.sh` | test |
| §6 test | `lifecycle-claim-outside-framework-passes` | fixture-regression block in `verify-all.sh` | test |
| §6 test | `lifecycle-claim-user-facing-passes` | fixture-regression block in `verify-all.sh` | test |
| §6 test | `lifecycle-claim-missing-product-verdict-fails` | fixture-regression block in `verify-all.sh` | test |
| §6 test | `lifecycle-claim-author-family-bypass-fails` | fixture-regression block in `verify-all.sh` (added in A-r4 for SPEC-4) | test |
| §6 test | `lifecycle-claim-missing-role-fails` | fixture-regression block in `verify-all.sh` (added in A-r6 for B.3 r5 SPEC-6) | test |
| §6 test | `lifecycle-claim-same-provider-adversarial-fails` | fixture-regression block in `verify-all.sh` (added in A-r6 for B.3 r5 SPEC-6) | test |
| §6 test | `verifier-skip-on-missing-pyyaml` | environment-scrubbed invocation in `verify-all.sh` | test |
| §6 test | `forbidden-phrase-grep-clean` | manual / Phase D adversarial reviewer step | test |
| §6 test | `manifest-validates-with-lifecycle-mode-absent` | `verify-schema.sh` against a pre-`v1.4.1` example manifest | test |
| §6 test | `manifest-validates-with-lifecycle-mode-present` | `verify-schema.sh` against new fixture manifest with field set | test |
| §6 test | `manifest-validates-with-manifest_version-1.4.1` | `verify-schema.sh` against fixture manifest stamping `"1.4.1"` (added in A-r4 for SPEC-1) | test |
| §6 test | `manifest-validates-with-pre-1.4.1-versions` | `verify-schema.sh` against fixture manifests stamping `"1.0.0"` through `"1.4.0"` — additive enum widening regression (added in A-r4 for SPEC-1) | test |
| §6 test | `verify-version-bump-passes-on-v1.4.1` | `bash scripts/verify-version-bump.sh` integration assertion (added in A-r4 for SPEC-1) | test |
| §6 self-test | `amendment-retro-passes-its-own-verifier` | Phase E self-test invocation | test |
| §6 self-test | `amendment-retro-product-author-family-bypass-fails` | §6 seventh negative self-test (tmp-edit the amendment's own retro to inject a Product verdict whose `family:` matches `author_family`; expects exit 1 with `author-family-in-product-review`; added in A-r8 to close B.3 r7 SPEC-8) | test |
| §7 deprecation | `WARN-not-FAIL transitional window` | `verify-lifecycle-claim.sh --allow-warn` flag | cli-flag |
| §8 risk mitigation | `provider-distinct family parser` | `verify-lifecycle-claim.sh` provider parser function | function |
| §8 risk mitigation | `NFKC normalization` | `verify-lifecycle-claim.sh` forbidden-phrase scan function | function |
| §8 risk | `User-facing Product-bypass` | `verify-lifecycle-claim.sh` `validate-FL-product` function | function |
| §8 risk | `Author-family-in-review bypass` | `verify-lifecycle-claim.sh` author-family-exclusion function (added in A-r4 for SPEC-4) | function |
| §8 risk | `Engineering role-set bypass` | `verify-lifecycle-claim.sh` role-set-validation function (added in A-r6 for B.3 r5 SPEC-6) | function |
| §8 risk | `Same-provider adversarial relative to author` | `verify-lifecycle-claim.sh` adversarial-provider-distinctness function (added in A-r6 for B.3 r5 SPEC-6) | function |
| §8 risk | `Product author-family bypass` | `verify-lifecycle-claim.sh` `validate-FL-product` author-family-exclusion sub-function (added in A-r8 to close B.3 r7 SPEC-8) | function |

Every row maps to a Template 12 approved anchor type
(`function`, `class`, `method`, `cli-flag`, `exception`,
`schema-field`, `test`, `deferred`). Doctrine prose enums and
template-prose surfaces (Cluster names, P18 doctrine prose,
template halt classes that are orchestrator-side or worker-side
rather than verifier-enforced, mode-transition prose, and the
Tier B postmortem-durability surface whose mechanical
enforcement is the §5.5-deferred `verify-attestation-promotion.sh`)
are anchored as `(deferred)` per Template 12 §11's
documentation-only allowance — each links back to §9 Exclusion
List, which enumerates the doctrine-bearing files Phase C must
edit. Every other enum value is anchored to a concrete Phase C
function / schema field / CLI flag / regression test. (§11
anchor types rewritten in A-r4 to close B.3 SPEC-3.)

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
| `templates/19-review-board-product.md` (Product-lens meta-prompt; documented frontmatter shape: `role: product`, `status` enum: `completed \| halted`; `id` pattern `<DELIVERABLE_ID>-<PHASE_ID>-<FAMILY>-product`; no `lens` field declared) | meta-prompt for Product reviewers; Template 19's documented scope is `B.1 / B.2 / D.2` boards when `user_facing: true`; consumed verbatim by Product worker dispatches | the verifier reads Template 19's documented frontmatter shape as the authoritative reference for validating Product-verdict files cited by the retro's `phase_b_product_verdict_paths` (one entry per executed user-facing Phase B board/round) and `phase_d2_product_verdict_path` (required) — read-only consumption; no edit. For FL backing, `status` is narrowed to `completed`. | **Extend (no signature change)** | Template 19's actual frontmatter shape (`role: product`, no `lens` field) is stable; the verifier asserts that shape on cited Product verdicts without modifying the template. No parallel reviewer template introduced. The prior spec versions (A-r1..A-r3) incorrectly described Template 19 as emitting `role: review-board-product` and `lens: product` — that contract is the SPEC-2 defect closed in A-r4 by aligning the spec to Template 19's real shape. Should Template 19's frontmatter shape change in a future release, the verifier's Product-verdict frontmatter check is the only adapter point — single-file patch. |

The new file `scripts/verify-lifecycle-claim.sh` is itself NEW —
introduced by this deliverable. There is no existing helper with
the same shape; no parallel-helper risk. The verifier's body uses
the same bash + python3 heredoc style as
`verify-family-dispatch.sh` and `check-handoff.sh` to keep
adopter mental model consistent.

No silent divergence. No `Diverge (own helper)` rows.

## A.5 Self-review summary

Per Template 12 closing block, five self-review attestations
with evidence labels. Revised in A-r3 to reflect the Issue 3
fix-pass (user-facing Product-verdict rule sharpened from a
literal B.1 + B.2 filename assumption to a per-executed-board
rule), revised again in A-r4 to close the four B.3 preserved
blockers (SPEC-1 release-discipline enum widening, SPEC-2
Template 19 frontmatter alignment, SPEC-3 §11 anchor type
rewrites, SPEC-4 P3 author-family exclusion enforcement) plus
the two B.3 downgraded items (DB-1 verify-all integration, DB-2
≥1 Product floor narrowing), revised again in A-r5 as a
prose-consistency cleanup pass closing two A-r4 tails (DB-2
prose drift across P18 user-facing extension / README
verification-table row / A.5 risk bullet, plus fixture-count
drift reconciled to "eight"/"(8 fixtures)"), revised again in
A-r6 to close B.3 r5 SPEC-5 (Template 19 promoted to a
first-class external diagram component) + SPEC-6 (engineering
role-set + adversarial-provider distinctness mechanically
enforced; fixture set grew 8 → 10), revised again in A-r7 to
close B.3 r6 SPEC-7 (three modified peripheral surfaces promoted
from prose-only mention to first-class internal §10.1 diagram
components), revised again in A-r8 to close B.3 r7 SPEC-8 (P3
author-family exclusion restored for Product verdicts; the
prior `§4.9` Constraints exemption "Product family MAY be the
author family" was removed; `§validate-FL-product` now parses
each Product verdict's `family:` frontmatter and FAILs with
`author-family-in-product-review`; provider-distinctness for
Product is unchanged — still OFF; fixture count unchanged at
ten via §6 seventh negative self-test), and revised in A-r9 to
close B.3 r8 SPEC-6 regression by normalizing the engineering
role-set diagnostic contract (§4.9 pseudocode and §4.6 retro
prose + halt condition now consistently emit `missing-role`
for any role-set missing one or more of
{`peer`, `alignment`, `adversarial`} — including the
{peer, peer, alignment}-with-adversarial-absent shape that
§4.10 / §6 / §8 already expected to be `missing-role` — and
reserve `duplicate-role` for role-sets where all three
required roles are already present and one or more roles are
duplicated, e.g. {peer, peer, alignment, adversarial}; the
underlying role-set rule itself is unchanged, only the
diagnostic semantics are normalized; fixture set unchanged at
ten; no new verifier rule, diagnostic, or schema field; no
§10.1 diagram change; no §11 enumeration change). No design
change to prior closures; mechanical-enforcement claims now
match §4.9 / §4.6 / §4.1 across every prose surface, and
fixture counts are internally consistent:

- **No TBD or placeholder content.** *Evidence:* every §1–§12
  section carries concrete prose; all five §5 Open Questions
  (§5.1, §5.2, §5.3, §5.4, §5.5) carry an explicit Status of
  **Closed for this `v1.4.1` spec**, with the only follow-on
  (§5.5 mechanical promotion-gate) deferred to a later patch.
  The §11 enumeration table has zero placeholder rows; A-r4
  rewrote every anchor type to the Template 12 approved set
  (`function`, `class`, `method`, `cli-flag`, `exception`,
  `schema-field`, `test`, `deferred`) — the table now uses
  `(deferred)` for cluster names, P18 doctrine prose, the
  template halt classes that are orchestrator-side or
  worker-side rather than verifier-enforced, mode-transition
  prose, the Tier B postmortem-durability surface, and the
  §5.5 later-patch follow-on, each linking to §9 Exclusion List
  per Template 12 rules. §1, §2, §4.12 (new), §6, §7, §9, §11
  are now internally consistent on `target_release: v1.4.1`
  with the `manifest_version` enum widened additively to
  include `"1.4.1"` (the prior "manifest schema enum
  unaffected" wording was removed in A-r4 to close B.3 SPEC-1).
  A-r6 grew the §4.10 fixture set from 8 → 10 (adding
  `lifecycle-claim-missing-role.md` and
  `lifecycle-claim-same-provider-adversarial.md` to close
  B.3 r5 SPEC-6); every new row is concrete with no TBDs.

- **Implementable from this spec by an unfamiliar developer.**
  *Evidence:* §4.1–§4.12 name CREATE / MODIFY actions per file
  with constraint notes; §9 Exclusion List explicitly enumerates
  every Cluster D file Phase C must edit or create (the A-r2
  fix-pass closed the prior contradiction where doctrine /
  template files were the only allowlisted surface; A-r4 added
  `examples/lifecycle-claim-author-family-bypass.md` and the
  manifest-schema enum-widening edit to that allowlist plus a
  full §4.12 subsection for the schema modify; A-r6 added
  `examples/lifecycle-claim-missing-role.md` and
  `examples/lifecycle-claim-same-provider-adversarial.md` to the
  same allowlist for B.3 r5 SPEC-6 closure; A-r8 added no new
  files — the SPEC-8 closure layers a new author-family-
  exclusion sub-step inside the existing `§validate-FL-product`
  branch and ships regression coverage as a new §6 negative
  self-test, keeping the Cluster D allowlist unchanged from
  A-r6). §10.1 component diagram identifies every component
  plus external dependencies with a distinct border; in A-r6
  `templates/19-review-board-product.md` was promoted from a
  prose-only annotation to a first-class external diagram
  component (B.3 r5 SPEC-5 closure), so the diagram now shows
  three external boxes and an explicit read-only edge from the
  verifier to Template 19; A-r7 promoted three internal
  documentation/manifest peripheral surfaces (B.3 r6 SPEC-7
  closure); A-r8 made no §10.1 change. §10.2 state machine shows
  error / SKIP / PASS / FAIL paths plus the `--postmortem` side
  branch, the `validate-FL-product` branch (≥1 floor; per-board
  cardinality cross-check requires `--manifest`; Template 19
  shape `role: product, status: completed`), the A-r4
  author-family-resolution + author-family-exclusion boxes
  enforcing P3 mechanically, the A-r6 role-set validation
  (peer + alignment + adversarial; emits `missing-role` /
  `duplicate-role`) + adversarial-provider distinctness
  (P3 v1.2+; emits `same-provider-adversarial`) boxes inserted
  between author-family exclusion and the ≥3 cardinality check,
  AND the new A-r8 Product-author-family-exclusion box inserted
  between `validate user-facing Product verdicts` and the
  `verify-d6-gate.sh` subprocess box (emits
  `author-family-in-product-review`). §11 maps every enum to a
  Template 12 approved anchor type (A-r8 added three new rows:
  one verifier-rule function, one diagnostic function, and one
  §6 self-test row); §12 declares the helper-consumer pattern
  explicitly, including the Template 19 row updated in A-r4 to
  reflect the actual frontmatter shape (no §12 change in A-r6,
  A-r7, or A-r8 — Template 19 row remains read-only consumed).
  Phase C author can implement `verify-lifecycle-claim.sh` from
  §4.9's pseudocode + constraints + §10.2 state machine without
  follow-up questions.

- **Both diagrams present and pass quality criteria.** *Evidence:*
  §10.1 architecture/component diagram names every component (13
  internal boxes + 3 external boxes — `scripts/verify-d6-gate.sh`
  consumed as a subprocess, the `python3 + pyyaml` runtime, and
  `templates/19-review-board-product.md` consumed read-only for
  Product-verdict frontmatter validation; the third external box
  was promoted from prose-only annotation in A-r6 to close B.3
  r5 SPEC-5; the three internal modified peripheral surfaces
  `README.md`, `manifest/deliverable-manifest.schema.yaml`, and
  `manifest/example-user-facing-manifest.yaml` were promoted from
  prose-only mention to first-class internal diagram components in
  A-r7 to close B.3 r6 SPEC-7, sitting in the new
  `*** Modified documentation + manifest surfaces ***` sub-cluster
  below the regression-wiring row). The diagram uses a distinct border style for
  external dependencies (`+:::...:::+` versus `+---...---+`)
  and shows data-flow direction (top-down doctrine → templates
  → verifier; subprocess arrow to `verify-d6-gate.sh`;
  read-only frontmatter-validation arrow to Template 19). The
  prior spec's incorrect `role: review-board-product, lens:
  product` contract was the SPEC-2 defect closed in A-r4;
  Template 19's actual frontmatter shape (`role: product`,
  `status: completed | halted`; no `lens` field) is what the
  verifier validates against. §10.2 state machine shows
  parsing → mode-routing → branch validation → PASS/FAIL with
  explicit error edges (`usage-error` / `SKIP` / per-step
  `FAIL`) for every state; includes the `validate user-facing
  Product verdicts` branch (≥1 floor; per-board cross-check
  requires `--manifest`; Template 19 shape `role: product,
  status: completed`); the A-r4
  author-family-resolution + author-family-exclusion boxes
  enforcing P3 mechanically; the A-r6 role-set
  validation (peer + alignment + adversarial; emits
  `missing-role` / `duplicate-role`) + adversarial-provider
  distinctness (P3 v1.2+; emits `same-provider-adversarial`)
  boxes inserted between author-family exclusion and the ≥3
  cardinality check (B.3 r5 SPEC-6 closure); AND the new A-r8
  Product-author-family-exclusion box inserted between the
  `validate user-facing Product verdicts` box and the
  `verify-d6-gate.sh` subprocess box (parses each Product
  verdict's `family:` frontmatter and emits
  `author-family-in-product-review` when any equals
  `author_family`; fires unconditionally on user-facing FL
  retros — no `--manifest` required; B.3 r7 SPEC-8 closure).
  Diagrams remain text-based, embedded in this document, not
  external files. Every diagram component appears in §11
  enumeration or §3 dependencies.

- **Every open question has a recommendation.** *Evidence:* §5.1
  recommends `(a) v1.4.1` (Status: Closed — the spec ships under
  `v1.4.1`); §5.2 recommends top-level `lifecycle_mode:`
  (Closed); §5.3 recommends NFKC-normalized regex with allowlist
  (Closed); §5.4 recommends append as P18 (Closed); §5.5
  recommends doctrine + template field + presence-check in this
  `v1.4.1` deliverable, with the mechanical promotion-gate
  deferred to a later patch (Closed for this `v1.4.1` spec;
  tracked for a later patch). Each Status line is explicit and
  the deliverable is internally consistent on `v1.4.1`. A-r6
  introduced no new open questions — the SPEC-5 + SPEC-6
  closures are mechanical fixes to the existing diagram and
  verifier surfaces; no design decision was reopened.

- **Honest risk rating (defensible under adversarial review).**
  *Evidence:* §8 declares HIGH and lists ten attack surfaces
  with mitigations + residual risks. Risks 1 (label-only
  bypass), 2 (hollow-artifact bypass), and 6 (User-facing
  Product-bypass) directly mirror the A-r2 review findings.
  A-r3 sharpened Risk 6's mitigation to per-entry path-existence
  + Template 19 frontmatter validation on
  `phase_b_product_verdict_paths` (≥1 required, one per
  executed user-facing Phase B board/round) plus an explicit
  Phase D.2 Product-verdict resolve-and-frontmatter check —
  replacing the earlier "B.1 + B.2 filename" assumption that
  did not match the framework's actual artifact model. A-r4
  further sharpened Risk 6 to use Template 19's actual
  frontmatter shape (`role: product`, no `lens` field) per
  SPEC-2 closure and narrowed the per-board cardinality check
  to fire only with `--manifest` per DB-2 narrowing; A-r4 also
  added Risk #7 (Author-family-in-review bypass) per SPEC-4
  closure with mechanical enforcement via author-family
  resolution + exclusion. A-r6 added Risk #8 (Engineering
  role-set bypass) and Risk #9 (Same-provider adversarial
  relative to author) per B.3 r5 SPEC-6 closure with
  mechanical enforcement via engineering role-set validation
  (`missing-role` / `duplicate-role`) and adversarial-provider
  distinctness (`same-provider-adversarial`). A-r8 added
  Risk #10 (Product author-family bypass) per B.3 r7 SPEC-8
  closure with mechanical enforcement via the new
  `§validate-FL-product` author-family-exclusion sub-step
  (emits `author-family-in-product-review`; fires
  unconditionally on user-facing FL retros — no `--manifest`
  required); A-r8 also corrected Risk #7's prior residual
  wording (the previous phrasing claimed Product was outright
  exempt from author-family exclusion under Template 19's
  permission; the corrected phrasing reflects the actual rule —
  Template 19's overlap permission is for one of the three
  NON-AUTHOR engineering reviewer families, not the author
  family, and the verifier now mechanizes that invariant via
  the new sub-step). The user-facing
  protection is not weakened: the framework's normative
  expectation remains one Product verdict per executed
  user-facing Phase B board/round; mechanical enforcement is
  the `≥1` resolvable Phase B Product verdict floor (always
  when `user_facing: true`) plus the per-executed-board
  cardinality cross-check when `--manifest <path>` is supplied.
  Phase D.2 still requires its Product verdict (mechanically
  enforced). P3 author-family exclusion is now mechanically
  enforced on engineering Phase B family verdicts AND the
  engineering review-board structure (peer + alignment +
  adversarial role-set with adversarial provider != author
  provider) is now mechanically enforced on every FL retro.
  The risk assessment acknowledges three residual gaps from
  prior rounds (forbidden-phrase paraphrase drift, future
  provider naming changes, adopters who never upgrade) plus
  the Issue-3 residual (stub Product-verdict files that pass
  structural checks but fail qualitative review — Phase D.2's
  product-lens reviewer remains the qualitative gate) plus
  the SPEC-4 residual (manifest-less retros cannot cross-check
  `author_family` against the manifest; downgraded to FAIL
  with `author-family-unattested`) plus the DB-2 residual
  (manifest-less retros cannot enforce per-executed-board
  Product cardinality; the `≥1` floor is the binding gate)
  plus the SPEC-6 residuals (a fabricated verdict file with
  hand-edited `role:` frontmatter passes the structural
  role-set check — body fidelity is the qualitative
  reviewer's responsibility; provider parsing assumes
  hyphen-delimited family names and would need a verifier
  patch under unconventional vendor naming) plus the SPEC-8
  residual (a fabricated Product verdict whose `family:`
  frontmatter is hand-edited away from the actual reviewing
  family passes the structural author-family-exclusion check;
  Phase D.2's product-lens qualitative reviewer remains the
  body-fidelity gate, the same way Phase B / D.2 reviewers
  remain the body-fidelity gate for the SPEC-6 role-set
  check) rather than
  claiming the amendment closes the entire failure class. A
  Phase D adversarial reviewer can attack each named
  mitigation; the spec does not over-promise.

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

### A-r4 closure attestation

The A-r4 fix-pass closes the four B.3 preserved blockers
(SPEC-1..4) and the two B.3 downgraded items (DB-1, DB-2):

- **SPEC-1 — release discipline / `manifest_version` enum
  widening.** Closed by adding `"1.4.1"` to the
  `manifest_version` enum (new §4.12), removing the prior
  "does not change manifest schema enum" wording from §1
  Overview, expanding the Cluster D in-scope bullet (§2),
  rewriting the obsolete out-of-scope schema-extensions bullet
  (§2), adding `verify-version-bump.sh` + manifest-validation
  fixtures to §6 test strategy (new "Schema /
  release-discipline tests" subsection), updating §7 Migration /
  Compatibility (Breaking changes + Rollback plan +
  Compatibility guarantees) to reflect additive enum widening,
  amending the Cluster D MAY-edit row and adding a NOT-take
  rule to §9 Exclusion List, and adding the `manifest_version
  "1.4.1" entry` row + `lifecycle_mode` schema-field row to §11
  enumeration. The spec is now internally consistent on
  `target_release: v1.4.1`.

- **SPEC-2 — Product verdict contract mismatch with Template
  19.** Closed by replacing every normative
  `role: review-board-product, lens: product` validation
  reference with Template 19's actual `role: product` shape
  (no `lens` field; `id` pattern follows
  `<DELIVERABLE_ID>-<PHASE_ID>-<FAMILY>-product`). The spec
  changes touch §4.6 retro prose, §4.9 verifier
  `validate-FL-product` subtree, §4.10 fixture descriptions,
  §10.1 component-diagram annotation, §12 helper-divergence
  Template 19 row, and §11 enumeration (new
  Template-19-frontmatter-check function row + updated rationale
  on the helper row). Phase B Product verdicts cited as backing
  for FL claims are also narrowed to `status: completed` (a
  `halted` Product reviewer status is not valid backing).
  Template 19 itself is NOT amended (per the new §9 NOT-take
  rule); the patch shape is preserved.

- **SPEC-3 — invalid §11 anchor types.** Closed by rewriting
  every §11 row to use only the Template 12 approved anchor
  types (`function`, `class`, `method`, `cli-flag`, `exception`,
  `schema-field`, `test`, `deferred`). Documentation-only
  doctrine and template-prose surfaces (Cluster names, P18
  doctrine prose, template halt classes that are
  orchestrator-side or worker-side rather than verifier-enforced,
  preamble field, transition rule, `## Tier B …` postmortem
  section whose mechanical enforcement is the §5.5-deferred
  promotion-gate) are anchored `(deferred)` with §9 Exclusion
  List links per Template 12 §11 rules. Verifier rules /
  diagnostics are anchored to `function`. Forbidden phrases
  collapse to `function` (the `phrase-scan` function). Exit
  codes, fixtures, and wiring entries are anchored to `test`
  (each is verified by a fixture-regression test). The retro
  section `## Lifecycle backing artifacts` and the postmortem
  section `## Self-attestation status` are anchored to
  `function` (the verifier's parser locates these section
  headers). Verification:
  `grep -nE 'doc-section|doc-list-item|doc-field|doc-table-row|fixture$|script-line|script-const|exit-code|diagnostic|function \+ fixture|script \+ fixture'`
  inside §11 returns zero hits.

- **SPEC-4 — missing author-family exclusion enforcement.**
  Closed by adding an `author_family` field to the §4.6 retro
  body schema, two new verifier sub-bullets to §4.9
  (author-family resolution with cross-check, and
  author-family-exclusion enforcement) plus a new constraint
  bullet, an eighth fixture
  `lifecycle-claim-author-family-bypass.md` to §4.10, an
  updated §4.11 wiring count (eight fixtures), a new §6 unit
  fixture bullet + §6 third negative self-test + §6
  adversarial attack #6, a new §8 Risk #7
  (Author-family-in-review bypass), the new fixture file in
  the §9 MAY-edit allowlist, the new author-family schema
  field + author-family verifier rule rows + author-family
  diagnostic rows + new fixture/test rows in §11, and two new
  state-machine boxes in §10.2 (resolve author-family,
  author-family exclusion). The verifier sources `author_family`
  from the retro and cross-checks against the manifest (when
  `--manifest` supplied) and the cited Phase A spec frontmatter;
  mismatch FAILs with `author-family-disagreement`; missing
  `author_family` FAILs with `author-family-unattested`; any
  Phase B family verdict matching `author_family` FAILs with
  `author-family-in-review`. Optional delegation to
  `verify-p3.sh` is supported when `--manifest` is supplied;
  the in-script check is canonical so the bundle remains
  self-contained when no manifest is available.

- **DB-1 (verify-all.sh integration).** Closed by §4.11 step 1
  rewrite explicitly stating the verifier is NOT inserted into
  the generic `checks=( ... )` array (the no-argument call
  would surface a spurious usage-error); the
  fixture-regression block is the verifier's sole invocation
  surface. §6 integration tests bullet, §9 NOT-take rule, and
  §11 wiring row reflect the same.

- **DB-2 (≥1 Product verdict per board).** Closed by tightening
  the enforceable rule in §4.6 prose and §4.9 verifier subtree
  to `≥1` resolvable Phase B Product verdict (mechanically
  enforced floor) while documenting the per-executed-board
  cardinality cross-check as a `--manifest`-required additional
  check. A new diagnostic
  `info-product-verdict-cardinality-skipped` is emitted (info
  only; does not change exit status) when `--manifest` is
  absent. §8 Risk #6 mitigation prose updated to reflect the
  two-tier enforcement.

**Patch shape preserved.** No new framework principle beyond
P18 (already in scope from prior rounds). No phase-machine
change. No Template 19 amendment. No extension to
`check-handoff.sh` or `verify-family-dispatch.sh`. No
`manifest_version` enum entry reordered or removed (only
`"1.4.1"` appended). The Cluster D enforcement-surface count
grows by exactly one fixture file
(`lifecycle-claim-author-family-bypass.md`) and one schema
edit (`manifest_version` enum append, alongside the existing
`lifecycle_mode` field add already in scope). All changes are
additive at the schema level and patch-shaped at the doctrine
/ verifier level.

**Verification (executed before A-r4 close):**

- §11 anchor-type allowlist grep restricted to **table rows
  only** (lines starting with `|`) returns zero hits for
  `doc-section`, `doc-list-item`, `doc-field`, `doc-table-row`,
  `script-line`, `script-const`, `exit-code`, compound-anchor
  (`function + fixture`, `script + fixture + script-line`),
  bare `fixture` cell, or bare `diagnostic` cell. The §11
  table's last column contains only the Template 12 approved
  set actually used by this spec: `cli-flag`, `deferred`,
  `function`, `schema-field`, `test`. The §11 narrative
  paragraph that introduces the table cites the prior invalid
  anchor types in backticks as part of the SPEC-3 closure
  explanation — those citations are not table rows. (SPEC-3
  closure verification.)
- `grep -n 'review-board-product'` and `grep -n 'lens: product'`
  match ONLY in (a) `templates/19-review-board-product.md` file
  path references in §10.1 component diagram annotation and §12
  helper row, and (b) historical citations in §8 Risk #6
  mitigation, §9 NOT-take rule, §12 helper-row rationale, A.5
  Implementable / Diagrams bullets, and the A-r4 closure
  attestation block above — all of which explain the SPEC-2
  defect closure rather than carry a normative validation
  contract. The verifier's normative validation contract in
  §4.6 prose, §4.9 `validate-FL-product` subtree, §4.10 fixture
  descriptions, and §10.2 state machine all use Template 19's
  actual `role: product` shape with no `lens` field. (SPEC-2
  closure verification.)
- `grep -n '"1.4.1"'` returns hits in §1 Overview, §2 Cluster
  D + out-of-scope, §4.12, §6 Schema / release-discipline
  tests, §7 Migration, §9 NOT-take rule, §11 enumeration row.
  (SPEC-1 closure verification.)
- `grep -n 'author_family'` returns hits in §4.6 schema + prose
  + halt conditions, §4.9 verifier + constraints, §4.10 new
  fixture, §6 unit + adversarial + integration self-test, §8
  Risk #7, §11 multiple rows, §10.2 state machine. (SPEC-4
  closure verification.)
- `grep -n 'checks='` shows §4.11 step 1 explicitly says the
  verifier is NOT inserted into `checks=( ... )`. (DB-1
  closure verification.)

### A-r5 closure attestation

The A-r5 prose-consistency pass closes two A-r4 tails. No new
design decisions; no design weakening relative to A-r4.

- **DB-2 prose drift (P18 + README + A.5 risk bullet).** Three
  surfaces still described the verifier as rejecting omission of
  any executed-board Product verdict without conditioning on
  `--manifest`. Reconciled to A-r4's actual mechanical
  enforcement (≥1 resolvable Phase B Product verdict floor
  always when `user_facing: true`; Phase D.2 Product verdict
  always when `user_facing: true`; per-executed-board cardinality
  cross-check only with `--manifest`). Surfaces touched: §4.1
  P18 user-facing extension closing sentences; §4.3 README
  verification-table row; A.5 "Honest risk rating" bullet
  ("user-facing protection is not weakened" sentence).
  Already-correct surfaces (§2 Cluster D scope, §4.6 retro
  prose, §4.9 pseudocode, §8 Risk #6 mitigation, §10.2 state
  machine, §11 enumeration row, A.5 lineage / Diagrams /
  §10.2-description bullets) untouched. §12 helper-divergence
  Template 19 row left alone (descriptive, not enforcement;
  also outside Template 19 scope per A-r4 NOT-take rule).

- **Fixture-count drift (seven → eight).** A-r4 grew the
  lifecycle-claim fixture set from seven to eight by adding
  `lifecycle-claim-author-family-bypass.md` to close SPEC-4.
  Seven stale references reconciled: §2 Cluster D bullet
  ("the seven enumerated in §4.10 plus an eighth" → "enumerated
  in §4.10"); §4.3 README verification row ("seven fixtures" →
  "eight fixtures"); §4.10 heading ("(7 fixtures)" →
  "(8 fixtures)"); §4.10 Approach prose (legacy "the seven
  original fixtures plus an eighth" decomposition removed; the
  fixture table is now the canonical enumeration); §5.1
  release-line recommendation ("seven new fixtures" → "eight
  new fixtures"); §10.1 architecture diagram label
  ("(7 fixtures)" → "(8 fixtures)" with column width preserved);
  §10.1 data-flow prose ("the seven fixtures" → "the eight
  fixtures"). Already-correct surfaces (§2 Cluster D fixture
  count "eight", §4.10 first sentence "Eight fixtures", §4.11
  step 2 "Each of the eight", §6 unit-test bullet "Eight
  `lifecycle-claim-*.md` fixtures", §7 rollback "eight new
  files", §9 MAY-edit allowlist "eight-fixture regression
  block", A-r4 attestation "eight fixtures") untouched. The
  §4.11 step 2 historical decomposition ("the original five
  plus the two user-facing fixtures and the A-r4
  author-family-bypass fixture") preserved as legitimate
  historical narrative — internally consistent (5 + 2 + 1 = 8).

**Patch shape preserved.** No new framework principle. No new
verifier rule. No Template 19 amendment. No design change to
DB-2 narrowing or to the eight-fixture set. No
`manifest_version` enum change. The Cluster D
enforcement-surface count is unchanged from A-r4. Every change
is prose-only.

**Verification (executed before A-r5 close):**

- `grep -nE 'rejects.*for any executed user-facing Phase B board' frameworks/llm-dev-v1/docs/framework-integrity-remediation-spec-v1.0.md`
  returns zero hits in normative prose. The historical
  description in the A-r5 closure attestation above
  ("rejecting omission of any executed-board Product verdict")
  uses different wording and is not matched by this regex.
  (DB-2 prose-drift closure.)
- `grep -nE '\bseven\b|\(7 fixtures\)' frameworks/llm-dev-v1/docs/framework-integrity-remediation-spec-v1.0.md`
  returns hits ONLY inside the A-r5 closure attestation above
  (historical-narrative citations of the prior count and the
  removed decompositions, in quoted form). Every other
  surface uses "eight" / "(8 fixtures)". (Fixture-count
  closure.)
- `grep -nE '\beight\b' frameworks/llm-dev-v1/docs/framework-integrity-remediation-spec-v1.0.md | wc -l`
  returns ≥10 hits across §2 Cluster D, §4.3 README row, §4.10
  heading + Approach, §4.11 step 2, §5.1 recommendation, §6
  unit tests, §7 rollback, §9 MAY-edit, §10.1 diagram +
  data-flow prose, A-r4 + A-r5 closure attestations.
  (Fixture-count internal-consistency verification.)
- `grep -nE '`?≥1`? (resolvable|Product verdict|floor)' frameworks/llm-dev-v1/docs/framework-integrity-remediation-spec-v1.0.md`
  returns hits at every mechanical-enforcement surface (§2
  Cluster D, §4.1 P18 user-facing extension, §4.3 README row,
  §4.6 retro prose, §4.9 pseudocode, §8 Risk #6 mitigation,
  §10.2 state machine, §11 enumeration, A.5 risk bullet, A-r4
  + A-r5 closure attestations). (DB-2 internal-consistency
  verification.)

### A-r6 closure attestation

The A-r6 fix-pass closes the two B.3 r5 preserved blockers
(SPEC-5 + SPEC-6). No prior closures (SPEC-1..SPEC-4, DB-1,
DB-2) are reopened; no design weakening relative to A-r5.

- **SPEC-5 — Template 19 diagram/prose mismatch.** Closed by
  promoting `templates/19-review-board-product.md` from a
  prose-only annotation to a first-class third external
  component in §10.1's architecture diagram, using the same
  `+:::...:::+` distinct-border style as the existing two
  external boxes; the verifier's read-only relationship to
  Template 19 is shown as a labelled edge ("read-only
  frontmatter validation against
  templates/19-review-board-product.md (T19 shape consumed;
  no edit)") distinct from the existing subprocess edge to
  `verify-d6-gate.sh`. The component-and-prose alignment list
  was updated to acknowledge Template 19's diagram presence
  (no longer "annotation only") with a trailing parenthetical
  citing the A-r6 promotion. The data-flow direction prose
  was extended to mention the verifier reads Template 19's
  documented frontmatter shape on user-facing FL retros. The
  external-vs-internal distinction prose now enumerates
  **three** external boxes (was "two"). Surfaces touched:
  §10.1 architecture diagram body, §10.1 alignment list,
  §10.1 data-flow direction prose, §10.1 external-vs-internal
  prose, §10.1 internal `(8 fixtures)` → `(10 fixtures)`
  label coordinated with SPEC-6 fixture growth, A.5
  Implementable + Both-diagrams bullets. Template 19 itself
  is NOT amended (per the §9 NOT-take rule + the user
  directive).

- **SPEC-6 — Phase B verifier weaker than P3/P4.** Closed by
  adding two new verifier rules and three new diagnostics:
  (i) **engineering role-set validation** parses each cited
  Phase B verdict's `role:` frontmatter and asserts the set
  contains `peer`, `alignment`, and `adversarial` engineering
  verdicts from distinct non-author families; missing role
  emits `missing-role`, duplicate role with all required
  roles already present emits `duplicate-role`; (ii)
  **adversarial-provider distinctness** locates the
  `role: adversarial` family via the role-set walk and
  asserts its provider segment (first hyphen-delimited
  segment of family name) differs from `author_family`'s
  provider segment, mirroring the P3 v1.2+ adversarial-family
  invariant from `framework.md`; same-provider adversarial
  emits `same-provider-adversarial`. The prior weak "at least
  one provider-distinct family" check is superseded by the
  stricter adversarial-provider distinctness; the ≥3 distinct
  non-author families count check is preserved as
  belt-and-suspenders coverage. Two new fixtures regress the
  bypass shapes; three new §6 negative self-tests cover the
  amendment's own retro under the same shapes; two new Phase
  D adversarial-attack entries (#7 + #8) ensure the live
  bundle is attacked against these shapes. Two new §8 risks
  (#8 Engineering role-set bypass, #9 Same-provider
  adversarial relative to author) document the residual
  surface honestly. Surfaces touched: §1 Overview fixture
  count, §2 Cluster D fixture-list bullet, §4.1 P18
  user-facing extension (verifier-rejects list + new
  engineering-board paragraph), §4.3 README verification-
  table row, §4.6 retro body schema (inline comment) +
  prose paragraph + halt conditions (2 new), §4.9 verifier
  pseudocode (2 new sub-bullets, ≥3 cardinality refactored)
  + constraints (2 new bullets), §4.10 fixture table (2 new
  rows + heading + lead-in count) + §4.11 wiring count, §5.1
  release-line recommendation count, §6 Test Strategy (2 new
  unit-fixture bullets, 3 new negative self-tests, 2 new
  Phase D adversarial attacks), §7 Migration / Compatibility
  rollback count, §8 Risk Assessment (Risks #8 + #9 added),
  §9 Exclusion List (2 new MAY-edit allowlist entries, MODIFY
  count update), §10.1 internal `(8 fixtures)` → `(10
  fixtures)` diagram label, §10.2 state machine (2 new
  validation boxes inserted between author-family exclusion
  and ≥3 cardinality check), §11 Contract enumeration (2 new
  verifier-rule rows, 3 new diagnostic rows, 2 new fixture
  rows, 2 new test rows, 2 new risk rows; existing ≥3
  cardinality row description refactored; existing FAIL
  exit-code regression-test list expanded), A.5 self-review
  bullets (No-TBD, Implementable, Both-diagrams,
  Open-questions, Honest-risk all updated to reflect A-r6
  changes; risk count updated from 7 → 9).

**Patch shape preserved.** No new framework principle (P18
unchanged). No phase-machine change. No Template 19 amendment.
No new role. No `manifest_version` enum change. No extension
to `check-handoff.sh` or `verify-family-dispatch.sh`. No new
third-party dependency. The Cluster D enforcement-surface
count grows by exactly two fixture files
(`lifecycle-claim-missing-role.md`,
`lifecycle-claim-same-provider-adversarial.md`); the verifier
itself gains two new functions
(role-set-validation, adversarial-provider-distinctness) and
three new diagnostics (`missing-role`, `duplicate-role`,
`same-provider-adversarial`) — all additive. DB-1 closure
intact: the verifier remains OUT of the `verify-all.sh`
generic `checks=( ... )` array; the regression-block
fixture-count rises from 8 to 10 only. DB-2 closure intact:
the user-facing per-executed-board cardinality cross-check
remains conditional on `--manifest`; the `≥1` Phase B Product
verdict floor remains the unconditional gate when
`user_facing: true`.

**Verification (executed before A-r6 close):**

- `grep -nE 'Three external boxes|three external boxes' <spec>`
  returns ≥1 hit in §10.1 (the external-vs-internal
  distinction prose), confirming the count flipped from "Two"
  to "Three." (SPEC-5 closure verification.)
- `grep -n '19-review-board-product.md' <spec>` returns hits
  in §10.1 architecture diagram body, §10.1 alignment list,
  §10.1 external-vs-internal prose, §10.1 data-flow prose,
  §12 helper-divergence row (unchanged), and A.5 Implementable
  + Both-diagrams bullets — confirming Template 19 appears
  consistently as a first-class diagram component plus
  consumed-reference helper. (SPEC-5 closure verification.)
- `grep -nE 'role-set|engineering role-set' <spec>` returns
  hits in §4.1 P18 user-facing extension, §4.3 README row,
  §4.6 retro prose + halt conditions, §4.9 pseudocode +
  constraints, §4.10 fixture descriptions, §6 unit + negative
  self-test + adversarial bullets, §8 Risk #8, §10.2 state
  machine, §11 enumeration, and A.5 closure attestations.
  (SPEC-6 role-set closure verification.)
- `grep -nE 'same-provider-adversarial' <spec>` returns hits
  in §4.6, §4.9, §4.10, §6, §8 Risk #9, §10.2, §11, and A.5
  closure attestations. (SPEC-6 adversarial-provider closure
  verification.)
- `grep -nE 'missing-role|duplicate-role' <spec>` returns
  hits in §4.6, §4.9, §4.10, §6, §8, §10.2, §11, and A.5
  closure attestations. (SPEC-6 diagnostics closure
  verification.)
- `grep -nE '\bten\b|\(10 fixtures\)' <spec>` returns hits in
  §1 Overview, §2 Cluster D, §4.3 README row, §4.10 heading +
  lead-in, §4.11 step 2 wiring, §5.1 release-line, §6
  unit-test bullet, §7 rollback count, §9 MAY-edit count,
  §10.1 diagram label, A.5 + A-r6 closure attestations.
  (Fixture-count internal-consistency verification.)
- `grep -n 'P18' <spec>` count is unchanged at the doctrine
  level; no new principle introduced. (Patch-shape
  preservation.)
- `grep -nE '"1\.4\.1"' <spec>` shows the
  `manifest_version` enum entry remains exactly one append;
  no further enum churn in A-r6. (Patch-shape preservation.)
- `grep -n 'checks=' <spec>` confirms §4.11 step 1 still
  states the verifier is NOT in `checks=( ... )` array.
  (DB-1 closure preservation.)

This spec is ready for a fresh Phase B review-board dispatch
(B.1 round 6).

### A-r7 closure attestation

The A-r7 fix-pass closes the single B.3 r6 preserved blocker (SPEC-7).
SPEC-5 and SPEC-6 closures from A-r6 remain intact; no other prior
closures (SPEC-1..SPEC-4, DB-1, DB-2) are reopened; no design
weakening relative to A-r6.

- **SPEC-7 — §10.1 diagram/prose parity.** Closed by promoting the
  three prose-described modified files (`README.md`,
  `manifest/deliverable-manifest.schema.yaml`,
  `manifest/example-user-facing-manifest.yaml`) from prose-only
  mention to first-class internal diagram components in §10.1's
  architecture diagram, and by appending matching entries to the
  §10.1 component-and-prose alignment list. The new sub-cluster
  carries the header `*** Modified documentation + manifest
  surfaces ***` (mirroring the existing external-dependencies
  header convention) and uses the existing internal `+--- ---+`
  border style; no new border style is introduced. A schema →
  example "demonstrates" arrow makes the data-flow direction
  between the schema box and the example-manifest box explicit
  inside the sub-cluster, satisfying the Template 12 hard gate
  ("data-flow direction shown") for the new internal components.
  The §10.1 data-flow direction prose paragraph was extended with a
  closing description of the three peripheral surfaces' relationships
  (README documents the verifier; manifest schema is consumed when
  `--manifest <path>` is supplied; example manifest demonstrates
  the additive `lifecycle_mode` field). The §10.1
  external-vs-internal distinction prose was extended with an
  explicit internal-count statement ("Internal boxes total
  **thirteen** …") so a future reviewer doesn't mis-count; the
  external count remains **three** (unchanged from A-r6). The A.5
  Both-diagrams self-review bullet was updated from "10 internal
  boxes + 3 external boxes" to "13 internal boxes + 3 external
  boxes" with a trailing SPEC-7 closure parenthetical citing the
  three promoted files. Surfaces touched: §10.1 architecture
  diagram body (new sub-cluster of three internal boxes plus a
  schema → example "demonstrates" arrow), §10.1 alignment list (3
  new internal bullets + 1 closure-attestation bullet), §10.1
  data-flow direction prose (1 trailing sentence-block), §10.1
  external-vs-internal distinction prose (1 trailing
  sentence-block), A.5 Both-diagrams bullet (count update + closure
  parenthetical), end-of-spec A-r7 closure attestation (this
  section).

**Patch shape preserved.** No new framework principle (P18 unchanged).
No phase-machine change. No Template 19 amendment. No new role. No
`manifest_version` enum change. No extension to `check-handoff.sh`
or `verify-family-dispatch.sh`. No new third-party dependency. No
new verifier rule. No new diagnostic. No new fixture. No
fixture-count change (still ten). No schema-field addition (still
`manifest_version "1.4.1"` + `lifecycle_mode`). No new risk row in
§8 (the SPEC-7 fix is diagram parity only). No §11 enumeration
changes (the modified peripheral files were already enumerated as
the `manifest_version "1.4.1" entry` and `lifecycle_mode`
schema-field rows + their MAY-edit allowlist entries; SPEC-7 only
restores diagram/prose symmetry between the existing §4 / §9 / §11
prose surfaces and the §10.1 diagram). DB-1 closure intact: the
verifier remains OUT of the `verify-all.sh` generic
`checks=( ... )` array. DB-2 closure intact: the user-facing
per-executed-board cardinality cross-check remains conditional on
`--manifest`; the `≥1` Phase B Product verdict floor remains the
unconditional gate when `user_facing: true`. SPEC-5 closure
intact: Template 19 is unchanged and remains the third external
diagram box. SPEC-6 closure intact: engineering role-set validation
and adversarial-provider distinctness remain mechanically enforced.

**Verification (executed before A-r7 close):**

- `grep -nE 'README\.md|manifest/deliverable-manifest\.schema\.yaml|manifest/example-user-facing-manifest\.yaml' <spec>`
  returns hits in §10.1 architecture diagram body, §10.1 alignment
  list, §10.1 data-flow direction prose, §10.1
  external-vs-internal distinction prose, and A.5 Both-diagrams
  bullet, in addition to the prior §1–§4, §9 hits. (SPEC-7 closure
  verification.)
- `grep -nE 'thirteen|13 internal' <spec>` returns ≥1 hit in §10.1
  external-vs-internal distinction prose ("Internal boxes total
  **thirteen**") and ≥1 hit in A.5 Both-diagrams self-review
  ("(13 internal boxes + 3 external boxes …)"). (SPEC-7
  internal-consistency verification.)
- `grep -nE 'Three external boxes|three external boxes' <spec>`
  still returns the prior A-r6 hits in §10.1 — external count is
  UNCHANGED at three. (SPEC-5 closure preservation.)
- `grep -n '19-review-board-product.md' <spec>` still returns the
  prior A-r6 hits — Template 19 handling is UNCHANGED in A-r7.
  (SPEC-5 closure preservation.)
- `grep -nE 'role-set|engineering role-set|same-provider-adversarial|missing-role|duplicate-role' <spec>`
  still returns the prior A-r6 hits — verifier rules and
  diagnostics are UNCHANGED in A-r7. (SPEC-6 closure
  preservation.)
- `grep -nE '\bten\b|\(10 fixtures\)' <spec>` still returns the
  prior A-r6 fixture-count hits — fixture count is UNCHANGED at
  ten. (Patch-shape preservation.)
- `grep -nE '"1\.4\.1"' <spec>` shows the `manifest_version` enum
  entry remains exactly one append; no schema churn in A-r7.
  (Patch-shape preservation.)
- `grep -n 'P18' <spec>` count is unchanged at the doctrine level;
  no new principle introduced. (Patch-shape preservation.)
- `grep -n 'checks=' <spec>` confirms §4.11 step 1 still states the
  verifier is NOT in the `checks=( ... )` array. (DB-1 closure
  preservation.)

This spec is ready for a fresh Phase B review-board dispatch
(B.1 round 7).

### A-r8 closure attestation

The A-r8 fix-pass closes the single B.3 r7 preserved blocker (SPEC-8).
SPEC-5 / SPEC-6 closures from A-r6 and SPEC-7 closure from A-r7 remain
intact; no other prior closures (SPEC-1..SPEC-4, DB-1, DB-2) are
reopened; no design weakening relative to A-r7.

- **SPEC-8 — Product verdicts may be authored by the deliverable
  author family.** Closed by removing the `§4.9` Constraints
  sentence that previously turned author-family exclusion OFF for
  Product verdicts and permitted the Product family to equal
  `author_family` (the prior wording is paraphrased here rather
  than quoted verbatim so the SPEC-8 negative-grep below lands at
  zero outside the verification-command lines), and by adding a
  new author-family-exclusion sub-step inside
  `§validate-FL-product` that
  parses each cited Product verdict's `family:` frontmatter (every
  entry of `phase_b_product_verdict_paths` plus
  `phase_d2_product_verdict_path`) and FAILs with
  `author-family-in-product-review` when any Product verdict's family
  equals `author_family`. Provider-distinctness for Product remains
  OFF (the v1.2+ adversarial-family invariant is specific to the
  adversarial role and was correctly preserved); Template 19's
  permission to overlap one of the three engineering reviewer
  families is preserved with the clarification that Template 19's
  "three engineering families" are the three NON-AUTHOR engineering
  reviewer families per `framework.md` P3 + `playbook.md:536-557`.
  Surfaces touched: §4.1 P18 user-facing extension paragraph (one
  trailing clarification sentence), §4.6 retro template prose (Product
  overlap permission tightened to "non-author engineering reviewer
  family"; one new halt-condition bullet for Product author-family
  breach), §4.9 Constraints (the offending bullet split into two —
  provider-distinctness OFF retained verbatim in spirit; author-family
  exclusion ON with full citation), §4.9 `§validate-FL-product`
  pseudocode (one new sub-step for the author-family check),
  §10.2 state machine (one new box `Product author-family
  exclusion (P3)` inserted between the existing
  `validate user-facing Product verdicts` box and the
  `verify-d6-gate.sh` subprocess box; emits
  `author-family-in-product-review`), §11 Contract enumeration (one
  new verifier-rule function row, one new diagnostic function row,
  one new §6 self-test row, one new §8 risk function row), §6 Test
  Strategy (one seventh negative self-test under the existing
  six-self-test list; one ninth Phase D adversarial attack item under
  the existing eight-attack list), §8 Risk Assessment (Risk #7
  residual wording corrected; new Risk #10 "Product author-family
  bypass" appended after Risk #9), A.5 Self-review summary (preamble
  noting A-r8 revision; Implementable / Both-diagrams / Honest-risk
  bullets updated to reflect the new §4.9 sub-step + new state-
  machine box + new Risk #10 + new SPEC-8 residual; risk count
  updated from 9 → 10), end-of-spec A-r8 closure attestation (this
  section).

**Patch shape preserved.** No new framework principle (P18 unchanged).
No phase-machine change. No Template 19 amendment. No new role. No
`manifest_version` enum change. No extension to `check-handoff.sh`
or `verify-family-dispatch.sh`. No new third-party dependency. No
new fixture file (regression coverage uses a §6 negative self-test;
fixture count UNCHANGED at ten). No schema-field addition (still
`manifest_version "1.4.1"` + `lifecycle_mode`). No §10.1 architecture
diagram change (SPEC-7 closure preserved verbatim). The verifier
gains exactly one new sub-function (Product author-family exclusion
inside `§validate-FL-product`) and exactly one new diagnostic
(`author-family-in-product-review`) — both additive within the
existing `§validate-FL-product` branch. DB-1 closure intact: the
verifier remains OUT of the `verify-all.sh` generic
`checks=( ... )` array. DB-2 closure intact: the user-facing
per-executed-board cardinality cross-check remains conditional on
`--manifest`; the `≥1` Phase B Product verdict floor remains the
unconditional gate when `user_facing: true`. SPEC-5 closure intact:
Template 19 is unchanged and remains the third external diagram box.
SPEC-6 closure intact: engineering role-set validation and
adversarial-provider distinctness remain mechanically enforced.
SPEC-7 closure intact: the three modified peripheral surfaces
(`README.md`, `manifest/deliverable-manifest.schema.yaml`,
`manifest/example-user-facing-manifest.yaml`) remain first-class
internal components in §10.1 with the schema → example
"demonstrates" arrow.

**Verification (executed before A-r8 close):**

- `grep -n 'author-family-in-product-review' <spec>` returns ≥1 hit
  in §4.9 pseudocode (`§validate-FL-product` author-family-exclusion
  sub-step), ≥1 hit in §4.9 Constraints (the new bullet replacing
  the offending exemption), ≥1 hit in §4.6 (retro halt + prose),
  ≥1 hit in §4.1 (P18 user-facing extension clarification), ≥1 hit
  in §6 (seventh negative self-test + Phase D adversarial attack
  #9), ≥1 hit in §8 (Risk #10 mitigation), ≥1 hit in §10.2 (state
  machine box failure edge), ≥1 hit in §11 (diagnostic function
  row), and ≥1 hit in A.5 (self-review bullets). (SPEC-8 closure
  verification.)
- `grep -n 'MAY be the author family' <spec>` returns hits ONLY
  on the verification-command lines inside this A-r8 closure
  attestation block — it does NOT hit §4.9 Constraints, A-r7
  closure, or any other prose surface. (To verify
  programmatically: `grep -n 'MAY be the author family' <spec> |
  grep -v 'A-r8' | grep -v "grep -n 'MAY"` is empty.) (SPEC-8
  closure verification.)
- `grep -nE 'deliberately exempt' <spec>` returns hits ONLY on
  the verification-command lines inside this A-r8 closure
  attestation block — the prior Risk #7 residual at §8 no
  longer carries that claim. (To verify programmatically:
  `grep -nE 'deliberately exempt' <spec> | grep -v 'A-r8' |
  grep -vE 'verification|grep -nE'` is empty.) (SPEC-8 closure
  verification.)
- `grep -nE '\bten\b|\(10 fixtures\)' <spec>` still returns the
  prior A-r6/A-r7 fixture-count hits — fixture count is UNCHANGED
  at ten. (Patch-shape preservation.)
- `grep -nE 'README\.md|manifest/deliverable-manifest\.schema\.yaml|manifest/example-user-facing-manifest\.yaml' <spec>`
  still returns the prior A-r7 hits in §10.1 — diagram parity
  UNCHANGED in A-r8. (SPEC-7 closure preservation.)
- `grep -nE 'thirteen|13 internal' <spec>` still returns the prior
  A-r7 hits in §10.1 + A.5 — internal-box count UNCHANGED at
  thirteen. (SPEC-7 closure preservation.)
- `grep -nE 'Three external boxes|three external boxes' <spec>`
  still returns the prior A-r6/A-r7 hits — external box count
  UNCHANGED at three. (SPEC-5 closure preservation.)
- `grep -n '19-review-board-product.md' <spec>` still returns the
  prior A-r6/A-r7 hits — Template 19 handling UNCHANGED in A-r8.
  (SPEC-5 closure preservation.)
- `grep -nE 'role-set|same-provider-adversarial|missing-role|duplicate-role' <spec>`
  still returns the prior A-r6 hits — verifier rules and
  diagnostics for SPEC-6 are UNCHANGED in A-r8. (SPEC-6 closure
  preservation.)
- `grep -nE 'role: product' <spec>` still returns the prior A-r4
  hits — Template 19 frontmatter shape UNCHANGED. (SPEC-2 closure
  preservation.)
- `grep -nE '"1\.4\.1"' <spec>` shows the `manifest_version` enum
  entry remains exactly one append; no schema churn in A-r8.
  (Patch-shape preservation.)
- `grep -n 'P18' <spec>` count is unchanged at the doctrine level;
  no new principle introduced. (Patch-shape preservation.)
- `grep -n 'checks=' <spec>` confirms §4.11 step 1 still states the
  verifier is NOT in the `checks=( ... )` array. (DB-1 closure
  preservation.)

This spec is ready for a fresh Phase B review-board dispatch
(B.1 round 8).

### A-r9 closure attestation

The A-r9 fix-pass closes the single B.3 r8 preserved blocker (SPEC-6
regression). SPEC-5 / SPEC-6 closures from A-r6, SPEC-7 closure from
A-r7, and SPEC-8 closure from A-r8 remain intact; no other prior closures
(SPEC-1..SPEC-4, DB-1, DB-2) are reopened; no design weakening relative
to A-r8.

- **SPEC-6 — role-set diagnostic contract inconsistency.** Closed by
  normalizing the diagnostic semantics across §4.9 verifier pseudocode
  and §4.6 retro-template prose + halt condition so the spec is
  internally consistent on the contract that §4.10 / §6 / §8 / §10.2 /
  §11 / the A-r6 closure attestation already encoded:

  - any engineering role-set missing one or more of
    `{peer, alignment, adversarial}` → `missing-role` (this includes
    the case where another role appears multiple times in place of the
    missing required role; e.g. `{peer, peer, alignment}` with
    `adversarial` absent → `missing-role`);
  - `duplicate-role` is reserved for role-sets where all three
    required roles are already present and one or more roles are
    duplicated (e.g. `{peer, peer, alignment, adversarial}` →
    `duplicate-role`).

  The underlying role-set rule itself (the cited set MUST contain a
  `peer`, an `alignment`, and an `adversarial` verdict from distinct
  non-author families) is unchanged. Only the diagnostic semantics are
  normalized. Surfaces touched: §4.9 pseudocode (one rewrite of the
  role-set sub-bullet), §4.6 retro-template prose clause `(i)` (one
  rewrite), §4.6 retro-template halt condition for the engineering
  role-set (one rewrite), A.5 self-review preamble (one new A-r9
  clause), end-of-spec A-r9 closure attestation (this section).

**Patch shape preserved.** No new framework principle (P18 unchanged).
No phase-machine change. No Template 19 amendment. No new role. No
`manifest_version` enum change. No extension to `check-handoff.sh` or
`verify-family-dispatch.sh`. No new third-party dependency. No new
fixture file (fixture count UNCHANGED at ten). No schema-field addition
(still `manifest_version "1.4.1"` + `lifecycle_mode`). No §10.1
architecture diagram change (SPEC-7 closure preserved verbatim). No
§10.2 state-machine box added or removed (the existing role-set
validation box already emits `missing-role` OR `duplicate-role`
without enumerating shapes). No §11 enumeration row added or removed
(the `missing-role` and `duplicate-role` diagnostic rows already anchor
to the role-set-validation emitter function and remain unchanged). No
new verifier rule. No new diagnostic. The change is prose-only — the
diagnostic enum names, the underlying role-set rule, and the
function/anchor mapping are all unchanged. DB-1 closure intact: the
verifier remains OUT of the `verify-all.sh` generic `checks=( ... )`
array. DB-2 closure intact: the user-facing per-executed-board
cardinality cross-check remains conditional on `--manifest`; the `≥1`
Phase B Product verdict floor remains the unconditional gate when
`user_facing: true`. SPEC-5 / SPEC-7 / SPEC-8 closures intact:
Template 19 unchanged; §10.1 diagram unchanged;
`§validate-FL-product` author-family-exclusion sub-step unchanged.

**Verification (executed before A-r9 close):**

- `grep -nE 'duplicate role with no other role of (a|the) missing type' <spec>`
  returns zero hits across the entire file (the prior broken contract
  is fully removed). The phrase appears only inside this A-r9 closure
  attestation as a quoted historical reference, if at all. (SPEC-6
  regression closure verification.)
- `grep -nE 'missing-role|duplicate-role' <spec>` continues to return
  hits in §4.1 (P18 prose), §4.6 (retro prose + halt), §4.9
  (pseudocode + constraints), §4.10 (fixture description), §6
  (unit-test bullet + fourth/fifth negative self-tests), §8 (Risk #8
  mitigation + Phase D attack #7), §10.2 (state-machine box), §11
  (diagnostic rows), and A.5 / A-r6 / A-r9 closure attestations —
  same grep coverage as A-r8, no rows lost. (SPEC-6 anchor
  preservation.)
- `grep -n 'adversarial absent' <spec>` returns ≥1 hit in §4.9
  pseudocode and ≥1 hit in §4.6 retro prose + halt — every surface
  that previously assigned the `{peer, peer, alignment}` shape to
  `duplicate-role` now assigns it to `missing-role` with the
  `adversarial absent` clarifier. (SPEC-6 regression closure
  cross-surface verification.)
- `grep -nE '\bten\b|\(10 fixtures\)' <spec>` still returns the prior
  A-r6/A-r7/A-r8 fixture-count hits — fixture count UNCHANGED at ten.
  (Patch-shape preservation.)
- `grep -nE 'thirteen|13 internal' <spec>` still returns the prior
  A-r7/A-r8 hits in §10.1 + A.5 — internal-box count UNCHANGED at
  thirteen. (SPEC-7 closure preservation.)
- `grep -nE 'Three external boxes|three external boxes' <spec>`
  still returns the prior A-r6/A-r7/A-r8 hits — external box count
  UNCHANGED at three. (SPEC-5 closure preservation.)
- `grep -n 'author-family-in-product-review' <spec>` still returns
  the prior A-r8 hits — SPEC-8 closure UNCHANGED.
- `grep -nE '"1\.4\.1"' <spec>` shows the `manifest_version` enum
  entry remains exactly one append; no schema churn in A-r9.
  (Patch-shape preservation.)
- `grep -n 'P18' <spec>` count is unchanged at the doctrine level;
  no new principle introduced. (Patch-shape preservation.)
- `grep -n 'checks=' <spec>` confirms §4.11 step 1 still states the
  verifier is NOT in the `checks=( ... )` array. (DB-1 closure
  preservation.)

This spec is ready for a fresh Phase B review-board dispatch
(B.1 round 9).
