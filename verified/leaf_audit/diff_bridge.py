#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""diff_bridge.py - full-enumeration differential bridge for the
leaf_audit lane (RW-UPG8-20261225 wave, lane A seat impl8-leaf).

Purpose.  Prove by total enumeration that the Python judgement core
  (the mirrors below) agrees with the kernel-evaluated Coq model
  (verified/leaf_audit/leaf_registry.v + leaf_structure.v) on every
  input of the audited feature space.  The protocol is the
  three-step closure used across this wave: (1) the Coq theorems
  prove the model properties for all inputs; (2) this bridge proves
  Python_impl(x) = CoqModel(x) for every enumerated x (4452 rows:
  2 boundaries x 2^11 split-input records plus eleven judgement-core
  families); (3) hence the Python judgement core inherits the
  kernel-verified properties under this abstraction.  Zero float,
  zero wall clock in the comparator, stdlib only, zero network.
Interface.  CLI only.  --gen-capture (or --coq-file generation on
  demand) writes the Coq Compute capture by running the pinned coqc
  directly on a generated driver in a temp dir - never a bare
  subprocess.run(timeout=...) around an opam wrapper (the orphan
  process law D-5: direct coqc.exe + CREATE_NEW_PROCESS_GROUP +
  taskkill /F /T on the whole tree).  Default run prints the
  bridge-mode label line then exactly one JSON line
  {"vectors": N, "matched": M, "mismatches": [{id, py, coq,
  reason}]}.  Capture file: coq_compute_output.txt beside this
  script (--coq-file overrides).  Line grammar: Coq Compute blocks
  "= (<id>, <face>)" with the trailing ": <type>" continuation line
  ignored; "#" comments.  An empty capture is the named red
  coq_capture_empty; a raw coqc stdout dump with no parsable face is
  the named red raw_compute_dump_detected; an off-grammar face is a
  malformed_face row, never a silent skip.
Dependencies.  Python 3 standard library only; the pinned Rocq 9.3.0
  coqc.exe (default per the wave environment facts, overridable via
  --coqc or env ROCQWASH_LEAF_AUDIT_COQC); zero network.
Exit-codes.  --selftest: 0 all legs green / 2 leg failure (fail
  loud).  Default: 0 zero mismatches / 1 mismatches (red is data) /
  2 fail-loud structural stop (capture drift, unreadable file,
  compile failure, timeout with tree kill).
