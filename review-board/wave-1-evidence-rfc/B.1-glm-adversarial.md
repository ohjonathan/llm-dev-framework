---
phase: B.1
role: adversarial
family: glm
deliverable_id: wave-1-evidence-rfc
status: completed
---

# B.1 Adversarial Design Review — wave-1-evidence-rfc (#214)

Reviewed `docs/v2/i214-evidence-location-rfc.md` (385 lines, the sole delta;
`git diff --stat 4e3330cc8 bcf3bbe` confirms design-only scope — no product
move). Cross-checked §9/#129 orthogonality against
`scripts/_lib/capture_hygiene.py`.

## P1 — Receipt→artifact laundering via duplicate-content join (§7.1 × §8 × H2)

**The flaw.** §7.1 defines resolver success *by content only*: "a resolution
succeeds iff the resolved bytes satisfy both `sha256 == hash` and `len == size`.
… A successful resolution via any tier is indistinguishable to the verifier:
byte-equal is byte-equal." §8 then makes the join from a legacy receipt to the
relocated corpus content-only as well — "If the byte-matching file exists at the
legacy path, it resolves there; if it has been relocated, the same sha256
resolves it from `refs/evidence/*`. The sha256 is the join key." Legacy
receipts (per §2) carry `path + sha256` only — no evidence-tree `(commit, tree)`
and no logical evidence path. They cannot carry `(tree, path)`: the legacy path
is a product-tree path; the evidence-tree logical path is a different string
that the legacy receipt never recorded and that §8/I2/N5 forbid restamping in.

**Concrete failure scenario (no attacker required).**
1. Dispatch A (success) produces an **empty** `stderr` capture:
   `review-board/.raw/A.stderr.txt`, `stderr_sha256 =
   e3b0c44…b855` (sha256 of zero bytes), size 0. Empty stderr on a successful
   dispatch is the *normal* case on this repo.
2. Dispatch B (a *different* deliverable/wave) also produced an empty stderr:
   `review-board/.raw/B.stderr.txt`, same sha256, same size 0. Distinct
   artifacts, identical `(hash, size)`.
3. Migration publishes A's bytes to `refs/evidence/<dA>` under evidence-tree
   path `<dA>/B.1/A.stderr.txt`. B was never re-published (it predates the RFC,
   or its wave ran before relocation was authorized).
4. Post-migration the product-tree copies are removed (§10 step c). For receipt
   B, tier-1 (legacy path) now fails; tier-2 (local object store at the
   receipt's historical commit) fails on a **shallow clone** — and this RFC's
   entire stated motivation (§2: "~437 files / ~14 MB in one adopter") is the
   class of adopter that shallow-clones. Tier-3 fetches `refs/evidence/*` and
   "the same sha256 resolves it" — i.e. returns **A's object** (hash+size
   match). Receipt B now verifies against an object produced by dispatch A's
   stderr capture. Silent **success**, not an error.

This is precisely the laundering the mandate names as most important: a receipt
points at an artifact that was **never produced by the dispatch it claims**, and
the verifier reports green. "Byte-equal is byte-equal" (§7.1) is the policy that
converts a provenance gap into a silent substitution. The realistic content
classes are common on this repo, not adversarial: empty stderr (success),
identical reused prompt-input files across waves, identical route-attestation
probes on repeated runs — any byte-identical pair where only one was published.

