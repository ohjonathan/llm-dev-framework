---
id: issue-3-provider-limited-fallback-handoffs-B.1-gemini-adversarial
deliverable_id: issue-3-provider-limited-fallback-handoffs
phase: B.1
role: adversarial
family: gemini
evidence_labels_used: [static-inspection]
status: completed
provider_limited_fallback: true
strict_p3_gap: "Strict cross-provider review-board dispatch is unavailable in the single Claude Code orchestrator session running this deliverable end-to-end."
canonical_p3_evidence: false
fallback_authorization_ref: "User implementation-orchestrator handoff prompt 2026-05-12 — explicit authorization of provider-limited-review-exception."
self_review: true
evidence_cap: static-inspection
---

> **⚠️ Provider-limited fallback artifact (warning-only, non-canonical P3 evidence).**
> Authored under `provider-limited-review-exception` per `User implementation-orchestrator handoff prompt 2026-05-12 — explicit authorization of provider-limited-review-exception.`
> Strict-P3 gap: `Strict cross-provider review-board dispatch is unavailable in the single Claude Code orchestrator session running this deliverable end-to-end.`
> This artifact is NOT external-family review evidence and does NOT certify framework strict-P3 closure.

# Adversarial Review — issue-3-provider-limited-fallback-handoffs / B.1 / gemini

**Family-diversity invariant (v1.2+).** The adversarial family `gemini` is provider-distinct from author family `claude-opus` (provider `gemini` ≠ provider `claude`). The cross-provider invariant is satisfied at the assignment level. However, under provider-limited fallback labeling the artifact is non-canonical P3 evidence (banner + `canonical_p3_evidence: false`); cross-provider authorship is preserved as warning-only structural property of the dispatch table.

## 1. Assumption attack

| Assumption | Why it might be wrong | Impact if wrong |
|------------|------------------------|-----------------|
| Adding optional frontmatter fields cannot weaken strict-P3 enforcement. | A future verifier could read `canonical_p3_evidence: false` and incorrectly conclude that a strict artifact is fallback if the field is silently flipped. The fix: strict artifacts MUST OMIT the field, not set it to `true`. | Subtle erosion of strict-P3 if a verifier is lazy about field presence vs value. The spec correctly says "absence is the strict default; setting it to `true` is a violation that mechanical verifiers reject" (§4.1), but Phase C must encode this in the verifier doctrine. |
| The 9-field checker can be greppy and still useful. | If the checker is too permissive (e.g., looking only for the string "fallback path"), an adversarial author could include the field name but not the substantive content. | A malformed handoff prompt could pass the checker. Mitigation: Phase C must make the checker pattern-aware — e.g., the "fallback path" section must mention the exact final-status string `provider_limited_fallback_complete`. |
| Same-provider adversarial halt continues to fire mechanically when the manifest declares `manifest_version: ≥ 1.2.0` and no fallback labeling. | Template 05's halt is at the worker prompt layer; if a worker ignores the halt instruction, the canonical verdict still has no mechanical check beyond `verify-lifecycle-claim.sh`'s `same-provider-adversarial` diagnostic. The diagnostic is correct, but it depends on the verdict's `family:` frontmatter being honest. | Under fallback, the diagnostic is gated by `--allow-warn`; the framework relies on the `p3_exception` block to authorize. Adversarial: an author who sets `provider_limited_fallback: true` and `family: codex` on what is actually a claude-authored review would bypass both the strict-mode halt and the warning-only gate. **This is exactly the threat model the spec assumes; it is not a new defect.** |

## 2. Failure mode analysis

| Failure | How it happens | Would we notice? |
|---------|----------------|-------------------|
| `canonical_p3_evidence: true` snuck into a fallback artifact's frontmatter | Author copy-paste error; verifier doesn't reject because the field is template-doctrine-only, not schema-enforced | **Maybe not**, depending on Phase C. Mitigation: Phase D.2 should add a regression check that grep'd for `canonical_p3_evidence: true` + `provider_limited_fallback: true` co-occurrence and FAILs. This is a SHOULD-FIX (X-1 below). |
| Bad fixture prompt passes the new checker because the checker is too permissive | Phase C checker uses single-keyword grep without context window | YES at fixture-time — the bad fixture must FAIL by construction; verify-all.sh wires this. But the checker shape itself is the load-bearing artifact. (X-2 below) |
| Strict-P3 reviewer rejects a fallback artifact citing missing fields (correct behavior) is misinterpreted by a future maintainer as a regression | Documentation gap | Possibly — the spec §7 and §8 risk row 4 already note this. Phase E retro should also note. (Minor; advisory only.) |
| Template 24 § 10.5 inserts a checklist that future Meta Orchestrator sessions ignore because the checklist lives in a section a casual reader skips | Section ordering — § 10 Halt catalog → § 10.5 → § 11 Final report — readers may scan only § 11 | LOW likelihood: Template 24's audience is orchestrators authoring kickoffs; they read § 11 (final report schema) and §1–9 (role / authority / scope / decision procedure). Inserting between § 10 and § 11 is correct. |

