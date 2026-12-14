#!/usr/bin/env python3
# -*- coding: ascii -*-
"""Frozen selftest battery for the rwf-wave/1 engine faces (engine/selftest).

Purpose.  The frozen fixture-and-matrix battery of the rwf-wave/1 engine:
    fixtures live under ``engine/selftest/fixtures/`` (a valid mini wave
    spec, one invalid spec per red form, a spool directory carrying two
    mechanical receipt packets), and the run matrices below drive the
    runner face (``rwf_run``) and the validator face (``rwf_spec``)
    against them.  Pure stdlib, no network.

Interface.  Standalone form ``python -I engine/selftest/battery.py``
    (``python3 -I ...`` where the ``python`` name does not resolve); the
    runner flag ``python -I engine/rwf_run.py --selftest`` executes the
    built-in vectors plus this battery; mounted as suite lane
    ``t_rwf_battery`` (tests/run_tests.sh).  No other CLI: argv is not
    parsed, the battery always runs all matrices.

Dependencies.  Python 3 stdlib only; the engine faces loaded by explicit
    file path (``engine/rwf_run.py`` / ``engine/rwf_spec.py``, no
    ``sys.path`` use, so an isolated interpreter is safe on any host);
    the frozen fixtures must be complete on disk (fail-loud guard).

Evidence.  The run matrices below (one battery vector each), the frozen
    fixture table in ``engine/selftest/README.md``, and the version
    ledger ``engine/VERSIONING.md`` (append-only; a battery change
    appends a row).  Runs are side-effect free for the engine tree:
    every vector builds a temp engine tree (only the built-in carrier
    module is copied into it), points ``run_wave`` at it, and inspects
    the temp journal/receipt/spool.  Nothing is written into the real
    engine tree, and the frozen fixture bytes are never rewritten.

Exit-codes.  0 = every vector passes; 1 = at least one vector failed or
    the fixture guard fired (every failing vector prints its got-lines;
    nothing is suppressed).

Matrices (one battery vector each)
----------------------------------
    b01  the mini wave spec is green under the validator face
    b02  the invalid-spec battery: each fixture is red (rc 1) and the red
         line carries the two-form signature naming the expected code and
         dotted field (validator face, in-process, full listing)
    b03  dry-run wave: rc 0, verdict PLAN, no journal row appended, the
         receipt carries the eight section headings, the spool's two
         receipt packets are listed under section 6
    b04  fresh real run: rc 0 GREEN, five well-formed journal rows
         (intake + gate + two seats + receipt), gate stdout/stderr captured
         into two separate spool files, PRM close skipped honestly
         (prm.enabled=false, no face invoked, no feedback row), the two
         receipt packets listed under section 6 with sha256
    b05  resume: the second run replays every prior settlement without
         re-paying it (intake/gate/seats skipped-settled, the gate
         subprocess is not re-run, the carrier is not re-consulted); the
         only fresh settlement is the per-run receipt row
    b06  full settlement on run 3: every step including the receipt now
         replays (zero rows appended), the gate capture bytes never
         change across runs, the journal stays well formed, the settled
         step-id set is stable
    b07  gate rc mismatch fails loud: rc 1 RED with RW-E-GATE-RCMISMATCH,
         the clean stream and the fault stream land in separate files, the
         settled gate row carries the MISMATCH tag
    b08  spec rejected at intake through the runner face: SpecRejected
         carries the validator red lines (fail-loud, the wave cannot start)
    b09  push_gate selftest passes (the single-flight push gate's frozen
         lifecycle / concurrent / ttl / crash vectors, run in-process)
    b10  push_gate_distributed selftest passes (its frozen vectors run
         against a local throwaway bare remote; needs the git binary on
         PATH, zero network)
    b11  zcode_bridge carrier selftest passes (its frozen vectors: load /
         spawn / collect / run_seat / template contract)
    b12  five-plugin smoke: task_ledger / task_intake / ask_transform /
         prm_close / registry each run_selftest() rc0 in-process

    b09-b12 close the runner-only blind spot: until the fullrepair wave
    these selftests ran only by hand, and a face that drifted (a renamed
    parameter, a broken import) stayed invisible to the battery.  Each
    vector loads the face by explicit file path and calls its selftest
    entry point in-process; a face that fails to LOAD is a failed vector
    naming the exception, never a battery crash.

    b13  interpreter seam: every run-wave gate argv head actually runs
         (passthrough heads untouched; the literal "python" head
         substituted by sys.executable exactly when a "python -I" probe
         does not actually run - a PATH-resolvable name can still be a
         broken stub); the adapted temp spec validates green and the
         frozen fixture bytes still carry the pinned head

Interpreter seam (battery 1.2.0)
--------------------------------
    The frozen fixtures pin the gate argv head "python" (the wave specs'
    "cmd" arrays).  A name that merely exists on PATH is not enough: the
    macOS CLT stub and the Windows Store alias both resolve yet exit
    non-zero (rc 72 / rc 49; the suite entry point probes its interpreter
    candidates by actually running them for the same reason).  The
    battery therefore probes the head by execution once (cached) and
    substitutes sys.executable - the engine's own convention
    (rwf_run.py spawns its PRM faces and its built-in selftest gate
    through sys.executable) - exactly when the probe does not run green.
    The substitution applies only to the temp spec copy each vector
    feeds run_wave; on a host where the head actually runs, the vectors
    use the frozen fixture paths exactly as before.  The seam is pinned
    loud by b13; the frozen fixture bytes are never rewritten (a battery
    change appends a row to engine/VERSIONING.md).

Frozen fixtures (fixtures/)
---------------------------
    mini-wave.json                    valid spec: two seats, one gate,
                                      prm.enabled=false
    mini-wave-gate-mismatch.json      valid spec whose gate exits 3 with
                                      expect_rc=0 (run-time red, not a
                                      spec red)
    invalid/ph-e-seat-dup.json        PH-E-SEAT-DUP
    invalid/ph-c9-volatile.json       PH-C9-VOLATILE
    invalid/ph-c7-gate-cmd-notargv.json  PH-C7-GATE-CMD-NOTARGV
    invalid/ph-e-join-enum.json       PH-E-JOIN-ENUM
    invalid/ph-c7-plugin-entry.json   PH-C7-PLUGIN-ENTRY (the referenced
                                      script ``ghost-hook.py`` must NOT
                                      exist next to the fixture; the
                                      battery guards that absence)
    invalid/ph-e-hole-shape.json      PH-E-HOLE-SHAPE
    invalid/ph-c7-root-unknownkey.json   PH-C7-ROOT-UNKNOWNKEY
    invalid/ph-d-ownerfile-ascii.json PH-D-OWNERFILE-ASCII (the owner_file
                                      value uses JSON \\u escapes so the
                                      fixture bytes stay ASCII while the
                                      decoded basename is not)
    spool-selftest-mini-wave/         two *.receipt.json packets in the
                                      strict carrier packet shape
                                      {seat, state, evidence}, state PASS
"""

