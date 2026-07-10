# Positive `gpt`-family fixture — design-only (v1.6)

This PR ships the negative fixture
(`manifest-codex-gpt-same-provider-adversarial.yaml`) that exercises
the ADR 0007 §4 same-vendor guardrail. The **positive** fixture — a
real `gpt`-family verified dispatch bundle — is intentionally
**not** included as committed artifacts. It cannot be generated
without an actual live dispatch through `codex exec` with a gpt-*
model that is admitted by the operator's ChatGPT account, and the
framework's no-fabrication guardrail forbids hand-authored dispatch
results / forged transcripts / synthetic hashes.

## What's blocking a positive fixture today

1. **Sandboxing.** The agent running this PR was not permitted to
   invoke `codex exec --dangerously-bypass-approvals-and-sandbox`
   (Claude Code's auto-mode classifier categorises that as a
   nested-unsafe-agent action). The host operator can run it directly.
2. **Model admission.** Empirical probe via the wrapper shows codex
   CLI 0.130.0 + ChatGPT-account auth rejects `gpt-5` with HTTP 400
   "`gpt-5` model is not supported when using Codex with a ChatGPT
   account." A different gpt-* identifier is required. `gpt-4o` and
   `gpt-4-turbo` are the most likely candidates, but actual model
   admission depends on the account's ChatGPT plan tier.
3. **No-fabrication guardrail.** Per the strict-P3 contract, the
   wrapper's hash + transcript binding must reflect a real
   invocation. Hand-rolled values would defeat the purpose of the
   fixture (which is to prove the wrapper's gpt branch produces a
   verifiable bundle).

## How to produce the real positive fixture (operator runbook)

After this PR merges, the operator (or a follow-up agent permitted
to invoke `codex exec --dangerously-bypass-approvals-and-sandbox`)
should:

```bash
cd /path/to/llm-dev-framework

# 1) Confirm which gpt-* model the local codex+ChatGPT auth accepts.
codex exec --dangerously-bypass-approvals-and-sandbox \
  --sandbox read-only --skip-git-repo-check \
  --model gpt-4o \
  'say: ok' </dev/null
# Try gpt-4-turbo, gpt-4o, etc. until one returns exit 0 with
# substantive output. Record the working identifier as $GPT_MODEL.

# 2) Author a minimal fixture prompt + artifact-to-review:
mkdir -p examples/lifecycle-receipt-fixtures/.prompts \
         examples/lifecycle-receipt-fixtures/artifacts \
         examples/lifecycle-receipt-fixtures/transcripts
# Write a B.1 alignment prompt to:
#   examples/lifecycle-receipt-fixtures/.prompts/gpt-positive-fixture-B.1-alignment.prompt.md

# 3) Pre-author the dispatch-intent.yaml with the expected
# expected_cli=codex, expected_provider=openai, expected_model=$GPT_MODEL,
# family=gpt, role=alignment, phase=B.1, evidence_cap=direct-run.
# Path: examples/lifecycle-receipt-fixtures/gpt-positive-fixture-intent.yaml

# 4) Invoke the wrapper. The wrapper's gpt branch routes through codex
# exec [--disable code_mode_host when advertised] --dangerously-bypass-
# approvals-and-sandbox --sandbox workspace-write --output-last-message
# <artifact> --model $GPT_MODEL. When Codex 0.143+ advertises the asynchronous
# code-mode host, the wrapper disables it so it cannot race the final-message
# artifact; older supported CLIs predate the host and omit the flag.
bash scripts/dispatch-family-review.sh \
  --family gpt \
  --orchestrator-family gpt \
  --model $GPT_MODEL \
  --lens alignment \
  --phase B.1 \
  --prompt-file examples/lifecycle-receipt-fixtures/.prompts/gpt-positive-fixture-B.1-alignment.prompt.md \
  --artifact-path examples/lifecycle-receipt-fixtures/artifacts/gpt-positive-fixture-B.1-alignment.md \
  --dispatch-id gpt-positive-fixture-B.1-alignment-r1 \
  --intent-file examples/lifecycle-receipt-fixtures/gpt-positive-fixture-intent.yaml \
  --result-file examples/lifecycle-receipt-fixtures/gpt-positive-fixture-result.yaml

# 5) Verify the produced bundle.
bash scripts/verify-family-dispatch.sh --require-complete \
  examples/lifecycle-receipt-fixtures/gpt-positive-fixture-intent.yaml \
  examples/lifecycle-receipt-fixtures/gpt-positive-fixture-result.yaml

# 6) Commit the real intent, result, prompt, artifact, transcript +
# wire into the fixture loop in scripts/verify-all.sh as expected=0.
```

## Why this is acceptable for v1.6 closure

ADR 0007 §5 explicitly lists "real `dispatch-family-review.sh` runs
for every reassigned slot, including the new family" as a Company-OS
**rebalance-PR** prerequisite, separate from this framework-side
allowlist + guardrail + dispatch-path PR. v1.6 makes the wrapper
capable of producing a real `gpt`-family bundle; v1.6 does not need
to itself produce one to deliver value (the negative fixture proves
the guardrail; the wrapper code change proves the substrate path).

When the host operator generates the real bundle, it lands in a
follow-up commit on this branch (or in a v1.6.1 stamp) so the
fixture loop can flip the gpt entry to `expected=0`.
