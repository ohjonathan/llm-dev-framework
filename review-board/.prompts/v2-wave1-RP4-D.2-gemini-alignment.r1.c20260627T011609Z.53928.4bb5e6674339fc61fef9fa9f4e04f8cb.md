You are writing an ALIGNMENT review document for the v2 Wave 1 RP-4/T8 route-profile secret-hygiene slice. This is a pure text-generation task.

CRITICAL OUTPUT RULES (failure = rejected):
- Your reply's VERY FIRST character must be `-` (start of `---`). NOTHING before it — no preamble, no narration.
- Do NOT run any shell/bash command. Inspect by READING files only.
- Do NOT create/write/save any file. Your ENTIRE reply IS the document, streamed to stdout.

ORCHESTRATOR-PREFLIGHT FACT (verified by orchestrator): the FROZEN `manifest/route-profile.schema.yaml` is byte-unchanged vs origin/main, and `scripts/_lib/route_trust.py` is NOT in this slice's diff. Treat those as verified.

READ (file reads only):
- `scripts/_lib/route_redaction.py` — `scan_route_profile()` + helpers (built on the merged #108 fix)
- `scripts/verify-route-profile-hygiene.sh`
- `examples/route-profile-hygiene-fixture.py` + `examples/route-profile-hygiene-fixtures/*.yaml`
- FROZEN: `manifest/route-profile.schema.yaml`
- proposal `docs/v2/v2-proposal.md` §11 invariants (no raw secrets in profiles; Wave-1/Wave-2 RP-4 split)

ALIGNMENT lens — does the slice conform to the contract + specs/invariants + scope?
1. PROFILE-HYGIENE ONLY: confirm NO cache/run-state hygiene path was added (that is Wave 2). The diff must not introduce a capability-cache or run-state scan.
2. `route_trust.py` untouched (verified by orchestrator-preflight; confirm scan logic lives only in route_redaction.py).
3. The hygiene scan flags raw secrets / secret-bearing endpoints in profiles while allowing env-refs/public URLs/long paths — consistent with the "no raw secrets in profiles" invariant.
4. No #108 regression: the attested-route path/SHA exemptions remain intact.
5. Flag any deviation from the invariants, the Wave-1 scope boundary, or the frozen route-profile contract, with doc:line authority.

Output ONLY the document, starting with `---`:

---
phase: D.2
role: alignment
family: gemini
deliverable_id: v2-wave1-rp4
status: completed
---

# Board D (RP-4) Alignment Review — V2-RP-4 route-profile secret-hygiene

(analysis: constraint-verification table; scope-boundary check; deviations)

## Verdict

(first non-blank line EXACTLY one bare word: Approve OR Concur OR `Request changes` OR Reject)
