---
id: i246-parent-owned-dispatch-wave-final-approval
deliverable_id: i246-parent-owned-dispatch-wave
phase: D.6
role: final-approval
family: claude
status: gated
halt_reason: >-
  Both terminal D.5 seats returned Request changes with P1 findings, and the corrections that answer
  them are POST-D.5 and externally unreviewed. The three-round ceiling is spent, so no seat can review
  them. Four gate rows are FAILED. This gate confers no merge, release or issue-closure authority.
deliverable_manifest_path: manifests/i246-parent-owned-dispatch-wave.yaml
reviewed_head: 9a4024163833bec2fb28db7fd88f3eb5d52ac49c
terminal_head: 26472f21d7d0f6f123f07cbd99e080722670eeba
base_sha: e6f914bb80c3666e9f0211f7498766068fd3ea50
fallback_evidence_mode: provider_limited_fallback
merge_authority: recommendation_only
---

# D.6 Final-Approval Gate — `i246-parent-owned-dispatch-wave` (#246)

**Certification statement (v1.8.0 one-of, per `templates/07-final-approval-gate.md`):**

> **provider-limited fallback; strict-P3 NOT certified — and this gate is GATED, not passed.**

No strict-P3 certification language appears in this artifact and none may be derived from it. This
gate does not merge, tag, close, or authorise any release action.

## Why this gate is GATED and not PASSED

**Both terminal D.5 seats returned `Request changes`.** That is the terminal external verdict for this
deliverable and it is not softened anywhere in this tree.

| Seat | Family | Verdict | Findings |
|---|---|---|---|
| verifier | codex | **Request changes** | 3 P1, 2 P2 |
| verifier | glm | **Request changes** | 2 P1 (one covering 2 surfaces), plus P2/P3 |

The corrections answering those findings landed **after** D.5. The three-round ceiling (B.1 → D.2 →
D.5) is spent and **there is no Round 4**, so no external seat has reviewed them. Per the repository's
correction rules, post-D.5 corrections **do not inherit the D.5 verdict**.

This is the same shape as Wave-1 Lane D's row 25: corrections landing after the terminal round with no
seat reviewing them. It is recorded, not waived. **No maintainer waiver is claimed or implied here.**

## Fallback disclosure (v1.8.0, Issue #10)

Two distinct non-author families (`codex`, `glm`) occupied every seat in all three rounds. The
`gemini` family was never fillable: AGY is `1.0.8` against the `1.1.1` certifying gate
(`scripts/_lib/agy-health.sh:12`) under the standing 2026-07-17 no-upgrade ruling, and direct Gemini
CLI dispatch is retired (`scripts/dispatch-family-review.sh`, exit 64 `gemini-cli-retired`) — so a
present `gemini 0.41.1` binary does not make the family dispatchable. Evidence:
`blockage-evidence/gemini-agy-version-gated.txt`, sha256
`59a3445fa18e1df0dd4fb7873bc43bbebdc62d3e197aaf7e769c5d341a530472`.

strict-P3 requires ≥ 3 distinct non-author families. **Two of three is not strict-P3.** Certification
is **HELD**.

---

## Gate table

| # | Category | Prerequisite | Result |
|---|---|---|---|
| 1 | test | `bash examples/parent-owned-dispatch-wave-fixture.sh` — 44 assertions, real child processes in real worktrees | **PASSED** (exit 0) |
| 2 | test | `bash examples/dispatch-wave-fixture.sh` — PR #259's 34 assertions **unchanged** | **PASSED** (exit 0) |
| 3 | test | `bash scripts/verify-all.sh` with live probes unset | **PASSED** (one env-gated skip: `model-routing-neuralwatt-opencode-live-probe.py`) |
| 4 | test | `bash scripts/check-meta-orchestrator-handoff.sh --require-concurrent-wave-contract <handoff>` | **PASSED** (11/11 fields) |
| 5 | test | **Parent-owned dogfood reconciliation** — `verify-dispatch-wave.sh --ledger D.5-wave-ledger.yaml --receipts lifecycle-receipts.yaml` | **PASSED at the terminal head, but UNREVIEWED** — see row 5 note |
| 6 | scope | Delta inside `scope.allowed_paths`; no `forbidden_paths`; `scripts/_lib/adopter_root.py` untouched | **PASSED** |
| 7 | cardinality | Family remains the sole cardinality axis; author family excluded; trust not promotable | **PASSED** |
| 8 | verdict-presence | B.3, D.3 canonical records and both D.5 verifier artifacts present | **PASSED** |
| 9 | blocker-closure | No open/preserved blocker lines remain in any canonical verdict | **FAILED** |
| 10 | branch | Working tree clean; ahead of `main`, behind by 0 | **PASSED** |
| 11 | test | `bash scripts/verify-lifecycle.sh <manifest> --mode provider-limited-fallback` exits 0 | **FAILED** |
| 12 | test | Terminal D.5 external verdicts are Approve/Concur | **FAILED** |
| 13 | scope | Phase C path allowlist as frozen at Phase A, without expansion | **FAILED** |

**`failed_rows: ["9", "11", "12", "13"]`**

### Row 5 — the reconciliation passes, and no seat has seen it

At the terminal head the required command exits **0**:

```
CONCURRENT — 2 seats overlap on [2026-07-27T22:03:41+00:00,2026-07-27T22:11:48+00:00] (RECEIPT-BOUND, proven)
launch-all-before-await ATTESTED by the parent's barrier record (2/2 children blocked at release,
  enforced=True) — PARENT-AUTHORED, not independently witnessed
parent window corroborated against receipt-derived child span [22:03:39, 22:13:17]
receipts reconciled (2 receipt(s))
OK (1/1 wave(s) truthful)
```

