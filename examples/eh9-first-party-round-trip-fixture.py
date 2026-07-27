#!/usr/bin/env python3
"""EH-9 (issue #138): plain FIRST-PARTY producer round-trip fixture.

Pins, deterministically and provider-free, through the REAL production
entrypoints, that a plain first-party dispatch → receipt append →
`verify-lifecycle` accept round-trip holds:

    synthetic first-party `claude` CLI
      → scripts/dispatch-family-review.sh  (--cli-binary + --test-mode + --append-receipt)
      → one appended lifecycle receipt
      → scripts/verify-lifecycle.sh --mode provider-limited-fallback ACCEPTS it.

Scope notes (issue #138 / EH-9 spike ZERO-EDIT-FEASIBLE, 2026-07-01):
  * The designed fixture path is `--cli-binary <stub> + --test-mode` (R-8).
    `--cli-binary` REQUIRES `--test-mode`; `--test-mode` in turn tags the
    appended receipt `strict_p3_candidate: false` / `provider_limited_fallback:
    true`, so the accepting verifier mode is `provider-limited-fallback` (NOT
    strict-p3 — this fixture certifies nothing and is warning-only).
  * The route is PLAIN FIRST-PARTY: family=claude, direct-exec, no attested
    third-party / router metadata on the receipt (asserted below).
  * No production script is modified. No live provider, credential, or network
    dependency: the CLI is a local synthetic stub.

Non-vacuity:
  * POSITIVE: the appended receipt is actually CONSUMED by lifecycle
    verification (accept → exit 0, status=provider_limited_fallback_complete).
  * NEGATIVE-A: removing the appended receipt makes verification FAIL.
  * NEGATIVE-B: materially corrupting the appended receipt's bound artifact
    hash makes verification FAIL (hash-mismatch).
  * GUARD: the `--skip-dispatch-verification` fixture bypass stays refused
    (exit 64) unless `LLM_DEV_TEST_FIXTURE=1` — proving the production guard
    that prevents fixture-only dispatch bypass is intact.

Exit convention for scripts/verify-all.sh: 0 = pass, 2 = honest skip
(python3/pyyaml unavailable), any other = failure.
"""

from __future__ import annotations

import os
import shutil
import sys
import tempfile
from pathlib import Path

try:
    import yaml
except ImportError:
    print("eh9-first-party-round-trip-fixture: SKIP (pyyaml missing)")
    sys.exit(2)

from _fixture_lib import bundle_root, run_expect, sha256_file

ROOT = bundle_root(__file__)
DISPATCH = ROOT / "scripts" / "dispatch-family-review.sh"
VLIFE = ROOT / "scripts" / "verify-lifecycle.sh"
# V2-I228 (#228), D.2 board correction: a review dispatch (one declaring
# --phase / --append-receipt) MUST name the manifest governing its review-cycle
# budget, so this fixture names a real within-budget one rather than
# demonstrating the opt-in bypass it exists alongside.
CB_GATE_MANIFEST = ROOT / "examples" / "cb-gate-manifests" / "eh9fp.yaml"

DELIVERABLE_ID = "eh9fp"
DISPATCH_ID = "eh9fp-B.1-peer"

# Route-attestation / router keys that a PLAIN first-party receipt must NOT
# carry (their presence would make this an attested-third-party/router route).
ROUTER_KEYS = (
    "evidence_trust_tier",
    "serving_provider",
    "wire_protocol",
    "route_attestation_profile_id",
    "opencode_provider_id",
    "opencode_model_ref",
    "opencode_base_url_env",
)

# --- synthetic first-party `claude` stub: answers the version/alias probes and
#     writes a verdict-shaped artifact to $FIXTURE_ARTIFACT_ABS, then exits 0. ---
CLAUDE_STUB = """#!/usr/bin/env bash
case "${1:-}" in
  --version) echo "claude fake 1.0"; exit 0 ;;
  --help) echo "'opus'"; echo "'sonnet'"; exit 0 ;;
esac
cat > "$FIXTURE_ARTIFACT_ABS" <<'ART'
---
phase: B.1
role: peer
family: claude
deliverable_id: eh9fp
status: completed
evidence_labels_used:
  - static-inspection
---

# EH-9 first-party fixture verdict

## Verdict

Approve

Static first-party fixture verdict for the plain producer round-trip.
ART
exit 0
"""

