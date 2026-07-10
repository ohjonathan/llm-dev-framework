#!/usr/bin/env python3
"""Regression fixture for Issue #61 redispatch evidence repair."""

from __future__ import annotations

import copy
import hashlib
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import yaml


REPO = Path(__file__).resolve().parents[1]
DISPATCH = REPO / "scripts" / "dispatch-family-review.sh"
VERIFY_FAMILY = REPO / "scripts" / "verify-family-dispatch.sh"
VERIFY_LIFECYCLE = REPO / "scripts" / "verify-lifecycle.sh"
LLM_DEV = REPO / "scripts" / "llm-dev"


def run(cmd, *, env=None, cwd=REPO, expect=0):
    proc = subprocess.run(
        [str(c) for c in cmd],
        cwd=cwd,
        env=env,
        text=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
    )
    if proc.returncode != expect:
        print("COMMAND:", " ".join(str(c) for c in cmd), file=sys.stderr)
        print("EXPECTED:", expect, "GOT:", proc.returncode, file=sys.stderr)
        print("STDOUT:\n" + proc.stdout, file=sys.stderr)
        print("STDERR:\n" + proc.stderr, file=sys.stderr)
        raise AssertionError("command exit mismatch")
    return proc


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def dump_yaml(path: Path, doc) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(yaml.safe_dump(doc, sort_keys=False), encoding="utf-8")


def load_yaml(path: Path):
    return yaml.safe_load(path.read_text(encoding="utf-8")) or {}


def rel(path: Path) -> str:
    return path.resolve().relative_to(REPO).as_posix()


def make_fake_agy(bin_dir: Path) -> Path:
    agy = bin_dir / "agy"
    bin_dir.mkdir(parents=True, exist_ok=True)
    agy.write_text(
        """#!/usr/bin/env bash
set -euo pipefail
if [[ "${1:-}" == "--version" ]]; then
  echo "1.0.9"
  exit 0
fi
if [[ "${1:-}" == "--help" ]]; then
  echo "agy --sandbox --print --print-timeout"
  exit 0
fi
round="${FIXTURE_ROUND:-1}"
echo "fixture stderr round ${round}" >&2
cat <<EOF
---
deliverable_id: redispatch-fixture
phase: B.1
role: peer
family: gemini
status: completed
evidence_labels_used:
  - static-inspection
---
# Gemini fixture round ${round}

## Verdict
Approve

### Notes
- PASS fixture redispatch round ${round}.
EOF
""",
        encoding="utf-8",
    )
    agy.chmod(0o755)
    return agy


