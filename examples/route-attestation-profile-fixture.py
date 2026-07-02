"""Unit fixture for scripts/_lib/route_attestation.py (engineering-health EH-2).

route_attestation.py owns strict-P3 PROMOTION for third-party routes
(a stored `attested-third-party` tier promotes only when a
framework-owned profile matches the full tuple AND same-capture live
evidence validates). Until now the module had ZERO direct-import
coverage — it was exercised only transitively through route_trust.

Pins codify CURRENT behavior read from source (2026-07-01); board
review with author-family exclusion ratifies them
(docs/trackers/engineering-health.md). The positive case builds a
fully-valid record against the real GLM profile in a temp adopter
root, proving the fail-closed pins are not vacuous.
"""

import copy
import hashlib
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "scripts" / "_lib"))

import route_attestation as ra  # noqa: E402

failures = []


def check(label, cond):
    if cond:
        print(f"  PASS {label}")
    else:
        print(f"  FAIL {label}")
        failures.append(label)


def has_problem(problems, needle):
    return any(needle in p for p in problems)


# --- module constants (framework-owned trust-gate surface) ---
check(
    "PROFILE_FILE points at manifest/route-attestation-profiles.yaml",
    ra.PROFILE_FILE.name == "route-attestation-profiles.yaml"
    and ra.PROFILE_FILE.parent.name == "manifest"
    and ra.PROFILE_FILE.is_file(),
)
check(
    "SHA_RE accepts bare 64-hex",
    bool(ra.SHA_RE.match("a" * 64)),
)
check(
    "SHA_RE accepts sha256:-prefixed 64-hex",
    bool(ra.SHA_RE.match("sha256:" + "0" * 64)),
)
check("SHA_RE rejects 63-hex", not ra.SHA_RE.match("a" * 63))
check("SHA_RE rejects uppercase hex", not ra.SHA_RE.match("A" * 64))
check(
    "REDACTION_MARKERS is the closed four-marker set",
    ra.REDACTION_MARKERS
    == frozenset({"<redacted>", "<redacted:env>", "<redacted:secret>", "<secret-redacted>"}),
)

profiles = ra.profiles_by_id()
glm = profiles.get(ra.PROFILE_ID_NEURALWATT_GLM)
check("the named GLM profile exists", glm is not None)
check("the GLM profile is active", glm is not None and glm.get("status") == "active")
check(
    "the GLM profile allows exactly glm-5.2",
    glm is not None and glm.get("allowed_model_ids") == ["glm-5.2"],
)

# --- degenerate records fail closed ---
ok, problems, profile = ra.validate_attestation_record("not-a-dict")
check("non-dict record fails closed", ok is False and profile is None)

ok, problems, profile = ra.validate_attestation_record({})
check(
    "missing route_attestation_profile_id fails closed",
    ok is False and has_problem(problems, "missing route_attestation_profile_id"),
)

ok, problems, profile = ra.validate_attestation_record(
    {"route_attestation_profile_id": "no-such-profile"}
)
check(
    "unknown profile fails closed",
    ok is False and has_problem(problems, "unknown profile"),
)


# --- a fully-valid record against the real GLM profile (positive path) ---
def sha_hex(data):
    return hashlib.sha256(data).hexdigest()


