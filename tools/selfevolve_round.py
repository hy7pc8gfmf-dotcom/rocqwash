#!/usr/bin/env python3
"""selfevolve_round.py - one deterministic mechanical round (cron face).
Purpose.  The scheduler_lite plan face decides the verdict gate (quiet
  or blocked = a loud data skip, exit 0; due = the round fires and the
  plan rides the commit as the scheduling_input trace; a plan-face
  failure = loud fail-open, unenforced, no trace), then census ->
  apply -> verify (py_compile / bash -n gates, norm_lint / doc_lint
  advisory) -> auto_round commit -> the PR exit -> route the CI judge
  at the PR head (R13 sub-face 4).  The exit face defaults to the 走pr
  form (令 20261213): push the round to a selfevolve/round-* branch and
  open the PR through POST /repos/.../pulls (GITHUB_TOKEN or netrc
  credentials); --direct-main is the explicit exemption flag and must
  be paired with a ledger row.  Frozen faces stay excluded by
  jargon_apply; zero fixes = no-op pass; residue != 0 = fail-loud red.
  The census fitness face measures the committed HEAD tree (git archive
  into a temp dir; 30eaf61 pollution rule) while the apply face edits
  the working tree, and the commit carries only the faces the apply
  wrote - the live tree's dirty count stays a loud disclosure and is
  never a fitness input.  --pin-repair (before census, never fatal):
  no drift = clean skip; absent pins = hosted blind (one ledger row,
  no commit); drift = --apply + an independent R15-repair commit riding
  the round push; refusal = loud; --dry-run plans only.  The cadence
  report line maps docs/scheduling-feedback .json onto the in-code tier
  table (read_cadence_hint); escalated >= 3 appends one cadence-alert
  row (loud).
Interface.  python3 tools/selfevolve_round.py [--dry-run] [--direct-main]
  [--pin-repair [--seed P]] | --selftest (frozen offline vectors, exits).
Dependencies.  Stdlib only; subprocess faces: scheduler_lite.py (plan face,
  read-only), jargon_apply.py, pin_repair.py (-I), auto_round.py,
  py_compile / bash -n, the lints, git (census probe/archive, push), and
  one network face - the REST pulls/actions POST for the PR exit and CI
  judge routing (gh_dispatch/open_pr; GITHUB_TOKEN or netrc credentials;
  default-deny gated by ROCWASH_SELFEVOLVE_ALLOW_NET=1 (red-sec-001):
  closed unless the environment opts in, the hosted cron opts in its env
  block); ledger env
  ROCQWASH_REPAIR_PLAN_LEDGER (default docs/repair-plan-ledger.jsonl).
Evidence.  Vectors: zero-drift skip; hosted-blind row; refusal
  fail-loud; cadence fixtures; verdict-gate fixtures (quiet skip,
  blocked skip, due pass-through, fail-open); clean-HEAD census
  disclosure on a real temp git volume; exit-face unit vectors
  (netrc credentials, PR payload builders, applied-face extraction,
  --direct-main flag).  Offline selftest: a private temp cwd with stub
  executors (a plan-face stub included), zero network, the default
  docs/ ledger inside the temp volume; the live REST POSTs run only on
  a real round.
Exit-codes.  0 green / clean no-op / verdict skip; 2 fail-loud red; 3 census
  unreadable; 1 selftest red; pin-repair and cadence never change the exit code.
"""
import argparse
import atexit
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
import types

REPO = os.environ.get("GITHUB_REPOSITORY", "hy7pc8gfmf-dotcom/rocqwash")
PY = sys.executable or "python3"

PIN_REPAIR_EXECUTOR = "tools/pin_repair.py"
PIN_REPAIR_SEED_DEFAULT = os.path.join("seeds", "jargon", "jargon-map.json")
PIN_REPAIR_COMMIT_MESSAGE = ("fix(seeds): R15 pin re-sign by the round "
                             "apply leg (IN-SYNC plan verdict; "
                             "verify-rollback armed)")
LEDGER_ENV = "ROCQWASH_REPAIR_PLAN_LEDGER"
LEDGER_DEFAULT = os.path.join("docs", "repair-plan-ledger.jsonl")
LEDGER_SCHEMA = "rocqwash.repair-plan/1"
FEEDBACK_PATH = os.path.join("docs", "scheduling-feedback.json")
# the finite cadence tier table (A-batch contract): the thresholds are
# standing constants and are never derived from the data they judge
CADENCE_ALERT_ESCALATED = 3
CADENCE_ALERT_MIN_ACTIONS = 5
CADENCE_SLOW_RATE = 0.2
# the PR exit face (走pr 令 20261213): the round lands by pull request,
# never a direct main push; --direct-main is the flag+ledger exemption
PR_BASE_BRANCH = "main"
CI_WORKFLOW = "ci.yml"
ROUND_BRANCH_PREFIX = "selfevolve/round-"
NETRC_MACHINES = ("github.com", "api.github.com")
DIRTY_SAMPLE_CAP = 20   # disclosure cap on dirty-path names (tree face)
# default-deny network gate (red-sec-001; the ai_flavor_apply ENV_GATE
# shape): every network station of this tool (the two git pushes, the
# POST /pulls PR open, the workflow dispatch POST) executes only when this
# environment variable is exactly "1"; any other value, including absent,
# keeps the stations closed. The hosted cron opts in explicitly in its env
# block (the registered unattended-station authorization); a local or
# otherwise unregistered run stays offline by default.
ENV_NET_GATE = "ROCWASH_SELFEVOLVE_ALLOW_NET"


def run(cmd, timeout=300):
    return subprocess.run(cmd, capture_output=True, timeout=timeout,
                          encoding="utf-8", errors="replace")


def compact_ts():
    """Branch-safe UTC stamp for the round branch name."""
    return time.strftime("%Y%m%dT%H%M%SZ", time.gmtime())


def api_auth():
    """Authorization headers for api.github.com: GITHUB_TOKEN first,
    then netrc basic credentials (machine github.com or api.github.com).
    None = no credential face (the caller fails loud, never guesses)."""
    token = os.environ.get("GITHUB_TOKEN", "")
    if token:
        return {"Accept": "application/vnd.github+json",
                "Content-Type": "application/json",
                "Authorization": "Bearer " + token}
    import base64
    import netrc
    home = os.path.expanduser("~")
    candidates = []
    env_netrc = os.environ.get("NETRC")
    if env_netrc:
        candidates.append(env_netrc)
    candidates.append(os.path.join(home, ".netrc"))
    candidates.append(os.path.join(home, "_netrc"))
    for path in candidates:
        try:
            auth = netrc.netrc(path)
        except (OSError, netrc.NetrcParseError):
            continue
        for machine in NETRC_MACHINES:
            entry = auth.authenticators(machine)
            if entry and entry[2]:
                basic = base64.b64encode(
                    ("%s:%s" % (entry[0], entry[2])).encode("utf-8")
                ).decode("ascii")
                return {"Accept": "application/vnd.github+json",
                        "Content-Type": "application/json",
                        "Authorization": "Basic " + basic}
    return None


def netrc_credentials(path):
    """(login, password) for the first known machine in one netrc file;
    None on a missing, unparsable, or credential-free file (never a
    guessed credential)."""
    import netrc
    try:
        auth = netrc.netrc(path)
    except (OSError, netrc.NetrcParseError):
        return None
    for machine in NETRC_MACHINES:
        entry = auth.authenticators(machine)
        if entry and entry[2]:
            return entry[0], entry[2]
    return None


