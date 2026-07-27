---
id: per-seat-worktree-isolation-protocol
deliverable_id: issue-closure-wave-1
type: reference
status: active
date: 2026-07-25
base_sha: 4e3330cc8d0ad4a7a98478dfafcab2afebf0507a
depends_on:
  - wave-1-meta-orchestrator-prompt
  - wave-1-execution-state
---

# Per-Seat Worktree Isolation Protocol (concurrent external review boards)

**Mandated by the maintainer, 2026-07-25:** *"Use a separate read-only worktree per external seat for
future concurrent boards; the D.2 shared-worktree interference must not recur."*

Applies to every concurrent board from Wave 1 Lane B onward. Lane A's board already ran and is not
retrofitted; its interference incident is the motivating evidence.

## The incident this prevents

During Lane A's D.2 round both seats ran genuinely concurrently (codex 18:03:25Z–18:08:23Z, glm
18:03:34Z–18:08:29Z) **in the same worktree**. The codex seat holds `evidence_cap: direct-run` and
mutated files to test fixture non-vacuity; the glm seat holds `evidence_cap: static-inspection` and was
reading that same tree. glm observed codex's uncommitted `if false &&` neutralization of the #198
exclusion branch at `dispatch-family-review.sh:3921` plus a transient fixture run dir.

glm handled it correctly — it explicitly reviewed the **committed** state and said so in its artifact —
and post-round verification confirmed the tree ended byte-identical to the reviewed head, so no evidence
was corrupted and no verdict rested on a mutated tree. But the hazard is structural, not a one-off: a
direct-run seat and a static-inspection seat sharing a worktree can always cross-contaminate, and a
less careful seat would have silently reviewed a mutated tree.

## Protocol

1. **One worktree per external seat, detached.**
   ```bash
   git worktree add --detach <seat-worktree> <reviewed-sha>
   ```
   Detached HEAD is deliberate: there is no branch for a seat to accidentally commit to. Name by lane +
   phase + seat, e.g. `~/Developer/wt-wave-1-lane-b-d2-codex`.

2. **Never place two concurrent seats in one worktree.** This is the whole point. A sequential board may
   reuse one worktree, but then concurrency MUST NOT be claimed.

3. **Pin every seat of a round to the same reviewed SHA.** Verify per seat before dispatch:
   `git -C <seat-worktree> rev-parse HEAD` must equal the round's reviewed SHA.

4. **Durable paths only.** Do NOT use `/private/tmp` — the OS reaped all five Wave-1 worktrees mid-cycle
   on 2026-07-24 and that reaping is the probable cause of a lane agent stall. Use `~/Developer/wt-*`.

5. **Post-round mutation audit, per seat.** After each seat exits:
   - static-inspection seat: `git -C <seat-worktree> diff --stat` MUST be empty. Non-empty means the seat
     exceeded its evidence cap — record it as a finding.
   - direct-run seat: a non-empty diff is expected and harmless because it is private to that seat's
     worktree. Still require the seat to restore the tree, and verify `git diff <reviewed-sha>` is empty
     before its verdict is accepted.

6. **Evidence normalization after the round.** Each seat writes its own board dir, intent, result,
   artifact and captures inside its own worktree. After the round, copy them into the canonical lane
   board dir under `review-board/<deliverable>/`, preserving per-seat provenance (which worktree produced
   which artifact) and recomputing hashes at the canonical location.

7. **Concurrency evidence is still timestamp-based.** Compare `started_at` / `ended_at` across the
   per-seat result files and claim concurrency only on demonstrated overlap. Never claim it from the
   protocol's mere existence.

## Hard constraint discovered — why seats cannot share one parent intent/result

The obvious alternative — give each seat an isolated *source* worktree but point `--intent-file` /
`--result-file` at one shared canonical wave ledger — **does not work under the current wrapper**:

- `scripts/dispatch-family-review.sh` enforces repo-boundary containment. Paths whose realpath escapes
  the adopter repo are rejected: *"values like '../outside' or in-repo symlinks pointing outside the repo
  are rejected; artifact_root must stay inside the repo boundary"* (`:1385`, with the realpath escape
  check at `:2121-2122`).
- The adopter root is resolved by walking up for the first ancestor containing `.git` **or** a
  `manifests/` directory (`scripts/_lib/adopter_root.py`, walk-up loop). A git worktree contains its own
  `.git` file, so **each per-seat worktree is its own adopter root**.
- Therefore a path from seat worktree A into sibling worktree B escapes A's root and is refused.
- Additionally the wrapper requires `--result-file` to be the intent's sibling ending in
  `-dispatch-result.yaml` (observed refusal: *"--result-file must end with '-dispatch-result.yaml' …
  convention: sibling of the intent file"*), so the ledger cannot be relocated independently.

**Consequence:** per-seat worktree isolation and a single parent-owned wave ledger are mutually exclusive
in the wrapper as it stands. Isolation therefore requires per-seat intents plus a normalization step
(item 6).

## Direct input to Lane B (#246)

This is a design constraint for the parent dispatch-wave contract #246 is building, not a defect to fix
inline:

- #246 wants "one parent-owned dispatch-wave operation" that "validates all sibling intents before the
  first provider call" and records "mutex scope" and truthful concurrency. Under the current wrapper,
  per-seat isolation fragments that into N sibling intents.
- #246 must therefore either (a) permit a declared shared wave ledger outside the per-seat root, with an
  explicit boundary exemption that cannot be abused for arbitrary path escape, or (b) define the
  normalization step as the canonical wave assembly, with the parent wave record reconciling N per-seat
  intents/results into one hash-bound ledger.
- Corroborating datapoint from Lane A: the wrapper issued **no `dispatch_batch_id` at all`, so
  `verify-lifecycle` emitted `F37-info: sibling receipts have no dispatch_batch_id` for D.2 and D.5 even
  though those seats provably overlapped. Concurrency had to be evidenced by hand-comparing timestamps.
  A parent wave record is exactly what would make that mechanical.

## Not applied retroactively

Lane A's board is complete and its evidence stands as recorded, including the disclosed D.2 interference
and the post-round verification that the tree was byte-identical to the reviewed head. This protocol
governs Lane B, Lane D, Lane C, and every later concurrent board.
