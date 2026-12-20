#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""net_diag.py - network self-diagnosis with controlled repair (rocqwash tools/).

Purpose.  One face, four modes.  diagnose runs three independent probe lanes
  against one host and answers one typed verdict family from the
  rocqwash-net-ops discriminant table: healthy / dead-pin / bridge-hijacked /
  probe-masked / deep-window.  Since 20261130 diagnose runs under one
  in-plane wall-clock budget - env ROCWASH_NET_DIAG_BUDGET (default 20s) -
  split into lane sub-budgets (git 6s, api 2s per candidate over at most
  the first four candidates, browser 6s; every subprocess timeout is
  clamped to the remaining budget, so the lanes can never outrun it).
  Budget exhaustion is not an error: the verdict is answered from the
  evidence already collected, evidence-insufficient runs fall to the
  deep-window family, and the report carries "degraded": true plus
  degraded_reasons naming what was cut (a file:// bridge row found in the
  offline config read stays decisive - the budget cannot degrade that
  face).  The must-answer law: every diagnose path writes exactly one
  typed response line - a budget-degraded verdict, or on an internal
  lane/assembly failure a degraded verdict carrying the exception summary
  (rc 1, fail-loud) - never silence, never a bare traceback.  The git lane
  reads the real global insteadOf table first (a file:// mirror rewrite is
  the bridge-hijack signature) and then runs git ls-remote with
  GIT_CONFIG_GLOBAL/GIT_CONFIG_SYSTEM scrubbed from the child environment
  (the direct face).  The api lane walks the candidate IP pool with curl
  --resolve.  The browser lane rides PowerShell Invoke-WebRequest, whose
  .NET stack reads the real hosts file - so a disagreement between the
  lanes is itself evidence (probe-masked).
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
Evidence.  --selftest nine frozen vector groups V1-V9 (verdict fixtures,
  bridge row parse, prescription tree, temp-hosts repin walk, the confirm
  refusals; V7 the budget-degraded shapes - the budget tracker clamp law
  and one end-to-end zero-budget diagnose answered as the typed
  deep-window degraded verdict; V8 the must-answer law - an injected lane
  crash and an injected assembly crash both still answer one typed
  degraded-verdict line; V9 the bounded timeout reap - a hanging child is
  killed tree-wide and answered near its slice); the real hosts file is
  never touched by a test and no vector ever reaches the wire.
Exit-codes.  0 = the mode completed (a probe failure is data, never an
  error; a budget-degraded diagnose completed - degraded:true is report
  data); 1 = mode-level fail-loud (a refused repin, an unwritable audit
  ledger, a diagnose internal failure answered as the degraded-verdict
  line, a red selftest vector); 2 = usage error.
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
#   report data, never rc.  Since 20261130 the diagnosis report also
#   carries "budget" {budget_s, elapsed_s, source}, "degraded" (bool) and
#   "degraded_reasons" (the cut faces: lane-*-unanswered, api-walk-partial,
#   budget-exhausted, internal-error:*); the lane dicts carry
#   "budget_skipped": true when the budget cut the lane before its probe
#   spawned, and the api lane carries "unprobed" rows for the candidates
#   the budget never reached (an unprobed candidate is never counted cold).
#
# Diagnose budget law (20261130, the red-case cure for run 46305261745 /
#   job 141479036006, where an unbudgeted diagnose starved its MCP caller):
#   one in-plane wall-clock budget, env ROCWASH_NET_DIAG_BUDGET (seconds,
#   default 20), split into lane sub-budgets git 6s / api 2s per candidate
#   over at most the first four / browser 6s; every subprocess timeout is
#   min(lane cap, remaining budget) and a slice below the 0.5s spawn floor
#   skips the probe entirely (a probe that cannot live half a second is
#   spawn noise, not measurement).  Budget exhaustion or an internal lane
#   failure degrades the verdict: evidence-insufficient runs answer the
#   deep-window family (the safe wait-and-retry face, never a blind repair
#   on partial lanes) with "degraded": true, except that a file:// bridge
#   row found by the offline config read stays decisive (bridge-hijacked).
#   Every diagnose path answers exactly one typed JSON line.
#
# Defaults: host github.com; the built-in candidate pool is the frozen
#   GitHub front-end array (env ROCWASH_NET_POOL overrides, comma
#   separated); the diagnose api lane walks the first four candidates
#   inside the budget's api sub-budget (pool mode walks all, standing
#   timeouts).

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
DIAG_BUDGET_ENV = "ROCWASH_NET_DIAG_BUDGET"

