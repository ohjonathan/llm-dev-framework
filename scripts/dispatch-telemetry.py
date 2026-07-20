#!/usr/bin/env python3
"""Advisory, read-only dispatch wall-clock telemetry roll-up (V2-I123 / #123).

Reads canonical ``*-dispatch-result.yaml`` files under a root (default the
repository's ``review-board/``) and emits a DETERMINISTIC, advisory roll-up of
dispatch wall-clock durations grouped by ``(phase, review role, executed
family)``.

This slice is OBSERVATIONAL ONLY. It never writes, normalizes, or mutates any
source file, and it changes nothing about dispatch execution, timeout behavior,
scheduling authority, lifecycle decisions, certification, trust, evidence,
receipts, or run-state. The advisory ``estimated_duration_seed_seconds`` it
reports is simply the successful-sample p90 and is NEVER certification evidence.

Determinism: no generated-at timestamp or other nondeterministic output;
discovered paths, parsed attempts, groups, and diagnostics are all sorted; JSON
is emitted with ``sort_keys=True`` so two runs over unchanged inputs are
byte-identical.

Exit codes:
  0   success (including a stable, valid no-data report)
  2   PyYAML unavailable (honest skip; matches scripts/emit-goal-card.py)
  64  invalid arguments / usage error (EX_USAGE)
  65  --strict AND malformed/ambiguous input rows were encountered (EX_DATAERR)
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
    print("dispatch-telemetry: PyYAML is required", file=sys.stderr)
    raise SystemExit(2)


# Stable output-envelope version. Bump only on an incompatible envelope change.
FORMAT_VERSION = 1

# Explicit bucket label for a dimension that cannot be determined truthfully.
UNKNOWN = "unknown"

# Canonical dotted lifecycle-phase tokens — the dotted entries of the
# deliverable-manifest schema `phase_id` enum. A result file's phase is the
# single distinct token found in its relative path/filename; zero matches ->
# `unknown`; two or more distinct -> ambiguous -> `unknown` + a diagnostic. The
# phase is NEVER guessed from prose and an unknown-phase attempt is never
# silently dropped.
CANONICAL_PHASE_TOKENS = frozenset(
    {"B.1", "B.2", "B.3", "D.1", "D.2", "D.3", "D.4", "D.5", "D.6"}
)
# Full `phase_id` enum, used only to validate an explicit row `phase:` field
# (which does not appear in the current corpus but is honored when present).
PHASE_ID_ENUM = CANONICAL_PHASE_TOKENS | {
    "-A.proposal",
    "-A.triage",
    "-A.validation",
    "0",
    "A",
    "C",
    "E",
}

# Matches a bare uppercase-letter + dot + digits token bounded so it does not
# fire inside version strings (`v1.3.0`) or round markers (`.r2`).
_PHASE_TOKEN_RE = re.compile(r"(?<![A-Za-z0-9])([A-D]\.[0-9]+)(?![0-9])")

# Row identity/content fields that make two rows sharing a `capture_id` either
# a benign duplicate (identical -> counted once) or a conflict (different ->
# malformed/ambiguous). `_signature` records each field's PRESENCE (absent vs
# explicit null are distinct) and JSON-native type, and additionally binds the
# resolved grouping dimensions (phase/role/family) so the same `capture_id`
# under different phases is a conflict, not a silent collapse.
_SIGNATURE_FIELDS = (
    "family",
    "actual_executed_family",
    "role",
    "status",
    "exit_code",
    "timed_out",
    "started_at",
    "ended_at",
    "test_mode",
)


class _Parser(argparse.ArgumentParser):
    """ArgumentParser whose usage errors exit 64 (EX_USAGE), not argparse's 2."""

    def error(self, message: str):  # type: ignore[override]
        self.print_usage(sys.stderr)
        print(f"dispatch-telemetry: {message}", file=sys.stderr)
        raise SystemExit(64)


def fail(message: str) -> None:
    print(f"dispatch-telemetry: {message}", file=sys.stderr)
    raise SystemExit(64)


# --------------------------------------------------------------------------
# Deterministic numeric helpers (no stdlib `statistics`: the spec pins exact
# median + nearest-rank p90 rules that differ from library interpolation).
# --------------------------------------------------------------------------
def _num(value):
    """Render a numeric as an int when integral, else as an exact float.

    Durations are whole seconds, so counts/p90/max are ints; an even-count
    median is the arithmetic mean of the two middle values (a half-integer,
    exact in binary float). This keeps JSON stable (`75`, not `75.0`) while
    preserving `75.5`.
    """
    if value is None:
        return None
    f = float(value)
    i = int(f)
    return i if f == i else f


