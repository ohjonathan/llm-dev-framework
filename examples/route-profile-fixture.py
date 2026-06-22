#!/usr/bin/env python3
"""Executable fixture for RPUX-1a route-profile contract validation."""

from __future__ import annotations

from pathlib import Path

from _fixture_lib import bundle_root, run_expect


ROOT = bundle_root(__file__)
VERIFY = ROOT / "scripts" / "verify-route-profile.sh"
FIXTURES = ROOT / "examples" / "route-profile-fixtures"


POSITIVE_CASES = (
    "valid-minimal-first-party-native.yaml",
    "valid-glm-neuralwatt-opencode.yaml",
    "valid-role-phase-preferences.yaml",
)

NEGATIVE_CASES = (
    "invalid-raw-api-key.yaml",
    "invalid-bearer-token.yaml",
    "invalid-secret-endpoint-url.yaml",
    "invalid-provider-as-family.yaml",
    "invalid-evidence-trust-tier.yaml",
    "invalid-capability-promotes-strict-p3.yaml",
    "invalid-pin-missing-owner.yaml",
    "invalid-ai-owned-cross-family-pin.yaml",
    "invalid-silent-boundary-fallback.yaml",
    "invalid-lifecycle-receipt-fields.yaml",
)


def main() -> int:
    failures: list[str] = []
    for name in POSITIVE_CASES:
        run_expect(
            ["bash", str(VERIFY), str(FIXTURES / name)],
            0,
            f"route-profile positive {name}",
            failures,
            cwd=ROOT,
        )
    for name in NEGATIVE_CASES:
        run_expect(
            ["bash", str(VERIFY), str(FIXTURES / name)],
            1,
            f"route-profile negative {name}",
            failures,
            cwd=ROOT,
        )
    if failures:
        print("route-profile-fixture: FAIL")
        return 1
    print("route-profile-fixture: OK")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
