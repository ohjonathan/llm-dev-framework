---
phase: D.5
role: verifier
family: codex
deliverable_id: v2-wave3-rp3
status: completed
evidence_mode: direct-run
---

# D.5 Verification - v2-wave3-rp3

| Check | Result | Evidence |
|---|---:|---|
| `bash scripts/verify-route-resolver.sh` | PASS | `verify-route-resolver: OK` |
| `python3 examples/route-resolver-fixture.py` | PASS | `route-resolver-fixture: OK` |
| `route_trust.py` frozen diff | PASS | `0` |
| `manifest/route-profile.schema.yaml` frozen diff | PASS | `0` |
| `manifest/run-state.schema.yaml` frozen diff | PASS | `0` |
| resolver write path grep | PASS | output `0` |
| D2-BLK-01 nested tier probe | FAIL | pre `2eb63747`: accepted; `HEAD`: still accepted |
| D2-BLK-02 identity-only trust-boundary probe | FAIL | pre `2eb63747`: no halt; `HEAD`: still no halt |
| scope-lock diff | FAIL | 22 paths outside declared allowlist, including `manifest/v2-wave3-RP3.yaml`, `scripts/verify-all.sh`, `review-board/.raw/v2-wave3-RP3*`, `review-board/.route-attestation/v2-wave3-RP3*` |

## Verdict
Request changes

The requested broad verifier and fixture corpus are green, and the frozen-contract cardinality assertions hold. However, the preserved D.2 blockers were not addressed: both original probes reproduce on current `HEAD`. The declared scope-lock also has out-of-scope touches in `origin/main..HEAD`.
