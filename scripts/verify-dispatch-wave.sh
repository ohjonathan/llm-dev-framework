#!/usr/bin/env bash
# verify-dispatch-wave.sh — mechanically verify multi-model review-wave
# concurrency claims (V2-I246 / #246).
#
# Multi-model review waves used to assert concurrency with a LABEL only: the
# parallelism attestation in verify-lifecycle.sh accepts "all sibling receipts
# share one dispatch_batch_id" and NEVER checks whether the seats actually ran
# at the same time. Combined with the pre-#246 auto batch-id collision
# (`auto-<deliverable>-<phase>-round-<n>`, byte-identical across separate
# sequential invocations), two independent sequential runs could masquerade as
# one concurrent wave.
#
# This verifier replaces the label-only claim with a mechanical proof read from
# an append-only WAVE LEDGER of synthetic-or-real (intent/result/receipt)
# evidence:
#
#   * a parent-owned wave operation with a UNIQUE dispatch_batch_id;
#   * expected seats reconciled against the observed children (no seat may be
#     silently added or dropped);
#   * parent timing that ENVELOPES every child (the parent cannot claim to have
#     finished before a seat it launched);
#   * a truthful, mechanically-checked execution state:
#       concurrent          — ≥2 seats whose in-flight intervals share a common
#                             instant (proved by timestamp intersection);
#       authorized-sequential — every seat carries a sequential_dispatch_caveat;
#       one-seat-retry      — exactly one seat re-dispatched;
#       legacy-unknown      — pre-feature wave; advisory, never a hard fail.
#   * cross-wave UNIQUENESS: two ledger entries may not share a dispatch_batch_id
#     (the collision that made sequential runs look concurrent).
#   * reconciliation against a receipts inventory (--receipts): an EXACT
#     ONE-TO-ONE match between declared children and receipts over non-empty
#     capture ids — unique on the ledger side, unique on the receipt side, equal
#     cardinality, and per matched pair batch id, role, family, started_at and
#     ended_at must all agree. REQUIRED for a `concurrent` claim (see below);
#     optional for the other states. N seats require N distinct receipts: no
#     receipt may certify more than one seat.
#
# ---------------------------------------------------------------------------
# B.1 CORRECTIONS (2026-07-25) — what the board changed here
#
# 1. A `concurrent` claim is now RECEIPT-BOUND (adversarial P1-1). Previously
#    --receipts was optional for every state, so the overlap proof read
#    started_at/ended_at straight out of the ledger YAML: a wave that never
#    overlapped satisfied `latest_start < earliest_end` merely by having
#    overlapping timestamps written into the ledger. That re-created the
#    label-only defect #246 exists to remove, one layer down. `concurrent` now
#    REQUIRES --receipts, requires every child to carry a non-empty
#    capture_id, and requires each of those capture_ids to be present in the
#    receipts inventory under the wave's batch id. A wave with no independent
#    receipt evidence may still be recorded — as authorized-sequential or
#    legacy-unknown — but it can no longer be CERTIFIED concurrent.
#    Residual, stated plainly: receipts are written by the seat's own wrapper
#    process, so a coordinator that fabricates BOTH the ledger and the
#    receipts consistently still passes. There is no signed or externally
#    anchored time source in this repo; the check raises the cost from "edit
#    one YAML" to "forge two independently-written artifacts consistently",
#    it does not make the claim unforgeable.
#
# 2. A NON-ADVANCING CLOCK is no longer read as concurrency (adversarial
#    P2-4). `overlap_all = latest_start < earliest_end` treated two runs whose
#    timestamps did not advance (frozen VM, mocked `date`, identical
#    same-second baselines) as proven-concurrent. For a `concurrent` claim
#    every child window must now have POSITIVE duration and the child windows
#    must not be byte-identical to each other. Identical timestamps are the
#    signature of a clock that did not advance, and a clock that did not
#    advance cannot evidence two seats being in flight together. Remedy for a
#    genuinely concurrent wave at 1s timestamp resolution: record sub-second
#    timestamps, or declare authorized-sequential.
#
# 3. The PARENT WINDOW is bound to receipt evidence (adversarial P2-3). The
#    envelope check used to compare parent.started_at/ended_at only against
#    other values from the same ledger author, so a fabricated child could be
#    enveloped by simply writing an early-enough parent start. When receipts
#    are supplied the envelope is re-checked against RECEIPT-derived child
#    windows, and (with correction 1) a concurrent wave's children must all be
#    receipt-backed — so there are no unbacked children left to envelope.
#    Remaining freedom: a parent window WIDER than reality still passes; there
#    is no parent-side receipt to bind it to. Documented, not fixed.
#
# ---------------------------------------------------------------------------
# D.2 CORRECTION (2026-07-27) — codex-D2-P1-1, and what the parent tier does NOT establish
#
# The parent-owned tier adds a launch barrier and this verifier requires it to have been enforced
# with every child blocked at release. That defeats the shape a timestamp comparison could not
# detect — a parent that launches A, polls A while in flight, then launches B before A ends.
#
# BUT the barrier's two operands are parent-authored. `launch_barrier.enforced` and
# `children_blocked_before_release` come from the same principal that chooses when to fork, await
# and release, and neither is bound into a child receipt. A non-conforming parent can write N
# barrier markers, declare enforced: true, and supply receipt-backed overlapping windows; nothing
# here distinguishes that from the shipped launcher.
#
# So the honest statement, and the one this verifier now prints:
#   * OVERLAP is PROVEN — receipt-bound, one-to-one, per-field.
#   * LAUNCH-ALL-BEFORE-AWAIT is ATTESTED, not witnessed. The barrier makes a conforming launcher
#     unable to get it wrong by accident (an early await deadlocks, proven by fixture); it does not
#     make a dishonest ledger unable to assert it.
# Closing that gap requires a SECOND WRITER — each child binding its own barrier observation into
# its wrapper-written receipt. That is queued as
# re_adjudication_queue[ra-i246-barrier-second-writer] and is NOT implemented here.
#
# ---------------------------------------------------------------------------
# SCOPE OF #246 AS DELIVERED — the parent-owned wave is RE-SCOPED, not shipped
#
# Both B.1 seats independently concluded that this lane ships BUILDING BLOCKS
# for concurrency-by-construction, not the parent-owned wave operation §6 of
# the brief asks for, and that nothing here runs before the first provider
# call. That judgment is accepted. What is delivered:
#
#   (a) a collision-proof per-invocation wave nonce in the dispatch wrapper,
#       so separate sequential invocations can never share an auto batch id;
#   (b) this verifier as a parent-callable primitive that mechanically
#       adjudicates a wave AFTER the fact, receipt-bound;
#   (c) cross-wave batch-id uniqueness.
#
# What is NOT delivered: a parent-owned dispatcher, cross-worktree ledger
# transport, and any pre-flight that compares sibling intents BEFORE the first
# provider call. The blocking constraint is structural, not effort: adopter-root
# discovery stops at each worktree's own `.git` marker
# (scripts/_lib/adopter_root.py), and artifact/result paths are realpath-
# confined to that root by the wrapper's containment checks, so a seat cannot
# read or write a sibling seat's evidence. Per-seat worktree isolation is
# MANDATORY as of the maintainer directive of 2026-07-25, so the shared-worktree
# configuration this design would otherwise need is exactly the one that is no
# longer permitted. THE PARENT-OWNED-WAVE REQUIREMENT OF #246 THEREFORE REMAINS
# OPEN; it is not claimed here, and #246 must not be closed on this lane alone.
#
# The mechanism that would satisfy it under isolation, specified so the
# follow-up is actionable and does NOT require a shared worktree. The batch id
# is bound in TWO PHASES, because the D.2 adversarial seat correctly found a
# sequencing ambiguity in the first draft of this plan: step i listed a
# "declared batch id" among the digested fields while step iii had the parent
# assign the shared batch id, which cannot both be true of one digest. The
# parent is the only writer that can allocate an id binding N seats, so the
# seat digest must NOT contain it, and the seat must acknowledge the id the
# parent later assigns:
#   i.   each seat, BEFORE its first provider call, writes a normalized
#        dispatch-intent digest inside its OWN worktree — legal, because it is
#        that seat's own adopter root. Digested fields: deliverable, phase,
#        round, role, family, prompt hash, and — per the D.2 seat's second
#        point — the TARGET IDENTITY and FRESHNESS this seat is reviewing:
#        target commit sha, worktree/adopter-root identity, and the digest's
#        own generation timestamp, so a stale or wrong-target seat cannot be
#        enrolled in a wave silently. NO batch id appears in this digest
#        (phase 1 of the binding);
#   ii.  the parent process runs OUTSIDE every seat root (it owns the
#        worktrees), so it may read all N digests by filesystem path without
#        crossing any seat's containment boundary in the wrapper;
#   iii. the parent normalizes the N digests into ONE canonical parent ledger,
#        binding each child by digest hash, then ALLOCATES the shared batch id
#        and passes it to every seat as --dispatch-batch-id (phase 2). Each
#        seat acknowledges the assigned id and binds it into its own receipt,
#        so the id is parent-allocated and child-attested rather than
#        self-declared on either side;
#   iv.  the parent runs a pre-flight over that ledger (duplicate seat, stale
#        round, batch-id reuse, target-commit disagreement, digest older than
#        the freshness bound) and only then releases the seats to dispatch;
#   v.   this verifier then adjudicates the completed wave against the same
#        hash-bound ledger plus the seats' receipts.
# Steps i-iv are UNIMPLEMENTED. Only step v exists today. These are
# requirements for the OPEN implementation, not descriptions of shipped
# behavior; #246 must not be closed on this lane alone.
# ---------------------------------------------------------------------------
#
# Usage:
#   verify-dispatch-wave.sh --ledger <wave-ledger.yaml> [--receipts <receipts.yaml>]
#
# Exit codes:
#   0  all waves are truthful (reported state matches the evidence).
#   1  usage / schema violation (bad shape, unknown execution state).
#   2  missing dependency (python3 / PyYAML) — SKIP under verify-all.
#   3  a concurrency/reconciliation claim is FALSE (machine-actionable:
#      the recorded execution state is not supported by the evidence).

