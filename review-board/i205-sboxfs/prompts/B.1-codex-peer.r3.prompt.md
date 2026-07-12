You are the Codex peer reviewer for `i205-sboxfs` at phase B.1, **round 3**.

Round 1 preserved your seven findings. The maintainer corrected the canonical
contract and the spec was rewritten. You are re-reviewing the corrected bytes.
Do not re-litigate round 1; judge what is in the tree now.

Output only one verdict-shaped Markdown artifact. Do not wrap it in a code
fence. Do not add commentary before or after the artifact. If you write a file,
write exactly to `review-board/i205-sboxfs/B.1-codex-peer.r3.md`; stdout may
contain the same artifact.

## Redaction-safe prose (mandatory)

The artifact is scanned for secrets and a violation fails the dispatch. Never
begin a line, bullet, or table cell with a word followed by a colon and a value
— for example `Signature: ...`, `Key: ...`, `Token: ...`, `Auth: ...`,
`Password: ...`. Such labels parse as secret-bearing key/value pairs. Write the
same content as a sentence instead ("The signature is ..."). Do not paste API
keys, bearer tokens, or full SHA-256 values.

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
  `/Users/jonathanoh/Developer/workspaces/wt-i205-sboxfs`, based on `a1d0e3e4`.
- The implementation has NOT been written. Phase C is gated on this round.

## Disposition of your round-1 findings

All seven were accepted except the precedence one, which the maintainer accepted
*in your favor*. The corrected contract is:

1. `local-cli-error` (strong Bun/SQLite migration markers, matched anywhere) is
   FIRST and unchanged.
2. `sandbox-filesystem-denied` is SECOND, above every HTTP, auth, timeout, and
   generic-output class.

Collision rules: a strong Bun/SQLite marker anywhere plus the sandbox signature
MUST stay `local-cli-error`; a genuine local denial line plus HTTP/auth/output
markers elsewhere (or a trailing permission-denied phrase on the denial line
itself) MUST be `sandbox-filesystem-denied`; an upstream HTTP/JSON envelope on
the SAME stderr line as the quoted path MUST be a near miss.

The spec now also claims to have closed these, and each is your target:

- The regex engine is named (Python `re`).
- Stderr-only, and even adjacency, were judged NOT sufficient: plain upstream
  prose with no HTTP or JSON marker (`provider said FileSystem.open
  (/tmp/x/opencode/log/opencode.log)`) defeats an adjacency-only rule. The
  signature is now anchored to the WHOLE LINE and must match the grammar a real
  local open denial emits — an optional local diagnostic label (`unknown`,
  `error`, `fatal`, or a POSIX errno name), the open call, the parenthesized
  absolute path, and optionally a trailing errno phrase, then end-of-line.
  Any leading or trailing prose, or any JSON/HTTP envelope, fails the anchors.
- Slash and name boundaries reject the adjacent-directory-name and `.bak` cases.
- There is now ONE cleanup owner installed once at script scope, with a resource
  registry (lock files, ephemeral capture files, the exact generated directory).
  Later lock sites register and unregister and never install or clear competing
  traps. Signal handlers exit 130 / 129 / 143 through the single exit cleanup
  rather than swallowing the signal. A destructive-removal guard refuses to
  remove an empty, relative, dotted, root, or non-template path.
- Per attempt the wrapper classifies the RAW ephemeral stderr, binds that class
  to that attempt, then atomically sanitizes both streams onto the canonical
  paths. Every 429 / substantiveness / fallback / hash / F36 / F38 / attestation
  consumer runs only after sanitization.
- The `--version` probe is treated as a generated-path surface too: captured
  ephemerally and sanitized before `cli_version`, the probe hash, or any log
  line is derived.
- The scrub replaces the realpath, lexical, JSON-escaped, and file-URI spellings
  and finally the bare sentinel (the root basename), longest-first, and then
  asserts the sentinel is absent and fails closed if not.
- Child-created FILES are treated as a third leak surface alongside the two
  streams. OpenCode may write the verdict directly to the expected
  `--artifact-path` (the ordinary `worker_file` source), or write a
  verdict-shaped sibling that F38 promotes while PRESERVING the source. Those
  bytes never pass through the stdout/stderr scrub. The wrapper therefore
  snapshots pre-dispatch existence of the expected artifact and the bounded F38
  candidate set, and registers every path the snapshot proves ABSENT with the
  cleanup owner BEFORE launching the child (post-attempt registration could not
  clean a SIGTERM arriving mid-attempt). Ownership is provisional and is released
  once the file has been scrubbed and consumed, so a normal completion never
  deletes the artifact it just produced. The fresh files are scrubbed and
  sentinel-scanned before verdict-shape validation, hashing, F36/F38 promotion
  and provenance, the evidence-cap post-scan, and route-attestation evidence.
  A pre-existing path is never registered and never deleted.


## What changed since round 2 — review THESE bytes

Your three round-2 blockers were **accepted**. The design was then corrected twice
more by independent architecture review. The spec you are reviewing now says:

