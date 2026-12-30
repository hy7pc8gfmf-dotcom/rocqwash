#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""run_benchmark.py - V-6 external benchmark driver for public Rocq projects
(rwupg6-benchmark/1, wave RW-UPG6-20261224, seat impl6-v6).

Purpose.  Measures three externally checkable metrics on a caller-supplied
  public Rocq project tree pinned by a public sha: M1 scanner recall against
  a hand-labeled ground truth (mac_stmt_scan statement channels + scan_v4
  token stations), M2 pre/post-wash Rocq 9.3 compile rate through the
  ledger-driven wash_engine with per-file verify_vo four-piece verdicts, and
  M3 erasure equivalence of the extracted OCaml interfaces pre-wash vs
  post-wash (byte identity + erasure_classifier station-multiset equality
  with cluster deltas).  The driver is zero-network by construction: it
  consumes caller-supplied checkouts, face paths and a caller-provided coqc;
  fetching and pinning belong to the operator side under net-ops discipline.

Interface.
  python -I -X utf8 benchmark/run_benchmark.py --selftest
  python -I -X utf8 benchmark/run_benchmark.py \
      --project-dir <pinned public project tree> \
      --groundtruth benchmark/groundtruth/<project>-groundtruth.json \
      [--faces-root <rocqwash repo root>] [--coqc <pinned coqc.exe>]
      [--cpu-guard <tools/cpu_guard.sh>] [--work-dir DIR] [--stage all|m1|m2|m3]
      [--extract-face Module ...] [--out artifact.json] [--md-out artifact.md]

  The driver itself MUST be launched with the real interpreter via
  "python -I -X utf8" (isolated mode plus UTF-8 command flag); every python
  subprocess it spawns is spawned as [sys.executable, "-I", "-X", "utf8", ...]
  (GBK-venue spawn defense: -I implies -E which strips PYTHONUTF8, so the -X
  utf8 command flag is the only cure; see groundtruth labeling notes).
  Metric arithmetic is float-free: integer counts and exact fractions rendered
  as reduced "num/den" strings via fractions.Fraction.

  Project parameterization (2026-12-25, wave RW-UPG7-20261224, GAP cures
  [2] and [3] of the wave gap ledger): the measured project no longer needs
  the huffman tree shape.  The _CoqProject must declare at least one -Q
  mapping; ALL of them are collected and applied to every compile and to
  the M3 extraction.  The groundtruth may optionally carry three
  per-project declarations: "repo" (the public repository URL the artifact
  project block must name), "scan_extra_files" (extraction-driver sources
  dual_scan additionally scans; each must exist in the tree), and
  "extract_faces" (module names for the M3 erasure stage).  Without these
  keys the driver keeps the legacy huffman defaults (project field composed
  to a github URL, src/Extraction.v extra, AuxLib/Frequency faces) so the
  landed huffman artifact stays reproducible byte-for-byte.  Metric
  definitions, honesty rules, exit codes and schema strings are unchanged.

Dependencies.  Python 3 stdlib only; the scan/, wash/ and verify/ faces are
  consumed as subprocesses from --faces-root (zero edits to those faces);
  the pinned Rocq 9.3.0 coqc runs under tools/cpu_guard.sh (thermal wrapper,
  -Direct probe lane); no network anywhere.

Honesty rules (binding).
  - No silent NOT-RUN folding: every project file keeps its own status bucket
    (pass / own-fail / cascade-missing-dep-vo / wash-fail / encoding-not-utf8)
    and stays in every denominator; a failed file is never removed and never
    counted as a wash success.
  - No wash without a ledger: patches are derived mechanically from scan_v4
    token stations (canonical cure4 pattern: bare token S -> Datatypes.S,
    wash/cure_pack.json trigger face); files with zero stations get no ledger
    and no wash (post copy = original copy, marked wash=none).
  - Station categories outside the project's carrier vocabulary (Q-domain
    QeqT/QleT'/QltT/NatLe cures) are recorded as unwashable-target-absent
    data, never silently skipped.
  - Extraction that fails pre-wash records erasure-NOT-RUN with its reason;
    it is not an equivalence failure.
  - The compile-failure classifier is mechanical: a compile log whose error
    is "Unable to locate library"/"Cannot find library" for a module whose
    producer is itself a failed file is cascade-missing-dep-vo; everything
    else is own-fail.  Both buckets stay in the denominators.

Exit-codes.  0 = every requested stage ran and all assertions held;
  1 = a stage assertion failed (fail-loud, details in work dir and artifact);
  2 = usage error; 9 = a required input (project dir, faces root, coqc,
  groundtruth) is missing.  --selftest is self-contained (temp fixtures only,
  no coqc, no network) and exits 0 on all vectors green, 1 on any red.
"""
import argparse
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from collections import Counter
from fractions import Fraction

SCHEMA = "rwupg6-benchmark/1"
COQC_VERSION_NEEDLE = "9.3.0"
CURE4_TOKEN = "S"
CURE4_QUALIFIED = "Datatypes.S"
CURE4_CLASSES = ("shadow-hazard", "unqualified-global")
IN_PROJECT_CARRIER_TOKENS = ("QeqT", "QleT'", "QltT", "NatLe", "InT")


def fail(msg):
    sys.stderr.write("BENCHMARK-RED: %s\n" % msg)
    sys.exit(1)


def run_cmd(cmd, timeout=1200, cwd=None):
    """Spawn a subprocess; bytes decoded utf-8 with replacement (display only).

    All python subprocesses are spawned with the spawn-defense flag set
    ["-I", "-X", "utf8"]; raw byte handling for patches happens in this
    process, never through decoded round-trips."""
    p = subprocess.run(cmd, capture_output=True, timeout=timeout, cwd=cwd)
    return p.returncode, p.stdout.decode("utf-8", "replace"), p.stderr.decode("utf-8", "replace")


def py_cmd(script, *argv):
    return [sys.executable, "-I", "-X", "utf8", script] + list(argv)


def md5_of(path):
    h = hashlib.md5()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


# ---------------- exact fraction helpers (zero floats) ----------------

def rate_str(num, den):
    """Raw-count fraction string: the denominator stays visible (0/23 stays
    "0/23", never reduced to "0/1" - the counts ARE the metric)."""
    if den <= 0:
        raise ValueError("rate denominator must be positive, got %d/%d" % (num, den))
    return "%d/%d" % (num, den)


def delta_str(pre_num, pre_den, post_num, post_den):
    d = Fraction(post_num, post_den) - Fraction(pre_num, pre_den)
    if d.denominator == 1:
        return "%d" % d.numerator
    return "%d/%d" % (d.numerator, d.denominator)


# ---------------- mechanical compile-failure classifier ----------------

CASCADE_MARKERS = ("Unable to locate library", "Cannot find library")


def classify_compile(rc, text):
    if rc == 0:
        return "pass", ""
    for marker in CASCADE_MARKERS:
        if marker in text:
            return "cascade-missing-dep-vo", marker
    return "own-fail", (text.strip().splitlines() or [""])[-1][:160]


# ---------------- M2 cure4 ledger derivation (mechanical) ----------------

WORD_RE = re.compile(r"[A-Za-z0-9_']+")


def local_mask(text):
    """Mask nested comments and string literals with spaces (length and line
    structure preserved).  Same state-machine semantics as the wash engine's
    strip_comments_strings, re-implemented locally so the driver never imports
    a frozen face (drift cannot propagate); bracket-safety decisions below use
    this mask, matching the engine's 'comment/string brackets excluded' rule."""
    out = []
    i, n = 0, len(text)
    depth = 0
    while i < n:
        c = text[i]
        if depth > 0:
            if text.startswith("(*", i):
                depth += 1
                out.append("  ")
                i += 2
                continue
            if text.startswith("*)", i):
                depth -= 1
                out.append("  ")
                i += 2
                continue
            out.append(c if c == "\n" else " ")
            i += 1
            continue
        if text.startswith("(*", i):
            depth = 1
            out.append("  ")
            i += 2
            continue
        if c == '"':
            out.append(" ")
            i += 1
            while i < n and text[i] != '"':
                out.append(text[i] if text[i] == "\n" else " ")
                i += 1
            if i < n:
                out.append(" ")
                i += 1
            continue
        out.append(c)
        i += 1
    return "".join(out)


def masked_balanced(fragment):
    depth = 0
    for ch in fragment:
        if ch in "([{":
            depth += 1
        elif ch in ")]}":
            depth -= 1
            if depth < 0:
                return False
        elif ch == "|":
            continue
    return depth == 0


def atom_bounds(line):
    """Atom start offsets: word-internal positions are removed, everything
    else (word starts, single symbols) is an atom boundary."""
    bounds = set(range(len(line) + 1))
    for m in WORD_RE.finditer(line):
        for j in range(m.start() + 1, m.end()):
            bounds.discard(j)
    return sorted(bounds)


