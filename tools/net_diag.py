#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""net_diag.py - network self-diagnosis with controlled repair (rocqwash tools/).

Purpose.  One face, four modes.  diagnose runs three independent probe lanes
  against one host and answers one typed verdict family from the
  rocqwash-net-ops discriminant table: healthy / dead-pin / bridge-hijacked /
  probe-masked / deep-window.  The git lane reads the real global insteadOf
  table first (a file:// mirror rewrite is the bridge-hijack signature) and
  then runs git ls-remote with GIT_CONFIG_GLOBAL/GIT_CONFIG_SYSTEM scrubbed
  from the child environment (the direct face).  The api lane walks the
  candidate IP pool with curl --resolve.  The browser lane rides PowerShell
  Invoke-WebRequest, whose .NET stack reads the real hosts file - so a
  disagreement between the lanes is itself evidence (probe-masked).
  prescribe is the offline pure decision tree from a symptom family to a
  prescription: self-healing families carry net_repin steps, non-self-healing
  families point at the window, the off-net lane, or the mirror feed
  (_feed_mirror_rocqwash.py).  pool probes the candidate table hot/cold.
  repin performs the controlled repair: the hosts pin written under env
  ROCWASH_HOSTS_PATH (default the platform hosts path; platform elevation is
  the caller environment's responsibility, an EACCES is the typed
  HOSTS-EACCES error), the git http.curloptResolve set/unset under env
  ROCWASH_GIT_CONFIG (default git --global), and ipconfig /flushdns, every
  action carrying one audit JSONL line at env ROCWASH_NET_LOG.
Interface.  python3 tools/net_diag.py --action diagnose|prescribe|pool|repin
  [--symptom FAMILY] [--host HOSTNAME] [--target-ip IP] [--confirm-ip IP]
  [--pool IP,IP,..] [--unset-pin] [--skip-flush] [--json OUT] | --selftest
Dependencies.  Python 3 standard library only; diagnose/pool/repin ride the
  host's git/curl/powershell/ipconfig binaries through subprocess; the MCP
  face is net-gated server-side per the ROCQWASH_MCP_ALLOW_NET convention;
  --selftest and prescribe are zero network and zero real-file (all writes
  on temporary paths).
Evidence.  --selftest six frozen vectors V1-V6 (verdict fixtures, bridge
  row parse, prescription tree, temp-hosts repin walk, the confirm
  refusals); the real hosts file is never touched by a test.
Exit-codes.  0 = the mode completed (a probe failure is data, never an
  error); 1 = mode-level fail-loud (a refused repin, an unwritable audit
  ledger, a red selftest vector); 2 = usage error.
"""

# Extended contract (kept outside the five-field header):
#
# Verdict discriminant (the rocqwash-net-ops table, priority high to low):
#   bridge-hijacked - the global insteadOf table carries a url.<X>.insteadOf
#     row whose X is a file:// mirror; every github fetch is rewritten into
#     the local bridge before any wire is touched (checked first).
#   probe-masked - the probe lanes disagree (git ok while browser dead, or
#     the reverse, or both main lanes ok while the api pool is all cold):
#     one lane is being answered by a local intercept, not the target.
#   dead-pin - the main lanes are dead while curl --resolve finds a hot
#     candidate IP: a reachable address exists but the pins in use are stale.
#   deep-window - every lane dead and every candidate cold: the network
#     window itself is closed; the only cure is waiting, never a blind pin.
#   healthy - git ok, browser ok, and at least one candidate answers.
#   A lane whose binary is missing lands "unavailable" and counts as dead
#   in the composition, with the reason kept in its evidence.
#
# Repin law: --target-ip must be an IP literal; --confirm-ip must equal it
#   verbatim (the CLI-side twin of the server elicitation release law
#   M-U8: CONFIRM-MISSING / CONFIRM-MISMATCH typed refusals, exit 1, no
#   write happens).  The hosts edit is a marker block
#   "# rocqwash-net-diag begin/end" holding one "<ip> <host>" line; a
#   re-run replaces the block in place (idempotent), --unset-pin removes
#   the block and unsets the git key.  Every action (hosts-write,
#   git-set/git-unset, flushdns) appends one audit JSONL line
#   {ts, action, detail} to the ROCWASH_NET_LOG ledger (default
#   docs/net-diag-audit.jsonl under the working directory); a ledger write
#   failure is the typed AUDIT-WRITE-FAILED exit 1, never a silent repair.
#
# Schemas: rocqwash-net-diag-diagnosis/1, rocqwash-net-diag-prescription/1,
#   rocqwash-net-diag-pool/1, rocqwash-net-diag-repin/1 - every report
#   carries its schema token and "at" (wall-clock UTC); probe failures are
#   report data, never rc.
#
# Defaults: host github.com; the built-in candidate pool is the frozen
#   GitHub front-end array (env ROCWASH_NET_POOL overrides, comma
#   separated); the diagnose api lane walks the first four candidates to
#   keep the lane inside its wall-clock budget (pool mode walks all).

import argparse
import ipaddress
import json
import os
import platform
import re
import subprocess
import sys
import time

SCHEMA_DIAG = "rocqwash-net-diag-diagnosis/1"
SCHEMA_PRESCRIBPTION = "rocqwash-net-diag-prescription/1"
SCHEMA_POOL = "rocqwash-net-diag-pool/1"
SCHEMA_REPIN = "rocqwash-net-diag-repin/1"

VERDICT_FAMILIES = (
    "healthy", "dead-pin", "bridge-hijacked", "probe-masked", "deep-window",
)
SYMPTOM_FAMILIES = VERDICT_FAMILIES + ("mirror-lag", "waf-offnet")

DEFAULT_HOST = "github.com"
DEFAULT_POOL = [
    "140.82.112.3", "140.82.113.3", "140.82.114.3", "140.82.116.3",
    "140.82.121.3", "20.205.243.166", "20.27.177.113", "20.200.245.247",
]
DIAG_POOL_WALK = 4

HOSTS_BEGIN = "# rocqwash-net-diag begin"
HOSTS_END = "# rocqwash-net-diag end"
GIT_KEY_FMT = "http.https://{0}/.curloptResolve"
GIT_RESOLVE_FMT = "{0}:443:{1}"

HOSTS_PATH_ENV = "ROCWASH_HOSTS_PATH"
GIT_CONFIG_ENV = "ROCWASH_GIT_CONFIG"
NET_LOG_ENV = "ROCWASH_NET_LOG"
NET_POOL_ENV = "ROCWASH_NET_POOL"

LANE_TIMEOUT_GIT = 30
LANE_TIMEOUT_PS = 25
CURL_MAX_TIME = "12"
CURL_CONNECT_TIMEOUT = "8"

DEAD_PATTERNS = (
    "could not resolve", "connection timed out", "failed to connect",
    "connection refused", "ssl", "tls", "timeout", "unreachable",
    "unable to access",
)
CONTACT_PATTERNS = ("repository not found", "authentication", "permission",
                    "denied")


def _now():
    """Wall-clock UTC timestamp (the audit and report face)."""
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def _default_hosts_path():
    """The platform hosts path (the default face of ROCWASH_HOSTS_PATH)."""
    if os.name == "nt":
        return r"C:\Windows\System32\drivers\etc\hosts"
    return "/etc/hosts"


# ---- pure verdict machinery (fixture-proven under --selftest) ----

def parse_insteadof_rows(config_text):
    """Parse `git config --get-regexp` output into insteadOf rows.

    Each output line is `url.<target>.insteadof <prefix>`; the section
    token carries where fetches are rewritten TO, the value carries the
    prefix that gets rewritten AWAY.  A row is a bridge hijack exactly
    when the section target is a file:// mirror."""
    rows = []
    for raw in (config_text or "").splitlines():
        line = raw.strip()
        if not line:
            continue
        match = re.match(r"^url\.(.+)\.insteadof\s+(.+)$", line)
        if match is None:
            continue
        target = match.group(1).strip()
        prefix = match.group(2).strip()
        rows.append({
            "target": target,
            "prefix": prefix,
            "hijack": target.startswith("file://"),
        })
    return rows


def compose_verdict(git_lane, api_lane, browser_lane):
    """The discriminant table (priority high to low) over the three lane
    results.  Pure: the same lane inputs always answer the same family;
    the fixtures under --selftest pin each family."""
    git_ok = git_lane.get("transport") == "ok"
    browser_ok = browser_lane.get("transport") == "ok"
    hot = [ip for ip in (api_lane.get("hot") or []) if ip]
    if any(row.get("hijack") for row in git_lane.get("hijack_rows") or []):
        return "bridge-hijacked"
    if git_ok != browser_ok:
        return "probe-masked"
    if git_ok and browser_ok:
        if hot:
            return "healthy"
        return "probe-masked"
    if hot:
        return "dead-pin"
    return "deep-window"


def build_prescription(family):
    """The offline decision tree from a symptom family to the prescription
    body: self-healing families carry net_repin steps; deep-window waits;
    bridge-hijacked points at the insteadOf table; waf-offnet points off
    the network; mirror-lag points at the mirror feed script.  Zero
    subprocess, zero network - the tree is data."""
    if family == "healthy":
        return {
            "self_heal": False,
            "steps": [],
            "note": "all lanes agree; no action",
        }
    if family == "dead-pin":
        return {
            "self_heal": True,
            "steps": [
                "run net_diag --action pool to rank the candidate IPs",
                "run net_diag --action repin --target-ip <hottest-ip> "
                "--confirm-ip <hottest-ip>",
                "re-run net_diag --action diagnose to confirm the healthy "
                "family",
            ],
            "note": "a hot candidate exists; the stale pin is the disease "
                    "and repin is the cure",
        }
    if family == "deep-window":
        return {
            "self_heal": False,
            "steps": [
                "wait for the network window (stable-window rule, "
                "tools/net_probe.py); re-run diagnose later",
                "never pin blindly: every candidate is cold, a repin now "
                "writes a dead address",
            ],
            "note": "the window itself is closed; waiting is the cure",
        }
    if family == "bridge-hijacked":
        return {
            "self_heal": False,
            "steps": [
                "read the rewrite table: git config --global --get-regexp "
                "'^url\\..*\\.insteadof$'",
                "remove the file:// bridge row (git config --global --unset "
                "url.<mirror>.insteadOf) - an operator action, repin cannot "
                "and must not rewrite the global insteadOf table",
                "re-run net_diag --action diagnose",
            ],
            "note": "the hijack lives in the git config bridge, not in any "
                    "pin",
        }
    if family == "probe-masked":
        return {
            "self_heal": False,
            "steps": [
                "read the real hosts file for stale rocqwash-net-diag "
                "blocks (or foreign pins) for the host",
                "if a stale local pin is found, run net_diag --action repin "
                "--unset-pin --confirm-ip <pinned-ip> --target-ip "
                "<pinned-ip>",
                "check the local proxy env (HTTP(S)_PROXY) answering one "
                "lane but not the others; then re-run diagnose",
            ],
            "note": "one lane is answered by a local intercept; find the "
                    "intercept before repairing",
        }
    if family == "mirror-lag":
        return {
            "self_heal": False,
            "steps": [
                "re-feed and re-pin the dev-tree mirror with "
                "_feed_mirror_rocqwash.py (the R23 mirror-lag root cure: "
                "live tip, pin check, feed)",
            ],
            "note": "the mirror side lags main; the cure is the feed lane, "
                    "never a local repin",
        }
    if family == "waf-offnet":
        return {
            "self_heal": False,
            "steps": [
                "the egress is WAF-blocked or off the network: switch the "
                "network or the egress lane; no local repair applies",
            ],
            "note": "off-net is an environment state, not a pin state",
        }
    raise ValueError("unknown symptom family: {0}".format(family))


# ---- subprocess lanes (the network faces; failures are data) ----

def _run(argv, timeout_s, extra_env_remove=()):
    """One hard-timeout subprocess; returns (rc, stdout, stderr) or
    (None, "", reason) on spawn/timeout failure.  Never raises."""
    env = dict(os.environ)
    for key in extra_env_remove:
        env.pop(key, None)
    try:
        completed = subprocess.run(
            argv, env=env, stdin=subprocess.DEVNULL,
            stdout=subprocess.PIPE, stderr=subprocess.PIPE,
            timeout=timeout_s, check=False,
        )
        return (completed.returncode,
                completed.stdout.decode("utf-8", errors="replace"),
                completed.stderr.decode("utf-8", errors="replace"))
    except FileNotFoundError:
        return None, "", "binary not found: {0}".format(argv[0])
    except PermissionError as exc:
        return None, "", "spawn refused: {0}".format(exc)
    except subprocess.TimeoutExpired:
        return None, "", "timeout after {0}s".format(timeout_s)


def _classify_git_stderr(text):
    """Classify one git ls-remote failure into dead evidence or a
    server-contacted outcome (an auth/not-found answer proves the wire)."""
    lowered = (text or "").lower()
    for token in CONTACT_PATTERNS:
        if token in lowered:
            return "ok", "server contacted: {0}".format(token)
    for token in DEAD_PATTERNS:
        if token in lowered:
            return "dead", text.strip().splitlines()[-1][:160] if text.strip() \
                else token
    return "dead", (text.strip()[:160] or "rc nonzero")


def lane_git(host):
    """The git lane: the real insteadOf bridge check first (read-only,
    against the real global config), then the direct ls-remote with
    GIT_CONFIG_GLOBAL/GIT_CONFIG_SYSTEM scrubbed from the child env."""
    rc, out, err = _run(
        ["git", "config", "--global", "--get-regexp",
         r"^url\..+\.insteadof$"], 15)
    hijack_rows = []
    if rc == 0:
        hijack_rows = parse_insteadof_rows(out)
    elif rc not in (1,):  # rc 1 = no matches; anything else is loud data
        hijack_rows = []
    url = "https://{0}/git/git.git".format(host) if host == DEFAULT_HOST \
        else "https://{0}".format(host)
    rc2, out2, err2 = _run(
        ["git", "ls-remote", url, "HEAD"], LANE_TIMEOUT_GIT,
        extra_env_remove=("GIT_CONFIG_GLOBAL", "GIT_CONFIG_SYSTEM"))
    if rc2 == 0:
        transport, evidence = "ok", "ls-remote answered {0} line(s)".format(
            len(out2.strip().splitlines()))
    elif rc2 is None:
        transport, evidence = "unavailable", err2
    else:
        transport, evidence = _classify_git_stderr(err2 or out2)
    return {
        "transport": transport,
        "bridge_hijack": any(row["hijack"] for row in hijack_rows),
        "hijack_rows": hijack_rows,
        "evidence": evidence,
        "url": url,
    }


def _curl_resolve(host, ip):
    """One curl --resolve attempt (HEAD: headers only, no body download);
    returns (hot, http_code, evidence)."""
    argv = [
        "curl", "-sS", "-I", "--max-time", CURL_MAX_TIME,
        "--connect-timeout", CURL_CONNECT_TIMEOUT,
        "-w", "%{http_code}", "--resolve", "{0}:443:{1}".format(host, ip),
        "https://{0}".format(host),
    ]
    rc, out, err = _run(argv, 20)
    code = (out or "").strip().splitlines()[-1].strip() \
        if (out or "").strip() else ""
    if rc == 0 and code.isdigit() and int(code) > 0:
        return True, int(code), ""
    return False, None, (err.strip().splitlines() or [""])[-1][:160]


def lane_api(host, pool):
    """The api lane: walk the candidate pool with curl --resolve; the
    diagnose budget walks the first DIAG_POOL_WALK candidates, pool mode
    walks all."""
    hot, cold, rows = [], [], []
    for ip in pool:
        probe_ip, probe_host = (ip.split("=", 1) + [host])[:2] \
            if "=" in ip else (ip, host)
        got, code, evidence = _curl_resolve(probe_host, probe_ip)
        if got:
            hot.append(probe_ip)
        else:
            cold.append(probe_ip)
        rows.append({"ip": probe_ip, "host": probe_host, "http_code": code,
                     "hot": got, "evidence": evidence})
    return {"hot": hot, "cold": cold, "rows": rows}


def lane_browser(host):
    """The browser lane: PowerShell Invoke-WebRequest (HEAD); the .NET
    stack reads the real hosts file, so this lane disagrees with the
    cleared-env git lane exactly when a local pin intercepts."""
    if platform.system() != "Windows":
        return {"transport": "unavailable",
                "evidence": "powershell lane is the Windows face; "
                            "non-windows platform",
                "status": None}
    script = (
        "try {{ $r = Invoke-WebRequest -Uri 'https://{0}' -UseBasicParsing "
        "-Method Head -TimeoutSec 15; Write-Output $r.StatusCode }} catch {{ "
        "Write-Output ('ERR ' + $_.Exception.Message); exit 1 }}".format(host)
    )
    rc, out, err = _run(
        ["powershell", "-NoProfile", "-NonInteractive", "-Command", script],
        LANE_TIMEOUT_PS)
    text = (out or "").strip()
    if rc == 0 and text.isdigit():
        return {"transport": "ok", "status": int(text),
                "evidence": "Invoke-WebRequest status {0}".format(text)}
    if rc is None:
        return {"transport": "unavailable", "status": None, "evidence": err}
    evidence = text or err
    return {"transport": "dead", "status": None,
            "evidence": evidence.strip().splitlines()[-1][:160]
            if evidence.strip() else "exit {0}".format(rc)}


# ---- audit ledger ----

def audit_path():
    """The repin audit ledger path: env ROCWASH_NET_LOG first, else
    docs/net-diag-audit.jsonl under the working directory.  None is never
    guessed: an unresolvable ledger is the typed AUDIT-WRITE-FAILED exit."""
    override = os.environ.get(NET_LOG_ENV, "")
    if override:
        return override
    return os.path.join(os.getcwd(), "docs", "net-diag-audit.jsonl")


def audit_append(action, detail):
    """One append-only JSONL audit line {ts, action, detail}; pure facts.
    A write failure raises (the caller converts it to the typed exit-1):
    a repin that cannot be audited must not run silently."""
    path = audit_path()
    parent = os.path.dirname(path)
    if parent and not os.path.isdir(parent):
        os.makedirs(parent)
    with open(path, "a", encoding="utf-8") as handle:
        handle.write(json.dumps({"ts": _now(), "action": action,
                                 "detail": detail}, sort_keys=True) + "\n")


# ---- repin (the controlled repair) ----

def hosts_block_text(host, ip):
    """The marker block body for one pin."""
    return "{0}\n{1} {2}\n{3}".format(HOSTS_BEGIN, ip, host, HOSTS_END)


def apply_hosts_pin(hosts_path, host, ip, unset):
    """Replace (or, on unset, remove) the rocqwash-net-diag marker block in
    the hosts file at hosts_path.  Idempotent; content outside the block is
    preserved byte-for-byte.  Raises PermissionError through on EACCES (the
    typed HOSTS-EACCES guidance is the caller's job)."""
    text = ""
    if os.path.isfile(hosts_path):
        with open(hosts_path, "r", encoding="utf-8", errors="replace") as fh:
            text = fh.read()
    pattern = re.compile(
        re.escape(HOSTS_BEGIN) + r"\n.*?" + re.escape(HOSTS_END) + r"\n?",
        re.DOTALL)
    if unset:
        new_text = pattern.sub("", text)
        action = "hosts-unpin"
    else:
        block = hosts_block_text(host, ip) + "\n"
        if pattern.search(text):
            new_text = pattern.sub(block, text)
        else:
            if text and not text.endswith("\n"):
                text += "\n"
            new_text = text + ("\n" if text else "") + block
        action = "hosts-pin"
    if new_text == text and not (unset and pattern.search(text)):
        # nothing changed: still audited, but no write is performed
        return action, False
    parent = os.path.dirname(hosts_path)
    if parent and not os.path.isdir(parent):
        os.makedirs(parent)
    with open(hosts_path, "w", encoding="utf-8", newline="") as fh:
        fh.write(new_text)
    return action, True


def git_pin(config_path, host, ip, unset):
    """Set (or unset) http.<origin>.curloptResolve in the git config at
    config_path (env ROCWASH_GIT_CONFIG) or, when unset, in the real
    --global config.  Returns (outcome, evidence)."""
    key = GIT_KEY_FMT.format(host)
    value = GIT_RESOLVE_FMT.format(host, ip)
    if config_path:
        base = ["git", "config", "--file", config_path]
    else:
        base = ["git", "config", "--global"]
    if unset:
        rc, out, err = _run(base + ["--unset", key], 15)
        if rc == 0:
            return "git-unset", "unset {0}".format(key)
        if rc in (5, 1):  # 5 = key absent (git >= 2.x), tolerate absent
            return "git-unset", "key already absent: {0}".format(key)
        return "git-unset-failed", (err or out).strip()[:160]
    rc, out, err = _run(base + [key, value], 15)
    if rc == 0:
        return "git-set", "{0} = {1}".format(key, value)
    return "git-set-failed", (err or out).strip()[:160]


def flushdns():
    """The DNS cache flush (ipconfig /flushdns); the Windows face.  On a
    non-windows platform the audit records the honest skip."""
    if platform.system() != "Windows":
        return "flushdns-skipped", "non-windows platform"
    rc, out, err = _run(["ipconfig", "/flushdns"], 20)
    if rc == 0:
        return "flushdns", (out or err).strip().splitlines()[-1][:120]
    return "flushdns-failed", (err or out).strip()[:160]


def _valid_ip(text):
    try:
        return str(ipaddress.ip_address(text))
    except ValueError:
        return None


def mode_repin(args):
    """The controlled repair under the verbatim confirm law.  Every action
    is audited; an unauditable repair refuses (exit 1)."""
    target = _valid_ip(args.target_ip or "")
    if target is None:
        sys.stderr.write("USAGE: repin needs --target-ip as an IP literal\n")
        return 2
    if not args.confirm_ip:
        sys.stdout.write(
            "CONFIRM-MISSING: repin is the write face; pass --confirm-ip "
            "equal to --target-ip ({0}) verbatim - the CLI-side twin of the "
            "server elicitation release law (M-U8). No write happened.\n"
            .format(target))
        return 1
    if args.confirm_ip != args.target_ip:
        sys.stdout.write(
            "CONFIRM-MISMATCH: --confirm-ip is not the verbatim --target-ip "
            "value; no write happened.\n")
        return 1
    host = args.host or DEFAULT_HOST
    hosts_path = os.environ.get(HOSTS_PATH_ENV, "") or _default_hosts_path()
    config_path = os.environ.get(GIT_CONFIG_ENV, "") or ""
    actions = []
    try:
        if args.unset_pin:
            action, changed = apply_hosts_pin(hosts_path, host, target, True)
            actions.append({"action": action, "target": hosts_path,
                            "changed": changed})
            audit_append(action, {"hosts_path": hosts_path, "host": host,
                                  "ip": target})
            outcome, evidence = git_pin(config_path, host, target, True)
            actions.append({"action": outcome, "evidence": evidence})
            audit_append(outcome, {"git_key": GIT_KEY_FMT.format(host),
                                   "config_path": config_path or "(global)"})
        else:
            try:
                action, changed = apply_hosts_pin(hosts_path, host, target,
                                                  False)
            except PermissionError:
                sys.stdout.write(
                    "HOSTS-EACCES: the hosts file at {0} is not writable "
                    "by this process; elevate the environment (admin "
                    "shell) or redirect the face with env {1}=1 - "
                    "platform elevation is the caller environment's "
                    "responsibility, this tool never attempts it. No "
                    "further action ran.\n".format(hosts_path,
                                                   HOSTS_PATH_ENV))
                return 1
            actions.append({"action": action, "target": hosts_path,
                            "changed": changed})
            audit_append(action, {"hosts_path": hosts_path, "host": host,
                                  "ip": target})
            outcome, evidence = git_pin(config_path, host, target, False)
            actions.append({"action": outcome, "evidence": evidence})
            audit_append(outcome, {"git_key": GIT_KEY_FMT.format(host),
                                   "config_path": config_path or "(global)"})
            if outcome.endswith("-failed"):
                sys.stdout.write(
                    "GIT-CONFIG-FAILED: {0}\n".format(evidence))
                return 1
            if args.skip_flush:
                actions.append({"action": "flushdns-skipped",
                                "evidence": "--skip-flush"})
                audit_append("flushdns-skipped", {"reason": "--skip-flush"})
            else:
                outcome, evidence = flushdns()
                actions.append({"action": outcome, "evidence": evidence})
                audit_append(outcome, {"evidence": evidence})
    except OSError as exc:
        sys.stdout.write(
            "AUDIT-WRITE-FAILED: the repin audit ledger at {0} is not "
            "writable ({1}); an unaudited repair refuses to run.\n"
            .format(audit_path(), exc))
        return 1
    report = {
        "schema": SCHEMA_REPIN,
        "at": _now(),
        "ok": True,
        "host": host,
        "target_ip": target,
        "hosts_path": hosts_path,
        "audit_log": audit_path(),
        "unset": bool(args.unset_pin),
        "actions": actions,
    }
    print(json.dumps(report, sort_keys=True))
    _maybe_json(args, report)
    return 0


# ---- diagnose / pool / prescribe ----

def mode_diagnose(args):
    """The three-lane diagnosis; probe failures are data, exit 0."""
    host = args.host or DEFAULT_HOST
    pool = _pool()
    git_lane = lane_git(host)
    api_lane = lane_api(host, pool[:DIAG_POOL_WALK])
    browser_lane = lane_browser(host)
    verdict = compose_verdict(git_lane, api_lane, browser_lane)
    report = {
        "schema": SCHEMA_DIAG,
        "at": _now(),
        "host": host,
        "verdict": verdict,
        "verdict_families": list(VERDICT_FAMILIES),
        "lanes": {
            "git": git_lane,
            "api": {k: api_lane[k] for k in ("hot", "cold", "rows")},
            "browser": browser_lane,
        },
        "prescription": build_prescription(verdict),
    }
    print(json.dumps(report, sort_keys=True))
    _maybe_json(args, report)
    return 0


def mode_pool(args):
    """The candidate-table hot/cold report; failures are data, exit 0."""
    host = args.host or DEFAULT_HOST
    pool = _pool()
    if args.pool:
        pool = [item.strip() for item in args.pool.split(",") if item.strip()]
    api_lane = lane_api(host, pool)
    report = {
        "schema": SCHEMA_POOL,
        "at": _now(),
        "host": host,
        "pool_env": NET_POOL_ENV,
        "candidates": api_lane["rows"],
        "hot": api_lane["hot"],
        "cold": api_lane["cold"],
    }
    print(json.dumps(report, sort_keys=True))
    _maybe_json(args, report)
    return 0


def mode_prescribe(args):
    """The offline pure decision tree; zero subprocess, zero network."""
    symptom = args.symptom or ""
    if symptom not in SYMPTOM_FAMILIES:
        sys.stderr.write(
            "USAGE: --symptom must be one of: {0}\n".format(
                ", ".join(SYMPTOM_FAMILIES)))
        return 2
    body = build_prescription(symptom)
    report = {
        "schema": SCHEMA_PRESCRIBPTION,
        "at": _now(),
        "symptom": symptom,
        "self_heal": body["self_heal"],
        "steps": body["steps"],
        "note": body["note"],
    }
    print(json.dumps(report, sort_keys=True))
    _maybe_json(args, report)
    return 0


def _pool():
    """The candidate pool: env ROCWASH_NET_POOL overrides the frozen
    built-in array."""
    override = os.environ.get(NET_POOL_ENV, "")
    if override:
        return [item.strip() for item in override.split(",") if item.strip()]
    return list(DEFAULT_POOL)


def _maybe_json(args, report):
    """Mirror the report to the caller-owned --json path when given; a
    failed mirror is the typed exit 1 (fail-loud, never silent)."""
    if not args.json_out:
        return
    try:
        parent = os.path.dirname(args.json_out)
        if parent and not os.path.isdir(parent):
            os.makedirs(parent)
        with open(args.json_out, "w", encoding="utf-8") as fh:
            fh.write(json.dumps(report, indent=2, sort_keys=True) + "\n")
    except OSError as exc:
        sys.stderr.write("JSON-WRITE-FAILED: {0}\n".format(exc))
        sys.exit(1)


# ---- selftest (six frozen vectors; temp only; zero network) ----

def _read_temp(path):
    """Read one temporary product back (the V5 walk's evidence reader)."""
    with open(path, "r", encoding="utf-8") as fh:
        return fh.read()


def _audit_action(line):
    """The audit line's action token (V5's ledger shape check)."""
    return json.loads(line).get("action")


def selftest():
    """V1..V6: the verdict fixtures, the bridge row parse, the prescription
    tree, the temp-hosts repin walk, and the confirm refusals.  Every write
    rides a TemporaryDirectory; the real hosts file, the real git config,
    and the network are never touched."""
    results = []
    t0 = time.time()

    def check(name, ok, detail=""):
        results.append((ok, name, detail))

    # V1: verdict fixtures - healthy and deep-window.
    ok_lanes = {"transport": "ok", "evidence": "", "hijack_rows": []}
    hot_api = {"hot": ["140.82.112.3"], "cold": [], "rows": []}
    cold_api = {"hot": [], "cold": ["140.82.112.3", "10.0.0.1"], "rows": []}
    dead_lane = {"transport": "dead", "evidence": "timeout",
                 "hijack_rows": []}
    check("V1 healthy fixture",
          compose_verdict(ok_lanes, hot_api, ok_lanes) == "healthy")
    check("V1 deep-window fixture",
          compose_verdict(dead_lane, cold_api, dead_lane) == "deep-window")

    # V2: verdict fixtures - dead-pin and probe-masked (both polarities).
    check("V2 dead-pin fixture",
          compose_verdict(dead_lane, hot_api, dead_lane) == "dead-pin")
    check("V2 probe-masked fixture (browser masked)",
          compose_verdict(ok_lanes, hot_api, dead_lane) == "probe-masked")
    check("V2 probe-masked fixture (git masked)",
          compose_verdict(dead_lane, hot_api, ok_lanes) == "probe-masked")
    check("V2 probe-masked fixture (api cold, mains alive)",
          compose_verdict(ok_lanes, cold_api, ok_lanes) == "probe-masked")

    # V3: the insteadOf row parse and the bridge-hijack priority.
    blob = ('url.file:///D:/mirror/.insteadof https://github.com/\n'
            'url.https://mirror.example/.insteadof https://gitlab.com/\n'
            'not-a-row\n')
    rows = parse_insteadof_rows(blob)
    check("V3 insteadOf rows parsed",
          len(rows) == 2
          and rows[0]["hijack"] is True
          and rows[0]["prefix"] == "https://github.com/"
          and rows[1]["hijack"] is False)
    hijack_lane = dict(ok_lanes, hijack_rows=rows)
    check("V3 bridge-hijacked priority over healthy lanes",
          compose_verdict(hijack_lane, hot_api, ok_lanes)
          == "bridge-hijacked")

    # V4: the prescription decision tree (pure).
    p_repin = build_prescription("dead-pin")
    p_wait = build_prescription("deep-window")
    p_feed = build_prescription("mirror-lag")
    p_bridge = build_prescription("bridge-hijacked")
    p_offnet = build_prescription("waf-offnet")
    p_healthy = build_prescription("healthy")
    check("V4 self-heal family carries net_repin steps",
          p_repin["self_heal"] is True
          and any("repin" in step for step in p_repin["steps"])
          and any("pool" in step for step in p_repin["steps"]))
    check("V4 deep-window waits and never pins blind",
          p_wait["self_heal"] is False
          and any("wait" in step for step in p_wait["steps"]))
    check("V4 mirror-lag points at _feed_mirror_rocqwash.py",
          p_feed["self_heal"] is False
          and any("_feed_mirror_rocqwash.py" in step
                  for step in p_feed["steps"]))
    check("V4 bridge-hijacked points at the insteadOf table",
          p_bridge["self_heal"] is False
          and any("insteadOf" in step for step in p_bridge["steps"]))
    check("V4 waf-offnet leaves the machine",
          p_offnet["self_heal"] is False and p_offnet["steps"])
    check("V4 healthy carries no steps",
          p_healthy["steps"] == [] and p_healthy["self_heal"] is False)
    try:
        build_prescription("no-such-family")
        check("V4 unknown family raises", False, "no exception")
    except ValueError:
        check("V4 unknown family raises", True)

    # V5: the repin walk on temporary paths only (hosts, git config, audit
    # ledger); --skip-flush and the explicit confirm keep the vector zero
    # network and zero real-file.  The walk covers pin, idempotent re-pin,
    # and unset, reading the three products back.
    import contextlib
    import io as _io
    import shutil
    import tempfile

    tmp = tempfile.mkdtemp(prefix="net-diag-selftest-")
    v5_detail = []
    try:
        hosts_tmp = os.path.join(tmp, "hosts")
        with open(hosts_tmp, "w", encoding="utf-8", newline="") as fh:
            fh.write("127.0.0.1 localhost\n")
        git_tmp = os.path.join(tmp, "gitconfig")
        log_tmp = os.path.join(tmp, "audit.jsonl")
        saved = {k: os.environ.get(k) for k in
                 (HOSTS_PATH_ENV, GIT_CONFIG_ENV, NET_LOG_ENV)}
        ip = "203.0.113.7"
        pin_argv = ["--action", "repin", "--target-ip", ip,
                    "--confirm-ip", ip, "--host", DEFAULT_HOST,
                    "--skip-flush"]
        try:
            os.environ[HOSTS_PATH_ENV] = hosts_tmp
            os.environ[GIT_CONFIG_ENV] = git_tmp
            os.environ[NET_LOG_ENV] = log_tmp
            sink = _io.StringIO()
            with contextlib.redirect_stdout(sink):
                rc1 = main(list(pin_argv))
            hosts_after = _read_temp(hosts_tmp)
            rc_get, out_get, _ = _run(
                ["git", "config", "--file", git_tmp, "--get",
                 GIT_KEY_FMT.format(DEFAULT_HOST)], 15)
            audit_lines = _read_temp(log_tmp).strip().splitlines()
            with contextlib.redirect_stdout(sink):
                rc2 = main(list(pin_argv))
            hosts_again = _read_temp(hosts_tmp)
            with contextlib.redirect_stdout(sink):
                rc3 = main(list(pin_argv) + ["--unset-pin"])
            hosts_unset = _read_temp(hosts_tmp)
            rc_get2, _, _ = _run(
                ["git", "config", "--file", git_tmp, "--get",
                 GIT_KEY_FMT.format(DEFAULT_HOST)], 15)
        finally:
            for k, v in saved.items():
                if v is None:
                    os.environ.pop(k, None)
                else:
                    os.environ[k] = v

        def _req(cond, note):
            if not cond:
                v5_detail.append(note)

        _req(rc1 == 0, "pin rc={0!r}".format(rc1))
        _req(HOSTS_BEGIN in hosts_after
             and "{0} {1}".format(ip, DEFAULT_HOST) in hosts_after,
             "pin block missing")
        _req("127.0.0.1 localhost" in hosts_after,
             "original hosts content lost")
        _req(rc_get == 0
             and GIT_RESOLVE_FMT.format(DEFAULT_HOST, ip) in (out_get or ""),
             "git pin write missing")
        _req(len(audit_lines) == 3
             and all(_audit_action(line) in
                     ("hosts-pin", "git-set", "flushdns-skipped")
                     for line in audit_lines),
             "audit lines={0}".format(audit_lines))
        _req(rc2 == 0 and hosts_again.count(HOSTS_BEGIN) == 1,
             "re-pin not idempotent")
        _req(rc3 == 0, "unset rc={0!r}".format(rc3))
        _req(HOSTS_BEGIN not in hosts_unset
             and "127.0.0.1 localhost" in hosts_unset,
             "unset left the block behind")
        _req(rc_get2 != 0, "git key still present after unset")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    results.append((not v5_detail, "V5 temp-hosts repin walk",
                    "; ".join(v5_detail)))

    # V6: the confirm refusals - the CLI-side negative twin of the server
    # elicitation release law.  Both refusals exit before any write.
    v6_detail = []
    sink = _io.StringIO()
    with contextlib.redirect_stdout(sink):
        rc_a = main(["--action", "repin", "--target-ip", "203.0.113.7",
                     "--host", DEFAULT_HOST, "--skip-flush"])
    if rc_a != 1 or "CONFIRM-MISSING" not in sink.getvalue():
        v6_detail.append("missing-confirm face drifted rc={0!r}".format(rc_a))
    sink = _io.StringIO()
    with contextlib.redirect_stdout(sink):
        rc_b = main(["--action", "repin", "--target-ip", "203.0.113.7",
                     "--confirm-ip", "203.0.113.8", "--host", DEFAULT_HOST,
                     "--skip-flush"])
    if rc_b != 1 or "CONFIRM-MISMATCH" not in sink.getvalue():
        v6_detail.append("mismatch face drifted rc={0!r}".format(rc_b))
    sink_err = _io.StringIO()
    with contextlib.redirect_stdout(_io.StringIO()), \
            contextlib.redirect_stderr(sink_err):
        rc_c = main(["--action", "repin", "--target-ip", "not-an-ip",
                     "--confirm-ip", "not-an-ip"])
    if rc_c != 2:
        v6_detail.append("bad literal should be usage rc 2, got {0!r}"
                         .format(rc_c))
    results.append((not v6_detail,
                    "V6 confirm refusals (the elicitation negative twin)",
                    "; ".join(v6_detail)))

    elapsed = time.time() - t0
    fails = 0
    for ok, name, detail in results:
        print("[{0}] {1}{2}".format("PASS" if ok else "FAIL", name,
                                    (": " + detail) if detail else ""))
        if not ok:
            fails += 1
    print("NET-DIAG-SELFTEST {0} ({1} vectors, {2} FAIL, {3:.3f}s)".format(
        "PASS" if fails == 0 else "FAIL", len(results), fails, elapsed))
    return 0 if fails == 0 else 1


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="network self-diagnosis with controlled repair")
    parser.add_argument("--action", dest="action",
                        choices=["diagnose", "prescribe", "pool", "repin"],
                        help="the mode: diagnose (three lanes, one typed "
                             "verdict family), prescribe (offline decision "
                             "tree), pool (candidate hot/cold), repin (the "
                             "controlled repair)")
    parser.add_argument("--symptom", dest="symptom", default=None,
                        help="prescribe input: a verdict family or "
                             "mirror-lag / waf-offnet")
    parser.add_argument("--host", dest="host", default=None,
                        help="target host (default github.com)")
    parser.add_argument("--target-ip", dest="target_ip", default=None,
                        help="repin: the IP literal to pin (the elicitation "
                             "identifierParam twin)")
    parser.add_argument("--confirm-ip", dest="confirm_ip", default=None,
                        help="repin: must equal --target-ip verbatim (the "
                             "CLI-side twin of the server release law)")
    parser.add_argument("--pool", dest="pool", default=None,
                        help="pool mode: comma separated candidate IPs "
                             "(env ROCWASH_NET_POOL is the default source)")
    parser.add_argument("--unset-pin", dest="unset_pin", action="store_true",
                        help="repin: remove the marker block and unset the "
                             "git key instead of pinning")
    parser.add_argument("--skip-flush", dest="skip_flush",
                        action="store_true",
                        help="repin: skip the ipconfig /flushdns leg "
                             "(audited)")
    parser.add_argument("--json", dest="json_out", default=None,
                        help="mirror the report JSON to this caller-owned "
                             "path")
    parser.add_argument("--selftest", dest="selftest",
                        action="store_true",
                        help="run the six frozen vectors on temporary "
                             "paths (zero network, zero real files)")
    args = parser.parse_args(argv)
    if args.selftest:
        return selftest()
    if args.action is None:
        parser.error("--action is required (diagnose|prescribe|pool|repin)"
                     " unless --selftest")
    if args.action == "diagnose":
        return mode_diagnose(args)
    if args.action == "prescribe":
        return mode_prescribe(args)
    if args.action == "pool":
        return mode_pool(args)
    return mode_repin(args)


if __name__ == "__main__":
    sys.exit(main())
