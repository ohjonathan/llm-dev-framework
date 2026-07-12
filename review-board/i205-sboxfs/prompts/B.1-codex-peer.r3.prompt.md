You are the Codex peer reviewer for `i205-sboxfs` at phase B.1, **round 3**.

Output only one verdict-shaped Markdown artifact. Do not wrap it in a code fence.
Do not add commentary before or after the artifact. If you write a file, write
exactly to `review-board/i205-sboxfs/B.1-codex-peer.r3.md`; stdout may contain the
same artifact.

## Redaction-safe prose (mandatory)

The artifact is scanned for secrets and a violation fails the dispatch. Never
begin a line, bullet, or table cell with a word followed by a colon and a value —
for example `Signature: ...`, `Key: ...`, `Token: ...`, `Auth: ...`. Such labels
parse as secret-bearing key/value pairs. Write the same content as a sentence
instead ("The signature is ..."). Do not paste API keys, bearer tokens, or full
SHA-256 values.

Required frontmatter:
---
id: i205-sboxfs-B.1-codex-peer-r3
deliverable_id: i205-sboxfs
phase: B.1
role: peer
family: codex
evidence_labels_used: [direct-run]
status: completed
---

# B.1 Codex Peer Review (Round 3)

Review target:
- Issue: https://github.com/ohjonathan/llm-dev-framework/issues/205
- Branch `codex/issue-205-opencode-sandbox-fs`, worktree
  `/Users/jonathanoh/Developer/workspaces/wt-i205-sboxfs`. The slice parent is
  `7f39216d`; the controlling kickoff is the one at that baseline.
- The implementation has NOT been written. Phase C is gated on this round.

## Your three round-2 blockers were all accepted

Two subsequent drafts of the fix were themselves found unimplementable and are
**WITHDRAWN**. They are listed here only so you can confirm they are gone. **None
of them is the current model:**

- *WITHDRAWN* — the absence-snapshot / provisional-registration ownership model
  (snapshotting existence, registering "proven absent" paths before child launch,
  de-registering on success).
- *WITHDRAWN* — rewriting the prompt so the child writes to a private target. R-13
  blind review binds `intent.prompt_path` bytes to `result.prompt_sha256`, and
  `docs/logs/2026-06-21_opencode-output-location-contract.md` explicitly rejected
  dispatcher-level prompt injection.
- *WITHDRAWN* — staging under the XDG runtime root in `/tmp`, which is outside
  `--dir`, where OpenCode may refuse the model-tool write and recreate this very
  filesystem denial.

## The current model — review THESE bytes

OpenCode has **no CLI flag for its output path**. `--artifact-path` is the
*wrapper's* argument; the target reaches the model inside the prompt body. The
**executed prompt bytes are unchanged**, and `--dir` stays at the adopter root so
the seat can read the source. The child therefore keeps writing to the
**unchanged, prompt-named expected artifact**, and the wrapper makes that safe by
owning the *inode behind that path*:

- a stable **per-artifact lease lock** (fixed name derived from the artifact path,
  existing stale-owner semantics, registered with the single cleanup owner) so
  concurrent wrappers cannot quarantine each other's reservations;
- a same-filesystem `<artifact-root>/.inflight/<capture-id>/`, exclusively created;
  failed creation or a failed ownership/`lstat` check **refuses the dispatch** with
  no child launched;
- pre-launch, under the lease: **`renameat`-quarantine** any pre-existing canonical
  entry (never opened, followed, or deleted), then **`O_CREAT|O_EXCL|O_NOFOLLOW`
  reserve** a wrapper-owned regular inode at that unchanged path;
- post-child: **`renameat`-quarantine the current inode**, open it **once** with
  `O_NOFOLLOW`, pin it by `fstat` (dev+inode), and let **every** consumer — scrub,
  sentinel assertion, verdict-shape validation, hashing, F36/F38 promotion and
  provenance, evidence-cap post-scan, route-attestation evidence — read those
  **fd-stable bytes**, never a second open by pathname;
- failure/signal: kill and reap the child's process group, remove only lease-owned
  entries, and **atomically restore the quarantined predecessors**, so a
  pre-existing artifact is byte-unchanged;
