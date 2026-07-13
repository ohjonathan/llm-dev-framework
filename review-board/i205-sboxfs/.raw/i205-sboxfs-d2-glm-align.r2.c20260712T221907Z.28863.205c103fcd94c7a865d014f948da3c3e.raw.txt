---
deliverable_id: i205-sboxfs
phase: D.2
role: alignment
family: glm
evidence_labels_used: [direct-run]
reference_documents_consulted: [docs/specs/i205-sboxfs-spec.md, manifests/i205-sboxfs.yaml, docs/v2/handoffs/2026-07-11_i205-sboxfs-implementation-kickoff.md, docs/reviews/i205-sboxfs-B.3-canonical-verdict.md]
status: completed
---

# Alignment Review — i205-sboxfs / D.2 Round 2 / glm

## 1. Architecture compliance

The target implements the rev11.5.1 Move-1 architecture faithfully and additively. The capture helper is the narrow R8 process-supervisor seam: it owns the per-capture wrapper-owned runtime root (one `mkdtemp`, mode `0700`, identity recorded), the `capture-stable` / `managed-group-drained` states, the raw local-class binding, the sanitizer boundary, and best-effort identity-checked cleanup. It is explicitly not a projection, transaction, receipt, lock, or policy coordinator, and adds no cgroups, ptrace/prctl policy, process-tree enumeration, privilege separation, or platform containment — matching the charter's "defense in depth, not a same-UID boundary" posture.

The dispatch wrapper integrates the helper for OpenCode routes, reuses one root across the version probe and the capture's existing bounded attempts, binds the closed-enum class only after `capture-stable`, feeds F36 the sanitized stdout snapshot, and emits the paired redacted data/state markers on both the result row and the appended receipt. The verifier adds exactly the two declared surfaces (new enum member + both-or-neither marker validation) and leaves unrelated/historical behavior untouched. The delta is confined to the seven product paths (one additive file plus six modifications); no manifest, schema, route-attestation helper, strict-P3 core, global verifier driver, or frozen evidence is touched. Authority scope is respected.

## 2. Diagram-architecture cross-reference

| Spec requirement | Owning product surface |
|---|---|
| R1 closed enum + collapse-to-generic | dispatch wrapper (enum + comment) and verifier (acceptance list) |
| R2 capture-bound signature, grammar, near misses | capture helper (`sandbox_signature_patterns`, `matches_sandbox_signature`) exercised by the fixture |
| R3 per-attempt raw precedence before M5 | dispatch wrapper (attempt loop) delegating to capture helper `local_failure_class` |
| R4.1–R4.2 root, env, spool | capture helper (`create_runtime_root`, `_open_spool`, `run_supervised`) |
| R4.3 sanitizer + sentinel | capture helper (`root_spellings`, `sanitize_text`, fail-closed assertion), fixture sanitizer group |
| R4.4 markers | dispatch wrapper result/receipt writers, verifier `opencode_xdg_marker_problems` |
| R4.5 best-effort cleanup | capture helper `cleanup_runtime_root`; fixture cleanup group |
| R4.6 worker_file/F38 exact bytes, existing gates | dispatch wrapper F38 promotion path (outside capture sanitizer) |
| R4.7 sole raw decision exception | capture helper `local_failure_class` returns enum-only; status channel carries no raw byte |
| R4.8 F36 consumes sanitized snapshot | dispatch wrapper F36 promotion hashes the sanitized stdout file |
| R5 two states, supervision | capture helper `capture_stable_from`, `run_supervised` |
| R9 live probe | live-probe consumer; Template 02 + changelog document the class |

The cross-reference is complete: every active contract clause maps to exactly the surface named by the spec, and no clause maps to a forbidden or unmodified file.

## 3. Roadmap alignment

