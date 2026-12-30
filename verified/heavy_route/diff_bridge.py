#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""diff_bridge.py - full-enumeration differential bridge for the
heavy_route family (RW-UPG8-20261225 wave, seat impl8-route; ancestor
shape verified/route_score/diff_bridge.py, INPUT 3.2.3 protocol).

Purpose.  The Python decision mirror of the heavy_route Coq family
(heavy_obs.v + heavy_joint.v) lives INSIDE this file.  The bridge reads
the Coq-side Compute capture (64 chunked prints of id|bits|prov|token
rows, one chunk per 1024 rows, rows newline-joined inside each chunk
with a literal backslash-n escape in the capture), rebuilds the
canonical row lines, and compares every row against the mirror over the
full feature space: 2^14 bit vectors x 4 provenance states = 65536
rows.  Zero float, zero wall clock, zero network; comparison is
canonical-string equality on the row grammar.
Line grammar of a decoded row: "<id>|<14 bits 0/1>|<prov>|<token>" with
id the 0-based decimal row index (bit vector varies slowest, true
before false at every position; provenance varies fastest in the order
MeasuredClean, MeasuredQueued, Estimated, Missing) and token the
decision-token face pinned with heavy_joint.v: R_RefuseUsage ->
RefuseUsage, R_RefuseN0 -> RefuseN0, R_ExtractFilterA ->
ExtractFilterA, R_PrintPrune -> PrintBlockPrune, R_GreenFreeze ->
GreenFreezeReadOnly, R_AgentRecast -> AgentRecast, R_AlgoSwitch ->
AlgorithmSwitch, R_NoCutNoSplit -> NoCutpointNoSplit, R_DualFaceLocal
-> DualFaceLocal, R_LetShareBridge -> LetShareBridge, R_DetourLayer ->
DetourLayer, R_Leafify -> LeafifySplit, R_NormalGate -> NormalGate.
Fail-loud rules (ancestor diff_bridge.py:33-35 shapes): an empty
capture is the named red coq_capture_empty; a capture whose content
never decodes to rows is the named red raw_compute_dump_detected; a
decoded row outside the grammar is a malformed_face row (red is data,
never silent).
Interface.  CLI only.  --selftest runs ten offline legs (enumeration
size and id uniqueness, feature-order pin, token-map pin, theorem spot
vectors, canonicalization units, golden positive control, corrupted
negative control, empty-capture naming, raw-dump naming, malformed-row
naming).  Default run prints the bridge-mode label line then exactly
one JSON line {"vectors": 65536, "matched": M, "mismatches": [...]}
(mismatches capped at the first 10 rows).  Capture file:
coq_compute_output.txt beside this script; --coq-file overrides.
Exit-codes.  --selftest: 0 all legs green / 2 leg failure (fail loud).
  Default: 0 zero mismatches / 1 mismatches (red is data) / 2 fail-loud
  structural stop.