import importlib.util
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

FACE = "rwf_selftest_battery"
BATTERY_VERSION = "1.2.0"
RC_GREEN = 0
RC_RED = 1

# The frozen fixtures' literal gate argv head, and the seam probe cache:
# None = unprobed; False = the head is absent or does not actually run;
# True = the head ran a "python -I -c" probe green (frozen paths used).
_PY_HEAD = "python"
_PY_HEAD_STATE = None

HERE = os.path.dirname(os.path.abspath(__file__))
ENGINE_DIR = os.path.dirname(HERE)
FIXTURES_DIR = os.path.join(HERE, "fixtures")
MINI_WAVE = os.path.join(FIXTURES_DIR, "mini-wave.json")
GATE_MISMATCH = os.path.join(FIXTURES_DIR, "mini-wave-gate-mismatch.json")
SPOOL_FIXTURE = os.path.join(FIXTURES_DIR, "spool-selftest-mini-wave")
INVALID_DIR = os.path.join(FIXTURES_DIR, "invalid")
GHOST_PLUGIN = os.path.join(INVALID_DIR, "ghost-hook.py")

PLUGINS_DIR = os.path.join(ENGINE_DIR, "plugins")
CARRIERS_DIR = os.path.join(ENGINE_DIR, "carriers")
PUSH_GATE = os.path.join(PLUGINS_DIR, "push_gate.py")
PUSH_GATE_DIST = os.path.join(PLUGINS_DIR, "push_gate_distributed.py")
ZCODE_BRIDGE = os.path.join(CARRIERS_DIR, "zcode_bridge.py")

# The five coordination plugin faces, one smoke entry point each -- the
# b12 aggregate-run vector drives all five in-process (paths derived from
# this script's own location; no machine-pinned absolutes).
SMOKE_FACES = (
    ("task_ledger", os.path.join(PLUGINS_DIR, "task_ledger.py")),
    ("task_intake", os.path.join(PLUGINS_DIR, "task_intake.py")),
    ("ask_transform", os.path.join(PLUGINS_DIR, "ask_transform.py")),
    ("prm_close", os.path.join(PLUGINS_DIR, "prm_close.py")),
    ("registry", os.path.join(PLUGINS_DIR, "registry.py")),
)

