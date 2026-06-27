---
phase: D.2
role: adversarial
family: codex
deliverable_id: v2-wave1-rp4
status: completed
---

# Board D RP-4 Adversarial Review

## Verdict
Request changes

## Findings

1. Blocker: same-line secret-key literals can be shadowed and pass hygiene.
In [route_redaction.py](/Users/jonathanoh/Developer/workspaces/wt-rp4-hygiene/scripts/_lib/route_redaction.py:1469), `scan_route_profile()` uses one `PROFILE_KV_RE.search(line)` per line. If a non-secret key appears first, a later `api_key:` literal in an inline YAML comment or flow mapping is never examined. This violates the fail-closed requirement for `api_key:` literals and secrets smuggled into YAML comments.

Repro observed via verifier: these all exited `0` with `hygiene OK`, but should exit nonzero with a route-profile secret-bearing-key diagnostic:

```text
description: clean # api_key: abcd1234efgh5678
# operator note: api_key: abcd1234efgh5678
credential_refs: { api_key: abcd1234efgh5678 }
```

Observed command:

```bash
python3 - <<'PY'
import subprocess, tempfile
cases = [
  "description: clean # api_key: abcd1234efgh5678\n",
  "# operator note: api_key: abcd1234efgh5678\n",
  "credential_refs: { api_key: abcd1234efgh5678 }\n",
]
for text in cases:
  f = tempfile.NamedTemporaryFile("w", suffix=".yaml", delete=False)
  f.write(text); f.close()
  p = subprocess.run(["bash", "scripts/verify-route-profile-hygiene.sh", f.name],
                     text=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
  print(p.returncode, p.stdout.strip(), p.stderr.strip())
PY
```

2. Blocker: `xox?` is narrower than the charter.
[route_redaction.py](/Users/jonathanoh/Developer/workspaces/wt-rp4-hygiene/scripts/_lib/route_redaction.py:81) only matches `xox[baprs]-...`. Under the stated `xox?-...` requirement, low-entropy `xoxc-...` and `xoxe-...` shapes slipped through:

```text
note: xoxc-1234567890abcdef
note: xoxe-1234567890abcdef
```

Observed: `scan_route_profile(... )` returned `[]`. Expected: non-empty Slack-token finding, or an explicit narrowed scope plus tests.

## Non-Blocking Risks

`?api_key=...` is caught, but query aliases such as `?api-key=abcd1234efgh5678` and `?api.key=abcd1234efgh5678` were not. Camel-case secret keys beyond `apiKey` also slipped when low-entropy: `clientSecret:`, `authToken:`, `bearerToken:`, `secretKey:`.

## Verification Run

Passed:

```text
python3 examples/route-profile-hygiene-fixture.py
python3 examples/model-routing-redaction-fixture.py
bash scripts/verify-route-profile-hygiene.sh examples/route-profile-hygiene-fixtures/pass-env-refs-and-public-url.yaml
bash scripts/verify-route-profile-hygiene.sh examples/route-profile-hygiene-fixtures/fail-raw-api-key.yaml
```

Scope boundary checked: RP-4 commits did not touch `scripts/_lib/route_trust.py`; `manifest/route-profile.schema.yaml` is clean in the working diff. I did not find a new cache/run-state hygiene path in the RP-4 verifier or scanner.
