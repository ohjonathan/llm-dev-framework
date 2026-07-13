---
id: i205-sboxfs-B.3-canonical-verdict
deliverable_id: i205-sboxfs
phase: B.3
role: meta-consolidator
family: claude
status: completed
---

# B.3 Canonical Verdict — i205-sboxfs (living; Round 3 body + Rev 11-series adjudication)

> **Status.** The Round-3 body below is preserved **verbatim** and snapshotted byte-identically at
> `docs/reviews/i205-sboxfs-B.3-canonical-verdict.r3.md`. **Round 3 is preserved and superseded**
> (2 Approve / 1 Request changes) and is **not** the gate. **Round 4 was the intended final gate: it
> EXECUTED and FAILED** (only 1 of 3 counted seats landed — see the Round-4 failed-gate section
> below), so it is preserved **failed and non-countable**. **Round 5 then EXECUTED and completed
> mechanically (3/3 seats, require-complete exit 0) but was NOT UNANIMOUS — 2 Approve / 1 Reject —
> and is therefore NON-CERTIFYING.** **Round 6 then EXECUTED and FAILED / did not complete its gate**
> (`require-complete` exit 1): the codex seat completed with **genuine direct-run** evidence and
> returned **Request changes** on one **real contract defect** (**accepted**, and corrected by
> **rev11.4**); the gemini seat completed a valid static review and returned **Approve**; and the
> **GLM seat was NEVER DISPATCHED**. **Round 6 was never two approvals and never a completed
> three-seat board.** **Round 7 then EXECUTED and was MECHANICALLY VALID but NON-CERTIFYING**
> (3/3 seats, `require-complete` exit 0 — but **2 Approve (gemini, attested GLM) / 1 Request changes
> (codex, direct-run)**). **Mechanical completeness is NOT unanimity and NOT certification.** **Both
> codex R7 findings are ACCEPTED as real** and corrected by **rev11.5**. **Round 8 then EXECUTED and
> was UNANIMOUS — 3 Approve / 0 dissent.** **B.1 CERTIFIES and Phase C is OPEN.** The **CURRENT ACTIVE CONTRACT is rev11.5.1** (a precision
> correction of rev11.5, which superseded rev11.4). **rev11.4 and rev11.5 are SUPERSEDED.** **The
> NORMATIVE verdict copies are the three `.r8` ones.** **Overall strict-P3 and FINAL certification
> remain PENDING D.2, D.5, the post-board falsification adjudication, and D.6.** The Rev 11 adjudication of
> the Round-3 blockers — the **Rev 11-series adjudication** (rev 11, 11.1, 11.2, 11.3) — is
> appended at the end of this document, followed by the **Round-6** and **rev11.4** sections.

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

## Rev 11-series adjudication (control-plane; appended after the round-3 snapshot)

The round-3 canonical body above is preserved verbatim and snapshotted byte-identically at
`docs/reviews/i205-sboxfs-B.3-canonical-verdict.r3.md`. **Round 3 is preserved and superseded**
(2 Approve / 1 Request changes). **At the time of this revision, Round 4 was the intended normative
final B.1 round; its unanimity was the intended Phase-C gate.** **Round 4 subsequently ROUTED and
FAILED its gate** (1 of 3 counted seats); Phase C **was LOCKED** at that point, and **Round 5** was
then named the normative final round, the strict reroute, and the gate. *(Historical. **Round 8 has
since executed and was UNANIMOUS — B.1 CERTIFIES and PHASE C IS OPEN.**)*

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

The child is given **no capture pathname**. The supervisor's temporary spool descriptors are
**either never linked, or unlinked before the child is spawned** (`st_nlink == 0` at spawn) — the
contract does **not** imply a creation pathname always existed. They are **mode 0600**, carry
**`FD_CLOEXEC`**, and are **non-inheritable**. **No spool descriptor is inherited.** Among
capture-storage descriptors, only the **stdout/stderr pipe write ends** are passed; **existing stdin
handling remains unchanged**. This removes ordinary pathname-based reopen and accidental descriptor
inheritance — **defense in depth, NOT a same-UID security boundary**.
*(See the Rev 11.2 correction below: the original rev-11 wording claimed the capture was
"inaccessible to the child" and that an escaped same-UID descendant could not reopen it. That was
an overclaim and is withdrawn.)*

The rule that **does** hold: an **escaped descendant retaining a capture pipe prevents EOF**,
`capture-stable` is never reached, and the wrapper **fails closed**. A **detached descendant that
closes the pipes but retains an XDG path** remains an **explicit residual risk — not a solved
condition**.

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

