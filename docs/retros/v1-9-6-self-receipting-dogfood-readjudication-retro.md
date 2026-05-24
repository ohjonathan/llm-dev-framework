---
id: v1-9-6-self-receipting-dogfood-readjudication-retro
deliverable_id: v1-9-6-self-receipting-dogfood-readjudication
type: log
status: complete
date: 2026-05-23
target_release: v1.9.6
---

# v1.9.6 — Self-Receipting Dogfood Re-Adjudication Retro

## 1. Goal

Close the v1.9.5 dogfood caveat (same-family claude D.5 verifier) by
running a cross-family Gemini D.5 rerun on v1.9.5 evidence, AND
decide the deferred provider-equality vs family-equality question
for the orchestrator-artifact re-adjudication overlap rule.

## 2. Outcome

Both gaps closed.

- **v1.9.5 dogfood caveat closed.** Gemini (`gemini-3.1-pro-preview`)
  re-verified the v1.9.5 D.5 evidence categories under a non-claude
  family. Six-of-six approval with specific exit-code and diagnostic
  citations. The re-adjudication candidate
  `ra-v195-claude-self-d5-verifier` is closed. The v1.9.5 release tag
  is NOT rewritten — the rerun is post-release evidence at
  [`review-board/v1-9-5-framework-slice-self-receipting-D.5-gemini-verifier-rerun-v1.9.6.md`](../../review-board/v1-9-5-framework-slice-self-receipting-D.5-gemini-verifier-rerun-v1.9.6.md).

- **Doctrine widened to provider-equality.** The orchestrator-artifact
  re-adjudication overlap rule at
  [`scripts/verify-lifecycle.sh:3219-3228`](../../scripts/verify-lifecycle.sh:3219)
  switches from `fam in d2_d5_families` to
  `any(same_provider(fam, rf) for rf in d2_d5_families)`.
  Version-gated on `manifest_version >= "1.9.6"` so v1.9.5 evidence
  stays valid under the rule it was authored against.

- **Frontmatter contract clarified.** Spec §4 documents that
  orchestrator_artifact frontmatter validation intentionally checks
  only `deliverable_id` + `phase` (not `role` + `author_family`).
  Documentation-only.

- **v1.9.6 lifecycle is genuinely cross-family.** D.2 ran real
  `codex exec` (gpt-5.5) for peer / alignment / adversarial; D.5 ran
  real `gemini -p` (gemini-3.1-pro-preview). NO operator-execution
  fallback was needed. The v1.9.6 D.6 carries no operator-judged
  same-family caveat.

Final status emitted:

```
v1-9-6-self-receipting-dogfood-readjudication: provider_limited_fallback_complete; v1.9.5 dogfood re-adjudication closed; strict P3 not certified; maintainer release actions deferred
```

## 3. What went well

- **Real cross-family dispatch.** The v1.9.3 / v1.9.4 / v1.9.5
  host-classifier carry-forward did not apply this slice. Both codex
  and gemini CLI worked first-try.
