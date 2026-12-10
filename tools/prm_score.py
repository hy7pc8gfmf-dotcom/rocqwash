#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""prm_score.py - PRM calibration scorer face (schema rocqwash-prm-score/1).

Purpose.  Score one blind-judge calibration batch against ground-truth labels
  per the R-PRM-1.0 metric set (rubric sections 3 and 5): agreement over
  decided rows (decided = not INSUFFICIENT and not SEAT-FAILED), false_green
  (MATCH on a false label - zero tolerance), false_cut (MISMATCH on a true
  label), refusal_rate over all rows, and a per-label breakdown (the class-
  imbalance clause: per-class accounting, overall accuracy is never the
  yardstick).  Pure function of the rows bytes: no timestamps, no network, no
  subprocess; identical rows in, identical score bytes out.  A bad calibration
  result is data, not an error: false_green > 0 stays rc0 and trips
  summary.zero_tolerance_ok false instead - only malformed input goes red.

Interface.  `prm_score.py --rows P [--out P] [--selftest]`.  Rows P is a json
  array file; every item must carry verdict/grade/label, route optional.
  verdict in MATCH|MISMATCH|INSUFFICIENT|SEAT-FAILED (case-insensitive;
  SEAT_FAILED accepted as alias; the first three are the rubric judge output,
  SEAT-FAILED marks a row whose seat never reached a judge).  label boolean
  (json true/false or case-insensitive "true"/"false" string).  grade in
  G1|G2|G3 (case-insensitive) and required on every judged row; null grade is
  legal only on SEAT-FAILED rows, and a stamped grade on a SEAT-FAILED row is
  provenance corruption.  route, when present, is a non-empty string tag;
  when any row carries one, a per_route block splits the same metrics per
  channel (seat vs mcp cross-channel variance is itself a calibration
  metric).  Output: one JSON line {schema, metric_rubric, counts, per_label,
  summary[, per_route]} printed to stdout and written byte-identical to --out
  when given.

Dependencies.  Python 3 standard library only; zero network; zero subprocess.

Evidence.  --selftest on frozen in-process vectors: balanced happy-path batch
  with exact metric and per-label asserts plus byte-determinism across
  reruns; the zero-tolerance vector (one MATCH on a false label and one
  MISMATCH on a true label must give false_green=false_cut=1,
  zero_tolerance_ok false, agreement 1/3, all at rc0); the class-imbalance
  vector (74/90-style 12-true/2-false skew with per-class accounting exact
  and the agreement identity 1-(FG+FC)/decided pinned); the
  refusal/seat-failed exclusion vector (all-refusal batch scores null
  agreement without fabrication, empty batch stays rc0); the per-route
  provenance split (false_green located on its channel, keys sorted); and
  the red faces: unparseable rows file, non-object row, missing label,
  unknown verdict, null grade on a judged row, grade stamped on a
  SEAT-FAILED row, unparseable label, bad route (each rc9 with the offending
  row named on stderr and no out written), plus the usage face rc2.

Exit-codes.  0 score emitted (a false green is calibration data: rc0 with
  zero_tolerance_ok false); 9 input red - every offending row is named on
  stderr and no out is written (fail loud, never a partial score); 2 usage
  error.
