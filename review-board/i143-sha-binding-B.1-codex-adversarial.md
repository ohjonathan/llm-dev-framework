---
phase: B.1
role: adversarial
family: codex
deliverable_id: i143-sha-binding
status: completed
---

| Area | Finding | Severity |
|---|---|---:|
| Acceptance monotonicity | No previously rejected path is relaxed; the diff only appends new `problems` when SHA shape checks fail before the existing equality checks. | None |
| SHA binding closure | `prompt_sha256` and `artifact_sha256` are now shape-checked at record expected, `live_probe` actual, and sidecar actual with distinct diagnostics. | None |
| Bare vs prefixed hashes | `sha256:`-prefixed and bare 64-lower-hex equivalence survives through `_same_hash`; fixture pins this. | None |
| Sidecar forgery | Self-consistent sidecar file hash with forged sidecar content still fails field binding. | None |
| SC-2 / strict-P3 promotion | Stored `attested-third-party` still requires profile match plus same-capture live evidence via `validate_attestation_record`; capability/config metadata does not create a promotion path. | None |
| Scope-lock | No module-level trust-predicate concern requiring STOP/escalation found beyond the binding loop. | None |

## Verdict

Approve

The design closes the vacuous-binding hole as strictness-tightening only. The only changed acceptance behavior is rejecting formerly accepted malformed-but-consistent `prompt_sha256` / `artifact_sha256` bindings. I ran `python3 examples/route-attestation-profile-fixture.py`; it passed, including the issue-143 negatives and the sidecar-content-forgery pin.
