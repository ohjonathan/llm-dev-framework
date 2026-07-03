---
phase: D.2
role: adversarial
family: codex
deliverable_id: v2-wave2-rp4
status: completed
---

# RP-4 D.2 Correctness Review

| id | location file:line | severity | authority |
|---|---:|---|---|
| D2-CODEX-RP4-002 | [route_redaction.py](/Users/jonathanoh/Developer/workspaces/wt-rp4-hygiene/scripts/_lib/route_redaction.py:120) | blocker | Board A + Board D; checklist #2 zero-width/combining de-obfuscation |

## Verdict

Request changes

D2-CODEX-RP4-002: `_strip_zero_width()` strips `Cf` plus default-ignorable extras, but ordinary combining marks still split secret-bearing keys before `PROFILE_KV_RE` can capture them. Repro: `scan_text_for_secrets('{"reason": "#api\\u0301key: rawliteralvalue123abcd"}', 'run-state-snapshot')` returns `[]`, and `scan_route_profile()` also returns `[]`. That leaves a low-entropy raw literal under a visually spliced `#apíkey:` key in run-state/cache serialized bytes.

Required action: normalize or reject combining-mark key splices in the candidate KV path so `api<X>key` cannot evade `_is_profile_secret_key`, and add pins for both `scan_text_for_secrets` and `scan_route_profile`.

Verification run: RP-4 cache/run-state fixture, EH-3 fixture, D2 splice/url-fragment fixture, `verify-run-state.sh`, cli-probe bounded-completion fixture, `py_compile`, and `bash -n scripts/cli-probe.sh` all passed aside from the new repro above.
