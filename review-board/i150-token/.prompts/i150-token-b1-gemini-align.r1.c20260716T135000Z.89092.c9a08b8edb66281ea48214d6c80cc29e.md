## OUTPUT FORMAT — READ FIRST, IT OVERRIDES EVERYTHING ELSE

**Your first emitted character must be a hyphen. Your first line must be exactly `---`.**

An earlier dispatch of a sibling deliverable FAILED for precisely this reason. Its output began:

```
I will list the current permissions to see if I have access to the file specified in the prompt.
I will now view the file provided by the user to understand the goal and scope of the task.
```

A valid Approve document followed — and it was **discarded**, because those two lines came first.
Shape validation reads the **first bytes**. Any narration, plan, or "I will …" line invalidates the
dispatch.

**There is no raw-stdout preamble stripping and no normalization.** **Frontmatter-first is your
output obligation.** There is **no same-round retry**: this is your one pass.

- Emit **no** preamble, plan, narration, "I will …" line, commentary, or code fence.
- You have **no tools** and need none. Do **not** read files, list directories, run commands, or
  **write any file**. Everything required is in the static packet below. The repository is not
  available to you.
- Your entire response is one verdict-shaped Markdown document: YAML frontmatter, then an H1, then
  the required sections.

You are the Gemini alignment reviewer for `i150-token` at phase B.1, **round 1** — one fresh
coordinated strict three-seat design board, routed through AGY. Use **static-inspection** evidence
only; AGY print-mode stdout is the artifact. **Do not claim direct-run evidence.**

## Review target

The Phase-A contract at commit `9195a1bdba59cd0e0d4e6a388ea69a8cf606bd74` (spec v1.0 +
Phase-0 manifest; implementation NOT written), as summarized in the packet below — **not** any
current worktree.

## Redaction rules

Never begin a line, bullet, or table cell with a word followed by a colon and a value
(`Signature: …`, `Key: …`, `Token: …`) — those parse as secret-bearing pairs. Write a sentence
instead. Do not emit absolute filesystem paths, environment values, or full hash values in the
body. One content rule from this deliverable itself: **never write the digit nine immediately
before the words "field" or "fields"** — write `<N>-field` / `<N> fields` the way the packet does.

Artifact path for redispatch preflight only — do not echo it in the body:
`review-board/i150-token/B.1-gemini-alignment.md`.

Required frontmatter:
---
id: i150-token-B.1-gemini-alignment-r1
deliverable_id: i150-token
phase: B.1
role: alignment
family: gemini
evidence_labels_used: [static-inspection]
reference_documents_consulted: [docs/specs/i150-token-spec.md, docs/v2/handoffs/2026-07-14_i150-token-kickoff.md, manifests/i150-token.yaml]
status: completed
---

# B.1 Gemini Alignment Review (Round 1)

Your alignment lens: does the Phase-A contract stay strictly inside the frozen kickoff charter and
issues #150/#207, and are its stated limits honest — neither overclaiming nor concealing?

## STATIC PACKET — the governing charter (kickoff, frozen Meta input)

- One slice, strict-sequential, sole authorized certifying path; counted roster exactly codex,
  gemini through AGY, attested glm (literal model, attested third-party tier); Claude is the author
  family and never counts; no stitching, no same-round retry, no provider-limited fallback.
- Exact governed implementation surface (the ONLY four paths Phase C may change): the tokenizer
  library `strip_comments.py` under the scripts library dir; the comment-aware end-to-end fixture
  and the direct-import invariant fixture under examples; and the issue-187 active-field-count
  regression fixture under the fix-summary-regression-fixtures dir.
- Read-only surfaces that must stay byte-identical: the grep-code-only wrapper script, the
  grep-gates verifier, the shared verify-all registration table, and the fix-summary-regressions
  verifier. A reproduced registration defect is a scope-violation halt for Meta, never an edit.
- Hard rules: preserve the absolute fail-toward-firing invariant, legacy behavior, existing
  registrations, and all historical bytes; conservative gate tokenization, not a shell/JS parser;
  when grammar is ambiguous, count the row; no AST/parser dependency; no nested-template or
  interpolation parsing claim; do not fix the sweep by rewriting truthful historical records; do
  not let a missing path or backend error masquerade as a clean scan; test seams local to the
  fixture with no ambient bypass; keep the single shared registration (fixture self-tests
  internally instead of adding a second row).
