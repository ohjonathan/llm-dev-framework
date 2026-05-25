# LLM Development Framework — v1.9.5

A portable, project-agnostic meta-prompt framework for LLM-driven software development.
Adopt this bundle into any repo via the one-prompt installer (v1.5.0+) or by
copying it verbatim, and you have a working orchestration contract for
cross-model LLM workers across a four-phase development lifecycle (Spec →
Spec Review → Implementation → Code Review), with optional pre-A entry
points (Proposal / Triage / Validation Run), an optional Product lens for
user-facing deliverables, an optional **Meta Orchestrator** role
(v1.4.2+) for cross-deliverable continuity work, a (v1.5.0+)
**industrialized adopter surface** so any repo can install, pin, refresh,
and auto-detect the framework through canonical adopter-side public
interfaces, (v1.7.0+) **strict-P3 hardening** that closes four
connected dispatch/receipt failure classes without weakening any
existing strict-P3 invariant, (v1.7.1+) **adopter-path & evidence
integrity hardening** that adds realpath containment + Gemini cwd
rooting + receipt-safe artifact hygiene + per-phase strict-P3
diagnostics + a staging verifier, (v1.8.0+) **provider-limited
fallback lifecycle mode** that formalizes honest non-certified
outcomes when codex / gemini / cross-provider dispatches are
harness-blocked, and (v1.9.0+) **adopter-retro backlog hardening**
for cross-repo dependency probes, exact merge authority grants,
historical receipt-gap disposition, grep-gate self-match linting,
and generated strict-P3 command blocks.

