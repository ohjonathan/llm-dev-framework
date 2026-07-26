---
id: v2-i214-evidence-location-rfc
type: atom
role: design-rfc
bundle: llm-dev-v2
status: design
revision: 2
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

## 0. Revision 2 — B.1 advisory board disposition

Revision 1 (`bcf3bbe`) went to a B.1 advisory design board. **Both** non-author
seats returned `Request changes`. Two independent families identified
**receipt→artifact laundering** as P1 by *different* routes — codex via
historical SHA-only lookup, glm via duplicate-content join. That convergence is
treated here as a **confirmed structural hole**, not a difference of opinion.

Revision 2 makes five changes, of which two are outright retractions:

1. **§4–§5 — identity is now provenance-bound.** A content hash alone cannot
   bind a receipt to the artifact a specific dispatch produced. Identity is now
   an **occurrence** identity keyed by `(run_id, slot)` and sealed by a
   canonical descriptor that binds provenance *and* bytes. Resolver acceptance
   requires provenance agreement, not byte-equality. The laundering hole is
   closed at the acceptance criterion, not mitigated by convention.
2. **§7 — the absolute crash-safety guarantee is RETRACTED.** Revision 1's
   "orphan, never a dangling receipt" was not achievable as written. It is
   replaced by two precisely scoped properties plus an explicit residual-gap
   list. A weaker honest claim is strictly better than an unachievable strong
   one.
3. **§4/§5 — the false relocation invariant is RETRACTED.** Revision 1 claimed
   identical bytes yield byte-identical identity tuples. That was false (both
   seats, correctly). The true invariant is stated instead — and the
   *non*-invariance across re-publication is now load-bearing, because it is
   what makes laundering detectable.
4. **§12 — migration verification-preservation is bounded honestly.** Rollback
   is verification-preserving in full. Forward migration past product-tree
   removal is **not** old-verifier-compatible; that is stated plainly instead of
   promised. "Backward-compatible by construction" is retracted.
5. **§6 — namespace/retention claims are tied to a forge capability preflight**
   that must pass before migration is authorized, replacing declarative
   assertions about what a host enforces.

Findings dispositioned individually in **Appendix A**: 11 findings and nits
**fixed as filed**; 3 where the finding is accepted but the reviewer's proposed
*remedy* is rebutted as unworkable; 3 where a stated *premise* is rebutted with
code and corpus evidence (the finding still fixed); 1 where the *emphasis* is
corrected. Nothing is conceded reflexively and nothing is dismissed without
argument. §11 also records one obstacle **neither seat identified** (R3).
Measured corpus statistics that make these claims checkable are in
**Appendix B**; every number in this RFC is reproducible from the measurements
recorded there.

## 1. Status and scope

- **Status:** `design`. `ship_now: false`. `target_release: unassigned` —
  no implementation is scheduled by this lane; scheduling is a maintainer
  decision downstream of this RFC's design-complete disposition.
- **Issue:** #214 (framework, enhancement). Design-complete acceptance:
  this RFC is reviewed to design-complete; **no** evidence file is relocated
  by this lane; the issue is closed design-complete only under maintainer
  authority at the declared integration barrier.
- **In scope (design only):** the evidence identity model; canonical logical
  path grammar and derivation; the protected and fetchable reference
  namespaces and their forge preflight; the publication protocol and its
  honest crash-safety envelope; resolver acceptance/failure behavior;
  retention, garbage collection, and orphan cleanup; historical dual-read
  without rewriting evidence; composition with #129; migration and rollback
  boundaries; security and trust properties; explicit non-goals; and bounded
  implementation handles.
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
path) rather than *occurrence-coupled*. The fix class is to give evidence a
**relocation-invariant occurrence identity** and a **resolver** that maps that
identity to bytes, so evidence can live outside the product tree while every
receipt stays mechanically verifiable and byte-stable.

### 2.1 Why content-addressing alone is not the fix (measured)

Revision 1 assumed sha256 could serve as the relocation join key. That
assumption is **empirically false on this repo's own corpus**. Measured over
`review-board/` at this commit (Appendix B):

| Property | Measurement |
| --- | --- |
| Evidence files scanned | 3965 |
| Distinct sha256 values | 2733 |
| sha256 classes containing **more than one** file | **745** |
| Files inside a multi-member class | **1977** (≈50% of the corpus) |
| Largest class: the **empty file** (`e3b0c442…b855`) | **293 files** |
| Receipt rows citing an `stderr_path` | 331 |
| Of those, rows whose `stderr_sha256` **is** the empty hash | **110** |
| `stderr_sha256` values shared across more than one run | 7 (max **110** runs on one hash) |

Half the corpus is content-ambiguous, and the single largest ambiguity class is
110 receipts deep. A sha256-keyed join is therefore not a narrow edge case — it
is ambiguous for the *typical* artifact. Empty stderr on a successful dispatch
is the **normal** case, not an anomaly, and it must stay permitted (§13.4).

Two facts make the fix tractable, and both are measured rather than assumed:

| Property | Measurement |
| --- | --- |
| Receipt rows in the historical corpus | 353 (41 receipt files) |
| Distinct `run_id` values | **353 — zero duplicates** |
| Occurrence keys `(run_id, slot)` | **1743 — zero duplicates** |
| Rows missing any of `run_id`/`deliverable_id`/`phase`/`round` | **0** |
| Distinct `transcript_or_log_path` / rows | 353 / 353 — **zero sharing** |
| Distinct `stderr_path` / rows citing one | 331 / 331 — **zero sharing** |

So the corpus is **content-ambiguous but occurrence-unique**. Identity must key
on the occurrence, and the data needed to do so is *already present in every
historical receipt row* — which is what lets §10 close the hole with **no
restamping and no re-hashing**.

## 3. Design goals and preserved invariants

**Goals.** (G1) Evidence identity survives relocation. (G2) The product PR diff
no longer carries the evidence corpus. (G3) Every existing certified lifecycle
remains verifiable byte-for-byte, with no receipt rewrite and no evidence
rewrite — **bounded** by §12.3: pre-removal, by any verifier; post-removal, by a
resolver-aware verifier only. (G4) A single resolver is the one source of truth
for producer and verifier. (G5) Rollback is always available and never destroys
evidence. **(G6, new) A receipt can never be satisfied by an artifact of
different provenance, even when the bytes are identical.**

**Preserved invariants (non-negotiable).** (I1) Nothing is deleted; archival is
relocation-with-rebinding, never loss (archival policy Rule 1). (I2) sha256
binds committed bytes *as stored*; verification never hashes a decompressed or
re-derived representation (consistency rung; #129). (I3) The author family is
never a countable review seat, and no relocation scheme changes seat counting.
(I4) Receipts stay unsigned/consistency-bound in this RFC — authenticity
(signing) is the separate #66 rung and is explicitly **not** introduced here.
**(I5, new) No historical receipt is rewritten, restamped, re-hashed, or
re-pointed. Every binding this RFC adds is computed at verification time or
recorded in a separate append-only artifact.**

## 4. Evidence identity model (occurrence identity)

### 4.1 Occurrence identity, not content identity — stated once, unambiguously

Revision 1 claimed both at once. **This RFC defines an *occurrence*
identity.** An occurrence is "the bytes that *this* run produced for *this*
artifact slot." Content identity (`sha256`) remains a *component* of the
occurrence identity and continues to bind bytes as stored (I2), but it is never
the identity and never the join key.

The consequence is deliberate and is the mechanism behind G6:

- Two runs that produce byte-identical artifacts have **two distinct
  occurrence identities**. Revision 1 called this a bug in its own model; it is
  the property that makes laundering detectable.
- **RETRACTED (revision 1, §4):** "Two receipts citing the same bytes produce
  byte-identical `evidence_id` tuples regardless of storage location — this is
  the relocation invariant." This was false, as both seats found: re-publication
  changes `commit`, and a second logical path changes `path`.
- **Replacement invariant (true, and the only one claimed):** for a *fixed
  occurrence*, the occurrence id `aid` is invariant under (a) relocation of any
  working-tree copy, (b) republication of the same descriptor into any number of
  additional commits, trees, refs, mirrors, or repositories, and (c) fetch by
  any client. `aid` is **not** invariant across occurrences and **must not be** —
  see §4.4.

### 4.2 The evidence descriptor

Every published artifact is accompanied by a **descriptor**: a small canonical
document that binds provenance to bytes. The descriptor is itself published as a
blob (§5.4), so it is immutable, content-addressed, and fetchable by the same
mechanism as the artifact.

```
evidence_descriptor := {
  schema:      "evidence-descriptor/1"

  provenance: {                       # WHO produced these bytes, and as what
    run_id:          <str>            # PRIMARY occurrence key (unique: 353/353)
    slot:            <enum>           # WHICH artifact of that run (§5.2)
    deliverable_id:  <str>
    phase:           <str>            # e.g. "B.1"
    round:           <int>
    role:            <str>            # alignment | peer | adversarial | verifier | ...
    family:          <str>
    dispatch_id:     <str>|null       # null for pre-#61 rows (§12.2)
    capture_id:      <str>|null       # null for pre-#61 rows (§12.2)
  }

  content: {                          # WHAT the bytes are
    hash:            "sha256:<64-hex>"  # sha256 of committed bytes AS STORED (I2)
    size:            <int>              # exact committed byte length
    format:          identity | gzip    # #129 storage format; descriptive only
    suffix_chain:    <str>              # canonical filename suffix (§5.3)
    hygiene_sha256:  "sha256:<64-hex>"|null  # seal over the #129 sub-block (§11)
  }

  location: {                         # WHERE it lives inside the evidence tree
    logical_path:    <str>            # DERIVED, never free-form (§5.3)
  }

  git: {                              # object-graph binding
    blob:            <hex>            # git blob object id of the artifact
    object_format:   sha1 | sha256    # git object hash algorithm in use
  }
}

aid := sha256(canonical_bytes(evidence_descriptor))
```

`aid` (**a**rtifact **i**dentity) is the occurrence identity. It is a single
64-hex string, so it is cheap to record, index, log, and compare.

### 4.3 Canonical serialization (so `aid` is reproducible)

Revision 1 defined no canonical form, so `aid` would not have been reproducible.
Canonicalization is now specified exactly:

- `canonical_bytes` is **RFC 8785 JSON Canonicalization Scheme (JCS)**: UTF-8,
  lexicographic key ordering by UTF-16 code unit, no insignificant whitespace,
  shortest round-tripping number form.
- All integers are JSON numbers with no fraction and no exponent; a value that
  cannot be represented exactly as such is a fatal
  `E_DESCRIPTOR_MALFORMED`. **No floats appear in a descriptor.**
- Absent optional fields are serialized as explicit `null`, never omitted, so
  two producers cannot disagree on presence.
- All string values are NFC-normalized before serialization. Because
  `logical_path` is pure ASCII by construction (§5.3), normalization can never
  alter it — the Unicode alias class both seats raised is eliminated rather
  than merely checked.
- Unknown fields are **rejected**, not ignored (`E_DESCRIPTOR_MALFORMED`). A
  descriptor is a closed schema; forward compatibility comes from bumping
  `schema`.

### 4.4 Why this closes receipt→artifact laundering

The laundering attack — in both the codex form (historical SHA-only lookup) and
the glm form (duplicate-content join) — requires that a receipt be satisfiable
by *any* object with matching bytes. Under this model it cannot be, because
`aid` binds `provenance.run_id` and `provenance.slot`.

Worked against glm's own scenario (A-stderr vs B-stderr, both empty, both
`e3b0c442…b855`, size 0):

