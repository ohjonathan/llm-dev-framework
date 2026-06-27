# Board D (RP-4) — PEER review — V2-RP-4 route-profile secret-hygiene

You are the peer reviewer for the v2 Wave 1 **RP-4 / T8 route-profile secret-hygiene** slice (profile-hygiene HALF only). Author family = anthropic (excluded). The deliverable is in THIS worktree — read and run:
- `scripts/_lib/route_redaction.py` — `scan_route_profile()` + helpers (built on the merged #108 fix)
- `scripts/verify-route-profile-hygiene.sh` — the verifier
- `examples/route-profile-hygiene-fixture.py` + `examples/route-profile-hygiene-fixtures/*.yaml` — run them
- FROZEN: `manifest/route-profile.schema.yaml`

**Board D (RP-4) charter:** raw secrets / secret-bearing endpoints in route profiles are flagged (fail-closed); env-refs/public URLs/long paths are NOT false-flagged; PROFILE-HYGIENE ONLY (no cache/run-state — Wave 2); `route_trust.py` untouched; no #108 regression.

**PEER lens:** Is `scan_route_profile` well-designed, complete, and implementable without follow-up? Is the flag-vs-allow boundary coherent (profile secret keys, secret-bearing URLs vs env-refs/public URLs/model ids)? Is the verifier entrypoint clear and its remediation messaging actionable? Is the Wave-1/Wave-2 scope boundary clean? Run the fixture and confirm behavior. Focus on design quality / completeness, not hostile attacks.

Emit a verdict-shaped artifact: YAML frontmatter (phase: D.2, role: peer, family: glm, deliverable_id: v2-wave1-rp4, status: completed), an H1 title, then a `## Verdict` heading whose first non-blank line is exactly one of: Approve | Request changes | Reject | Concur.