### Rev 11.2 — anonymous-spool overclaim withdrawn

Rev 11 asserted that capture storage is **"inaccessible to the child"** and that immediate
unlinking prevents an escaped same-UID descendant from reopening or modifying the spool. **That is
false and is withdrawn from every active surface.**

Immediate unlinking is **not a portable same-UID isolation mechanism**. On hosts permitting
cross-process descriptor discovery or duplication — on Linux, subject to ptrace/LSM policy, via
`/proc/<pid>/fd`, `pidfd_getfd`, or `ptrace` — a **hostile same-UID escaped descendant may still reach an
open spool descriptor**. No portable in-scope mechanism can make a categorical same-UID isolation
claim, and this slice adds **no** cgroups, prctl/ptrace policy, process-tree enumeration, privilege
separation, sandboxing, or platform-specific containment.

**The precise bound now in force:**

- the child is given **no capture pathname**, and **no spool pathname enters argv or the
  environment**; the supervisor's spool descriptors are **either never linked or unlinked before
  child spawn** (`st_nlink == 0` at spawn — the spec does **not** assert a pathname always first
  existed; where a creation pathname existed it is absent before spawn and reopening it fails, and a
  never-linked spool has no creation pathname), are **mode 0600**, carry **`FD_CLOEXEC`**, and are
  **non-inheritable**; **no spool descriptor is inherited** — among capture-storage descriptors only
  the **stdout/stderr pipe write ends** are passed, and **existing stdin handling remains
  unchanged**; spool fds are **closed promptly after
  their final processing read** (hygiene only — **not** claimed to defeat `ptrace` or a **prior
  hostile duplicate**);
- behavior is **not gated on `/proc` denial**: an optional Linux probe may **report** host policy,
  and **either outcome is portable and acceptable**;
- this removes **ordinary pathname-based reopen** and **accidental descriptor inheritance** — it is
  **defense in depth, NOT a same-UID security boundary**;
- **cross-process-FD access** and **hostile same-UID supervisor-memory/process tampering** are
  **explicit residual risks outside Move-1**; **`capture-stable` does not attest spool integrity
  against them**;
- the valid rule is preserved: an **escaped descendant retaining a capture pipe prevents EOF**, so
  `capture-stable` is not reached and the wrapper **fails closed**;
- the other residual is preserved: a **detached descendant that closes the pipes but retains an XDG
  path**;
- after `capture-stable`, classification and sanitization operate on **one wrapper-owned
  post-capture snapshot**; all persisted bytes, hashes, diagnostics, and route evidence derive
  **only from the sanitized snapshot**, and **the spool is not reread for persistence** — ordinary
  deterministic processing for **reproducibility**, explicitly **not** described as, and not
  providing, **integrity against a hostile same-UID actor**.

Lifecycle contradictions are also reconciled: the kickoff's normative final verdict copies are the
**`.r4`** ones; the tracker's early B.1 r3 placeholder rows are marked as placeholders superseded by
the completed r3 rows; the Phase C row is locked on **r4** unanimity; and the B.3 r3 row is labeled
**superseded**, naming the immutable `.r3` snapshot for its frozen disposition and distinguishing
this living unsuffixed document.

Counts rebalanced and mechanically consistent: `xdg-isolation` **17**, `supervisor` **10**.

Historical note, in plain sequence. At the time of this revision, Round 4 was not yet routed. Round 4
has since routed and **FAILED its gate**. Round 5 then routed as the strict reroute and **completed
NON-UNANIMOUSLY** — 2 Approve, 1 Reject — so it is **non-certifying**. Round 6 was then named the
gate, and it has since executed and **FAILED / not completed** its gate. At that revision **Round 7**
was named as the next gate. Round 7 has since executed and was **mechanically valid but
NON-CERTIFYING**. At that revision the next gate was then named **ROUND 8**. The sentences above are
time-relative historical statements, not current instructions. **The CURRENT authority is
rev11.5.1.** **Round 8 has since executed and was UNANIMOUS — 3 Approve / 0 dissent. B.1 CERTIFIES and PHASE C IS OPEN.** Final certification remains **pending D.2, D.5, the post-board falsification adjudication, and D.6.**

### Rev 11.3 — precision corrections (SUPERSEDED by rev11.4 — NOT the current contract)

Bounded precision fixes only; **no semantic addition**.

- **Fixture cardinality is 17.** The spec Acceptance Criteria said 10 and this document's Rev-11.2
  note said 14; both now read **17**, matching the spec enumeration, kickoff, manifest (`eq:17`), and
  tracker. Historical Rev-11.1 counts of 10 remain as historical record.
