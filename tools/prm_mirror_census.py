#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""prm_mirror_census.py -- mirror-face census: check all expected PRM faces in a directory.

Purpose.  Multiple waves reported "mirror face absent" as a friction point
  (ZT31-36 darwin line·ZT37·ZT40·ZB31-laursrc) -- absence was discovered
  mid-wave by seats rather than pre-flight.  This tool runs a census of all
  expected faces BEFORE wave start so absence is known upfront (device
  pre-check, not seat discovery).

Interface.  CLI:
  python -I prm_mirror_census.py --dir <faces_directory> [--verbose]
  python -I prm_mirror_census.py --selftest

Expected faces (frozen list · ZT44-48 dispatch precedent):
  _http_backoff.py, chain_graph.py, numeric_probe.py, prm_ledger.py,
  prm_pack.py, prm_route.py, prm_score.py, verify_prm_install.py

Dependencies.  stdlib only.
"""
import argparse, hashlib, json, os, sys

EXPECTED_FACES = [
    "_http_backoff.py",
    "chain_graph.py",
    "numeric_probe.py",
    "prm_ledger.py",
    "prm_pack.py",
    "prm_route.py",
    "prm_score.py",
    "verify_prm_install.py",
]

def census(faces_dir):
    """Run mirror-face census on a directory.
    Returns (present: list, absent: list, total: int, health: str).
    health = "GREEN" if all present, "YELLOW" if >half present, "RED" if <half.
    """
    present, absent = [], []
    for fn in EXPECTED_FACES:
        p = os.path.join(faces_dir, fn)
        if os.path.isfile(p):
            present.append(fn)
        else:
            absent.append(fn)
    total = len(EXPECTED_FACES)
    if len(present) == total:
        health = "GREEN"
    elif len(present) >= total // 2:
        health = "YELLOW"
    else:
        health = "RED"
    return present, absent, total, health

def full_census(faces_dir, verbose=False):
    """Extended census: file size + md5 per present face."""
    present, absent, total, health = census(faces_dir)
    details = []
    for fn in present:
        p = os.path.join(faces_dir, fn)
        h = hashlib.md5(open(p, "rb").read()).hexdigest()
        details.append({"file": fn, "bytes": os.path.getsize(p), "md5": h})
    result = {
        "dir": faces_dir,
        "health": health,
        "present": present,
        "absent": absent,
        "total_expected": total,
        "present_count": len(present),
        "details": details,
    }
    if verbose:
        for d in details:
            print(f"  {d['file']:36s} {d['bytes']:>8} B  {d['md5']}")
    return result

def selftest():
    """Frozen vectors: 3 cases (empty dir, partial dir, full dir)."""
    import tempfile
    results = []
    test_cases = [
        ("empty", []),
        ("partial", EXPECTED_FACES[:3]),
        ("full", EXPECTED_FACES),
    ]
    for desc, files in test_cases:
        with tempfile.TemporaryDirectory() as td:
            for fn in files:
                open(os.path.join(td, fn), "w").close()
            present, absent, total, health = census(td)
            ok = len(present) == len(files)
            results.append((f"{desc}: {len(present)}/{total} ({health})", ok))
    return results

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="PRM mirror-face census: pre-flight device check")
    parser.add_argument("--dir", help="faces directory to census")
    parser.add_argument("--verbose", action="store_true", help="show md5 per face")
    parser.add_argument("--selftest", action="store_true")
    args = parser.parse_args()

    if args.selftest:
        results = selftest()
        all_pass = all(ok for _, ok in results)
        for desc, ok in results:
            print(f"  {desc}: {'PASS' if ok else 'FAIL'}")
        print(f"selftest: {'ALL PASS' if all_pass else 'SOME FAIL'}")
        sys.exit(0 if all_pass else 1)

    if not args.dir or not os.path.isdir(args.dir):
        parser.error("--dir is required and must be a directory")

    result = full_census(args.dir, verbose=True)
    print(f"\ncensus: {result['health']} ({result['present_count']}/{result['total_expected']} present)")
    if result["absent"]:
        print(f"absent: {result['absent']}")
    sys.exit(0 if result["health"] == "GREEN" else 1)
