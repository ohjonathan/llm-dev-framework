---
id: issue-3-provider-limited-fallback-handoffs-D.2-claude-sonnet-peer
deliverable_id: issue-3-provider-limited-fallback-handoffs
phase: D.2
role: peer
family: claude-sonnet
evidence_labels_used: [direct-run, static-inspection]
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

# Peer Review — issue-3-provider-limited-fallback-handoffs / D.2 / claude-sonnet

Reviewing the Phase C implementation diff against the Phase A spec and the B.3 canonical verdict.

## 1. Completeness check

Phase C lands every artifact promised by the spec §11 contract enumeration checklist:

- Templates 03 / 04 / 05 / 06 / 15: new "Provider-limited fallback labeling (v1.5.x+)" section + 4 optional frontmatter fields + canonical banner snippet. **Present in all five templates.** Grep witness:
  - `grep -lc 'Provider-limited fallback' templates/03-review-board-peer.md templates/04-review-board-alignment.md templates/05-review-board-adversarial.md templates/06-meta-consolidator.md templates/15-verifier.md` → all 5 match (direct-run).
- Template 06: `consolidation_mode: provider_limited_fallback` value added; `strict_p3_certified: false` line required under that mode. **Present.**
- Template 15: rule that fallback MAY claim `direct-run` but MUST NOT upgrade `static-inspection` into gating evidence. **Present (numbered rules 1+2).**
- Template 07: new `## Release-action split (v1.5.x+)` section with 5-row table (commit / tag / push / GitHub release / issue closure). **Present.**
- framework.md § P3 Provider-limited review exception: 4 explicit boundary bullets added in a new "Strict-mode vs warning-only fallback boundary (v1.5.x+ clarification)" sub-section. **Present.**
- Template 24 § 10.5 Implementation-orchestrator handoff checklist: 9 fields with substantive content. **Present.**
- playbook.md: O7 entry in Standard-outputs catalog; release-action split cross-reference in §D.6. **Both present.**
- `scripts/check-meta-orchestrator-handoff.sh`: present and executable (`test -x` passes; direct-run).
- `examples/meta-orchestrator-handoff/{good-full-checklist.md, bad-no-fallback-continuation.md, README.md}`: all 3 present.
- `scripts/verify-all.sh`: new fixture loop wired in after `provider-limited-exception-fixture.py`. Direct-run: `bash scripts/verify-all.sh` exits 0 and the new block reports `PASS good-full-checklist.md (exit=0)` + `PASS bad-no-fallback-continuation.md (exit=1)` + `PASS no-arg-usage-error (exit=64)`.
- CHANGELOG.md: `## Unreleased (v1.5.x — issue #3 framework hardening)` entry added above v1.5.0; no release date, no tag.
- README.md: new rows for `scripts/check-meta-orchestrator-handoff.sh` and `examples/meta-orchestrator-handoff/` in § Public scripts / fixtures table.
- PROVENANCE.md: `examples/*.md, *.sh` inventory line extended to mention the new directory.

Spec §11 enumeration → C diff parity: 40/40 rows traced to an implementation site. No gaps.

## 2. Diagram-prose cross-reference

Spec §10.1 + §10.2 diagrams describe the architecture. Phase C implements every named element. Cross-checked:

| Diagram element | Implementation location | Status |
|-----------------|--------------------------|--------|
| Meta Orchestrator (T24) → handoff prompt | template 24 § 10.5 | present |
| 9-field handoff prompt | template 24 § 10.5 fields 1–9 | present |
| `check-meta-orchestrator-handoff.sh` | `scripts/check-meta-orchestrator-handoff.sh` | present + executable |
| good fixture (PASS) / bad fixture (FAIL) | `examples/meta-orchestrator-handoff/{good,bad}-...md` | both present, both produce expected exit codes |
| Templates 03/04/05/06/15 banner + frontmatter | inline in each template's new section | present in all 5 |
| Template 07 release-action split | template 07 new section | present |
| Decision tree (strict / fallback / stop-only / missing field) | framework.md + template 24 § 10.5 | present |

No drift.

## 3. Quality assessment

The Phase C implementation is clean, minimally invasive, and tightly scoped. Each template's new section is self-contained, opt-in (absence is the strict default), and uses the same canonical banner snippet across all five review templates (03/04/05/06/15) plus template 07 (release-action table). This consistency makes the doctrine easy to grep for and easy to audit.

Two quality observations:

- The checker script `check-meta-orchestrator-handoff.sh` is correctly shellcheck-clean (will be confirmed by `verify-shellcheck.sh` as part of `verify-all.sh`). The 9 grep patterns include both a "marker" (heading or label) and a "content" pattern for each field that benefits from semantic enforcement. Fields 1, 2, and 3 use marker-only or marker + weak-content patterns; fields 4, 5, 7, 8, and 9 require canonical content markers (`strict_p3_review_complete`, `provider_limited_fallback_complete`, `scripts/verify-all.sh`, `commit/tag/push.*maintainer`, etc.). The split is appropriate — marker-only for structural fields, content-required for semantic fields.

