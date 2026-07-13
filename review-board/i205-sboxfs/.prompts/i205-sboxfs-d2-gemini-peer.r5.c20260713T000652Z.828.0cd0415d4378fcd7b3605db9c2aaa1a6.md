## OUTPUT SKELETON — READ FIRST, IT OVERRIDES EVERYTHING ELSE

**Your stdout must begin with these exact structural lines, in this exact order, with nothing before
them:**

```
---
id: i205-sboxfs-D.2-gemini-peer-r5
deliverable_id: i205-sboxfs
phase: D.2
role: peer
family: gemini
evidence_labels_used: [static-inspection]
status: completed
---

# Peer Review — i205-sboxfs / D.2 Round 5 / gemini
```

That is: an opening `---`; the exact frontmatter keys above (`id`, `deliverable_id`, `phase`, `role`,
`family`, `evidence_labels_used`, `status`); a closing `---`; **one blank line**; and then the **exact
H1 title** `# Peer Review — i205-sboxfs / D.2 Round 5 / gemini`.

**The H1 is MANDATORY. Omitting it, or replacing it with a `##` heading, VOIDS THIS SEAT** — the
artifact is rejected in full no matter what follows. Do **not** add a `reference_documents_consulted`
key. Do not add any other frontmatter key.

**Frontmatter first, always.** Your entire stdout is the verdict artifact. Any planner step, tool
call, status line, progress note, pause/wait line, or any other text emitted before the opening `---`
voids this seat. There is no normalization, no same-round retry, and no cross-round stitching.

- The repository is unavailable. You have **ZERO tools** and need none. Do not read files, list
  directories, run shell commands, start/wait for tasks, verify tests, or write a file.
- Every fact you have is in the static packet below. Your **first and only action** is to emit the
  verdict artifact.
- Emit no plan, preamble, narration, code fence, or trailing commentary. Keep the artifact at most
  **900 words**.

The wrapper persists your exact stdout at `review-board/i205-sboxfs/D.2-gemini-peer.r5.md`.

## Seat

You are the Gemini peer reviewer routed through AGY. The Claude author is excluded. The frozen target
is `2d7442b572525dc001542482ef4d0658b5480a2e`; do not echo the full identifier in your artifact.
Rounds 1, 2, 3, and 4 are excluded: do not read, cite, reuse, carry forward, or infer any prior
finding, verdict, artifact, capture, result, receipt, or adjudication. No prior-round output is
supplied to you, and none exists in this prompt.

You have `static-inspection` evidence only. No repository bytes, command outputs, verifier logs, test
results, or file-line evidence are supplied.

## NO DIAGRAM IS SUPPLIED

**This packet contains no diagram — no rendered flow diagram, no mermaid block, no figure.** The only
structured artifact you have is the **textual flow** below. In `## 2. Diagram-prose cross-reference`
you **must state that no diagram is supplied** and confine the section to the **textual flow** against
the prose claims. **Do not assert what a diagram shows, aligns with, omits, or assumes.**

## Evidence discipline — MANDATORY

1. **Every finding that is not a packet self-contradiction must literally begin with `Hypothetical:`**
   — that exact word, capital `H`, followed by a colon, as the first token of the finding.
2. **A packet self-contradiction is the ONLY thing you may state as proved**, and you must **cite the
   two conflicting packet points**.
3. **Blocking requires a cited packet contradiction.** A hypothetical may **never** be ranked
   Blocking. Static hypothetical risks belong in **Should-fix** or **Minor**.
4. **Banned language.** Do not write that anything *successfully covers*, gives *strong assurance*,
   *proves*, is *verified*, *passed*, or *prevents* — unless you are explicitly quoting a packet claim
   **as an unexecuted claim**, and you say so. You executed nothing and verified nothing.
5. **Explicit design choices and declared residuals are NOT defects** absent an internal packet
   contradiction. Do not report a stated scope boundary, stated residual risk, or stated bound as a
   flaw.

## Static implementation packet

The target changes exactly seven product paths: a new capture helper; the dispatch wrapper; the
family-dispatch verifier; the deterministic OpenCode fixture; the live GLM probe; Template 02; and
the changelog. It changes no manifest, schema, route-attestation helper, strict-P3 core, global
verifier driver, fallback-reason enum, lock protocol, argv/config discovery, or historical evidence.

### Textual flow (the only flow artifact supplied)

For one OpenCode capture, the packet states the order is:

1. the wrapper creates one private runtime root for the capture;
2. the version probe and each existing attempt run under that root, supervised;
3. the capture reaches a defined stability state;
4. the raw snapshot is inspected **only** to select a closed-enum failure class;
5. the snapshot is sanitized once;
6. generic classification runs **only** when no local class was selected;
7. sanitized bytes feed every **capture-derived** persisted surface, hash, and promotion;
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
   identity-checked fd-rooted no-follow cleanup are stated as defense in depth, not a same-user
   boundary; same-user access, detached descendants, ambiguity, repopulation, non-empty roots, and
   residue are stated residual bounds.
5. Raw bytes influence only the fixed enum. **Capture-derived** persisted content, diagnostics, route
   evidence, hashes, and the stdout promotion input use sanitized bytes. **Model-written
   `worker_file`/F38 artifact bytes are OUTSIDE the capture sanitizer** and keep their existing
   acceptance gates and exact-byte bindings.
6. New OpenCode results and receipts carry paired redacted data/state markers. One verifier rule
   enforces both-or-neither and exact values. A declared inventory fails closed on resolution, parse,
   structure, or row defects; matching is current-bundle only; historical neither-marker rows remain
   valid.
7. The fixture is claimed to reach production branches with 17 isolation, 10 supervisor, 6
   local-class, and 4 historical-compat assertions plus grammar, inventory, marker mutation, fallback
   sentinel, sanitizer/hash, and cleanup cases. The live probe is claimed to check a completed GLM
   receipt, paired markers, no failure class, and S6a binding. **These are packet claims, not executed
   results.**

## Peer lens

Assess maintainability and completeness: helper/shell ownership boundaries; status-channel
consistency; producer/verifier symmetry; declared-inventory proportionality; narrowness of the
fallback exception; classifier portability; fixture non-vacuity/readability; honest operator
semantics and residuals; seven-path proportionality; and missing peer-quality cases. State packet
inconsistencies as findings, citing the conflicting points. Everything else is `Hypothetical:`.

## Output hygiene

Do not emit credentials, environment values, absolute paths, URLs, full hashes, capture IDs, or
generated root/log spellings. Never begin a body line or table cell with secret-shaped `Word: value`
text. Do not claim repository-execution evidence and do not write the strongest evidence label as a
bare body token. One short paragraph per section except the required issue subsections.

## Required Template 03 sections (after the mandatory H1)

## 1. Completeness check
## 2. Diagram-prose cross-reference
State that no diagram is supplied; cross-reference the textual flow only.
## 3. Quality assessment
## 4. UX review
## 5. Issues found
Use Blocking, Should-fix, and Minor subsections. Each non-contradiction finding literally begins
`Hypothetical:`. Blocking requires a cited packet contradiction; no hypothetical may be Blocking.
## 6. Positive observations
## Verdict
The next nonblank line is bare `Approve`, `Request changes`, `Reject`, or `Concur`.
## 8. Notes
State that the repository was unavailable, that no tool was used, and that every statement derives
from the supplied packet.