LANE_TIMEOUT_GIT = 30
LANE_TIMEOUT_PS = 25
CURL_MAX_TIME = "12"
CURL_CONNECT_TIMEOUT = "8"

# Diagnose budget law constants (20261130): one wall-clock budget for the
# whole diagnose face, split into the lane sub-budgets below.  Every
# subprocess timeout is clamped to min(lane cap, remaining budget); a
# slice below DIAG_MIN_SLICE_S skips the probe (spawn noise, not
# measurement) so a near-zero budget is honestly zero-wire.
DIAG_BUDGET_DEFAULT_S = 20.0
DIAG_LANE_SUB_GIT_S = 6.0
DIAG_LANE_SUB_API_CANDIDATE_S = 2.0
DIAG_LANE_SUB_BROWSER_S = 6.0
DIAG_MIN_SLICE_S = 0.5
# U2-23 budget knobs (PRM-FBUP2-20261221, ZB58:12): the lane caps are
# env-tunable so a 6s git-lane cap can no longer report unavailable over a
# round that passes at 16.2s inside the 20s total - raise the lane cap to
# the total (or lower it to shrink a lane) per invocation.  Env-only, no
# new flag; invalid values follow the total-budget convention (loud
# stderr note + default: the must-answer law outranks a bad knob).
DIAG_LANE_GIT_ENV = "ROCWASH_NET_DIAG_LANE_GIT_S"
DIAG_LANE_API_ENV = "ROCWASH_NET_DIAG_LANE_API_S"
DIAG_LANE_BROWSER_ENV = "ROCWASH_NET_DIAG_LANE_BROWSER_S"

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

def _kill_tree(proc):
    """Kill one timed-out child and its process tree, then release the
    pipe handles with a bounded reap (20261130).  On Windows
    subprocess.run's internal timeout path kills only the direct child and
    then re-drains the pipes, which blocks until a grandchild
    (git-remote-https riding the killed git.exe) exits - the walk then
    outruns the diagnose budget by tens of seconds, the exact starvation
    this budget law exists to cure.  The tree kill is the mcp_server
    _tasks_kill_tree law: taskkill /T /F best effort, kill fallback,
    bounded wait, never raise."""
    if platform.system() == "Windows":
        try:
            subprocess.run(
                ["taskkill", "/PID", str(proc.pid), "/T", "/F"],
                stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL, timeout=10, check=False)
        except (OSError, subprocess.TimeoutExpired):
            pass
    try:
        proc.kill()
    except OSError:
        pass
    for handle in (proc.stdout, proc.stderr, proc.stdin):
        try:
            if handle is not None:
                handle.close()
        except OSError:
            pass
    try:
        proc.wait(timeout=5)
    except (OSError, subprocess.TimeoutExpired):
        pass


def _run(argv, timeout_s, extra_env_remove=()):
    """One hard-timeout subprocess; returns (rc, stdout, stderr) or
    (None, "", reason) on spawn/timeout failure.  Never raises.  Since
    20261130 the call rides manual Popen control: the timeout kill takes
    the whole child tree (see _kill_tree), so a hanging probe is bounded
    by its slice even when a killed git leaves a grandchild holding the
    pipes."""
    env = dict(os.environ)
    for key in extra_env_remove:
        env.pop(key, None)
    try:
        proc = subprocess.Popen(
            argv, env=env, stdin=subprocess.DEVNULL,
            stdout=subprocess.PIPE, stderr=subprocess.PIPE,
        )
    except FileNotFoundError:
        return None, "", "binary not found: {0}".format(argv[0])
    except PermissionError as exc:
        return None, "", "spawn refused: {0}".format(exc)
    try:
        out, err = proc.communicate(timeout=timeout_s)
        return (proc.returncode,
                (out or b"").decode("utf-8", errors="replace"),
                (err or b"").decode("utf-8", errors="replace"))
    except subprocess.TimeoutExpired:
        _kill_tree(proc)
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


class _DiagBudget(object):
    """The diagnose wall-clock budget tracker (monotonic clock; 20261130).

    One total budget for the whole diagnose face.  A lane asks for its
    subprocess timeout through slice(): the answer is min(lane cap,
    remaining budget), so the lanes can never outrun the total no matter
    how slow each spawn is.  A slice at or below zero - or below the
    DIAG_MIN_SLICE_S spawn floor - means the probe is skipped entirely
    (budget_skipped evidence), never half-spawned."""

    def __init__(self, total_s):
        self.total = max(float(total_s), 0.0)
        self.t0 = time.monotonic()

    def remaining(self):
        """Seconds of budget left (never negative in the slice math)."""
        return self.total - (time.monotonic() - self.t0)

    def slice(self, cap_s):
        """One subprocess timeout: min(lane cap, remaining); 0.0 once the
        budget is gone."""
        return max(min(float(cap_s), self.remaining()), 0.0)

    def below_floor(self, cap_s):
        """True when this slice would not fund a real probe (at or below
        the DIAG_MIN_SLICE_S spawn floor)."""
        return self.slice(cap_s) < DIAG_MIN_SLICE_S

    def exhausted(self):
        return self.remaining() <= 0.0

    def elapsed(self):
        return time.monotonic() - self.t0


