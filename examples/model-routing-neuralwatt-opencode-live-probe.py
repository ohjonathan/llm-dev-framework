#!/usr/bin/env python3
"""Optional live probe for S4/S4a Neuralwatt + OpenCode advisory routing.

The probe is intentionally skipped unless the operator provides Neuralwatt
configuration through environment variables. It records no secrets and verifies
only the existing verdict/receipt shape.

Only the S6a-attested leg (glm/glm-5.2) gates verify-all: it is the one leg
whose receipt counts as strict-P3 evidence. Advisory legs (qwen, or any
operator-overridden model) SKIP when their pinned model is absent from the
NeuralWatt /models catalog and WARN instead of failing on provider-side
dispatch failures; framework-side contract violations still fail on any leg.
"""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import tempfile
import urllib.request
from pathlib import Path

import yaml

from _fixture_lib import bundle_root


ROOT = bundle_root(__file__)
DISPATCH = ROOT / "scripts" / "dispatch-family-review.sh"
VERIFY = ROOT / "scripts" / "verify-family-dispatch.sh"
DEFAULT_MODELS = {
    "glm": "glm-5.2",
    # 2026-07-02: the previous default (Qwen/Qwen3-Coder-480B-A35B-Instruct)
    # left the NeuralWatt catalog, so the leg failed not-found-404 out of the
    # box. qwen3.5-397b is a served replacement (assessed usable in
    # docs/reports/model-capability/neuralwatt-rpux2-comparison-matrix.md).
    "qwen": "qwen3.5-397b",
}
MODEL_ENV_BY_FAMILY = {
    "glm": "NEURALWATT_GLM_MODEL_ID",
    "qwen": "NEURALWATT_QWEN_MODEL_ID",
}
FAILURE_CLASSES = {
    "missing-auth",
    "auth-401-403",
    "not-found-404",
    "rate-limit-429",
    "server-5xx",
    "local-cli-error",
    # i205 R1/R9: a LOCAL sandbox-filesystem denial (OpenCode denied opening its
    # OWN log inside this capture's wrapper-owned XDG_DATA_HOME) is accepted as
    # a distinct class and is NOT the same fault as local-cli-error.
    "sandbox-filesystem-denied",
    "timeout",
    "malformed-output",
}
# i205 R4/R9: the wrapper owns the per-capture XDG runtime root. The probe never
# supplies XDG_DATA_HOME / XDG_STATE_HOME to the dispatcher — it strips them
# from the child environment, so a green live probe proves wrapper ownership
# rather than an operator-supplied workaround.
WRAPPER_OWNED_ENV_KEYS = ("XDG_DATA_HOME", "XDG_STATE_HOME")
S6A_PROFILE_ID = "neuralwatt-opencode-glm-5-2-v1"


def dispatch_env() -> dict:
    env = dict(os.environ)
    for key in WRAPPER_OWNED_ENV_KEYS:
        env.pop(key, None)
    return env


def write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def write_yaml(path: Path, data) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(yaml.safe_dump(data, sort_keys=False), encoding="utf-8")


def select_probe_families() -> list[str] | None:
    """Families to probe this run. Default covers BOTH the S4 GLM dogfood
    target and the S4a Qwen target; pin one via NEURALWATT_PROBE_FAMILY."""
    pinned = os.environ.get("NEURALWATT_PROBE_FAMILY", "").strip().lower()
    if not pinned:
        return ["glm", "qwen"]
    if pinned not in DEFAULT_MODELS:
        print(
            "FAIL neuralwatt-opencode-live-probe: NEURALWATT_PROBE_FAMILY must be "
            f"one of {sorted(DEFAULT_MODELS)}, got {pinned!r}"
        )
        return None
    return [pinned]


def model_id_for(family: str) -> str:
    return (
        os.environ.get(MODEL_ENV_BY_FAMILY[family])
        or os.environ.get("NEURALWATT_MODEL_ID")
        or DEFAULT_MODELS[family]
    )


def is_s6a_attested(family: str, model_id: str) -> bool:
    """Only the exact S6a profile tuple produces countable strict-P3
    evidence; every other family/model combination is advisory."""
    return family == "glm" and model_id == "glm-5.2"


