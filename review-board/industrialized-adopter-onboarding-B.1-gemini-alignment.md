---
id: industrialized-adopter-onboarding-B.1-gemini-alignment
deliverable_id: industrialized-adopter-onboarding
phase: B.1
round: r1
role: alignment
family: gemini
provider_limited_fallback: true
strict_p3_gap: "Author family is claude-opus. Alignment lens claimed as gemini but executed in the claude-opus orchestrator session as a self-authored fallback review under the user's explicit fallback policy. No actual gemini CLI dispatch; static-inspection cap applies."
evidence_labels_used: [static-inspection]
reference_documents_consulted:
  - framework.md
  - playbook.md
  - PROVENANCE.md
  - ROADMAP.md
  - manifest/deliverable-manifest.schema.yaml
  - templates/04-review-board-alignment.md
  - templates/12-spec-author.md
status: completed
---

# B.1 Alignment Review — industrialized-adopter-onboarding / r1 / gemini (PROVIDER-LIMITED FALLBACK)

> **PROVIDER-LIMITED FALLBACK — NOT P3 EXTERNAL-FAMILY EVIDENCE.** This
> artifact was authored inside the claude-opus orchestrator session as a
> distinct-lens analytical pass against approved framework doctrine. It
> is NOT a true P3 external-family verdict (no gemini CLI dispatch
> occurred). The user's session-level fallback policy authorizes the
> artifact and requires the strict-P3 gap be stated explicitly; that gap
> is also recorded in the retrospective `p3_exception` block.

## File-existence attestation

- Branch: `main`; HEAD: `4887435`.
- Approved doctrine consulted: [framework.md](framework.md) (P3 strict review, P4 three-lens, P5 evidence-weighted consensus, P15 portability invariant, the new "Industrialized adopter surface (v1.5.0+)" section).
- Approved release-line policy: [ROADMAP.md](ROADMAP.md) v1.5.0 entry.
- Schema invariants: [manifest/deliverable-manifest.schema.yaml](manifest/deliverable-manifest.schema.yaml) `manifest_version` enum and required fields.
- Provenance: [PROVENANCE.md](PROVENANCE.md) v1.5.0 public-interfaces subsection.

## 1. Architecture compliance

The spec respects the canonical framework architecture:

- **P3 model diversity** is preserved at the manifest level (model_assignments declares three distinct non-author engineering families for B.1, D.2, D.5 — claude-sonnet/gemini/codex). The current session's deviation from that dispatch is captured separately as a provider-limited-review-exception in the retrospective; the manifest itself is compliant.
- **P15 portability invariant** (no maintainer-machine absolute paths in adopter surfaces) is normatively stated in spec §4.5 and `watch_item` (manifest line 280) and mechanically anchored to fixture group 15 ([examples/install-adopter-fixture.sh:293-298](examples/install-adopter-fixture.sh)) and gate `G-scope-1`.
- **P-implicit (additive-only schema enum)** is preserved by widening `manifest_version` to include `"1.5.0"` while keeping every prior enum value present — verified by [scripts/verify-version-bump.sh](scripts/verify-version-bump.sh).

## 2. Diagram-architecture cross-reference

§10.1 (component diagram) and §10.2 (sequence diagram) both reference the same canonical paths as §4 prose: `.llm-dev/config.yaml`, `.llm-dev/framework`, `scripts/llm-dev`, AGENTS markers. No diagram divergence.

## 3. Roadmap alignment

ROADMAP.md v1.5.0 section ("v1.5.0 — Pending review-board (TBD)") reaffirms the release-line split: v1.4.x is the feature patch line; v1.5.0 carries operational adopter-industrialization. The spec's §1 ("Overview") and §2 ("Scope") are consistent with that release-line decision. Deferred items (ADOPTERS.md, subtree-safety) are listed in both the spec §9 and the ROADMAP section as v1.5.x/v1.6 deferrals — consistent.

## 4. Constraint verification

