---
deliverable_id: i205-sboxfs
phase: B.1
role: adversarial
family: glm
evidence_labels_used: [direct-run]
status: completed
---

# B.1 GLM Adversarial Review (Round 3)

## Attack Surface

I read the spec and the manifest and attacked all seven claims for scope fidelity, internal consistency, and honest disclosure of limits.

**Claim one — scope boundedness.** The contract covers only the new failure class, a wrapper-owned per-capture runtime root, sanitization of that root, a narrow supervisor, fixtures, a live probe, and docs. The supervisor and sanitization are necessary consequences of creating a private root — safe cleanup and path-leak prevention — not voluntary expansions. The both-or-neither marker rule is a declared verifier addition that verifies the sanitization itself. Manifest allowed paths, forbidden paths, and forbidden symbols all match the spec's preserved-unchanged commitments. Nothing the issue requires is missing. No defect.

**Claim two — promise withdrawal.** The boundary is stated in the re-adjudication section, the residuals, and the explicit "they are not" line. The issue concerns OpenCode's own log file, not arbitrary adopter-tree files from the external CLI. The withdrawn promise was a voluntary expansion beyond the issue, so withdrawal returns to actual issue scope. The issue does not oblige the wrapper to handle external-CLI files written into the repository. No defect.

**Claim three — capture-bound signature.** The two admissible literals are computed per capture from its own generated root, built into whole-line escaped patterns. A foreign root is grammatically perfect but names a different path, so it cannot match either literal and keeps its existing class. A genuine denial names this capture's own log path and matches exactly. The irreducible bound — a byte-identical imitation of an admissible literal — is honestly stated as a wrong diagnostic label on an already-failed dispatch with nothing promoted or attested. No defect.

**Claim four — local precedence before retry.** The raw local passes run first on raw bytes, with the Bun/SQLite pass before the sandbox pass, then the local class is bound, then streams are sanitized, then the unchanged generic classes run only if no local class matched. The generic classes keep their existing relative order on sanitized streams. The offset-500 behavior is unchanged. Either local class suppressing wrapper fallback is correct because substrate-level failures are not remedied by switching models. Running on raw bytes is necessary because the real log path is gone after sanitization. No defect.

**Claim five — quiescence proof.** A status code alone is refused. The triple of acknowledgement, direct-child reap, and original-group-gone check is required. For a signal before group publication, the supervisor forwards and acknowledges while the reap and group check confirm completion. For descendants surviving a normal exit, the group check catches them, forcing fail-safe. For supervisor death, the acknowledgement cannot arrive, so quiescence is unproved and the wrapper fails safe — preserves residue and persists nothing capture-derived. Detached new-session descendants are honestly stated as a residual, not concealed. No defect.

**Claim six — sanitization completeness.** The seven enumerated surfaces cover all wrapper-owned and wrapper-derived bytes. The runtime root itself is deleted, not persisted, so it needs no scrub. The sentinel backstop asserts the root basename is absent after spelling replacement, failing closed on residual. The both-or-neither rule is sound for new rows and inert for historical rows with neither key. No defect.

**Claim seven — permitted residue.** The private mode-0700 residue after an unblockable kill or unproved quiescence is stated in the cleanup section, the supervisor section, and the residuals. The spec explicitly makes no absolute stranded-output claim. The residue is private and no capture-derived bytes are persisted on unproved quiescence, so it is a fail-safe preservation for manual cleanup, not a concealed leak. No defect.

## Issues Found

No substantiated defects found across all seven claims. The spec and manifest are internally consistent — fixture counts, cardinality assertions, regression guards, forbidden paths and symbols, and gate prerequisites all align. The scope reset is genuine: the machinery built for the withdrawn promise is absent, and the rev-9 read-only design is deleted, not patched. The boundary — the wrapper governs only its own captures and derived metadata — is stated honestly in multiple places rather than concealed.

## Verdict

Approve
