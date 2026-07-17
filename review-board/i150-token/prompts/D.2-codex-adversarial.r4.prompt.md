You are the Codex adversarial implementation reviewer for `i150-token`, phase
D.2, round 4. This is one immutable attempt at the absolute review-round
ceiling. There is no retry, fallback, substitution, route change, or round 5.
The failed/incomplete B.1 round-4 board remains immutable, so your review can
never certify strict P3; it can only recommend implementation disposition.

Review exactly commit `0bc87a5d253b9f2a01c9e872f75b31ef2b8fe658`.
The branch tip may move. Use commit-scoped reads or a temporary archive. Do not
review later bytes and do not edit the repository.

Expected captured artifact: `review-board/i150-token/D.2-codex-adversarial.r4.md`.

The governed implementation paths are:

- `scripts/_lib/strip_comments.py`
- `examples/grep-code-only-comment-aware-fixture.sh`
- `examples/strip-comments-invariant-fixture.py`
- `examples/fix-summary-regression-fixtures/issue-187-active-field-count-regression.sh`

Normative inputs are `docs/specs/i150-token-spec.md` and
`manifests/i150-token.yaml` at the target. Implementation evidence is
`review-board/i150-token/phase-c-mutation-evidence.md` at the target. Evidence
prose is not proof: reproduce claims yourself.

Falsify, do not confirm. Attack at least these seams:

- the absolute invariant that ambiguity or unavailable state can never
  suppress a genuine code-only hit;
- parity-aware Python triples, shell quotes, ANSI-C quotes, JS templates,
  heredoc queues, sticky triggers, and the count/seed split;
- the SQL seed-consumer boundary and whether count-as-seed poisoning truly
  kills all three named divergence classes;
- C/C++ preprocessing header-name recognition, bounded routing, block
  authority, ambiguity fallback, and resumption after `>`;
- SQL client-line column-zero classification, ordinary SQL preservation, and
  the static-only psql/mysql claims;
- grep/rg backend behavior and operational errors in the issue-187 fixture;
- fixture diagnostics, exact label counts, non-vacuous controls, and mutation
  restoration claims;
- scope escape, historical-evidence upgrade, or any claim stronger than the
  evidence.

Only a reproduced CRITICAL finding opens D.4 under the controlling authority.
Record major/should-fix and minor findings honestly but do not inflate them.
No reproduction means no blocker.

Emit only the verdict artifact on stdout. The first line must be `---`; no
preamble, code fence, or trailing commentary. Use exactly this frontmatter,
changing only `evidence_labels_used` if direct execution was unavailable:

---
deliverable_id: i150-token
phase: D.2
role: adversarial
family: codex
evidence_labels_used: [direct-run]
status: completed
---

Then use these sections in order:

# D.2 Codex Adversarial Review (Round 4)
## 1. Target and evidence attestation
## 2. Reproductions executed
## 3. Critical findings
## 4. Major / should-fix findings
## 5. Minor findings
## 6. Watch-item assessment
## 7. Certification-held boundary
## 8. Verdict

The final line must be exactly one of `Approve`, `Request changes`, or `Reject`.
Do not write any file.
