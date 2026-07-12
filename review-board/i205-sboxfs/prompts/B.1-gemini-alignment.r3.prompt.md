## OUTPUT FORMAT — READ THIS FIRST, IT OVERRIDES EVERYTHING ELSE

**The first character you emit must be a hyphen. Your first line must be exactly
`---` and nothing else.**

A previous attempt at this exact dispatch FAILED because it emitted planning
narration before the document — lines like "I will read the spec file…", "I will
list the directory…". Any such line invalidates the dispatch. There is no
recovery and no second parse.

Therefore:

- Emit **no** preamble, **no** plan, **no** narration, **no** "I will …" lines,
  **no** commentary before or after the document, and **no** code fence.
- You have **no tools** for this task and you need none. Do **not** read files,
  list directories, run shell commands, call Edit, or write any file. Everything
  required to answer is contained in the static packet below. The repository is
  **not** available to you; do not attempt to open it.
- Your entire response is exactly one verdict-shaped Markdown document: the YAML
  frontmatter block, then an H1, then the required sections.

You are the Gemini alignment reviewer for `i205-sboxfs` at phase B.1, **round
2**, routed through AGY. Use static-inspection evidence only; AGY print-mode
stdout is the artifact.

## Redaction-safe prose (mandatory)

The artifact is scanned for secrets and a violation fails the dispatch. Never
begin a line, bullet, or table cell with a word followed by a colon and a value
— for example `Signature: ...`, `Key: ...`, `Token: ...`, `Auth: ...`. Such
labels parse as secret-bearing key/value pairs. Write the same content as a
sentence instead ("The signature is ...").

Artifact path for redispatch preflight only — do not echo this path in the
artifact body: `review-board/i205-sboxfs/B.1-gemini-alignment.r3.md`.

Required frontmatter:
---
id: i205-sboxfs-B.1-gemini-alignment-r3
deliverable_id: i205-sboxfs
phase: B.1
role: alignment
family: gemini
evidence_labels_used: [static-inspection]
reference_documents_consulted: [docs/specs/i205-sboxfs-spec.md, manifests/i205-sboxfs.yaml, docs/v2/handoffs/2026-07-11_i205-sboxfs-implementation-kickoff.md, docs/specs/issue-198-agy-health-classification-spec.md]
status: completed
---

# B.1 Gemini Alignment Review (Round 3)

Review target:
- Issue: https://github.com/ohjonathan/llm-dev-framework/issues/205
- Branch `codex/issue-205-opencode-sandbox-fs`, based on `a1d0e3e4`. The
  implementation has not been written; Phase C is gated on this round.

Round 1 approved an earlier spec. The maintainer then CORRECTED the canonical
contract and the spec was rewritten. Check the revised spec against the
corrected contract, not against round 1.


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

Static packet — the corrected canonical contract:
- The classifier order is exactly: (1) `local-cli-error` for strong Bun/SQLite
  migration signatures, matched anywhere in the capture; (2)
  `sandbox-filesystem-denied` for the strong local stderr log-path signature;
  then `rate-limit-429`, `auth-401-403`, `not-found-404`, `server-5xx`,
  `timeout`, `missing-auth`, `malformed-output`.
- `local-cli-error` stays FIRST. An earlier draft placed the new class first;
  the maintainer rejected that, because a Bun/SQLite migration marker is direct
  evidence of the root-cause local fault and a log-open denial beside it is a
  secondary logger symptom.
- Three collision rules. A strong Bun/SQLite marker anywhere together with the
  sandbox signature must remain `local-cli-error`. A genuine local denial line
  together with HTTP, auth, or output markers elsewhere in the capture — or with
  a trailing permission-denied phrase on the denial line itself — must be
  `sandbox-filesystem-denied`. An upstream HTTP or JSON error envelope on the
  SAME stderr line as the quoted log path must be a near miss and keep its
  existing upstream class.
- Matching stderr only was judged NOT sufficient, and neither was requiring the
  path to sit adjacent to the open call: plain upstream prose carrying no HTTP or
  JSON marker would still match. The signature is therefore anchored to the whole
  line and must match the grammar a real local open denial emits — an optional
  local diagnostic label, the open call, the parenthesized absolute path, and an
  optional trailing errno phrase, then end of line. Leading prose, trailing
  prose, and any JSON or HTTP envelope all fail the anchors and are near misses.