- **Spool creation modes.** Spool descriptors are **either never linked, or unlinked before child
  spawn** (`st_nlink == 0` at spawn). The contract no longer implies a creation pathname always
  existed. **Where a creation pathname existed, it is absent before spawn and reopening it fails; a
  never-linked spool has no creation pathname.** Mode `0600`, `FD_CLOEXEC`, and non-inheritability
  remain normative.
- **Inheritance wording qualified.** Existing stdin handling deliberately supplies `/dev/null`, so
  "only the pipe write ends are inherited" was too absolute. The active wording is now: **No spool
  descriptor is inherited. Among capture-storage descriptors, only the stdout/stderr pipe write ends
  are passed; existing stdin handling remains unchanged.** **Stdin behavior is not changed.**
- **`pidfd` → `pidfd_getfd`** on every active surface — the imprecise facility name is replaced with
  the actual descriptor-duplication syscall. Historical rejected rows are unchanged.
- **Rev 11.2 is superseded by rev 11.3** as the living status; the active-contract label reads
  **rev11.3**.

The verbatim Round-3 body and the byte-identical `.r3` snapshot are **not** rewritten. **Round 4
subsequently ROUTED and FAILED its gate** (1 of 3 counted seats — see the next section); it is
preserved **failed and non-countable**. **Phase C remains LOCKED.** *(Historical: at that revision Round 7 was named as the next gate. Round 7 has since executed and was **mechanically valid but NON-CERTIFYING**. **Round 8 has SINCE executed and was UNANIMOUS: B.1 CERTIFIES and Phase C is OPEN. The CURRENT authority is rev11.5.1.** This is a time-relative historical statement, not a current instruction.)*

---

## Round 4 — FAILED GATE (preserved, non-countable)

**Round 4 did not reach a countable strict-P3 board.** Full detail:
`docs/reviews/i205-sboxfs-B.1-r4-failed-gate-adjudication.md` (immutable).

| Seat | Exit | Wrapper status | Countable |
|---|---|---|---|
| codex peer | 1 (account usage limit; empty stdout, no artifact, no receipt) | failed | **no** |
| gemini alignment | 0 CLI, but **F35 fails** — two narration lines precede the frontmatter | failed | **no** |
| glm adversarial | 0 — attested S6a, valid F35, Approve, receipt appended | completed | yes (1 of 3) |

`require-complete` on the R4 pair **exits 1** (two `result-status=failed` violations). Receipt
schema passes; frozen pre-R4 hashes pass; no locks remain.

**Precise preservation statement (corrected).** The standalone **r1–r3 intents, results, prompts,
and artifacts remain byte-identical**, and all **frozen anchors** verify exactly. The **shared
lifecycle receipt inventory was legitimately wrapper-mutated** at R4 and is **not** byte-identical:
the r3 GLM receipt underwent an **add / add / overwrite** transition: `superseded_by_run_id` was
**ADDED**, `superseded_at` was **ADDED**, and the **already-present** `supersession_reason` was
**OVERWRITTEN** from `redispatch round 3` to `redispatch round 4`. A **new R4 GLM receipt was
appended**. The **failed Codex and Gemini seats produced no receipts at all**, so no r3 Codex or
Gemini receipt was superseded. All of this is **wrapper-owned**; no row was hand-edited.

**Nothing was repaired.** The Gemini artifact's bytes are preserved exactly and are **not counted**
— its embedded `Approve` carries no weight, and it is deliberately **not** copied into
`docs/reviews/`. No Codex artifact or receipt was fabricated. **No provider-limited fallback is
claimed or authorized.**

**Framework cause I own:** the R4 intent rows **omitted `phase: B.1`**, which is what denied AGY
transcript-final recovery. R5 adds `phase: B.1` to **every** dispatch row.

**Round 4 is preserved FAILED and NON-COUNTABLE — not pending, not final-success-capable. Round 3
remains historical. Phase C remains LOCKED.** Round 5 was the strict reroute named here at the time
of this Round-4 adjudication; it has **since executed and completed NON-UNANIMOUSLY** (2 Approve /
1 Reject) and is therefore **non-certifying**, so it did **not** open the gate. *(Historical: at that revision Round 7 was named as the next gate. Round 7 has since executed and was **mechanically valid but NON-CERTIFYING**. **Round 8 has SINCE executed and was UNANIMOUS: B.1 CERTIFIES and Phase C is OPEN. The CURRENT authority is rev11.5.1.** This is a time-relative historical statement, not a current instruction.)* See the Round-5 section immediately below.

---

