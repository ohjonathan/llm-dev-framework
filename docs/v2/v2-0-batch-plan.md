---
id: v2-0-batch-plan
type: reference
role: orchestration-aid
bundle: llm-dev-v2
status: active
date: 2026-07-05
depends_on:
  - v2-0-batch-kickoffs
  - review-harness-hardening-proposal
  - v2-goal-mode-integration-proposal
---

# v2.0.0 Release Batch — Parallelization Plan (living)

A **living** swimlane plan for the EH-15-A · V2-I96 · EH-14 · EH-15-B · EH-15-C batch that ships
under the held v2.0.0 tag. Re-render it each round as slices move `author → board → merged`. The
routing detail lives in `docs/v2/handoffs/2026-07-05_v2-0-batch-kickoffs.md`; this file is the map.

## Visual grammar (reusable — read before editing the SVG)

The diagram encodes **one** load-bearing idea: *what sits on the GLM critical path vs. what runs in
parallel.* Position carries time; colour carries criticality.

- **Rows = slices** (one swimlane each); the left gutter labels the slice + its review tier.
- **X-axis = rounds** (R1 launch → R2 → R3 release), not wall-clock. Blocks sit in the round they run.
- **Colour = criticality** (2 ramps + a gate colour; keep it to these):
  - `c-amber` — a **strict-P3 board** (gemini + claude + glm). Its GLM leg is serialized ⇒ **critical path**.
  - `c-teal` — **parallel work with no GLM leg**: authoring, a non-gating light review, a docs spec/freeze.
  - `c-green` — the **tag gate** / merge convergence.
- **The GLM-mutex band** (bottom) is the critical-path spine: the serialized GLM legs in order.
- **Why the constraint exists:** author family = codex/openai ⇒ `verify-p3` forces the board to
  `gemini + claude + glm`; the **GLM leg is the resource the operator serializes by convention**
  (an advisory `mkdir /tmp/llm-dev-glm-dispatch.lock` — the harness neither creates nor checks it;
  no `verify-*` enforces it). The real contended resource is the shared **OpenCode substrate**
  (XDG/SQLite, also used by qwen), so keep the one lock name. It is the throttle because it is
  serialized, not because it is fast; gemini + claude legs run concurrently.

### Update protocol (each round)

1. Recolour a slice's block as it advances: `c-teal` (authoring) → `c-amber` (on the board) →
   fold into the `c-green` gate when merged. A **merged** slice can collapse to a thin green tick.
2. Add/remove a lane only when scope changes; keep lanes ≤6 (else split into overview + detail).
3. Update the GLM-band segments to reflect the **remaining** serialized legs — that is the live ETA.
4. Re-render by pasting the `<svg>` below into the visualization tool (`show_widget`). The
   `viewBox="0 0 680 H"` width `680` is load-bearing; recompute `H` if you add rows.

## Live plan (as of R1 launch, `main` @ `109c7c0f`)

State: EH-15-A + V2-I96 + EH-14-spec launching (R1); EH-15-B (R2) waits on EH-15-A conventions;
EH-15-C (R3) opportunistic; tag held.

