#!/usr/bin/env bash
# verify-circuit-breaker.sh — validate review_rounds schema and report
# per-(phase[,role,family]) circuit-breaker state on a manifest-shaped YAML.
#
# STAGNATION rule (v1.2+): for any tuple with ≥2 rounds, the classic CB
# reports a "fire" when round N+1's preserved_blocker_ids OVERLAPS round
# N's (same blockers cycling = stagnation). A fire is a REPORTED state
# (exit 0) that the orchestrator acts on — not an exit failure.
#
# BOUND rule (V2-I228 / #228): the stagnation rule alone cannot detect an
# UNBOUNDED new-blocker treadmill — a review loop that surfaces ALL-NEW
# blocker IDs every round has zero overlap and was therefore mislabeled
# "quiescent / converging" forever, letting diminishing-value iterations
# masquerade as progress. This verifier enforces THREE machine-actionable
# bounds:
#
#   * review-cycle budget — completed review cycles per (phase, role,
#     family) tuple (default 3, the playbook 3-round ceiling; "no Round
#     4"). New blocker IDs CANNOT reset it: the counter is the number of
#     recorded rounds, not a function of which IDs changed.
#   * attempt budget — completed cycles + failed_calls + aborted_calls +
#     no_verdict_attempts per tuple (default 2 × review-cycle budget).
#   * TREADMILL budget (B.1 correction, 2026-07-25) — the per-tuple
#     counters above are keyed on (phase, role, family), so ROTATING the
#     tuple key resets them: the B.1 peer seat demonstrated one
#     semantically identical blocker renamed and re-assigned successively
#     to B.1 → B.2 → D.2 → D.5 → E.1, five one-round tuples, each
#     "within budget / next dispatch permitted", exit 0. The treadmill
#     budget closes that: it counts CONSECUTIVE UNRESOLVED REVIEW CYCLES
#     DELIVERABLE-WIDE, with phase/role/family NOT in the key, so no
#     rotation of any of those dimensions can reset it.
#       - a review cycle is a (phase, round) group (sibling seats of the
#         same round collapse into ONE cycle — a 2-seat round is not 2
#         cycles);
#       - a cycle is UNRESOLVED if any of its entries still carries
#         preserved_blocker_ids;
#       - the counter is the TRAILING run of unresolved cycles in document
#         order. A CONVERGED cycle (every entry 0 unresolved) RESETS it to
#         zero, so legitimate multi-phase progress — converge B.1, move to
#         B.2, converge, move to D.2 — never accumulates. Only an
#         unresolved loop that never converges accumulates, which is
#         exactly the treadmill #228 exists to bound.
#       - default budget = review_cycle_budget; override with
#         circuit_breaker.treadmill_cycle_budget.
#       - a SECOND treadmill counter bounds seat fan-out inside the streak:
#         sibling seats collapse into one cycle (correctly — a 2-seat round
#         is one round), so a rotation that never advances the round number
#         and instead rotates role/family forever would sit at one cycle.
#         treadmill_attempt_budget bounds the streak's total seat-attempts
#         (entries + failed/aborted/no-verdict calls); default
#         treadmill_cycle_budget × review_cycle_budget (9 by default), which
#         leaves an ordinary 3-or-4-seat board with two unresolved rounds
#         inside budget while an unbounded seat rotation exhausts.
#
# A tuple whose LATEST round has zero preserved_blocker_ids has CONVERGED
# (clean terminal) and is never exhausted. A tuple at/over budget whose
# latest round still carries unresolved blockers is EXHAUSTED — a NONZERO,
# machine-actionable terminal state (do NOT dispatch again; escalate).
#
# WHERE THE BOUND BINDS (claim scope — B.1 correction). This script is a
# pure analyzer: it reads YAML, prints state, and exits. By itself it
# spends nothing and blocks nothing. The bound becomes PRE-SPEND only at
# the enforcement point in the dispatch wrapper: dispatch-family-review.sh
# runs this verifier in --gate mode BEFORE the provider invocation and
# REFUSES to dispatch (exit 3) when the gated scope is exhausted (see
# `--circuit-breaker-manifest` / `--manifest` there).
#
# SCOPE OF THAT GATE (D.2 correction, codex P1 — the manifest is NOT
# optional). Declaring a governing manifest is MANDATORY on a REVIEW
# DISPATCH: any wrapper invocation that declares --phase, or that appends a
# strict-P3 lifecycle receipt via --append-receipt. Supplying neither
# manifest flag on one is a usage error (exit 64) raised before any provider
# call AND before the provider binary is executed locally at all. It used to
# print `CB-GATE=not-enforced` and dispatch anyway, which made this budget
# caller-optional: any caller could decline the bound, deliberately or
# through stale orchestration that never learned the flag. Visibility is not
# enforcement — a bound a caller can silently decline is not a bound.
#
# The ONE manifestless class is NON-REVIEW-DISPATCH (no --phase and no
# --append-receipt): it has no phase, no round and no receipt, so no
# review-cycle tuple exists for this budget to bound. It cannot be used BY a
# review dispatch, because --append-receipt requires --phase and --phase
# requires a governing manifest — so no manifestless invocation can emit a
# strict-P3 receipt or occupy a receipt-bound review-board seat.
#
# The bound remains only as honest as the manifest: an operator with write
# access who deletes past review_rounds entries, raises a declared budget,
# or names a manifest recording no history reduces it. There is no signature
# or hash chain over review_rounds; that tamper class is NOT addressed here
# and must NOT be represented downstream as tamper-evident proof. What the
# correction removes is SILENT omission — a caller must now name a governing
# file, and the path it names is printed alongside CB-GATE=passed.
#
# Optional schema (all backward compatible; omit for legacy behavior):
#   circuit_breaker:
#     review_cycle_budget: 3          # int ≥1 (default 3)
#     attempt_budget: 6               # int ≥1 (default 2×review_cycle_budget)
#     treadmill_cycle_budget: 3       # int ≥1 (default review_cycle_budget)
#     treadmill_attempt_budget: 9     # int ≥1 (default treadmill × cycle budget)
#     human_override:                 # AT MOST ONE mapping
#       authorized_by: "operator-2026-07-24"   # required non-empty
#       reason: "one narrow, attributable extension"  # required non-empty
#       grants_additional_cycles: 1   # int, 1..review_cycle_budget (CAPPED)
#       applies_to:                   # REQUIRED — exactly ONE tuple
#         phase: "B.1"                #   required non-empty
#         role: "peer"                #   optional (default: any role)
#         family: "codex"             #   optional (default: any family)
#       authorized_at_completed_cycles: 3   # REQUIRED int ≥1 — the tuple's
#                                     # recorded cycle count when the override
#                                     # was authorized. The grant window is
#                                     # [n, n+grants); once the tuple records
#                                     # n+grants cycles the verifier itself
#                                     # retires the override (non-renewing IN
#                                     # STATE — rerunning the verifier against
#                                     # the same manifest can never re-grant).
#       consumed: false               # true => already spent (grants 0)
#   review_rounds:
#     - phase: "B.1"
#       role: "peer"                  # optional; default "" (phase-only tuple)
#       family: "gemini"              # optional; default ""
#       round: 1
#       preserved_blocker_ids: [...]
#       failed_calls: 0               # optional int ≥0
#       aborted_calls: 0              # optional int ≥0
#       no_verdict_attempts: 0        # optional int ≥0
#
# Usage:
#   verify-circuit-breaker.sh [paths...]
#   verify-circuit-breaker.sh --gate-phase B.1 [--gate-role peer]
#                             [--gate-family codex]
#                             [--durable-attempts <n>] <manifest>
#
# --durable-attempts <n> (gate mode only; ROUND-2 post-board correction P1-B):
# the number of attempts CANONICAL DURABLE HISTORY records for the gated seat,
# including FAILED / ABORTED / NO-VERDICT attempts that wrote no receipt and
# therefore never appear in review_rounds. It is a FLOOR on the attempt count,
# never a substitute for the manifest's own accounting, so omitting it leaves
# every code path byte-identical to before. The wrapper reconciles the count from
# its canonical spend ledger + committed receipt inventory + result ledger; see
# scripts/dispatch-family-review.sh (CB-BIND). Exhaustion on this bound reports
# `CB-STATE=exhausted scope=durable-attempts reason=attempt-budget
# source=canonical-durable-history`.
#
# --gate-phase enables GATE mode (used by the wrapper's pre-spend gate):
# exit 3 is driven ONLY by (a) the deliverable-wide treadmill bound, or
# (b) exhaustion of a tuple that covers the gated (phase, role, family) —
# a tuple declared phase-only covers every seat in that phase. Exhaustion
# of an unrelated tuple is still reported but does not block the gated
# dispatch. Schema/read failures still fail closed (1/2).
#
# GATE mode also emits the GOVERNED BUDGET REPORT — one machine-readable
# `CB-BUDGET` line per manifest, on the PASS path as well as the blocked one
# (post-board correction 2026-07-26, P2-A: #228 asks for mandatory pre-dispatch
# budget reporting, and the wrapper previously printed only `CB-GATE=passed`,
# exposing no counters at all). Fields: cycles_used/cycles_limit,
# attempts_used/attempts_limit, unresolved_blockers, the deliverable-wide
# treadmill_used/treadmill_limit and treadmill_attempts_used/_limit that no
# per-tuple line exposes, recorded_rounds, a `state` token, and next_action.
# Where several tuples cover the gated seat (a phase-only tuple and a fully
# qualified one both can) the report names the TIGHTEST — highest cycles used —
# so it cannot flatter the caller. `state=no-history` / `no-history-for-this-seat`
# distinguish "nothing on record at all" from "history exists, none for this
# seat"; the wrapper treats a MISSING CB-BUDGET line as a gate defect and
# refuses rather than dispatching unreported.
#
# NOTE the division of labour with the wrapper: this script evaluates BUDGET
# only. Whether the manifest is the right manifest — identity-bound to the
# dispatched deliverable and reconciled against the append-only receipt history —
# is enforced in scripts/dispatch-family-review.sh (post-board P1-A,
# CB-GATE=unbound / CB-BIND=<reason>), because only the wrapper holds the
# dispatch intent and receipt inventory needed to make that comparison.
#
# Inputs: one or more YAML paths. Default (no args): the two bundled
# example manifests.
#
# Exit codes:
#   0  validation pass; CB state reported (a stagnation fire / converged /
#      quiescent is a state, not a failure).
#   1  schema violation (missing field, wrong type, bad round/budget/override).
#   2  missing dependency / unreadable file.
#   3  circuit-breaker EXHAUSTED — a bounded budget was reached with
#      unresolved blockers (machine-actionable: escalate, do not re-dispatch).

