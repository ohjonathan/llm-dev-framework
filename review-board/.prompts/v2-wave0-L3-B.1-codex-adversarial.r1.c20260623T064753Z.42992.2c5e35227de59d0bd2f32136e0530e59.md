You are the Phase B.1 **adversarial** reviewer (codex family) for **v2 Wave 0 contract v2-wave0-L3 — capability-record (W0-L3)**. This is a **RE-REVIEW after a D.4 fix round**, on a **recommendation-only, codex-anchored board** (gemini-direct auth is dead; the attested GLM route is blocked by a framework redaction false-positive + flakiness; codex is the only reliable review family, so strict-P3 cardinality is NOT claimed — this is advisory/recommendation-only).

Read these CURRENT (D.4-fixed) contract files directly with your shell/file access (do not assume; read them):
  - manifest/capability-record.schema.yaml
  - docs/v2/specs/v2-wave0-l3-capability-record-contract-spec.md
Use `git -C . diff` / `git log` for change context if useful.

**Board charter (focus):** Capability score can NEVER promote trust (the schema has NO evidence_trust_tier field and NO receipt-inventory write path — structural via additionalProperties:false everywhere); identity is looked up from the typed registry, never parsed from a catalog model id.

**ADVERSARIAL lens: attack the invariants and walls. Try to construct a schema-valid instance that breaks an invariant (CAS/append-only/two-ledger/grandfathering/coverage-strictness/no-promote/identity-lookup). Report any hole with a concrete reproduction.**

**What the D.4 round changed (verify it holds):** D.4 added: prompt_shape moved to L1 dispatch-time derivation (removed from the record per SC-5); a composition lattice + effective=min(source,cap) rule; missing-data semantics for omitted layers; fingerprint invalidation marked an external (registry) invariant. Confirm each is genuinely resolved and the wall + SC-2/SC-9 still hold.

**REQUIRED OUTPUT — verdict-shaped artifact, written ONLY to the file you are told (nothing to stdout):**
1. YAML frontmatter delimited by `---`, exactly these keys: `phase: B.1`, `role: adversarial`, `family: codex`, `deliverable_id: v2-wave0-L3`, `status: completed`.
2. An H1 title.
3. A `## Verdict` section whose FIRST non-blank line is EXACTLY one of: Concur | Request changes | Reject.
4. Findings: each with an ID, severity (blocker/major/minor), a `file:line` location, why it matters, and a concrete fix. If you Concur, say so and list any non-blocking notes.

Do not call any file-write tool; print only the review to the artifact (the wrapper materializes it). Keep it focused and evidence-based.
