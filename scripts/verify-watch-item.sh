#!/usr/bin/env bash
# verify-watch-item.sh — Phase 6 (v1.4+) mechanical closure for retro
# §9 guard-rail #10 + §5 M3.
#
# When a manifest declares `watch_item:`, every B.1 / B.3 / D.2 / D.3 /
# D.4 / D.5 review artifact for that deliverable MUST carry a
# `## Watch-item re-attestation` section per Template 06 § P15 rule 1.
# This script enforces section-presence + at-least-one-CLEAN/BREACHED-
# row per artifact.
#
# Default discovery (bundle-time): validate the two bundled example
# manifests. Walk artifacts whose paths derive from each manifest's
# `artifacts.family_verdict` and `artifacts.canonical_verdict`
# templates (substituting <phase> with the six review phases +
# <family> / <role> with wildcards). Missing files → no-op exit 0
# (no enforcement when no artifacts on disk).
#
# Adopter-time invocation: pass `--manifest <path>` to validate a
# single deliverable manifest. Same artifact-discovery shape via
# `artifacts.family_verdict` + `artifacts.canonical_verdict`.
#
# Watch-item absent / empty / null → silent exit 0 (backward-compat
# with v1.0.0–v1.3.0 manifests + v1.4 adopters who do not declare a
# watch-item).
#
# Exit codes:
#   0 — all checks pass (including the no-op no-artifacts-on-disk path)
#   1 — FAIL (section missing, or section present but no CLEAN/BREACHED row)
#   2 — prerequisite unavailable (python3 or pyyaml missing)
#
# Dependency: `python3` with pyyaml.
#
# Reference: templates/06-meta-consolidator.md § Watch-item re-attestation
# (P15 rule 1) + manifest schema field `watch_item`.

set -euo pipefail

here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
bundle="$(cd "$here/.." && pwd)"

# v1.2-style --manifest dispatch (matches verify-p3.sh shape).
if [[ "${1:-}" == "--manifest" ]]; then
  if [[ -z "${2:-}" || ! -r "$2" ]]; then
    echo "usage: verify-watch-item.sh [--manifest <path>]" >&2
    exit 1
  fi
  manifests=("$2")
else
  manifests=(
    "$bundle/manifest/example-manifest.yaml"
    "$bundle/manifest/example-user-facing-manifest.yaml"
  )
fi

# ---- prerequisite check ---------------------------------------------

if ! command -v python3 >/dev/null 2>&1; then
  echo "verify-watch-item: SKIP (python3 missing)" >&2
  exit 2
fi

if ! python3 -c "import yaml" >/dev/null 2>&1; then
  echo "verify-watch-item: SKIP (python3 pyyaml missing)" >&2
  exit 2
fi

# ---- main verification ----------------------------------------------

python3 - "$bundle" "${manifests[@]}" <<'PY'
import sys, os, re, glob, yaml
from pathlib import Path

bundle = Path(sys.argv[1])
# Repo root resolution mirrors verify-family-dispatch.sh: when bundle
# sits two levels under repo root (frameworks/<name>/), go up two
# directories; otherwise treat bundle itself as the repo root (used
# in adopter installs that vendor the bundle elsewhere).
repo_root = bundle.parent.parent if bundle.parent.name == "frameworks" else bundle
manifests = sys.argv[2:]

# P15 rule 1 enumerates the six review-artifact phases that MUST carry
# the section. B.2 / D.1 / etc. are explicitly out of scope.
REVIEW_PHASES = ("B.1", "B.3", "D.2", "D.3", "D.4", "D.5")

# Heading anchor — match the canonical prefix; trailing `(v1.4+)` or
# similar version annotations are accepted via \b. The hyphenation
# (`Watch-item re-attestation`) is canonical; near-misses without the
# hyphens (e.g., "Watch item reattestation") will not match.
HEADING_RE = re.compile(r"^## Watch-item re-attestation\b", re.MULTILINE)
NEXT_H2_RE = re.compile(r"^## ", re.MULTILINE)
ATTESTATION_TOKEN_RE = re.compile(r"\b(CLEAN|BREACHED)\b")


