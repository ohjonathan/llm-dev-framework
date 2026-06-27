#!/usr/bin/env python3
"""Executable fixture for RP-1b first-run route-profile setup.

Proves the RP-1b scope assertion and SC-7 deterministic-setup requirement
for `install-adopter.sh --setup-routes`:

  1. scope assertion (zero dispatch-time resolution)
       a. STATIC: the setup path contains no executable dispatch / resolve /
          eligibility CALL — the only matches are comments / help text that
          DISCLAIM dispatch.
       b. DYNAMIC: a non-interactive setup run emits/validates routes.yaml
          ONLY — it writes no dispatch receipt, no route_resolution record,
          and no run-state, and resolves nothing.
  2. deterministic non-interactive
       same inputs (flags + pinned LLMDEV_SETUP_UPDATED_AT) -> byte-identical
       routes.yaml across two independent installs (run twice, diff empty).
  3. schema-valid output
       the generated routes.yaml validates against the FROZEN
       manifest/route-profile.schema.yaml (structure + semantics); an
       invalid request (unknown family) is rejected with exit 1 and NO
       routes.yaml is left behind.

This fixture is pre-committed and registered in verify-all.sh; it is the
Board-C gate for the RP-1b scope assertion.
"""

from __future__ import annotations

import re
import subprocess
import tempfile
from pathlib import Path

from _fixture_lib import bundle_root, run_expect, sha256_file


ROOT = bundle_root(__file__)
INSTALL = ROOT / "scripts" / "install-adopter.sh"
VERIFY = ROOT / "scripts" / "verify-route-profile.sh"
GOLDEN = ROOT / "examples" / "rp1b-setup-fixtures" / "generated-claude-gemini-glm.yaml"

# Pinned timestamp: the only otherwise-non-deterministic setup input.
PINNED_TS = "2026-06-26T00:00:00Z"

# Inputs that reproduce the committed golden fixture exactly.
GOLDEN_ARGS = [
    "--enabled-family", "claude",
    "--enabled-family", "gemini",
    "--enabled-family", "glm",
    "--profile-id", "rp1b-setup-generated",
    "--operator-id", "local-operator",
]

# Tokens that would indicate dispatch-time resolution leaking into setup.
# A real CALL to any of these is forbidden in install-adopter.sh; matches
# are tolerated ONLY inside comments / heredoc help text that disclaim them.
DISPATCH_TOKENS = (
    "dispatch-family",
    "family-review",
    "verify-eligib",
    "route_resolution",
    "run_event_log",
    "capability-assess",
    "import fsm",
)


def _git_init(path: Path) -> None:
    for cmd in (
        ["git", "init", "-q", "."],
        ["git", "config", "user.email", "fixture@example.com"],
        ["git", "config", "user.name", "fixture"],
    ):
        subprocess.run(cmd, cwd=path, check=True, capture_output=True, text=True)


def _run_setup(adopter: Path, extra_args, failures, label, expect_rc=0):
    env = {
        "PATH": __import__("os").environ.get("PATH", ""),
        "HOME": __import__("os").environ.get("HOME", ""),
        "LLMDEV_SETUP_UPDATED_AT": PINNED_TS,
    }
    cmd = [
        "bash", str(INSTALL),
        "--target", str(adopter),
        "--from", str(ROOT),
        "--no-agents",
        "--setup-routes",
        "--non-interactive",
        *extra_args,
    ]
    return run_expect(cmd, expect_rc, label, failures, cwd=adopter, env=env)


def check_static_scope(failures):
    """1a — no executable dispatch CALL in the setup path."""
    text = INSTALL.read_text(encoding="utf-8")
    offending = []
    for lineno, raw in enumerate(text.splitlines(), start=1):
        stripped = raw.strip()
        # Skip pure comment lines and the disclaiming info/help strings: the
        # scope wall is *documented*, so the tokens legitimately appear there.
        if stripped.startswith("#"):
            continue
        is_doc_string = (
            "emit/validate only" in raw
            or "ZERO dispatch-time resolution" in raw
            or "no call to any dispatch" in raw.lower()
        )
        for token in DISPATCH_TOKENS:
            if token in raw and not is_doc_string:
                offending.append(f"line {lineno}: {token!r} -> {stripped}")
    if offending:
        print("  FAIL static scope: dispatch/resolve CALL found in setup path")
        for o in offending:
            print(f"    {o}")
        failures.append("rp1b static scope: dispatch call in install-adopter.sh")
    else:
        print("  PASS static scope (no executable dispatch/resolve/eligibility call)")


