---
phase: D.4
role: fix-author
family: claude-fable
deliverable_id: i143-sha-binding
status: completed
---

# i143 D.4 Fix Summary

## Trigger

D.2 round-1 codex adversarial returned Request changes (gemini and glm approved). The finding was valid and material: the round-1 fix applied `SHA_RE` to the `_text()`-*normalized* binding value, not the raw typed value. Two residual vectors were reproduced:

1. **YAML numeric coercion (confirmed material).** An unquoted 64-digit or underscore-separated sidecar scalar (e.g. `prompt_sha256: 1111_1111_…`) is parsed by PyYAML as an `int`; the record/live_probe actuals arrive `int`-typed the same way. `_text()` stringifies the int to 64 digits, which matches `SHA_RE` (`[0-9a-f]{64}` accepts decimal digits). A non-str scalar therefore laundered into a hash-shaped binding, and the round-1 fixture did not cover it.
2. **Whitespace (not an actual bypass).** A whitespace-padded *non-SHA* value was already rejected; only a whitespace-padded *valid* hash passed, which is benign. Tightened for cleanliness by the same change.

Both are the same defect class as issue #143 (a non-hash value accepted), so this is a genuine merge-blocker addressed in the D.4 loop, not a documented-limitation tail.

## Change

`scripts/_lib/route_attestation.py` (binding-loop shape enforcement only):

- Added a type-strict helper `_sha_shaped(value)` that returns true only when `value` is a `str` already in `sha256:<64-hex>` shape — matched on the raw value with no `_text()` coercion and no whitespace stripping.
- The three same-capture hash-binding shape checks now call `_sha_shaped()` on the **raw** values (record-side `prompt_sha256` / `artifact_sha256` via a `raw_record_hash` lookup, the raw `live_probe.get(key)`, and the raw `sidecar.get(key)`), instead of `SHA_RE.match()` on the normalized strings. Distinct fail-closed problem strings are unchanged.

`examples/route-attestation-profile-fixture.py` (additive pin):

- Added a negative pinning the YAML numeric-coercion vector: an `int`-typed record + live_probe `prompt_sha256` and an unquoted-numeric sidecar scalar (with a self-consistent recomputed file hash) now fail closed at all three locations.

## Scope

Confined to the binding loop in `route_attestation.py` and additive fixture pins. `scripts/_lib/route_trust.py` is byte-unchanged versus `origin/main`; no schema/contract/historical-receipt edits. Verified: `git diff --name-only origin/main -- scripts/ examples/` lists exactly the two in-scope files.

## Round 2 (D.2 codex, second pass)

The re-dispatched D.2 codex adversarial leg found a further real gap (gemini and glm approved): `_sha_shaped` used `SHA_RE.match(value)`, and `SHA_RE` ends in `$`, which under `re.match` matches *before a single trailing newline*. A value like `<64-hex>\n` therefore passed the shape check at record, `live_probe`, and (quoted) sidecar locations, and `_same_hash`/`_text` then stripped the newline so the binding compared equal — `ok=True`. Same whitespace-fail-closed class again.

Fix: `_sha_shaped` now uses `SHA_RE.fullmatch(value)`, which requires the whole raw string to match, rejecting any trailing newline, surrounding/embedded whitespace, over-length, or double-prefixed value. Added a fixture pin driving a trailing-newline value at all three locations (the sidecar copy is a double-quoted YAML scalar so PyYAML preserves the real newline). Adversarial sweep confirms uppercase hex, Unicode digits, double `sha256:` prefix, 128-hex, null byte, tab, and leading/trailing newline all fail closed while clean bare and `sha256:`-prefixed digests still validate.

## Re-review plan

Preserve the current D.2 round artifacts as `.rN.md`, reset the D.2 dispatch result and D.2 receipt entries between rounds, re-run `python3 examples/route-attestation-profile-fixture.py` green, then dispatch a fresh D.2 round (codex + gemini-via-AGY + attested GLM) over the fixed module. Proceed to D.5 once all three D.2 reviewers approve the fixed module.
