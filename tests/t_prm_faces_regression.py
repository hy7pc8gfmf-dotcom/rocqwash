#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""tests/t_prm_faces_regression.py - regression suite guarding the four
legacy PRM faces (route, score, pack, ledger) against semantic drift.

Mission.  Invoke each legacy face's own --selftest and require rc 0 plus
  its frozen single-line PASS mark; content-pin the SCHEMA constant of each
  face verbatim (exactly one line of the face strip-matches the pinned
  text); exercise each face's usage face (no action flag given) expecting
  rc 2; exercise red-input probes (malformed rows, unreadable files, a
  verification-red spec, a corrupt ledger record) expecting the face's
  documented loud-exit code with the named stderr wording and with nothing
  written to --out or the ledger.  The suite is read-only toward the four
  faces and every other in-repo file: it writes only inside a temp dir it
  deletes afterwards.

Interface.  `python tests/t_prm_faces_regression.py [--selftest]`.
  Default mode runs all seventeen probes; --selftest runs the in-process
  structure group only (file presence, frozen vocabulary, SCHEMA anchors,
  PASS-mark roster) with no subprocess.  One line per probe on stdout plus
  one summary line; every red probe is also named on stderr.

Dependencies.  Python 3 standard library only; zero network.  The four
  faces are invoked out-of-process via `python -I tools/prm_<face>.py`, so
  the suite pins the shipped CLI surface, never an in-process copy.

Evidence.  Observed-at-commit discipline, stated honestly: every pinned
  value in this file was observed against the committed faces at freeze
  time (each pin value verified by `git show` on the freeze commit before
  landing this suite) and is re-derived from the faces at every run, never
  asserted from memory.  The SCHEMA anchors are content pins - the exact
  constant text, not a line number - so docstring growth above the line
  cannot red them while any semantic SCHEMA change still does.  The PASS
  marks are exact single-line pins including the ledger face's vector
  count (29 vectors, the then-live mark this suite's re-pin round
  observed twice before pinning); the re-pin checklist below binds a
  round that grows a face's vector count to move that pin in the same
  round.
  Probe behavior at freeze: four selftests rc 0 with their exact PASS
  marks; four bare invocations rc 2 with argparse "error:" on stderr;
  score red rows rc 9 ("SCORE-RED", "no score written (fail loud)");
  score unreadable rows file rc 9 ("rows unreadable"); pack unreadable
  spec rc 9 ("spec unreadable"); pack verification red rc 1 ("PACK-RED",
  "no pack written (fail loud)"); ledger corrupt record rc 9 with the
  ledger file left uncreated.  The pack verification red is pinned at rc 1
  deliberately: the pack face's documented exit family is 0/1/2 (see its
  Exit-codes block), distinct from score/ledger 0/1/2/9 - pinning 9 there
  would itself be the drift this suite exists to catch.

Exit-codes.  0 every probe green; 1 at least one probe red (each red
  named on stderr); 2 usage error (argparse, e.g. an unknown flag).
