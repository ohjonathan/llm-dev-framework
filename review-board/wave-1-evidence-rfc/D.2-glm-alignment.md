---
phase: D.2
role: alignment
family: glm
deliverable_id: wave-1-evidence-rfc
status: completed
---

# D.2 Alignment Design Review — wave-1-evidence-rfc (#214)

Static inspection of `eee01b3` against B.1 target `bcf3bbe` and base
`4e3330c`. reproduction: `sha256`-walk + receipts-parse over `review-board/`
at this commit; grep/read of `scripts/llm-dev`, `scripts/dispatch-family-review.sh`,
`scripts/_lib/capture_hygiene.py`. No `/tmp`, no `mktemp`, no mutation.

## 0. Scope posture (still design-only)

Confirmed `git diff 4e3330c eee01b3 --stat` = one new 1430-line doc; **no
product code, no relocated evidence, no `verify-all` fixture, no runtime
migration as shipped**. §1 N1–N9 remain honest constraints; §12.5 keeps the
maintainer-gate (`status: design`, `ship_now: false`, `target_release:
unassigned`). §13.2 discloses fabrication-out-of-scope explicitly.

## 1. Both P1 laundering holes — genuinely closed at the acceptance criterion

I reproduced the corpus measurements exactly (file-count delta of 3/1 is the
untracked `review-board/wave-1-evidence-rfc/` lane files; the relevant
receipts/occurrence counts match): 353/353 `run_id` distinct, 1743/1743
`(run_id, slot)` distinct, 110/331 `stderr_path` rows on the empty hash,
all four derivation-critical fields present in 100% of rows.

I attacked the three barriers §4.4 claims independently.

- **Address barrier.** Tier 2–3 lookup is `(tree, logical_path)` derived from
  the receipt row's *own* provenance (§8.1 A1, §5.3 grammar). A's bytes are
  published at A's `<run_id>/…` path; B's path receives nothing absent an
  authorized publish there. Silent substitution via duplicate-content join — my
  B.1 framing — is foreclosed: the verifier no longer queries by hash.
- **Seal barrier.** `<logical_path>.evd` (§5.4) records A's `run_id`;
  serving it for B fails A7 (`E_PROVENANCE_MISMATCH`).
- **Identity barrier.** `aid = sha256(canonical(descriptor))` (§4.2/§4.3);
  the descriptor's `provenance` block inputs B's `run_id`, so `aid_A` ≠
  `aid_B` and no `aid`-keyed index can return A for B (§5.4 index).

