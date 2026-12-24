#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""t_rsi_exec.py - the t_rsi_exec suite case body (standalone).

The 20261224 RW-UPG6-20261224 wave V-2 hookup: wires the SETCI-RSI
prescription execution face (tools/rsi_exec.py, rsi-exec/1 dry-run) into
the standing suite as case t_rsi_exec.  The RW-UPG7-20261224 wave W-4
increment extends the case to four stanzas, each keeping its own rc so
no red masks another:

  stanza 1 - the face's frozen W1-W13 selftest (temp fixtures, git-init
    repos with GIT_CONFIG_GLOBAL/GIT_CONFIG_SYSTEM cleared, zero
    network: the liveness probe rides the injected mock seam); W9-W13
    are the fire-authorization vectors;
  stanza 2 - the live PASS shape over the real tree: the frozen
    acceptance invocation (--mode dry-run --prescription push-canon)
    answers rc 0, verdict PASS, the eight-anchor gate 8/8 green, and
    the full P1-P8 + NET-HEAL step roster present - the standing proof
    the SETCI-RSI prescriptions are callable;
  stanza 3 - the live refusal shape over the real tree: a manifest
    naming an absent file refuses rc 1 with the typed E-STAGE-MISMATCH
    code and the rsi-exec/1 receipt still lands on stdout (fail loud,
    evidence kept);
  stanza 4 - the live authorization refusal shapes over the real tree
    (W-4): a fire request with no verifiable grant refuses rc 1 with
    the typed E-FIRE-NOT-AUTHORIZED code and the receipt still lands,
    in both the absent-request and the incomplete-request forms - the
    default answer without a verifiable request is the typed refusal,
    and no fire executes anywhere.

The dry-run face never fires (no fire mode exists; fire-authorize is a
check that renders the command list, never an execution): zero network,
writes only to caller-named temp paths outside the repository.  Spawned
children ride sys.executable with -I -B and PYTHONDONTWRITEBYTECODE=1
(no __pycache__ fallout - the rec6-v7 GAP-2 observation).

Exit-codes.  0 = all four stanzas green; 1 = any red (every red named
on stdout).
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), os.pardir))
TOOL = os.path.join(REPO, "tools", "rsi_exec.py")


def spawn(argv, **kw):
    env = dict(os.environ)
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    return subprocess.run([sys.executable, "-I", "-B"] + argv,
                          env=env, timeout=300,
                          stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                          **kw)


