#!/usr/bin/env python3
"""Build the v1.8.0 provider-limited fallback fixture set.

This helper writes:
  - artifact .md files (with the right frontmatter)
  - transcript .raw.txt files
  - manifest-*.yaml fixtures
  - receipts-*.yaml fixtures

It computes every sha256 from the actual artifact contents so the
fixtures stay self-consistent. Re-run after editing any artifact
template; commit the resulting files.

Usage: python3 examples/v1_8-fallback-fixtures/_build_fixtures.py
"""

import hashlib
from pathlib import Path

HERE = Path(__file__).resolve().parent
ART = HERE / "artifacts"
TXT = HERE / "transcripts"
BE = HERE / "blockage-evidence"

DELIV = "v18-fallback-happy-fixture"


def write(path: Path, body: str) -> str:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(body)
    return hashlib.sha256(body.encode()).hexdigest()


def artifact_body(phase: str, role: str, family: str, *, fallback: bool = False,
                  operator_judged: bool = False, mechanical_stub: bool = False) -> str:
    flag_lines = []
    if fallback:
        flag_lines.append("provider_limited_fallback: true")
        flag_lines.append("canonical_p3_evidence: false")
    if operator_judged:
        flag_lines.append("operator_judged: true")
        flag_lines.append("canonical_p3_evidence: false")
    if mechanical_stub:
        flag_lines.append("mechanical_stub: true")
        flag_lines.append("canonical_p3_evidence: false")
    flags = ("\n" + "\n".join(flag_lines)) if flag_lines else ""
    banner = ""
    if fallback or operator_judged or mechanical_stub:
        kind = "provider-limited fallback" if fallback else "operator-judged" if operator_judged else "mechanical stub"
        banner = (
            f"\n> ⚠️ Provider-limited fallback artifact ({kind}).\n"
            f"> strict_p3_gap: codex CLI harness-blocked; FW-DEFICIENCY-001.\n"
            f"> fallback_authorization_ref: synthetic fixture authorization.\n"
            f"> This artifact does NOT certify strict-P3.\n"
        )
    role_label = role.capitalize()
    return (
        f"---\n"
        f"id: {DELIV}-{phase}-{family}-{role}\n"
        f"deliverable_id: {DELIV}\n"
        f"phase: {phase}\n"
        f"role: {role}\n"
        f"family: {family}\n"
        f"status: completed\n"
        f"evidence_labels_used: [direct-run]{flags}\n"
        f"---\n"
        f"{banner}\n"
        f"# {role_label} review — {DELIV} {phase} ({family})\n\n"
        f"## Summary\n"
        f"Approve. Self-contained fixture artifact for v1.8.0 fallback verifier.\n\n"
        f"## Findings\n"
        f"- Field shape correct.\n"
        f"- Hash binding pre-computed.\n\n"
        f"## Verdict\n"
        f"approve\n"
    )


def transcript_body(phase: str, role: str, family: str) -> str:
    return (
        f"# raw transcript fixture — {DELIV}-{phase}-{family}-{role}\n"
        f"completed: 1 dispatch\n"
    )


def receipt(phase, role, family, provider, art_path, art_sha, txt_path, txt_sha,
            *, strict=True, fallback=False, oj=False, ms=False,
            disclosure=None, schema_v=1):
    r = {
        "run_id": f"{DELIV}-{phase}-{family}-{role}",
        "deliverable_id": DELIV,
        "phase": phase,
        "role": role,
        "family": family,
        "provider": provider,
        "template_id": "fixture-template",
        "template_version": "1.0.0",
        "prompt_sha256": hashlib.sha256(f"{phase}-{family}-{role}-prompt".encode()).hexdigest(),
        "input_artifact_sha256": hashlib.sha256(f"{phase}-input".encode()).hexdigest(),
        "output_artifact_path": art_path,
        "output_artifact_sha256": art_sha,
        "transcript_or_log_path": txt_path,
        "started_at": "2026-05-21T00:00:00Z",
        "ended_at": "2026-05-21T00:00:30Z",
        "exit_code": 0,
        "strict_p3_candidate": strict,
        "provider_limited_fallback": fallback,
        "dispatch_intent_path": "fixture-dispatch-intent.yaml",
        "dispatch_result_path": "fixture-dispatch-result.yaml",
    }
    if schema_v >= 2:
        if oj:
            r["operator_judged"] = True
        if ms:
            r["mechanical_stub"] = True
        if disclosure is not None:
            r["fallback_disclosure"] = disclosure
    return r


