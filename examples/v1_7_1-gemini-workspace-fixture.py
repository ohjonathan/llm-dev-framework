"""v1.7.1 Workstream B fixture — Gemini cwd anchored at adopter root.

v1.7.0 hardened Gemini stdout shape via the shared verdict-shape
predicate (F35) and stderr-429 caveat (F36). v1.7.1 layers on top of
that: when the operator launches a dispatch from inside the framework
checkout (e.g., `<adopter>/.llm-dev/framework`) the Gemini CLI must
still run with workspace cwd pinned to the adopter root, otherwise the
prompt body's tool-use blocks (file edits, glob queries) anchor under
the submodule.

This fixture pins the wrapper source so a future edit that drops the
adopter-root cwd anchoring for Gemini fails closed at conformance time.

Issue #122 moved the per-attempt exec through the shared
`run_dispatch_command <cwd> <stdin> <stdout> <stderr> -- cmd...` helper
(so the optional `--timeout` process-group watchdog can wrap it). The
cwd anchoring is now expressed by that helper's FIRST argument rather
than a literal `(cd "$repo_root" && ...)` subshell, but the behavioral
invariant is unchanged:

  1. The gemini branch anchors AGY at the adopter root — it calls
     `run_dispatch_command "$repo_root" ...` with the AGY argv.
  2. Retired Gemini-direct invocation variants are not live routes.
  3. The other family branches (codex, claude, gpt) DO NOT anchor at
     `$repo_root` — they pass an empty cwd (`run_dispatch_command ""
     ...`) and carry no `(cd "$repo_root" ...)` — preserving their
     v1.7.0 behavior (codex passes the prompt via stdin and reads the
     workspace from its own sandbox flags; claude uses --add-dir; gpt
     routes through codex). Confirms the anchoring is scoped to Gemini.
  4. The Workstream A containment helper `v171_containment_check` is
     defined and called for --artifact-path and --result-file BEFORE
     F19/F23.

Pure-logic fixture — no subprocess invocation. Runs as a self-test
under verify-all.sh. Exit 0 = pass.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path


def find_bundle_root() -> Path:
    for parent in Path(__file__).resolve().parents:
        if (parent / "scripts" / "dispatch-family-review.sh").is_file():
            return parent
    raise RuntimeError("could not locate llm-dev bundle root")


BUNDLE = find_bundle_root()
DISPATCH = BUNDLE / "scripts" / "dispatch-family-review.sh"


def main() -> int:
    print("::: v1.7.1 Workstream B — Gemini cwd anchored at adopter root :::")
    source = DISPATCH.read_text()

    failed = []

    def check(label, predicate):
        if predicate:
            print(f"  PASS {label}")
        else:
            print(f"  FAIL {label}", file=sys.stderr)
            failed.append(label)

    # ------- (1) gemini branch anchors AGY cwd at $repo_root via run_dispatch_command -------
    # `run_dispatch_command "$repo_root"` appears ONLY in the gemini exec
    # branch (every other family passes an empty cwd), so an in-source match
    # unambiguously pins Gemini's adopter-root anchoring alongside the AGY argv.
    check(
        "(1) gemini branch anchors AGY cwd at `$repo_root` via run_dispatch_command",
        'run_dispatch_command "$repo_root"' in source
        and '"$resolved_realpath" --sandbox --print-timeout "$agy_print_timeout" --print "@$canonical_prompt_abs"' in source
        and "retired direct Gemini CLI argv route reached" in source,
    )

    # ------- (2) codex branch does NOT anchor at $repo_root (preserves v1.7.0 stdin-driven semantics) -------
    codex_match = re.search(
        r'codex\)\s*\n((?:(?!\;\;).)*?);;',
        source,
        re.DOTALL,
    )
    codex_branch = codex_match.group(1) if codex_match else ""
    check(
        "(2) codex branch does not anchor cwd at `$repo_root`",
        '(cd "$repo_root"' not in codex_branch
        and 'run_dispatch_command "$repo_root"' not in codex_branch,
    )

    # ------- (3) claude branch does NOT anchor at $repo_root (preserves --add-dir semantics) -------
    claude_match = re.search(
        r'claude\)\s*\n((?:(?!\;\;).)*?);;',
        source,
        re.DOTALL,
    )
    claude_branch = claude_match.group(1) if claude_match else ""
    check(
        "(3) claude branch does not anchor cwd at `$repo_root`",
        '(cd "$repo_root"' not in claude_branch
        and 'run_dispatch_command "$repo_root"' not in claude_branch,
    )

    # ------- (4) gpt branch does NOT anchor at $repo_root (routes through codex substrate) -------
    gpt_match = re.search(
        r'gpt\)\s*\n((?:(?!\;\;).)*?);;',
        source,
        re.DOTALL,
    )
    gpt_branch = gpt_match.group(1) if gpt_match else ""
    check(
        "(4) gpt branch does not anchor cwd at `$repo_root`",
        '(cd "$repo_root"' not in gpt_branch
        and 'run_dispatch_command "$repo_root"' not in gpt_branch,
    )

    # ------- (5) v1.7.1 Workstream A containment helper is defined -------
    check(
        "(5) v171_containment_check function is defined",
        "v171_containment_check()" in source,
    )

    # ------- (6) containment helper is called for both --artifact-path and --result-file -------
    check(
        "(6) v171_containment_check called for --artifact-path",
        'v171_containment_check "$artifact_path" "--artifact-path"' in source,
    )
    check(
        "(7) v171_containment_check called for --result-file",
        'v171_containment_check "$result_file" "--result-file"' in source,
    )

    # ------- (8) helper imports the shared adopter_root module via $bundle/scripts/_lib -------
    check(
        "(8) helper imports adopter_root from $bundle/scripts/_lib (F32 pattern)",
        'sys.path.insert(0, str(Path(fr) / "scripts" / "_lib"))' in source
        and "from adopter_root import assert_path_contained, ContainmentError" in source,
    )

    print(f"::: v1.7.1 Workstream B: {8 - len(failed)} passed, {len(failed)} failed")
    return 0 if not failed else 1


if __name__ == "__main__":
    sys.exit(main())