"""
# Design notes (outside the five-field block):
#
# Probe roster (17).  Four selftest probes (one per face), four schema
#   anchors (one per face), four usage probes (one per face), five red
#   probes (score bad-row, score unreadable rows, pack unreadable spec,
#   pack verification red, ledger corrupt record).  The schema anchors are
#   content pins: (file, exact text) - the probe strip-matches the pinned
#   text against every line of the face and requires exactly one match
#   (0 matches = the SCHEMA changed or is gone, red; >1 = a duplicated
#   constant, red).  Line numbers are deliberately not pinned: docstring
#   growth above the SCHEMA line must not red a probe that never tested
#   line numbers on purpose.  The selftest marks pin the exact final
#   stdout line of each face's selftest.
#
# Route has no rc 9 by design: its argparse choices pre-validate the input
#   vocabulary, so its only loud exits are rc 1 (selftest red) and rc 2
#   (usage).  The red-probe roster therefore covers score/pack/ledger,
#   exactly the faces that carry an input-red code in their contracts.
#
# The pack verification red probe builds a spec whose only defect is one
#   quote miss (the md5 pin is computed from the fixture source so the pin
#   stays green), asserting the red names the quote and no pack is
#   written - the fail-loud face of the packer, byte-pinned.
#
# Roster note.  Rostered in tests/run_tests.sh as case t_prm_faces
#   (20261214, PRM-build-16 wave): one named case, green criterion rc 0;
#   the suite stays standalone-runnable (`python3 -I
#   tests/t_prm_faces_regression.py`).

import argparse
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile

TOOL = "t_prm_faces_regression"
SUITE_MARK = "T-PRM-FACES-REGRESSION"
SELFTEST_MARK = "T-PRM-FACES-REGRESSION SELFTEST PASS"

FACES = ("route", "score", "pack", "ledger")

EXIT_OK = 0
EXIT_RED = 1

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TOOLS_DIR = os.path.join(ROOT, "tools")

# SCHEMA content pins: (file, exact text).  The probe requires exactly one
#   strip()-matching line per face; never re-introduce a line-number pin
#   (docstring growth above the constant is not drift this suite tests).
SCHEMA_ANCHORS = {
    "route": ("prm_route.py", 'SCHEMA = "rocqwash-prm-route/1"'),
    "score": ("prm_score.py", 'SCHEMA = "rocqwash-prm-score/1"'),
    "pack": ("prm_pack.py", 'SCHEMA = "rocqwash-prm-pack/1"'),
    "ledger": ("prm_ledger.py", 'SCHEMA = "rocqwash-prm-ledger/1"'),
}

# Re-pin checklist (mirrors the GRID27 re-freeze law, tools/prm_route.py:71
#   and :270-274): a round that grows a face's selftest vector count updates
#   that face's PASS-mark pin in the same round.
PASS_MARKS = {
    "route": "prm_route selftest: PASS",
    "score": "prm_score selftest: PASS",
    "pack": "prm_pack selftest: PASS",
    "ledger": "PRM-LEDGER-SELFTEST PASS (29 vectors)",
}

SELFTEST_RED_MARKS = ("SELFTEST RED", "SELFTEST FAIL")
SUBPROC_TIMEOUT_S = 180


def face_path(face):
    """Absolute path of one legacy face tool."""
    return os.path.join(TOOLS_DIR, "prm_%s.py" % face)


def run_face(face, extra):
    """One isolated CLI invocation; returns (rc, stdout, stderr)."""
    proc = subprocess.run(
        [sys.executable, "-I", face_path(face)] + list(extra),
        capture_output=True,
        encoding="utf-8",
        errors="replace",
        timeout=SUBPROC_TIMEOUT_S,
    )
    return proc.returncode, proc.stdout, proc.stderr


def last_line(text):
    """Last non-empty line of a captured stream."""
    lines = [ln for ln in text.splitlines() if ln.strip()]
    return lines[-1] if lines else ""


def schema_probes():
    """Content-pin each face's SCHEMA constant: exactly one strip match.

    The pinned value is the exact constant text, not a line number.  0
    matching lines means the SCHEMA changed or is gone (red); more than
    one means the constant was duplicated (also red); exactly one is
    green regardless of where docstring growth has pushed the line.
    """
    rows = []
    for face in FACES:
        rel, exact = SCHEMA_ANCHORS[face]
        path = os.path.join(TOOLS_DIR, rel)
        with open(path, "r", encoding="utf-8") as handle:
            lines = handle.read().splitlines()
        hits = [no for no, ln in enumerate(lines, 1) if ln.strip() == exact]
        ok = len(hits) == 1
        if ok:
            detail = ""
        elif not hits:
            detail = ("%s holds no line matching %r "
                      "(SCHEMA changed or gone)" % (rel, exact))
        else:
            detail = ("%s holds %d lines matching %r (duplicate SCHEMA"
                      " constant): lines %s"
                      % (rel, len(hits), exact, hits))
        rows.append(("schema.%s" % face, ok, detail))
    return rows


def selftest_probes():
    """Each face's own --selftest: rc 0 plus its frozen PASS mark."""
    rows = []
    for face in FACES:
        name = "selftest.%s" % face
        try:
            rc, out, err = run_face(face, ["--selftest"])
        except subprocess.TimeoutExpired:
            rows.append((name, False, "timeout after %ss" % SUBPROC_TIMEOUT_S))
            continue
        problems = []
        if rc != 0:
            problems.append("rc=%s" % rc)
        mark = last_line(out)
        if mark != PASS_MARKS[face]:
            problems.append("pass mark %r != %r" % (mark, PASS_MARKS[face]))
        if "RED" in mark:
            problems.append("RED in pass mark")
        for line in err.splitlines():
            if any(line.startswith(bad) for bad in SELFTEST_RED_MARKS):
                problems.append("stderr %r" % line)
        rows.append((name, not problems, "; ".join(problems)))
    return rows


