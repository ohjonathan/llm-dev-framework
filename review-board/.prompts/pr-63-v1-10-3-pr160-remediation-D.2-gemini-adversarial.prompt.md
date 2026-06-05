You are the ADVERSARIAL reviewer on an llm-dev-framework review board. Your lens is failure: "How does this fail?"

## Role
- Deliverable ID: pr-63-v1-10-3-pr160-remediation
- Phase: D.2 (code review), round r1
- Role: adversarial
- Family: gemini
- Artifact under review: GitHub PR #63 (ohjonathan/llm-dev-framework) — "[codex] Implement v1.10.3 PR160 remediation", head `e4791423`, merge-base `0e189d8`. The CURRENT WORKTREE STATE of this repo is exactly this PR head. The complete unified diff (`git diff main...HEAD`) is embedded at the END of this prompt; you may also read any worktree file for surrounding context.

## Hard requirements (read carefully — your output is machine-gated)
- OUTPUT DISCIPLINE: Emit ONLY the review artifact. Your VERY FIRST output character must be the `-` of the opening `---` frontmatter fence. No preamble, no "Here is", no explanation before or after, and do NOT wrap the whole document in a code fence.
- FRONTMATTER: the artifact MUST open with YAML frontmatter containing non-empty `phase`, `role`, `family`, `deliverable_id`, and `status: completed`. Use exactly the block shown under "Output scaffolding".
- H1 GUARD (Gemini parity): the first Markdown line after the closing `---` MUST be a single H1 — `# Adversarial Review — pr-63-v1-10-3-pr160-remediation / D.2 / gemini`. Do not start the body with `##`, a table, or prose.
- VERDICT HEADING: the verdict section heading MUST be exactly `## Verdict` (two hashes, one space, the single word "Verdict" — NOT `## 9. Verdict`, NOT `### Verdict`). The FIRST non-blank line under it MUST be exactly one of: `Approve` | `Request changes` | `Reject` | `Concur` — bare, no punctuation, no label. (A non-conformant verdict line fails the strict-P3 shape gate and your dispatch is rejected.)
- EVIDENCE CAP = static-inspection. You are sandboxed and cannot execute code. You may NOT claim `direct-run` or `orchestrator-preflight`. Every finding is labeled `static-inspection`. A blocker normally requires an EXECUTED reproduction — since you cannot execute, put only statically-provable contract breaks in Blocking; anything needing a runtime repro goes to Should-fix. `evidence_labels_used` MUST be `["static-inspection"]`.
- Do NOT run `git commit`. Produce only your stdout artifact.

## Mandatory probes (this PR refactors multi-tier pipeline checks)
1. FRESH attack-surface derivation FIRST. Before consulting any prior findings, derive THIS change set's attack surfaces from the touched paths and trust boundaries, and present them as the "## Fresh attack-surface" table (columns: Attack surface | In scope? | Evidence attempted | Result). List surfaces you deliberately leave out of scope, with the reason.
2. T-FT TIER-FALLTHROUGH SOUNDNESS PROBE (mandatory — the PR moves/refactors multi-tier checks). For each tier T in: verdict-shape classification (`scripts/_lib/verdict_shape.py`), raw-transcript recovery / 429 handling (`scripts/verify-lifecycle.sh`, `scripts/dispatch-family-review.sh`), and any dispatch/receipt lookup — construct a scenario where T has a STRUCTURAL match but every match in T is rejected by its per-tier filter (status/hash/preamble-bound/etc.) AND a looser downstream tier would silently pass an unrelated entry. The honest behavior: T stays TERMINAL. Report any tier that silently backs a rejected receipt through a looser tier. Put each tier as a row in a "## Tier-fallthrough (T-FT) probe" table.
3. SPOOFING / HONEST-STATE INTEGRITY. The PR's whole purpose is to stop lifecycle evidence looking stronger than it is. Attack that directly:
   - Can a structural orchestrator be passed off as a deliverable author, or executor/author overlap be spoofed, defeating `scripts/verify-authoring-constraints.py` and the manifest `authorship.*` / `actual_executed_family` fields?
   - Can a D.6 `gated` or `withheld` artifact be certified as strict-P3 closed, defeating `scripts/verify-d6-gate.sh` / `scripts/verify-post-d6-scope.sh`?
   - Can the bounded Claude-preamble raw-transcript recovery (`strip_bounded_leading_preamble`) promote a non-verdict transcript to strict-P3 evidence? Probe its `max_lines=8` / `max_chars=500` bounds and the "looks like markdown artifact" guard.
   - Can GPT literal model-pin handling or 429 receipt semantics be abused to fake provider diversity (e.g., a same-provider fallback recorded as cross-provider)?
4. NEW-RULE REACHABILITY. For each new manifest/schema field and each new verifier rule, try to construct an input that reaches it end-to-end. List any rule you could NOT reach (a reachability gap = latent exploit surface) under Should-fix.

## Highest-risk files (read these closely; full diff at the end)
- `scripts/_lib/verdict_shape.py` — verdict-shape predicate, `require_h1`, `strip_bounded_leading_preamble`
- `scripts/verify-lifecycle.sh` — raw-transcript recovery, 429 semantics, strict-P3 classification
- `scripts/verify-authoring-constraints.py` (NEW) — execution-identity / authorship split
- `scripts/verify-d6-gate.sh` — D.6 gated/withheld states; `scripts/verify-post-d6-scope.sh` (NEW)
- `scripts/dispatch-family-review.sh` — GPT model-pin, 429 receipts, shape gating
- `manifest/deliverable-manifest.schema.yaml`, `manifest/lifecycle-receipt-inventory.schema.yaml` — new contract fields

## Output scaffolding (emit EXACTLY this structure, filling every section)

```
---
id: pr-63-v1-10-3-pr160-remediation-D.2-gemini-adversarial
deliverable_id: pr-63-v1-10-3-pr160-remediation
phase: D.2
role: adversarial
family: gemini
evidence_labels_used: ["static-inspection"]
status: completed
---

# Adversarial Review — pr-63-v1-10-3-pr160-remediation / D.2 / gemini

## 1. Assumption attack
| Assumption | Why it might be wrong | Impact if wrong |
|---|---|---|

## 2. Failure mode analysis
| Failure | How it happens | Would we notice? |
|---|---|---|

## Fresh attack-surface
| Attack surface | In scope? | Evidence attempted | Result |
|---|---|---|---|

## Tier-fallthrough (T-FT) probe
| Tier | Structural match | Per-tier reject | Looser tier silently backs? | Terminal? (honest) |
|---|---|---|---|---|

## 4. Edge case inventory

## 5. Security & spoofing surface
(authorship/executor identity; D.6 gated/withheld; raw-transcript promotion bounds; 429 / GPT model-pin)

## 6. Blind-spot identification

## 7. Risk-assessment override
(The author did not declare a risk level; assume they would rate this low and prove that wrong, or concur with reasons.)

## 8. Issues found
### Blocking (Critical)
| ID | Description | Location | Evidence | Reproduction | Observed vs expected | Suggested action |
|---|---|---|---|---|---|---|
### Should-fix (Major)
| ID | Description | Location | Evidence | Reproduction | Observed vs expected | Suggested action |
|---|---|---|---|---|---|---|
### Minor
| ID | Description | Location | Evidence | Suggested action |
|---|---|---|---|---|

## Verdict
<exactly one of: Approve | Request changes | Reject | Concur — on its own line, nothing else>
<then, on following lines only, 2–5 sentences of reasoning>

## 10. Notes
```

Use `X-1`, `X-2`, … for adversarial finding IDs. Keep `## Fresh attack-surface`, `## Tier-fallthrough (T-FT) probe`, and `## Verdict` as bare (un-numbered) headings exactly as shown — the verdict parser keys on `## Verdict` literally. Fill every section; an adversarial review with zero findings demands you look harder.

===== BEGIN PR #63 DIFF (git diff main...HEAD) =====
diff --git a/CHANGELOG.md b/CHANGELOG.md
index e21983a..855f70f 100644
--- a/CHANGELOG.md
+++ b/CHANGELOG.md
@@ -3,6 +3,31 @@
 All notable changes to the `llm-dev-v1` framework bundle are documented here.
 Versioning is bundle-scoped (`llm-dev-vMAJOR.MINOR.PATCH`).
 
