#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""chain_graph.py - merge probe ledgers into a chain-root graph and a top list (rocqwash tools/).

Purpose.  Merges N probe ledgers (argv order = merge order) and emits:
  (1) the union merge - later batches override earlier records, each record
  accumulating its `batches` label history (label = file name minus .json);
  (2) missing-library extraction - `missing` when present, else the
  unable-to-locate/cannot-find regex over `red`; (3) the chain-root graph -
  rc=1 records grouped by missing library, each root carrying its `self`
  washability block; (4) the top list - dependents descending, md + json.

Ledger forms.  Two input forms, keyed on shape: (1) the
  rocqwash-probe-ledger/1 records shell {"schema": ..., "records":
  {name: record}} from probe_engine (loader keys on the "records"
  object; schema value unchecked); (2) the bare {name: record} dict.
  Every record is a JSON object carrying rc (int probe exit code: 0
  pass, 1 red), verdict (carried through), missing (library name when
  known; wins over the red scan) and red (raw red text, regex-scanned
  when `missing` is absent); the merge adds `batches`.  Any other
  shape or field type fails loud with a typed contract error naming
  the failed check (exit 1), never a bare "dictionary update sequence
  element" ValueError from dict().

Interface.  python3 tools/chain_graph.py LEDGER1.json [...] [--json P] [--md P]
  [--top N] | --selftest.  Schema rocqwash-chain-graph/1; routed as `chain`
  in cw.sh; zero hardcoded paths, zero network; reruns byte-identical.
Dependencies.  Python 3 stdlib only; every ledger path parameterized.
Evidence.  --selftest frozen vectors on synthetic temp ledgers; suite tests/test_chain_graph.py.
Exit-codes.  0 = graph emitted (rc1 count is data, not a tool failure); 1 =
  typed contract violation (check named, fail-loud); 2 = usage; 9 = ledger missing.
"""
import argparse
import io
import json
import os
import re
import sys

PROG = "chain_graph"
SCHEMA = "rocqwash-chain-graph/1"

MISSING_LIB_RE = re.compile(r"(?:unable to locate library|cannot find library)"
                            r"\s+\|?\s*([A-Za-z0-9_']+)", re.IGNORECASE)


class LedgerContractError(ValueError):
    """Typed probe-ledger contract violation (fail-loud): the message names
    the failed check, both accepted ledger forms and the record fields, so
    a malformed ledger never surfaces as a bare "dictionary update sequence
    element" ValueError from dict()."""


def ledger_error(check, path, detail):
    """Build the typed contract error (every message carries the failed
    check, both ledger forms and the record fields)."""
    return LedgerContractError(
        "ledger contract violation (check=%s) in %s: %s; accepted ledger "
        "forms: (1) rocqwash-probe-ledger/1 records shell "
        "{\"schema\": ..., \"records\": {name: record}} or (2) bare "
        "{name: record} dict; record fields: rc/verdict/missing/red"
        % (check, path, detail))


def load_ledger(path):
    """Probe ledger -> {name: record}.  Accepts both ledger forms, keyed on
    shape: the rocqwash-probe-ledger/1 records shell {"records": {name:
    record}} (the schema value is not checked) and the bare {name: record}
    dict.  Anything else raises a typed contract error naming the failed
    check."""
    try:
        with io.open(path, "r", encoding="utf-8") as fh:
            d = json.load(fh)
    except json.JSONDecodeError as e:
        raise ledger_error("json-parse", path, "not parsable JSON (%s)" % e)
    except UnicodeDecodeError as e:
        raise ledger_error("file-decode", path, "not valid UTF-8 (%s)" % e)
    if not isinstance(d, dict):
        raise ledger_error("top-level-shape", path,
                           "top level is %s, not a JSON object"
                           % type(d).__name__)
    if "records" in d:
        if not isinstance(d["records"], dict):
            raise ledger_error("records-shell-shape", path,
                               "records is %s, not a JSON object"
                               % type(d["records"]).__name__)
        recs = d["records"]
    else:
        recs = d
    _check_records(path, recs)
    return recs


