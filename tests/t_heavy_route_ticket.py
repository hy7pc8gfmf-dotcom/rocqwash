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

  stanza 4 - the work-order V15-V18 anti-bypass additions: an explicit
    heavy_class label contradicting the executor scan refuses the gate
    with E-CLASS-MISLABEL and zero spawns (V15, plus the agreeing-label
    and label-vs-ticket precedence guards), the extract-filter-a and
    algorithm-switch executor families are conservatively recognized
    without a class key (V16, name-field scan included), a forged
    decision token is refused at issue and at verify and through the
    loop (V17), and an InsufficientEvidence route stage can never
    authorize a ticket (V18);

  stanza 5 - the work-order 20261226 section 4.3 attack fixtures, reversed
    and standing (W1-B1): the pinned vocabulary equals the Coq
    tok_of_route set parsed from heavy_joint.v (13 tokens, the
    hand-added DualFaceComputeModel row removed), the fourteen-token
    legacy self-sign batch is blocked at issue (bare self-assert
    payloads carry no route-stage schema) and at the loop pre-gate
    (the measured fixture form with an external observation_sha256 and
    no observation_json refuses with zero spawns for every token),
    the external observation_sha256 override is dead (the presented
    observation_json is recomputed and the mismatch refuses), a ticket
    never outruns the expected decision read from the presented
    observation, an observation-less gate refuses its ticket (fail
    closed), and Refuse* verdicts issue no production ticket.  The
    documented residual boundary: a caller who can both mint a ticket
    and present a matching observation still passes the pre-gate
    until the Wave-2 native route_gate recomputation replaces the
    caller-supplied expected decision (work-order section 7.7 step 5).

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
import re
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
             "observation_json": payload2}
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
             "observation_json": payload3}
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

    # staleness: same ticket, the gate presents a changed observation.
    marker4 = os.path.join(work, "marker-absent-4.txt")
    changed = dict(payload3)
    changed["evidence"] = "re-observed after the target moved"
    gate4 = {"name": "leafify-plan-forge",
             "cmd": spawn_marker_cmd(marker4),
             "expect_rc": 0, "capture_stderr": True,
             "heavy_class": "leafify-split",
             "route_ticket": ticket3,
             "observation_json": changed}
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
             "observation_json": payload3}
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


