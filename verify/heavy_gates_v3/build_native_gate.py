#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""build_native_gate.py - build the native gate executable rw_coq_gates.exe
for the heavy_gates_v3 model family (wave TG-WAVE-20261226, package W1-A1;
discussion-draft section 9 Wave 1 item 1, "native verifier build").

Purpose.  Extract the kernel-verified Coq gate models to OCaml and compile
  them with the opam toolchain into one native executable.  Zero hand
  translation: the extracted .ml modules (produced by the Extraction
  commands inside the model .v files themselves) are linked with a thin
  line-protocol driver (rw_gates_driver.ml) whose every verdict is a
  direct call into the extracted functions.  Build staging happens in a
  fresh temporary work directory, never inside the repository tree.
Interface.  CLI only.
  --models-dir DIR  model .v directory (default repo verified/heavy_gates_v3)
  --driver PATH     rw_gates_driver.ml path (default beside this script)
  --coqc PATH       pinned coqc.exe (default the desk opam 9.3.0 path)
  --ocamlopt PATH   pinned ocamlopt (default beside coqc; fallback ocamlc)
  --out PATH        copy the built executable here (default: keep it in the
                    work directory and only report its path)
  --json PATH       write the build receipt JSON (sha256, toolchain, rc)
  --stdout-json     print the receipt JSON to stdout as the last line
Exit-codes.  0 built and sha256 recorded / 1 any step failed (fail loud,
  the failing step's command and rc are printed; no fallback judgment is
  ever synthesized).  2 usage.
Dependencies.  Python 3 stdlib only; the pinned Rocq 9.3.0 binaries and
  the opam OCaml toolchain.  The environment rides the frozen host-env
  snapshot (DLL-death law) with PATH extended by the opam bin and the
  mingw sys-root bin (x86_64-w64-mingw32-gcc for ocamlopt linking).
