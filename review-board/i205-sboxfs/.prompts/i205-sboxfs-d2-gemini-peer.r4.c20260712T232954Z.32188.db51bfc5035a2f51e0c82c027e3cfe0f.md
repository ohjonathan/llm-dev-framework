## OUTPUT FORMAT — READ FIRST, IT OVERRIDES EVERYTHING ELSE

**Your first emitted character must be a hyphen. Your first line must be exactly `---`.**

**Frontmatter first, always.** Your entire stdout is the verdict artifact. Any planner step, tool
call, status line, progress note, pause/wait line, or any other text emitted before the frontmatter
**voids this seat** — a complete review that arrives after such a line is discarded in full. There is
no normalization, no same-round retry, and no cross-round stitching.

- The repository is unavailable. You have **ZERO tools** and need none. Do not read files, list
  directories, run shell commands, start/wait for tasks, verify tests, or write a file.
- Every fact needed is in the static packet below. Your **first and only action** is to emit the
  verdict artifact from that packet.
- Emit no plan, preamble, narration, code fence, or trailing commentary. Keep the artifact at most
  900 words.

The wrapper persists exact stdout at `review-board/i205-sboxfs/D.2-gemini-peer.r4.md`.

Required frontmatter:

---
id: i205-sboxfs-D.2-gemini-peer-r4
deliverable_id: i205-sboxfs
phase: D.2
role: peer
family: gemini
evidence_labels_used: [static-inspection]
status: completed
---

# Peer Review — i205-sboxfs / D.2 Round 4 / gemini

## Fresh static review

You are the Gemini peer reviewer routed through AGY. The Claude author is excluded. The frozen
target is `2d7442b572525dc001542482ef4d0658b5480a2e`; do not echo the full identifier in your artifact.
Rounds 1, 2, and 3 are excluded. Do not read, cite, reuse, carry forward, or infer any prior finding,
verdict, artifact, capture, result, receipt, or adjudication. No prior-round output is supplied to
you, and none exists in this prompt.

You have static-inspection evidence only. No repository bytes, command outputs, verifier logs, test
results, or file-line evidence are supplied. Do not say tests or verification ran/passed; do not
invent doctor/preflight behavior, counts beyond this packet, or codebase/log inspection. Do not
declare reference documents you did not read — the packet below is your only source.

## NO DIAGRAM IS SUPPLIED

**This packet contains no diagram of any kind — no rendered flow diagram, no mermaid block, no
figure.** The only structured artifact you have is the **textual flow packet** in the next section.

Therefore, in the required section `## 2. Diagram-prose cross-reference`, you **must state plainly
that no diagram is supplied** and confine that section to a cross-reference of the **textual flow**
below against the prose claims. **Do not assert what a diagram shows, aligns with, omits, or
assumes.** Claiming the content or assumptions of a diagram you were never given is a fabrication and
voids this seat.

## Evidence discipline — hypothetical vs proved

Your cap is static. **Any concern that would need code, line, runtime, or test proof must be labelled
`Hypothetical` in-line**, and phrased as a question or risk to be checked, not as an established
fact. **Do not present a packet-only concern as a proved defect.** A finding may be stated as proved
**only** when it is a **self-contradiction inside this packet** — cite the two packet points that
conflict. Everything else is `Hypothetical`. Under-claiming is safe; over-claiming voids the seat.

## Static implementation packet

The target changes exactly seven product paths: a new capture helper; the dispatch wrapper; the
family-dispatch verifier; the deterministic OpenCode fixture; the live GLM probe; Template 02; and
the changelog. It changes no manifest, schema, route-attestation helper, strict-P3 core, global
verifier driver, fallback-reason enum, lock protocol, argv/config discovery, or historical evidence.

### Textual flow (this is the only flow artifact supplied)

For one OpenCode capture, the packet states the order is:

1. the wrapper creates one private runtime root for the capture;
2. the version probe and each existing attempt run under that root, supervised;
3. the capture reaches a defined stability state;
4. the raw snapshot is inspected **only** to select a closed-enum failure class;
5. the snapshot is sanitized once;
6. generic classification runs **only** when no local class was selected;
7. sanitized bytes feed every downstream persisted surface, hash, and promotion;
8. cleanup runs best-effort after stability.

### Contract and implementation claims

1. A new closed value, `sandbox-filesystem-denied`, is selected only after capture stability. Strong
   process-local database/migration evidence keeps precedence over it. The signature names this
   capture's exact case-sensitive lexical or resolved log literal. A bare exact open-call form is
   valid. A label is optional and, when present, must be recognized and colon-delimited. A trailer is
   optional and, when present, requires horizontal whitespace or a colon plus exactly one of five
   fixed phrases. Foreign/suffixed/enveloped/prose/cross-line near misses do not bind; normalization
   is limited.
2. Each OpenCode capture owns one wrapper-created runtime root reused by its version probe and
   existing attempts only. Captures never share roots. Only data/state homes are rebound; home,
   config, and cache discovery remain unchanged.
3. Every attempt reaches stability before raw local selection. The enum is bound, captures are
   sanitized once, generic logic runs only without a local class, and any fallback local class
   prevents success and later attempts while reason/count checks stay active.
4. Stability requires pipe EOF, direct-child reap, nonce acknowledgement, and original process-group
   ESRCH; it does not prove tree-wide termination. Unlinked 0600 close-on-exec spools and
   identity-checked fd-rooted no-follow cleanup are defense in depth; same-user access, detached
   descendants, ambiguity, repopulation, non-empty roots, and residue remain explicit bounds.
5. Raw bytes influence only the fixed enum. Persisted capture-derived content, diagnostics, route
   evidence, hashes, and F36 use sanitized bytes. Model-written worker-file/F38 bytes remain outside
   this capture sanitizer and keep existing acceptance gates and exact-byte bindings.
6. New OpenCode results and receipts carry paired redacted data/state markers. One verifier rule
   enforces both-or-neither and exact values. A declared inventory fails closed on resolution, parse,
   structure, or row defects; matching is current-bundle only; historical neither-marker rows remain
   valid.
7. The fixture reaches production branches with 17 isolation, 10 supervisor, 6 local-class, and
   4 historical-compat assertions plus grammar, inventory, marker mutation, fallback sentinel,
   sanitizer/hash, and cleanup cases. The live probe checks a completed GLM receipt, paired markers,
   no failure class, and S6a binding. **These are packet claims to evaluate, not executed results.**

## Peer lens

Assess maintainability and completeness: helper/shell ownership boundaries; status-channel
consistency; producer/verifier symmetry; declared-inventory proportionality; narrowness of the
fallback inference exception; classifier portability; fixture non-vacuity/readability; honest
operator semantics and residuals; seven-path proportionality; and missing peer-quality cases.
Treat packet inconsistencies as findings you may state as proved, citing the conflicting points.
Treat everything requiring execution or code reading as `Hypothetical`.

## Output hygiene

Do not emit credentials, environment values, absolute paths, URLs, full hashes, capture IDs, or
generated root/log spellings. Never begin a body line or table cell with secret-shaped
`Word: value` text. Do not claim repository-execution evidence, and do not write the strongest
evidence label as a bare body token. Write one short paragraph per section except the required issue
subsections.

## Required Template 03 sections

## 1. Completeness check
## 2. Diagram-prose cross-reference
State that no diagram is supplied; cross-reference the textual flow only.
## 3. Quality assessment
## 4. UX review
## 5. Issues found
Use Blocking, Should-fix, and Minor subsections. Label each finding `Hypothetical` unless it is a
packet self-contradiction, and cite the conflicting packet points when you claim one.
## 6. Positive observations
## Verdict
The next nonblank line is bare `Approve`, `Request changes`, `Reject`, or `Concur`.
## 8. Notes
State that the repository was unavailable, that no tool was used, and that every statement derives
from the supplied packet.
