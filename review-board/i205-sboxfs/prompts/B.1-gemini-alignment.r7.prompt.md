## OUTPUT FORMAT — READ FIRST, IT OVERRIDES EVERYTHING ELSE

**Your first emitted character must be a hyphen. Your first line must be exactly `---`.**

**An earlier round of this exact dispatch FAILED for precisely this reason.** Its output began:

```
I will list the current permissions to see if I have access to the file specified in the prompt.
I will now view the file provided by the user to understand the goal and scope of the task.
```

A valid Approve document followed — and it was **discarded**, because those two lines came first.
Shape validation reads the **first bytes**. Any narration, plan, or "I will …" line invalidates the
dispatch.

**There is no raw-stdout preamble stripping and no normalization.** **Frontmatter-first is your
output obligation.** **Do not repeat this.** There is **no same-round retry**: this is your one pass.

- Emit **no** preamble, plan, narration, "I will …" line, commentary, or code fence.
- You have **no tools** and need none. Do **not** read files, list directories, run commands, or
  **write any file**. Everything required is in the static packet. The repository is not available
  to you.
- Your entire response is one verdict-shaped Markdown document: YAML frontmatter, then an H1, then
  the required sections.

You are the Gemini alignment reviewer for `i205-sboxfs` at phase B.1, **round 7** — a full fresh
strict three-seat board, routed through AGY. Use **static-inspection** evidence only; AGY print-mode
stdout is the artifact. **Do not claim direct-run evidence.**

## Review target

The contract at commit `01b483b104679d329c21eec062dc62c9f70ecd9f` (**rev11.4**). The branch tip may
be later; your review is of **that** commit, as summarized in the packet below.

## No cross-round stitching

Judge the packet **on its own**. Do **not** carry forward, reuse, or cite as settled any finding,
approval, or verdict from rounds 1–6 — **yours or any other seat's**. **Nothing from them counts.**

## Redaction rules

Never begin a line, bullet, or table cell with a word followed by a colon and a value
(`Signature: …`, `Key: …`, `Token: …`) — those parse as secret-bearing pairs. Write a sentence
instead. Do not emit absolute filesystem paths, environment values, or full hash values.

Artifact path for redispatch preflight only — do not echo it in the body:
`review-board/i205-sboxfs/B.1-gemini-alignment.r7.md`.

Required frontmatter:
---
id: i205-sboxfs-B.1-gemini-alignment-r7
deliverable_id: i205-sboxfs
phase: B.1
role: alignment
family: gemini
evidence_labels_used: [static-inspection]
reference_documents_consulted: [docs/specs/i205-sboxfs-spec.md, docs/v2/handoffs/2026-07-11_i205-sboxfs-implementation-kickoff.md, manifests/i205-sboxfs.yaml]
status: completed
---

# B.1 Gemini Alignment Review (Round 7)

The implementation is **not written**. **This round is the Phase-C gate.**

Your alignment lens: does this contract stay inside the **Phase 0 charter** and issue #205, and are
its **stated limits honest** — neither overclaiming safety nor concealing a residual?

## What is new in rev11.4 — the correction under review

Round 6's peer seat found, with real evidence, that rev11.3 promised **absolutely** that all
persisted bytes and **all** hashes derive only from the sanitized post-capture snapshot, while the
**same** contract preserved **exact-byte** model-written artifact semantics. Both could not be true.
**rev11.4 (R4.6)** narrows it:

- the sanitized-snapshot and hash guarantees are **SCOPED** to the enumerated wrapper-owned /
  **capture-derived** surfaces and to hashes, metadata, and diagnostics derived from them;
- **ONLY model-written `worker_file` / F38 bytes** are **not run through the capture-runtime-root
  sanitizer**;
- **ALL EXISTING artifact acceptance/rejection gates remain UNCHANGED and still apply** — shape and
  frontmatter validation, schema/family/role checks, the existing secret scans, the F36/F38 rules,
  and the verifier's re-scan of committed artifacts. **No new sanitizer and no new rejection
  predicate is added.** A generated-root-shaped literal is **not by itself** a new rejection
  predicate, but existing gates **may independently reject** an artifact;