def _median(sorted_vals):
    """Median of an ascending, non-empty list. Odd -> middle; even -> mean of
    the two middle values."""
    n = len(sorted_vals)
    mid = n // 2
    if n % 2 == 1:
        return _num(sorted_vals[mid])
    return _num((sorted_vals[mid - 1] + sorted_vals[mid]) / 2)


def _p90(sorted_vals):
    """Nearest-rank p90 of an ascending, non-empty list.

    One-based rank = ceil(0.90 * n), computed with EXACT integer arithmetic
    (`ceil(9n/10) == (9n + 9) // 10`) so no floating-point rounding error can
    shift the selected index.
    """
    n = len(sorted_vals)
    rank = (9 * n + 9) // 10
    rank = max(1, min(rank, n))
    return _num(sorted_vals[rank - 1])


# --------------------------------------------------------------------------
# Timestamp parsing (tz-aware only; naive/malformed/missing -> None == invalid).
# --------------------------------------------------------------------------
def _to_datetime(value: Any):
    """Return a timezone-aware datetime, or None if the value is missing,
    malformed, timezone-naive, or not a timestamp. Never coerces."""
    if isinstance(value, dt.datetime):
        return value if value.tzinfo is not None else None
    if isinstance(value, str):
        text = value.strip()
        if not text:
            return None
        # RFC-3339 `Z` -> explicit UTC offset for datetime.fromisoformat.
        if text.endswith(("Z", "z")):
            text = text[:-1] + "+00:00"
        try:
            parsed = dt.datetime.fromisoformat(text)
        except ValueError:
            return None
        return parsed if parsed.tzinfo is not None else None
    return None


def _elapsed_seconds(started: Any, ended: Any):
    """Return nonnegative elapsed seconds for a successful sample, or None when
    either timestamp is invalid or the interval is reversed (ended < started)."""
    start = _to_datetime(started)
    end = _to_datetime(ended)
    if start is None or end is None:
        return None
    delta = (end - start).total_seconds()
    if delta < 0:
        return None
    return delta


# --------------------------------------------------------------------------
# Dimension derivation.
# --------------------------------------------------------------------------
# Each `_derive_*` resolves one grouping dimension. `diagnostics` is optional:
# PASS 1 calls them purely (diagnostics=None) to build the identity signature;
# PASS 2 calls them with the ledger to emit a diagnostic once, for the single
# counted occurrence of a non-conflicting identity.
def _derive_phase(rel_path: str, row: dict, diagnostics: list | None = None) -> str:
    """Phase from the narrowest truthful source: an explicit valid row `phase`
    field, else the single distinct canonical token in the relative path."""
    explicit = row.get("phase")
    if isinstance(explicit, str) and explicit.strip() in PHASE_ID_ENUM:
        return explicit.strip()
    tokens = {m for m in _PHASE_TOKEN_RE.findall(rel_path) if m in CANONICAL_PHASE_TOKENS}
    if len(tokens) == 1:
        return next(iter(tokens))
    if len(tokens) >= 2 and diagnostics is not None:
        diagnostics.append(
            {
                "code": "ambiguous_phase",
                "message": (
                    f"{rel_path}: multiple canonical phase tokens "
                    f"{sorted(tokens)}; bucketed as '{UNKNOWN}'"
                ),
            }
        )
    return UNKNOWN


def _derive_role(rel_path: str, index: int, row: dict, diagnostics: list | None = None) -> str:
    role = row.get("role")
    if isinstance(role, str) and role.strip():
        return role.strip()
    if diagnostics is not None:
        diagnostics.append(
            {
                "code": "unknown_role",
                "message": f"{rel_path}#{index}: missing/malformed role; bucketed as '{UNKNOWN}'",
            }
        )
    return UNKNOWN


def _derive_family(rel_path: str, index: int, row: dict, diagnostics: list | None = None) -> str:
    for key in ("actual_executed_family", "family"):
        value = row.get(key)
        if isinstance(value, str) and value.strip():
            return value.strip()
    if diagnostics is not None:
        diagnostics.append(
            {
                "code": "unknown_family",
                "message": f"{rel_path}#{index}: missing/malformed family; bucketed as '{UNKNOWN}'",
            }
        )
    return UNKNOWN


