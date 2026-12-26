#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""diff_bridge.py - full-enumeration differential bridge for the
gov_gates lane (wave RW-GOVGATES-20261225, package A-1).

Purpose.  Enumerate the complete bounded decision-input space of the five
  governance-gate models (native_bridge_gate, route_prm_gate,
  fire_preflight_gate, split_conservation_gate, grade_g5_alignment) and
  compare the Python decision layer against the kernel-verified Coq
  models vector by vector, zero float, zero network.  Thirteen families
  cover every declared input bit:
    nb     native bridge: 4 modes x native_ok 2 x 5 native results x
           5 python results (payload alphabet {0,1}) -> 200 vectors;
    rt     route token x gate class: 10 x 4 -> 40 vectors (each face
           packs verdict + forbids_all + the four allows bits);
    rp     PRM close: 3 task kinds x caller flag 2 x caller admit 2 x
           independent-ok 2 -> 24 vectors;
    fi     fire gate: the eight booleans -> 2**8 = 256 vectors (the face
           packs verdict, code, exit rc and the receipt bit);
    pu/mb  preflight work units (2 x 2) and missing-baseline cases
           (2 x 1) -> 6 vectors;
    ne     Require edge normalization: 3 modifiers x 4 edges x 3 modifiers -> 12;
    cy     3-node cycle detection: every directed graph over the six
           non-loop edges -> 2**6 = 64 vectors;
    me     exact name matching: target fixed, entry list over the
           3-name alphabet -> 8 vectors;
    dc     masked-body declaration gate: qed 2 x masked-token subset 4 x
           comment-token subset 2 -> 16 vectors;
    se     slim-equivalence: 2**4 = 16 vectors;
    if     inflow gate: 2**6 = 64 vectors;
    gg     grading ladder: the six evidence booleans -> 2**6 = 64;
    g5     G5 alignment: 4 grades x engaged 2 x strict 2 -> 16;
  780 vectors in total.  For every vector the bridge generates one chk
  lemma (the kernel re-proves the Python-predicted outcome constructor
  by reflexivity, so any Python-vs-model divergence fails the compile
  loud, naming the lemma) and one out lemma (an idtac print of the
  decimal bridge face), the same shape the coq-verify Proof 2b driver
  uses.  The capture is then classified and compared against the Python
  layer; the output is the bridge-mode label line plus one JSON line
  {"vectors": N, "matched": M, "mismatches": [...]}.
Interface.  CLI only.  Default run: read the capture file
  coq_compute_output.txt beside this script (the coq-verify Proof 2b-b
  artifact; --coq-file overrides) and compare; a missing capture is the
  honest coq_file_absent class on every row.  --capture-run is the
  self-contained form: copy the five model modules into a work
  directory (default a fresh tempfile directory, never the repo tree),
  compile them and the generated driver with the pinned coqc.exe,
  classify the capture and compare.  --coqc PATH overrides the pinned
  binary.  --work-dir DIR pins the work directory; --emit-capture PATH
  additionally writes the classified capture text.  --selftest runs the
  offline legs (registry shape guards, theorem-backed golden rows for
  every family, capture classifier negative controls, a corrupted-row
  comparator bite, the real-coqc minimal compile leg over the one-line
  statement "Theorem st_ok : True." with the .vo magic anchor, and the
  bad-coqc negative controls: an injected failing binary must be
  reported red by the compile leg) and exits 0 green / 2 red, fail
  loud - with a bad coqc injected through --coqc the positive compile
  leg itself fails and the selftest exits non-zero.  Compile children
  spawn with CREATE_NEW_PROCESS_GROUP and on timeout die by tree-kill
  taskkill /F /T with a bounded 60-second second drain (the orphan
  grandchild pipe deadlock law).
Dependencies.  Python 3 standard library only; the pinned Rocq 9.3.0
  binaries for the compile legs.  The decision layer below is the
  reference Python face of the five models shared with lane A packages
  A-2/A-3 (grading alignment and route/split audit runtimes).
Exit-codes.  --selftest: 0 all legs green / 2 any leg red (fail loud).
  Default and --capture-run: 0 zero mismatches / 1 mismatches (red is
  data) / 2 fail-loud structural stop (compile red, capture drift,
  unreadable file).
