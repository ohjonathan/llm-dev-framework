---
id: framework-integrity-remediation-B.1-gemini-adversarial
deliverable_id: framework-integrity-remediation
phase: B.1
role: adversarial
family: gemini
evidence_labels_used: [static-inspection]
status: completed
---

# Adversarial Review — framework-integrity-remediation / B.1 / gemini

## 1. Assumption attack
| Assumption | Why it might be wrong | Impact if wrong |
|------------|------------------------|-----------------|
| The orchestrator will provide `verify-lifecycle-claim.sh` with the correct arguments in CI. | §4.11 adds it to the `checks=()` array without arguments. The script's arg parser (§4.9) requires explicit flags like `--retro`. | The conformance suite (`verify-all.sh`) will fail with a usage error (exit 64) on every run, blocking all future PRs. |
| The verifier can mechanically enforce "one Product verdict per executed Phase B board". | The verifier only sees the list of paths provided in the retro. It has no mechanism to discover how many rounds actually executed. | Orchestrator can drop unfavorable Product verdicts by simply omitting them from the retro list, bypassing the P18 mandate. |

## 2. Failure mode analysis
| Failure | How it happens | Would we notice? |
|---------|----------------|-------------------|
| Same-provider adversarial review bypasses P3 checks. | The retro schema (§4.6) omits `author_family`. The verifier (§4.9) checks for ≥3 providers but cannot assert the adversarial family differs from the author. | No. The verifier will emit a PASS if 3 distinct providers exist on the board, even if the adversarial reviewer shares the author's provider. |
| Hollow artifact bypass | Orchestrator uses "Not applicable" or a YAML literal block instead of the exact strings `TBD/TODO/empty/whitespace/n.a.` | No. The verifier's naive value-matching will PASS the hollow claim. |

## 3. Diagram completeness attack
The State Machine diagram (§10.2) shows `--postmortem` side branch asserting `authoring_family` and `non_author_attestations` rules. However, it fails to show how the script discovers the author's provider vs the attestor's provider for the retro flow. It accurately reflects the incomplete implementation design.

## 4. Edge case inventory
- `verify-all.sh` running `verify-lifecycle-claim.sh` without arguments (exit 64).
- `phase_b_product_verdict_paths` containing only 1 entry when 5 rounds were executed.
- `author_family: gemini`, board: `gemini` (adv), `claude` (peer), `codex` (align). Verifier sees 3 providers, fails to detect the P3 violation.
- YAML multiline strings used to bypass hollow-value checks.

## 5. Security surface
The core security surface is the mechanical verifier (`verify-lifecycle-claim.sh`). Its primary weakness is relying purely on the self-reported inputs in the retrospective document without cross-referencing the actual `review-board/` state or the `dispatch-intent.yaml` history to discover dropped rounds or author families.

## 6. Blind-spot identification
The author assumes `verify-all.sh` provides a mechanism to pass arguments to scripts in the `checks=()` array, which it does not. The author also assumes that checking `len >= 1` is equivalent to checking "all executed rounds".

## 7. Risk-assessment override
The author rated this `high` risk. I agree. The amendment is meant to repair a critical framework-integrity failure, but introduces mechanical gaps that allow the exact same hollow-artifact and label-laundering bypasses it intends to stop.

## 8. Issues found

### Blocking (Critical)
| ID | Description | Location | Evidence | Reproduction | Observed vs expected | Suggested action |
|----|-------------|----------|----------|--------------|----------------------|------------------|
| X-1 | `verify-all.sh` integration broken due to missing arguments | spec-v1.0.md:§4.11 | static-inspection | Add script to `checks` array, run `verify-all.sh`. It invokes script with no args. | Observed exit 64 (usage error) breaking CI. Expected a zero-argument glob mode or explicit argument passing. | Add a zero-argument mode to `verify-lifecycle-claim.sh` that globs `docs/retros/*.md`, or specify how `verify-all.sh` passes the paths. |
| X-2 | Product-verdict "all executed rounds" enforcement is impossible | spec-v1.0.md:§4.1 | static-inspection | Execute 3 Phase B rounds. Cite only round 1 in retro. Verifier checks `len >= 1` and passes. | Observed verifier passing incomplete lifecycle backing. Expected cross-check against `review-board/` to find all executed rounds. | Downgrade P18 prose to match the `≥1` enforcement capability, or require the verifier to glob `review-board/`. |
| X-3 | Adversarial-family provider distinctness (P3) is not enforced | spec-v1.0.md:§4.9 | static-inspection | Author = `gemini`. Board = `gemini` (adv), `claude`, `codex`. Verifier sees 3 providers and passes. | Observed same-provider adversarial review bypassing checks. Expected verifier to assert adversarial provider != author provider. | Add `author_family` to the schema in §4.6 and update §4.9 to assert distinctness against it. |

### Should-fix (Major)
| ID | Description | Location | Evidence | Reproduction | Observed vs expected | Suggested action |
|----|-------------|----------|----------|--------------|----------------------|------------------|
| X-4 | "Hollow-value" bypass via strings not in reject list | spec-v1.0.md:§4.9 | static-inspection | Set `phase_a_spec_path: "Not applicable"`. | Observed verifier passing hollow claim. Expected regex for common bypasses. | Use regex to reject broader hollow patterns, or strictly assert path formatting. |

### Minor
- The postmortem promotion-gate is deferred to a later patch (§5.5), leaving the `non_author_attestations` requirement un-enforced mechanically for the duration of v1.4.1.

## 9. Verdict
Needs Fixes

## 10. Notes
The amendment is structurally sound in its doctrine, but the mechanical verifier implementation falls short of the promises made in P18. Fixing the `verify-all.sh` integration and the P3 distinctness check are mandatory before implementation begins.
