---
phase: "D.3"
role: "meta-consolidator"
family: "codex"
deliverable_id: "v1-11-1-docs-truth"
status: "completed"
---

# D.3 Meta-Consolidation — v1-11-1-docs-truth

| ID | Severity | Source lens(es) | file:line | Disposition |
|---|---|---|---|---|
| D3-1 | blocker | peer (PEER-1), alignment (ALIGN-1) | `framework.md:245` | Preserved. Deduped same issue; ruling: the slice's mechanical AC4 grep failure upgrades the peer should-fix to a surviving blocker, so D.4 is required. |
| D3-2 | should-fix | peer (PEER-2) | `manifest/lifecycle-receipt-inventory.schema.yaml:206` | Preserved. The receipt-enum clarification claims 15 manifest roles, but the deliverable manifest enum contains 16. |
| D3-3 | nit | peer (PEER-3) | `README.md:83` | Preserved. The README upgrade section should link the current v1.11 adopter guide directly for reader flow. |
| D3-4 | nit | peer (PEER-4) | `playbook.md:1219` | Preserved. The internal link appears pre-existing, so it remains a nit rather than a blocker. |
| D3-5 | should-fix | adversarial (ADV-1) | `README.md:27` | Preserved. The README names a framework-slice lifecycle status not emitted by verifier/schema. |
| D3-6 | should-fix | adversarial (ADV-2) | `README.md:103` | Preserved. The README overstates v1.11.1 schema changes as optional despite version-gated required artifact fields. |
| D3-7 | should-fix | adversarial (ADV-3) | `playbook.md:1069` | Preserved. Wrapper/schema enforcement only proves non-empty template provenance fields, so fail-fast semver/frontmatter enforcement is overstated. |
| D3-8 | nit | adversarial (ADV-4) | `tokens.md:44` | Preserved. The bare-reference count is stale, but verifier behavior remains correct. |

## Preserved blockers

- D3-1 — `framework.md:245`: AC4 exact `grep -c 'same-ID rulings agree' framework.md` gate fails; D.4 required.

## Verdict

Request changes
