---
phase: D.2
role: adversarial
family: codex
deliverable_id: v2-wave2-rp4
status: completed
---

# D.2 Code Correctness Review — v2-wave2-rp4

| id | location | severity | authority |
|---|---|---:|---|
| D2-CODEX-RP4-001 | [scripts/_lib/route_redaction.py](/Users/jonathanoh/Developer/workspaces/wt-rp4-hygiene/scripts/_lib/route_redaction.py:290) | blocker | Board A: run-state serialized-bytes scan must catch `#api_key:` residuals |

## Verdict

Request changes

D2-CODEX-RP4-001: `PROFILE_KV_RE` only treats start/whitespace/comma/`{`/`[` as the boundary before optional `#`. That catches raw `#api_key: ...`, but misses the same residual when it is the first byte of a JSON string value, because serialized run-state bytes contain `"reason": "#api_key: ..."` and the byte before `#` is `"`, not a recognized boundary.

Repro:

```bash
PYTHONPATH=scripts/_lib python3 - <<'PY'
from run_state_store import scan_json_blob, SecretInStateError
blob = {'run_event_log': [{'reason': '#api_key: abcd1234efgh5678'}]}
try:
    scan_json_blob(blob, 'run-state-snapshot')
except SecretInStateError as exc:
    print('BLOCKED', exc)
else:
    print('ESCAPED')
PY
```

Observed: `ESCAPED`.

Required action: make the shared secret-key literal scan catch comment-key residuals at serialized JSON string starts, without reintroducing URL-fragment false positives. The fix should also pin the zero-width variant at the same JSON string-start position.

Verification run: target RP-4 fixtures and `verify-run-state.sh` pass, but they do not cover this start-of-string serialized residual.
