You are the Codex peer reviewer for `i205-sboxfs` at phase B.1, **round 8** — a full fresh strict
three-seat board. Its unanimity is the Phase-C gate.

## REVIEW TARGET — review THIS commit, not the current HEAD

```
c94e883731fd3683374d0952618c118da037825d
```

This is the **rev11.5.1** corrected control commit. The branch tip is **later** than it — a packet
commit sits on top, and the worktree may move further. **Review the tree AT
`c94e883731fd3683374d0952618c118da037825d`**, using `git show <target>:<path>` and commit-scoped
`git grep <pattern> <target>`. **Do NOT review packet HEAD or the current worktree**, and do not use
any lifecycle edit made after that commit.

## OUTPUT — STDOUT IS THE ARTIFACT

**Emit the verdict artifact on stdout. Do not rely on writing a file.**

**The first byte of your output must be `-`.** Your first line must be exactly `---` — the YAML
frontmatter block. **No narration, no preamble, no plan, no "I will …" line, no commentary before
or after, no code fence.** Anything before the frontmatter invalidates the dispatch.

You may additionally write `review-board/i205-sboxfs/B.1-codex-peer.r8.md` with the same bytes, but
**stdout alone must be sufficient**. **Do not write any other file.**

## YOU MUST ACTUALLY RUN THE SHELL

- **You MUST execute repository commands and inspect the frozen tree directly.**
- **Static reasoning over this prompt CANNOT substitute for commit-scoped repository inspection.**
  This prompt is a summary, not evidence. **Do not approve on the strength of this text.**
- **If your shell fails, be honest and NON-APPROVING.** Say so plainly, label your evidence
  `static-inspection`, and return `Request changes` or `Reject` on evidence grounds. **Never claim
  direct-run results you did not obtain.**

## Redaction and honesty rules (violating these fails the dispatch)

- Never begin a line, bullet, or table cell with a word followed by a colon and a value
  (`Signature: …`, `Key: …`, `Token: …`). Write a sentence instead.
- Do not paste API keys, bearer tokens, absolute filesystem paths, or environment values.
- **Evidence honesty is mandatory.**

## Fresh, independent review — no carryover

**Judge the frozen tree on its own.** Do **not** carry forward, reuse, or cite as settled any
finding, approval, or verdict from rounds 1–7 — **yours or any other seat's**. **No prior approval
carries over. Nothing from them counts.** There is **no same-round retry**: this is your one pass.

Required frontmatter:
---
id: i205-sboxfs-B.1-codex-peer-r8
deliverable_id: i205-sboxfs
phase: B.1
role: peer
family: codex
evidence_labels_used: [direct-run]
status: completed
---

# B.1 Codex Peer Review (Round 8)

The implementation is **not written**; this reviews the **contract** only.

## The two load-bearing corrections — attack these hardest

Round 7 accepted **two** findings. rev11.5.1 is the corrected contract. **Both corrections are
unreviewed by any external seat. They are your primary target.**

**R4.7 — the SOLE bounded raw local-class DECISION-provenance exception.** R2/R3 bind the failure
class from **raw** captures **before** sanitization, while R4.2/R4.6 required capture-derived
metadata to derive from the **sanitized** snapshot — and the persisted
`opencode_dispatch_failure_class` is metadata whose **value** depends on the raw pre-sanitization
literal. rev11.5.1 resolves this: the R3 local-class binding is the **SOLE** authorized
decision-provenance exception; the raw snapshot may be read **only long enough to choose a member of
the CLOSED enum**; **ONLY that fixed enum value may persist**; and **no raw capture byte,
generated-root spelling, path, excerpt, diagnostic, or pre-sanitization hash may persist**. After
binding, the snapshot is sanitized and **every downstream CONTENT use consumes only the sanitized
snapshot**.

**Is that true, complete, and actually bounded?** Can any raw-derived value still escape into a
persisted surface — a result field, a receipt, a log, an attestation document, a hash? Is "decision
provenance" a coherent boundary, or a loophole?

