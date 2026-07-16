## OUTPUT FORMAT — READ FIRST, IT OVERRIDES EVERYTHING ELSE

**Your first emitted character must be a hyphen. Your first line must be exactly `---`.**

An earlier dispatch of a sibling deliverable FAILED because two narration lines ("I will …")
preceded an otherwise-valid document; shape validation reads the first bytes and the artifact was
discarded. **There is no preamble stripping and no same-round retry.** Emit no preamble, plan,
narration, commentary, or code fence. You have **no tools** and need none — everything required is
in the static packet below; the repository is not available to you. Your entire response is one
verdict-shaped Markdown document: YAML frontmatter, then an H1, then the required sections.

You are the Gemini alignment reviewer for `i150-token` at phase B.1, **round 2** — one fresh whole
coordinated strict three-seat design board, routed through AGY. Round 1 is preserved failed
evidence; **nothing from it carries over, including your own round-1 Approve.** The contract under
review is REVISED (v1.1). Use **static-inspection** evidence only.

## Review target

The Phase-A contract v1.1 at commit `2d4675beef3d2173f6ea8288023aff524e0a4e72` (spec v1.1 +
recalibrated manifest; implementation NOT written), as summarized below — not any worktree.

## Redaction rules

Never begin a line, bullet, or table cell with a word followed by a colon and a value; write
sentences. No absolute paths, environment values, or full hash values in the body. Never write the
digit nine immediately before "field" or "fields" — use `<N>-field` / `<N> fields`.

Artifact path for redispatch preflight only — do not echo it in the body:
`review-board/i150-token/B.1-gemini-alignment.r2.md`.

Required frontmatter:
---
id: i150-token-B.1-gemini-alignment-r2
deliverable_id: i150-token
phase: B.1
role: alignment
family: gemini
evidence_labels_used: [static-inspection]
reference_documents_consulted: [docs/specs/i150-token-spec.md, docs/v2/handoffs/2026-07-14_i150-token-kickoff.md, manifests/i150-token.yaml]
status: completed
---

# B.1 Gemini Alignment Review (Round 2)

Your alignment lens: does contract v1.1 stay strictly inside the frozen kickoff charter, issues
#150/#207, and the maintainer's recorded continuous-through-D.5 authority, and are its stated
limits honest?

## STATIC PACKET — the governing charter (unchanged from round 1)

One slice, strict-sequential, sole certifying path; counted roster exactly codex, gemini through
AGY, attested glm (literal model, attested tier); Claude authors and never counts; no stitching,
no same-round retry, no fallback, no substitution. Governed implementation surface: exactly four
paths (the tokenizer library; the comment-aware end-to-end fixture; the direct-import invariant
fixture; the issue-187 regression fixture). Read-only surfaces byte-frozen (grep wrapper,
grep-gates verifier, shared verify-all table, fix-summary-regressions verifier). Hard rules:
absolute fail-toward-firing invariant; conservative tokenization, never a parser; ambiguity counts
the row; no AST dependency; no historical rewrites; missing path or backend error is never a clean
scan; test seams local; single shared registration. Required tokenizer behavior: shell carries all
three quote delimiters across lines; JS carries template state; YAML-like keeps boundary-aware
hash comments with neither heredoc nor quote inheritance; state opens only from proven code;
escaped delimiters hold; single quotes stay literal; closing restores comment recognition; every
existing green behavior stays green; changed opener-detection boundaries get deterministic
regressions. Required issue-187 behavior: rg-else-grep on one identical path set; existing live
roots plus readme, roadmap, and a deterministic active-doc set; historical categories excluded;
three-way exit contract preserved; self-tests prove clean pass, stale surfaces fail, excluded
categories stay clean, backends agree both ways, the grep path really executes without rg, and
operational errors fail closed.

## STATIC PACKET — the new authority and audit (recorded in tracker/log at the target)

The maintainer directed continuous execution through D.5 from the preserved halt, holding
post-board falsification, the final mechanical gate, the retrospective phase, pushing, PRs,
merging, closure, tags, releases, and all GitHub contact. The maintainer's independent pre-board
audit mandated: a count/seed region split (text kept to count an ambiguous current row is not
automatically safe to seed future state); a sticky ambiguous counting state that never clears for
unsupported grammar; shell single-quote alignment constrained to shell files; generalized proven
close-tail handling to Python triple strings; clarified next-line-after-closer convenience cases;
both manifest roots in the sweep; ambiguity-poisoning and quote-alignment mutations; and honestly
recalculated counts.

