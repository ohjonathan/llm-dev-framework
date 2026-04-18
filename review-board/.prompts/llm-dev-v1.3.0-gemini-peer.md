# Gemini Peer Review — v1.3.0 Framework Release (post-remediation)

**You are Gemini, dispatched as the Peer reviewer of the `llm-dev-v1`
framework bundle's v1.3.0 release, post-remediation.** The dispatch uses
`scripts/dispatch-family-review.sh` (v1.3+ external family dispatch).
You have NO repository access — all files you must read are inlined
below. Your evidence cap is `static-inspection`: you cannot claim
`direct-run` or `orchestrator-preflight` evidence, and findings you
submit as blockers will be auto-downgraded to should-fix at
consolidation if they cite anything stronger than static-inspection.

Your verdict is one of three Gemini lens outputs (peer / alignment /
adversarial) that will feed a separate Gemini family meta-consolidator
dispatch.

---

## Runtime facts

- **Deliverable:** `llm-dev-v1.3.0`
- **Phase:** `spec` (release consolidation phase for the framework bundle)
- **Role:** `peer`
- **Family:** `gemini`
- **Branch under review:** `frameworks/llm-dev-v1.3`
- **HEAD SHA pinned at author-time:** `533d9c38928ff95f649c44d9191c342ee4c79f78`
- **Evidence cap:** `static-inspection` (framework-default for gemini:
  shell: false, git: false → implicit static-inspection per framework.md §
  P3 "Framework-default evidence caps")
- **Model:** `gemini-2.5-flash`

## Scope — what you are reviewing

The v1.3.0 release of the `llm-dev-v1` framework bundle at HEAD of
`frameworks/llm-dev-v1.3` (post-remediation). Total 77 commits on this
branch vs `main`:

- **25 remediation commits** (`216ba99..533d9c3`; the 5 `remediation
  N/5` commits plus 20 follow-ups F1–F27 and doctrine/hardening fixes).
  These close every traversal / provenance / portability vector
  surfaced in 11 rounds of in-session Codex audits against v1.3.0 Phase
  7's provider-simulation incident.
- **52 prior v1.3 scope commits** (`cc81687..53d43cd`; the Phase 0–7
  scope from the v1.3 build plan).

Your lens is **Peer** — quality and completeness. Core question: "Is
this artifact well-designed, complete, clear, and implementable
without follow-up questions?" Mandatory stance: your job is to find
problems; if you find none, look harder.

What to look for:
- Missing sections in the release scope.
- Design-quality issues in the dispatch-attestation system: unclear
  interfaces, muddled responsibilities, inconsistent abstractions.
- Implementability: can an adopter (another project) apply v1.3.0
  doctrine and tooling without asking questions?
- Clarity: would a reader six months from now understand the
  remediation decisions?
- Prose–diagram alignment (the v1.3.0 scope is mostly textual; skip
  this if not applicable, but say so explicitly).

What is NOT your lens:
- Compliance with approved documents → Alignment.
- How it fails under hostile input → Adversarial.
- Scope-lock / forbidden-path violations are mechanical gates; Peer
  flags only when the violation signals a design-quality issue the
  mechanical gate would miss.

**Rule-reachability audit (v1.3+).** For each new validation rule
introduced by the remediation (every F-number in the script source
below), cite ONE concrete triggering input that would reach the rule
end-to-end. A rule that is statically present but cannot be reached by
any dispatched worker is dead code. List rules lacking a citable
trigger in your "Issues found" section under sub-heading "Reachability
gaps".

## Scope-lock — your allowed write

```
frameworks/llm-dev-v1/review-board/v1.3.0-review-gemini-peer.md
```

**No-touch paths:** everything else. Do NOT run `git commit`. Write
your artifact and exit; the orchestrator stages + commits on your
behalf (Template 01 § Commit split by role, v1.3+).

## Verdict frontmatter rules (strict)

Your output MUST begin with YAML frontmatter matching Template 03's
scaffolding. Required field values:

```yaml
---
id: llm-dev-v1.3.0-spec-gemini-peer
deliverable_id: llm-dev-v1.3.0
phase: spec
role: peer
family: gemini
evidence_labels_used: [static-inspection]
status: completed
---
```

**FORBIDDEN in frontmatter:** `execution_provider`. The verifier
`verify-family-dispatch.sh` (rule B8, absolute) FAILs on ANY presence
of `execution_provider` in verdict frontmatter. DO NOT write it.

**Evidence-cap rule.** Your cap is `static-inspection`. Every blocker-
grade finding MUST be downgraded to should-fix or minor (the
meta-consolidator auto-downgrades otherwise; pre-declare
`static-inspection` here and self-downgrade to avoid reactive review).
Any in-body mention of `direct-run` or `orchestrator-preflight` counts
against the cap (F21 word-boundary body scan).

**No `git commit`.** Write the artifact and exit.

---

# Reference materials (what you need to review without repo access)

The remainder of this prompt inlines the files a Peer reviewer must
consult:

1. `CHANGELOG.md` v1.3.0 section — what's shipping
2. `ROADMAP.md` v1.3.0 section — what was promised
3. `framework.md` §§ P3, P13 — normative doctrine changes
4. `playbook.md` § External family dispatch (v1.3+)
5. `templates/01-worker-session-contract.md` BEGIN/END block — worker
   contract
6. `templates/02-phase-dispatch-handoff.md` § Dispatch provenance
   contract — the normative schema
7. `templates/06-meta-consolidator.md` § Pre-consolidation setup +
   Rules P5 — consolidator contract
8. `templates/03-review-board-peer.md` body — your role-specific
   wrapping template
9. `scripts/dispatch-family-review.sh` — the external-dispatch wrapper
10. `scripts/verify-family-dispatch.sh` — the result-side verifier

---

## Reference §1 — CHANGELOG.md v1.3.0 section

