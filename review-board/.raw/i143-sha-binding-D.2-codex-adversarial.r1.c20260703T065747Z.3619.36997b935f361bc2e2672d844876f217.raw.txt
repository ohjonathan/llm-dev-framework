---
phase: D.2
role: adversarial
family: codex
deliverable_id: i143-sha-binding
status: completed
---

## Findings

1. `SHA_RE` is applied after `_text()` normalization, so raw non-SHA bindings can still pass.  
   [route_attestation.py](/Users/jonathanoh/Developer/workspaces/wt-i143-attestation/scripts/_lib/route_attestation.py:69) strips/coerces values before the new checks at [route_attestation.py](/Users/jonathanoh/Developer/workspaces/wt-i143-attestation/scripts/_lib/route_attestation.py:284) and [route_attestation.py](/Users/jonathanoh/Developer/workspaces/wt-i143-attestation/scripts/_lib/route_attestation.py:295). I verified records with leading/trailing spaces around record/live hash bindings validate with zero problems. I also verified a sidecar raw scalar like `1111_..._1111` does not match `SHA_RE` as text, but PyYAML coerces it to an int, `_text()` stringifies it to 64 digits, and validation returns `ok=True`.

2. The new fixture pins do not cover those raw-shape bypasses.  
   The malformed fixture at [route-attestation-profile-fixture.py](/Users/jonathanoh/Developer/workspaces/wt-i143-attestation/examples/route-attestation-profile-fixture.py:450) is useful and non-tautological for plain bad strings, but it does not catch whitespace normalization or YAML numeric coercion.

Scope check: diff is limited to `scripts/_lib/route_attestation.py` and `examples/route-attestation-profile-fixture.py`; `route_trust.py` is untouched. Fixture command passes.

## Verdict

Request changes

The fix does not yet certify raw SHA shape for all three bindings. It certifies the normalized `_text()` value, leaving whitespace and YAML coercion paths open.
