#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""manifest_repin.py - repin the md5 pin of a skill manifest (rocqwash
  tools/).
Purpose.  After docs/skill-sources/<id>/SKILL.md is edited, the pinned md5
  in docs/skill-manifests/<id>.json goes stale: skill_query recomputes the
  source md5 from disk at every read and serves MANIFEST-STALE (rc 4) on a
  mismatch - the fail-loud pin contract, never a stale serve.  This tool
  recomputes the source md5 (and the byte size when the manifest carries
  the field) and writes the pin back in one step, then verifies the
  coupling by running tools/skill_query.py selftest against the manifest
  root (丁5, fullrepair-20261213 seat E10; E9 may keep repinning by hand -
  this is the toolized one-step form).  The tool is a pin writer ONLY:
  section / behavioral-line / header-line anchors are curation data it
  never re-derives - when an edit moved lines, the verify leg surfaces
  the anchor drift loudly (V1 anchors-in-bounds / V3 verbatim fidelity)
  and a human curation pass is required; the pin itself stays honest on
  disk either way.
Interface.  python -I tools/manifest_repin.py repin <id> [--repo-root DIR]
  [--manifest-dir DIR] [--sources-dir DIR] [--no-verify] [--dry-run]
  [--verify-tool PATH] | status [--manifest-dir DIR] | selftest |
  --selftest.  Defaults derive from this script's own location (repo root
  = the parent of tools/), never a machine-pinned absolute path.
Exit-codes.  0 repinned or already pinned (verify green when armed);
  2 usage; 3 named manifest missing; 4 source missing or unreadable;
  5 manifest unparsable / no skill_id / id mismatch; 6 manifest write
  failed; 7 verify red - skill_query selftest nonzero (the repinned pin
  STANDS on disk; the red names the anchor or roster face to curate).
Dependencies.  Python 3 stdlib only; zero network.  The verify leg spawns
  tools/skill_query.py (resolved beside this script) with -I; the flag
  form `--selftest` cannot carry --manifest-dir, so the verify uses the
  subcommand form `selftest --manifest-dir` - the same frozen battery.
Evidence.  --selftest: flat and envelope repin; the real end-to-end md5
  bite (a stale fixture manifest reds the REAL skill_query query face rc 4
  MANIFEST-STALE and greens rc 0 after repin); idempotent second repin;
  bytes-field update; default source derivation; dry run; missing
  manifest / missing source / bad manifest / id mismatch; verify-leg
  mechanics through a stub verify tool (rc 0 and rc 1); status faces;
  JSON write convention (trailing newline, no CR).
