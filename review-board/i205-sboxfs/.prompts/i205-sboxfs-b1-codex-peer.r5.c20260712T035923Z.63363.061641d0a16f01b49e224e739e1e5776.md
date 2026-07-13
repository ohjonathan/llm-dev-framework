You are the Codex peer reviewer for `i205-sboxfs` at phase B.1, **round 5** — the strict reroute after round 4 failed its
gate. Its unanimity is the Phase-C gate.

## OUTPUT — STDOUT IS THE ARTIFACT

**Emit the verdict artifact on stdout. Do not rely on writing a file.**

**The first byte of your output must be `-`.** Your first line must be exactly `---` — the YAML
frontmatter block. **No narration, no preamble, no plan, no "I will …" line, no commentary before
or after, no code fence.** Anything before the frontmatter invalidates the dispatch: a sibling seat
failed round 4 for exactly that reason.

You may additionally write `review-board/i205-sboxfs/B.1-codex-peer.r5.md` with the same bytes, but
**stdout alone must be sufficient**. **Do not write any other file.**

## Redaction and honesty rules (violating these fails the dispatch)

- Never begin a line, bullet, or table cell with a word followed by a colon and a value
  (`Signature: …`, `Key: …`, `Token: …`). Those parse as secret-bearing key/value pairs. Write a
  sentence instead.
- Do not paste API keys, bearer tokens, full SHA-256 values, absolute filesystem paths, or
  environment values.
- **Evidence honesty is mandatory.** If your shell cannot start, say so plainly and label your
  evidence static-inspection. Do **not** claim direct-run results you did not obtain.

Required frontmatter:
---
id: i205-sboxfs-B.1-codex-peer-r5
deliverable_id: i205-sboxfs
phase: B.1
role: peer
family: codex
evidence_labels_used: [direct-run]
status: completed
---

# B.1 Codex Peer Review (Round 5)

**Review target: the tree frozen at commit `3d753a5f` (rev 11.3).** Branch
`codex/issue-205-opencode-sandbox-fs`. The implementation is **not written**; this reviews the
contract only.

## Where this stands

You raised three blockers at round 3 and **all three were accepted**. The contract has since been
corrected across rev 11 → 11.3. Your job now is to decide whether the corrections are *true* — not
whether they are responsive.

**Round 4 failed its gate and produced no countable board**: your seat hit an account usage limit
and emitted nothing, and the alignment seat's artifact was rejected because narration preceded its
frontmatter. **Nothing from round 4 counts.** Rounds 1–3 are superseded history. **This is the
gate.**

## The contract you are reviewing (rev 11.3)

The slice adds only: the `sandbox-filesystem-denied` enum and its **capture-bound** classifier; a
**wrapper-owned per-capture XDG runtime root**; sanitization of the generated root; the redacted env
markers; fixtures, live probe, and docs; plus a narrow supervisor helper.

The corrections you must now test:

- **"Proven quiescence" was withdrawn.** Two states replace it: **`managed-group-drained`** (the
  original process group returns `ESRCH`) and **`capture-stable`** (pipe **EOF** + direct-child reap
  + matched nonce acknowledgement + original-PGID `ESRCH`). **Neither is claimed to prove tree-wide
  descendant termination.**
- **The asymmetry that carries the weight:** an escaped descendant **retaining** a capture pipe
  blocks EOF, so `capture-stable` is never reached and the wrapper **fails closed**. An escaped
  descendant that **closes** the pipes but retains an XDG path is an **explicit residual**, not a
  solved condition.
- **The anonymous-spool overclaim was withdrawn.** Immediate unlinking is **not** a portable
  same-UID isolation mechanism. The stated bound is: the child gets **no capture pathname** (and none
  in argv/env); spool descriptors are **either never linked, or unlinked before child spawn**
  (`st_nlink == 0`), are mode `0600`, carry **`FD_CLOEXEC`**, and are non-inheritable; **no spool
  descriptor is inherited** — among capture-storage descriptors only the **stdout/stderr pipe write
  ends** are passed, and **existing stdin handling is unchanged**; **where a creation pathname
  existed it is absent before spawn and reopening it fails, and a never-linked spool has no creation
  pathname**. This is **defense in depth, not a security boundary**. **Cross-process-FD access**
  (`/proc/<pid>/fd`, `pidfd_getfd`, `ptrace`, subject to host policy) and hostile same-UID
  supervisor tampering are **explicit residuals**; `capture-stable` does **not** attest spool
  integrity against them. Behavior is **not gated on `/proc` denial**.