The only residual route to satisfying a B receipt with A's bytes is an
*authorized* publisher writing B's own descriptor at B's own address — which
is fabrication, explicitly disclosed as out-of-scope in §13.2 and out of
scope for any consistency-bound design (I4 reserves authenticity to #66).
**My B.1 P1 (and codex's P1-1) are discharged.** The §4.1/§8.1 wording
"byte-equal is demoted from success criterion to necessary condition" is
the right reframe and is consistent throughout §8.1 A1–A10 + A10
(`E_AMBIGUOUS` fatal; never first-match).

## 2. The inference (corpus uniqueness → forward uniqueness) — sound but qualified

The four descriptor inputs (`run_id`, `deliverable_id`, `phase`, `round`)
are present in 353/353 rows (verified). The inference that this *needs no
restamping* (§10.2, I5) holds.

But `(run_id, slot)` uniqueness is **empirically true on today's corpus under
today's dispatch conventions, not a forward invariant enforced at
publication**. Two routes I checked:

- Normal capture path (`scripts/dispatch-family-review.sh:1459`): `capture_id`
  embeds UTC stamp + pid + `secrets.token_hex(16)` → collision-resistant by
  construction.
- **Fallback path (`scripts/llm-dev:1295`):** `run_id =
  f"{deliverable_id}-{phase}-{family}-{role}-fallback-r{receipt_round}"` —
  deterministic per tuple. A retried fallback dispatch on the same tuple
  regenerates the same `run_id`.
- `repair-redispatch` (`scripts/llm-dev:1624`) renames `run_id` in-place; a
  supersession pattern (`dispatch-family-review.sh:6443–6454`) marks old rows
  `superseded_by_run_id` rather than mutating `run_id`, so it stays safe.

For future (run_id, slot) collisions **with different bytes**: A10
(`E_AMBIGUOUS`) and §10.3 (`E_BINDING_CONFLICT`) propagate fail-closed;
the resolver never silently substitutes. For collisions **with identical
bytes**: the two descriptors are byte-identical, collapse to one `aid`, and
the duplicate's publication is a harmless re-publish (§4.1 invariant (b)).
So no laundering leaks through. The §2.1 assertion that the corpus "is
occurrence-unique" is correct as a *measurement*, but the text would benefit
from being qualified as "today's corpus under current dispatch conventions;
future collisions degrade to `E_AMBIGUOUS`/`E_BINDING_CONFLICT`, not to
silent substitution." Not a blocker; recorded as a P2 below.

## 3. Two-phase guarantee retraction — honest, complete, sufficiently scoped

P-local is provable: S2 (atomic ref transaction, §7.2 `update-ref --stdin`
with `create`/`verify`/`prepare`/`commit` — correct CAS primitives) precedes
S2d (`fsck --connectivity-only` + `rev-list --missing=print` + cat-file
re-read of every blob) precedes S3 (receipt write). The receipt is written
only after the local reachability proof completes, so "no receipt cites an
`aid` whose objects are not already reachable, durable, closure-verified"
holds under the stated `core.fsync` posture.

P-remote is conditional on `--atomic` push (S4) and is honestly scoped.
The residual dangling-receipt mode is disclosed **twice** (§7.3 crash-table
row 8 + §7.4 item 2) and is *additionally gated* by §6.3 P4 (atomic-push
probe) — a forge failing P4 fails migration entirely per §6.3 ("fails rather
than falls back"). So the residual mode is currently unreachable for
sanctioned migrations: an adopter cannot pass preflight and hit it, and
the un-passing case is non-migration. The §7.4 non-claim list (1–5) is
complete; mis-authorized GC (item 3) and incomplete closure (item 4) are
typed failures, not promises. Q3 (same-repo evidence-branch fallback) is
correctly rejected in favor of a separate evidence repository (§6.3).

## 4. Other changes verified

- §6.1 create-only publication refs + fast-forward-only index ref
  **structurally eliminate** the C1/C2 unreachability scenario I raised at
  B.1 (glm P2): C1's objects remain reachable from `refs/evidence/pub/…/C1`,
  which is never advanced or deleted outside audited GC. Generic `git gc`
  cannot collect them. **Both ends of the degradation path I identified are
  severed**: the substitution tier is gone (§8.1 rewritten), so even the
  hypothetical silent degradation has nowhere to go.
- §6.2 retracts the dangerous `+refs/evidence/*:refs/evidence/*` refspec;
  replacement `refs/evidence/*:refs/evidence/remotes/<remote>/*` is
  non-forcing + separate-destination. Correct.
- §6.3 eight-probe preflight with **failure posture** (codex's ask) is
  stated explicitly and gates migration. Verified the probes are the right
  ones for the threats the design claims (P4 atomic, P6 shallow, P7 GC,
  P8 partial).
- §7.2 S2 transaction `update-ref --stdin` block uses real primitives
  (`start`/`create`/`verify <oid>`/`update <new> <old>`/`prepare`/`commit`)
  with correct CAS semantics.
- §10.3 binding index is append-only, never writes the receipt file
  (I5-preserving), gives codex a verifiable witness without surrendering
  derivation authority. `E_BINDING_CONFLICT` is fail-closed. Idempotency
  logic (`E_PUBLICATION_CONFLICT`) closes the re-run hazard I raised at B.1
  (glm P2 on §6): a re-run that finds objects present still performs S2.

## 5. Rebuttals adjudicated

I ruled on each, with code/corpus citations where they bite me:

- **"Legacy receipts carry more than path + sha256" (A.3):** I confirmed
  `run_id` (353/353), `dispatch_id`/`capture_id` (331, 22 pre-#61 rows
  missing both — exactly as §12.2 records), `deliverable_id`, `phase`,
  `round`, `role`, `family`, `actual_executed_family`, `provider`,
  `template_id`, `started_at`, `ended_at`, `exit_code` are all present in the
  receipt rows. My B.1 framing ("legacy receipts carry path + sha256 only
  … cannot carry `(tree, path)`") was **overstated**: legacy receipts don't
  *store* an evidence-tree path, but they *determine* one via §5.3's pure
  function of fields already present — which is what lets the fix close the
  hole with no restamping. The rebuttal is **right and load-bearing**; my
  B.1 *substantive* finding (rev1 §8's "the sha256 is the join key" being
  the laundering hole in literal form) was correct and is fixed. I stand
  behind the substance and concede the framing was too strong.

- **H2 tightening rebutted (A.2):** I proposed requiring
  `(commit, tree, path)` match for the re-point. The author is correct that
  my tightening is self-defeating — if commit/tree/path already match the
  receipt already resolves and there is nothing to re-point, so the bound
  reduces H2 to a no-op on every input it exists to handle. **My *diagnosis*
  (H2 as specified is a substitution primitive) is right; my *remedy* is
  wrong.** Withdrawing H2's mutating capability entirely and redefining
  it as a non-mutating derive/report/audit tool (§15) is the correct
  resolution and also clears codex's separate N5/I5 contradiction.

- **"#129 fields live in the receipt hygiene sub-block" (A.3):** Verified
  against `scripts/_lib/capture_hygiene.py:522`: `validate_capture_hygiene`
  reads every #129 field from the `sub` argument (`truncated`,
  `original_sha256`, `marker`, `omitted_bytes`, `head_bytes`,
  `tail_bytes`, `final_uncompressed_bytes`, `retained_bytes`,
  `original_bytes`, `extension`, `committed_bytes`, `compression`) — not
  from any path-derived or identity-derived source. My B.1 framing
  ("the RFC drops every other field `validate_capture_hygiene` needs")
  was **incorrect as stated**: rev1's `evidence_id` was additive and never
  touched the sub-block. The underlying *spec* gap is real (rev1 never
  *required* the sub-block be retained or *required* the resolver invoke
  `validate_capture_hygiene` at all), and is fixed by R1/R2 + A9. (Note:
  zero rows in today's corpus carry the sub-block — verified — so this is a
  forward requirement, not a current-data concern.)

- **SHA-256 emphasis rebuff (A.4):** codex's framing of deliberate SHA-256
  collision as a real attack path is overstated; no public collision exists
  and adopter-scale adversaries won't reach one. The materially weaker
  binding is Git's own SHA-1 blob oid (SHAttered 2017). The §13.3 restatement
  (sha256 over stored bytes is authoritative; `git.blob` is a consistency
  cross-check; `object_format` recorded so a reader always knows) is
  correct. codex's *operational* requirement — collision = fatal ambiguity
  (`E_AMBIGUOUS`/`E_BINDING_CONFLICT`), never first-match — is adopted
  without reservation; I concur.

- **Zero-byte remedy rebuttal (A.2 / §13.4):** Verified 110/331 stderr
  rows on the empty-file hash. The author is right: forbidding empty blobs
  would invalidate a third of the corpus and misdiagnose the problem. The
  fix is correct — empty artifacts become ordinary artifacts with
  ordinary provenance-anchored addressing; provenance, not bytes,
  disambiguates them.

All other A.1 dispositions match my B.1 findings on the merits.

## 6. R3 — real, and the declared restriction is *almost* sufficient

Verified `scripts/_lib/capture_hygiene.py:528, 531, 540, 541, 562–565`:
`validate_capture_hygiene(sub, committed_path, content_bytes)` calls
`Path(committed_path).is_file()`, `.stat().st_size`, `.suffix`,
`is_gzip_file(p)` — i.e. it assumes a working-tree file. A resolver
returning bytes from a Git object has no such path. The blocker is API
shape, not missing metadata — exactly as stated. The author's
self-found-finding attribution is correct: neither seat raised this form.

**Sufficiency is *almost* there but under-scoped in §11's text:**

- §11 R3 (line ~922) says: "Until that entry point exists, migrating a
  **truncated** capture is **not authorized**."
- §12.2 eligibility gate (line 956) says: "every **hygiene-bearing** row
  can be validated through the R3 entry point."

§12.2 is the stricter and correct bound — A9 (§8.1) invokes
`validate_capture_hygiene` whenever a #129 sub-block is present, regardless
of `truncated`. A non-truncated hygiene-bearing row would also require the
R3 entry point at A9; §11's textual restriction ("truncated") is narrower
than §12.2's gate ("hygiene-bearing") and would, if read alone, suggest a
non-truncated hygiene-bearing row can migrate without R3 — at which point
A9 cannot run on resolved bytes and verification breaks fail-closed at the
resolver rather than at the migration gate.

**Today this is moot** (verified: 0 of 353 rows carry any #129 sub-block of
any kind), so it is purely forward-looking: R3 should be re-worded to
"hygiene-bearing capture" to match §12.2. Recorded as P2 below; does not
block the design milestone.

## 7. Residual scope discipline

- One file added at base→tip; no product code; no evidence relocation;
  no `verify-all` fixture beyond the doc; no runtime migration claimed as
  shipped.
- §13.2 discloses fabrication-out-of-scope; §17 keeps certification HELD;
  strict-P3 quorum is correctly acknowledged as structurally infeasible
  under the standing gemini 1.0.8 / 1.1.1 maintainer ruling.
- Implementation handles (§15 H1–H6) are bounded; each ships only under its
  own maintainer-gated review lifecycle.
- §16 Q1/Q3 closed; Q2/Q4/Q5/Q6 stated as genuine open questions, each
  bounded either way.

## Outstanding minor (P2 / nit)

- **P2-1 — forward-uniqueness of `(run_id, slot)` is documented as
  measurement, not invariant.** Uniqueness today (1743/1743) rests on the
  normal capture_id being collision-resistant (`secrets.token_hex(16)`)
  plus the fallback path (`scripts/llm-dev:1295`) being used at most once
  per `(deliverable, phase, family, role, round)` tuple by convention.
  §12.1 step-2 dry run / §10.3 collision refusal handle
  within-migration-run collisions; **cross-publication-run future
  collisions (e.g. retry on the fallback tuple) fall to A10 fail-closed
  propagation, not to a publication-time per-occurrence uniqueness check.**
  The §2.1 wording should explicitly defer to A10 rather than read as a
  forward guarantee. No laundering leaks through either way (different
  bytes → `E_AMBIGUOUS`; same bytes → collapse to one `aid`); the gap is
  editorial, not structural.

- **P2-2 — §11 R3's restriction wording is narrower than §12.2's gate.**
  §11 says "migrating a *truncated* capture is not authorized"; §12.2
  requires "every *hygiene-bearing* row" be validatable through the R3
  entry point. Non-truncated hygiene-bearing rows also need R3 at A9.
  Currently moot (0/353 rows carry a sub-block) but should be aligned
  to the stricter bound. Forward-looking.

Both are minor; neither blocks the design milestone. The B.1 P1 holes
are closed at the acceptance criterion; the crash-safety retraction is
honest and complete; P-local is provable as stated; the residual
dangling-receipt mode is disclosed in two places and gated by the
§6.3 preflight; the C1/C2 unreachability scenario is structurally
eliminated by create-only topology plus the removal of the substitution
tier. My B.1 framing was too strong in three places (legacy-receipt field
coverage; "#129 fields dropped" framing; H2 tightening being
self-defeating); my substantive spec-defect findings (rev1 §8 "sha256 is
the join key" + §7.1 "by content, never by location") were correct and
are fixed.

## Verdict
Concur
