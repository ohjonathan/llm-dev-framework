---
phase: D.5
role: verifier
family: glm
deliverable_id: wave-1-dispatch-controls
status: completed
---

# D.5 Verifier Review — wave-1-dispatch-controls (#228, #246)

Static inspection only. Target `39b68a0`. Lane B correction delta `git diff b1aa367
68b41d5` — 16 files, +568/-94, confirmed bit-for-bit against the brief.

## Item 1 — Mandatory governing manifest (D.2 P1): VERIFIED, unbypassable

`scripts/dispatch-family-review.sh:1701-1714`. `cb_review_dispatch` is set to 1 when
**any** non-empty `--phase` **or** `--append-receipt` is present (lines 1705-1708);
if no manifest resolves, exit 64 with `CB-GATE=no-governing-manifest` (lines
1709-1714), before CLI binary resolution (line 1746) — so no local execution and no
provider call.

Edge cases, each traced statically:

- **Non-enum phase** (`--phase FOO`, no `--append-receipt`): the enum guard at
  lines 523-529 lives *inside* the `if [[ -n "$append_receipt" ]]` block, so it
  never fires without `--append-receipt`. But `receipt_phase` is non-empty →
  `cb_review_dispatch=1` → line 1709 requires a manifest. **No escape.**
- **Empty-string phase** (`--phase ""`): `receipt_phase=""`. If `--append-receipt`
  is also set, line 515 adds `--phase` to `receipt_missing` and exits 64. If not,
  `cb_review_dispatch=0` → NON-REVIEW-DISPATCH carve-out (cannot emit a receipt).
  **No escape.**
- **Nonexistent manifest**: line 1717 `[[ ! -f ... ]]` → exit 3. **No escape.**
- **Unreadable manifest** (exists, permission-denied): `-f` returns true (checks
  existence + regular-file, not readability), so execution reaches
  `verify-circuit-breaker.sh`. Its loader catches only `FileNotFoundError` (line
  392); `PermissionError` from `open(path)` propagates as an unhandled Python
  exception → non-zero exit → `cb_gate_rc != 0` → exit 3. **Fail closed.**
- **`--append-receipt` without `--phase`**: pre-existing exit 64, lines 513-521.
  **No escape.**

## Item 2 — Dual markers + non-vacuity: VERIFIED

`examples/circuit-breaker-bound-fixture.sh` fake CLI (lines 218-222): touches
`FIXTURE_PROBE_MARKER` on `--version`/`--help` only; touches
`FIXTURE_PROVIDER_MARKER` only on the dispatch path. Case 15a (lines 355-376)
asserts: exit 64, no `PROVIDER-RAN`, no `PROBE-RAN`, no receipt written. Case 15b
(lines 380-386) is the control: same invocation WITH a manifest → exit 0,
`PROVIDER-RAN` present, `CB-GATE=passed`.

**Mutation reproduced by static inspection.** The pre-correction wrapper at
`b1aa367` has `CB-GATE=not-enforced — no governing manifest declared` (b1aa367
wrapper, line 3923) with **no exit** — it proceeds into CLI binary resolution and
the provider attempt. The `if [[ -n "$cb_gate_manifest" ]]` guard (b1aa367, line
3896) means NO manifest → the entire gate block is skipped. And the old gate sits
*after* CLI binary resolution (b1aa367, line 3892 onward), so `--version`/`--help`
probes run first and touch `PROBE-RAN` before the gate is consulted.

The mutation produces **five** failures across two cases, confirming the brief's
count: four in case 15a (`manifestless review dispatch was not refused (exit 0)`,
`reached the provider`, `executed the binary locally before refusing`, `still
produced a receipt`) plus one in case 14a (`local-probe marker exists — the gate
still runs after the capability probe`, line 307) because the old gate ran the
untrusted binary locally before the exhausted-manifest block. The corpus fails,
not the individual case — non-vacuity is genuine.

## Item 3 — Within-budget manifest is live, not trivially satisfied: VERIFIED

`examples/cb-gate-within-budget.yaml`: `review_cycle_budget: 3`, `attempt_budget:
6`, one `B.1` round with one unresolved blocker (`fixture-round-1-open`). That is
1/3 cycles and 1/6 attempts — comfortably within budget, but the gate calls
`verify-circuit-breaker.sh` (lines 1727-1734) which **loads and evaluates** the
manifest each run. If a future edit pushed this to exhaustion, every fixture
naming it would start failing at the gate with exit 3 rather than silently losing
coverage. 9 fixture files reference it; ≥11 explicit `--circuit-breaker-manifest`
invocation sites confirmed, plus the shared invoke helper in
`v1_10_0-agy-substrate-fixture.py:687-690` that auto-injects the manifest into
any review-shaped argv lacking one, and the helper in
`model-routing-opencode-fixture.py:1690-1706` that adds the manifest alongside
`--append-receipt`/`--phase`. No review dispatch in either fixture escapes the gate.

## Item 4 — Carve-out NON-REVIEW-DISPATCH: VERIFIED, no third door

Two-step chain, each leg statically confirmed:

1. `--append-receipt` → requires `--phase` (exit 64, lines 513-521). Case 15c
   (lines 394-399) asserts this.
2. `--phase` (non-empty) → requires a manifest (exit 64, lines 1706-1714). Case
   15a asserts this.

The receipt append (lines 6210+) runs exclusively under `if [[ -n
"$append_receipt" ]]`. There is **no** auto-receipt mechanism and no other code
path that writes a strict-P3 lifecycle receipt. A NON-REVIEW-DISPATCH (no `--phase`,
no `--append-receipt`, line 1743) has no phase and no receipt, so it cannot occupy
a review-board seat (strict-P3 boards are receipt-bound via
`verify-lifecycle.sh`). Case 15d (lines 407-418) asserts it proceeds but writes
no receipt. **No third door.**

