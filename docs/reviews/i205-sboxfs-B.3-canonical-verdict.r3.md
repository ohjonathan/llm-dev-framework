---
id: i205-sboxfs-B.3-canonical-verdict
deliverable_id: i205-sboxfs
phase: B.3
role: meta-consolidator
family: claude
status: completed
---

# B.3 Canonical Verdict — i205-sboxfs (Round 3, normative)

**Round 3 is the normative final B.1 round.** It reviewed the rev10.2 contract at frozen
control HEAD `3bc14fc5`. Rounds 1 and 2 are superseded audit evidence, preserved
byte-identically; the pre-r3 living disposition (which records the rev3–7 scope expansion and
the rev9 rejection) is retained at
`docs/reviews/i205-sboxfs-B.3-canonical-verdict.pre-r3.md`, and the r1/r2 consolidations at
`…-B.3-canonical-verdict.r1.md` / `.r2.md`.

## Board cardinality

Three counted non-author families, all external, all wrapper-dispatched with `--round 3` on the
round-1/round-2 dispatch ids, so every supersession link and receipt backlink is wrapper-owned.
No provider-limited fallback; `fallback_models: []` on every row.

| Family | Role | CLI / model | Result | Verdict |
|---|---|---|---|---|
| codex | peer | codex / auto | completed (exit 0) | **Request changes** |
| gemini | alignment | AGY / auto | completed (exit 0) | Approve |
| glm | adversarial | OpenCode / `glm-5.2`, attested `neuralwatt-opencode-glm-5-2-v1` | completed (exit 0) | Approve |

The Claude author family holds no counted seat.

`verify-family-dispatch --require-complete` on the r3 pair exits **0** (3 completed, 0 pending,
3 PASS). All three r3 receipts carry `strict_p3_candidate: true` and `supersedes_run_ids`
backlinks. All three r3 artifacts scan redaction-clean. Every leg landed on its **first**
attempt — no same-family retry was needed.

## Canonical disposition

**Request changes.** The board is **not unanimous**, so **Phase C remains locked**.

**What all three seats agree on.** The **scope reset is accepted**. Codex states plainly that
"the scope reset is consistent with the stated Move-1 charter", that "no charter requirement
appears missing", and that **CX-1 is legitimately closed by withdrawing the adopter-file
guarantee** — issue #205 does not oblige the wrapper to scan, rewrite, quarantine, or delete
model-created files, `worker_file` outputs, or F36/F38 artifacts. Codex also finds the
**classifier sound** (capture-bound path equality rejects foreign roots, case changes,
prefixes, suffixes, and sibling paths while accepting a genuine denial; scoped
case-insensitivity preserves path sensitivity) and the **local precedence implementable and
consistent**. Gemini and GLM approve with no substantiated defect.

The rev3–7 expansion and the rev9 read-only design are therefore settled: they are gone, and
their absence is not contested by any seat.

**What blocks.** Codex preserved three findings, all against **claims the contract makes that
the implementation cannot actually enforce**. They are adjudicated **real and accepted**.

### CX3-1 — original-PGID exhaustion is not descendant quiescence. ACCEPTED.

The proof triple (nonce-bound acknowledgement + direct-child reap + original-PGID `ESRCH`)
proves three *narrower* facts than "the capture tree is quiescent". A descendant can call
`setpgid()` into a new group within the same session, or `setsid()` into a new session, and
then **outlive the original PGID's disappearance while still holding the generated paths or
open directory descriptors**. Because OpenCode is deliberately **not** constrained to read-only
operation under rev 10 (that design was rejected as unenforceable), it may spawn tool or shell
subprocesses — so this is not hypothetical.

The supervisor does close the three ordinary **in-group** windows: an early signal before PGID
publication, Bash trap delivery via the backgrounded wait, and same-group survivors after the
leader exits. It does **not** close the **out-of-group / out-of-session** case. Fd-rooted
no-follow deletion prevents symlink traversal but **does not make concurrent deletion
quiescent**.

Rev 10.2 must either provide a defensible **tree-wide containment or quiescence** mechanism, or
**fail closed — deleting nothing and persisting nothing — whenever full capture-tree quiescence
cannot be established**. Renaming original-PGID exhaustion as "proven quiescence" is not
acceptable.

### CX3-2 — `SIGKILL` and residue guarantees need temporal and property qualification. ACCEPTED.

- **Zero-persistence is only true before the persistence commit point.** A process cannot react
  to `SIGKILL`; an unconditional "persist nothing capture-derived" guarantee across an
  interruption *during or after* multi-surface persistence would require exactly the
  transactional machinery rev 10.2 **expressly excludes**. The claim must be temporally bounded.
- **`0700` is a creation-time property, not an invariant.** An unconstrained same-UID child that
  receives the root path can `chmod` or rename the directory before the wrapper is killed. The
  honest bound is that the wrapper *creates* a private root and *may* leave **best-effort**
  residue — it cannot promise that all `SIGKILL` residue still carries its original mode.

### CX3-3 — two compatibility boundaries need exact wording. ACCEPTED.

- **XDG rebinding is an intentional environment change.** If a generated binding were
  `XDG_CONFIG_HOME`, global configuration discovery would **necessarily change** and could not
  simultaneously be described as "config discovery unchanged". It must be documented as the
  **chartered exception**, without reviving any rejected configuration projection. (Rev 10.2
  rebinds only `XDG_DATA_HOME`/`XDG_STATE_HOME` and leaves `XDG_CONFIG_HOME` real — the wording
  must say so **precisely** rather than resting on a blanket "unchanged" claim.)
- **Optional-pair atomicity is enforceable; new-row *presence* is not.** Without a durable
  discriminator the verifier can enforce "neither marker, or both with the exact redacted
  value", but **cannot distinguish a defective new row carrying neither marker from a historical
  row**. Presence on newly produced captures must be enforced by **producer tests** (or an
  already-existing discriminator) — not claimed as a verifier guarantee. This must **not** become
  a pretext to reintroduce the rejected R30-B discriminator.

### Also noted

Codex confirms the sanitization categories are complete **provided** version-probe and
supervisor diagnostics are included, persisted hashes are computed from **sanitized** bytes, and
route evidence is sanitized **before** persistence. Those three conditions should be made
explicit rather than implied.

## Evidence caveat (recorded)

The codex leg declared `evidence_cap: direct-run` but its shell could not start (code-mode host
unavailable), so it did not run the git/schema/scope commands. Its review is
**static-inspection in substance**, and it says so honestly. The orchestrator ran those commands
directly and they pass. This is the **third consecutive round** in which the codex seat could
not execute a shell — a substrate limitation worth surfacing to the Meta Orchestrator. The
findings themselves are specification-level and stand on their own.

## Disposition

**Request changes. Phase C stays locked.** The scope reset, the CX-1 closure, the classifier,
and the sanitization boundary are accepted. The supervisor's quiescence claim, the
`SIGKILL`/residue guarantees, and the two compatibility wordings must be narrowed to what the
implementation can actually enforce — **without** reintroducing any rejected transaction,
projection, read-only, or discriminator machinery.

Submitted for **Meta adjudication**. No Phase C work is performed.

## Verdict

Request changes