Dependencies.  Python 3 standard library only.  Zero network, zero
wall clock in the comparator, integer arithmetic only.
"""
import argparse
import itertools
import json
import os
import re
import sys

PROG = "heavy_route_diff_bridge"

ROWS_EXPECTED = 65536
CHUNKS = 64
CHUNK_ROWS = 1024
COQ_FILE_DEFAULT = os.path.join(
    os.path.dirname(os.path.abspath(__file__)), "coq_compute_output.txt")

BRIDGE_MODE_LABEL = ("bridge-mode: differential-full-enumeration-comparison "
                     "(contract-level evidence, not a theorem)")

# Feature-bit order pinned with heavy_joint.v features14 / row bits.
FEATURE_ORDER = (
    "is_print_boom", "n0_ok", "explosion", "leaf_green", "owner_auth",
    "algo_dominant", "algo_switch_ok", "no_cutpoint", "five_dim_red",
    "heavy_confirm", "wall_ge2", "boundary_valid", "map_recompute",
    "recast_in_chain_ge1")

# Provenance states in enumeration order (heavy_obs.v all_provs).
PROV_ORDER = ("MeasuredClean", "MeasuredQueued", "Estimated", "Missing")

# Decision-token map pinned with heavy_joint.v tok_of_route.
TOKEN_MAP = {
    "R_RefuseUsage": "RefuseUsage",
    "R_RefuseN0": "RefuseN0",
    "R_ExtractFilterA": "ExtractFilterA",
    "R_PrintPrune": "PrintBlockPrune",
    "R_GreenFreeze": "GreenFreezeReadOnly",
    "R_AgentRecast": "AgentRecast",
    "R_AlgoSwitch": "AlgorithmSwitch",
    "R_NoCutNoSplit": "NoCutpointNoSplit",
    "R_DualFaceLocal": "DualFaceLocal",
    "R_LetShareBridge": "LetShareBridge",
    "R_DetourLayer": "DetourLayer",
    "R_Leafify": "LeafifySplit",
    "R_NormalGate": "NormalGate",
}


class FailLoud(Exception):
    """Structural stop: the capture premise or the input state broke."""


# The Python mirror of heavy_joint.v top_gate / joint_route_v2 (B0-B7
# order; the fourteen feature bits only - provenance never consumes,
# ruling R1 of design/upgrade-ledger8.json).
def mirror_route(bits, boundary_valid_bit):
    """bits: tuple of 14 bools in FEATURE_ORDER order (without the
    boundary bit, which arrives separately per the wrapper law)."""
    (is_print_boom, n0_ok, explosion, leaf_green, owner_auth,
     algo_dominant, algo_switch_ok, no_cutpoint, five_dim_red,
     heavy_confirm, wall_ge2, _boundary, map_recompute,
     recast_in_chain_ge1) = bits
    if not boundary_valid_bit:
        return TOKEN_MAP["R_RefuseUsage"]
    if not n0_ok:
        return TOKEN_MAP["R_RefuseN0"]
    if explosion:
        return (TOKEN_MAP["R_PrintPrune"] if is_print_boom
                else TOKEN_MAP["R_ExtractFilterA"])
    if leaf_green and not owner_auth:
        return TOKEN_MAP["R_GreenFreeze"]
    if leaf_green and owner_auth and not recast_in_chain_ge1:
        return TOKEN_MAP["R_AgentRecast"]
    if algo_dominant and algo_switch_ok:
        return TOKEN_MAP["R_AlgoSwitch"]
    if no_cutpoint:
        return TOKEN_MAP["R_NoCutNoSplit"]
    if five_dim_red:
        return TOKEN_MAP["R_DualFaceLocal"]
    if map_recompute:
        return TOKEN_MAP["R_LetShareBridge"]
    if heavy_confirm:
        return (TOKEN_MAP["R_DetourLayer"] if wall_ge2
                else TOKEN_MAP["R_Leafify"])
    return TOKEN_MAP["R_NormalGate"]


def bits_vector(bit_index):
    """Bit vector number bit_index (0..16383) in enumeration order.
    all_bits_of_length splits true-first at the OUTERMOST position, so
    position 0 is the inverted most-significant index bit and position
    13 the inverted least-significant one."""
    bits = []
    for pos in range(14):
        shift = 13 - pos
        bits.append(1 if ((bit_index >> shift) & 1) == 0 else 0)
    return tuple(bits)


def mirror_rows():
    """The full mirror enumeration: id -> canonical row string
    (id|bits|prov|token), 65536 rows, id = 4*bit_index + prov_index."""
    rows = {}
    for bit_index in range(1 << 14):
        bits = bits_vector(bit_index)
        bits_text = "".join(str(b) for b in bits)
        boundary_bit = bits[FEATURE_ORDER.index("boundary_valid")]
        for prov_index, prov in enumerate(PROV_ORDER):
            row_id = 4 * bit_index + prov_index
            token = mirror_route(bits, boundary_bit)
            rows[row_id] = "%d|%s|%s|%s" % (row_id, bits_text, prov, token)
    return rows


ROW_RE = re.compile(
    r"\A(\d+)\|([01]{14})\|(%s)\|(%s)\Z"
    % ("|".join(PROV_ORDER), "|".join(TOKEN_MAP[k] for k in sorted(TOKEN_MAP))))

NATIVE_RESULT_RE = re.compile(r"\A\s*= .+")


def decode_coq_string(text):
    """Decode a Coq-displayed string literal body: \\n \\r \\t \\\" \\\\
    escapes; any other backslash sequence stays literal (fail loud on
    unknown escapes is not needed - the row grammar rejects garbage)."""
    out = []
    i = 0
    while i < len(text):
        ch = text[i]
        if ch == "\\" and i + 1 < len(text):
            nxt = text[i + 1]
            mapped = {"n": "\n", "r": "\r", "t": "\t", '"': '"', "\\": "\\"}
            if nxt in mapped:
                out.append(mapped[nxt])
                i += 2
                continue
        out.append(ch)
        i += 1
    return "".join(out)


def parse_capture(text):
    """Capture text -> (rows by id, anomalies).  Skips #-comment lines
    and blank lines; decodes the native string-result lines; every
    decoded line must be a full row grammar match (else malformed_face
    red row)."""
    rows = {}
    anomalies = []
    content_lines = []
    for lineno, raw in enumerate(text.splitlines(), 1):
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        content_lines.append(line)
        m = re.match(r'\A= "(.*)"\Z', line)
        if not m:
            continue
        decoded = decode_coq_string(m.group(1))
        for piece in decoded.split("\n"):
            piece = piece.strip()
            if not piece:
                continue
            rm = ROW_RE.match(piece)
            if not rm:
                anomalies.append({"id": "<decode>", "py": None,
                                  "coq": piece[:80],
                                  "reason": "malformed_face"})
                continue
            row_id = int(rm.group(1))
            if row_id in rows:
                anomalies.append({"id": str(row_id), "py": None,
                                  "coq": piece[:80],
                                  "reason": "duplicate_id"})
                continue
            rows[row_id] = piece
    return rows, anomalies, content_lines


def classify_capture_text(text):
    """Capture text -> (rows, anomalies); names the empty-capture and
    raw-dump red faces precisely (both are data, never silent)."""
    if not text.strip():
        return {}, [{"id": "<capture>", "py": None, "coq": None,
                     "reason": "coq_capture_empty"}], []
    rows, anomalies, content = parse_capture(text)
    if not rows and content and all(
            NATIVE_RESULT_RE.match(line) for line in content):
        anomalies = [{"id": "<capture>", "py": None,
                      "coq": content[0][:80],
                      "reason": "raw_compute_dump_detected"}]
    return rows, anomalies, content


def load_capture(path):
    """Read the Coq capture file -> (rows, anomalies, present)."""
    if not os.path.exists(path):
        return {}, [], False
    try:
        with open(path, "r", encoding="utf-8") as handle:
            text = handle.read()
    except OSError as exc:
        raise FailLoud("existing coq output file unreadable: %s (%s)"
                       % (path, exc))
    rows, anomalies, _content = classify_capture_text(text)
    return rows, anomalies, True


def compare(rows, anomalies, capture_present):
    """Pure comparator: mirror rows vs Coq rows -> verdict dict.  Equal
    inputs give an equal verdict (no wall clock, no randomness, no
    float comparison)."""
    mirror = mirror_rows()
    mismatches = list(anomalies)
    matched = 0
    for row_id in range(ROWS_EXPECTED):
        expected = mirror[row_id]
        if row_id not in rows:
            reason = ("coq_file_absent" if not capture_present
                      else "coq_id_missing")
            mismatches.append({"id": str(row_id), "py": expected,
                               "coq": None, "reason": reason})
            continue
        if rows[row_id] == expected:
            matched += 1
        else:
            mismatches.append({"id": str(row_id), "py": expected,
                               "coq": rows[row_id][:80],
                               "reason": "face_divergent"})
    for extra_id in sorted(set(rows) - set(range(ROWS_EXPECTED))):
        mismatches.append({"id": str(extra_id), "py": None,
                           "coq": rows[extra_id][:80],
                           "reason": "unknown_coq_id"})
    return {"vectors": ROWS_EXPECTED, "matched": matched,
            "mismatches": mismatches}


def verdict_line(verdict):
    """Single-line JSON with the fixed key order (vectors, matched,
    mismatches); the mismatch list is capped at the first 10 rows."""
    return json.dumps({"vectors": verdict["vectors"],
                       "matched": verdict["matched"],
                       "mismatches": verdict["mismatches"][:10]},
                      separators=(",", ":"))


def golden_capture_text(rows_by_id):
    """Build capture text in the on-disk shape: '#'-prefixed log lines
    plus the native string-result lines carrying escaped row payloads."""
    lines = ["# golden capture fixture (selftest positive control)",
             "# === compute capture heavy_joint.v ==="]
    payload = "\\n".join(rows_by_id[row_id]
                         for row_id in sorted(rows_by_id))
    lines.append('     = "%s"' % payload)
    lines.append("     : string")
    return "\n".join(lines) + "\n"


def selftest():
    """Ten offline legs; any failure raises FailLoud (no verdict)."""
    # Leg 1: enumeration size, id uniqueness, id coverage.
    mirror = mirror_rows()
    if len(mirror) != ROWS_EXPECTED:
        raise FailLoud("mirror size drifted: %d != %d"
                       % (len(mirror), ROWS_EXPECTED))
    if sorted(mirror) != list(range(ROWS_EXPECTED)):
        raise FailLoud("mirror ids are not exactly 0..%d" % (ROWS_EXPECTED - 1,))
    # Leg 2: feature-order pin (14 names, exact order).
    if len(FEATURE_ORDER) != 14 or FEATURE_ORDER[0] != "is_print_boom" \
            or FEATURE_ORDER[10] != "wall_ge2" \
            or FEATURE_ORDER[11] != "boundary_valid" \
            or FEATURE_ORDER[13] != "recast_in_chain_ge1":
        raise FailLoud("feature-order pin drifted")
    if bits_vector(0) != (1,) * 14 or bits_vector(1) != (1,) * 13 + (0,) \
            or bits_vector((1 << 14) - 1) != (0,) * 14:
        raise FailLoud("bit-vector enumeration order drifted")
    # Leg 3: token-map pin (13 tokens, frozen values).
    if len(TOKEN_MAP) != 13 or TOKEN_MAP["R_Leafify"] != "LeafifySplit" \
            or TOKEN_MAP["R_PrintPrune"] != "PrintBlockPrune" \
            or TOKEN_MAP["R_GreenFreeze"] != "GreenFreezeReadOnly" \
            or TOKEN_MAP["R_NoCutNoSplit"] != "NoCutpointNoSplit" \
            or TOKEN_MAP["R_AlgoSwitch"] != "AlgorithmSwitch" \
            or TOKEN_MAP["R_LetShareBridge"] != "LetShareBridge":
        raise FailLoud("token-map pin drifted")
    if len(PROV_ORDER) != 4 or PROV_ORDER != (
            "MeasuredClean", "MeasuredQueued", "Estimated", "Missing"):
        raise FailLoud("provenance-order pin drifted")
    # Leg 4: theorem spot vectors (the theorem-backed cases).
    all_true = (1,) * 14
    spot = [
        (all_true, 1, "PrintBlockPrune"),            # T-R3 row shape
        ((0, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1), 1, "ExtractFilterA"),
        ((1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 0, 0), 1, "RefuseN0"),
        ((1, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0), 0, "RefuseUsage"),
        ((1, 1, 0, 1, 1, 0, 0, 0, 0, 0, 0, 1, 0, 0), 1, "AgentRecast"),
        ((1, 1, 0, 1, 1, 0, 0, 0, 0, 0, 0, 1, 1, 1), 1, "LetShareBridge"),
        ((1, 1, 0, 0, 0, 1, 1, 1, 0, 0, 0, 1, 0, 0), 1, "AlgorithmSwitch"),
        ((1, 1, 0, 0, 0, 0, 0, 1, 0, 0, 0, 1, 0, 0), 1, "NoCutpointNoSplit"),
        ((1, 1, 0, 0, 0, 0, 0, 0, 1, 0, 0, 1, 0, 0), 1, "DualFaceLocal"),
        ((1, 1, 0, 0, 0, 0, 0, 0, 0, 1, 1, 1, 0, 0), 1, "DetourLayer"),
        ((1, 1, 0, 0, 0, 0, 0, 0, 0, 1, 0, 1, 0, 0), 1, "LeafifySplit"),
        ((1, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 0, 0), 1, "NormalGate"),
        ((1, 1, 0, 1, 0, 0, 0, 0, 0, 0, 0, 1, 0, 0), 1, "GreenFreezeReadOnly"),
    ]
    for bits, boundary, want in spot:
        got = mirror_route(bits, boundary)
        if got != want:
            raise FailLoud("spot vector drifted: bits=%r want=%s got=%s"
                           % (bits, want, got))
    # Leg 5: canonicalization units (decode + row grammar).
    piece = "7|10100000000001|Estimated|LeafifySplit"
    if not ROW_RE.match(piece):
        raise FailLoud("row grammar rejected a canonical row")
    for off_grammar in ("7|101000000000012|Estimated|LeafifySplit",
                        "7|10100000000001|measured|LeafifySplit",
                        "7|10100000000001|Estimated|leafifysplit",
                        "-1|10100000000001|Estimated|LeafifySplit",
                        "x|10100000000001|Estimated|LeafifySplit",
                        "", "nan"):
        if ROW_RE.match(off_grammar.strip()):
            raise FailLoud("row grammar accepted an off-grammar row: %r"
                           % (off_grammar,))
    if decode_coq_string('a\\\\nb\\"c') != 'a\\nb"c':
        raise FailLoud("escape decode drifted")
    # Leg 6 (agreement class): the golden capture must match all rows.
    golden_rows, anomalies, _ = classify_capture_text(
        golden_capture_text(mirror))
    if anomalies:
        raise FailLoud("golden capture carry anomalies: %r" % (anomalies[:2],))
    verdict = compare(golden_rows, [], True)
    if verdict["matched"] != ROWS_EXPECTED or verdict["mismatches"]:
        raise FailLoud("golden positive control failed: matched=%d"
                       % (verdict["matched"],))
    # Leg 7 (disagreement class): one flipped token is exactly one RED row.
    flipped = dict(mirror)
    flipped[0] = flipped[0].replace("PrintBlockPrune", "NormalGate")
    got_rows, anomalies, _ = classify_capture_text(golden_capture_text(flipped))
    verdict = compare(got_rows, anomalies, True)
    if verdict["matched"] != ROWS_EXPECTED - 1 \
            or len(verdict["mismatches"]) != 1 \
            or verdict["mismatches"][0]["id"] != "0" \
            or verdict["mismatches"][0]["reason"] != "face_divergent":
        raise FailLoud("negative control did not bite: %r"
                       % (verdict["mismatches"],))
    # Leg 8: empty-capture naming.
    rows, anomalies, _ = classify_capture_text("")
    if rows or anomalies != [{"id": "<capture>", "py": None, "coq": None,
                              "reason": "coq_capture_empty"}]:
        raise FailLoud("empty-capture naming failed: %r" % (anomalies,))
    # Leg 9: raw-dump naming (native results that decode to no rows).
    rows, anomalies, _ = classify_capture_text('= 65536 : nat\n')
    if rows or len(anomalies) != 1 \
            or anomalies[0]["reason"] != "raw_compute_dump_detected":
        raise FailLoud("raw-dump naming failed: %r" % (anomalies,))
    # Leg 10: malformed-face naming (a decoded line off the row grammar).
    text = ('     = "0|00000000000000|MeasuredClean|NoSuchToken\\n"\n'
            "     : string\n")
    rows, anomalies, _ = classify_capture_text(text)
    if rows or len(anomalies) != 1 \
            or anomalies[0]["reason"] != "malformed_face":
        raise FailLoud("malformed-face naming failed: %r" % (anomalies,))
    print("%s-SELFTEST PASS: %d mirror rows / feature-order+token-map+prov "
          "pins green / %d theorem spot vectors green / canonicalization "
          "units exact / agreement: golden positive control %d/%d / "
          "disagreement: corrupted-token negative control bites exactly one "
          "RED row / empty-capture, raw-dump, malformed-face naming exact"
          % (PROG.upper(), ROWS_EXPECTED, len(spot), ROWS_EXPECTED,
             ROWS_EXPECTED))
    return 0


def run_bridge(coq_file):
    """Default run: read, compare, emit the label + single-line verdict."""
    rows, anomalies, present = load_capture(coq_file)
    verdict = compare(rows, anomalies, present)
    sys.stdout.write(BRIDGE_MODE_LABEL + "\n")
    sys.stdout.write(verdict_line(verdict) + "\n")
    return 0 if not verdict["mismatches"] else 1


def main(argv=None):
    parser = argparse.ArgumentParser(
        prog=PROG,
        description="Full-enumeration differential bridge "
                    "(RW-UPG8-20261225, heavy_route lane)")
    parser.add_argument("--selftest", action="store_true",
                        help="run the ten offline verification legs")
    parser.add_argument("--coq-file", default=COQ_FILE_DEFAULT,
                        help="Coq Compute capture file (default "
                             "coq_compute_output.txt beside this script)")
    args = parser.parse_args(argv)
    try:
        if args.selftest:
            return selftest()
        return run_bridge(args.coq_file)
    except FailLoud as exc:
        sys.stderr.write("FAIL-LOUD: %s\n" % (exc,))
        return 2


if __name__ == "__main__":
    sys.exit(main())
