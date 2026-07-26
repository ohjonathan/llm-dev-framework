---
phase: B.1
role: peer
family: codex
deliverable_id: wave-1-evidence-rfc
status: completed
---

# B.1 Design Review — wave-1-evidence-rfc (#214)

## Findings

### P1 — Historical SHA-only lookup can launder evidence and does not define a verifiable immutable binding (§§4, 8, 10–11)

The new identity includes `commit`, `tree`, `path`, `hash`, `size`, and `format`, but a historical receipt contains only its legacy path and hash. Section 8 says to infer commit/tree from the receipt's “own commit context” and, after relocation, resolve “the same `sha256`” from `refs/evidence/*`; it does not define how that commit context is obtained, how it maps to a particular evidence tree/path, or how the missing size/format are bound without rewriting the receipt. A corpus-wide hash search is not the full identity from §4 and proves only possession of equal bytes, not that those bytes were the artifact produced by the claimed dispatch. An authorized publisher could copy bytes from another run (or deliberately exploit a SHA-256 collision), publish them under the target run's logical path, and make the old receipt resolve even though the target dispatch never produced that object. The RFC honestly defers signer authenticity to #66, but its “consistency + coverage” and immutable-object-graph claims still overstate what this unbound join establishes.

Require a versioned, append-only migration index whose entries bind the literal historical receipt identity (receipt blob/commit plus field/path/hash) to one exact evidence object identity, with collision refusal when one legacy key maps to non-identical candidates. Define how that index is authenticated/authorized, retained, and verified without changing the historical receipt. Treat SHA collision or contradictory metadata as a dedicated fatal ambiguity, never first-match success. Also specify whether zero-byte evidence is permitted and, if so, require ordinary exact-object/path binding rather than accepting any empty blob.

### P1 — The two phases do not guarantee “orphan, never dangling receipt” under ref races, later advancement, or GC (§§5–7)

Writing objects and advancing a ref before committing a receipt covers only one local happy-path ordering. A crash before ref update leaves unreachable staged objects, not the RFC's defined “fetchable orphan.” A crash after ref update leaves an orphan as claimed. But two publishers advancing `refs/evidence/<deliverable_id>` concurrently can lose one update unless the ref update is compare-and-swap and the commits are merged/retried. Worse, Phase 2 proves the object reachable at one instant; a subsequent ref advance can remove that commit from reachability before the receipt becomes visible or before the “entire receipt corpus” scan sees it. GC may then collect an object cited by the committed receipt. Server acceptance of a product commit and evidence-ref retention are not atomic, so the absolute guarantee is unsupported. A partial/shallow fetch, missing promised object, malformed tree, wrong object type, or remote advertising the ref without delivering its closure also falls outside the four stated resolver errors.

Define an append-only reachability topology and atomic compare-and-swap publication protocol, including retry/merge behavior and a durable pending pin that survives until the receipt is observable to the exact corpus snapshot used by GC. GC must synchronize with publishers and scan a specified authoritative set of product refs plus migration-index roots; “entire receipt corpus” is not operationally defined. Specify fsync/server acknowledgement and full object-closure verification before Phase 2. Add typed failures for invalid identity/schema/path, ambiguous resolution, object/type/tree corruption or missing closure, fetch/auth/network/protocol failure, and ref-race/conflict. `E_NOT_FOUND` must not collapse a reachable advertised ref with a missing object into ordinary absence.

### P1 — Migration and rollback cannot preserve old verification as written (§§8, 10, 13)

The migration removes legacy files while old verifiers only know working-tree paths; §8 explicitly promises compatibility only while those files remain. After removal, an old receipt can be checked only by a newly integrated resolver, so “every existing certified lifecycle remains verifiable” needs a precise minimum verifier/version and the migration index described above. Rollback is also not symmetric: re-materializing files and reverting the removal commit restores old-verifier operation only if logical evidence paths map bijectively to the original byte-exact Git paths. That mapping is currently unspecified, and H2 contradicts N5/§8 by proposing a “receipt-rebinding command” that re-points a receipt path, which would rewrite/restamp the very historical receipt the RFC says is immutable.

Make migration conditional on a complete dry-run manifest recording every original Git pathname and mode, exact target identity, and reverse mapping. Preserve that manifest under an immutable retained root. Reject missing, duplicate, ambiguous, or non-regular entries before removing anything. Separate new-receipt binding from historical migration: H2 must not mutate historical receipts. State plainly that post-migration verification requires the resolver-aware verifier and define rollback verification with both old and new verifiers before declaring it complete.

### P2 — Identity is not canonical, relocation-invariant, or safe on the supported macOS filesystem (§4)

The tuple includes publish commit, whole evidence-root tree, and logical path, so identical bytes republished in a new commit, placed under another path, or accompanied by an unrelated sibling change receive different IDs. Thus “two receipts citing the same bytes produce byte-identical `evidence_id` tuples regardless of storage location” is false. Conversely, neither path grammar nor canonical serialization is defined. Git permits byte pathnames and case-distinct names that cannot be represented safely by the proposed `<str>` or simultaneously materialized on the common case-insensitive macOS filesystem (`B.1/x` versus `b.1/x`); Unicode normalization creates another alias class. A rollback can overwrite or strand one artifact.

Choose and state whether this is an occurrence identity or content identity; do not claim both. Define a canonical encoded schema and strict path rules (relative bytes/UTF-8 policy, normalization, separators, no dot segments, case-fold collision check, file mode/type, maximum lengths), enforced before publication for the full tree. Define equality and duplicate-publication semantics. Verify the Git object algorithm/object type and `(tree,path)` blob identity in addition to SHA-256/size; if multiple representations are legitimate, they are distinct occurrences even when their bytes match.

### P2 — Retention and namespace protection are underspecified for real Git hosting (§§5, 7, 14)

The example force-fetch refspec (`+refs/evidence/*:refs/evidence/*`) can overwrite local evidence refs and makes “protected” a server-specific assertion, while custom namespaces are left as an open question. A rolling or per-deliverable ref can cease retaining prior commits when advanced unless ancestry is mandatory; ordinary Git GC only preserves what remains reachable. The dedicated-branch fallback also conflicts with the promise that evidence never enters branch/product history unless its exact isolation and protection semantics are defined.

Resolve ref granularity, ancestry rules, forge capability requirements, fetch destination, authorization, and failure posture before design approval. Protection must be a deployable prerequisite tested per supported forge, not a declarative hope. A forge lacking the required immutable/append-only semantics should fail migration rather than silently take a weaker fallback.

## Confirmed scope and #129 interaction

`git diff --stat 4e3330cc8 bcf3bbe` reports exactly one added 385-line file, `docs/v2/i214-evidence-location-rfc.md`; no product code, evidence file, verifier fixture, or runtime migration is in the target delta. The RFC also explicitly claims design-only status and does not claim strict-P3 certification.

Inspection of `scripts/_lib/capture_hygiene.py` supports the narrow #129 orthogonality claim: it finalizes bytes before receipt append, hashes stored bytes, uses fixed-container gzip, validates through the same library, and does not choose evidence location. The RFC should retain #129 metadata when constructing new identities, but relocation need not change hygiene behavior. This confirmation does not cure the identity, provenance, publication, or migration blockers above.

## Verdict
Request changes
