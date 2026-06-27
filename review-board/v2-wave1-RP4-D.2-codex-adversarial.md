---
phase: D.2
role: adversarial
family: codex
deliverable_id: v2-wave1-rp4
status: completed
---

# RP-4 Route-Profile Secret Hygiene Review

## Verdict
Request changes

## Finding

Blocker: no-space YAML comment keys bypass `scan_route_profile()`.

`PROFILE_KV_RE` only starts a key match at start-of-line or after `[\s,{[]`, and the scan loop explicitly does not reparse `#api_key` when there is no separator before the key. A YAML comment line can begin with `#` without a following space, so `#api_key: ...` is valid comment-smuggling syntax. Low-entropy raw literals then miss the general token/high-entropy scanner.

Code refs: [route_redaction.py](/Users/jonathanoh/Developer/workspaces/wt-rp4-hygiene/scripts/_lib/route_redaction.py:201), [route_redaction.py](/Users/jonathanoh/Developer/workspaces/wt-rp4-hygiene/scripts/_lib/route_redaction.py:1534).

Repro command:

```bash
tmp="$(mktemp)"
trap 'rm -f "$tmp"' EXIT
printf '%s\n' '#api_key: abcd1234efgh5678' > "$tmp"
bash scripts/verify-route-profile-hygiene.sh "$tmp"
rc=$?
printf 'exit=%s\n' "$rc"
```

Observed:

```text
verify-route-profile-hygiene: hygiene OK (.../tmp.GJWvkKUcg8)
exit=0
```

Expected: exit `1` with a `secret-redaction` diagnostic, same as `# api_key: abcd1234efgh5678`.

Same bypass class also accepted `#"api_key": ...`, `#'api_key': ...`, `#api-key: ...`, and `#api.key: ...`.

## Verification

Passed official fixtures:

```text
python3 examples/route-profile-hygiene-fixture.py -> OK
python3 examples/model-routing-redaction-fixture.py -> OK
```

Crafted matrix confirmed `sk-`, `ghp_`, `glpat-`, `xoxb-`, AWS access keys, JWTs, bearer headers, `api_key:` literals, query-secret URLs, userinfo URLs, and spaced comment-smuggled keys are flagged. Env refs, redaction markers, public URLs, model IDs, and the long nested repo path stayed clean.

Scope checks: `scripts/_lib/route_trust.py` and `manifest/route-profile.schema.yaml` are untouched in the RP-4 branch diff; I did not find added cache/run-state hygiene paths in the RP-4 verifier/scanner.