## Round 5 — COMPLETE but NON-UNANIMOUS (preserved, non-certifying)

**Round 5 completed mechanically and is NOT unanimous.** Full detail:
`docs/reviews/i205-sboxfs-B.1-r5-gate-adjudication.md` (immutable).

| Seat | Exit | Verdict | Evidence |
|---|---|---|---|
| codex peer | 0 | **Reject** | static-inspection — **shell could not start** |
| gemini alignment | 0 | Approve | static-inspection |
| glm adversarial | 0 | Approve | direct-run, attested (valid S6a sidecar) |

`require-complete` on the R5 pair **exits 0** (3 completed, 0 pending). All three artifacts are
**F35-valid**. Receipt schema passes (`check-jsonschema` exit 0). Protected pre-dispatch hashes
remain exact; no locks remain; no fallback or substitution occurred.

**The Codex Reject is an EVIDENCE failure, not a contract-defect finding.** Its stderr records
`failed to spawn code-mode host … codex-code-mode-host: No such file or directory`, so **no
repository command ran**. It states explicitly that the frozen tree at `3d753a5f` was not reached
and the exact 17-item enumeration was not supplied, and that *"this is an evidence failure, not an
assertion that the unseen contract contains a defect."* It requires a functioning execution host
before its seat can count. **No contract defect is adjudicated.** Its verdict is nonetheless a
valid artifact, preserved byte-identically and copied to `docs/reviews/` like any other — **a
negative verdict is still lifecycle evidence.**

**Codex evidence-label nuance — result-side `direct-run` is a FALSE POSITIVE.** The artifact
frontmatter declares **only** `static-inspection` (correct). The wrapper **result row** records
`['direct-run', 'static-inspection']` because the label scanner matched the phrase **inside a
negation** — the body says the review *"claims **no direct-run results**."* **That result-side
`direct-run` label must NOT be cited as repository-level evidence**; no repository command ran. The
**artifact frontmatter governs**. The **wrapper evidence is not edited** — it is preserved exactly
and logged as non-gating wrapper metadata debt, outside this slice.

**Receipt supersession:** all three seats appended R5 receipts. Codex and Gemini advance **R3 → R5**
(R4 appended no receipts for them); GLM advances **R4 → R5**. All wrapper-owned. The **latest result
and receipt pointers now converge at R5**, but the **R4 divergence is not closed or repaired** — the
failed R4 Codex and Gemini seats still hold no receipts, and that gap **remains historical and
intentional**.

**Round 5 is preserved COMPLETE but NON-UNANIMOUS / NON-CERTIFYING.** Phase C **was LOCKED** at
that adjudication. **No provider-limited fallback.** *(Historical: at that revision Round 7 was named as the next gate. Round 7 has since executed and was **mechanically valid but NON-CERTIFYING**. **Round 8 has SINCE executed and was UNANIMOUS: B.1 CERTIFIES and Phase C is OPEN. The CURRENT authority is rev11.5.1.** This is a time-relative historical statement, not a current instruction.)*

**Codex host precondition — SATISFIED (pre-R6).** The R5 blocker (missing code-mode host) is
resolved for R6 purposes; see `docs/reviews/i205-sboxfs-codex-host-r6-preflight.md`. The durable
Homebrew 0.144.0 defect **remains** — nothing was installed, upgraded, symlinked, or injected.
Recovery is a **per-process `PATH` prepend applied ONLY to the Codex wrapper command**, resolving
the signed (`2DC432GLL2`, strict verify passed) `0.144.0-alpha.4` app CLI whose code-mode host is
adjacent. A canonical read-only smoke exited **0** and proved a real shell command ran. This is
**same-family executable distribution selection — NOT provider/model substitution, NOT fallback**;
`expected_model` remains **`auto`**. Both binary hashes are **rechecked before and after the R6
wave, aborting on change**; `CODEX_CODE_MODE_HOST_PATH` is **never** set. *(Historical: at that revision Round 7 was named as the next gate. Round 7 has since executed and was **mechanically valid but NON-CERTIFYING**. **Round 8 has SINCE executed and was UNANIMOUS: B.1 CERTIFIES and Phase C is OPEN. The CURRENT authority is rev11.5.1.** This is a time-relative historical statement, not a current instruction.)* *(Historical: Phase C then stayed LOCKED until R8 unanimity. **R8 has since landed UNANIMOUSLY — Phase C is now OPEN.**)*

---

## Round 6 — FAILED / INCOMPLETE GATE (preserved, non-certifying)

