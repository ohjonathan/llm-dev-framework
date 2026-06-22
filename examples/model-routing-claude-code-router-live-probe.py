#!/usr/bin/env python3
"""Optional S5 Claude Code Router environment probe.

This probe is intentionally non-secret and non-blocking. It detects likely
router-mediated Claude Code conditions, reports only coarse/redacted evidence,
and skips cleanly unless the operator explicitly opts into live probing.
"""

from __future__ import annotations

import os
import shutil
import subprocess
import sys


PROXY_ENV_NAMES = ("HTTP_PROXY", "HTTPS_PROXY", "ALL_PROXY")


def present(name: str) -> bool:
    return bool(os.environ.get(name))


def redacted_state(name: str) -> str:
    return "present-redacted" if present(name) else "absent"


def main() -> int:
    base_url_present = present("ANTHROPIC_BASE_URL")
    token_present = present("ANTHROPIC_AUTH_TOKEN") or present("ANTHROPIC_API_KEY")
    proxy_present = [name for name in PROXY_ENV_NAMES if present(name)]
    claude_path = shutil.which("claude")
    ccr_path = shutil.which("claude-code-router") or shutil.which("ccr")

    print("::: model-routing-claude-code-router-live-probe :::")
    print(f"  ANTHROPIC_BASE_URL: {redacted_state('ANTHROPIC_BASE_URL')}")
    print(f"  ANTHROPIC_AUTH_TOKEN/API_KEY: {'present-redacted' if token_present else 'absent'}")
    print(f"  proxy env present: {','.join(proxy_present) if proxy_present else 'none'}")
    print(f"  claude binary: {'present' if claude_path else 'absent'}")
    print(f"  claude-code-router/ccr binary: {'present' if ccr_path else 'absent'}")

    if os.environ.get("LLM_DEV_CCR_LIVE_PROBE") != "1":
        print(
            "SKIP claude-code-router-live-probe: set LLM_DEV_CCR_LIVE_PROBE=1 "
            "for an operator-owned live probe; static S5 fixtures remain complete."
        )
        return 0

    if not claude_path:
        print("SKIP claude-code-router-live-probe: claude binary not found on PATH")
        return 0
    if not (base_url_present or ccr_path or proxy_present):
        print(
            "SKIP claude-code-router-live-probe: no coarse CCR/router signal "
            "(ANTHROPIC_BASE_URL, ccr binary, or proxy env) is present"
        )
        return 0

    try:
        proc = subprocess.run(
            ["claude", "--version"],
            capture_output=True,
            text=True,
            timeout=20,
        )
    except subprocess.TimeoutExpired:
        print("FAIL claude-code-router-live-probe: claude --version timed out")
        return 1

    if proc.returncode != 0:
        print("FAIL claude-code-router-live-probe: claude --version failed")
        return 1

    version = (proc.stdout or proc.stderr or "").strip().splitlines()
    version_line = version[0] if version else "version-unreported"
    print(f"PASS claude-code-router-live-probe: claude version observed ({version_line})")
    print(
        "NOTE claude-code-router-live-probe: no model request was sent and no "
        "router-mediated evidence is strict-P3 eligible in S5."
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
