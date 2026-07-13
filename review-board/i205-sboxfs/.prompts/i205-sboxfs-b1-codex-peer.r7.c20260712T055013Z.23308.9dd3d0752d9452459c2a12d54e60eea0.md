You are the Codex peer reviewer for `i205-sboxfs` at phase B.1, **round 7** — a full fresh strict
three-seat board. Its unanimity is the Phase-C gate.

## REVIEW TARGET — review THIS commit, not the current HEAD

```
01b483b104679d329c21eec062dc62c9f70ecd9f
```

This is the **rev11.4** control commit. The branch tip may be **later** than it (a packet commit sits
on top). **Review the tree AT `01b483b104679d329c21eec062dc62c9f70ecd9f`** — use `git show` and
commit-scoped `git grep` against that SHA. **Do not review packet or evidence HEAD**, and do not use
lifecycle edits made after it.

## OUTPUT — STDOUT IS THE ARTIFACT

**Emit the verdict artifact on stdout. Do not rely on writing a file.**

**The first byte of your output must be `-`.** Your first line must be exactly `---` — the YAML
frontmatter block. **No narration, no preamble, no plan, no "I will …" line, no commentary before
or after, no code fence.** Anything before the frontmatter invalidates the dispatch.

You may additionally write `review-board/i205-sboxfs/B.1-codex-peer.r7.md` with the same bytes, but
**stdout alone must be sufficient**. **Do not write any other file.**

## YOU MUST ACTUALLY RUN THE SHELL

Your execution host is **expected to work** this round. (Nothing was repaired upstream; a working
distribution is simply being used. Do not assume any package manager was fixed.)

- **You MUST execute repository commands and inspect the frozen tree directly.**
- **Static reasoning over this prompt CANNOT substitute for repository inspection.** This prompt is
  a summary, not evidence. **Do not approve on the strength of this text.**
- **If your shell fails, be honest and NON-APPROVING.** Say so plainly, label your evidence
  `static-inspection`, and return `Request changes` or `Reject` on evidence grounds. **Never claim
  direct-run results you did not obtain.**

## Redaction and honesty rules (violating these fails the dispatch)

- Never begin a line, bullet, or table cell with a word followed by a colon and a value
  (`Signature: …`, `Key: …`, `Token: …`). Write a sentence instead.
- Do not paste API keys, bearer tokens, absolute filesystem paths, or environment values.
- **Evidence honesty is mandatory.**

## No cross-round stitching, no retry

**Judge the frozen tree on its own.** Do **not** carry forward, reuse, or cite as settled any
finding, approval, or verdict from rounds 1–6 — **yours or any other seat's**. **Nothing from them
counts.** There is **no same-round retry**: this is your one pass.

Required frontmatter:
---
id: i205-sboxfs-B.1-codex-peer-r7
deliverable_id: i205-sboxfs
phase: B.1
role: peer
family: codex
evidence_labels_used: [direct-run]
status: completed
---

# B.1 Codex Peer Review (Round 7)

The implementation is **not written**; this reviews the **contract** only.

## What changed since you last saw this contract

Round 6 accepted **one** blocker of yours: rev11.3 promised **absolutely** that all persisted bytes
and **all** hashes derive only from the sanitized post-capture snapshot, while the same contract
preserved **exact-byte** model-written artifact semantics. **rev11.4 (spec R4.6)** is the correction,
and **R4.6 is the primary thing you must now attack**:

- the sanitized-snapshot and hash guarantees are **SCOPED** to the enumerated wrapper-owned /
  **capture-derived** surfaces, and to hashes, metadata, and diagnostics derived from them;
- **ONLY model-written `worker_file` / F38 bytes** are **not run through the capture-runtime-root
  sanitizer**;
- **ALL EXISTING artifact acceptance/rejection gates remain UNCHANGED and still apply** —
  F35/frontmatter, schema/shape/family/role, existing secret scans, F36/F38 rules, and the verifier
  re-scan of committed artifacts. **i205 adds NO new generated-root-specific sanitizer and NO new
  rejection predicate.** A root-shaped literal is **not by itself** a new i205 rejection predicate,
  but **existing gates may independently reject an artifact**;
