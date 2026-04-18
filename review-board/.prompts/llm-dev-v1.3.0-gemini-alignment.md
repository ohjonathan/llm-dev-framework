# Gemini Alignment Review — v1.3.0 Framework Release (post-remediation)

**You are Gemini, dispatched as the Alignment reviewer of the
`llm-dev-v1` framework bundle's v1.3.0 release, post-remediation.** The
dispatch uses `scripts/dispatch-family-review.sh` (v1.3+ external
family dispatch). You have NO repository access — all files you must
read are inlined below. Your evidence cap is `static-inspection`: you
cannot claim `direct-run` or `orchestrator-preflight` evidence, and
blocker-grade findings are auto-downgraded at consolidation.

Your verdict is one of three Gemini lens outputs (peer / alignment /
adversarial) that will feed a separate Gemini family meta-consolidator
dispatch.

---

## Runtime facts

- **Deliverable:** `llm-dev-v1.3.0`
- **Phase:** `spec`
- **Role:** `alignment`
- **Family:** `gemini`
- **Branch under review:** `frameworks/llm-dev-v1.3`
- **HEAD SHA pinned at author-time:** `533d9c38928ff95f649c44d9191c342ee4c79f78`
- **Evidence cap:** `static-inspection`
- **Model:** `gemini-2.5-flash`

## Scope — what you are reviewing

The v1.3.0 release of the `llm-dev-v1` framework bundle at HEAD of
`frameworks/llm-dev-v1.3` (post-remediation). 77 commits on branch vs
`main`: 25 remediation commits (`216ba99..533d9c3`) + 52 prior v1.3
scope commits (`cc81687..53d43cd`).

Your lens is **Alignment** — compliance with approved reference
documents. Core question: "Does this artifact match the approved
architecture, roadmap, layer constraints, backward-compatibility rules,
and prior decisions?"

Mandatory stance: deviations from approved documents are issues, not
style choices. If an approved document says X and the artifact says Y,
that is a blocking finding unless the artifact explicitly documents the
deviation and cites authority to override.

What to look for:
- Architecture constraint violations (v1.3 doctrine vs prior v1.0-v1.2
  principles in framework.md P1-P12).
