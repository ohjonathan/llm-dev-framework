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
#   * optional reconciliation against a receipts inventory (--receipts): every
#     declared child must have a matching receipt (batch id + capture id +
#     timestamps) and vice-versa.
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

here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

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

VALID_STATES = {"concurrent", "authorized-sequential", "one-seat-retry", "legacy-unknown"}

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
        print(
            f"verify-dispatch-wave: {label}: CONCURRENT proven — {len(child_windows)} "
            f"seats overlap on [{latest_start.isoformat()},{earliest_end.isoformat()}]"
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
    if receipts_path:
        wave_receipts = receipts_by_batch.get(bid, [])
        recon_ok = True
        declared_caps = []
        for _, _, c in child_windows:
            cap = (c.get("capture_id") or "").strip() if isinstance(c.get("capture_id"), str) else ""
            declared_caps.append(cap)
        receipt_caps = [
            (r.get("capture_id") or "").strip()
            for r in wave_receipts
            if isinstance(r.get("capture_id"), str)
        ]
        for cap in declared_caps:
            if cap and cap not in receipt_caps:
                escalate(3); recon_ok = False
                problem(
                    f"{ledger_path}: {label}: wave-receipt-reconciliation — child "
                    f"capture_id {cap!r} has no matching receipt under batch {bid!r}"
                )
        for cap in receipt_caps:
            if cap and cap not in declared_caps:
                escalate(3); recon_ok = False
                problem(
                    f"{ledger_path}: {label}: wave-receipt-reconciliation — receipt "
                    f"capture_id {cap!r} under batch {bid!r} is not a declared child"
                )
        # Timing cross-check for matched captures.
        by_cap = {}
        for _, _, c in child_windows:
            cap = (c.get("capture_id") or "").strip() if isinstance(c.get("capture_id"), str) else ""
            if cap:
                by_cap[cap] = c
        for r in wave_receipts:
            cap = (r.get("capture_id") or "").strip() if isinstance(r.get("capture_id"), str) else ""
            c = by_cap.get(cap)
            if not c:
                continue
            for field in ("started_at", "ended_at"):
                lv = to_dt(c.get(field))
                rv = to_dt(r.get(field))
                if lv is not None and rv is not None and lv != rv:
                    escalate(3); recon_ok = False
                    problem(
                        f"{ledger_path}: {label}: wave-receipt-timing-mismatch — "
                        f"capture {cap!r} {field} ledger={lv.isoformat()} != "
                        f"receipt={rv.isoformat()}"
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
