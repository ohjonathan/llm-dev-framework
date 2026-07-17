---
id: i150-token-B.1-r4-failed-gate-adjudication
deliverable_id: i150-token
phase: B.1
role: meta-consolidator
family: claude
self_review: true
status: completed
---

# B.1 Round 4 — Terminal Failed-Gate Adjudication (immutable)

**Round 4 is a terminal hard halt under the controlling authority.** The one
authorized fresh whole three-family B.1 wave produced **two completed,
countable seats and one failed, uncountable seat**. The strict mechanical
board is therefore incomplete. Independently, the completed Codex peer seat
returned **Reject** on **two independently reproduced critical contract
defects**. Round 4 is the maintainer-set absolute ceiling for every B or D
review, so neither the incompleteness nor the criticals has an authorized
review-round recovery.

This record is **not B.3** and supplies no implementation, fix, certification,
merge, or issue-closure authority. B.3 was not authored because the board is
incomplete; there is no canonical B.1 verdict for round 4. Phase C, D.2, D.3,
D.4, and D.5 are closed without execution. D.5 was **not reached**. Post-board
falsification, D.6, Phase E, Ontos session-end, push, PR, GitHub contact,
merge, issue closure, tag, release, and Move 4+ remain held.

Review target (frozen, unchanged):
`5e95a59875f44b074d4a1abc9df6cc7030e6814e` (Phase-A contract v1.7 under the
Q14-B bounded scope authority). Packet HEAD before transmission:
`97624e6a`.

## Authority and readiness

Two committed authorities govern this round. The round-4 authority at
`7557989a` is **controlling and unamended**: round 4 is authorized, it is the
absolute B/D review ceiling, and it is **critical-only** — critical findings
block, while major and minor findings are recorded and carried unless their
executed evidence proves critical impact. The Q14-B scope authority at
`9fb05e9e` resolved spec §5 Q14 by maintainer selection of path B and
authorized the bounded C/C++ preprocessing header-name and SQL-client handling
that v1.7 implements. The Phase-A scope halt at `acad1a45` remains truthful
immutable history and no longer blocks.

Families, providers, roles, models, and trust tiers were unchanged from the
frozen board plan:

- Codex/OpenAI peer, Codex CLI, model selected by the CLI;
- Gemini alignment through Google/AGY, static-inspection evidence cap; and
- GLM adversarial through OpenCode/NeuralWatt, literal `glm-5.2`, declared
  `attested-third-party` route profile `neuralwatt-opencode-glm-5-2-v1`.

Claude remained the excluded author/orchestrator family and is absent from
every counted seat. Every `fallback_models` list was empty. Nothing carried
into round 4: no cross-round stitching, no evidence upgrade, and no reuse of
any earlier-round verdict, finding, receipt, or attestation. The intent and all
three prompts were generated only after the v1.7 target commit existed and bind
no other SHA.

## One coordinated wave

Batch id:
`i150-token-B.1-round-4-20260717T055033Z`.

One coordinated foreground wave launched all three attempts against the same
target and a fresh result path, under the single batch id above. All three
result rows carry `round: 4` and that shared batch id.

### Capture and hash chronology

| Time (UTC) | Event |
|---|---|
| 05:50:33 | Batch `i150-token-B.1-round-4-20260717T055033Z` opened |
| 05:51:00 | **Codex wrapper invocation 1 fails during prompt staging** (see disclosure below). No capture id, no prompt file, no provider call, no result row, no receipt. |
| 05:51:01 | Gemini attempt starts (capture `…gemini-align.r4.c20260717T055100Z.78565.4899d1139d47ffac8b7effa62838aadf`) |
| 05:51:01 | GLM attempt starts (capture `…glm-adv.r4.c20260717T055100Z.78558.909d4c44f757e8a9dd6f67c12ef98155`) |
| 05:51:31 | Codex wrapper relaunched under the **same** batch; provider attempt starts (capture `…codex-peer.r4.c20260717T055131Z.84541.486b13c33ea401ead6e78da6c599ed62`) |
| 05:51:39 | Gemini attempt ends, exit 0, substantive stdout |
| 05:58:10 | GLM attempt ends, exit 0, **zero stdout bytes** |
| 06:01:48 | Codex attempt ends, exit 0, substantive stdout (198,630 tokens reported) |

Bound artifact and capture hashes:

| Seat | Prompt SHA-256 | Raw stdout SHA-256 | Artifact | Artifact SHA-256 |
|---|---|---|---|---|
| codex / peer | `e710dd2d…c379e6167` | `fed12fe7…6c4ed0e697` | `B.1-codex-peer.r4.md` | `fed12fe7…6c4ed0e697` (`raw_transcript_promoted`) |
| gemini / alignment | `0edd46f2…2ea249fb8` | `5ce88aa6…e9f58c3ee1` | `B.1-gemini-alignment.r4.md` | `5ce88aa6…e9f58c3ee1` (`raw_stdout`) |
| glm / adversarial | `f63ab8d2…b1b0377303` | `e3b0c442…b7852b855` (empty stream) | *(none produced)* | `sha256:missing` |

The Codex stderr capture hashes `8b8f83fb…9cfbe2b5d66`; the Gemini stderr
capture is empty (`e3b0c442…b7852b855`) and its AGY log hashes
`82ba4ba1…6b20936898`; the GLM redacted stderr is 258 bytes hashing
`6f9ea9d5…d8b62e44f790`.

## Disclosure: the pre-provider Codex staging incident

**This is recorded in full rather than smoothed over.** At `05:51:00` the first
Codex wrapper invocation **failed while copying its own prompt file**, with the
operating system reporting `Operation not permitted`. The failure occurred at
prompt-staging time, **before** any capture id was minted, any prompt file was
written under `.prompts/`, any provider was contacted, any result row was
appended, or any receipt existed. The wrapper was immediately relaunched under
the **same batch id** with the required filesystem permission, while the Gemini
and GLM attempts were already live.

**Classification: pre-dispatch staging failure, not a seat retry.** The
distinction is mechanical, not rhetorical. A seat retry presupposes a provider
attempt that produced evidence and was then re-run; here **no provider attempt
and no evidence of any kind existed** at the moment of failure. The tree
corroborates this independently: exactly one Codex round-4 capture id exists
(`c20260717T055131Z`), exactly one Codex round-4 prompt file exists, no Codex
capture bearing a `…T055100Z` stamp exists, and the round-4 result carries a
single Codex attempt (`attempt: 1`, `mode: primary`, `fallback_reason: none`).
The same-round-retry prohibition is therefore not engaged, and no substitution,
fallback, family/provider/model/trust change, or evidence upgrade occurred.

**Also disclosed: a 30-second start skew.** Codex began at `05:51:31` while
Gemini and GLM began at `05:51:01`. The wave is a coordinated single batch, not
a simultaneous one. The skew is recorded because it is a true departure from
the near-simultaneous launch profile of round 3 (all attempts within one
second), and a reader auditing the batch is entitled to see it rather than
infer a synchrony that did not occur. The skew has no bearing on either
outcome: all three seats bound the identical frozen target and identical
prompts, the seats do not communicate, and no seat's evidence depends on
another's timing.

## Seat outcomes

| Seat | Family / role | Evidence | Status | Verdict | Countability and notes |
|---|---|---|---|---|---|
| 1 | codex / peer | direct-run; resolved model `gpt-5.6-sol`; codex-cli 0.144.4 | completed; receipt appended | **Reject** | Countable completed seat. Two executed criticals (B4-CX-01, B4-CX-02); three majors and two minors also preserved. Watch-item row CLEAN. |
| 2 | gemini / alignment | static-inspection through AGY; cli 1.1.3 | completed; receipt appended | **Approve** | Countable completed seat. Watch-item row CLEAN; no blocking findings. |
| 3 | glm / adversarial | one OpenCode/NeuralWatt `glm-5.2` attempt; opencode 1.17.18 | **failed**; no receipt | none | Uncountable. Provider process exited 0 but emitted zero stdout bytes and no verdict artifact; wrapper classified `malformed-output`. |

**Exactly six lifecycle receipts exist in total** across the whole slice —
round 1 Codex and Gemini, round 3 Codex and Gemini, and round 4 Codex and
Gemini. **Only Codex and Gemini have round-4 receipts.** No GLM receipt,
verdict artifact, or S6a live-probe sidecar exists for round 4, or for any
round. The round-3 Codex/Gemini receipts are superseded by their round-4
counterparts; round 2 has no receipts. No cross-round stitching or carryover
is used anywhere in this record.

## Mechanical verification

Independent re-run preserved at
`review-board/i150-token/B.1-r4-require-complete.txt`:

~~~text
FAIL result-status:    i150-token-b1-glm-adv — result.status=failed
verify-family-dispatch: FAILED — 1 violation(s) across 3 dispatches
~~~

`verify-family-dispatch.sh --require-complete` **exited 1** and reported the
intent's three dispatches against a result of **2 completed, 1 pending**, with
`PASS` rows for the Codex and Gemini seats only. The verifier was re-run for
this adjudication and reproduced that output exactly; no evidence byte was
altered to obtain it.

## GLM failure classification

The GLM attempt ran from `2026-07-17T05:51:01Z` to `2026-07-17T05:58:10Z`.
OpenCode resolved `neuralwatt/glm-5.2`, and the result records the intended
provider, literal model, wire protocol, redacted endpoint-origin hash, and
`attested-third-party` trust profile `neuralwatt-opencode-glm-5-2-v1`. The
model performed only permitted reads of the two EH-14 boundary files (the
manifest and the spec, the latter at two further offsets), detected no 429, and
used no fallback or substitute.

Its raw stdout is **exactly zero bytes**, carrying the empty-stream SHA-256
`e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855`; the
258-byte redacted stderr is operational read chatter only. The wrapper
truthfully recorded `status: failed`,
`opencode_dispatch_failure_class: malformed-output`,
`stdout_substantive: false`, and `artifact_sha256: sha256:missing`.

Although route-resolution metadata exists, the same-capture S6a evidence cannot
be emitted without a completed verdict. The empty stream fails artifact
validation, and no bounded same-capture sibling verdict exists. **No GLM
artifact exists to consolidate.** Hand promotion, stderr promotion, or an
evidence-cap upgrade would fabricate certification evidence and is prohibited.
This is the same failure mode the attested route produced at rounds 1 and 3;
round 4 was its authorized fresh-round attempt, and the route ceiling is now
reached.

## Executed criticals: the Codex peer seat

Both criticals were **independently reproduced by the seat** from a `git
archive` extraction of the target, not accepted from the contract's or the
prompt's word. Each is independently sufficient to hard-halt.

### B4-CX-01 — the frozen acceptance gates are unsatisfiable

All eleven Q14-B direct-pin guard needles in the manifest contain
`PASS [i150] [i150] P…` — a **duplicated label prefix**. §11 requires fixture
calls labeled `[i150] P…`, and the unchanged `check()` helper prepends only
`PASS `. A conforming fixture therefore emits `PASS [i150] P…`, which no guard
matches. The seat compared all 65 literal `grep -cF` guard needles against the
enumerated fixture output: **54 matched and exactly 11 — P39 through P49 —
mismatched**, every mismatch being the duplicated prefix.

The consequence is that a *correct* implementation following the frozen
contract would still fail both new manifest pin guards. Making the guards pass
would require violating the exact fixture-label contract. The required
regression-gate set is mechanically unsatisfiable as frozen. Location: manifest
lines 271–275; spec lines 1705–1715; invariant fixture lines 28–33.

### B4-CX-02 — the M-G mutation oracle is unsatisfiable

M-G disables **only** `_scan_cpp_header_name`, yet names P39, P40, and P42 as
MUST-fail primaries. The mutation cannot affect any of them: P39 tests
configuration routing, which the mutation explicitly leaves unchanged; P40
tests shipped behavior outside a recognized operand, where the helper must
never fire; and P42 tests an `in_block=True` path where the helper must never
fire. These primaries must remain **green** under the specified mutation,
contradicting the global requirement that every named primary fail.

The seat confirmed by direct import of the target tokenizer that the P40
negative and P42 block-authority behaviors already hold on shipped code, and
that the A44 shipped control returns only its post-close hit. Disabling a new
helper cannot invalidate helper-independent properties. Location: spec lines
1176–1180 and 1218–1247; tracker line 50.

### Carried noncritical findings (recorded, not fixed)

Under the critical-only authority these are carried, not repaired, and none was
promoted by executed evidence:

| Id | Class | Substance |
|---|---|---|
| B4-MJ-01 | major | The contract claims exactly two count/seed divergences, but executable SQL client lines are a **third** (full line counted, empty seed); M-E's "ALL text-seeding divergences" framing is correspondingly inaccurate. |
| B4-MJ-02 | major | §11's row-level enumeration combines `_PY_LIKE`, `_C_LIKE`, and `_SQL_LIKE.multiline_quotes` into one row despite requiring each config value its own anchor row. |
| B4-MJ-03 | major | `_scan_cpp_header_name(text, i) -> end_index \| None` does not define what `i` indexes, nor how the caller distinguishes "not a recognized operand" from "recognized but unterminated/spliced" — only the latter may enter `AMBIGUOUS_OPEN`. |
| B4-MN-01 | minor | End-to-end assertion failures do not identify which assertion dimension failed. |
| B4-MN-02 | minor | §3's host-tool inventory omits `shasum`, which the Phase-C mutation-restoration protocol requires. |

