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
                "description": "Exactly one public fixture API; gate_only_invariant:GATE-ONLY-FIXTURE.",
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
        "deliverable_type": "standard",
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
        "gate_only_invariants": [
            {
                "id": "GATE-ONLY-FIXTURE",
                "rationale": "Fixture invariant intentionally represented by a gate.",
                "owning_phase": "D.6",
                "reconciliation_requirement": "Gate row must keep referencing this invariant id.",
                "disposable_after_merge": False,
            }
        ],
        "convergence_metrics": [
            {
                "cluster": "grep gate brittleness",
                "count": 2,
                "families": ["claude-opus-peer", "claude-opus-adversarial"],
                "disposition": "covered by v1.9 fixture hardening",
            }
        ],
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
        run("bash", "scripts/verify-v1-9-metadata.sh", "--manifest", str(good))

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

        both_bundles = base_manifest()
        both_bundles["p3_exception"] = {
            "name": "provider-limited-review-exception",
            "certification": "warning-only",
            "authorization_ref": "fixture authorization",
            "strict_p3_gap": "fixture strict-P3 gap",
            "caveat_text": "Strict P3 is not certified; warning-only exception.",
            "required_dispatch_bundles": [
                {
                    "phase": "D.5",
                    "intent_path": "review-board/v1-9-fixture-D.5-exception-intent.yaml",
                    "result_path": "review-board/v1-9-fixture-D.5-exception-result.yaml",
                }
            ],
        }
        commands = run(
            "bash",
            "scripts/emit-strict-p3-commands.sh",
            str(write_manifest(tmp, "both-bundles.yaml", both_bundles)),
        ).stdout
        if "p3_exception.required_dispatch_bundles" not in commands:
            print("FAIL: emitted commands did not include p3_exception bundle section")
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

        bad_dep_shape = base_manifest()
        bad_dep_shape["cross_repo_dependencies"] = ["not-an-object"]
        run(
            "bash",
            "scripts/verify-cross-repo-dependencies.sh",
            "--manifest",
            str(write_manifest(tmp, "bad-dep-shape.yaml", bad_dep_shape)),
            want=1,
        )

        bad_dep_open = base_manifest()
        bad_dep_open["cross_repo_dependencies"][0]["pr_state"] = "open"
        run(
            "bash",
            "scripts/verify-cross-repo-dependencies.sh",
            "--manifest",
            str(write_manifest(tmp, "bad-dep-open.yaml", bad_dep_open)),
            want=1,
        )

        bad_dep_path = base_manifest()
        bad_dep_path["cross_repo_dependencies"][0]["repo_path"] = "../../sibling"
        run(
            "bash",
            "scripts/verify-cross-repo-dependencies.sh",
            "--manifest",
            str(write_manifest(tmp, "bad-dep-path.yaml", bad_dep_path)),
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

        bad_recommendation_authority = base_manifest()
        bad_recommendation_authority["merge_authority"] = {
            "mode": "recommendation_only",
            "pr_number": 23,
        }
        bad_recommendation_authority_path = write_manifest(
            tmp, "bad-recommendation-authority.yaml", bad_recommendation_authority
        )
        run(
            "bash",
            "scripts/verify-merge-authority.sh",
            "--manifest",
            str(bad_recommendation_authority_path),
            want=1,
        )
        run(
            "bash",
            "scripts/verify-schema.sh",
            "--manifest",
            str(bad_recommendation_authority_path),
            want=1,
        )

        bad_recommendation_authority_zero = base_manifest()
        bad_recommendation_authority_zero["merge_authority"] = {
            "mode": "recommendation_only",
            "pr_number": 0,
        }
        run(
            "bash",
            "scripts/verify-merge-authority.sh",
            "--manifest",
            str(write_manifest(tmp, "bad-recommendation-authority-zero.yaml", bad_recommendation_authority_zero)),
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

        grep_cases = [
            ("bad-grep-bash-c.yaml", "bash -c \"grep -rE FORBIDDEN_TOKEN docs/specs/\""),
            ("bad-grep-dot-segment.yaml", "grep -rE 'FORBIDDEN_TOKEN' docs/./specs/"),
            ("bad-grep-no-slash.yaml", "grep -rE 'FORBIDDEN_TOKEN' docs/specs"),
            ("bad-grep-absolute.yaml", f"grep -rE 'FORBIDDEN_TOKEN' {ROOT / 'docs/specs'}"),
            ("bad-grep-equals.yaml", "rg --glob='*.md' FORBIDDEN_TOKEN docs/specs"),
            ("bad-grep-subshell.yaml", "(grep -rE 'FORBIDDEN_TOKEN' docs/specs/)"),
            ("bad-grep-find-exec.yaml", "find docs/specs -type f -exec grep -E FORBIDDEN_TOKEN {} +"),
            ("bad-grep-xargs.yaml", "find docs/specs -type f | xargs grep -E FORBIDDEN_TOKEN"),
        ]
        for name, command in grep_cases:
            case = base_manifest()
            case["scope"]["cardinality_assertions"][0]["command"] = command
            run(
                "bash",
                "scripts/verify-grep-gates.sh",
                "--manifest",
                str(write_manifest(tmp, name, case)),
                want=1,
            )

        grep_e_option = base_manifest()
        grep_e_option["scope"]["cardinality_assertions"][0]["command"] = (
            "grep -r -e FORBIDDEN_TOKEN src/feature/"
        )
        run(
            "bash",
            "scripts/verify-grep-gates.sh",
            "--manifest",
            str(write_manifest(tmp, "grep-e-option-good.yaml", grep_e_option)),
        )

        grep_nested_adopter_path = base_manifest()
        grep_nested_adopter_path["scope"]["cardinality_assertions"][0]["command"] = (
            "grep -rE 'FORBIDDEN_TOKEN' src/myproj/docs/specs/"
        )
        run(
            "bash",
            "scripts/verify-grep-gates.sh",
            "--manifest",
            str(write_manifest(tmp, "grep-nested-adopter-path-good.yaml", grep_nested_adopter_path)),
        )

        closeout_good = base_manifest()
        closeout_good["deliverable_type"] = "closeout-proof"
        closeout_good["gate_prerequisites"][0]["description"] = "Proof script passes for closeout."
        closeout_good["gate_prerequisites"][1]["description"] = "Zero product-code changes are enforced."
        closeout_good["gate_prerequisites"][4]["description"] = "Live-doc reconciliation is complete."
        run(
            "bash",
            "scripts/verify-v1-9-metadata.sh",
            "--manifest",
            str(write_manifest(tmp, "closeout-good.yaml", closeout_good)),
        )

        closeout_bad = base_manifest()
        closeout_bad["deliverable_type"] = "closeout-proof"
        run(
            "bash",
            "scripts/verify-v1-9-metadata.sh",
            "--manifest",
            str(write_manifest(tmp, "closeout-bad.yaml", closeout_bad)),
            want=1,
        )

        bad_gate_only = base_manifest()
        bad_gate_only["gate_only_invariants"][0]["id"] = "UNREFERENCED-GATE-ONLY"
        run(
            "bash",
            "scripts/verify-v1-9-metadata.sh",
            "--manifest",
            str(write_manifest(tmp, "bad-gate-only.yaml", bad_gate_only)),
            want=1,
        )

        for name, invariant_id in [
            ("bad-gate-only-short-g.yaml", "G"),
            ("bad-gate-only-short-test.yaml", "test"),
        ]:
            bad_gate_only_short = base_manifest()
            bad_gate_only_short["gate_only_invariants"][0]["id"] = invariant_id
            run(
                "bash",
                "scripts/verify-v1-9-metadata.sh",
                "--manifest",
                str(write_manifest(tmp, name, bad_gate_only_short)),
                want=1,
            )

        bad_convergence = base_manifest()
        bad_convergence["convergence_metrics"][0]["families"] = ["claude-opus-peer"]
        run(
            "bash",
            "scripts/verify-v1-9-metadata.sh",
            "--manifest",
            str(write_manifest(tmp, "bad-convergence.yaml", bad_convergence)),
            want=1,
        )

    print("v1_9_backlog_hardening_fixture: OK")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
