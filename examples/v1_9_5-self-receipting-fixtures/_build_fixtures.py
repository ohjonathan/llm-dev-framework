#!/usr/bin/env python3
"""Build the v1.9.5 framework-slice self-receipting fixture set.

Mirrors the v1.8 `v191-issue-28-fallback-fixture` shape:
  - ALL receipts are provider_limited_fallback (no strict-P3 candidates),
    so receipts route through the in-process fallback provenance check
    in verify-lifecycle.sh and never invoke verify-family-dispatch.sh
    (which expects a different intent/result envelope).
  - ONE dispatch-intent + dispatch-result file per receipt (matching the
    v1.8 per-receipt pattern, root keys `intents:` / `results:`).
  - Adds v1.9.5's new top-level `orchestrator_artifacts[]` array to each
    inventory (v3 schema).

Usage: python3 examples/v1_9_5-self-receipting-fixtures/_build_fixtures.py
"""

import hashlib
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
ART = HERE / "artifacts"
BE = HERE / "blockage-evidence"

DELIV = "v1-9-5-fixture-framework-slice"
REPO_REL = "examples/v1_9_5-self-receipting-fixtures"

# Author family — claude-opus mirrors v1.8; the receipts' covering
# families (claude-sonnet) differ from the author, so author-family
# exclusion is satisfied.
AUTHOR_FAMILY = "claude-opus"

# Required model_assignments. codex is the blocked family covered by
# claude-sonnet / gemini fallback receipts. The verifier slot (D.5)
# defaults to codex (blocked); the same-family fixture overrides to
# claude-sonnet at the same provider as the author (claude).
DEFAULT_MODEL_ASSIGNMENTS = [
    {"phase": "A", "assignments": {AUTHOR_FAMILY: "spec-author"}},
    {"phase": "C", "assignments": {AUTHOR_FAMILY: "implementation-author"}},
    {"phase": "B.1", "assignments": {
        "claude-sonnet": "peer",
        "gemini": "alignment",
        "codex": "adversarial",
    }},
    {"phase": "D.2", "assignments": {
        "claude-sonnet": "peer",
        "gemini": "alignment",
        "codex": "adversarial",
    }},
    {"phase": "D.5", "assignments": {"codex": "verifier"}},
    {"phase": "E", "assignments": {AUTHOR_FAMILY: "retro"}},
]


def write(path: Path, body: str) -> str:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(body)
    return hashlib.sha256(body.encode()).hexdigest()


def fm(phase, role, family, *, fallback=False):
    flag_lines = []
    if fallback:
        flag_lines.append("provider_limited_fallback: true")
        flag_lines.append("canonical_p3_evidence: false")
    flags = ("\n" + "\n".join(flag_lines)) if flag_lines else ""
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
        f"## Summary\nApprove. Self-contained fixture for v1.9.5 self-receipting.\n\n"
        f"## Verdict\napprove\n"
    )
    return body


def transcript_body(phase, role, family):
    return f"# raw transcript fixture — {DELIV}-{phase}-{family}-{role}\ncompleted: 1 dispatch\n"


def orchestrator_artifact_body(phase, role, author_family, *, body_sha_table=None):
    role_label = {
        "canonical-consolidator": "Canonical verdict",
        "fix-author": "Fix summary",
        "final-approval": "Final-approval gate",
    }[role]
    # Reuse the same frontmatter helper; for orchestrator artifacts the
    # `family` slot semantically holds the author_family.
    body = fm(phase, role, author_family)
    body += (
        f"\n# {role_label} — {DELIV} {phase}\n\n"
        f"## Summary\nOrchestrator-authored decision artifact (fixture).\n"
    )
    if body_sha_table:
        body += "\n## Mechanical backing (orchestrator_artifact sha index)\n\n"
        body += "| artifact_id | sha256 |\n|---|---|\n"
        for label, sha in body_sha_table:
            body += f"| {label} | {sha} |\n"
    return body


