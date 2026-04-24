---
id: 22-dn1-mini-escalation
role: dn1-mini-escalation
version: 1.4.0
required_tokens:
  - DELIVERABLE_ID
---

# Template 22 — D{n}.1 Mini-Escalation (v1.4+, M4 path c)

Template for the artifact that authorizes a minimal, sanctioned
additive-only change to an upstream foundation-tier deliverable's
surface (conventionally "D{n}.1" where D{n} is the upstream —
commonly "D8.1"). Used when the upstream deliverable's frozen
contract legitimately lacks a surface the downstream needs AND no
narrower downstream reading (path b — Template 21) can satisfy the
acceptance rule. See `playbook.md § Phase A — D8-publication-gap
resolution` for the full decision tree + selection rule.

**The mini in mini-escalation matters.** A D{n}.1 change is
ADDITIVE-ONLY + NARROW: a re-export, a single-line factory, a
boundary widening of one symbol. Wider surface changes require
a full upstream re-open (which is a re-scope, not a
mini-escalation).

**When NOT to use path (c).** If the upstream HAS already
published sufficient primitives + the downstream can compose
narrowly → path (b) is correct (Template 21); use it instead.
Path (c) is heavier by design and must not be used when (b)
suffices.

---

## BEGIN D{n}.1 MINI-ESCALATION ARTIFACT

