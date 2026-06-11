#!/usr/bin/env bash
# review-seats.sh — v1.11.0 (issue #64 item 6, "Adopter Retro Ergonomics")
#
# Prints a per-phase review-seat plan derived from a manifest's
# model_assignments: required seats vs assigned (family:role), the author
# family, advisory sidecars, supplemental same-provider reviews, the total
# reviewer/verifier worker-session count, and GAP lines for missing
# required seats.
#
# Seat-floor model MIRRORS scripts/verify-p3.sh:
#   - B.1 / D.2: peer + alignment + adversarial seats AND >=3 distinct
#     non-author engineering families (+ product when user_facing: true).
#   - B.2: a `product` seat is required ONLY when user_facing: true
#     (the v1.1 P3 user-facing extension). B.2 carries NO engineering
#     floor here — legacy manifests without B.2 engineering rows must
#     not be reported as gapped by this informational surface.
#   - B.3 / D.3: a meta-consolidator seat under consolidation_mode
#     `external` (the default); `fast-path` and
#     `author-direct-with-external-lens` consolidate without one.
#   - D.5: >=3 distinct non-author verifier families, of which >=1 must
#     carry countable evidence. Families whose evidence cap resolves to
#     `static-inspection` (explicit, or framework-default when any
#     capability is false) are advisory-only seats: Template 15's
#     evidence rule and Template 07's verdict-presence rule disregard
#     their verdicts when counting verifier participation, so a D.5
#     bench where EVERY seat is advisory-only is a GAP — the gate could
#     never count a verifier artifact. Advisory seats still count
#     toward the 3-family floor (verify-p3.sh parity; Template 15's
#     "the three verifiers ... must between them cover every blocker
#     with at least one direct-run or orchestrator-preflight
#     verification" includes them on the bench).
#
# advisory_sidecars[] (non-cardinality) and supplemental_reviews[]
# (same-provider passes that are NEVER strict-P3 receipts) are echoed on
# separate summary lines so neither is mistaken for a counted seat.
#
# Default exit is 0 even with gaps (informational); --check exits 1 when
# any GAP line is printed. examples/review-seats-fixture.sh cross-checks
# this script against verify-p3.sh to pin the two seat models together.
#
# Dependency: python3 with pyyaml.

set -euo pipefail

usage() {
  cat <<'USAGE'
usage: review-seats.sh [--check] [--phase <id>] <manifest-path>

Prints the per-phase review-seat plan for a deliverable manifest:
required seats vs assigned (family:role) for B.1 / B.2 / B.3 / D.2 /
D.3 / D.5, the author family, advisory sidecars, supplemental
same-provider reviews, and GAP lines for missing required seats.

  --check        exit 1 when any GAP line is printed
                 (default: exit 0, informational)
  --phase <id>   restrict the table and GAP lines to one phase
                 (e.g. B.1, B.2, B.3, D.2, D.3, D.5)

Exit codes: 0 ok / informational; 1 --check with gaps printed;
2 missing deps (python3 / pyyaml) or unreadable manifest; 64 usage.
USAGE
}

check=0
phase_filter=""
manifest_arg=""
while [[ $# -gt 0 ]]; do
  case "$1" in
    --check) check=1 ;;
    --phase)
      shift
      phase_filter="${1:-}"
      if [[ -z "$phase_filter" ]]; then
        usage >&2
        exit 64
      fi
      ;;
    -h|--help) usage; exit 0 ;;
    --*) usage >&2; exit 64 ;;
    *)
      if [[ -z "$manifest_arg" ]]; then
        manifest_arg="$1"
      else
        usage >&2
        exit 64
      fi
      ;;
  esac
  shift || true
done

if [[ -z "$manifest_arg" ]]; then
  usage >&2
  exit 64
fi
if [[ ! -r "$manifest_arg" ]]; then
  echo "review-seats: cannot read manifest: $manifest_arg" >&2
  exit 2
