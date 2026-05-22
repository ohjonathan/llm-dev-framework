#!/usr/bin/env python3
"""v1.9.0 draft fixture for #10/#11 backlog-hardening tools."""

from __future__ import annotations

import subprocess
import sys
import tempfile
from pathlib import Path

import yaml


ROOT = Path(__file__).resolve().parents[1]


def write_manifest(tmp: Path, name: str, data: dict) -> Path:
    path = tmp / name
    path.write_text(yaml.safe_dump(data, sort_keys=False), encoding="utf-8")
    return path


def run(*args: str, want: int = 0) -> subprocess.CompletedProcess[str]:
    proc = subprocess.run(
        args,
        cwd=ROOT,
        text=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        check=False,
    )
    if proc.returncode != want:
        print(f"FAIL: {' '.join(args)} expected exit {want}, got {proc.returncode}")
        print(proc.stdout)
        print(proc.stderr, file=sys.stderr)
        sys.exit(1)
    return proc


def base_manifest() -> dict:
    return {
        "manifest_version": "1.9.0",
        "id": "v1-9-fixture",
        "slug": "v1-9-fixture",
        "summary": "Fixture for v1.9 backlog hardening.",
        "scope": {
            "allowed_paths": ["src/feature/", "tests/test_feature.py"],
            "forbidden_paths": ["docs/logs/"],
            "forbidden_symbols": ["FORBIDDEN_TOKEN"],
            "cardinality_assertions": [
                {
                    "name": "source has no forbidden token",
                    "command": "grep -rE 'FORBIDDEN_TOKEN' src/feature/ tests/test_feature.py",
                    "expect": "exit-nonzero",
                }
            ],
        },
        "artifacts": {
            "spec": "docs/specs/v1-9-fixture.md",
            "family_verdict": "review-board/v1-9-fixture-<phase>-<family>-<role>.md",
            "canonical_verdict": "review-board/v1-9-fixture-<phase>-verdict.md",
            "fix_summary": "review-board/v1-9-fixture-D.4-fix-summary.md",
            "verification": "review-board/v1-9-fixture-D.5-<family>-verifier.md",
            "final_approval": "review-board/v1-9-fixture-final-approval.md",
            "retro": "docs/retros/v1-9-fixture-retro.md",
        },
        "model_assignments": [
            {"phase": "A", "assignments": {"claude-opus": "spec-author"}},
            {
                "phase": "B.1",
                "assignments": {
                    "codex": "peer",
                    "gemini": "alignment",
                    "claude-sonnet": "adversarial",
                },
            },
            {
                "phase": "D.2",
                "assignments": {
                    "gemini": "peer",
                    "codex": "alignment",
                    "claude-sonnet": "adversarial",
                },
            },
            {
                "phase": "D.5",
                "assignments": {
                    "codex": "verifier",
                    "gemini": "verifier",
                    "claude-sonnet": "verifier",
                },
            },
        ],
        "smoke_checks": [
            {
                "phase": "C",
                "checks": [
                    {
                        "name": "unit tests",
                        "command": "pytest tests/test_feature.py",
                        "expect": "exit-0",
                    }
                ],
            }
        ],
        "gate_prerequisites": [
            {
                "id": "G-test-1",
                "category": "test",
                "description": "Tests pass.",
                "verification": {
                    "command": "pytest tests/test_feature.py",
                    "expect": "exit-0",
                },
            },
            {
                "id": "G-scope-1",
                "category": "scope",
                "description": "Scope grep is confined to source and test paths.",
                "verification": {
                    "command": "grep -rE 'FORBIDDEN_TOKEN' src/feature/ tests/test_feature.py",
                    "expect": "exit-nonzero",
                },
            },
            {
                "id": "G-cardinality-1",
                "category": "cardinality",
                "description": "Exactly one public fixture API.",
                "verification": {"command": "printf '1\\n'", "expect": "eq:1"},
            },
            {
                "id": "G-verdict-1",
                "category": "verdict-presence",
                "description": "B.3 verdict exists.",
                "verification": {
                    "command": "test -f review-board/v1-9-fixture-B.3-verdict.md",
                    "expect": "exit-0",
                },
            },
            {
                "id": "G-blocker-1",
                "category": "blocker-closure",
                "description": "No unresolved blockers.",
                "verification": {"command": "printf ''", "expect": "empty"},
            },
            {
                "id": "G-branch-1",
                "category": "branch",
                "description": "Branch is ahead of main.",
                "verification": {"command": "printf '1\\n'", "expect": "gte:1"},
            },
        ],
        "cross_repo_dependencies": [
            {
                "id": "ontology-api",
                "repo_path": "../ontology-engine",
                "remote_url": "https://github.com/ohjonathan/ontology-engine.git",
                "branch_or_sha": "main",
                "pr_number": 28,
                "pr_state": "merged",
                "readiness": "behavior-ready",
                "requires_behavior_ready": True,
                "supersession_risk": "low",
                "expected_exported_symbols": [
                    {"name": "OntologyClient.resolve", "status": "behavior-ready"}
                ],
            }
        ],
        "merge_authority": {"mode": "recommendation_only"},
        "historical_receipt_gaps": [
            {
                "id": "slice-2-gap",
                "affected_phase": "D.5",
                "artifact_paths": ["review-board/slice-2-verifier.md"],
                "evidence_summary": "Substantive evidence exists, but no native receipt inventory was produced.",
                "disposition": "accepted-non-blocking-debt",
                "strict_p3_certified": False,
                "owner": "Jonathan Oh",
                "closure_reason": "Accepted as historical debt after later slices achieved native receipt closure.",
            }
        ],
        "required_dispatch_bundles": [
            {
                "phase": "B.1",
                "intent_path": "review-board/v1-9-fixture-B.1-dispatch-intent.yaml",
                "result_path": "review-board/v1-9-fixture-B.1-dispatch-result.yaml",
            }
        ],
    }


