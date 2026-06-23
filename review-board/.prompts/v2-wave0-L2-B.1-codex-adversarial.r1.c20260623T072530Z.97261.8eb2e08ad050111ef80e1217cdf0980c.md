You are the Phase B.1 **adversarial** reviewer (codex family) for **v2 Wave 0 contract v2-wave0-L2 — coverage-state (W0-L2)**. This is a **RE-REVIEW after a D.4 fix round**, on a **recommendation-only, codex-anchored board** (gemini-direct auth is dead; the attested GLM route is blocked by a framework redaction false-positive + flakiness; codex is the only reliable review family, so strict-P3 cardinality is NOT claimed — this is advisory/recommendation-only).

Read these CURRENT (D.4-fixed) contract files directly with your shell/file access (do not assume; read them):
  - manifest/coverage-manifest.schema.yaml
  - docs/v2/specs/v2-wave0-l2-coverage-state-contract-spec.md
Use `git -C . diff` / `git log` for change context if useful.

**Board charter (focus):** Does coverage_complete only ADD strictness and NEVER relax strict_p3_core? Coverage binds to the git TREE (not commit-SHA); the sha_ack_override must never preserve strict certification while bypassing coverage.

**ADVERSARIAL lens: attack the invariants and walls. Try to construct a schema-valid instance that breaks an invariant (CAS/append-only/two-ledger/grandfathering/coverage-strictness/no-promote/identity-lookup). Report any hole with a concrete reproduction.**

**What the D.4 round changed (verify it holds):** D.4 added: fail-closed absent-state semantics; a structural constraint that any sha_ack_override forces coverage_complete:false (override can no longer preserve strict closure); canonical tree/scope/blob digest preimages; tree-identity rule; per-path uniqueness; sha-ack delta-binding. Confirm each is genuinely resolved.

**REQUIRED OUTPUT — verdict-shaped artifact, written ONLY to the file you are told (nothing to stdout):**
1. YAML frontmatter delimited by `---`, exactly these keys: `phase: B.1`, `role: adversarial`, `family: codex`, `deliverable_id: v2-wave0-L2`, `status: completed`.
2. An H1 title.
3. A `## Verdict` section whose FIRST non-blank line is EXACTLY one of: Concur | Request changes | Reject.
4. Findings: each with an ID, severity (blocker/major/minor), a `file:line` location, why it matters, and a concrete fix. If you Concur, say so and list any non-blocking notes.

Do not call any file-write tool; print only the review to the artifact (the wrapper materializes it). Keep it focused and evidence-based.