## Item 5 — Capability-probe ordering: VERIFIED

Section ordering in the wrapper: gate `# ---- V2-I228 PRE-SPEND` at line 1628 →
`# ---- CLI binary resolution` at 1746 → `# ---- provider probe` at 3164 →
`# ---- R-27 --version signature gate` at 3184 → `# ---- invoke CLI` at 3307. The
gate reads only argument-derived values (`receipt_phase`, `append_receipt`,
`circuit_breaker_manifest`, `manifest_file`, `lens`, `family`) — nothing it needs
is computed later, so the hoist is sound.

Disclosed residual confirmed and acceptable: the gate's role token is the caller's
`--lens`, validated against `intent.role` only at the intent cross-check (line
2004, *after* the gate but *before* the provider call). A mismatched lens cannot
reach spend — the cross-check refuses first. The deliverable-wide treadmill bound
(always in gate scope, lines 1724-1735) catches role/family rotation independent of
the per-tuple scope. Case 14a (lines 300-308) proves the probe marker is absent on
a blocked dispatch; case 14b (lines 325-328) proves it fires on the within-budget
control.

## Item 6 — #246 still OPEN: VERIFIED, cannot be misread as closed

`manifests/wave-1-dispatch-controls-review-packet.yaml:237-251`. `still_open` reads
verbatim: **"OPEN — UNCHANGED AND NOT UPGRADED. Both D.2 seats agreed this
requirement stays open, is honestly carried, and that #246 MUST NOT be closed on
this lane. Nothing in the D.2 correction touches it. Steps i-iv of the mechanism
remain UNIMPLEMENTED; only step v (this verifier as a post-facto primitive)
exists."** No completion language anywhere. The B.1 `claim_scope` (lines 97-103) is
marked **"SUPERSEDED BY THE D.2 CORRECTION BELOW."** Residuals are recorded under
`pre_certification_gating_items` (lines 260-291) with the clause: *"must not be
represented as... tamper-evident proof"* (lines 264-267).

## Item 7 — Ruling on the manifest-dishonesty boundary

**Acceptable for this lane's advisory posture. Direct ruling: yes, acceptable.**

The D.2 fix removed **silent omission** — a caller that declined to declare any
history at all, requiring no declaration and leaving no durable artifact. Naming a
manifest that records no history is a **visible, attributable lie**: the file path
is printed with `CB-GATE=passed` (line 1741), and the named file is durable
evidence an auditor can re-examine after the fact. The cost model moves from "edit
nothing" to "name a file whose contents are now on record."

To require the gate to verify the named manifest *carries this deliverable's
specific review history* would need (a) a deliverable-to-manifest binding that does
not exist in this architecture — the manifest is just a YAML file named by the
caller, and the wrapper has no registry mapping deliverables to manifests — and (b)
would block legitimate first dispatches of a new phase or round, which by
definition have no pre-existing history and are therefore trivially within budget.
The gate already corrects the meaningful failure mode: a caller that silently
declines the bound entirely. The manifest-honesty boundary is the same one both
seats conceded at B.1 and D.2, explicitly recorded as `no-tamper-evidence-over-
review_rounds` under `pre_certification_gating_items` with the note that under a
strict-P3 certifying gate it **is** a blocker. For `strict_p3_claim: false,
certification HELD`: acceptable.

## Item 8 — Two-phase batch-id binding + untouched receipt guard: VERIFIED

`scripts/verify-dispatch-wave.sh:105-137`. The follow-up specification now binds
the batch id in two phases: (i) each seat writes a normalized intent digest in its
own worktree **with no batch id** — digested fields are deliverable, phase, round,
role, family, prompt hash, plus **target-commit sha, worktree/adopter-root identity,
and the digest's own generation timestamp** (freshness); (ii) the parent allocates
the shared batch id and passes it as `--dispatch-batch-id`; (iii) each child
acknowledges and attests it into its receipt. Codex's §3 ambiguity (step i
digested a "declared batch id" while step iii assigned it) is resolved: the seat
digest carries none. Steps i-iv remain UNIMPLEMENTED (line 135), labeled as
requirements, not shipped behavior.

The three-branch receipt-binding guard in `verify-dispatch-wave.sh` is untouched:
branch 1 (lines 532-538, declared child has no matching receipt), branch 2 (lines
539-545, receipt is not a declared child), branch 3 (lines 557-566, timing
mismatch). The new mandatory-manifest gate is a single branch in a **different
file** (`dispatch-family-review.sh`); it cannot mask any reconciliation check in
`verify-dispatch-wave.sh`.

## Remaining findings

No P1. No P2. The disclosed residuals — no tamper-evidence over `review_rounds`,
no signed/anchored time source, unsigned free-form override attribution, parent
window wider than reality — are the same ones both seats accepted at B.1/D.2 under
this lane's advisory posture (`strict_p3_claim: false`, certification HELD). They
are honestly recorded in both the verifier headers and `pre_certification_gating_items`.

## Severity self-assessment — D.2 P2 call was too lenient

At D.2 I rated the ungated `CB-GATE=not-enforced` default an acceptable P2 residual,
reasoning that "the real dispatch path supplies `--manifest`." That reasoning was
the argument *for* making the manifest mandatory, not for tolerating the opt-in
default. A bound a caller can silently decline is not a bound; the lane's **own**
#246 wrapper fixture reproduced the bypass; and #228/#246 govern every later
certification wave, so an opt-in control structurally weakens all of them. Codex's
P1 was the correct severity and the meta-orchestrator was right to require the fix.
I concede plainly: my D.2 call was too lenient. The D.5 correction closes that gap
properly — fail-closed, non-vacuous, with no third door.

## Verdict
Concur