def main():
    reds = []

    # stanza 1: the face's own frozen W1-W13 selftest.
    done = spawn([TOOL, "--selftest"])
    if done.returncode != 0 or b"RSI-EXEC-SELFTEST PASS" not in done.stdout:
        reds.append("selftest rc=%d stdout tail: %s"
                    % (done.returncode,
                       done.stdout.decode("utf-8", "replace")[-300:]))
    else:
        print("stanza1 selftest: RSI-EXEC-SELFTEST PASS")

    # stanza 2: the live PASS shape over the real tree (the frozen
    # acceptance invocation, receipt to a caller-owned temp path).
    tmpdir = tempfile.mkdtemp(prefix="rsi-exec-suite-")
    receipt_path = os.path.join(tmpdir, "receipt.json")
    try:
        done = spawn([TOOL, "--mode", "dry-run", "--repo", REPO,
                      "--prescription", "push-canon", "--files", "cw.sh",
                      "--seat", "t_rsi_exec", "--json", receipt_path])
        receipt = {}
        if os.path.isfile(receipt_path):
            with open(receipt_path, "r", encoding="utf-8") as handle:
                receipt = json.load(handle)
        gate = receipt.get("anchor_gate", {})
        steps = [row.get("step") for row in receipt.get("steps", [])]
        want_steps = {"P1", "NET-HEAL", "P2", "P3", "P4", "P5", "P6",
                      "P7", "P8"}
        ok = (done.returncode == 0
              and receipt.get("verdict") == "PASS"
              and receipt.get("schema") == "rsi-exec/1"
              and gate.get("declared") == 8 and gate.get("fail") == 0
              and gate.get("pass") == 8
              and want_steps.issubset(set(steps)))
        if not ok:
            reds.append("live PASS stanza rc=%d receipt verdict=%r gate=%r "
                        "steps=%r stdout tail: %s"
                        % (done.returncode, receipt.get("verdict"),
                           {k: gate.get(k) for k in
                            ("declared", "pass", "fail")},
                           steps,
                           done.stdout.decode("utf-8", "replace")[-300:]))
        else:
            print("stanza2 live PASS: rc 0 verdict PASS, anchors 8/8, "
                  "9-step chain present")
    finally:
        shutil.rmtree(tmpdir, ignore_errors=True)

    # stanza 3: the live refusal shape (absent named file) - rc 1 with
    # the typed E-STAGE-MISMATCH code, receipt still emitted.
    done = spawn([TOOL, "--mode", "dry-run", "--repo", REPO,
                  "--prescription", "push-canon",
                  "--files", "no-such-file-in-tree.txt"])
    out = done.stdout.decode("utf-8", "replace")
    ok = (done.returncode == 1
          and "E-STAGE-MISMATCH" in out
          and '"verdict": "FAIL"' in out
          and '"schema": "rsi-exec/1"' in out)
    if not ok:
        reds.append("live refusal stanza rc=%d stdout: %s"
                    % (done.returncode, out[-300:]))
    else:
        print("stanza3 live refusal: rc 1 E-STAGE-MISMATCH, receipt kept")

    # stanza 4: the live authorization refusal shapes over the real
    # tree (W-4) - no verifiable grant on the real tree is the typed
    # refusal, and the receipt still lands.  Both forms: a request
    # path that names no file, and a present-but-incomplete request
    # (no authorizer, no grant).  Receipts only to caller-owned temp
    # paths outside the repository.
    fire_dir = tempfile.mkdtemp(prefix="rsi-exec-fire-")
    try:
        fire_receipt = os.path.join(fire_dir, "fire-receipt.json")
        done = spawn([TOOL, "--mode", "fire-authorize", "--repo", REPO,
                      "--fire-request",
                      os.path.join(fire_dir, "no-such-request.json"),
                      "--seat", "t_rsi_exec", "--json", fire_receipt])
        out = done.stdout.decode("utf-8", "replace")
        ok = (done.returncode == 1
              and "E-FIRE-NOT-AUTHORIZED" in out
              and '"verdict": "FAIL"' in out
              and '"schema": "rsi-exec/1"' in out)
        if not ok:
            reds.append("fire absent-request stanza rc=%d stdout: %s"
                        % (done.returncode, out[-300:]))
        req_path = os.path.join(fire_dir, "fire-request.json")
        with open(req_path, "w", encoding="utf-8", newline="\n") as handle:
            json.dump({"schema": "rsi-fire-request/1",
                       "seat": "t_rsi_exec",
                       "prescription": "push-canon"}, handle)
        done = spawn([TOOL, "--mode", "fire-authorize", "--repo", REPO,
                      "--fire-request", req_path,
                      "--seat", "t_rsi_exec", "--json", fire_receipt])
        out = done.stdout.decode("utf-8", "replace")
        receipt = {}
        if os.path.isfile(fire_receipt):
            with open(fire_receipt, "r", encoding="utf-8") as handle:
                receipt = json.load(handle)
        codes = [row.get("code")
                 for row in receipt.get("failure_codes", [])]
        ok = (done.returncode == 1
              and receipt.get("schema") == "rsi-exec/1"
              and receipt.get("verdict") == "FAIL"
              and receipt.get("mode") == "fire-authorize"
              and codes == ["E-FIRE-NOT-AUTHORIZED"]
              and "E-FIRE-NOT-AUTHORIZED" in out)
        if not ok:
            reds.append("fire incomplete-request stanza rc=%d codes=%r "
                        "stdout: %s"
                        % (done.returncode, codes, out[-300:]))
        else:
            print("stanza4 fire refusal: rc 1 E-FIRE-NOT-AUTHORIZED "
                  "both forms, receipt kept")
    finally:
        shutil.rmtree(fire_dir, ignore_errors=True)

    if reds:
        for line in reds:
            print("FAIL: %s" % line)
    print("T-RSI-EXEC %s" % ("PASS" if not reds else "FAIL"))
    return 0 if not reds else 1


if __name__ == "__main__":
    sys.exit(main())
