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
gate_prerequisites[]. The v1.10.3 verify-authoring-constraints.py
scanner is accepted as the scoped alternative for proximity, AC drift,
and file-region token gates. With no --manifest, bundled examples are
checked.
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
import os
import posixpath
import re
import shlex
import sys
from pathlib import Path

import yaml

NARRATIVE_PREFIXES = (
    "manifest",
    "docs/specs",
    "docs/retros",
    "docs/reports",
    "docs/reviews",
    "docs/trackers",
    "docs/handoffs",
    "review-board",
)
SHELL_SEPARATORS = {"|", "||", "&&", ";"}

failures = []
checked = 0
repo_root = Path.cwd().resolve()


def command_rows(manifest):
    for row in ((manifest.get("scope") or {}).get("cardinality_assertions") or []):
        yield "scope.cardinality_assertions", row.get("name", "<unnamed>"), row.get("command", ""), row.get("expect", "")
    for row in manifest.get("gate_prerequisites") or []:
        verification = row.get("verification") or {}
        yield "gate_prerequisites", row.get("id", "<no-id>"), verification.get("command", ""), verification.get("expect", "")


def normalize_target(target):
    clean = target.strip("'\"")
    clean = clean.strip("(){};,")
    if not clean:
        return clean
    if clean.startswith(":(glob)"):
        clean = clean[len(":(glob)") :]
    try:
        p = Path(clean)
        if p.is_absolute():
            try:
                clean = str(p.resolve(strict=False).relative_to(repo_root))
            except ValueError:
                clean = str(p)
    except (OSError, ValueError):
        pass
    clean = clean.replace(os.sep, "/")
    while clean.startswith("./"):
        clean = clean[2:]
    clean = posixpath.normpath(clean)
    return clean.rstrip("/")


def is_narrative_target(target):
    clean = normalize_target(target)
    if clean in {"", "."}:
        return clean == "."
    return any(clean == prefix or clean.startswith(prefix + "/") for prefix in NARRATIVE_PREFIXES)


def token_and_embedded_words(token):
    clean = token.strip("'\"")
    if clean:
        yield clean
    if any(char.isspace() for char in clean):
        for word in clean.split():
            yield word.strip("'\"")


def raw_command_tokens(command):
    try:
        for token in shlex.split(command):
            yield from token_and_embedded_words(token)
    except ValueError:
        pass
    # Delimit on shell grouping/operators so `src/myproj/docs/specs/`
    # stays one token while `(grep ... docs/specs/)` exposes both words.
    token_re = re.compile(r"""'[^']*'|"[^"]*"|[^\s()|;&]+""")
    for match in token_re.finditer(command):
        yield from token_and_embedded_words(match.group(0))


def candidate_path_tokens(token):
    clean = token.strip("'\"").strip("(){};,")
    if clean:
        yield clean
    if "=" in clean:
        value = clean.split("=", 1)[1].strip("'\"")
        if value:
            yield value


def command_mentions_narrative_path(command):
    return any(
        is_narrative_target(candidate)
        for token in raw_command_tokens(command.replace("\\", "/"))
        for candidate in candidate_path_tokens(token)
    )


def split_command_segments(argv):
    segment = []
    for token in argv:
        if token in SHELL_SEPARATORS:
            if segment:
                yield segment
                segment = []
        else:
            segment.append(token)
    if segment:
        yield segment


def option_consumes_value(option, takes_value):
    if option in takes_value:
        return True
    if option.startswith("--") and "=" in option:
        return False
    return False


def targets_for_grep_args(cmd, args):
    if cmd == "rg":
        takes_value = {"-e", "-f", "-g", "--glob", "--regexp", "--file"}
    else:
        takes_value = {
            "-e", "-f", "-m", "-A", "-B", "-C",
            "--regexp", "--file", "--max-count", "--after-context",
            "--before-context", "--context", "--include", "--exclude",
            "--exclude-dir",
        }

    nonopts = []
    pattern_from_option = False
    skip_next_as_pattern = False
    skip_next_as_option_value = False
    after_double_dash = False

    for token in args:
        if skip_next_as_pattern:
            pattern_from_option = True
            skip_next_as_pattern = False
            continue
        if skip_next_as_option_value:
            skip_next_as_option_value = False
            continue
        if token in SHELL_SEPARATORS:
            break
        if after_double_dash:
            nonopts.append(token)
            continue
        if token == "--":
            after_double_dash = True
            continue
        if token in {"-e", "--regexp"}:
            skip_next_as_pattern = True
            continue
        if token.startswith("--regexp="):
            pattern_from_option = True
            continue
        if token in {"-f", "--file"} or token.startswith("--file="):
            pattern_from_option = True
            if token in {"-f", "--file"}:
                skip_next_as_pattern = True
            continue
        if option_consumes_value(token, takes_value):
            skip_next_as_option_value = True
            continue
        if token.startswith("--"):
            continue
        if token.startswith("-") and token not in {"-"}:
            # Short-option bundles such as -rE do not consume a path.
            continue
        nonopts.append(token)

    if pattern_from_option:
        return nonopts
    return nonopts[1:] if nonopts else []


def grep_invocations(argv):
    for segment in split_command_segments(argv):
        for i, token in enumerate(segment):
            base = token.rsplit("/", 1)[-1]
            if base in {"grep", "rg"}:
                yield base, targets_for_grep_args(base, segment[i + 1 :])


def has_nested_or_xargs_bypass(command, argv):
    if not command_mentions_narrative_path(command):
        return False
    if re.search(r"\b(?:bash|sh|zsh)\s+-c\s+", command):
        return True
    if re.search(r"\bxargs\s+(?:-[^\s]+\s+)*(?:grep|rg)\b", command):
        return True
    if re.search(r"(^|[;&|]\s*)\(\s*(?:\S*/)?(?:grep|rg)\b", command):
        return True
    if any(token.startswith("(") and token.lstrip("(").rsplit("/", 1)[-1] in {"grep", "rg"} for token in argv):
        return True
    if re.search(r"\bfind\b[\s\S]*\s-exec\s+(?:\S*/)?(?:grep|rg)\b", command):
        return True
    # A quoted command string can hide a grep invocation from token-level
    # parsing; treat narrative-scanning nested strings as unsafe.
    return any(("grep " in token or "rg " in token) and command_mentions_narrative_path(token) for token in argv)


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
        if "verify-authoring-constraints.py" in command:
            if not re.search(r"verify-authoring-constraints\.py\s+(proximity|ac-impl-detail|token-scope)\b", command):
                failures.append(
                    f"{path}: {section}/{name}: verify-authoring-constraints.py command must name proximity, ac-impl-detail, or token-scope"
                )
            checked += 1
            continue
        try:
            argv = shlex.split(command)
        except ValueError as exc:
            failures.append(f"{path}: {section}/{name}: cannot parse command: {exc}")
            continue
        if not any(token.rsplit("/", 1)[-1] in {"grep", "rg"} for token in argv):
            if not has_nested_or_xargs_bypass(command, argv):
                continue
        checked += 1
        if expect == "exit-nonzero" and has_nested_or_xargs_bypass(command, argv):
            failures.append(
                f"{path}: {section}/{name}: grep/rg gate hides a narrative scan behind shell wrapping or xargs"
            )
            continue
        targets = []
        for _cmd, invocation_targets in grep_invocations(argv):
            targets.extend(invocation_targets)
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
