# Board A — ALIGNMENT review — V2-C1 run-state store

You are reviewing the v2 Wave 1 **C1 durable run-state store** implementation (slice T1, the spine). Author family = anthropic (excluded). The deliverable is in THIS worktree:
- `scripts/_lib/run_state_store.py` — the Wave-1 engine (store + 3 runtime enforcement gates)
- `manifest/run-state.triggers.sql` — runtime triggers
- `examples/v2-wave1-c1-run-state-store-fixture.py` — gate-proof fixture
- FROZEN contracts (MUST be byte-unchanged): `manifest/run-state.ddl.sql`, `manifest/run-state.schema.yaml`
- Governing spec: `docs/v2/specs/v2-wave0-l1-run-state-contract-spec.md` (esp. §4.1 canonical preimage, §6 STRICT typing, §7 Wave-1 requirements)
- Invariants: `docs/v2/v2-proposal.md` §11

**Board A charter (the 3 W0-freeze gates must be ENFORCED at runtime, not merely declared):** (1) route_resolutions immutability + content-address (triggers + §4.1 preimage check); (2) run_event_log append-only (triggers + CAS gap-free sequence + event-type matrix); (3) JSON-text-blob scan rejecting embedded evidence_trust_tier/strict-P3 keys. Plus the two-ledger no-cross-write wall (NO evidence_trust_tier column anywhere), read-only emitter (SC-6), SC-7 grandfathering.

**ALIGNMENT lens:** Does the implementation conform to the FROZEN W0-L1 contract and approved specs/invariants?
- Confirm `manifest/run-state.ddl.sql` and `manifest/run-state.schema.yaml` SHAPE is byte-unchanged vs origin/main (`git diff origin/main..HEAD -- manifest/run-state.ddl.sql manifest/run-state.schema.yaml` must be empty) — re-opening a frozen contract is an alignment blocker.
- Confirm the §4.1 canonical-preimage recipe in `run_state_store.py` matches the spec EXACTLY (included fields, omit-absent-optionals, RFC-8785/JCS sorted keys at every level incl nested execution_policy, no trailing newline, `sha256:`+64-hex).
- Cross-reference the spec's event-type required-field matrix (§3.1 / the schema `run_event` allOf) against the engine's `append_event` validation — every event_type's required ids must be enforced.
- Confirm NO `evidence_trust_tier` / strict-P3 key appears on any table or in the engine's persisted state (the two-ledger wall; §11.6 capability never promotes trust).
- Flag any deviation from the frozen contract, the L1 spec, or the §11 invariants, citing the doc:line authority.

Default stance: deviations from approved documents are blockers unless the artifact documents the deviation and cites authority.

Emit a verdict-shaped artifact: YAML frontmatter (phase: D.2, role: alignment, family: gemini, deliverable_id: v2-wave1-c1, status: completed), an H1 title, then a `## Verdict` heading whose first non-blank line is exactly one of: Approve | Request changes | Reject | Concur. Output the FULL artifact as your direct reply text — do not write it to a file.
