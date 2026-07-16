---
id: i150-token-B.1-r1-failed-gate-adjudication
deliverable_id: i150-token
phase: B.1
role: meta-consolidator
family: claude
self_review: true
status: completed
---

# B.1 Round 1 — Failed-Gate Adjudication (immutable)

**Round 1 did not reach a countable strict-P3 board.** The one authorized fresh
coordinated three-family design wave produced **two completed seats and one
failed seat**, so the wave is mechanically incomplete. It is preserved
**failed and non-countable in its GLM seat**, with both completed verdicts
preserved unchanged. **Phase C remains locked. No B.3 consolidation was
authored** (a missing family verdict is a consolidation halt, not a row
omission). **No same-round retry, no second round, no provider substitution,
and no provider-limited fallback is claimed, requested, or authorized** —
the kickoff (`docs/v2/handoffs/2026-07-14_i150-token-kickoff.md` §5/§6)
routes an incomplete wave to a fresh maintainer ruling.

Review target (frozen): `9195a1bdba59cd0e0d4e6a388ea69a8cf606bd74`
(Phase-A spec v1.0 + Phase-0 manifest; implementation not written).

## Readiness preflights (all green before dispatch, 2026-07-16)

`bash scripts/cli-probe.sh` exited 0 with 5/5 families probed and canonical
flags confirmed (codex-cli 0.144.4; AGY 1.1.3 healthy substrate; opencode
1.17.18; claude 2.1.211). `codex login status` reported logged in. Both
NeuralWatt route variables were present (presence-only check). The GLM
dispatch mutex was free. The GLM dispatch id and full prompt bytes were
scanned with the production `scan_text_for_secrets` — clean.

## Seat outcomes

| Seat | Family/role | Status | Verdict | Notes |
|---|---|---|---|---|
| 1 | codex / peer | completed, mechanically valid (receipt appended) | **Request changes** | direct-run at the frozen target; all four witnesses independently reproduced; all eight §3.1 blob hashes re-verified; three findings below |
| 2 | gemini(AGY) / alignment | completed, mechanically valid (receipt appended) | **Approve** | static-inspection per evidence cap; watch-item CLEAN |
| 3 | glm(attested) / adversarial | **failed** | none | see failure classification |

Mechanical verification (exact machine output, preserved at
`review-board/i150-token/B.1-r1-require-complete.txt`):

```
FAIL result-status:    i150-token-b1-glm-adv — result.status=failed
verify-family-dispatch: FAILED — 1 violation(s) across 3 dispatches
```

`verify-family-dispatch.sh --require-complete` exit status 1
(2 completed, 1 pending/failed of 3 dispatches).

## GLM seat failure classification

The attested OpenCode/NeuralWatt dispatch ran 2026-07-16T13:49:53Z →
13:59:18Z under the wrapper's fresh per-dispatch XDG runtime root and the
global dispatch mutex, with the literal model `glm-5.2`. The redacted
stderr capture shows the session banner and exactly the two permitted
silent reads (the spec, then the manifest), then nothing further. The raw
stdout capture is **zero bytes**: the model ended its turn without emitting
any artifact text. The wrapper therefore recorded
`opencode_dispatch_failure_class: malformed-output` (empty non-verdict
output; CLI exit 0), wrote no verdict artifact, appended no receipt, and
produced no S6a route-attestation sidecar — a failed seat, exactly as the
capture contract requires. This is a provider-side content failure, not a
mutex, credential, XDG, capture, or route-attestation mechanics failure.
It does not match the known local-SQLite first-dispatch signature (which
classifies as a local CLI error) nor the historical narration/F35 shape
class (which requires nonempty prose output).

## Completed-seat findings preserved for the maintainer

The two completed seats did real work, and the peer seat's findings are
load-bearing for any future round:

1. **codex P-blocker 1 — the nested-template residual contradicts the hard
   invariant.** Spec §4.1.4(3)/§8 R3 admit a dangerous-direction residual
   (an embedded backtick inside a JS interpolation can close template state
   early and drop a later genuine body hit) while the watch item promises
   no suppression. Required action: specify a conservative open/unknown
   state for unsupported interpolation (or equivalent) so the residual
   fails toward counting, plus end-to-end and direct-import coverage.
2. **codex P-blocker 2 — phantom state seeded through parser divergence.**
   The frozen `find_code_region` treats a backslash inside single quotes as
   an escape, while the proposed seeding scanner treats single quotes as
   literal. On valid shell of the shape `echo 'x\' # comment containing a
   double quote`, the comment's quote character survives into the "proven
   code region", seeds phantom double-quote state, consumes the next line's
   genuine opener as its closer, and drops a real multiline string body
   line (incoming states traced `[false, true, false, false]`). Required
   action: align the seeding parser's quote semantics with the frozen
   helper or carry an explicit ambiguity signal that forbids seeding from
   uncertain text; add an end-to-end regression and a direct-import pin.
3. **codex P-major 3 — the active-doc inventory omits the live
   `manifests/` root** (six current deliverable manifests at the target).
   Required action: include it (with a stale-manifest self-test) or record
   an explicit authoritative exclusion.
4. **gemini** raised no alignment issues and re-attested the watch item
   CLEAN against the packet.

The codex watch-item re-attestation row is **BREACHED** (findings 1–2),
which is blocker-grade on its own under P15 rule 2 and would have gated
consolidation even if the GLM seat had completed.

## Adjudication

- The round is preserved exactly: intent, per-seat prompts, wrapper
  `.prompts/` copies, raw captures (including the zero-byte GLM stdout and
  its redacted stderr), the dispatch-result rows, the two appended strict
  receipts, and the require-complete output. Nothing is deleted, repaired,
  or restamped.
- Strict-P3 cardinality is not met at B.1 (2/3 countable seats). Under the
  kickoff there is no same-round retry and no self-authorized round 2; an
  incomplete wave is a halt for a fresh maintainer ruling, not fallback
  completion. `provider_limited_fallback_complete` is not claimed and may
  not be claimed without new explicit maintainer authority.
- Independent of the GLM seat, the peer seat's two preserved blockers are
  Phase-A contract defects that require a spec revision before any
  implementation could open; they are recorded above for the maintainer's
  routing decision.

Exact machine status:

```
verify-family-dispatch: FAILED — 1 violation(s) across 3 dispatches
i150-token: halted; strict P3 not certified; #150 and #207 remain open; maintainer decision required
```