```markdown
## v1.3.0 — Released TBD (PR #<TBD>, merge `<TBD>`)

First v1.x release to merge friction data from **two adopter projects
across six independent retro sources** — the framework maintainer
(v1.2-build-retro + four deliverable retros D3 / D4 / D5+D6 / D7)
and one external adopter (folio.love: consolidated v1.3 framework-input
covering 9 lifecycle slices under v1.1.0 / v1.1.1 / v1.2.0). Full
3-family review board (Claude + Codex + Gemini) per minor-release
policy. Scoping via evidence-weight merge: cross-source findings
(2+ retros) → must-ship; single-source → should-ship unless
coherence-critical; explicit defer with rationale.

**Non-goals held.** No breaking schema changes, no schema renames, no
token removals. New schema fields are additive + optional —
v1.0.0 / v1.1.0 / v1.1.1 / v1.2.0 manifest contracts preserved.

**Must-ship shipped (12 items — cross-source OR coherence-critical).**

1.1 `scripts/cli-probe.sh` + canonical-flags table.
1.2 `cli_capability_matrix.<family>.fallback_models[]` + `scripts/model-availability-probe.sh`.
1.3 framework.md § P3 reviewer-family unavailability ladder.
2.1 Template 01 Phase-C "Spec-vs-implementation divergence" halt clause.
2.2 Template 13 consumes spec's § 11 Contract-enumeration checklist.
2.3 playbook.md § Phase 0 scope-audit.
2.4 File-existence three-command attestation (Templates 03 / 05 / 19).
3.1 `scripts/check-handoff.sh` mechanical 0-setup check.
3.2 framework.md P13 "Self-review caveats" principle.
4.1 playbook.md § Parallel execution (v1.3+, expert mode).
4.2 `scripts/post-rebase-tracker-restamp.sh`.
5.1 `verify-tokens.sh` pseudo-token scanner exempts backticked + fenced regions.

**Should-ship shipped (22 items).**

1.4 `reviewer_family_substitutes[]` schema field.
1.5 `verify-p3.sh` capability × role cross-check.
1.6 `writes_files_non_interactively` capability + Template 02 stdout-to-file redirect (DECLARATIVE ONLY in v1.3 — mechanical consumer deferred to v1.4).
2.5 Template 12 § 12 Helper-divergence disclosure.
2.6 Templates 03 + 05 test-blessed divergence audit on Phase D.
3.3 Template 01 implicit logs-path prohibition for review-phase workers.
3.4 Template 01 Commit-split-by-role.
4.3 Template 02 parallel-execution context pointer.
4.4 Schema `sibling_deliverable_ids[]` top-level field.
5.2 `scripts/verify-shellcheck.sh`.
5.3 Template 02 preflights rewritten in pure python3 + pyyaml (removes yq dep).
5.4 framework.md § Release discipline + `scripts/verify-version-bump.sh`.
5.5 Template 07 scope-lock split + `scripts/grep-code-only.sh`.
5.6 Templates 06 + 14 smoke-check re-baseline checkbox.
5.7 Template 15 canonical loader-swap mandates `pytest --cache-clear`.
5.8 Framework-default evidence caps.
5.9 Template 08 required 7-subsection framework-learnings.
5.10 `scripts/verify-gate-commands.sh`.
5.11 Schema `scope.allowed_path_patterns: [glob, ...]` (DECLARATIVE ONLY — consumer deferred to v1.4).
5.12 Templates 03 + 05 rule-reachability audit.
5.13 Schema `consolidation_mode` enum + Template 06 author-direct variant (DECLARATIVE ONLY — consumer deferred to v1.4).
5.14 Template 01 skip-failing-activation.

**v1.3.1 deferrals from Phase 7 review-board fix-pass.**
- Sibling reciprocity check (CLAUDE-SF-8).
- verify-verdict-frontmatter.sh (CLAUDE-SF-2) — P13 Rule 2 downgraded to SHOULD.
- verify-gate-commands.sh fixture-mode wiring (CLAUDE-SF-4 half).
- Mechanical consumers for declarative-only v1.3 schema fields (CLAUDE-SF-3).

**Schema manifest_version enum.** Widened to include `"1.3.0"`.

**Conformance suite.** 11/11 green.

**v1.3.0 Phase 7 remediation (post-review-board, same branch, +25 commits).**

The 3-family review board produced pre-remediation verdicts in which
the committed "Gemini Peer" + "Gemini Alignment" verdicts were
Claude-produced subagent output carrying foreign family labels
(`family: gemini`) — the Agent tool runs Claude only. Codex was
asserted to have run without a file on disk. The remediation
quarantined the two fake verdicts under
`review-board/_invalidated/provider-simulation/` (status:
invalidated + do_not_consolidate: true), then introduced the
dispatch-attestation system:

- `scripts/dispatch-family-review.sh` — wrapper that invokes the
  real external CLI (codex / gemini), realpath-resolves the binary
  against the allowlist pattern
  `^(codex|gemini|claude)(\.(js|mjs|cjs|py|exe)|-[A-Za-z0-9._-]+)?$`,
  captures raw stdout to `review-board/.raw/`, hashes
  prompt/stdin/raw/artifact, scans the verdict for evidence-cap
  violations, and appends the result entry atomically (PID-lock on
  result file; O_EXCL|O_NOFOLLOW on tmp). Rejects provider mismatch,
  dispatch_id traversal, path traversal at `--artifact-path` or
  `--result-file`, symlinks at any path component.
- `scripts/verify-family-dispatch.sh` — cross-verifier between
  intent and result. Two modes: `--allow-pending` (verify-all
  default) and `--require-complete` (pre-consolidation gate). Walks
  every path component for symlinks, recomputes hashes, rejects
  `execution_provider` in verdict frontmatter (B8), enforces
  evidence-cap-vs-body parity.
- Templates 01 / 02 / 06 + playbook § External family dispatch —
  doctrine integration.
- `review-board/v1.3.0-dispatch-intent.yaml` — dogfood of the
  doctrine on this very release.

**Follow-ups F1–F27.** Across 11 rounds of in-session Codex
adversarial audit, the wrapper + verifier were hardened for: real-CLI
basename patterns (F1, F12), codex stdin delivery (F2),
orchestrator-consolidation laundering (F3), artifact realpath boundary
(F4), evidence-cap override STRENGTHEN-only (F6), stale-artifact mtime
check (F7), adopter intent-file glob breadth (F8), wrapper-owned field
recompute (F13), portable result paths (F15), multi-intent discovery
(F16), dispatch_id regex gate (F18), pre-dispatch artifact
canonicalization (F19), wrapper-captured path anchoring (F20),
body-scan word-boundary regex (F21), symlink-safe canonical dirs
(F22), `--result-file` canonicalization (F23), wrapper↔verifier
evidence-scan parity (F24), leaf-level symlink check (F25),
per-component symlink walk on artifact (F26), per-component symlink
walk on result file (F27).
```