"""
import argparse
import itertools
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

PROG = "gov_gates_diff_bridge"

REPO_ROOT = os.path.dirname(os.path.dirname(
    os.path.dirname(os.path.abspath(__file__))))
GOV_DIR = os.path.join(REPO_ROOT, "verified", "gov_gates")
COQC_DEFAULT = ("D:/ComplexAnalysis/attn/ocaml_work_20261101/opam-root/"
                "default/bin/coqc.exe")
COQ_FILE_DEFAULT = os.path.join(
    os.path.dirname(os.path.abspath(__file__)), "coq_compute_output.txt")

SCHEMA = "rocqwash-gov-gates-diff-bridge/1"
STANDARDS = {
    "constructivity_redline": ("zero Admitted/Axiom/Parameter/Abort/"
                               "Classical/vm_cast_no_check/float"),
    "coq_model": ["verified/gov_gates/native_bridge_gate.v",
                  "verified/gov_gates/route_prm_gate.v",
                  "verified/gov_gates/fire_preflight_gate.v",
                  "verified/gov_gates/split_conservation_gate.v",
                  "verified/gov_gates/grade_g5_alignment.v"],
    "enumeration": ("nb 200; rt 40; rp 24; fi 256; pu 4; mb 2; ne 6; "
                    "cy 64; me 8; dc 16; se 16; inf 64; gg 64; g5 16; "
                    "total 786 vectors, full bounded-input coverage"),
}
EXPECTED_VECTORS = 786
VO_MAGIC = "436f7121000160bc"

# Proof-4 mode annotation (dual-mode discipline: the output line carries
# an explicit mode label; the verdict is contract-level evidence, never
# a theorem).  The word face "bridge-mode" is the CI gate anchor.
BRIDGE_MODE_LABEL = ("bridge-mode: differential-full-enumeration-comparison "
                     "(contract-level evidence, not a theorem)")

ROW_RE = re.compile(r"\A([a-z]+)(\d+) = (\d+)\Z")
NATIVE_RESULT_RE = re.compile(r"\A\s*=\s*.+?\s*:")
FACE_GRAMMAR_RE = re.compile(r"\A[0-9]+\Z")

MODEL_MODULES = ("native_bridge_gate", "route_prm_gate",
                 "fire_preflight_gate", "split_conservation_gate",
                 "grade_g5_alignment")


# ------------------------------------------------------------------
# Decision layer: the reference Python face of the five models,
# mirroring the five .v modules statement for statement.
# ------------------------------------------------------------------

# engine_res: ("EOk", v) | ("ESemanticErr", c) | ("ENativeFault", None);
# bridge_out: ("accept", v) | ("refuse", c).  The decimal face of a
# bridge outcome packs the accept bit times 1000 plus the carried code.

def py_to_out(r):
    kind, val = r
    if kind == "EOk":
        return ("accept", val)
    if kind == "ESemanticErr":
        return ("refuse", val)
    return ("refuse", 44)


def run_bridge(mode, nok, nat_res, py_res):
    if mode == "MOff":
        return py_to_out(py_res)
    if mode == "MAuto":
        if not nok:
            return py_to_out(py_res)
        if nat_res[0] == "EOk":
            return ("accept", nat_res[1])
        if nat_res[0] == "ESemanticErr":
            return ("refuse", nat_res[1])
        return py_to_out(py_res)
    if mode == "MShadow":
        if not nok:
            return ("refuse", 40)
        if nat_res[0] == "ENativeFault":
            return ("refuse", 42)
        if res_eqb(nat_res, py_res):
            return ("refuse", nat_res[1]) if nat_res[0] == "ESemanticErr" \
                else ("accept", nat_res[1])
        return ("refuse", 41)
    # MRequired
    if not nok or nat_res[0] == "ENativeFault":
        return ("refuse", 43)
    if nat_res[0] == "EOk":
        return ("accept", nat_res[1])
    return ("refuse", nat_res[1])


def res_eqb(a, b):
    if a[0] != b[0]:
        return False
    return a[0] == "ENativeFault" or a[1] == b[1]


def face_of_out(out):
    kind, val = out
    return (1000 if kind == "accept" else 0) + val


ROUTE_TOKENS = ("DRefuseUsage", "DRefuseN0", "DExtractFilterA",
                "DPrintBlockPrune", "DGreenFreeze", "DAlgoSwitch",
                "DNoCutNoSplit", "DInsufficient", "DLeafify",
                "DNormalGate")
GATE_CLASSES = ("GC_Leafify", "GC_ExtractFilterA", "GC_AlgoSwitch",
                "GC_VerifyFour")


def route_verdict_of(d):
    return 1 if d in ("DRefuseUsage", "DRefuseN0", "DInsufficient") else 0


def forbids_all(d):
    return d in ("DRefuseUsage", "DRefuseN0", "DInsufficient")


def forbids_split(d):
    return d in ("DExtractFilterA", "DPrintBlockPrune", "DNoCutNoSplit",
                 "DGreenFreeze", "DRefuseUsage", "DRefuseN0",
                 "DInsufficient")


def allows_class(d, c):
    if forbids_all(d):
        return False
    if c == "GC_VerifyFour":
        return True
    if c == "GC_Leafify":
        return not forbids_split(d)
    if c == "GC_ExtractFilterA":
        return d != "DLeafify"
    return True  # GC_AlgoSwitch


def face_of_route_row(d):
    bits = sum((1 if allows_class(d, c) else 0) << i
               for i, c in enumerate(GATE_CLASSES))
    return route_verdict_of(d) + 2 * (1 if forbids_all(d) else 0) + 4 * bits


TASK_KINDS = ("TKTheoremProof", "TKLeafifyForge", "TKDocEdit")


def gate_applicable(k):
    return k != "TKDocEdit"


def close_decision(k, caller_flag, caller_admit, indep_ok):
    if gate_applicable(k):
        return 0 if (indep_ok and caller_admit) else 1
    return 0 if caller_admit else 1


FIRE_FV = ("FV_Allow", "FV_DomainRefusal", "FV_UsageRefusal")
FIRE_CODE = ("F_OK", "F_NotAuthorized", "F_ReceiptMissing",
             "F_ReceiptStale", "F_AnchorDrift", "F_UsageError")


def fire_gate(m, r_p, schema_ok, seat_ok, prior_ok, branch_ok,
              anchors_ok, c):
    """Return (fv_idx, code_idx, rc, receipt) mirroring fire_gate."""
    if not c or not m:
        return (2, 5, 2, False)
    if not r_p or not schema_ok or not seat_ok:
        return (1, 1, 1, True)
    if not prior_ok:
        return (1, 2, 1, True)
    if not branch_ok:
        return (1, 3, 1, True)
    if not anchors_ok:
        return (1, 4, 1, True)
    return (0, 0, 0, True)


def face_of_fire(row):
    fv, code, rc, receipt = row
    return fv + 4 * code + 32 * rc + (128 if receipt else 0)


def preflight_work_units(ok, planned):
    return planned if ok else 0


def run_missing_baseline_case(present, cost):
    return (cost, 0) if present else (0, 9)


def face_of_baseline(pair):
    scan, rc = pair
    return 16 * scan + rc


def has_cycle(n_nodes, edges):
    """Mirror of the bounded reachability cycle detector."""
    for e in edges:
        if reaches(n_nodes, edges, e[1], e[0]):
            return True
    return False


def reaches(fuel, edges, u, v):
    if fuel == 0:
        return u == v
    if u == v:
        return True
    for e in edges:
        if e[0] == u and reaches(fuel - 1, edges, e[1], v):
            return True
    return False


def mem_exact(target, entries):
    return target in entries


def contains_token(tok, tokens):
    return tok in tokens


def decl_clean_closed(qed, masked_tokens, _comment_tokens):
    return qed and not contains_token(99, masked_tokens)


def slim_equiv_ok(pin, hash_ok, heads, witness):
    return pin and hash_ok and heads and witness


def inflow_gate(receipt_file, receipt_green, consumers_file,
                consumers_valid, registry_ok, split_clean):
    return (receipt_file and receipt_green and consumers_file
            and consumers_valid and registry_ok and split_clean)


def grade_t_ev(ev):
    ind, destr, rge2, rhit, lpair, ac = ev
    if ind or destr:
        return 2  # GT
    if rge2 and rhit:
        return 2
    if lpair or ac:
        return 2
    return 3  # GU


def g5_hard_red(grade, engaged, strict):
    if engaged:
        return False
    if grade == 2:  # GT
        return True
    return strict


# ------------------------------------------------------------------
# Vector registry: the deterministic full enumeration.  Each entry is
# (id, family, args, kwargs, expected face); the empty kwargs slot
# keeps the five-field registry shape shared with the other lanes.
# ------------------------------------------------------------------

NB_MODES = ("MOff", "MAuto", "MShadow", "MRequired")
NB_RES = (("EOk", 0), ("EOk", 1), ("ESemanticErr", 0),
          ("ESemanticErr", 1), ("ENativeFault", None))
CY_EDGES = ((0, 1), (0, 2), (1, 0), (1, 2), (2, 0), (2, 1))
MEM_NAMES = ("FooBar", "Foo", "FooBaz")
DC_MASKED = ((), (97,), (99,), (97, 99))
GRADE_EV_KEYS = ("has_ind", "has_destruct", "rewrite_ge2",
                 "rewrite_hits_ref", "lemma_apply_pair",
                 "assert_contradiction")


def _nb_coq_res(res):
    kind, val = res
    return kind if val is None else "%s %d" % (kind, val)


def build_vectors():
    vectors = []

    def add(fid, family, args, face):
        # faces are decimal strings: the capture grammar and the
        # comparator are string-based end to end (no int/str drift).
        vectors.append((fid, family, args, {}, str(face)))

    idx = 0
    for mode, nok in itertools.product(
            NB_MODES, (False, True)):
        for nat_res, py_res in itertools.product(NB_RES, NB_RES):
            out = run_bridge(mode, nok, nat_res, py_res)
            add("nb%d" % idx, "nb", (mode, nok, nat_res, py_res),
                face_of_out(out))
            idx += 1
    idx = 0
    for d, c in itertools.product(ROUTE_TOKENS, GATE_CLASSES):
        add("rt%d" % idx, "rt", (d, c), face_of_route_row(d))
        idx += 1
    idx = 0
    for k, cf, ca, iok in itertools.product(
            TASK_KINDS, (False, True), (False, True), (False, True)):
        add("rp%d" % idx, "rp", (k, cf, ca, iok),
            close_decision(k, cf, ca, iok))
        idx += 1
    idx = 0
    for bits in itertools.product((False, True), repeat=8):
        row = fire_gate(*bits)
        add("fi%d" % idx, "fi", bits, face_of_fire(row))
        idx += 1
    idx = 0
    for ok, planned in itertools.product((False, True), (0, 3)):
        add("pu%d" % idx, "pu", (ok, planned),
            preflight_work_units(ok, planned))
        idx += 1
    for present in (False, True):
        add("pu%d" % idx, "mb", (present, 5),
            face_of_baseline(run_missing_baseline_case(present, 5)))
        idx += 1
    idx = 0
    for m, src, dst in itertools.product(
            ("RImport", "RExport", "RBare"), (0, 1), (1, 2)):
        add("ne%d" % idx, "ne", (m, src, dst), 16 * src + dst)
        idx += 1
    idx = 0
    for mask in range(64):
        edges = [CY_EDGES[i] for i in range(6) if mask & (1 << i)]
        add("cy%d" % idx, "cy", (3, tuple(edges)),
            1 if has_cycle(3, edges) else 0)
        idx += 1
    idx = 0
    for sub in range(8):
        entries = [MEM_NAMES[i] for i in range(3) if sub & (1 << i)]
        add("me%d" % idx, "me", ("Foo", tuple(entries)),
            1 if mem_exact("Foo", entries) else 0)
        idx += 1
    idx = 0
    for qed, masked, cmts in itertools.product(
            (False, True), DC_MASKED, ((88,), ())):
        add("dc%d" % idx, "dc", (qed, masked, cmts),
            1 if decl_clean_closed(qed, masked, cmts) else 0)
        idx += 1
    idx = 0
    for pin, hsh, heads, wit in itertools.product(
            (False, True), repeat=4):
        add("se%d" % idx, "se", (pin, hsh, heads, wit),
            1 if slim_equiv_ok(pin, hsh, heads, wit) else 0)
        idx += 1
    idx = 0
    for bits in itertools.product((False, True), repeat=6):
        add("if%d" % idx, "inf", bits,
            1 if inflow_gate(*bits) else 0)
        idx += 1
    idx = 0
    for ev in itertools.product((False, True), repeat=6):
        add("gg%d" % idx, "gg", ev, grade_t_ev(ev))
        idx += 1
    idx = 0
    for grade, engaged, strict in itertools.product(
            (0, 1, 2, 3), (False, True), (False, True)):
        add("g5%d" % idx, "g5", (grade, engaged, strict),
            1 if g5_hard_red(grade, engaged, strict) else 0)
        idx += 1
    return tuple(vectors)


VECTORS = build_vectors()
EXPECTED_FACE_BY_ID = dict((vector[0], vector[4]) for vector in VECTORS)
WHITELIST = {}  # full bounded enumeration: no registered divergence rows


# ------------------------------------------------------------------
# Coq-side term faces: one kernel-checked equality per vector, the
# single source of truth also consumed by the coq-verify capture step.
# ------------------------------------------------------------------

def _bool_term(v):
    return "true" if v else "false"


def _nat_list(nums):
    return "[" + ";".join(str(n) for n in nums) + "]"


def _edge_list(edges):
    return "[" + ";".join("(%d,%d)" % (u, v) for u, v in edges) + "]"


def _str_list(names):
    return "[" + ";".join('"%s"' % n for n in names) + "]"


def _fire_row_term(bits):
    fv, code, rc, receipt = fire_gate(*bits)
    return "mkFireOut %s %s %d %s" % (
        FIRE_FV[fv], FIRE_CODE[code], rc, _bool_term(receipt))


def chk_term_of(vec):
    vid, family, args, _kwargs, _face = vec
    if family == "nb":
        mode, nok, nat_res, py_res = args
        out = run_bridge(mode, nok, nat_res, py_res)
        kind, val = out
        rhs = "%s %d" % ("BAccept" if kind == "accept" else "BRefuse", val)
        return "run_bridge %s %s (%s) (%s) = %s" % (
            mode, _bool_term(nok), _nb_coq_res(nat_res),
            _nb_coq_res(py_res), rhs)
    if family == "rt":
        d, c = args
        # one tuple equality per vector: reflexivity proves it (the
        # shared coq-verify driver step keeps its bare-reflexivity
        # proof line, so no conjunction face is needed)
        lhs = ["route_verdict_of %s" % d,
               "forbids_all %s" % d]
        lhs += ["allows_class %s %s" % (d, gc) for gc in GATE_CLASSES]
        rhs_terms = ["GPass" if route_verdict_of(d) == 0 else "GRed",
                     _bool_term(forbids_all(d))]
        rhs_terms += [_bool_term(allows_class(d, gc))
                      for gc in GATE_CLASSES]
        return "(%s) = (%s)" % (", ".join(lhs), ", ".join(rhs_terms))
    if family == "rp":
        k, cf, ca, iok = args
        rhs = "CAdmit" if close_decision(k, cf, ca, iok) == 0 \
            else "CNotAdmit"
        return "close_decision %s %s %s %s = %s" % (
            k, _bool_term(cf), _bool_term(ca), _bool_term(iok), rhs)
    if family == "fi":
        return "fire_gate %s = %s" % (
            " ".join(_bool_term(b) for b in args), _fire_row_term(args))
    if family == "pu":
        ok, planned = args
        return "preflight_work_units %s %d = %d" % (
            _bool_term(ok), planned, preflight_work_units(ok, planned))
    if family == "mb":
        present, cost = args
        scan, rc = run_missing_baseline_case(present, cost)
        return "run_missing_baseline_case %s %d = (%d,%d)" % (
            _bool_term(present), cost, scan, rc)
    if family == "ne":
        m, src, dst = args
        return "norm_edge %d %d %s = (%d,%d)" % (src, dst, m, src, dst)
    if family == "cy":
        n_nodes, edges = args
        return "has_cycle %d %s = %s" % (
            n_nodes, _edge_list(edges),
            _bool_term(has_cycle(n_nodes, edges)))
    if family == "me":
        target, entries = args
        return 'mem_exact "%s" %s = %s' % (
            target, _str_list(entries),
            _bool_term(mem_exact(target, entries)))
    if family == "dc":
        qed, masked, cmts = args
        return "decl_clean_closed (mkDecl %s %s) %s = %s" % (
            _bool_term(qed), _nat_list(masked), _nat_list(cmts),
            _bool_term(decl_clean_closed(qed, masked, cmts)))
    if family == "se":
        pin, hsh, heads, wit = args
        return "slim_equiv_ok %s = %s" % (
            " ".join(_bool_term(b) for b in args),
            _bool_term(slim_equiv_ok(pin, hsh, heads, wit)))
    if family == "inf":
        return "inflow_gate %s = %s" % (
            " ".join(_bool_term(b) for b in args),
            _bool_term(inflow_gate(*args)))
    if family == "gg":
        ev = args
        grade = grade_t_ev(ev)
        rhs = ("GT" if grade == 2 else "GU")
        record = "mkEv " + " ".join(_bool_term(b) for b in ev)
        return "grade_t_ev (%s) = %s" % (record, rhs)
    # g5
    grade, engaged, strict = args
    grade_name = ("GC", "GM", "GT", "GU")[grade]
    return "g5_hard_red %s %s %s = %s" % (
        grade_name, _bool_term(engaged), _bool_term(strict),
        _bool_term(g5_hard_red(grade, engaged, strict)))


def generate_driver(vectors):
    """Driver text: per vector one kernel-checked chk lemma and one out
    lemma printing the decimal bridge face."""
    lines = [
        "(* ================================================================",
        "   gov_gates vector_driver.v - generated by",
        "   verified/gov_gates/diff_bridge.py (not a tracked repo file).",
        "   For every vector the kernel first re-proves the",
        "   Python-predicted outcome (chk reflexivity), then the out",
        "   lemma prints the bridge-grammar line.",
        "   ================================================================ *)",
        "From Stdlib Require Import List String.",
        "Import ListNotations.",
    ]
    lines += ["Require Import %s." % m for m in MODEL_MODULES]
    lines.append("Local Open Scope string_scope.")
    # the coq-verify shared driver header imports QArith, whose Q
    # scope would otherwise capture the bare nat numerals of the chk
    # terms; reopening nat_scope keeps both driver shapes identical
    lines.append("Local Open Scope nat_scope.")
    lines.append("")
    for vec in vectors:
        vid = vec[0]
        safe = vid.replace("-", "_")
        lines.append("Lemma chk_%s : %s." % (safe, chk_term_of(vec)))
        lines.append("Proof. reflexivity. Qed.")
        lines.append("Lemma out_%s : True." % safe)
        lines.append('Proof. idtac "%s = %s". exact I. Qed.'
                     % (vid, vec[4]))
        lines.append("")
    return "\n".join(lines)


def golden_coq_text():
    """Registered golden output (selftest positive-control fixture)."""
    lines = ["# golden coq_compute.out fixture (selftest positive control)"]
    for vector_id, _f, _a, _k, face in VECTORS:
        lines.append("%s = %s" % (vector_id, face))
    return "\n".join(lines) + "\n"


def classify_capture_text(text):
    """Capture text -> (faces, anomalies); names the empty-artifact and
    raw-dump red faces precisely (both are data, never silent)."""
    if not text.strip():
        return {}, [{"id": "<capture>", "py": None, "coq": None,
                     "reason": "coq_capture_empty"}]
    faces, anomalies = {}, []
    for lineno, raw in enumerate(text.splitlines(), 1):
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        m = ROW_RE.match(line)
        if not m:
            anomalies.append({"id": "<line %d>" % lineno, "py": None,
                              "coq": line, "reason": "malformed_face"})
            continue
        vid = m.group(1) + m.group(2)
        if vid in faces:
            anomalies.append({"id": vid, "py": None, "coq": line,
                              "reason": "duplicate_id"})
            continue
        if not FACE_GRAMMAR_RE.match(m.group(3)):
            faces[vid] = None
            continue
        faces[vid] = m.group(3)
    content = [ln.strip() for ln in text.splitlines()
               if ln.strip() and not ln.strip().startswith("#")]
    if not faces and content and all(
            NATIVE_RESULT_RE.match(ln) for ln in content):
        anomalies = [{"id": "<capture>", "py": None, "coq": content[0],
                      "reason": "raw_compute_dump_detected"}]
    return faces, anomalies


def compare(faces, anomalies, coq_file_present):
    """Pure comparator: registry faces vs Coq faces -> verdict dict.
    Equal inputs give an equal verdict (no wall clock, no randomness,
    no float comparison: every check is decimal equality)."""
    mismatches = list(anomalies)
    matched = 0
    for vector_id, _f, _a, _k, expected in VECTORS:
        if vector_id not in faces:
            reason = ("coq_file_absent" if not coq_file_present
                      else "coq_id_missing")
            mismatches.append({"id": vector_id, "py": expected,
                               "coq": None, "reason": reason})
            continue
        coq_face = faces[vector_id]
        if coq_face is None:
            mismatches.append({"id": vector_id, "py": expected,
                               "coq": None, "reason": "malformed_face"})
        elif coq_face != expected:
            mismatches.append({"id": vector_id, "py": expected,
                               "coq": coq_face, "reason": "face_divergent"})
        else:
            matched += 1
    extra_ids = set(faces)
    for vector in VECTORS:
        extra_ids.discard(vector[0])
    for extra_id in sorted(extra_ids):
        mismatches.append({"id": extra_id, "py": None,
                           "coq": faces[extra_id],
                           "reason": "unknown_coq_id"})
    return {"vectors": len(VECTORS), "matched": matched,
            "mismatches": mismatches}


def verdict_line(verdict):
    """Single-line JSON with the fixed key order (vectors, matched,
    mismatches)."""
    return json.dumps({"schema": SCHEMA,
                       "vectors": verdict["vectors"],
                       "matched": verdict["matched"],
                       "mismatches": verdict["mismatches"]},
                      separators=(",", ":"))


# ------------------------------------------------------------------
# D-5-law-cured compile spawn: Popen with CREATE_NEW_PROCESS_GROUP, a
# timeout, tree-kill on expiry, and a bounded second drain.  The DLL
# search path is derived from the coqc location (a bare opam spawn
# loses the mingw dirs and dies with 0xC0000135).
# ------------------------------------------------------------------

CREATE_NEW_PROCESS_GROUP = 0x00000200 if os.name == "nt" else 0


def opam_mingw_bins(coqc_path):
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
    env = dict(os.environ)
    extra = opam_mingw_bins(coqc)
    if extra:
        env["PATH"] = ";".join(extra) + ";" + env.get("PATH", "")
    try:
        proc = subprocess.Popen(
            [coqc] + args, cwd=cwd, stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            creationflags=CREATE_NEW_PROCESS_GROUP, env=env)
    except OSError as exc:
        return 127, "", "spawn failed: %s" % (exc,)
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


def read_vo_magic(vo_path):
    with open(vo_path, "rb") as fh:
        return fh.read(8).hex()


MINIMAL_THEOREM_LINE = "Theorem st_ok : True. Proof. exact I. Qed."


def compile_leg_minimal(coqc, work_dir):
    """The real-coqc minimal compile leg: the one-line statement
    "Theorem st_ok : True." must compile green and stamp the 9.3 .vo
    magic.  Returns (ok, detail); a bad injected coqc is reported red
    here, never swallowed."""
    src = os.path.join(work_dir, "st_ok.v")
    with open(src, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(MINIMAL_THEOREM_LINE + "\n")
    rc, out, err = run_coqc(
        coqc, ["-native-compiler", "no", "-q", "-Q", work_dir, "", src],
        work_dir, timeout_s=300)
    if rc != 0:
        return False, "coqc rc=%d %s" % (rc, err[-400:])
    vo = os.path.join(work_dir, "st_ok.vo")
    if not os.path.isfile(vo):
        return False, "no .vo produced"
    magic = read_vo_magic(vo)
    if magic != VO_MAGIC:
        return False, ".vo magic %s != %s" % (magic, VO_MAGIC)
    return True, "st_ok compiled, magic %s" % magic


def run_capture(args):
    """Self-contained form: compile the five models and the generated
    full-enumeration driver in a work directory, then compare."""
    coqc = args.coqc
    work = args.work_dir or tempfile.mkdtemp(prefix="rwgov-gates-bridge-")
    os.makedirs(work, exist_ok=True)
    if len(VECTORS) != EXPECTED_VECTORS:
        raise SystemExit("%s: registry drift %d != %d - fail loud"
                         % (PROG, len(VECTORS), EXPECTED_VECTORS))
    build_dir = os.path.join(work, "model_build")
    os.makedirs(build_dir, exist_ok=True)
    for mod in MODEL_MODULES:
        src_path = os.path.join(GOV_DIR, mod + ".v")
        if not os.path.isfile(src_path):
            raise SystemExit("%s: model source absent: %s - fail loud"
                             % (PROG, src_path))
        shutil.copyfile(src_path, os.path.join(build_dir, mod + ".v"))
    capture = []
    for mod in MODEL_MODULES:
        rc, out, err = run_coqc(
            coqc, ["-native-compiler", "no", "-q", "-Q", build_dir, "",
                   os.path.join(build_dir, mod + ".v")], build_dir)
        if rc != 0:
            raise SystemExit("%s: model compile red rc=%d %s - fail loud"
                             % (PROG, rc, err[-2000:]))
        capture.append("# === compute capture %s.v ===\n" % mod)
        capture.append("".join("# %s\n" % ln for ln in out.splitlines()))
    driver_path = os.path.join(build_dir, "vector_driver.v")
    with open(driver_path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(generate_driver(VECTORS))
    rc, out, err = run_coqc(
        coqc, ["-native-compiler", "no", "-q", "-Q", build_dir, "",
               driver_path], build_dir, timeout_s=1200)
    if rc != 0:
        raise SystemExit("%s: driver compile red rc=%d %s - fail loud "
                         "(a chk lemma disagreement is a live "
                         "Python-vs-kernel divergence)"
                         % (PROG, rc, err[-2000:]))
    capture.append("# === compute capture vector_driver.v ===\n")
    capture.append(out)
    capture_text = "".join(capture)
    if args.emit_capture:
        with open(args.emit_capture, "w", encoding="utf-8",
                  newline="\n") as fh:
            fh.write(capture_text)
    faces, anomalies = classify_capture_text(capture_text)
    verdict = compare(faces, anomalies, True)
    return emit_verdict(verdict)


def run_compare_file(coq_file):
    """CI form: compare the Proof 2b-b capture file against the
    registry (a missing capture is the honest per-row class)."""
    if os.path.exists(coq_file):
        with open(coq_file, "r", encoding="utf-8") as fh:
            text = fh.read()
        faces, anomalies = classify_capture_text(text)
        present = True
    else:
        faces, anomalies, present = {}, [], False
    verdict = compare(faces, anomalies, present)
    return emit_verdict(verdict)


def emit_verdict(verdict):
    sys.stdout.write(BRIDGE_MODE_LABEL + "\n")
    sys.stdout.write(verdict_line(verdict) + "\n")
    return 0 if not verdict["mismatches"] else 1


# ------------------------------------------------------------------
# Selftest: offline legs + the real-coqc minimal compile leg + the
# bad-coqc negative controls.
# ------------------------------------------------------------------

def selftest(coqc):
    failures = []

    def expect(label, got, want):
        if got != want:
            failures.append("%s: got %r want %r" % (label, got, want))

    # Leg 1: registry shape guards.
    expect("registry count", len(VECTORS), EXPECTED_VECTORS)
    expect("registry ids unique",
           len(set(v[0] for v in VECTORS)), EXPECTED_VECTORS)
    expect("family counts", [sum(1 for v in VECTORS if v[1] == fam)
                             for fam in ("nb", "rt", "rp", "fi", "pu",
                                         "mb", "ne", "cy", "me", "dc",
                                         "se", "inf", "gg", "g5")],
           [200, 40, 24, 256, 4, 2, 12, 64, 8, 16, 16, 64, 64, 16])
    expect("every vector has a chk term",
           all(chk_term_of(v).strip() for v in VECTORS), True)
    expect("golden rows match the registry",
           [ln for ln in golden_coq_text().splitlines()
            if not ln.startswith("#")],
           ["%s = %s" % (v[0], v[4]) for v in VECTORS])

    # Leg 2: theorem-backed golden rows (each named kernel theorem of
    # the five models, read back through the Python mirror and the
    # decimal face packing).
    expect("off_uses_python",
           face_of_out(run_bridge("MOff", False, ("EOk", 0),
                                  ("ESemanticErr", 1))), 1)
    expect("auto_load_fault_falls_back",
           face_of_out(run_bridge("MAuto", False, ("EOk", 1),
                                  ("EOk", 0))), 1000)
    expect("auto_exec_fault_falls_back",
           face_of_out(run_bridge("MAuto", True, ("ENativeFault", None),
                                  ("EOk", 0))), 1000)
    expect("auto_native_semantic_err_never_bypassed",
           face_of_out(run_bridge("MAuto", True, ("ESemanticErr", 1),
                                  ("EOk", 0))), 1)
    expect("shadow_accepts_only_when_both_ok_and_equal (equal ok pair)",
           face_of_out(run_bridge("MShadow", True, ("EOk", 1),
                                  ("EOk", 1))), 1001)
    expect("shadow_accepts_only_when_both_ok_and_equal (payload split)",
           face_of_out(run_bridge("MShadow", True, ("EOk", 0),
                                  ("EOk", 1))), 41)
    expect("shadow_divergence_refuses (sem pair)",
           face_of_out(run_bridge("MShadow", True, ("ESemanticErr", 0),
                                  ("ESemanticErr", 1))), 41)
    expect("shadow_native_fault_code42",
           face_of_out(run_bridge("MShadow", True, ("ENativeFault", None),
                                  ("EOk", 0))), 42)
    expect("shadow_unavailable_code40",
           face_of_out(run_bridge("MShadow", False, ("EOk", 0),
                                  ("EOk", 0))), 40)
    expect("required_fault_never_falls_back",
           face_of_out(run_bridge("MRequired", True, ("ENativeFault", None),
                                  ("EOk", 0))), 43)
    expect("required_load_fault_never_falls_back",
           face_of_out(run_bridge("MRequired", False, ("EOk", 0),
                                  ("EOk", 0))), 43)
    expect("insufficient_and_refusal_never_pass",
           face_of_route_row("DInsufficient") % 4, 1 + 2)
    expect("explosion_forbids_leafify (allows bit 0 clear)",
           face_of_route_row("DExtractFilterA") & 4, 0)
    expect("leafify_allows_leafify (allows bit 0 set)",
           face_of_route_row("DLeafify") & 4, 4)
    expect("leafify_denies_extract_filter (allows bit 1 clear)",
           face_of_route_row("DLeafify") & 8, 0)
    expect("caller_optin_flag_cannot_disable_managed_gate",
           [close_decision("TKTheoremProof", True, ca, iok)
            for ca in (False, True) for iok in (False, True)],
           [close_decision("TKTheoremProof", False, ca, iok)
            for ca in (False, True) for iok in (False, True)])
    expect("caller_admitted_cannot_override_independent_red",
           close_decision("TKTheoremProof", True, True, False), 1)
    expect("managed_task_never_admitted_on_missing_evidence",
           close_decision("TKLeafifyForge", False, True, False), 1)
    expect("doc_edit_not_applicable_follows_caller",
           close_decision("TKDocEdit", True, True, False), 0)
    expect("fire_allow_requires_all_conjuncts",
           face_of_fire(fire_gate(True, True, True, True, True, True,
                                  True, True)), 128)
    expect("absent_fire_request_is_domain_refusal_not_usage2",
           face_of_fire(fire_gate(True, False, True, True, True, True,
                                  True, True)), 1 + 4 + 32 + 128)
    expect("unauth_seat_is_exit1_with_receipt",
           face_of_fire(fire_gate(True, True, True, False, True, True,
                                  True, True)), 1 + 4 + 32 + 128)
    expect("anchor_drift_fire_is_domain_refusal",
           face_of_fire(fire_gate(True, True, True, True, True, True,
                                  False, True)), 1 + 16 + 32 + 128)
    expect("usage_error_never_emits_domain_receipt",
           face_of_fire(fire_gate(True, True, True, True, True, True,
                                  True, False)), 2 + 20 + 64)
    expect("invalid_preflight_spawns_zero_heavy_work",
           preflight_work_units(False, 3), 0)
    expect("missing_baseline_rc9_and_zero_scan",
           face_of_baseline(run_missing_baseline_case(False, 5)), 9)
    expect("present_baseline_keeps_scan",
           face_of_baseline(run_missing_baseline_case(True, 5)), 80)
    ne_faces = {}
    for vid, _fam, args, _kw, face in VECTORS:
        if vid.startswith("ne"):
            key = (args[1], args[2])
            ne_faces.setdefault(key, set()).add(face)
    expect("import_export_same_dependency_edge (one face per edge)",
           all(len(s) == 1 for s in ne_faces.values()), True)
    expect("ex_chain_acyclic", has_cycle(3, [(0, 1), (1, 2)]), False)
    expect("ex_2cycle_detected", has_cycle(2, [(0, 1), (1, 0)]), True)
    expect("ex_3cycle_detected",
           has_cycle(3, [(0, 1), (1, 2), (2, 0)]), True)
    expect("ex_foobar_does_not_match_foo",
           mem_exact("Foo", ["FooBar"]), False)
    expect("ex_exact_foo_matches",
           mem_exact("Foo", ["FooBar", "Foo"]), True)
    expect("admitted_in_masked_body_always_red",
           decl_clean_closed(True, (97, 99), (88,)), False)
    expect("admitted_word_in_comment_never_triggers",
           decl_clean_closed(True, (97,), (88,))
           == decl_clean_closed(True, (97,), ()), True)
    expect("absent_pin_file_refuses_slim_equiv",
           slim_equiv_ok(False, True, True, True), False)
    expect("slim_equiv_ok_implies_all_four",
           slim_equiv_ok(True, True, True, True), True)
    expect("missing_receipt_file_never_inflow",
           inflow_gate(False, True, True, True, True, True), False)
    expect("inflow_green_implies_all",
           inflow_gate(True, True, True, True, True, True), True)
    expect("hypothesis_only_rewrites_alone_never_T",
           grade_t_ev((False, False, True, False, False, False)), 3)
    expect("grade_ev_GT_positive_evidence (induction)",
           grade_t_ev((True, False, False, False, False, False)), 2)
    expect("grade_ev_GT_positive_evidence (rewrite pair)",
           grade_t_ev((False, False, True, True, False, False)), 2)
    expect("engaged_T_never_g5_hard_red", g5_hard_red(2, True, True), 0)
    expect("disengaged_T_always_g5_hard_red",
           g5_hard_red(2, False, False), 1)
    expect("c_grade_non_strict_only_note",
           g5_hard_red(0, False, False), 0)
    expect("c_grade_strict_still_red",
           g5_hard_red(0, False, True), 1)

    # Leg 3: capture classifier negative controls.
    faces, anomalies = classify_capture_text("")
    expect("empty capture", [a["reason"] for a in anomalies],
           ["coq_capture_empty"])
    dump = "= 42 : nat\n= 7 : nat\n"
    faces, anomalies = classify_capture_text(dump)
    expect("raw dump detected", [a["reason"] for a in anomalies],
           ["raw_compute_dump_detected"])
    faces, anomalies = classify_capture_text("nb0 = junk\n")
    expect("malformed face row", [a["reason"] for a in anomalies],
           ["malformed_face"])
    faces, anomalies = classify_capture_text("nb0 = 5\nnb0 = 6\n")
    expect("duplicate id row", [a["reason"] for a in anomalies],
           ["duplicate_id"])
    faces, anomalies = classify_capture_text("# only comments\n")
    expect("comment-only capture has no rows and no classifier anomaly "
           "(the compare loop catches it as missing rows)",
           (len(faces), len(anomalies)), (0, 0))

    # Leg 4: comparator bite control - one corrupted golden row.
    golden = golden_coq_text()
    lines = golden.splitlines()
    for i, ln in enumerate(lines):
        if ln.startswith("nb0 = "):
            lines[i] = "nb0 = 1234"
            break
    faces, anomalies = classify_capture_text("\n".join(lines) + "\n")
    verdict = compare(faces, anomalies, True)
    expect("corrupted-row control bites",
           any(m["id"] == "nb0" and m["reason"] == "face_divergent"
               and m["coq"] == "1234" for m in verdict["mismatches"]), True)
    expect("corrupted-row control leaves the rest green",
           verdict["matched"], len(VECTORS) - 1)
    expect("missing-file verdict honest",
           compare({}, [], False)["vectors"], len(VECTORS))
    line = verdict_line(compare({}, [], False))
    expect("verdict is single-line JSON", "\n" in line, False)
    parsed = json.loads(line)
    expect("verdict json parses and is honest",
           (isinstance(parsed, dict), parsed["matched"],
            parsed["vectors"]), (True, 0, len(VECTORS)))

    # Leg 5: the real-coqc minimal compile leg (positive control).
    work = tempfile.mkdtemp(prefix="rwgov-gates-selftest-")
    ok, detail = compile_leg_minimal(coqc, work)
    expect("minimal real-coqc compile leg (%s)" % detail, ok, True)

    # Leg 6: bad-coqc negative controls - the injected failing binary
    # must be reported red by the same leg, never swallowed.
    bad_path = os.path.join(work, "no-such-coqc.exe")
    ok, _detail = compile_leg_minimal(bad_path, work)
    expect("bad-coqc (absent path) reported red", ok, False)
    stub = os.path.join(work, "stub_coqc.exe")
    with open(stub, "wb") as fh:
        fh.write(b"not a real compiler\n")
    ok, _detail = compile_leg_minimal(stub, work)
    expect("bad-coqc (garbage binary) reported red", ok, False)

    if failures:
        sys.stderr.write("%s: selftest legs red:\n" % PROG)
        for f in failures:
            sys.stderr.write("  - %s\n" % f)
        raise SystemExit(2)
    print("PASS (%s selftest: registry shape 786 vectors + theorem-"
          "backed goldens + capture negative controls + comparator bite "
          "+ real-coqc minimal compile leg st_ok + bad-coqc negative "
          "controls)" % PROG)
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser(prog=PROG)
    ap.add_argument("--selftest", action="store_true",
                    help="offline legs + real-coqc compile legs")
    ap.add_argument("--capture-run", action="store_true",
                    help="compile models + full-enumeration driver, "
                         "then compare")
    ap.add_argument("--coqc", default=COQC_DEFAULT,
                    help="pinned coqc binary (compile legs)")
    ap.add_argument("--work-dir", default=None,
                    help="pin the compile work directory")
    ap.add_argument("--coq-file", default=COQ_FILE_DEFAULT,
                    help="capture file for the default compare form")
    ap.add_argument("--emit-capture", default=None,
                    help="write the capture text to PATH")
    args = ap.parse_args(argv)
    if args.selftest:
        return selftest(args.coqc)
    if args.capture_run:
        return run_capture(args)
    return run_compare_file(args.coq_file)


if __name__ == "__main__":
    sys.exit(main())