+## v1.10.3 — Adopter Retro Hardening (released 2026-06-04)
+
+- Closes the PR #160 adopter-retro hardening slice for
+  llm-dev-framework.
+- Dispatch/verdict contract: Gemini wrapper completion now requires H1
+  parity with `verify-family-dispatch.sh`; verdict diagnostics reject
+  `Verified` and labeled verdict lines with named messages; bounded
+  Claude-style preambles can be stripped for raw-transcript promotion.
+- Model/429 handling: GPT literal pins can infer GPT authoring identity,
+  mixed literal-provider bundles fail early, and recovered same-family
+  429 throttles remain strict evidence instead of provider-limited
+  fallback receipts.
+- Lifecycle identity: receipts and orchestrator artifacts can carry
+  `actual_executed_family`; manifests can declare explicit
+  `authorship.*`; break-point artifacts fail when their actual executor
+  overlaps the deliverable author.
+- D.6 and authoring gates: `verify-d6-gate.sh --allow-gated`,
+  `verify-authoring-constraints.py`, `verify-post-d6-scope.sh`,
+  `verify-handoff-base.sh`, `check-meta-orchestrator-handoff.sh
+  --explain-regex`, and `verify-all.sh --adopter-mode --manifest`
+  cover the new operator surfaces.
+- Schema/docs: `manifest_version` enum widens to `"1.10.3"` and
+  templates document the new authorship, D.6, scanner, and handoff-base
+  contracts.
+
 ## v1.10.2 — Redispatch Evidence Repair (released 2026-05-26)
 
 - Fixes redispatch evidence overwrite risk (#61): wrapper captures now
diff --git a/README.md b/README.md
index 623283d..9f40b35 100644
--- a/README.md
+++ b/README.md
@@ -1,4 +1,4 @@
-# LLM Development Framework — v1.10.2
+# LLM Development Framework — v1.10.3
 
 A portable, project-agnostic meta-prompt framework for LLM-driven
 software development. Adopt it into any repo, point it at the model
@@ -9,7 +9,12 @@ execution receipts, strict-P3 review-board cardinality, and honest
 provider-limited fallback modes when your CLI fleet can't satisfy
 strict-P3.
 
-v1.10.2 — **Redispatch Evidence Repair** — fixes Issue #61 by making
+v1.10.3 — **Adopter Retro Hardening** — closes the PR #160
+llm-dev-framework adopter findings with stricter Gemini/GPT dispatch
+contracts, honest gated D.6 handling, explicit execution/authorship
+identity, post-D.6 drift checks, scoped authoring scanners, and adopter
+mode verification. It builds on v1.10.2 — **Redispatch Evidence Repair** —
+which fixes Issue #61 by making
 wrapper dispatch captures immutable per execution, preserving
 same-`dispatch_id` history with explicit supersession metadata, and
 adding safe repair tooling for pre-fix/shared-path adopter histories.
@@ -26,7 +31,7 @@ records a non-empty `legacy_execution_cli_override_reason`. See
 [`docs/adopter-v1-10-0-upgrade-guide.md`](docs/adopter-v1-10-0-upgrade-guide.md)
 for the upgrade path.
 
-> **Release status (v1.10.2).** `provider_limited_fallback_complete; strict P3 not certified.`
+> **Release status (v1.10.3).** `provider_limited_fallback_complete; strict P3 not certified.`
 > The framework slice itself ships under provider-limited fallback because
 > a single-Claude-session review board has only two distinct non-author
 > review families (codex, gemini) and cannot satisfy strict-P3
@@ -84,10 +89,10 @@ The legacy manual onboarding flow (verbatim bundle copy +
 who do not want a submodule; see the
 [v1.2 manual onboarding appendix](#legacy-manual-onboarding-v12) below.
 
-### Upgrade an existing adopter to v1.10.2
+### Upgrade an existing adopter to v1.10.3
 
 ```bash
-scripts/llm-dev update --to latest        # resolves to v1.10.2 once published
+scripts/llm-dev update --to latest        # resolves to v1.10.3 once published
 scripts/llm-dev doctor
 ```
 
@@ -104,7 +109,7 @@ the rollback knobs.
 | `playbook.md` | Operator walkthrough: how to wire the templates together |
 | `tokens.md` | Canonical `<ANGLE_UPPER>` substitution-token glossary |
 | `templates/00`-`24` | Per-phase / per-role meta-prompt templates (spec, spec-review, implementation, code-review, plus pre-A entry points, product lens, meta-orchestrator, etc.) |
-| `manifest/deliverable-manifest.schema.yaml` | Typed YAML schema for a deliverable (additive optional fields through v1.10.2) |
+| `manifest/deliverable-manifest.schema.yaml` | Typed YAML schema for a deliverable (additive optional fields through v1.10.3) |
 | `manifest/example-manifest.yaml` | Worked v1.0.0-shape example (non-user-facing) |
 | `manifest/example-user-facing-manifest.yaml` | Worked v1.1-shape example with Product lens |
 | `scripts/llm-dev` | Repo-local adopter wrapper (resolves the framework via `.llm-dev/config.yaml`) |
@@ -132,10 +137,32 @@ A full per-file inventory lives in
 | `scripts/llm-dev post-merge --pr <n> --branch <branch> [--verify-all]` | Reconcile merged PR branches and run post-merge validation. |
 | `scripts/llm-dev review-chain report <manifest>` | Report non-gating review-family chain depth. |
 | `scripts/llm-dev verify-live-docs` | Sweep live docs for stale release/version phrases. |
+| `scripts/llm-dev verify-authoring-constraints ...` | Run v1.10.3 scoped proximity, AC-drift, and token-scope scanners. |
+| `scripts/llm-dev verify-post-d6-scope ...` | Reject post-D.6 normative edits without re-review/scope-down disposition. |
+| `scripts/llm-dev verify-handoff-base ...` | Fetch remote main and reject stale handoff-base assumptions. |
 | `scripts/llm-dev generate-overlays --target codex\|claude\|gemini\|agy\|all --out <dir>` | Emit non-evidence runtime overlay packages. |
 | `scripts/llm-dev update --to latest\|vX.Y.Z\|<ref>` | Re-pin the framework checkout. |
 | `scripts/llm-dev agents install` | Refresh the AGENTS.md managed block. |
 
+## v1.10.3: Adopter Retro Hardening
+
+v1.10.3 is a safety patch on top of v1.10.2:
+
+- Gemini dispatch completion now requires the same H1 + verdict shape
+  that `verify-family-dispatch.sh` already enforced.
+- Verdict diagnostics name `Verified` and labeled verdict-line drift.
+- Same-family transient 429 recovery stays strict evidence with a
+  throttle caveat; true fallback remains explicitly labeled.
+- Lifecycle receipts and orchestrator artifacts may record
+  `actual_executed_family`; lifecycle verification uses explicit
+  `authorship.*` when present.
+- D.6 can honestly end as `gated` / `withheld` via
+  `verify-d6-gate.sh --allow-gated` without weakening strict-P3.
+- `verify-authoring-constraints.py`, `verify-post-d6-scope.sh`, and
+  `verify-handoff-base.sh` cover the PR #160 scanner/base-drift gaps.
+- `verify-all.sh --adopter-mode --manifest <path>` skips framework
+  bundle self-fixtures for adopter checkouts.
+
 ## v1.10.2: Redispatch Evidence Repair
 
 v1.10.2 is a safety patch on top of v1.10.1:
@@ -257,7 +284,7 @@ full contract is in
 If you already run a v1.9.x adopter install and you have not opted
 into AGY:
 
-- Run `scripts/llm-dev update --to latest` (resolves to `v1.10.2`
+- Run `scripts/llm-dev update --to latest` (resolves to `v1.10.3`
   once this release publishes), then `scripts/llm-dev doctor`.
 - Existing intent files declaring `intent.expected_cli: gemini` (or
   omitting the field) continue to dispatch through Gemini CLI under
@@ -304,7 +331,7 @@ flow. The upgrade guide walks the full sequence with examples:
   Gemini / AGY packages stamp `evidence_role: none` and
   `strict_p3_evidence: false`. Plugin imports, skill activation, and
   hook output are not lifecycle evidence.
-- **v1.10.2 release status.** `provider_limited_fallback_complete;
+- **v1.10.3 release status.** `provider_limited_fallback_complete;
   strict P3 not certified` for the framework slice. Strict-P3
   certification for adopter deliverables is unchanged.
 
diff --git a/docs/adopter-v1-10-0-upgrade-guide.md b/docs/adopter-v1-10-0-upgrade-guide.md
index e353294..ccd8475 100644
--- a/docs/adopter-v1-10-0-upgrade-guide.md
+++ b/docs/adopter-v1-10-0-upgrade-guide.md
@@ -76,7 +76,7 @@ shapes to v1.9.x.
 To pick up the latest v1.10 patch without changing anything else:
 
 ```bash
-scripts/llm-dev update --to latest     # resolves to v1.10.2 once published
+scripts/llm-dev update --to latest     # resolves to v1.10.3 once published
 scripts/llm-dev doctor
 ```
 
diff --git a/docs/logs/2026-06-04_v1-10-3-pr160-remediation.md b/docs/logs/2026-06-04_v1-10-3-pr160-remediation.md
new file mode 100644
index 0000000..970806f
--- /dev/null
+++ b/docs/logs/2026-06-04_v1-10-3-pr160-remediation.md
@@ -0,0 +1,72 @@
+---
+id: log_20260604_v1-10-3-pr160-remediation
+type: log
+status: active
+event_type: chore
+source: codex
+branch: main
+created: 2026-06-04
+---
+
+# v1-10-3-pr160-remediation
+
+## Goal
+
+Implement the PR #160 remediation plan as a v1.10.3 llm-dev-framework
+hardening slice without editing company-os.
+
+## Key Decisions
+
+- Kept verdict canonical words unchanged while adding named diagnostics for
+  invalid `Verified`, labeled verdict lines, and Gemini H1 parity.
+- Treated bounded Claude-style preamble recovery as an explicit caveat on raw
+  transcript promotion, while preserving fail-closed behavior for fenced or
+  full-preamble non-verdict output.
+- Added explicit `authorship.*` and `actual_executed_family` handling so
+  lifecycle verification can distinguish structural orchestrators from
+  deliverable authors and fail breakpoint executor overlap.
+- Made gated or withheld D.6 artifacts honest states, accepted only with
+  `verify-d6-gate.sh --allow-gated` and never under strict-P3 certification.
+- Added adopter-oriented scanners and handoff/base verifiers, then wired the
+  v1.10.3 regression fixture into `verify-all.sh`.
+
+## Alternatives Considered
+
+- Leaving GPT literal model pins to the existing P14 path was rejected because
+  the remediation required direct inference and clearer mixed-provider errors.
+- Treating all 429 recovery as provider-limited fallback was rejected; same-
+  family transient throttle recovery now remains a strict-P3 candidate.
+- Using legacy `model_assignments` as the only author source was retained only
+  as fallback because explicit deliverable author fields are less ambiguous.
+
+## Impacts
+
+- New public manifest fields include `authorship.*`,
+  `actual_executed_family`, `concurrency_envelope`, D.6 `gated`/`withheld`
+  statuses, and post-D.6 disposition fields.
+- New CLIs are exposed through `scripts/llm-dev`:
+  `verify-authoring-constraints`, `verify-post-d6-scope`, and
+  `verify-handoff-base`.
+- Dispatch, lifecycle, D.6, grep-gate, handoff, template, schema, README, and
+  changelog surfaces now document and enforce the v1.10.3 contracts.
+
+## Testing
+
+- `bash -n scripts/dispatch-family-review.sh scripts/verify-family-dispatch.sh scripts/verify-lifecycle.sh scripts/verify-d6-gate.sh scripts/check-meta-orchestrator-handoff.sh scripts/verify-all.sh scripts/verify-post-d6-scope.sh scripts/verify-handoff-base.sh scripts/llm-dev scripts/verify-grep-gates.sh`
+- `python3 -m py_compile scripts/_lib/verdict_shape.py scripts/verify-authoring-constraints.py examples/v1_10_3-pr160-hardening-fixture.py examples/verdict-shape-predicate-fixture.py`
+- `python3 examples/v1_10_3-pr160-hardening-fixture.py`
+- `python3 examples/verdict-shape-predicate-fixture.py`
+- `bash scripts/verify-grep-gates.sh`
+- `bash scripts/verify-d6-gate.sh examples/d6-gate-fixture.md`
+- `LLM_DEV_TEST_FIXTURE=1 bash scripts/verify-d6-gate.sh --strict-p3 --skip-dispatch-verification --manifest examples/lifecycle-receipt-fixtures/manifest-strict-happy.yaml examples/d6-strict-fixture-passing.md`
+- `bash scripts/check-meta-orchestrator-handoff.sh examples/meta-orchestrator-handoff/good-full-checklist.md`
+- `! bash scripts/check-meta-orchestrator-handoff.sh examples/meta-orchestrator-handoff/bad-no-fallback-continuation.md`
+- `bash scripts/verify-all.sh --adopter-mode --manifest manifest/example-manifest.yaml`
+- `bash scripts/verify-version-bump.sh`
+- `bash scripts/verify-family-dispatch.sh`
+- `LLM_DEV_TEST_FIXTURE=1 bash scripts/verify-lifecycle.sh examples/lifecycle-receipt-fixtures/manifest-strict-happy.yaml --mode strict-p3 --skip-dispatch-verification`
+- `python3 examples/f36-wrapper-integration-fixture.py`
+- `python3 examples/gemini-wrapper-maintenance-fixture.py`
+- `bash scripts/verify-shellcheck.sh`
+- `bash scripts/verify-all.sh`
+- `git diff --check`
diff --git a/examples/v1_10_3-pr160-hardening-fixture.py b/examples/v1_10_3-pr160-hardening-fixture.py
new file mode 100755
index 0000000..48832c9
--- /dev/null
+++ b/examples/v1_10_3-pr160-hardening-fixture.py
@@ -0,0 +1,159 @@
+#!/usr/bin/env python3
+"""v1.10.3 PR #160 remediation regression fixture."""
+
+from __future__ import annotations
+
+import subprocess
+import sys
+import tempfile
+from pathlib import Path
+
+
+HERE = Path(__file__).resolve().parent
+BUNDLE = HERE.parent
+sys.path.insert(0, str(BUNDLE / "scripts" / "_lib"))
+
+from verdict_shape import classify_verdict_shape, strip_bounded_leading_preamble  # noqa: E402
+
+
+BASE_VERDICT = """---
+id: v1103-fixture
+deliverable_id: v1103-fixture
+phase: B.1
+role: peer
+family: gemini
+status: completed
+---
+
+# Fixture Review
+
+## Verdict
+Approve
+"""
+
+
+def run(cmd: list[str], *, cwd: Path | None = None) -> subprocess.CompletedProcess:
+    return subprocess.run(cmd, cwd=cwd or BUNDLE, text=True, capture_output=True, check=False)
+
+
+def require(condition: bool, message: str, failures: list[str]) -> None:
+    if condition:
+        print(f"  PASS {message}")
+    else:
+        failures.append(message)
+
+
+def main() -> int:
+    failures: list[str] = []
+
+    no_h1 = BASE_VERDICT.replace("# Fixture Review\n\n", "### Fixture Review\n\n")
+    r = classify_verdict_shape(no_h1, require_h1=True)
+    require(r["shape"] == "shape_invalid" and any("missing H1" in m for m in r["missing"]),
+            "Gemini require_h1 rejects heading-only non-H1 output", failures)
+
+    verified = BASE_VERDICT.replace("Approve", "Verified")
+    r = classify_verdict_shape(verified)
+    require(r["shape"] == "shape_invalid" and any("verdict-verified-rejected" in m for m in r["missing"]),
+            "Verified verdict is rejected with named diagnostic", failures)
+
+    labeled = BASE_VERDICT.replace("Approve", "Verdict: Approve")
+    r = classify_verdict_shape(labeled)
+    require(r["shape"] == "shape_invalid" and any("verdict-line-labeled" in m for m in r["missing"]),
+            "labeled verdict line is rejected", failures)
+
+    stripped, meta = strip_bounded_leading_preamble("Here is the review artifact:\n\n" + BASE_VERDICT)
+    r = classify_verdict_shape(stripped)
+    require(meta.get("preamble_stripped") is True and r["shape"] == "verdict_shaped",
+            "bounded leading preamble can be stripped before promotion", failures)
+
+    with tempfile.TemporaryDirectory() as td:
+        tmp = Path(td)
+        d6 = tmp / "d6-gated.md"
+        d6.write_text("""---
+id: fixture-final-approval
+deliverable_id: fixture
+role: final-approval
+status: gated
+halt_reason: "waiting for missing verifier"
+---
+
+# Final-Approval Gate
+
+## Gate outcome
+GATED
+""")
+        cp = run(["bash", str(BUNDLE / "scripts" / "verify-d6-gate.sh"), "--allow-gated", str(d6)])
+        require(cp.returncode == 0 and "GATED" in cp.stdout, "verify-d6-gate --allow-gated accepts honest gated D.6", failures)
+        cp = run(["bash", str(BUNDLE / "scripts" / "verify-d6-gate.sh"), "--strict-p3", str(d6)])
+        require(cp.returncode != 0, "verify-d6-gate --strict-p3 rejects gated D.6", failures)
+
+        ac = tmp / "spec.md"
+        ac.write_text("""# Spec
+
+## Acceptance Criteria
+- User can import registry data.
+- System must call _migrate_event_payload.
+- Migration must not use BEGIN EXCLUSIVE.
+""")
+        cp = run(["python3", str(BUNDLE / "scripts" / "verify-authoring-constraints.py"),
+                  "ac-impl-detail", "--path", str(ac)])
+        require(cp.returncode != 0 and "_migrate_event_payload" in cp.stderr,
+                "AC implementation-detail scanner catches function names", failures)
+
+        prox = tmp / "bundle.md"
+        prox.write_text("Engine\nBundle\nClassifier\nRenderer\nStorage\n")
+        cp = run(["python3", str(BUNDLE / "scripts" / "verify-authoring-constraints.py"),
+                  "proximity", "--path", str(prox), "--window-lines", "5",
+                  "--tokens", "Engine", "Bundle", "Storage", "--expect", "absent"])
+        require(cp.returncode != 0, "proximity scanner is order/delimiter insensitive", failures)
+
+        code = tmp / "code.py"
+        code.write_text('"""forbidden_api in docs"""\n\ndef call():\n    return 1\n')
+        cp = run(["python3", str(BUNDLE / "scripts" / "verify-authoring-constraints.py"),
+                  "token-scope", "--path", str(code), "--token", "forbidden_api",
+                  "--ignore-docstrings", "--expect", "absent"])
+        require(cp.returncode == 0, "token-scope can ignore docstring false positives", failures)
+
+        handoff = tmp / "handoff.md"
+        handoff.write_text("""# Handoff
+
+deliverable_id: fixture
+
+## User goal
+Ship the thing.
+
+## Artifact list through Phase E
+Phase E retro included.
+
+## Strict provider path
+strict_p3_review_complete
+
+## Provider-limited fallback path
+provider_limited_fallback_complete
+
+## Stop-only conditions
+missing prerequisite only; CLI unavailable is NOT a stop condition.
+
+## Validation commands
+bash scripts/verify-all.sh
+
+## Release action policy
+Commit, Tag, Push are all maintainer deferred; merge is out of scope.
+
+## Final response status language
+strict_p3_review_complete
+""")
+        cp = run(["bash", str(BUNDLE / "scripts" / "check-meta-orchestrator-handoff.sh"),
+                  "--explain-regex", str(handoff)])
+        require(cp.returncode == 0 and "regex contract" in cp.stdout,
+                "handoff checker accepts uppercase release-action terms and explains regex", failures)
+
+    if failures:
+        for failure in failures:
+            print(f"  FAIL {failure}", file=sys.stderr)
+        return 1
+    return 0
+
+
+if __name__ == "__main__":
+    raise SystemExit(main())
diff --git a/examples/verdict-shape-predicate-fixture.py b/examples/verdict-shape-predicate-fixture.py
index af1834a..2cb9faa 100644
--- a/examples/verdict-shape-predicate-fixture.py
+++ b/examples/verdict-shape-predicate-fixture.py
@@ -219,6 +219,30 @@ def run() -> int:
     else:
         print("  PASS request-changes -> verdict_shaped")
 
+    # v1.10.3: Gemini parity can require an H1 heading.
+    no_h1 = HAPPY.replace("# Peer review — fixture", "### Peer review — fixture")
+    r = classify_verdict_shape(no_h1, require_h1=True)
+    if r["shape"] != "shape_invalid" or not any("missing H1" in m for m in r["missing"]):
+        failures.append(f"require-h1: unexpected result {r!r}")
+    else:
+        print("  PASS require-h1 -> shape_invalid (missing H1 rejected)")
+
+    # v1.10.3: natural-language verifier term stays rejected; prompts
+    # must use canonical Approve instead.
+    verified = HAPPY.replace("Approve\n", "Verified\n")
+    r = classify_verdict_shape(verified)
+    if r["shape"] != "shape_invalid" or not any("verdict-verified-rejected" in m for m in r["missing"]):
+        failures.append(f"verified-rejected: unexpected result {r!r}")
+    else:
+        print("  PASS verified-rejected -> shape_invalid")
+
+    labeled = HAPPY.replace("Approve\n", "Verdict: Approve\n")
+    r = classify_verdict_shape(labeled)
+    if r["shape"] != "shape_invalid" or not any("verdict-line-labeled" in m for m in r["missing"]):
+        failures.append(f"labeled-verdict: unexpected result {r!r}")
+    else:
+        print("  PASS labeled-verdict -> shape_invalid")
+
     if failures:
         print()
         print("verdict-shape-predicate-fixture: FAIL")
diff --git a/manifest/deliverable-manifest.schema.yaml b/manifest/deliverable-manifest.schema.yaml
index 3a255e6..2653ae4 100644
--- a/manifest/deliverable-manifest.schema.yaml
+++ b/manifest/deliverable-manifest.schema.yaml
@@ -14,7 +14,7 @@
 # schema; manifests drafted before `manifest_version` was required
 # still need the field added — the `required` list itself is
 # unchanged from v1.0.0):
-#   - manifest_version accepts "1.0.0", "1.1.0", "1.1.1", "1.2.0", "1.3.0", "1.4.0", "1.4.1", "1.4.2", "1.5.0", "1.5.1", "1.6.0", "1.6.1", "1.6.2", "1.7.0", "1.7.1", "1.8.0", "1.9.0", "1.9.2", "1.9.3", "1.9.4", "1.9.5", "1.9.6", "1.10.0", "1.10.1", or "1.10.2".
+#   - manifest_version accepts "1.0.0", "1.1.0", "1.1.1", "1.2.0", "1.3.0", "1.4.0", "1.4.1", "1.4.2", "1.5.0", "1.5.1", "1.6.0", "1.6.1", "1.6.2", "1.7.0", "1.7.1", "1.8.0", "1.9.0", "1.9.2", "1.9.3", "1.9.4", "1.9.5", "1.9.6", "1.10.0", "1.10.1", "1.10.2", or "1.10.3".
 #     v1.1.1 adopters may stamp "1.1.1" even though v1.1.1 added no
 #     schema fields — the version string tracks bundle identity.
 #     v1.2.0 unlocks review_rounds[] + cli_capability_matrix[].evidence_cap
@@ -388,8 +388,12 @@ properties:
       evidence repair. Existing v1.10.1 manifests remain valid
       unchanged; dispatch-result and receipt supersession fields are
       optional/additive.
+      v1.10.3 widens the enum additively for the PR #160 adopter-retro
+      remediation slice. New optional fields include `authorship`,
+      `concurrency_envelope`, and `post_d6_change_disposition`; existing
+      manifests remain valid unchanged.
     type: string
-    enum: ["1.0.0", "1.1.0", "1.1.1", "1.2.0", "1.3.0", "1.4.0", "1.4.1", "1.4.2", "1.5.0", "1.5.1", "1.6.0", "1.6.1", "1.6.2", "1.7.0", "1.7.1", "1.8.0", "1.9.0", "1.9.2", "1.9.3", "1.9.4", "1.9.5", "1.9.6", "1.10.0", "1.10.1", "1.10.2"]
+    enum: ["1.0.0", "1.1.0", "1.1.1", "1.2.0", "1.3.0", "1.4.0", "1.4.1", "1.4.2", "1.5.0", "1.5.1", "1.6.0", "1.6.1", "1.6.2", "1.7.0", "1.7.1", "1.8.0", "1.9.0", "1.9.2", "1.9.3", "1.9.4", "1.9.5", "1.9.6", "1.10.0", "1.10.1", "1.10.2", "1.10.3"]
 
   user_facing:
     description: When true, Phases B.1/B.2/D.2 require a Product reviewer (Template 19) in model_assignments. Enforcement lives in verify-p3.sh. Default false preserves v1.0.0 behavior.
@@ -457,6 +461,60 @@ properties:
     items:
       type: string
 
+  authorship:
+    description: |
+      (v1.10.3+) Explicit identity split. When
+      deliverable_author_families[] is present, verify-lifecycle.sh uses
+      it as the author-family exclusion source instead of deriving
+      authorship from structural model_assignments roles. Structural
+      orchestrator families are not deliverable authors.
+    type: object
+    additionalProperties: false
+    properties:
+      deliverable_author_family:
+        type: string
+        minLength: 1
+      deliverable_author_families:
+        type: array
+        items:
+          type: string
+          minLength: 1
+        uniqueItems: true
+      structural_orchestrator_families:
+        type: array
+        items:
+          type: string
+          minLength: 1
+        uniqueItems: true
+
+  concurrency_envelope:
+    description: |
+      (v1.10.3+) Phase-A declaration of the concurrency/locking claim
+      under review so cleanup and locking statements can be tested
+      against the intended envelope rather than widened in prose.
+    type: object
+    additionalProperties: false
+    properties:
+      mode:
+        type: string
+        enum: [single-operator-crash-safe, multi-writer-mutual-exclusion, no-shared-state]
+      cleanup_claims_require_executable_test:
+        type: boolean
+      verification_commands:
+        type: array
+        items:
+          type: string
+          minLength: 1
+
+  post_d6_change_disposition:
+    description: |
+      (v1.10.3+) Required by verify-post-d6-scope.sh when normative
+      artifact edits occur after D.6. Use re_reviewed when the changed
+      scope was re-reviewed, or scope_down_non_normative when the edit is
+      explicitly non-normative.
+    type: string
+    enum: [re_reviewed, scope_down_non_normative]
+
   scope:
     description: Paths, forbidden symbols, and runnable cardinality asserts.
     type: object
diff --git a/manifest/lifecycle-receipt-inventory.schema.yaml b/manifest/lifecycle-receipt-inventory.schema.yaml
index 3265a2e..1ffbda3 100644
--- a/manifest/lifecycle-receipt-inventory.schema.yaml
+++ b/manifest/lifecycle-receipt-inventory.schema.yaml
@@ -25,6 +25,9 @@
 #     optionally carry explicit dispatch/capture ids, stderr path/hash,
 #     and additive supersession metadata so redispatch histories remain
 #     immutable without invalidating v1 / v2 / v3 inventories.
+#   - v1.10.3: no schema-version bump. Receipts and orchestrator
+#     artifacts may carry `actual_executed_family` to distinguish the
+#     family that actually ran from a predeclared fallback family.
 #
 # Structural + typed spec for the canonical strict-P3 lifecycle receipt
 # inventory consumed by scripts/verify-lifecycle.sh.
@@ -187,6 +190,14 @@ properties:
           type: string
           minLength: 1
 
+        actual_executed_family:
+          description: |
+            (v1.10.3+) Family that actually executed this receipt. When
+            absent, verifiers fall back to `family` for legacy
+            inventories. New wrapper receipts populate this field.
+          type: string
+          minLength: 1
+
         provider:
           description: |
             Provider identifier — first hyphen-delimited segment of `family`
@@ -638,6 +649,12 @@ properties:
             orchestrator's family.
           type: string
           minLength: 1
+        actual_executed_family:
+          description: |
+            (v1.10.3+) Family that actually executed the break-point
+            artifact. When absent, verifiers fall back to author_family.
+          type: string
+          minLength: 1
         template_id:
           description: |
             Optional. Template the artifact was authored against
diff --git a/scripts/_lib/verdict_shape.py b/scripts/_lib/verdict_shape.py
index 7b9eceb..d86217b 100644
--- a/scripts/_lib/verdict_shape.py
+++ b/scripts/_lib/verdict_shape.py
@@ -16,7 +16,8 @@ module path from `$(pwd)`.
 
 Public API:
 
-    classify_verdict_shape(text: str) -> dict
+    classify_verdict_shape(text: str, require_h1: bool = False) -> dict
+    strip_bounded_leading_preamble(text: str) -> tuple[str, dict]
 
 Returned dict shape:
 
@@ -36,7 +37,9 @@ Returned dict shape:
   2. Frontmatter parses as a YAML mapping containing `phase`, `role`,
      `family`, `deliverable_id`, and `status` (non-empty strings).
   3. `status` is `completed` or `approved` (case-insensitive).
-  4. At least one ATX heading (`# `) outside the frontmatter.
+  4. At least one ATX heading (`# `) outside the frontmatter. When
+     `require_h1=True` (Gemini stdout/dispatch parity), at least one
+     H1 heading (`# `) is required.
   5. A `## Verdict` heading (case-insensitive on the word "Verdict";
      leading whitespace tolerated on the line).
   6. The first non-blank line beneath the `## Verdict` heading parses
@@ -94,6 +97,7 @@ VERDICT_VOCAB: Dict[str, str] = {
 _FRONTMATTER_OPEN = re.compile(r"^[ \t]*---[ \t]*$")
 _FRONTMATTER_CLOSE = re.compile(r"^[ \t]*---[ \t]*$")
 _ATX_HEADING = re.compile(r"^#{1,6}[ \t]+\S")
+_H1_HEADING = re.compile(r"^#[ \t]+\S")
 _VERDICT_HEADING = re.compile(r"^[ \t]*##[ \t]+verdict\b", re.IGNORECASE)
 
 
@@ -201,6 +205,77 @@ def _has_any_heading(body: str) -> bool:
     return False
 
 
+def _has_h1_heading(body: str) -> bool:
+    for line in body.splitlines():
+        if _H1_HEADING.match(line):
+            return True
+    return False
+
+
+def strip_bounded_leading_preamble(
+    text: str,
+    *,
+    max_lines: int = 8,
+    max_chars: int = 500,
+) -> Tuple[str, Dict[str, Any]]:
+    """Strip a small Claude-style preamble before YAML frontmatter.
+
+    This is intentionally narrow and side-effect free. It only strips
+    prose before the first standalone `---` when that prose is short and
+    contains no markdown/code-fence shape that could itself be an
+    artifact. Callers use it for raw-transcript promotion candidacy; the
+    canonical verifier still requires the promoted bytes themselves to be
+    verdict-shaped after stripping.
+    """
+    if not isinstance(text, str):
+        return text, {
+            "preamble_stripped": False,
+            "preamble_strip_reason": "non-string input",
+        }
+
+    lines = text.splitlines(keepends=True)
+    idx = 0
+    while idx < len(lines) and lines[idx].strip() == "":
+        idx += 1
+    if idx >= len(lines) or _FRONTMATTER_OPEN.match(lines[idx]):
+        return text, {
+            "preamble_stripped": False,
+            "preamble_strip_reason": "frontmatter already first",
+        }
+
+    fence_idx: Optional[int] = None
+    for i in range(idx + 1, min(len(lines), idx + max_lines + 2)):
+        if _FRONTMATTER_OPEN.match(lines[i]):
+            fence_idx = i
+            break
+    if fence_idx is None:
+        return text, {
+            "preamble_stripped": False,
+            "preamble_strip_reason": "no bounded frontmatter fence",
+        }
+
+    preamble = lines[:fence_idx]
+    preamble_chars = sum(len(line) for line in preamble)
+    nonblank_preamble_lines = [line for line in preamble if line.strip()]
+    if len(nonblank_preamble_lines) > max_lines or preamble_chars > max_chars:
+        return text, {
+            "preamble_stripped": False,
+            "preamble_strip_reason": "preamble too large",
+        }
+    for line in nonblank_preamble_lines:
+        stripped = line.lstrip()
+        if stripped.startswith(("#", "```", "~~~")):
+            return text, {
+                "preamble_stripped": False,
+                "preamble_strip_reason": "preamble looked like markdown artifact",
+            }
+    return "".join(lines[fence_idx:]), {
+        "preamble_stripped": True,
+        "preamble_stripped_lines": fence_idx,
+        "preamble_strip_reason": "bounded leading preamble stripped",
+    }
+
+
 def _first_nonblank_below(lines: List[str], start_idx: int) -> Optional[str]:
     for line in lines[start_idx:]:
         if line.strip() == "":
@@ -212,7 +287,7 @@ def _first_nonblank_below(lines: List[str], start_idx: int) -> Optional[str]:
     return None
 
 
-def classify_verdict_shape(text: str) -> Dict[str, Any]:
+def classify_verdict_shape(text: str, require_h1: bool = False) -> Dict[str, Any]:
     """Classify the strict-P3 verdict-shape of `text`.
 
     Returns a dict with the keys documented in the module docstring.
@@ -256,6 +331,8 @@ def classify_verdict_shape(text: str) -> Dict[str, Any]:
     assert body is not None  # _split_frontmatter contract
     if not _has_any_heading(body):
         missing.append("missing any markdown heading after frontmatter")
+    if require_h1 and not _has_h1_heading(body):
+        missing.append("missing H1 heading (`# ...`) required for Gemini stdout/dispatch parity")
 
     after_heading_idx, verdict_missing = _find_verdict_section(body)
     missing.extend(verdict_missing)
@@ -269,10 +346,22 @@ def classify_verdict_shape(text: str) -> Dict[str, Any]:
         else:
             verdict_vocab = _classify_verdict_text(candidate)
             if verdict_vocab is None:
-                missing.append(
-                    "first non-blank line under `## Verdict` is not in "
-                    "vocabulary {Approve | Request changes | Reject | Concur}"
-                )
+                if candidate.strip().rstrip(".!:").strip("*_`").lower() == "verified":
+                    missing.append(
+                        "verdict-verified-rejected: first non-blank line under "
+                        "`## Verdict` was `Verified`; use canonical `Approve`"
+                    )
+                elif candidate.strip().lower().startswith("verdict:"):
+                    missing.append(
+                        "verdict-line-labeled: first non-blank line under "
+                        "`## Verdict` must be bare {Approve | Request changes | Reject | Concur}, "
+                        "not a labeled sentence"
+                    )
+                else:
+                    missing.append(
+                        "first non-blank line under `## Verdict` is not in "
+                        "vocabulary {Approve | Request changes | Reject | Concur}"
+                    )
 
     if missing:
         return {
@@ -294,6 +383,7 @@ def classify_verdict_shape(text: str) -> Dict[str, Any]:
 
 __all__ = [
     "classify_verdict_shape",
+    "strip_bounded_leading_preamble",
     "REQUIRED_FRONTMATTER_KEYS",
     "ACCEPTED_STATUS_VALUES",
     "VERDICT_VOCAB",
diff --git a/scripts/check-meta-orchestrator-handoff.sh b/scripts/check-meta-orchestrator-handoff.sh
index 5a5b05a..568abc5 100755
--- a/scripts/check-meta-orchestrator-handoff.sh
+++ b/scripts/check-meta-orchestrator-handoff.sh
@@ -38,7 +38,7 @@
 #      language                     canonical final-status strings.
 #
 # Usage:
-#   bash scripts/check-meta-orchestrator-handoff.sh <prompt-file>
+#   bash scripts/check-meta-orchestrator-handoff.sh [--explain-regex] <prompt-file>
 #
 # Exit codes:
 #   0  — All nine fields detected with their required content markers.
@@ -47,11 +47,34 @@
 
 set -u
 
-prompt_file="${1:-}"
+explain_regex=0
+prompt_file=""
+while [[ $# -gt 0 ]]; do
+  case "$1" in
+    --explain-regex) explain_regex=1 ;;
+    -h|--help)
+      echo "usage: bash scripts/check-meta-orchestrator-handoff.sh [--explain-regex] <prompt-file>"
+      exit 0
+      ;;
+    --*)
+      echo "check-meta-orchestrator-handoff: unknown flag: $1" >&2
+      exit 64
+      ;;
+    *)
+      if [[ -z "$prompt_file" ]]; then
+        prompt_file="$1"
+      else
+        echo "check-meta-orchestrator-handoff: unexpected positional arg: $1" >&2
+        exit 64
+      fi
+      ;;
+  esac
+  shift || true
+done
 
 if [[ -z "$prompt_file" ]]; then
   echo "check-meta-orchestrator-handoff: <prompt-file> argument is required" >&2
-  echo "usage: bash scripts/check-meta-orchestrator-handoff.sh <prompt-file>" >&2
+  echo "usage: bash scripts/check-meta-orchestrator-handoff.sh [--explain-regex] <prompt-file>" >&2
   exit 64
 fi
 
@@ -66,6 +89,7 @@ if [[ ! -f "$prompt_file" ]]; then
 fi
 
 failures=()
+regex_contract=()
 
 check_field() {
   # Args: field-number field-label regex-marker [regex-content]
@@ -77,13 +101,16 @@ check_field() {
   local marker="$3"
   local content="${4:-}"
 
+  regex_contract+=("Field ${num} (${label}) marker /${marker}/i")
+  [[ -n "$content" ]] && regex_contract+=("Field ${num} (${label}) content /${content}/i")
+
   if ! grep -qiE "$marker" "$prompt_file"; then
     failures+=("Field ${num} (${label}): missing — no match for regex '${marker}'")
     return
   fi
 
   if [[ -n "$content" ]]; then
-    if ! grep -qE "$content" "$prompt_file"; then
+    if ! grep -qiE "$content" "$prompt_file"; then
       failures+=("Field ${num} (${label}): marker present but content marker missing — no match for regex '${content}'")
       return
     fi
@@ -137,6 +164,12 @@ check_field 9 "final response status language" \
   '(strict_p3_review_complete|provider_limited_fallback_complete)'
 
 if [[ ${#failures[@]} -eq 0 ]]; then
+  if [[ "$explain_regex" == "1" ]]; then
+    echo "check-meta-orchestrator-handoff: regex contract"
+    for r in "${regex_contract[@]}"; do
+      echo "  - $r"
+    done
+  fi
   echo "check-meta-orchestrator-handoff: OK ($prompt_file — 9/9 fields detected)"
   exit 0
 fi
@@ -145,6 +178,13 @@ echo "check-meta-orchestrator-handoff: FAILED ($prompt_file — ${#failures[@]}
 for f in "${failures[@]}"; do
   echo "  - $f" >&2
 done
+if [[ "$explain_regex" == "1" ]]; then
+  echo "" >&2
+  echo "Regex contract:" >&2
+  for r in "${regex_contract[@]}"; do
+    echo "  - $r" >&2
+  done
+fi
 echo "" >&2
 echo "See templates/24-meta-orchestrator-kickoff.md § 10.5 for the canonical 9-field handoff checklist." >&2
 exit 1
diff --git a/scripts/dispatch-family-review.sh b/scripts/dispatch-family-review.sh
index 946e1aa..e019b39 100755
--- a/scripts/dispatch-family-review.sh
+++ b/scripts/dispatch-family-review.sh
@@ -2361,9 +2361,10 @@ PY
 # scripts/_lib/verdict_shape.py predicate. Emits a single line of JSON:
 # {"shape": "verdict_shaped"|"shape_invalid", "missing": [...],
 #  "verdict_vocab": "approve"|...|null, "reason": "..."}. The optional
-# second arg "strip-gemini-fence" strips an opening ```lang fence + a
-# trailing ``` fence before classifying (mirrors the Gemini stdout
-# canonical-extraction at the stdout-to-artifact write step).
+# second arg accepts a comma-separated mode list:
+#   strip-gemini-fence — strip an opening ```lang fence + trailing ```
+#   strip-preamble     — strip one bounded leading prose preamble before ---
+#   require-h1         — require an H1 heading (Gemini parity)
 #
 # The predicate module is shipped IN the framework bundle, so it lives
 # at $bundle/scripts/_lib/verdict_shape.py, not under the adopter
@@ -2384,7 +2385,7 @@ import sys
 from pathlib import Path
 bundle_path, path, mode = sys.argv[1:4]
 sys.path.insert(0, str(Path(bundle_path) / "scripts" / "_lib"))
-from verdict_shape import classify_verdict_shape
+from verdict_shape import classify_verdict_shape, strip_bounded_leading_preamble
 try:
     text = open(path, encoding="utf-8", errors="replace").read()
 except OSError:
@@ -2393,13 +2394,22 @@ except OSError:
         "missing": ["file read failed"],
         "verdict_vocab": None,
         "reason": "file read failed",
+        "preamble_stripped": False,
     }))
     sys.exit(0)
-if mode == "strip-gemini-fence":
+modes = {part.strip() for part in mode.split(",") if part.strip()}
+if "strip-gemini-fence" in modes:
     bt = chr(96)
     text = re.sub(r"^\s*" + bt * 3 + r"[a-zA-Z0-9_+-]*\s*\n", "", text, count=1)
     text = re.sub(r"\n\s*" + bt * 3 + r"\s*$", "\n", text)
-result = classify_verdict_shape(text)
+preamble_meta = {
+    "preamble_stripped": False,
+    "preamble_stripped_lines": 0,
+    "preamble_strip_reason": "",
+}
+if "strip-preamble" in modes:
+    text, preamble_meta = strip_bounded_leading_preamble(text)
+result = classify_verdict_shape(text, require_h1=("require-h1" in modes))
 # Avoid leaking the parsed frontmatter back to bash; emit only the
 # fields callers consume.
 print(json.dumps({
@@ -2407,6 +2417,9 @@ print(json.dumps({
     "missing": result["missing"],
     "verdict_vocab": result["verdict_vocab"],
     "reason": result["reason"],
+    "preamble_stripped": preamble_meta.get("preamble_stripped", False),
+    "preamble_stripped_lines": preamble_meta.get("preamble_stripped_lines", 0),
+    "preamble_strip_reason": preamble_meta.get("preamble_strip_reason", ""),
 }))
 PY
 }
@@ -2421,6 +2434,25 @@ predicate_missing() {
   printf '%s' "$1" | python3 -c 'import sys,json; print(" | ".join(json.loads(sys.stdin.read())["missing"]))'
 }
 
+predicate_bool_field() {
+  local json="$1" field="$2"
+  printf '%s' "$json" | python3 -c 'import json,sys; field=sys.argv[1]; doc=json.loads(sys.stdin.read()); print("true" if doc.get(field) is True else "false")' "$field"
+}
+
+write_promotable_raw_transcript() {
+  local in_path="$1" out_path="$2"
+  python3 - "$bundle" "$in_path" "$out_path" <<'PY'
+import sys
+from pathlib import Path
+bundle_path, in_path, out_path = sys.argv[1:4]
+sys.path.insert(0, str(Path(bundle_path) / "scripts" / "_lib"))
+from verdict_shape import strip_bounded_leading_preamble
+text = Path(in_path).read_text(encoding="utf-8", errors="replace")
+text, _meta = strip_bounded_leading_preamble(text)
+Path(out_path).write_text(text, encoding="utf-8")
+PY
+}
+
 # Return 0 when a stdout transcript is verdict-shaped per the F35
 # predicate (post-fence-strip). Used for the M5 Gemini 429 recovery
 # path's `primary_stdout_substantive` flag. The predicate is the
@@ -2432,7 +2464,7 @@ predicate_missing() {
 is_substantive_raw_output() {
   [[ -f "$1" ]] || return 1
   local shape_json
-  shape_json="$(classify_verdict_shape_file "$1" strip-gemini-fence)"
+  shape_json="$(classify_verdict_shape_file "$1" strip-gemini-fence,require-h1)"
   [[ "$(predicate_shape "$shape_json")" == "verdict_shaped" ]]
 }
 
@@ -2924,7 +2956,9 @@ fi
 artifact_shape="unknown"
 artifact_shape_missing=""
 if [[ -f "$resolved_artifact" ]]; then
-  _artifact_shape_json="$(classify_verdict_shape_file "$resolved_artifact")"
+  _artifact_shape_mode="as-is"
+  [[ "$family" == "gemini" ]] && _artifact_shape_mode="require-h1"
+  _artifact_shape_json="$(classify_verdict_shape_file "$resolved_artifact" "$_artifact_shape_mode")"
   artifact_shape="$(predicate_shape "$_artifact_shape_json")"
   artifact_shape_missing="$(predicate_missing "$_artifact_shape_json")"
 fi
@@ -2950,9 +2984,10 @@ if [[ $exit_code -eq 0 \
    && "$family" != "gemini" \
    && "$artifact_status" != "completed" \
    && -f "$raw_stdout" ]]; then
-  _raw_shape_json="$(classify_verdict_shape_file "$raw_stdout")"
+  _raw_shape_json="$(classify_verdict_shape_file "$raw_stdout" strip-preamble)"
   _raw_shape="$(predicate_shape "$_raw_shape_json")"
   if [[ "$_raw_shape" == "verdict_shaped" ]]; then
+    _raw_preamble_stripped="$(predicate_bool_field "$_raw_shape_json" preamble_stripped)"
     _raw_missing_summary=""
     case "$artifact_status" in
       shape_invalid)
@@ -2971,9 +3006,14 @@ if [[ $exit_code -eq 0 \
     # F22 / F23 alignment: remove any pre-existing symlink at the
     # artifact path before copy so we never write through a symlink.
     rm -f "$resolved_artifact"
-    cp "$raw_stdout" "$resolved_artifact"
+    if [[ "$_raw_preamble_stripped" == "true" ]]; then
+      write_promotable_raw_transcript "$raw_stdout" "$resolved_artifact"
+      recovery_caveat="raw_transcript_promoted_after_bounded_preamble: ${_raw_missing_summary}"
+    else
+      cp "$raw_stdout" "$resolved_artifact"
+      recovery_caveat="raw_transcript_promoted: ${_raw_missing_summary}"
+    fi
     promoted_artifact_sha256="$(file_hash "$resolved_artifact")"
-    recovery_caveat="raw_transcript_promoted: ${_raw_missing_summary}"
     artifact_source="raw_transcript_promoted"
     artifact_status="completed"
     # Clear prior problems related to the recovered artifact-miss /
@@ -3462,6 +3502,7 @@ entry = {
     "capture_id": capture_id,
     "round": int(dispatch_round or "1"),
     "family": family,
+    "actual_executed_family": family,
     "role": role,
     "execution_provider": execution_provider,
     "execution_cli": execution_cli,
@@ -3660,6 +3701,9 @@ if [[ -n "$append_receipt" && "$artifact_status" == "completed" && "$exit_code"
   # validating would otherwise produce a receipt for an unshaped
   # artifact. Predicate is the single source of truth.
   _receipt_shape_json="$(classify_verdict_shape_file "$resolved_artifact")"
+  if [[ "$family" == "gemini" ]]; then
+    _receipt_shape_json="$(classify_verdict_shape_file "$resolved_artifact" require-h1)"
+  fi
   _receipt_shape="$(predicate_shape "$_receipt_shape_json")"
   if [[ "$_receipt_shape" != "verdict_shaped" ]]; then
     _receipt_missing="$(predicate_missing "$_receipt_shape_json")"
@@ -3668,13 +3712,16 @@ if [[ -n "$append_receipt" && "$artifact_status" == "completed" && "$exit_code"
     exit 1
   fi
 
-  # Detect provider-limited fallback: M5 fallback chain fired or
-  # --test-mode (synthetic dispatch). strict_p3_candidate is the
-  # logical inverse.
+  # Detect provider-limited fallback. A same-family transient 429 that
+  # recovers with verdict-shaped output is strict evidence with a
+  # throttle caveat, not a provider-limited fallback. Only synthetic
+  # fixture mode or an actual wrapper fallback/exhaustion path sets the
+  # fallback receipt category.
   receipt_fallback="false"
   if [[ "$test_mode" -eq 1 ]]; then
     receipt_fallback="true"
-  elif [[ -n "${fallback_reason:-}" && "${fallback_reason:-}" != "null" && "${fallback_reason:-}" != "none" ]]; then
+  elif [[ "$wrapper_429_classification" == "recovered-by-wrapper-fallback" \
+       || "$wrapper_429_classification" == "failed-fallback-exhausted" ]]; then
     receipt_fallback="true"
   fi
   receipt_strict="true"
@@ -3701,6 +3748,14 @@ PY
     echo "    (set intent.deliverable_id or use a <deliverable>-<phase>-* artifact filename)" >&2
     exit 1
   fi
+  if [[ -z "${dispatch_batch_id:-}" \
+     && -z "${sequential_dispatch_caveat_reason:-}" ]]; then
+    case "$receipt_phase" in
+      B.1|B.2|D.2|D.5)
+        dispatch_batch_id="auto-${receipt_deliverable_id}-${receipt_phase}-round-${receipt_round}"
+        ;;
+    esac
+  fi
 
   # When --family-as is set the receipt records the variant (e.g.,
   # claude-sonnet) instead of the wrapper's --family (claude). The
@@ -3858,6 +3913,7 @@ entry = {
     "round": int(round_str) if round_str else 1,
     "role": role,
     "family": family,
+    "actual_executed_family": family,
     "provider": provider,
     "template_id": template_id,
     "template_version": template_version,
diff --git a/scripts/llm-dev b/scripts/llm-dev
index 2f4616b..9bc37b8 100755
--- a/scripts/llm-dev
+++ b/scripts/llm-dev
@@ -34,6 +34,10 @@
 #   review-chain report <manifest>         — non-gating review-chain depth
 #                                            report
 #   verify-live-docs [--policy <path>]     — stale live-doc phrase sweep
+#   verify-authoring-constraints ...       — v1.10.3 scoped authoring
+#                                            scanner
+#   verify-post-d6-scope ...               — v1.10.3 post-D.6 drift gate
+#   verify-handoff-base ...                — v1.10.3 stale-base preflight
 #   strict-p3-commands <manifest-path>      — v1.9.0+ emit canonical final
 #                                            verification commands for a
 #                                            strict-P3 lifecycle
@@ -75,6 +79,9 @@ usage:
   scripts/llm-dev post-merge --pr <number> --branch <branch> [--verify-all]
   scripts/llm-dev review-chain report <manifest-path>
   scripts/llm-dev verify-live-docs [--policy <path>]
+  scripts/llm-dev verify-authoring-constraints <proximity|ac-impl-detail|token-scope> ...
+  scripts/llm-dev verify-post-d6-scope --base <git-ref> <path>...
+  scripts/llm-dev verify-handoff-base --handoff <path> [--repo <path>]
   scripts/llm-dev strict-p3-commands <manifest-path>
   scripts/llm-dev generate-overlays --target codex|claude|gemini|agy|all
                                     --out <dir> [--force]
@@ -111,6 +118,12 @@ Note:
                         historical allowlists; extend with --policy,
                         docs/live-docs-policy.yaml, or
                         .llm-dev/live-docs-policy.yaml.
+  `verify-authoring-constraints` — scoped token/proximity/AC drift
+                        scanner for v1.10.3 gate authors.
+  `verify-post-d6-scope` — rejects post-D.6 normative-looking edits
+                        without re-review or non-normative disposition.
+  `verify-handoff-base` — fetches remote main and rejects stale handoff
+                        base SHAs before implementation begins.
   `strict-p3-commands` — (v1.9.0+) print canonical verifier command
                         blocks derived from the manifest, so handoffs
                         do not drift on argument shape (issue #11).
@@ -570,6 +583,21 @@ PY
   esac
 }
 
+cmd_fw_script() {
+  local script_name="$1"
+  shift
+  local fw
+  fw="$(framework_path_or_self)"
+  case "$script_name" in
+    verify-authoring-constraints.py)
+      python3 "$fw/scripts/$script_name" "$@"
+      ;;
+    *)
+      bash "$fw/scripts/$script_name" "$@"
+      ;;
+  esac
+}
+
 # ---------------------------------------------------------------------------
 # rebind-artifact --result <path> --dispatch-id <id> --artifact <path> --reason <text>
 # ---------------------------------------------------------------------------
@@ -1795,6 +1823,9 @@ main() {
     post-merge)         cmd_post_merge "$@" ;;
     review-chain)       cmd_review_chain "$@" ;;
     verify-live-docs)   cmd_verify_live_docs "$@" ;;
+    verify-authoring-constraints) cmd_fw_script verify-authoring-constraints.py "$@" ;;
+    verify-post-d6-scope) cmd_fw_script verify-post-d6-scope.sh "$@" ;;
+    verify-handoff-base) cmd_fw_script verify-handoff-base.sh "$@" ;;
     strict-p3-commands) cmd_strict_p3_commands "$@" ;;
     generate-overlays)  cmd_generate_overlays "$@" ;;
     update)             cmd_update "$@" ;;
diff --git a/scripts/verify-all.sh b/scripts/verify-all.sh
index 5456213..293a33e 100755
--- a/scripts/verify-all.sh
+++ b/scripts/verify-all.sh
@@ -12,6 +12,50 @@ set -u
 here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
 bundle="$(cd "$here/.." && pwd)"
 
+usage() {
+  cat <<'USAGE'
+usage: bash scripts/verify-all.sh [--adopter-mode --manifest <path>]
+
+Without flags, runs the framework bundle's full self-conformance suite.
+With --adopter-mode, runs manifest-scoped adopter verification only and
+skips bundle-only fixtures such as AGY substrate/self-test payloads.
+USAGE
+}
+
+adopter_mode=0
+adopter_manifest=""
+while [[ $# -gt 0 ]]; do
+  case "$1" in
+    --adopter-mode) adopter_mode=1 ;;
+    --manifest)
+      shift
+      adopter_manifest="${1:-}"
+      ;;
+    -h|--help)
+      usage
+      exit 0
+      ;;
+    *)
+      usage >&2
+      exit 64
+      ;;
+  esac
+  shift || true
+done
+
+if [[ "$adopter_mode" == "1" ]]; then
+  if [[ -z "$adopter_manifest" || ! -r "$adopter_manifest" ]]; then
+    echo "verify-all: --adopter-mode requires --manifest <readable-path>" >&2
+    exit 64
+  fi
+  echo "verify-all: adopter-mode — skipping framework bundle self-fixtures"
+  bash "$here/verify-adopter.sh" "$adopter_manifest"
+  exit $?
+elif [[ -n "$adopter_manifest" ]]; then
+  echo "verify-all: --manifest is only valid with --adopter-mode" >&2
+  exit 64
+fi
+
 checks=(
   "verify-schema.sh"
   "verify-tokens.sh"
@@ -1168,6 +1212,17 @@ else
 fi
 echo
 
+# v1.10.3 (PR #160 adopter retro remediation): compact fixture for
+# Gemini H1 parity, verdict-line diagnostics, bounded preamble
+# recovery, gated D.6, authoring scanners, and handoff regex explain.
+echo "::: v1_10_3-pr160-hardening-fixture.py :::"
+if python3 "$bundle/examples/v1_10_3-pr160-hardening-fixture.py"; then
+  :
+else
+  failed+=("v1_10_3-pr160-hardening-fixture.py")
+fi
+echo
+
 echo "-----------------------------------------------------------------"
 if [[ ${#failed[@]} -gt 0 ]]; then
   echo "verify-all: FAILED: ${failed[*]}"
diff --git a/scripts/verify-authoring-constraints.py b/scripts/verify-authoring-constraints.py
new file mode 100755
index 0000000..ea57703
--- /dev/null
+++ b/scripts/verify-authoring-constraints.py
@@ -0,0 +1,199 @@
+#!/usr/bin/env python3
+"""Authoring-constraint scanners for lifecycle gate authors.
+
+Subcommands:
+  proximity       Detect N tokens within K lines, order-insensitive.
+  ac-impl-detail  Detect implementation details inside acceptance criteria.
+  token-scope     Check token presence/absence inside an explicit file region.
+"""
+
+from __future__ import annotations
+
+import argparse
+import re
+import sys
+from pathlib import Path
+
+
+DEFAULT_IMPL_DETAIL_RE = re.compile(
+    r"\b_?[a-z][a-z0-9]*_[a-z0-9_]*\b"
+    r"|\bBEGIN\s+EXCLUSIVE\b"
+    r"|\bJSONB\b"
+    r"|\b(?:CREATE|ALTER|DROP)\s+TABLE\b"
+    r"|\b(?:SELECT|INSERT|UPDATE|DELETE)\s+.+\bFROM\b",
+    re.IGNORECASE,
+)
+
+
+def read_text(path: str) -> str:
+    try:
+        return Path(path).read_text(encoding="utf-8", errors="replace")
+    except OSError as exc:
+        print(f"verify-authoring-constraints: cannot read {path}: {exc}", file=sys.stderr)
+        sys.exit(2)
+
+
+def normalize(value: str) -> str:
+    return re.sub(r"[^a-z0-9]+", " ", value.lower())
+
+
+def cmd_proximity(args: argparse.Namespace) -> int:
+    text = read_text(args.path)
+    lines = text.splitlines()
+    tokens = [normalize(t).strip() for t in args.tokens if normalize(t).strip()]
+    if not tokens:
+        print("proximity: at least one non-empty --tokens value is required", file=sys.stderr)
+        return 64
+    hits = []
+    window = max(1, args.window_lines)
+    for start in range(0, len(lines)):
+        chunk = "\n".join(lines[start : start + window])
+        norm = normalize(chunk)
+        if all(token in norm for token in tokens):
+            hits.append((start + 1, min(len(lines), start + window)))
+    if args.expect == "absent" and hits:
+        for start, end in hits[:10]:
+            print(
+                f"proximity: FAIL {args.path}:{start}-{end}: tokens {args.tokens!r} "
+                f"all appear within {window} line(s)",
+                file=sys.stderr,
+            )
+        return 1
+    if args.expect == "present" and not hits:
+        print(
+            f"proximity: FAIL {args.path}: tokens {args.tokens!r} never appear "
+            f"within {window} line(s)",
+            file=sys.stderr,
+        )
+        return 1
+    print(f"proximity: OK ({len(hits)} matching window(s); expect={args.expect})")
+    return 0
+
+
+def acceptance_criteria_ranges(lines: list[str], section_regex: str) -> list[tuple[int, int]]:
+    section_re = re.compile(section_regex, re.IGNORECASE)
+    heading_re = re.compile(r"^(#{1,6})\s+(.+?)\s*$")
+    ranges: list[tuple[int, int]] = []
+    start: int | None = None
+    level: int | None = None
+    for idx, line in enumerate(lines):
+        m = heading_re.match(line)
+        if not m:
+            continue
+        current_level = len(m.group(1))
+        title = m.group(2)
+        if start is not None and level is not None and current_level <= level:
+            ranges.append((start, idx))
+            start = None
+            level = None
+        if section_re.search(title):
+            start = idx + 1
+            level = current_level
+    if start is not None:
+        ranges.append((start, len(lines)))
+    return ranges
+
+
+def cmd_ac_impl_detail(args: argparse.Namespace) -> int:
+    text = read_text(args.path)
+    lines = text.splitlines()
+    ranges = acceptance_criteria_ranges(lines, args.section_regex)
+    allow = {item.lower() for item in args.allow_token}
+    failures: list[str] = []
+    for start, end in ranges:
+        for idx in range(start, end):
+            line = lines[idx]
+            for match in DEFAULT_IMPL_DETAIL_RE.finditer(line):
+                token = match.group(0)
+                if token.lower() in allow:
+                    continue
+                failures.append(f"{args.path}:{idx + 1}: implementation detail in AC: {token!r}")
+    if failures:
+        for failure in failures[:50]:
+            print(f"ac-impl-detail: FAIL {failure}", file=sys.stderr)
+        return 1
+    print(f"ac-impl-detail: OK ({len(ranges)} acceptance-criteria section(s) scanned)")
+    return 0
+
+
+def strip_ignored(text: str, args: argparse.Namespace) -> str:
+    if args.ignore_markdown_code:
+        text = re.sub(r"```[\s\S]*?```", "", text)
+        text = re.sub(r"~~~[\s\S]*?~~~", "", text)
+    if args.ignore_docstrings:
+        text = re.sub(r'"""[\s\S]*?"""', "", text)
+        text = re.sub(r"'''[\s\S]*?'''", "", text)
+    return text
+
+
+def select_region(text: str, args: argparse.Namespace) -> str:
+    if not args.start_regex and not args.end_regex:
+        return text
+    start = 0
+    end = len(text)
+    if args.start_regex:
+        m = re.search(args.start_regex, text, re.MULTILINE)
+        if not m:
+            return ""
+        start = m.end()
+    if args.end_regex:
+        m = re.search(args.end_regex, text[start:], re.MULTILINE)
+        if m:
+            end = start + m.start()
+    return text[start:end]
+
+
+def cmd_token_scope(args: argparse.Namespace) -> int:
+    text = strip_ignored(select_region(read_text(args.path), args), args)
+    token_re = re.compile(args.token if args.regex else re.escape(args.token), re.MULTILINE)
+    hits = list(token_re.finditer(text))
+    if args.expect == "absent" and hits:
+        print(
+            f"token-scope: FAIL {args.path}: token {args.token!r} found {len(hits)} time(s)",
+            file=sys.stderr,
+        )
+        return 1
+    if args.expect == "present" and not hits:
+        print(
+            f"token-scope: FAIL {args.path}: token {args.token!r} not found",
+            file=sys.stderr,
+        )
+        return 1
+    print(f"token-scope: OK ({len(hits)} hit(s); expect={args.expect})")
+    return 0
+
+
+def main(argv: list[str]) -> int:
+    parser = argparse.ArgumentParser()
+    sub = parser.add_subparsers(dest="cmd", required=True)
+
+    p = sub.add_parser("proximity")
+    p.add_argument("--path", required=True)
+    p.add_argument("--tokens", nargs="+", required=True)
+    p.add_argument("--window-lines", type=int, default=5)
+    p.add_argument("--expect", choices=["absent", "present"], default="absent")
+    p.set_defaults(func=cmd_proximity)
+
+    ac = sub.add_parser("ac-impl-detail")
+    ac.add_argument("--path", required=True)
+    ac.add_argument("--section-regex", default=r"acceptance criteria|acceptance test")
+    ac.add_argument("--allow-token", action="append", default=[])
+    ac.set_defaults(func=cmd_ac_impl_detail)
+
+    ts = sub.add_parser("token-scope")
+    ts.add_argument("--path", required=True)
+    ts.add_argument("--token", required=True)
+    ts.add_argument("--expect", choices=["absent", "present"], default="absent")
+    ts.add_argument("--regex", action="store_true")
+    ts.add_argument("--start-regex")
+    ts.add_argument("--end-regex")
+    ts.add_argument("--ignore-docstrings", action="store_true")
+    ts.add_argument("--ignore-markdown-code", action="store_true")
+    ts.set_defaults(func=cmd_token_scope)
+
+    args = parser.parse_args(argv)
+    return args.func(args)
+
+
+if __name__ == "__main__":
+    raise SystemExit(main(sys.argv[1:]))
diff --git a/scripts/verify-d6-gate.sh b/scripts/verify-d6-gate.sh
index 07488c4..2428b9e 100755
--- a/scripts/verify-d6-gate.sh
+++ b/scripts/verify-d6-gate.sh
@@ -15,6 +15,7 @@
 # Usage:
 #   verify-d6-gate.sh <final-approval-path>
 #   verify-d6-gate.sh --strict-p3 [--manifest <manifest-path>] <final-approval-path>
+#   verify-d6-gate.sh --allow-gated <final-approval-path>
 #
 # In --strict-p3 mode (issue #5), additionally:
 #   - Require exactly one row whose Prerequisite normalizes to
@@ -37,10 +38,12 @@ manifest_path=""
 target=""
 allow_warn=0
 skip_dispatch=0
+allow_gated=0
 
 while [[ $# -gt 0 ]]; do
   case "$1" in
     --strict-p3) strict_p3=1 ;;
+    --allow-gated) allow_gated=1 ;;
     --allow-warn) allow_warn=1 ;;
     --skip-dispatch-verification)
       # Passthrough to verify-lifecycle.sh — same env-guard applies
@@ -53,7 +56,7 @@ while [[ $# -gt 0 ]]; do
       [[ -n "$manifest_path" ]] || { echo "verify-d6-gate: missing path after --manifest" >&2; exit 1; }
       ;;
     -h|--help)
-      echo "usage: verify-d6-gate.sh [--strict-p3] [--allow-warn] [--skip-dispatch-verification] [--manifest <path>] <final-approval-path>"
+      echo "usage: verify-d6-gate.sh [--strict-p3] [--allow-gated] [--allow-warn] [--skip-dispatch-verification] [--manifest <path>] <final-approval-path>"
       exit 0
       ;;
     --*)
@@ -73,7 +76,7 @@ while [[ $# -gt 0 ]]; do
 done
 
 if [[ -z "$target" ]]; then
-  echo "usage: verify-d6-gate.sh [--strict-p3] [--manifest <path>] <final-approval-path>" >&2
+  echo "usage: verify-d6-gate.sh [--strict-p3] [--allow-gated] [--manifest <path>] <final-approval-path>" >&2
   exit 1
 fi
 
@@ -91,12 +94,17 @@ if ! command -v python3 >/dev/null 2>&1; then
   exit 2
 fi
 
-python3 - "$target" "$strict_p3" <<'PY'
+python3 - "$target" "$strict_p3" "$allow_gated" <<'PY'
 import re
 import sys
+try:
+    import yaml
+except ImportError:
+    yaml = None
 
 path = sys.argv[1]
 strict_p3 = (sys.argv[2] == "1")
+allow_gated = (sys.argv[3] == "1")
 STRICT_ROW_TEXT = "strict-p3 lifecycle receipts verified"
 
 ALLOWED_CLASSES = {
@@ -113,6 +121,56 @@ ALLOWED_CLASSES = {
 
 with open(path, "r") as f:
     lines = f.readlines()
+text = "".join(lines)
+
+frontmatter = {}
+if text.startswith("---"):
+    end = text.find("\n---", 3)
+    if end > 0 and yaml is not None:
+        try:
+            parsed = yaml.safe_load(text[3:end]) or {}
+            if isinstance(parsed, dict):
+                frontmatter = parsed
+        except yaml.YAMLError:
+            frontmatter = {}
+
+d6_status = str(frontmatter.get("status") or "").strip().lower()
+if d6_status in {"gated", "withheld"}:
+    if strict_p3:
+        print(
+            f"verify-d6-gate: {path}: status={d6_status!r} cannot certify --strict-p3",
+            file=sys.stderr,
+        )
+        sys.exit(1)
+    if not allow_gated:
+        print(
+            f"verify-d6-gate: {path}: status={d6_status!r}; rerun with --allow-gated "
+            "to validate an honest blocked final-approval artifact",
+            file=sys.stderr,
+        )
+        sys.exit(1)
+    halt_reason = str(
+        frontmatter.get("halt_reason")
+        or frontmatter.get("withheld_reason")
+        or frontmatter.get("gate_halt_reason")
+        or ""
+    ).strip()
+    if not halt_reason:
+        print(
+            f"verify-d6-gate: {path}: gated/withheld D.6 requires frontmatter "
+            "`halt_reason`",
+            file=sys.stderr,
+        )
+        sys.exit(1)
+    if re.search(r"\|\s*PASSED\s*\|", text):
+        print(
+            f"verify-d6-gate: {path}: gated/withheld D.6 must not carry "
+            "PASSED gate-table rows",
+            file=sys.stderr,
+        )
+        sys.exit(1)
+    print(f"verify-d6-gate: GATED ({d6_status}; halt_reason present)")
+    sys.exit(0)
 
 # Locate the Gate table under `## Gate table`.
 in_table_section = False
diff --git a/scripts/verify-family-dispatch.sh b/scripts/verify-family-dispatch.sh
index e1194ee..b0b4509 100755
--- a/scripts/verify-family-dispatch.sh
+++ b/scripts/verify-family-dispatch.sh
@@ -1033,6 +1033,18 @@ def provider_segment(value):
     return text.split("-", 1)[0] if text else ""
 
 
+def model_pin_provider(family, model):
+    fam = provider_segment(family)
+    m = normalize_audit_text(model).strip().casefold()
+    if fam in {"codex", "gpt"} or m.startswith("gpt-") or re.match(r"^o[0-9]", m):
+        return "openai"
+    if fam == "gemini" or m.startswith("gemini-"):
+        return "google"
+    if fam == "claude" or m in {"opus", "sonnet", "haiku"} or m.startswith("claude-"):
+        return "anthropic"
+    return fam
+
+
 def strict_int(value):
     if isinstance(value, bool):
         return None
@@ -1419,6 +1431,22 @@ def version_at_least(raw, target):
 manifest_version = str(intent.get("manifest_version") or "").strip()
 gemini_legacy_requires_reason = version_at_least(manifest_version, (1, 10, 1))
 
+literal_pin_providers = {}
+for d in dispatches:
+    exp_model = (d.get("expected_model") or "").strip()
+    if exp_model and exp_model != "auto":
+        provider = model_pin_provider(d.get("family"), exp_model)
+        literal_pin_providers.setdefault(provider, []).append(d.get("dispatch_id", "<unnamed>"))
+if len(literal_pin_providers) > 1:
+    details = ", ".join(f"{provider}: {ids}" for provider, ids in sorted(literal_pin_providers.items()))
+    print(
+        "FAIL p14-model-pin-mixed-bundle: literal expected_model pins span "
+        f"multiple providers ({details}). Split provider-specific dispatch "
+        "bundles, or use expected_model: auto for cross-provider entries.",
+        file=sys.stderr,
+    )
+    sys.exit(1)
+
 for d in dispatches:
     did = d.get("dispatch_id", "<unnamed>")
     exp_model = (d.get("expected_model") or "").strip()
@@ -1476,16 +1504,21 @@ for d in dispatches:
         sys.exit(1)
     if exp_model == "auto":
         continue  # delegation is always safe under P14
-    # Literal expected_model. Require authoring_session_family.
-    if not authoring_session_family:
+    # Literal expected_model. Require authoring_session_family, except
+    # infer gpt when the entry itself is family:gpt with a gpt-* model.
+    effective_authoring_session_family = authoring_session_family
+    if not effective_authoring_session_family and fam == "gpt" and exp_model.lower().startswith("gpt-"):
+        effective_authoring_session_family = "gpt"
+    if not effective_authoring_session_family:
         print(
             f"FAIL p14-model-pin: {did} — expected_model={exp_model!r} is a "
             f"literal but intent lacks top-level `authoring_session_family`. "
             f"Under P14 (R-3), literal model pins require explicit "
             f"orchestrator-family attestation at the intent level. "
-            f"Set `authoring_session_family: <claude|codex|gemini>` at the "
-            f"intent's top level, or switch expected_model to 'auto' to "
-            f"delegate selection to the target CLI.",
+            f"Set `authoring_session_family: <claude|codex|gemini|gpt>` at "
+            f"the intent's top level, pass `--orchestrator-family gpt` when "
+            f"authoring GPT dispatch bundles, or switch expected_model to "
+            f"'auto' to delegate selection to the target CLI.",
             file=sys.stderr,
         )
         sys.exit(1)
@@ -1495,12 +1528,12 @@ for d in dispatches:
     # claude-sonnet share provider 'claude' and may self-select
     # models per P14's same-family carve-out).
     fam_provider = provider_segment(fam)
-    auth_provider = provider_segment(authoring_session_family)
+    auth_provider = provider_segment(effective_authoring_session_family)
     if fam_provider != auth_provider:
         print(
             f"FAIL p14-model-pin: {did} — family={fam!r} (provider {fam_provider!r}) "
             f"with literal expected_model={exp_model!r}, but intent "
-            f"authoring_session_family={authoring_session_family!r} "
+            f"authoring_session_family={effective_authoring_session_family!r} "
             f"(provider {auth_provider!r}). Framework P14 (R-3): the "
             f"orchestrator may not specify model versions for another "
             f"provider. Use `expected_model: auto` (wrapper delegates to "
diff --git a/scripts/verify-grep-gates.sh b/scripts/verify-grep-gates.sh
index 16b8c7c..54ccfb0 100755
--- a/scripts/verify-grep-gates.sh
+++ b/scripts/verify-grep-gates.sh
@@ -16,7 +16,10 @@ usage() {
 usage: bash scripts/verify-grep-gates.sh [--manifest <path>]
 
 Validates grep/rg gate commands in scope.cardinality_assertions[] and
-gate_prerequisites[]. With no --manifest, bundled examples are checked.
+gate_prerequisites[]. The v1.10.3 verify-authoring-constraints.py
+scanner is accepted as the scoped alternative for proximity, AC drift,
+and file-region token gates. With no --manifest, bundled examples are
+checked.
 USAGE
 }
 
@@ -259,6 +262,13 @@ for path in sys.argv[1:]:
     for section, name, command, expect in command_rows(manifest):
         if not command:
             continue
+        if "verify-authoring-constraints.py" in command:
+            if not re.search(r"verify-authoring-constraints\.py\s+(proximity|ac-impl-detail|token-scope)\b", command):
+                failures.append(
+                    f"{path}: {section}/{name}: verify-authoring-constraints.py command must name proximity, ac-impl-detail, or token-scope"
+                )
+            checked += 1
+            continue
         try:
             argv = shlex.split(command)
         except ValueError as exc:
diff --git a/scripts/verify-handoff-base.sh b/scripts/verify-handoff-base.sh
new file mode 100755
index 0000000..54d35d1
--- /dev/null
+++ b/scripts/verify-handoff-base.sh
@@ -0,0 +1,81 @@
+#!/usr/bin/env bash
+# verify-handoff-base.sh — fetch remote main and confirm a handoff's
+# declared base is fresh before implementation starts.
+
+set -euo pipefail
+
+usage() {
+  cat <<'USAGE'
+usage: bash scripts/verify-handoff-base.sh --handoff <path> [--repo <path>] [--remote origin] [--branch main]
+
+The handoff must contain one of:
+  handoff_base_sha: <sha>
+  handoff_base_ref: <sha>
+  base_sha: <sha>
+USAGE
+}
+
+handoff=""
+repo="."
+remote="origin"
+branch="main"
+
+while [[ $# -gt 0 ]]; do
+  case "$1" in
+    --handoff) shift; handoff="${1:-}" ;;
+    --repo) shift; repo="${1:-}" ;;
+    --remote) shift; remote="${1:-}" ;;
+    --branch) shift; branch="${1:-}" ;;
+    -h|--help) usage; exit 0 ;;
+    --*) usage >&2; exit 64 ;;
+    *) usage >&2; exit 64 ;;
+  esac
+  shift || true
+done
+
+if [[ -z "$handoff" || ! -r "$handoff" ]]; then
+  echo "verify-handoff-base: --handoff <readable-path> is required" >&2
+  exit 64
+fi
+if ! git -C "$repo" rev-parse --show-toplevel >/dev/null 2>&1; then
+  echo "verify-handoff-base: --repo is not a git repository: $repo" >&2
+  exit 64
+fi
+
+declared="$(
+  python3 - "$handoff" <<'PY'
+import re
+import sys
+text = open(sys.argv[1], encoding="utf-8", errors="replace").read()
+patterns = [
+    r"^handoff_base_sha:\s*([0-9a-f]{7,40})\s*$",
+    r"^handoff_base_ref:\s*([0-9a-f]{7,40})\s*$",
+    r"^base_sha:\s*([0-9a-f]{7,40})\s*$",
+]
+for pat in patterns:
+    m = re.search(pat, text, re.MULTILINE | re.IGNORECASE)
+    if m:
+        print(m.group(1))
+        break
+PY
+)"
+
+if [[ -z "$declared" ]]; then
+  echo "verify-handoff-base: no handoff_base_sha / handoff_base_ref / base_sha found in $handoff" >&2
+  exit 1
+fi
+
+git -C "$repo" fetch --quiet "$remote" "$branch"
+remote_sha="$(git -C "$repo" rev-parse "$remote/$branch")"
+declared_full="$(git -C "$repo" rev-parse "$declared^{commit}" 2>/dev/null || true)"
+
+if [[ -z "$declared_full" ]]; then
+  echo "verify-handoff-base: declared base is not a commit in repo: $declared" >&2
+  exit 1
+fi
+if [[ "$declared_full" != "$remote_sha" ]]; then
+  echo "verify-handoff-base: FAILED — handoff base $declared_full is stale; $remote/$branch is $remote_sha" >&2
+  exit 1
+fi
+
+echo "verify-handoff-base: OK ($remote/$branch at $remote_sha)"
diff --git a/scripts/verify-lifecycle.sh b/scripts/verify-lifecycle.sh
index 62ec2cc..65c926f 100755
--- a/scripts/verify-lifecycle.sh
+++ b/scripts/verify-lifecycle.sh
@@ -994,40 +994,63 @@ if mode == "strict-p3" and fallback_evidence_mode != "strict_p3":
     emit_status("manifest_valid")
     sys.exit(1)
 
-# Author families ← model_assignments[phase=A] AND model_assignments[phase=C].
-# Multi-author exclusion (gemini SPEC-ADV-5): collect EVERY family
-# carrying an authoring role, not just the first Phase A entry. If two
-# families co-author the spec or implementation, both must be excluded
-# from review by P3.
+# Author families. v1.10.3 introduces an explicit authorship split so
+# structural orchestration roles do not accidentally become deliverable
+# authors. When manifest.authorship.deliverable_author_families[] is
+# present, it is authoritative. Legacy manifests fall back to
+# model_assignments[A/C/D.4] authoring roles.
+def _string_list(value):
+    if isinstance(value, str):
+        return [value.strip()] if value.strip() else []
+    if isinstance(value, list):
+        return [item.strip() for item in value if isinstance(item, str) and item.strip()]
+    return []
+
+
 AUTHOR_ROLES = {"spec-author", "author", "implementation-author", "fix-author"}
+authorship = manifest.get("authorship") if isinstance(manifest.get("authorship"), dict) else {}
+explicit_authors = set(_string_list(authorship.get("deliverable_author_families")))
+if isinstance(authorship.get("deliverable_author_family"), str) and authorship.get("deliverable_author_family").strip():
+    explicit_authors.add(authorship.get("deliverable_author_family").strip())
+structural_orchestrators = set(_string_list(authorship.get("structural_orchestrator_families")))
+
 author_families = set()
-for entry in (manifest.get("model_assignments") or []):
-    if not isinstance(entry, dict):
-        continue
-    phase = (entry.get("phase") or "").strip()
-    if phase not in {"A", "C", "D.4"}:
-        continue
-    for fam, role in (entry.get("assignments") or {}).items():
-        if (role or "").strip() in AUTHOR_ROLES:
-            author_families.add((fam or "").strip())
+if explicit_authors:
+    author_families = explicit_authors
+else:
+    for entry in (manifest.get("model_assignments") or []):
+        if not isinstance(entry, dict):
+            continue
+        phase = (entry.get("phase") or "").strip()
+        if phase not in {"A", "C", "D.4"}:
+            continue
+        for fam, role in (entry.get("assignments") or {}).items():
+            fam_s = (fam or "").strip()
+            if (role or "").strip() in AUTHOR_ROLES and fam_s:
+                author_families.add(fam_s)
+    author_families -= structural_orchestrators
 
 if not author_families:
-    fail("manifest.model_assignments missing any author family in Phase A / C / D.4")
+    fail("manifest missing deliverable author family (authorship.deliverable_author_families[] or model_assignments A/C/D.4 author roles)")
     emit_status("manifest_valid")
     sys.exit(1)
 
 # author_family kept as the canonical Phase A author for diagnostic prose.
 author_family = ""
-for entry in (manifest.get("model_assignments") or []):
-    if isinstance(entry, dict) and (entry.get("phase") or "").strip() == "A":
-        for fam, role in (entry.get("assignments") or {}).items():
-            if (role or "").strip() in {"spec-author", "author"}:
-                author_family = (fam or "").strip()
-                break
-        break
-if not author_family:
-    # Fall back to the first author family in the multi-author set.
+if explicit_authors:
     author_family = sorted(author_families)[0]
+else:
+    for entry in (manifest.get("model_assignments") or []):
+        if isinstance(entry, dict) and (entry.get("phase") or "").strip() == "A":
+            for fam, role in (entry.get("assignments") or {}).items():
+                fam_s = (fam or "").strip()
+                if (role or "").strip() in {"spec-author", "author"} and fam_s in author_families:
+                    author_family = fam_s
+                    break
+            break
+    if not author_family:
+        # Fall back to the first author family in the multi-author set.
+        author_family = sorted(author_families)[0]
 
 author_providers = {provider_of(f) for f in author_families if f}
 author_provider = provider_of(author_family)
@@ -1606,6 +1629,11 @@ for (phase, role, fam) in expected:
         problems.append(f"invalid-field: receipt {key} round={rnd} provider_limited_fallback must be boolean")
     if "exit_code" in r and not isinstance(r.get("exit_code"), int):
         problems.append(f"invalid-field: receipt {key} round={rnd} exit_code must be integer")
+    actual_executed_family = (r.get("actual_executed_family") or fam)
+    if not isinstance(actual_executed_family, str) or not actual_executed_family.strip():
+        problems.append(f"invalid-field: receipt {key} round={rnd} actual_executed_family must be a non-empty string when present")
+        actual_executed_family = fam
+    actual_executed_family = actual_executed_family.strip()
 
     # Hash field regex validation (codex CODE-ALIGN-2, gemini CODE-ADV-4,
     # claude-sonnet F-6): every receipt SHA field must be 64-char hex
@@ -1641,6 +1669,12 @@ for (phase, role, fam) in expected:
             f"family={fam!r} is in the manifest's author-family set "
             f"(authors: {sorted(author_families)})"
         )
+    if actual_executed_family in author_families:
+        problems.append(
+            f"actual-executed-family-in-review: receipt {key} round={rnd} "
+            f"actual_executed_family={actual_executed_family!r} is in the "
+            f"manifest's deliverable-author set (authors: {sorted(author_families)})"
+        )
 
     # Adversarial provider-distinct (multi-author-aware). Codex
     # CODE-ALIGN-4: the waiver is only valid when the manifest entry
@@ -1648,13 +1682,13 @@ for (phase, role, fam) in expected:
     # ADR 0007 §4 (v1.6+): equivalence-class comparison via PROVIDER_EQUIVALENCE
     # so codex and gpt (both vendor=openai) cannot satisfy cross-provider
     # adversarial diversity against each other.
-    if role == "adversarial" and any(same_provider(fam, af) for af in author_families):
+    if role == "adversarial" and any(same_provider(actual_executed_family, af) for af in author_families):
         if not adversarial_waiver_satisfied(phase, fam):
-            fam_class = _equivalence_class(provider_of(fam))
+            fam_class = _equivalence_class(provider_of(actual_executed_family))
             author_classes = sorted({_equivalence_class(provider_of(af)) for af in author_families})
             problems.append(
                 f"same-provider-adversarial: receipt {key} round={rnd} "
-                f"family={fam!r} resolves to provider-equivalence class {fam_class!r} "
+                f"actual_executed_family={actual_executed_family!r} resolves to provider-equivalence class {fam_class!r} "
                 f"(via PROVIDER_EQUIVALENCE; ADR 0007 §4) which matches an author "
                 f"family's equivalence class (authors: {sorted(author_families)} → classes {author_classes}). "
                 f"codex and gpt are distinct families but share the openai provider — one cannot satisfy "
@@ -2671,6 +2705,14 @@ if inv_schema >= 2 or mode == "provider-limited-fallback":
         if not is_non_canonical:
             continue
         key_k = (ph_k, role_k, fam_k)
+        actual_k = r_k.get("actual_executed_family") or fam_k
+        if not isinstance(actual_k, str) or not actual_k.strip():
+            problems.append(
+                f"invalid-field: covering receipt {key_k} round={rnd_k} "
+                "actual_executed_family must be a non-empty string when present"
+            )
+            actual_k = fam_k
+        actual_k = actual_k.strip()
         # Author-family exclusion still applies to covering receipts.
         if fam_k in author_families:
             problems.append(
@@ -2678,6 +2720,12 @@ if inv_schema >= 2 or mode == "provider-limited-fallback":
                 f"family={fam_k!r} is in the author family set; a fallback "
                 f"receipt cannot be authored by the deliverable author"
             )
+        if actual_k in author_families:
+            problems.append(
+                f"actual-executed-family-in-fallback-coverage: receipt {key_k} round={rnd_k} "
+                f"actual_executed_family={actual_k!r} is in the author family set; "
+                f"a fallback receipt cannot be executed by the deliverable author"
+            )
         # Hash + frontmatter check for the covering receipt's output artifact.
         out_path_value_k = r_k.get("output_artifact_path")
         out_path_k = (
@@ -3332,6 +3380,7 @@ def _load_orchestrator_artifacts(inv):
 
 
 def _validate_orchestrator_artifact(item, inv, d2_d5_families, manifest_obj,
+                                    deliverable_author_families,
                                     provider_equality_widened=False):
     """Return a list of problem strings (empty on success). Fires the
     five v1.9.5 diagnostics:
@@ -3367,6 +3416,14 @@ def _validate_orchestrator_artifact(item, inv, d2_d5_families, manifest_obj,
     phase = item.get("phase")
     role = item.get("role")
     fam = item.get("author_family")
+    actual_fam = item.get("actual_executed_family") or fam
+    if not isinstance(actual_fam, str) or not actual_fam.strip():
+        out.append(
+            f"orchestrator-artifact-actual-executor-invalid: artifact_id={aid!r} "
+            "actual_executed_family must be a non-empty string when present"
+        )
+        actual_fam = fam
+    actual_fam = actual_fam.strip() if isinstance(actual_fam, str) else actual_fam
 
     # 2. output_artifact_path exists + sha256 matches.
     out_path_value = item.get("output_artifact_path")
@@ -3484,6 +3541,16 @@ def _validate_orchestrator_artifact(item, inv, d2_d5_families, manifest_obj,
                     f"re_adjudication_ref={raref!r} does not resolve in manifest.re_adjudication_queue"
                 )
 
+    if phase in ("B.3", "D.3", "D.6") and any(
+        same_provider(actual_fam, af) for af in deliverable_author_families
+    ):
+        out.append(
+            f"orchestrator-artifact-breakpoint-executor-overlap: artifact_id={aid!r} "
+            f"phase={phase!r} actual_executed_family={actual_fam!r} overlaps "
+            f"deliverable author family set ({sorted(deliverable_author_families)}); "
+            "B.3/D.3/D.6 break-point artifacts must be executed by a non-author family"
+        )
+
     return out
 
 
@@ -3537,7 +3604,7 @@ if orchestrator_artifacts_list:
     for a in orchestrator_artifacts_list:
         problems.extend(
             _validate_orchestrator_artifact(
-                a, inventory, _d2_d5_families, manifest,
+                a, inventory, _d2_d5_families, manifest, author_families,
                 provider_equality_widened=_provider_equality_widened,
             )
         )
diff --git a/scripts/verify-post-d6-scope.sh b/scripts/verify-post-d6-scope.sh
new file mode 100755
index 0000000..107f72f
--- /dev/null
+++ b/scripts/verify-post-d6-scope.sh
@@ -0,0 +1,81 @@
+#!/usr/bin/env bash
+# verify-post-d6-scope.sh — fail post-D.6 normative edits unless they
+# carry an explicit re-review or non-normative scope-down disposition.
+
+set -euo pipefail
+
+usage() {
+  cat <<'USAGE'
+usage: bash scripts/verify-post-d6-scope.sh --base <git-ref> [--allow-marker-regex <regex>] <path>...
+
+Checks git diff against <git-ref>. Changed markdown/template/spec paths
+must contain a disposition marker such as:
+  post_d6_change_disposition: re_reviewed
+  post_d6_change_disposition: scope_down_non_normative
+USAGE
+}
+
+base=""
+allow_marker='post[_ -]?d6[_ -]?change[_ -]?disposition:[[:space:]]*(re[_ -]?reviewed|scope[_ -]?down[_ -]?non[_ -]?normative)'
+paths=()
+
+while [[ $# -gt 0 ]]; do
+  case "$1" in
+    --base)
+      shift
+      base="${1:-}"
+      ;;
+    --allow-marker-regex)
+      shift
+      allow_marker="${1:-}"
+      ;;
+    -h|--help)
+      usage
+      exit 0
+      ;;
+    --*)
+      usage >&2
+      exit 64
+      ;;
+    *)
+      paths+=("$1")
+      ;;
+  esac
+  shift || true
+done
+
+if [[ -z "$base" || ${#paths[@]} -eq 0 ]]; then
+  usage >&2
+  exit 64
+fi
+
+if ! git rev-parse --verify "$base^{commit}" >/dev/null 2>&1; then
+  echo "verify-post-d6-scope: base ref not found: $base" >&2
+  exit 2
+fi
+
+mapfile -t changed < <(git diff --name-only "$base" -- "${paths[@]}")
+failures=()
+for file in "${changed[@]}"; do
+  case "$file" in
+    *.md|*.yaml|*.yml) ;;
+    *) continue ;;
+  esac
+  if [[ ! -f "$file" ]]; then
+    continue
+  fi
+  if grep -qiE "$allow_marker" "$file"; then
+    continue
+  fi
+  failures+=("$file")
+done
+
+if [[ ${#failures[@]} -gt 0 ]]; then
+  echo "verify-post-d6-scope: FAILED — post-D.6 normative-looking edits lack disposition marker" >&2
+  for f in "${failures[@]}"; do
+    echo "  - $f" >&2
+  done
+  exit 1
+fi
+
+echo "verify-post-d6-scope: OK (${#changed[@]} changed path(s) inspected)"
diff --git a/templates/02-phase-dispatch-handoff.md b/templates/02-phase-dispatch-handoff.md
index 4647afe..91a6270 100644
--- a/templates/02-phase-dispatch-handoff.md
+++ b/templates/02-phase-dispatch-handoff.md
@@ -278,7 +278,7 @@ files co-located with the deliverable's review-board:
   # reviewer overlap with the explicit author set, while the legacy
   # proxy stays advisory-only. Setting BOTH is permitted (the explicit
   # fields take precedence).
-  authoring_session_family: <codex | gemini | claude>   # optional if all expected_model are 'auto'
+  authoring_session_family: <codex | gemini | claude | gpt>   # optional if all expected_model are 'auto'; family:gpt + gpt-* literal may be inferred
 
   # v1.7.0+ F34: dispatch identity split (Issue #18). These three
   # fields separate the four identities that overload the legacy
@@ -302,6 +302,10 @@ files co-located with the deliverable's review-board:
   deliverable_author_family: <codex | gemini | claude | claude-opus | gpt> | null  # v1.7.0 optional
   deliverable_author_families: []                               # v1.7.0 optional list of family ids
 
+  # v1.10.3: literal expected_model pins may not span multiple
+  # providers in one dispatch bundle. Split GPT/Claude/Gemini literal
+  # pins into provider-specific bundles, or use expected_model: auto.
+
   # v1.4+ M8 (optional): repo-relative path naming the boundary root
   # for this intent's expected_artifact / dispatch-result / .prompts /
   # .raw paths. When absent, the legacy default <bundle>/review-board
@@ -416,6 +420,7 @@ files co-located with the deliverable's review-board:
       capture_id:                    <wrapper-generated per-execution id>
       round:                         <review round; defaults to 1 for legacy rows>
       family:                        <fam>
+      actual_executed_family:        <fam>              # v1.10.3; the family that actually ran, not a predeclared fallback label
       role:                          <role>
       execution_provider:            <fam>              # MUST equal intent.expected_provider
       execution_cli:                 <cli>              # MUST equal intent.expected_cli; for family=gpt this is 'codex' (substrate)
@@ -772,7 +777,7 @@ avoid "write exactly one file" language and should not ask Gemini to
 use `write_file`; the wrapper writes the artifact from raw stdout
 after the CLI exits and records any collision with a pre-existing
 tool-written artifact. The streamed markdown must include verdict
-frontmatter, a heading, and a `## Verdict` section; completed Gemini
+frontmatter, an H1 heading (`# ...`), and a `## Verdict` section; completed Gemini
 reviews with empty or non-verdict stdout are failed evidence.
 
 ### v1.7.0 wrapper flags (F37 — parallel sibling-slot attestation)
@@ -801,7 +806,10 @@ records the id on both `dispatch-result.yaml` and (when
 `--append-receipt`) the lifecycle receipt; `verify-lifecycle.sh
 --mode strict-p3` for v1.7.0 manifests requires either a shared batch
 id across all sibling receipts OR an explicit
-`sequential_dispatch_caveat` on every one.
+`sequential_dispatch_caveat` on every one. v1.10.3 wrapper receipts
+auto-fill a deterministic batch id for B.1/B.2/D.2/D.5 sibling phases
+when neither explicit flag is present, but operators should still pass
+a human-readable batch id for real parallel waves.
 
 ### GPT (Codex substrate) final-message contract (F36, v1.7.0)
 
diff --git a/templates/07-final-approval-gate.md b/templates/07-final-approval-gate.md
index ccf8d35..b887d42 100644
--- a/templates/07-final-approval-gate.md
+++ b/templates/07-final-approval-gate.md
@@ -177,12 +177,21 @@ parse the table without prose ambiguity — Result column uses exact
 tokens `PASSED` / `FAILED`; Evidence-class column uses an allowed
 tag set.
 
+**Honest gated / withheld D.6 (v1.10.3+).** If the gate cannot carry
+passing evidence, do not omit D.6 and do not write a passing table.
+Set frontmatter `status: gated` or `status: withheld`, include
+`halt_reason: <why>`, omit all `PASSED` gate-table rows, and validate
+with `scripts/verify-d6-gate.sh --allow-gated <artifact>`. A gated or
+withheld artifact never certifies strict-P3 and `--strict-p3` rejects it.
+
 ```markdown
 ---
 id: <DELIVERABLE_ID>-final-approval
 deliverable_id: <DELIVERABLE_ID>
 role: final-approval
-status: passed | failed
+status: passed | failed | gated | withheld
+deliverable_manifest_path: <relative path from this artifact to manifest>
+halt_reason: <required only when status is gated or withheld>
 ---
 
 # Final-Approval Gate — <DELIVERABLE_ID>
diff --git a/templates/08-retrospective.md b/templates/08-retrospective.md
index b51154f..d6a84cf 100644
--- a/templates/08-retrospective.md
+++ b/templates/08-retrospective.md
@@ -136,6 +136,13 @@ historical_receipt_gaps: []   # replay-required / superseded / accepted-non-bloc
 gate_only_invariants: []      # gate-only claims with rationale + reconciliation requirement
 convergence_metrics: []       # repeated finding clusters + count + families
 
+# v1.10.3 (PR #160 adopter-retro remediation).
+authorship:
+  deliverable_author_families: []
+  structural_orchestrator_families: []
+actual_executed_family_notes: []   # any B.3/D.3/D.6 executor-vs-author break-point caveats
+post_d6_change_disposition: <n/a | re_reviewed | scope_down_non_normative>
+
 When `mode_label: outside-framework direct implementation`, the section
 MUST instead state explicitly: "no framework lifecycle was run; this
 retro records observation only and does not certify closure." All path
diff --git a/templates/12-spec-author.md b/templates/12-spec-author.md
index 3b0040d..b70cb7e 100644
--- a/templates/12-spec-author.md
+++ b/templates/12-spec-author.md
@@ -92,6 +92,21 @@ structural defects, not editorial issues.
   / `<CARDINALITY_ASSERTIONS?>`. Your spec must not promise work outside
   the allowed paths or violate cardinality assertions.
 
+**v1.10.3 authoring constraints.**
+
+- Declare the concurrency / locking envelope explicitly when the design
+  mentions cleanup, leases, worktrees, locks, or concurrent writers:
+  `single-operator-crash-safe`, `multi-writer-mutual-exclusion`, or
+  `no-shared-state`. Do not widen a crash-safety claim into a
+  multi-writer guarantee in prose.
+- Acceptance criteria describe observable behavior, not implementation
+  prescriptions. Do not put function names, storage types, SQL keywords,
+  or snake_case implementation identifiers in acceptance criteria unless
+  the user explicitly made that surface public API.
+- Before submitting, run any applicable authoring gates, for example:
+  `python3 scripts/verify-authoring-constraints.py ac-impl-detail --path <spec>`
+  and proximity checks for forbidden bundled concepts.
+
 **Output.** Write the spec to the single path in `<ARTIFACT_OUTPUT_PATHS>`.
 Frontmatter:
 
diff --git a/templates/13-implementation-author.md b/templates/13-implementation-author.md
index 2076ec4..547f3dd 100644
--- a/templates/13-implementation-author.md
+++ b/templates/13-implementation-author.md
@@ -74,6 +74,11 @@ certification of the underlying work.
     `<FORBIDDEN_SYMBOLS?>`.
 11. Run the cardinality assertions (`<CARDINALITY_ASSERTIONS?>`) and
     confirm each passes.
+12. If you claim cleanup, locking, lease release, or abandoned-worktree
+    removal behavior, add or run an executable test/fixture that proves
+    the claim. Prose such as "git worktree prune cleans this up" is not
+    evidence unless the command is actually exercised in the declared
+    concurrency envelope.
 
 **Task-ordering rules.**
 
diff --git a/templates/15-verifier.md b/templates/15-verifier.md
index 20ad866..83ce12b 100644
--- a/templates/15-verifier.md
+++ b/templates/15-verifier.md
@@ -109,6 +109,11 @@ closure.
 
 **Per-blocker verification procedure.**
 
+**Verdict line discipline (v1.10.3+).** The first nonblank line under
+`## Verdict` must be exactly one canonical verdict word/phrase:
+`Approve`, `Request changes`, `Reject`, or `Concur`. Do not write
+`Verified`; use `Approve` when the verified gate passes.
+
 For each preserved blocker in `<CANONICAL_VERDICT_PATH>`:
 
 1. Reproduce the original failure against the pre-fix commit. Record the
diff --git a/templates/24-meta-orchestrator-kickoff.md b/templates/24-meta-orchestrator-kickoff.md
index 204ebdd..0a7c8da 100644
--- a/templates/24-meta-orchestrator-kickoff.md
+++ b/templates/24-meta-orchestrator-kickoff.md
@@ -341,7 +341,9 @@ orchestrator halted before D.6 and E").
    (typically `bash scripts/verify-all.sh`, `git diff --check`,
    `bash scripts/verify-frontmatter.sh`, plus any deliverable-specific
    fixture invocations). Commands are quoted verbatim; placeholders
-   are forbidden.
+   are forbidden. Adopter handoffs use
+   `bash scripts/verify-all.sh --adopter-mode --manifest <manifest>`
+   when the framework is installed as a submodule.
 8. **Commit / tag / push / merge / issue-closure policy.** Which
    release actions the session may perform vs which are deferred to
    the maintainer. Defaults to "all deferred to maintainer." A row
@@ -357,7 +359,9 @@ orchestrator halted before D.6 and E").
 Mechanical verification: a regression fixture pair lives at
 `examples/meta-orchestrator-handoff/{good-full-checklist.md,
 bad-no-fallback-continuation.md}`; the checker is
-`scripts/check-meta-orchestrator-handoff.sh`. The bad fixture is
+`scripts/check-meta-orchestrator-handoff.sh`. Use
+`--explain-regex` when a draft fails so the missing marker/content
+contract is visible. The bad fixture is
 exactly the v1.5.0 incident shape (it warns not to fabricate evidence
 but omits fields 5, 7, 8, and 9). The good fixture is the canonical
 9-field handoff and is wired into `scripts/verify-all.sh` as a
@@ -365,6 +369,11 @@ PASS expectation. Future Meta Orchestrators authoring a one-shot
 handoff prompt SHOULD run the checker against their draft before
 emitting it.
 
+Before handing off an adopter implementation, record the handoff base
+commit and run `bash scripts/verify-handoff-base.sh --handoff <prompt>
+--repo <adopter-root>` so stale submodule or origin/main assumptions are
+found before Phase C begins.
+
 Cross-reference: `playbook.md § Meta-orchestrator role § Standard
 outputs § O7. One-shot implementation-orchestrator handoff prompt`.
 

===== END PR #63 DIFF =====
