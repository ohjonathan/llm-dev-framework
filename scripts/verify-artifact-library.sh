#!/usr/bin/env bash
# verify-artifact-library.sh — validate the Artifact Library (V2-I95).
#
# Validates the WHOLE templates/artifacts/ library (the six V2-I95 GitHub-boundary
# accelerators plus any other accelerators already shipped there), enforcing the
# non-gating metadata contract from docs/v2/artifact-library-proposal.md and the
# shipped-template dialect. It is deliberately scoped to that contract — not a
# general Markdown or lifecycle schema engine.
#
# Fail-closed policy: missing python3 or PyYAML is a HARD FAILURE (exit 1), not a
# skip. YAML frontmatter validation is this verifier's entire purpose, so a silent
# skip would look identical to a passing check (the same reasoning verify-all.sh's
# header and verify-schema.sh give for hard-failing on a missing validator), and
# scripts/_lib/frontmatter.py declares pyyaml a hard framework requirement.
#
# Usage:
#   verify-artifact-library.sh            validate templates/artifacts/
#   verify-artifact-library.sh --dir DIR  validate an arbitrary library directory
#   verify-artifact-library.sh --selftest run the mutation battery (fail-closed proof)
#
# Exit: 0 = pass, 1 = fail, 64 = usage error.

set -euo pipefail

here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
bundle="$(cd "$here/.." && pwd)"

usage() {
  cat <<'USAGE'
usage: verify-artifact-library.sh [--dir <path>] | [--selftest]
USAGE
}

mode="verify"
dir="$bundle/templates/artifacts"
while [[ $# -gt 0 ]]; do
  case "$1" in
    --dir)
      shift
      dir="${1:-}"
      if [[ -z "$dir" ]]; then
        echo "verify-artifact-library: --dir requires a path" >&2
        exit 64
      fi
      ;;
    --selftest) mode="selftest" ;;
    -h|--help) usage; exit 0 ;;
    *) usage >&2; exit 64 ;;
  esac
  shift || true
done

if ! command -v python3 >/dev/null 2>&1; then
  echo "verify-artifact-library: FAILED — python3 is required (fail-closed; not a skip)." >&2
  exit 1
fi

