#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""diff_bridge.py - frozen-vector differential bridge for the route_score
lane (RW-UPG5-20261223 wave, item N-6, seat impl5-diffbridge; KEEP7
route_score lane gap GAP-[RWUPG3]-[1] cured by this cast).

Purpose.  Capture the Python frozen vectors of tools/prm_route.py (import
  the pure routing faces, evaluate every vector input), read the Coq-side
  Compute capture from the CI leg, compare vector by vector: exact
  canonical-string equality on the route-token grammar, zero float, zero
  wall clock.  The registry targets the two constraints closest to the
  implementation behavior named by the item acceptance - (1) the route
  envelope: the decision path (route_of) never reads the caller-carried
  ref fields (REF_FIELDS :266, :259-265), single form and batch restamp
  alike; (2) highest_scrutiny: the batch severity ceiling fold
  (:493-496) and the arbitrate_routes loop (:523-541) agree with the
  kernel arbitration (strict greater-than keeps the earliest row, empty
  batch to null) - plus the 27-cell GRID27 column (:275-303) and the
  SEAT-FAILED floor (:442-454).
Interface.  CLI only.  --selftest runs seven offline legs (registry-vs-
  capture with the three transcription pins, tool selftest,
  canonicalization units, golden positive control = agreement class,
  corrupted-line negative control = disagreement class, missing-file
  honesty = implementation-absent class, interface faces).  Default run
  prints the bridge-mode label line (proof-4 mode annotation) then
  exactly one JSON line {"vectors": N, "matched": M, "mismatches":
  [{id, py, coq, reason}]}.  Capture file: coq_compute_output.txt beside
  this script (the coq-verify Proof 2b artifact name; --coq-file
  overrides).  Line grammar "<id> = <face>"; faces: route tokens
  release|spot-check|full-audit|escalate, governing pairs
  "<row>;<route>" (0-based row index), the null face none, true|false
  not used on this lane; "#" comments; an empty face text is off-grammar
  (malformed_face row, never an empty match).  An empty capture is the
  named red coq_capture_empty; a raw coqc stdout dump is the named red
  raw_compute_dump_detected.
Dependencies.  Python 3 standard library only; tools/prm_route.py via
  importlib; zero network, zero wall clock in the comparator.
Kernel anchor families (all read-only; this lane never edits a .v
  content): route_arb_theorems.v section 7 differential anchors
  (arb_route_of frozen table, arb_anchor_grid27 column, arb_batch_ar
  mixed batch, arbitrate_fold_trap_control tie pair, arb_anchor_empty,
  arb_anchor_env_route stamped/bare pair, arb_anchor_env_governing
  restamp witness, governing_pair :476-480, restamped :428-429) and
  route_score_seat_failed.v route_decide4 (SV_SEAT_FAILED pins
  Full_audit, the None arm of to_route_verdict; T_F2 seat-failed floor).
Evidence.  Frozen registry = 35 vectors: 27 GRID27 cells (transcribed
  from tools/prm_route.py:275-303 and re-pinned against the frozen tuple
  at every run, the route_diff_bridge.py:253-263 pin shape) + 3 envelope
  witnesses + 5 scrutiny witnesses.  The orphan standalone harness
  verified/route/route_diff_bridge.py (GRID27 probe compiled by the
  pinned binary, pipe-joined cell grammar) is superseded by this
  module's grid family - the per-cell chk lemmas run inside the
  coq-verify kernel battery (Proof 2b), a strictly stronger gate than
  the orphan's standalone probe - and stays byte-untouched per the lane
  write-set boundary (verified/route/ is read-only for this seat); its
  distribution pin face (GRID27_DIST :304) is carried here as the
  frozen distribution pin.
Exit-codes.  --selftest: 0 all legs green / 2 leg failure (fail loud).
  Default: 0 zero mismatches / 1 mismatches (red is data) / 2 fail-loud
  structural stop (capture drift, unreadable existing file).
