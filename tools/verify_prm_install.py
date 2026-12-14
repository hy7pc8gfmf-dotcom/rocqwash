#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""verify_prm_install.py - one-shot install verifier for the PRM faces.
Purpose.  Run --selftest on the four faces (prm_pack / prm_route /
  prm_score / prm_ledger), md5 each face, compare against a MANIFEST when
  available, and emit one JSON verdict plus per-face rows.
Interface.  `python -I verify_prm_install.py [--faces-dir DIR]
  [--manifest MANIFEST] [--selftest]`.  Defaults: faces-dir = script dir;
  manifest auto-detected as MANIFEST.txt / MANIFEST.json in faces-dir or
  its parent.  Two-column "md5 path" or JSON manifest rows resolve by
  exact basename first, then path-segment-boundary suffix; conflicting
  md5 rows report ambiguity, and each resolved entry records
  `manifest_line`.
Dependencies.  Python 3 standard library only; zero network; face
  selftests run via `sys.executable -I` subprocesses.
Evidence.  --selftest proves ten stub-kit scenarios (S1-S10): no-manifest
  green, matching manifest, red selftest, md5 mismatch, missing face,
  self-kit run, `manifest_line` naming, JSON manifest ambiguity,
  archive-row-first ambiguity, and `old-<face>.py` suffix collision.
Exit-codes.  0 VERIFIED; 1 DRIFT or FAIL (problems on stderr); 2 usage.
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
    """Parse manifest rows into {basename: [(md5, path), ...]} (all rows kept).

    Leading '*' stripped (md5sum -b style); path separators normalized to
    '/' so the segment-boundary suffix fallback is separator-agnostic.
    Resolution precedence (exact-basename rows, then suffix rows) is
    applied later by _resolve_manifest_entry, not here.
    JSON manifests are read as {"documents": [{md5, abs_path|rel_path|...}]}
    or a top-level list of the same records; the same all-rows-kept rule
    applies.
    """
    table = {}
    if path.endswith(".json"):
        import json as _json

        with open(path, encoding="utf-8") as f:
            data = _json.load(f)
        records = data.get("documents", []) if isinstance(data, dict) else data
        for rec in records:
            if not isinstance(rec, dict):
                continue
            md5 = str(rec.get("md5", "")).strip()
            rp = str(rec.get("rel_path") or rec.get("abs_path") or rec.get("path") or "")
            rp = rp.replace("\\", "/")
            base = os.path.basename(rp)
            if md5 and base:
                table.setdefault(base, []).append((md5, rp))
        return table
    with open(path, encoding="utf-8", errors="replace") as f:
        for line in f:
            parts = line.strip().split(None, 1)
            if len(parts) != 2 or len(parts[0]) != 32:
                continue
            md5, rp = parts[0], parts[1].lstrip("*").replace("\\", "/")
            base = os.path.basename(rp)
            if base:
                table.setdefault(base, []).append((md5, rp))
    return table


def _as_manifest_rows(val):
    """Normalize a manifest table value to a list of (md5, path) pairs."""
    if not val:
        return []
    if isinstance(val, tuple) and len(val) == 2 and isinstance(val[0], str):
        return [val]
    return list(val)


