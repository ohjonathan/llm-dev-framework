---
phase: D.2
role: adversarial
family: codex
deliverable_id: v2-wave1-rp4
status: completed
---

# RP-4 Route-Profile Secret-Hygiene Adversarial Review

## Verdict
Request changes

## Findings

**Blocker: hyphenated secret-key aliases can bypass the profile key-name pass.**  
`PROFILE_KV_RE` only captures identifier keys made from `[A-Za-z0-9_]`, while `_is_profile_secret_key()` explicitly normalizes `-` to `_`. As a result, `api-key: ...`, `"api-key": ...`, and `# api-key: ...` are parsed as the trailing key `key`, not `api-key`, and low-entropy raw literals pass hygiene.

Code refs: [route_redaction.py](/Users/jonathanoh/Developer/workspaces/wt-rp4-hygiene/scripts/_lib/route_redaction.py:178), [route_redaction.py](/Users/jonathanoh/Developer/workspaces/wt-rp4-hygiene/scripts/_lib/route_redaction.py:1366)

Reproduction:

```bash
tmp="$(mktemp "${TMPDIR:-/tmp}/rp4-hyphen-key.XXXXXX.yaml")"
printf 'api-key: abcd1234efgh5678\n' > "$tmp"
bash scripts/verify-route-profile-hygiene.sh "$tmp"
```

Observed:

```text
verify-route-profile-hygiene: hygiene OK (...)
exit=0
```

Expected: nonzero exit with a `secret-redaction` diagnostic, same as `api_key: abcd1234efgh5678`.

## Verification

Ran and passed:

```bash
python3 examples/route-profile-hygiene-fixture.py
python3 examples/model-routing-redaction-fixture.py
bash scripts/verify-route-profile-hygiene.sh
```

Additional adversarial matrix passed for required forms: `sk-`, `ghp_`, `glpat-`, `xoxb-`, AWS access key, AWS secret access key, JWT, bearer header, `api_key:` literal, query-string credential, userinfo URL, and YAML-comment secrets. Clean cases passed for env refs, redaction markers, public URLs, model IDs, long repo paths, and bare git SHAs.

Scope checks: `scripts/_lib/route_trust.py` and `manifest/route-profile.schema.yaml` are unchanged against `origin/main`; I did not find a cache/run-state hygiene path added in the RP-4 verifier path.