# run_verify DIR — validate one library directory. Prints OK/FAILED; returns 0/1.
run_verify() {
  local target="$1"
  python3 - "$target" "$bundle" <<'PY'
import os
import re
import sys

target, bundle = sys.argv[1], sys.argv[2]

# Reuse the EH-7 single-home frontmatter fence rule; fall back to an inline copy
# if the shared module cannot be imported for any reason.
sys.path.insert(0, os.path.join(bundle, "scripts", "_lib"))
try:
    from frontmatter import extract_frontmatter_text
except Exception:
    def extract_frontmatter_text(text):
        lines = text.splitlines()
        if not lines or lines[0].strip() != "---":
            return None
        for i in range(1, len(lines)):
            if lines[i].strip() == "---":
                return "\n".join(lines[1:i])
        return None

try:
    import yaml
except ImportError:
    print("verify-artifact-library: FAILED — PyYAML is required (fail-closed; not a skip).",
          file=sys.stderr)
    sys.exit(1)


class UniqueKeyLoader(yaml.SafeLoader):
    """Reject duplicate mapping keys — pyyaml's safe_load silently keeps the last."""

    def construct_mapping(self, node, deep=False):
        seen = set()
        for key_node, _ in node.value:
            key = self.construct_object(key_node, deep=deep)
            if key in seen:
                raise yaml.YAMLError(f"duplicate key {key!r} in frontmatter")
            seen.add(key)
        return super().construct_mapping(node, deep=deep)


REQUIRED_FILES = [
    "pr-description.md",
    "pr-review-comment.md",
    "review-response-matrix.md",
    "issue-intake.md",
    "issue-closeout-comment.md",
    "changelog-entry.md",
]
CATEGORIES = {"github-adapter", "docs-adapter", "evidence-adapter", "maintainer-handoff"}
# The proposal (§2/§6) forbids these claims for EVERY accelerator, regardless of
# category; the four already-shipped falsification templates already declare them.
CORE_MUST_NOT_CLAIM = {
    "review certification",
    "strict-P3 evidence",
    "merge readiness",
    "release authority",
}
# The six V2-I95 GitHub-boundary accelerators must ALSO declare the full
# prohibition set the slice mandates — enforced only for those six filenames so
# the four already-shipped falsification accelerators (which carry a smaller
# must_not_claim) still validate under the universal core above (advisory review
# finding, Round 1).
BOUNDARY_SIX_MUST_NOT_CLAIM = {
    "evidence creation",
    "evidence upgrade",
    "review certification",
    "strict-P3 evidence",
    "strict-P3 certification",
    "D.6 approval",
    "merge readiness",
    "merge authority",
    "issue closure authority",
    "tag authority",
    "release authority",
}
SEMVER = re.compile(r"^\d+\.\d+\.\d+$")

errors = []


def err(msg):
    errors.append(msg)


if not os.path.isdir(target):
    print(f"verify-artifact-library: FAILED — directory not found: {target}", file=sys.stderr)
    sys.exit(1)

md_files = sorted(f for f in os.listdir(target) if f.endswith(".md"))
if not md_files:
    err(f"empty library: no *.md accelerator templates in {target}")

for req in REQUIRED_FILES:
    if req not in md_files:
        err(f"missing required boundary-six template: {req}")

ids = {}
for fn in md_files:
    path = os.path.join(target, fn)
    stem = fn[:-3]
    try:
        text = open(path, encoding="utf-8").read()
    except OSError as e:
        err(f"{fn}: cannot read ({e})")
        continue

    raw = extract_frontmatter_text(text)
    if raw is None:
        err(f"{fn}: malformed frontmatter (missing '---' fence pair)")
        continue
    try:
        meta = yaml.load(raw, Loader=UniqueKeyLoader)
    except yaml.YAMLError as e:
        err(f"{fn}: malformed frontmatter ({e})")
        continue
    if not isinstance(meta, dict):
        err(f"{fn}: malformed frontmatter (not a mapping)")
        continue

    for field in ("id", "version", "category", "lifecycle_effect", "evidence_effect", "strict_p3_evidence"):
        if field not in meta:
            err(f"{fn}: missing required field '{field}'")
    for field in ("required_inputs", "may_reference", "must_not_claim"):
        if field not in meta:
            err(f"{fn}: missing required field '{field}'")
        elif not isinstance(meta[field], list):
            err(f"{fn}: field '{field}' must be a list")

    if "id" in meta:
        if not isinstance(meta["id"], str) or not meta["id"]:
            err(f"{fn}: 'id' must be a non-empty string")
        else:
            if meta["id"] != stem:
                err(f"{fn}: 'id' {meta['id']!r} must match filename stem {stem!r}")
            if meta["id"] in ids:
                err(f"{fn}: duplicate id {meta['id']!r} (also declared by {ids[meta['id']]})")
            else:
                ids[meta["id"]] = fn

    if "version" in meta and not (isinstance(meta["version"], str) and SEMVER.match(meta["version"])):
        err(f"{fn}: 'version' must be a valid semver string (got {meta.get('version')!r})")

    if "category" in meta and meta["category"] not in CATEGORIES:
        err(f"{fn}: 'category' {meta.get('category')!r} not in {sorted(CATEGORIES)}")

    if meta.get("lifecycle_effect") != "none":
        err(f"{fn}: 'lifecycle_effect' must be exactly 'none' (got {meta.get('lifecycle_effect')!r})")

    # Shipped 9-key dialect: evidence_effect and strict_p3_evidence are part of
    # the CURRENT contract — every shipped accelerator carries them and
    # docs/v2/artifact-library.md documents them — so they are required (checked
    # in the scalar loop above) AND value-pinned here. Treating them as
    # optional-when-present would admit a second, weaker 7-key dialect
    # (advisory review finding, Round 1).
    if "evidence_effect" in meta and meta["evidence_effect"] != "none":
        err(f"{fn}: 'evidence_effect' must be exactly 'none' (got {meta.get('evidence_effect')!r})")
    if "strict_p3_evidence" in meta and meta["strict_p3_evidence"] is not False:
        err(f"{fn}: 'strict_p3_evidence' must be boolean false (got {meta.get('strict_p3_evidence')!r})")

    if isinstance(meta.get("must_not_claim"), list):
        mnc = meta["must_not_claim"]
        if not mnc:
            err(f"{fn}: 'must_not_claim' must declare at least one prohibited claim")
        else:
            declared = {x for x in mnc if isinstance(x, str)}
            missing = CORE_MUST_NOT_CLAIM - declared
            if missing:
                err(f"{fn}: 'must_not_claim' missing required prohibited-claim declaration(s): {sorted(missing)}")
            if fn in REQUIRED_FILES:
                missing_six = BOUNDARY_SIX_MUST_NOT_CLAIM - declared
                if missing_six:
                    err(f"{fn}: boundary-six 'must_not_claim' missing required declaration(s): {sorted(missing_six)}")

if errors:
    print("verify-artifact-library: FAILED", file=sys.stderr)
    for e in errors:
        print(f"  FAIL {e}", file=sys.stderr)
    sys.exit(1)

print(f"verify-artifact-library: OK ({len(md_files)} accelerator template(s) in {target}; "
      f"lifecycle_effect: none)")
sys.exit(0)
PY
}