- Slash boundaries around the log path and a name boundary after it reject an
  adjacent directory name and a backup-suffixed file. Bare open calls, another
  file, cross-line tokens, and stdout prose naming the log must not match.
- Exactly one new member joins the closed enum, in the producer, verifier,
  deterministic fixture, live-probe consumer, Template 02, and CHANGELOG.
  Unknown classes still fail closed.
- Every OpenCode capture gets one private wrapper-owned writable runtime root
  with distinct data and state homes, scoped to the version probe and every
  primary and fallback attempt of that capture, reused across that capture's
  bounded retries, never shared across captures.
- There is ONE cleanup owner, installed once, with a registry of the exact lock
  files, ephemeral capture files, and generated directory. Later lock sites
  register and unregister and never install or clear competing traps. Signal
  handlers exit with the conventional 128-plus-signal statuses through the
  single exit cleanup rather than swallowing the signal. A destructive-removal
  guard refuses empty, relative, dotted, root, or off-template paths.
- Per attempt the wrapper classifies the raw ephemeral stderr, binds that class
  to that attempt, then atomically sanitizes both streams onto the canonical
  paths. Rate-limit detection, substantiveness, fallback selection, hashing,
  promotion, results, receipts, logs, and attestation evidence all run only
  after sanitization. The version probe is sanitized the same way before its
  version string or hash is derived.
- The scrub replaces the realpath, lexical, JSON-escaped, and file-URI spellings
  of the root and finally the bare sentinel, longest first, then asserts the
  sentinel is absent and fails closed if not.
- Files the child itself creates are a third leak surface, alongside the output
  and error streams. OpenCode may write the verdict directly to the expected
  artifact path, or write a verdict-shaped sibling file that the F38 recovery
  promotes while preserving the source. Those bytes never pass through the
  stream scrub, so the wrapper snapshots which of those paths existed before the
  dispatch and registers every path proven absent with the cleanup owner BEFORE
  the child is launched, because registering afterwards could not clean up a
  termination arriving mid-attempt. That ownership is provisional and is released
  once the file has been cleaned and consumed, so a normal completion never
  deletes the artifact it just produced. The fresh files are scrubbed and
  sentinel-scanned before shape validation, hashing, promotion, provenance, or
  attestation. A pre-existing path is never registered and never deleted.
- Overriding the home directory, config home, or cache home is forbidden, and
  the user's own OpenCode state must never be modified or deleted.
- The redacted command-environment object gains only the two XDG entries, each
  with a fixed redaction marker. The generated path must never be persisted.
- The manifest uses schema version 2.1.0 and requires post-board falsification.
- The deliverable author family is `claude`. The counted B.1, D.2, and D.5
  families are `codex`, `gemini` through AGY, and attested `glm`. Claude holds
  no counted seat.

Alignment questions to answer:
- Does the revised spec state the canonical order correctly, with the local CLI
  class first and the new class second?
- Does it state all three collision rules, and are they mutually consistent?
- Is the structural locality requirement consistent with the doctrine that a
  local substrate fault must never be misattributed to the upstream provider,
  and that an upstream fault must never be relabelled as a local one?
- Does the one-cleanup-owner design satisfy the requirement that no later site
  installs or clears a competing handler, and that signals still fail?
- Does classify-raw-bind-then-sanitize satisfy the no-stranded-output and
  never-persist requirements?
- Does the child-created-file treatment close the third leak surface without
  ever deleting a pre-existing path, and does it run before every consumer?
- Does anything conflict with a stated invariant, the issue #198 precedent, or
  the strict-P3 authorship-exclusion rule?

Do not claim direct-run evidence. Do not assert the presence or absence of code
you have not been shown; confine findings to the packet above.

Use sections:
## Alignment Checks
## Issues Found
## Verdict

Under `## Verdict`, the first nonblank line must be exactly one of: `Approve`,
`Request changes`, `Reject`, or `Concur`.
