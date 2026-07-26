---
phase: D.2
role: peer
family: codex
deliverable_id: wave-1-evidence-rfc
status: completed
---

# D.2 Peer Design Review — wave-1-evidence-rfc (#214)

Revision 2 is a substantial improvement and honestly retracts several claims that revision 1 could not support. I independently adjudicated the requested points against `eee01b398a28eedbee18a2a2b5edb96b8e2e9626`. The revision is still design-only: `git diff --name-status 4e3330cc8 eee01b3` reports only the added RFC, `docs/v2/i214-evidence-location-rfc.md`; there is no product-code change, evidence relocation, verifier fixture, executed migration, or shipped runtime claim. §§12.5, 14, and 15 preserve those constraints and keep implementation handles maintainer-gated.

## 1. Receipt-to-artifact laundering

The revision closes the specific accidental first-match/hash-join defect. §8.1 A1–A10 requires the receipt-derived path, a canonical sibling descriptor whose digest equals the requested `aid`, field-for-field asserted provenance, matching bytes/size/format/blob oid, and exactly one acceptable candidate. §8.2 removes catch-all `E_NOT_FOUND`, distinguishes unpublished/incomplete/fetch failure, and makes `E_AMBIGUOUS` fatal. A resolver conforming to that contract cannot silently return A's existing descriptor at A's path for a receipt asserting B.

It does **not**, however, meet the stated G6 acceptance criterion that a receipt can *never* be satisfied by an artifact of different actual provenance when bytes are identical. The three claimed “independent barriers” in §4.4 are not independent provenance anchors:

- The address barrier is defeated by putting the byte-identical Git blob from A at B's derived path. Git blob deduplication makes this ordinary; §5.2 itself explains that identical bytes at N paths are one blob plus N tree entries.
- The seal barrier is defeated by constructing a new descriptor over those same bytes that asserts B's receipt fields. The descriptor is publisher-authored, not an attestation from the producing run.
- The identity barrier then supplies `aid_B`, because `aid` is the hash of that newly constructed descriptor. It proves consistency with the assertion, not that B produced the bytes.

Together, a migration publisher can read A's blob, add it at B's derived path, mint a descriptor naming B, and publish the resulting `aid_B`. If A and B have identical recorded hash, size, format, and suffix, every A1–A10 condition passes. This is precisely re-pointing B's receipt at a different-provenance, byte-identical artifact. §13.2 expressly concedes the enabling fact: “An actor authorized to publish can write a descriptor asserting any provenance.” Calling that “fabrication” does not reconcile it with the absolute G6 wording in §3 or the statement in §13.1 that provenance mutation is detected. The design establishes **declared-provenance consistency**, not production provenance.

This is a remaining **P1** in §§3, 4.4, 8.1, and 13.2. The RFC must either add an independently pre-existing, run-bound anchor that migration cannot mint (for example a capture-time sealed binding/attestation, with an honest legacy limitation), or retract and scope G6 to the actual guarantee: a resolver will not substitute an already-published candidate whose descriptor provenance differs. The latter is weaker but consistent with the unsigned/consistency-only rung.

## 2. Empirical grounding and forward occurrence uniqueness

The reproduced corpus measurements are useful evidence that current historical rows can be deterministically addressed without receipt restamping. They do not prove that `(run_id, slot)` is occurrence-unique beyond the measured snapshot. The RFC repeatedly labels `run_id` primary and unique (§§2.1, 4.2, 10.2), but contains no normative allocation rule, global uniqueness domain, create-time collision check, or semantics for retry, replay, re-dispatch, and restored/duplicated receipt corpora.

A retry that reuses `run_id` and `slot` creates the same logical path. If other provenance fields also remain stable, different bytes produce competing descriptors/aids at one claimed occurrence address; identical bytes collapse into one descriptor even though the RFC calls them distinct occurrences. A changed non-null `capture_id` helps A7 distinguish modern retries, but it does not repair the model's claim that `(run_id, slot)` is the key, and pre-#61 rows explicitly have `capture_id` and `dispatch_id` null. A10 can fail closed when multiple candidates remain visible, but failure is not occurrence uniqueness, and GC or incomplete ref discovery must not determine which replay is observed.

This is a second **P1** in §§2.1, 4.1–4.2, 5.3, 8.1, and 10.2 for the forward protocol. Specify that a `run_id` is globally fresh and never reused across retries/replays/re-dispatches, enforce collision refusal against the authoritative corpus/publication namespace before receipt creation, and define whether a retry is the same occurrence (idempotent, identical descriptor required) or a new occurrence (new `run_id`). Historical derivation remains viable because migration eligibility can freeze and verify uniqueness over the explicitly enumerated legacy corpus; today's 1743/1743 result is evidence for that bounded migration, not a future invariant.

## 3. Crash-safety retraction