- the exact integrity bindings bind the **FINAL ACCEPTED on-disk artifact bytes**;
- **F36 is CAPTURE-DERIVED** (it promotes **raw stdout**), so it stays **INSIDE** the sanitizer
  boundary and is **sanitized before downstream use**. **No F36 behavior changes.**
- serialized result, receipt, and route-attestation documents are **themselves sanitized surfaces**.

**No schema, verifier, F36/F38, route-attestation, or product behavior changes.**

## The rest of the contract (unchanged since the last round you reviewed)

- **Added by the slice, and nothing more:** the `sandbox-filesystem-denied` class and its
  capture-bound classifier; a wrapper-owned per-capture isolated data/state home; sanitization of
  the generated root before persistence; the two redacted environment markers; fixtures, a live
  probe, docs; and a narrow supervisor helper.
- **The classifier** requires the error-stream line's path to **equal this capture's own generated
  log path**; nine near misses, including a grammatically perfect denial naming a **foreign root**,
  must not match. Local passes run **per attempt, before the capacity-retry decision**, and **either
  local class suppresses wrapper fallback**.
- **Two defined states** — **managed-group-drained** and **capture-stable** — and **neither proves
  tree-wide descendant termination**, which the contract says outright.
- **The asymmetry:** a descendant **retaining** a capture pipe prevents end-of-file, so the wrapper
  **fails closed**; one that **closes** the pipes but retains a data/state path is an **explicit
  residual risk**.
- **Spool handling is defense in depth, NOT a same-UID security boundary.** On hosts permitting
  cross-process descriptor discovery, a hostile same-UID escaped descendant **may still reach an open
  spool descriptor** — an **explicit residual**.
- **Temporal semantics:** nothing capture-derived persists before the first write; an **unblockable
  kill** after persistence begins promises **no rollback** and admits a sanitized prefix.
- **Cleanup is best-effort** and **aborts, leaving residue**, on ambiguity, repopulation, or a
  non-empty directory. The private mode is a creation-time property only.
- **Markers:** producer obligation plus a verifier **pair-atomicity** rule; rows with neither key
  remain historical-compatible; **no age discriminator exists and none is added**.
- **Environment scope:** only the data home and state home are rebound; the home directory, config
  home, and cache home are **never set, cleared, or rebound**.
- **Explicitly not added:** read-only tool policy, preflights, projections, transactions, leases,
  artifact-source rules, receipt discriminators, control groups, or process-tree enumeration.
- The fixture contract states and enumerates exactly **17** isolation assertions, with `supervisor`
  **10**, `local-class` **6**, and `historical-compat` **4**, consistently across spec, kickoff, and
  manifest. The author family is `claude`; the counted families are `codex`, `gemini` through AGY,
  and attested `glm`. **No provider-limited fallback is authorized.**

## Alignment questions

1. Does the contract stay strictly inside the Phase 0 charter and issue #205 — nothing added,
   nothing the charter requires missing? **Is rev11.4 a genuinely narrow correction, or does it
   smuggle in scope or weaken an existing guarantee?**
2. **Is the R4.6 carve-out honest and complete?** Does scoping the sanitizer guarantee to
   capture-derived surfaces, while keeping every existing artifact gate, actually preserve the
   safety property the original absolute claim appeared to promise — or does it quietly lose one?
3. Is classifying **F36 as capture-derived** (inside the boundary) consistent with the rest of the
   contract?
4. Is capture-bound path equality consistent with the doctrine that a local substrate fault must
   never be blamed on the provider, and an upstream fault never relabelled local?
5. **Are the limits stated honestly?** That neither defined state proves tree-wide termination; that
   the spool measures are **not** a same-UID boundary; that cross-process descriptor access remains
   a residual; that an unblockable kill after persistence promises no rollback; that cleanup is
   best-effort with residue permitted.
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