- **Temporal semantics:** a caught signal, or failure to reach `capture-stable`, **before the first
  persistence write** ⇒ no capture-derived persistence. **`SIGKILL` to the wrapper is uncatchable**;
  after persistence begins, **no rollback is promised and a sanitized prefix may remain**. A
  supervisor `SIGKILL` to the **child group** is a distinct event.
- **Cleanup is best-effort**, identity-checked, fd-rooted, no-follow — aborting and leaving residue
  on ambiguity, repopulation, or a non-empty directory. **"Best-effort residue may remain"**; `0700`
  is creation-time only.
- **Markers:** the producer **must** emit both exact redacted markers on every new result and
  appended receipt; the verifier enforces only **pair atomicity/exact values when either key is
  present**; rows with neither remain historical-compatible; **no discriminator is added**.
- **Sanitizer ordering:** the boundary includes the `--version` probe output and supervisor
  diagnostics; **all hashes derive from sanitized bytes**; route evidence is sanitized **before**
  persistence; after `capture-stable` processing uses **one post-capture snapshot** and **the spool
  is not reread**.
- **XDG scope:** the only child-environment rebinding is `XDG_DATA_HOME`/`XDG_STATE_HOME`;
  `HOME`/`XDG_CONFIG_HOME`/`XDG_CACHE_HOME` are never set, cleared, or rebound; argv and
  config-discovery inputs are unchanged.

## Inspect

`docs/specs/i205-sboxfs-spec.md` (primary), the kickoff charter,
`manifests/i205-sboxfs.yaml`, `docs/trackers/i205-sboxfs.md`, and the living
`docs/reviews/i205-sboxfs-B.3-canonical-verdict.md`. Also the existing OpenCode classifier and
dispatch arm in `scripts/dispatch-family-review.sh`, and `OPENCODE_FAILURE_CLASSES` in
`scripts/verify-family-dispatch.sh`.

Useful commands: `git status --short --branch`; `git diff --name-only main`;
`bash scripts/verify-schema.sh --manifest manifests/i205-sboxfs.yaml`;
`bash scripts/verify-changed-path-scope.sh --manifest manifests/i205-sboxfs.yaml --base main`.

## Judge — attack each, do not merely confirm

1. **Do `capture-stable` and `managed-group-drained` actually mean what the spec says, and no
   more?** Find any surface that still treats either as tree-wide termination.
2. **Is the pipe-retaining / pipe-closing asymmetry sound?** Can a descendant close the pipes,
   reach `capture-stable`, and still corrupt or observe something the contract implies it cannot?
3. **Is the same-UID cross-process-FD residual stated honestly and completely**, or does any active
   surface still imply the spool is protected?
4. **Are both spool creation modes handled** — never-linked and unlink-before-spawn? Is the
   `FD_CLOEXEC` / non-inheritance / unchanged-stdin claim exactly right, given the wrapper
   deliberately supplies `/dev/null` on stdin?
5. **Are the temporal persistence and `SIGKILL` claims bounded correctly**, with no residual
   absolute guarantee?
6. **Is best-effort cleanup honest** — no "safe", no mode-0700 preservation promise?
7. **Is the marker producer/verifier boundary exactly right**, with no smuggled discriminator?
8. **Is the sanitizer/hash/route-evidence ordering complete**, including the probe and supervisor
   diagnostics?
9. **Is the XDG scope statement precise?**
10. **Count check:** the fixture contract must state and enumerate exactly **17**
    `PASS xdg-isolation:` items, consistent across spec, kickoff, and manifest.
11. **Scope discipline:** has anything crept back in — projections, transactions, leases, read-only
    policy, discriminators, cgroups, process-tree enumeration?

Use sections:
## Scope Checked
## Issues Found
## Verdict

Under `## Verdict`, the first nonblank line must be exactly one of: `Approve`, `Request changes`,
`Reject`, or `Concur`.
