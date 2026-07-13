---
id: i205-sboxfs-B.1-r8-gate-adjudication
deliverable_id: i205-sboxfs
phase: B.1
role: meta-consolidator
family: claude
status: completed
---

# B.1 Round 8 — Gate Adjudication (immutable)

**B.1 CERTIFIES.** Round 8 is **MECHANICALLY VALID and UNANIMOUS**: all three counted non-author
seats landed, every mechanical check passed, and the verdict split is **3 Approve / 0 Request
changes / 0 Reject**.

**Phase C is OPEN.**

**Scope of this certification, stated exactly.** **B.1 certifies.** **Overall strict-P3 and FINAL
certification remain PENDING** — they still require **D.2**, **D.5**, the **post-board falsification
adjudication**, and **D.6**. **This adjudication does not certify the deliverable.**

**The immutable R8 intent's `strict_p3_certified: false` is NOT changed.** It is wrapper/intent
evidence and remains exactly as committed.

## Provenance

| | |
|---|---|
| Review target (frozen, rev11.5.1) | `c94e883731fd3683374d0952618c118da037825d` |
| Packet commit (direct child of target) | `319039b10212fae0052f025316c14477bf0a6994` |
| Evidence commit (direct child of packet) | `8de470484b2f60b06c5ca5c4d798309f2a2458fb` |
| Batch (wrapper-owned, auto) | `auto-i205-sboxfs-B.1-round-8` |
| Concurrent wave start | `18:54:52Z` |

## Mechanical outcome — clean

All three wrappers exited **0**, launched as **one concurrent wave**. All three artifacts are
**F35-valid** (frontmatter-first, `## Verdict` present) and **secret-scan CLEAN** under the real
`scan_text_for_secrets`.

```
verify-family-dispatch --require-complete (R8 pair) → EXIT 0
  Result: (3 completed, 0 pending)
  PASS i205-sboxfs-b1-codex-peer   — B.1-codex-peer.r8.md
  PASS i205-sboxfs-b1-gemini-align — B.1-gemini-alignment.r8.md
  PASS i205-sboxfs-b1-glm-adv      — B.1-glm-adversarial.r8.md
  verify-family-dispatch: OK — 3 dispatches verified
```

**Post-wave host pins re-verified EXACT and unchanged.** The **pre-Phase-C OPERATOR-OWNED OUTER XDG
workaround root was removed**, and the **GLM concurrency lock is absent** (the trap-safe cleanup
ran). No residue.

**To be precise:** that root is the **operator-supplied outer workaround** used to launch the
pre-Phase-C GLM wrapper process. It is **NOT** the **wrapper-owned per-capture XDG runtime root** of
R4 — **that does not exist yet and remains Phase-C product work.**

## Evidence hashes (sha256)

| Object | sha256 |
|---|---|
| Codex R8 artifact | `8a4fa2b4bb05b7ac516502bf72fe259f0700edae8c0c40105669cee3a54acbb8` |
| Gemini R8 artifact | `03780b856017b2a7b8f342a5ec01134b1aa219807d87ddfd201582491a538a9b` |
| GLM R8 artifact | `813b15555d171917643246f80db0492c5bd0830dcf9aca8780469d37beccea4e` |
| R8 dispatch result | `0957564278d9af98d299214df22161b7aed952b257d44dda2e2df47af366ff6d` |
| Lifecycle receipt inventory | `daa3366059ee4bbd7cff474e4ded512fd2f1567c4974f092743cf063ca8d6e78` |
| GLM S6a attestation sidecar | `0eba11be84bc45636d7e820bbc294cefe1cc1fc7bc6542d40c23b4ef77e80487` |

**Result rows: 24 total, 3 of them R8.** **Receipts: 21 total, 3 of them R8.** All three R8 receipts
carry the auto batch **`auto-i205-sboxfs-B.1-round-8`** and **`strict_p3_candidate: true`**. **No
sequential caveat. No fallback. No `dispatch_batch_id` on any result row** — exactly as the contract
requires (the wrapper auto-fills the batch on **receipts only**).