The retraction is honest and materially complete. §7.1 withdraws the false pre-ref durability and universal “orphan, never dangling receipt” claim. §§7.2–7.4 separate local and remote properties, enumerate every crash window, and plainly name the remote dangling-receipt case. P-local is supportable for a conforming publisher provided `core.fsync` is configured before object/ref writes: S2 transactionally creates the retention ref with CAS, S2d checks closure and rereads blobs, and S3 writes the receipt only afterward. The claim should be read as a protocol guarantee, not protection from an arbitrary writer bypassing the protocol.

P-remote is correctly conditional on atomic push. There is a small specification tension, but not a hidden risk: §6.3 says failure of any probe, including P4 atomic push, blocks migration, while §7.2 also describes a non-atomic-plus-hook procedure and §7.4 discloses the no-atomic/no-hook residual. Under the stated preflight, that residual is outside authorized migration. An adopter will not reasonably be surprised, though a later revision should remove or explicitly label the non-atomic procedure as informative because the present gate never selects it.

## 4. Ref topology, transactions, fetch, and preflight

These changes address the B.1 concerns:

- §6.1's create-only publication refs retain each publication independently; the fast-forward-only index is discovery-only and rebuildable. Later index advancement cannot make an older publication unreachable.
- §7.2's single `update-ref --stdin` transaction uses `create`, expected-old `verify`/`update`, `prepare`, and `commit`, closing partial local ref state and lost updates.
- §6.2 retracts the forcing same-destination fetch and uses a non-forcing remote-specific namespace, preventing remote fetch from overwriting local evidence refs.
- §6.3 defines eight executable forge probes, records their results, and makes any failure block migration rather than silently weaken the design. The same-repository branch fallback is expressly rejected.

These are sound design corrections, subject to later implementation review and the P1 provenance issue above.

## 5. Rebuttals

Several B.1 framings were too strong, and the revision's evidence corrects them:

- The “path + sha256 only” characterization was wrong. Appendix A.3 correctly identifies the richer historical receipt tuple, and the measured presence of `run_id`, `deliverable_id`, `phase`, and `round` is sufficient to derive a historical logical address without rewriting a receipt. That supports bounded historical addressing, though not the unqualified forward uniqueness inference discussed above.
- Requiring a rebinder's `(commit, tree, path)` to already match would make relocation a no-op. With H2 withdrawn as a mutator and redefined as derive/report/audit only (§15), that proposed remedy is unnecessary and the substitution capability is removed.
- The #129 fields do live in the hygiene sub-block passed as `sub`. `scripts/_lib/capture_hygiene.py:522–650` reads the listed truncation, count, marker, hash, extension, committed-size, and compression fields from it. The real unresolved issue is API shape, addressed below.
- Treating a deliberate SHA-256 collision as the live laundering route overstated a theoretical concern. No public SHA-256 collision is known; the RFC appropriately keeps SHA-256 authoritative, records Git object format, treats SHA-1 blob identity as a consistency cross-check, and fails contradictory bindings rather than choosing one.
- A blanket zero-byte prohibition was wrong. Empty stderr is normal success evidence, and the measured 110/331 rows make provenance-bound exact acceptance the correct remedy.

## 6. R3 capture-hygiene API defect

R3 is real. `validate_capture_hygiene(sub, committed_path, content_bytes)` constructs `Path(committed_path)` and requires `.is_file()`, `.stat().st_size`, the filename/suffix, and gzip probes. Raw bytes returned from a Git object cannot satisfy that API without a bytes/metadata entry point or suffix-preserving materialization.

The effective restriction is sufficient because §8.1 A9 requires validation for every hygiene-bearing row, §12.2 makes successful validation through the R3 entry point an eligibility condition, and H4 depends on R3. The narrower sentence in §11 saying only **truncated** captures are unauthorized is imprecise: the path-dependent committed-size/compression/extension checks apply to untruncated hygiene-bearing rows too. Nevertheless, §§8.1 and 12.2 prevent those rows from migrating without a viable validation path, so this is a wording correction rather than an additional blocking defect. Replace “truncated capture” with “hygiene-bearing capture” wherever the gate is summarized.

## 7. Residual scope discipline

The target delta from base is one 1430-line RFC addition. No evidence file moved, no tracked source or verifier changed, and no `verify-all` fixture was added. §§12.5 and 14 explicitly deny migration, ref creation, server-policy changes, product code, strict-P3 certification, and shipped runtime behavior. §15's six implementation handles are bounded future slices, each requiring its own authorization and lifecycle. The advisory/provider-limited certification posture therefore remains intact.

## Remaining required changes

- **P1 — §§3, 4.4, 8.1, 13.1–13.2:** A publisher can copy A's byte-identical blob to B's derived address and mint B's descriptor/`aid`; all three barriers and A1–A10 pass. Either introduce an independent pre-publication provenance anchor or retract G6 to declared-provenance consistency and explicitly state that legacy identical-byte origin cannot be proven.
- **P1 — §§2.1, 4.1–4.2, 5.3, 10.2:** Snapshot uniqueness is treated as a forward invariant without a generation/collision/retry contract. Define and enforce fresh `run_id` allocation and explicit idempotent-retry versus new-occurrence semantics; scope measured uniqueness to historical migration eligibility.

## Verdict
Request changes