"""
import argparse
import contextlib
import importlib.util
import io
import json
import os
import re
import subprocess
import sys

PROG = "route_score_diff_bridge"

REPO_ROOT = os.path.dirname(os.path.dirname(
    os.path.dirname(os.path.abspath(__file__))))
PY_TOOL_DEFAULT = os.path.join(REPO_ROOT, "tools", "prm_route.py")
COQ_FILE_DEFAULT = os.path.join(
    os.path.dirname(os.path.abspath(__file__)), "coq_compute_output.txt")

# Proof-4 mode annotation (the output line carries an explicit mode
# label; the verdict is contract-level evidence, never a theorem).  The
# word face "bridge-mode" is the coq-verify CI gate anchor.
BRIDGE_MODE_LABEL = ("bridge-mode: differential-frozen-vector-comparison "
                     "(contract-level evidence, not a theorem)")


class FailLoud(Exception):
    """Structural stop: the frozen-vector premise or the input state broke."""


class MalformedFace(Exception):
    """A Coq-side face text outside the documented grammar."""


# Route-face grammar: route tokens, governing pairs "<row>;<route>", the
# null face none.  Case-sensitive (the tool's own route tokens are
# lowercase); already canonical at the source - unlike the backoff lane's
# Q-decimal grammar there is no denominator/integer normalization, the
# comparator is identity-after-strip on this grammar.
ROUTE_FACE_RE = re.compile(
    r"\A(?:none|release|spot-check|full-audit|escalate"
    r"|(?:0|[1-9][0-9]*);(?:release|spot-check|full-audit|escalate))\Z")

# No divergence is registered on this lane: every constraint the registry
# names has a kernel face that agrees with the Python face (the SEAT-FAILED
# floor is kernel-pinned Full_audit by route_decide4, the judged/seat-failed
# gap being modeled honestly on the route_decide4 None arm).  The dict shape
# stays for interface parity with the backoff bridge (verified/backoff/
# diff_bridge.py WHITELIST) and for any future divergence row.
WHITELIST = {}

# Envelope witnesses (kernel literals, mirrored exactly in the CI chk
# terms): the stamped single-form envelope mirrors the arb_anchor_env_route
# mk_env row; the restamp ref mirrors arb_anchor_env_governing's
# mk_env (Some "x") None None None.
ENV_STAMPED_A = {
    "chain_id": "cw-16",
    "step_no": "7",
    "pack_md5": "3f8a1a66222497959dbe5f2075c3c341",
    "pack_ref": "packs/step7.pack.json",
}
RESTAMP_REF = {"chain_id": "x"}

# Batch witnesses.  BATCH_AR mirrors arb_batch_ar (route_arb_theorems.v
# :620-623): MATCH G1 HIGH -> release, INSUFFICIENT G3 MED -> full-audit,
# MISMATCH G2 LOW -> escalate; the governing pair is row 2 at escalate.
# BATCH_CLIMB pins severity-beats-head (row 0 release rank 0, row 1
# full-audit rank 2).  BATCH_TIE mirrors the arbitrate_fold_trap_control
# pair (arb_row_esc_a/arb_row_esc_b): two escalate rows, the strict
# greater-than fold keeps the earliest row; row 1 carries the stamped
# envelope of arb_row_esc_b to witness that a per-row stamp does not
# shift the governing index.
BATCH_AR = (
    {"id": "row-0", "verdict": "MATCH", "grade": "G1", "confidence": "HIGH"},
    {"id": "row-1", "verdict": "INSUFFICIENT", "grade": "G3",
     "confidence": "MED"},
    {"id": "row-2", "verdict": "MISMATCH", "grade": "G2", "confidence": "LOW"},
)
BATCH_CLIMB = (
    {"id": "climb-a", "verdict": "MATCH", "grade": "G1",
     "confidence": "HIGH"},
    {"id": "climb-b", "verdict": "MATCH", "grade": "G3", "confidence": "HIGH"},
)
BATCH_TIE = (
    {"id": "esc-a", "verdict": "MISMATCH", "grade": "G1",
     "confidence": "HIGH"},
    {"id": "esc-b", "verdict": "MISMATCH", "grade": "G3", "confidence": "LOW",
     "ref": {"chain_id": "chain-x", "step_no": "1", "pack_md5": "md5-y",
             "pack_ref": "packs/z.pack.json"}},
)

# Frozen vector registry: (id, evaluator, args, kwargs, expected python
# face).  Sources are literally tools/prm_route.py GRID27 :275-303 (27
# rows, tuple order) plus the envelope and scrutiny witness rows.  Faces
# are canonical route-grammar strings; the expectation is an
# expectation table re-pinned against the frozen tuples at every run -
# never derived by calling the functions it tests.
VECTORS = (
    ("rs-grid-mismatch-g1-high", "route_of", ("MISMATCH", "G1", "HIGH"), {},
     "escalate"),
    ("rs-grid-mismatch-g1-med", "route_of", ("MISMATCH", "G1", "MED"), {},
     "escalate"),
    ("rs-grid-mismatch-g1-low", "route_of", ("MISMATCH", "G1", "LOW"), {},
     "escalate"),
    ("rs-grid-mismatch-g2-high", "route_of", ("MISMATCH", "G2", "HIGH"), {},
     "escalate"),
    ("rs-grid-mismatch-g2-med", "route_of", ("MISMATCH", "G2", "MED"), {},
     "escalate"),
    ("rs-grid-mismatch-g2-low", "route_of", ("MISMATCH", "G2", "LOW"), {},
     "escalate"),
    ("rs-grid-mismatch-g3-high", "route_of", ("MISMATCH", "G3", "HIGH"), {},
     "escalate"),
    ("rs-grid-mismatch-g3-med", "route_of", ("MISMATCH", "G3", "MED"), {},
     "escalate"),
    ("rs-grid-mismatch-g3-low", "route_of", ("MISMATCH", "G3", "LOW"), {},
     "escalate"),
    ("rs-grid-insufficient-g1-high", "route_of",
     ("INSUFFICIENT", "G1", "HIGH"), {}, "full-audit"),
    ("rs-grid-insufficient-g1-med", "route_of",
     ("INSUFFICIENT", "G1", "MED"), {}, "full-audit"),
    ("rs-grid-insufficient-g1-low", "route_of",
     ("INSUFFICIENT", "G1", "LOW"), {}, "full-audit"),
    ("rs-grid-insufficient-g2-high", "route_of",
     ("INSUFFICIENT", "G2", "HIGH"), {}, "full-audit"),
    ("rs-grid-insufficient-g2-med", "route_of",
     ("INSUFFICIENT", "G2", "MED"), {}, "full-audit"),
    ("rs-grid-insufficient-g2-low", "route_of",
     ("INSUFFICIENT", "G2", "LOW"), {}, "full-audit"),
    ("rs-grid-insufficient-g3-high", "route_of",
     ("INSUFFICIENT", "G3", "HIGH"), {}, "full-audit"),
    ("rs-grid-insufficient-g3-med", "route_of",
     ("INSUFFICIENT", "G3", "MED"), {}, "full-audit"),
    ("rs-grid-insufficient-g3-low", "route_of",
     ("INSUFFICIENT", "G3", "LOW"), {}, "full-audit"),
    ("rs-grid-match-g1-high", "route_of", ("MATCH", "G1", "HIGH"), {},
     "release"),
    ("rs-grid-match-g1-med", "route_of", ("MATCH", "G1", "MED"), {},
     "spot-check"),
    ("rs-grid-match-g1-low", "route_of", ("MATCH", "G1", "LOW"), {},
     "spot-check"),
    ("rs-grid-match-g2-high", "route_of", ("MATCH", "G2", "HIGH"), {},
     "spot-check"),
    ("rs-grid-match-g2-med", "route_of", ("MATCH", "G2", "MED"), {},
     "spot-check"),
    ("rs-grid-match-g2-low", "route_of", ("MATCH", "G2", "LOW"), {},
     "spot-check"),
    ("rs-grid-match-g3-high", "route_of", ("MATCH", "G3", "HIGH"), {},
     "full-audit"),
    ("rs-grid-match-g3-med", "route_of", ("MATCH", "G3", "MED"), {},
     "full-audit"),
    ("rs-grid-match-g3-low", "route_of", ("MATCH", "G3", "LOW"), {},
     "full-audit"),
    ("rs-env-stamped", "run_ref",
     ("MISMATCH", "G1", "HIGH", ENV_STAMPED_A), {}, "escalate"),
    ("rs-env-bare", "run_bare", ("MISMATCH", "G1", "HIGH"), {}, "escalate"),
    ("rs-env-restamp", "batch_restamp", (), {}, "2;escalate"),
    ("rs-scrutiny-mixed", "batch_arbitrate", (BATCH_AR,), {}, "2;escalate"),
    ("rs-scrutiny-climb", "batch_arbitrate", (BATCH_CLIMB,), {},
     "1;full-audit"),
    ("rs-scrutiny-tie", "batch_arbitrate", (BATCH_TIE,), {}, "0;escalate"),
    ("rs-scrutiny-empty", "batch_empty", (), {}, "none"),
    ("rs-seatfailed", "batch_seat_failed", (), {}, "full-audit"),
)

EXPECTED_FACE_BY_ID = dict((vector[0], vector[4]) for vector in VECTORS)

# Frozen expectation faces for the three transcription pins (sources:
# tools/prm_route.py GRID27_DIST :304 and ROUTE_ORDER/SCRUTINY_RANK
# :257-258; route_prelude.v scrutiny_rank :403-408 - Release 0,
# Spot_check 1, Full_audit 2, Escalate 3).  Never derived from the live
# values; the pins compare these literals against the tool's frozen
# tables at every run and fail loud on the first divergence.
GRID27_DIST_EXPECTED = {"release": 1, "spot-check": 5, "full-audit": 12,
                        "escalate": 9}
SCRUTINY_RANK_EXPECTED = {"release": 0, "spot-check": 1, "full-audit": 2,
                          "escalate": 3}


def canonical_coq_face(text):
    """Coq face text -> canonical string; off-grammar text raises."""
    stripped = text.strip()
    if not ROUTE_FACE_RE.match(stripped):
        raise MalformedFace(text)
    return stripped


def load_py_tool(path):
    """Import tools/prm_route.py from its file path (flat tools dir)."""
    spec = importlib.util.spec_from_file_location(
        "prm_route_under_bridge", path)
    if spec is None or spec.loader is None:
        raise FailLoud("cannot load python tool module: %s" % (path,))
    module = importlib.util.module_from_spec(spec)
    try:
        sys.dont_write_bytecode = True  # no __pycache__ byproduct beside the tool
        spec.loader.exec_module(module)
    except OSError as exc:
        raise FailLoud("python tool module unreadable: %s (%s)"
                       % (path, exc))
    return module


def _single_json_line(text, what):
    """Parse exactly one non-empty stdout line as a JSON object."""
    lines = [line for line in text.splitlines() if line.strip()]
    if len(lines) != 1:
        raise FailLoud("%s capture expected one payload line, got %d"
                       % (what, len(lines)))
    try:
        payload = json.loads(lines[0])
    except ValueError as exc:
        raise FailLoud("%s capture payload unparsable: %s (%s)"
                       % (what, lines[0], exc))
    if not isinstance(payload, dict):
        raise FailLoud("%s capture payload is not a json object" % (what,))
    return payload


def _build_batch_or_red(module, records):
    """build_batch wrapper: a RouteRed during capture is structural."""
    try:
        return module.build_batch(list(records), arbitrate=True)
    except module.RouteRed as exc:
        raise FailLoud("batch witness rejected by the tool: %s" % (exc,))


def _governing_route(doc, governing_row):
    """Route token of the governing row inside a batch doc."""
    if governing_row is None:
        return None
    for payload in doc["routes"]:
        if payload["row"] == governing_row:
            return payload["route"]
    raise FailLoud("governing row %r absent from the routed rows"
                   % (governing_row,))


def eval_route_of(module, args, _kwargs):
    """Grid evaluator: the pure six-branch mapping, judged triple in."""
    route, _basis = module.route_of(*args)
    return route


def eval_run_ref(module, args, _kwargs):
    """Stamped-envelope evaluator: the single-form emit path with ref.

    The route decision must not read the envelope; the emitted ref block
    must be the verbatim REF_FIELDS-ordered echo.  Both faces are
    preconditions of the measurement (a broken echo is capture drift,
    fail loud), while the route itself goes to the comparator.
    """
    verdict, grade, confidence, ref = args
    buffer = io.StringIO()
    with contextlib.redirect_stdout(buffer):
        module.run(verdict, grade, confidence, None, ref=ref)
    payload = _single_json_line(buffer.getvalue(), "run_ref")
    expected_ref = dict((k, ref[k]) for k in module.REF_FIELDS if k in ref)
    if payload.get("ref") != expected_ref:
        raise FailLoud("envelope echo drifted: %r vs %r"
                       % (payload.get("ref"), expected_ref))
    return payload["route"]


def eval_run_bare(module, args, _kwargs):
    """Bare-envelope evaluator: the ref-absent single-form emit path."""
    verdict, grade, confidence = args
    buffer = io.StringIO()
    with contextlib.redirect_stdout(buffer):
        module.run(verdict, grade, confidence, None)
    payload = _single_json_line(buffer.getvalue(), "run_bare")
    if "ref" in payload:
        raise FailLoud("bare run emitted a ref block (pre-envelope "
                       "contract broke): %r" % (payload["ref"],))
    return payload["route"]


def eval_batch_arbitrate(module, args, _kwargs):
    """Scrutiny evaluator: governing pair + severity-ceiling drift guard."""
    doc = _build_batch_or_red(module, args[0])
    summary = doc["summary"]
    governing_row = summary["governing_row"]
    route = _governing_route(doc, governing_row)
    if summary["highest_scrutiny"] != route:
        raise FailLoud("severity ceiling drifted from the governing route: "
                       "%r vs %r" % (summary["highest_scrutiny"], route))
    return "%d;%s" % (governing_row, route)


def eval_batch_restamp(module, _args, _kwargs):
    """Restamp evaluator: stamped and bare batches govern identically."""
    stamped = [dict(row, ref=RESTAMP_REF) for row in BATCH_AR]
    doc_stamped = _build_batch_or_red(module, stamped)
    doc_bare = _build_batch_or_red(module, BATCH_AR)
    pair_stamped = (doc_stamped["summary"]["governing_row"],
                    _governing_route(doc_stamped,
                                     doc_stamped["summary"]["governing_row"]))
    pair_bare = (doc_bare["summary"]["governing_row"],
                 _governing_route(doc_bare,
                                  doc_bare["summary"]["governing_row"]))
    if pair_stamped != pair_bare:
        raise FailLoud("batch restamp invariance broke: stamped %r vs bare "
                       "%r" % (pair_stamped, pair_bare))
    return "%d;%s" % pair_stamped


def eval_batch_empty(module, _args, _kwargs):
    """Empty-batch evaluator: every severity face answers null."""
    doc = _build_batch_or_red(module, [])
    summary = doc["summary"]
    if summary["governing_row"] is not None \
            or summary["highest_scrutiny"] is not None \
            or module.arbitrate_routes([]) is not None:
        raise FailLoud("empty-batch faces drifted from the null contract: "
                       "governing=%r highest=%r arbitrate=%r"
                       % (summary["governing_row"],
                          summary["highest_scrutiny"],
                          module.arbitrate_routes([])))
    return "none"


def eval_batch_seat_failed(module, _args, _kwargs):
    """SEAT-FAILED floor evaluator: the human-reads attention face."""
    doc = _build_batch_or_red(
        module, ({"id": "seat-1", "verdict": module.SEAT_FAILED},))
    row = doc["routes"][0]
    if row["route"] != "full-audit" or row["grade"] != "none":
        raise FailLoud("seat-failed floor drifted: %r" % (row,))
    if doc["summary"]["highest_scrutiny"] != "full-audit":
        raise FailLoud("seat-failed severity face drifted: %r"
                       % (doc["summary"]["highest_scrutiny"],))
    return row["route"]


EVALUATORS = {
    "route_of": eval_route_of,
    "run_ref": eval_run_ref,
    "run_bare": eval_run_bare,
    "batch_arbitrate": eval_batch_arbitrate,
    "batch_restamp": eval_batch_restamp,
    "batch_empty": eval_batch_empty,
    "batch_seat_failed": eval_batch_seat_failed,
}


def capture_faces(module):
    """Evaluate every vector input through the imported pure faces."""
    captured = {}
    for vector_id, func_name, args, kwargs, _expected in VECTORS:
        evaluator = EVALUATORS.get(func_name)
        if evaluator is None:
            raise FailLoud("no evaluator registered for %r (vector %s)"
                           % (func_name, vector_id))
        captured[vector_id] = evaluator(module, args, kwargs)
    return captured


def _pin_grid27(module):
    """Transcription pin: the registry grid column equals the frozen
    tuple (row order included) - the route_diff_bridge.py:253-263 pin
    shape; never assumed, caught mechanically."""
    frozen = [tuple(row) for row in module.GRID27]
    registry = [(vector[2][0], vector[2][1], vector[2][2], vector[4])
                for vector in VECTORS if vector[1] == "route_of"]
    if frozen != registry:
        first = next((i for i, (a, b) in enumerate(zip(frozen, registry))
                      if a != b), "length %d vs %d" % (len(frozen),
                                                       len(registry)))
        raise FailLoud("GRID27 transcription pin failed (first divergence "
                       "index %s)" % (first,))


def _pin_distribution(module):
    """Distribution pin: the registry grid distribution equals the frozen
    GRID27_DIST face, two-sided (registry self-consistency and the tool's
    frozen table)."""
    dist = {}
    for vector in VECTORS:
        if vector[1] == "route_of":
            dist[vector[4]] = dist.get(vector[4], 0) + 1
    if dist != GRID27_DIST_EXPECTED:
        raise FailLoud("registry grid distribution %s != frozen %s"
                       % (sorted(dist.items()),
                          sorted(GRID27_DIST_EXPECTED.items())))
    if dict(module.GRID27_DIST) != GRID27_DIST_EXPECTED:
        raise FailLoud("tool GRID27_DIST drifted from the frozen face: %s"
                       % (sorted(module.GRID27_DIST.items()),))


def _pin_scrutiny_rank(module):
    """Severity-ladder pin: the tool's SCRUTINY_RANK equals the frozen
    face (route_prelude.v scrutiny_rank :403-408)."""
    if dict(module.SCRUTINY_RANK) != SCRUTINY_RANK_EXPECTED:
        raise FailLoud("tool SCRUTINY_RANK drifted from the frozen face: %s"
                       % (sorted(module.SCRUTINY_RANK.items()),))


def check_capture(module):
    """Fail loud if the live capture drifted from the frozen registry."""
    captured = capture_faces(module)
    for vector_id, _func, _args, _kwargs, expected in VECTORS:
        if captured[vector_id] != expected:
            raise FailLoud("frozen-vector capture drift on %s: "
                           "registry=%r captured=%r"
                           % (vector_id, expected, captured[vector_id]))
    _pin_grid27(module)
    _pin_distribution(module)
    _pin_scrutiny_rank(module)
    return captured


def run_tool_selftest(py_tool_path):
    """Run the sibling tool's --selftest and require its PASS line."""
    proc = subprocess.run(
        [sys.executable, "-I", "-B", py_tool_path, "--selftest"],
        capture_output=True, text=True, timeout=120)
    if proc.returncode != 0 or "PASS" not in proc.stdout:
        raise FailLoud("tool selftest not green: rc=%d stdout=%r stderr=%r"
                       % (proc.returncode, proc.stdout, proc.stderr))
    return proc.stdout.strip()