def wrapper_capture_immutability(tmp: Path) -> tuple[Path, Path, Path]:
    root = tmp / "wrapper"
    rb = root / "review-board"
    rb.mkdir(parents=True)
    fake_agy = make_fake_agy(root / "bin")
    prompt = root / "prompt.md"
    intent = root / "redispatch-dispatch-intent.yaml"
    result = rb / "redispatch-dispatch-result.yaml"
    artifact_rel = "review-board/redispatch-fixture-B.1-gemini-peer.md"
    dispatch_id = "redispatch-fixture-B.1-gemini-peer"

    dump_yaml(
        intent,
        {
            "deliverable_id": "redispatch-fixture",
            "artifact_root": "review-board",
            "dispatches": [
                {
                    "dispatch_id": dispatch_id,
                    "family": "gemini",
                    "expected_cli": "agy",
                    "expected_model": "auto",
                    "expected_artifact": artifact_rel,
                    "role": "peer",
                    "evidence_cap": "static-inspection",
                }
            ],
        },
    )

    first_paths = {}
    for round_no in (1, 2):
        prompt.write_text(f"prompt bytes for round {round_no}\n", encoding="utf-8")
        env = os.environ.copy()
        env["FIXTURE_ROUND"] = str(round_no)
        run(
            [
                "bash",
                DISPATCH,
                "--family",
                "gemini",
                "--expected-cli",
                "agy",
                "--lens",
                "peer",
                "--prompt-file",
                prompt,
                "--model",
                "auto",
                "--dispatch-id",
                dispatch_id,
                "--artifact-path",
                artifact_rel,
                "--intent-file",
                intent,
                "--result-file",
                result,
                "--artifact-root",
                "review-board",
                "--adopter-root",
                root,
                "--cli-binary",
                fake_agy,
                "--test-mode",
            ],
            env=env,
            cwd=root,
        )
        doc = load_yaml(result)
        rows = [r for r in doc.get("results", []) if r.get("dispatch_id") == dispatch_id]
        current = rows[-1]
        if round_no == 1:
            first_paths = {
                "prompt": root / current["prompt_path"],
                "raw": root / current["raw_output_path"],
                "stderr": root / current["stderr_path"],
            }
            first_hashes = {k: sha256(v) for k, v in first_paths.items()}
        else:
            assert {k: sha256(v) for k, v in first_paths.items()} == first_hashes

    doc = load_yaml(result)
    rows = [r for r in doc.get("results", []) if r.get("dispatch_id") == dispatch_id]
    assert len(rows) == 2, rows
    assert rows[0]["capture_id"] != rows[1]["capture_id"]
    assert rows[0]["superseded_by_capture_id"] == rows[1]["capture_id"]
    assert "superseded_by_capture_id" not in rows[1]
    assert "prompt bytes for round 1" in first_paths["prompt"].read_text(encoding="utf-8")
    assert "Gemini fixture round 1" in first_paths["raw"].read_text(encoding="utf-8")
    assert "fixture stderr round 1" in first_paths["stderr"].read_text(encoding="utf-8")
    assert "Gemini fixture round 2" in (root / rows[1]["raw_output_path"]).read_text(encoding="utf-8")

    def expect_result_failure(label: str, mutator, needle: str) -> None:
        bad = copy.deepcopy(doc)
        mutator(bad)
        bad_result = rb / f"{label}.yaml"
        dump_yaml(bad_result, bad)
        proc = run(
            [
                "bash",
                VERIFY_FAMILY,
                "--allow-pending",
                "--intent",
                intent,
                "--result",
                bad_result,
                "--adopter-root",
                root,
            ],
            expect=1,
        )
        assert needle in proc.stderr, proc.stderr

    def active_duplicate(bad):
        for row in bad["results"]:
            row.pop("superseded_by_capture_id", None)

    def missing_capture_target(bad):
        bad["results"][0]["superseded_by_capture_id"] = "missing-capture"

    def missing_backlink(bad):
        bad["results"][1].pop("supersedes_capture_ids", None)

    def capture_cycle(bad):
        bad["results"][1]["superseded_by_capture_id"] = bad["results"][0]["capture_id"]
        bad["results"][1]["superseded_at"] = "2026-05-26T00:00:00Z"
        bad["results"][0]["supersedes_capture_ids"] = [bad["results"][1]["capture_id"]]

    expect_result_failure("redispatch-active-duplicate-result", active_duplicate, "result-supersession")
    expect_result_failure("redispatch-missing-capture-target", missing_capture_target, "no target row")
    expect_result_failure("redispatch-missing-capture-backlink", missing_backlink, "does not back-link")
    expect_result_failure("redispatch-capture-cycle", capture_cycle, "supersession cycle")
    return root, intent, result


def mutate_superseded_fixture(tmp: Path, name: str, mutator) -> Path:
    src = REPO / "examples" / "lifecycle-receipt-fixtures"
    dst = tmp / name
    shutil.copytree(src, dst)
    receipts_path = dst / "receipts-strict-happy.yaml"
    doc = load_yaml(receipts_path)
    mutator(doc)
    dump_yaml(receipts_path, doc)
    return dst / "manifest-strict-happy.yaml"


