---
phase: D.2
role: peer
family: codex
deliverable_id: v2-wave2-rp2
status: completed
---

# D.2 Code Correctness Review — V2-RP-2 Capability Cache Write Path

| id | file:line | severity | authority |
|---|---:|---|---|
| — | — | none | No correctness blockers found against Board-D charter / D.2 checklist. |

## Verdict
Approve

The code honors the charter as written. `scan_record_body` and the W0-L3 closed-shape gate run before any body write or index append; route identity is the typed 5-tuple; content addressing uses canonical JSON bytes with read-back raw and canonical hash checks; lookup skips tampered bodies and returns the freshest still-valid entry; the cache has no `sqlite3.connect` path.

Verification run:
- `python3` five named V2-RP-2 fixtures: all passed.
- Extra W0-L3 shape fixture also passed.
- Custom edge probes for dotted/spaced/zero-width skeleton keys, malformed route keys, and “tampered freshest skipped; older valid returned”: passed.
- `bash scripts/verify-capability.sh`: passed end to end.
- `grep -cE 'sqlite3\.connect' scripts/_lib/capability_cache.py` printed `0`.