def parse_coq_text(text):
    """Parse Compute output text -> (faces, anomalies).

    faces[id] is the canonical face, or None when the face text is
    outside the grammar (red is data; it becomes a malformed_face row
    downstream).
    """
    faces, anomalies = {}, []
    for lineno, raw in enumerate(text.splitlines(), 1):
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        if "=" not in line:
            anomalies.append({"id": "<line %d>" % lineno, "py": None,
                              "coq": line, "reason": "malformed_line"})
            continue
        vector_id, face_text = line.split("=", 1)
        vector_id = vector_id.strip()
        if not vector_id:
            anomalies.append({"id": "<line %d>" % lineno, "py": None,
                              "coq": line, "reason": "malformed_line"})
            continue
        if vector_id in faces:
            anomalies.append({"id": vector_id, "py": None, "coq": face_text,
                              "reason": "duplicate_id"})
            continue
        try:
            faces[vector_id] = canonical_coq_face(face_text)
        except MalformedFace:
            faces[vector_id] = None
    return faces, anomalies


NATIVE_RESULT_RE = re.compile(r"\A\s*=\s*.+?\s*:")


def classify_capture_text(text):
    """Capture text -> (faces, anomalies); names the empty-artifact and
    raw-dump red faces precisely (both are data, never silent)."""
    if not text.strip():
        return {}, [{"id": "<capture>", "py": None, "coq": None,
                     "reason": "coq_capture_empty"}]
    faces, anomalies = parse_coq_text(text)
    content = [line.strip() for line in text.splitlines()
               if line.strip() and not line.strip().startswith("#")]
    if not faces and content and all(
            NATIVE_RESULT_RE.match(line) for line in content):
        anomalies = [{"id": "<capture>", "py": None, "coq": content[0],
                      "reason": "raw_compute_dump_detected"}]
    return faces, anomalies


