#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""t_heavy_route_ticket.py - the mount-A route-ticket suite case.

Wires the orchestrator mount A (engine/orchestrator/route_ticket.py
plus the run_loop pre-gate plus gate_map_row_for_class) into the
standing suite as case t_heavy_route_ticket (INPUT 3.3 mount A item 5;
design/upgrade-ledger8.json H-A1..H-A4).  Three stanzas:

  stanza 1 - the bridge module's own --selftest vector set (issue,
    verify, canonical sha, staleness, model pin, disk pin drift alarm);

  stanza 2 - the mount-A acceptance examples over run_loop itself,
    each proving the spawn count physically: the mock runner writes a
    marker file when it runs, so an absent marker is the physical
    zero-spawn proof.  The three acceptance examples of INPUT 3.3
    mount A item 5: a leafify-split gate without a ticket is refused
    with E-ROUTE-TICKET-ABSENT and spawns zero subprocesses; a
    verified ExtractFilterA ticket behind a leafify-split gate is
    refused with E-ROUTE-PRECONDITION, again zero spawns; a verified
    LeafifySplit ticket with a matching observation binding and model
    hash passes the pre-gate, the loop runs the mock runner to green,
    and the result shape is the legacy loop shape (byte-compatible
    green path).  Additional vectors: staleness (a mismatched
    observation binding answers E-ROUTE-TICKET-STALE), wrong model
    hash (also E-ROUTE-TICKET-STALE, reason naming model_md5),
    conservative recognition (a legacy gate whose cmd names a
    leafify-split executor without the class key is treated as
    managed), and backward compatibility (legacy and normal-compile
    gates run green without a ticket);

  stanza 3 - the mechanical row surface: gate_map_row keeps its
    signature and return values, gate_map_row_for_class answers the
    pinned heavy rows (leafify-split, extract-filter-a and
    algorithm-switch carry route_ticket_required) and maps unknown
    classes to None.

The rc=1 shape of the refusal examples rides the standing exit-code
contract of the orchestrator (a loop that did not reach green is a run
red, exit code 1): this case asserts the run_loop-level facts (green
False, typed red present, zero spawns) that feed that mapping.

Zero network, zero writes outside caller-named temp directories; the
mock runners ride sys.executable with -I -B (no __pycache__ fallout).

