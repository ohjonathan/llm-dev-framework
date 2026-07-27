#!/usr/bin/env python3
"""P1-1 non-vacuity harness for AD11-AD13 — wave-1-evidence-rfc (#214), section-0.8 pass.

WHY THIS FILE EXISTS. The SECOND authorized terminal re-review (R25B-codex-verifier.md) ruled
P1-1 NOT CLOSED. The narrow all-zero bypass the section-0.7 pass fixed really is closed - the seat
reproduced both legs - but the ten conjuncts still admitted an artifact that checked nothing that
matters, because every one of them derived its counts from the `receipt_source` THE ARTIFACT
NAMED, and because `conditions_evaluated` carries condition NAMES and never condition RESULTS.

Two reference evaluators of the same schema (`evidence-relocated-only-verification/1`):

  AD10  the closed TEN-conjunct predicate the section-0.7 pass wrote into RFC 12.1.1.
  AD13  the closed THIRTEEN-conjunct predicate the section-0.8 pass writes into RFC 12.1.1,
        adding AD11 (the GATE enumerates the receipt corpus), AD12 (acceptance is RECOMPUTED
        from per-condition results) and AD13 (every result carries a proof the gate RE-DERIVES).

NEITHER IS SHIPPED CODE. This lane is design-only (N1, N2, N6): no resolver, no CLI, no
verification mode. These are reference evaluators OF THE RFC'S OWN STATED CONDITIONS, written
only to show that the corrected conjunction REFUSES artifacts the ten-conjunct one ADMITTED.
`Gate` below stands in for the git-object and receipt-byte reads a real gate performs; modelling
them is not implementing them, and no D.6 row in this lane may claim otherwise.

Usage:  python3 <this>          # prints the case table; exit 0 iff every expected flip happened
"""

import sys

REQUIRED = ["A%d" % i for i in range(1, 13)]      # A1..A12, no exemptions
TIP = "e3b0c44298fc1c149afbf4c8996fb924"          # the publication about to become authoritative
PARENT = "c0ffee00c0ffee00c0ffee00c0ffee00c0ffee00"   # the removal commit's PARENT


class Gate:
    """What the gate knows WITHOUT reading the artifact.

    `enumeration` - {path: blob_oid} for deliverable_id, read from the deliverable manifest in the
                    tree of `commit_oid_expected`. This is AD11's authority.
    `rows`        - {path: {run_id: [slot, ...]}} the receipt content at those blobs.
    `truth`       - {(run_id, slot, condition): proof} the proof value the gate RE-DERIVES from
                    git objects and receipt bytes. This is AD13's authority.
    """

    def __init__(self, enumeration, rows, truth=None, commit_oid_expected=PARENT):
        self.enumeration = enumeration
        self.rows = rows
        self.commit_oid_expected = commit_oid_expected
        self.truth = truth if truth is not None else {}

    def counts(self, paths):
        r = {}
        for p in paths:
            r.update(self.rows.get(p, {}))
        slots = [(run, s) for run, ss in r.items() for s in ss]
        return len(r), slots

    def recompute(self, run_id, slot, condition, proof):
        return self.truth.get((run_id, slot, condition), object()) == proof


def full_truth(rows):
    """Every condition of every slot has a re-derivable proof."""
    out = {}
    for path in rows:
        for run, slots in rows[path].items():
            for s in slots:
                for c in REQUIRED:
                    out[(run, s, c)] = "proof:%s/%s/%s" % (run, s, c)
    return out


# ---------------------------------------------------------------------------------------
# AD10 - the section-0.7 predicate. Reads its corpus from the ARTIFACT.
# ---------------------------------------------------------------------------------------