def receipt(phase, role, family, provider, art_path, art_sha,
            txt_path, txt_sha, intent_path, result_path, disclosure):
    """All receipts in this fixture set are provider_limited_fallback.
    XOR with strict_p3_candidate is enforced by the schema (one must
    be true, not both)."""
    return {
        "run_id": f"{DELIV}-{phase}-{family}-{role}",
        "deliverable_id": DELIV,
        "phase": phase,
        "role": role,
        "family": family,
        "provider": provider,
        "template_id": "fixture-template",
        "template_version": "1.0.0",
        "prompt_sha256": hashlib.sha256(
            f"{DELIV}-{phase}-{family}-{role}-prompt".encode()
        ).hexdigest(),
        "input_artifact_sha256": hashlib.sha256(f"{phase}-input".encode()).hexdigest(),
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
                          *, input_refs=None, template_id=None,
                          template_version=None, re_adjudication_ref=None,
                          counts_toward_strict_p3=False):
    oa = {
        "artifact_id": artifact_id,
        "phase": phase,
        "role": role,
        "author_family": author_family,
        "output_artifact_path": output_artifact_path,
        "output_artifact_sha256": output_artifact_sha256,
        "counts_toward_strict_p3": counts_toward_strict_p3,
    }
    if template_id:
        oa["template_id"] = template_id
    if template_version:
        oa["template_version"] = template_version
    if input_refs is not None:
        oa["input_refs"] = input_refs
    if re_adjudication_ref is not None:
        oa["re_adjudication_ref"] = re_adjudication_ref
    return oa


def write_per_receipt_dispatch(fixture_id, phase, role, family, provider,
                               art_path, art_sha, txt_path,
                               prompt_sha, started_at, ended_at):
    """Emit one dispatch-intent.yaml + dispatch-result.yaml for the
    receipt. Root keys are `intents:` / `results:` (mirrors v1.8
    per-receipt pattern). Returns (intent_repo_path, result_repo_path)."""
    dispatch_id = f"{DELIV}-{phase}-{family}-{role}"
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
            "started_at": started_at,
            "ended_at": ended_at,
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


def write_inventory(path: Path, deliverable_id: str, receipts: list,
                    *, orchestrator_artifacts=None):
    inv = {
        "schema_version": 3,
        "deliverable_id": deliverable_id,
        "receipts": receipts,
    }
    if orchestrator_artifacts:
        inv["orchestrator_artifacts"] = orchestrator_artifacts
    path.write_text(yaml.safe_dump(inv, sort_keys=False))


# ---------------------------------------------------------------------------
# Manifest body factory
# ---------------------------------------------------------------------------

PLR_EXC = {
    "scope": "v1.9.5 self-receipting fixture (codex blocked at peer/adversarial/verifier)",
    "strict_p3_roles_unsatisfied": ["peer", "alignment", "adversarial", "verifier"],
    "fallback_roles_used": ["peer", "alignment", "adversarial", "verifier"],
    "evidence_type": "framework_fallback_evidence",
    "strict_p3_certified": False,
    "authorization_ref": "synthetic fixture authorization: not real authorization",
    "caveat_text": ("Strict P3 is not certified for this fixture; "
                    "provider-limited fallback is warning-only and "
                    "cannot be marketed as strict closure."),
}


def manifest_body(*, id_, summary,
                  model_assignments=None,
                  inventory_path=None,
                  harness_blocked_families=None,
                  provider_limited_review_exception=None,
                  p3_exception=None,
                  re_adjudication_queue=None):
    if model_assignments is None:
        model_assignments = DEFAULT_MODEL_ASSIGNMENTS
    m = {
        "manifest_version": "1.9.5",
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
    }
    if inventory_path:
        m["lifecycle_receipt_inventory_path"] = inventory_path
    if harness_blocked_families:
        m["harness_blocked_families"] = harness_blocked_families
        m["fallback_evidence_mode"] = "provider_limited_fallback"
    if provider_limited_review_exception:
        m["provider_limited_review_exception"] = provider_limited_review_exception
    if p3_exception:
        m["p3_exception"] = p3_exception
    if re_adjudication_queue is not None:
        m["re_adjudication_queue"] = re_adjudication_queue
    return m


