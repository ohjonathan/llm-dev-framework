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
                  operator_judged: bool = False, mechanical_stub: bool = False,
                  deliverable_id: str = DELIV) -> str:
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
        f"id: {deliverable_id}-{phase}-{family}-{role}\n"
        f"deliverable_id: {deliverable_id}\n"
        f"phase: {phase}\n"
        f"role: {role}\n"
        f"family: {family}\n"
        f"status: completed\n"
        f"evidence_labels_used: [direct-run]{flags}\n"
        f"---\n"
        f"{banner}\n"
        f"# {role_label} review — {deliverable_id} {phase} ({family})\n\n"
        f"## Summary\n"
        f"Approve. Self-contained fixture artifact for v1.8.0 fallback verifier.\n\n"
        f"## Findings\n"
        f"- Field shape correct.\n"
        f"- Hash binding pre-computed.\n\n"
        f"## Verdict\n"
        f"approve\n"
    )


def transcript_body(phase: str, role: str, family: str, *, deliverable_id: str = DELIV) -> str:
    return (
        f"# raw transcript fixture — {deliverable_id}-{phase}-{family}-{role}\n"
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


def write_inventory(path: Path, schema_version: int, receipts: list, *, deliverable_id: str = DELIV):
    import yaml
    inv = {
        "schema_version": schema_version,
        "deliverable_id": deliverable_id,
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

    # ----- v1.9.1 (Issue #28) fixtures -----
    # These fixtures exercise the new in-process fallback provenance
    # check in verify-lifecycle.sh. Unlike the v1.8 fixture above
    # (which conflates the lifecycle inventory dispatch_result schema
    # with the wrapper dispatch-result schema), each v1.9.1 fixture
    # emits its own per-receipt dispatch-intent / dispatch-result YAML
    # pair so the new code path is actually exercised end-to-end.
    #
    # Every v1.9.1 fixture is all-fallback (no strict_p3_candidate
    # receipts) so it does NOT trigger verify-family-dispatch.sh at
    # all. The strict CLI verifier remains the strict-P3 attestation
    # surface; fallback fixtures exercise only the new routing branch.

    V191_DELIV = "v191-issue-28-fallback-fixture"

    def v191_artifact(slug: str) -> tuple[str, str]:
        """Emit a fallback artifact + transcript and return their sha256."""
        body = artifact_body(
            slug.split("-")[0], slug.split("-")[-1], "-".join(slug.split("-")[1:-1]),
            fallback=True, deliverable_id=V191_DELIV,
        )
        # Re-write the artifact under a v1.9.1-namespaced filename so
        # the file does not clash with the v1.8 fixture's artifact.
        art = ART / f"{V191_DELIV}-{slug}.md"
        txt = TXT / f"{V191_DELIV}-{slug}.raw.txt"
        art_sha = write(art, body)
        txt_sha = write(txt, transcript_body(
            slug.split("-")[0], slug.split("-")[-1], "-".join(slug.split("-")[1:-1]),
            deliverable_id=V191_DELIV,
        ))
        return art_sha, txt_sha

    def v191_receipt(phase, role, family, provider, slug, art_sha, txt_sha,
                    *, disclosure, fallback=True, oj=False,
                    intent_basename, result_basename):
        """Build a v1.9.1 fallback receipt with per-receipt intent/result paths."""
        return {
            "run_id": f"{V191_DELIV}-{phase}-{family}-{role}",
            "deliverable_id": V191_DELIV,
            "phase": phase,
            "role": role,
            "family": family,
            "provider": provider,
            "template_id": "fixture-template",
            "template_version": "1.0.0",
            "prompt_sha256": hashlib.sha256(f"{phase}-{family}-{role}-prompt".encode()).hexdigest(),
            "input_artifact_sha256": hashlib.sha256(f"{phase}-input".encode()).hexdigest(),
            "output_artifact_path": f"artifacts/{V191_DELIV}-{slug}.md",
            "output_artifact_sha256": art_sha,
            "transcript_or_log_path": f"transcripts/{V191_DELIV}-{slug}.raw.txt",
            "started_at": "2026-05-23T00:00:00Z",
            "ended_at": "2026-05-23T00:00:30Z",
            "exit_code": 0,
            "strict_p3_candidate": False,
            "provider_limited_fallback": fallback and not oj,
            "operator_judged": oj,
            "dispatch_intent_path": intent_basename,
            "dispatch_result_path": result_basename,
            "fallback_disclosure": disclosure,
        }

    def v191_dispatch_pair(slug: str, family: str, role: str, phase: str,
                          *, art_path: str, art_sha: str, prompt_sha: str,
                          provider: str, dispatch_method: str,
                          fallback_reason: str, intent_method: str = "external-cli",
                          omit_dispatch_artifact_sha: bool = False):
        """Emit a per-receipt dispatch-intent / dispatch-result YAML pair.

        When ``omit_dispatch_artifact_sha=True``, the dispatch-result entry
        is written WITHOUT ``artifact_sha256``. v1.9.3 D.4 (peer F1 +
        adversarial F1) uses this to pin the missing-field bypass: the
        receipt has a real ``output_artifact_sha256``, the dispatch-result
        side omits its counterpart, and the verifier must surface
        ``dispatch-entry-not-found`` rather than silently passing.
        """
        import yaml
        dispatch_id = f"{V191_DELIV}-{phase}-{family}-{role}"
        intent_doc = {
            "intents": [
                {
                    "dispatch_id": dispatch_id,
                    "family": family,
                    "role": role,
                    "phase": phase,
                    "deliverable_id": V191_DELIV,
                    "dispatch_method": intent_method,
                }
            ]
        }
        result_entry = {
            "dispatch_id": dispatch_id,
            "family": family,
            "role": role,
            "phase": phase,
            "deliverable_id": V191_DELIV,
            "status": "completed",
            "exit_code": 0,
            "prompt_sha256": prompt_sha,
            "artifact_path": art_path,
            "artifact_sha256": art_sha,
            "started_at": "2026-05-23T00:00:00Z",
            "ended_at": "2026-05-23T00:00:30Z",
            "evidence_cap": "direct-run",
            "execution_provider": provider,
            "execution_cli": family,
            "raw_output_path": f"transcripts/{V191_DELIV}-{slug}.raw.txt",
            "dispatch_method": dispatch_method,
        }
        if fallback_reason:
            result_entry["fallback_reason"] = fallback_reason
        if omit_dispatch_artifact_sha:
            result_entry.pop("artifact_sha256", None)
        result_doc = {"results": [result_entry]}
        intent_path = HERE / f"{V191_DELIV}-{slug}-dispatch-intent.yaml"
        result_path = HERE / f"{V191_DELIV}-{slug}-dispatch-result.yaml"
        intent_path.write_text(yaml.safe_dump(intent_doc, sort_keys=False))
        result_path.write_text(yaml.safe_dump(result_doc, sort_keys=False))
        return intent_path.name, result_path.name

    def v191_dispatch_pair_multi(slug: str, family: str, role: str, phase: str,
                                  *, entries: list, intent_method: str = "external-cli",
                                  provider: str = "claude"):
        """Emit a per-receipt dispatch-intent / dispatch-result pair whose
        result document contains MULTIPLE entries with the same
        ``(family, role, dispatch_id)`` tuple. v1.9.4 lookup-helper
        fixtures use this to exercise the F2-ADV hash-tiebreaker:

          - wrong-first/correct-second: the helper must prefer the
            hash-matching entry rather than picking by source order.
          - no-match-ambiguous: when no entry hash-matches the receipt
            the helper must refuse to choose and the caller must emit
            ``dispatch-entry-not-found``.

        ``entries`` is an ordered list of dicts. Each entry MAY override:
            art_path           (default: "artifacts/missing.md")
            art_sha            (default: 64-char zero hex)
            prompt_sha         (default: empty -> not emitted)
            status             (default: "completed")
            dispatch_method    (default: "provider-limited-fallback")
            fallback_reason    (default: empty -> not emitted)
            omit_artifact_sha  (default: False; True drops the field)

        Returns ``(intent_basename, result_basename)``.
        """
        import yaml
        dispatch_id = f"{V191_DELIV}-{phase}-{family}-{role}"
        intent_doc = {
            "intents": [
                {
                    "dispatch_id": dispatch_id,
                    "family": family,
                    "role": role,
                    "phase": phase,
                    "deliverable_id": V191_DELIV,
                    "dispatch_method": intent_method,
                }
            ]
        }
        result_entries_out = []
        for entry in entries:
            re_dict = {
                "dispatch_id": dispatch_id,
                "family": family,
                "role": role,
                "phase": phase,
                "deliverable_id": V191_DELIV,
                "status": entry.get("status", "completed"),
                "exit_code": 0,
                "prompt_sha256": entry.get("prompt_sha", ""),
                "artifact_path": entry.get("art_path", "artifacts/missing.md"),
                "artifact_sha256": entry.get("art_sha", "0" * 64),
                "started_at": "2026-05-23T00:00:00Z",
                "ended_at": "2026-05-23T00:00:30Z",
                "evidence_cap": "direct-run",
                "execution_provider": entry.get("provider", provider),
                "execution_cli": family,
                "raw_output_path": f"transcripts/{V191_DELIV}-{slug}.raw.txt",
                "dispatch_method": entry.get("dispatch_method", "provider-limited-fallback"),
            }
            if not re_dict["prompt_sha256"]:
                re_dict.pop("prompt_sha256")
            if entry.get("fallback_reason"):
                re_dict["fallback_reason"] = entry["fallback_reason"]
            if entry.get("omit_artifact_sha"):
                re_dict.pop("artifact_sha256", None)
            result_entries_out.append(re_dict)
        result_doc = {"results": result_entries_out}
        intent_path = HERE / f"{V191_DELIV}-{slug}-dispatch-intent.yaml"
        result_path = HERE / f"{V191_DELIV}-{slug}-dispatch-result.yaml"
        intent_path.write_text(yaml.safe_dump(intent_doc, sort_keys=False))
        result_path.write_text(yaml.safe_dump(result_doc, sort_keys=False))
        return intent_path.name, result_path.name

    # Common artifacts for the v1.9.1 fixture set: one fallback
    # adversarial covering blocked codex at B.1, and a fallback
    # verifier covering blocked codex at D.5. Author family is
    # claude-opus (operator); reviewers are claude-sonnet (peer),
    # gemini (alignment), and claude-sonnet (fallback cover).
    v191_artifacts = {
        "B.1-claude-sonnet-peer": v191_artifact("B.1-claude-sonnet-peer"),
        "B.1-gemini-alignment": v191_artifact("B.1-gemini-alignment"),
        "B.1-claude-sonnet-adversarial": v191_artifact("B.1-claude-sonnet-adversarial"),
        "D.5-claude-sonnet-verifier": v191_artifact("D.5-claude-sonnet-verifier"),
    }

    def prompt_sha_for(phase, family, role):
        return hashlib.sha256(f"{phase}-{family}-{role}-prompt".encode()).hexdigest()

    def v191_disclosure_codex(re_ref):
        return {
            "blocked_family_ref": "codex",
            "blocked_evidence_path": codex_be_path,
            "blocked_evidence_sha256": codex_be_sha,
            "fallback_route": "claude-sonnet (same-provider; warning-only under v1.5.x doctrine)",
            "re_adjudication_ref": re_ref,
        }

    def v191_manifest_body(inventory_filename, *, override_re_queue=None):
        re_queue_lines = override_re_queue if override_re_queue is not None else f"""re_adjudication_queue:
  - id: ra-codex-B1-adversarial
    artifact_under_judgment: artifacts/{V191_DELIV}-B.1-claude-sonnet-adversarial.md
    blocked_family_ref: codex
    reason: "Same-provider adversarial coverage for codex B.1 slot under FW-DEFICIENCY-001."
    rerun_trigger: "codex CLI access restored"
    owner: "Jonathan Oh"
    priority: normal
    status: pending
  - id: ra-codex-D5-verifier
    artifact_under_judgment: artifacts/{V191_DELIV}-D.5-claude-sonnet-verifier.md
    blocked_family_ref: codex
    reason: "Fallback verifier judgment for the codex D.5 slot."
    rerun_trigger: "codex CLI access restored"
    owner: "Jonathan Oh"
    priority: high
    status: pending"""
        return f"""# v1.9.1 (Issue #28) fixture: external-cli → no-CLI fallback transition.
#
# Each fallback receipt carries its own dispatch-intent / dispatch-result
# pair whose dispatch_method honestly records the no-CLI provenance.
# The new fallback provenance check in verify-lifecycle.sh validates
# dispatch_method consistency for these receipts; strict-P3 candidate
# receipts (none in this fixture) would still go through
# verify-family-dispatch.sh --require-complete unchanged.

manifest_version: "1.8.0"
id: {V191_DELIV}
slug: {V191_DELIV}

summary: "v1.9.1 issue #28 fixture: all-fallback receipts exercising the new fallback provenance check."
owners: ["Jonathan Oh"]

scope:
  allowed_paths:
    - manifest/{V191_DELIV}.yaml
    - examples/v1_8-fallback-fixtures/
  forbidden_paths: []
  forbidden_symbols: []
  cardinality_assertions: []

artifacts:
  spec: examples/v1_8-fallback-fixtures/manifest-v18-external-cli-fell-back-to-no-cli.yaml

lifecycle_receipt_inventory_path: {inventory_filename}

model_assignments:
  - phase: A
    assignments:
      claude-opus: spec-author
  - phase: B.1
    assignments:
      claude-sonnet: peer
      gemini: alignment
      codex: adversarial
  - phase: D.5
    assignments:
      codex: verifier

watch_item: "provider-limited fallback labeling must never be claimed as strict P3."

gate_prerequisites: []
tracker: {{ path: "docs/trackers/{V191_DELIV}.md", columns: [phase, owner, status] }}
branch_map: {{ default: main }}

fallback_evidence_mode: provider_limited_fallback

harness_blocked_families:
  - family: codex
    provider: openai
    affected_phases: [B.1, D.5]
    affected_role: adversarial
    blockage_category: harness_blocked
    blockage_evidence_path: {codex_be_path}
    blockage_evidence_sha256: {codex_be_sha}
    first_observed: "2026-05-23T00:00:00Z"
    retry_policy: "three retries with 30s/2m/5m backoff; harness refuses each time"
    fallback_route: "claude-sonnet (same-provider; warning-only)"
    re_adjudication_owner: "Jonathan Oh"

provider_limited_review_exception:
  scope: "B.1 adversarial role and D.5 verifier role"
  strict_p3_roles_unsatisfied: [adversarial, verifier]
  fallback_roles_used: [adversarial, verifier]
  evidence_type: framework_fallback_evidence
  strict_p3_certified: false
  authorization_ref: "synthetic fixture authorization: not real authorization"
  caveat_text: "Strict P3 is not certified for this fixture; provider-limited fallback is warning-only and cannot be marketed as strict closure."

{re_queue_lines}
"""

    # ---- v1.9.1 fixture #1 (POSITIVE): external-cli → no-CLI fallback
    # The case Issue #28 reports verbatim. Adversarial / verifier
    # receipts carry dispatch_intent.dispatch_method=external-cli and
    # dispatch_result.dispatch_method=operator-judged-fallback with a
    # documented fallback_reason. Peer / alignment are fallback too
    # (single-family review board for the fixture).
    art_sha_b1_peer, txt_sha_b1_peer = v191_artifacts["B.1-claude-sonnet-peer"]
    art_sha_b1_align, txt_sha_b1_align = v191_artifacts["B.1-gemini-alignment"]
    art_sha_b1_adv, txt_sha_b1_adv = v191_artifacts["B.1-claude-sonnet-adversarial"]
    art_sha_d5_ver, txt_sha_d5_ver = v191_artifacts["D.5-claude-sonnet-verifier"]

    valid_intent_b1_adv, valid_result_b1_adv = v191_dispatch_pair(
        "B.1-claude-sonnet-adversarial", "claude-sonnet", "adversarial", "B.1",
        art_path=f"artifacts/{V191_DELIV}-B.1-claude-sonnet-adversarial.md",
        art_sha=art_sha_b1_adv,
        prompt_sha=prompt_sha_for("B.1", "claude-sonnet", "adversarial"),
        provider="claude", dispatch_method="provider-limited-fallback",
        fallback_reason="codex CLI harness-blocked under FW-DEFICIENCY-001",
        intent_method="external-cli",
    )
    valid_intent_d5, valid_result_d5 = v191_dispatch_pair(
        "D.5-claude-sonnet-verifier", "claude-sonnet", "verifier", "D.5",
        art_path=f"artifacts/{V191_DELIV}-D.5-claude-sonnet-verifier.md",
        art_sha=art_sha_d5_ver,
        prompt_sha=prompt_sha_for("D.5", "claude-sonnet", "verifier"),
        provider="claude", dispatch_method="operator-judged-fallback",
        fallback_reason="codex CLI harness-blocked; operator-judged D.5 verifier",
        intent_method="external-cli",
    )
    # Peer / alignment receipts are also fallback (single-family board)
    # so they bypass verify-family-dispatch.sh. Their dispatch_method
    # is provider-limited-fallback with no intent/result mismatch.
    valid_intent_b1_peer, valid_result_b1_peer = v191_dispatch_pair(
        "B.1-claude-sonnet-peer", "claude-sonnet", "peer", "B.1",
        art_path=f"artifacts/{V191_DELIV}-B.1-claude-sonnet-peer.md",
        art_sha=art_sha_b1_peer,
        prompt_sha=prompt_sha_for("B.1", "claude-sonnet", "peer"),
        provider="claude", dispatch_method="provider-limited-fallback",
        fallback_reason="codex CLI harness-blocked under FW-DEFICIENCY-001",
        intent_method="provider-limited-fallback",
    )
    valid_intent_b1_align, valid_result_b1_align = v191_dispatch_pair(
        "B.1-gemini-alignment", "gemini", "alignment", "B.1",
        art_path=f"artifacts/{V191_DELIV}-B.1-gemini-alignment.md",
        art_sha=art_sha_b1_align,
        prompt_sha=prompt_sha_for("B.1", "gemini", "alignment"),
        provider="gemini", dispatch_method="provider-limited-fallback",
        fallback_reason="codex CLI harness-blocked under FW-DEFICIENCY-001",
        intent_method="provider-limited-fallback",
    )

    valid_v191_receipts = [
        v191_receipt("B.1", "peer", "claude-sonnet", "claude",
                    "B.1-claude-sonnet-peer", art_sha_b1_peer, txt_sha_b1_peer,
                    disclosure=v191_disclosure_codex("ra-codex-B1-adversarial"),
                    intent_basename=valid_intent_b1_peer,
                    result_basename=valid_result_b1_peer),
        v191_receipt("B.1", "alignment", "gemini", "gemini",
                    "B.1-gemini-alignment", art_sha_b1_align, txt_sha_b1_align,
                    disclosure=v191_disclosure_codex("ra-codex-B1-adversarial"),
                    intent_basename=valid_intent_b1_align,
                    result_basename=valid_result_b1_align),
        v191_receipt("B.1", "adversarial", "claude-sonnet", "claude",
                    "B.1-claude-sonnet-adversarial", art_sha_b1_adv, txt_sha_b1_adv,
                    disclosure=v191_disclosure_codex("ra-codex-B1-adversarial"),
                    intent_basename=valid_intent_b1_adv,
                    result_basename=valid_result_b1_adv),
        v191_receipt("D.5", "verifier", "claude-sonnet", "claude",
                    "D.5-claude-sonnet-verifier", art_sha_d5_ver, txt_sha_d5_ver,
                    disclosure=v191_disclosure_codex("ra-codex-D5-verifier"),
                    intent_basename=valid_intent_d5,
                    result_basename=valid_result_d5),
    ]
    valid_inventory_path = HERE / f"receipts-{V191_DELIV}-valid.yaml"
    write_inventory(valid_inventory_path, 2, valid_v191_receipts, deliverable_id=V191_DELIV)
    write_manifest(
        HERE / "manifest-v18-external-cli-fell-back-to-no-cli.yaml",
        v191_manifest_body(f"receipts-{V191_DELIV}-valid.yaml"),
    )

    # ---- v1.9.1 fixture #2 (NEGATIVE): output artifact hash mismatch
    bad_art_sha = "0" * 64  # Valid hex shape, wrong digest.
    bad_output_receipts = [
        dict(r) for r in valid_v191_receipts
    ]
    bad_output_receipts[3] = dict(valid_v191_receipts[3])  # D.5 verifier
    bad_output_receipts[3]["output_artifact_sha256"] = bad_art_sha
    write_inventory(HERE / f"receipts-{V191_DELIV}-bad-output-hash.yaml", 2, bad_output_receipts, deliverable_id=V191_DELIV)
    write_manifest(
        HERE / "manifest-v18-fallback-output-hash-mismatch.yaml",
        v191_manifest_body(f"receipts-{V191_DELIV}-bad-output-hash.yaml"),
    )

    # ---- v1.9.1 fixture #3 (NEGATIVE): transcript path missing
    # The receipt schema records transcript_or_log_path but not a
    # transcript SHA; the v1.7.x verify-lifecycle.sh requires the
    # transcript file to EXIST when the path is present. The check
    # lives in the main per-receipt loop, so we target an expected
    # receipt (B.1 peer claude-sonnet) rather than a covering one.
    bad_transcript_receipts = [dict(r) for r in valid_v191_receipts]
    bad_transcript_receipts[0] = dict(valid_v191_receipts[0])  # B.1 peer claude-sonnet
    bad_transcript_receipts[0]["transcript_or_log_path"] = "transcripts/does-not-exist.raw.txt"
    write_inventory(HERE / f"receipts-{V191_DELIV}-bad-transcript.yaml", 2, bad_transcript_receipts, deliverable_id=V191_DELIV)
    write_manifest(
        HERE / "manifest-v18-fallback-transcript-hash-mismatch.yaml",
        v191_manifest_body(f"receipts-{V191_DELIV}-bad-transcript.yaml"),
    )

    # ---- v1.9.1 fixture #4 (NEGATIVE): dispatch_result path missing
    missing_result_receipts = [dict(r) for r in valid_v191_receipts]
    missing_result_receipts[3] = dict(valid_v191_receipts[3])
    missing_result_receipts[3]["dispatch_result_path"] = f"{V191_DELIV}-does-not-exist-dispatch-result.yaml"
    write_inventory(HERE / f"receipts-{V191_DELIV}-missing-result-path.yaml", 2, missing_result_receipts, deliverable_id=V191_DELIV)
    write_manifest(
        HERE / "manifest-v18-fallback-dispatch-result-path-missing.yaml",
        v191_manifest_body(f"receipts-{V191_DELIV}-missing-result-path.yaml"),
    )

    # ---- v1.9.1 fixture #5 (NEGATIVE): intent says external-cli, no fallback_reason
    # F3 fix (D.2 codex review): the previous fixture emitted
    # dispatch_method="external-cli" in both intent and result, which
    # masks the canonical bad case (transition from external-cli to a
    # recognized fallback method with no fallback_reason). The fixed
    # case records dispatch_method="operator-judged-fallback" in the
    # result while keeping the intent at external-cli and the
    # fallback_reason empty. With the F1 fix, this MUST fire
    # `fallback-intent-mismatch-no-reason`.
    no_reason_intent, no_reason_result = v191_dispatch_pair(
        "D.5-claude-sonnet-verifier-no-reason", "claude-sonnet", "verifier", "D.5",
        art_path=f"artifacts/{V191_DELIV}-D.5-claude-sonnet-verifier.md",
        art_sha=art_sha_d5_ver,
        prompt_sha=prompt_sha_for("D.5", "claude-sonnet", "verifier"),
        provider="claude", dispatch_method="operator-judged-fallback",
        fallback_reason="",  # intentionally empty — the canonical bad case
        intent_method="external-cli",
    )
    no_reason_receipts = [dict(r) for r in valid_v191_receipts]
    no_reason_receipts[3] = dict(valid_v191_receipts[3])
    no_reason_receipts[3]["dispatch_intent_path"] = no_reason_intent
    no_reason_receipts[3]["dispatch_result_path"] = no_reason_result
    write_inventory(HERE / f"receipts-{V191_DELIV}-no-reason.yaml", 2, no_reason_receipts, deliverable_id=V191_DELIV)
    write_manifest(
        HERE / "manifest-v18-fallback-intent-says-external-cli-no-reason.yaml",
        v191_manifest_body(f"receipts-{V191_DELIV}-no-reason.yaml"),
    )

    # ---- v1.9.3 fixture #6 (NEGATIVE): dispatch-result artifact mismatch
    # Adopter review 2026-05-23 (PR #31 P1) demonstrated that v1.9.1's
    # fallback branch did NOT cross-check the dispatch-result entry's
    # artifact_sha256 / artifact_path against the receipt's own
    # output_artifact_*. A mutated dispatch result whose artifact_sha256
    # and artifact_path disagreed with the receipt still certified
    # provider_limited_fallback_complete. v1.9.3 binds them via the same
    # cross-checks the strict branch uses; this fixture pins the
    # regression by mutating the D.5 verifier dispatch result while the
    # receipt continues to reference the real artifact.
    WRONG_ART_HASH_HEX = "deadbeef" * 8  # 64-char hex, valid string shape, clearly wrong
    artifact_mismatch_intent, artifact_mismatch_result = v191_dispatch_pair(
        "D.5-claude-sonnet-verifier-artifact-mismatch", "claude-sonnet", "verifier", "D.5",
        art_path="artifacts/not-the-receipt-artifact.md",
        art_sha=WRONG_ART_HASH_HEX,
        prompt_sha=prompt_sha_for("D.5", "claude-sonnet", "verifier"),
        provider="claude", dispatch_method="operator-judged-fallback",
        fallback_reason="codex CLI harness-blocked; operator-judged D.5 verifier",
        intent_method="external-cli",
    )
    artifact_mismatch_receipts = [dict(r) for r in valid_v191_receipts]
    artifact_mismatch_receipts[3] = dict(valid_v191_receipts[3])
    artifact_mismatch_receipts[3]["dispatch_intent_path"] = artifact_mismatch_intent
    artifact_mismatch_receipts[3]["dispatch_result_path"] = artifact_mismatch_result
    write_inventory(
        HERE / f"receipts-{V191_DELIV}-artifact-mismatch.yaml",
        2, artifact_mismatch_receipts, deliverable_id=V191_DELIV,
    )
    write_manifest(
        HERE / "manifest-v18-fallback-dispatch-artifact-mismatch.yaml",
        v191_manifest_body(f"receipts-{V191_DELIV}-artifact-mismatch.yaml"),
    )

    # ---- v1.9.3 fixture #7 (NEGATIVE D.4): dispatch-result omits artifact_sha256
    # D.2 codex peer F1 + adversarial F1: the v1.9.3 first cut accepted
    # a status-complete dispatch-result entry that simply omitted
    # ``artifact_sha256`` while the receipt carried a real
    # ``output_artifact_sha256``. The silent bypass is the same shape as
    # the original P1. D.4 closes it by requiring the dispatch-result
    # side to normalize successfully when the receipt has the field.
    # This fixture pins the regression: without the D.4 fix it certifies
    # ``provider_limited_fallback_complete``; with the fix it must surface
    # ``dispatch-entry-not-found`` and exit nonzero.
    missing_sha_intent, missing_sha_result = v191_dispatch_pair(
        "D.5-claude-sonnet-verifier-missing-artifact-sha",
        "claude-sonnet", "verifier", "D.5",
        art_path=f"artifacts/{V191_DELIV}-D.5-claude-sonnet-verifier.md",
        art_sha=art_sha_d5_ver,
        prompt_sha=prompt_sha_for("D.5", "claude-sonnet", "verifier"),
        provider="claude", dispatch_method="operator-judged-fallback",
        fallback_reason="codex CLI harness-blocked; operator-judged D.5 verifier",
        intent_method="external-cli",
        omit_dispatch_artifact_sha=True,
    )
    missing_sha_receipts = [dict(r) for r in valid_v191_receipts]
    missing_sha_receipts[3] = dict(valid_v191_receipts[3])
    missing_sha_receipts[3]["dispatch_intent_path"] = missing_sha_intent
    missing_sha_receipts[3]["dispatch_result_path"] = missing_sha_result
    write_inventory(
        HERE / f"receipts-{V191_DELIV}-missing-artifact-sha.yaml",
        2, missing_sha_receipts, deliverable_id=V191_DELIV,
    )
    write_manifest(
        HERE / "manifest-v18-fallback-missing-artifact-sha.yaml",
        v191_manifest_body(f"receipts-{V191_DELIV}-missing-artifact-sha.yaml"),
    )

    # ---- v1.9.4 fixture #8 (POSITIVE): wrong-first/correct-second
    # Closes v1.9.3 D.2 codex adversarial F2-ADV positively. The D.5
    # verifier dispatch result carries two entries with the SAME
    # ``(family, role, dispatch_id)`` but the FIRST entry's artifact_*
    # disagree with the receipt while the SECOND entry's artifact_*
    # match. Pre-v1.9.4 the expected-fallback lookup picks first by
    # source order and the v1.9.3 hash-binding fires
    # ``dispatch-artifact-hash-mismatch`` (exit 1; wrong reason).
    # Post-v1.9.4 the helper scores Entry 2 higher (full hash agreement)
    # than Entry 1 (prompt-only agreement) and selects Entry 2 → PASS.
    WRONG_ART_HASH_HEX2 = "f00ddead" * 8  # 64-char hex, valid string shape, clearly wrong
    lookup_pos_intent, lookup_pos_result = v191_dispatch_pair_multi(
        "D.5-claude-sonnet-verifier-lookup-wrong-first-correct-second",
        "claude-sonnet", "verifier", "D.5",
        entries=[
            # Entry 1 — wrong-first decoy. prompt_sha matches the receipt
            # so its score = 1; artifact_sha + artifact_path disagree.
            {
                "prompt_sha": prompt_sha_for("D.5", "claude-sonnet", "verifier"),
                "art_path": "artifacts/lookup-wrong-first-decoy.md",
                "art_sha": WRONG_ART_HASH_HEX2,
                "dispatch_method": "operator-judged-fallback",
                "fallback_reason": "codex CLI harness-blocked; operator-judged D.5 verifier (decoy entry)",
            },
            # Entry 2 — correct match. All three fields agree → score 3.
            {
                "prompt_sha": prompt_sha_for("D.5", "claude-sonnet", "verifier"),
                "art_path": f"artifacts/{V191_DELIV}-D.5-claude-sonnet-verifier.md",
                "art_sha": art_sha_d5_ver,
                "dispatch_method": "operator-judged-fallback",
                "fallback_reason": "codex CLI harness-blocked; operator-judged D.5 verifier",
            },
        ],
        intent_method="external-cli",
    )
    lookup_pos_receipts = [dict(r) for r in valid_v191_receipts]
    lookup_pos_receipts[3] = dict(valid_v191_receipts[3])
    lookup_pos_receipts[3]["dispatch_intent_path"] = lookup_pos_intent
    lookup_pos_receipts[3]["dispatch_result_path"] = lookup_pos_result
    write_inventory(
        HERE / f"receipts-{V191_DELIV}-lookup-wrong-first-correct-second.yaml",
        2, lookup_pos_receipts, deliverable_id=V191_DELIV,
    )
    write_manifest(
        HERE / "manifest-v18-fallback-lookup-wrong-first-correct-second.yaml",
        v191_manifest_body(f"receipts-{V191_DELIV}-lookup-wrong-first-correct-second.yaml"),
    )

    # ---- v1.9.4 fixture #9 (NEGATIVE): no-match-ambiguous
    # Closes v1.9.3 D.2 codex adversarial F2-ADV on the failure side.
    # Two same-``(family, role, dispatch_id)`` entries, NEITHER hash-
    # matches the receipt: wrong prompt_sha + wrong artifact_sha +
    # wrong artifact_path on both. The helper scores both at 0 and
    # refuses to choose; the caller emits ``dispatch-entry-not-found``
    # with the v1.9.4 "multiple entries... none hash-match" flavor.
    # No new diagnostic name (v1.9.1 D.2 F5). Pre-v1.9.4 first-match-
    # wins picks Entry 1 and fires ``dispatch-prompt-hash-mismatch`` +
    # ``dispatch-artifact-hash-mismatch`` + ``dispatch-artifact-path-
    # mismatch`` (three diagnostics, none of them ``dispatch-entry-
    # not-found``). The fixture's expected diagnostic substring is
    # specifically ``dispatch-entry-not-found`` so verify-all.sh's
    # grep gate distinguishes pre- vs post-v1.9.4 behavior.
    WRONG_PROMPT_HEX_1 = "deadbeef" * 8
    WRONG_PROMPT_HEX_2 = "cafebabe" * 8
    WRONG_ART_HEX_1 = "abababab" * 8
    WRONG_ART_HEX_2 = "cdcdcdcd" * 8
    lookup_ambig_intent, lookup_ambig_result = v191_dispatch_pair_multi(
        "D.5-claude-sonnet-verifier-lookup-no-match-ambiguous",
        "claude-sonnet", "verifier", "D.5",
        entries=[
            {
                "prompt_sha": WRONG_PROMPT_HEX_1,
                "art_path": "artifacts/lookup-no-match-decoy-1.md",
                "art_sha": WRONG_ART_HEX_1,
                "dispatch_method": "operator-judged-fallback",
                "fallback_reason": "codex CLI harness-blocked; first ambiguous decoy",
            },
            {
                "prompt_sha": WRONG_PROMPT_HEX_2,
                "art_path": "artifacts/lookup-no-match-decoy-2.md",
                "art_sha": WRONG_ART_HEX_2,
                "dispatch_method": "operator-judged-fallback",
                "fallback_reason": "codex CLI harness-blocked; second ambiguous decoy",
            },
        ],
        intent_method="external-cli",
    )
    lookup_ambig_receipts = [dict(r) for r in valid_v191_receipts]
    lookup_ambig_receipts[3] = dict(valid_v191_receipts[3])
    lookup_ambig_receipts[3]["dispatch_intent_path"] = lookup_ambig_intent
    lookup_ambig_receipts[3]["dispatch_result_path"] = lookup_ambig_result
    write_inventory(
        HERE / f"receipts-{V191_DELIV}-lookup-no-match-ambiguous.yaml",
        2, lookup_ambig_receipts, deliverable_id=V191_DELIV,
    )
    write_manifest(
        HERE / "manifest-v18-fallback-lookup-no-match-ambiguous.yaml",
        v191_manifest_body(f"receipts-{V191_DELIV}-lookup-no-match-ambiguous.yaml"),
    )

    # ---- v1.9.4 fixture #10 (POSITIVE): covering-mirror wrong-first/correct-second
    # Closes v1.9.3 D.2 codex peer F3-PEER via the symmetry assertion:
    # the COVERING fallback loop must reach the same lookup decision as
    # the expected-fallback loop on identical multi-entry data. This
    # fixture exercises a DIFFERENT covering slot (B.1 adversarial
    # covering blocked codex) than fixture #8 (D.5 verifier covering
    # blocked codex), so the helper's correctness is demonstrated across
    # phases and roles. Pre-v1.9.4: same structural inconsistency could
    # bite if dispatch_ids didn't align; post-v1.9.4: helper centralizes
    # the tier order so both loops use ``exact → legacy_prefix →
    # family_role`` uniformly.
    lookup_cov_intent, lookup_cov_result = v191_dispatch_pair_multi(
        "B.1-claude-sonnet-adversarial-lookup-covering-wrong-first",
        "claude-sonnet", "adversarial", "B.1",
        entries=[
            # Entry 1 — wrong-first decoy (covering case).
            {
                "prompt_sha": prompt_sha_for("B.1", "claude-sonnet", "adversarial"),
                "art_path": "artifacts/lookup-covering-wrong-first-decoy.md",
                "art_sha": WRONG_ART_HASH_HEX2,
                "dispatch_method": "operator-judged-fallback",
                "fallback_reason": "codex CLI harness-blocked; B.1 adversarial decoy",
            },
            # Entry 2 — correct match.
            {
                "prompt_sha": prompt_sha_for("B.1", "claude-sonnet", "adversarial"),
                "art_path": f"artifacts/{V191_DELIV}-B.1-claude-sonnet-adversarial.md",
                "art_sha": art_sha_b1_adv,
                "dispatch_method": "operator-judged-fallback",
                "fallback_reason": "codex CLI harness-blocked; B.1 adversarial cover",
            },
        ],
        intent_method="external-cli",
    )
    lookup_cov_receipts = [dict(r) for r in valid_v191_receipts]
    lookup_cov_receipts[2] = dict(valid_v191_receipts[2])  # B.1 adversarial
    lookup_cov_receipts[2]["dispatch_intent_path"] = lookup_cov_intent
    lookup_cov_receipts[2]["dispatch_result_path"] = lookup_cov_result
    write_inventory(
        HERE / f"receipts-{V191_DELIV}-lookup-covering-wrong-first.yaml",
        2, lookup_cov_receipts, deliverable_id=V191_DELIV,
    )
    write_manifest(
        HERE / "manifest-v18-fallback-lookup-covering-wrong-first.yaml",
        v191_manifest_body(f"receipts-{V191_DELIV}-lookup-covering-wrong-first.yaml"),
    )

    # ---- v1.9.4 PR #35 reviewer P1 fixture (NEGATIVE):
    # exact-id-failed + unrelated-completed must fail closed.
    # Pre-fix the helper's tier loops applied the status filter inside
    # each tier, so an exact-id entry with status=failed was silently
    # skipped and a looser (family, role) entry with status=completed
    # and matching hash could back the receipt — bypass. Post-fix
    # (tier-terminal-on-structural-match) the tier fires on the exact
    # structural match; status filter rejects it; tier terminates
    # without falling through; caller emits `dispatch-entry-not-found:
    # entry status='failed' not in recognized completion set ...`.
    bypass_intent, bypass_result = v191_dispatch_pair_multi(
        "D.5-claude-sonnet-verifier-lookup-exact-failed-loose-completed",
        "claude-sonnet", "verifier", "D.5",
        entries=[
            # Entry 1 — exact dispatch_id, status=failed, ALL fields
            # otherwise correct (hash + path match the receipt). The
            # pre-fix bypass requires that even the rejected exact
            # entry be hash-correct, because otherwise a downstream
            # hash-mismatch diagnostic would catch it anyway.
            # The attack relies on the helper SKIPPING this entry due
            # to status and finding a different entry instead.
            {
                "prompt_sha": prompt_sha_for("D.5", "claude-sonnet", "verifier"),
                "art_path": f"artifacts/{V191_DELIV}-D.5-claude-sonnet-verifier.md",
                "art_sha": art_sha_d5_ver,
                "status": "failed",
                "dispatch_method": "operator-judged-fallback",
                "fallback_reason": "PR #35 reviewer P1: exact-id entry intentionally failed",
            },
            # Entry 2 — unrelated dispatch_id, but matching family+role
            # + matching prompt/artifact/path + status=completed. Under
            # the pre-fix helper this entry would be selected via the
            # tier-3 (family/role-only) fallthrough; under the post-fix
            # helper the exact-id tier-1 terminates and this entry is
            # never reached.
            {
                "prompt_sha": prompt_sha_for("D.5", "claude-sonnet", "verifier"),
                "art_path": f"artifacts/{V191_DELIV}-D.5-claude-sonnet-verifier.md",
                "art_sha": art_sha_d5_ver,
                "status": "completed",
                "dispatch_method": "operator-judged-fallback",
                "fallback_reason": "PR #35 reviewer P1: unrelated cover (would-bypass without tier-terminal fix)",
            },
        ],
        intent_method="external-cli",
    )
    # Overwrite Entry 2's dispatch_id to be unrelated (the multi
    # emitter forces them to share the wrapper dispatch_id; we mutate
    # the result file post-emission to make Entry 2's dispatch_id
    # unrelated, matching the reviewer's reproduction).
    import yaml as _yaml
    _result_path = HERE / f"{V191_DELIV}-D.5-claude-sonnet-verifier-lookup-exact-failed-loose-completed-dispatch-result.yaml"
    _doc = _yaml.safe_load(_result_path.read_text())
    _doc["results"][1]["dispatch_id"] = "unrelated-good-entry"
    _result_path.write_text(_yaml.safe_dump(_doc, sort_keys=False))
    bypass_receipts = [dict(r) for r in valid_v191_receipts]
    bypass_receipts[3] = dict(valid_v191_receipts[3])
    bypass_receipts[3]["dispatch_intent_path"] = bypass_intent
    bypass_receipts[3]["dispatch_result_path"] = bypass_result
    write_inventory(
        HERE / f"receipts-{V191_DELIV}-lookup-exact-failed-loose-completed.yaml",
        2, bypass_receipts, deliverable_id=V191_DELIV,
    )
    write_manifest(
        HERE / "manifest-v18-fallback-lookup-exact-failed-loose-completed.yaml",
        v191_manifest_body(f"receipts-{V191_DELIV}-lookup-exact-failed-loose-completed.yaml"),
    )

    print(f"v1.8.0 fixtures built under {HERE}")
    print(f"codex blockage sha256: {codex_be_sha}")
    print(f"gemini blockage sha256: {gemini_be_sha}")
    print(f"v1.9.1 fixtures: 1 positive + 4 negative under {V191_DELIV}-*")
    print(f"v1.9.3 fixtures: 2 negative (dispatch-artifact-mismatch, missing-artifact-sha) under {V191_DELIV}-*")
    print(f"v1.9.4 fixtures: 2 positive + 1 negative (lookup-wrong-first-correct-second, lookup-no-match-ambiguous, lookup-covering-wrong-first) under {V191_DELIV}-*")
    print(f"v1.9.4 PR #35 P1 fixture: 1 negative (lookup-exact-failed-loose-completed) under {V191_DELIV}-*")


if __name__ == "__main__":
    build()
