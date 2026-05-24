---
id: v1-9-6-self-receipting-dogfood-readjudication-D.2-codex-adversarial
deliverable_id: v1-9-6-self-receipting-dogfood-readjudication
phase: D.2
role: adversarial
family: codex
provider: openai
status: completed
verifier_model: gpt-5.5
captured_at: 2026-05-23T23:40:00Z
transcripts:
  - path: review-board/v1-9-6-codex-transcripts/d2-adversarial-prompt.txt
    sha256: 43d531032124aa832af02a9041ca188584921359376a26022df89f9e003bea34
  - path: review-board/v1-9-6-codex-transcripts/d2-adversarial-output.txt
    sha256: f7efbcfc31f8e27da9edc07a1a4aee468fff9dde0a3a93e4d8b6b3af672d6386
evidence_labels_used:
  - direct-run
---

# D.2 Adversarial Review — codex (gpt-5.5)

Codex was dispatched via `codex exec` to probe the v1.9.6 widening for bypasses and exploitable failure modes.

## Eight-dimension adversarial verdict (verbatim)

```
AD1: Bypass Found
  - `scripts/verify-lifecycle.sh:790` calls `.strip()` and `_ver_tuple()` at `:1065`; `"1.9.6.0"` still
    evaluates True, and unquoted YAML `1.9.6` parses as a string, so those do not bypass.
  - `"1.9.6-rc1"` or `"v1.9.6"` parse to `(0,0,0)` and silently keep the legacy family-equality rule at
    `:3299`. Schema enum rejects those, but `verify-lifecycle.sh` itself does not schema-validate the
    manifest, so direct lifecycle use can be tricked into opt-out.

AD2: No-bypass
  - `provider_of()` at `scripts/verify-lifecycle.sh:272` takes the first hyphen segment. `same_provider(
    "claude", "claude-sonnet")` at `:305` compares `claude` to `claude`, both mapped to `anthropic`, so the
    widened rule fires.

AD3: Bypass Found
  - The orchestrator-artifact check at `scripts/verify-lifecycle.sh:3241` only requires `re_adjudication_ref`
    to match some `manifest.re_adjudication_queue[].id`. It does not validate that the queue item's
    `blocked_family_ref` is real; that is deferred to `scripts/verify-re-adjudication.sh:226`.
  - This is exploitable if operators run only `verify-lifecycle.sh` and treat it as complete.

AD4: Caveat
  - The rerun artifact binds the exact prompt and Gemini stdout with SHA-256s, and the current files match
    the declared digests. That prevents silent transcript mutation, but it does not prove there were no
    discarded Gemini attempts before the committed prompt/output pair.

AD5: No-bypass
  - `_ver_tuple("1.9.7")` gives `(1,9,7)`, so `:3299` keeps provider equality enabled.

AD6: Caveat
  - `any(...)` over an empty `d2_d5_families` set is False at `scripts/verify-lifecycle.sh:3222`, so the
    re-adjudication rule is dormant. That should not certify a bad slice by itself because missing D.2/D.5
    receipt coverage is validated elsewhere, but this specific rule contributes nothing in that malformed
    inventory state.

AD7: No-bypass
  - For `manifest_version: "1.9.5"`, `:3299` evaluates False and the old `fam in d2_d5_families` branch at
    `:3228` still runs. It does not lose validation that v1.9.5 already had; it only preserves the known
    same-provider/different-family gap.

AD8: Caveat
  - Nothing cryptographic stops editing `rerun-output.txt` and updating the frontmatter SHA to match. The
    hash is tamper-evidence only if anchored by operator discipline, review, and git history.

ADVERSARIAL VERDICT: Request Further Fixes

Top concerns:
- Harden `manifest_version` parsing in `verify-lifecycle.sh`; malformed v1.9.6-ish strings must fail closed,
  not downgrade.
- Either validate queue item integrity inside the orchestrator-artifact path or make
  `verify-re-adjudication.sh` a required gate for manifests with queue refs.
- Treat Gemini transcript hashes as tamper-evidence, not anti-forgery provenance.
```

## Findings

| ID | Severity | Description | Required action |
|---|---|---|---|
| F1-ADV | should-fix-deferred | Malformed `manifest_version` strings (`"1.9.6-rc1"`, `"v1.9.6"`) parse to `(0,0,0)` in `_ver_tuple()`, silently downgrading every version-gated rule (NOT just v1.9.6's). This is a pre-existing latent issue, not introduced by v1.9.6. | Pre-existing layering: `verify-schema.sh` rejects out-of-enum values before `verify-lifecycle.sh` runs in the canonical pipeline. Document as v1.9.7 hardening candidate. |
| F2-ADV | should-fix-deferred | `verify-lifecycle.sh` checks that `re_adjudication_ref` resolves to a queue id; queue item integrity (whether `blocked_family_ref` resolves to harness_blocked_*) is checked by `verify-re-adjudication.sh`. Running only `verify-lifecycle.sh` would miss the latter. | Pre-existing layering. Both scripts run in `verify-all.sh`. Add a doctrine note that operators MUST run both. v1.9.7 candidate: consider folding into a single gate. |
| F3-ADV | caveat | Gemini transcript SHAs are tamper-evidence, not anti-forgery provenance. | Acknowledged in the rerun artifact's "What this artifact does NOT do" section. v1.9.7 candidate: ship the transcripts under git so commit history anchors the binding. |

## Verdict

**Request Further Fixes** — three should-fix-deferred caveats, all pre-existing layering or framework-level concerns NOT introduced by v1.9.6. None block v1.9.6's narrow rule-widening + Gemini-rerun scope. D.4 will record these as v1.9.7 candidates rather than in-slice fixes.
