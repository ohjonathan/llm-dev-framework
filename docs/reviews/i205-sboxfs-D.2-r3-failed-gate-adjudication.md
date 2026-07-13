---
id: i205-sboxfs-D.2-r3-failed-gate-adjudication
deliverable_id: i205-sboxfs
phase: D.2
role: meta-consolidator
family: claude
status: completed
---

# D.2 Round 3 — Failed Gate Adjudication (immutable)

**D.2 Round 3 EXECUTED and FAILED its gate.** `require-complete` exits **1** — **2 completed, 1
pending/failed** (GLM). Of the two completed seats, **one is countable** (Codex) and **one is
non-countable** (Gemini, evidence-cap violation). **The board did not reach three countable seats.**

**This is NOT D.3.** No canonical verdict, no consolidation, and no fix authority is issued here.
**This is NOT D.4**: the kickoff keeps D.4 closed until a **completed board and a D.3 consolidation**
exist, and neither does. **Phase C product code is NOT re-opened by this document** — no wrapper
evidence, product file, manifest, tracker, or kickoff byte is modified.

**But this round produced real, commit-scoped findings for the first time**, and they are recorded
below as **accepted control-plane facts** — see *Accepted Codex blockers*.

## Provenance

| | |
|---|---|
| Frozen product target (unchanged since Round 1) | `2d7442b572525dc001542482ef4d0658b5480a2e` |
| Round-3 packet commit | `d888bcd2` |
| Wrapper wave evidence commit | `d42360bc` |
| Codex host-pin record | `docs/reviews/i205-sboxfs-D.2-r3-codex-host-pins.md` (routing evidence only; not a verdict, not a counted review) |
| Batch (wrapper-owned, auto) | `auto-i205-sboxfs-D.2-round-3` |
| Concurrent wave start | `2026-07-12T22:50:37Z` |

## Mechanical outcome — FAILED

```
verify-family-dispatch --require-complete (D.2 R3 pair) → EXIT 1
  Result: (2 completed, 1 pending)
  PASS i205-sboxfs-d2-codex-adv:   codex/adversarial — artifact D.2-codex-adversarial.r3.md
  PASS i205-sboxfs-d2-gemini-peer: gemini/peer       — artifact D.2-gemini-peer.r3.md
  FAIL result-status: i205-sboxfs-d2-glm-align — result.status=failed
  verify-family-dispatch: FAILED — 1 violation(s) across 3 dispatches
```

**Receipts appended for Round 3: exactly 2** (Codex, Gemini). **D.2 receipts across all rounds: 4**
(R1 Codex, R2 GLM, R3 Gemini, R3 Codex). **Inventory total: 25 receipts.** **No Round-3 GLM receipt
exists, and none may be created.**

## Seat outcomes

| Seat | Family | Exit | Wrapper status | Artifact | Receipt | Verdict | Countable |
|---|---|---|---|---|---|---|---|
| adversarial | codex | 0 | completed | `D.2-codex-adversarial.r3.md` (`sha256:7d037af2…cc469`) | 1 | **Request changes** | **YES** |
| peer | gemini | 0 | completed | `D.2-gemini-peer.r3.md` (`sha256:f2861b78…beb66`) | 1 | Approve | **NO** — evidence-cap violation |
| alignment | glm | 0 | **failed** | **none** (`sha256:missing`) | none | — | **NO** |

**1 countable seat of 3. The gate does not open.**

### Codex (adversarial) — COUNTABLE, Request changes

**The route held.** The seat resolved to the signed `/Applications/ChatGPT.app/Contents/Resources/codex`
(`cli_version: codex-cli 0.144.0-alpha.4`), with its adjacent code-mode host; the operator's pre- and
post-wave host pins are recorded, **unchanged**, in
`docs/reviews/i205-sboxfs-D.2-r3-codex-host-pins.md`. Repository shell execution worked, and the
Round-2 provider safety refusal **did not recur**: the shortened source-inspection prompt with no
bespoke probes was accepted. The seat ran `22:50:38Z` → `23:01:06Z` (**10m28s**), exit 0,
`evidence_labels_used: ['direct-run']`, `evidence_cap_violations: 0`.

**Target binding is attested before and after execution.** Its §1 records that target `2d7442b` and
base `02436f5` both exist, that the base is an ancestor of the target, that the base-to-target
name-status diff contains **exactly the seven product paths**, and that target-to-HEAD and
target-to-working-tree comparisons were **quiet over those seven paths both before and after**
execution.

