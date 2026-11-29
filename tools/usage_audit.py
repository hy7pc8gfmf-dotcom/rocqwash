#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""usage_audit.py - the sticky-consumption auditor for MCP word-faces in
receipts and workflow markdown (check-only).

Purpose.  One read-only audit of how a dispatched session's receipt or
  workflow markdown actually consumed the MCP faces: the dispatch
  protocol's three execution laws (skills/cw-dispatch-protocol/SKILL.md)
  require in-session live fire to go through `mcp__rocqwash__<face>`
  word-faces (law 1), honest not-applicable registration in a receipt
  section when a face cannot serve (law 2, the section marker), and the
  selftest exemption (law 3, out of this scanner's scope).  The audit
  extracts every word-face hit, counts the not-applicable registration
  sections, classifies every hit against the live roster (the AST of
  tools/mcp_server.py TOOL_SPECS joined with docs/census-tools.json),
  renders the six-scenario coverage report (scenario groups A-F, each a
  frozen set of roster faces; per group the hit faces and the missing
  faces), and checks the stickiness four propositions (the ledger-line
  facts: an exp_append line present, the exp_append token present, the
  actor value recorded, the batch value recorded).  Unknown faces (hits
  outside the live roster), stale scenario-table names, and unreadable
  scan files are loud RED rows in the report - never a silent skip.

Interface.  python3 -I tools/usage_audit.py --scan PATH [--repo DIR]
  [--json OUT] | --selftest.  --scan is one receipt/workflow .md file or
  a directory whose direct *.md files are scanned in sorted order.  The
  report (schema rocqwash-usage-audit/1, sort_keys) prints to stdout,
  optionally mirrored to the caller-owned --json path; nothing else is
  ever written.

Dependencies.  Python 3 stdlib only; the live roster is read by AST
  parse of tools/mcp_server.py and a JSON read of docs/census-tools.json
  under --repo; zero network, zero subprocesses.

Exit-codes.  0 = report produced (RED rows ride inside the report);
  1 = the --scan object does not exist; 9 = a path is missing (the
  --repo root, or the roster sources under it) - fail-loud, never a
  guessed empty roster.

Evidence.  --selftest V1..V6 over throwaway temp fixtures (the hit
  form, the not-applicable-registered form, the zero-hit form, the
  unknown-face RED row, the rc-1 missing scan object, the rc-9 missing
  repo path); every vector asserts a first-hand return code or report
  field.
"""

import argparse
import ast
import io
import json
import os
import re
import shutil
import sys
import tempfile

SCHEMA = "rocqwash-usage-audit/1"

# The MCP word-face: mcp__rocqwash__<face_name>, face names lowercase
# snake_case over the roster.
FACE_RX = re.compile(r"mcp__rocqwash__([a-z0-9_]+)")

# Law 2's registration section marker (the receipt section header).
NOT_APPLICABLE_RX = re.compile(r"\u3010\u4e0d\u9002\u7528\u767b\u8bb0\u3011")

# Per-face evidence references are capped to keep the report bounded; the
# remainder rides the honest "more" count, never dropped silently.
EVIDENCE_CAP = 8

# The frozen six-scenario consumption table (scenario groups A-F).  Each
# group is one consumption scenario of the dispatch discipline system and
# lists the roster faces a receipt is expected to name for it; the table
# is validated against the live roster on every run and a stale name is
# a RED row (fail-loud), so the table re-freezes with the roster in the
# same round, exactly the EXPECTED_TOOLS freeze discipline.
SCENARIO_GROUPS = (
    ("A", "roster-state audit (the roster/index faces)",
     ("capability_index", "registry_audit")),
    ("B", "tree-census audit (the tree and ratchet faces)",
     ("tree_audit", "capability_ratchet")),
    ("C", "ledger bookkeeping (the ledger-line faces)",
     ("exp_append", "ledger_sync")),
    ("D", "verdict judgment (the verdict faces)",
     ("sweep_verdict", "verdict_diff")),
    ("E", "dispatch plan audit (the selection and resync faces)",
     ("select_audit", "roster_resync")),
    ("F", "network ops diagnosis (the net-diagnosis face, repin mode)",
     ("net_diag",)),
)

# The stickiness four propositions: the ledger-line facts a compliant
# receipt carries (the exp_append bookkeeping row with its actor and
# batch values).  Each proposition is a mechanical word-face fact with
# file:line evidence, judged by the reader, never auto-excused.
STICKINESS_PROPS = (
    ("p1_ledger_line", "a ledger line carries exp_append together with "
     "actor or batch"),
    ("p2_exp_append", "the exp_append face token is named"),
    ("p3_actor", "the actor value is recorded (actor= / actor:)"),
    ("p4_batch", "the batch value is recorded (batch= / batch:)"),
)


def _load_roster(repo):
    """The live roster from the two sources under repo: the AST of
    TOOL_SPECS in tools/mcp_server.py and the census file names in
    docs/census-tools.json.  A missing source is a loud failure (exit
    9 upstream), never a guessed empty roster."""
    mcp_rel = os.path.join("tools", "mcp_server.py")
    census_rel = os.path.join("docs", "census-tools.json")
    mcp_path = os.path.join(repo, mcp_rel)
    census_path = os.path.join(repo, census_rel)
    for path, rel in ((mcp_path, mcp_rel), (census_path, census_rel)):
        if not os.path.isfile(path):
            raise MissingPath("missing roster source: %s" % rel)
    with io.open(mcp_path, "r", encoding="utf-8") as fh:
        tree = ast.parse(fh.read())
    specs = []
    for node in tree.body:
        if isinstance(node, ast.Assign) and any(
                isinstance(t, ast.Name) and t.id == "TOOL_SPECS"
                for t in node.targets):
            for elt in node.value.elts:
                if not isinstance(elt, ast.Dict) or not elt.keys:
                    continue
                for key, val in zip(elt.keys, elt.values):
                    if getattr(key, "value", None) == "name" \
                            and isinstance(getattr(val, "value", None),
                                           str):
                        specs.append(val.value)
                        break
    if not specs:
        raise MissingPath("no TOOL_SPECS names parsed from %s" % mcp_rel)
    with io.open(census_path, "r", encoding="utf-8") as fh:
        census = json.load(fh)
    files = census.get("files")
    if not isinstance(files, list) or not files:
        raise MissingPath("no files roster in %s" % census_rel)
    census_names = []
    for entry in files:
        name = entry.get("name") if isinstance(entry, dict) else None
        if isinstance(name, str) and name.endswith(".py"):
            census_names.append(name[:-3])
    if not census_names:
        raise MissingPath("no census .py names in %s" % census_rel)
    return {
        "tool_specs": sorted(set(specs)),
        "census": sorted(set(census_names)),
        "union": sorted(set(specs) | set(census_names)),
    }


class MissingPath(Exception):
    """A required path does not exist (exit 9; fail-loud, never guessed)."""


class MissingScan(Exception):
    """The --scan object does not exist (exit 1)."""


def _scan_inputs(scan_path):
    """The --scan object -> the sorted list of .md file paths.  A file is
    taken as-is; a directory contributes its direct *.md files; anything
    else, or a missing object, is MissingScan (exit 1)."""
    if os.path.isfile(scan_path):
        return [scan_path]
    if os.path.isdir(scan_path):
        names = sorted(n for n in os.listdir(scan_path)
                       if n.endswith(".md"))
        return [os.path.join(scan_path, n) for n in names]
    raise MissingScan("scan object not found: %s" % scan_path)


def _scan_file(path):
    """One file -> {refs: {face: [file:line...]}, faces: {face: count},
    total, nap_sections: [line...], unreadable: reason-or-None}.  The
    scan is line-mechanical; an undecodable file is a loud fact on the
    report, never a silent skip."""
    refs = {}
    counts = {}
    total = 0
    nap_lines = []
    unreadable = None
    try:
        with io.open(path, "r", encoding="utf-8") as fh:
            lines = fh.read().split("\n")
    except (UnicodeDecodeError, OSError) as exc:
        return {"refs": {}, "faces": {}, "total": 0, "nap_sections": [],
                "unreadable": "%s" % exc}
    for i, line in enumerate(lines, 1):
        for m in FACE_RX.finditer(line):
            face = m.group(1)
            total += 1
            counts[face] = counts.get(face, 0) + 1
            refs.setdefault(face, []).append("%s:%d" % (path, i))
        if NOT_APPLICABLE_RX.search(line):
            nap_lines.append(i)
    return {"refs": refs, "faces": counts, "total": total,
            "nap_sections": nap_lines, "unreadable": unreadable}


def _evidence(refs):
    """Bounded evidence: up to EVIDENCE_CAP references plus an honest
    more-count."""
    if len(refs) <= EVIDENCE_CAP:
        return {"lines": refs, "more": 0}
    return {"lines": refs[:EVIDENCE_CAP], "more": len(refs) - EVIDENCE_CAP}


def run_audit(scan_path, repo):
    """One audit over the --scan object against the --repo roster -> the
    finalized report dict.  No printing, no writing - pure read; the
    word-face, section, and proposition facts are collected in one pass
    per file."""
    repo = os.path.abspath(repo)
    if not os.path.isdir(repo):
        raise MissingPath("repo root not found: %s" % repo)
    roster = _load_roster(repo)
    files = _scan_inputs(scan_path)
    hits = {}
    hit_refs = {}
    nap_files = 0
    nap_lines = []
    unreadable = []
    exp_refs = []
    actor_refs = []
    batch_refs = []
    ledger_refs = []
    total = 0
    for path in files:
        res = _scan_file(path)
        if res["unreadable"]:
            unreadable.append({"file": path, "reason": res["unreadable"]})
            continue
        for face, n in res["faces"].items():
            hits[face] = hits.get(face, 0) + n
            hit_refs.setdefault(face, []).extend(res["refs"][face])
        if res["nap_sections"]:
            nap_files += 1
            nap_lines.extend("%s:%d" % (path, ln)
                             for ln in res["nap_sections"])
        total += res["total"]
        with io.open(path, "r", encoding="utf-8") as fh:
            lines = fh.read().split("\n")
        for i, line in enumerate(lines, 1):
            low = line.lower()
            if "exp_append" in low:
                exp_refs.append("%s:%d" % (path, i))
            if re.search(r"actor\s*[=:]", low):
                actor_refs.append("%s:%d" % (path, i))
            if re.search(r"batch\s*[=:]", low):
                batch_refs.append("%s:%d" % (path, i))
            if "exp_append" in low and ("actor" in low or "batch" in low):
                ledger_refs.append("%s:%d" % (path, i))
    live = set(roster["union"])
    known = {f: n for f, n in hits.items() if f in live}
    unknown = sorted(f for f in hits if f not in live)
    red = []
    for f in unknown:
        red.append("RED unknown face: mcp__rocqwash__%s is not in the "
                   "live roster (%d faces)" % (f, len(live)))
    # scenario coverage: per frozen group, the hit faces and the missing
    # faces; a stale scenario name is a RED row, never a silent drop.
    scenarios = {}
    for sid, label, faces in SCENARIO_GROUPS:
        stale = sorted(f for f in faces if f not in live)
        for f in stale:
            red.append("RED scenario-table stale: group %s names %s, "
                       "absent from the live roster (%d faces)"
                       % (sid, f, len(live)))
        hit = sorted(f for f in faces if f in known)
        missing = sorted(f for f in faces if f not in known)
        scenarios[sid] = {"label": label, "faces": list(faces),
                          "hit": hit, "missing": missing}
    # stickiness four propositions over the whole scanned text
    props = {}
    prop_refs = {
        "p1_ledger_line": ledger_refs,
        "p2_exp_append": exp_refs,
        "p3_actor": actor_refs,
        "p4_batch": batch_refs,
    }
    for pid, desc in STICKINESS_PROPS:
        props[pid] = {"description": desc,
                      "present": bool(prop_refs[pid]),
                      "evidence": _evidence(prop_refs[pid])}
    # verdict: the mechanical consumption verdict, unknown-face first
    # (fail-loud outranks), then hit, registered not-applicable, zero-hit
    if unknown:
        verdict = "UNKNOWN-FACE"
    elif known:
        verdict = "CONSUMED"
    elif nap_lines:
        verdict = "REGISTERED-NOT-APPLICABLE"
    else:
        verdict = "ZERO-HIT"
    if unreadable:
        red.append("RED unreadable scan files: %d (%s)"
                   % (len(unreadable),
                      ", ".join(u["file"] for u in unreadable[:3])))
    refs_out = {}
    for face in sorted(hits):
        refs_out[face] = _evidence(hit_refs[face])
    report = {
        "schema": SCHEMA,
        "scan": {"path": os.path.abspath(scan_path),
                 "files_scanned": len(files),
                 "wordface_hits_total": total,
                 "faces_hit_count": len(hits)},
        "hits": {"faces": dict(sorted(hits.items())),
                 "evidence": refs_out},
        "unknown_faces": unknown,
        "not_applicable": {"sections": len(nap_lines),
                           "files_with_section": nap_files,
                           "evidence": _evidence(nap_lines)},
        "roster": {"tool_specs": len(roster["tool_specs"]),
                   "census_files": len(roster["census"]),
                   "union": len(roster["union"]),
                   "sources": ["tools/mcp_server.py TOOL_SPECS (AST)",
                               "docs/census-tools.json files"]},
        "scenarios": scenarios,
        "stickiness": props,
        "red": red,
        "unreadable": unreadable,
        "verdict": verdict,
    }
    return report


def emit(report):
    """Print the report face: one JSON object (sort_keys).  Nothing else
    is ever printed."""
    print(json.dumps(report, indent=2, sort_keys=True))


# ---- selftest (temp fixtures; zero repo writes) ----

def _w(root, rel, text):
    path = os.path.join(root, rel)
    d = os.path.dirname(path)
    if d and not os.path.isdir(d):
        os.makedirs(d)
    with io.open(path, "w", encoding="utf-8", newline="") as fh:
        fh.write(text)


def _fixture_repo(root):
    """A minimal repo whose roster sources carry exactly the scenario
    table's names (the AST needs only the module-level assigns)."""
    names = ["capability_index", "exp_append", "ledger_sync",
             "registry_audit", "roster_resync", "select_audit",
             "sweep_verdict", "tree_audit", "verdict_diff",
             "capability_ratchet", "net_diag"]
    specs = "".join('    {"name": "%s"},\n' % n for n in names)
    _w(root, "tools/mcp_server.py",
       "SELFTEST_ROSTER_COUNT = %d\nTOOL_SPECS = [\n%s]\n"
       % (len(names), specs))
    _w(root, "docs/census-tools.json",
       json.dumps({"meta": {"py_files_censused": len(names)},
                   "files": [{"name": n + ".py"} for n in names]},
                  sort_keys=True) + "\n")


def _check(desc, cond, detail=""):
    line = "[%s] %s%s" % ("PASS" if cond else "FAIL", desc,
                          "" if cond else " (%s)" % detail)
    print(line)
    return cond


def selftest():
    """V1..V6 over throwaway fixtures; rc 0 iff every vector holds."""
    results = []
    base = tempfile.mkdtemp(prefix="usage-audit-selftest-")
    try:
        # V1 hit form: real roster faces named as word-faces, the
        # ledger-line facts present -> rc 0, CONSUMED, groups B/C/F hit,
        # all four propositions present.
        root = os.path.join(base, "v1")
        os.makedirs(root)
        _fixture_repo(root)
        rc_dir = os.path.join(root, "receipts")
        os.makedirs(rc_dir)
        _w(rc_dir, "receipt-a.md",
           "# receipt A\n\n"
           "first: mcp__rocqwash__tree_audit --root .\n"
           "then: mcp__rocqwash__exp_append --tool tree_audit "
           "--points 'x' --actor desk-1 --batch wave9\n"
           "ledger row: exp_append actor=desk-1 batch=wave9\n"
           "net gate: mcp__rocqwash__net_diag --action repin "
           "--target-ip 127.0.0.1\n")
        rep = run_audit(rc_dir, root)
        ok = (rep["verdict"] == "CONSUMED"
              and rep["hits"]["faces"].get("tree_audit") == 1
              and rep["hits"]["faces"].get("exp_append") == 1
              and rep["scenarios"]["C"]["hit"] == ["exp_append"]
              and rep["scenarios"]["C"]["missing"] == ["ledger_sync"]
              and rep["scenarios"]["A"]["hit"] == []
              and rep["scenarios"]["A"]["missing"] ==
              ["capability_index", "registry_audit"]
              and rep["scenarios"]["F"]["hit"] == ["net_diag"]
              and rep["scenarios"]["F"]["missing"] == []
              and all(rep["stickiness"][p]["present"] for p, _ in
                      STICKINESS_PROPS)
              and not rep["unknown_faces"] and not rep["red"])
        results.append(_check("V1 hit form", ok,
                              json.dumps(rep["verdict"])))
        # V2 not-applicable-registered form: no word-face at all, the
        # law-2 section present -> rc 0, REGISTERED-NOT-APPLICABLE.
        root = os.path.join(base, "v2")
        os.makedirs(root)
        _fixture_repo(root)
        rc_dir = os.path.join(root, "receipts")
        os.makedirs(rc_dir)
        _w(rc_dir, "receipt-b.md",
           "# receipt B\n\n"
           "\u3010\u4e0d\u9002\u7528\u767b\u8bb0\u3011\n"
           "MCP \u670d\u52a1 down\uff1b\u66ff\u4ee3\u5f62 CLI\u3002\n")
        rep = run_audit(rc_dir, root)
        ok = (rep["verdict"] == "REGISTERED-NOT-APPLICABLE"
              and rep["not_applicable"]["sections"] == 1
              and rep["hits"]["faces"] == {}
              and rep["scan"]["wordface_hits_total"] == 0)
        results.append(_check("V2 not-applicable form", ok,
                              json.dumps(rep["verdict"])))
        # V3 zero-hit form: neither word-faces nor the section -> rc 0,
        # ZERO-HIT (the loud zero, still a produced report).
        root = os.path.join(base, "v3")
        os.makedirs(root)
        _fixture_repo(root)
        rc_dir = os.path.join(root, "receipts")
        os.makedirs(rc_dir)
        _w(rc_dir, "receipt-c.md", "# receipt C\n\nplain text only\n")
        rep = run_audit(rc_dir, root)
        ok = (rep["verdict"] == "ZERO-HIT"
              and rep["not_applicable"]["sections"] == 0
              and rep["scan"]["wordface_hits_total"] == 0)
        results.append(_check("V3 zero-hit form", ok,
                              json.dumps(rep["verdict"])))
        # V4 unknown face: a word-face outside the live roster -> rc 0
        # with the UNKNOWN-FACE verdict and the RED row (fail-loud).
        root = os.path.join(base, "v4")
        os.makedirs(root)
        _fixture_repo(root)
        rc_dir = os.path.join(root, "receipts")
        os.makedirs(rc_dir)
        _w(rc_dir, "receipt-d.md",
           "called mcp__rocqwash__no_such_face once\n")
        rep = run_audit(rc_dir, root)
        ok = (rep["verdict"] == "UNKNOWN-FACE"
              and rep["unknown_faces"] == ["no_such_face"]
              and any("no_such_face" in r for r in rep["red"]))
        results.append(_check("V4 unknown face", ok,
                              json.dumps(rep["verdict"])))
        # V5 rc 1: the scan object does not exist.
        root = os.path.join(base, "v5")
        os.makedirs(root)
        _fixture_repo(root)
        try:
            run_audit(os.path.join(base, "v5", "nope.md"), root)
            rc = 0
        except MissingScan:
            rc = 1
        results.append(_check("V5 missing scan object rc 1", rc == 1,
                              "rc=%d" % rc))
        # V6 rc 9: the repo root (and its roster sources) is missing.
        try:
            run_audit(base, os.path.join(base, "no-such-repo"))
            rc = 0
        except MissingPath:
            rc = 9
        results.append(_check("V6 missing repo path rc 9", rc == 9,
                              "rc=%d" % rc))
    finally:
        shutil.rmtree(base, ignore_errors=True)
    fails = sum(1 for ok in results if not ok)
    print("USAGE-AUDIT-SELFTEST %s (%d vectors, %d FAIL)"
          % ("PASS" if fails == 0 else "FAIL", len(results), fails))
    return 0 if fails == 0 else 1


def main(argv=None):
    ap = argparse.ArgumentParser(
        description="sticky-consumption auditor for MCP word-faces in "
                    "receipts and workflow markdown (check-only)")
    ap.add_argument("--scan", default=None,
                    help="receipt/workflow .md file or directory to scan")
    ap.add_argument("--repo", default=".",
                    help="repository root supplying the live roster "
                         "(default: cwd)")
    ap.add_argument("--json", dest="json_out", default=None,
                    help="write the rocqwash-usage-audit/1 report to this "
                         "caller-owned path")
    ap.add_argument("--selftest", action="store_true",
                    help="run the embedded selftest vectors against temp "
                         "fixtures")
    args = ap.parse_args(argv)
    if args.selftest:
        return selftest()
    if not args.scan:
        ap.error("--scan is required unless --selftest")
    try:
        report = run_audit(args.scan, args.repo)
    except MissingScan as exc:
        sys.stderr.write("USAGE-AUDIT rc 1: %s\n" % exc)
        return 1
    except MissingPath as exc:
        sys.stderr.write("USAGE-AUDIT rc 9: %s\n" % exc)
        return 9
    emit(report)
    if args.json_out:
        with io.open(args.json_out, "w", encoding="utf-8") as fh:
            fh.write(json.dumps(report, indent=2, sort_keys=True) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