def net_gate_missing():
    """Default-deny network gate evaluation (red-sec-001; the
    ai_flavor_apply.py net_gate_missing mirror block): the missing
    environment list that keeps the network stations closed. The list is
    empty exactly when ENV_NET_GATE is "1" (a value-based gate, not a
    presence gate - any other value stays denied)."""
    if os.environ.get(ENV_NET_GATE) != "1":
        return [ENV_NET_GATE + " (must be 1)"]
    return []


def net_gate_refusal(station):
    """One network station's gate verdict (red-sec-001): True = the station
    must not touch the network; the refusal is printed as a typed
    NET-GATE-REFUSED line (fail-loud, the refusal is data, never a silent
    skip). Callers turn the verdict into their own refusal shape (a loud
    fail-loud red in the exit face; a loud skip note in the judge
    dispatch)."""
    missing = net_gate_missing()
    if missing:
        print("NET-GATE-REFUSED %s: default-deny network gate closed "
              "(missing environment: %s); no network attempted"
              % (station, ", ".join(missing)))
        return True
    return False


def gh_dispatch(auth, repo, workflow, ref):
    import urllib.request
    req = urllib.request.Request(
        "https://api.github.com/repos/%s/actions/workflows/%s/dispatches"
        % (repo, workflow),
        data=json.dumps({"ref": ref}).encode(),
        headers=auth, method="POST")
    with urllib.request.urlopen(req, timeout=60) as resp:
        return resp.status


def open_pr(auth, repo, branch, title, body):
    """POST the pull request (head = the round branch, base = main).
    Returns (http_status, payload dict); an HTTPError carries the
    response body tail so the refusal stays loud and named."""
    import urllib.error
    import urllib.request
    req = urllib.request.Request(
        "https://api.github.com/repos/%s/pulls" % repo,
        data=json.dumps({"title": title, "head": branch,
                         "base": PR_BASE_BRANCH, "body": body}).encode(),
        headers=auth, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=60) as resp:
            payload = json.loads(resp.read().decode("utf-8"))
            return resp.status, payload
    except urllib.error.HTTPError as err:
        tail = (err.read() or b"").decode("utf-8", "replace")[-300:]
        return err.code, {"error": tail}


def pr_title(n_faces):
    return "selfevolve round: mechanical jargon sweep (%d face(s))" % n_faces


def pr_body(files, tree, overlap):
    """The round PR body: provenance, the written faces, the tree
    disclosure, and the shared-tree overlap accounting (30eaf61)."""
    lines = [
        "Automated selfevolve round (走pr 令 20261213: the round lands by "
        "pull request, never a direct main push).",
        "",
        "- round branch: `%s`" % tree.get("branch", "?"),
        "- committed HEAD: `%s`" % (tree.get("head") or "?"),
        "- census fitness tree: %s (dirty_entries=%s, disclosure only)"
        % (tree.get("mode", "?"), tree.get("dirty_entries")),
        "- written faces (%d): %s"
        % (len(files), ", ".join("`%s`" % f for f in files[:20])
           or "(none)"),
        "- shared-tree overlap: %s"
        % (", ".join("`%s`" % f for f in overlap[:10])
           or "none (no written face carried pre-round uncommitted "
              "content)"),
        "- pin-repair leg: any R15 re-sign commit on this branch is "
        "recorded in the repair-plan ledger.",
    ]
    return "\n".join(lines) + "\n"


def written_files(apply_report):
    """The faces the apply face actually rewrote (round-apply.json rows
    with written=true). The commit carries exactly this set - never the
    whole `git diff` of a shared tree (30eaf61 swallow rule)."""
    rows = apply_report.get("files") if isinstance(apply_report, dict) \
        else None
    if not isinstance(rows, list):
        return []
    return [r.get("path") for r in rows
            if isinstance(r, dict) and r.get("written") and r.get("path")]


def census_scan_root(root):
    """(scan_root, tree disclosure, pre-round dirty path set).

    The census fitness face measures the committed HEAD tree: a git
    archive of HEAD is unpacked (stdlib tarfile) into a temp dir and the
    census scans that image, so uncommitted parallel-seat faces never
    enter the would_fix count (30eaf61 pollution rule). The live tree's
    dirty account (entry count + capped sample) is returned as a loud
    disclosure; the full pre-round dirty path set rides along for the
    commit face's overlap accounting. A root that is not a committed
    git work tree is scanned as given with the fallback recorded. The
    temp image is removed at process exit (atexit)."""
    tree = {"mode": "no-git-tree", "head": None, "dirty_entries": None,
            "dirty_sample": [], "reason": None}
    rc = run(["git", "-C", root, "rev-parse", "--is-inside-work-tree"])
    if rc.returncode != 0:
        tree["reason"] = "not a git work tree; scanned as given"
        return root, tree, set()
    tree["mode"] = "git-tree"
    rc = run(["git", "-C", root, "rev-parse", "HEAD"])
    if rc.returncode != 0:
        tree["reason"] = "no commit on HEAD yet; scanned as given"
        return root, tree, set()
    tree["head"] = rc.stdout.strip()
    rc = run(["git", "-C", root, "status", "--porcelain",
              "--untracked-files=normal"])
    paths = set()
    if rc.returncode == 0:
        for ln in rc.stdout.splitlines():
            if len(ln) >= 4 and ln.strip():
                paths.add(ln[3:].strip().replace("\\", "/"))
    tree["dirty_entries"] = len(paths)
    tree["dirty_sample"] = sorted(paths)[:DIRTY_SAMPLE_CAP]
    round_tmp = tempfile.mkdtemp(prefix="rocqwash_round_head_")
    tar_path = os.path.join(round_tmp, "head.tar")
    rc = run(["git", "-C", root, "archive", "--format=tar", "HEAD",
              "-o", tar_path], timeout=120)
    if rc.returncode != 0:
        shutdown_tree(round_tmp)
        print("FAIL-LOUD: clean-HEAD archive failed rc=%s: %s"
              % (rc.returncode, (rc.stderr or "").strip()[-300:]))
        raise SystemExit(2)
    import tarfile
    scan_root = os.path.join(round_tmp, "head_tree")
    os.makedirs(scan_root)
    try:
        with tarfile.open(tar_path) as tf:
            try:
                tf.extractall(scan_root, filter="data")
            except TypeError:  # stdlib without the 3.12 filter seam
                tf.extractall(scan_root)
    except tarfile.TarError as exc:
        shutdown_tree(round_tmp)
        print("FAIL-LOUD: clean-HEAD archive unpack failed: %s" % (exc,))
        raise SystemExit(2)
    atexit.register(shutdown_tree, round_tmp)
    tree["mode"] = "clean-head"
    tree["reason"] = "census fitness scanned the committed HEAD tree"
    return scan_root, tree, paths


def shutdown_tree(path):
    import shutil
    shutil.rmtree(path, ignore_errors=True)


def dispatch_judge(ref):
    """Route the CI judge (R13 sub-face 4): a GITHUB_TOKEN push or PR
    open does not trigger workflows, so the round dispatches ci.yml at
    its own ref; a failed dispatch stays loud data (desk watch covers).
    Behind the default-deny network gate (red-sec-001): with the gate
    closed the dispatch is refused loudly before any credential or
    request work (desk watch covers)."""
    if net_gate_refusal("CI judge dispatch"):
        return
    auth = api_auth()
    if auth is None:
        print("no credential face: CI judge dispatch skipped (desk watch "
              "covers)")
        return
    try:
        gh_dispatch(auth, REPO, CI_WORKFLOW, ref)
        print("CI judge dispatched@%s (push-event suppression bypass "
              "- R13 sub-face 4)" % ref)
    except Exception as err:
        print("CI judge dispatch failed (desk watch covers): %r" % err)


