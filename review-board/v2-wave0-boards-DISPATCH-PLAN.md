# v2 Wave 0 — Boards A / B / D strict-P3 dispatch plan

Run order for the **orchestrator** (the worker that authored these files does
NOT run dispatches and does NOT commit). 12 dispatches total: Board A
(`v2-wave0-L1`) B.1 ×3 then D.5; Board B (`v2-wave0-L2`) B.1 ×3 then D.5;
Board D (`v2-wave0-L3`) B.1 ×3 then D.5.

Author family for all three boards is `claude-opus` (EXCLUDED from review).
Roster per board: B.1 codex peer + gemini alignment + glm adversarial
(attested OpenCode/Neuralwatt route), D.5 codex verifier. `role` always equals
the lens token exactly (`peer` / `alignment` / `adversarial` / `verifier`);
board identity lives only in `--dispatch-id` / `--artifact-path` / the prompt
filename, never in the lens/role.

## Pre-flight

- Run from the integration worktree root
  (`/Users/jonathanoh/Developer/workspaces/wt-integration`, branch
  `v2/wave0-integration`).
- **glm adversarial rows only:** source Neuralwatt creds first —
  `source .llm-dev/neuralwatt.env` — so `NEURALWATT_BASE_URL` /
  `NEURALWATT_API_KEY` are exported for the attested OpenCode route. The glm
  rows pass a LITERAL `--model glm-5.2` with NO `--orchestrator-family`: it is
  same-family glm (not cross-family), and the attested-OpenCode literal-model
  path (`p14_opencode_attested_literal`) is exempt from the P14
  `--orchestrator-family` requirement — this mirrors the
  `examples/model-routing-neuralwatt-opencode-live-probe.py` invocation
  (`--family glm --expected-cli opencode --model glm-5.2`, no
  `--orchestrator-family`). The route attestation profile is
  `neuralwatt-opencode-glm-5-2-v1`
  (`manifest/route-attestation-profiles.yaml`).
- codex / gemini rows use `--model auto` (CLI self-selects).
- Each receipt is appended to that board's
  `manifest/v2-wave0-L{n}-receipts.yaml` inventory via `--append-receipt`.

---

## Board A — `v2-wave0-L1` (run-state L1 + receipt-binding L4)

### A.1 — B.1 codex peer

```bash
bash scripts/dispatch-family-review.sh \
  --family codex \
  --lens peer \
  --expected-cli codex \
  --model auto \
  --prompt-file review-board/.prompts/v2-wave0-L1-B.1-codex-peer.prompt.md \
  --dispatch-id v2-wave0-L1-B.1-codex-peer \
  --artifact-path review-board/v2-wave0-L1-B.1-codex-peer.md \
  --intent-file manifest/v2-wave0-L1-dispatch-intent.yaml \
  --result-file manifest/v2-wave0-L1-dispatch-result.yaml \
  --append-receipt manifest/v2-wave0-L1-receipts.yaml \
  --phase B.1 \
  --template-id 03-review-board-peer \
  --template-version 1.0.0
```

### A.2 — B.1 gemini alignment

```bash
bash scripts/dispatch-family-review.sh \
  --family gemini \
  --lens alignment \
  --expected-cli gemini \
  --model auto \
  --prompt-file review-board/.prompts/v2-wave0-L1-B.1-gemini-alignment.prompt.md \
  --dispatch-id v2-wave0-L1-B.1-gemini-alignment \
  --artifact-path review-board/v2-wave0-L1-B.1-gemini-alignment.md \
  --intent-file manifest/v2-wave0-L1-dispatch-intent.yaml \
  --result-file manifest/v2-wave0-L1-dispatch-result.yaml \
  --append-receipt manifest/v2-wave0-L1-receipts.yaml \
  --phase B.1 \
  --template-id 04-review-board-alignment \
  --template-version 1.0.0
```

### A.3 — B.1 glm adversarial (attested OpenCode/Neuralwatt)

```bash
source .llm-dev/neuralwatt.env
bash scripts/dispatch-family-review.sh \
  --family glm \
  --lens adversarial \
  --expected-cli opencode \
  --model glm-5.2 \
  --prompt-file review-board/.prompts/v2-wave0-L1-B.1-glm-adversarial.prompt.md \
  --dispatch-id v2-wave0-L1-B.1-glm-adversarial \
  --artifact-path review-board/v2-wave0-L1-B.1-glm-adversarial.md \
  --intent-file manifest/v2-wave0-L1-dispatch-intent.yaml \
  --result-file manifest/v2-wave0-L1-dispatch-result.yaml \
  --append-receipt manifest/v2-wave0-L1-receipts.yaml \
  --phase B.1 \
  --template-id 05-review-board-adversarial \
  --template-version 1.0.0
```