| Step | Revision 1 | Revision 2 |
| --- | --- | --- |
| Join key | `sha256` | `aid` over `(run_id, slot)` + bytes |
| A's identity | `e3b0c442…` | `aid_A` = f(run_id **A**, `stderr`, empty-hash, …) |
| B's identity | `e3b0c442…` — **identical to A** | `aid_B` ≠ `aid_A` (run_id differs) |
| A's logical path | not derived | `…/A-run/stderr.txt` |
| B's logical path | not derived | `…/B-run/stderr.txt` — **a different path** |
| B unpublished, tiers 1–2 miss | tier 3 returns **A's object**; **silent green** | lookup at B's path finds nothing → **`E_NOT_PUBLISHED`**, fail-closed |
| A's object offered for B | accepted (bytes match) | descriptor's `run_id` = A ≠ B → **`E_PROVENANCE_MISMATCH`** |

Three independent barriers, each individually sufficient:

1. **Address barrier.** Lookup is by `(tree, logical_path)` derived from B's own
   provenance. A's bytes are not at B's address. Absence is a typed failure.
2. **Seal barrier.** The descriptor beside the bytes names A's `run_id`. Serving
   it for B fails provenance comparison.
3. **Identity barrier.** `aid_B` is not computable from A's descriptor, so no
   `aid`-keyed index can return A for B.

**Byte-equality is demoted from a success criterion to a necessary
condition.** Revision 1's "byte-equal is byte-equal … indistinguishable to the
verifier" (§7.1) presented the trust hole as a virtue; glm was right to name
that. It is deleted. The replacement rule is in §8.1: *provenance-equal AND
byte-equal, at the derived address.*

## 5. Logical paths: grammar, slots, derivation, layout

### 5.1 Why the path is derived, never free-form

If `logical_path` were free-form, a publisher could place any bytes at any
address and the address barrier of §4.4 would evaporate. The path is therefore a
**pure function of provenance**, recomputable by any verifier from the receipt
row alone. This is what makes historical receipts resolvable without restamping
(§10) — the verifier *derives* what revision 1 would have had to *store*.

### 5.2 Slot enumeration

`slot` is a closed enum naming which artifact of a run is meant. The five slots
present in the historical corpus, with measured citation counts (Appendix B):

| `slot` | Receipt field | Rows citing |
| --- | --- | --- |
| `output_artifact` | `output_artifact_path` | 353 |
| `transcript` | `transcript_or_log_path` | 353 |
| `stderr` | `stderr_path` | 331 |
| `dispatch_intent` | `dispatch_intent_path` | 353 |
| `dispatch_result` | `dispatch_result_path` | 353 |

Reserved for future receipt fields, not used by any historical row:
`prompt`, `agy_final`, `agy_binding`, `agy_log`, `route_attestation`. An
unrecognized slot is `E_SLOT_UNKNOWN`, never a silent skip.

**Shared artifacts are shared occurrences, not one occurrence.** Measured, one
`dispatch_intent_path` is cited by up to 14 rows, and one
`output_artifact_path` by up to 13. Under per-run derivation each citing run
gets its own logical path and its own `aid`. This is correct, not wasteful:
Git content-addresses blobs, so N logical paths over identical bytes cost **one
blob** plus N tree entries. Each run's descriptor truthfully asserts that run's
own provenance over the shared bytes.

This also repairs a real drift case revision 1 did not notice. One
`output_artifact_path` is cited by 13 rows, but `(dispatch_id, round,
output_artifact_sha256)` is unique 353/353 — i.e. **rounds overwrote the same
working-tree path with different bytes**, so the on-disk file can only satisfy
the last round. Per-run derivation gives every round its own address, so
relocation *repairs* this class instead of freezing it.

### 5.3 Path grammar (canonical, ASCII, case-fold-safe)

```
logical_path := <deliverable_id>/<phase>/r<round>/<run_id>/<slot><suffix_chain>
```

Every segment is produced by the canonical encoder **E**:

- **E1 — injective encoding.** Each byte of the UTF-8 encoding of the input is
  emitted verbatim if it matches `[A-Za-z0-9._-]`, else as `%XX` with
  **uppercase** hex. This is injective and reversible.
  `scripts/dispatch-family-review.sh` already sanitizes ids with
  `re.sub(r"[^A-Za-z0-9._-]", "-", capture_id)`; that substitution is **lossy**
  and therefore unusable as an identity component — two distinct ids can collapse
  to one. E1 is the injective replacement.
- **E2 — ASCII by construction.** After E1 every segment is pure ASCII, so
  NFC/NFD aliasing cannot arise. Measured: all 1743 derived paths for the
  current corpus are ASCII.
- **E3 — case-fold collision check.** Before publication, the encoder computes
  `casefold()` over every path in the **whole** evidence tree being published and
  over every path already reachable from the deliverable's refs. Any collision is
  a fatal `E_PATH_COLLISION`. This is the macOS guard: `B.1/x` and `b.1/x`
  cannot both be materialized on a case-insensitive filesystem, so publication
  refuses rather than letting rollback overwrite or strand an artifact.
  macOS is a supported dev platform here, so this check is mandatory, not
  advisory. Measured: 0 case-fold collisions in the current corpus.
- **E4 — segment rejection.** A segment must be non-empty; must not be `.` or
  `..`; must not end in `.` or a space; and must not case-insensitively match a
  Windows reserved device name (`CON`, `PRN`, `AUX`, `NUL`, `COM1`–`COM9`,
  `LPT1`–`LPT9`). Violation is `E_PATH_INVALID`.
- **E5 — length caps.** Encoded segment ≤ 160 bytes; encoded total ≤ 512 bytes.
  Measured maxima for the current corpus: 136 (a `run_id` segment) and 207 —
  both inside the caps with headroom, so no historical row is excluded by E5.
- **E6 — entry type and mode.** Every evidence entry is a **regular
  non-executable blob, mode `100644`**. Symlinks (`120000`), gitlinks
  (`160000`), executables (`100755`), and subtree surprises are rejected at
  publication and at resolution (`E_ENTRY_TYPE`). This forecloses the
  symlink-redirect class that `dispatch-family-review.sh` already defends
  against in the working tree (its F22 guard).
- **E7 — `suffix_chain`.** The grammar is
  `[".redacted"] <media> [".gz"]` with
  `media ∈ {.md, .txt, .yaml, .json, .log}`. The chain is taken from the #129
  hygiene sub-block when present (`extension`, plus `.gz` when
  `compression == gzip`), else it is the **longest suffix of the cited basename
  that matches the grammar**. Longest-suffix matching is required because
  `capture_id` and `run_id` themselves contain `.`, so naive
  split-on-dot parsing of a basename is ambiguous. No match is
  `E_EXT_UNSUPPORTED`. Measured: the grammar covers **100%** of the historical
  corpus (0 unsupported), with chains `.yaml` (706), `.txt` (589), `.md` (356),
  `.redacted.txt` (92).
  This is not cosmetic: `validate_capture_hygiene` compares
  `sub["extension"]` against `Path(committed_path).suffix` and requires
  `.gz` for `compression == gzip`, so the suffix must survive relocation for
  #129's checks to remain runnable (§11).

