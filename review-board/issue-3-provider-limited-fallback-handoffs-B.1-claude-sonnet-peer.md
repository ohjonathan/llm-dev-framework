---
id: issue-3-provider-limited-fallback-handoffs-B.1-claude-sonnet-peer
deliverable_id: issue-3-provider-limited-fallback-handoffs
phase: B.1
role: peer
family: claude-sonnet
evidence_labels_used: [static-inspection]
status: completed
provider_limited_fallback: true
strict_p3_gap: "Strict cross-provider review-board dispatch is unavailable in the single Claude Code orchestrator session running this deliverable end-to-end."
canonical_p3_evidence: false
fallback_authorization_ref: "User implementation-orchestrator handoff prompt 2026-05-12 — explicit authorization of provider-limited-review-exception."
self_review: true
---

> **⚠️ Provider-limited fallback artifact (warning-only, non-canonical P3 evidence).**
> Authored under `provider-limited-review-exception` per `User implementation-orchestrator handoff prompt 2026-05-12 — explicit authorization of provider-limited-review-exception.`
> Strict-P3 gap: `Strict cross-provider review-board dispatch is unavailable in the single Claude Code orchestrator session running this deliverable end-to-end.`
> This artifact is NOT external-family review evidence and does NOT certify framework strict-P3 closure.

# Peer Review — issue-3-provider-limited-fallback-handoffs / B.1 / claude-sonnet

## 1. Completeness check

The spec covers all eight scope items from issue #3 verbatim. Section 4 (Technical Design) decomposes each surface clearly:
- §4.1–§4.3 cover review templates 03 / 04 / 05 (Scope Item 1).
- §4.4 covers template 06 (Scope Item 2).
- §4.5 covers template 15 (Scope Item 3).
- §4.6 covers template 07 + playbook (Scope Item 4).
- §4.7 covers framework.md (Scope Item 5).
- §4.8 covers template 24 + playbook (Scope Item 6).
- §4.9 covers the fixture + checker script (Scope Item 7).
- §6.4 + §11 cover public docs (Scope Item 8).

§11 Contract enumeration checklist anchors every enum value back to a concrete implementation site.

Missing-section check: all 12 mandatory Template 12 sections present. The §12 Helper-divergence disclosure is correctly marked "not applicable" because the spec introduces no external-helper consumption.

## 2. Diagram-prose cross-reference

| Diagram component | In prose? | Prose component | In diagrams? |
|-------------------|-----------|-----------------|--------------|
| Meta Orchestrator → handoff prompt → checker → fixtures (§10.1) | yes (§4.8, §4.9) | one-shot handoff prompt 9-field structure | yes (§10.1) |
| Strict / fallback / stop-only branch (§10.2) | yes (§4.7, §4.8) | implementation-orchestrator decision tree | yes (§10.2) |
| Templates 03/04/05/06/15 banner & frontmatter (§10.1 bottom) | yes (§4.1, §4.2) | banner snippet + 4 optional fields | yes (§10.1) |
| Template 07 release-action table (§10.1 bottom) | yes (§4.6) | 5-row release-action table | yes (§10.1) |

No drift between prose and diagrams.

## 3. Quality assessment

The spec is implementable as-is. The decomposition into 8 numbered scope items mirrors the issue body line-for-line, which makes Phase C tracking trivial. The §11 contract-enumeration checklist is dense (40+ rows) but every row has an anchor — this is the right level of detail for a doctrine deliverable.

Two small quality observations:

- The spec correctly notes (§5 Q1) that widening the manifest-level `consolidation_mode` enum is out of scope. This is the right call: artifact-side `consolidation_mode` is what readers / consumers see; the manifest-level field is the deliverable's declared default. Conflating the two would require a manifest_version bump for what is fundamentally a template/artifact-side change.
- §4.5 (Template 15 evidence-mode) is the most subtle clause. The rule "fallback MAY claim direct-run for what it actually ran but MUST NOT upgrade static-inspection into gating evidence" is correct but easy to misread. The Phase C edit to Template 15 should make this rule mechanical via a sentence that grep'able verifiers can match.

## 4. UX review

The 9-field handoff checklist (§4.8) is the user-facing surface that closes the original v1.5.0 incident. The list reads as a flat checklist, which is right — the implementation orchestrator needs to scan the prompt and confirm each field, not navigate a hierarchy.

The fixture pair `good-full-checklist.md` / `bad-no-fallback-continuation.md` is the right UX for adopters: it ships a concrete example of what a well-formed handoff looks like. Maintainers can grep their own historical handoffs against the checker.

The CHANGELOG `Unreleased` discipline is correct — no premature release stamping.

## 5. Issues found

### Blocking (Critical)

None.

### Should-fix (Major)

| ID | Description | Location | Evidence | Reproduction | Suggested action |
|----|-------------|----------|----------|--------------|------------------|
| P-1 | Template 15 fallback evidence-mode rule (§4.5) should be expressed as a single sentence the verifier-template's banner-related prose can grep for, not as two-sentence prose. | spec §4.5 | static-inspection | Read §4.5 — "MAY claim direct-run … MUST NOT upgrade static-inspection" — the second clause is implicit. | In Phase C, add a single-sentence rule to template 15 that begins "Under `provider_limited_fallback: true`, a verifier MUST NOT upgrade `static-inspection` evidence to gating evidence on the strength of fallback authorization." Match the wording in the spec. |

### Minor

| ID | Description | Location | Evidence | Reproduction | Suggested action |
|----|-------------|----------|----------|--------------|------------------|
| P-2 | The watch-item anchor count (`eq:3`) is asserted in the manifest gate G-cardinality-2 but not cross-referenced from the spec. | spec §8 Risk table | static-inspection | Read the risk table; anchor mention is in the diagram caption rather than the prose. | Optional — the anchor count is mechanically enforced; spec-level cross-reference is helpful but not required. |

## 6. Positive observations

- §4.3 (same-provider adversarial preservation) explicitly states that fallback does NOT relax the strict-mode halt. This is the load-bearing invariant for "strict P3 stays strict"; it is exactly right that the spec calls it out.
- §11 contract enumeration is dense and complete — every new schema-field / function / test has an explicit anchor. Phase D.2 alignment lens has a high-signal grep surface.
- §10.2 sequence diagram explicitly enumerates the four implementation-orchestrator entry paths (strict / fallback / stop-only / missing-field). The "missing field" branch — where the checker would catch a malformed handoff — closes the recursion: a malformed handoff is itself caught before an implementation orchestrator can interpret it ambiguously.
- The exclusion list (§9) explicitly excludes manifest schema widening and CI integration. This keeps scope tight.

## 7. Watch-item re-attestation

| Lens invariant | Status | Evidence |
|----------------|--------|----------|
| Provider-limited fallback labeling must never be claimed as strict P3 | CLEAN | Spec §4.3 + §4.7 + §8 Risk row 1 all explicitly preserve strict-mode rejection of same-provider adversarial. The new fallback frontmatter sets `canonical_p3_evidence: false` by construction. |
| Same-provider adversarial halt preserved for strict mode | CLEAN | Spec §4.3 explicit. |
| Strict-P3 receipt regression fixtures unchanged | CLEAN | Spec §6.3 + §9 Exclusion List both call out that strict-P3 fixtures and scripts are not modified. |

## 8. Verdict

Approve

## 9. Notes

Peer lens is satisfied. Phase C may proceed with the minor improvement noted in P-1 (single-sentence rule formulation in template 15).
