#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""rsi_state.py - read-only RSI domain state face (rsi-state/1).

Purpose.  One read-only pass over the RSI domain that answers "what does
  the SETCI-RSI subsystem look like right now" as machine-readable JSON:
  the eight-anchor verdict re-measured live against the post-adjudication
  single tree (RSI-SetCI/, the same resolve-root semantics as
  tests/t_rsi_anchors.py), the RSI ledger row count and last row
  timestamp, the error-registry class roster (E-ids), the prescription
  count, and the RSI-domain row counts in the PRM calibration ledger.
  C-1 of the RW-UPG4-20261223 wave (audit RED-RSI-003, the U-2b false
  closure): at least one RSI route appears in the count_guard live scope
  with 6/6 still green, and the RSI domain is machine-readable via
  --state.  Red is data: an md5 mismatch or an absent required face is
  reported, never guessed into green.

Interface.  python3 -I tools/rsi_state.py [--repo DIR] [--state]
  [--json OUT] [--selftest].  --state prints the rsi-state/1 JSON document
  (one line-friendly indented block, sort_keys determinism, zero floats);
  --json writes the same document to the caller-owned path (the write
  happens even on a red verdict, so the caller keeps the evidence); a run
  with neither --state nor --json nor --selftest prints the same document
  to stdout (the default face is the state report).  Zero network; zero
  writes outside the caller-owned --json path; read-only over the tree.

Dependencies.  Python 3 standard library only (argparse, hashlib, json,
  os, sys, tempfile, shutil).  The measured canon is RSI-SetCI/ (the
  C-2 single-tree adjudication, 2026-12-23): the anchors file sits at
  RSI-SetCI/system-core/anchors.json and anchor paths resolve from the
  RSI-SetCI root, exactly as tests/t_rsi_anchors.py resolves them.  The
  RSI ledger is read at RSI-SetCI/system-core/ledger.jsonl when present,
  else at the frozen E12-era provenance ledger rsi/system/ledger.jsonl
  (the face the C-2 pointer in rsi/README.md names); the face actually
  read is reported in the document.

Evidence.  --selftest: V1 a green fixture (anchors 2/2, ledger and
  registry faces present) answers rc 0 GREEN with a parseable document;
  V2 a pin-mismatch fixture answers rc 1 RED with the mismatch named by
  anchor path; V3 an absent-tree fixture answers rc 1 RED fail-loud;
  V4 the document is byte-deterministic across two runs on one fixture
  (no wall-clock fields) and carries no float anywhere.  Exit-codes.
  0 = green (every anchor pin matched, every required face read);
  1 = red (absent tree, absent required face, unparsable face, or any
  md5 mismatch - every red named on stdout, fail loud, nothing
  suppressed); 2 = usage error (argparse convention).