def fetch_catalog_model_ids() -> set[str] | None:
    """Model ids currently served by the NeuralWatt /models catalog, or
    None when the catalog is unreachable/unparseable (fail-open: the
    dispatch itself classifies provider failures).

    The catalog is DYNAMIC — observed 2026-07-02 returning a transient
    partial listing between two full listings moments apart. Absence from
    the catalog is therefore only ever used to SKIP an advisory leg,
    never to fail one, and the attested leg does not consult it. Fetched
    fresh PER advisory leg (PR #141 review obs 3): a snapshot shared
    across legs could go stale mid-run, and attested-only runs skip the
    network call entirely."""
    base = os.environ.get("NEURALWATT_BASE_URL", "").rstrip("/")
    if not base:
        return None
    # D2-CX-007: Request construction sits inside the try — a malformed
    # base URL raises ValueError at construction time and must fail open
    # like every other catalog fault (the dispatch itself will classify
    # the broken configuration).
    try:
        request = urllib.request.Request(
            base + "/models",
            headers={
                "Authorization": "Bearer " + os.environ.get("NEURALWATT_API_KEY", "")
            },
        )
        with urllib.request.urlopen(request, timeout=30) as response:
            payload = json.load(response)
    except (OSError, ValueError):
        return None
    rows = payload.get("data") if isinstance(payload, dict) else None
    # D2-CX-006: a malformed catalog shape (data not a list) must fail
    # open like any other unparseable catalog, never raise out of the
    # helper and hard-fail the probe.
    if not isinstance(rows, list):
        return None
    ids = {
        str(row.get("id")).strip()
        for row in rows
        if isinstance(row, dict) and row.get("id")
    }
    return ids or None


