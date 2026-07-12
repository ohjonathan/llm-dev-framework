## OUTPUT FIRST — STATIC PACKET ONLY

Your first emitted character must be `-` and your first line exactly `---`. Emit only the final
artifact: no plan, tool narration, preamble, code fence, or trailing commentary.

Do not use tools. Do not read files, list directories, run commands, or write a file. The complete
review packet is below. Your first action is to write the verdict artifact from this packet. Finish
within the existing AGY execution window.

The wrapper will persist the exact stdout artifact at
`review-board/i205-sboxfs/D.2-gemini-peer.r2.md`.

Required frontmatter:

---
id: i205-sboxfs-D.2-gemini-peer-r2
deliverable_id: i205-sboxfs
phase: D.2
role: peer
family: gemini
evidence_labels_used: [static-inspection]
reference_documents_consulted: [docs/specs/i205-sboxfs-spec.md, docs/v2/handoffs/2026-07-11_i205-sboxfs-implementation-kickoff.md, manifests/i205-sboxfs.yaml]
status: completed
---

# Peer Review — i205-sboxfs / D.2 Round 2 / gemini

Under `## Verdict`, the first nonblank line must be exactly `Approve`, `Request changes`,
`Reject`, or `Concur`.

## Role and evidence boundary

You are the fresh Gemini peer implementation reviewer, routed through AGY. The Claude author is
excluded. Round 1 failed mechanically and is excluded: do not carry forward, cite, or infer any
earlier verdict or finding. Review only the supplied static packet. Do not claim command, file-line,
or repository-execution evidence. A concern may support a non-approving verdict, but keep it labeled
static-inspection and distinguish a proved packet inconsistency from a question needing execution.

The frozen target is `2d7442b572525dc001542482ef4d0658b5480a2e`. Bind this static review to that
identifier, but do not echo the full identifier in the artifact.

## Frozen contract packet

The target changes exactly seven product paths and no manifest, schema, route-attestation helper,
strict-P3 core, global verifier driver, fallback-reason enum, lock protocol, or unrelated evidence.

The additive behavior is:

1. A new closed failure value, `sandbox-filesystem-denied`, is selected only after a capture reaches
   stability. Strong Bun/SQLite evidence keeps precedence. The local signature must name this
   capture's exact case-sensitive lexical or resolved OpenCode log path. The bare
   `FileSystem.open(path)` form is valid. A label is optional and, when present, is limited to the
   recognized local labels and must be colon-delimited. A trailer is optional and, when present,
   requires horizontal whitespace or a colon before one of five fixed portable filesystem phrases.
   Foreign roots, adjacent names, suffix prose, cross-line matches, and HTTP/JSON envelopes do not
   bind. Normalization is limited to carriage return and JSON escaped slash.
2. Every OpenCode capture owns a fresh wrapper-created runtime root. Its version probe and existing
   primary/fallback attempts reuse that root; different captures never share one. Only XDG data and
   state homes are rebound. Home, config, and cache discovery remain unchanged.
3. Each attempt reaches capture stability before raw local selection. The closed enum is bound,
   captures are sanitized once, and generic classification runs only without a local class. A local
   class on a fallback attempt cannot be accepted even with exit zero and substantive output, and
   it suppresses every later fallback.
4. Capture stability requires capture-pipe EOF, direct-child reap, nonce acknowledgement, and the
   original process group returning ESRCH. It does not prove tree-wide termination. Unlinked 0600,
   close-on-exec spools and identity-checked, fd-rooted, no-follow cleanup are defense in depth;
   cleanup is best effort and leaves residue on ambiguity, repopulation, or a non-empty root.
5. Raw bytes may influence only the fixed local enum. All persisted capture-derived content,
   diagnostics, route evidence, and hashes use the sanitized snapshot. F36 consumes sanitized
   stdout. Model-written worker-file/F38 bytes remain outside this capture sanitizer and retain all
   existing acceptance gates and exact-byte bindings.
6. New OpenCode results and appended receipts carry paired redacted data/state markers. One shared
   verifier rule enforces both-or-neither and exact values. A manifest-declared receipt inventory
   fails closed when missing, unreadable, unparseable, structurally malformed, or row-malformed;
   matching is limited to the current bundle. Historical rows with neither marker remain valid.

Implementation responsibilities:

- `opencode_capture.py` owns runtime creation, one supervised child, unlinked spools, stability,
  raw local selection, single-snapshot sanitation, sanitized persistence, and best-effort cleanup.
- `dispatch-family-review.sh` owns one helper-backed root per OpenCode capture, the existing attempt
  loop, sanitized downstream inputs including F36, paired result/receipt markers, and local-class
  suppression before fallback acceptance.
- `verify-family-dispatch.sh` owns the new enum value, result/receipt marker parity, fail-closed
  declared-inventory resolution, bundle scoping, historical compatibility, and one narrow
  successful-fallback inference exception for a failed OpenCode result with a bound local class.
- The deterministic fixture reaches production branches with 17 isolation, 10 supervisor,
  6 local-class, and 4 historical-compat assertions, plus grammar, inventory, marker mutation,
  fallback sentinel, sanitizer/hash, and cleanup ambiguity cases.
- The live probe checks a completed GLM receipt, paired markers, no failure class, and S6a binding.
  Template 02 and the changelog document the additive interface and residual risks.

## Peer questions

1. Are capture ownership, shell/helper status exchange, sanitation, persistence, and cleanup
   responsibilities separated without split-brain state or hidden coupling?
2. Are producer and verifier symmetric for both marker surfaces and the per-attempt fallback rule?
   Could either drift without a focused fixture failing?
3. Is declared-inventory failure behavior proportionate while preserving undeclared manifests and
   historical neither-marker rows?
4. Is the successful-fallback inference exception narrow and understandable, or does it make the
   result model spoofable or misleading?
5. Is the classifier grammar portable and maintainable across label, separator, trailer, path,
   normalization, and precedence rules?
6. Do fixture groups and uncounted edge cases appear non-vacuous and maintainable? Identify any
   important missing peer-quality case, but do not invent execution results.
7. Are operator-facing failure, timeout, cleanup, and residual-risk statements honest and useful?
8. Is the seven-path implementation proportionate and understandable to a mid-level maintainer?

## Output hygiene

Do not emit credentials, environment values, absolute paths, URLs, full hashes, capture IDs, or
generated root/log spellings. Never begin a body line or table cell with secret-shaped
`Word: value` text. Do not use the strongest repository-execution label anywhere in the body.

## Required Template 03 sections

## 1. Completeness check
## 2. Diagram-prose cross-reference
## 3. Quality assessment
## 4. UX review
## 5. Issues found
Use Blocking, Should-fix, and Minor subsections. Respect the static evidence cap.
## 6. Positive observations
## Verdict
## 8. Notes
