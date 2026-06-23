---
id: v2-wave0-l2-coverage-state-contract-spec
type: atom
status: active
date: 2026-06-22
inputs:
  - docs/v2/specs/v2-wave0-schema-homes-and-fk-reconciliation-spec.md
  - docs/v2/v2-proposal.md
  - manifest/coverage-manifest.schema.yaml
  - manifest/route-profile.schema.yaml
---

# v2 Wave 0 — L2 review-coverage-state contract (W0-L2)

This contract fills the **body** of the L2 review-coverage-state home,
`manifest/coverage-manifest.schema.yaml` (`$id: coverage-manifest-v1`), against
the frozen W0-T0 homes/FK spec
(`docs/v2/specs/v2-wave0-schema-homes-and-fk-reconciliation-spec.md`). It is the
durable, tree-bound **review-coverage state** object behind issue #86 and the
additive `coverage_complete` D.6 closure gate (proposal §2.1, §7.3, §9 SC-3,
§13).

**Scope of this round (W0-L2 / Wave 0):** freeze the schema body **and the
fixture SHAPE only**. The D.6 **gate wiring** — the engine that COMPUTES the
diff-quiet predicate and ENFORCES `strict_p3_core AND coverage_complete` in
`scripts/verify-d6-gate.sh` — is **Wave 1**, not authored here. W0-L2 records
the predicate as data; it never executes it.

Source of truth for the homes/FK rules is the W0-T0 spec §5 (the L1↔L2 link).
This doc re-states only the decisions the L2 body must encode.

## 1. The coverage-manifest object