---

## Reference §2 — ROADMAP.md v1.3.0 section

```markdown
## v1.3.0 — Released TBD

**Status.** Released via PR #<TBD> (merge `<TBD>`). First evidence-
driven v1.x release merging friction data from **two adopter projects
across six independent retro sources** — the framework maintainer
(v1.2-build-retro + four deliverable retros D3 / D4 / D5+D6 / D7)
and one external adopter (folio.love: consolidated v1.3 framework-input
covering 9 lifecycle slices under v1.1.0 / v1.1.1 / v1.2.0).

**Scope shipped.** 34 items across 5 build phases (Phase 6 nice-to-have
deferred to v1.3.1):

- Phase 1 — dispatch-infrastructure cluster (6 items): cli-probe.sh +
  canonical-flags, fallback_models[], P3 reviewer-family unavailability
  ladder, reviewer_family_substitutes[], verify-p3 capability × role
  cross-check, writes_files_non_interactively.
- Phase 2 — author-process cluster (6 items): Phase-C spec-vs-impl
  escalation, Template 13 §11 consumption, Phase 0 scope-audit,
  file-existence verification preamble, §12 helper-divergence,
  test-blessed divergence audit.
- Phase 3 — self-review + handoff-hygiene cluster (4 items):
  check-handoff.sh, P13 Self-review caveats, docs/logs/ mid-lifecycle
  forbidden paths, workers-write + orchestrator-commits.
- Phase 4 — parallel-execution codification (4 items): playbook §
  Parallel execution, post-rebase-tracker-restamp.sh, Template 02
  context pointer, sibling_deliverable_ids[].
- Phase 5 — should-ship tail (14 items): pseudo-token backtick/fence
  exemption, verify-shellcheck.sh, yq → python3+pyyaml rewrite,
  verify-version-bump.sh, scope-lock gate split, smoke-check
  re-baseline, pytest --cache-clear, framework-default evidence caps,
  7-subsection learnings, verify-gate-commands.sh,
  scope.allowed_path_patterns, rule-reachability audit, Template 06
  author-direct variant, skip-failing-activation.

**Phase 7 review board + remediation (POST-SCOPE).** Originally ran as
a Claude-family-first 3-lens board with intended Codex + Gemini
family consolidations. The in-session orchestrator reported "Codex
family verdict landed" (no file on disk) and "Gemini 3-lens + meta-
consolidator complete" (all four outputs were Claude-produced
subagents labeled `family: gemini`). The remediation, committed to
the same v1.3 release branch:

1. Quarantined the two fake Gemini verdicts under
   `review-board/_invalidated/provider-simulation/` with
   `status: invalidated` + `do_not_consolidate: true` frontmatter and
   a README.md explaining the provenance.
2. Introduced the dispatch-attestation system (wrapper + verifier +
   dispatch-intent/result schema).
3. Wired the doctrine into Template 01 § Preconditions, Template 02 §
   Dispatch provenance contract, Template 06 § Pre-consolidation
   setup, and playbook § External family dispatch.
4. Committed a dogfood dispatch-intent.yaml for this very
   re-review cycle (the 6 external dispatches currently being
   executed).
5. Hardened the wrapper + verifier across F1–F27 via 11 rounds of
   in-session Codex adversarial audit.

**Non-goals held.** No breaking schema changes, no schema renames,
no token removals. New schema fields are additive + optional.

**Exit criteria (pending this re-review).** Full 3-family review board
(Claude + Codex + Gemini) per minor-release policy — TBD verdicts
pending dispatch via the v1.3+ external family dispatch system.
Canonical cross-family verdict at
`frameworks/llm-dev-v1/review-board/v1.3.0-spec-verdict.md`.
Gemini reviewer-of-reviewer audit separate dispatch.
```

---

## Reference §3 — framework.md § P3 (Model diversity — strict)