def _check_records(path, recs):
    """Record-level contract checks (fail-loud, typed): every record must be
    a JSON object and the fields the graph build relies on must carry the
    expected types (rc int; missing/red string when present and not null) -
    this kills the bare dict() failure family and the silent string-rc
    misgrouping."""
    for k, v in recs.items():
        if not isinstance(v, dict):
            raise ledger_error("record-object", path,
                               "record %r is %s, not a JSON object"
                               % (k, type(v).__name__))
        if "rc" in v and not isinstance(v["rc"], int):
            raise ledger_error("record-fields", path,
                               "record %r field rc is %r, expected int"
                               % (k, v["rc"]))
        for f in ("missing", "red"):
            if f in v and v[f] is not None and not isinstance(v[f], str):
                raise ledger_error("record-fields", path,
                                   "record %r field %s is %s, expected "
                                   "string" % (k, f, type(v[f]).__name__))


def merge_ledgers(paths):
    """Union merge (later batch overrides) -> (merged, labels); `batches`
    accumulates the full label history."""
    merged = {}
    used_labels = {}
    labels = []
    for idx, path in enumerate(paths, start=1):
        stem = os.path.basename(path)
        if stem.endswith(".json"):
            stem = stem[:-len(".json")]
        label = stem
        if label in used_labels:
            used_labels[label] += 1
            label = "%s%d" % (label, used_labels[label])
        else:
            used_labels[label] = 1
        labels.append(label)
        recs = load_ledger(path)
        for k, v in recs.items():
            rec = dict(v)
            rec["batches"] = (merged[k].get("batches") if k in merged else []) + [label]
            merged[k] = rec
    return merged, labels


def missing_of(rec):
    """Missing library of a record: the `missing` field when present, else
    the regex over the `red` text; None when this is not a missing-library
    case."""
    m = rec.get("missing")
    if m:
        return m
    red = rec.get("red") or ""
    mm = MISSING_LIB_RE.search(red)
    return mm.group(1) if mm else None


def build_graph(merged):
    # chain-root `self` block = the root's own record in the merged ledger:
    # washable=true (rc=0) - treating this root unlocks every dependent;
    # washable=false (rc!=0) - the root itself is blocked, a cycle in the
    # chain, treat the root's cause first; probed=false - the root is absent
    # from the candidate set (UNPROBED, pending probe).
    """Chain-root graph: rc=1 records grouped by missing library plus the
    root's own washability. -> (libs, stats, rc1_missing)."""
    libs = {}
    rc1_missing_set = set()
    for name in sorted(merged):
        rec = merged[name]
        if rec.get("rc") != 1:
            continue
        lib = missing_of(rec)
        if not lib:
            continue
        rc1_missing_set.add(name)
        e = libs.setdefault(lib, {"dependents": [], "batches": set()})
        e["dependents"].append(name)
        e["batches"].update(rec.get("batches") or [])
    libs_out = {}
    for lib, e in libs.items():
        self_rec = merged.get(lib)
        s = {"probed": self_rec is not None,
             "rc": self_rec.get("rc") if self_rec else None,
             "verdict": self_rec.get("verdict") if self_rec else None,
             "washable": bool(self_rec) and self_rec.get("rc") == 0}
        libs_out[lib] = {"dependents": sorted(e["dependents"]),
                         "n": len(e["dependents"]),
                         "batches": sorted(e["batches"]),
                         "self": s}
    libs_out = dict(sorted(libs_out.items(),
                           key=lambda kv: (-kv[1]["n"], kv[0])))
    stats = {"merged_total": len(merged),
             "rc0": sorted(k for k, v in merged.items() if v.get("rc") == 0),
             "rc1": sorted(k for k, v in merged.items() if v.get("rc") == 1),
             "other": sorted(k for k, v in merged.items()
                             if v.get("rc") not in (0, 1))}
    return libs_out, stats, sorted(rc1_missing_set)


