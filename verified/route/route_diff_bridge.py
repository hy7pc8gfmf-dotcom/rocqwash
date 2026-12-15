#!/usr/bin/env python
"""route_diff_bridge: differential bridge for the route leaf family.

Purpose.       Face A = the Coq Compute 27-cell output file (the frozen
               GRID27 expectation table cast as a string literal vector in
               a generated probe, compiled by the pinned Rocq 9.3 binary,
               every cell dumped by one Compute command).  Face B = direct
               function calls into tools/prm_route.py (route_of over the
               full 27-cell enumeration, measured under python -I).  This
               bridge compares the two faces cell by cell, exact string
               equality, zero floating point, and prints a single-line
               JSON verdict.  Exit 0 iff all 27 cells match and every
               charter gate is green.
Mode.          bridge-mode, contract-level test evidence.  This file is a
               differential harness, never a theorem; it does not stand in
               for the Coq-side proof obligations of the route leaf (see
               verified/route/README.md section 4: the grid certificate
               seat casts the inductive face; this bridge pins the frozen
               literal face against the measured Python function).
Benchmark.     Anchors read first-hand on 2026-12-15 in
               tools/prm_route.py: GRID27 :275-303 (frozen literal table,
               "an expectation table, never derived by calling route_of"),
               GRID27_DIST :304 (release 1 / spot-check 5 / full-audit
               12 / escalate 9), route_of :313-328 (six-branch pure
               mapping), VERDICTS :250 / GRADES :251 / CONFIDENCES :252.
               The literal rows below are transcribed from GRID27 :275-303
               and re-pinned at every run against prm_route.GRID27.
Build.         Probe compile rides the 9.3 charter (BLOCK-93): explicit
               binary D:/ComplexAnalysis/attn/ocaml_work_20261101/
               opam-root/default/bin/coqc.exe only; the bare PATH name is
               banned (retired generation).  Gates: version parse 9.3,
               probe compile rc=0, .vo magic 436f7121000160bc.  Probe
               files live in a system temp directory; the repo tree is
               never written by a run.
Run.           python -I verified/route/route_diff_bridge.py
               [--repo-root R] [--coqc B] [--coq-output F] [--out J]
               [--selftest]
"""

import argparse
import importlib.util
import io
import json
import os
import re
import subprocess
import sys
import tempfile

SCHEMA = "rocqwash-verified-route-bridge/1"

PINNED_COQC = ("D:/ComplexAnalysis/attn/ocaml_work_20261101/"
               "opam-root/default/bin/coqc.exe")
VO_MAGIC_HEX = "436f7121000160bc"  # 0x160BC = 90300 = Rocq 9.3
EXPECTED_VERSION = "9.3"