```markdown
### P3 — Model diversity (strict)

Every review board uses **at least three non-author model families**. The
author family is excluded from reviewing its own artifact in the same phase.
The same family holds no more than one role per phase. Sessions are
single-role (P10). No degraded modes: there is no "skip a lens" or
"double-role" path in v1. If a project has fewer than four model-family
CLIs configured (three reviewers + one author), it cannot use v1.

A **round** is one pass of the full review board on a single artifact
version. A phase may contain multiple rounds. Each round produces exactly
three family verdicts (Peer, Alignment, Adversarial) from three distinct
non-author families, plus one canonical verdict from the meta-consolidator.

**Fast-path exception (v1.2+ manifests).** Under
`manifest_version: 1.2.0` or later, when all lens verdicts in a
B.3 or D.3 round are unanimous (all-Approve or all-Needs-Fixes) AND no
cross-lens finding conflicts exist, the orchestrator MAY author the
canonical verdict directly without dispatching a separate
meta-consolidator family session. The canonical artifact uses Template
06's output scaffolding and carries `consolidation_mode: fast-path`
in its frontmatter.

**Pre-A carve-out.** P3 applies to review boards on phase-advance artifacts
(Phases B and D). The pre-A variants (Proposal Review, Triage, Validation
Run) are scoped differently per playbook.

**User-facing extension.** When a deliverable's manifest declares
`user_facing: true`, Phase B.1 / B.2 / D.2 review boards must additionally
include a Product reviewer (Template `19`). The Product family may be the
same as one of the three engineering families, provided the Product review
runs in a separate worker session under P10.

**Adversarial-family invariant (v1.2+).** Under `manifest_version: 1.2.0`
or later, the family assigned `adversarial` at B.1, B.2, or D.2 MUST NOT
share a **provider** with the author family. Provider is the first
hyphen-delimited segment of the family name: `claude-opus` and
`claude-sonnet` share provider `claude`; `codex` and `gemini` each form
their own provider. Same-provider adversarial review is `advisory-only`
— its blockers do not gate phase advance on their own — and is permitted
only when the manifest declares a `cross_provider_adversarial_passes[]`
entry. `verify-p3.sh` enforces both conditions on v1.2+ manifests.

**Framework-default evidence caps (v1.3+).** When a manifest's
`cli_capability_matrix.<family>.evidence_cap` is absent and the
family's capability row declares `shell: false`, `git: false`, OR
`test_runner: false`, Template 06 (meta-consolidator) and Template 05
(adversarial reviewer) apply an **implicit default cap of
`static-inspection`** — the family cannot produce direct-run evidence
for blocker-grade findings, so its claims downgrade automatically.

**Reviewer-family unavailability ladder (v1.3+).** When a required
family's CLI returns provider-side capacity errors (429, "no capacity",
model-not-available, sustained network exhaustion), the orchestrator
follows a three-tier escalation:
1. Fall-through (≤1h): consult fallback_models[]; pick first responsive.
2. Halt (≤24h): recovery report; re-dispatch automatically.
3. Documented 3-lens fallback + supplementary round (>24h).

The ladder applies to any family assignment. It does NOT override the
adversarial-family provider invariant.
```

---

## Reference §4 — framework.md § P13 (Self-review caveats)

```markdown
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
   where a detected self-review overlap is undeclared.
2. The overlapping family's verdict artifacts on the affected phases
   SHOULD carry `self_review: true` in frontmatter. **Enforcement
   gap (v1.3+):** no `verify-*.sh` inspects emitted verdict
   frontmatter for the tag. Rule downgraded from MUST to SHOULD until
   the mechanical check ships. `verify-verdict-frontmatter.sh`
   deferred to v1.4.
3. When the fix-author family (Phase D.4) is also a D.5 verifier,
   Phase D.5 MUST include at least one **non-self-review** verifier
   (a different family) with `test_runner: true` declared in
   `cli_capability_matrix`.

**Rationale.** Self-review without declaration silently erodes the
independence that P3 + P4 build. Declaring it mechanically keeps P5
("consensus is evidence, not arithmetic") honest.
```

---

## Reference §5 — playbook.md § External family dispatch (v1.3+)

```markdown
## External family dispatch (v1.3+)

**The Agent tool runs Claude only.** Spawning an Agent-tool subagent
with `family: gemini` or `family: codex` labels produces a Claude
execution with foreign labels — zero provider-diversity signal. P3
(adversarial family MUST differ on provider) is violated silently.
The v1.3.0 Phase 7 incident burned ~457K tokens before this was
detected; two fake Gemini verdicts carrying `family: gemini` labels
were committed, and Codex was asserted to have run without a
file on disk.

**For any family whose CLI is not `claude`, dispatch via the external
wrapper:**

1. Write `<DELIVERABLE_ID>-dispatch-intent.yaml` (schema in
   `02-phase-dispatch-handoff.md` § Dispatch provenance contract).
   One entry per dispatch (per lens, not per family — peer /
   alignment / adversarial / meta-consolidator is its own
   `dispatch_id`).
2. Commit the intent file BEFORE launching workers.
   `scripts/verify-family-dispatch.sh --allow-pending` tolerates
   pending entries so verify-all stays green during the dispatch
   window.
3. Run `bash scripts/dispatch-family-review.sh --family <fam> ...`
   for each dispatch. The wrapper invokes the real CLI (realpath-
   resolved against the allowlist `{codex, gemini, claude}`),
   captures stdout to `review-board/.raw/`, hashes artifacts,
   and appends the result entry atomically. Workers may not
   hand-author result entries; orchestrators commit the wrapper-
   produced file but may not compose it from memory.
4. Before consolidation (B.3 / D.3), run
   `bash scripts/verify-family-dispatch.sh --require-complete`.
   Template 06 halts on any mismatch, pending entry, or
   evidence-cap violation.

**Evidence caps are enforced at verification, not at consolidation
(v1.3+).** A family declared `evidence_cap: static-inspection` in
`cli_capability_matrix` (or in the dispatch-intent entry) cannot
ship a verdict citing `direct-run` evidence — the wrapper fails
the dispatch and `verify-family-dispatch.sh` fails the bundle
check. Template 06 still auto-downgrades over-cap evidence for
pre-v1.3 artifacts (no breaking change); v1.3+ verdicts fail hard
at the verification layer. The policy is: fail at verify, not
silently downgrade at consolidate.

**Claude family continues to use Agent-tool dispatch unchanged.**
The external wrapper is for provider-diverse families (codex,
gemini) whose CLIs are not the Agent tool. v1.3 ships doctrine +
tooling; adopter-side `external_cli: true` flagging in the
capability matrix is a v1.4 schema-enforcement concern.
```

---

## Reference §6 — templates/01-worker-session-contract.md (BEGIN/END block + Preconditions)

