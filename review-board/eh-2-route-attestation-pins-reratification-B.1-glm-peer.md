---
phase: B.1
role: peer
family: glm
deliverable_id: eh-2-route-attestation-pins-reratification
status: completed
---

# EH-2 Re-ratification Peer Review - B.1 Design

## Findings

- **Fixed hash-shape binding wall at all three locations.** The fixture exercises the malformed-but-consistent case, the YAML numeric-coercion case, and the trailing-newline case. Each is asserted to fail closed at the record location, the live-probe location, and the sidecar location with distinct per-location problems. The shape gate in the module is type-strict and uses `fullmatch`, so a value that only becomes hash-shaped after `_text` coercion is rejected. The wall holds at all three locations.

- **Bare/prefixed digest equivalence still proven.** The positive case builds an all-bare record that validates, and a distinct case prefixes the record-side prompt digest only (live-probe and sidecar copies remain bare) and still validates with zero problems. This is non-vacuous: if prefix-stripping were broken the cross-location binding would mismatch.

- **Peer-check coverage is complete.** Profile tuple matching is pinned field-by-field across every exact-match field, the model allowlist, the slash-laundry guard, the provider-config option set, the artifact-source allowlist, and the `router_substrate` exclusion. Live evidence binding is pinned via model, producer, status, and `captured_at`/`ended_at` same-capture discipline. Sidecar binding is pinned via sha mismatch, content forgery with a self-consistent file hash, and shape failures. Redaction requirements pin both marker presence and marker equality (a live secret value is rejected). Fail-closed parser cases cover non-dict record, missing/unknown profile, all three malformed-manifest shapes, missing options map, missing adopter root, path traversal, and absolute path. A non-vacuous valid positive exists and is reused as the mutation base.

- **Stored trust tier never promotes without profile match plus same-capture live evidence.** The trust tier is an exact-match profile field, and promotion is the conjunction of the profile-tuple gate, the same-capture live-probe binding gate, and the sidecar binding gate. There is no tier-only short-circuit; `ok` is `not problems` with problems accumulated from every gate. The fixture's full positive is the only zero-problem path and every deviation fails closed.

- **No new module-level trust-predicate defect.** The fix correctly widened the shape gate to the raw (pre-coercion) record value and to all three binding locations, and the sidecar-content forgery pin (self-consistent file hash, mismatched field) confirms the sidecar is content-bound, not merely file-hash-bound. No promotion-bypassing predicate defect was found.

- Non-blocking observation (not a trust predicate, out of EH-2 scope): the endpoint-origin audit hash still uses `match` rather than `fullmatch`, so a trailing-newline audit hash would pass that one audit-shape check. This does not relax promotion, since profile tuple match and same-capture live evidence gate promotion independently, and it is pre-existing rather than introduced by the fix.

## Verdict

Approve
