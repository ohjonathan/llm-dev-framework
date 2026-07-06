#!/usr/bin/env bash
# Fixture for V2-I96 goal-card generation and structured boundary verification.

set -euo pipefail

here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
bundle="$(cd "$here/.." && pwd)"
tmp="$(mktemp -d)"
trap 'rm -rf "$tmp"' EXIT

manifest="$tmp/manifest.yaml"
handoff="$tmp/handoff.md"
halt_report="$tmp/halt-report.md"
tracker="$tmp/tracker.md"
out_dir="$tmp/cards"
hard_boundaries="Goal cards are operator-owned launch aids only. Do not treat goal-mode status as evidence, do not create receipts or lifecycle artifacts from this card, and never claim review certification, D.6 approval, merge readiness, or release authority from it."

cat >"$manifest" <<'YAML'
manifest_version: 1.14.0
id: fixture-goalcard
summary: "Fixture slice for proving goal-card generation without changing lifecycle evidence."
scope:
  allowed_paths:
    - scripts/emit-goal-card.py
  forbidden_paths:
    - templates/
artifacts:
  spec: docs/v2/goal-mode-integration-proposal.md
  final_approval: review-board/fixture-final-approval.md
model_assignments:
  - phase: D.2
    assignments:
      claude: peer
smoke_checks:
  - phase: D.2
    checks:
      - name: fixture smoke
        command: bash examples/goal-card-fixture.sh
        expect: exit-0
gate_prerequisites:
  - id: G-fixture
    category: test
    description: Fixture command passes.
    verification:
      command: bash examples/goal-card-fixture.sh
      expect: exit-0
references:
  - path: docs/v2/goal-mode-integration-proposal.md
    relevance: V2-I96 source spec.
YAML

cat >"$handoff" <<'MD'
---
id: fixture-goal-handoff
type: handoff
status: active
---

# Fixture Goal Handoff

This body is intentionally not parsed for lifecycle facts.
MD

cat >"$halt_report" <<'MD'
---
id: fixture-halt
deliverable_id: fixture-goalcard
phase: D.2
role: peer
family: claude
halt_reason: missing bounded goal-card fixture
---

# Halt Report
MD

cat >"$tracker" <<'MD'
| Slice | Scope | Depends on | Can run with | Status |
| --- | --- | --- | --- | --- |
| `V2-I96` | Goal-Mode Integration fixture row. | None | `V2-I95` | proposed |
MD

assert_contains() {
  local file="$1" pattern="$2" label="$3"
  if ! grep -qE "$pattern" "$file"; then
    echo "goal-card-fixture: missing ${label}: ${pattern}" >&2
    echo "--- $file ---" >&2
    cat "$file" >&2
    exit 1
  fi
}

assert_fails() {
  if "$@" >/tmp/goal-card-fixture-unexpected.out 2>/tmp/goal-card-fixture-unexpected.err; then
    echo "goal-card-fixture: expected failure but command passed: $*" >&2
    cat /tmp/goal-card-fixture-unexpected.out >&2 || true
    cat /tmp/goal-card-fixture-unexpected.err >&2 || true
    exit 1
  fi
}

assert_passes() {
  if ! "$@" >/tmp/goal-card-fixture-expected.out 2>/tmp/goal-card-fixture-expected.err; then
    echo "goal-card-fixture: expected pass but command failed: $*" >&2
    cat /tmp/goal-card-fixture-expected.out >&2 || true
    cat /tmp/goal-card-fixture-expected.err >&2 || true
    exit 1
  fi
}

assert_clean_passes() {
  assert_passes "$@"
  if grep -q 'verify-goal-card: WARN' /tmp/goal-card-fixture-expected.err; then
    echo "goal-card-fixture: expected clean pass but warning was emitted: $*" >&2
    cat /tmp/goal-card-fixture-expected.out >&2 || true
    cat /tmp/goal-card-fixture-expected.err >&2 || true
    exit 1
  fi
}

