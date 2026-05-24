---
id: v1-9-6-self-receipting-dogfood-readjudication-D.6-orchestrator-gate
deliverable_id: v1-9-6-self-receipting-dogfood-readjudication
phase: D.6
role: final-approval
author_family: claude
status: completed
certification_statement: provider_limited_fallback_complete
strict_p3_certified: false
v195_dogfood_closure: closed_by_gemini_cross_family_rerun
captured_at: 2026-05-24T00:00:00Z
closes_re_adjudication:
  - ra-v195-claude-self-d5-verifier
defers_to_v197:
  - F1-ADV-manifest-version-semver-tolerance
  - F2-ADV-queue-integrity-layering
  - F3-ADV-transcript-sha-semantics
  - allow-warn-v3-legacy-p3-exception-fixture
  - supersedes-defers-to-template-section-codification
  - cross-template-consistency-verifier
  - issue-26-review-family-chain-depth-reporting
  - issue-27-live-doc-stale-phrase-sweep
---

# D.6 Final-Approval Gate — v1.9.6 Self-Receipting Dogfood Re-Adjudication

## Certification statement

**`provider_limited_fallback_complete`** for the v1.9.6 self-
receipting dogfood re-adjudication slice.

The v1.9.6 lifecycle is genuinely cross-family:

| Slot | Family | Notes |
|---|---|---|
| Author (Phase A / C / E) | claude | orchestrator family |
| D.2 peer | codex (gpt-5.5) | real `codex exec` dispatch, no operator-execution |
| D.2 alignment | codex (gpt-5.5) | real `codex exec` dispatch |
| D.2 adversarial | codex (gpt-5.5) | real `codex exec` dispatch |
| D.5 verifier | gemini (gemini-3.1-pro-preview) | real `gemini -p` dispatch — cross-family wrt claude orchestrator |

`same_provider("claude", "codex")` → False; `same_provider("claude",
"gemini")` → False. The v1.9.6 D.5 carries **no operator-judged
same-family caveat**.

Strict-P3 is **NOT** certified for v1.9.6. The slice operates under
`framework-lifecycle` mode with `merge_authority: recommendation_only`.
Strict-P3 was not in scope.

## v1.9.5 dogfood re-adjudication closure

The v1.9.5 D.6 gate's operator-judged same-family caveat — recorded
in the v1.9.5 retro's "Deferred follow-ups" as re-adjudication
candidate `ra-v195-claude-self-d5-verifier` — is **closed** by the
post-release Gemini cross-family rerun at
[`v1-9-5-framework-slice-self-receipting-D.5-gemini-verifier-rerun-v1.9.6.md`](v1-9-5-framework-slice-self-receipting-D.5-gemini-verifier-rerun-v1.9.6.md).

Gemini approved all six v1.9.5 evidence categories (E1–E6) with
specific exit-code and diagnostic citations. The verdict was
`Approve` with certification level `provider_limited_fallback_complete`
and explicit cross-family attestation.

The v1.9.5 release tag is **not** rewritten by this closure. The
rerun is post-release evidence; v1.9.5 stays released as-is.

## Doctrine widening: provider-equality

The orchestrator-artifact re-adjudication overlap rule is widened
from exact family equality (`fam in d2_d5_families`) to provider
equality (`any(same_provider(fam, rf) for rf in d2_d5_families)`) at
[`scripts/verify-lifecycle.sh:3219-3228`](../scripts/verify-lifecycle.sh:3219).
The widened rule is version-gated on
`_ver_tuple(manifest_version) >= (1, 9, 6)` at
[`scripts/verify-lifecycle.sh:3299`](../scripts/verify-lifecycle.sh:3299).

Pre-v1.9.6 manifests continue to use family-equality; the v1.9.5
fixture suite is regression-clean.

The `claude-opus` author + `claude-sonnet` D.5 case the v1.9.5 retro
flagged now fires the rule under provider-equality. Fixture
`examples/v1_9_6-self-receipting-dogfood-fixtures/manifest-v196-provider-equality-fires-without-ref.yaml`
demonstrates the fail-before; the `passes-with-ref` companion
demonstrates the pass-after; `cross-provider-no-rule-fire`
demonstrates the rule does not fire when D.2/D.5 receipts are a
clean cross-provider set.

## Frontmatter contract clarification

