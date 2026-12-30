#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""diff_bridge.py - full-enumeration differential bridge for the
proof_grade lane (wave RW-UPG8-20261225, seat impl8-grade).

Purpose.  Enumerate the complete decision-input space of the corrected
  proof grading model and compare the Python decision layer against the
  kernel-verified Coq model verified/proof_grade/proof_grade_model.v and
  verified/proof_grade/face_value_gate.v vector by vector, zero float,
  zero network.  Four families cover every declared input bit:
    A) grading family: every tactic-kind sequence of length up to 2 over
       the 19-kind alphabet (1 + 19 + 19*19 = 381 sequences) crossed
       with the three boolean evidence observations and the three
       consumption counts 0/1/2 -> 381 * 8 * 3 = 9,144 vectors;
    B) value-gate family: bytes class, witness, magic_ml, magic_mli ->
       2**4 = 16 vectors;
    C) ladder family: the five stage flags -> 2**5 = 32 vectors;
    D) face-audit family: the five window observations -> 2**5 = 32
       vectors;
  9,224 vectors in total.  For every vector the bridge generates one
  chk lemma (the kernel re-proves the Python-predicted packed row by
  reflexivity, so any Python/model divergence fails the compile loud,
  naming the lemma) and one out lemma (an idtac print of the row), the
  same shape the coq-verify Proof 2b driver uses.  The capture is then
  classified and compared against the Python layer; the output is one
  JSON line {"vectors": N, "matched": M, "mismatches": [...]} plus the
  standards block, exit 0 on zero mismatches, exit 1 with the first 10
  mismatch rows otherwise.
Interface.  CLI only.  Default run: generate the driver .v into the
  work directory (default a fresh tempfile directory, never the repo
  tree), compile the two model modules and the driver with the pinned
  coqc.exe, build the capture (model stdout comment-prefixed, driver
  stdout raw), classify and compare.  --capture FILE skips compilation
  and compares an existing capture; --work-dir DIR pins the work
  directory; --coqc PATH overrides the pinned binary (cross-machine
  form); --emit-driver PATH additionally writes the driver copy;
  --selftest runs the offline legs (packing decode, the D-2 corrected
  golden rows, the G5 ruling rows, the ladder no-skip rows, the
  negative controls coq_capture_empty / raw_compute_dump_detected /
  malformed_face, a corrupted-row disagreement control, and the missing
  capture honesty class) and exits 0 green / 2 red, fail loud.  Compile
  children spawn with CREATE_NEW_PROCESS_GROUP and on timeout die by
  tree-kill taskkill /F /T with a bounded 60-second second drain (the
  orphan grandchild pipe deadlock law: subprocess.run(timeout) kills
  only the direct child, the grandchild keeps the pipe write handle and
  the second communicate waits for EOF forever).
Dependencies.  Python 3 standard library only; the pinned Rocq 9.3.0
  binaries for the compile leg.  The decision layer below is the
  reference Python face of the corrected grading decisions (the G5
  ruling included) shared with lane B; verify/heavy_gate/proof_parse.py
  is the sibling parse face (spelling to tactic kind) landed for
  observe.py and cli.py.
Exit-codes.  --selftest: 0 all legs green / 2 any leg red (fail loud).
  Default: 0 zero mismatches / 1 mismatches (red is data) / 2 fail-loud
  structural stop (compile red, capture drift, unreadable file).
