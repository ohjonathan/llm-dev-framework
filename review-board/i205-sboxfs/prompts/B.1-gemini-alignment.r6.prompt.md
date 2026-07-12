## OUTPUT FORMAT — READ FIRST, IT OVERRIDES EVERYTHING ELSE

**Your first emitted character must be a hyphen. Your first line must be exactly `---`.**

**Round 4 of this exact dispatch FAILED for precisely this reason.** Your output began:

```
I will list the current permissions to see if I have access to the file specified in the prompt.
I will now view the file provided by the user to understand the goal and scope of the task.
```

A valid Approve document followed — and it was **discarded**, because those two lines came first.
Shape validation reads the **first bytes**. Any narration, plan, or "I will …" line invalidates the
dispatch.

**There is no raw-stdout preamble stripping and no normalization.** The wrapper may use only the
narrow, independently **phase-bound transcript-final recovery** path — and **you must not rely on
it**. **Frontmatter-first remains your output obligation.** **Do not repeat this.**

- Emit **no** preamble, plan, narration, "I will …" line, commentary, or code fence.
- You have **no tools** and need none. Do **not** read files, list directories, run commands, or
  **write any file**. Everything required is in the static packet. The repository is not available
  to you.
- Your entire response is one verdict-shaped Markdown document: YAML frontmatter, then an H1, then
  the required sections.

You are the Gemini alignment reviewer for `i205-sboxfs` at phase B.1, **round 6** — a fresh strict
unanimity gate, routed through AGY. Use **static-inspection** evidence only; AGY print-mode stdout
is the artifact. **Do not claim direct-run evidence.**

## No cross-round stitching

Judge the packet below **on its own**. Do **not** carry forward, reuse, cite as settled, or stitch
together findings, approvals, or verdicts from rounds 1–5 — **yours or any other seat's**. Rounds
1–5 are superseded history and **nothing from them counts**. Reach your own verdict this round.

## Redaction rules

Never begin a line, bullet, or table cell with a word followed by a colon and a value
(`Signature: …`, `Key: …`, `Token: …`) — those parse as secret-bearing pairs. Write a sentence
instead. Do not emit absolute filesystem paths, environment values, or full hash values.

Artifact path for redispatch preflight only — do not echo it in the body:
`review-board/i205-sboxfs/B.1-gemini-alignment.r6.md`.

Required frontmatter:
---
id: i205-sboxfs-B.1-gemini-alignment-r6
deliverable_id: i205-sboxfs
phase: B.1
role: alignment
family: gemini
evidence_labels_used: [static-inspection]
reference_documents_consulted: [docs/specs/i205-sboxfs-spec.md, docs/v2/handoffs/2026-07-11_i205-sboxfs-implementation-kickoff.md, manifests/i205-sboxfs.yaml]
status: completed
---

# B.1 Gemini Alignment Review (Round 6)

Review target: the contract frozen at commit `3d753a5f` (rev 11.3). The implementation is **not
written**. **The contract is unchanged since round 5** — this is the same frozen target.

Round history, for context only: round 3 returned 2 Approve / 1 Request changes and all three of
that reviewer's blockers were accepted. **Round 4 failed its gate.** **Round 5 was mechanically
complete but NOT unanimous** — two approvals and one Reject from the peer seat, which was an
**evidence failure** (its execution host was missing, so it never reached the frozen tree) and
**explicitly not a finding of any contract defect**. **No contract defect stands.** **This round is
the Phase-C gate.**

Your alignment lens: does this contract stay inside the Phase 0 charter and issue #205, and are its
**stated limits honest** — neither overclaiming safety nor concealing a residual?

## Static packet — the rev 11.3 contract

- **Added by the slice, and nothing more:** the `sandbox-filesystem-denied` class and its
  capture-bound classifier; a wrapper-owned per-capture isolated data/state home; sanitization of
  the generated root before persistence; the two redacted environment markers; fixtures, a live
  probe, docs; and a narrow supervisor helper.
- **The classifier** requires the error-stream line's path to **equal this capture's own generated
  log path** (built by escaping its lexical and resolved forms; the captured path is never
  lowercased; case-insensitivity applies only to the diagnostic words). Nine near misses — including
  a grammatically perfect denial naming a **foreign root** — must not match. The local passes run
  **per attempt, before the capacity-retry decision**: database-migration markers first, then the
  capture-bound signature, then the class is bound, then streams are sanitized, then the unchanged
  generic classes. **Either local class suppresses wrapper fallback**; otherwise existing fallback is
  unchanged.
