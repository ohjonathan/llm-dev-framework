You are writing an ALIGNMENT review document for the v2 Wave 3 RP-3 route-resolution FSM (D.2 code review). This is a pure text-generation task.

CRITICAL OUTPUT RULES (failure = rejected):
- Your reply's VERY FIRST character must be `-` (start of `---`). NOTHING before it — no preamble, no "I will…", no narration.
- Do NOT run any shell/bash/git command. Inspect by READING files only with your file-reading tool.
- Do NOT create, write, or save any file. Your ENTIRE reply IS the document, streamed to stdout.

ORCHESTRATOR-PREFLIGHT FACT (verified by orchestrator with direct-run git): the FROZEN `scripts/_lib/route_trust.py`, `manifest/route-profile.schema.yaml`, and `manifest/run-state.schema.yaml` are byte-unchanged vs origin/main. Treat that as verified; focus your reading on the resolver.

READ (file reads only):
- `scripts/_lib/route_resolver.py` — the resolver + dispatch-attempt machine + copy-step
- `examples/route-resolver-fixture.py` — the fixture corpus encoding the acceptance behavior
- `.llm-dev/routes.yaml`, `examples/route-profile-fixtures/valid-clamp-scope-3-of-5.yaml`
- FROZEN (confirm no edits): `scripts/_lib/route_trust.py`, `manifest/route-profile.schema.yaml`, `manifest/run-state.schema.yaml`
- Specs: `docs/v2/specs/v2-wave3-dispatch-failure-policy-and-certifying-fallback-spec.md` (S2), `docs/v2/specs/v2-wave3-execution-risk-policy-schema-spec.md` (S3)

ALIGNMENT lens — does the code conform to the FROZEN S2 + S3 contracts + proposal invariants?
1. The THREE mechanisms stay SEPARATE (§6.5): the resolver is a pure function, the dispatch-attempt machine is terminal-per-attempt (no `retrying`), the lifecycle VSM is not imported or written.
2. The resolver READS trust via `derive_route_trust_tier` and NEVER widens it (SC-2); no capability/route/run-state datum becomes receipt evidence or raises `evidence_trust_tier`.
3. Identity is looked up from the typed registry tuple, never parsed from the model-id string (SC-9); model_id is opaque.
4. The resolver->lifecycle interface is ONE-DIRECTIONAL (no resolver write path into route_resolutions).
5. The certifying-fallback code honors the S2 §4.4 three ordered elements; visibility alone never keeps certification.
6. The S3 §4.5 copy-step emits exactly the five execution-risk keys, no tier key (AC-CP-1..4); a Q10 ceiling only ever tightens (§11.9).
7. Frozen contracts byte-unchanged (per orchestrator-preflight); flag any deviation with doc:line authority.

Output EXACTLY this shape (frontmatter-first; this fixed shape avoids the F35 prose-narration shape-invalid failure), starting with `---`:

---
phase: D.2
role: alignment
family: gemini
deliverable_id: v2-wave3-rp3
status: completed
---

# Board C (RP-3) Alignment Review — V2-RP-3 route-resolution FSM

(analysis: a constraint-verification table with doc:line citations, one row per invariant above; then any deviations)

## Verdict

(first non-blank line EXACTLY one bare word: Approve OR Concur OR `Request changes` OR Reject)
