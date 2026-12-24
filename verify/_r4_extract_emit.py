#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""_r4_extract_emit.py - the R4 extraction emission lane for the verified/
tree (rocqwash verify/; enhancement work stream V-1, wave RW-UPG6-20261224).

Purpose.
    Produce the bare and probe extraction products that the three-source
    gate (verify/r4_conjunction.py) reads for the repo-scoped conjunction.
    Before this lane the verified/ scope carried no extraction products, so
    the repo-scoped reading stayed PARTIAL with two missing sources. Per
    source module the lane copies the .v sources into a throwaway world
    (source copies only, never a stale .vo), compiles every module with the
    pinned Rocq 9.3.0 coqc in dependency order, then runs two extraction
    legs per module, each in its own scratch directory so per-module
    accounting stays clean: the bare leg carries every top-level statement
    name of the module in ONE Separate Extraction command (the
    single-command multi-name rule, cw-ci-sop gate7), and the probe leg
    carries the cross-module referenced subset in one Extraction command.
    The lane is an emitter, not a judge: it reports Obj.magic line counts
    and type-erasure positions per product and leaves the verdict to the
    conjunction gate alone. The counting constants mirror the gate's own
    definitions (verify/r4_conjunction.py:46 and :74) without redefining
    them.

Interface.
    python -I verify/_r4_extract_emit.py --repo DIR --bare-dir DIR
        --probe-dir DIR --evidence FILE [--src DIR] [--coqc PATH]
        [--ocaml-bin DIR] [--tools-dir DIR]
    --bare-dir and --probe-dir must be absent or empty (fail-loud
    otherwise, so a stale product can never ride into a fresh landing).
    The evidence file must not sit inside either product directory.

Dependencies.
    Python 3 stdlib only. The coqc binary is resolved in one fixed order
    (cross-machine form, wave RW-UPG7-20261224 G-6): the explicit --coqc
    argument first, then the environment variable ROCWASH_COQC, then
    shutil.which("coqc") on PATH, then the pinned path
    D:/ComplexAnalysis/attn/ocaml_work_20261101/opam-root/default/bin/coqc.exe
    as the last choice. An explicit --coqc that is missing on disk fails
    loud immediately (a user instruction is never silently fallen
    through); an env candidate that is set but missing falls through with
    a loud stderr note; when no candidate resolves the lane fails loud
    naming every candidate tried. The resolved binary is invoked by
    absolute path, never a bare PATH name, and its resolution source
    (flag/env/path/pinned) plus the candidates tried are recorded in the
    evidence document. The version gate below still pins Rocq 9.3, so
    whichever candidate resolves must be a 9.3 coqc. Every coqc and
    ocaml invocation is wrapped by tools/cpu_guard.sh (-Direct: one
    compile in flight at a time from this serial lane, exit code
    passthrough). The ocaml compile leg reuses tools/_abl1_4b_compile.py
    with the pinned opam bin prepended to PATH; when ocamlc/ocamldep are
    absent from that bin the leg is recorded skipped loudly, never
    silently. Zero network, zero floats.

Evidence.
    --evidence receives one JSON document (schema rocqwash-r4-extract-emit/1,
    sorted keys): the version gate reading, the per-module statement lists,
    the dependency order, compile results, both extraction legs with
    per-file magic/erasure accounting and md5s, the ocaml leg verdict, and
    the compile-red cluster record. A module that fails to compile is
    recorded with its output tail and excluded from emission loudly (the
    full cluster map is always completed; extraction products exist for
    exactly the compiled set, and this document is where that boundary
    lives). The document carries a standards field naming the discipline
    set this lane ran under.

Exit-codes.
    0 = emission completed (full set, or partial set with the compile-red
    exclusion recorded loud in the document, the COMPILE-RED stdout lines,
    and the final marker); 1 = fail-loud (version gate red, extraction leg
    red on a compiled module, dependency cycle, non-empty destination,
    missing coqc: explicit --coqc absent on disk, or no candidate
    resolving); 2 = usage.
