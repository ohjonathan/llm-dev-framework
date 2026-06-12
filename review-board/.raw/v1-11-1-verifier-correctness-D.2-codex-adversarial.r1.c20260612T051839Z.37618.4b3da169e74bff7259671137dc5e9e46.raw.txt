---
phase: "D.2"
role: "adversarial"
family: "codex"
deliverable_id: "v1-11-1-verifier-correctness"
status: "completed"
---
# D.2 Adversarial Review - v1-11-1-verifier-correctness

## Findings

ADV-1 - blocker - `scripts/verify-lifecycle.sh:1163`

Empty-string families still make B.1/D.2 look non-hollow, then contribute no expected receipts. The hollow check tests only the role:

```yaml
manifest_version: "1.7.1"
id: lifecycle-strict-happy-fixture
model_assignments:
  - phase: A
    assignments: { claude-opus: spec-author }
  - phase: B.1
    assignments: { "": peer }
  - phase: D.2
    assignments: { "": adversarial }
  - phase: D.5
    assignments:
      codex: verifier
      gemini: verifier
      claude-sonnet: verifier
lifecycle_receipt_inventory_path: receipts-d5-only.yaml
```

I built `receipts-d5-only.yaml` by filtering `examples/lifecycle-receipt-fixtures/receipts-strict-happy.yaml` down to only D.5 receipts, then ran:

```bash
LLM_DEV_TEST_FIXTURE=1 bash scripts/verify-lifecycle.sh "$tmp/manifest.yaml" --mode strict-p3 --skip-dispatch-verification
```

Observed: exit 0 with `verify-lifecycle: status=strict_p3_review_complete`, with no B.1/D.2 receipts required. Exact code path: `_engineering_role_present()` ignores the family key, while expected tuple construction later drops empty families at `scripts/verify-lifecycle.sh:1216`.

ADV-2 - blocker - `scripts/verify-p3.sh:592`

A same-vendor substitute still slips through at `manifest_version: "1.11.1"` via case variants. Attack input used a valid codex author and an uppercase OpenAI substitute:

```yaml
manifest_version: "1.11.1"
model_assignments:
  - phase: A
    assignments: { codex-cli: spec-author }
  - phase: B.1
    assignments: { claude-sonnet: peer, gemini-cli: adversarial, claude-opus: alignment }
  - phase: D.2
    assignments: { claude-sonnet: peer, gemini-cli: adversarial, claude-opus: alignment }
  - phase: D.5
    assignments: { claude-sonnet: verifier, gemini-cli: verifier, claude-opus: verifier }
reviewer_family_substitutes:
  - primary: gemini-cli
    substitute: GPT-4
    lens: adversarial
    condition: case variant
```

Observed:

```text
rc=0
verify-p3: OK - all manifests satisfy strict P3
```

The lowercase fixture `gpt-4` fails as intended, but `_provider_of()` and `_equivalence_class()` do no lowercase/trim normalization, so `GPT` falls through the lowercase equivalence table instead of resolving to `openai`.

ADV-3 - should-fix - `scripts/verify-gate-commands.sh:325`

Malformed numeric expectations can still false-pass in standalone `verify-gate-commands.sh`. Attack input:

```yaml
manifest_version: "1.11.1"
id: bad-empty-n
scope:
  cardinality_assertions:
    - name: bad-empty-n
      command: "echo 5"
      expect: "gte:"
```

Observed:

```text
rc=0
PASS  cardinality/bad-empty-n - gte: (got 5)
verify-gate-commands: OK (1 passed)
```

`check-jsonschema` would reject this shape, so this is not a full-suite bypass. It is still a verifier false-pass in the A1 surface: the standalone runner accepts an invalid threshold and treats it like zero instead of failing closed as malformed input.

## Verdict

Request changes

A2 and A3 still have concrete false-pass paths at the target version. A1 has a standalone malformed-expectation false-pass. I also ran the committed fixtures and `bash scripts/verify-all.sh`; they pass, and my A7 schema probes for historical versions, invalid `pre_a.entry`, and missing `entry` behaved as intended.