```markdown
---
role: dn1-mini-escalation
deliverable_id: <DELIVERABLE_ID>        # the DOWNSTREAM requesting
upstream_deliverable_id: `<upstream-id>`  # the UPSTREAM being widened
phase: D.4                               # typical phase of D{n}.1 landing
# The sanctioned D{n}.1 slug (e.g., d8.1-authority-action-reexport).
slug: <short-kebab-case>
# Minimal surface addition. Each path MUST exist in the upstream
# deliverable's allowed_paths AND be additive-only (no behavior
# change to existing upstream code).
additive_paths:
  - <path>
# Carve-out declaration on the DOWNSTREAM manifest. The downstream's
# scope.allowed_paths MAY include an UPSTREAM-owned path ONLY under
# an authorized D{n}.1 carve-out. Cite the one-line comment the
# downstream manifest carries in scope.forbidden_paths explaining
# the carve-out scope.
downstream_carveout:
  allowed_paths_entry: <path>
  forbidden_paths_comment: "<the one-line comment>"
# User authorization. D{n}.1 mini-escalations require explicit user
# sign-off (they change upstream surface).
authorization:
  user_directive: "<quote the directive>"
  timestamp: "<ISO-8601 UTC>"
# Rationale for why narrow composition (path b) could not satisfy.
rationale_over_path_b: "<prose explaining why Template 21 narrow composition was tried and fails>"
---

# D{n}.1 Mini-Escalation — `<upstream-id>`.1 for <DELIVERABLE_ID>

## Context

Which downstream deliverable is requesting the upstream surface
addition + the specific acceptance rule that cannot be satisfied
without it.

- **Downstream need:** <acceptance rule that motivated the escalation>
- **Why path (b) fails:** <specific attempt at narrow composition
  + why it could not satisfy the rule>

## Surface addition

Exact additive-only change being made to upstream. ADDITIVE-ONLY
means: no removed symbols, no renamed symbols, no behavior change
to existing upstream code, no removed tests. Only new surface
made available for downstream consumption.

- **Upstream file(s):** <file:line>
- **New surface:** <signature + purpose>
- **Diff shape:** <e.g., "one-line re-export of X in __init__.py">

## Selection-rule attestation

Confirm path (c) is the correct resolution:

- [ ] The upstream has NOT published sufficient primitives for
      narrow composition (Template 21 attempted + documented as
      insufficient).
- [ ] The gap is NOT in the downstream spec's acceptance rule
      (else path a — D.3.1).
- [ ] The proposed surface addition is ADDITIVE-ONLY + NARROW.
- [ ] User has explicitly authorized (cite in `authorization:`).
- [ ] Downstream manifest carries the `scope.allowed_paths`
      carve-out + one-line `scope.forbidden_paths` comment.

If any checkbox cannot be checked → path (c) is wrong. Halt and
return to the decision tree.

## Boundary discipline

- **D{n}.1 MUST NOT remove or rename any existing upstream
  symbol.** Any subtractive change escalates out of
  mini-escalation scope and requires full upstream re-open.
- **D{n}.1 MUST NOT change upstream behavior.** Re-exports +
  one-line factories + narrow boundary widenings only.
- **Additive-only does NOT permit exposing previously-private
  upstream internal state.** (v1.4+ MB-03 fix; extended by MB-03-R2
  fix at F7.) A re-export of a symbol whose current upstream
  visibility is private is NOT additive-only under M4.
  Structurally adding no removal/rename/behavior-change while
  promoting a private symbol to public is a surface expansion, not
  a narrow composition: it breaks the upstream's encapsulation
  boundary even though the mechanical "no removed symbols" check
  passes. Such changes require a full upstream re-open + spec
  revision, not a D{n}.1 mini-escalation.

  **Privacy signals (a symbol is considered private if ANY of):**

  1. **Symbol-name privacy** — underscore-prefixed (`_foo`,
     `__bar`) at the definition site.
  2. **`__all__`-declared exclusion** — upstream's module declares
     `__all__` AND the symbol is NOT in the list.
  3. **Module-path privacy convention** (v1.4+ MB-03-R2 fix) — the
     symbol's defining module has any of `internal`, `_internal`,
     `private`, `_private` as a path component or file basename
     anywhere under the upstream's source tree. Examples:
       - `upstream/internal.py` (file basename `internal`)
       - `upstream/_internal/foo.py` (path component `_internal`)
       - `upstream/private/bar.py` (path component `private`)
       - `upstream/sub/internal/mod.py` (nested path component)
     This closes the Python-convention gap where non-underscore
     symbols in non-`__all__` modules named by privacy-convention
     (e.g., `internal.py`) are *structurally public* under symbol-
     name + `__all__` rules alone but *socially private* by the
     upstream's module-layout convention.
  4. **Documented-internal** — the upstream's spec / README / API
     docs explicitly tag the symbol (or the whole module) as
     internal / private / non-public / "not part of the public
     API." The documentation-based signal is prose-based in v1.4;
     a stricter declarative mechanism (e.g., manifest-level
     `private_symbols: []` list) is candidate for v1.5.

  **Any of the four signals suffices.** A symbol is considered
  private if ANY signal applies; it is only considered public
  when NONE of the four apply. The OR-logic is intentional:
  upstream encapsulation is preserved whenever upstream has
  declared ANY privacy intent, even if the other signals are
  ambiguous.

  **Scope limit (v1.4+ MB-R3-02/SF-R3-02 acknowledgment, F12;
  scope-candidates cite added at F14).** The 4-signal list is a
  reasonable-coverage heuristic over Python-privacy conventions,
  NOT an exhaustive privacy detector. Three known residuals are
  tracked under
  `frameworks/llm-dev-v1/docs/v1.4.1-scope-candidates.md`
  § SC-1.4.1-02 as candidate closures for v1.5 (manifest-level
  declarations; not committed to v1.4.1 scope yet). The residuals
  documented here + deferred to v1.5:
  - **Mutable-state return.** A public function (e.g.,
    `get_state() -> dict`) may return a reference to upstream-
    internal mutable state. The symbol is public; the state it
    exposes is private. D{n}.1 re-exporting such a symbol is
    structurally additive-only AND passes all four signals —
    but semantically leaks internal state. Reviewers SHOULD
    flag this in the hand-off discussion (not via mechanical
    halt); v1.5 candidate: manifest-level
    `returns_mutable_state: [...]` declaration.
  - **Private-by-convention modules without privacy-convention
    naming.** Modules named `helpers.py`, `util.py`, or
    variants (`internals.py` plural, etc.) may be treated as
    internal by upstream authors but are not flagged by the
    4-signal list. Reviewers SHOULD consult upstream's module
    documentation; v1.5 candidate: manifest-level
    `private_modules: [...]` declaration.
  - **Silence-defaults-to-public.** If upstream documentation
    is silent on a symbol's public/private status AND signals
    (a)–(c) do not apply, the OR-logic resolves to public. An
    upstream intending "private-by-default" must adopt one of
    the four signal conventions; v1.5 candidate:
    `explicit_public_symbols: [...]` manifest declaration or
    upstream spec opt-in.

  Adopters with stricter privacy requirements MAY extend their
  own Template 22 fork with additional signals (e.g.,
  `@internal` decorator recognition, module-docstring scan for
  "internal" tags). Framework-bundled Template 22 ships the
  4-signal list as the minimum safe default.
- **D{n}.1 MUST ship tests.** The upstream deliverable's test
  suite MUST gain at least one anchor proving the new surface
  resolves (import succeeds + signature matches).
- **Carve-out scope is CLOSED.** The downstream's
  `scope.allowed_paths` carve-out authorizes EXACTLY the surface
  added here; other upstream paths remain forbidden.

## Review-board hand-off

This artifact is a first-class review input. B.1 / D.2 reviewers
cross-check that:
  1. The additive-only rule holds (no removed / renamed / behavior-
     changed upstream symbols).
  2. The downstream manifest's `scope.allowed_paths` carve-out
     exactly matches the additive surface.
  3. The upstream test suite carries the anchor(s) for the new
     surface.
  4. The rationale_over_path_b prose shows a genuine Template 21
     narrow-composition attempt (not a shortcut).
  5. **The additive surface does NOT expose a previously-private
     upstream internal symbol.** (v1.4+ MB-03 fix; extended by
     MB-03-R2 fix at F7.) Verify: the symbol's current upstream
     visibility is public under ALL FOUR privacy signals. A
     symbol is private if ANY of:
     (a) underscore-prefixed at definition site;
     (b) `__all__`-declared exclusion (upstream module declares
         `__all__` AND the symbol is not in the list);
     (c) module-path privacy convention — defining module has
         `internal`, `_internal`, `private`, or `_private` as a
         path component or file basename (e.g., `upstream/internal.py`,
         `upstream/_internal/foo.py`);
     (d) documented-internal in upstream spec / README / API docs.
     If the re-export promotes a private symbol to public under
     ANY of the four signals, the review MUST flag it as an
     encapsulation leak + return Needs-fixes pointing at full
     upstream re-open as the correct resolution path.
```

