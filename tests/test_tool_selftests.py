#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""test_tool_selftests.py: tools/ selftest meta enumerator hookup (tests/).
Purpose.  The meta-verification layer for the tools/ selftest face: enumerate
  every tool under tools/*.py (leading-`_` helpers excluded) and require each
  to hold a declared --selftest face (the quoted flag literal in source)
  exiting rc=0, a registered in-file exemption marker
  "# selftest-exempt: <basis>" (basis non-empty), or - the GOV-WAVE-20261225
  B-4 dedup increment - a valid "# selftest-covered-by: <case>" marker whose
  rostered suite case really drives the face (validated against the
  run_tests.sh CASES roster and the case's runner legs); a red, missing,
  undeclared, or invalidly-covered selftest fails the meta test and lists
  the names, so any self-proof absence stays visible in every suite run on
  both CI faces and the coverage marker can never quietly waive a face into
  zero coverage.
Interface.  python3 tests/test_tool_selftests.py [--repo DIR] [--timeout N]
  [--workers N] [--selftest] | [--prove]; suite entries via run_tests.sh
  t_tool_selftests and t_tool_probes.  --repo defaults to the repo root
  (tests/' parent); --timeout is the per-attempt cap seconds (default 1800);
  one cap overrun grants one retry; an exempted or validly-covered tool
  never runs here; --workers is the concurrent declared-face count (default
  1, the 20261226 W1-B2 inner-layer governance; --workers N raises the pool
  for a standalone diagnostic run); --selftest runs the vector
  face; --prove runs the planted-fault probe proof face over PROBE_ROSTER.
Dependencies.  Python 3 standard library only; one subprocess per declared
  face with python -B (an overrunning run is started once more; declared
  faces run concurrently in a bounded thread pool, the report staying in
  the sorted universe order); zero network; zero writes (temp fixtures
  only; vector stubs under tempfile).
Evidence.  One line per tool: PASS, SKIP (rc=111, the suite's standing
  environment-absent code, with the tool's own reason), EXEMPT with the
  registered basis, or FAIL with class and detail; plus a bounded excerpt,
  a FAIL list, and a SUMMARY line; the universe derives from the tools/
  directory at run time; --selftest prints [SELFTEST] check lines; --prove
  prints PROVEN / SKIPPED-TOOLCHAIN / CANNOT-FAIL / PROOF-SUMMARY lines.
Exit-codes.  0 all green/skipped/exempted (registered basis); 1 any FAIL
  (names listed); 2 usage error; --selftest: 0 green, 1 any check red;
  --prove: 0 every rostered probe literal proven (SKIPPED-TOOLCHAIN listed
  on rc 111), 1 a carrier selftest red, 2 CANNOT-FAIL (green carrier with
  the probe literal absent, or a missing rostered file).
"""

import argparse
import contextlib
import io
import os
import re
import subprocess
import sys
import tempfile

from concurrent import futures

# The registered exemption marker: one line, "# selftest-exempt: <basis>",
# basis non-empty (leading indentation tolerated, the shape after "#" is
# literal).
EXEMPT_RE = re.compile(r"^\s*# selftest-exempt: (\S.*)$")

# The registered coverage marker (the GOV-WAVE-20261225 B-4 dedup
# increment): one line, "# selftest-covered-by: <case>", naming the one
# rostered suite case that drives this tool's --selftest face.  A tool
# carrying it is NOT re-run by this enumerator - the rostered case is the
# runner - but the registration is validated against tests/run_tests.sh
# (the case must sit on the CASES roster and a non-comment runner leg
# must actually drive the tool's --selftest, directly or through the
# tests/ face it invokes); an invalid marker answers a loud FAIL, so the
# marker can never quietly waive a selftest into zero coverage.
COVERED_BY_RE = re.compile(r"^\s*# selftest-covered-by: (\S.*)$")

# The suite entry the coverage validation reads (CASES roster + the t_*
# runner functions), and the invocation-literal face it accepts as
# "drives the tool" (line-initial on a non-comment runner line, or the
# tests/*.py file the runner invokes carrying the tool stem plus a
# quoted --selftest literal).
SUITE_RUN_SH = os.path.join("tests", "run_tests.sh")
SUITE_CASES_RX = re.compile(r'(?ms)^CASES="(.*?)"')
RUNNER_BODY_RX = re.compile(r"(?ms)^(%s)\(\) \{(.*?)^\}" % r"[A-Za-z0-9_]+")
TESTS_FILE_RX = re.compile(r'"\$REPO/tests/([A-Za-z0-9_]+)\.py"')

# A quoted "--selftest" literal in the source (an argparse flag name or a
# pre-argparse argv membership form) declares the face.  The declaration is
# judged statically from the file text: a tool without the literal has no
# face to run, and per the contract it must then hold a registered
# exemption.
QUOTED_SELFTEST_RE = re.compile(r"""["']--selftest["']""")

# The suite's standing environment-absent yield code (run_tests.sh exit
# contract: a case exiting 111 = SKIP, not red).  A tool selftest that
# declares 111 reports its own loud reason; the meta layer carries it as a
# SKIP line, visible and excluded from the FAIL list.
SKIP_RC = 111

# The planted-fault probe roster (--prove face): tool file name -> the
# probe-line literals its --selftest output must carry.  Each literal names
# a planted known-bad input the guard must report (count_guard's drift
# injection, norm_lint's planted jargon/forbidden vectors, axiom_guard's
# strict-mode red plants, statement_identity's uncast row, anchor_guard's
# vacuous-certificate pipeline).  A carrier whose selftest is green while
# its probe literal is absent proves nothing - the probe is gone - and the
# face answers CANNOT-FAIL rc 2.  A carrier whose selftest honestly skips
# on the toolchain (rc 111) is listed SKIPPED-TOOLCHAIN: visible, never
# counted green, never a FAIL.
PROBE_ROSTER = {
    "count_guard.py": ["V2 drift injection"],
    "norm_lint.py": ["coq-comment-face", "citation-date-exempt"],
    "axiom_guard.py": ["strict-compile-broken-red", "strict-trust-alarm-red"],
    "statement_identity.py": ["uncast row detected"],
    "anchor_guard.py": ["vacuous certificate"],
}

# The CANNOT-FAIL exit code: a rostered carrier read green while its probe
# literal is absent (or the roster itself is unreadable).  The meta
# enumerator's ordinary red stays 1; 2 is reserved for "this proof face
# proves nothing".
PROBE_ABSENT_RC = 2

# One granted retry on a cap overrun: a timed-out run is started once more,
# and only a second consecutive overrun is judged a timeout, so a single
# overrun under machine load does not decide the outcome.
MAX_TIMEOUT_ATTEMPTS = 2

# 20261220 remediation-wave bump (PRM-REM-20261220, audit gap family
# "evolve.py 超时边际"): the audited唯一败因 of this suite item was the 120 s
# per-tool cap - tools/evolve.py --selftest runs rc 0 in ~94 s direct and
# overruns under suite machine load (one measured CI face), which reds a
# green tool.  The cap is an environment margin, never a quality gate, so
# it rolls to the audit-verified 300 s; the retry-on-overrun contract and
# every rc semantics stay untouched.
#
# 20261225 second bump (CI-DUR-02, run 51777382779): the suite's parallel
# roster era genuinely loads the box (this case runs beside five other
# cases), and the same evolve.py leg needed >180 s again - its inner
# borrowed cap starved first (fixed on the evolve face by giving the cli
# leg its own 600 s cap), and the remaining binding constraint is this
# outer window.  Same audit rule as 20261220: environment margin, never a
# quality gate; the retry-on-overrun contract is unchanged, and only a
# pathologically hung tool ever burns the window (normal selftests pass in
# seconds).
#
# 20261226 third bump (TG-WAVE-20261226 W1-B2, the work order Wave-1
# acceptance's inner-layer timeout governance): the roster grew to 114
# cases and the suite runs at ROCWASH_SUITE_JOBS=6, so this case now
# shares the box with five sibling cases that themselves spawn native
# toolchain children; the cap is still an environment margin, so it
# triples (600 -> 1800) and the declared-face pool below defaults to one
# (the suite's own worker pool stays the only parallelism).  The
# retry-on-overrun contract and every rc semantics stay untouched.
DEFAULT_TIMEOUT = 1800
EXCERPT_LINES = 3
EXCERPT_WIDTH = 160

# Declared faces run sequentially by default: the 20261226 W1-B2 inner-layer
# governance pins the default pool at one face, because the suite itself
# already fans cases out (ROCWASH_SUITE_JOBS) and a nested pool doubles the
# contention the per-attempt cap then has to absorb.  --workers N still
# raises the pool explicitly for a standalone diagnostic run.
DEFAULT_WORKERS = 1

# The vector face (--selftest): its own small cap and stub sleep, so a real
# cap overrun is exercised without inflating the runtime; the stub sleep
# must stay above the cap for the overrun to be reproducible.
VECTOR_CAP = 2
VECTOR_SLEEP = 30


def tool_universe(tools_dir):
    """The enumerated universe: tools/*.py sorted, leading-`_` names excluded."""
    names = sorted(fn for fn in os.listdir(tools_dir)
                   if fn.endswith(".py") and not fn.startswith("_")
                   and os.path.isfile(os.path.join(tools_dir, fn)))
    return names


def read_text(path):
    """Read one tool file as utf-8 text (strict); errors propagate."""
    with io.open(path, "r", encoding="utf-8", errors="strict") as fh:
        return fh.read()


def exempt_basis(text):
    """The registered exemption basis (first marker line wins), or None.

    A marker registers only when the basis after the colon is non-empty;
    an exemption without a basis is not a registration.
    """
    for line in text.splitlines():
        m = EXEMPT_RE.match(line)
        if m:
            return m.group(1)
    return None


def covered_by_case(text):
    """The registered covered-by case name (first marker line wins), or
    None.  A marker registers only when the case name after the colon is
    non-empty."""
    for line in text.splitlines():
        m = COVERED_BY_RE.match(line)
        if m:
            return m.group(1).strip()
    return None


def _runner_lines(body):
    """The non-comment lines of one runner function body (comment
    citations never count as an invocation, the same discipline as the
    doc_lint wiring check's line-initial anchor)."""
    return [ln for ln in body.splitlines() if ln.lstrip() and
            not ln.lstrip().startswith("#")]


def validate_covered_by(repo, tool_rel, case):
    """Anti-abuse validation for one covered-by registration.

    Returns None when the registration holds - the named case sits on the
    tests/run_tests.sh CASES roster and a non-comment leg of its runner
    actually drives the tool's --selftest (the runner line carries both
    the tool stem and the flag, or the runner invokes a tests/<file>.py
    whose source carries the tool stem plus a quoted --selftest literal) -
    else the loud human reason the marker cannot be honored.  A missing
    suite entry file, roster block, or runner function is a loud failure,
    never a silent accept.
    """
    run_sh = os.path.join(repo, SUITE_RUN_SH)
    if not os.path.isfile(run_sh):
        return ("covered-by marker names case '%s' but %s is missing"
                % (case, SUITE_RUN_SH))
    with io.open(run_sh, "r", encoding="utf-8") as fh:
        rt_text = fh.read()
    m = SUITE_CASES_RX.search(rt_text)
    if m is None:
        return ("covered-by marker names case '%s' but %s carries no"
                " CASES roster block" % (case, SUITE_RUN_SH))
    roster = m.group(1).replace("\\\n", " ").split()
    if case not in roster:
        return ("covered-by marker names case '%s' but the case is not on"
                " the CASES roster" % case)
    body = None
    for fm in RUNNER_BODY_RX.finditer(rt_text):
        if fm.group(1) == case:
            body = fm.group(2)
            break
    if body is None:
        return ("covered-by marker names case '%s' but no %s() runner"
                " function exists in %s" % (case, case, SUITE_RUN_SH))
    stem = os.path.basename(tool_rel)
    for ln in _runner_lines(body):
        if stem in ln and "--selftest" in ln:
            return None
    for tname in sorted(set(TESTS_FILE_RX.findall(body))):
        tpath = os.path.join(repo, "tests", tname + ".py")
        if not os.path.isfile(tpath):
            continue
        with io.open(tpath, "r", encoding="utf-8") as fh:
            ttext = fh.read()
        if stem in ttext and QUOTED_SELFTEST_RE.search(ttext):
            return None
    return ("covered-by marker names case '%s' but no non-comment leg of"
            " that runner drives %s --selftest" % (case, tool_rel))


def run_selftest(path, timeout, full=False):
    """One declared --selftest face, with one retry on a cap overrun.

    Runs the face with python -B (the suite convention) up to
    MAX_TIMEOUT_ATTEMPTS times: a run that overruns the cap is started
    once more, and only a second consecutive overrun yields rc None.  Any
    completed run decides the outcome on its own (a red or skipped rc is
    never retried).  Returns (rc, out): rc is the child exit code, or
    None when every attempt overran the cap; out is the merged
    stdout/stderr text of the deciding run - the first EXCERPT_LINES
    lines, each clipped (the excerpt form used by the enumeration), or
    with full=True the complete text (the form the --prove face scans
    for probe literals), decode errors replaced.
    """
    env = dict(os.environ)
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    env["PYTHONIOENCODING"] = "utf-8"
    cmd = [sys.executable, "-B", path, "--selftest"]
    for _attempt in range(MAX_TIMEOUT_ATTEMPTS):
        try:
            pr = subprocess.run(
                cmd,
                stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                timeout=timeout, env=env)
        except subprocess.TimeoutExpired:
            continue
        out = pr.stdout.decode("utf-8", errors="replace")
        if full:
            return pr.returncode, out
        lines = [ln[:EXCERPT_WIDTH] for ln in out.splitlines()[:EXCERPT_LINES]]
        return pr.returncode, " | ".join(lines)
    return None, ""


def _run_faces(jobs, timeout, workers):
    """The declared faces of one face-run, executed concurrently.

    jobs is the (rel, path) list in report order; each job's run_selftest
    call (per-attempt cap, one granted retry) runs in a bounded thread
    pool - subprocess.run releases the GIL, so threads carry the waits
    without a process fan-out.  Returns {rel: (rc, out)} decided per job;
    workers=1 (or a single-job list) keeps the sequential form.  A child
    that cannot spawn raises from the waiting loop, the same loud
    propagation as the sequential enumerator.
    """
    if not jobs:
        return {}
    results = {}
    with futures.ThreadPoolExecutor(
            max_workers=min(workers, len(jobs))) as pool:
        futs = {pool.submit(run_selftest, path, timeout, True): rel
                for rel, path in jobs}
        for fut in futures.as_completed(futs):
            results[futs[fut]] = fut.result()
    return results


def _stub_body(marker, sleep_always):
    """A generated stub fixture script: counts its starts, sleeps on demand.

    Each start appends to the marker file (the direct evidence that exactly
    one retry was granted) and then sleeps past the vector cap; with
    sleep_always cleared it sleeps on its first start only, so the second
    start (the granted retry) returns immediately.
    """
    lines = [
        "import os",
        "import sys",
        "import time",
        "",
        "marker = %r" % (marker,),
        'if "--selftest" in sys.argv:',
        "    seen = 0",
        "    if os.path.exists(marker):",
        "        with open(marker) as fh:",
        '            seen = int(fh.read().strip() or "0")',
        '    with open(marker, "w") as fh:',
        "        fh.write(str(seen + 1))",
    ]
    if sleep_always:
        lines.append("    time.sleep(%d)" % (VECTOR_SLEEP,))
    else:
        lines.append("    if seen == 0:")
        lines.append("        time.sleep(%d)" % (VECTOR_SLEEP,))
    return "\n".join(lines) + "\n"


FAST_STUB_BODY = (
    "import sys\n"
    "\n"
    'if "--selftest" in sys.argv:\n'
    '    print("fast stub green")\n'
)


def _write_stub(directory, name, body):
    """Write one stub fixture into the vector directory and return its path."""
    path = os.path.join(directory, name)
    with io.open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(body)
    return path


def _marker_count(marker):
    """The number of starts a stub recorded (0 when the marker is absent)."""
    if not os.path.exists(marker):
        return 0
    with io.open(marker, "r", encoding="utf-8") as fh:
        text = fh.read().strip()
    return int(text) if text else 0


def selftest_vectors():
    """The meta layer's own vector face: retry semantics over slow stubs.

    Five vector groups, each in its own tempfile directory (offline, zero
    repository writes):

    1. retry-once: a stub over the cap on its first start only comes back
       rc=0 through the single granted retry, and its marker shows exactly
       two starts (no further retry was spent).
    2. two consecutive overruns: a stub over the cap on both starts comes
       back rc=None after exactly two starts, so a genuinely hung face
       keeps failing.
    3. output contract: the enumeration over a synthetic repository exits
       1 and prints the standing timeout FAIL line for the double-overrun
       stub, and prints the standing PASS line for a fast stub.
    4. probe proof face: the roster contract over synthetic carriers.
    5. covered-by registration: a valid marker hands the face to its
       rostered runner without a re-run, and every invalid marker form
       (off-roster case, idle runner, faceless tool) answers the loud FAIL.

    Prints one [SELFTEST] line per check plus a [SELFTEST-SUMMARY] line;
    returns 0 all green, 1 any check red.
    """
    checks = []

    with tempfile.TemporaryDirectory(prefix="t_tool_selftests_retry_") as tmp:
        marker = os.path.join(tmp, "attempts.txt")
        stub = _write_stub(tmp, "slow_once_stub.py",
                           _stub_body(marker, sleep_always=False))
        rc, _ = run_selftest(stub, VECTOR_CAP)
        checks.append(("retry-once lands rc=0", rc == 0))
        checks.append(("retry-once spends exactly two starts",
                       _marker_count(marker) == 2))

    with tempfile.TemporaryDirectory(prefix="t_tool_selftests_hang_") as tmp:
        marker = os.path.join(tmp, "attempts.txt")
        stub = _write_stub(tmp, "slow_always_stub.py",
                           _stub_body(marker, sleep_always=True))
        rc, _ = run_selftest(stub, VECTOR_CAP)
        checks.append(("two consecutive overruns land rc=None", rc is None))
        checks.append(("two overruns spend exactly two starts",
                       _marker_count(marker) == 2))

    with tempfile.TemporaryDirectory(prefix="t_tool_selftests_words_") as tmp:
        tools = os.path.join(tmp, "tools")
        os.mkdir(tools)
        _write_stub(tools, "slow_stub.py",
                    _stub_body(os.path.join(tmp, "attempts.txt"), True))
        _write_stub(tools, "fast_stub.py", FAST_STUB_BODY)
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            code = main(["--repo", tmp, "--timeout", str(VECTOR_CAP)])
        out = buf.getvalue()
        checks.append(("enumeration exits 1 on the double-overrun tool",
                       code == 1))
        checks.append(("timeout FAIL wording stays",
                       ("[FAIL] tools/slow_stub.py timeout: exceeded %ds"
                        % VECTOR_CAP) in out))
        checks.append(("fast tool keeps the standing PASS line",
                       "[PASS] tools/fast_stub.py" in out))

    # 4. probe proof face: the roster contract over synthetic carriers
    #    (a planted literal proven; a clean read without the literal is
    #    CANNOT-FAIL rc 2; the honest toolchain skip is listed and stays
    #    out of both counts; a red carrier stays the ordinary red; a
    #    missing rostered file is CANNOT-FAIL).
    with tempfile.TemporaryDirectory(prefix="t_tool_selftests_prove_") as tmp:
        tools = os.path.join(tmp, "tools")
        os.mkdir(tools)
        _write_stub(tools, "probe_ok.py",
                    "import sys\nprint('PASS planted probe reports red')\n"
                    "sys.exit(0)\n")
        _write_stub(tools, "probe_gone.py",
                    "import sys\nprint('PASS an unrelated clean vector')\n"
                    "sys.exit(0)\n")
        _write_stub(tools, "probe_skip.py",
                    "import sys\nprint('SKIP: no toolchain here')\n"
                    "sys.exit(111)\n")
        _write_stub(tools, "probe_red.py",
                    "import sys\nprint('[FAIL] the fixture is broken')\n"
                    "sys.exit(1)\n")
        roster_ok = {"probe_ok.py": ["planted probe reports red"]}
        roster_gone = {"probe_gone.py": ["planted probe reports red"]}
        roster_skip = {"probe_skip.py": ["planted probe reports red"]}
        roster_red = {"probe_red.py": ["planted probe reports red"]}
        roster_missing = {"probe_absent.py": ["anything"]}
        for label, roster, want in (
                ("proven carrier lands rc 0", roster_ok, 0),
                ("green-without-literal is CANNOT-FAIL rc 2", roster_gone, 2),
                ("toolchain skip is listed, face stays rc 0", roster_skip, 0),
                ("red carrier keeps the ordinary red rc 1", roster_red, 1),
                ("missing rostered file is CANNOT-FAIL rc 2",
                 roster_missing, 2)):
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                code = prove_face(tools, VECTOR_CAP, roster=roster)
            out = buf.getvalue()
            checks.append((label, code == want))
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            prove_face(tools, VECTOR_CAP, roster=roster_skip)
        checks.append(("skip face prints the SKIPPED-TOOLCHAIN listing",
                       "[SKIPPED-TOOLCHAIN] tools/probe_skip.py" in
                       buf.getvalue()))

    # 5. covered-by registration face (the GOV-WAVE-20261225 B-4 dedup
    #    increment): a valid marker hands the face to its rostered runner
    #    (the tool is not re-run - the marker-counting stub records zero
    #    starts); a marker naming a case off the CASES roster, a marker
    #    naming a rostered case whose runner never drives the face, and a
    #    marker on a faceless tool each answer the loud FAIL, and the
    #    enumeration exits 1.
    with tempfile.TemporaryDirectory(prefix="t_tool_selftests_covered_") as tmp:
        tools = os.path.join(tmp, "tools")
        os.makedirs(tools)
        tests = os.path.join(tmp, "tests")
        os.mkdir(tests)
        marker = os.path.join(tmp, "attempts.txt")
        _write_stub(tools, "cover_ok.py",
                    _stub_body(marker, sleep_always=False)
                    + "# selftest-covered-by: t_cover\n")
        _write_stub(tools, "cover_roster_gone.py",
                    FAST_STUB_BODY
                    + "# selftest-covered-by: t_absent\n")
        _write_stub(tools, "cover_idle.py",
                    FAST_STUB_BODY
                    + "# selftest-covered-by: t_idle\n")
        _write_stub(tools, "cover_faceless.py",
                    "import sys\n"
                    'print("no declared face here")\n'
                    + "# selftest-covered-by: t_cover\n")
        _write_stub(tests, "run_tests.sh",
                    'CASES="t_cover t_idle"\n'
                    "\n"
                    "t_cover() {\n"
                    '  "$PY" -B "$REPO/tools/cover_ok.py" --selftest\n'
                    "}\n"
                    "\n"
                    "t_idle() {\n"
                    '  echo "idle runner, drives nothing"\n'
                    "}\n")
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            code = main(["--repo", tmp, "--timeout", str(VECTOR_CAP)])
        out = buf.getvalue()
        checks.append(("valid marker skips the re-run and counts covered",
                       "[COVERED] tools/cover_ok.py covered-by t_cover" in out
                       and "covered=1" in out))
        checks.append(("covered tool's face never ran here",
                       _marker_count(marker) == 0))
        checks.append(("marker naming an off-roster case fails loud",
                       ("[FAIL] tools/cover_roster_gone.py covered-by marker"
                        " names case 't_absent' but the case is not on the"
                        " CASES roster") in out))
        checks.append(("marker naming an idle runner fails loud",
                       "[FAIL] tools/cover_idle.py" in out
                       and "no non-comment leg" in out))
        checks.append(("marker on a faceless tool fails loud",
                       "[FAIL] tools/cover_faceless.py carries a"
                       " selftest-covered-by marker but declares no"
                       " --selftest face" in out))
        checks.append(("covered-by enumeration exits 1 on the bad markers",
                       code == 1))

    bad = [name for name, ok in checks if not ok]
    for name, ok in checks:
        print("[SELFTEST] %s: %s" % (name, "PASS" if ok else "FAIL"))
    print("[SELFTEST-SUMMARY] pass=%d fail=%d"
          % (len(checks) - len(bad), len(bad)))
    return 1 if bad else 0


def prove_face(tools_dir, timeout, roster=None, workers=DEFAULT_WORKERS):
    """The planted-fault probe proof face (--prove): every rostered
    carrier's --selftest must be green AND carry its declared probe
    literals in the output - a planted known-bad input the guard actually
    reported, so the probe layer cannot silently degrade to a clean read.
    Exit contract: 0 every rostered literal proven (a toolchain-gated
    carrier listed SKIPPED-TOOLCHAIN on its honest rc 111 - visible,
    never counted green, never a FAIL); 1 a carrier selftest ran red;
    2 CANNOT-FAIL - a green carrier with an absent probe literal, or a
    roster entry whose file is missing/unreadable.  Deterministic:
    roster iterated sorted, the report in that one order while the
    carriers' faces run concurrently (workers, as the enumeration face);
    zero network; the carriers' own write faces are their selftests'
    temp fixtures."""
    rost = dict(PROBE_ROSTER if roster is None else roster)
    proven, absent, red, skipped_toolchain, cannot = [], [], [], [], []
    statics = {}
    jobs = []
    for name in sorted(rost):
        path = os.path.join(tools_dir, name)
        rel = "tools/" + name
        if not os.path.isfile(path):
            statics[rel] = (
                "[CANNOT-FAIL] %s: rostered carrier file missing" % rel)
            continue
        jobs.append((rel, path))
    results = _run_faces(jobs, timeout, workers)
    for name in sorted(rost):
        literals = rost[name]
        rel = "tools/" + name
        if rel in statics:
            cannot.append(rel)
            print(statics[rel])
            continue
        rc, out = results[rel]
        if rc == SKIP_RC:
            skipped_toolchain.append(rel)
            print("[SKIPPED-TOOLCHAIN] %s rc=111 (honest toolchain skip;%s"
                  " the probe tier did not run and is not counted green)%s"
                  % (rel, " reason:" if out else "",
                     (" %s" % out.splitlines()[0][:EXCERPT_WIDTH])
                     if out else ""))
            continue
        if rc != 0:
            red.append(rel)
            print("[FAIL] %s red: --selftest exited rc=%s" % (rel, rc))
            continue
        missing = [lit for lit in literals if lit not in out]
        if missing:
            absent.append(rel)
            print("[CANNOT-FAIL] %s green but probe literal(s) absent: %s"
                  " - the guard read a clean face where a planted fault"
                  " must report" % (rel, "; ".join(missing)))
            continue
        proven.append(rel)
        print("[PROVEN] %s probe literal(s): %s" % (rel, "; ".join(literals)))
    print("[PROOF-SUMMARY] proven=%d skipped-toolchain=%d red=%d"
          " cannot-fail=%d roster=%d"
          % (len(proven), len(skipped_toolchain), len(red), len(cannot)
             + len(absent), len(rost)))
    if skipped_toolchain:
        print("[SKIPPED-TOOLCHAIN] %d: %s" % (len(skipped_toolchain),
                                              ", ".join(skipped_toolchain)))
    if red:
        print("[FAILURES] %d: %s" % (len(red), ", ".join(red)))
        return 1
    if cannot or absent:
        return PROBE_ABSENT_RC
    return 0


def main(argv=None):
    """Run the enumeration, or the --selftest vector face; return 0/1/2."""
    ap = argparse.ArgumentParser(
        description="tools/ selftest meta enumerator: every tool green on"
                    " --selftest or exempted with a registered basis")
    ap.add_argument("--repo", default=None,
                    help="repository root (default: the parent of tests/)")
    ap.add_argument("--timeout", type=int, default=DEFAULT_TIMEOUT,
                    help="per-attempt subprocess cap in seconds (default %d)"
                         % DEFAULT_TIMEOUT)
    ap.add_argument("--workers", type=int, default=DEFAULT_WORKERS,
                    help="concurrent declared-face faces (default %d; the"
                         " suite's own ROCWASH_SUITE_JOBS pool stays the"
                         " only parallelism)" % DEFAULT_WORKERS)
    ap.add_argument("--selftest", action="store_true",
                    help="run this meta layer's own vector face (retry"
                         " semantics over tempfile slow stubs) instead of"
                         " the enumeration")
    ap.add_argument("--prove", action="store_true",
                    help="run the planted-fault probe proof face: every"
                         " rostered carrier's --selftest must be green and"
                         " carry its declared probe literal (a planted"
                         " known-bad input actually reported); a green"
                         " carrier without its literal answers CANNOT-FAIL"
                         " rc 2; the toolchain-gated carrier is listed"
                         " SKIPPED-TOOLCHAIN on rc 111")
    args = ap.parse_args(argv)
    if args.timeout <= 0:
        ap.error("--timeout must be a positive number of seconds")
    if args.workers <= 0:
        ap.error("--workers must be a positive number of faces")
    if args.selftest:
        return selftest_vectors()
    repo = args.repo or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    tools_dir = os.path.join(repo, "tools")
    if not os.path.isdir(tools_dir):
        print("META-ENUMERATOR-ERROR: no tools/ directory under %s" % repo)
        return 2
    if args.prove:
        return prove_face(tools_dir, args.timeout, workers=args.workers)
    names = tool_universe(tools_dir)
    if not names:
        print("META-ENUMERATOR-ERROR: no tools/*.py found under %s" % tools_dir)
        return 2
    fails = []
    passed = skipped = exempted = failed = covered = 0
    print("[META] universe=%d tools, per-tool cap %ds, workers=%d (failures"
          " are re-listed at the end; the per-tool log below is alphabetical)"
          % (len(names), args.timeout, args.workers))
    # Plan in universe order: a tool without a declared face settles from
    # the file text alone (its verdict line queued verbatim), a tool with
    # a face queues for the pool - unless a valid covered-by registration
    # hands the face to its rostered runner case.  All lines print in one
    # report pass, so the log shape stays the sequential enumerator's
    # byte for byte.
    statics = {}
    jobs = []
    for name in names:
        rel = "tools/" + name
        path = os.path.join(tools_dir, name)
        try:
            text = read_text(path)
        except (OSError, UnicodeDecodeError) as e:
            statics[rel] = ("[FAIL] %s unreadable: %s" % (rel, e), True)
            continue
        has_face = bool(QUOTED_SELFTEST_RE.search(text))
        case = covered_by_case(text)
        basis = exempt_basis(text)
        if case is not None and basis is not None:
            statics[rel] = (
                "[FAIL] %s carries both a selftest-exempt and a"
                " selftest-covered-by registration; one form per tool"
                % rel, True)
            continue
        if case is not None:
            if not has_face:
                statics[rel] = (
                    "[FAIL] %s carries a selftest-covered-by marker but"
                    " declares no --selftest face to cover" % rel, True)
                continue
            reason = validate_covered_by(repo, rel, case)
            if reason is not None:
                statics[rel] = ("[FAIL] %s %s" % (rel, reason), True)
                continue
            statics[rel] = (
                "[COVERED] %s covered-by %s (the rostered case drives this"
                " face; not re-run here)" % (rel, case), False)
            continue
        if not has_face:
            # No declared face: the contract requires a registered
            # exemption.  Judged statically from the file text; the tool
            # is not invoked.
            if basis is not None:
                statics[rel] = ("[EXEMPT] %s basis=%s" % (rel, basis), False)
            else:
                statics[rel] = (
                    "[FAIL] %s missing: no --selftest face declared in"
                    " source and no registered exemption marker" % rel, True)
            continue
        jobs.append((rel, path))
    results = _run_faces(jobs, args.timeout, args.workers)
    for name in names:
        rel = "tools/" + name
        if rel in statics:
            line, red = statics[rel]
            print(line)
            if red:
                failed += 1
                fails.append(rel)
            elif line.startswith("[COVERED]"):
                covered += 1
            else:
                exempted += 1
            continue
        rc, excerpt = results[rel]
        if rc == 0:
            passed += 1
            print("[PASS] %s" % rel)
            continue
        if rc == SKIP_RC:
            skipped += 1
            print("[SKIP] %s rc=111 (the suite's environment-absent code)%s"
                  % (rel, (" reason: %s" % excerpt) if excerpt else ""))
            continue
        failed += 1
        fails.append(rel)
        run_out = excerpt
        if rc is None:
            print("[FAIL] %s timeout: exceeded %ss" % (rel, args.timeout))
        else:
            detail = "red: --selftest exited rc=%s" % rc
            print("[FAIL] %s %s" % (rel, detail))
            # 20261130: the 3-line excerpt cannot carry a failing vector's own
            # detail line (net_diag on hosted Linux hid it past the cap) - the
            # full deciding-run output rides the log for every red tool
            # (keeper, same class as run_tests.sh FAIL-detail block).
            for ln in run_out.splitlines()[:200]:
                print("  %s" % ln)
    print("[SUMMARY] pass=%d skip=%d exempt=%d covered=%d fail=%d total=%d"
          " universe=tools/*.py (leading-'_' names excluded) timeout=%ss"
          % (passed, skipped, exempted, covered, failed, len(names),
             args.timeout))
    if fails:
        print("[FAILURES] %d: %s" % (len(fails), ", ".join(fails)))
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