**Round 6 did NOT reach a countable three-seat board.** `require-complete` exits **1**. Full record:
`docs/reviews/i205-sboxfs-B.1-r6-failed-gate-adjudication.md`.

| Seat | Wrapper exit | Status | Evidence | Verdict |
|---|---|---|---|---|
| codex peer | 0 | completed | **direct-run (genuine)** | **Request changes** |
| gemini alignment | 0 | completed | static-inspection | **Approve** |
| glm adversarial | **64** | **never dispatched** | **none** | **none** |

**Round 6 was NEVER two approvals and NEVER a completed three-seat board.** No cross-round
stitching. No same-round GLM retry.

**The Codex seat really ran the shell this time.** It read the frozen tree at `3d753a5f` via
`git show` and commit-scoped `git grep` (declining to use later lifecycle edits), ran `verify-schema`
and `verify-changed-path-scope` (both 0), `bash -n` on both frozen scripts, **counted the 17
`PASS xdg-isolation:` items itself** (17 stated / 17 numbered / 17 distinct; kickoff 17; manifest
`eq:17`), and built a synthetic probe against the route-redaction scanner. Its `direct-run` label is
earned.

**Its single blocker is a REAL contract defect and is ACCEPTED.** Rev11.3 promised **absolutely**
that all persisted bytes and **all** hashes derive **only** from the sanitized post-capture
snapshot, while the **same** contract preserved **exact-byte** model-written artifact semantics
(**`worker_file`** and **F38**). The frozen implementation hashes the **exact validated model artifact
bytes**, and `artifact_sha256`, the F38 promoted hash, the receipt output-artifact hash, and the
`live_probe` artifact hash all bind those **final on-disk model-written bytes**, which the verifier
**rehashes**. A generated-runtime-root string can legally appear in a model verdict, pass the
generic secret scanner, and **change the artifact SHA if sanitized**. **Both promises could not be
true at once.** No other blocker was reported.

**The GLM seat was NEVER DISPATCHED.** The launch command wrongly supplied
`--orchestrator-family claude` with the cross-family literal `--model glm-5.2`; the wrapper refused
it at its **P14** guard with **rc 64**, **before** any provider call. There are **zero
provider/output-capture bytes** and **no wrapper-managed capture, artifact, result row, receipt, or
S6a attestation**. The wrapper did emit a **495-byte external P14 launcher diagnostic** (sha256
`4d9bfc0b89dbc60fa43c64aa36d8b32bcccabb62aa3f0ad09b288df0bc525f06`) — an **external diagnostic, NOT
provider evidence**. **This is an orchestrator authoring defect in the launch command — not
a provider, host, or contract failure, and not a GLM verdict.** It is recorded, not repaired. **No
GLM R6 artifact, receipt, or review copy exists, and none may be created.** The R6 GLM result row
therefore remains the R5-seeded row, so `require-complete` **correctly fails closed**.

The Codex host pair pins and strict signatures were rechecked **before and after** the wave: both
**unchanged** (team `2DC432GLL2`). No abort condition.

**Supersession for Round 7:** codex **R6 → R7**, gemini **R6 → R7**, glm **R5 → R7** (skipping the
**nonexistent** R6).

## Rev 11.4 — the accepted R6 correction (SUPERSEDED by rev11.5 — NOT the current contract)

Rev11.4 applies **exactly** the minimal correction the Codex blocker requires, and **nothing more**
(spec **R4.6**):

- the **sanitized-snapshot and hash guarantees are SCOPED** to the **enumerated wrapper-owned /
  capture-derived surfaces**, and to the hashes, metadata, and diagnostics derived from them —
  they are **no longer stated absolutely**;
- **model-written `worker_file` / F38 artifact bytes are OUTSIDE the capture sanitizer boundary** —
  they are **not run through the capture-runtime-root sanitizer**;
- the **exact artifact integrity bindings** — `artifact_sha256`, the **F38 promoted hash**, the
  **receipt output-artifact hash**, and the **`live_probe` artifact hash** — **continue to bind the
  final ACCEPTED on-disk model-written artifact bytes**;
- the **serialized result, receipt, and route-attestation documents remain sanitized surfaces**;
- **ALL EXISTING artifact acceptance/rejection gates REMAIN UNCHANGED and still apply** —
  **F35/frontmatter**, **schema/shape/family/role**, the **existing secret scans**, the **F36/F38
  rules**, and the **verifier re-scan** of committed artifacts. What i205 adds is **nothing**: **no
  NEW generated-runtime-root-specific sanitizer and no NEW generated-runtime-root-specific rejection
  predicate**. A root-shaped literal is **not by itself** a new i205 rejection predicate — but
  **existing gates may independently reject an artifact**, and nothing here promises otherwise;