fi

if ! command -v python3 >/dev/null 2>&1; then
  echo "review-seats: SKIP (python3 missing)" >&2
  exit 2
fi
if ! python3 -c "import yaml" >/dev/null 2>&1; then
  echo "review-seats: SKIP (python3 pyyaml missing)" >&2
  exit 2
fi

python3 - "$manifest_arg" "$check" "$phase_filter" <<'PY'
import sys
from collections import defaultdict

import yaml

manifest_path = sys.argv[1]
check_flag = sys.argv[2] == "1"
phase_filter = sys.argv[3]

try:
    with open(manifest_path) as f:
        m = yaml.safe_load(f)
except Exception as exc:  # unparseable manifest == unreadable (repo convention)
    print(f"review-seats: cannot parse manifest {manifest_path}: {exc}", file=sys.stderr)
    sys.exit(2)
if not isinstance(m, dict):
    print(f"review-seats: manifest {manifest_path} is not a YAML mapping", file=sys.stderr)
    sys.exit(2)

mid = m.get("id", "unknown")
version = m.get("manifest_version", "unknown")
user_facing = bool(m.get("user_facing", False))
assignments = m.get("model_assignments") or []
consolidation_mode = m.get("consolidation_mode") or "external"
cap_matrix = m.get("cli_capability_matrix") or {}
advisory_sidecars = m.get("advisory_sidecars") or []
supplemental_reviews = m.get("supplemental_reviews") or []
authorship = m.get("authorship") or {}

# --- Author family: phase-A spec-author role (mirrors verify-p3.sh);
# fall back to authorship.deliverable_author_families / _family (v1.10.3+).
author_families = []
for entry in assignments:
    if not isinstance(entry, dict):
        continue
    if entry.get("phase") == "A":
        for fam, role in (entry.get("assignments") or {}).items():
            if role == "spec-author" and fam not in author_families:
                author_families.append(fam)
author_source = "phase A spec-author"
if not author_families and isinstance(authorship, dict):
    declared = authorship.get("deliverable_author_families") or []
    single = authorship.get("deliverable_author_family")
    if declared:
        author_families = [f for f in declared if f]
        author_source = "authorship.deliverable_author_families"
    elif single:
        author_families = [single]
        author_source = "authorship.deliverable_author_family"
author_set = set(author_families)

# --- Aggregate (family, role) pairs per phase across ALL list entries
# (the same phase may appear in multiple model_assignments items — P10
# same-family-separate-session pattern).
phase_pairs = defaultdict(list)
for entry in assignments:
    if not isinstance(entry, dict):
        continue
    ph = entry.get("phase")
    for fam, role in (entry.get("assignments") or {}).items():
        phase_pairs[ph].append((fam, role))


def roles_on(ph):
    return {r for _f, r in phase_pairs.get(ph, [])}


def fams_with_role(ph, role):
    return {f for f, r in phase_pairs.get(ph, []) if r == role}


def engineering_fams(ph):
    # Mirrors verify-p3.sh: Product seats never count toward the
    # engineering >=3 floor.
    return {f for f, r in phase_pairs.get(ph, []) if r != "product"}


def evidence_cap_of(fam):
    caps = cap_matrix.get(fam)
    if isinstance(caps, dict):
        return caps.get("evidence_cap")
    return None


def advisory_only(fam):
    """Resolved advisory-only status for a D.5 verifier seat (mirrors
    verify-p3.sh's Template 15 halt-rule logic): explicit
    evidence_cap: static-inspection, OR cap absent while any capability
    is false (framework-default resolves to static-inspection —
    framework.md § Framework-default evidence caps)."""
    cap = evidence_cap_of(fam)
    if cap == "static-inspection":
        return True
    caps = cap_matrix.get(fam)
    if cap is None and isinstance(caps, dict):
        return any(caps.get(k) is False for k in ("shell", "git", "test_runner"))
    return False