def _signature(row: dict, phase: str, role: str, family: str) -> str:
    """Stable content signature for identity conflict/duplicate detection.

    Presence-preserving: each identity-relevant field is tagged 'P' (present,
    with its value + JSON-native type) or 'A' (absent), so an ABSENT field and an
    explicit `null` are distinct (`exit_code` missing vs `exit_code: null` are
    NOT the same attempt) and `0` / `false` / `0.0` / `"0"` stay distinct. The
    resolved grouping dimensions (phase, role, family) are included too, so the
    same `capture_id` declared under different phases (e.g. `B.1` vs `D.5`) is a
    conflict rather than a silently-collapsed duplicate.
    """
    fields = [
        [k, "P", row[k]] if k in row else [k, "A", None] for k in _SIGNATURE_FIELDS
    ]
    return json.dumps(
        {"fields": fields, "dims": [phase, role, family]}, sort_keys=True, default=str
    )


# --------------------------------------------------------------------------
# Discovery + parsing.
# --------------------------------------------------------------------------
def _is_result_file(name: str) -> bool:
    """Canonical dispatch-result files: ``*-dispatch-result.yaml`` and the
    round-suffixed variant ``*-dispatch-result.rN.yaml`` (both carry real,
    distinct per-round attempts that must be included)."""
    return bool(re.search(r"-dispatch-result(\.r[0-9]+)?\.yaml$", name))


def discover(root: Path) -> list[Path]:
    return sorted(
        (p for p in root.rglob("*.yaml") if p.is_file() and _is_result_file(p.name)),
        key=lambda p: str(p),
    )


def _valid_int(value) -> bool:
    """A genuine integer, EXCLUDING bool (Python's True/False are ints)."""
    return isinstance(value, int) and not isinstance(value, bool)


def _classify(row: dict):
    """Return (bucket, payload):
      excluded_test / wedged / failed  -> payload is None
      successful                       -> payload is the elapsed seconds
      invalid                          -> payload is the reason
                                          ('exit_code' | 'timestamp')

    Scalar-type guard: a present `exit_code` that is not a genuine int
    (bool/float/str/…) cannot be trusted to classify — Python evaluates
    `False == 0` and `0.0 == 0`, which would let `exit_code: false` / `0.0`
    fabricate a successful timing sample. Such a row is diagnosed and excluded,
    never counted.
    """
    if row.get("test_mode") is True:
        return "excluded_test", None
    # #122 invariant: a wedge is ONLY an explicit `timed_out: true`. A natural
    # provider exit 124 without it is a failure, never a wedge.
    if row.get("timed_out") is True:
        return "wedged", None
    exit_code = row.get("exit_code")
    if "exit_code" in row and not _valid_int(exit_code):
        return "invalid", "exit_code"
    # `exit_code` is now absent or a genuine int, so `exit_code == 0` is exact.
    if row.get("status") == "completed" and exit_code == 0:
        elapsed = _elapsed_seconds(row.get("started_at"), row.get("ended_at"))
        if elapsed is None:
            return "invalid", "timestamp"
        return "successful", elapsed
    # Everything else that is not a clean successful sample is a failure
    # (nonzero exit, non-`completed` status, or an indeterminate row). Excluded
    # from successful-duration statistics.
    return "failed", None


