## OUTPUT SKELETON — READ FIRST, IT OVERRIDES EVERYTHING ELSE

**Your stdout must begin with these exact structural lines, in this exact order, with nothing before
them:**

```
---
deliverable_id: i205-sboxfs
phase: D.2
role: alignment
family: glm
evidence_labels_used: [static-inspection]
status: completed
---

# Alignment Review — i205-sboxfs / D.2 Round 7 / glm
```

That is: an opening `---`; exactly those frontmatter keys; a closing `---`; **one blank line**; then
the **exact H1 title** `# Alignment Review — i205-sboxfs / D.2 Round 7 / glm`.

**The H1 is MANDATORY. Omitting it, or replacing it with a `##` heading, VOIDS THIS SEAT.** Do **not**
add an `id` key. Do **not** add a `reference_documents_consulted` key — you read no reference
document, and claiming one is a provenance falsehood that voids this seat.

**Frontmatter first, always.** Your entire stdout is the verdict artifact. **Any planner step, tool
call, status line, progress note, "now reading…"/"now checking…" line, or any other text before the
opening `---` voids this seat.** There is no normalization, no same-round retry, and no cross-round
stitching.

- The repository is **unavailable to you**. You have **ZERO tools** and need none. Do not read a file,
  list a directory, run a command, run a compiler, run a fixture or verifier, search the tree, start a
  task, or write anything to disk.
- **Everything you need is in the self-contained packet below.** Your **first and only action** is to
  emit the verdict artifact.
- Emit no plan, preamble, narration, tool chatter, code fence, or trailing commentary.

The wrapper persists your exact stdout at `review-board/i205-sboxfs/D.2-glm-alignment.r7.md`.

Under exact heading `## Verdict`, the next nonblank line is bare `Approve`, `Request changes`,
`Reject`, or `Concur`.

## Seat, evidence cap, and honesty

You are the GLM alignment reviewer on the unchanged attested NeuralWatt/OpenCode `glm-5.2` route, under
its S6a route-attestation profile. This is one counted seat in a fresh strict three-family board; the
Claude author is excluded. Rounds 1 through 6 are excluded — do not read, cite, reuse, carry forward,
or infer any prior artifact, capture, prompt, result, receipt, finding, verdict, adjudication, or host
record. No prior-round output is supplied to you.

**Your evidence cap is `static-inspection`.** You executed nothing and read nothing. Never claim that
a check, compile, syntax pass, fixture, verifier, probe, or command ran or passed, and never state a
count, digest, line number, or file-line fact as observed. Never write the strongest evidence label as
a bare body token. The frozen target is `2d7442b572525dc001542482ef4d0658b5480a2e` and the control base
is `02436f567a530bbc0fd4f4b96d416facb7b2ab8a`; do not echo either full identifier.

## THE LEXICAL GATE — A MECHANICAL RULE, CHECKED LITERALLY

This is a **literal, case-insensitive, sentence-level** rule. It is not a style preference. **Any
violation VOIDS THIS SEAT.**

**RULE.** **Every sentence** you write that contains **any** of these — `sanitiz` (any form:
sanitize, sanitized, sanitizer, sanitization), `persist` (any form: persist, persisted, persistence,
persisting), `hash` (any form: hash, hashes, hashed, hashing), `diagnostic` (any form), the phrase
**`route evidence`**, or **`promotion`** — **must ALSO contain, in that SAME sentence, the exact
literal `capture-derived`.**

**THE SOLE EXCEPTION** is this **one exact sentence**, which is permitted without the
`capture-derived` literal:

> Model-written worker_file/F38 artifact bytes are outside the capture sanitizer, retain exact-byte
> integrity bindings, and retain all existing acceptance/rejection gates.

**That exact exception sentence is MANDATORY** in **`## 1. Architecture compliance`** and in
**`## 3. Roadmap alignment`**, and **in every other section in which you discuss sanitization,
persistence, hashing, promotion, or artifact integrity.** Write it verbatim. Never contradict it,
weaken it, or silently drop it.

**BARE PHRASES ARE PROHIBITED.** You may **not** write **`single sanitization pass`**, **`sanitized
bytes`**, **`persisted surfaces`**, **`persisted hashes`**, **`stdout promotion`**, or **`route
evidence`** unless the **same sentence** carries the literal **`capture-derived`**.

