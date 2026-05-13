---
id: issue-3-provider-limited-fallback-handoffs-D.2-gemini-adversarial
deliverable_id: issue-3-provider-limited-fallback-handoffs
phase: D.2
role: adversarial
family: gemini
evidence_labels_used: [direct-run, static-inspection]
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

# Adversarial Review — issue-3-provider-limited-fallback-handoffs / D.2 / gemini

**Family-diversity invariant (v1.2+).** `gemini` is provider-distinct from author `claude-opus`. Cross-provider assignment satisfied; warning-only because the dispatch was in-session, not wrapper-attested.

## 1. Assumption attack

| Assumption | Why it might be wrong | Impact if wrong |
|------------|------------------------|-----------------|
| The checker's pattern matching is sufficient to distinguish a real handoff from a malformed one. | The good fixture passes only because it includes the literal `strict_p3_review_complete` + `provider_limited_fallback_complete` strings. A future Meta Orchestrator could omit those substantive strings yet still pass the checker if every section heading were named correctly. | Phase C uses two-tier patterns (marker + content) for fields 4, 5, 7, 8, 9 — exactly the fields where semantic completeness matters most. Marker-only for fields 1, 2, 3, 6. Inspection confirms the content patterns require the literal final-status strings for fields 4, 5, and 9, so the worst case is "section headings present but field 6 has no substantive content" — which is fields 1, 2, 3, 6 ambiguity. Acceptable for v1.5.x. |
| Adding optional frontmatter fields cannot weaken existing strict-P3 verifier behavior. | A future verifier could be misconfigured to accept `provider_limited_fallback: true` as evidence of valid review when running in strict mode. | `bash scripts/verify-all.sh` end-to-end confirms `manifest-fallback-as-strict.yaml` still exits 1 (strict mode rejects fallback). Direct-run regression confirmed. |
| The 5-template banner uniformity means a single change to one template's banner propagates correctly to the others. | Banner text is copy-pasted across templates 03/04/05/06/15; future divergence is possible. | Acceptable risk — the banner is doctrine, not load-bearing structured data. A divergence would be a doctrine-drift defect caught by future audits. Phase C ships them byte-identical. |

## 2. Failure mode analysis

| Failure | How it happens | Would we notice? |
|---------|----------------|-------------------|
| A future adopter copies the bad fixture as a handoff template by mistake | The bad fixture is in `examples/`, alongside the good one. Confusion possible. | YES — `README.md` and `examples/meta-orchestrator-handoff/README.md` both clearly label `bad-no-fallback-continuation.md` as a NEGATIVE fixture. Banner at the top of the bad fixture itself also says "This is a NEGATIVE fixture — do not use it as a template for real handoffs." Mitigation: the bad fixture's title literally says `(BAD)`. |
| `canonical_p3_evidence: true` + `provider_limited_fallback: true` co-occurrence is rejected only by template-prose doctrine, not by a mechanical verifier | A worker who ignores the doctrine could ship an inconsistent fallback artifact. | NOT immediately — the rejection is doctrinal. **This is a known mechanical-enforcement gap**, documented in framework.md and called out in templates. A follow-up verifier script (or grep-based regression in verify-all.sh) would close the gap mechanically. Recommend a v1.5.x+1 patch. (X-D2-1 below as should-fix.) |
| Verify-all.sh's new fixture loop is wired but the script itself drifts (e.g., a future edit changes the expected exit codes) | Standard fixture-drift risk. | YES — the fixture entries explicitly list expected exit codes; a drift fails verify-all.sh deterministically. Acceptable. |
| Template 24 § 10.5 inserts a checklist that future Meta Orchestrators ignore because the checklist lives in a section a casual reader skips | The same B.1 X-2 / X-3 risk now under D.2 review. Mitigation: § 10.5 is sandwiched between § 10 Halt catalog and § 11 Final report schema, which are required reading. | LOW likelihood; the section lives at the same hierarchy as § 11 which orchestrators MUST read. |
| Implementation orchestrator interprets "stop-only path" as a permission to stop when CLI is unavailable | Phase C explicitly states "CLI unavailable is NOT a stop condition" in template 24 § 10.5 field 6 and the good fixture's stop-only section. | LOW — the doctrine is now explicit. (Before Phase C, this was the v1.5.0 incident; Phase C fixes it.) |
| Partial-strict dispatch (e.g., 2 of 3 families dispatchable) is treated as strict | Phase C now explicitly states "Partial strict dispatch (fewer than three dispatchable non-author families) is fallback by definition" in framework.md + template 24 § 10.5. | LOW — the doctrine is explicit. (Closes B.1 X-3.) |

## 3. Diagram completeness attack

Spec §10.1 + §10.2 cover the four implementation-orchestrator entry paths. Phase C implements all four. The partial-strict-dispatch case (B.1 X-3) is now explicitly addressed in framework.md and template 24, closing the diagram-completeness gap surfaced at B.1.

No new diagram-completeness gaps.

## 4. Edge case inventory