The v1.9.5 spec §4.2 ambiguity ('does orchestrator_artifact
frontmatter validation check `role` and `author_family`?') is closed
by [v1.9.6 spec §4](../docs/specs/v1.9.6-self-receipting-dogfood-readjudication-spec.md).
The narrower check (only `deliverable_id` + `phase` validated on
artifact frontmatter) is intentional and documented. No code change.

## Phase D dispatch summary

| Lens | Family | Verdict | Findings |
|---|---|---|---|
| codex peer | codex (gpt-5.5) | Approve | none |
| codex alignment | codex (gpt-5.5) | Request Further Fixes | F1-ALIGN (closed in D.4) |
| codex adversarial | codex (gpt-5.5) | Request Further Fixes | F1/F2/F3-ADV (deferred to v1.9.7) |
| gemini D.5 verifier | gemini (gemini-3.1-pro-preview) | Approve | none |
| gemini D.5 verifier (v1.9.5 rerun) | gemini (gemini-3.1-pro-preview) | Approve | none |

The codex D.2 dispatches were REAL — not operator-executed. The
v1.9.5 host-classifier carry-forward did NOT apply to v1.9.6: codex
CLI dispatch succeeded for all three lenses with concrete code-cited
findings (one slice-level, three v1.9.7-deferred).

## D.4 fix-summary

One fix landed in D.4: F1-ALIGN closure
([D.4 artifact](v1-9-6-self-receipting-dogfood-readjudication-D.4-fix-summary.md)).
The manifest's cardinality_assertion grep window for the load-
bearing `same_provider` claim was widened (`-B 2` → `-B 12`) and the
grep target tightened to the exact widened-rule expression. The
assertion now returns `1` (was `0`).

F1-ADV / F2-ADV / F3-ADV are deferred to v1.9.7 as pre-existing
framework-level layering concerns, not regressions introduced by
v1.9.6.

## Validation outcomes (post-D.4)

| Command | Result |
|---|---|
| `bash scripts/verify-all.sh` | exit 0, `verify-all: PASSED` (all v1.9.5 + v1.9.6 fixtures green) |
| `bash scripts/verify-schema.sh --manifest manifest/v1.9.6-self-receipting-dogfood-readjudication.yaml` | exit 0, `verify-schema: OK (1 manifests validated)` |
| `bash scripts/verify-re-adjudication.sh manifest/v1.9.6-self-receipting-dogfood-readjudication.yaml` | exit 0, `verify-re-adjudication: PASS — queue has 0 item(s)` |
| `bash scripts/verify-lifecycle.sh manifest/issue-5-lifecycle-receipts.yaml --mode strict-p3` | exit 0, `verify-lifecycle: status=strict_p3_review_complete` |

## Required acceptance evidence (D.6 checklist)

1. **v1.9.5 D.5 rerun produced.** Yes — Gemini, six-of-six Approve, hash-bound transcripts. ✓
2. **`ra-v195-claude-self-d5-verifier` closed.** Yes — closed by the rerun artifact. ✓
3. **Provider equality vs family equality chosen.** Provider equality, version-gated. Fixtures fail-before / pass-after / cross-provider-no-fire. ✓
4. **Frontmatter contract clarified.** Yes — spec §4. ✓
5. **Strict-P3 certified for v1.9.6.** No — explicitly out of scope. ✓
6. **v1.9.5 deferred items remaining.** Listed in retro under "Deferred to v1.9.7". ✓

## Mechanical backing (orchestrator_artifact sha index)

(v1.9.6 itself does not dogfood the orchestrator_artifacts[]
inventory — the spec § 6 AC table refers to fixture-only proof. The
slice's own inventory is recorded by `ontos log` rather than via a
v3 receipt inventory; this is consistent with the recommendation-only
framework-lifecycle mode and the v1.9.5 precedent.)

## Verdict

**Approve.** v1.9.6 ships:

- v1.9.5 dogfood caveat closed by cross-family Gemini D.5 rerun.
- Provider-equality rule widening landed, version-gated, fixture-tested.
- Frontmatter contract clarified.
- D.4 closed the one in-slice alignment finding.
- F1/F2/F3-ADV deferred to v1.9.7 with concrete remediation paths.

`merge_authority: recommendation_only`. All maintainer release
actions (commit, tag, push, PR, release, issue closure) remain
deferred per the v1.9.6 orchestrator prompt's policy table.

## Final status

```
v1-9-6-self-receipting-dogfood-readjudication: provider_limited_fallback_complete; v1.9.5 dogfood re-adjudication closed; strict P3 not certified; maintainer release actions deferred
```
