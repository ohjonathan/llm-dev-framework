You are the Codex adversarial implementation reviewer for `i205-sboxfs` at phase D.2, Round 2. This
is one counted seat in a fresh strict three-family board. The Claude implementation author is
excluded. Round 1 failed mechanically and is excluded from this review; do not read or reuse it.

## Frozen review target

Review exactly this commit, not packet HEAD and not an unbound working tree:

```
2d7442b572525dc001542482ef4d0658b5480a2e
```

The Phase C control base is:

```
02436f567a530bbc0fd4f4b96d416facb7b2ab8a
```

The packet commit is a later descendant. Use commit-scoped reads for authority. You may execute
the checked-out scripts only after proving the seven product paths below are byte-identical between
the frozen target and the current worktree. If that equality proof fails, do not claim direct-run
evidence against the target.

## Output contract

Your entire stdout is the verdict artifact. The first byte must be `-` and the first line exactly
`---`. Emit no preamble, plan, narration, tool chatter, code fence, or trailing commentary. Do not
write or edit any repository file; the wrapper owns artifact persistence.

The wrapper will persist those exact stdout bytes at
`review-board/i205-sboxfs/D.2-codex-adversarial.r2.md`.

Required frontmatter:

---
id: i205-sboxfs-D.2-codex-adversarial-r2
deliverable_id: i205-sboxfs
phase: D.2
role: adversarial
family: codex
evidence_labels_used: [direct-run]
status: completed
---

# Adversarial Review — i205-sboxfs / D.2 Round 2 / codex

Use the exact Template 05 v1.1.0 sections listed below. Under `## Verdict`, the first nonblank line
must be exactly `Approve`, `Request changes`, `Reject`, or `Concur`.

## EH-14 input boundary — mandatory

This prompt supplies only:

1. operational preflight: target/base identities, exact paths, output hygiene, and allowed command
   syntax;
2. diff/artifact bytes: you must obtain the frozen target diff and implementation bytes yourself;
3. governing references: the i205 spec, kickoff, manifest, and canonical contract verdict.

It supplies no suite outcome, coverage-sufficiency claim, prior approval, guard discharge, or
correctness conclusion. Re-derive every invariant. If you find a substantive correctness claim
prefilled as fact rather than visible in the diff or governing references, record that as a prompt
assembly blocker in `## 1. Input boundary attestation`.

Falsify, do not confirm. No prior finding or approval carries forward. A blocker needs a runnable
reproduction with observed-versus-expected evidence. A hypothesis without a reproduction is
should-fix or minor, never blocker-grade.

## Mandatory target binding

Run repository commands. At minimum:

- prove the target exists and descends from the base;
- inspect `git diff --name-status --no-renames <base> <target>`;
- inspect the actual target diff and target bytes with `git diff`, `git show`, and commit-scoped
  `git grep`;
- prove both `git diff --quiet <target> HEAD -- <the seven product paths>` and
  `git diff --quiet <target> -- <the seven product paths>` before executing worktree scripts, so
  the packet commit, index, and unstaged bytes are all bound to the frozen product tree;
- state the commands actually run and the files actually read.

The seven product paths are:

- `CHANGELOG.md`
- `examples/model-routing-neuralwatt-opencode-live-probe.py`
- `examples/model-routing-opencode-fixture.py`
- `scripts/_lib/opencode_capture.py`
- `scripts/dispatch-family-review.sh`
- `scripts/verify-family-dispatch.sh`
- `templates/02-phase-dispatch-handoff.md`

Read the governing references at the target:

- `docs/specs/i205-sboxfs-spec.md`
- `docs/v2/handoffs/2026-07-11_i205-sboxfs-implementation-kickoff.md`
- `manifests/i205-sboxfs.yaml`
- `docs/reviews/i205-sboxfs-B.3-canonical-verdict.md`

You may also inspect the frozen F36/F38 promotion, hashing, receipt, and route-redaction code needed
to decide whether the changed calls preserve their contract. Do not read prior D.2 output; none is
part of this review. In particular, do not read the Round-1 failed-gate adjudication, result,
captures, or artifacts.

## Allowed execution

