#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""t_heavy_gates_v3.py - tests/ suite shell for the heavy_gates_v3 model
family (wave TG-WAVE-20261226, package W1-A1).
Purpose.  Hook the landed model family into the tests/ tree and smoke its
  faces offline: the generated Print Assumptions driver freshness and
  its count contract, the generator selftest, the differential bridge
  selftest, the fail-closed hard-gate behavior on a missing capture, and
  - when the pinned Rocq 9.3.0 toolchain is present - the full four-piece
  kernel battery (coqc rc=0 + .vo magic 436f7121000160bc + coqchk
  Axioms:<none> + the PA Closed-count assertion over zz_pa_check.v).
  Where the toolchain binaries are absent the kernel leg honestly skips
  and this shell asserts the skip face itself.
Interface.  `python -I tests/t_heavy_gates_v3.py`.  Seven checks; the
  check list is the extended contract below.
Dependencies.  Python 3 stdlib only for checks 1-4; the pinned
  D:/ComplexAnalysis/attn/ocaml_work_20261101/opam-root/default/bin
  coqc.exe/coqchk.exe for checks 5-6; the standing capture file
  verify/heavy_gates_v3/rw_gates_capture.json for check 7 (absent file
  skips check 7 as data, never a fake pass).
Evidence.  Every check asserts the exit code and the output face on this
  machine; the PA Closed count is read from the actual coqc stdout of
  zz_pa_check.v and asserted equal to the generator-pinned count; the
  fail-closed probe runs the real bridge CLI against an absent capture.
Exit-codes.  0 = all green; 1 = any red (fail loud, the red check is
  printed; no silent downgrade); 111 = toolchain absent honest skip.