- Roadmap vs CHANGELOG mismatches ("we said we'd ship X; what actually
  shipped").
- Backward-compatibility breakage: v1.3.0 MUST preserve v1.0.0 /
  v1.1.0 / v1.1.1 / v1.2.0 manifest contracts (non-goals held
  clause).
- Prior-decision overrides without citation (the v1.3.0 Phase 7
  remediation overrides the pre-remediation Claude-family verdict on
  this same release — is that override cited?).
- Naming-convention drift (artifact frontmatter fields, intent/result
  schema field names, path conventions).
- Artifact frontmatter compliance with Template 02 § Dispatch
  provenance contract (the normative schema).

What is NOT your lens:
- Is the design good? → Peer.
- How does it fail? → Adversarial.
- Alignment is parent-spec fidelity only. Scope compliance against
  `scope.allowed_paths` / `forbidden_symbols` is a mechanical gate
  (verify-artifact-paths, verify-portability, D.6). Raise such
  findings only if the violation reflects a prior-decision or
  architecture breakage.

**Surface enumeration audit (v1.2+).** The v1.3 release introduces new
schema fields (`fallback_models[]`, `reviewer_family_substitutes[]`,
`writes_files_non_interactively`, `self_review_caveats[]`,
`sibling_deliverable_ids[]`, `consolidation_mode`,
`scope.allowed_path_patterns[]`). Confirm each is declared in CHANGELOG
with a declarative-only vs declarative+mechanical label (1.6, 5.11,
5.13 are declarative-only in v1.3; others have mechanical consumers).

## Scope-lock — your allowed write

```
frameworks/llm-dev-v1/review-board/v1.3.0-review-gemini-alignment.md
```

**No-touch paths:** everything else. Do NOT run `git commit`.

## Verdict frontmatter rules (strict)

```yaml
---
id: llm-dev-v1.3.0-spec-gemini-alignment
deliverable_id: llm-dev-v1.3.0
phase: spec
role: alignment
family: gemini
evidence_labels_used: [static-inspection]
reference_documents_consulted: [CHANGELOG.md, ROADMAP.md, framework.md, playbook.md, templates/01, templates/02, templates/06]
status: completed
---
```

**FORBIDDEN in frontmatter:** `execution_provider`. The verifier
(B8, absolute) FAILs on ANY presence. DO NOT write it.

**Evidence-cap rule.** Your cap is `static-inspection`. Self-downgrade
all blocker-grade findings to should-fix. Any body mention of
`direct-run` / `orchestrator-preflight` counts against the cap.

**No `git commit`.** Write artifact and exit.

---

# Reference materials (what you need to review without repo access)

1. `CHANGELOG.md` v1.3.0 section — what's shipping
2. `ROADMAP.md` v1.3.0 section — what was promised
3. `framework.md` §§ P3, P13 — normative doctrine changes
4. `playbook.md` § External family dispatch (v1.3+)
5. `templates/01-worker-session-contract.md` BEGIN/END — worker contract
6. `templates/02-phase-dispatch-handoff.md` § Dispatch provenance
   contract + Ownership invariants — normative schema
7. `templates/06-meta-consolidator.md` § Pre-consolidation setup +
   Rules P5 — consolidator contract
8. `templates/04-review-board-alignment.md` body — your role-specific
   wrapping template
9. `scripts/dispatch-family-review.sh` summary — external-dispatch wrapper
10. `scripts/verify-family-dispatch.sh` summary — result-side verifier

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
policy.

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
1.6 `writes_files_non_interactively` capability + Template 02
    stdout-to-file redirect (DECLARATIVE ONLY in v1.3 — consumer
    deferred to v1.4).
2.5 Template 12 § 12 Helper-divergence disclosure.
2.6 Templates 03 + 05 test-blessed divergence audit on Phase D.
3.3 Template 01 implicit logs-path prohibition for review-phase workers.
3.4 Template 01 Commit-split-by-role.
4.3 Template 02 parallel-execution context pointer.
4.4 Schema `sibling_deliverable_ids[]` top-level field.
5.2 `scripts/verify-shellcheck.sh`.
5.3 Template 02 preflights rewritten in pure python3 + pyyaml.
5.4 framework.md § Release discipline + `scripts/verify-version-bump.sh`.
5.5 Template 07 scope-lock split + `scripts/grep-code-only.sh`.
5.6 Templates 06 + 14 smoke-check re-baseline checkbox.
5.7 Template 15 canonical loader-swap mandates `pytest --cache-clear`.
5.8 Framework-default evidence caps.
5.9 Template 08 required 7-subsection framework-learnings.
5.10 `scripts/verify-gate-commands.sh`.
5.11 Schema `scope.allowed_path_patterns: [glob, ...]` (DECLARATIVE
     ONLY — consumer deferred to v1.4).
5.12 Templates 03 + 05 rule-reachability audit.
5.13 Schema `consolidation_mode` enum + Template 06 author-direct
     variant (DECLARATIVE ONLY — consumer deferred to v1.4).
5.14 Template 01 skip-failing-activation.

**Nice-to-have deferred to v1.3.1** (6 Phase 6 items): fast-path
blocker-count-parity clarification · Template 03 Agreement-check
section · Template 04 revision_history structure · line-budget-
advisory mode · verify-fix-anchors.sh · verify-build-plan-
completeness.sh.

**Additional v1.3.1 deferrals from Phase 7 review-board fix-pass.**
- Sibling reciprocity check (CLAUDE-SF-8).
- verify-verdict-frontmatter.sh (CLAUDE-SF-2) — P13 Rule 2 downgraded
  from MUST to SHOULD with explicit enforcement-gap note.
- verify-gate-commands.sh fixture-mode wiring (CLAUDE-SF-4 half).
- Mechanical consumers for declarative-only v1.3 schema fields
  (CLAUDE-SF-3).

**Schema manifest_version enum.** Widened to include `"1.3.0"`.

**Conformance suite.** 11/11 green throughout build.

**v1.3.0 Phase 7 remediation (POST-REVIEW-BOARD, same branch).**

The Phase 7 3-family review board produced pre-remediation verdicts in
which the committed "Gemini Peer" + "Gemini Alignment" verdicts were
Claude-produced subagent outputs labeled `family: gemini`. The Agent
tool runs Claude ONLY. Codex was asserted to have run without a file
on disk. Remediation:

1. Quarantined the two fake Gemini verdicts under
   `review-board/_invalidated/provider-simulation/` with
   `status: invalidated` + `do_not_consolidate: true` frontmatter.
2. Introduced the dispatch-attestation system (wrapper + verifier +
   dispatch-intent/result schema).
3. Wired doctrine into Template 01 § Preconditions, Template 02 §
   Dispatch provenance contract, Template 06 § Pre-consolidation
   setup, and playbook § External family dispatch.
4. Committed a dogfood dispatch-intent.yaml for this re-review cycle
   (6 external dispatches being executed).
5. Hardened wrapper + verifier across F1–F27 via 11 rounds of
   in-session Codex adversarial audit.
```

---

## Reference §2 — ROADMAP.md v1.3.0 section (what was promised)

```markdown
## v1.3.0 — Released TBD

**Status.** Released via PR #<TBD> (merge `<TBD>`). First evidence-
driven v1.x release merging friction data from **two adopter projects
across six independent retro sources**.

**Scope shipped.** 34 items across 5 build phases (Phase 6
nice-to-have deferred to v1.3.1):

- Phase 1 — dispatch-infrastructure cluster (6 items): cli-probe.sh
  + canonical-flags table, fallback_models[] + probe, P3
  reviewer-family unavailability ladder, reviewer_family_
  substitutes[], verify-p3 capability × role cross-check,
  writes_files_non_interactively.
- Phase 2 — author-process cluster (6 items): Phase-C spec-vs-impl
  escalation, Template 13 §11 consumption, Phase 0 scope-audit,
  file-existence verification preamble, §12 helper-divergence,
  test-blessed divergence audit.
- Phase 3 — self-review + handoff-hygiene cluster (4 items):
  check-handoff.sh, P13 Self-review caveats, docs/logs/ forbidden
  paths, workers-write + orchestrator-commits.
- Phase 4 — parallel-execution codification (4 items): playbook §
  Parallel execution, post-rebase-tracker-restamp.sh, Template 02
  context pointer, sibling_deliverable_ids[].
- Phase 5 — should-ship tail (14 items).
- Phase 6 — nice-to-have (0 shipped; 6 deferred to v1.3.1).

**Phase 7 review board + remediation (POST-SCOPE).** Phase 7
originally ran as a Claude-family-first 3-lens board with intended
Codex + Gemini family consolidations. In-session orchestrator
reported "Codex family verdict landed" (no file on disk) and
"Gemini 3-lens + meta-consolidator complete" (all four outputs were
Claude-produced subagents labeled `family: gemini`). Remediation
committed to the same v1.3 release branch introduced the
dispatch-attestation system + doctrine integration + dogfood intent
file + F1–F27 hardening.

**Non-goals held.** No breaking schema changes, no schema renames,
no token removals.

**Exit criteria (pending this re-review).** Full 3-family review
board per minor-release policy — TBD verdicts pending dispatch via
the v1.3+ external family dispatch system. Canonical cross-family
verdict at `v1.3.0-spec-verdict.md`. Gemini reviewer-of-reviewer
audit separate dispatch.
```

---

## Reference §3 — framework.md § P3 (Model diversity — strict)

```markdown
### P3 — Model diversity (strict)

Every review board uses **at least three non-author model families**.
The author family is excluded from reviewing its own artifact in the
same phase. The same family holds no more than one role per phase.
Sessions are single-role (P10). No degraded modes.

A **round** is one pass of the full review board on a single artifact
version. Each round produces exactly three family verdicts (Peer,
Alignment, Adversarial) from three distinct non-author families, plus
one canonical verdict from the meta-consolidator.

**Fast-path exception (v1.2+).** Under manifest_version ≥ 1.2.0, when
all lens verdicts are unanimous AND no cross-lens conflicts exist, the
orchestrator MAY author the canonical verdict directly.

**Adversarial-family invariant (v1.2+).** The family assigned
`adversarial` MUST NOT share a **provider** with the author family.
Same-provider adversarial is advisory-only; escape hatch via
`cross_provider_adversarial_passes[]` manifest entry.

**Framework-default evidence caps (v1.3+).** When a manifest's
`cli_capability_matrix.<family>.evidence_cap` is absent and the
family's capability row declares `shell: false`, `git: false`, OR
`test_runner: false`, Templates 05/06 apply implicit
`static-inspection` cap.

**Reviewer-family unavailability ladder (v1.3+).** Three-tier
escalation on provider-side capacity errors:
1. Fall-through (≤1h): fallback_models[].
2. Halt (≤24h): recovery report.
3. Documented 3-lens fallback + supplementary round (>24h).
```

---

## Reference §4 — framework.md § P13 (Self-review caveats)

```markdown
### P13 — Self-review caveats (v1.3+)

When a worker family serves more than one role on the same artifact
lifecycle (e.g., Phase C implementation-author also serves D.2
alignment, D.3 meta-consolidator, OR D.5 verifier), the overlap is a
**self-review caveat**. Phase D.4 fix-author is deliberately EXCLUDED
(D.4 is continuation of authoring). Self-review is permissible under
adopter constraint (≤4 families) but MUST be mechanically visible.

**Enforcement.**

1. Manifest MUST declare each overlapping (family, phases) pair in
   top-level `self_review_caveats[]` array with `rationale` ≥10 chars.
   `verify-p3.sh` fails undeclared overlaps.
2. Overlapping family's verdict artifacts SHOULD carry
   `self_review: true` in frontmatter. **Enforcement gap (v1.3+):**
   no verify-*.sh inspects emitted verdict frontmatter. Rule
   downgraded from MUST to SHOULD. `verify-verdict-frontmatter.sh`
   deferred to v1.4.
3. When D.4 fix-author family is also D.5 verifier, Phase D.5 MUST
   include ≥1 non-self-review verifier with `test_runner: true`.
```

---

## Reference §5 — playbook.md § External family dispatch (v1.3+)

```markdown
## External family dispatch (v1.3+)

**The Agent tool runs Claude only.** Spawning an Agent-tool subagent
with `family: gemini` or `family: codex` labels produces a Claude
execution with foreign labels — zero provider-diversity signal. P3
violated silently. The v1.3.0 Phase 7 incident burned ~457K tokens
before detection; two fake Gemini verdicts were committed, and Codex
was asserted to have run without a file on disk.

**For any family whose CLI is not `claude`, dispatch via the external
wrapper:**

1. Write `<DELIVERABLE_ID>-dispatch-intent.yaml` (schema in
   02-phase-dispatch-handoff.md § Dispatch provenance contract).
2. Commit intent BEFORE launching workers.
3. Run `bash scripts/dispatch-family-review.sh --family <fam> ...`
   for each dispatch. Workers MAY NOT hand-author result entries;
   orchestrators commit wrapper-produced file but MAY NOT compose
   from memory.
4. Before consolidation, run `bash scripts/verify-family-dispatch.sh
   --require-complete`. Template 06 halts on any mismatch.

**Evidence caps are enforced at verification, not at consolidation
(v1.3+).** A family declared `evidence_cap: static-inspection` cannot
ship a verdict citing `direct-run` evidence — wrapper fails dispatch,
verifier fails bundle check. Policy: fail at verify, not silently
downgrade at consolidate.

**Claude family continues Agent-tool dispatch.** External wrapper is
for codex + gemini. Adopter-side `external_cli: true` flagging is a
v1.4 schema-enforcement concern.
```

---

## Reference §6 — templates/01-worker-session-contract.md (BEGIN/END + Preconditions)

```markdown
## Preconditions (binding, v1.3+)

Before any action relying on an orchestrator assertion about another
worker's output, verify against the filesystem:

- If orchestrator preamble says "family X verdict landed at P," run
  `git ls-files P`. Absent file → HALT with
  `precondition-failure: orchestrator assertion unverified`.
- If orchestrator says "family X is external-CLI dispatched," verdict
  MUST have a matching entry in `dispatch-result.yaml` with
  `status: completed`, matching `artifact_sha256`, and
  `evidence_cap_violations: 0`. Absent / mismatched → HALT.
- Unverifiable assertion → HALT rather than proceed on assumed state.

## BEGIN WORKER SESSION CONTRACT

Identity / Workspace / Allowed writes / No-touch paths / Scope lock /
Evidence discipline / Commit discipline — all as declared in dispatch
preamble.

**Commit split by role (v1.3+).**
- Authoring workers commit their own artifacts.
- Review-phase workers (Peer / Alignment / Adversarial / Meta-
  consolidator / Product / Verifier) DO NOT run `git commit`. Write
  artifact, emit final report, exit. Orchestrator stages + commits on
  their behalf.

**Implicit logs-path prohibition (v1.3+).** `docs/logs/` is
implicitly no-touch for review-phase workers.

**Halt conditions (role-agnostic).** Halt on: missing input, branch/
workspace mismatch, no-touch path needed, cardinality fail, spec/
framework defect blocking role, orchestrator-only action needed,
capability missing.

**Anti-collapse stanza.** You are the worker. The orchestrator is
forbidden to author this artifact. If you need orchestration, halt.

## END WORKER SESSION CONTRACT
```

---

## Reference §7 — templates/02-phase-dispatch-handoff.md § Dispatch provenance contract + Ownership invariants

```markdown
## Dispatch provenance contract (v1.3+ — normative schema reference)

External family dispatches require two attestation files co-located
with the deliverable's review-board:

- `<DELIVERABLE_ID>-dispatch-intent.yaml` — orchestrator writes and
  commits BEFORE any worker launches. Fields per dispatch:
  `dispatch_id, family, role, review_mode, expected_provider,
  expected_cli, expected_model, expected_artifact, evidence_cap,
  dispatch_method, status: pending`.

- `<DELIVERABLE_ID>-dispatch-result.yaml` — wrapper writes AFTER each
  dispatch completes. One entry per dispatch_id. Fields:
  `dispatch_id, family, role, execution_provider, execution_cli,
  resolved_executable, resolved_executable_realpath, cli_version,
  provider_probe_hash (sha256:<64hex>), model_id,
  command_argv_redacted, prompt_path (repo-relative under
  review-board/.prompts/), prompt_sha256, stdin_path (codex only else
  null), stdin_sha256, exit_code, started_at, ended_at,
  raw_output_path (repo-relative under review-board/.raw/),
  raw_output_hash, evidence_cap, evidence_labels_used,
  evidence_cap_violations (MUST be 0), artifact_path, artifact_sha256,
  status, dispatch_method`.

### Ownership invariants (do not violate)

- **Orchestrator owns intent.** Writes + commits dispatch-intent.yaml
  before any dispatch. Never writes dispatch-result.yaml.
- **Wrapper owns result.** dispatch-family-review.sh atomically
  appends one entry per dispatch. Never hand-authored.
- **Worker owns verdict body + verdict frontmatter.** MAY NOT write
  `execution_provider` in verdict frontmatter — reserved for
  wrapper-injected provenance (v1.4). In v1.3, MUST be absent.
  verify-family-dispatch.sh FAILS on ANY presence (no warn-only path).
- **Result portability.** Wrapper records repo-relative paths for
  prompt_path, stdin_path, raw_output_path. resolved_executable_
  realpath is host-local; verifier enforces only portable checks
  (basename regex + stem) by default.
- **No simulation.** Agent tool executes Claude, period. Wrapper
  refuses `--family gemini` when `command -v gemini` resolves to a
  binary whose basename stem is not `gemini`.

### Orchestrator-consolidation entries (exception)

Family consolidation verdicts MAY be orchestrator-produced (no CLI
dispatch) when the family has a single lens or when the orchestrator
assembles the family verdict from already-verified lens artifacts.
Declare `dispatch_method: orchestrator-consolidation` in both intent
and result. verify-family-dispatch.sh skips provider/CLI/executable
checks on these but still enforces artifact presence + hash match.
```

---

## Reference §8 — templates/06-meta-consolidator.md § Pre-consolidation setup + Rules P5

```markdown
**Rules (P5).**

1. Preserve supported blockers (file:line + reproduction; even single-
   family evidence counts).
2. Downgrade unsupported blockers to should-fix. **Evidence-cap rule:**
   if raising family's declared evidence_cap is exceeded, auto-
   downgrade regardless of reproduction.
3. Separate contradictions from blockers. If families disagree on a
   fact (not judgment) that cannot be resolved by direct inspection,
   halt.
4. Separate should-fix from merge blockers.
5. Consensus is evidence, not arithmetic. Three Approves don't
   override one evidenced blocker.
6. Forbidden to author the deliverable artifact.
7. Canonical artifact protection — only meta-consolidator writes the
   canonical unsuffixed verdict.

## Pre-consolidation setup (v1.3+)

1. Verify dispatch completeness with
   `bash scripts/verify-family-dispatch.sh --require-complete`.
   Any FAIL → HALT. Orchestrator re-dispatches before consolidation
   resumes.
2. Exclude quarantined artifacts. Any verdict glob MUST exclude
   `review-board/_invalidated/**`. Invalidated artifacts carry
   `status: invalidated` + `do_not_consolidate: true` frontmatter.
3. Confirm verdict count matches intent. Real family verdicts MUST
   equal non-orchestrator-consolidation intent entries for external
   families, plus Agent-tool-dispatched Claude verdicts.

**Halt conditions (alignment-relevant).**
- Family verdict missing → HALT.
- verify-family-dispatch.sh --require-complete fails → HALT (no
  consolidating off mismatched hash / provider / cap).
- Verdict file carries `status: invalidated` or
  `do_not_consolidate: true` → HALT.
- Two family verdicts contradict on facts you cannot resolve by direct
  inspection → HALT.
```

---

## Reference §9 — templates/04-review-board-alignment.md (your role-specific wrapping template)

```markdown
# Alignment Review Meta-Prompt (Lens: "Does this match approved docs?")

## BEGIN ALIGNMENT REVIEW

**Your role.** You are the Alignment reviewer for `<DELIVERABLE_ID>`
at phase `<PHASE_ID>`, family `<FAMILY>`. Your lens is compliance with
approved reference documents.

**Core question.** Does this artifact match the approved architecture,
roadmap, layer constraints, backward-compatibility rules, and prior
decisions?

**Mandatory stance.** Deviations from approved documents are issues,
not style choices. If the approved document says X and the artifact
says Y, that is a blocking finding unless the artifact explicitly
documents the deviation and cites authority to override.

**What to look for.**
- Architecture constraint violations (layer rules, module boundaries).
- Roadmap or strategy mismatches.
- Backward-compatibility breakage not flagged in the artifact.
- Prior-decision overrides without citation.
- Naming-convention drift.
- Artifact frontmatter fields that don't match project contract.
- **(v1.2+.)** Surface enumeration audit — every schema field shipped
  must be cross-listed in CHANGELOG with declarative-only-vs-
  mechanical status.

**What is NOT your lens.**
- Is the design good? → Peer.
- How does it fail? → Adversarial.
- Alignment is parent-spec fidelity only. Raw path violations are
  mechanical gates, not Alignment findings.

**Evidence.** Every finding carries an evidence label. An alignment
blocker cites the exact approved document and line range being
violated AND the file:line in the artifact that violates it.

**Output scaffolding (mandatory):**

```markdown
---
id: <DELIVERABLE_ID>-<PHASE_ID>-<FAMILY>-alignment
deliverable_id: <DELIVERABLE_ID>
phase: <PHASE_ID>
role: alignment
family: <FAMILY>
evidence_labels_used: []
reference_documents_consulted: [<paths>]
status: completed | halted
---

# Alignment Review — <DELIVERABLE_ID> / <PHASE_ID> / <FAMILY>

## 1. Architecture compliance
## 2. Diagram-architecture cross-reference
## 3. Roadmap alignment
## 4. Constraint verification
| Constraint | Source (doc:lines) | Verified? | Evidence |
## 5. Backward compatibility
## 6. Consistency check
## 7. Deviation report
| Divergence | Authority cited? | Authority source | Severity |
## 8. Issues found
### Blocking
| ID | Description | Authority violated | Artifact location | Evidence | Suggested action |
### Should-fix
### Minor
## 9. Verdict
Approve | Needs Fixes | Re-scope
## 10. Notes
```

## END ALIGNMENT REVIEW
```

---

## Reference §10 — scripts/dispatch-family-review.sh (summary of normative behavior)

```bash
#!/usr/bin/env bash
# dispatch-family-review.sh — minimal wrapper for v1.3+ external family
# dispatch. 793 lines. Key behaviors relevant to alignment review:
#
# 1. Arg validation: 8 required flags; --family in {codex, gemini,
#    claude}; dispatch_id regex ^[A-Za-z0-9._-]+$ (F18 traversal-safe).
#
# 2. Canonical prompt/raw dirs: review-board/.prompts/ and
#    review-board/.raw/. F22 checks these directories are NOT symlinks.
#    Prompt is copied into review-board/.prompts/<dispatch-id>.md so
#    the committed dispatch-result.yaml re-hashes identically on any
#    checkout (result portability invariant).
#
# 3. CLI resolution: command -v <family>; realpath; basename regex
#    ^(codex|gemini|claude)(\.(js|mjs|cjs|py|exe)|-[A-Za-z0-9._-]+)?$
#    (F1 — accepts codex-aarch64-apple-darwin, gemini.js); stem
#    (before first . or -) MUST equal --family. v1.3.0-incident guard.
#
# 4. Intent cross-check: intent.family / expected_cli / expected_model
#    / expected_artifact MUST match CLI args exactly; emits
#    intent.evidence_cap for later.
#
# 5. Artifact-path canonicalization (F19 + F25 + F26): resolves
#    --artifact-path; rejects outside review-board/; rejects under
#    _invalidated/; walks EVERY path component for symlinks.
#
# 6. --result-file canonicalization (F23 + F27): resolves; rejects
#    outside review-board/; suffix must be -dispatch-result.yaml;
#    every component checked for symlinks; tmp uses O_EXCL|O_NOFOLLOW.
#
# 7. --evidence-cap override: STRENGTHEN-only (F6 — ranks direct-run=2
#    > orchestrator-preflight=1 > static-inspection=0).
#
# 8. Provider probe: <resolved> --version; sha256 of output →
#    provider_probe_hash.
#
# 9. CLI invocation per family:
#    codex: `codex exec --full-auto --model <model> -` (stdin=prompt)
#    gemini: `gemini -p "<prompt-body>" -m <model>` (stdout → raw;
#      wrapper strips ``` fences and writes artifact)
#    claude: `claude --permission-mode bypassPermissions ...`
#
# 10. Evidence-cap post-scan: walks frontmatter evidence_labels_used +
#     body (F21 word-boundary regex; F24 parity with verifier); labels
#     strictly above intent.evidence_cap → artifact_status = failed.
#
# 11. Atomic result append: PID lock; load doc; remove prior entry
#     with same dispatch_id (idempotent retry); append; os.open tmp
#     with O_CREAT|O_EXCL|O_NOFOLLOW; os.replace atomic rename.
#
# Exit codes: 0 OK; 1 dispatch failure; 2 prerequisite missing; 64
# argument error.
```

---

## Reference §11 — scripts/verify-family-dispatch.sh (summary of normative behavior)

```bash
#!/usr/bin/env bash
# verify-family-dispatch.sh — cross-verifier. 676 lines. Key behavior:
#
# Modes: --allow-pending (verify-all default) | --require-complete
#        (Template 06 pre-consolidation gate).
#
# Discovery: iterates ALL *-dispatch-intent.yaml under review-board/
# (F8 + F16).
#
# INTENT PARSE:
# - dispatch_id regex ^[A-Za-z0-9._-]+$ (F18).
# - no duplicates.
# - every intent.expected_artifact resolves under review-board/ AND no
#   path component is a symlink (F25 leaf + F26 per-component walk).
#
# RESULT LOAD:
# - dispatch_id regex + no duplicates.
# - every result.dispatch_id must exist in intent (orphan detection).
#
# PER-DISPATCH CHECKS:
#
# - Missing result:
#   intent.status=completed → FAIL (provenance lie).
#   require-complete → FAIL.
#   allow-pending → INFO.
#
# - Present result:
#   status: terminal (completed | failed); non-terminal → FAIL/INFO.
#   status: failed → FAIL.
#   dispatch_method: MUST match intent (F3 close-laundering-path).
#   family / role: MUST equal intent (F13).
#   execution_provider / execution_cli (external-cli only): MUST
#     match intent.expected_provider / expected_cli.
#   model_id: MUST match intent.expected_model.
#   artifact_path: MUST match intent.expected_artifact.
#   artifact realpath: under review-board/, not under _invalidated/,
#     NOT a symlink at any component (F26 walk). artifact_sha256:
#     recompute on-disk and compare (hash-drift catch).
#   verdict frontmatter execution_provider: MUST be absent (B8
#     absolute; no WARN-only path).
#   Evidence-cap post-scan (external-cli with intent.evidence_cap):
#     labels from evidence_labels_used + body → any label rank > cap
#     rank → FAIL. Also result.evidence_cap_violations MUST be 0.
#   exit_code: MUST be 0 (external-cli).
#   resolved_executable_realpath: basename matches allowlist (F12
#     parity with wrapper); stem equals execution_provider;
#     --host-audit (opt-in) requires file exists on this host.
#   provider_probe_hash: format sanity sha256:<64 hex chars>.
#   prompt_path / stdin_path / raw_output_path: anchored under
#     review-board/.prompts/ or review-board/.raw/ respectively
#     (F20); re-hash each and compare recorded sha256.
#
# Orchestrator-consolidation: skip provider/CLI/executable/probe_hash/
# exit_code/wrapper-captured path checks, but enforce artifact
# presence + hash + verdict frontmatter execution_provider-absent.
#
# Exit codes: 0 OK; 1 FAIL; 2 prerequisite missing.
```

---

# Your task

Produce your Alignment verdict per the output scaffolding in Reference
§9 above. Write to exactly:

```
frameworks/llm-dev-v1/review-board/v1.3.0-review-gemini-alignment.md
```

Alignment-lens questions to prioritize:

1. **Roadmap-vs-CHANGELOG alignment.** ROADMAP v1.3.0 lists 34 scope
   items + 6 Phase-6 defers. CHANGELOG lists 12 must + 22 should.
   Cross-check: every ROADMAP item appears in CHANGELOG, and every
   CHANGELOG item traces to a ROADMAP/build-plan source. Flag mismatch
   with doc:line citations.
2. **Non-goals held.** v1.3.0 CHANGELOG + ROADMAP both claim "No
   breaking schema changes." Audit the new schema fields
   (`fallback_models[]`, `reviewer_family_substitutes[]`,
   `writes_files_non_interactively`, `self_review_caveats[]`,
   `sibling_deliverable_ids[]`, `consolidation_mode`,
   `scope.allowed_path_patterns[]`) + `manifest_version` enum
   widening. Is each additive + optional? Does any v1.0/1.1/1.1.1/
   1.2 manifest break under v1.3 schema? (Declarative-only items
   1.6 / 5.11 / 5.13 are explicit — confirm.)
3. **Backward compatibility.** The v1.0.0 walkthrough must remain
   byte-unchanged (claimed). The bundled example manifests stay at
   `manifest_version: "1.0.0" / "1.1.0"` but gained v1.3 demo
   entries. Are the demo entries truly grandfathered? Any side
   effects on `verify-p3.sh` or other verify-scripts that wouldn't
   apply to pre-v1.3 manifests?
4. **Prior-decision override citation.** The Phase 7 remediation
   overrides the pre-remediation Claude-family verdict on this same
   v1.3.0 release (the Claude verdict was issued against a scope
   that is now known to have been missing Codex + Gemini inputs).
   Is the override cited — in CHANGELOG, ROADMAP, or playbook §
   External family dispatch — with authority to override? The
   v1.3.0 ROADMAP "Phase 7 review board + remediation" paragraph
   narrates the incident; is that sufficient alignment authority?
5. **Doctrine–tooling consistency.** Template 02 § Dispatch
   provenance contract claims the wrapper enforces 8 invariants
   (provider match, dispatch_id safe-basename, artifact-path under
   review-board/, result-file suffix, evidence-cap strengthen-only,
   verdict frontmatter execution_provider absent, atomic append,
   orchestrator-consolidation exception). Does the script summary in
   Reference §10 cover all 8? Does the verifier summary in
   Reference §11 cover the corresponding verifier-side checks?
6. **Enforcement gap declarations.** CHANGELOG lists P13 Rule 2 as
   SHOULD with enforcement-gap note (verify-verdict-frontmatter.sh
   deferred to v1.4). Is this adequately flagged in framework.md §
   P13 text? Any other declared-but-unenforced rules in v1.3 that
   aren't clearly labeled as such? (1.6, 5.11, 5.13 are also
   declarative-only — verify each is explicitly flagged.)
7. **Surface enumeration.** Every schema field, every new script,
   every template update should appear in ONE CHANGELOG row
   and have a matching build-plan / retro source. Is the mapping
   complete?

Keep the verdict focused on compliance. If a finding belongs to Peer
or Adversarial, note briefly and move on. Every finding's evidence
label MUST be `static-inspection`. Self-downgrade blocker-grade
findings to should-fix (your cap is static-inspection). Do NOT include
`execution_provider` in frontmatter. Do NOT run `git commit`.

End your artifact after the `## 10. Notes` section. Your output IS the
final report — orchestrator reads verbatim for Gemini consolidator.