A `coverage-manifest-v1` is the durable review-coverage state for **one review
round of one deliverable within a run**. It binds a board's certification to the
git **tree** it actually reviewed, so a strict-P3 D.6 board can no longer certify
a tree it never covered (proposal §3.1 #86, §7.3, §9 rung 2).

Frozen home spine (W0-T0; NOT changed by L2):

| Field | Role |
|---|---|
| `schema_version` | `1`. |
| `run_id` | **FK to L1** (`run-state-v1`); referenced, never owned (§2). |
| `review_round` | Per-round coverage key within the run (`integer >= 1`). |
| `deliverable_id` | The deliverable this round binds to. |
| `reviewed_tree_digest` | git **tree** digest of exactly what was reviewed. |
| `review_scope_digest` | digest of the reviewed governed-pathspec contents. |
| `base_tree_digest` | git **tree** digest of the diffed base. |
| `pathspec_version` | version token pinning the code-only scope definition. |

Additive body fields (authored by W0-L2; all optional, never relax the spine):

| Field | Role |
|---|---|
| `governed_code_pathspec` | the versioned **code-only** scope (docs/review-board excluded) — §5. |
| `path_coverage[]` | per-path coverage detail, tree-bound (per-path blob digests) — §1.1. |
| `diff_quiet_predicate` | the **recorded shape** of the governed-path diff against HEAD — §4. |
| `coverage_complete` | the additive D.6 closure result (absent ⇒ fail-closed `false`, §3.2) — §3. |
| `sha_ack_override` | the constrained SHA-naming acknowledgment record, delta-bound; forces `coverage_complete: false` — §6. |

`additionalProperties: false` holds at the top level and every nested object, so
no out-of-contract key (notably `evidence_trust_tier`) can validate anywhere.

### 1.1 Per-path coverage detail

`path_coverage[]` is the per-path face of `reviewed_tree_digest`: one
`path_coverage_detail` record per governed path the board reviewed, each carrying
`path`, a `reviewed` boolean, and an optional `reviewed_blob_digest` (tree-bound,
not commit-bound). An unreviewed governed path is a **coverage gap**, never a
relaxation — coverage only adds strictness (§3).

**Unique-by-`path` invariant (verifier rule).** `path` is the unique key: at
most **one** `path_coverage_detail` record per governed `path`. draft-07 cannot
express uniqueness *by key* — its `uniqueItems` only rejects whole-object
duplicates, so two records sharing a `path` but differing in
`reviewed`/`reviewed_blob_digest` would both validate. The schema applies
`uniqueItems: true` (the strongest draft-07 can do), and the **Wave-1 verifier
MUST additionally enforce** that no two records share a `path`. Without this, a
duplicate `path` could mark one governed path both reviewed and unreviewed in the
same manifest, defeating gap detection.

## 2. The `run_id` FK to L1 (no duplication, no orphan)

L2 belongs to a run. It links to L1 via `run_id` (owned by `run-state-v1`) plus
its own `review_round` / `deliverable_id` round key (W0-T0 §2, §5). L2:

- **references** `run_id` by id (`token` pattern `^[a-z][a-z0-9._-]*$`); it does
  not own, mint, or restamp it;
- **does not duplicate run-state fields** — none of the L1 spine
  (`dispatch_id` / `attempt_id` / `route_resolution_id`) is re-defined here;
- carries **no orphan FK**: this `run_id` MUST point at a run-state home record
  (W0-T0 §8 no-orphan-FK rule).

Naming-collision caveat (W0-T0 §7.1): this v2 `run_id` is **not** the legacy
freeform receipt-inventory `run_id`. They share a name only; the v2 id is
token-shaped and is a NEW lifecycle-run id. L2 never assumes string equality
between the two.

## 3. `coverage_complete` — additive strictness (never relaxes strict_p3_core)

`coverage_complete` is the **additive D.6 closure gate** for #86. Overall D.6
closure becomes:

```
D.6 closure = strict_p3_core AND coverage_complete
```

This is strictly **stronger** than v1 (proposal §2.1, §7.3, §9 SC-3):

- `coverage_complete` is true iff the board reviewed the governed code being
  shipped (the diff-quiet predicate is `quiet`) **and no §6 override is
  present** (an override forces `coverage_complete: false` — see §3.2 and §6).
- It may **fail** a tree v1 would have passed (when reviewed code != shipped
  code) — that is **added closure strictness, not a meaning change** to
  `strict_p3_core`. SC-3 tests `coverage_complete`, NOT `strict_p3_core`, so it
  does not fire Falsifier B.
- It can **never relax, substitute for, or promote** `strict_p3_core`. The
  unchanged family/trust predicate stays exactly as v1 (proposal §2.1).

Schema encoding of additive-only strictness:

1. `coverage_complete` is a plain boolean that carries **no** `strict_p3_core`
   value — it is a separate closure conjunct, not a replacement.
2. The manifest is **not a strict-P3 promotion surface**: it has **no
   `evidence_trust_tier` key at any level** (guardrail; W0-T0 §6, §9, §10),
   enforced structurally by `additionalProperties: false` everywhere.
3. The only override (§6) is constrained so it can never preserve strict
   certification while bypassing coverage — i.e. the body has no shape that lets
   coverage *weaken* the result. A draft-07 `if/then` (schema tail) **forces
   `coverage_complete: false` whenever `sha_ack_override` is present**, so the
   "override + `coverage_complete: true`" shape FAILS validation (§6).
4. **`coverage_complete: true` REQUIRES affirmative proof (B1, structural).** A
   second draft-07 `if/then` (schema tail) makes `coverage_complete: true`
   **require** `diff_quiet_predicate` (with `diff_quiet_predicate.quiet: true`),
   `governed_code_pathspec`, and `path_coverage`, and **forbid**
   `sha_ack_override`. A bare `coverage_complete: true` — or one with a missing
   proof field, a non-quiet predicate, or an override — **FAILS validation**.
   The fail-closed rule (§3.2) is thus enforced by the schema, not only by
   verifier prose: schema validity + `coverage_complete: true` now implies the
   proof fields are present and self-consistent.

**Derive, never trust (Wave-1 rule).** Even for a schema-valid
`coverage_complete: true` record, the Wave-1 D.6 gate MUST **derive/recompute**
`coverage_complete` from the proof fields and the live git state — re-run the
diff-quiet predicate over the recorded endpoints/pathspec and re-verify per-path
coverage — and MUST NOT trust the self-asserted boolean. The schema (B1)
guarantees the proof fields are **present and mutually consistent**; it cannot
guarantee they are **true of the current tree** (a record could carry stale
digests). Closure is the recomputed result, never the stored bit.

### 3.2 Absent-state semantics (fail closed — coverage only ADDS strictness)

The closure-determining body fields are optional in **shape** (so a record can
be minimal and the frozen spine stays byte-stable), but their **absence is not
silence** — absence is the **strictest** reading. Coverage may only PRESERVE
strict closure by AFFIRMATIVELY proving it; it can never preserve closure by
omission. The Wave-1 D.6 gate MUST apply this matrix:

| Closure input | Present value | Absent ⇒ treated as | Effect on strict D.6 closure |
|---|---|---|---|
| `coverage_complete` | `true` requires (B1) proof fields + quiet predicate + no override, else schema-rejected | `false` (NOT complete) | absent ⇒ strict closure **denied** |
| `diff_quiet_predicate` | `quiet: true`/`false` | NOT quiet (gap) | absent ⇒ coverage gap ⇒ **denied** |
| `governed_code_pathspec` | the versioned code-only scope | scope unproven | absent ⇒ scope unproven ⇒ **denied** |
| `path_coverage[]` | per-path reviewed proof | no path proven reviewed | absent ⇒ **denied** |

So under `--strict-p3`, a record that **omits any closure input DENIES strict
closure** (`strict_p3_core AND coverage_complete` collapses to false on the
coverage face). This is fail-closed: coverage NEVER relaxes `strict_p3_core` —
the worst case for an under-specified record is *more* strictness, never less.
The B1 conditional (§3 item 4) additionally makes the `coverage_complete: true`
row **unreachable without proof**: a record cannot even validate as
`coverage_complete: true` unless `diff_quiet_predicate` (`quiet: true`),
`governed_code_pathspec`, and `path_coverage` are all present and no
`sha_ack_override` is set — so "complete-by-assertion" is rejected at the schema
layer, before the gate ever runs.
**Plain (non-strict) mode is not gated by coverage** and is unaffected by this
matrix. (Engine enforcement is Wave 1; W0-L2 freezes the semantics as the
contract the gate MUST implement.)

## 4. The diff-quiet predicate record (data, not executed here)

`diff_quiet_predicate` records the **shape** of the governed-path diff the D.6
gate will run (proposal §7.3, §9 SC-3, §13.2 rung 2):

```
git diff --quiet <reviewed_commit> HEAD -- <code-only-pathspec>
```

It passes (`quiet: true`) iff the governed code paths are **unchanged** between
the reviewed state and HEAD. This is the input to `coverage_complete`. The record
encodes:

- `reviewed_treeish` / `target_treeish` — the diff endpoints recorded as git
  **tree object names** (code identity), not `sha256:` content digests and not
  commit identity (§7). The field shape (40/64 hex) cannot by itself distinguish
  a tree from a commit object ID, so the binding is **resolved-tree identity**
  enforced by the Wave-1 verifier rule in §7.2 (`git cat-file -t == tree`);
  commit-shaped object names are rejected. `target_treeish` is normally HEAD's
  tree at gate time.
- `pathspec_version` — the code-only scope this diff is scoped to (matches the
  manifest `pathspec_version`).
- `quiet` — the recorded outcome (true = unchanged; false = governed code
  changed since review → coverage gap).
- `changed_paths[]` — optional governed paths that differ (populated when
  `quiet` is false).

**W0-L2 freezes this SHAPE only.** The `<reviewed_commit>` token in the canonical
predicate string is mirrored as `reviewed_treeish` because coverage binds to the
TREE, not the commit (§7). W0-L2 does NOT run `git diff`; the engine that
computes and enforces this predicate is Wave 1 (it lives in the C2/Wave-1 logic
of `scripts/verify-d6-gate.sh`, not in this contract).

## 5. The code-only governed pathspec (docs / review-board excluded)

`governed_code_pathspec` records the **versioned, code-only** scope coverage is
computed over (proposal §7.5, §9 SC-3, §13.6). It records:

- `pathspec_version` — echoes the manifest `pathspec_version` so the scope
  definition is self-describing and pinned (reproducible coverage).
- `include[]` — code-only inclusion pathspecs (the governed scope).
- `exclude[]` — exclusion pathspecs that **MUST exclude `docs/**` and
  `review-board/**`** so coverage is code-only, mirroring
  `scripts/grep-code-only.sh`'s exclusions.

Recording the exclusions as **data** (not implicit verifier behavior) is what
makes the SC-3 over-binding guard hold: the gate is scoped to code, so a
docs-only or review-board-only change cannot fail coverage, and no historical
receipt is re-hashed (proposal §13.5 over-binding rebuttal).

**Exclusion-form precision (verifier rule).** The schema requires a non-empty
`exclude[]` of strings; the normative requirement that `docs/**` and
`review-board/**` are excluded is a **Wave-1 verifier rule** that MUST accept
git's equivalent exclude magic-pathspec spellings — `:(exclude)docs/**` and
`:!docs/**` are equivalent, and a trailing-slash directory form
(`:(exclude)docs/`) is accepted as the directory subtree. The verifier MUST
confirm the two required prefixes (`docs/`, `review-board/`) are each covered by
some exclude entry. Over-broad excludes that would remove governed **code** from
scope (e.g. `:(exclude)*.md` is fine, but `:(exclude)scripts/**` over-excludes)
are a verifier-flagged scope error, since coverage may only ADD strictness, not
silently shrink the governed set.

## 6. The SHA-naming acknowledgment override (constrained by construction)

When governed code has changed but an operator names the SHA difference benign,
the acknowledgment is recorded as `sha_ack_override`. Per proposal §7.3 #86, §13
rung-2 note, and §9 SC-3, the override **must EITHER trigger another review of
the changed paths OR downgrade the result out of strict-P3 — it must NEVER
preserve strict certification while bypassing coverage.**

The schema enforces this **structurally** in two independent ways:

1. **No bypass disposition.** `sha_ack_override.disposition` is an enum with
   exactly two values — `re-review`, `downgrade-from-strict-p3` — and **no third
   value** that preserves strict certification while bypassing coverage.
2. **Override forces non-strict closure (B2).** A draft-07 `if/then` at the
   schema tail makes `coverage_complete: false` **mandatory whenever
   `sha_ack_override` is present**. An override therefore can NEVER coexist with
   `coverage_complete: true`: a record asserting both **fails validation**. This
   removes the "downgrade preserves strict closure by accident" gap — it is no
   longer possible to write a valid record where an override sits next to a
   strict-closure-preserving `coverage_complete`.

#### Override → `coverage_complete` mapping table (B2)

| `sha_ack_override` | `coverage_complete` | Valid? | Wave-1 D.6 closure meaning |
|---|---|---|---|
| absent | `true` **+ B1 proof fields** (`diff_quiet_predicate.quiet: true`, `governed_code_pathspec`, `path_coverage`) | ✅ | coverage proven complete (quiet predicate) — strict closure may hold (Wave-1 still recomputes; §3) |
| absent | `true` **without** the B1 proof fields | ❌ rejected | bare `coverage_complete: true` fails validation (B1, §3 item 4) |
| absent | `false` / absent | ✅ | coverage gap (fail-closed) — strict closure denied |
| present, `disposition: re-review` | `false` | ✅ | gap routed to a fresh review; `coverage_complete` may become `true` only after the re-review records quiet coverage (a NEW round/record), never on this record |
| present, `disposition: downgrade-from-strict-p3` | `false` | ✅ | result drops out of strict-P3; strict D.6 closure fails / returns a lower tier regardless of `strict_p3_core` |
| **present, any disposition** | **`true`** | **❌ rejected** | structurally impossible — the `if/then` forces `false`; this is the B2 invariant |
| present, any disposition | absent | ✅ | absent ⇒ `false` (fail-closed §3.2); same as the explicit-`false` rows |

**Normative consumer rules (Wave-1 gate).**
- `re-review`: `coverage_complete` cannot be `true` on the acknowledged record;
  strict closure may only be re-asserted by a *subsequent* round whose own
  diff-quiet predicate is quiet over fresh reviewed coverage.
- `downgrade-from-strict-p3`: strict D.6 closure MUST fail (or return a lower
  tier) for this round **regardless of `strict_p3_core`** — the override never
  yields a strict pass.

**The override binds to the specific delta (should-fix).** Besides
`acknowledged_by` / `reason` / `acknowledged_at`, the record now identifies
**which SHA difference** is acknowledged via required
`acknowledged_reviewed_treeish` and `acknowledged_target_treeish` (the
reviewed→target tree endpoints), plus an optional `acknowledged_paths[]` (subset
of `diff_quiet_predicate.changed_paths`). These MUST equal the corresponding
`diff_quiet_predicate` endpoints (Wave-1 cross-field verifier rule), so the
record states *exactly* which reviewed→HEAD delta was waived, not "a SHA
difference" in the abstract. Endpoints are tree object names (§7.2), never
commit identity. The gate that consumes this override is Wave 1.

## 7. Tree-binding rationale (commit identity ≠ code identity)

Coverage binds to the git **tree**, never to a commit SHA (proposal §13.1, §13.7,
§16 open-question-7-RESOLVED; W0-T0 §5):

- **Commit identity is not code identity.** Merges, rebases, and metadata-only
  commits change the SHA without changing the reviewed code; concurrent-session
  branch repositioning makes SHA equality unreliable (cf. the branch-hygiene
  caveat).
- The four frozen tree-binding fields (`reviewed_tree_digest` /
  `review_scope_digest` / `base_tree_digest` / `pathspec_version`) bind coverage
  to **code**, and per-path detail carries `reviewed_blob_digest` (also content,
  not commit).
- The diff-quiet endpoints (§4) are recorded as **tree object names**
  (`git_object_name`), distinct from the `sha256:` content digests, precisely so
  the predicate names the code, not the commit. The commit SHA appears only as
  an acknowledgment label inside `sha_ack_override`, never as the identity
  coverage binds to.

### 7.1 Canonical digest preimages (B3 — deterministic + reproducible)

The four `sha256:<64 hex>` digests are **not** free-form hashes; each has a
**single fixed byte preimage** so a Wave-1 implementer can independently
produce and verify byte-identical values. All are **git tree/blob-object
derived, never commit-derived**.

> **Why a canonical listing, not `git cat-file tree`.** Git has **no native
> object** for "a tree filtered to an arbitrary pathspec with excludes":
> `git cat-file tree <tree>` emits the *whole* tree's object bytes and ignores
> any pathspec, and there is no stable object name for a pathspec-filtered
> tree. A naïve `cat-file tree` recipe is therefore ambiguous (root tree? a
> synthetic `mktree`? an `archive` stream?) and two conforming implementations
> could hash different bytes. To remove that ambiguity, `reviewed_tree_digest`
> and `base_tree_digest` are hashes of a **canonical text listing** — NOT a
> synthetic tree object — produced by the exact algorithm below. The hashed
> bytes are the listing bytes, not raw git tree-object bytes.

| Digest | Canonical preimage | Hashed bytes |
|---|---|---|
| `reviewed_tree_digest` | canonical governed-tree **listing** of the reviewed tree over the governed code-only pathspec (algorithm below) | the listing text (NOT a git tree object) |
| `base_tree_digest` | same listing algorithm applied to the diffed **base** tree | the listing text (NOT a git tree object) |
| `review_scope_digest` | the governed pathspec **contents** (scope), independent of any tree | the scope serialization text (below) |
| `reviewed_blob_digest` (per-path) | raw git **blob-object bytes** at the governed path | `git cat-file blob <blob>` output verbatim |

#### Canonical governed-tree listing (for `reviewed_tree_digest` / `base_tree_digest`)

Compute the digest of a tree `T` over the governed pathspec as follows. The
recipe is a pure function of git object content + the recorded pathspec, so two
implementers MUST produce byte-identical digests.

1. **Enumerate** the governed entries with a recursive, full-tree listing
   scoped to the governed pathspec, NUL-delimited so paths are unambiguous:

   ```
   git ls-tree -r -t -z --full-tree <T> -- <include...> <exclude...>
   ```

   - `<include...>` are the `governed_code_pathspec.include[]` entries verbatim;
     `<exclude...>` are the `governed_code_pathspec.exclude[]` magic exclude
     pathspecs verbatim. This is the SAME governed scope as `review_scope_digest`.
   - `-r` recurses into subtrees; `-t` ALSO emits the intermediate `tree`
     entries on the path to each match (so the listing is closed under
     ancestry and deterministic regardless of how git chunks subtrees);
     `--full-tree` makes paths root-relative and CWD-independent; `-z`
     NUL-terminates records and emits raw (un-quoted) paths.

2. **Project each record** `<mode> SP <type> SP <object> TAB <path>` to a
   canonical field tuple and re-serialize it as exactly (NUL = the byte `0x00`):

   ```
   <mode> NUL <type> NUL <object> NUL <path> NUL
   ```

   - `<mode>` is git's 6-digit octal mode verbatim (`100644`, `100755`,
     `120000` for symlinks, `040000` for trees, `160000` for gitlinks).
   - `<type>` is `blob`, `tree`, or `commit` (commit == gitlink/submodule)
     exactly as git emits it.
   - `<object>` is the lowercase hex object id git emits (the blob/tree OID, or
     for a gitlink the recorded submodule commit OID — the **pointer**, never a
     recursion into the submodule's own history).
   - `<path>` is the raw, root-relative path bytes from the `-z` output
     verbatim (UTF-8, no quoting, no re-encoding, no trailing slash on trees).
   - **NUL is the field AND record delimiter — and that is what makes this
     encoding injective (P1).** A git tree `<path>` can contain ANY byte
     **except** NUL (`0x00`) and `/`-segment-internal NUL is impossible — git
     refuses to store a NUL in a path. The earlier `<mode> LF <type> LF <object>
     LF <path> LF` encoding was **NON-injective**: a path containing an embedded
     `\n` (newlines ARE legal in git paths) could be re-parsed as multiple
     records and alias a different tree's listing. Because NUL can never appear
     inside any field here, no input can alias another: the field/record
     boundaries are unambiguous for arbitrary path bytes. (`<mode>`, `<type>`,
     `<object>` are drawn from fixed byte classes that also exclude NUL.)

3. **Sort** the per-record 4-field blocks **lexicographically by the raw
   `<path>` bytes** (UTF-8 byte order). Sorting by path makes the listing
   independent of git's emission order. Paths are unique within a tree, so the
   sort is total.

4. **Concatenate** the sorted blocks with no extra separator (each block already
   ends in a NUL). The result is the canonical listing bytes.

5. `sha256` the listing bytes; prefix the lowercase hex with `sha256:`.

Edge handling inside the listing:
- **Symlinks** appear as a `120000`/`blob` entry; the digest binds the link's
  mode + blob OID (whose content is the link-target bytes git stores). No
  dereference, no following.
- **Submodules / gitlinks** appear as a `160000`/`commit` entry whose `<object>`
  is the recorded submodule commit OID (the pointer). The algorithm never
  recurses into the submodule.
- **Empty governed set** (the pathspec matches nothing in `T`): the listing is
  the empty byte string and the digest is `sha256("")`
  (`sha256:e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855`).

#### Canonical scope serialization for `review_scope_digest` (length-prefixed, injective)

Build a byte string from the `governed_code_pathspec` arrays, then sha256 it.
The encoding is **length-prefixed** so it is INJECTIVE for arbitrary pathspec
bytes — including pathspecs that literally contain `\n` or `\t`.

1. For each entry, take its `<kind>` (the literal `include` or `exclude`) and
   its verbatim `<pathspec>` string, both as UTF-8 bytes. Emit the entry **block**
   as exactly:

   ```
   <len(kind_bytes)> LF <kind_bytes> LF <len(pathspec_bytes)> LF <pathspec_bytes>
   ```

   where each `<len(...)>` is the **decimal ASCII byte-count** of that field's
   UTF-8 bytes (e.g. `include` → `7`), and `LF` is the byte `0x0A`. There is NO
   trailing LF after `<pathspec_bytes>`; the next entry block follows
   immediately.
2. Form the **combined set of ALL entry blocks** (include and exclude entries
   together — NOT include-block-then-exclude-block) and sort the whole combined
   set **lexicographically by the raw `(kind_bytes, pathspec_bytes)` tuple**
   (equivalently: by `kind_bytes`, then by `pathspec_bytes`), so the YAML array
   order is irrelevant. Under byte sorting the literal kind `exclude` sorts
   before `include`.
3. **Concatenate** the sorted entry blocks with NO separator.
4. `sha256` the resulting bytes; prefix the lowercase hex with `sha256:`.

**Why length-prefix (P1 injectivity).** The earlier `<kind>\t<pathspec>`
LF-joined encoding was **NON-injective**: the schema accepts arbitrary non-empty
pathspec strings (a pathspec may contain `\n` and `\t`), so
`include: ["a", "b"]` (two entries → `include\ta\ninclude\tb`) and
`include: ["a\ninclude\tb"]` (ONE entry whose pathspec literally contains
`\ninclude\t`) produced the **same** preimage and therefore the same digest —
two distinct, schema-valid manifests aliasing. Prefixing **every** variable
field with its byte length removes all delimiter ambiguity: the decoder reads a
length, then exactly that many bytes, so a `\n`/`\t` inside a pathspec is just
data and can never be re-parsed as a field/entry boundary. The two cases above
now differ (the one-entry case carries a single large `<len(pathspec_bytes)>`;
the two-entry case carries two small ones), so their digests differ. This makes
`review_scope_digest` cover **both** the `include[]` and `exclude[]` arrays as
one sorted set, content-addressing the reviewed scope independently of the
trees, with no collisions. (There is exactly one ordering rule — combined-set
byte sort — stated identically here and in the schema field description; the
earlier "`include[]` then `exclude[]`" phrasing and the TAB/LF encoding are
superseded.)

#### `reviewed_blob_digest` (per-path)

`sha256( git cat-file blob <blob> )` — the sha256 of the raw blob-object bytes
git emits for the reviewed blob at that governed path, lowercase hex prefixed
`sha256:`. Tree/blob-derived, never commit-derived.

**Encoding / determinism / injectivity (apply to all four):**
- Hashes are over the exact bytes specified above (canonical listing text;
  length-prefixed scope serialization; raw `cat-file blob` bytes). No additional
  re-encoding.
- Every recipe is a pure function of git object content + the recorded
  pathspec, so two implementers on the same tree/scope MUST produce
  byte-identical digests.
- **Every variable-length field in every preimage is delimited so the preimage
  is INJECTIVE (P1):** the tree listings use NUL (`0x00`) field/record
  delimiters (git tree paths can contain `\n`/`\t` but never NUL), and the scope
  serialization length-prefixes every variable field (so arbitrary pathspec
  bytes, including `\n`/`\t`, are unambiguous). No two distinct, schema-valid
  inputs can produce the same preimage — there is no aliasing. This is proven by
  `examples/v2-wave0-l2-digest-injectivity-fixture.py`, which constructs the
  `include: ["a","b"]` vs `include: ["a\ninclude\tb"]` reviewer cases (and the
  analogous tree-path case) and asserts the digests DIFFER under the recipes
  above.

### 7.2 Tree-identity (not commit) verifier rule (should-fix #4)

The diff endpoints and override endpoints use `git_object_name` (40-hex SHA-1 or
64-hex SHA-256). A git **commit** object ID has the **same hex shape** as a
**tree** object ID, so the schema regex cannot distinguish them. The schema
constrains the shape (lowercase hex; revision syntax like `HEAD`, `refs/...`,
`<rev>^{tree}` is rejected — those are tree-*ish*, not tree object names), and
the binding to **tree identity** is a **Wave-1 verifier rule**:

```
git cat-file -t <git_object_name> == "tree"
```

A commit-shaped object name that happens to match the regex is **rejected at
gate time** because it is not a tree object. Commit identity is **never** stored
as the coverage binding; only resolved tree object names are. (W0-L2 freezes the
field shape + this rule; the gate that runs `git cat-file` is Wave 1.)

## 8. What this contract does NOT do (Wave-0 boundaries + guardrails)

- It does **not** author the D.6 gate logic. The engine that computes the
  diff-quiet predicate and enforces `strict_p3_core AND coverage_complete`
  (`scripts/verify-d6-gate.sh`) is **Wave 1**; W0-L2 freezes the schema + the
  fixture SHAPE only.
- It does **not** edit `manifest/lifecycle-receipt-inventory.schema.yaml`. L2 is
  referenced **additively** by the receipt inventory (an optional
  `coverage_manifest_path`/ref), but that edit is applied by the inventory's
  sole writer (wt-c1-state), never from L2 (W0-T0 §2, §5, §10).
- It does **not** edit `manifest/run-state.schema.yaml` (L1) or
  `manifest/capability-record.schema.yaml` (L3), and does not duplicate L1
  run-state fields.
- It introduces **no `evidence_trust_tier`** field at any level; it changes no
  `route_trust.py` / `strict_p3_core` behavior. The coverage manifest is not
  evidence and not a strict-P3 promotion surface — it only adds closure
  strictness.
- It authors **no fixtures or verifiers this round** (Round 1 = schema + this
  contract doc only); only the fixture SHAPE is frozen by the schema.
