---
id: i205-sboxfs-B.1-r6-failed-gate-adjudication
deliverable_id: i205-sboxfs
phase: B.1
role: meta-consolidator
family: claude
status: completed
---

# B.1 Round 6 — Failed / Incomplete Gate Adjudication (immutable)

**Round 6 did NOT reach a countable strict-P3 board.** It is preserved **failed and incomplete**.
**Phase C remains LOCKED.** The next gate is a **full fresh Round 7 of all three seats**.

**Round 6 was NEVER two approvals and NEVER a completed three-seat board.** Any such description is
false. **There is no same-round GLM retry**, and **no cross-round stitching** is permitted.

**No provider-limited fallback is claimed, requested, or authorized.**

Review target (frozen): `3d753a5f105551171e1c812d41d8dea3eb95fb77` (rev 11.3).
Wave launched from committed tip `3fe94a365643da2ad91019dc1ea3556c3879faa1`, `--round 6`, batch
`auto-i205-sboxfs-B.1-round-6`.

## Seat outcomes

| Seat | Family | Wrapper exit | Status | Evidence | Verdict | Countable |
|---|---|---|---|---|---|---|
| peer | codex | 0 | completed | **direct-run** (genuine) | **Request changes** | yes |
| alignment | gemini | 0 | completed | static-inspection | **Approve** | yes |
| adversarial | glm | **64** | **never dispatched** | **none** | **none** | **no** |

**Two of three counted seats landed. Strict-P3 requires three.** `verify-family-dispatch
--require-complete` → **exit 1**.

Captures:

- codex — `i205-sboxfs-b1-codex-peer.r6.c20260712T043830Z.66647.edb819f5a1146d4c4af2f181b1fc97f2`
- gemini — `i205-sboxfs-b1-gemini-align.r6.c20260712T043830Z.66649.d44418e6bcffca9149c1452897bd8c7a`
- glm — **none exists**

Artifact hashes (sha256):

- codex R6 — `c75ec9b3b7140572a90f532fb7374e2d18bcf875638fc7aa1bccc61ceda7bf19`
- gemini R6 — `66ab60c56b5d2402bcf61d87b6a337133bb95cb0b290af8daf3ddbc02c795397`

Both artifacts are **F35-valid** (frontmatter-first, `## Verdict` present).

## Exact causes

### Codex — completed, genuine direct-run, Request changes (a REAL contract defect)

**The execution host worked.** The seat actually ran the shell. It read the frozen tree at
`3d753a5f` via `git show` and commit-scoped `git grep` — explicitly noting the worktree HEAD had
moved past the frozen target and **refusing to use later lifecycle edits** — ran `verify-schema.sh`
and `verify-changed-path-scope.sh` (both exit 0), ran `bash -n` on both frozen dispatch scripts,
**parsed and counted the enumeration itself** (17 stated / 17 consecutively numbered / 17 distinct
`PASS xdg-isolation:` items; kickoff states 17; manifest requires `eq:17`), and constructed a
**synthetic probe** confirming the unchanged route-redaction scanner produces **zero findings** on a
generated-root-shaped literal inside a model-written verdict. Its `direct-run` label is **earned**.

**Its single blocker is a genuine contract defect, not an evidence failure, and it is ACCEPTED.**
Rev11.3 promised **absolutely** that all persisted bytes, all hashes, diagnostics, and route
evidence derive **only** from the sanitized post-capture snapshot — while the **same** contract
**preserved exact-byte** model-written artifact semantics (**`worker_file`** and **F38**). The frozen
implementation copies and hashes the **exact validated model artifact bytes**; the final artifact
hash, the F38 promoted hash, the receipt output-artifact hash, and the `live_probe` artifact hash
all bind those **final on-disk model-written bytes**, which the verifier **rehashes**. A valid
generated-runtime-root string can legally occur in a model verdict, pass the generic secret
scanner, and **change the artifact SHA if sanitized**. **Both promises could not be true at once.**

**Boundary note (rev11.4, stated by this adjudication).** The Codex artifact's wording groups
`worker_file` / F36 / F38 together; **its bytes are preserved verbatim**, but the accurate boundary
is narrower and rev11.4 states it: **F36 is CAPTURE-DERIVED** — frozen F36 promotes **raw stdout** —
so **F36's input stays INSIDE the sanitizer boundary and is sanitized before downstream use**. The
carve-out names **only model-written `worker_file` / F38 bytes**. Likewise, rev11.4 adds **no new**
generated-root-specific sanitizer or rejection predicate, and **ALL EXISTING artifact
acceptance/rejection gates remain unchanged** (F35/frontmatter, schema/shape/family/role, existing
secret scans, F36/F38 rules, verifier re-scan); the integrity bindings bind the **final ACCEPTED**
on-disk artifact bytes.