```svg
<svg width="100%" viewBox="0 0 680 448" role="img" xmlns="http://www.w3.org/2000/svg">
<title>v2.0.0 batch parallelization plan</title>
<desc>Five slices across three rounds. Amber blocks are strict-P3 boards whose GLM leg serializes on an operator-run advisory lock over the shared OpenCode substrate (the critical path); teal blocks are parallel work with no GLM leg. All roads converge on the v2.0.0 tag gate.</desc>
<defs>
<marker id="arrow" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-end">
<path d="M0 0 L10 5 L0 10 z" class="t" fill="currentColor"/>
</marker>
</defs>
<text class="ts" x="238" y="34" text-anchor="middle">Round 1 — launch x3 parallel</text>
<text class="ts" x="398" y="34" text-anchor="middle">Round 2</text>
<text class="ts" x="558" y="34" text-anchor="middle">Round 3 — release</text>
<line x1="316" y1="42" x2="316" y2="300" class="arr" stroke-dasharray="3 4" stroke-width="0.5"/>
<line x1="480" y1="42" x2="480" y2="300" class="arr" stroke-dasharray="3 4" stroke-width="0.5"/>
<text class="th" x="44" y="86">EH-15-A</text>
<text class="ts" x="44" y="99">strict-P3</text>
<g class="node c-teal"><rect x="160" y="70" width="60" height="34" rx="7" stroke-width="0.5"/>
<text class="t" x="190" y="87" text-anchor="middle" dominant-baseline="central">author</text></g>
<line x1="220" y1="87" x2="231" y2="87" class="arr" marker-end="url(#arrow)"/>
<g class="node c-amber"><rect x="232" y="70" width="82" height="34" rx="7" stroke-width="0.5"/>
<text class="th" x="273" y="84" text-anchor="middle" dominant-baseline="central">board</text>
<text class="ts" x="273" y="96" text-anchor="middle" dominant-baseline="central">3-family + GLM</text></g>
<text class="th" x="44" y="136">V2-I96</text>
<text class="ts" x="44" y="149">non-gating</text>
<g class="node c-teal"><rect x="160" y="120" width="60" height="34" rx="7" stroke-width="0.5"/>
<text class="t" x="190" y="137" text-anchor="middle" dominant-baseline="central">author</text></g>
<line x1="220" y1="137" x2="231" y2="137" class="arr" marker-end="url(#arrow)"/>
<g class="node c-teal"><rect x="232" y="120" width="82" height="34" rx="7" stroke-width="0.5"/>
<text class="th" x="273" y="134" text-anchor="middle" dominant-baseline="central">light review</text>
<text class="ts" x="273" y="146" text-anchor="middle" dominant-baseline="central">no GLM · merges early</text></g>
<text class="th" x="44" y="186">EH-14</text>
<text class="ts" x="44" y="199">harness · spec-first</text>
<g class="node c-teal"><rect x="160" y="170" width="112" height="34" rx="7" stroke-width="0.5"/>
<text class="th" x="216" y="184" text-anchor="middle" dominant-baseline="central">spec + freeze</text>
<text class="ts" x="216" y="196" text-anchor="middle" dominant-baseline="central">board-free</text></g>
<line x1="272" y1="187" x2="323" y2="187" class="arr" marker-end="url(#arrow)"/>
<g class="node c-teal"><rect x="324" y="170" width="76" height="34" rx="7" stroke-width="0.5"/>
<text class="t" x="362" y="187" text-anchor="middle" dominant-baseline="central">implement</text></g>
<line x1="400" y1="187" x2="411" y2="187" class="arr" marker-end="url(#arrow)"/>
<g class="node c-amber"><rect x="412" y="170" width="64" height="34" rx="7" stroke-width="0.5"/>
<text class="th" x="444" y="184" text-anchor="middle" dominant-baseline="central">board</text>
<text class="ts" x="444" y="196" text-anchor="middle" dominant-baseline="central">3-fam</text></g>
<text class="th" x="44" y="236">EH-15-B</text>
<text class="ts" x="44" y="249">after A</text>
<g class="node c-teal"><rect x="324" y="220" width="60" height="34" rx="7" stroke-width="0.5"/>
<text class="t" x="354" y="237" text-anchor="middle" dominant-baseline="central">author</text></g>
<line x1="384" y1="237" x2="395" y2="237" class="arr" marker-end="url(#arrow)"/>
<g class="node c-amber"><rect x="396" y="220" width="80" height="34" rx="7" stroke-width="0.5"/>
<text class="th" x="436" y="234" text-anchor="middle" dominant-baseline="central">board</text>
<text class="ts" x="436" y="246" text-anchor="middle" dominant-baseline="central">3-fam</text></g>
<text class="th" x="44" y="286">EH-15-C</text>
<text class="ts" x="44" y="299">opportunistic</text>
<g class="node c-teal"><rect x="488" y="270" width="112" height="34" rx="7" stroke-width="0.5"/>
<text class="th" x="544" y="284" text-anchor="middle" dominant-baseline="central">convention + lints</text>
<text class="ts" x="544" y="296" text-anchor="middle" dominant-baseline="central">won't block tag</text></g>
<g class="box"><rect x="160" y="312" width="476" height="46" rx="8" stroke-width="0.5"/></g>
<text class="th" x="44" y="331">GLM mutex</text>
<text class="ts" x="44" y="345">operator-serial</text>
<g class="node c-amber"><rect x="172" y="320" width="92" height="30" rx="6" stroke-width="0.5"/>
<text class="t" x="218" y="335" text-anchor="middle" dominant-baseline="central">15A x3</text></g>
<line x1="264" y1="335" x2="285" y2="335" class="arr" marker-end="url(#arrow)"/>
<g class="node c-amber"><rect x="286" y="320" width="150" height="30" rx="6" stroke-width="0.5"/>
<text class="t" x="361" y="335" text-anchor="middle" dominant-baseline="central">14 &amp; 15B x6-9 interleaved</text></g>
<line x1="436" y1="335" x2="447" y2="335" class="arr" marker-end="url(#arrow)"/>
<g class="node c-amber"><rect x="448" y="320" width="180" height="30" rx="6" stroke-width="0.5"/>
<text class="ts" x="538" y="335" text-anchor="middle" dominant-baseline="central">saturate · minimize fix-rounds</text></g>
<g class="node c-green"><rect x="44" y="372" width="592" height="38" rx="8" stroke-width="0.5"/>
<text class="th" x="60" y="387" dominant-baseline="central">v2.0.0 TAG GATE</text>
<text class="ts" x="60" y="401" dominant-baseline="central">maintainer-only · after all 4 merges + release-doc re-stamp (routed) + integration verify-all green</text></g>
<rect x="160" y="424" width="11" height="11" rx="2" class="node c-amber"/><text class="ts" x="176" y="430" dominant-baseline="central">strict-P3 board (GLM-serial)</text>
<rect x="356" y="424" width="11" height="11" rx="2" class="node c-teal"/><text class="ts" x="372" y="430" dominant-baseline="central">parallel · no GLM</text>
<rect x="500" y="424" width="11" height="11" rx="2" class="node c-green"/><text class="ts" x="516" y="430" dominant-baseline="central">tag gate</text>
</svg>
```

## Critical path (the live ETA)

Serialized GLM chain ≈ **EH-15-A (3 legs) → EH-14 + EH-15-B (~6–9 legs interleaved)** at
~10–15 min/leg, plus fix-round re-dispatches. Everything else hides under it. V2-I96, the EH-14
spec, and EH-15-C are off-path. Optimize by keeping the GLM mutex saturated and minimizing D.4
re-dispatches (first-pass vacuity discipline).