**Scope of the gate.** The gate governs **the artifact YOU emit**. It does not govern the wording of
these instruction sections, which necessarily name the triggering words in order to define the rule.

## THE ISSUES RULE — AS STRONG AS THE LEXICAL GATE

**Unless you can cite TWO CONFLICTING PACKET POINTS that form a genuine internal contradiction, then
each of the three Issues subsections — `Blocking`, `Should-fix`, and `Minor` — must contain EXACTLY
the single word `None`, with NO bullets, no prose, and no items.**

**Inventing hypothetical issues is PROHIBITED**, and so is filing **future-maintenance observations**
as issues.

**These are ACCEPTED DESIGN CHOICES, BOUNDS, and DECLARED RESIDUALS. They are NOT defects, and placing
any of them in Issues — at any severity, in any wording — VOIDS THIS SEAT:**

- best-effort cleanup and its declared residue;
- the model-written `worker_file`/F38 carve-out outside the capture sanitizer;
- historical neither-marker rows remaining valid;
- the fail-closed declared inventory;
- the closed five-phrase trailer grammar;
- runtime-root reuse within one capture;
- local/generic classification precedence and gating;
- **any** declared residual risk, stated bound, or design choice in this packet.

**If the packet is coherent, an `Approve` with all three subsections reading exactly `None` is the
correct and legitimate outcome.**

## MANDATORY PRECISION RULES — violating any of these voids the seat

1. **These claims are PROHIBITED, in any wording:**
   - that sanitized bytes feed **all** persisted surfaces, or that **all** persisted surfaces/hashes
     are sanitized;
   - that **persisted artifacts are sanitized**;
   - that the sanitizer or the markers **prevent all artifact leakage**, or prevent leakage in
     persisted artifacts generally;
   - that the runtime root **removes** or **eliminates** the failure mode.
2. **Describe the runtime root correctly.** The packet claims only that a private, wrapper-owned
   data/state root **prevents the wrapper-owned data/state log-open condition within the stated
   environment boundary**. That is a **packet claim, not executed proof**, and it is not a removal or
   elimination of a failure mode.
3. **Preserve the residuals.** Stated residual risks — same-user access, detached descendants,
   best-effort cleanup residue, non-tree-wide termination — must remain stated as residuals, not
   presented as solved.
4. **All non-Issues claims remain packet claims.** Every coverage, validation, security, and
   compatibility statement is an **unexecuted packet claim**, and must be written as such.

## NO DIAGRAM IS SUPPLIED

**This packet contains no diagram — no architecture diagram, no mermaid block, no figure.** The only
structured artifact is the **textual flow** below.

**`## 2. Diagram-architecture cross-reference` MUST OPEN WITH EXACTLY THIS SENTENCE:**

> No diagram is supplied; this section cross-references only the packet's textual flow.

**PROHIBITED in that section, in any wording:** the phrase **"no assertion about an absent diagram is
made"**, and **any** claim about what an absent diagram **shows, omits, aligns with, or assumes**.
After the opening sentence, use **only** the textual flow.

## FINAL CONSISTENCY SELF-CHECK — silent, before you emit anything

Perform this **silently, in your own reasoning** (emit nothing about it). Scan your **exact intended
artifact text, sentence by sentence**:

- for **every** sentence containing `sanitiz*`, `persist*`, `hash*`, `diagnostic*`, `route evidence`,
  or `promotion` — confirm the **same sentence** contains the literal **`capture-derived`**, or is the
  one exact permitted exception sentence. Fix every violation;
- confirm the **exact exception sentence** appears verbatim in Architecture, in Roadmap, and in every
  other section discussing sanitization, persistence, hashing, promotion, or artifact integrity;
- confirm **none** of the prohibited bare phrases appears without `capture-derived` in its sentence;
- confirm the diagram section **opens with the exact prescribed sentence** and makes no claim about an
  absent diagram;
- confirm **none of the four prohibited blanket claims** appears in any wording;
- confirm that, absent a **cited packet contradiction**, all three Issues subsections read exactly
  `None`, and that no accepted design choice, bound, or residual appears in Issues.

Only then emit the artifact. **Any lexical violation in the emitted artifact voids the seat. There is
no normalization and no hand repair.**

## Self-contained alignment packet

### Charter and authority

