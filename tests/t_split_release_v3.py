#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""t_split_release_v3.py - standing attack-and-legit matrix for the
split-audit true-migration semantics (work order 4.1 / 4.2 / 4.5,
split_release_gate.v model 3).

Stanza 1 (in-process, cli.split_audit) pins the judgment level:

  s01  the work-order 4.1 forged end-to-end fixture: self-written
       receipts JSON with no vo_path, a census module that names no
       real .v, deps still on the retired orig stem, and the orig
       monolith still registered beside the new leaf in both order
       books with no _CoqProject at all
       -> the six forged booleans of f616c33 all collapse:
       split_audit_clean / gate_receipts_green / consumers_census_valid
       / registry_migrated / ready_for_set_inflow are False and the
       typed reds DUAL-REGISTRATION-PRESENT,
       REGISTRY-DUAL-BOOK-INCOMPLETE and CONSUMER-STILL-DEPENDS-ON-ORIG
       are on the payload
  s02  a clean dual-book migrated family with the inflow not ready and
       not requested stays release_verdict RelAuditPassOnly at exit 0:
       a plain PASS can never disguise itself as an inflow
       authorization
  s03  work-order 4.5 escape: a leaf family that drops the Section
       Variable and the Ltac its proof body calls
       -> CONTEXT-ITEM-MISMATCH hard red (the old code passed this
       forged form because the pre-declaration context belonged to no
       block)
  s04  work-order 4.5 legit form: the same family with a legal
       Section/End unwrap (balanced wrapper, empty item multiset)
       -> PASS, verbatim and context multisets equal, no
       SECTION-UNBALANCED red
  s05  _receipts_green disk verification: junk-magic .vo, right magic
       with a wrong src sha, and an inverted mtime are all not green;
       a real .vo whose first 8 bytes carry the 9.3 magic with matching
       dual SHA and a newer mtime plus kernel Closed PA evidence is
       green
  s06  _consumers_valid: a module with no .v under the consumer root is
       invalid, a minimal_deps entry naming the retired orig stem is
       invalid plus the CONSUMER-STILL-DEPENDS-ON-ORIG red, and a
       module whose .v exists with deps inside the leaf family is valid

Stanza 2 (CLI subprocess) pins the release verdict face, including the
work-order 4.2 F1-F4 slim-equiv matrix (statement heads preserved, the
proof body rewritten vm_compute over a real bridge file):

  f1  pin SHA-256 not forwarded          -> rc=1 RED,
      E-SLIM-EQUIV-PIN-SHA-MISSING (pin_sha_expected False, never a
      defaulted True) and the md5-less bridge is
      E-SLIM-BRIDGE-HASH-UNPINNED
  f2  pin SHA forwarded and correct, bridge without md5
                                          -> rc=1 RED,
      E-SLIM-BRIDGE-HASH-UNPINNED (pin_sha_match True,
      unhashed_bridges 1)
  f3  no pin SHA, bridge md5 forwarded and correct (f3b)
                                          -> rc=1 RED,
      E-SLIM-EQUIV-PIN-SHA-MISSING (bridge conjuncts green, the pin
      conjunct refuses)
  f4  pin SHA + bridge md5 + kernel Closed PA evidence all forwarded
                                          -> rc=0 PASS with all eight
      model-3 conjuncts True and release_verdict RelAuditPassOnly
  s07  the 4.1 forged fixture through the CLI with
      --require-set-inflow -> rc=1 verdict RED (the forged
      ready_for_set_inflow=True path of f616c33 is dead end to end)
  s08  the 4.5 escape through the CLI -> rc=1 verdict RED
  s09  the Section unwrap through the CLI -> rc=0 verdict PASS
  s10  frozen-pending-retire through the CLI with the orig stem still
      inside both books -> rc=1 and DUAL-REGISTRATION-PRESENT; with
      the true-migrated dual books the same family is rc=0 with
      registry_migrated True