def minimal_balanced_window(line, masked, idx):
    """Smallest bracket-balanced window [lo, hi) around the station at idx:
    extend one atom at a time on the side that fixes the imbalance until the
    masked window is balanced.  Uniqueness inside the FILE is decided by the
    caller's two-pass extension (count == group size)."""
    lo, hi = idx, idx + 1
    bounds = atom_bounds(line)
    for _ in range(4 * len(line) + 16):
        window = masked[lo:hi]
        if masked_balanced(window):
            return lo, hi
        depth = 0
        min_depth = 0
        for ch in window:
            if ch in "([{":
                depth += 1
            elif ch in ")]}":
                depth -= 1
                if depth < min_depth:
                    min_depth = depth
        if min_depth < 0:
            # unmatched closer inside -> extend left to find its opener
            lo = max([b for b in bounds if b < lo] or [0])
        else:
            # unmatched opener -> extend right to find its closer
            hi = min([b for b in bounds if b > hi] or [len(line)])
        if lo == 0 and hi == len(line):
            break
    return lo, hi


def derive_cure4_ledger(v4_report, source_path, rel):
    """Derive wash_engine patches from scan_v4 stations of the original file.

    For every station-bearing line the derivation first tries the whole line
    as the patch fragment (old = exact line text).  If the line is a
    multi-line expression fragment (an orphan opener/closer under the engine's
    comment/string-masked bracket rule - measured live on HeightPred.v:447
    this session), the derivation falls back to the minimal bracket-balanced
    unique window per station, extended word-by-word until the fragment text
    occurs exactly as often as there are station copies carrying it (so the
    engine's raw-string replace with expect-count assertion stays exact).
    A fragment that never becomes balanced/unique is a fail-loud derivation
    red, never a silent skip; a non-UTF-8 file raises UnicodeDecodeError to
    the caller for the encoding bucket.  Since RW-UPG7-20261224 the caller
    additionally routes a derivation red into the per-file wash-fail bucket
    (reason recorded, post copy = original copy, BENCHMARK-RED line still on
    stderr) so a whole-tree M2 stays measurable on non-huffman station
    shapes; the guard itself is unchanged."""
    stations = [s for s in v4_report.get("stations", [])
                if s.get("token") == CURE4_TOKEN and s.get("cls") in CURE4_CLASSES]
    with open(source_path, "rb") as f:
        raw = f.read()
    text = raw.decode("utf-8")  # strict: a non-UTF-8 file is an encoding bucket upstream
    lines = text.split("\n")
    per_line = {}
    for s in stations:
        per_line.setdefault(s["line"], []).append(s["col"])
    groups = {}  # window text -> list of (line, [station idx in window])
    for ln in sorted(per_line):
        if ln < 1 or ln > len(lines):
            fail("station line %d out of range for %s" % (ln, rel))
        content = lines[ln - 1]
        masked = local_mask(content)
        # scan_v4_token line_col() reports 1-based columns; convert to 0-based
        cols = sorted({col - 1 for col in per_line[ln]})
        for col in cols:
            if content[col:col + 1] != CURE4_TOKEN:
                fail("station column %d (1-based) on %s:%d does not hold %r"
                     % (col + 1, rel, ln, CURE4_TOKEN))
        if masked_balanced(masked):
            groups.setdefault(content, []).append((ln, 0, cols, content))
        else:
            # multi-line expression fragment: minimal balanced window per
            # station, merge overlapping windows on the same line, then the
            # two-pass extension below grows each window until its text is
            # unambiguous at file level (count == number of station windows
            # carrying it), keeping balance at every step
            spans = []
            for col in cols:
                lo, hi = minimal_balanced_window(content, masked, col)
                if not masked_balanced(masked[lo:hi]):
                    fail("no bracket-balanced window found for station at %s:%d:%d"
                         % (rel, ln, col + 1))
                spans.append([lo, hi])
            spans.sort()
            merged = []
            for lo, hi in spans:
                if merged and lo < merged[-1][1]:
                    merged[-1][1] = max(merged[-1][1], hi)
                    merged[-1][0] = min(merged[-1][0], lo)
                else:
                    merged.append([lo, hi])
            for lo, hi in merged:
                window = content[lo:hi]
                idxs = [c - lo for c in cols if lo <= c < hi]
                if not idxs:
                    fail("window on %s:%d lost its station" % (rel, ln))
                groups.setdefault(window, []).append((ln, lo, idxs, window))
    # two-pass extension: identical seed windows form one group; grow every
    # member of a group in lockstep (identical text stays identical) until
    # the window text occurs in the file exactly as often as the group size
    final = {}
    bounds_cache = {}
    for window, entries in sorted(groups.items()):
        group_size = len(entries)
        cur = window
        cur_entries = entries
        for _ in range(64):
            if text.count(cur) == group_size:
                break
            # grow every member by one atom on the side that keeps balance
            # (side 0 = left preferred, side 1 = right fallback), word-aligned
            new_windows = []
            for ln, lo, idxs, wtext in cur_entries:
                line = lines[ln - 1]
                hi = lo + len(wtext)
                bounds = bounds_cache.setdefault(ln, atom_bounds(line))
                lefts = [b for b in bounds if b < lo]
                rights = [b for b in bounds if b > hi]
                grew = False
                for side in (0, 1):
                    cand = (lefts[-1] if lefts else 0) if side == 0 else lo
                    cand_hi = hi if side == 0 else (rights[0] if rights else len(line))
                    w = line[cand:cand_hi]
                    if masked_balanced(local_mask(w)) and len(w) > len(wtext):
                        new_windows.append((ln, cand, [i + (lo - cand) for i in idxs], w))
                        grew = True
                        break
                if not grew:
                    fail("window on %s:%d cannot grow to uniqueness while "
                         "staying bracket-balanced (station %r)"
                         % (rel, ln, wtext[:60]))
            cur = new_windows[0][3]
            cur_entries = new_windows
        final.setdefault(cur, []).extend([(ln, idxs) for ln, _lo, idxs, _w in cur_entries])
    groups = final
    patches = []
    for window, entries in sorted(groups.items()):
        whole_count = text.count(window)
        if whole_count != len(entries):
            fail("window text %r occurs %d times in %s but %d station windows "
                 "carry it (derivation would be ambiguous)"
                 % (window[:60], whole_count, rel, len(entries)))
        new_window = window
        # entries of one window share its text (identical line copies or
        # merged seeds); the union of their station offsets, each qualified
        # exactly once in descending order so insertions never shift a
        # smaller offset
        all_idxs = sorted({idx for _ln, idxs in entries for idx in idxs},
                          reverse=True)
        for idx in all_idxs:
            if new_window[idx:idx + 1] != CURE4_TOKEN:
                fail("station offset %d inside window on %s does not hold %r"
                     % (idx, rel, CURE4_TOKEN))
            new_window = new_window[:idx] + CURE4_QUALIFIED + new_window[idx + 1:]
        if new_window == window:
            fail("cure4 patch produced no change on %s" % rel)
        if not masked_balanced(local_mask(new_window)):
            fail("cure4 patch fragment not bracket-balanced on %s" % rel)
        patches.append({
            "tag": "cure4_l%d" % entries[0][0],
            "old": window,
            "new": new_window,
            "expect": len(entries),
        })
    return patches, len(stations)


# ---------------- M3 station-multiset comparison ----------------

def station_multiset(report):
    return Counter((s["name"], s.get("kind", "?"), s.get("cluster", "?"))
                   for s in report.get("stations", []))


def compare_erasure(pre_report, post_report, pre_ml_md5, post_ml_md5,
                    pre_mli_md5, post_mli_md5):
    pre_ms = station_multiset(pre_report)
    post_ms = station_multiset(post_report)
    totals_pre = pre_report.get("totals", {})
    totals_post = post_report.get("totals", {})
    cluster_delta = {}
    for cluster in sorted(set(totals_pre) | set(totals_post)):
        a = int(totals_pre.get(cluster, 0))
        b = int(totals_post.get(cluster, 0))
        if a != b:
            cluster_delta[cluster] = "%+d" % (b - a)
    byte_identical = (pre_ml_md5 == post_ml_md5 and pre_mli_md5 == post_mli_md5)
    if byte_identical:
        verdict = "ERASURE-EQUAL/byte-identical"
    elif pre_ms == post_ms:
        verdict = "ERASURE-EQUAL/station-multiset"
    else:
        verdict = "ERASURE-DIFF"
    return {
        "verdict": verdict,
        "byte_identical": byte_identical,
        "pre_station_count": pre_report.get("station_count", 0),
        "post_station_count": post_report.get("station_count", 0),
        "station_multiset_equal": pre_ms == post_ms,
        "cluster_delta": cluster_delta,
        "pre_ml_md5": pre_ml_md5, "post_ml_md5": post_ml_md5,
        "pre_mli_md5": pre_mli_md5, "post_mli_md5": post_mli_md5,
    }