def build_report(root: Path) -> tuple[dict, bool]:
    """Compute the telemetry report. Returns (report_dict, strict_violation).

    Two passes: PASS 1 resolves every attempt's identity (a non-empty
    `capture_id`, else a deterministic `<relative-path>#<index>`) across all
    files, gathering each occurrence's content signature + source location.
    PASS 2 classifies each identity. An identity carrying more than one distinct
    signature is a conflict — malformed/ambiguous — and ALL of its occurrences
    are excluded from every statistic (never just the later one). Identical
    repeats collapse to a single counted attempt.
    """
    diagnostics: list[dict] = []
    strict_violation = False

    files = discover(root)
    files_scanned = len(files)
    rows_seen = 0

    # --- PASS 1: resolve identities -> {signatures, occurrences}. ---
    identities: dict[str, dict] = {}
    for path in files:
        rel = str(path.relative_to(root))
        try:
            doc = yaml.safe_load(path.read_text(encoding="utf-8"))
        except (OSError, yaml.YAMLError):
            strict_violation = True
            diagnostics.append(
                {"code": "file_parse_error", "message": f"{rel}: could not be read/parsed"}
            )
            continue
        results = doc.get("results") if isinstance(doc, dict) else None
        if not isinstance(results, list):
            strict_violation = True
            diagnostics.append(
                {"code": "malformed_file", "message": f"{rel}: no top-level results[] list"}
            )
            continue
        for index, row in enumerate(results):
            rows_seen += 1
            if not isinstance(row, dict):
                strict_violation = True
                diagnostics.append(
                    {"code": "malformed_row", "message": f"{rel}#{index}: row is not a mapping"}
                )
                continue
            capture_id = row.get("capture_id")
            if isinstance(capture_id, str) and capture_id.strip():
                identity = capture_id.strip()
            else:
                identity = f"{rel}#{index}"
            # Resolve grouping dims purely (no diagnostics) for the signature;
            # the counted occurrence re-derives with diagnostics in PASS 2.
            ph = _derive_phase(rel, row)
            ro = _derive_role(rel, index, row)
            fa = _derive_family(rel, index, row)
            entry = identities.setdefault(identity, {"sigs": set(), "occ": []})
            entry["sigs"].add(_signature(row, ph, ro, fa))
            entry["occ"].append((rel, index, row))

    # --- PASS 2: classify each resolved identity. ---
    groups: dict[tuple, dict] = {}
    successful_count = 0
    failed_count = 0
    wedged_count = 0
    invalid_count = 0
    excluded_test_count = 0
    duplicates_collapsed = 0

    for identity in sorted(identities):
        entry = identities[identity]
        occ = sorted(entry["occ"], key=lambda t: (t[0], t[1]))
        # Conflict: same capture_id, differing content -> ALL occurrences
        # excluded (P1a). The diagnostic cites source locations only, never the
        # raw capture_id (P2) — a capture_id may be attacker-controlled or
        # accidentally secret-bearing.
        if len(entry["sigs"]) > 1:
            strict_violation = True
            locs = ", ".join(f"{rel}#{i}" for rel, i, _ in occ)
            diagnostics.append(
                {
                    "code": "conflicting_capture_id",
                    "message": (
                        f"{len(occ)} rows share one capture_id with conflicting "
                        f"content ({locs}); all excluded"
                    ),
                }
            )
            continue
        if len(occ) > 1:
            duplicates_collapsed += len(occ) - 1  # identical repeats: count once

        rel, index, row = occ[0]
        phase = _derive_phase(rel, row, diagnostics)
        role = _derive_role(rel, index, row, diagnostics)
        family = _derive_family(rel, index, row, diagnostics)
        bucket, payload = _classify(row)

        if bucket == "excluded_test":
            excluded_test_count += 1
            continue
        if bucket == "invalid":
            invalid_count += 1
            strict_violation = True
            if payload == "exit_code":
                diagnostics.append(
                    {
                        "code": "malformed_field",
                        "message": (
                            f"{rel}#{index}: malformed 'exit_code' (not a genuine "
                            f"integer); excluded from timing"
                        ),
                    }
                )
            else:
                bad = "started_at" if _to_datetime(row.get("started_at")) is None else "ended_at"
                diagnostics.append(
                    {
                        "code": "invalid_timestamp",
                        "message": (
                            f"{rel}#{index}: invalid/naive/reversed timestamp "
                            f"(field '{bad}'); excluded from timing"
                        ),
                    }
                )
            continue

        key = (phase, role, family)
        grp = groups.setdefault(
            key, {"durations": [], "failed_count": 0, "wedged_count": 0}
        )
        if bucket == "successful":
            grp["durations"].append(payload)
            successful_count += 1
        elif bucket == "failed":
            grp["failed_count"] += 1
            failed_count += 1
        elif bucket == "wedged":
            grp["wedged_count"] += 1
            wedged_count += 1

    if duplicates_collapsed:
        diagnostics.append(
            {
                "code": "duplicate_capture_id_collapsed",
                "message": f"{duplicates_collapsed} identical duplicate capture_id row(s) counted once",
            }
        )

    ordered_groups = []
    for key in sorted(groups):
        phase, role, family = key
        grp = groups[key]
        durations = sorted(grp["durations"])
        if durations:
            median = _median(durations)
            p90 = _p90(durations)
            maximum = _num(max(durations))
            seed = p90
        else:
            median = p90 = maximum = seed = None
        ordered_groups.append(
            {
                "phase": phase,
                "role": role,
                "family": family,
                "count": len(durations),
                "failed_count": grp["failed_count"],
                "wedged_count": grp["wedged_count"],
                "median_seconds": median,
                "p90_seconds": p90,
                "max_seconds": maximum,
                "estimated_duration_seed_seconds": seed,
            }
        )

    diagnostics_sorted = sorted(diagnostics, key=lambda d: (d["code"], d["message"]))

    report = {
        "format_version": FORMAT_VERSION,
        "summary": {
            "files_scanned": files_scanned,
            "rows_seen": rows_seen,
            "successful_count": successful_count,
            "failed_count": failed_count,
            "wedged_count": wedged_count,
            "invalid_count": invalid_count,
            "excluded_test_count": excluded_test_count,
        },
        "groups": ordered_groups,
        "diagnostics": diagnostics_sorted,
    }
    return report, strict_violation