def top_md(libs, stats, rc1_missing, top_n, paths):
    """Top-list markdown (deterministic; dependents count descending)."""
    lines = ["# Chain Graph TOP (chain-root graph, union of %d ledgers)"
             % len(paths), ""]
    lines.append("- merged_total=%d rc0=%d rc1=%d other=%d"
                 % (stats["merged_total"], len(stats["rc0"]),
                    len(stats["rc1"]), len(stats["other"])))
    lines.append("- rc1 missing-library=%d non-missing (other failure "
                 "classes)=%d"
                 % (len(rc1_missing), len(stats["rc1"]) - len(rc1_missing)))
    lines.append("- missing-library roots (distinct libs)=%d" % len(libs))
    lines.append("")
    lines.append("| # | n | lib | self | batches | dependents |")
    lines.append("|---|---|-----|------|---------|------------|")
    for i, (lib, e) in enumerate(list(libs.items())[:top_n], start=1):
        s = e["self"]
        self_txt = ("probed rc=%s verdict=%s washable=%s"
                    % (s["rc"], s["verdict"], str(s["washable"]).lower())
                    if s["probed"] else "UNPROBED")
        deps = ",".join(e["dependents"])
        if len(deps) > 120:
            deps = deps[:117] + "..."
        lines.append("| %d | %d | %s | %s | %s | %s |"
                     % (i, e["n"], lib, self_txt,
                        ",".join(e["batches"]), deps))
    lines.append("")
    return "\n".join(lines)


def run_args(argv):
    sys.argv = [PROG] + list(argv)
    try:
        main()
    except SystemExit as e:
        return e.code if isinstance(e.code, int) else 1
    return 0


