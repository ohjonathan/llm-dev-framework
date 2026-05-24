#!/usr/bin/env python3
"""Build the v1.9.6 self-receipting dogfood re-adjudication fixture set.

Three fixtures exercise the v1.9.6 doctrine widening of the
orchestrator-artifact re-adjudication overlap rule from exact family
equality to provider equality via `same_provider()`. See
`docs/specs/v1.9.6-self-receipting-dogfood-readjudication-spec.md`
and `scripts/verify-lifecycle.sh` (the version-gated branch keyed on
`manifest_version >= "1.9.6"`).

Fixtures:

  1. provider-equality-fires-without-ref
     claude-opus orchestrator + claude-sonnet D.5 receipt (same
     provider, different family). Orchestrator artifacts have NO
     re_adjudication_ref. Under v1.9.6 provider-equality the rule
     fires; verifier MUST exit non-zero with
     `orchestrator-artifact-re-adjudication-missing`.

  2. provider-equality-passes-with-ref
     Same setup as #1 but orchestrator artifacts carry
     re_adjudication_ref pointing at a resolving queue entry whose
     blocked_family_ref names the claude-opus affected_family of a
     harness_blocked_providers[] declaration. Verifier MUST exit 0.

  3. cross-provider-no-rule-fire
     claude-opus orchestrator + gemini D.5 verifier (different
     provider). No re_adjudication_ref required because
     `same_provider(claude-opus, gemini)` is False. Verifier MUST
     exit 0.

All three fixtures stamp manifest_version: "1.9.6" so the widened
rule fires. The pre-v1.9.6 family-equality branch is exercised by
the existing v1.9.5 fixture set (regression-guarded by verify-all).

Usage:
  python3 examples/v1_9_6-self-receipting-dogfood-fixtures/_build_fixtures.py
"""

import hashlib
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
ART = HERE / "artifacts"
BE = HERE / "blockage-evidence"

DELIV = "v1-9-6-fixture-dogfood-readjudication"
REPO_REL = "examples/v1_9_6-self-receipting-dogfood-fixtures"

AUTHOR_FAMILY = "claude-opus"


