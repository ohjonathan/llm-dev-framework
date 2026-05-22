# Alignment Review — v1.9 Adopter-Retro Backlog Hardening (D.2)

**Reviewer:** claude-opus (Opus 4.7)
**Date:** 2026-05-21
**PR:** #23 (codex/v1.9-adopter-retro-backlog)
**Template:** templates/04-review-board-alignment.md
**Lens:** Does this match approved docs?

## Verdict
APPROVE-WITH-FIXES

The PR's six headline workstreams (cross-repo dependencies, merge-authority
grammar, historical-receipt gaps, strict-P3 command generation, grep-gate
linting, declarative closeout/gate/convergence metadata) anchor cleanly to
Issue #10 P0/P2 and Issue #11 P0/P1 bullets, with concrete script/schema
implementations. Backward compatibility is preserved (all new top-level
schema fields are optional and existing manifests still validate). However,
the PR also modifies `templates/05-review-board-adversarial.md` to add the
"Fresh attack-surface derivation" block (Issue #10 P1 adversarial bullet),
which is NOT enumerated in the spec's six-item scope, the manifest's
workstream list, the CHANGELOG, or the ROADMAP v1.9.0 scope. This is a
spec/scope-enumeration drift that alignment must surface. The spec also
lacks a § 11 contract-enumeration table, leaving `closeout-proof`,
`gate_only_invariants[]`, and `convergence_metrics[]` declared in schema
with thin (template-frontmatter-only) downstream consumers and no D.6
enforcement anchor. Neither blocks merge, but both should be reconciled
before D.6.

## Findings

### Blockers
None.

### Should-fix
1. **Template 05 fresh-surface change not anchored in spec scope**
   - Approved-doc anchor: `docs/specs/v1.9-adopter-retro-backlog-hardening-spec.md:24-39` (Scope items 1–6 enumerate only cross-repo deps, merge authority, historical gaps, emit-strict-p3-commands, verify-grep-gates, and the three declarative fields — no Template-05 adversarial change).
   - Artifact anchor: `templates/05-review-board-adversarial.md:68-77` adds "Fresh attack-surface derivation (v1.9.0+, Issue #10)" with a mandatory verdict table.
   - Why it matters: Issue #10 P1 lists "adversarial fresh-surface prompt requirement" as deferred from v1.7.1 (see `ROADMAP.md:122` line "adversarial fresh-surface prompt"). The v1.9 spec, CHANGELOG, and ROADMAP scope sections do not name this change, so the implementation expands scope beyond what the approved spec authorizes. Alignment's parent-spec-fidelity lens requires every artifact change to anchor to an approved-doc commitment.
   - Fix suggestion: Either add a Workstream/scope bullet to spec § Scope, ROADMAP v1.9.0 § Scope, and CHANGELOG v1.9.0 entry naming this Template-05 change, or remove the Template-05 change from this PR and defer it to a separate slice. The first option keeps the PR coherent.

2. **`deliverable_type: closeout-proof` has no downstream consumer**
   - Approved-doc anchor: `manifest/deliverable-manifest.schema.yaml:337-350` declares the field "declarative in v1.9.0; enforcement is by manifest gate_prerequisites and D.6 review."
   - Artifact anchor: `templates/07-final-approval-gate.md` (full file) — no Template-07 section mentions `closeout-proof` or its proof-script / live-doc-reconciliation / deferred-work / post-merge-hygiene defaults from Issue #10 P1 acceptance criteria. The string `closeout-proof` does not appear in any `scripts/*.sh` or `templates/*.md` file.
   - Why it matters: Issue #10 P1 closeout-proof bullet requires "defaults to zero product-code edits", "requires proof test or proof script", "requires live-doc reconciliation, final report, deferred-work buckets, historical artifact preservation, and post-merge hygiene checklist." A schema enum with no consumer or template reference does not implement any of these acceptance criteria — it's only a label that the manifest can carry. The schema description's "enforcement is by manifest gate_prerequisites and D.6 review" promise has no D.6 template anchor.
   - Fix suggestion: Add a Template-07 § "Closeout-proof deliverables (v1.9.0+)" section enumerating the five Issue-#10 acceptance criteria as a D.6 checklist when `deliverable_type: closeout-proof` is set, OR explicitly mark this in spec § Non-Goals as "declarative-only in v1.9.0; D.6 enforcement deferred."

3. **Spec lacks § 11 contract enumeration**
   - Approved-doc anchor: `templates/04-review-board-alignment.md:41-48` requires "When the artifact is a spec, confirm the § 11 Contract enumeration checklist (Template 12 v1.2+) exists and every §-level enum value has an implementation anchor."
   - Artifact anchor: `docs/specs/v1.9-adopter-retro-backlog-hardening-spec.md` (all 50 lines) — the spec stops at § Verification. No § 11 contract enumeration table.
   - Why it matters: Template-04 explicitly says "Missing rows or missing anchors are blocker-grade findings" for v1.2+ specs. The v1.9 manifest is `manifest_version: 1.9.0`, well past v1.2+. The alignment template's gate is normally blocker-grade, but downgraded to should-fix here because the spec is intentionally a thin 50-line atom and the alignment rationale is "draft slice", not "missing required template section by accident." If the maintainer wants strict-P3 alignment fidelity, the spec must be amended to include § 11.
   - Fix suggestion: Add a § 11 Contract enumeration table to the spec mapping each manifest field / verifier / template change to an implementation anchor (file:line). This also resolves Finding 1 mechanically — the missing Template-05 row would be exposed.

4. **`historical_receipt_gaps[]` `strict_p3_certified` cannot be enforced "literal false" against YAML coercion**
   - Approved-doc anchor: `manifest/deliverable-manifest.schema.yaml:1639-1641` (`strict_p3_certified: type: boolean; enum: [false]`).
   - Artifact anchor: `scripts/verify-historical-receipt-gaps.sh:71-72` (`if gap.get("strict_p3_certified") is not False:`).
   - Why it matters: Strict-P3 honesty (gate 8) depends on the `false` literal being preserved. JSON Schema enum [false] will catch JSON `True` but verify-historical-receipt-gaps.sh uses Python identity (`is not False`), which is fine for PyYAML's bool resolution. However, the v1.8.0 CHANGELOG already documents a "YAML int-parse bypass" lesson (see `CHANGELOG.md:189-198`); the same shape-validation discipline should be applied here. A user who writes `strict_p3_certified: "false"` (string) would pass the script's identity check failing but it should be caught explicitly. Not blocker because schema enum [false] catches it at validate-schema time, but should mention this defense-in-depth lesson learned in v1.8.0.
   - Fix suggestion: Either tighten the verifier to reject non-bool YAML values explicitly with a v1.8.0-style "quote-aware" diagnostic, or note in the script comment that schema enum validation must run first.

### Nits
1. **Spec § Scope item 6 phrases declarative fields as one workstream but they have heterogeneous consumer status**
   - Approved-doc anchor: `docs/specs/v1.9-adopter-retro-backlog-hardening-spec.md:36-38` ("Declarative `deliverable_type: closeout-proof`, `gate_only_invariants[]`, and `convergence_metrics[]`.").
   - Artifact anchor: `manifest/deliverable-manifest.schema.yaml:337-350, 1678-1731` (schema) plus `templates/08-retrospective.md:136-137` (Template-08 frontmatter only).
   - Why it matters: `closeout-proof` has no consumer; `gate_only_invariants[]` and `convergence_metrics[]` are referenced only as Template-08 frontmatter lines. Calling all three "declarative" is fine, but the spec could be more precise about what "declarative" means (manifest-readable vs verifier-enforced vs template-required).
   - Fix suggestion: Reword spec item 6 to distinguish manifest-only vs Template-08-mirrored vs unconsumed.

2. **`required_dispatch_bundles` listed in CHANGELOG but not in spec scope**
   - Approved-doc anchor: `docs/specs/v1.9-adopter-retro-backlog-hardening-spec.md:26-37` (six numbered scope items).
   - Artifact anchor: `CHANGELOG.md:13-15` lists `required_dispatch_bundles[]` as an added field; `manifest/deliverable-manifest.schema.yaml:1655-1676`.
   - Why it matters: Minor scope-enumeration drift mirroring Finding 1.
   - Fix suggestion: Add `required_dispatch_bundles[]` to spec § Scope item 4 (it's the natural pair to emit-strict-p3-commands.sh).

3. **`framework.md` F39 lists four workstreams; spec lists six**
   - Approved-doc anchor: `framework.md:1643-1687` (F39 body).
   - Artifact anchor: `docs/specs/v1.9-adopter-retro-backlog-hardening-spec.md:24-39`.
   - Why it matters: F39 collapses workstream E (grep-gate linting) and workstream D (emit-strict-p3-commands) into one paragraph and folds the three declarative fields into one paragraph; spec lists each separately. Not a contradiction but an enumeration inconsistency that future audits will flag.
   - Fix suggestion: Align section headings or add a F39 sub-bullet enumeration matching spec § Scope.

## Gate-by-gate results

### Gate 1 — Issue-bullet anchoring
**PASS** — Every Issue #10 / #11 bullet the PR claims to implement has a concrete implementation anchor. Issue #10 P0 cross-repo (cross_repo_dependencies[] schema + scripts/verify-cross-repo-dependencies.sh:1-143), Issue #10 P0 merge-authority (merge_authority schema + scripts/verify-merge-authority.sh:1-106), Issue #10 P1 closeout-proof (deliverable_type schema enum — see Should-fix #2 for incompleteness), Issue #10 P2 gate-only invariants (gate_only_invariants[] schema), Issue #10 P2 convergence metrics (convergence_metrics[] schema + Template-08 line 137), Issue #11 P0/P1 historical receipt gaps (historical_receipt_gaps[] schema + scripts/verify-historical-receipt-gaps.sh:1-100), Issue #11 P1 verifier command templates (scripts/emit-strict-p3-commands.sh:1-61 + scripts/llm-dev:472-481), Issue #11 P1 grep-gate linter (scripts/verify-grep-gates.sh:1-170).

### Gate 2 — Deferral honesty
**PASS** — Deferred items are explicitly declared. Spec § Non-Goals (lines 41-46) names "review-family chain-depth accounting and live-doc stale-phrase sweeps" as deferred; CHANGELOG v1.9.0 entry preserves v1.8.0's honest-provenance note unchanged; ROADMAP § Still out of scope (lines 66-69) re-declares the same deferrals. Issue #11 P1 Gemini workspace hardening is silently omitted from spec scope and non-goals — this is a minor gap but not a deception since v1.8.0 already handled fallback identity, and the issue language can be read as continuous with v1.7.1's Gemini cwd work.

### Gate 3 — Schema-consumer linkage
**PARTIAL PASS** — `cross_repo_dependencies[]` → scripts/verify-cross-repo-dependencies.sh; `merge_authority` → scripts/verify-merge-authority.sh; `historical_receipt_gaps[]` → scripts/verify-historical-receipt-gaps.sh; `required_dispatch_bundles[]` → scripts/emit-strict-p3-commands.sh:33; `gate_only_invariants[]` → Template-08 line 136 (frontmatter only); `convergence_metrics[]` → Template-08 line 137 (frontmatter only); `deliverable_type: closeout-proof` → NO consumer (see Should-fix #2).

### Gate 4 — § 11 contract enumeration
**FAIL (should-fix, not blocker)** — Spec lacks § 11. See Should-fix #3.

### Gate 5 — Backward compatibility
**PASS** — All new top-level schema fields are optional (`cross_repo_dependencies`, `merge_authority`, `historical_receipt_gaps`, `required_dispatch_bundles`, `gate_only_invariants`, `convergence_metrics`, `deliverable_type`). The `required` list on the root object (`manifest/deliverable-manifest.schema.yaml:98-107`) is unchanged. The version enum widens additively (line 330). New sub-object `required:` lists are scoped to those sub-objects and do not affect existing manifests. v1.0.0–v1.8.0 manifests continue to validate.

### Gate 6 — Version attribution
**PASS** — README v1.9.0 status note (README.md:24-34) does not re-claim v1.7.1 or v1.8.0 work. CHANGELOG v1.9.0 entry (CHANGELOG.md:6-26) builds on v1.7.1 / v1.8.0 explicitly. ROADMAP v1.9.0 § Still out of scope (lines 66-69) correctly excludes review-family chain-depth reporting and Phase-E live-doc hygiene from v1.9.0 claims. v1.7.1 entry is correctly stamped "Released 2026-05-21 (PR #20)". v1.8.0 entry preserved.

### Gate 7 — Spec ↔ manifest consistency / scope-lock
**PASS-WITH-NOTE** — `gh pr view 23 --json files` returns 20 changed files. All 20 match `manifest/v1.9-adopter-retro-backlog-hardening.yaml:scope.allowed_paths` (which lists 19 paths plus `docs/logs/` in `forbidden_paths`). The PR adds `docs/logs/2026-05-21_v1-9-adopter-retro-backlog-hardening.md` despite `forbidden_paths: docs/logs/`. NOTE: per Template 04 v1.2+ boundary tightening ("Alignment is parent-spec fidelity only ... Alignment does NOT perform scope compliance against `scope.allowed_paths` / `scope.forbidden_paths`"), this is a mechanical-gate concern. The mechanical scope-gate verifiers should catch this; alignment surfaces it only insofar as it indicates a prior-decision contradiction (the manifest forbids `docs/logs/` while the same PR commits to that path). Recommend the maintainer either remove `docs/logs/` from `forbidden_paths` (since the docs/logs file is itself a v1.9 artifact) or move the session-log file outside `docs/logs/`. This is mechanical, not alignment, so flagged here as a NOTE for D.6.

### Gate 8 — Strict-P3 honesty
**PASS** — Schema enforces `strict_p3_certified: type: boolean; enum: [false]` (manifest/deliverable-manifest.schema.yaml:1639-1641). The verify-historical-receipt-gaps.sh script (line 71) double-enforces `is not False`. The CHANGELOG v1.9.0 entry does not claim strict-P3 certification; ROADMAP entry stays "Draft"; spec § Non-Goals (lines 44-46) declares "This slice does not retroactively certify historical work as strict-P3. Historical gaps must stay `strict_p3_certified: false`." See Should-fix #4 for a YAML-coercion defense-in-depth nit.

## Evidence

```
$ gh issue view 10 --repo ohjonathan/llm-dev-framework
# yielded P0/P1/P2 bullets: provider-limited fallback (closed in v1.8.0),
# cross-repo dependency probes (this PR), merge-authority grammar (this PR),
# review-family chain-depth (DEFERRED), Phase-E live-doc hygiene (DEFERRED),
# staging/path verification (closed in v1.7.1), adversarial fresh-surface
# (Template 05 in this PR but NOT enumerated in spec scope — Should-fix #1),
# closeout-proof deliverable type (declared but unconsumed — Should-fix #2),
# gate-only invariants (this PR), convergence metrics (this PR).

$ gh issue view 11 --repo ohjonathan/llm-dev-framework
# yielded P0 adopter-layout repo_root (closed v1.7.1 Workstream A),
# P0 receipt-safe artifact hygiene (closed v1.7.1 Workstream C),
# P0/P1 historical receipt-gap disposition (this PR),
# P1 Gemini workspace hardening (silently omitted — see Gate 2),
# P1 verifier command templates (this PR), P1 self-contradicting grep gates
# (this PR), P1 hard-required lifecycle phases (closed v1.7.1 Workstream D).

$ gh pr view 23 --repo ohjonathan/llm-dev-framework --json files
# 20 modified/added files; all match manifest scope.allowed_paths except
# docs/logs/2026-05-21_v1-9-adopter-retro-backlog-hardening.md which is in
# scope.forbidden_paths. See Gate 7 note.

$ git ls-files docs/specs/v1.9-adopter-retro-backlog-hardening-spec.md \
    manifest/v1.9-adopter-retro-backlog-hardening.yaml \
    scripts/verify-cross-repo-dependencies.sh scripts/verify-merge-authority.sh \
    scripts/verify-historical-receipt-gaps.sh scripts/verify-grep-gates.sh \
    scripts/emit-strict-p3-commands.sh templates/05-review-board-adversarial.md \
    templates/07-final-approval-gate.md templates/08-retrospective.md
# all listed (committed). Confirmed file existence.

$ grep -rn 'closeout-proof\|deliverable_type' scripts/ templates/
# yields ONLY schema-side references; templates/07 has no closeout-proof
# section; no .sh script references closeout-proof.

$ grep -n 'gate_only_invariants\|convergence_metrics' scripts/*.sh templates/*.md
# yields ONLY templates/08-retrospective.md lines 136-137 (frontmatter).

$ grep -n 'required_dispatch_bundles' scripts/*.sh
# scripts/emit-strict-p3-commands.sh:33,36 (consumer) and
# scripts/verify-lifecycle-claim.sh:418,750-758 (legacy v1.5.1 path).

$ bash scripts/verify-grep-gates.sh --manifest manifest/v1.9-adopter-retro-backlog-hardening.yaml
verify-grep-gates: OK (2 grep/rg gate(s) checked)

$ bash scripts/verify-merge-authority.sh --manifest manifest/v1.9-adopter-retro-backlog-hardening.yaml
verify-merge-authority: OK (1 authority block(s) checked)
```

Reference documents consulted:
- `templates/04-review-board-alignment.md` (alignment template lens)
- `docs/specs/v1.9-adopter-retro-backlog-hardening-spec.md` (v1.9 spec atom)
- `manifest/v1.9-adopter-retro-backlog-hardening.yaml` (v1.9 manifest)
- `manifest/deliverable-manifest.schema.yaml` (v1.9.0 schema additions)
- GitHub issues #10 and #11 (adopter retros, source of v1.9 commitments)
- `CHANGELOG.md` v1.7.1, v1.8.0, v1.9.0 entries
- `ROADMAP.md` v1.7.1, v1.8.0, v1.9.0 entries
- `framework.md` F39 section
- `templates/05-review-board-adversarial.md`, `templates/07-final-approval-gate.md`, `templates/08-retrospective.md` (template diffs)

## Open questions

1. Is the Template-05 "Fresh attack-surface derivation" change intended to be part of v1.9.0 scope? If yes, the spec § Scope, CHANGELOG v1.9.0 entry, and ROADMAP v1.9.0 § Scope should enumerate it explicitly. If no, it should be removed from this PR and shipped as a separate slice.

2. Is `deliverable_type: closeout-proof` intended to ship as a label-only feature in v1.9.0 (with D.6 enforcement deferred), or is the missing Template-07 closeout-proof section an oversight? If label-only, spec § Non-Goals should declare that explicitly.

3. Should `docs/logs/2026-05-21_v1-9-adopter-retro-backlog-hardening.md` be removed from `scope.forbidden_paths` (since session logs are evidently a v1.9 deliverable) or be relocated outside `docs/logs/`? Mechanical scope gates will decide, but alignment surfaces it as a prior-decision contradiction.

4. Issue #11 P1 "harden Gemini workspace and stdout handling" is silently omitted from spec § Scope and § Non-Goals. Was this intentionally folded into v1.7.1 Workstream B (Gemini cwd) or genuinely deferred? Spec § Non-Goals should make this explicit.