"""
# Extended contract:
# Manifest forms.  Flat (skill_id beside the fields) and envelope (the
#   block under "skill" with provenance keys beside it) - the same two
#   shapes skill_query.normalize_manifest reads.  The write mutates only
#   the md5 (and bytes when the field exists) inside the loaded structure
#   and dumps it back with insertion order preserved (indent=1, LF,
#   trailing newline), so envelope keys and field order survive byte-for-
#   byte outside the touched fields; keys are never reordered or added.
# Source resolution.  The manifest "file" field (alias "source_path")
#   first; a relative value resolves against --repo-root (default = the
#   parent of tools/, derived from this script's location); absent field
#   = docs/skill-sources/<id>/SKILL.md under --sources-dir.  An absolute
#   pinned path passes through (legacy desktop pins keep working) - the
#   selftest fixtures pin absolute paths so the REAL skill_query resolves
#   the same fixture file from its own repo root.
# Verify leg.  [python -I tools/skill_query.py selftest --manifest-dir
#   <dir>] after a successful write; rc 0 = coupled, nonzero = rc 7 with
#   the failing-vector tail printed loud (the pin stands; fix anchors or
#   roster and rerun).  --verify-tool exists for the offline selftest's
#   stub mechanics only; production runs leave the default.
# status face.  Read-only staleness table over every manifest in the
#   directory (ok / stale / source-missing / unparsable rows); exit 0
#   always - it is data, the repin is the action.
# Write surface.  Exactly one file per repin (the named manifest), plus
#   the caller's --json for status.  Selftest writes only mkdtemp
#   fixtures and removes them on exit; the standing manifests are never
#   touched by --selftest.
import argparse
import glob
import hashlib
import json
import os
import subprocess
import sys
import tempfile

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MANIFEST_DIR_DEFAULT = os.path.join(REPO_ROOT, "docs", "skill-manifests")
SOURCES_DIR_DEFAULT = os.path.join(REPO_ROOT, "docs", "skill-sources")
SKILL_QUERY_TOOL = os.path.join(REPO_ROOT, "tools", "skill_query.py")
VERIFY_TIMEOUT = 300      # skill_query selftest child cap (seconds)
STATUS_SCHEMA = "rocqwash.manifest-repin.status/1"
PROG = "manifest_repin"

EXIT_OK = 0
EXIT_USAGE = 2
EXIT_MANIFEST_MISSING = 3
EXIT_SOURCE_MISSING = 4
EXIT_MANIFEST_BAD = 5
EXIT_WRITE_FAILED = 6
EXIT_VERIFY_RED = 7


class RepinFault(Exception):
    """Fail-loud fault carrying its own exit code."""

    def __init__(self, code, msg):
        super(RepinFault, self).__init__(msg)
        self.code = code


def source_digest(path):
    """(md5 hexdigest, byte size) of the source file, binary-read."""
    try:
        with open(path, "rb") as fh:
            raw = fh.read()
    except OSError as exc:
        raise RepinFault(EXIT_SOURCE_MISSING,
                         "source unreadable: %s (%s)" % (path, exc))
    return hashlib.md5(raw).hexdigest(), len(raw)


def load_manifest(manifest_path, sid):
    """(raw doc, skill block) from the flat or envelope form; fail 3 on a
    missing file, 5 on an unparsable or id-mismatched manifest."""
    if not os.path.isfile(manifest_path):
        raise RepinFault(EXIT_MANIFEST_MISSING,
                         "manifest missing: %s (edit docs/skill-sources/%s/"
                         "SKILL.md, then repin creates nothing - the "
                         "manifest itself must exist)" % (manifest_path, sid))
    try:
        with open(manifest_path, "rb") as fh:
            raw = json.loads(fh.read().decode("utf-8"))
    except (OSError, ValueError, UnicodeDecodeError) as exc:
        raise RepinFault(EXIT_MANIFEST_BAD,
                         "manifest unparsable: %s (%s)" % (manifest_path, exc))
    if isinstance(raw, dict) and isinstance(raw.get("skill"), dict):
        block = raw["skill"]
    elif isinstance(raw, dict) and "skill_id" in raw:
        block = raw
    else:
        raise RepinFault(EXIT_MANIFEST_BAD,
                         "manifest has neither skill_id nor a skill block: %s"
                         % manifest_path)
    if block.get("skill_id") != sid:
        raise RepinFault(EXIT_MANIFEST_BAD,
                         "manifest id mismatch: named %r but %s carries %r"
                         % (sid, manifest_path, block.get("skill_id")))
    return raw, block


def source_of(block, sid, repo_root, sources_dir):
    """The pinned source path: manifest file (or source_path alias)
    resolved repo-relative, else docs/skill-sources/<id>/SKILL.md under
    sources_dir; absolute pins pass through (legacy form)."""
    path = block.get("file") or block.get("source_path")
    if not path:
        path = os.path.join(sources_dir, sid, "SKILL.md")
    if not os.path.isabs(path):
        path = os.path.normpath(os.path.join(repo_root, path))
    return path


def write_manifest(manifest_path, raw):
    """One deterministic write: insertion order preserved (the on-disk
    convention is unsorted), indent=1, LF, trailing newline."""
    try:
        with open(manifest_path, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(json.dumps(raw, ensure_ascii=False, indent=1) + "\n")
    except OSError as exc:
        raise RepinFault(EXIT_WRITE_FAILED,
                         "manifest write failed: %s (%s)"
                         % (manifest_path, exc))


def run_verify(manifest_dir, verify_tool=None):
    """(rc, tail) of the skill_query selftest battery over the manifest
    root; the subcommand form is the one that carries --manifest-dir."""
    tool = verify_tool or SKILL_QUERY_TOOL
    cmd = [sys.executable, "-I", tool, "selftest",
           "--manifest-dir", manifest_dir]
    try:
        p = subprocess.run(cmd, stdout=subprocess.PIPE,
                           stderr=subprocess.STDOUT, timeout=VERIFY_TIMEOUT)
    except (OSError, subprocess.TimeoutExpired) as exc:
        return 9, "verify spawn failed: %r" % (exc,)
    out = p.stdout.decode("utf-8", "replace") if p.stdout else ""
    return p.returncode, out[-800:].strip()


def repin(sid, repo_root=None, manifest_dir=None, sources_dir=None,
          dry_run=False, no_verify=False, verify_tool=None):
    """Recompute and write the md5 pin for one skill id.

    Returns (exit_code, info dict).  Idempotent: an already-correct pin
    is reported, never rewritten; --dry-run plans the write without
    touching the file; the verify leg (default armed) runs the REAL
    skill_query selftest against the manifest root after a write."""
    repo_root = repo_root or REPO_ROOT
    manifest_dir = manifest_dir or MANIFEST_DIR_DEFAULT
    sources_dir = sources_dir or SOURCES_DIR_DEFAULT
    manifest_path = os.path.join(manifest_dir, "%s.json" % sid)
    raw, block = load_manifest(manifest_path, sid)
    src = source_of(block, sid, repo_root, sources_dir)
    if not os.path.isfile(src):
        raise RepinFault(EXIT_SOURCE_MISSING,
                         "source missing: %s (the manifest pins a path "
                         "that is not on disk)" % src)
    digest, size = source_digest(src)
    old = block.get("md5")
    info = {"skill_id": sid, "manifest": manifest_path, "source": src,
            "old_md5": old, "new_md5": digest, "bytes": size,
            "action": "repin", "already_pinned": False, "dry_run": dry_run,
            "verified": None}
    if old == digest:
        info["action"] = "already-pinned"
        info["already_pinned"] = True
        print("%s: already pinned (%s md5 %s) - no write"
              % (PROG, sid, digest))
    elif dry_run:
        info["action"] = "dry-run"
        print("%s: dry-run - would pin %s md5 %s (was %s); no writes"
              % (PROG, sid, digest, old))
        return EXIT_OK, info
    else:
        block["md5"] = digest
        if "bytes" in block:
            block["bytes"] = size
        write_manifest(manifest_path, raw)
        print("%s: repinned %s md5 %s (was %s); bytes=%d written to %s"
              % (PROG, sid, digest, old, size, manifest_path))
    if no_verify:
        info["verified"] = "skipped (--no-verify)"
        print("%s: verify skipped (--no-verify)" % PROG)
        return EXIT_OK, info
    vrc, vtail = run_verify(manifest_dir, verify_tool)
    if vrc != 0:
        info["verified"] = "red (rc=%d)" % vrc
        print("FAIL-LOUD: skill_query selftest red rc=%d after the repin "
              "(the pin stands on disk; surface the anchor/roster face "
              "and curate): %s" % (vrc, vtail))
        return EXIT_VERIFY_RED, info
    info["verified"] = "green"
    print("%s: verify green - skill_query selftest rc 0 over %s"
          % (PROG, manifest_dir))
    return EXIT_OK, info


def cmd_status(args):
    """Read-only staleness table over the manifest root (exit 0 always)."""
    manifest_dir = args.manifest_dir or MANIFEST_DIR_DEFAULT
    rows = []
    for path in sorted(glob.glob(os.path.join(manifest_dir, "*.json"))):
        sid = os.path.basename(path)[:-len(".json")]
        try:
            raw, block = load_manifest(path, block_id_of(path))
        except RepinFault as exc:
            rows.append({"skill_id": sid, "state": "unreadable",
                         "detail": str(exc)})
            continue
        src = source_of(block, block.get("skill_id"),
                        args.repo_root or REPO_ROOT,
                        args.sources_dir or SOURCES_DIR_DEFAULT)
        if not os.path.isfile(src):
            rows.append({"skill_id": sid, "state": "source-missing",
                         "source": src})
            continue
        digest, _size = source_digest(src)
        pinned = block.get("md5")
        rows.append({"skill_id": sid,
                     "state": "ok" if pinned == digest else "stale",
                     "pinned_md5": pinned, "disk_md5": digest})
    face = {"schema": STATUS_SCHEMA, "tool": PROG, "manifest_dir":
            os.path.abspath(manifest_dir), "manifests": rows,
            "stale": sum(1 for r in rows if r.get("state") == "stale")}
    out = args.json
    if out:
        with open(out, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(json.dumps(face, ensure_ascii=False, indent=1) + "\n")
    print(json.dumps(face, ensure_ascii=False, indent=1))
    return EXIT_OK


def block_id_of(path):
    """The id a manifest filename claims (the repin key convention)."""
    return os.path.basename(path)[:-len(".json")]


# ---- selftest (offline fixtures; the standing manifests are untouched) ------

FLAT_SOURCE = "# fix-skill\n\nA tiny fixture source face.\n"
FLAT_MANIFEST = {
    "skill_id": "fix-skill",
    "file": None,  # pinned absolute at fixture build time
    "bytes": 1,    # deliberately wrong
    "md5": "0" * 32,  # deliberately stale
    "header_lines": [1, 2],
    # one real section: the query face must SERVE lines for the md5 pin
    # check to bite (a section-less manifest never touches ServeCache)
    "sections": [{"section_id": "s1", "title": "fixture face",
                  "summary": "fixture summary", "symptoms": ["fixture"],
                  "keywords": [], "lines": [1, 2]}],
}


def _wf(path, text):
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(text)


def _read_bytes(path):
    with open(path, "rb") as fh:
        return fh.read()


def selftest():
    """Embedded frozen vector group over temp fixtures.  Zero network;
    the REAL skill_query joins for the md5 bite vectors (its query face
    is read-only).  Returns 0 green / 1 red."""
    fails = []
    tmp = tempfile.mkdtemp(prefix="rqw_manifest_repin_self_")
    try:
        def vec(name, ok, detail=""):
            print(("PASS " if ok else "FAIL ") + name
                  + (" - " + detail if detail else ""))
            if not ok:
                fails.append(name)

        _counter = [0]

        def make_fixture(envelope=False, with_file_field=True,
                         source_text=FLAT_SOURCE):
            root = os.path.join(tmp, "repo_%d" % _counter[0])
            _counter[0] += 1
            src_dir = os.path.join(root, "docs", "skill-sources",
                                   "fix-skill")
            man_dir = os.path.join(root, "docs", "skill-manifests")
            os.makedirs(src_dir)
            os.makedirs(man_dir)
            src_path = os.path.join(src_dir, "SKILL.md")
            _wf(src_path, source_text)
            digest = hashlib.md5(source_text.encode("utf-8")).hexdigest()
            man = json.loads(json.dumps(FLAT_MANIFEST))
            if with_file_field:
                man["file"] = src_path  # absolute: both tools resolve it
            block = man
            if envelope:
                block = dict(man)
                man = {"provenance": {"generator": "fixture", "v": 1},
                       "skill": block}
            _wf(os.path.join(man_dir, "fix-skill.json"),
                json.dumps(man, ensure_ascii=False, indent=1) + "\n")
            return root, man_dir, src_path, digest

        # V1-V2: the real end-to-end md5 bite (stale reds the REAL
        # skill_query query face rc 4; repin greens it rc 0)
        root, man_dir, src_path, digest = make_fixture()
        qcmd = [sys.executable, "-I", SKILL_QUERY_TOOL, "query",
                "--manifest-dir", man_dir, "--skill", "fix-skill",
                "--q", "fixture"]
        p = subprocess.run(qcmd, stdout=subprocess.PIPE,
                           stderr=subprocess.STDOUT, timeout=120)
        vec("v1-real-skill-query-stale-bite",
            p.returncode == 4 and b"MANIFEST-STALE" in (p.stdout or b""),
            "stale fixture reds the real query face rc=%d" % p.returncode)
        rc, info = repin("fix-skill", repo_root=root, manifest_dir=man_dir,
                         sources_dir=os.path.join(root, "docs",
                                                  "skill-sources"),
                         no_verify=True)
        vec("v2a-repin-writes-correct-pin",
            rc == 0 and info["new_md5"] == digest
            and info["old_md5"] == "0" * 32,
            "rc=%s pin %s" % (rc, info.get("new_md5")))
        man_after = json.loads(_read_bytes(
            os.path.join(man_dir, "fix-skill.json")).decode("utf-8"))
        vec("v2b-pin-and-bytes-face",
            man_after["md5"] == digest and man_after["bytes"] == len(
                FLAT_SOURCE.encode("utf-8"))
            and man_after["header_lines"] == [1, 2]
            and man_after["skill_id"] == "fix-skill",
            "only md5/bytes moved; sibling keys intact")
        raw_after = _read_bytes(os.path.join(man_dir, "fix-skill.json"))
        vec("v2c-json-write-convention",
            raw_after.endswith(b"\n") and b"\r" not in raw_after,
            "LF endings, trailing newline")
        p = subprocess.run(qcmd, stdout=subprocess.PIPE,
                           stderr=subprocess.STDOUT, timeout=120)
        vec("v2d-real-skill-query-green-after-repin",
            p.returncode == 0 and b"MANIFEST-STALE" not in (p.stdout or b""),
            "real query face serves rc=%d after the repin" % p.returncode)

        # V3: envelope form - the block mutates inside, envelope survives
        root, man_dir, _src, digest = make_fixture(envelope=True)
        rc, _info = repin("fix-skill", repo_root=root, manifest_dir=man_dir,
                          sources_dir=os.path.join(root, "docs",
                                                   "skill-sources"),
                          no_verify=True)
        man_after = json.loads(_read_bytes(
            os.path.join(man_dir, "fix-skill.json")).decode("utf-8"))
        vec("v3-envelope-form-repin",
            rc == 0 and man_after.get("provenance") == {
                "generator": "fixture", "v": 1}
            and man_after["skill"]["md5"] == digest,
            "envelope keys preserved, block pin updated")

        # V4: idempotent second repin - no rewrite, byte-identical file
        root, man_dir, _src, _digest = make_fixture()
        src_kw = {"repo_root": root, "manifest_dir": man_dir,
                  "sources_dir": os.path.join(root, "docs", "skill-sources"),
                  "no_verify": True}
        repin("fix-skill", **src_kw)
        before = _read_bytes(os.path.join(man_dir, "fix-skill.json"))
        rc, info = repin("fix-skill", **src_kw)
        after = _read_bytes(os.path.join(man_dir, "fix-skill.json"))
        vec("v4-idempotent-already-pinned",
            rc == 0 and info["already_pinned"] is True and before == after,
            "second repin reports already-pinned, zero byte change")

        # V5: bytes field absent stays absent (nothing fabricated)
        root, man_dir, _src, _digest = make_fixture()
        man_path = os.path.join(man_dir, "fix-skill.json")
        man = json.loads(_read_bytes(man_path).decode("utf-8"))
        del man["bytes"]
        _wf(man_path, json.dumps(man, ensure_ascii=False, indent=1) + "\n")
        rc, _info = repin("fix-skill", repo_root=root, manifest_dir=man_dir,
                          sources_dir=os.path.join(root, "docs",
                                                   "skill-sources"),
                          no_verify=True)
        man_after = json.loads(_read_bytes(man_path).decode("utf-8"))
        vec("v5-bytes-absent-stays-absent",
            rc == 0 and "bytes" not in man_after and man_after["md5"],
            "no field fabricated")

        # V6: default source derivation (no file field -> sources_dir)
        root, man_dir, src_path, _digest = make_fixture(with_file_field=False)
        rc, info = repin("fix-skill", repo_root=root, manifest_dir=man_dir,
                         sources_dir=os.path.join(root, "docs",
                                                  "skill-sources"),
                         no_verify=True)
        vec("v6-default-source-derivation",
            rc == 0 and info["source"] == src_path,
            "sources_dir/<id>/SKILL.md resolved from flags")

        # V7: dry-run plans, no write
        root, man_dir, _src, _digest = make_fixture()
        man_path = os.path.join(man_dir, "fix-skill.json")
        before = _read_bytes(man_path)
        rc, info = repin("fix-skill", repo_root=root, manifest_dir=man_dir,
                         sources_dir=os.path.join(root, "docs",
                                                  "skill-sources"),
                         dry_run=True)
        vec("v7-dry-run-no-write",
            rc == 0 and info["dry_run"] is True
            and _read_bytes(man_path) == before,
            "rc=0, manifest byte-identical")

        # V8: the fail-loud family
        rc = None
        try:
            repin("no-such-skill", manifest_dir=os.path.join(tmp, "void"))
            fails.append("v8 missing manifest must fail rc 3")
        except RepinFault as exc:
            rc = exc.code
        vec("v8a-missing-manifest-rc3", rc == 3, "rc=%s" % rc)
        root, man_dir, _src, _digest = make_fixture()
        os.remove(os.path.join(root, "docs", "skill-sources", "fix-skill",
                               "SKILL.md"))
        rc = None
        try:
            repin("fix-skill", repo_root=root, manifest_dir=man_dir,
                  sources_dir=os.path.join(root, "docs", "skill-sources"))
            fails.append("v8 missing source must fail rc 4")
        except RepinFault as exc:
            rc = exc.code
        vec("v8b-missing-source-rc4", rc == 4, "rc=%s" % rc)
        man_dir = os.path.join(tmp, "bad_man")
        os.makedirs(man_dir)
        _wf(os.path.join(man_dir, "fix-skill.json"), "{not json")
        rc = None
        try:
            repin("fix-skill", manifest_dir=man_dir)
            fails.append("v8 unparsable manifest must fail rc 5")
        except RepinFault as exc:
            rc = exc.code
        vec("v8c-unparsable-manifest-rc5", rc == 5, "rc=%s" % rc)
        man_path = os.path.join(man_dir, "fix-skill.json")
        _wf(man_path, json.dumps({"skill_id": "other-id", "md5": "x"}) + "\n")
        rc = None
        try:
            repin("fix-skill", manifest_dir=man_dir)
            fails.append("v8 id mismatch must fail rc 5")
        except RepinFault as exc:
            rc = exc.code
        vec("v8d-id-mismatch-rc5", rc == 5, "rc=%s" % rc)

        # V9: verify-leg mechanics through a stub verify tool
        stub_ok = os.path.join(tmp, "verify_ok.py")
        stub_red = os.path.join(tmp, "verify_red.py")
        _wf(stub_ok, "import sys\nsys.exit(0)\n")
        _wf(stub_red, "import sys\nprint('V1 roster-13 FAIL')\nsys.exit(1)\n")
        root, man_dir, _src, _digest = make_fixture()
        rc, info = repin("fix-skill", repo_root=root, manifest_dir=man_dir,
                         sources_dir=os.path.join(root, "docs",
                                                  "skill-sources"),
                         verify_tool=stub_ok)
        vec("v9a-verify-green-mechanics",
            rc == 0 and info["verified"] == "green",
            "stub rc 0 -> repin rc 0")
        root, man_dir, _src, _digest = make_fixture()
        man_path = os.path.join(man_dir, "fix-skill.json")
        rc, info = repin("fix-skill", repo_root=root, manifest_dir=man_dir,
                         sources_dir=os.path.join(root, "docs",
                                                  "skill-sources"),
                         verify_tool=stub_red)
        pin = json.loads(_read_bytes(man_path).decode("utf-8"))["md5"]
        vec("v9b-verify-red-loud-pin-stands",
            rc == 7 and info["verified"].startswith("red")
            and pin == hashlib.md5(
                FLAT_SOURCE.encode("utf-8")).hexdigest(),
            "rc=7, the correct pin stays on disk (fail-loud, not revert)")

        # V10: status face (ok / stale / source-missing / unreadable)
        st_dir = os.path.join(tmp, "status_man")
        st_src = os.path.join(tmp, "status_src")
        os.makedirs(st_dir)
        os.makedirs(os.path.join(st_src, "ok-skill"))
        os.makedirs(os.path.join(st_src, "stale-skill"))
        ok_text = "# ok face\n"
        _wf(os.path.join(st_src, "ok-skill", "SKILL.md"), ok_text)
        _wf(os.path.join(st_src, "stale-skill", "SKILL.md"),
            "# stale face\n")
        _wf(os.path.join(st_dir, "ok-skill.json"), json.dumps({
            "skill_id": "ok-skill",
            "file": os.path.join(st_src, "ok-skill", "SKILL.md"),
            "md5": hashlib.md5(ok_text.encode("utf-8")).hexdigest()}) + "\n")
        _wf(os.path.join(st_dir, "stale-skill.json"), json.dumps({
            "skill_id": "stale-skill",
            "file": os.path.join(st_src, "stale-skill", "SKILL.md"),
            "md5": "1" * 32}) + "\n")
        _wf(os.path.join(st_dir, "gone-skill.json"), json.dumps({
            "skill_id": "gone-skill",
            "file": os.path.join(st_src, "gone", "SKILL.md"),
            "md5": "2" * 32}) + "\n")
        _wf(os.path.join(st_dir, "bad-skill.json"), "{oops\n")
        import io as _io

        class NS(object):
            pass
        ns = NS()
        ns.manifest_dir = st_dir
        ns.repo_root = tmp
        ns.sources_dir = st_src
        ns.json = None
        import contextlib
        buf = _io.StringIO()
        with contextlib.redirect_stdout(buf):
            rc = cmd_status(ns)
        face = json.loads(buf.getvalue())
        states = {r["skill_id"]: r.get("state") for r in face["manifests"]}
        vec("v10-status-faces-honest",
            rc == 0 and states.get("ok-skill") == "ok"
            and states.get("stale-skill") == "stale"
            and states.get("gone-skill") == "source-missing"
            and states.get("bad-skill") == "unreadable"
            and face["stale"] == 1 and face["schema"] == STATUS_SCHEMA,
            "states=%s" % states)

        if fails:
            print("== manifest_repin selftest: %d FAIL ==" % len(fails))
            for f in fails:
                print("FAIL:", f)
            return 1
        print("MANIFEST-REPIN-SELFTEST PASS: ten vector groups green")
        return 0
    finally:
        import shutil
        shutil.rmtree(tmp, ignore_errors=True)


def build_parser():
    ap = argparse.ArgumentParser(
        prog=PROG,
        description="repin the md5 pin of a skill manifest after a "
                    "SKILL.md edit, then verify the skill_query coupling")
    ap.add_argument("--selftest", dest="selftest", action="store_true",
                    help="run the frozen fixture battery and exit")
    sub = ap.add_subparsers(dest="cmd")

    def common(p):
        p.add_argument("--repo-root", dest="repo_root", default=None,
                       metavar="DIR",
                       help="repo root for relative source pins (default: "
                            "the parent of tools/, from this script's "
                            "location)")
        p.add_argument("--manifest-dir", dest="manifest_dir", default=None,
                       metavar="DIR",
                       help="manifest root (default docs/skill-manifests "
                            "under the derived repo root)")
        p.add_argument("--sources-dir", dest="sources_dir", default=None,
                       metavar="DIR",
                       help="skill source root (default docs/skill-sources "
                            "under the derived repo root)")

    p_repin = sub.add_parser("repin", help="recompute + write one md5 pin")
    p_repin.add_argument("id", metavar="ID", help="skill id (manifest key)")
    common(p_repin)
    p_repin.add_argument("--no-verify", dest="no_verify",
                         action="store_true",
                         help="skip the skill_query selftest verify leg")
    p_repin.add_argument("--dry-run", dest="dry_run", action="store_true",
                         help="plan the pin write, touch nothing")
    p_repin.add_argument("--verify-tool", dest="verify_tool", default=None,
                         metavar="PATH",
                         help="verify-leg override (selftest stubs only)")
    p_status = sub.add_parser("status",
                              help="read-only staleness table")
    common(p_status)
    p_status.add_argument("--json", dest="json", default=None, metavar="P",
                          help="also write the status face there")
    sub.add_parser("selftest", help="run the frozen fixture battery")
    return ap


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    args = build_parser().parse_args(argv)
    if args.selftest or args.cmd == "selftest":
        return selftest()
    if args.cmd == "repin":
        try:
            rc, _info = repin(args.id, repo_root=args.repo_root,
                              manifest_dir=args.manifest_dir,
                              sources_dir=args.sources_dir,
                              dry_run=args.dry_run,
                              no_verify=args.no_verify,
                              verify_tool=args.verify_tool)
        except RepinFault as exc:
            print("FAIL-LOUD: %s" % exc)
            return exc.code
        return rc
    if args.cmd == "status":
        return cmd_status(args)
    build_parser().print_help()
    return EXIT_USAGE


if __name__ == "__main__":
    sys.exit(main())
