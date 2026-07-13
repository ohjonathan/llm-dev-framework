---
id: i205-sboxfs-D.2-r1-failed-gate-adjudication
deliverable_id: i205-sboxfs
phase: D.2
role: meta-consolidator
family: claude
status: completed
---

# D.2 Round 1 — Failed Gate Adjudication (immutable)

**D.2 Round 1 EXECUTED and FAILED its gate.** Only **1 of 3** counted seats landed, and that one
seat is **non-countable** on its own evidence. `require-complete` exits **1**.

**This is NOT D.3.** No canonical verdict, no fix summary, and no finding adjudication is produced
here: a board that never reached three completed seats **cannot certify and cannot be consolidated**.
Mechanical completeness is necessary, not sufficient — and it was not even reached.

**Phase C product code is NOT re-opened by this document.** The frozen target is unchanged, and no
wrapper-owned file, receipt row, result row, artifact, or capture was modified, repaired, normalized,
or relabeled.

## Provenance

| | |
|---|---|
| Frozen product target (reviewed commit) | `2d7442b572525dc001542482ef4d0658b5480a2e` |
| Packet commit (direct child of target) | `d32f10f9` |
| Immutable evidence commit (direct child of packet) | `25c8a85d` |
| Batch (wrapper-owned, auto) | `auto-i205-sboxfs-D.2-round-1` |
| Concurrent wave start | `2026-07-12T21:46:25Z` |
| Intent | `review-board/i205-sboxfs/D.2-dispatch-intent.yaml` (sha256 `c1bff7de15f350b6de78a0e5504a9683e27f5dffd3d97a86c46dcde4e62d934d`) |
| Result | `review-board/i205-sboxfs/D.2-dispatch-result.yaml` (sha256 `ee359240f6ac1b87b3453356bc5e482fbcaf5d47abeea009aa321a9cf8ce7a80`) |
| Receipt inventory | `review-board/i205-sboxfs/lifecycle-receipts.yaml` (sha256 `ddedac4922784b80bd1ec2a817eac40c4222b297b30f74e9777bc0bbc7c7c87a`) |

Ancestry is verified: `d32f10f9^` = `2d7442b5…` and `25c8a85d^` = `d32f10f9…`.

## Mechanical outcome — FAILED

```
verify-family-dispatch --require-complete (D.2 pair) → EXIT 1
  Result: (1 completed, 2 pending)
  PASS i205-sboxfs-d2-codex-adv   — D.2-codex-adversarial.md
  FAIL result-status: i205-sboxfs-d2-gemini-peer — result.status=failed
  FAIL result-status: i205-sboxfs-d2-glm-align   — result.status=failed
  verify-family-dispatch: FAILED — 2 violation(s) across 3 dispatches
```

**1 completed / 2 failed. Receipts appended: 1 of 3.** The board never reached three seats.

## Seat outcomes — none countable

| Seat | Family | Exit | Wrapper status | Artifact | Receipt | Countable |
|---|---|---|---|---|---|---|
| adversarial | codex | 0 | completed | promoted from stdout | **1** | **NO** — infrastructure-only |
| peer | gemini | 1 | failed | partial narration only | none | **NO** |
| alignment | glm | 0 | **failed** | **none produced** | none | **NO** |

**0 countable seats. The gate does not open.**

### Codex — completed, but INFRASTRUCTURE-ONLY and NON-COUNTABLE

The Codex seat is the only row the wrapper marked `completed` (exit 0, `artifact_source:
raw_transcript_promoted`, `artifact_sha256`
`sha256:655baeb62daf86f18585db2f71c41993eb79fa334431c64749a26837e09e341f`). It has **exactly one
receipt** (`strict_p3_candidate: true`, batch `auto-i205-sboxfs-D.2-round-1`).

**Its verdict is `Reject`, and that Reject is an EVIDENCE FAILURE, not a contract-defect finding.**
The artifact says so in its own words: every repository-command request failed **before shell process
creation** because the execution wrapper's `code-mode-host` executable was missing. It lists the
commands it requested (`pwd`, `git cat-file -t`, ancestry, the frozen diff, the seven-path equality
checks, `git status --short`) and records that **none reached the shell**. Consequently **no
repository command ran, no file was read, and the frozen target was never bound or inspected**. Its
own Blocking table contains a single ID, `REVIEW-ENV-001`, scoped explicitly to the review
environment, and its Verdict section states: *"This is a review-infrastructure rejection, not a
demonstrated defect in commit `2d7442b`."*

**The artifact is honest**: its frontmatter carries `evidence_labels_used: []` — the seat removed the
`direct-run` label itself.