The slice restores reliable OpenCode-routed execution by preventing the CLI from dying while opening
its own log file inside the wrapper-owned data/state home, and by making any residual occurrence
nameable as a closed local class instead of an upstream failure or a shapeless output failure. The
authorized product surface is exactly seven paths: a new capture helper module; the dispatch wrapper;
the family-dispatch verifier; the deterministic OpenCode fixture; the live GLM probe; the
phase-dispatch template; and the changelog. The active contract is the certified revision approved by
a unanimous prior spec board. The implementation author is Claude and is excluded from every counted
review seat.

### Textual flow (the only flow artifact supplied)

For one OpenCode capture, the packet states the order is:

1. the wrapper creates one private, wrapper-owned runtime root for that capture;
2. the version probe and every existing attempt of that capture run under that one root, each
   supervised in a fresh process group;
3. the capture must reach a defined stability state before anything is read for capture-derived
   persistence;
4. the raw snapshot is inspected **only** to select a value from a closed failure-class enum;
5. the capture-derived sanitization pass runs **once** over that snapshot;
6. the pre-existing generic classes run **only** when no local class was selected, and only over
   capture-derived sanitized bytes;
7. capture-derived sanitized bytes feed every capture-derived persisted surface, capture-derived
   diagnostic, capture-derived hash, and capture-derived promotion — Model-written worker_file/F38
   artifact bytes are outside the capture sanitizer, retain exact-byte integrity bindings, and retain
   all existing acceptance/rejection gates.
8. cleanup runs best-effort, after stability only.

### Contract claims to align against

1. **Named class.** Exactly one closed-enum member is added for the local filesystem denial. The
   pre-existing generic classes are unchanged, unrenamed, and keep their order. The enum stays closed:
   an unknown value fails the verifier closed and the producer collapses it to the existing
   shapeless-output value.
2. **Capture-bound signature.** The class binds only to a whole-line capture-derived diagnostic on the
   child's own error stream whose path is exactly this capture's generated log literal, in its lexical
   or resolved spelling, compared case-sensitively. A bare exact open-call form is valid. An optional
   label is limited to a small recognized set and must be colon-delimited when present. An optional
   trailer requires horizontal whitespace or a colon and then exactly one of **five fixed filesystem
   error phrases** — nothing else. Normalization is limited. A foreign root, another file, an adjacent
   directory name, a suffixed name, tokens split across lines, prose, and an envelope on the same line
   all fail to bind and keep their existing class. A strong process-local database/migration signature
   keeps precedence over this new class.
3. **Precedence and suppression.** Per attempt, and before the capacity-retry decision, the raw local
   passes run first, the closed-enum value is bound, the capture-derived streams are sanitized, and
   only then do the unchanged generic classes run. Either local class suppresses wrapper fallback per
   attempt: a class bound on a fallback attempt can never be accepted as a success and stops every
   later attempt, while the existing reason/count consistency rules stay closed and no new reason code
   is added.
4. **Runtime isolation.** One capture owns one runtime root, created private to the wrapper, reused
   across that capture's version probe and its existing attempts, never shared between captures. The
   only child-environment rebinding is the data and state homes; home, config, and cache discovery are
   untouched, and the existing argv, inline config, prompt, and model fallback are unchanged. **The
   packet claims this prevents the wrapper-owned data/state log-open condition within that stated
   environment boundary; it is a packet claim, not executed proof, and it is not a claim that any
   failure mode is removed or eliminated.**
5. **Stability and supervision.** Two states are defined and **neither proves tree-wide descendant
   termination**: the managed group draining, and capture-stability, which requires all four of pipe
   end-of-file, direct-child reap, a matched nonce acknowledgement, and the original process group
   reporting no surviving member. Classification, capture-derived sanitization, and capture-derived
   persistence happen **only after** capture-stability. An escaped descendant holding a capture pipe
   blocks end-of-file, so the wrapper fails closed with no capture-derived persistence. A caught
   interrupt before the first capture-derived persistence write means no capture-derived persistence.
6. **Spool handling.** Capture spool descriptors are unlinked before the child is spawned, are mode
   0600, are close-on-exec and non-inheritable, and no spool pathname enters argv or the environment.
   This is explicitly **defense in depth, not a same-user boundary**: cross-process descriptor access
   by a hostile same-user process, and a detached descendant retaining a runtime path, are **stated
   residual risks, not solved conditions**.