def _diag_budget():
    """The diagnose wall-clock budget: env ROCWASH_NET_DIAG_BUDGET first
    (seconds; zero or negative is legal - every lane is cut and the
    verdict degrades), else the 20s default.  An unparsable value is loud
    stderr data and the default face: the budget must never silence the
    verdict (the must-answer law).  Returns (budget_s, source)."""
    raw = os.environ.get(DIAG_BUDGET_ENV, "")
    if not raw:
        return DIAG_BUDGET_DEFAULT_S, "default"
    try:
        value = float(raw)
    except ValueError:
        sys.stderr.write(
            "NET-DIAG-BUDGET-INVALID: {0}={1!r} is not a number; using the "
            "default {2}s\n".format(DIAG_BUDGET_ENV, raw,
                                    DIAG_BUDGET_DEFAULT_S))
        return DIAG_BUDGET_DEFAULT_S, "default (invalid env fallback)"
    return max(value, 0.0), "env:{0}".format(DIAG_BUDGET_ENV)


def _diag_lane_budget(env_key, default_s):
    """One lane sub-budget knob (U2-23): env value wins as a non-negative
    float; an invalid value is the loud stderr note plus the standing
    default (the same convention as the total budget, never a refusal -
    the diagnose must-answer law).  Returns (cap_s, source)."""
    raw = os.environ.get(env_key, "")
    if not raw:
        return float(default_s), "default"
    try:
        value = float(raw)
    except ValueError:
        sys.stderr.write(
            "NET-DIAG-LANE-BUDGET-INVALID: {0}={1!r} is not a number; using "
            "the default {2}s\n".format(env_key, raw, default_s))
        return float(default_s), "default (invalid env fallback)"
    return max(value, 0.0), "env:{0}".format(env_key)


def _pool_state(api_lane):
    """The measured candidate-pool state, coupled into the diagnose and
    prescribe output (U2-23).  Pure over one api-lane result: hot/cold
    counts, the unprobed remainder, and the one-word state - "hot" when
    any candidate measured hot, "cold" when candidates measured and none
    is hot, "unmeasured" when the budget never funded a probe (an
    unprobed candidate is never counted cold)."""
    hot = len(api_lane.get("hot") or [])
    cold = len(api_lane.get("cold") or [])
    unprobed = len(api_lane.get("unprobed") or [])
    if hot:
        state = "hot"
    elif cold:
        state = "cold"
    else:
        state = "unmeasured"
    return {"state": state, "hot": hot, "cold": cold, "unprobed": unprobed}


def _lane_answered(lane):
    """True when the lane produced a real measurement: not budget-skipped
    (the probe never spawned) and not internal-error (the runner raised).
    A standing environment face (binary missing, non-windows browser lane)
    counts as answered - the probe ran and measured the environment."""
    if not isinstance(lane, dict):
        return False
    return not lane.get("budget_skipped") and not lane.get("internal_error")


def lane_git(host, budget=None, cap_s=DIAG_LANE_SUB_GIT_S):
    """The git lane: the real insteadOf bridge check first (read-only,
    against the real global config; a local file read, standing timeout),
    then the direct ls-remote with GIT_CONFIG_GLOBAL/GIT_CONFIG_SYSTEM
    scrubbed from the child env.  Under a diagnose budget the ls-remote
    timeout is clamped to min(git sub-budget, remaining budget); below the
    spawn floor the probe is budget-skipped (never half-spawned)."""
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
    lane = {
        "bridge_hijack": any(row["hijack"] for row in hijack_rows),
        "hijack_rows": hijack_rows,
        "url": url,
    }
    if budget is not None and budget.below_floor(cap_s):
        lane["transport"] = "unavailable"
        lane["evidence"] = (
            "budget slice {0:.3f}s below the {1}s spawn floor; git "
            "ls-remote not probed".format(
                budget.slice(cap_s), DIAG_MIN_SLICE_S))
        lane["budget_skipped"] = True
        return lane
    timeout_s = LANE_TIMEOUT_GIT if budget is None \
        else budget.slice(cap_s)
    rc2, out2, err2 = _run(
        ["git", "ls-remote", url, "HEAD"], timeout_s,
        extra_env_remove=("GIT_CONFIG_GLOBAL", "GIT_CONFIG_SYSTEM"))
    if rc2 == 0:
        transport, evidence = "ok", "ls-remote answered {0} line(s)".format(
            len(out2.strip().splitlines()))
    elif rc2 is None:
        transport, evidence = "unavailable", err2
    else:
        transport, evidence = _classify_git_stderr(err2 or out2)
    lane["transport"] = transport
    lane["evidence"] = evidence
    return lane


