---
id: v2-i214-evidence-location-rfc
type: atom
role: design-rfc
bundle: llm-dev-v2
status: design
date: 2026-07-24
target_release: unassigned
ship_now: false
issue: 214
inputs:
  - docs/v2/v2-proposal.md
  - docs/review-board-archival-policy.md
  - docs/specs/i129-capture-spec.md
related:
  - v2-i66-signed-provenance-rfc
  - i129-capture-spec
---

# RFC (design-only): evidence location — relocating the lifecycle evidence corpus out of the product tree (#214)

> **Design-only. Ships no relocation, no resolver, and no product code in
> this lane.** This RFC records the design for moving the lifecycle evidence
> corpus (`review-board/` and its `.raw/`, `.prompts/`, `.route-attestation/`
> subtrees) out of the product tree while keeping it in-repo and mechanically
> verifiable. It moves **no** evidence file, changes **no** receipt, adds
> **no** `verify-all` fixture beyond this document, and claims **no** runtime
> migration. Implementation is contingent on explicit maintainer
> authorization. Until that authorization lands, `review-board/` remains the
> live, authoritative, product-tree evidence corpus and every existing
> verifier reads it exactly as today.

## 1. Status and scope

- **Status:** `design`. `ship_now: false`. `target_release: unassigned` —
  no implementation is scheduled by this lane; scheduling is a maintainer
  decision downstream of this RFC's design-complete disposition.
- **Issue:** #214 (framework, enhancement). Design-complete acceptance:
  this RFC is reviewed to design-complete; **no** evidence file is relocated
  by this lane; the issue is closed design-complete only under maintainer
  authority at the declared integration barrier.
- **In scope (design only):** the evidence identity model; the protected and
  fetchable reference namespaces; the two-phase publication protocol; resolver
  success/failure behavior; retention, garbage collection, and orphan cleanup;
  historical dual-read without rewriting evidence; the interaction with the
  existing `review-board/` paths and with #129 (orthogonal, already shipped);
  migration and rollback boundaries; security and trust properties; explicit
  non-goals; and bounded implementation handles.
- **Out of scope (hard):** relocating or moving any evidence file; shipping
  any product code, resolver, or wrapper; adding a `verify-all` fixture beyond
  this doc; any claim that runtime migration shipped.

## 2. Problem and root cause

Lifecycle evidence is stored **inside the product tree** at fixed working-tree
paths, and receipts bind those paths by value. A receipt row in
`review-board/<deliverable>-receipts.yaml` pins, per run, fields such as
`output_artifact_path` + `output_artifact_sha256`,
`transcript_or_log_path` + its sha, `stderr_path` + `stderr_sha256`, and
`dispatch_intent_path` / `dispatch_result_path`. `scripts/verify-lifecycle.sh`
requires each cited path to **exist in the working tree** and to **hash-match**
its recorded sha256; `scripts/verify-family-dispatch.sh --require-complete`
recomputes sha256 over the declared capture paths.

This produces the recurring **receipt↔evidence-drift** failure class:

- Evidence is append-only and grows by dozens of files per deliverable
  (650+ tracked files by v1.12.0; ~437 files / ~14 MB in one adopter per #129).
  In evidence-heavy adopter repos the corpus becomes ~94% of a PR's changed
  lines, drowning the reviewable product diff.
- Because path **and** hash are pinned by value, evidence **cannot be moved,
  archived, compressed, or pruned** without breaking mechanical
  re-verification. `docs/review-board-archival-policy.md` records the current
  tooling boundary exactly: `scripts/llm-dev rebind-artifact` rebinds
  *dispatch-result* rows only; **no receipt-rebinding command exists**, so any
  bulk move of receipt-cited paths fails `verify-lifecycle`.
- The product tree and the evidence corpus therefore share one namespace and
  one mutation surface, so routine evidence growth is indistinguishable, at the
  VCS layer, from product change.

**Root cause:** evidence identity is *location-coupled* (a mutable working-tree
path) rather than *content/commit-coupled*. The fix class is to give evidence a
**relocation-invariant identity** and a **resolver** that maps that identity to
bytes, so evidence can live outside the product tree while every receipt stays
mechanically verifiable and byte-stable.

## 3. Design goals and preserved invariants

**Goals.** (G1) Evidence identity survives relocation. (G2) The product PR diff
no longer carries the evidence corpus. (G3) Every existing certified lifecycle
remains verifiable byte-for-byte, with no receipt rewrite and no evidence
rewrite. (G4) A single resolver is the one source of truth for producer and
verifier. (G5) Rollback is always available and never destroys evidence.

**Preserved invariants (non-negotiable).** (I1) Nothing is deleted; archival is
relocation-with-rebinding, never loss (archival policy Rule 1). (I2) sha256
binds committed bytes *as stored*; verification never hashes a decompressed or
re-derived representation (consistency rung; #129). (I3) The author family is
never a countable review seat, and no relocation scheme changes seat counting.
(I4) Receipts stay unsigned/consistency-bound in this RFC — authenticity
(signing) is the separate #66 rung and is explicitly **not** introduced here.

## 4. Evidence identity model (immutable identity)

Evidence identity is a tuple that is **stable under relocation** and
**self-verifying**:

```
evidence_id := {
  commit:  <40-hex>      # git commit whose tree contains the bytes at publish time
  tree:    <40-hex>      # tree object id of the evidence root at that commit
  path:    <str>         # logical path of the artifact WITHIN the evidence tree
  hash:    sha256:<64-hex>  # sha256 of the committed bytes AS STORED
  size:    <int>         # exact committed byte length
  format:  <enum>        # storage format of the committed bytes (see below)
}
```

- **commit/tree identity** anchors the artifact to an immutable git object
  graph: the `tree` id is the reduced, relocation-invariant anchor (a tree can
  be re-pointed by many refs and re-fetched from any mirror without changing its
  id), while `commit` records the publish context. Identity is therefore
  independent of *where* the working-tree copy lives.
- **path** is the *logical* path inside the evidence tree (e.g.
  `<deliverable>/B.1/<capture_id>.raw.txt`), decoupled from the product-tree
  path a receipt historically cited (§9 handles the historical mapping).
- **hash** is the existing sha256 contract, unchanged: bytes as stored (I2).
- **size** is a cheap, independent second check that fails fast on truncation
  or padding before a full hash is computed, and bounds resolver fetch cost.
- **format** ∈ { `identity` (raw bytes), `gzip` (the #129 fixed-container gzip,
  wbits=31, mtime=0) }. `format` is descriptive of the stored bytes only; the
  sha256 always binds the stored bytes, never the decompressed form (I2). No new
  format is introduced by this RFC beyond the two #129 already defines.

An `evidence_id` is **valid** iff the object addressed by `(tree, path)`
resolves to bytes whose sha256 equals `hash` and whose length equals `size`.
Two receipts citing the same bytes produce byte-identical `evidence_id`
tuples regardless of storage location — this is the relocation invariant.

## 5. Reference namespaces (protected and fetchable)

Relocated evidence is anchored by git refs so the commit/tree objects are
retained and fetchable without polluting branch history or the product PR diff.

- **Protected namespace — `refs/evidence/*`.** Evidence commits are anchored
  under a dedicated, non-branch ref namespace, e.g.
  `refs/evidence/<deliverable_id>`. These refs are **protected**: force-update,
  deletion, and rewrite are denied by server policy except through the
  authorized GC path (§7). They are **not** `refs/heads/*`, so they never appear
  as branches, never enter the product PR diff, and never merge into `main`.
- **Fetchable namespace — `refs/evidence/*` mirrored to a fetch refspec.** A
  fetch refspec (e.g. `+refs/evidence/*:refs/evidence/*`) makes evidence
  objects retrievable on demand by any clone or verifier, exactly like
  `refs/notes/*` or `refs/pull/*` are fetchable without being local branches.
  Fetch is **read-only** for verifiers.
- **Namespace separation is the mechanism** that removes evidence from the
  product diff (G2) while keeping it in-repo and fetchable (G3): the product
  worktree stops tracking the corpus, but `refs/evidence/*` retains every byte
  under an immutable, protected, fetchable ref.

Namespace policy is declarative and lives with the design; this RFC does not
create refs or configure server policy.

## 6. Two-phase publication

Publication of evidence to the protected namespace is **two-phase** so a
receipt is never written that cites an object not yet durably fetchable:

1. **Phase 1 — stage and pin (write objects, no receipt).** Finalize the
   artifact bytes (reusing the #129 `finalize` step where hygiene is enabled),
   compute `{hash, size, format}`, write the blob/tree/commit objects, and
   advance the protected ref to include them. The `evidence_id` is now
   computable and the object is fetchable. No receipt row is emitted yet.
2. **Phase 2 — bind and commit receipt (write receipt, objects already
   durable).** Only after Phase 1 confirms the object is present under
   `refs/evidence/*` and re-reads byte-identically (hash+size match) is the
   receipt row written with the full `evidence_id`. The product-tree commit
   then contains only the receipt (small, reviewable), never the evidence
   bytes.

**Crash/interrupt semantics.** Phase 1 is idempotent (content-addressed writes;
re-running yields the same objects). A crash between phases leaves a durable,
fetchable object with **no** referring receipt — an *orphan* (§7), never a
dangling receipt. A receipt is therefore only ever emitted for an object proven
fetchable, closing the drift class at write time.

## 7. Resolver, retention, GC, and orphan cleanup

### 7.1 Resolver success and failure

The resolver is the single source of truth mapping `evidence_id` → bytes, used
by **both** producer and verifiers (mirrors #129's single-source design where
`capture_hygiene` serves producer and verifier alike).

Resolution order for a given `evidence_id`:

1. **Working tree / historical path** (dual-read, §8) — if a byte-matching file
   exists at the legacy product-tree path, use it.
2. **Local object store** — resolve `(tree, path)` from local git objects.
3. **Fetch** — fetch `refs/evidence/*` (read-only) and resolve from the
   retrieved objects.

- **Success** is defined *only* by content, never by location: a resolution
  succeeds iff the resolved bytes satisfy **both** `sha256 == hash` **and**
  `len == size`. On success the resolver returns the bytes (and, for `gzip`
  format, the caller decides whether to scan decompressed content — the sha
  still binds stored bytes). A successful resolution via any tier is
  indistinguishable to the verifier: **byte-equal is byte-equal.**
- **Failure is explicit and typed**, never silent:
  - `E_NOT_FOUND` — no tier produced the object (missing ref, unfetchable
    remote, deleted local copy).
  - `E_HASH_MISMATCH` — bytes found but sha256 differs (tamper/corruption).
  - `E_SIZE_MISMATCH` — length differs (truncation/padding); fails before hash.
  - `E_FORMAT_UNSUPPORTED` — declared `format` not recognized.
  Every failure is **non-zero exit + typed reason**, propagated so
  `verify-lifecycle.sh` / `verify-family-dispatch.sh` fail closed. A resolver
  that cannot prove byte-equality MUST fail; it MUST NOT substitute, repair, or
  approximate evidence.

### 7.2 Retention, garbage collection, orphan cleanup

- **Retention.** Any object referenced by any receipt (current or historical)
  is **retained forever** (I1). Because `refs/evidence/*` is a GC root, reachable
  evidence is never collected by ordinary `git gc`.
- **Garbage collection (authorized only).** GC targets **only** objects that no
  receipt in the entire receipt corpus references — i.e. proven-unreferenced
  orphans. GC is the *single* authorized mutation of the protected namespace
  (§5) and requires: (a) a full receipt-corpus reachability scan proving zero
  references, (b) an audit-logged reason, and (c) two-person / maintainer
  authority. GC never touches a referenced object.
- **Orphan cleanup.** An orphan is a fetchable object with no referring receipt
  (e.g. from a Phase-1 crash, §6). Orphans are *safe by construction* (no
  receipt depends on them) and are the only GC-eligible class. Cleanup is
  reporting-first: list orphans, prove non-reference, then collect under the GC
  authority above. No orphan is ever deleted merely for being old.

## 8. Historical dual-read (no evidence rewrite)

Existing receipts cite product-tree paths (e.g.
`review-board/<name>.md`, `review-board/.raw/<capture_id>.raw.txt`). This RFC
**rewrites none of them** and rewrites **no evidence bytes**.

- **Dual-read.** The resolver (§7.1 tier 1) reads legacy receipts by treating
  the cited product-tree `path` + recorded `sha256` as an `evidence_id` with an
  implicit `commit/tree` = the receipt's own commit context. If the byte-matching
  file exists at the legacy path, it resolves there; if it has been relocated,
  the same `sha256` resolves it from `refs/evidence/*`. **The sha256 is the join
  key** across old and new location — no restamping, no path rewrite, no
  re-hashing.
- **No back-migration, no equivalence claim.** Historical receipts keep their
  literal recorded paths; the relocated corpus is a *superset addressing* of the
  same bytes, never a replacement. This mirrors the v1→v2 run-id coexistence
  posture: assert coexistence, never equivalence; disjoint addressing, no
  restamping.
- **Verifier compatibility.** A verifier that predates the resolver still passes
  on any lifecycle whose evidence remains at its legacy path (the default until
  a maintainer authorizes relocation), so this RFC is backward-compatible by
  construction.

## 9. Interaction with existing `review-board/` paths and #129

- **`review-board/` today is unchanged.** Its subtrees `.raw/` (raw transcripts
  + stderr), `.prompts/` (immutable prompt inputs), `.route-attestation/`
  (live-probe attestations), plus `_baselines/`, `_invalidated/`, and the
  per-deliverable receipts/dispatch/verdict artifacts, remain the live
  authoritative corpus. This RFC's logical evidence tree (§4) mirrors this
  structure so relocation is a *namespace move*, not a re-organization.
- **Archival policy alignment.** This RFC generalizes
  `docs/review-board-archival-policy.md`: "archival = relocation with
  rebinding, never loss" becomes "relocation with **content-addressed**
  rebinding," and the missing receipt-rebinding command the policy flags is
  precisely the resolver-backed capability this RFC designs (as a bounded
  implementation handle, §11 — not shipped here). Rule 3 (`.prompts/` and
  `.raw/` move with their round) is preserved: a round's artifacts share one
  evidence commit.
- **#129 is orthogonal and already shipped.** `scripts/_lib/capture_hygiene.py`
  (V2-I129, Move 6 slice 5) governs *how bytes are finalized before hashing*
  (deterministic head/tail truncation + fixed-container gzip, default-off).
  This RFC governs *where the already-finalized bytes live and how their
  identity survives relocation*. They compose cleanly: #129 produces the
  committed bytes and their `format`; this RFC's `evidence_id` records
  `{hash, size, format}` over exactly those bytes (I2). This RFC introduces no
  new hygiene, changes no #129 behavior, and does not gate or depend on #129 at
  runtime.

## 10. Migration and rollback boundaries

- **Migration is maintainer-gated and out of scope for this lane.** When
  authorized, migration is per-deliverable and monotonic: (a) publish the
  deliverable's evidence to `refs/evidence/*` (§6), (b) verify every receipt
  resolves via the resolver, (c) *only then* remove the product-tree copies in
  a separate, reviewable commit. Bytes exist under the protected ref before any
  working-tree copy is removed.
- **Rollback boundary.** Rollback = re-materialize the product-tree copies from
  `refs/evidence/*` (bytes are still present and byte-identical) and revert the
  removal commit. Rollback is always available because migration never deletes
  evidence — it only stops *tracking* it in the product tree (I1, G5). No
  receipt is rewritten in either direction.
- **Barriers.** No migration step, ref creation, server-policy change, or
  product-tree removal is performed by this lane. The integration barrier for
  #214 is design-complete disposition under maintainer authority.

## 11. Security and trust properties

- **Tamper-evidence unchanged and strengthened.** Identity binds `sha256` +
  `size` over stored bytes; any mutation flips the hash (and usually the size),
  yielding `E_HASH_MISMATCH` / `E_SIZE_MISMATCH` fail-closed (§7.1). Relocation
  does not weaken the existing consistency rung.
- **Trust boundary.** This RFC provides **consistency + coverage** (the bytes
  are what the receipt says, resolvable from an immutable object graph). It does
  **not** provide **authenticity** (a signature proving *who* produced the
  bytes) — that is the separate #66 signed-provenance rung (I4). No key
  material, no signing, and no attestation schema is introduced here.
- **Protected-namespace integrity.** `refs/evidence/*` is force-update/delete
  protected except via the audited GC path (§7.2), so an attacker cannot
  silently rewrite history-anchored evidence by moving a ref.
- **No new exfiltration/transmission surface.** Fetch is read-only; publication
  is local object writes + a ref advance. This RFC authorizes no external
  transmission.
- **Redaction honesty (via #129).** Where truncation was applied, omitted bytes
  are absent by construction and recorded truthfully as `omitted_bytes`; the
  resolver never presents a reconstructed middle as complete evidence.

## 12. Non-goals (explicit)

- **N1.** Not relocating any evidence file in this lane (design-only).
- **N2.** Not shipping a resolver, wrapper, ref tooling, server policy, or any
  product code.
- **N3.** Not introducing authenticity/signing (that is #66).
- **N4.** Not changing #129 capture-hygiene behavior or coupling to it at
  runtime.
- **N5.** Not rewriting, restamping, or back-migrating any historical receipt or
  evidence artifact.
- **N6.** Not adding a `verify-all` fixture beyond this document; not modifying
  the existing verifier gates.
- **N7.** Not claiming strict-P3 certification or that runtime migration
  shipped.
- **N8.** Not changing seat-counting, review-round ceilings, or the author-seat
  exclusion.

## 13. Bounded implementation handles

Each handle is a *future*, maintainer-gated slice — none is authorized or
shipped by this lane:

- **H1 — resolver library** (single source of truth for producer + verifiers),
  with the typed success/failure contract of §7.1; the natural sibling of
  `scripts/_lib/capture_hygiene.py`.
- **H2 — receipt-rebinding command** — the capability
  `docs/review-board-archival-policy.md` flags as missing; content-addressed so
  a receipt's path can be re-pointed to a relocated object *iff* `sha256`/`size`
  match.
- **H3 — publication tooling** implementing the two-phase protocol (§6) and the
  `refs/evidence/*` advance.
- **H4 — verifier integration** — `verify-lifecycle.sh` /
  `verify-family-dispatch.sh` gain a resolver read path behind a default-off
  flag, preserving legacy dual-read (§8) until a lifecycle is migrated.
- **H5 — GC/orphan tooling** implementing the reporting-first, audited,
  reference-proving GC of §7.2.

Each handle ships only under its own review lifecycle with explicit maintainer
authorization.

## 14. Open questions

- **Q1.** Ref granularity: one `refs/evidence/*` per deliverable vs. per
  release-line vs. a single rolling ref — trade-off between fetch cost and ref
  proliferation.
- **Q2.** Whether the fetch refspec ships default-on for adopters or stays
  opt-in during the coexistence window.
- **Q3.** Interaction with adopter forges that restrict custom ref namespaces
  (fallback: a dedicated evidence branch outside the product PR).
- **Q4.** Whether `size` should be promoted into historical receipts lazily on
  first successful resolution (non-rewriting cache) or recomputed each time.

## 15. Provider posture and review disposition

This lane is provider-limited: the strict-P3 quorum is unavailable and
certification is **HELD**. This RFC is **not** certified strict-P3 and makes no
such claim. External adversarial review of this RFC would require transmission,
which is **not** authorized in this lane; the terminal state for the lane is:
this RFC authored, the doc-set validation gates run at honest exit codes, and a
single scoped local commit. A prepared (unsent) external review-packet manifest
accompanies the lane report. Design-complete disposition, issue closure, merge,
tag, release, and any transmission remain maintainer-deferred.
