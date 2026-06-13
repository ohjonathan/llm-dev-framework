---
phase: "D.3"
role: "meta-consolidator"
family: "codex"
deliverable_id: "v1-11-1-release-integrity"
status: "completed"
---
# D.3 Canonical Verdict - v1-11-1-release-integrity

| ID | severity | source lens(es) | file:line | disposition |
|---|---|---|---|---|
| D3-1 | blocker | ADV-1 | scripts/llm-dev:1633 | Survives and is promoted. The first-nonblank-line substring check can pass on a current-version HTML comment or prerelease-looking string while the visible README title remains stale, preserving the B1 README-title drift class this deliverable is meant to close. |
| D3-2 | should-fix | PEER-2 / ALIGN-1 | scripts/llm-dev:1499 | Survives. `current_version` is derived before policy files are merged, so a policy override cannot rescue an underivable CHANGELOG despite the spec and diagnostic promising that escape hatch. |
| D3-3 | should-fix | PEER-1 | scripts/llm-dev:1622 | Survives. `required_current_version_banners` accepts absolute or escaping paths and can read/report the first nonblank line from outside the repo; constrain banner paths to repo-relative containment. |
| D3-4 | should-fix | ADV-3 | scripts/verify-version-bump.sh:80,117,146 | Survives. Alignment's canonical-heading pass stands, but release-like variants using an en dash or capitalized `(Released ...)` can disappear from the tag-parity set; harden or explicitly reject noncanonical release headings. |
| D3-5 | nit | ADV-2 | scripts/llm-dev:1487 | Downgraded. The spec defines the derived version as the top released CHANGELOG heading, so the out-of-order semantic-newest probe is a changelog-ordering hardening note, not a D.5 blocker. |
| D3-6 | nit | ADV-4 | scripts/verify-version-bump.sh:198 | Survives as narrow debt. Alignment is right that the grandfather list is exact by version; adversarial is right that version-only keying permits a duplicate grandfathered heading to pass untagged. |

## Preserved blockers

- D3-1: README banner checking can be satisfied by a hidden/current substring while the visible README title remains stale, leaving the core B1 release-integrity drift class open.

## Verdict

Request changes

D3-1 is a concrete false-pass in the target B1 guard, so a D.4 fix round is required before D.5. The should-fix items are not independently blocker-grade, but they should be closed in the same round unless explicitly deferred with rationale.