## Seat outcomes — UNANIMOUS

| Seat | Family | Exit | Evidence | Verdict |
|---|---|---|---|---|
| peer | codex | 0 | **direct-run** (genuine) | **Approve** |
| alignment | gemini | 0 | static-inspection (valid) | **Approve** |
| adversarial | glm | 0 | direct-run, attested, S6a bound | **Approve** |

**3 Approve / 0 dissent → UNANIMOUS → the gate OPENS.**

- **Codex** performed a **genuine direct-run**, explicitly reviewing the frozen tree at
  `c94e8837…` and **not** the later packet/current worktree — it confirmed via `git rev-parse` that
  the target and current HEAD have different tree hashes, then ran **commit-scoped** commands
  against the target.
- **Gemini** returned a valid **static-inspection** review, within its evidence cap.
- **GLM** performed exactly its **two allowed reads** and **passed S6a route-attestation binding**;
  the sidecar binds the same artifact the result row and receipt bind.

## GLM's two wording observations — NON-BLOCKING

GLM found **no blocking defect** and stated that **both corrections hold under fresh attack**. It
raised **two wording observations**, and **both are non-blocking because R4.8 explicitly qualifies
them**:

1. The artifact-integrity section calls the artifact hash and the `live_probe` hash
   "byte-for-byte and unchanged" in a context aimed at the **model-written** worker path; a reader
   who skipped the F36-qualifying clause could misread it as an invariant for **root-bearing F36**
   captures — which **R4.8 then corrects** to "final accepted **sanitized** F36 bytes".
2. The "all existing gates remain unchanged and still apply" clause refers to **gate logic**, while
   **R4.8 concedes** that feeding sanitized bytes through those unchanged gates **can flip outcomes**
   for root-bearing captures.

**Both are reconciled by the R4.8 bound and the Acceptance Criteria, and neither breaks the
contract.** GLM says so itself. **No contract change is required.**

GLM further confirms it found **no path by which raw-derived content reaches a persisted surface**
once the F36 correction is built, and that the frozen implementation's raw-stdout feed to F36 is
**an honestly-declared product gap assigned to Phase C — not a persisted leak in the promised
contract**.

## Preservation

**This adjudication commit modifies NO review-board evidence.** `review-board/` is byte-unchanged
**by this commit**, and every earlier committed byte remains intact in **Git history**.

**Stated precisely, because a blanket byte-identity claim would be FALSE.** During the **R8 wrapper
wave** the **live shared receipt inventory legitimately changed**: the wrapper added its own
**R7 receipt-row supersession fields** (`superseded_by_run_id`, `superseded_at`,
`supersession_reason`) and **appended the three R8 rows**. That is **wrapper-owned mutation,
authorized by the contract** — **no row was hand-edited**. The **R8 result** likewise gained its
three wrapper-written rows. Every **intent, prompt, capture, artifact, and S6a sidecar** for R1–R8
is preserved **byte-for-byte**, and the **R7 result remains byte-immutable**.

**No fabrication, substitution, deletion, normalization, manual artifact repair, fallback, or
same-round rerun has occurred.** All **three** R8 artifacts are copied byte-identically into
`docs/reviews/` and are the **NORMATIVE** verdict copies.

## Decision

- **Round 8 is UNANIMOUS (3 Approve). B.1 CERTIFIES.**
- **Phase C is OPEN**, and is authorized to a **FRESH Claude implementation-author session**.
- **Phase C scope is UNCHANGED and exact** — the rev11.5.1 contract, including the **mandatory R4.8
  work**: **Phase C MUST feed F36 the sanitized post-capture stdout snapshot**, preserving F36's
  algorithms, with root-bearing bytes/hashes/gate outcomes **intentionally differing**.
- **Overall strict-P3 and FINAL certification remain PENDING D.2, D.5, the post-board falsification
  adjudication, and D.6.**
- **The R8 intent's `strict_p3_certified: false` is unchanged.**

## Verdict

Unanimous — B.1 certifies; Phase C open; final certification pending D.2/D.5/post-board/D.6