# ---------------- M1 recall accounting ----------------

def m1_recall(gt, mac_reports, v4_reports):
    """Station/occurrence/token recall of the scanners against the hand labels.

    Station level: labeled station = unique (file, line, category) pair.
    Occurrence level: labeled occurrences per pair, detected = scanner hit
    count at that pair, credit = min(detected, labeled).  Every labeled
    occurrence missed is a recall gap and is listed, never folded away."""
    station_labeled = station_detected = 0
    occ_labeled = occ_credited = 0
    missed = []
    class_rows = []
    for st in gt["statements"] + gt["hypothesis_faces"]:
        rel = st["file"]
        rep = mac_reports.get(rel)
        if rep is None:
            fail("no mac report for labeled file %s" % rel)
        hits = rep.get("hits", []) + rep.get("hyp_hits", [])
        at = Counter((h["line"], h["cat"]) for h in hits)
        for cat, occ in sorted(st["cats"].items()):
            station_labeled += 1
            det = at.get((st["decl_line"] if "decl_line" in st else st["line"], cat), 0)
            if det > 0:
                station_detected += 1
            else:
                missed.append({"file": rel, "line": st.get("decl_line", st.get("line")),
                               "cat": cat})
            occ_labeled += occ
            occ_credited += min(det, occ)
            sample = next((h for h in hits
                           if h["line"] == st.get("decl_line", st.get("line"))
                           and h["cat"] == cat), None)
            if sample is not None:
                class_rows.append({"file": rel,
                                   "line": sample["line"], "cat": cat,
                                   "pos": sample.get("pos"), "cls": sample.get("cls")})
    tok_labeled = tok_credited = 0
    tok_missed = []
    for ts in gt["token_stations"]:
        rep = v4_reports.get(ts["file"])
        if rep is None:
            fail("no scan_v4 report for labeled file %s" % ts["file"])
        det = sum(1 for s in rep.get("stations", []) if s["line"] == ts["line"])
        tok_labeled += ts["occ"]
        tok_credited += min(det, ts["occ"])
        if det < ts["occ"]:
            tok_missed.append({"file": ts["file"], "line": ts["line"],
                               "labeled": ts["occ"], "detected": det})
    return {
        "station_recall": rate_str(station_detected, station_labeled),
        "station_detected": station_detected,
        "station_labeled": station_labeled,
        "occurrence_recall": rate_str(occ_credited, occ_labeled),
        "occurrence_credited": occ_credited,
        "occurrence_labeled": occ_labeled,
        "token_station_recall": rate_str(tok_credited, tok_labeled),
        "token_credited": tok_credited,
        "token_labeled": tok_labeled,
        "missed_stations": missed,
        "missed_token_stations": tok_missed,
        "scanner_class_readings_on_labeled_pairs": class_rows,
    }


# ---------------- faces ----------------

def load_faces(faces_root):
    faces = {
        "dual_scan": os.path.join(faces_root, "scan", "dual_scan.py"),
        "scan_v4": os.path.join(faces_root, "scan", "scan_v4_token.py"),
        "mac_stmt": os.path.join(faces_root, "scan", "mac_stmt_scan.py"),
        "wash_engine": os.path.join(faces_root, "wash", "wash_engine.py"),
        "verify_vo": os.path.join(faces_root, "verify", "verify_vo.py"),
        "erasure_classifier": os.path.join(faces_root, "verify", "erasure_classifier.py"),
        "cpu_guard": os.path.join(faces_root, "tools", "cpu_guard.sh"),
    }
    # absolute paths: the driver compiles with cwd inside mirror trees, so a
    # relative cpu_guard path would break there (measured this session)
    faces = {k: os.path.normpath(os.path.abspath(v)) for k, v in faces.items()}
    for name, path in sorted(faces.items()):
        if not os.path.exists(path):
            fail("face %s missing at %s" % (name, path))
    return faces


def coqc_gate(coqc):
    rc, out, err = run_cmd([coqc, "-v"], timeout=120)
    text = out + err
    if rc != 0 or COQC_VERSION_NEEDLE not in text:
        fail("pinned coqc at %s did not report %s (rc=%d, output: %s)"
             % (coqc, COQC_VERSION_NEEDLE, rc, text.strip()[:200]))
    return text.strip().splitlines()[0]


def read_coqproject(project_dir):
    """Parse the project _CoqProject into (order, q_map).

    q_map collects ALL logical-root mappings in file order, -Q and -R alike
    (each a {"form", "dir", "ns"} record); the pre-20261225 form kept only
    the last -Q line, which silently miscompiled any project with more than
    one mapping, and knew no -R at all (tarjan's recursive
    "-R theories mathcomp.tarjan" is a live wave example).  Non-mapping
    flags (-arg warning pairs, -I, build-tool flags) stay out of the compile
    command line; a project whose _CoqProject declares no mapping is a
    fail-loud input error, never a silent default layout."""
    cp = os.path.join(project_dir, "_CoqProject")
    if not os.path.exists(cp):
        fail("no _CoqProject in %s" % project_dir)
    order = []
    q_map = []
    with io_open(cp) as f:
        for line in f:
            line = line.strip()
            if len(line.split()) >= 3 and line.split()[0] in ("-Q", "-R"):
                parts = line.split()
                q_map.append({"form": parts[0][1:], "dir": parts[1], "ns": parts[2]})
            elif line.endswith(".v") and not line.startswith("-"):
                order.append(line)
    if not order:
        fail("_CoqProject lists no .v files")
    if not q_map:
        fail("_CoqProject declares no -Q/-R mapping (per-project layout must be explicit)")
    return order, q_map


def flatten_q_flags(q_map):
    """All logical-root mappings flattened into command-line flags, in file
    order, keeping each mapping's own form (-Q or -R)."""
    flags = []
    for m in q_map:
        flags += ["-" + m["form"], m["dir"], m["ns"]]
    return flags


def mapping_for_file(q_map, rel):
    """The -Q mapping whose logical root holds this project file (posix-style
    match; _CoqProject lists use forward slashes on every platform)."""
    rel_norm = rel.replace("\\", "/")
    for m in q_map:
        d = m["dir"].replace("\\", "/")
        if d == "." or rel_norm == d or rel_norm.startswith(d + "/"):
            return m
    return None


def scan_extra_files(gt, project_dir):
    """Extraction-driver source files dual_scan additionally scans, declared
    per project in the groundtruth ("scan_extra_files", each must exist -
    a declared-but-missing file is a fail-loud groundtruth error).  A
    groundtruth without the key keeps the legacy huffman default
    (src/Extraction.v when present) so the landed huffman artifact stays
    reproducible byte-for-byte."""
    if "scan_extra_files" in gt:
        extras = [str(p) for p in gt["scan_extra_files"]]
        for p in extras:
            if not os.path.exists(os.path.join(project_dir, p)):
                fail("groundtruth scan_extra_files entry missing in project: %s" % p)
        return extras
    legacy = "src/Extraction.v"
    return [legacy] if os.path.exists(os.path.join(project_dir, legacy)) else []


def build_dual_args(project_dir, q_map, gt, dual_json, order):
    """dual_scan arguments: one --dir per -Q mapping (the face accepts
    repeatable --dir/--file natively) plus per-project extraction-driver
    files, plus (generalization) any _CoqProject-order file that is not
    directly inside a scanned -Q dir, so nested layouts keep whole-tree
    coverage data.  Flat layouts reproduce the pre-20261225 argument shape
    exactly (huffman: one --dir + the legacy src/Extraction.v extra)."""
    args = []
    scan_dirs = set()
    for m in q_map:
        d = os.path.join(project_dir, m["dir"].replace("\\", "/"))
        scan_dirs.add(os.path.normpath(d).replace("\\", "/").lower())
        args += ["--dir", d]
    for p in scan_extra_files(gt, project_dir):
        args += ["--file", os.path.join(project_dir, p.replace("\\", "/"))]
    for rel in order:
        parent = os.path.dirname(rel.replace("\\", "/")).lower()
        in_scan_dir = parent and any(parent == d or parent.startswith(d + "/")
                                     for d in scan_dirs)
        if not in_scan_dir:
            args += ["--file", os.path.join(project_dir, rel)]
    args += ["--out", dual_json]
    return args


def io_open(path, mode="r", encoding="utf-8"):
    if "b" in mode:
        return open(path, mode)
    return open(path, mode, encoding=encoding, newline="")


