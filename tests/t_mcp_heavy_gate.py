#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""t_mcp_heavy_gate.py - the skills_get machine-gate and heavy_piece_audit
boundary suite case (RW-UPG8-20261225 mount D, H-D1/H-D2/H-D3).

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
     the disk md5, gate_schema is machine-gate/1, hard_rules equal the
     six pinned cw-leafification codes, boundary_required is true, and
     gate_tool is {heavy_piece_audit, skill-gate}.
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

Zero network; the only child work is one stdio server session and one
in-repo script run for vector 9.
"""

import hashlib
import json
import os
import subprocess
import sys

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SERVER = os.path.join(REPO, "tools", "mcp_server.py")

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
    if gate5.get("gate_schema") != "machine-gate/1":
        fails.append("vector5: gate_schema must be machine-gate/1")
    if gate5.get("hard_rules") != EXPECTED_HARD_RULES_LEAF:
        fails.append("vector5: hard_rules drifted: {0!r}".format(gate5.get("hard_rules")))
    if gate5.get("boundary_required") is not True:
        fails.append("vector5: boundary_required must be true")
    if gate5.get("gate_tool") != {"name": "heavy_piece_audit", "action": "skill-gate"}:
        fails.append("vector5: gate_tool drifted: {0!r}".format(gate5.get("gate_tool")))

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

    if fails:
        for line in fails:
            sys.stderr.write("T-MCP-HEAVY-GATE FAIL {0}\n".format(line))
        return 1
    sys.stdout.write(
        "T-MCP-HEAVY-GATE PASS (9 vectors green: roster face, boundary "
        "refusal, enum guard, D-b text and md5 pair, joint rules, empty "
        "rules, meta=None key set, gate-tool closure)\n"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
