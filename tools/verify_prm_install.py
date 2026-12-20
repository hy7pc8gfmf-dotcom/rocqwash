#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""verify_prm_install.py (v1.1) - one-shot install verifier for the PRM faces.

Purpose.  One command answers "is this PRM kit complete, working, and the
  bytes I think they are?" on any machine: run --selftest on the four faces
  (prm_pack / prm_route / prm_score / prm_ledger), md5 every face, compare
  against a MANIFEST when one is available, and print one JSON verdict plus
  a per-face table.  v1.1 adds the reverse manifest leg: every *.py file
  on disk in the faces dir (helpers included - _http_backoff.py is
  imported at runtime by prm_score) must carry a MANIFEST row, so a
  manifest-driven re-pack cannot silently drop a runtime dependency.
  Phase-2 component of the task-coordination system
  (download != installed; this face closes the install-verification gap).

Interface.  `python -I verify_prm_install.py [--faces-dir DIR]
  [--manifest MANIFEST] [--selftest]`.
  Defaults: faces-dir = the directory containing this script; manifest
  auto-detected as MANIFEST.txt / MANIFEST.json in the faces dir or its
  parent directory (release layout).  Manifest lines are two-column
  "md5 path" (leading '*' stripped, wrapper directories ignored - a line
  matches a face when its path ends with the face basename).
  Exit-codes: 0 VERIFIED (every selftest rc0 and every manifest bite when a
  manifest was used); 1 DRIFT or FAIL (every problem named on stderr; an
  explicit manifest that is empty, unreadable, or parses to no usable entry
  is itself a DRIFT - every face is reported absent, never a silent
  skip-of-all-md5-checks; the same bite covers a disk .py with no manifest
  row, named file by file); 2 usage error.

Dependencies.  Python 3 standard library only; zero network; zero
  subprocess-spawning of anything outside this kit (face selftests run via
  sys.executable -I in-process subprocess, which is the verification job).

Evidence.  --selftest builds a temporary stub kit and proves nine scenarios:
  four green faces without manifest (VERIFIED), four green faces with a
  matching manifest (VERIFIED + manifest bites counted), one face with a red
  selftest (FAIL named), a manifest md5 mismatch (DRIFT named), a missing
  face (FAIL named), an explicit empty manifest (DRIFT, every face absent),
  an uppercase MANIFEST.JSON with all-zero digests (DRIFT, every face
  MISMATCH), and the v1.1 reverse-leg pair: a disk file missing from the
  manifest (DRIFT, the file named) and a fully listed disk (VERIFIED,
  reverse leg silent).