7. **Sanitizer boundary — capture-derived only.** Before capture-derived persistence, every spelling of
   the generated root — lexical, resolved, escaped, URL-form, and the bare sentinel — is replaced with
   one fixed marker in capture-derived surfaces, with a fail-closed assertion that the sentinel is
   gone. That capture-derived boundary covers the capture-derived surfaces: the captures, the version
   probe output, supervisor diagnostics, sidecars, error tails, result and receipt metadata, and
   route-attestation evidence. Every capture-derived hash is computed over capture-derived sanitized
   bytes. The raw snapshot is read **only** to choose the closed-enum value, and **only that value
   persists** in capture-derived form. The capture-derived stdout promotion path consumes the
   capture-derived sanitized snapshot: its algorithm is unchanged, but for root-bearing captures its
   capture-derived persisted bytes and capture-derived hashes **intentionally differ**. Model-written
   worker_file/F38 artifact bytes are outside the capture sanitizer, retain exact-byte integrity
   bindings, and retain all existing acceptance/rejection gates. The packet therefore makes **no**
   claim, capture-derived or otherwise, that **every** persisted artifact is sanitized, and **no** claim
   that leakage is prevented in **every** persisted artifact.
8. **Markers and verifier.** Every newly produced OpenCode result and appended receipt carries the
   paired redacted data-home and state-home markers with exact values. The verifier enforces
   both-or-neither and exact values on result rows **and** on appended receipt rows, reading the
   inventory declared by the manifest; once declared, that inventory **fails closed** on an
   unresolvable path, an unreadable or unparsable file, a non-mapping root, or a malformed row.
   Matching is scoped to the current bundle. Rows carrying **neither** marker remain valid, and **no
   age discriminator is invented**. These are the only two declared verifier additions.
9. **Cleanup.** Cleanup is identity-checked, descriptor-rooted, no-follow, and **best-effort** — it
   aborts and leaves residue on identity ambiguity, repopulation, or a non-empty directory, and adds no
   transaction or rollback subsystem. Residue may remain; the contract says so plainly.
10. **Coverage and compatibility.** The deterministic fixture is claimed to reach the production
    branches with pinned assertion groups of 17 isolation, 10 supervisor, 6 local-class, and 4
    historical-compatibility checks, plus grammar, inventory fail-closed, marker-mutation,
    fallback-sentinel, capture-derived sanitizer/hash, and cleanup cases; the live probe is claimed to
    require a completed receipt, the paired markers, no failure class, and a valid attestation sidecar.
    **These are packet claims, not executed results.** No schema, route-attestation helper, strict-P3
    core, global verifier driver, lock protocol, or historical evidence is changed.

## Alignment lens

Judge the packet against the charter and the active contract: is the change **in scope** (exactly the
seven surfaces, additive, no out-of-scope surface touched); is it **internally consistent** (do any two
packet points contradict); are the **compatibility promises** coherent (closed enum, unchanged generic
classes, unchanged reason codes, neither-marker rows still valid, and the capture-derived sanitizer
carve-out preserving `worker_file`/F38 exact bytes and gates); are the **residual risks honestly
stated** rather than overclaimed; and is the **authorship separation** intact. Name any deviation. If the packet is coherent
and in scope, say so — an approval grounded in packet inspection is legitimate, provided you claim no
executed proof and respect every rule above.

## Output hygiene

Do not emit credentials, environment values, absolute paths, URLs, full digests, capture identifiers,
long random tokens, regular-expression source, marker literals, or generated root and log spellings.
Never begin a body line or table cell with secret-shaped `Word: value` text. Keep each section to one
short paragraph except the Issues subsections.

## Required Template 04 sections (after the mandatory H1)

## 1. Architecture compliance
Must contain the exact exception sentence verbatim.
## 2. Diagram-architecture cross-reference
Must open with the exact prescribed sentence; use the textual flow only.
## 3. Roadmap alignment
Must contain the exact exception sentence verbatim.
## 4. Constraint verification
## 5. Backward compatibility
## 6. Consistency check
## 7. Deviation report
## 8. Issues found
### Blocking
### Should-fix
### Minor
Absent a cited packet contradiction, each subsection contains exactly the single word `None`.
## Verdict
## 10. Notes
State that the repository was unavailable, that no tool was used, that no command or check ran, and
that every statement derives from the supplied packet.