### 5.4 Evidence tree layout

Each published artifact contributes **two** entries:

```
<logical_path>            # the artifact bytes, mode 100644
<logical_path>.evd        # its canonical descriptor blob, mode 100644
```

Plus one tree-level index per publication:

```
_index/aid/<aa>/<rest>.evd   # descriptor addressed by aid (aa = first 2 hex)
_index/MANIFEST.jcs          # canonical list of {aid, logical_path, hash, size}
```

`_index/` is a reserved first segment; a `deliverable_id` encoding to `_index`
is `E_PATH_INVALID`. The `aid` index makes `aid`-keyed lookup O(1) without a
tree walk; `MANIFEST.jcs` makes the publication set enumerable and diffable.
Both are derived, so they can be rebuilt and cross-checked against the tree —
a disagreement is `E_INDEX_INCONSISTENT`.

## 6. Reference namespaces and forge capability preflight

### 6.1 Ref topology: create-only publication refs plus a fast-forward index ref

Revision 1 left topology unspecified. glm correctly showed the resulting
contradiction: §5 forbade force-update, but an unchained advance was the only way
described to add a second publication, so retention depended on an unstated
assumption. The topology is now specified, and it is chosen to eliminate the
"later ref advancement" hole outright rather than to manage it:

- **Publication refs — `refs/evidence/pub/<deliverable_id>/<pub_id>`.**
  Each publication creates **exactly one new ref that is never updated,
  never advanced, and never deleted** outside audited GC. `pub_id` is
  `<UTC-timestamp>-<aid-of-MANIFEST.jcs, first 16 hex>`, so it is unique and
  self-describing. Because the ref is **create-only**, no subsequent
  publication can make an earlier publication's objects unreachable. codex's
  "Phase 2 proves reachability at one instant, a later advance can remove it"
  attack does not apply: there is no advance.
- **Index ref — `refs/evidence/index/<deliverable_id>`.** A discovery
  convenience, updated **fast-forward-only** (each new commit's first parent is
  the previous tip), so ancestry retains every prior index commit. A
  fast-forward update is *not* a force-update, so this does not conflict with
  the protection policy. If the index ref is lost, it is fully rebuildable
  from the publication refs — it is never the sole retention root.
- **Retention follows from topology, not from hope.** Every published object is
  reachable from a create-only ref, so ordinary `git gc` cannot collect it.
  glm's "C1's objects become unreachable when C2 lands" scenario is structurally
  impossible here, and with it the coupling glm identified — retention failure
  degrading silently into the substitution tier — is severed at both ends (the
  substitution tier is also gone, §8.1).

### 6.2 Fetch configuration (non-forcing, separate destination)

**RETRACTED (revision 1, §5):** the example refspec
`+refs/evidence/*:refs/evidence/*`. codex is right that it is actively
dangerous — the leading `+` forces, and the identical destination lets a remote
overwrite local evidence refs. Replaced by:

```
fetch = refs/evidence/*:refs/evidence/remotes/<remote>/*
```

No `+`, and a **separate local destination namespace**. Consequences: a remote
can never overwrite a local publication ref; local and remote views are
independently inspectable and diffable; and a non-fast-forward divergence
surfaces as a fetch failure instead of silent replacement. Verifiers fetch
read-only.

Because `refs/evidence/*` is outside `refs/heads/*`, evidence never appears as a
branch, never enters a product PR diff, and never merges into `main` — which is
the mechanism delivering G2 while keeping every byte in-repo and fetchable (G3).

### 6.3 Forge capability preflight (a gate, not an assertion)

codex's objection stands: "protected" was a server-specific assertion and the
design must not assume it. Revision 2 makes host capability an **executable
preflight whose failure blocks migration**. Migration is authorized only if
every probe passes on every supported forge, with results recorded as a dated
artifact:

| # | Probe | Requirement |
| --- | --- | --- |
| P1 | Push a commit to `refs/evidence/pub/...` | Accepted |
| P2 | Re-push a *different* oid to the same ref | **Rejected** by server |
| P3 | Delete that ref as a non-admin | **Rejected** by server |
| P4 | `git push --atomic` two refs, one invalid | **Neither** ref moves |
| P5 | `ls-remote` from a fresh clone | Ref advertised |
| P6 | `fetch` that ref from a **shallow** clone (`--depth 1`) | Full closure delivered |
| P7 | Host-side GC / repo maintenance | Does **not** prune non-branch refs |
| P8 | Fetch by explicit ref from a **partial** clone (`--filter=blob:none`) | Blobs delivered on demand |

Notes on what is actually enforceable, stated as scope rather than assumption:
branch-protection features on common forges are generally scoped to
`refs/heads/*` (and tags), so P2/P3 for a custom namespace typically require a
**server-side pre-receive hook**, which is available on self-hosted/enterprise
installations but not on all hosted plans. This RFC does **not** assert what any
named vendor does today; the preflight determines it per forge and per plan, and
the result is recorded.