> **Status note (v1.10.0 — Antigravity CLI Migration; Slice 4 default flip BLOCKED).**
> v1.10.0 is the named cap amendment from [PR #39](https://github.com/ohjonathan/llm-dev-framework/pull/39)
> that migrates the Google-family terminal substrate from Gemini CLI
> to AGY (Antigravity) while preserving every existing strict-P3,
> provider-cardinality, and evidence invariant. Slice 1 (probe / schema,
> [PR #43](https://github.com/ohjonathan/llm-dev-framework/pull/43)),
> Slice 2 (dispatch / verifier,
> [PR #44](https://github.com/ohjonathan/llm-dev-framework/pull/44)),
> and Slice 3 (runtime overlay,
> [PR #45](https://github.com/ohjonathan/llm-dev-framework/pull/45))
> all landed on `main` behind explicit opt-in (`--expected-cli agy`).
> **Slice 4's actual default flip is BLOCKED** — PR #46 review
> identified Finding F-FALLBACK (the documented `healthy AGY → legacy
> Gemini CLI` fallback chain cannot be honestly expressed for a single
> `expected_cli: agy` intent under the current exact intent/result
> cross-check, and closing it requires schema or verifier changes that
> are forbidden Slice 4 surfaces). Per orchestrator-prompt §8 stop
> condition, Slice 4 reverts the resolution-code changes and ships as
> a readiness audit + structural blocker recording. Ordinary
> `--family gemini` dispatch continues to select Gemini CLI on `main`;
> AGY remains opt-in via explicit `--expected-cli agy`;
> `LLM_DEV_AGY_DISABLE=1` (`<CLI_AGY_DISABLE?>`) continues to force
> Gemini CLI for AGY-intent dispatches. AGY and Gemini CLI continue
> to count as a single google/gemini provider slot for strict-P3; AGY
> plugin install / import / skill activation / hook output are NOT
> lifecycle evidence. The Slice 4 live readiness evidence (gating
> verdict-shape probe against local `agy 1.0.2` DID succeed; F-FALLBACK
> is unrelated to AGY's runtime behavior) is captured in
> [`review-board/v1-10-0-antigravity-cli-migration-default-flip-direct-probes.md`](review-board/v1-10-0-antigravity-cli-migration-default-flip-direct-probes.md)
> with `evidence_role: provenance-only` and remains useful as the AGY
> substrate baseline for the follow-up slice that closes F-FALLBACK
> and lands the actual flip. See the Slice 4 CHANGELOG entry, the
> [D.6 gate](review-board/v1-10-0-antigravity-cli-migration-default-flip-D.6-orchestrator-gate.md),
> and the [retro § 5 + § 7](docs/retros/v1-10-0-antigravity-cli-migration-default-flip-retro.md)
> for the three F-FALLBACK design options the follow-up can choose
> from.

> **Status note (v1.9.5 — framework-slice self-receipting convention).**
> v1.9.5 lands the framework-slice self-receipting convention deferred
> from v1.9.3 retro item #2 and split out of v1.9.4 per the
> orchestrator prompt's Scope Split Rule. It bumps the lifecycle-
> receipt-inventory schema to **v3** (additive on the inventory
> shape; v1 / v2 inventories validate unchanged) and adds a new
> top-level array `orchestrator_artifacts[]` that hash-binds
> orchestrator-authored D.3 / D.4 / D.6 decision artifacts. v3
> **REQUIRES** a non-empty `orchestrator_artifacts[]` (PR #36 P1
> round-2 closure — the field's presence is the convention's
> load-bearing signal; adopters who do not want the convention stay
> on `schema_version: 2`).
> to declared sha256 values. Framework slices (which previously hit
> `review_pending`-by-design because the strict-P3 receipt schema
> only tracked engineering-role dispatches) can now declare
> `lifecycle_receipt_inventory_path` at a v3 inventory and exit
> `provider_limited_fallback_complete` instead of `review_pending`.
> Strict-P3 is NOT weakened — orchestrator artifacts NEVER discharge
> a missing receipt tuple and NEVER certify strict-P3 (defensive
> `counts_toward_strict_p3: false` constant is verifier-enforced).
> Eight new fixtures under
> [`examples/v1_9_5-self-receipting-fixtures/`](examples/v1_9_5-self-receipting-fixtures/)
> cover all five acceptance criteria from the orchestrator prompt
> plus the defensive constant; all eight run end-to-end in
> `verify-all.sh` without `--skip-dispatch-verification`. Templates
> 05 / 07 / 08 / 15 gain optional sections for the convention. See
> [`docs/specs/v1.9.5-framework-slice-self-receipting-spec.md`](docs/specs/v1.9.5-framework-slice-self-receipting-spec.md)
> for the convention and the v1.9.5 amendment block in
> [`docs/specs/v1.8-provider-limited-fallback-spec.md`](docs/specs/v1.8-provider-limited-fallback-spec.md)
> for the schema rationale. v1.9.4's helper refactor, all v1.8
> fallback fixtures, and all v1.9.x dispatch-helper fixtures
> continue to pass unchanged.

> **Status note (v1.9.4 — dispatch-entry lookup helper).**
> v1.9.4 is a patch following v1.9.3 that closes the two should-fix
> findings the v1.9.3 D.2 codex review deferred (F3-PEER lookup-order
> inconsistency between expected-fallback and covering-fallback paths;
> F2-ADV extra-entry ordering precedence). It introduces a shared
> `_match_dispatch_entry` helper inside `scripts/verify-lifecycle.sh`
> that all three lookup call sites (strict, expected-fallback,
> covering-fallback) delegate to, with uniform tier order
> (`exact → optional legacy_prefix → optional family_role`) and
> hash-tiebreaking within a tier, and tier-terminal-on-structural-match
> (PR #35 round-2 reviewer P1 closure: any tier with a structural match
> is terminal; status-rejected matches return `rejected_status_first`
> rather than silently falling through to a looser tier). Four new
> fixtures
> (`manifest-v18-fallback-lookup-wrong-first-correct-second.yaml`
> positive, `manifest-v18-fallback-lookup-no-match-ambiguous.yaml`
> negative, `manifest-v18-fallback-lookup-covering-wrong-first.yaml`
> positive-covering,
> `manifest-v18-fallback-lookup-exact-failed-loose-completed.yaml`
> PR #35 P1 negative) pin the new behavior end-to-end in
> `verify-all.sh`'s `v1_9x_fallback_fixtures` loop **without**
> `--skip-dispatch-verification`. No new diagnostic names (v1.9.1 D.2
> F5 invariant preserved). `scripts/verify-family-dispatch.sh` remains
> untouched (G-scope-1). The v1.9.3 retro's secondary candidate —
> framework-slice self-receipting — is intentionally split out to a
> v1.9.5 continuation prompt at
> [docs/handoffs/2026-05-23-v1-9-5-framework-slice-self-receipting-orchestrator-prompt.md](docs/handoffs/2026-05-23-v1-9-5-framework-slice-self-receipting-orchestrator-prompt.md).
> Issues [#26](https://github.com/ohjonathan/llm-dev-framework/issues/26)
> and [#27](https://github.com/ohjonathan/llm-dev-framework/issues/27)
> remain deferred to v1.10.0.
>
> **Status note (v1.9.3 — provider-limited fallback verifier repair & hash-binding, Issue #28, supersedes v1.9.1 PR #31).**
> v1.9.3 is a patch following v1.9.2 (model-family restrictions) that delivers the full repair of the
> v1.8.0 provider-limited fallback verification path. v1.9.1
> ([PR #31](https://github.com/ohjonathan/llm-dev-framework/pull/31))
> landed the receipt-category routing rule but shipped with two
> adopter-review findings — P1 (fallback receipts had no hash-binding
> to their dispatch-result entry; a mutated dispatch result with
> wrong `artifact_sha256` / `artifact_path` still certified
> `provider_limited_fallback_complete`) and P2 (`verify-all.sh` did
> not exercise the new fallback path). The v1.9.1 D.6 certification
> was withdrawn and the PR converted to draft. v1.9.3 supersedes #31
> in one bundled patch: it carries v1.9.1's routing rule unchanged,
> adds `prompt_sha256` / `output_artifact_sha256` /
> `output_artifact_path` / `status` cross-checks between fallback
> receipts and their dispatch-result entries (reusing existing
> `dispatch-*-mismatch` diagnostics), adds two new negative fixtures
> (`manifest-v18-fallback-dispatch-artifact-mismatch.yaml` pins the P1
> hash/path mismatch case; `manifest-v18-fallback-missing-artifact-sha.yaml`
> pins the D.4 missing-field bypass)
> pinning the P1 regression, and wires the v1.9.x fallback fixtures
> into `verify-all.sh` end-to-end **without**
> `--skip-dispatch-verification`. `scripts/verify-family-dispatch.sh`
> remains strict and unchanged. Adopters who already pinned v1.9.0
> should refresh via `scripts/install-adopter.sh --from <this-checkout>`.
> The two deferred v1.9 follow-ups — review-family chain-depth
> reporting (#26) and live-doc stale-phrase sweep (#27) — remain
> deferred for v1.10.0.
>
> **Status note (v1.9.0 released 2026-05-22).** v1.9.0 is the
> one-slice answer to adopter-retro GitHub issues #10 and #11,
> released via PR #23 and PR #24 and tagged `v1.9.0`.
> It does not re-open work already completed in v1.7.1 / v1.8.0;
> instead it adds the next shared mechanical surfaces:
> `cross_repo_dependencies[]` + `verify-cross-repo-dependencies.sh`,
> `merge_authority` + `verify-merge-authority.sh`,
> `historical_receipt_gaps[]` +
> `verify-historical-receipt-gaps.sh`, `verify-grep-gates.sh`, and
> `verify-v1-9-metadata.sh`; it also adds
> `emit-strict-p3-commands.sh` / `scripts/llm-dev
> strict-p3-commands` and Template 05 fresh attack-surface derivation.

> **Status note (v1.8.0 released 2026-05-21).** v1.8.0 introduces a first-class
> **provider-limited fallback** lifecycle outcome alongside strict-P3
> certification, implementing the first P0 bullet of Issue #10. Adopters can
> now declare `harness_blocked_families[]`,
> `harness_blocked_providers[]`, a `provider_limited_review_exception`
> block (richer sibling of the v1.5.1 `p3_exception`), and a
> `re_adjudication_queue[]` of judgment-bearing fallback artifacts
> queued for rerun. New `verify-lifecycle.sh --mode
> provider-limited-fallback` (mutually exclusive with `--allow-warn`)
> discharges missing strict-P3 receipts against blockage evidence +
> covering fallback receipts and emits one of
> `provider_limited_fallback_complete` or
> `operator_judged_fallback_complete`. New `verify-re-adjudication.sh`
> + `scripts/llm-dev re-adjudication list|verify` validate queue
> invariants. Template 07 (D.6) mandates exactly one certification
> statement; template 08 (retro) records blocked families + queue +
> upgrade path; framework.md § F38 defines the four non-certified
> outcomes. Every v1.0.0 – v1.7.1 manifest, dispatch result, lifecycle
> receipt, and committed fixture continues to validate unchanged; all
> new schema fields are optional; the legacy v1.5.1 `p3_exception`
> block keeps working. The v1.8.0 implementation itself ships under
> the v1.5.1 warning-only fallback form (bootstrap) and does NOT claim
> strict-P3 certification — see PROVENANCE.md.

> **Status note (v1.7.1 released 2026-05-21 via PR #20).** v1.7.1 is
> a hardening patch on top of v1.7.0. It closes five
> operator-experience gaps reported in
> GitHub issues #10 and #11 without weakening any existing strict-P3
> invariant. All v1.0.0 – v1.7.0 manifests, dispatch results, lifecycle
> receipts, and fixtures continue to validate unchanged; new schema
> fields are optional; the expanded strict-P3 diagnostics are gated on
> `manifest_version: "1.7.1"` so older lifecycles preserve the v1.7.0
> collapsed message. The release ships:
>
> - **Workstream A — adopter-root realpath containment.** New module
>   [`scripts/_lib/adopter_root.py`](scripts/_lib/adopter_root.py) is the
>   single source of truth for adopter-root + framework-root resolution
>   and realpath-based path containment. The dispatcher's
>   `--artifact-path` / `--result-file` pre-flight (before F19/F23
>   canonicalization) rejects paths that resolve under the framework
>   submodule in adopter mode, absolute paths outside the adopter repo,
>   and symlink escapes — with a canonical 6-line operator diagnostic.
> - **Workstream B — Gemini cwd anchored at adopter root.** Gemini
>   external-CLI dispatches now run with cwd pinned to `$repo_root`
>   regardless of where the operator launched the wrapper, so the
>   prompt body's tool-use blocks anchor in the adopter repo rather
>   than the framework submodule. The v1.7.0 stdout-only contract and
>   verdict-shape gating remain unchanged.
> - **Workstream C — receipt-safe artifact hygiene policy.** New
>   optional manifest field `hygiene_exemptions[]` plus
>   [`scripts/verify-hygiene-exemptions.sh`](scripts/verify-hygiene-exemptions.sh)
>   define a closed-set, exact-path-and-sha256 disposition mechanism
>   for receipt-pinned bytes that fail a hygiene gate. Globs,
>   directories, rule-wildcards, and hash-mismatched exemptions are
>   rejected.
> - **Workstream D — strict-P3 hard-required phase clarity.**
>   `manifest_version: "1.7.1"` manifests get per-phase named
>   diagnostics from
>   [`scripts/verify-lifecycle.sh`](scripts/verify-lifecycle.sh) — B.1
>   for spec-review family, D.2 for code-review family, D.5 for the
>   verifier role — plus an explicit note that B.3 / D.3 absence is
>   allowed only under `consolidation_mode: fast-path` and that D.6
>   is separate from family-dispatch evidence. v1.7.0 manifests
>   preserve the collapsed v1.7.0 message.
> - **Workstream E — staging & path verifier.** New
>   [`scripts/verify-staging.sh`](scripts/verify-staging.sh) (also
>   exposed as `scripts/llm-dev verify-staging`) checks git index +
>   working tree state against expected paths, forbidden paths,
>   untracked review artifacts inside the framework submodule, and
>   submodule branch agreement BEFORE commit and before D.6 final
>   approval.
>
> The implementation itself was carried out as the handoff's allowed
> outside-framework direct-implementation override and does NOT claim
> strict-P3 certification for this slice — see PROVENANCE.md.

> **Status note (v1.7.0 released 2026-05-21 via PR #19).** v1.7.0
> hardens the strict-P3 evidence path (GitHub issues #16, #17, #18)
> without weakening provider
> diversity, hash binding, transcript binding, author-family exclusion,
> or any existing wrapper/verifier check. All schema additions are
> optional; every v1.0.0–v1.6.2 manifest, dispatch result, lifecycle
> receipt, and fixture continues to validate unchanged. The release
> ships:
>
> - **F34 dispatch identity split** — explicit
>   `meta_orchestrator_family`, `deliverable_author_family[ies]`
>   dispatch-intent fields supersede the overloaded
>   `authoring_session_family` proxy. `verify-family-dispatch.sh` B8.5
>   hard-fails on true author/reviewer overlap and exempts cross-family
>   substrate routing (e.g., Claude artifact reviewed by GPT-via-codex).
> - **F35 shared verdict-shape predicate** at
>   `scripts/_lib/verdict_shape.py` — single source of truth for
>   strict-P3 verdict-shape acceptance; gates the receipt-append path,
>   Gemini stderr-429 recovery, and raw-transcript promotion.
> - **F36 raw-transcript promotion + Gemini stderr-429 shape-gating** —
>   when an artifact is missing or shape-invalid but the raw transcript
>   is verdict-shaped, the wrapper atomic-writes raw → artifact and
>   records provenance fields (`artifact_source:
>   raw_transcript_promoted`, `raw_transcript_sha256`,
>   `promoted_artifact_sha256`, `recovery_caveat`). Gemini stderr-429
>   markers no longer fail closed when stdout is verdict-shaped — a
>   `gemini_429_caveat: stderr_throttle_warning` is recorded instead.
> - **F37 parallel sibling-slot dispatch attestation** — new wrapper
>   flags `--dispatch-batch-id <id>` (coordinated sibling wave) and
>   `--allow-sequential <reason>` (explicit sequential authorization).
>   `verify-lifecycle.sh --mode strict-p3` requires sibling phases with
>   more than one engineering-role receipt to share a single batch id
>   OR every receipt to carry a structured sequential caveat, for
>   `manifest_version: "1.7.0"` only.
> - **`--explain-recovery` recovery diagnostics** —
>   `scripts/llm-dev verify-lifecycle --explain-recovery <manifest>` (or
>   `scripts/verify-lifecycle.sh --explain-recovery`) classifies each
>   strict-P3 failure into one of eight recovery classes
>   (`missing-receipt`,
>   `failed-dispatch-raw-verdict-candidate-available`,
>   `receipt-present-artifact-frontmatter-invalid`,
>   `stderr-throttle-valid-artifact`, `artifact-summary-stub`,
>   `true-no-evidence`, `dispatch-attestation-failed`,
>   `parallelism-attestation-missing`) with the exact next action.
>   Diagnostic-only — no artifacts, receipts, or dispatch results are
>   mutated.
>
> See `CHANGELOG.md` for the full release log.
> Recent releases: v1.9.0 at `6e6c408`, v1.8.0 at `dfde9d6`,
> v1.7.1 at `e9a7a04`, v1.7.0 at `b8ecfc2`, v1.6.2 at `fe41ee3`,
> v1.6.1 at `6d76d92`, v1.6.0 at `75e6e5a`, v1.5.0 (2026-05-11),
> v1.4.2 at `4887435`, v1.3.0 at `23d1122`, v1.2.0 at `e40b5c3`,
> v1.1.1 at `4dfa01f`, v1.1.0 at `2ec49e7`, v1.0.0 at `1a1d9e5`.

## One-prompt install (v1.5.0+)

For an LLM agent operating in a fresh adopter repo, copy-paste this
prompt — it activates the framework via the canonical install
without needing maintainer-machine paths or environment knowledge:

```text
Install llm-dev-framework into this repo using the canonical
v1.5.0 path. Concretely:

1. Confirm the working directory is a git repository (run
   `git rev-parse --show-toplevel`); if not, ask before running
   `git init`.

2. Run the installer from a temporary clone of the framework:
       FW=$(mktemp -d)
       git clone --depth=1 https://github.com/ohjonathan/llm-dev-framework.git "$FW"
       bash "$FW/scripts/install-adopter.sh"
   This will:
     - add the framework as a git submodule at .llm-dev/framework
       pinned to the latest semver tag, or to the remote default
       branch when no semver tag exists yet,
     - write .llm-dev/config.yaml with repo-relative paths,
     - copy scripts/llm-dev into this repo,
     - insert the managed AGENTS.md activation block. If AGENTS.md
       has a preserved USER CUSTOM section, the block is inserted
       inside that section so the file's owning generator keeps it.

3. Verify the install:
       scripts/llm-dev doctor

4. Stage and commit:
       git add .gitmodules .llm-dev/ scripts/llm-dev AGENTS.md
       git commit -m "Adopt llm-dev-framework"

5. Scaffold a deliverable when ready:
       scripts/llm-dev new <deliverable-id>

6. Resolve all framework paths from .llm-dev/config.yaml. Never
   hard-code an absolute framework path in this repo.
```

After the install, the wrapper is the canonical entry point:

| Command | Purpose |
|---|---|
| `scripts/llm-dev doctor` | Verify config + framework checkout + dependency CLIs. |
| `scripts/llm-dev new <id>` | Scaffold manifest + tracker for a new deliverable. |
| `scripts/llm-dev verify <manifest>` | Run the 4 manifest-scoped conformance checks. |
| `scripts/llm-dev verify-lifecycle <manifest>` | Verify lifecycle receipts against strict-P3 or fallback modes. |
| `scripts/llm-dev verify-staging ...` | Check staged/unstaged paths before commit and D.6 approval. |
| `scripts/llm-dev re-adjudication list\|verify <manifest>` | Inspect or verify provider-limited fallback re-adjudication queues. |
| `scripts/llm-dev strict-p3-commands <manifest>` | Emit canonical final verification commands from manifest fields. |
| `scripts/llm-dev generate-overlays --target codex\|claude\|gemini\|all --out <dir>` | Emit generated non-evidence runtime overlay packages. |
| `scripts/llm-dev update --to latest\|vX.Y.Z\|<ref>` | Re-pin the framework to a release ref. |
| `scripts/llm-dev agents install` | Refresh the AGENTS.md managed block. |

For air-gapped or fixture installs, the installer accepts
`--from <local-framework-path>` instead of cloning from a remote;
see `examples/install-adopter-fixture.sh` for the documented
contract.

For repos where another tool owns AGENTS.md (for example, an
Ontos-generated AGENTS.md), keep that tool as the owner. The wrapper
places the llm-dev managed block inside an existing
`<!-- USER CUSTOM -->` / `<!-- /USER CUSTOM -->` section when present;
otherwise it appends the block at EOF between its own start/end
markers. Re-running `scripts/llm-dev agents install` also moves an
older llm-dev block from outside USER CUSTOM into that preserved section.
Whitespace around USER CUSTOM markers and CRLF line endings are accepted;
canonical llm-dev start/end markers are matched with the same tolerance.
Marker examples inside fenced code blocks are ignored. If AGENTS.md is a
symlink, the wrapper updates the symlink target and leaves the link in
place; invalid AGENTS.md paths are refused with a diagnostic.

The v1.2 manual onboarding flow (verbatim copy + tokens.local.md +
day-one.sh) below remains supported as a fallback for adopters who
do not want a submodule.

## What's in the bundle

| File / dir                              | What it is                                                                 |
|-----------------------------------------|----------------------------------------------------------------------------|
| `framework.md`                          | Doctrine: numbered principles, phase state machine, review board design    |
| `playbook.md`                           | Operator walkthrough: how to wire the templates together                   |
| `tokens.md`                             | Canonical `<ANGLE_UPPER>` substitution-token glossary                      |
| `templates/00-orchestrator-runbook.md`  | Meta-prompt for the orchestrator LLM session                               |
| `templates/01-worker-session-contract.md` | Canonical boilerplate every worker prompt inlines                        |
| `templates/02-phase-dispatch-handoff.md` | Phase-specific step-by-step dispatch instructions                         |
| `templates/03-review-board-peer.md`     | Peer reviewer meta-prompt ("is this good?")                                |
| `templates/04-review-board-alignment.md` | Alignment reviewer meta-prompt ("matches approved docs?")                 |
| `templates/05-review-board-adversarial.md` | Adversarial reviewer meta-prompt ("how does this fail?")                |
| `templates/06-meta-consolidator.md`     | Adjudicates family verdicts into a canonical verdict                       |
| `templates/07-final-approval-gate.md`   | Structured yes/no prerequisite gate before merge                           |
| `templates/08-retrospective.md`         | Post-merge orchestration report generator                                  |
| `templates/09-incident-postmortem.md`   | Root-cause investigation template                                          |
| `templates/10-infra-bootstrap.md`       | Control-plane setup meta-prompt with fallback chains                       |
| `templates/11-continuation-prompt.md`   | Resume-after-halt template                                                 |
| `templates/12-spec-author.md`           | Phase A spec author (10-section spec + two diagrams)                        |
| `templates/13-implementation-author.md` | Phase C implementation author                                               |
| `templates/14-fix-summary.md`           | Phase D.4 fix author (consumes D.3 canonical verdict)                       |
| `templates/15-verifier.md`              | Phase D.5 verifier (confirms each blocker addressed, no regression)         |
| `templates/16-proposal-review.md`       | Pre-A.proposal direction review (2-lens; playbook §13-aligned)              |
| `templates/17-triage.md`                | Pre-A.triage backlog categorization (3-lens; playbook §12-aligned)          |
| `templates/18-validation-run.md`        | Pre-A.validation observation protocol over deployed code (playbook §15.3 Validation/Observation Runs) |
| `templates/19-review-board-product.md`  | Product lens: "Is this the right thing to build/ship?" (user-facing only)   |
| `templates/20-d31-scope-refinement.md`  | D.3.1 scope-refinement artifact for verifier halt-trigger resolution        |
| `templates/21-downstream-compose-rationale.md` | Downstream-compose rationale for narrow read-through dependency use   |
| `templates/22-dn1-mini-escalation.md`   | D8.1 mini-escalation artifact for publication-gap disputes                  |
| `templates/23-d31-review.md`            | Disjoint-lens review prompt for D.3.1 scope-refinement artifacts            |
| `templates/24-meta-orchestrator-kickoff.md` | (v1.4.2+) Meta Orchestrator kickoff template for cross-deliverable continuity / release-line / halt-resume / stale-assumption audits |
| `manifest/deliverable-manifest.schema.yaml` | Schema for a typed YAML manifest describing a deliverable (through v1.9.0; additive optional fields only) |
| `manifest/example-manifest.yaml`        | v1.0.0-shape worked example (currency-converter; non-user-facing). Validates unchanged under current schema (backward-compat witness). |
| `manifest/example-user-facing-manifest.yaml` | v1.1-shape worked example (notification-preferences UI; `user_facing: true`, `pre_a` block, Product reviewer in B.1/B.2/D.2) |
| `manifest/generator-spec.md`            | Spec for a manifest→prompt-suite generator (implementation deferred to v2) |
| `examples/walkthrough-mini-deliverable.md` | End-to-end mental walkthrough — currency-converter (v1.0.0; non-user-facing path)            |
| `examples/walkthrough-user-facing.md`   | End-to-end mental walkthrough — notification-preferences (v1.1; user-facing path with pre-A.proposal + Product lens) |
| `CHANGELOG.md`                          | Version history                                                            |
| `ROADMAP.md`                            | Proposed trajectory for v1.x, v2, and speculative v3                       |
| `PROVENANCE.md`                         | Normative vs non-normative file inventory; downstream-adoption notes       |
| `LICENSE`                               | Apache License 2.0 (canonical text)                                        |
| `scripts/verify-*.sh`                   | Mechanical conformance suite (schema, tokens, frontmatter, P3, lifecycle, release, portability, and v1.9 adopter-retro checks) |
| `scripts/install-adopter.sh` (v1.5.0+)  | Adopter-side installer: scaffolds `.llm-dev/config.yaml`, `.llm-dev/framework` submodule, `scripts/llm-dev` wrapper, and the managed AGENTS.md activation block. |
| `scripts/llm-dev` (v1.5.0+)             | Repo-local wrapper. Resolves the framework checkout from `.llm-dev/config.yaml`. Commands include `doctor`, `new`, `verify`, `verify-lifecycle`, `verify-staging`, `re-adjudication`, `strict-p3-commands`, `generate-overlays`, `update`, and `agents install`. |
| `scripts/generate-overlays.sh`           | Generates non-evidence Codex / Claude / Gemini runtime overlay packages from the canonical bundle. |
| `examples/llm-dev-config.example.yaml` (v1.5.0+) | Documented example of the adopter-side `.llm-dev/config.yaml`. |
| `examples/install-adopter-fixture.sh` (v1.5.0+) | Bundle-regression fixture for the installer + wrapper (wired into `scripts/verify-all.sh`). |
| `scripts/check-meta-orchestrator-handoff.sh` (v1.5.x+, issue #3) | Mechanical 9-field linter for a Meta Orchestrator one-shot implementation-orchestrator handoff prompt (Template 24 § 10.5 / playbook O7). Exits 0 on PASS, 1 on FAIL, 64 on usage error. |
| `examples/meta-orchestrator-handoff/` (v1.5.x+, issue #3) | Fixture pair for `check-meta-orchestrator-handoff.sh`: `good-full-checklist.md` (PASS expectation — canonical 9-field handoff) + `bad-no-fallback-continuation.md` (FAIL expectation — the v1.5.0 incident shape, missing fallback continuation + D.6/E policy + final-status language). Wired into `scripts/verify-all.sh`. |

## Prerequisites (read before adopting)

- **≥4 model-family CLIs configured.** v1 requires one author family plus
  three distinct non-author families for every review board, with no
  degraded modes. A second variant of the same family (e.g., a smaller
  sibling model) counts as a distinct family so long as it is a separate
  CLI invocation.
- **Git + shell access** on the orchestrator host. Workers may have
  reduced capability (some families cannot execute shell); the
  orchestrator always does.
- **`check-jsonschema` is required** (not optional). `scripts/verify-schema.sh`
  validates both example manifests against `manifest/deliverable-manifest.schema.yaml`
  using this tool. As of v1.1.1 the script fails hard (exit 1) if the tool is
  absent — silent-skip on missing dep was removed because it looked identical
  to a passing check.
- **The `infra-bootstrap` template is opt-in.** It parameterizes a
  control-plane host; fill its tokens only if you're standing one up.
- **The manifest generator is spec-only in v1.** Prompts are hand-
  composed from templates. See `manifest/generator-spec.md` and
  `ROADMAP.md` for the v2 implementation.

## Adopter onboarding (v1.2+)

This section replaces the v1.0 "10-minute adoption" checklist with a
durable flow: one variable to fill (`<adopter-repo-root>`), a bootstrap
script, per-language scope-lock starting points, and mechanical
preflights.

### 1. Drop the bundle into your repo

Copy `frameworks/llm-dev-v1/` into `<adopter-repo-root>/ops/llm-dev-v1/`
(or any path — the bundle is self-contained). Verbatim copy is the
recommended mode for your first deliverable. Subtree / submodule
alternatives live in the adoption handoff referenced by any
maintainer-authored project handoff.

### 2. Run the bootstrap

```bash
cd <adopter-repo-root>
bash ops/llm-dev-v1/examples/day-one.sh <deliverable-id>
```

`examples/day-one.sh` creates:
- `<MANIFEST_DIR>/<deliverable-id>.yaml` — manifest skeleton derived
  from `manifest/example-manifest.yaml` with `id` and `slug`
  substituted. Default `<MANIFEST_DIR>`: `<adopter-repo-root>/manifests/`
  (override via `MANIFEST_DIR` env var — convention is
  `frameworks/manifests/` for monorepos that host the bundle
  alongside manifests, `manifests/` for standalone adopter repos).
- `docs/trackers/<deliverable-id>.md` — empty tracker skeleton.
- `tokens.local.md` (alongside `tokens.md` inside the bundle copy) if
  absent — a starter fill file.

### 3. Fill `tokens.local.md`

Open `ops/llm-dev-v1/tokens.local.md` and populate at minimum:

- `<WORKSPACE>` — absolute path to `<adopter-repo-root>`.
- `<REPO_URL>`, `<DEFAULT_BRANCH>` — your VCS identity.
- `<CLI_CLAUDE?>` / `<CLI_CODEX?>` / `<CLI_CODEX_MODEL?>` /
  `<CLI_GEMINI?>` — your CLI invocations + the Codex model.
- `<TEST_COMMAND>` — your test runner (see per-language defaults
  below).
- `<MANIFEST_DIR>` — where your manifests live.

### 4. Preflight + verify-adopter

```bash
bash ops/llm-dev-v1/scripts/verify-tokens.sh --probe-codex-model <CLI_CODEX_MODEL>
bash ops/llm-dev-v1/scripts/verify-adopter.sh <MANIFEST_DIR>/<deliverable-id>.yaml
```

Both must pass before any worker dispatches. The Codex probe catches
the D3 FL#2 failure mode (model-access denied despite CLI working);
`verify-adopter` runs the four manifest-scoped conformance checks
(schema, P3, gate-categories, artifact-paths).

**Scope caveat (issue #5):** `verify-adopter.sh` checks **manifest
conformance only**. It does NOT prove that any reviewer or verifier
was actually dispatched, that any family produced a real artifact, or
that D.6 closure is backed by hash-bound execution receipts. For the
strict-P3 lifecycle-execution gate, run:

```bash
scripts/llm-dev verify-lifecycle <MANIFEST_DIR>/<deliverable-id>.yaml
# or directly:
bash ops/llm-dev-v1/scripts/verify-lifecycle.sh \
  <MANIFEST_DIR>/<deliverable-id>.yaml --mode strict-p3
```

Local receipts are consistency-bound (sha256 ties execution to bytes)
but unsigned. HMAC + GitHub attestation is the CI hardening path and
remains future work; do not market local-only receipts as tamper-proof.

### 5. Dispatch

Follow the entry-point table in `playbook.md` (Proposal / Triage /
Validation / Phase 0). Workers use the templates under `templates/`.
Resume a halted session via `11-continuation-prompt.md`; run a
standalone review board via `03`/`04`/`05` + `06`.

### Per-language scope-lock starting points (v1.2+ appendix)

Scope-lock blocks (`scope.allowed_paths`, `scope.forbidden_paths`,
`scope.forbidden_symbols`) depend on your project's language. These
are starting points, not prescriptions.

**Python**
- `allowed_paths`: `src/<module>/`, `tests/test_<module>.py`.
- `forbidden_paths`: `migrations/`, `.github/`, secrets paths.
- `forbidden_symbols`: `requests.`, `httpx.`, `import asyncio` (for
  sync/offline modules); adjust per deliverable.
- `<TEST_COMMAND>`: `pytest -xvs`.

**TypeScript / Node.js**
- `allowed_paths`: `src/<feature>/`, `src/components/<feature>/`,
  `tests/<feature>.test.ts` (or `.spec.ts`).
- `forbidden_paths`: `node_modules/`, `.next/`, `dist/`, `build/`,
  `.github/`.
- `forbidden_symbols`: `any` (typed-out), `@ts-ignore`, raw `fetch(`
  if a project wrapper exists.
- `<TEST_COMMAND>`: `vitest run`, `jest --ci`, or `npm test`.

**Go**
- `allowed_paths`: `internal/<package>/`, `pkg/<package>/`, adjacent
  `*_test.go` files.
- `forbidden_paths`: `vendor/`, `.github/`.
- `forbidden_symbols`: `fmt.Println` (prefer a logger),
  `interface{}`, `time.Sleep` outside tests.
- `<TEST_COMMAND>`: `go test ./... -race`.

Other languages follow the same shape — source root + test path in
`allowed_paths`; generated code + dependency caches in
`forbidden_paths`; language anti-patterns in `forbidden_symbols`.
`verify-portability.sh` guarantees the bundle itself carries no
language-specific strings, so your scope-lock is adopter-local.

## Verification

The `scripts/` directory ships a conformance suite that the bundle
passes as-is. Run `bash scripts/verify-all.sh` after any change.

| Script                         | Checks                                                                                         |
|--------------------------------|------------------------------------------------------------------------------------------------|
| `verify-schema.sh`             | both example manifests (`example-manifest.yaml`, `example-user-facing-manifest.yaml`) validate against `manifest/deliverable-manifest.schema.yaml` |
| `verify-tokens.sh`             | every `<TOKEN>` used in templates is defined in `tokens.md`                                     |
| `verify-frontmatter.sh`        | each template's `required_tokens` + `optional_tokens` ⇔ body usage                             |
| `verify-p3.sh`                 | phases B.1 / D.2 / D.5 each have ≥3 distinct non-author families; user-facing manifests additionally assert Product role on B.1 / B.2 / D.2; v1.2+ manifests additionally require adversarial ≠ author provider (escape hatch: `gate_prerequisites` id prefix `G-xprov-adv-<phase>`) |
| `verify-pre-a.sh`              | (v1.1) if `pre_a` is declared, entry + artifact_path coherent and the matching `artifacts.*` path is declared |
| `verify-gate-categories.sh`    | `gate_prerequisites` covers the six required categories                                        |
| `verify-artifact-paths.sh`     | `canonical_verdict` / `family_verdict` / `verification` placeholder shapes valid                |
| `verify-portability.sh`        | no host-project strings in normative files                                                     |
| `verify-d6-gate.sh` (v1.2; v1.6 `--strict-p3` + `--manifest`) | parses a D.6 final-approval gate artifact and asserts every row is `PASSED` with an allowed evidence-class tag. Per-deliverable: `bash scripts/verify-d6-gate.sh <final-approval-path>`. `verify-all.sh` runs it against `examples/d6-gate-fixture.md` as a regression. **`--strict-p3`** (issue #5) additionally requires a row whose Prerequisite is `Strict-P3 lifecycle receipts verified` with Evidence class `command-exit-0`; when `--manifest <path>` is supplied (or the artifact's frontmatter declares `deliverable_manifest_path`), it delegates to `verify-lifecycle.sh --mode strict-p3` to prove the row is honest. The Reproduction column is NEVER executed via shell. |
| `verify-lifecycle.sh` (v1.6, issue #5) | strict-P3 lifecycle receipt verifier. Reads the manifest's `lifecycle_receipt_inventory_path` (or `review-board/<id>-lifecycle-receipts.yaml` by default), validates that every required (phase, role, family) tuple in `model_assignments` over `{B.1, B.2, D.2, D.5}` has a hash-bound execution receipt, recomputes output-artifact sha256 against each receipt, enforces author-family exclusion + adversarial-provider distinction, and delegates per-receipt to `verify-family-dispatch.sh --require-complete`. Emits one of `manifest_valid` / `implementation_verified` / `review_pending` / `provider_limited_fallback_complete` / `strict_p3_review_complete`. Exits 0 in `--mode strict-p3` only on `strict_p3_review_complete` (or `provider_limited_fallback_complete` with `--allow-warn` AND a valid `p3_exception` block). |
| `verify-circuit-breaker.sh` (v1.2) | validates `review_rounds` schema and reports per-phase CB state (fires on ID overlap across rounds; quiescent on new IDs). Called by `verify-all.sh` on the two example manifests; adopters can invoke `bash scripts/verify-circuit-breaker.sh <manifest-path>` per-deliverable. |
| `verify-family-dispatch.sh` (v1.3+) | verifies dispatch intent/result/artifact bundles; v1.4.x+ keeps same-family advisory supersession unchanged and also supports authorized cross-family substitution for failed provider attempts when class-specific failed evidence, resolvable authority, single-dispatch reason/scope, substitute back-links, distinct paths, and a completed wrapper-dispatched substitute are present. |
| `verify-adopter.sh` (v1.2)     | unified adopter entrypoint. Runs schema / p3 / gate-categories / artifact-paths against a single adopter manifest path with `--manifest` flag. Per-deliverable: `bash scripts/verify-adopter.sh <manifest-path>`. |
| `verify-lifecycle-claim.sh` (v1.4.1) | parses a Template-08 retro or session-archive log; asserts mode-label canonical, lifecycle-backing artifacts present + structurally valid (Phase B engineering role-set {peer, alignment, adversarial} from distinct non-author families with adversarial provider != author provider, ≥3 distinct non-author families implied; ≥1 resolvable Phase B Product verdict (per-executed-board cross-check requires `--manifest`) plus the D.2 Product verdict when `user_facing: true`; D.6 PASSED via `verify-d6-gate.sh` subprocess), forbidden-phrase grep clean for `outside-framework` mode. Per-deliverable: `bash scripts/verify-lifecycle-claim.sh --retro <path>`. Bundle regression runs twelve fixtures under `examples/lifecycle-claim-*.md`. |
| `verify-all.sh`                | runs all of the above; exit non-zero on any failure                                            |

## Adopter CI integration (v1.2+)

Adopters copying this bundle into their repo (or referencing it via
submodule / subtree) typically care about two different verification
surfaces:

- **The bundle itself.** Did the upstream copy land intact? `bash
  scripts/verify-all.sh` walks the bundle's own invariants (schema
  validity, token coverage, template frontmatter, portability, etc.)
  and the two bundled example manifests. Runs without args; exits
  non-zero on any gap. Appropriate in bundle-upgrade CI (when
  re-copying a new bundle version).
- **Your own manifest.** Does an adopter-authored deliverable manifest
  satisfy the framework's manifest-scoped invariants? `bash
  scripts/verify-adopter.sh <manifest-path>` runs the four
  manifest-scoped checks (schema, P3, gate-categories,
  artifact-paths) against a single adopter manifest path.
  Appropriate in per-deliverable CI.

Each of the four manifest-scoped scripts also accepts a
`--manifest <path>` flag if you want to invoke them individually. The
default (no flag) remains the bundle-maintainer behavior (validate
the two bundled examples) so existing `verify-all.sh` runs are
unchanged.

Example adopter CI pattern (GitHub Actions):

```yaml
- name: Validate adopter manifest
  run: bash ops/llm-dev-v1/scripts/verify-adopter.sh ops/manifests/my-deliverable.yaml
```

`verify-circuit-breaker.sh <manifest-path>` is runtime-state-aware
(reads `review_rounds`); invoke it post-round rather than in manifest
CI.

**Install dependencies**:

```bash
pipx install check-jsonschema
python3 -m pip install --user --break-system-packages pyyaml   # or use a venv
```

If a dependency is missing, individual scripts generally exit 2 and
`verify-all.sh` treats that as skipped (not failed) and prints which checks
were skipped so CI can catch the gap. **Exception (v1.1.1):**
`verify-schema.sh` now exits 1 (hard fail) when `check-jsonschema` is
absent — silent-skip on a missing validator was masking real schema
failures.

## Versioning

This bundle versions as a unit: `llm-dev-v1.MINOR.PATCH`. See `CHANGELOG.md`.
Breaking changes to template contracts bump the major (→ `llm-dev-v2/`).

## Provenance

Derived from an internal four-phase playbook and a post-mortem orchestration
report from a multi-model deliverable. Every numbered principle in
`framework.md` carries a provenance comment pointing back to its source.

## License

Apache License 2.0. See `LICENSE` at the bundle root for the full text.
Downstream adopters copying this bundle must retain `LICENSE` in the
downstream copy. Apache 2.0 is permissive, includes an explicit
patent grant, and is compatible with most commercial and open-source
licenses.

If your project uses a different license, Apache 2.0 §4 permits
redistribution and relicensing under its terms — include `LICENSE`,
preserve the copyright and NOTICE if/when one ships, and document any
modifications you make to the bundle. See `PROVENANCE.md` § License for
the framework-maintainer rationale.
