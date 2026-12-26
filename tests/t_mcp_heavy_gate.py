#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""t_mcp_heavy_gate.py - the skills_get machine-gate and heavy_piece_audit
boundary suite case (RW-UPG8-20261225 mount D, H-D1/H-D2/H-D3; extended by
the GOV-WAVE-20261225 wave B-4 mount with vectors 10 and 11 and the
machine-gate/2 pin face).

One stdio server session per vector group, ROCQWASH_HOME pinned to this
repository (the server's home variable, the Q spelling).  The frozen
vectors:

  1. tools/list carries heavy_piece_audit (the roster face, 84 specs).
  2. tools/call heavy_piece_audit with action route and no boundary
     answers isError true whose text is the structured E-BOUNDARY-REQUIRED
     usage JSON at the MCP boundary (the boundary flag is never defaulted;
     no child process is ever spawned for this vector).
  3. an out-of-enum boundary value is refused at the shared closed-schema
     guard (the typed -32602 envelope, never forwarded to the child).
  4. D-b vector 1: tools/call skills_get over cw-leafification returns
     content[0].text byte-equal to the disk SKILL.md text.
  5. D-b vector 2: the same result's _meta.machine_gate.skill_md5 equals
     the disk md5, gate_schema is machine-gate/2, hard_rules equal the
     six pinned cw-leafification codes, boundary_required is true,
     gate_tool is {heavy_piece_audit, skill-gate}, gate_spec_sha256
     equals the test-side sha256 over the cli.py + route_ticket.py byte
     pair, and requires_route_ticket_for equals the test-side AST read
     of route_ticket.py MANAGED_HEAVY_CLASSES (measured from disk, never
     hardcoded).
  6. skills_get over cw-heavy-piece-joint carries exactly its three pinned
     hard-rule codes.
  7. skills_get over a skill outside the pin map carries hard_rules == []
     (the empty array, never an invented rule).
  8. the meta=None zero-change contract: a memory_list result payload
     carries exactly the legacy content/isError key set, _meta absent.
  9. the gate_tool loop closure: tools/call heavy_piece_audit action
     skill-gate over cw-leafification answers rc 0 and its payload's
     skill_md5 equals the disk md5 (the MCP meta and the gate tool agree
     on the same measured bytes).
  10. the B-4 split-audit argument pass-through: tools/call
      heavy_piece_audit action split-audit with boundary set and the full
      split-spec argument set (orig / leaves / order_txt / coqproject /
      equiv_pin_path) answers the same exit code and the same JSON
      payload as the direct CLI run of the same argv (the registry
      counts in the payload prove the registry files were forwarded; the
      clean hard_reds proves orig/leaves were forwarded).
  11. the model_md5 follow-the-bytes contract: over a private fixture
      home the _meta.machine_gate.model_md5 pin equals the fixture
      model file's disk md5 and moves when the file bytes move (no
      static hardcoded md5 can pass).

Zero network; the child work is one stdio server session, one in-repo
script run for vector 9, one direct CLI run for vector 10, and the
in-process module load for vector 11.
"""

import ast
import hashlib
import importlib.util
import json
import os
import shutil
import subprocess
import sys
import tempfile

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SERVER = os.path.join(REPO, "tools", "mcp_server.py")
CLI = os.path.join(REPO, "verify", "heavy_gate", "cli.py")
ROUTE_TICKET = os.path.join(REPO, "engine", "orchestrator", "route_ticket.py")

EXPECTED_HARD_RULES_LEAF = [
    "no-thin-shell",
    "canonical-name-present",
    "verbatim-move",
    "registry-sync",
    "no-cutpoint-veto",
    "explosion-not-leafify",
]
EXPECTED_HARD_RULES_JOINT = [
    "n0-first",
    "explosion-before-leafify",
    "algo-switch-before-split",
]

# The test-side measurement faces for vector 5 (independent reads of the
# same sources the server measures; a drift between the two readings is
# the vector's red).
SPEC_PAIR = (os.path.join(REPO, "verify", "heavy_gate", "cli.py"),
             ROUTE_TICKET)


def _expected_gate_spec_sha256():
    """sha256 over the decision-table source pair, cli.py bytes then
    route_ticket.py bytes concatenated in that pinned order."""
    parts = []
    for path in SPEC_PAIR:
        with open(path, "rb") as handle:
            parts.append(handle.read())
    return hashlib.sha256(b"".join(parts)).hexdigest()


def _expected_managed_classes():
    """AST read of route_ticket.py's MANAGED_HEAVY_CLASSES single source."""
    with open(ROUTE_TICKET, "rb") as handle:
        tree = ast.parse(handle.read())
    for node in tree.body:
        if isinstance(node, ast.Assign):
            for target in node.targets:
                if (isinstance(target, ast.Name)
                        and target.id == "MANAGED_HEAVY_CLASSES"):
                    return [str(item) for item in ast.literal_eval(node.value)]
    return None