def build_valid(tmp_root):
    prompt_sha = sha_hex(b"prompt")
    artifact_sha = sha_hex(b"artifact")
    endpoint_hash = "sha256:" + sha_hex(b"endpoint-origin")
    captured_at = "2026-07-01T12:00:00Z"
    sidecar_rel = "review-board/.route-attestation/eh2-fixture.live-probe.yaml"
    sidecar_path = Path(tmp_root) / sidecar_rel
    sidecar_path.parent.mkdir(parents=True, exist_ok=True)
    sidecar_path.write_text(
        "\n".join(
            [
                "producer: dispatch-family-review.sh",
                "status: passed",
                f"profile_id: {ra.PROFILE_ID_NEURALWATT_GLM}",
                "family: glm",
                "model_id: glm-5.2",
                "artifact_source: worker_file",
                f"captured_at: '{captured_at}'",
                f"prompt_sha256: {prompt_sha}",
                f"artifact_sha256: {artifact_sha}",
            ]
        )
        + "\n",
        encoding="utf-8",
    )
    sidecar_sha = "sha256:" + sha_hex(sidecar_path.read_bytes())
    return {
        "_adopter_root": str(tmp_root),
        "route_attestation_profile_id": ra.PROFILE_ID_NEURALWATT_GLM,
        "family": "glm",
        "serving_provider": "neuralwatt",
        "execution_cli": "opencode",
        "wire_protocol": "openai-compatible",
        "evidence_trust_tier": "attested-third-party",
        "endpoint_origin_label": "neuralwatt",
        "opencode_provider_id": "neuralwatt",
        "opencode_model_ref": "neuralwatt/glm-5.2",
        "opencode_base_url_env": "NEURALWATT_BASE_URL",
        "opencode_api_key_env": "NEURALWATT_API_KEY",
        "model_id": "glm-5.2",
        "artifact_source": "worker_file",
        "ended_at": captured_at,
        "prompt_sha256": prompt_sha,
        "artifact_sha256": artifact_sha,
        "endpoint_origin_redacted": True,
        "endpoint_origin_hash": endpoint_hash,
        "command_env_redacted": {
            "NEURALWATT_BASE_URL": "<redacted:env>",
            "NEURALWATT_API_KEY": "<redacted:env>",
        },
        "provider_config_redacted": {
            "provider_id": "neuralwatt",
            "model_ref": "neuralwatt/glm-5.2",
            "options": {
                "baseURL": "<redacted>",
                "baseURL_env": "NEURALWATT_BASE_URL",
                "apiKey": "<redacted:env>",
                "apiKey_env": "NEURALWATT_API_KEY",
            },
        },
        "route_attestation_evidence": {
            "live_probe": {
                "producer": "dispatch-family-review.sh",
                "status": "passed",
                "profile_id": ra.PROFILE_ID_NEURALWATT_GLM,
                "family": "glm",
                "model_id": "glm-5.2",
                "artifact_source": "worker_file",
                "captured_at": captured_at,
                "prompt_sha256": prompt_sha,
                "artifact_sha256": artifact_sha,
                "evidence_artifact_path": sidecar_rel,
                "evidence_artifact_sha256": sidecar_sha,
            }
        },
    }