- Required tokenizer behavior: shell families carry single-quote, double-quote, and backtick state
  across physical lines; JS families carry backtick template state; YAML-like files keep their
  boundary-aware hash comments but inherit neither shell heredoc nor multiline-quote semantics; a
  matched line starting inside an authorized open string region counts; quote state opens only from
  a proven code region (quote-like text inside an ordinary comment must not seed state); escaped
  delimiters in double-quote and backtick regions do not close state; single-quote stays literal;
  closing state restores ordinary comment recognition; existing triple-string, heredoc,
  block-comment, parameter-expansion, shebang, inline-string, engine-parity, file-read-fallback,
  exit-code, and legacy behaviors stay green; if opener detection changes, a deterministic
  regression must pin the exact boundary.
- Required issue-187 behavior: rg when available, else a recursive line-numbered extended-regex
  grep; both backends evaluate the same pattern and the exact same path set; scan the existing
  live roots plus the top-level readme and roadmap plus a deterministic active-doc set (current
  specs and current live trackers); exclude historical handoffs, closure reports, logs, reviews,
  retros, archived migration trackers, review-board/evidence trees, and the changelog (historical
  release doctrine); preserve the three-way exit contract (match fails, no-match clean, operational
  error propagates as failure); self-tests must prove clean-pass, three stale-surface failures,
  excluded-category cleanliness, rg/grep agreement both ways, real grep-path execution without rg,
  and fail-closed operational errors with a backend diagnostic.

## STATIC PACKET — the Phase-A contract under review (spec v1.0)

1. Four first-hand baseline witnesses at the shipped entry points, reproduced by the orchestrator
   in the dedicated worktree before authoring: a multiline shell-string body hit dropped by
   code-only mode (with legacy-mode and heredoc positive controls); a JS template-literal body hit
   dropped; the issue-187 fixture exiting one-hundred-twenty-seven with a command-not-found
   diagnostic when the PATH has no rg (clean pass with rg present); and the stale wording planted
   on the readme, the roadmap, and a live tracker being MISSED by the shipped narrow root list
   while the same wording under the covered specs dir FIRES. All temporary data was kept outside
   the committed tree or reverted with a clean-status check recorded.
2. Tokenizer design: the shell config gains all three multiline quote delimiters; a new JS-family
   config carries the backtick only (six extensions); a new hash-comment config for the six
   YAML-like extensions keeps the word-boundary hash rule and shebang awareness but no heredoc and
   no multiline quotes (the shebang retention is a documented deviation from the WIP parts bin,
   which had flipped it — the spec preserves present behavior instead); the Python, C, and SQL
   configs gain an empty quote set (no behavior change). Two new scanners: a forward quote-state
   scanner (escapes honored in double-quote and backtick regions; single-quote literal) and a
   close-scanner returning the exact tail index. The per-file state precompute now treats a line
   starting inside any open region as string (counts), advances triple/heredoc closers exactly as
   shipped, closes quote regions via the close-scanner, and — the load-bearing change — seeds
   EVERY region opener (triple, heredoc, quote) from the PROVEN CODE REGION of the line rather
   than the full line, with the closing-line tail also re-entering code context through the
   comment stripper (a second documented deviation from the WIP parts, which seeded the raw tail
   and could open phantom state from an apostrophe in a trailing comment). The matched-line
   comment stripper itself is byte-unchanged.
3. The seeding change fixes a latent DANGEROUS-direction inversion in shipped code: a triple-quote
   fragment inside a comment previously opened phantom string state which a later real docstring
   opener then closed, so genuine docstring body hits were dropped. A deterministic end-to-end case
   pins this exact boundary (it fails on current main), alongside cases pinning comment-seeded
   quote text, comment-seeded heredoc text, and the YAML heredoc removal (the one mandated
   YAML behavior change).
4. Documented conservative residuals, all failing toward counting: a never-closed quote keeps the
   rest of the file counted; shell backticks model command substitution as a carried region; nested
   JS template literals with an embedded backtick inside an interpolation may toggle state early —
   explicitly out of charter scope, honestly documented as the one residual whose direction can be
   dangerous, with the note that single-level literals (the gate corpus norm) are exact.
