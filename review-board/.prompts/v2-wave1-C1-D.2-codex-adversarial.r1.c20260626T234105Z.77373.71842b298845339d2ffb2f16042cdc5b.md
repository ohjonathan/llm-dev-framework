# Board A — ADVERSARIAL review — V2-C1 run-state store

You are the adversarial reviewer for the v2 Wave 1 **C1 durable run-state store** (slice T1, the spine). Author family = anthropic (excluded). The deliverable is in THIS worktree — read AND run the actual code:
- `scripts/_lib/run_state_store.py` — the Wave-1 engine (store + 3 runtime enforcement gates)
- `manifest/run-state.triggers.sql` — runtime immutability/append-only triggers
- `examples/v2-wave1-c1-run-state-store-fixture.py` — the gate-proof fixture
- FROZEN contracts (MUST be byte-unchanged): `manifest/run-state.ddl.sql`, `manifest/run-state.schema.yaml`
- Governing spec: `docs/v2/specs/v2-wave0-l1-run-state-contract-spec.md` (§4.1 canonical preimage, §7 Wave-1 requirements)

**Board A charter — the THREE W0-freeze gates must be ENFORCED AT RUNTIME, not merely declared (declarative DDL alone does NOT clear Board A).** Your job is to BREACH them. Default skeptical; zero blockers demands scrutiny.

**ADVERSARIAL attacks to attempt (reproduce each with a concrete command + observed-vs-expected):**
1. **Gate 1 — route_resolution immutability + content-address:** Can you UPDATE or DELETE a `route_resolutions` row despite the BEFORE UPDATE/DELETE triggers? Can you insert a route_resolution whose stored `route_resolution_sha256` does NOT match its content (preimage-check bypass)? Attack the canonicalization: key ordering, unicode/non-ASCII, optional `capability_record_ref` present-vs-absent serialized as null vs omitted, nested `execution_policy` key order, trailing whitespace/newline — can two different contents collide or a tampered content pass?
2. **Gate 2 — run_event_log append-only + CAS:** Can you UPDATE/DELETE a recorded event? Can you create a sequence GAP or a non-monotonic/duplicate sequence (race two appends; STRICT integer bypass like sequence=0.5)? Can you insert an event that violates the event-type required-field matrix (e.g. a `route_resolved` event missing the resolution tuple, or `operator_decision` with null payload)?
3. **Gate 3 — JSON-text-blob scan:** Can you smuggle an `evidence_trust_tier` (or other strict-P3 key) INSIDE `execution_policy` / `capability_record_ref` / `operator_decision` JSON past the scan (nesting, unicode key, alternate casing/spelling)? Can a raw secret survive the run-state redaction (mind the OpenCode long-path high-entropy gotcha — a genuine secret must still be caught)?
4. **The two-ledger wall:** Is there ANY `evidence_trust_tier` column or any path that cross-writes run_event_log into the receipt inventory? (SC-8: advisory routes produce no strict-P3 evidence; cardinality unchanged.)
5. **SC-6 (read-only emitter):** Does the shadow emitter / projection import any FSM runtime, scheduler, executor, or commit a wire protocol? Grep the tree.
6. **SC-7 (grandfathering):** Does using the store restamp/alter any existing receipt or change a `strict_p3_core` verdict?

A blocker MUST include a reproduction (the exact command you ran + the output). A hypothesis without reproduction is should-fix, not a blocker. Also list attack surfaces you considered but found out-of-scope.

Emit a verdict-shaped artifact: YAML frontmatter (phase: D.2, role: adversarial, family: codex, deliverable_id: v2-wave1-c1, status: completed), an H1 title, then a `## Verdict` heading whose first non-blank line is exactly one of: Approve | Request changes | Reject | Concur.