# (fixture filename, expected code, expected dotted field) -- the two-form
# signature the battery asserts, one invalid spec per red form.
RED_FORMS = (
    ("ph-e-seat-dup.json", "PH-E-SEAT-DUP", "phases[1].seats[0].name"),
    ("ph-c9-volatile.json", "PH-C9-VOLATILE",
     "phases[0].seats[0].ask_template"),
    ("ph-c7-gate-cmd-notargv.json", "PH-C7-GATE-CMD-NOTARGV",
     "phases[0].gates[0].cmd"),
    ("ph-e-join-enum.json", "PH-E-JOIN-ENUM", "phases[0].join"),
    ("ph-c7-plugin-entry.json", "PH-C7-PLUGIN-ENTRY",
     "plugins.after_route[0]"),
    ("ph-e-hole-shape.json", "PH-E-HOLE-SHAPE", "holes[0].type"),
    ("ph-c7-root-unknownkey.json", "PH-C7-ROOT-UNKNOWNKEY",
     "<root>.wavelength"),
    ("ph-d-ownerfile-ascii.json", "PH-D-OWNERFILE-ASCII",
     "phases[0].seats[0].owner_file"),
)


def _load_module(name, path):
    """Import one module from an explicit file path (no sys.path use).

    The module is registered in sys.modules under ``name`` before exec
    (the importlib-recipes pattern): a face's selftest may look itself up
    in-process -- push_gate_distributed v16 patches its own ``_scan``
    through ``sys.modules[__name__]`` -- and an unregistered load
    KeyErrors there.  A failed exec pops the registration again so a
    later run (a neighbor face being repaired live) re-executes cleanly.
    """
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    try:
        spec.loader.exec_module(module)
    except BaseException:
        sys.modules.pop(name, None)
        raise
    return module


def _report(tag, desc, ok, want, got_lines):
    status = "PASS" if ok else "FAIL"
    print("%s %s %s (want %s)" % (status, tag, desc, want))
    if not ok:
        for line in got_lines:
            print("     got: %s" % line)
    return ok


def _load_faces():
    runner = _load_module("rwf_run", os.path.join(ENGINE_DIR, "rwf_run.py"))
    spec_face = _load_module("rwf_spec",
                             os.path.join(ENGINE_DIR, "rwf_spec.py"))
    return runner, spec_face


def _temp_engine(tmp, runner):
    """A temp engine tree carrying the built-in carrier module only."""
    engine_dir = os.path.join(tmp, "engine")
    carriers = os.path.join(engine_dir, "carriers")
    os.makedirs(carriers, exist_ok=True)
    shutil.copy(os.path.join(ENGINE_DIR, "carriers", "dry_run.py"),
                os.path.join(carriers, "dry_run.py"))
    return engine_dir


def _python_head_runs():
    """True iff the frozen fixtures' literal "python" head actually runs.

    Probes by execution (one subprocess, cached once per battery run):
    the head must exit rc 0 printing its result - the same standard the
    suite entry point applies to its interpreter fallback chain, because
    a PATH-resolvable name can still be a broken stub (the macOS CLT
    stub answers rc 72, the Windows Store alias rc 49).  Any spawn
    failure or timeout counts as not running.  Deterministic per host.
    """
    global _PY_HEAD_STATE
    if _PY_HEAD_STATE is None:
        state = False
        try:
            proc = subprocess.run([_PY_HEAD, "-I", "-c", "print(1)"],
                                  stdout=subprocess.PIPE,
                                  stderr=subprocess.PIPE, timeout=30)
            state = proc.returncode == 0 and proc.stdout.strip() == b"1"
        except (OSError, subprocess.TimeoutExpired):
            state = False
        _PY_HEAD_STATE = state
    return _PY_HEAD_STATE


def _gate_head_adapt(cmd):
    """Resolve the frozen fixtures' literal "python" gate argv head.

    The frozen fixtures pin gate cmd argv heads ("python", "-I", ...);
    the engine's own convention is sys.executable (rwf_run.py spawns its
    PRM faces and its built-in selftest gate through sys.executable).
    A name that merely exists on PATH is not enough - the macOS CLT stub
    and the Windows Store alias both resolve yet exit non-zero (rc 72 /
    rc 49; the suite entry point probes its interpreter candidates by
    actually running them for the same reason) - so the head is
    substituted by sys.executable exactly when a "python -I" probe does
    not actually run.  Deterministic per host (one cached probe; no
    network, no wall clock).  Returns (cmd, adapted).
    """
    if (isinstance(cmd, list) and cmd and cmd[0] == _PY_HEAD
            and not _python_head_runs()):
        return [sys.executable] + list(cmd[1:]), True
    return cmd, False


