---
phase: D.5
role: verifier
family: glm
deliverable_id: v2-wave1-rp4
status: completed
evidence_mode: direct-run
---

# D.5 Verification — v2-wave1-rp4 / glm

| Check | Result | Evidence |
| --- | --- | --- |
| Fixture command GREEN | PASS | `python3 examples/route-profile-hygiene-fixture.py` exit 0; `route-profile-hygiene-fixture: OK`; 68 PASS / 0 FAIL |
| Board finding (D.2 B1): line-shadowed / comment-smuggled / flow-mapping secret keys | Fixed | All three codex repros now FAIL-CLOSED: `# api_key: <lit>`, `description: clean # api_key: <lit>`, `credential_refs: { api_key: <lit> }` each `PASS flag` (D.4 r3 scan-all-matches, `scripts/_lib/route_redaction.py:1537`) |
| Board finding (D.2 B1 sub-class): quoted / hyphenated / dotted secret-key aliases | Fixed | `"api_key"`, `'api_key'`, `api-key`, `"api-key"`, `api.key`, `auth-token` raw literals all `PASS flag`; the same aliases carrying env-refs / redaction markers stay clean |
| #108 regression wall | Intact | `PASS model-routing-redaction-fixture.py (#108 wall intact)` |
| Residual | Acceptable (known Wave 1 should-fix) | No-space `#api_key:` comment key (glued to a token, no `\s+#` comment boundary — same shape as the legitimate URL-fragment ref `vault://…#api_key` in `pass-flow-and-comment-clean.yaml:39`) plus its zero-width-boundary variant are NOT re-parsed as keys, by design, to avoid false-positive on secret-store refs; documented in `route_redaction.py:1548-1556,1563-1568`; not a new blocker |

## Verdict

Approve

No regression found. The board's real findings remain fixed; the only residual is the documented Wave 1 should-fix (`#api_key:` no-space comment key + zero-width variant), rated acceptable for Wave 1 and not a new blocker.