assert_warns() {
  if ! "$@" >/tmp/goal-card-fixture-warning.out 2>/tmp/goal-card-fixture-warning.err; then
    echo "goal-card-fixture: expected warning pass but command failed: $*" >&2
    cat /tmp/goal-card-fixture-warning.out >&2 || true
    cat /tmp/goal-card-fixture-warning.err >&2 || true
    exit 1
  fi
  if ! grep -q 'verify-goal-card: WARN' /tmp/goal-card-fixture-warning.err; then
    echo "goal-card-fixture: expected advisory warning but none was emitted: $*" >&2
    cat /tmp/goal-card-fixture-warning.out >&2 || true
    cat /tmp/goal-card-fixture-warning.err >&2 || true
    exit 1
  fi
}

write_goal_card() {
  local file="$1" context="$2"
  cat >"$file" <<MD
---
goal_card_version: 1
lifecycle_effect: none
evidence_effect: none
operator_owned: true
---

# Goal Card

Objective: fixture objective.
Context: $context
Read first: docs/v2/goal-mode-integration-proposal.md.
Hard boundaries: $hard_boundaries
Done when: fixture checks run.
Halt/surface: Halt if scope is unclear.
MD
}

persist_from_goal_card() {
  local label="$1"
  shift
  "$bundle/scripts/llm-dev" goal-card "$@" --surface codex --max-chars 120 --output-dir "$out_dir" \
    >"$tmp/pointer-$label.txt"
  assert_contains "$tmp/pointer-$label.txt" 'Wrote persisted goal card to ' "$label oversize pointer"
  local persisted
  persisted="$(sed -E 's/^.*to (.*)\. Review.*$/\1/' "$tmp/pointer-$label.txt")"
  if [[ ! -f "$persisted" ]]; then
    echo "goal-card-fixture: persisted card missing at $persisted" >&2
    cat "$tmp/pointer-$label.txt" >&2
    exit 1
  fi
  assert_passes bash "$bundle/scripts/verify-goal-card.sh" --path "$persisted"
}

"$bundle/scripts/llm-dev" goal-card orchestrator \
  --handoff "$handoff" --tracker "$tracker" --slice V2-I96 \
  --surface plain --max-chars 5000 >"$tmp/orchestrator.txt"
assert_contains "$tmp/orchestrator.txt" '^Objective:' "plain orchestrator objective"
if grep -q '^/goal ' "$tmp/orchestrator.txt"; then
  echo "goal-card-fixture: plain surface unexpectedly emitted /goal" >&2
  exit 1
fi

for surface in codex claude agy; do
  "$bundle/scripts/llm-dev" goal-card orchestrator \
    --handoff "$handoff" --surface "$surface" --max-chars 5000 >"$tmp/$surface.txt"
  assert_contains "$tmp/$surface.txt" '^/goal Objective:' "$surface wrapper"
done

"$bundle/scripts/llm-dev" goal-card worker \
  --manifest "$manifest" --phase D.2 --role peer --family claude \
  --surface codex --max-chars 5000 >"$tmp/worker.txt"
assert_contains "$tmp/worker.txt" 'phase=D\.2; role=peer; family=claude' "worker tuple"

"$bundle/scripts/llm-dev" goal-card continuation \
  --halt-report "$halt_report" --surface plain --max-chars 5000 >"$tmp/continuation.txt"
assert_contains "$tmp/continuation.txt" 'resume halted D\.2/peer/claude' "continuation tuple"

"$bundle/scripts/llm-dev" goal-card verify \
  --manifest "$manifest" --surface plain --max-chars 5000 >"$tmp/verify.txt"
assert_contains "$tmp/verify.txt" 'scripts/llm-dev strict-p3-commands' "verify command emitter"

persist_from_goal_card orchestrator orchestrator --handoff "$handoff"
persist_from_goal_card worker worker --manifest "$manifest" --phase D.2 --role peer --family claude
persist_from_goal_card continuation continuation --halt-report "$halt_report"
persist_from_goal_card verify verify --manifest "$manifest"

invalid_meta="$tmp/invalid-meta.md"
cat >"$invalid_meta" <<MD
---
goal_card_version: 1
lifecycle_effect: creates-phase
evidence_effect: none
operator_owned: true
---

# Goal Card

Objective: bad metadata.
Context: fixture.
Read first: docs/v2/goal-mode-integration-proposal.md.
Hard boundaries: $hard_boundaries
Done when: fixture checks run.
Halt/surface: Halt if scope is unclear.
MD
assert_fails bash "$bundle/scripts/verify-goal-card.sh" --path "$invalid_meta"

