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
# masquerade as progress. This verifier now enforces a machine-actionable
# bound BEFORE the next provider spend:
#
#   * review-cycle budget — completed review cycles per tuple (default 3,
#     the playbook 3-round ceiling; "no Round 4"). New blocker IDs CANNOT
#     reset it: the counter is the number of recorded rounds, not a
#     function of which IDs changed.
#   * attempt budget — completed cycles + failed_calls + aborted_calls +
#     no_verdict_attempts per tuple (default 2 × review-cycle budget).
#   * human override — EXACTLY ONE narrow, attributable, NON-RENEWING
#     override may raise both budgets once (see `circuit_breaker`).
#
# A tuple whose LATEST round has zero preserved_blocker_ids has CONVERGED
# (clean terminal) and is never exhausted. A tuple at/over budget whose
# latest round still carries unresolved blockers is EXHAUSTED — a NONZERO,
# machine-actionable terminal state (do NOT dispatch again; escalate).
#
# Optional schema (all backward compatible; omit for legacy behavior):
#   circuit_breaker:
#     review_cycle_budget: 3          # int ≥1 (default 3)
#     attempt_budget: 6               # int ≥1 (default 2×review_cycle_budget)
#     human_override:                 # AT MOST ONE mapping
#       authorized_by: "operator-2026-07-24"   # required non-empty
#       reason: "one narrow, attributable extension"  # required non-empty
#       grants_additional_cycles: 1   # int ≥1
#       consumed: false               # true => already spent (non-renewing)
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

if [[ $# -eq 0 ]]; then
  set -- \
    "$bundle/manifest/example-manifest.yaml" \
    "$bundle/manifest/example-user-facing-manifest.yaml"
fi

if ! command -v python3 >/dev/null 2>&1; then
  echo "verify-circuit-breaker: python3 is required" >&2
  exit 2
fi

python3 - "$@" <<'PY'
import sys
import yaml
from collections import defaultdict

paths = sys.argv[1:]
overall_rc = 0            # 0 pass, 1 schema, 2 dep/read, 3 exhausted
total_rounds = 0
total_fires = 0
total_quiescent = 0
total_converged = 0
total_exhausted = 0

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


def validate_circuit_breaker_block(path, cb):
    """Return (cycle_budget, attempt_budget, override_grant) or None on a
    schema violation (which sets overall_rc=1). Enforces EXACTLY ONE
    attributable, non-renewing human override."""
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

    override_grant = 0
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
            if not _pos_int(grants):
                print(f"verify-circuit-breaker: {path}: human_override.grants_additional_cycles must be integer ≥ 1", file=sys.stderr)
                ok = False
            consumed = ov.get("consumed", False)
            if consumed is True:
                # Non-renewing: a spent override cannot buy more budget.
                print(f"verify-circuit-breaker: {path}: human_override already consumed — non-renewing, grants 0 additional cycles")
                override_grant = 0
            elif ok:
                override_grant = grants
    if not ok:
        escalate_rc(1)
        return None
    return cycle_budget, attempt_budget, override_grant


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
        cycle_budget, attempt_budget, override_grant = budgets
    else:
        cycle_budget, attempt_budget, override_grant = DEFAULT_CYCLE_BUDGET, 2 * DEFAULT_CYCLE_BUDGET, 0
    eff_cycle_budget = cycle_budget + override_grant
    eff_attempt_budget = attempt_budget + override_grant
    if override_grant:
        print(
            f"verify-circuit-breaker: {path}: human override active — budgets raised "
            f"by {override_grant} (cycle {cycle_budget}→{eff_cycle_budget}, "
            f"attempt {attempt_budget}→{eff_attempt_budget})"
        )

    rounds = m.get("review_rounds") or []
    if not rounds:
        print(f"verify-circuit-breaker: {path}: no review_rounds declared (no-op, OK)")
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

    for key, entries in sorted(by_tuple.items(), key=lambda kv: kv[0]):
        phase, role, family = key
        label = phase if not (role or family) else f"{phase}[{role or '-'}/{family or '-'}]"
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

        # --- BOUND accounting (V2-I228): counts are structural, so all-new
        # blocker IDs cannot reset them. ---
        completed_cycles = len(entries)
        attempts = completed_cycles
        for e in entries:
            attempts += e.get("failed_calls", 0) or 0
            attempts += e.get("aborted_calls", 0) or 0
            attempts += e.get("no_verdict_attempts", 0) or 0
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
            escalate_rc(3)
            # Machine-actionable, stable, greppable terminal line.
            print(
                f"verify-circuit-breaker: {path}: CB-STATE=exhausted "
                f"tuple={label} reason={exhausted_reason} "
                f"completed_cycles={completed_cycles} cycle_budget={eff_cycle_budget} "
                f"attempts={attempts} attempt_budget={eff_attempt_budget} "
                f"unresolved_blockers={latest_unresolved} "
                f"action=escalate-do-not-redispatch",
                file=sys.stderr,
            )
        else:
            print(
                f"verify-circuit-breaker: {path}: tuple {label}: within budget — "
                f"{completed_cycles}/{eff_cycle_budget} cycle(s), "
                f"{attempts}/{eff_attempt_budget} attempt(s), "
                f"{latest_unresolved} unresolved blocker(s) (next dispatch permitted)"
            )

if overall_rc in (0, 3):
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
