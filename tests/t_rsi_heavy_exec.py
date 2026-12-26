#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""t_rsi_heavy_exec.py - the t_rsi_heavy_exec suite case body (standalone).

The 20261225 RW-UPG8-20261225 wave mount-C hookup: wires the heavy
RSI dry-run prescriptions (tools/rsi_exec.py, receipt schema
rsi-exec-heavy/1) into the standing suite as an INDEPENDENT case, so
tests/t_rsi_exec.py stays byte-untouched (the ruling R7 adoption of the
INPUT 3.3 mount-C item 5 alternative).  Six stanzas, each keeping its
own rc so no red masks another:

  stanza 1 - the face's full embedded selftest W1-W16 (temp fixtures,
    git-init repos with GIT_CONFIG_GLOBAL/GIT_CONFIG_SYSTEM cleared,
    zero network);
  stanza 2 - the S0 boundary gate: a heavy prescription without
    --boundary answers rc 2 with the typed E-BOUNDARY-REQUIRED and the
    rsi-exec-heavy/1 schema (the flag is never defaulted - no guessed
    repo);
  stanza 3 - the S1 anchor gate: a constitution-face md5 drift refuses
    rc 1 with E-ANCHOR-CONSTITUTION naming the drifted anchor;
  stanza 4 - extract-filter-a: the positive PASS (kept non-empty,
    would_execute rendered) with target byte-identity, plus the
    E-TARGET-MISSING refusal;
  stanza 5 - print-block-prune: the positive PASS (prune interval,
    plan diff, line delta, consumer hint) with target byte-identity,
    plus the E-PRINT-INSIDE-PROOF refusal for a Print inside a Proof
    body;
  stanza 6 - leafify-plan: the three ticket refusals (E-ROUTE-TICKET-
    ABSENT, E-ROUTE-PRECONDITION on a wrong decision, E-ROUTE-TICKET-
    STALE on a stale observation hash) and the valid-ticket PASS - the
    ticket minted in-process through the real issue_route_ticket bridge
    (W1-B1 stop-bleed form; the fixture repo stages the heavy_route
    model family verbatim so the bridge's recomputed composite matches
    the pin) - with the leaf plan and target byte-identity.

Every spawned child rides sys.executable with -I -B and
PYTHONDONTWRITEBYTECODE=1 (no __pycache__ fallout).  Zero network;
every write lands in a caller-owned temp directory outside the
repository; the audited .v targets are proven byte-identical across
every dry-run (the dry-run faces never write).