**Failure posture (codex's ask, adopted).** A forge that fails any probe **fails
migration**. It does not silently take a weaker fallback.

**Q3 resolved — the same-repo evidence branch fallback is REJECTED.** codex
correctly noted it contradicts the promise that evidence never enters branch
history: a branch lives in `refs/heads/*`, so it re-enters the namespace whose
exclusion delivers G2 and the protection model. The only permitted fallback is a
**separate evidence repository** carrying the same create-only topology and its
own passing preflight. Absent that, the deliverable stays in the product tree —
an explicitly acceptable outcome, since the pre-migration state is fully
verifiable.

## 7. Publication protocol and its honest crash-safety envelope

### 7.1 RETRACTION

**RETRACTED (revision 1, §6):** "A crash between phases leaves a durable,
fetchable object with **no** referring receipt — an *orphan*, never a dangling
receipt."

Both seats falsified this, and they were right on every count. Specifically:
objects written before the ref update are neither durable nor fetchable (glm:
fetch follows refs; unreferenced loose objects are ordinary `git gc` fodder);
concurrent publishers could lose an update without compare-and-swap (codex);
reachability proven at one instant could be undone by a later advance (codex);
server acceptance of a receipt commit and of an evidence ref were not atomic
(codex); and re-running a partially-completed publication could skip the
ref-advance and convert a recoverable orphan into an unreachable object (glm).

A weaker claim that is true is worth more than a strong claim that is not. The
protocol below is designed to make as much of the guarantee real as Git permits,
and §7.4 states precisely what is **not** claimed.

### 7.2 The protocol

**S1 — build (no ref, no receipt).** Finalize artifact bytes (reusing #129
`finalize` where hygiene is enabled), compute `{hash, size, format,
suffix_chain}`, derive `logical_path` (§5.3), build each descriptor and its
`aid`, run the E1–E7 checks including the whole-tree case-fold check, then write
the blob, `.evd`, `_index/`, tree, and commit objects. Nothing is reachable yet.
*A crash here leaves **pre-publication residue** (§7.3), not an orphan.*

**S2 — publish locally (one transaction).** In a **single**
`git update-ref --stdin` invocation — which is transactional, all updates or
none:

```
start
create refs/evidence/pub/<deliverable_id>/<pub_id> <commit>
verify refs/evidence/index/<deliverable_id> <old-tip-or-zero>
update refs/evidence/index/<deliverable_id> <new-index-commit> <old-tip-or-zero>
prepare
commit
```

`create` fails if the ref already exists, and `verify` with the expected old oid
is compare-and-swap; a zero oid asserts the ref does not currently exist. So the
publication ref is create-only and the index ref advances only from the tip the
publisher actually observed. codex's lost-update race is closed by construction.

**S2d — prove durability and closure before any receipt exists.** With
`core.fsync` including `objects,refs` (and a suitable `core.fsyncMethod`), then:
`git fsck --connectivity-only` over the new commit, and
`git rev-list --objects --missing=print <commit>` to prove **no missing
objects** in the closure. Re-read every published blob via
`git cat-file --batch` and re-check `sha256`, `size`, and blob oid. Only a clean
result permits S3.

**S3 — bind the receipt (locally).** Only now — with the evidence locally
reachable from a create-only ref and closure-verified — is the receipt row
written, carrying the `aid` (and, for convenience, `hash`/`size`), and committed.
The product-tree commit contains only the receipt: small and reviewable, never
the evidence bytes. Completing S3 is what establishes **P-local** (§7.4).

**S4 — publish remotely, atomically.** The evidence refs and the receipt commit
are pushed in **one** `git push --atomic`, so the server either takes all of them
or none:

```
git push --atomic origin \
  refs/evidence/pub/<deliverable_id>/<pub_id>:refs/evidence/pub/<deliverable_id>/<pub_id> \
  refs/evidence/index/<deliverable_id>:refs/evidence/index/<deliverable_id> \
  HEAD:refs/heads/<branch>
```

This is the direct answer to codex's non-atomicity finding, and preflight P4
verifies the forge honors it. Where a forge does **not** advertise atomic push,
publication MUST (a) push the evidence refs first and require acknowledgement,
then (b) push the receipt commit, and (c) a server-side pre-receive hook MUST
reject a receipt commit citing an `aid` not already reachable on the server. If
neither atomic push nor a pre-receive hook is available, the residual gap in
§7.4 item 2 applies and migration is not authorized (§6.3).

Note the deliberate asymmetry: the receipt is written **locally** before any
push (S3), because local reachability is provable and is the property that
matters at write time. Remote binding is a separate, later step (S4) with its own
weaker, conditional claim. Revision 1 collapsed these two into one "phase 2" and
inherited the strength of neither.

**Idempotency covers the ref step, not just the objects.** glm's re-run hazard
is closed explicitly: a re-run recomputes every `aid` and then checks *ref
state*. If the publication ref is absent it is created even when all objects
already exist — "objects already present" is never grounds to skip S2. If the
ref exists, the publisher compares the existing `MANIFEST.jcs` `aid` with its
own: equal → adopt and continue (idempotent success); unequal →
`E_PUBLICATION_CONFLICT`, never a force-update. Concurrent same-evidence
publication therefore converges; concurrent *different*-evidence publication
under one `pub_id` fails loudly.

### 7.3 Crash-safety envelope (per window, stated honestly)

| Crash window | Object state | Receipt state | Claim |
| --- | --- | --- | --- |
| During S1 | Unreachable loose objects — **pre-publication residue**. *Not* durable, *not* fetchable, ordinary-`gc`-collectable | None | **Safe.** No receipt exists, so no receipt can dangle. Explicitly **not** an orphan. |
| S1→S2 | Same as above | None | **Safe**, same reason. Residue is discardable by design; a re-run reproduces it byte-for-byte (content-addressed) and then completes S2. |
| During S2 | Transaction is atomic: refs all-moved or none-moved | None | **Safe.** Partial ref state is not reachable. |
| S2→S2d, S2d→S3 | Locally reachable, durable, fetchable **from this repo** | None | **Orphan** (§9.3) — the property revision 1 claimed, now true because it is scoped to post-S2. |
| During S3 | Locally reachable | Receipt commit incomplete or absent | **Safe.** An uncommitted receipt is not a receipt; re-run re-derives it. |
| S3→S4 | Locally reachable | Written locally, not pushed | **Bound locally, unpublished.** No dangling receipt: the cited objects are reachable in the same repository as the receipt. |
| During S4, atomic push | Server takes evidence refs and receipt, or neither | Matches | **Safe.** No cross-push window. |
| During S4, non-atomic forge, evidence acked first | Evidence pushed, receipt not | Local only | **Orphan** on the remote. |
| During S4, non-atomic forge, receipt lands but evidence push fails | Not on remote | On remote | **DANGLING RECEIPT — the one residual failure mode.** Mitigated by ordering + pre-receive hook; not eliminated. See §7.4 item 2. |
| After S4 | Reachable both sides | Written | **Bound.** |

### 7.4 What is claimed and what is not

**Claimed (P-local).** No receipt row is ever *written* citing an `aid` whose
objects are not already reachable from a create-only publication ref in the
local repository, durable across process crash, and closure-verified (S2d).

**Claimed (P-remote), conditional.** On a forge advertising atomic push, no
receipt is ever *published* without the same push making its evidence refs
reachable on that remote.

**Explicitly NOT claimed:**

1. **Durability or fetchability of S1 objects.** Pre-ref-update objects are
   neither. Revision 1 said otherwise; that is retracted.
2. **Cross-push atomicity on forges lacking atomic push.** Git offers no
   mechanism; ordering plus a pre-receive hook is a mitigation, not a proof.
   Absent both, a dangling receipt is *possible* on remote-side partial failure,
   and this RFC says so rather than claiming otherwise.
3. **Protection against a mis-authorized GC.** An operator with GC authority who
   runs it against a stale corpus snapshot can delete referenced objects (§9.2
   constrains this; it does not make it impossible). Retention is guaranteed
   against **ordinary** `git gc`, not against an authorized destructive act —
   exactly as today's evidence is not protected from `git push --force` by an
   authorized operator.
4. **Verifier-side clone completeness.** A shallow or partial clone, a broken
   promisor, or a remote advertising a ref without delivering its closure are
   verifier-side conditions the publisher cannot prevent. They are **detected**
   and typed (`E_INCOMPLETE_CLOSURE`, §8.2), never silently absorbed.
5. **Any authenticity property.** Nothing here proves *who* published. That is
   #66 (I4, §13.2).

## 8. Resolver contract

### 8.1 Acceptance (provenance-bound)

The resolver is the single source of truth mapping `aid` → bytes for producer
and verifiers alike (mirroring #129's single-source design, where
`capture_hygiene` serves producer and verifier alike).

Resolution order for a receipt row and slot:

1. **Working tree / legacy path** (dual-read, §10) — the cited product-tree
   path, when it still exists.
2. **Local object store** — `(tree, logical_path)` from local objects, where
   `tree` comes from a publication ref reachable locally.
3. **Fetch** — fetch the deliverable's publication refs read-only (§6.2), then
   resolve `(tree, logical_path)`.

**Acceptance is defined per tier, because tier 1 has no published descriptor.**
Conflating them would be incoherent: an unmigrated artifact sits at its legacy
product-tree path with no publication ref and no `.evd` sibling, so the
relocated-tier conditions are not evaluable against it.

**Tier 1 — legacy, unmigrated (the existing contract, unchanged).** Accept iff
all of:

- **A1-legacy** — the bytes are read from the *literal path the receipt itself
  recorded*, and from nowhere else.
- **A2-legacy** — that path is a regular file, not a symlink, directory, or
  device (the working-tree analogue of A2, matching the symlink guard
  `dispatch-family-review.sh` already applies).
- **A3, A4** — recorded sha256 and size match.
- **A9** — where a #129 hygiene sub-block is present, `validate_capture_hygiene`
  passes. At tier 1 this is directly invocable, because a filesystem path exists
  (contrast R3, §11).

A5–A8 do not apply: there is no descriptor and no `content` block to compare
against, and format/extension consistency is already enforced inside A9 by
#129's own compression/extension checks.

Tier 1 needs no provenance seal because **the address is the receipt's own
recorded string**: laundering requires serving bytes from an address the receipt
did not name, and here the receipt names exactly one. This is why the laundering
hole only ever existed for tiers 2–3 — precisely as glm scoped it ("whenever
tiers 1 and 2 both miss") — and why pre-migration verification is preserved in
full (§12.3) with no change to today's verifier behavior.

**Tiers 2–3 — relocated.** Accept iff **ALL** of A1–A10 hold. Byte-equality
alone is never sufficient.

| # | Condition | Failure |
| --- | --- | --- |
| A1 | Entry exists at exactly the **derived** `logical_path` (§5.3) in a tree reachable from a create-only publication ref | `E_NOT_PUBLISHED` |
| A2 | Entry is a regular blob, mode `100644` | `E_ENTRY_TYPE` |
| A3 | `sha256(bytes) == content.hash` | `E_HASH_MISMATCH` |
| A4 | `len(bytes) == content.size` (checked **before** hashing) | `E_SIZE_MISMATCH` |
| A5 | Git blob oid == `git.blob`, under the declared `object_format` | `E_OID_MISMATCH` |
| A6 | Sibling `<logical_path>.evd` exists, parses, and canonicalizes to bytes whose sha256 == the requested `aid` | `E_DESCRIPTOR_MISSING` / `E_DESCRIPTOR_MALFORMED` / `E_AID_MISMATCH` |
| A7 | Descriptor `provenance` **equals field-for-field** the provenance the receipt row asserts (`run_id`, `slot`, `deliverable_id`, `phase`, `round`, `role`, `family`, and `dispatch_id`/`capture_id` where non-null) | `E_PROVENANCE_MISMATCH` |
| A8 | `content.format` recognized, and consistent with `suffix_chain` | `E_FORMAT_UNSUPPORTED` |
| A9 | Where the receipt carries a #129 hygiene sub-block: `hygiene_sha256` matches its seal **and** `validate_capture_hygiene` passes on the resolved bytes (§11) | `E_HYGIENE_INCONSISTENT` |
| A10 | Exactly **one** candidate satisfies A1–A9 | `E_AMBIGUOUS` |

A10 is the criterion revision 1 lacked. glm's nit — "§7.1's failure taxonomy
lacks `E_AMBIGUOUS`, by design, which is the P1 in one line" — was exactly
right, and it is now a fatal error class. **Ambiguity is never resolved by
first-match.**

### 8.2 Failure taxonomy (typed, fail-closed)

Beyond A1–A10:

| Error | Meaning |
| --- | --- |
| `E_REF_MISSING` | The deliverable's publication ref is not present locally or remotely |
| `E_REF_ADVERTISED_NO_CLOSURE` | Remote advertised the ref but did not deliver its object closure |
| `E_INCOMPLETE_CLOSURE` | Shallow/partial clone or broken promisor; required objects absent (`rev-list --missing=print` non-empty) |
| `E_OBJECT_CORRUPT` | Object unreadable, wrong type, or malformed tree |
| `E_FETCH_FAILED` | Network, auth, or protocol failure — distinct from absence |
| `E_PATH_INVALID` / `E_PATH_COLLISION` | Grammar violation (E4) or case-fold collision (E3) |
| `E_SLOT_UNKNOWN` | Receipt cites an artifact slot the resolver does not know |
| `E_INDEX_INCONSISTENT` | `_index/` disagrees with the tree it describes |
| `E_PUBLICATION_CONFLICT` | Same `pub_id`, different manifest (§7.2) |
| `E_BINDING_CONFLICT` | Migration binding index maps one legacy key to non-identical candidates (§10.3) |

codex's specific requirement is adopted: **`E_NOT_FOUND` is removed** as a
catch-all. It collapsed "ordinary absence," "ref present but object missing,"
and "fetch failed" into one signal, which is precisely the conflation that lets
an infrastructure failure read as benign. Those are now three distinct errors.

Every failure is **non-zero exit + typed reason**, propagated so
`verify-lifecycle.sh` / `verify-family-dispatch.sh` fail closed. A resolver that
cannot satisfy A1–A10 **MUST fail**; it MUST NOT substitute, repair, or
approximate evidence.

## 9. Retention, garbage collection, orphan cleanup

### 9.1 Retention

Any object referenced by any receipt is retained (I1). This now follows from
§6.1's create-only topology rather than from an unstated assumption: every
published object is reachable from a ref that is never advanced or deleted
outside audited GC, so ordinary `git gc` cannot collect it.

### 9.2 GC (authorized only, with a defined corpus and a quiesce)

Revision 1's "no receipt in the entire receipt corpus references it" was not
operationally defined. Definitions:

- **The authoritative receipt corpus** is the union, over an explicitly
  enumerated set of product refs (default: `refs/heads/main` plus every
  `refs/tags/v*`, declared in the GC invocation and recorded in its audit
  entry), of every `*receipts.yaml` reachable from those refs — **plus** every
  migration binding index (§10.3). A GC run that cannot enumerate its full
  declared set **aborts**.
- **Quiesce.** GC records the corpus snapshot oid it scanned. Before deleting,
  it re-verifies that no publication ref and no product ref in the declared set
  has moved since that snapshot (compare-and-swap on the observed oids). Any
  movement **aborts** the run. This closes codex's stale-snapshot race for
  well-behaved runs; per §7.4 item 3 it does not make a mis-authorized run
  impossible.
- **Authority.** GC is the *single* authorized mutation of the protected
  namespace, and requires an audit-logged reason and two-person/maintainer
  authority. GC never touches a referenced object.

### 9.3 Orphans and residue (now distinguished)

Revision 1 conflated two states glm correctly separated:

- **Orphan** — a *reachable*, durable, fetchable object with no referring
  receipt (arises S2→S3, §7.3). Safe by construction; the only GC-eligible
  class. Cleanup is reporting-first: list, prove non-reference against the
  §9.2 corpus, then collect under GC authority. No orphan is deleted merely for
  being old.
- **Pre-publication residue** — *unreachable* loose objects from a crash during
  S1. Not an orphan, not fetchable, not durable. Reclaimed by ordinary `git gc`
  with no audit requirement, because by construction no receipt can reference
  it: receipts are written only at S3.

## 10. Historical dual-read (no restamping, no re-hashing)

### 10.1 What revision 1 got wrong

Revision 1 §8 said: "**The sha256 is the join key** across old and new
location." Given §2.1's measurements — 745 ambiguous hash classes, one of them
110 receipts deep — that sentence is the laundering hole in literal form. It is
**deleted**.

### 10.2 The replacement: derive, don't restamp

A legacy receipt row already carries everything the derivation of §5.3 needs.
Measured over all 353 historical rows: `run_id`, `deliverable_id`, `phase`, and
`round` are present in **100%** of rows; `run_id` is unique **353/353**; and
`(run_id, slot)` is unique **1743/1743** with zero collisions.

Therefore, for a legacy row and slot the verifier **computes**
`logical_path` and the expected provenance block, then resolves under §8.1. The
join key is the derived occurrence address, never the hash. Concretely:

- No receipt field is added, changed, restamped, or re-hashed (I5). The
  derivation is a *pure function evaluated at verification time*.
- The recorded `sha256` keeps its existing role: condition A3, a necessary check
  on the bytes — never the address.
- Legacy `capture_id`/`dispatch_id` may be `null` (§12.2); the descriptor
  records them as explicit `null` and A7 compares only non-null fields, so
  pre-#61 rows resolve on `run_id` alone, which is measurably sufficient.

**Coexistence, not equivalence.** Historical receipts keep their literal
recorded paths. The relocated corpus is a *superset addressing* of the same
bytes, never a replacement — mirroring the v1→v2 run-id coexistence posture:
assert coexistence, never equivalence; disjoint addressing, no restamping.

### 10.3 Migration binding index (append-only, non-mutating)

codex asked for a versioned append-only index binding each historical receipt
identity to exactly one evidence object. Adopted, with one deliberate
difference: the index is a **witness**, not a **substitute** for derivation.
Derivation is authoritative; the index records what a specific migration run
actually did, so the act is auditable and reversible.

`manifests/evidence-migration/<deliverable_id>.<UTC>.jcs` — append-only, never
edited, published as a blob and reachable from the deliverable's publication ref
(so it is retained under the same protection as the evidence):

```
{ schema: "evidence-migration/1",
  deliverable_id, generated_at, tool_version,
  receipt_source: { path, blob_oid, commit_oid },   # the literal receipt file, by oid
  entries: [ {
      run_id, slot,
      legacy: { path, sha256, git_blob_oid, git_mode },  # ORIGINAL pathname AND mode
      target: { aid, logical_path, hash, size, format },
      reverse: { restore_path, restore_mode }            # for rollback (§12.4)
  } ] }
```

Rules:

- **Collision refusal.** If one legacy key maps to non-identical candidates, the
  run **aborts** with `E_BINDING_CONFLICT`. Never first-match.
- **Completeness before mutation.** A full dry run must produce an entry for
  every cited artifact of every row. Missing, duplicate, ambiguous, or
  non-regular entries abort **before anything is removed**.
- **Non-mutating.** The index references the receipt file by blob/commit oid. It
  never writes into it. This is why H2 had to be redefined (§15).
- **Authorization and retention.** Generated only under the same maintainer
  authority as migration; retained forever as part of the evidence closure;
  covered by the §9.2 GC corpus so its targets can never be GC'd as
  unreferenced.
- **Verifiable independently.** Any party can recompute every `target.aid` from
  the receipt row plus the published bytes and confirm the index agrees. A
  disagreement is fatal.

## 11. Composition with #129 (capture hygiene)

`scripts/_lib/capture_hygiene.py` (V2-I129, Move 6 slice 5) governs *how bytes
are finalized before hashing* (deterministic head/tail truncation + fixed
container gzip, default-off). This RFC governs *where the finalized bytes live
and how their identity survives relocation*. #129 behavior is unchanged and
unconditioned by this RFC.

Revision 1 asserted orthogonality and left it there. glm showed that
orthogonality at byte-finalization does not by itself carry #129's
redaction-honesty contract through *verification*. The premise that the RFC
"drops" #129's fields is rebutted in Appendix A.3 — those fields live in the
receipt's hygiene sub-block, which this RFC never proposed touching. But the
underlying gap was real and unstated. Three rules close it:

- **R1 — the hygiene sub-block is retained verbatim.** A new-format receipt row
  MUST carry the #129 hygiene sub-block **unchanged and complete**, alongside
  the `aid`. `aid` is **additive**; it replaces no existing receipt field.
  Dropping or thinning the sub-block is a schema violation, not an optimization.
- **R2 — the seal.** `content.hygiene_sha256` is the sha256 of the canonical
  (JCS, §4.3) serialization of that sub-block. It is inside the descriptor, so
  it is inside `aid`. A sub-block edited after publication therefore breaks A6
  or A9. This binds redaction metadata to the occurrence with the same strength
  as the bytes.
- **R3 — the resolver must be able to run #129's checks, which requires a new
  entry point.** `validate_capture_hygiene(sub, committed_path, content_bytes)`
  takes a **filesystem path** and calls `Path(committed_path).is_file()` /
  `.stat().st_size` / `.suffix` / `is_gzip_file(p)`. A resolver returning bytes
  from a Git object has **no such path**, so as written the function cannot be
  invoked on relocated evidence at all. H1/H4 MUST therefore add a
  bytes-and-metadata entry point (or materialize to a temp path whose
  `suffix_chain` is preserved per E7) so every hygiene check — committed size,
  compression/extension agreement, count consistency, marker reconstruction
  from `original_sha256`, marker placement at the declared head offset, and
  final-size agreement — runs unchanged on resolved bytes. Until that entry
  point exists, migrating a **truncated** capture is **not authorized**.

This is a genuine finding neither seat stated in this form: the obstacle is not
missing metadata, it is an API shape that assumes a working-tree file. Naming it
prevents H4 shipping a resolver path that silently skips A9.

Rule 3 of `docs/review-board-archival-policy.md` (`.prompts/` and `.raw/` move
with their round) is preserved: a round's artifacts share one evidence
publication, and per-run derivation (§5.2) keeps each round's bytes separately
addressable.

## 12. Migration and rollback

### 12.1 Migration is maintainer-gated and out of scope for this lane

When authorized, migration is per-deliverable and monotonic:

1. **Preflight** (§6.3) passes on the target forge; **eligibility** (§12.2)
   passes for the deliverable.
2. **Dry run** produces a complete binding index (§10.3) with zero conflicts.
3. **Publish** to `refs/evidence/pub/...` via §7.2, closure-verified.
4. **Verify** that **every** receipt row resolves under §8.1 A1–A10 — including
   A9 for hygiene-bearing rows.
5. **Only then** remove the product-tree copies in a separate, reviewable
   commit.

Bytes exist under a create-only protected ref, and every row is proven
resolvable, before any working-tree copy is removed.

### 12.2 Eligibility gate (and the measured pre-#61 subset)

A deliverable is **migration-eligible** iff, for every receipt row: `run_id`,
`deliverable_id`, `phase`, `round` are present; every cited slot is recognized;
every derived path satisfies E1–E7; the derived paths are collision-free under
E3; and every hygiene-bearing row can be validated through the R3 entry point.

Measured against the current corpus, all 353 rows pass the field-presence and
uniqueness requirements. Note the one boundary case, since it disproves a
tempting simpler design: the 22 rows in
`review-board/issue-5-lifecycle-receipts-lifecycle-receipts.yaml` are pre-#61
and carry **neither `capture_id` nor `dispatch_id`**. A `capture_id`-keyed
derivation would have stranded exactly those rows. `run_id`-keyed derivation
covers them, which is why `run_id` is the primary key in §4.2. Their descriptors
record both fields as explicit `null`, and A7 compares non-null fields only.

An ineligible deliverable is **not migrated**; it stays in the product tree and
remains fully verifiable there. Ineligibility is a recorded outcome, never a
downgrade to a weaker check.

### 12.3 Verification preservation, bounded honestly

**RETRACTED (revision 1, §8):** "this RFC is backward-compatible by
construction." codex and glm both showed the property holds only *until*
relocation is authorized and breaks exactly when the value proposition
activates. Precisely:

| Claim | Status |
| --- | --- |
| No receipt is rewritten, restamped, or re-hashed, ever, in either direction | **Guaranteed in full** (I5) |
| Pre-removal (evidence still at legacy paths): every existing verifier passes unchanged | **Guaranteed in full** |
| Post-removal: receipts remain verifiable | **Guaranteed only for a resolver-aware verifier** shipping H1 + H4, at or above the version that introduces them |
| Post-removal: a verifier predating the resolver still passes | **NOT guaranteed — it FAILS.** Stated plainly, not promised away |
| Rollback restores old-verifier operation byte-exactly | **Guaranteed in full** (§12.4) |

The post-removal failure mode is **fail-closed**: an old verifier reports a
missing path and exits non-zero. It does not pass vacuously. A migrated
lifecycle therefore declares a **minimum verifier version**, recorded in the
binding index (`tool_version`); running below it is an error, not a silent
downgrade.

### 12.4 Rollback (symmetric and verification-preserving)

codex correctly noted that revision 1's rollback restored old-verifier operation
only if logical paths mapped bijectively back to original byte-exact Git paths,
and that this mapping was unspecified. The binding index (§10.3) is that
mapping: `legacy.path` + `legacy.git_mode` + `reverse.restore_path` +
`reverse.restore_mode` record every original pathname **and mode** per entry,
and `legacy.git_blob_oid` pins the original object.

Rollback replays the index in reverse: for each entry, materialize
`target.aid`'s bytes to `reverse.restore_path` with `reverse.restore_mode`, then
revert the removal commit. Because every entry records the original pathname and
mode, and because bytes are byte-identical by A3–A5, the restored tree is
**byte-exact** and old verifiers operate again with no restamp and no re-hash.

Rollback is complete only when **both** verifiers pass: the resolver-aware
verifier and a verifier predating the resolver. Rollback never deletes evidence
(I1, G5) — it stops nothing and restores tracking. Migration is therefore always
reversible.

### 12.5 Barriers

No migration step, ref creation, server-policy change, preflight execution, or
product-tree removal is performed by this lane. The integration barrier for #214
is design-complete disposition under maintainer authority.

## 13. Security and trust properties

### 13.1 Tamper-evidence

Identity binds provenance **and** `sha256` + `size` + blob oid over stored
bytes. Any byte mutation flips A3/A5; any provenance mutation flips A6/A7; any
hygiene-metadata mutation flips A9. All fail closed (§8.2).

### 13.2 Trust boundary (corrected)

Revision 1 claimed "consistency + coverage (the bytes are what the receipt says,
resolvable from an immutable object graph)." glm was right that this
overstated: revision 1 delivered consistency plus only *per-hash* coverage, and
never disclaimed the gap it actually had. The boundary now reads:

> This RFC binds a receipt to **the specific occurrence** a named run produced
> for a named slot: the bytes must hash-match **and** the descriptor's
> provenance must equal the receipt's, at the address derived from that
> provenance. Byte-identical artifacts of different provenance are
> **distinguishable** and are not interchangeable (§4.4).
>
> It does **not** provide **authenticity**: nothing here proves *who* wrote a
> descriptor. An actor authorized to publish can write a descriptor asserting
> any provenance. What this RFC removes is *undetectable substitution of an
> existing artifact*; what it does not remove is *fabrication by an authorized
> publisher*. Closing that requires signing — the separate #66
> signed-provenance rung (I4). No key material, signing, or attestation schema
> is introduced here.

That second paragraph is the disclosure glm found missing. It is a real residual
limit, stated rather than obscured.

### 13.3 Hash-algorithm posture (and a correction to codex's emphasis)

codex raised deliberate SHA-256 collision as an attack path. Partially rebutted
(Appendix A.4): no SHA-256 collision is publicly known, so it is not the live
risk here. The live risk is the opposite one — **Git's own object naming**.
Where `object_format` is `sha1`, `git.blob` is a SHA-1 name, and SHA-1 collisions
*are* demonstrated (SHAttered, 2017). Therefore:

- `git.blob` is **not** claimed as a strengthening of `content.hash`. The
  authoritative content binding is always the sha256; the blob oid is a
  cross-check on object-graph consistency.
- `object_format` is recorded explicitly in every descriptor so a reader always
  knows which algorithm a blob oid is under. Git's `sha1dc` collision detection
  (default since 2.13) rejects known-technique collisions but is not a proof.
- Where a repository is `--object-format=sha256`, A5 becomes a genuine second
  cryptographic binding. This is preferred but cannot be required, since SHA-256
  repositories do not interoperate with SHA-1 ones.

Regardless of algorithm, codex's operational requirement is adopted in full: a
collision or any contradictory metadata is a **dedicated fatal ambiguity**
(`E_AMBIGUOUS` / `E_BINDING_CONFLICT`), never first-match success.

### 13.4 Zero-byte evidence is permitted (codex's remedy rebutted)

codex asked whether zero-byte evidence should be permitted and suggested not
accepting "any empty blob." Measured: **110 of 331** receipt rows citing an
`stderr_path` record the empty hash, because empty stderr on a successful
dispatch is the normal outcome. Forbidding or specially casing zero-byte
evidence would invalidate a third of the corpus and would misdiagnose the
problem: the defect was never the emptiness, it was the content-only join.
Empty artifacts are ordinary artifacts, bound by ordinary provenance-anchored
`(tree, logical_path)` addressing under A1–A10, which is exactly the
"ordinary exact-object/path binding" codex asked for.

### 13.5 Namespace integrity and transmission

`refs/evidence/*` is create-only and force-update/delete protected, subject to
the §6.3 preflight actually demonstrating it per forge. Fetch is read-only and
non-forcing into a separate destination namespace (§6.2), so no remote can
overwrite local evidence refs. Publication is local object writes plus a ref
transaction; this RFC authorizes no external transmission.

### 13.6 Redaction honesty

Where truncation was applied, omitted bytes are absent by construction and
recorded truthfully (#129). Under R1–R3 the resolver **runs** #129's honesty
checks on resolved bytes rather than assuming them, and refuses to migrate
truncated captures until the R3 entry point exists. The resolver never presents
a reconstructed middle as complete evidence.

## 14. Non-goals (explicit)

- **N1.** Not relocating any evidence file in this lane (design-only).
- **N2.** Not shipping a resolver, wrapper, ref tooling, server policy, forge
  preflight, or any product code.
- **N3.** Not introducing authenticity/signing (that is #66).
- **N4.** Not changing #129 capture-hygiene behavior or coupling to it at
  runtime. (R3 names a *future* additive entry point; it changes nothing now.)
- **N5.** Not rewriting, restamping, re-pointing, or back-migrating any
  historical receipt or evidence artifact (I5).
- **N6.** Not adding a `verify-all` fixture beyond this document; not modifying
  the existing verifier gates.
- **N7.** Not claiming strict-P3 certification or that runtime migration
  shipped.
- **N8.** Not changing seat-counting, review-round ceilings, or the author-seat
  exclusion.
- **N9.** Not claiming any crash-safety property beyond §7.4, and not claiming
  old-verifier compatibility past product-tree removal (§12.3).

## 15. Bounded implementation handles

Each handle is a *future*, maintainer-gated slice — none is authorized or
shipped by this lane:

- **H1 — resolver library.** Single source of truth for producer + verifiers,
  implementing derivation (§5.3), acceptance A1–A10, and the typed taxonomy
  (§8.2). The natural sibling of `scripts/_lib/capture_hygiene.py`.
- **H2 — receipt *resolution* sidecar (REDEFINED).** Revision 1 proposed a
  "receipt-rebinding command … so a receipt's path can be re-pointed to a
  relocated object *iff* `sha256`/`size` match." Both seats hit this: codex
  noted it contradicts N5/I5 by rewriting the very receipt the RFC calls
  immutable; glm noted its bound is the exact insufficient bound, making it a
  documented substitution primitive. **Both are right, and the capability is
  withdrawn as specified.** H2 becomes a **non-mutating** tool that (a)
  derives the expected `logical_path` and `aid` for existing rows, (b) reports
  resolvability, and (c) emits or audits a §10.3 binding index. It **never
  writes into a receipt.** Rebinding-by-content does not exist in this design.
  glm's proposed tightening — additionally require `(commit, tree, path)` to
  match — is rebutted in Appendix A.2: it is self-defeating for a rebinder.
- **H3 — publication tooling** implementing §7.2 (S1 / S2 / S2d / S3 / S4), the
  `update-ref --stdin` transaction, and atomic push.
- **H4 — verifier integration.** `verify-lifecycle.sh` /
  `verify-family-dispatch.sh` gain a resolver read path behind a default-off
  flag, preserving legacy dual-read (§10) until a lifecycle is migrated.
  Requires the R3 hygiene entry point before truncated captures may migrate.
- **H5 — GC/orphan tooling** implementing §9.2's declared corpus, quiesce, and
  reporting-first audited collection, and distinguishing orphans from
  pre-publication residue (§9.3).
- **H6 — forge capability preflight** implementing probes P1–P8 (§6.3) and
  emitting a dated capability artifact that migration consumes as a gate.

Each handle ships only under its own review lifecycle with explicit maintainer
authorization.

## 16. Open questions

Revision 1's Q1 and Q3 are **closed** by this revision (Q1 by §6.1's
create-only-plus-index topology; Q3 by §6.3's rejection of the same-repo branch
fallback in favor of a separate evidence repository). Remaining:

- **Q2.** Whether the fetch refspec (§6.2) ships default-on for adopters or
  stays opt-in during the coexistence window. Bounded either way: it is
  non-forcing into a separate namespace, so default-on cannot damage local refs.
- **Q4.** Whether a resolver may keep a local, non-authoritative cache mapping
  `aid` → object location to avoid repeated tree walks. Must be a pure cache:
  discardable, never consulted for acceptance, never a substitute for A1–A10.
- **Q5.** Publication granularity within a deliverable: one publication per
  round versus one per deliverable-phase. Affects ref count and fetch cost only;
  retention and identity are unaffected because publication refs are create-only.
- **Q6.** Whether `_index/MANIFEST.jcs` should additionally carry a Merkle root
  over its entries, to let a verifier check manifest completeness without
  fetching every blob. Purely additive.

## 17. Provider posture and review disposition

This lane is provider-limited: the strict-P3 quorum is unavailable and
certification is **HELD**. This RFC is **not** certified strict-P3 and makes no
such claim. Revision 2 responds to a **B.1 advisory** design board (two
non-author seats, both `Request changes`); advisory review is not certification.
External adversarial review of this RFC would require transmission, which is
**not** authorized in this lane; the terminal state for the lane is: this RFC
authored and revised, the doc-set validation gates run at honest exit codes, and
scoped local commits. A prepared (unsent) external review-packet manifest
accompanies the lane report. Design-complete disposition, issue closure, merge,
tag, release, and any transmission remain maintainer-deferred.

---

## Appendix A — B.1 finding disposition

Every finding is dispositioned. Where a reviewer is rebutted, the reasoning and
the evidence are given; where a reviewer is right, the fix is pointed to. No
finding is dismissed without argument, and none is conceded reflexively.

### A.1 — Fixed as filed

| Finding | Disposition |
| --- | --- |
| **codex P1-1** — historical SHA-only lookup can launder evidence; no verifiable immutable binding | **Fixed.** Identity is provenance-bound (§4.2); the derived-address join replaces the hash join (§10.2); append-only binding index with collision refusal (§10.3); ambiguity is fatal (A10). |
| **codex P1-2** — two phases do not guarantee the orphan property under races, later advancement, or GC | **Fixed and partly retracted.** CAS/create-only ref transaction (§7.2 S2) removes lost updates; create-only topology removes later-advancement (§6.1); atomic push removes the cross-push window (§7.2 S4); GC gains a declared corpus and quiesce (§9.2); the unachievable part of the guarantee is retracted (§7.1) with an explicit non-claim list (§7.4). |
| **codex P1-3** — migration/rollback cannot preserve old verification as written | **Fixed by scoping honestly.** §12.3 states plainly that post-removal verification requires a resolver-aware verifier and that an older verifier fails closed; "backward-compatible by construction" retracted. Rollback is made byte-exact and symmetric via recorded original pathnames **and modes** (§12.4), and is complete only when both verifiers pass. |
| **codex P2-1** — identity not canonical, not relocation-invariant, unsafe on case-insensitive macOS | **Fixed.** Occurrence identity declared unambiguously (§4.1); false invariant retracted; RFC 8785 canonicalization (§4.3); injective ASCII path encoder, whole-tree case-fold check, reserved-name and length rules, mode/type restriction (§5.3 E1–E7); blob oid + `object_format` added to acceptance (A5). |
| **codex P2-2** — retention/namespace underspecified for real Git hosting | **Fixed.** Dangerous `+refs/evidence/*:refs/evidence/*` refspec retracted for a non-forcing separate-destination refspec (§6.2); ref topology specified (§6.1); eight-probe forge preflight gates migration and **fails** rather than falling back (§6.3); same-repo branch fallback rejected (Q3). |
| **glm P1** — receipt→artifact laundering via duplicate-content join | **Fixed.** Confirmed and quantified against the corpus (§2.1: 745 ambiguous hash classes; the empty-stderr class is 110 receipts deep) and closed by three independent barriers (§4.4). §7.1's "byte-equal is byte-equal … indistinguishable to the verifier" is deleted. §8 disambiguated as glm demanded: tier 3 queries the **derived** `(tree, logical_path)`, never a hash. |
| **glm P2** — retention guarantee depends on unspecified ref topology | **Fixed.** §6.1 specifies create-only publication refs plus a fast-forward-only index ref, so the C1/C2 unreachability scenario is structurally impossible. glm's observation that the failure "degrades silently into the substitution tier" was the sharpest point in either review: both ends are now severed, since the substitution tier no longer exists. |
| **glm P2** — §6 crash safety overstates the pre-ref-update window | **Fixed and retracted.** Exactly right on both counts: pre-ref-update objects are neither durable nor fetchable. §7.3 tabulates every window; §9.3 introduces "pre-publication residue" as distinct from an orphan; §7.2 makes the ref step part of the idempotent unit, so a re-run that finds objects present still performs S2. |
| **glm P2** — §4 identity invariant violated by re-publication / differing path | **Fixed.** The invariant is retracted (§4.1) and replaced with a true one. glm's diagnosis that §4 conflated "storage location" with "publication context" is precisely correct and is why identity moved to a descriptor-sealed occurrence key rather than a location tuple. |
| **glm nit** — no `E_AMBIGUOUS`; no type for declared-gzip-over-non-gzip | **Fixed.** A10 makes ambiguity fatal. Format/suffix consistency is A8, and #129's own `capture-hygiene-gzip-malformed` path is reachable through A9/R3. |
| **glm nit** — "backward-compatible by construction" overstates | **Fixed**, retracted at §12.3. |

### A.2 — Fixed, but the reviewer's proposed remedy is rebutted

**glm's H2 tightening.** glm proposed H2's bound be tightened "to also require
`(commit, tree, path)` match for the re-pointed tuple, or it remains the P1
substitution primitive." The *diagnosis* is right; the *remedy* is
self-defeating. H2's stated purpose is to re-point a receipt whose recorded
location no longer holds the bytes. If `(commit, tree, path)` must already
match, then the receipt already resolves and there is nothing to re-point — the
tightened command is a no-op on every input it exists to handle, and a refusal
on every other. A content-addressed rebinder cannot be repaired by adding the
location equality whose absence is its trigger.

The defect is the capability, not its bound. H2 is therefore **withdrawn as
specified** and redefined as a non-mutating derive/report/audit tool (§15),
which also resolves codex's separate observation that H2 contradicted N5/I5.
Receipt rebinding-by-content does not exist in this design.

**codex's "specify whether zero-byte evidence is permitted; do not accept any
empty blob."** The concern is right and is closed by A1–A10, but a restriction
on empty artifacts would be wrong: **110 of 331** rows citing `stderr_path`
record the empty hash, because empty stderr on success is normal. Empty
artifacts stay permitted and are bound by ordinary provenance-anchored
addressing (§13.4).

**codex's "corpus-wide hash search" remedy framing.** codex asked for an index
binding legacy identity to one evidence object, implying storage is required
because the legacy receipt lacks the needed fields. Adopted as an *audit
witness* (§10.3) but **not** as the authority, because the fields are already
present: `run_id` is unique 353/353 and `(run_id, slot)` unique 1743/1743
(§2.1). Derivation is authoritative and the index witnesses it. This matters
because a stored-index-as-authority design would make correctness depend on the
index's integrity, whereas derivation lets any party recompute the binding from
the receipt alone — a strictly stronger position, and one that needs no
restamping (I5).

### A.3 — Premise rebutted with evidence (finding still fixed)

**glm: "Legacy receipts (per §2) carry `path + sha256` only — no evidence-tree
`(commit, tree)` and no logical evidence path. They cannot carry `(tree,
path)`."**

The conclusion drawn from this — that a provenance-bound join is impossible for
legacy receipts without restamping — is **factually incorrect**. Historical
receipt rows carry a full provenance tuple today: `run_id`, `dispatch_id`,
`capture_id`, `deliverable_id`, `phase`, `round`, `role`, `family`,
`actual_executed_family`, `provider`, `template_id`, `started_at`, `ended_at`,
`exit_code`, and more. Measured: `run_id`, `deliverable_id`, `phase`, and
`round` are present in **100% of 353 rows**; `run_id` is unique **353/353**;
`capture_id` is present on 331 rows and unique on all of them. Moreover the
legacy `.raw/` pathnames **embed the `capture_id`** — by design, per issue #61,
whose comment in `scripts/dispatch-family-review.sh` records the reason:
"Earlier versions named prompt/raw/stderr files by bare dispatch_id, so a
redispatch could overwrite bytes referenced by an older receipt."

So a legacy receipt does not *carry* an evidence-tree path, but it **determines
one**, because the logical path is a pure function of fields it already has
(§5.3). That distinction is load-bearing: it is why the fix needs no restamping
and no re-hashing (I5), and why glm's "either legacy receipts are sound but
`refs/evidence/*` is pointless for them, or laundering is live" dilemma is a
false one — the third option is derive-and-verify, which is what §10.2 does.

The *spec defect* glm identified is nonetheless entirely real and is fixed:
revision 1 §8 literally said "**The sha256 is the join key**," and §7.1 literally
said success is defined "*only* by content, never by location." Given 745
ambiguous hash classes, those two sentences were the hole. Both are deleted.
glm's demand that "§8 must disambiguate which object `(tree, path)` tier-3
queries" is met explicitly (§8.1, A1).

**glm: `refs/evidence/*` is redundant for legacy receipts because "the
historical commit already retains the bytes."**

Half right. Retention for legacy bytes is indeed provided by history — objects
reachable from `refs/heads/main` and release tags are not GC-eligible — so
`refs/evidence/*` adds nothing to *retention* for those artifacts. That is a
fair correction to revision 1's framing. But "pointless" does not follow: the
namespace is required for **availability**, which is a different property.
glm's own scenario is the proof — a shallow clone (`--depth 1`) does not have
the historical commit, which is exactly why tier 2 fails there. Post-removal, a
verifier on a shallow or partial clone can obtain the bytes only by fetching an
explicit ref that advertises them (preflight P6/P8, §6.3). Availability under
shallow/partial clone, not retention, is the role of `refs/evidence/*` for
legacy receipts. §8.1's tier list and §8.2's `E_INCOMPLETE_CLOSURE` reflect
this.

**glm: the RFC "drops *every other* field `validate_capture_hygiene` needs."**

The framing is incorrect. Those fields (`truncated`, `original_sha256`,
`marker`, `omitted_bytes`, `head_bytes`, `tail_bytes`,
`final_uncompressed_bytes`, `retained_bytes`, `extension`, `committed_bytes`,
`compression`) live in the **receipt's hygiene sub-block**. Verified against the
signature and body: `validate_capture_hygiene(sub, committed_path,
content_bytes)` reads every one of them from `sub` — the receipt sub-block —
not from any path-derived or identity-derived source. Revision 1's
`evidence_id` was **additive**; it never proposed removing or replacing the
sub-block, so nothing was "dropped."

The underlying gap was real, though, and is fixed: revision 1 never *stated*
that the sub-block must be retained, and never required the resolver to invoke
`validate_capture_hygiene` at all. R1 and R2 (§11) make retention mandatory and
seal the sub-block into `aid`.

Investigating this finding also surfaced a concrete obstacle **neither seat
stated**, which is now recorded as R3 (§11): `validate_capture_hygiene` takes a
**filesystem path** and calls `Path(committed_path).is_file()`,
`.stat().st_size`, `.suffix`, and `is_gzip_file(p)`. A resolver returning bytes
from a Git object has no such path, so the function **cannot be invoked at all**
on relocated evidence as currently written. The blocker is API shape, not
missing metadata. H1/H4 must add a bytes-based entry point (or materialize to a
suffix-preserving temp path), and migrating truncated captures is unauthorized
until it exists.

### A.4 — Emphasis rebutted

**codex: an attacker could "deliberately exploit a SHA-256 collision."**

No SHA-256 collision is publicly known, and none is expected to be reachable by
an adopter-scale adversary; treating it as a design-relevant attack path
misallocates the concern. The materially weaker binding in revision 1 was the
**opposite** one — Git's own object naming. Under `object_format: sha1`, blob
oids are SHA-1 names, and SHA-1 collisions **are** demonstrated (SHAttered,
2017; Git mitigates known techniques with `sha1dc` collision detection by
default since 2.13, which is a mitigation, not a proof). Revision 1 implied the
Git object graph was the strong anchor; the honest ordering is that sha256 over
stored bytes is authoritative and the blob oid is a consistency cross-check
(§13.3), with `object_format` recorded so a reader always knows which algorithm
applies.

codex's *operational* requirement is adopted without reservation: a collision,
or any contradictory metadata, is a dedicated fatal ambiguity
(`E_AMBIGUOUS` / `E_BINDING_CONFLICT`) and never first-match success.

### A.5 — Confirmations recorded

Both seats independently confirmed the design-only scope of `bcf3bbe`
(`git diff --stat 4e3330cc8 bcf3bbe` = one added 385-line file, no product
code, no evidence file, no verifier fixture, no runtime migration), and both
cross-checked the #129 orthogonality claim against
`scripts/_lib/capture_hygiene.py`. codex's confirmation that #129 finalizes
bytes before receipt append, hashes stored bytes, uses fixed-container gzip, and
does not choose evidence location is accepted and is why §11 keeps #129
behavior untouched while adding R1–R3 at the verification boundary. Revision 2
preserves the same design-only posture.

## Appendix B — measured corpus statistics (reproduction)

Every quantitative claim in this RFC derives from the read-only measurements
below, taken against `review-board/` at this commit. They are recorded so any
reviewer can re-derive them; none of them is a live-probe result and none
requires network access or provider dispatch.

**B.1 — content ambiguity.** Walk `review-board/`, sha256 every regular file,
group by digest.

| Metric | Value |
| --- | --- |
| Files scanned | 3965 |
| Distinct sha256 | 2733 |
| Digests with >1 file | 745 |
| Files in a multi-member class | 1977 |
| Largest class (empty file, `e3b0c442…`) | 293 |
| Next classes | 20, 12, 10, 7, 7 |

**B.2 — receipt corpus shape.** Parse every `review-board/**/*receipts.yaml`
(top-level `receipts:` list).

| Metric | Value |
| --- | --- |
| Receipt files / rows | 41 / 353 |
| Distinct `run_id` / duplicates | 353 / **0** |
| Distinct `capture_id` / duplicates | 331 / **0** |
| Rows missing `run_id`, `deliverable_id`, `phase`, or `round` | **0** |
| Rows missing `capture_id` | 22 (all in `issue-5-lifecycle-receipts-lifecycle-receipts.yaml`, pre-#61) |
| Occurrence keys `(run_id, slot)` / duplicates | **1743 / 0** |

**B.3 — cited-path sharing (per slot).**

| Slot | Distinct paths | Paths cited by >1 run | Max runs on one path |
| --- | --- | --- | --- |
| `transcript` | 353 | 0 | 1 |
| `stderr` | 331 | 0 | 1 |
| `output_artifact` | 309 | 17 | 13 |
| `dispatch_intent` | 108 | 92 | 14 |
| `dispatch_result` | 108 | 92 | 14 |

**B.4 — recorded-hash sharing across runs.**

| Field | Distinct hashes | Hashes on >1 run | Max runs on one hash |
| --- | --- | --- | --- |
| `stderr_sha256` | 194 | 7 | **110** |
| `output_artifact_sha256` | 351 | 2 | 2 |
| `prompt_sha256` | 346 | 4 | 4 |

Rows citing `stderr_path`: 331, of which **110** record the empty-file hash.
`(dispatch_id, round, output_artifact_sha256)` is unique 353/353, evidencing the
same-path-different-bytes drift discussed in §5.2.

**B.5 — derived-path feasibility (§5.3 E1–E7).** Applying the encoder to all
1743 occurrence keys:

| Metric | Value |
| --- | --- |
| Derived paths | 1743 |
| Non-ASCII paths | **0** (E2 holds by construction) |
| Case-fold collisions | **0** (E3 satisfied) |
| `E_EXT_UNSUPPORTED` (E7 grammar misses) | **0** |
| Max encoded total length | 207 bytes (cap 512) |
| Max encoded segment length | 136 bytes (cap 160) — a `run_id` |
| Suffix chains observed | `.yaml` 706, `.txt` 589, `.md` 356, `.redacted.txt` 92 |

So the grammar and its caps are satisfiable by the entire historical corpus with
headroom, and **no historical row is excluded by E1–E7**. The longest derived
path in the corpus is:

```
eh-2-route-attestation-pins-reratification/B.1/r1/
  eh-2-route-attestation-pins-reratification-B.1-codex-adversarial.r1
  .c20260703T190539Z.95328.7040c01b67f0272062660b1c5a347e28-adversarial/
  dispatch_intent.yaml
```

(shown wrapped for legibility; it is a single 207-byte path with four separators).