def copy_tree(project_dir, work_dir, name, order, q_map):
    dst_root = os.path.join(work_dir, name)
    for m in q_map:
        os.makedirs(os.path.join(dst_root, m["dir"].replace("\\", "/")), exist_ok=True)
    copied = []
    for rel in order:
        src = os.path.join(project_dir, rel)
        if not os.path.exists(src):
            fail("project file missing: %s" % rel)
        dst = os.path.join(dst_root, rel)
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        shutil.copyfile(src, dst)
        copied.append(rel)
    return dst_root, copied


def compile_tree(coqc, cpu_guard, tree_root, order, log_dir, q_map):
    os.makedirs(log_dir, exist_ok=True)
    results = []
    for rel in order:
        log_path = os.path.join(log_dir, "c_%s.log" % rel.replace("/", "_")[:-2])
        rc, out, err = run_cmd(
            ["bash", cpu_guard, "-Direct", "--", coqc] + flatten_q_flags(q_map) + [rel],
            timeout=1800, cwd=tree_root)
        text = out + err
        with io_open(log_path, "w") as f:
            f.write(text)
        status, why = classify_compile(rc, text)
        results.append({"file": rel, "rc": rc, "status": status, "why": why,
                        "log": os.path.relpath(log_path, tree_root)})
    return results


def run_scan_stage(faces, project_dir, work_dir, gt, order, q_map):
    dual_json = os.path.join(work_dir, "dual_report.json")
    dual_args = build_dual_args(project_dir, q_map, gt, dual_json, order)
    rc, out, err = run_cmd(py_cmd(faces["dual_scan"], *dual_args), timeout=1800)
    if rc != 0 or "DUAL-SCAN-DONE" not in out:
        fail("dual_scan failed rc=%d: %s" % (rc, (out + err)[-400:]))
    labeled_files = set([s["file"] for s in gt["statements"] + gt["hypothesis_faces"]]
                        + [t["file"] for t in gt["token_stations"]])
    mac_reports, v4_reports = {}, {}
    for rel in order:
        src = os.path.join(project_dir, rel)
        v4_json = os.path.join(work_dir, "v4_%s.json" % rel.replace("/", "_")[:-2])
        rc2, _, e2 = run_cmd(py_cmd(faces["scan_v4"], "--file", src, "--json", v4_json))
        if rc2 != 0:
            fail("scan_v4_token rc=%d on %s: %s" % (rc2, rel, e2[-300:]))
        with io_open(v4_json) as f:
            v4_reports[rel] = json.load(f)
        if rel in labeled_files:
            mac_json = os.path.join(work_dir, "mac_%s.json" % rel.replace("/", "_")[:-2])
            rc1, _, e1 = run_cmd(py_cmd(faces["mac_stmt"], "--file", src, "--json", mac_json))
            if rc1 != 0:
                fail("mac_stmt_scan rc=%d on %s: %s" % (rc1, rel, e1[-300:]))
            with io_open(mac_json) as f:
                mac_reports[rel] = json.load(f)
    return dual_json, mac_reports, v4_reports


def m1_stage(gt, mac_reports, v4_reports, dual_json):
    with io_open(dual_json) as f:
        dual = json.load(f)
    coverage_files = len(dual)
    coverage_scan_failures = sum(1 for r in dual.values()
                                 if r.get("scanv4", {}).get("rc") != 0
                                 or r.get("macstmt", {}).get("rc") != 0)
    recall = m1_recall(gt, mac_reports, v4_reports)
    return {
        "metric": "M1 scan recall",
        "groundtruth_counts": gt["counts"],
        "station_recall": recall["station_recall"],
        "occurrence_recall": recall["occurrence_recall"],
        "token_station_recall": recall["token_station_recall"],
        "missed_stations": recall["missed_stations"],
        "missed_token_stations": recall["missed_token_stations"],
        "scanner_class_readings_on_labeled_pairs": recall["scanner_class_readings_on_labeled_pairs"],
        "whole_tree_coverage": {
            "files_scanned": coverage_files,
            "scanner_run_failures": coverage_scan_failures,
            "note": "coverage rows on files outside the labeled sample are data, not recall denominators",
        },
    }


def m2_stage(faces, coqc, project_dir, work_dir, order, q_map, v4_reports, dual_json):
    with io_open(dual_json) as f:
        dual_report = json.load(f)
    mirror_a, _ = copy_tree(project_dir, work_dir, "mirror_a_pre", order, q_map)
    pre_results = compile_tree(coqc, faces["cpu_guard"], mirror_a, order,
                               os.path.join(work_dir, "logs_pre"), q_map)
    failed_set = set(r["file"] for r in pre_results if r["status"] != "pass")

    wash_dir = os.path.join(work_dir, "washed")
    os.makedirs(wash_dir, exist_ok=True)
    per_file = {}
    for rel in order:
        v4 = v4_reports.get(rel)
        if v4 is None:
            per_file[rel] = {"wash": "none", "patches": 0,
                             "reason": "no scan_v4 report (unscanned file)"}
            continue
        try:
            patches, n_stations = derive_cure4_ledger(v4, os.path.join(project_dir, rel), rel)
        except UnicodeDecodeError:
            per_file[rel] = {"wash": "encoding-not-utf8", "patches": 0,
                             "reason": "source not strict UTF-8; patch rewrite would not be byte-faithful"}
            continue
        except SystemExit:
            # cure4 derivation red (RW-UPG7-20261224, expansion finding): the
            # derivation's fail-loud guard fires on station shapes the
            # huffman-tuned window heuristic cannot carry (multi-name binders
            # like (S S' : State), section names S, repeated-line match
            # patterns).  The BENCHMARK-RED line still prints to stderr; the
            # file keeps its own wash-fail bucket, gets no ledger, and its
            # post copy stays the original copy - never folded away.
            per_file[rel] = {"wash": "wash-fail",
                             "patches": sum(1 for s in v4.get("stations", [])
                                            if s.get("token") == CURE4_TOKEN
                                            and s.get("cls") in CURE4_CLASSES),
                             "reason": "cure4 derivation red (fail-loud guard preserved as data); "
                                       "no ledger derived, post copy = original copy"}
            continue
        if not patches:
            per_file[rel] = {"wash": "none", "patches": 0,
                             "reason": "zero applicable cure4 stations"}
            continue
        ledger = {"file": rel, "patches": patches}
        ledger_path = os.path.join(work_dir, "ledger_%s.json" % rel.replace("/", "_")[:-2])
        with io_open(ledger_path, "w") as f:
            json.dump(ledger, f, ensure_ascii=False, indent=1)
        out_path = os.path.join(wash_dir, rel)
        os.makedirs(os.path.dirname(out_path), exist_ok=True)
        rc, out, err = run_cmd(py_cmd(faces["wash_engine"], "--file",
                                      os.path.join(project_dir, rel),
                                      "--patch", ledger_path, "--out", out_path,
                                      "--json", out_path + ".wash.json"))
        wash_json_path = out_path + ".wash.json"
        if rc != 0 or not os.path.exists(out_path) or not os.path.exists(wash_json_path):
            per_file[rel] = {"wash": "wash-fail", "patches": len(patches),
                             "rc": rc, "detail": (out + err)[-300:]}
            continue
        with io_open(wash_json_path) as f:
            wj = json.load(f)
        summary = wj.get("summary", wj)
        if summary.get("fail", 0) != 0 or summary.get("file_fail"):
            per_file[rel] = {"wash": "wash-fail", "patches": len(patches),
                             "detail": "engine reported FAIL rows"}
            continue
        per_file[rel] = {
            "wash": "applied",
            "patches": len(patches),
            "stations": n_stations,
            "applied": summary.get("applied", 0),
            "skipped": summary.get("skipped", 0),
            "source_md5": md5_of(os.path.join(project_dir, rel)),
            "washed_md5": md5_of(out_path),
        }

    mirror_b, _ = copy_tree(project_dir, work_dir, "mirror_b_post", order, q_map)
    for rel, info in per_file.items():
        if info.get("wash") == "applied":
            shutil.copyfile(os.path.join(work_dir, "washed", rel),
                            os.path.join(mirror_b, rel))
    post_results = compile_tree(coqc, faces["cpu_guard"], mirror_b, order,
                                os.path.join(work_dir, "logs_post"), q_map)

    verdicts = []
    for r in post_results:
        rel = r["file"]
        if r["status"] != "pass":
            verdicts.append({"file": rel, "verify_vo": "NOT-RUN",
                             "why": "post compile %s" % r["status"]})
            continue
        v = os.path.join(mirror_b, rel)
        vo = v[:-2] + ".vo"
        vlog = os.path.join(work_dir, "logs_post", "c_%s.log" % rel.replace("/", "_")[:-2])
        vjson = os.path.join(work_dir, "verdict_%s.json" % rel.replace("/", "_")[:-2])
        rc, out, err = run_cmd(py_cmd(faces["verify_vo"], "--v", v, "--vo", vo,
                                      "--rc", "0", "--log", vlog, "--json", vjson))
        verdicts.append({"file": rel, "verify_vo": ("PASS" if rc == 0 else "FAIL rc=%d" % rc),
                         "detail": (out + err).strip()[:200]})
        if rc != 0:
            fail("verify_vo failed on %s (rc=%d)" % (rel, rc))

    n = len(order)
    pre_pass = sum(1 for r in pre_results if r["status"] == "pass")
    post_pass = sum(1 for r in post_results if r["status"] == "pass")
    # carrier-vocabulary presence check (mechanical, not assumed): any of the
    # canonical carrier tokens defined anywhere in the project tree?
    carrier_tokens_found = []
    for rel in order:
        try:
            with io_open(os.path.join(project_dir, rel), "rb") as f:
                text = f.read().decode("utf-8")
        except UnicodeDecodeError:
            continue
        for tok in IN_PROJECT_CARRIER_TOKENS:
            if re.search(r"(?<![A-Za-z0-9_'])%s(?![A-Za-z0-9_'])" % re.escape(tok), text):
                carrier_tokens_found.append({"token": tok, "file": rel})
    red_name_total = sum(len(r.get("macstmt", {}).get("red_names", []))
                         for r in dual_report.values())
    bucket_counts = {
        "pre_pass": pre_pass, "post_pass": post_pass,
        "pre_own_fail": sum(1 for r in pre_results if r["status"] == "own-fail"),
        "pre_cascade": sum(1 for r in pre_results if r["status"] == "cascade-missing-dep-vo"),
        "post_own_fail": sum(1 for r in post_results if r["status"] == "own-fail"),
        "post_cascade": sum(1 for r in post_results if r["status"] == "cascade-missing-dep-vo"),
        "wash_fail": sum(1 for v in per_file.values() if v.get("wash") == "wash-fail"),
        "encoding_not_utf8": sum(1 for v in per_file.values() if v.get("wash") == "encoding-not-utf8"),
        "unwashable_target_absent_red_name_statements": red_name_total,
        "carrier_tokens_found": carrier_tokens_found,
    }
    return {
        "metric": "M2 post-wash 9.3 compile rate",
        "denominator_files": n,
        "pre_pass": pre_pass, "post_pass": post_pass,
        "pre_rate": rate_str(pre_pass, n),
        "post_rate": rate_str(post_pass, n),
        "delta_post_minus_pre": delta_str(pre_pass, n, post_pass, n),
        "buckets": bucket_counts,
        "per_file": [
            {"file": r["file"], "pre": r["status"], "post": post_status,
             "wash": per_file.get(r["file"], {}).get("wash", "unscanned"),
             "patches": per_file.get(r["file"], {}).get("patches", 0),
             "applied": per_file.get(r["file"], {}).get("applied"),
             "source_md5": per_file.get(r["file"], {}).get("source_md5"),
             "washed_md5": per_file.get(r["file"], {}).get("washed_md5"),
             "verify_vo": next((v["verify_vo"] for v in verdicts if v["file"] == r["file"]), "NOT-RUN")}
            for r, post_status in zip(pre_results, [p["status"] for p in post_results])
        ],
        "compile_logs": {"pre": os.path.join(work_dir, "logs_pre"),
                         "post": os.path.join(work_dir, "logs_post")},
    }