"""
import argparse
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile

PROG = "heavy_gates_v3_build_native_gate"
SCHEMA = "rocqwash-heavy-gates-v3-build-receipt/1"

REPO_ROOT = os.path.dirname(os.path.dirname(
    os.path.dirname(os.path.abspath(__file__))))
MODELS_DEFAULT = os.path.join(REPO_ROOT, "verified", "heavy_gates_v3")
DRIVER_DEFAULT = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                              "rw_gates_driver.ml")
COQBIN_DEFAULT = ("D:/ComplexAnalysis/attn/ocaml_work_20261101/opam-root/"
                  "default/bin")
CYGBIN_DEFAULT = ("D:/ComplexAnalysis/attn/ocaml_work_20261101/opam-root/"
                  ".cygwin/root/bin")
HOST_ENV = (r"D:\ComplexAnalysis\attn\_rw-upg8-20261225"
            r"\scripts\host-env.json")
BUILD_ORDER = ("grade_token_bridge.v", "joint_heavy_gate.v",
               "split_release_gate.v", "all_gates.v")


def build_env():
    env = dict(os.environ)
    try:
        snap = json.load(open(HOST_ENV, encoding="utf-8"))
        vars_ = snap.get("variables", snap)
        if isinstance(vars_, dict):
            for k, v in vars_.items():
                if isinstance(k, str) and isinstance(v, str) and k != "PATH":
                    env[k] = v
    except Exception as e:
        print("ENV-SNAP-WARN:", str(e)[:100])
    env["PATH"] = COQBIN_DEFAULT + os.pathsep + CYGBIN_DEFAULT + os.pathsep \
        + env.get("PATH", "")
    return env


def run(cmd, cwd, env, timeout=600):
    return subprocess.run(cmd, cwd=cwd, env=env, timeout=timeout,
                          stdout=subprocess.PIPE, stderr=subprocess.STDOUT)


def sha256_file(p):
    h = hashlib.sha256()
    with open(p, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 16), b""):
            h.update(chunk)
    return h.hexdigest()


def main():
    ap = argparse.ArgumentParser(prog=PROG)
    ap.add_argument("--models-dir", default=MODELS_DEFAULT)
    ap.add_argument("--driver", default=DRIVER_DEFAULT)
    ap.add_argument("--coqc", default=os.path.join(COQBIN_DEFAULT, "coqc.exe"))
    ap.add_argument("--ocamlopt",
                    default=os.path.join(COQBIN_DEFAULT, "ocamlopt.exe"))
    ap.add_argument("--ocamlc",
                    default=os.path.join(COQBIN_DEFAULT, "ocamlc.exe"))
    ap.add_argument("--work-dir", default=None)
    ap.add_argument("--out", default=None)
    ap.add_argument("--json", dest="json_out", default=None)
    ap.add_argument("--stdout-json", action="store_true")
    args = ap.parse_args()

    for m in BUILD_ORDER:
        if not os.path.isfile(os.path.join(args.models_dir, m)):
            print("%s-RED: model file absent: %s" % (PROG, m))
            sys.exit(1)
    if not os.path.isfile(args.driver):
        print("%s-RED: driver absent: %s" % (PROG, args.driver))
        sys.exit(1)

    env = build_env()
    work = args.work_dir or tempfile.mkdtemp(prefix="rw_coq_gates_build_")
    os.makedirs(work, exist_ok=True)
    receipt = {"schema": SCHEMA, "generator": PROG,
               "work_dir": work, "steps": []}
    rc = 0

    # Stage 1: kernel compile each model (this also runs the Extraction
    # commands embedded in the .v files and drops the .ml beside them).
    for m in BUILD_ORDER:
        cmd = [args.coqc, "-native-compiler", "no", "-q", "-Q", ".", "", m]
        try:
            r = run(cmd, args.models_dir, env)
        except subprocess.TimeoutExpired:
            print("%s-RED: coqc timeout on %s" % (PROG, m))
            rc = 1
            break
        receipt["steps"].append({"step": "coqc", "file": m,
                                 "rc": r.returncode})
        if r.returncode != 0:
            print("%s-RED: coqc %s rc=%d | %s"
                  % (PROG, m, r.returncode,
                     r.stdout.decode("utf-8", "replace")[-300:]))
            rc = 1
            break
        src = os.path.join(args.models_dir, m[:-2] + ".ml")
        if os.path.isfile(src):
            shutil.copy2(src, os.path.join(work, m[:-2] + ".ml"))
            receipt["steps"][-1]["extracted"] = m[:-2] + ".ml"
        else:
            print("%s-RED: extraction product absent: %s" % (PROG, src))
            rc = 1
            break
    shutil.copy2(args.driver, os.path.join(work, "rw_gates_driver.ml"))

    # Stage 2: native link (ocamlopt; ocamlc bytecode fallback when the
    # mingw linker is unavailable on the runner).
    exe = os.path.join(work, "rw_coq_gates.exe")
    if rc == 0:
        link = [args.ocamlopt, "grade_token_bridge.ml", "joint_heavy_gate.ml",
                "split_release_gate.ml", "all_gates.ml", "rw_gates_driver.ml",
                "-o", exe]
        try:
            r = run(link, work, env)
        except subprocess.TimeoutExpired:
            r = None
            print("%s-RED: ocamlopt timeout" % PROG)
        toolchain = "ocamlopt"
        if (r is None or r.returncode != 0) and os.path.isfile(args.ocamlc):
            detail = "" if r is None else \
                r.stdout.decode("utf-8", "replace")[-200:]
            print("%s-NOTE: ocamlopt failed (%s); falling back to ocamlc "
                  "bytecode" % (PROG, detail))
            link = [args.ocamlc, "grade_token_bridge.ml",
                    "joint_heavy_gate.ml", "split_release_gate.ml",
                    "all_gates.ml", "rw_gates_driver.ml", "-o", exe]
            r = run(link, work, env)
            toolchain = "ocamlc"
        receipt["steps"].append({"step": "link", "toolchain": toolchain,
                                 "rc": r.returncode if r else -1})
        if r is None or r.returncode != 0 or not os.path.isfile(exe):
            if r is not None:
                print("%s-RED: link rc=%d | %s"
                      % (PROG, r.returncode,
                         r.stdout.decode("utf-8", "replace")[-400:]))
            rc = 1

    if rc == 0:
        receipt["exe"] = exe
        receipt["exe_sha256"] = sha256_file(exe)
        receipt["toolchain"] = receipt["steps"][-1]["toolchain"]
        if args.out:
            shutil.copy2(exe, args.out)
            receipt["out"] = args.out
        print("%s-GREEN: %s (sha256 %s, %s)"
              % (PROG, exe, receipt["exe_sha256"], receipt["toolchain"]))
    else:
        receipt["verdict"] = "RED"

    if args.json_out:
        with open(args.json_out, "w", encoding="utf-8", newline="\n") as fh:
            json.dump(receipt, fh, ensure_ascii=False, indent=1)
    if args.stdout_json:
        print(json.dumps(receipt, ensure_ascii=False))
    sys.exit(rc)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    main()