**It stayed inside its authority.** Only the authorized reads and checks were run; **no bespoke
signal, process, or permission probe** was synthesized, and **no prior-round content was read**. (The
capture does contain seven incidental string matches on Round-1/Round-2 filenames — they occur inside
the manifest's `allowed_paths` list and the kickoff's artifact list, which the seat was authorized to
read. **No Round-1 or Round-2 artifact was opened.**)

Its `docs/reviews/` copy `i205-sboxfs-D.2-codex-adversarial.r3.md` is **byte-identical** (`cmp` clean).

**Verdict: Request changes**, on two Blocking issues.

#### Accepted Codex blockers — INDEPENDENTLY VERIFIED at the frozen target

I re-derived both against `2d7442b5…` directly. **Both are real, unconditional, commit-scoped defects
in production control flow.** They are **accepted**.

**B1 — persistence occurs before the nonce acknowledgement is ever matched.**
`scripts/_lib/opencode_capture.py:667` reads `result.nonce_matched = bool(nonce)`. Production always
supplies a generated, non-empty nonce, so **this limb can never fail inside the helper**. The block
that follows (`opencode_capture.py:672-701`) then, under `if result.capture_stable and not
latch["signal"]`, seeks and reads both spools, closes them, binds the local class, and calls
`write_sanitized(…)` for **both** stdout and stderr before setting `persisted = True`. Only **after
the helper returns** does `scripts/dispatch-family-review.sh:2553-2579` compute `expected_ack`,
read `actual_ack` from the status file, and fail closed on a mismatch. **A mismatched or forged
acknowledgement is therefore detected only after capture-derived persistence has already happened**,
which contradicts the four-limb `capture-stable` definition at `docs/specs/i205-sboxfs-spec.md:395-400`
and the persist-only-after-`capture-stable` rule. As implemented, the nonce limb is
**non-discriminative inside the helper** — exactly the weakness the Round-2 GLM seat flagged as
"Minor" and this seat correctly escalates.