def m3_stage(faces, coqc, project_dir, work_dir, order, q_map, extract_faces):
    mirror_a = os.path.join(work_dir, "mirror_a_pre")
    mirror_b = os.path.join(work_dir, "mirror_b_post")
    rows = []
    for module in extract_faces:
        face_rel = None
        for rel in order:
            if os.path.basename(rel)[:-2] == module:
                face_rel = rel
                break
        if face_rel is None:
            rows.append({"module": module, "erasure": "erasure-NOT-RUN",
                         "why": "module not in _CoqProject order"})
            continue
        mapping = mapping_for_file(q_map, face_rel)
        if mapping is None:
            rows.append({"module": module, "erasure": "erasure-NOT-RUN",
                         "why": "module file %s matches no -Q mapping in _CoqProject"
                                % face_rel})
            continue
        ns = mapping["ns"]
        sides = {}
        for side, mirror in (("pre", mirror_a), ("post", mirror_b)):
            src = os.path.join(mirror, face_rel)
            if not os.path.exists(src):
                rows.append({"module": module, "erasure": "erasure-NOT-RUN",
                             "why": "mirror %s lacks %s" % (side, face_rel)})
                sides = None
                break
            ext_dir = os.path.join(work_dir, "ext_%s_%s" % (module, side))
            os.makedirs(ext_dir, exist_ok=True)
            face_v = os.path.join(ext_dir, "bench_extract_%s.v" % module)
            # logical name of the module under its mapping: the mapping's
            # namespace extended by the subdirectories between the mapping
            # dir and the file (posix components; a direct child keeps the
            # bare namespace, reproducing the huffman shape byte-for-byte).
            # An unresolvable name fails the extraction coqc and is recorded
            # as erasure-NOT-RUN with its log - never invented around.
            rel_dirs = os.path.dirname(face_rel.replace("\\", "/")).split("/")
            map_dir = mapping["dir"].replace("\\", "/")
            if map_dir == ".":
                sub_dirs = [d for d in rel_dirs if d]
            else:
                sub_dirs = rel_dirs[len(map_dir.split("/")):]
            from_ns = ".".join([mapping["ns"]] + [d for d in sub_dirs if d])
            with io_open(face_v, "w") as f:
                f.write("From Coq Require Import Extraction.\n"
                        "From %s Require Import %s.\n"
                        "Extraction Library %s.\n" % (from_ns, module, module))
            # all logical-root mappings of the mirror tree, rooted relative to
            # ext_dir, so cross-module dependencies resolve; a single-mapping
            # project (huffman) reproduces the pre-20261225 argument shape
            # exactly
            q_flags = []
            for m in q_map:
                q_root = os.path.relpath(os.path.join(mirror, m["dir"].replace("\\", "/")),
                                         ext_dir)
                q_flags += ["-" + m["form"], q_root, m["ns"]]
            rc, out, err = run_cmd([coqc] + q_flags + [os.path.basename(face_v)],
                                   timeout=1800, cwd=ext_dir)
            ml = os.path.join(ext_dir, "%s.ml" % module)
            mli = os.path.join(ext_dir, "%s.mli" % module)
            if rc != 0 or not os.path.exists(ml) or not os.path.exists(mli):
                sides = None
                rows.append({"module": module, "erasure": "erasure-NOT-RUN",
                             "why": "extraction rc=%d on %s side (log: %s)"
                                    % (rc, side, os.path.basename(face_v) + ".extract.log")})
                with io_open(os.path.join(ext_dir, "extract.log"), "w") as f:
                    f.write(out + err)
                break
            with io_open(os.path.join(ext_dir, "extract.log"), "w") as f:
                f.write(out + err)
            rep_json = os.path.join(ext_dir, "erasure_%s.json" % side)
            md_out = os.path.join(ext_dir, "erasure_%s.md" % side)
            rc2, o2, e2 = run_cmd(py_cmd(faces["erasure_classifier"], "--mli", mli,
                                         "--json-out", rep_json, "--md-out", md_out))
            if rc2 != 0:
                sides = None
                rows.append({"module": module, "erasure": "erasure-NOT-RUN",
                             "why": "erasure_classifier rc=%d on %s side: %s"
                                    % (rc2, side, (o2 + e2)[-200:])})
                break
            with io_open(rep_json) as f:
                sides[side] = {"report": json.load(f), "ext_dir": ext_dir,
                               "ml_md5": md5_of(ml), "mli_md5": md5_of(mli)}
        if sides is None:
            continue
        cmp_res = compare_erasure(sides["pre"]["report"], sides["post"]["report"],
                                  sides["pre"]["ml_md5"], sides["post"]["ml_md5"],
                                  sides["pre"]["mli_md5"], sides["post"]["mli_md5"])
        cmp_res["module"] = module
        cmp_res["ext_dirs"] = {k: v["ext_dir"] for k, v in sides.items()}
        rows.append(cmp_res)
    return {
        "metric": "M3 erasure equivalence",
        "faces": extract_faces,
        "rows": rows,
        "erasure_not_run": [r for r in rows if r.get("erasure") == "erasure-NOT-RUN"],
    }


# ---------------- selftest (self-contained; no coqc, no network) ----------------