def _materialize_spec(src, tmp):
    """The temp run-spec copy for one wave (frozen fixture bytes untouched).

    Loads the frozen fixture read-only, resolves every gate argv head
    through _gate_head_adapt, and dumps the spec object into tmp when any
    head was adapted; otherwise the frozen path is returned unchanged so
    a python-present host behaves exactly like battery 1.0.0.  Returns
    (spec_path, adapted_names).
    """
    with open(src, "r", encoding="utf-8") as handle:
        spec = json.load(handle)
    adapted = []
    for phase in spec.get("phases", []):
        for gate in phase.get("gates", []):
            cmd, hit = _gate_head_adapt(gate.get("cmd"))
            if hit:
                gate["cmd"] = cmd
                adapted.append("%s.%s" % (phase.get("name", "?"),
                                          gate.get("name", "?")))
    if not adapted:
        return src, []
    path = os.path.join(tmp, "spec-" + os.path.basename(src))
    with open(path, "w", encoding="utf-8") as handle:
        json.dump(spec, handle, indent=1, sort_keys=True)
        handle.write("\n")
    return path, adapted


def _seed_spool(engine_dir, wave_id):
    """Copy the frozen spool fixture packets into the temp wave spool."""
    target = os.path.join(engine_dir, "spool", wave_id)
    os.makedirs(target, exist_ok=True)
    for name in sorted(os.listdir(SPOOL_FIXTURE)):
        shutil.copy(os.path.join(SPOOL_FIXTURE, name),
                    os.path.join(target, name))
    return target


def _receipt_text(summary):
    with open(summary["receipt_path"], "r", encoding="utf-8") as handle:
        return handle.read()


def _receipt_headings(runner, text):
    return [ln.strip() for ln in text.splitlines()
            if runner.SECTION_RE.match(ln.strip())]


def _section_lines(text, heading):
    """Lines between one receipt heading and the next heading."""
    lines = []
    take = False
    for line in text.splitlines():
        if re.match(r"^## [1-8]\. ", line.strip()):
            take = line.strip() == heading
            continue
        if take and line.strip():
            lines.append(line.strip())
    return lines


def _fixtures_present():
    """Fail-loud guard: the frozen fixture set must be complete on disk."""
    missing = []
    for path in (MINI_WAVE, GATE_MISMATCH, SPOOL_FIXTURE):
        if not os.path.exists(path):
            missing.append(path)
    if not os.path.isdir(SPOOL_FIXTURE):
        missing.append(SPOOL_FIXTURE)
    else:
        packets = [n for n in os.listdir(SPOOL_FIXTURE)
                   if n.endswith(".receipt.json")]
        if len(packets) != 2:
            missing.append("%s (expected exactly 2 *.receipt.json packets, "
                           "found %d)" % (SPOOL_FIXTURE, len(packets)))
    for name, _code, _field in RED_FORMS:
        path = os.path.join(INVALID_DIR, name)
        if not os.path.isfile(path):
            missing.append(path)
    if os.path.exists(GHOST_PLUGIN):
        missing.append("%s must NOT exist (the plugin-entry fixture is a "
                       "negative fixture: its referenced script is absent)"
                       % GHOST_PLUGIN)
    return missing


def _vector_green_spec(spec_face):
    """b01: the mini wave spec is green under the validator face."""
    if not os.path.isfile(MINI_WAVE):
        return _report("b01", "mini wave spec green", False, "rc0",
                       ["fixture missing: %s" % MINI_WAVE])
    rc, reds = spec_face.validate_file(MINI_WAVE)
    return _report("b01", "mini wave spec green", rc == 0 and not reds,
                   "rc0, zero reds", [r.line() for r in reds])


def _vector_red_forms(spec_face):
    """b02: each invalid fixture is red and names its code and field."""
    got = []
    ok = True
    for name, code, field in RED_FORMS:
        path = os.path.join(INVALID_DIR, name)
        rc, reds = spec_face.validate_file(path)
        hit = any(r.code == code and r.field == field for r in reds)
        shaped = any(r.line().startswith("RED %s field=%s :: " % (code, field))
                     for r in reds)
        if not (rc == 1 and hit and shaped):
            ok = False
            got.append("%s: rc=%d %s" % (name, rc,
                                         "; ".join(r.line() for r in reds)
                                         or "no reds"))
    return _report("b02", "invalid-spec battery names code and field "
                   "(%d forms)" % len(RED_FORMS), ok,
                   "rc1 per fixture, two-form signature", got)