set -euo pipefail

here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
bundle="$(cd "$here/.." && pwd)"

gate_phase=""
gate_role=""
gate_family=""
durable_attempts=""
paths=()
while [[ $# -gt 0 ]]; do
  case "$1" in
    --gate-phase)  shift; gate_phase="${1:-}" ;;
    --gate-role)   shift; gate_role="${1:-}" ;;
    --gate-family) shift; gate_family="${1:-}" ;;
    # ROUND-2 POST-BOARD CORRECTION (maintainer falsification pass, 2026-07-26,
    # P1-B): the count of attempts the CALLER's canonical durable history records
    # for the gated seat, including FAILED / ABORTED / NO-VERDICT attempts that
    # wrote no receipt and therefore never reached review_rounds. Gate mode only.
    --durable-attempts) shift; durable_attempts="${1:-}" ;;
    -h|--help)
      grep '^#' "${BASH_SOURCE[0]}" | sed 's/^# \{0,1\}//'
      exit 0
      ;;
    --*)
      echo "verify-circuit-breaker: unknown argument: $1" >&2
      exit 1
      ;;
    *) paths+=("$1") ;;
  esac
  shift || true
done

if [[ -n "$gate_role$gate_family" && -z "$gate_phase" ]]; then
  echo "verify-circuit-breaker: --gate-role/--gate-family require --gate-phase" >&2
  exit 1