### A.4 — D.5 codex verifier

```bash
bash scripts/dispatch-family-review.sh \
  --family codex \
  --lens verifier \
  --expected-cli codex \
  --model auto \
  --prompt-file review-board/.prompts/v2-wave0-L1-D.5-codex-verifier.prompt.md \
  --dispatch-id v2-wave0-L1-D.5-codex-verifier \
  --artifact-path review-board/v2-wave0-L1-D.5-codex-verifier.md \
  --intent-file manifest/v2-wave0-L1-dispatch-intent.yaml \
  --result-file manifest/v2-wave0-L1-dispatch-result.yaml \
  --append-receipt manifest/v2-wave0-L1-receipts.yaml \
  --phase D.5 \
  --template-id 15-verifier \
  --template-version 1.0.0
```

---

## Board B — `v2-wave0-L2` (coverage-state L2)

### B.1 — B.1 codex peer

```bash
bash scripts/dispatch-family-review.sh \
  --family codex \
  --lens peer \
  --expected-cli codex \
  --model auto \
  --prompt-file review-board/.prompts/v2-wave0-L2-B.1-codex-peer.prompt.md \
  --dispatch-id v2-wave0-L2-B.1-codex-peer \
  --artifact-path review-board/v2-wave0-L2-B.1-codex-peer.md \
  --intent-file manifest/v2-wave0-L2-dispatch-intent.yaml \
  --result-file manifest/v2-wave0-L2-dispatch-result.yaml \
  --append-receipt manifest/v2-wave0-L2-receipts.yaml \
  --phase B.1 \
  --template-id 03-review-board-peer \
  --template-version 1.0.0
```

### B.2 — B.1 gemini alignment

```bash
bash scripts/dispatch-family-review.sh \
  --family gemini \
  --lens alignment \
  --expected-cli gemini \
  --model auto \
  --prompt-file review-board/.prompts/v2-wave0-L2-B.1-gemini-alignment.prompt.md \
  --dispatch-id v2-wave0-L2-B.1-gemini-alignment \
  --artifact-path review-board/v2-wave0-L2-B.1-gemini-alignment.md \
  --intent-file manifest/v2-wave0-L2-dispatch-intent.yaml \
  --result-file manifest/v2-wave0-L2-dispatch-result.yaml \
  --append-receipt manifest/v2-wave0-L2-receipts.yaml \
  --phase B.1 \
  --template-id 04-review-board-alignment \
  --template-version 1.0.0
```

### B.3 — B.1 glm adversarial (attested OpenCode/Neuralwatt)

```bash
source .llm-dev/neuralwatt.env
bash scripts/dispatch-family-review.sh \
  --family glm \
  --lens adversarial \
  --expected-cli opencode \
  --model glm-5.2 \
  --prompt-file review-board/.prompts/v2-wave0-L2-B.1-glm-adversarial.prompt.md \
  --dispatch-id v2-wave0-L2-B.1-glm-adversarial \
  --artifact-path review-board/v2-wave0-L2-B.1-glm-adversarial.md \
  --intent-file manifest/v2-wave0-L2-dispatch-intent.yaml \
  --result-file manifest/v2-wave0-L2-dispatch-result.yaml \
  --append-receipt manifest/v2-wave0-L2-receipts.yaml \
  --phase B.1 \
  --template-id 05-review-board-adversarial \
  --template-version 1.0.0
```

### B.4 — D.5 codex verifier

```bash
bash scripts/dispatch-family-review.sh \
  --family codex \
  --lens verifier \
  --expected-cli codex \
  --model auto \
  --prompt-file review-board/.prompts/v2-wave0-L2-D.5-codex-verifier.prompt.md \
  --dispatch-id v2-wave0-L2-D.5-codex-verifier \
  --artifact-path review-board/v2-wave0-L2-D.5-codex-verifier.md \
  --intent-file manifest/v2-wave0-L2-dispatch-intent.yaml \
  --result-file manifest/v2-wave0-L2-dispatch-result.yaml \
  --append-receipt manifest/v2-wave0-L2-receipts.yaml \
  --phase D.5 \
  --template-id 15-verifier \
  --template-version 1.0.0
```

---

