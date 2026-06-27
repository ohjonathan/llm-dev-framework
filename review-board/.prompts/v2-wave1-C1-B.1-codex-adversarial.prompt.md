# B.1 Design Review (adversarial) — v2-wave1-c1

You are the **codex adversarial** B.1 reviewer. Author family = anthropic (excluded).

This is a **B.1 spec/design review** (NOT a code-line review — that was D.2). Assess whether the DESIGN of slice **v2-wave1-c1** is sound against its FROZEN Wave-0 contract and correctly/safely realizes the contract's intent.

DESIGN UNDER REVIEW:
SQLite durable run-state store realizing the W0-L1 run-state contract. Three runtime enforcement gates: (1) route_resolutions immutability + §4.1 content-address (BEFORE UPDATE/DELETE triggers + write-time sha256==canonical-preimage check); (2) run_event_log append-only + CAS (BEFORE UPDATE/DELETE triggers + per-insert schema validation); (3) JSON-text-blob scan rejecting embedded evidence_trust_tier/strict-P3 keys + secret scan. Closure-sealed connection (__slots__), two-ledger wall (run_event_log ⊥ evidence_receipts, neither carries evidence_trust_tier), read-only shadow emitter (SC-6), SC-7 grandfathering.

FROZEN CONTRACT (Wave-0, must not be altered): manifest/run-state.ddl.sql + manifest/run-state.schema.yaml (byte-unchanged)

KNOWN residual (documented should-fix, not a blocker): a determined in-process caller using a raw sqlite3.connect(file) external connection bypasses the engine-layer content-hash/secret scan (SQL has no sha256/NFKC) — accepted architectural limitation

Evaluate at the DESIGN level: does the approach faithfully realize the frozen contract? Are there design-level gaps, unsafe assumptions, or missing enforcement the contract demands? Is the scope correct (no Wave-2 surface)? Do NOT re-review code style; focus on design soundness vs the contract.

Adversarial lens: try to find a DESIGN flaw — a way the design fails to honor the frozen contract, an enforcement gap, an unsafe assumption, or a scope leak. You MAY inspect files in this worktree.

Emit a verdict-shaped artifact: YAML frontmatter (phase: B.1, role: adversarial, family: codex, deliverable_id: v2-wave1-c1, status: completed), an H1 title, a brief findings table, then a `## Verdict` heading whose first non-blank line is exactly `Approve` (or `Request changes` if the design has a real blocker). Use `Approve` if the design soundly realizes the contract and the only residual is the known should-fix.
