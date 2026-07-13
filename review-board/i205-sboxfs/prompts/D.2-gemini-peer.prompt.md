## OUTPUT FORMAT — READ FIRST

Your first emitted character must be `-` and your first line exactly `---`. Emit no preamble, plan,
narration, tool chatter, or code fence. AGY stdout is the complete artifact. You have no tools and
must not read files, list directories, run commands, or write any file.

Required frontmatter:

---
id: i205-sboxfs-D.2-gemini-peer
deliverable_id: i205-sboxfs
phase: D.2
role: peer
family: gemini
evidence_labels_used: [static-inspection]
reference_documents_consulted: [docs/specs/i205-sboxfs-spec.md, docs/v2/handoffs/2026-07-11_i205-sboxfs-implementation-kickoff.md, manifests/i205-sboxfs.yaml]
status: completed
---

# Peer Review — i205-sboxfs / D.2 / gemini

The H1 above must be the first Markdown content line after frontmatter. Under `## 7. Verdict`, the
first nonblank line must be exactly `Approve`, `Request changes`, `Reject`, or `Concur`.

## Role and evidence boundary

You are the Gemini peer implementation reviewer for `i205-sboxfs` at phase D.2, routed through AGY.
The implementation author family is Claude and is excluded from the counted board. Review the
static packet below as a fresh artifact. Do not carry forward any earlier finding or approval.

The frozen target is commit `2d7442b572525dc001542482ef4d0658b5480a2e`; do not repeat the full
identifier in your artifact. You have static-inspection evidence only. Do not invent file/line or
command-result claims beyond this packet. A static concern can support a non-approving peer verdict,
but must remain labeled static-inspection.

## Governing contract packet

Issue #205 adds one closed failure value, `sandbox-filesystem-denied`, for an OpenCode process denied
opening its own generated log. Every OpenCode capture owns a fresh wrapper-created runtime root and
reuses it for the version probe and existing primary/fallback attempts. Only the data and state homes
are rebound. The home, config home, and cache home are not set, cleared, or rebound.

The raw capture is inspected only after `capture-stable`. Strong Bun/SQLite markers bind
`local-cli-error` first. A structurally local, whole-line stderr signature naming this capture's
exact lexical or resolved log path binds `sandbox-filesystem-denied` second. The path comparison is
case-sensitive. Labels are colon-delimited. A trailer requires horizontal whitespace or a colon and
is limited, case-insensitively, to five portable filesystem phrases: permission denied, operation
not permitted, read-only file system, access denied, or no such file or directory. Foreign roots,
adjacent names, suffixes, cross-line tokens, arbitrary prose, and same-line HTTP/JSON envelopes do
not bind the local class.

After the closed enum is selected, the single snapshot is sanitized. All generic classes and every
downstream content use consume only the sanitized snapshot. The raw decision may persist only the
fixed enum value—no raw byte, root spelling, path, excerpt, diagnostic, or pre-sanitization hash.
F36 consumes sanitized stdout; its algorithms remain fixed while root-bearing bytes, hashes, and
otherwise-unchanged gate outcomes may intentionally differ. Model-written worker-file/F38 bytes are
outside this capture sanitizer and retain the existing acceptance/rejection gates and exact-byte
bindings.

`managed-group-drained` means the original process group returns ESRCH. `capture-stable` additionally
requires capture-pipe EOF, direct-child reap, and a matched nonce acknowledgement. Neither proves
tree-wide descendant termination. A descendant retaining a pipe prevents stability and fails
closed. A detached descendant that closes the pipes but retains an XDG path is an explicit residual.
Spool descriptors are unlinked before spawn, mode 0600, close-on-exec, and non-inheritable; this is
defense in depth, not a same-user boundary. Cleanup is identity-checked, fd-rooted, no-follow, and
best-effort, leaving residue on ambiguity, repopulation, or a non-empty root.

## Exact implementation packet

The frozen target changes exactly seven product paths:

1. `scripts/_lib/opencode_capture.py` is the narrow helper. It creates and records the per-capture
   root, supervises one child invocation in a fresh session/process group, owns unlinked spool
   descriptors, waits for the four stability conditions, selects the raw local enum, sanitizes a
   single final snapshot, persists only sanitized captures, and performs best-effort cleanup. Its
   classifier builds patterns from escaped capture literals and a fixed five-phrase trailer tuple.
