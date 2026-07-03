---
phase: D.2
role: peer
family: glm
deliverable_id: v2-wave2-rp4
status: completed
round: 2
---

# D.2 code — G1 delta re-review (round 2) — V2-RP-4 at-rest exemption

| id | location | severity | authority |
|----|----------|----------|-----------|
| G1-1 | route_redaction | info | sole registry consumer; capture/persist call base scanner directly |
| G1-2 | route_redaction | info | key is (path, content-sha256) tuple; any byte edit yields new hash |
| G1-3 | the exemptions registry | info | exact tuple equality; 9 pinned entries; no glob/prefix/hash-only fallback |
| G1-4 | route_redaction | info | scan_text_for_secrets byte-unchanged; G1 purely additive |
| G1-5 | the at-rest fixture | info | flags non-exempt path, edited-exempt content, capture-time wrong-path |
| G1-6 | verify-family-dispatch | info | two committed re-scan sites; both route via scan_committed_artifact |
| G1-7 | the at-rest fixture | info | missing-registry tolerated; loads {} and content still flagged |

Only known/intended §11 grandfathering items remain; no new blocker.

## Verdict

Approve
