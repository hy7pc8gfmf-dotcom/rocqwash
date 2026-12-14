#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""diff_bridge.py - frozen-vector differential bridge (coq P0 backoff wave,
seat p0-S3; F-1 ruling: Coq domain Q, Python floats read as exact decimals).

Purpose.  Capture the Python frozen vectors of tools/_http_backoff.py (run
  its --selftest, import the three pure functions, evaluate every vector
  input), read the Coq-side Compute capture from the CI leg, compare
  vector by vector: exact decimal, byte for byte after canonicalization,
  zero float comparison (Decimal(repr(f)) -> fractions.Fraction; checks
  are canonical-string equality).
Interface.  CLI only.  --selftest runs seven offline legs (registry-vs-
  capture, tool selftest, canonicalization units, golden positive control,
  corrupted-line negative control, missing-file honesty, interface faces).
  Default run prints the bridge-mode label line (proof-4 mode annotation)
  then exactly one JSON line {"vectors": N, "matched": M, "mismatches":
  [{id, py, coq, reason}]}.  Capture file: coq_compute_output.txt beside
  this script (p0-e CI artifact name; --coq-file overrides).  Line grammar
  "<id> = <face>"; faces: Q decimal "num[/|%]den", ";"-joined Q list,
  true|false|none|error; "#" comments.  An empty capture is the named red
  coq_capture_empty; a raw coqc stdout dump (native "= <face> : <type>"
  lines only) is the named red raw_compute_dump_detected pending the CI
  emitting the id-labeled grammar.
Dependencies.  Python 3 standard library only; tools/_http_backoff.py via
  importlib; zero network, zero wall clock in the comparator.
Evidence.  Frozen registry = 39 vectors sourced literally from
  tools/_http_backoff.py:93-113 (36 canonical) plus the F-1 whitelist
  family nan/inf/-0 (nan/inf divergences, Coq face none; -0 agrees at 0).
Exit-codes.  --selftest: 0 all legs green / 2 leg failure (fail loud).
  Default: 0 zero mismatches / 1 mismatches (red is data) / 2 fail-loud
  structural stop (capture drift, unreadable existing file).