## 3. Diagram completeness attack

Spec §10.1 + §10.2 diagrams cover the four implementation-orchestrator entry paths (strict / fallback / stop-only / missing-field-via-checker-halt). Error paths checked:

- **Missing field caught by checker (§10.2 "missing field" branch):** present.
- **Checker passes a malformed handoff because checker is too permissive:** NOT shown — but this is an adversarial sub-case of "stop-only" rather than a primary path; covered by X-2 below.
- **Strict path attempted but partial CLI failure (e.g., only 2 of 3 families dispatchable):** NOT shown in §10.2 — the diagram treats strict vs fallback as binary. Recommend Phase C documentation note (NOT a diagram change): "Partial strict dispatch is fallback by definition; 2 of 3 family verdicts does not satisfy P3 floor."

No mismatch between prose and diagrams. The diagram-completeness gap is the partial-strict-dispatch case (advisory; see X-3 below).

## 4. Edge case inventory

| Input | Expected handling | Spec coverage |
|-------|-------------------|---------------|
| Handoff prompt with all 9 fields but vacuous content (e.g., "Final response status language: TBD") | Should FAIL the checker | NOT explicit in spec §4.9. The "good" fixture covers populated content; the "bad" fixture covers missing fields. A third negative case (placeholder content) is not modeled. (Minor; see X-4 below.) |
| Handoff prompt with all 9 fields but contradictory content (e.g., strict path declared AND fallback path declared with no decision logic) | The fields are present so checker would PASS | Spec §4.9 checker is presence-based; semantic contradiction is out of scope. **Acceptable** — the checker is a structural gate, not a semantic validator. |
| Fallback artifact with banner but no frontmatter fields (or vice versa) | Inconsistent state | Spec §4.2 banner is "mandatory on every fallback artifact"; §4.1 says frontmatter is "added to templates" — so both ship together via template doctrine. Inconsistent in-the-wild artifacts would be caught by Phase D.2's grep audit. |
| Empty / zero-length prompt file passed to the checker | Should FAIL the checker | Implicit — a missing field is missing; checker should report. Should be exit 1 not exit 64. (Advisory.) |
| Symlinks / unreadable file passed to the checker | Should exit 64 (usage error) | Standard error handling; covered by §6.2 test row "Missing file → exit 1 or 64". |

## 5. Security surface

This is doctrine + template + script work. Security surface is minimal:

- **Shell injection in the new checker script** — `check-meta-orchestrator-handoff.sh` reads a user-supplied file path. If Phase C uses unquoted variable expansion (e.g., `cat $1` instead of `cat "$1"`), filename injection is possible. **Phase C requirement: shellcheck-clean script (consistent with the rest of `scripts/`).** Mitigation: verify-all.sh already runs `verify-shellcheck.sh`; the new script is auto-covered.
- **No new credentials, secrets, or network surface.** The deliverable is local-doctrine work.
- **No new schema fields that change manifest trust boundary.** Manifest schema is unchanged.

## 6. Blind-spot identification

The author (claude-opus) is the same family that produced the v1.5.0 industrialized-adopter-onboarding fallback artifacts that motivated this issue. **Self-review caveat applies** — declared in the manifest's `self_review_caveats[]` block.

The most likely blind spot: the author may under-specify the checker's pattern-detection logic because the author intuitively knows what "fallback path" means. An external reviewer (this adversarial lens, in fallback mode) cannot fully audit the checker without running it. **Phase D.2 + D.5 verifier dispatch is the load-bearing safety net here.**

A second blind spot: the spec correctly preserves strict-P3 enforcement but does NOT add a grep-based regression test that scans ALL existing fallback artifacts to confirm they consistently use the new canonical fields. This is acceptable scope-management (§7 Migration / Compatibility explicitly excludes retroactive rewriting), but future deliverables that lean on this doctrine should plan that scan.

## 7. Risk-assessment override

Author rating: **low-medium.**

Adversarial rating: **low-medium agreed.**

