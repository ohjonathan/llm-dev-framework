You are writing an ALIGNMENT review document for the v2 Wave 1 C1 run-state store. This is a pure text-generation task.

CRITICAL OUTPUT RULE: Do NOT create, write, save, or edit any file. Do NOT use any file-writing tool. Do NOT print a summary of what you did. Your ENTIRE reply must BE the review document, as plain text streamed to stdout — begin your response with the `---` frontmatter line and end after the verdict. Nothing before the first `---`.

First analyze by READING these files in the current working directory (you may read files and run read-only shell commands, but write NO files):
- `scripts/_lib/run_state_store.py` — the Wave-1 engine
- `manifest/run-state.triggers.sql` — runtime triggers
- FROZEN contracts (must be byte-unchanged vs origin/main): `manifest/run-state.ddl.sql`, `manifest/run-state.schema.yaml`
- Spec: `docs/v2/specs/v2-wave0-l1-run-state-contract-spec.md` (§4.1 canonical preimage, §3.1 event matrix, §6 STRICT typing, §7 Wave-1 requirements)
- Invariants: `docs/v2/v2-proposal.md` §11

ALIGNMENT lens — does the implementation conform to the FROZEN W0-L1 contract and approved specs/invariants?
1. `manifest/run-state.ddl.sql` and `manifest/run-state.schema.yaml` byte-unchanged vs origin/main (`git diff origin/main..HEAD -- manifest/run-state.ddl.sql manifest/run-state.schema.yaml` empty) — re-opening a frozen contract is a blocker.
2. The §4.1 canonical-preimage recipe in `run_state_store.py` matches the spec EXACTLY: included fields are the explicit route_resolution property list (route_resolution_id, attempt_id, plan_digest, policy_digest, catalog_snapshot_hash, resolver_version, requested_model_id, selected_catalog_model_id, provider_returned_model_id, execution_policy, capability_record_ref-when-present); denormalized run_id/dispatch_id are NOT preimage fields; absent optionals OMITTED (never null); RFC-8785/JCS sorted keys at every level; no trailing newline; `sha256:`+64-hex. (Note: this was a round-1 blocker that has since been fixed — confirm it is now correct.)
3. Cross-reference the spec event-type required-field matrix (§3.1 / schema `run_event` allOf) vs the engine's `append_event` validation.
4. NO evidence_trust_tier / strict-P3 key on any table or in persisted state (two-ledger wall; §11.6).
5. Flag any deviation from the frozen contract, the L1 spec, or §11 invariants, citing doc:line authority.

Now output ONLY the review document, EXACTLY in this shape:

---
phase: D.2
role: alignment
family: gemini
deliverable_id: v2-wave1-c1
status: completed
---

# Board A Alignment Review — V2-C1 run-state store

(analysis: constraint-verification table, deviations, issues with doc:line citations)

## Verdict

(first non-blank line here is EXACTLY one bare word: Approve OR Concur OR `Request changes` OR Reject)
