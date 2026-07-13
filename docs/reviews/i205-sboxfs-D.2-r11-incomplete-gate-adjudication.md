---
id: i205-sboxfs-D.2-r11-incomplete-gate-adjudication
deliverable_id: i205-sboxfs
phase: D.2
role: meta-consolidator
family: codex
status: completed
---

# D.2 Round 11 — Terminal Incomplete-Gate Adjudication

**Round 11 is terminal at 2 of 3 countable seats.** The wrapper-level
`verify-family-dispatch.sh --require-complete` command exits 0 with three
completed rows, but first-hand command-level and schema adjudication rejects
the Gemini/AGY seat. The completed wave therefore does not meet the
maintainer-amended requirement for three mechanically valid, truthful,
direct-run seats.

Per the final Round-11 maintainer amendment, issue #205 is
`maintainer_deferred` and remains open. No D.3, D.4, D.5, post-board
falsification, D.6, provider-limited fallback, or evidence-only Round 12 is
authorized. `strict_p3_review_complete` is not emitted.

## Frozen provenance

| Field | Value |
|---|---|
| Review target | `3849a742477177e721eac0971a94c9e8f36f821f` |
| Pre-product base | `02436f567a530bbc0fd4f4b96d416facb7b2ab8a` |
| Audited packet commit | `3b9bc34e5f746411b85fc234eba663f28d5f90bd` |
| Batch | `auto-i205-sboxfs-D.2-round-11` |
| Wave | `2026-07-13T14:04:56Z` to `2026-07-13T14:16:31Z` |
| Launcher SHA-256 | `a38abbc053011fdc68966f8b0fd6f146de2c223f09e4c953651e4e578d3d1e79` |
| Result SHA-256 | `e7725a1335fa91bdd3be2e24b225f7cd217606889b6d7017a2589305d59b0337` |
| Receipt inventory SHA-256 | `2bba5f107247954b8ba849fcfb6c1a451d3714bfd4d8596d7c13c5d35001cbe0` |

Before dispatch, independent semantic, packet-mechanical, and launcher audits
each returned the exact status `ACCEPT/DISPATCH`. The durable one-shot marker
was absent before launch and was atomically consumed immediately before the
three provider process groups were started. It remains present. The global GLM
mutex and the operator-owned outer GLM XDG root are absent after the wave, and
no Round-11 provider or launcher process survives.

All seven product paths remain byte-identical to the frozen target. No product
code changed during the wave.

## Wrapper-level result

The exact post-wave verifier command exits 0:

```text
verify-family-dispatch: OK — 3 dispatches verified
PASS i205-sboxfs-d2-codex-adv: codex/adversarial
PASS i205-sboxfs-d2-gemini-peer: gemini/peer
PASS i205-sboxfs-d2-glm-align: glm/alignment
```

That result proves wrapper completion and artifact/result bindings. It does not
prove that a reviewer truthfully reported every required command outcome, and
it does not validate the lifecycle-receipt inventory against its JSON schema.

## Countability — 2 of 3

| Seat | Wrapper | Artifact | Verdict | Countable | Disposition |
|---|---|---|---|---|---|
| Codex adversarial | completed | `ca463ee338fa625e…` | Request changes | **yes** | Full deterministic fixture ran exactly once and exited 0; every required binding/check exited 0; `[direct-run]` is truthful. |
| Gemini/AGY peer | completed | `4768dfa450e238a1…` | Approve | **no** | The first required schema run exited 1, was rerun with sandbox bypass, and the final artifact omitted the failed exit while retaining `[direct-run]`. Its receipt also violates the closed artifact-source enum. |
| attested GLM alignment | completed | `75590360765cb3d5…` | Approve | **yes** | Every amended required check exited 0; target binding held; S6a passed and binds the same artifact. |

### Codex — countable

The Codex seat used the pinned Codex-family route, ran the full deterministic
fixture exactly once to `PASS model-routing-opencode-fixture` / `EXIT-FIXTURE
0`, and reported all other required exits as 0. Its truthful `Request changes`
verdict is countable under the amendment. Its findings are preserved but are
not promoted into D.3 because the board as a whole did not reach three
countable seats.

### Gemini/AGY — uncountable

The wrapper-produced artifact is well shaped and the wrapper appended a
receipt. The command-level record bound by the AGY transcript proves a
mandatory-rule contradiction:

```text
first required schema invocation:
  BypassSandbox: False
  PermissionError while reading check-jsonschema's pyvenv.cfg
  EXIT-SCHEMA 1

second invocation of the same required check:
  BypassSandbox: True
  verify-schema: OK
  EXIT-SCHEMA 0
```

The prompt required a non-approving `static-inspection` downgrade if any
required command exited nonzero. The final artifact instead says only that the
schema check was run, labels the evidence `[direct-run]`, and approves. It
omits the failed first exit. A later successful rerun cannot make that report
truthful under the immutable prompt contract, so the seat is uncountable.

Separately, this command exits 1:

```text
check-jsonschema --schemafile manifest/lifecycle-receipt-inventory.schema.yaml \
  review-board/i205-sboxfs/lifecycle-receipts.yaml
```

The Round-11 Gemini receipt uses `artifact_source:
agy_transcript_final`, but the receipt schema's closed enum allows only
`worker_file`, `raw_stdout`, `raw_transcript_promoted`, and
`orchestrator_consolidation`. The same stale-schema defect is visible in prior
AGY receipt rows; no historical or wrapper-owned receipt is hand-edited here.

The artifact, transcript, result row, receipt, and binding sidecars are
preserved exactly as produced. Nothing is relabelled, repaired, or counted.

### GLM — countable

The attested NeuralWatt/OpenCode `glm-5.2` seat ran every amended required
check with exit 0, retained target/worktree binding, produced a valid
`[direct-run]` artifact, and appended a receipt. Its S6a sidecar is `passed`,
has SHA-256 `031da3626db338541c752088329517514bc9c92513d0d4b1312111f1d2e014aa`,
and binds the same prompt and artifact.

## Terminal decision

- Machine status: `maintainer_deferred`.
- Issue #205 remains open.
- Countable D.2 seats: `2/3`.
- Strict-P3 terminal status: **not emitted**.
- No provider-limited fallback.
- No D.3/D.4/D.5/post-board-falsification/D.6 continuation.
- No evidence-only Round 12.
- No merge, issue closure, tag, or release action.
- Sequential execution advances to `gem-retire`.

## Verdict

Mechanically non-certifying and substantively short. Codex and GLM count;
Gemini does not. Round 11 is preserved as the final i205 completion attempt for
this cycle, and #205 is `maintainer_deferred` and open.
