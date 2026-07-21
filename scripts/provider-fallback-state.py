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
  * State is keyed per (phase, round, seat=role+family+route, immutable
    capture_id). It NEVER emits a provider-wide or slice-wide availability
    boolean.
  * Seat isolation: a success on one seat never marks another seat of the same
    family/provider recovered; a failure never marks a whole provider down.
  * Recovery is a NEW observation (new attempt) for the exact seat; it never
    rewrites a prior failure, artifact, receipt, or route resolution. Every retry
    is preserved as its own immutable attempt.
  * A last-good artifact records its path/hash + reviewed target when the record
    carries one, and is marked NOT covering current HEAD whenever the reviewed
    target differs from --head or is unknown. It never counts as certification.
  * Consecutive-failure evidence is counted mechanically with NO invented
    threshold; "blocked" is only declared when a record explicitly declares it,
    else observed-failure counts and an explicit unknown state are reported.

Determinism: no generated-at timestamp or other nondeterministic output;
discovered paths, seats, observations, and diagnostics are all sorted; JSON is
emitted with ``sort_keys=True`` so two runs over unchanged inputs are
byte-identical, independent of input-file enumeration order.

Fail-closed: on malformed / contradictory / ambiguous / duplicate identity or
round data the command writes NO derived timeline to stdout, emits a useful
diagnostic to stderr, and exits 65. This is intentional (mechanical bookkeeping
must be trustworthy), so fail-closed is the DEFAULT, not gated behind a flag.

Exit codes:
  0   success (including a stable, valid no-data report)
  2   PyYAML unavailable (honest skip; matches scripts/dispatch-telemetry.py)
  64  invalid arguments / usage error (EX_USAGE)
  65  malformed / contradictory / ambiguous / duplicate input -> fail closed
      (EX_DATAERR); nothing is written to stdout