def add_valid_supersession(doc) -> tuple[str, str]:
    original = doc["receipts"][0]
    old = copy.deepcopy(original)
    new = copy.deepcopy(original)
    old["run_id"] = original["run_id"] + "-round1"
    new["run_id"] = original["run_id"] + "-round2"
    old["round"] = 1
    new["round"] = 2
    old["dispatch_id"] = "lifecycle-supersession-fixture"
    new["dispatch_id"] = "lifecycle-supersession-fixture"
    old["capture_id"] = "lifecycle-supersession-fixture.r1"
    new["capture_id"] = "lifecycle-supersession-fixture.r2"
    old["superseded_by_run_id"] = new["run_id"]
    old["superseded_at"] = "2026-05-26T00:00:00Z"
    old["supersession_reason"] = "fixture redispatch"
    new["supersedes_run_ids"] = [old["run_id"]]
    new["supersession_reason"] = "fixture redispatch"
    doc["receipts"] = [old, new] + doc["receipts"][1:]
    return old["run_id"], new["run_id"]


def lifecycle_supersession_checks(tmp: Path) -> None:
    manifest = mutate_superseded_fixture(tmp, "lifecycle-valid", add_valid_supersession)
    env = os.environ.copy()
    env["LLM_DEV_TEST_FIXTURE"] = "1"
    run(
        [
            "bash",
            VERIFY_LIFECYCLE,
            manifest,
            "--mode",
            "strict-p3",
            "--skip-dispatch-verification",
        ],
        env=env,
    )

    def expect_diag(label: str, mutator, needle: str) -> None:
        m = mutate_superseded_fixture(tmp, label, mutator)
        proc = run(
            [
                "bash",
                VERIFY_LIFECYCLE,
                m,
                "--mode",
                "strict-p3",
                "--skip-dispatch-verification",
            ],
            env=env,
            expect=1,
        )
        combined = proc.stdout + proc.stderr
        assert needle in combined, combined

    def missing_target(doc):
        doc["receipts"][0]["superseded_by_run_id"] = "missing-run-id"

    def self_supersession(doc):
        rid = doc["receipts"][0]["run_id"]
        doc["receipts"][0]["superseded_by_run_id"] = rid

    def cycle(doc):
        old_id, new_id = add_valid_supersession(doc)
        doc["receipts"][0]["superseded_by_run_id"] = new_id
        doc["receipts"][1]["superseded_by_run_id"] = old_id

    def cross_family(doc):
        doc["receipts"][0]["superseded_by_run_id"] = doc["receipts"][1]["run_id"]

    def stderr_hash_mismatch(doc):
        doc["receipts"][0]["stderr_path"] = doc["receipts"][0]["transcript_or_log_path"]
        doc["receipts"][0]["stderr_sha256"] = "0" * 64

    expect_diag("lifecycle-missing-target", missing_target, "supersession-target-missing")
    expect_diag("lifecycle-self", self_supersession, "supersession-self-cycle")
    expect_diag("lifecycle-cycle", cycle, "supersession-cycle")
    expect_diag("lifecycle-cross-family", cross_family, "supersession-field-mismatch")
    expect_diag("lifecycle-stderr-hash", stderr_hash_mismatch, "hash-mismatch")


