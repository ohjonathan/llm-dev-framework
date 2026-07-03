---
phase: B.1
role: peer
family: glm
deliverable_id: i143-sha-binding
status: completed
---

# i143 Peer Review - B.1 Design

## Findings

- Additions-only: the binding loop augments the prior `_same_hash` calls with `SHA_RE.match` guards on the record expected, live-probe actual, and sidecar actual; no prior rejection path was removed or weakened. The enclosing gate (`ok = not problems`) is untouched, so any new problem still fails the record.
- Three distinct problems: record-side `{key} must be sha256:<64-hex>`, live-probe `live_probe.{key} must be sha256:<64-hex>`, sidecar `live_probe sidecar {key} must be sha256:<64-hex>`. Each only appends; ordering preserves the existing mismatch diagnostics downstream.
- Prefix/bare equivalence preserved: `_same_hash` still strips `sha256:`; the fixture pins this directly with a record-side prefixed value against bare live-probe/sidecar and asserts clean pass.
- Tier discipline intact: `evidence_trust_tier` exact-match, full-tuple match, mandatory live_probe, and same-capture binding loop are unchanged; promotion still cannot occur without profile match plus same-capture live evidence.
- Fixture negatives are non-vacuous: (a) the malformed-but-consistent case replicates the defect across record/live/sidecar with identical non-SHA strings — these would have passed under bare-string equality pre-fix, so the assertion proves the hole is closed; (b) the sidecar forgery case recomputes `evidence_artifact_sha256` over forged content so the file-hash gate passes, isolating the rejection to the field-level binding check (it also asserts the sha256-mismatch problem is absent).

## Verdict

Approve
