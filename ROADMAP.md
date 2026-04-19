# Roadmap

This is a proposed trajectory, not a committed schedule. Every version after
v1.0.0 depends on what the LLM review board and real deliverables teach us.
Retrospectives (template `08-retrospective.md`) feed this file; update here
rather than in a separate tracker.

Versioning is bundle-scoped: `llm-dev-vMAJOR.MINOR.PATCH`. Breaking changes
to any template contract or the manifest schema bump the major and move the
bundle to `frameworks/llm-dev-vN+1/`.

---

## v1.0.0 — Released 2026-04-15

**Status.** Released. Merged via PR #3 at commit `1a1d9e5` on 2026-04-15.
No git tag (tags reserved for a future extracted project).

**Scope as shipped.** The bundle as it existed at v1.0.0 merge: doctrine
(P1-P12), 16 meta-prompt templates, manifest schema + example +
generator-spec, playbook, tokens glossary (9 categories), worked
walkthrough, mechanical conformance suite (7 verify scripts), build-plan
archive, and canonical review-board verdict + response doc + focused
re-review round.

**Exit criteria met.** 3-family review board (Claude + Codex + Gemini)
produced canonical verdict; 7 preserved blockers + 11 should-fixes
closed in D.4; focused re-review surfaced two RR-CODEX blockers (both
closed); subtraction-operator pseudo-token gap patched; final-approval
gate (10 rows / 6 categories) passed.

---

## v1.1.0 — Released 2026-04-15

**Status.** Released via PR #4. Canonical 3-family review-board
verdict: **Approve** (commit `6bde749`, `review-board/v1.1.0-spec-verdict.md`).
No git tag (tags reserved for a future extracted project).

**Scope shipped.**

- **Proposal Review pre-phase** — `templates/16-proposal-review.md`
  implements playbook §13 (2-lens, Product + Technical) with pre-A
  carve-out from strict P3.
- **Triage pre-phase variant** — `templates/17-triage.md` implements
  playbook §12 (3-lens categorization) including the fast-patch route
  via `Proceed to Phase C-direct`.
- **Validation Run pre-phase variant** —
  `templates/18-validation-run.md` implements playbook §15.3 Validation/Observation Runs
  observation protocol over deployed code.
- **Product lens** — `templates/19-review-board-product.md` is a 4th
  reviewer on Phase B.1 / B.2 / D.2 when `user_facing: true`.
- **Apache 2.0 licensing** — `LICENSE` at bundle root.
- **Schema + conformance** — `manifest_version` widens to 1.1.0;
  backward-compatible additions for `user_facing`, `pre_a`,
  `product_verdict`. `verify-p3.sh` extended; `verify-pre-a.sh` added.
- **User-facing example + walkthrough** —
  `examples/walkthrough-user-facing.md` and
  `manifest/example-user-facing-manifest.yaml`.

**Non-goals held.** No manifest-generator implementation (still v2). No
breaking schema changes — v1.0.0 manifests validate under v1.1
unchanged (mechanically verified by `scripts/verify-schema.sh`).

**Exit criteria met.** 3-family review board produced canonical verdict
at `review-board/v1.1.0-spec-verdict.md` (**Approve**, commit
`6bde749`); all preserved blockers closed across Batches A-F with
commit references; CHANGELOG stamped; session archived via
`ontos log -e "v1-1-0-release"`. Three rounds of Codex re-review closed
the last mechanics gap (Codex-7). Same playbook as v1.0.0.

> **Note.** End-to-end template coverage (Phase A author, implementation
> author, fix summary, verifier) and the strict ≥3-family P3 policy
> originally planned for v1.1 shipped in v1.0.0 instead, following the
> LLM review board's verdict on the v1.0.0 draft. v1.1 delivers the
> scope items that were deferred *from* v1.0.0 (Proposal Review,
> Product lens, Triage, Validation Run) plus licensing.

---

## v1.1.1 — Released 2026-04-16

**Status.** Released via PR #7 (merge `4dfa01f`). Cherry-picked from
folio.love PR #51 (merge `ab4bc2735660`) — the first production
adopter of v1.1.0 surfaced five backward-compat-safe bug fixes; the
framework maintainer pulled them into the canonical bundle so the two
copies stay byte-equivalent.

