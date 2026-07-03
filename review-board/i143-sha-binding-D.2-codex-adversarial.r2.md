---
phase: D.2
role: adversarial
family: codex
deliverable_id: i143-sha-binding
status: completed
---

## Findings

**Request changes:** [scripts/_lib/route_attestation.py](/Users/jonathanoh/Developer/workspaces/wt-i143-attestation/scripts/_lib/route_attestation.py:101) still accepts newline-suffixed hash bindings. `_sha_shaped()` uses `SHA_RE.match(value)`, and the existing `$` anchor matches before a single trailing newline in Python. Because the binding loop later compares via `_text()` and `_same_hash()`, which strip whitespace, values like `<64 hex>\n` can pass at record, `live_probe`, and quoted sidecar locations with `ok=True` and `problems=[]`. I verified this with a read-only probe: `ra.SHA_RE.match("a" * 64 + "\n")` returned true, and a self-consistent record with newline-suffixed prompt/artifact hashes validated successfully. This violates the whitespace fail-closed requirement.

The new fixture pins are useful for malformed strings and YAML numeric coercion, and `rebind_sidecar()` does exercise a sidecar the module actually loads and validates. It does not pin the trailing-newline whitespace escape, so the fixture passes despite this semantic gap.

Scope check: branch diff is limited to `scripts/_lib/route_attestation.py` and `examples/route-attestation-profile-fixture.py`; `scripts/_lib/route_trust.py` is untouched. `python3 examples/route-attestation-profile-fixture.py` passes.

## Verdict

Request changes

Use exact full-string matching for raw SHA shape checks, e.g. `fullmatch()` or a `\Z` anchor, and add a fixture pin for newline/whitespace-suffixed record, live_probe, and sidecar values.