- the exact integrity bindings — `artifact_sha256`, the F38 promoted hash, the receipt
  output-artifact hash, the `live_probe` artifact hash — bind the **FINAL ACCEPTED on-disk artifact
  bytes**, which the verifier **rehashes**;
- **F36 is CAPTURE-DERIVED** (it promotes **raw stdout**), so its input stays **INSIDE** the
  sanitizer boundary and is **sanitized before downstream use**. **No F36 product behavior changes.**
- serialized result, receipt, and route-attestation documents are **themselves sanitized surfaces**.

**Attack all of it.** Is R4.6 **true** against the frozen implementation? Is it **complete**? Does it
**contradict** any other active surface? Does any active surface still carry the old absolute claim,
or a generic "model-written bytes are never rejected" promise? Is the F36 classification right? Do
the four named bindings really bind final accepted bytes?

## Everything else is still in scope — attack it too

- **`capture-stable`** (pipe EOF + direct-child reap + matched nonce ack + original-PGID `ESRCH`) and
  **`managed-group-drained`** (original-PGID `ESRCH`). **Neither is claimed to prove tree-wide
  descendant termination.** Find any surface that still treats either as such.
- **The escape asymmetry:** a descendant **retaining** a capture pipe blocks EOF ⇒ the wrapper
  **fails closed**; one that **closes** the pipes but retains an XDG path is an **explicit residual**.
- **Spool handling is defense in depth, NOT a same-UID boundary.** No capture pathname to the child;
  descriptors **never linked or unlinked before spawn** (`st_nlink == 0`), mode `0600`, `FD_CLOEXEC`,
  non-inheritable; **only the stdout/stderr pipe write ends** are passed and **existing stdin handling
  is unchanged** (the wrapper deliberately supplies `/dev/null`). **Cross-process-FD access** and
  hostile same-UID supervisor tampering are **explicit residuals**.
- **Temporal semantics:** before the first persistence write ⇒ no capture-derived persistence; an
  **uncatchable kill** after persistence begins promises **no rollback** and admits a sanitized prefix.
- **Cleanup is best-effort**, identity-checked, fd-rooted, no-follow — aborting and leaving residue on
  ambiguity, repopulation, or a non-empty directory. `0700` is creation-time only.
- **Markers:** producer must emit both; verifier enforces **pair atomicity/exact values when either
  is present**; rows with neither remain historical-compatible; **no discriminator added**.
- **Sanitizer ordering:** boundary includes the `--version` probe output and supervisor diagnostics;
  route evidence sanitized **before** persistence; one post-capture snapshot; the spool is not reread.
- **XDG scope:** only `XDG_DATA_HOME`/`XDG_STATE_HOME` are rebound;
  `HOME`/`XDG_CONFIG_HOME`/`XDG_CACHE_HOME` are never set, cleared, or rebound.
- **Count check — do it yourself.** The fixture contract must **state 17** and **enumerate exactly
  17** distinct `PASS xdg-isolation:` items, agreeing across spec, kickoff, and manifest. Also
  `supervisor` 10, `local-class` 6, `historical-compat` 4.
- **Scope discipline:** has anything crept back — projections, transactions, leases, read-only
  policy, discriminators, cgroups, process-tree enumeration?

## Inspect (at the target commit)

`docs/specs/i205-sboxfs-spec.md` (primary), the kickoff charter, `manifests/i205-sboxfs.yaml`, and
the living `docs/reviews/i205-sboxfs-B.3-canonical-verdict.md`. Also the OpenCode classifier and
dispatch arm in `scripts/dispatch-family-review.sh`, the F36/F38 promotion and hashing paths, the
route-attestation writer, and `OPENCODE_FAILURE_CLASSES` in `scripts/verify-family-dispatch.sh`.

Useful: `bash scripts/verify-schema.sh --manifest manifests/i205-sboxfs.yaml`;
`bash scripts/verify-changed-path-scope.sh --manifest manifests/i205-sboxfs.yaml --base main`.

## Report your evidence honestly

In `## Scope Checked`, state **which commands you actually ran** and **which files you actually
read**. If your shell failed, say so there, label the evidence `static-inspection`, and do **not**
approve.

Use sections:
## Scope Checked
## Issues Found
## Verdict

Under `## Verdict`, the first nonblank line must be exactly one of: `Approve`, `Request changes`,
`Reject`, or `Concur`.