def check_dynamic_scope_and_schema(failures):
    """1b + 3 — setup emits/validates a schema-valid profile and nothing else."""
    with tempfile.TemporaryDirectory(prefix="rp1b-scope-") as tmp:
        adopter = Path(tmp)
        _git_init(adopter)
        _run_setup(
            adopter,
            ["--enabled-family", "claude", "--profile-id", "scope-test"],
            failures,
            "rp1b setup non-interactive run (claude)",
        )
        routes = adopter / ".llm-dev" / "routes.yaml"
        if not routes.is_file():
            print("  FAIL dynamic scope: routes.yaml was not written")
            failures.append("rp1b dynamic scope: no routes.yaml")
            return

        # Schema-valid output: the generated profile passes the frozen schema.
        run_expect(
            ["bash", str(VERIFY), str(routes)],
            0,
            "rp1b generated routes.yaml validates against frozen schema",
            failures,
            cwd=ROOT,
        )

        # Zero dispatch-time resolution: setup produced ONLY the profile.
        # No dispatch receipt, route_resolution record, run-state DB, or
        # run_event_log may exist anywhere under the adopter's .llm-dev tree.
        forbidden_artifacts = []
        for p in (adopter / ".llm-dev").rglob("*"):
            # The vendored framework checkout is allowed to contain these
            # tokens as source; only adopter-OWNED run/dispatch state is a
            # scope violation.
            rel = p.relative_to(adopter)
            if ".llm-dev/framework" in str(rel):
                continue
            name = p.name.lower()
            if any(
                marker in name
                for marker in (
                    "route_resolution",
                    "run_event_log",
                    "dispatch-intent",
                    "dispatch-result",
                    "run-state",
                    "run_state",
                )
            ) or name.endswith(".sqlite") or name.endswith(".db"):
                forbidden_artifacts.append(str(rel))
        if forbidden_artifacts:
            print("  FAIL dynamic scope: setup produced dispatch/run-state artifacts")
            for a in forbidden_artifacts:
                print(f"    {a}")
            failures.append("rp1b dynamic scope: dispatch/run-state artifact emitted")
        else:
            print("  PASS dynamic scope (only routes.yaml; no dispatch/run-state)")

        # Cross-check: the profile contains no resolved/dispatch fields. The
        # semantic verifier already forbids route_resolution/run_event_log
        # keys; assert the generated body is pure config (enabled_families +
        # routes + preferences), with no resolution receipt embedded.
        body = routes.read_text(encoding="utf-8")
        for leaked in ("route_resolution", "run_event_log", "dispatch_result", "resolved_route"):
            if re.search(rf"\b{re.escape(leaked)}\b", body):
                print(f"  FAIL dynamic scope: generated profile embeds {leaked!r}")
                failures.append(f"rp1b dynamic scope: profile embeds {leaked}")


def check_determinism(failures):
    """2 — same inputs => byte-identical routes.yaml across two installs."""
    digests = []
    args = [
        "--enabled-family", "claude",
        "--enabled-family", "gemini",
        "--enabled-family", "glm",
        "--profile-id", "det-test",
        "--operator-id", "ci-operator",
    ]
    bodies = []
    for i in range(2):
        with tempfile.TemporaryDirectory(prefix=f"rp1b-det-{i}-") as tmp:
            adopter = Path(tmp)
            _git_init(adopter)
            _run_setup(
                adopter, args, failures, f"rp1b deterministic install #{i + 1}"
            )
            routes = adopter / ".llm-dev" / "routes.yaml"
            if not routes.is_file():
                print(f"  FAIL determinism: install #{i + 1} produced no routes.yaml")
                failures.append("rp1b determinism: missing routes.yaml")
                return
            digests.append(sha256_file(routes))
            bodies.append(routes.read_text(encoding="utf-8"))
    if digests[0] == digests[1]:
        print(f"  PASS determinism (byte-identical, sha256={digests[0][:16]}...)")
    else:
        print("  FAIL determinism: routes.yaml differs across identical inputs")
        for line in __import__("difflib").unified_diff(
            bodies[0].splitlines(), bodies[1].splitlines(),
            "install#1", "install#2", lineterm="",
        ):
            print(f"    {line}")
        failures.append("rp1b determinism: non-identical output")


def check_golden(failures):
    """Committed golden fixture is byte-identical to fresh generator output.

    Locks the generated profile shape so a future edit to the emitter that
    changes the bytes must consciously update the checked-in fixture.
    """
    if not GOLDEN.is_file():
        print(f"  FAIL golden: committed fixture missing at {GOLDEN}")
        failures.append("rp1b golden: missing committed fixture")
        return
    with tempfile.TemporaryDirectory(prefix="rp1b-golden-") as tmp:
        adopter = Path(tmp)
        _git_init(adopter)
        _run_setup(adopter, GOLDEN_ARGS, failures, "rp1b golden regenerate")
        produced = adopter / ".llm-dev" / "routes.yaml"
        if not produced.is_file():
            print("  FAIL golden: regenerate produced no routes.yaml")
            failures.append("rp1b golden: no output")
            return
        if produced.read_text(encoding="utf-8") == GOLDEN.read_text(encoding="utf-8"):
            print("  PASS golden (committed fixture == fresh generator output)")
        else:
            print("  FAIL golden: committed fixture drifted from generator output")
            failures.append("rp1b golden: drift")


def check_invalid_rejected(failures):
    """3 (negative) — an unknown family is rejected; no routes.yaml written."""
    with tempfile.TemporaryDirectory(prefix="rp1b-invalid-") as tmp:
        adopter = Path(tmp)
        _git_init(adopter)
        proc = _run_setup(
            adopter,
            ["--enabled-family", "not-a-family"],
            failures,
            "rp1b invalid family rejected (exit 1)",
            expect_rc=1,
        )
        haystack = proc.stdout + proc.stderr
        if "unsupported family" not in haystack:
            print("  FAIL invalid family: missing 'unsupported family' diagnostic")
            failures.append("rp1b invalid family: missing diagnostic")
        routes = adopter / ".llm-dev" / "routes.yaml"
        if routes.exists():
            print("  FAIL invalid family: routes.yaml was written despite rejection")
            failures.append("rp1b invalid family: routes.yaml left behind")
        else:
            print("  PASS invalid family (rejected, no routes.yaml written)")


def main() -> int:
    failures: list[str] = []
    check_static_scope(failures)
    check_dynamic_scope_and_schema(failures)
    check_determinism(failures)
    check_golden(failures)
    check_invalid_rejected(failures)
    if failures:
        print("rp1b-setup-fixture: FAIL")
        return 1
    print("rp1b-setup-fixture: OK")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