# --- Build table rows (B.1, B.2, B.3, D.2, D.3, D.5 — only phases
# present in model_assignments or required by rules).
TABLE_PHASES = ["B.1", "B.2", "B.3", "D.2", "D.3", "D.5"]
rows = []
for ph in TABLE_PHASES:
    declared = ph in phase_pairs
    if ph in ("B.1", "D.2"):
        show = True
        required = "peer + alignment + adversarial" + (" + product" if user_facing else "")
    elif ph == "B.2":
        # NO engineering floor on B.2 in this surface; product-only when
        # user_facing (v1.1 P3 user-facing extension).
        show = declared or user_facing
        required = "product" if user_facing else "(none)"
    elif ph in ("B.3", "D.3"):
        show = declared or consolidation_mode == "external"
        required = "meta-consolidator (or fast-path)"
    else:  # D.5
        show = True
        required = ">=3 verifier families (non-author; >=1 with countable evidence)"
    if not show:
        continue
    tokens = []
    for fam, role in phase_pairs.get(ph, []):
        token = f"{fam}:{role}"
        if ph == "D.5" and role == "verifier" and advisory_only(fam):
            cap_label = "evidence_cap=static-inspection"
            if evidence_cap_of(fam) is None:
                cap_label += " (framework-default)"
            token += f" [{fam}: {cap_label} -> advisory-only seat]"
        tokens.append(token)
    if tokens:
        assigned = ", ".join(tokens)
    elif ph in ("B.3", "D.3") and consolidation_mode != "external":
        assigned = f"(none; consolidation_mode: {consolidation_mode})"
    else:
        assigned = "(none)"
    rows.append((ph, required, assigned))

# --- Gap detection (mirrors verify-p3.sh floors).
gaps = []  # (phase, line)


def add_gap(ph, seat_phrase, reason):
    gaps.append((ph, f"GAP {ph}: no {seat_phrase} seat in any model_assignments entry ({reason})"))


for ph in ("B.1", "D.2"):
    missing_role = False
    for role in ("peer", "alignment", "adversarial"):
        if not fams_with_role(ph, role):
            missing_role = True
            add_gap(
                ph,
                role,
                f"strict P3 requires peer + alignment + adversarial review seats on {ph}; verify-p3.sh enforces",
            )
    non_author_eng = engineering_fams(ph) - author_set
    if not missing_role and len(non_author_eng) < 3:
        add_gap(
            ph,
            "third distinct non-author engineering family",
            f"strict P3 requires >=3 distinct non-author engineering families on {ph}; "
            f"found {len(non_author_eng)}: {sorted(non_author_eng)}",
        )

if user_facing:
    for ph in ("B.1", "B.2", "D.2"):
        if "product" not in roles_on(ph):
            add_gap(
                ph,
                "product",
                "user_facing: true requires a Product reviewer on B.1/B.2/D.2; verify-p3.sh enforces",
            )

for ph in ("B.3", "D.3"):
    if consolidation_mode == "external" and "meta-consolidator" not in roles_on(ph):
        add_gap(
            ph,
            "meta-consolidator",
            f"consolidation_mode: external requires a dispatched meta-consolidator at {ph}; "
            "fast-path / author-direct-with-external-lens consolidate without one",
        )

d5_verifiers = fams_with_role("D.5", "verifier")
d5_non_author = d5_verifiers - author_set
d5_advisory = {f for f in d5_verifiers if advisory_only(f)}
d5_countable = d5_non_author - d5_advisory
if not d5_verifiers:
    add_gap(
        "D.5",
        "verifier",
        "strict P3 requires >=3 distinct non-author verifier families on D.5; found 0",
    )
elif len(d5_non_author) < 3:
    add_gap(
        "D.5",
        "third distinct non-author verifier family",
        f"strict P3 requires >=3 distinct non-author verifier families on D.5; "
        f"found {len(d5_non_author)}: {sorted(d5_non_author)}",
    )
