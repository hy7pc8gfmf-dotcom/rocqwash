#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""test_net_diag_regression.py - independent zero-network regression face for
tools/net_diag.py (tests/; the N-1 increment, December 22, 2026).

Purpose.  Give the net_diag face its own suite residency, independent of the
  tool's embedded --selftest (V1-V9) and of the three indirect vectors inside
  tests/t_mcp_face.py: the offline prescribe contract, the zero-budget
  diagnose shape, the schema-token constants, the verdict-family closure, the
  repin confirm refusals, and the syntax-level zero-subprocess contract of
  the offline tree.  The suite previously had zero direct net_diag contact
  (0 grep hits in run_tests.sh at the recon baseline), so a behavioral
  regression in any of these contracts was reachable only by hand.

Interface.  python3 tests/test_net_diag_regression.py; no flags or arguments;
  called from tests/run_tests.sh as lanes t_net_diag_selftest (the tool's own
  V1-V9) and t_net_diag_regression (this file, W1-W6).

Dependencies.  Python 3 standard library only (ast, json, os, re, shutil,
  subprocess, sys, tempfile); spawns tools/net_diag.py through its real CLI
  via [sys.executable, "-B"] with a fully scrubbed environment (every
  ROCQWASH_NET_DIAG* / ROCWASH_NET_* / ROCWASH_HOSTS_PATH / ROCWASH_GIT_CONFIG
  / ROCWASH_NET_LOG / GIT_CONFIG_GLOBAL / GIT_CONFIG_SYSTEM variable removed
  before each spawn, per-vector overrides re-applied); no sys.path surgery -
  the W3/W6 source census reads the tool's bytes by explicit path and parses
  them with ast, it never imports the module.

Evidence.  Six vector groups W1-W6 (the rec3-u3bn1 SPEC-B design):
  W1 the prescribe sweep: all seven symptom families rc 0, one JSON line each
     carrying schema rocqwash-net-diag-prescription/1 and the seven-field set
     {at, note, pool_state, schema, self_heal, steps, symptom}, self_heal true
     only for dead-pin, empty steps only for healthy; unknown family,
     missing --symptom, and a bad --pool-state all rc 2; the U2-23 coupling
     (deep-window --pool-state hot appends exactly one contradiction step
     over the cold run and flips the note).
  W2 the zero-budget diagnose shape: ROCWASH_NET_DIAG_BUDGET=0.001 with
     GIT_CONFIG_GLOBAL/GIT_CONFIG_SYSTEM pinned at temporary empty files ->
     rc 0, exactly one stdout line, schema rocqwash-net-diag-diagnosis/1,
     the eleven-field report set, the four budget sub-fields, verdict
     deep-window, degraded true with nonempty reasons, git and api lanes
     budget-skipped with unprobed candidate rows, the browser lane
     unmeasured, pool_state unmeasured, and the raw '"budget_s": 0.001'
     echo checked at the string level (no float arithmetic in this file).
  W3 the schema-token census: the four module constants SCHEMA_DIAG /
     SCHEMA_PRESCRIBPTION / SCHEMA_POOL / SCHEMA_REPIN read AST-level and
     pinned to their exact token values (a stability guard against silent
     schema drift; the constants are the machine contract - prose mentions
     in the docstring are free, so the census pins the constants, not a raw
     occurrence count).
  W4 the verdict-family closure: the diagnose report's verdict_families
     equals the frozen five-family tuple in order and the verdict is a
     member; the seven swept prescribe families close over the five verdict
     families plus mirror-lag and waf-offnet with no leftover.
  W5 the repin refusal shapes: CONFIRM-MISSING rc 1, CONFIRM-MISMATCH rc 1,
     a non-IP literal rc 2, with ROCWASH_HOSTS_PATH / ROCWASH_GIT_CONFIG /
     ROCWASH_NET_LOG pinned at not-yet-existing temporary paths and the
     vector asserting none of the three paths was ever created (the refusals
     happen before any write).
  W6 the prescribe purity pin (structural): ast-parsing tools/net_diag.py,
     mode_prescribe and build_prescription contain no call rooted at _run or
     subprocess and no os.system / os.popen call - the zero-subprocess
     contract of the offline tree pinned at the syntax level (both functions
     must exist; a rename answers red, never a vacuous pass).
  Every spawn is bounded by a 60s timeout; every byte written lands under one
  TemporaryDirectory removed on exit; nothing reaches the wire by
  construction (the zero-budget lane slices sit below the tool's 0.5s spawn
  floor, prescribe is the offline tree, and the repin refusals exit before
  any write face).