def exit_face(files, tree, overlap, direct_main):
    """Land the committed round: the PR exit by default (走pr 令 20261213),
    a direct main push only behind the explicit --direct-main flag, and
    even then recorded as a ledger row (the exemption never rides
    silently). Every station here touches the network (the git push, the
    POST /pulls PR open, the judge dispatch), so the default-deny network
    gate (red-sec-001) closes the whole face when the opt-in environment
    is absent: the refusal is a loud fail-loud red (rc 2) and the round
    commit stays local. Returns the round exit code."""
    if net_gate_refusal("round exit (git push / PR open / judge dispatch)"):
        print("FAIL-LOUD: the round commit stays local (no push, no PR, "
              "no judge dispatch); set %s=1 to authorize the network "
              "stations" % ENV_NET_GATE)
        return 2
    if direct_main:
        ledger_append({"schema": LEDGER_SCHEMA, "ts": utc_ts(),
                       "run": "round", "class": "exit",
                       "action": "direct-main-exemption", "ok": True,
                       "drifted": [], "verdict": "exemption",
                       "note": ("--direct-main flag: pushing the round to "
                                "main (flag+ledger-row exemption from the "
                                "default PR exit)")})
        res = run(["git", "push", "origin", "HEAD:main"], timeout=300)
        print("push rc=%s %s" % (res.returncode,
                                 (res.stderr or "").strip()[-200:]))
        if res.returncode != 0:
            print("FAIL-LOUD: push refused")
            return 2
        dispatch_judge("main")
        return 0
    rc_head = run(["git", "rev-parse", "HEAD"])
    if rc_head.returncode != 0:
        print("FAIL-LOUD: cannot resolve HEAD for the PR exit")
        return 2
    head_sha = rc_head.stdout.strip()
    branch = "%s%s-%s" % (ROUND_BRANCH_PREFIX, compact_ts(), head_sha[:7])
    pr_tree = dict(tree, branch=branch)
    res = run(["git", "push", "origin",
               "HEAD:refs/heads/%s" % branch], timeout=300)
    print("branch push rc=%s %s" % (res.returncode,
                                    (res.stderr or "").strip()[-200:]))
    if res.returncode != 0:
        print("FAIL-LOUD: round-branch push refused")
        return 2
    auth = api_auth()
    if auth is None:
        print("FAIL-LOUD: no PR credential face (no GITHUB_TOKEN, no "
              "netrc) - branch %s is pushed but no PR was opened"
              % branch)
        return 2
    status, payload = open_pr(auth, REPO, branch,
                              pr_title(len(files)),
                              pr_body(files, pr_tree, overlap))
    if status != 201:
        print("FAIL-LOUD: PR open failed (HTTP %s): %s"
              % (status, payload.get("error", "")))
        return 2
    print("PR opened #%s: %s" % (payload.get("number"),
                                 payload.get("html_url", "?")))
    dispatch_judge(branch)
    return 0


def utc_ts():
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def ledger_path():
    """Repair-plan ledger path; the env seam lets tests redirect rows
    to a temporary file (the standing ledger never takes test rows)."""
    return os.environ.get(LEDGER_ENV) or LEDGER_DEFAULT


def ledger_append(row):
    """Append one JSON row to the repair-plan ledger; returns True on
    write, and an OSError is printed loud and reported (never a silent
    swallow)."""
    try:
        with open(ledger_path(), "a", encoding="utf-8", newline="\n") as fh:
            fh.write(json.dumps(row, ensure_ascii=True) + "\n")
        return True
    except OSError as err:
        print("FAIL-LOUD: repair-plan ledger append failed (%s): %r"
              % (ledger_path(), err))
        return False


def build_parser():
    """The flag face; --help prints usage and exits without running the
    round (a bare main() would execute it, which once made a doc_lint
    --help probe rewrite the census artifact as a side effect)."""
    ap = argparse.ArgumentParser(
        prog="selfevolve_round",
        description="One deterministic mechanical round (cron face); "
                    "--pin-repair arms the R15 pin-repair leg.")
    ap.add_argument("--dry-run", dest="dry_run", action="store_true",
                    help="census + report only, no writes (local testing)")
    ap.add_argument("--pin-repair", dest="pin_repair", action="store_true",
                    help="arm the R15 pin-repair leg (desk/local opt-in; "
                         "the hosted cron passes no flag)")
    ap.add_argument("--direct-main", dest="direct_main", action="store_true",
                    help="explicit exemption from the default PR exit "
                         "(走pr 令 20261213): push the round to main; "
                         "the exemption is recorded as a ledger row")
    ap.add_argument("--seed", default=PIN_REPAIR_SEED_DEFAULT,
                    help="seed path forwarded to pin_repair (default: "
                         + PIN_REPAIR_SEED_DEFAULT + ")")
    ap.add_argument("--selftest", dest="selftest", action="store_true",
                    help="run the frozen offline vector group and exit")
    return ap


def executor_report(proc):
    """The executor's one JSON stdout line as a dict, else None."""
    lines = (proc.stdout or "").strip().splitlines()
    if not lines:
        return None
    try:
        report = json.loads(lines[-1])
    except ValueError:
        return None
    return report if isinstance(report, dict) else None


def plan_failed_row(proc, row):
    """Fill the ledger row for a failed or unparseable plan run."""
    tail = ((proc.stderr or proc.stdout or "").strip()[-300:])
    row["note"] = ("pin-repair --plan exit %s; tail=%s"
                   % (proc.returncode, tail))
    print("FAIL-LOUD: pin-repair leg plan failed (exit %s) - ledger row "
          "written, round continues" % proc.returncode)
    ledger_append(row)


def apply_leg(seed, row, drifted):
    """Apply the pin re-sign and land it as one independent commit.

    An apply refusal stays loud with zero commit (the executor already
    rolled the seed back byte-identically on a red verification); a
    green apply is committed through the round admission gate with the
    standing class and message, then rides the round's own push (a
    zero-fix round leaves the commit for the next round's push)."""
    row["action"] = "apply"
    try:
        proc = run([PY, "-I", PIN_REPAIR_EXECUTOR, "--apply",
                    "--seed", seed], timeout=600)
    except Exception as err:
        row["ok"] = False
        row["note"] = "pin-repair --apply spawn failed: %r" % (err,)
        print("FAIL-LOUD: %s - zero commit, round continues" % row["note"])
        ledger_append(row)
        return
    report = executor_report(proc)
    if proc.returncode != 0 or not report \
            or report.get("action") != "apply":
        row["ok"] = False
        tail = ((proc.stderr or proc.stdout or "").strip()[-300:])
        row["note"] = ("pin-repair --apply refused (exit %s); zero "
                       "commit; tail=%s" % (proc.returncode, tail))
        print("FAIL-LOUD: %s - round continues" % row["note"])
        ledger_append(row)
        return
    row["ok"] = True
    row["drifted"] = drifted
    res = run([PY, "tools/auto_round.py", "commit", "--repo-root", ".",
               "--classes", "R15-repair", "--class-confidence",
               "R15-repair=1.0", "--message", PIN_REPAIR_COMMIT_MESSAGE,
               "--files", seed], timeout=600)
    tail = (((res.stdout or "") + (res.stderr or "")).strip()[-300:])
    if res.returncode != 0:
        row["ok"] = False
        row["note"] = ("pin re-sign commit refused (exit %s): %s"
                       % (res.returncode, tail))
        print("FAIL-LOUD: %s - round continues" % row["note"])
        ledger_append(row)
        return
    row["note"] = ("pin re-sign applied and committed (%d pin(s), class "
                   "R15-repair): %s" % (len(drifted), tail))
    print("pin-repair leg: %s" % row["note"])
    ledger_append(row)