set -euo pipefail

# ROUND-4 mechanical gate item: the `here` bundle-root variable was assigned and
# never read (this verifier resolves nothing relative to its own directory), so it
# is removed rather than left as a false signal that it is load-bearing.

ledger=""
receipts=""
while [[ $# -gt 0 ]]; do
  case "$1" in
    --ledger)   shift; ledger="${1:-}" ;;
    --receipts) shift; receipts="${1:-}" ;;
    -h|--help)
      grep '^#' "${BASH_SOURCE[0]}" | sed 's/^# \{0,1\}//'
      exit 0
      ;;
    *)
      echo "verify-dispatch-wave: unknown argument: $1" >&2
      exit 1
      ;;
  esac
  shift || true
done

if [[ -z "$ledger" ]]; then
  echo "verify-dispatch-wave: --ledger <path> is required" >&2
  exit 1
fi

if ! command -v python3 >/dev/null 2>&1; then
  echo "verify-dispatch-wave: python3 is required" >&2
  exit 2
fi

python3 - "$ledger" "$receipts" <<'PY'
import sys
import datetime as dt

try:
    import yaml
except ImportError:
    print("verify-dispatch-wave: PyYAML is required", file=sys.stderr)
    raise SystemExit(2)

ledger_path = sys.argv[1]
receipts_path = sys.argv[2] if len(sys.argv) > 2 and sys.argv[2] else None

# ---------------------------------------------------------------------------
# #246 PARENT-OWNED EXTENSION (this deliverable). Everything above this point is PR #259's
# post-facto adjudicator and is preserved unchanged — all 34 of its assertions still hold.
#
# SEVEN STATES. The first four are #259's. `partial`, `preflight-failed` and
# `parent-interrupted` are added because a failed wave, a refused wave and a crashed parent are
# three different facts, and collapsing any of them into another is the dishonesty this verifier
# exists to prevent (#246 requirement 7).
VALID_STATES = {
    "concurrent", "authorized-sequential", "one-seat-retry", "legacy-unknown",
    "partial", "preflight-failed", "parent-interrupted",
}

# ---------------------------------------------------------------------------
# TWO LEDGER TIERS, NAMED EXPLICITLY SO NEITHER IS MISTAKEN FOR THE OTHER.
#
# A ledger carrying `ledger_schema_version` is PARENT-AUTHORED by scripts/dispatch-wave.sh and is
# held to the full #246 standard: launch barrier enforced, every child blocked before release,
# a complete launch_seq, exit_status present and zero, await_started_at present, N >= 2, and the
# wave seal intact. Absence of any of those is a REFUSAL, never agreement.
#
# A ledger without it is LEGACY (hand-authored or pre-#246) and is adjudicated exactly as PR #259
# adjudicated it: a receipt-bound overlap proof. That tier proves the seats OVERLAPPED. It does
# NOT prove launch-all-before-await, because nothing in a legacy ledger can.
#
# Why keep the weaker tier at all: #259's coverage is EXTENDED, never weakened, and its fixture
# corpus must keep passing byte-for-byte. But the two claims are materially different, so the
# output states which one was proven. A reader must never be able to mistake "these two seats
# overlapped" for "one parent launched every seat before awaiting any".
PARENT_TIER = "parent-owned"
LEGACY_TIER = "legacy-overlap"

rc = 0  # 0 pass, 1 schema, 3 truthfulness/reconciliation


def escalate(new):
    global rc
    order = {0: 0, 3: 1, 1: 2}
    if order[new] > order[rc]:
        rc = new


def problem(msg):
    print(f"verify-dispatch-wave: {msg}", file=sys.stderr)


def to_dt(value):
    """tz-aware datetime or None (naive/malformed/missing -> None)."""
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


def seat_of(entry):
    return ((entry.get("role") or "").strip(), (entry.get("family") or "").strip())


try:
    with open(ledger_path) as f:
        doc = yaml.safe_load(f)
except (OSError, yaml.YAMLError) as exc:
    problem(f"{ledger_path}: could not read/parse ledger ({exc})")
    raise SystemExit(2)

