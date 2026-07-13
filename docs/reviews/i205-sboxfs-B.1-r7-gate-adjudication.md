---
id: i205-sboxfs-B.1-r7-gate-adjudication
deliverable_id: i205-sboxfs
phase: B.1
role: meta-consolidator
family: claude
status: completed
---

# B.1 Round 7 — Gate Adjudication (immutable)

**Round 7 is MECHANICALLY VALID but NON-CERTIFYING.** All three counted seats landed, all evidence
verifies, and `require-complete` exits **0** — but the board is **NOT UNANIMOUS**: **2 Approve
(Gemini, attested GLM) / 1 Request changes (Codex, direct-run)**.

**Mechanical completeness is NOT unanimity and NOT certification.** **Phase C remains LOCKED.**

**Both Codex findings are ACCEPTED as REAL contract defects** (two independent audits concur). They
are corrected by **rev11.5**. A **full fresh Round 8** of all three seats is required. **No
same-round retry. No cross-round stitching. No provider-limited fallback.**

## Provenance

| | |
|---|---|
| Review target (frozen) | `01b483b104679d329c21eec062dc62c9f70ecd9f` (rev11.4) |
| Packet commit (direct child of target) | `2461c8739265500d3d085196c0c5d484334f9aa3` |
| Evidence commit | `dd7bbed91ca86196f132f0dc1bcdbf3428620ac3` |
| Batch (wrapper-owned, auto) | `auto-i205-sboxfs-B.1-round-7` |

## Mechanical outcome — clean

All three wrappers exited **0**. The Codex post-wave binary pins re-verified **0** (unchanged). **No
lock residue and no XDG residue** remained. All three artifacts are **F35-valid**.

```
verify-family-dispatch --require-complete (R7 pair) → EXIT 0
  Result: (3 completed, 0 pending)
  PASS i205-sboxfs-b1-codex-peer   — B.1-codex-peer.r7.md
  PASS i205-sboxfs-b1-gemini-align — B.1-gemini-alignment.r7.md
  PASS i205-sboxfs-b1-glm-adv      — B.1-glm-adversarial.r7.md
```

## Evidence hashes (sha256)

| Object | sha256 |
|---|---|
| Codex R7 artifact | `3ed48c8c8e59fb6116316bf23f855c3279d60d47ea2cd2121c2e6216aa17b1bc` |
| Gemini R7 artifact | `0204c45433451a577564e1871d1aeb06f043fb0f148ee4002b9ac87fa816129e` |
| GLM R7 artifact | `cc1f5ceb4a9fbd9b9edb6cdad14d7bf02ef8d763bac30d6729b10df9e2163724` |
| R7 dispatch result | `7410c66193e55da934170fe154f551f9817cfbc860df34bef589fa3da429cf50` |
| Lifecycle receipt inventory | `cae81a3205187fa5afbfaeb24a0f53e7921b30c46421bd6c75ede68068c0460e` |
| GLM S6a attestation sidecar | `904d504d5a36029d8e6b1145eaaec150989570098537e64cc8a2675d66b27102` |

**Receipts: 18 total, three of them R7** (codex/peer, gemini/alignment, glm/adversarial). All three
carry the auto batch **`auto-i205-sboxfs-B.1-round-7`**, all three are **`strict_p3_candidate:
true`**, and **none** carries a sequential caveat or any fallback. The GLM **S6a sidecar** binds the
**same artifact** the result row and receipt bind.

## Seat outcomes

| Seat | Family | Exit | Evidence | Verdict |
|---|---|---|---|---|
| peer | codex | 0 | **direct-run** (genuine) | **Request changes** |
| alignment | gemini | 0 | static-inspection | **Approve** |
| adversarial | glm | 0 | direct-run, attested | **Approve** |

**2 Approve / 1 Request changes → NOT unanimous → the gate does not open.**

The Codex seat genuinely executed against the frozen target, stating it reviewed
`01b483b1…` and **not** the later packet/evidence HEAD, and running `git rev-parse`, `git ls-tree`,
`git diff`, commit-scoped `git grep`, repeated `git show <target>:<file>`, and `bash -n` over both
frozen script blobs.