def pin_repair_leg(dry, seed):
    """R15 pin-repair leg (A-batch contract deliverable one).

    Environment-aware dual site: on the hosted runner the two pins
    outside the repository are unreadable, the executor's plan then
    reports the absent form, and the leg degrades to one ledger row
    plus a clean skip (zero commit); on the local site a drifted plan
    is applied and committed independently.  This leg never raises and
    never changes the round exit code."""
    row = {"schema": LEDGER_SCHEMA, "ts": utc_ts(), "run": "round",
           "class": "R15", "action": "plan", "ok": False, "drifted": [],
           "verdict": "", "note": ""}
    try:
        proc = run([PY, "-I", PIN_REPAIR_EXECUTOR, "--plan",
                    "--seed", seed], timeout=420)
    except Exception as err:
        row["note"] = "pin-repair --plan spawn failed: %r" % (err,)
        print("FAIL-LOUD: %s - round continues" % row["note"])
        ledger_append(row)
        return
    report = executor_report(proc)
    if proc.returncode == 0 and report:
        verdict = report.get("verdict", "")
        row["verdict"] = verdict if isinstance(verdict, str) else ""
        row["ok"] = bool(report.get("ok"))
    if proc.returncode == 0 and report and report.get("action") == "none":
        print("pin-repair leg: no pin drift (action=none) - clean skip")
        return
    absent = report.get("absent") if report else None
    if (proc.returncode == 0 and report
            and report.get("action") == "plan" and absent):
        row["note"] = ("hosted-blind: %d pinned source(s) unreadable "
                       "here (absent form); drifted=%d; zero commit"
                       % (len(absent), len(report.get("drifted") or [])))
        print("pin-repair leg: %s - round continues" % row["note"])
        ledger_append(row)
        return
    drifted = report.get("drifted") if report else None
    if (proc.returncode == 0 and report
            and report.get("action") == "plan" and drifted):
        if dry:
            print("dry-run: pin re-sign would apply (%d drifted pin(s), "
                  "no writes)" % len(drifted))
            return
        apply_leg(seed, row, drifted)
        return
    plan_failed_row(proc, row)


def outcome_count(value):
    """Non-negative count from a feedback value (number or list); a
    malformed value reads as zero and never invents an alert."""
    if isinstance(value, bool):
        return 0
    if isinstance(value, (int, float)):
        return max(int(value), 0)
    if isinstance(value, list):
        return len(value)
    return 0


def read_cadence_hint():
    """Map docs/scheduling-feedback.json onto the finite cadence tier
    table (A-batch contract deliverable two).  Absent feedback reads
    normal with the absent note; an unreadable or malformed face prints
    loud and reads normal (a broken input never invents an alert).
    Repair actions are the recorded outcome counts (repaired, escalated,
    errors, watch_only_guard_correct); unrecorded rows are not actions.
    Returns the stdout summary dict."""
    summary = {"cadence_hint": "normal", "note": "absent",
               "escalated": None, "repaired": None,
               "repair_action_rate": None, "repair_actions_total": None}
    try:
        with open(FEEDBACK_PATH, "r", encoding="utf-8") as fh:
            doc = json.load(fh)
    except OSError:
        return summary
    except ValueError as err:
        summary["note"] = "invalid-json"
        print("FAIL-LOUD: scheduling-feedback unreadable (%r) - hint "
              "stays normal" % (err,))
        return summary
    outcomes = doc.get("repair_outcomes") if isinstance(doc, dict) else None
    if not isinstance(outcomes, dict):
        summary["note"] = "malformed"
        print("FAIL-LOUD: scheduling-feedback carries no repair_outcomes "
              "object - hint stays normal")
        return summary
    escalated = outcome_count(outcomes.get("escalated"))
    repaired = outcome_count(outcomes.get("repaired"))
    actions = (repaired + escalated
               + outcome_count(outcomes.get("errors"))
               + outcome_count(outcomes.get("watch_only_guard_correct")))
    rate = outcomes.get("repair_action_rate")
    if isinstance(rate, bool) or not isinstance(rate, (int, float)):
        rate = None
    if escalated >= CADENCE_ALERT_ESCALATED or (
            repaired == 0 and actions >= CADENCE_ALERT_MIN_ACTIONS):
        hint = "alert"
    elif rate is not None and rate < CADENCE_SLOW_RATE:
        hint = "slow"
    else:
        hint = "normal"
    return {"cadence_hint": hint,
            "note": ("escalated=%d repaired=%d actions=%d rate=%s"
                     % (escalated, repaired, actions,
                        "n/a" if rate is None else "%.4f" % rate)),
            "escalated": escalated, "repaired": repaired,
            "repair_action_rate": rate, "repair_actions_total": actions}


def emit_cadence_report():
    """Print the round cadence report line; on escalated >= 3 append one
    cadence-alert row to the repair-plan ledger (loud print; the round
    itself continues either way)."""
    summary = read_cadence_hint()
    print("cadence-hint: " + json.dumps(summary, sort_keys=True))
    escalated = summary["escalated"]
    if escalated is not None and escalated >= CADENCE_ALERT_ESCALATED:
        row = {"schema": LEDGER_SCHEMA, "ts": utc_ts(), "run": "round",
               "class": "cadence", "action": "cadence-alert", "ok": False,
               "drifted": [], "verdict": "alert", "note": summary["note"]}
        if ledger_append(row):
            print("CADENCE-ALERT: escalated=%d >= %d - alert row appended "
                  "to %s" % (escalated, CADENCE_ALERT_ESCALATED,
                             ledger_path()))


# ---- selftest (frozen offline vectors; zero network, stub executors in
# a private temp cwd, the default docs/ ledger resolving inside the temp
# volume, the real cron faces never launched) ----

# Census-plan fixtures (jargon_apply --json report shapes read in main:
# the would_fix list, the fixes list, the bare count, unreadable JSON).
CENSUS_ZERO = {"would_fix": []}
CENSUS_TWO = {"would_fix": ["face_a.py", "face_b.py"]}
CENSUS_COUNT = {"fixes": 3}

# Pin-repair plan fixtures (pin_repair --plan one-JSON-line stdout forms
# the plan leg routes on: none / hosted-absent / drifted).  The Python
# forms feed the stub source; the json.dumps forms feed the parse vector.
PLAN_NONE = {"action": "none", "ok": True, "drifted": []}
PLAN_ABSENT = {"action": "plan", "ok": False,
               "absent": ["seeds/pin-a"], "drifted": []}
PLAN_DRIFT = {"action": "plan", "ok": False, "absent": [],
              "drifted": ["seeds/pin-a"]}

# Scheduler plan-face fixtures (schema rocqwash.scheduler-lite.plan/1;
# the verdict gate routes on verdict and reasons; schedulingInput rides
# the trace on a due round).
PLAN_INFLUENCE = {"approvalRateAuto": 0.5, "feedbackPresent": True,
                  "source": "docs/scheduling-feedback.json",
                  "action": "cadence-current",
                  "basis": "approval_rate_auto 0.5 >= 0.5: cadence stays "
                           "measured"}