def write_repair_tree(
    root: Path,
    *,
    corrupt_raw: bool = False,
    missing_stderr: bool = False,
    superseded_result: bool = False,
) -> Path:
    rb = root / "review-board"
    prompts = rb / ".prompts"
    raw = rb / ".raw"
    prompts.mkdir(parents=True, exist_ok=True)
    raw.mkdir(parents=True, exist_ok=True)
    prompt = prompts / "shared.md"
    raw_out = raw / "shared.raw.txt"
    stderr = raw / "shared.stderr.txt"
    artifact = rb / "repair-fixture-B.1-gemini-peer.md"
    prompt.write_text("shared prompt bytes for new round\n", encoding="utf-8")
    raw_out.write_text("shared raw bytes for new round\n", encoding="utf-8")
    stderr.write_text("shared stderr bytes for new round\n", encoding="utf-8")
    artifact.write_text(
        """---
deliverable_id: repair-fixture
phase: B.1
role: peer
family: gemini
status: completed
evidence_labels_used:
  - static-inspection
---
### REPAIR-1
- Verdict: PASS repair fixture.
""",
        encoding="utf-8",
    )
    prompt_hash = sha256(prompt)
    raw_hash = sha256(raw_out)
    stderr_hash = sha256(stderr)
    artifact_hash = sha256(artifact)
    if corrupt_raw:
        raw_out.write_text("corrupted shared raw bytes\n", encoding="utf-8")
    if missing_stderr:
        stderr.unlink()

    result = rb / "repair-dispatch-result.yaml"
    dispatch_id = "repair-fixture-B.1-gemini-peer"
    dump_yaml(
        result,
        {
            "results": [
                {
                    "dispatch_id": dispatch_id,
                    "family": "gemini",
                    "role": "peer",
                    "status": "completed",
                    "prompt_path": rel(prompt),
                    "prompt_sha256": f"sha256:{prompt_hash}",
                    "raw_output_path": rel(raw_out),
                    "raw_output_hash": f"sha256:{raw_hash}",
                    "stderr_path": rel(stderr),
                    "stderr_hash": f"sha256:{stderr_hash}",
                    "artifact_path": rel(artifact),
                    "artifact_sha256": f"sha256:{artifact_hash}",
                }
            ]
        },
    )
    if superseded_result:
        result_doc = load_yaml(result)
        result_doc["results"][0]["superseded_by_capture_id"] = "later-capture"
        result_doc["results"][0]["superseded_at"] = "2026-05-26T00:01:00Z"
        result_doc["results"][0]["supersession_reason"] = "fixture pre-superseded row"
        dump_yaml(result, result_doc)
    inventory = root / "receipts.yaml"
    base_receipt = {
        "deliverable_id": "repair-fixture",
        "phase": "B.1",
        "role": "peer",
        "family": "gemini",
        "provider": "gemini",
        "template_id": "fixture-template",
        "template_version": "1.0.0",
        "prompt_sha256": prompt_hash,
        "input_artifact_sha256": prompt_hash,
        "output_artifact_path": rel(artifact),
        "output_artifact_sha256": artifact_hash,
        "transcript_or_log_path": rel(raw_out),
        "stderr_path": rel(stderr),
        "stderr_sha256": stderr_hash,
        "started_at": "2026-05-26T00:00:00Z",
        "ended_at": "2026-05-26T00:00:30Z",
        "exit_code": 0,
        "strict_p3_candidate": True,
        "provider_limited_fallback": False,
        "dispatch_intent_path": rel(root / "repair-dispatch-intent.yaml"),
        "dispatch_result_path": rel(result),
        "dispatch_id": dispatch_id,
    }
    old = {**base_receipt, "run_id": "repair-old", "round": 1}
    new = {**base_receipt, "run_id": "repair-new", "round": 2}
    dump_yaml(inventory, {"schema_version": 1, "deliverable_id": "repair-fixture", "receipts": [old, new]})
    dump_yaml(root / "manifest.yaml", {"id": "repair-fixture", "lifecycle_receipt_inventory_path": "receipts.yaml"})
    (root / "repair-dispatch-intent.yaml").write_text("dispatches: []\n", encoding="utf-8")
    return root / "manifest.yaml"