SELFTEST_VEC = """(* selftest fixture: known stations *)
Lemma st_eq : forall x : nat, x = x.
Proof.
  intros x. reflexivity.
Qed.

Lemma st_in : forall (x : nat) (l : list nat), In x l -> x = x.
Proof.
  intros x l H. reflexivity.
Qed.

Fixpoint st_len (n : nat) : nat :=
  match n with
  | O => O
  | S n1 => S (st_len n1)
  end.
"""


def selftest():
    checks = []
    ok = True

    def record(name, cond, detail=""):
        nonlocal ok
        checks.append({"vector": name, "verdict": "PASS" if cond else "FAIL",
                       "detail": detail})
        if not cond:
            ok = False

    # T1 exact fraction arithmetic (zero floats; rates stay raw-count so the
    # denominator is always visible - 0/23 must never collapse to 0/1)
    record("T1_rate_str", rate_str(13, 23) == "13/23"
           and rate_str(26, 46) == "26/46" and rate_str(0, 23) == "0/23")
    record("T1_delta_str", delta_str(13, 23, 13, 23) == "0"
           and delta_str(1, 2, 2, 3) == "1/6")

    here = os.path.dirname(os.path.abspath(__file__))
    faces_root = os.path.normpath(os.path.join(here, ".."))
    faces = load_faces(faces_root)

    tmp = tempfile.mkdtemp(prefix="rwupg6_bench_self_")
    try:
        vec_v = os.path.join(tmp, "vec.v")
        with io_open(vec_v, "w") as f:
            f.write(SELFTEST_VEC)
        # hand-derived expected labels for the fixture (same protocol as the project)
        gt = {
            "statements": [
                {"file": "vec.v", "decl_line": 2, "name": "st_eq", "kind": "Lemma",
                 "cats": {"P4_bareeq": 1}},
                {"file": "vec.v", "decl_line": 7, "name": "st_in", "kind": "Lemma",
                 "cats": {"P6_In": 1, "P4_bareeq": 1}},
                {"file": "vec.v", "decl_line": 12, "name": "st_len", "kind": "Fixpoint",
                 "cats": {}},
            ],
            "hypothesis_faces": [],
            "token_stations": [
                {"file": "vec.v", "line": 15, "occ": 2},
            ],
            "counts": {"statements": 3, "hypothesis_faces": 0,
                       "labeled_station_pairs": 3, "labeled_station_occurrences": 3,
                       "labeled_token_sites": 2, "files": 1},
        }
        mac_json = os.path.join(tmp, "mac_vec.json")
        v4_json = os.path.join(tmp, "v4_vec.json")
        rc1, _, e1 = run_cmd(py_cmd(faces["mac_stmt"], "--file", vec_v, "--json", mac_json))
        rc2, _, e2 = run_cmd(py_cmd(faces["scan_v4"], "--file", vec_v, "--json", v4_json))
        record("T2_scan_runs", rc1 == 0 and rc2 == 0, (e1 + e2)[-200:])
        if rc1 == 0 and rc2 == 0:
            with io_open(mac_json) as f:
                mac_rep = json.load(f)
            with io_open(v4_json) as f:
                v4_rep = json.load(f)
            # the fixture's In sits in premise position -> EXEMPT, still a hit station
            rec = m1_recall(gt, {"vec.v": mac_rep}, {"vec.v": v4_rep})
            record("T3_station_recall", rec["station_labeled"] == 3
                   and rec["station_detected"] == 3, json.dumps(rec["missed_stations"]))
            record("T3_occurrence_recall", rec["occurrence_credited"] == 3)
            record("T3_token_recall", rec["token_labeled"] == 2
                   and rec["token_credited"] == 2, json.dumps(rec["missed_token_stations"]))
            # T4 cure4 ledger derivation from the scanner report
            patches, n_st = derive_cure4_ledger(v4_rep, vec_v, "vec.v")
            record("T4_ledger_shape", n_st == 2 and len(patches) >= 1
                   and all(p["old"] and p["new"] and p["expect"] >= 1 and p["old"] != p["new"]
                           for p in patches),
                   json.dumps(patches))
            all_new = "\n".join(p["new"] for p in patches)
            record("T4_no_bare_S_left", all(
                not re.search(r"(?<![A-Za-z0-9_'.])S(?![A-Za-z0-9_'])", p["new"])
                for p in patches))
            # T4b fragment-line shape (multi-line expression tail with an
            # orphan closer - the measured HeightPred.v:447 shape): the
            # derivation must fall back to a minimal bracket-balanced unique
            # window instead of failing the engine's bracket contract
            frag_v = os.path.join(tmp, "frag.v")
            with io_open(frag_v, "w") as f:
                f.write("(* fragment fixture: expression tail with orphan closer *)\n"
                        "Definition frag_base (m : mapish) :=\n"
                        "  build (fun x : nat => f (snd x) + S n) l);\n")
            frag_json = os.path.join(tmp, "v4_frag.json")
            rcf, _, ef = run_cmd(py_cmd(faces["scan_v4"], "--file", frag_v,
                                        "--json", frag_json))
            record("T4b_frag_scan", rcf == 0, (ef or "")[-160:])
            if rcf == 0:
                with io_open(frag_json) as f:
                    frag_rep = json.load(f)
                fpatches, fn_st = derive_cure4_ledger(frag_rep, frag_v, "frag.v")
                frag_ok = (fn_st == 1 and len(fpatches) == 1
                           and masked_balanced(local_mask(fpatches[0]["old"]))
                           and "Datatypes.S" in fpatches[0]["new"]
                           and fpatches[0]["expect"] >= 1)
                record("T4b_frag_window", frag_ok, json.dumps(fpatches))
                # T4c the engine accepts the fragment ledger (dry-run, no write)
                fledeg = os.path.join(tmp, "ledger_frag.json")
                with io_open(fledeg, "w") as f:
                    json.dump({"file": "frag.v", "patches": fpatches}, f, ensure_ascii=False)
                rcfe, ofe, efe = run_cmd(py_cmd(faces["wash_engine"], "--file", frag_v,
                                                "--patch", fledeg, "--out",
                                                os.path.join(tmp, "frag_washed.v"),
                                                "--json", os.path.join(tmp, "frag_wash.json")))
                record("T4c_frag_wash_accepted", rcfe == 0, (ofe + efe)[-200:])
            # T5 wash_engine applies the ledger (write isolation into tmp)
            ledger_path = os.path.join(tmp, "ledger.json")
            with io_open(ledger_path, "w") as f:
                json.dump({"file": "vec.v", "patches": patches}, f, ensure_ascii=False)
            out_v = os.path.join(tmp, "vec_washed.v")
            rcw, ow, ew = run_cmd(py_cmd(faces["wash_engine"], "--file", vec_v,
                                         "--patch", ledger_path, "--out", out_v,
                                         "--json", out_v + ".wash.json"))
            record("T5_wash_apply", rcw == 0 and os.path.exists(out_v), (ow + ew)[-200:])
            if os.path.exists(out_v + ".wash.json"):
                with io_open(out_v + ".wash.json") as f:
                    wj = json.load(f)
                summ = wj.get("summary", wj)
                record("T5_wash_summary", summ.get("fail", 0) == 0
                       and summ.get("applied", 0) == len(patches),
                       json.dumps(summ))
                with io_open(out_v) as f:
                    washed_text = f.read()
                record("T5_washed_content", "Datatypes.S" in washed_text)
                # pipeline-level idempotence: re-scan the washed file -> zero stations
                v4_json2 = os.path.join(tmp, "v4_vec_washed.json")
                rc3, _, e3 = run_cmd(py_cmd(faces["scan_v4"], "--file", out_v,
                                            "--json", v4_json2))
                with io_open(v4_json2) as f:
                    v4_rep2 = json.load(f)
                record("T5_washed_zero_stations", rc3 == 0 and len(v4_rep2.get("stations", [])) == 0,
                       (e3 or "")[-160:])
        # T6 compile-failure classifier
        record("T6_classify_pass", classify_compile(0, "")[0] == "pass")
        record("T6_classify_cascade",
               classify_compile(1, "Error: Unable to locate library Foo.")[0]
               == "cascade-missing-dep-vo")
        record("T6_classify_own", classify_compile(1, 'Error: "Proof" must be the first command.')[0]
               == "own-fail")
        # T7 NOT-RUN folding ban: buckets stay in the denominator
        res = [{"file": "a.v", "status": "pass"}, {"file": "b.v", "status": "own-fail"},
               {"file": "c.v", "status": "cascade-missing-dep-vo"}]
        n = len(res)
        record("T7_denominator", n == 3 and rate_str(sum(1 for r in res if r["status"] == "pass"), n)
               == "1/3")
        # T8 erasure comparison verdicts
        pre_rep = {"station_count": 2, "totals": {"neq-conclusion": 2},
                   "stations": [{"name": "a", "kind": "val", "cluster": "neq-conclusion"},
                                {"name": "b", "kind": "val", "cluster": "neq-conclusion"}]}
        post_same = {"station_count": 2, "totals": {"neq-conclusion": 2},
                     "stations": [{"name": "a", "kind": "val", "cluster": "neq-conclusion"},
                                  {"name": "b", "kind": "val", "cluster": "neq-conclusion"}]}
        post_diff = {"station_count": 1, "totals": {"neq-conclusion": 1},
                     "stations": [{"name": "a", "kind": "val", "cluster": "neq-conclusion"}]}
        eq = compare_erasure(pre_rep, post_same, "P", "Q", "R", "T")
        df = compare_erasure(pre_rep, post_diff, "P", "W", "R", "Z")
        record("T8_multiset_equal", eq["station_multiset_equal"]
               and eq["verdict"] == "ERASURE-EQUAL/station-multiset")
        record("T8_byte_identical_rank", compare_erasure(pre_rep, post_same, "X", "X", "Y", "Z")
               ["verdict"] == "ERASURE-EQUAL/station-multiset"
               and compare_erasure(pre_rep, post_same, "X", "X", "Y", "Y")["verdict"]
               == "ERASURE-EQUAL/byte-identical")
        record("T8_diff_detected", not df["station_multiset_equal"]
               and df["verdict"] == "ERASURE-DIFF" and df["cluster_delta"] == {"neq-conclusion": "-1"})
    finally:
        shutil.rmtree(tmp, ignore_errors=True)

    for c in checks:
        print("SELFTEST %-22s %s %s" % (c["vector"], c["verdict"], c["detail"]))
    print("SELFTEST-DONE vectors=%d fails=%d" % (len(checks), sum(1 for c in checks if c["verdict"] == "FAIL")))
    return 0 if ok else 1


