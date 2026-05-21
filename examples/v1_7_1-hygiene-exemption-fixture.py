"""v1.7.1 Workstream C fixture — receipt-safe artifact hygiene policy.

Exercises scripts/verify-hygiene-exemptions.sh against a tempdir manifest
+ inventory + bytes, asserting:

  (1) Exact path + sha256 + receipt-bound + named gate → PASS.
  (2) Same shape but mutated bytes (hash mismatch) → FAIL with the
      "drifted — redispatch or supersede" diagnostic.
  (3) Glob metacharacter in artifact_path (`*` or `?`) → FAIL with the
      "globs / exactly one file" diagnostic.
  (4) Directory entry (trailing slash) → FAIL.
  (5) Rule wildcard (`gate_rule: "*"`) → FAIL.
  (6) Receipt reference does not match any receipt → FAIL.
  (7) Receipt found but its sha256 disagrees with the exemption's
      sha256 → FAIL (hash-mismatched evidence).
  (8) No hygiene_exemptions declared → PASS (clean).

This is the mechanical complement to the schema's structural constraints
(verify-schema.sh catches globs/dirs/rule wildcards too, but the
hygiene script must reject them independently so the gate holds even
when the schema check is skipped).

Pure tempdir; no committed yaml fixtures. Runs as a self-test under
verify-all.sh.
"""

from __future__ import annotations

import hashlib
import os
import subprocess
import sys
import tempfile
from pathlib import Path

import yaml


def find_bundle_root() -> Path:
    for parent in Path(__file__).resolve().parents:
        if (parent / "scripts" / "verify-hygiene-exemptions.sh").is_file():
            return parent
    raise RuntimeError("could not locate llm-dev bundle root")


BUNDLE = find_bundle_root()
VERIFY = BUNDLE / "scripts" / "verify-hygiene-exemptions.sh"


def file_sha256(p: Path) -> str:
    h = hashlib.sha256()
    h.update(p.read_bytes())
    return h.hexdigest()


def make_synthetic_adopter(tmp: Path) -> dict:
    """Create a minimal manifest + inventory + receipt-pinned artifact.

    Returns a dict with paths the fixture cases below mutate.
    """
    review_board = tmp / "review-board"
    review_board.mkdir()
    artifact = review_board / "v171-hygiene-fixture-artifact.md"
    # Receipt-pinned bytes include trailing whitespace — the kind of
    # hygiene drift the exemption disposition mechanism is meant to
    # tolerate without silently rewriting the bytes.
    artifact.write_text("---\nphase: B.1\n---\n\n## Verdict\nApprove   \n")
    artifact_sha = file_sha256(artifact)

    inventory = tmp / "hygiene-fixture-receipts.yaml"
    inventory.write_text(
        yaml.safe_dump(
            {
                "schema_version": 1,
                "deliverable_id": "v171-hygiene-fixture",
                "receipts": [
                    {
                        "run_id": "v171-hygiene-run-1",
                        "deliverable_id": "v171-hygiene-fixture",
                        "phase": "B.1",
                        "role": "peer",
                        "family": "claude-sonnet",
                        "provider": "claude",
                        "template_id": "03-review-board-peer",
                        "template_version": "1.0.0",
                        "prompt_sha256": "0" * 64,
                        "input_artifact_sha256": "0" * 64,
                        "output_artifact_path": "review-board/v171-hygiene-fixture-artifact.md",
                        "output_artifact_sha256": artifact_sha,
                        "transcript_or_log_path": "review-board/.raw/v171-hygiene.raw.txt",
                        "started_at": "2026-05-21T00:00:00Z",
                        "ended_at": "2026-05-21T00:01:00Z",
                        "exit_code": 0,
                        "strict_p3_candidate": True,
                        "provider_limited_fallback": False,
                        "dispatch_intent_path": "review-board/v171-hygiene-fixture-intent.yaml",
                        "dispatch_result_path": "review-board/v171-hygiene-fixture-result.yaml",
                    }
                ],
            },
            sort_keys=False,
        )
    )
    return {
        "tmp": tmp,
        "artifact": artifact,
        "artifact_sha": artifact_sha,
        "inventory": inventory,
    }