# Verifier-participation floor (issue #64 PR review): static-inspection
# verifier verdicts are advisory — Template 15's evidence rule and
# Template 07's verdict-presence rule disregard them when counting
# verifier participation, so a bench where EVERY seat is advisory-only
# can never satisfy the gate. >=1 countable (direct-run /
# orchestrator-preflight capable) non-author verifier is required.
if d5_verifiers and not d5_countable:
    add_gap(
        "D.5",
        "countable-evidence verifier (direct-run / orchestrator-preflight)",
        f"every assigned D.5 verifier family resolves to "
        f"evidence_cap: static-inspection ({sorted(d5_advisory)}); advisory "
        f"verdicts are disregarded when counting verifier participation "
        f"(Template 15 evidence rule; Template 07 verdict-presence)",
    )
d5_advisory_note = None
if d5_countable and d5_advisory:
    remaining = (
        f"{len(d5_countable)} countable verifier family remains"
        if len(d5_countable) == 1
        else f"{len(d5_countable)} countable verifier families remain"
    )
    d5_advisory_note = (
        f"note: D.5 advisory-only seat(s) {sorted(d5_advisory)} do not count toward "
        f"verifier participation at the final-approval gate (Template 15 evidence "
        f"rule; Template 07 verdict-presence) — {remaining}."
    )

# --- Summary lines.
REVIEW_ROLES = {"peer", "alignment", "adversarial", "product", "verifier", "meta-consolidator"}
total_sessions = 0
for entry in assignments:
    if not isinstance(entry, dict):
        continue
    for _fam, role in (entry.get("assignments") or {}).items():
        if role in REVIEW_ROLES:
            total_sessions += 1

advisory_items = [
    f"{s.get('family', '?')}:{s.get('role', '?')}"
    for s in advisory_sidecars
    if isinstance(s, dict)
]
supplemental_items = [
    f"{s.get('id', '?')} ({s.get('phase', '?')} {s.get('family', '?')}:{s.get('role', '?')})"
    for s in supplemental_reviews
    if isinstance(s, dict)
]

# --- Output.
print(f"review-seats: {mid}  (manifest_version {version}, user_facing: {str(user_facing).lower()})")
if author_families:
    print(f"author family: {', '.join(author_families)}  ({author_source})")
else:
    print("author family: unknown  (no phase A spec-author or authorship declaration)")

shown_rows = [r for r in rows if not phase_filter or r[0] == phase_filter]
w_phase = max([len("phase")] + [len(r[0]) for r in shown_rows])
w_req = max([len("required seats")] + [len(r[1]) for r in shown_rows])
print()
print(f"{'phase':<{w_phase}}  {'required seats':<{w_req}}  assigned (family:role)")
for ph, required, assigned in shown_rows:
    print(f"{ph:<{w_phase}}  {required:<{w_req}}  {assigned}")

if user_facing:
    print()
    print(
        "NOTE user_facing: true adds a Product reviewer to BOTH design rounds — "
        "B.1 AND B.2 — plus D.2. A full B.2 round is mandatory even for a small fix "
        "(framework.md § P3 user-facing extension; verify-p3.sh enforces)."
    )

if d5_advisory_note and (not phase_filter or phase_filter == "D.5"):
    print()
    print(d5_advisory_note)

print()
print(f"advisory sidecars (non-cardinality): {', '.join(advisory_items) if advisory_items else 'none'}")
print(
    "supplemental same-provider reviews (NOT strict-P3 receipts): "
    + (", ".join(supplemental_items) if supplemental_items else "none")
)
print(f"total reviewer/verifier worker sessions: {total_sessions}")

shown_gaps = [line for ph, line in gaps if not phase_filter or ph == phase_filter]
if shown_gaps:
    print()
    for line in shown_gaps:
        print(line)

sys.exit(1 if (check_flag and shown_gaps) else 0)
PY