This is the Phase C product implementation authorized by the unanimous B.1 R8 board against the rev11.5.1 control commit. The implementation-author session held to Move-1 scope: it built the failure class, the wrapper-owned root, the raw-then-sanitize precedence, the sanitizer boundary, the paired markers, and best-effort cleanup — and nothing beyond. Out-of-scope items surfaced: none. No projections, leases, transactions, read-only policy, process-tree enumeration, new artifact-source predicates, fallback reason-code rewrites, schema changes, or route-attestation changes appear in the delta. The two non-blocking observations in §8 are implementation-grade, not roadmap deviations, and require no contract change.

## 4. Constraint verification

- **Classifier binding.** The two admissible literals are this capture's exact lexical and resolved log path, built from `re.escape` of each; the path is never lowercased; case-insensitivity applies only to the diagnostic words. The grammar admits an optional colon-delimited label (unknown/error/fatal or a POSIX errno name), the bare `FileSystem.open(path)` form, and an optional trailer separated by whitespace-or-colon followed by exactly one of five portable filesystem phrases. Whole-line matching via `fullmatch`; pre-match normalization limited to carriage-return stripping and JSON-escape normalization. Foreign-root, suffixed, enveloped, cross-line, stdout-prose, plain-prose, and sibling-name near misses keep their existing class in the fixture; Bun/SQLite precedence is exact (strong marker checked first on combined streams).
- **Stability before selection.** Classification, sanitization, and persistence run only when all four `capture-stable` conditions hold and no signal was latched. The local class is bound from the raw in-memory snapshot and only the fixed enum value crosses out (the status channel carries no raw byte, no path, no excerpt, no pre-sanitization hash). Generic classes run only when no local class matched. Either local class suppresses wrapper fallback and prevents later attempts, preserving reason/count consistency.
- **Runtime root.** One root per capture, reused across the version probe and existing bounded attempts, never shared across captures. Only the two data/state child-env keys are rebound; HOME, config-home, and cache-home are never set, cleared, or rebound, and argv/config discovery is unchanged. Supervision targets only the original child process group via `start_new_session` and group-targeted terminate/drain; no process-tree enumeration.
- **Spool and supervision residuals.** Spool descriptors are mode `0600`, `FD_CLOEXEC`, non-inheritable, unlinked before spawn (`st_nlink == 0`), and no spool descriptor is inherited — only the stdout/stderr pipe write ends are passed and existing stdin handling is unchanged. Pipe EOF, direct-child reap, nonce-bound acknowledgement, and original-PGID `ESRCH` are the four gates; on timeout or blocked EOF the path fails closed with no classification, sanitization, persistence, or cleanup. Cleanup is identity-checked (dev/ino), fd-rooted, no-follow, and aborts leaving residue on ambiguity, repopulation, or a non-empty directory. Same-UID FD access and detached-descendant risks are stated residuals, not solved.
- **Snapshot influence stops at the enum.** The producer's persisted stdout/stderr files are the helper's sanitized outputs, so F36 promotion, the raw-output/transcript and promoted hashes, and the final artifact hash all bind sanitized bytes for root-bearing captures (the intentional R4.8 difference). Model-written worker_file/F38 bytes remain outside the capture sanitizer and their exact integrity bindings still bind the final accepted on-disk bytes; all existing artifact gates (frontmatter shape, schema/shape/family/role, existing secret scans, F36/F38 rules, verifier re-scan) remain in force. Diagnostics and route evidence are sanitized before persistence; the sentinel fail-closed assertion is present.
- **Markers and inventories.** The producer emits both exact redacted markers on every new result and appended receipt; the verifier enforces pair atomicity and exact values only when either key is present, and rows with neither key remain historical-compatible with no age discriminator added. Declared inventories fail closed on resolution, parse, root/list, and row defects; matching is current-bundle.

## 5. Backward compatibility

The change is additive. The closed enum preserves every existing failure value and adds the single new member; an unrecognized value still collapses to the generic terminal class. Historical rows carrying neither marker are byte-for-byte untouched in verifier behavior. Generic precedence and fallback reason codes remain closed (fallback reason validation rejects codes outside the enum). Existing OpenCode argv, config discovery, prompt, model fallback, locks, schemas, and route attestation are unchanged; the two declared verifier additions are exactly the new member and the both-or-neither marker validation. The #211 offset-500 classifier and existing failure precedence are preserved. No unapproved interface drift is present.

