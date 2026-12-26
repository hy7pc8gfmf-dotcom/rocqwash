#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""t_rsi_exec.py - the t_rsi_exec suite case body (standalone).

The 20261224 RW-UPG6-20261224 wave V-2 hookup: wires the SETCI-RSI
prescription execution face (tools/rsi_exec.py, rsi-exec/1 dry-run) into
the standing suite as case t_rsi_exec.  The RW-UPG7-20261224 wave W-4
increment added the live fire-authorization stanzas; the 20261225
M-0 restore reunites them with the heavy dry-run face (five stanzas,
each keeping its own rc so no red masks another):

  stanza 1 - the face's frozen W1-W21 selftest (temp fixtures, git-init
    repos with GIT_CONFIG_GLOBAL/GIT_CONFIG_SYSTEM cleared, zero
    network: the liveness probe rides the injected mock seam); W17-W21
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
  stanza 4 - the live fire-authorization shapes over the real tree
    (the M-0 restore), three real CLI assertions: (a) --mode
    fire-authorize with no --fire-request answers rc 1 with the typed
    E-FIRE-NOT-AUTHORIZED and stdout parses as the rsi-exec/1 receipt
    JSON carrying anchor_gate - never the argparse rc 2 usage error
    the fake-merge residue answered; (b) the prior dry-run receipt
    over this same tree feeds a valid rsi-fire-request/1 request -
    rc 0 with the AUTH step and the P4-P8 rows reading
    authorized-for-fire; (c) a tampered request refuses: a calling
    seat different from the request seat answers rc 1
    E-FIRE-NOT-AUTHORIZED and a request branch different from the
    certified branch answers rc 1 E-FIRE-RECEIPT-STALE;
  stanza 5 - the fake-merge tripwire: the four E-FIRE-* codes and the
    two restored fire functions must each keep a real (non-definition)
    reference in the face source - a constants-only or orphan-function
    residue answers zero references and fails the case.

The dry-run face never fires; fire-authorize is a check that renders
the command list, never an execution: zero network, writes only to
caller-named temp paths outside the repository.  Spawned children ride
sys.executable with -I -B and PYTHONDONTWRITEBYTECODE=1 (no
__pycache__ fallout - the rec6-v7 GAP-2 observation).