"""
import argparse
import importlib.util
import json
import math
import os
import re
import subprocess
import sys
from decimal import Decimal
from fractions import Fraction

PROG = "diff_bridge"

REPO_ROOT = os.path.dirname(os.path.dirname(
    os.path.dirname(os.path.abspath(__file__))))
PY_TOOL_DEFAULT = os.path.join(REPO_ROOT, "tools", "_http_backoff.py")
COQ_FILE_DEFAULT = os.path.join(
    os.path.dirname(os.path.abspath(__file__)), "coq_compute_output.txt")

Q_DECIMAL_RE = re.compile(r"(-?)(\d+)(?:[/%](\d+))?\Z")
NATIVE_RESULT_RE = re.compile(r"\A\s*=\s*.+?\s*:")

# Proof-4 mode annotation (schedule leg 10: the output line carries an
# explicit mode label; the verdict is contract-level evidence, never a
# theorem).  The word face "bridge-mode" is the p0-e CI gate anchor.
BRIDGE_MODE_LABEL = ("bridge-mode: differential-frozen-vector-comparison "
                     "(contract-level evidence, not a theorem)")


class FailLoud(Exception):
    """Structural stop: the frozen-vector premise or the input state broke."""


class MalformedFace(Exception):
    """A Coq-side face text outside the documented grammar."""


# F-1 whitelist rows: the true divergence face and the representational-only
# face of the float grammar family (SHARED s0; schedule P0-S3 acceptance).
WHITELIST = {
    "wl-nan": {
        "coq_registered": "none",
        "status": "divergence-registered",
        "note": "float nan has no Q-domain face; F-1 whitelist row",
    },
    "wl-inf": {
        "coq_registered": "none",
        "status": "divergence-registered",
        "note": "float inf has no Q-domain face; F-1 whitelist row",
    },
    "wl-negzero": {
        "coq_registered": "0",
        "status": "representational-only",
        "note": "-0.0 sign bit differs, exact-decimal faces agree at 0",
    },
}

# Frozen vector registry: (id, function, args, kwargs, expected python face).
# Faces are canonical exact-decimal strings; sources are literally
# tools/_http_backoff.py:93-113 (the --selftest body of record).
VECTORS = (
    ("bd-n3-base2", "backoff_delays", (3,), {}, "2;4;8"),
    ("bd-n0", "backoff_delays", (0,), {}, ""),
    ("bd-n1", "backoff_delays", (1,), {}, "2"),
    ("bd-n2-base1", "backoff_delays", (2,), {"base": 1.0}, "1;2"),
    ("bd-neg1", "backoff_delays", (-1,), {}, "error"),
    ("bd-str3", "backoff_delays", ("3",), {}, "error"),
    ("bd-float15", "backoff_delays", (1.5,), {}, "error"),
    ("bd-none", "backoff_delays", (None,), {}, "error"),
    ("bd-true", "backoff_delays", (True,), {}, "error"),
    ("irs-403", "is_retry_status", (403,), {}, "true"),
    ("irs-429", "is_retry_status", (429,), {}, "true"),
    ("irs-500", "is_retry_status", (500,), {}, "true"),
    ("irs-502", "is_retry_status", (502,), {}, "true"),
    ("irs-503", "is_retry_status", (503,), {}, "true"),
    ("irs-504", "is_retry_status", (504,), {}, "true"),
    ("irs-599", "is_retry_status", (599,), {}, "true"),
    ("irs-200", "is_retry_status", (200,), {}, "false"),
    ("irs-201", "is_retry_status", (201,), {}, "false"),
    ("irs-301", "is_retry_status", (301,), {}, "false"),
    ("irs-400", "is_retry_status", (400,), {}, "false"),
    ("irs-401", "is_retry_status", (401,), {}, "false"),
    ("irs-404", "is_retry_status", (404,), {}, "false"),
    ("irs-409", "is_retry_status", (409,), {}, "false"),
    ("irs-422", "is_retry_status", (422,), {}, "false"),
    ("irs-499", "is_retry_status", (499,), {}, "false"),
    ("irs-600", "is_retry_status", (600,), {}, "false"),
    ("irs-none", "is_retry_status", (None,), {}, "false"),
    ("irs-str503", "is_retry_status", ("503",), {}, "false"),
    ("pra-60", "parse_retry_after", ("60",), {}, "60"),
    ("pra-pad15", "parse_retry_after", (" 15 ",), {}, "15"),
    ("pra-0", "parse_retry_after", ("0",), {}, "0"),
    ("pra-none", "parse_retry_after", (None,), {}, "none"),
    ("pra-empty", "parse_retry_after", ("",), {}, "none"),
    ("pra-negative", "parse_retry_after", ("-5",), {}, "none"),
    ("pra-nonnumeric", "parse_retry_after", ("abc",), {}, "none"),
    ("pra-httpdate", "parse_retry_after",
     ("Wed, 21 Oct 2026 07:28:00 GMT",), {}, "none"),
    ("wl-nan", "parse_retry_after", ("nan",), {}, "nan"),
    ("wl-inf", "parse_retry_after", ("inf",), {}, "inf"),
    ("wl-negzero", "parse_retry_after", ("-0",), {}, "0"),
)

EXPECTED_FACE_BY_ID = dict((vector[0], vector[4]) for vector in VECTORS)


def canonical_fraction(value):
    """Exact rational -> canonical decimal string (num, num/den, zero=0)."""
    if value == 0:
        return "0"
    if value.denominator == 1:
        return str(value.numerator)
    return "%d/%d" % (value.numerator, value.denominator)


def canonical_q(text):
    """Q-decimal face "[-]num[/|%]den" -> canonical string (exact, no float)."""
    match = Q_DECIMAL_RE.match(text.strip())
    if match is None:
        raise MalformedFace(text)
    sign, num, den = match.groups()
    denominator = int(den) if den is not None else 1
    if denominator == 0:
        raise MalformedFace(text)
    value = Fraction(int(num), denominator)
    if sign == "-":
        value = -value
    return canonical_fraction(value)


def canonical_coq_face(text):
    """Coq face text -> canonical string; off-grammar text raises."""
    stripped = text.strip()
    if stripped in ("none", "true", "false", "error"):
        return stripped
    if stripped == "":
        return ""
    return ";".join(canonical_q(part) for part in stripped.split(";"))


def canonical_float(value):
    """Float -> exact-decimal face (F-1 reading; never compared as float)."""
    if math.isnan(value):
        return "nan"
    if math.isinf(value):
        return "-inf" if value < 0 else "inf"
    return canonical_fraction(Fraction(Decimal(repr(value))))


def canonical_value(value):
    """Captured Python value -> canonical face string."""
    if isinstance(value, bool):
        return "true" if value else "false"
    if value is None:
        return "none"
    if isinstance(value, float):
        return canonical_float(value)
    if isinstance(value, int):
        return canonical_fraction(Fraction(value))
    if isinstance(value, list):
        return ";".join(canonical_value(item) for item in value)
    raise FailLoud("unsupported captured type: %r" % (value,))


def load_py_tool(path):
    """Import tools/_http_backoff.py from its file path (flat tools dir)."""
    spec = importlib.util.spec_from_file_location(
        "_http_backoff_under_bridge", path)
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


def capture_faces(module):
    """Evaluate every vector input through the imported pure functions."""
    captured = {}
    for vector_id, func_name, args, kwargs, _expected in VECTORS:
        func = getattr(module, func_name)
        try:
            value = func(*args, **kwargs)
        except ValueError:
            captured[vector_id] = "error"
        else:
            captured[vector_id] = canonical_value(value)
    return captured


def check_capture(module):
    """Fail loud if the live capture drifted from the frozen registry."""
    captured = capture_faces(module)
    for vector_id, _func, _args, _kwargs, expected in VECTORS:
        if captured[vector_id] != expected:
            raise FailLoud("frozen-vector capture drift on %s: "
                           "registry=%r captured=%r"
                           % (vector_id, expected, captured[vector_id]))
    return captured


def run_tool_selftest(py_tool_path):
    """Run the sibling tool's --selftest and require its PASS line."""
    proc = subprocess.run(
        [sys.executable, py_tool_path, "--selftest"],
        capture_output=True, text=True, timeout=120)
    if proc.returncode != 0 or "PASS" not in proc.stdout:
        raise FailLoud("tool selftest not green: rc=%d stdout=%r stderr=%r"
                       % (proc.returncode, proc.stdout, proc.stderr))
    return proc.stdout.strip()