def _curl_resolve(host, ip, timeout_s=20.0):
    """One curl --resolve attempt (HEAD: headers only, no body download);
    returns (hot, http_code, evidence).  The subprocess timeout is
    timeout_s; curl's own --max-time/--connect-timeout are clamped to it
    (standing face: 20s subprocess, 12s max-time, 8s connect-timeout -
    %g keeps the integral standing values byte-identical)."""
    max_time = min(float(CURL_MAX_TIME), timeout_s)
    connect_timeout = min(float(CURL_CONNECT_TIMEOUT), timeout_s)
    argv = [
        "curl", "-sS", "-I", "--max-time", "%g" % max_time,
        "--connect-timeout", "%g" % connect_timeout,
        "-w", "%{http_code}", "--resolve", "{0}:443:{1}".format(host, ip),
        "https://{0}".format(host),
    ]
    rc, out, err = _run(argv, timeout_s)
    code = (out or "").strip().splitlines()[-1].strip() \
        if (out or "").strip() else ""
    if rc == 0 and code.isdigit() and int(code) > 0:
        return True, int(code), ""
    return False, None, (err.strip().splitlines() or [""])[-1][:160]


def lane_api(host, pool, budget=None, cap_s=DIAG_LANE_SUB_API_CANDIDATE_S):
    """The api lane: walk the candidate pool with curl --resolve; the
    diagnose budget walks the first DIAG_POOL_WALK candidates with each
    curl timeout clamped to min(api per-candidate sub-budget, remaining
    budget) and stops when the budget is gone - candidates the budget
    never reached are reported in "unprobed" and are never counted cold;
    pool mode (budget None) walks all with the standing timeouts."""
    hot, cold, rows, unprobed = [], [], [], []
    for ip in pool:
        probe_ip, probe_host = (ip.split("=", 1) + [host])[:2] \
            if "=" in ip else (ip, host)
        if budget is not None:
            if budget.below_floor(cap_s):
                unprobed.append({
                    "ip": probe_ip, "host": probe_host,
                    "evidence": "budget slice {0:.3f}s below the {1}s spawn "
                                "floor; candidate not probed".format(
                                    budget.slice(
                                        cap_s),
                                    DIAG_MIN_SLICE_S),
                })
                continue
            got, code, evidence = _curl_resolve(
                probe_host, probe_ip,
                timeout_s=budget.slice(cap_s))
        else:
            got, code, evidence = _curl_resolve(probe_host, probe_ip)
        if got:
            hot.append(probe_ip)
        else:
            cold.append(probe_ip)
        rows.append({"ip": probe_ip, "host": probe_host, "http_code": code,
                     "hot": got, "evidence": evidence})
    lane = {"hot": hot, "cold": cold, "rows": rows}
    if budget is not None:
        lane["unprobed"] = unprobed
        if not rows:
            # the budget cut the lane before any candidate was measured
            lane["budget_skipped"] = True
            lane["evidence"] = ("diagnose budget exhausted before the api "
                                "lane; {0} candidate(s) not probed"
                                .format(len(unprobed)))
    return lane