SCHED_PLAN_DUE = {"schema": "rocqwash.scheduler-lite.plan/1",
                  "verdict": "due", "reasons": [], "fireReady": True,
                  "schedulingInput": PLAN_INFLUENCE}
SCHED_PLAN_QUIET = {"schema": "rocqwash.scheduler-lite.plan/1",
                    "verdict": "quiet", "reasons": [], "fireReady": False,
                    "schedulingInput": PLAN_INFLUENCE}
SCHED_PLAN_BLOCKED = {"schema": "rocqwash.scheduler-lite.plan/1",
                      "verdict": "blocked", "reasons": ["ef-gate-closed"],
                      "fireReady": False,
                      "schedulingInput": PLAN_INFLUENCE}
PLAN_NONE_LINE = json.dumps(PLAN_NONE)
PLAN_ABSENT_LINE = json.dumps(PLAN_ABSENT)
PLAN_DRIFT_LINE = json.dumps(PLAN_DRIFT)

# Cadence feedback fixtures (docs/scheduling-feedback.json shapes judged
# by read_cadence_hint against the finite tier table).
FEEDBACK_ALERT_ESCALATED = {"repair_outcomes": {"escalated": 3,
                                                "repaired": 1}}
FEEDBACK_ALERT_ZERO_REPAIR = {"repair_outcomes": {"escalated": 0,
                                                  "repaired": 0,
                                                  "errors": 5}}
FEEDBACK_SLOW = {"repair_outcomes": {"escalated": 0, "repaired": 2,
                                     "repair_action_rate": 0.1}}
FEEDBACK_NORMAL = {"repair_outcomes": {"escalated": 1, "repaired": 4,
                                       "repair_action_rate": 0.5}}

# Stub executors launched instead of the real ones: each prints or writes
# exactly the report the round reads (or fails on demand) and never
# touches anything outside the temp cwd.  Their per-vector behavior is
# selected by a control file in the cwd (no environment seam needed).
STUB_PIN_REPAIR = '''\
import json
import sys

def read_mode(default):
    try:
        with open("pin-mode.txt", "r", encoding="utf-8") as fh:
            got = fh.read().strip()
    except OSError:
        got = ""
    return got or default

mode = read_mode("none")
if "--plan" in sys.argv[1:]:
    if mode == "fail":
        sys.stderr.write("stub plan failure\\n")
        sys.exit(3)
    reports = %(reports)r
    print(json.dumps(reports[mode]))
    sys.exit(0)
if "--apply" in sys.argv[1:]:
    with open("apply-ran.txt", "w", encoding="utf-8") as fh:
        fh.write("apply\\n")
    print(json.dumps({"action": "apply", "ok": True}))
    sys.exit(0)
sys.exit(5)
''' % {"reports": {"none": PLAN_NONE, "absent": PLAN_ABSENT,
                   "drift": PLAN_DRIFT}}

STUB_JARGON_APPLY = '''\
import json
import sys

def read_mode(default):
    try:
        with open("census-mode.txt", "r", encoding="utf-8") as fh:
            got = fh.read().strip()
    except OSError:
        got = ""
    return got or default

mode = read_mode("zero")
if "--plan" in sys.argv[1:]:
    docs = %(docs)r
    doc = docs[mode]
    if doc is None:
        with open("round-plan.json", "w", encoding="utf-8") as fh:
            fh.write("{not json")
    else:
        with open("round-plan.json", "w", encoding="utf-8") as fh:
            json.dump(doc, fh)
    sys.exit(0)
if "--apply" in sys.argv[1:]:
    with open("apply-ran.txt", "w", encoding="utf-8") as fh:
        fh.write("apply\\n")
    sys.exit(5)  # residue: the apply gate refuses the round
sys.exit(5)
''' % {"docs": {"zero": CENSUS_ZERO, "two": CENSUS_TWO,
                "count": CENSUS_COUNT, "broken": None}}

STUB_SCHEDULER_LITE = '''\
import json
import sys

def read_mode(default):
    try:
        with open("plan-mode.txt", "r", encoding="utf-8") as fh:
            got = fh.read().strip()
    except OSError:
        got = ""
    return got or default

mode = read_mode("due")
if mode == "fail":
    sys.stderr.write("stub plan failure\\n")
    sys.exit(3)
docs = %(docs)r
doc = docs.get(mode, docs["due"])
out = None
if "--out" in sys.argv[1:]:
    out = sys.argv[sys.argv.index("--out") + 1]
if out:
    with open(out, "w", encoding="utf-8") as fh:
        json.dump(doc, fh)
else:
    print(json.dumps(doc))
sys.exit(0)
''' % {"docs": {"due": SCHED_PLAN_DUE, "quiet": SCHED_PLAN_QUIET,
                "blocked": SCHED_PLAN_BLOCKED}}


