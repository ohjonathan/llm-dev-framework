# V2-I95 Artifact Library — Codex advisory docs/template review (Round 2)

Target: `claude/i95-artifacts@7c14e313fe796a4a150a11e82a07db9863e59dd9` (PR #237, issue #236), reviewed against `origin/main@1bee505bdf6bded473bef170bc893c6d652a64bb`.

## Disposition

**No in-scope BLOCKER found. The two Round-1 fixes are correct and complete for the stated contract.** This is an independent advisory recommendation only: it is not strict-P3 evidence, certifies nothing, and grants no merge, issue-closure, tag, or release authority.

## Round-1 fix confirmation

1. **PASS — required neutrality fields** (`scripts/verify-artifact-library.sh:183`). `evidence_effect` and `strict_p3_evidence` are in the unconditional required-field loop, then value-pinned to string `none` and boolean `false` at lines 218–221. Independent mutations deleting either field separately or both together were rejected, so a template cannot drop them and pass as the former seven-key dialect.
2. **PASS — full boundary-six prohibition set** (`scripts/verify-artifact-library.sh:126`). The set contains all 11 required tokens and lines 232–235 apply it to each of the six required filenames. Removing each token independently from `pr-description.md` produced 11/11 rejections; none of the 11 can be stripped from a boundary-six template and pass.
3. **PASS — falsification accelerators retain the smaller universal core** (`scripts/verify-artifact-library.sh:115`). The four-token core applies to every accelerator, while the 11-token extension is guarded by membership in `REQUIRED_FILES`. The pristine combined library passed with all ten templates, and a test fixture reducing each of the four V2-I127 templates to exactly the universal four-token core also passed.

## Remaining-axis review

- **Metadata compatibility:** all ten shipped templates use the documented nine required keys; every `id` equals its filename stem; versions and categories validate; and the six new templates use the allowed `github-adapter` category. Missing keys, id mismatch, duplicate ids, invalid categories, and non-list collection fields fail.
- **Fail-closed behavior:** the real library and the built-in mutation battery passed. Independent probes reproduced exit 1 with the explicit hard-failure diagnostic when `python3` was unavailable and when Python was available without PyYAML; duplicate YAML keys were rejected. No verifier false-pass affecting a required boundary was reproduced.
- **Template usability and neutrality:** the six templates have clear fill-in placeholders, identify canonical-source expectations, require truthful held/incomplete/skipped/unavailable reporting where relevant, and do not claim evidence creation or upgrade, certification, D.6 approval, merge readiness/authority, issue closure, tagging, or release authority.
- **Lifecycle/scope neutrality:** `lifecycle_effect: none`, `evidence_effect: none`, and `strict_p3_evidence: false` are mechanically enforced across the combined library. The diff does not modify templates `00`–`24`, the four shipped falsification templates, receipts, verdict/dispatch/D.6/certification machinery, manifest schemas, or release authority; the only governed-gate change is registration of the positive check and selftest in `scripts/verify-all.sh:91` and `scripts/verify-all.sh:2099`.

## Findings

No BLOCKER findings.

- **SEVERITY: NON-BLOCKING** — `scripts/verify-artifact-library.sh:183` — The verifier requires all nine contract keys but currently permits unknown additional top-level keys (an added tenth `artifact_type` key passed). The proposal describes its metadata as a minimum, so this is not a defect in the reviewed tranche; if “nine-key dialect” is intended to become a closed schema, add an allowed-key check and mutation before accepting future library extensions.

## Checks performed

- `bash -n scripts/verify-artifact-library.sh` — pass
- `bash scripts/verify-artifact-library.sh` — pass, 10 templates
- `bash scripts/verify-artifact-library.sh --selftest` — pass, all built-in mutations rejected
- Independent mutation matrix — both required fields rejected when absent (separately and together); all 11 boundary-six token removals rejected; duplicate key rejected; four V2-I127 templates accepted under the universal core
- Missing-`python3` and missing-PyYAML probes — both hard-failed with exit 1
- `git diff --check origin/main...HEAD` — pass
