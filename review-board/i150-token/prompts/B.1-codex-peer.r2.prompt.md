You are the Codex peer reviewer for `i150-token` at phase B.1, **round 2** — one fresh whole
coordinated strict three-seat design board. Round 1 is preserved failed evidence (its GLM seat
produced no artifact); **nothing from round 1 carries over, including your own round-1 verdict.**
The contract you review has been REVISED to v1.1 since round 1.

## REVIEW TARGET — review THIS commit, not the current HEAD

```
2d4675beef3d2173f6ea8288023aff524e0a4e72
```

This is the frozen Phase-A contract commit (spec v1.1 + recalibrated manifest). The branch tip may
move. **Review the tree AT that commit** using `git show <target>:<path>` and commit-scoped
`git grep <pattern> <target> -- <path>`. Do not use any later worktree state.

## OUTPUT — STDOUT IS THE ARTIFACT

**Emit the verdict artifact on stdout.** The first byte of your output must be `-`; your first line
must be exactly `---`. **No narration, preamble, plan, or commentary before or after; no code
fence.** You may additionally write `review-board/i150-token/B.1-codex-peer.r2.md` with the same
bytes, but stdout alone must be sufficient. Do not write any other file.

## YOU MUST ACTUALLY RUN THE SHELL

- Execute repository commands and inspect the frozen tree directly; this prompt is a summary, not
  evidence. Do not approve on the strength of this text.
- If your shell fails, be honest and NON-APPROVING: label evidence `static-inspection` and return
  `Request changes` or `Reject` on evidence grounds. Never claim direct-run results you did not
  obtain.

## Redaction and honesty rules (violating these fails the dispatch)

- Never begin a line, bullet, or table cell with a word followed by a colon and a value. Write
  sentences.
- Do not paste API keys, bearer tokens, absolute filesystem paths, or environment values.
- Never write the digit nine immediately before the words "field" or "fields" — use `<N>-field` /
  `<N> fields` as the spec does.

Required frontmatter:
---
id: i150-token-B.1-codex-peer-r2
deliverable_id: i150-token
phase: B.1
role: peer
family: codex
evidence_labels_used: [direct-run]
status: completed
---

# B.1 Codex Peer Review (Round 2)

The implementation is **not written**; this reviews the revised **Phase-A contract v1.1** only.

## What changed in v1.1 (verify each at the target commit; spec §0 is the revision record)

1. **Sticky `ambiguous_open` state** (spec §4.1.2b): unsupported grammar inside an open string
   region — JS `${` while a template is open; unescaped backtick or `$(` inside an open shell
   double quote; `$(` inside an open shell backtick — transitions the file scan to a sticky
   counting state: `in_string_region` true for every later line, never clears through EOF. Escaped
   forms do not trigger; `${…}` in shell double quotes does not trigger (documented residual R5).
   Judge: is the trigger table complete for its stated class, coherent, and genuinely incapable of
   suppression? Is the R5 residual honestly bounded?
2. **Count/seed region split** (spec §4.1.2a): one line scan yields the shipped-compatible
   `count_region` (matched-row counting, ambiguous tails KEPT) and a proven `seed_region`
   (future-state seeding, unproven tails EXCLUDED — the only divergence is the unterminated-block
   tail). Judge: does this actually close the class where counted-but-unproven text seeded phantom
   state?
3. **Shell single-quote alignment, constrained to BASH_LIKE** (spec §4.1.4(2c)): backslash inside
   `'…'` is literal for shell files in `find_code_region`, heredoc detection, AND the multiline
   scanners; backtick spans honor backslash escapes in all parsers; Python/C/SQL/YAML single-quote
   handling unchanged. **Trace your round-1 reproduction yourself at the v1.1 rules** — the spec
   claims incoming states `[false, false, true, true]` for the four-line file (spec §6.1 A19).
4. **Python triple close-tail hardening** (spec §4.1.3, A20): a `"""` fragment in a closing line's
   trailing comment must not reopen phantom state; the close-tail runs through the comment
   stripper before seeding — generalized from quotes to triples. Construct the A20 file shape and
   trace it.
5. **Inventory**: BOTH `manifest` and `manifests` are live roots now (spec §4.5), with a dedicated
   stale-`manifests/` self-test (S11). Re-run the pattern family over the v1.1 inventory at the
   target and confirm base cleanliness and boundary correctness.
6. **Recalculated cardinalities**: 21 end-to-end cases (A1–A21), 21 direct pins (P1–P21), 11
   fixture self-tests (S1–S11), 4 mutations (M-A shell state, M-B template state, M-C ambiguity
   poisoning kills A18, M-D single-quote alignment revert kills A19). Audit the matrix for
   non-vacuity: every positive bound by a negative; every mutation killing exactly its target; the
   A2/A4/A8 clarification (comment on the line AFTER the closer; same-closing-line matches are
   documented conservative overcount).

Also re-verify: the four baseline witnesses (spec §4.0 summarizes; reproduce W1/W2/W3 from a
`git archive` of the target as you did in round 1 if you wish — the shipped defects are unchanged);
the frozen blob table (§3.1) against the target; manifest coherence (assertions eq twenty-one /
eq twenty-one / eq eleven, guards, self_review_caveats, watch-item gate).

## Inspect (at the target commit)

`docs/specs/i150-token-spec.md` (primary; §0 revision record), `manifests/i150-token.yaml`,
`docs/v2/handoffs/2026-07-14_i150-token-kickoff.md`, `scripts/_lib/strip_comments.py`,
`examples/grep-code-only-comment-aware-fixture.sh`, `examples/strip-comments-invariant-fixture.py`,
`examples/fix-summary-regression-fixtures/issue-187-active-field-count-regression.sh`,
`scripts/grep-code-only.sh`, the EH-15-A table in `scripts/verify-all.sh`, and the round-1
adjudication `docs/reviews/i150-token-B.1-r1-failed-gate-adjudication.md` (context only — nothing
in it is settled for round 2).

## Report your evidence honestly

In `## Scope Checked`, state which commands you ran and which files you read, and confirm you
reviewed the target commit. If your shell failed, say so, label evidence `static-inspection`, and
do not approve.

Use sections:
## Scope Checked
## Issues Found
## Watch-item re-attestation
## Verdict

In `## Watch-item re-attestation`, quote the manifest's `watch_item` string and give one table row
`| codex Peer | CLEAN or BREACHED | <invariants breached, or none> |` judged against contract v1.1.

Under `## Verdict`, the first nonblank line must be exactly one of: `Approve`, `Request changes`,
`Reject`, or `Concur`.
