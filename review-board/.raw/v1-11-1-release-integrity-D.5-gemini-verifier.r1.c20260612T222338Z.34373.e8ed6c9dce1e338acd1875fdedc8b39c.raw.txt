---
phase: "D.5"
role: "verifier"
family: "gemini"
deliverable_id: "v1-11-1-release-integrity"
status: "completed"
---

# D.5 Verification — v1-11-1-release-integrity

## AC-1: live-docs-version-fixture.sh assertions
**Status: verified-static**
The fixture `examples/live-docs-version-fixture.sh` implements comprehensive regression coverage for the B1 fixes:
- **Case 1 & 2:** Verifies that a stale README banner is caught against the derived version (`v3.1.0` vs `v3.0.0`) and that a current banner passes (lines 64-72).
- **Case 3 & 4:** Verifies that a policy-file `current_version` override wins and rescues an underivable CHANGELOG (lines 74-84).
- **Case 5:** Verifies that an underivable CHANGELOG without override fails with a diagnostic (lines 87-88).
- **Cases 6–8:** Implement D.4 hardening for visible-line skipping, boundary-aware matching, and repo-containment of banner paths (lines 96-114).

## AC-2: tag-parity-fixture.sh assertions
**Status: verified-static**
The fixture `examples/tag-parity-fixture.sh` verifies the B2 tag-parity logic:
- **Case 1:** Assert exit 2 (SKIP) on tagless checkouts (lines 73-74).
- **Case 2:** Assert exit 0 (PASS) when the newest released entry is untagged (lines 77-78).
- **Case 3:** Assert exit 0 (PASS) when all versions are tagged (lines 81-82).
- **Case 4:** Assert exit 1 (FAIL) when an older release (v2.0.0) is untagged (lines 85-86).
- **Case 5 & 6:** Verify D.4 hardening for heading variants (dashes, capitalization) (lines 89-122).

## AC-3: verify-version-bump.sh local pass
**Status: verified-static**
Inspection of `scripts/verify-version-bump.sh` confirms the tag-parity stage implementation (lines 116-200):
- The newest released entry is explicitly exempted at line 167.
- The pre-discipline grandfather list (v1.0.0–v1.4.2, v1.9.2) is correctly named at lines 146-150.
- `should-verify-dynamic`: `bash scripts/verify-version-bump.sh` to confirm the local `v1.10.3` tag (from Slice 0) satisfies the parity check against the grandfathered debt.

## AC-4: verify-live-docs pass and wiring
**Status: verified-static**
- **Implementation:** `scripts/llm-dev` (cmd_verify_live_docs) includes `README.md` in sweep roots (line 1460), derives `current_version` from the top released heading in `CHANGELOG.md` (lines 1475-1502), and performs the visible-line banner check with boundary-aware regex (lines 1647-1702).
- **Wiring:** `scripts/verify-all.sh` wires `llm-dev verify-live-docs` as a bundle-only stage at lines 113-121 and includes the new fixtures in its validation loop at lines 468-469.

## AC-5: install-adopter-fixture.sh still passes
**Status: verified-static**
- **A4 Fix:** `scripts/install-adopter.sh` uses a guarded global `_write_config_tmp` and an `EXIT` trap at lines 226-227. This correctly addresses the trap-scoping bug found during D.3/D.4, ensuring the temp file is cleaned up even if the function local `$tmp` goes out of scope.
- **A4 logic in llm-dev:** `scripts/llm-dev` implements a script-level `_llm_dev_tmpfiles` registry and an `EXIT` trap at lines 226-235, used by `set_config_value` (line 289) and `cmd_agents_install` (lines 1955-1957).

## Regression-risk
The change to `config_get` in `scripts/llm-dev:243-247` adds escaping for the key before interpolation into a sed ERE. This is a pure hardening fix (A5) for a regex-injection surface. The tag-parity grandfather list is frozen and named, preventing accidental expansion of the debt. The derivation of `current_version` in both `llm-dev` and `verify-version-bump.sh` uses textually identical regexes to ensure the watchdog and the release gate share the same ground truth.

## Verdict

Approve