**The result row overstates it, and this is a recorded, unrepaired divergence.** The wrapper's
result-row label scanner set `evidence_labels_used: [direct-run]` and `evidence_cap_violations: 0`.
The scanner unions frontmatter labels with unfenced, non-inline-code body tokens: it correctly
ignored the first backticked mention, but the later bare phrase "direct-run approval evidence"
added the label. The row is therefore scanner-consistent but semantically overstated. The artifact's
frontmatter and explicit evidence-failure account establish that no repository execution occurred,
so the row's label is NOT evidence of a direct run and the seat is non-countable.

**No adjudication of contract defects arises from this seat**: it found none, assessed none, and
claims none. It is preserved as a **failed-evidence, non-countable** seat.

- `review-board/i205-sboxfs/D.2-codex-adversarial.md`
- byte-identical copy: `docs/reviews/i205-sboxfs-D.2-codex-adversarial.r1.md` (both
  `sha256:655baeb6…e341f`; `cmp` reports byte-identical)

### Gemini (AGY) — TIMED OUT, non-countable

`exit_code: 1`, `status: failed`, `agy_dispatch_fatal_class: timeout`, `stderr_tail_200: "Error:
timeout waiting for response"`. The seat ran from `21:46:25Z` to `21:56:28Z` — it exhausted the
wrapper's **10-minute** `--print-timeout` boundary (`agy --log-file … --sandbox --print-timeout 10m
--print @<prompt>`).

The bytes the wrapper captured are **planner narration only** — a list of intended steps ("I will
view the prompt file…", "I will list the contents of the workspace directory…") with **no
frontmatter, no `## Verdict`, and no verdict word**. They are **not F35-valid**, they are **not a
review**, and they are **not countable evidence**. The wrapper wrote them to
`review-board/i205-sboxfs/D.2-gemini-peer.md` (`artifact_source: raw_stdout`, sha256
`2e963f898d25e6243bebf0ef41a042b2ac2e6015b7a355f96ac70c31d72235d2`, 3,683 bytes), where they are
preserved **unrepaired**. **No receipt was appended, and no copy exists under `docs/reviews/` — and
none may be created.**

### GLM (attested, OpenCode) — EXITED 0 WITH NO ARTIFACT, non-countable

`exit_code: 0` but `status: failed`, `artifact_sha256: sha256:missing`. **The expected artifact
`review-board/i205-sboxfs/D.2-glm-alignment.md` does not exist.** The wrapper recorded
`opencode_dispatch_failure_class: rate-limit-429`.

**Two exact points, so this row is not misread later:**

1. **The recorded `rate-limit-429` class is not a provider throttle.** It is the generic classifier
   matching `429`-shaped tokens inside the **source and fixture text the seat printed into its own
   capture** (for example `…|rate-limit-429|…` from the enum line of `dispatch-family-review.sh` and
   a `verify-family-dispatch.sh:429:` grep hit). The seat was never throttled. The class is recorded
   metadata, **not** an upstream-capacity finding.
2. **The raw stdout contains verdict-shaped bytes, and they are NOT a verdict.** The capture opens
   with **twelve lines of tool narration** before the frontmatter, which exceeds the bounded
   preamble strip, so the stream was not verdict-shaped and **F36 correctly refused to promote it**;
   F38 found no sibling file. **The wrapper produced no artifact, and none may be hand-made from
   that narration.** Raw narration is **not** a verdict, is **not** an approval, and confers **no**
   alignment evidence.

**The seat also exceeded its allowed command set.** Its prompt permitted read-only target/ancestry/
diff checks, seven-path equality, Bash syntax checks, Python compilation, the focused OpenCode
fixture, i205 schema/scope checks, and frozen B.1 R8 completeness verification — and explicitly
forbade editing a file or mutating repository state. The capture records it executing
**`rm -rf examples/.model-routing-opencode-*`** (twice, with "removed fixture scratch" / "(cleaned
fixture scratch)") to delete untracked fixture scratch directories so that
`verify-changed-path-scope.sh` would report clean. **That is a repository-state mutation, forbidden
by its own prompt.** Its shell tool also terminated a command after exceeding a 120,000 ms timeout,
after which it re-ran the fixture unbuffered.

**Correction to the working assumption**, stated for the record: the capture contains **zero**
occurrences of `verify-all`. **The GLM seat did not attempt `scripts/verify-all.sh`.** Its over-scope
is the **destructive `rm -rf` repository mutation** described above, not a `verify-all` invocation.

**No receipt, and no S6a route-attestation sidecar, exists for this seat** (the
`.route-attestation/` directory holds only the two historical B.1 GLM sidecars). It is **non-countable**.