2. `scripts/dispatch-family-review.sh` creates one root per OpenCode capture, runs the version probe
   and each existing attempt through the helper, validates the nonce/status channel, feeds only
   sanitized stdout/stderr downstream, supplies sanitized stdout to F36, emits paired redacted
   data/state markers into result and receipt metadata, and cleans up only after stability. The
   wrapper binds a local class on every attempt before capacity/generic logic. A local class on a
   fallback attempt is recorded, cannot be accepted as success even on exit zero with substantive
   verdict output, and stops every later fallback.
3. `scripts/verify-family-dispatch.sh` adds the closed enum value and shares one pair/exact-value
   marker predicate across results and manifest-declared receipt rows. If a manifest declares an
   inventory, missing/unreadable/unparseable files, a non-mapping root, a missing/non-list receipt
   collection, or a malformed row fail verification. Checks are limited to the current bundle's
   dispatch IDs; a historical row carrying neither marker remains compatible. Successful-fallback
   inference has one narrow exception: an exit-zero attempt is not success when the overall OpenCode
   result failed with a bound local class. Existing reason/count consistency checks still apply.
4. `examples/model-routing-opencode-fixture.py` contains wrapper-level positive/negative classifier
   cases, result and receipt marker mutations, missing/malformed inventory mutations, a primary 429
   followed by an exit-zero local-class fallback plus a sentinel later fallback, supervisor/process
   tests, sanitizer/hash checks, and cleanup ambiguity/repopulation cases. Its pinned groups contain
   17 isolation, 10 supervisor, 6 local-class, and 4 historical-compat assertions; grammar and
   declared-inventory edge cases are additional uncounted assertions.
5. `examples/model-routing-neuralwatt-opencode-live-probe.py` consumes the new class and checks that
   a real GLM route produces a completed receipt with paired markers, no failure class, and its
   route-attestation sidecar.
6. `templates/02-phase-dispatch-handoff.md` documents the enum, exact classifier grammar, per-attempt
   suppression, runtime/sanitizer boundary, residual risks, and result/receipt verification.
7. `CHANGELOG.md` records the additive interface and compatibility bounds.

No manifest, schema, route-attestation helper, strict-P3 core, global verifier driver, argv/config
discovery, receipt/result lock, fallback reason enum, or unrelated historical evidence is part of
the target delta.

## Peer-review questions

Stay on Peer quality/completeness rather than duplicating Alignment or Adversarial.

1. Are capture ownership, supervision, sanitation, persistence, and cleanup responsibilities
   separated cleanly enough to maintain without hidden coupling?
2. Is the helper boundary genuinely narrow, or does the shell/Python status channel create muddled
   ownership or split-brain risk?
3. Are producer and verifier responsibilities symmetric for result/receipt markers and the
   per-attempt fallback rule? Could one drift without a focused assertion failing?
4. Is the declared-inventory failure behavior understandable and proportionate while preserving
   manifests that do not declare the field and historical rows with neither marker?
5. Does the successful-fallback inference exception faithfully model the producer's truthful
   exit-zero attempt row, or does it make the result model confusing or too easy to spoof?
6. Is the fixed classifier grammar portable and maintainable? Are the label, separator, trailer,
   path, normalization, and precedence rules clear enough for a future maintainer?
7. Are the fixtures non-vacuous and readable—especially the receipt mutations and the sentinel that
   proves no later fallback ran? What important maintainability case is missing?
8. Are operator-facing failure semantics, best-effort cleanup language, and residual-risk docs
   honest and usable without overclaiming safety?
9. Is the amount and placement of code proportionate to this issue, and can a mid-level maintainer
   change it without follow-up questions?

## Redaction and honesty

Do not emit credentials, environment values, absolute paths, URLs, full hashes, capture identifiers,
or generated runtime-root/log spellings. Use repository-relative short labels. Never begin a body
line or table cell with secret-shaped `Word: value` text. Do not claim direct-run evidence.

## Required Template 03 sections

## 1. Completeness check
## 2. Diagram-prose cross-reference
## 3. Quality assessment
## 4. UX review
## 5. Issues found
Use Blocking, Should-fix, and Minor subsections. Respect the static evidence cap.
## 6. Positive observations
## 7. Verdict
## 8. Notes