Exit-codes.  0 = all stanzas green; 1 = any red (every red named on
stdout).
"""

import json
import os
import shutil
import subprocess
import sys
import tempfile

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__),
                                    os.pardir))
ORCH_DIR = os.path.join(REPO, "engine", "orchestrator")
sys.path.insert(0, ORCH_DIR)

import route_ticket  # noqa: E402
import rwf_orchestrator  # noqa: E402

VECTOR_LINES = []


def check(ok, name, detail):
    VECTOR_LINES.append((bool(ok), name, str(detail)))
    return bool(ok)


def spawn_marker_cmd(marker_path):
    return [sys.executable, "-I", "-B", "-c",
            "import sys; open(sys.argv[1], 'w').close(); "
            "print('mock runner ok')", marker_path]


def make_plan(gate):
    return {"wave": {"id": "mount-a-demo", "version": "1", "budget": 1,
                     "carrier": "dry_run"},
            "shared": None,
            "phases": [{"name": "build", "join": "seq", "seats": [],
                        "gates": [gate]}],
            "plugins": {"before_intake": [], "after_route": [],
                        "ask_transform": [], "receipt_adjudicator": [],
                        "feedback_sink": []},
            "prm": {"enabled": False, "rubric_ver": "R-PRM-1.3",
                    "domain": "mount-a"}, "holes": []}


def leafify_ticket(decision_token):
    """Mint a verified ticket plus the payload it was issued from
    (the payload branch is cross-checked against the pinned map)."""
    payload = {"schema": "route-preview/1", "decision": decision_token,
               "branch": route_ticket.DECISION_GATE_CLASSES[
                   decision_token]["branch"],
               "boundary": "set"}
    ticket = route_ticket.issue_route_ticket(
        payload, route_ticket.MODEL_MD5_PIN)
    return ticket, payload


def run_loop_quiet(plan, work, tag):
    spool = os.path.join(work, "spool-" + tag)
    os.makedirs(spool, exist_ok=True)
    journal = rwf_orchestrator.Journal(
        os.path.join(work, tag + "-journal.jsonl"))
    return rwf_orchestrator.run_loop(plan, spool, journal)


def codes(result):
    return [r.code for r in result["reds"]]


def stanza1():
    proc = subprocess.run(
        [sys.executable, "-I", "-B",
         os.path.join(ORCH_DIR, "route_ticket.py"), "--selftest"],
        stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=300)
    out = proc.stdout.decode("utf-8", "replace")
    ok = proc.returncode == 0 and "ROUTE-TICKET-SELFTEST PASS" in out
    check(ok, "stanza1 route_ticket --selftest",
          "rc=%d" % proc.returncode)
    if not ok:
        print(out)


def stanza2(work):
    # acceptance example 1: a leafify-split gate with no route ticket.
    marker1 = os.path.join(work, "marker-absent-1.txt")
    gate1 = {"name": "leafify-plan-forge",
             "cmd": spawn_marker_cmd(marker1),
             "expect_rc": 0, "capture_stderr": True,
             "heavy_class": "leafify-split"}
    r1 = run_loop_quiet(make_plan(gate1), work, "ex1")
    check(
        not r1["green"] and r1["rounds"] == 0
        and "E-ROUTE-TICKET-ABSENT" in codes(r1)
        and not os.path.exists(marker1)
        and not any(c.startswith("OR-E-GATE-SPAWN") for c in codes(r1)),
        "ex1 leafify gate without ticket: E-ROUTE-TICKET-ABSENT, zero "
        "spawns",
        "green=%s rounds=%d codes=%s marker=%s"
        % (r1["green"], r1["rounds"], codes(r1),
           os.path.exists(marker1)))

    # acceptance example 2: verified ExtractFilterA ticket behind a
    # leafify-split gate -> E-ROUTE-PRECONDITION, zero spawns.
    marker2 = os.path.join(work, "marker-absent-2.txt")
    ticket2, payload2 = leafify_ticket("ExtractFilterA")
    gate2 = {"name": "leafify-plan-forge",
             "cmd": spawn_marker_cmd(marker2),
             "expect_rc": 0, "capture_stderr": True,
             "heavy_class": "leafify-split",
             "route_ticket": ticket2,
             "observation_sha256":
                 route_ticket.canonical_observation_sha256(payload2)}
    r2 = run_loop_quiet(make_plan(gate2), work, "ex2")
    check(
        not r2["green"] and r2["rounds"] == 0
        and "E-ROUTE-PRECONDITION" in codes(r2)
        and not os.path.exists(marker2),
        "ex2 ExtractFilterA ticket on leafify gate: "
        "E-ROUTE-PRECONDITION, zero spawns",
        "green=%s rounds=%d codes=%s marker=%s"
        % (r2["green"], r2["rounds"], codes(r2),
           os.path.exists(marker2)))

    # acceptance example 3: verified LeafifySplit ticket, matching
    # binding and model hash -> the loop runs, green, legacy shape.
    marker3 = os.path.join(work, "marker-ran-3.txt")
    ticket3, payload3 = leafify_ticket("LeafifySplit")
    gate3 = {"name": "leafify-plan-forge",
             "cmd": spawn_marker_cmd(marker3),
             "expect_rc": 0, "capture_stderr": True,
             "heavy_class": "leafify-split",
             "route_ticket": ticket3,
             "observation_sha256":
                 route_ticket.canonical_observation_sha256(payload3)}
    r3 = run_loop_quiet(make_plan(gate3), work, "ex3")
    legacy_keys = ("escalation", "green", "reds", "rounds",
                   "spiral_flags", "targets", "valve_fired",
                   "wall_family")
    check(
        r3["green"] and os.path.exists(marker3) and not r3["reds"]
        and sorted(r3.keys()) == sorted(legacy_keys)
        and "route_refused" not in r3["targets"][0],
        "ex3 LeafifySplit ticket passes: loop green, legacy shape, "
        "runner ran",
        "green=%s marker=%s reds=%s keys=%s"
        % (r3["green"], os.path.exists(marker3), codes(r3),
           sorted(r3.keys())))

    # staleness: same ticket, mismatched current observation binding.
    marker4 = os.path.join(work, "marker-absent-4.txt")
    gate4 = {"name": "leafify-plan-forge",
             "cmd": spawn_marker_cmd(marker4),
             "expect_rc": 0, "capture_stderr": True,
             "heavy_class": "leafify-split",
             "route_ticket": ticket3,
             "observation_sha256": "f" * 64}
    r4 = run_loop_quiet(make_plan(gate4), work, "ex4")
    check(
        not r4["green"] and "E-ROUTE-TICKET-STALE" in codes(r4)
        and not os.path.exists(marker4),
        "ex4 stale binding: E-ROUTE-TICKET-STALE, zero spawns",
        "codes=%s marker=%s" % (codes(r4), os.path.exists(marker4)))

    # wrong model hash: a minted ticket retagged with a foreign md5.
    marker5 = os.path.join(work, "marker-absent-5.txt")
    wrong = dict(ticket3)
    wrong["model_md5"] = "0" * 32
    gate5 = {"name": "leafify-plan-forge",
             "cmd": spawn_marker_cmd(marker5),
             "expect_rc": 0, "capture_stderr": True,
             "heavy_class": "leafify-split",
             "route_ticket": wrong,
             "observation_sha256":
                 route_ticket.canonical_observation_sha256(payload3)}
    r5 = run_loop_quiet(make_plan(gate5), work, "ex5")
    check(
        not r5["green"] and "E-ROUTE-TICKET-STALE" in codes(r5)
        and not os.path.exists(marker5),
        "ex5 wrong model md5: E-ROUTE-TICKET-STALE, zero spawns",
        "codes=%s marker=%s" % (codes(r5), os.path.exists(marker5)))

    # conservative recognition: no heavy_class key, but the cmd names a
    # leafify-split executor -> treated as managed, refused without a
    # ticket (anti-bypass).
    marker6 = os.path.join(work, "marker-absent-6.txt")
    gate6 = {"name": "legacy-split",
             "cmd": spawn_marker_cmd(marker6)
                    + ["tools/leafify-split-executor.py"],
             "expect_rc": 0, "capture_stderr": True}
    r6 = run_loop_quiet(make_plan(gate6), work, "ex6")
    check(
        not r6["green"] and "E-ROUTE-TICKET-ABSENT" in codes(r6)
        and not os.path.exists(marker6),
        "ex6 conservative recognition: legacy split-executor cmd "
        "refused as leafify-split",
        "codes=%s marker=%s" % (codes(r6), os.path.exists(marker6)))

    # backward compatibility: legacy and normal-compile gates run
    # without a ticket, green in round 1.
    marker7 = os.path.join(work, "marker-ran-7.txt")
    marker8 = os.path.join(work, "marker-ran-8.txt")
    gate7 = {"name": "plain-step", "cmd": spawn_marker_cmd(marker7),
             "expect_rc": 0, "capture_stderr": True}
    gate8 = {"name": "plain-compile",
             "cmd": spawn_marker_cmd(marker8),
             "expect_rc": 0, "capture_stderr": True,
             "heavy_class": "normal-compile"}
    plan78 = make_plan(gate7)
    plan78["phases"][0]["gates"].append(gate8)
    r78 = run_loop_quiet(plan78, work, "ex7")
    check(
        r78["green"] and not r78["reds"]
        and os.path.exists(marker7) and os.path.exists(marker8)
        and all("route_refused" not in t for t in r78["targets"]),
        "ex7 backward compat: legacy and normal-compile gates green "
        "without tickets",
        "green=%s markers=%s/%s" % (r78["green"],
                                    os.path.exists(marker7),
                                    os.path.exists(marker8)))


def stanza3():
    row_leaf = rwf_orchestrator.gate_map_row_for_class("leafify-split")
    row_extract = rwf_orchestrator.gate_map_row_for_class(
        "extract-filter-a")
    row_algo = rwf_orchestrator.gate_map_row_for_class(
        "algorithm-switch")
    check(
        isinstance(row_leaf, dict)
        and row_leaf.get("route_ticket_required") is True
        and row_leaf.get("atom") == "RT-02",
        "gate_map_row_for_class leafify-split row", json.dumps(row_leaf))
    check(
        isinstance(row_extract, dict)
        and row_extract.get("route_ticket_required") is True
        and "A-rule" in row_extract.get("gate_set", ""),
        "gate_map_row_for_class extract-filter-a row",
        json.dumps(row_extract))
    check(
        isinstance(row_algo, dict)
        and row_algo.get("route_ticket_required") is True,
        "gate_map_row_for_class algorithm-switch row",
        json.dumps(row_algo))
    check(
        rwf_orchestrator.gate_map_row_for_class("not-a-class") is None
        and rwf_orchestrator.gate_map_row_for_class(
            "normal-compile") is None,
        "gate_map_row_for_class unknown class maps to None", "None")
    check(
        rwf_orchestrator.gate_map_row(True) is not None
        and rwf_orchestrator.gate_map_row(True)["atom"] == "RT-02"
        and rwf_orchestrator.gate_map_row(False) is None,
        "gate_map_row legacy signature and values preserved",
        "True->RT-02, False->None")
    check(
        rwf_orchestrator.MANAGED_HEAVY_CLASSES
        == route_ticket.MANAGED_HEAVY_CLASSES,
        "managed class tuple is the bridge module's single source",
        json.dumps(list(rwf_orchestrator.MANAGED_HEAVY_CLASSES)))


def main():
    work = tempfile.mkdtemp(prefix="t-heavy-route-ticket-")
    try:
        stanza1()
        stanza2(work)
        stanza3()
    finally:
        shutil.rmtree(work, ignore_errors=True)
    fails = 0
    for ok, name, detail in VECTOR_LINES:
        print("[%s] %s (%s)" % ("PASS" if ok else "FAIL", name, detail))
        if not ok:
            fails += 1
    total = len(VECTOR_LINES)
    print("T-HEAVY-ROUTE-TICKET %s (%d vectors, %d FAIL)"
          % ("PASS" if fails == 0 else "FAIL", total, fails))
    return 0 if fails == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