doc = doc or {}
waves = doc.get("dispatch_waves")
if not isinstance(waves, list) or not waves:
    problem(f"{ledger_path}: top-level dispatch_waves[] list required and non-empty")
    raise SystemExit(1)

# Optional receipts inventory for reconciliation.
receipts_by_batch = {}
if receipts_path:
    try:
        with open(receipts_path) as f:
            rdoc = yaml.safe_load(f) or {}
    except (OSError, yaml.YAMLError) as exc:
        problem(f"{receipts_path}: could not read/parse receipts ({exc})")
        raise SystemExit(2)
    rlist = rdoc.get("receipts")
    if not isinstance(rlist, list):
        problem(f"{receipts_path}: top-level receipts[] list required")
        raise SystemExit(1)
    for r in rlist:
        if not isinstance(r, dict):
            continue
        bid = (r.get("dispatch_batch_id") or "").strip() if isinstance(r.get("dispatch_batch_id"), str) else ""
        if bid:
            receipts_by_batch.setdefault(bid, []).append(r)

# --- Cross-wave uniqueness: a dispatch_batch_id identifies exactly one wave. ---
seen_batch = {}
for i, w in enumerate(waves):
    if not isinstance(w, dict):
        continue
    bid = (w.get("dispatch_batch_id") or "").strip() if isinstance(w.get("dispatch_batch_id"), str) else ""
    if bid:
        seen_batch.setdefault(bid, []).append(i)
for bid, idxs in sorted(seen_batch.items()):
    if len(idxs) > 1:
        escalate(3)
        problem(
            f"{ledger_path}: batch-id-collision — dispatch_batch_id {bid!r} is "
            f"claimed by {len(idxs)} distinct waves (indices {idxs}); a batch id "
            f"must be unique per wave (this is the collision that made separate "
            f"sequential invocations look like one concurrent wave)"
        )

ledger_tier = PARENT_TIER if doc.get("ledger_schema_version") is not None else LEGACY_TIER
if ledger_tier == PARENT_TIER and doc.get("ledger_schema_version") != 1:
    escalate(1)
    problem(
        f"{ledger_path}: ledger_schema_version={doc.get('ledger_schema_version')!r} is not a "
        f"supported parent-owned ledger version (expected 1)"
    )

# Batch ids allocated by DIFFERENT waves must differ, and a retry must name a wave that exists.
# #259 already refused duplicate ids; this adds the reference direction, because B.1 glm-P2-2
# found retry_of was schema-checked but never resolved — dangling, self-referential and chained
# retries all passed, which makes the "binding" cosmetic.
known_bids = {
    (w.get("dispatch_batch_id") or "").strip()
    for w in waves if isinstance(w, dict) and isinstance(w.get("dispatch_batch_id"), str)
}