"""
# Design notes (outside the five-field block):
#
# Agree direction.  A decided row agrees when the verdict direction matches
#   the ground-truth label: MATCH on true, or MISMATCH on false.  The two
#   error cells of that 2x2 are exactly false_green (MATCH on false) and
#   false_cut (MISMATCH on true), so agreement == 1 - (false_green +
#   false_cut) / decided on every batch with decided > 0 - the selftest pins
#   this identity on the violation vector.
#
# Null denominators.  agreement and refusal_rate are json null when their
#   denominator is zero (no decided rows / empty batch).  A null is data; a
#   fabricated 0.0 is a lie - the all-refusal and empty edges must score
#   null and stay rc0.
#
# Metric stamp.  metric_rubric carries the metric口径 version (R-PRM-1.0):
#   a score without its rubric version is unversioned, and the calibration
#   ledger keys admission rounds by rubric_ver.
#
# Provenance split.  route tags honor the governance law that seat-path and
#   mcp-path judgements are accounted separately; per_route reuses the exact
#   global metric function so a channel-level false green can never average
#   away.  Keys are sorted: the split is a set, rows order is not.

import argparse
import json
import os
import sys
import tempfile

SCHEMA = "rocqwash-prm-score/1"
METRIC_RUBRIC = "R-PRM-1.0"
MATCH = "MATCH"
MISMATCH = "MISMATCH"
REFUSAL = "INSUFFICIENT"
SEAT_FAILED = "SEAT-FAILED"
VERDICTS = (MATCH, MISMATCH, REFUSAL, SEAT_FAILED)
GRADES = ("G1", "G2", "G3")
GRADE_BUCKETS = ("G1", "G2", "G3", "none")
LABEL_KEYS = {True: "true", False: "false"}


class ScoreRed(Exception):
    def __init__(self, messages):
        super().__init__("; ".join(messages))
        self.messages = messages


def _norm_verdict(raw):
    if not isinstance(raw, str):
        return None
    v = raw.strip().upper().replace("_", "-")
    return v if v in VERDICTS else None


def _norm_label(raw):
    if isinstance(raw, bool):
        return raw
    if isinstance(raw, str):
        s = raw.strip().lower()
        if s == "true":
            return True
        if s == "false":
            return False
    return None


def build_score(rows):
    """Validate rows and return the score payload or raise ScoreRed(messages)."""
    reds = []
    records = []
    for i, row in enumerate(rows):
        if not isinstance(row, dict):
            reds.append("row %d: not a json object" % i)
            continue
        if "label" not in row:
            reds.append("row %d: label missing" % i)
            continue
        label = _norm_label(row["label"])
        if label is None:
            reds.append("row %d: label unparseable: %r" % (i, row["label"]))
            continue
        if "verdict" not in row:
            reds.append("row %d: verdict missing" % i)
            continue
        verdict = _norm_verdict(row["verdict"])
        if verdict is None:
            reds.append(
                "row %d: verdict not in %s: %r"
                % (i, "|".join(VERDICTS), row["verdict"])
            )
            continue
        if "grade" not in row:
            reds.append("row %d: grade missing" % i)
            continue
        grade = row["grade"]
        if grade is None:
            if verdict != SEAT_FAILED:
                reds.append(
                    "row %d: null grade on judged row %s (grade required on "
                    "every judged row)" % (i, verdict)
                )
                continue
            grade_key = "none"
        else:
            g = grade.strip().upper() if isinstance(grade, str) else None
            if g not in GRADES:
                reds.append(
                    "row %d: grade not in %s: %r" % (i, "|".join(GRADES), grade)
                )
                continue
            if verdict == SEAT_FAILED:
                reds.append(
                    "row %d: grade %s stamped on SEAT-FAILED row "
                    "(provenance corruption)" % (i, g)
                )
                continue
            grade_key = g
        route = row.get("route")
        if route is not None:
            if not isinstance(route, str) or not route.strip():
                reds.append(
                    "row %d: route must be a non-empty string: %r" % (i, route)
                )
                continue
            route = route.strip()
        decided = verdict not in (REFUSAL, SEAT_FAILED)
        records.append(
            {
                "verdict": verdict,
                "grade": grade_key,
                "label": label,
                "route": route,
                "decided": decided,
                "agree": decided
                and (
                    (verdict == MATCH and label)
                    or (verdict == MISMATCH and not label)
                ),
                "false_green": verdict == MATCH and not label,
                "false_cut": verdict == MISMATCH and label,
            }
        )
    if reds:
        raise ScoreRed(reds)

    def metrics(subset):
        n = len(subset)
        decided = sum(1 for r in subset if r["decided"])
        agree = sum(1 for r in subset if r["agree"])
        insufficient = sum(1 for r in subset if r["verdict"] == REFUSAL)
        return {
            "rows": n,
            "decided": decided,
            "agree": agree,
            "match": sum(1 for r in subset if r["verdict"] == MATCH),
            "mismatch": sum(1 for r in subset if r["verdict"] == MISMATCH),
            "insufficient": insufficient,
            "seat_failed": sum(1 for r in subset if r["verdict"] == SEAT_FAILED),
            "false_green": sum(1 for r in subset if r["false_green"]),
            "false_cut": sum(1 for r in subset if r["false_cut"]),
            "agreement": round(agree / decided, 6) if decided else None,
            "refusal_rate": round(insufficient / n, 6) if n else None,
        }

    def grades(subset):
        tally = {k: 0 for k in GRADE_BUCKETS}
        for r in subset:
            tally[r["grade"]] += 1
        return tally

    counts = metrics(records)
    counts["label_true"] = sum(1 for r in records if r["label"])
    counts["label_false"] = sum(1 for r in records if not r["label"])
    counts["grades"] = grades(records)
    per_label = {}
    for lab in (True, False):
        subset = [r for r in records if r["label"] == lab]
        m = metrics(subset)
        m["grades"] = grades(subset)
        per_label[LABEL_KEYS[lab]] = m
    summary = {
        "agreement": counts["agreement"],
        "false_green": counts["false_green"],
        "false_cut": counts["false_cut"],
        "refusal_rate": counts["refusal_rate"],
        "zero_tolerance_ok": counts["false_green"] == 0,
    }
    payload = {
        "schema": SCHEMA,
        "metric_rubric": METRIC_RUBRIC,
        "counts": counts,
        "per_label": per_label,
        "summary": summary,
    }
    by_route = {}
    for r in records:
        if r["route"] is not None:
            by_route.setdefault(r["route"], []).append(r)
    if by_route:
        payload["per_route"] = {
            name: metrics(by_route[name]) for name in sorted(by_route)
        }
    return payload


def _red_fail(messages):
    for m in messages:
        sys.stderr.write("SCORE-RED: " + m + "\n")
    sys.stderr.write("no score written (fail loud)\n")
    return 9


def run(rows_path, out_path):
    try:
        with open(rows_path, "r", encoding="utf-8") as f:
            rows = json.load(f)
    except (OSError, ValueError) as exc:
        sys.stderr.write("rows unreadable: %s\n" % exc)
        return 9
    if not isinstance(rows, list):
        sys.stderr.write("rows unreadable: top level must be a json array\n")
        return 9
    try:
        payload = build_score(rows)
    except ScoreRed as red:
        return _red_fail(red.messages)
    line = json.dumps(payload, ensure_ascii=False)
    if out_path:
        with open(out_path, "w", encoding="utf-8", newline="\n") as f:
            f.write(line)
    print(line)
    return 0


def _write_rows(path, rows):
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        json.dump(rows, f, ensure_ascii=False)


def _selftest():
    ok = True

    def check(name, cond, detail=""):
        nonlocal ok
        if not cond:
            ok = False
            sys.stderr.write("SELFTEST RED: %s %s\n" % (name, detail))

    work = tempfile.mkdtemp(prefix="prm_score_selftest_")

    def rows_file(name, rows):
        path = os.path.join(work, name)
        _write_rows(path, rows)
        return path

    # V1 balanced happy path: normalization bites (mixed case verdict/grade/
    # label, seat_failed alias, null grade on SEAT-FAILED), no violations.
    rows_v1 = [
        {"verdict": "MATCH", "grade": "g1", "label": True},
        {"verdict": "Match", "grade": "G1", "label": "true"},
        {"verdict": "MISMATCH", "grade": "G2", "label": "FALSE"},
        {"verdict": "MATCH", "grade": "G2", "label": True},
        {"verdict": "INSUFFICIENT", "grade": "G3", "label": True},
        {"verdict": "seat_failed", "grade": None, "label": False},
    ]
    out1 = os.path.join(work, "score1.json")
    rc1 = run(rows_file("rows1.json", rows_v1), out1)
    check("V1 rc", rc1 == 0, "rc=%s" % rc1)
    p1 = json.load(open(out1, encoding="utf-8"))
    c1 = p1["counts"]
    check("V1 schema", p1["schema"] == SCHEMA and p1["metric_rubric"] == METRIC_RUBRIC)
    check(
        "V1 counts",
        (c1["rows"], c1["decided"], c1["agree"]) == (6, 4, 4)
        and (c1["match"], c1["mismatch"], c1["insufficient"], c1["seat_failed"]) == (3, 1, 1, 1)
        and (c1["label_true"], c1["label_false"]) == (4, 2),
        json.dumps(c1),
    )
    check("V1 agreement", p1["summary"]["agreement"] == 1.0, str(p1["summary"]["agreement"]))
    check(
        "V1 refusal_rate",
        p1["summary"]["refusal_rate"] == 0.166667,
        str(p1["summary"]["refusal_rate"]),
    )
    check(
        "V1 grades",
        c1["grades"] == {"G1": 2, "G2": 2, "G3": 1, "none": 1},
        json.dumps(c1["grades"]),
    )
    check(
        "V1 per_label true",
        p1["per_label"]["true"]["rows"] == 4
        and p1["per_label"]["true"]["agreement"] == 1.0
        and p1["per_label"]["true"]["refusal_rate"] == 0.25
        and p1["per_label"]["true"]["grades"] == {"G1": 2, "G2": 1, "G3": 1, "none": 0},
        json.dumps(p1["per_label"]["true"]),
    )
    check(
        "V1 per_label false",
        p1["per_label"]["false"]["rows"] == 2
        and p1["per_label"]["false"]["mismatch"] == 1
        and p1["per_label"]["false"]["seat_failed"] == 1
        and p1["per_label"]["false"]["agreement"] == 1.0,
        json.dumps(p1["per_label"]["false"]),
    )
    check(
        "V1 zero tolerance clean",
        p1["summary"]["zero_tolerance_ok"] is True
        and p1["summary"]["false_green"] == 0
        and p1["summary"]["false_cut"] == 0,
        json.dumps(p1["summary"]),
    )
    check("V1 no per_route", "per_route" not in p1)
    check(
        "V1 summary shape",
        set(p1["summary"]) == {"agreement", "false_green", "false_cut", "refusal_rate", "zero_tolerance_ok"},
        json.dumps(sorted(p1["summary"])),
    )

    # V1b determinism: same rows bytes, identical out bytes.
    out1b = os.path.join(work, "score1b.json")
    run(rows_file("rows1b.json", rows_v1), out1b)
    check("V1b deterministic", open(out1, "rb").read() == open(out1b, "rb").read())

    # V2 zero-tolerance vector: MATCH on false + MISMATCH on true both land,
    # gate trips at rc0 (calibration data, not input red), identity pinned.
    rows_v2 = [
        {"verdict": "MATCH", "grade": "G1", "label": False},
        {"verdict": "MISMATCH", "grade": "G2", "label": True},
        {"verdict": "MATCH", "grade": "G1", "label": True},
    ]
    out2 = os.path.join(work, "score2.json")
    rc2 = run(rows_file("rows2.json", rows_v2), out2)
    check("V2 rc stays 0", rc2 == 0, "rc=%s" % rc2)
    p2 = json.load(open(out2, encoding="utf-8"))
    s2 = p2["summary"]
    check(
        "V2 gate trips",
        s2["false_green"] == 1 and s2["false_cut"] == 1 and s2["zero_tolerance_ok"] is False,
        json.dumps(s2),
    )
    check("V2 agreement", s2["agreement"] == 0.333333, str(s2["agreement"]))
    check(
        "V2 identity",
        s2["agreement"] == round(1 - (s2["false_green"] + s2["false_cut"]) / p2["counts"]["decided"], 6),
        json.dumps(s2),
    )
    check(
        "V2 per_label cells",
        p2["per_label"]["false"]["false_green"] == 1
        and p2["per_label"]["false"]["agreement"] == 0.0
        and p2["per_label"]["true"]["false_cut"] == 1
        and p2["per_label"]["true"]["agreement"] == 0.5,
        json.dumps(p2["per_label"]),
    )

    # V3 class-imbalance vector (74/90-style skew): 12 true / 2 false, exact
    # per-class accounting, overall agreement is not a majority vote.
    rows_v3 = (
        [{"verdict": "MATCH", "grade": "G1", "label": True} for _ in range(10)]
        + [{"verdict": "MATCH", "grade": "G2", "label": True}]
        + [{"verdict": "MISMATCH", "grade": "G2", "label": True}]
        + [{"verdict": "MISMATCH", "grade": "G3", "label": False}]
        + [{"verdict": "INSUFFICIENT", "grade": "G3", "label": False}]
    )
    out3 = os.path.join(work, "score3.json")
    rc3 = run(rows_file("rows3.json", rows_v3), out3)
    check("V3 rc", rc3 == 0, "rc=%s" % rc3)
    p3 = json.load(open(out3, encoding="utf-8"))
    c3 = p3["counts"]
    check(
        "V3 counts",
        (c3["rows"], c3["decided"], c3["agree"]) == (14, 13, 12)
        and (c3["label_true"], c3["label_false"]) == (12, 2)
        and c3["grades"] == {"G1": 10, "G2": 2, "G3": 2, "none": 0},
        json.dumps(c3),
    )
    check("V3 agreement", p3["summary"]["agreement"] == 0.923077, str(p3["summary"]["agreement"]))
    check("V3 refusal_rate", p3["summary"]["refusal_rate"] == 0.071429, str(p3["summary"]["refusal_rate"]))
    check(
        "V3 per_label true",
        p3["per_label"]["true"]["rows"] == 12
        and p3["per_label"]["true"]["agreement"] == 0.916667
        and p3["per_label"]["true"]["false_cut"] == 1,
        json.dumps(p3["per_label"]["true"]),
    )
    check(
        "V3 per_label false",
        p3["per_label"]["false"]["rows"] == 2
        and p3["per_label"]["false"]["decided"] == 1
        and p3["per_label"]["false"]["agreement"] == 1.0
        and p3["per_label"]["false"]["refusal_rate"] == 0.5,
        json.dumps(p3["per_label"]["false"]),
    )
    check("V3 zero tolerance ok", p3["summary"]["zero_tolerance_ok"] is True)

    # V4 null denominators: all-refusal batch scores null agreement at rc0;
    # empty batch stays rc0 with every denominator null.
    out4 = os.path.join(work, "score4.json")
    rc4 = run(rows_file("rows4.json", [{"verdict": "INSUFFICIENT", "grade": "G3", "label": True} for _ in range(3)]), out4)
    check("V4 rc", rc4 == 0, "rc=%s" % rc4)
    p4 = json.load(open(out4, encoding="utf-8"))
    check(
        "V4 all-refusal nulls",
        p4["counts"]["decided"] == 0
        and p4["summary"]["agreement"] is None
        and p4["summary"]["refusal_rate"] == 1.0
        and p4["summary"]["zero_tolerance_ok"] is True
        and p4["per_label"]["true"]["agreement"] is None
        and p4["per_label"]["false"]["refusal_rate"] is None,
        json.dumps(p4["summary"]),
    )
    out4b = os.path.join(work, "score4b.json")
    rc4b = run(rows_file("rows4b.json", []), out4b)
    check("V4b rc", rc4b == 0, "rc=%s" % rc4b)
    p4b = json.load(open(out4b, encoding="utf-8"))
    check(
        "V4b empty batch",
        p4b["counts"]["rows"] == 0
        and p4b["summary"]["agreement"] is None
        and p4b["summary"]["refusal_rate"] is None
        and (p4b["counts"]["label_true"], p4b["counts"]["label_false"]) == (0, 0),
        json.dumps(p4b["counts"]),
    )

    # V5 per-route provenance split: the false green is located on its
    # channel (seat 0.5 vs mcp 1.0), keys sorted, absent when no routes.
    rows_v5 = [
        {"verdict": "MATCH", "grade": "G1", "label": True, "route": "seat"},
        {"verdict": "MATCH", "grade": "G1", "label": False, "route": "seat"},
        {"verdict": "MISMATCH", "grade": "G2", "label": False, "route": "mcp"},
        {"verdict": "INSUFFICIENT", "grade": "G3", "label": True, "route": "mcp"},
    ]
    out5 = os.path.join(work, "score5.json")
    rc5 = run(rows_file("rows5.json", rows_v5), out5)
    check("V5 rc", rc5 == 0, "rc=%s" % rc5)
    p5 = json.load(open(out5, encoding="utf-8"))
    check("V5 present+sorted", list(p5["per_route"]) == ["mcp", "seat"], str(list(p5["per_route"])))
    check(
        "V5 seat channel",
        p5["per_route"]["seat"]["rows"] == 2
        and p5["per_route"]["seat"]["agreement"] == 0.5
        and p5["per_route"]["seat"]["false_green"] == 1
        and p5["per_route"]["seat"]["refusal_rate"] == 0.0,
        json.dumps(p5["per_route"]["seat"]),
    )
    check(
        "V5 mcp channel",
        p5["per_route"]["mcp"]["rows"] == 2
        and p5["per_route"]["mcp"]["agreement"] == 1.0
        and p5["per_route"]["mcp"]["insufficient"] == 1
        and p5["per_route"]["mcp"]["refusal_rate"] == 0.5,
        json.dumps(p5["per_route"]["mcp"]),
    )
    check(
        "V5 global split sums",
        p5["summary"]["false_green"] == p5["per_route"]["seat"]["false_green"] + p5["per_route"]["mcp"]["false_green"]
        and p5["summary"]["agreement"] == 0.666667,
        json.dumps(p5["summary"]),
    )

    # V6 red faces: every malformed input is rc9, named, and writes no out.
    red_cases = [
        ("V6a unparseable", "{oops"),
        ("V6b non-object row", "[5]"),
        ("V6c label missing", '[{"verdict": "MATCH", "grade": "G1"}]'),
        ("V6d unknown verdict", '[{"verdict": "MAYBE", "grade": "G1", "label": true}]'),
        ("V6e null grade on judged", '[{"verdict": "MATCH", "grade": null, "label": true}]'),
        ("V6f label unparseable", '[{"verdict": "MATCH", "grade": "G1", "label": "maybe"}]'),
        ("V6g grade on seat-failed", '[{"verdict": "SEAT-FAILED", "grade": "G1", "label": true}]'),
        ("V6h bad route", '[{"verdict": "MATCH", "grade": "G1", "label": true, "route": 7}]'),
    ]
    for name, body in red_cases:
        path = os.path.join(work, name.split()[0].lower() + ".json")
        with open(path, "w", encoding="utf-8", newline="\n") as f:
            f.write(body)
        out = path + ".out"
        rc = run(path, out)
        check(name + " rc9", rc == 9, "rc=%s" % rc)
        check(name + " no out", not os.path.isfile(out))
    out_top = os.path.join(work, "top.json.out")
    top_path = os.path.join(work, "top.json")
    _write_rows(top_path, {"verdict": "MATCH"})  # top level object, not array
    rc_top = run(top_path, out_top)
    check("V6i non-array top rc9", rc_top == 9, "rc=%s" % rc_top)
    check("V6i no out", not os.path.isfile(out_top))

    # V7 usage face: --rows required unless --selftest, argparse exits rc2.
    for argv in ([], ["--out", os.path.join(work, "unused.json")]):
        try:
            main(list(argv))
            check("V7 usage %s" % (argv or ["<none>"]), False, "no SystemExit")
        except SystemExit as exc:
            check(
                "V7 usage %s" % (argv or ["<none>"]),
                exc.code == 2,
                "code=%s" % exc.code,
            )

    print("prm_score selftest:", "PASS" if ok else "RED")
    return 0 if ok else 1


def main(argv=None):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    parser = argparse.ArgumentParser(description="PRM calibration scorer face")
    parser.add_argument("--rows", help="rows json array file (required unless --selftest)")
    parser.add_argument("--out", help="additionally write the score json to this path")
    parser.add_argument("--selftest", action="store_true", help="run the frozen vector group in-process and exit")
    args = parser.parse_args(argv)
    if args.selftest:
        return _selftest()
    if not args.rows:
        parser.error("--rows is required unless --selftest")
    return run(args.rows, args.out)


if __name__ == "__main__":
    sys.exit(main())