- **Version-gating is cleaner than fixture forward-porting.** The
  plan initially considered updating v1.9.5 fixtures to add
  `re_adjudication_ref` everywhere. The audit (Task #1) revealed all
  10+ fixtures would need re-jiggering. Pivoting to version-gating
  (in-pattern with the existing `v171_required_phase_clarity` gate)
  preserved v1.9.5 evidence semantics and kept the slice narrow.
- **Codex D.2 found a real bug.** The alignment lens (F1-ALIGN)
  caught a miswired manifest cardinality_assertion — the load-bearing
  `same_provider` claim's grep window was too narrow. D.4 closed it.
  This is exactly what alignment review is for, and the real dispatch
  found it rather than waiting on adversarial review.

## 4. What broke

- **First v1.9.6 fixture build needed two iterations.** The
  `cross-provider-no-rule-fire` fixture initially had D.2 peer +
  adversarial as claude-sonnet (matching v1.9.5 default), which kept
  claude-sonnet in `d2_d5_families` and made the rule fire. Required
  swapping D.2 to all-gemini (with codex + gpt blocked) and adjusting
  `blocked_family_ref` per-receipt. Caught immediately by running
  each fixture under verify-lifecycle; iteration cost ~10 min.
- **The miswired cardinality_assertion landed in the manifest
  unnoticed by me.** I authored the assertion but didn't run it.
  Codex alignment caught it on first dispatch. Doctrine: every
  cardinality_assertion command should be runnable in isolation
  before the manifest goes to D.2.

## 5. Surprises

- **PR #38 review caught a silent-skip in `verify-gate-commands.sh`.**
  Maintainer review showed only 8 rows executed against the v1.9.6
  manifest (7 cardinality + `G-test-1`), while the YAML declares 15
  (7 cardinality + 8 gate prerequisites). Root cause: the loop at
  [`scripts/verify-gate-commands.sh:213`](../../scripts/verify-gate-commands.sh:213)
  redirects `rows_file` onto stdin, and `eval "$cmd"` at line 118
  inherits that stdin — any command that reads stdin (here, sub-tools
  invoked by the first gate's `bash scripts/verify-all.sh`) consumes
  the rows file, advancing the read position so subsequent loop
  iterations silently hit EOF. Fixed in-PR with a one-line
  `</dev/null` on the `eval` invocation. Post-fix verifier reports 15
  PASS for the v1.9.6 manifest. Not a v1.9.6-introduced regression;
  this is a pre-existing latent bug whose impact only became visible
  when v1.9.6 ordered a stdin-consuming gate first.

- **`_ver_tuple()` returns `(0,0,0)` for unparseable semver.** This
  silently downgrades every version-gated rule for any manifest with
  a malformed `manifest_version` (e.g., `"1.9.6-rc1"`, `"v1.9.6"`).
  Caught by codex adversarial (F1-ADV). The canonical pipeline
  protects against this (`verify-schema.sh` rejects out-of-enum
  values before `verify-lifecycle.sh` runs), but the verifier in
  isolation would downgrade rather than fail closed. Pre-existing,
  not v1.9.6-introduced. v1.9.7 candidate.
- **Queue-item integrity is delegated.** `verify-lifecycle.sh`
  checks that `re_adjudication_ref` resolves to a queue id; whether
  the queue item's `blocked_family_ref` is real is checked by
  `verify-re-adjudication.sh`. Operators running only
  `verify-lifecycle.sh` could be fooled. F2-ADV, deferred. Mitigation
  today: `verify-all.sh` runs both.
- **Gemini's verdict format is conversational but lifts specific
  evidence.** Gemini's six-of-six approvals quoted exact exit codes
  and diagnostic strings ("`verify-all: PASSED`", "exit=0",
  "`orchestrator-artifact-required-under-v3`"). This is the
  "honest dispatch" failure mode the orchestrator prompt's risks
  section was worried about — Gemini did NOT 4o-rubberstamp. Good
  signal that the prompt design (evidence-then-attestation) works.

## 6. Concrete v(N+1) recommendations (ranked)

0. **Harden `_ver_tuple()` against malformed semver (F1-ADV).**
   Target: `scripts/verify-lifecycle.sh:1065-1074`. Change: either
   accept `1.9.6-rc1`-style prerelease suffixes by stripping at the
   first non-digit, or fail closed with a "manifest_version
   unparseable" diagnostic. Rationale: codex adversarial flagged
   this as a silent downgrade vector; documenting "schema gates
   protect this" is insufficient when adopters can run
   `verify-lifecycle.sh` standalone.

1. **Either fold queue-item integrity into `verify-lifecycle.sh` or
   make `verify-re-adjudication.sh` a hard prerequisite (F2-ADV).**
   Target: layering between the two verifiers. Change: pick one —
   the operator-experience footgun is that running only
   `verify-lifecycle.sh` PASSES an inventory with fabricated
   `blocked_family_ref` values, deferring catch to
   `verify-re-adjudication.sh`. Rationale: codex adversarial
   identified this as exploitable; the current mitigation
   (`verify-all.sh` runs both) is insufficient for standalone
   verifier use.

2. **Author transcript-anchoring doctrine for cross-family dispatch
   artifacts (F3-ADV).** Target: a doctrine note in
   `templates/15-verifier.md` or a new `templates/16-cross-family-
   dispatch.md`. Change: codify that transcript SHA-256s in
   frontmatter are tamper-evidence only, anchored by git history +
   operator discipline, and that cross-family dispatch artifacts
   MUST be authored on a branch and committed under git from
   creation. Rationale: F3-ADV correctly noted the SHA-256s in
   v1.9.6 transcripts are tamper-evidence, not anti-forgery; the
   doctrine should be explicit.

3. **Add `--allow-warn` + v3 + legacy `p3_exception` compatibility
   regression-guard fixture.** Carried forward from v1.9.5 retro
   item still unbuilt in v1.9.6. Strict-P3 path requires
   verify-family-dispatch.sh-shaped dispatch files; deferred again
   per scope-split. v1.9.7 candidate.

4. **Codify `supersedes` / `defers_to` template sections in 07/08.**
   Carried forward from v1.9.5 retro item #6 (originally v1.9.4
   retro item). Deferred again. v1.9.7 candidate.

5. **Cross-template consistency verifier for D.6 prose vs manifest
   command bodies.** Carried forward from v1.9.5 retro. Deferred
   again. v1.9.7 candidate.

## 7. Deferred follow-ups (v1.9.7 candidates)

| ID | Description | Source | Status |
|---|---|---|---|
| F1-ADV | `_ver_tuple()` hardening against malformed semver | codex D.2 adversarial | deferred |
| F2-ADV | Queue-item integrity layering between verify-lifecycle + verify-re-adjudication | codex D.2 adversarial | deferred |
| F3-ADV | Cross-family dispatch transcript-anchoring doctrine | codex D.2 adversarial | deferred |
| allow-warn-v3-legacy-p3-exception | regression-guard fixture for v3 + legacy p3_exception under `--allow-warn` | v1.9.5 retro deferred | still deferred |
| supersedes-defers-to-template | codify template 07/08 sections for inter-slice deferral chains | v1.9.4 retro item #6 (carried forward through v1.9.5) | still deferred |
| cross-template-consistency-verifier | gate that D.6 gate prose matches manifest command bodies | v1.9.5 retro | still deferred |
| issue-26 | automate review-family chain-depth reporting | v1.9.5 retro / [GitHub #26](https://github.com/ohjonathan/llm-dev-framework/issues/26) | still deferred (v1.10.0 candidate) |
| issue-27 | live-doc stale-phrase sweep | v1.9.5 retro / [GitHub #27](https://github.com/ohjonathan/llm-dev-framework/issues/27) | still deferred (v1.10.0 candidate) |

## 8. Impacts

- **Codebase.** Three modified files (verify-lifecycle.sh,
  verify-all.sh, deliverable-manifest.schema.yaml). Eight new
  artifacts (spec, tracker, manifest, two D.5 Gemini artifacts, D.6
  gate, retro, D.4 fix-summary). Three D.2 codex artifacts. Three
  new fixtures (~3MB of YAML + .md). Two transcript directories
  (gemini + codex) for hash-bound dispatch evidence.
- **Verifier semantics.** Provider-equality is the new doctrine for
  the re-adjudication overlap rule, version-gated. Future framework
  slices (v1.9.7+) MUST honor the widened rule.
- **v1.9.5 release.** Tag and release body untouched. Caveat closed
  by post-release evidence.
- **Open issues.** #26 and #27 remain open as v1.10.0 candidates per
  the orchestrator prompt's scope policy.

## 9. Testing

- `bash scripts/verify-all.sh` — PASSED. All 11 v1.9.5 fixtures + 3
  new v1.9.6 fixtures green.
- `bash scripts/verify-schema.sh --manifest manifest/v1.9.6-self-receipting-dogfood-readjudication.yaml` — OK.
- `bash scripts/verify-re-adjudication.sh manifest/v1.9.6-self-receipting-dogfood-readjudication.yaml` — PASS (queue size 0, vacuous).
- Strict-P3 regression spotcheck on issue-5 production fixture — unchanged.
- D.4 fix verification: the load-bearing cardinality_assertion now returns `1` (was `0`).

## 10. Self-receipting status (framework slices, v1.9.5+)

v1.9.6 does NOT dogfood the `orchestrator_artifacts[]` v3 inventory
on its own bytes. Rationale: the slice's lifecycle artifacts are
recommendation-only, and the convention's load-bearing claim is
already proven by the v1.9.5 fixture set + the new v1.9.6 fixtures.
Building a v3 inventory for v1.9.6's own slice would test the
convention re-stamping under `manifest_version: "1.9.6"`, which the
v1.9.6 fixtures already cover under controlled conditions.