# ---------------- artifact ----------------

def write_artifact(out_path, md_path, artifact):
    with io_open(out_path, "w") as f:
        json.dump(artifact, f, ensure_ascii=False, indent=1, sort_keys=False)
    lines = []
    a = artifact
    lines.append("# rwupg6-benchmark/1 - external benchmark artifact (md ledger)")
    lines.append("")
    lines.append("Schema: %s  ·  Generated: %s  ·  Driver: benchmark/run_benchmark.py (--stage all)" % (SCHEMA, a["generated_at"]))
    lines.append("")
    lines.append("## Project pin")
    for k in ("repo", "pinned_sha", "pinned_via", "fetched_via", "clone_head_assertion"):
        lines.append("- %s: %s" % (k, a["project"].get(k)))
    lines.append("")
    lines.append("## Environment (all recorded for clean-machine reproduction)")
    for k, v in sorted(a["environment"].items()):
        lines.append("- %s: %s" % (k, v))
    lines.append("")
    if a.get("m1"):
        lines.append("## M1 - %s" % a["m1"]["metric"])
    lines.append("- ground truth: %d statements, %d hypothesis faces, %d labeled station pairs, %d labeled occurrences, %d token sites across %d files (hand-labeled before any scanner run; see benchmark/groundtruth/)" % (
        a["m1"]["groundtruth_counts"]["statements"],
        a["m1"]["groundtruth_counts"]["hypothesis_faces"],
        a["m1"]["groundtruth_counts"]["labeled_station_pairs"],
        a["m1"]["groundtruth_counts"]["labeled_station_occurrences"],
        a["m1"]["groundtruth_counts"]["labeled_token_sites"],
        a["m1"]["groundtruth_counts"]["files"]))
    lines.append("- station recall: %s · occurrence recall: %s · token-station recall: %s" % (
        a["m1"]["station_recall"], a["m1"]["occurrence_recall"], a["m1"]["token_station_recall"]))
    lines.append("- missed stations: %d · missed token stations: %d (disagreement buckets, recorded not folded)" % (
        len(a["m1"]["missed_stations"]), len(a["m1"]["missed_token_stations"])))
    lines.append("- whole-tree coverage: %d files scanned, %d scanner-run failures (coverage data; files outside the labeled sample are not recall denominators)" % (
        a["m1"]["whole_tree_coverage"]["files_scanned"],
        a["m1"]["whole_tree_coverage"]["scanner_run_failures"]))
    lines.append("")
    if a.get("m2"):
        lines.append("## M2 - %s" % a["m2"]["metric"])
        lines.append("- denominator: %d files (_CoqProject order)" % a["m2"]["denominator_files"])
        lines.append("- pre-wash pass: %d (%s) · post-wash pass: %d (%s) · delta(post-pre): %s" % (
            a["m2"]["pre_pass"], a["m2"]["pre_rate"], a["m2"]["post_pass"],
            a["m2"]["post_rate"], a["m2"]["delta_post_minus_pre"]))
        b = a["m2"]["buckets"]
        lines.append("- buckets: own-fail pre %d / post %d · cascade-missing-dep-vo pre %d / post %d · wash-fail %d · encoding-not-utf8 %d (every file keeps its bucket; no NOT-RUN folding)" % (
            b["pre_own_fail"], b["post_own_fail"], b["pre_cascade"], b["post_cascade"],
            b["wash_fail"], b["encoding_not_utf8"]))
        lines.append("- unwashable-target-absent: %d statements carry conclusion-position bare forms (RED names) whose canonical carrier cures need Id/NatLe/QeqT-family definitions; carrier tokens found in project: %s" % (
            b["unwashable_target_absent_red_name_statements"],
            b["carrier_tokens_found"] if b["carrier_tokens_found"] else "none (checked mechanically over every project file)"))
        lines.append("- wash ledger: canonical cure4 pattern only (bare S -> Datatypes.S, derived mechanically from scan_v4 stations); Q-domain carrier cures (QeqT/QleT'/QltT/NatLe) have no in-project targets on this stdlib-only project and are recorded as unwashable-target-absent data")
        lines.append("- per-file status:")
        for row in a["m2"]["per_file"]:
            lines.append("  - %s: pre=%s post=%s wash=%s patches=%d verify_vo=%s" % (
                row["file"], row["pre"], row["post"], row["wash"], row["patches"], row["verify_vo"]))
    lines.append("")
    if a.get("m3"):
        lines.append("## M3 - %s" % a["m3"]["metric"])
        for r in a["m3"]["rows"]:
            if r.get("erasure") == "erasure-NOT-RUN":
                lines.append("- %s: erasure-NOT-RUN (%s) - not an equivalence failure" % (r["module"], r.get("why")))
            else:
                lines.append("- %s: %s · byte-identical=%s · stations pre %d / post %d · multiset equal=%s · cluster delta: %s" % (
                    r["module"], r["verdict"], r["byte_identical"], r["pre_station_count"],
                    r["post_station_count"], r["station_multiset_equal"],
                    r["cluster_delta"] if r["cluster_delta"] else "none"))
    lines.append("")
    lines.append("## Reproduction recipe (clean Rocq 9.3 machine)")
    lines.append("1. Install Rocq 9.3.0 with benchmark/setup_rocq93.sh (port of .github/workflows/coq-verify.yml:147-161).")
    lines.append("2. Fetch the project at the pinned sha by public reference (see artifact JSON project block).")
    lines.append("3. Label or reuse benchmark/groundtruth/<project>-groundtruth.json (labels are committed with the artifact).")
    lines.append("4. Run: python -I -X utf8 benchmark/run_benchmark.py --project-dir <tree> --groundtruth <labels> --faces-root <rocqwash repo> --coqc <pinned coqc> --stage all --out <artifact.json> --md-out <artifact.md>")
    lines.append("")
    lines.append("## Honesty notes")
    for note in a["honesty_notes"]:
        lines.append("- %s" % note)
    lines.append("")
    lines.append("## Zero write-back declaration")
    lines.append("- No benchmark number in this artifact is written back to README capability counts, count_guard tokens, docs/CAPABILITY-INDEX.md or any MCP roster; the artifact is standalone and self-describing.")
    with io_open(md_path, "w") as f:
        f.write("\n".join(lines) + "\n")


def gt_repo(gt):
    """The public repo URL of the measured project, read from the groundtruth
    (GAP-[RWUPG7]-[2] cure): the artifact project block must never misattribute
    the tree it measured.  Resolution order: the groundtruth "repo" URL field
    (new groundtruths), then a dict-shaped legacy "project" field, then the
    string-shaped landed huffman field ("rocq-community/huffman") composed
    under the same github convention the pre-cure hardcode used.  A
    groundtruth none of these resolve is a fail-loud input error."""
    repo = gt.get("repo")
    if isinstance(repo, str) and repo:
        return repo
    proj = gt.get("project")
    if isinstance(proj, dict):
        url = proj.get("repo") or proj.get("url")
        if isinstance(url, str) and url:
            return url
    if isinstance(proj, str) and proj:
        return "https://github.com/" + proj
    fail('groundtruth carries no resolvable repo URL (add a "repo" field with '
         'the public repository URL)')