"""

import argparse
import hashlib
import io
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time

sys.dont_write_bytecode = True  # zero __pycache__ on import (shared-clone hygiene, GAP-[RWUPG6]-[11])

PROG = "_r4_extract_emit"
SCHEMA = "rocqwash-r4-extract-emit/1"
MAGIC_TOKEN = "Obj.magic"  # line-counting grep semantics, mirror of verify/r4_conjunction.py:46
ERASURE_RE = re.compile(r"^\s*type\s+[^=\n]+=\s*__\s*$")  # mirror of verify/r4_conjunction.py:74
DEFAULT_COQC = "D:/ComplexAnalysis/attn/ocaml_work_20261101/opam-root/default/bin/coqc.exe"
DEFAULT_OCAML_BIN = "D:/ComplexAnalysis/attn/ocaml_work_20261101/opam-root/default/bin"
ENV_COQC = "ROCWASH_COQC"  # env candidate in the coqc resolution order (G-6)

STMT_RE = re.compile(
    r"^(Fixpoint|CoFixpoint|Definition|Theorem|Lemma|Corollary|Proposition"
    r"|Example|Remark|Fact|Inductive|CoInductive|Record|Structure|Class|Instance|Let)"
    r" +([A-Za-z_'][A-Za-z0-9_']*)")
NAME_TOKEN_RE = re.compile(r"[A-Za-z_'][A-Za-z0-9_']*")
VERSION_RE = re.compile(r"version (\d+)\.(\d+)")


def fail(msg):
    sys.stderr.write("FAIL-LOUD: %s\n" % msg)
    return 1


def resolve_coqc(flag_value):
    """Fixed coqc resolution order (G-6, wave RW-UPG7-20261224): the
    explicit --coqc argument first, then the ROCWASH_COQC environment
    variable, then shutil.which("coqc") on PATH, then the pinned path as
    the last choice. Returns (path, source, candidates, error): path is
    the resolved coqc used for every invocation, source is one of
    flag/env/path/pinned, candidates is the full tried list recorded in
    the evidence document, and error is a fail-loud message or None. An
    explicit flag missing on disk is a hard fail right here (a user
    instruction is never silently fallen through); an env candidate that
    is set but missing falls through with a loud stderr note; when no
    candidate resolves the error names every candidate with its
    set/found/missing status. The version gate in main still pins Rocq
    9.3 regardless of which candidate resolves."""
    tried = [{"candidate": "--coqc argument", "value": flag_value,
              "outcome": "not given" if not flag_value else None}]
    if flag_value:
        if os.path.isfile(flag_value):
            tried[-1]["outcome"] = "selected"
            return flag_value, "flag", tried, None
        tried[-1]["outcome"] = "set but missing on disk - fail loud"
        return None, None, tried, (
            "explicit --coqc missing on disk: %s (a user instruction is never "
            "silently fallen through)" % flag_value)
    env_value = os.environ.get(ENV_COQC)
    tried.append({"candidate": "env %s" % ENV_COQC, "value": env_value,
                  "outcome": "not set"})
    if env_value:
        if os.path.isfile(env_value):
            tried[-1]["outcome"] = "selected"
            return env_value, "env", tried, None
        tried[-1]["outcome"] = "set but missing on disk - fell through"
        sys.stderr.write("NOTE-LOUD: env %s=%s is not a file on disk - falling "
                         "through to the next candidate\n" % (ENV_COQC, env_value))
    which_value = shutil.which("coqc")
    tried.append({"candidate": "shutil.which(\"coqc\")", "value": which_value,
                  "outcome": "not found on PATH" if not which_value else None})
    if which_value:
        # shutil.which may return a relative path for a relative PATH entry;
        # this lane invokes coqc by absolute path only
        which_value = os.path.abspath(which_value)
        tried[-1]["value"] = which_value
        tried[-1]["outcome"] = "selected"
        return which_value, "path", tried, None
    tried.append({"candidate": "pinned default", "value": DEFAULT_COQC,
                  "outcome": None})
    if os.path.isfile(DEFAULT_COQC):
        tried[-1]["outcome"] = "selected"
        return DEFAULT_COQC, "pinned", tried, None
    tried[-1]["outcome"] = "missing on disk"
    return None, None, tried, (
        "no coqc candidate resolved - candidates tried: " +
        "; ".join("%s: value=%r, %s" % (c["candidate"], c["value"], c["outcome"])
                  for c in tried))


def md5_of(path):
    h = hashlib.md5()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def magic_erasure_counts(path):
    """Line counts mirroring the gate's own accounting: lines carrying the
    Obj.magic token (grep -c semantics) and type-erasure positions."""
    with io.open(path, encoding="utf-8", errors="replace") as fh:
        lines = fh.read().splitlines()
    magic = sum(1 for ln in lines if MAGIC_TOKEN in ln)
    erasure = [{"line": i, "text": ln.strip()} for i, ln in enumerate(lines, 1)
               if ERASURE_RE.match(ln)]
    return magic, erasure


def parse_module(path):
    """One .v file -> (ordered statement names, tree-internal Require deps)."""
    names = []
    deps = []
    with io.open(path, encoding="utf-8", errors="replace") as fh:
        text = fh.read()
    for line in text.splitlines():
        m = STMT_RE.match(line)
        if m and m.group(2) not in names:
            names.append(m.group(2))
        stripped = line.strip()
        if stripped.startswith(("Require", "From ")) and "Require" in stripped:
            for tok in NAME_TOKEN_RE.findall(stripped.split("Require", 1)[1]):
                deps.append(tok)
    return names, deps


def topo_order(module_map, dep_graph):
    """Deterministic Kahn ordering (lexicographic tie-break); cycle = fail."""
    order = []
    remaining = dict((m, set(d)) for m, d in dep_graph.items())
    ready = sorted(m for m, d in remaining.items() if not d)
    while ready:
        mod = ready.pop(0)
        order.append(mod)
        del remaining[mod]
        for m, d in remaining.items():
            if mod in d:
                d.discard(mod)
                if not d and m not in order and m not in ready:
                    ready.append(m)
        ready = sorted(set(ready))
    if remaining:
        return None, sorted(remaining)
    return order, []


def guarded_run(cmd, cwd, env=None):
    """One subprocess through tools/cpu_guard.sh -Direct (thermal wrap,
    exit-code passthrough). Returns (rc, combined output tail)."""
    wrapper = ["bash", CPU_GUARD, "-Direct", "--"] + cmd
    proc = subprocess.run(wrapper, cwd=cwd, env=env,
                          stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    out = proc.stdout.decode("utf-8", errors="replace")
    return proc.returncode, out[-4000:]


def main(argv=None):
    ap = argparse.ArgumentParser(
        prog=PROG,
        description="R4 extraction emission lane: bare + probe products per "
                    "verified/ module under the pinned Rocq 9.3.0 coqc "
                    "(emitter only; the verdict stays with r4_conjunction.py)")
    ap.add_argument("--repo", required=True, help="repository root")
    ap.add_argument("--src", default=None, help="source tree (default <repo>/verified)")
    ap.add_argument("--bare-dir", required=True, help="destination for bare products (absent or empty)")
    ap.add_argument("--probe-dir", required=True, help="destination for probe products (absent or empty)")
    ap.add_argument("--evidence", required=True, help="path for the emission evidence JSON (outside both product dirs)")
    ap.add_argument("--coqc", default=None,
                    help="coqc binary; fixed resolution order: this argument "
                         "first, then env ROCWASH_COQC, then shutil.which on "
                         "PATH, then the pinned path as the last choice; an "
                         "explicit argument missing on disk fails loud and "
                         "so does no candidate resolving")
    ap.add_argument("--ocaml-bin", default=DEFAULT_OCAML_BIN, help="pinned opam bin for the ocaml leg")
    ap.add_argument("--tools-dir", default=None, help="tools dir (default <repo>/tools)")
    args = ap.parse_args(argv)

    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

    # ---- 0. coqc resolution (G-6 fixed order: flag > env > PATH > pinned)
    coqc_resolved, coqc_source, coqc_candidates, coqc_error = resolve_coqc(args.coqc)
    if coqc_error:
        return fail(coqc_error)

    repo = os.path.abspath(args.repo)
    src = os.path.abspath(args.src) if args.src else os.path.join(repo, "verified")
    tools_dir = os.path.abspath(args.tools_dir) if args.tools_dir else os.path.join(repo, "tools")
    global CPU_GUARD
    CPU_GUARD = os.path.join(tools_dir, "cpu_guard.sh")

    for label, path in (("--coqc", coqc_resolved), ("cpu_guard wrapper", CPU_GUARD),
                        ("_abl1_4b_compile.py", os.path.join(tools_dir, "_abl1_4b_compile.py"))):
        if not os.path.isfile(path):
            return fail("%s missing on disk: %s" % (label, path))
    if not os.path.isdir(src):
        return fail("source tree missing: %s" % src)
    for dest in (args.bare_dir, args.probe_dir):
        if os.path.isdir(dest) and os.listdir(dest):
            return fail("destination %s is not empty - pass an absent or empty "
                        "directory so no stale product rides into this landing" % dest)
    ev_abspath = os.path.abspath(args.evidence)
    for dest in (os.path.abspath(args.bare_dir), os.path.abspath(args.probe_dir)):
        if ev_abspath.startswith(dest + os.sep) or ev_abspath == dest:
            return fail("--evidence must live outside both product directories")

    # ---- 1. version gate (the coq-verify lane's own gate shape: major.minor == 9.3)
    rc, out = guarded_run([coqc_resolved, "--version"], repo)
    m = VERSION_RE.search(out)
    if rc != 0 or not m or (int(m.group(1)), int(m.group(2))) != (9, 3):
        return fail("version gate red: coqc rc=%d version line=%r - this lane "
                    "pins Rocq 9.3 and never audits under another generation" % (rc, out[:200]))
    version_line = out.strip().splitlines()[0] if out.strip() else ""

    # ---- 2. discover modules (unique basenames are the flat logical names)
    modules = {}
    for dirpath, _dirs, files in os.walk(src):
        for name in sorted(files):
            if name.endswith(".v"):
                base = name[:-2]
                if base in modules:
                    return fail("duplicate module basename %s under %s - the flat "
                                "logical-name world would be ambiguous" % (base, src))
                modules[base] = os.path.join(dirpath, name)
    if not modules:
        return fail("no .v module under %s" % src)

    parsed = {}
    for base, path in modules.items():
        names, deps = parse_module(path)
        parsed[base] = {"statements": names,
                        "deps": sorted(set(d for d in deps if d in modules and d != base))}
        unknown = sorted(set(d for d in deps if d not in modules and d != base))
        parsed[base]["external_requires"] = unknown

    order, cycle = topo_order(modules, dict((b, v["deps"]) for b, v in parsed.items()))
    if order is None:
        return fail("dependency cycle among: %s" % ", ".join(cycle))

    # ---- 3. throwaway world: source copies only, no stale .vo can mask an edit
    world = tempfile.mkdtemp(prefix="r4_emit_world_")
    scratch_root = os.path.join(world, "legs")
    os.makedirs(scratch_root, exist_ok=True)
    logs = []
    for base in order:
        rel = os.path.relpath(modules[base], src)
        dest = os.path.join(world, rel)
        os.makedirs(os.path.dirname(dest), exist_ok=True)
        shutil.copy2(modules[base], dest)
    q_dirs = sorted(set(os.path.dirname(os.path.join(world, os.path.relpath(modules[b], src)))
                        for b in order))

    def q_args():
        out = []
        for d in q_dirs:
            out += ["-Q", d, ""]
        return out

    # ---- 4. compile every module in dependency order (full cluster map:
    # a compile red is recorded with its tail and the map continues, so the
    # emission states exactly which modules carry extraction evidence; a
    # module blocked by a red dependency fails its own Require and lands in
    # the same loud record)
    compile_results = {}
    compile_red = []
    for base in order:
        target = os.path.join(world, os.path.relpath(modules[base], src))
        rc, out = guarded_run([coqc_resolved, "-native-compiler", "no", "-q"] + q_args() + [target], world)
        compile_results[base] = rc
        logs.append({"module": base, "rc": rc})
        if rc != 0:
            compile_red.append({"module": base, "rc": rc, "tail": out[-1500:]})
            print("COMPILE-RED %s rc=%d (tail kept in evidence; module excluded from emission loudly)"
                  % (base, rc))

    # ---- 5. per-module extraction legs
    all_text = {}
    for base, path in modules.items():
        with io.open(path, encoding="utf-8", errors="replace") as fh:
            all_text[base] = fh.read()

    module_records = []
    totals = {"bare_magic": 0, "bare_erasure": 0, "probe_magic": 0, "probe_erasure": 0,
              "bare_files": 0, "probe_files": 0}
    # Separate Extraction output is per-closure: the stdlib faces each leg
    # emits (Datatypes/Nat/Ascii/...) are trimmed to that closure and differ
    # in bytes across legs by design. The ocaml compile leg therefore runs
    # per leg, inside the leg's own scratch directory - one self-consistent
    # extraction event per compile, never a mixed union across events.
    ocamlc = os.path.join(args.ocaml_bin, "ocamlc.exe")
    ocamldep = os.path.join(args.ocaml_bin, "ocamldep.exe")
    has_ocaml = os.path.isfile(ocamlc) and os.path.isfile(ocamldep)
    env_ocaml = None
    abl = os.path.join(tools_dir, "_abl1_4b_compile.py")
    if has_ocaml:
        env_ocaml = dict(os.environ)
        env_ocaml["PATH"] = args.ocaml_bin + os.pathsep + env_ocaml.get("PATH", "")
    ocaml_results = []
    for base in order:
        rec = {"module": base, "compile_rc": compile_results[base],
               "statements": parsed[base]["statements"],
               "deps": parsed[base]["deps"], "legs": {}}
        if compile_results[base] != 0:
            rec["legs"]["bare"] = {"state": "skipped",
                                   "reason": "module compile-red (rc=%s); recorded loud, never silently"
                                             % compile_results[base]}
            rec["legs"]["probe"] = {"state": "skipped",
                                    "reason": "module compile-red (rc=%s); recorded loud, never silently"
                                              % compile_results[base]}
            module_records.append(rec)
            continue
        os.makedirs(os.path.join(scratch_root, base, "bare"), exist_ok=True)
        os.makedirs(os.path.join(scratch_root, base, "probe"), exist_ok=True)

        # bare leg: one Separate Extraction command, every statement name, qualified
        if not parsed[base]["statements"]:
            rec["legs"]["bare"] = {"state": "skipped",
                                   "reason": "module declares zero top-level statements"}
        else:
            scratch = os.path.join(scratch_root, base, "bare")
            driver = os.path.join(scratch, "bare_leg_%s.v" % base)
            with io.open(driver, "w", encoding="utf-8", newline="\n") as fh:
                fh.write("From Stdlib Require Import Extraction.\n"
                         "Require %s.\nSeparate Extraction %s.\n"
                         % (base, " ".join("%s.%s" % (base, n) for n in parsed[base]["statements"])))
            rc, out = guarded_run([coqc_resolved, "-native-compiler", "no", "-q"] + q_args() + [driver], scratch)
            ml = os.path.join(scratch, "%s.ml" % base)
            mli = os.path.join(scratch, "%s.mli" % base)
            produced = sorted(f for f in os.listdir(scratch) if f.endswith((".ml", ".mli")))
            if rc != 0 or not os.path.isfile(ml):
                sys.stderr.write("kept world for post-mortem: %s\n" % world)
                sys.stderr.write("BARE-LEG-RED %s rc=%d tail:\n%s\n" % (base, rc, out))
                return fail("bare extraction leg red for %s (rc=%d, %s.ml absent)"
                            % (base, rc, base))
            leg = {"state": "emitted", "command": "Separate Extraction (single command, %d names)"
                   % len(parsed[base]["statements"]), "produced": produced}
            dest = os.path.abspath(args.bare_dir)
            os.makedirs(dest, exist_ok=True)
            files = []
            for srcname, landed in ((os.path.basename(ml), "%s.ml" % base),
                                    (os.path.basename(mli), "%s.mli" % base)):
                spath = os.path.join(scratch, srcname)
                if not os.path.isfile(spath):
                    continue
                dpath = os.path.join(dest, landed)
                shutil.copy2(spath, dpath)
                magic, erasure = magic_erasure_counts(dpath)
                totals["bare_magic"] += magic
                totals["bare_erasure"] += len(erasure)
                totals["bare_files"] += 1
                files.append({"file": landed, "md5": md5_of(dpath),
                              "magic_lines": magic, "erasure_positions": erasure})
            leg["files"] = files
            if has_ocaml:
                orc, oout = guarded_run([sys.executable, "-I", "-B", abl, scratch], repo, env=env_ocaml)
                leg["ocaml"] = {"rc": orc, "compiled_all": "COMPILED-ALL" in oout}
                ocaml_results.append({"module": base, "rc": orc,
                                      "compiled_all": leg["ocaml"]["compiled_all"]})
                if orc != 0 or not leg["ocaml"]["compiled_all"]:
                    print("OCAML-LEG-RED %s rc=%d (tail in leg record)" % (base, orc))
            rec["legs"]["bare"] = leg

        # probe leg: one Extraction command over the cross-module referenced subset
        refs = [n for n in parsed[base]["statements"]
                if any(re.search(r"\b%s\b" % re.escape(n), t)
                       for other, t in all_text.items() if other != base)]
        if not refs:
            rec["legs"]["probe"] = {"state": "skipped",
                                    "reason": "no other tree module references any statement of this module"}
        else:
            scratch = os.path.join(scratch_root, base, "probe")
            driver = os.path.join(scratch, "probe_leg_%s.v" % base)
            with io.open(driver, "w", encoding="utf-8", newline="\n") as fh:
                fh.write('From Stdlib Require Import Extraction.\n'
                         'Require %s.\nExtraction "probe_%s.ml" %s.\n'
                         % (base, base, " ".join("%s.%s" % (base, n) for n in refs)))
            rc, out = guarded_run([coqc_resolved, "-native-compiler", "no", "-q"] + q_args() + [driver], scratch)
            ml = os.path.join(scratch, "probe_%s.ml" % base)
            mli = os.path.join(scratch, "probe_%s.mli" % base)
            produced = sorted(f for f in os.listdir(scratch) if f.endswith((".ml", ".mli")))
            if rc != 0 or not os.path.isfile(ml):
                sys.stderr.write("kept world for post-mortem: %s\n" % world)
                sys.stderr.write("PROBE-LEG-RED %s rc=%d tail:\n%s\n" % (base, rc, out))
                return fail("probe extraction leg red for %s (rc=%d, probe_%s.ml absent)"
                            % (base, rc, base))
            leg = {"state": "emitted", "command": 'Extraction "probe_%s.ml" (referenced closure, %d names)'
                   % (base, len(refs)), "referenced_subset": refs, "produced": produced}
            dest = os.path.abspath(args.probe_dir)
            os.makedirs(dest, exist_ok=True)
            files = []
            for srcname in (os.path.basename(ml), os.path.basename(mli)):
                landed = srcname
                spath = os.path.join(scratch, srcname)
                if not os.path.isfile(spath):
                    continue
                dpath = os.path.join(dest, landed)
                shutil.copy2(spath, dpath)
                magic, erasure = magic_erasure_counts(dpath)
                totals["probe_magic"] += magic
                totals["probe_erasure"] += len(erasure)
                totals["probe_files"] += 1
                files.append({"file": landed, "md5": md5_of(dpath),
                              "magic_lines": magic, "erasure_positions": erasure})
            leg["files"] = files
            rec["legs"]["probe"] = leg
        module_records.append(rec)
        print("  module %-34s statements=%-4d bare=%s probe=%s"
              % (base, len(parsed[base]["statements"]),
                 rec["legs"]["bare"].get("state", "?"), rec["legs"]["probe"].get("state", "?")))

    # ---- 6. ocaml compile leg summary (the per-leg compiles ran inside the
    # bare-leg block; this section only reports)
    if not has_ocaml:
        ocaml_leg = {"state": "skipped", "legs": [],
                     "reason": "ocamlc/ocamldep absent from the pinned bin %s - recorded loud, never silent" % args.ocaml_bin}
        print("OCAML-LEG: skipped (%s)" % ocaml_leg["reason"])
    else:
        red_legs = [r for r in ocaml_results if r["rc"] != 0 or not r["compiled_all"]]
        ocaml_leg = {"state": "ran", "legs": ocaml_results,
                     "legs_green": len(ocaml_results) - len(red_legs),
                     "legs_red": [r["module"] for r in red_legs]}
        if red_legs:
            print("OCAML-LEG: %d/%d legs green, red: %s - extraction compile debt is data"
                  % (ocaml_leg["legs_green"], len(ocaml_results), ", ".join(r["module"] for r in red_legs)))
        else:
            print("OCAML-LEG: %d/%d legs green (per-leg mli-first fixpoint compile)" % (len(ocaml_results), len(ocaml_results)))

    # ---- 7. evidence document
    evidence = {
        "tool": PROG, "schema": SCHEMA,
        "ts": time.strftime("%Y-%m-%dT%H:%M:%S"),
        "repo": repo, "src": src, "coqc": coqc_resolved,
        "coqc_source": coqc_source,
        "coqc_candidates_tried": coqc_candidates,
        "coqc_version_line": version_line,
        "dependency_order": order,
        "modules": module_records, "totals": totals,
        "compile_red": compile_red,
        "ocaml_leg": ocaml_leg, "compile_log": logs,
        "standards": {
            "interpreter": "real python invoked -I; byte-code writing disabled in-lane",
            "float": "zero floating point in this lane",
            "network": "zero network",
            "compile_wrap": "every coqc and ocaml invocation rides tools/cpu_guard.sh -Direct",
            "judge_separation": "emitter only; the verdict belongs to verify/r4_conjunction.py",
            "read_only_faces": "verify/r4_conjunction.py untouched by this lane",
            "counting_mirror": "MAGIC_TOKEN and ERASURE_RE mirror verify/r4_conjunction.py:46/:74 without redefining them",
        },
    }
    ev_dir = os.path.dirname(ev_abspath)
    if ev_dir and not os.path.isdir(ev_dir):
        os.makedirs(ev_dir, exist_ok=True)
    with io.open(ev_abspath, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(evidence, fh, ensure_ascii=False, indent=1, sort_keys=True)

    print("totals: bare magic=%d erasure=%d files=%d | probe magic=%d erasure=%d files=%d"
          % (totals["bare_magic"], totals["bare_erasure"], totals["bare_files"],
             totals["probe_magic"], totals["probe_erasure"], totals["probe_files"]))
    print("evidence -> %s" % ev_abspath)
    shutil.rmtree(world, ignore_errors=True)
    if compile_red:
        print("R4-EXTRACT-EMIT PASS (partial emission: %d of %d modules compile-red and loudly "
              "excluded - %s; %d bare + %d probe products landed for the compiled set)"
              % (len(compile_red), len(order),
                 ", ".join(r["module"] for r in compile_red),
                 totals["bare_files"], totals["probe_files"]))
    else:
        print("R4-EXTRACT-EMIT PASS (full emission: all %d modules compiled, "
              "%d bare + %d probe products landed)"
              % (len(order), totals["bare_files"], totals["probe_files"]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