def AD10(art, gate):
    c, t, o = art["coverage"], art["totals"], art["outcomes"]
    if art.get("mode") != "relocated-only":
        return "REFUSED AD9: mode is not the literal relocated-only"
    declared = [e["path"] for e in art["receipt_source"]]
    rows_expected, slots = gate.counts(declared)          # derived - but from the ARTIFACT'S source
    slots_expected = len(slots)
    if rows_expected < 1 or slots_expected < 1:
        return "REFUSED AD8: empty corpus - vacuous truth is not coverage"
    if c["rows_total"] != rows_expected or c["slots_total"] != slots_expected:
        return ("REFUSED AD1: declared totals (%d rows / %d slots) != counts derived from "
                "receipt_source (%d rows / %d slots)"
                % (c["rows_total"], c["slots_total"], rows_expected, slots_expected))
    if c["rows_checked"] != rows_expected or c["slots_checked"] != slots_expected:
        return "REFUSED AD2: checked != derived total"
    keys = [(x["run_id"], x["slot"]) for x in o]
    if len(keys) != len(set(keys)):
        return "REFUSED AD3: duplicate (run_id, slot) outcome"
    if set(keys) != set(slots):
        return "REFUSED AD3: outcome key set != the set derived from receipt_source"
    if not (len(o) == c["slots_checked"] == slots_expected):
        return "REFUSED AD4: outcomes cardinality does not equal slots_checked"
    for x in o:
        if x["accepted"] is not True:
            return "REFUSED AD5: outcome %r is not accepted" % (x["slot"],)
        if x["errors"]:
            return "REFUSED AD5: accepted outcome %r carries errors" % (x["slot"],)
    for x in o:
        ce = x["conditions_evaluated"]
        if sorted(ce) != sorted(REQUIRED) or len(ce) != len(set(ce)):
            return "REFUSED AD6: outcome %r does not name each of A1-A12 exactly once" % (x["slot"],)
    acc = sum(1 for x in o if x["accepted"] is True)
    codes = [e["code"] for x in o for e in x["errors"]]
    rec = {"e_relocated_unresolved": codes.count("E_RELOCATED_UNRESOLVED"),
           "e_condition_unevaluated": codes.count("E_CONDITION_UNEVALUATED"),
           "other_errors": sum(1 for k in codes if k not in
                               ("E_RELOCATED_UNRESOLVED", "E_CONDITION_UNEVALUATED"))}
    if t["accepted"] != acc or any(t[k] != v for k, v in rec.items()):
        return "REFUSED AD7: declared totals do not reconcile to the outcomes"
    if any(rec.values()):
        return "REFUSED AD7: a nonzero recomputed error total"
    if art["publication"]["ref_tip"] != TIP:
        return "REFUSED AD10: ref_tip is not the publication about to become authoritative"
    return "ADMITTED"


# ---------------------------------------------------------------------------------------
# AD13 - the section-0.8 predicate. The GATE fixes the corpus; results are RECOMPUTED.
# ---------------------------------------------------------------------------------------

def AD13(art, gate):
    # AD11 FIRST, because every count below is only evidence once the corpus is the gate's.
    declared = art.get("receipt_source") or []
    paths = [e.get("path") for e in declared]
    if len(set(paths)) != len(paths):
        return "REFUSED AD11: receipt_source names the same path twice"
    if set(paths) != set(gate.enumeration):
        missing = sorted(set(gate.enumeration) - set(paths))
        extra = sorted(set(paths) - set(gate.enumeration))
        return ("REFUSED AD11: receipt_source is not SET-EQUAL to the corpus the gate enumerated "
                "for deliverable_id (missing %r, extra %r)" % (missing, extra))
    for e in declared:
        if e.get("commit_oid") != gate.commit_oid_expected:
            return ("REFUSED AD11: %s is declared at commit_oid %r, not the removal commit's "
                    "parent %r" % (e.get("path"), e.get("commit_oid"), gate.commit_oid_expected))
        if e.get("blob_oid") != gate.enumeration[e["path"]]:
            return ("REFUSED AD11: %s declares blob_oid %r; git reports %r at that commit"
                    % (e["path"], e.get("blob_oid"), gate.enumeration[e["path"]]))
    verdict = AD10(art, gate)                       # AD1-AD10, now over the gate-bound corpus
    if verdict != "ADMITTED":
        return verdict
    # AD12 - RECOMPUTE acceptance from per-condition results.
    for x in art["outcomes"]:
        recs = x.get("conditions")
        if not recs:
            return ("REFUSED AD12: outcome %r carries no conditions[] records - it named twelve "
                    "conditions and reported none of their results" % (x["slot"],))
        names = [r.get("condition") for r in recs]
        if sorted(names) != sorted(REQUIRED) or len(names) != len(set(names)):
            return ("REFUSED AD12: outcome %r has no exactly-one conditions[] record per A1-A12"
                    % (x["slot"],))
        if sorted(names) != sorted(x["conditions_evaluated"]):
            return ("REFUSED AD12: outcome %r disagrees between conditions_evaluated and "
                    "conditions[]; conditions[] governs" % (x["slot"],))
        # AD13 - each result must carry a proof the gate RE-DERIVES; otherwise it is unevaluated.
        results = {}
        for r in recs:
            ok = gate.recompute(x["run_id"], x["slot"], r["condition"], r.get("proof"))
            results[r["condition"]] = r.get("result") if ok else "unevaluated"
            if not ok and r.get("result") == "pass":
                return ("REFUSED AD13: outcome %r asserts %s: pass with a proof the gate cannot "
                        "recompute - treated as unevaluated" % (x["slot"], r["condition"]))
        derived_accepted = all(results[c] == "pass" for c in REQUIRED)
        if x["accepted"] is not derived_accepted:
            return ("REFUSED AD12: outcome %r declares accepted=%r; recomputed from its own "
                    "condition results it is %r" % (x["slot"], x["accepted"], derived_accepted))
        derived_errors = sorted(
            ("E_CONDITION_UNEVALUATED" if results[c] == "unevaluated" else "E_RELOCATED_UNRESOLVED")
            for c in REQUIRED if results[c] != "pass")
        if sorted(e["code"] for e in x["errors"]) != derived_errors:
            return ("REFUSED AD12: outcome %r declares errors %r; the gate recomputes %r"
                    % (x["slot"], sorted(e["code"] for e in x["errors"]), derived_errors))
    return "ADMITTED"