# _replace FILE OLD NEW — deterministic single, literal substring replacement
# (portable in-place edit for the selftest; avoids sed -i platform differences).
_replace() {
  python3 - "$1" "$2" "$3" <<'PY'
import sys
path, old, new = sys.argv[1], sys.argv[2], sys.argv[3]
s = open(path, encoding="utf-8").read()
assert old in s, f"selftest mutation pattern not found in {path}: {old!r}"
open(path, "w", encoding="utf-8").write(s.replace(old, new, 1))
PY
}

selftest() {
  local base="$bundle/templates/artifacts"
  local root
  root="$(mktemp -d "${TMPDIR:-/tmp}/verify-artlib-selftest.XXXXXX")"
  trap 'rm -rf "$root"' EXIT
  local fails=0

  # A fresh, pristine copy of the real library must PASS — otherwise a caught
  # "mutation" would be meaningless.
  local pristine="$root/pristine"
  cp -R "$base" "$pristine"
  set +e
  run_verify "$pristine" >/dev/null 2>&1
  local st=$?
  set -e
  if [[ $st -eq 0 ]]; then
    echo "selftest: OK  pristine library copy passes"
  else
    echo "selftest: FAIL pristine library copy did not pass" >&2
    fails=$((fails + 1))
  fi

  # mut LABEL — fresh copy of the library at $root/LABEL; echoes the path.
  mut() {
    local d="$root/$1"
    rm -rf "$d"
    cp -R "$base" "$d"
    echo "$d"
  }

  # expect_fail LABEL DIR NEEDLE — DIR must be rejected AND emit NEEDLE.
  expect_fail() {
    local label="$1" d="$2" needle="$3" out st
    set +e
    out="$(run_verify "$d" 2>&1)"
    st=$?
    set -e
    if [[ $st -eq 0 ]]; then
      echo "selftest: FAIL [$label] mutation was accepted (expected rejection)" >&2
      fails=$((fails + 1))
      return
    fi
    if ! grep -Fq "$needle" <<<"$out"; then
      echo "selftest: FAIL [$label] rejected but missing expected diagnostic: $needle" >&2
      echo "$out" | sed 's/^/      /' >&2
      fails=$((fails + 1))
      return
    fi
    echo "selftest: OK  [$label] rejected ($needle)"
  }

  local d

  d="$(mut missing-boundary-six)"
  rm "$d/pr-description.md"
  expect_fail "missing boundary-six template" "$d" "missing required boundary-six template: pr-description.md"

  d="$(mut lifecycle-effect-flip)"
  _replace "$d/changelog-entry.md" "lifecycle_effect: none" "lifecycle_effect: gating"
  expect_fail "lifecycle_effect off none" "$d" "'lifecycle_effect' must be exactly 'none'"

  d="$(mut malformed-frontmatter)"
  _replace "$d/issue-intake.md" $'\n---\n' $'\n'
  expect_fail "malformed frontmatter" "$d" "malformed frontmatter"

  d="$(mut id-stem-mismatch)"
  _replace "$d/pr-description.md" "id: pr-description" "id: pr-description-x"
  expect_fail "id != filename stem" "$d" "must match filename stem"

  d="$(mut duplicate-id)"
  _replace "$d/pr-review-comment.md" "id: pr-review-comment" "id: pr-description"
  expect_fail "duplicate id" "$d" "duplicate id"

  d="$(mut must-not-claim-core-removed)"
  _replace "$d/pr-description.md" $'  - review certification\n' ''
  expect_fail "core prohibited-claim declaration removed" "$d" "missing required prohibited-claim declaration"

  d="$(mut boundary-six-claim-removed)"
  _replace "$d/pr-description.md" $'  - tag authority\n' ''
  expect_fail "boundary-six prohibited-claim removed" "$d" "boundary-six 'must_not_claim' missing required declaration"

  d="$(mut evidence-effect-dropped)"
  _replace "$d/pr-review-comment.md" $'evidence_effect: none\n' ''
  expect_fail "required evidence_effect dropped" "$d" "missing required field 'evidence_effect'"

  d="$(mut strict-p3-evidence-true)"
  _replace "$d/issue-intake.md" "strict_p3_evidence: false" "strict_p3_evidence: true"
  expect_fail "strict_p3_evidence not false" "$d" "'strict_p3_evidence' must be boolean false"

  d="$(mut empty-library)"
  rm "$d"/*.md
  expect_fail "empty library" "$d" "empty library"

  echo
  if [[ $fails -gt 0 ]]; then
    echo "verify-artifact-library selftest: FAILED ($fails mutation(s) not correctly rejected)" >&2
    exit 1
  fi
  echo "verify-artifact-library selftest: OK (all mutations rejected; verifier fails closed)"
  exit 0
}

if [[ "$mode" == "selftest" ]]; then
  selftest
else
  run_verify "$dir"
fi
