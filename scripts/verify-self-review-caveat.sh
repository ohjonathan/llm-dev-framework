#!/usr/bin/env bash
# verify-self-review-caveat.sh — Phase 6 (v1.4+) mechanical closure
# for retro §9 guard-rail #14 + v1.3-retro ranked item 3
# (verify-verdict-frontmatter target).
#
# When a manifest declares non-empty `self_review_caveats[]`, every
# review artifact whose (family, phase) tuple matches a declared
# caveat MUST carry `self_review: true` in YAML frontmatter. The
# author family is acknowledging the P13 self-review situation in
# the artifact itself so a downstream consumer can audit the
# caveat-vs-attestation pairing without reading back to the manifest.
#
# Complements `verify-p3.sh` lines ~388–482 (P13 declared-caveat
# enforcement at manifest level) and `verify-family-dispatch.sh`
# B8.5 R-25 check (verdict frontmatter self_review marker when
# verdict.family == intent.authoring_session_family). The three
# checks are independent + additive:
#   - verify-p3:           caveats[].family ⊇ detected overlaps (manifest-level)
#   - verify-family-disp:  R-25 frontmatter when intent self-review proxy fires
#   - verify-self-review-caveat (this): every declared (family, phase)
#                          caveat must have a corresponding artifact
#                          attestation in frontmatter
#
# Default discovery (bundle-time): validate the two bundled example
# manifests. Walk artifacts whose paths derive from each manifest's
# `artifacts.family_verdict` template (substituting <phase> with the
# caveat's phases + <family> with the caveat's family + <role> with
# wildcard). Missing files → no-op exit 0 (no enforcement when no
# artifacts on disk).
#
# Adopter-time invocation: pass `--manifest <path>` to validate a
# single deliverable manifest.
#
# Empty / absent self_review_caveats[] → silent exit 0.
#
# Exit codes:
#   0 — all checks pass (including the no-op no-artifacts-on-disk path)
#   1 — FAIL (artifact lacks self_review: true frontmatter when caveat
#       declares the (family, phase) overlap; or frontmatter unparseable)
#   2 — prerequisite unavailable (python3 or pyyaml missing)
#
# Dependency: `python3` with pyyaml.
#
# Reference: framework.md § P13 + manifest schema field
# `self_review_caveats` + verify-family-dispatch.sh § B8.5 (R-25).

set -euo pipefail

here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
bundle="$(cd "$here/.." && pwd)"

if [[ "${1:-}" == "--manifest" ]]; then
  if [[ -z "${2:-}" || ! -r "$2" ]]; then
    echo "usage: verify-self-review-caveat.sh [--manifest <path>]" >&2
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
  echo "verify-self-review-caveat: SKIP (python3 missing)" >&2
  exit 2
fi

if ! python3 -c "import yaml" >/dev/null 2>&1; then
  echo "verify-self-review-caveat: SKIP (python3 pyyaml missing)" >&2
  exit 2
fi

# ---- main verification ----------------------------------------------

python3 - "$bundle" "${manifests[@]}" <<'PY'
import sys, os, re, glob, yaml
from pathlib import Path

bundle = Path(sys.argv[1])
repo_root = bundle.parent.parent if bundle.parent.name == "frameworks" else bundle
manifests = sys.argv[2:]


def parse_frontmatter(text):
    """Return (frontmatter_dict, parse_error_or_None).

    Mirrors verify-family-dispatch.sh `parse_verdict_frontmatter` shape
    but returns the parse error explicitly so the caller can distinguish
    missing-frontmatter from malformed-frontmatter.
    """
    if not text.startswith("---"):
        return ({}, "no leading `---` delimiter")
    end = text.find("\n---", 3)
    if end < 0:
        return ({}, "missing closing `---` delimiter")
    try:
        fm = yaml.safe_load(text[3:end]) or {}
    except yaml.YAMLError as e:
        return ({}, f"yaml parse error: {e}")
    if not isinstance(fm, dict):
        return ({}, f"frontmatter is not a mapping: {type(fm).__name__}")
    return (fm, None)