## Finding 1 — ACCEPTED: the bounded raw local-class decision contradicts snapshot-only derivation

**The contradiction, exactly.** R2/R3 **require** the two raw local passes — Bun/SQLite markers, then
the capture-bound filesystem signature — to consume **raw** captures and **bind the local class
before sanitization**. But R4.2/R4.6 say **every** capture-derived **metadata field** derives **only**
from the sanitized snapshot, and that capture-derived inputs are sanitized **before any downstream
use**.

The persisted **`opencode_dispatch_failure_class`** is capture-derived **metadata whose VALUE
necessarily depends on the pre-sanitization generated-root literal**. It **cannot** be derived only
from the sanitized snapshot. Codex confirmed the frozen data flow: classification consumes raw
stdout/stderr, sanitization follows, and the class is then serialized.

**This is a genuine contradiction in the contract, not in the product.** The product already makes
the local decision before the sanitizer; **rev11.5 is a wording reconciliation only for this
finding.** See rev11.5 correction 1.

## Finding 2 — ACCEPTED: "no F36 product behavior changes" is too broad

**The contradiction, exactly.** rev11.4 correctly classifies **F36 as capture-derived** and requires
its input to be **sanitized before downstream use** — then **falsely** promises **no F36 / no product
behavior changes**.

Frozen F36 **hashes stdout**, **writes accepted raw/normalized stdout bytes**, and **hashes the
promoted artifact**. Sanitizing a **root-bearing** stdout capture before F36 **necessarily changes
the promoted bytes and hashes**, and may change later existing-gate outcomes. **Both cannot be
true.**

The defensible promise — and the one rev11.5 adopts — is that F36's **selection, shape validation,
normalization, and promotion ALGORITHM are unchanged** while it **consumes the sanitized snapshot**,
and that **byte and hash behavior for root-bearing captures INTENTIONALLY CHANGES**. See rev11.5
correction 2.

## What Codex found sound

The **four named integrity bindings are sound**: F38 hashes the same validated buffer it writes; its
hash must equal `artifact_sha256`; the verifier rehashes the final artifact; lifecycle verification
rehashes and cross-checks the receipt output hash; and route-attestation validation binds the
`live_probe` artifact hash transitively to that same rehashed artifact.

**No additional blocker** was found in the artifact-gate carve-out, marker pair semantics, process
state definitions, the escape asymmetry, same-UID residuals, XDG scope, temporal bounds, best-effort
cleanup, fixture cardinalities, or scope discipline. Codex explicitly confirms **no active generic
promise that model-written artifacts are never rejected remains**, and that the old absolute claims
in the living canonical verdict read as clearly historical.

## Preservation

Nothing wrapper-created is modified. Preserved byte-for-byte: every R1–R7 intent, result, prompt,
raw/stderr/log capture, artifact, receipt, and the GLM S6a sidecar.

**No fabrication, substitution, deletion, normalization, manual artifact repair, fallback, or
same-round rerun has occurred.**

All **three** valid R7 artifacts — **including the Codex Request changes** — are copied
byte-identically into `docs/reviews/`. A negative verdict is still lifecycle evidence.

## Supersession for the future Round 8

| Family / role | R8 supersedes |
|---|---|
| codex / peer | **R7** |
| gemini / alignment | **R7** |
| glm / adversarial | **R7** |

All three logical dispatch ids advance **R7 → R8**. **The wrapper owns every backlink.**

## Decision

- **Round 7 is preserved MECHANICALLY VALID but NON-UNANIMOUS and NON-CERTIFYING** (2 Approve /
  1 Request changes). Mechanical completeness is **not** certification.
- **Both Codex findings are ACCEPTED as real.** **rev11.5** applies exactly the two corrections and
  nothing more.
- **Phase C remains LOCKED.**
- **A full fresh Round 8 of all three seats is required** against the **rev11.5 control commit**,
  with **no same-round retry**, **no cross-round stitching**, and **no provider-limited fallback**.
  **No R7 approval carries over.**
- **Round 8 is NOT prepared or dispatched by this commit.**

## Verdict

Mechanically valid but non-certifying — both findings accepted; rev11.5 issued; Phase C locked;
Round 8 required