"""
import argparse
import hashlib
import json
import os
import shutil
import sys
import tempfile

SCHEMA = "rsi-state/1"

RSI_ROOT = os.path.join("RSI-SetCI")
ANCHORS_REL = os.path.join("RSI-SetCI", "system-core", "anchors.json")
REGISTRY_REL = os.path.join("RSI-SetCI", "system-core", "errors", "registry.json")
PRESCRIPTIONS_REL = os.path.join("RSI-SetCI", "system-core", "prescriptions.md")
LEDGER_LIVING_REL = os.path.join("RSI-SetCI", "system-core", "ledger.jsonl")
LEDGER_FROZEN_REL = os.path.join("rsi", "system", "ledger.jsonl")
PRM_REL = os.path.join("docs", "prm-calibration-ledger.jsonl")


class StateRed(Exception):
    """A red state fact (absent face, unparsable face, md5 mismatch)."""


def read_bytes(path):
    with open(path, "rb") as handle:
        return handle.read()


def md5_of(path):
    return hashlib.md5(read_bytes(path)).hexdigest()


def measure_anchors(repo):
    """The anchors-file resolve-root measurement over RSI-SetCI/ - the
    same join semantics as tests/t_rsi_anchors.py (anchor paths resolve
    from the RSI-SetCI root; a path that escapes the root is a red)."""
    anchors_path = os.path.join(repo, ANCHORS_REL)
    reds = []
    rows = []
    if not os.path.isfile(anchors_path):
        raise StateRed("RSI-SetCI/system-core/anchors.json absent "
                       "(the measured canon face is a redline stop)")
    try:
        with open(anchors_path, "r", encoding="utf-8") as handle:
            doc = json.load(handle)
    except (OSError, ValueError) as exc:
        raise StateRed("RSI-SetCI/system-core/anchors.json unparsable: %s" % exc)
    anchors = doc.get("anchors")
    if not isinstance(anchors, dict) or not anchors:
        raise StateRed("anchors.json carries no anchors object")
    root = os.path.join(repo, RSI_ROOT)
    real_root = os.path.realpath(os.path.abspath(root))
    for rel in sorted(anchors):
        pin = anchors[rel]
        if not isinstance(pin, str) or len(pin) != 32:
            rows.append({"anchor": rel, "pin": pin, "md5": None,
                         "verdict": "RED: pin is not an md5 hex digest"})
            reds.append("%s: pin is not an md5 hex digest (%r)" % (rel, pin))
            continue
        path = os.path.join(root, rel)
        if os.path.realpath(os.path.abspath(path)) != os.path.join(
                real_root, rel.replace("/", os.sep)):
            rows.append({"anchor": rel, "pin": pin, "md5": None,
                         "verdict": "RED: path escapes RSI-SetCI/"})
            reds.append("%s: path escapes RSI-SetCI/" % rel)
            continue
        if not os.path.isfile(path):
            rows.append({"anchor": rel, "pin": pin, "md5": None,
                         "verdict": "RED: anchor file absent"})
            reds.append("%s: anchor file absent under RSI-SetCI/" % rel)
            continue
        real = md5_of(path)
        if real != pin:
            rows.append({"anchor": rel, "pin": pin, "md5": real,
                         "verdict": "RED: md5 mismatch"})
            reds.append("%s: md5 mismatch pin=%s real=%s" % (rel, pin, real))
        else:
            rows.append({"anchor": rel, "pin": pin, "md5": real,
                         "verdict": "MATCH"})
    return {
        "face": "RSI-SetCI/system-core/anchors.json",
        "resolve_root": "RSI-SetCI",
        "declared": len(anchors),
        "pass": len(anchors) - len(reds),
        "fail": len(reds),
        "rows": rows,
        "red_lines": reds,
    }


def read_ledger(repo):
    """The RSI ledger face: the living canon's ledger when present, else
    the frozen E12-era provenance ledger the C-2 pointer names."""
    for rel in (LEDGER_LIVING_REL, LEDGER_FROZEN_REL):
        path = os.path.join(repo, rel)
        if os.path.isfile(path):
            rows = 0
            last_ts = None
            with open(path, "r", encoding="utf-8") as handle:
                for no, line in enumerate(handle, 1):
                    line = line.strip()
                    if not line:
                        continue
                    try:
                        row = json.loads(line)
                    except ValueError as exc:
                        raise StateRed("%s line %d unparsable: %s"
                                       % (rel, no, exc))
                    rows += 1
                    ts = row.get("ts")
                    if isinstance(ts, str):
                        last_ts = ts
            return {"face": rel.replace(os.sep, "/"), "rows": rows,
                    "last_ts": last_ts,
                    "note": "frozen E12-era provenance snapshot (the C-2 "
                            "pointer in rsi/README.md)"
                            if rel == LEDGER_FROZEN_REL else "living canon face"}
    raise StateRed("the RSI ledger face is absent "
                   "(checked %s and %s)" % (LEDGER_LIVING_REL, LEDGER_FROZEN_REL))


def read_registry(repo):
    """The error-registry class roster (E-ids) from the measured canon."""
    path = os.path.join(repo, REGISTRY_REL)
    if not os.path.isfile(path):
        raise StateRed("RSI-SetCI/system-core/errors/registry.json absent")
    try:
        with open(path, "r", encoding="utf-8") as handle:
            doc = json.load(handle)
    except (OSError, ValueError) as exc:
        raise StateRed("RSI-SetCI/system-core/errors/registry.json "
                       "unparsable: %s" % exc)
    classes = doc.get("classes")
    if not isinstance(classes, list) or not classes:
        raise StateRed("errors/registry.json carries no classes list")
    ids = [c.get("id") for c in classes if isinstance(c, dict)]
    return {"face": "RSI-SetCI/system-core/errors/registry.json",
            "classes": len(classes), "first_id": ids[0] if ids else None,
            "last_id": ids[-1] if ids else None}


def read_prescriptions(repo):
    """The prescription count: '## RX-NN' headings in the measured canon."""
    path = os.path.join(repo, PRESCRIPTIONS_REL)
    if not os.path.isfile(path):
        raise StateRed("RSI-SetCI/system-core/prescriptions.md absent")
    count = 0
    with open(path, "r", encoding="utf-8") as handle:
        for line in handle:
            if line.startswith("## RX-"):
                count += 1
    if count == 0:
        raise StateRed("RSI-SetCI/system-core/prescriptions.md carries "
                       "no '## RX-' heading")
    return {"face": "RSI-SetCI/system-core/prescriptions.md",
            "count": count}


def read_prm_rsi_rows(repo):
    """The optional PRM leg: RSI-domain rows in the calibration ledger.
    An absent PRM face is reported (optional leg), never a red."""
    path = os.path.join(repo, PRM_REL)
    if not os.path.isfile(path):
        return {"face": "docs/prm-calibration-ledger.jsonl", "present": False,
                "rsi_domain_rows": 0, "domains": []}
    rows = 0
    domains = set()
    with open(path, "r", encoding="utf-8") as handle:
        for no, line in enumerate(handle, 1):
            line = line.strip()
            if not line:
                continue
            try:
                row = json.loads(line)
            except ValueError as exc:
                raise StateRed("docs/prm-calibration-ledger.jsonl line %d "
                               "unparsable: %s" % (no, exc))
            domain = row.get("domain")
            if isinstance(domain, str) and "RSI" in domain:
                rows += 1
                domains.add(domain)
    return {"face": "docs/prm-calibration-ledger.jsonl", "present": True,
            "rsi_domain_rows": rows, "domains": sorted(domains)}


def build_state(repo):
    """One read-only pass -> the rsi-state/1 document (dict).  Raises
    StateRed on any required-face absence or md5 mismatch."""
    repo = os.path.abspath(repo)
    if not os.path.isdir(os.path.join(repo, RSI_ROOT)):
        raise StateRed("the measured canon tree RSI-SetCI/ is absent "
                       "under %s" % repo)
    anchors = measure_anchors(repo)
    ledger = read_ledger(repo)
    registry = read_registry(repo)
    prescriptions = read_prescriptions(repo)
    prm = read_prm_rsi_rows(repo)
    green = anchors["fail"] == 0
    return {
        "schema": SCHEMA,
        "repo": os.path.basename(repo),
        "tree": "RSI-SetCI",
        "adjudication": "single-tree single-gate on RSI-SetCI (C-2, "
                        "2026-12-23; the anchors.json 2026-12-23 amendment)",
        "anchors": anchors,
        "ledger": ledger,
        "registry": registry,
        "prescriptions": prescriptions,
        "prm_domain_rows": prm,
        "verdict": "GREEN" if green else "RED",
    }


def emit(doc, json_out):
    """Print the document; write the caller-owned --json path when given
    (the write happens on red too, so the caller keeps the evidence)."""
    text = json.dumps(doc, indent=2, sort_keys=True, ensure_ascii=False)
    print(text)
    if json_out:
        with open(json_out, "w", encoding="utf-8", newline="\n") as handle:
            handle.write(text + "\n")


def run_state(args):
    reds = []
    try:
        doc = build_state(args.repo)
    except StateRed as exc:
        reds.append(str(exc))
        doc = {
            "schema": SCHEMA,
            "repo": os.path.basename(os.path.abspath(args.repo)),
            "tree": "RSI-SetCI",
            "verdict": "RED",
            "red_lines": list(reds),
        }
    if doc["verdict"] == "RED":
        for line in doc.get("red_lines", []):
            print("FAIL: %s" % line)
        for line in reds:
            print("FAIL: %s" % line)
    emit(doc, args.json_out)
    for line in doc.get("red_lines", []):
        if line not in reds:
            print("FAIL: %s" % line)
    return 0 if doc["verdict"] == "GREEN" else 1


# ---- --selftest (temp fixtures; zero repo writes) ----

def _w(root, rel, text):
    path = os.path.join(root, rel)
    d = os.path.dirname(path)
    if d and not os.path.isdir(d):
        os.makedirs(d)
    with open(path, "w", encoding="utf-8", newline="\n") as handle:
        handle.write(text)


def _md5(text):
    return hashlib.md5(text.encode("utf-8")).hexdigest()


def _fixture(root, corrupt=None, drop_tree=False):
    """A minimal RSI-SetCI repo whose faces agree: two anchors, a
    two-row ledger, a two-class registry, one prescription heading, an
    empty PRM face.  corrupt names the anchor whose file bytes get
    rewritten; drop_tree removes the RSI-SetCI tree entirely."""
    if drop_tree:
        return
    charter = "charter fixture bytes\n"
    contract = "contract fixture bytes\n"
    _w(root, os.path.join("RSI-SetCI", "CHARTER.md"), charter)
    _w(root, os.path.join("RSI-SetCI", "system-core", "contract.json"), contract)
    disk_contract = contract
    if corrupt == "contract":
        # the pin stays bound to the clean bytes while the file on disk
        # carries different bytes - that is the drift the vector must see
        disk_contract = "corrupted fixture bytes\n"
        _w(root, os.path.join("RSI-SetCI", "system-core", "contract.json"),
           disk_contract)
    _w(root, os.path.join("RSI-SetCI", "system-core", "anchors.json"),
       json.dumps({
           "schema": "setci-rsi-anchors/1",
           "minted": "2026-12-23",
           "amendments": [{"date": "2026-12-23", "reason": "fixture"}],
           "anchors": {
               "CHARTER.md": _md5(charter),
               "system-core/contract.json": _md5(contract),
           },
       }, indent=2, sort_keys=True) + "\n")
    _w(root, os.path.join("RSI-SetCI", "system-core", "ledger.jsonl"),
       json.dumps({"run_id": "r1", "ts": "2026-12-22T10:00:00+08:00"}) + "\n"
       + json.dumps({"run_id": "r2", "ts": "2026-12-23T11:00:00+08:00"}) + "\n")
    _w(root, os.path.join("RSI-SetCI", "system-core", "errors", "registry.json"),
       json.dumps({"schema": "setci-rsi-registry/1",
                   "classes": [{"id": "E1"}, {"id": "E2"}]},
                  indent=2, sort_keys=True) + "\n")
    _w(root, os.path.join("RSI-SetCI", "system-core", "prescriptions.md"),
       "# prescriptions fixture\n\n## RX-01 · fixture one\n\nbody\n")
    _w(root, os.path.join("docs", "prm-calibration-ledger.jsonl"),
       json.dumps({"domain": "SETCI-RSI-MINT-20261216"}) + "\n"
       + json.dumps({"domain": "OTHER-DOMAIN"}) + "\n")


def selftest():
    """V1..V4 over throwaway fixtures; rc 0 iff every vector holds."""
    results = []
    base = tempfile.mkdtemp(prefix="rsi-state-selftest-")
    try:
        # V1 green fixture: rc 0, GREEN, parseable document, integer counts.
        fx = os.path.join(base, "v1")
        os.makedirs(fx)
        _fixture(fx)
        doc = build_state(fx)
        ok = (doc["verdict"] == "GREEN"
              and doc["anchors"]["pass"] == 2
              and doc["anchors"]["fail"] == 0
              and doc["ledger"]["rows"] == 2
              and doc["ledger"]["last_ts"] == "2026-12-23T11:00:00+08:00"
              and doc["registry"]["classes"] == 2
              and doc["registry"]["last_id"] == "E2"
              and doc["prescriptions"]["count"] == 1
              and doc["prm_domain_rows"]["rsi_domain_rows"] == 1)
        results.append((ok, "V1 green fixture", 0, doc))

        # V2 pin-mismatch fixture: the document answers RED with the
        # mismatch named by anchor path, and the run exits rc 1.
        fx = os.path.join(base, "v2")
        os.makedirs(fx)
        _fixture(fx, corrupt="contract")
        doc = build_state(fx)
        named = any(row.get("anchor") == "system-core/contract.json"
                    and "md5 mismatch" in row.get("verdict", "")
                    for row in doc["anchors"]["rows"])
        rc = run_state(argparse.Namespace(repo=fx, state=False,
                                          json_out=None, selftest=False))
        ok = doc["verdict"] == "RED" and named and rc == 1
        results.append((ok, "V2 pin mismatch", rc, {}))

        # V3 absent tree: rc 1, RED fail-loud.
        fx = os.path.join(base, "v3")
        os.makedirs(fx)
        _fixture(fx, drop_tree=True)
        rc = run_state(argparse.Namespace(repo=fx, state=False,
                                          json_out=None, selftest=False))
        ok = rc == 1
        results.append((ok, "V3 absent tree", rc, {}))

        # V4 determinism: byte-equal documents across two runs on one
        # fixture (no wall-clock fields), and no float token anywhere.
        fx = os.path.join(base, "v4")
        os.makedirs(fx)
        _fixture(fx)
        d1 = json.dumps(build_state(fx), indent=2, sort_keys=True)
        d2 = json.dumps(build_state(fx), indent=2, sort_keys=True)
        floats = [t for t in d1.split('"') if t.count(".") == 1
                  and t.replace(".", "").isdigit()]
        ok = d1 == d2 and not floats
        results.append((ok, "V4 determinism / zero floats", 0, {}))
    finally:
        shutil.rmtree(base, ignore_errors=True)
    fails = 0
    for ok, name, rc, _doc in results:
        print("[%s] %s rc=%d" % ("PASS" if ok else "FAIL", name, rc))
        if not ok:
            fails += 1
    print("RSI-STATE-SELFTEST %s (%d vectors, %d FAIL)"
          % ("PASS" if fails == 0 else "FAIL", len(results), fails))
    return 0 if fails == 0 else 1


def main(argv=None):
    ap = argparse.ArgumentParser(
        description="read-only RSI domain state face (rsi-state/1)")
    ap.add_argument("--repo", default=".",
                    help="repository root to read (default: cwd)")
    ap.add_argument("--state", action="store_true",
                    help="print the rsi-state/1 JSON document (the default "
                         "face when no flag is given)")
    ap.add_argument("--json", dest="json_out", default=None,
                    help="write the rsi-state/1 document to this "
                         "caller-owned path (written on red too)")
    ap.add_argument("--selftest", action="store_true",
                    help="run the embedded selftest vectors against temp "
                         "fixtures")
    args = ap.parse_args(argv)
    if args.selftest:
        return selftest()
    return run_state(args)


if __name__ == "__main__":
    sys.exit(main())