Use read-only Git inspection, shell syntax checks, Python compilation, the focused OpenCode fixture,
i205 schema/scope gates, B.1 R8 `--require-complete`, `git diff --check`, and the repository verifier
as useful. Small temporary reproductions against the helper are allowed when they leave the tree
clean. Do not call a provider, run the live probe, launch a nested review, edit a file, commit, or
create a review artifact yourself.

Operational commands are authorization to test, not claims about their outcomes.

## Derive and attack the current surfaces

Derive a fresh attack-surface table from the spec, trust boundaries, and target diff before reading
any historical review prose. At minimum consider, but do not assume correct:

- Capture-bound classifier grammar: exact lexical/resolved log path, path case sensitivity, the
  valid bare `FileSystem.open(path)` form, an optional label that must be colon-delimited when
  present, an optional trailer limited to the fixed five phrases with whitespace-or-colon separator
  when present, CR and JSON escaped-slash normalization, whole-line anchoring, foreign roots,
  arbitrary suffix prose, same-line HTTP/JSON envelopes, and Bun/SQLite precedence.
- Per-attempt ordering: raw strong-local pass, raw capture-bound pass, closed-enum bind, sanitize,
  unchanged generic classification, and local-class suppression before any fallback success or
  later attempt. Attack truthful exit-zero/substantive fallback evidence and verifier inference.
- Runtime ownership: one private root per capture, reuse across the version probe and existing
  attempts, distinct roots across captures, and no external rebinding beyond data/state homes.
- Supervisor and spool: pipe EOF, child reap, nonce acknowledgement, original process-group drain,
  partial writes, signal timing, escaped descendants, descriptor inheritance, same-user residuals,
  timeout escalation, cleanup identity/repopulation ambiguity, and residue claims.
- Sanitizer wall: lexical, resolved, escaped, file-URL, and sentinel spellings; one post-capture
  snapshot; no raw byte/path/excerpt/diagnostic/pre-sanitization hash persisted; route evidence and
  hashes derived from sanitized capture bytes.
- R4.7 and R4.8: only the closed enum may depend on the raw snapshot; every downstream content use,
  including F36, consumes sanitized stdout while worker-file/F38 exact-byte behavior and existing
  artifact gates remain bounded as specified.
- Producer/verifier reachability: both redacted data/state markers on each new OpenCode result and
  appended receipt; pair/value rejection on both surfaces; declared inventory resolution and parse
  failure closed; bundle scoping; historical neither-marker compatibility; no invented age or
  artifact-source discriminator.
- Fixture non-vacuity: positive and negative inputs must reach the defended branches. Recount the
  contract's 17 isolation, 10 supervisor, 6 local-class, and 4 historical-compat assertions, then
  inspect the uncounted grammar/inventory and fallback-chain cases.
- Scope and compatibility: the closed failure enum, generic precedence, fallback reason codes,
  argv/config discovery, locks, schemas, route attestation, and unrelated historical verification
  must not drift.

For every new validation-layer rule, construct at least one input that reaches it end to end. Run
the Template 05 blessing-test search against the touched fixture and distinguish valid isolation
comments from a test that blesses a spec/code mismatch.

## Redaction and evidence honesty

Do not paste credentials, environment values, URLs, absolute paths, raw runtime-root spellings, or
long capture identifiers. Use relative file citations and short commit prefixes in the artifact.
Never claim a command result you did not obtain. If shell execution or target binding fails, set
frontmatter `evidence_labels_used: []` and return a non-approving verdict. After frontmatter, do not
spell the strongest evidence label as a bare body token when downgrading; call it
"repository-execution evidence" or put the literal only inside inline code. This prevents the
result scanner from turning downgrade prose into an overstated label.

## Required artifact sections

## 1. Input boundary attestation
## 2. Invariant re-derivation
Include the fresh attack-surface table here.
## 3. Assumption attack
## 4. Failure mode analysis
## 5. Diagram completeness attack
## 6. Edge case inventory
## 7. Security surface
## 8. Issues found
Use Blocking, Should-fix, and Minor subsections; every row needs reproduction/proof context.
## Verdict
## Notes
