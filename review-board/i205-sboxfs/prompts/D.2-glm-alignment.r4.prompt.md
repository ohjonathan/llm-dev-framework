## OUTPUT FORMAT — READ FIRST, IT OVERRIDES EVERYTHING ELSE

**Your first emitted character must be a hyphen. Your first line must be exactly `---`.**

**Frontmatter first, always.** Your entire stdout is the verdict artifact. **Any planner step, tool
call, status line, progress note, "now reading…"/"now checking…" line, or any other text emitted
before the frontmatter voids this seat** — a complete review that arrives after such a line is
discarded in full. There is no normalization, no same-round retry, and no cross-round stitching.

- The repository is **unavailable to you**. You have **ZERO tools** and need none. Do not read a
  file, list a directory, run a command, run a compiler, run a fixture or verifier, search the tree,
  start a task, or write anything to disk.
- **Everything you need is in the self-contained packet below.** Your **first and only action** is to
  emit the verdict artifact from that packet.
- Emit no plan, preamble, narration, tool chatter, code fence, or trailing commentary.

The wrapper persists your exact stdout at `review-board/i205-sboxfs/D.2-glm-alignment.r4.md`.

Required frontmatter — emit exactly these keys, and **do not add an `id` field and do not add a
`reference_documents_consulted` field** (you read no reference document; claiming one is a
provenance falsehood that voids this seat):

---
deliverable_id: i205-sboxfs
phase: D.2
role: alignment
family: glm
evidence_labels_used: [static-inspection]
status: completed
---

# Alignment Review — i205-sboxfs / D.2 Round 4 / glm

Under exact heading `## Verdict`, the next nonblank line is bare `Approve`, `Request changes`,
`Reject`, or `Concur`.

## Seat, evidence cap, and honesty

You are the GLM alignment reviewer on the attested NeuralWatt/OpenCode route. This is one counted
seat in a fresh strict three-family board; the Claude author is excluded. Rounds 1, 2, and 3 are
excluded — do not read, cite, reuse, carry forward, or infer any prior artifact, capture, result,
receipt, finding, verdict, or adjudication.

**Your evidence cap is `static-inspection`.** You executed nothing and read nothing. Therefore:

- **Never claim** that a check, compile, syntax pass, fixture, verifier, probe, or command ran or
  passed, and never state a count, hash, line number, or file-line fact as observed.
- **Never write the strongest evidence label as a bare body token.** Call your evidence
  packet-inspection evidence; if you must name the stronger label, place it only inside inline code.
- Distinguish, everywhere, **what the packet CLAIMS** from **what has been EXECUTED and PROVED**.
  Nothing in this packet is executed proof. A concern that would require code, line, or runtime
  evidence must be marked `Hypothetical`. A finding may be stated as proved **only** when it is a
  **self-contradiction inside this packet**; cite the two packet points that conflict.

The frozen review target is `2d7442b572525dc001542482ef4d0658b5480a2e` and the control base is
`02436f567a530bbc0fd4f4b96d416facb7b2ab8a`; do not echo either full identifier in your artifact.

## NO DIAGRAM IS SUPPLIED

**This packet contains no diagram — no rendered architecture diagram, no mermaid block, no figure.**
The only structured artifact you have is the **textual flow** below. In `## 2. Diagram-architecture
cross-reference` you **must state plainly that no diagram is supplied**, and confine that section to
the **textual flow** against the architecture claims. **Do not assert what a diagram shows, aligns
with, omits, or assumes.** Describing a diagram you were never given is a fabrication and voids this
seat.

## Self-contained alignment packet

### Charter and authority

The slice restores reliable OpenCode-routed execution by preventing the CLI from dying while opening
its own log file, and by making any residual occurrence diagnosable as a named local class instead of
an upstream failure or a shapeless output failure. The authorized product surface is exactly seven
paths: a new capture helper module; the dispatch wrapper; the family-dispatch verifier; the
deterministic OpenCode fixture; the live GLM probe; the phase-dispatch template; and the changelog.
The active contract is the certified revision approved by a unanimous prior spec board. The
implementation author is Claude and is excluded from every counted review seat.

### Textual flow (the only flow artifact supplied)

For one OpenCode capture, the packet states the order is:

1. the wrapper creates one private, wrapper-owned runtime root for that capture;
2. the version probe and every existing attempt of that capture run under that one root, each
   supervised in a fresh process group;
3. the capture must reach a defined stability state before anything is read for persistence;
4. the raw snapshot is inspected **only** to select a value from a closed failure-class enum;
5. the snapshot is sanitized **once**;
6. the pre-existing generic classes run **only** when no local class was selected, and only over
   sanitized bytes;
7. sanitized bytes feed every persisted capture-derived surface, diagnostic, hash, and promotion;
8. cleanup runs best-effort, after stability only.

### Contract claims to align against

1. **Named class.** Exactly one closed-enum member is added for the local filesystem denial. The
   pre-existing generic classes are unchanged, unrenamed, and keep their order. The enum stays
   closed: an unknown value fails the verifier closed and the producer collapses it to the existing
   shapeless-output value.
2. **Capture-bound signature.** The class binds only to a whole-line diagnostic on the child's own
   error stream whose path is exactly this capture's generated log literal, in its lexical or
   resolved spelling, compared case-sensitively. A bare exact open-call form is valid. An optional
   label is limited to a small recognized set and must be colon-delimited when present. An optional
   trailer requires horizontal whitespace or a colon and then exactly one of **five fixed filesystem
   error phrases** — nothing else. Normalization is limited. A foreign root, another file, an
   adjacent directory name, a suffixed name, tokens split across lines, prose, and an envelope on the
   same line all fail to bind and keep their existing class. A strong process-local
   database/migration signature keeps precedence over this new class.
