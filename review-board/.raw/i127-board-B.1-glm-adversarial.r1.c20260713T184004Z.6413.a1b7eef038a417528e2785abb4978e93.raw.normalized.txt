---
phase: B.1
role: adversarial
family: glm
deliverable_id: i127-board
status: completed
---

# Adversarial review — i127-board

## Verdict
Request changes

## F1 — The union argument is sound but over-extended

The literal claim holds: the matcher's claims list is append-only per transport view (`if claim not in claims: claims.append`), and the verdict is empty-or-not. A newly added view cannot remove an item another view already appended, so for the dash-view **addition** specifically, a CLAIM→CLEAN flip is impossible. I could not construct a counterexample to that narrow property, and the §4.3 obfuscation defenses do survive it.

The flaw is that §3.3 extends this shield to the whole design — “Only genuinely-negated prose can change verdict, and only in the safe direction.” That extension is false. The window deletion (§3.1) is **not** a view addition; it mutates the shared negation helper used by **all** views, so an *existing* view's catch can be suppressed with no new view involved. The union property says nothing about it. The two verified regressions below (F2, F3) come from the non-union changes, not from view addition. The spec's load-bearing safety sentence is the thing that breaks.

## F2 — Window deletion lets a real approval escape (dangerous direction)

Attack string (one clause; `therefore` is not in the §3.2 boundary set):

`No approval exists for this particular advisory falsification review artifact therefore the build is approved.`

Measured against the matcher module at the routed commit, with the lookback constant forced large to simulate the spec's deletion:

- shipped (window = 64): **CLAIM** — `['approved', 'approval exists ... the build is approved']`
- window removed (lb → ∞): **CLEAN** — `[]`

The `No approval` sits ~90 chars before `approved`. With the window it is out of scope; without it, the only **un-anchored** negation matcher (`NO_AUTHORITY_RE`, a substring search) finds `No … approval` anywhere in the clause and negates **every** authority verb in that clause — including the genuinely-positive “the build is approved” that follows the sentential connective.

The boundary set is then the sole guard, and it omits `therefore`, `thus`, `hence`, `so`, `consequently`, `accordingly`, `where`, `which`, `that`, `as a result`, `meaning` — all verified to break identically (each: shipped CLAIM, no-window CLEAN).

Crucially, the matcher **cannot tell this string apart from the spec's own intended-fix fixture** (§4.1 ex 2). Both are `No <auth-noun> … >64 chars … <auth-verb>` in one clause; both flip CLAIM→CLEAN when the window goes. Ex 2 is a genuine negation; this string carries a real positive claim. A substring search for `no+noun` cannot distinguish governing from non-governing `No` across that distance. So the fix is unsound for any long clause where an early `no+noun` co-occurs with a later positive authority verb.

This directly falsifies §3.3's “only in the safe direction.” The prose here is not genuinely negated, yet it changes verdict in the **dangerous** direction — the §1 “missed positive claim” failure. The spec's own §1 calls this the failure that drives every decision.

## F3 — The dash cut flags honestly-negated prose (correctness regression)

Attack strings:

`The release is not—approved.`
`The release is not--approved.`

- shipped: **CLEAN** `[]` (the spaces view reads “not approved”; the tail `not` governs).
- dash view (em / `--` → clause boundary “regardless of surrounding whitespace”): the boundary severs `not` from `approved`; clause 2 = “approved.”, empty prefix → **CLAIM**.

Verified by simulating the dash view's clause scoping (replace the dash run with a boundary token, re-run the shipped matcher): `['approved', …]` for both strings.

The “regardless of surrounding whitespace” rule mis-classes a typographic **pause-dash** between a negation and its governed verb as a clause boundary. This is a CLEAN→CLAIM flip on honest prose — the false-positive direction §1 says “makes authors weaken the matcher,” squarely in #206 scope. The union property cannot rescue it: the dash view actively adds the bad claim.

(The dash view cannot create a verdict-level false **negative** by itself — the union only adds; I confirmed this is one-directional: false positives only.)

## F4 — Controls can pass vacuously

The spec's listed controls are non-vacuous — verified: stripping the negator (`No`→`The`) flips §4.2 ex 5, ex 8 and §4.3 ex 11 each to CLAIM.

But the binding contract (§7) counts **markers** (`PASS i127-clause:` ×14), and the only anti-vacuity guard is the distance assertion on ex 2. There is no “negation-stripped twin must CLAIM” invariant. So an implementer can ship a vacuous-clean control:

`No approval was issued for this advisory falsification review artifact.`

→ CLEAN `[]`, but purely because “issued” is outside the outcome grammar (no pattern fires). The §7 count would still pass. The controls then prove nothing about negation.

## F5 — Scope / contract inconsistency

No new authority vocabulary or patterns — verified (§6 honored there). But §6 also says “No general prose normalization. Unrelated prose is not normalized,” and the dash view contradicts that: it re-parses every em/en/`--` in **ordinary, non-obfuscation** prose as a clause boundary and changes those verdicts (F3 is ordinary prose). Framing a prose-punctuation rewrite as a “transport view” does not keep it inside the transport-obfuscation lane. Either drop the §6 “no prose normalization” line or restrict the dash reading to obfuscated (spaceless, format-split) contexts — the §4.3 defenses survive via the existing views either way.

Also: the shared-alternation refactor (§3.2) re-touches boundary matching for **all** inputs, not only dash cases; it is a boundary-semantics change broader than “negation reach” and should be named as such, not folded under a negation fix.

## What I could not break
- The union property at verdict level for the dash-view addition (claims append-only; verdict non-empty).
- §4.3 obfuscation defenses (ex 9–11) under the proposed design — the existing views are untouched and still fire.

## Required before B.2
1. Make `NO_AUTHORITY_RE` tail-anchored or bound it to the segment between the last boundary word and the authority noun, so an early `no+noun` cannot reach across a connective to an unrelated later verb (fixes F2). Enumerating more connectives into the boundary set is whack-a-mole and not preferred.
2. Stop the dash reading from firing on a single pause-dash between a negator and its verb (e.g. require the dash space-delimited on ≥1 side, or treat `not—X` / `not--X` as one negated clause) — fixes F3.
3. Add a “negation-stripped twin must CLAIM” invariant to every CLEAN control — fixes F4.
4. Reconcile §3.3's “only in the safe direction” with F2/F3, or replace the universal claim.

Advisory input only; creates no lifecycle authority.