5. Issue-187 rewrite: backend selection by command lookup (rg else recursive extended-regex grep);
   one explicit reviewable inventory — the existing live roots, the readme, the roadmap, all
   current tracker files minus the archived v1-10-0 migration-tracker name family (six files, one
   holding a truthful stale-era record), and the v2 tracker dir; excluded categories enumerated
   with the base-tree truth (changelog, historical handoffs incl. four wave closure reports and
   this slice's own kickoff, logs, reviews, retros, the v2 design-history specs incl. the Wave-0
   registration record, review-board evidence); an existence pre-check so a missing path is an
   operational failure; ten labeled self-tests in temp trees before the live sweep (clean pass;
   stale readme / roadmap / live-tracker each fail; every excluded category stays clean; rg/grep
   agreement on stale and clean inputs; an rg-less PATH selects and executes the grep backend; grep
   and rg operational errors fail closed with backend-named diagnostics — the three rg-dependent
   tests print a truthful SKIP on rg-less hosts, never a vacuous pass); the pattern family is
   byte-identical (built by interpolating a variable holding the digit nine, exactly as shipped);
   the three-way exit contract is preserved.
6. Fixture/mutation matrix: seventeen end-to-end cases, twelve direct-import pins, ten self-tests,
   and two independent mutations (emptying the shell quote set kills the shell positive; emptying
   the JS set kills the template positive; each leaves the other family green; restore returns all
   green) with evidence preserved under the board directory.
7. Scope lock: the four governed paths plus lifecycle artifacts only; frozen blob hashes for the
   governed and read-only surfaces recorded in the spec and identical between the original routed
   base and the effective re-anchored base; the manifest forbids the read-only surfaces, the
   control-plane docs, and AST/parser symbols; nonempty allowed-path patterns and a scoped
   cleanliness block are declared; same-family B.3/D.3 consolidations are pre-declared in
   self-review caveats; a watch-item carries the fail-toward-firing invariant into every review
   artifact and gate.

## Alignment questions

1. Does the contract stay strictly inside the kickoff charter — the four governed paths, the
   read-only surfaces untouched, no schema/runtime/receipt/redaction/lifecycle change, no AST
   dependency, no nested-template claim, and nothing the charter requires missing?
2. Are the two documented deviations from the WIP parts bin (shebang retention for YAML-like
   files; closing-line tails re-entering code context before seeding) genuine re-derivations that
   PRESERVE required behavior, or unauthorized scope drift?
3. Is the active-doc inventory boundary honest and complete against the charter's exclusion list —
   truthful historical records excluded by deterministic rule, live surfaces included, the
   changelog excluded as historical release doctrine — and is the refusal to rewrite history
   absolute?
4. Is the latent-inversion claim (comment-seeded state dropping real docstring hits on current
   main) presented honestly as a fix WITH a pinned regression, rather than as silent behavior
   change?
5. Are the honesty obligations kept everywhere: the nested-template residual named with its
   dangerous direction; the backend-parity boundary (rg default ignore semantics vs broader
   recursive grep) admitted; the rg-conditional self-tests SKIP-labeled; the missing-path rule
   fail-closed?
6. Does anything conflict with the strict-sequential ruling, the authorship-exclusion rule
   (Claude absent from every counted seat; same-family consolidations pre-declared), or the
   maintainer-deferred merge/closure split?

Confine findings to this packet. Do not assert the presence or absence of code you have not been
shown.

Use sections:
## Alignment Checks
## Issues Found
## Watch-item re-attestation
## Verdict

In `## Watch-item re-attestation`, restate this invariant in one sentence — comment or prose can
never suppress a genuine code-only gate hit; ambiguity counts the row; open-region lines count as
code; the issue-187 sweep fails toward firing and a missing path or backend error is never a clean
scan — then give one table row `| gemini Alignment | CLEAN or BREACHED | <invariants breached, or
none> |` judged against the packet.

Under `## Verdict`, the first nonblank line must be exactly one of: `Approve`, `Request changes`,
`Reject`, or `Concur`.
