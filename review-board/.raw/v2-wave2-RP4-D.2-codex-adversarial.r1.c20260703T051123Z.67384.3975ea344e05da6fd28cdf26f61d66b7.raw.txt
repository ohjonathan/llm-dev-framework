---
phase: D.2
role: adversarial
family: codex
deliverable_id: v2-wave2-rp4
status: completed
---

# D.2 Code Correctness Review

| id | location file:line | severity | authority |
|---|---|---:|---|
| D2-CODEX-003 | `scripts/_lib/route_redaction.py:99` | High | Board A/D checklist 2: zero-width de-obfuscation |
| D2-CODEX-004 | `scripts/cli-probe.sh:334` | High | Checklist 5 / #109: process-group kill |

D2-CODEX-003: `_DEFAULT_IGNORABLE_EXTRA` includes BMP variation selectors `U+FE00..U+FE0F` but omits supplemental variation selectors `U+E0100..U+E01EF`. These are invisible `Mn` code points, not `Cf`, so `_strip_zero_width()` leaves them in place. Repro: `scan_text_for_secrets("note #api\\U000E0100key: rawliteralvalue123abcd", ...)` and `scan_route_profile("#api\\U000E0100key: rawliteralvalue123abcd", ...)` both return `[]`, while the visible key reads as `apikey`. Required action: strip the full supplemental variation-selector range, or implement a complete Default_Ignorable_Code_Point denylist/property equivalent.

D2-CODEX-004: the GNU-timeout fallback assumes `$!` from `setsid timeout ... &` is the process group that contains the probed command and all descendants. A timeout monitor may place the monitored command in a separate process group; then the final `kill -- "-$leader"` only targets the timeout monitor group and misses an orphan that still holds the capture pipe. I reproduced this with a shimmed timeout that creates a separate command PGID: cli-probe printed `rc=0 kind=timeout setsid=1`, but the caller capture timed out after 8s with the orphan pipe still open. Required action: supervise the actual command PGID, or force a same-group mode before relying on `-$leader`, and add a fixture that models separate command PGID behavior.

## Verdict

Request changes

Blockers: D2-CODEX-003 and D2-CODEX-004. Fixtures currently pass, but they do not cover either bypass shape.