def load_coq_faces(path):
    """Read the Coq capture file -> (faces, anomalies, present)."""
    if not os.path.exists(path):
        return {}, [], False
    try:
        with open(path, "r", encoding="utf-8") as handle:
            text = handle.read()
    except OSError as exc:
        raise FailLoud("existing coq output file unreadable: %s (%s)"
                       % (path, exc))
    faces, anomalies = classify_capture_text(text)
    return faces, anomalies, True


def compare(faces, anomalies, coq_file_present):
    """Pure comparator: registry faces vs Coq faces -> verdict dict.

    Equal inputs give an equal verdict (no wall clock, no randomness,
    no float comparison: every check is canonical-string equality on
    the route grammar).
    """
    mismatches = list(anomalies)
    matched = 0
    for vector_id, _func, _args, _kwargs, expected_py in VECTORS:
        if vector_id not in faces:
            reason = ("coq_file_absent" if not coq_file_present
                      else "coq_id_missing")
            mismatches.append({"id": vector_id, "py": expected_py,
                               "coq": None, "reason": reason})
            continue
        coq_face = faces[vector_id]
        if coq_face is None:
            mismatches.append({"id": vector_id, "py": expected_py,
                               "coq": None, "reason": "malformed_face"})
        elif vector_id in WHITELIST:
            expected_coq = WHITELIST[vector_id]["coq_registered"]
            if coq_face == expected_coq:
                matched += 1
            else:
                mismatches.append({"id": vector_id, "py": expected_py,
                                   "coq": coq_face,
                                   "reason": "whitelist_face_divergent"})
        elif coq_face == expected_py:
            matched += 1
        else:
            mismatches.append({"id": vector_id, "py": expected_py,
                               "coq": coq_face, "reason": "face_divergent"})
    extra_ids = set(faces)
    for vector in VECTORS:
        extra_ids.discard(vector[0])
    for extra_id in sorted(extra_ids):
        mismatches.append({"id": extra_id, "py": None, "coq": faces[extra_id],
                           "reason": "unknown_coq_id"})
    return {"vectors": len(VECTORS), "matched": matched,
            "mismatches": mismatches}