def _split_fixture():
    """The vector-10 split fixture: one pre-split original, one verbatim
    leaf, the two retirement books, and the slim-equiv pin file (present
    on disk; verbatim mode never reads it, the pass-through proof is the
    flag itself arriving in the child argv)."""
    root = tempfile.mkdtemp(prefix="t_mcp_heavy_gate_split_")
    body = ("Theorem t_ok : True.\n"
            "Proof.\n"
            "  exact I.\n"
            "Qed.\n")
    orig = os.path.join(root, "gw_split_orig.v")
    leaf = os.path.join(root, "gw_split_leaf.v")
    order = os.path.join(root, "gw_order.txt")
    coqproject = os.path.join(root, "gw_CoqProject")
    pins = os.path.join(root, "gw_pins.json")
    for path, text in ((orig, body), (leaf, body),
                       (order, "gw_split_leaf.v\n"),
                       (coqproject, "-Q . gwtopo\n"),
                       (pins, '{"schema": "slim-equiv-pin/1",'
                              ' "bridges": []}\n')):
        with open(path, "w", encoding="utf-8", newline="\n") as handle:
            handle.write(text)
    return root, orig, leaf, order, coqproject, pins


def _session(requests):
    """One stdio server session; requests are JSON-serializable objects."""
    env = dict(os.environ)
    # The server home variable is ROCQWASH_HOME (the Q spelling, HOME_ENV
    # in tools/mcp_server.py): the one-letter ROCWASH_HOME trap is the
    # standing ZB59 near-miss case and answers the typed home-gate refusal.
    env["ROCQWASH_HOME"] = REPO
    env.pop("ROCWASH_MCP_ALLOW_NET", None)
    payload = "".join(json.dumps(r) + "\n" for r in requests)
    proc = subprocess.run(
        [sys.executable, "-I", "-X", "utf8", "-B", SERVER],
        input=payload.encode("utf-8"),
        stdout=subprocess.PIPE, stderr=subprocess.PIPE,
        cwd=REPO, env=env, timeout=120,
    )
    lines = []
    for raw in proc.stdout.decode("utf-8", errors="replace").splitlines():
        raw = raw.strip()
        if raw:
            lines.append(json.loads(raw))
    return proc.returncode, lines, proc.stderr.decode("utf-8", errors="replace")


def _by_id(lines, msg_id):
    for message in lines:
        if message.get("id") == msg_id:
            return message
    return None


def _disk_skill_text(name):
    path = os.path.join(REPO, "skills", name, "SKILL.md")
    with open(path, "rb") as handle:
        return handle.read()


