---
phase: "D.4"
role: "fix-author"
family: "claude"
deliverable_id: "v1-11-1-release-integrity"
status: "completed"
---
# D.4 Fix Summary — v1-11-1-release-integrity

Fix round for the D.3 canonical verdict
(`review-board/v1-11-1-release-integrity-D.3-verdict.md`,
Request changes, blocker D3-1). All six findings addressed; nothing
deferred except the documented D3-6 acceptance.

| D.3 ID | Source | Fix | Regression pin |
|---|---|---|---|
| D3-1 (blocker) | ADV-1 | Banner check v2: the checked line is the first non-blank line OUTSIDE HTML comments (`_first_visible_line()` — a hidden `<!-- v3.1.0 -->` above a stale visible title no longer passes), and the version must match with boundaries (`(?<![0-9A-Za-z.\-])v<cur>(?![0-9A-Za-z\-])` — `v3.1.0-beta` no longer passes via substring). | `examples/live-docs-version-fixture.sh` cases 6–7 |
| D3-2 (should-fix) | PEER-2 / ALIGN-1 | Lazy derivation: `current_version` starts `None`, policy files merge first, derivation runs only if still unset — an explicit policy value now rescues an underivable CHANGELOG exactly as the diagnostics promise. | cases 3–5 |
| D3-3 (should-fix) | PEER-1 | Banner entries are repo-contained: absolute paths rejected outright; resolved paths must stay under the repo root; both fail closed with named hits instead of reading outside-repo files. | case 8 (two sub-cases) |
| D3-4 (should-fix) | ADV-3 | The release-heading regex accepts `[—–-]` dash variants and capitalized `(Released`, updated TEXTUALLY IDENTICALLY at all four sites (three in verify-version-bump.sh, one in cmd_verify_live_docs). | `examples/tag-parity-fixture.sh` cases 5–6 |
| D3-5 (nit, downgraded by D.3) | ADV-2 | Per the D.3 ruling, top-released-heading semantics are spec-defined (CHANGELOG is newest-first by contract); a comment now records the ordering assumption explicitly. | — (documented) |
| D3-6 (nit) | ADV-4 | Accepted as narrow debt with an explicit code comment: the grandfather list is keyed by version string; semver forbids re-releasing a published version, and the nine grandfathered strings are permanently dead. | — (documented) |

## Verification after fixes

- `examples/live-docs-version-fixture.sh`: 9 assertions pass.
- `examples/tag-parity-fixture.sh`: 6 assertions pass.
- `bash scripts/verify-all.sh` exits 0 end-to-end (live-docs stage wired).
- shellcheck clean on every touched file.

## Verdict

Concur

All D.3 findings closed; round-2 adversarial closure check requested on
D3-1 before D.5.