def selftest():
    """Frozen offline vectors over the judgment faces (executor report
    parsing, the census zero / dry-run / residue / unreadable forms, the
    pin-repair plan verdicts, the cadence tier table).  Zero network; the
    round runs in a private temp cwd against stub executors, so the
    default docs/ ledger lands inside the temp volume; the real cron
    faces never launch.  Returns 0 when every vector is green, 1 with
    the failing names on stdout."""
    failures = []
    total = [0]

    def vec(name, ok, detail):
        total[0] += 1
        print(("PASS " if ok else "FAIL ") + name + " - " + detail)
        if not ok:
            failures.append(name)

    script = os.path.abspath(__file__)
    tmp = tempfile.mkdtemp(prefix="rocqwash_selfevolve_selftest_")
    tools_dir = os.path.join(tmp, "tools")
    docs_dir = os.path.join(tmp, "docs")
    os.makedirs(tools_dir)
    os.makedirs(docs_dir)
    for name, source in (("pin_repair.py", STUB_PIN_REPAIR),
                         ("jargon_apply.py", STUB_JARGON_APPLY),
                         ("scheduler_lite.py", STUB_SCHEDULER_LITE)):
        with open(os.path.join(tools_dir, name), "w",
                  encoding="utf-8", newline="\n") as fh:
            fh.write(source)
    # the ledger seam stays on the tool's own relative default: the round
    # runs with cwd=tmp, so its default docs/ ledger lands inside the
    # temp volume and the standing ledger is never touched
    ledger = os.path.join(docs_dir, "repair-plan-ledger.jsonl")
    global FEEDBACK_PATH
    saved_feedback = FEEDBACK_PATH

    def spawn(argv, cwd=None):
        """One round invocation of this script in the temp cwd (or an
        explicit volume for the git census vector); the child env drops
        the ledger seam variable so the round resolves its default docs/
        path inside the temp volume (the standing ledger never takes
        test rows, even on a host that exports the seam)."""
        child_env = {k: v for k, v in os.environ.items()
                     if k != LEDGER_ENV}
        try:
            p = subprocess.run([sys.executable, "-B", script] + argv,
                               cwd=cwd or tmp, stdout=subprocess.PIPE,
                               stderr=subprocess.STDOUT, timeout=90,
                               env=child_env)
        except subprocess.TimeoutExpired:
            return None, "timeout"
        out = p.stdout.decode("utf-8", "replace") \
            if isinstance(p.stdout, bytes) else (p.stdout or "")
        return p.returncode, out

    def set_mode(name, value):
        with open(os.path.join(tmp, name), "w", encoding="utf-8",
                  newline="\n") as fh:
            fh.write(value)

    def clear():
        for name in ("apply-ran.txt", "round-plan.json",
                     "round-apply.json"):
            path = os.path.join(tmp, name)
            if os.path.exists(path):
                os.remove(path)
        if os.path.exists(ledger):
            os.remove(ledger)

    def ledger_rows():
        with open(ledger, "r", encoding="utf-8") as fh:
            return [json.loads(ln) for ln in fh if ln.strip()]

    try:
        # executor report parsing (the plan reading face)
        rep = executor_report(types.SimpleNamespace(
            stdout="noise line\n" + PLAN_NONE_LINE + "\n"))
        vec("executor-report-last-line-wins",
            rep == {"action": "none", "ok": True, "drifted": []},
            "parsed=%s" % (rep,))
        vec("executor-report-rejects-non-dict",
            executor_report(types.SimpleNamespace(stdout="[1, 2]\n")) is None
            and executor_report(types.SimpleNamespace(stdout="nope\n")) is None
            and executor_report(types.SimpleNamespace(stdout="")) is None,
            "list / invalid / empty stdout all read as None")
        # outcome_count forms (a broken value never invents an alert)
        vec("outcome-count-forms",
            outcome_count(True) == 0 and outcome_count(-3) == 0
            and outcome_count([1, 2, 3]) == 3 and outcome_count("5") == 0,
            "bool / negative / list / string read as 0 / 0 / 3 / 0")

        # exit-face unit vectors (pure faces; the REST POSTs and the git
        # push run only on a live round and stay offline-untested here)
        import base64
        netrc_fix = os.path.join(tmp, "fixture.netrc")
        with open(netrc_fix, "w", encoding="utf-8", newline="\n") as fh:
            fh.write("machine github.com\n"
                     "login round-bot\n"
                     "password hunter2\n"
                     "machine api.github.com\n"
                     "login round-bot2\n"
                     "password s3cret\n")
        vec("netrc-credentials-first-machine",
            netrc_credentials(netrc_fix) == ("round-bot", "hunter2"),
            "got=%s" % (netrc_credentials(netrc_fix),))
        vec("netrc-credentials-missing-file-none",
            netrc_credentials(os.path.join(tmp, "absent.netrc")) is None,
            "an unreadable netrc reads as no credential")
        saved_token = os.environ.get("GITHUB_TOKEN")
        saved_netrc = os.environ.get("NETRC")
        try:
            os.environ["GITHUB_TOKEN"] = "tok-123"
            a = api_auth()
            vec("api-auth-token-bearer",
                bool(a) and a["Authorization"] == "Bearer tok-123",
                "the token face wins first")
            del os.environ["GITHUB_TOKEN"]
            os.environ["NETRC"] = netrc_fix
            a = api_auth()
            want = base64.b64encode(b"round-bot:hunter2").decode("ascii")
            vec("api-auth-netrc-basic",
                bool(a) and a["Authorization"] == "Basic " + want,
                "the netrc face backs the token face")
        finally:
            if saved_token is None:
                os.environ.pop("GITHUB_TOKEN", None)
            else:
                os.environ["GITHUB_TOKEN"] = saved_token
            if saved_netrc is None:
                os.environ.pop("NETRC", None)
            else:
                os.environ["NETRC"] = saved_netrc
        # default-deny network gate (red-sec-001): the pure evaluation face
        # only (the stations themselves stay offline-untested here, same
        # discipline as the REST POSTs above)
        saved_gate = os.environ.get(ENV_NET_GATE)
        try:
            os.environ.pop(ENV_NET_GATE, None)
            vec("net-gate-default-deny",
                net_gate_missing() == [ENV_NET_GATE + " (must be 1)"],
                "absent opt-in environment = the gate names the missing face")
            os.environ[ENV_NET_GATE] = "1"
            vec("net-gate-opt-in-empty-missing",
                net_gate_missing() == [],
                "the explicit 1 opt-in empties the missing list")
            os.environ[ENV_NET_GATE] = "0"
            vec("net-gate-other-value-still-denied",
                net_gate_missing() != [],
                "a value other than 1 stays denied (value gate, not presence)")
        finally:
            if saved_gate is None:
                os.environ.pop(ENV_NET_GATE, None)
            else:
                os.environ[ENV_NET_GATE] = saved_gate
        body = pr_body(["a.md"], {"branch": "selfevolve/round-b",
                                  "head": "h", "mode": "clean-head",
                                  "dirty_entries": 4}, ["a.md"])
        vec("pr-payload-faces",
            "3 face(s)" in pr_title(3) and "20261213" in body
            and "`a.md`" in body and "dirty_entries" in body,
            "title/body carry the count, the order id, faces, disclosure")
        vec("written-files-extraction",
            written_files({"files": [{"path": "a.py", "written": True},
                                     {"path": "b.py", "written": False},
                                     {"path": "c.py", "written": True}]})
            == ["a.py", "c.py"]
            and written_files(None) == [] and written_files({}) == [],
            "only written=true rows enter the commit set")
        vec("compact-ts-face",
            re.match(r"^\d{8}T\d{6}Z$", compact_ts()) is not None,
            "branch-safe UTC stamp: %s" % compact_ts())
        vec("direct-main-flag-face",
            build_parser().parse_args([]).direct_main is False
            and build_parser().parse_args(
                ["--direct-main"]).direct_main is True,
            "the exemption flag defaults off and parses on")

        # cadence tier table (fixtures through read_cadence_hint)
        def cadence(doc, raw=None):
            path = os.path.join(tmp, "feedback.json")
            with open(path, "w", encoding="utf-8", newline="\n") as fh:
                fh.write(raw if raw is not None
                         else json.dumps(doc, sort_keys=True))
            global FEEDBACK_PATH
            FEEDBACK_PATH = path
            return read_cadence_hint()

        s = cadence(FEEDBACK_ALERT_ESCALATED)
        vec("cadence-escalated-alert",
            s["cadence_hint"] == "alert" and s["escalated"] == 3,
            "hint=%s note=%s" % (s["cadence_hint"], s["note"]))
        s = cadence(FEEDBACK_ALERT_ZERO_REPAIR)
        vec("cadence-zero-repair-alert",
            s["cadence_hint"] == "alert"
            and s["repair_actions_total"] == 5,
            "hint=%s note=%s" % (s["cadence_hint"], s["note"]))
        s = cadence(FEEDBACK_SLOW)
        vec("cadence-rate-slow", s["cadence_hint"] == "slow",
            "hint=%s note=%s" % (s["cadence_hint"], s["note"]))
        s = cadence(FEEDBACK_NORMAL)
        vec("cadence-normal",
            s["cadence_hint"] == "normal"
            and s["repair_actions_total"] == 5,
            "hint=%s note=%s" % (s["cadence_hint"], s["note"]))
        s = cadence(None, raw="{not json")
        vec("cadence-unreadable-stays-normal",
            s["cadence_hint"] == "normal" and s["note"] == "invalid-json",
            "hint=%s note=%s" % (s["cadence_hint"], s["note"]))
        s = cadence({"other": 1})
        vec("cadence-malformed-stays-normal",
            s["cadence_hint"] == "normal" and s["note"] == "malformed",
            "hint=%s note=%s" % (s["cadence_hint"], s["note"]))
        FEEDBACK_PATH = os.path.join(tmp, "absent-feedback.json")
        s = read_cadence_hint()
        vec("cadence-absent-normal",
            s["cadence_hint"] == "normal" and s["note"] == "absent",
            "hint=%s note=%s" % (s["cadence_hint"], s["note"]))

        # round forms through the real flag face (stub executors, temp cwd)
        apply_ran = os.path.join(tmp, "apply-ran.txt")
        clear()
        set_mode("census-mode.txt", "zero")
        rc, out = spawn([])
        vec("census-zero-clean-noop-rc0",
            rc == 0 and "clean no-op pass" in out
            and not os.path.exists(apply_ran),
            "rc=%s zero fixes exit clean (no apply face launched)" % rc)
        clear()
        set_mode("census-mode.txt", "two")
        rc, out = spawn(["--dry-run"])
        vec("census-dry-run-rc0-no-writes",
            rc == 0 and "dry-run: 2 fixes would apply" in out
            and not os.path.exists(apply_ran),
            "rc=%s dry-run plans only (no apply face launched)" % rc)
        clear()
        set_mode("census-mode.txt", "count")
        rc, out = spawn([])
        vec("census-apply-residue-refused-rc2",
            rc == 2 and "apply residue gate refused" in out
            and os.path.exists(apply_ran),
            "rc=%s residue gate refuses the round (fail-loud)" % rc)
        clear()
        set_mode("census-mode.txt", "broken")
        rc, out = spawn([])
        vec("census-unreadable-rc3",
            rc == 3 and "census report unreadable" in out,
            "rc=%s an unreadable plan report reads rc 3" % rc)

        # scheduler verdict gate (plan-face stub decides before any
        # census or apply face launches)
        clear()
        set_mode("census-mode.txt", "two")
        set_mode("plan-mode.txt", "quiet")
        rc, out = spawn(["--dry-run"])
        vec("verdict-quiet-skips-round",
            rc == 0 and "scheduler verdict quiet" in out
            and "would apply" not in out
            and not os.path.exists(apply_ran),
            "rc=%s the quiet gate skips before the census face" % rc)
        clear()
        set_mode("census-mode.txt", "two")
        set_mode("plan-mode.txt", "blocked")
        rc, out = spawn(["--dry-run"])
        vec("verdict-blocked-skips-round",
            rc == 0 and "scheduler verdict blocked" in out
            and "ef-gate-closed" in out
            and not os.path.exists(apply_ran),
            "rc=%s the blocked gate names its reasons" % rc)
        clear()
        set_mode("census-mode.txt", "two")
        set_mode("plan-mode.txt", "due")
        rc, out = spawn(["--dry-run"])
        vec("verdict-due-round-proceeds",
            rc == 0 and "dry-run: 2 fixes would apply" in out,
            "rc=%s the due gate passes through to the round" % rc)
        clear()
        set_mode("census-mode.txt", "two")
        set_mode("plan-mode.txt", "fail")
        rc, out = spawn(["--dry-run"])
        vec("verdict-fail-open-proceeds-loud",
            rc == 0 and "scheduler plan face rc=3" in out
            and "dry-run: 2 fixes would apply" in out,
            "rc=%s fail-open keeps the round unenforced, no trace" % rc)
        clear()
        set_mode("census-mode.txt", "zero")
        set_mode("pin-mode.txt", "none")
        rc, out = spawn(["--pin-repair"])
        vec("plan-none-clean-skip-no-row",
            rc == 0 and "no pin drift" in out and not os.path.exists(ledger),
            "rc=%s action=none skips clean (zero ledger rows)" % rc)
        clear()
        set_mode("pin-mode.txt", "absent")
        rc, out = spawn(["--pin-repair"])
        rows = ledger_rows() if os.path.exists(ledger) else []
        vec("plan-absent-hosted-blind-row",
            rc == 0 and len(rows) == 1 and rows[0]["ok"] is False
            and rows[0]["note"].startswith("hosted-blind"),
            "rc=%s rows=%s" % (rc, rows))
        clear()
        set_mode("pin-mode.txt", "drift")
        rc, out = spawn(["--pin-repair", "--dry-run"])
        vec("plan-drift-dry-would-apply-only",
            rc == 0 and "would apply (1 drifted pin" in out
            and not os.path.exists(apply_ran)
            and not os.path.exists(ledger),
            "rc=%s dry-run plans the apply without launching it" % rc)
        clear()
        set_mode("pin-mode.txt", "fail")
        rc, out = spawn(["--pin-repair"])
        rows = ledger_rows() if os.path.exists(ledger) else []
        vec("plan-fail-loud-ledger-row",
            rc == 0 and len(rows) == 1 and rows[0]["ok"] is False
            and "exit 3" in rows[0]["note"],
            "rc=%s a failed plan records one loud ledger row" % rc)

        # clean-HEAD census face on a real temp git volume (30eaf61 rule):
        # the census plan measures the committed HEAD image and the live
        # tree's dirty count is a loud disclosure, never a fitness input
        git_tmp = tempfile.mkdtemp(prefix="rocqwash_round_git_")
        try:
            os.makedirs(os.path.join(git_tmp, "tools"))
            for name, source in (("pin_repair.py", STUB_PIN_REPAIR),
                                 ("jargon_apply.py", STUB_JARGON_APPLY),
                                 ("scheduler_lite.py",
                                  STUB_SCHEDULER_LITE)):
                with open(os.path.join(git_tmp, "tools", name), "w",
                          encoding="utf-8", newline="\n") as fh:
                    fh.write(source)
            env_g = {k: v for k, v in os.environ.items()
                     if k != LEDGER_ENV}
            env_g.update({"GIT_AUTHOR_NAME": "t",
                          "GIT_AUTHOR_EMAIL": "t@t",
                          "GIT_COMMITTER_NAME": "t",
                          "GIT_COMMITTER_EMAIL": "t@t",
                          "GIT_AUTHOR_DATE": "2026-01-01T00:00:00 +0000",
                          "GIT_COMMITTER_DATE":
                              "2026-01-01T00:00:00 +0000"})
            for g_args in (("init",), ("add", "tools"),
                           ("commit", "-m", "seed")):
                p = subprocess.run(["git", "-C", git_tmp] + list(g_args),
                                   env=env_g, stdout=subprocess.PIPE,
                                   stderr=subprocess.STDOUT)
                if p.returncode != 0:
                    fails.append("git %s failed: %s"
                                 % (g_args[0], p.stdout[-200:]))
            with open(os.path.join(git_tmp, "untracked-face.md"), "w",
                      encoding="utf-8", newline="\n") as fh:
                fh.write("live dirt\n")
            rc, out = spawn(["--dry-run"], cwd=git_tmp)
            disclosure = None
            for ln in out.splitlines():
                if ln.startswith("tree: "):
                    try:
                        disclosure = json.loads(ln[len("tree: "):])
                    except ValueError:
                        pass
            vec("census-clean-head-disclosure",
                rc == 0 and disclosure is not None
                and disclosure.get("mode") == "clean-head"
                and disclosure.get("dirty_entries") == 1
                and bool(disclosure.get("head")),
                "rc=%s mode=%s dirty=%s"
                % (rc, disclosure and disclosure.get("mode"),
                   disclosure and disclosure.get("dirty_entries")))
            vec("census-dry-run-still-clean-noop",
                rc == 0 and "dry-run" not in out
                and "clean no-op pass" in out,
                "rc=%s the zero-fix HEAD census exits clean" % rc)
        finally:
            shutil.rmtree(git_tmp, ignore_errors=True)
    finally:
        FEEDBACK_PATH = saved_feedback
        shutil.rmtree(tmp, ignore_errors=True)
    print("selftest: %d vector(s), %d FAIL" % (total[0], len(failures)))
    if failures:
        print("selftest RED: %s" % ", ".join(failures))
        return 1
    return 0


