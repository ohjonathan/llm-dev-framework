---
id: i150-token-B.1-r3-failed-gate-adjudication
deliverable_id: i150-token
phase: B.1
role: meta-consolidator
family: claude
self_review: true
status: completed
---

# B.1 Round 3 — Terminal Failed-Gate Adjudication (immutable)

**Round 3 is a terminal hard halt under the current authority.** The one
authorized fresh whole three-family B.1 wave produced **two completed,
countable seats and one failed, uncountable seat**. The strict mechanical
board is therefore incomplete. Independently, the completed Codex peer seat
returned **Reject** with an executed critical blocker that breaches the
manifest watch item. Round 3 is the maintainer-set absolute ceiling for every
B or D review, so neither defect has an authorized review-round recovery.

This record is **not B.3** and supplies no implementation, fix, certification,
merge, or issue-closure authority. B.3 was not authored because the board was
incomplete. Phase C, D.2, D.3, D.4, and D.5 were not opened. Post-board
falsification, D.6, Phase E, Ontos session-end, push, PR, merge, issue
closure, tag, release, and Move 4+ remain held.

Review target (frozen, unchanged):
`6fa28e02d1c62cbdaf1c5d042d5f03dd66451bd1` (Phase-A spec v1.5 and
recalibrated manifest). Packet HEAD before transmission:
`4c1277f00b1ccf934161b89bf9a35a663d224d56`.

## Authority and readiness

The maintainer explicitly authorized exactly one B.1 round 3, continuous
execution toward D.5 only while every gate permitted, and an absolute
round-3 ceiling for B and D reviews. Families, providers, roles, models, and
trust tiers remained the frozen board plan:

- Codex/OpenAI peer, Codex CLI, model selected by the CLI;
- Gemini alignment through Google/AGY, static-inspection evidence cap; and
- GLM adversarial through OpenCode/NeuralWatt, literal `glm-5.2`,
  declared `attested-third-party` route profile
  `neuralwatt-opencode-glm-5-2-v1`.

Claude remained the excluded author/orchestrator family. Fallback lists were
empty. The maintainer separately approved transmitting the exact round-3
packet to all three providers after the outbound-transmission interlock.

Immediately before launch, the whole-lifecycle feasibility check and all
required preflights were green: distinct non-author families/providers,
author-family exclusion, role/trust requirements, route-specific readiness,
CLI probe, Codex login, AGY substrate, NeuralWatt variable presence,
GLM-mutex acquire/release, exact target/blob binding, schema, scope,
ancestry, clean tree, 0/3 allow-pending verification, output nonexistence,
and the required GLM dispatch-id and full-prompt secret scans.

## One coordinated foreground wave

Batch id:
`i150-token-B.1-round-3-20260717T025145Z`.

One persistent foreground supervisor launched all three immutable attempts
against the same target and fresh result path. The result rows started at
`2026-07-17T02:51:51Z` (Codex), `02:51:51Z` (Gemini), and
`02:51:52Z` (GLM), each with `round: 3` and the shared batch id.
The supervisor remained alive until every wrapper exited; this attempt had
no round-2-style process-lifetime failure. The GLM mutex was released after
its wrapper finished. Result, receipt, and global GLM-mutex locks are absent,
and no slice wrapper/provider process remains.

## Seat outcomes

| Seat | Family / role | Evidence | Status | Verdict | Countability and notes |
|---|---|---|---|---|---|
| 1 | codex / peer | direct-run; resolved model `gpt-5.6-sol` | completed; receipt appended | **Reject** | Countable completed seat. Critical B-C1 breaches the watch item; two minor findings also preserved. |
| 2 | gemini / alignment | static-inspection through AGY | completed; receipt appended | **Approve** | Countable completed seat. Watch-item row CLEAN; no findings. |
| 3 | glm / adversarial | one OpenCode/NeuralWatt `glm-5.2` attempt | **failed**; no receipt | none | Uncountable. Provider process exited 0 but emitted zero stdout bytes and no verdict artifact; wrapper classified `malformed-output`. |

Exactly two round-3 receipts exist, both linked to the shared batch id and
their result rows. No GLM receipt, verdict artifact, or S6a live-probe
sidecar exists. Preserved round-1 receipt rows are superseded by the
corresponding round-3 Codex/Gemini runs; round 2 has no receipts. No
cross-round stitching or carryover is used.

Mechanical verification is preserved at
`review-board/i150-token/B.1-r3-require-complete.txt`:

~~~text
FAIL result-status:    i150-token-b1-glm-adv — result.status=failed
verify-family-dispatch: FAILED — 1 violation(s) across 3 dispatches
~~~

`verify-family-dispatch.sh --require-complete` exited 1 and reported two
completed, one pending/failed of three dispatches.

## GLM failure classification

The GLM attempt ran from `2026-07-17T02:51:52Z` to
`2026-07-17T02:57:32Z`. OpenCode resolved
`neuralwatt/glm-5.2`, and the result records the intended provider,
model, wire protocol, redacted endpoint-origin hash, and trust-profile
metadata. The model performed only the two permitted file reads (spec and
manifest, with a second offset read of the spec), detected no 429, and used
no fallback or substitute. Its raw stdout is exactly zero bytes with the
empty-stream SHA-256
`e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855`;
the 188-byte redacted stderr is operational read chatter only.

The wrapper truthfully recorded `status: failed`,
`opencode_dispatch_failure_class: malformed-output`,
`stdout_substantive: false`, and
`artifact_sha256: sha256:missing`. Although route-resolution metadata
exists, the same-capture S6a evidence cannot be emitted without a completed
verdict. The empty stream fails artifact validation, and no bounded
same-capture sibling verdict exists. Hand promotion, stderr promotion, or an
evidence-cap upgrade would fabricate certification evidence and is
prohibited.

## Live Codex blocker B-C1

The critical defect is the contract's triple-string seed channel. The spec
requires future triple state to be derived from shipped-compatible
`count_region`/`seed_region` text, except for the separately
named unterminated-block divergence. For this valid Python:

~~~python
DOC = """text " # inside"""
X = """
# octokit real docstring body
"""
~~~

the complete first line is triple-closed, but shipped-compatible comment
scanning truncates it to `DOC = """text " `; triple detection on that
retained region is open. The proposed seed flow therefore creates phantom
triple state, consumes the real opener on line 2 as a closer, and leaves the
genuine body hit on line 3 neither force-counted nor present in its count
region.

The orchestrator independently reproduced the finding from a target archive;
the capture is
`review-board/i150-token/B.1-r3-blocker-reproduction.txt`. The file is
Python-valid (`pycompile_rc=0`), the shipped implementation correctly
emits line 3 (`shipped_code_rc=0`), full-line triple state is closed,
retained-region state is open, and executing the specified seed flow yields
`[False, True, False, False]` with an empty hit-line region. This
directly breaches the watch item that comment or prose can never suppress a
genuine code-only gate hit.

Correcting B-C1 requires a Phase-A contract revision (for example, an
explicit triple-aware seed channel or structured state events), a revised
sole-divergence claim, non-vacuous end-to-end and direct-pin coverage, exact
guards, and recalibrated totals. The round ceiling provides no authority to
revise and convene round 4.

## Terminal adjudication

- Preserve the intent, canonical and wrapper prompt bytes, raw captures, two
  completed verdicts, failed GLM row, receipts, verifier capture, and blocker
  reproduction exactly. Do not delete, repair, restamp, or promote them.
- No retry, substitution, fallback, family/provider/model/trust change,
  evidence upgrade, cross-round stitching, or round 4 is authorized.
- B.3 is not authored. Phase C and D.2–D.5 are closed without execution.
  D.5 was **not reached**.
- Strict P3 is not certified. Issues #150 and #207 remain open. Any future
  work requires a new maintainer authority envelope and a board-plan/spec
  revision; this record itself grants neither.

## Closeout validation

Schema validation, manifest conformance (4/4), grep-gate verification,
forbidden-symbol verification, review-seat checking, changed-path scope
(62 paths), and the non-raw staged whitespace check all passed. The full
`bash scripts/verify-all.sh` suite passed; its sole skip was the
operator-opt-in NeuralWatt live probe. Whole-index `git diff --check`
reports trailing whitespace only inside the immutable wrapper-produced Codex
raw stderr transcript. Those bytes are hash-bound evidence and were
deliberately preserved without normalization.

Exact terminal status:

~~~text
verify-family-dispatch: FAILED — 1 violation(s) across 3 dispatches
i150-token: halted at B.1 round 3; 2/3 countable; Codex Reject with reproduced B-C1; GLM malformed-output; round ceiling reached; D.5 not reached; strict P3 not certified; #150 and #207 remain open; maintainer authority required.
~~~