Exit-codes.  0 = all six groups green; 1 = any check failing, each failure
  listed loudly with its group name, never silenced.
"""
import ast
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TOOL = os.path.join(REPO, "tools", "net_diag.py")
SOURCE_PATH = TOOL

SCHEMA_DIAG = "rocqwash-net-diag-diagnosis/1"
SCHEMA_PRESCRIBPTION = "rocqwash-net-diag-prescription/1"
SCHEMA_POOL = "rocqwash-net-diag-pool/1"
SCHEMA_REPIN = "rocqwash-net-diag-repin/1"
EXPECTED_CONSTANTS = (
    ("SCHEMA_DIAG", SCHEMA_DIAG),
    ("SCHEMA_PRESCRIBPTION", SCHEMA_PRESCRIBPTION),
    ("SCHEMA_POOL", SCHEMA_POOL),
    ("SCHEMA_REPIN", SCHEMA_REPIN),
)

VERDICT_FAMILIES = ("healthy", "dead-pin", "bridge-hijacked",
                    "probe-masked", "deep-window")
EXTRA_SYMPTOM_FAMILIES = ("mirror-lag", "waf-offnet")
SYMPTOM_FAMILIES = VERDICT_FAMILIES + EXTRA_SYMPTOM_FAMILIES

PRESCRIPTION_FIELDS = ("at", "note", "pool_state", "schema", "self_heal",
                       "steps", "symptom")
DIAGNOSIS_FIELDS = ("at", "budget", "degraded", "degraded_reasons", "host",
                    "lanes", "pool_state", "prescription", "schema", "verdict",
                    "verdict_families")
BUDGET_FIELDS = ("budget_s", "elapsed_s", "lane_s", "source")
LANE_NAMES = ("git", "api", "browser")

STAMP_RE = re.compile(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z$")

SCRUB_KEYS = (
    "ROCWASH_NET_DIAG_BUDGET",
    "ROCWASH_NET_DIAG_LANE_GIT_S",
    "ROCWASH_NET_DIAG_LANE_API_S",
    "ROCWASH_NET_DIAG_LANE_BROWSER_S",
    "ROCWASH_NET_POOL",
    "ROCWASH_HOSTS_PATH",
    "ROCWASH_GIT_CONFIG",
    "ROCWASH_NET_LOG",
    "GIT_CONFIG_GLOBAL",
    "GIT_CONFIG_SYSTEM",
)

# The hermetic candidate pool for W2: two documentation-reserved TEST-NET-3
# addresses, pinned so the unprobed-row count cannot follow a host's
# ROCWASH_NET_POOL; never probed (every lane slice sits below the spawn
# floor), so the reservation never matters beyond the row count.
HERMETIC_POOL = "203.0.113.10,203.0.113.11"
SPAWN_TIMEOUT_S = 60


def base_env():
    """The scrubbed child environment: every knob this face controls is
    removed first, then per-vector overrides re-apply their pins."""
    env = dict(os.environ)
    for key in SCRUB_KEYS:
        env.pop(key, None)
    return env


def run_tool(args, env):
    """One CLI spawn of the tool (stdout and stderr kept separate; bounded;
    zero network by the vector design)."""
    proc = subprocess.run([sys.executable, "-B", TOOL] + args,
                          stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                          env=env, timeout=SPAWN_TIMEOUT_S)
    out = proc.stdout.decode("utf-8", errors="replace")
    err = proc.stderr.decode("utf-8", errors="replace")
    return proc.returncode, out, err


def one_json_line(out):
    """The one-typed-line law: the payload is exactly one nonempty stdout
    line that parses to a dict."""
    lines = [ln for ln in out.strip().splitlines() if ln.strip()]
    if len(lines) != 1:
        return None, "stdout carries %d nonempty lines, expected exactly 1" \
            % len(lines)
    try:
        body = json.loads(lines[0])
    except ValueError as exc:
        return None, "the single stdout line does not parse as JSON: %s" % exc
    if not isinstance(body, dict):
        return None, "the single stdout line is not a JSON object"
    return body, ""


def w1_prescribe_sweep(state, fails):
    """W1: the offline prescribe contract - seven families, negative shapes,
    and the U2-23 pool-state coupling."""
    check_n = 0
    for family in SYMPTOM_FAMILIES:
        rc, out, _ = run_tool(["--action", "prescribe", "--symptom", family],
                              base_env())
        check_n += 1
        if rc != 0:
            fails.append("W1 prescribe %s must exit 0 (got rc=%d)"
                         % (family, rc))
            continue
        body, detail = one_json_line(out)
        check_n += 6
        if body is None:
            fails.append("W1 prescribe %s: %s" % (family, detail))
            continue
        if tuple(sorted(body)) != tuple(sorted(PRESCRIPTION_FIELDS)):
            fails.append("W1 prescribe %s field set drifted: got %s"
                         % (family, sorted(body)))
        if body.get("schema") != SCHEMA_PRESCRIBPTION:
            fails.append("W1 prescribe %s schema token drifted: %r"
                         % (family, body.get("schema")))
        if not isinstance(body.get("at"), str) or not STAMP_RE.match(
                body.get("at", "")):
            fails.append("W1 prescribe %s 'at' is not a UTC stamp: %r"
                         % (family, body.get("at")))
        if body.get("pool_state") is not None:
            fails.append("W1 prescribe %s pool_state must echo null when the "
                         "flag is absent (got %r)" % (family,
                                                      body.get("pool_state")))
        if body.get("self_heal") is not (family == "dead-pin"):
            fails.append("W1 prescribe %s self_heal drifted: %r (only "
                         "dead-pin self-heals)" % (family,
                                                   body.get("self_heal")))
        steps = body.get("steps")
        if not isinstance(steps, list) or \
                any(not isinstance(step, str) or not step
                    for step in steps):
            fails.append("W1 prescribe %s steps must be a list of nonempty "
                         "strings (got %r)" % (family, steps))
        elif (steps == []) is not (family == "healthy"):
            fails.append("W1 prescribe %s: empty steps must be the healthy "
                         "family alone (got %d steps)" % (family,
                                                          len(steps)))
    # negative shapes
    rc, _, err = run_tool(["--action", "prescribe", "--symptom",
                           "no-such-family"], base_env())
    check_n += 1
    if rc != 2 or "USAGE" not in err:
        fails.append("W1 unknown family must exit 2 with a USAGE note "
                     "(got rc=%d)" % rc)
    rc, _, err = run_tool(["--action", "prescribe"], base_env())
    check_n += 1
    if rc != 2 or "USAGE" not in err:
        fails.append("W1 missing --symptom must exit 2 with a USAGE note "
                     "(got rc=%d)" % rc)
    rc, _, err = run_tool(["--action", "prescribe", "--symptom", "deep-window",
                           "--pool-state", "warm"], base_env())
    check_n += 2
    if rc != 2:
        fails.append("W1 a bad --pool-state value must exit 2 (argparse "
                     "choices; got rc=%d)" % rc)
    elif "--pool-state" not in err:
        fails.append("W1 the bad --pool-state refusal must name the flag")
    # U2-23 coupling: hot appends exactly one contradiction step over cold
    rc_cold, out_cold, _ = run_tool(
        ["--action", "prescribe", "--symptom", "deep-window",
         "--pool-state", "cold"], base_env())
    rc_hot, out_hot, _ = run_tool(
        ["--action", "prescribe", "--symptom", "deep-window",
         "--pool-state", "hot"], base_env())
    check_n += 6
    if rc_cold != 0 or rc_hot != 0:
        fails.append("W1 the pool-state coupling runs must both exit 0 "
                     "(cold rc=%d, hot rc=%d)" % (rc_cold, rc_hot))
    else:
        cold, detail = one_json_line(out_cold)
        hot, detail2 = one_json_line(out_hot)
        if cold is None or hot is None:
            fails.append("W1 coupling payloads: %s / %s" % (detail, detail2))
        else:
            if cold.get("pool_state") != "cold" or \
                    hot.get("pool_state") != "hot":
                fails.append("W1 coupling pool_state echo drifted: "
                             "cold=%r hot=%r" % (cold.get("pool_state"),
                                                 hot.get("pool_state")))
            cold_steps = cold.get("steps") or []
            hot_steps = hot.get("steps") or []
            if len(hot_steps) != len(cold_steps) + 1 or \
                    not any("contradiction" in step for step in hot_steps):
                fails.append("W1 a hot pool must append exactly one "
                             "contradiction step over the cold run "
                             "(cold=%d steps, hot=%d steps)"
                             % (len(cold_steps), len(hot_steps)))
            if hot.get("note") == cold.get("note") or \
                    "contradicted" not in str(hot.get("note")):
                fails.append("W1 the hot coupling must flip the note to the "
                             "contradicted reading (got %r)"
                             % hot.get("note"))
    state["prescribe_ok"] = not fails
    return check_n


def w2_zero_budget_diagnose(state, tmpdir, fails):
    """W2: the zero-budget diagnose shape - honestly zero-wire, one typed
    line, the full report field contract.  Portable pins only: the browser
    lane is the Windows face, so off-Windows it answers the standing
    platform-unavailable shape instead of the budget-skipped shape (the
    same hosted-Linux divergence class the tool's own V8 hardening
    records); the pinned invariant is that no lane measured anything."""
    check_n = 0
    empty_global = os.path.join(tmpdir, "empty-global.cfg")
    empty_system = os.path.join(tmpdir, "empty-system.cfg")
    for path in (empty_global, empty_system):
        with open(path, "w", encoding="utf-8", newline="\n") as fh:
            fh.write("")
    env = base_env()
    env["ROCWASH_NET_DIAG_BUDGET"] = "0.001"
    env["GIT_CONFIG_GLOBAL"] = empty_global
    env["GIT_CONFIG_SYSTEM"] = empty_system
    env["ROCWASH_NET_POOL"] = HERMETIC_POOL
    rc, out, err = run_tool(["--action", "diagnose", "--host", "github.com"],
                            env)
    check_n += 1
    if rc != 0:
        fails.append("W2 zero-budget diagnose must exit 0 (the mode "
                     "completed; got rc=%d, stderr=%r)" % (rc, err[:200]))
        return check_n
    body, detail = one_json_line(out)
    check_n += 9
    if body is None:
        fails.append("W2 payload: %s" % detail)
        return check_n
    if tuple(sorted(body)) != tuple(sorted(DIAGNOSIS_FIELDS)):
        fails.append("W2 diagnosis field set drifted: got %s"
                     % sorted(body))
    if body.get("schema") != SCHEMA_DIAG:
        fails.append("W2 schema token drifted: %r" % body.get("schema"))
    if body.get("verdict") != "deep-window":
        fails.append("W2 zero-budget verdict must be deep-window (got %r)"
                     % body.get("verdict"))
    if body.get("degraded") is not True or \
            not body.get("degraded_reasons"):
        fails.append("W2 degraded must be true with nonempty reasons "
                     "(got degraded=%r, reasons=%r)"
                     % (body.get("degraded"), body.get("degraded_reasons")))
    budget = body.get("budget")
    if not isinstance(budget, dict) or \
            tuple(sorted(budget)) != tuple(sorted(BUDGET_FIELDS)):
        fails.append("W2 budget sub-field set drifted: got %r" % budget)
    elif '"budget_s": 0.001' not in out:
        fails.append("W2 the budget_s echo must round-trip 0.001 exactly "
                     "(raw line lacks '\"budget_s\": 0.001')")
    lanes = body.get("lanes")
    if not isinstance(lanes, dict) or \
            tuple(sorted(lanes)) != tuple(sorted(LANE_NAMES)):
        fails.append("W2 lanes must carry exactly git/api/browser (got %r)"
                     % sorted(lanes) if isinstance(lanes, dict) else lanes)
    else:
        git_lane = lanes["git"]
        api_lane = lanes["api"]
        browser_lane = lanes["browser"]
        for name, lane in (("git", git_lane), ("api", api_lane)):
            if not lane.get("budget_skipped"):
                fails.append("W2 the %s lane must be budget-skipped under a "
                             "0.001s budget (got %r)" % (name, lane))
        if git_lane.get("transport") != "unavailable" or \
                api_lane.get("transport", "unavailable") not in \
                ("unavailable", None):
            fails.append("W2 no lane may measure anything under the zero "
                         "budget (git=%r api=%r)"
                         % (git_lane.get("transport"),
                            api_lane.get("transport")))
        if browser_lane.get("transport") != "unavailable" or \
                browser_lane.get("budget_skipped") is None and \
                sys.platform != "win32" and "non-windows" not in \
                str(browser_lane.get("evidence")):
            fails.append("W2 the browser lane must be unmeasured "
                         "(budget-skipped on Windows, platform-unavailable "
                         "elsewhere; got %r)" % browser_lane)
        unprobed = api_lane.get("unprobed")
        if not isinstance(unprobed, list) or len(unprobed) != 2 or \
                any(row.get("ip") not in ("203.0.113.10", "203.0.113.11")
                    for row in unprobed if isinstance(row, dict)):
            fails.append("W2 the api lane must carry the two hermetic "
                         "candidates as unprobed rows (got %r)" % (unprobed,))
        if api_lane.get("hot") or api_lane.get("cold"):
            fails.append("W2 unprobed candidates are never counted hot or "
                         "cold (hot=%r cold=%r)" % (api_lane.get("hot"),
                                                    api_lane.get("cold")))
    pool_state = body.get("pool_state")
    if not isinstance(pool_state, dict) or \
            pool_state.get("state") != "unmeasured" or \
            pool_state.get("hot") != 0 or pool_state.get("cold") != 0 or \
            pool_state.get("unprobed") != 2:
        fails.append("W2 pool_state must read unmeasured 0/0/2 under the "
                     "zero budget (got %r)" % (pool_state,))
    prescription = body.get("prescription")
    if not isinstance(prescription, dict) or \
            prescription.get("self_heal") is not False or \
            not any("wait" in step
                    for step in prescription.get("steps") or []
                    if isinstance(step, str)):
        fails.append("W2 the embedded prescription must be the deep-window "
                     "non-self-healing tree that waits (got %r)"
                     % (prescription,))
    state["diagnosis"] = body
    return check_n


def w3_schema_census(fails):
    """W3: the four schema-token constants, read AST-level from the tool's
    bytes and pinned to their exact values (vacuity-guarded: a renamed or
    retyped constant answers red)."""
    check_n = 0
    with open(SOURCE_PATH, "r", encoding="utf-8") as fh:
        source = fh.read()
    try:
        tree = ast.parse(source, filename=SOURCE_PATH)
    except SyntaxError as exc:
        fails.append("W3 tools/net_diag.py does not parse: %s" % exc)
        return 1
    found = {}
    for node in tree.body:
        if not isinstance(node, ast.Assign):
            continue
        for target in node.targets:
            if isinstance(target, ast.Name) and \
                    isinstance(node.value, ast.Constant) and \
                    isinstance(node.value.value, str) and \
                    target.id.startswith("SCHEMA_"):
                found[target.id] = node.value.value
    for const_name, token in EXPECTED_CONSTANTS:
        check_n += 1
        if const_name not in found:
            fails.append("W3 the module constant %s is missing (the schema "
                         "contract must stay a named constant)" % const_name)
        elif found[const_name] != token:
            fails.append("W3 %s drifted: %r (expected %r)"
                         % (const_name, found[const_name], token))
    check_n += 1
    if len(set(found.values())) != len(found):
        fails.append("W3 the schema tokens must be pairwise distinct "
                     "(got %r)" % sorted(found.values()))
    return check_n


def w4_family_closure(state, fails):
    """W4: the verdict-family closure - the frozen five-family tuple in
    order, the verdict a member, and the seven prescribe families closed
    with no leftover."""
    check_n = 0
    body = state.get("diagnosis")
    check_n += 2
    if body is None:
        fails.append("W4 has no W2 diagnosis payload to judge (W2 must run "
                     "and pass first)")
        return check_n
    if tuple(body.get("verdict_families") or ()) != VERDICT_FAMILIES:
        fails.append("W4 verdict_families must equal the frozen tuple in "
                     "order (got %r)" % (body.get("verdict_families"),))
    if body.get("verdict") not in VERDICT_FAMILIES:
        fails.append("W4 the verdict must be a verdict family (got %r)"
                     % body.get("verdict"))
    check_n += 1
    if set(SYMPTOM_FAMILIES) - set(VERDICT_FAMILIES) != \
            set(EXTRA_SYMPTOM_FAMILIES):
        fails.append("W4 the symptom families must close over the verdict "
                     "families plus mirror-lag and waf-offnet (got %r)"
                     % (SYMPTOM_FAMILIES,))
    return check_n


def w5_repin_refusals(tmpdir, fails):
    """W5: the confirm refusals - typed codes and tokens, and zero bytes
    written: the pinned hosts/git-config/audit paths must still not exist
    after all three refusals."""
    check_n = 0
    hosts_path = os.path.join(tmpdir, "hosts-never-written")
    config_path = os.path.join(tmpdir, "gitconfig-never-written")
    log_path = os.path.join(tmpdir, "audit-never-written")
    env = base_env()
    env["ROCWASH_HOSTS_PATH"] = hosts_path
    env["ROCWASH_GIT_CONFIG"] = config_path
    env["ROCWASH_NET_LOG"] = log_path
    rc, out, _ = run_tool(["--action", "repin", "--target-ip", "203.0.113.7",
                           "--host", "github.com", "--skip-flush"], env)
    check_n += 1
    if rc != 1 or "CONFIRM-MISSING" not in out:
        fails.append("W5 the missing-confirm face must exit 1 naming "
                     "CONFIRM-MISSING (got rc=%d, stdout=%r)"
                     % (rc, out[:160]))
    rc, out, _ = run_tool(["--action", "repin", "--target-ip", "203.0.113.7",
                           "--confirm-ip", "203.0.113.8", "--host",
                           "github.com", "--skip-flush"], env)
    check_n += 1
    if rc != 1 or "CONFIRM-MISMATCH" not in out:
        fails.append("W5 the mismatch face must exit 1 naming "
                     "CONFIRM-MISMATCH (got rc=%d, stdout=%r)"
                     % (rc, out[:160]))
    rc, out, err = run_tool(["--action", "repin", "--target-ip", "not-an-ip",
                             "--confirm-ip", "not-an-ip"], env)
    check_n += 1
    if rc != 2:
        fails.append("W5 a non-IP literal must exit 2 (usage; got rc=%d)"
                     % rc)
    for name, path in (("hosts", hosts_path), ("git config", config_path),
                       ("audit ledger", log_path)):
        check_n += 1
        if os.path.exists(path):
            fails.append("W5 no write may happen on a refused repin: the "
                         "pinned %s path exists after the refusals (%s)"
                         % (name, path))
    return check_n


def w6_prescribe_purity(fails):
    """W6: the syntax-level zero-subprocess contract - no call inside
    mode_prescribe or build_prescription rooted at _run / subprocess, and
    no os.system / os.popen call; both functions must exist (a rename
    answers red, never a vacuous pass)."""
    check_n = 0
    with open(SOURCE_PATH, "r", encoding="utf-8") as fh:
        source = fh.read()
    try:
        tree = ast.parse(source, filename=SOURCE_PATH)
    except SyntaxError as exc:
        fails.append("W6 tools/net_diag.py does not parse: %s" % exc)
        return 1
    banned_roots = ("_run", "subprocess")
    banned_dotted = (("os", "system"), ("os", "popen"))

    def dotted_name(call_func):
        parts = []
        node = call_func
        while isinstance(node, ast.Attribute):
            parts.append(node.attr)
            node = node.value
        if isinstance(node, ast.Name):
            parts.append(node.id)
            parts.reverse()
            return tuple(parts)
        return None

    targets = {}
    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and \
                node.name in ("mode_prescribe", "build_prescription"):
            targets[node.name] = node
    check_n += 2
    for name in ("mode_prescribe", "build_prescription"):
        if name not in targets:
            fails.append("W6 the function %s is missing from "
                         "tools/net_diag.py (the purity pin needs both "
                         "offline faces)" % name)
    for name, func in sorted(targets.items()):
        bad = []
        for node in ast.walk(func):
            if not isinstance(node, ast.Call):
                continue
            chain = dotted_name(node.func)
            if chain is None:
                continue
            if chain[0] in banned_roots or chain[:2] in banned_dotted:
                bad.append(".".join(chain))
        check_n += 1
        if bad:
            fails.append("W6 %s must stay subprocess-free; banned call(s) "
                         "found: %s" % (name, ", ".join(sorted(set(bad)))))
    return check_n


def main():
    fails = []
    state = {}
    checks = 0
    tmpdir = tempfile.mkdtemp(prefix="net-diag-regression-")
    try:
        checks += w1_prescribe_sweep(state, fails)
        checks += w2_zero_budget_diagnose(state, tmpdir, fails)
        checks += w3_schema_census(fails)
        checks += w4_family_closure(state, fails)
        checks += w5_repin_refusals(tmpdir, fails)
        checks += w6_prescribe_purity(fails)
    except subprocess.TimeoutExpired as exc:
        fails.append("a vector spawn outlived its %ds bound: %s"
                     % (SPAWN_TIMEOUT_S, exc))
    finally:
        shutil.rmtree(tmpdir, ignore_errors=True)
    groups_green = 6 - len(set(f.split()[0] for f in fails
                               if f.startswith("W")))
    for line in fails:
        print("FAIL:", line)
    verdict = "PASS" if not fails else "FAIL"
    print("NET-DIAG-REGRESSION %s (%d/6 groups green, %d checks, %d FAIL)"
          % (verdict, groups_green, checks, len(fails)))
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