Exit-codes.  0 = all five stanzas green; 1 = any red (every red named
on stdout).
"""
import hashlib
import json
import os
import re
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


def _stdout_receipt(text):
    """Parse the first JSON value from the face stdout (the receipt
    lands after the FAIL lines; the FAIL details never carry braces)."""
    idx = text.find("{")
    if idx < 0:
        return {}
    try:
        doc, _ = json.JSONDecoder().raw_decode(text[idx:])
        return doc if isinstance(doc, dict) else {}
    except ValueError:
        return {}


def _receipt_branch(doc):
    """The branch the receipt certified, parsed from the P1
    verified-here reading (the deterministic receipt format)."""
    for row in doc.get("steps", []):
        if row.get("step") != "P1":
            continue
        if row.get("verdict") != "verified-here":
            return None
        reading = row.get("reading", "")
        if reading.startswith("branch "):
            rest = reading[len("branch "):]
            idx = rest.find(" at ")
            if idx > 0:
                return rest[:idx]
        return None
    return None


def main():
    reds = []

    # stanza 1: the face's own frozen W1-W21 selftest.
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

    # stanza 4: the live fire-authorization shapes (the M-0 restore) -
    # three real CLI assertions over the real tree, writes only to
    # caller-owned temp paths.
    tmpdir = tempfile.mkdtemp(prefix="rsi-exec-fire-")
    try:
        # (a) no verifiable request: rc 1 with the typed
        # E-FIRE-NOT-AUTHORIZED and the receipt JSON (anchor_gate
        # present) still on stdout - never the rc 2 usage error.
        done = spawn([TOOL, "--mode", "fire-authorize", "--repo", REPO,
                      "--seat", "t_rsi_exec"])
        out = done.stdout.decode("utf-8", "replace")
        doc = _stdout_receipt(out)
        codes = [row.get("code") for row in doc.get("failure_codes", [])]
        ok = (done.returncode == 1
              and "E-FIRE-NOT-AUTHORIZED" in out
              and doc.get("schema") == "rsi-exec/1"
              and doc.get("mode") == "fire-authorize"
              and doc.get("verdict") == "FAIL"
              and doc.get("rc") == 1
              and "anchor_gate" in doc
              and codes == ["E-FIRE-NOT-AUTHORIZED"])
        if not ok:
            reds.append("fire no-request stanza rc=%d stdout tail: %s"
                        % (done.returncode, out[-300:]))
        else:
            print("stanza4a fire no-request: rc 1 E-FIRE-NOT-AUTHORIZED, "
                  "receipt JSON with anchor_gate kept")

        # (b) one green authorization pass: the prior dry-run receipt
        # over this same tree feeds a valid fire request - rc 0 with
        # the AUTH step and the P4-P8 rows reading authorized-for-fire.
        dry_path = os.path.join(tmpdir, "dryrun.json")
        done = spawn([TOOL, "--mode", "dry-run", "--repo", REPO,
                      "--prescription", "push-canon", "--files", "cw.sh",
                      "--seat", "t_rsi_exec", "--json", dry_path])
        with open(dry_path, "r", encoding="utf-8") as handle:
            dry = json.load(handle)
        branch = _receipt_branch(dry)
        if dry.get("verdict") != "PASS" or not branch:
            reds.append("fire authorize stanza: prior dry-run receipt "
                        "verdict=%r branch=%r (the request needs both)"
                        % (dry.get("verdict"), branch))
        with open(os.path.join(REPO, "cw.sh"), "rb") as handle:
            digest = hashlib.sha256(handle.read()).hexdigest()
        req_path = os.path.join(tmpdir, "fire-request.json")
        with open(req_path, "w", encoding="utf-8", newline="\n") as handle:
            handle.write(json.dumps({
                "schema": "rsi-fire-request/1", "seat": "t_rsi_exec",
                "authorizer": "t_rsi_exec-authorizer",
                "prescription": "push-canon", "branch": branch,
                "files": ["cw.sh"],
                "file_digests": {"cw.sh": {"sha256": digest}},
                "rx_ref": "RX-T-RSI-EXEC", "date": "2026-12-25",
                "grant": {"statement": "suite fixture grant",
                          "prescription": "push-canon",
                          "branch": branch, "files": ["cw.sh"]},
                "dry_run_receipt": dry_path,
            }, indent=2, sort_keys=True) + "\n")
        auth_path = os.path.join(tmpdir, "authorized.json")
        done = spawn([TOOL, "--mode", "fire-authorize", "--repo", REPO,
                      "--seat", "t_rsi_exec",
                      "--fire-request", req_path, "--json", auth_path])
        auth = {}
        if os.path.isfile(auth_path):
            with open(auth_path, "r", encoding="utf-8") as handle:
                auth = json.load(handle)
        steps = [row.get("step") for row in auth.get("steps", [])]
        p4p8 = [row.get("verdict") for row in auth.get("steps", [])
                if row.get("step") in ("P4", "P5", "P6", "P7", "P8")]
        ok = (done.returncode == 0
              and auth.get("verdict") == "PASS"
              and auth.get("mode") == "fire-authorize"
              and "AUTH" in steps
              and p4p8 == ["authorized-for-fire"] * 5)
        if not ok:
            reds.append("fire authorize stanza rc=%d receipt verdict=%r "
                        "steps=%r p4p8=%r stdout tail: %s"
                        % (done.returncode, auth.get("verdict"), steps,
                           p4p8,
                           done.stdout.decode("utf-8", "replace")[-300:]))
        else:
            print("stanza4b fire authorize: rc 0, AUTH step present, "
                  "P4-P8 authorized-for-fire")

        # (c) a tampered request refuses: a calling seat different from
        # the request seat answers rc 1 E-FIRE-NOT-AUTHORIZED; a
        # request branch different from the certified branch answers
        # rc 1 E-FIRE-RECEIPT-STALE.
        done = spawn([TOOL, "--mode", "fire-authorize", "--repo", REPO,
                      "--seat", "not-the-request-seat",
                      "--fire-request", req_path])
        out_seat = done.stdout.decode("utf-8", "replace")
        with open(req_path, "r", encoding="utf-8") as handle:
            req = json.load(handle)
        req["branch"] = "not-this-branch"
        req["grant"]["branch"] = "not-this-branch"
        with open(req_path, "w", encoding="utf-8", newline="\n") as handle:
            handle.write(json.dumps(req, indent=2, sort_keys=True) + "\n")
        done = spawn([TOOL, "--mode", "fire-authorize", "--repo", REPO,
                      "--seat", "t_rsi_exec",
                      "--fire-request", req_path])
        out_branch = done.stdout.decode("utf-8", "replace")
        ok_seat = "E-FIRE-NOT-AUTHORIZED" in out_seat
        ok_branch = "E-FIRE-RECEIPT-STALE" in out_branch
        if not ok_seat:
            reds.append("fire tamper seat: stdout tail: %s"
                        % out_seat[-300:])
        if not ok_branch:
            reds.append("fire tamper branch: stdout tail: %s"
                        % out_branch[-300:])
        if ok_seat and ok_branch:
            print("stanza4c fire tamper: seat mismatch rc 1 "
                  "E-FIRE-NOT-AUTHORIZED, branch drift rc 1 "
                  "E-FIRE-RECEIPT-STALE")
    finally:
        shutil.rmtree(tmpdir, ignore_errors=True)

    # stanza 5: the fake-merge tripwire - the four fire codes and the
    # two restored fire functions must each keep a real (non-
    # definition) reference in the face source; the constants-only /
    # orphan-function residue answers one hit and fails the case.
    with open(TOOL, "r", encoding="utf-8") as handle:
        src = handle.read()
    trip = []
    for name in ("E_FIRE_NOT_AUTHORIZED", "E_FIRE_RECEIPT_MISSING",
                 "E_FIRE_RECEIPT_STALE", "E_FIRE_ANCHOR_DRIFT",
                 "REQUEST_SCHEMA"):
        hits = re.findall(r"\b%s\b" % name, src)
        if len(hits) < 2:
            trip.append("%s has %d source hit(s) (definition-only)"
                        % (name, len(hits)))
    for fn in ("load_fire_request", "fire_time_rows"):
        hits = re.findall(r"\b%s\s*\(" % fn, src)
        if len(hits) < 2:
            trip.append("%s has %d call-shape hit(s) (def line only)"
                        % (fn, len(hits)))
    if trip:
        reds.append("fake-merge tripwire: %s" % "; ".join(trip))
    else:
        print("stanza5 tripwire: fire codes and functions carry real "
              "non-definition references")

    if reds:
        for line in reds:
            print("FAIL: %s" % line)
    print("T-RSI-EXEC %s" % ("PASS" if not reds else "FAIL"))
    return 0 if not reds else 1


if __name__ == "__main__":
    sys.exit(main())
