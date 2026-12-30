#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""r4_conjunction.py - the R4 three-source extraction-audit conjunction gate (rocqwash verify/; enhancement work stream U-3).

Purpose.
    The R4 three-source reading law (cw-ci-sop clause R4, v2.2) makes
    the extraction gate verdict an AND over three sources; any single green
    source is not a PASS. Computes the three sources over caller-named
    artifacts, one evidence file per source, verdict PASS / RED / PARTIAL;
    a missing source yields PARTIAL, never PASS.
Interface.
    python3 verify/r4_conjunction.py --scope DIR [--bare-dir DIR]
    [--probe-dir DIR] [--out-dir DIR] [--selftest]. --scope is the required
    .v tree the five-pattern grep runs over (the scoped audit names the repo
    verified/ tree). --bare-dir and --probe-dir point at extraction-product
    directories (.ml / .mli faces); absent or empty means that source is
    MISSING; --out-dir receives the four evidence files.
Dependencies.
    Python 3 stdlib only. Zero compile by construction: byte-level grep and
    line counting over existing artifacts; it never extracts, never spawns a
    compiler, and never reuses the verify_vo.py version magic (semantically
    distinct, per the U-3 exclusion).
Evidence.
    --selftest covers the three vector classes on temp fixtures: all sources
    clean = PASS; each single dirty source (bare .ml magic, probe .mli magic,
    .v five-pattern station) = RED; missing source = PARTIAL rc 3; plus the
    CLI code set. A live scoped run records the current state and stations.
Exit-codes.
    0 = PASS (all present, all counts zero); 1 = RED (all present, some
    count nonzero); 2 = usage; 3 = PARTIAL (some source missing, exit stays
    nonzero); 9 = fail-loud (scope path missing or not a directory).
