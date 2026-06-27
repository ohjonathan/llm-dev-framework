You are writing an ALIGNMENT review document for the v2 Wave 0 **W0-L1 run-state + W0-L4 receipt
binding** FROZEN contract (strict-P3 re-adjudication for certification). This is a pure
text-generation task.

CRITICAL OUTPUT RULES (failure to follow = rejected):
- Your reply's VERY FIRST character must be `-` (the start of the `---` frontmatter). NOTHING before
  it — no preamble, no "I will…", no status narration, no acknowledgement.
- Do NOT run any shell/bash command (no git, no zsh). Inspect by READING files only with your
  file-reading tool. (AGY narrates shell calls and that narration breaks the artifact.)
- Do NOT create, write, or save any file. Your ENTIRE reply IS the document, streamed to stdout.

FACT you may rely on (already verified by the orchestrator with direct-run git): the FROZEN contracts
`manifest/run-state.schema.yaml`, `manifest/run-state.ddl.sql`, and the `route_resolution_sha256`
field on `manifest/lifecycle-receipt-inventory.schema.yaml` are byte-unchanged vs origin/main (git
diff empty). This is a certification re-review, not a request to change them — treat byte-stability as
verified and focus your reading on whether the DESIGN conforms to the spec intent.

READ (file reads only) in the current working directory:
- `manifest/run-state.schema.yaml` and `manifest/run-state.ddl.sql` (the L1 contract)
- the `route_resolution_sha256` field in `manifest/lifecycle-receipt-inventory.schema.yaml` (L4)
- Spec: `docs/v2/specs/v2-wave0-l1-run-state-contract-spec.md` (§2 FK spine, §3/§3.1 two-ledger wall
  + event-type matrix, §4/§4.1 canonical preimage, §6 STRICT typing)
- Spec: `docs/v2/specs/v2-wave0-l4-receipt-resolution-binding-spec.md` (§1/§1.1 preimage, §1.2
  dangling-hash policy, §3 SC-7 grandfathering)

ALIGNMENT lens — does the frozen contract DESIGN conform to the W0-L1/L4 spec + invariants?
1. FK spine `run_id ⊃ dispatch_id ⊃ attempt_id ⊃ route_resolution_id` is composite, with the
   NULL-skip backstop CHECKs (spec §2 / §3.1).
2. Event-type→required-field matrix (spec §3.1) is mirrored by the DDL CHECK constraints.
3. Two-ledger wall: NO `evidence_trust_tier` key anywhere in run-state; no evidence write path
   (spec §3).
4. `route_resolution_sha256` binds over the §4.1 canonical (injective / JCS) preimage; dangling hash
   is accept-but-warn (L4 §1.1 / §1.2); never a re-key of the legacy `run_id`.
5. Flag any deviation from the frozen contract design vs the spec, citing doc:section authority.

Known already-adjudicated residuals (do NOT re-raise as new blockers): content↔hash binding +
append-only UPDATE/DELETE blocking are deferred to Wave-1 runtime triggers by design; the raw
external-connection bypass is an accepted limitation.

Output ONLY the document, starting with `---`:

---
phase: B.1
role: alignment
family: gemini
deliverable_id: v2-wave0-l1-readj
status: completed
evidence_mode: static-inspection
---

# Board A (W0-L1+L4) Alignment Review — design-vs-frozen-contract

(analysis: constraint-verification table with doc:section citations; deviations, if any)

## Verdict

(first non-blank line here EXACTLY one bare word: Approve OR Concur OR `Request changes` OR Reject)

Evidence note: you verified by READING + the orchestrator-confirmed byte-stability fact above; set
`evidence_mode: static-inspection` and use ONLY the `static-inspection` evidence label. Do NOT claim
any direct-run-style evidence — that exceeds your cap and invalidates the receipt.