Zero network, zero writes outside caller-named temp directories.
Exit codes: 0 = every vector holds; 1 = any red (each red named on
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
import cli  # noqa: E402
import observe  # noqa: E402

CLI = os.path.join(REPO, "verify", "heavy_gate", "cli.py")

FORGED_RECEIPTS = {"leaves": [{"rc": 0, "pa_closed": True,
                               "vo_magic": observe.MAGIC,
                               "mtime_vo_gt_v": True}]}
FORGED_CENSUS = {"consumers": [{"module": "nonexistent_module_xyz",
                                "minimal_deps": ["orig"]}]}

ESCAPE_ORIG = ("Section S.\n"
               "Variable secret_ctx : nat.\n"
               "Ltac magic_tac := reflexivity.\n"
               "Definition a := 1.\n"
               "Lemma thm_a : a = 1. Proof. magic_tac. Qed.\n"
               "End S.\n")
ESCAPE_LEAF = ("Definition a := 1.\n"
               "Lemma thm_a : a = 1. Proof. magic_tac. Qed.\n")

UNWRAP_ORIG = ("Section S.\n"
               "Definition d1 := 1.\n"
               "Lemma thm1 : d1 = 1. Proof. reflexivity. Qed.\n"
               "End S.\n")
UNWRAP_LEAF = ("Definition d1 := 1.\n"
               "Lemma thm1 : d1 = 1. Proof. reflexivity. Qed.\n")

SLIM_ORIG = ("Definition two : nat := 2.\n"
             "Theorem t_two : two = 2. Proof. reflexivity. Qed.\n")
SLIM_LEAF = ("Definition two : nat := 2.\n"
             "Theorem t_two : two = 2. Proof. vm_compute. reflexivity. Qed.\n")
SLIM_BRIDGE = "certified equivalence bridge for t_two\n"


def _write(path, text):
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(text)
    return path


def _write_bytes(path, data):
    with open(path, "wb") as fh:
        fh.write(data)
    return path


def _sha256(path):
    with open(path, "rb") as fh:
        return hashlib.sha256(fh.read()).hexdigest()


def _codes(payload):
    return [h["code"] for h in (payload or {}).get("hard_reds", [])]


def _run_cli(argv):
    proc = subprocess.run(
        [sys.executable, "-I", "-B", CLI] + argv,
        stdout=subprocess.PIPE, stderr=subprocess.PIPE,
        cwd=REPO, timeout=120)
    return proc.returncode, proc.stdout.decode("utf-8", "replace"), \
        proc.stderr.decode("utf-8", "replace")


def _forged_fixture(tmp):
    """The exact work-order 4.1 end-to-end forged fixture: self-written
    receipt booleans, a census module with no file, deps on the retired
    orig, and the orig monolith still in both order books."""
    orig = _write(os.path.join(tmp, "orig.v"), "Definition a := 1.\n")
    new_a = _write(os.path.join(tmp, "new_a.v"), "Definition a := 1.\n")
    o1 = _write(os.path.join(tmp, "o1.txt"), "orig.v\nnew_a.v\n")
    o2 = _write(os.path.join(tmp, "o2.txt"), "orig.v\nnew_a.v\n")
    receipts = _write(os.path.join(tmp, "receipts.json"),
                      json.dumps(FORGED_RECEIPTS))
    census = _write(os.path.join(tmp, "cons.json"),
                    json.dumps(FORGED_CENSUS))
    return {"orig": orig, "leaves": [new_a], "boundary": "main",
            "orig_status": "frozen-pending-retire",
            "order_txt": [o1, o2], "gate_receipts": receipts,
            "consumers_json": census}


def _slim_fixture(tmp, bridge_md5=False, bridge_pa=False):
    """Statement-preserving slim family: the proof body is rewritten to
    vm_compute and the bridge lives on disk; the pin carries whichever
    evidence fields the caller asks for."""
    orig = _write(os.path.join(tmp, "slim_orig.v"), SLIM_ORIG)
    leaf = _write(os.path.join(tmp, "slim_leaf.v"), SLIM_LEAF)
    bridge = _write(os.path.join(tmp, "bridge_t_two.txt"), SLIM_BRIDGE)
    entry = {"path": bridge}
    if bridge_md5:
        entry["md5"] = hashlib.md5(SLIM_BRIDGE.encode("utf-8")).hexdigest()
    if bridge_pa:
        entry["pa_closed"] = True
        entry["pa_output"] = cli.PA_CLOSED_SENTENCE
    pin = _write(os.path.join(tmp, "pins.json"),
                 json.dumps({"schema": cli.SLIM_PIN_SCHEMA,
                             "bridges": [entry]}))
    return orig, leaf, pin, bridge


def stanza_judgments(vectors):
    with tempfile.TemporaryDirectory(prefix="split-release-v3-") as tmp:
        # s01 the forged end-to-end fixture collapses at the judgment
        # level: every forged boolean is False and the three typed reds
        # are on the payload.
        fx = _forged_fixture(tmp)
        payload, err = cli.split_audit(cli._argpack(**fx))
        inflow = (payload or {}).get("ready_for_set_inflow", {})
        conds = inflow.get("conditions") or {}
        codes = _codes(payload)
        vectors.append({"id": "s01:workorder-forged-inflow-collapses",
                        "ok": err is None
                        and inflow.get("ready_for_set_inflow") is False
                        and conds.get("split_audit_clean") is False
                        and conds.get("gate_receipts_green") is False
                        and conds.get("consumers_census_valid") is False
                        and conds.get("registry_migrated") is False
                        and "DUAL-REGISTRATION-PRESENT" in codes
                        and "REGISTRY-DUAL-BOOK-INCOMPLETE" in codes
                        and "CONSUMER-STILL-DEPENDS-ON-ORIG" in codes,
                        "got": {"ready": inflow
                                .get("ready_for_set_inflow"),
                                "conditions": conds, "codes": codes}})

        # s02 a clean audit with the inflow NOT ready and NOT requested
        # stays the audit-pass-only verdict at exit 0: the plain PASS
        # can never disguise itself as an inflow authorization.
        clean_orig = _write(os.path.join(tmp, "clean_orig.v"),
                            "Definition a := 1.\n")
        clean_leaf = _write(os.path.join(tmp, "clean_leaf.v"),
                            "Definition a := 1.\n")
        co1 = _write(os.path.join(tmp, "co1.txt"), "clean_leaf.v\n")
        co2 = _write(os.path.join(tmp, "co2.txt"), "clean_leaf.v\n")
        cp1 = _write(os.path.join(tmp, "cp1.txt"), "clean_leaf.v\n")
        cp2 = _write(os.path.join(tmp, "cp2.txt"), "clean_leaf.v\n")
        payload, err = cli.split_audit(cli._argpack(
            orig=clean_orig, leaves=[clean_leaf], boundary="main",
            orig_status="frozen-pending-retire",
            order_txt=[co1, co2], coqproject=[cp1, cp2]))
        vectors.append({"id": "s02:audit-pass-only-never-fakes-inflow",
                        "ok": err is None
                        and payload.get("release_verdict")
                        == "RelAuditPassOnly"
                        and payload.get("rel_exit_code") == 0
                        and payload.get("ready_for_set_inflow", {})
                        .get("ready_for_set_inflow") is False
                        and (payload.get("ready_for_set_inflow", {})
                             .get("conditions", {})
                             .get("registry_migrated")) is True,
                        "got": {"release": (payload or {})
                                .get("release_verdict"),
                                "exit": (payload or {}).get("rel_exit_code"),
                                "ready": (payload or {})
                                .get("ready_for_set_inflow", {})
                                .get("ready_for_set_inflow")}})

        # s03 the 4.5 context escape: dropped Variable and Ltac break
        # the context-item multiset.
        esc_orig = _write(os.path.join(tmp, "esc_orig.v"), ESCAPE_ORIG)
        esc_leaf = _write(os.path.join(tmp, "esc_leaf.v"), ESCAPE_LEAF)
        payload, err = cli.split_audit(cli._argpack(
            orig=esc_orig, leaves=[esc_leaf], boundary="set"))
        vectors.append({"id": "s03:dropped-context-escape-red",
                        "ok": err is None
                        and "CONTEXT-ITEM-MISMATCH" in _codes(payload)
                        and payload.get("context_mset_equal") is False,
                        "got": {"codes": err or _codes(payload),
                                "context_equal": (payload or {})
                                .get("context_mset_equal")}})

        # s04 the legal Section/End unwrap stays green.
        unwrap_orig = _write(os.path.join(tmp, "unwrap_orig.v"), UNWRAP_ORIG)
        unwrap_leaf = _write(os.path.join(tmp, "unwrap_leaf.v"), UNWRAP_LEAF)
        payload, err = cli.split_audit(cli._argpack(
            orig=unwrap_orig, leaves=[unwrap_leaf], boundary="set"))
        vectors.append({"id": "s04:legal-section-unwrap-pass",
                        "ok": err is None
                        and _codes(payload) == []
                        and payload.get("verbatim_mset_equal") is True
                        and payload.get("context_mset_equal") is True
                        and not any(h["code"] == "SECTION-UNBALANCED"
                                    for h in (payload or {})
                                    .get("hard_reds", [])),
                        "got": {"codes": err or _codes(payload)}})

        # s05 disk-verified receipts: forged magic, forged sha, and an
        # inverted mtime are all not green; the honest artifact is.
        src = _write(os.path.join(tmp, "leaf.v"), "Definition a := 1.\n")
        good_vo = _write_bytes(os.path.join(tmp, "good.vo"),
                               bytes.fromhex(observe.MAGIC) + b"payload")
        bad_magic_vo = _write_bytes(os.path.join(tmp, "bad_magic.vo"),
                                     b"\x00" * 8 + b"payload")
        past = time.time() - 600

        def _receipt_entry(vo, src, src_sha=None):
            return {"rc": 0, "vo_path": vo, "src_path": src,
                    "vo_sha256": _sha256(vo),
                    "src_sha256": src_sha or _sha256(src),
                    "pa_closed": True,
                    "pa_output": cli.PA_CLOSED_SENTENCE}

        def _receipts_green_with(entry):
            path = _write(os.path.join(tmp, "probe_receipts.json"),
                          json.dumps({"leaves": [entry]}))
            notes = []
            return cli._receipts_green(path, notes), notes

        green, _ = _receipts_green_with(_receipt_entry(bad_magic_vo, src))
        vectors.append({"id": "s05a:forged-magic-not-green",
                        "ok": green is False, "got": green})
        green, _ = _receipts_green_with(_receipt_entry(good_vo, src,
                                                       src_sha="0" * 64))
        vectors.append({"id": "s05b:forged-src-sha-not-green",
                        "ok": green is False, "got": green})
        stale_vo = _write_bytes(os.path.join(tmp, "stale.vo"),
                                bytes.fromhex(observe.MAGIC) + b"payload")
        os.utime(stale_vo, (past, past))
        green, notes = _receipts_green_with(_receipt_entry(stale_vo, src))
        vectors.append({"id": "s05c:inverted-mtime-not-green",
                        "ok": green is False and any("mtime" in n
                                                     for n in notes),
                        "got": {"green": green, "notes": notes}})
        os.utime(src, (past, past))
        os.utime(good_vo, (past + 60, past + 60))
        green, notes = _receipts_green_with(_receipt_entry(good_vo, src))
        vectors.append({"id": "s05d:real-artifact-green",
                        "ok": green is True and notes == [],
                        "got": {"green": green, "notes": notes}})

        # s06 consumer census: no .v under the root is invalid, a dep on
        # the retired orig stem is the typed red, the honest module is
        # valid.
        census_root = tempfile.mkdtemp(prefix="split-release-v3-cons-")
        _write(os.path.join(census_root, "consumer_mod.v"),
               "Require Import leaf.\nDefinition use := 1.\n")
        census = _write(os.path.join(census_root, "census.json"), json.dumps(
            {"consumers": [{"module": "ghost_mod",
                            "minimal_deps": ["leaf"]}]}))
        reds = []
        notes = []
        ok = cli._consumers_valid(census, notes, {"leaf"}, "orig", reds)
        vectors.append({"id": "s06a:census-module-without-v-invalid",
                        "ok": ok is False, "got": {"valid": ok,
                                                   "notes": notes}})
        census = _write(os.path.join(census_root, "census2.json"), json.dumps(
            {"consumers": [{"module": "consumer_mod",
                            "minimal_deps": ["orig"]}]}))
        reds = []
        notes = []
        ok = cli._consumers_valid(census, notes, {"leaf"}, "orig", reds)
        vectors.append({"id": "s06b:dep-on-retired-orig-red",
                        "ok": ok is False
                        and [h["code"] for h in reds]
                        == ["CONSUMER-STILL-DEPENDS-ON-ORIG"],
                        "got": {"valid": ok, "reds": reds, "notes": notes}})
        census = _write(os.path.join(census_root, "census3.json"), json.dumps(
            {"consumers": [{"module": "consumer_mod",
                            "minimal_deps": ["leaf"]}]}))
        reds = []
        notes = []
        ok = cli._consumers_valid(census, notes, {"leaf"}, "orig", reds)
        vectors.append({"id": "s06c:honest-census-valid",
                        "ok": ok is True and reds == [],
                        "got": {"valid": ok, "reds": reds}})


def stanza_cli(vectors):
    with tempfile.TemporaryDirectory(prefix="split-release-v3-cli-") as tmp:
        # s07 the forged fixture with --require-set-inflow: rc=1 RED.
        fx = _forged_fixture(tmp)
        argv = ["--action", "split-audit", "--boundary", "main",
                "--target", fx["orig"], "--orig", fx["orig"],
                "--leaves"] + fx["leaves"] + \
               ["--order-txt"] + fx["order_txt"] + \
               ["--orig-status", "frozen-pending-retire",
                "--gate-receipts", fx["gate_receipts"],
                "--consumers-json", fx["consumers_json"],
                "--require-set-inflow"]
        rc, out, err = _run_cli(argv)
        try:
            payload = json.loads(out)
        except ValueError:
            payload = {}
        vectors.append({"id": "s07:cli-forged-inflow-required-red",
                        "ok": rc == 1 and payload.get("verdict") == "RED"
                        and payload.get("ready_for_set_inflow", {})
                        .get("ready_for_set_inflow") is False,
                        "got": {"rc": rc, "verdict": payload.get("verdict"),
                                "stderr": err[-200:]}})

        # s08 the 4.5 escape through the CLI: rc=1 RED.
        esc_orig = _write(os.path.join(tmp, "esc_orig.v"), ESCAPE_ORIG)
        esc_leaf = _write(os.path.join(tmp, "esc_leaf.v"), ESCAPE_LEAF)
        rc, out, err = _run_cli(["--action", "split-audit", "--boundary",
                                 "set", "--target", esc_orig,
                                 "--orig", esc_orig,
                                 "--leaves", esc_leaf])
        try:
            payload = json.loads(out)
        except ValueError:
            payload = {}
        vectors.append({"id": "s08:cli-context-escape-red",
                        "ok": rc == 1 and payload.get("verdict") == "RED"
                        and "CONTEXT-ITEM-MISMATCH"
                        in [h["code"] for h in payload.get("hard_reds", [])],
                        "got": {"rc": rc,
                                "codes": [h.get("code") for h in
                                          payload.get("hard_reds", [])]}})

        # s09 the legal Section unwrap through the CLI: rc=0 PASS.
        unwrap_orig = _write(os.path.join(tmp, "unwrap_orig.v"), UNWRAP_ORIG)
        unwrap_leaf = _write(os.path.join(tmp, "unwrap_leaf.v"), UNWRAP_LEAF)
        rc, out, err = _run_cli(["--action", "split-audit", "--boundary",
                                 "set", "--target", unwrap_orig,
                                 "--orig", unwrap_orig,
                                 "--leaves", unwrap_leaf])
        try:
            payload = json.loads(out)
        except ValueError:
            payload = {}
        vectors.append({"id": "s09:cli-section-unwrap-pass",
                        "ok": rc == 0 and payload.get("verdict") == "PASS"
                        and payload.get("verbatim_mset_equal") is True,
                        "got": {"rc": rc, "verdict": payload.get("verdict"),
                                "stderr": err[-200:]}})

        # s10 frozen-pending-retire through the CLI: orig still inside
        # both books is the DUAL-REGISTRATION-PRESENT red; the true
        # migrated dual books let the same family pass.
        mig_orig = _write(os.path.join(tmp, "mig_orig.v"),
                          "Definition a := 1.\n")
        mig_leaf = _write(os.path.join(tmp, "mig_leaf.v"),
                          "Definition a := 1.\n")
        o1 = _write(os.path.join(tmp, "m1.txt"), "mig_orig.v\nmig_leaf.v\n")
        o2 = _write(os.path.join(tmp, "m2.txt"), "mig_orig.v\nmig_leaf.v\n")
        rc, out, err = _run_cli(["--action", "split-audit", "--boundary",
                                 "set", "--target", mig_orig,
                                 "--orig", mig_orig,
                                 "--leaves", mig_leaf,
                                 "--order-txt", o1, o2,
                                 "--orig-status", "frozen-pending-retire"])
        try:
            payload = json.loads(out)
        except ValueError:
            payload = {}
        vectors.append({"id": "s10a:cli-transitional-dual-registration-red",
                        "ok": rc == 1 and payload.get("verdict") == "RED"
                        and "DUAL-REGISTRATION-PRESENT"
                        in [h["code"] for h in payload.get("hard_reds", [])],
                        "got": {"rc": rc,
                                "codes": [h.get("code") for h in
                                          payload.get("hard_reds", [])]}})
        o1 = _write(os.path.join(tmp, "m3.txt"), "mig_leaf.v\n")
        o2 = _write(os.path.join(tmp, "m4.txt"), "mig_leaf.v\n")
        p1 = _write(os.path.join(tmp, "p1.proj"), "mig_leaf.v\n")
        p2 = _write(os.path.join(tmp, "p2.proj"), "mig_leaf.v\n")
        rc, out, err = _run_cli(["--action", "split-audit", "--boundary",
                                 "main", "--target", mig_orig,
                                 "--orig", mig_orig,
                                 "--leaves", mig_leaf,
                                 "--order-txt", o1, o2,
                                 "--coqproject", p1, p2,
                                 "--orig-status", "frozen-pending-retire"])
        try:
            payload = json.loads(out)
        except ValueError:
            payload = {}
        migrated = ((payload.get("ready_for_set_inflow") or {})
                    .get("conditions") or {}).get("registry_migrated")
        vectors.append({"id": "s10b:cli-true-migration-pass",
                        "ok": rc == 0 and payload.get("verdict") == "PASS"
                        and migrated is True,
                        "got": {"rc": rc, "verdict": payload.get("verdict"),
                                "registry_migrated": migrated}})

        # f1-f3 the work-order 4.2 slim matrix: every hash-omission
        # combination refuses.
        f_orig, f_leaf, f_pin, f_bridge = _slim_fixture(tmp)
        pin_sha = _sha256(f_pin)
        rc, out, err = _run_cli(["--action", "split-audit", "--boundary",
                                 "set", "--target", f_orig,
                                 "--orig", f_orig, "--leaves", f_leaf,
                                 "--mode", "slim-equiv",
                                 "--equiv-pins", f_pin])
        try:
            payload = json.loads(out)
        except ValueError:
            payload = {}
        con = (payload.get("slim_equiv_conjuncts") or {})
        vectors.append({"id": "f1:cli-slim-no-pin-sha-red",
                        "ok": rc == 1 and payload.get("verdict") == "RED"
                        and con.get("pin_sha_expected") is False
                        and "E-SLIM-EQUIV-PIN-SHA-MISSING"
                        in [h["code"] for h in payload.get("hard_reds", [])]
                        and "E-SLIM-BRIDGE-HASH-UNPINNED"
                        in [h["code"] for h in payload.get("hard_reds", [])],
                        "got": {"rc": rc, "conjuncts": con,
                                "codes": [h.get("code") for h in
                                          payload.get("hard_reds", [])]}})
        rc, out, err = _run_cli(["--action", "split-audit", "--boundary",
                                 "set", "--target", f_orig,
                                 "--orig", f_orig, "--leaves", f_leaf,
                                 "--mode", "slim-equiv",
                                 "--equiv-pins", f_pin,
                                 "--equiv-pin-sha256", pin_sha])
        try:
            payload = json.loads(out)
        except ValueError:
            payload = {}
        con = (payload.get("slim_equiv_conjuncts") or {})
        vectors.append({"id": "f2:cli-slim-unhashed-bridge-red",
                        "ok": rc == 1 and payload.get("verdict") == "RED"
                        and con.get("pin_sha_match") is True
                        and con.get("unhashed_bridges") == 1
                        and "E-SLIM-BRIDGE-HASH-UNPINNED"
                        in [h["code"] for h in payload.get("hard_reds", [])],
                        "got": {"rc": rc, "conjuncts": con,
                                "codes": [h.get("code") for h in
                                          payload.get("hard_reds", [])]}})
        # f3 proper (work-order 4.2 F3): the bridge md5 IS forwarded and
        # correct but the pin SHA is still absent -> the pin conjunct
        # refuses while the bridge conjuncts themselves are green.
        _, _, f3_pin, f3_bridge = _slim_fixture(tmp, bridge_md5=True)
        f3_orig = _write(os.path.join(tmp, "f3_orig.v"), SLIM_ORIG)
        f3_leaf = _write(os.path.join(tmp, "f3_leaf.v"), SLIM_LEAF)
        rc, out, err = _run_cli(["--action", "split-audit", "--boundary",
                                 "set", "--target", f3_orig,
                                 "--orig", f3_orig, "--leaves", f3_leaf,
                                 "--mode", "slim-equiv",
                                 "--equiv-pins", f3_pin])
        try:
            payload = json.loads(out)
        except ValueError:
            payload = {}
        con = (payload.get("slim_equiv_conjuncts") or {})
        vectors.append({"id": "f3b:cli-slim-sha-absent-md5-present-red",
                        "ok": rc == 1 and payload.get("verdict") == "RED"
                        and con.get("pin_sha_expected") is False
                        and con.get("unhashed_bridges") == 0
                        and con.get("bridge_hash_mismatch") == 0
                        and con.get("bridge_count", 0) > 0
                        and "E-SLIM-EQUIV-PIN-SHA-MISSING"
                        in [h["code"] for h in payload.get("hard_reds", [])],
                        "got": {"rc": rc, "conjuncts": con,
                                "codes": [h.get("code") for h in
                                          payload.get("hard_reds", [])]}})

        # f4 the legal form: pin sha + bridge md5 + kernel Closed PA
        # evidence -> rc=0 PASS with all eight model-3 conjuncts true.
        _, _, f4_pin, f4_bridge = _slim_fixture(tmp, bridge_md5=True,
                                                bridge_pa=True)
        f4_orig = _write(os.path.join(tmp, "f4_orig.v"), SLIM_ORIG)
        f4_leaf = _write(os.path.join(tmp, "f4_leaf.v"), SLIM_LEAF)
        rc, out, err = _run_cli(["--action", "split-audit", "--boundary",
                                 "set", "--target", f4_orig,
                                 "--orig", f4_orig, "--leaves", f4_leaf,
                                 "--mode", "slim-equiv",
                                 "--equiv-pins", f4_pin,
                                 "--equiv-pin-sha256", _sha256(f4_pin)])
        try:
            payload = json.loads(out)
        except ValueError:
            payload = {}
        con = (payload.get("slim_equiv_conjuncts") or {})
        eight = all(con.get(k) for k in
                    ("pin_sha_expected", "pin_sha_match",
                     "stmt_heads_eq", "bridges_pa_closed",
                     "mode_forwarded")) \
            and con.get("unhashed_bridges") == 0 \
            and con.get("bridge_hash_mismatch") == 0 \
            and con.get("bridge_count", 0) > 0
        vectors.append({"id": "f4:cli-slim-legal-form-pass",
                        "ok": rc == 0 and payload.get("verdict") == "PASS"
                        and eight
                        and payload.get("release_verdict")
                        == "RelAuditPassOnly",
                        "got": {"rc": rc, "verdict": payload.get("verdict"),
                                "conjuncts": con, "stderr": err[-200:]}})


def main(argv=None):
    vectors = []
    stanza_judgments(vectors)
    stanza_cli(vectors)
    fails = [v for v in vectors if not v["ok"]]
    for v in vectors:
        print("[%s] %s %s" % ("PASS" if v["ok"] else "FAIL", v["id"],
                              json.dumps(v.get("got"), sort_keys=True)
                              if not v["ok"] else ""))
    print("T-SPLIT-RELEASE-V3 %s (%d vectors, %d FAIL)"
          % ("PASS" if not fails else "FAIL", len(vectors), len(fails)))
    return 0 if not fails else 1


if __name__ == "__main__":
    sys.exit(main())