def lane_browser(host, budget=None, cap_s=DIAG_LANE_SUB_BROWSER_S):
    """The browser lane: PowerShell Invoke-WebRequest (HEAD); the .NET
    stack reads the real hosts file, so this lane disagrees with the
    cleared-env git lane exactly when a local pin intercepts.  Under a
    diagnose budget the subprocess timeout is clamped to min(browser
    sub-budget, remaining budget); below the spawn floor the lane is
    budget-skipped."""
    if platform.system() != "Windows":
        return {"transport": "unavailable",
                "evidence": "powershell lane is the Windows face; "
                            "non-windows platform",
                "status": None}
    if budget is not None and budget.below_floor(cap_s):
        return {
            "transport": "unavailable",
            "budget_skipped": True,
            "status": None,
            "evidence": "budget slice {0:.3f}s below the {1}s spawn floor; "
                        "browser lane not probed".format(
                            budget.slice(cap_s),
                            DIAG_MIN_SLICE_S),
        }
    script = (
        "try {{ $r = Invoke-WebRequest -Uri 'https://{0}' -UseBasicParsing "
        "-Method Head -TimeoutSec 15; Write-Output $r.StatusCode }} catch {{ "
        "Write-Output ('ERR ' + $_.Exception.Message); exit 1 }}".format(host)
    )
    timeout_s = LANE_TIMEOUT_PS if budget is None \
        else budget.slice(cap_s)
    rc, out, err = _run(
        ["powershell", "-NoProfile", "-NonInteractive", "-Command", script],
        timeout_s)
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
    """The three-lane diagnosis under the wall-clock budget; probe failures
    are data, exit 0 - and the must-answer law (20261130): every path
    answers exactly one typed JSON response line, never silence, never a
    bare traceback.  A budget-degraded run completes (rc 0, degraded
    report data); an internal lane or assembly failure still answers the
    degraded-verdict line and fails loud (rc 1) with the exception summary
    in degraded_reasons."""
    try:
        return _mode_diagnose_body(args)
    except Exception as exc:  # the must-answer law: a crash face is typed
        try:
            host = args.host or DEFAULT_HOST
        except Exception:
            host = DEFAULT_HOST
        fallback = {
            "schema": SCHEMA_DIAG,
            "at": _now(),
            "host": host,
            "verdict": "deep-window",
            "verdict_families": list(VERDICT_FAMILIES),
            "degraded": True,
            "degraded_reasons": ["internal-error: {0!r}".format(exc)],
            "budget": {"budget_s": None, "elapsed_s": None,
                       "source": "unmeasured (internal failure)"},
            "lanes": {},
            "prescription": build_prescription("deep-window"),
        }
        print(json.dumps(fallback, sort_keys=True))
        _maybe_json(args, fallback)
        return 1