def usage_probes():
    """Bare invocation of each face: argparse usage error, rc 2."""
    rows = []
    for face in FACES:
        name = "usage.%s" % face
        try:
            rc, _, err = run_face(face, [])
        except subprocess.TimeoutExpired:
            rows.append((name, False, "timeout after %ss" % SUBPROC_TIMEOUT_S))
            continue
        ok = rc == 2 and "error:" in err
        tail = last_line(err)
        rows.append((name, ok, "" if ok else "rc=%s stderr_tail=%r" % (rc, tail)))
    return rows


def _write(path, text):
    with open(path, "w", encoding="utf-8", newline="\n") as handle:
        handle.write(text)


def red_probes(work):
    """Five red-input probes; fixtures live only under the temp work dir.

    Each probe passes an --out path (or a fresh ledger path) and asserts
    the red face leaves it unwritten/uncreated - fail loud, no partial
    artifact.
    """
    rows = []

    # score: a verdict outside the frozen vocabulary is named, rc 9.
    rows_path = os.path.join(work, "rows_bad.json")
    _write(rows_path, json.dumps([{"label": True, "verdict": "MAYBE",
                                   "grade": "G1"}]))
    out_path = os.path.join(work, "score_out_never.json")
    rc, _, err = run_face("score", ["--rows", rows_path, "--out", out_path])
    problems = []
    if rc != 9:
        problems.append("rc=%s" % rc)
    if "SCORE-RED" not in err:
        problems.append("no SCORE-RED naming")
    if "no score written (fail loud)" not in err:
        problems.append("no fail-loud line")
    if os.path.exists(out_path):
        problems.append("--out was written")
    rows.append(("red.score_bad_row", not problems, "; ".join(problems)))

    # score: an unreadable rows file is rc 9, nothing scored.
    out_path = os.path.join(work, "score_out_never2.json")
    rc, _, err = run_face("score", ["--rows", os.path.join(work, "absent.json"),
                                    "--out", out_path])
    problems = []
    if rc != 9:
        problems.append("rc=%s" % rc)
    if "rows unreadable" not in err:
        problems.append("no rows-unreadable wording")
    if os.path.exists(out_path):
        problems.append("--out was written")
    rows.append(("red.score_unreadable_rows", not problems, "; ".join(problems)))

    # pack: an unreadable spec is rc 9, nothing packed.
    spec_path = os.path.join(work, "spec_corrupt.json")
    _write(spec_path, "not-json{")
    out_path = os.path.join(work, "pack_out_never.json")
    rc, _, err = run_face("pack", ["--spec", spec_path, "--out", out_path])
    problems = []
    if rc != 9:
        problems.append("rc=%s" % rc)
    if "spec unreadable" not in err:
        problems.append("no spec-unreadable wording")
    if os.path.exists(out_path):
        problems.append("--out was written")
    rows.append(("red.pack_unreadable_spec", not problems, "; ".join(problems)))

    # pack: one quote miss is a verification red, rc 1, no pack written.
    src_path = os.path.join(work, "src.md")
    _write(src_path, "alpha line\nbeta line\n")
    src_md5 = hashlib.md5(open(src_path, "rb").read()).hexdigest()
    spec_path = os.path.join(work, "spec_qmiss.json")
    _write(spec_path, json.dumps({
        "chain": {"chain_id": "reg", "chain_type": "probe",
                  "step_no": 1, "round": "R1"},
        "post_deltas": {"wound_closed": True},
        "action": {"note": "regression probe"},
        "evidence": [{"file": "src.md", "volume_line": 1,
                      "text": "NOT-PRESENT-TEXT"}],
        "evidence_md5": [{"file": "src.md", "md5": src_md5}],
        "resolve": {"src.md": os.path.abspath(src_path)},
    }))
    out_path = os.path.join(work, "pack_out_never2.json")
    rc, _, err = run_face("pack", ["--spec", spec_path, "--out", out_path])
    problems = []
    if rc != 1:
        problems.append("rc=%s" % rc)
    if "PACK-RED" not in err:
        problems.append("no PACK-RED naming")
    if "quote miss" not in err:
        problems.append("red does not name the quote miss")
    if "no pack written (fail loud)" not in err:
        problems.append("no fail-loud line")
    if os.path.exists(out_path):
        problems.append("--out was written")
    rows.append(("red.pack_quote_miss", not problems, "; ".join(problems)))

    # ledger: a corrupt record is rc 9 and the ledger is never created.
    bad_rec = os.path.join(work, "bad_record.json")
    _write(bad_rec, "not-json{")
    ledger = os.path.join(work, "fresh", "prm-calibration-ledger.jsonl")
    rc, _, err = run_face("ledger", ["--append", bad_rec, "--ledger", ledger])
    problems = []
    if rc != 9:
        problems.append("rc=%s" % rc)
    if "prm_ledger" not in err:
        problems.append("stderr does not name the tool")
    if os.path.exists(ledger):
        problems.append("ledger was created")
    rows.append(("red.ledger_corrupt_record", not problems, "; ".join(problems)))

    return rows