fi
if [[ -n "$durable_attempts" ]]; then
  if [[ -z "$gate_phase" ]]; then
    echo "verify-circuit-breaker: --durable-attempts requires --gate-phase" >&2
    exit 1
  fi
  if [[ ! "$durable_attempts" =~ ^[0-9]+$ ]]; then
    echo "verify-circuit-breaker: --durable-attempts must be a nonnegative integer: $durable_attempts" >&2
    exit 1
  fi
fi

if [[ ${#paths[@]} -eq 0 ]]; then
  paths=(
    "$bundle/manifest/example-manifest.yaml"
    "$bundle/manifest/example-user-facing-manifest.yaml"
  )
fi

if ! command -v python3 >/dev/null 2>&1; then
  echo "verify-circuit-breaker: python3 is required" >&2
  exit 2
fi

python3 - "$gate_phase" "$gate_role" "$gate_family" "${durable_attempts:-0}" "${paths[@]}" <<'PY'
import sys
import yaml
from collections import defaultdict, OrderedDict

gate_phase, gate_role, gate_family, durable_attempts_s = sys.argv[1:5]
paths = sys.argv[5:]
gate_mode = bool(gate_phase)
try:
    DURABLE_ATTEMPTS = max(0, int(durable_attempts_s))
except (TypeError, ValueError):
    DURABLE_ATTEMPTS = 0
if not gate_mode:
    DURABLE_ATTEMPTS = 0

overall_rc = 0            # 0 pass, 1 schema, 2 dep/read, 3 exhausted
total_rounds = 0
total_fires = 0
total_quiescent = 0
total_converged = 0
total_exhausted = 0
out_of_scope_exhausted = 0

DEFAULT_CYCLE_BUDGET = 3  # playbook 3-round ceiling ("no Round 4")


def escalate_rc(new):
    # Precedence: dep-read (2) and schema (1) dominate the exhausted state
    # (3) — a file we cannot trust must not silently report "exhausted".
    global overall_rc
    order = {0: 0, 3: 1, 1: 2, 2: 3}
    if order[new] > order[overall_rc]:
        overall_rc = new


def _nonneg_int(value):
    return isinstance(value, int) and not isinstance(value, bool) and value >= 0


def _pos_int(value):
    return isinstance(value, int) and not isinstance(value, bool) and value >= 1


def tuple_label(key):
    phase, role, family = key
    return phase if not (role or family) else f"{phase}[{role or '-'}/{family or '-'}]"


def gate_covers(key):
    """True when tuple `key` governs the gated (phase, role, family).

    A tuple that declares no role/family is phase-only and therefore covers
    every seat in that phase; a tuple that names a role/family covers only
    that seat.
    """
    phase, role, family = key
    if phase != gate_phase:
        return False
    if role and gate_role and role != gate_role:
        return False
    if family and gate_family and family != gate_family:
        return False
    return True


def validate_circuit_breaker_block(path, cb):
    """Return a budgets dict or None on a schema violation (sets rc=1).

    Enforces EXACTLY ONE attributable, CAPPED, SINGLE-TUPLE override whose
    grant window is pinned to recorded history (non-renewing in state).
    """
    if not isinstance(cb, dict):
        print(f"verify-circuit-breaker: {path}: circuit_breaker must be a mapping", file=sys.stderr)
        escalate_rc(1)
        return None
    ok = True
    cycle_budget = DEFAULT_CYCLE_BUDGET
    if "review_cycle_budget" in cb:
        if _pos_int(cb["review_cycle_budget"]):
            cycle_budget = cb["review_cycle_budget"]
        else:
            print(f"verify-circuit-breaker: {path}: circuit_breaker.review_cycle_budget must be integer ≥ 1", file=sys.stderr)
            ok = False
    attempt_budget = 2 * cycle_budget
    if "attempt_budget" in cb:
        if _pos_int(cb["attempt_budget"]):
            attempt_budget = cb["attempt_budget"]
        else:
            print(f"verify-circuit-breaker: {path}: circuit_breaker.attempt_budget must be integer ≥ 1", file=sys.stderr)
            ok = False
    treadmill_budget = cycle_budget
    if "treadmill_cycle_budget" in cb:
        if _pos_int(cb["treadmill_cycle_budget"]):
            treadmill_budget = cb["treadmill_cycle_budget"]
        else:
            print(f"verify-circuit-breaker: {path}: circuit_breaker.treadmill_cycle_budget must be integer ≥ 1", file=sys.stderr)
            ok = False
    treadmill_attempt_budget = treadmill_budget * cycle_budget
    if "treadmill_attempt_budget" in cb:
        if _pos_int(cb["treadmill_attempt_budget"]):
            treadmill_attempt_budget = cb["treadmill_attempt_budget"]
        else:
            print(f"verify-circuit-breaker: {path}: circuit_breaker.treadmill_attempt_budget must be integer ≥ 1", file=sys.stderr)
            ok = False

    override = None
    ov = cb.get("human_override")
    if ov is not None:
        # Exactly one override: a list of overrides is rejected outright —
        # the override is deliberately singular and non-renewing.
        if isinstance(ov, list):
            print(f"verify-circuit-breaker: {path}: circuit_breaker.human_override must be a single mapping, not a list (exactly one non-renewing override permitted)", file=sys.stderr)
            ok = False
        elif not isinstance(ov, dict):
            print(f"verify-circuit-breaker: {path}: circuit_breaker.human_override must be a mapping", file=sys.stderr)
            ok = False
        else:
            authorized_by = ov.get("authorized_by")
            reason = ov.get("reason")
            grants = ov.get("grants_additional_cycles")
            if not (isinstance(authorized_by, str) and authorized_by.strip()):
                print(f"verify-circuit-breaker: {path}: human_override.authorized_by must be a non-empty string (override must be attributable)", file=sys.stderr)
                ok = False
            if not (isinstance(reason, str) and reason.strip()):
                print(f"verify-circuit-breaker: {path}: human_override.reason must be a non-empty string (override must be narrow + attributable)", file=sys.stderr)
                ok = False
            # CAPPED: an uncapped grant is not a "narrow" extension — the
            # B.1 peer seat granted itself 1,000,000 cycles through this
            # field. One override may at most double the base ceiling.
            if not _pos_int(grants):
                print(f"verify-circuit-breaker: {path}: human_override.grants_additional_cycles must be integer ≥ 1", file=sys.stderr)
                ok = False
            elif grants > cycle_budget:
                print(
                    f"verify-circuit-breaker: {path}: human_override.grants_additional_cycles "
                    f"must be ≤ review_cycle_budget ({cycle_budget}) — a single narrow override "
                    f"may not grant {grants} cycles (uncapped grants defeat the bound)",
                    file=sys.stderr,
                )
                ok = False
            # SINGLE-TUPLE: without applies_to, one override block raised the
            # budget for EVERY tuple in the manifest (effect = N × grant).
            applies_to = ov.get("applies_to")
            ov_key = None
            if not isinstance(applies_to, dict):
                print(
                    f"verify-circuit-breaker: {path}: human_override.applies_to must be a mapping "
                    f"naming exactly one tuple (phase, optional role, optional family) — an "
                    f"override without a tuple scope broadcasts to every tuple in the manifest",
                    file=sys.stderr,
                )
                ok = False
            else:
                ov_phase = applies_to.get("phase")
                ov_role = applies_to.get("role", "") or ""
                ov_family = applies_to.get("family", "") or ""
                if not (isinstance(ov_phase, str) and ov_phase.strip()):
                    print(f"verify-circuit-breaker: {path}: human_override.applies_to.phase must be a non-empty string", file=sys.stderr)
                    ok = False
                elif not (isinstance(ov_role, str) and isinstance(ov_family, str)):
                    print(f"verify-circuit-breaker: {path}: human_override.applies_to.role/family must be strings", file=sys.stderr)
                    ok = False
                else:
                    ov_key = (ov_phase, ov_role, ov_family)
            # NON-RENEWING IN STATE: the grant window is pinned to recorded
            # history, so the verifier retires the override itself instead of
            # trusting operator bookkeeping on `consumed`.
            authorized_at = ov.get("authorized_at_completed_cycles")
            if not _pos_int(authorized_at):
                print(
                    f"verify-circuit-breaker: {path}: human_override.authorized_at_completed_cycles "
                    f"must be integer ≥ 1 (the tuple's recorded cycle count at authorization; it "
                    f"pins the grant window so a re-run cannot re-grant)",
                    file=sys.stderr,
                )
                ok = False
            consumed = ov.get("consumed", False)
            if not isinstance(consumed, bool):
                print(f"verify-circuit-breaker: {path}: human_override.consumed must be a boolean", file=sys.stderr)
                ok = False
            if ok:
                override = {
                    "key": ov_key,
                    "grants": grants,
                    "authorized_at": authorized_at,
                    "consumed": consumed,
                    "authorized_by": authorized_by,
                }
    if not ok:
        escalate_rc(1)
        return None
    return {
        "cycle_budget": cycle_budget,
        "attempt_budget": attempt_budget,
        "treadmill_budget": treadmill_budget,
        "treadmill_attempt_budget": treadmill_attempt_budget,
        "override": override,
    }


for path in paths:
    try:
        with open(path) as f:
            m = yaml.safe_load(f)
    except FileNotFoundError:
        print(f"verify-circuit-breaker: {path}: file not readable", file=sys.stderr)
        escalate_rc(2)
        continue

    m = m or {}
    cb_block = m.get("circuit_breaker")
    if cb_block is not None:
        budgets = validate_circuit_breaker_block(path, cb_block)
        if budgets is None:
            continue
    else:
        budgets = {
            "cycle_budget": DEFAULT_CYCLE_BUDGET,
            "attempt_budget": 2 * DEFAULT_CYCLE_BUDGET,
            "treadmill_budget": DEFAULT_CYCLE_BUDGET,
            "treadmill_attempt_budget": DEFAULT_CYCLE_BUDGET * DEFAULT_CYCLE_BUDGET,
            "override": None,
        }
    cycle_budget = budgets["cycle_budget"]
    attempt_budget = budgets["attempt_budget"]
    treadmill_budget = budgets["treadmill_budget"]
    treadmill_attempt_budget = budgets["treadmill_attempt_budget"]
    override = budgets["override"]

    # POST-BOARD CORRECTION (maintainer falsification pass, 2026-07-26, P2-A):
    # accumulator for the GATED tuple's counters, so gate mode can REPORT the
    # budget it just evaluated instead of only saying "passed". #228 asks for
    # mandatory pre-dispatch budget reporting; a bare CB-GATE=passed exposed no
    # used/limit counters, no attempt count and no blocker count, so an operator
    # could not tell a first round from the last one before it halts.
    gate_budget = None

    # ROUND-2 POST-BOARD CORRECTION (maintainer falsification pass, 2026-07-26,
    # P1-B) — DURABLE ATTEMPTS EXHAUST THE ATTEMPT BUDGET.
    #
    # THE DEFECT: attempts were counted ONLY from review_rounds' optional
    # failed_calls / aborted_calls / no_verdict_attempts fields. Real failed
    # dispatches write no receipt and never reach review_rounds, so the
    # maintainer ran three same-seat malformed-artifact dispatches that each
    # passed the pre-spend gate reporting attempts_used=0 and ran the provider.
    # #228 explicitly requires failed, aborted and no-verdict attempts to reach a
    # machine-actionable boundary; a success-only inventory cannot enforce one.
    #
    # The wrapper reconciles those attempts from canonical durable history and
    # passes the count here. It is folded in as a FLOOR (max), never a
    # substitute — a manifest that declares MORE attempts than durable evidence
    # shows still governs, so this can only tighten the bound, and with
    # --durable-attempts absent every code path below is byte-identical to before.
    def durable_attempt_block(path, eff_budget, label):
        """Refuse when durable attempts alone have reached the attempt budget."""
        if not gate_mode or DURABLE_ATTEMPTS < eff_budget:
            return False
        escalate_rc(3)
        print(
            f"verify-circuit-breaker: {path}: CB-STATE=exhausted scope=durable-attempts "
            f"tuple={label} reason=attempt-budget "
            f"durable_attempts={DURABLE_ATTEMPTS} attempt_budget={eff_budget} "
            f"source=canonical-durable-history gated=yes "
            f"action=escalate-do-not-redispatch",
            file=sys.stderr,
        )
        print(
            f"verify-circuit-breaker: {path}: durable attempt bound — canonical "
            f"durable history records {DURABLE_ATTEMPTS} attempt(s) for this seat against "
            f"a budget of {eff_budget}. Failed, aborted and no-verdict attempts write no "
            f"receipt but DO consume the attempt budget (V2-I228 / #228, P1-B)",
            file=sys.stderr,
        )
        return True

    gated_label = f"{gate_phase}[{gate_role or '-'}/{gate_family or '-'}]" if gate_mode else ""

    rounds = m.get("review_rounds") or []
    if not rounds:
        print(f"verify-circuit-breaker: {path}: no review_rounds declared (no-op, OK)")
        if gate_mode:
            # A history-less manifest is NOT a history-less seat: durable
            # evidence of prior attempts is still authoritative here.
            # No review_rounds means no override window can be evaluated (a
            # human override is scoped to a recorded round range), so the raw
            # declared budget IS the effective one here.
            _eff_ab = attempt_budget
            _blocked = durable_attempt_block(path, _eff_ab, gated_label)
            # Still emit a report line: "no history" is itself the budget state
            # the caller needs to see before spending.
            print(
                f"verify-circuit-breaker: {path}: CB-BUDGET "
                f"tuple={gate_phase}[{gate_role or '-'}/{gate_family or '-'}] "
                f"cycles_used=0 cycles_limit={cycle_budget} "
                f"attempts_used={DURABLE_ATTEMPTS} attempts_limit={_eff_ab} "
                f"durable_attempts={DURABLE_ATTEMPTS} "
                f"unresolved_blockers=0 "
                f"treadmill_used=0 treadmill_limit={treadmill_budget} "
                f"treadmill_attempts_used=0 "
                f"treadmill_attempts_limit={treadmill_attempt_budget} "
                f"recorded_rounds=0 "
                f"state={'exhausted:attempt-budget' if _blocked else 'no-history'} "
                f"next_action="
                f"{'escalate-do-not-redispatch' if _blocked else 'dispatch-permitted'}"
            )
        continue

    # Schema validation: each entry must have phase, round, preserved_blocker_ids;
    # the optional attempt-accounting counters must be nonnegative integers.
    schema_ok = True
    for i, entry in enumerate(rounds):
        if not isinstance(entry, dict):
            print(f"verify-circuit-breaker: {path}: review_rounds[{i}] is not a mapping", file=sys.stderr)
            escalate_rc(1)
            schema_ok = False
            continue
        missing = [k for k in ("phase", "round", "preserved_blocker_ids") if k not in entry]
        if missing:
            print(
                f"verify-circuit-breaker: {path}: review_rounds[{i}] missing required field(s) {missing}",
                file=sys.stderr,
            )
            escalate_rc(1)
            schema_ok = False
            continue
        if not isinstance(entry["round"], int) or isinstance(entry["round"], bool) or entry["round"] < 1:
            print(
                f"verify-circuit-breaker: {path}: review_rounds[{i}] round must be integer ≥ 1 (got {entry['round']!r})",
                file=sys.stderr,
            )
            escalate_rc(1)
            schema_ok = False
        if not isinstance(entry["preserved_blocker_ids"], list):
            print(
                f"verify-circuit-breaker: {path}: review_rounds[{i}] preserved_blocker_ids must be list (got {type(entry['preserved_blocker_ids']).__name__})",
                file=sys.stderr,
            )
            escalate_rc(1)
            schema_ok = False
            continue
        for j, bid in enumerate(entry["preserved_blocker_ids"]):
            if not isinstance(bid, str):
                print(
                    f"verify-circuit-breaker: {path}: review_rounds[{i}].preserved_blocker_ids[{j}] must be string",
                    file=sys.stderr,
                )
                escalate_rc(1)
                schema_ok = False
        for counter in ("failed_calls", "aborted_calls", "no_verdict_attempts"):
            if counter in entry and not _nonneg_int(entry[counter]):
                print(
                    f"verify-circuit-breaker: {path}: review_rounds[{i}].{counter} must be integer ≥ 0 (got {entry[counter]!r})",
                    file=sys.stderr,
                )
                escalate_rc(1)
                schema_ok = False
        for opt in ("role", "family"):
            if opt in entry and not isinstance(entry[opt], str):
                print(
                    f"verify-circuit-breaker: {path}: review_rounds[{i}].{opt} must be a string",
                    file=sys.stderr,
                )
                escalate_rc(1)
                schema_ok = False

    if not schema_ok:
        continue

    # Group by (phase, role, family) tuple, order by round.
    by_tuple = defaultdict(list)
    for entry in rounds:
        key = (entry["phase"], (entry.get("role") or ""), (entry.get("family") or ""))
        by_tuple[key].append(entry)

    # The override's applies_to must name a tuple the manifest records, and
    # its authorized_at point must not be in that tuple's future — a grant
    # pinned to history that does not exist is not attributable to anything.
    if override is not None and override["key"] is not None:
        ov_key = override["key"]
        recorded = len(by_tuple.get(ov_key, []))
        if recorded == 0:
            print(
                f"verify-circuit-breaker: {path}: human_override.applies_to "
                f"{tuple_label(ov_key)} names a tuple with no recorded review_rounds",
                file=sys.stderr,
            )
            escalate_rc(1)
            continue
        if override["authorized_at"] > recorded:
            print(
                f"verify-circuit-breaker: {path}: human_override.authorized_at_completed_cycles="
                f"{override['authorized_at']} exceeds the {recorded} cycle(s) recorded for "
                f"{tuple_label(ov_key)} — an override cannot be authorized against unrecorded history",
                file=sys.stderr,
            )
            escalate_rc(1)
            continue

    # --- Per-tuple effective budgets. The override raises the budget of the
    # ONE tuple it names and no other (it used to raise every tuple's), and
    # only inside its pinned window [n, n+grants). ---
    tuple_delta = {}
    override_note = None
    if override is not None:
        ov_key = override["key"]
        recorded = len(by_tuple.get(ov_key, []))
        grants = override["grants"]
        n = override["authorized_at"]
        if override["consumed"]:
            override_note = (
                f"verify-circuit-breaker: {path}: human_override already consumed — "
                f"non-renewing, grants 0 additional cycles"
            )
        elif recorded >= n + grants:
            # Verifier-enforced non-renewal: the window closed in recorded
            # history, so re-running this verifier can never re-grant it.
            override_note = (
                f"verify-circuit-breaker: {path}: human_override SPENT — grant window "
                f"[{n},{n + grants}) closed by recorded history ({recorded} cycle(s) on "
                f"{tuple_label(ov_key)}); grants 0 further cycles (non-renewing in state)"
            )
        else:
            delta = max(0, (n + grants) - cycle_budget)
            if delta == 0:
                override_note = (
                    f"verify-circuit-breaker: {path}: human_override authorized at "
                    f"{n} cycle(s) — inside the base budget ({cycle_budget}); no effect"
                )
            else:
                tuple_delta[ov_key] = delta
                override_note = (
                    f"verify-circuit-breaker: {path}: human override active for tuple "
                    f"{tuple_label(ov_key)} ONLY — budgets raised by {delta} "
                    f"(cycle {cycle_budget}→{cycle_budget + delta}, attempt "
                    f"{attempt_budget}→{attempt_budget + delta}), window [{n},{n + grants})"
                )
    if override_note:
        print(override_note)

    # --- TREADMILL accounting (deliverable-wide; phase/role/family are NOT
    # in the key, so rotating any of them cannot reset it). ---
    cycle_groups = OrderedDict()
    for entry in rounds:
        gkey = (entry["phase"], entry["round"])
        cycle_groups.setdefault(gkey, []).append(entry)
    group_seq = [
        (gkey, any(len(e["preserved_blocker_ids"]) > 0 for e in entries), entries)
        for gkey, entries in cycle_groups.items()
    ]
    streak = []
    for gkey, unresolved, entries in reversed(group_seq):
        if not unresolved:
            break
        streak.append((gkey, entries))
    streak.reverse()
    treadmill_cycles = len(streak)
    streak_tuples = sorted({
        (e["phase"], (e.get("role") or ""), (e.get("family") or ""))
        for _, entries in streak
        for e in entries
    })
    treadmill_attempts = 0
    for _, entries in streak:
        for e in entries:
            treadmill_attempts += 1
            treadmill_attempts += e.get("failed_calls", 0) or 0
            treadmill_attempts += e.get("aborted_calls", 0) or 0
            treadmill_attempts += e.get("no_verdict_attempts", 0) or 0
    # The override extends the treadmill bound ONLY when the entire trailing
    # streak belongs to the single tuple it names — otherwise a one-tuple
    # grant would silently buy a multi-tuple rotation.
    eff_treadmill_budget = treadmill_budget
    eff_treadmill_attempt_budget = treadmill_attempt_budget
    if tuple_delta and streak_tuples and set(streak_tuples) == set(tuple_delta):
        delta_only = list(tuple_delta.values())[0]
        eff_treadmill_budget = treadmill_budget + delta_only
        eff_treadmill_attempt_budget = treadmill_attempt_budget + delta_only

    for key, entries in sorted(by_tuple.items(), key=lambda kv: kv[0]):
        label = tuple_label(key)
        entries.sort(key=lambda e: e["round"])

        # Detect duplicate round numbers within a tuple.
        seen_rounds = set()
        dupes = set()
        for e in entries:
            if e["round"] in seen_rounds:
                dupes.add(e["round"])
            seen_rounds.add(e["round"])
        if dupes:
            print(
                f"verify-circuit-breaker: {path}: tuple {label} has duplicate round numbers {sorted(dupes)}",
                file=sys.stderr,
            )
            escalate_rc(1)
            continue

        total_rounds += len(entries)
        delta = tuple_delta.get(key, 0)
        eff_cycle_budget = cycle_budget + delta
        eff_attempt_budget = attempt_budget + delta

        # --- BOUND accounting (V2-I228): counts are structural, so all-new
        # blocker IDs cannot reset them. ---
        completed_cycles = len(entries)
        attempts = completed_cycles
        for e in entries:
            attempts += e.get("failed_calls", 0) or 0
            attempts += e.get("aborted_calls", 0) or 0
            attempts += e.get("no_verdict_attempts", 0) or 0
        # P1-B: durable attempts are a FLOOR for any tuple covering the gated
        # seat. With --durable-attempts absent (or lower than the manifest's own
        # accounting) this is a no-op, so no pre-existing case changes.
        if gate_mode and gate_covers(key) and DURABLE_ATTEMPTS > attempts:
            attempts = DURABLE_ATTEMPTS
        latest = entries[-1]
        latest_unresolved = len(latest["preserved_blocker_ids"])
        converged = latest_unresolved == 0

        # --- classic stagnation reporting (unchanged; exit 0 state) ---
        if len(entries) == 1:
            single = entries[0]
            print(
                f"verify-circuit-breaker: {path}: tuple {label} round {single['round']}: "
                f"{len(single['preserved_blocker_ids'])} preserved (single round — no stagnation comparison)"
            )
        else:
            for prev, curr in zip(entries, entries[1:]):
                prev_ids = set(prev["preserved_blocker_ids"])
                curr_ids = set(curr["preserved_blocker_ids"])
                overlap = prev_ids & curr_ids
                if overlap:
                    total_fires += 1
                    print(
                        f"verify-circuit-breaker: {path}: tuple {label} round "
                        f"{prev['round']}→{curr['round']}: CB FIRES (stagnation) — "
                        f"{len(overlap)} blocker ID(s) cycling: {sorted(overlap)}"
                    )
                else:
                    total_quiescent += 1
                    print(
                        f"verify-circuit-breaker: {path}: tuple {label} round "
                        f"{prev['round']}→{curr['round']}: no carry-forward — "
                        f"{len(curr_ids)} new blocker ID(s) surfaced"
                    )

        # P2-A: record the counters of every tuple that COVERS the gated seat,
        # keeping the TIGHTEST (highest cycles used) — a phase-only tuple and a
        # fully-qualified tuple can both cover one seat, and the report must not
        # flatter the caller by naming the looser of the two.
        if gate_mode and gate_covers(key):
            cand = {
                "label": label,
                "completed_cycles": completed_cycles,
                "cycle_budget": eff_cycle_budget,
                "attempts": attempts,
                "attempt_budget": eff_attempt_budget,
                "unresolved": latest_unresolved,
                "converged": bool(converged),
            }
            if gate_budget is None or completed_cycles > gate_budget["completed_cycles"]:
                gate_budget = cand

        # --- BOUND decision: converged is clean; otherwise enforce budgets. ---
        if converged:
            total_converged += 1
            print(
                f"verify-circuit-breaker: {path}: tuple {label}: CONVERGED — "
                f"latest round {latest['round']} carries 0 unresolved blockers "
                f"({completed_cycles} cycle(s), {attempts} attempt(s))"
            )
            continue

        exhausted_reason = None
        if completed_cycles >= eff_cycle_budget:
            exhausted_reason = "review-cycle-budget"
        elif attempts >= eff_attempt_budget:
            exhausted_reason = "attempt-budget"

        if exhausted_reason:
            total_exhausted += 1
            in_scope = (not gate_mode) or gate_covers(key)
            if in_scope:
                escalate_rc(3)
            else:
                out_of_scope_exhausted += 1
            # Machine-actionable, stable, greppable terminal line.
            print(
                f"verify-circuit-breaker: {path}: CB-STATE=exhausted scope=tuple "
                f"tuple={label} reason={exhausted_reason} "
                f"completed_cycles={completed_cycles} cycle_budget={eff_cycle_budget} "
                f"attempts={attempts} attempt_budget={eff_attempt_budget} "
                f"unresolved_blockers={latest_unresolved} "
                f"gated={'yes' if in_scope else 'no'} "
                f"action=escalate-do-not-redispatch",
                file=sys.stderr,
            )
        else:
            print(
                f"verify-circuit-breaker: {path}: tuple {label}: within budget — "
                f"{completed_cycles}/{eff_cycle_budget} cycle(s), "
                f"{attempts}/{eff_attempt_budget} attempt(s), "
                f"{latest_unresolved} unresolved blocker(s) (per-tuple budget permits next dispatch)"
            )

    # --- TREADMILL decision (always in gate scope: it is deliverable-wide,
    # and rotating phase/role/family is exactly what it exists to catch). ---
    treadmill_reason = None
    if treadmill_cycles >= eff_treadmill_budget:
        treadmill_reason = "treadmill-budget"
    elif treadmill_attempts >= eff_treadmill_attempt_budget:
        treadmill_reason = "treadmill-attempt-budget"
    if treadmill_reason:
        total_exhausted += 1
        escalate_rc(3)
        phases = [gkey[0] for gkey, _ in streak]
        print(
            f"verify-circuit-breaker: {path}: CB-STATE=exhausted scope=treadmill "
            f"reason={treadmill_reason} "
            f"unresolved_cycles={treadmill_cycles} treadmill_budget={eff_treadmill_budget} "
            f"treadmill_attempts={treadmill_attempts} "
            f"treadmill_attempt_budget={eff_treadmill_attempt_budget} "
            f"distinct_tuples={len(streak_tuples)} "
            f"cycles={'>'.join(f'{p}/r{r}' for p, r in [g for g, _ in streak])} "
            f"phases_in_streak={phases} "
            f"gated=yes action=escalate-do-not-redispatch",
            file=sys.stderr,
        )
        print(
            f"verify-circuit-breaker: {path}: treadmill bound — {treadmill_cycles} "
            f"CONSECUTIVE unresolved review cycle(s) / {treadmill_attempts} seat-attempt(s) "
            f"across {len(streak_tuples)} tuple(s) with no convergence; rotating "
            f"phase/role/family does NOT reset this counter",
            file=sys.stderr,
        )
    elif treadmill_cycles:
        print(
            f"verify-circuit-breaker: {path}: treadmill within budget — "
            f"{treadmill_cycles}/{eff_treadmill_budget} consecutive unresolved cycle(s), "
            f"{treadmill_attempts}/{eff_treadmill_attempt_budget} seat-attempt(s) "
            f"across {len(streak_tuples)} tuple(s)"
        )
    else:
        print(
            f"verify-circuit-breaker: {path}: treadmill clear — the latest review "
            f"cycle converged (0/{eff_treadmill_budget} consecutive unresolved cycles)"
        )

    # --- P1-B: DURABLE-ATTEMPT BOUND, evaluated independently of the tuple
    # loop. Two shapes need it and neither is reached by the per-tuple check
    # above: (a) the manifest has history but NONE of it covers the gated seat,
    # so there is no tuple to fold the floor into; (b) the covering tuple
    # CONVERGED, which `continue`s before the exhaustion decision. Convergence
    # of a review cycle is not a licence for unbounded provider attempts, so the
    # attempt budget still binds. Idempotent with the per-tuple check: both
    # escalate to the same rc and the CB-BUDGET state below reports it once.
    durable_blocked = False
    if gate_mode:
        _gated_key = (gate_phase, gate_role, gate_family)
        _eff_gated_ab = (
            gate_budget["attempt_budget"] if gate_budget is not None
            else attempt_budget + tuple_delta.get(_gated_key, 0)
        )
        if DURABLE_ATTEMPTS >= _eff_gated_ab:
            durable_blocked = durable_attempt_block(path, _eff_gated_ab, gated_label)

    # --- P2-A: THE GOVERNED REVIEW-BUDGET REPORT --------------------------
    # One machine-readable line per gated manifest carrying everything #228
    # asked a pre-dispatch gate to disclose: cycles used/limit, attempts
    # used/limit, unresolved blocker count, the deliverable-wide treadmill
    # counters (which no per-tuple line exposes), how many rounds are on record
    # for this seat, and the resulting next action. Emitted on the PASS path as
    # well as the blocked path — the reviewed head printed nothing but
    # `CB-GATE=passed`, so a caller two rounds from exhaustion looked identical
    # to one on its first round.
    if gate_mode:
        if gate_budget is None:
            # The manifest has history, but none of it covers the gated seat:
            # a genuinely first round for this tuple. Report the limits so the
            # caller still sees what it is spending against.
            _seat_ab = attempt_budget + tuple_delta.get(
                (gate_phase, gate_role, gate_family), 0)
            print(
                f"verify-circuit-breaker: {path}: CB-BUDGET "
                f"tuple={gate_phase}[{gate_role or '-'}/{gate_family or '-'}] "
                f"cycles_used=0 cycles_limit={cycle_budget} "
                f"attempts_used={DURABLE_ATTEMPTS} attempts_limit={_seat_ab} "
                f"durable_attempts={DURABLE_ATTEMPTS} "
                f"unresolved_blockers=0 "
                f"treadmill_used={treadmill_cycles} treadmill_limit={eff_treadmill_budget} "
                f"treadmill_attempts_used={treadmill_attempts} "
                f"treadmill_attempts_limit={eff_treadmill_attempt_budget} "
                f"recorded_rounds=0 "
                f"state={'exhausted:attempt-budget' if durable_blocked else 'no-history-for-this-seat'} "
                f"next_action={'escalate-do-not-redispatch' if (treadmill_reason or durable_blocked) else 'dispatch-permitted'}"
            )
        else:
            gb = gate_budget
            if treadmill_reason:
                state = f"treadmill-exhausted:{treadmill_reason}"
            elif durable_blocked:
                # P1-B: the durable-attempt bound has ALREADY refused (rc 3), so
                # the report may not print `converged` / `within-budget` next to
                # a gate that is blocking. Placed above the convergence branch
                # only when it actually fired, so no pre-existing state changes.
                state = "exhausted:attempt-budget"
            elif gb["converged"]:
                state = "converged"
            elif gb["completed_cycles"] >= gb["cycle_budget"]:
                state = "exhausted:review-cycle-budget"
            elif gb["attempts"] >= gb["attempt_budget"]:
                state = "exhausted:attempt-budget"
            else:
                state = "within-budget"
            blocked = state.startswith("exhausted") or state.startswith("treadmill-exhausted")
            print(
                f"verify-circuit-breaker: {path}: CB-BUDGET "
                f"tuple={gb['label']} "
                f"cycles_used={gb['completed_cycles']} cycles_limit={gb['cycle_budget']} "
                f"attempts_used={gb['attempts']} attempts_limit={gb['attempt_budget']} "
                f"durable_attempts={DURABLE_ATTEMPTS} "
                f"unresolved_blockers={gb['unresolved']} "
                f"treadmill_used={treadmill_cycles} treadmill_limit={eff_treadmill_budget} "
                f"treadmill_attempts_used={treadmill_attempts} "
                f"treadmill_attempts_limit={eff_treadmill_attempt_budget} "
                f"recorded_rounds={gb['completed_cycles']} state={state} "
                f"next_action={'escalate-do-not-redispatch' if blocked else 'dispatch-permitted'}"
            )

if overall_rc in (0, 3):
    if gate_mode:
        print(
            f"verify-circuit-breaker: gate scope="
            f"{gate_phase}[{gate_role or '-'}/{gate_family or '-'}] "
            f"(out-of-scope exhausted tuples: {out_of_scope_exhausted} — not gating)"
        )
    print(
        f"verify-circuit-breaker: summary "
        f"(rounds analyzed: {total_rounds}; stagnation fires: {total_fires}; "
        f"no-carry-forward: {total_quiescent}; converged: {total_converged}; "
        f"CB-STATE-exhausted: {total_exhausted})"
    )
    if overall_rc == 3:
        print("verify-circuit-breaker: CB-STATE=exhausted (nonzero) — see stderr terminal line(s)", file=sys.stderr)
sys.exit(overall_rc)
PY