def verdict_line(verdict):
    """Single-line JSON with the fixed key order (vectors, matched,
    mismatches)."""
    return json.dumps({"vectors": verdict["vectors"],
                       "matched": verdict["matched"],
                       "mismatches": verdict["mismatches"]},
                      separators=(",", ":"))


def golden_coq_text():
    """Registered golden output (selftest positive-control fixture)."""
    lines = ["# golden coq_compute.out fixture (selftest positive control)"]
    for vector_id, _func, _args, _kwargs, _expected in VECTORS:
        if vector_id in WHITELIST:
            face = WHITELIST[vector_id]["coq_registered"]
        else:
            face = EXPECTED_FACE_BY_ID[vector_id]
        lines.append("%s = %s" % (vector_id, face))
    return "\n".join(lines) + "\n"


def selftest(py_tool_path):
    """Seven offline legs; any failure raises FailLoud (no verdict)."""
    # Leg 1: frozen registry vs live capture, face for face, plus the
    # three transcription pins (GRID27, distribution, severity ladder).
    module = load_py_tool(py_tool_path)
    check_capture(module)
    # Leg 2: the sibling tool's own --selftest must be green.
    run_tool_selftest(py_tool_path)
    # Leg 3: canonicalization units (route grammar, zero float compare).
    if canonical_coq_face("escalate") != "escalate" \
            or canonical_coq_face(" full-audit ") != "full-audit" \
            or canonical_coq_face("2;escalate") != "2;escalate" \
            or canonical_coq_face("0;release") != "0;release" \
            or canonical_coq_face("12;spot-check") != "12;spot-check" \
            or canonical_coq_face("none") != "none":
        raise FailLoud("canonical_coq_face accept leg failed")
    for off_grammar in ("SPOT-CHECK", "release;escalate", "0", "", "2;",
                        "-1;escalate", "nan", "Escalate"):
        try:
            canonical_coq_face(off_grammar)
            raise FailLoud("canonical_coq_face accepted an off-grammar "
                           "face: %r" % (off_grammar,))
        except MalformedFace:
            pass
    if len(VECTORS) != 35:
        raise FailLoud("registry size drifted: %d != 35" % (len(VECTORS),))
    # Leg 4 (agreement class): the golden output must match all 35.
    faces, anomalies = parse_coq_text(golden_coq_text())
    verdict = compare(faces, anomalies, True)
    if anomalies or verdict["matched"] != len(VECTORS) \
            or verdict["mismatches"]:
        raise FailLoud("golden positive control failed: %r" % (verdict,))
    # Leg 5 (disagreement class): the comparator must bite a corrupted
    # line - one flipped route token is exactly one face_divergent row.
    golden = golden_coq_text()
    corrupted = golden.replace("rs-grid-mismatch-g1-high = escalate",
                               "rs-grid-mismatch-g1-high = full-audit")
    if corrupted == golden:
        raise FailLoud("negative-control fixture did not mutate")
    faces, anomalies = parse_coq_text(corrupted)
    verdict = compare(faces, anomalies, True)
    expected_row = [{"id": "rs-grid-mismatch-g1-high", "py": "escalate",
                     "coq": "full-audit", "reason": "face_divergent"}]
    if verdict["matched"] != len(VECTORS) - 1 \
            or verdict["mismatches"] != expected_row:
        raise FailLoud("negative control did not bite: %r" % (verdict,))
    # Leg 6 (implementation-absent class): missing-file honesty -
    # single-line JSON, matched zero, every row coq_file_absent.
    verdict = compare({}, [], False)
    line = verdict_line(verdict)
    if verdict["matched"] != 0 or verdict["vectors"] != len(VECTORS) \
            or len(verdict["mismatches"]) != len(VECTORS) \
            or set(row["reason"] for row in verdict["mismatches"]) != \
            set(("coq_file_absent",)):
        raise FailLoud("missing-file verdict shape wrong: %r" % (verdict,))
    if "\n" in line or json.loads(line) != verdict:
        raise FailLoud("verdict is not single-line JSON: %r" % (line,))
    # Leg 7: interface faces - mode label word face, empty-capture
    # naming, raw-dump naming.
    if not BRIDGE_MODE_LABEL.startswith("bridge-mode"):
        raise FailLoud("bridge-mode label word face missing")
    faces, anomalies = classify_capture_text("")
    if faces or anomalies != [{"id": "<capture>", "py": None, "coq": None,
                               "reason": "coq_capture_empty"}]:
        raise FailLoud("empty-capture naming failed: %r" % (anomalies,))
    faces, anomalies = classify_capture_text("     = Escalate : route\n")
    if faces or len(anomalies) != 1 \
            or anomalies[0]["reason"] != "raw_compute_dump_detected":
        raise FailLoud("native-dump naming failed: %r" % (anomalies,))
    print("ROUTE-SCORE-DIFF-BRIDGE-SELFTEST PASS: %d frozen vectors "
          "capture registry-clean (GRID27 transcription pin + distribution "
          "pin + severity-ladder pin green) / tool selftest green / "
          "canonicalization units exact / agreement: golden positive "
          "control %d/%d / disagreement: corrupted-line negative control "
          "bites RED / implementation-absent: missing-file verdict honest "
          "single-line JSON (coq_file_absent x%d) / interface faces named"
          % (len(VECTORS), len(VECTORS), len(VECTORS), len(VECTORS)))
    return 0