def derive_candidates(family_verdict_tpl, canonical_verdict_tpl, repo_root):
    """Return list of (phase, Path) for every on-disk artifact whose
    filename matches the manifest's family_verdict / canonical_verdict
    template substituted with the six review phases + wildcards for
    other tokens.
    """
    candidates = []
    seen = set()
    for tpl, phases in (
        (family_verdict_tpl,    REVIEW_PHASES),
        (canonical_verdict_tpl, ("B.3", "D.3")),  # consolidator phases only
    ):
        if not tpl:
            continue
        for phase in phases:
            pat = tpl.replace("<phase>", phase)
            pat = re.sub(r"<[^>]+>", "*", pat)
            if not os.path.isabs(pat):
                pat = str(repo_root / pat)
            for path_str in glob.glob(pat):
                key = (phase, path_str)
                if key in seen:
                    continue
                seen.add(key)
                candidates.append((phase, Path(path_str)))
    return candidates


def check_artifact(text):
    """Return None on PASS or a short reason string on FAIL."""
    m_head = HEADING_RE.search(text)
    if not m_head:
        return "missing-section"
    body_start = m_head.end()
    m_next = NEXT_H2_RE.search(text, body_start)
    body = text[body_start:(m_next.start() if m_next else len(text))]
    if not ATTESTATION_TOKEN_RE.search(body):
        return "empty-section"
    return None


overall_rc = 0
total_checked = 0
total_no_op = 0
for mpath in manifests:
    try:
        with open(mpath) as f:
            m = yaml.safe_load(f) or {}
    except Exception as e:
        print(f"verify-watch-item: FAIL — cannot parse {mpath}: {e}", file=sys.stderr)
        overall_rc = 1
        continue

    watch_item = (m.get("watch_item") or "").strip()
    if not watch_item:
        total_no_op += 1
        continue

    artifacts = m.get("artifacts") or {}
    family_verdict_tpl    = artifacts.get("family_verdict")    or ""
    canonical_verdict_tpl = artifacts.get("canonical_verdict") or ""
    if not family_verdict_tpl and not canonical_verdict_tpl:
        # Cannot enumerate candidate paths → no-op (nothing to check).
        total_no_op += 1
        continue

    candidates = derive_candidates(family_verdict_tpl, canonical_verdict_tpl, repo_root)
    if not candidates:
        # Manifest declares watch-item but no review artifacts on disk
        # yet (deliverable not dispatched, or artifacts elsewhere). No-op.
        total_no_op += 1
        continue

    for phase, artifact in candidates:
        total_checked += 1
        try:
            text = artifact.read_text(encoding="utf-8", errors="replace")
        except Exception as e:
            print(
                f"verify-watch-item: FAIL {mpath}: cannot read {artifact}: {e}",
                file=sys.stderr,
            )
            overall_rc = 1
            continue
        reason = check_artifact(text)
        if reason is None:
            continue
        try:
            rel = artifact.relative_to(repo_root)
        except ValueError:
            rel = artifact
        if reason == "missing-section":
            print(
                f"verify-watch-item: FAIL {mpath}: review artifact {rel} "
                f"(phase {phase}) missing required `## Watch-item "
                f"re-attestation` section. Template 06 § P15 rule 1 "
                f"requires the section on every B.1 / B.3 / D.2 / D.3 / "
                f"D.4 / D.5 review artifact when manifest declares "
                f"watch_item: {watch_item[:80]!r}.",
                file=sys.stderr,
            )
        elif reason == "empty-section":
            print(
                f"verify-watch-item: FAIL {mpath}: review artifact {rel} "
                f"(phase {phase}) has `## Watch-item re-attestation` "
                f"heading but no per-lens CLEAN/BREACHED attestation row "
                f"in the section body. P15 rule 1 requires per-lens "
                f"attestation; carry-forward CLEAN from a prior round is "
                f"not sufficient (P15 rule 4).",
                file=sys.stderr,
            )
        overall_rc = 1

if overall_rc == 0:
    if total_checked == 0:
        print(
            f"verify-watch-item: OK (no-op: {total_no_op} manifest(s) without "
            f"on-disk review artifacts to check)"
        )
    else:
        print(
            f"verify-watch-item: OK ({total_checked} artifact(s) checked, "
            f"{total_no_op} manifest(s) no-op)"
        )

sys.exit(overall_rc)
PY