## 6. Consistency check

The spec, kickoff, manifest, and B.3 canonical verdict agree on the active contract: cardinalities 17/10/6/4; R4.6 worker_file/F38 carve-out; R4.7 sole raw decision exception persisting only the closed-enum value; R4.8 requiring F36 to consume the sanitized snapshot with root-bearing bytes/hashes intentionally differing; both-or-neither markers with no discriminator. The product code matches this: the manifest's cardinality assertions, the fixture's per-group PASS counts and enumerated cases, the capture helper's state model, the dispatch wrapper's enum and ordering, and the verifier's two additions are mutually consistent. The compile/syntax gate (both shell scripts and all three Python files) exits clean in this seat.

## 7. Deviation report

No deviations from the active rev11.5.1 contract were found. The implementation realizes every required check: exact classifier binding with limited normalization and exact precedence; stability-gated raw selection with enum-only persistence; per-capture root reuse without env/argv expansion; bounded spool/supervision residuals; sanitized-snapshot derivation for all downstream content including F36 input, with worker_file/F38 exact bytes and existing gates preserved; paired markers with fail-closed inventories and historical-neither compatibility; additive backward compatibility with closed generic precedence. Two minor implementation observations are recorded in §8; neither is a contract deviation and neither requires a contract change.

## 8. Issues found

### Blocking
None.

### Should-fix
None.

### Minor
- **Nonce-acknowledgement condition is non-discriminative as implemented.** In the capture helper, the nonce-acknowledged flag is set true whenever a nonce was supplied (which the producer always supplies), so as a `capture-stable` gate it adds no discriminative power beyond the three substantive conditions (pipe EOF, direct-child reap, original-PGID `ESRCH`). This is consistent with the spec's framing — the load-bearing mechanism is pipe EOF, and the nonce binds the status document to its capture rather than attesting child-side participation — and the B.3 CX3-1 acceptance treats nonce-bound acknowledgement as one narrower fact rather than tree-wide quiescence. No contract breach; a future revision could make the condition's role explicit so readers do not overestimate its strength.
- **Spool partial-write not retried.** The supervisor's pipe-to-spool write does not loop on a short `write`; a partial write would drop trailing bytes of the capture. For a trailing denial line this would err toward the no-local-class (generic) path rather than toward wrongful acceptance, and the contract's irreducible bound already accepts byte-level ambiguity, so the risk is low. A bounded retry would harden the capture without changing contract behavior.
- **Legacy raw-named fields now bind sanitized bytes.** The persisted raw-output, raw-transcript, and promoted hashes use schema-stable field names while referencing the sanitized snapshot for root-bearing captures, which is exactly what R4.8 authorizes. The naming is a legacy schema artifact, not a defect; documenting that these fields bind sanitized bytes for root-bearing captures would reduce future-reader confusion.

## Verdict

Approve

## 10. Notes

Evidence is repository-execution evidence (`direct-run`): read-only repository commands only — git existence/ancestry and quiet equality, source reads, targeted content search, and the compile/syntax gate. No provider, live probe, fixture execution, deterministic-fixture run, scope verifier, nested dispatch, background job, or any writing command was run in this seat; per the required-check rule, fixture production reachability was established by source inspection, not execution.

Target existence and base ancestry were confirmed; the base-to-target name-status diff contains exactly the seven product paths (changelog, live probe, deterministic fixture, capture helper as an additive file, dispatch wrapper, family-dispatch verifier, and Template 02) with no manifest, schema, route-attestation helper, strict-P3 core, global verifier driver, or frozen-evidence change. Target-to-HEAD and target-to-working-tree quiet equality hold over the seven paths, so checked-out bytes were safe to use. Round-1 D.2 artifacts were not read or reused. The non-blocking observations in §8 do not gate approval and may be pursued outside this slice's authority.