def stanza4(work):
    # a LeafifySplit ticket minted in this stanza's scope (V15c/V17/V18
    # reuse it as the forging base).
    ticket_ls, payload_ls = leafify_ticket("LeafifySplit")

    # V15: the D-7 bypass hole -- an explicit non-managed label over a
    # leafify cmd used to switch the anti-bypass scan off; the
    # contradictory declaration now refuses the gate, zero spawns.
    marker15 = os.path.join(work, "marker-absent-15.txt")
    gate15 = {"name": "leafify-plan-forge",
              "cmd": spawn_marker_cmd(marker15)
                     + ["tools/leafify_run.py"],
              "expect_rc": 0, "capture_stderr": True,
              "heavy_class": "normal-compile"}
    r15 = run_loop_quiet(make_plan(gate15), work, "v15")
    check(
        not r15["green"] and r15["rounds"] == 0
        and "E-CLASS-MISLABEL" in codes(r15)
        and not os.path.exists(marker15)
        and not any(c.startswith("OR-E-GATE-SPAWN") for c in codes(r15)),
        "V15 mislabeled leafify gate: E-CLASS-MISLABEL, zero spawns",
        "green=%s rounds=%d codes=%s marker=%s"
        % (r15["green"], r15["rounds"], codes(r15),
           os.path.exists(marker15)))
    check(
        rwf_orchestrator.conservative_heavy_class(gate15)
        == "leafify-split",
        "V15 conservative class not suppressed by the label",
        rwf_orchestrator.conservative_heavy_class(gate15))
    check(
        rwf_orchestrator.heavy_class_mislabel(gate15) is not None
        and rwf_orchestrator.heavy_class_mislabel(gate15)[0]
        == "E-CLASS-MISLABEL",
        "V15 mislabel face names the code",
        str(rwf_orchestrator.heavy_class_mislabel(gate15)))

    # V15b: an agreeing label is not a mislabel -- the gate proceeds to
    # the ticket demand instead (no false-positive refusal).
    marker15b = os.path.join(work, "marker-absent-15b.txt")
    gate15b = {"name": "leafify-plan-forge",
               "cmd": spawn_marker_cmd(marker15b)
                      + ["tools/leafify_run.py"],
               "expect_rc": 0, "capture_stderr": True,
               "heavy_class": "leafify-split"}
    r15b = run_loop_quiet(make_plan(gate15b), work, "v15b")
    check(
        "E-CLASS-MISLABEL" not in codes(r15b)
        and "E-ROUTE-TICKET-ABSENT" in codes(r15b)
        and not os.path.exists(marker15b),
        "V15b agreeing label not a mislabel: ticket demand instead",
        "codes=%s marker=%s" % (codes(r15b), os.path.exists(marker15b)))

    # V15c: the mislabel verdict outranks a verified ticket -- the
    # declaration fault is independent of any ticket authority.
    marker15c = os.path.join(work, "marker-absent-15c.txt")
    ticket15c, payload15c = leafify_ticket("LeafifySplit")
    gate15c = {"name": "leafify-plan-forge",
               "cmd": spawn_marker_cmd(marker15c)
                      + ["tools/leafify_run.py"],
               "expect_rc": 0, "capture_stderr": True,
               "heavy_class": "normal-compile",
               "route_ticket": ticket15c,
               "observation_json": payload15c}
    r15c = run_loop_quiet(make_plan(gate15c), work, "v15c")
    check(
        "E-CLASS-MISLABEL" in codes(r15c)
        and "E-ROUTE-PRECONDITION" not in codes(r15c)
        and not os.path.exists(marker15c),
        "V15c mislabel outranks a verified ticket",
        "codes=%s marker=%s" % (codes(r15c), os.path.exists(marker15c)))

    # V16: extract-filter-a executor named in cmd without a class key
    # -> conservatively managed, refused without a ticket.
    marker16 = os.path.join(work, "marker-absent-16.txt")
    gate16 = {"name": "filter-stage",
              "cmd": spawn_marker_cmd(marker16)
                     + ["--executor", "extract_filter_a"],
              "expect_rc": 0, "capture_stderr": True}
    r16 = run_loop_quiet(make_plan(gate16), work, "v16")
    check(
        not r16["green"] and "E-ROUTE-TICKET-ABSENT" in codes(r16)
        and "E-CLASS-MISLABEL" not in codes(r16)
        and not os.path.exists(marker16),
        "V16 extract-filter-a executor recognized: ticket demand, "
        "zero spawns",
        "codes=%s marker=%s" % (codes(r16), os.path.exists(marker16)))
    check(
        rwf_orchestrator.conservative_heavy_class(gate16)
        == "extract-filter-a",
        "V16 extract-filter-a conservative class",
        rwf_orchestrator.conservative_heavy_class(gate16))

    # V16b: the algorithm-switch family (series-rec executor), same
    # conservative recognition.
    marker16b = os.path.join(work, "marker-absent-16b.txt")
    gate16b = {"name": "series-stage",
               "cmd": spawn_marker_cmd(marker16b)
                      + ["--rec", "series-rec"],
               "expect_rc": 0, "capture_stderr": True}
    r16b = run_loop_quiet(make_plan(gate16b), work, "v16b")
    check(
        rwf_orchestrator.conservative_heavy_class(gate16b)
        == "algorithm-switch"
        and "E-ROUTE-TICKET-ABSENT" in codes(r16b)
        and not os.path.exists(marker16b),
        "V16b algorithm-switch executor recognized: ticket demand, "
        "zero spawns",
        "class=%s codes=%s marker=%s"
        % (rwf_orchestrator.conservative_heavy_class(gate16b),
           codes(r16b), os.path.exists(marker16b)))

    # V16c: the gate name alone (no cmd hit) triggers the scan --
    # the cw-leafification token lives in the leafify family.
    marker16c = os.path.join(work, "marker-absent-16c.txt")
    gate16c = {"name": "run-cw-leafification-pass",
               "cmd": spawn_marker_cmd(marker16c),
               "expect_rc": 0, "capture_stderr": True}
    r16c = run_loop_quiet(make_plan(gate16c), work, "v16c")
    check(
        rwf_orchestrator.conservative_heavy_class(gate16c)
        == "leafify-split"
        and "E-ROUTE-TICKET-ABSENT" in codes(r16c)
        and not os.path.exists(marker16c),
        "V16c name-field scan hit: ticket demand, zero spawns",
        "class=%s codes=%s marker=%s"
        % (rwf_orchestrator.conservative_heavy_class(gate16c),
           codes(r16c), os.path.exists(marker16c)))

    # V17: a decision token outside the pinned vocabulary -- issue
    # refuses (typed fault), verify refuses a hand-forged ticket, and
    # through the loop the forged ticket verifies stale, zero spawns.
    fault_code = None
    try:
        route_ticket.issue_route_ticket(
            {"schema": "route-preview/1", "decision": "DualFaceBypass",
             "branch": "B1"}, route_ticket.MODEL_MD5_PIN)
    except route_ticket.RouteTicketFault as fault:
        fault_code = fault.code
    check(
        fault_code == "E-ROUTE-TICKET-UNISSUABLE",
        "V17 forged decision refused at issue",
        str(fault_code))
    forged17 = dict(ticket_ls)
    forged17["decision"] = "DualFaceBypass"
    ok17, why17 = route_ticket.verify_route_ticket(
        forged17, route_ticket.canonical_observation_sha256(payload_ls),
        "LeafifySplit")
    check(
        not ok17 and "outside the Coq tok_of_route vocabulary" in why17,
        "V17 forged decision refused at verify", why17)
    marker17 = os.path.join(work, "marker-absent-17.txt")
    gate17 = {"name": "leafify-plan-forge",
              "cmd": spawn_marker_cmd(marker17),
              "expect_rc": 0, "capture_stderr": True,
              "heavy_class": "leafify-split",
              "route_ticket": forged17,
              "observation_json": payload_ls}
    r17 = run_loop_quiet(make_plan(gate17), work, "v17")
    check(
        not r17["green"] and "E-ROUTE-TICKET-STALE" in codes(r17)
        and not os.path.exists(marker17),
        "V17 forged decision through the loop: E-ROUTE-TICKET-STALE, "
        "zero spawns",
        "codes=%s marker=%s" % (codes(r17), os.path.exists(marker17)))

    # V18: an InsufficientEvidence route stage never authorizes a
    # ticket -- issue refuses (the route stage did not decide), and a
    # hand-forged InsufficientEvidence ticket object fails verification
    # (the token is outside the pinned vocabulary).
    fault18 = None
    try:
        route_ticket.issue_route_ticket(
            {"schema": "route-preview/1",
             "decision": "InsufficientEvidence", "branch": "B1"},
            route_ticket.MODEL_MD5_PIN)
    except route_ticket.RouteTicketFault as fault:
        fault18 = fault.code
    check(
        fault18 == "E-ROUTE-TICKET-UNISSUABLE",
        "V18 InsufficientEvidence issues no ticket", str(fault18))
    forged18 = dict(ticket_ls)
    forged18["decision"] = "InsufficientEvidence"
    ok18, why18 = route_ticket.verify_route_ticket(
        forged18, route_ticket.canonical_observation_sha256(payload_ls),
        "LeafifySplit")
    check(
        not ok18 and "outside the Coq tok_of_route vocabulary" in why18,
        "V18 forged InsufficientEvidence ticket fails verification",
        why18)


