---
phase: D.2
role: adversarial
family: codex
deliverable_id: v2-wave2-rp4
status: completed
---

# D.2 Code Correctness Review - v2-wave2-rp4

| id | location file:line | severity | authority |
|---|---:|---|---|
| D2-CODEX-001 | `scripts/_lib/route_redaction.py:105` | High | Board A/D; checklist #2 |
| D2-CODEX-002 | `scripts/_lib/route_redaction.py:254` | Medium | Checklist #1/#4 |

## Verdict
Request changes

D2-CODEX-001: `_strip_zero_width` only removes the explicit set plus Unicode `Cf`. `U+034F COMBINING GRAPHEME JOINER` is category `Mn`, renders invisibly, and still splits the key before `PROFILE_KV_RE` can match. Repro: both `scan_text_for_secrets("#api\\u034fkey: short", ...)` and `scan_route_profile(...)` return `[]`. Required action: cover default-ignorable/non-rendering combining splices that can split secret key names, and add regressions for `scan_text_for_secrets` and `scan_route_profile`.

D2-CODEX-002: adding `#` as a leading KV boundary causes valid public URL fragments to be parsed as comment keys. Repro: `scan_text_for_secrets("https://example.com/docs#api_key:section", ...)` flags a secret-bearing key even though this is a public URL with no credential. Required action: keep `#api_key:` comment coverage, but avoid matching `#` when it is part of a URL fragment/token span.

Supplied fixtures passed, including cache/run-state hygiene, EH-3 depth audit, and cli-probe bounded completion.