def main() -> int:
    with tempfile.TemporaryDirectory() as d:
        tmp = Path(d)
        good = write_manifest(tmp, "good.yaml", base_manifest())

        run("bash", "scripts/verify-schema.sh", "--manifest", str(good))
        run("bash", "scripts/verify-cross-repo-dependencies.sh", "--manifest", str(good))
        run("bash", "scripts/verify-merge-authority.sh", "--manifest", str(good))
        run("bash", "scripts/verify-historical-receipt-gaps.sh", "--manifest", str(good))
        run("bash", "scripts/verify-grep-gates.sh", "--manifest", str(good))

        commands = run("bash", "scripts/emit-strict-p3-commands.sh", str(good)).stdout
        required = [
            "verify-family-dispatch.sh --intent",
            "verify-lifecycle.sh",
            "--mode strict-p3",
            "verify-d6-gate.sh review-board/v1-9-fixture-final-approval.md",
        ]
        for needle in required:
            if needle not in commands:
                print(f"FAIL: emitted commands missing {needle!r}")
                print(commands)
                return 1

        bad_dep = base_manifest()
        bad_dep["cross_repo_dependencies"][0]["pr_state"] = "closed-unmerged"
        bad_dep["cross_repo_dependencies"][0].pop("waiver_ref", None)
        run(
            "bash",
            "scripts/verify-cross-repo-dependencies.sh",
            "--manifest",
            str(write_manifest(tmp, "bad-dep.yaml", bad_dep)),
            want=1,
        )

        bad_authority = base_manifest()
        bad_authority["merge_authority"] = {
            "mode": "explicit_action_grant",
            "pr_number": 10,
            "merge_method": "merge commit",
            "authorized_action": "mark ready and merge when satisfied",
            "authority_grant_ref": "fixture",
        }
        run(
            "bash",
            "scripts/verify-merge-authority.sh",
            "--manifest",
            str(write_manifest(tmp, "bad-authority.yaml", bad_authority)),
            want=1,
        )

        bad_gap = base_manifest()
        bad_gap["historical_receipt_gaps"][0]["strict_p3_certified"] = True
        run(
            "bash",
            "scripts/verify-historical-receipt-gaps.sh",
            "--manifest",
            str(write_manifest(tmp, "bad-gap.yaml", bad_gap)),
            want=1,
        )

        bad_grep = base_manifest()
        bad_grep["scope"]["cardinality_assertions"][0]["command"] = (
            "grep -rE 'FORBIDDEN_TOKEN' src/feature/ docs/reviews/"
        )
        run(
            "bash",
            "scripts/verify-grep-gates.sh",
            "--manifest",
            str(write_manifest(tmp, "bad-grep.yaml", bad_grep)),
            want=1,
        )

    print("v1_9_backlog_hardening_fixture: OK")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