- **F36 is CAPTURE-DERIVED, not part of the carve-out** — frozen F36 promotes **raw stdout**, so its
  input stays **INSIDE** the sanitizer boundary and is **sanitized before downstream use**. **F36
  mechanics are unchanged and no F36 product behavior changes**; *(**the "no F36 product behavior
  changes" half of this rev11.4 clause is WITHDRAWN by rev11.5 R4.8** — F36's mechanics are
  unchanged, but for **root-bearing** captures its persisted bytes and hashes **intentionally
  differ**. This appendix is HISTORICAL.)*
- ~~no schema, verifier, F36/F38, route-attestation, or product behavior changes~~ — **WITHDRAWN /
  HISTORICAL.** **This bare, broad claim is FALSE and is superseded by rev11.5.1 R4.8**: F36's
  ALGORITHMS are unchanged, but **Phase C MUST feed F36 the SANITIZED stdout snapshot**, so for
  **root-bearing** captures its persisted bytes, hashes, and even otherwise-unchanged gate outcomes
  **INTENTIONALLY DIFFER**. **R4.8 REQUIRES Phase-C product implementation.**
- ~~this is NOT a broad exception — capture-derived and F36 inputs must still be sanitized before
  **any** downstream use~~ — **SUPERSEDED by rev11.5.1**: the correct scope is **before downstream
  CONTENT use**, with the **SOLE bounded R4.7 local-class DECISION exception** (which reads raw
  bytes only to choose a closed-enum member and persists **only** that value). **This appendix is
  HISTORICAL.**

Cardinalities are **unchanged**: `xdg-isolation` **17**, `supervisor` **10**, `local-class` **6**,
`historical-compat` **4**. XDG items **13** and **15** are **reworded only**; **no fixture is
added**. No scope was broadened.

*(Historical, as of the rev11.4 appendix: Phase C then remained LOCKED, and the next gate was then a
full fresh Round 7 against the rev11.4 control commit. Round 7 has since executed and was
mechanically valid but NON-CERTIFYING; Round 8 was then named the next gate against the rev11.5.1
corrected control commit.)* **The CURRENT authority is rev11.5.1.** **Round 8 has since executed and was UNANIMOUS — 3 Approve / 0 dissent. B.1 CERTIFIES and PHASE C IS OPEN.** Final certification remains **pending D.2, D.5, the post-board falsification adjudication, and D.6.**


---

## Round 7 — MECHANICALLY VALID but NON-CERTIFYING (preserved)

**Round 7 landed all three counted seats and every mechanical check passed** — and it **still does
not certify**. Full record: `docs/reviews/i205-sboxfs-B.1-r7-gate-adjudication.md`.

| Seat | Exit | Evidence | Verdict |
|---|---|---|---|
| codex peer | 0 | **direct-run (genuine)** | **Request changes** |
| gemini alignment | 0 | static-inspection | **Approve** |
| glm adversarial | 0 | direct-run, attested | **Approve** |

`verify-family-dispatch --require-complete` exits **0** (3 completed / 0 pending); all three
artifacts are **F35-valid**; **18 receipts** total with **three R7** receipts carrying the auto batch
`auto-i205-sboxfs-B.1-round-7`, **no sequential caveat**, **no fallback**, and all
`strict_p3_candidate: true`; the **GLM S6a sidecar binds the same artifact**. The Codex post-wave
binary pins re-verified unchanged, and **no lock or XDG residue** remained.

**Verdict split: 2 Approve / 1 Request changes → NOT unanimous → the gate does not open.**
**MECHANICAL COMPLETENESS IS NOT UNANIMITY AND NOT CERTIFICATION.**

The Codex seat genuinely reviewed the frozen target (`git show`/commit-scoped `git grep`, `bash -n`
over both frozen blobs), explicitly **not** the later packet/evidence HEAD. **Both of its findings
are ACCEPTED as real** (two independent audits concur):

**Finding 1 — the bounded raw local-class DECISION contradicts snapshot-only derivation.** R2/R3
require the two raw local passes to bind the class **before** sanitization, while R4.2/R4.6 said
**every** capture-derived **metadata field** derives **only** from the sanitized snapshot. The
persisted `opencode_dispatch_failure_class` is metadata **whose VALUE necessarily depends on the raw
pre-sanitization decision**. Both could not be true.