def _mode_diagnose_body(args):
    """The budgeted diagnose walk: git -> api -> browser, every subprocess
    timeout clamped to min(lane sub-budget, remaining budget), the verdict
    answered from the collected evidence (evidence-insufficient runs take
    the deep-window family with degraded:true; a file:// bridge row from
    the offline config read stays decisive), and rc 1 only for internal
    failures."""
    host = args.host or DEFAULT_HOST
    pool = _pool()
    budget_s, budget_source = _diag_budget()
    budget = _DiagBudget(budget_s)
    # U2-23 knobs: the lane caps resolve per invocation; the resolution is
    # recorded in the budget block (source per lane).
    git_cap, git_src = _diag_lane_budget(DIAG_LANE_GIT_ENV,
                                         DIAG_LANE_SUB_GIT_S)
    api_cap, api_src = _diag_lane_budget(DIAG_LANE_API_ENV,
                                         DIAG_LANE_SUB_API_CANDIDATE_S)
    browser_cap, browser_src = _diag_lane_budget(DIAG_LANE_BROWSER_ENV,
                                                 DIAG_LANE_SUB_BROWSER_S)
    lanes = {}
    internal_errors = []
    for name, runner in (
        ("git", lambda: lane_git(host, budget, cap_s=git_cap)),
        ("api", lambda: lane_api(host, pool[:DIAG_POOL_WALK], budget,
                                 cap_s=api_cap)),
        ("browser", lambda: lane_browser(host, budget, cap_s=browser_cap)),
    ):
        try:
            lanes[name] = runner()
        except Exception as exc:  # must-answer: a lane crash is evidence
            internal_errors.append("{0}: {1!r}".format(name, exc))
            lanes[name] = {
                "transport": "unavailable",
                "internal_error": True,
                "evidence": "internal error: {0!r}".format(exc),
            }
    git_lane = lanes["git"]
    api_lane = lanes["api"]
    browser_lane = lanes["browser"]

    reasons = []
    if not _lane_answered(git_lane):
        reasons.append("lane-git-unanswered")
    if not _lane_answered(api_lane):
        reasons.append("lane-api-unanswered")
    planned = min(len(pool), DIAG_POOL_WALK)
    probed = len(api_lane.get("rows") or [])
    if 0 < probed < planned:
        reasons.append("api-walk-partial:{0}of{1}".format(probed, planned))
    if not _lane_answered(browser_lane):
        reasons.append("lane-browser-unanswered")
    for item in internal_errors:
        reasons.append("internal-error:{0}".format(item))
    degraded = bool(reasons)
    if degraded and budget.exhausted():
        reasons.append("budget-exhausted")

    hijack_decisive = any(row.get("hijack")
                          for row in git_lane.get("hijack_rows") or [])
    if degraded and not hijack_decisive:
        verdict = "deep-window"
    else:
        verdict = compose_verdict(git_lane, api_lane, browser_lane)

    api_report = {k: api_lane[k] for k in ("hot", "cold", "rows")}
    for key in ("unprobed", "budget_skipped", "evidence"):
        if key in api_lane:
            api_report[key] = api_lane[key]
    # U2-23 pool-state coupling: the measured candidate-pool state rides
    # every diagnose answer, and a degraded verdict contradicted by a hot
    # pool names the contradiction loudly (the budget is the suspect, not
    # the window).
    pool_state = _pool_state(api_report)
    if degraded and pool_state["state"] == "hot":
        reasons.append(
            "pool-state-contradiction: {0} hot candidate(s) measured while "
            "the verdict degraded - suspect the lane budget, not the window "
            "(raise {1} or {2})".format(pool_state["hot"],
                                        DIAG_LANE_GIT_ENV, DIAG_BUDGET_ENV))
    lane_sources = {"git": git_src, "api": api_src, "browser": browser_src}
    report = {
        "schema": SCHEMA_DIAG,
        "at": _now(),
        "host": host,
        "verdict": verdict,
        "verdict_families": list(VERDICT_FAMILIES),
        "degraded": degraded,
        "degraded_reasons": reasons,
        "pool_state": pool_state,
        "budget": {
            "budget_s": budget_s,
            "elapsed_s": round(budget.elapsed(), 3),
            "source": budget_source,
            "lane_s": {
                "git": git_cap,
                "api": api_cap,
                "browser": browser_cap,
                "source": lane_sources,
            },
        },
        "lanes": {
            "git": git_lane,
            "api": api_report,
            "browser": browser_lane,
        },
        "prescription": build_prescription(verdict),
    }
    print(json.dumps(report, sort_keys=True))
    _maybe_json(args, report)
    return 1 if internal_errors else 0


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
    """The offline pure decision tree; zero subprocess, zero network.
    U2-23 pool-state coupling: an optional --pool-state hot|cold (the
    caller's measured candidate-pool state, e.g. copied from a diagnose
    answer's pool_state block) adjusts the deep-window prescription - a
    hot pool contradicts the closed-window reading, so the prescription
    says to re-measure with a wider lane budget before waiting."""
    symptom = args.symptom or ""
    if symptom not in SYMPTOM_FAMILIES:
        sys.stderr.write(
            "USAGE: --symptom must be one of: {0}\n".format(
                ", ".join(SYMPTOM_FAMILIES)))
        return 2
    pool_state = getattr(args, "pool_state", None)
    if pool_state is not None and pool_state not in ("hot", "cold"):
        sys.stderr.write(
            "USAGE: --pool-state must be hot or cold (the measured "
            "candidate-pool state)\n")
        return 2
    body = build_prescription(symptom)
    steps = list(body["steps"])
    note = body["note"]
    if symptom == "deep-window" and pool_state == "hot":
        steps.append(
            "pool-state contradiction: a hot candidate was measured - "
            "re-run diagnose with a wider lane budget ({0}) before "
            "waiting; the window reading may be budget-shaped".format(
                DIAG_LANE_GIT_ENV))
        note = ("closed-window reading contradicted by a hot candidate: "
                "re-measure before waiting")
    report = {
        "schema": SCHEMA_PRESCRIBPTION,
        "at": _now(),
        "symptom": symptom,
        "pool_state": pool_state,
        "self_heal": body["self_heal"],
        "steps": steps,
        "note": note,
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
    """V1..V9: the verdict fixtures, the bridge row parse, the prescription
    tree, the temp-hosts repin walk, the confirm refusals, the
    budget-degraded shapes, and the must-answer law.  Every write rides a
    TemporaryDirectory; the real hosts file, the real git config, and the
    network are never touched (V7/V8 pin the budget at 0.001s so every
    lane slice lands below the spawn floor - honestly zero-wire)."""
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

    # V7: the budget-degraded shapes (20261130).  V7a pins the tracker
    # clamp law pure (slice = min(lane cap, remaining), zero budget is
    # honestly zero, the 0.5s spawn floor decides skip vs probe).  V7b
    # answers one end-to-end zero-budget diagnose: the global config faces
    # are pinned at temporary empty files (no real insteadOf row can leak
    # machine state into the frozen shape), ROCWASH_NET_DIAG_BUDGET=0.001
    # puts every lane slice below the spawn floor, nothing reaches the
    # wire, and the must-answer law still emits exactly one typed
    # degraded deep-window verdict (rc 0 - the mode completed).
    v7_detail = []
    budget_v7 = _DiagBudget(2.5)
    if budget_v7.slice(6.0) > 2.5 or budget_v7.slice(1.0) != 1.0:
        v7_detail.append("slice clamp law drifted")
    if _DiagBudget(0.0).slice(DIAG_LANE_SUB_GIT_S) != 0.0 \
            or not _DiagBudget(0.0).exhausted():
        v7_detail.append("zero budget is not honestly zero")
    if not _DiagBudget(0.4).below_floor(DIAG_LANE_SUB_BROWSER_S) \
            or _DiagBudget(DIAG_BUDGET_DEFAULT_S).below_floor(
                DIAG_LANE_SUB_BROWSER_S):
        v7_detail.append("spawn-floor law drifted")
    tmp7 = tempfile.mkdtemp(prefix="net-diag-selftest-v7-")
    try:
        empty_global = os.path.join(tmp7, "empty-global.cfg")
        empty_system = os.path.join(tmp7, "empty-system.cfg")
        for path in (empty_global, empty_system):
            with open(path, "w", encoding="utf-8") as fh:
                fh.write("")
        saved7 = {k: os.environ.get(k) for k in
                  (DIAG_BUDGET_ENV, "GIT_CONFIG_GLOBAL", "GIT_CONFIG_SYSTEM")}
        try:
            os.environ[DIAG_BUDGET_ENV] = "0.001"
            os.environ["GIT_CONFIG_GLOBAL"] = empty_global
            os.environ["GIT_CONFIG_SYSTEM"] = empty_system
            sink = _io.StringIO()
            with contextlib.redirect_stdout(sink):
                rc7 = main(["--action", "diagnose", "--host", DEFAULT_HOST])
            v7_text = sink.getvalue()
        finally:
            for k, v in saved7.items():
                if v is None:
                    os.environ.pop(k, None)
                else:
                    os.environ[k] = v
        v7_lines = [ln for ln in v7_text.strip().splitlines() if ln.strip()]
        v7_body = None
        if rc7 != 0 or len(v7_lines) != 1:
            v7_detail.append("zero-budget diagnose rc={0!r} lines={1!r}"
                             .format(rc7, len(v7_lines)))
        else:
            try:
                v7_body = json.loads(v7_lines[0])
            except ValueError as exc:
                v7_detail.append("degraded verdict not one JSON object: "
                                 "{0}".format(exc))
        if v7_body is not None:
            if v7_body.get("schema") != SCHEMA_DIAG \
                    or v7_body.get("verdict") != "deep-window" \
                    or v7_body.get("degraded") is not True \
                    or not v7_body.get("degraded_reasons"):
                v7_detail.append("degraded shape drifted: {0}".format(
                    json.dumps(v7_body)[:240]))
            b7 = v7_body.get("budget") or {}
            if b7.get("budget_s") != 0.001:
                v7_detail.append("budget echo drifted: {0!r}".format(b7))
            api7 = (v7_body.get("lanes") or {}).get("api") or {}
            if api7.get("rows") or not api7.get("unprobed") \
                    or not api7.get("budget_skipped"):
                v7_detail.append("api lane should be zero-probed with "
                                 "unprobed rows: {0}".format(
                                     json.dumps(api7)[:240]))
    finally:
        shutil.rmtree(tmp7, ignore_errors=True)
    results.append((not v7_detail, "V7 budget-degraded shapes",
                    "; ".join(v7_detail)))

    # V8: the must-answer law (20261130).  An injected lane-runner crash
    # and an injected assembly crash both still answer exactly one typed
    # degraded-verdict line (rc 1, fail-loud, the exception summary in
    # internal_errors) - the pre-fix face was a bare traceback.  20261130
    # vector hardening: the three lanes are stubbed to the V1 healthy
    # fixture (answered, zero spawn) so the walk deterministically reaches
    # compose_verdict on every platform - the original 0.001s-budget form
    # raced the deep-window early exit (all lanes budget-skipped never
    # reach compose; hosted Linux rc=0 vs Windows rc=1 float/floor
    # divergence, hosted red run 46318281289).
    v8_detail = []
    saved_env8 = os.environ.get(DIAG_BUDGET_ENV)
    saved_lane_git = globals()["lane_git"]
    saved_lane_api = globals()["lane_api"]
    saved_lane_browser = globals()["lane_browser"]
    saved_compose = globals()["compose_verdict"]

    def _v8_stub_git(host, budget=None, cap_s=None):
        return {"transport": "ok", "evidence": "", "hijack_rows": []}

    def _v8_stub_api(host, pool, budget=None, cap_s=None):
        return {"hot": ["140.82.112.3"], "cold": [], "rows": []}

    def _v8_stub_browser(host, budget=None, cap_s=None):
        return {"transport": "ok", "evidence": "", "hijack_rows": []}

    def _v8_boom_lane(host, budget=None, cap_s=None):
        raise RuntimeError("v8 injected lane failure")

    def _v8_boom_compose(git_lane, api_lane, browser_lane):
        raise RuntimeError("v8 injected assembly failure")

    try:
        os.environ[DIAG_BUDGET_ENV] = "0.001"
        globals()["lane_git"] = _v8_boom_lane
        sink = _io.StringIO()
        with contextlib.redirect_stdout(sink):
            rc8a = main(["--action", "diagnose", "--host", DEFAULT_HOST])
        lines8a = [ln for ln in sink.getvalue().strip().splitlines()
                   if ln.strip()]
        body8a = None
        if rc8a != 1 or len(lines8a) != 1:
            v8_detail.append("lane-crash face rc={0!r} lines={1!r}"
                             .format(rc8a, len(lines8a)))
        else:
            try:
                body8a = json.loads(lines8a[0])
            except ValueError:
                v8_detail.append("lane-crash face not one JSON object")
        if body8a is not None:
            if body8a.get("verdict") != "deep-window" \
                    or body8a.get("degraded") is not True \
                    or "v8 injected lane failure" \
                    not in json.dumps(body8a):
                v8_detail.append("lane-crash degraded shape drifted: {0}"
                                 .format(json.dumps(body8a)[:240]))
        globals()["lane_git"] = _v8_stub_git
        globals()["compose_verdict"] = _v8_boom_compose
        globals()["lane_api"] = _v8_stub_api
        globals()["lane_browser"] = _v8_stub_browser
        sink = _io.StringIO()
        with contextlib.redirect_stdout(sink):
            rc8b = main(["--action", "diagnose", "--host", DEFAULT_HOST])
        lines8b = [ln for ln in sink.getvalue().strip().splitlines()
                   if ln.strip()]
        body8b = None
        if rc8b != 1 or len(lines8b) != 1:
            v8_detail.append("assembly-crash face rc={0!r} lines={1!r}"
                             .format(rc8b, len(lines8b)))
        else:
            try:
                body8b = json.loads(lines8b[0])
            except ValueError:
                v8_detail.append("assembly-crash face not one JSON object")
        if body8b is not None:
            if body8b.get("verdict") != "deep-window" \
                    or body8b.get("degraded") is not True \
                    or "v8 injected assembly failure" \
                    not in json.dumps(body8b):
                v8_detail.append("assembly-crash degraded shape drifted: "
                                 "{0}".format(json.dumps(body8b)[:240]))
    finally:
        globals()["lane_git"] = saved_lane_git
        globals()["lane_api"] = saved_lane_api
        globals()["lane_browser"] = saved_lane_browser
        globals()["compose_verdict"] = saved_compose
        if saved_env8 is None:
            os.environ.pop(DIAG_BUDGET_ENV, None)
        else:
            os.environ[DIAG_BUDGET_ENV] = saved_env8
    results.append((not v8_detail,
                    "V8 must-answer law (typed degraded verdict on "
                    "internal failures)",
                    "; ".join(v8_detail)))

    # V9: the bounded timeout reap (20261130).  One deliberately hanging
    # child under _run's hard timeout must answer near the timeout, not
    # near the child's own lifetime - the pre-cure face (subprocess.run's
    # Windows timeout path re-draining the pipes until a killed git's
    # grandchild exits) is what let a diagnose walk outrun its budget and
    # starve its MCP caller (run 46305261745 / job 141479036006 chain).
    # Zero network: the hanging child sleeps, it never touches a wire.
    v9_detail = []
    t9 = time.monotonic()
    rc9, out9, err9 = _run([sys.executable, "-I", "-c",
                            "import time; time.sleep(30)"], 1)
    elapsed9 = time.monotonic() - t9
    if rc9 is not None or "timeout after 1s" not in err9:
        v9_detail.append("timeout face drifted rc={0!r} err={1!r}"
                         .format(rc9, err9))
    if elapsed9 > 15:
        v9_detail.append("reap not bounded: {0:.2f}s for a 1s slice"
                         .format(elapsed9))
    results.append((not v9_detail, "V9 bounded timeout reap",
                    "; ".join(v9_detail)))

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
    parser.add_argument("--pool-state", dest="pool_state", default=None,
                        choices=("hot", "cold"),
                        help="prescribe only (U2-23): the measured "
                             "candidate-pool state from the last diagnose; "
                             "a hot pool contradicts the deep-window "
                             "reading and the prescription says to "
                             "re-measure first")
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
                        help="run the nine frozen vector groups on "
                             "temporary paths (zero network, zero real "
                             "files)")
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
