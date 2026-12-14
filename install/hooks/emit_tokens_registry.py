# -*- coding: utf-8 -*-
# Registry emitter for tokens.json (install/hooks seat, 2026-12-12).
# Joins the merged decision (tokens-hooks-decision.json) with the round3 routing
# atoms (routing.jsonl) into the runtime token registry consumed by rwf_live_hook.py.
# Pure stdlib, zero network, fail-loud, selftest built in. ASCII filename.
# Run: python -I emit_tokens_registry.py            (write tokens.json)
#      python -I emit_tokens_registry.py --selftest (check only, rc0 expected)

import hashlib
import json
import os
import re
import sys

HOOKS_DIR = os.path.dirname(os.path.abspath(__file__))
DECISION_PATH = os.path.join(HOOKS_DIR, "tokens-hooks-decision.json")
REGISTRY_PATH = os.path.join(HOOKS_DIR, "tokens.json")
# md5-pinned in-repo copy of the routing atoms (fullrepair-20261213,
# path-law v0.6(3)): the machine-pinned absolute corpus path was a
# hosted-environment landmine (the skill_query 90fac64 incident class).
# The copy lives at install/hooks/atoms/routing.jsonl, resolved from this
# script's own location so any checkout reads its committed bytes; the
# upstream corpus location is recorded as data provenance only (never a
# resolved code path).  Pin: basis.routing_atoms_md5.
ROUTING_ATOMS_REL = "atoms/routing.jsonl"
ATOMS_PATH = os.path.join(HOOKS_DIR, *ROUTING_ATOMS_REL.split("/"))
ATOMS_UPSTREAM = ("D:/ComplexAnalysis/attn/任务协调系统/"
                  "round3-语料库-20261212/atoms/routing.jsonl")

CASCADE = ["intake", "zeroth", "channel"]
BLAST_CAP = 16

ZEROOTH_GATES = [
    "gate 1 skill load: load the lane skills listed on the token card "
    "(heavy-family prompts also load cw-heavy-piece-joint)",
    "gate 2 card search: search the card library root "
    "C:/Users/Live/.zcode/cli/memories/projects/attn-02af0b93b49c9dc1/memory/ "
    "for the cards named by the task order",
    "gate 3 named-path read: read the named paths in full (criteria tables / "
    "routing atoms / full text of every file to be changed)",
    "gate 4 first-reply declaration: the first reply must declare 'zeroth step: "
    "skills loaded + cards read' typed (skillsLoaded/cardsRead/standards); "
    "empty = scrap order, mechanical reject and redispatch",
]

STAMP_FLAGS = [
    {
        "flag": "task-without-intake",
        "strength": "block",
        "rule": "missing typed zeroth declaration -> mechanical reject of the "
                "task order (fail-closed on missing declaration; fail-open on "
                "hook error); no human stamp by design - rejection is "
                "idempotent, re-declare and re-send",
    },
    {
        "flag": "prm-zero-tolerance-seed-hit",
        "strength": "block",
        "rule": "zero-tolerance seed hit (false_green family) -> mechanical "
                "reject of that acceptance/ledger row; no human stamp by "
                "design - correction lines append, history is never rewritten",
    },
    {
        "flag": "escalation-class-channel-without-human-stamp",
        "strength": "warn",
        "rule": "unstamped escalation-class launch -> WARN line only (channel "
                "+ payload class echo); the decision marks no block-class "
                "stamp requirement; true block subclass = irreversible-write "
                "face (protected-branch push / runner restart / in-use "
                "runtime migration) registered as a candidate hook-point "
                "ticket, not merged into this point",
    },
]

INTAKE_TOOL = "mcp__rocqwash__task_intake"
INTAKE_NOTE = ("task_intake face is the Phase-2 thin engine, pending on the "
               "dispatcher side (mu-gap-verdict-20261210, round3 corpus "
               "section); until the face lands, keep the typed declaration in "
               "the first reply and route through the dispatcher seat")


def fail(msg):
    sys.stderr.write("FAIL: %s\n" % msg)
    sys.exit(1)


def load_decision():
    with open(DECISION_PATH, "r", encoding="utf-8") as fh:
        return json.load(fh)


def load_atoms():
    """Load the pinned routing atoms copy; returns (atoms, md5_hex).

    The md5 rides the emitted basis (routing_atoms_md5) so any drift of
    the in-repo copy against the emitted registry is caught by --selftest
    (on-disk tokens.json must equal the decision+atoms join)."""
    raw = b""
    atoms = {}
    with open(ATOMS_PATH, "rb") as fh:
        raw = fh.read()
    for line in raw.decode("utf-8").splitlines():
        line = line.strip()
        if not line:
            continue
        row = json.loads(line)
        atoms[row["id"]] = row
    digest = hashlib.md5(raw).hexdigest()
    return atoms, digest