def _resolve_manifest_entry(table, name):
    """Resolve the manifest row a face compares against, or (None, reason).

    Resolution order (deterministic, input-row order inside each tier):
      1. rows whose key equals the face basename exactly win; among them
         >1 distinct md5 -> ("ambiguous", ...), exactly one -> that row;
      2. otherwise rows whose normalized key equals name or ends with
         "/" + name (a path-segment boundary, so `old-prm_pack.py` never
         matches `prm_pack.py`); the same >1-distinct-md5 ambiguity rule
         applies to this set.
    Returns (md5, path) on a unique hit, ("ambiguous", [rows]) when the
    winning tier is contradictory, or (None, []) when nothing matches.
    """
    exact = _as_manifest_rows(table.get(name))
    if exact:
        rows = exact
    else:
        rows = []
        suffix = "/" + name
        for k, v in table.items():
            kn = k.replace("\\", "/")
            if kn == name or kn.endswith(suffix):
                rows.extend(_as_manifest_rows(v))
    if not rows:
        return None, []
    mds = {r[0].lower() for r in rows}
    if len(mds) > 1:
        return "ambiguous", rows
    return rows[0][0], rows[0][1]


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
        manifest_table = _parse_manifest(manifest_path)
    elif manifest_path:
        problems.append("manifest not found: %s" % manifest_path)

    face_results = {}
    for name in FACES:
        path = os.path.join(faces_dir, name)
        if not os.path.isfile(path):
            continue
        digest = _md5_file(path)
        entry = {"rc": None, "md5": digest}
        if manifest_table:
            hit = _resolve_manifest_entry(manifest_table, name)
            if hit[0] is None:
                problems.append("manifest has no entry for face: %s" % name)
                entry["manifest"] = "absent"
            elif hit[0] == "ambiguous":
                row_names = ", ".join(r[1] for r in hit[1])
                problems.append(
                    "manifest ambiguous for face: %s (%d rows: %s)"
                    % (name, len(hit[1]), row_names)
                )
                entry["manifest"] = "AMBIGUOUS"
            elif hit[0].lower() != digest:
                problems.append(
                    "manifest md5 mismatch: %s manifest=%s actual=%s (manifest_line: %s)"
                    % (name, hit[0], digest, hit[1])
                )
                entry["manifest"] = "MISMATCH"
            else:
                entry["manifest"] = "match"
            if hit[0] is not None and hit[0] != "ambiguous":
                entry["manifest_line"] = hit[1]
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
    stub_md5 = hashlib.md5(stub_ok.encode("utf-8")).hexdigest()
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

    # S7: every resolved face entry carries "manifest_line" naming the row
    # it was compared against (a mismatch row and three match rows).
    kit7 = build_kit(
        os.path.join(tempfile.mkdtemp(prefix="vpi_s7_")),
        [stub_ok, stub_ok, stub_ok, stub_ok],
        [
            ("f" * 32, "kit/prm_pack.py"),
            (stub_md5, "kit/prm_route.py"),
            (stub_md5, "kit/prm_score.py"),
            (stub_md5, "kit/prm_ledger.py"),
        ],
    )
    rc7, data7, problems7 = verify(kit7, os.path.join(kit7, "MANIFEST.txt"))
    check("S7 rc", rc7 == 1, "rc=%s" % rc7)
    check(
        "S7 mismatch names its row",
        data7["faces"]["prm_pack.py"].get("manifest_line") == "kit/prm_pack.py"
        and data7["faces"]["prm_pack.py"].get("manifest") == "MISMATCH",
        data7["faces"]["prm_pack.py"],
    )
    check(
        "S7 match rows carry manifest_line",
        all(
            data7["faces"][n].get("manifest_line") == "kit/" + n
            for n in ("prm_route.py", "prm_score.py", "prm_ledger.py")
        ),
        {n: data7["faces"][n].get("manifest_line") for n in FACES},
    )

    # S8: JSON manifest ambiguity -> the >1-distinct-md5 rule bites through
    # the rel_path/abs_path branch too; backslash paths normalize so the
    # boundary suffix tier still resolves the row.
    kit8 = build_kit(os.path.join(tempfile.mkdtemp(prefix="vpi_s8_")), [stub_ok] * 4)
    man8 = {
        "documents": [
            {"md5": stub_md5, "rel_path": "archive/v0.9/prm_pack.py"},
            {"md5": "e" * 32, "rel_path": "kit/prm_pack.py"},
            {"md5": stub_md5, "rel_path": "kit\\prm_route.py"},
            {"md5": stub_md5, "abs_path": "kit/prm_score.py"},
            {"md5": stub_md5, "rel_path": "kit/prm_ledger.py"},
        ]
    }
    man8_path = os.path.join(kit8, "MANIFEST.json")
    open(man8_path, "w", encoding="utf-8").write(json.dumps(man8))
    rc8, data8, problems8 = verify(kit8, man8_path)
    check("S8 rc", rc8 == 1, "rc=%s" % rc8)
    check(
        "S8 json ambiguity named",
        any("manifest ambiguous for face: prm_pack.py" in p and "2 rows" in p for p in problems8),
        problems8[:2],
    )
    check(
        "S8 json backslash-normalized match",
        data8["faces"]["prm_route.py"].get("manifest_line") == "kit/prm_route.py",
        data8["faces"]["prm_route.py"].get("manifest_line"),
    )
    check(
        "S8 json match carries manifest_line",
        data8["faces"]["prm_score.py"].get("manifest_line") == "kit/prm_score.py",
        data8["faces"]["prm_score.py"].get("manifest_line"),
    )

    # S9: archive-row-first contradiction (repro B) -> DRIFT rc1 with the
    # ambiguity named; keeping only the first row per basename (the old
    # setdefault rule) would have returned VERIFIED rc0 here.
    kit9 = build_kit(
        os.path.join(tempfile.mkdtemp(prefix="vpi_s9_")),
        [stub_ok, stub_ok, stub_ok, stub_ok],
        [
            (stub_md5, "archive/v0.9/prm_pack.py"),
            ("c" * 32, "kit/prm_pack.py"),
            (stub_md5, "kit/prm_route.py"),
            (stub_md5, "kit/prm_score.py"),
            (stub_md5, "kit/prm_ledger.py"),
        ],
    )
    rc9, data9, problems9 = verify(kit9, os.path.join(kit9, "MANIFEST.txt"))
    check("S9 rc", rc9 == 1, "rc=%s" % rc9)
    check("S9 verdict DRIFT", data9["verdict"] == "DRIFT", data9["verdict"])
    check(
        "S9 ambiguity named",
        any(
            "manifest ambiguous for face: prm_pack.py (2 rows: "
            "archive/v0.9/prm_pack.py, kit/prm_pack.py)" in p
            for p in problems9
        ),
        problems9[:2],
    )

    # S10: `old-<face>.py` collision (repro A) -> the non-boundary key
    # never matches, so the face is a named no-entry problem instead of a
    # false md5-mismatch attribution; the resolver boundary contract is
    # also asserted directly on the pure function.
    kit10 = build_kit(
        os.path.join(tempfile.mkdtemp(prefix="vpi_s10_")),
        [stub_ok, stub_ok, stub_ok, stub_ok],
        [
            ("a" * 32, "archive/v0.9/old-prm_pack.py"),
            ("b" * 32, "xprm_route.py"),
            (stub_md5, "kit/prm_score.py"),
            (stub_md5, "kit/prm_ledger.py"),
        ],
    )
    rc10, data10, problems10 = verify(kit10, os.path.join(kit10, "MANIFEST.txt"))
    check("S10 rc", rc10 == 1, "rc=%s" % rc10)
    check(
        "S10 no-entry named",
        any("manifest has no entry for face: prm_pack.py" in p for p in problems10),
        problems10[:2],
    )
    check(
        "S10 route no-entry named",
        any("manifest has no entry for face: prm_route.py" in p for p in problems10),
        problems10[:2],
    )
    check(
        "S10 no false attribution",
        not any(
            "md5 mismatch: prm_pack.py" in p or "md5 mismatch: prm_route.py" in p
            for p in problems10
        ),
        problems10[:2],
    )
    hit_b = _resolve_manifest_entry(
        {"archive/v0.9/prm_pack.py": [(stub_md5, "archive/v0.9/prm_pack.py")]},
        "prm_pack.py",
    )
    check("S10 boundary suffix hit", hit_b == (stub_md5, "archive/v0.9/prm_pack.py"), hit_b)
    hit_o = _resolve_manifest_entry(
        {"old-prm_pack.py": [("a" * 32, "archive/v0.9/old-prm_pack.py")]},
        "prm_pack.py",
    )
    check("S10 non-boundary never matches", hit_o == (None, []), hit_o)
    hit_a = _resolve_manifest_entry(
        {
            "kit/prm_pack.py": [(stub_md5, "kit/prm_pack.py")],
            "archive/prm_pack.py": [("d" * 32, "archive/prm_pack.py")],
        },
        "prm_pack.py",
    )
    check("S10 fallback ambiguity detected", hit_a[0] == "ambiguous" and len(hit_a[1]) == 2, hit_a)
    hit_e = _resolve_manifest_entry(
        {
            "prm_pack.py": [(stub_md5, "kit/prm_pack.py")],
            "archive/prm_pack.py": [("d" * 32, "archive/prm_pack.py")],
        },
        "prm_pack.py",
    )
    check("S10 exact wins over suffix", hit_e == (stub_md5, "kit/prm_pack.py"), hit_e)
    hit_same = _resolve_manifest_entry(
        {
            "prm_pack.py": [
                (stub_md5, "archive/v0.9/prm_pack.py"),
                (stub_md5.upper(), "kit/prm_pack.py"),
            ],
        },
        "prm_pack.py",
    )
    check("S10 same-md5 duplicate unambiguous", hit_same == (stub_md5, "archive/v0.9/prm_pack.py"), hit_same)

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