| Constraint | Source | Verified? | Evidence |
|------------|--------|-----------|----------|
| `manifest_version` enum is additive-only | framework.md (schema invariants); [scripts/verify-version-bump.sh:75-96](scripts/verify-version-bump.sh) | Yes | Schema diff shows the enum gained `"1.5.0"`; no value removed. |
| Watch-item phrasing present in spec | manifest `watch_item:` line 280; gate `G-cardinality-2` | Yes | Spec §4.5 ([docs/specs/industrialized-adopter-onboarding-spec.md:170-178](docs/specs/industrialized-adopter-onboarding-spec.md)) carries the phrase "no maintainer-machine absolute paths" verbatim. |
| Forbidden paths untouched | manifest `forbidden_paths` ([manifest/industrialized-adopter-onboarding.yaml:38-42](manifest/industrialized-adopter-onboarding.yaml)) | Yes | `git diff --name-only` shows zero touches under `templates/`, `review-board/_invalidated/`, `.github/`, `examples/lifecycle-claim-fixtures/`. |
| Forbidden symbols absent | manifest `forbidden_symbols` ([manifest/industrialized-adopter-onboarding.yaml:43-47](manifest/industrialized-adopter-onboarding.yaml)) | Yes | No `framework_path: /Users/` or `/home/` in committed surfaces (verify-portability + fixture group 15). |
| Six required gate categories present | spec implicit via manifest `gate_prerequisites`; framework gate-categories invariant | Yes | Manifest lists test (×2), scope (×2), cardinality (×2), verdict-presence (×3), blocker-closure (×1), branch (×2) — verifiable via [scripts/verify-gate-categories.sh](scripts/verify-gate-categories.sh). |

## 5. Backward compatibility

Per spec §7 and PROVENANCE.md, the v1.2 manual onboarding flow remains supported unchanged (`examples/day-one.sh`, `tokens.local.md`, `ops/llm-dev-v1/` copy approach). No existing template, schema field, script, or doctrine principle is renamed or removed. The §12 helper-divergence disclosure shows both reused helpers (`day-one.sh`, `verify-adopter.sh`) are extended via existing extension points, not edited.

## 6. Consistency check

No prior-round artifacts exist (this is r1); no regression risk on that axis.

## 7. Deviation report

One conscious deviation:

- **Session-level provider-limited-review-exception.** The B.1 trio is being executed as fallback artifacts (this file + the peer + the adversarial) rather than as strict P3 dispatch through `scripts/dispatch-family-review.sh`. This is the user-authorized session-level deviation and is the reason every fallback artifact carries `provider_limited_fallback: true`. The retro carries the canonical `p3_exception` block.

No spec-internal deviations from approved doctrine.

## 8. Issues found

### Blocking (Alignment)

None.

### Should-fix (Alignment)

| ID | Description | Location | Disposition |
|----|-------------|----------|-------------|
| A-1 | The watch-item phrasing in `manifest.watch_item` (line 280) is comprehensive but lists "AGENTS managed block, README one-prompt section" alongside the installer/wrapper/config. The fixture group 15 only asserts the config and AGENTS surfaces — README content is not mechanically scanned. The README banner does not currently contain absolute paths, but a mechanical assertion would harden the contract. | [examples/install-adopter-fixture.sh:293-298](examples/install-adopter-fixture.sh); [README.md](README.md) | deferred (v1.5.x doc-tightening; not a v1.5.0 blocker — verify-portability.sh covers the bundle-side README). |

### Minor (Alignment)

| ID | Description | Location |
|----|-------------|----------|
| A-m1 | The spec's §11 anchor type vocabulary is consistent (`function`, `cli-flag`, `schema-field`, `test`, `deferred`) and matches prior-deliverable practice. No deviation. |

## 9. Verdict

**Approve.** Alignment is clean against framework.md doctrine, ROADMAP release-line policy, schema invariants, and PROVENANCE expectations. The only deviation is the user-authorized session-level fallback, which is documented end-to-end.

## 10. Notes

The static-inspection cap on this fallback artifact means I do not run `verify-*.sh` directly here; instead I rely on the status log's recorded green run and on the D.5 verifier artifacts (which DO carry direct-run evidence) to mechanically corroborate alignment claims.