It reported **no other blocker** across the state definitions, the pipe-retention asymmetry, the
same-UID residuals, the spool modes and inheritance, `/dev/null` stdin, temporal interruption
semantics, best-effort cleanup, the marker boundary, XDG scope, fixture cardinality, or the
excluded-scope list.

**Adjudication: ACCEPTED.** Rev11.4 applies exactly the minimal correction it prescribes and nothing
more.

### Gemini — completed, valid static review, Approve

The AGY seat completed with a valid F35 artifact and an `Approve` verdict on **static-inspection**
evidence, as its evidence cap requires. It is preserved and copied. **It does not, and cannot,
cure the missing third seat.**

### GLM — NEVER DISPATCHED (orchestrator authoring defect, rc 64)

The GLM leg produced **zero provider/output-capture bytes**. **No wrapper-managed capture,
artifact, result row, receipt, or S6a route attestation exists.** The wrapper **refused the
invocation** at its **P14 model-selection-exclusion guard**, exiting **64**, **before** any provider
call:

The wrapper did, however, emit a **495-byte external P14 diagnostic** on the launcher's captured
stderr, sha256
`4d9bfc0b89dbc60fa43c64aa36d8b32bcccabb62aa3f0ad09b288df0bc525f06`. It is an **external launcher
diagnostic, NOT provider evidence**, not a capture, and not a countable artifact. Its text:

```
dispatch-family-review: refusing — cross-provider literal --model.
    orchestrator-family='claude', --family='glm', --model='glm-5.2' (literal).
```

The launch command incorrectly supplied **`--orchestrator-family claude`** together with the
**cross-family literal `--model glm-5.2`**. **This is an ORCHESTRATOR AUTHORING DEFECT in the launch
command — not a provider failure, not a host failure, not a contract failure, and not a GLM
verdict.** It is **recorded, not repaired**.

**No GLM R6 artifact exists, so no GLM R6 review copy is created.** Fabricating one, or reusing the
R5 GLM approval in its place, would be evidence laundering and is forbidden.

Because no R6 GLM result row was written, the R6 GLM row remains the **R5-seeded** row, so
`require-complete` **correctly fails closed** on `artifact_path .r5.md != expected .r6.md`.

## Verifier outcome

```
verify-family-dispatch --require-complete (R6 pair) → EXIT 1
  FAILED — 1 violation(s) across 3 dispatches
  PASS i205-sboxfs-b1-codex-peer   — artifact B.1-codex-peer.r6.md
  PASS i205-sboxfs-b1-gemini-align — artifact B.1-gemini-alignment.r6.md
  FAIL i205-sboxfs-b1-glm-adv      — artifact_path '…B.1-glm-adversarial.r5.md'
                                      != expected '…B.1-glm-adversarial.r6.md'
```

## Host pair integrity

The Codex app CLI / adjacent-host pair hashes and **strict** signatures were rechecked
**immediately before and immediately after** the wave. **Both UNCHANGED**, both strict
verifications passed, team `2DC432GLL2`. **No abort condition arose.** The durable Homebrew defect
remains routed around, not repaired; `CODEX_CODE_MODE_HOST_PATH` was never set.

## Receipts

The wrapper appended **two** round-6 receipts — codex and gemini, both `strict_p3_candidate: true`,
each superseding **its own R5 capture**. **15 receipts total.** **No GLM receipt exists** for round
6, and none was fabricated.

## Supersession for the future Round 7 (exact)

| Family / role | R7 receipt/result supersedes | Why |
|---|---|---|
| codex / peer | **R6** | R6 codex landed |
| gemini / alignment | **R6** | R6 gemini landed |
| glm / adversarial | **R5** | **R6 GLM does not exist — R6 is skipped entirely** |

## Preservation

Nothing wrapper-created is modified. Preserved byte-for-byte: every R1–R6 artifact, prompt capture,
raw/stderr/log capture, result row, receipt, S6a attestation sidecar, historical snapshot, and prior
control record.

**No fabrication, substitution, deletion, normalization, manual artifact repair, fallback, or
same-round rerun has occurred.**

Both valid R6 artifacts — the Codex **Request changes** and the Gemini **Approve** — are copied
byte-identically into `docs/reviews/`. **No GLM R6 copy exists or may be created.**

## Decision

- **Round 6 is preserved FAILED and INCOMPLETE.** It is not "pending", not "two approvals", and not
  a completed three-seat board.
- **The Codex blocker is ACCEPTED as a real contract defect.** **rev11.4** applies the narrow
  correction (**R4.6**) and nothing beyond it.
- **Phase C remains LOCKED.**
- **The next gate is a full fresh Round 7** — all three seats, concurrent, against the **rev11.4
  control commit**, with **no cross-round stitching** and **no provider-limited fallback**.
- **Round 7 is NOT prepared or dispatched by this commit.**

## Verdict

Failed / incomplete gate — Codex blocker accepted; rev11.4 issued; Phase C locked; Round 7 required