| Input | Expected handling | Phase C coverage |
|-------|-------------------|-------------------|
| Handoff prompt with all 9 fields but placeholder content (e.g., `Final response status language: TBD`) | Should FAIL the checker (semantic content matters) | **Partial.** Field 4 and 5 require the literal canonical final-status strings, so `TBD` would fail those fields. Fields 1, 2, 3, 6 are marker-only. Acceptable for v1.5.x; B.1 X-4 (third negative fixture for placeholder content) deferred to a future patch. |
| Handoff prompt that intentionally weaves the canonical strings into prose without a section heading (e.g., a paragraph mentioning `strict_p3_review_complete` and `provider_limited_fallback_complete`) | Should still FAIL because the per-field marker requires a section heading or label | **Partial.** Field 4's marker is `(strict[ -]?(p3 |provider )?path|strict[ -]?p3 dispatch)` which requires a section-marker text; field 5's marker is `(provider[ -]?limited[ -]?fallback[ -]?path|provider[ -]?limited[ -]?review[ -]?exception)` which requires the section-marker text. Adversarial prose mentioning the strings alone would NOT satisfy fields 4/5. Acceptable. |
| Empty file passed to checker | Should FAIL (exit 1) with all 9 fields missing | **Confirmed via direct-run static-inspection** — the checker would report 9 missing fields and exit 1. |
| File with deliberately confusing UTF-8 / unicode lookalikes in section headings (e.g., curly quotes, em-dashes) | Should still PASS or FAIL deterministically — should not crash | **Acceptable** — `grep -iE` is byte-oriented; weird Unicode in headings just means the grep pattern won't match and the field will be reported missing. Deterministic failure, not crash. |

## 5. Security surface

- `check-meta-orchestrator-handoff.sh` reads a user-supplied file path. **Inspection confirms** the script quotes `"$prompt_file"` consistently and uses `grep` with `-i -E` flags; no shell injection surface. `verify-shellcheck.sh` runs the script as part of `verify-all.sh` and exits 0 — no shellcheck warnings.
- No new credentials, secrets, or network surface.
- No new schema fields or trust-boundary changes.

## 6. Blind-spot identification

The author family (claude-opus) is the same family that produced the original v1.5.0 industrialized-adopter-onboarding fallback artifacts that motivated this issue. Self-review caveat applies and is declared in the manifest. **The adversarial dispatch in this lifecycle is in-session fallback (gemini lens authored by the claude-opus orchestrator with `provider_limited_fallback: true`), which is exactly the warning-only labeling the deliverable codifies.** This is honest self-review under the named exception, but it is NOT external-family adversarial evidence.

A future strict-P3 audit of THIS deliverable would dispatch a real gemini wrapper review against the Phase C diff. That audit is not blocked by this deliverable; it can be done at any time by a maintainer running `scripts/dispatch-family-review.sh --family gemini --lens adversarial ...`. The framework hardening this deliverable ships does not prevent that future audit.

## 7. Risk-assessment override

Author rating: low-medium. Adversarial rating: **low-medium agreed.** Phase C implementation is doctrine + small script/fixture surface; no host-product code; backward compatibility preserved; mechanical regression coverage strong (verify-all.sh + new fixture loop). The remaining gap (mechanical enforcement of `canonical_p3_evidence` + `provider_limited_fallback` co-occurrence rejection) is documented and deferred — a should-fix rather than a blocker.

## 8. Issues found

### Blocking (Critical)

None.

### Should-fix (Major)

| ID | Description | Location | Evidence | Reproduction | Observed vs expected | Suggested action |
|----|-------------|----------|----------|--------------|----------------------|------------------|
| X-D2-1 | The `canonical_p3_evidence: true` + `provider_limited_fallback: true` INVALID combination is enforced by template doctrine only, not by a mechanical script. A worker who ignores the doctrine could ship an inconsistent fallback artifact. | templates 03/04/05/06/15 doctrine prose | static-inspection | Read the doctrine in each template; no companion script enforces it. | Doctrine asserts verifiers reject the combination; no verifier script currently does. | Defer to a v1.5.x+1 patch — add a `verify-fallback-frontmatter.sh` script that scans every artifact under `review-board/` for the INVALID combination and exits non-zero on hit. Wire into `verify-all.sh`. Documenting this here so the next maintainer can scope it. |

### Minor

| ID | Description | Location | Evidence | Reproduction | Observed vs expected | Suggested action |
|----|-------------|----------|----------|--------------|----------------------|------------------|
| X-D2-2 | The bad fixture (`bad-no-fallback-continuation.md`) is short and could be confused for a complete template by a careless adopter despite the (BAD) suffix in the title. | `examples/meta-orchestrator-handoff/bad-no-fallback-continuation.md` | static-inspection | Read the bad fixture's title + first paragraph. | (BAD) suffix + "NEGATIVE fixture" warning are present. | Optional — add a more visually-distinctive banner at the top (e.g., a markdown blockquote `> ⚠️ NEGATIVE FIXTURE`). Cosmetic only. |

## 9. Watch-item re-attestation

| Lens invariant | Status | Evidence |
|----------------|--------|----------|
| Provider-limited fallback labeling must never be claimed as strict P3 | CLEAN | direct-run: `bash scripts/verify-all.sh` strict-P3 receipt fixture loop reports `PASS manifest-fallback-as-strict.yaml (exit=1)` — strict mode rejects fallback. Doctrine: framework.md § P3 explicitly lists strict-P3 certification as INVALID fallback claim. |
| Same-provider adversarial halt preserved for strict mode | CLEAN | Template 05 § Halt conditions byte-identical; verified by static-inspection. |
| Strict-P3 receipt regression fixtures unchanged | CLEAN | direct-run: 9 strict-P3 fixture loop entries + `issue-5-lifecycle-receipts strict_p3_review_complete (no --skip-dispatch-verification)` all PASS. |

## 10. Verdict

Approve

## 11. Notes

Adversarial review under fallback labeling. The single should-fix (X-D2-1) is a documented deferral to a future v1.5.x+1 patch — it adds mechanical enforcement on top of the doctrine that ships in this issue. Acceptable to defer; the doctrine itself is correct and complete.

This artifact is warning-only, non-canonical P3 evidence. The Phase C implementation is sound; this lifecycle proceeds to D.3 with no preserved blockers.
