---
phase: D.2
role: peer
family: glm
deliverable_id: i143-sha-binding
status: completed
---

# i143 Peer Review - D.2 Code

## Findings

- Shape guards are applied at all three binding locations: record-expected via `_sha_shaped(raw_record_hash[key])`, live-probe actual via `_sha_shaped(live_probe.get(key))`, and sidecar actual via `_sha_shaped(sidecar.get(key))`. `_sha_shaped` is type-strict (rejects non-str) and uses `fullmatch` (rejects trailing-newline), covering both bypass classes.
- The guards are additive: each precedes but does not replace the existing `_same_hash`/equality checks, which remain intact. No prior acceptance or rejection is weakened; only additional fail-closed problems can be appended.
- The malformed-but-consistent negative flows through the module's binding loop only (`rebind_sidecar` recomputes a self-consistent file hash so the sidecar-file check does not veto), so it exercises the module, not fixture plumbing.
- Pre-fix, `_same_hash("not-a-sha","not-a-sha")` returned True (non-empty, equal after prefix strip), so the malformed-but-consistent tuple would have validated with zero problems; the new `_sha_shaped` calls now reject it at all three locations.
- The prefix-vs-bare positive (`sha256:` on record only) relies on `SHA_RE`'s optional group plus `_same_hash`'s prefix strip, proving equivalence still validates without weakening.
- The numeric-coercion and trailing-newline negatives correctly target type-strictness and `fullmatch`-vs-`match`, both module behaviors.
- Scope is confined to the binding loop and its helper in the module plus the fixture; no other module or route_trust.py is touched.

## Verdict

Approve