def _report(rows):
    """Print one line per probe; name every red on stderr; return rc."""
    reds = 0
    for name, ok, detail in rows:
        if ok:
            sys.stdout.write("[PASS] %s\n" % name)
        else:
            reds += 1
            sys.stdout.write("[RED] %s\n" % name)
            sys.stderr.write("%s-RED: %s %s\n" % (SUITE_MARK, name, detail))
    total = len(rows)
    if reds:
        sys.stdout.write("%s RED (%d red of %d probes)\n"
                         % (SUITE_MARK, reds, total))
        return EXIT_RED
    sys.stdout.write("%s PASS (%d probes)\n" % (SUITE_MARK, total))
    return EXIT_OK


def suite_selftest():
    """In-process structure group; no subprocess, single-line PASS mark."""
    fails = []
    if FACES != ("route", "score", "pack", "ledger"):
        fails.append("frozen face vocabulary drifted: %r" % (FACES,))
    for face in FACES:
        if not os.path.isfile(face_path(face)):
            fails.append("face tool missing: %s" % face_path(face))
    if set(PASS_MARKS) != set(FACES):
        fails.append("PASS-mark roster out of register with faces")
    for face, mark in sorted(PASS_MARKS.items()):
        if "PASS" not in mark or "RED" in mark:
            fails.append("PASS mark for %s is not a PASS form: %r"
                         % (face, mark))
    for name, ok, detail in schema_probes():
        if not ok:
            fails.append("%s %s" % (name, detail))
    if fails:
        for line in fails:
            sys.stderr.write("SELFTEST RED: %s\n" % line)
        return EXIT_RED
    sys.stdout.write("%s (%d structure checks)\n" % (SELFTEST_MARK,
                                                     2 + len(FACES) * 2))
    return EXIT_OK


def run_suite():
    """All seventeen probes against a fresh temp work dir."""
    work = tempfile.mkdtemp(prefix="t_prm_faces_regression_")
    try:
        rows = []
        rows.extend(schema_probes())
        rows.extend(selftest_probes())
        rows.extend(usage_probes())
        rows.extend(red_probes(work))
        return _report(rows)
    finally:
        shutil.rmtree(work, ignore_errors=True)


def main(argv=None):
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, OSError):
            pass
    parser = argparse.ArgumentParser(
        description="Regression suite for the four legacy PRM faces "
                    "(route, score, pack, ledger); standalone-runnable.")
    parser.add_argument("--selftest", action="store_true",
                        help="in-process structure group only, no subprocess")
    args = parser.parse_args(argv)
    if args.selftest:
        return suite_selftest()
    return run_suite()


if __name__ == "__main__":
    sys.exit(main())
