---
phase: D.2
role: peer
family: glm
deliverable_id: eh-2-route-attestation-pins-reratification
status: completed
---

# EH-2 Re-ratification Peer Review - D.2 Code

## Findings

- **Pins match actual module behavior and are non-tautological.** Constant pins (profile path, SHA_RE accept/reject, closed four-marker redaction set, active GLM profile with sole allowed model) agree with source. Reject-side pins (63-hex, uppercase) would fall if the class widened, so they are not vacuous. A fully-valid record built against the real profile validates with zero problems, reused as the mutation base; every deviation fails closed.

- **Same-capture hash shape pinned at all three locations.** The fixture asserts distinct per-location problems for malformed-but-consistent, YAML numeric-coercion, and trailing-newline cases at record, live-probe, and sidecar. Mirror in module: the shape gate is type-strict (`isinstance(value, str)` + `fullmatch`) on the raw pre-coercion value and applied at each binding site. Bare/prefixed digest equivalence is separately pinned as a passing case.

- **Sidecar content forgery with self-consistent file hash fails.** The fixture rebinds the sidecar (file hash recomputed) with a mismatched field; the module binds sidecar keys content-by-content against the record, so it fails on binding, not on file-hash mismatch. Pinned.

- **Stored trust tier cannot promote without profile match plus same-capture live evidence.** The tier is an exact-match profile field; promotion is the conjunction of profile-tuple gate, same-capture live-probe binding, and sidecar binding via accumulated problems. No tier-only short-circuit; every early return (missing id / unknown profile) fails closed.

- **No new module-level trust-predicate defect.** The fix correctly widened the shape gate to the raw value and all three sites; sidecar is content-bound, not file-hash-bound. Non-blocking, pre-existing, out of EH-2 scope (audit-only, does not relax promotion): endpoint_origin_hash still uses `match` rather than `fullmatch`; concur with the B.1 glm-peer observation.

## Verdict

Approve
