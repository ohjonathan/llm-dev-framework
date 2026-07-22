You are an external ADVERSARIAL reviewer on a Board-C review of ohjonathan/llm-dev-framework at FROZEN target commit 07a0a40616aa1ada1183633a73202124254d0b4a.

IMPORTANT: This is a maintainer-approved LIMITED, PROVIDER-LIMITED review (v1.8 mode), NOT strict-P3 certification: the third certifying family (gemini via AGY) is unavailable, so only codex + glm review. Your review is advisory and does NOT certify anything. Do not claim certification.

CHANGE UNDER REVIEW: slice i124-fb (GitHub #124) adds a read-only, deterministic, ADVISORY operator command `scripts/llm-dev provider-fallback-state` that derives, from immutable `*-dispatch-result.yaml` records, a per-(deliverable,phase,round,seat) provider/route state timeline for a substrate that dies/recovers mid-lifecycle. This target (07a0a40) already incorporates fixes for a prior review round (deliverable derivation strips the phase token anywhere; competing-successor + supersession-cycle fail-closed; content-addressed synthetic identity for id-less rows; type-tagged conflict signature; malformed/empty supersession-linkage fail-closed; invalid-UTF-8 fail-closed). Requirements: observational/read-only only (never a route selector or certification adjudicator); NEVER emit a provider-wide/slice-wide availability boolean; fail-closed (exit 65, nothing written) on malformed/contradictory/ambiguous/duplicate input; last-good artifacts marked NOT covering HEAD and never certification; deterministic; preserve seat isolation + immutable attempts; touch no frozen surface.

Report CONCISELY and SPECIFICALLY. Each finding: severity (blocker/major/minor/nit), file:location, concrete failing input -> wrong output. If nothing material, say so. Cover: (1) correctness (parsing, dedup/conflict signature, supersession cycle/monotonic/competing-successor, ordering/determinism, last-good/HEAD coverage, deliverable derivation); (2) fail-closed completeness; (3) scope/safety (hidden write, availability boolean, certification/trust claim, route selection, frozen-surface change); (4) faithfulness to #124 + overreach. Confirm whether the listed prior-round fixes are correct.

ADVERSARIAL LENS: try hard to BREAK it — find inputs producing wrong/misleading state, silent collapses, non-determinism, or scope violations; assume a bug exists

================ SPEC: docs/specs/i124-fb-spec.md ================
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
- **External review rounds consumed: 1 of 3.** A maintainer-authorized **advisory,
  provider-limited** B.1 review ran against the frozen target: **codex/peer
  completed** (advisory findings, all addressed); **gemini/AGY and glm/NeuralWatt
  were route-blocked** (timing out — the substrate-death case #124 documents), so
  strict-P3 (≥3 route-ready non-author families) was **not reached**. See
  `docs/reviews/i124-fb-B.1-advisory-verdict.md` and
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
`examples/i124-fb-provider-fallback-state-fixture.py` (**63 assertions**) drives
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

================ IMPLEMENTATION: scripts/provider-fallback-state.py ================
#!/usr/bin/env python3
"""Advisory, read-only per-seat provider/route state timeline (V2-I124 / #124).

Derives — DETERMINISTICALLY and mechanically — the provider/route state of each
review-board *seat* across lifecycle phases, rounds, and immutable attempts, from
the canonical immutable ``*-dispatch-result.yaml`` records under a root (default
the repository's ``review-board/``). It is the "substrate died/recovered
mid-lifecycle" bookkeeping residual of issue #124: RP-3 already shipped the
dispatch-attempt state machine and the frozen S2 certifying-fallback semantics;
this command only *observes* the records and reports what happened per seat.

It is OBSERVATIONAL ONLY. It never writes, normalizes, or mutates any source
file, and it changes nothing about dispatch execution, timeout behavior,
scheduling authority, lifecycle decisions, certification, trust, evidence,
receipts, run-state, or route resolution. It is NOT a route selector, NOT a
certification adjudicator, and NOT a new source of authority. A last-good
artifact it surfaces is advisory historical material only and is NEVER current
certification evidence.

Key guarantees (see docs/specs/i124-fb-spec.md):
  * State is keyed per (deliverable, phase, round, seat, immutable attempt). A
    seat is (deliverable, role, family, route-identity), where route-identity is
    (execution_provider, execution_cli, serving_provider, wire_protocol,
    model_id) using only fields present in the source. Records from DIFFERENT
    deliverables never merge, and distinct connectors/models never collapse into
    one seat.
  * It NEVER emits a provider-wide or slice-wide availability boolean.
  * Seat isolation: a success on one seat never marks another seat of the same
    family/provider recovered; a failure never marks a whole provider down.
  * Recovery is a NEW observation (new attempt) for the exact seat; it never
    rewrites a prior failure, artifact, receipt, or route resolution. Every retry
    is preserved as its own immutable attempt.
  * A last-good artifact records its path/hash + reviewed target when the record
    carries one, and is marked NOT covering current HEAD whenever the reviewed
    target differs from --head or is unknown. It never counts as certification.
  * Consecutive-failure evidence is counted mechanically with NO invented
    threshold; "blocked" is only declared when a record explicitly declares it.

Robustness vs. fail-closed:
  * MISSING fields on a legacy row (no capture_id, round, timestamp, or status)
    are handled gracefully with explicit ``unknown`` values + a diagnostic (and a
    deterministic synthetic identity for a missing capture_id), so the command is
    usable on the real default corpus.
  * CONTRADICTORY / malformed / ambiguous / conflicting-duplicate data fails
    CLOSED: it writes NO derived timeline to stdout, emits a diagnostic to
    stderr, and exits 65 (mechanical bookkeeping must be trustworthy). Byte-
    identical duplicate ``capture_id`` rows (e.g. round-progression mirror files)
    collapse to one with a diagnostic; only a CONFLICTING duplicate (same
    capture_id, differing content/dimensions) fails closed.

Determinism: no generated-at timestamp; --head is the only external input and is
explicit. Discovered paths, seats, observations, and diagnostics are all sorted;
JSON is emitted with ``sort_keys=True`` so two runs over unchanged inputs are
byte-identical, independent of input-file/row enumeration order.

Exit codes:
  0   success (including a stable, valid no-data report)
  2   PyYAML unavailable (honest skip; matches scripts/dispatch-telemetry.py)
  64  invalid arguments / usage error (EX_USAGE)
  65  contradictory/malformed/ambiguous/conflicting-duplicate input -> fail
      closed (EX_DATAERR); nothing is written to stdout
"""

from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import re
import sys
from pathlib import Path
from typing import Any

try:
    import yaml
except ImportError:  # pragma: no cover - exercised by shell-level dependency checks.
    print("provider-fallback-state: PyYAML is required", file=sys.stderr)
    raise SystemExit(2)


# Stable output-envelope version. Bump only on an incompatible envelope change.
FORMAT_VERSION = 1

# Explicit label for a dimension that cannot be determined truthfully.
UNKNOWN = "unknown"

# Canonical dotted lifecycle-phase tokens (the dotted phase_id enum entries).
CANONICAL_PHASE_TOKENS = (
    "B.1",
    "B.2",
    "B.3",
    "D.1",
    "D.2",
    "D.3",
    "D.4",
    "D.5",
    "D.6",
)
CANONICAL_PHASE_SET = frozenset(CANONICAL_PHASE_TOKENS)
_PHASE_INDEX = {tok: i for i, tok in enumerate(CANONICAL_PHASE_TOKENS)}
PHASE_ID_ENUM = CANONICAL_PHASE_SET | {
    "-A.proposal",
    "-A.triage",
    "-A.validation",
    "0",
    "A",
    "C",
    "E",
}

# Bare uppercase-letter + dot + digits token, bounded so it does not fire inside
# version strings (`v1.3.0`) or round markers (`.r2`).
_PHASE_TOKEN_RE = re.compile(r"(?<![A-Za-z0-9])([A-D]\.[0-9]+)(?![0-9])")

# Route-identity fields that (with deliverable + role + family) form a seat key.
# Only fields actually present in the source contribute; absent -> UNKNOWN. NOTE:
# evidence_trust_tier is DERIVED, not an identity axis, and is deliberately NOT a
# route-identity field (it is surfaced per observation as an advisory attribute).
_ROUTE_FIELDS = (
    "execution_provider",
    "execution_cli",
    "serving_provider",
    "wire_protocol",
    "model_id",
)

# Supersession-linkage fields — the ONLY fields permitted to differ across two
# rows that share one capture_id. The same immutable attempt legitimately gains
# this linkage as a later round supersedes it, so per-round snapshot files
# re-record one capture_id with evolving linkage (collapsed to the richest
# representative, and validated monotonic). Every OTHER field is part of the
# immutable attempt content: the conflict signature is the COMPLETE normalized row
# MINUS these fields, so any disagreement in e.g. dispatch_id, artifact_path,
# reviewed target, blockage state, provider/route, or status is a CONFLICT (fail
# closed) rather than a silent collapse.
_LINKAGE_FIELDS = frozenset(
    {
        "superseded_by_capture_id",
        "superseded_at",
        "supersession_reason",
        "supersedes_capture_ids",
    }
)

# Optional row fields (checked in order) carrying an EXPLICIT reviewed-target
# commit for a last-good artifact. Absent -> covered target is `unknown`.
_TARGET_FIELDS = ("reviewed_target_sha", "review_target_sha", "target_sha", "head_sha")


class _Parser(argparse.ArgumentParser):
    """ArgumentParser whose usage errors exit 64 (EX_USAGE), not argparse's 2."""

    def error(self, message: str):  # type: ignore[override]
        self.print_usage(sys.stderr)
        print(f"provider-fallback-state: {message}", file=sys.stderr)
        raise SystemExit(64)


def fail(message: str) -> None:
    print(f"provider-fallback-state: {message}", file=sys.stderr)
    raise SystemExit(64)


class FailClosed(Exception):
    """Raised on contradictory/malformed/ambiguous/conflicting-duplicate input.
    The caller writes NOTHING to stdout and exits 65 after emitting diagnostics."""


def _nonempty_str(value) -> bool:
    return isinstance(value, str) and value.strip() != ""


def _valid_int(value) -> bool:
    """A genuine integer, EXCLUDING bool (Python's True/False are ints)."""
    return isinstance(value, int) and not isinstance(value, bool)


def _field_or_unknown(row: dict, key: str) -> str:
    value = row.get(key)
    return value.strip() if _nonempty_str(value) else UNKNOWN


# --------------------------------------------------------------------------
# Timestamp parsing (tz-aware only; naive/malformed/missing -> None).
# --------------------------------------------------------------------------
def _to_datetime(value: Any):
    if isinstance(value, dt.datetime):
        return value if value.tzinfo is not None else None
    if isinstance(value, str):
        text = value.strip()
        if not text:
            return None
        if text.endswith(("Z", "z")):
            text = text[:-1] + "+00:00"
        try:
            parsed = dt.datetime.fromisoformat(text)
        except ValueError:
            return None
        return parsed if parsed.tzinfo is not None else None
    return None


# --------------------------------------------------------------------------
# Dimension derivation.
# --------------------------------------------------------------------------
def _derive_phase(rel_path: str, row: dict):
    """(phase, ambiguous). Explicit valid row `phase`, else the single distinct
    canonical token in the relative path. Zero -> 'unknown'; >=2 distinct with no
    explicit field -> ambiguous (fail-closed upstream)."""
    explicit = row.get("phase")
    if isinstance(explicit, str) and explicit.strip() in PHASE_ID_ENUM:
        return explicit.strip(), False
    tokens = {m for m in _PHASE_TOKEN_RE.findall(rel_path) if m in CANONICAL_PHASE_SET}
    if len(tokens) == 1:
        return next(iter(tokens)), False
    if len(tokens) >= 2:
        return UNKNOWN, True
    return UNKNOWN, False


def _derive_deliverable(rel: str, phase: str, row: dict) -> str:
    """Deliverable/lifecycle identity so records from different deliverables never
    merge. Prefer an explicit `deliverable_id`; else derive from the source path:
    a subdirectory groups a deliverable; a flat file's deliverable is its filename
    with the trailing phase token + `-dispatch-result[.rN]` suffix removed."""
    explicit = row.get("deliverable_id")
    if _nonempty_str(explicit):
        return explicit.strip()
    parts = rel.split("/")
    if len(parts) > 1:
        return parts[0]
    stem = re.sub(r"-dispatch-result(\.r[0-9]+)?\.yaml$", "", parts[-1])
    if phase != UNKNOWN:
        # Remove the phase token wherever it appears as a bounded token — not only
        # as the final stem token — so a flat filename that carries family/role
        # AFTER the phase (e.g. `thing-B.1-gemini-dispatch-result.yaml`) still maps
        # to one cross-phase deliverable (`thing-gemini`), preserving #124's
        # cross-phase recovery view.
        stem = re.sub(r"(?<![A-Za-z0-9])" + re.escape(phase) + r"(?![0-9])", "", stem)
    stem = re.sub(r"[.\-]r[0-9]+$", "", stem)  # trailing round marker (-rN or .rN)
    stem = re.sub(r"[.\-]{2,}", "-", stem).strip("-.")
    return stem or UNKNOWN


def _derive_family(row: dict) -> str:
    for key in ("actual_executed_family", "family"):
        value = row.get(key)
        if _nonempty_str(value):
            return value.strip()
    return UNKNOWN


def _derive_model_id(row: dict) -> str:
    for key in ("model_id", "resolved_model", "model_used"):
        value = row.get(key)
        if _nonempty_str(value):
            return value.strip()
    return UNKNOWN


def _derive_route(row: dict) -> dict:
    return {
        "execution_provider": _field_or_unknown(row, "execution_provider"),
        "execution_cli": _field_or_unknown(row, "execution_cli"),
        "serving_provider": _field_or_unknown(row, "serving_provider"),
        "wire_protocol": _field_or_unknown(row, "wire_protocol"),
        "model_id": _derive_model_id(row),
    }


# Supersession-linkage parsing. A present-but-MALFORMED linkage value is a
# contradiction (fail closed), NOT silently dropped — otherwise a wrong-type
# superseded_by would be ignored and a string supersedes_capture_ids would be
# mis-iterated into characters. Absent or explicit-null is simply "no linkage".
def _linkage_scalar(row: dict, key: str):
    """Return (value_or_None, malformed). Present-and-non-null must be a string
    (empty/whitespace -> None); any non-string (bool/int/float/list/dict) is
    malformed."""
    if key not in row:
        return None, False
    value = row[key]
    if value is None:
        return None, False
    if isinstance(value, str):
        return (value.strip() or None), False
    return None, True


def _linkage_list(row: dict, key: str):
    """Return (list_of_ids, malformed). Present-and-non-null must be a list whose
    every element is a non-empty string; a non-list, or any non-string element, is
    malformed."""
    if key not in row:
        return [], False
    value = row[key]
    if value is None:
        return [], False
    if not isinstance(value, list):
        return [], True
    out = []
    for item in value:
        # Spec: a list of NON-EMPTY strings. A non-string OR an empty/whitespace
        # string element is malformed (never silently dropped).
        if isinstance(item, str) and item.strip():
            out.append(item.strip())
        else:
            return [], True
    return out, False


def _phase_sort_index(phase: str) -> int:
    return _PHASE_INDEX.get(phase, len(CANONICAL_PHASE_TOKENS))


def _seat_key(deliverable: str, role: str, family: str, route: dict) -> tuple:
    return (deliverable, role, family) + tuple(route[k] for k in _ROUTE_FIELDS)


def _seat_key_dict(deliverable: str, role: str, family: str, route: dict) -> dict:
    d = {"deliverable": deliverable, "role": role, "family": family}
    d.update(route)
    return d


def _content_signature(row: dict, dims: list) -> str:
    """Conflict signature = the COMPLETE normalized row MINUS the permitted
    supersession-linkage fields, plus the resolved dims. Two rows sharing one
    capture_id are byte-identical duplicates only if EVERY non-linkage field (and
    the resolved deliverable/phase/round/role/family/route dims) agrees; any other
    difference — dispatch_id, artifact_path/sha, reviewed target, blockage state,
    provider/route, status, … — is a CONFLICT."""
    content = {k: v for k, v in row.items() if k not in _LINKAGE_FIELDS}
    # Type-tagged fallback for non-JSON-native values (bytes, datetime, ...): a
    # bare str() would let distinct YAML values (e.g. `!!binary YWJj` vs the string
    # "b'abc'") collapse to one signature and be mis-collapsed as a duplicate.
    def _typed(o):
        return {"__pytype__": type(o).__name__, "repr": repr(o)}
    return json.dumps({"content": content, "dims": dims}, sort_keys=True, default=_typed)


def _blockage_declared(row: dict) -> bool:
    if row.get("provider_limited_fallback") is True:
        return True
    if row.get("blockage_declared") is True:
        return True
    if row.get("fallback_evidence_mode") == "provider_limited_fallback":
        return True
    return False


def _reviewed_target(row: dict):
    for key in _TARGET_FIELDS:
        value = row.get(key)
        if _nonempty_str(value):
            return value.strip()
    return None


# --------------------------------------------------------------------------
# Discovery + parsing.
# --------------------------------------------------------------------------
def _is_result_file(name: str) -> bool:
    return bool(re.search(r"-dispatch-result(\.r[0-9]+)?\.yaml$", name))


def discover(root: Path) -> list[Path]:
    return sorted(
        (p for p in root.rglob("*.yaml") if p.is_file() and _is_result_file(p.name)),
        key=lambda p: str(p),
    )


def _outcome(row: dict, diag) -> str:
    """Mechanical per-attempt outcome. Preserves the #122 invariant: a wedge is
    ONLY an explicit `timed_out: true`; a natural exit 124 is a failure. A missing
    status or a present-but-non-integer exit_code yields 'unknown' (graceful)."""
    if row.get("timed_out") is True:
        return "wedged"
    status = row.get("status")
    if not _nonempty_str(status):
        return "unknown"
    if "exit_code" in row and not _valid_int(row.get("exit_code")):
        return "unknown"
    exit_code = row.get("exit_code")
    if status.strip() == "completed" and (exit_code is None or exit_code == 0):
        return "succeeded"
    return "failed"


def build_report(root: Path, head: str | None) -> dict:
    diagnostics: list[dict] = []
    seen_codes: set = set()

    def diag(code: str, message: str) -> None:
        # Collapse repeated incompleteness codes to one stable diagnostic.
        if code in ("synthetic_identity", "missing_round", "unknown_timestamp",
                    "unknown_status", "malformed_exit_code", "unknown_phase") and code in seen_codes:
            return
        seen_codes.add(code)
        diagnostics.append({"code": code, "message": message})

    def fail_closed(code: str, message: str) -> "FailClosed":
        print(f"provider-fallback-state: [{code}] {message}", file=sys.stderr)
        return FailClosed()

    files = discover(root)
    files_scanned = len(files)
    rows_seen = 0

    # --- PASS 1: parse every row into an observation with a resolved identity. ---
    # identity -> {sigs:set, occ:[obs]}. Real capture_id is the identity; a row
    # lacking one gets a deterministic synthetic identity `<rel>#<index>` (always
    # unique, so it is never a duplicate/conflict).
    identities: dict[str, dict] = {}
    real_capture_ids: set = set()

    for path in files:
        rel = str(path.relative_to(root))
        try:
            doc = yaml.safe_load(path.read_text(encoding="utf-8"))
        except (OSError, UnicodeDecodeError, yaml.YAMLError):
            raise fail_closed("file_parse_error", f"{rel}: could not be read/parsed (unreadable, invalid UTF-8, or invalid YAML)")
        results = doc.get("results") if isinstance(doc, dict) else None
        if not isinstance(results, list):
            raise fail_closed("malformed_file", f"{rel}: no top-level results[] list")
        for index, row in enumerate(results):
            rows_seen += 1
            if not isinstance(row, dict):
                raise fail_closed("malformed_row", f"{rel}#{index}: row is not a mapping")

            # Phase (ambiguous -> fail closed).
            phase, ambiguous = _derive_phase(rel, row)
            if ambiguous:
                raise fail_closed("ambiguous_phase", f"{rel}#{index}: multiple canonical phase tokens in path; cannot key by phase")
            if phase == UNKNOWN:
                diag("unknown_phase", f"{rel}#{index}: no canonical phase token; bucketed as '{UNKNOWN}'")

            # Round: present-but-non-integer is malformed (fail closed); absent is
            # graceful unknown.
            round_ = row.get("round")
            if round_ is not None and not _valid_int(round_):
                raise fail_closed("malformed_round", f"{rel}#{index}: round present but not a genuine integer")
            if round_ is None:
                diag("missing_round", f"{rel}#{index}: missing round; ordered as '{UNKNOWN}' round")

            # Timestamps: reversed is contradictory (fail closed); missing/naive/
            # malformed is graceful unknown timing.
            start = _to_datetime(row.get("started_at"))
            end = _to_datetime(row.get("ended_at"))
            if start is not None and end is not None and (end - start).total_seconds() < 0:
                raise fail_closed("reversed_timestamp", f"{rel}#{index}: ended_at precedes started_at")
            if start is None:
                diag("unknown_timestamp", f"{rel}#{index}: missing/naive/malformed started_at; timing unknown")

            if not _nonempty_str(row.get("status")):
                diag("unknown_status", f"{rel}#{index}: missing/empty status; outcome unknown")
            if "exit_code" in row and not _valid_int(row.get("exit_code")):
                diag("malformed_exit_code", f"{rel}#{index}: exit_code present but not a genuine integer; outcome unknown")

            # Supersession-linkage fields: present-but-malformed => fail closed.
            superseded_by, bad = _linkage_scalar(row, "superseded_by_capture_id")
            if bad:
                raise fail_closed("malformed_linkage", f"{rel}#{index}: superseded_by_capture_id is present but not a string")
            superseded_at, bad = _linkage_scalar(row, "superseded_at")
            if bad:
                raise fail_closed("malformed_linkage", f"{rel}#{index}: superseded_at is present but not a string")
            supersession_reason, bad = _linkage_scalar(row, "supersession_reason")
            if bad:
                raise fail_closed("malformed_linkage", f"{rel}#{index}: supersession_reason is present but not a string")
            supersedes, bad = _linkage_list(row, "supersedes_capture_ids")
            if bad:
                raise fail_closed("malformed_linkage", f"{rel}#{index}: supersedes_capture_ids is present but not a list of strings")

            role = _field_or_unknown(row, "role")
            family = _derive_family(row)
            route = _derive_route(row)
            deliverable = _derive_deliverable(rel, phase, row)
            dims = [deliverable, phase, round_, role, family] + [route[k] for k in _ROUTE_FIELDS]
            sig = _content_signature(row, dims)

            capture_id = row.get("capture_id")
            if _nonempty_str(capture_id):
                identity = capture_id.strip()
                real_capture_ids.add(identity)
                out_capture_id = identity
            else:
                # Content-ADDRESSED synthetic identity: derived from the content
                # signature, NOT the file/row index, so it is independent of input
                # ordering (byte-identical id-less rows collapse; distinct id-less
                # rows get distinct, stable identities).
                identity = "syn:" + hashlib.sha256(sig.encode("utf-8")).hexdigest()
                out_capture_id = None
                diag("synthetic_identity", f"{rel}#{index}: missing capture_id; synthesized a deterministic content-addressed identity")

            obs = {
                "rel": rel,
                "index": index,
                "identity": identity,
                "capture_id": out_capture_id,
                "dispatch_id": row.get("dispatch_id") if _nonempty_str(row.get("dispatch_id")) else None,
                "deliverable": deliverable,
                "phase": phase,
                "round": round_,
                "role": role,
                "family": family,
                "route": route,
                "outcome": _outcome(row, diag),
                "evidence_trust_tier": _field_or_unknown(row, "evidence_trust_tier"),
                "started_at": row.get("started_at") if _nonempty_str(row.get("started_at")) else None,
                "ended_at": row.get("ended_at") if _nonempty_str(row.get("ended_at")) else None,
                "start_dt": start,
                "failure_class": row.get("opencode_dispatch_failure_class") if _nonempty_str(row.get("opencode_dispatch_failure_class")) else None,
                "fallback_reason": row.get("fallback_reason") if _nonempty_str(row.get("fallback_reason")) else None,
                "artifact_path": row.get("artifact_path") if _nonempty_str(row.get("artifact_path")) else None,
                "artifact_sha256": row.get("artifact_sha256") if _nonempty_str(row.get("artifact_sha256")) else None,
                "superseded_by": superseded_by,
                "superseded_at": superseded_at,
                "supersession_reason": supersession_reason,
                "supersedes": supersedes,
                "blockage_declared": _blockage_declared(row),
                "reviewed_target": _reviewed_target(row),
            }
            entry = identities.setdefault(identity, {"sigs": set(), "occ": []})
            entry["sigs"].add(sig)
            entry["occ"].append(obs)

    # --- PASS 2: collapse byte-identical duplicates; fail closed on conflicts. ---
    observations: list[dict] = []
    duplicates_collapsed = 0
    for identity in sorted(identities):
        entry = identities[identity]
        occ = entry["occ"]
        locs = ", ".join(f"{o['rel']}#{o['index']}" for o in sorted(occ, key=lambda o: (o["rel"], o["index"])))
        # Cite source LOCATIONS only, never the raw capture_id.
        if len(entry["sigs"]) > 1:
            raise fail_closed("conflicting_identity",
                              f"{len(occ)} rows share one capture_id with conflicting immutable content/dimensions ({locs})")
        if len(occ) > 1:
            # Byte-identical apart from supersession linkage. That linkage must
            # evolve MONOTONICALLY: at most one distinct successor id, one
            # superseded_at, one reason, and one supersedes[] set. Competing
            # successors / divergent linkage are a contradiction -> fail closed.
            def _distinct(values):
                return {json.dumps(v, sort_keys=True) for v in values if v}
            if (len(_distinct(o["superseded_by"] for o in occ)) > 1
                    or len(_distinct(o["superseded_at"] for o in occ)) > 1
                    or len(_distinct(o["supersession_reason"] for o in occ)) > 1
                    or len(_distinct(tuple(sorted(o["supersedes"])) for o in occ)) > 1):
                raise fail_closed("non_monotonic_supersession",
                                  f"rows sharing one capture_id have competing / non-monotonic supersession linkage ({locs})")
            duplicates_collapsed += len(occ) - 1
        # Collapse to the RICHEST representative: the snapshot carrying the
        # (now validated single) terminal linkage wins. Deterministic tiebreak.
        rep = max(occ, key=lambda o: (1 if o["superseded_by"] else 0, len(o["supersedes"]), o["rel"], o["index"]))
        observations.append(rep)
    if duplicates_collapsed:
        diag("duplicate_identity_collapsed", f"{duplicates_collapsed} byte-identical duplicate capture_id row(s) collapsed to one")

    # --- Supersession-chain consistency (mechanical, corpus-wide). ---
    by_cid = {o["capture_id"]: o for o in observations if o["capture_id"] is not None}
    edges: dict[str, set] = {}
    for obs in observations:
        cid = obs["capture_id"]
        target = obs["superseded_by"]
        if target is not None:
            if target not in real_capture_ids:
                raise fail_closed("dangling_supersession", f"{obs['rel']}#{obs['index']}: superseded_by points at an unknown capture_id")
            if cid is not None:
                edges.setdefault(cid, set()).add(target)  # older -> newer
        for sup in obs["supersedes"]:
            if sup not in real_capture_ids:
                raise fail_closed("dangling_supersession", f"{obs['rel']}#{obs['index']}: supersedes an unknown capture_id")
            edges.setdefault(sup, set()).add(cid if cid is not None else obs["identity"])
        # Mutual consistency + time monotonicity.
        if target is not None and target in by_cid:
            other = by_cid[target]
            if other["supersedes"] and cid is not None and cid not in other["supersedes"]:
                raise fail_closed("inconsistent_supersession", f"{obs['rel']}#{obs['index']}: superseded_by target does not list it in supersedes[]")
            if other["start_dt"] is not None and obs["start_dt"] is not None and other["start_dt"] < obs["start_dt"]:
                raise fail_closed("inconsistent_supersession", f"{obs['rel']}#{obs['index']}: superseding attempt starts before the attempt it supersedes")

    # Each attempt may have AT MOST ONE successor (the single attempt that
    # supersedes it). Two distinct successors — e.g. `A.superseded_by=B` while
    # another row declares `supersedes:[A]` — are contradictory -> fail closed.
    for node in sorted(edges):
        if len(edges[node]) > 1:
            raise fail_closed("competing_successors",
                              f"a capture_id has {len(edges[node])} competing successors (contradictory supersession)")

    # Multi-node cycle detection over the older->newer supersession graph.
    WHITE, GRAY, BLACK = 0, 1, 2
    color: dict[str, int] = {}

    def _walk(node: str) -> bool:
        color[node] = GRAY
        for nxt in sorted(edges.get(node, ())):
            c = color.get(nxt, WHITE)
            if c == GRAY:
                return True
            if c == WHITE and _walk(nxt):
                return True
        color[node] = BLACK
        return False

    for node in sorted(edges):
        if color.get(node, WHITE) == WHITE and _walk(node):
            raise fail_closed("supersession_cycle", "a supersession chain forms a cycle (contradictory ordering)")

    # Chain rank = predecessor depth over the (now DAG) supersession graph, so an
    # attempt is ordered AFTER the attempt(s) it supersedes even when their
    # timestamps tie (a superseding attempt is never ordered before its predecessor).
    preds: dict[str, set] = {}
    for _u, _vs in edges.items():
        for _v in _vs:
            preds.setdefault(_v, set()).add(_u)
    _rank_memo: dict = {}

    def _chain_rank(node: str) -> int:
        if node in _rank_memo:
            return _rank_memo[node]
        _rank_memo[node] = 0  # cycle guard (graph is already proven acyclic)
        rank = 0
        for pred in sorted(preds.get(node, ())):
            rank = max(rank, 1 + _chain_rank(pred))
        _rank_memo[node] = rank
        return rank

    chain_rank = {node: _chain_rank(node) for node in (set(edges) | set(preds))}

    # --- Group into seats and order each seat's observations deterministically. ---
    seats: dict[tuple, list[dict]] = {}
    for obs in observations:
        seats.setdefault(_seat_key(obs["deliverable"], obs["role"], obs["family"], obs["route"]), []).append(obs)

    def _order_key(o: dict):
        rnd = (0, o["round"]) if o["round"] is not None else (1, 0)
        st = (0, o["start_dt"].isoformat()) if o["start_dt"] is not None else (1, "")
        cr = chain_rank.get(o["capture_id"], 0) if o["capture_id"] is not None else 0
        return (_phase_sort_index(o["phase"]), o["phase"], rnd, st, cr, o["identity"])

    seat_reports = []
    c_succeeded = c_failed = c_wedged = c_unknown = 0
    seats_trailing = seats_blocked = seats_lg_not_covering = 0
    deliverables: set = set()

    for key in sorted(seats):
        obs_list = sorted(seats[key], key=_order_key)
        deliverable, role, family = key[0], key[1], key[2]
        route = dict(zip(_ROUTE_FIELDS, key[3:]))
        deliverables.add(deliverable)

        rendered = []
        transitions = []
        prior_bad = False
        last_good = None
        for o in obs_list:
            outcome = o["outcome"]
            if outcome == "succeeded":
                c_succeeded += 1
            elif outcome == "wedged":
                c_wedged += 1
            elif outcome == "failed":
                c_failed += 1
            else:
                c_unknown += 1

            if outcome == "succeeded":
                transition = "recovered" if prior_bad else "available"
                prior_bad = False
                last_good = o  # a NEW success; never rewrites a prior record
            elif outcome in ("failed", "wedged"):
                transition = "blocked" if o["blockage_declared"] else outcome
                prior_bad = True
            else:
                transition = "blocked" if o["blockage_declared"] else "unknown"
                if o["blockage_declared"]:
                    prior_bad = True

            transitions.append(transition)
            rendered.append({
                "deliverable": o["deliverable"],
                "phase": o["phase"],
                "round": o["round"],
                "capture_id": o["capture_id"],
                "dispatch_id": o["dispatch_id"],
                "outcome": outcome,
                "transition_state": transition,
                "failure_class": o["failure_class"],
                "fallback_reason": o["fallback_reason"],
                "evidence_trust_tier": o["evidence_trust_tier"],
                "started_at": o["started_at"],
                "ended_at": o["ended_at"],
                "artifact_path": o["artifact_path"],
                "artifact_sha256": o["artifact_sha256"],
                "source": f"{o['rel']}#{o['index']}",
                "supersedes": sorted(o["supersedes"]),
                "superseded_by": o["superseded_by"],
                "blockage_declared": o["blockage_declared"],
            })

        trailing = 0
        for o in reversed(obs_list):
            if o["outcome"] == "succeeded":
                break
            trailing += 1
        if trailing:
            seats_trailing += 1

        trailing_obs = obs_list[len(obs_list) - trailing:] if trailing else []
        if trailing_obs and any(o["blockage_declared"] for o in trailing_obs):
            blockage = "declared"
            seats_blocked += 1
        elif trailing:
            blockage = "observed-failures"
        else:
            blockage = "none"

        last_good_out = None
        if last_good is not None:
            covered = last_good["reviewed_target"]
            if head is None or covered is None:
                covers = UNKNOWN
            elif covered == head:
                covers = "target-matches-head"
            else:
                covers = "does-not-cover-head"
            if covers != "target-matches-head":
                seats_lg_not_covering += 1
            last_good_out = {
                "capture_id": last_good["capture_id"],
                "deliverable": last_good["deliverable"],
                "phase": last_good["phase"],
                "round": last_good["round"],
                "artifact_path": last_good["artifact_path"],
                "artifact_sha256": last_good["artifact_sha256"],
                "covered_target": covered if covered is not None else UNKNOWN,
                "covers_head": covers,
                "advisory_note": (
                    "advisory historical material only; NOT current certification "
                    "evidence and does not cover current HEAD unless covers_head is "
                    "'target-matches-head'"
                ),
            }

        seat_reports.append({
            "seat_key": _seat_key_dict(deliverable, role, family, route),
            "observations": rendered,
            "transitions": transitions,
            "consecutive_failures_trailing": trailing,
            "blockage": blockage,
            "last_good": last_good_out,
        })

    report = {
        "format_version": FORMAT_VERSION,
        "current_head": head,
        "summary": {
            "files_scanned": files_scanned,
            "rows_seen": rows_seen,
            "observations": len(observations),
            "deliverables": len(deliverables),
            "seats": len(seat_reports),
            "succeeded": c_succeeded,
            "failed": c_failed,
            "wedged": c_wedged,
            "unknown": c_unknown,
            "seats_with_trailing_failures": seats_trailing,
            "seats_with_declared_blockage": seats_blocked,
            "seats_with_last_good_not_covering_head": seats_lg_not_covering,
        },
        "seats": seat_reports,
        "diagnostics": sorted(diagnostics, key=lambda d: (d["code"], d["message"])),
    }
    return report


# --------------------------------------------------------------------------
# Rendering.
# --------------------------------------------------------------------------
def _cell(value) -> str:
    return "—" if value is None else str(value)


def render_table(report: dict) -> str:
    lines = [
        "provider-fallback-state (advisory-only; per-seat; NEVER certification evidence)",
        "",
        f"current_head: {report['current_head'] if report['current_head'] else '—'}",
        "",
    ]
    for seat in report["seats"]:
        k = seat["seat_key"]
        route = "/".join(k[f] for f in _ROUTE_FIELDS)
        lines.append(f"seat: deliverable={k['deliverable']} role={k['role']} family={k['family']} route={route}")
        lines.append(f"  transitions: {' -> '.join(seat['transitions']) if seat['transitions'] else '(none)'}")
        lines.append(f"  trailing_consecutive_failures: {seat['consecutive_failures_trailing']}  blockage: {seat['blockage']}")
        lg = seat["last_good"]
        if lg:
            lines.append(f"  last_good: {_cell(lg['artifact_path'])} sha={_cell(lg['artifact_sha256'])} "
                         f"covered_target={lg['covered_target']} covers_head={lg['covers_head']}")
        else:
            lines.append("  last_good: (none)")
        for o in seat["observations"]:
            lines.append(f"    [{o['phase']} r{_cell(o['round'])}] {o['transition_state']:<10} "
                         f"outcome={o['outcome']} class={_cell(o['failure_class'])} "
                         f"attempt={_cell(o['capture_id'])}")
        lines.append("")

    s = report["summary"]
    lines.append(
        "summary: "
        f"files={s['files_scanned']} rows={s['rows_seen']} observations={s['observations']} "
        f"deliverables={s['deliverables']} seats={s['seats']} succeeded={s['succeeded']} "
        f"failed={s['failed']} wedged={s['wedged']} unknown={s['unknown']} "
        f"seats_trailing_failures={s['seats_with_trailing_failures']} "
        f"seats_declared_blockage={s['seats_with_declared_blockage']} "
        f"seats_last_good_not_covering_head={s['seats_with_last_good_not_covering_head']}"
    )
    lines.append(f"diagnostics: {len(report['diagnostics'])}")
    for d in report["diagnostics"]:
        lines.append(f"  [{d['code']}] {d['message']}")
    return "\n".join(lines) + "\n"


def render_json(report: dict) -> str:
    return json.dumps(report, sort_keys=True, ensure_ascii=False, indent=2) + "\n"


# --------------------------------------------------------------------------
# CLI.
# --------------------------------------------------------------------------
def build_parser() -> _Parser:
    parser = _Parser(
        prog="scripts/llm-dev provider-fallback-state",
        description="Advisory, read-only per-seat provider/route state timeline.",
    )
    parser.add_argument("--root", help="directory to scan (default: <repo>/review-board)")
    parser.add_argument(
        "--head",
        help="current target/HEAD commit for last-good coverage (absent -> coverage 'unknown', never claimed)",
    )
    parser.add_argument("--format", choices=("table", "json"), default="table",
                        help="output format (default: table)")
    parser.add_argument("--repo-root", help=argparse.SUPPRESS)  # supplied by scripts/llm-dev
    return parser


def resolve_root(args) -> Path:
    if args.root:
        return Path(args.root)
    if args.repo_root:
        return Path(args.repo_root) / "review-board"
    return Path(__file__).resolve().parents[1] / "review-board"


def main(argv) -> int:
    args = build_parser().parse_args(argv)
    root = resolve_root(args)
    if not root.exists():
        fail(f"root not found: {root}")
    if not root.is_dir():
        fail(f"root is not a directory: {root}")

    head = args.head.strip() if _nonempty_str(args.head) else None

    try:
        report = build_report(root, head)
    except FailClosed:
        print(
            "provider-fallback-state: fail-closed — contradictory/malformed/ambiguous/conflicting-duplicate "
            "input; no derived timeline written (see diagnostics above)",
            file=sys.stderr,
        )
        return 65

    if args.format == "json":
        sys.stdout.write(render_json(report))
    else:
        sys.stdout.write(render_table(report))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))

(A deterministic 63-assertion fixture drives the real entrypoint over synthetic + the real review-board corpus; all local gates + verify-all.sh green.)