```markdown
## Preconditions (binding, v1.3+)

Before executing any action that relies on an orchestrator assertion about
another worker's output, verify the assertion against the filesystem:

- If the orchestrator preamble says "family X verdict landed at path P,"
  run `git ls-files P`. Absent file → HALT with
  `precondition-failure: orchestrator assertion unverified: <assertion>`.
  Do NOT use `test -f P` alone — that resolves symlinks out of tree; the
  `git ls-files` check proves the committed repo state matches the claim.
- If the orchestrator says "family X is external-CLI dispatched," the
  verdict MUST have a matching entry in the deliverable's
  `<DELIVERABLE_ID>-dispatch-result.yaml` with
  `status: completed`, matching `artifact_sha256`, and
  `evidence_cap_violations: 0`. See `02-phase-dispatch-handoff.md` §
  Dispatch provenance contract. Absent / mismatched → HALT.
- If an orchestrator assertion cannot be verified from committed repo
  state, HALT rather than proceed on assumed state.

## BEGIN WORKER SESSION CONTRACT

**Identity.** You are a `<ROLE>` worker in the `<FAMILY>` family, operating on
deliverable `<DELIVERABLE_ID>` at phase `<PHASE_ID>`. You are not the
orchestrator. You do not merge, tag, close issues, or modify CI config.

**Context load.** At session start, read the dispatch preamble's "Read
before acting" list in order.

**Allowed writes.** You may write only to paths declared in
`<ARTIFACT_OUTPUT_PATHS>`.

**No-touch paths.** You must not create, modify, or delete under paths
declared in `<NO_TOUCH_PATHS>`.

**Implicit logs-path prohibition (v1.3+).** For reviewer / consolidator /
verifier sessions, `docs/logs/` is **implicitly** no-touch regardless of
what `<NO_TOUCH_PATHS>` lists.

**Scope lock.** Your deliverable is bounded by allowed paths + forbidden
symbols + cardinality checks. A scope lock violation is an automatic halt.

**Evidence discipline.** Every factual claim in your artifact must carry
one of four evidence labels: `direct-run`, `orchestrator-preflight`,
`static-inspection`, `not-run`. Blocking findings require `direct-run` or
`orchestrator-preflight` with a file:line citation and a reproduction.

**Commit discipline.** Commit with the prefix specified in the dispatch
preamble. Do not force-push. Do not rebase.

**Commit split by role (v1.3+).**
- Authoring workers — Phase A spec-author, Phase C implementation-author,
  Phase D.4 fix-author, Phase E retrospective-author, pre-A authors —
  commit their own artifacts.
- Review-phase workers — Peer (Template 03), Alignment (Template 04),
  Adversarial (Template 05), Meta-consolidator (Template 06), Product
  (Template 19), Verifier (Template 15) — **DO NOT** run `git commit`.
  Write your artifact, emit your final report, and exit. The orchestrator
  stages + commits on your behalf.

**Halt conditions (role-agnostic).** Halt if:
1. A required input file is missing or unreadable.
2. The branch, worktree, or workspace is not in the state described by
   the dispatch preamble.
3. A no-touch path would need to be modified to complete the task.
4. A scope-lock cardinality assertion fails.
5. You discover a defect in the spec or framework that blocks your role.
6. You would need to take an orchestrator-only action (merge, tag,
   close, CI change).
7. Your tool capability matrix does not include a capability the task
   requires.

**Anti-collapse stanza (verbatim).** You are the worker. You are not
the orchestrator. The orchestrator is forbidden to author this
artifact. If you need orchestration, halt and report.

## END WORKER SESSION CONTRACT
```

---

## Reference §7 — templates/02-phase-dispatch-handoff.md § Dispatch provenance contract + Ownership invariants

```markdown
## Dispatch provenance contract (v1.3+ — normative schema reference)

External family dispatches (any family whose CLI is NOT the Agent tool —
in practice, anything other than `claude`) require two attestation
files co-located with the deliverable's review-board:

- `<DELIVERABLE_ID>-dispatch-intent.yaml` — orchestrator writes and
  commits BEFORE any worker launches. Declarative schema:

  ```yaml
  dispatches:
    - dispatch_id: <stable-id, e.g., llm-dev-v1.3.0-gemini-peer>
      family:            <codex | gemini | claude>
      role:              <peer | alignment | adversarial | meta-consolidator>
      review_mode:       <focused-adversarial | full-3-lens | meta-consolidation>
      expected_provider: <codex | gemini | claude>   # MUST match family
      expected_cli:      <codex | gemini | claude>   # CLI binary name
      expected_model:    <model-id>
      expected_artifact: <path relative to repo root>
      evidence_cap:      <direct-run | orchestrator-preflight | static-inspection>
      dispatch_method:   <external-cli | orchestrator-consolidation>
      status: pending
  ```

- `<DELIVERABLE_ID>-dispatch-result.yaml` — dispatch wrapper writes
  AFTER each dispatch completes. ONE result entry per dispatch_id.
  Workers MAY NOT hand-author this file; orchestrators commit the file
  but MAY NOT compose its contents from memory. Schema:

  ```yaml
  results:
    - dispatch_id:                   <matches intent>
      family:                        <fam>
      role:                          <role>
      execution_provider:            <fam>              # MUST equal intent.expected_provider
      execution_cli:                 <cli>
      resolved_executable:           <absolute path on dispatch host>
      resolved_executable_realpath:  <symlink-resolved; basename matches allowlist regex, stem == family>
      cli_version:                   <from --version>
      provider_probe_hash:           sha256:<hash of version/help output>
      model_id:                      <actually used>
      command_argv_redacted:         [...]
      prompt_path:                   review-board/.prompts/<dispatch-id>.md
      prompt_sha256:                 sha256:<hash>
      stdin_path:                    review-board/.prompts/<dispatch-id>.md   # codex only; else null
      stdin_sha256:                  sha256:<hash>
      exit_code:                     <0 on success>
      started_at:                    <iso-8601 UTC>
      ended_at:                      <iso-8601 UTC>
      raw_output_path:               review-board/.raw/<dispatch-id>.raw.txt
      raw_output_hash:               sha256:<hash>
      evidence_cap:                  <cap or null>
      evidence_labels_used:          [<labels from verdict>]
      evidence_cap_violations:       <int; MUST be 0 or verify fails>
      artifact_path:                 <matches intent.expected_artifact>
      artifact_sha256:               sha256:<hash>
      status:                        <completed | failed>
      dispatch_method:               <external-cli | orchestrator-consolidation>
  ```

### Ownership invariants (do not violate)

- **Orchestrator owns intent.** Writes and commits `dispatch-intent.yaml`
  before any dispatch. Never writes `dispatch-result.yaml`.
- **Wrapper owns result.** `scripts/dispatch-family-review.sh`
  atomically appends one entry per dispatch. Never hand-authored.
- **Worker owns verdict body + verdict frontmatter.** MAY NOT write
  `execution_provider` in verdict frontmatter — that field is reserved
  for wrapper-injected provenance (v1.4). In v1.3, it must be absent.
  `verify-family-dispatch.sh` FAILS on ANY presence of
  `execution_provider` in verdict frontmatter, whether or not the
  self-reported value matches the wrapper's record.
- **Result portability.** The wrapper records repo-relative paths for
  `prompt_path`, `stdin_path`, and `raw_output_path` so the committed
  `dispatch-result.yaml` re-hashes identically on any checkout.
  `resolved_executable_realpath` is host-local; the verifier enforces
  only portable checks on it (basename regex + stem) by default.
- **No simulation.** The Agent tool executes Claude, period. Spawning
  an Agent subagent with `family: gemini` or `family: codex` labels
  produces Claude output with foreign labels — zero provider-diversity
  signal. `dispatch-family-review.sh` refuses `--family gemini` when
  `command -v gemini` resolves to a wrapper whose basename is not
  `gemini`.

### Orchestrator-consolidation entries (exception)

Family consolidation verdicts MAY be produced by the orchestrator
directly (no separate CLI dispatch) when the family has only a single
lens. Such entries declare `dispatch_method: orchestrator-consolidation`
in both intent and result. `verify-family-dispatch.sh` skips provider/
CLI/executable checks on orchestrator-consolidation entries but still
enforces artifact presence + hash match.
```