"""

import argparse
import hashlib
import json
import os
import subprocess
import sys
import tempfile

FACES = ("prm_pack.py", "prm_route.py", "prm_score.py", "prm_ledger.py")
MANIFEST_NAMES = ("MANIFEST.txt", "MANIFEST.json")


def _md5_file(path):
    h = hashlib.md5()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def _find_manifest(faces_dir):
    """Auto-detect a manifest in faces_dir or its parent; return path or None."""
    for base in (faces_dir, os.path.dirname(faces_dir)):
        for name in MANIFEST_NAMES:
            cand = os.path.join(base, name)
            if os.path.isfile(cand):
                return cand
    return None


def _parse_manifest(path):
    """Parse two-column 'md5 path' lines into {basename: (md5, full_line)}.

    Leading '*' stripped (md5sum -b style); wrapper directory prefixes are
    ignored - a line matches a face when its path ends with the basename.
    JSON manifests (case-insensitive on the extension, so MANIFEST.JSON is
    parsed as JSON too) are read as {"documents": [{md5, abs_path|rel_path|...}]}
    or a top-level list of the same records.  An empty or fully malformed
    manifest parses to {} - the caller gates on manifest-used, not on the
    table, so an empty table still bites (every face reported absent).
    """
    table = {}
    if path.lower().endswith(".json"):
        import json as _json

        data = _json.load(open(path, encoding="utf-8"))
        records = data.get("documents", []) if isinstance(data, dict) else data
        for rec in records:
            if not isinstance(rec, dict):
                continue
            md5 = str(rec.get("md5", ""))
            rp = str(rec.get("rel_path", rec.get("abs_path", rec.get("path", ""))))
            base = os.path.basename(rp)
            if md5 and base:
                table.setdefault(base, (md5, rp))
        return table
    for line in open(path, encoding="utf-8", errors="replace"):
        parts = line.strip().split(None, 1)
        if len(parts) != 2 or len(parts[0]) != 32:
            continue
        md5, rp = parts[0], parts[1].lstrip("*").replace("\\", "/")
        base = os.path.basename(rp)
        if base:
            table.setdefault(base, (md5, rp))
    return table


def verify(faces_dir, manifest_path):
    """Run the verification; return (exit_code, verdict_dict, problem_lines)."""
    problems = []
    faces = {}
    missing = [f for f in FACES if not os.path.isfile(os.path.join(faces_dir, f))]
    for name in missing:
        problems.append("missing face: %s/%s" % (faces_dir, name))
    manifest_used = None
    manifest_table = {}
    if manifest_path and os.path.isfile(manifest_path):
        manifest_used = manifest_path
        try:
            manifest_table = _parse_manifest(manifest_path)
        except (OSError, ValueError) as exc:
            # Malformed manifest: fail loud with a named problem and an empty
            # table; the manifest-used gate below still bites on every face.
            problems.append("manifest unreadable: %s (%s)" % (manifest_path, exc))
            manifest_table = {}
    elif manifest_path:
        problems.append("manifest not found: %s" % manifest_path)

    face_results = {}
    for name in FACES:
        path = os.path.join(faces_dir, name)
        if not os.path.isfile(path):
            continue
        digest = _md5_file(path)
        entry = {"rc": None, "md5": digest}
        if manifest_used:
            hit = manifest_table.get(name)
            if hit is None:
                hit = next(
                    (v for k, v in manifest_table.items() if k.endswith(name)),
                    None,
                )
            if hit is None:
                problems.append("manifest has no entry for face: %s" % name)
                entry["manifest"] = "absent"
            elif hit[0].lower() != digest:
                problems.append(
                    "manifest md5 mismatch: %s manifest=%s actual=%s"
                    % (name, hit[0], digest)
                )
                entry["manifest"] = "MISMATCH"
            else:
                entry["manifest"] = "match"
        proc = subprocess.run(
            [sys.executable, "-I", path, "--selftest"],
            capture_output=True,
            text=True,
            timeout=600,
        )
        entry["rc"] = proc.returncode
        if proc.returncode != 0:
            tail = (proc.stderr or proc.stdout or "").strip().splitlines()[-1:]
            problems.append(
                "selftest red: %s rc=%s %s" % (name, proc.returncode, tail)
            )
        face_results[name] = entry

    # Reverse manifest leg (v1.1, PRM-FBUP-20261220 UPG-7): when a manifest
    # is in play, every *.py on disk in the faces dir must carry a manifest
    # row - the zt107/zt110 packages shipped 29-row manifests with zero
    # _http_backoff.py hits while prm_score imports it at runtime, so a
    # manifest-driven re-pack would silently drop the dependency.  Fail
    # loud naming each unlisted disk file; byte-listed kits stay silent.
    if manifest_used:
        for name in sorted(os.listdir(faces_dir)):
            if not name.endswith(".py"):
                continue
            if not os.path.isfile(os.path.join(faces_dir, name)):
                continue
            hit = manifest_table.get(name) or next(
                (v for k, v in manifest_table.items() if k.endswith(name)),
                None,
            )
            if hit is None:
                problems.append(
                    "manifest has no row for disk file: %s" % name
                )

    exit_code = 0
    verdict = "VERIFIED"
    selftest_reds = [n for n, v in face_results.items() if v["rc"] != 0]
    if problems or missing:
        exit_code = 1
        if missing or selftest_reds:
            verdict = "FAIL"
        else:
            verdict = "DRIFT"
    verdict_data = {
        "verdict": verdict,
        "faces_dir": faces_dir,
        "faces": face_results,
        "manifest": manifest_used or "none",
        "problems": problems,
        "missing": missing,
    }
    print(json.dumps(verdict_data, ensure_ascii=False, indent=1))
    for line in problems:
        sys.stderr.write("VERIFY-RED: %s\n" % line)
    return exit_code, verdict_data, problems


def _selftest():
    ok = True

    def check(name, cond, detail=""):
        nonlocal ok
        if not cond:
            ok = False
            sys.stderr.write("SELFTEST RED: %s %s\n" % (name, detail))

    stub_ok = (
        "import sys\n"
        "sys.exit(0 if '--selftest' in sys.argv else 2)\n"
    )
    stub_red = "import sys\nsys.exit(1)\n"
    this = os.path.abspath(__file__)

    def build_kit(root, selftest_bodies, manifest_rows=None, manifest_name="MANIFEST.txt"):
        os.makedirs(root, exist_ok=True)
        for name, body in zip(FACES, selftest_bodies):
            open(os.path.join(root, name), "w", encoding="utf-8").write(body)
        if manifest_rows is not None:
            with open(os.path.join(root, manifest_name), "w", encoding="utf-8") as f:
                for md5, rel in manifest_rows:
                    f.write("%s  %s\n" % (md5, rel))
        return root

    # S1: four green stub faces, no manifest -> VERIFIED rc0.
    kit1 = build_kit(os.path.join(tempfile.mkdtemp(prefix="vpi_s1_")), [stub_ok] * 4)
    rc1, data1, _ = verify(kit1, None)
    check("S1 rc", rc1 == 0, "rc=%s" % rc1)
    check("S1 verdict", data1["verdict"] == "VERIFIED", data1["verdict"])
    check("S1 four selftests rc0", all(v["rc"] == 0 for v in data1["faces"].values()))

    # S2: four green faces + a matching manifest -> VERIFIED, manifest bites.
    kit2 = build_kit(os.path.join(tempfile.mkdtemp(prefix="vpi_s2_")), [stub_ok] * 4)
    rows = [
        (_md5_file(os.path.join(kit2, n)), "kit/%s" % n)
        for n in FACES
    ]
    kit2 = build_kit(kit2, [stub_ok] * 4, rows)
    rc2, data2, _ = verify(kit2, os.path.join(kit2, "MANIFEST.txt"))
    check("S2 rc", rc2 == 0, "rc=%s" % rc2)
    check("S2 manifest bite", all(v.get("manifest") == "match" for v in data2["faces"].values()))

    # S3: one face with a red selftest -> FAIL, face named, rc1.
    kit3 = build_kit(os.path.join(tempfile.mkdtemp(prefix="vpi_s3_")), [stub_ok, stub_ok, stub_ok, stub_red])
    rc3, data3, problems3 = verify(kit3, None)
    check("S3 rc", rc3 == 1, "rc=%s" % rc3)
    check("S3 verdict FAIL", data3["verdict"] == "FAIL", data3["verdict"])
    check("S3 red face named", any("prm_ledger" in p for p in problems3), problems3[:2])

    # S4: manifest md5 mismatch -> DRIFT named, rc1.
    kit4 = build_kit(os.path.join(tempfile.mkdtemp(prefix="vpi_s4_")), [stub_ok] * 4)
    bad_rows = [("0" * 32, "kit/%s" % n) for n in FACES]
    kit4 = build_kit(kit4, [stub_ok] * 4, bad_rows)
    rc4, data4, problems4 = verify(kit4, os.path.join(kit4, "MANIFEST.txt"))
    check("S4 rc", rc4 == 1, "rc=%s" % rc4)
    check("S4 drift named", any("md5 mismatch" in p for p in problems4), problems4[:2])

    # S5: a missing face -> FAIL named, rc1.
    kit5 = build_kit(os.path.join(tempfile.mkdtemp(prefix="vpi_s5_")), [stub_ok] * 4)
    os.remove(os.path.join(kit5, "prm_route.py"))
    rc5, data5, problems5 = verify(kit5, None)
    check("S5 rc", rc5 == 1, "rc=%s" % rc5)
    check("S5 missing named", any("prm_route.py" in p for p in problems5), problems5[:2])

    # S6: this verifier's own file is resolvable from any faces_dir argument.
    rc6, data6, _ = verify(os.path.dirname(this), None)
    check("S6 self-kit runs", rc6 in (0, 1), "rc=%s" % rc6)

    # S7 (C29 lock): an explicit empty manifest must DRIFT rc1 - the gate is
    # manifest-used, so an empty table still bites (every face absent).
    kit7 = build_kit(os.path.join(tempfile.mkdtemp(prefix="vpi_s7_")), [stub_ok] * 4)
    open(os.path.join(kit7, "MANIFEST.txt"), "w", encoding="utf-8").close()
    rc7, data7, problems7 = verify(kit7, os.path.join(kit7, "MANIFEST.txt"))
    check("S7 rc", rc7 == 1, "rc=%s" % rc7)
    check("S7 verdict DRIFT", data7["verdict"] == "DRIFT", data7["verdict"])
    check(
        "S7 every face absent",
        all(v.get("manifest") == "absent" for v in data7["faces"].values()),
    )
    check(
        "S7 absent named",
        sum(1 for p in problems7 if "no entry for face" in p) == 4,
        problems7[:2],
    )

    # S8 (C29 lock): uppercase .JSON with all-zero digests parses as JSON and
    # every face MISMATCHes - extension matching is case-insensitive.
    kit8 = build_kit(os.path.join(tempfile.mkdtemp(prefix="vpi_s8_")), [stub_ok] * 4)
    with open(os.path.join(kit8, "MANIFEST.JSON"), "w", encoding="utf-8") as f:
        json.dump(
            {"documents": [{"md5": "0" * 32, "rel_path": n} for n in FACES]}, f
        )
    rc8, data8, problems8 = verify(kit8, os.path.join(kit8, "MANIFEST.JSON"))
    check("S8 rc", rc8 == 1, "rc=%s" % rc8)
    check("S8 verdict DRIFT", data8["verdict"] == "DRIFT", data8["verdict"])
    check(
        "S8 every face MISMATCH",
        all(v.get("manifest") == "MISMATCH" for v in data8["faces"].values()),
    )
    check(
        "S8 mismatch named",
        sum(1 for p in problems8 if "md5 mismatch" in p) == 4,
        problems8[:2],
    )

    # S9 (v1.1 reverse manifest leg, UPG-7): a disk .py missing from the
    # manifest must DRIFT rc1 naming the file - the zt107/zt110 shipped
    # manifests omitted the runtime-imported _http_backoff.py while it sat
    # on disk, and this leg is the class lock.
    kit9 = build_kit(os.path.join(tempfile.mkdtemp(prefix="vpi_s9_")), [stub_ok] * 4)
    open(os.path.join(kit9, "_http_backoff.py"), "w", encoding="utf-8").write(
        stub_ok
    )
    rows9 = [(_md5_file(os.path.join(kit9, n)), "kit/%s" % n) for n in FACES]
    kit9 = build_kit(kit9, [stub_ok] * 4, rows9)
    rc9, data9, problems9 = verify(kit9, os.path.join(kit9, "MANIFEST.txt"))
    check("S9 rc", rc9 == 1, "rc=%s" % rc9)
    check("S9 verdict DRIFT", data9["verdict"] == "DRIFT", data9["verdict"])
    check(
        "S9 unlisted disk file named",
        any(
            "manifest has no row for disk file: _http_backoff.py" in p
            for p in problems9
        ),
        problems9[:2],
    )

    # S10 (v1.1 reverse-leg negative control): the same kit with the helper
    # row present must verify clean - the reverse leg stays silent on a
    # fully listed disk.
    kit10 = build_kit(os.path.join(tempfile.mkdtemp(prefix="vpi_s10_")), [stub_ok] * 4)
    open(os.path.join(kit10, "_http_backoff.py"), "w", encoding="utf-8").write(
        stub_ok
    )
    rows10 = [
        (_md5_file(os.path.join(kit10, n)), "kit/%s" % n)
        for n in FACES + ("_http_backoff.py",)
    ]
    kit10 = build_kit(kit10, [stub_ok] * 4, rows10)
    rc10, data10, problems10 = verify(kit10, os.path.join(kit10, "MANIFEST.txt"))
    check("S10 rc", rc10 == 0, "rc=%s" % rc10)
    check("S10 verdict VERIFIED", data10["verdict"] == "VERIFIED", data10["verdict"])
    check(
        "S10 reverse leg silent",
        not any("no row for disk file" in p for p in problems10),
        problems10[:2],
    )

    print("verify_prm_install selftest:", "PASS" if ok else "RED")
    return 0 if ok else 1


def main(argv=None):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    here = os.path.dirname(os.path.abspath(__file__))
    parser = argparse.ArgumentParser(description="one-shot install verifier for the PRM faces")
    parser.add_argument("--faces-dir", default=here, help="directory holding the four faces (default: this script's dir)")
    parser.add_argument("--manifest", default=None, help="MANIFEST.txt/.json to md5-compare against (auto-detected when omitted)")
    parser.add_argument("--selftest", action="store_true", help="run the stub-kit fixture group in-process and exit")
    args = parser.parse_args(argv)
    if args.selftest:
        return _selftest()
    manifest = args.manifest
    if manifest is None:
        manifest = _find_manifest(args.faces_dir)
    code, _, _ = verify(args.faces_dir, manifest)
    return code


if __name__ == "__main__":
    sys.exit(main())