def write_manifest(dest: Path, *, exemptions: list, inventory: Path | None) -> Path:
    manifest = {
        "id": "v171-hygiene-fixture",
        "manifest_version": "1.7.1",
        "lifecycle_receipt_inventory_path": str(inventory) if inventory else "",
        "hygiene_exemptions": exemptions,
    }
    dest.write_text(yaml.safe_dump(manifest, sort_keys=False))
    return dest


def run_verify(manifest: Path):
    proc = subprocess.run(
        ["bash", str(VERIFY), "--manifest", str(manifest)],
        capture_output=True,
        text=True,
    )
    return proc.returncode, proc.stderr + proc.stdout


CASES = []


def case(label, fn):
    try:
        fn()
    except AssertionError as e:
        print(f"  FAIL {label}: {e}", file=sys.stderr)
        CASES.append((label, False))
        return
    print(f"  PASS {label}")
    CASES.append((label, True))


def main() -> int:
    print("::: v1.7.1 Workstream C — receipt-safe artifact hygiene :::")

    with tempfile.TemporaryDirectory(prefix="v171-hygiene-") as tmpstr:
        tmp = Path(tmpstr)
        layout = make_synthetic_adopter(tmp)
        artifact = layout["artifact"]
        artifact_sha = layout["artifact_sha"]
        inventory = layout["inventory"]

        # ----- (1) Happy path -----
        def _c1():
            m = write_manifest(
                tmp / "case1-happy.yaml",
                inventory=inventory,
                exemptions=[
                    {
                        "artifact_path": "review-board/v171-hygiene-fixture-artifact.md",
                        "artifact_sha256": artifact_sha,
                        "receipt_path_or_item_id": "v171-hygiene-run-1",
                        "gate_rule": "trailing-whitespace",
                        "reason": "Test exemption disposition.",
                        "final_approval_disposition": "Carried as historical evidence debt; supersession at next dispatch.",
                    }
                ],
            )
            rc, out = run_verify(m)
            assert rc == 0, f"rc={rc}\nout={out}"
            assert "1/1 exemptions validated" in out, out

        # ----- (2) Hash mismatch -----
        def _c2():
            m = write_manifest(
                tmp / "case2-hash-mismatch.yaml",
                inventory=inventory,
                exemptions=[
                    {
                        "artifact_path": "review-board/v171-hygiene-fixture-artifact.md",
                        "artifact_sha256": "f" * 64,  # wrong
                        "receipt_path_or_item_id": "v171-hygiene-run-1",
                        "gate_rule": "trailing-whitespace",
                        "reason": "Test exemption disposition.",
                        "final_approval_disposition": "carried",
                    }
                ],
            )
            rc, out = run_verify(m)
            assert rc == 1, f"rc={rc}\nout={out}"
            assert "does not match bytes on disk" in out, out
            assert "redispatch or supersede" in out, out

        # ----- (3) Glob metacharacter -----
        def _c3():
            m = write_manifest(
                tmp / "case3-glob.yaml",
                inventory=inventory,
                exemptions=[
                    {
                        "artifact_path": "review-board/*.md",
                        "artifact_sha256": artifact_sha,
                        "receipt_path_or_item_id": "v171-hygiene-run-1",
                        "gate_rule": "trailing-whitespace",
                        "reason": "Test glob rejection.",
                        "final_approval_disposition": "carried",
                    }
                ],
            )
            rc, out = run_verify(m)
            assert rc == 1, f"rc={rc}\nout={out}"
            assert "glob metacharacters" in out, out

        # ----- (4) Directory entry -----
        def _c4():
            m = write_manifest(
                tmp / "case4-dir.yaml",
                inventory=inventory,
                exemptions=[
                    {
                        "artifact_path": "review-board/",
                        "artifact_sha256": artifact_sha,
                        "receipt_path_or_item_id": "v171-hygiene-run-1",
                        "gate_rule": "trailing-whitespace",
                        "reason": "Test dir rejection.",
                        "final_approval_disposition": "carried",
                    }
                ],
            )
            rc, out = run_verify(m)
            assert rc == 1, f"rc={rc}\nout={out}"
            assert "is a directory" in out, out

        # ----- (5) Rule wildcard -----
        def _c5():
            m = write_manifest(
                tmp / "case5-rule-wildcard.yaml",
                inventory=inventory,
                exemptions=[
                    {
                        "artifact_path": "review-board/v171-hygiene-fixture-artifact.md",
                        "artifact_sha256": artifact_sha,
                        "receipt_path_or_item_id": "v171-hygiene-run-1",
                        "gate_rule": "*",
                        "reason": "Test rule wildcard rejection.",
                        "final_approval_disposition": "carried",
                    }
                ],
            )
            rc, out = run_verify(m)
            assert rc == 1, f"rc={rc}\nout={out}"
            assert "wildcard" in out, out

        # ----- (6) No matching receipt -----
        def _c6():
            m = write_manifest(
                tmp / "case6-no-receipt.yaml",
                inventory=inventory,
                exemptions=[
                    {
                        "artifact_path": "review-board/v171-hygiene-fixture-artifact.md",
                        "artifact_sha256": artifact_sha,
                        "receipt_path_or_item_id": "this-run-id-does-not-exist",
                        "gate_rule": "trailing-whitespace",
                        "reason": "Test missing-receipt rejection.",
                        "final_approval_disposition": "carried",
                    }
                ],
            )
            rc, out = run_verify(m)
            assert rc == 1, f"rc={rc}\nout={out}"
            assert "no matching receipt was found" in out, out

        # ----- (7) Sha disagrees with receipt -----
        def _c7():
            # Build a second receipt inventory with a divergent sha for the same path.
            wrong_inv = tmp / "wrong-receipts.yaml"
            inv = yaml.safe_load(inventory.read_text())
            inv["receipts"][0]["output_artifact_sha256"] = "a" * 64  # divergent
            wrong_inv.write_text(yaml.safe_dump(inv, sort_keys=False))
            m = write_manifest(
                tmp / "case7-receipt-hash-disagree.yaml",
                inventory=wrong_inv,
                exemptions=[
                    {
                        "artifact_path": "review-board/v171-hygiene-fixture-artifact.md",
                        "artifact_sha256": artifact_sha,  # matches bytes
                        "receipt_path_or_item_id": "v171-hygiene-run-1",
                        "gate_rule": "trailing-whitespace",
                        "reason": "Test receipt sha disagreement.",
                        "final_approval_disposition": "carried",
                    }
                ],
            )
            rc, out = run_verify(m)
            assert rc == 1, f"rc={rc}\nout={out}"
            assert "does not match the sha256 in receipt" in out, out

        # ----- (8) No exemptions declared -----
        def _c8():
            m = write_manifest(tmp / "case8-empty.yaml", inventory=inventory, exemptions=[])
            rc, out = run_verify(m)
            assert rc == 0, f"rc={rc}\nout={out}"
            assert "no hygiene_exemptions declared" in out or "0 exemptions" in out, out

        case("(1) exact path + sha + receipt + named gate → PASS", _c1)
        case("(2) hash mismatch → FAIL with redispatch/supersede hint", _c2)
        case("(3) glob metacharacter in artifact_path → FAIL", _c3)
        case("(4) directory entry → FAIL", _c4)
        case("(5) rule wildcard `*` → FAIL", _c5)
        case("(6) receipt run_id not in inventory → FAIL", _c6)
        case("(7) receipt sha256 disagrees with exemption sha256 → FAIL", _c7)
        case("(8) no hygiene_exemptions declared → PASS clean", _c8)

    passed = sum(1 for _, ok in CASES if ok)
    failed = sum(1 for _, ok in CASES if not ok)
    print(f"::: v1.7.1 Workstream C: {passed} passed, {failed} failed")
    return 0 if failed == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