def derive_caveat_globs(family_verdict_tpl, family, phases, repo_root):
    """For a single caveat (family, phases[]), return list of (phase,
    glob_pattern) tuples covering the artifacts the caveat applies to.
    Substitutes <phase> + <family> with literals; other tokens
    (<role>, etc.) become wildcards.
    """
    if not family_verdict_tpl:
        return []
    out = []
    for phase in phases:
        pat = family_verdict_tpl
        pat = pat.replace("<phase>", phase)
        pat = pat.replace("<family>", family)
        pat = re.sub(r"<[^>]+>", "*", pat)
        if not os.path.isabs(pat):
            pat = str(repo_root / pat)
        out.append((phase, pat))
    return out


overall_rc = 0
total_checked = 0
total_no_op = 0
for mpath in manifests:
    try:
        with open(mpath) as f:
            m = yaml.safe_load(f) or {}
    except Exception as e:
        print(
            f"verify-self-review-caveat: FAIL — cannot parse {mpath}: {e}",
            file=sys.stderr,
        )
        overall_rc = 1
        continue

    caveats = m.get("self_review_caveats") or []
    if not caveats:
        total_no_op += 1
        continue

    artifacts = m.get("artifacts") or {}
    family_verdict_tpl = artifacts.get("family_verdict") or ""
    if not family_verdict_tpl:
        # Cannot enumerate candidate paths → no-op.
        total_no_op += 1
        continue

    for caveat in caveats:
        if not isinstance(caveat, dict):
            continue
        fam = (caveat.get("family") or "").strip()
        phases = caveat.get("phases") or []
        if not fam or not phases:
            continue

        for phase, glob_pat in derive_caveat_globs(
            family_verdict_tpl, fam, phases, repo_root
        ):
            for path_str in glob.glob(glob_pat):
                artifact = Path(path_str)
                total_checked += 1
                try:
                    text = artifact.read_text(encoding="utf-8", errors="replace")
                except Exception as e:
                    print(
                        f"verify-self-review-caveat: FAIL {mpath}: cannot "
                        f"read {artifact}: {e}",
                        file=sys.stderr,
                    )
                    overall_rc = 1
                    continue
                fm, parse_err = parse_frontmatter(text)
                try:
                    rel = artifact.relative_to(repo_root)
                except ValueError:
                    rel = artifact
                if parse_err is not None:
                    print(
                        f"verify-self-review-caveat: FAIL {mpath}: artifact "
                        f"{rel} for caveat (family={fam}, phase={phase}) "
                        f"has unparseable frontmatter: {parse_err}",
                        file=sys.stderr,
                    )
                    overall_rc = 1
                    continue
                # Frontmatter family must also match the caveat family —
                # the glob pattern includes <family> as a literal so this
                # is a defense-in-depth assertion against a mis-named
                # artifact (filename says family X, frontmatter says Y).
                fm_family = fm.get("family")
                if fm_family is not None and fm_family != fam:
                    # Filename matched caveat family but frontmatter
                    # disagrees — skip this artifact (it is mis-named,
                    # not a self-review under this caveat). verify-
                    # family-dispatch.sh F13 catches frontmatter/intent
                    # disagreement separately.
                    continue
                self_review = fm.get("self_review")
                if self_review is True:
                    continue
                if "self_review" not in fm:
                    print(
                        f"verify-self-review-caveat: FAIL {mpath}: artifact "
                        f"{rel} (family={fam}, phase={phase}) covered by a "
                        f"declared self_review_caveats[] entry must carry "
                        f"`self_review: true` in YAML frontmatter, but the "
                        f"key is absent. P13 + R-25: every declared self-"
                        f"review overlap requires a frontmatter attestation "
                        f"on the artifact itself.",
                        file=sys.stderr,
                    )
                else:
                    print(
                        f"verify-self-review-caveat: FAIL {mpath}: artifact "
                        f"{rel} (family={fam}, phase={phase}) covered by a "
                        f"declared self_review_caveats[] entry has "
                        f"`self_review: {self_review!r}` (must be "
                        f"`true`).",
                        file=sys.stderr,
                    )
                overall_rc = 1

if overall_rc == 0:
    if total_checked == 0:
        print(
            f"verify-self-review-caveat: OK (no-op: {total_no_op} "
            f"manifest(s) without declared caveats or matching on-disk "
            f"artifacts)"
        )
    else:
        print(
            f"verify-self-review-caveat: OK ({total_checked} caveat-"
            f"covered artifact(s) attested, {total_no_op} manifest(s) no-op)"
        )

sys.exit(overall_rc)
PY
