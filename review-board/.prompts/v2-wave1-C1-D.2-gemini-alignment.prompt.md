You are writing an ALIGNMENT review document for the v2 Wave 1 C1 run-state store. This is a pure text-generation task.

CRITICAL OUTPUT RULES (failure to follow = rejected):
- Your reply's VERY FIRST character must be `-` (the start of the `---` frontmatter). NOTHING before it — no preamble, no "I will…", no status narration, no acknowledgement.
- Do NOT run any shell/bash command (no git, no zsh). Inspect by READING files only with your file-reading tool. (AGY narrates shell calls as "I will wait for the zsh command…" — that narration breaks the artifact, so do NOT use shell at all.)
- Do NOT create, write, or save any file. Your ENTIRE reply IS the document, streamed to stdout.

ORCHESTRATOR-PREFLIGHT FACT you may rely on (already verified by the orchestrator with direct-run git): the FROZEN contracts `manifest/run-state.ddl.sql` and `manifest/run-state.schema.yaml` are byte-unchanged vs origin/main (git diff empty). You do NOT need to re-run git; treat constraint #1 as verified-by-orchestrator-preflight and focus your reading on the engine code.

READ (file reads only) in the current working directory:
- `scripts/_lib/run_state_store.py` — the Wave-1 engine (note: it has been hardened over two fix rounds)
- `manifest/run-state.triggers.sql` — runtime triggers (incl. DB-level CAS + blob-object triggers)
- Spec: `docs/v2/specs/v2-wave0-l1-run-state-contract-spec.md` (§4.1 canonical preimage, §3.1 event matrix, §6 STRICT typing, §7)
- Invariants: `docs/v2/v2-proposal.md` §11

ALIGNMENT lens — does the implementation conform to the FROZEN W0-L1 contract and approved specs/invariants?
1. Frozen contracts byte-unchanged (verified by orchestrator-preflight above — confirm you see no contract edits in the engine's scope).
2. The §4.1 canonical-preimage recipe in `run_state_store.py` matches the spec EXACTLY: included fields = explicit route_resolution property list (route_resolution_id, attempt_id, plan_digest, policy_digest, catalog_snapshot_hash, resolver_version, requested_model_id, selected_catalog_model_id, provider_returned_model_id, execution_policy, capability_record_ref-when-present); denormalized run_id/dispatch_id NOT in preimage; absent optionals OMITTED (never null); JCS sorted keys at every level; no trailing newline; sha256:+64-hex.
3. Event-type required-field matrix (§3.1 / schema `run_event` allOf) vs the engine's `_validate_event_matrix`.
4. NO evidence_trust_tier / strict-P3 key persistable (two-ledger wall; §11.6); the blob scan handles string-encoded blobs and obfuscated key spellings.
5. Flag any deviation from the frozen contract, L1 spec, or §11 invariants, citing doc:line authority.

Output ONLY the document, starting with `---`:

---
phase: D.2
role: alignment
family: gemini
deliverable_id: v2-wave1-c1
status: completed
---

# Board A Alignment Review — V2-C1 run-state store

(analysis: constraint-verification table with doc:line citations; deviations)

## Verdict

(first non-blank line here EXACTLY one bare word: Approve OR Concur OR `Request changes` OR Reject)
