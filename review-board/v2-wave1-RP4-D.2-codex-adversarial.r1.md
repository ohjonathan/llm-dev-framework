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

Blocker: `scan_route_profile()` misses low-entropy raw credential literals when the YAML key is quoted. YAML permits quoted mapping keys, and the scanner promises to catch profile-shaped secret-bearing keys carrying raw literal values even when the value is too short or low-entropy for token-shape detection. The current `PROFILE_KV_RE` only captures unquoted identifier keys, so `"api_key": abcd1234efgh5678`, `'api_key': abcd1234efgh5678`, and comment-smuggled quoted-key variants pass hygiene.

Reproduction:

```bash
tmp=$(mktemp)
printf '%s\n' '"api_key": abcd1234efgh5678' > "$tmp"
bash scripts/verify-route-profile-hygiene.sh "$tmp"
rc=$?
printf 'rc=%s\n' "$rc"
rm -f "$tmp"
```

Observed:

```text
verify-route-profile-hygiene: hygiene OK (.../tmp.CCBYcncH8C)
rc=0
```

Expected: non-zero exit with a `secret-redaction: route-profile secret-bearing key 'api_key' carries a raw literal value` diagnostic, matching the bare-key behavior:

```text
api_key: abcd1234efgh5678
```

Additional reproduced misses:

```text
'api_key': abcd1234efgh5678
# "api_key": abcd1234efgh5678
api-key: abcd1234efgh5678
```

The root cause is the key parser at `scripts/_lib/route_redaction.py:169`, while `_is_profile_secret_key()` at `scripts/_lib/route_redaction.py:1336` already normalizes hyphens and would classify these keys correctly if they reached it.

Checks run:

```text
python3 examples/route-profile-hygiene-fixture.py
python3 examples/model-routing-redaction-fixture.py
bash scripts/verify-route-profile-hygiene.sh examples/route-profile-hygiene-fixtures/pass-env-refs-and-public-url.yaml
bash scripts/verify-route-profile-hygiene.sh examples/route-profile-hygiene-fixtures/pass-long-nested-path.yaml
bash scripts/verify-route-profile-hygiene.sh examples/route-profile-hygiene-fixtures/fail-raw-api-key.yaml
```

Passing coverage confirmed the committed fixtures catch `sk-...`, `ghp_...`, `glpat-...`, `xoxb-...`, AWS access keys, JWTs, bearer headers, `api_key:` bare literals, query-string credentials, userinfo credentials, and comment-smuggled known token shapes. Positive cases for env refs, redaction markers, public credential-free URLs, model ids, and the OpenCode long-path gotcha passed.

Scope check: RP-4 changed `scripts/_lib/route_redaction.py`, added `scripts/verify-route-profile-hygiene.sh`, and added the route-profile hygiene fixtures. It did not touch `scripts/_lib/route_trust.py` or `manifest/route-profile.schema.yaml`, and I did not find cache/run-state hygiene implementation in the RP-4 diff.