total_ok = 0
for i, w in enumerate(waves):
    tag = f"wave[{i}]"
    if not isinstance(w, dict):
        escalate(1)
        problem(f"{ledger_path}: {tag} is not a mapping")
        continue

    bid = (w.get("dispatch_batch_id") or "").strip() if isinstance(w.get("dispatch_batch_id"), str) else ""
    state = (w.get("declared_execution_state") or "").strip()
    label = f"{tag} batch={bid or '<none>'} state={state or '<none>'}"

    # RETRY BINDING (B.1 glm-P2-2). Validated wherever it appears, in either tier.
    retry_of = (w.get("retry_of") or "").strip() if isinstance(w.get("retry_of"), str) else ""
    if retry_of:
        if retry_of == bid:
            escalate(3)
            problem(
                f"{ledger_path}: {label}: wave-retry-self-reference — retry_of names this same "
                f"wave {bid!r}; a retry must point at the ORIGINAL wave it retries"
            )
        elif retry_of not in known_bids:
            escalate(3)
            problem(
                f"{ledger_path}: {label}: wave-retry-dangling — retry_of {retry_of!r} names no "
                f"wave present in this ledger, so the retry is bound to nothing and cannot be "
                f"distinguished from a fresh wave wearing a retry label"
            )
        depth = w.get("retry_depth")
        if isinstance(depth, int) and depth > 3:
            escalate(3)
            problem(
                f"{ledger_path}: {label}: wave-retry-depth — retry_depth {depth} exceeds the "
                f"bound of 3; unbounded retry chains are a treadmill by another name"
            )
    if state == "one-seat-retry" and ledger_tier == PARENT_TIER and not retry_of:
        escalate(3)
        problem(
            f"{ledger_path}: {label}: wave-retry-unbound — a parent-owned one-seat-retry must "
            f"carry retry_of naming the original wave"
        )

    # STATES THAT CAN NEVER CARRY A CONCURRENCY CLAIM. Stated as a positive check rather than
    # left implicit, so a future edit cannot quietly let one of them satisfy a concurrent gate.
    if state in ("preflight-failed", "parent-interrupted", "partial"):
        detail = {
            "preflight-failed": "the wave was REFUSED before any provider call; no seat ran",
            "parent-interrupted": "the parent crashed or was signalled before finalizing, so it "
                                  "could not author a terminal result for any seat",
            "partial": "at least one expected child failed or is missing; successful siblings' "
                       "evidence is preserved, but the wave did not complete",
        }[state]
        print(
            f"verify-dispatch-wave: {label}: {state.upper()} — {detail}. This state can never "
            f"satisfy a concurrent-wave requirement."
        )

    if not bid:
        escalate(1)
        problem(f"{ledger_path}: {label}: dispatch_batch_id required (non-empty)")
        continue
    if state not in VALID_STATES:
        escalate(1)
        problem(
            f"{ledger_path}: {label}: declared_execution_state must be one of "
            f"{sorted(VALID_STATES)}"
        )
        continue

    # A REFUSED WAVE HAS NO CHILDREN, BY CONSTRUCTION. preflight-failed means the all-or-nothing
    # preflight refused before any child was launched, so requiring children[] here would make the
    # honest state unrepresentable and push an operator toward mislabelling it. It must still
    # attest WHERE the refusal landed, and that attestation is checked rather than trusted.
    if state == "preflight-failed":
        pr = w.get("preflight_refusal")
        if not isinstance(pr, dict):
            escalate(1)
            problem(
                f"{ledger_path}: {label}: preflight-failed requires a preflight_refusal record "
                f"(reason_code, detail, and the two marker assertions)"
            )
            continue
        missing = [k for k in ("reason_code", "detail") if not str(pr.get(k) or "").strip()]
        if missing:
            escalate(1)
            problem(f"{ledger_path}: {label}: preflight_refusal is missing {missing}")
            continue
        for marker in ("before_first_provider_marker", "before_first_local_probe_marker"):
            if pr.get(marker) is not True:
                escalate(3)
                problem(
                    f"{ledger_path}: {label}: wave-preflight-marker-unattested — "
                    f"preflight_refusal.{marker} is not literally true. A refusal that cannot "
                    f"assert it landed before the provider AND before the local capability probe "
                    f"is not a pre-spend refusal; #228's board established that a gate firing "
                    f"after the local --version/--help probe has already executed the binary"
                )
        if w.get("children"):
            escalate(3)
            problem(
                f"{ledger_path}: {label}: wave-preflight-had-children — a preflight-failed wave "
                f"declares {len(w['children'])} child(ren); if children ran, the preflight did not "
                f"refuse and the state is a lie"
            )
        if rc == 0:
            print(
                f"verify-dispatch-wave: {label}: PREFLIGHT-FAILED — refused with "
                f"{pr['reason_code']!r} before any provider or local-probe marker; no seat ran"
            )
            total_ok += 1
        continue

    expected = w.get("expected_seats")
    if not isinstance(expected, list) or not expected:
        escalate(1)
        problem(f"{ledger_path}: {label}: expected_seats[] required and non-empty")
        continue
    expected_seats = sorted(seat_of(s) for s in expected if isinstance(s, dict))
    if len(expected_seats) != len(expected) or any("" in s for s in expected_seats):
        escalate(1)
        problem(f"{ledger_path}: {label}: each expected_seat needs non-empty role + family")
        continue

    children = w.get("children")
    if not isinstance(children, list) or not children:
        escalate(1)
        problem(f"{ledger_path}: {label}: children[] required and non-empty")
        continue

    # Validate child timestamps + seats.
    child_windows = []
    child_seats = []
    child_schema_ok = True
    for j, c in enumerate(children):
        if not isinstance(c, dict):
            escalate(1); child_schema_ok = False
            problem(f"{ledger_path}: {label}: children[{j}] is not a mapping"); continue
        s = to_dt(c.get("started_at"))
        e = to_dt(c.get("ended_at"))
        if s is None or e is None:
            escalate(1); child_schema_ok = False
            problem(f"{ledger_path}: {label}: children[{j}] needs tz-aware started_at/ended_at"); continue
        if e < s:
            escalate(1); child_schema_ok = False
            problem(f"{ledger_path}: {label}: children[{j}] ended_at precedes started_at"); continue
        seat = seat_of(c)
        if "" in seat:
            escalate(1); child_schema_ok = False
            problem(f"{ledger_path}: {label}: children[{j}] needs non-empty role + family"); continue
        child_windows.append((s, e, c))
        child_seats.append(seat)
    if not child_schema_ok:
        continue

    # Seat reconciliation: expected seats must equal observed child seats
    # (multiset). one-seat-retry legitimately repeats a single seat.
    if state != "one-seat-retry":
        if sorted(child_seats) != expected_seats:
            escalate(3)
            problem(
                f"{ledger_path}: {label}: wave-seat-mismatch — expected {expected_seats} "
                f"but children ran {sorted(child_seats)}"
            )
            continue
    else:
        if len(expected_seats) != 1:
            escalate(3)
            problem(
                f"{ledger_path}: {label}: one-seat-retry-multi-seat — one-seat-retry "
                f"must declare exactly one expected seat (got {expected_seats})"
            )
            continue
        if any(cs != expected_seats[0] for cs in child_seats):
            escalate(3)
            problem(
                f"{ledger_path}: {label}: one-seat-retry children must all be the single "
                f"retried seat {expected_seats[0]} (got {sorted(set(child_seats))})"
            )
            continue

    # Parent window must envelope every child window.
    parent = w.get("parent") or {}
    ps = to_dt(parent.get("started_at")) if isinstance(parent, dict) else None
    pe = to_dt(parent.get("ended_at")) if isinstance(parent, dict) else None
    if ps is None or pe is None:
        escalate(1)
        problem(f"{ledger_path}: {label}: parent.started_at/ended_at must be tz-aware")
        continue
    min_start = min(s for s, _, _ in child_windows)
    max_end = max(e for _, e, _ in child_windows)
    if ps > min_start or pe < max_end:
        escalate(3)
        problem(
            f"{ledger_path}: {label}: wave-parent-window-violation — parent "
            f"[{ps.isoformat()},{pe.isoformat()}] does not envelope children "
            f"[{min_start.isoformat()},{max_end.isoformat()}]"
        )
        continue

    # Mechanical overlap proof: a common instant where every seat was in-flight.
    latest_start = max(s for s, _, _ in child_windows)
    earliest_end = min(e for _, e, _ in child_windows)
    overlap_all = len(child_windows) >= 2 and latest_start < earliest_end

    all_have_caveat = True
    for _, _, c in child_windows:
        seq = c.get("sequential_dispatch_caveat") or {}
        reason = (seq.get("reason") or "").strip() if isinstance(seq, dict) else ""
        if not reason:
            all_have_caveat = False
            break

    if state == "concurrent":
        # =====================================================================
        # (0) THE N >= 2 FLOOR, STATED EXPLICITLY.
        #
        # B.1 glm attempt-2 P1-1: a single-child wave satisfied `launch_seq == [0]` as a
        # "complete permutation" and satisfied a pairwise reading of "non-identical windows"
        # vacuously; the only thing catching it was the byte-identical-windows check firing with
        # the WRONG diagnostic ("frozen/mocked clock" — the clock was fine, there was one child).
        # An empty child set made max([]) either a crash or a skipped guard.
        #
        # So the floor is now named, checked first, and reported for what it is.
        if len(child_windows) < 2:
            escalate(3)
            problem(
                f"{ledger_path}: {label}: wave-concurrency-single-child — a concurrent wave "
                f"requires at least 2 children in flight together (got {len(child_windows)}). "
                f"One seat cannot overlap with itself, and zero seats cannot overlap at all; "
                f"neither is a frozen clock, so this is refused on its own terms rather than as "
                f"a clock artifact"
            )
            continue

        # =====================================================================
        # (0b) PARENT-OWNED TIER: the launch-all-before-await proof.
        #
        # B.1 codex-P1-1 defeated the timestamp predicate: a parent may launch A, poll A while in
        # flight, then launch B before A ends, and still record truthful launched_at values, a
        # complete launch_seq, and an await_started_at after B's launch. Every timestamp conjunct
        # passes on a parent that awaited early.
        #
        # So the load-bearing evidence is the LAUNCH BARRIER, not the stamps: every child blocks
        # until the parent releases, and the parent releases only after the last fork. An
        # early-awaiting parent deadlocks. What this verifier checks is that the barrier was
        # actually enforced and that EVERY child was blocked on it at release — a parent that
        # released early shows fewer blocked children than it has.
        #
        # Timestamps are still checked, as corroboration. They are no longer the proof.
        if ledger_tier == PARENT_TIER:
            n_kids = len(child_windows)
            lb = w.get("launch_barrier")
            if not isinstance(lb, dict):
                escalate(3)
                problem(
                    f"{ledger_path}: {label}: wave-launch-barrier-absent — a parent-owned "
                    f"concurrent claim requires a launch_barrier record. Without it the claim "
                    f"rests on parent-authored timestamps, which cannot exclude an early await "
                    f"(the parent may poll child A, then launch B before A ends, and every "
                    f"timestamp conjunct still passes)"
                )
                continue
            if lb.get("enforced") is not True:
                escalate(3)
                problem(
                    f"{ledger_path}: {label}: wave-launch-barrier-unenforced — "
                    f"launch_barrier.enforced is not literally true, so nothing prevented the "
                    f"parent from awaiting before launching every seat"
                )
                continue
            blocked = lb.get("children_blocked_before_release")
            if not isinstance(blocked, int):
                escalate(3)
                problem(
                    f"{ledger_path}: {label}: wave-launch-barrier-uncounted — "
                    f"children_blocked_before_release is absent or not an integer; absence is not "
                    f"agreement"
                )
                continue
            if blocked != n_kids:
                escalate(3)
                problem(
                    f"{ledger_path}: {label}: wave-launch-before-await-violated — only {blocked} "
                    f"of {n_kids} children were blocked on the barrier when the parent released "
                    f"it. A conforming parent forks every child, THEN releases, so all N are "
                    f"waiting. Fewer means the parent released (and therefore awaited) before "
                    f"launching every seat — the exact shape a timestamp comparison cannot detect"
                )
                continue
            released = to_dt(lb.get("released_at"))
            if released is None:
                escalate(3)
                problem(
                    f"{ledger_path}: {label}: wave-launch-barrier-unstamped — "
                    f"launch_barrier.released_at is absent or not tz-aware"
                )
                continue

            # await_started_at must be PRESENT (B.1 glm-P1-3: its absence was not a refusal, so a
            # guarded implementation skipped the headline conjunct entirely).
            parent_obj = w.get("parent") or {}
            await_dt = to_dt(parent_obj.get("await_started_at")) if isinstance(parent_obj, dict) else None
            if await_dt is None:
                escalate(3)
                problem(
                    f"{ledger_path}: {label}: wave-await-stamp-absent — parent.await_started_at "
                    f"is absent, blank or not tz-aware. This is the operand of the property #246 "
                    f"adds; treating its absence as agreement is the same defect that let a "
                    f"capture-id stub certify a seat"
                )
                continue
            if released < await_dt:
                escalate(3)
                problem(
                    f"{ledger_path}: {label}: wave-barrier-released-before-await — the barrier "
                    f"was opened at {released.isoformat()}, before await_started_at "
                    f"{await_dt.isoformat()}; the parent must stamp its await AFTER the last fork "
                    f"and only then release"
                )
                continue

            # launch_seq must be a complete 0..N-1 permutation, and every launched_at must be
            # parent-side-plausible: inside the parent window and at or before the child's own
            # start.
            seqs, launched = [], []
            seq_ok = True
            for k, (s, e, c) in enumerate(child_windows):
                sq = c.get("launch_seq")
                if not isinstance(sq, int):
                    escalate(3); seq_ok = False
                    problem(
                        f"{ledger_path}: {label}: wave-launch-seq-absent — children[{k}] has no "
                        f"integer launch_seq; a parent that cannot say what order it launched in "
                        f"did not own the launch"
                    )
                    continue
                seqs.append(sq)
                la = to_dt(c.get("launched_at"))
                if la is None:
                    escalate(3); seq_ok = False
                    problem(
                        f"{ledger_path}: {label}: wave-launch-stamp-absent — children[{k}] has no "
                        f"tz-aware launched_at"
                    )
                    continue
                launched.append((k, la, s))
            if not seq_ok:
                continue
            if sorted(seqs) != list(range(n_kids)):
                escalate(3)
                problem(
                    f"{ledger_path}: {label}: wave-launch-seq-incomplete — launch_seq values "
                    f"{sorted(seqs)} are not a complete 0..{n_kids - 1} permutation; a gap or a "
                    f"duplicate means a child was added or dropped after launch"
                )
                continue
            for k, la, s in launched:
                if la > s:
                    escalate(3)
                    problem(
                        f"{ledger_path}: {label}: wave-launch-after-start — children[{k}] reports "
                        f"launched_at {la.isoformat()} AFTER its own started_at {s.isoformat()}; a "
                        f"child cannot start before the parent launched it, so one of the two is "
                        f"fabricated (or launched_at was stamped inside the backgrounded child, "
                        f"which records scheduling rather than launch and is non-conforming)"
                    )
                    seq_ok = False
            if not seq_ok:
                continue
            max_launch = max(la for _, la, _ in launched)
            if not (max_launch < await_dt):
                escalate(3)
                problem(
                    f"{ledger_path}: {label}: wave-await-before-last-launch — the last launch at "
                    f"{max_launch.isoformat()} is not before await_started_at "
                    f"{await_dt.isoformat()}. Corroborating check: the barrier is the proof, but "
                    f"a parent whose own stamps contradict it is not trustworthy either"
                )
                continue

            # EVERY EXPECTED CHILD MUST HAVE SUCCEEDED.
            # B.1 glm-P1-1 and codex's state note: §7 promised a failed child prevents a
            # completed-concurrent claim, but nothing required exit_status, and "receipt
            # reconciliation" is not "success". A crashed child recorded as 0 — or omitting the
            # field — certified `concurrent`.
            bad_exit = []
            for k, (s, e, c) in enumerate(child_windows):
                ex = c.get("exit_status")
                if not isinstance(ex, int):
                    bad_exit.append((k, "absent"))
                elif ex != 0:
                    bad_exit.append((k, ex))
            if bad_exit:
                escalate(3)
                problem(
                    f"{ledger_path}: {label}: wave-child-not-successful — child(ren) "
                    f"{bad_exit} have a non-zero or absent exit_status. A concurrent wave is a "
                    f"COMPLETED wave: every expected seat must have succeeded. The honest state "
                    f"for a wave with a failed child is `partial`, which preserves the successful "
                    f"siblings' evidence and cannot support a concurrency claim"
                )
                continue

            # mutex_scope must be parent-authored and normalized: "" and null diverging is
            # another absence-as-agreement seam (B.1 glm-P2-3).
            for k, (s, e, c) in enumerate(child_windows):
                if "mutex_scope" not in c:
                    escalate(3)
                    problem(
                        f"{ledger_path}: {label}: wave-mutex-scope-absent — children[{k}] omits "
                        f"mutex_scope; it must be present and either null or a non-empty token"
                    )
                    continue
                ms = c.get("mutex_scope")
                if ms is not None and (not isinstance(ms, str) or not ms.strip()):
                    escalate(3)
                    problem(
                        f"{ledger_path}: {label}: wave-mutex-scope-malformed — children[{k}] "
                        f"mutex_scope={ms!r}; an empty or non-string scope is neither null nor a "
                        f"token, and the two must not diverge"
                    )

        # (a) NON-ADVANCING CLOCK (P2-4): a zero-duration window, or child
        # windows that are byte-identical to one another, are the signature of
        # a clock that did not advance — not evidence of two seats in flight
        # together. Refuse to certify concurrency from it.
        degenerate = [
            c.get("capture_id") or f"child[{k}]"
            for k, (s, e, c) in enumerate(child_windows)
            if e <= s
        ]
        if degenerate:
            escalate(3)
            problem(
                f"{ledger_path}: {label}: wave-nonadvancing-clock — child window(s) "
                f"{degenerate} have zero (or negative) duration; a window with no "
                f"elapsed time cannot evidence being in-flight alongside another seat"
            )
            continue
        distinct_windows = {(s.isoformat(), e.isoformat()) for s, e, _ in child_windows}
        if len(distinct_windows) == 1:
            escalate(3)
            problem(
                f"{ledger_path}: {label}: wave-nonadvancing-clock — all "
                f"{len(child_windows)} child windows are byte-identical "
                f"({sorted(distinct_windows)[0]}); a frozen/mocked clock is not "
                f"distinguishable from concurrency here, so the concurrent claim is "
                f"refused (record sub-second timestamps, or declare "
                f"authorized-sequential)"
            )
            continue
        # (b) the mechanical overlap proof itself.
        if not overlap_all:
            escalate(3)
            problem(
                f"{ledger_path}: {label}: wave-concurrency-unproven — declared "
                f"concurrent but the child intervals share no common in-flight "
                f"instant (latest_start={latest_start.isoformat()} >= "
                f"earliest_end={earliest_end.isoformat()}); a concurrent wave must "
                f"actually overlap, not merely share a batch id"
            )
            continue
        # (c) RECEIPT BINDING (P1-1): the overlap proof must rest on evidence
        # the ledger author did not write alone.
        if not receipts_path:
            escalate(3)
            problem(
                f"{ledger_path}: {label}: wave-concurrency-unreceipted — a "
                f"concurrent claim requires --receipts; without it the overlap "
                f"proof reads the ledger author's own timestamps, which is the "
                f"label-only claim #246 exists to remove"
            )
            continue
        missing_caps = [
            k for k, (_, _, c) in enumerate(child_windows)
            if not (isinstance(c.get("capture_id"), str) and c["capture_id"].strip())
        ]
        if missing_caps:
            escalate(3)
            problem(
                f"{ledger_path}: {label}: wave-concurrency-unreceipted — child(ren) "
                f"{missing_caps} declare no capture_id, so their timestamps cannot be "
                f"reconciled against any receipt (an unbacked child must not count "
                f"toward an overlap proof)"
            )
            continue
        batch_receipt_caps = {
            (r.get("capture_id") or "").strip()
            for r in receipts_by_batch.get(bid, [])
            if isinstance(r.get("capture_id"), str)
        }
        unbacked = [
            c["capture_id"].strip()
            for _, _, c in child_windows
            if c["capture_id"].strip() not in batch_receipt_caps
        ]
        if unbacked:
            escalate(3)
            problem(
                f"{ledger_path}: {label}: wave-concurrency-unreceipted — child "
                f"capture_id(s) {unbacked} have no receipt under batch {bid!r}; every "
                f"child of a concurrent wave must be receipt-backed"
            )
            continue
        # THE TIER IS NAMED IN THE OUTPUT. A reader must never be able to mistake
        # "these seats overlapped" (all a legacy ledger can show) for "one parent launched every
        # seat before awaiting any" (what a parent-owned ledger proves via the barrier).
        if ledger_tier == PARENT_TIER:
            lb = w.get("launch_barrier") or {}
            # WHAT THIS LINE MAY AND MAY NOT CLAIM (codex-D2-P1-1, P1).
            #
            # The overlap half IS receipt-bound: it rests on child windows corroborated one-to-one
            # against independently-written receipts. That half is proven.
            #
            # The launch-discipline half is NOT. `launch_barrier.enforced` and
            # `children_blocked_before_release` are both authored by the SAME principal that decides
            # when to fork, await and release. A non-conforming parent can write N barrier markers,
            # declare enforced: true, and supply receipt-backed overlapping windows; this verifier
            # has no independent observation that distinguishes that from the shipped launcher.
            #
            # The barrier is therefore a CORRECTNESS mechanism for the launcher — an early-awaiting
            # parent deadlocks, which examples/parent-owned-dispatch-wave-fixture.sh proves — and an
            # ATTESTATION in the ledger. It is not independent evidence about an arbitrary ledger's
            # provenance. Saying "proven" of it would be the same overclaim, one layer up, that
            # #246 exists to remove. So the output states the two halves separately.
            print(
                f"verify-dispatch-wave: {label}: CONCURRENT — {len(child_windows)} seats overlap on "
                f"[{latest_start.isoformat()},{earliest_end.isoformat()}] (RECEIPT-BOUND, proven)"
            )
            print(
                f"verify-dispatch-wave: {label}: launch-all-before-await ATTESTED by the parent's "
                f"barrier record ({lb.get('children_blocked_before_release')}/"
                f"{len(child_windows)} children blocked at release, enforced="
                f"{lb.get('enforced')}) — PARENT-AUTHORED, not independently witnessed. The barrier "
                f"makes an early-awaiting launcher DEADLOCK rather than pass, so a conforming "
                f"launcher cannot produce this record by accident; a dishonest one still can by "
                f"construction. Same trust class as the fabricate-both-artifacts residual already "
                f"documented for this verifier"
            )
        else:
            print(
                f"verify-dispatch-wave: {label}: CONCURRENT proven — {len(child_windows)} "
                f"seats overlap on [{latest_start.isoformat()},{earliest_end.isoformat()}]"
            )
            print(
                f"verify-dispatch-wave: {label}: SCOPE OF THAT CLAIM — this is a legacy "
                f"(non-parent-authored) ledger, so overlap is proven but launch-all-before-await "
                f"is NOT. Only a ledger from scripts/dispatch-wave.sh carries the barrier evidence "
                f"for that stronger property"
            )
    elif state == "partial":
        # A partial wave is TRUTHFUL and is not a failure of this verifier. What it may never do
        # is present as concurrent. #246 requirement 8: preserve artifacts on partial completion —
        # a failed or missing child must prevent a completed-concurrent claim WITHOUT erasing
        # successful sibling evidence.
        failed = [
            (k, c.get("exit_status"), c.get("failure_reason") or "")
            for k, (s, e, c) in enumerate(child_windows)
            if not isinstance(c.get("exit_status"), int) or c.get("exit_status") != 0
        ]
        print(
            f"verify-dispatch-wave: {label}: PARTIAL — {len(child_windows)} child(ren) recorded, "
            f"{len(failed)} unsuccessful {failed}. Successful siblings' evidence is preserved. "
            f"This state cannot satisfy a concurrent-wave requirement"
        )
        # The erasure defect (B.1 glm-P2-5): a partial wave coerces to concurrent by dropping the
        # failed child from BOTH expected_seats and children. Seat reconciliation above already
        # compares the two, so a dropped child shows up as a wave-seat-mismatch. Restated here
        # because the check being elsewhere is not the same as the property being covered.
        if not failed:
            escalate(3)
            problem(
                f"{ledger_path}: {label}: wave-partial-without-failure — declared partial but "
                f"every child succeeded. Either a child was ERASED from children[] to hide a "
                f"failure, or the state is mislabelled; both matter, because erasure is cheaper "
                f"than fabrication"
            )
    elif state == "parent-interrupted":
        parent_obj = w.get("parent") or {}
        if parent_obj.get("interrupted") is not True:
            escalate(3)
            problem(
                f"{ledger_path}: {label}: wave-interrupt-unattested — declared "
                f"parent-interrupted but parent.interrupted is not literally true"
            )
        elif parent_obj.get("ended_at"):
            escalate(3)
            problem(
                f"{ledger_path}: {label}: wave-interrupt-contradicted — declared "
                f"parent-interrupted but parent.ended_at is present; a parent that recorded its "
                f"own end was not interrupted before finalizing"
            )
        else:
            print(
                f"verify-dispatch-wave: {label}: PARENT-INTERRUPTED — the parent did not reach "
                f"finalize, recovered from the durable pre-finalization record. Artifacts are "
                f"preserved; this is NOT partial and can never be concurrent"
            )
    elif state == "authorized-sequential":
        if not all_have_caveat:
            escalate(3)
            problem(
                f"{ledger_path}: {label}: sequential-caveat-missing — declared "
                f"authorized-sequential but not every child carries a non-empty "
                f"sequential_dispatch_caveat.reason"
            )
            continue
        print(
            f"verify-dispatch-wave: {label}: AUTHORIZED-SEQUENTIAL — "
            f"{len(child_windows)} seats, every seat caveat-attested"
        )
    elif state == "one-seat-retry":
        print(
            f"verify-dispatch-wave: {label}: ONE-SEAT-RETRY — single seat "
            f"{expected_seats[0]} re-dispatched {len(child_windows)}×"
        )
    else:  # legacy-unknown
        print(
            f"verify-dispatch-wave: {label}: LEGACY-UNKNOWN (advisory) — "
            f"pre-feature wave; concurrency not mechanically asserted"
        )

    # Optional receipt reconciliation.
    #
    # POST-BOARD CORRECTION (maintainer falsification pass, 2026-07-26) — the
    # laundering-class defect this block used to contain. Capture ids were
    # reconciled by SET MEMBERSHIP (`cap not in receipt_caps`) and the timing
    # cross-check indexed children with `by_cap[cap] = c`, which SILENTLY
    # OVERWROTE duplicates. Consequence, reproduced by the maintainer: a ledger
    # declaring two overlapping children (peer/codex and adversarial/glm) that
    # share ONE capture id, against a receipts inventory holding ONE receipt,
    # exited 0 with "CONCURRENT proven — 2 seats overlap" and "receipts
    # reconciled (1 receipt(s))". ONE RECEIPT CERTIFIED TWO SEATS — in #246's
    # own verifier, whose entire purpose is to stop a seat count from resting on
    # its author's declaration.
    #
    # The reconciliation is now an EXACT ONE-TO-ONE MATCH over non-empty capture
    # ids: unique on the ledger side, unique on the receipt side, equal
    # cardinality, and for each matched pair every one of batch id (established
    # by the grouping), role, family, started_at and ended_at must agree. Any
    # duplicate, unmatched or disagreeing entry refuses the wave.
    #
    # Deliberately preserved: receipts carrying an EMPTY capture_id are still
    # tolerated and are excluded from the one-to-one matching — the pre-existing
    # legacy allowance that examples/dispatch-wave-fixtures/parent-window-
    # receipt-violation-receipts.yaml depends on. Such a receipt cannot certify
    # a seat precisely because it cannot be matched to one, and a `concurrent`
    # claim independently requires every CHILD to carry a non-empty capture_id.
    # It does still feed the parent-window receipt span below, which is the check
    # that fixture exists to fire.
    if receipts_path:
        wave_receipts = receipts_by_batch.get(bid, [])
        recon_ok = True

        def _cap_of(d):
            v = d.get("capture_id")
            return v.strip() if isinstance(v, str) else ""

        declared_caps = [_cap_of(c) for _, _, c in child_windows]
        receipt_caps = [_cap_of(r) for r in wave_receipts if isinstance(r.get("capture_id"), str)]

        # (i) UNIQUENESS, ledger side. One capture is one provider round-trip by
        # one seat, so two children sharing a capture id is either a copy-paste
        # error or a fabricated seat count. Either way it must not certify.
        child_by_cap = {}
        for _, _, c in child_windows:
            cap = _cap_of(c)
            if cap:
                child_by_cap.setdefault(cap, []).append(c)
        dup_children = sorted(cap for cap, v in child_by_cap.items() if len(v) > 1)
        if dup_children:
            escalate(3); recon_ok = False
            for cap in dup_children:
                seats = ", ".join(
                    f"{(c.get('role') or '?')}/{(c.get('family') or '?')}"
                    for c in child_by_cap[cap]
                )
                problem(
                    f"{ledger_path}: {label}: wave-duplicate-child-capture — capture_id "
                    f"{cap!r} is declared by {len(child_by_cap[cap])} children ({seats}) "
                    f"under batch {bid!r}; one capture is one provider round-trip by one "
                    f"seat and can certify AT MOST ONE seat. Give each seat its own "
                    f"capture_id, or do not claim it as a separate seat"
                )

        # (ii) UNIQUENESS, receipt side — otherwise the one-to-one match below
        # could be satisfied ambiguously by whichever duplicate was indexed last.
        receipt_by_cap = {}
        for r in wave_receipts:
            cap = _cap_of(r)
            if cap:
                receipt_by_cap.setdefault(cap, []).append(r)
        dup_receipts = sorted(cap for cap, v in receipt_by_cap.items() if len(v) > 1)
        if dup_receipts:
            escalate(3); recon_ok = False
            for cap in dup_receipts:
                problem(
                    f"{ledger_path}: {label}: wave-duplicate-receipt-capture — "
                    f"{len(receipt_by_cap[cap])} receipts under batch {bid!r} share "
                    f"capture_id {cap!r}; capture ids must be unique within a batch or "
                    f"the ledger-to-receipt match is ambiguous"
                )

        # (iii) EXACT ONE-TO-ONE over non-empty capture ids, both directions.
        for cap in sorted(set(child_by_cap) - set(receipt_by_cap)):
            escalate(3); recon_ok = False
            problem(
                f"{ledger_path}: {label}: wave-receipt-reconciliation — child "
                f"capture_id {cap!r} has no matching receipt under batch {bid!r}"
            )
        for cap in sorted(set(receipt_by_cap) - set(child_by_cap)):
            escalate(3); recon_ok = False
            problem(
                f"{ledger_path}: {label}: wave-receipt-reconciliation — receipt "
                f"capture_id {cap!r} under batch {bid!r} is not a declared child"
            )

        # (iv) CARDINALITY. With (i)-(iii) holding this is implied, but it is the
        # assertion that actually states the invariant #246 needs — N seats
        # require N receipts — so it is checked explicitly rather than inferred.
        n_child_caps = len([c for c in declared_caps if c])
        n_receipt_caps = len([c for c in receipt_caps if c])
        if n_child_caps != n_receipt_caps:
            escalate(3); recon_ok = False
            problem(
                f"{ledger_path}: {label}: wave-receipt-cardinality — {n_child_caps} "
                f"declared child capture(s) but {n_receipt_caps} receipt capture(s) "
                f"under batch {bid!r}; a wave of N seats requires N distinct receipts, "
                f"one per seat — no receipt may certify more than one seat"
            )

        # (v) FIELD AGREEMENT per matched pair — role and family as well as the
        # timestamps. Without role/family a pair could match on capture id while
        # the receipt attests a DIFFERENT seat than the ledger claims for it.
        #
        # ROUND-2 POST-BOARD CORRECTION (maintainer falsification pass,
        # 2026-07-26, P1-C) — "EXACT" MAY NOT TREAT ABSENCE AS AGREEMENT.
        #
        # THE DEFECT: both comparisons below were guarded by "only if BOTH sides
        # are present" (`if lv and rv and ...` / `if lv is not None and rv is not
        # None and ...`). A receipt that retained its batch id and capture id but
        # OMITTED role, family, started_at and ended_at therefore matched
        # one-to-one, satisfied cardinality, disagreed with nothing, and the
        # maintainer drove a proven-concurrent ledger with distinct captures to
        # exit 0 with "CONCURRENT proven", "receipts reconciled" and "OK". A
        # capture-id stub was certifying a seat AND its overlap window.
        #
        # THE RULE NOW: a receipt that is offered as the independent evidence for
        # a declared capture must actually ATTEST something. Every matched
        # receipt must carry role, family, started_at and ended_at as NON-EMPTY
        # and — for the timestamps — PARSEABLE values; only then are they
        # compared, and the comparison is unconditional. Each field is checked
        # individually so a partial regression cannot hide behind the others.
        #
        # Scope note, deliberate: this requirement applies to receipts that
        # MATCHED a declared child capture, i.e. the ones actually being used as
        # certification. The pre-existing legacy tolerance for receipts carrying
        # an EMPTY capture_id (excluded from matching above, and unable to certify
        # any seat precisely because they cannot be matched) is unchanged.
        _REQUIRED_RECEIPT_FIELDS = ("role", "family", "started_at", "ended_at")
        for cap in sorted(set(child_by_cap) & set(receipt_by_cap)):
            if len(child_by_cap[cap]) != 1 or len(receipt_by_cap[cap]) != 1:
                continue  # already refused as a duplicate in (i)/(ii)
            c = child_by_cap[cap][0]
            r = receipt_by_cap[cap][0]
            # (v-a) COMPLETENESS of the certifying receipt. Missing, blank or
            # unparseable is a refusal in its own right, per field.
            incomplete = False
            for field in _REQUIRED_RECEIPT_FIELDS:
                rv_raw = r.get(field)
                present = isinstance(rv_raw, str) and rv_raw.strip() != ""
                if not present and rv_raw is not None and not isinstance(rv_raw, str):
                    # A non-string scalar (e.g. a YAML-native timestamp) still
                    # counts as present; only timestamps must additionally parse.
                    present = True
                if not present:
                    escalate(3); recon_ok = False
                    incomplete = True
                    problem(
                        f"{ledger_path}: {label}: wave-receipt-field-absent — capture "
                        f"{cap!r}: the matched receipt omits (or blanks) {field!r}; a "
                        f"receipt that carries only a batch/capture id attests no seat "
                        f"and no overlap window, so it cannot certify the child the "
                        f"ledger declares for this capture. Every matched receipt must "
                        f"carry non-empty role, family, started_at and ended_at"
                    )
                    continue
                if field in ("started_at", "ended_at") and to_dt(rv_raw) is None:
                    escalate(3); recon_ok = False
                    incomplete = True
                    problem(
                        f"{ledger_path}: {label}: wave-receipt-field-unparseable — "
                        f"capture {cap!r}: the matched receipt's {field}={rv_raw!r} is "
                        f"not a parseable timestamp, so it cannot corroborate the "
                        f"overlap window the ledger claims for this capture"
                    )
            if incomplete:
                continue
            # (v-b) AGREEMENT, now unconditional: both sides are known present.
            for field in ("role", "family"):
                lv = c.get(field)
                rv = r.get(field)
                lv = lv.strip() if isinstance(lv, str) else ""
                rv = rv.strip() if isinstance(rv, str) else ""
                if lv != rv:
                    escalate(3); recon_ok = False
                    problem(
                        f"{ledger_path}: {label}: wave-receipt-seat-mismatch — capture "
                        f"{cap!r} {field} ledger={lv!r} != receipt={rv!r}; the receipt "
                        f"attests a different seat than the ledger declares for this "
                        f"capture, so it cannot certify it"
                    )
            for field in ("started_at", "ended_at"):
                lv = to_dt(c.get(field))
                rv = to_dt(r.get(field))
                if lv is None:
                    # The LEDGER side is missing/unparseable. A `concurrent`
                    # claim already requires usable child windows upstream; for
                    # any other state this stays advisory rather than inventing
                    # a new refusal class here.
                    continue
                if lv != rv:
                    escalate(3); recon_ok = False
                    problem(
                        f"{ledger_path}: {label}: wave-receipt-timing-mismatch — "
                        f"capture {cap!r} {field} ledger={lv.isoformat()} != "
                        f"receipt={rv.isoformat()}"
                    )
        # PARENT WINDOW vs RECEIPT evidence (P2-3). The envelope above compared
        # parent.started_at/ended_at only against child timestamps from the same
        # ledger author. Re-check it against RECEIPT-derived windows: the parent
        # cannot claim to have started after — or finished before — evidence
        # written by the seat processes it launched.
        receipt_starts = [to_dt(r.get("started_at")) for r in wave_receipts]
        receipt_ends = [to_dt(r.get("ended_at")) for r in wave_receipts]
        receipt_starts = [v for v in receipt_starts if v is not None]
        receipt_ends = [v for v in receipt_ends if v is not None]
        if receipt_starts and receipt_ends:
            r_min = min(receipt_starts)
            r_max = max(receipt_ends)
            if ps > r_min or pe < r_max:
                escalate(3); recon_ok = False
                problem(
                    f"{ledger_path}: {label}: wave-parent-window-receipt-violation — "
                    f"parent [{ps.isoformat()},{pe.isoformat()}] does not envelope the "
                    f"RECEIPT-derived child span [{r_min.isoformat()},{r_max.isoformat()}]; "
                    f"the parent window is self-declared and must at least be consistent "
                    f"with evidence it did not author"
                )
            else:
                print(
                    f"verify-dispatch-wave: {label}: parent window corroborated against "
                    f"receipt-derived child span [{r_min.isoformat()},{r_max.isoformat()}]"
                )
        elif state == "concurrent":
            escalate(3); recon_ok = False
            problem(
                f"{ledger_path}: {label}: wave-parent-window-uncorroborated — no receipt "
                f"under batch {bid!r} carries usable started_at/ended_at, so the parent "
                f"window rests entirely on the ledger author's own declaration"
            )
        if recon_ok:
            print(f"verify-dispatch-wave: {label}: receipts reconciled ({len(wave_receipts)} receipt(s))")

    if rc == 0:
        total_ok += 1

if rc == 0:
    print(f"verify-dispatch-wave: OK ({total_ok}/{len(waves)} wave(s) truthful)")
elif rc == 3:
    print("verify-dispatch-wave: WAVE-STATE=untruthful (nonzero) — see stderr", file=sys.stderr)
raise SystemExit(rc)
PY
