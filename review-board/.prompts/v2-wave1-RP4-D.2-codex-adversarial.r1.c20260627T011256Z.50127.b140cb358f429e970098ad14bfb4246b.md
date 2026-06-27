# Board D (RP-4) — ADVERSARIAL review — V2-RP-4 route-profile secret-hygiene

You are the adversarial reviewer for the v2 Wave 1 **RP-4 / T8 route-profile secret-hygiene** slice (profile-hygiene HALF only). Author family = anthropic (excluded). The deliverable is in THIS worktree — read AND run:
- `scripts/_lib/route_redaction.py` — T8 added `scan_route_profile()` (+ helpers) for route-PROFILE secret hygiene, on top of the merged #108 redaction fix
- `scripts/verify-route-profile-hygiene.sh` — the verifier entrypoint
- `examples/route-profile-hygiene-fixture.py` + `examples/route-profile-hygiene-fixtures/*.yaml` — run the fixture
- FROZEN: `manifest/route-profile.schema.yaml`
- Spec/scope: RP-4 is PROFILE-HYGIENE ONLY (cache/run-state hygiene is Wave 2). `scripts/_lib/route_trust.py` must be UNTOUCHED.

**Board D (RP-4) charter — attack these:**
1. **Real secrets must redact (fail-closed).** Can a raw API key / bearer token / secret-bearing endpoint URL slip through `scan_route_profile`? Try: `sk-…`, `ghp_…`, `glpat-…`, `xox?-…`, AWS keys, JWTs, bearer-in-header, an `api_key:` literal, credentials in a URL query string (`?api_key=…`) or userinfo (`user:pass@host`), and secrets smuggled into YAML comments. All must be flagged.
2. **No false positives on legitimate profile content:** env-refs (`{env:NAME}`/`$ENV{NAME}`), redaction markers, public credential-free URLs, model ids, and the OpenCode long-path high-entropy gotcha (a long nested repo path must NOT false-flag).
3. **Scope boundary (Wave-1/Wave-2 split):** did T8 add any CACHE or RUN-STATE hygiene path? It must NOT (that's Wave 2). Did it touch `scripts/_lib/route_trust.py`? It must NOT.
4. **No #108 regression:** the prior attested-route redaction exemptions (path/SHA shapes) must still hold; run `examples/model-routing-redaction-fixture.py`.

Verify by RUNNING the fixtures + crafting inputs. A blocker MUST include a reproduction (command + observed-vs-expected). Hypotheses without reproduction are should-fix.

Emit a verdict-shaped artifact: YAML frontmatter (phase: D.2, role: adversarial, family: codex, deliverable_id: v2-wave1-rp4, status: completed), an H1 title, then a `## Verdict` heading whose first non-blank line is exactly one of: Approve | Request changes | Reject | Concur.
