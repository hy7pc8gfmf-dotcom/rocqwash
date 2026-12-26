#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""t_split_audit_regression.py - the D-3 twelve-fixture matrix for the
split-audit six judgments, plus the route boundary/insufficient legs.

Stanza 1 builds the twelve fixtures of work-order D-3 (each one a real
temporary .v family driven through verify/heavy_gate/cli.py
split_audit) and pins the post-fix expectation of every fixture:

  f01  clean split, orig and leaf verbatim identical        -> codes=[]
  f02  "zero Admitted" policy sentence inside a comment     -> codes=[]
       (the comment-only mention never fires DEFERRED-NONEMPTY nor
       ADMITTED-IN-LEAF; the vernac scan runs on masked code)
  f03  slim-equiv leaf whose proof became `Admitted.` and a
       nonexistent pin path                                 -> E-SLIM-EQUIV-PIN-ABSENT
       plus ADMITTED-IN-LEAF (the bypass is hard red in either mode)
  f04  slim-equiv tampered proposition with a nonexistent
       pin path                                             -> E-SLIM-EQUIV-PIN-ABSENT
       plus VERBATIM-MSET-MISMATCH; and the twin f04b with a VALID pin
       proves the statement-head multiset alone catches the tamper
  f05  two empty shells Require Export each other plus one
       content leaf                                         -> both shells
       ThinShellRed AND the EXPORT-CYCLE structure red
  f06  legal two-hop umbrella A Export-> B Export-> C        -> no
       THIN-SHELL red, both umbrellas ExportChainLegal
  f07  two content leaves requiring each other via Import    ->
       LAYER-CYCLE with the cycle nodes named (the edge regex is no
       longer dead; Import and Export are the same dependency edge)
  f08  the same cycle carried by Require Export             -> LAYER-CYCLE
       plus EXPORT-CYCLE
  f09  retired stem Foo while FooBar survives in order.txt   -> no
       RETIREMENT-REGISTRY-RESIDUE (exact stem match); and the twin
       f09b with Foo.v listed proves the exact match still fires
  f10  boundary main, frozen-pending-retire, clean split,
       ONE order book, nonexistent receipts and consumers   ->
       ready_for_set_inflow is False with the file-presence keys
       explicitly False and the thin book set is the
       REGISTRY-DUAL-BOOK-INCOMPLETE red (true migration needs both
       books of each kind, so registry_migrated stays False)
  f10b control: the same clean split with BOTH order books and BOTH
       _CoqProject books carrying only the new leaf         ->
       registry_migrated True while the absent receipts and census
       keep the inflow False (migration and inflow are distinct)
  f11  receipts file present but {"leaves": []}, consumers file
       present but garbage JSON                             -> receipts not
       green, census not valid, inflow stays False
  f12  receipts present with one rc=1 leaf entry            -> receipts
       not green; and the twin f12b with a REAL compiled .vo on disk
       (magic bytes, matching dual SHA, .vo mtime >= .v mtime, kernel
       Closed PA evidence), a dual-book migrated registry and a
       consumer census module whose .v exists proves the disk-verified
       inflow conjunction is reachable (no rubber stamp in either
       direction)

Stanza 2 drives the CLI subprocess face for the route contract: a
Main-exempt observation (a bare `Parameter` hit) refuses at
--boundary set and rides as advisory at --boundary main, so the two
stdout payloads differ; and an observation with no decidable branch
exits 1 with verdict RED and the typed E-ROUTE-INSUFFICIENT-EVIDENCE
code (never a PASS).

