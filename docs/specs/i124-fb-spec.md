---
id: i124-fb-spec
type: spec
status: active
source: claude
created: 2026-07-21
---

# i124-fb — per-seat provider/route state timeline for a substrate that dies/recovers mid-lifecycle

## Context

Issue [#124](https://github.com/ohjonathan/llm-dev-framework/issues/124)
("Provider-limited-fallback when a substrate dies or recovers mid-lifecycle") is
`V2-I124` and Move 6 slice 4 of 7. It documents two real incidents:

1. A `gemini-AGY` seat completed D.5 rounds 1–5 and then timed out three
   consecutive times (r6/r7/r8) — a substrate that **died** mid-lifecycle, where
   the restored last-good artifact and receipt round-numbering "needed manual
   care."
2. A `gemini` adversarial seat went provider-limited at B.1 + D.2 and then
   **recovered** to a real concur at D.5 (and again later) — a seat can flip
   **blocked → recovered → blocked → recovered** within one slice, so the
   bookkeeping must track provider state **per-round, per-seat**, never as a
   single slice-wide flag.

RP-3 already shipped the dispatch-attempt state machine and the frozen S2
certifying-fallback semantics
(`docs/v2/specs/v2-wave3-dispatch-failure-policy-and-certifying-fallback-spec.md`),
building on `docs/specs/v1.8-provider-limited-fallback-spec.md`. What remained
for #124 is the **operator recipe plus the mechanical, deterministic derivation
of provider/route state per phase / round / seat** from the immutable records —
so the closure is derived, not hand-assembled. A docs-only recipe is
insufficient; this slice adds the mechanical bookkeeping.

The slice is **observational only**. It never writes, normalizes, or mutates a
source file, and it changes nothing about dispatch execution, timeout behavior,
scheduling authority, lifecycle decisions, certification, trust, evidence,
receipts, run-state, or route resolution. It is **not** a route selector, **not**
a certification adjudicator, and **not** a new source of authority.

## Lifecycle classification (recorded here — no legal manifest field exists)

- **Board tier = Board C** (required; not waived, and **not** reclassified as a
  light slice). Strict-P3 certification is **HELD**; none is claimed.
- **External review rounds consumed: 2 of 3** (1 remained at merge). Two
  maintainer-authorized **advisory, provider-limited** B.1 reviews ran (round 1 vs
  `41b7d76`, round 2 = maintainer-approved limited 2-family vs `07a0a40`):
  **codex/peer completed both** (advisory findings, all addressed); **gemini/AGY and
  glm/NeuralWatt were route-blocked** (timing out — the substrate-death case #124
  documents) both rounds, so strict-P3 (≥3 route-ready non-author families) was
  **not reached**. See `docs/reviews/i124-fb-B.1-advisory-verdict.md` and
  `review-board/i124-fb/advisory/`. Hard review-round ceiling = **3**; a Round 4
  is never created.
- The manifest `model_assignments` board is the **real Board-C composition** for
  this slice (it also satisfies `verify-p3.sh`, which unconditionally requires ≥3
  non-author families on B.1/D.2/D.5). Only the advisory B.1 above has run; **no
  strict-P3 board has completed**. The local self-review + deterministic fixture +
  the advisory review are **interim/advisory evidence only**; they do **not**
  substitute for a completed strict-P3 Board C and manufacture no lifecycle
  receipt or certification.

## Operator recipe — substrate died / recovered mid-lifecycle

This is the practical recipe #124 asks for. It is a reading of the immutable
records, not a new control surface.

1. **Derive the picture.** Run
   `scripts/llm-dev provider-fallback-state --root review-board [--head <HEAD-sha>]`.
   It emits, per seat, the ordered transition history and the mechanical facts
   below. Pass `--head` (the commit currently under review) so last-good coverage
   is evaluated; omit it and coverage is reported `unknown` (never assumed).
2. **A seat died (repeated failures / timeouts).** The seat's `observations`
   show `available` runs followed by `failed`/`wedged` entries;
   `consecutive_failures_trailing` is the mechanical count (the "N timeouts"),
   with each failure's `failure_class` (e.g. `timeout`). The seat's `last_good`
   is preserved as the most recent successful attempt's artifact path + hash and
   is marked **`covers_head: does-not-cover-head`** whenever its reviewed target
   differs from `--head` (or `unknown` when no reviewed target / no `--head` is
   available). A last-good artifact is **advisory historical material only and is
   never current certification evidence** — it does not cover current `HEAD`
   unless `covers_head` is `target-matches-head`, and even then it remains
   advisory.
3. **A seat recovered.** A later success for the exact seat/route is a **new
   observation** (a new immutable `capture_id`) and shows as `recovered`. It never
   rewrites the prior failure, its artifact, its receipt, or its route
   resolution; every retry/substitution is preserved as its own immutable
   attempt. A seat can flip `blocked → recovered → blocked → recovered`; the
   report shows the full ordered `transitions` list.
4. **Blocked vs observed-failures.** A seat is reported `blockage: declared` only
   when a governing record explicitly declares the block
   (`provider_limited_fallback: true`, `blockage_declared: true`, or
   `fallback_evidence_mode: provider_limited_fallback` on the trailing
   observation). Otherwise it is `observed-failures` (with the count) or `none` —
   the report invents **no** universal consecutive-failure threshold.
5. **If a certifying seat must cross a family/provider/trust/board boundary to
   continue, HALT — do not let this report pick a route.** Follow the frozen S2
   §4.4 flow (below). This report only *shows* the state; it never selects a
   replacement or retains certification.

Round-numbering is mechanical: each attempt is an immutable `capture_id` with an
integer `round`; retries mint new attempts (and, in the run-state substrate, new
`route_resolution` lineage), and the ordered timeline is derived from
`(phase, round, started_at, capture_id)` plus any `superseded_by_capture_id` /
`supersedes_capture_ids` chain.

## Command surface

```
scripts/llm-dev provider-fallback-state [--root <path>] [--head <sha>] [--format table|json]
```

- Default `--root` is the repository's `review-board/`.
- Recursively reads canonical `*-dispatch-result.yaml` files (and the
  round-suffixed `*-dispatch-result.rN.yaml` variant) under the selected root.
- `--head <sha>` is the current target/HEAD used to evaluate last-good coverage.
  Absent → coverage is reported `unknown` and is never claimed. The Python core
  performs **no** git or wall-clock reads; the current target is an explicit,
  operator-supplied input, so identical inputs produce identical output.
- Default format is a concise human-readable table; `--format json` emits a
  stable, versioned envelope.
- The command is read-only: it never creates, updates, or normalizes any source
  file, and emits no generated-at timestamp or other nondeterministic output.
  Discovered paths, seats, observations, and diagnostics are all sorted.

### Exit codes

| Code | Meaning |
|---|---|
| `0`  | success (including a stable, valid no-data report) |
| `2`  | PyYAML unavailable (honest skip; matches `scripts/dispatch-telemetry.py`) |
| `64` | invalid arguments / usage error (`EX_USAGE`) |
| `65` | malformed / contradictory / ambiguous / duplicate input → **fail closed** (`EX_DATAERR`); nothing is written to stdout |

Fail-closed is the **default**, not gated behind a flag: #124 requires
trustworthy mechanical bookkeeping, so a malformed corpus yields a diagnostic on
stderr and **no** derived timeline rather than a partial one that could be
mistaken for authoritative.

## Input & identity rules

Each `results[]` row is an immutable attempt, identified by its `capture_id`. The
command must be **usable on the real default `review-board/` corpus**, which
contains legacy rows lacking `capture_id`/`round` and per-round snapshot files
that re-record one `capture_id`. It therefore distinguishes **incompleteness**
(handled gracefully) from **contradiction** (fail-closed).

**Handled gracefully** (explicit `unknown` + a diagnostic; the command stays
usable and exits 0):

- a missing/empty `capture_id` → a deterministic synthetic per-row identity
  `<relative-path>#<index>` (unique, so never a duplicate; not deduplicated);
- a missing `round` → `unknown` round (ordered after known rounds);
- a missing/timezone-naive/malformed (non-reversed) `started_at`/`ended_at` →
  `unknown` timing;
- a missing/empty `status`, or a present-but-non-integer `exit_code` →
  `unknown` outcome;
- a phase with zero canonical tokens → the explicit bucket `unknown`.

**Fail closed** (exit 65, diagnostic to stderr, **nothing** written to stdout):

- a file that cannot be parsed, or has no top-level `results[]` list, or a row
  that is not a mapping;
- a **present-but-non-integer `round`** (a malformed keying value);
- a **reversed** timestamp (`ended_at` precedes `started_at`);
- an **ambiguous phase**: ≥2 distinct canonical phase tokens
  (`B.1`/`B.2`/`B.3`/`D.1`..`D.6`) in the source path with no explicit `phase`;
- a **conflicting duplicate**: two rows sharing one `capture_id` whose signature
  differs (see below). The diagnostic cites source locations only, never the raw
  `capture_id`;
- **malformed supersession linkage** on any row: a present, non-null
  `superseded_by_capture_id` / `superseded_at` / `supersession_reason` that is not
  a string, or a `supersedes_capture_ids` that is not a list of non-empty strings
  (validated at parse time — never silently dropped, and a string is never
  mis-iterated into characters). An explicit `null` means "no linkage" and is
  fine;
- **non-monotonic supersession linkage**: rows sharing one `capture_id` that carry
  **competing** linkage — ≥2 distinct `superseded_by_capture_id` (competing
  successors), or divergent `superseded_at` / `supersession_reason` /
  `supersedes_capture_ids`;
- a **contradictory supersession** graph: a `superseded_by`/`supersedes` pointer
  to an unknown `capture_id`; a pair that disagree on their mutual `supersedes[]`
  membership; a superseding attempt that starts before the attempt it supersedes;
  or **any cycle** (self- or multi-node, e.g. `x→y→z→x`), detected over the whole
  older→newer supersession graph.

**Duplicate policy.** The real corpus stores per-round snapshot files in which one
immutable attempt legitimately gains supersession **linkage** (`superseded_by` /
`superseded_at` / `supersession_reason` / `supersedes_capture_ids`) as a later
round supersedes it. The conflict signature is therefore the **complete normalized
row MINUS exactly those four supersession-linkage fields** (plus the resolved
deliverable/phase/round/role/family/route dims) — **not** a hand-picked subset —
so a disagreement in **any** other field (e.g. `dispatch_id`, `artifact_path` /
`artifact_sha256`, reviewed target, blockage state, provider/route, `status`)
between two rows sharing a `capture_id` is a **conflict** and fails closed.
Duplicates whose only divergence is the permitted linkage **collapse** to the
single richest (terminal-linkage) representative with a
`duplicate_identity_collapsed` diagnostic — but only after the linkage is
validated **monotonic** (a single terminal successor id; consistent
`superseded_at` / reason / `supersedes[]`); competing/non-monotonic linkage fails
closed.

## Seat & state derivation

- **Seat** = `(deliverable, role, family, route-identity)`, where route-identity
  is `(execution_provider, execution_cli, serving_provider, wire_protocol,
  model_id)` using only the fields present in the source (absent → `unknown`,
  never inferred). `evidence_trust_tier` is **derived, not an identity axis**, so
  it is deliberately excluded from the seat key (it is surfaced per observation as
  an advisory attribute). **Deliverable/lifecycle identity** comes from an
  explicit `deliverable_id` else the source path (a subdirectory groups a
  deliverable; a flat file's deliverable is its filename minus the phase token and
  `-dispatch-result[.rN]` suffix), so records from **different deliverables never
  merge**. `model_id` (falling back to `resolved_model`) is part of identity so
  **distinct connectors/models never collapse into one seat** and a success on one
  model/CLI never falsely marks another recovered. The seat is the unit that flips
  across phases/rounds; two seats sharing a family/provider but differing by
  deliverable, role, CLI, or model are **distinct** and isolated.
- **Observation** = one immutable attempt (`capture_id`) at a `(phase, round)`.
  Observations within a seat are ordered by
  `(canonical-phase-index, phase, round, started_at, capture_id)`.
- **Per-observation `outcome`** (preserving the #122 invariant): `wedged` only
  when `timed_out: true` is explicit; else `succeeded` when `status: completed`
  and `exit_code` is absent or `0`; else `failed`.
- **Per-observation `transition_state`**: `available` (first success of the
  seat), `recovered` (a success after a prior failure/block), `blocked` (a
  failure whose record explicitly declares a block), else `failed`/`wedged`.
- **`consecutive_failures_trailing`**: the mechanical length of the trailing run
  of non-successful observations. No threshold is applied.
- **`blockage`**: `declared` (an explicit block on a trailing failure),
  `observed-failures` (trailing failures, no explicit block), or `none`. This is
  **per-seat**; there is deliberately **no** provider-wide or slice-wide
  availability boolean anywhere in the envelope.
- **`last_good`**: the seat's most recent successful observation, recorded as its
  `artifact_path` + `artifact_sha256`, `covered_target` (from a record
  `reviewed_target_sha` / `review_target_sha` / `target_sha` / `head_sha`, else
  `unknown`), and `covers_head` (`does-not-cover-head` when it differs from
  `--head`, `unknown` when either is unknown, `target-matches-head` only on an
  exact match — still advisory, never certification).

## Determinism

- No generated-at timestamp; `--head` is the only external input and is explicit.
- Discovery is sorted by path; seats, observations, and diagnostics are sorted;
  JSON is emitted with `sort_keys=True`. Two runs over unchanged inputs are
  byte-identical, and reordering input rows/files does not change the derived
  content (only the per-observation `source` location changes).

## Read-only / immutability

The command opens source files for reading only and writes nothing. The fixture
proves every source file is byte-for-byte unchanged after all runs. It surfaces
non-secret identities (phase/round/role/family/route, `capture_id`,
`dispatch_id`, `artifact_path`/`artifact_sha256`, `failure_class`,
`fallback_reason`); it never echoes credentials, environment variables, endpoint
hashes, prompt/argv content, or whole source rows.

## Certifying-fallback rule (frozen S2 — referenced, not reimplemented)

This slice does **not** weaken the frozen S2 rule and does not implement it. A
certifying fallback that crosses a family/provider/trust-tier or board-composition
boundary **halts first**; release requires a prior operator-owned
`operator_decision` (recorded before the replacement `attempt_started` on the
same `dispatch_id` spine), a re-issued board plan naming what will actually run,
and trust **re-derived from the replacement attempt's own lineage** via
`scripts/_lib/route_trust.py`. Visibility of a fallback in `run_event_log` alone
never retains certification; banked receipts remain immutable; no silent fallback
or orchestrator-owned cross-family pin is permitted. This report may *explain or
validate* that flow but is never a route selector or certification adjudicator.

## Terminology reconciliation

The roadmap's #124 vocabulary ("last-good / not-covering-HEAD", "per
phase/round/seat", "forbid a slice-wide boolean") is not used verbatim by the
frozen S2 spec, which speaks only in `run_event_log` events on the
`run_id ⊃ dispatch_id ⊃ attempt_id ⊃ route_resolution_id` spine. This slice maps
those terms onto the immutable review-board records mechanically: an *observation*
is one attempt (`capture_id`); a *seat* is `(role, family, route)`; *recovery* is
a later success for the seat (a new attempt), never a rewrite; and *last-good not
covering HEAD* is the `covered_target != --head` verdict. It stays compatible with
the Move-5 LCP amendment without implementing any LCP route-health registry,
lifecycle-wide fallback-candidate selection, quorum feasibility, or FSM/transition
authority.

## Machine-readable envelope

```
{
  "format_version": 1,
  "current_head": "<sha>" | null,
  "summary": { files_scanned, rows_seen, observations, deliverables, seats,
               succeeded, failed, wedged, unknown, seats_with_trailing_failures,
               seats_with_declared_blockage,
               seats_with_last_good_not_covering_head },      // NO availability boolean
  "seats": [ { seat_key{deliverable,role,family,execution_provider,execution_cli,
                        serving_provider,wire_protocol,model_id},
               observations[ { deliverable, phase, round, capture_id, dispatch_id,
                               outcome, transition_state, failure_class,
                               fallback_reason, evidence_trust_tier, started_at,
                               ended_at, artifact_path, artifact_sha256, source,
                               supersedes, superseded_by, blockage_declared } ],
               transitions[], consecutive_failures_trailing, blockage,
               last_good{ capture_id, deliverable, phase, round, artifact_path,
                          artifact_sha256, covered_target, covers_head,
                          advisory_note } | null } ],
  "diagnostics": [ { code, message } ]                        // sorted; no raw rows/secrets
}
```

## Verification

Local, deterministic, network-free:
`examples/i124-fb-provider-fallback-state-fixture.py` (**74 assertions**) drives
the real `scripts/llm-dev provider-fallback-state` entrypoint over synthetic
inputs and proves the kickoff's 13 required behaviors, the maintainer PR-review
(R1) hardening (usability on the **real default `review-board/` corpus**;
deliverable-scoped grouping / cross-deliverable non-merge; route identity incl.
`execution_cli` + `model_id`; graceful missing `capture_id`/`round`; multi-node
supersession-cycle fail-closed; identical-vs-conflicting duplicate handling), and
three production-mutation controls (collapsed seat grouping; forced HEAD-coverage;
disabled identity-conflict fail-closed), so it cannot pass vacuously. It is
registered exactly once via the EH-12 table-driven runner in
`scripts/verify-all.sh` (mirrored in `examples/eh12-runner-order-fixture.sh`). See
`docs/logs/2026-07-21_i124-fb-implementation.md` for the full run log.

## Frozen / out of scope

`scripts/dispatch-family-review.sh`, `scripts/verify-family-dispatch.sh`,
`scripts/verify-lifecycle.sh`, `scripts/verify-p3.sh`, `scripts/dispatch-telemetry.py`,
the run-state/route-resolution libraries (`scripts/_lib/route_*.py`,
`scripts/_lib/run_state_store.py`), and the receipt/run-state/route schemas
(`manifest/run-state.schema.yaml`, `manifest/run-state.ddl.sql`,
`manifest/route-profile.schema.yaml`, `manifest/deliverable-manifest.schema.yaml`,
`manifest/lifecycle-receipt-inventory.schema.yaml`) remain byte-identical. This
slice does not add any `run_event_log` event type or run-state field, does not
touch any v1.8 schema/verifier/fixture (v1.8 is consume-only), does not implement
the amended Move-5 LCP contract (route-health registry, lifecycle-wide
fallback-candidate selection, whole-lifecycle quorum, LCP/FSM transition
authority), does not add a new route-selection or certification engine, does not
add timeout/process-kill behavior, telemetry, receipt capture/truncation
(`i129-capture`), prompt-mode work (`i87-lean`), or raw-SQLite lint / EH-15-C
(`i125-eh15c`). No issue closure, merge, tag, or release. `i129-capture` and all
later Move-6 slices remain unstarted.