Exit-codes.  0 = all six stanzas green; 1 = any red (every red named
on stdout).
"""
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), os.pardir))
TOOL = os.path.join(REPO, "tools", "rsi_exec.py")

# the TG-WAVE-20261226 W1-B1 stop-bleed bridge mints the real stanza-6
# valid ticket in-process (the hand-minted replica retired with the
# work order 4.3 reversal it pinned)
_ORCH_DIR = os.path.join(REPO, "engine", "orchestrator")
if _ORCH_DIR not in sys.path:
    sys.path.insert(0, _ORCH_DIR)
import route_ticket  # noqa: E402  (path pinned three lines above)

PROG_V = ("Definition add1 (n : nat) : nat := S n.\n"
          "Definition dbl (n : nat) : nat := n + n.\n\n"
          "Theorem add1_dbl : forall n, add1 (dbl n) = S (n + n).\n"
          "Proof. intro n. reflexivity. Qed.\n"
          "Theorem ghost_lemma : forall n, dbl n = n * 2.\n"
          "Proof. intro n. reflexivity. Qed.\n")


def spawn(argv, **kw):
    env = dict(os.environ)
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    env.pop("ROCWASH_ZEROTH_DECL_ENFORCE", None)
    return subprocess.run([sys.executable, "-I", "-B"] + argv,
                          env=env, timeout=300,
                          stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                          **kw)


def sha256_of(path):
    with open(path, "rb") as handle:
        return hashlib.sha256(handle.read()).hexdigest()


def write(root, rel, text):
    path = os.path.join(root, rel)
    parent = os.path.dirname(path)
    if parent and not os.path.isdir(parent):
        os.makedirs(parent)
    with open(path, "w", encoding="utf-8", newline="\n") as handle:
        handle.write(text)
    return path


def fixture(root, corrupt_charter=False):
    """A minimal RSI-SetCI canon scaffold: constitution anchors agree
    (or the CHARTER bytes drift when corrupt_charter is set), git-init
    with the global/system config out of the picture.  git init/add
    only - no commit anywhere."""
    subprocess.run(["git", "init", "-q", root], timeout=60,
                   stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                   check=True)
    charter = "drifted charter bytes\n" if corrupt_charter \
        else "charter fixture bytes\n"
    contract = "contract fixture bytes\n"
    # the pin stays bound to the original bytes; a corrupt_charter
    # fixture writes drifted bytes under the unchanged pin, which is
    # exactly what a constitution drift is
    pins = {
        "CHARTER.md":
            hashlib.md5(b"charter fixture bytes\n").hexdigest(),
        "system-core/contract.json":
            hashlib.md5(contract.encode("utf-8")).hexdigest(),
    }
    write(root, os.path.join("RSI-SetCI", "CHARTER.md"), charter)
    write(root, os.path.join("RSI-SetCI", "system-core", "contract.json"),
          contract)
    write(root, os.path.join("RSI-SetCI", "system-core", "anchors.json"),
          json.dumps({"schema": "setci-rsi-anchors/1",
                      "minted": "2026-12-23",
                      "anchors": pins}, indent=2, sort_keys=True) + "\n")
    return root


def codes(receipt):
    return [row.get("code") for row in receipt.get("failure_codes", [])]


def receipt_of(stdout_bytes):
    """Parse the receipt JSON from a spawn's stdout: the face prints the
    FAIL diagnostic lines before the JSON on a refusal, so the parse
    starts at the first opening brace."""
    text = stdout_bytes.decode("utf-8", "replace")
    brace = text.find("{")
    if brace < 0:
        return {}
    try:
        return json.loads(text[brace:])
    except ValueError:
        return {}


def main():
    reds = []
    base = tempfile.mkdtemp(prefix="t-rsi-heavy-exec-")

    # stanza 1: the face's own full embedded selftest (W1-W16).
    done = spawn([TOOL, "--selftest"])
    if done.returncode != 0 or b"RSI-EXEC-SELFTEST PASS" not in done.stdout:
        reds.append("stanza1 selftest rc=%d tail: %s"
                    % (done.returncode,
                       done.stdout.decode("utf-8", "replace")[-300:]))
    else:
        print("PASS stanza1 embedded selftest W1-W16 green")

    # stanza 2: the S0 boundary gate (rc 2, E-BOUNDARY-REQUIRED).
    fx = fixture(os.path.join(base, "s2"))
    write(fx, "prog.v", PROG_V)
    done = spawn([TOOL, "--mode", "dry-run", "--repo", fx,
                  "--prescription", "extract-filter-a",
                  "--target", "prog.v"])
    try:
        receipt = receipt_of(done.stdout)
    except ValueError:
        receipt = {}
    if (done.returncode != 2 or receipt.get("schema") != "rsi-exec-heavy/1"
            or "E-BOUNDARY-REQUIRED" not in codes(receipt)):
        reds.append("stanza2 boundary gate rc=%d codes=%s"
                    % (done.returncode, codes(receipt)))
    else:
        print("PASS stanza2 missing --boundary refuses rc2 "
              "E-BOUNDARY-REQUIRED")

    # stanza 3: the S1 anchor gate (constitution drift refuses rc 1).
    fx = fixture(os.path.join(base, "s3"), corrupt_charter=True)
    write(fx, "prog.v", PROG_V)
    done = spawn([TOOL, "--mode", "dry-run", "--repo", fx,
                  "--prescription", "extract-filter-a",
                  "--boundary", "set", "--target", "prog.v"])
    try:
        receipt = receipt_of(done.stdout)
    except ValueError:
        receipt = {}
    if (done.returncode != 1
            or "E-ANCHOR-CONSTITUTION" not in codes(receipt)
            or not any("CHARTER.md" in row.get("detail", "")
                       for row in receipt.get("failure_codes", []))):
        reds.append("stanza3 anchor drift rc=%d codes=%s"
                    % (done.returncode, codes(receipt)))
    else:
        print("PASS stanza3 constitution drift refuses rc1 "
              "E-ANCHOR-CONSTITUTION naming CHARTER.md")

    # stanza 4: extract-filter-a positive + byte-identity, and the
    # missing-target refusal.
    fx = fixture(os.path.join(base, "s4"))
    write(fx, "prog.v", PROG_V)
    before = sha256_of(os.path.join(fx, "prog.v"))
    done = spawn([TOOL, "--mode", "dry-run", "--repo", fx,
                  "--prescription", "extract-filter-a",
                  "--boundary", "set", "--target", "prog.v",
                  "--json", os.path.join(base, "s4.json")])
    receipt = receipt_of(done.stdout)
    after = sha256_of(os.path.join(fx, "prog.v"))
    ok = (done.returncode == 0 and receipt.get("verdict") == "PASS"
          and receipt.get("schema") == "rsi-exec-heavy/1"
          and len(receipt.get("kept_program_constants", [])) == 2
          and len(receipt.get("excluded_proof_constants", [])) == 2
          and before == after)
    done = spawn([TOOL, "--mode", "dry-run", "--repo", fx,
                  "--prescription", "extract-filter-a",
                  "--boundary", "set", "--target", "absent.v"])
    receipt = receipt_of(done.stdout)
    ok = ok and done.returncode == 1 \
        and codes(receipt) == ["E-TARGET-MISSING"]
    if not ok:
        reds.append("stanza4 extract-filter-a shapes: rc=%d codes=%s"
                    % (done.returncode, codes(receipt)))
    else:
        print("PASS stanza4 extract-filter-a positive (byte-identity) "
              "+ E-TARGET-MISSING refusal")

    # stanza 5: print-block-prune positive + byte-identity, and the
    # print-inside-proof refusal.
    fx = fixture(os.path.join(base, "s5"))
    prune_v = PROG_V + "\nPrint Assumptions add1_dbl.\n" \
        + "Print Assumptions ghost_lemma.\n"
    write(fx, "prune_target.v", prune_v)
    before = sha256_of(os.path.join(fx, "prune_target.v"))
    done = spawn([TOOL, "--mode", "dry-run", "--repo", fx,
                  "--prescription", "print-block-prune",
                  "--boundary", "main", "--target", "prune_target.v"])
    receipt = receipt_of(done.stdout)
    after = sha256_of(os.path.join(fx, "prune_target.v"))
    ok = (done.returncode == 0 and receipt.get("verdict") == "PASS"
          and receipt.get("prune_interval") == [9, 10]
          and receipt.get("lines_before") == 10
          and receipt.get("lines_after") == 8
          and "plan_diff" in receipt and before == after
          and "consumer_check_hint" in receipt)
    write(fx, "inside.v",
          "Theorem t1 : True.\nProof.\nPrint Assumptions t1.\n"
          "exact I. Qed.\n")
    done = spawn([TOOL, "--mode", "dry-run", "--repo", fx,
                  "--prescription", "print-block-prune",
                  "--boundary", "main", "--target", "inside.v"])
    receipt = receipt_of(done.stdout)
    ok = ok and done.returncode == 1 \
        and codes(receipt) == ["E-PRINT-INSIDE-PROOF"]
    if not ok:
        reds.append("stanza5 print-block-prune shapes: rc=%d codes=%s"
                    % (done.returncode, codes(receipt)))
    else:
        print("PASS stanza5 print-block-prune positive (byte-identity) "
              "+ E-PRINT-INSIDE-PROOF refusal")

    # stanza 6: leafify-plan refusals and the valid-ticket PASS.
    fx = fixture(os.path.join(base, "s6"))
    write(fx, "split.v", PROG_V)
    current_sha = sha256_of(os.path.join(fx, "split.v"))
    done = spawn([TOOL, "--mode", "dry-run", "--repo", fx,
                  "--prescription", "leafify-plan",
                  "--boundary", "set", "--target", "split.v"])
    receipt = receipt_of(done.stdout)
    ok_a = done.returncode == 1 \
        and codes(receipt) == ["E-ROUTE-TICKET-ABSENT"]
    write(fx, "ticket-extract.json", json.dumps(
        {"schema": "route-ticket/1", "decision": "ExtractFilterA",
         "observation_sha256": current_sha}, indent=1) + "\n")
    done = spawn([TOOL, "--mode", "dry-run", "--repo", fx,
                  "--prescription", "leafify-plan",
                  "--boundary", "set", "--target", "split.v",
                  "--route-ticket", "ticket-extract.json"])
    receipt = receipt_of(done.stdout)
    ok_b = done.returncode == 1 \
        and codes(receipt) == ["E-ROUTE-PRECONDITION"]
    write(fx, "ticket-stale.json", json.dumps(
        {"schema": "route-ticket/1", "decision": "LeafifySplit",
         "observation_sha256": "0" * 64}, indent=1) + "\n")
    done = spawn([TOOL, "--mode", "dry-run", "--repo", fx,
                  "--prescription", "leafify-plan",
                  "--boundary", "set", "--target", "split.v",
                  "--route-ticket", "ticket-stale.json"])
    receipt = receipt_of(done.stdout)
    ok_c = done.returncode == 1 \
        and codes(receipt) == ["E-ROUTE-TICKET-STALE"]
    # the valid ticket mints through the real issue_route_ticket bridge
    # (the W1-B1 stop-bleed form): the observation binding rides the
    # minted route-preview payload carried inside the ticket, the file
    # binding rides target_source_sha256, and the model pin is the
    # bridge's measured composite - so the fixture repo stages the
    # heavy_route model family verbatim (the bridge recomputes the
    # composite from the --repo copy).
    for rel in route_ticket.MODEL_FAMILY_FILES:
        with open(os.path.join(REPO, rel), "rb") as handle:
            write(fx, rel, handle.read().decode("utf-8"))
    real = route_ticket.issue_route_ticket(
        {"schema": "route-preview/1", "decision": "LeafifySplit",
         "branch": "B6", "boundary": "set"},
        route_ticket.MODEL_MD5_PIN,
        target_source_sha256=current_sha)
    write(fx, "ticket.json",
          json.dumps(real, indent=1, sort_keys=True) + "\n")
    before = sha256_of(os.path.join(fx, "split.v"))
    done = spawn([TOOL, "--mode", "dry-run", "--repo", fx,
                  "--prescription", "leafify-plan",
                  "--boundary", "set", "--target", "split.v",
                  "--route-ticket", "ticket.json",
                  "--cut-lines", "2",
                  "--canonical-names", "add1", "dbl"])
    receipt = receipt_of(done.stdout)
    after = sha256_of(os.path.join(fx, "split.v"))
    plan = receipt.get("plan", {})
    ok_d = (done.returncode == 0 and receipt.get("verdict") == "PASS"
            and len(plan.get("leaves", [])) == 2
            and receipt.get("ticket", {}).get("decision") == "LeafifySplit"
            and before == after)
    if not (ok_a and ok_b and ok_c and ok_d):
        reds.append("stanza6 leafify-plan shapes: absent_ok=%s "
                    "precond_ok=%s stale_ok=%s pass_ok=%d codes=%s"
                    % (ok_a, ok_b, ok_c, done.returncode, codes(receipt)))
    else:
        print("PASS stanza6 leafify-plan three refusals + valid-ticket "
              "PASS (byte-identity)")

    shutil.rmtree(base, ignore_errors=True)
    if reds:
        for row in reds:
            print("FAIL %s" % row)
        print("T-RSI-HEAVY-EXEC RED (%d red)" % len(reds))
        return 1
    print("T-RSI-HEAVY-EXEC PASS (6 stanzas)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