with tempfile.TemporaryDirectory() as tmp:
    valid = build_valid(tmp)
    ok, problems, profile = ra.validate_attestation_record(valid)
    check(
        "fully-valid GLM record validates ok with zero problems (pins are not vacuous)",
        ok is True and problems == [],
    )

    # --- full-tuple match strictness: every deviation fails closed ---
    r = copy.deepcopy(valid)
    r["family"] = "qwen"
    ok, problems, _ = ra.validate_attestation_record(r)
    check("family mismatch vs profile fails", not ok and has_problem(problems, "family"))

    r = copy.deepcopy(valid)
    r["model_id"] = "glm-4"
    r["opencode_model_ref"] = "neuralwatt/glm-4"
    ok, problems, _ = ra.validate_attestation_record(r)
    check(
        "model outside allowed_model_ids fails",
        not ok and has_problem(problems, "is not allowed by profile"),
    )

    r = copy.deepcopy(valid)
    r["model_id"] = "neuralwatt/glm-5.2"
    ok, problems, _ = ra.validate_attestation_record(r)
    check(
        "provider/model slash laundering in model_id fails",
        not ok and has_problem(problems, "slash laundering"),
    )

    r = copy.deepcopy(valid)
    r["opencode_model_ref"] = "glm-5.2"
    ok, problems, _ = ra.validate_attestation_record(r)
    check(
        "opencode_model_ref without provider/model shape fails",
        not ok and has_problem(problems, "must be provider/model"),
    )

    r = copy.deepcopy(valid)
    r["opencode_model_ref"] = "neuralwatt/glm-5.2"
    r["model_id"] = "glm-5.2"
    r["route_attestation_evidence"]["live_probe"]["model_id"] = "glm-5.1"
    ok, problems, _ = ra.validate_attestation_record(r)
    check(
        "live_probe model binding mismatch fails (same-capture discipline)",
        not ok and has_problem(problems, "does not bind this capture"),
    )

    r = copy.deepcopy(valid)
    del r["endpoint_origin_redacted"]
    ok, problems, _ = ra.validate_attestation_record(r)
    check(
        "missing endpoint-origin audit metadata fails",
        not ok and has_problem(problems, "endpoint origin audit metadata missing"),
    )

    r = copy.deepcopy(valid)
    r["endpoint_origin_hash"] = "sha256:xyz"
    ok, problems, _ = ra.validate_attestation_record(r)
    check(
        "malformed endpoint_origin_hash fails",
        not ok and has_problem(problems, "endpoint_origin_hash"),
    )

    r = copy.deepcopy(valid)
    r["command_env_redacted"] = {"NEURALWATT_BASE_URL": "<redacted:env>"}
    ok, problems, _ = ra.validate_attestation_record(r)
    check(
        "missing required command-env redaction marker fails",
        not ok and has_problem(problems, "command_env_redacted.NEURALWATT_API_KEY"),
    )

    r = copy.deepcopy(valid)
    r["command_env_redacted"]["NEURALWATT_API_KEY"] = "sk-live-actual-secret"
    ok, problems, _ = ra.validate_attestation_record(r)
    check(
        "a NON-redacted env value fails (marker equality, not mere presence)",
        not ok and has_problem(problems, "command_env_redacted.NEURALWATT_API_KEY"),
    )

    r = copy.deepcopy(valid)
    del r["provider_config_redacted"]["options"]
    ok, problems, _ = ra.validate_attestation_record(r)
    check(
        "missing provider_config_redacted.options fails",
        not ok and has_problem(problems, "provider_config_redacted.options is required"),
    )

    r = copy.deepcopy(valid)
    r["artifact_source"] = "orchestrator_paste"
    ok, problems, _ = ra.validate_attestation_record(r)
    check(
        "artifact_source outside the profile allowlist fails",
        not ok and has_problem(problems, "artifact_source"),
    )

    r = copy.deepcopy(valid)
    del r["route_attestation_evidence"]["live_probe"]
    ok, problems, _ = ra.validate_attestation_record(r)
    check(
        "missing live_probe evidence fails",
        not ok and has_problem(problems, "missing route_attestation_evidence.live_probe"),
    )

    r = copy.deepcopy(valid)
    r["route_attestation_evidence"]["live_probe"]["status"] = "failed"
    ok, problems, _ = ra.validate_attestation_record(r)
    check(
        "live_probe.status != passed fails",
        not ok and has_problem(problems, "live_probe.status must be passed"),
    )

    r = copy.deepcopy(valid)
    r["route_attestation_evidence"]["live_probe"]["evidence_artifact_sha256"] = (
        "sha256:" + "0" * 64
    )
    ok, problems, _ = ra.validate_attestation_record(r)
    check(
        "sidecar sha256 mismatch fails (evidence is hash-bound)",
        not ok and has_problem(problems, "sidecar sha256 mismatch"),
    )

    r = copy.deepcopy(valid)
    r["ended_at"] = "2026-07-01T13:00:00Z"
    ok, problems, _ = ra.validate_attestation_record(r)
    check(
        "captured_at not binding the record's ended_at fails (same-capture)",
        not ok and has_problem(problems, "does not bind this capture"),
    )

    r = copy.deepcopy(valid)
    del r["_adopter_root"]
    ok, problems, _ = ra.validate_attestation_record(r)
    check(
        "missing adopter root fails closed (sidecar cannot be validated)",
        not ok and has_problem(problems, "adopter root required"),
    )

    r = copy.deepcopy(valid)
    r["route_attestation_evidence"]["live_probe"]["evidence_artifact_path"] = (
        "../outside/evil.yaml"
    )
    ok, problems, _ = ra.validate_attestation_record(r)
    check(
        "path traversal in the evidence path fails closed",
        not ok and has_problem(problems, "traversal"),
    )

    r = copy.deepcopy(valid)
    r["route_attestation_evidence"]["live_probe"]["evidence_artifact_path"] = (
        "/etc/passwd"
    )
    ok, problems, _ = ra.validate_attestation_record(r)
    check(
        "absolute evidence path fails closed",
        not ok and has_problem(problems, "adopter-root-relative"),
    )

    r = copy.deepcopy(valid)
    r["router_substrate"] = "some-router"
    ok, problems, _ = ra.validate_attestation_record(r)
    check(
        "router_substrate is excluded by the profile (no gateway laundering)",
        not ok and has_problem(problems, "router_substrate is excluded by profile"),
    )

if failures:
    print(f"route-attestation-profile-fixture: FAIL ({len(failures)} assertion(s) failed)")
    sys.exit(1)
print("route-attestation-profile-fixture: PASS")