def selftest():
    """Frozen vector set (temporary synthetic ledgers; zero real-repo
    touches, zero network): union override, batches accumulation,
    missing-library grouping, three-way self washability, top-list
    determinism, CLI four codes, typed bad-input contract."""
    import shutil
    import tempfile

    def run(args):
        import subprocess
        p = subprocess.run([sys.executable, "-B",
                            os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                         PROG + ".py")] + args,
                           stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
        p.stdout = p.stdout.decode("utf-8", errors="replace") \
            if isinstance(p.stdout, bytes) else (p.stdout or "")
        return p

    tmp = tempfile.mkdtemp(prefix="rocqwash_chain_self_")
    try:
        # ledger A: LibX rc=0 (washable chain root) plus two missing-library
        # consumers; LibY itself rc=1 (a cycle in the chain)
        la = {"LibX": {"file": "LibX", "rc": 0, "red": ""},
              "B1": {"file": "B1", "rc": 1,
                     "red": "Error: Unable to locate library | LibX"},
              "B2": {"file": "B2", "rc": 1,
                     "red": "Error: Cannot find library | LibX"},
              "C1": {"file": "C1", "rc": 1,
                     "red": "Error: Unable to locate library | LibY"},
              "LibY": {"file": "LibY", "rc": 1, "red": "Error: Illegal application"}}
        fa = os.path.join(tmp, "ledgerA.json")
        json.dump(la, io.open(fa, "w", encoding="utf-8"))
        # ledger B: B2 turns passing in the later batch (override); D1 is a
        # new LibX consumer
        lb = {"B2": {"file": "B2", "rc": 0, "red": ""},
              "D1": {"file": "D1", "rc": 1,
                     "red": "Error: Unable to locate library | LibX"}}
        fb = os.path.join(tmp, "ledgerB.json")
        json.dump(lb, io.open(fb, "w", encoding="utf-8"))
        jf = os.path.join(tmp, "graph.json")
        mf = os.path.join(tmp, "top.md")
        p = run([fa, fb, "--json", jf, "--md", mf])
        assert p.returncode == 0, p.stdout
        g = json.load(io.open(jf, encoding="utf-8"))
        assert g["schema"] == SCHEMA and g["stats"]["merged_total"] == 6, g["stats"]
        # later batch overrides: B2 takes the ledger-B rc=0 record and its
        # batches accumulate as [ledgerA, ledgerB]
        b2 = g["records"]["B2"]
        assert b2["rc"] == 0 and b2["batches"] == ["ledgerA", "ledgerB"], b2
        # chain root: LibX dependents=B1,D1 (B2 left after turning passing
        # in the later batch); self washable
        lx = g["libs"]["LibX"]
        assert lx["n"] == 2 and lx["dependents"] == ["B1", "D1"], lx
        assert lx["self"]["probed"] and lx["self"]["washable"] is True, lx
        # cycle in the chain: LibY itself rc=1 -> washable=false
        ly = g["libs"]["LibY"]
        assert ly["n"] == 1 and ly["self"]["washable"] is False, ly
        # top-list determinism: rerun is byte-identical
        before_j = io.open(jf, "rb").read()
        before_m = io.open(mf, "rb").read()
        p = run([fa, fb, "--json", jf, "--md", mf])
        assert p.returncode == 0, p.stdout
        assert io.open(jf, "rb").read() == before_j, "json byte drift = violation"
        assert io.open(mf, "rb").read() == before_m, "md byte drift = violation"
        assert "LibX" in before_m.decode("utf-8"), "top list missing a chain root"
        # CLI four codes
        p = run(["--help"])
        assert p.returncode == 0 and "usage" in p.stdout, p.stdout[-200:]
        p = run(["--bogus"])
        assert p.returncode == 2, "unknown flag should exit 2, got %d" % p.returncode
        p = run([])
        assert p.returncode == 2, "missing ledgers should exit 2, got %d" % p.returncode
        p = run([os.path.join(tmp, "nope.json")])
        assert p.returncode == 9, "missing ledger file should exit 9, got %d" % p.returncode
        # typed bad-input contract: every malformed ledger shape fails loud
        # (exit 1) naming the failed check, both accepted ledger forms and
        # the record fields - the bare dict() "dictionary update sequence
        # element" failure family is dead
        needles = ("rocqwash-probe-ledger/1 records shell",
                   "{name: record} dict", "rc/verdict/missing/red")

        def check_bad(name, payload, want_check):
            bad = os.path.join(tmp, name)
            with io.open(bad, "w", encoding="utf-8") as fh:
                if isinstance(payload, str):
                    fh.write(payload)
                else:
                    json.dump(payload, fh)
            p = run([bad])
            assert p.returncode == 1, \
                "%s should exit 1, got %d" % (name, p.returncode)
            assert "check=%s" % want_check in p.stdout, \
                "%s message missing check=%s: %s" % (name, want_check, p.stdout)
            for needle in needles:
                assert needle in p.stdout, \
                    "%s message missing %r: %s" % (name, needle, p.stdout)

        check_bad("bad_top.json", ["not", "a", "dict"], "top-level-shape")
        check_bad("bad_shell.json", {"records": ["not", "a", "dict"]},
                  "records-shell-shape")
        check_bad("bad_rec.json", {"LibZ": ["Unable to locate library | LibQ"]},
                  "record-object")
        check_bad("bad_field.json",
                  {"LibZ": {"file": "LibZ", "rc": "1", "red": 5}},
                  "record-fields")
        check_bad("bad_json.json", "{not json", "json-parse")
        # non-UTF-8 ledger bytes decode-fail loud under the same contract
        bad_enc = os.path.join(tmp, "bad_enc.json")
        with io.open(bad_enc, "wb") as fh:
            fh.write(u'{"LibZ": {"file": "LibZ", "rc": 0, "red": "\u4e2d\u6587"}}'
                     .encode("gbk"))
        p = run([bad_enc])
        assert p.returncode == 1 and "check=file-decode" in p.stdout, p.stdout
        print("CHAIN-GRAPH-SELFTEST PASS: union-override/batches-accumulation/"
              "chain-root-grouping/self-washability-three-way/deterministic-"
              "byte-stability/cli-four-codes/typed-bad-input-contract seven "
              "checks pass")
        return 0
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def main():
    argv = sys.argv[1:]
    if "--selftest" in argv:
        sys.exit(selftest())
    ap = argparse.ArgumentParser(
        prog=PROG, description="merge probe ledgers -> chain-root graph "
                               "(missing-lib -> dependents -> self "
                               "washability) -> top list as markdown+json")
    ap.add_argument("ledgers", nargs="*", metavar="LEDGER.json",
                    help="probe ledgers (argv order = merge order; later "
                         "batches override earlier ones)")
    ap.add_argument("--json", default=None, metavar="out.json",
                    help="chain-root graph raw-data output")
    ap.add_argument("--md", default=None, metavar="out.md",
                    help="top-list markdown output")
    ap.add_argument("--top", type=int, default=25, metavar="N",
                    help="top-list row count (default 25)")
    args = ap.parse_args(argv)

    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

    if not args.ledgers:
        print("FAIL-LOUD: at least one probe ledger is required "
              "(except --selftest)", file=sys.stderr)
        sys.exit(2)
    for pth in args.ledgers:
        if not os.path.exists(pth):
            print("FAIL-LOUD: ledger missing: %s" % pth, file=sys.stderr)
            sys.exit(9)

    try:
        merged, labels = merge_ledgers(args.ledgers)
    except LedgerContractError as e:
        print("FAIL-LOUD: %s" % e, file=sys.stderr)
        sys.exit(1)
    libs, stats, rc1_missing = build_graph(merged)

    print("=== CHAIN-GRAPH MERGE ===")
    print("ledgers: %s" % ", ".join("%s=%s" % (l, p) for l, p
                                    in zip(labels, args.ledgers)))
    print("union total: %d rc0: %d rc1: %d other: %d"
          % (stats["merged_total"], len(stats["rc0"]), len(stats["rc1"]),
             len(stats["other"])))
    print("rc1 missing-lib: %d  rc1 non-missing (other failure classes): %d"
          % (len(rc1_missing), len(stats["rc1"]) - len(rc1_missing)))
    print("distinct missing libs: %d" % len(libs))
    print("--- TOP libs by dependents ---")
    for lib, e in list(libs.items())[:args.top]:
        s = e["self"]
        self_txt = ("rc=%s washable=%s" % (s["rc"], s["washable"])
                    if s["probed"] else "UNPROBED")
        print("%3d  %-38s [%s] %s"
              % (e["n"], lib, self_txt, ",".join(e["dependents"])[:150]))

    acc = {"schema": SCHEMA, "ledgers": args.ledgers, "labels": labels,
           "stats": {"merged_total": stats["merged_total"],
                     "rc0": stats["rc0"], "rc1": stats["rc1"],
                     "other": stats["other"]},
           "rc1_missing_files": rc1_missing,
           "rc1_nonmissing_files": [k for k in stats["rc1"]
                                    if k not in set(rc1_missing)],
           # libs is written to json in name order (sort_keys); the rank
           # order is kept explicitly in top_order
           "top_order": list(libs.keys()),
           "libs": libs, "records": merged}
    if args.json:
        with io.open(args.json, "w", encoding="utf-8", newline="\n") as fh:
            json.dump(acc, fh, indent=1, ensure_ascii=False, sort_keys=True)
        print("json ->", args.json)
    if args.md:
        with io.open(args.md, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(top_md(libs, stats, rc1_missing, args.top, args.ledgers))
        print("md ->", args.md)
    sys.exit(0)


if __name__ == "__main__":
    main()
