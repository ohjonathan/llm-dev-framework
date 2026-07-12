---
id: i205-sboxfs-B.3-canonical-verdict
deliverable_id: i205-sboxfs
phase: B.3
role: meta-consolidator
family: claude
status: completed
---

# B.3 Canonical Verdict — i205-sboxfs (living; Round 3 body + Rev 11 adjudication)

> **Status.** The Round-3 body below is preserved **verbatim** and snapshotted byte-identically at
> `docs/reviews/i205-sboxfs-B.3-canonical-verdict.r3.md`. **Round 3 is preserved and superseded**
> (2 Approve / 1 Request changes) and is **not** the gate. **Round 4 is the normative final B.1
> round**; its unanimity is the Phase-C gate. Round 4 is **not routed**. The Rev 11 adjudication of
> the Round-3 blockers is appended at the end of this document.

**Round 3** reviewed the rev10.2 contract at frozen control HEAD `3bc14fc5`. Rounds 1 and 2 are
superseded audit evidence, preserved byte-identically; the pre-r3 living disposition (which records
the rev3–7 scope expansion and the rev9 rejection) is retained at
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

---

## Rev 11 adjudication (control-plane; appended after the round-3 snapshot)

The round-3 canonical body above is preserved verbatim and snapshotted byte-identically at
`docs/reviews/i205-sboxfs-B.3-canonical-verdict.r3.md`. **Round 3 is preserved and superseded**
(2 Approve / 1 Request changes). **Round 4 is now the normative final B.1 round**; its unanimity
is the Phase-C gate. Round 4 is **not routed** by this revision.

Rev 11 applies the independent adjudication of the three round-3 codex blockers **within the exact
Move-1 scope** — no cgroups or process-tree enumeration, no projections/transactions/read-only
policy, and no change to existing argv, configuration-discovery inputs, fallback, F36/F38, locks,
or schemas beyond what the charter already authorizes.

### CX3-1 — ACCEPTED. "Proven quiescence" is withdrawn.

The phrase over-claimed and is **removed everywhere**. Two states replace it, and **neither proves
tree-wide descendant termination**:

- **`managed-group-drained`** — the original process group returns `ESRCH`.
- **`capture-stable`** — pipe **EOF** + **direct-child reap** + **matched nonce acknowledgement** +
  original-PGID **`ESRCH`**.

The mechanism that makes this load-bearing rather than cosmetic: **capture storage is inaccessible
to the child**. The child gets **only the stdout/stderr pipe write ends** and **no path to any
capture file**; the supervisor drains the pipes into **immediately-unlinked** temporary file
descriptors, so the capture has **no name** an escaped same-UID descendant could reopen after EOF.
Consequently an **escaped descendant retaining a capture pipe prevents EOF**, `capture-stable` is
never reached, and the wrapper **fails closed**. A **detached descendant that closes the pipes but
retains an XDG path** is recorded as an **explicit residual risk — not a solved condition**.

### CX3-2 — ACCEPTED. Interruption and residue claims are bounded in time and property.

- A caught signal, or a failure to reach `capture-stable`, **before the first persistence write**
  ⇒ **no capture-derived persistence**.
- **`SIGKILL` to the wrapper is uncatchable**; if it arrives **after persistence begins**, **no
  rollback is promised** and a **sanitized prefix may remain**.
- A **supervisor-issued `SIGKILL` to the child process group** is a **distinct** event; processing
  **may continue** after `capture-stable`.
- The root is created `0700`, but residue is **left as-is** and may later be **renamed or
  chmodded**. The contract now says **"best-effort residue may remain"** and **never** "private
  mode-0700 residue preserved". Cleanup is **best-effort**, not "safe": it **aborts and leaves
  residue** on ambiguity, **repopulation**, or a **non-empty directory**.

A compact temporal/failure table is added to the spec, and the fixture assertions match it.

### CX3-3 — SPLIT: one half is a **misread**; the other half is ACCEPTED.

**The `XDG_CONFIG_HOME` half is rejected as a misread of the contract, and this adjudication is
recorded explicitly.** Rev 10.2 rebinds **only** `XDG_DATA_HOME` and `XDG_STATE_HOME`
(`docs/specs/i205-sboxfs-spec.md`, R4 environment bullet); `HOME`, `XDG_CONFIG_HOME`, and
`XDG_CACHE_HOME` **remain real and are never set, cleared, or rebound**. Configuration discovery is
therefore genuinely unchanged. The contract now carries the exact statement:

> The only child-environment rebinding is `XDG_DATA_HOME` and `XDG_STATE_HOME`, as chartered. The
> wrapper does not set, clear, or rebind `HOME`, `XDG_CONFIG_HOME`, or `XDG_CACHE_HOME`; existing
> argv and configuration-discovery inputs remain unchanged.

**The marker half is ACCEPTED.** Verifier-side *presence* is not enforceable without a
discriminator, and none is added. The contract now carries the exact statement:

> Producer MUST emit both exact redacted markers on every newly produced OpenCode result and
> appended receipt. Verifier enforces only pair atomicity/exact values when either key is present;
> rows with neither remain historical-compatible because no age discriminator. No discriminator
> added.

The fixture plan **generates a new result and receipt and asserts both exact markers**, while
retaining the partial-marker, wrong-value, and historical-neither cases.

### Also accepted

The sanitizer boundary now explicitly includes the **OpenCode `--version` probe output** and the
**supervisor diagnostics**; **all hashes are derived from sanitized bytes**; and **route evidence is
sanitized before persistence**.

**Phase C remains locked** pending a unanimous **Round 4**. Rev 11 is **not** route authorization.

### Rev 11.1 — control-only terminology correction

Rev 11 adopted `capture-stable` / `managed-group-drained` but left four **active** surfaces still
asserting categorical "safe cleanup", plus three generic/quiescence names in the manifest. Those
are corrected:

- the spec's rev-note and helper-seam description, and the kickoff's two helper-seam bullets, now
  read **"enables identity-checked, fd-rooted, no-follow, best-effort capture/runtime cleanup after
  `capture-stable`"** — the word *safe* is withdrawn;
- the manifest's cardinality name now says **"best-effort cleanup after capture-stable"**, its
  supervisor name says **"supervisor/capture-stability"**, and its falsification guard says
  **"before capture-stable"** rather than "without proven quiescence";
- kickoff § 3b step 4 now says **"Commit the r4 evidence promptly"** (it incorrectly said r3).

**Scope of the absence claim.** The active rev11.1 contract — spec, kickoff, manifest — contains
**no affirmative** "safe cleanup", "proven quiescence", or "private mode-0700 residue preserved"
claim. **Historical surfaces intentionally retain those terms as evidence and are not rewritten:**
the byte-identical Round-3 snapshot (`…-B.3-canonical-verdict.r3.md`), the verbatim Round-3 body in
this document, and prior tracker rows. History is preserved, not falsified.

Counts unchanged (`xdg-isolation` 10, `supervisor` 10). No other contract change. **Round 4 is not
routed.** Phase C remains locked.
