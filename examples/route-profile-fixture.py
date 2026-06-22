#!/usr/bin/env python3
"""Executable fixture for RPUX-1a route-profile contract validation."""

from __future__ import annotations

import tempfile
from pathlib import Path

from _fixture_lib import bundle_root, run_expect


ROOT = bundle_root(__file__)
VERIFY = ROOT / "scripts" / "verify-route-profile.sh"
VERIFY_PY = ROOT / "scripts" / "verify-route-profile.py"
FIXTURES = ROOT / "examples" / "route-profile-fixtures"


POSITIVE_CASES = (
    "valid-minimal-first-party-native.yaml",
    "valid-glm-neuralwatt-opencode.yaml",
    "valid-role-phase-preferences.yaml",
    "valid-operator-pinned-qwen.yaml",
    "valid-operator-slugs.yaml",
)

NEGATIVE_CASES = (
    ("invalid-raw-api-key.yaml", ("sk-token", "secret-store reference"), ()),
    ("invalid-bearer-token.yaml", ("bearer token",), ()),
    ("invalid-secret-endpoint-url.yaml", ("secret-bearing-url", "unsafe"), ()),
    ("invalid-schema-token-secret-profile-id.yaml", ("$.profile_id", "sk-token"), ()),
    ("invalid-provider-as-family.yaml", ("not one of", "opencode"), ()),
    ("invalid-evidence-trust-tier.yaml", ("Additional properties", "evidence_trust_tier"), ()),
    ("invalid-capability-promotes-strict-p3.yaml", ("Additional properties", "capability_scores"), ()),
    ("invalid-pin-missing-owner.yaml", ("'owned_by' is a required property",), ()),
    (
        "invalid-ai-owned-cross-family-pin.yaml",
        ("pin.family 'qwen' must match route family 'glm'", "actor_type must be operator or maintainer"),
        ("high-entropy",),
    ),
    ("invalid-silent-boundary-fallback.yaml", ("allow", "not one of"), ()),
    ("invalid-lifecycle-receipt-fields.yaml", ("Additional properties", "receipts"), ()),
    (
        "invalid-semantic-same-family-fallback-boundary.yaml",
        ("same-family-fallback must forbid cross-family fallback",),
        ("$.profile_id", "high-entropy"),
    ),
    (
        "invalid-semantic-broad-execution-risk.yaml",
        (
            "workspace_access is too broad",
            "network_access is too broad",
            "shell_permissions is too broad",
        ),
        ("$.profile_id", "high-entropy"),
    ),
    (
        "invalid-semantic-duplicate-route-id.yaml",
        ("route_id 'qwen-native' is duplicated",),
        ("$.profile_id", "high-entropy"),
    ),
    (
        "invalid-semantic-family-not-enabled.yaml",
        ("family 'qwen' is not listed in enabled_families",),
        ("$.profile_id", "high-entropy"),
    ),
    (
        "invalid-semantic-unknown-preference-route.yaml",
        ("references unknown route_id 'missing-route'",),
        ("$.profile_id", "high-entropy"),
    ),
    (
        "invalid-semantic-preference-family-mismatch.yaml",
        ("references 'glm-neuralwatt-opencode' with family 'glm'; expected 'qwen'",),
        ("$.profile_id", "high-entropy"),
    ),
)

PYTHON_ONLY_NEGATIVE_CASES = (
    (
        "invalid-provider-as-family.yaml",
        ("family 'opencode' is a connector/provider", "family 'opencode' is not a known lineage"),
        (),
    ),
    (
        "invalid-evidence-trust-tier.yaml",
        ("field 'evidence_trust_tier' is forbidden",),
        (),
    ),
    (
        "invalid-capability-promotes-strict-p3.yaml",
        ("field 'capability_scores' is forbidden",),
        (),
    ),
    (
        "invalid-lifecycle-receipt-fields.yaml",
        ("field 'receipts' is forbidden",),
        (),
    ),
    (
        "invalid-pin-missing-owner.yaml",
        ("actor_type must be operator or maintainer",),
        (),
    ),
)


def run_installed_adopter_no_arg_case(failures):
    with tempfile.TemporaryDirectory(prefix="route-profile-adopter-") as tmp:
        adopter = Path(tmp)
        llm_dev = adopter / ".llm-dev"
        llm_dev.mkdir()
        (llm_dev / "config.yaml").write_text(
            "framework_path: .llm-dev/framework\n",
            encoding="utf-8",
        )
        (llm_dev / "framework").symlink_to(ROOT, target_is_directory=True)
        (llm_dev / "routes.yaml").write_text(
            (FIXTURES / "invalid-schema-token-secret-profile-id.yaml").read_text(encoding="utf-8"),
            encoding="utf-8",
        )
        proc = run_expect(
            ["bash", str(llm_dev / "framework" / "scripts" / "verify-route-profile.sh")],
            1,
            "route-profile installed adopter no-arg validates adopter profile",
            failures,
            cwd=adopter,
        )
        assert_diagnostics(
            proc,
            ("$.profile_id", "sk-token"),
            ("OK (no .llm-dev/routes.yaml present)",),
            "route-profile installed adopter no-arg validates adopter profile",
            failures,
        )


def assert_diagnostics(proc, must_contain, must_not_contain, label, failures):
    haystack = proc.stdout + proc.stderr
    for needle in must_contain:
        if needle not in haystack:
            print(f"  FAIL {label} missing diagnostic {needle!r}")
            failures.append(f"{label}: missing {needle}")
    for needle in must_not_contain:
        if needle in haystack:
            print(f"  FAIL {label} unexpected diagnostic {needle!r}")
            failures.append(f"{label}: unexpected {needle}")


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
    for name, must_contain, must_not_contain in NEGATIVE_CASES:
        proc = run_expect(
            ["bash", str(VERIFY), str(FIXTURES / name)],
            1,
            f"route-profile negative {name}",
            failures,
            cwd=ROOT,
        )
        assert_diagnostics(
            proc,
            must_contain,
            must_not_contain,
            f"route-profile negative {name}",
            failures,
        )
    for name, must_contain, must_not_contain in PYTHON_ONLY_NEGATIVE_CASES:
        proc = run_expect(
            ["python3", str(VERIFY_PY), str(FIXTURES / name)],
            1,
            f"route-profile semantic-only negative {name}",
            failures,
            cwd=ROOT,
        )
        assert_diagnostics(
            proc,
            must_contain,
            must_not_contain,
            f"route-profile semantic-only negative {name}",
            failures,
        )
    run_installed_adopter_no_arg_case(failures)
    if failures:
        print("route-profile-fixture: FAIL")
        return 1
    print("route-profile-fixture: OK")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