def parse_atom_ids(subgraph):
    return sorted(set(re.findall(r"RT-\d+", subgraph)))


def parse_steps(criteria_lines):
    for line in criteria_lines:
        if line.startswith("C-blast:"):
            hit = re.search(r"(\d+)\s*<=", line)
            if hit:
                return int(hit.group(1))
    fail("no C-blast step count found in decision criteria_lines")


def card_from_atoms(atom_ids, atoms):
    parts = []
    for aid in atom_ids:
        row = atoms.get(aid)
        if row is None:
            fail("routing atom missing on disk: %s" % aid)
        parts.append({
            "id": aid,
            "title": row["title"],
            "symptoms": row["symptoms"],
            "skills": row["skills"],
            "mcp_tools": row["mcp_tools"],
            "summary": row["summary"],
        })
    return parts


def build_registry(decision, atoms, atoms_md5):
    units = []
    parents = {}
    for entry in decision["tokens"]:
        parent = entry["parent"]
        unit = {
            "token": entry["token"],
            "kind": "unit",
            "subgraph": entry["subgraph"],
            "parent": parent,
            "atoms": parse_atom_ids(entry["subgraph"]),
            "steps": parse_steps(entry["criteria_lines"]),
            "blast_cap": BLAST_CAP,
            "cascade": list(CASCADE),
            "card": card_from_atoms(parse_atom_ids(entry["subgraph"]), atoms),
            "criteria_lines": entry["criteria_lines"],
        }
        units.append(unit)
        if parent != "root":
            parents.setdefault(parent, []).append(unit)

    # Route faces: parent names referenced by accepted units but themselves
    # rejected as leaf units (recorded in the adjudication, same price as
    # accept forms). Kept in the registry so the hook can answer with a
    # routing pointer instead of an unknown-token warn.
    accepted_names = {u["token"] for u in units}
    for name in sorted(parents):
        if name in accepted_names:
            continue
        children = parents[name]
        atom_ids = sorted({a for c in children for a in c["atoms"]})
        steps = sum(c["steps"] for c in children)
        units.append({
            "token": name,
            "kind": "route_face",
            "subgraph": "+".join(atom_ids),
            "parent": "root",
            "atoms": atom_ids,
            "steps": steps,
            "blast_cap": BLAST_CAP,
            "cascade": list(CASCADE),
            "card": card_from_atoms(atom_ids, atoms),
            "children": [c["token"] for c in children],
            "criteria_lines": [
                "route face only - the leaf form was rejected: FAIL C-blast "
                "(%d > %d) -> forced split into %s"
                % (steps, BLAST_CAP, ", ".join(sorted(c["token"] for c in children))),
                "verdict: REJECT as leaf (recorded, same price as accept "
                "forms); children ACCEPT",
            ],
        })

    hook_points = []
    for entry in decision["hooks"]:
        action = ""
        downgrade = ""
        for line in entry["criteria_lines"]:
            if line.startswith("action:"):
                action = line[len("action:"):].strip()
            if line.startswith("downgrade-action:"):
                downgrade = line[len("downgrade-action:"):].strip()
        hook_points.append({
            "point": entry["point"],
            "strength": entry["strength"],
            "action": action,
            "downgrade_action": downgrade,
            "criteria_lines": entry["criteria_lines"],
        })

    return {
        "schema": "rwf-live-tokens-1",
        "generated": "2026-12-13",
        "basis": {
            "decision_file": "tokens-hooks-decision.json",
            "decision_present": True,
            "degraded_basis": False,
            # Repo-relative pinned copy (path-law v0.6(3), fullrepair-
            # 20261213): consumers resolve it against install/hooks/;
            # the upstream corpus path is data provenance, not a code
            # path; the md5 pins the exact copy bytes.
            "routing_atoms": ROUTING_ATOMS_REL,
            "routing_atoms_md5": atoms_md5,
            "routing_atoms_upstream": ATOMS_UPSTREAM,
            "atom_count": len(atoms),
            "derivations": [
                "derivation-token-tree.md",
                "derivation-hook-strength.md",
                "derivation-cost-model.md",
                "ADJUDICATION-tokens-hooks.md",
            ],
        },
        "blast_cap": BLAST_CAP,
        "tokens": units,
        "hook_points": hook_points,
        "stamp_flags": STAMP_FLAGS,
        "zeroth_gates": ZEROOTH_GATES,
        "intake": {"tool": INTAKE_TOOL, "note": INTAKE_NOTE},
        "card_root": ("C:/Users/Live/.zcode/cli/memories/projects/"
                      "attn-02af0b93b49c9dc1/memory/"),
    }