# ---------------------------------------------------------------------------------------
# Fixtures.
# ---------------------------------------------------------------------------------------

VICTIM = "review-board/victim-deliverable/lifecycle-receipts.yaml"
VICTIM2 = "review-board/victim-deliverable/lifecycle-receipts.part2.yaml"
IRRELEVANT = "review-board/some-other-deliverable/lifecycle-receipts.yaml"

ROWS = {VICTIM: {"run-a": ["raw_output", "stderr"], "run-b": ["raw_output"]},   # 2 rows / 3 slots
        VICTIM2: {"run-c": ["raw_output"]},                                    # 1 row  / 1 slot
        IRRELEVANT: {"run-z": ["raw_output"]}}                                 # 1 row  / 1 slot
BLOBS = {VICTIM: "blob-victim", VICTIM2: "blob-victim2", IRRELEVANT: "blob-other"}
TRUTH = full_truth(ROWS)

GATE = Gate({VICTIM: BLOBS[VICTIM]}, ROWS, TRUTH)                      # 1-file corpus
GATE2 = Gate({VICTIM: BLOBS[VICTIM], VICTIM2: BLOBS[VICTIM2]}, ROWS, TRUTH)   # 2-file corpus


def src(*paths):
    return [{"path": p, "blob_oid": BLOBS[p], "commit_oid": PARENT} for p in paths]


def art(source, rt, rc, st, sc, outcomes, totals, mode="relocated-only", tip=TIP):
    return {"schema": "evidence-relocated-only-verification/1", "mode": mode,
            "deliverable_id": "victim-deliverable",
            "publication": {"pub_id": "p1", "ref": "refs/evidence/pub/x", "ref_tip": tip},
            "receipt_source": source,
            "coverage": {"rows_total": rt, "rows_checked": rc,
                         "slots_total": st, "slots_checked": sc},
            "outcomes": outcomes, "totals": totals}


def T(n):
    return {"accepted": n, "e_relocated_unresolved": 0,
            "e_condition_unevaluated": 0, "other_errors": 0}


def oc(run, slot, accepted=True, errors=None, conds=None, results=None, proofs=True):
    """`results` maps condition -> pass|fail|unevaluated. `conditions` is omitted entirely when
    `results is None`, which is exactly the section-0.7 artifact shape: names, no results."""
    out = {"run_id": run, "slot": slot, "accepted": accepted,
           "conditions_evaluated": list(conds if conds is not None else REQUIRED),
           "errors": list(errors or [])}
    if results is not None:
        out["conditions"] = [
            {"condition": c, "result": results.get(c, "pass"),
             "proof": ("proof:%s/%s/%s" % (run, slot, c)) if proofs else "forged"}
            for c in REQUIRED]
    return out


VICTIM_FULL = [oc("run-a", "raw_output"), oc("run-a", "stderr"), oc("run-b", "raw_output")]
VICTIM_FULL_R = [oc("run-a", "raw_output", results={}), oc("run-a", "stderr", results={}),
                 oc("run-b", "raw_output", results={})]

