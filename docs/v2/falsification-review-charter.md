---
id: falsification-review-charter
type: reference
role: review-convention
bundle: llm-dev-engineering-health
status: active
date: 2026-07-05
depends_on:
  - review-harness-hardening-proposal
  - engineering-health-proposal
  - v2-i127-advisory-falsification-review-loop-spec
---

# Falsification Review — the loose counterpart to the certifying board

> **This is a human-invoked convention, NOT a harness artifact.** The review
> board does not render, hash-bind, or certify this. Its *structured* counterpart
> — the board's adversarial slot — is **EH-14**. Findings from a falsification
> review that reproduce feed **EH-15**'s regression corpus. Keep this file as a
> linkable reference you paste from; do **not** wire it into `verify-*`,
> `dispatch-family-review.sh`, or any template the board renders. The moment it
> becomes certifiable, it stops working (see "Why not just structure it").
> V2-I127 wires only the *operating loop* around this convention: when the
> review is requested, how the implementation orchestrator adjudicates it, and
> why D.6 cannot proceed with a live reproduced falsification blocker. It does
> not turn this charter into evidence.

## What it is

A **falsification review** is a cheap, fresh, un-briefed pass whose only job is to
**break** the change — not to confirm it. It is the discovery instrument that
pairs with the certification instrument:

| | Board (strict-P3) | Falsification review |
|---|---|---|
| Goal | prove it's **right** | prove it's **wrong** |
| Mode | verify / certify | falsify / discover |
| Structure | high (hash-bound, auditable) | stance only, content-free |
| Accountability | receipts, cardinality | none — cheap and unaccountable |
| Value | it's correct *as far as the board looked* | catches what the board's frame excluded |

Both are necessary; neither is sufficient. The board narrows the lens to what it
was told to check and induces confirmation bias; the falsification review has no
checklist to confirm and no preflight facts to trust, so it re-derives the
invariant and attacks it. Motivating incident: the V2-C4 board (9/9 Approve,
3-family) **and** a structured pre-board pass both missed a `recovery_states={}`
fail-closed bypass that a loose PR-#168 review caught with a repro — the same
shape as the Wave-3 RP-3 Falsifier-B miss.

## Why it's not "unstructured" (and why that name is wrong)

It has structure — but only on **stance and output**, never on **content**. The
test for staying honest: **the charter must be deliverable-agnostic.** If you can
paste it verbatim onto a totally unrelated PR without editing a word, it is pure
stance and safe to reuse. The instant you want to tweak it for *this* change
("...and check the recovery coverage"), that is leaked content — it belongs in
the fluid per-review ask, or, if it recurs and is crisp, in EH-15's regression
corpus as a *fixture*. Not in the charter.

## The falsification charter

Paste **verbatim, every time. Never edit. Never grow.**

```
STANCE:
· Falsify, don't confirm. Assume a 3-family board already approved this and
  still missed something. Find it.
· Don't trust the description's claims. Re-derive the key invariant, try to break it.
· A finding needs a runnable repro (or the exact command you'd run).
  No repro = not a finding.
· Output: what you attacked + verdict + repro. Terse.
```

Then **improvise the rest, fresh every time.** The actual "here's what smells
about this change" is written per-review and is never saved.

## Per-model diversification (structure diversity on top of model diversity)

Deliberately send a **different entry point to each model** rather than one
template to all three. Three angles on the same diff catch orthogonal bugs; one
shared template makes all three attack from the same angle — you pay for three
reviews and get one.

```
ANGLE — one per model; treat as a rotating SEED, not a fixed assignment
(shuffle across reviews so no model settles into one groove):
· codex  → hammer the fail-closed / error paths and the lower-level API contracts
· gemini → spec-to-code fidelity: where does the code quietly diverge from the frozen spec?
· glm    → construct an input that PASSES when it shouldn't
```

Model diversity × angle diversity × the falsify stance is the combination that
surfaces what a single lens misses.

## How to use it consistently without building structure

- **Snippet / text-expander** (e.g. `;falsify` → the STANCE block). Simplest and
  most honest: it scaffolds only the stance, so you still type the fluid ask by
  hand and the improvisation stays forced. Start here.
- **A per-provider "falsifier" persona/config** so the stance is always-on and you
  just say *"review PR #N."* Zero per-review effort; the ask stays maximally
  fluid because you re-type nothing content-shaped.
- **Do NOT** promote it to a repo/harness template. That path gets hash-bound,
  certifiable, and — worst — accumulates checklist items over time (structure
  creep), which is precisely the board's failure mode. Freeze the charter at ~4
  lines forever; when you feel the urge to add a check, route it to the fluid ask
  (one-off) or to EH-15's corpus (recurring + crisp).

## Official loop boundary (V2-I127)

`docs/v2/specs/v2-i127-advisory-falsification-review-loop-spec.md` is the
official process home. It defines bootstrap falsification, post-board
falsification, reruns, and implementation-orchestrator adjudication. The rule is
deliberately asymmetric: falsification discovers freely, while llm-dev repairs
and certifies through the normal lifecycle. A clear falsification adjudication
means "not falsified / no unresolved reproduced blocker", never "approved".

## Provenance

- The V2-C4 `recovery_states={}` bypass — board + pre-board pass missed it; loose
  PR-#168 review caught it (`docs/v2/review-harness-hardening-proposal.md` §1).
- The Wave-3 RP-3 Falsifier-B vacuous-control miss — same pattern.
- Structured counterparts: **EH-14** (bake the falsify stance into the board's
  adversarial slot) and **EH-15** (turn every reproducible catch into a permanent
  regression). This charter is the *un-structured* instrument those two slices are
  designed to complement, not replace.