- **The executed prompt bytes are UNCHANGED.** An earlier draft rewrote the prompt
  to point the child at a private target; that is **forbidden** (R-13 blind review
  binds `intent.prompt_path` to `result.prompt_sha256`, and
  `docs/logs/2026-06-21_opencode-output-location-contract.md` explicitly rejected
  dispatcher prompt injection). It is withdrawn.
- **Exclusive lease + quarantine at the canonical paths.** A stable per-artifact
  lease; a same-filesystem `.inflight/<capture-id>/`; `renameat` quarantine of any
  pre-existing canonical entry (never opened, followed, or deleted); then an
  `O_CREAT|O_EXCL|O_NOFOLLOW` **reservation** of a wrapper-owned inode at the
  unchanged, prompt-named path. Predecessors are **atomically restored** on
  failure/signal; the canonical artifact is superseded **only after validation**.
- **Staging stays inside `--dir`** — staging in `/tmp` could make OpenCode refuse
  the write and recreate this very denial.
- **F38 narrows to a closed, pre-reserved bounded set**; an arbitrarily announced
  path **fails closed**. Accepted F38 bytes persist only as a sanitized
  capture-specific `.raw` provenance copy.
- **fd-stable consumption**: quarantine the post-child inode, open once with
  `O_NOFOLLOW`, pin by `fstat`, and let every consumer read those bytes.
- **The classifier is bound to THIS capture's generated XDG log path** — the matched
  path must equal the lexical or realpath form of
  `<this capture's XDG_DATA_HOME>/opencode/log/opencode.log`. A grammatically perfect
  denial naming a foreign root is now a near miss.
- **Process groups** via `Popen(start_new_session=True)` (no `setsid` on macOS). The
  wrapper reaps its **direct child** only and proves the group is gone via
  `kill(-pgid,0)` → `ESRCH`. Named residuals: hostile same-UID writer, `SIGKILL`,
  deliberate daemonization into a new session. Guarantees cover
  **framework-cooperating concurrency** only.
- **CX-3** remains an explicitly accepted bound, now shrunk to exact reproduction of
  the random wrapper root.

Attack these. In particular: does the lease/reservation actually make a competing
exclusive create lose? Is any predecessor restore non-atomic or lossy? Can the
closed F38 set still be escaped? Does any consumer still read by pathname?

## Inspect

- `docs/specs/i205-sboxfs-spec.md` (the corrected spec — primary target)
- `manifests/i205-sboxfs.yaml`
- `docs/trackers/i205-sboxfs.md`
- `docs/v2/handoffs/2026-07-11_i205-sboxfs-implementation-kickoff.md` (the
  controlling contract at `a1d0e3e4`)
- the OpenCode classifier, the OpenCode dispatch arm, the `--version` probe, and
  the existing lock/trap sites in `scripts/dispatch-family-review.sh`
- `OPENCODE_FAILURE_CLASSES` in `scripts/verify-family-dispatch.sh`

Run or inspect:
- `git status --short --branch`
- `git diff --name-only main`
- `bash scripts/verify-schema.sh --manifest manifests/i205-sboxfs.yaml`
- `bash scripts/verify-changed-path-scope.sh --manifest manifests/i205-sboxfs.yaml --base main`

If your shell cannot start, say so explicitly and label your evidence as static
inspection rather than claiming direct-run command results.

## Judge

1. Does the spec faithfully implement the canonical order and all three
   collision rules?
2. Is the structural local-diagnostic guard actually sufficient? Try to
   construct a genuine local denial it suppresses, and an upstream stderr body
   it still swallows.
3. Is the single-cleanup-owner design correct against the wrapper as it exists —
   does it really eliminate competing traps, release both locks, produce the
   right signal statuses (129/130/143 for HUP/INT/TERM), and is the
   destructive-removal guard tight? Note the fixture signals the WRAPPER process
   mid-attempt, not the child; attack whether that actually exercises the traps
   and whether provisional ownership has a window where a file can still strand.
4. Is classify-raw-bind-then-sanitize coherent, and have you found any consumer
   that would still read pre-sanitized bytes?
5. Does the five-needle scrub plus sentinel backstop actually make a leak
   impossible, and is the acceptance evidence real rather than assumed?
5a. Is the child-created-file surface genuinely closed? Attack the freshness
   snapshot (TOCTOU, a candidate created between snapshot and dispatch, a
   symlinked or pre-existing candidate), the ordering claim (does anything
   validate, hash, promote, or attest before the scrub?), the F38 **preserved
   source** sibling specifically, and the guarantee that a pre-existing file is
   never registered or deleted.
6. Do the manifest assertions pin the behavior they claim, including the
   `local-cli-error` collision?
7. Is the Phase 0 allowlist sufficient without touching `route_attestation.py`,
   route-attestation profiles, receipt schemas, `strict_p3_core`, AGY health
   code, or `scripts/verify-all.sh`?

Use sections:
## Scope Checked
## Issues Found
## Verdict

Under `## Verdict`, the first nonblank line must be exactly one of: `Approve`,
`Request changes`, `Reject`, or `Concur`.
