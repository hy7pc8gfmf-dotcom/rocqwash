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
  --grade G1|G2|G3 [--confidence HIGH|MED|LOW] [--out P]
  [--chain-id S] [--step-no S] [--pack-md5 S] [--pack-ref S]
  [--selftest]`,
  or the batch form `--rows P`: route every row of a json array file in one
  call.  confidence defaults to MED when omitted (documented default, not
  guessed).  The four envelope flags (all optional caller data) stamp a
  "ref" block into the routed row: single-form output is one JSON line
  {verdict, grade, confidence[, ref,] route, basis} plus the same payload
  written to --out when given; with no envelope flag the payload is
  byte-identical to the pre-envelope contract (ref absent).  Batch rows
  carry {verdict, grade, confidence?, id?, ref?}: verdict/grade/
  confidence are case-insensitive (SEAT_FAILED accepted as an alias, the
  prm_score discipline); SEAT-FAILED rows carry no grade (a stamped grade
  is provenance corruption) and route full-audit; an optional non-empty
  string id is echoed verbatim so an orchestrator can join routes back to
  its candidate list without positional bookkeeping; an optional per-row
  ref object (keys inside chain_id/step_no/pack_md5/pack_ref, values
  non-empty strings) is echoed verbatim so a batch line names its own
  pack.  Batch output: one
  route line per row {schema, row[, id,][ref,] verdict, grade, confidence,
  route, basis} in rows order, then one summary line {schema
  rocqwash-prm-route-batch/1, rows, route_counts (all four routes, fixed
  attention-ladder key order), highest_scrutiny (most severe route present,
  null when the batch is empty)}; --out additionally receives the full
  batch doc {schema, routes, summary} as one JSON line.  An empty batch is
  data (rc0, every count zero, highest_scrutiny null), never an error.
  --rows is mutually exclusive with --verdict/--grade/--confidence (rc2);
  a provided-but-blank envelope flag is rc2 too.

Route table (frozen; a rubric amendment re-freezes it in the same round):
  MISMATCH                        -> escalate     (claimed advance contradicted: red face)
  INSUFFICIENT                    -> full-audit   (refusal: cannot decide, human reads)
  MATCH + G3                      -> full-audit
  MATCH + G2                      -> spot-check   (partial achievement or in-scope carried)
  MATCH + G1 + confidence HIGH    -> release
  MATCH + G1 + confidence MED/LOW -> spot-check   (verdict trusted, grade boundary is
                                                    the known high-variance face)

Dependencies.  Python 3 standard library only; zero network; zero subprocess.

Evidence.  --selftest walks the frozen decision table end to end: the full
  27-cell verdict x grade x confidence grid asserted cell-by-cell against
  the frozen GRID27 expectation table (release 1 / spot-check 5 /
  full-audit 12 / escalate 9, EXP-20261212-0021 finding 1) and the same
  grid routed as one batch with the summary tally pinned to that
  distribution, the MED default exercised, the usage face
  on an unknown verdict, and table-row coverage completeness (every route
  value reachable); the batch group: happy five-row batch (per-row routes,
  id echo, route_counts, highest_scrutiny, --out doc), normalization and
  SEAT-FAILED vectors with byte-determinism across reruns, the empty batch
  rc0, the red-row group each rc9 named with no out written, and the
  --rows/--verdict and --rows/--confidence usage conflicts rc2; the
  envelope group (20261213 p6): single-form ref stamp with route
  invariance, omission byte-compat, byte-determinism, the partial
  envelope, the blank-flag rc2, and the batch per-row ref echo with its
  four red shapes (scalar, unknown key, blank value, numeric value).

Exit-codes.  0 routed (a route is data, never an error); 9 batch rows red -
  every offending row is named on stderr and no route or --out is written
  (fail loud, never a partial batch); 2 usage error.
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
#
# Batch face (20261212 derivation round, additive).  The route face was
#   the only core PRM face without a file-input form: pack reads --spec,
#   score reads --rows, ledger reads --append, but route took scalar argv
#   only - a seat holding N judged candidates paid N invocations and lost
#   the join-key between route and candidate.  --rows routes the whole
#   candidate list in one deterministic call and closes with a summary an
#   orchestrator can act on without parsing every row: route_counts (all
#   four routes, fixed attention-ladder order) and highest_scrutiny (the
#   most severe route present - any non-release value means the batch
#   holds a human-gate row).  The frozen table route_of is untouched: the
#   batch wrapper normalizes tokens (case-insensitive, seat_failed alias,
#   prm_score discipline), maps SEAT-FAILED to full-audit (a seat that
#   never reached a judge is a human-reads face, so a batch containing one
#   can never summarize as release), and delegates every judged row to the
#   same pure function the single form uses.  Null denominators stay data:
#   an empty batch is rc0 with highest_scrutiny null, mirroring the score
#   face's empty-batch law.  Batch reds fail loud rc9 with every offending
#   row named and nothing written, mirroring the score face's fail-loud
#   discipline; the single form keeps its exact byte contract.
#
# Grid face (20261213 p3 round, additive).  The base selftest asserted 9 of
#   the 27 triple cells - and release, the only no-second-look gate, rode
#   on a single vector - while the value-coverage check proved reachability,
#   not cell coverage (EXP-20261212-0021 finding 1).  The frozen GRID27
#   expectation table closes that hole: every verdict x grade x confidence
#   cell written out literally, never derived by calling route_of (an
#   expectation table computed from the function it tests would assert
#   nothing), completeness proven against the cross product, the
#   distribution pinned (release 1 / spot-check 5 / full-audit 12 /
#   escalate 9), and the whole grid routed as one batch so the summary
#   tally line a dispatch seat schedules audits from is itself pinned to
#   the frozen distribution.  A rubric amendment that re-freezes the route
#   table re-freezes GRID27 in the same round.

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
BATCH_SCHEMA = "rocqwash-prm-route-batch/1"
SEAT_FAILED = "SEAT-FAILED"
ROUTE_VERDICTS = VERDICTS + (SEAT_FAILED,)
ROUTE_ORDER = ("release", "spot-check", "full-audit", "escalate")
SCRUTINY_RANK = {name: rank for rank, name in enumerate(ROUTE_ORDER)}
# p6 route envelope (20261213 derivation round, additive): the caller-carried
# referent fields a route row needs so every non-release hop is directly
# actionable - full-audit/spot-check name the artifact to read (pack_ref),
# escalate pastes a deterministic envelope into the next record, and
# pack_md5 carries the pack summary line's content key (the calibration
# ledger's join key per prm_pack).  All four are caller data: the decision
# path (route_of) never reads them.
REF_FIELDS = ("chain_id", "step_no", "pack_md5", "pack_ref")
# Frozen 27-cell expectation grid (20261213 p3 round): every verdict x
# grade x confidence cell of the judged triple written out with its
# expected route - an expectation table, never derived by calling route_of
# (a table computed from the function it tests would assert nothing).  The
# base vector set asserted 9/27 cells and release, the only no-second-look
# gate, rode on one vector (EXP-20261212-0021 finding 1).  A rubric
# amendment that re-freezes the route table re-freezes this grid in the
# same round.
GRID27 = (
    ("MISMATCH", "G1", "HIGH", "escalate"),
    ("MISMATCH", "G1", "MED", "escalate"),
    ("MISMATCH", "G1", "LOW", "escalate"),
    ("MISMATCH", "G2", "HIGH", "escalate"),
    ("MISMATCH", "G2", "MED", "escalate"),
    ("MISMATCH", "G2", "LOW", "escalate"),
    ("MISMATCH", "G3", "HIGH", "escalate"),
    ("MISMATCH", "G3", "MED", "escalate"),
    ("MISMATCH", "G3", "LOW", "escalate"),
    ("INSUFFICIENT", "G1", "HIGH", "full-audit"),
    ("INSUFFICIENT", "G1", "MED", "full-audit"),
    ("INSUFFICIENT", "G1", "LOW", "full-audit"),
    ("INSUFFICIENT", "G2", "HIGH", "full-audit"),
    ("INSUFFICIENT", "G2", "MED", "full-audit"),
    ("INSUFFICIENT", "G2", "LOW", "full-audit"),
    ("INSUFFICIENT", "G3", "HIGH", "full-audit"),
    ("INSUFFICIENT", "G3", "MED", "full-audit"),
    ("INSUFFICIENT", "G3", "LOW", "full-audit"),
    ("MATCH", "G1", "HIGH", "release"),
    ("MATCH", "G1", "MED", "spot-check"),
    ("MATCH", "G1", "LOW", "spot-check"),
    ("MATCH", "G2", "HIGH", "spot-check"),
    ("MATCH", "G2", "MED", "spot-check"),
    ("MATCH", "G2", "LOW", "spot-check"),
    ("MATCH", "G3", "HIGH", "full-audit"),
    ("MATCH", "G3", "MED", "full-audit"),
    ("MATCH", "G3", "LOW", "full-audit"),
)
GRID27_DIST = {"release": 1, "spot-check": 5, "full-audit": 12, "escalate": 9}


class RouteRed(Exception):
    def __init__(self, messages):
        super().__init__("; ".join(messages))
        self.messages = messages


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


def run(verdict, grade, confidence, out_path, ref=None):
    """Single-form routing; ref is the optional caller-carried envelope.

    The payload gains a "ref" block only when the caller provides at least
    one envelope field - omission keeps the emitted bytes exactly the
    pre-envelope contract.  Key order is insertion-stable (REF_FIELDS
    order); the route decision never reads the envelope.
    """
    payload = {
        "schema": SCHEMA,
        "verdict": verdict,
        "grade": grade,
        "confidence": confidence,
    }
    if ref:
        payload["ref"] = {k: ref[k] for k in REF_FIELDS if k in ref}
    route, basis = route_of(verdict, grade, confidence)
    payload["route"] = route
    payload["basis"] = basis
    _emit(payload, out_path)
    return 0


def _norm_token(raw):
    """Case-insensitive token normalization (strip + upper)."""
    if not isinstance(raw, str):
        return None
    return raw.strip().upper()


def _norm_verdict(raw):
    """Batch verdict normalization: case-insensitive, _ is the - alias."""
    if not isinstance(raw, str):
        return None
    verdict = raw.strip().upper().replace("_", "-")
    return verdict if verdict in ROUTE_VERDICTS else None


def build_batch(records):
    """Validate batch rows and return the batch doc or raise RouteRed.

    Judged rows delegate to the frozen route_of; SEAT-FAILED rows route
    full-audit here (a seat that never reached a judge is a human-reads
    face).  Key order is insertion-stable; identical rows in, identical
    batch bytes out - no timestamps, no wall clock, no state.
    """
    reds = []
    routes = []
    for i, row in enumerate(records):
        if not isinstance(row, dict):
            reds.append("row %d: not a json object" % i)
            continue
        row_id = row.get("id")
        if row_id is not None and (
            not isinstance(row_id, str) or not row_id.strip()
        ):
            reds.append(
                "row %d: id must be a non-empty string: %r" % (i, row_id)
            )
            continue
        row_ref = row.get("ref")
        if row_ref is not None:
            # p6 envelope, batch form: an optional per-row ref object whose
            # keys sit inside REF_FIELDS and whose values are non-empty
            # strings; echoed verbatim (REF_FIELDS key order) so a batch
            # line can name its own pack without positional bookkeeping.
            if not isinstance(row_ref, dict):
                reds.append("row %d: ref must be a json object, got %s"
                            % (i, type(row_ref).__name__))
                continue
            unknown = sorted(str(k) for k in row_ref if k not in REF_FIELDS)
            if unknown:
                reds.append("row %d: ref carries unknown key(s): %s"
                            % (i, ", ".join(unknown)))
                continue
            bad = [k for k in REF_FIELDS
                   if k in row_ref and (
                       not isinstance(row_ref[k], str)
                       or not row_ref[k].strip())]
            if bad:
                reds.append(
                    "row %d: ref.%s must be a non-empty string"
                    % (i, bad[0])
                )
                continue
        if "verdict" not in row:
            reds.append("row %d: verdict missing" % i)
            continue
        verdict = _norm_verdict(row["verdict"])
        if verdict is None:
            reds.append(
                "row %d: verdict not in %s: %r"
                % (i, "|".join(ROUTE_VERDICTS), row["verdict"])
            )
            continue
        if verdict == SEAT_FAILED:
            if row.get("grade") is not None:
                reds.append(
                    "row %d: grade %r stamped on SEAT-FAILED row "
                    "(provenance corruption)" % (i, row["grade"])
                )
                continue
            grade_key = "none"
            confidence = None
            route, basis = (
                "full-audit",
                "seat failed before a judge outcome existed: human reads",
            )
        else:
            if "grade" not in row:
                reds.append("row %d: grade missing" % i)
                continue
            grade_key = _norm_token(row["grade"])
            if grade_key not in GRADES:
                reds.append(
                    "row %d: grade not in %s: %r"
                    % (i, "|".join(GRADES), row["grade"])
                )
                continue
            if "confidence" in row:
                confidence = _norm_token(row["confidence"])
                if confidence not in CONFIDENCES:
                    reds.append(
                        "row %d: confidence not in %s: %r"
                        % (i, "|".join(CONFIDENCES), row["confidence"])
                    )
                    continue
            else:
                confidence = DEFAULT_CONFIDENCE
            route, basis = route_of(verdict, grade_key, confidence)
        payload = {"schema": SCHEMA, "row": i}
        if row_id is not None:
            payload["id"] = row_id
        if row_ref is not None:
            payload["ref"] = {k: row_ref[k] for k in REF_FIELDS if k in row_ref}
        payload["verdict"] = verdict
        payload["grade"] = grade_key
        payload["confidence"] = confidence
        payload["route"] = route
        payload["basis"] = basis
        routes.append(payload)
    if reds:
        raise RouteRed(reds)
    counts = {name: 0 for name in ROUTE_ORDER}
    for payload in routes:
        counts[payload["route"]] += 1
    highest = None
    for payload in routes:
        if highest is None or SCRUTINY_RANK[payload["route"]] > SCRUTINY_RANK[highest]:
            highest = payload["route"]
    summary = {
        "schema": BATCH_SCHEMA,
        "rows": len(records),
        "route_counts": counts,
        "highest_scrutiny": highest,
    }
    return {"schema": BATCH_SCHEMA, "routes": routes, "summary": summary}


def run_rows(rows_path, out_path):
    """Batch form: route every row of a json array file; rc 9 fail loud."""
    try:
        with open(rows_path, "r", encoding="utf-8") as f:
            records = json.load(f)
    except (OSError, ValueError) as exc:
        sys.stderr.write("rows unreadable: %s\n" % exc)
        return 9
    if not isinstance(records, list):
        sys.stderr.write("rows unreadable: top level must be a json array\n")
        return 9
    try:
        doc = build_batch(records)
    except RouteRed as red:
        for m in red.messages:
            sys.stderr.write("ROUTE-RED: " + m + "\n")
        sys.stderr.write("no routes written (fail loud)\n")
        return 9
    for payload in doc["routes"]:
        print(json.dumps(payload, ensure_ascii=False))
    print(json.dumps(doc["summary"], ensure_ascii=False))
    if out_path:
        with open(out_path, "w", encoding="utf-8", newline="\n") as f:
            f.write(json.dumps(doc, ensure_ascii=False))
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

    # Grid group (20261213 p3): the full 27-cell verdict x grade x
    # confidence enumeration against the frozen GRID27 expectation - every
    # cell named once, the cross product proven covered, the distribution
    # pinned, and the whole grid routed as one batch so the summary tally
    # a dispatch seat schedules audits from equals the same distribution.
    cells = set(
        (v, g, c) for v in VERDICTS for g in GRADES for c in CONFIDENCES
    )
    grid_cells = [(v, g, c) for v, g, c, _e in GRID27]
    check(
        "grid27 completeness",
        len(grid_cells) == 27
        and len(set(grid_cells)) == 27
        and set(grid_cells) == cells,
        "%d cells, %d unique" % (len(grid_cells), len(set(grid_cells))),
    )
    dist = {}
    for _v, _g, _c, expected in GRID27:
        dist[expected] = dist.get(expected, 0) + 1
    check(
        "grid27 frozen distribution",
        dist == GRID27_DIST,
        str(sorted(dist.items())),
    )
    for verdict, grade, confidence, expected in GRID27:
        route, _ = route_of(verdict, grade, confidence)
        check(
            "grid27 %s/%s/%s" % (verdict, grade, confidence),
            route == expected,
            "got %s expected %s" % (route, expected),
        )
    doc_grid = build_batch(
        [{"verdict": v, "grade": g, "confidence": c} for v, g, c in grid_cells]
    )
    s_grid = doc_grid["summary"]
    check(
        "grid27 batch tally",
        s_grid["rows"] == 27
        and s_grid["route_counts"] == GRID27_DIST
        and s_grid["highest_scrutiny"] == "escalate",
        json.dumps(s_grid),
    )

    # CLI face: end-to-end one call through run() with out write.
    out = os.path.join(tempfile.mkdtemp(prefix="prm_route_selftest_"), "route.json")
    rc = run("MATCH", "G1", "HIGH", out)
    check("cli rc", rc == 0, "rc=%s" % rc)
    payload = json.load(open(out, encoding="utf-8"))
    check("cli payload", payload["route"] == "release" and payload["schema"] == SCHEMA)

    # Usage face: an unknown verdict is an argparse rc2, never a route.
    try:
        main(["--verdict", "MAYBE", "--grade", "G1"])
        check("usage unknown verdict", False, "no SystemExit")
    except SystemExit as exc:
        check("usage unknown verdict", exc.code == 2, "code=%s" % exc.code)

    # Batch group (20261212): the --rows face, exercised in-process.
    work = tempfile.mkdtemp(prefix="prm_route_selftest_batch_")

    def rows_file(name, rows):
        path = os.path.join(work, name)
        with open(path, "w", encoding="utf-8", newline="\n") as f:
            json.dump(rows, f, ensure_ascii=False)
        return path

    # B1 happy batch: five rows spanning all four routes, ids echoed, the
    # MED default bites row 1, counts and highest_scrutiny exact, --out doc
    # holds the same routes plus the summary.
    rows_b1 = [
        {"id": "s1", "verdict": "MATCH", "grade": "G1", "confidence": "HIGH"},
        {"id": "s2", "verdict": "MATCH", "grade": "G1"},
        {"id": "s3", "verdict": "MATCH", "grade": "G2", "confidence": "HIGH"},
        {"id": "s4", "verdict": "MISMATCH", "grade": "G1", "confidence": "LOW"},
        {"id": "s5", "verdict": "INSUFFICIENT", "grade": "G3"},
    ]
    out_b1 = os.path.join(work, "batch1.json")
    rc_b1 = run_rows(rows_file("rows1.json", rows_b1), out_b1)
    check("B1 rc", rc_b1 == 0, "rc=%s" % rc_b1)
    doc_b1 = json.load(open(out_b1, encoding="utf-8"))
    got_b1 = [p["route"] for p in doc_b1["routes"]]
    check(
        "B1 per-row routes",
        got_b1 == ["release", "spot-check", "spot-check", "escalate", "full-audit"],
        str(got_b1),
    )
    check(
        "B1 ids echoed in order",
        [p.get("id") for p in doc_b1["routes"]] == ["s1", "s2", "s3", "s4", "s5"],
        str([p.get("id") for p in doc_b1["routes"]]),
    )
    check(
        "B1 med default bites",
        doc_b1["routes"][1]["confidence"] == "MED",
        str(doc_b1["routes"][1]["confidence"]),
    )
    s_b1 = doc_b1["summary"]
    check(
        "B1 summary counts",
        s_b1["schema"] == BATCH_SCHEMA
        and s_b1["rows"] == 5
        and s_b1["route_counts"]
        == {"release": 1, "spot-check": 2, "full-audit": 1, "escalate": 1}
        and s_b1["highest_scrutiny"] == "escalate",
        json.dumps(s_b1),
    )
    check(
        "B1 counts key order fixed",
        list(s_b1["route_counts"]) == list(ROUTE_ORDER),
        str(list(s_b1["route_counts"])),
    )

    # B2 normalization + SEAT-FAILED: lowercase tokens normalize, the
    # seat_failed alias routes full-audit, a stamped grade on a
    # SEAT-FAILED row is red, and a rerun is byte-identical.
    rows_b2 = [
        {"verdict": "match", "grade": "g1", "confidence": "high"},
        {"verdict": "Seat_Failed"},
        {"verdict": "SEAT-FAILED", "grade": None},
        {"verdict": "mismatch", "grade": "g2"},
    ]
    out_b2 = os.path.join(work, "batch2.json")
    rc_b2 = run_rows(rows_file("rows2.json", rows_b2), out_b2)
    check("B2 rc", rc_b2 == 0, "rc=%s" % rc_b2)
    doc_b2 = json.load(open(out_b2, encoding="utf-8"))
    check(
        "B2 normalized tokens",
        [p["verdict"] for p in doc_b2["routes"]] == ["MATCH", "SEAT-FAILED", "SEAT-FAILED", "MISMATCH"]
        and doc_b2["routes"][0]["grade"] == "G1"
        and doc_b2["routes"][0]["confidence"] == "HIGH"
        and [p["route"] for p in doc_b2["routes"]] == ["release", "full-audit", "full-audit", "escalate"],
        json.dumps(doc_b2["routes"]),
    )
    check(
        "B2 seat-failed confidence null",
        doc_b2["routes"][1]["confidence"] is None,
        str(doc_b2["routes"][1]["confidence"]),
    )
    check(
        "B2 summary counts",
        doc_b2["summary"]["route_counts"] == {"release": 1, "spot-check": 0, "full-audit": 2, "escalate": 1}
        and doc_b2["summary"]["highest_scrutiny"] == "escalate",
        json.dumps(doc_b2["summary"]),
    )
    # B2c seat-failed lifts scrutiny: a batch that would otherwise be all
    # release can never summarize as release once a seat failure rides in.
    rows_b2c = [
        {"verdict": "match", "grade": "g1", "confidence": "high"},
        {"verdict": "seat_failed"},
    ]
    out_b2c = os.path.join(work, "batch2c.json")
    rc_b2c = run_rows(rows_file("rows2c.json", rows_b2c), out_b2c)
    check("B2c rc", rc_b2c == 0, "rc=%s" % rc_b2c)
    doc_b2c = json.load(open(out_b2c, encoding="utf-8"))
    check(
        "B2c seat-failed lifts scrutiny",
        doc_b2c["summary"]["highest_scrutiny"] == "full-audit"
        and doc_b2c["summary"]["route_counts"] == {"release": 1, "spot-check": 0, "full-audit": 1, "escalate": 0},
        json.dumps(doc_b2c["summary"]),
    )
    out_b2b = os.path.join(work, "batch2b.json")
    run_rows(rows_file("rows2b.json", rows_b2), out_b2b)
    check("B2 deterministic", open(out_b2, "rb").read() == open(out_b2b, "rb").read())

    # B3 red rows: every malformed shape is rc9, named by row, and no out.
    red_cases = [
        ("B3a unknown verdict", [{"verdict": "MAYBE", "grade": "G1"}]),
        ("B3b missing verdict", [{"grade": "G1"}]),
        ("B3c missing grade", [{"verdict": "MATCH"}]),
        ("B3d grade on seat-failed", [{"verdict": "SEAT-FAILED", "grade": "G1"}]),
        ("B3e bad confidence", [{"verdict": "MATCH", "grade": "G1", "confidence": "maybe"}]),
        ("B3f bad id", [{"verdict": "MATCH", "grade": "G1", "id": 7}]),
        ("B3g non-object row", [5]),
    ]
    for name, rows in red_cases:
        path = os.path.join(work, name.split()[0].lower() + ".json")
        with open(path, "w", encoding="utf-8", newline="\n") as f:
            json.dump(rows, f)
        out = path + ".out"
        rc = run_rows(path, out)
        check(name + " rc9", rc == 9, "rc=%s" % rc)
        check(name + " no out", not os.path.isfile(out))
    top_path = os.path.join(work, "top.json")
    with open(top_path, "w", encoding="utf-8") as f:
        f.write('{"verdict": "MATCH"}')  # top level object, not array
    out_top = top_path + ".out"
    rc_top = run_rows(top_path, out_top)
    check("B3h non-array top rc9", rc_top == 9, "rc=%s" % rc_top)
    check("B3h no out", not os.path.isfile(out_top))

    # B4 empty batch: data, not error - rc0, counts all zero,
    # highest_scrutiny null.
    out_b4 = os.path.join(work, "batch4.json")
    rc_b4 = run_rows(rows_file("rows4.json", []), out_b4)
    check("B4 rc", rc_b4 == 0, "rc=%s" % rc_b4)
    doc_b4 = json.load(open(out_b4, encoding="utf-8"))
    check(
        "B4 empty summary",
        doc_b4["routes"] == []
        and doc_b4["summary"]["rows"] == 0
        and doc_b4["summary"]["highest_scrutiny"] is None
        and set(doc_b4["summary"]["route_counts"].values()) == {0},
        json.dumps(doc_b4["summary"]),
    )

    # B5 usage conflicts: --rows with any single-form axis is argparse rc2.
    rows_b5 = rows_file("rows5.json", [{"verdict": "MATCH", "grade": "G1"}])
    for argv in (
        ["--rows", rows_b5, "--verdict", "MATCH"],
        ["--rows", rows_b5, "--grade", "G1"],
        ["--rows", rows_b5, "--confidence", "HIGH"],
    ):
        try:
            main(argv)
            check("B5 usage %s" % argv[3], False, "no SystemExit")
        except SystemExit as exc:
            check("B5 usage %s" % argv[3], exc.code == 2, "code=%s" % exc.code)

    # S group (20261213 p6): the route envelope, single and batch form.
    ref_s = {
        "chain_id": "cw-16",
        "step_no": "7",
        "pack_md5": "3f8a1a66222497959dbe5f2075c3c341",
        "pack_ref": "packs/step7.pack.json",
    }

    # S1 single-form stamp: the ref block lands verbatim in REF_FIELDS key
    # order, and the route decision is untouched by the envelope.
    out_s1a = os.path.join(work, "s1_ref.json")
    out_s1b = os.path.join(work, "s1_bare.json")
    check("S1 rc ref", run("MISMATCH", "G1", "HIGH", out_s1a, ref=ref_s) == 0)
    check("S1 rc bare", run("MISMATCH", "G1", "HIGH", out_s1b) == 0)
    p_ref = json.load(open(out_s1a, encoding="utf-8"))
    p_bare = json.load(open(out_s1b, encoding="utf-8"))
    check(
        "S1 ref block exact",
        p_ref.get("ref") == ref_s and list(p_ref["ref"]) == list(REF_FIELDS),
        json.dumps(p_ref.get("ref"), sort_keys=True),
    )
    check(
        "S1 route invariance",
        (p_ref["route"], p_ref["basis"]) == (p_bare["route"], p_bare["basis"])
        and p_bare["route"] == "escalate",
        json.dumps(p_ref),
    )
    check(
        "S2 omission byte-compat",
        "ref" not in p_bare
        and set(p_bare) == {"schema", "verdict", "grade", "confidence", "route", "basis"},
        json.dumps(sorted(p_bare)),
    )

    # S3 determinism: the same envelope fields, identical out bytes.
    out_s3 = os.path.join(work, "s3_again.json")
    run("MISMATCH", "G1", "HIGH", out_s3, ref=ref_s)
    check("S3 deterministic", open(out_s1a, "rb").read() == open(out_s3, "rb").read())

    # S4 partial envelope: provided fields only; a partial ref is honest
    # caller data, the block still lands in REF_FIELDS order.
    out_s4 = os.path.join(work, "s4_partial.json")
    check("S4 rc", run("INSUFFICIENT", "G3", "LOW", out_s4,
                       ref={"pack_ref": "packs/step9.pack.json"}) == 0)
    p_s4 = json.load(open(out_s4, encoding="utf-8"))
    check(
        "S4 partial ref",
        p_s4["ref"] == {"pack_ref": "packs/step9.pack.json"}
        and p_s4["route"] == "full-audit",
        json.dumps(p_s4),
    )

    # S5 blank flag: a provided-but-blank envelope field is argparse rc2.
    try:
        main(["--verdict", "MATCH", "--grade", "G1", "--chain-id", "  "])
        check("S5 blank rc2", False, "no SystemExit")
    except SystemExit as exc:
        check("S5 blank rc2", exc.code == 2, "code=%s" % exc.code)

    # S6 batch per-row ref: echoed in REF_FIELDS order next to id, summary
    # counts untouched; malformed ref shapes red by row with no out written.
    rows_s6 = [
        {"id": "s1", "verdict": "MATCH", "grade": "G1", "confidence": "HIGH",
         "ref": ref_s},
        {"verdict": "MISMATCH", "grade": "G2", "ref": {"pack_ref": "p9.json"}},
    ]
    out_s6 = os.path.join(work, "s6_batch.json")
    rc_s6 = run_rows(rows_file("rows_s6.json", rows_s6), out_s6)
    check("S6 rc", rc_s6 == 0, "rc=%s" % rc_s6)
    doc_s6 = json.load(open(out_s6, encoding="utf-8"))
    check(
        "S6 ref echoed",
        doc_s6["routes"][0].get("ref") == ref_s
        and doc_s6["routes"][1].get("ref") == {"pack_ref": "p9.json"},
        json.dumps(doc_s6["routes"]),
    )
    check(
        "S6 summary untouched",
        doc_s6["summary"]["route_counts"]
        == {"release": 1, "spot-check": 0, "full-audit": 0, "escalate": 1},
        json.dumps(doc_s6["summary"]),
    )
    for name, rows in (
        ("S6a ref scalar", [{"verdict": "MATCH", "grade": "G1", "ref": 5}]),
        ("S6b ref unknown key", [{"verdict": "MATCH", "grade": "G1", "ref": {"junk": "x"}}]),
        ("S6c ref blank value", [{"verdict": "MATCH", "grade": "G1", "ref": {"chain_id": " "}}]),
        ("S6d ref numeric value", [{"verdict": "MATCH", "grade": "G1", "ref": {"step_no": 7}}]),
    ):
        path_s6 = os.path.join(work, name.split()[0].lower() + "x.json")
        out_s6x = path_s6 + ".out"
        rc_s6x = run_rows(rows_file(os.path.basename(path_s6), rows), out_s6x)
        check(name + " rc9", rc_s6x == 9, "rc=%s" % rc_s6x)
        check(name + " no out", not os.path.isfile(out_s6x))
    out_s6b = os.path.join(work, "s6_batch_again.json")
    run_rows(rows_file("rows_s6b.json", rows_s6), out_s6b)
    check("S6 deterministic", open(out_s6, "rb").read() == open(out_s6b, "rb").read())

    print("prm_route selftest:", "PASS" if ok else "RED")
    return 0 if ok else 1


def main(argv=None):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    parser = argparse.ArgumentParser(description="PRM routing face (deterministic)")
    parser.add_argument("--verdict", choices=VERDICTS, help="judge verdict")
    parser.add_argument("--grade", choices=GRADES, help="judge grade")
    parser.add_argument("--confidence", choices=CONFIDENCES, default=None, help="judge confidence (default MED)")
    parser.add_argument("--out", help="additionally write the route json to this path")
    parser.add_argument("--chain-id", default="", help="envelope: chain id stamped into the route row ref block (caller data, never read by the decision)")
    parser.add_argument("--step-no", default="", help="envelope: chain step number stamped into the route row ref block")
    parser.add_argument("--pack-md5", default="", help="envelope: the pack md5 content key (prm_pack summary line) stamped into the route row ref block")
    parser.add_argument("--pack-ref", default="", help="envelope: emitted pack path stamped into the route row ref block (what a full-audit or spot-check hop reads)")
    parser.add_argument("--rows", help="batch form: route every row of this json array file ({verdict, grade, confidence?, id?, ref?}) and append one route-count summary line")
    parser.add_argument("--selftest", action="store_true", help="walk the frozen decision table and exit")
    args = parser.parse_args(argv)
    if args.selftest:
        return _selftest()
    if args.rows:
        if args.verdict or args.grade or args.confidence:
            parser.error("--rows is mutually exclusive with --verdict/--grade/--confidence")
        return run_rows(args.rows, args.out)
    if not args.verdict or not args.grade:
        parser.error("--verdict and --grade are required unless --selftest")
    ref = {}
    for field, value in zip(REF_FIELDS, (args.chain_id, args.step_no,
                                         args.pack_md5, args.pack_ref)):
        if value == "":
            continue
        if not value.strip():
            parser.error("--%s must be a non-empty string when provided"
                         % field.replace("_", "-"))
        ref[field] = value
    return run(args.verdict, args.grade,
               args.confidence or DEFAULT_CONFIDENCE, args.out, ref=ref or None)


if __name__ == "__main__":
    sys.exit(main())
