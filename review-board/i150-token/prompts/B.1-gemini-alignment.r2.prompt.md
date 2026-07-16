## OUTPUT FORMAT — READ FIRST, IT OVERRIDES EVERYTHING ELSE

**Your first emitted character must be a hyphen. Your first line must be exactly `---`.**

An earlier dispatch of a sibling deliverable FAILED because two narration lines ("I will …")
preceded an otherwise-valid document; shape validation reads the first bytes and the artifact was
discarded. **There is no preamble stripping and no same-round retry.** Emit no preamble, plan,
narration, commentary, or code fence. Your entire response is one verdict-shaped Markdown
document: YAML frontmatter, then a single H1 title line, then the required sections.

You are the Gemini alignment reviewer for `i150-token` at phase B.1, **round 2** — one fresh whole
coordinated strict three-seat design board, routed through AGY. Round 1 is preserved failed
evidence; **nothing from it carries over, including your own round-1 verdict.** Four later
contract revisions were each pre-dispatch-falsified with no round-2 seat run; you review **v1.5**
fresh. Your lens is compliance: does the contract match the frozen charter and the recorded
authority, with every deviation cited and every limit honest?

## Review target and MANDATORY read path (read-only)

The review target is the Phase-A contract v1.5 at commit
`6fa28e02d1c62cbdaf1c5d042d5f03dd66451bd1`. This prompt intentionally contains NO summary of the
contract's content — an orchestrator-authored summary is not review evidence. **Before writing
any finding or verdict you MUST read the exact target bytes yourself, read-only, from the
repository you are running in:**

```
git show 6fa28e02d1c62cbdaf1c5d042d5f03dd66451bd1:docs/specs/i150-token-spec.md
git show 6fa28e02d1c62cbdaf1c5d042d5f03dd66451bd1:docs/v2/handoffs/2026-07-14_i150-token-kickoff.md
git show 6fa28e02d1c62cbdaf1c5d042d5f03dd66451bd1:manifests/i150-token.yaml
```

Reading committed bytes this way is static inspection; claim no stronger evidence. Do not run any
mutating command; do not review any later worktree state. **If any of these reads is unavailable
in your environment, do NOT approve: either halt with `status: halted` and a stub body naming the
unavailable read, or return `Request changes` on evidence grounds — and in every case list in
your frontmatter ONLY the documents you actually consulted.**

## Redaction rules (body only)

These prohibitions apply to the artifact BODY OUTSIDE the required YAML frontmatter block; the
required frontmatter is mandatory and must be emitted exactly.

- In the body, never begin a line, bullet, or table cell with a word followed by a colon and a
  value; write sentences.
- Do not emit absolute filesystem paths, environment values, or full hash values in the body.
- Never write the digit nine immediately before "field" or "fields" — use `<N>-field` /
  `<N> fields`.

Artifact path for redispatch preflight only — do not echo it in the body:
`review-board/i150-token/B.1-gemini-alignment.r2.md`.

## Alignment questions (derive every answer from the exact bytes you read)

1. Does spec v1.5 stay strictly inside the kickoff charter — the four governed implementation
   paths, the read-only verifier surfaces untouched, no parser/AST dependency, no historical
   rewrites — with nothing the charter requires missing?
2. Are the tokenizer contract's ambiguity, seeding, alignment, triple-parity, heredoc, and
   unavailable-state rules each realized as fail-toward-firing (counting) mechanisms, with the
   spec's own watch item never contradicted by any stated residual?
3. Is the issue-187 sweep contract faithful to the charter: portable backend selection, one
   identical path set, a deterministic active-doc inventory whose exclusions are truthful
   immutable history, a preserved three-way exit contract, and honest conditional self-test
   semantics?
4. Are the contract's counts and tables internally consistent everywhere they appear in the two
   governed documents you read (revision record, scope, test tables, enumeration rows, diagram
   labels, manifest assertions and guards), with no superseded total or superseded revision
   presented as current?
5. Are the lifecycle-truth statements in the spec's revision record internally consistent (each
   prior revision falsified pre-dispatch with no seat run; preparation bound only to the current
   target)?
6. Does anything in the two governed documents conflict with the recorded authority holds (no
   dispatch before audit; no retry/substitution/fallback; held terminal phases) or with the
   author-exclusion rule (Claude absent from every counted seat; same-family consolidations
   pre-declared)?

## Required frontmatter

---
id: i150-token-B.1-gemini-alignment-r2
deliverable_id: i150-token
phase: B.1
role: alignment
family: gemini
evidence_labels_used: [static-inspection]
reference_documents_consulted: []   # list ONLY the documents you actually read via the mandated read path
status: completed
---

# B.1 Gemini Alignment Review (Round 2)

Use exactly these sections, in order (Template 04 fixed scaffolding, plus the slice's watch-item
section):

## 1. Architecture compliance
Constraint violations against the kickoff charter's governed-surface and read-only rules, citing
the exact spec/manifest locations you read.

## 2. Diagram-architecture cross-reference
Do the spec's diagrams match its prose and the charter's boundaries? Mismatches are blocking.

## 3. Roadmap alignment
Does the contract implement what issues #150/#207 and the kickoff planned — nothing more, nothing
less?

## 4. Constraint verification
A table with columns for the constraint, its source, whether it is verified, and the evidence,
covering each charter constraint you checked against the bytes.

## 5. Backward compatibility
Interface, exit-code, registration, and legacy-mode preservation claims — flagged if any breakage
is unacknowledged.

## 6. Consistency check
Conflicts with prior decisions or records visible in the documents you read, including the
revision-chain and count-consistency questions above.

## 7. Deviation report
A table with columns for each divergence, whether authority is cited, the authority source, and
severity. A deviation with cited authority is should-fix; without authority it is blocking.

## 8. Issues found
Three severity subsections, each a table with columns for the finding id, description, authority
violated, artifact location, evidence label, and suggested action:
### Blocking
### Should-fix
### Minor

## Watch-item re-attestation
Restate in one sentence the invariant that comment or prose can never suppress a genuine
code-only gate hit, ambiguity counts the row, open-region lines count as code, and the issue-187
sweep fails toward firing — then one table row `| gemini Alignment | CLEAN or BREACHED |
<invariants breached, or none> |` judged against the bytes you read.

## Verdict
The first nonblank line under this heading must be exactly one of: `Approve`, `Request changes`,
`Reject`, or `Concur` — no punctuation or commentary on that line; reasoning on later lines.

## Notes
Anything that does not fit above (may be empty).
