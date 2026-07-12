## OUTPUT FORMAT — READ THIS FIRST, IT OVERRIDES EVERYTHING ELSE

**The first character you emit must be a hyphen. Your first line must be exactly
`---` and nothing else.**

An earlier attempt at this dispatch FAILED because it emitted planning narration
before the document — lines like "I will read the spec file…", "I will list the
directory…". Any such line invalidates the dispatch. There is no recovery and no
second parse.

Therefore:

- Emit **no** preamble, **no** plan, **no** narration, **no** "I will …" lines,
  **no** commentary before or after the document, and **no** code fence.
- You have **no tools** for this task and you need none. Do **not** read files,
  list directories, run shell commands, call Edit, or write any file. Everything
  required is in the static packet below. The repository is **not** available to
  you; do not attempt to open it.
- Your entire response is exactly one verdict-shaped Markdown document: the YAML
  frontmatter block, then an H1, then the required sections.

You are the Gemini alignment reviewer for `i205-sboxfs` at phase B.1, **round 3**,
routed through AGY. Use static-inspection evidence only; AGY print-mode stdout is
the artifact.

## Redaction-safe prose (mandatory)

Never begin a line, bullet, or table cell with a word followed by a colon and a
value — for example `Signature: ...`, `Key: ...`, `Token: ...`, `Auth: ...`. Such
labels parse as secret-bearing key/value pairs and fail the scan. Write the same
content as a sentence instead ("The signature is ...").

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
reference_documents_consulted: [docs/specs/i205-sboxfs-spec.md, manifests/i205-sboxfs.yaml, docs/reviews/i205-sboxfs-B.3-canonical-verdict.md, docs/logs/2026-06-21_opencode-output-location-contract.md]
status: completed
---

# B.1 Gemini Alignment Review (Round 3)

Review target:
- Issue: https://github.com/ohjonathan/llm-dev-framework/issues/205
- Branch `codex/issue-205-opencode-sandbox-fs`. The slice parent is `7f39216d`;
  the controlling kickoff is the one at that baseline. The implementation has not
  been written; Phase C is gated on this round.

You approved round 2. **The Codex peer's three round-2 blockers** were accepted,
and the design was then corrected twice more by independent architecture review.
Check the current spec against the corrected contract, not against round 2.

## Withdrawn designs — confirm they are gone; none is the current model

- *WITHDRAWN* — the absence-snapshot / provisional-registration ownership model
  (snapshotting existence, registering "proven absent" paths before the child
  launches, de-registering on success).
- *WITHDRAWN* — rewriting the prompt so the child writes to a private target. R-13
  blind review binds the intent prompt bytes directly to the receipt prompt hash,
  and the 2026-06-21 output-location contract explicitly rejected
  dispatcher-level prompt injection because it breaks blind review for
  prompt-inputs dispatches.
- *WITHDRAWN* — staging under the XDG runtime root in the system temp directory,
  which lies outside the directory OpenCode was pointed at, where OpenCode may
  refuse the model-tool write and recreate this very filesystem denial.

## Static packet — the current contract

- The classifier order is exactly: first the local CLI class for strong Bun and
  SQLite migration signatures, matched anywhere in the capture; second the sandbox
  class for the strong local error-stream log-path signature; then rate limit,
  authentication, not found, server error, timeout, missing credentials, and the
  catch-all output class.
- Three collision rules. A strong migration marker anywhere together with the
  sandbox signature stays the local CLI class. A genuine local denial line with
  network or authentication markers elsewhere, or a trailing permission-denied
  phrase on the denial line, is the sandbox class. An upstream envelope on the same
  error-stream line as the quoted path is a near miss.
- The signature is matched on the error stream only, anchored to the whole line,
  allowing only an optional local diagnostic label and an optional trailing errno
  phrase. Leading prose, trailing prose, a bare open call, an adjacent directory
  name, a backup suffix, tokens split across lines, and prose on the output stream
  are all near misses.
- The signature is additionally **bound to this capture's generated data-home log
  path**: the matched path must equal the lexical or resolved form of this
  capture's own data home plus the OpenCode log location. Only the data home is
  used, because no observed OpenCode layout justifies the state home. A
  grammatically perfect denial naming a foreign root is therefore a near miss, and
  an upstream imitation would have to reproduce the random wrapper root it cannot
  know.