DISPATCH_INTENT = """manifest_version: "1.13.0"
authoring_session_family: codex
meta_orchestrator_family: codex
deliverable_author_family: codex
artifact_root: review-board
deliverable_id: eh9fp
lifecycle_receipt_inventory_path: review-board/receipts.yaml
dispatches:
  - dispatch_id: eh9fp-B.1-peer
    family: claude
    role: peer
    review_mode: phase-b-spec-review
    expected_provider: claude
    expected_cli: claude
    expected_model: auto
    expected_artifact: review-board/artifacts/eh9fp-B.1-peer.md
    prompt_path: review-board/.prompts/p.md
    evidence_cap: static-inspection
    dispatch_method: external-cli
    status: pending
"""

# Lifecycle manifest anchored at the adopter root so receipt paths
# (review-board/...) resolve against it. Author family = codex (NOT the claude
# reviewer family) so the peer receipt satisfies author-family exclusion.
LIFECYCLE_MANIFEST = """manifest_version: "1.8.0"
id: eh9fp
slug: eh9-first-party-round-trip-fixture
summary: "EH-9 plain first-party producer round-trip; single B.1 peer receipt appended by a synthetic first-party --test-mode dispatch."
owners: ["Jonathan Oh"]
scope:
  allowed_paths: []
  forbidden_paths: []
  forbidden_symbols: []
  cardinality_assertions: []
artifacts:
  spec: eh9-lifecycle-manifest.yaml
lifecycle_receipt_inventory_path: review-board/receipts.yaml
model_assignments:
  - phase: A
    assignments:
      codex: spec-author
  - phase: B.1
    assignments:
      claude: peer
fallback_evidence_mode: provider_limited_fallback
provider_limited_review_exception:
  scope: "B.1 peer role (single first-party fixture slot)"
  strict_p3_roles_unsatisfied: [peer]
  fallback_roles_used: [peer]
  evidence_type: framework_fallback_evidence
  strict_p3_certified: false
  authorization_ref: "synthetic fixture authorization: not real authorization"
  caveat_text: "Strict P3 is not certified for this fixture; provider-limited fallback is warning-only and cannot be marketed as strict closure."
watch_item: "provider-limited fallback labeling must never be claimed as strict P3."
gate_prerequisites: []
branch_map: { default: main }
"""


def build_repo(repo: Path) -> Path:
    """Materialize the synthetic adopter repo; return the artifact abs path."""
    (repo / "review-board" / ".prompts").mkdir(parents=True, exist_ok=True)
    (repo / "review-board" / "artifacts").mkdir(parents=True, exist_ok=True)
    (repo / "bin").mkdir(parents=True, exist_ok=True)
    (repo / "review-board" / ".prompts" / "p.md").write_text(
        "Review the spec please.\n", encoding="utf-8"
    )
    stub = repo / "bin" / "claude"
    stub.write_text(CLAUDE_STUB, encoding="utf-8")
    stub.chmod(0o755)
    (repo / "review-board" / "eh9-dispatch-intent.yaml").write_text(
        DISPATCH_INTENT, encoding="utf-8"
    )
    (repo / "eh9-lifecycle-manifest.yaml").write_text(
        LIFECYCLE_MANIFEST, encoding="utf-8"
    )
    return repo / "review-board" / "artifacts" / "eh9fp-B.1-peer.md"