CASES = [
    ("X1  THE RE-REVIEW'S COUNTEREXAMPLE: a real, reachable, IRRELEVANT one-row receipt file\n"
     "     named as receipt_source. 1/1 coverage, one unique outcome, accepted, empty errors,\n"
     "     all twelve condition NAMES, totals reconciled, literal mode, correct publication.\n"
     "     Victim receipt rows checked: 0.",
     art(src(IRRELEVANT), 1, 1, 1, 1, [oc("run-z", "raw_output")], T(1)), GATE, "flip"),

    ("X2  ALL TWELVE NAMES ASSERTED, NO RESULTS: the complete victim corpus, every outcome\n"
     "     accepted with errors: [] and conditions_evaluated A1..A12 - and no conditions[]\n"
     "     record, so nothing shows any condition was ever evaluated.",
     art(src(VICTIM), 2, 2, 3, 3, VICTIM_FULL, T(3)), GATE, "flip"),

    ("X3  RESULTS PRESENT BUT ONE PROOF DOES NOT RECOMPUTE: every condition claims pass; the\n"
     "     gate cannot re-derive the proofs on one outcome.",
     art(src(VICTIM), 2, 2, 3, 3,
         [oc("run-a", "raw_output", results={}), oc("run-a", "stderr", results={}),
          oc("run-b", "raw_output", results={}, proofs=False)], T(3)), GATE, "flip"),

    ("X4  AN UNEVALUATED CONDITION LAUNDERED INTO AN ACCEPTANCE: A12 is unevaluated, yet the\n"
     "     outcome declares accepted: true with errors: [].",
     art(src(VICTIM), 2, 2, 3, 3,
         [oc("run-a", "raw_output", results={}), oc("run-a", "stderr", results={}),
          oc("run-b", "raw_output", results={"A12": "unevaluated"})], T(3)), GATE, "flip"),

    ("X5  PARTIAL CORPUS: the deliverable's authoritative corpus is TWO receipt files; the\n"
     "     artifact declares only one and is internally perfect over it.",
     art(src(VICTIM), 2, 2, 3, 3, VICTIM_FULL_R, T(3)), GATE2, "flip"),

    ("X6  A FORGED blob_oid for the right path: the corpus is set-equal, the counts are right,\n"
     "     but the declared blob is not what git reports at the removal commit's parent.",
     art([{"path": VICTIM, "blob_oid": "blob-forged", "commit_oid": PARENT}],
         2, 2, 3, 3, VICTIM_FULL_R, T(3)), GATE, "flip"),

    ("X7  LEGITIMATE: the gate-enumerated corpus, complete and unique coverage, one\n"
     "     conditions[] record per A1-A12 with re-derivable proofs, all pass, totals reconciled.",
     art(src(VICTIM), 2, 2, 3, 3, VICTIM_FULL_R, T(3)), GATE, "both-admit"),

    ("X8  LEGITIMATE over the TWO-FILE corpus: both receipt files declared, 3 rows / 4 slots.",
     art(src(VICTIM, VICTIM2), 3, 3, 4, 4,
         VICTIM_FULL_R + [oc("run-c", "raw_output", results={})], T(4)), GATE2, "both-admit"),
]


def main():
    flips = expected = ok = 0
    for name, a, gate, want in CASES:
        old, new = AD10(a, gate), AD13(a, gate)
        print(name)
        rows, slots = gate.counts(list(gate.enumeration))
        print("     corpus the GATE enumerated      : %d file(s), %d rows, %d slots"
              % (len(gate.enumeration), rows, len(slots)))
        print("     AD10 (section-0.7, ten conjuncts)   : %s" % old)
        print("     AD13 (section-0.8, thirteen)        : %s" % new)
        if want == "flip":
            expected += 1
            if old.startswith("ADMITTED") and new.startswith("REFUSED"):
                flips += 1
                ok += 1
                print("     ==> FLIP: the ten-conjunct gate ADMITTED this; the thirteen REFUSE it")
            else:
                print("     ==> NOT A FLIP - this case does not demonstrate what it claims")
        else:
            if old.startswith("ADMITTED") and new.startswith("ADMITTED"):
                ok += 1
                print("     ==> both admit (the legitimate artifact still gates)")
            else:
                print("     ==> REGRESSION - a legitimate artifact is refused")
        print()
    print("flips demonstrated: %d of %d expected; cases behaving as stated: %d of %d"
          % (flips, expected, ok, len(CASES)))
    return 0 if (flips == expected and ok == len(CASES)) else 1


if __name__ == "__main__":
    sys.exit(main())
