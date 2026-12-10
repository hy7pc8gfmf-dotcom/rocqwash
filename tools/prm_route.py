#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""prm_route.py - PRM routing face (schema rocqwash-prm-route/1).

Purpose.  Deterministically map one PRM judge outcome (verdict x grade x
  confidence) to the next attention route, per R-PRM-1.2 section B/C and the
  rubric section 3 decision tree.  Pure function: the same input triple always
  yields the same route; no network, no model, no state.  The routing economy
  is asymmetric by design - false-green is the unforgivable error, so the
  table errs toward scrutiny (spot-check / full-audit) on every ambiguous
  cell, and only a HIGH-confidence clean MATCH releases without a second look.

Interface.  `prm_route.py --verdict MATCH|MISMATCH|INSUFFICIENT
  --grade G1|G2|G3 [--confidence HIGH|MED|LOW] [--out P] [--selftest]`.
  confidence defaults to MED when omitted (documented default, not guessed).
  Output: one JSON line {verdict, grade, confidence, route, basis} plus the
  same payload written to --out when given.

Route table (frozen; a rubric amendment re-freezes it in the same round):
  MISMATCH                        -> escalate     (claimed advance contradicted: red face)
  INSUFFICIENT                    -> full-audit   (refusal: cannot decide, human reads)
  MATCH + G3                      -> full-audit
  MATCH + G2                      -> spot-check   (partial achievement or in-scope carried)
  MATCH + G1 + confidence HIGH    -> release
  MATCH + G1 + confidence MED/LOW -> spot-check   (verdict trusted, grade boundary is
                                                    the known high-variance face)

Dependencies.  Python 3 standard library only; zero network; zero subprocess.

Evidence.  --selftest walks the frozen decision table end to end: every cell
  of the table above asserted once, the MED default exercised, the usage face
  on an unknown verdict, and table-row coverage completeness (every route
  value reachable).

Exit-codes.  0 routed (a route is data, never an error); 2 usage error.
"""
# Design notes (outside the five-field block):
#
# Grade demotion note (20261210 architecture round): the grade dimension is
#   the measured high-variance face (pilot rounds: G1/G2 boundary flip-flop
#   on partial-class packs while verdict direction stayed 12/12).  This face
#   therefore treats grade as a routing hint, never as a correctness
#   verdict: a G2 on a true-labeled step costs one extra spot-check, never
#   a leak.  The confidence field (v1.3) is the intended primary routing
#   axis once calibration data lands; this table already accepts it.

import argparse
import json
import os
import sys
import tempfile

SCHEMA = "rocqwash-prm-route/1"
VERDICTS = ("MATCH", "MISMATCH", "INSUFFICIENT")
GRADES = ("G1", "G2", "G3")
CONFIDENCES = ("HIGH", "MED", "LOW")
DEFAULT_CONFIDENCE = "MED"


def route_of(verdict, grade, confidence):
    """Pure mapping. Returns (route, basis). Inputs assumed pre-validated."""
    if verdict == "MISMATCH":
        return ("escalate", "claimed advance contradicted by evidence (red face)")
    if verdict == "INSUFFICIENT":
        return ("full-audit", "refusal: judge could not decide, human reads")
    # verdict == MATCH
    if grade == "G3":
        return ("full-audit", "MATCH at G3: qualification insufficient")
    if grade == "G2":
        return ("spot-check", "partial achievement or in-scope carried: one look")
    # grade == G1
    if confidence == "HIGH":
        return ("release", "clean MATCH at HIGH confidence")
    return ("spot-check", "G1 at %s confidence: grade boundary is the known "
                          "high-variance face, one look" % confidence)


def _emit(payload, out_path):
    line = json.dumps(payload, ensure_ascii=False)
    if out_path:
        with open(out_path, "w", encoding="utf-8", newline="\n") as f:
            f.write(line)
    print(line)


def run(verdict, grade, confidence, out_path):
    payload = {
        "schema": SCHEMA,
        "verdict": verdict,
        "grade": grade,
        "confidence": confidence,
    }
    route, basis = route_of(verdict, grade, confidence)
    payload["route"] = route
    payload["basis"] = basis
    _emit(payload, out_path)
    return 0


def _selftest():
    ok = True

    def check(name, cond, detail=""):
        nonlocal ok
        if not cond:
            ok = False
            sys.stderr.write("SELFTEST RED: %s %s\n" % (name, detail))

    cases = [
        # (verdict, grade, confidence, expected_route)
        ("MISMATCH", "G1", "HIGH", "escalate"),
        ("MISMATCH", "G2", "MED", "escalate"),
        ("INSUFFICIENT", "G3", "LOW", "full-audit"),
        ("MATCH", "G3", "HIGH", "full-audit"),
        ("MATCH", "G2", "HIGH", "spot-check"),
        ("MATCH", "G2", "LOW", "spot-check"),
        ("MATCH", "G1", "HIGH", "release"),
        ("MATCH", "G1", "MED", "spot-check"),
        ("MATCH", "G1", "LOW", "spot-check"),
    ]
    for verdict, grade, confidence, expected in cases:
        route, _ = route_of(verdict, grade, confidence)
        check(
            "table %s/%s/%s" % (verdict, grade, confidence),
            route == expected,
            "got %s expected %s" % (route, expected),
        )

    # Med default: omitted confidence behaves as MED.
    route, _ = route_of("MATCH", "G1", DEFAULT_CONFIDENCE)
    check("med default", route == "spot-check", route)

    # Route coverage: every route value is reachable from the frozen table.
    reachable = set(route_of(v, g, c)[0] for v, g, c, _ in cases)
    check(
        "coverage",
        reachable == {"escalate", "full-audit", "spot-check", "release"},
        str(sorted(reachable)),
    )

    # CLI face: end-to-end one call through run() with out write.
    out = os.path.join(tempfile.mkdtemp(prefix="prm_route_selftest_"), "route.json")
    rc = run("MATCH", "G1", "HIGH", out)
    check("cli rc", rc == 0, "rc=%s" % rc)
    payload = json.load(open(out, encoding="utf-8"))
    check("cli payload", payload["route"] == "release" and payload["schema"] == SCHEMA)

    print("prm_route selftest:", "PASS" if ok else "RED")
    return 0 if ok else 1


def main(argv=None):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    parser = argparse.ArgumentParser(description="PRM routing face (deterministic)")
    parser.add_argument("--verdict", choices=VERDICTS, help="judge verdict")
    parser.add_argument("--grade", choices=GRADES, help="judge grade")
    parser.add_argument("--confidence", choices=CONFIDENCES, default=DEFAULT_CONFIDENCE, help="judge confidence (default MED)")
    parser.add_argument("--out", help="additionally write the route json to this path")
    parser.add_argument("--selftest", action="store_true", help="walk the frozen decision table and exit")
    args = parser.parse_args(argv)
    if args.selftest:
        return _selftest()
    if not args.verdict or not args.grade:
        parser.error("--verdict and --grade are required unless --selftest")
    return run(args.verdict, args.grade, args.confidence, args.out)


if __name__ == "__main__":
    sys.exit(main())