**Finding 2 — "no F36 product behavior changes" is too broad.** rev11.4 made F36 capture-derived and
required sanitized input, then promised no F36 behavior change. Frozen F36 hashes stdout, writes
accepted raw/normalized bytes, and hashes the promoted artifact — so sanitizing a **root-bearing**
capture **necessarily changes** the promoted bytes and hashes. Both could not be true.

Codex found the **four named integrity bindings sound** and **no other blocker**.

## Rev 11.5 / rev11.5.1 — the two accepted corrections (rev11.5.1 is the CURRENT ACTIVE CONTRACT)

**R4.7 — bounded raw local-class DECISION provenance.** The R3 local-class binding is the **SOLE**
i205-authorized **decision-provenance** exception to snapshot-only derivation. After
`capture-stable`, the two raw local passes may inspect the **unsanitized single snapshot ONLY long
enough to choose a member of the CLOSED `opencode_dispatch_failure_class` enum**. **ONLY that fixed
enum value may persist.** **This is NOT a third byte-surface carve-out** — **no raw capture byte,
generated-root spelling, path, excerpt, diagnostic, or pre-sanitization hash may persist.** After
binding, the one snapshot is sanitized and **every downstream CONTENT use consumes only the sanitized
snapshot**. Serialized result/receipt/attestation documents remain sanitized surfaces. Existing
raw-local precedence, retry/fallback suppression, and closed-enum behavior are unchanged. **This is a
wording reconciliation only — the product already decides before the sanitizer runs.**

**R4.8 — F36 compatibility bound.** In Phase C, **F36 MUST consume the sanitized post-capture stdout
snapshot** (or an equivalent single-snapshot upstream replacement). **PRESERVED unchanged:** F36
eligibility, precedence, F35 shape checks, fence/preamble normalization, the promotion algorithm,
artifact-source semantics, schemas, and verifier algorithms. **For root-bearing captures the
persisted raw-output bytes/hash, `raw_transcript_sha256`, promoted bytes/hash, final
`artifact_sha256`, receipt output hash, S6a `live_probe` artifact and sidecar hashes, and possibly
otherwise-unchanged gate outcomes INTENTIONALLY MAY CHANGE**, because the gates now inspect
**sanitized** bytes. **This is authorized, not a regression.** The exact integrity bindings bind the
**final accepted SANITIZED F36 artifact bytes**; model-written `worker_file`/F38 bytes remain
**outside** the capture sanitizer (R4.6). **The "no F36 product behavior changes" promise is
WITHDRAWN.** No schema, verifier, F38, or route-attestation **algorithm** redesign, and no unrelated
product behavior change.

Cardinalities are **unchanged**: `xdg-isolation` **17**, `supervisor` **10**, `local-class` **6**,
`historical-compat` **4**. XDG items **13**/**15**, local-class items **3**/**4**, and
historical-compat item **2** are **reworded only**; **no fixture is added**.

*(Historical, as of that revision: Phase C then remained LOCKED and the next gate was a full fresh
Round 8 of all three seats against the rev11.5.1 corrected control commit, with no R7 approval
carrying over.)* **Round 8 has SINCE EXECUTED against that commit and was UNANIMOUS — B.1 CERTIFIES
and PHASE C IS OPEN.** Final certification remains pending D.2/D.5/post-board/D.6.

## Rev 11.5.1 — precision correction (CURRENT ACTIVE CONTRACT; supersedes rev11.5)

Independent audits held rev11.5. **rev11.5.1 corrects it, and the load-bearing fix is honesty about
what R4.8 costs.**

1. **The sanitizer promise is scoped to downstream CONTENT use.** rev11.5 still said capture-derived
   and F36 inputs must be sanitized "before **any** downstream use" — which the **R4.7 local-class
   DECISION** necessarily violates, since it reads raw bytes to choose the enum. The rule is now:
   **sanitized before downstream CONTENT use, with the SOLE bounded exception of the R4.7 DECISION**,
   which persists **only the closed-enum value and never a raw byte**.

2. **R4.8 is NOT wording-only — it REQUIRES Phase-C product implementation.** rev11.5's closing still
   implied the frozen implementation "already behaves this way". **It does not.** The frozen code
   feeds F36 **RAW** stdout; **Phase C MUST change it to feed the SANITIZED stdout snapshot** (or an
   equivalent single-snapshot upstream replacement). **R4.6 and R4.7 are wording reconciliations.
   R4.8 is real, new work**, and for **root-bearing** captures the persisted outputs, hashes, and even
   otherwise-unchanged **gate outcomes INTENTIONALLY DIFFER**. **Authorized, not a regression.**