def _vector_dry_run(runner):
    """b03: dry-run plans everything, executes and appends nothing."""
    tmp = tempfile.mkdtemp(prefix="rwf_battery_b03_")
    try:
        engine = _temp_engine(tmp, runner)
        _seed_spool(engine, "selftest-mini-wave")
        spec_path, _adapted = _materialize_spec(MINI_WAVE, tmp)
        summary = runner.run_wave(spec_path, engine_dir=engine, dry_run=True)
        journal = os.path.join(engine, "journal", "selftest-mini-wave.jsonl")
        text = _receipt_text(summary)
        headings = _receipt_headings(runner, text)
        section6 = [ln for ln in _section_lines(text, runner.RECEIPT_SECTIONS[5])
                    if ".receipt.json" in ln]
        ok = (summary["rc"] == runner.RC_GREEN
              and summary["verdict"] == "PLAN"
              and not os.path.exists(journal)
              and headings == list(runner.RECEIPT_SECTIONS)
              and summary["counts"]["rows_appended"] == 0
              and len(section6) == 2)
        return _report("b03", "dry-run wave plans (PLAN receipt, zero rows, "
                       "two spool packets listed)", ok,
                       "rc0 PLAN, no journal, 8 sections, packets=2",
                       ["verdict=%s" % summary["verdict"],
                        "journal=%s" % os.path.exists(journal),
                        "headings=%d" % len(headings),
                        "packets=%d" % len(section6)]
                       + summary["reds"])
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def _vector_fresh_run(runner):
    """b04: fresh real run settles green with a well-formed journal."""
    tmp = tempfile.mkdtemp(prefix="rwf_battery_b04_")
    try:
        engine = _temp_engine(tmp, runner)
        _seed_spool(engine, "selftest-mini-wave")
        spec_path, _adapted = _materialize_spec(MINI_WAVE, tmp)
        summary = runner.run_wave(spec_path, engine_dir=engine)
        journal = os.path.join(engine, "journal", "selftest-mini-wave.jsonl")
        rows = runner.journal_read(journal)  # raises Fault on any bad row
        kinds = sorted(r["kind"] for r in rows)
        gate = summary["gates"][0]
        with open(gate["stdout_path"], "rb") as handle:
            out_bytes = handle.read()
        text = _receipt_text(summary)
        section6 = [ln for ln in _section_lines(text, runner.RECEIPT_SECTIONS[5])
                    if ".receipt.json" in ln]
        section7 = _section_lines(text, runner.RECEIPT_SECTIONS[6])
        feedback = os.path.join(engine, "journal",
                                "selftest-mini-wave.feedback.jsonl")
        ok = (summary["rc"] == runner.RC_GREEN
              and summary["verdict"] == "GREEN"
              and len(rows) == 5
              and kinds == ["gate", "intake", "receipt", "seat", "seat"]
              and all(r["ts_kind"] == runner.TS_KIND for r in rows)
              and gate["rc"] == 0 and gate["match"]
              and out_bytes.strip() == b"gate-ok"
              and os.path.isfile(gate["stderr_path"])
              and len(section6) == 2
              and any("skipped honestly: spec.prm.enabled=false" in ln
                      for ln in section7)
              and not os.path.exists(feedback))
        return _report("b04", "fresh run settles green (5 well-formed rows, "
                       "streams separate, PRM skipped honestly, two "
                       "packets listed)", ok,
                       "rc0 GREEN, rows=5, packets=2, no feedback file",
                       ["rc=%d verdict=%s rows=%d kinds=%s"
                        % (summary["rc"], summary["verdict"], len(rows),
                           ",".join(kinds)),
                        "packets=%d" % len(section6),
                        "feedback=%s" % os.path.exists(feedback)]
                       + summary["reds"])
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def _vector_resume(runner):
    """b05: the second run replays prior settlements, re-paying nothing."""
    tmp = tempfile.mkdtemp(prefix="rwf_battery_b05_")
    try:
        engine = _temp_engine(tmp, runner)
        _seed_spool(engine, "selftest-mini-wave")
        spec_path, _adapted = _materialize_spec(MINI_WAVE, tmp)
        first = runner.run_wave(spec_path, engine_dir=engine)
        journal = os.path.join(engine, "journal", "selftest-mini-wave.jsonl")
        first_gate_ref = [r for r in runner.journal_read(journal)
                          if r["kind"] == "gate"][-1]["result_ref"]
        spool_files = sorted(os.listdir(os.path.join(engine, "spool",
                                                     "selftest-mini-wave")))
        gate_capture = first["gates"][0]["stdout_path"]
        with open(gate_capture, "rb") as handle:
            before_bytes = handle.read()
        second = runner.run_wave(spec_path, engine_dir=engine,
                                 journal_path=journal)
        rows = runner.journal_read(journal)
        gate = second["gates"][0]
        seats_honest = sum(1 for s in second["seats"]
                           if s["disposition"].lower() == "skipped-honest")
        spool_after = sorted(os.listdir(os.path.join(engine, "spool",
                                                     "selftest-mini-wave")))
        ok = (second["rc"] == runner.RC_GREEN
              and second["counts"]["skipped_settled"] == 4
              and second["counts"]["fresh_steps"] == 1
              and second["counts"]["rows_appended"] == 1
              and len(rows) == 6
              and gate["stdout_path"] is None
              and gate["match"] is True
              and gate.get("settled_ref") == first_gate_ref
              and seats_honest == 2
              and spool_after == spool_files
              and before_bytes.strip() == b"gate-ok")
        return _report("b05", "resume replays every prior settlement "
                       "(gate not re-paid, seats not re-consulted); only "
                       "the per-run receipt settles fresh", ok,
                       "4 skipped, 1 fresh (receipt), rows 5->6",
                       ["skipped=%d fresh=%d appended=%d rows=%d"
                        % (second["counts"]["skipped_settled"],
                           second["counts"]["fresh_steps"],
                           second["counts"]["rows_appended"], len(rows)),
                        "gate_replayed=%s" % (gate["stdout_path"] is None),
                        "seats_honest=%d" % seats_honest]
                       + second["reds"])
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def _vector_resume_stable(runner):
    """b06: run 3 settles the whole volume; gate captures never change."""
    tmp = tempfile.mkdtemp(prefix="rwf_battery_b06_")
    try:
        engine = _temp_engine(tmp, runner)
        _seed_spool(engine, "selftest-mini-wave")
        spec_path, _adapted = _materialize_spec(MINI_WAVE, tmp)
        summary = runner.run_wave(spec_path, engine_dir=engine)
        journal = os.path.join(engine, "journal", "selftest-mini-wave.jsonl")
        capture = summary["gates"][0]["stdout_path"]
        with open(capture, "rb") as handle:
            capture_bytes_run1 = handle.read()
        step_ids_run1 = set(r["step_id"] for r in runner.journal_read(journal))
        runner.run_wave(spec_path, engine_dir=engine, journal_path=journal)
        with open(capture, "rb") as handle:
            capture_bytes_run2 = handle.read()
        third = runner.run_wave(spec_path, engine_dir=engine,
                                journal_path=journal)
        rows = runner.journal_read(journal)
        step_ids_run3 = set(r["step_id"] for r in rows)
        with open(capture, "rb") as handle:
            capture_bytes_run3 = handle.read()
        # run 3 is the full-settlement point: the receipt bytes of run 3
        # equal the settled receipt row of run 2 (the settled row count is
        # a per-step-id map and a receipt never lists its own skip), so
        # nothing at all is appended from here on.
        ok = (capture_bytes_run1 == capture_bytes_run2 == capture_bytes_run3
              and capture_bytes_run1.strip() == b"gate-ok"
              and step_ids_run1 == step_ids_run3
              and len(step_ids_run1) == 5
              and len(rows) == 6
              and third["counts"]["skipped_settled"] == 5
              and third["counts"]["fresh_steps"] == 0
              and third["counts"]["rows_appended"] == 0
              and third["rc"] == runner.RC_GREEN)
        return _report("b06", "full settlement on run 3 (gate capture bytes "
                       "never change, journal well formed, zero rows "
                       "appended, step-id set stable)", ok,
                       "bytes constant, 5 step ids, rows stay 6, run 3 "
                       "appends nothing",
                       ["bytes_equal=%s"
                        % (capture_bytes_run1 == capture_bytes_run2
                           == capture_bytes_run3),
                        "step_ids=%d rows=%d" % (len(step_ids_run3),
                                                 len(rows)),
                        "third_skipped=%d third_fresh=%d appended=%d"
                        % (third["counts"]["skipped_settled"],
                           third["counts"]["fresh_steps"],
                           third["counts"]["rows_appended"])])
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def _vector_gate_mismatch(runner):
    """b07: a gate rc mismatch fails loud with both streams isolated."""
    tmp = tempfile.mkdtemp(prefix="rwf_battery_b07_")
    try:
        engine = _temp_engine(tmp, runner)
        spec_path, _adapted = _materialize_spec(GATE_MISMATCH, tmp)
        summary = runner.run_wave(spec_path, engine_dir=engine)
        gate = summary["gates"][0]
        with open(gate["stdout_path"], "rb") as handle:
            out_bytes = handle.read()
        with open(gate["stderr_path"], "rb") as handle:
            err_bytes = handle.read()
        journal = os.path.join(engine, "journal", "selftest-gate-mismatch.jsonl")
        gate_rows = [r for r in runner.journal_read(journal)
                     if r["kind"] == "gate"]
        ok = (summary["rc"] == runner.RC_RED
              and summary["verdict"] == "RED"
              and any(r.startswith("RED RW-E-GATE-RCMISMATCH")
                      for r in summary["reds"])
              and out_bytes == b"fine"
              and b"the real fault" in err_bytes
              and gate_rows and "MISMATCH" in gate_rows[-1]["result_ref"])
        return _report("b07", "gate rc mismatch fails loud (named red, "
                       "streams in separate files, MISMATCH tag settled)",
                       ok, "rc1 RED RW-E-GATE-RCMISMATCH, stdout clean, "
                           "stderr holds the fault",
                       summary["reds"] or ["no reds"])
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def _vector_intake_loud(runner):
    """b08: a red spec is rejected at intake through the runner face."""
    tmp = tempfile.mkdtemp(prefix="rwf_battery_b08_")
    try:
        engine = _temp_engine(tmp, runner)
        spec_path = os.path.join(INVALID_DIR, "ph-e-seat-dup.json")
        rejected = False
        reds = []
        try:
            runner.run_wave(spec_path, engine_dir=engine)
        except runner.SpecRejected as exc:
            rejected = True
            reds = [r.line() for r in exc.reds]
        ok = (rejected
              and any(ln.startswith("RED PH-E-SEAT-DUP field=") for ln in reds))
        return _report("b08", "spec rejected at intake fails loud through "
                       "the runner face", ok,
                       "SpecRejected carrying the validator red lines",
                       reds[:3] or ["no rejection"])
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def _vector_interpreter_seam(runner, spec_face):
    """b09: the interpreter seam resolves every gate head; frozen bytes stay."""
    tmp = tempfile.mkdtemp(prefix="rwf_battery_b09_")
    try:
        with open(MINI_WAVE, "r", encoding="utf-8") as handle:
            frozen_text = handle.read()
        py_runs = _python_head_runs()
        pass_cmd, pass_hit = _gate_head_adapt(["python3", "-I", "-c", "1"])
        head_cmd, head_hit = _gate_head_adapt(["python", "-I", "-c", "1"])
        spec_path, adapted = _materialize_spec(MINI_WAVE, tmp)
        with open(spec_path, "r", encoding="utf-8") as handle:
            spec = json.load(handle)
        gate_head = spec["phases"][0]["gates"][0]["cmd"][0]
        rc, reds = spec_face.validate_file(spec_path)
        ok = (pass_hit is False
              and pass_cmd == ["python3", "-I", "-c", "1"]
              and head_hit == (not py_runs)
              and (head_cmd[0] == sys.executable if head_hit
                   else head_cmd[0] == _PY_HEAD and py_runs)
              and (spec_path == MINI_WAVE and adapted == []
                   and gate_head == _PY_HEAD
                   if py_runs else
                   adapted == ["Check.stdlib-probe"]
                   and os.path.dirname(os.path.abspath(spec_path))
                   == os.path.abspath(tmp)
                   and gate_head == sys.executable)
              and rc == 0 and not reds
              and '"python"' in frozen_text)
        return _report("b09", "interpreter seam (%s)" % (
                           "python head runs; frozen paths used"
                           if py_runs else
                           "python head absent or not actually running "
                           "-> sys.executable substituted on the temp spec "
                           "only"),
                       ok,
                       "passthrough untouched, the literal head actually "
                       "runs or is substituted by sys.executable, the "
                       "adapted spec validates green, frozen bytes pin "
                       "the python head",
                       ["py_runs=%s head_hit=%s adapted=%s"
                        % (py_runs, head_hit, adapted),
                        "spec_path=%s validate=rc%d reds=%d"
                        % (spec_path, rc, len(reds))]
                       + [r.line() for r in reds])
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def _run_face_selftest(name, path, entry):
    """Load one face by explicit path and run its selftest entry point.

    Returns (ok, got_lines).  A face that fails to load, carries no entry
    point, or whose selftest exits non-zero is a FAIL with the fact named:
    a broken neighbor face is a red vector, never a battery crash and
    never a silently skipped vector (SystemExit counted too -- a face that
    sys.exits at import or inside its selftest is the same red).
    """
    if not os.path.isfile(path):
        return False, ["face missing: %s" % path]
    try:
        module = _load_module("rwf_battery_face_%s" % name, path)
    except (Exception, SystemExit) as exc:
        return False, ["%s failed to load: %s: %s"
                       % (os.path.basename(path), type(exc).__name__, exc)]
    runner = getattr(module, entry, None)
    if runner is None:
        return False, ["%s carries no %s()" % (os.path.basename(path), entry)]
    try:
        rc = runner()
    except (Exception, SystemExit) as exc:
        return False, ["%s %s() raised %s: %s"
                       % (os.path.basename(path), entry,
                          type(exc).__name__, exc)]
    return rc == 0, ["rc=%r" % (rc,)]