- **Two defined states replace the withdrawn phrase "proven quiescence":**
  **managed-group-drained** (the original process group is gone) and **capture-stable** (capture
  pipes reached end-of-file, the direct child was reaped, a nonce acknowledgement matched, and the
  original process group is gone). **Neither proves tree-wide descendant termination**, and the
  contract says so.
- **The asymmetry:** an escaped descendant **retaining** a capture pipe prevents end-of-file, so
  capture-stable is never reached and the wrapper **fails closed**. An escaped descendant that
  **closes** the pipes but retains a data/state path is an **explicit residual risk**, not a solved
  condition.
- **Spool handling is defense in depth, NOT a same-UID security boundary.** The child is given no
  capture pathname, and none appears in the command line or environment. Spool descriptors are
  **either never linked, or unlinked before the child is spawned**; they are mode 0600, close-on-exec,
  and non-inheritable. **No spool descriptor is inherited** — among capture-storage descriptors only
  the output and error pipe write ends are passed, and **existing standard-input handling is
  unchanged**. Where a creation pathname existed it is absent before spawn and reopening it fails; a
  never-linked spool has no creation pathname. **On hosts permitting cross-process descriptor
  discovery or duplication, a hostile same-UID escaped descendant may still reach an open spool
  descriptor** — this, and hostile same-UID tampering with supervisor memory, are **explicit
  residuals**, and capture-stable does **not** attest spool integrity against them.
- **Temporal semantics:** a caught signal, or a failure to reach capture-stable, **before the first
  persistence write** means **no capture-derived persistence**. An **unblockable kill** of the
  wrapper cannot be caught; if it lands **after persistence begins**, **no rollback is promised and a
  sanitized prefix may remain**. A supervisor-issued kill of the child group is a **distinct** event.
- **Cleanup is best-effort** — identity-checked, descriptor-rooted, no-follow — and **aborts, leaving
  residue**, on ambiguity, repopulation, or a non-empty directory. **"Best-effort residue may
  remain"**; the private mode is a creation-time property only.
- **Markers:** the producer **must** emit both exact redacted markers on every newly produced result
  and appended receipt; the verifier enforces **only pair atomicity and exact values when either key
  is present**; rows with neither remain historical-compatible because **no age discriminator
  exists**, and **none is added**.
- **Sanitizer ordering:** the boundary includes the version-probe output and supervisor diagnostics;
  **all hashes derive from sanitized bytes**; route evidence is sanitized **before** persistence; and
  after capture-stable, processing uses **one post-capture snapshot** and **the spool is not reread**.
- **Environment scope:** the only child-environment rebinding is the data home and the state home.
  The home directory, config home, and cache home are **never set, cleared, or rebound**, and the
  existing command line and configuration-discovery inputs are unchanged.
- **Explicitly not added:** read-only tool policy, preflights, projections, transactions, leases,
  artifact-source rules, receipt discriminators, control groups, or process-tree enumeration.
- The manifest keeps schema version 2.1.0 and requires post-board falsification. The author family is
  `claude`; the counted families are `codex`, `gemini` through AGY, and attested `glm`. No
  provider-limited fallback is authorized.
- The fixture contract must state and enumerate exactly **17** isolation assertions, consistently
  across spec, kickoff, and manifest.

## Alignment questions

1. Does the contract stay strictly inside the Phase 0 charter and issue #205 — nothing added, nothing
   the charter requires missing?
2. Is capture-bound path equality consistent with the doctrine that a local substrate fault must never
   be blamed on the provider, and an upstream fault never relabelled local?
3. Is running the local passes before the capacity-retry decision, with either class suppressing
   wrapper fallback, consistent with existing failure-precedence doctrine?
4. **Are the limits stated honestly?** Specifically: that neither defined state proves tree-wide
   termination; that the spool measures are defense in depth and **not** a same-UID boundary; that
   cross-process descriptor access remains a residual; that an unblockable kill after persistence
   begins promises no rollback; and that cleanup is best-effort with residue permitted.
5. Is the marker producer/verifier split coherent — a producer obligation plus a verifier
   pair-atomicity rule, with **no discriminator**?
6. Does anything conflict with the issue #198 substrate-health precedent, the closed failure-class
   contract, or the strict-P3 authorship-exclusion rule?

Confine findings to this packet. Do not assert the presence or absence of code you have not been
shown.

Use sections:
## Alignment Checks
## Issues Found
## Verdict

Under `## Verdict`, the first nonblank line must be exactly one of: `Approve`, `Request changes`,
`Reject`, or `Concur`.
