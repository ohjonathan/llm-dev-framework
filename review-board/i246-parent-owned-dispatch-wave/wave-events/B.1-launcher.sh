#!/usr/bin/env bash
# B.1 concurrent wave launcher — manual isolated-seat protocol.
# Launches EVERY seat before awaiting ANY seat, and records the launch/await
# timestamps so the concurrency claim rests on observed events rather than prose.
# This is the manual equivalent of what scripts/dispatch-wave.sh will do in D.2/D.5.

set -uo pipefail

BD=review-board/i246-parent-owned-dispatch-wave
TARGET=5f6122dd03551cb4c2135e1efda9e998fcfa2e77
BATCH="i246-b1-r1-$(date -u +%Y%m%dT%H%M%SZ)"
# Second launch ATTEMPT of round 1 (the first refused pre-spend on setup gaps). Kept in a
# separate dir so the refusal evidence from attempt 1 survives.
LOG=/private/tmp/claude-502/-Users-Jonathan-Oh-Developer-llm-dev-framework/fff3f359-b74d-4287-b0a7-40147703aa88/scratchpad/b1-attempt2
mkdir -p "$LOG"
EV="$LOG/wave-events.txt"
: > "$EV"

# Sub-second precision is REQUIRED: verify-dispatch-wave.sh refuses a concurrent claim
# whose child windows are byte-identical (the non-advancing-clock refusal, P2-4). BSD date
# has no %N, so use python3 unconditionally.
stamp() { python3 -c "import datetime;print(datetime.datetime.now(datetime.timezone.utc).isoformat(timespec='microseconds').replace('+00:00','Z'))"; }

echo "batch_id=$BATCH" >> "$EV"
echo "parent_started_at=$(stamp)" >> "$EV"
echo "parent_root=/Users/Jonathan_Oh/Developer/wt-i246-parent-wave" >> "$EV"

launch() {
  local seq="$1" seat="$2" fam="$3" lens="$4" tpl="$5" model="$6" extra="$7"
  local wt="/Users/Jonathan_Oh/Developer/wt-seat-i246-b1-$seat"
  echo "child.$seat.launch_seq=$seq" >> "$EV"
  echo "child.$seat.seat_root=$wt" >> "$EV"
  echo "child.$seat.launched_at=$(stamp)" >> "$EV"
  (
    cd "$wt" || exit 90
    # shellcheck disable=SC2086
    bash scripts/dispatch-family-review.sh \
      --family "$fam" \
      --lens "$lens" \
      --prompt-file "$BD/prompts/B.1-$seat-$lens.prompt.md" \
      --model "$model" \
      --dispatch-id "i246-parent-owned-dispatch-wave-b1-$fam-$lens" \
      --artifact-path "$BD/B.1-$seat-$lens.md" \
      --intent-file "$BD/B.1-dispatch-intent.yaml" \
      --result-file "$BD/B.1-dispatch-result.yaml" \
      --manifest manifests/i246-parent-owned-dispatch-wave.yaml \
      --append-receipt "$BD/lifecycle-receipts.yaml" \
      --phase B.1 \
      --round 1 \
      --template-id "$tpl" \
      --template-version 1.0.0 \
      --dispatch-batch-id "$BATCH" \
      $extra
  ) > "$LOG/$seat.out" 2> "$LOG/$seat.err"
  echo "child.$seat.exit=$?" >> "$EV"
  echo "child.$seat.reaped_at=$(stamp)" >> "$EV"
}

# ---- LAUNCH ALL BEFORE AWAITING ANY ----
# glm carries a concrete model id (the OpenCode route validator refuses --model auto) and
# routes through the already-ratified S6a named attested profile.
launch 0 codex codex peer        03-review-board-peer        auto     "" &
P_CODEX=$!
launch 1 glm   glm   adversarial 05-review-board-adversarial glm-5.2  "--expected-cli opencode" &
P_GLM=$!

echo "parent_await_started_at=$(stamp)" >> "$EV"
echo "launched_pids=$P_CODEX,$P_GLM" >> "$EV"

wait $P_CODEX; rc_codex=$?
wait $P_GLM;   rc_glm=$?

echo "parent_ended_at=$(stamp)" >> "$EV"
echo "wave_exit_codex=$rc_codex" >> "$EV"
echo "wave_exit_glm=$rc_glm" >> "$EV"
echo "B1-WAVE-DONE codex=$rc_codex glm=$rc_glm"