"""
import argparse
import hashlib
import io
import json
import os
import re
import sys
import time

sys.dont_write_bytecode = True  # zero __pycache__ on import (no repository writes; per the gate7 probe contract section 2)

PROG = "r4_conjunction"
SCHEMA = "r4-conjunction/1"
MAGIC_TOKEN = "Obj.magic"  # line-counting grep semantics, same counting rule as verify/extract_magic_check.py:157

# The five-pattern net, verbatim from cw-ci-sop clause R4 (the one-line rescan
# form for P1-P4; the v2.2 fifth mode adds the bare ordering-value family).
# Byte-level mechanical facts over full lines including uncompiled domains;
# hits are stations for per-cluster adjudication (forbidden: bare judgments),
# and the conjunction gate asks the net to come back empty (README.md:64).
FIVE_PATTERNS = [
    {"id": "P1_let_projection",
     "regex": r"Let +[A-Za-z_'][^:=]*:= *@ *[A-Za-z_][A-Za-z0-9_']*Mod\.",
     "source": "cw-ci-sop clause R4 rescan one-line form, leg 1 (projection-face Let)"},
    {"id": "P2_class_decl",
     "regex": r"^[ \t]*Class ",
     "source": "cw-ci-sop clause R4 rescan one-line form, leg 2 (Class declaration, line start)"},
    {"id": "P3_section_setoid",
     "regex": r"Section.*Setoid",
     "source": "cw-ci-sop clause R4 rescan one-line form, leg 3 (Section Setoid)"},
    {"id": "P4_context_line",
     "regex": r"Context *\{",
     "source": "cw-ci-sop clause R4 pre-scan mode 4 (every Context line, not only R : Set)"},
    {"id": "P5_bare_order_value",
     "regex": r"^Fixpoint +.*: *[Tt]ype",
     "source": "cw-ci-sop clause R4 pre-scan mode 5, v2.2 (bare ordering-value family, source-side net)"},
]
COMPILED_PATTERNS = [(p["id"], re.compile(p["regex"], re.MULTILINE)) for p in FIVE_PATTERNS]
# Fifth-mode product-side feature (adjudication detail recorded in the magic
# evidence, not a zero-gate of its own): the type-erasure bit in extraction
# products, cw-ci-sop clause R4 pre-scan mode 5 ("type <name> = __").
ERASURE_RE = re.compile(r"^\s*type\s+[^=\n]+=\s*__\s*$")

VERDICTS = {"PASS": 0, "RED": 1, "PARTIAL": 3}


def md5_of(path):
    h = hashlib.md5()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def list_files(root, exts):
    """Sorted recursive list of files under root carrying one of exts."""
    out = []
    for dirpath, _dirnames, filenames in os.walk(root):
        for name in sorted(filenames):
            if os.path.splitext(name)[1] in exts:
                out.append(os.path.join(dirpath, name))
    return sorted(out)


# --------------------------------------------------------------- source 3: five-pattern grep
def five_pattern_face(scope):
    """Byte-level grep of the five patterns over every .v under scope (full
    lines, uncompiled domains included, no comment masking; the pre-scan
    judgment domain rule, cw-ci-sop clause R4).

    Returns {"state", "patterns": [...], "stations": [...], "count", "files_scanned"}.
    """
    v_files = list_files(scope, {".v"})
    patterns = [{"id": pid, "regex": rx.pattern, "count": 0, "by_file": {}} for pid, rx in COMPILED_PATTERNS]
    stations = []
    for path in v_files:
        with io.open(path, encoding="utf-8", errors="replace") as fh:
            text = fh.read()
        for idx, (pid, rx) in enumerate(COMPILED_PATTERNS):
            hits = [(i, ln) for i, ln in enumerate(text.splitlines(), 1) if rx.search(ln)]
            if not hits:
                continue
            patterns[idx]["count"] += len(hits)
            patterns[idx]["by_file"][path] = [h[0] for h in hits]
            for lineno, line_text in hits:
                stations.append({"pattern": pid, "file": path, "line": lineno, "text": line_text})
    total = sum(p["count"] for p in patterns)
    return {"state": "MEASURED" if v_files else "MISSING",
            "scope": scope, "files_scanned": len(v_files),
            "count": total, "patterns": patterns, "stations": stations,
            "basis": ("grep -c line semantics per pattern over every .v under scope; "
                      "byte-level mechanical fact, full lines, uncompiled domains included; "
                      "clean means count 0 (README.md:64); hits are stations, not verdicts")}


# --------------------------------------------------------------- sources 1 and 2: magic faces
def magic_face(label, product_dir):
    """Dual-face Obj.magic accounting over one extraction-product directory
    (.ml and .mli faces accounted separately; any nonzero face forbids a pass,
    cw-ci-sop clause R4 iron law clause 3). Absent directory or zero products =
    MISSING (the conjunction then reads PARTIAL).

    Returns {"state", "count_ml", "count_mli", "files": [...],
             "erasure_positions": [...], "basis"}.
    """
    if not product_dir or not os.path.isdir(product_dir):
        return {"state": "MISSING", "source": label, "dir": product_dir,
                "count_ml": None, "count_mli": None, "files": [],
                "erasure_positions": [],
                "basis": "no extraction-product directory was provided or it does not exist"}
    files = []
    count_ml = 0
    count_mli = 0
    erasures = []
    for path in list_files(product_dir, {".ml", ".mli"}):
        face = "ml" if path.endswith(".ml") else "mli"
        with io.open(path, encoding="utf-8", errors="replace") as fh:
            lines = fh.read().splitlines()
        hits = [{"line": i, "text": ln} for i, ln in enumerate(lines, 1) if MAGIC_TOKEN in ln]
        erasure_hits = [{"line": i, "text": ln} for i, ln in enumerate(lines, 1) if ERASURE_RE.match(ln)]
        if face == "ml":
            count_ml += len(hits)
        else:
            count_mli += len(hits)
        for e in erasure_hits:
            erasures.append({"file": path, "line": e["line"], "text": e["text"]})
        files.append({"path": path, "face": face, "md5": md5_of(path),
                      "magic_lines": len(hits), "erasure_lines": len(erasure_hits)})
    state = "MEASURED" if files else "MISSING"
    return {"state": state, "source": label, "dir": product_dir,
            "count_ml": count_ml, "count_mli": count_mli, "files": files,
            "erasure_positions": erasures,
            "basis": ("Obj.magic line counting (grep -c semantics: several magics on one "
                      "line count once) over .ml and .mli faces accounted separately; "
                      "clean means both faces 0; empty directory reads MISSING, not clean")}


# --------------------------------------------------------------- conjunction
def conjoin(bare, probe, five):
    """The three-source AND. Any MISSING source forces PARTIAL (an incomplete
    conjunction cannot pass, and cannot be adjudicated RED at the conjunction
    level either; a dirty present source keeps RED inside the ledger)."""
    sources = {"bare": bare, "probe": probe, "five_pattern": five}
    missing = [k for k, v in sources.items() if v["state"] == "MISSING"]
    dirty = []
    for key, v in sources.items():
        if v["state"] != "MEASURED":
            continue
        if key == "five_pattern":
            if v["count"] > 0:
                dirty.append(key)
        elif v["count_ml"] > 0 or v["count_mli"] > 0:
            dirty.append(key)
    if missing:
        verdict = "PARTIAL"
    elif dirty:
        verdict = "RED"
    else:
        verdict = "PASS"
    return sources, verdict, {"missing_sources": missing, "dirty_sources": dirty}


def write_json(path, payload):
    d = os.path.dirname(os.path.abspath(path))
    if d and not os.path.isdir(d):
        os.makedirs(d, exist_ok=True)
    with io.open(path, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(payload, fh, ensure_ascii=False, indent=1)


def run(scope, bare_dir, probe_dir, out_dir):
    """One conjunction pass. Returns (exit_code, ledger)."""
    scope = os.path.abspath(scope)
    if not os.path.isdir(scope):
        print("FAIL-LOUD: scope path missing or not a directory: %s" % scope, file=sys.stderr)
        return 9, None
    bare = magic_face("bare", os.path.abspath(bare_dir) if bare_dir else None)
    probe = magic_face("probe", os.path.abspath(probe_dir) if probe_dir else None)
    five = five_pattern_face(scope)
    sources, verdict, detail = conjoin(bare, probe, five)
    code = VERDICTS[verdict]
    ledger = {"tool": PROG, "schema": SCHEMA, "ts": time.strftime("%Y-%m-%dT%H:%M:%S"),
              "scope": scope, "bare_dir": bare_dir, "probe_dir": probe_dir,
              "sources": sources, "verdict": verdict, "exit_code": code,
              "missing_sources": detail["missing_sources"],
              "dirty_sources": detail["dirty_sources"],
              "reading_law": ("R4 three-source reading law (cw-ci-sop clause R4 v2.2): "
                              "probe-shape magic, bare-shape magic and the five-pattern "
                              "grep must all come back clean; any single green source is "
                              "not a PASS; a missing source reads PARTIAL, never PASS")}
    ev_paths = {}
    if out_dir:
        os.makedirs(out_dir, exist_ok=True)
        ev_paths = {"bare": os.path.join(out_dir, "r4-evidence-bare.json"),
                    "probe": os.path.join(out_dir, "r4-evidence-probe.json"),
                    "five_pattern": os.path.join(out_dir, "r4-evidence-five-pattern.json"),
                    "conjunction": os.path.join(out_dir, "r4-conjunction.json")}
        write_json(ev_paths["bare"], {"tool": PROG, "schema": SCHEMA, "source": "bare", "ts": ledger["ts"], "face": bare})
        write_json(ev_paths["probe"], {"tool": PROG, "schema": SCHEMA, "source": "probe", "ts": ledger["ts"], "face": probe})
        write_json(ev_paths["five_pattern"], {"tool": PROG, "schema": SCHEMA, "source": "five_pattern", "ts": ledger["ts"], "face": five})
        write_json(ev_paths["conjunction"], ledger)
        ledger["evidence_files"] = ev_paths

    print("== r4 conjunction ledger (scope=%s) ==" % scope)
    print("  bare          %s ml=%s mli=%s products=%d"
          % (bare["state"], bare["count_ml"], bare["count_mli"], len(bare["files"])))
    print("  probe         %s ml=%s mli=%s products=%d"
          % (probe["state"], probe["count_ml"], probe["count_mli"], len(probe["files"])))
    print("  five_pattern  %s count=%s stations=%d files=%d"
          % (five["state"], five["count"], len(five["stations"]), five["files_scanned"]))
    for st in five["stations"]:
        print("  station %s %s:%d %s" % (st["pattern"], st["file"], st["line"], st["text"][:90]))
    for key in detail["missing_sources"]:
        print("  MISSING SOURCE: %s (PARTIAL, never PASS)" % key)
    for key in detail["dirty_sources"]:
        print("  DIRTY SOURCE: %s" % key)
    for name, path in sorted(ev_paths.items()):
        print("  evidence %s -> %s" % (name, path))
    print("VERDICT: %s" % verdict)
    return code, ledger


# --------------------------------------------------------------- selftest
def _mk(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with io.open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(text)


def selftest():
    """Three vector classes on temp fixtures, zero compile (the in-repo test
    contract exemption form of this work stream):
    class 1 all three sources clean -> PASS rc 0 with four evidence files;
    class 2 any single dirty source -> RED rc 1 (each of the three sources in
    turn: bare .ml magic, probe .mli magic, .v five-pattern station);
    class 3 one source missing -> PARTIAL rc 3 (absent directory and empty
    directory shapes); plus the CLI code set (help 0, unknown flag 2, missing
    --scope 2, missing scope path 9)."""
    import shutil
    import tempfile
    tmp = tempfile.mkdtemp(prefix="rocqwash_r4c_self_")
    try:
        clean_v = ("Definition clean_one := 1.\n"
                   "Lemma clean_l : True. Proof. exact I. Qed.\n")
        scope = os.path.join(tmp, "scope")
        bare_d = os.path.join(tmp, "bare_products")
        probe_d = os.path.join(tmp, "probe_products")
        out_d = os.path.join(tmp, "evidence")
        _mk(os.path.join(scope, "leaf.v"), clean_v)
        _mk(os.path.join(bare_d, "leaf.ml"), "let clean_one = 1\n")
        _mk(os.path.join(bare_d, "leaf.mli"), "val clean_one : int\n")
        _mk(os.path.join(probe_d, "probe_leaf.ml"), "let probe_one = 1\n")
        _mk(os.path.join(probe_d, "probe_leaf.mli"), "val probe_one : int\n")

        # class 1: all three sources clean -> PASS rc 0
        rc = run_args(["--scope", scope, "--bare-dir", bare_d,
                       "--probe-dir", probe_d, "--out-dir", out_d])
        assert rc == 0, "class1 all-clean should be PASS rc 0, got %d" % rc
        conj = json.load(io.open(os.path.join(out_d, "r4-conjunction.json"), encoding="utf-8"))
        assert conj["verdict"] == "PASS" and conj["exit_code"] == 0, conj
        assert conj["missing_sources"] == [] and conj["dirty_sources"] == [], conj
        assert conj["sources"]["bare"]["count_ml"] == 0 and conj["sources"]["bare"]["count_mli"] == 0, conj
        for name in ("r4-evidence-bare.json", "r4-evidence-probe.json",
                     "r4-evidence-five-pattern.json", "r4-conjunction.json"):
            assert os.path.isfile(os.path.join(out_d, name)), name
            json.load(io.open(os.path.join(out_d, name), encoding="utf-8"))

        # class 2a: bare source dirty (.ml face) -> RED rc 1
        _mk(os.path.join(bare_d, "leaf.ml"), "let clean_one = Obj.magic 1\n")
        rc = run_args(["--scope", scope, "--bare-dir", bare_d,
                       "--probe-dir", probe_d, "--out-dir", out_d])
        assert rc == 1, "class2a dirty bare should be RED rc 1, got %d" % rc
        conj = json.load(io.open(os.path.join(out_d, "r4-conjunction.json"), encoding="utf-8"))
        assert conj["verdict"] == "RED" and conj["dirty_sources"] == ["bare"], conj
        ev = json.load(io.open(os.path.join(out_d, "r4-evidence-bare.json"), encoding="utf-8"))
        assert ev["face"]["count_ml"] == 1 and ev["face"]["count_mli"] == 0, ev

        # class 2b: probe source dirty (.mli face, dual-face accounting) -> RED rc 1
        _mk(os.path.join(bare_d, "leaf.ml"), "let clean_one = 1\n")
        _mk(os.path.join(probe_d, "probe_leaf.mli"), "val probe_one : Obj.magic int\n")
        rc = run_args(["--scope", scope, "--bare-dir", bare_d,
                       "--probe-dir", probe_d, "--out-dir", out_d])
        assert rc == 1, "class2b dirty probe should be RED rc 1, got %d" % rc
        conj = json.load(io.open(os.path.join(out_d, "r4-conjunction.json"), encoding="utf-8"))
        assert conj["verdict"] == "RED" and conj["dirty_sources"] == ["probe"], conj
        ev = json.load(io.open(os.path.join(out_d, "r4-evidence-probe.json"), encoding="utf-8"))
        assert ev["face"]["count_mli"] == 1 and ev["face"]["count_ml"] == 0, ev

        # class 2c: five-pattern source dirty (.v station) -> RED rc 1
        _mk(os.path.join(probe_d, "probe_leaf.mli"), "val probe_one : int\n")
        _mk(os.path.join(scope, "dirty.v"), "Context {R : Set}.\nDefinition d_one := 1.\n")
        rc = run_args(["--scope", scope, "--bare-dir", bare_d,
                       "--probe-dir", probe_d, "--out-dir", out_d])
        assert rc == 1, "class2c dirty five-pattern should be RED rc 1, got %d" % rc
        conj = json.load(io.open(os.path.join(out_d, "r4-conjunction.json"), encoding="utf-8"))
        assert conj["verdict"] == "RED" and conj["dirty_sources"] == ["five_pattern"], conj
        ev = json.load(io.open(os.path.join(out_d, "r4-evidence-five-pattern.json"), encoding="utf-8"))
        assert ev["face"]["count"] == 1 and ev["face"]["stations"][0]["pattern"] == "P4_context_line", ev
        os.remove(os.path.join(scope, "dirty.v"))

        # class 3: one source missing -> PARTIAL rc 3, never PASS
        rc = run_args(["--scope", scope, "--bare-dir", bare_d,
                       "--out-dir", out_d])  # probe dir not given
        assert rc == 3, "class3 missing probe should be PARTIAL rc 3, got %d" % rc
        conj = json.load(io.open(os.path.join(out_d, "r4-conjunction.json"), encoding="utf-8"))
        assert conj["verdict"] == "PARTIAL" and conj["missing_sources"] == ["probe"], conj
        empty_d = os.path.join(tmp, "empty_products")
        os.makedirs(empty_d)
        rc = run_args(["--scope", scope, "--bare-dir", bare_d,
                       "--probe-dir", empty_d, "--out-dir", out_d])
        assert rc == 3, "class3 empty probe products should be PARTIAL rc 3, got %d" % rc
        conj = json.load(io.open(os.path.join(out_d, "r4-conjunction.json"), encoding="utf-8"))
        assert conj["verdict"] == "PARTIAL" and conj["sources"]["probe"]["state"] == "MISSING", conj
        # the present sources stay measured and evidenced under PARTIAL
        assert conj["sources"]["five_pattern"]["state"] == "MEASURED", conj

        # CLI codes: help 0, unknown flag 2, missing --scope 2, missing scope path 9
        assert run_args(["--help"]) == 0
        assert run_args(["--bogus"]) == 2
        assert run_args([]) == 2
        assert run_args(["--scope", os.path.join(tmp, "gone")]) == 9
        print("R4-CONJUNCTION-SELFTEST PASS: class1 all-clean PASS rc0 / class2 dirty-per-source "
              "RED rc1 (bare ml, probe mli, five-pattern station) / class3 missing-source PARTIAL rc3 "
              "(absent and empty shapes) / CLI codes 0-2-9, evidence files parse, ten judgments green")
        return 0
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


# CLI form follows verify/extract_magic_check.py: --help 0; unknown flag or
# missing --scope = 2; missing scope path on disk = 9 fail-loud; verdicts
# PASS 0 / RED 1 / PARTIAL 3 (nonzero so an incomplete conjunction never
# masquerades as success in a gate pipeline).
def run_args(argv):
    sys.argv = [PROG] + list(argv)
    try:
        main()
    except SystemExit as e:
        return e.code if isinstance(e.code, int) else 1
    return 0


def main():
    ap = argparse.ArgumentParser(
        prog=PROG,
        description="R4 three-source extraction-audit conjunction gate "
                    "(bare magic=0 AND probe dual-face magic=0 AND five-pattern grep=0; "
                    "missing source = PARTIAL, never PASS)")
    ap.add_argument("--scope", default=None,
                    help=".v tree the five-pattern grep runs over (required; "
                         "the scoped audit names the repo verified/ tree)")
    ap.add_argument("--bare-dir", default=None,
                    help="bare full-extraction product directory (.ml/.mli); absent = source MISSING")
    ap.add_argument("--probe-dir", default=None,
                    help="probe extraction product directory (.ml/.mli); absent = source MISSING")
    ap.add_argument("--out-dir", default=None,
                    help="directory for the four evidence files (three sources + conjunction)")
    ap.add_argument("--selftest", action="store_true", help="embedded three-class vector selftest")
    args = ap.parse_args()

    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

    if args.selftest:
        sys.exit(selftest())

    scope = args.scope
    if not scope:
        ap.error("--scope is required (the .v tree to grep; "
                 "use the repo verified/ tree for the scoped audit)")
    code, _ledger = run(scope=scope, bare_dir=args.bare_dir, probe_dir=args.probe_dir,
                        out_dir=args.out_dir)
    sys.exit(code)


if __name__ == "__main__":
    main()