def stanza5(work):
    """The work-order 20261226 section 4.3 attack fixtures, reversed and
    standing: the vocabulary is the Coq tok_of_route single source, the
    fourteen-token legacy self-sign batch is blocked at issue and at
    the loop pre-gate, the external observation_sha256 override is
    dead, and a ticket never outruns the expected decision."""

    # W1-B1 vocabulary single source: the pinned table equals the Coq
    # tok_of_route token set parsed from the model source (13 tokens;
    # the hand-added DualFaceComputeModel row is gone).
    joint_path = os.path.join(REPO, "verified", "heavy_route",
                              "heavy_joint.v")
    with open(joint_path, "r", encoding="utf-8") as handle:
        joint_src = handle.read()
    block = joint_src[joint_src.index("Definition tok_of_route"):]
    block = block[:block.index("end.") + 4]
    coq_tokens = sorted(set(re.findall(r'"([A-Za-z0-9]+)"', block)))
    py_tokens = sorted(route_ticket.DECISION_GATE_CLASSES)
    check(
        len(py_tokens) == 13 and py_tokens == coq_tokens
        and "DualFaceComputeModel" not in py_tokens,
        "W1B1 vocabulary equals the Coq tok_of_route set (13 tokens, "
        "no DualFaceComputeModel)",
        "py=%s coq=%s" % (py_tokens, coq_tokens))

    # The fourteen legacy tokens: the thirteen Coq tokens plus the
    # removed DualFaceComputeModel.  (a) the bare self-assert payload
    # (the section 4.3 fixture shape, no route-stage schema) issues no ticket
    # for any of them; (b) a schema-bearing self-signed ticket through
    # the section 4.3 measured pre-gate form (external observation_sha256
    # only, no observation_json) refuses with zero spawns for every
    # one; (c) a hand-built DualFaceComputeModel replica ticket refuses
    # at verify (outside the vocabulary).
    legacy_tokens = sorted(route_ticket.DECISION_GATE_CLASSES) \
        + ["DualFaceComputeModel"]
    check(len(legacy_tokens) == 14,
          "W1B1 legacy batch has the fourteen historical tokens",
          str(len(legacy_tokens)))
    issue_blocked = 0
    for token in legacy_tokens:
        try:
            route_ticket.issue_route_ticket(
                {"decision": token,
                 "note": "caller just asserts %s with zero observation "
                         "evidence" % token},
                route_ticket.MODEL_MD5_PIN)
        except route_ticket.RouteTicketFault:
            issue_blocked += 1
    check(issue_blocked == 14,
          "W1B1 bare self-assert payload issues no ticket (14/14)",
          "%d/14 refused at issue" % issue_blocked)

    loop_blocked = 0
    details = []
    for index, token in enumerate(legacy_tokens):
        marker = os.path.join(work, "marker-ss-%d.txt" % index)
        if token == "DualFaceComputeModel" or token.startswith("Refuse"):
            # Issue refuses these tokens outright (outside the Coq
            # vocabulary, or a B0 refusal) - the pre-gate probe rides
            # a hand-built replica of what a forger would present; the
            # pinned authority row supplies the class lists where the
            # token still has one.
            row = route_ticket.DECISION_GATE_CLASSES.get(token)
            branch = row["branch"] if row else "B1"
            ticket = {"schema": "route-ticket/1",
                      "decision": token, "branch": branch,
                      "allowed_gate_classes": list(row["allowed"])
                      if row else ["verify-four"],
                      "forbidden_gate_classes": list(row["forbidden"])
                      if row else ["leafify-split", "generic-recast",
                                   "extract-filter-a",
                                   "algorithm-switch"],
                      "model_md5": route_ticket.MODEL_MD5_PIN}
            payload = {"schema": "route-preview/1", "decision": token,
                       "branch": branch, "boundary": "set"}
        else:
            ticket, payload = leafify_ticket(token)
        gate = {"name": "self-sign-probe-%s" % token,
                "cmd": spawn_marker_cmd(marker),
                "expect_rc": 0, "capture_stderr": True,
                "heavy_class": "leafify-split",
                "route_ticket": ticket,
                "observation_sha256":
                    route_ticket.canonical_observation_sha256(payload)}
        result = run_loop_quiet(make_plan(gate), work,
                                "ss-%d" % index)
        refused = (not result["green"] and "E-ROUTE-TICKET-STALE"
                   in codes(result) and not os.path.exists(marker))
        loop_blocked += 1 if refused else 0
        if not refused:
            details.append("%s:%s" % (token, codes(result)))
    check(loop_blocked == 14,
          "W1B1 the measured self-sign fixture refuses at the loop "
          "pre-gate with zero spawns (14/14)",
          "%d/14 refused; escapes=%s" % (loop_blocked, details or "none"))

    # The section 4.3 fixture-2 override: the ticket binds payload A while the
    # gate presents observation B plus the ticket's own sha in the
    # external observation_sha256 key.  The external key is ignored
    # (the branch is deleted), the presented payload is recomputed, and
    # the mismatch refuses.
    ticket_a, payload_a = leafify_ticket("LeafifySplit")
    payload_b = {"schema": "route-preview/1", "decision": "LeafifySplit",
                 "branch": "B6", "boundary": "set",
                 "totally": "different", "bytes": 10}
    marker_ov = os.path.join(work, "marker-absent-ov.txt")
    gate_ov = {"name": "hash-override-forge",
               "cmd": spawn_marker_cmd(marker_ov),
               "expect_rc": 0, "capture_stderr": True,
               "heavy_class": "leafify-split",
               "route_ticket": ticket_a,
               "observation_json": payload_b,
               "observation_sha256":
                   route_ticket.canonical_observation_sha256(payload_a)}
    result_ov = run_loop_quiet(make_plan(gate_ov), work, "ov")
    check(
        not result_ov["green"]
        and "E-ROUTE-TICKET-STALE" in codes(result_ov)
        and not os.path.exists(marker_ov),
        "W1B1 external observation_sha256 override is dead: the "
        "presented payload is recomputed and refuses",
        "codes=%s marker=%s" % (codes(result_ov),
                                os.path.exists(marker_ov)))

    # A ticket never outruns the expected decision: the gate presents
    # an ExtractFilterA observation while the ticket claims LeafifySplit
    # (the decision-mismatch stop-bleed).
    ticket_ls, payload_ls = leafify_ticket("LeafifySplit")
    payload_ef = {"schema": "route-preview/1",
                  "decision": "ExtractFilterA", "branch": "B1",
                  "boundary": "set"}
    ticket_ef, _ = leafify_ticket("ExtractFilterA")
    marker_dm = os.path.join(work, "marker-absent-dm.txt")
    gate_dm = {"name": "decision-mismatch-forge",
               "cmd": spawn_marker_cmd(marker_dm),
               "expect_rc": 0, "capture_stderr": True,
               "heavy_class": "leafify-split",
               "route_ticket": ticket_ls,
               "observation_json": payload_ef}
    result_dm = run_loop_quiet(make_plan(gate_dm), work, "dm")
    ok_dm = (not result_dm["green"]
             and "E-ROUTE-TICKET-STALE" in codes(result_dm)
             and not os.path.exists(marker_dm))
    unit_dm = route_ticket.verify_route_ticket(
        ticket_ef, route_ticket.canonical_observation_sha256(payload_ef),
        "LeafifySplit")
    check(
        ok_dm and not unit_dm[0] and "decision mismatch" in unit_dm[1],
        "W1B1 ticket-vs-expected decision mismatch refuses (loop and "
        "unit)",
        "loop codes=%s unit why=%s" % (codes(result_dm), unit_dm[1]))

    # A gate that presents no observation_json refuses every ticket
    # (freshness unprovable, fail closed; the missing-observation
    # refusal precedes any spawn).
    marker_no = os.path.join(work, "marker-absent-noobs.txt")
    gate_no = {"name": "no-observation-forge",
               "cmd": spawn_marker_cmd(marker_no),
               "expect_rc": 0, "capture_stderr": True,
               "heavy_class": "leafify-split",
               "route_ticket": ticket_ls}
    result_no = run_loop_quiet(make_plan(gate_no), work, "noobs")
    check(
        not result_no["green"]
        and "E-ROUTE-TICKET-STALE" in codes(result_no)
        and not os.path.exists(marker_no),
        "W1B1 observation-less gate refuses its ticket (fail closed)",
        "codes=%s marker=%s" % (codes(result_no),
                                os.path.exists(marker_no)))

    # Refuse* verdicts issue no production ticket at the unit face.
    refused_issue = 0
    for token in ("RefuseN0", "RefuseUsage"):
        try:
            route_ticket.issue_route_ticket(
                {"schema": "route-preview/1", "decision": token,
                 "branch": "B0", "boundary": "set"},
                route_ticket.MODEL_MD5_PIN)
        except route_ticket.RouteTicketFault as fault:
            refused_issue += 1 if "refusal" in fault.human else 0
    check(refused_issue == 2,
          "W1B1 Refuse* verdicts issue no production ticket (2/2)",
          "%d/2 refused" % refused_issue)


def main():
    work = tempfile.mkdtemp(prefix="t-heavy-route-ticket-")
    try:
        stanza1()
        stanza2(work)
        stanza3()
        stanza4(work)
        stanza5(work)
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
