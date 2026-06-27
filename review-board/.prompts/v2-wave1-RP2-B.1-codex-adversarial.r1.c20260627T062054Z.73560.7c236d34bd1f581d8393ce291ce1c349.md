# B.1 Design Review (adversarial) — v2-wave1-rp2

You are the **codex adversarial** B.1 reviewer. Author family = anthropic (excluded).

This is a **B.1 spec/design review** (NOT a code-line review — that was D.2). Assess whether the DESIGN of slice **v2-wave1-rp2** is sound against its FROZEN Wave-0 contract and correctly/safely realizes the contract's intent.

DESIGN UNDER REVIEW:
W0-L3 capability-record conformance adapter on the shipped #113 harness (model-capability-assess.py). The flat harness shape (schema_version:1/recommendations/probes) is adapted to emit/validate W0-L3-conformant effective_route_capabilities (flat recommendations[] becomes a derived view); a harness→W0-L3 conformance check is added to verify-capability.sh; SC-2 (max score on self-asserted-router still resolves non-strict, no evidence_trust_tier field) and SC-9 (catalog id implying first-party but registry says third-party → self-asserted-router; identity looked-up not parsed) enforced on LIVE output. No cache write path (Wave 2).

FROZEN CONTRACT (Wave-0, must not be altered): frozen W0-L3 manifest/capability-record.schema.yaml; reads W0-L1; no probe re-authoring

KNOWN residual (documented should-fix, not a blocker): none material; conformance adapter only

Evaluate at the DESIGN level: does the approach faithfully realize the frozen contract? Are there design-level gaps, unsafe assumptions, or missing enforcement the contract demands? Is the scope correct (no Wave-2 surface)? Do NOT re-review code style; focus on design soundness vs the contract.

Adversarial lens: try to find a DESIGN flaw — a way the design fails to honor the frozen contract, an enforcement gap, an unsafe assumption, or a scope leak. You MAY inspect files in this worktree.

Emit a verdict-shaped artifact: YAML frontmatter (phase: B.1, role: adversarial, family: codex, deliverable_id: v2-wave1-rp2, status: completed), an H1 title, a brief findings table, then a `## Verdict` heading whose first non-blank line is exactly `Approve` (or `Request changes` if the design has a real blocker). Use `Approve` if the design soundly realizes the contract and the only residual is the known should-fix.
