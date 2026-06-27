# B.1 Design Review (adversarial) — v2-wave1-rp4

You are the **codex adversarial** B.1 reviewer. Author family = anthropic (excluded).

This is a **B.1 spec/design review** (NOT a code-line review — that was D.2). Assess whether the DESIGN of slice **v2-wave1-rp4** is sound against its FROZEN Wave-0 contract and correctly/safely realizes the contract's intent.

DESIGN UNDER REVIEW:
Route-profile secret-hygiene scan_route_profile() in route_redaction.py: flags raw secrets / secret-bearing endpoints across key-format variants (unquoted/quoted/hyphenated/dotted, scan-all-matches-per-line); env-refs/public-URLs/long-paths allowed. Profile-hygiene ONLY — no cache/run-state path (that is Wave 2). route_trust.py byte-unchanged.

FROZEN CONTRACT (Wave-0, must not be altered): frozen manifest/route-profile.schema.yaml (PR #103); route_trust.py untouched

KNOWN residual (documented should-fix, not a blocker): a #api_key: no-space comment key + a zero-width variant (rated acceptable for Wave 1)

Evaluate at the DESIGN level: does the approach faithfully realize the frozen contract? Are there design-level gaps, unsafe assumptions, or missing enforcement the contract demands? Is the scope correct (no Wave-2 surface)? Do NOT re-review code style; focus on design soundness vs the contract.

Adversarial lens: try to find a DESIGN flaw — a way the design fails to honor the frozen contract, an enforcement gap, an unsafe assumption, or a scope leak. You MAY inspect files in this worktree.

Emit a verdict-shaped artifact: YAML frontmatter (phase: B.1, role: adversarial, family: codex, deliverable_id: v2-wave1-rp4, status: completed), an H1 title, a brief findings table, then a `## Verdict` heading whose first non-blank line is exactly `Approve` (or `Request changes` if the design has a real blocker). Use `Approve` if the design soundly realizes the contract and the only residual is the known should-fix.