def write_inventory(path: Path, schema_version: int, receipts: list):
    import yaml
    inv = {
        "schema_version": schema_version,
        "deliverable_id": DELIV,
        "receipts": receipts,
    }
    path.write_text(yaml.safe_dump(inv, sort_keys=False))


def write_dispatch_files(receipts: list):
    """Emit fixture-dispatch-intent.yaml + fixture-dispatch-result.yaml
    so verify-lifecycle.sh entry binding finds matching entries for
    each canonical receipt. Non-canonical receipts skip entry binding
    so they don't need entries; we still include them for symmetry.
    """
    import yaml
    intents = []
    results = []
    for r in receipts:
        if not isinstance(r, dict):
            continue
        # dispatch_id strips the trailing -<role> from run_id.
        run_id = r["run_id"]
        role = r["role"]
        dispatch_id = run_id[: -(len(role) + 1)] if run_id.endswith("-" + role) else run_id
        intent_entry = {
            "dispatch_id": dispatch_id,
            "family": r["family"],
            "role": role,
            "phase": r["phase"],
            "deliverable_id": DELIV,
        }
        intents.append(intent_entry)
        result_entry = dict(intent_entry, **{
            "status": "completed",
            "exit_code": 0,
            "prompt_sha256": r["prompt_sha256"],
            "artifact_path": r["output_artifact_path"],
            "artifact_sha256": r["output_artifact_sha256"],
            "started_at": r["started_at"],
            "ended_at": r["ended_at"],
            "evidence_cap": "direct-run",
            "execution_provider": r["provider"],
            "execution_cli": r["family"],
            "raw_output_path": r["transcript_or_log_path"],
        })
        results.append(result_entry)
    (HERE / "fixture-dispatch-intent.yaml").write_text(
        yaml.safe_dump({"intents": intents}, sort_keys=False)
    )
    (HERE / "fixture-dispatch-result.yaml").write_text(
        yaml.safe_dump({"results": results}, sort_keys=False)
    )


def write_manifest(path: Path, body: str):
    path.write_text(body)


