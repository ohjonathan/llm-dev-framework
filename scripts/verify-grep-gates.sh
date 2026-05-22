#!/usr/bin/env bash
# verify-grep-gates.sh — v1.9.0 draft
#
# Static linter for grep / rg gates declared in a manifest. It catches the
# common self-contradicting pattern where a forbidden-token grep scans
# narrative artifacts (manifest, specs, retros, review-board prose) and then
# blocks on its own documentation instead of source/test surface.

set -euo pipefail

here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
bundle="$(cd "$here/.." && pwd)"

usage() {
  cat <<'USAGE'
usage: bash scripts/verify-grep-gates.sh [--manifest <path>]

Validates grep/rg gate commands in scope.cardinality_assertions[] and
gate_prerequisites[]. With no --manifest, bundled examples are checked.
USAGE
}

manifests=()
if [[ "${1:-}" == "--manifest" ]]; then
  if [[ -z "${2:-}" || ! -r "$2" ]]; then
    usage >&2
    exit 64
  fi
  manifests=("$2")
elif [[ $# -eq 0 ]]; then
  manifests=(
    "$bundle/manifest/example-manifest.yaml"
    "$bundle/manifest/example-user-facing-manifest.yaml"
  )
else
  usage >&2
  exit 64
fi

python3 - "${manifests[@]}" <<'PY'
import shlex
import sys

import yaml

NARRATIVE_PREFIXES = (
    "manifest/",
    "docs/specs/",
    "docs/retros/",
    "docs/reports/",
    "docs/reviews/",
    "docs/trackers/",
    "docs/handoffs/",
    "review-board/",
)

failures = []
checked = 0


def command_rows(manifest):
    for row in ((manifest.get("scope") or {}).get("cardinality_assertions") or []):
        yield "scope.cardinality_assertions", row.get("name", "<unnamed>"), row.get("command", ""), row.get("expect", "")
    for row in manifest.get("gate_prerequisites") or []:
        verification = row.get("verification") or {}
        yield "gate_prerequisites", row.get("id", "<no-id>"), verification.get("command", ""), verification.get("expect", "")


def grep_targets(argv):
    if not argv:
        return []
    cmd_index = None
    for i, token in enumerate(argv):
        base = token.rsplit("/", 1)[-1]
        if base in {"grep", "rg"}:
            cmd_index = i
            break
    if cmd_index is None:
        return []

    cmd = argv[cmd_index].rsplit("/", 1)[-1]
    args = argv[cmd_index + 1 :]
    if cmd == "rg":
        # rg PATTERN [PATH ...]. Skip simple options and option values.
        nonopts = []
        skip_next = False
        takes_value = {"-e", "-f", "-g", "--glob", "--regexp", "--file"}
        for token in args:
            if skip_next:
                skip_next = False
                continue
            if token == "--":
                nonopts.extend(args[args.index(token) + 1 :])
                break
            if token in takes_value:
                skip_next = True
                continue
            if token.startswith("-"):
                continue
            nonopts.append(token)
        return nonopts[1:] if nonopts else []

    # grep [OPTIONS] PATTERN [FILE...]. Skip common option values.
    nonopts = []
    skip_next = False
    takes_value = {"-e", "-f", "--regexp", "--file", "-m", "--max-count"}
    for token in args:
        if skip_next:
            skip_next = False
            continue
        if token == "--":
            nonopts.extend(args[args.index(token) + 1 :])
            break
        if token in takes_value:
            skip_next = True
            continue
        if token.startswith("-"):
            continue
        nonopts.append(token)
    return nonopts[1:] if nonopts else []


def is_narrative_target(target):
    clean = target.strip("'\"")
    if clean in {".", "./"}:
        return True
    clean = clean[2:] if clean.startswith("./") else clean
    return clean.startswith(NARRATIVE_PREFIXES)


for path in sys.argv[1:]:
    try:
        with open(path) as f:
            manifest = yaml.safe_load(f) or {}
    except (OSError, yaml.YAMLError) as exc:
        failures.append(f"{path}: cannot read manifest: {exc}")
        continue

    for section, name, command, expect in command_rows(manifest):
        if not command:
            continue
        try:
            argv = shlex.split(command)
        except ValueError as exc:
            failures.append(f"{path}: {section}/{name}: cannot parse command: {exc}")
            continue
        if not any(token.rsplit("/", 1)[-1] in {"grep", "rg"} for token in argv):
            continue
        checked += 1
        targets = grep_targets(argv)
        if not targets:
            if "|" in command:
                continue
            failures.append(
                f"{path}: {section}/{name}: grep/rg gate must name source/test paths; scanning cwd is self-matching"
            )
            continue
        bad = [target for target in targets if is_narrative_target(target)]
        if bad and expect == "exit-nonzero":
            failures.append(
                f"{path}: {section}/{name}: grep/rg gate scans narrative artifact path(s): {', '.join(bad)}"
            )

if failures:
    for failure in failures:
        print(f"verify-grep-gates: FAIL: {failure}", file=sys.stderr)
    sys.exit(1)

print(f"verify-grep-gates: OK ({checked} grep/rg gate(s) checked)")
PY
