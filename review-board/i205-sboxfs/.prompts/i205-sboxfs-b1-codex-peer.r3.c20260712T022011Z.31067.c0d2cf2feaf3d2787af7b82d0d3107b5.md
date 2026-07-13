You are the Codex peer reviewer for `i205-sboxfs` at phase B.1, **round 3**.

Output only one verdict-shaped Markdown artifact. Do not wrap it in a code fence. Do not add
commentary before or after the artifact. If you write a file, write exactly to
`review-board/i205-sboxfs/B.1-codex-peer.r3.md`; stdout may contain the same artifact.

## Redaction-safe prose (mandatory)

The artifact is scanned for secrets and a violation fails the dispatch. Never begin a line,
bullet, or table cell with a word followed by a colon and a value — for example
`Signature: ...`, `Key: ...`, `Token: ...`. Such labels parse as secret-bearing key/value
pairs. Write a sentence instead ("The signature is ..."). Do not paste API keys, bearer
tokens, or full SHA-256 values.

Required frontmatter:
---
id: i205-sboxfs-B.1-codex-peer-r3
deliverable_id: i205-sboxfs
phase: B.1
role: peer
family: codex
evidence_labels_used: [direct-run]
status: completed
---

# B.1 Codex Peer Review (Round 3)

Review target:
- Issue: https://github.com/ohjonathan/llm-dev-framework/issues/205
- Branch `codex/issue-205-opencode-sandbox-fs`, worktree
  `/Users/jonathanoh/Developer/workspaces/wt-i205-sboxfs`, frozen control HEAD **`3bc14fc5`**.
- The implementation has NOT been written. Phase C is gated on this round.

## What happened since your round-2 review

Your two round-2 blockers were accepted. The response to them then **expanded far beyond the
Phase 0 charter** across revisions 3–7 (synthetic committed-source projections, adopter
artifact leases/quarantines/reservations, a worker-file transaction, an R30-B receipt
discriminator, a result/receipt linearization refactor). All of that was **rejected and
deleted**.

Revision 9 then added an **unauthorized read-only OpenCode design**. Official OpenCode
v1.17.18 source **falsified its premise**: custom tool modules execute **before** permission
filtering; `debug agent` exposes **no origins**; `--pure` does **not** disable
tools/MCP/skills/global config; and there is **no built-in `list` tool**. A read-only
guarantee is not enforceable with a real `XDG_CONFIG_HOME`. That design was **removed, not
patched**.

**Rev 10.2 is a scope reset back to the user's exact Move-1 charter.** That is what you are
reviewing.

## The current contract (rev 10.2)

i205 adds **only**:

- the `sandbox-filesystem-denied` **enum + classifier**, capture-bound: the stderr line's path
  must **equal this capture's generated `XDG_DATA_HOME/opencode/log/opencode.log` spelling**
  (built from `re.escape()` of its lexical and realpath forms; path never lowercased; exact
  comparison; case-insensitivity only on the diagnostic words);
- **local precedence per attempt, BEFORE M5**: raw Bun/SQLite first, then the raw
  capture-bound stderr signature, bind the local class, sanitize, then the **unchanged**
  generic classes. **Either local class suppresses wrapper fallback**; otherwise existing
  fallback behavior is unchanged;
- a **wrapper-owned per-capture XDG runtime root** (`tempfile.mkdtemp`, mode 0700, identity
  recorded), scoped to the version probe and the capture's **existing** primary/fallback
  attempts, one root per capture;
- **precise sanitization scope**: before persistence, scrub the generated-root spellings from
  the wrapper-owned stdout/stderr, raw sidecars, stderr tails, hashes, result/receipt
  metadata, logs, and route-attestation evidence **derived from those captures**;
  `command_env_redacted` gains both XDG keys exactly `<redacted>`, with a **both-or-neither**
  rule for new rows;
- a **narrow supervisor** (CX-2) purely to make capture/runtime cleanup safe;
- fixtures, live probe, Template 02, CHANGELOG; and
- `scripts/_lib/opencode_capture.py` as a **declared, unimplemented** helper seam.