"""
import json
import os
import re
import subprocess
import sys
import tempfile

PROG = "t_heavy_gates_v3"
SKIP_RC = 111

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
V3_MODELS = os.path.join(REPO, "verified", "heavy_gates_v3")
V3_FACES = os.path.join(REPO, "verify", "heavy_gates_v3")
COQBIN = r"D:\ComplexAnalysis\attn\ocaml_work_20261101\opam-root\default\bin"
MAGIC = "436f7121000160bc"
MODULES = ("grade_token_bridge", "joint_heavy_gate", "split_release_gate",
           "zz_pa_check")
HOST_ENV = (r"D:\ComplexAnalysis\attn\_rw-upg8-20261225"
            r"\scripts\host-env.json")


def run(cmd, cwd=None, timeout=1200):
    env = dict(os.environ)
    try:
        snap = json.load(open(HOST_ENV, encoding="utf-8"))
        vars_ = snap.get("variables", snap)
        if isinstance(vars_, dict):
            for k, v in vars_.items():
                if isinstance(k, str) and isinstance(v, str) and k != "PATH":
                    env[k] = v
    except OSError:
        pass
    # CI-ISO-2 (20261226, self-hosted red at main 434d06e): the frozen
    # host-env snapshot was captured in an ELEVATED desk session and
    # carries __COMPAT_LAYER=RunAsAdmin - injected verbatim it forces
    # elevation for every spawned child, and the non-elevated runner
    # service account answers [WinError 740] on each spawn (coqc /
    # gen_pa_check / diff_bridge all failed that way).  Elevation-
    # forcing compat vars must never ride a constructed env.
    for k in ("__COMPAT_LAYER",):
        env.pop(k, None)
    try:
        r = subprocess.run(cmd, cwd=cwd, env=env, timeout=timeout,
                           stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
        return r.returncode, r.stdout.decode("utf-8", "replace")
    except (OSError, subprocess.TimeoutExpired) as e:
        return 127, str(e)


def toolchain_present():
    return all(os.path.isfile(os.path.join(COQBIN, b))
               for b in ("coqc.exe", "coqchk.exe"))


def main():
    reds = []
    skipped = False

    def chk(name, cond, detail=""):
        print("%s-%s: %s%s" % (PROG, "GREEN" if cond else "RED", name,
                               (" - " + detail) if detail else ""))
        if not cond:
            reds.append(name)

    # (1) generated PA driver freshness + count contract
    rc, out = run([sys.executable, "-I",
                   os.path.join(V3_FACES, "gen_pa_check.py"), "--check"])
    chk("gen_pa_check --check rc=0", rc == 0, out[-200:])
    m = re.search(r"expected_theorem_lemma_count: (\d+)",
                  open(os.path.join(V3_MODELS, "zz_pa_check.v"),
                       encoding="utf-8").read())
    chk("zz header count pin present", m is not None)
    expected_count = int(m.group(1)) if m else -1

    # (2) generator selftest
    rc, out = run([sys.executable, "-I",
                   os.path.join(V3_FACES, "gen_pa_check.py"), "--selftest"])
    chk("gen_pa_check --selftest rc=0", rc == 0, out[-200:])

    # (3) differential bridge selftest (offline legs, no exe required)
    rc, out = run([sys.executable, "-I",
                   os.path.join(V3_FACES, "diff_bridge.py"), "--selftest"])
    chk("diff_bridge --selftest rc=0", rc == 0, out[-300:])
    chk("diff_bridge selftest carries the bridge-mode label",
        "bridge-mode" in out)

    # (4) fail-closed probe: default mode against an absent capture
    absent = os.path.join(tempfile.mkdtemp(prefix="rw_tg_probe_"),
                          "absent.json")
    rc, out = run([sys.executable, "-I",
                   os.path.join(V3_FACES, "diff_bridge.py"),
                   "--capture", absent])
    chk("fail-closed rc=1 on missing capture", rc == 1, "rc=%d" % rc)
    chk("fail-closed typed code present",
        "E-COQ-GATE-NATIVE-UNAVAILABLE" in out)

    # (5-6) kernel battery (honest skip when the toolchain is absent)
    if not toolchain_present():
        skipped = True
        print("%s-SKIP: pinned Rocq 9.3.0 toolchain absent - kernel "
              "battery not run (recorded, never silently skipped)" % PROG)
    else:
        coqc = os.path.join(COQBIN, "coqc.exe")
        coqchk = os.path.join(COQBIN, "coqchk.exe")
        closed_total = 0
        for mod in MODULES:
            rc, out = run([coqc, "-native-compiler", "no", "-q", "-Q", ".",
                           "", mod + ".v"], cwd=V3_MODELS)
            chk("coqc %s rc=0" % mod, rc == 0, out[-200:])
            vo = os.path.join(V3_MODELS, mod + ".vo")
            with open(vo, "rb") as fh:
                chk("vo magic %s" % mod,
                    fh.read(8).hex() == MAGIC)
            if mod == "zz_pa_check":
                closed_total = out.count("Closed under the global context")
                chk("zz PA Closed count == pinned theorem+lemma count",
                    closed_total == expected_count,
                    "closed=%d pinned=%d" % (closed_total, expected_count))
                chk("zz PA zero Axioms sections",
                    out.count("Axioms:") == 0)
            rc, out = run([coqchk, "-o", "-Q", ".", "", mod],
                          cwd=V3_MODELS)
            chk("coqchk %s rc=0" % mod, rc == 0, out[-200:])
            chk("coqchk %s Axioms <none>" % mod,
                "Axioms:" in out and "<none>"
                in out.split("Axioms:")[1][:40])

    # (7) standing capture differential (skip as data when absent)
    capture = os.path.join(V3_FACES, "rw_gates_capture.json")
    if os.path.isfile(capture):
        rc, out = run([sys.executable, "-I",
                       os.path.join(V3_FACES, "diff_bridge.py"),
                       "--capture", capture], timeout=1800)
        chk("diff_bridge default rc=0 on the standing capture", rc == 0,
            out[-300:])
    else:
        print("%s-NOTE: standing capture absent - check 7 not run "
              "(data, never a fake pass)" % PROG)

    if reds:
        print("%s-RED: %d check(s) red: %s" % (PROG, len(reds),
                                               ", ".join(reds)))
        sys.exit(1)
    if skipped:
        sys.exit(SKIP_RC)
    sys.exit(0)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    main()