**R4.8 — mandatory Phase-C sanitized-F36 input.** rev11.4 claimed "no F36 product behavior changes";
that was **false and is WITHDRAWN**. Frozen F36 hashes stdout, writes accepted raw/normalized bytes,
and hashes the promoted artifact. rev11.5.1 requires that **Phase C MUST feed F36 the sanitized
post-capture stdout snapshot** (or an equivalent single-snapshot upstream replacement). F36's
**algorithms are preserved** — eligibility, precedence, F35 shape checks, fence/preamble
normalization, the promotion algorithm, artifact-source semantics, schemas, verifier algorithms —
**but for ROOT-BEARING captures the persisted raw-output bytes/hash, `raw_transcript_sha256`,
promoted bytes/hash, final `artifact_sha256`, receipt output hash, S6a `live_probe` artifact and
sidecar hashes, and even otherwise-unchanged gate outcomes INTENTIONALLY MAY DIFFER.**

**Is that honest and sufficient?** Does the contract now admit **all** the behavior it actually
changes, or does some surface still promise invariance it cannot keep? Is "algorithms preserved,
bytes intentionally variable" a coherent and verifiable bound? Does it collide with the
model-written `worker_file`/F38 carve-out, or with the **existing artifact acceptance/rejection
gates**, which remain **unchanged and still apply**?

## Re-review the COMPLETE current contract

- **`capture-stable`** (pipe EOF + direct-child reap + matched nonce ack + original-PGID `ESRCH`) and
  **`managed-group-drained`** (original-PGID `ESRCH`). **Neither proves tree-wide descendant
  termination.** Find any surface that still treats either as such.
- **The escape asymmetry:** a descendant **retaining** a capture pipe blocks EOF ⇒ **fail closed**;
  one that **closes** the pipes but retains an XDG path is an **explicit residual**.
- **Spool handling is defense in depth, NOT a same-UID boundary**: no capture pathname to the child;
  descriptors **never linked or unlinked before spawn** (`st_nlink == 0`), mode `0600`,
  `FD_CLOEXEC`, non-inheritable; **only the stdout/stderr pipe write ends** are passed and
  **existing stdin handling is unchanged** (the wrapper deliberately supplies `/dev/null`).
  **Cross-process-FD access** and hostile same-UID supervisor tampering are **explicit residuals**.
- **Temporal semantics:** before the first persistence write ⇒ no capture-derived persistence; an
  **uncatchable kill** after persistence begins promises **no rollback** and admits a sanitized
  prefix.
- **Cleanup is best-effort**, identity-checked, fd-rooted, no-follow — aborting and leaving residue
  on ambiguity, repopulation, or a non-empty directory. `0700` is creation-time only.
- **Markers:** producer must emit both; the verifier enforces **pair atomicity/exact values when
  either is present**; rows with neither remain historical-compatible; **no discriminator added**.
- **Sanitizer ordering:** the boundary includes the `--version` probe output and supervisor
  diagnostics; route evidence is sanitized **before** persistence; one post-capture snapshot; the
  spool is not reread.
- **XDG scope:** only `XDG_DATA_HOME`/`XDG_STATE_HOME` are rebound;
  `HOME`/`XDG_CONFIG_HOME`/`XDG_CACHE_HOME` are never set, cleared, or rebound.
- **Count check — do it yourself, at the target commit.** The fixture contract must **state and
  enumerate** exactly **17** distinct `PASS xdg-isolation:` items, **10** `PASS supervisor:`, **6**
  `PASS local-class:`, and **4** `PASS historical-compat:` — consistent across spec, kickoff, and
  manifest.
- **Scope discipline:** has anything crept back — projections, transactions, leases, read-only
  policy, discriminators, cgroups, process-tree enumeration?

## Inspect (at the target commit)

`docs/specs/i205-sboxfs-spec.md` (primary), the kickoff charter, `manifests/i205-sboxfs.yaml`, and
the living `docs/reviews/i205-sboxfs-B.3-canonical-verdict.md`. Also the OpenCode classifier and
dispatch arm in `scripts/dispatch-family-review.sh`, the **F36/F38 promotion and hashing paths**, the
route-attestation writer, and `OPENCODE_FAILURE_CLASSES` in `scripts/verify-family-dispatch.sh`.

## Report your evidence honestly

In `## Scope Checked`, state **which commands you actually ran** and **which files you actually
read**, and confirm you reviewed the target commit rather than a later tree. If your shell failed,
say so there, label the evidence `static-inspection`, and do **not** approve.

Use sections:
## Scope Checked
## Issues Found
## Verdict

Under `## Verdict`, the first nonblank line must be exactly one of: `Approve`, `Request changes`,
`Reject`, or `Concur`.
