#!/usr/bin/env bash
# check-handoff.sh — v1.3
#
# Mechanical 0-setup check that catches the two recurring handoff-template
# drift failure modes observed on D4, D5+D6, and D7 (three consecutive
# deliverables; carry-forward from the D4 and D5+D6 retros):
#
#   A. `pydantic` appears in `scope.forbidden_symbols` while Phase C's
#      `smoke_checks` reference pydantic (i.e., Phase C uses it).
#      Handoff-template generator inherited `pydantic` from D2's
#      schema-deliverable forbidden set; every Pydantic-using deliverable
#      since has had to strip it at plan time.
#
#   B. Phase C `implementation-author` family is also assigned as Phase D.2
#      `adversarial`. This is stricter than verify-p3's v1.2 provider-level
#      adversarial-family invariant (which compares against Phase A author
#      providers) — check-handoff enforces **family-level** equality between
#      the C-author and D.2-adversarial, catching the codex self-review
#      chain that D4/D5+D6/D7 all hit (FL#0 / FL#0-B / D-2).
#
# Usage:
#   bash scripts/check-handoff.sh --manifest <path>
#
# Exit codes:
#   0  — both checks pass.
#   1  — at least one check fails (see stderr for details).
#   64 — usage error.

set -u

manifest=""

while [[ $# -gt 0 ]]; do
  case "$1" in
    --manifest)
      shift
      manifest="${1:-}"
      ;;
    -h|--help)
      sed -n '2,30p' "$0"
      exit 0
      ;;
    *)
      echo "check-handoff: unknown argument: $1" >&2
      echo "usage: bash scripts/check-handoff.sh --manifest <path>" >&2
      exit 64
      ;;
  esac
  shift || true
done

if [[ -z "$manifest" || ! -r "$manifest" ]]; then
  echo "check-handoff: --manifest <path> is required and must be readable" >&2
  exit 64
fi

python3 - "$manifest" <<'PY'
import re, sys, yaml

path = sys.argv[1]
with open(path) as f:
    m = yaml.safe_load(f)

rc = 0

def _version_tuple(v):
    try:
        return tuple(int(x) for x in str(v).split("."))
    except Exception:
        return (0, 0, 0)

manifest_version = m.get("manifest_version", "1.0.0")
# v1.3+ version gate — Checks A and B are v1.3 rules; pre-v1.3
# manifests (v1.0.0 / v1.1.0 / v1.1.1 / v1.2.0) skip these checks
# silently to preserve the CHANGELOG non-goal "manifest contracts
# preserved." Mirrors the v1.2 adversarial-family-invariant pattern
# in verify-p3.sh. Closes CLAUDE-BLK-2.
if _version_tuple(manifest_version) >= (1, 3, 0):
    # ---------------------------------------------------------------
    # Check A: pydantic in forbidden_symbols while Phase C uses pydantic
    # ---------------------------------------------------------------
    forbidden = set(m.get("scope", {}).get("forbidden_symbols", []) or [])
    # Phase C smoke-check commands — the most reliable signal that the
    # deliverable actually depends on pydantic (smoke-check bodies import
    # or exercise pydantic models).
    smoke_cmds = []
    for phase_block in m.get("smoke_checks", []) or []:
        if phase_block.get("phase") == "C":
            for check in phase_block.get("checks", []) or []:
                smoke_cmds.append(check.get("command", "") or "")

    # CLAUDE-MIN-10: word-boundary match avoids false positives on
    # `pydantic_core`, `pydantic-extra-types`, etc.
    pyd_re = re.compile(r"(?<![A-Za-z0-9_])pydantic(?![A-Za-z0-9_])")

    if "pydantic" in forbidden and any(pyd_re.search(cmd) for cmd in smoke_cmds):
        print(
            f"check-handoff: {path}: `pydantic` is in scope.forbidden_symbols "
            f"but Phase C smoke_checks reference pydantic — Phase C uses "
            f"pydantic as the framework's lightweight-impl default. Drop "
            f"pydantic from forbidden_symbols (keep sqlite3.connect and "
            f"state.db if the deliverable should not touch D1's storage). "
            f"Carry-forward from D4 FL#0-A + D5+D6 FL#0-A + D7 D-1 — three "
            f"consecutive deliverables required this manual correction at "
            f"plan time.",
            file=sys.stderr,
        )
        rc = 1

    # ---------------------------------------------------------------
    # Check B: Phase C implementation-author == any Phase D.2 review role
    # (family-level, stricter than verify-p3's provider-level invariant)
    # CLAUDE-SF-11: widened from adversarial-only to any post-C review role
    # (peer / alignment / adversarial / product / meta-consolidator /
    # verifier). The D4 FL#3 / D7 §5 "codex self-review chain" pattern
    # hit multiple D-phase roles, not just adversarial.
    # ---------------------------------------------------------------
    REVIEW_ROLES = {"peer", "alignment", "adversarial", "product",
                    "meta-consolidator", "verifier"}
    assignments = m.get("model_assignments", []) or []
    c_authors = set()
    d2_reviewers = set()
    for entry in assignments:
        phase = entry.get("phase")
        amap = entry.get("assignments", {}) or {}
        if phase == "C":
            for fam, role in amap.items():
                if role == "implementation-author":
                    c_authors.add(fam)
        if phase == "D.2":
            for fam, role in amap.items():
                if role in REVIEW_ROLES:
                    d2_reviewers.add((fam, role))

    d2_reviewer_families = {f for f, _ in d2_reviewers}
    overlap = c_authors & d2_reviewer_families
    if overlap:
        # Build per-family role list for the error message
        overlap_detail = []
        for fam in sorted(overlap):
            roles = sorted({r for f, r in d2_reviewers if f == fam})
            overlap_detail.append(f"{fam} ({', '.join(roles)})")
        print(
            f"check-handoff: {path}: family(ies) {', '.join(overlap_detail)} "
            f"hold BOTH `implementation-author` on Phase C AND one or more "
            f"review roles on Phase D.2. This is stricter than verify-p3's "
            f"v1.2 provider-level adversarial-family invariant — "
            f"check-handoff enforces family-level equality on every D.2 "
            f"review role to catch the codex self-review chain (D4 "
            f"FL#0-B + D5+D6 FL#0-B + D7 D-2). Swap D.2 review roles to "
            f"non-C-author families at plan time.",
            file=sys.stderr,
        )
        rc = 1

siblings = m.get("sibling_deliverable_ids") or []
if siblings:
    # CLAUDE-MIN-11: truncate long lists in the NOTE output — for
    # large sibling lists (hypothetical pre-maxItems schemas or an
    # adopter fork that raised the cap), don't dump 50 IDs on one
    # line. Show first 5 + "... and N more".
    shown = sorted(siblings)
    if len(shown) > 5:
        display = shown[:5] + [f"... and {len(shown) - 5} more"]
    else:
        display = shown
    print(
        f"check-handoff: NOTE — {path} declares "
        f"sibling_deliverable_ids: {display}. "
        f"Reciprocity check (each sibling's manifest reciprocally lists "
        f"this deliverable's `id`) is the orchestrator's manual duty at "
        f"0-setup. See playbook.md § Parallel execution.",
        file=sys.stderr,
    )

if rc == 0:
    print(f"check-handoff: OK — handoff checks pass for {path}")
sys.exit(rc)
PY