**Scope shipped.** Five fixes; patch-level normative clarifications only:

- **C-1** (F-011): `id` regex accepts dot separators for semver
  fragments (`manifest/deliverable-manifest.schema.yaml`). `slug`
  stays dot-free.
- **C-2** (F-009): `verify-tokens.sh` suppresses defined-but-not-used
  warnings for orchestrator-only tokens; `tokens.md` gains a named
  section listing the six affected tokens.
- **C-4** (F-004): Archive ordering — `<DOC_INDEX_ARCHIVE?>` runs after
  the Phase E retrospective is committed. Template 08 adds a normative
  paragraph; `tokens.md` row updated.
- **C-5** (F-005): `verify-schema.sh` hard-fails (exit 1) when
  `check-jsonschema` is absent. Silent-skip looked identical to a
  passing check. README marks the dependency as required.
- **B-5** (F-026, F-027): Cardinality re-baseline at B.3 Approve is
  normative. Template 06 adds a 3-step procedure; `playbook.md`
  cross-references it in the review-board section.

**Non-goals held.** No breaking schema changes, no schema renames, no
new templates, no token removals. Existing templates and scripts
receive patch-level normative clarifications only (Template 06 B.3
cardinality re-baseline; Template 08 archive ordering; verify-schema
exit-semantics; verify-tokens orchestrator-only suppression; `id`
regex widening). v1.0.0 and v1.1.0 example manifests validate under
v1.1.1 unchanged (mechanically confirmed by `scripts/verify-schema.sh`).
`verify-all.sh` remains 8-script / 8 green.

**Exit criteria met.** 2-family review board (Claude + Codex) per
patch-release policy produced canonical **Approve** at
`frameworks/llm-dev-v1/review-board/v1.1.1-spec-verdict.md`
(re-evaluation after stamp-prose residuals fix-pass `1ba23b1`). Gemini
reviewer-of-reviewer **Concur** at
`frameworks/llm-dev-v1/review-board/v1.1.1-gemini-audit.md`. Merged
via PR #7 at `4dfa01f`; CHANGELOG stamped; session archived via
`ontos log -e "v1-1-1-release"`.

---

## v1.2.0 — Released 2026-04-16

**Status.** Released via PR #8 (merge `e40b5c3`). First v1.x minor
release to merge cross-run findings from two independent adopter
retros: the framework maintainer's D3 Manifest Spec retro and
folio.love's v1.1 first-adoption 5-slice retro.

**Scope shipped.** 16 items across 4 build phases (per
`docs/v1.2-build-plan.md`):

- **Phase 1 — must-ship cross-run consensus (4 items).** 1.1
  adversarial-family MUST-differ-provider invariant · 1.2
  `verify-d6-gate.sh` + Template 07 machine-readable emit · 1.3 CB
  `preserved_blocker_ids` carry-forward + `verify-circuit-breaker.sh`
  · 1.4 Template 06 CB escalation-record + new-vs-recurring judgment
  prose.
- **Phase 2 — must-ship folio-only coherence (2 items).** 2.1
  `verify-adopter.sh` + `--manifest` flag propagation · 2.2 Template
  16 P5-style divergent-reviewer consolidation.
- **Phase 3 — should-ship (9 items).** 3.1 `<CLI_CODEX_MODEL?>` +
  probe · 3.2 `evidence_cap` · 3.3 loader-swap pattern · 3.4
  metrics block · 3.5 adoption doc v2 + `day-one.sh` + `<MANIFEST_DIR>`
  · 3.6 orchestrator fast-path · 3.7 Codex targeted-prompt pattern ·
  3.8 contract enumeration checklist + dispatch preflight · 3.9
  role-boundary tightening on T03/T04/T19.
- **Phase 4 — nice-to-have (3 items).** 4.1 `<MERGE_WORKSPACE?>` +
  workspace clarifier · 4.2 walkthroughs for Templates 17 + 18 · 4.3
  ADV-SF5 re-deferred to v2 generator (decision only).