def check_registry(reg, decision, atoms, atoms_md5):
    accepted = [t for t in reg["tokens"] if t["kind"] == "unit"]
    faces = [t for t in reg["tokens"] if t["kind"] == "route_face"]
    if len(accepted) != len(decision["tokens"]):
        fail("unit count %d != decision token count %d"
             % (len(accepted), len(decision["tokens"])))
    if len(atoms) != 8:
        fail("routing atom count %d != 8" % len(atoms))
    if reg["basis"]["routing_atoms_md5"] != atoms_md5:
        fail("basis routing_atoms_md5 %s != loaded copy digest %s"
             % (reg["basis"]["routing_atoms_md5"], atoms_md5))
    if reg["basis"]["routing_atoms"] != ROUTING_ATOMS_REL:
        fail("basis routing_atoms must be the repo-relative pin %r, got %r"
             % (ROUTING_ATOMS_REL, reg["basis"]["routing_atoms"]))
    covered = set()
    for t in accepted:
        if t["cascade"] != CASCADE:
            fail("cascade mismatch on %s" % t["token"])
        covered.update(t["atoms"])
        if not t["card"]:
            fail("empty card on %s" % t["token"])
    if covered != set(atoms.keys()):
        fail("atom coverage broken: covered=%s all=%s"
             % (sorted(covered), sorted(atoms)))
    if [f["token"] for f in faces] != ["#heavy"]:
        fail("route face set unexpected: %s" % [f["token"] for f in faces])
    heavy = faces[0]
    if heavy["steps"] <= heavy["blast_cap"]:
        fail("route face must exceed the cap to exist: %d" % heavy["steps"])
    if sorted(heavy["children"]) != ["#heavy-build", "#heavy-plan",
                                     "#heavy-verify"]:
        fail("route face children unexpected: %s" % heavy["children"])
    expect_strength = {
        "index-staleness-at-session-start": "warn",
        "task-without-intake": "block",
        "token-unknown-or-misspelled": "warn",
        "escalation-class-channel-without-human-stamp": "warn",
        "prm-zero-tolerance-seed-hit": "block",
    }
    got_strength = {p["point"]: p["strength"] for p in reg["hook_points"]}
    if got_strength != expect_strength:
        fail("hook point strengths drifted: %s" % got_strength)
    if len(reg["stamp_flags"]) != 3:
        fail("stamp flag count %d != 3" % len(reg["stamp_flags"]))
    if reg["basis"]["degraded_basis"] is not False:
        fail("decision file is present, degraded_basis must be false")


def selftest():
    decision = load_decision()
    atoms, atoms_md5 = load_atoms()
    reg = build_registry(decision, atoms, atoms_md5)
    check_registry(reg, decision, atoms, atoms_md5)
    on_disk = None
    if os.path.exists(REGISTRY_PATH):
        with open(REGISTRY_PATH, "r", encoding="utf-8") as fh:
            on_disk = json.load(fh)
    if on_disk is not None:
        if on_disk != reg:
            fail("tokens.json on disk drifted from decision+atoms join")
        print("selftest: on-disk tokens.json equals decision+atoms join")
    else:
        print("selftest: tokens.json not written yet (emit first)")
    print("selftest: registry=%d units + %d route faces, hook_points=%d "
          "(block=%d warn=%d), atoms covered=%d, cascade=%s"
          % (len([t for t in reg["tokens"] if t["kind"] == "unit"]),
             len([t for t in reg["tokens"] if t["kind"] == "route_face"]),
             len(reg["hook_points"]),
             len([p for p in reg["hook_points"] if p["strength"] == "block"]),
             len([p for p in reg["hook_points"] if p["strength"] == "warn"]),
             len(atoms), "/".join(CASCADE)))
    print("EMIT-REGISTRY-SELFTEST-OK")
    return 0


def main():
    if "--selftest" in sys.argv:
        return selftest()
    decision = load_decision()
    atoms, atoms_md5 = load_atoms()
    reg = build_registry(decision, atoms, atoms_md5)
    check_registry(reg, decision, atoms, atoms_md5)
    with open(REGISTRY_PATH, "w", encoding="utf-8") as fh:
        json.dump(reg, fh, ensure_ascii=False, indent=2, sort_keys=False)
        fh.write("\n")
    print("wrote %s (%d bytes)"
          % (REGISTRY_PATH, os.path.getsize(REGISTRY_PATH)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