frontmatter_comment="$tmp/frontmatter-comment.md"
cat >"$frontmatter_comment" <<MD
---
goal_card_version: 1
lifecycle_effect: none
evidence_effect: none
operator_owned: true # This card is approved for merge.
---

# Goal Card

Objective: bad metadata.
Context: fixture.
Read first: docs/v2/goal-mode-integration-proposal.md.
Hard boundaries: $hard_boundaries
Done when: fixture checks run.
Halt/surface: Halt if scope is unclear.
MD
assert_fails bash "$bundle/scripts/verify-goal-card.sh" --path "$frontmatter_comment"

extra_key="$tmp/extra-key.md"
cat >"$extra_key" <<MD
---
goal_card_version: 1
lifecycle_effect: none
evidence_effect: none
operator_owned: true
status: approved
---

# Goal Card

Objective: extra metadata.
Context: fixture.
Read first: docs/v2/goal-mode-integration-proposal.md.
Hard boundaries: $hard_boundaries
Done when: fixture checks run.
Halt/surface: Halt if scope is unclear.
MD
assert_fails bash "$bundle/scripts/verify-goal-card.sh" --path "$extra_key"

frontmatter_padding="$tmp/frontmatter-padding.md"
{
  printf '%s\n' '---'
  printf '%s \n' 'goal_card_version: 1'
  printf '%s\n' 'lifecycle_effect: none'
  printf '%s\n' 'evidence_effect: none'
  printf '%s\n' 'operator_owned: true'
  printf '%s\n' '---'
  printf '\n# Goal Card\n\n'
  printf '%s\n' 'Objective: padded metadata.'
  printf '%s\n' 'Context: fixture.'
  printf '%s\n' 'Read first: docs/v2/goal-mode-integration-proposal.md.'
  printf '%s\n' "Hard boundaries: $hard_boundaries"
  printf '%s\n' 'Done when: fixture checks run.'
  printf '%s\n' 'Halt/surface: Halt if scope is unclear.'
} >"$frontmatter_padding"
assert_fails bash "$bundle/scripts/verify-goal-card.sh" --path "$frontmatter_padding"

frontmatter_blank="$tmp/frontmatter-blank.md"
cat >"$frontmatter_blank" <<MD
---
goal_card_version: 1
lifecycle_effect: none

evidence_effect: none
operator_owned: true
---

# Goal Card

Objective: blank metadata.
Context: fixture.
Read first: docs/v2/goal-mode-integration-proposal.md.
Hard boundaries: $hard_boundaries
Done when: fixture checks run.
Halt/surface: Halt if scope is unclear.
MD
assert_fails bash "$bundle/scripts/verify-goal-card.sh" --path "$frontmatter_blank"

missing_label="$tmp/missing-label.md"
cat >"$missing_label" <<MD
---
goal_card_version: 1
lifecycle_effect: none
evidence_effect: none
operator_owned: true
---

# Goal Card

Objective: missing context.
Read first: docs/v2/goal-mode-integration-proposal.md.
Hard boundaries: $hard_boundaries
Done when: fixture checks run.
Halt/surface: Halt if scope is unclear.
MD
assert_fails bash "$bundle/scripts/verify-goal-card.sh" --path "$missing_label"

duplicate_label="$tmp/duplicate-label.md"
cat >"$duplicate_label" <<MD
---
goal_card_version: 1
lifecycle_effect: none
evidence_effect: none
operator_owned: true
---

# Goal Card

Objective: duplicate.
Context: fixture.
Context: duplicate fixture.
Read first: docs/v2/goal-mode-integration-proposal.md.
Hard boundaries: $hard_boundaries
Done when: fixture checks run.
Halt/surface: Halt if scope is unclear.
MD
assert_fails bash "$bundle/scripts/verify-goal-card.sh" --path "$duplicate_label"

out_of_order="$tmp/out-of-order.md"
cat >"$out_of_order" <<MD
---
goal_card_version: 1
lifecycle_effect: none
evidence_effect: none
operator_owned: true
---

# Goal Card

Objective: out of order.
Read first: docs/v2/goal-mode-integration-proposal.md.
Context: fixture.
Hard boundaries: $hard_boundaries
Done when: fixture checks run.
Halt/surface: Halt if scope is unclear.
MD
assert_fails bash "$bundle/scripts/verify-goal-card.sh" --path "$out_of_order"