3. **Precedence and suppression.** Per attempt, and before the capacity-retry decision, the raw local
   passes run first, the closed-enum value is bound, the streams are sanitized, and only then do the
   unchanged generic classes run. Either local class suppresses wrapper fallback per attempt: a class
   bound on a fallback attempt can never be accepted as a success and stops every later attempt,
   while the existing reason/count consistency rules stay closed and no new reason code is added.
4. **Runtime isolation.** One capture owns one runtime root, created private to the wrapper, reused
   across that capture's version probe and its existing attempts, never shared between captures. The
   only child-environment rebinding is the data and state homes; home, config, and cache discovery are
   untouched, and the existing argv, inline config, prompt, and model fallback are unchanged.
5. **Stability and supervision.** Two states are defined and **neither proves tree-wide descendant
   termination**: the managed group draining, and capture-stability, which requires all four of pipe
   end-of-file, direct-child reap, a matched nonce acknowledgement, and the original process group
   reporting no surviving member. Classification, sanitization, and persistence happen **only after**
   capture-stability. An escaped descendant holding a capture pipe blocks end-of-file, so the wrapper
   fails closed with no persistence. A caught interrupt before the first persistence write means no
   capture-derived persistence.
6. **Spool handling.** Capture spool descriptors are unlinked before the child is spawned, are
   mode 0600, are close-on-exec and non-inheritable, and no spool pathname enters argv or the
   environment. This is explicitly **defense in depth, not a same-user boundary**: cross-process
   descriptor access by a hostile same-user process, and a detached descendant retaining a runtime
   path, are **stated residual risks, not solved conditions**.
7. **Sanitizer boundary.** Before persistence, every spelling of the generated root — lexical,
   resolved, escaped, URL-form, and the bare sentinel — is replaced with one fixed marker, with a
   fail-closed assertion that the sentinel is gone. The boundary covers the captures, the version
   probe output, supervisor diagnostics, sidecars, error tails, result and receipt metadata, and
   route-attestation evidence. Every capture-derived hash is computed over sanitized bytes. The raw
   snapshot is read **only** to choose the closed-enum value, and **only that value persists** — no
   raw byte, path, excerpt, diagnostic, or pre-sanitization hash. The stdout promotion path consumes
   the **sanitized** snapshot: its algorithm is unchanged, but for root-bearing captures its persisted
   bytes and hashes **intentionally differ**. Model-written worker-file bytes stay **outside** the
   capture sanitizer and keep their exact-byte integrity bindings and all existing acceptance gates.
8. **Markers and verifier.** Every newly produced OpenCode result and appended receipt carries the
   paired redacted data-home and state-home markers with exact values. The verifier enforces
   both-or-neither and exact values on result rows **and** on appended receipt rows, reading the
   inventory declared by the manifest; once declared, that inventory **fails closed** on an
   unresolvable path, an unreadable or unparsable file, a non-mapping root, or a malformed row.
   Matching is scoped to the current bundle. Rows carrying **neither** marker remain valid, and **no
   age discriminator is invented**. These are the only two declared verifier additions.
9. **Cleanup.** Cleanup is identity-checked, descriptor-rooted, no-follow, and **best-effort** — it
   aborts and leaves residue on identity ambiguity, repopulation, or a non-empty directory, and adds
   no transaction or rollback subsystem. Residue may remain; the contract says so plainly.
10. **Coverage and compatibility.** The deterministic fixture is claimed to reach the production
    branches with pinned assertion groups of 17 isolation, 10 supervisor, 6 local-class, and
    4 historical-compatibility checks, plus grammar, inventory fail-closed, marker-mutation,
    fallback-sentinel, sanitizer/hash, and cleanup cases; the live probe is claimed to require a
    completed receipt, the paired markers, no failure class, and a valid attestation sidecar.
    **These are packet claims, not executed results.** No schema, route-attestation helper, strict-P3
    core, global verifier driver, lock protocol, or historical evidence is changed.

## Alignment lens

Judge the packet against the charter and the active contract: is the change **in scope** (exactly the
seven surfaces, additive, no out-of-scope surface touched); is it **internally consistent** (do any two
packet points contradict); are the **compatibility promises** coherent (closed enum, unchanged generic
classes, unchanged reason codes, neither-marker rows still valid, worker-file exact bytes preserved);
are the **residual risks honestly stated** rather than overclaimed; and is the **authorship
separation** intact. Name any deviation. If the packet is coherent and in scope, say so — an approval
grounded in packet inspection is a legitimate outcome, provided you do not claim executed proof.

## Output hygiene

Do not emit credentials, environment values, absolute paths, URLs, full hashes, capture identifiers,
long random tokens, regular-expression source, marker literals, or generated root and log spellings.
Never begin a body line or table cell with secret-shaped `Word: value` text. Keep each section to one
short paragraph except the required issue subsections.

## Required Template 04 sections

## 1. Architecture compliance
## 2. Diagram-architecture cross-reference
State that no diagram is supplied; cross-reference the textual flow only.
## 3. Roadmap alignment
## 4. Constraint verification
## 5. Backward compatibility
## 6. Consistency check
## 7. Deviation report
## 8. Issues found
Use Blocking, Should-fix, and Minor subsections. Mark each finding `Hypothetical` unless it is a
packet self-contradiction, and cite the conflicting packet points when you claim one.
## Verdict
## 10. Notes
State that the repository was unavailable, that no tool was used, that no command or check ran, and
that every statement derives from the supplied packet.