def _vector_push_gate():
    """b09: the single-flight push gate selftest passes."""
    ok, got = _run_face_selftest("push_gate", PUSH_GATE, "selftest")
    return _report("b09", "push_gate selftest (lifecycle / concurrent / "
                   "ttl / crash vectors, in-process)", ok, "rc0", got)


def _vector_push_gate_distributed():
    """b10: the distributed push gate selftest passes (local bare remote)."""
    ok, got = _run_face_selftest("push_gate_distributed", PUSH_GATE_DIST,
                                 "selftest")
    return _report("b10", "push_gate_distributed selftest (frozen vectors "
                   "against a local throwaway bare remote; git on PATH)",
                   ok, "rc0", got)


def _vector_zcode_bridge():
    """b11: the zcode_bridge carrier selftest passes."""
    ok, got = _run_face_selftest("zcode_bridge", ZCODE_BRIDGE, "run_selftest")
    return _report("b11", "zcode_bridge carrier selftest (load / spawn / "
                   "collect / run_seat / template vectors)", ok, "rc0", got)


def _vector_plugin_smoke():
    """b12: the five coordination plugins' selftests all pass."""
    got = []
    ok = True
    for name, path in SMOKE_FACES:
        face_ok, face_got = _run_face_selftest(name, path, "run_selftest")
        ok = ok and face_ok
        got.append("%s: %s" % (name, "; ".join(face_got)))
    return _report("b12", "five-plugin smoke (task_ledger / task_intake / "
                   "ask_transform / prm_close / registry run_selftest)",
                   ok, "rc0 per face", got)