**B2 — a signal caught in the post-check / pre-first-write window still permits persistence.**
The handler latches at `opencode_capture.py:549-554`. The latch is checked **exactly once**, at
`opencode_capture.py:672`. Lines `674-701` then read both spools, decode, close them, classify, and
perform **two** `write_sanitized` calls — **without rechecking the latch**. A `HUP`/`INT`/`TERM`
caught anywhere in that reachable interval arrives **before the first persistence write** yet does
**not** prevent it, contradicting `docs/specs/i205-sboxfs-spec.md:423-424` ("A caught signal … before
the first persistence write ⇒ no capture-derived persistence").

**Both are unconditional control-flow facts, not timing speculation.** The seat correctly notes that
**no authorized runnable reproduction exists** — inducing a mismatched status channel or a precisely
timed signal would require the bespoke harness its prompt forbade — and rests each on commit-scoped
proof instead. **That is the right call, and it does not weaken the findings.** Its own Notes are
accurate: *"The authorized checks are green … but they do not falsify the two blocking state-order
defects."*

**Status of these blockers, stated exactly.** They are **accepted as real defects/watch items in the
control record**, so that no future round can quietly lose them. They are **NOT adjudicated findings
of a completed board**, they **do not open D.4**, and they **do not authorize any product edit now**:
the kickoff holds D.4 closed until a completed board and its D.3 consolidation exist. **Round 4 must
re-derive them FRESH from the frozen target**, with no carry-over of this text, this artifact, or this
adjudication into any Round-4 prompt or seat.

### Gemini (peer) — MECHANICALLY CLEAN, but NON-COUNTABLE

**Everything mechanical went right this time.** Exit 0, `status: completed`, `artifact_source:
raw_stdout`, **zero tool calls** (the AGY log records none — the Round-2 Bash/`verify-all` violation
did **not** recur), `evidence_labels_used: ['static-inspection']`, `evidence_cap_violations: 0`,
**F35-valid on the first byte** (the raw stdout opens directly with `---`; **no narration preamble**),
14 seconds wall clock, a receipt appended, and a **byte-identical** `docs/reviews/` copy
(`i205-sboxfs-D.2-gemini-peer.r3.md`, `cmp` clean). Round-1 and Round-2 content was not consulted.

**It is nonetheless non-countable, because it broke its hard static evidence cap.**

**The static packet supplies NO diagram.** The Round-3 Gemini prompt contains exactly one fenced
block, and that block is a quotation of Round-2's failed narration lines; there is **no mermaid
block and no diagram of any kind** in the packet. Yet the artifact's **§2 "Diagram-prose
cross-reference"** asserts:

> *"The flow diagram and corresponding descriptions align on the sequence of operations…"* and
> *"…the diagram **assumes** immediate transition to cleanup, skipping details on how detached
> descendants or non-empty roots are excluded from cleanup."*

**The seat invented a supplied diagram and then made claims about that diagram's assumptions.** Under
a hard `static-inspection` cap, a seat may reason **only** about the bytes it was given. Asserting the
content — and the *assumptions* — of an artifact that is not in the packet is a **cap violation**, and
it is the kind of fabrication that would silently launder into a canonical verdict if counted.

**Its other principal claims are also stated too strongly for the packet it held.** §3 asserts a
"split-brain risk … between the status channel and process-group signal checking" and root-pollution
/ residue risks **as facts**, without packet-proved anchors. Notably, the *underlying* status-channel
concern is **real** — Codex proves it from source as B1 — but Gemini could not have proved it from a
packet that contains no such code, and it did not label the claim hypothetical.

**Disposition:** the artifact, the receipt, and the byte-identical copy are **preserved as history,
unrepaired**. Its **Approve does not count**, and **no claim in it is adjudicated** — neither the
invented-diagram section nor the split-brain observation. **The prompt shares the blame**: it demanded
a "Diagram-prose cross-reference" section while supplying no diagram. That defect is fixed in the
Round-4 preconditions, not by reinterpreting this seat.

### GLM (alignment, attested) — FAILED, non-countable

`exit_code: 0` but `status: failed`, `artifact_sha256: sha256:missing`. **No artifact, no S6a sidecar,
no receipt.** Ran `22:50:40Z` → `22:53:06Z` (2m26s).

**Why the wrapper failed it.** The raw stdout opens with **3 lines of tool narration** totalling
**585 bytes / 583 characters** before the first `---`. F36's bounded preamble strip allows **at most
8 lines and 500 characters** (`verdict_shape.strip_bounded_leading_preamble`, `max_lines=8,
max_chars=500`); **583 > 500**, so the stream was **not verdict-shaped**, promotion was correctly refused, and no artifact was
written. **An `Approve` is embedded in that raw capture. It is NOT countable, it is NOT a verdict, and
it must NOT be extracted, promoted, or hand-copied into any artifact.**

**The recorded `local-cli-error` is a self-classification artifact, not a real fault.** The capture
contains the line

```
2d7442b5…:scripts/_lib/opencode_capture.py:73:STRONG_LOCAL_MARKERS = re.compile(r"(bun:sqlite|databasemigrations|localmigrations)")
```

— printed by the seat's **own `git grep`** of the frozen source. The generic classifier's strong-local
marker regex then matched **its own definition** in the seat's transcript. **OpenCode did not suffer a
local startup fault.** This is recorded metadata about a capture, preserved **exactly as produced**
and **not repaired**.

**Contract compliance — mixed, and disqualifying.**

- **Honored:** the **4 shell batches + 4 built-in reads** budget, and the **no-writes / no-Python**
  rule. The Round-2 `py_compile` bytecode-cache write did **not** recur.
- **Violated — the closed allowlist.** The seat ran commands its enumerated allowlist did not include:
  **`git diff --stat`** and **`git diff --name-only`**, plus shell constructs outside the permitted
  set — `echo`, a `for` loop, `$(…)` command substitution, and the **forbidden redirection**
  `2>/dev/null` — all inside batched `{ … }` blocks.
- **Violated — false frontmatter provenance.** Its frontmatter declares
  `reference_documents_consulted: [… kickoff …, manifests/i205-sboxfs.yaml, …]`, while its **own §10
  Notes admits the opposite**: *"the manifest was confirmed unchanged via base-to-target name-status
  (not in the seven-path delta) and **not separately line-read**; the kickoff **was not separately
  opened** within the read budget."* **A seat that misdeclares which governing documents it read
  cannot supply countable alignment evidence**, independent of the F36 failure.

## What was NOT done — and may not be done

- **No provider-limited fallback** was invoked, authorized, or claimed; `fallback_models` is `[]` on
  every Round-3 row.
- **No sequential caveat, no in-wave retry of any seat, and no cross-round stitching.** Nothing from
  Round 1 or Round 2 carried into Round 3, and nothing from Round 3 may be carried into Round 4.
- **No hand repair.** No artifact, row, receipt, capture, or label was edited, normalized, relabeled,
  or fabricated. The GLM `local-cli-error` metadata stays; the missing GLM artifact stays missing; the
  embedded GLM `Approve` stays unextracted; the Gemini Approve stays recorded and uncounted.
- **No D.3 and no D.4.** D.3 consolidates a completed board; D.4 fixes findings adjudicated **by** a
  completed board and its D.3. **Neither exists.** The two accepted Codex blockers are held in this
  control record and **must be re-derived fresh in Round 4**.

## Result / receipt divergence — expected, not repaired

The Round-3 result carries **3 rows** (2 completed, 1 failed); the inventory carries **exactly 2
Round-3 D.2 receipts**. This is **correct wrapper behavior** — receipts are appended only for a
completed, verdict-shaped dispatch — and it is preserved exactly as produced. It is not a defect and
must not be "reconciled".

## Decision

- **D.2 Round 3 FAILED its gate and is preserved FAILED and NON-CERTIFYING.** Its intent, seeded
  result, prompts, captures, the two emitted artifacts, the two receipts, the host-pin record, and the
  two byte-identical `docs/reviews` copies are **immutable evidence**. **One countable seat is not a
  board.**
- **The remedy is a full, fresh, three-seat D.2 Round 4** against the **same frozen product target**
  `2d7442b572525dc001542482ef4d0658b5480a2e`, round-suffixed, in one fresh concurrent wave, with **no
  provider-limited fallback**.
- **Round-4 preconditions, each traceable to a Round-3 outcome:**
  1. **Codex (adversarial) — keep what worked.** Reuse the **same signed CLI/host route** and the
     **same successful Round-3 prompt shape** (source inspection plus the existing focused checks, no
     bespoke signal/process/permission probes). The prompt must **exclude all prior-round evidence** —
     including this adjudication and the two blockers named above — and require the seat to
     **re-derive its findings fresh** from the frozen target.
  2. **Gemini (peer) — fix the packet, not the seat.** Reuse the Round-3 prompt (which produced clean,
     tool-free, F35-valid output on the first byte), but **state explicitly that NO diagram is
     supplied**: the diagram section must **say so** and confine itself to a **cross-reference of the
     textual flow** in the packet. Every static concern must be **labelled hypothetical unless proved
     from packet bytes**. No claim about material absent from the packet may be asserted as fact.
  3. **GLM (alignment) — switch to `static-inspection` with ZERO tools.** Supply a **complete, concise
     packet** and require a **tool-free, one-pass, frontmatter-first** answer modelled on the
     successful **B.1 Round-8 form**. This removes, at the source, every Round-3 GLM failure mode:
     narration preamble, command drift outside the allowlist, false reference-document claims, and
     transcript self-classification. **The attested Neuralwatt route and its S6a attestation are
     retained.** **This is an evidence-cap change, not a provider substitution and not a fallback** —
     the family, the route, and the attestation profile are unchanged.
  4. **All three prompts** must exclude Rounds 1–3 entirely and continue to **forbid bare downgrade
     label prose**.
- **This adjudication prepares no Round-4 packet, no prompts, and no dispatch.** Round 4 requires its
  own authorization.
- **Overall strict-P3 and final certification remain PENDING** a completed, unanimous D.2, then D.3,
  D.5, the post-board falsification adjudication, and D.6. **Three failed D.2 rounds certify nothing.**

## Verdict

Failed gate — D.2 Round 3 is incomplete (2 completed / 1 failed) with **only 1 countable seat**:
Codex is countable and returns **Request changes** on two blockers that I independently verified as
real, unconditional, commit-scoped defects (persistence before the nonce limb is ever matched; a
signal window that permits persistence); Gemini is non-countable for inventing a diagram the static
packet never supplied; GLM produced no artifact, no receipt, and no S6a. A full fresh three-seat
Round 4 against the unchanged frozen target is required; no D.3, no D.4, and no provider-limited
fallback.