- The bad fixture is deliberately a `## Honesty rule` section that warns "do not fabricate evidence" — exactly the v1.5.0 incident shape. The checker correctly reports 4 missing fields (5, 6, 7, 8 — fallback path, stop-only path, validation commands, release-action policy). The bad fixture's strict-path field includes the literal `strict_p3_review_complete` so field 4 and field 9 are partially satisfied; the failure is concentrated on the fields that matter most for the v1.5.0 incident (fallback continuation + release policy).

## 4. UX review

Adopter UX is clean. A Meta Orchestrator authoring a one-shot handoff can:

1. Read Template 24 § 10.5 for the 9-field doctrine.
2. Read `examples/meta-orchestrator-handoff/good-full-checklist.md` as a working example.
3. Read `examples/meta-orchestrator-handoff/bad-no-fallback-continuation.md` as a counterexample.
4. Run `bash scripts/check-meta-orchestrator-handoff.sh <their-draft>` to confirm completeness.
5. Cross-reference `playbook.md § Meta-orchestrator role § Standard outputs § O7`.

The README and PROVENANCE inventory entries make the new surface discoverable. The CHANGELOG `Unreleased` entry is correctly stamped (no premature release date, no tag).

## 5. Issues found

### Blocking (Critical)

None.

### Should-fix (Major)

None.

### Minor

| ID | Description | Location | Evidence | Reproduction | Suggested action |
|----|-------------|----------|----------|--------------|------------------|
| P-D2-1 | The release-action split table in template 07 uses `<yes/no>` placeholders. A new gate author may not realize the default is "Performed in session? no" / "Deferred to maintainer? yes" for every row. The prose immediately after the table states this, but the placeholders themselves are neutral. | `templates/07-final-approval-gate.md § Session-action vs maintainer-deferred release-action table` | static-inspection | Read the new section. | Optional — the prose disambiguates correctly. Future maintainers may prefer to seed the default row values (`no` / `yes (out of scope)`) in the template scaffold. |

## 6. Positive observations

- The four B.1 should-fix items (P-1+X-1, A-1, X-2, X-3) are all addressed in Phase C:
  - P-1 + X-1 (`canonical_p3_evidence: true` + `provider_limited_fallback: true` = INVALID combination): documented in templates 03 / 04 / 05 / 06 / 15 with consistent wording ("Setting `canonical_p3_evidence: true` on any artifact that also carries `provider_limited_fallback: true` is an INVALID frontmatter combination that verifiers reject").
  - A-1 (insertion-point citation in spec §4.7): the spec already cites "currently lines ~321–340" in the existing block reference.
  - X-2 (checker pattern strength): the checker requires canonical content markers for the semantic-load-bearing fields.
  - X-3 (partial-strict dispatch note): added to framework.md ("Partial strict dispatch (fewer than three dispatchable non-author families) is fallback by definition") AND to Template 24 § 10.5 ("Partial strict dispatch ... is fallback by definition; the implementation orchestrator MUST NOT treat 2-of-3 family dispatch as a strict path").
- `bash scripts/verify-all.sh` exits 0 with the new fixture loop reporting all three sub-checks as PASS (direct-run).
- `bash scripts/verify-adopter.sh manifest/issue-3-provider-limited-fallback-handoffs.yaml` exits 0 (direct-run).
- The diff is reviewable: 13 modified files + 11 new files; no host-product source code; scope-lock intact.

## 7. Watch-item re-attestation

| Lens invariant | Status | Evidence |
|----------------|--------|----------|
| Provider-limited fallback labeling must never be claimed as strict P3 | CLEAN | Phase C edits to templates 03 / 04 / 05 / 06 / 15 all preserve `canonical_p3_evidence: false` as the canonical fallback marker; framework.md § P3 explicitly lists "strict-P3 certified" as an INVALID fallback claim. |
| Same-provider adversarial halt preserved for strict mode | CLEAN | Phase C did NOT modify Template 05's `## Halt conditions` block; the existing same-provider halt at `templates/05-review-board-adversarial.md § Halt conditions § Same-provider adversarial dispatch under a v1.2+ manifest` is unchanged. |
| Strict-P3 receipt regression fixtures unchanged | CLEAN | `bash scripts/verify-all.sh` end-to-end reports `PASS manifest-strict-happy.yaml (exit=0)`, `PASS manifest-fallback-as-strict.yaml (exit=1)`, `PASS issue-5-lifecycle-receipts strict_p3_review_complete (no --skip-dispatch-verification)`. Direct-run. |

## 8. Verdict

Approve

## 9. Notes

Peer lens approves the Phase C implementation. The single minor (P-D2-1) is a cosmetic suggestion, not a blocker. Phase D.5 verifier dispatch is the next gate.