## STATIC PACKET — contract v1.1 under review (spec §0 revision record, condensed)

1. Round 1 preserved failed (its attested seat emitted nothing; the peer seat returned three
   findings). v1.1 addresses all three findings plus the audit.
2. Sticky ambiguity (spec §4.1.2b): while a JS template is open, an interpolation opener sends the
   scan to a sticky ambiguous state — every later line of the file counts as in-string, through
   end of file, never clearing. Same for embedded shell command substitution (an unescaped
   backtick or a dollar-parenthesis opener inside an open double-quote region; a
   dollar-parenthesis opener inside an open backtick region). Escaped forms do not trigger.
   Parameter expansion inside a double quote does NOT trigger — disclosed as a rare residual
   (R5) with mixed direction, for the board to weigh.
3. Count/seed split (spec §4.1.2a): the per-line scan yields the shipped-compatible counting
   region (ambiguous tails kept so the current row counts) and a proven seeding region (the
   unterminated-block tail is excluded). Seeding uses only the proven region.
4. Single-quote alignment constrained to shell files (spec §4.1.4(2c)): backslash inside single
   quotes is literal in the comment stripper, heredoc detection, and the multiline scanners; the
   exact round-1 peer reproduction now traces incoming states false, false, true, true (case A19);
   Python, C, SQL, and YAML single-quote behavior is unchanged (pin P15). Backtick spans honor
   backslash escapes in all parsers — also fixing a shipped latent same-line misclose class.
5. Python triple close-tail hardening (case A20): a triple fragment in a closing line's trailing
   comment cannot reopen phantom state; close-tails (quotes AND triples) re-enter code context
   through the comment stripper before seeding.
6. Convenience clarification: the post-closer drops are for a comment on the physical line AFTER
   the closer; a comment-only match on the closing line itself is emitted whole (a matched
   physical line starting inside a string counts) — a documented conservative overcount.
7. Inventory: both manifest roots are live surfaces now, with a dedicated stale self-test for the
   per-deliverable manifests root. Exclusion table unchanged and verified truthful at base.
8. Recalculated cardinalities: twenty-one end-to-end cases, twenty-one direct pins, eleven
   self-tests, four mutations (shell state, template state, ambiguity poisoning, quote-alignment
   revert — each kills exactly its target case). Manifest assertions and guards updated to match.
9. Frozen governed and read-only blob table unchanged from base (implementation still unwritten);
   witnesses unchanged and independently reproduced by the round-1 peer seat.

## Alignment questions

1. Does v1.1 stay strictly inside the kickoff charter and the recorded authority — four governed
   paths, read-only surfaces untouched, no parser/AST, no historical rewrites, held phases still
   held — with nothing the charter requires missing?
2. Is the sticky ambiguous state a faithful realization of "when grammar is ambiguous, count the
   row" — an overcount-only mechanism — and is its trigger table coherent with the audit's class
   ("unsupported embedded grammar"), with the parameter-expansion residual honestly disclosed
   rather than hidden?
3. Is the count/seed split consistent with the invariant (counting stays byte-compatible with the
   shipped safe rule; only seeding narrows), and is the single divergence honestly enumerated?
4. Is the single-quote alignment properly CONSTRAINED (shell files only; Python/YAML unchanged),
   and does the contract keep every existing green behavior it promises to keep?
5. Are the recalculated counts internally consistent everywhere they appear (spec matrix, manifest
   assertions, guards, mutation matrix, enumeration checklist, helper-divergence table,
   self-review) — no stale twenty-one-versus-seventeen residue anywhere?
6. Does anything conflict with the strict-sequential ruling, authorship exclusion, immutable
   round-1 evidence, or the maintainer-held terminal actions?

Confine findings to this packet. Do not assert the presence or absence of code you have not been
shown.

Use sections:
## Alignment Checks
## Issues Found
## Watch-item re-attestation
## Verdict

In `## Watch-item re-attestation`, restate the invariant in one sentence — comment or prose can
never suppress a genuine code-only gate hit; ambiguity counts the row; open-region lines count as
code; the issue-187 sweep fails toward firing and a missing path or backend error is never a clean
scan — then one table row `| gemini Alignment | CLEAN or BREACHED | <invariants breached, or
none> |` judged against this packet.

Under `## Verdict`, the first nonblank line must be exactly one of: `Approve`, `Request changes`,
`Reject`, or `Concur`.