## END D{n}.1 MINI-ESCALATION ARTIFACT

---

## Halt conditions

- `additive_paths[]` includes a path that removes / renames /
  changes behavior of existing upstream symbols → NOT a
  mini-escalation. HALT — full upstream re-open required.
- `additive_paths[]` includes a re-export that promotes a
  previously-private upstream symbol to public. A symbol is
  private if ANY of: underscore-prefixed at definition; `__all__`-
  declared exclusion; module-path privacy convention (file path
  contains `internal`, `_internal`, `private`, or `_private` as
  a path component or basename); documented-internal. → HALT.
  Encapsulation leak masquerading as additive-only. Full upstream
  re-open + spec revision required. (v1.4+ MB-03 fix; module-path
  convention added at MB-03-R2 fix F7.)
- `authorization.user_directive` empty or placeholder → no user
  authorization. HALT — D{n}.1 requires explicit user sign-off.
- `downstream_carveout.allowed_paths_entry` does not match the
  downstream manifest's current `scope.allowed_paths` → manifest
  out of sync. HALT and update manifest first.
- Any selection-rule checkbox unchecked → path (c) is wrong.
  HALT and return to the decision tree.

## Provenance

- Retro §5 M4 three-class D8-publication-gap taxonomy, path (c).
- D12 D.4 r2 D8.1 mini-escalation first live instance (canonical
  exemplar): D12 needed `policy/__init__.py` to re-export
  `AuthorityAction`; D8 had not published this; D8.1 added
  one-line re-export + manifest scope carve-out; no wider D8
  rewrite. Evidence: `docs/retros/d12-approval-flow-retro.md`
  + retro §5 M4 "D.4 r2 pattern (one-line D8 re-export + manifest
  scope.allowed_paths add + one-line forbidden_paths comment)."
- Retro §9 guard-rails reinforce the boundary: #7 (do not broaden
  D.3 preservation to phantom blockers), #11 (do not collapse
  two-phase commit into single transaction), #10 (watch-item
  BREACHED is blocker-grade — a D{n}.1 that crosses a watch-item
  is still BREACHED).

v1.4 Phase 3 commit 3.3 (M4) introduced this template.