"""
import argparse
import itertools
import json
import os
import re
import subprocess
import sys
import tempfile

PROG = "leaf_audit_diff_bridge"

REPO_ROOT = os.path.dirname(os.path.dirname(
    os.path.dirname(os.path.abspath(__file__))))
LEAF_DIR = os.path.join(REPO_ROOT, "verified", "leaf_audit")
COQ_FILE_DEFAULT = os.path.join(
    os.path.dirname(os.path.abspath(__file__)), "coq_compute_output.txt")
COQC_DEFAULT = ("D:/ComplexAnalysis/attn/ocaml_work_20261101/"
                "opam-root/default/bin/coqc.exe")

MODULE_COMPILE_TIMEOUT_S = 300
DRIVER_COMPILE_TIMEOUT_S = 900

# The wave environment facts pin this coqc; the word face "bridge-mode"
# is the coq-verify CI gate anchor.
BRIDGE_MODE_LABEL = ("bridge-mode: differential-full-enumeration-"
                     "comparison (contract-level evidence, not a "
                     "theorem)")

EXPECTED_COUNT = 4452
FAMILY_COUNTS = {
    "split_verdict": 4096,
    "shell_class": 12,
    "canonical_audit": 4,
    "verbatim": 36,
    "same_layer_edge": 32,
    "registry_clean": 27,
    "has_path_sep": 40,
    "dual_tree": 16,
    "frozen_pending": 162,
    "ready_inflow": 16,
    "size_band": 7,
    "prop_stmt": 4,
}

FACE_RE = re.compile(
    r"\A(?:"
    r"SplitHardRed RC(?:ThinShell|MissingCanonical|DeferredProof|"
    r"VerbatimBroken|SameLayerEdge|RegistryResidue|LiveVoMismatch|"
    r"NonbareEntry|FrozenReverseDep|PropLeakSet)"
    r"|SplitPass [0-9]+"
    r"|true|false"
    r"|ContentLeaf|ExportChainLegal|ThinShellRed"
    r"|CanonicalPass|CanonicalHardRed"
    r"|BandIn|BandAdvisory"
    r"|StmtAdvisory|StmtHardRed"
    r")\Z")

ROW_RE = re.compile(r"\A=\s*\(([0-9]+),\s*(.+)\)\s*\Z")
# A type annotation line starts with a single colon; the list
# separator "::" at a wrapped line start must NOT be mistaken for one.
TYPE_LINE_RE = re.compile(r"\A\s*:(?!:)")
NATIVE_RESULT_RE = re.compile(r"\A\s*=\s*.+?\s*:")


class FailLoud(Exception):
    """Structural stop: the input state or the tool chain broke."""


class MalformedFace(Exception):
    """A Coq-side face text outside the documented grammar."""


# ------------------------------------------------------------------
# Python judgement-core mirrors (term-by-term mirrors of the Coq
# model in leaf_registry.v and leaf_structure.v).
# ------------------------------------------------------------------

def boundary_is_set(b):
    return b == "BSet"


def prop_stmt_verdict(b, leak):
    if leak:
        return "StmtHardRed" if boundary_is_set(b) else "StmtAdvisory"
    return "StmtAdvisory"


STATUS_NAMES = ("StatusActive", "StatusFrozenPendingRetire",
                "StatusRetired")


def registry_clean(status, count_in_order, count_in_proj):
    if status == "StatusRetired":
        return count_in_order == 0 and count_in_proj == 0
    return True


def name_listed(n, ledger):
    for m in ledger:
        if m == n:
            return True
    return False


def frozen_pending_ok(orig_referenced_by_new, leaves, order_live,
                      order_vo, proj_inner):
    if orig_referenced_by_new:
        return False
    for n in leaves:
        if not name_listed(n, order_live):
            return False
    for n in leaves:
        if not name_listed(n, order_vo):
            return False
    for n in leaves:
        if not name_listed(n, proj_inner):
            return False
    return True


def has_path_sep(chars):
    for c in chars:
        if c == 47 or c == 92:
            return True
    return False


def list_nat_eqb(a, b):
    if len(a) != len(b):
        return False
    for x, y in zip(a, b):
        if x != y:
            return False
    return True


def dual_tree_consistent(order_live, order_vo):
    return list_nat_eqb(order_live, order_vo)


def receipt_green(rc0, pa_closed, magic_ok, vo_fresher):
    return rc0 and pa_closed and magic_ok and vo_fresher


def receipts_all_green(receipts):
    for r in receipts:
        if not receipt_green(r[0], r[1], r[2], r[3]):
            return False
    return True


def ready_for_set_inflow(split_clean, gates_green, orig_registered,
                         consumers_declared):
    return (split_clean and gates_green and orig_registered
            and consumers_declared)


def shell_class_of(entities, has_export, target_has_entity):
    if entities == 0:
        if has_export:
            if target_has_entity:
                return "ExportChainLegal"
            return "ThinShellRed"
        return "ThinShellRed"
    return "ContentLeaf"


def canonical_audit_of(all_present, deferred_empty):
    if all_present:
        if deferred_empty:
            return "CanonicalPass"
        return "CanonicalHardRed"
    return "CanonicalHardRed"


def mset_count(b, blocks):
    return blocks.count(b)


def msets_equal(a, b):
    for x in a + b:
        if mset_count(x, a) != mset_count(x, b):
            return False
    return True


def verbatim_violation(orig, joined):
    return not msets_equal(orig, joined)


LEAF_ASSIGN = ((1, 0), (2, 0), (3, 1))


def layer_of(assign, v):
    for (u, d) in assign:
        if u == v:
            return d
    return 0


def same_layer_edge(assign, edges):
    for (u, v) in edges:
        if layer_of(assign, u) == layer_of(assign, v):
            return True
    return False


def size_band_verdict(pieces):
    if 4 <= pieces <= 8:
        return "BandIn"
    return "BandAdvisory"


RED_CODES = ("RCThinShell", "RCMissingCanonical", "RCDeferredProof",
             "RCVerbatimBroken", "RCSameLayerEdge", "RCRegistryResidue",
             "RCLiveVoMismatch", "RCNonbareEntry", "RCFrozenReverseDep",
             "RCPropLeakSet")

INPUT_FIELDS = ("thin_shell", "missing_canonical", "deferred_nonempty",
                "verbatim_broken", "same_layer_edge_hit",
                "registry_residue", "live_vo_mismatch",
                "nonbare_entry_hit", "frozen_reverse_dep",
                "oversize_band", "prop_stmt_leak")


def split_audit_verdict(b, bits):
    """bits: the 11 INPUT_FIELDS booleans in order (positional)."""
    (thin, missing, deferred, verbatim, samelayer, residue, livvo,
     nonbare, revdep, oversize, prop) = bits
    if thin:
        return "SplitHardRed RCThinShell"
    if missing:
        return "SplitHardRed RCMissingCanonical"
    if deferred:
        return "SplitHardRed RCDeferredProof"
    if verbatim:
        return "SplitHardRed RCVerbatimBroken"
    if samelayer:
        return "SplitHardRed RCSameLayerEdge"
    if residue:
        return "SplitHardRed RCRegistryResidue"
    if livvo:
        return "SplitHardRed RCLiveVoMismatch"
    if nonbare:
        return "SplitHardRed RCNonbareEntry"
    if revdep:
        return "SplitHardRed RCFrozenReverseDep"
    if boundary_is_set(b) and prop:
        return "SplitHardRed RCPropLeakSet"
    advisory = (1 if oversize else 0) + \
        (1 if ((not boundary_is_set(b)) and prop) else 0)
    return "SplitPass %d" % advisory


def split_verdict_code(face):
    return 0 if face.startswith("SplitPass") else 1


def bool_face(v):
    return "true" if v else "false"


# ------------------------------------------------------------------
# Row registry: the single source of truth for both the driver text
# and the comparator.  Each row is (id, python_face, coq_term).
# ------------------------------------------------------------------

def coq_list(xs):
    if not xs:
        return "nil"
    return " :: ".join(str(x) for x in xs) + " :: nil"


def coq_pair_list(pairs):
    if not pairs:
        return "nil"
    return " :: ".join("(%d, %d)" % p for p in pairs) + " :: nil"


def build_rows():
    rows = []

    # Family 1: the composed split verdict, 2 boundaries x 2^11 records.
    for b in ("BMain", "BSet"):
        for bits in itertools.product((False, True), repeat=11):
            term = ("split_audit_verdict %s (mkSplit %s)"
                    % (b, " ".join(bool_face(v) for v in bits)))
            rows.append((len(rows), split_audit_verdict(b, bits), term))

    # Family 2: shell_class_of over entities {0,1,2}.
    for e in (0, 1, 2):
        for hx in (False, True):
            for ht in (False, True):
                term = "shell_class_of %d %s %s" % (e, bool_face(hx),
                                                    bool_face(ht))
                rows.append((len(rows), shell_class_of(e, hx, ht), term))

    # Family 3: canonical_audit_of.
    for ap in (False, True):
        for de in (False, True):
            term = "canonical_audit_of %s %s" % (bool_face(ap),
                                                 bool_face(de))
            rows.append((len(rows), canonical_audit_of(ap, de), term))

    # Family 4: verbatim_violation over block-id multisets (duplicates
    # included so the multiset semantics, not set semantics, is what
    # gets compared).
    block_lists = ([], [1], [2], [1, 2], [2, 1], [1, 1])
    for orig in block_lists:
        for joined in block_lists:
            term = "verbatim_violation (%s) (%s)" % (coq_list(orig),
                                                     coq_list(joined))
            rows.append((len(rows),
                         bool_face(verbatim_violation(orig, joined)),
                         term))

    # Family 5: same_layer_edge over all edge subsets of the fixed
    # five-edge universe under the fixed Kahn assignment.
    edge_universe = [(1, 2), (2, 1), (1, 3), (2, 3), (3, 1)]
    assign_terms = coq_pair_list(LEAF_ASSIGN)
    for mask in range(32):
        edges = [e for i, e in enumerate(edge_universe) if mask >> i & 1]
        term = ("same_layer_edge (%s) (%s)"
                % (assign_terms, coq_pair_list(edges)))
        rows.append((len(rows),
                     bool_face(same_layer_edge(LEAF_ASSIGN, edges)),
                     term))

    # Family 6: registry_clean over status x counts {0,1,2}.
    for status in STATUS_NAMES:
        for co in (0, 1, 2):
            for cp in (0, 1, 2):
                term = "registry_clean %s %d %d" % (status, co, cp)
                rows.append((len(rows),
                             bool_face(registry_clean(status, co, cp)),
                             term))

    # Family 7: has_path_sep over the separator/digit alphabet,
    # lengths 0..3.
    for length in range(4):
        for chars in itertools.product((47, 92, 97), repeat=length):
            term = "has_path_sep (%s)" % coq_list(list(chars))
            rows.append((len(rows),
                         bool_face(has_path_sep(list(chars))), term))

    # Family 8: dual_tree_consistent over the four-ledger grid.
    ledgers = ([], [1], [2], [1, 2])
    for live in ledgers:
        for vo in ledgers:
            term = "dual_tree_consistent (%s) (%s)" % (coq_list(live),
                                                       coq_list(vo))
            rows.append((len(rows),
                         bool_face(dual_tree_consistent(live, vo)),
                         term))

    # Family 9: frozen_pending_ok over the reverse-dependency bit, the
    # leaf-name set, and the three ledgers.
    leaf_sets = ([], [1], [2])
    ledgers3 = ([], [1], [1, 2])
    for rd in (False, True):
        for leaves in leaf_sets:
            for ol in ledgers3:
                for ov in ledgers3:
                    for pj in ledgers3:
                        term = ("frozen_pending_ok %s (%s) (%s) (%s) (%s)"
                                % (bool_face(rd), coq_list(leaves),
                                   coq_list(ol), coq_list(ov),
                                   coq_list(pj)))
                        rows.append((len(rows),
                                     bool_face(frozen_pending_ok(
                                         rd, leaves, ol, ov, pj)),
                                     term))

    # Family 10: ready_for_set_inflow over the four conjuncts.
    for bits in itertools.product((False, True), repeat=4):
        term = "ready_for_set_inflow %s" % " ".join(
            bool_face(v) for v in bits)
        rows.append((len(rows),
                     bool_face(ready_for_set_inflow(*bits)), term))

    # Family 11: size_band_verdict over the band boundary neighborhood.
    for pieces in (0, 3, 4, 5, 8, 9, 12):
        term = "size_band_verdict %d" % pieces
        rows.append((len(rows), size_band_verdict(pieces), term))

    # Family 12: prop_stmt_verdict over boundary x leak.
    for b in ("BMain", "BSet"):
        for leak in (False, True):
            term = "prop_stmt_verdict %s %s" % (b, bool_face(leak))
            rows.append((len(rows), prop_stmt_verdict(b, leak), term))

    return rows


ROWS = build_rows()
EXPECTED_FACE_BY_ID = dict((r[0], r[1]) for r in ROWS)


# ------------------------------------------------------------------
# Capture generation (the D-5 process-tree-guarded coqc path).
# ------------------------------------------------------------------

def run_with_tree_timeout(cmd, timeout_s, what):
    """Run cmd with the whole process tree killed on timeout (the
    orphan-process law D-5: never a bare subprocess.run(timeout=...)
    around an opam wrapper; direct exe + CREATE_NEW_PROCESS_GROUP +
    taskkill /F /T /PID)."""
    flags = getattr(subprocess, "CREATE_NEW_PROCESS_GROUP", 0)
    try:
        proc = subprocess.Popen(cmd, stdout=subprocess.PIPE,
                                stderr=subprocess.PIPE,
                                creationflags=flags)
    except OSError as exc:
        raise FailLoud("%s cannot spawn %r: %s" % (what, cmd[0], exc))
    try:
        out, err = proc.communicate(timeout=timeout_s)
    except subprocess.TimeoutExpired:
        if os.name == "nt":
            subprocess.run(["taskkill", "/F", "/T", "/PID",
                            str(proc.pid)], capture_output=True)
        else:
            proc.kill()
        proc.communicate()
        raise FailLoud("%s exceeded the %ds cap; the whole process tree "
                       "(pid %d) was killed per the D-5 orphan-process "
                       "law" % (what, timeout_s, proc.pid))
    return proc.returncode, out.decode("utf-8", "replace"), \
        err.decode("utf-8", "replace")


def resolve_coqc(arg):
    if arg:
        path = arg
    else:
        path = os.environ.get("ROCQWASH_LEAF_AUDIT_COQC", COQC_DEFAULT)
    if not os.path.isfile(path):
        raise FailLoud("pinned coqc not found at %r (pass --coqc or set "
                       "ROCQWASH_LEAF_AUDIT_COQC)" % (path,))
    return path


def vo_fresher_than(v_path, vo_path):
    """True when the .vo is present and not older than the .v source."""
    if not os.path.exists(vo_path):
        return False
    return os.path.getmtime(vo_path) >= os.path.getmtime(v_path)


def ensure_module_vo(coqc, module):
    v_path = os.path.join(LEAF_DIR, module + ".v")
    vo_path = os.path.join(LEAF_DIR, module + ".vo")
    if vo_fresher_than(v_path, vo_path):
        return
    rc, out, err = run_with_tree_timeout(
        [coqc, "-native-compiler", "no", "-q", "-Q", LEAF_DIR, "",
         v_path], MODULE_COMPILE_TIMEOUT_S, "compile %s" % module)
    if rc != 0:
        raise FailLoud("compile %s failed rc=%d stderr=%r"
                       % (module, rc, err[-2000:]))


BATCH_SIZE = 50


def family_segments():
    """Contiguous (start, end) row ranges, one per family, in build
    order - a batch list must never mix families or the paired rows
    lose their common type."""
    segments, start = [], 0
    for _family, count in FAMILY_COUNTS.items():
        segments.append((start, start + count))
        start += count
    if start != len(ROWS):
        raise FailLoud("family counts sum %d != registry %d"
                       % (start, len(ROWS)))
    return segments


def driver_text():
    """Batched driver: within each family, Definitions of ~50-row
    (id, term) lists, then one Compute per batch - ~180 vernac commands
    instead of 4452 separate Compute commands (the per-command
    interpreter overhead, not the kernel evaluation, dominates at this
    enumeration size)."""
    lines = [
        "From Stdlib Require Import Bool List Arith.",
        "Require Import leaf_registry.",
        "Require Import leaf_structure.",
        # the batched value lines must not be ellipsis-truncated
        "Set Printing Depth 500000.",
    ]
    batch_no = 0
    for seg_start, seg_end in family_segments():
        for start in range(seg_start, seg_end, BATCH_SIZE):
            batch = ROWS[start:min(start + BATCH_SIZE, seg_end)]
            entries = " :: ".join(
                "(%d, (%s))" % (row_id, term)
                for row_id, _face, term in batch)
            lines.append("Definition leaf_rows_b%d := %s :: nil."
                         % (batch_no, entries))
            lines.append("Compute leaf_rows_b%d." % batch_no)
            batch_no += 1
    return "\n".join(lines) + "\n"


def generate_capture(coqc, out_path):
    """Compile both modules if stale, then run the generated driver in
    a temp dir and write its stdout to out_path.  Never writes into
    the repository tree outside verified/leaf_audit .vo artifacts."""
    ensure_module_vo(coqc, "leaf_registry")
    ensure_module_vo(coqc, "leaf_structure")
    tmp = tempfile.mkdtemp(prefix="leaf_audit_bridge_")
    driver = os.path.join(tmp, "leaf_audit_bridge_driver.v")
    with open(driver, "w", encoding="utf-8", newline="\n") as handle:
        handle.write(driver_text())
    rc, out, err = run_with_tree_timeout(
        [coqc, "-q", "-Q", LEAF_DIR, "", "-o",
         os.path.join(tmp, "leaf_audit_bridge_driver.vo"), driver],
        DRIVER_COMPILE_TIMEOUT_S, "compile leaf_audit bridge driver")
    if rc != 0:
        raise FailLoud("bridge driver compile failed rc=%d stderr=%r"
                       % (rc, err[-2000:]))
    with open(out_path, "w", encoding="utf-8", newline="\n") as handle:
        handle.write(out)
    return len([line for line in out.splitlines() if line.strip()])


# ------------------------------------------------------------------
# Capture parsing and comparison (pure; equal inputs, equal verdict).
# ------------------------------------------------------------------

def canonical_coq_face(text):
    stripped = text.strip()
    if not FACE_RE.match(stripped):
        raise MalformedFace(text)
    return stripped


ROW_ELEM_RE = re.compile(r"\A\(\s*([0-9]+),\s*(.+)\)\s*\Z")


def parse_coq_text(text):
    """Parse Compute output text -> (faces, anomalies).

    Block model: a value block starts at a line beginning with "= "
    and runs until the ": <type>" annotation line; wrapped value
    lines are joined.  Each block is either a single row "(id, face)"
    or a batched list "(id, face) :: (id, face) :: ... :: nil".
    """
    faces, anomalies = {}, []
    blocks, current = [], None
    for lineno, raw in enumerate(text.splitlines(), 1):
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        if TYPE_LINE_RE.match(line):
            if current is not None:
                blocks.append((lineno, current))
                current = None
            continue
        if line.startswith("="):
            if current is not None:
                blocks.append((lineno, current))
            current = line[1:].strip()
        elif current is not None:
            current = current + " " + line
    if current is not None:
        blocks.append((len(text.splitlines()) + 1, current))
    for lineno, raw_block in blocks:
        # The printer wraps deep lists with growing indentation and
        # may split a pair across lines; collapse all whitespace runs
        # so pair boundaries and faces compare canonical.
        block = " ".join(raw_block.split())
        single = ROW_ELEM_RE.match(block)
        if single:
            pairs = [(single.group(1), single.group(2))]
        elif " :: " in block or block == "nil":
            parts = [p.strip() for p in block.split(" :: ")]
            if parts and parts[-1] == "nil":
                parts = parts[:-1]
            pairs, bad_parts = [], False
            for part in parts:
                m = ROW_ELEM_RE.match(part)
                if not m:
                    bad_parts = True
                    break
                pairs.append((m.group(1), m.group(2)))
            if bad_parts:
                anomalies.append({"id": "<line %d>" % lineno, "py": None,
                                  "coq": block[:120],
                                  "reason": "malformed_line"})
                continue
        else:
            anomalies.append({"id": "<line %d>" % lineno, "py": None,
                              "coq": block[:120], "reason": "malformed_line"})
            continue
        for vector_id_text, face_text in pairs:
            vector_id = int(vector_id_text)
            if vector_id in faces:
                anomalies.append({"id": str(vector_id), "py": None,
                                  "coq": face_text,
                                  "reason": "duplicate_id"})
                continue
            try:
                faces[vector_id] = canonical_coq_face(face_text)
            except MalformedFace:
                faces[vector_id] = None
    return faces, anomalies


def classify_capture_text(text):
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
    mismatches = list(anomalies)
    matched = 0
    for row_id, expected_py, _term in ROWS:
        if row_id not in faces:
            reason = ("coq_file_absent" if not coq_file_present
                      else "coq_id_missing")
            mismatches.append({"id": str(row_id), "py": expected_py,
                               "coq": None, "reason": reason})
            continue
        coq_face = faces[row_id]
        if coq_face is None:
            mismatches.append({"id": str(row_id), "py": expected_py,
                               "coq": None, "reason": "malformed_face"})
        elif coq_face == expected_py:
            matched += 1
        else:
            mismatches.append({"id": str(row_id), "py": expected_py,
                               "coq": coq_face, "reason": "face_divergent"})
    known = set(row[0] for row in ROWS)
    for extra_id in sorted(set(faces) - known):
        mismatches.append({"id": str(extra_id), "py": None,
                           "coq": faces[extra_id],
                           "reason": "unknown_coq_id"})
    return {"vectors": len(ROWS), "matched": matched,
            "mismatches": mismatches}


def verdict_line(verdict):
    return json.dumps({"vectors": verdict["vectors"],
                       "matched": verdict["matched"],
                       "mismatches": verdict["mismatches"]},
                      separators=(",", ":"))


def golden_coq_text():
    """Registered golden output (selftest positive control) - emitted
    in exactly the batched per-family block shape the real driver
    produces."""
    lines = ["# golden capture fixture (selftest positive control)"]
    for seg_start, seg_end in family_segments():
        for start in range(seg_start, seg_end, BATCH_SIZE):
            batch = ROWS[start:min(start + BATCH_SIZE, seg_end)]
            entries = " :: ".join(
                "(%d, %s)" % (r[0], r[1]) for r in batch)
            lines.append("= %s :: nil" % entries)
            lines.append("     : list (nat * split_verdict)")
    return "\n".join(lines) + "\n"


# ------------------------------------------------------------------
# Selftest legs (offline; no coqc invocation).
# ------------------------------------------------------------------

def check_registry_integrity():
    if len(ROWS) != EXPECTED_COUNT:
        raise FailLoud("registry size drifted: %d != %d"
                       % (len(ROWS), EXPECTED_COUNT))
    ids = [r[0] for r in ROWS]
    if len(set(ids)) != len(ids):
        raise FailLoud("registry ids not unique")
    if ids != list(range(len(ROWS))):
        raise FailLoud("registry ids not contiguous from zero")
    start = 0
    for family, count in FAMILY_COUNTS.items():
        if start >= len(ROWS):
            raise FailLoud("family %s out of range" % family)
        start += count
    if start != len(ROWS):
        raise FailLoud("family counts sum %d != registry %d"
                       % (start, len(ROWS)))


def check_mirror_spot_vectors():
    """The t_heavy_split_audit vector classes, judged at mirror level."""
    # 1 pure Require forward leaf / 2 legal export chain / 3 empty ring
    if shell_class_of(0, False, False) != "ThinShellRed":
        raise FailLoud("mirror: pure Require forward not thin shell")
    if shell_class_of(0, True, True) != "ExportChainLegal":
        raise FailLoud("mirror: legal export chain misjudged")
    if shell_class_of(0, True, False) != "ThinShellRed":
        raise FailLoud("mirror: empty-shell ring not thin shell")
    if shell_class_of(1, False, False) != "ContentLeaf":
        raise FailLoud("mirror: content leaf misjudged")
    # 4 missing canonical / postpone family
    if canonical_audit_of(False, True) != "CanonicalHardRed":
        raise FailLoud("mirror: missing canonical not hard red")
    if canonical_audit_of(True, False) != "CanonicalHardRed":
        raise FailLoud("mirror: nonempty postpone family not hard red")
    if canonical_audit_of(True, True) != "CanonicalPass":
        raise FailLoud("mirror: clean canonical audit not pass")
    # 5 duplicated block breaks conservation; reordering does not
    if verbatim_violation([1, 2], [1, 1, 2]) is not True:
        raise FailLoud("mirror: duplicated block not a violation")
    if verbatim_violation([1, 2], [2, 1]) is not False:
        raise FailLoud("mirror: reordered identical join flagged")
    if verbatim_violation([1, 2, 3], [1, 2]) is not True:
        raise FailLoud("mirror: lost block not a violation")
    # 6 same-layer sibling edge
    if same_layer_edge(LEAF_ASSIGN, [(1, 2)]) is not True:
        raise FailLoud("mirror: same-layer edge undetected")
    if same_layer_edge(LEAF_ASSIGN, [(1, 3)]) is not False:
        raise FailLoud("mirror: cross-layer edge flagged red")
    # 7 retired registry residue
    if registry_clean("StatusRetired", 1, 0) is not False:
        raise FailLoud("mirror: retired order.txt residue clean")
    if registry_clean("StatusActive", 5, 5) is not True:
        raise FailLoud("mirror: active status flagged")
    # 9 boundary matrix (D-d row 9)
    if prop_stmt_verdict("BSet", True) != "StmtHardRed":
        raise FailLoud("mirror: set-boundary Prop leak not hard red")
    if prop_stmt_verdict("BMain", True) != "StmtAdvisory":
        raise FailLoud("mirror: main-boundary Prop leak not advisory")
    # 8 oversize band advisory only
    if size_band_verdict(12) != "BandAdvisory":
        raise FailLoud("mirror: oversize band not advisory")
    if size_band_verdict(6) != "BandIn":
        raise FailLoud("mirror: in-band pieces flagged")


def check_inertness_sweep():
    """Mirror-level inertness sweep over the whole main family: the
    oversize bit never changes the verdict code (the bridge-side
    complement of oversize_bit_is_inert)."""
    for b in ("BMain", "BSet"):
        for bits in itertools.product((False, True), repeat=11):
            base = list(bits)
            base[9] = True
            flip = list(bits)
            flip[9] = False
            if split_verdict_code(split_audit_verdict(b, base)) != \
                    split_verdict_code(split_audit_verdict(b, flip)):
                raise FailLoud("mirror inertness sweep found a code "
                               "flip at boundary %s bits %r" % (b, bits))
            if split_verdict_code(split_audit_verdict(b, base)) == 0:
                # on a clean row the flip may only move the advisory
                # count by one, never change the token family
                fb = split_audit_verdict(b, base)
                ff = split_audit_verdict(b, flip)
                for f in (fb, ff):
                    if not f.startswith("SplitPass "):
                        raise FailLoud("clean row produced a non-pass "
                                       "face at boundary %s bits %r"
                                       % (b, bits))


def canonicalization_units():
    for good in ("SplitHardRed RCThinShell", "SplitPass 2", "true",
                 "false", "ExportChainLegal", "ThinShellRed",
                 "CanonicalPass", "BandIn", "StmtHardRed"):
        if canonical_coq_face(" %s " % good) != good:
            raise FailLoud("canonical_coq_face accept leg failed: %r"
                           % (good,))
    for bad in ("SplitHardRed RCNope", "splitpass 2", "TRUE",
                "ContentLeaf?", "", "SplitPass", "BandUnknown",
                "2;escalate"):
        try:
            canonical_coq_face(bad)
            raise FailLoud("canonical_coq_face accepted off-grammar "
                           "face: %r" % (bad,))
        except MalformedFace:
            pass


def selftest():
    # Leg 1: registry integrity (size pin, id uniqueness, family sum).
    check_registry_integrity()
    # Leg 2: mirror spot vectors (the nine suite vector classes).
    check_mirror_spot_vectors()
    # Leg 3: full inertness sweep (mirror-side complement of the
    # oversize_bit_is_inert kernel theorem).
    check_inertness_sweep()
    # Leg 4: canonicalization units (face grammar, zero float compare).
    canonicalization_units()
    # Leg 5 (agreement class): the golden capture must match all rows.
    faces, anomalies = classify_capture_text(golden_coq_text())
    verdict = compare(faces, anomalies, True)
    if anomalies or verdict["matched"] != len(ROWS) \
            or verdict["mismatches"]:
        raise FailLoud("golden positive control failed: %r"
                       % (verdict["mismatches"][:3],))
    # Leg 6 (disagreement class): one flipped face bites exactly once.
    golden = golden_coq_text()
    corrupted = golden.replace("= (0, SplitPass 0)",
                               "= (0, SplitHardRed RCThinShell)")
    if corrupted == golden:
        raise FailLoud("negative-control fixture did not mutate")
    faces, anomalies = classify_capture_text(corrupted)
    verdict = compare(faces, anomalies, True)
    expected_row = [{"id": "0", "py": EXPECTED_FACE_BY_ID[0],
                     "coq": "SplitHardRed RCThinShell",
                     "reason": "face_divergent"}]
    if verdict["matched"] != len(ROWS) - 1 \
            or verdict["mismatches"] != expected_row:
        raise FailLoud("negative control did not bite: %r"
                       % (verdict["mismatches"][:3],))
    # Leg 7 (implementation-absent class): missing-file honesty.
    verdict = compare({}, [], False)
    line = verdict_line(verdict)
    if verdict["matched"] != 0 or verdict["vectors"] != len(ROWS) \
            or len(verdict["mismatches"]) != len(ROWS) \
            or set(row["reason"] for row in verdict["mismatches"]) != \
            set(("coq_file_absent",)):
        raise FailLoud("missing-file verdict shape wrong: %r"
                       % (verdict["mismatches"][:3],))
    if "\n" in line or json.loads(line) != verdict:
        raise FailLoud("verdict is not single-line JSON: %r" % (line,))
    # Leg 8: interface faces - mode label, empty capture, raw dump,
    # malformed face, duplicate id, continuation-line tolerance.
    if not BRIDGE_MODE_LABEL.startswith("bridge-mode"):
        raise FailLoud("bridge-mode label word face missing")
    faces, anomalies = classify_capture_text("")
    if faces or anomalies != [{"id": "<capture>", "py": None,
                               "coq": None,
                               "reason": "coq_capture_empty"}]:
        raise FailLoud("empty-capture naming failed: %r" % (anomalies,))
    text = "     = (SplitHardRed RCThinShell) : split_verdict\n"
    faces, anomalies = classify_capture_text(text)
    if faces or len(anomalies) != 1 \
            or anomalies[0]["reason"] != "raw_compute_dump_detected":
        raise FailLoud("native-dump naming failed: %r" % (anomalies,))
    faces, anomalies = classify_capture_text("= (0, NopeNotAFace)\n")
    if faces.get(0) is not None or anomalies:
        raise FailLoud("malformed-face storage failed: faces=%r "
                       "anomalies=%r" % (faces, anomalies))
    verdict = compare(faces, anomalies, True)
    ms = verdict["mismatches"]
    if len(ms) != len(ROWS) \
            or ms[0] != {"id": "0", "py": EXPECTED_FACE_BY_ID[0],
                         "coq": None, "reason": "malformed_face"} \
            or any(m["reason"] != "coq_id_missing" for m in ms[1:]):
        raise FailLoud("malformed-face naming failed: %r"
                       % (ms[:3],))
    faces, anomalies = classify_capture_text(
        "= (7, true)\n     : bool\n= (7, false)\n     : bool\n")
    if faces.get(7) != "true" or len(anomalies) != 1 \
            or anomalies[0]["reason"] != "duplicate_id":
        raise FailLoud("duplicate-id detection failed: %r"
                       % (faces, anomalies))
    print("LEAF-AUDIT-DIFF-BRIDGE-SELFTEST PASS: registry %d rows "
          "(%s) / mirror spot vectors green / inertness sweep %d pairs "
          "green / face grammar units green / agreement: golden "
          "positive control %d/%d / disagreement: corrupted-row "
          "negative control bites RED / implementation-absent: "
          "missing-file verdict honest single-line JSON / interface "
          "faces named (empty, raw dump, malformed, duplicate id)"
          % (len(ROWS),
             " + ".join("%s=%d" % kv for kv in FAMILY_COUNTS.items()),
             2 * 2048, len(ROWS), len(ROWS)))
    return 0


def run_bridge(args):
    coqc = resolve_coqc(args.coqc)
    if args.gen_capture or not os.path.exists(args.coq_file):
        lines = generate_capture(coqc, args.coq_file)
        sys.stderr.write("capture generated: %s (%d non-empty lines)\n"
                         % (args.coq_file, lines))
    faces, anomalies, present = load_coq_faces(args.coq_file)
    verdict = compare(faces, anomalies, present)
    sys.stdout.write(BRIDGE_MODE_LABEL + "\n")
    sys.stdout.write(verdict_line(verdict) + "\n")
    return 0 if not verdict["mismatches"] else 1


def main(argv=None):
    parser = argparse.ArgumentParser(
        prog=PROG,
        description="Full-enumeration differential bridge "
                    "(RW-UPG8-20261225, leaf_audit lane)")
    parser.add_argument("--selftest", action="store_true",
                        help="run the offline verification legs")
    parser.add_argument("--gen-capture", action="store_true",
                        help="generate the Coq Compute capture with the "
                             "pinned coqc before comparing")
    parser.add_argument("--coq-file", default=COQ_FILE_DEFAULT,
                        help="Coq Compute capture file (default "
                             "coq_compute_output.txt beside this script)")
    parser.add_argument("--coqc", default=None,
                        help="pinned coqc path (default the wave "
                             "environment fact, env "
                             "ROCQWASH_LEAF_AUDIT_COQC overrides)")
    args = parser.parse_args(argv)
    try:
        if args.selftest:
            return selftest()
        return run_bridge(args)
    except FailLoud as exc:
        sys.stderr.write("FAIL-LOUD: %s\n" % (exc,))
        return 2


if __name__ == "__main__":
    sys.exit(main())