def _sha(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def write(path: Path, body: str) -> str:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(body)
    return _sha(body.encode())


def fm(phase, role, family, *, fallback=False):
    flag_lines = []
    if fallback:
        flag_lines.append("provider_limited_fallback: true")
        flag_lines.append("canonical_p3_evidence: false")
    flags = ("\n" + "\n".join(flag_lines)) if flag_lines else ""
    return (
        "---\n"
        f"id: {DELIV}-{phase}-{family}-{role}\n"
        f"deliverable_id: {DELIV}\n"
        f"phase: {phase}\n"
        f"role: {role}\n"
        f"family: {family}\n"
        "status: completed\n"
        f"evidence_labels_used: [direct-run]{flags}\n"
        "---\n"
    )


def review_body(phase, role, family, *, fallback=False):
    body = fm(phase, role, family, fallback=fallback)
    banner = ""
    if fallback:
        banner = (
            "\n> ⚠️ Provider-limited fallback artifact.\n"
            "> strict_p3_gap: codex CLI harness-blocked; FW-DEFICIENCY-001.\n"
            "> fallback_authorization_ref: synthetic fixture authorization.\n"
            "> This artifact does NOT certify strict-P3.\n"
        )
    body += banner + (
        f"\n# {role.capitalize()} review — {DELIV} {phase} ({family})\n\n"
        "## Summary\nApprove. Synthetic fixture for v1.9.6 provider-equality rule.\n\n"
        "## Verdict\napprove\n"
    )
    return body


def transcript_body(phase, role, family):
    return f"# raw transcript fixture — {DELIV}-{phase}-{family}-{role}\ncompleted: 1 dispatch\n"


def oa_body(phase, role, author_family, *, body_sha_table=None):
    role_label = {
        "canonical-consolidator": "Canonical verdict",
        "fix-author": "Fix summary",
        "final-approval": "Final-approval gate",
    }[role]
    body = fm(phase, role, author_family)
    body += (
        f"\n# {role_label} — {DELIV} {phase}\n\n"
        "## Summary\nOrchestrator-authored decision artifact (v1.9.6 fixture).\n"
    )
    if body_sha_table:
        body += "\n## Mechanical backing (orchestrator_artifact sha index)\n\n"
        body += "| artifact_id | sha256 |\n|---|---|\n"
        for label, sha in body_sha_table:
            body += f"| {label} | {sha} |\n"
    return body


def receipt(phase, role, family, provider, art_path, art_sha, txt_path,
            intent_path, result_path, disclosure):
    return {
        "run_id": f"{DELIV}-{phase}-{family}-{role}",
        "deliverable_id": DELIV,
        "phase": phase,
        "role": role,
        "family": family,
        "provider": provider,
        "template_id": "fixture-template",
        "template_version": "1.0.0",
        "prompt_sha256": _sha(f"{DELIV}-{phase}-{family}-{role}-prompt".encode()),
        "input_artifact_sha256": _sha(f"{phase}-input".encode()),
        "output_artifact_path": art_path,
        "output_artifact_sha256": art_sha,
        "transcript_or_log_path": txt_path,
        "started_at": "2026-05-23T00:00:00Z",
        "ended_at": "2026-05-23T00:00:30Z",
        "exit_code": 0,
        "strict_p3_candidate": False,
        "provider_limited_fallback": True,
        "dispatch_intent_path": intent_path,
        "dispatch_result_path": result_path,
        "fallback_disclosure": disclosure,
    }


def orchestrator_artifact(artifact_id, phase, role, author_family,
                          output_artifact_path, output_artifact_sha256,
                          *, template_id, template_version,
                          re_adjudication_ref=None):
    oa = {
        "artifact_id": artifact_id,
        "phase": phase,
        "role": role,
        "author_family": author_family,
        "output_artifact_path": output_artifact_path,
        "output_artifact_sha256": output_artifact_sha256,
        "counts_toward_strict_p3": False,
        "template_id": template_id,
        "template_version": template_version,
    }
    if re_adjudication_ref is not None:
        oa["re_adjudication_ref"] = re_adjudication_ref
    return oa


def write_dispatch_pair(fixture_id, phase, role, family, provider,
                        art_path, art_sha, txt_path, prompt_sha):
    dispatch_id = f"{DELIV}-{fixture_id}-{phase}-{family}-{role}"
    base = f"dispatch-{fixture_id}-{phase}-{family}-{role}"
    intent_path = HERE / f"{base}-intent.yaml"
    result_path = HERE / f"{base}-result.yaml"
    intent = {
        "intents": [{
            "dispatch_id": dispatch_id,
            "family": family,
            "role": role,
            "phase": phase,
            "deliverable_id": DELIV,
            "dispatch_method": "provider-limited-fallback",
        }],
    }
    result = {
        "results": [{
            "dispatch_id": dispatch_id,
            "family": family,
            "role": role,
            "phase": phase,
            "deliverable_id": DELIV,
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
            "raw_output_path": txt_path,
            "dispatch_method": "provider-limited-fallback",
            "fallback_reason": "codex CLI harness-blocked under FW-DEFICIENCY-001",
        }],
    }
    intent_path.write_text(yaml.safe_dump(intent, sort_keys=False))
    result_path.write_text(yaml.safe_dump(result, sort_keys=False))
    return (f"{REPO_REL}/{intent_path.name}",
            f"{REPO_REL}/{result_path.name}")


# ---------------------------------------------------------------------
# Common harness blockages and helpers
# ---------------------------------------------------------------------

PLR_EXC = {
    "scope": "v1.9.6 dogfood re-adjudication fixture (codex blocked at peer/adversarial/verifier)",
    "strict_p3_roles_unsatisfied": ["peer", "alignment", "adversarial", "verifier"],
    "fallback_roles_used": ["peer", "alignment", "adversarial", "verifier"],
    "evidence_type": "framework_fallback_evidence",
    "strict_p3_certified": False,
    "authorization_ref": "synthetic fixture authorization: not real authorization",
    "caveat_text": ("Strict P3 is not certified for this fixture; "
                    "provider-limited fallback is warning-only and "
                    "cannot be marketed as strict closure."),
}


def codex_blockage(codex_be_path, codex_be_sha, *, include_gpt=False):
    blocks = [{
        "family": "codex",
        "provider": "openai",
        "affected_phases": ["B.1", "D.2", "D.5"],
        "blockage_category": "harness_blocked",
        "blockage_evidence_path": codex_be_path,
        "blockage_evidence_sha256": codex_be_sha,
        "first_observed": "2026-05-23T00:00:00Z",
        "retry_policy": "three retries with 30s/2m/5m backoff; harness refuses each time",
        "fallback_route": "claude-sonnet or gemini (warning-only)",
        "re_adjudication_owner": "Jonathan Oh",
    }]
    if include_gpt:
        blocks.append({
            "family": "gpt",
            "provider": "openai",
            "affected_phases": ["D.2"],
            "blockage_category": "harness_blocked",
            "blockage_evidence_path": codex_be_path,
            "blockage_evidence_sha256": codex_be_sha,
            "first_observed": "2026-05-23T00:00:00Z",
            "retry_policy": "model gpt-5 unsupported under ChatGPT account; gpt-via-codex blocked",
            "fallback_route": "gemini (warning-only)",
            "re_adjudication_owner": "Jonathan Oh",
        })
    return blocks


def codex_queue_entry(qid, art_under, phase, role, family):
    return {
        "id": qid,
        "artifact_under_judgment": art_under,
        "blocked_family_ref": "codex",
        "reason": f"codex {phase} {role} slot covered by {family} fallback under FW-DEFICIENCY-001",
        "rerun_trigger": "codex CLI access restored",
        "owner": "Jonathan Oh",
        "priority": "normal",
        "status": "pending",
    }


def manifest_body(*, id_, summary, model_assignments, inventory_path,
                  harness_blocked_families, re_adjudication_queue):
    return {
        "manifest_version": "1.9.6",
        "id": id_,
        "slug": id_,
        "summary": summary,
        "deliverable_type": "standard",
        "owners": ["Jonathan Oh"],
        "scope": {
            "allowed_paths": [f"{REPO_REL}/"],
            "forbidden_paths": [],
            "forbidden_symbols": [],
            "cardinality_assertions": [],
        },
        "artifacts": {
            "spec": f"docs/specs/{id_}-spec.md",
            "family_verdict": f"review-board/{id_}-<phase>-<family>-<role>.md",
            "canonical_verdict": f"review-board/{id_}-<phase>-verdict.md",
            "fix_summary": f"review-board/{id_}-D.4-fix-summary.md",
            "verification": f"review-board/{id_}-D.5-<family>-verifier.md",
            "final_approval": f"review-board/{id_}-D.6-orchestrator-gate.md",
            "retro": f"docs/retros/{id_}-retro.md",
        },
        "model_assignments": model_assignments,
        "merge_authority": {"mode": "recommendation_only"},
        "cross_repo_dependencies": [],
        "historical_receipt_gaps": [],
        "gate_only_invariants": [],
        "convergence_metrics": [],
        "smoke_checks": [],
        "regression_guards": [],
        "gate_prerequisites": [],
        "tracker": {
            "path": f"docs/trackers/{id_}.md",
            "columns": ["phase", "owner", "status", "artifact", "evidence", "timestamp"],
        },
        "branch_map": {"default": f"slice/{id_}"},
        "references": [],
        "sibling_deliverable_ids": [],
        "review_rounds": [],
        "self_review_caveats": [],
        "consolidation_mode": "external",
        "lifecycle_receipt_inventory_path": inventory_path,
        "harness_blocked_families": harness_blocked_families,
        "fallback_evidence_mode": "provider_limited_fallback",
        "provider_limited_review_exception": PLR_EXC,
        "re_adjudication_queue": re_adjudication_queue,
    }


# ---------------------------------------------------------------------
# Build
# ---------------------------------------------------------------------

def build():
    ART.mkdir(parents=True, exist_ok=True)
    BE.mkdir(parents=True, exist_ok=True)

    # Shared codex blockage evidence (same shape as v1.9.5).
    codex_be = BE / "codex-exec-blocked.txt"
    codex_be_sha = write(codex_be, (
        "Codex CLI dispatch blocked by host sandbox classifier.\n"
        "Synthetic fixture evidence for v1.9.6 provider-equality tests.\n"
    ))
    codex_be_path = f"{REPO_REL}/blockage-evidence/codex-exec-blocked.txt"

    def slots_for(d5_family, d5_provider, *, cross_provider_d2=False):
        # D.2 + D.5 receipts contribute to the rule's d2_d5_families
        # set. For fixture 3 (cross-provider) every D.2 + D.5 receipt
        # must come from a non-claude provider so the d2_d5_families
        # set excludes any provider-equivalent of claude-opus.
        # Receipts cover the codex + gpt slots via the gemini fallback
        # route.
        if cross_provider_d2:
            d2_slots = [
                ("D.2", "peer",        "gemini", "gemini"),
                ("D.2", "alignment",   "gemini", "gemini"),
                ("D.2", "adversarial", "gemini", "gemini"),
            ]
        else:
            d2_slots = [
                ("D.2", "peer",        "claude-sonnet", "claude"),
                ("D.2", "alignment",   "gemini",        "gemini"),
                ("D.2", "adversarial", "claude-sonnet", "claude"),
            ]
        return [
            ("B.1", "peer",        "claude-sonnet", "claude"),
            ("B.1", "alignment",   "gemini",        "gemini"),
            ("B.1", "adversarial", "claude-sonnet", "claude"),
            *d2_slots,
            ("D.5", "verifier",    d5_family,       d5_provider),
        ]

    def default_model_assignments(d5_family, *, cross_provider_d2=False):
        if cross_provider_d2:
            # All three D.2 slots assigned to non-claude families.
            # gpt is added so the dict has three distinct keys; both
            # codex and gpt are blocked and covered by gemini.
            d2_assignments = {
                "gemini": "peer",
                "codex": "alignment",
                "gpt": "adversarial",
            }
        else:
            d2_assignments = {
                "claude-sonnet": "peer",
                "gemini": "alignment",
                "codex": "adversarial",
            }
        return [
            {"phase": "A", "assignments": {AUTHOR_FAMILY: "spec-author"}},
            {"phase": "C", "assignments": {AUTHOR_FAMILY: "implementation-author"}},
            {"phase": "B.1", "assignments": {
                "claude-sonnet": "peer",
                "gemini": "alignment",
                "codex": "adversarial",
            }},
            {"phase": "D.2", "assignments": d2_assignments},
            {"phase": "D.5", "assignments": {d5_family: "verifier"}},
            {"phase": "E", "assignments": {AUTHOR_FAMILY: "retro"}},
        ]

    def build_receipts(fixture_id, slots, covers_map=None):
        """covers_map (optional): dict of (phase, role) -> blocked_family
        the receipt covers. Defaults to "codex" for every slot (matches
        the v1.9.5 pattern where codex is blocked at every adversarial /
        verifier slot). The cross-provider fixture overrides per-slot."""
        covers_map = covers_map or {}
        receipts = []
        queue = []
        for (phase, role, family, provider) in slots:
            base = f"{DELIV}-{fixture_id}-{phase}-{family}-{role}"
            art_path_fs = ART / f"{base}.md"
            txt_path_fs = ART / f"{base}.raw.txt"
            art_sha = write(art_path_fs, review_body(phase, role, family, fallback=True))
            write(txt_path_fs, transcript_body(phase, role, family))
            art_rel = f"{REPO_REL}/artifacts/{art_path_fs.name}"
            txt_rel = f"{REPO_REL}/artifacts/{txt_path_fs.name}"
            prompt_sha = _sha(f"{DELIV}-{phase}-{family}-{role}-prompt".encode())
            intent_rel, result_rel = write_dispatch_pair(
                fixture_id, phase, role, family, provider,
                art_rel, art_sha, txt_rel, prompt_sha)
            covers = covers_map.get((phase, role), "codex")
            ra_id = f"ra-{covers}-{phase}-{role}-{fixture_id}"
            disclosure = {
                "blocked_family_ref": covers,
                "blocked_evidence_path": codex_be_path,
                "blocked_evidence_sha256": codex_be_sha,
                "fallback_route": f"{family} (covers {covers} {phase} {role})",
                "re_adjudication_ref": ra_id,
            }
            receipts.append(receipt(
                phase, role, family, provider,
                art_rel, art_sha, txt_rel,
                intent_rel, result_rel, disclosure,
            ))
            queue.append({
                "id": ra_id,
                "artifact_under_judgment": art_rel,
                "blocked_family_ref": covers,
                "reason": (f"{covers} {phase} {role} slot covered by "
                           f"{family} fallback under FW-DEFICIENCY-001"),
                "rerun_trigger": f"{covers} CLI access restored",
                "owner": "Jonathan Oh",
                "priority": "normal",
                "status": "pending",
            })
        return receipts, queue

    def build_orchestrator_artifacts(fixture_id, *, re_adjudication_ref=None):
        suffix = f"-{fixture_id}"
        d3_path = ART / f"{DELIV}-D.3-verdict{suffix}.md"
        d4_path = ART / f"{DELIV}-D.4-fix-summary{suffix}.md"
        d6_path = ART / f"{DELIV}-D.6-orchestrator-gate{suffix}.md"
        d3_sha = write(d3_path, oa_body("D.3", "canonical-consolidator", AUTHOR_FAMILY))
        d4_sha = write(d4_path, oa_body("D.4", "fix-author", AUTHOR_FAMILY))
        d6_table = [
            (f"{DELIV}-D.3-verdict", d3_sha),
            (f"{DELIV}-D.4-fix-summary", d4_sha),
        ]
        d6_sha = write(d6_path, oa_body(
            "D.6", "final-approval", AUTHOR_FAMILY, body_sha_table=d6_table))

        rel = lambda p: f"{REPO_REL}/artifacts/{p.name}"
        return [
            orchestrator_artifact(
                f"{fixture_id}-D.3", "D.3", "canonical-consolidator", AUTHOR_FAMILY,
                rel(d3_path), d3_sha,
                template_id="06-meta-consolidator", template_version="1.0.0",
                re_adjudication_ref=re_adjudication_ref),
            orchestrator_artifact(
                f"{fixture_id}-D.4", "D.4", "fix-author", AUTHOR_FAMILY,
                rel(d4_path), d4_sha,
                template_id="14-fix-summary", template_version="1.0.0"),
            orchestrator_artifact(
                f"{fixture_id}-D.6", "D.6", "final-approval", AUTHOR_FAMILY,
                rel(d6_path), d6_sha,
                template_id="07-final-approval-gate", template_version="1.0.0",
                re_adjudication_ref=re_adjudication_ref),
        ]

    def write_fixture(fixture_id, *, summary, d5_family, d5_provider,
                      add_ra_ref, cross_provider_d2=False):
        slots = slots_for(d5_family, d5_provider,
                          cross_provider_d2=cross_provider_d2)
        # In cross-provider mode the gemini D.2 adversarial receipt
        # covers the blocked gpt slot, not codex. The gemini D.2 peer
        # receipt IS the expected family; pointing its disclosure at
        # codex is a harmless decoration but conventional.
        if cross_provider_d2:
            covers_map = {
                ("D.2", "alignment"): "codex",
                ("D.2", "adversarial"): "gpt",
            }
        else:
            covers_map = {}
        receipts, queue = build_receipts(fixture_id, slots, covers_map)
        ra_ref = None
        if add_ra_ref:
            # Use the codex D.5-verifier queue entry as the resolving
            # target. The orchestrator-artifact re-adjudication concern
            # (claude-opus + claude-sonnet provider overlap) and the
            # codex D.5 dispatch concern share the same artifact
            # under judgment: the D.5 verifier slot.
            ra_ref = f"ra-codex-D.5-verifier-{fixture_id}"
        oas = build_orchestrator_artifacts(fixture_id,
                                           re_adjudication_ref=ra_ref)
        inv = {
            "schema_version": 3,
            "deliverable_id": DELIV,
            "receipts": receipts,
            "orchestrator_artifacts": oas,
        }
        (HERE / f"receipts-v196-{fixture_id}.yaml").write_text(
            yaml.safe_dump(inv, sort_keys=False))
        inv_path = f"{REPO_REL}/receipts-v196-{fixture_id}.yaml"
        m = manifest_body(
            id_=DELIV,
            summary=summary,
            model_assignments=default_model_assignments(
                d5_family, cross_provider_d2=cross_provider_d2),
            inventory_path=inv_path,
            harness_blocked_families=codex_blockage(
                codex_be_path, codex_be_sha, include_gpt=cross_provider_d2),
            re_adjudication_queue=queue,
        )
        (HERE / f"manifest-v196-{fixture_id}.yaml").write_text(
            yaml.safe_dump(m, sort_keys=False))

    # =================================================================
    # FIXTURE 1: provider-equality-fires-without-ref
    # claude-opus + claude-sonnet D.5 (same provider). No
    # re_adjudication_ref on orchestrator artifacts. Verifier MUST fail
    # with orchestrator-artifact-re-adjudication-missing under
    # manifest_version 1.9.6's provider-equality rule.
    # =================================================================
    write_fixture(
        "provider-equality-fires-without-ref",
        summary=("v1.9.6 AC #1: claude-opus orchestrator + claude-sonnet D.5 "
                 "verifier (same provider) without re_adjudication_ref MUST "
                 "fail under provider-equality."),
        d5_family="claude-sonnet",
        d5_provider="claude",
        add_ra_ref=False,
    )

    # =================================================================
    # FIXTURE 2: provider-equality-passes-with-ref
    # Same setup as #1 but orchestrator artifacts carry
    # re_adjudication_ref pointing at a resolving queue entry. Verifier
    # MUST exit 0.
    # =================================================================
    write_fixture(
        "provider-equality-passes-with-ref",
        summary=("v1.9.6 AC #2: claude-opus orchestrator + claude-sonnet D.5 "
                 "verifier (same provider) WITH a resolving "
                 "re_adjudication_ref passes."),
        d5_family="claude-sonnet",
        d5_provider="claude",
        add_ra_ref=True,
    )

    # =================================================================
    # FIXTURE 3: cross-provider-no-rule-fire
    # claude-opus + gemini D.5 (different provider). Rule does NOT
    # fire. Verifier MUST exit 0 even without re_adjudication_ref.
    # =================================================================
    write_fixture(
        "cross-provider-no-rule-fire",
        summary=("v1.9.6 AC #3: claude-opus orchestrator + all-gemini D.2/D.5 "
                 "receipts (cross-provider). Provider-equality rule does NOT "
                 "fire; re_adjudication_ref is not required."),
        d5_family="gemini",
        d5_provider="gemini",
        add_ra_ref=False,
        cross_provider_d2=True,
    )

    n_manifests = len(list(HERE.glob("manifest-v196-*.yaml")))
    n_receipts = len(list(HERE.glob("receipts-v196-*.yaml")))
    print(f"v1.9.6 fixtures built: {n_manifests} manifests, {n_receipts} receipts files.")


if __name__ == "__main__":
    build()