def run_producer(repo: Path, artifact_abs: Path):
    """Run the REAL dispatch entrypoint through the designed test path."""
    import subprocess

    env = {**os.environ, "FIXTURE_ARTIFACT_ABS": str(artifact_abs)}
    cmd = [
        "bash", str(DISPATCH),
        "--family", "claude", "--lens", "peer", "--phase", "B.1", "--round", "1",
        "--template-id", "04-review-lens", "--template-version", "1.0.0",
        "--prompt-file", str(repo / "review-board" / ".prompts" / "p.md"),
        "--model", "auto",
        "--dispatch-id", DISPATCH_ID,
        "--artifact-path", "review-board/artifacts/eh9fp-B.1-peer.md",
        "--intent-file", str(repo / "review-board" / "eh9-dispatch-intent.yaml"),
        "--result-file", str(repo / "review-board" / "eh9-dispatch-result.yaml"),
        "--append-receipt", str(repo / "review-board" / "receipts.yaml"),
        "--artifact-root", "review-board", "--adopter-root", str(repo),
        "--circuit-breaker-manifest", str(CB_GATE_MANIFEST),
        "--cli-binary", str(repo / "bin" / "claude"), "--test-mode",
    ]
    return subprocess.run(
        cmd, cwd=str(repo), env=env, capture_output=True, text=True, check=False
    )


def vlife_cmd(repo: Path):
    return [
        "bash", str(VLIFE), str(repo / "eh9-lifecycle-manifest.yaml"),
        "--mode", "provider-limited-fallback", "--skip-dispatch-verification",
    ]