## Board D — `v2-wave0-L3` (capability-record L3)

### D.1 — B.1 codex peer

```bash
bash scripts/dispatch-family-review.sh \
  --family codex \
  --lens peer \
  --expected-cli codex \
  --model auto \
  --prompt-file review-board/.prompts/v2-wave0-L3-B.1-codex-peer.prompt.md \
  --dispatch-id v2-wave0-L3-B.1-codex-peer \
  --artifact-path review-board/v2-wave0-L3-B.1-codex-peer.md \
  --intent-file manifest/v2-wave0-L3-dispatch-intent.yaml \
  --result-file manifest/v2-wave0-L3-dispatch-result.yaml \
  --append-receipt manifest/v2-wave0-L3-receipts.yaml \
  --phase B.1 \
  --template-id 03-review-board-peer \
  --template-version 1.0.0
```

### D.2 — B.1 gemini alignment

```bash
bash scripts/dispatch-family-review.sh \
  --family gemini \
  --lens alignment \
  --expected-cli gemini \
  --model auto \
  --prompt-file review-board/.prompts/v2-wave0-L3-B.1-gemini-alignment.prompt.md \
  --dispatch-id v2-wave0-L3-B.1-gemini-alignment \
  --artifact-path review-board/v2-wave0-L3-B.1-gemini-alignment.md \
  --intent-file manifest/v2-wave0-L3-dispatch-intent.yaml \
  --result-file manifest/v2-wave0-L3-dispatch-result.yaml \
  --append-receipt manifest/v2-wave0-L3-receipts.yaml \
  --phase B.1 \
  --template-id 04-review-board-alignment \
  --template-version 1.0.0
```

### D.3 — B.1 glm adversarial (attested OpenCode/Neuralwatt)

```bash
source .llm-dev/neuralwatt.env
bash scripts/dispatch-family-review.sh \
  --family glm \
  --lens adversarial \
  --expected-cli opencode \
  --model glm-5.2 \
  --prompt-file review-board/.prompts/v2-wave0-L3-B.1-glm-adversarial.prompt.md \
  --dispatch-id v2-wave0-L3-B.1-glm-adversarial \
  --artifact-path review-board/v2-wave0-L3-B.1-glm-adversarial.md \
  --intent-file manifest/v2-wave0-L3-dispatch-intent.yaml \
  --result-file manifest/v2-wave0-L3-dispatch-result.yaml \
  --append-receipt manifest/v2-wave0-L3-receipts.yaml \
  --phase B.1 \
  --template-id 05-review-board-adversarial \
  --template-version 1.0.0
```

### D.4 — D.5 codex verifier

```bash
bash scripts/dispatch-family-review.sh \
  --family codex \
  --lens verifier \
  --expected-cli codex \
  --model auto \
  --prompt-file review-board/.prompts/v2-wave0-L3-D.5-codex-verifier.prompt.md \
  --dispatch-id v2-wave0-L3-D.5-codex-verifier \
  --artifact-path review-board/v2-wave0-L3-D.5-codex-verifier.md \
  --intent-file manifest/v2-wave0-L3-dispatch-intent.yaml \
  --result-file manifest/v2-wave0-L3-dispatch-result.yaml \
  --append-receipt manifest/v2-wave0-L3-receipts.yaml \
  --phase D.5 \
  --template-id 15-verifier \
  --template-version 1.0.0
```

---

## Notes for the orchestrator

- `--model auto` on codex/gemini rows delegates model selection to the target
  CLI per framework P14. Do NOT pass a literal model for codex/gemini.
- The glm rows are the ONLY rows passing a literal `--model glm-5.2`; they are
  exempt from `--orchestrator-family` because the attested-OpenCode literal
  path is whitelisted (`p14_opencode_attested_literal`). Do NOT add
  `--orchestrator-family` to the glm rows.
- After each board's four dispatches land, the receipts inventory
  `manifest/v2-wave0-L{n}-receipts.yaml` will carry one hash-bound receipt per
  dispatch. Strict-P3 closure for each board is checked by
  `scripts/verify-lifecycle.sh manifest/v2-wave0-L{n}.yaml --mode strict-p3`
  (or `scripts/llm-dev verify-lifecycle manifest/v2-wave0-L{n}.yaml`).
- Each board is a 3-non-author-family board (codex / gemini / glm) with a
  cross-provider adversarial (glm differs in provider from the claude-opus
  author), so strict-P3 family cardinality is satisfied without a
  provider-limited exception.