This is #246's load-bearing acceptance evidence and it **exists**. But both D.5 seats' P1-1 correctly
reported that it did **not** reconcile at the reviewed target `9a40241`: the ledger was `partial` with
zero D.5 receipts, because the seats were still executing when they inspected it. Two further defects
had to be fixed afterwards — `capture_id` is wrapper-allocated, and the ledger recorded the parent's
observed child-process window rather than the wrapper's provider window (they differ by ~8 s because
the child window includes barrier and mutex wait). **No seat has reviewed the passing result.**

### Row 9 — blocker-closure FAILED

D.5 preserved blockers from both seats. Every one is addressed in the tree, but the addressing is
post-D.5 and unreviewed, so the row cannot be called closed. Two residuals are additionally queued
`priority: blocking`:

- `ra-i246-barrier-second-writer` — the launch barrier is **attested, not witnessed**. Both operands
  are authored by the process that decides when to fork, await and release. Closing it needs each
  child to bind its own barrier observation into its wrapper-written receipt.
- `ra-i246-toctou-child-attests-seal-deferred` — the wave seal is a snapshot, not a watch; the
  swap-and-restore residual is open.

### Row 11 — the lifecycle verifier FAILED (`provider_limited_fallback_incomplete`)

Two root causes, both understood and neither hidden:

1. **`parallelism-attestation-missing` on B.1 and D.2.** F37's attestation is binary — all receipts
   share one batch id, or all carry a sequential caveat — and **neither clause can express a wave that
   was concurrent and then had one seat retried**, which is a shape #246 requirement 7 explicitly
   requires to be distinguishable. Both rounds are that shape. A third clause was drafted and
   **removed** rather than shipped, because any version narrow enough to stop a fully-sequential board
   claiming "retry" cannot fire on a two-seat board. The linkage evidence exists — the parent ledger's
   `retry_of`, which `verify-dispatch-wave.sh` validates — it is simply not consulted here. Queued as
   `ra-i246-f37-cannot-express-retry-linked-wave`. **This is a FALSE NEGATIVE, documented in place.**
2. **`route-redaction` on the glm D.2/D.5 artifacts.** `HIGH_ENTROPY_TOKEN_RE` matches any ≥32-char
   token of `[A-Za-z0-9._~+/=-]`, which catches bare 40-hex git SHAs and even ordinary paths like
   `examples/dispatch-wave-fixture.sh`. My own D.5 prompt instructed each seat to *"confirm it with
   `git rev-parse HEAD` and state that SHA in your artifact"* — **so I caused this by instruction.**
   Verified: **no key material is present** (zero matches for `sk-*` or `*_API_KEY=`). Fixing it needs
   either `scripts/_lib/route_redaction.py` (out of scope) or a redaction-at-rest exemption (a further
   scope expansion with no review rounds left). Recorded as a failed row instead.

### Row 12 — terminal verdicts FAILED

Both D.5 seats returned **Request changes**. Not Approve. Not Concur.

### Row 13 — the frozen allowlist was EXPANDED

Phase A froze the Phase C allowlist. Implementing #246 item C required expanding it to
`examples/lifecycle-receipt-fixtures/**` and `examples/v1_8-fallback-fixtures/**`, because my Phase 0
blast-radius measurement scanned `manifests/` and `manifest/` and **never scanned `examples/`** — so 29
fixture inventories at 1.8.0/1.11.0/2.0.0/2.1.0 that the exact-version condition had exempted began
failing correctly, breaking seven `verify-all` checks.

The expansion is **declared** in the manifest, in D.3, in D.4 and in both D.5 prompts, and both seats
were explicitly asked to judge it — which is the "explicitly re-reviewed allowlist" B.1's codex seat
required rather than the silent widening it forbade. But the frozen-allowlist prerequisite as written
is false, so the row is FAILED rather than argued away.

---

## What #246's acceptance criteria actually achieved

| Criterion | State |
|---|---|
| Fixture: 3 sequential children sharing an ID fail concurrency attestation | **met** |
| Fixture: parent-launched wave passes and proves child overlap | **met** (overlap receipt-bound) |
| One-seat retry represented distinctly, cannot relabel the round | **met** in the parent ledger; **not** expressible in F37 (row 11) |
| Authorized sequential exception truthful, cannot satisfy a concurrent claim | **met** |
| Gate applies to all supported manifest versions, not only 1.7.0 | **met** (1.7.0 → 2.1.0) |
| B.1/B.2/D.2/multi-verifier D.5 use the canonical instruction and mechanical gate | **met** |
| Pre-A guidance to fan out concurrently | **met** (templates/02 matrix) |
| Product seats start with the engineering wave when independent | **met** (matrix) |
| GLM/OpenCode mutex does not block unrelated seats | **met**, measured (codex 18 ms vs 523 ms) |
| Documentation includes a complete concurrency/fan-in matrix | **met** |
| Historical receipts readable, labeled unknown/unattested, never retro-certified | **met** (closed content-hash pin table) |
| Canonical template/checker rejects "dispatch all three" | **PARTIALLY met** — only with `--require-concurrent-wave-contract`; not the default |
| Wrapper-owned concurrent fan-out becomes the canonical dispatch surface | **met** (`scripts/dispatch-wave.sh`, dogfooded in D.2 and D.5) |
| Concurrency proven from parent events rather than a shared label | **met for overlap; ATTESTED not witnessed for launch discipline** |

## Authority

This gate confers **no** merge authority, **no** release authority and **no** authority to close #246.
`#246` remains **OPEN**. Merge and closure require a later explicit maintainer grant naming an exact
reviewed head. No tag, no release, no force-push, and no automatic closing keyword appears in the PR
body.

`merge_authority: recommendation_only`. Certification **HELD**.