**The finding is structural, not accidental.** Handle **H2** ("receipt-rebinding
command … content-addressed so a receipt's path can be re-pointed to a
relocated object *iff* `sha256`/`size` match") officially encodes this
substitution primitive as a bounded future capability. The bound (`sha256`/size
match) is the *exact insufficient bound* — H2 is a documented receipt-rewriter
whose acceptance criterion cannot tell A-stderr from B-stderr. The laundering
isn't an oversight the implementer might introduce; it is the spec.

**Why §11's trust boundary overstates.** §11 claims "consistency + coverage (the
bytes are what the receipt says, resolvable from an immutable object graph)." It
delivers *consistency* (bytes match the recorded hash) but only *per-hash*
coverage: for any duplicate-content pair, "some matching object exists" ≠ "the
artifact this dispatch produced." §11 defers *authenticity* to #66 — fair — but
does not name the gap actually exposed here: **provenance binding for
byte-identical artifacts**, which authenticity would close but which §11 does not
even disclaim. §7.1's "indistinguishable to the verifier" framing presents a
trust hole as a design virtue (G4). The boundary should read: *"this RFC binds
a receipt to bytes that hash-match, not to the specific artifact the dispatch
produced; for byte-identical artifacts the resolver cannot distinguish them,
and authenticity (#66) is required to close that."*

**Tier-2 mitigation is partial.** If "implicit commit/tree = the receipt's own
commit context" (§8) is read as "the receipt's historical commit + the legacy
path," then tier-2 pins the exact blob immutably and is sound — but §8 then
makes `refs/evidence/*` redundant for legacy receipts (the historical commit
already retains the bytes). Under the *other* natural reading — the join to
`refs/evidence/*` is sha256-only as §8 literally states ("the same sha256
resolves it from `refs/evidence/*`") — the laundering above stands whenever
tiers 1 and 2 both miss. **§8 must disambiguate which object (tree, path) tier-3
queries**, because under one reading legacy receipts are sound but the RFC's
protected namespace is pointless for them, and under the other reading
laundering is live for shallow-clone adopters. Either way the design is
under-specified on its central trust property.

## P2 — Retention guarantee (I1, §7.2) silently depends on an unspecified ref topology

§7.2: "Any object referenced by any receipt (current or historical) is
retained forever (I1). Because `refs/evidence/*` is a GC root, reachable
evidence is never collected by ordinary `git gc`." This is only true if every
*evidence commit* ever published remains reachable from a GC root. The RFC never
specifies the ref **topology**. §5 says refs are force-update/delete-protected
(except via audited GC) — so how does a *new* evidence commit for an existing
deliverable get added to `refs/evidence/<deliverable_id>`?

- If by **replace/force-update**: forbidden by §5 except via GC, so the ref
  cannot grow at all — a second publish for the same deliverable cannot land
  without violating the protection it cites for retention.
- If by **fast-forward chain** (each new commit's parent = previous tip):
  retention holds and historical commits stay reachable. The RFC never states
  this. §14 **Q1** asks about ref *granularity* (per-deliverable vs. per-release
  vs. rolling) but never asks about ref *topology*. The I1 invariant depends on
  an unstated assumption.

**Failure scenario.** Wave-1 publishes deliverable D's evidence to
`refs/evidence/<D>` → commit C1, tree T1. Wave-2 re-publishes (re-publication
acquires a second identity — see next finding) → commit C2 with a tree that
does *not* contain wave-1's blobs. If the ref advance is non-chained, C1's
objects become unreachable from `refs/evidence/<D>` → GC-eligible → contradicting
I1. Receipts citing C1's `(tree, path)` then fail tier-2 of §7.1, fall to
tier-3's sha256-join, and **couple directly into the P1 laundering hole**.
Retention failure does not fail closed; it degrades silently into the
substitution tier. That coupling is the expensive-to-discover-during-implementation
property this board exists to surface.

## P2 — §6 crash safety overstates the pre-ref-update window

§6: "A crash between phases leaves a durable, fetchable object with no
referring receipt — an orphan, never a dangling receipt." §7.2 then defines an
orphan as "a fetchable object with no referring receipt." Phase 1 is "write
the blob/tree/commit objects, **and** advance the protected ref to include
them." A crash **between object-write and ref-advance** leaves loose objects
with no ref:

- **Not durable.** Loose objects not reachable from any ref are collectable by
  ordinary `git gc` — exactly the "never collected" property §7.2 claims for
  reachables, and precisely absent here.
- **Not fetchable.** Fetch follows refs; an object under no ref is not on any
  fetch refspec, so tier-3 cannot retrieve it.

So §6's "durable, fetchable orphan" claim holds only for the
post-ref-update-crash interleaving, not the pre-ref-update one. The §6
idempotency note ("content-addressed writes; re-running yields the same
objects") addresses only object-write idempotency, **not** ref-advance
idempotency: a re-run that detects "objects already exist" and skips the
ref-advance leaves the ref forever unadvanced, silently converting a
recoverable orphan into an unreachable (and GC-eligible) loose object. §6
should treat the ref-advance step as part of the idempotent unit, or narrow
"durable, fetchable" to "after the ref-advance sub-step completes."

## P2 — §4 identity invariant violated by re-publication / differing path

§4: "Two receipts citing the same bytes produce byte-identical `evidence_id`
tuples regardless of storage location — this is the relocation invariant." This
is too strong.

- **Re-publication.** The same bytes re-published under a new evidence commit
  acquire a new `commit` (and potentially new `tree`) while keeping
  `(path, hash, size, format)`. One artifact now has **two** valid
  `evidence_id`s. Two receipts citing the same byte-set produce *non-identical*
  tuples if one was written pre- and one post-re-publication.
- **Differing logical path.** The same bytes published at two evidence-tree
  paths (e.g. `<d1/B.1/A.raw.txt>` and `<d1/B.2/A.raw.txt>` — round-sharing per
  §9 Rule 3) yield two distinct `evidence_id`s for one artifact.

Neither case is itself a laundering vector (both resolve the same bytes), but
the literal §4 invariant is false. The invariant holds only for *working-tree
location* moves of the *same published object*, not across re-publication or
re-pathing — and §4 conflates "storage location" (working-tree path) with
"publication context" (`commit`/`tree`). H2 (receipt rebinding) plus this
multi-identity property together describe how a receipt can legitimately be
re-pointed across identities — the laundering surface H2 exposes.

## P2 — §9 "orthogonal to #129" holds at byte-finalization, not at verification

§9 asserts #129-orthogonality and §11 leans on "Redaction honesty (via #129)."
Verified against `scripts/_lib/capture_hygiene.py`: `validate_capture_hygiene`
(L522–659) requires the receipt's hygiene **sub-block** to carry
`truncated`, `original_sha256`, `marker`, `omitted_bytes`, `head_bytes`,
`tail_bytes`, `final_uncompressed_bytes`, `retained_bytes`, `extension`,
`committed_bytes`, `compression` (L532, 539, 568, 584, 591, 606, 643). It
reconstructs the truncation marker from these (L613) and checks marker
placement at the declared head offset (L626) — a strong redaction-honesty
invariant.

The RFC §4 `evidence_id := {commit, tree, path, hash, size, format}` carries
only `size` (≈ `committed_bytes`) and `format` (≈ `compression`). **It drops
_every other_ field `validate_capture_hygiene` needs** — `truncated`,
`original_sha256`, `marker`, the count fields. §7.1's resolver success
criterion is `sha256 == hash && len == size` only; it does not invoke
`validate_capture_hygiene`, and the `evidence_id` tuple does not carry the
metadata required to invoke it. So for a **relocated *truncated* capture**, the
resolver path returns bytes that match hash+size but silently **drops the
marker-placement / `original_sha256` / count-consistency / final-size checks**
that `validate_capture_hygiene` enforces — the exact "redaction honesty"
checks §11 claims carry through "via #129."

§9 is true at byte-finalization (this RFC touches `capture_hygiene.py` not at
all). §9/§11 are false at verification for relocated truncated captures: the
resolver as specified cannot run #129's honesty contract, and the RFC does not
state whether new-format receipts must preserve the #129 hygiene sub-block
alongside the `evidence_id`. §6 phase-2 ("the receipt row written with the full
`evidence_id`") is silent on the hygiene sub-block. Without an explicit
"new-format receipts MUST carry the #129 hygiene sub-block verbatim" rule, H4
(verifier integration behind a default-off flag) would ship a resolver path
that downgrades #129's redaction-honesty guarantee for every migrated
truncated capture.

## Nits (not blocking)

- §8 "backward-compatible by construction" is true only *until* a maintainer
  authorizes relocation; post-migration, a verifier that predates the resolver
  (no resolver read path) **fails** on a migrated lifecycle, since the legacy
  product-tree path is gone (§10 step c). "By construction" overstates a
  property that holds only pre-migration and breaks exactly when the RFC's
  value proposition activates.
- §7.1 failure taxonomy lacks `E_AMBIGUOUS` — by design (ambiguity is a
  *success* under content-only join), which is the P1 in one line. Also no
  explicit type for "declared `format: gzip` over non-gzip bytes" (capture_hygiene.py
  has `capture-hygiene-gzip-malformed` at L484; the RFC's resolver contract
  doesn't).
- H2's bound ("*iff* `sha256`/`size` match") should be tightened to also require
  `(commit, tree, path)` match for the re-pointed tuple, or it remains the P1
  substitution primitive.

## Verdict
Request changes