"""

from __future__ import annotations

import argparse
import datetime as dt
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
# Deterministic phase ordering index (canonical order, unknown/other last).
_PHASE_INDEX = {tok: i for i, tok in enumerate(CANONICAL_PHASE_TOKENS)}
# Full phase_id enum, honored when a row carries an explicit `phase` field.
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

# Row identity/content fields whose disagreement across two rows sharing one
# capture_id makes them a conflict rather than a benign identical duplicate.
# Presence-preserving (absent vs explicit null are distinct); the resolved seat
# dimensions are bound separately so the same capture_id under a different
# phase/round/seat is a conflict, never a silent collapse.
_SIGNATURE_FIELDS = (
    "round",
    "family",
    "actual_executed_family",
    "role",
    "status",
    "exit_code",
    "timed_out",
    "started_at",
    "ended_at",
    "execution_provider",
    "serving_provider",
    "wire_protocol",
    "evidence_trust_tier",
    "artifact_sha256",
    "superseded_by_capture_id",
)

# Route-identity fields that (with role + family) form a seat key. Only fields
# actually present in the source contribute; absent -> UNKNOWN (never inferred).
_ROUTE_FIELDS = (
    "execution_provider",
    "serving_provider",
    "wire_protocol",
    "evidence_trust_tier",
)

# Optional row fields (checked in order) that carry an EXPLICIT reviewed-target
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
    """Raised when input is malformed/contradictory/ambiguous/duplicate. The
    caller writes NOTHING to stdout and exits 65 after emitting diagnostics."""


# --------------------------------------------------------------------------
# Timestamp parsing (tz-aware only; naive/malformed/missing -> None == invalid).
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


def _valid_int(value) -> bool:
    """A genuine integer, EXCLUDING bool (Python's True/False are ints)."""
    return isinstance(value, int) and not isinstance(value, bool)


def _nonempty_str(value) -> bool:
    return isinstance(value, str) and value.strip() != ""


# --------------------------------------------------------------------------
# Dimension derivation.
# --------------------------------------------------------------------------
def _derive_phase(rel_path: str, row: dict):
    """(phase, ambiguous). Phase from an explicit valid row `phase`, else the
    single distinct canonical token in the relative path. Zero -> 'unknown';
    >=2 distinct with no explicit field -> ambiguous (fail-closed upstream)."""
    explicit = row.get("phase")
    if isinstance(explicit, str) and explicit.strip() in PHASE_ID_ENUM:
        return explicit.strip(), False
    tokens = {m for m in _PHASE_TOKEN_RE.findall(rel_path) if m in CANONICAL_PHASE_SET}
    if len(tokens) == 1:
        return next(iter(tokens)), False
    if len(tokens) >= 2:
        return UNKNOWN, True
    return UNKNOWN, False


def _derive_role(row: dict) -> str:
    role = row.get("role")
    return role.strip() if _nonempty_str(role) else UNKNOWN


def _derive_family(row: dict) -> str:
    for key in ("actual_executed_family", "family"):
        value = row.get(key)
        if _nonempty_str(value):
            return value.strip()
    return UNKNOWN


def _derive_route(row: dict) -> dict:
    out = {}
    for key in _ROUTE_FIELDS:
        value = row.get(key)
        out[key] = value.strip() if _nonempty_str(value) else UNKNOWN
    return out


def _phase_sort_index(phase: str) -> int:
    return _PHASE_INDEX.get(phase, len(CANONICAL_PHASE_TOKENS))


def _seat_key(role: str, family: str, route: dict) -> tuple:
    return (role, family) + tuple(route[k] for k in _ROUTE_FIELDS)


def _seat_key_dict(role: str, family: str, route: dict) -> dict:
    d = {"role": role, "family": family}
    d.update(route)
    return d


def _signature(row: dict, phase: str, round_: Any, role: str, family: str, route: dict) -> str:
    """Presence-preserving content+dimension signature for conflict/duplicate
    detection. Absent field vs explicit null are distinct; the resolved seat
    dimensions (phase, round, role, family, route) are bound in."""
    fields = [
        [k, "P", row[k]] if k in row else [k, "A", None] for k in _SIGNATURE_FIELDS
    ]
    dims = [phase, round_, role, family] + [route[k] for k in _ROUTE_FIELDS]
    return json.dumps({"fields": fields, "dims": dims}, sort_keys=True, default=str)


def _blockage_declared(row: dict) -> bool:
    """An EXPLICIT, record-declared block (never inferred from failure counts)."""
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
    """``*-dispatch-result.yaml`` and the round-suffixed ``*-dispatch-result.rN.yaml``."""
    return bool(re.search(r"-dispatch-result(\.r[0-9]+)?\.yaml$", name))


def discover(root: Path) -> list[Path]:
    return sorted(
        (p for p in root.rglob("*.yaml") if p.is_file() and _is_result_file(p.name)),
        key=lambda p: str(p),
    )


def _outcome(row: dict) -> str:
    """Mechanical per-attempt outcome. Preserves the #122 invariant: a wedge is
    ONLY an explicit `timed_out: true`; a natural exit 124 is a failure."""
    if row.get("timed_out") is True:
        return "wedged"
    status = row.get("status")
    exit_code = row.get("exit_code")
    if status == "completed" and (exit_code is None or exit_code == 0):
        return "succeeded"
    return "failed"


def build_report(root: Path, head: str | None) -> dict:
    """Parse every dispatch-result row into immutable per-attempt observations,
    group by seat, and derive each seat's ordered transition history. Raises
    FailClosed on any malformed/contradictory/ambiguous/duplicate condition."""
    diagnostics: list[dict] = []

    def diag(code: str, message: str) -> None:
        diagnostics.append({"code": code, "message": message})

    def fail_closed(code: str, message: str) -> "FailClosed":
        """Emit the useful diagnostic to stderr and signal fail-closed. Returns
        the exception so callers can `raise fail_closed(...)`."""
        print(f"provider-fallback-state: [{code}] {message}", file=sys.stderr)
        return FailClosed()

    files = discover(root)
    files_scanned = len(files)
    rows_seen = 0

    # --- PASS 1: resolve identities across all files. ---
    # identity(capture_id) -> {sigs:set, occ:[(rel,index,row,parsed)]}
    identities: dict[str, dict] = {}
    all_capture_ids: set[str] = set()

    for path in files:
        rel = str(path.relative_to(root))
        try:
            doc = yaml.safe_load(path.read_text(encoding="utf-8"))
        except (OSError, yaml.YAMLError):
            raise fail_closed("file_parse_error", f"{rel}: could not be read/parsed")
        results = doc.get("results") if isinstance(doc, dict) else None
        if not isinstance(results, list):
            raise fail_closed("malformed_file", f"{rel}: no top-level results[] list")
        for index, row in enumerate(results):
            rows_seen += 1
            if not isinstance(row, dict):
                raise fail_closed("malformed_row", f"{rel}#{index}: row is not a mapping")

            capture_id = row.get("capture_id")
            if not _nonempty_str(capture_id):
                raise fail_closed("missing_identity", f"{rel}#{index}: missing/empty capture_id (immutable attempt identity required)")
            capture_id = capture_id.strip()

            round_ = row.get("round")
            if not _valid_int(round_):
                raise fail_closed("malformed_round", f"{rel}#{index}: missing/malformed round (a genuine integer is required)")

            if "exit_code" in row and not _valid_int(row.get("exit_code")):
                raise fail_closed("malformed_field", f"{rel}#{index}: malformed exit_code (not a genuine integer)")

            start = _to_datetime(row.get("started_at"))
            end = _to_datetime(row.get("ended_at"))
            if start is None or end is None or (end - start).total_seconds() < 0:
                raise fail_closed("invalid_timestamp", f"{rel}#{index}: missing/naive/malformed/reversed started_at/ended_at")

            if not _nonempty_str(row.get("status")):
                raise fail_closed("malformed_row", f"{rel}#{index}: missing/empty status")

            phase, ambiguous = _derive_phase(rel, row)
            if ambiguous:
                raise fail_closed("ambiguous_phase", f"{rel}#{index}: multiple canonical phase tokens in path; cannot key by phase")
            role = _derive_role(row)
            family = _derive_family(row)
            route = _derive_route(row)

            parsed = {
                "rel": rel,
                "index": index,
                "capture_id": capture_id,
                "dispatch_id": row.get("dispatch_id") if _nonempty_str(row.get("dispatch_id")) else None,
                "phase": phase,
                "round": round_,
                "role": role,
                "family": family,
                "route": route,
                "outcome": _outcome(row),
                "started_at": row.get("started_at"),
                "ended_at": row.get("ended_at"),
                "start_dt": start,
                "failure_class": row.get("opencode_dispatch_failure_class") if _nonempty_str(row.get("opencode_dispatch_failure_class")) else None,
                "fallback_reason": row.get("fallback_reason") if _nonempty_str(row.get("fallback_reason")) else None,
                "artifact_path": row.get("artifact_path") if _nonempty_str(row.get("artifact_path")) else None,
                "artifact_sha256": row.get("artifact_sha256") if _nonempty_str(row.get("artifact_sha256")) else None,
                "superseded_by": row.get("superseded_by_capture_id") if _nonempty_str(row.get("superseded_by_capture_id")) else None,
                "supersedes": [c for c in (row.get("supersedes_capture_ids") or []) if _nonempty_str(c)],
                "blockage_declared": _blockage_declared(row),
                "reviewed_target": _reviewed_target(row),
            }

            sig = _signature(row, phase, round_, role, family, route)
            entry = identities.setdefault(capture_id, {"sigs": set(), "occ": []})
            entry["sigs"].add(sig)
            entry["occ"].append(parsed)
            all_capture_ids.add(capture_id)

    # --- PASS 2: collapse identical duplicates; fail closed on conflicts. ---
    observations: list[dict] = []
    duplicates_collapsed = 0
    for capture_id in sorted(identities):
        entry = identities[capture_id]
        if len(entry["sigs"]) > 1:
            locs = ", ".join(f"{o['rel']}#{o['index']}" for o in sorted(entry["occ"], key=lambda o: (o["rel"], o["index"])))
            # Cite source LOCATIONS only, never the raw capture_id (it may be
            # attacker-controlled or accidentally secret-bearing).
            raise fail_closed("conflicting_identity", f"{len(entry['occ'])} rows share one capture_id with conflicting content/dimensions ({locs})")
        if len(entry["occ"]) > 1:
            duplicates_collapsed += len(entry["occ"]) - 1
        observations.append(entry["occ"][0])

    # --- Supersession-chain consistency (mechanical, corpus-wide). ---
    for obs in observations:
        target = obs["superseded_by"]
        if target is not None:
            if target not in all_capture_ids:
                raise fail_closed("dangling_supersession", f"{obs['rel']}#{obs['index']}: superseded_by points at an unknown capture_id")
            if target == obs["capture_id"]:
                raise fail_closed("supersession_cycle", f"{obs['rel']}#{obs['index']}: a row supersedes itself")
        for sup in obs["supersedes"]:
            if sup not in all_capture_ids:
                raise fail_closed("dangling_supersession", f"{obs['rel']}#{obs['index']}: supersedes an unknown capture_id")
            if sup == obs["capture_id"]:
                raise fail_closed("supersession_cycle", f"{obs['rel']}#{obs['index']}: a row supersedes itself")
    by_id = {o["capture_id"]: o for o in observations}
    for obs in observations:
        target = obs["superseded_by"]
        if target is not None and target in by_id:
            other = by_id[target]
            # Mutual consistency: if the newer row lists supersedes[], it must
            # include this capture_id.
            if other["supersedes"] and obs["capture_id"] not in other["supersedes"]:
                raise fail_closed("inconsistent_supersession", f"{obs['rel']}#{obs['index']}: superseded_by target does not list it in supersedes[]")
            # Time monotonicity: a superseding attempt cannot precede its predecessor.
            if other["start_dt"] < obs["start_dt"]:
                raise fail_closed("inconsistent_supersession", f"{obs['rel']}#{obs['index']}: superseding attempt starts before the attempt it supersedes")

    # --- Group into seats and order each seat's observations deterministically. ---
    seats: dict[tuple, list[dict]] = {}
    for obs in observations:
        seats.setdefault(_seat_key(obs["role"], obs["family"], obs["route"]), []).append(obs)

    seat_reports = []
    summary_succeeded = summary_failed = summary_wedged = 0
    seats_trailing_failures = 0
    seats_declared_blockage = 0
    seats_last_good_not_covering = 0

    for key in sorted(seats):
        obs_list = sorted(
            seats[key],
            key=lambda o: (_phase_sort_index(o["phase"]), o["phase"], o["round"], o["start_dt"].isoformat(), o["capture_id"]),
        )
        role, family = key[0], key[1]
        route = dict(zip(_ROUTE_FIELDS, key[2:]))

        rendered_obs = []
        transitions = []
        prior_bad = False  # a prior failed/wedged/blocked observation in this seat
        last_good = None
        for o in obs_list:
            outcome = o["outcome"]
            if outcome == "succeeded":
                summary_succeeded += 1
            elif outcome == "wedged":
                summary_wedged += 1
            else:
                summary_failed += 1

            if outcome == "succeeded":
                transition_state = "recovered" if prior_bad else "available"
            elif o["blockage_declared"]:
                transition_state = "blocked"
            else:
                transition_state = outcome  # "failed" | "wedged"

            if outcome == "succeeded":
                # A new successful attempt records a fresh last-good candidate.
                # It NEVER rewrites the prior failure/artifact already recorded.
                last_good = o
                prior_bad = False
            else:
                prior_bad = True

            transitions.append(transition_state)
            rendered_obs.append(
                {
                    "phase": o["phase"],
                    "round": o["round"],
                    "capture_id": o["capture_id"],
                    "dispatch_id": o["dispatch_id"],
                    "outcome": outcome,
                    "transition_state": transition_state,
                    "failure_class": o["failure_class"],
                    "fallback_reason": o["fallback_reason"],
                    "started_at": o["started_at"],
                    "ended_at": o["ended_at"],
                    "artifact_path": o["artifact_path"],
                    "artifact_sha256": o["artifact_sha256"],
                    "source": f"{o['rel']}#{o['index']}",
                    "supersedes": sorted(o["supersedes"]),
                    "superseded_by": o["superseded_by"],
                    "blockage_declared": o["blockage_declared"],
                }
            )

        # Trailing consecutive non-successful observations (mechanical; no threshold).
        trailing = 0
        for o in reversed(obs_list):
            if o["outcome"] == "succeeded":
                break
            trailing += 1
        if trailing:
            seats_trailing_failures += 1

        # Blockage state (per-seat; never a provider-wide/slice-wide boolean).
        trailing_obs = obs_list[len(obs_list) - trailing:] if trailing else []
        if trailing_obs and any(o["blockage_declared"] for o in trailing_obs):
            blockage = "declared"
            seats_declared_blockage += 1
        elif trailing:
            blockage = "observed-failures"
        else:
            blockage = "none"

        # Last-good advisory artifact + HEAD-coverage verdict.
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
                seats_last_good_not_covering += 1
            last_good_out = {
                "capture_id": last_good["capture_id"],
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

        seat_reports.append(
            {
                "seat_key": _seat_key_dict(role, family, route),
                "observations": rendered_obs,
                "transitions": transitions,
                "consecutive_failures_trailing": trailing,
                "blockage": blockage,
                "last_good": last_good_out,
            }
        )

    if duplicates_collapsed:
        diag("duplicate_identity_collapsed", f"{duplicates_collapsed} identical duplicate capture_id row(s) counted once")

    report = {
        "format_version": FORMAT_VERSION,
        "current_head": head,
        "summary": {
            "files_scanned": files_scanned,
            "rows_seen": rows_seen,
            "observations": len(observations),
            "seats": len(seat_reports),
            "succeeded": summary_succeeded,
            "failed": summary_failed,
            "wedged": summary_wedged,
            "seats_with_trailing_failures": seats_trailing_failures,
            "seats_with_declared_blockage": seats_declared_blockage,
            "seats_with_last_good_not_covering_head": seats_last_good_not_covering,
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
        lines.append(f"seat: role={k['role']} family={k['family']} route={route}")
        lines.append(
            f"  transitions: {' -> '.join(seat['transitions']) if seat['transitions'] else '(none)'}"
        )
        lines.append(
            f"  trailing_consecutive_failures: {seat['consecutive_failures_trailing']}  blockage: {seat['blockage']}"
        )
        lg = seat["last_good"]
        if lg:
            lines.append(
                f"  last_good: {_cell(lg['artifact_path'])} sha={_cell(lg['artifact_sha256'])} "
                f"covered_target={lg['covered_target']} covers_head={lg['covers_head']}"
            )
        else:
            lines.append("  last_good: (none)")
        for o in seat["observations"]:
            lines.append(
                f"    [{o['phase']} r{o['round']}] {o['transition_state']:<10} "
                f"outcome={o['outcome']} class={_cell(o['failure_class'])} "
                f"attempt={o['capture_id']}"
            )
        lines.append("")

    s = report["summary"]
    lines.append(
        "summary: "
        f"files={s['files_scanned']} rows={s['rows_seen']} observations={s['observations']} "
        f"seats={s['seats']} succeeded={s['succeeded']} failed={s['failed']} wedged={s['wedged']} "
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
    parser.add_argument(
        "--format",
        choices=("table", "json"),
        default="table",
        help="output format (default: table)",
    )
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
            "provider-fallback-state: fail-closed — malformed/contradictory/ambiguous/duplicate "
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