Zero network, zero writes outside caller-named temp directories.
Exit-codes.  0 = every vector holds; 1 = any red (every red named on
stdout).
"""

import hashlib
import json
import os
import subprocess
import sys
import tempfile
import time

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(REPO, "verify", "heavy_gate"))
sys.path.insert(0, os.path.join(REPO, "engine", "orchestrator"))
import cli  # noqa: E402
import observe  # noqa: E402

CLI = os.path.join(REPO, "verify", "heavy_gate", "cli.py")

BODY = ("From Stdlib Require Import List.\n"
        "Definition f (n : nat) : nat := n.\n"
        "Theorem t_f : f 1 = 1. Proof. reflexivity. Qed.\n")
ADMITTED_BODY = ("From Stdlib Require Import List.\n"
                 "Definition f (n : nat) : nat := n.\n"
                 "Theorem t_f : f 1 = 1. Proof. Admitted.\n")
TAMPERED_BODY = ("From Stdlib Require Import List.\n"
                 "Definition f (n : nat) : nat := n.\n"
                 "Theorem t_f : f 2 = 2. Proof. reflexivity. Qed.\n")
DUAL_BODY = ("Definition d1 (n : nat) : nat := n.\n"
             "Theorem t1 : True. Proof. exact I. Qed.\n"
             "Definition d2 (n : nat) : nat := n.\n"
             "Theorem t2 : True. Proof. exact I. Qed.\n")


def _write(path, text):
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(text)
    return path


def _codes(payload):
    return [h["code"] for h in payload["hard_reds"]]


def _pin(tmp, name="pins.json", bridged=True):
    pin = os.path.join(tmp, name)
    bridge = os.path.join(tmp, "bridge_file.txt")
    _write(bridge, "certified equivalence bridge\n")
    doc = {"schema": "slim-equiv-pin/1", "bridges": []}
    if bridged:
        doc["bridges"] = [{"path": bridge}]
    return _write(pin, json.dumps(doc))


def _run_cli(argv):
    proc = subprocess.run(
        [sys.executable, "-I", "-B", CLI] + argv,
        stdout=subprocess.PIPE, stderr=subprocess.PIPE,
        cwd=REPO, timeout=120)
    return proc.returncode, proc.stdout.decode("utf-8", "replace"), \
        proc.stderr.decode("utf-8", "replace")


def stanza_fixtures(vectors):
    with tempfile.TemporaryDirectory(prefix="split-audit-reg-") as tmp:
        def orig(name="orig.v", text=BODY):
            return _write(os.path.join(tmp, name), text)

        def leaf(name, text):
            return _write(os.path.join(tmp, name), text)

        # f01 clean split.
        args = cli._argpack(orig=orig(), leaves=[leaf("leaf.v", BODY)],
                            boundary="set")
        payload, err = cli.split_audit(args)
        vectors.append({"id": "f01:clean-split-green",
                        "ok": err is None and payload is not None
                        and _codes(payload) == []
                        and payload["verbatim_mset_equal"] is True,
                        "got": err or _codes(payload)})

        # f02 comment-only policy sentence.
        args = cli._argpack(
            orig=orig(),
            leaves=[leaf("leaf.v", "(* policy: zero Admitted in repo *)\n"
                         + BODY)], boundary="set")
        payload, err = cli.split_audit(args)
        vectors.append({"id": "f02:comment-policy-immune",
                        "ok": err is None
                        and _codes(payload) == []
                        and not payload["canonical"]["deferred"],
                        "got": err or _codes(payload)})

        # f03 slim-equiv proof replaced by Admitted, pin path absent.
        args = cli._argpack(orig=orig(), leaves=[leaf("leaf.v", ADMITTED_BODY)],
                            mode="slim-equiv",
                            equiv_pins=os.path.join(tmp, "absent.json"),
                            boundary="set")
        payload, err = cli.split_audit(args)
        codes = err and [err] or _codes(payload)
        vectors.append({"id": "f03:slim-admitted-and-absent-pin",
                        "ok": err is None
                        and "E-SLIM-EQUIV-PIN-ABSENT" in codes
                        and "ADMITTED-IN-LEAF" in codes,
                        "got": codes})

        # f04 slim-equiv tampered proposition, pin path absent.
        args = cli._argpack(orig=orig(), leaves=[leaf("leaf.v", TAMPERED_BODY)],
                            mode="slim-equiv",
                            equiv_pins=os.path.join(tmp, "absent.json"),
                            boundary="set")
        payload, err = cli.split_audit(args)
        codes = err and [err] or _codes(payload)
        vectors.append({"id": "f04:slim-tampered-statement-absent-pin",
                        "ok": err is None
                        and "E-SLIM-EQUIV-PIN-ABSENT" in codes
                        and "VERBATIM-MSET-MISMATCH" in codes,
                        "got": codes})

        # f04b same tamper, VALID pin: the head multiset alone must
        # catch it.
        args = cli._argpack(orig=orig(), leaves=[leaf("leaf.v", TAMPERED_BODY)],
                            mode="slim-equiv", equiv_pins=_pin(tmp),
                            boundary="set")
        payload, err = cli.split_audit(args)
        codes = err and [err] or _codes(payload)
        vectors.append({"id": "f04b:slim-tampered-statement-valid-pin",
                        "ok": err is None
                        and "E-SLIM-EQUIV-PIN-ABSENT" not in codes
                        and "VERBATIM-MSET-MISMATCH" in codes
                        and payload["slim_equiv_conjuncts"]["pin_file_present"]
                        is True
                        and payload["slim_equiv_conjuncts"]["stmt_heads_eq"]
                        is False,
                        "got": {"codes": codes,
                                "conjuncts": payload.get(
                                    "slim_equiv_conjuncts")}})

        # f05 mutual export shells plus one content leaf.
        args = cli._argpack(orig=orig(),
                            leaves=[leaf("a.v", "Require Export b.\n"),
                                    leaf("b.v", "Require Export a.\n"),
                                    leaf("c.v", BODY)], boundary="set")
        payload, err = cli.split_audit(args)
        codes = err and [err] or _codes(payload)
        vectors.append({"id": "f05:mutual-export-shells-caught",
                        "ok": err is None
                        and payload["leaf_classes"]["a"] == "ThinShellRed"
                        and payload["leaf_classes"]["b"] == "ThinShellRed"
                        and payload["leaf_classes"]["c"] == "ContentLeaf"
                        and codes.count("THIN-SHELL") == 2
                        and "EXPORT-CYCLE" in codes,
                        "got": {"classes": err or payload["leaf_classes"],
                                "codes": codes}})

        # f06 legal two-hop umbrella chain.
        args = cli._argpack(orig=orig(),
                            leaves=[leaf("a.v", "Require Export b.\n"),
                                    leaf("b.v", "Require Export c.\n"),
                                    leaf("c.v", BODY)], boundary="set")
        payload, err = cli.split_audit(args)
        codes = err and [err] or _codes(payload)
        vectors.append({"id": "f06:legal-umbrella-not-killed",
                        "ok": err is None
                        and payload["leaf_classes"]["a"] == "ExportChainLegal"
                        and payload["leaf_classes"]["b"] == "ExportChainLegal"
                        and payload["leaf_classes"]["c"] == "ContentLeaf"
                        and codes == []
                        and any(a["code"] == "EXPORT-CHAIN-IN-FAMILY"
                                for a in payload["advisories"]),
                        "got": {"classes": err or payload["leaf_classes"],
                                "codes": codes}})

        # f07 Import two-node cycle between content leaves.
        args = cli._argpack(orig=orig(text=DUAL_BODY),
                            leaves=[leaf("L1.v", "Require Import L2.\n"
                                         "Definition d1 (n : nat) : nat := n.\n"
                                         "Theorem t1 : True. Proof. exact I. Qed.\n"),
                                    leaf("L2.v", "Require Import L1.\n"
                                         "Definition d2 (n : nat) : nat := n.\n"
                                         "Theorem t2 : True. Proof. exact I. Qed.\n")],
                            boundary="set")
        payload, err = cli.split_audit(args)
        codes = err and [err] or _codes(payload)
        cycle_reds = [h for h in (payload or {}).get("hard_reds", [])
                      if h["code"] == "LAYER-CYCLE"]
        vectors.append({"id": "f07:import-cycle-visible",
                        "ok": err is None
                        and "LAYER-CYCLE" in codes
                        and cycle_reds
                        and cycle_reds[0]["nodes"] == ["L1", "L2"],
                        "got": {"codes": codes,
                                "nodes": cycle_reds and cycle_reds[0]["nodes"]}})

        # f08 the same cycle carried by Require Export.
        args = cli._argpack(orig=orig(text=DUAL_BODY),
                            leaves=[leaf("L1.v", "Require Export L2.\n"
                                         "Definition d1 (n : nat) : nat := n.\n"
                                         "Theorem t1 : True. Proof. exact I. Qed.\n"),
                                    leaf("L2.v", "Require Export L1.\n"
                                         "Definition d2 (n : nat) : nat := n.\n"
                                         "Theorem t2 : True. Proof. exact I. Qed.\n")],
                            boundary="set")
        payload, err = cli.split_audit(args)
        codes = err and [err] or _codes(payload)
        vectors.append({"id": "f08:export-cycle-layer-and-structure-red",
                        "ok": err is None
                        and "LAYER-CYCLE" in codes
                        and "EXPORT-CYCLE" in codes,
                        "got": codes})

        # f09 retired Foo, FooBar survives: exact stem match keeps quiet.
        order = _write(os.path.join(tmp, "order.txt"), "FooBar.v\n")
        args = cli._argpack(orig=orig(name="Foo.v"),
                            leaves=[leaf("FooBar.v", BODY)],
                            orig_status="retired", order_txt=[order],
                            boundary="set")
        payload, err = cli.split_audit(args)
        codes = err and [err] or _codes(payload)
        vectors.append({"id": "f09:retired-foo-foobar-no-residue",
                        "ok": err is None
                        and "RETIREMENT-REGISTRY-RESIDUE" not in codes,
                        "got": codes})

        # f09b control: Foo.v listed -> the exact match fires.
        order_hit = _write(os.path.join(tmp, "order2.txt"), "Foo.v\n")
        args = cli._argpack(orig=orig(name="Foo.v"),
                            leaves=[leaf("FooBar.v", BODY)],
                            orig_status="retired", order_txt=[order_hit],
                            boundary="set")
        payload, err = cli.split_audit(args)
        codes = err and [err] or _codes(payload)
        vectors.append({"id": "f09b:retired-foo-listed-residue-fires",
                        "ok": err is None
                        and "RETIREMENT-REGISTRY-RESIDUE" in codes,
                        "got": codes})

        # f10 inflow with nonexistent receipts and consumers paths and
        # a single order book: the thin book set cannot verify the dual
        # exit, so the true-migration red fires and the conjunct that
        # used to read True off the status name alone stays False.
        order_live = _write(os.path.join(tmp, "order3.txt"), "leaf.v\n")
        args = cli._argpack(orig=orig(), leaves=[leaf("leaf.v", BODY)],
                            boundary="main", orig_status="frozen-pending-retire",
                            order_txt=[order_live],
                            gate_receipts=os.path.join(tmp, "no", "such",
                                                       "receipts.json"),
                            consumers_json=os.path.join(tmp, "no", "such",
                                                        "consumers.json"))
        payload, err = cli.split_audit(args)
        inflow = (payload or {}).get("ready_for_set_inflow", {})
        conds = inflow.get("conditions") or {}
        codes = _codes(payload or {"hard_reds": []})
        vectors.append({"id": "f10:absent-receipt-file-never-inflow",
                        "ok": err is None
                        and inflow.get("ready_for_set_inflow") is False
                        and conds.get("gate_receipts_file_present") is False
                        and conds.get("gate_receipts_green") is False
                        and conds.get("consumers_census_file_present") is False
                        and conds.get("consumers_census_valid") is False
                        and conds.get("split_audit_clean") is False
                        and conds.get("registry_migrated") is False
                        and "REGISTRY-DUAL-BOOK-INCOMPLETE" in codes,
                        "got": {"ready": inflow.get("ready_for_set_inflow"),
                                "conditions": conds, "codes": codes}})

        # f10b control: both books of both kinds carry only the new
        # leaf, so the migration conjunct turns True while the absent
        # receipts and census keep the inflow itself False.
        order_a = _write(os.path.join(tmp, "order4a.txt"), "leaf.v\n")
        order_b = _write(os.path.join(tmp, "order4b.txt"), "leaf.v\n")
        proj_a = _write(os.path.join(tmp, "proj_a.txt"), "leaf.v\n")
        proj_b = _write(os.path.join(tmp, "proj_b.txt"), "leaf.v\n")
        args = cli._argpack(orig=orig(), leaves=[leaf("leaf.v", BODY)],
                            boundary="main", orig_status="frozen-pending-retire",
                            order_txt=[order_a, order_b],
                            coqproject=[proj_a, proj_b],
                            gate_receipts=os.path.join(tmp, "no", "such",
                                                       "receipts.json"),
                            consumers_json=os.path.join(tmp, "no", "such",
                                                        "consumers.json"))
        payload, err = cli.split_audit(args)
        inflow = (payload or {}).get("ready_for_set_inflow", {})
        conds = inflow.get("conditions") or {}
        vectors.append({"id": "f10b:dual-books-migrate-without-inflow",
                        "ok": err is None
                        and inflow.get("ready_for_set_inflow") is False
                        and conds.get("split_audit_clean") is True
                        and conds.get("registry_migrated") is True
                        and conds.get("gate_receipts_green") is False
                        and conds.get("consumers_census_valid") is False,
                        "got": {"ready": inflow.get("ready_for_set_inflow"),
                                "conditions": conds}})

        # f11 empty receipts list plus a garbage consumers census.
        receipts = _write(os.path.join(tmp, "empty_receipts.json"),
                          json.dumps({"leaves": []}))
        consumers = _write(os.path.join(tmp, "garbage_consumers.json"),
                           json.dumps({"garbage": True}))
        args = cli._argpack(orig=orig(), leaves=[leaf("leaf.v", BODY)],
                            boundary="main", orig_status="frozen-pending-retire",
                            order_txt=[order_live],
                            gate_receipts=receipts, consumers_json=consumers)
        payload, err = cli.split_audit(args)
        conds = ((payload or {}).get("ready_for_set_inflow", {})
                 .get("conditions") or {})
        vectors.append({"id": "f11:empty-receipts-garbage-census",
                        "ok": err is None
                        and conds.get("gate_receipts_file_present") is True
                        and conds.get("gate_receipts_green") is False
                        and conds.get("consumers_census_file_present") is True
                        and conds.get("consumers_census_valid") is False
                        and ((payload or {}).get("ready_for_set_inflow", {})
                             .get("ready_for_set_inflow")) is False,
                        "got": conds})

        # f12 receipts present with one red leaf entry.
        receipts = _write(os.path.join(tmp, "red_receipts.json"), json.dumps(
            {"leaves": [{"rc": 1, "pa_closed": True,
                         "vo_magic": observe.MAGIC,
                         "mtime_vo_gt_v": True}]}))
        args = cli._argpack(orig=orig(), leaves=[leaf("leaf.v", BODY)],
                            boundary="main", orig_status="frozen-pending-retire",
                            order_txt=[order_live],
                            gate_receipts=receipts, consumers_json=None)
        payload, err = cli.split_audit(args)
        conds = ((payload or {}).get("ready_for_set_inflow", {})
                 .get("conditions") or {})
        vectors.append({"id": "f12:red-receipt-entry-blocks-inflow",
                        "ok": err is None
                        and conds.get("gate_receipts_green") is False
                        and ((payload or {}).get("ready_for_set_inflow", {})
                             .get("ready_for_set_inflow")) is False,
                        "got": conds})

        # f12b control: the full disk-verified chain is reachable.  The
        # receipt entry now names a REAL .vo (magic bytes, matching dual
        # SHA, .vo mtime >= .v mtime) plus kernel Closed PA evidence, the
        # registry is dual-book migrated, and the census module's .v
        # exists under the consumer root.
        leaf_path = os.path.join(tmp, "leaf.v")
        leaf_body = BODY
        leaf_vo = os.path.join(tmp, "leaf.vo")
        with open(leaf_vo, "wb") as fh:
            fh.write(bytes.fromhex(observe.MAGIC) + b"fixture-vo-payload")
        past = time.time() - 600
        os.utime(leaf_path, (past, past))
        os.utime(leaf_vo, (past + 60, past + 60))

        def _sha(path):
            with open(path, "rb") as fh:
                return hashlib.sha256(fh.read()).hexdigest()

        receipts = _write(os.path.join(tmp, "green_receipts.json"), json.dumps(
            {"leaves": [{"rc": 0,
                         "vo_path": leaf_vo, "src_path": leaf_path,
                         "vo_sha256": _sha(leaf_vo),
                         "src_sha256": _sha(leaf_path),
                         "pa_closed": True,
                         "pa_output": "Closed under the global context"}]}))
        _write(os.path.join(tmp, "consumer_mod.v"), BODY)
        consumers = _write(os.path.join(tmp, "good_consumers.json"), json.dumps(
            {"consumers": [{"module": "consumer_mod",
                            "minimal_deps": ["leaf"]}]}))
        args = cli._argpack(orig=orig(), leaves=[leaf_path],
                            boundary="main", orig_status="frozen-pending-retire",
                            order_txt=[order_a, order_b],
                            coqproject=[proj_a, proj_b],
                            gate_receipts=receipts, consumers_json=consumers)
        payload, err = cli.split_audit(args)
        inflow = (payload or {}).get("ready_for_set_inflow", {})
        vectors.append({"id": "f12b:green-chain-inflow-reachable",
                        "ok": err is None
                        and inflow.get("ready_for_set_inflow") is True
                        and all(v is True for v in
                                (inflow.get("conditions") or {}).values())
                        and (payload or {}).get("release_verdict")
                        == "RelSetInflowAuthorized",
                        "got": {"inflow": inflow,
                                "release": (payload or {})
                                .get("release_verdict")}})


def stanza_route(vectors):
    with tempfile.TemporaryDirectory(prefix="split-audit-route-") as tmp:
        # Main-exempt observation: refuses at set, rides as advisory at
        # main where the B4 no-cutpoint prescription takes over (PASS).
        obs = {"schema": "heavy-observation/1", "boundary": "set", "files": [
            {"path": "x.v", "bytes": 5000,
             "tokens": {"forbidden_hits": ["Parameter"],
                        "has_vm_cast_no_check": False,
                        "imports_reals_or_classic": False},
             "driver": {"proof_const_in_list": []},
             "audit_prints": {"present": False},
             "compile": {"ran": False, "rc": None, "stderr_bytes": None},
             "proofs": [{"tactic_seq": ["vm_compute", "reflexivity"]}],
             "require_edges": {"internal_deps": [], "external_deps": []}}]}
        obs_path = _write(os.path.join(tmp, "obs_main_exempt.json"),
                          json.dumps(obs))
        rc_set, out_set, err_set = _run_cli(
            ["--action", "route", "--obs-json", obs_path, "--boundary", "set"])
        rc_main, out_main, err_main = _run_cli(
            ["--action", "route", "--obs-json", obs_path,
             "--boundary", "main"])
        try:
            payload_set = json.loads(out_set)
            payload_main = json.loads(out_main)
        except ValueError:
            payload_set = payload_main = None
        vectors.append({"id": "route:cli-boundary-main-vs-set-differ",
                        "ok": rc_set == 1 and rc_main == 0
                        and payload_set is not None and payload_main is not None
                        and payload_set["decision"] == "RefuseN0"
                        and payload_main["decision"] == "NoCutpointNoSplit"
                        and payload_set["verdict"] == "RED"
                        and payload_main["verdict"] == "PASS"
                        and payload_set.get("boundary") == "set"
                        and payload_main.get("boundary") == "main"
                        and out_set != out_main,
                        "got": {"rc_set": rc_set, "rc_main": rc_main,
                                "set": err_set and out_set[:200]
                                or (payload_set or {}).get("decision"),
                                "main": err_main and out_main[:200]
                                or (payload_main or {}).get("decision")}})

        # No decidable branch: typed insufficient red at rc=1.
        obs2 = {"schema": "heavy-observation/1", "boundary": "main",
                "files": [
                    {"path": "y.v", "bytes": 5000,
                     "tokens": {"forbidden_hits": [],
                                "has_vm_cast_no_check": False,
                                "imports_reals_or_classic": False},
                     "driver": {"proof_const_in_list": []},
                     "audit_prints": {"present": False},
                     "compile": {"ran": False, "rc": None,
                                 "stderr_bytes": None},
                     "proofs": [{"tactic_seq": ["induction", "rewrite"]}],
                     "require_edges": {"internal_deps": [],
                                       "external_deps": []}}]}
        obs2_path = _write(os.path.join(tmp, "obs_insufficient.json"),
                           json.dumps(obs2))
        rc, out, err = _run_cli(
            ["--action", "route", "--obs-json", obs2_path,
             "--boundary", "main"])
        try:
            payload = json.loads(out)
        except ValueError:
            payload = None
        vectors.append({"id": "route:cli-insufficient-red-rc1",
                        "ok": rc == 1 and payload is not None
                        and payload.get("verdict") == "RED"
                        and payload.get("decision") == "InsufficientEvidence"
                        and payload.get("code") == "E-ROUTE-INSUFFICIENT-EVIDENCE"
                        and payload.get("hard_reds")
                        and payload["hard_reds"][0]["code"]
                        == "E-ROUTE-INSUFFICIENT-EVIDENCE",
                        "got": {"rc": rc,
                                "verdict": (payload or {}).get("verdict"),
                                "code": (payload or {}).get("code")}})


def main(argv=None):
    vectors = []
    stanza_fixtures(vectors)
    stanza_route(vectors)
    fails = [v for v in vectors if not v["ok"]]
    for v in vectors:
        print("[%s] %s %s" % ("PASS" if v["ok"] else "FAIL", v["id"],
                              json.dumps(v.get("got"), sort_keys=True)
                              if not v["ok"] else ""))
    print("T-SPLIT-AUDIT-REGRESSION %s (%d vectors, %d FAIL)"
          % ("PASS" if not fails else "FAIL", len(vectors), len(fails)))
    return 0 if not fails else 1


if __name__ == "__main__":
    sys.exit(main())