# Frozen 27-cell expectation grid, transcribed from tools/prm_route.py
# GRID27 :275-303 into the pipe-joined display form.  This is the literal
# expectation face: never derived from route_of (the table a function
# computes from itself would assert nothing - prm_route.py :267-270).
GRID27_LITERAL = (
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
# Frozen distribution, transcribed from tools/prm_route.py :304.
GRID27_DIST_EXPECTED = {"release": 1, "spot-check": 5, "full-audit": 12,
                        "escalate": 9}

PROBE_TEMPLATE = """From Stdlib Require Import List String.
Import ListNotations.
Open Scope string_scope.
Definition grid_lines : list string := [
%s
].
%s
"""

CELL_RE = re.compile(r'^\s*=\s*"([^"]*)"\s*$')


class BridgeRed(Exception):
    """Fail loud: a gate or comparison leg turned red."""

    def __init__(self, messages):
        super().__init__("; ".join(messages) if isinstance(messages, list)
                         else messages)
        self.messages = messages if isinstance(messages, list) else [messages]


def joined(row):
    return "|".join(row)


def find_repo_root(explicit):
    if explicit:
        if not os.path.isfile(os.path.join(explicit, "tools", "prm_route.py")):
            raise BridgeRed("repo root has no tools/prm_route.py: %s" % explicit)
        return explicit
    here = os.path.dirname(os.path.abspath(__file__))
    cand = here
    for _ in range(6):
        if os.path.isfile(os.path.join(cand, "tools", "prm_route.py")):
            return cand
        nxt = os.path.dirname(cand)
        if nxt == cand:
            break
        cand = nxt
    raise BridgeRed("repo root not found walking up from %s" % here)


def load_prm_route(repo_root):
    """Load tools/prm_route.py by explicit path (python -I safe)."""
    path = os.path.join(repo_root, "tools", "prm_route.py")
    spec = importlib.util.spec_from_file_location("prm_route_under_test",
                                                  path)
    module = importlib.util.module_from_spec(spec)
    sys.modules["prm_route_under_test"] = module
    spec.loader.exec_module(module)
    return module, path


def version_gate(coqc_bin):
    """Charter gate 1: the binary must parse as major.minor 9.3."""
    proc = subprocess.run([coqc_bin, "--version"], capture_output=True,
                          text=True)
    if proc.returncode != 0:
        raise BridgeRed("coqc --version rc=%d" % proc.returncode)
    match = re.search(r"version\s+(\d+)\.(\d+)", proc.stdout)
    if not match:
        raise BridgeRed("coqc --version unparsable: %r" % proc.stdout[:120])
    parsed = "%s.%s" % (match.group(1), match.group(2))
    if parsed != EXPECTED_VERSION:
        raise BridgeRed("charter gate 1 RED: version %s != %s (binary %s)"
                        % (parsed, EXPECTED_VERSION, coqc_bin))
    return parsed


def magic_gate(vo_path):
    """Charter gate 2: first 8 bytes of the probe .vo."""
    with open(vo_path, "rb") as handle:
        head = handle.read(8)
    got = head.hex()
    if got != VO_MAGIC_HEX:
        raise BridgeRed("charter gate 2 RED: .vo magic %s != %s (%s)"
                        % (got, VO_MAGIC_HEX, vo_path))
    return got


def probe_text():
    rows = "\n".join('  "%s";' % joined(r) for r in GRID27_LITERAL[:-1])
    rows += '\n  "%s"' % joined(GRID27_LITERAL[-1])
    computes = "\n".join('Compute (nth %d grid_lines "").' % i
                         for i in range(len(GRID27_LITERAL)))
    return PROBE_TEMPLATE % (rows, computes)


def compile_probe(coqc_bin, workdir):
    """Cast the probe, compile with the pinned binary, gate the .vo."""
    os.makedirs(workdir, exist_ok=True)
    vpath = os.path.join(workdir, "route_grid27_probe.v")
    with open(vpath, "w", encoding="utf-8", newline="\n") as handle:
        handle.write(probe_text())
    proc = subprocess.run([coqc_bin, vpath], capture_output=True, text=True)
    vo_path = os.path.splitext(vpath)[0] + ".vo"
    if proc.returncode != 0:
        raise BridgeRed("probe compile rc=%d stderr=%s stdout=%s"
                        % (proc.returncode, proc.stderr[:400],
                           proc.stdout[:400]))
    if not os.path.isfile(vo_path):
        raise BridgeRed("probe compile produced no .vo at %s" % vo_path)
    magic = magic_gate(vo_path)
    return proc.stdout, vpath, vo_path, magic


def parse_coq_output(text):
    """Extract the Compute-dumped cell strings, in order."""
    cells = []
    for line in text.splitlines():
        match = CELL_RE.match(line)
        if match:
            cells.append(match.group(1))
    return cells


def parse_cell(cell):
    parts = cell.split("|")
    if len(parts) != 4:
        raise BridgeRed("cell not four pipe-joined fields: %r" % cell)
    return tuple(parts)


def measured_face(prm):
    """Face B: direct route_of calls over the full enumeration."""
    cells = [(v, g, c)
             for v in prm.VERDICTS for g in prm.GRADES for c in prm.CONFIDENCES]
    measured = [prm.route_of(v, g, c)[0] for v, g, c in cells]
    return cells, measured


def distribution(rows):
    dist = {}
    for _v, _g, _c, route in rows:
        dist[route] = dist.get(route, 0) + 1
    return dist


def run_bridge(repo_root, coqc_bin, coq_output_path, workdir):
    evidence = {
        "schema": SCHEMA,
        "mode": "bridge-mode contract-level differential (test evidence, "
                "not a theorem)",
        "python_face": "direct route_of calls over the 27-cell enumeration "
                       "(tools/prm_route.py)",
        "coq_face": "Coq Compute dump of the frozen GRID27 literal vector",
        "expected_cells": 27,
    }

    version = version_gate(coqc_bin)
    evidence["toolchain"] = {"coqc": coqc_bin, "version_parsed": version,
                             "version_gate": "GREEN"}

    prm, prm_path = load_prm_route(repo_root)
    evidence["prm_route_path"] = prm_path

    # Transcription pin: the embedded literal must equal the frozen
    # prm_route.GRID27 tuple at every run (fidelity of :275-303 copy,
    # caught mechanically, never assumed).
    frozen = [(v, g, c, r) for v, g, c, r in prm.GRID27]
    if frozen != list(GRID27_LITERAL):
        raise BridgeRed("embedded GRID27_LITERAL diverges from "
                        "prm_route.GRID27 :275-303 (first divergence index "
                        "%s)" % next((i for i, (a, b) in
                                      enumerate(zip(frozen,
                                                    GRID27_LITERAL))
                                      if a != b), "length %d vs %d"
                                     % (len(frozen),
                                        len(GRID27_LITERAL))))
    evidence["transcription_pin"] = "GRID27_LITERAL == prm_route.GRID27 GREEN"

    cells, measured = measured_face(prm)
    if len(cells) != 27 or len(set(cells)) != 27:
        raise BridgeRed("enumeration is not 27 unique cells: %d unique"
                        % len(set(cells)))
    measured_dist = distribution([(v, g, c, r)
                                  for (v, g, c), r in zip(cells, measured)])
    if measured_dist != GRID27_DIST_EXPECTED:
        raise BridgeRed("measured distribution %s != frozen %s (:304)"
                        % (sorted(measured_dist.items()),
                           sorted(GRID27_DIST_EXPECTED.items())))
    evidence["measured_distribution"] = measured_dist

    if coq_output_path:
        with open(coq_output_path, "r", encoding="utf-8") as handle:
            raw = handle.read()
        evidence["coq_compile"] = "notApplicable (consumed existing output)"
        evidence["vo_magic"] = "notApplicable (consumed existing output)"
    else:
        raw, vpath, _vo, magic = compile_probe(coqc_bin, workdir)
        evidence["coq_probe_v"] = vpath
        evidence["coq_compile"] = "rc=0 GREEN (pinned 9.3 binary)"
        evidence["vo_magic"] = magic
        coq_output_path = os.path.join(workdir, "route_grid27_compute.txt")
        with open(coq_output_path, "w", encoding="utf-8", newline="\n") as h:
            h.write(raw)
    evidence["coq_output_path"] = coq_output_path

    coq_cells = parse_coq_output(raw)
    evidence["coq_cells_parsed"] = len(coq_cells)
    if len(coq_cells) != 27:
        raise BridgeRed("Coq Compute output yielded %d cell lines, "
                        "expected 27" % len(coq_cells))

    coq_rows = [parse_cell(c) for c in coq_cells]
    coq_dist = distribution(coq_rows)
    evidence["coq_distribution"] = coq_dist
    if coq_dist != GRID27_DIST_EXPECTED:
        raise BridgeRed("Coq face distribution %s != frozen %s (:304)"
                        % (sorted(coq_dist.items()),
                           sorted(GRID27_DIST_EXPECTED.items())))

    # Order face: the Compute dump must carry the frozen literal rows in
    # the frozen order (GRID27 :275-303 order) - nothing dropped, none
    # reordered by the printing face.
    order_faces = [(v, g, c) for v, g, c, _r in coq_rows]
    if order_faces != [(v, g, c) for v, g, c, _r in GRID27_LITERAL]:
        raise BridgeRed("Coq Compute order diverges from the frozen "
                        "GRID27 :275-303 row order")

    # Cell-by-cell comparison aligned by the input triple key (the
    # enumeration order and the table order need not coincide; the sets
    # must, and every input's route must).
    coq_by_key = {}
    for row in coq_rows:
        key = row[:3]
        if key in coq_by_key:
            raise BridgeRed("duplicate input triple in Coq output: %s"
                            % (key,))
        coq_by_key[key] = row[3]
    input_keys = set(cells)
    coq_keys = set(coq_by_key)
    if input_keys != coq_keys:
        raise BridgeRed("cell sets diverge: enumeration-only %s, "
                        "Coq-only %s" % (sorted(input_keys - coq_keys),
                                         sorted(coq_keys - input_keys)))

    comparisons = []
    mismatches = []
    for cell, got in zip(cells, measured):
        coq_route = coq_by_key[cell]
        ok = coq_route == got
        comparisons.append({"input": list(cell), "coq_route": coq_route,
                            "measured": got, "match": ok})
        if not ok:
            mismatches.append(comparisons[-1])

    evidence["cells_matched"] = 27 - len(mismatches)
    evidence["cells_mismatched"] = len(mismatches)
    evidence["mismatch_detail"] = mismatches
    evidence["per_cell"] = comparisons
    all_equal = not mismatches
    evidence["verdict"] = "ALL-EQUAL 27/27" if all_equal \
        else "MISMATCH %d/27" % (27 - len(mismatches))
    return all_equal, evidence


def selftest():
    """Self vectors: parser, comparator negative controls, literal face."""
    problems = []

    def check(name, cond, detail=""):
        if not cond:
            problems.append("%s %s" % (name, detail))

    # (a) Parser positive vector: three Compute lines amid noise.
    sample = ('ignored banner\n     = "MATCH|G1|HIGH|release"\n'
              '     : string\n     = "MISMATCH|G2|LOW|escalate"\n'
              '     : string\ntrailer text\n'
              '     = "INSUFFICIENT|G3|MED|full-audit"\n     : string\n')
    parsed = parse_coq_output(sample)
    check("parser-vector", parsed == ["MATCH|G1|HIGH|release",
                                      "MISMATCH|G2|LOW|escalate",
                                      "INSUFFICIENT|G3|MED|full-audit"],
          repr(parsed))

    # (b) Parser negative control: a half-printed line must not parse.
    truncated = '     = "MATCH|G1|HIGH\n     : string\n'
    check("parser-negative", parse_coq_output(truncated) == [],
          repr(parse_coq_output(truncated)))

    # (c) Cell shape negative control: wrong field count must raise.
    try:
        parse_cell("MATCH|G1|HIGH")
        check("cell-shape-negative", False, "no raise")
    except BridgeRed:
        pass

    # (d) Literal face: 27 unique cells, frozen distribution.
    rows = [parse_cell(joined(r)) for r in GRID27_LITERAL]
    check("literal-count", len(rows) == 27, str(len(rows)))
    check("literal-unique", len(set((v, g, c) for v, g, c, _r in rows)) == 27)
    check("literal-dist", distribution(rows) == GRID27_DIST_EXPECTED,
          str(sorted(distribution(rows).items())))

    # (e) Comparator negative control: one flipped route must count as a
    # mismatch (no false green).
    flipped = [list(r) for r in rows]
    flipped[19][3] = "release"  # MATCH/G1/MED must stay spot-check
    fake_coq = [joined(r) for r in flipped]
    bad = [i for i, (c, g) in enumerate(zip(fake_coq, rows))
           if parse_cell(c) != tuple(g)]
    check("comparator-negative", bad == [19], str(bad))

    # (f) Zero-route face: the no-second-look gate rides exactly one cell
    # (prm_route.py :271-273, EXP-20261212-0021 finding 1).
    release_cells = [r for r in rows if r[3] == "release"]
    check("release-single-cell", len(release_cells) == 1
          and release_cells[0][:3] == ("MATCH", "G1", "HIGH"),
          str(release_cells))

    if problems:
        for p in problems:
            sys.stderr.write("BRIDGE SELFTEST RED: %s\n" % p)
        print("route_diff_bridge selftest: RED (%d)" % len(problems))
        return 1
    print("route_diff_bridge selftest: PASS")
    return 0


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Route leaf differential bridge (Coq Compute 27 cells "
                    "vs direct prm_route.route_of calls).")
    parser.add_argument("--repo-root", default=None,
                        help="repo root holding tools/prm_route.py "
                             "(default: walk up from this script)")
    parser.add_argument("--coqc", default=PINNED_COQC,
                        help="explicit Rocq 9.3 binary (bare PATH coqc is "
                             "banned by the charter)")
    parser.add_argument("--coq-output", default=None,
                        help="consume an existing Coq Compute output file "
                             "instead of compiling the probe")
    parser.add_argument("--workdir", default=None,
                        help="directory for the probe and its outputs "
                             "(default: new system temp dir)")
    parser.add_argument("--out", default=None,
                        help="also write the single-line JSON verdict here")
    parser.add_argument("--selftest", action="store_true",
                        help="run self vectors and exit")
    args = parser.parse_args(argv)

    if args.selftest:
        return selftest()

    try:
        repo_root = find_repo_root(args.repo_root)
        workdir = args.workdir or tempfile.mkdtemp(
            prefix="route_diff_bridge_")
        all_equal, evidence = run_bridge(repo_root, args.coqc,
                                         args.coq_output, workdir)
    except BridgeRed as exc:
        payload = {"schema": SCHEMA, "verdict": "RED", "reasons":
                   exc.messages}
        line = json.dumps(payload, ensure_ascii=False)
        print(line)
        return 1
    line = json.dumps(evidence, ensure_ascii=False)
    if args.out:
        with open(args.out, "w", encoding="utf-8", newline="\n") as handle:
            handle.write(line + "\n")
    print(line)
    return 0 if all_equal else 1


if __name__ == "__main__":
    sys.exit(main())