def main() -> int:
    failures: list[str] = []
    workdir = Path(tempfile.mkdtemp(prefix="eh9-first-party-"))
    try:
        repo = workdir / "repo"
        artifact_abs = build_repo(repo)

        # --- STEP 1: producer path (real dispatch entrypoint) ---
        proc = run_producer(repo, artifact_abs)
        if proc.returncode == 0:
            print("  PASS producer dispatch rc=0 (--cli-binary + --test-mode + --append-receipt)")
        else:
            print(
                f"  FAIL producer dispatch (rc={proc.returncode})\n"
                f"    stdout: {proc.stdout[:400]}\n    stderr: {proc.stderr[:400]}"
            )
            failures.append("producer-dispatch")
            # Nothing downstream is meaningful without a produced receipt.
            print("eh9-first-party-round-trip-fixture: FAIL")
            return 1

        receipts_path = repo / "review-board" / "receipts.yaml"
        result_path = repo / "review-board" / "eh9-dispatch-result.yaml"
        inv = yaml.safe_load(receipts_path.read_text(encoding="utf-8")) or {}
        receipts = inv.get("receipts") or []
        if len(receipts) != 1:
            print(f"  FAIL expected exactly one appended receipt, got {len(receipts)}")
            failures.append("receipt-count")
            print("eh9-first-party-round-trip-fixture: FAIL")
            return 1
        r = receipts[0]

        # --- receipt shape: first-party fallback receipt from the test path ---
        shape_ok = (
            r.get("phase") == "B.1"
            and r.get("role") == "peer"
            and r.get("family") == "claude"
            and r.get("strict_p3_candidate") is False
            and r.get("provider_limited_fallback") is True
        )
        if shape_ok:
            print("  PASS appended receipt is a first-party B.1/peer/claude fallback receipt")
        else:
            print(f"  FAIL unexpected receipt shape: { {k: r.get(k) for k in ('phase','role','family','strict_p3_candidate','provider_limited_fallback')} }")
            failures.append("receipt-shape")

        # --- PLAIN first-party: no attested-third-party / router metadata ---
        leaked = [k for k in ROUTER_KEYS if k in r]
        if not leaked:
            print("  PASS receipt carries no attested-third-party/router route metadata (plain first-party)")
        else:
            print(f"  FAIL receipt carries router/attestation keys (not plain first-party): {leaked}")
            failures.append("not-first-party")

        # --- mutual binding: artifact <-> result <-> receipt ---
        result_doc = yaml.safe_load(result_path.read_text(encoding="utf-8")) or {}
        result_row = next(
            (x for x in result_doc.get("results", []) if x.get("dispatch_id") == DISPATCH_ID),
            None,
        )
        artifact_sha = sha256_file(artifact_abs)
        binding_ok = (
            result_row is not None
            and r.get("output_artifact_sha256") == artifact_sha
            and str(result_row.get("artifact_sha256", "")).removeprefix("sha256:") == artifact_sha
            and r.get("prompt_sha256") == str(result_row.get("prompt_sha256", "")).removeprefix("sha256:")
            and (repo / str(r.get("dispatch_result_path", ""))).resolve() == result_path.resolve()
        )
        if binding_ok:
            print("  PASS artifact/result/receipt are mutually bound (output + prompt sha256, result path)")
        else:
            print("  FAIL artifact/result/receipt binding broken")
            print(f"    receipt.output_artifact_sha256={r.get('output_artifact_sha256')}")
            print(f"    actual artifact sha256={artifact_sha}")
            print(f"    result.artifact_sha256={result_row.get('artifact_sha256') if result_row else '<no-row>'}")
            failures.append("mutual-binding")

        # --- POSITIVE: verify-lifecycle CONSUMES and ACCEPTS the appended receipt ---
        env_fixture = {**os.environ, "LLM_DEV_TEST_FIXTURE": "1"}
        pos = run_expect(
            vlife_cmd(repo), 0,
            "verify-lifecycle accepts the appended receipt (provider-limited-fallback)",
            failures, env=env_fixture,
        )
        if "provider_limited_fallback_complete" not in (pos.stdout + pos.stderr):
            print("  FAIL positive accept did not report status=provider_limited_fallback_complete")
            failures.append("positive-status")

        # --- NEGATIVE-A: remove the appended receipt -> verification FAILS ---
        neg_a = workdir / "neg-a"
        shutil.copytree(repo, neg_a)
        inv_a_path = neg_a / "review-board" / "receipts.yaml"
        inv_a = yaml.safe_load(inv_a_path.read_text(encoding="utf-8")) or {}
        inv_a["receipts"] = []
        inv_a_path.write_text(yaml.safe_dump(inv_a, sort_keys=False), encoding="utf-8")
        run_expect(
            vlife_cmd(neg_a), 1,
            "negative control A: removing the appended receipt makes verification FAIL",
            failures, env=env_fixture,
        )

        # --- NEGATIVE-B: corrupt the receipt's bound artifact hash -> FAILS ---
        neg_b = workdir / "neg-b"
        shutil.copytree(repo, neg_b)
        inv_b_path = neg_b / "review-board" / "receipts.yaml"
        inv_b = yaml.safe_load(inv_b_path.read_text(encoding="utf-8")) or {}
        inv_b["receipts"][0]["output_artifact_sha256"] = "deadbeef" * 8
        inv_b_path.write_text(yaml.safe_dump(inv_b, sort_keys=False), encoding="utf-8")
        neg_b_proc = run_expect(
            vlife_cmd(neg_b), 1,
            "negative control B: corrupting the receipt's bound artifact hash makes verification FAIL",
            failures, env=env_fixture,
        )
        if "hash-mismatch" not in (neg_b_proc.stdout + neg_b_proc.stderr):
            print("  FAIL negative control B did not report hash-mismatch")
            failures.append("negative-b-diagnostic")

        # --- GUARD: fixture bypass stays refused (exit 64) without the env guard ---
        env_no_guard = {k: v for k, v in os.environ.items() if k != "LLM_DEV_TEST_FIXTURE"}
        guard = run_expect(
            vlife_cmd(repo), 64,
            "production guard intact: --skip-dispatch-verification refused without LLM_DEV_TEST_FIXTURE=1",
            failures, env=env_no_guard,
        )
        if "requires LLM_DEV_TEST_FIXTURE=1" not in (guard.stdout + guard.stderr):
            print("  FAIL guard refusal did not cite LLM_DEV_TEST_FIXTURE=1")
            failures.append("guard-diagnostic")

    finally:
        shutil.rmtree(workdir, ignore_errors=True)

    if failures:
        print(f"eh9-first-party-round-trip-fixture: FAIL ({len(failures)} assertion(s): {', '.join(failures)})")
        return 1
    print("eh9-first-party-round-trip-fixture: PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main())