def run_probe(family: str, model_id: str) -> str:
    """Run one live GLM/Qwen Neuralwatt/OpenCode dispatch. Returns "pass"
    on a clean completed+verified receipt (including an F38-promoted
    sibling file) and "fail" on any framework-side contract violation.

    Advisory legs (anything that is not the exact S6a-attested tuple)
    never gate verify-all on PROVIDER-side outcomes: a pinned model
    missing from the catalog returns "advisory-skip" without dispatching,
    and a classified dispatch failure or timeout returns "advisory-warn".
    Framework-side violations (missing/duplicated result rows, invalid or
    misplaced failure classes, verifier rejection of a completed receipt
    or of a failed advisory receipt — the latter is verifier-validated
    BEFORE it may soften, per D2-CX-003; a failed attested receipt is
    already fatal via its classification) still return "fail" on every
    leg — those signal our own tooling broke, not the provider.

    Uses an EXTERNAL adopter root (outside the framework checkout) so that
    when the real OpenCode CLI writes its verdict to a sibling file under
    --dir, F38 promotes a short adopter-relative path — matching a real
    adopter layout and avoiding framework-root pollution."""
    model_ref = f"neuralwatt/{model_id}"
    s6a_attested = is_s6a_attested(family, model_id)
    advisory = not s6a_attested
    if advisory:
        catalog = fetch_catalog_model_ids()
        if catalog is not None and model_id not in catalog:
            print(
                f"  SKIP neuralwatt-opencode-live-probe[{family}]: advisory model "
                f"{model_id} is not in the NeuralWatt /models catalog"
            )
            return "advisory-skip"
    with tempfile.TemporaryDirectory(prefix="nw-opencode-live-") as td:
        adopter = Path(td)
        rb = adopter / "review-board"
        did = f"s4-{family}-live"
        prompt = rb / ".prompts" / f"{did}.md"
        artifact = rb / f"{did}.md"
        intent = rb / f"{did}-dispatch-intent.yaml"
        result = rb / f"{did}-dispatch-result.yaml"

        def arel(p: Path) -> str:
            return str(p.resolve().relative_to(adopter.resolve()))

        # Bind the OUTPUT LOCATION: OpenCode is agentic and, given an unbound
        # prompt, may write the artifact to its own temp scratch dir (outside
        # the adopter root), which is correctly refused. Tell it the exact
        # artifact path under --dir (the relative path also equals the
        # --artifact-path the dispatcher passes, so a compliant write lands at
        # the expected path -> worker_file). Relative (not absolute) keeps the
        # prompt free of the random temp-dir path that would trip redaction.
        write_text(
            prompt,
            "You are reviewing code. Write the COMPLETE review artifact — and "
            f"nothing else — to the file '{arel(artifact)}' relative to the "
            "project working directory (the --dir you were given). Do not create "
            "any other files. Do not write to any temporary, scratch, or system "
            "directory. The file must contain exactly: YAML frontmatter with "
            f"phase: B.1, role: peer, family: {family}, deliverable_id: {did}, "
            "status: completed; then an H1 heading; then a '## Verdict' heading; "
            "then the single word Approve. Do not include reasoning. Do not print "
            "the artifact to stdout.\n",
        )
        dispatch = {
            "dispatch_id": did,
            "family": family,
            "role": "peer",
            "review_mode": "neuralwatt-opencode-live-probe",
            "expected_provider": family,
            "expected_cli": "opencode",
            "expected_model": model_id,
            "expected_artifact": arel(artifact),
            "evidence_cap": "static-inspection",
            "dispatch_method": "external-cli",
            "serving_provider": "neuralwatt",
            "wire_protocol": "openai-compatible",
            "opencode_provider_id": "neuralwatt",
            "opencode_model_ref": model_ref,
            "opencode_base_url_env": "NEURALWATT_BASE_URL",
            "opencode_api_key_env": "NEURALWATT_API_KEY",
            "endpoint_origin_label": "neuralwatt",
        }
        if s6a_attested:
            dispatch.update(
                {
                    "evidence_trust_tier": "attested-third-party",
                    "route_attestation_profile_id": S6A_PROFILE_ID,
                }
            )
        else:
            dispatch.update(
                {
                    "advisory_only": True,
                    "advisory_mode": "route",
                    "advisory_reason": f"optional S4 {family.upper()} Neuralwatt live response-shape probe",
                    "evidence_trust_tier": "self-asserted-router",
                }
            )
        write_yaml(
            intent,
            {
                "manifest_version": "1.13.0",
                "authoring_session_family": "codex",
                "meta_orchestrator_family": "codex",
                "deliverable_author_family": "codex",
                "artifact_root": "review-board",
                "dispatches": [dispatch],
            },
        )

        try:
            proc = subprocess.run(
                [
                    "bash",
                    str(DISPATCH),
                    "--family",
                    family,
                    "--expected-cli",
                    "opencode",
                    "--lens",
                    "peer",
                    "--prompt-file",
                    arel(prompt),
                    "--model",
                    model_id,
                    "--dispatch-id",
                    did,
                    "--artifact-path",
                    arel(artifact),
                    "--intent-file",
                    arel(intent),
                    "--result-file",
                    arel(result),
                    "--adopter-root",
                    str(adopter),
                ],
                cwd=adopter,
                capture_output=True,
                text=True,
                timeout=180,
                env=dispatch_env(),
            )
        except subprocess.TimeoutExpired:
            if advisory:
                print(
                    f"  WARN neuralwatt-opencode-live-probe[{family}]: advisory leg "
                    "timed out (non-gating)"
                )
                return "advisory-warn"
            print(f"FAIL neuralwatt-opencode-live-probe[{family}]: timeout")
            return "fail"
        if not result.exists():
            print(
                f"FAIL neuralwatt-opencode-live-probe[{family}]: dispatcher produced no result "
                f"(rc={proc.returncode})"
            )
            return "fail"

        data = yaml.safe_load(result.read_text(encoding="utf-8")) or {}
        rows = data.get("results") or []
        if len(rows) != 1:
            print(f"FAIL neuralwatt-opencode-live-probe[{family}]: result count {len(rows)}")
            return "fail"
        row = rows[0]
        failure_class = row.get("opencode_dispatch_failure_class")
        # D2-CX-004: fail closed on non-terminal rows. A queued/pending row
        # would skip both status branches below, and the receipt verifier in
        # --allow-pending mode reports non-terminal rows as informational —
        # without this gate a framework-side bad live receipt would print
        # PASS on an advisory leg.
        if row.get("status") not in ("completed", "failed"):
            print(
                f"FAIL neuralwatt-opencode-live-probe[{family}]: non-terminal result "
                f"status ({row.get('status')!r})"
            )
            return "fail"
        if row.get("status") == "failed" and failure_class not in FAILURE_CLASSES:
            print(
                f"FAIL neuralwatt-opencode-live-probe[{family}]: failed result missing valid "
                f"failure class ({failure_class!r})"
            )
            return "fail"
        if row.get("status") == "completed" and failure_class:
            print(f"FAIL neuralwatt-opencode-live-probe[{family}]: completed result carried failure class")
            return "fail"

        def receipt_verifies() -> subprocess.CompletedProcess:
            return subprocess.run(
                [
                    "bash",
                    str(VERIFY),
                    "--allow-pending",
                    "--intent",
                    str(intent),
                    "--result",
                    str(result),
                    "--adopter-root",
                    str(adopter),
                ],
                cwd=ROOT,
                capture_output=True,
                text=True,
            )

        if row.get("status") == "failed":
            if advisory:
                # D2-CX-003: verifier-validate the failed advisory receipt
                # BEFORE softening. The verifier tolerates status=failed
                # only on advisory_only dispatches (result-status is a hard
                # failure otherwise) while still enforcing route metadata,
                # endpoint audit, failed-artifact shape, and model lineage —
                # so its rejection here is a framework-side violation and
                # stays fatal; only a failed receipt that itself passes
                # framework validation may soften to a non-gating WARN.
                verify = receipt_verifies()
                if verify.returncode != 0:
                    print(
                        f"FAIL neuralwatt-opencode-live-probe[{family}]: verifier rejected "
                        "failed advisory receipt"
                    )
                    print(verify.stdout[-400:])
                    print(verify.stderr[-400:])
                    return "fail"
                print(
                    f"  WARN neuralwatt-opencode-live-probe[{family}]: advisory leg "
                    f"classified {failure_class} (non-gating)"
                )
                return "advisory-warn"
            # Attested leg: the classified failure is already fatal; the
            # verifier is not consulted here because it hard-fails any
            # non-advisory failed result on result-status alone, which would
            # bury the actionable classification below.
            hint = ""
            if failure_class == "local-cli-error":
                hint = (
                    " — local OpenCode CLI/data-dir fault, not the upstream "
                    "provider (strong Bun/SQLite migration signature)"
                )
            elif failure_class == "sandbox-filesystem-denied":
                # Distinct from local-cli-error: OpenCode was denied opening its
                # OWN log inside this capture's wrapper-owned XDG_DATA_HOME.
                hint = (
                    " — local sandbox-filesystem denial on this capture's own "
                    "opencode.log inside the wrapper-owned XDG runtime root; "
                    "not the upstream provider and not a Bun/SQLite fault"
                )
            print(
                f"FAIL neuralwatt-opencode-live-probe[{family}]: classified "
                f"provider/tool failure {failure_class}{hint}"
            )
            return "fail"
        if s6a_attested:
            live_probe = (row.get("route_attestation_evidence") or {}).get("live_probe")
            if not isinstance(live_probe, dict):
                print(f"FAIL neuralwatt-opencode-live-probe[{family}]: dispatcher did not emit S6a sidecar evidence")
                return "fail"
            sidecar_path = live_probe.get("evidence_artifact_path")
            sidecar_sha = live_probe.get("evidence_artifact_sha256")
            if not isinstance(sidecar_path, str) or not (adopter / sidecar_path).is_file():
                print(f"FAIL neuralwatt-opencode-live-probe[{family}]: S6a sidecar path is missing")
                return "fail"
            if not isinstance(sidecar_sha, str) or not sidecar_sha.startswith("sha256:"):
                print(f"FAIL neuralwatt-opencode-live-probe[{family}]: S6a sidecar hash is missing")
                return "fail"

        verify = receipt_verifies()
        if verify.returncode != 0:
            print(f"FAIL neuralwatt-opencode-live-probe[{family}]: verifier rejected live receipt")
            print(verify.stdout[-400:])
            print(verify.stderr[-400:])
            return "fail"
        promoted = row.get("artifact_source")
        note = " (F38 promoted)" if promoted == "opencode_written_file_promoted" else f" ({promoted})"
        if s6a_attested:
            note += " + S6a sidecar"
        print(f"  PASS neuralwatt-opencode-live-probe[{family}] {model_id}{note}")
    return "pass"


def main() -> int:
    missing = [
        name
        for name in ("NEURALWATT_BASE_URL", "NEURALWATT_API_KEY")
        if not os.environ.get(name)
    ]
    if missing:
        print(
            "SKIP neuralwatt-opencode-live-probe: missing "
            + ", ".join(missing)
            + "; S4/S4a runtime is configured but live Neuralwatt evidence is pending."
        )
        return 0

    if shutil.which("opencode") is None:
        print("FAIL neuralwatt-opencode-live-probe: opencode binary not found on PATH")
        return 1

    families = select_probe_families()
    if families is None:
        return 1

    statuses: dict[str, str] = {}
    for family in families:
        status = run_probe(family, model_id_for(family))
        statuses[family] = status
        if status == "fail":
            return 1

    summary = ", ".join(f"{family}={statuses[family]}" for family in families)
    print(f"PASS neuralwatt-opencode-live-probe ({summary})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