**CX-1 is re-adjudicated:** it attacked a **voluntarily expanded** promise — that the wrapper
would sanitize and transact around **model-created files** in the adopter tree. That promise
is **no longer part of this issue**. Rev 10 governs **only** wrapper-owned stdout/stderr
captures and wrapper-derived metadata. Existing external-CLI `worker_file`/F38 side effects
and promotion semantics are **unchanged and out of this slice**, and the spec explicitly
**does not claim** that arbitrary adopter files written by the external CLI are cleaned.

**CX-2 survives narrowly:** a fresh process group/session per version probe and per **existing**
attempt; backgrounded supervisor with an interruptible wait; first catchable signal latched and
forwarded, active group terminated and drained; **a status code alone is not quiescence proof**
(nonce/pipe-bound acknowledgement + direct-child reap + original-PGID `ESRCH`); cleanup **only
after proven quiescence**, fd-rooted and no-follow; on unproved quiescence or `SIGKILL`,
nothing capture-derived is persisted and private mode-0700 residue is **preserved**. **No
result/artifact transaction changes.**

**Explicitly NOT added:** `--pure`, `--agent`, config/agent preflights, permission policies,
`OPENCODE_DISABLE_PROJECT_CONFIG`, tool/MCP/skill checks, read-only or stdout-only claims,
cutover artifact-source rules, F38 key rejection. Verifier behavior is unchanged for all
unrelated/historical behavior; the only two declared additions are the new enum member and the
both-or-neither XDG marker validation.

## Inspect

- `docs/specs/i205-sboxfs-spec.md` (primary target)
- `docs/v2/handoffs/2026-07-11_i205-sboxfs-implementation-kickoff.md` (the charter, § 3b)
- `manifests/i205-sboxfs.yaml`, `docs/trackers/i205-sboxfs.md`
- `docs/reviews/i205-sboxfs-B.3-canonical-verdict.md` (living disposition; rejected history is
  retained deliberately as audit evidence)
- the existing OpenCode classifier and dispatch arm in `scripts/dispatch-family-review.sh`
- `OPENCODE_FAILURE_CLASSES` in `scripts/verify-family-dispatch.sh`

Run or inspect: `git status --short --branch`; `git diff --name-only main`;
`bash scripts/verify-schema.sh --manifest manifests/i205-sboxfs.yaml`;
`bash scripts/verify-changed-path-scope.sh --manifest manifests/i205-sboxfs.yaml --base main`.

If your shell cannot start, say so and label your evidence static-inspection rather than
claiming direct-run results.

## Judge

1. **Scope discipline.** Is the rev10.2 contract genuinely bounded by the Phase 0 charter and
   issue #205? Name anything still out of scope, and anything the charter requires that is
   missing.
2. **CX-1 closure.** Is re-adjudicating CX-1 by *withdrawing the promise* legitimate, or does
   issue #205 still oblige the wrapper to do something about model-created files? Is the
   "we do not claim adopter files are cleaned" boundary honestly stated?
3. **CX-2 closure.** Does the narrow supervisor actually close your round-2 finding — bash
   deferring traps on a foreground child, and a status code not proving quiescence? Attack the
   proof triple and the three covered windows.
4. **Classifier.** Does capture-bound path equality reject the nine near misses (including a
   foreign root) while still matching a genuine denial? Is running the raw local passes before
   M5, with either class suppressing wrapper fallback, correct and implementable?
5. **Sanitization scope.** Is the enumerated surface list complete for wrapper-owned and
   wrapper-derived bytes? Is the both-or-neither marker rule sound for new rows and inert for
   historical ones?
6. **Cleanup honesty.** Is fd-rooted no-follow recursive deletion after proven quiescence
   correct, and is permitting private mode-0700 residue on `SIGKILL`/unproved quiescence an
   honest bound rather than a gap?
7. **Compatibility.** Does anything here change existing argv, config discovery, prompt, model
   fallback, `worker_file`/F36/F38, locks, schemas, route attestation, or unrelated verifier
   behavior?

Use sections:
## Scope Checked
## Issues Found
## Verdict

Under `## Verdict`, the first nonblank line must be exactly one of: `Approve`,
`Request changes`, `Reject`, or `Concur`.