**Non-goals held.** No breaking schema changes, no schema renames, no
token removals. New schema fields (`review_rounds[]`,
`cli_capability_matrix[].evidence_cap`,
`cross_provider_adversarial_passes[]`) are additive and optional;
v1.0.0 / v1.1.0 / v1.1.1 manifest contracts are preserved (any earlier-
version manifest still validates under the v1.2.0 schema). The bundled
`manifest/example-manifest.yaml` gained v1.2 demonstration entries
while keeping `manifest_version: "1.0.0"` — the demo entries are
grandfathered for pre-v1.2 manifests by `verify-p3.sh` and show shape
only. v1.0.0 walkthrough byte-unchanged. Conformance suite 10/10
green throughout the build.

**Exit criteria met.** Full 3-family review board (Claude + Codex +
Gemini) per minor-release policy. Family verdicts: Claude Approve
(0/4/10), Codex Needs-Fixes → Concur on focused RR after 4-commit
fix-pass (closes ALIGN-B1 + ALIGN-BLOCKER1 + 3 SF), Gemini Approve
(0/2/1). Cross-family canonical **Approve** at
`frameworks/llm-dev-v1/review-board/v1.2.0-spec-verdict.md` (commit
`232c971`, revised once after Gemini reviewer-of-reviewer Q2
Dissent). Gemini reviewer-of-reviewer **Concur** at
`frameworks/llm-dev-v1/review-board/v1.2.0-gemini-audit.md` (re-audit
commit `7962b24`). Merged via PR #8 at `e40b5c3`. CHANGELOG stamped;
session archived via `ontos log -e "v1-2-0-release"`.

---

## v1.3.0 — Released 2026-04-19

**Status.** Released via PR #13 (merge `<MERGE-SHA-TBD>`). First evidence-
driven v1.x release merging friction data from **two adopter projects
across six independent retro sources** — the framework maintainer
(v1.2-build-retro + four deliverable retros D3 / D4 / D5+D6 / D7)
and one external adopter (folio.love: consolidated v1.3 framework-input
covering 9 lifecycle slices under v1.1.0 / v1.1.1 / v1.2.0).

**Scope shipped.** 34 items across 5 build phases (per
`docs/v1.3-build-plan.md`; Phase 6 nice-to-have deferred to v1.3.1):

- **Phase 1 — dispatch-infrastructure cluster (6 items).** cli-probe.sh
  + canonical-flags table (M-1) · `fallback_models[]` + model-
  availability probe + Template 02/15 (M-2) · framework.md § P3
  reviewer-family unavailability ladder (M-3) · reviewer_family_
  substitutes[] + verify-p3 handling (S-1) · verify-p3 capability ×
  role cross-check (S-2) · writes_files_non_interactively +
  stdout-to-file redirect (S-10).
- **Phase 2 — author-process cluster (6 items).** Phase-C spec-vs-
  implementation escalation clause (M-4) · Template 13 consumes §11
  checklist (M-5) · playbook § Phase 0 scope-audit (M-6) · file-
  existence verification preamble (M-7) · § 12 helper-divergence
  disclosure (S-6) · test-blessed divergence audit (S-8).
- **Phase 3 — self-review + handoff-hygiene cluster (4 items).**
  check-handoff.sh + verify-all regression (M-9) · P13 Self-review
  caveats principle (M-12) · `docs/logs/` mid-lifecycle forbidden
  paths (S-17) · workers-write + orchestrator-commits (S-18).
- **Phase 4 — parallel-execution codification (4 items).** playbook
  § Parallel execution (M-10) · post-rebase-tracker-restamp.sh (M-11)
  · Template 02 parallel-execution context pointer (S-16) ·
  sibling_deliverable_ids[] manifest field.
- **Phase 5 — should-ship tail (14 items).** Pseudo-token scanner
  backtick + fence exemption (M-8, 3rd-recurrence fix) ·
  verify-shellcheck.sh in conformance suite (S-20) · yq →
  python3 + pyyaml rewrite (S-21) · verify-version-bump.sh + §
  Release discipline (S-22) · scope-lock gate split + grep-code-only.sh
  (S-11) · smoke-check re-baseline checkbox (S-12) · `pytest
  --cache-clear` in loader-swap (S-13) · framework-default evidence
  caps (S-14) · 7-subsection learnings in Template 08 (S-19) ·
  verify-gate-commands.sh (S-3) · scope.allowed_path_patterns glob
  (S-4) · rule-reachability audit (S-5) · Template 06 author-direct
  variant + consolidation_mode (S-7) · skip-failing-activation clause
  (S-9).