def run_bridge(args):
    """Default run: capture, read, compare, emit the single-line verdict."""
    module = load_py_tool(args.py_tool)
    check_capture(module)
    faces, anomalies, present = load_coq_faces(args.coq_file)
    verdict = compare(faces, anomalies, present)
    sys.stdout.write(BRIDGE_MODE_LABEL + "\n")
    sys.stdout.write(verdict_line(verdict) + "\n")
    return 0 if not verdict["mismatches"] else 1


def main(argv=None):
    parser = argparse.ArgumentParser(
        prog=PROG,
        description="Frozen-vector differential bridge (RW-UPG5-20261223 "
                    "N-6, route_score lane)")
    parser.add_argument("--selftest", action="store_true",
                        help="run the seven offline verification legs")
    parser.add_argument("--coq-file", default=COQ_FILE_DEFAULT,
                        help="Coq Compute capture file "
                             "(default coq_compute_output.txt beside this "
                             "script)")
    parser.add_argument("--py-tool", default=PY_TOOL_DEFAULT,
                        help="sibling python tool path "
                             "(default tools/prm_route.py)")
    args = parser.parse_args(argv)
    try:
        if args.selftest:
            return selftest(args.py_tool)
        return run_bridge(args)
    except FailLoud as exc:
        sys.stderr.write("FAIL-LOUD: %s\n" % (exc,))
        return 2


if __name__ == "__main__":
    sys.exit(main())
