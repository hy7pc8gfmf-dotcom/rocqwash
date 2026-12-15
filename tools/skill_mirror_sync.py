#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""skill_mirror_sync.py - skill-canon to distribution-mirror sync tool.

Purpose.  Copy the in-repo skill canon (skills/) onto the distribution
  mirrors so every canon skill lands registry-eligible in the ZCode
  skill loader, which registers a skill only when SKILL.md frontmatter
  carries the standard `description:` key; the two sticky entries
  shipped only descriptionZh/descriptionEn and were silently dropped.
  When the key is absent this tool synthesizes it
  deterministically on the MIRROR side from the descriptionEn block
  (descriptionZh fallback), folded to one line and truncated at a word
  boundary near 400 characters; the canon tree stays read-only and
  writes land under the mirror roots only.
Interface.  python tools/skill_mirror_sync.py [--verify] [--canon DIR]
  [--mirror DIR]... [--json OUT] | --selftest.  Default mode = sync
  (copy + normalize + md5 verify, idempotent); --verify = report only,
  zero writes; --canon/--mirror override the default canon (the repo
  skills/ directory resolved from this file's location) and the two
  default distribution mirrors.
Dependencies.  Python 3 standard library only; zero network; zero
  writes into the canon/repo tree (mirror roots only).
Evidence.  --selftest frozen vector group: synthesis rule V1-V6,
  dual-mirror paths V7-V10, idempotence V11-V12; --verify is the
  read-only three-way md5 assertion form.
Exit-codes.  0 consistent post-run state (and selftest pass); 1
  selftest failure; 2 usage error; 9 hard error (canon missing);
  findings are data, not tool faults.
"""
# Extended contract (kept outside the five-field header so the header
# stays within the 30-line budget of the annotation standard; every fact
# below is carried over from the source volume verbatim in substance):
#
# Description synthesis rule (deterministic): take the `descriptionEn:`
#   block from the canon frontmatter, fold it to one line, truncate at
#   ~400 characters on a word boundary (suffix " ..."); if no
#   descriptionEn exists, fall back to descriptionZh.  The synthesized
#   `description: >-` key is inserted immediately after the `name:` line.
#   A canon frontmatter already carrying `description:` is copied
#   verbatim (the zero-change path), and so are a file with no
#   frontmatter and a frontmatter without a `name:` line (the key has no
#   anchor to sit on).  Content language is irrelevant to the mechanism:
#   folding is key-driven, which is why the descriptionZh fallback vector
#   may exercise real multilingual bytes through escapes while the source
#   itself stays ASCII.
#
# Copy scope: the whole skill directory tree (not just SKILL.md).  The
#   mirror-side SKILL.md is the normalized canon text; every other file
#   is copied byte-for-byte.  Mirror files that no longer exist in canon
#   are removed and reported (delete-true toward the mirror only, never
#   toward the canon).  A canon skill directory without a SKILL.md is
#   never enumerated by a pass (the enumeration filter requires it), so
#   no mirror directory is created for it; the skip-no-canon-skillmd row
#   is the defensive branch taken when sync_skill is called directly.
#
# Selftest boundary: every vector runs inside one scoped private
#   temporary directory (a canon fixture plus two mirror fixtures); the
#   real canon tree and the two distribution mirrors are never touched
#   by --selftest; zero network everywhere.
#
# Modes and writes: default mode syncs (writes under mirror roots only);
#   --verify reports pending drift and writes nothing anywhere; --json
#   writes one caller-named report line.  The read-only assertion form
#   is `python -I -B tools/skill_mirror_sync.py --verify --canon
#   <repo>/skills`, whose per-skill rows give the three-way md5 table
#   (canonNormalized against both mirror copies).

import argparse
import hashlib
import json
import os
import re
import shutil
import sys
import tempfile

DEFAULT_MIRRORS = [
    "C:/Users/Live/.zcode/skills",
    "D:/ComplexAnalysis/knowledge/skills",
]


def default_canon():
    """The repo skills/ directory resolved from this file's location."""
    return os.path.join(
        os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
        "skills")


def md5_file(path):
    h = hashlib.md5()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def read_frontmatter(text):
    if not text.startswith("---"):
        return None, text
    end = text.find("\n---", 3)
    if end < 0:
        return None, text
    return text[4:end], text[end + 4:]


def fold_block(fm, key):
    """Fold a `key: >-` block to one line; None when the key is absent."""
    m = re.search(r"^" + key + r":\s*>-?\s*\n((?:[ \t]+.*\n?)+)", fm, re.M)
    if not m:
        single = re.search(r"^" + key + r":\s*(.+)\n", fm, re.M)
        return single.group(1).strip() if single else None
    lines = [ln.strip() for ln in m.group(1).splitlines()]
    return " ".join(ln for ln in lines if ln)


def truncate_words(text, limit=400):
    if len(text) <= limit:
        return text
    cut = text[:limit]
    return cut[:cut.rfind(" ")].rstrip(" ,;:") + " ..."


def normalize_skill_md(canon_text):
    """Return (mirror_text, patched_flag): ensure standard `description:`."""
    fm, body = read_frontmatter(canon_text)
    if fm is None:
        return canon_text, False
    if re.search(r"^description:\s", fm, re.M):
        return canon_text, False
    desc = fold_block(fm, "descriptionEn") or fold_block(fm, "descriptionZh") or ""
    if not desc:
        return canon_text, False
    desc = truncate_words(desc.replace("\r", ""))
    nm = re.search(r"^name:\s*(.+)\n", fm, re.M)
    if not nm:
        return canon_text, False
    newline = "description: >-\n  " + desc + "\n"
    fm2 = fm[:nm.end()] + newline + fm[nm.end():]
    return "---\n" + fm2 + "\n---" + body, True


def sync_skill(canon_root, skill, mirrors, rows, do_write):
    canon_dir = os.path.join(canon_root, skill)
    canon_md = os.path.join(canon_dir, "SKILL.md")
    if not os.path.isfile(canon_md):
        rows.append({"skill": skill, "action": "skip-no-canon-skillmd"})
        return
    with open(canon_md, encoding="utf-8") as f:
        canon_text = f.read()
    mirror_text, patched = normalize_skill_md(canon_text)
    canon_files = {}
    for dp, _, fs in os.walk(canon_dir):
        for fn in fs:
            fp = os.path.join(dp, fn)
            canon_files[os.path.relpath(fp, canon_dir).replace("\\", "/")] = fp
    for mirror in mirrors:
        mdir = os.path.join(mirror, skill)
        action = "unchanged"
        if do_write:
            os.makedirs(mdir, exist_ok=True)
        for rel, src in sorted(canon_files.items()):
            dst = os.path.join(mdir, rel.replace("/", os.sep))
            payload = None
            if rel == "SKILL.md":
                payload = mirror_text.encode("utf-8")
            cur_md5 = md5_file(dst) if os.path.isfile(dst) else None
            want_md5 = hashlib.md5(
                payload if payload is not None else open(src, "rb").read()
            ).hexdigest()
            if cur_md5 != want_md5:
                if do_write:
                    os.makedirs(os.path.dirname(dst), exist_ok=True)
                    if payload is not None:
                        with open(dst, "wb") as f:
                            f.write(payload)
                    else:
                        shutil.copyfile(src, dst)
                action = ("patched-description"
                          if (rel == "SKILL.md" and patched) else "synced")
        if do_write:
            for dp, _, fs in os.walk(mdir):
                for fn in fs:
                    fp = os.path.join(dp, fn)
                    rel = os.path.relpath(fp, mdir).replace("\\", "/")
                    if rel not in canon_files:
                        os.remove(fp)
                        action = (action if action != "unchanged"
                                  else "stale-removed")
        mirror_skill_md = os.path.join(mdir, "SKILL.md")
        rows.append({
            "skill": skill,
            "mirror": mirror,
            "action": action,
            "md5": md5_file(mirror_skill_md)
            if os.path.isfile(mirror_skill_md) else None,
            "canonNormalized": hashlib.md5(
                mirror_text.encode("utf-8")).hexdigest(),
        })


def run_pass(canon, mirrors, do_write, json_out=None):
    """One sync or verify pass; returns (report, rc)."""
    if not os.path.isdir(canon):
        sys.stderr.write("canon missing: %s\n" % canon)
        return None, 9
    skills = sorted(
        d for d in os.listdir(canon)
        if os.path.isdir(os.path.join(canon, d))
        and os.path.isfile(os.path.join(canon, d, "SKILL.md")))
    rows = []
    for skill in skills:
        sync_skill(canon, skill, mirrors, rows, do_write=do_write)
    summary = {}
    for r in rows:
        summary[r["action"]] = summary.get(r["action"], 0) + 1
    report = {"canon": canon, "mirrors": mirrors, "skills": len(skills),
              "mode": "sync" if do_write else "verify",
              "summary": summary, "rows": rows}
    if json_out:
        with open(json_out, "w", encoding="utf-8") as f:
            f.write(json.dumps(report, ensure_ascii=True) + "\n")
    return report, 0


# --- frozen selftest vector group (scoped private temp fixtures only) ---

ZH_LINE_ONE = "\u4e2d\u6587\u63cf\u8ff0\u5360\u4f4d\u884c\u4e00"
ZH_LINE_TWO = "\u4e2d\u6587\u63cf\u8ff0\u5360\u4f4d\u884c\u4e8c"


def _write_text(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)


def _read_bytes(path):
    with open(path, "rb") as f:
        return f.read()


def _fixture_skill_md(name, zh_lines=None, en_lines=None, with_name=True,
                      with_description=False):
    lines = ["---"]
    if with_name:
        lines.append("name: " + name)
    if with_description:
        lines.append("description: already-present stand-in key")
    if zh_lines:
        lines.append("descriptionZh: >-")
        lines.extend("  " + ln for ln in zh_lines)
    if en_lines:
        lines.append("descriptionEn: >-")
        lines.extend("  " + ln for ln in en_lines)
    lines.append("---")
    lines.append("")
    lines.append("# " + name)
    lines.append("")
    lines.append("Body paragraph stays verbatim.")
    return "\n".join(lines) + "\n"


def _v1_synthesis_insert_after_name():
    with tempfile.TemporaryDirectory(prefix="sms-v1-") as area:
        canon = os.path.join(area, "canon", "skills")
        mirrors = [os.path.join(area, "mirror-one"),
                   os.path.join(area, "mirror-two")]
        _write_text(os.path.join(canon, "demo", "SKILL.md"),
                    _fixture_skill_md(
                        "demo",
                        zh_lines=["Zh line stays verbatim one",
                                  "Zh line stays verbatim two"],
                        en_lines=["Fold these English lines",
                                  "into one synthesized line."]))
        report, rc = run_pass(canon, mirrors, do_write=True)
        assert rc == 0, "run_pass rc %s" % rc
        out = _read_bytes(
            os.path.join(mirrors[0], "demo", "SKILL.md")).decode("utf-8")
        assert out.startswith("---\nname: demo\ndescription: >-\n"), \
            "synthesized key not immediately after the name line"
        assert "Fold these English lines into one synthesized line." in out, \
            "descriptionEn block not folded to one line"
        assert ("descriptionZh: >-" in out
                and "Zh line stays verbatim one" in out
                and "Zh line stays verbatim two" in out), \
            "descriptionZh not verbatim"
        assert "descriptionEn: >-" in out \
            and "Fold these English lines" in out, "descriptionEn not verbatim"
        assert out.endswith("Body paragraph stays verbatim.\n"), \
            "body not verbatim"
        assert _read_bytes(os.path.join(mirrors[1], "demo", "SKILL.md")) \
            == out.encode("utf-8"), "mirror texts diverge"
        patched = [r for r in report["rows"]
                   if r["action"] == "patched-description"]
        assert len(patched) == 2, \
            "patched-description rows %d" % len(patched)


def _v2_already_keyed_zero_change():
    text = _fixture_skill_md("keyed", with_description=True,
                             en_lines=["Already carries the key."])
    mirror_text, patched = normalize_skill_md(text)
    assert patched is False, "already-keyed canon was patched"
    assert mirror_text == text, "already-keyed canon was rewritten"


def _v3_no_frontmatter_verbatim():
    text = "# plain-markdown-skill\n\nNo frontmatter here.\n"
    mirror_text, patched = normalize_skill_md(text)
    assert patched is False, "frontmatter-less file was patched"
    assert mirror_text == text, "frontmatter-less file was rewritten"


def _v4_zh_fallback_multilingual():
    text = _fixture_skill_md("zhonly", zh_lines=[ZH_LINE_ONE, ZH_LINE_TWO])
    mirror_text, patched = normalize_skill_md(text)
    assert patched is True, "zh fallback did not synthesize"
    expected = ZH_LINE_ONE + " " + ZH_LINE_TWO
    assert expected in mirror_text, "zh fallback fold text missing"
    assert mirror_text.count("description: >-") == 1, "key inserted twice"
    assert "descriptionZh: >-" in mirror_text, "source block dropped"


def _v5_word_boundary_truncation():
    long_line = " ".join(["resilience"] * 75)
    text = _fixture_skill_md("long", en_lines=[long_line])
    mirror_text, patched = normalize_skill_md(text)
    assert patched is True, "long description did not synthesize"
    m = re.search(r"^description: >-\n  (.+)\n", mirror_text, re.M)
    assert m, "synthesized description line not found"
    desc = m.group(1)
    assert desc.endswith(" ..."), "no word-boundary ellipsis suffix"
    assert len(desc) <= 405, "truncation limit exceeded: %d" % len(desc)
    assert desc.startswith("resilience"), "fold corrupted the head"


def _v6_no_name_line_no_anchor():
    lines = ["---", "descriptionEn: >-", "  Orphan block without a name.",
             "---", "", "# body"]
    text = "\n".join(lines) + "\n"
    mirror_text, patched = normalize_skill_md(text)
    assert patched is False, "name-less frontmatter was patched"
    assert mirror_text == text, "name-less frontmatter was rewritten"


def _v7_dual_mirror_parity():
    with tempfile.TemporaryDirectory(prefix="sms-v7-") as area:
        canon = os.path.join(area, "canon", "skills")
        mirrors = [os.path.join(area, "mirror-one"),
                   os.path.join(area, "mirror-two")]
        _write_text(os.path.join(canon, "demo", "SKILL.md"),
                    _fixture_skill_md(
                        "demo", en_lines=["Dual mirror parity probe."]))
        _write_text(os.path.join(canon, "demo", "notes.md"), "aux bytes one\n")
        report, rc = run_pass(canon, mirrors, do_write=True)
        assert rc == 0, "run_pass rc %s" % rc
        rows = [r for r in report["rows"] if r["skill"] == "demo"]
        assert len(rows) == 2, \
            "expected one row per mirror, got %d" % len(rows)
        per_mirror = {}
        for r in rows:
            got = _read_bytes(os.path.join(r["mirror"], "demo", "SKILL.md"))
            per_mirror[r["mirror"]] = got
            assert r["md5"] == r["canonNormalized"], "row md5 pair mismatch"
            assert hashlib.md5(got).hexdigest() == r["md5"], "row md5 stale"
        assert per_mirror[mirrors[0]] == per_mirror[mirrors[1]], \
            "dual mirrors not byte-identical"
        assert _read_bytes(os.path.join(mirrors[0], "demo", "notes.md")) \
            == _read_bytes(os.path.join(mirrors[1], "demo", "notes.md")), \
            "aux file parity broken"


def _v8_stale_removed_both_mirrors():
    with tempfile.TemporaryDirectory(prefix="sms-v8-") as area:
        canon = os.path.join(area, "canon", "skills")
        mirrors = [os.path.join(area, "mirror-one"),
                   os.path.join(area, "mirror-two")]
        _write_text(os.path.join(canon, "keyed", "SKILL.md"),
                    _fixture_skill_md("keyed", with_description=True,
                                      en_lines=["Stale removal probe."]))
        report, rc = run_pass(canon, mirrors, do_write=True)
        assert rc == 0, "populate pass rc %s" % rc
        report, rc = run_pass(canon, mirrors, do_write=True)
        assert rc == 0 and report["summary"].get("unchanged") == 2, \
            "settled pass not clean: %s" % report["summary"]
        for m in mirrors:
            _write_text(os.path.join(m, "keyed", "stale_old.md"), "stale\n")
        report, rc = run_pass(canon, mirrors, do_write=True)
        assert rc == 0, "second pass rc %s" % rc
        stale = [r for r in report["rows"]
                 if r["action"] == "stale-removed"]
        assert len(stale) == 2, "stale rows %d" % len(stale)
        for m in mirrors:
            assert not os.path.exists(
                os.path.join(m, "keyed", "stale_old.md")), \
                "stale mirror file survived in %s" % m
        assert os.path.isfile(os.path.join(canon, "keyed", "SKILL.md")), \
            "canon side was touched by stale removal"


def _v9_skip_no_canon_skillmd():
    with tempfile.TemporaryDirectory(prefix="sms-v9-") as area:
        canon = os.path.join(area, "canon", "skills")
        mirrors = [os.path.join(area, "mirror-one"),
                   os.path.join(area, "mirror-two")]
        _write_text(os.path.join(canon, "broken", "placeholder.txt"), "x\n")
        report, rc = run_pass(canon, mirrors, do_write=True)
        assert rc == 0, "run_pass rc %s" % rc
        assert report["skills"] == 0 and report["rows"] == [], \
            "canon dir without SKILL.md was enumerated: %s" % report["rows"]
        for m in mirrors:
            assert not os.path.isdir(os.path.join(m, "broken")), \
                "mirror dir created for a canon dir without SKILL.md"
        rows = []
        sync_skill(canon, "broken", mirrors, rows, do_write=True)
        assert rows == [{"skill": "broken",
                         "action": "skip-no-canon-skillmd"}], \
            "defensive branch row drifted: %s" % rows
        for m in mirrors:
            assert not os.path.isdir(os.path.join(m, "broken")), \
                "defensive branch created a mirror dir"


def _v10_verify_zero_write():
    with tempfile.TemporaryDirectory(prefix="sms-v10-") as area:
        canon = os.path.join(area, "canon", "skills")
        mirrors = [os.path.join(area, "mirror-one"),
                   os.path.join(area, "mirror-two")]
        _write_text(os.path.join(canon, "demo", "SKILL.md"),
                    _fixture_skill_md(
                        "demo", en_lines=["Verify zero-write probe."]))
        _write_text(os.path.join(canon, "demo", "notes.md"), "aux bytes old\n")
        run_pass(canon, mirrors, do_write=True)
        skill_md = os.path.join(mirrors[0], "demo", "SKILL.md")
        aux_md = os.path.join(mirrors[0], "demo", "notes.md")
        before = (md5_file(skill_md), md5_file(aux_md))
        _write_text(os.path.join(canon, "demo", "notes.md"),
                    "aux bytes new\n")
        report, rc = run_pass(canon, mirrors, do_write=False)
        assert rc == 0 and report["mode"] == "verify", "mode not verify"
        assert report["summary"].get("synced") == 2, \
            "verify did not report pending drift: %s" % report["summary"]
        after = (md5_file(skill_md), md5_file(aux_md))
        assert before == after, "verify mode wrote to the mirror"
        assert md5_file(os.path.join(mirrors[1], "demo", "notes.md")) \
            == before[1], "verify mode wrote to the second mirror"


def _v11_idempotent_second_pass():
    with tempfile.TemporaryDirectory(prefix="sms-v11-") as area:
        canon = os.path.join(area, "canon", "skills")
        mirrors = [os.path.join(area, "mirror-one"),
                   os.path.join(area, "mirror-two")]
        _write_text(os.path.join(canon, "demo", "SKILL.md"),
                    _fixture_skill_md(
                        "demo", en_lines=["Idempotence probe.",
                                          "Second fixture line."]))
        _write_text(os.path.join(canon, "demo", "notes.md"), "aux bytes\n")
        run_pass(canon, mirrors, do_write=True)
        snapshot = {}
        for m in mirrors:
            for fn in ("SKILL.md", "notes.md"):
                fp = os.path.join(m, "demo", fn)
                snapshot[fp] = md5_file(fp)
        report, rc = run_pass(canon, mirrors, do_write=True)
        assert rc == 0, "second pass rc %s" % rc
        assert report["summary"] == {"unchanged": 2}, \
            "second pass not clean: %s" % report["summary"]
        for fp, digest in snapshot.items():
            assert md5_file(fp) == digest, "mirror file drifted: %s" % fp


def _v12_report_json_shape():
    with tempfile.TemporaryDirectory(prefix="sms-v12-") as area:
        canon = os.path.join(area, "canon", "skills")
        mirrors = [os.path.join(area, "mirror-one"),
                   os.path.join(area, "mirror-two")]
        _write_text(os.path.join(canon, "demo", "SKILL.md"),
                    _fixture_skill_md(
                        "demo", en_lines=["Report shape probe."]))
        out = os.path.join(area, "report.json")
        report, rc = run_pass(canon, mirrors, do_write=True, json_out=out)
        assert rc == 0, "run_pass rc %s" % rc
        with open(out, encoding="utf-8") as f:
            lines = f.read().splitlines()
        assert len(lines) == 1, "report json is not one line"
        parsed = json.loads(lines[0])
        assert sorted(parsed) == ["canon", "mirrors", "mode", "rows",
                                  "skills", "summary"], "report keys drifted"
        assert parsed["skills"] == 1 and parsed["mode"] == "sync", \
            "report scalars wrong"
        assert len(parsed["rows"]) == 2, "report rows not one per mirror"


VECTORS = [
    ("V1 synthesis fold-and-insert", _v1_synthesis_insert_after_name),
    ("V2 already-keyed zero-change path", _v2_already_keyed_zero_change),
    ("V3 no-frontmatter verbatim path", _v3_no_frontmatter_verbatim),
    ("V4 descriptionZh fallback (multilingual bytes)",
     _v4_zh_fallback_multilingual),
    ("V5 word-boundary truncation", _v5_word_boundary_truncation),
    ("V6 no-name-line no-anchor path", _v6_no_name_line_no_anchor),
    ("V7 dual-mirror parity (md5 three-way)", _v7_dual_mirror_parity),
    ("V8 stale removed on both mirrors, canon untouched",
     _v8_stale_removed_both_mirrors),
    ("V9 skip-no-canon-skillmd", _v9_skip_no_canon_skillmd),
    ("V10 verify mode zero-write", _v10_verify_zero_write),
    ("V11 idempotent second pass", _v11_idempotent_second_pass),
    ("V12 report json shape", _v12_report_json_shape),
]


def selftest():
    """Run the frozen vector group; every fixture lives in temp dirs."""
    failures = []
    for name, fn in VECTORS:
        try:
            fn()
            print("  PASS %s" % name)
        except AssertionError as exc:
            failures.append(name)
            print("  FAIL %s: %s" % (name, exc))
    print("SKILL-MIRROR-SYNC SELFTEST: %d/%d vectors pass"
          % (len(VECTORS) - len(failures), len(VECTORS)))
    return 1 if failures else 0


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--verify", action="store_true",
                        help="report only, zero writes")
    parser.add_argument("--canon",
                        help="canon skills directory (default: the repo "
                             "skills/ directory resolved from this file)")
    parser.add_argument("--mirror", action="append",
                        help="mirror root (repeatable; default: the two "
                             "distribution mirrors)")
    parser.add_argument("--json", dest="json_out",
                        help="write the report json to this path")
    parser.add_argument("--selftest", action="store_true",
                        help="run the frozen vector group in private "
                             "temporary directories")
    args = parser.parse_args()

    if args.selftest:
        return selftest()

    canon = args.canon or default_canon()
    mirrors = args.mirror or list(DEFAULT_MIRRORS)
    report, rc = run_pass(canon, mirrors, do_write=not args.verify,
                          json_out=args.json_out)
    if report is not None:
        print("SKILL-MIRROR-SYNC %s: %d skills %s"
              % ("VERIFY" if args.verify else "SYNC", report["skills"],
                 json.dumps(report["summary"], sort_keys=True)))
        for r in report["rows"]:
            if r.get("action") not in ("unchanged",):
                print("  %-24s %-40s %s"
                      % (r["skill"], r.get("mirror", ""), r["action"]))
    return rc


if __name__ == "__main__":
    sys.exit(main())