- **The executed prompt bytes are unchanged.** OpenCode has no command-line flag
  for its output path; the wrapper's own artifact-path argument is a wrapper
  contract, and the target reaches the model inside the prompt body. The directory
  OpenCode is pointed at remains the adopter root.
- The child keeps writing to the **unchanged, prompt-named expected artifact**. The
  wrapper makes that safe by owning the inode behind that path: a stable
  per-artifact **lease lock** with existing stale-owner semantics, registered with
  the single cleanup owner; a same-filesystem in-flight directory per capture,
  exclusively created, whose failed creation or failed ownership check **refuses
  the dispatch** with no child launched; an atomic **quarantine by rename** of any
  pre-existing canonical entry, which is never opened, followed, or deleted; and an
  exclusive, no-follow **reservation** of a wrapper-owned regular inode at that
  unchanged path.
- After the child returns or is reaped, the current inode at each reserved path is
  quarantined by rename, opened **once** with no-follow, pinned by its device and
  inode numbers, and read into a quarantined buffer. Every consumer — the scrub,
  the leak assertion, shape validation, hashing, promotion, provenance, the
  evidence cap, and attestation — reads those stable bytes, never a second open by
  pathname.
- On failure or signal, after the child's process group is killed and reaped, only
  lease-owned entries are removed and the quarantined predecessors are **atomically
  restored**, so a pre-existing artifact is byte-unchanged. On success the canonical
  path is atomically replaced with sanitized bytes **only after successful
  validation**.
- **F38 recovery narrows to a closed, pre-reserved bounded set** of deterministic
  fallback names. An arbitrarily announced write-message path cannot be owned before
  the child names it and now **fails closed**. Accepted bytes persist only as a
  sanitized capture-specific provenance copy under the raw-capture directory, to
  which the existing promoted-path and hash fields bind. No unsanitized source
  remains.
- Signal handling creates a new session for the child, then terminates the group,
  escalates to a forced kill after a bounded grace period, reaps the **direct
  child**, proves the ordinary group is gone, and exits with the conventional
  128-plus-signal statuses.
- The stated OS boundary: guarantees cover **framework-cooperating concurrency**
  only. Named residuals, absent an operating-system sandbox, are an arbitrary
  hostile same-user writer, an unblockable kill of the wrapper, and descendants
  that deliberately detach into a new session. The spec does not claim user-space
  pathname logic can distinguish those.
- Overriding the home, config, or cache directories is forbidden, and the user's
  own OpenCode state is never modified or deleted. The redacted command-environment
  object gains only the two data and state entries, each with a fixed marker.
- The manifest uses schema version 2.1.0 and requires post-board falsification. The
  deliverable author family is `claude`; the counted families are `codex`, `gemini`
  through AGY, and attested `glm`. Claude holds no counted seat.

## Alignment questions to answer

- Does the current spec conform to the corrected contract, with the local CLI class
  first and the sandbox class second, and all three collision rules consistent?
- Is binding the signature to this capture's own generated log path consistent with
  the doctrine that a local substrate fault must never be blamed on the upstream
  provider, and that an upstream fault must never be relabelled as local?
- Do the **lease, quarantine, reservation, and restore** semantics preserve the
  rule that the wrapper never destroys or corrupts an artifact it did not create?
- Is leaving the **executed prompt bytes unchanged** consistent with the R-13 blind
  review binding and the 2026-06-21 output-location decision?
- Is narrowing F38 to a closed pre-reserved set, with announced paths failing
  closed, consistent with the framework's existing fail-closed containment posture?
- Does anything conflict with a stated invariant, the issue #198 precedent, or the
  strict-P3 authorship-exclusion rule?

Do not claim direct-run evidence. Do not assert the presence or absence of code you
have not been shown; confine findings to the packet above.

Use sections:
## Alignment Checks
## Issues Found
## Verdict

Under `## Verdict`, the first nonblank line must be exactly one of: `Approve`,
`Request changes`, `Reject`, or `Concur`.