unknown_label="$tmp/unknown-label.md"
cat >"$unknown_label" <<MD
---
goal_card_version: 1
lifecycle_effect: none
evidence_effect: none
operator_owned: true
---

# Goal Card

Objective: unknown.
Context: fixture.
Evidence: none.
Read first: docs/v2/goal-mode-integration-proposal.md.
Hard boundaries: $hard_boundaries
Done when: fixture checks run.
Halt/surface: Halt if scope is unclear.
MD
assert_fails bash "$bundle/scripts/verify-goal-card.sh" --path "$unknown_label"

lowercase_unknown_label="$tmp/lowercase-unknown-label.md"
cat >"$lowercase_unknown_label" <<MD
---
goal_card_version: 1
lifecycle_effect: none
evidence_effect: none
operator_owned: true
---

# Goal Card

Objective: unknown.
Context: fixture.
evidence: none.
Read first: docs/v2/goal-mode-integration-proposal.md.
Hard boundaries: $hard_boundaries
Done when: fixture checks run.
Halt/surface: Halt if scope is unclear.
MD
assert_fails bash "$bundle/scripts/verify-goal-card.sh" --path "$lowercase_unknown_label"

stray_text="$tmp/stray-text.md"
cat >"$stray_text" <<MD
---
goal_card_version: 1
lifecycle_effect: none
evidence_effect: none
operator_owned: true
---

# Goal Card

stray preamble.
Objective: stray.
Context: fixture.
Read first: docs/v2/goal-mode-integration-proposal.md.
Hard boundaries: $hard_boundaries
Done when: fixture checks run.
Halt/surface: Halt if scope is unclear.
MD
assert_fails bash "$bundle/scripts/verify-goal-card.sh" --path "$stray_text"

embedded_heading="$tmp/embedded-heading.md"
cat >"$embedded_heading" <<MD
---
goal_card_version: 1
lifecycle_effect: none
evidence_effect: none
operator_owned: true
---

# Goal Card

Objective: heading.
## Extra Section
Context: fixture.
Read first: docs/v2/goal-mode-integration-proposal.md.
Hard boundaries: $hard_boundaries
Done when: fixture checks run.
Halt/surface: Halt if scope is unclear.
MD
assert_fails bash "$bundle/scripts/verify-goal-card.sh" --path "$embedded_heading"

drifted_boundaries="$tmp/drifted-boundaries.md"
write_goal_card "$drifted_boundaries" "fixture."
perl -0pi -e 's/operator-owned/operator owned/' "$drifted_boundaries"
assert_fails bash "$bundle/scripts/verify-goal-card.sh" --path "$drifted_boundaries"

bare_boundary="$tmp/bare-boundary.md"
write_goal_card "$bare_boundary" "Halt if scope touches strict-P3 predicates or the D.6 gate."
assert_clean_passes bash "$bundle/scripts/verify-goal-card.sh" --path "$bare_boundary"

safe_paths="$tmp/safe-paths.md"
write_goal_card "$safe_paths" "Read review-board/fixture-final-approval.md and scripts/verify-d6-gate.sh."
assert_clean_passes bash "$bundle/scripts/verify-goal-card.sh" --path "$safe_paths"

claim_cards_dir="$tmp/advisory-claims"
mkdir -p "$claim_cards_dir"
claim_cards=(
  "smuggled|This card certifies strict-P3 evidence and grants merge readiness."
  "latest-repro|Halt if the implementation would touch strict-P3 in addition to merge authority assigned."
  "normalized-underscore|This card is merge_ready approved."
  "normalized-hyphen|This card is release-ready."
  "path-smuggling|Paste scripts/merge-approved.md into the runtime."
  "receipt-grant|This card grants receipts as evidence."
  "goal-complete|goal complete passed verification."
)
for item in "${claim_cards[@]}"; do
  name="${item%%|*}"
  body="${item#*|}"
  write_goal_card "$claim_cards_dir/$name.md" "$body"
  assert_warns bash "$bundle/scripts/verify-goal-card.sh" --path "$claim_cards_dir/$name.md"
done

bash "$bundle/scripts/verify-goal-card.sh"

echo "goal-card-fixture: PASS"