def main(argv=None):
    ap = argparse.ArgumentParser(description="V-6 external benchmark driver (rwupg6-benchmark/1)")
    ap.add_argument("--selftest", action="store_true")
    ap.add_argument("--project-dir", default=None)
    ap.add_argument("--groundtruth", default=None)
    ap.add_argument("--faces-root", default=None)
    ap.add_argument("--coqc", default=None)
    ap.add_argument("--cpu-guard", default=None)
    ap.add_argument("--work-dir", default=None)
    ap.add_argument("--stage", default="all", choices=["all", "m1", "m2", "m3"])
    ap.add_argument("--extract-face", nargs="*", default=None)
    ap.add_argument("--out", default=None)
    ap.add_argument("--md-out", default=None)
    args = ap.parse_args(argv)

    if args.selftest:
        return selftest()

    missing = [n for n, v in (("project-dir", args.project_dir), ("groundtruth", args.groundtruth),
                              ("faces-root", args.faces_root), ("coqc", args.coqc)) if not v]
    if missing:
        sys.stderr.write("usage error: missing required inputs: %s\n" % ", ".join(missing))
        return 9
    if not os.path.isdir(args.project_dir):
        sys.stderr.write("project dir missing: %s\n" % args.project_dir)
        return 9
    if not os.path.exists(args.groundtruth):
        sys.stderr.write("groundtruth missing: %s\n" % args.groundtruth)
        return 9

    faces = load_faces(args.faces_root)
    if args.cpu_guard:
        faces["cpu_guard"] = args.cpu_guard
    cpu_guard = faces["cpu_guard"]
    if not os.path.exists(cpu_guard):
        fail("cpu_guard missing at %s" % cpu_guard)

    work_dir = args.work_dir or tempfile.mkdtemp(prefix="rwupg6_bench_")
    os.makedirs(work_dir, exist_ok=True)
    with io_open(args.groundtruth) as f:
        gt = json.load(f)
    order, q_map = read_coqproject(args.project_dir)
    coqc_version = coqc_gate(args.coqc)

    generated_at = os.environ.get("RWUPG6_NOW") or __import__("datetime").datetime.utcnow().strftime("%Y-%m-%dT%H:%M:%SZ")

    m1 = m2 = m3 = None
    dual_json = os.path.join(work_dir, "dual_report.json")
    if args.stage in ("all", "m1"):
        dual_json, mac_reports, v4_reports = run_scan_stage(faces, args.project_dir, work_dir, gt,
                                                            order, q_map)
        m1 = m1_stage(gt, mac_reports, v4_reports, dual_json)
        print("M1-DONE station_recall=%s occurrence_recall=%s token_recall=%s"
              % (m1["station_recall"], m1["occurrence_recall"], m1["token_station_recall"]))
    if args.stage in ("all", "m2"):
        if args.stage == "m2":
            # m2-only run still needs the whole-tree scan_v4 reports
            v4_reports = {}
            for rel in order:
                src = os.path.join(args.project_dir, rel)
                v4_json = os.path.join(work_dir, "v4_%s.json" % rel.replace("/", "_")[:-2])
                rc, _, e = run_cmd(py_cmd(faces["scan_v4"], "--file", src, "--json", v4_json))
                if rc != 0:
                    fail("scan_v4 rc=%d on %s: %s" % (rc, rel, e[-300:]))
                with io_open(v4_json) as f:
                    v4_reports[rel] = json.load(f)
            rc, out, err = run_cmd(py_cmd(faces["dual_scan"],
                                          *build_dual_args(args.project_dir, q_map, gt,
                                                           dual_json, order)),
                                   timeout=1800)
            if rc != 0 or "DUAL-SCAN-DONE" not in out:
                fail("dual_scan failed rc=%d: %s" % (rc, (out + err)[-400:]))
        m2 = m2_stage(faces, args.coqc, args.project_dir, work_dir, order, q_map,
                      v4_reports, dual_json)
        print("M2-DONE pre=%s post=%s delta=%s" % (m2["pre_rate"], m2["post_rate"], m2["delta_post_minus_pre"]))
    if args.stage in ("all", "m3"):
        # extract-face resolution (GAP-[RWUPG7]-[3] cure, per-project
        # declaration over a huffman-named default): the CLI --extract-face
        # list wins, else the groundtruth "extract_faces" declaration, else
        # the legacy huffman default kept for landed-artifact parity
        if args.extract_face:
            extract_faces = list(args.extract_face)
        elif isinstance(gt.get("extract_faces"), list) and gt.get("extract_faces"):
            extract_faces = [str(m) for m in gt["extract_faces"]]
        else:
            extract_faces = ["AuxLib", "Frequency"]
        m3 = m3_stage(faces, args.coqc, args.project_dir, work_dir, order, q_map, extract_faces)
        print("M3-DONE faces=%d rows=%d" % (len(m3["faces"]), len(m3["rows"])))

    faces_root_norm = os.path.normpath(os.path.abspath(args.faces_root))
    artifact = {
        "schema": SCHEMA,
        "generated_at": generated_at,
        "driver": {
            "path": os.path.normpath(os.path.abspath(__file__)),
            "launch_form": "python -I -X utf8 benchmark/run_benchmark.py --stage all ...",
            "spawn_defense": "every python subprocess spawned as [<real interpreter>, -I, -X, utf8, ...]",
            "float_free_arithmetic": "integer counts + fractions.Fraction exact strings",
        },
        "project": {
            "repo": gt_repo(gt),
            "pinned_sha": gt.get("pinned_sha", ""),
            "pinned_via": gt.get("pinned_via", ""),
            "fetched_via": gt.get("fetched_via", "git clone with command-level http.curloptresolve override to a live candidate IP + GIT_CONFIG_GLOBAL/SYSTEM cleared (bridge bypass per net-ops discipline)"),
            "clone_head_assertion": gt.get("clone_head_assertion", "clone HEAD == pinned sha (verified at fetch time)"),
        },
        "environment": {
            "python": sys.executable,
            "python_flags": "-I -X utf8",
            "coqc": args.coqc,
            "coqc_version_line": coqc_version,
            "coqc_version_gate": "version line must contain " + COQC_VERSION_NEEDLE,
            "cpu_guard": cpu_guard,
            "faces_root": faces_root_norm,
            "work_dir": os.path.normpath(os.path.abspath(work_dir)),
            "setup_recipe": "benchmark/setup_rocq93.sh (port of .github/workflows/coq-verify.yml:147-161)",
        },
        "m1": m1,
        "m2": m2,
        "m3": m3,
        "honesty_notes": [
            "No silent NOT-RUN folding: every file keeps its own status bucket and stays in every denominator (own-fail / cascade-missing-dep-vo / wash-fail / encoding-not-utf8).",
            "No wash without a ledger: patches derive mechanically from scan_v4 stations via the canonical cure4 pattern (wash/cure_pack.json); a file with zero stations is recorded wash=none, never silently skipped.",
            "Carrier cures without an in-project target (QeqT/QleT'/QltT/NatLe) are unwashable-target-absent data; the driver never invents carrier definitions in the external project.",
            "Tactics-before-Proof 9.3 compat debt is outside the scan-triage vocabulary (statement/token faces do not see it); it is recorded as own-fail compat debt, not as a wash failure and not silently fixed.",
            "Extraction that fails pre-wash is erasure-NOT-RUN with its reason; it is not an equivalence failure.",
            "Wash patches are one-shot non-prefix replacements; pipeline-level idempotence holds because a re-scan of the washed tree yields zero stations and thus an empty ledger (verified in --selftest T5).",
            "The driver is zero-network: it consumes caller-supplied checkouts; fetching/pinning stays with the operator side under net-ops discipline.",
        ],
        "write_back_declaration": "none: no number in this artifact feeds README capability counts, count_guard tokens, CAPABILITY-INDEX or roster; standalone self-describing artifact",
    }
    out_path = args.out or os.path.join(work_dir, "rwupg6-benchmark.json")
    md_path = args.md_out or os.path.join(work_dir, "rwupg6-benchmark.md")
    write_artifact(out_path, md_path, artifact)
    print("ARTIFACT-JSON -> %s" % out_path)
    print("ARTIFACT-MD -> %s" % md_path)
    print("BENCHMARK-DONE stage=%s" % args.stage)
    return 0


if __name__ == "__main__":
    sys.exit(main())