3. **The `worker_file`/F38 vs F36 distinction is now exact everywhere.** `worker_file`/F38 promotion
   semantics are **unchanged** and their **exact model-written bytes** stay **outside** the capture
   sanitizer. **F36's ALGORITHMS** (eligibility, precedence, F35, fence/preamble normalization,
   promotion, artifact-source semantics, schemas, verifier algorithms) are **unchanged** — while it
   consumes **sanitized** input. **No unqualified "worker_file/F36/F38 unchanged" claim survives.**

4. **The impossible receipt-preservation rule is fixed.** The kickoff had demanded the **shared live
   receipt inventory** be preserved **byte-identically** — which **cannot** hold, because the wrapper
   **must** supersede the R7 receipt rows before appending R8. Committed historical bytes remain
   **immutable Git evidence**; **no manual edit is ever permitted**; and **only the wrapper** may
   mutate the live inventory, **only** to add `superseded_by_run_id`, `superseded_at`, and
   `supersession_reason` to the R7 rows before appending R8. The **result** rule is unchanged and
   stricter: only the **R8 copy** is mutated and the **R7 result stays byte-immutable**.

5. **§ 3b now freezes the FULL R8 intent contract** — every top-level field, all three rows with
   provider/CLI/model/evidence-cap/template, and all ten GLM route fields — not merely paths and
   status. Stale R7-as-current instructions in the living B.3 are rewritten as **time-relative
   historical** statements.

Cardinalities remain **17 / 10 / 6 / 4** — XDG items **13**/**15**, local-class **3**/**4**, and
historical-compat **2** are **reworded only**; **no fixture added**.

*(Historical, as of that revision: Phase C then remained LOCKED and the next gate was a full fresh
Round 8 against the rev11.5.1 control commit, with no R7 approval carrying over.)* **Round 8 has
SINCE EXECUTED and was UNANIMOUS — B.1 CERTIFIES and PHASE C IS OPEN.** Final certification remains
pending D.2/D.5/post-board/D.6.


---

## Round 8 — UNANIMOUS (B.1 CERTIFIES; Phase C OPEN)

**Round 8 landed all three counted seats, every mechanical check passed, and the board was
UNANIMOUS.** Full record: `docs/reviews/i205-sboxfs-B.1-r8-gate-adjudication.md`.

| Seat | Exit | Evidence | Verdict |
|---|---|---|---|
| codex peer | 0 | **direct-run (genuine, commit-scoped)** | **Approve** |
| gemini alignment | 0 | static-inspection (valid) | **Approve** |
| glm adversarial | 0 | direct-run, attested, S6a bound | **Approve** |

**3 Approve / 0 dissent → UNANIMOUS → the gate OPENS.**

Target `c94e883731fd3683374d0952618c118da037825d` (rev11.5.1); packet
`319039b10212fae0052f025316c14477bf0a6994`; evidence
`8de470484b2f60b06c5ca5c4d798309f2a2458fb`. Wave launched concurrently at **18:54:52Z**, batch
`auto-i205-sboxfs-B.1-round-8`. `require-complete` exits **0** (3 completed / 0 pending); all three
artifacts are **F35-valid** and **secret-scan clean**; **24 result rows (3 R8)** and **21 receipts
(3 R8)**, all `strict_p3_candidate: true`, **no sequential caveat, no fallback, no result-row batch
field**. Post-wave host pins re-verified **exact**; the **XDG root was removed** and the **GLM lock
is absent**.

**Codex** reviewed the frozen target — not packet HEAD or the current worktree — confirming via
`git rev-parse` that the tree hashes differ, then running commit-scoped commands. **GLM** performed
exactly its two allowed reads and **passed S6a binding**.

**GLM's two wording observations are NON-BLOCKING** — it found **no blocking defect** and said both
corrections **hold under fresh attack**. The observations concern readers who might skip the
F36-qualifying clause; **R4.8 explicitly qualifies both**, and GLM confirms they are reconciled by
the F36 bound and the Acceptance Criteria. **No contract change is required.**

**The three `.r8` copies in `docs/reviews/` are the NORMATIVE verdict set.**

## Disposition

**B.1 CERTIFIES. Phase C is OPEN**, authorized to a **FRESH Claude implementation-author session**.
Phase C scope is **unchanged and exact** — the rev11.5.1 contract, **including the mandatory R4.8
work: F36 must be fed the sanitized post-capture stdout snapshot**, algorithms preserved, with
root-bearing bytes/hashes/gate outcomes intentionally differing.

**Overall strict-P3 and FINAL certification remain PENDING D.2, D.5, the post-board falsification
adjudication, and D.6.** The immutable R8 intent's `strict_p3_certified: false` is **unchanged**.