def parse_coq_text(text):
    """Parse Compute output text -> (faces, anomalies).

    faces[id] is the canonical face, or None when the face text is outside
    the grammar (red is data; it becomes a malformed_face row downstream).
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

    Equal inputs give an equal verdict (no wall clock, no randomness, no
    float comparison: every check is canonical-string equality).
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
    """Six offline legs; any failure raises FailLoud (no verdict emitted)."""
    # Leg 1: frozen registry vs live capture, face for face.
    module = load_py_tool(py_tool_path)
    check_capture(module)
    # Leg 2: the sibling tool's own --selftest must be green.
    run_tool_selftest(py_tool_path)
    # Leg 3: canonicalization units (exact decimal, zero float compare).
    if canonical_q("2%1") != "2" or canonical_q("2/1") != "2" \
            or canonical_q("60") != "60" or canonical_q("0") != "0":
        raise FailLoud("canonical_q denominator/integer leg failed")
    if canonical_q("-0") != "0" or canonical_q("-5/3") != "-5/3":
        raise FailLoud("canonical_q sign leg failed")
    if canonical_coq_face("2;4;8") != "2;4;8" \
            or canonical_coq_face(" none ") != "none":
        raise FailLoud("canonical_coq_face list/keyword leg failed")
    try:
        canonical_q("nan")
        raise FailLoud("canonical_q accepted an off-grammar face")
    except MalformedFace:
        pass
    if canonical_value([2.0, 4.0, 8.0]) != "2;4;8" \
            or canonical_value(60.0) != "60" or canonical_value(-0.0) != "0":
        raise FailLoud("canonical_value exact-decimal leg failed")
    if canonical_value(True) != "true" or canonical_value(None) != "none" \
            or canonical_value([]) != "":
        raise FailLoud("canonical_value bool/none/empty leg failed")
    # Leg 4: positive control - the golden output must match all 39.
    faces, anomalies = parse_coq_text(golden_coq_text())
    verdict = compare(faces, anomalies, True)
    if anomalies or verdict["matched"] != len(VECTORS) \
            or verdict["mismatches"]:
        raise FailLoud("golden positive control failed: %r" % (verdict,))
    # Leg 5: negative control - the comparator must bite a corrupted line.
    golden = golden_coq_text()
    corrupted = golden.replace("bd-n3-base2 = 2;4;8", "bd-n3-base2 = 3;4;8")
    if corrupted == golden:
        raise FailLoud("negative-control fixture did not mutate")
    faces, anomalies = parse_coq_text(corrupted)
    verdict = compare(faces, anomalies, True)
    expected_row = [{"id": "bd-n3-base2", "py": "2;4;8", "coq": "3;4;8",
                     "reason": "face_divergent"}]
    if verdict["matched"] != len(VECTORS) - 1 \
            or verdict["mismatches"] != expected_row:
        raise FailLoud("negative control did not bite: %r" % (verdict,))
    # Leg 6: missing-file honesty - single-line JSON, matched zero, every
    # row carries reason coq_file_absent.
    verdict = compare({}, [], False)
    line = verdict_line(verdict)
    if verdict["matched"] != 0 or verdict["vectors"] != len(VECTORS) \
            or len(verdict["mismatches"]) != len(VECTORS) \
            or set(row["reason"] for row in verdict["mismatches"]) != \
            set(("coq_file_absent",)):
        raise FailLoud("missing-file verdict shape wrong: %r" % (verdict,))
    if "\n" in line or json.loads(line) != verdict:
        raise FailLoud("verdict is not single-line JSON: %r" % (line,))
    # Leg 7: interface faces - mode label word face, empty-capture naming,
    # raw-dump naming.
    if not BRIDGE_MODE_LABEL.startswith("bridge-mode"):
        raise FailLoud("bridge-mode label word face missing")
    faces, anomalies = classify_capture_text("")
    if faces or anomalies != [{"id": "<capture>", "py": None, "coq": None,
                               "reason": "coq_capture_empty"}]:
        raise FailLoud("empty-capture naming failed: %r" % (anomalies,))
    faces, anomalies = classify_capture_text(
        "     = 2%1 : Q\n     = Some 60%1 : option Q\n")
    if faces or len(anomalies) != 1 \
            or anomalies[0]["reason"] != "raw_compute_dump_detected":
        raise FailLoud("native-dump naming failed: %r" % (anomalies,))
    print("DIFF-BRIDGE-SELFTEST PASS: %d frozen vectors capture "
          "registry-clean / tool selftest green / canonicalization units "
          "exact / golden positive control %d/%d / corrupted-line negative "
          "control bites / missing-file verdict honest single-line JSON / "
          "interface faces named" % (len(VECTORS), len(VECTORS),
                                     len(VECTORS)))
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
        description="Frozen-vector differential bridge (coq P0 backoff wave)")
    parser.add_argument("--selftest", action="store_true",
                        help="run the six offline verification legs")
    parser.add_argument("--coq-file", default=COQ_FILE_DEFAULT,
                        help="Coq Compute capture file "
                             "(default coq_compute_output.txt beside this "
                             "script)")
    parser.add_argument("--py-tool", default=PY_TOOL_DEFAULT,
                        help="sibling python tool path "
                             "(default tools/_http_backoff.py)")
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