- **Phase 6 — nice-to-have (0 shipped; 6 deferred to v1.3.1).**
  Fast-path blocker-count-parity clarification · Template 03
  Agreement-check section · Template 04 revision_history structure ·
  line-budget-advisory mode · verify-fix-anchors.sh ·
  verify-build-plan-completeness.sh.

**Non-goals held.** No breaking schema changes, no schema renames, no
token removals. New schema fields (`fallback_models[]`,
`reviewer_family_substitutes[]`, `writes_files_non_interactively`,
`self_review_caveats[]`, `sibling_deliverable_ids[]`,
`consolidation_mode`, `scope.allowed_path_patterns[]`) are additive +
optional — v1.0.0 / v1.1.0 / v1.1.1 / v1.2.0 manifest contracts
preserved. Schema `manifest_version` enum widened to include
`"1.3.0"`. v1.0.0 walkthrough byte-unchanged. Conformance suite 11/11
green throughout the build.

**Post-remediation arc (2026-04-17 through 2026-04-19).** The review-cycle surfaced a provider-impersonation incident documented at `docs/proposals/2026-04-18_model-integrity-proposal.md`. Three remediation passes landed on `frameworks/llm-dev-v1.3`:

- **Phase 1 (R-1..R-10, 2026-04-18):** P14 model-selection exclusion principle + hardened dispatch wrapper (`scripts/dispatch-family-review.sh` with `--model auto` delegation), cross-provider literal rejection, `verify-family-dispatch.sh` FAIL on cross-provider pins, quarantined-artifact warnings, token + handoff sweep, playbook doctrine, R-7 check-handoff Check C (P14 WARN at authoring time), `--cli-binary` production rejection, R-9 auditable selection evidence, R-10 independent verification gate.
- **Phase 2 (R-14, R-14.1..R-14.6, 2026-04-18/19):** Replacement cross-provider reviews through the hardened wrapper — real Codex adversarial (direct-run), real Gemini peer/alignment/adversarial/consolidator (static-inspection cap). R-15 blind-review disclosures applied as orchestrator overlay on every replacement artifact. R-16 / R-17 wrapper/verifier hardening surfaced during dogfooding.
- **Phase 3 fix-pass (R-18..R-26, 2026-04-19):** Doctrine narrowings (R-18 provider-authentication + R-19 wrapper-result ownership — both close cross-family preserved blockers CX-B1 ≡ ADV-01 and CX-B2 ≡ ADV-03 at v1.3 scope, with R-27 / R-28 / R-29 deferring mechanical closure to v1.3.1) + documentation / schema / script improvements (R-20..R-26).
- **Phase 4.1 symmetric 3-lens Codex closure (R-14.7..R-14.9, 2026-04-19):** First in-flight application of the signal-density lens-scaling doctrine (authorized 2026-04-19 for v1.4 framework scope; applied to v1.3 Phase 4). Added Codex peer lens (#47) + Codex alignment lens (#48) as separate CLI sessions, re-authored Codex family consolidator v2 over N=3 lenses (#49) with v2-suffix supersession because the verifier does not yet recognize a `supersedes:` schema field. Re-verified as 9/9 PASS under `verify-family-dispatch.sh --require-complete`.
- **Phase 4.1 mini fix-pass (R-32..R-37, 2026-04-19):** The symmetric 3-lens closure surfaced a preserved cross-lens blocker (CODEX-PEER-B1 + CA-SF-1) in P14 doctrine itself — the framework text claimed wrapper probes / halts on unknown model, but the v1.3 implementation delegates to CLI defaults. R-32 (#50) narrows the doctrine to match implementation reality (same class as R-18 / R-19). R-33 (#51) is this CHANGELOG + ROADMAP post-remediation subsection. R-34..R-37 (#52..#55) close the should-fix / minor findings.

**Deferred (v1.3.1 / v1.4).**

| # | R-item | Target | Summary |
|---|--------|--------|---------|
| #26 | R-11 | v1.3.1 | Audit authorship prohibition (Claude excluded from model-provenance audit). |
| #27 | R-12 | v1.3.1 | Model-provenance audit matrix per deliverable (Codex / Gemini authored). |
| #28 | R-13 | v1.4 | Blind Review Protocols — prevent reasoning laundering. |
| #33 | R-27 | v1.3.1 | Mechanical provider-authentication beyond realpath basename. |
| #34 | R-28 | v1.3.1 | Tamper-evident provenance on dispatch-result yaml. |
| #35 | R-29 | v1.3.1 | Cryptographic proof of wrapper execution. |
| #36 | R-30 | v1.4 | Mechanical consumers for declarative-only v1.3 schema fields. |
| #37 | R-31 | v1.4 | Full mechanical author-family ≠ reviewer-family enforcement (supersedes R-25 B8.5). |

**Exit criteria met.** Full 3-family review board (Claude + Codex +
Gemini) per minor-release policy, now also under the signal-density
lens-scaling doctrine's symmetric coverage (Claude 3-lens +
consolidator; Codex 3-lens + consolidator v2; Gemini 3-lens +
consolidator) — Codex v2 supersedes the historical N=1 orchestrator-
consolidated artifact. `verify-family-dispatch.sh --require-complete`:
PASS 9/9 at Phase 4.1 close, 10/10 at Phase 4.2 close, **11/11 at
Phase 4.3 close**. Canonical cross-family **Approve** at
`frameworks/llm-dev-v1/review-board/v1.3.0-spec-verdict.md` (Codex-
authored via hardened wrapper). Gemini reviewer-of-reviewer **Concur**
at `frameworks/llm-dev-v1/review-board/v1.3.0-gemini-audit.md`. Merged
via PR #13 at `<MERGE-SHA-TBD>`. CHANGELOG stamped; session archived
via `ontos log -e "v1-3-0-release"`.

---

## v1.3.1 — Model-integrity mechanical closures

**Trigger.** v1.3.0 merged; doctrine-narrowed residuals from
Phase 3/4 fix-passes need mechanical closure before v1.4 work
depends on provenance-authenticated dispatch.

**Scope (5 items, all issue-tracked).**

| # | R-item | Summary |
|---|--------|---------|
| #26 | R-11 | Audit authorship prohibition (Claude excluded from model-provenance audit). |
| #27 | R-12 | Model-provenance audit matrix per deliverable (Codex / Gemini authored). |
| #33 | R-27 | Mechanical provider-authentication beyond realpath basename (closes CX-B1 / ADV-01 mechanically). |
| #34 | R-28 | Tamper-evident provenance on `dispatch-result.yaml` (closes CX-B2 mechanically). |
| #35 | R-29 | Cryptographic proof of wrapper execution (closes ADV-03 mechanically). |

**Shape.** Patch release. 2-family review pattern (Claude + Codex)
per prior v1.1.1 precedent since this is closure work, not new
doctrine.

**Blocks.** v1.4 scoping assumes R-27/R-28/R-29 mechanical
closures land first — otherwise v1.4's review board would still
run under v1.3-era consistency-verified / not-authenticated
doctrine.

---

## v1.4 — Signal-density lens-scaling + Agent Teams workflow

**Trigger.** v1.3.1 patch lands; symmetric 3-lens doctrine proven
in-flight during v1.3 Phase 4.1; Agent Teams
(`CLAUDE_CODE_EXPERIMENTAL_AGENT_TEAMS=1`, Claude Code v2.1.32+)
available as an optional execution substrate for parallel-lens
debate depth.

**Scope (three clusters, ~17 items, bundled to ~15).**

### Cluster A — Lens-scaling doctrine codification (8 items)

Codifies the signal-density doctrine authorized 2026-04-19 and
first applied in v1.3 Phase 4.1.

- Playbook doctrine section ("Signal-density lens-scaling") with
  three-axis refinement: (1) breadth across family × lens-type
  cells, (2) within-cell adversarial debate-depth, (3) no repeat
  without debate.
- Template 06 (family meta-consolidator) update — one-vote-per-
  family weighting, lens-type agreement surface.
- Template for B.3 cross-family canonical — iterate by lens-type
  × family matrix.
- Default external-family review-mode = `full-3-lens`;
  `focused-adversarial` as resource-constrained override.
- One-lens-per-session guard in `check-handoff.sh` /
  `dispatch-family-review.sh`.
- `supersedes:` field in dispatch-intent schema for re-authored
  consolidators / artifacts.
- Schema enum bump (v1.4.0).
- Retro-source slot in v1.4 build plan for v1.3 Phase 4.1
  friction capture.

### Cluster B — Agent Teams workflow integration (9 items)

Codifies Agent Teams as an **optional execution substrate** for
parallel lens work + review synthesis, without hard-coupling the
framework to the experimental feature.

- Playbook section on Agent Teams as orchestration substrate.
- Template 02 variant for teammate-invoker dispatch context.
- Template 06 variant for team-based synthesis (bundles with
  Cluster A Template 06 update).
- Handoff conventions for team-based execution.
- R-10 interaction with team authorship (within-team pre-check).
- R-13 interaction — Agent Teams as concrete execution path for
  blind-review (bundles with Cluster C #28).
- Adversarial-depth protocol codified — 3–5 teammate debate
  pattern as framework primitive.
- Token-cost documentation (3–5x per team session).
- Orchestrator-family coordination asymmetry note in
  `framework.md` (coordination substrate currently Claude-only).

### Cluster C — Official R-items (3 items, already issue-tracked)

| # | R-item | Summary |
|---|--------|---------|
| #28 | R-13 | Blind Review Protocols — reasoning laundering prevention. Implementation likely uses Agent Teams as substrate. |
| #36 | R-30 | Mechanical consumers for declarative-only v1.3 schema fields. |
| #37 | R-31 | Full mechanical author-family ≠ reviewer-family enforcement (supersedes R-25 tactical B8.5). |

### Spec authoring process

**v1.4 spec itself is reviewed under the Agent Teams-enhanced
board.** First release dogfooding the new doctrine on its own
specification:

- Claude family: 3-lens via Agent Teams; adversarial teammate
  team-of-3 for debate depth (the feature under review — dogfood
  is especially valuable).
- Codex family: 3-lens via hardened wrapper, single session per
  lens.
- Gemini family: 3-lens via hardened wrapper, single session per
  lens.
- Cross-family canonical (Codex-authored) + Gemini reviewer-of-
  reviewer audit, same pattern as v1.3.0.

### Blocks

- v1.5 depends on v1.4 — spinoff review board assumes the v1.4
  Agent Teams-enhanced workflow is available.

---

## v1.5 — Spinoff prep + extraction

**Trigger.** v1.4 ships; framework bundle is self-consistent
enough to audit for boundary cleanliness and extract as a
standalone repo.

**Scope (6 prep items + post-merge execution tasks).**

### Cluster A — Spinoff preparation (6 items, v1.5 must-ship)

- Boundary audit of the framework bundle for cross-references
  to paths/files/concepts outside the framework subdirectory
  (host-project deliverable names, adopter-specific examples
  used as if normative).
- Standalone README rewrite for a reader landing cold on the
  extracted GitHub repo.
- LICENSE + CONTRIBUTING.md audit/add.
- `ADOPTERS.md` migration doc — version-pinning (tags, not SHAs),
  compatibility guarantee, friction-return pattern, current
  adopter list + pin points.
- Post-spinoff git-tag convention in ROADMAP — every minor/patch
  gets a tag after extraction; retroactive tag plan v1.0.0 through
  v1.5.0 at extraction time.
- Subtree-safety discipline during v1.5 dev — clearly-named
  commits for any file renames crossing the framework boundary,
  so `git subtree split` handles them cleanly.

### Cluster B — Post-v1.5-merge extraction (separate work)

Executed after v1.5 merges; tracked here for planning:

- `git subtree split` / `git filter-repo` extraction with
  preserved history.
- Create standalone `vibing-fsm` GitHub repo.
- Retroactive tag cut (v1.0.0 through v1.5.0) at corresponding
  extracted-history commits.
- Standalone CI workflow in the new repo.
- Adopter migration PRs — each adopter repoints from the in-tree
  framework bundle path → the standalone repo at the tagged
  release, and deletes its local copy where applicable.
- Framework-related issue migration/closure across trackers.
- Folder rename/deletion in host projects post-adopter-migration.

### Review board

Full Agent Teams-enhanced board per v1.4 pattern (see v1.4 spec
authoring process). Peer + alignment carry most signal for
extraction-prep work (doc-heavy, boundary-sensitive); adversarial
has less surface to attack.

---

## v1.x — Continuous improvements

**Trigger.** Per-deliverable retrospectives.

**Shape.** Each real deliverable produces a retrospective that may
recommend framework updates. Patch-size changes (typo fixes, clarifications,
new halt-catalog entries) ship as `v1.0.1`, `v1.0.2`, … Feature-size changes
that don't break contracts ship as `v1.2.0`, `v1.3.0`, …

**Likely candidates discovered during v1 authoring but deferred:**

- A token-fill validator script (independent of the full generator).
- A lightweight tracker schema example (currently column-named only).
- Per-language scope-lock patterns (Python / TS / Go) as appendices to
  `framework.md`, not as templates.
- Pattern library for common deliverable shapes: new module, schema
  migration, API endpoint, library-wide refactor.

**Caps.** Stop at `v1.9.x`. If we approach `v1.10`, something is wrong —
either a breaking change is overdue (→ v2) or we're over-elaborating v1.

---

## v2.0.0 — Manifest generator

**Trigger.** Hand-composing prompts for a third deliverable is painful
enough to justify a tool.

**Scope.** Implement `manifest/generator-spec.md` as a real tool. Probable
shape: Python + Jinja2, strict templating, unit-tested against
`manifest/example-manifest.yaml`.

**Deliverables.**

- `tools/manifest-generator/` (or separate repo) with CLI entry point.
- Resolves a manifest + token fill into a full prompt suite, tracker rows,
  branch map, and `validation-plan.sh`.
- Enforces the 9 invariants listed in `generator-spec.md` (model-diversity
  rule P3, author-excluded-from-own-review, orphan-token detection, etc.).
- `--dry-run` mode for substitution preview.

**Why this is a major.** The generator changes how workers are dispatched.
Any project currently hand-composing prompts must migrate its workflow (not
its manifest — the manifest schema is preserved). Templates themselves may
also pick up generator-specific frontmatter fields that older orchestrators
won't parse.

**Non-scope for v2.**

- Running LLM dispatches for you (it emits prompts; orchestrator dispatches).
- CI integration.
- Manifest schema changes.

---

## v3.0.0 — Speculative

**Trigger.** We run the framework across **two or more repos** and
friction from per-repo duplication becomes real. Until then, v3 is a
placeholder and should not be planned for.

**Candidate scope (if the trigger fires).**

- **Cross-repo regression-guard library.** Shared test manifest that any
  project using the framework can inherit from (e.g., "no network calls
  in pure modules," "no secrets in committed files").
- **Standardized tracker tool.** Today the tracker is a markdown table;
  at v3 it might be a sqlite file, a CSV, or an API, with a thin CLI to
  read/write phase rows.
- **Multi-project registry.** A single inventory of manifests across
  repos, used by a dashboard or a scheduling agent.
- **First-class prompt-cache coordination.** If LLM infrastructure exposes
  stable cache keys per template, the generator can warm caches ahead of
  dispatch.

**Default stance:** do not build v3. Solve the concrete friction from two
repos before generalizing.

---

## What is explicitly NOT on the roadmap

- **CLAUDE.md / AGENTS.md auto-activation hooks.** The framework is
  tool-agnostic by design (`framework.md` § "Out of scope"). Projects wire
  activation themselves.
- **Model-specific prompt tuning.** Templates are written to be family-
  portable. If a family needs a tweak, that's a project-local overlay, not
  a framework version.
- **CI/CD pipeline integration.** Orchestrator-driven dispatch assumes a
  human or long-lived agent is present. Pipelines can use the bundle but
  integration wiring is project-local.
- **A GUI.** The framework is a text artifact; any GUI belongs to a
  separate product, not this bundle.

---

## Decision log

How decisions land on this roadmap:

1. Review board or retrospective flags a recommendation.
2. The framework maintainer grades it: `patch`, `minor`, `major`,
   `out-of-scope`.
3. `patch` / `minor` items land in v1.x directly; `major` items queue for
   v2 or v3; `out-of-scope` items are documented above under "What is
   explicitly NOT."
4. Changelog entries cite the retrospective or review that drove the
   change.

This file is updated whenever a version is cut, not continuously.