def build():
    ART.mkdir(parents=True, exist_ok=True)
    TXT.mkdir(parents=True, exist_ok=True)
    BE.mkdir(parents=True, exist_ok=True)

    # ----- Artifacts (built once, reused across fixtures) -----
    # Canonical strict-P3 receipts.
    artifacts = {}
    artifacts["B.1-claude-sonnet-peer"] = (False, False, False)
    artifacts["B.1-gemini-alignment"] = (False, False, False)
    artifacts["D.2-claude-sonnet-peer"] = (False, False, False)
    artifacts["D.2-gemini-alignment"] = (False, False, False)
    # Fallback coverage of blocked codex slots.
    artifacts["B.1-claude-sonnet-adversarial"] = (True, False, False)
    artifacts["D.2-claude-sonnet-adversarial"] = (True, False, False)
    artifacts["D.5-claude-sonnet-verifier"] = (True, False, False)
    # Operator-judged variant for the operator-judged fixture.
    # Note: artifact slugs encode (phase, family, role); the family of
    # these covering artifacts is claude-sonnet (same-provider variant
    # of the author claude-opus, allowed under v1.5.x doctrine). We
    # use a slug suffix to disambiguate filenames from the canonical
    # claude-sonnet fallback artifact.
    artifacts["D.5-claude-sonnet-verifier__operator"] = (False, True, False)
    # Mechanical stub variant for the mechanical-stub fixture.
    artifacts["D.5-claude-sonnet-verifier__stub"] = (False, False, True)

    hashes = {}
    txt_hashes = {}
    for slug, (fb, oj, ms) in artifacts.items():
        # Slug shape: <phase>-<family>-<role>[__<suffix>] where
        # <family> may itself contain hyphens (claude-sonnet). The
        # optional __<suffix> distinguishes operator/stub variants
        # without changing the canonical frontmatter family.
        canonical_slug = slug.split("__", 1)[0]
        parts = canonical_slug.split("-")
        phase = parts[0]
        role = parts[-1]
        family = "-".join(parts[1:-1])
        art = ART / f"{DELIV}-{slug}.md"
        txt = TXT / f"{DELIV}-{slug}.raw.txt"
        h = write(art, artifact_body(phase, role, family, fallback=fb, operator_judged=oj, mechanical_stub=ms))
        th = write(txt, transcript_body(phase, role, family))
        hashes[slug] = h
        txt_hashes[slug] = th

    # ----- Blockage evidence hashes -----
    codex_be_path = "blockage-evidence/codex-exec-blocked.txt"
    codex_be_sha = hashlib.sha256((BE / "codex-exec-blocked.txt").read_bytes()).hexdigest()
    gemini_be_path = "blockage-evidence/gemini-429-capacity.txt"
    gemini_be_sha = hashlib.sha256((BE / "gemini-429-capacity.txt").read_bytes()).hexdigest()

    # ----- Build the passing manifest + receipts -----
    def r(slug, role, family, provider, **kw):
        return receipt(
            slug.split("-")[0], role, family, provider,
            f"artifacts/{DELIV}-{slug}.md", hashes[slug],
            f"transcripts/{DELIV}-{slug}.raw.txt", txt_hashes[slug],
            schema_v=2, **kw,
        )

    disclosure_codex = {
        "blocked_family_ref": "codex",
        "blocked_evidence_path": codex_be_path,
        "blocked_evidence_sha256": codex_be_sha,
        "fallback_route": "claude-sonnet (same-provider; warning-only under v1.5.x doctrine)",
        "re_adjudication_ref": "ra-codex-B1-adversarial",
    }
    disclosure_codex_D2 = dict(disclosure_codex, re_adjudication_ref="ra-codex-D2-adversarial")
    disclosure_codex_D5 = dict(disclosure_codex, re_adjudication_ref="ra-codex-D5-verifier")
    disclosure_op = dict(disclosure_codex_D5, operator_identity="maintainer:jonathanoh", judgment_scope="D.5 verifier judgment under codex block")

    happy_receipts = [
        r("B.1-claude-sonnet-peer", "peer", "claude-sonnet", "claude"),
        r("B.1-gemini-alignment", "alignment", "gemini", "gemini"),
        r("B.1-claude-sonnet-adversarial", "adversarial", "claude-sonnet", "claude",
          strict=False, fallback=True, disclosure=disclosure_codex),
        r("D.2-claude-sonnet-peer", "peer", "claude-sonnet", "claude"),
        r("D.2-gemini-alignment", "alignment", "gemini", "gemini"),
        r("D.2-claude-sonnet-adversarial", "adversarial", "claude-sonnet", "claude",
          strict=False, fallback=True, disclosure=disclosure_codex_D2),
        r("D.5-claude-sonnet-verifier", "verifier", "claude-sonnet", "claude",
          strict=False, fallback=True, disclosure=disclosure_codex_D5),
    ]
    write_inventory(HERE / "receipts-v18-valid-fallback.yaml", 2, happy_receipts)
    # Emit a single shared dispatch-intent + dispatch-result derived
    # from the union of all receipts across the fixture set. Each
    # canonical receipt finds its matching entry; non-canonical
    # receipts (fallback / operator-judged / mechanical-stub) skip
    # entry binding via the existing v1.7.x branch in verify-lifecycle.sh.
    all_receipts = list(happy_receipts)

    # Manifest body (concise YAML — uses the canonical v1.8.0 fields).
    valid_manifest = f"""# v1.8.0 provider-limited fallback — passing fixture.
#
# - codex (B.1/D.2 adversarial, D.5 verifier) declared blocked with
#   hash-bound evidence.
# - claude-sonnet fallback receipts cover the blocked slots.
# - re_adjudication_queue[] carries three judgment-bearing items.
# - --mode provider-limited-fallback → 0
# - --mode strict-p3 → 1 (not certified)

manifest_version: "1.8.0"
id: {DELIV}
slug: {DELIV}

summary: "v1.8.0 fallback fixture: codex blocked; claude-sonnet fallback covers B.1/D.2 adversarial and D.5 verifier; re-adjudication queue populated."
owners: ["Jonathan Oh"]

scope:
  allowed_paths:
    - manifest/{DELIV}.yaml
    - examples/v1_8-fallback-fixtures/
  forbidden_paths: []
  forbidden_symbols: []
  cardinality_assertions: []

artifacts:
  spec: examples/v1_8-fallback-fixtures/manifest-v18-valid-fallback.yaml

lifecycle_receipt_inventory_path: receipts-v18-valid-fallback.yaml

model_assignments:
  - phase: A
    assignments:
      claude-opus: spec-author
  - phase: B.1
    assignments:
      claude-sonnet: peer
      gemini: alignment
      codex: adversarial
  - phase: D.2
    assignments:
      claude-sonnet: peer
      gemini: alignment
      codex: adversarial
  - phase: D.5
    assignments:
      codex: verifier

watch_item: "provider-limited fallback labeling must never be claimed as strict P3."

gate_prerequisites: []
tracker: {{ path: "docs/trackers/{DELIV}.md", columns: [phase, owner, status] }}
branch_map: {{ default: main }}

fallback_evidence_mode: provider_limited_fallback

harness_blocked_families:
  - family: codex
    provider: openai
    affected_phases: [B.1, D.2, D.5]
    affected_role: adversarial
    blockage_category: harness_blocked
    blockage_evidence_path: {codex_be_path}
    blockage_evidence_sha256: {codex_be_sha}
    first_observed: "2026-05-21T00:00:00Z"
    retry_policy: "three retries with 30s/2m/5m backoff; harness refuses each time"
    fallback_route: "claude-sonnet (same-provider; warning-only)"
    re_adjudication_owner: "Jonathan Oh"

provider_limited_review_exception:
  scope: "B.1/D.2 adversarial role and D.5 verifier role"
  strict_p3_roles_unsatisfied: [adversarial, verifier]
  fallback_roles_used: [adversarial, verifier]
  evidence_type: framework_fallback_evidence
  strict_p3_certified: false
  authorization_ref: "synthetic fixture authorization: not real authorization"
  caveat_text: "Strict P3 is not certified for this fixture; provider-limited fallback is warning-only and cannot be marketed as strict closure."

re_adjudication_queue:
  - id: ra-codex-B1-adversarial
    artifact_under_judgment: artifacts/{DELIV}-B.1-claude-sonnet-adversarial.md
    blocked_family_ref: codex
    reason: "Same-provider adversarial coverage for codex B.1 slot under FW-DEFICIENCY-001; rerun when codex CLI access is restored."
    rerun_trigger: "codex CLI access restored"
    owner: "Jonathan Oh"
    priority: normal
    expected_rerun_command: "bash scripts/dispatch-family-review.sh --family codex --role adversarial --phase B.1 --append-receipt receipts-v18-valid-fallback.yaml"
    status: pending
  - id: ra-codex-D2-adversarial
    artifact_under_judgment: artifacts/{DELIV}-D.2-claude-sonnet-adversarial.md
    blocked_family_ref: codex
    reason: "Same-provider adversarial coverage for codex D.2 slot."
    rerun_trigger: "codex CLI access restored"
    owner: "Jonathan Oh"
    priority: normal
    status: pending
  - id: ra-codex-D5-verifier
    artifact_under_judgment: artifacts/{DELIV}-D.5-claude-sonnet-verifier.md
    blocked_family_ref: codex
    reason: "Fallback verifier judgment for the codex D.5 slot."
    rerun_trigger: "codex CLI access restored"
    owner: "Jonathan Oh"
    priority: high
    status: pending
"""
    write_manifest(HERE / "manifest-v18-valid-fallback.yaml", valid_manifest)

    # ----- Derivative failure fixtures -----
    # 1. missing-blockage-evidence: drop the harness_blocked_families entry
    missing_blockage = valid_manifest.replace(
        f"""harness_blocked_families:
  - family: codex
    provider: openai
    affected_phases: [B.1, D.2, D.5]
    affected_role: adversarial
    blockage_category: harness_blocked
    blockage_evidence_path: {codex_be_path}
    blockage_evidence_sha256: {codex_be_sha}
    first_observed: \"2026-05-21T00:00:00Z\"
    retry_policy: \"three retries with 30s/2m/5m backoff; harness refuses each time\"
    fallback_route: \"claude-sonnet (same-provider; warning-only)\"
    re_adjudication_owner: \"Jonathan Oh\"""",
        # Replace with a blockage entry whose evidence path does NOT exist
        f"""harness_blocked_families:
  - family: codex
    provider: openai
    affected_phases: [B.1, D.2, D.5]
    affected_role: adversarial
    blockage_category: harness_blocked
    blockage_evidence_path: blockage-evidence/does-not-exist.txt
    blockage_evidence_sha256: {codex_be_sha}
    first_observed: \"2026-05-21T00:00:00Z\"
    re_adjudication_owner: \"Jonathan Oh\""""
    )
    missing_blockage = missing_blockage.replace(
        "lifecycle_receipt_inventory_path: receipts-v18-valid-fallback.yaml",
        "lifecycle_receipt_inventory_path: receipts-v18-missing-blockage-evidence.yaml",
    )
    write_manifest(HERE / "manifest-v18-missing-blockage-evidence.yaml", missing_blockage)
    write_inventory(HERE / "receipts-v18-missing-blockage-evidence.yaml", 2, happy_receipts)

    # 2. missing-re-adj: drop the queue items but keep operator_judged receipt
    op_judged_receipts = list(happy_receipts)
    # Replace D.5 verifier with operator_judged instead of provider_limited_fallback
    op_judged_receipts[-1] = r("D.5-claude-sonnet-verifier__operator", "verifier", "claude-sonnet", "claude",
        strict=False, fallback=False, oj=True, disclosure={
            "blocked_family_ref": "codex",
            "blocked_evidence_path": codex_be_path,
            "blocked_evidence_sha256": codex_be_sha,
            "operator_identity": "maintainer:jonathanoh",
            "judgment_scope": "D.5 verifier judgment",
            # NO re_adjudication_ref — should trip re-adjudication-missing
        })
    missing_re_adj_manifest = valid_manifest.replace(
        "re_adjudication_queue:\n",
        "re_adjudication_queue_DROPPED:\n  # missing-re-adj: queue intentionally empty\n# original:\n"
    ).replace(
        "lifecycle_receipt_inventory_path: receipts-v18-valid-fallback.yaml",
        "lifecycle_receipt_inventory_path: receipts-v18-missing-re-adj.yaml",
    )
    write_manifest(HERE / "manifest-v18-missing-re-adj.yaml", missing_re_adj_manifest)
    write_inventory(HERE / "receipts-v18-missing-re-adj.yaml", 2, op_judged_receipts)

    # 3. operator-judged clean: D.5 verifier is operator_judged with full disclosure + queue
    op_clean_receipts = list(happy_receipts)
    op_clean_receipts[-1] = r("D.5-claude-sonnet-verifier__operator", "verifier", "claude-sonnet", "claude",
        strict=False, fallback=False, oj=True, disclosure={
            "blocked_family_ref": "codex",
            "blocked_evidence_path": codex_be_path,
            "blocked_evidence_sha256": codex_be_sha,
            "operator_identity": "maintainer:jonathanoh",
            "judgment_scope": "D.5 verifier judgment under codex block",
            "re_adjudication_ref": "ra-codex-D5-verifier",
        })
    write_manifest(
        HERE / "manifest-v18-operator-judged-clean.yaml",
        valid_manifest.replace(
            "lifecycle_receipt_inventory_path: receipts-v18-valid-fallback.yaml",
            "lifecycle_receipt_inventory_path: receipts-v18-operator-judged-clean.yaml",
        ),
    )
    write_inventory(HERE / "receipts-v18-operator-judged-clean.yaml", 2, op_clean_receipts)

    # 4. operator-judged missing disclosure: drop operator_identity / judgment_scope
    op_missing_receipts = list(happy_receipts)
    op_missing_receipts[-1] = r("D.5-claude-sonnet-verifier__operator", "verifier", "claude-sonnet", "claude",
        strict=False, fallback=False, oj=True, disclosure={
            "blocked_family_ref": "codex",
            "blocked_evidence_path": codex_be_path,
            "blocked_evidence_sha256": codex_be_sha,
            # NO operator_identity, NO judgment_scope
            "re_adjudication_ref": "ra-codex-D5-verifier",
        })
    write_manifest(
        HERE / "manifest-v18-operator-judged-missing-disclosure.yaml",
        valid_manifest.replace(
            "lifecycle_receipt_inventory_path: receipts-v18-valid-fallback.yaml",
            "lifecycle_receipt_inventory_path: receipts-v18-operator-judged-missing-disclosure.yaml",
        ),
    )
    write_inventory(HERE / "receipts-v18-operator-judged-missing-disclosure.yaml", 2, op_missing_receipts)

    # 5. mechanical-stub-only: D.5 verifier is mechanical_stub with NO substantive companion
    stub_receipts = list(happy_receipts)
    stub_receipts[-1] = r("D.5-claude-sonnet-verifier__stub", "verifier", "claude-sonnet", "claude",
        strict=False, fallback=False, ms=True, disclosure={
            "blocked_family_ref": "codex",
            "blocked_evidence_path": codex_be_path,
            "blocked_evidence_sha256": codex_be_sha,
            "re_adjudication_ref": "ra-codex-D5-verifier",
        })
    write_manifest(
        HERE / "manifest-v18-mechanical-stub-only.yaml",
        valid_manifest.replace(
            "lifecycle_receipt_inventory_path: receipts-v18-valid-fallback.yaml",
            "lifecycle_receipt_inventory_path: receipts-v18-mechanical-stub-only.yaml",
        ),
    )
    write_inventory(HERE / "receipts-v18-mechanical-stub-only.yaml", 2, stub_receipts)

    # 6. blocked-family-unknown-ref: receipt cites a family not in harness_blocked_families
    unknown_ref_receipts = list(happy_receipts)
    # Tweak: change blocked_family_ref to an unknown family
    unknown_ref_receipts[-1] = r("D.5-claude-sonnet-verifier", "verifier", "claude-sonnet", "claude",
        strict=False, fallback=True, disclosure={
            "blocked_family_ref": "unknown-family-xyz",  # unknown!
            "blocked_evidence_path": codex_be_path,
            "blocked_evidence_sha256": codex_be_sha,
            "re_adjudication_ref": "ra-codex-D5-verifier",
        })
    write_manifest(
        HERE / "manifest-v18-blocked-family-unknown-ref.yaml",
        valid_manifest.replace(
            "lifecycle_receipt_inventory_path: receipts-v18-valid-fallback.yaml",
            "lifecycle_receipt_inventory_path: receipts-v18-blocked-family-unknown-ref.yaml",
        ),
    )
    write_inventory(HERE / "receipts-v18-blocked-family-unknown-ref.yaml", 2, unknown_ref_receipts)

    # 7. wrong-family-discharge: every covering receipt's
    # blocked_family_ref points at gemini, but the manifest blocks
    # codex. The verifier MUST refuse to discharge the missing codex
    # slots with gemini-tagged coverage (P1.1 soundness fix, adopter
    # review 2026-05-21).
    wrong_family_receipts = list(happy_receipts)
    wrong_disclosure = dict(disclosure_codex, blocked_family_ref="gemini")
    wrong_disclosure_D2 = dict(disclosure_codex_D2, blocked_family_ref="gemini")
    wrong_disclosure_D5 = dict(disclosure_codex_D5, blocked_family_ref="gemini")
    wrong_family_receipts[2] = r("B.1-claude-sonnet-adversarial", "adversarial", "claude-sonnet", "claude",
        strict=False, fallback=True, disclosure=wrong_disclosure)
    wrong_family_receipts[5] = r("D.2-claude-sonnet-adversarial", "adversarial", "claude-sonnet", "claude",
        strict=False, fallback=True, disclosure=wrong_disclosure_D2)
    wrong_family_receipts[6] = r("D.5-claude-sonnet-verifier", "verifier", "claude-sonnet", "claude",
        strict=False, fallback=True, disclosure=wrong_disclosure_D5)
    # Manifest must also declare gemini as a known blocked entity, otherwise
    # the failure is "fallback-disclosure-unknown-family" instead of
    # "fallback-disclosure-family-mismatch".
    wrong_family_manifest = valid_manifest.replace(
        "harness_blocked_families:\n  - family: codex\n",
        "harness_blocked_families:\n"
        f"  - family: gemini\n"
        f"    provider: google\n"
        f"    affected_phases: [D.5]\n"
        f"    blockage_category: capacity_exhausted\n"
        f"    blockage_evidence_path: blockage-evidence/gemini-429-capacity.txt\n"
        f"    blockage_evidence_sha256: {gemini_be_sha}\n"
        f"    first_observed: \"2026-05-21T00:00:00Z\"\n"
        f"    re_adjudication_owner: \"Jonathan Oh\"\n"
        f"  - family: codex\n"
    ).replace(
        "lifecycle_receipt_inventory_path: receipts-v18-valid-fallback.yaml",
        "lifecycle_receipt_inventory_path: receipts-v18-wrong-family-discharge.yaml",
    )
    write_manifest(HERE / "manifest-v18-wrong-family-discharge.yaml", wrong_family_manifest)
    write_inventory(HERE / "receipts-v18-wrong-family-discharge.yaml", 2, wrong_family_receipts)

    # 8. provider-blockage-bad-sha: harness_blocked_providers[] entry
    # with a quoted 64-char-hex sha256 that does NOT match the file.
    # P1.2 + round-2-P1 soundness fixes. The digest is quoted as a
    # string so YAML does NOT parse it as an int (which would trip
    # the YAML-int-bypass diagnostic instead of the hash-mismatch
    # path this fixture is meant to exercise). The companion fixture
    # `manifest-v18-yaml-int-sha-bypass.yaml` exercises that
    # diagnostic separately.
    provider_bad_sha_manifest = valid_manifest.replace(
        "harness_blocked_families:\n",
        # Replace harness_blocked_families with harness_blocked_providers
        f"harness_blocked_providers:\n"
        f"  - provider: openai\n"
        f"    affected_families: [codex]\n"
        f"    affected_phases: [B.1, D.2, D.5]\n"
        f"    blockage_category: harness_blocked\n"
        f"    blockage_evidence_path: {codex_be_path}\n"
        f"    blockage_evidence_sha256: \"deadbeefdeadbeefdeadbeefdeadbeefdeadbeefdeadbeefdeadbeefdeadbeef\"\n"
        f"    first_observed: \"2026-05-21T00:00:00Z\"\n"
        f"    re_adjudication_owner: \"Jonathan Oh\"\n"
        "harness_blocked_families_unused:\n",
    ).replace(
        "lifecycle_receipt_inventory_path: receipts-v18-valid-fallback.yaml",
        "lifecycle_receipt_inventory_path: receipts-v18-provider-blockage-bad-sha.yaml",
    )
    write_manifest(HERE / "manifest-v18-provider-blockage-bad-sha.yaml", provider_bad_sha_manifest)
    write_inventory(HERE / "receipts-v18-provider-blockage-bad-sha.yaml", 2, happy_receipts)

    # 9. yaml-int-sha-bypass: harness_blocked_families[] entry with
    # an UNQUOTED 64-zero "hex" that YAML parses as int 0. Before the
    # 2026-05-21 round-2 fix, `(value or "")` short-circuited to ""
    # and validation was silently skipped. After the fix,
    # validate_declared_sha rejects non-string SHA values with a
    # precise diagnostic. This fixture pins the bypass closed.
    yaml_int_bypass_manifest = valid_manifest.replace(
        f"    blockage_evidence_sha256: {codex_be_sha}",
        # Unquoted all-numeric → YAML parses as int (0). Must fail
        # with the new "got int=0" diagnostic.
        f"    blockage_evidence_sha256: 0000000000000000000000000000000000000000000000000000000000000000",
    ).replace(
        "lifecycle_receipt_inventory_path: receipts-v18-valid-fallback.yaml",
        "lifecycle_receipt_inventory_path: receipts-v18-yaml-int-sha-bypass.yaml",
    )
    write_manifest(HERE / "manifest-v18-yaml-int-sha-bypass.yaml", yaml_int_bypass_manifest)
    write_inventory(HERE / "receipts-v18-yaml-int-sha-bypass.yaml", 2, happy_receipts)

    # 10. provider-scoped-happy: documented `provider: openai` +
    # `affected_families: [codex]` shape (no family-scoped entry).
    # Pins the round-2 P1 fix: provider equivalence + affected_families
    # discharge lookup. Before the fix, discharge looked up
    # provider_of("codex") = "codex" and missed the openai entry.
    provider_happy_manifest = valid_manifest.replace(
        f"""harness_blocked_families:
  - family: codex
    provider: openai
    affected_phases: [B.1, D.2, D.5]
    affected_role: adversarial
    blockage_category: harness_blocked
    blockage_evidence_path: {codex_be_path}
    blockage_evidence_sha256: {codex_be_sha}
    first_observed: \"2026-05-21T00:00:00Z\"
    retry_policy: \"three retries with 30s/2m/5m backoff; harness refuses each time\"
    fallback_route: \"claude-sonnet (same-provider; warning-only)\"
    re_adjudication_owner: \"Jonathan Oh\"""",
        f"""harness_blocked_providers:
  - provider: openai
    affected_families: [codex]
    affected_phases: [B.1, D.2, D.5]
    blockage_category: harness_blocked
    blockage_evidence_path: {codex_be_path}
    blockage_evidence_sha256: {codex_be_sha}
    first_observed: \"2026-05-21T00:00:00Z\"
    re_adjudication_owner: \"Jonathan Oh\""""
    ).replace(
        "lifecycle_receipt_inventory_path: receipts-v18-valid-fallback.yaml",
        "lifecycle_receipt_inventory_path: receipts-v18-provider-scoped-happy.yaml",
    )
    write_manifest(HERE / "manifest-v18-provider-scoped-happy.yaml", provider_happy_manifest)
    write_inventory(HERE / "receipts-v18-provider-scoped-happy.yaml", 2, happy_receipts)

    # 11. provider-ref-discharge: same provider-scoped shape as #10,
    # but the receipts' fallback_disclosure.blocked_family_ref names
    # the provider entry's key ("openai") rather than the affected
    # family ("codex"). The covering-receipt family-ref filter must
    # treat "openai" as a valid ref for a missing codex slot —
    # mirrors the broadened blockage lookup. Round-3 regression
    # fixture, adopter review 2026-05-21.
    disclosure_codex_provref = dict(disclosure_codex, blocked_family_ref="openai")
    disclosure_codex_D2_provref = dict(disclosure_codex_D2, blocked_family_ref="openai")
    disclosure_codex_D5_provref = dict(disclosure_codex_D5, blocked_family_ref="openai")
    provref_receipts = list(happy_receipts)
    provref_receipts[2] = r("B.1-claude-sonnet-adversarial", "adversarial", "claude-sonnet", "claude",
        strict=False, fallback=True, disclosure=disclosure_codex_provref)
    provref_receipts[5] = r("D.2-claude-sonnet-adversarial", "adversarial", "claude-sonnet", "claude",
        strict=False, fallback=True, disclosure=disclosure_codex_D2_provref)
    provref_receipts[6] = r("D.5-claude-sonnet-verifier", "verifier", "claude-sonnet", "claude",
        strict=False, fallback=True, disclosure=disclosure_codex_D5_provref)
    provref_manifest = provider_happy_manifest.replace(
        "lifecycle_receipt_inventory_path: receipts-v18-provider-scoped-happy.yaml",
        "lifecycle_receipt_inventory_path: receipts-v18-provider-ref-discharge.yaml",
    )
    write_manifest(HERE / "manifest-v18-provider-ref-discharge.yaml", provref_manifest)
    write_inventory(HERE / "receipts-v18-provider-ref-discharge.yaml", 2, provref_receipts)

    # 12. cross-pollination: malformed harness_blocked_providers[]
    # entry lists `affected_families: [codex, gemini]` under
    # `provider: openai`. The verifier MUST reject the manifest with
    # a clear "doesn't resolve to declared provider" diagnostic,
    # AND a receipt with `blocked_family_ref: gemini` MUST NOT
    # discharge a missing codex slot even if the manifest check is
    # bypassed. Round-4 regression fixture, adopter review 2026-05-21.
    cross_poll_manifest = valid_manifest.replace(
        f"""harness_blocked_families:
  - family: codex
    provider: openai
    affected_phases: [B.1, D.2, D.5]
    affected_role: adversarial
    blockage_category: harness_blocked
    blockage_evidence_path: {codex_be_path}
    blockage_evidence_sha256: {codex_be_sha}
    first_observed: \"2026-05-21T00:00:00Z\"
    retry_policy: \"three retries with 30s/2m/5m backoff; harness refuses each time\"
    fallback_route: \"claude-sonnet (same-provider; warning-only)\"
    re_adjudication_owner: \"Jonathan Oh\"""",
        # Malformed entry: gemini is google, NOT openai. The
        # manifest-validation block above must reject this.
        f"""harness_blocked_providers:
  - provider: openai
    affected_families: [codex, gemini]
    affected_phases: [B.1, D.2, D.5]
    blockage_category: harness_blocked
    blockage_evidence_path: {codex_be_path}
    blockage_evidence_sha256: {codex_be_sha}
    first_observed: \"2026-05-21T00:00:00Z\"
    re_adjudication_owner: \"Jonathan Oh\""""
    ).replace(
        "lifecycle_receipt_inventory_path: receipts-v18-valid-fallback.yaml",
        "lifecycle_receipt_inventory_path: receipts-v18-cross-pollination.yaml",
    )
    # Receipts cite blocked_family_ref: gemini (the malformed sibling)
    # for what should be codex slots. Even if the manifest check is
    # bypassed somehow, the verifier's defense-in-depth filter must
    # refuse to discharge codex slots via gemini-tagged refs.
    cross_poll_receipts = list(happy_receipts)
    cp_disclosure_B1 = dict(disclosure_codex, blocked_family_ref="gemini")
    cp_disclosure_D2 = dict(disclosure_codex_D2, blocked_family_ref="gemini")
    cp_disclosure_D5 = dict(disclosure_codex_D5, blocked_family_ref="gemini")
    cross_poll_receipts[2] = r("B.1-claude-sonnet-adversarial", "adversarial", "claude-sonnet", "claude",
        strict=False, fallback=True, disclosure=cp_disclosure_B1)
    cross_poll_receipts[5] = r("D.2-claude-sonnet-adversarial", "adversarial", "claude-sonnet", "claude",
        strict=False, fallback=True, disclosure=cp_disclosure_D2)
    cross_poll_receipts[6] = r("D.5-claude-sonnet-verifier", "verifier", "claude-sonnet", "claude",
        strict=False, fallback=True, disclosure=cp_disclosure_D5)
    write_manifest(HERE / "manifest-v18-cross-pollination.yaml", cross_poll_manifest)
    write_inventory(HERE / "receipts-v18-cross-pollination.yaml", 2, cross_poll_receipts)

    # All fallback / operator-judged / stub receipts get added to the
    # shared dispatch bundle too. Non-canonical receipts skip entry
    # binding, but we still include them so the dispatch bundle is
    # symmetric and the fixture is self-documenting.
    for receipts in (op_judged_receipts, op_clean_receipts, op_missing_receipts, stub_receipts, unknown_ref_receipts):
        for r in receipts:
            if r not in all_receipts:
                all_receipts.append(r)
    write_dispatch_files(all_receipts)

    print(f"v1.8.0 fixtures built under {HERE}")
    print(f"codex blockage sha256: {codex_be_sha}")
    print(f"gemini blockage sha256: {gemini_be_sha}")


if __name__ == "__main__":
    build()