# ---------------------------------------------------------------------------
# Build
# ---------------------------------------------------------------------------

def build():
    ART.mkdir(parents=True, exist_ok=True)
    BE.mkdir(parents=True, exist_ok=True)

    # ----- Blockage evidence -----
    codex_be = BE / "codex-exec-blocked.txt"
    codex_be_sha = write(codex_be, (
        "Codex CLI dispatch blocked by host sandbox classifier.\n"
        "Synthetic fixture evidence for v1.9.5 self-receipting tests.\n"
    ))
    codex_be_path = f"{REPO_REL}/blockage-evidence/codex-exec-blocked.txt"

    # Standard codex blockage (shared across fixtures).
    def codex_blockage():
        return [{
            "family": "codex",
            "provider": "openai",
            "affected_phases": ["B.1", "D.2", "D.5"],
            "blockage_category": "harness_blocked",
            "blockage_evidence_path": codex_be_path,
            "blockage_evidence_sha256": codex_be_sha,
            "first_observed": "2026-05-23T00:00:00Z",
            "retry_policy": "three retries with 30s/2m/5m backoff; harness refuses each time",
            "fallback_route": "claude-sonnet (same-provider; warning-only)",
            "re_adjudication_owner": "Jonathan Oh",
        }]

    # Common re_adjudication queue (matches refs the fallback_disclosure
    # blocks point at).
    def queue_entry(qid, art_under, phase, role, family):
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

    # ----- Per-receipt artifact + transcript + dispatch generation -----
    # Each fixture has its own per-receipt set of files so mutations
    # (e.g., corrupt hash, omit D.6) don't interfere across fixtures.

    # The receipt set is the same across most fixtures: B.1 peer +
    # alignment + adversarial, D.2 peer + alignment + adversarial, D.5
    # verifier. All fallback. Covering families:
    #   peer:           claude-sonnet (covers codex peer)
    #   alignment:      gemini (canonical-ish but flagged fallback for uniformity)
    #   adversarial:    claude-sonnet (covers codex adversarial)
    #   verifier:       claude-sonnet (covers codex verifier)
    DEFAULT_SLOTS = [
        ("B.1", "peer",        "claude-sonnet", "claude"),
        ("B.1", "alignment",   "gemini",        "gemini"),
        ("B.1", "adversarial", "claude-sonnet", "claude"),
        ("D.2", "peer",        "claude-sonnet", "claude"),
        ("D.2", "alignment",   "gemini",        "gemini"),
        ("D.2", "adversarial", "claude-sonnet", "claude"),
        ("D.5", "verifier",    "claude-sonnet", "claude"),
    ]

    def build_receipts_for_fixture(fixture_id, slots=None):
        """Generate artifact/transcript/dispatch files and the receipts
        list for the fixture. Returns (receipts_list, queue_entries)."""
        if slots is None:
            slots = DEFAULT_SLOTS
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
            prompt_sha = hashlib.sha256(
                f"{DELIV}-{phase}-{family}-{role}-prompt".encode()
            ).hexdigest()
            intent_rel, result_rel = write_per_receipt_dispatch(
                fixture_id, phase, role, family, provider,
                art_rel, art_sha, txt_rel, prompt_sha,
                "2026-05-23T00:00:00Z", "2026-05-23T00:00:30Z")
            ra_id = f"ra-codex-{phase}-{role}-{fixture_id}"
            disclosure = {
                "blocked_family_ref": "codex",
                "blocked_evidence_path": codex_be_path,
                "blocked_evidence_sha256": codex_be_sha,
                "fallback_route": f"{family} (covers codex {phase} {role})",
                "re_adjudication_ref": ra_id,
            }
            receipts.append(receipt(
                phase, role, family, provider,
                art_rel, art_sha, txt_rel, "",
                intent_rel, result_rel, disclosure,
            ))
            queue.append(queue_entry(ra_id, art_rel, phase, role, family))
        return receipts, queue

    def build_orchestrator_artifacts(fixture_id, *,
                                     d6_cites_bad_sha=False,
                                     omit_d6=False,
                                     bad_oa_hash=False,
                                     counts_toward_strict_p3_true=False):
        suffix = f"-{fixture_id}"
        d3_path = ART / f"{DELIV}-D.3-verdict{suffix}.md"
        d4_path = ART / f"{DELIV}-D.4-fix-summary{suffix}.md"
        d6_path = ART / f"{DELIV}-D.6-orchestrator-gate{suffix}.md"
        d3_sha = write(d3_path, orchestrator_artifact_body(
            "D.3", "canonical-consolidator", AUTHOR_FAMILY))
        d4_sha = write(d4_path, orchestrator_artifact_body(
            "D.4", "fix-author", AUTHOR_FAMILY))
        d6_table = [
            (f"{DELIV}-D.3-verdict", d3_sha),
            (f"{DELIV}-D.4-fix-summary", d4_sha),
        ]
        d6_sha = write(d6_path, orchestrator_artifact_body(
            "D.6", "final-approval", AUTHOR_FAMILY, body_sha_table=d6_table))

        if d6_cites_bad_sha:
            bad_table = [
                (f"{DELIV}-D.3-verdict", "0" * 64),
                (f"{DELIV}-D.4-fix-summary", d4_sha),
            ]
            d6_path.write_text(orchestrator_artifact_body(
                "D.6", "final-approval", AUTHOR_FAMILY,
                body_sha_table=bad_table))

        rel = lambda p: f"{REPO_REL}/artifacts/{p.name}"
        oas = []
        oas.append(orchestrator_artifact(
            f"{fixture_id}-D.3", "D.3", "canonical-consolidator", AUTHOR_FAMILY,
            rel(d3_path), d3_sha,
            template_id="06-meta-consolidator", template_version="1.0.0"))
        oas.append(orchestrator_artifact(
            f"{fixture_id}-D.4", "D.4", "fix-author", AUTHOR_FAMILY,
            rel(d4_path), d4_sha,
            template_id="14-fix-summary", template_version="1.0.0"))
        if not omit_d6:
            oa_d6 = orchestrator_artifact(
                f"{fixture_id}-D.6", "D.6", "final-approval", AUTHOR_FAMILY,
                rel(d6_path), d6_sha,
                template_id="07-final-approval-gate", template_version="1.0.0")
            if counts_toward_strict_p3_true:
                oa_d6["counts_toward_strict_p3"] = True
            if bad_oa_hash:
                oa_d6["output_artifact_sha256"] = "1" * 64
            oas.append(oa_d6)
        return oas

    def build_fixture(f_id, *, summary, oa_options=None,
                      mutate_receipts=None, slots=None,
                      extra_manifest=None, omit_inventory=False,
                      v3_bypass=None):
        """v3_bypass (PR #36 P1 round-2 regression fixtures): when set
        to one of {'omit', 'empty', 'malformed'}, the inventory file
        carries `schema_version: 3` but mutates `orchestrator_artifacts`
        to test the new fail-closed guard:
          - 'omit': field is absent entirely
          - 'empty': field is `[]`
          - 'malformed': field is `'not-a-list'` (string scalar)
        The verifier MUST reject with diagnostic
        `orchestrator-artifact-required-under-v3`."""
        receipts, queue = build_receipts_for_fixture(f_id, slots=slots)
        if mutate_receipts:
            mutate_receipts(receipts)
        if not omit_inventory:
            oas = build_orchestrator_artifacts(f_id, **(oa_options or {}))
            inv_dict = {
                "schema_version": 3,
                "deliverable_id": DELIV,
                "receipts": receipts,
                "orchestrator_artifacts": oas,
            }
            if v3_bypass == "omit":
                inv_dict.pop("orchestrator_artifacts", None)
            elif v3_bypass == "empty":
                inv_dict["orchestrator_artifacts"] = []
            elif v3_bypass == "malformed":
                inv_dict["orchestrator_artifacts"] = "not-a-list"
            (HERE / f"receipts-v195-{f_id}.yaml").write_text(
                yaml.safe_dump(inv_dict, sort_keys=False))
            inv_path = f"{REPO_REL}/receipts-v195-{f_id}.yaml"
        else:
            inv_path = None
        mb_kwargs = dict(
            id_=DELIV,
            summary=summary,
            inventory_path=inv_path,
            harness_blocked_families=codex_blockage(),
            provider_limited_review_exception=PLR_EXC,
            re_adjudication_queue=queue,
        )
        if extra_manifest:
            mb_kwargs.update(extra_manifest)
        m = manifest_body(**mb_kwargs)
        (HERE / f"manifest-v195-{f_id}.yaml").write_text(
            yaml.safe_dump(m, sort_keys=False))

    # ============================================================
    # FIXTURE 1: self-receipted-pass — AC #1 + AC #5
    # ============================================================
    build_fixture(
        "self-receipted-pass",
        summary=("v1.9.5 PASS fixture: framework slice with v3 inventory "
                 "(orchestrator_artifacts D.3/D.4/D.6) discharges review_pending "
                 "under --mode provider-limited-fallback. AC #1 + AC #5."),
    )

    # ============================================================
    # FIXTURE 2: no-inventory-review-pending — AC #2
    # ============================================================
    build_fixture(
        "no-inventory-review-pending",
        summary=("v1.9.5 AC #2: framework slice WITHOUT "
                 "lifecycle_receipt_inventory_path stays review_pending."),
        omit_inventory=True,
    )

    # ============================================================
    # FIXTURE 3: same-family-non-strict — AC #3
    # The fixture is structurally identical to the pass case; the
    # AC #3 assertion is that strict-P3 mode REFUSES certification
    # even when orchestrator_artifacts are present and valid
    # (provider-limited-fallback mode passes; strict-P3 mode does not).
    # ============================================================
    # Same-family override: D.5 verifier uses claude-sonnet (same provider
    # as author claude-opus), so strict-P3 would reject under author-
    # family-exclusion / cross-provider-adversarial rules.
    SAME_FAMILY_ASSIGNMENTS = list(DEFAULT_MODEL_ASSIGNMENTS)
    SAME_FAMILY_ASSIGNMENTS[4] = {"phase": "D.5", "assignments": {"claude-sonnet": "verifier"}}
    build_fixture(
        "same-family-non-strict",
        summary=("v1.9.5 AC #3: same-family D.5 (claude-sonnet, same provider "
                 "as author claude-opus) — strict-P3 must refuse certification "
                 "even with full orchestrator_artifacts."),
        extra_manifest={"model_assignments": SAME_FAMILY_ASSIGNMENTS},
    )

    # ============================================================
    # FIXTURE 4: bad-receipt-hash — AC #4 receipt branch
    # ============================================================
    def _corrupt_d2_peer(rs):
        for r in rs:
            if r["phase"] == "D.2" and r["role"] == "peer":
                r["output_artifact_sha256"] = "2" * 64
                return
    build_fixture(
        "bad-receipt-hash",
        summary="v1.9.5 AC #4: receipt-side bad hash fails closed.",
        mutate_receipts=_corrupt_d2_peer,
    )

    # ============================================================
    # FIXTURE 5: bad-orchestrator-artifact-hash — AC #4 orch branch
    # ============================================================
    build_fixture(
        "bad-orchestrator-artifact-hash",
        summary=("v1.9.5 AC #4: orchestrator_artifact bad hash fails with "
                 "orchestrator-artifact-hash-mismatch."),
        oa_options={"bad_oa_hash": True},
    )

    # ============================================================
    # FIXTURE 6: missing-orchestrator-d6 — AC #5 negative
    # ============================================================
    build_fixture(
        "missing-orchestrator-d6",
        summary=("v1.9.5 AC #5 negative: missing D.6 orchestrator_artifact "
                 "fails with orchestrator-artifact-tuple-missing."),
        oa_options={"omit_d6": True},
    )

    # ============================================================
    # FIXTURE 7: d6-cites-bad-sha — AC #5 mechanical enforcement
    # ============================================================
    build_fixture(
        "d6-cites-bad-sha",
        summary=("v1.9.5 AC #5 mechanical: D.6 body cites a sha that does not "
                 "match the orchestrator_artifact declaration; verifier hash "
                 "check also fails."),
        oa_options={"d6_cites_bad_sha": True},
    )

    # ============================================================
    # FIXTURE 8: strict-p3-rejects-counts-toward-true — defensive constant
    # ============================================================
    build_fixture(
        "strict-p3-rejects-counts-toward-true",
        summary=("v1.9.5 defensive constant: orchestrator_artifact with "
                 "counts_toward_strict_p3: true hard-fails with "
                 "orchestrator-artifact-strict-p3-claim-rejected."),
        oa_options={"counts_toward_strict_p3_true": True},
    )

    # FIXTURE 9 (--allow-warn-v3-legacy-p3-exception) deferred to
    # v1.9.6. Its strict-P3 path requires verify-family-dispatch.sh-
    # shaped dispatch files that aren't worth building solely for the
    # legacy-compat regression guard. v1.9.5 retro records this gap;
    # v1.9.6 candidate carries the regression guard forward.

    # ============================================================
    # FIXTURE 9: v3-missing-orchestrator-artifacts (P1 round-2)
    # ============================================================
    # PR #36 round-2 adopter-review P1 closure. A v3 inventory that
    # omits orchestrator_artifacts entirely must fail closed with
    # `orchestrator-artifact-required-under-v3`. Pre-fix this bypass
    # let v3 inventories certify provider_limited_fallback_complete
    # via receipts-only fallback, defeating the convention's
    # load-bearing claim.
    build_fixture(
        "v3-missing-orchestrator-artifacts",
        summary=("v1.9.5 P1 round-2: v3 inventory that OMITS "
                 "orchestrator_artifacts must fail closed with "
                 "orchestrator-artifact-required-under-v3."),
        v3_bypass="omit",
    )

    # ============================================================
    # FIXTURE 10: v3-empty-orchestrator-artifacts (P1 round-2)
    # ============================================================
    # PR #36 round-2 P1 closure: empty list bypass.
    build_fixture(
        "v3-empty-orchestrator-artifacts",
        summary=("v1.9.5 P1 round-2: v3 inventory with EMPTY "
                 "orchestrator_artifacts: [] must fail closed with "
                 "orchestrator-artifact-required-under-v3."),
        v3_bypass="empty",
    )

    # ============================================================
    # FIXTURE 11: v3-malformed-orchestrator-artifacts (P1 round-2)
    # ============================================================
    # PR #36 round-2 P1 closure: non-list value bypass.
    build_fixture(
        "v3-malformed-orchestrator-artifacts",
        summary=("v1.9.5 P1 round-2: v3 inventory with MALFORMED "
                 "orchestrator_artifacts (non-list value) must fail "
                 "closed with orchestrator-artifact-required-under-v3."),
        v3_bypass="malformed",
    )

    n_manifests = len(list(HERE.glob("manifest-v195-*.yaml")))
    n_receipts = len(list(HERE.glob("receipts-v195-*.yaml")))
    print(f"v1.9.5 fixtures built: {n_manifests} manifests, {n_receipts} receipts files.")


if __name__ == "__main__":
    build()