def main(argv=None):
    args = build_parser().parse_args(argv)
    if args.selftest:
        return selftest()
    dry = args.dry_run
    if not dry:
        # the one round-start gate reading (red-sec-001): the verdict is
        # disclosed once, loudly, before any work; the enforcement sits at
        # the network stations themselves (a no-fix round must stay able to
        # exit clean with the gate closed)
        gate = net_gate_missing()
        if gate:
            print("net gate: DENIED (default-deny; missing: %s) - the "
                  "push/PR/dispatch legs will refuse loudly"
                  % ", ".join(gate))
        else:
            print("net gate: ALLOWED (%s=1)" % ENV_NET_GATE)
    if args.pin_repair:
        try:
            pin_repair_leg(dry, args.seed)
        except Exception as err:
            print("FAIL-LOUD: pin-repair leg raised (%r) - round "
                  "continues" % (err,))
            try:
                ledger_append({"schema": LEDGER_SCHEMA, "ts": utc_ts(),
                               "run": "round", "class": "R15",
                               "action": "plan", "ok": False,
                               "drifted": [], "verdict": "",
                               "note": "pin-repair leg internal error: "
                                       "%r" % (err,)})
            except Exception as row_err:
                print("FAIL-LOUD: pin-repair ledger row also failed: %r"
                      % (row_err,))
    try:
        emit_cadence_report()
    except Exception as err:
        print("FAIL-LOUD: cadence report raised (%r) - round continues"
              % (err,))

    # The scheduler plan face (tools/scheduler_lite.py) is read-only and
    # plan-only by construction, and it decides the verdict gate BEFORE
    # any apply: quiet or blocked = a loud data skip (exit 0, the round
    # never starts), due = the round fires and the plan document rides
    # the commit as the scheduling_input trace (the contract in
    # tools/learning_feedback.py).  A plan-face failure or an unreadable
    # or unknown-verdict plan is loud fail-open: the round proceeds
    # unenforced with no trace rather than guessing a verdict.
    trace_arg = []
    plan_fd, plan_path = tempfile.mkstemp(prefix="rocqwash-plan-",
                                          suffix=".json")
    os.close(plan_fd)

    def discard_plan():
        if plan_path and os.path.isfile(plan_path):
            os.unlink(plan_path)

    res = run([PY, "tools/scheduler_lite.py", "plan", "--json",
               "--out", plan_path], timeout=120)
    verdict, reasons = "", []
    if res.returncode != 0:
        print("scheduler plan face rc=%s; the round proceeds unenforced "
              "and carries no scheduling trace" % res.returncode)
    else:
        try:
            with open(plan_path, "r", encoding="utf-8") as fh:
                plan_doc = json.load(fh)
            verdict = plan_doc.get("verdict", "")
            reasons = plan_doc.get("reasons") or []
            if verdict not in ("quiet", "due", "blocked"):
                raise ValueError("unknown verdict %r" % (verdict,))
            trace_arg = ["--scheduler-plan", plan_path]
        except Exception as err:
            print("scheduler plan unreadable (%r); the round proceeds "
                  "unenforced and carries no scheduling trace" % (err,))
            verdict = ""
    if verdict in ("quiet", "blocked"):
        print("scheduler verdict %s: no jargon round fires (%s)"
              % (verdict, "; ".join(str(r) for r in reasons)
                  or "cadence or gate state holds the round"))
        discard_plan()
        return 0

    # census fitness face: the plan measures the committed HEAD tree
    # (clean-head image), the live tree's dirty count is a loud
    # disclosure, and the pre-round dirty set rides along for the
    # commit face's overlap accounting (30eaf61 pollution rule)
    scan_root, tree, pre_dirty = census_scan_root(".")
    print("tree: " + json.dumps(tree, sort_keys=True))
    plan = run([PY, "tools/jargon_apply.py", "--tree", scan_root, "--plan",
                "--json", "round-plan.json"])
    try:
        report = json.load(open("round-plan.json", encoding="utf-8"))
    except Exception as err:
        print("census report unreadable: %r" % err)
        discard_plan()
        return 3
    fixes = (report.get("would_fix")
             or report.get("fixes")
             or report.get("would_fix_count")
             or [])
    n = len(fixes) if isinstance(fixes, list) else int(fixes or 0)
    print("census: would_fix=%s (%s tree)" % (n, tree["mode"]))
    if n == 0:
        print("no qualifying mechanical fixes this round - clean no-op pass")
        discard_plan()
        return 0
    if dry:
        print("dry-run: %d fixes would apply (no writes)" % n)
        discard_plan()
        return 0

    res = run([PY, "tools/jargon_apply.py", "--tree", ".", "--apply",
               "--json", "round-apply.json"], timeout=600)
    print("apply rc=%s %s" % (res.returncode,
                              (res.stderr or res.stdout).strip()[-300:]))
    if res.returncode != 0:
        print("FAIL-LOUD: apply residue gate refused the round")
        discard_plan()
        return 2

    # the commit carries exactly the faces the apply wrote (round-apply
    # .json written=true rows) - never the whole `git diff` of a shared
    # tree, which once swallowed parallel-seat uncommitted work (30eaf61
    # swallow rule). A written face that was already dirty before the
    # round is disclosed loudly: the commit carries that neighbor content
    # as-is (file-granular staging cannot split it).
    try:
        with open("round-apply.json", encoding="utf-8") as fh:
            apply_report = json.load(fh)
    except Exception as err:
        print("FAIL-LOUD: apply report unreadable: %r" % err)
        discard_plan()
        return 2
    changed = written_files(apply_report)
    if not changed:
        print("apply wrote no faces - no-op pass")
        discard_plan()
        return 0
    print("changed faces (%d): %s" % (len(changed), ", ".join(changed[:20])))
    overlap = sorted(set(changed) & pre_dirty)
    if overlap:
        print("SHARED-TREE NOTE: %d written face(s) carry pre-round "
              "uncommitted content committed as-is: %s"
              % (len(overlap), ", ".join(overlap[:10])))

    for f in changed:
        if f.endswith(".py"):
            rc = run([PY, "-m", "py_compile", f])
            if rc.returncode != 0:
                print("FAIL-LOUD: py_compile %s red" % f)
                discard_plan()
                return 2
        elif f.endswith(".sh"):
            rc = run(["bash", "-n", f])
            if rc.returncode != 0:
                print("FAIL-LOUD: bash -n %s red" % f)
                discard_plan()
                return 2
    for face, largs in (("norm_lint", ["--tree", "."]),
                        ("doc_lint", [])):
        rc = run([PY, "tools/%s.py" % face] + largs, timeout=600)
        print("advisory %s rc=%s" % (face, rc.returncode))

    files_arg = ",".join(changed)
    res = run([PY, "tools/auto_round.py", "commit", "--repo-root", ".",
               "--classes", "jargon", "--class-confidence", "jargon=1.0",
               "--message", "selfevolve cron round: mechanical jargon sweep",
               "--files", files_arg] + trace_arg, timeout=600)
    discard_plan()
    print("auto_round commit rc=%s %s" % (
        res.returncode,
        ((res.stdout or "") + (res.stderr or "")).strip()[-300:]))
    if res.returncode != 0:
        print("FAIL-LOUD: auto_round admission refused the round")
        return 2

    return exit_face(changed, tree, overlap, args.direct_main)


if __name__ == "__main__":
    sys.exit(main())
