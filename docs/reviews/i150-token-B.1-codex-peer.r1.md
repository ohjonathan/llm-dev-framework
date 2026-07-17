---
id: i150-token-B.1-codex-peer-r1
deliverable_id: i150-token
phase: B.1
role: peer
family: codex
evidence_labels_used: [direct-run]
status: completed
---

# B.1 Codex Peer Review (Round 1)

## Scope Checked

- Reviewed commit `9195a1bdba59cd0e0d4e6a388ea69a8cf606bd74`, not a later worktree tree. Frozen content was accessed with `git show <target>:<path>`, commit-scoped `git grep`, `git ls-tree`, and `git rev-parse <target>:<path>`.

- Read the frozen spec, manifest, kickoff, tokenizer, comment-aware fixture, direct-import fixture, issue-187 fixture, public grep wrapper, and the EH-15-A registration section of `scripts/verify-all.sh`. The remaining read-only verifier surfaces were hash-checked.

- All eight §3.1 blob hashes matched exactly. The kickoff blob also matched `01ac73ae29628d0c8ad9279e60f32a3f84af24a9`.

- Ran W1/W2 from a `git archive` extraction of the target against a throwaway Git repository. W1 code-only returned 1 with no output; legacy mode returned 0 with the body line; the heredoc control returned 0. W2 code-only returned 1 with no output.

- Ran W3 from the archived target with `rg` unavailable. It returned 127 with the expected command-not-found/backend diagnostic; the ordinary-path control returned 0.

- Reproduced W4 in an archived target tree. Stale wording placed in README, ROADMAP, and an active tracker remained missed with return 0; the `docs/specs` control fired with return 1.

- Ran the shipped baseline fixtures from the archived target. The comment-aware fixture returned 0 with 28 PASS lines, the direct-import fixture returned 0 with 30 PASS lines, and the issue-187 fixture returned 0. Python compilation and shell syntax checks returned 0.

- Ran the stale-wording family over the exact proposed inventory. Its 34 entries comprised the fixed roots, 21 non-migration tracker files, and four v2 tracker files; the scan returned 1 with zero matches. The excluded historical map contained the claimed May handoffs, four wave-closure reports, Wave-0 registration record, archived migration tracker, CHANGELOG records, logs, retros, and review-board evidence.

- Ran `scripts/verify-schema.sh` against the target archive; the manifest validated. Commit-scoped inspection confirmed the Codex/Gemini/GLM rotation, both Claude consolidation caveats, cardinalities `eq:17`, `gte:10`, and `eq:10`, and the watch-item gate.

- Ontos activation completed with warnings, and the Tier-1 context map was read. Frozen-tree evidence above did not rely on current lifecycle files.

## Issues Found

1. **Blocker — the contract explicitly permits a violation of its hard invariant.** Sections §4.1.4 and §8 R3 acknowledge that an embedded backtick inside `${…}` can close template state early and cause a later genuine `//` body hit to be dropped. That directly contradicts both the watch item and §4.1.4’s claim that residuals fail toward counting. “Nested parsing is out of scope” does not authorize dangerous-direction suppression. The contract must define a conservative unknown/open state for unsupported interpolation or implement sufficient nesting awareness, then add end-to-end and direct-import coverage proving that a nested-template body hit counts.

2. **Blocker — the proposed “proven code region” is not actually proven for shell single quotes.** The new scanner specifies literal backslashes inside `'…'`, but the frozen, contractually byte-unchanged `find_code_region` treats backslash as escaping a following single quote. A valid shell sequence shaped as:

   ```text
   echo 'x\' # real comment contains "
   msg="real
   # octokit is real string content
   "
   ```

   passes the comment’s `"` through `find_code_region`. The new scanner then seeds a phantom double-quote state from that comment, consumes the genuine opener on the next line as its closer, and leaves the real body line outside string state where it is dropped. A direct contract-state trace using the frozen helper and the specified scanner rules produced incoming states `[false, true, false, false]`; `bash -n` confirmed the input is valid shell. Align the seeding parser’s single-quote semantics or carry an explicit ambiguity/proof signal that forbids state seeding from uncertain text. Add an end-to-end regression and direct-import pin for this inversion.

3. **Major — the active inventory omits the live `manifests/` root.** Section §4.5 includes legacy `manifest/` but not `manifests/`, even though the target contains six current deliverable manifests there, including `manifests/i150-token.yaml`. The root is clean at baseline, but stale wording introduced there would evade the rewritten gate, so the claim that every live surface is covered is incomplete. Add `manifests/` to the inventory and a stale-active-manifest self-test, or establish an explicit authoritative exclusion.

The remaining reviewed areas were coherent: baseline witnesses reproduced, scope hashes matched, historical exclusions were real, the proposed active set was clean, conditional rg tests were honestly specified as SKIP, mutation targets were non-vacuous, and manifest rotation/cardinality/caveats validated.

## Watch-item re-attestation

> Comment or prose can never suppress a genuine code-only gate hit: ambiguous tokenization counts the row; a matched line starting inside an open multiline shell string or JS/TS template literal counts as code; and the issue-187 sweep fails toward firing — a missing path or backend error is never a clean scan.

| Seat | Result | Invariants breached |
|---|---|---|
| codex Peer | BREACHED | Nested-template state and shell comment-seeding can suppress genuine multiline body hits; the active inventory also omits live manifests. |

## Verdict

Request changes

Phase C must remain gated until the two dangerous-direction tokenizer paths are specified to fail toward counting and the active inventory covers the live manifest root.