def repair_cli_checks(tmp: Path) -> None:
    manifest = write_repair_tree(tmp / "repair-ok")
    proc = run(
        [
            LLM_DEV,
            "repair-redispatch",
            "--manifest",
            manifest,
            "--old-run-id",
            "repair-old",
            "--new-run-id",
            "repair-new",
            "--reason",
            "fixture redispatch repair",
            "--issue-ref",
            "#61",
            "--freeze-new-captures",
        ]
    )
    assert "no old bytes were fabricated" in proc.stdout
    inv = load_yaml(manifest.parent / "receipts.yaml")
    old, new = inv["receipts"]
    assert old["superseded_by_run_id"] == "repair-new"
    assert old["supersession_issue_ref"] == "#61"
    assert old["supersession_repair_tool"] == "scripts/llm-dev repair-redispatch"
    assert "repair-old" in new["supersedes_run_ids"]
    assert new["capture_id"].startswith("repair-fixture-B.1-gemini-peer.repair.")
    for field in ("transcript_or_log_path", "stderr_path"):
        assert Path(REPO / new[field]).is_file()
    assert Path(REPO / new["transcript_or_log_path"]).name.endswith(".raw.txt")
    assert Path(REPO / new["stderr_path"]).name.endswith(".stderr.txt")
    result = load_yaml(manifest.parent / "review-board" / "repair-dispatch-result.yaml")
    row = result["results"][0]
    assert row["capture_id"] == new["capture_id"]
    assert row["raw_output_path"] == new["transcript_or_log_path"]
    assert row["stderr_path"] == new["stderr_path"]
    assert row["supersession_issue_ref"] == "#61"

    bad_manifest = write_repair_tree(tmp / "repair-bad", corrupt_raw=True)
    proc = run(
        [
            LLM_DEV,
            "repair-redispatch",
            "--manifest",
            bad_manifest,
            "--old-run-id",
            "repair-old",
            "--new-run-id",
            "repair-new",
            "--reason",
            "fixture redispatch repair",
            "--issue-ref",
            "#61",
            "--freeze-new-captures",
        ],
        expect=1,
    )
    assert "raw output hash mismatch before freeze" in proc.stderr

    missing_stderr_manifest = write_repair_tree(tmp / "repair-missing-stderr", missing_stderr=True)
    proc = run(
        [
            LLM_DEV,
            "repair-redispatch",
            "--manifest",
            missing_stderr_manifest,
            "--old-run-id",
            "repair-old",
            "--new-run-id",
            "repair-new",
            "--reason",
            "fixture redispatch repair",
            "--issue-ref",
            "#61",
            "--freeze-new-captures",
        ],
        expect=1,
    )
    assert "declared stderr capture is not readable" in proc.stderr

    short_reason_manifest = write_repair_tree(tmp / "repair-short-reason")
    proc = run(
        [
            LLM_DEV,
            "repair-redispatch",
            "--manifest",
            short_reason_manifest,
            "--old-run-id",
            "repair-old",
            "--new-run-id",
            "repair-new",
            "--reason",
            "x",
            "--issue-ref",
            "#61",
        ],
        expect=1,
    )
    assert "at least 12 characters" in proc.stderr

    superseded_result_manifest = write_repair_tree(tmp / "repair-superseded-result", superseded_result=True)
    proc = run(
        [
            LLM_DEV,
            "repair-redispatch",
            "--manifest",
            superseded_result_manifest,
            "--old-run-id",
            "repair-old",
            "--new-run-id",
            "repair-new",
            "--reason",
            "fixture redispatch repair",
            "--issue-ref",
            "#61",
            "--freeze-new-captures",
        ],
        expect=1,
    )
    assert "matches only superseded dispatch-result rows" in proc.stderr


def main() -> int:
    with tempfile.TemporaryDirectory(prefix="redispatch-fixture-") as tmp_s:
        tmp = Path(tmp_s)
        wrapper_capture_immutability(tmp)
        lifecycle_supersession_checks(tmp)

    tmp_parent = REPO / ".tmp-redispatch-fixture"
    tmp_parent.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="run-", dir=tmp_parent) as tmp_s:
        repair_cli_checks(Path(tmp_s))
    try:
        tmp_parent.rmdir()
    except OSError:
        pass
    print("redispatch-evidence-repair-fixture: PASS")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