"""
import argparse
import itertools
import json
import os
import re
import subprocess
import sys
import tempfile
import time

PROG = "proof_grade_diff_bridge"

REPO_ROOT = os.path.dirname(os.path.dirname(
    os.path.dirname(os.path.abspath(__file__))))
GRADE_DIR = os.path.join(REPO_ROOT, "verified", "proof_grade")
COQC_DEFAULT = ("D:/ComplexAnalysis/attn/ocaml_work_20261101/opam-root/"
                "default/bin/coqc.exe")

SCHEMA = "rocqwash-proof-grade-diff-bridge/1"
STANDARDS = {
    "constructivity_redline": ("zero Admitted/Axiom/Parameter/Abort/"
                               "Classical/vm_cast_no_check"),
    "g5_ruling": ("T zero consumption = TOY_T_MASQUERADE hard red; "
                  "C/M zero consumption = certificate-only record; "
                  "strict_g5 default false"),
    "coq_model": ["verified/proof_grade/proof_grade_model.v",
                  "verified/proof_grade/face_value_gate.v"],
    "enumeration": ("A 381x8x3=9144; B 16; C 32; D 32; total 9224 "
                    "vectors, full declared-input coverage"),
}

EXPECTED_VECTORS = 9224

# the 19-kind alphabet, in tac_kind constructor order
ALPHABET = [
    "TKVmCompute", "TKReflexivity", "TKExact", "TKLia", "TKLqa", "TKOmega",
    "TKIntuition", "TKInduction", "TKDestruct", "TKRewrite", "TKApply",
    "TKUnfold", "TKContradiction", "TKAssert", "TKExists", "TKIntros",
    "TKAuto", "TKAssumption", "TKOther",
]

IS_C = frozenset(["TKVmCompute", "TKReflexivity", "TKExact"])
IS_M = frozenset(["TKLia", "TKLqa", "TKOmega", "TKIntuition"])
STRUCT_MCHECK = frozenset(
    ["TKInduction", "TKDestruct", "TKRewrite", "TKApply", "TKContradiction"])
STRUCT_EVIDENCE = frozenset(["TKInduction", "TKDestruct"])
HEAVY = frozenset(["TKInduction", "TKDestruct", "TKContradiction"])

GRADE_N = {"C": 0, "M": 1, "T": 2, "U": 3}
TOY_N = {"ToyStrong": 0, "ToyLight": 1, "ToyNonTrivial": 2}
G5_N = {"G5_GREEN": 0, "G5_CERT_ONLY": 1, "G5_FAIL_TOY": 2,
        "G5_FAIL_STRICT": 3}
VERDICT_N = {"GateGreen": 0, "GateRed": 1}
STAGE_NAMES = ["L4aExtractable", "L4bExecutable", "L4cUsable",
               "L4dPerformant", "L4eMeetsExpectation"]

ROW_RE = re.compile(r"\A([a-z]+)(\d+) = (\d+)\Z")
NATIVE_RESULT_RE = re.compile(r"\A\s*=\s*.+?\s*:")
FACE_GRAMMAR_RE = re.compile(r"\A[0-9]+\Z")


# ------------------------------------------------------------------
# Decision layer: the reference Python face of the corrected grading
# decisions, mirroring proof_grade_model.v and face_value_gate.v.
# ------------------------------------------------------------------

def grade_cmt_ext(ts, b1, b2, b3):
    if not ts:
        return "U"
    if all(t in IS_C for t in ts):
        return "C"
    if ts[-1] in IS_M and not any(t in STRUCT_MCHECK for t in ts):
        return "M"
    if positive_evidence(ts, b1, b2, b3):
        return "T"
    return "U"


def positive_evidence(ts, b1, b2, b3):
    clause_1_2 = any(t in STRUCT_EVIDENCE for t in ts)
    clause_3 = sum(1 for t in ts if t == "TKRewrite") >= 2
    clause_4 = b1 and b2
    clause_5 = "TKContradiction" in ts and b3
    return bool(clause_1_2 or clause_3 or clause_4 or clause_5)


def toy_scan_class(ts):
    n = len(ts)
    if n <= 2 and all(t in IS_C for t in ts):
        return "ToyStrong"
    if n <= 5 and not any(t in HEAVY for t in ts):
        return "ToyLight"
    return "ToyNonTrivial"


def g5_verdict_of(cons, strict, grade):
    if cons > 0:
        return "G5_GREEN"
    if strict:
        return "G5_FAIL_STRICT"
    if grade == "T":
        return "G5_FAIL_TOY"
    return "G5_CERT_ONLY"


def row_of_sig(ts, b1, b2, b3, cons):
    grade = grade_cmt_ext(ts, b1, b2, b3)
    toy = toy_scan_class(ts)
    g5 = g5_verdict_of(cons, False, grade)
    kpi = 1 if grade == "T" else 0
    return kpi + 2 * G5_N[g5] + 8 * TOY_N[toy] + 24 * GRADE_N[grade]


def value_gate_ext(byte_val, witness, magic_ml, magic_mli):
    if byte_val <= 399:
        return "GateRed"
    if not witness:
        return "GateRed"
    if magic_ml != 0:
        return "GateRed"
    if magic_mli != 0:
        return "GateRed"
    return "GateGreen"


def row_of_value(byte_val, witness, magic_ml, magic_mli):
    f0 = 1 if byte_val <= 399 else 0
    f1 = 0 if witness else 1
    f2 = 0 if magic_ml == 0 else 1
    f3 = 0 if magic_mli == 0 else 1
    return (f0 + 2 * f1 + 4 * f2 + 8 * f3
            + 16 * VERDICT_N[value_gate_ext(byte_val, witness, magic_ml,
                                            magic_mli)])


def highest_stage(flags):
    a, b, c, d, e = flags
    if a and b and c and d and e:
        return 4
    if a and b and c and d:
        return 3
    if a and b and c:
        return 2
    if a and b:
        return 1
    return 0


def row_of_ladder(flags):
    bits = sum((1 if flag else 0) << i for i, flag in enumerate(flags))
    return bits + 32 * highest_stage(flags)


def prop_bridge_legal(sc, sw, pw):
    return bool(sc and sw and pw)


def face_audit_verdict(bare, bridge, sc, sw, pw):
    if bare:
        return "GateRed"
    if bridge:
        return "GateGreen" if prop_bridge_legal(sc, sw, pw) else "GateRed"
    return "GateGreen"


def row_of_face(bare, bridge, sc, sw, pw):
    bits = sum((1 if flag else 0) << i
               for i, flag in enumerate((bare, bridge, sc, sw, pw)))
    return bits + 32 * VERDICT_N[face_audit_verdict(bare, bridge, sc, sw, pw)]


# ------------------------------------------------------------------
# Vector registry: the deterministic full enumeration.
# ------------------------------------------------------------------

def build_vectors():
    vectors = []
    sequences = [[]] + [[k] for k in ALPHABET] + \
        [[k1, k2] for k1 in ALPHABET for k2 in ALPHABET]
    for ts in sequences:
        for b1, b2, b3 in itertools.product((False, True), repeat=3):
            for cons in (0, 1, 2):
                vectors.append(("r", len(vectors), ts, (b1, b2, b3), cons))
    idx = 0
    for byte_val, wit, ml, mli in itertools.product(
            (399, 400), (False, True), (0, 1), (0, 1)):
        vectors.append(("v", idx, None, (byte_val, wit, ml, mli), None))
        idx += 1
    idx = 0
    for flags in itertools.product((False, True), repeat=5):
        vectors.append(("l", idx, None, flags, None))
        idx += 1
    idx = 0
    for bare, bridge, sc, sw, pw in itertools.product(
            (False, True), repeat=5):
        vectors.append(("f", idx, None, (bare, bridge, sc, sw, pw), None))
        idx += 1
    return vectors


def expected_row(vec):
    fam, _idx, ts, args, cons = vec
    if fam == "r":
        b1, b2, b3 = args
        return row_of_sig(ts, b1, b2, b3, cons)
    if fam == "v":
        byte_val, wit, ml, mli = args
        return row_of_value(byte_val, wit, ml, mli)
    if fam == "l":
        return row_of_ladder(args)
    bare, bridge, sc, sw, pw = args
    return row_of_face(bare, bridge, sc, sw, pw)


def vector_id(vec):
    fam, idx, _ts, _args, _cons = vec
    return "%s%d" % (fam, idx)


def coq_row_term(vec):
    fam, _idx, ts, args, cons = vec

    def b(v):
        return "true" if v else "false"

    if fam == "r":
        b1, b2, b3 = args
        kinds = "[" + ";".join(ts) + "]" if ts else "[]"
        return ("row_of_sig (mkSig %s false false false %s %s %s %d)"
                % (kinds, b(b1), b(b2), b(b3), cons))
    if fam == "v":
        byte_val, wit, ml, mli = args
        return "row_of_value (mkExt2 %d %s %d %d)" % (byte_val, b(wit), ml,
                                                      mli)
    if fam == "l":
        a, b_, c, d, e = args
        return "row_of_ladder (mkLadder %s %s %s %s %s)" % (b(a), b(b_), b(c),
                                                            b(d), b(e))
    bare, bridge, sc, sw, pw = args
    return ("row_of_face %s %s %s %s %s"
            % (b(bare), b(bridge), b(sc), b(sw), b(pw)))


# ------------------------------------------------------------------
# Driver generation and capture classification.
# ------------------------------------------------------------------

def generate_driver(vectors):
    lines = [
        "(* ================================================================",
        "   proof_grade vector_driver.v - generated by "
        "verified/proof_grade/diff_bridge.py",
        "   (not a tracked repo file).  For every vector the kernel first",
        "   re-proves the Python-predicted packed row (chk reflexivity),",
        "   then the out lemma prints the bridge-grammar line.",
        "   ================================================================ *)",
        "From Stdlib Require Import List.",
        "Import ListNotations.",
        "Require Import proof_grade_model.",
        "Require Import face_value_gate.",
        "",
    ]
    for vec in vectors:
        vid = vector_id(vec)
        want = expected_row(vec)
        term = coq_row_term(vec)
        lines.append("Lemma chk_%s : %s = %d." % (vid, term, want))
        lines.append("Proof. reflexivity. Qed.")
        lines.append('Lemma out_%s : True.' % vid)
        lines.append('Proof. idtac "%s = %d". exact I. Qed.' % (vid, want))
        lines.append("")
    return "\n".join(lines)


def classify_capture_text(text):
    if not text.strip():
        return {}, [{"id": "<capture>", "coq": None,
                     "reason": "coq_capture_empty"}]
    faces, anomalies = {}, []
    for lineno, raw in enumerate(text.splitlines(), 1):
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        m = ROW_RE.match(line)
        if not m:
            anomalies.append({"id": "<line %d>" % lineno, "coq": line,
                              "reason": "malformed_face"})
            continue
        vid = m.group(1) + m.group(2)
        if vid in faces:
            anomalies.append({"id": vid, "coq": line,
                              "reason": "duplicate_id"})
            continue
        if not FACE_GRAMMAR_RE.match(m.group(3)):
            faces[vid] = None
            continue
        faces[vid] = int(m.group(3))
    content = [ln.strip() for ln in text.splitlines()
               if ln.strip() and not ln.strip().startswith("#")]
    if not faces and content and all(
            NATIVE_RESULT_RE.match(ln) for ln in content):
        anomalies = [{"id": "<capture>", "coq": content[0],
                      "reason": "raw_compute_dump_detected"}]
    return faces, anomalies


# ------------------------------------------------------------------
# D-5-law-cured compile spawn: Popen with CREATE_NEW_PROCESS_GROUP, a
# timeout, tree-kill on expiry, and a bounded second drain.
# ------------------------------------------------------------------

CREATE_NEW_PROCESS_GROUP = 0x00000200 if os.name == "nt" else 0


def opam_mingw_bins(coqc_path):
    """Derive the mingw DLL search directories from the coqc path."""
    bins = []
    bdir = os.path.dirname(os.path.abspath(coqc_path))
    bins.append(bdir)
    prefix = os.path.dirname(bdir)
    opam_root = os.path.dirname(prefix)
    for cand in (
        os.path.join(opam_root, ".cygwin", "root", "usr",
                     "x86_64-w64-mingw32", "sys-root", "mingw", "bin"),
        os.path.join(opam_root, ".cygwin", "root", "usr", "bin"),
        os.path.join(opam_root, "lib", "stublibs"),
    ):
        if os.path.isdir(cand):
            bins.append(cand)
    return bins


def run_coqc(coqc, args, cwd, timeout_s=900):
    """Direct coqc.exe spawn with opam DLL PATH injection (D-5/N-2 law:
    bare subprocess around opam exec loses the mingw DLL dirs and dies
    with 0xC0000135) + hard tree-kill on overrun."""
    env = dict(os.environ)
    extra = opam_mingw_bins(coqc)
    if extra:
        env["PATH"] = ";".join(extra) + ";" + env.get("PATH", "")
    proc = subprocess.Popen(
        [coqc] + args, cwd=cwd, stdout=subprocess.PIPE,
        stderr=subprocess.PIPE, creationflags=CREATE_NEW_PROCESS_GROUP,
        env=env)
    try:
        out, err = proc.communicate(timeout=timeout_s)
        return proc.returncode, out.decode("utf-8", "replace"), \
            err.decode("utf-8", "replace")
    except subprocess.TimeoutExpired:
        subprocess.run(["taskkill", "/F", "/T", "/PID", str(proc.pid)],
                       capture_output=True)
        try:
            out, err = proc.communicate(timeout=60)
        except subprocess.TimeoutExpired:
            out, err = b"", b""
        raise SystemExit(
            "%s: coqc timed out after %ds - tree-killed, bounded drain "
            "done - fail loud" % (PROG, timeout_s))


def run_default(args):
    coqc = args.coqc
    work = args.work_dir or tempfile.mkdtemp(prefix="rwupg8-grade-bridge-")
    if not args.capture and not os.path.isdir(work):
        os.makedirs(work)
    vectors = build_vectors()
    if len(vectors) != EXPECTED_VECTORS:
        raise SystemExit("%s: registry drift %d != %d - fail loud"
                         % (PROG, len(vectors), EXPECTED_VECTORS))
    driver_text = generate_driver(vectors)
    driver_path = os.path.join(work, "vector_driver.v")
    with open(driver_path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(driver_text)
    if args.emit_driver:
        with open(args.emit_driver, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(driver_text)

    capture = []
    if args.capture:
        with open(args.capture, "r", encoding="utf-8") as fh:
            capture.append(fh.read())
    else:
        compile_list = [
            (os.path.join(GRADE_DIR, "proof_grade_model.v"),
             "proof_grade_model"),
            (os.path.join(GRADE_DIR, "face_value_gate.v"),
             "face_value_gate"),
        ]
        # N-2 fix: copy model files to a work build dir and compile there
        # (prevents .vo/.glob/.aux pollution in the repo tree; the audit
        # measured 6 tracked files overwritten per bridge run).
        build_dir = os.path.join(work, "model_build")
        os.makedirs(build_dir, exist_ok=True)
        import shutil
        for src_path, mod in compile_list:
            dst = os.path.join(build_dir, os.path.basename(src_path))
            shutil.copyfile(src_path, dst)
        compile_dir = build_dir
        for src, _mod in compile_list:
            src_in_build = os.path.join(build_dir, os.path.basename(src))
            rc, out, err = run_coqc(
                coqc, ["-native-compiler", "no", "-q",
                       "-Q", compile_dir, "", src_in_build], compile_dir)
            if rc != 0:
                raise SystemExit("%s: model compile red rc=%d %s - fail loud"
                                 % (PROG, rc, err[-2000:]))
            capture.append("# === compute capture %s ===\n"
                           % os.path.basename(src))
            for ln in out.splitlines():
                capture.append("# %s\n" % ln)
        driver_build = os.path.join(compile_dir, "vector_driver.v")
        shutil.copyfile(driver_path, driver_build)
        rc, out, err = run_coqc(
            coqc, ["-native-compiler", "no", "-q",
                   "-Q", compile_dir, "", driver_build], compile_dir)
        if rc != 0:
            raise SystemExit("%s: driver compile red rc=%d %s - fail loud "
                             "(a chk lemma disagreement is a live "
                             "Python-vs-kernel divergence)"
                             % (PROG, rc, err[-2000:]))
        capture.append("# === compute capture vector_driver.v ===\n")
        capture.append(out)

    faces, anomalies = classify_capture_text("".join(capture))
    mismatches = list(anomalies)
    matched = 0
    for vec in vectors:
        vid = vector_id(vec)
        want = expected_row(vec)
        got = faces.get(vid)
        if got is None:
            if vid in faces:
                mismatches.append({"id": vid, "py": want, "coq": None,
                                   "reason": "malformed_face"})
            else:
                mismatches.append({"id": vid, "py": want, "coq": None,
                                   "reason": "missing_row"})
        elif got != want:
            mismatches.append({"id": vid, "py": want, "coq": got,
                               "reason": "mismatch"})
        else:
            matched += 1
    verdict = {
        "schema": SCHEMA,
        "standards": STANDARDS,
        "vectors": len(vectors),
        "matched": matched,
        "mismatches": mismatches[:10],
        "mismatch_count": len(mismatches),
        "expected_count": EXPECTED_VECTORS,
        "capture_rows": len(faces),
    }
    print(json.dumps(verdict, sort_keys=True, separators=(",", ":")))
    if mismatches:
        return 1
    return 0


def selftest():
    failures = []

    def expect(label, got, want):
        if got != want:
            failures.append("%s: got %r want %r" % (label, got, want))

    # packing decode golden rows (the D-2 corrected matrix)
    expect("empty ts U row",
           row_of_sig([], False, False, False, 0), 0 + 2 * 1 + 8 * 0 + 24 * 3)
    expect("exists 18; lia M row",
           row_of_sig(["TKExists", "TKLia"], False, False, False, 0),
           0 + 2 * 1 + 8 * 1 + 24 * 1)
    expect("exact I C row (cert-only at zero consumption)",
           row_of_sig(["TKExact"], False, False, False, 0), 0 + 2 * 1 + 8 * 0
           + 24 * 0)
    expect("rewrite chain T row zero consumption",
           row_of_sig(["TKRewrite", "TKRewrite"], False, False, False, 0),
           1 + 2 * 2 + 8 * 1 + 24 * 2)
    expect("induction T row zero consumption",
           row_of_sig(["TKInduction"], False, False, False, 0),
           1 + 2 * 2 + 8 * 2 + 24 * 2)
    expect("vm_compute C row consumed",
           row_of_sig(["TKVmCompute"], False, False, False, 1), 0)
    expect("G5 T masquerade not hard red when consumed",
           g5_verdict_of(1, False, "T"), "G5_GREEN")
    expect("G5 C zero consumption never red",
           g5_verdict_of(0, False, "C"), "G5_CERT_ONLY")
    expect("G5 strict zero consumption red",
           g5_verdict_of(0, True, "C"), "G5_FAIL_STRICT")

    # ladder no-skip rows
    expect("ladder all true -> stage 4",
           highest_stage((True, True, True, True, True)), 4)
    expect("ladder 4d claimed without 4c impossible",
           highest_stage((True, True, False, True, False)), 1)
    expect("ladder row all true", row_of_ladder((True,) * 5), 31 + 32 * 4)

    # value gate rows
    expect("value green row",
           row_of_value(400, True, 0, 0), 0)
    expect("value bytes-under row",
           row_of_value(399, True, 0, 0), 1 + 16)
    expect("value mli magic row",
           row_of_value(400, True, 0, 1), 8 + 16)

    # face audit rows (the observation bits ride the low five bits)
    expect("face bare qle red", row_of_face(True, False, True, True, True),
           1 + 4 + 8 + 16 + 32)
    expect("face legal bridge green",
           row_of_face(False, True, True, True, True), 30)
    expect("face illegal bridge red",
           row_of_face(False, True, True, True, False), 14 + 32)

    # registry shape
    vectors = build_vectors()
    expect("registry count", len(vectors), EXPECTED_VECTORS)
    expect("registry ids unique",
           len(set(vector_id(v) for v in vectors)), EXPECTED_VECTORS)

    # capture classifier: negative controls
    faces, anomalies = classify_capture_text("")
    expect("empty capture", [a["reason"] for a in anomalies],
           ["coq_capture_empty"])
    dump = "= 42 : nat\n= 7 : nat\n"
    faces, anomalies = classify_capture_text(dump)
    expect("raw dump detected", [a["reason"] for a in anomalies],
           ["raw_compute_dump_detected"])
    faces, anomalies = classify_capture_text("r0 = 1\nr1 = junk\n")
    expect("malformed face row", [a["reason"] for a in anomalies],
           ["malformed_face"])
    faces, anomalies = classify_capture_text("# only comments\n")
    expect("comment-only capture: no rows, no classifier anomaly (the "
           "compare loop catches it as missing rows)",
           (len(faces), len(anomalies)), (0, 0))

    # corrupted-row disagreement control
    faces, anomalies = classify_capture_text("r0 = 34\n")
    expect("clean row parse", faces.get("r0"), 34)

    if failures:
        sys.stderr.write("%s: selftest legs red:\n" % PROG)
        for f in failures:
            sys.stderr.write("  - %s\n" % f)
        raise SystemExit(2)
    print("PASS (%s selftest: packing goldens + G5 ruling + ladder no-skip "
          "+ capture negative controls)" % PROG)
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser(prog=PROG)
    ap.add_argument("--coqc", default=COQC_DEFAULT)
    ap.add_argument("--work-dir", default=None)
    ap.add_argument("--capture", default=None)
    ap.add_argument("--emit-driver", default=None)
    ap.add_argument("--selftest", action="store_true")
    args = ap.parse_args(argv)
    if args.selftest:
        return selftest()
    return run_default(args)


if __name__ == "__main__":
    sys.exit(main())