def run_battery():
    """Run the frozen battery; rc0 iff every vector passes."""
    missing = _fixtures_present()
    if missing:
        print("FAIL battery-fixture-guard frozen fixture set incomplete")
        for path in missing:
            print("     got: missing/invalid: %s" % path)
        return RC_RED
    results = []
    try:
        runner, spec_face = _load_faces()
    except (Exception, SystemExit) as exc:
        runner = spec_face = None
        load_got = ["%s: %s" % (type(exc).__name__, exc)]
        print("FAIL battery-face-load rwf_run/rwf_spec failed to load")
        for line in load_got:
            print("     got: %s" % line)
    if runner is not None:
        results.extend([
            _vector_green_spec(spec_face),
            _vector_red_forms(spec_face),
            _vector_dry_run(runner),
            _vector_fresh_run(runner),
            _vector_resume(runner),
            _vector_resume_stable(runner),
            _vector_gate_mismatch(runner),
            _vector_intake_loud(runner),
            _vector_interpreter_seam(runner, spec_face),
        ])
    else:
        # The runner faces are neighbor-owned and may be mid-repair; the
        # eight runner vectors AND the b13 interpreter seam fail loud by
        # tag (nothing suppressed, no crash) while b09-b12 stay evaluable
        # -- they do not need rwf_run.
        for tag in list(range(1, 9)) + [13]:
            results.append(_report(
                "b%02d" % tag, "runner/validator face load guard", False,
                "rwf_run/rwf_spec failed to load - the vector cannot run",
                load_got))
    results.extend([
        _vector_push_gate(),
        _vector_push_gate_distributed(),
        _vector_zcode_bridge(),
        _vector_plugin_smoke(),
    ])
    total = len(results)
    passed = sum(1 for ok in results if ok)
    print("BATTERY %d/%d vectors pass (battery %s/%s)"
          % (passed, total, FACE, BATTERY_VERSION))
    return RC_GREEN if passed == total else RC_RED


def main():
    return run_battery()


if __name__ == "__main__":
    sys.exit(main())
