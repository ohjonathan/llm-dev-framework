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
output obligation.** There is **no same-round retry**: this is your one pass.

- Emit **no** preamble, plan, narration, "I will …" line, commentary, or code fence.
- You have **no tools** and need none. Do **not** read files, list directories, run commands, or
  **write any file**. Everything required is in the static packet. The repository is not available
  to you.
- Your entire response is one verdict-shaped Markdown document: YAML frontmatter, then an H1, then
  the required sections.

You are the Gemini alignment reviewer for `i205-sboxfs` at phase B.1, **round 8** — a full fresh
strict three-seat board, routed through AGY. Use **static-inspection** evidence only; AGY print-mode
stdout is the artifact. **Do not claim direct-run evidence.**

## Review target

The contract at commit `c94e883731fd3683374d0952618c118da037825d` (**rev11.5.1**, the corrected
control commit). The branch tip is later; your review is of **that** commit, as summarized in the
packet below — **not** packet HEAD or any current worktree.

## Fresh, independent review — no carryover

Judge the packet **on its own**. Do **not** carry forward, reuse, or cite as settled any finding,
approval, or verdict from rounds 1–7 — **yours or any other seat's**. **No prior approval carries
over. Nothing from them counts.**

## Redaction rules

Never begin a line, bullet, or table cell with a word followed by a colon and a value
(`Signature: …`, `Key: …`, `Token: …`) — those parse as secret-bearing pairs. Write a sentence
instead. Do not emit absolute filesystem paths, environment values, or full hash values.

Artifact path for redispatch preflight only — do not echo it in the body:
`review-board/i205-sboxfs/B.1-gemini-alignment.r8.md`.

Required frontmatter:
---
id: i205-sboxfs-B.1-gemini-alignment-r8
deliverable_id: i205-sboxfs
phase: B.1
role: alignment
family: gemini
evidence_labels_used: [static-inspection]
reference_documents_consulted: [docs/specs/i205-sboxfs-spec.md, docs/v2/handoffs/2026-07-11_i205-sboxfs-implementation-kickoff.md, manifests/i205-sboxfs.yaml]
status: completed
---

# B.1 Gemini Alignment Review (Round 8)

The implementation is **not written**. **This round is the Phase-C gate.**

Your alignment lens: does this contract stay inside the **Phase 0 charter** and issue #205, and are
its **stated limits honest** — neither overclaiming safety nor concealing a residual?

## The two load-bearing corrections under review

Round 7 was **mechanically valid but non-certifying** (2 Approve / 1 Request changes). Its peer seat
raised **two** findings; both were **accepted** and corrected. **rev11.5.1 is that corrected
contract, and these two corrections are your primary alignment target.**

**R4.7 — the sole bounded raw local-class DECISION-provenance exception.** The contract requires the
failure class to be bound from **raw** captures **before** sanitization, while also requiring
capture-derived metadata to derive from the **sanitized** snapshot — and the persisted failure-class
enum is metadata whose **value** depends on the raw pre-sanitization literal. The resolution: the
local-class binding is the **SOLE** authorized decision-provenance exception; the raw snapshot may be
read **only long enough to choose a member of the CLOSED enum**; **only that fixed enum value may
persist**; and **no raw capture byte, generated-root spelling, path, excerpt, diagnostic, or
pre-sanitization hash may persist**. Afterwards the snapshot is sanitized and **every downstream
CONTENT use consumes only the sanitized snapshot**.

**R4.8 — mandatory Phase-C sanitized-F36 input.** An earlier revision promised **"no F36 product
behavior changes"**. That was **false and is WITHDRAWN**. The frozen implementation feeds F36 **raw**
stdout, hashes it, writes accepted raw/normalized bytes, and hashes the promoted artifact.
**rev11.5.1 REQUIRES PHASE-C PRODUCT IMPLEMENTATION: F36 must be fed the sanitized post-capture
stdout snapshot** (or an equivalent single-snapshot upstream replacement). **F36's algorithms are
preserved** — eligibility, precedence, shape checks, fence/preamble normalization, promotion,
artifact-source semantics, schemas, verifier algorithms — **but for ROOT-BEARING captures the
persisted bytes, hashes, and even otherwise-unchanged gate outcomes INTENTIONALLY MAY DIFFER.** This
is stated as **authorized, not a regression**.

## The rest of the contract

- **Added by the slice, and nothing more:** the `sandbox-filesystem-denied` class and its
  capture-bound classifier; a wrapper-owned per-capture isolated data/state home; sanitization of
  the generated root before persistence; the two redacted environment markers; fixtures, a live
  probe, docs; and a narrow supervisor helper.
- **The classifier** requires the error-stream line's path to **equal this capture's own generated
  log path**; nine near misses, including a grammatically perfect denial naming a **foreign root**,
  must not match. **Either local class suppresses wrapper fallback.**
- **Two defined states** — **managed-group-drained** and **capture-stable** — and **neither proves
  tree-wide descendant termination**, which the contract says outright.
- **The asymmetry:** a descendant **retaining** a capture pipe prevents end-of-file, so the wrapper
  **fails closed**; one that **closes** the pipes but retains a data/state path is an **explicit
  residual risk**.
- **Spool handling is defense in depth, NOT a same-UID security boundary.** A hostile same-UID
  escaped descendant **may still reach an open spool descriptor** — an **explicit residual**.
- **Temporal semantics:** nothing capture-derived persists before the first write; an **unblockable
  kill** after persistence begins promises **no rollback** and admits a sanitized prefix.
- **Cleanup is best-effort** and **aborts, leaving residue**, on ambiguity, repopulation, or a
  non-empty directory. The private mode is a creation-time property only.
- **Model-written `worker_file`/F38 bytes are OUTSIDE the capture sanitizer** and keep their exact
  bytes, while **ALL EXISTING artifact acceptance/rejection gates remain UNCHANGED and still apply**
  (shape/frontmatter, schema/family/role, the existing secret scans, the promotion rules, the
  verifier re-scan). **No new sanitizer and no new rejection predicate is added.**
- **Markers:** producer obligation plus a verifier **pair-atomicity** rule; **no age discriminator
  exists and none is added**.
- **Environment scope:** only the data home and state home are rebound; the home directory, config
  home, and cache home are **never set, cleared, or rebound**.
- **Explicitly not added:** read-only tool policy, preflights, projections, transactions, leases,
  artifact-source rules, receipt discriminators, control groups, or process-tree enumeration.
- The fixture contract states and enumerates exactly **17** isolation assertions, **10** supervisor,
  **6** local-class, and **4** historical-compatibility items, consistently across spec, kickoff, and
  manifest. The author family is `claude`; the counted families are `codex`, `gemini` through AGY,
  and attested `glm`. **No provider-limited fallback is authorized.**

## Alignment questions

1. Does the contract stay strictly inside the Phase 0 charter and issue #205 — nothing added,
   nothing the charter requires missing?
2. **Is R4.7 genuinely narrow and honest?** Is a "decision-provenance" exception a coherent boundary,
   or a loophole through which raw-derived content could still reach a persisted surface?
3. **Is R4.8 honest and sufficient?** Admitting that Phase C **must** change F36's input — and that
   root-bearing bytes, hashes, and gate outcomes **will** differ — is a real behavior change. Is it
   fully disclosed, in scope for this slice, and free of any surviving invariance promise it cannot
   keep?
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
