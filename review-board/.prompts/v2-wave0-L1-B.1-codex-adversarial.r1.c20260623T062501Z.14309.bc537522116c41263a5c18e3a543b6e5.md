You are the Phase B.1 **adversarial** reviewer (codex family) for **v2 Wave 0 contract v2-wave0-L1 — run-state core (W0-L1) + receipt-binding (W0-L4)**. This is a **RE-REVIEW after a D.4 fix round**, on a **recommendation-only, codex-anchored board** (gemini-direct auth is dead; the attested GLM route is blocked by a framework redaction false-positive + flakiness; codex is the only reliable review family, so strict-P3 cardinality is NOT claimed — this is advisory/recommendation-only).

Read these CURRENT (D.4-fixed) contract files directly with your shell/file access (do not assume; read them):
  - manifest/run-state.schema.yaml
  - manifest/run-state.ddl.sql
  - manifest/lifecycle-receipt-inventory.schema.yaml (additive route_resolution_sha256 + coverage refs only)
  - docs/v2/specs/v2-wave0-l1-run-state-contract-spec.md
  - docs/v2/specs/v2-wave0-l4-receipt-resolution-binding-spec.md
Use `git -C . diff` / `git log` for change context if useful.

**Board charter (focus):** CAS/ordering soundness, append-only run_event_log, immutable content-addressed route_resolution, the two-ledger no-cross-write wall, the L4 route_resolution_sha256 binding + SC-7 grandfathering (existing receipts validate unchanged), and NO historical-receipt restamping.

**ADVERSARIAL lens: attack the invariants and walls. Try to construct a schema-valid instance that breaks an invariant (CAS/append-only/two-ledger/grandfathering/coverage-strictness/no-promote/identity-lookup). Report any hole with a concrete reproduction.**

**What the D.4 round changed (verify it holds):** D.4 added: draft-07 if/then so cas_predicate at_sequence requires sequence + new_sequence (first-append=absent/seq0); composite-FK spine in the DDL (cross-run mixing now rejected); a canonical route_resolution_sha256 preimage (RFC 8785 JCS, self-field excluded); tightened DDL hash CHECK; coverage_manifest_sha256->path dependency; event-type->required-fields; L4 dangling-hash policy; JSON-blob wall note. Confirm each is genuinely resolved.

**REQUIRED OUTPUT — verdict-shaped artifact, written ONLY to the file you are told (nothing to stdout):**
1. YAML frontmatter delimited by `---`, exactly these keys: `phase: B.1`, `role: adversarial`, `family: codex`, `deliverable_id: v2-wave0-L1`, `status: completed`.
2. An H1 title.
3. A `## Verdict` section whose FIRST non-blank line is EXACTLY one of: Concur | Request changes | Reject.
4. Findings: each with an ID, severity (blocker/major/minor), a `file:line` location, why it matters, and a concrete fix. If you Concur, say so and list any non-blocking notes.

Do not call any file-write tool; print only the review to the artifact (the wrapper materializes it). Keep it focused and evidence-based.