## Why the Gemini approval cannot cure the round

The Gemini alignment seat completed under a **static-inspection** cap and
returned **Approve** with no blocking findings, verifying the contract against
the kickoff charter, the Q14-B bounds, the round-4 ceiling, and the watch item,
and recording B-M1/B-M2 as carried. That verdict is preserved intact and is not
disturbed here.

It cannot cure this round, for two independent reasons, and the distinction
between **verdict content** and **lifecycle mechanics** is what carries the
adjudication:

1. **Lifecycle mechanics.** The board is *incomplete* at 2/3 countable. A
   complete board is a mechanical precondition, not a vote to be won. Two
   completed seats cannot be stitched into the missing third, and no majority
   arithmetic over an incomplete board is authorized. There is no cross-seat
   majority to compute and nothing to stitch.
2. **Verdict content.** The two Codex criticals are *executed* findings —
   reproduced from the frozen target by a direct-run seat — while the Gemini
   seat's cap is static-inspection and its lens is charter alignment, not gate
   satisfiability. A static approval on architecture compliance does not
   contradict, and cannot outweigh, an executed demonstration that the frozen
   acceptance gates and mutation oracle are impossible to satisfy. The two
   seats are not in conflict; they examined different things. Under the
   critical-only authority, one unresolved executed critical blocks, and there
   are two.

**There is no canonical B.3 verdict because B.1 is incomplete.** Strict P3 is
not certified, not claimed, and not claimable in this envelope.

## Terminal adjudication

- Preserve the intent, canonical and wrapper prompt bytes, raw captures, both
  completed verdicts, the failed GLM row, the six receipts, and the verifier
  capture exactly. Do not delete, repair, restamp, or promote them.
- **Round 4 is the absolute ceiling.** No same-round retry, substitution,
  fallback, family/provider/model/trust change, evidence upgrade, cross-round
  stitching, or round 5 is authorized.
- The v1.7 target `5e95a598` is **falsified** by the two reproduced executed
  criticals, and the board is independently incomplete. Both defects are
  contract-level: correcting either B4-CX-01's guard/label binding or
  B4-CX-02's primary/control sets **changes the frozen contract**, and no
  authority to revise and convene exists.
- B.3 is not authored. Phase C and D.2, D.3, D.4, and D.5 are closed without
  execution. D.5 was **not reached**. The four governed implementation paths
  remain byte-identical to the effective base; **no product byte changed**.
- Post-board falsification, D.6, Phase E / Ontos session-end, push, PR, GitHub
  contact, merge, issue closure, tag, and release remain held. Issues #150 and
  #207 remain open.
- **Terminal condition: HALT awaiting new maintainer authority.** Any future
  movement requires an explicit scope/round/board-plan revision and a new
  target — not silent edits to this record, the contract, or the preserved
  evidence. This record grants no such authority.

## Closeout validation

YAML safe-load of the round-4 intent and result passed. Schema validation,
manifest conformance, grep-gate verification, forbidden-symbol verification,
review-seat checking, and changed-path scope passed. Route and redaction
metadata on the attested GLM leg is intact and was not modified. All eight
governed and read-only blobs remain byte-identical to the effective base
`8e3b9e64`, and the target's contract bytes at `5e95a598` are unchanged.
Tracker and log updates are strictly append-only; no earlier row, note, or
adjudication was rewritten. Nothing is staged or committed.

`git diff --check` reports trailing whitespace only inside immutable
wrapper-produced raw provider captures. Those bytes are hash-bound evidence and
were deliberately preserved without normalization.

Exact terminal status:

~~~text
verify-family-dispatch: FAILED — 1 violation(s) across 3 dispatches
i150-token: halted at B.1 round 4; 2/3 countable; Codex Reject with reproduced criticals B4-CX-01 and B4-CX-02; GLM malformed-output; absolute round ceiling reached; no canonical B.3; D.5 not reached; strict P3 not certified; #150 and #207 remain open; maintainer authority required.
~~~