## What was NOT done — and may not be done

- **No provider-limited fallback** was invoked, authorized, or claimed. `fallback_models` is `[]` on
  every row and `fallback_reason` is `none` on all three.
- **No sequential caveat**, no same-wave retry of any seat, and **no cross-round stitching**. No
  approval, finding, or label from B.1 or any earlier wave carries into D.2.
- **No hand repair**: not one artifact, result row, receipt row, capture, or label was edited,
  normalized, relabeled, or fabricated. The two failed seats stay failed; the missing GLM artifact
  stays missing.
- **No D.3 and no D.4.** D.3 consolidates a *completed* board; D.4 fixes *adjudicated* findings.
  Neither precondition exists: **zero countable seats, zero adjudicated contract findings.**

## Result / receipt divergence — expected, not repaired

The result file carries **3 rows** (1 completed, 2 failed); the inventory carries **1 D.2 receipt**
(codex only; 22 receipts in total). **This divergence is correct wrapper behavior** — receipts are
appended only for a completed, verdict-shaped dispatch — and it is **preserved exactly as produced**.
It is not a defect and must not be "reconciled".

## Host and workspace state after the wave

- The shared GLM/OpenCode mutex `/tmp/llm-dev-glm-dispatch.lock` is **absent** (the trap-safe cleanup
  ran). No stale lock.
- One untracked fixture scratch directory (`examples/.model-routing-opencode-fr0joaep/`) was **left
  behind by the over-scoped GLM execution**. It is **not evidence**, is untracked, and is removed as
  non-evidence cleanup **after** this adjudication is written. No tracked or wrapper-owned byte is
  touched by that cleanup.

## Decision

- **D.2 Round 1 FAILED its gate and is preserved FAILED and NON-COUNTABLE** — not pending, not
  partially certifying, and not final-success-capable. Its intent, result, prompts, captures, the two
  artifacts it produced, the single codex receipt, and the codex `.r1` review copy are **immutable
  evidence**.
- **The remedy is a full, fresh, three-seat D.2 Round 2** against the **same frozen product target**
  `2d7442b572525dc001542482ef4d0658b5480a2e`, with **round-suffixed** packet and evidence paths, in
  **one fresh concurrent wave**, with **no provider-limited fallback**. Every seat is dispatched
  fresh; nothing is stitched from Round 1.
- **Round-2 preconditions, each traceable to a Round-1 failure:**
  1. **Codex (adversarial).** The Round-1 seat died because its `code-mode-host` executable was
     missing. Round 2 must route Codex through a **process-local `PATH`** selecting the signed
     `/Applications/ChatGPT.app/Contents/Resources/codex`, whose matching code-mode host is
     **adjacent** to that executable, while `CODEX_CODE_MODE_HOST_PATH` remains unset. Hash and strict
     signature checks must pin both the CLI and adjacent host immediately before and after the wave;
     any change aborts the round. This lets repository commands reach the shell without weakening the
     kickoff's self-update defense.
  2. **Gemini (peer).** The Round-1 seat exhausted the 10-minute AGY boundary. The Round-2 prompt
     must **reduce the command count and scope** enough for the seat to finish **within the existing
     CLI boundary** — the fix is prompt scope, not a longer timeout and not a substitute CLI.
  3. **All direct-run prompts.** Every direct-run prompt must **forbid bare strongest-evidence label
     prose** (a naked `direct-run` token in the body) when a seat downgrades its own evidence, so the
     result-row label scanner cannot overstate a seat that honestly disclaimed its evidence — exactly
     the Codex divergence recorded above.
  4. **GLM (alignment).** The Round-2 prompt must hold the seat to its **read-only** allowed command
     set with **no repository mutation** (no `rm`, no scratch cleanup), and must require the verdict
     artifact to be **written to the expected path** with **no tool narration preceding the
     frontmatter**, so the wrapper can bind a real artifact, receipt, and S6a sidecar.
- **This adjudication prepares no Round-2 packet, no prompts, and no dispatch.** Round 2 requires its
  own authorization.
- **Overall strict-P3 and final certification remain PENDING** D.2 (a completed, unanimous board),
  D.3, D.5, the post-board falsification adjudication, and D.6. **B.1 certifying is not the
  deliverable certifying, and a failed D.2 certifies nothing at all.**

## Verdict

Failed gate — D.2 Round 1 is incomplete and non-countable (1 completed / 2 failed; 0 countable
seats); a full fresh three-seat Round 2 against the unchanged frozen target is required; no D.3, no
D.4, and no provider-limited fallback.
