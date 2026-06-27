# Board A — PEER review — V2-C1 run-state store

You are reviewing the v2 Wave 1 **C1 durable run-state store** implementation (slice T1, the spine). Author family = anthropic (excluded). The deliverable is in THIS worktree — read and run the actual files:
- `scripts/_lib/run_state_store.py` — the Wave-1 engine (the store + the 3 runtime enforcement gates)
- `manifest/run-state.triggers.sql` — the runtime immutability/append-only triggers
- `examples/v2-wave1-c1-run-state-store-fixture.py` — the gate-proof fixture (run it: `python3 examples/v2-wave1-c1-run-state-store-fixture.py`)
- FROZEN contracts it implements against (MUST be byte-unchanged): `manifest/run-state.ddl.sql`, `manifest/run-state.schema.yaml`
- Governing spec: `docs/v2/specs/v2-wave0-l1-run-state-contract-spec.md` (esp. §4.1 canonical preimage, §7 Wave-1 requirements)

**Board A charter — the THREE W0-freeze carry-forward gates must be ENFORCED AT RUNTIME, not merely declared (declarative DDL alone does NOT clear Board A):**
1. route_resolutions immutability + content-address: BEFORE UPDATE/DELETE triggers actually FIRE (block the mutation); a write-time check that route_resolution_sha256 == sha256 of the RFC-8785/JCS canonical preimage (hash field excluded) REJECTS a content-hash mismatch.
2. run_event_log append-only: BEFORE UPDATE/DELETE triggers block mutation; CAS monotonic gap-free sequence enforced; event-type required-field matrix validated before persist.
3. JSON-text-blob scan: execution_policy / capability_record_ref / operator_decision are parsed and any embedded evidence_trust_tier / strict-P3 key is REJECTED; a secret scan runs.

Plus: CAS correctness + monotonic append-only ordering under concurrency; immutable content-addressed route_resolution; the two-ledger no-cross-write wall (run_event_log vs evidence_receipts; NO evidence_trust_tier column anywhere); shadow emitter is READ-ONLY (SC-6: grep shows no `import fsm` / scheduler / wire protocol); no raw secrets in run-state; SC-7 grandfathering (existing receipts validate unchanged; rewriting a ledger alters no strict_p3_core verdict).

Verify factual claims by RUNNING the fixtures / inspecting the code where you can. A blocker MUST include a concrete reproduction (file:line + command/output). Hypotheses without reproduction are should-fix.

**PEER lens:** Is the store well-designed, complete, and implementable without follow-up questions? Are the gate implementations clear and correct? Is the API coherent and the error handling sound? Run the fixture and confirm the gates behave as designed. Focus on design quality, completeness, and clarity — not hostile attacks (that is the adversarial lens).

Emit a verdict-shaped artifact: YAML frontmatter (phase: D.2, role: peer, family: glm, deliverable_id: v2-wave1-c1, status: completed), an H1 title, then a `## Verdict` heading whose first non-blank line is exactly one of: Approve | Request changes | Reject | Concur.