The deliverable is doctrine and small script/fixture surface. The main risk vectors (X-1 / X-2 below) are both Phase C implementation discipline, not spec defects. Risk rating is honest.

## 8. Issues found

### Blocking (Critical)

None.

### Should-fix (Major)

| ID | Description | Location | Evidence | Reproduction | Observed vs expected | Suggested action |
|----|-------------|----------|----------|--------------|----------------------|------------------|
| X-1 | Spec does not require a verifier-side regression check that `canonical_p3_evidence: true` co-occurring with `provider_limited_fallback: true` is REJECTED. The doctrine rule is correct (§4.1: "setting it to `true` is a violation that mechanical verifiers reject") but the spec does not commit to a Phase C verifier-side check. | spec §4.1 | static-inspection | Read §4.1 last bullet; mechanical-enforcement clause is implicit. | Doctrine says verifier rejects; spec doesn't ship a verifier. | Phase C — at minimum, the verify-frontmatter.sh or a documented grep clause in template 06 / 15's verifier scaffolding doctrine must mention this. The minimum bar is a grep clause documented in the consolidator/verifier templates such that `canonical_p3_evidence: true` + `provider_limited_fallback: true` co-occurring in any artifact's frontmatter is a documented INVALID state that future verifier scripts can detect. Mechanical script-side enforcement is acceptable to defer; doctrine + grep clause is required. |
| X-2 | Spec §4.9 checker says "case-insensitive multi-pattern matching" but does not specify pattern strength. A permissive checker could pass a "good" fixture that omits the substantive `provider_limited_fallback_complete` final-status string. | spec §4.9 | static-inspection | Read §4.9; pattern-strength criteria unstated. | Checker grep patterns are not specified. | Phase C — the checker should require BOTH (a) a section/heading or field name for each of the 9 fields AND (b) one substantive content marker per field (e.g., the "provider-limited fallback path" field must include the literal string `provider_limited_fallback_complete` for the final-status segment). Document the canonical patterns in the script header comments and reference them from Template 24 § 10.5. |
| X-3 | Spec §10.2 sequence diagram treats strict-vs-fallback as binary; partial-strict-dispatch (some families dispatchable, others not) is not modeled. | spec §10.2 | static-inspection | Read §10.2; no partial-strict branch. | Sequence diagram has 4 branches; partial-strict not among them. | Phase C — add a one-paragraph note in framework.md § P3 Provider-limited review exception block, OR in Template 24 § 10.5 Provider-limited fallback path field guidance, clarifying that "partial strict dispatch (fewer than 3 dispatchable non-author families) is fallback by definition." This closes the implementation orchestrator's interpretation gap. |

### Minor

| ID | Description | Location | Evidence | Reproduction | Observed vs expected | Suggested action |
|----|-------------|----------|----------|--------------|----------------------|------------------|
| X-4 | Spec §6.2 test matrix covers good/bad/missing-arg/missing-file but not "all 9 fields present with placeholder content (e.g., `TBD`)." | spec §6.2 | static-inspection | Read §6.2; placeholder-content test missing. | 4 test rows; 5th (placeholder content) absent. | Optional — phase C may add a third fixture `examples/meta-orchestrator-handoff/bad-placeholder-content.md` that has all 9 field headings but content like "TBD" or "TODO". Acceptable to defer to a follow-up if Phase C scope is tight. |

## 9. Watch-item re-attestation

| Lens invariant | Status | Evidence |
|----------------|--------|----------|
| Provider-limited fallback labeling must never be claimed as strict P3 | CLEAN | Spec §4.3 + §4.7 + §6.3 fixture regression all preserve strict-mode rejection. X-1 strengthens enforcement at Phase C; the spec doctrine is correct. |
| Same-provider adversarial halt preserved for strict mode | CLEAN | Spec §4.3. Same-provider adversarial under fallback is explicitly warning-only, non-canonical (no rule relaxation). |
| Strict-P3 receipt regression fixtures unchanged | CLEAN | Spec §6.3 lists strict-happy + fallback-as-strict + provider-limited-exception-fixture.py as unchanged regression evidence. |

## 10. Verdict

Approve (with should-fix items X-1 + X-2 + X-3 addressed at Phase C; X-4 optional).

## 11. Notes

Adversarial review under fallback labeling: this artifact is warning-only, non-canonical P3 evidence. The findings are evidence-backed at the static-inspection class and surface real implementation-discipline risks the Phase C author should address. They are not blockers because the underlying spec doctrine is correct; the gaps are at the Phase C enforcement layer.