# --------------------------------------------------------------------------
# Rendering.
# --------------------------------------------------------------------------
def _cell(value) -> str:
    return "—" if value is None else str(_num(value)) if isinstance(value, (int, float)) else str(value)


def render_table(report: dict) -> str:
    headers = [
        "PHASE",
        "ROLE",
        "FAMILY",
        "COUNT",
        "FAILED",
        "WEDGED",
        "MEDIAN",
        "P90",
        "MAX",
        "SEED",
    ]
    keys = [
        "phase",
        "role",
        "family",
        "count",
        "failed_count",
        "wedged_count",
        "median_seconds",
        "p90_seconds",
        "max_seconds",
        "estimated_duration_seed_seconds",
    ]
    rows = [[_cell(g[k]) for k in keys] for g in report["groups"]]
    widths = [len(h) for h in headers]
    for row in rows:
        for i, cell in enumerate(row):
            widths[i] = max(widths[i], len(cell))

    def fmt(cells):
        return "  ".join(c.ljust(widths[i]) for i, c in enumerate(cells))

    lines = ["dispatch-telemetry (advisory-only; never certification evidence)", ""]
    lines.append(fmt(headers))
    lines.append(fmt(["-" * w for w in widths]))
    for row in rows:
        lines.append(fmt(row))
    if not rows:
        lines.append("(no dimension groups)")

    s = report["summary"]
    lines.append("")
    lines.append(
        "summary: "
        f"files={s['files_scanned']} rows={s['rows_seen']} "
        f"successful={s['successful_count']} failed={s['failed_count']} "
        f"wedged={s['wedged_count']} invalid={s['invalid_count']} "
        f"excluded_test={s['excluded_test_count']}"
    )
    lines.append(f"diagnostics: {len(report['diagnostics'])}")
    for d in report["diagnostics"]:
        lines.append(f"  [{d['code']}] {d['message']}")
    return "\n".join(lines) + "\n"


def render_json(report: dict) -> str:
    # sort_keys=True + no timestamp -> byte-identical across unchanged runs.
    return json.dumps(report, sort_keys=True, ensure_ascii=False, indent=2) + "\n"


# --------------------------------------------------------------------------
# CLI.
# --------------------------------------------------------------------------
def build_parser() -> _Parser:
    parser = _Parser(
        prog="scripts/llm-dev dispatch-telemetry",
        description="Advisory, read-only dispatch wall-clock telemetry roll-up.",
    )
    parser.add_argument("--root", help="directory to scan (default: <repo>/review-board)")
    parser.add_argument(
        "--format",
        choices=("table", "json"),
        default="table",
        help="output format (default: table)",
    )
    parser.add_argument(
        "--strict",
        action="store_true",
        help="exit nonzero (65) if malformed/ambiguous input rows are encountered",
    )
    parser.add_argument(
        "--repo-root",
        help=argparse.SUPPRESS,  # supplied by the scripts/llm-dev wrapper
    )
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

    report, strict_violation = build_report(root)

    if args.format == "json":
        sys.stdout.write(render_json(report))
    else:
        sys.stdout.write(render_table(report))

    if args.strict and strict_violation:
        print(
            "dispatch-telemetry: --strict: malformed/ambiguous input rows encountered",
            file=sys.stderr,
        )
        return 65
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