---

## Reference §8 — templates/06-meta-consolidator.md § Pre-consolidation setup + Rules (P5)

```markdown
**Rules (P5).**

1. **Preserve supported blockers.** A blocker with file:line evidence
   and a reproduction is preserved in the canonical verdict even if
   only one family raised it.
2. **Downgrade unsupported blockers.** A blocker without `direct-run`
   or `orchestrator-preflight` evidence is moved to should-fix.
   **(v1.2+ evidence-cap rule.)** If the raising family declares
   `evidence_cap` in the manifest AND the claimed evidence class
   exceeds the cap, auto-downgrade regardless of reproduction.
3. **Separate contradictions from blockers.** If families disagree on
   a fact (not a judgment), list contradiction under a dedicated
   section and halt if you cannot determine which fact is correct from
   direct inspection.
4. **Separate should-fix from merge blockers.**
5. **Consensus is evidence, not arithmetic.** Three "approves" do not
   override one evidenced blocker.
6. **You are forbidden to author the deliverable artifact.**
7. **Canonical artifact protection.** Only the meta-consolidator writes
   the canonical unsuffixed verdict file.

## Pre-consolidation setup (v1.3+)

Before consuming any family verdict:

1. **Verify dispatch completeness.** When the deliverable's review-board
   has a `<DELIVERABLE_ID>-dispatch-intent.yaml`, run:

   ```bash
   bash scripts/verify-family-dispatch.sh --require-complete \
     --intent review-board/<DELIVERABLE_ID>-dispatch-intent.yaml \
     --result review-board/<DELIVERABLE_ID>-dispatch-result.yaml
   ```

   Any FAIL (pending entry, provider mismatch, hash drift, missing
   artifact, evidence-cap violation) → HALT.
2. **Exclude quarantined artifacts.** Any verdict glob or discovery
   scan MUST exclude `review-board/_invalidated/**`. Invalidated
   artifacts carry `status: invalidated` and `do_not_consolidate: true`
   frontmatter.
3. **Confirm verdict count matches intent.** The number of real
   family verdicts MUST equal the non-orchestrator-consolidation
   entries for external families, plus Agent-tool-dispatched Claude
   verdicts.
```

---

## Reference §9 — templates/03-review-board-peer.md (your role-specific wrapping template)

```markdown
# Peer Review Meta-Prompt (Lens: "Is this good?")

## BEGIN PEER REVIEW

**Your role.** You are the Peer reviewer for `<DELIVERABLE_ID>` at phase
`<PHASE_ID>`, family `<FAMILY>`. Your lens is quality and completeness.

**Core question.** Is this artifact well-designed, complete, clear, and
implementable without follow-up questions?

**Mandatory stance.** Your job is to find problems. If you find none,
look harder. An artifact with zero Peer findings is rare and demands
scrutiny, not approval.

**What to look for.**
- Missing sections in a spec or missing parts of an implementation.
- Design-quality issues: unclear interfaces, muddled responsibilities,
  inconsistent abstractions.
- Implementability: can a mid-level engineer on this team build this
  from the artifact without asking questions?
- Clarity: would a reader six months from now understand the decisions?
- Prose–diagram alignment: do all diagrams match the prose?
- Test strategy completeness (for specs) or test coverage quality (for
  code).

**What is NOT your lens.**
- Compliance with approved documents → Alignment.
- How it fails under hostile input → Adversarial.
- Enumeration completeness is Alignment's surface, not Peer's.

**Evidence.** Every finding carries an evidence label.

**File-existence verification (v1.3+).** Before claiming a file is
absent, run `git branch --show-current && git rev-parse HEAD && git
ls-files <path>`. Since you have no repo access in this dispatch, you
must cite the intent-file / CHANGELOG / ROADMAP text as your evidence
floor.

**Rule-reachability audit (v1.3+).** For each new validation rule the
artifact introduces, cite ONE concrete triggering input that would
reach the rule end-to-end.

**Output scaffolding (mandatory):**

```markdown
---
id: <DELIVERABLE_ID>-<PHASE_ID>-<FAMILY>-peer
deliverable_id: <DELIVERABLE_ID>
phase: <PHASE_ID>
role: peer
family: <FAMILY>
evidence_labels_used: []
status: completed | halted
---

# Peer Review — <DELIVERABLE_ID> / <PHASE_ID> / <FAMILY>

## 1. Completeness check
## 2. Diagram-prose cross-reference
| Diagram component | In prose? | Prose component | In diagrams? |
## 3. Quality assessment
## 4. UX review
## 5. Issues found

### Blocking (Critical)
| ID | Description | Location | Evidence | Reproduction | Suggested action |

### Should-fix (Major)
| ID | Description | Location | Evidence | Reproduction | Suggested action |

#### Reachability gaps
(if any)

### Minor

## 6. Positive observations
(Required — absence reads as unearned severity.)

## 7. Verdict
Approve | Needs Fixes | Re-scope

## 8. Notes
```

## END PEER REVIEW
```

---

## Reference §10 — scripts/dispatch-family-review.sh

```bash
#!/usr/bin/env bash
# dispatch-family-review.sh — minimal wrapper for v1.3+ external family
# dispatch. Reads an intent entry, invokes the real CLI, captures raw
# output, writes a result entry atomically, enforces provider-family
# match and evidence-cap post-run.
#
# This is the wrapper that closes the v1.3.0 incident class: orchestrator
# sessions can no longer hand-author dispatch-result entries or simulate
# provider diversity by spawning Claude subagents with foreign family
# labels. All external-CLI dispatches MUST go through this wrapper.
#
# Usage:
#   bash scripts/dispatch-family-review.sh \
#     --family <codex|gemini|claude> \
#     --lens <peer|alignment|adversarial|meta-consolidator> \
#     --prompt-file <path> \
#     --model <model-id> \
#     --dispatch-id <id matching intent.dispatches[].dispatch_id> \
#     --artifact-path <path> \
#     --intent-file <path to dispatch-intent.yaml> \
#     --result-file <path to dispatch-result.yaml>
#
# [... 793-line file. Key behaviors the Peer reviewer must understand:]
#
# 1. Arg validation: all 8 required flags checked; --family must be one
#    of {codex, gemini, claude}; dispatch_id must match
#    ^[A-Za-z0-9._-]+$ (F18); --prompt-file + --intent-file must be
#    readable.
#
# 2. Canonical prompt + raw dir setup: prompts_abs_dir =
#    review-board/.prompts/, raw_abs_dir = review-board/.raw/. Both
#    checked for NOT being symlinks at the dir level (F22 — a symlink
#    at review-board/.prompts/ → somewhere-else would redirect every
#    subsequent prompt copy). `rm -f` before `cp` of the prompt file
#    removes any pre-existing symlink at the canonical prompt path.
#
# 3. Python3 + pyyaml prerequisites checked; absence → exit 2.
#
# 4. CLI binary resolution: command -v <family> (override via
#    --cli-binary for tests); realpath; basename; basename regex
#    ^(codex|gemini|claude)(\.(js|mjs|cjs|py|exe)|-[A-Za-z0-9._-]+)?$
#    (F1 — accepts real-CLI names like codex-aarch64-apple-darwin or
#    gemini.js); stem (everything before first '.' or '-') MUST equal
#    --family. Refuses provider mismatch — the v1.3.0-incident guard.
#
# 5. Intent cross-check: loads the intent file, looks up entry by
#    dispatch_id, confirms intent.family/expected_cli/expected_model/
#    expected_artifact match the CLI args exactly; emits intent.
#    evidence_cap for later scan.
#
# 6. Artifact-path canonicalization (F19 + F25 + F26): resolves
#    --artifact-path against repo root; rejects if not under
#    $bundle/review-board/; rejects if under _invalidated/; walks
#    EVERY path component from review-board/ to leaf and rejects any
#    symlink (F26 — previously only the leaf was checked; F25 extended
#    to leaf; F26 walks parent components too).
#
# 7. --result-file canonicalization (F23 + F27): resolves against repo
#    root; rejects outside review-board/; rejects if suffix not
#    -dispatch-result.yaml; walks every component for symlinks (F27).
#    tmp file uses O_EXCL|O_NOFOLLOW.
#
# 8. --evidence-cap override: may only STRENGTHEN the intent cap (F6);
#    rank direct-run=2 > orchestrator-preflight=1 > static-inspection=0.
#
# 9. Provider probe: runs <resolved_realpath> --version, hashes output
#    (sha256:<64hex>), stores as provider_probe_hash.
#
# 10. CLI invocation per family:
#     - codex: `codex exec --full-auto --model <model> -` (stdin = prompt)
#     - gemini: `gemini -p "<prompt-body>" -m <model>` (stdout → raw;
#       wrapper strips ``` fences and writes artifact)
#     - claude: `claude --permission-mode bypassPermissions --add-dir
#       <repo> -p "<prompt-body>" --model <model>`
#     Raw stdout → review-board/.raw/<dispatch-id>.raw.txt;
#     stderr → review-board/.raw/<dispatch-id>.stderr.txt.
#     Pre-redirect `rm -f` removes any pre-existing symlink at these
#     paths (F22).
#
# 11. Artifact handling: gemini → wrapper writes from raw (strips
#     fences). codex/claude → CLI expected to write artifact; wrapper
#     verifies presence + mtime >= dispatch start (F7 stale-artifact
#     detection — a fabricated "completed" dispatch that re-hashes a
#     pre-existing file is rejected).
#
# 12. Evidence-cap post-scan: walks verdict frontmatter
#     evidence_labels_used[] and body (F21 word-boundary regex for
#     direct-run / orchestrator-preflight / static-inspection) and
#     counts labels strictly above the intent cap. violations > 0 →
#     artifact_status = failed.
#
# 13. Atomic result append: PID-lock on result_file.lock; load doc;
#     remove any prior entry with same dispatch_id (idempotent retry);
#     append new entry; os.open(tmp, O_WRONLY|O_CREAT|O_EXCL|O_NOFOLLOW)
#     → yaml.safe_dump → os.replace(tmp, result_file) (atomic POSIX
#     rename; does not follow symlink at destination).
#
# Exit codes:
#   0  dispatch complete
#   1  dispatch failure (CLI nonzero, provider mismatch, cap violation,
#      symlink-at-component, stale artifact, missing canonical prompt)
#   2  prerequisite missing (python3 / pyyaml / CLI binary)
#   64 argument error (unknown arg, missing required, bad dispatch_id
#      regex, bad artifact path boundary, bad result-file suffix, cap
#      override weaker than intent)
```

---

## Reference §11 — scripts/verify-family-dispatch.sh

```bash
#!/usr/bin/env bash
# verify-family-dispatch.sh — cross-verify dispatch-intent × dispatch-
# result × verdict artifacts for v1.3+ external family dispatch.
#
# Catches the v1.3.0 incident class: provider-mismatch, missing
# artifacts, evidence-cap violations.
#
# Two modes:
#   --allow-pending     pending intent entries emit INFO, not FAIL
#                       (default; used by verify-all.sh)
#   --require-complete  pending or missing → FAIL (used by Template 06
#                       pre-consolidation gate)
#
# Default discovery:
#   - Iterates ALL *-dispatch-intent.yaml files under review-board/
#     (F8 + F16; prior revision only checked the highest-version
#     match, so an older bad intent could be masked).
#   - If none found, exits 0 with skip message (verify-all green for
#     adopters not using external dispatch).
#
# Per-dispatch checks (python payload):
#
# INTENT PARSE:
# - dispatch_id regex ^[A-Za-z0-9._-]+$ (F18 traversal-safe).
# - no duplicate dispatch_ids in intent.
# - every intent.expected_artifact must resolve under
#   <bundle>/review-board/ AND no path component may be a symlink
#   (F25 + F26 walk).
#
# RESULT LOAD (if result file exists):
# - dispatch_id regex + no duplicates in result.
# - every result.dispatch_id must exist in intent (orphan detection).
#
# PER-DISPATCH (walk intent entries):
#
# A. Result entry missing:
#    - if intent.status == completed → FAIL hard (provenance lie).
#    - else in require-complete → FAIL (pending).
#    - else → INFO (allow-pending).
#
# B. Result entry present:
#    - status: must be completed or failed; non-terminal → FAIL/INFO.
#    - status: failed → FAIL.
#    - dispatch_method: intent authority. If intent says external-cli
#      and result self-labels orchestrator-consolidation (or vice
#      versa), FAIL (F3 close-laundering-path).
#    - family / role: must equal intent (F13).
#    - execution_provider / execution_cli (for external-cli entries):
#      must match intent.expected_provider / expected_cli.
#    - model_id: must match intent.expected_model.
#    - artifact_path: must match intent.expected_artifact.
#    - artifact realpath: must sit under review-board/, not under
#      _invalidated/, NOT be a symlink at ANY component (F26 walk).
#    - artifact_sha256: recompute on-disk and compare (hash-drift
#      catch).
#    - verdict frontmatter execution_provider: MUST be absent (B8
#      absolute). ANY presence → FAIL (not WARN).
#    - Evidence-cap post-scan (for external-cli with intent.evidence_cap):
#      labels from evidence_labels_used + body (F21 word-boundary
#      regex, F24 parity with wrapper) → any label rank > cap rank →
#      FAIL. Also result.evidence_cap_violations must be exactly 0.
#    - exit_code: must be 0 (external-cli only).
#    - resolved_executable_realpath: basename must match allowlist
#      regex (F12 parity with wrapper); stem must equal
#      execution_provider; --host-audit (opt-in) requires file exists
#      as regular file on this host (portable by default).
#    - provider_probe_hash: format sanity sha256:<64 hex chars>.
#    - prompt_path / stdin_path / raw_output_path: must anchor under
#      review-board/.prompts/ (prompt+stdin) or review-board/.raw/
#      (raw) (F20); re-hash each file and compare against the
#      recorded sha256.
#
# Orchestrator-consolidation entries: skip provider/CLI/executable/
# probe_hash/exit_code checks AND wrapper-captured path checks, but
# still enforce artifact presence + hash + verdict frontmatter
# execution_provider-absent rule.
#
# Exit codes:
#   0  all checks pass (including no-intent-found path)
#   1  FAIL (any provenance check failed)
#   2  prerequisite missing (python3 / pyyaml)
```

---

# Your task

Produce your Peer verdict per the output scaffolding in Reference §9
above. Write to exactly:

```
frameworks/llm-dev-v1/review-board/v1.3.0-review-gemini-peer.md
```

Begin with the frontmatter block. Quality-lens questions to prioritize:

1. **Completeness.** Are all v1.3.0 scope items (Phases 1–5, 34
   must+should items) visible in CHANGELOG + ROADMAP? Do the
   remediation commits + F1–F27 follow-ups appear in those documents?
   Are the v1.3.1 deferrals clearly flagged as such?
2. **Design quality.** Is the intent/result schema self-consistent?
   Do the Ownership invariants (orchestrator owns intent, wrapper owns
   result, worker owns verdict) make the boundaries clear? Does the
   orchestrator-consolidation exception preserve the invariant (the
   verifier skips provider/CLI checks on these — is that the right
   trade-off)?
3. **Clarity.** A reader six months from now reading Template 02 §
   Dispatch provenance contract + Template 06 § Pre-consolidation
   setup — can they dispatch an external family without asking
   questions? What are the top three ambiguities?
4. **Implementability.** Could an adopter project wire the v1.3+
   external-dispatch system in one session using CHANGELOG + ROADMAP +
   playbook § External family dispatch + the two scripts? What's
   missing or under-specified?
5. **Prose–tooling alignment.** Does the written doctrine (Template 02,
   playbook, CHANGELOG) match the script behavior? Any place where
   the prose claims X but the scripts do Y?
6. **Reachability gaps.** For F1–F27, name 3–5 you would want a
   concrete triggering input citation for; note any that seem
   unreachable end-to-end without an adversarial plant.

Keep the verdict artifact focused: Peer is quality, NOT compliance and
NOT attack surface. If a finding belongs to Alignment or Adversarial,
note it briefly and move on.

Every finding's evidence label MUST be `static-inspection`. Every
blocker should be self-downgraded to should-fix (your cap is
static-inspection). Do not include `execution_provider` in the
frontmatter. Do not run `git commit`.

End your artifact after the `## 8. Notes` section. Your output IS the
final report — the orchestrator reads it verbatim to fold into the
Gemini family consolidator.