- success: atomically replace the canonical path with sanitized bytes **only after
  successful validation**; a destination symlink is replaced, never followed;
- **F38 narrows to a CLOSED, pre-reserved bounded set** (the existing deterministic
  fallback names). An arbitrarily announced write-message path cannot be owned
  before the child names it, so it now **fails closed**. Accepted F38 bytes persist
  only as a sanitized capture-specific `.raw` provenance copy, to which the
  existing promoted-path/hash fields bind; no unsanitized source remains;
- signals: process groups via `Popen(start_new_session=True)` (macOS has no
  `setsid`); TERM the group, bounded KILL, reap the **direct child**, prove the
  group is gone via `kill(-pgid, 0)` → `ESRCH`; exit `129`/`130`/`143`;
- the classifier is **bound to this capture's generated XDG log path**: the matched
  path must equal the lexical or realpath form of
  `<this capture's XDG_DATA_HOME>/opencode/log/opencode.log`. A grammatically
  perfect denial naming a foreign root is a **near miss**. The strong Bun/SQLite
  root-cause class still wins first.

Stated OS boundary: guarantees cover **framework-cooperating concurrency** only.
Named residuals, absent an OS sandbox: an arbitrary hostile same-UID writer,
`SIGKILL` to the wrapper, and descendants that deliberately daemonize into a new
session.

## Inspect

- `docs/specs/i205-sboxfs-spec.md` (primary target)
- `manifests/i205-sboxfs.yaml`, `docs/trackers/i205-sboxfs.md`
- `docs/reviews/i205-sboxfs-B.3-canonical-verdict.md`
- `docs/logs/2026-06-21_opencode-output-location-contract.md`
- the OpenCode dispatch arm, F38 candidate discovery, the lock/trap sites, and the
  `--version` probe in `scripts/dispatch-family-review.sh`
- `OPENCODE_FAILURE_CLASSES` in `scripts/verify-family-dispatch.sh`
- `scripts/verify-blind-review.sh` (the R-13 prompt-bytes binding)

Run or inspect:
- `git status --short --branch`
- `git diff --name-only main`
- `bash scripts/verify-schema.sh --manifest manifests/i205-sboxfs.yaml`
- `bash scripts/verify-changed-path-scope.sh --manifest manifests/i205-sboxfs.yaml --base main`

If your shell cannot start, say so explicitly and label your evidence as static
inspection rather than claiming direct-run command results.

## Judge

1. Does the **lease plus reservation** actually make a competing exclusive create
   at the canonical path *lose*? Can two wrappers quarantine each other? Can the
   lease be stolen, leaked across a crash, or reclaimed while still live?
2. Is any **predecessor restore** non-atomic, lossy, or skippable — across failure,
   each signal, a refused `.inflight` creation, and a crash between quarantine and
   reservation?
3. Can the **closed F38 set** still be escaped? Is failing closed on announced
   paths a correct and complete narrowing of the existing behavior?
4. Does **any** consumer still read by pathname instead of the `fstat`-pinned
   fd-stable bytes? Can an inode swap reach hashing, promotion, provenance, or
   attestation?
5. Are the **executed prompt bytes genuinely unchanged**, so R-13 blind review and
   the `result.prompt_sha256` binding still hold?
6. Does **process-group** handling terminate promptly — bash defers a trapped
   signal while waiting on a synchronous foreground child — produce `129`/`130`/`143`,
   and drain the group? Are the stated residuals honest rather than overclaimed?
7. Is the **capture-bound classifier** correct: does it reject a foreign root while
   still matching a genuine denial, given classification runs on raw stderr before
   the scrub?
8. Do the manifest assertions and the fixture output contract pin what they claim,
   with no double-counting between the two `PASS` prefixes?
9. Is the Phase 0 allowlist sufficient without touching `route_attestation.py`,
   route-attestation profiles, receipt schemas, `strict_p3_core`, AGY health code,
   or `scripts/verify-all.sh`?

Use sections:
## Scope Checked
## Issues Found
## Verdict

Under `## Verdict`, the first nonblank line must be exactly one of: `Approve`,
`Request changes`, `Reject`, or `Concur`.
