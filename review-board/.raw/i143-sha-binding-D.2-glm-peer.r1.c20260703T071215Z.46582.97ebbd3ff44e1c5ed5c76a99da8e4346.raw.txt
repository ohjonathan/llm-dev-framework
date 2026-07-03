---
phase: D.2
role: peer
family: glm
deliverable_id: i143-sha-binding
status: completed
---

# i143 Peer Review - D.2 Code

## Findings

- The binding loop enforces `_sha_shaped` at all three locations (record raw value, live-probe actual, sidecar actual), each appending a distinct fail-closed problem message. The record-side check uses the raw pre-`_text` value, making the guard type-strict against YAML numeric coercion.

- The shape guard is purely additive: existing `_same_hash` equality and non-hash field binding checks are unchanged, so no prior acceptance or rejection is weakened. The prefix-vs-bare equivalence positive still validates because `_same_hash` strips the `sha256:` prefix on both sides.

- The malformed-but-consistent negative sets the same non-hash string at all three locations with a self-consistent sidecar file hash. Pre-fix `_same_hash` would have matched the identical strings and passed; the new `_sha_shaped` checks now reject all three, exercising the module surface rather than fixture-internal logic.

- The sidecar content-forgery negative uses a valid-shape but wrong prompt digest with a recomputed file hash, proving the content binding check (not the file-hash check) catches the forgery.

- The numeric-coercion negative leverages the type-strict branch of `_sha_shaped`; an unquoted 64-digit sidecar scalar is parsed by YAML as an int, which fails `isinstance(value, str)` at all three locations even though the stringified form would match the regex.

- Scope is confined to the binding loop and fixture; `route_trust.py` and all other module surfaces are untouched.

## Verdict

Approve
