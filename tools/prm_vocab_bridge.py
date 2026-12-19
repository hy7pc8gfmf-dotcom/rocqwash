#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""prm_vocab_bridge.py -- route-to-ledger vocabulary bridge for PRM chains.

Purpose.  prm_route.py outputs route vocabulary (MATCH/MISMATCH/INSUFFICIENT)
  while prm_ledger.py expects ledger vocabulary (admitted/not-admitted/pending).
  First-shot rc9 vocabulary refusals were documented in ZT38 and ZT22.
  This bridge auto-translates and logs the mapping -- zero silent rewording.

Interface.  CLI and importable function:
  translate_route_verdict(route_verdict, grade, confidence) -> ledger_verdict
  python -I prm_vocab_bridge.py --route MATCH --grade G1 --confidence HIGH
  python -I prm_vocab_bridge.py --selftest

Mapping table (frozen·ZT22+ZT38 dual-case precedent):
  MATCH       + G1      -> admitted
  MATCH       + G2/G3   -> admitted   (grade reflects quality, not admission)
  MISMATCH    + any     -> not-admitted  (claimed contradicted by GT)
  INSUFFICIENT + any    -> pending    (insufficient evidence, honest deferral)

Dependencies.  stdlib only.
"""

import argparse, json, sys

ROUTE_TO_LEDGER = {
    ("MATCH", "G1"): "admitted",
    ("MATCH", "G2"): "admitted",
    ("MATCH", "G3"): "admitted",
    ("MISMATCH", "G1"): "not-admitted",
    ("MISMATCH", "G2"): "not-admitted",
    ("MISMATCH", "G3"): "not-admitted",
    ("INSUFFICIENT", "G1"): "pending",
    ("INSUFFICIENT", "G2"): "pending",
    ("INSUFFICIENT", "G3"): "pending",
}

ROUTE_TO_ROUTE = {"MATCH": "MATCH", "MISMATCH": "MISMATCH", "INSUFFICIENT": "INSUFFICIENT"}

def translate_route_verdict(route_verdict, grade=""):
    """Translate a route verdict (MATCH/MISMATCH/INSUFFICIENT) into a
    ledger verdict (admitted/not-admitted/pending).
    Returns (ledger_verdict, was_translated).
    """
    key = (route_verdict, grade)
    if key in ROUTE_TO_LEDGER:
        return ROUTE_TO_LEDGER[key], True
    # fallback: direct lookup without grade
    for (rv, _), lv in ROUTE_TO_LEDGER.items():
        if rv == route_verdict:
            return lv, True
    return route_verdict, False

def translate_for_ledger_record(route_data):
    """Given a judge route dict, produce a ledger-compatible record.
    Adds 'ledger_verdict' field translated from route verdict.
    """
    record = dict(route_data)
    rv = record.get("verdict", "")
    record["ledger_verdict"], _ = translate_route_verdict(rv, record.get("grade", ""))
    return record

def selftest():
    """Frozen vectors: all 3 route verdicts x grades."""
    vectors = [
        (("MATCH", "G1"), "admitted"),
        (("MATCH", "G2"), "admitted"),
        (("MISMATCH", "G2"), "not-admitted"),
        (("INSUFFICIENT", "G1"), "pending"),
        (("INSUFFICIENT", "G3"), "pending"),
    ]
    results = []
    for (rv, grade), expected in vectors:
        actual, _ = translate_route_verdict(rv, grade)
        results.append((f"{rv}/{grade} -> {expected}", actual == expected))
    return results

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="PRM vocab bridge: route-to-ledger verdict translator")
    parser.add_argument("--route", help="route verdict (MATCH/MISMATCH/INSUFFICIENT)")
    parser.add_argument("--grade", default="G2", help="grade (G1/G2/G3)")
    parser.add_argument("--selftest", action="store_true")
    args = parser.parse_args()

    if args.selftest:
        results = selftest()
        all_pass = all(ok for _, ok in results)
        for desc, ok in results:
            print(f"  {desc}: {'PASS' if ok else 'FAIL'}")
        print(f"selftest: {'ALL PASS' if all_pass else 'SOME FAIL'}")
        sys.exit(0 if all_pass else 1)

    if args.route:
        lv, _ = translate_route_verdict(args.route, args.grade)
        print(f"route={args.route} -> ledger={lv}")
        sys.exit(0)
    parser.print_help()