def main():
    fails = []
    requests = [
        {"jsonrpc": "2.0", "id": 1, "method": "initialize",
         "params": {"protocolVersion": "2024-11-05",
                    "capabilities": {}, "clientInfo": {"name": "t_mcp_heavy_gate"}}},
        {"jsonrpc": "2.0", "id": 2, "method": "tools/list", "params": {}},
        {"jsonrpc": "2.0", "id": 3, "method": "tools/call",
         "params": {"name": "heavy_piece_audit",
                    "arguments": {"action": "route", "target": "verified"}}},
        {"jsonrpc": "2.0", "id": 4, "method": "tools/call",
         "params": {"name": "heavy_piece_audit",
                    "arguments": {"action": "route", "boundary": "bogus"}}},
        {"jsonrpc": "2.0", "id": 5, "method": "tools/call",
         "params": {"name": "skills_get",
                    "arguments": {"name": "cw-leafification"}}},
        {"jsonrpc": "2.0", "id": 6, "method": "tools/call",
         "params": {"name": "skills_get",
                    "arguments": {"name": "cw-heavy-piece-joint"}}},
        {"jsonrpc": "2.0", "id": 7, "method": "tools/call",
         "params": {"name": "skills_get",
                    "arguments": {"name": "rocqwash-mcp-calling"}}},
        {"jsonrpc": "2.0", "id": 8, "method": "tools/call",
         "params": {"name": "memory_list", "arguments": {}}},
        {"jsonrpc": "2.0", "id": 9, "method": "tools/call",
         "params": {"name": "heavy_piece_audit",
                    "arguments": {"action": "skill-gate",
                                  "skill_name": "cw-leafification"}}},
    ]
    rc, lines, err = _session(requests)
    spl_root, spl_orig, spl_leaf, spl_order, spl_coq, spl_pins = _split_fixture()
    spl_args = {"action": "split-audit", "boundary": "set",
                "target": spl_orig,
                "orig": spl_orig, "leaves": [spl_leaf],
                "order_txt": [spl_order], "coqproject": [spl_coq],
                "equiv_pin_path": spl_pins}
    rc10, lines10, err10 = _session([
        {"jsonrpc": "2.0", "id": 1, "method": "initialize",
         "params": {"protocolVersion": "2024-11-05",
                    "capabilities": {}, "clientInfo": {"name": "t_mcp_heavy_gate"}}},
        {"jsonrpc": "2.0", "id": 10, "method": "tools/call",
         "params": {"name": "heavy_piece_audit", "arguments": spl_args}},
    ])
    if rc != 0:
        fails.append("server session rc {0}: {1}".format(rc, err[-400:]))

    # Vector 1: the roster face.
    listing = (_by_id(lines, 2) or {}).get("result", {})
    names = [t.get("name") for t in listing.get("tools", [])]
    if "heavy_piece_audit" not in names:
        fails.append("vector1: heavy_piece_audit absent from tools/list")

    # Vector 2: the MCP-boundary structured usage refusal, no child run.
    r3 = _by_id(lines, 3) or {}
    result3 = r3.get("result", {})
    text3 = result3.get("content", [{}])[0].get("text", "")
    if not result3.get("isError"):
        fails.append("vector2: no-boundary route call must answer isError true")
    try:
        body3 = json.loads(text3)
    except ValueError:
        body3 = {}
    if body3.get("verdict") != "USAGE" or body3.get("code") != "E-BOUNDARY-REQUIRED":
        fails.append("vector2: structured usage JSON drifted: {0!r}".format(text3[:200]))

    # Vector 3: the enum guard refuses before any forwarding.
    r4 = _by_id(lines, 4) or {}
    if (r4.get("error", {}) or {}).get("code") != -32602:
        fails.append("vector3: out-of-enum boundary must be the -32602 envelope")

    # Vectors 4 and 5: the D-b contract pair over cw-leafification.
    r5 = _by_id(lines, 5) or {}
    result5 = r5.get("result", {})
    text5 = result5.get("content", [{}])[0].get("text", "")
    disk5 = _disk_skill_text("cw-leafification")
    gate5 = (result5.get("_meta", {}) or {}).get("machine_gate", {})
    if text5 != disk5.decode("utf-8"):
        fails.append("vector4: content[0].text is not byte-equal to the disk "
                     "SKILL.md ({0} vs {1} chars)".format(len(text5), len(disk5)))
    if gate5.get("skill_md5") != hashlib.md5(disk5).hexdigest():
        fails.append("vector5: _meta.machine_gate.skill_md5 != disk md5")
    if gate5.get("gate_schema") != "machine-gate/2":
        fails.append("vector5: gate_schema must be machine-gate/2")
    if gate5.get("hard_rules") != EXPECTED_HARD_RULES_LEAF:
        fails.append("vector5: hard_rules drifted: {0!r}".format(gate5.get("hard_rules")))
    if gate5.get("boundary_required") is not True:
        fails.append("vector5: boundary_required must be true")
    if gate5.get("gate_tool") != {"name": "heavy_piece_audit", "action": "skill-gate"}:
        fails.append("vector5: gate_tool drifted: {0!r}".format(gate5.get("gate_tool")))
    if gate5.get("gate_spec_sha256") != _expected_gate_spec_sha256():
        fails.append("vector5: gate_spec_sha256 must equal the test-side "
                     "sha256 over the cli.py + route_ticket.py byte pair")
    if gate5.get("requires_route_ticket_for") != _expected_managed_classes():
        fails.append("vector5: requires_route_ticket_for must equal the "
                     "test-side AST read of route_ticket.py "
                     "MANAGED_HEAVY_CLASSES: {0!r}".format(
                         gate5.get("requires_route_ticket_for")))

    # Vector 6: the joint skill's three pinned codes.
    gate6 = (((_by_id(lines, 6) or {}).get("result", {}).get("_meta", {})) or {}).get(
        "machine_gate", {})
    if gate6.get("hard_rules") != EXPECTED_HARD_RULES_JOINT:
        fails.append("vector6: joint hard_rules drifted: {0!r}".format(gate6.get("hard_rules")))

    # Vector 7: an unnamed skill answers the empty array, never invented.
    gate7 = (((_by_id(lines, 7) or {}).get("result", {}).get("_meta", {})) or {}).get(
        "machine_gate", {})
    if gate7.get("hard_rules") != []:
        fails.append("vector7: unmaped skill hard_rules must be []")

    # Vector 8: the meta=None zero-change contract on another face.
    payload8 = (_by_id(lines, 8) or {}).get("result", {})
    if set(payload8.keys()) != {"content", "isError"}:
        fails.append("vector8: memory_list payload key set must stay exactly "
                     "content/isError, got {0!r}".format(sorted(payload8.keys())))

    # Vector 9: the gate tool loop closure (skill-gate through the face).
    r9 = _by_id(lines, 9) or {}
    result9 = r9.get("result", {})
    text9 = result9.get("content", [{}])[0].get("text", "")
    if result9.get("isError"):
        fails.append("vector9: skill-gate call must not be an error: {0!r}".format(text9[:200]))
    else:
        body9 = {}
        try:
            body9 = json.loads(text9.split("\n", 1)[1] if "\n" in text9 else text9)
        except (ValueError, IndexError):
            pass
        if body9.get("schema") != "machine-gate/1" or \
                body9.get("skill_md5") != hashlib.md5(disk5).hexdigest():
            fails.append("vector9: gate-tool payload must carry machine-gate/1 "
                         "and the same disk md5 the meta carries")

    # Vector 10: the B-4 split-audit argument pass-through - the MCP face
    # must answer the same exit code and the same JSON payload as the
    # direct CLI run of the same argv over the same fixture.
    if rc10 != 0:
        fails.append("vector10: server session rc {0}: {1}".format(
            rc10, err10[-400:]))
    r10 = _by_id(lines10, 10) or {}
    result10 = r10.get("result", {})
    text10 = result10.get("content", [{}])[0].get("text", "")
    exit_line10 = text10.split("\n", 1)[0] if text10 else ""
    body10 = {}
    try:
        body10 = json.loads(text10.split("\n", 1)[1]) if "\n" in text10 else {}
    except ValueError:
        fails.append("vector10: MCP text does not carry a JSON payload: {0!r}"
                     .format(text10[:200]))
    proc10 = subprocess.run(
        [sys.executable, "-I", "-X", "utf8", "-B", CLI,
         "--action", "split-audit", "--boundary", "set",
         "--target", spl_orig,
         "--orig", spl_orig, "--leaves", spl_leaf,
         "--order-txt", spl_order, "--coqproject", spl_coq,
         "--equiv-pins", spl_pins],
        stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
        cwd=REPO, timeout=120)
    cli_body10 = {}
    try:
        cli_body10 = json.loads(proc10.stdout.decode("utf-8", errors="replace"))
    except ValueError:
        fails.append("vector10: direct CLI stdout is not one JSON payload")
    if exit_line10 != "exit code: {0}".format(proc10.returncode):
        fails.append("vector10: MCP exit line {0!r} != CLI rc {1}".format(
            exit_line10, proc10.returncode))
    if body10 != cli_body10:
        fails.append("vector10: MCP payload != direct CLI payload (the "
                     "argument set drifted in forwarding)")
    if body10 and body10.get("hard_reds") != []:
        fails.append("vector10: the clean fixture must read hard_reds == [], "
                     "got {0!r}".format(body10.get("hard_reds")))
    reg10 = body10.get("registry") or {}
    if reg10.get("order_files") != 1 or reg10.get("coqproject_files") != 1:
        fails.append("vector10: registry counts must prove the book "
                     "forwarding, got {0!r}".format(reg10))

    # Vector 11: the model_md5 follow-the-bytes contract over a private
    # fixture home - the pin equals the fixture model file's disk md5 and
    # moves when the bytes move (no static hardcoded md5 passes).
    mod11 = None
    try:
        spec11 = importlib.util.spec_from_file_location(
            "mcp_server_t_mcp_heavy_gate", SERVER)
        mod11 = importlib.util.module_from_spec(spec11)
        spec11.loader.exec_module(mod11)
    except Exception as exc:  # noqa: BLE001 - the load failure is the red
        fails.append("vector11: mcp_server module load failed: {0}".format(exc))
    if mod11 is not None:
        home11 = tempfile.mkdtemp(prefix="t_mcp_heavy_gate_mdl_")
        saved_home11 = os.environ.get(mod11.HOME_ENV)
        try:
            skill_dir11 = os.path.join(home11, "skills", "cw-leafification")
            os.makedirs(skill_dir11)
            with open(os.path.join(skill_dir11, "SKILL.md"), "w",
                      encoding="utf-8", newline="\n") as handle:
                handle.write("# fixture body for the model pin vector\n")
            model_rel = dict(mod11.SKILL_MACHINE_GATE_MODEL_FILES)["heavy_route"]
            model_path = os.path.join(home11, model_rel)
            os.makedirs(os.path.dirname(model_path))
            with open(model_path, "wb") as handle:
                handle.write(b"Theorem v11_a : True.\n")
            os.environ[mod11.HOME_ENV] = home11

            def _model_pin():
                resp = mod11._face_skills_get(911, {"name": "cw-leafification"})
                gate = ((((resp or {}).get("result", {})).get("_meta", {}))
                        or {}).get("machine_gate", {})
                return (gate.get("model_md5") or {}).get("heavy_route")

            with open(model_path, "rb") as handle:
                md5_a = hashlib.md5(handle.read()).hexdigest()
            pin_a = _model_pin()
            if pin_a != md5_a:
                fails.append("vector11: model_md5 pin {0!r} != fixture disk "
                             "md5 {1!r}".format(pin_a, md5_a))
            with open(model_path, "wb") as handle:
                handle.write(b"Theorem v11_b : True.\nProof. exact I. Qed.\n")
            with open(model_path, "rb") as handle:
                md5_b = hashlib.md5(handle.read()).hexdigest()
            pin_b = _model_pin()
            if pin_b != md5_b or pin_b == md5_a:
                fails.append("vector11: the pin must move with the bytes "
                             "(pin {0!r}, disk {1!r}, previous {2!r})"
                             .format(pin_b, md5_b, md5_a))
        finally:
            if saved_home11 is None:
                os.environ.pop(mod11.HOME_ENV, None)
            else:
                os.environ[mod11.HOME_ENV] = saved_home11
            shutil.rmtree(home11, ignore_errors=True)

    shutil.rmtree(spl_root, ignore_errors=True)
    if fails:
        for line in fails:
            sys.stderr.write("T-MCP-HEAVY-GATE FAIL {0}\n".format(line))
        return 1
    sys.stdout.write(
        "T-MCP-HEAVY-GATE PASS (11 vectors green: roster face, boundary "
        "refusal, enum guard, D-b text and md5 pair, machine-gate/2 spec "
        "and ticket pins, joint rules, empty rules, meta=None key set, "
        "gate-tool closure, split-audit pass-through, model pin "
        "follow-the-bytes)\n"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
