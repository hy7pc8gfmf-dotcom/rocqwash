#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""prm_score.py - PRM calibration scorer face (schema rocqwash-prm-score/1).

Purpose.  Score one blind-judge calibration batch against ground-truth labels
  per the R-PRM-1.0 metric set (rubric sections 3 and 5): agreement over
  decided rows (decided = not INSUFFICIENT and not SEAT-FAILED), false_green
  (MATCH on a false label - zero tolerance), false_cut (MISMATCH on a true
  label), refusal_rate over all rows, and a per-label breakdown (the class-
  imbalance clause: per-class accounting, overall accuracy is never the
  yardstick).  Pure function of the rows bytes: no timestamps, no network, no
  subprocess; identical rows in, identical score bytes out.  A bad calibration
  result is data, not an error: false_green > 0 stays rc0 and trips
  summary.zero_tolerance_ok false instead - only malformed input goes red.
  Review recommendation #2: self-hosting results cite in-repo
  ledgers only, so an opt-in external-anchor face re-checks ONE score
  dimension (agreement) against an objective source - first anchor: the
  GitHub Actions runs API of this repository (per-run conclusions and
  durations); on any API failure the anchor reports anchor-unavailable and
  never invents a number.

Interface.  `prm_score.py --rows P [--out P] [--selftest]`.  Rows P is a json
  array file; every item must carry verdict/grade/label, route optional.
  verdict in MATCH|MISMATCH|INSUFFICIENT|SEAT-FAILED (case-insensitive;
  SEAT_FAILED accepted as alias; the first three are the rubric judge output,
  SEAT-FAILED marks a row whose seat never reached a judge).  label boolean
  (json true/false or case-insensitive "true"/"false" string).  grade in
  G1|G2|G3 (case-insensitive) and required on every judged row; null grade is
  legal only on SEAT-FAILED rows, and a stamped grade on a SEAT-FAILED row is
  provenance corruption.  route, when present, is a non-empty string tag;
  when any row carries one, a per_route block splits the same metrics per
  channel (seat vs mcp cross-channel variance is itself a calibration
  metric).  run_id (anchor path only): optional row field, a positive int or
  non-empty string naming one GitHub Actions run; the pure path ignores it.
  Anchor option family: `--anchor-source gh-actions` (the only family member
  in v1; unknown values are rc2) with `--anchor-repo OWNER/REPO` (default
  resolution: flag, then GITHUB_REPOSITORY, then `git remote get-url
  origin`), `--netrc P` (machine github.com password token; default
  ~/.netrc), `--anchor-timeout S` (default 30), `--anchor-retry-max N`
  (default 3), `--anchor-max-runs N` (default 50); --anchor-source requires
  --rows.  `--anchor-required` upgrades the family to the controlled-audit
  mode (review recommendation #2 acceptance): the score still carries the
  same payload, but the gate decision moves to the exit code - an anchor
  that is unavailable, or anchored with zero consumable rows (the gate
  never actually touched a real run), answers rc5 ANCHOR-REQUIRED RED on
  stderr; the payload (score + anchor block) is still written/printed as
  audit data.  Default behavior without the flag is exactly the historical
  zero-network-unchanged face: unavailable stays data at rc0.  When
  anchored, the payload gains one additive top-level `anchor`
  block documenting full provenance (source, repo + how resolved, endpoint,
  netrc path - never the token value, api request/hop/backoff counts, the
  per-run conclusion/duration table, notes) and carrying the wired dimension:
  anchor.counts.agreement re-derives agreement for decided rows carrying a
  judgeable run from the run's objective conclusion instead of the stated
  label.  All existing keys keep their exact pure-path semantics; the anchor
  block is additive and the summary shape is frozen.  Output: one JSON line
  {schema, metric_rubric, counts, per_label, summary[, per_route][, anchor]}
  printed to stdout and written byte-identical to --out when given.

Dependencies.  Python 3 standard library only.  The default path is
  zero-network, zero-subprocess, zero-wall-clock.  The opt-in --anchor-source
  path additionally uses the netrc token (read-only GET to api.github.com
  under the NETRED rules: 403/429/5xx exponential backoff via the shared
  tools/_http_backoff.py pure functions, Retry-After honored, at most a
  two-hop manual redirect whose second hop carries no Authorization header),
  one `git remote get-url origin` query for repo resolution, and time.sleep
  inside backoff waits only (never in the output).

Evidence.  --selftest on frozen in-process vectors (anchor vectors are
  canned-payload only: injected openers and token readers, zero live calls):
  balanced happy-path batch with exact metric and per-label asserts plus
  byte-determinism across reruns; the zero-tolerance vector (one MATCH on a
  false label and one MISMATCH on a true label must give false_green=
  false_cut=1, zero_tolerance_ok false, agreement 1/3, all at rc0); the
  class-imbalance vector (74/90-style 12-true/2-false skew with per-class
  accounting exact and the agreement identity 1-(FG+FC)/decided pinned); the
  refusal/seat-failed exclusion vector (all-refusal batch scores null
  agreement without fabrication, empty batch stays rc0); the per-route
  provenance split (false green located on its channel, keys sorted); and
  the red faces: unparseable rows file, non-object row, missing label,
  unknown verdict, null grade on a judged row, grade stamped on a
  SEAT-FAILED row, unparseable label, bad route (each rc9 with the offending
  row named on stderr and no out written), plus the usage face rc2.  Anchor
  vectors VA1-VA12: anchored happy path with exact agreement/counts and the
  rows_with_run_id sum identity; API failure -> status unavailable, reason
  named, agreement null, pure counts block byte-unchanged (rc stays 0, no
  number invented); the two-hop redirect (hop 2 carries no Authorization
  header, hops counted); the rate-limit backoff (429 + Retry-After honored
  through an injected no-op sleep); unjudgeable conclusions (skipped/neutral/
  unknown/missing) excluded by name; malformed run_id rows excluded and
  named; usage faces (unknown --anchor-source value, --anchor-source without
  --rows) at rc2; byte-determinism of the anchor block on identical canned
  payloads; the --anchor-max-runs cap respected with a named note; zero
  run_id rows scoring null without fabrication; repo-resolution failure and
  netrc-token failure each reporting unavailable at rc0.  Audit vectors
  VA13/VA14: --anchor-required positive control (same canned anchored
  payload passes the audit gate at rc0); negative controls - audit mode
  over an API failure lands rc5 with the reason named and the out file
  still written, and audit mode over zero-anchored-rows lands rc5 (the
  gate never touched a real run); usage face --anchor-required without
  --anchor-source rc2; default (flag absent) reruns byte-identical to the
  pre-audit face.

Release-wave battery clause (U3-3, the K45 cure).  The six-face release
  battery - the five in-repo PRM faces (prm_pack, prm_route, prm_score,
  prm_ledger, verify_prm_install) plus the server face selftest - is the
  mandatory wave-out gate: every release-package landing reruns all six
  selftests and records rc0 per face before the package ships.  A rerun a
  seat chose to do once is not a gate; the red this cures (K45) is a
  release wave shipping a face untouched with its selftest unrun in-wave,
  green only because a later roll reran it voluntarily.

Exit-codes.  0 score emitted (a false green is calibration data: rc0 with
  zero_tolerance_ok false; an anchor-unavailable outcome is likewise data:
  the anchor block reports status unavailable with the reason and a null
  wired dimension, never a fabricated number, and rc stays 0); 5 audit gate
  red - only under --anchor-required: the anchor is unavailable or landed
  anchored with zero consumable rows, the reason is named on stderr as an
  ANCHOR-REQUIRED RED line, and the payload (score + anchor block) is still
  written/printed as audit data (the gate decision is the exit code, the
  evidence is never destroyed); 9 input red -
  every offending row is named on stderr and no out is written (fail loud,
  never a partial score); 2 usage error (including an unknown
  --anchor-source value, --anchor-source without --rows,
  --anchor-required without --anchor-source, and a negative
  --anchor-retry-max / non-positive --anchor-timeout / --anchor-max-runs
  below 1).
"""
# Design notes (outside the five-field block):
#
# Agree direction.  A decided row agrees when the verdict direction matches
#   the ground-truth label: MATCH on true, or MISMATCH on false.  The two
#   error cells of that 2x2 are exactly false_green (MATCH on false) and
#   false_cut (MISMATCH on true), so agreement == 1 - (false_green +
#   false_cut) / decided on every batch with decided > 0 - the selftest pins
#   this identity on the violation vector.
#
# Null denominators.  agreement and refusal_rate are json null when their
#   denominator is zero (no decided rows / empty batch).  A null is data; a
#   fabricated 0.0 is a lie - the all-refusal and empty edges must score
#   null and stay rc0.
#
# Metric stamp.  metric_rubric carries the metric口径 version (R-PRM-1.0):
#   a score without its rubric version is unversioned, and the calibration
#   ledger keys admission rounds by rubric_ver.
#
# Provenance split.  route tags honor the governance law that seat-path and
#   mcp-path judgements are accounted separately; per_route reuses the exact
#   global metric function so a channel-level false green can never average
#   away.  Keys are sorted: the split is a set, rows order is not.
#
# External anchor (review recommendation #2).  Self-hosting
#   results used to cite in-repo ledgers only - every number in the
#   calibration ledger was produced by the same faces it certifies.  The
#   --anchor-source family adds the minimal outside referent: one score
#   dimension (agreement) re-derived for decided rows carrying run_id from
#   the objective GitHub Actions run conclusion, reported in an additive
#   `anchor` block whose provenance fields say exactly where every anchored
#   number came from (source, repo + resolution channel, endpoint, netrc
#   path, api counters).  Determinism law: the DEFAULT decision path stays a
#   pure function of the rows bytes (no network, no subprocess, no wall
#   clock); the anchor path is opt-in, and its output is a pure function of
#   rows bytes + canned/real anchor payload bytes at run time.  The stated-
#   label score is never edited by the anchor: the anchor block is appended
#   after scoring, so an anchor failure can never mask or rewrite a score.
#
# Anchor-unavailable is data, never fabrication.  Any API/credential/repo
#   failure lands the block on status=unavailable with a named reason and a
#   null wired dimension; the local row counts (rows carrying run_id,
#   malformed run_id rows, non-decided rows) stay real because they are
#   counts of the caller's own input, while every anchor-derived number goes
#   null.  The unjudgeable conclusion family (neutral/skipped/stale/unknown/
#   running) is excluded BY NAME in notes - the objective truth for those
#   runs is not guessed, so the anchored denominator shrinks instead of the
#   dimension fabricating.
#
# Controlled-audit mode (--anchor-required, U2-3).  Opt-in only; CI and
#   release gates need a score that cannot pass untouched by an outside
#   referent.  The flag reuses the anchor family unchanged and moves the
#   gate decision into the exit code: unavailable (any reason) or anchored
#   with zero consumable rows answers rc5 with the reason named on stderr
#   while the full payload still ships - a gate reads the exit code, an
#   auditor reads the block.  The zero-consumable-rows red closes the
#   trivial bypass where a batch with no run_id would pass an audit gate
#   that never fetched a single real run.  Without the flag nothing
#   changes: the default path stays byte-identical, zero-network stays the
#   default, and rc stays 0 on unavailable.
#
# NETRED rules honored (tools/ci_triage.py convention).  403/429/5xx retry
#   with exponential backoff through the shared tools/_http_backoff.py pure
#   functions (base 2s, cap --anchor-retry-max, a parseable Retry-After
#   second count replaces the delay); redirects are chased manually for at
#   most one continuation (two hops total): hop 1 carries the token, hop 2
#   re-GETs the Location with NO Authorization header (forwarding credentials
#   to a redirect target is the failure ci_triage live-probed), a hop-2
#   redirect or missing Location lands unavailable.  The token is read from
#   the netrc machine github.com password field with the same parsing
#   convention as tools/ci_triage.py netrc_token (single-line 6-column form
#   and multi-line form); the copy here is convention-parallel and
#   drift-guarded by the selftest vectors pinning both forms - importing the
#   2k-line triage face into a stdlib scorer face would break the thin-
#   surface law.  The token value is never echoed into output or errors.

import argparse
import datetime
import io
import json
import os
import re
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.request

TOOLS_DIR = os.path.dirname(os.path.abspath(__file__))
if TOOLS_DIR not in sys.path:
    sys.path.insert(0, TOOLS_DIR)   # same-directory shared backoff module (no __init__ package layout)
import _http_backoff

SCHEMA = "rocqwash-prm-score/1"
METRIC_RUBRIC = "R-PRM-1.0"
MATCH = "MATCH"
MISMATCH = "MISMATCH"
REFUSAL = "INSUFFICIENT"
SEAT_FAILED = "SEAT-FAILED"
VERDICTS = (MATCH, MISMATCH, REFUSAL, SEAT_FAILED)
GRADES = ("G1", "G2", "G3")
GRADE_BUCKETS = ("G1", "G2", "G3", "none")
LABEL_KEYS = {True: "true", False: "false"}

# ---- external anchor constants (gh-actions family member, v1) ----
ANCHOR_SOURCE_GH_ACTIONS = "gh-actions"
ANCHOR_SOURCES = (ANCHOR_SOURCE_GH_ACTIONS,)
ANCHOR_FAMILY_VERSION = 1
ANCHOR_DIMENSION = "agreement"
ANCHOR_API_ROOT = "https://api.github.com"
ANCHOR_API_VERSION = "2022-11-28"
ANCHOR_USER_AGENT = "rocqwash-prm-score"
ANCHOR_ACCEPT = "application/vnd.github+json"
ANCHOR_REDIRECT_CODES = (301, 302, 303, 307, 308)   # two-hop manual continuation family
ANCHOR_NETRC_MACHINE = "github.com"
# objective conclusion -> judgeable label; everything else (neutral, skipped,
# stale, startup-in-flight None, unknown strings) is unjudgeable by name.
ANCHOR_CONCLUSION_TRUE = frozenset(("success",))
ANCHOR_CONCLUSION_FALSE = frozenset(
    ("failure", "timed_out", "startup_failure", "action_required", "cancelled")
)
DEFAULT_ANCHOR_TIMEOUT = 30
DEFAULT_ANCHOR_RETRY_MAX = 3
DEFAULT_ANCHOR_MAX_RUNS = 50
AUDIT_RED_EXIT = 5   # --anchor-required audit gate red (U2-3); distinct from
                     # 9 input red: the rows are fine, the anchor is not.
REPO_SHAPE = re.compile(r"^[A-Za-z0-9._-]+/[A-Za-z0-9._-]+$")
_GH_ORIGIN_PATTERNS = (
    re.compile(r"^https?://[^/]+/([^/\s]+)/([^/\s]+?)(?:\.git)?/?$"),
    re.compile(r"^ssh://[^@/\s]+@[^/]+/([^/\s]+)/([^/\s]+?)(?:\.git)?/?$"),
    re.compile(r"^git@[^:\s]+:([^/\s]+)/([^/\s]+?)(?:\.git)?$"),
)


class ScoreRed(Exception):
    def __init__(self, messages):
        super().__init__("; ".join(messages))
        self.messages = messages


class AnchorError(Exception):
    """Anchor-path failure -> status unavailable (data, never a red).
    .stats carries the partial request/hop/backoff counters for provenance."""

    def __init__(self, message, stats=None):
        super().__init__(message)
        self.stats = dict(stats) if stats else {
            "requests": 0, "redirect_hops": 0, "backoffs": 0,
        }


def _norm_verdict(raw):
    if not isinstance(raw, str):
        return None
    v = raw.strip().upper().replace("_", "-")
    return v if v in VERDICTS else None


def _norm_label(raw):
    if isinstance(raw, bool):
        return raw
    if isinstance(raw, str):
        s = raw.strip().lower()
        if s == "true":
            return True
        if s == "false":
            return False
    return None


def _norm_run_id(raw):
    """Optional run_id row field -> positive int or non-empty string, else
    None.  bool is never an id (json true/false are labels, not runs)."""
    if isinstance(raw, bool):
        return None
    if isinstance(raw, int) and raw > 0:
        return raw
    if isinstance(raw, str) and raw.strip():
        return raw.strip()
    return None


def validate_rows(rows):
    """Validate rows and return the per-row record list (pure path ignores
    run_id; the anchor path reads it) or raise ScoreRed(messages)."""
    reds = []
    records = []
    for i, row in enumerate(rows):
        if not isinstance(row, dict):
            reds.append("row %d: not a json object" % i)
            continue
        if "label" not in row:
            reds.append("row %d: label missing" % i)
            continue
        label = _norm_label(row["label"])
        if label is None:
            reds.append("row %d: label unparseable: %r" % (i, row["label"]))
            continue
        if "verdict" not in row:
            reds.append("row %d: verdict missing" % i)
            continue
        verdict = _norm_verdict(row["verdict"])
        if verdict is None:
            reds.append(
                "row %d: verdict not in %s: %r"
                % (i, "|".join(VERDICTS), row["verdict"])
            )
            continue
        if "grade" not in row:
            reds.append("row %d: grade missing" % i)
            continue
        grade = row["grade"]
        if grade is None:
            if verdict != SEAT_FAILED:
                reds.append(
                    "row %d: null grade on judged row %s (grade required on "
                    "every judged row)" % (i, verdict)
                )
                continue
            grade_key = "none"
        else:
            g = grade.strip().upper() if isinstance(grade, str) else None
            if g not in GRADES:
                reds.append(
                    "row %d: grade not in %s: %r" % (i, "|".join(GRADES), grade)
                )
                continue
            if verdict == SEAT_FAILED:
                reds.append(
                    "row %d: grade %s stamped on SEAT-FAILED row "
                    "(provenance corruption)" % (i, g)
                )
                continue
            grade_key = g
        route = row.get("route")
        if route is not None:
            if not isinstance(route, str) or not route.strip():
                reds.append(
                    "row %d: route must be a non-empty string: %r" % (i, route)
                )
                continue
            route = route.strip()
        decided = verdict not in (REFUSAL, SEAT_FAILED)
        records.append(
            {
                "verdict": verdict,
                "grade": grade_key,
                "label": label,
                "route": route,
                "decided": decided,
                "has_run_id": "run_id" in row,
                "run_id": _norm_run_id(row.get("run_id")),
                "agree": decided
                and (
                    (verdict == MATCH and label)
                    or (verdict == MISMATCH and not label)
                ),
                "false_green": verdict == MATCH and not label,
                "false_cut": verdict == MISMATCH and label,
            }
        )
    if reds:
        raise ScoreRed(reds)
    return records


def build_score(rows):
    """Validate rows and return the score payload or raise ScoreRed(messages)."""
    records = validate_rows(rows)
    return _score_from_records(records)


def _score_from_records(records):
    """The frozen metric aggregation over validated records (byte-identical
    to the pre-anchor build_score aggregation)."""

    def metrics(subset):
        n = len(subset)
        decided = sum(1 for r in subset if r["decided"])
        agree = sum(1 for r in subset if r["agree"])
        insufficient = sum(1 for r in subset if r["verdict"] == REFUSAL)
        return {
            "rows": n,
            "decided": decided,
            "agree": agree,
            "match": sum(1 for r in subset if r["verdict"] == MATCH),
            "mismatch": sum(1 for r in subset if r["verdict"] == MISMATCH),
            "insufficient": insufficient,
            "seat_failed": sum(1 for r in subset if r["verdict"] == SEAT_FAILED),
            "false_green": sum(1 for r in subset if r["false_green"]),
            "false_cut": sum(1 for r in subset if r["false_cut"]),
            "agreement": round(agree / decided, 6) if decided else None,
            "refusal_rate": round(insufficient / n, 6) if n else None,
        }

    def grades(subset):
        tally = {k: 0 for k in GRADE_BUCKETS}
        for r in subset:
            tally[r["grade"]] += 1
        return tally

    counts = metrics(records)
    counts["label_true"] = sum(1 for r in records if r["label"])
    counts["label_false"] = sum(1 for r in records if not r["label"])
    counts["grades"] = grades(records)
    per_label = {}
    for lab in (True, False):
        subset = [r for r in records if r["label"] == lab]
        m = metrics(subset)
        m["grades"] = grades(subset)
        per_label[LABEL_KEYS[lab]] = m
    summary = {
        "agreement": counts["agreement"],
        "false_green": counts["false_green"],
        "false_cut": counts["false_cut"],
        "refusal_rate": counts["refusal_rate"],
        "zero_tolerance_ok": counts["false_green"] == 0,
    }
    payload = {
        "schema": SCHEMA,
        "metric_rubric": METRIC_RUBRIC,
        "counts": counts,
        "per_label": per_label,
        "summary": summary,
    }
    by_route = {}
    for r in records:
        if r["route"] is not None:
            by_route.setdefault(r["route"], []).append(r)
    if by_route:
        payload["per_route"] = {
            name: metrics(by_route[name]) for name in sorted(by_route)
        }
    return payload


# ---- external anchor face (opt-in; gh-actions family member v1) ----

def netrc_token(path, machine=ANCHOR_NETRC_MACHINE):
    """Token from the netrc machine github.com password field.  Convention-
    parallel to tools/ci_triage.py netrc_token: the single-line 6-column form
    and the multi-line form both parse; missing file / no entry / empty
    value -> AnchorError (the token value is never echoed)."""
    if not os.path.isfile(path):
        raise AnchorError(
            "netrc missing: %s (anchor mode needs machine %s password "
            "credentials; --netrc selects another path)" % (path, machine)
        )
    toks = []
    with io.open(path, "r", encoding="utf-8", errors="replace") as fh:
        for line in fh:
            if line.lstrip().startswith("#"):
                continue
            toks.extend(line.split())
    cur = None
    i = 0
    while i < len(toks):
        t = toks[i]
        if t == "machine" and i + 1 < len(toks):
            cur = toks[i + 1]
            i += 2
            continue
        if t == "password" and i + 1 < len(toks):
            if cur == machine:
                tok = toks[i + 1]
                if len(tok) >= 2 and tok.startswith('"') and tok.endswith('"'):
                    tok = tok[1:-1]
                if not tok:
                    raise AnchorError("netrc machine %s password is empty" % machine)
                return tok
            i += 2
            continue
        i += 1
    raise AnchorError(
        "netrc has no machine %s password entry (single-line 6-column form: "
        "the 6th column is the token): %s" % (machine, path)
    )


def _git_origin_url(cwd=None):
    """`git remote get-url origin` -> url string, or None on any failure
    (anchor path only; never raises)."""
    try:
        proc = subprocess.run(
            ["git", "remote", "get-url", "origin"],
            cwd=cwd if cwd is not None else os.getcwd(),
            capture_output=True,
            text=True,
            timeout=10,
        )
    except (OSError, subprocess.SubprocessError):
        return None
    if proc.returncode != 0:
        return None
    return proc.stdout.strip() or None


def origin_repo(url):
    """git remote url -> owner/repo (https / ssh-url / scp-like forms), else
    None (a host-prefixed non-GitHub remote is still parsed by shape only -
    the endpoint is caller-provided via --anchor-repo when it differs)."""
    if not isinstance(url, str):
        return None
    s = url.strip()
    for pat in _GH_ORIGIN_PATTERNS:
        m = pat.match(s)
        if m:
            return "%s/%s" % (m.group(1), m.group(2))
    return None


def resolve_anchor_repo(explicit, env_get, git_origin):
    """Repo resolution chain (documented order): --anchor-repo flag, then the
    GITHUB_REPOSITORY env (set automatically inside Actions), then `git
    remote get-url origin` parsed by shape.  -> (repo, source, reason)."""
    if explicit is not None:
        cand = explicit.strip()
        if REPO_SHAPE.match(cand):
            return cand, "flag", None
        return None, None, "--anchor-repo is not OWNER/REPO shaped: %r" % explicit
    if env_get is not None:
        env = env_get("GITHUB_REPOSITORY")
        if env:
            cand = str(env).strip()
            if REPO_SHAPE.match(cand):
                return cand, "env", None
            return None, None, "GITHUB_REPOSITORY is not OWNER/REPO shaped: %r" % env
    if git_origin is not None:
        url = git_origin()
        if url:
            repo = origin_repo(url)
            if repo:
                return repo, "git-origin", None
            return None, None, "git origin does not parse to OWNER/REPO: %r" % url
    return None, None, (
        "no repo resolved (--anchor-repo unset, GITHUB_REPOSITORY unset, "
        "no parsable git origin)"
    )


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    """Auto-redirect killer: a 30x raises as HTTPError so the two-hop NETRED
    rule (manual continuation, hop 2 without credentials) is enforced here."""

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


_REAL_OPENER = None


def _real_open(req, timeout):
    """The real (auto-redirect-disabled) opener, built once."""
    global _REAL_OPENER
    if _REAL_OPENER is None:
        _REAL_OPENER = urllib.request.build_opener(_NoRedirect)
    return _REAL_OPENER.open(req, timeout=timeout)


def anchor_fetch_run(url, token, timeout, retry_max, _open=None, _sleep=None):
    """One read-only GET of an Actions run -> (body bytes, stats dict).
    NETRED rules: 403/429/5xx retry with the shared _http_backoff exponential
    delays (base 2s, cap retry_max; a parseable Retry-After second count
    replaces the delay); redirects are manual and capped at one continuation
    (two hops total; hop 2 carries no Authorization header - forwarding the
    token to a redirect target is the credential-leak face ci_triage
    live-probed); everything else is AnchorError with the status named.  The
    error body is never read (no token-adjacent bytes echo into output)."""
    do_open = _open if _open is not None else _real_open
    do_sleep = _sleep if _sleep is not None else time.sleep
    delays = _http_backoff.backoff_delays(retry_max)
    stats = {"requests": 0, "redirect_hops": 0, "backoffs": 0}
    attempt = 0
    while True:
        req = urllib.request.Request(
            url,
            headers={
                "Accept": ANCHOR_ACCEPT,
                "User-Agent": ANCHOR_USER_AGENT,
                "X-GitHub-Api-Version": ANCHOR_API_VERSION,
                "Authorization": "token %s" % token,
            },
        )
        stats["requests"] += 1
        try:
            with do_open(req, timeout=timeout) as resp:
                return resp.read(), stats
        except urllib.error.HTTPError as e:
            if e.code in ANCHOR_REDIRECT_CODES:
                loc = (
                    e.headers.get("Location")
                    if e.headers is not None else None
                )
                if not loc:
                    raise AnchorError(
                        "hop 1: HTTP %d redirect without Location" % e.code,
                        stats,
                    )
                stats["redirect_hops"] += 1
                req2 = urllib.request.Request(
                    loc,
                    headers={
                        "Accept": ANCHOR_ACCEPT,
                        "User-Agent": ANCHOR_USER_AGENT,
                        "X-GitHub-Api-Version": ANCHOR_API_VERSION,
                        # no Authorization: the redirect target is off the
                        # credential scope (NETRED two-hop rule)
                    },
                )
                stats["requests"] += 1
                try:
                    with do_open(req2, timeout=timeout) as resp2:
                        return resp2.read(), stats
                except urllib.error.HTTPError as e2:
                    more = " with another redirect" \
                        if e2.code in ANCHOR_REDIRECT_CODES else ""
                    raise AnchorError(
                        "two-hop cap: hop 2 answered HTTP %d%s" % (e2.code, more),
                        stats,
                    )
                except (urllib.error.URLError, OSError) as e2:
                    raise AnchorError("hop 2 unreachable: %s" % e2, stats)
            if attempt >= retry_max or not _http_backoff.is_retry_status(e.code):
                raise AnchorError("HTTP %d" % e.code, stats)
            ra = _http_backoff.parse_retry_after(
                e.headers.get("Retry-After") if e.headers is not None else None
            )
            do_sleep(ra if ra is not None else delays[attempt])
            stats["backoffs"] += 1
            attempt += 1
        except (urllib.error.URLError, OSError) as e:
            raise AnchorError("API unreachable: %s (%s)" % (url, e), stats)


def _parse_iso(ts):
    """ISO8601 -> aware datetime (UTC default); None/empty/unrecognized ->
    None (an unparsable timestamp shrinks the duration table, never
    fabricates one)."""
    if ts is None:
        return None
    t = str(ts).strip()
    if not t:
        return None
    if t.endswith("Z"):
        t = t[:-1] + "+00:00"
    try:
        dt = datetime.datetime.fromisoformat(t)
    except ValueError:
        return None
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=datetime.timezone.utc)
    return dt


def _anchor_duration(started_at, completed_at):
    """Run start/end -> whole seconds; missing/unfinished/unparsable -> None;
    negatives clamp to 0 (ci_triage duration convention)."""
    s = _parse_iso(started_at)
    e = _parse_iso(completed_at)
    if s is None or e is None:
        return None
    return max(0, int(round((e - s).total_seconds())))


def _objective_label(conclusion):
    """Run conclusion -> (judgeable, objective_label).  success is the only
    pass; failure/timed_out/startup_failure/action_required/cancelled are
    objective false; everything else (neutral, skipped, stale, in-flight
    None, unknown strings) is unjudgeable - never guessed."""
    if isinstance(conclusion, str):
        c = conclusion.strip().lower()
        if c in ANCHOR_CONCLUSION_TRUE:
            return True, True
        if c in ANCHOR_CONCLUSION_FALSE:
            return True, False
    return False, None


def _sanitize_reason(reason):
    """Single-line, bounded reason string (errors never smuggle newlines)."""
    s = " ".join(str(reason).split())
    return s[:400]


def build_anchor(records, opts):
    """The additive `anchor` provenance block.  Never raises: every failure
    lands status=unavailable with a named reason and a null wired dimension
    (anchor-unavailable is data; no number is invented).  opts keys: source,
    repo (explicit flag or None), netrc (path), timeout, retry_max, max_runs,
    plus the selftest injection points env_get / git_origin / netrc_read /
    open / sleep (all default to the real faces)."""
    source = opts.get("source")
    timeout = opts.get("timeout", DEFAULT_ANCHOR_TIMEOUT)
    retry_max = opts.get("retry_max", DEFAULT_ANCHOR_RETRY_MAX)
    max_runs = opts.get("max_runs", DEFAULT_ANCHOR_MAX_RUNS)
    env_get = opts.get("env_get") or os.environ.get
    git_origin = opts.get("git_origin") or _git_origin_url
    do_read_token = opts.get("netrc_read") or netrc_token
    do_open = opts.get("open")
    do_sleep = opts.get("sleep")

    # Local row accounting (counts of the caller's own input; these stay
    # real even when the API never answers).
    n_with = sum(1 for r in records if r["has_run_id"])
    n_mal = sum(1 for r in records if r["has_run_id"] and r["run_id"] is None)
    n_nd = sum(
        1 for r in records if r["has_run_id"] and r["run_id"] is not None
        and not r["decided"]
    )
    notes = []
    for i, r in enumerate(records):
        if r["has_run_id"] and r["run_id"] is None:
            notes.append(
                "row %d: run_id malformed (need positive int or non-empty "
                "string), row stays unanchored" % i
            )
    fetch_ids = []
    seen = set()
    for i, r in enumerate(records):
        if r["has_run_id"] and r["run_id"] is not None and r["decided"]:
            rid = r["run_id"]
            if rid not in seen:
                seen.add(rid)
                fetch_ids.append(rid)
    fetch_ids.sort(key=lambda v: str(v))

    counts = {
        "rows_with_run_id": n_with,
        "anchored_rows": None,
        "agree": None,
        "false_green": None,
        "false_cut": None,
        "agreement": None,
        "unjudgeable_rows": None,
        "malformed_run_id_rows": n_mal,
        "non_decided_rows": n_nd,
    }
    api = {
        "requests": 0,
        "redirect_hops": 0,
        "backoffs": 0,
        "runs_requested": 0,
        "runs_unfetched_cap": 0,
        "retry_max": retry_max,
        "timeout_s": timeout,
        "max_runs": max_runs,
    }

    def block(repo, repo_source, endpoint, token_source, status, reason, runs):
        return {
            "source": source,
            "family_version": ANCHOR_FAMILY_VERSION,
            "repo": repo,
            "repo_source": repo_source,
            "endpoint": endpoint,
            "token_source": token_source,
            "status": status,
            "reason": reason,
            "dimension": ANCHOR_DIMENSION,
            "agreement": counts["agreement"],
            "counts": counts,
            "api": api,
            "runs": runs,
            "notes": sorted(notes),
        }

    def unavailable(repo, repo_source, reason):
        if repo is None:
            endpoint = None
            token_source = None
        else:
            endpoint = "%s/repos/%s/actions/runs/{run_id}" % (ANCHOR_API_ROOT, repo)
            token_source = None
        return block(
            repo, repo_source, endpoint, token_source, "unavailable",
            _sanitize_reason(reason), {},
        )

    repo, repo_source, reason = resolve_anchor_repo(
        opts.get("repo"), env_get, git_origin
    )
    if repo is None:
        return unavailable(None, None, reason)
    try:
        token = do_read_token(opts.get("netrc") or os.path.join(
            os.path.expanduser("~"), ".netrc"), ANCHOR_NETRC_MACHINE)
    except AnchorError as exc:
        return unavailable(repo, repo_source, str(exc))

    endpoint = "%s/repos/%s/actions/runs/{run_id}" % (ANCHOR_API_ROOT, repo)
    token_source = "netrc:%s@%s" % (ANCHOR_NETRC_MACHINE, opts.get("netrc")
                                    or os.path.join(os.path.expanduser("~"), ".netrc"))
    if len(fetch_ids) > max_runs:
        api["runs_unfetched_cap"] = len(fetch_ids) - max_runs
        notes.append(
            "--anchor-max-runs %d reached: %d distinct run id(s) not fetched, "
            "their rows stay unanchored (named by the cap, never silently)"
            % (max_runs, api["runs_unfetched_cap"])
        )
        fetch_ids = fetch_ids[:max_runs]

    runs = {}
    for rid in fetch_ids:
        url = "%s/repos/%s/actions/runs/%s" % (ANCHOR_API_ROOT, repo, rid)
        try:
            body, stats = anchor_fetch_run(
                url, token, timeout, retry_max,
                _open=do_open, _sleep=do_sleep,
            )
        except AnchorError as exc:
            api["requests"] += exc.stats["requests"]
            api["redirect_hops"] += exc.stats["redirect_hops"]
            api["backoffs"] += exc.stats["backoffs"]
            return unavailable(repo, repo_source, str(exc))
        api["requests"] += stats["requests"]
        api["redirect_hops"] += stats["redirect_hops"]
        api["backoffs"] += stats["backoffs"]
        api["runs_requested"] += 1
        key = str(rid)
        try:
            payload = json.loads(body.decode("utf-8"))
        except (ValueError, UnicodeDecodeError) as exc:
            notes.append(
                "run %s: payload unparsable (%s), run stays unjudgeable"
                % (key, _sanitize_reason(exc))
            )
            runs[key] = {"status": None, "conclusion": None, "judgeable": False,
                         "objective_label": None, "duration_seconds": None,
                         "rows_anchored": 0}
            continue
        if not isinstance(payload, dict):
            notes.append(
                "run %s: payload not a json object, run stays unjudgeable" % key
            )
            runs[key] = {"status": None, "conclusion": None, "judgeable": False,
                         "objective_label": None, "duration_seconds": None,
                         "rows_anchored": 0}
            continue
        payload_id = payload.get("id")
        if payload_id is not None and str(payload_id) != key:
            notes.append(
                "run %s: payload id %s differs from the requested id (rows "
                "key to the requested id)" % (key, payload_id)
            )
        conclusion = payload.get("conclusion")
        judgeable, obj = _objective_label(conclusion)
        if not judgeable:
            notes.append(
                "run %s: conclusion %r is unjudgeable (objective truth not "
                "guessed), row(s) stay unanchored" % (key, conclusion)
            )
        dur = _anchor_duration(payload.get("started_at"), payload.get("completed_at"))
        runs[key] = {
            "status": payload.get("status"),
            "conclusion": conclusion,
            "judgeable": judgeable,
            "objective_label": obj,
            "duration_seconds": dur,
            "rows_anchored": 0,
        }
    # Row-level wiring of the ONE score dimension (agreement) to anchor data.
    n_anchored = 0
    n_agree = 0
    n_fg = 0
    n_fc = 0
    n_unj_rows = 0
    for i, r in enumerate(records):
        if not (r["has_run_id"] and r["run_id"] is not None and r["decided"]):
            continue
        run_row = runs.get(str(r["run_id"]))
        if run_row is None or not run_row["judgeable"]:
            n_unj_rows += 1
            continue
        obj = run_row["objective_label"]
        run_row["rows_anchored"] += 1
        n_anchored += 1
        if r["verdict"] == MATCH:
            if obj:
                n_agree += 1
            else:
                n_fg += 1
        elif obj is False:
            n_agree += 1
        else:
            n_fc += 1
    counts["anchored_rows"] = n_anchored
    counts["agree"] = n_agree
    counts["false_green"] = n_fg
    counts["false_cut"] = n_fc
    counts["agreement"] = round(n_agree / n_anchored, 6) if n_anchored else None
    counts["unjudgeable_rows"] = n_unj_rows
    if n_with == 0:
        notes.append(
            "no rows carry run_id: nothing to anchor (wired dimension stays "
            "null, never fabricated)"
        )
    return block(repo, repo_source, endpoint, token_source, "anchored", None, runs)


def _red_fail(messages):
    for m in messages:
        sys.stderr.write("SCORE-RED: " + m + "\n")
    sys.stderr.write("no score written (fail loud)\n")
    return 9


def run(rows_path, out_path, anchor=None):
    """Score rows (pure path, byte-identical to the pre-anchor face); with an
    anchor opts dict the additive provenance block is appended AFTER scoring,
    so an anchor failure can never mask or rewrite the score.  Under the
    opts key required=True (the --anchor-required audit mode) an anchor
    that is unavailable, or anchored with zero consumable rows, turns the
    exit code to AUDIT_RED_EXIT while the payload still ships."""
    try:
        with open(rows_path, "r", encoding="utf-8") as f:
            rows = json.load(f)
    except (OSError, ValueError) as exc:
        sys.stderr.write("rows unreadable: %s\n" % exc)
        return 9
    if not isinstance(rows, list):
        sys.stderr.write("rows unreadable: top level must be a json array\n")
        return 9
    try:
        records = validate_rows(rows)
    except ScoreRed as red:
        return _red_fail(red.messages)
    payload = _score_from_records(records)
    if anchor:
        payload["anchor"] = build_anchor(records, anchor)
    line = json.dumps(payload, ensure_ascii=False)
    if out_path:
        with open(out_path, "w", encoding="utf-8", newline="\n") as f:
            f.write(line)
    print(line)
    if anchor and anchor.get("required"):
        blk = payload.get("anchor") or {}
        if blk.get("status") != "anchored":
            sys.stderr.write(
                "ANCHOR-REQUIRED RED: anchor status %r (%s); audit gate "
                "answers rc%d (payload still written as audit data)\n"
                % (blk.get("status"), blk.get("reason"), AUDIT_RED_EXIT)
            )
            return AUDIT_RED_EXIT
        if not blk.get("counts", {}).get("anchored_rows"):
            sys.stderr.write(
                "ANCHOR-REQUIRED RED: anchor landed with 0 consumable rows "
                "(no run_id row reached a real run); audit gate answers "
                "rc%d (payload still written as audit data)\n" % AUDIT_RED_EXIT
            )
            return AUDIT_RED_EXIT
    return 0


def _write_rows(path, rows):
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        json.dump(rows, f, ensure_ascii=False)


def _selftest():
    ok = True

    def check(name, cond, detail=""):
        nonlocal ok
        if not cond:
            ok = False
            sys.stderr.write("SELFTEST RED: %s %s\n" % (name, detail))

    work = tempfile.mkdtemp(prefix="prm_score_selftest_")

    def rows_file(name, rows):
        path = os.path.join(work, name)
        _write_rows(path, rows)
        return path

    # V1 balanced happy path: normalization bites (mixed case verdict/grade/
    # label, seat_failed alias, null grade on SEAT-FAILED), no violations.
    rows_v1 = [
        {"verdict": "MATCH", "grade": "g1", "label": True},
        {"verdict": "Match", "grade": "G1", "label": "true"},
        {"verdict": "MISMATCH", "grade": "G2", "label": "FALSE"},
        {"verdict": "MATCH", "grade": "G2", "label": True},
        {"verdict": "INSUFFICIENT", "grade": "G3", "label": True},
        {"verdict": "seat_failed", "grade": None, "label": False},
    ]
    out1 = os.path.join(work, "score1.json")
    rc1 = run(rows_file("rows1.json", rows_v1), out1)
    check("V1 rc", rc1 == 0, "rc=%s" % rc1)
    p1 = json.load(open(out1, encoding="utf-8"))
    c1 = p1["counts"]
    check("V1 schema", p1["schema"] == SCHEMA and p1["metric_rubric"] == METRIC_RUBRIC)
    check(
        "V1 counts",
        (c1["rows"], c1["decided"], c1["agree"]) == (6, 4, 4)
        and (c1["match"], c1["mismatch"], c1["insufficient"], c1["seat_failed"]) == (3, 1, 1, 1)
        and (c1["label_true"], c1["label_false"]) == (4, 2),
        json.dumps(c1),
    )
    check("V1 agreement", p1["summary"]["agreement"] == 1.0, str(p1["summary"]["agreement"]))
    check(
        "V1 refusal_rate",
        p1["summary"]["refusal_rate"] == 0.166667,
        str(p1["summary"]["refusal_rate"]),
    )
    check(
        "V1 grades",
        c1["grades"] == {"G1": 2, "G2": 2, "G3": 1, "none": 1},
        json.dumps(c1["grades"]),
    )
    check(
        "V1 per_label true",
        p1["per_label"]["true"]["rows"] == 4
        and p1["per_label"]["true"]["agreement"] == 1.0
        and p1["per_label"]["true"]["refusal_rate"] == 0.25
        and p1["per_label"]["true"]["grades"] == {"G1": 2, "G2": 1, "G3": 1, "none": 0},
        json.dumps(p1["per_label"]["true"]),
    )
    check(
        "V1 per_label false",
        p1["per_label"]["false"]["rows"] == 2
        and p1["per_label"]["false"]["mismatch"] == 1
        and p1["per_label"]["false"]["seat_failed"] == 1
        and p1["per_label"]["false"]["agreement"] == 1.0,
        json.dumps(p1["per_label"]["false"]),
    )
    check(
        "V1 zero tolerance clean",
        p1["summary"]["zero_tolerance_ok"] is True
        and p1["summary"]["false_green"] == 0
        and p1["summary"]["false_cut"] == 0,
        json.dumps(p1["summary"]),
    )
    check("V1 no per_route", "per_route" not in p1)
    check(
        "V1 summary shape",
        set(p1["summary"]) == {"agreement", "false_green", "false_cut", "refusal_rate", "zero_tolerance_ok"},
        json.dumps(sorted(p1["summary"])),
    )

    # V1b determinism: same rows bytes, identical out bytes.
    out1b = os.path.join(work, "score1b.json")
    run(rows_file("rows1b.json", rows_v1), out1b)
    check("V1b deterministic", open(out1, "rb").read() == open(out1b, "rb").read())

    # V2 zero-tolerance vector: MATCH on false + MISMATCH on true both land,
    # gate trips at rc0 (calibration data, not input red), identity pinned.
    rows_v2 = [
        {"verdict": "MATCH", "grade": "G1", "label": False},
        {"verdict": "MISMATCH", "grade": "G2", "label": True},
        {"verdict": "MATCH", "grade": "G1", "label": True},
    ]
    out2 = os.path.join(work, "score2.json")
    rc2 = run(rows_file("rows2.json", rows_v2), out2)
    check("V2 rc stays 0", rc2 == 0, "rc=%s" % rc2)
    p2 = json.load(open(out2, encoding="utf-8"))
    s2 = p2["summary"]
    check(
        "V2 gate trips",
        s2["false_green"] == 1 and s2["false_cut"] == 1 and s2["zero_tolerance_ok"] is False,
        json.dumps(s2),
    )
    check("V2 agreement", s2["agreement"] == 0.333333, str(s2["agreement"]))
    check(
        "V2 identity",
        s2["agreement"] == round(1 - (s2["false_green"] + s2["false_cut"]) / p2["counts"]["decided"], 6),
        json.dumps(s2),
    )
    check(
        "V2 per_label cells",
        p2["per_label"]["false"]["false_green"] == 1
        and p2["per_label"]["false"]["agreement"] == 0.0
        and p2["per_label"]["true"]["false_cut"] == 1
        and p2["per_label"]["true"]["agreement"] == 0.5,
        json.dumps(p2["per_label"]),
    )

    # V3 class-imbalance vector (74/90-style skew): 12 true / 2 false, exact
    # per-class accounting, overall agreement is not a majority vote.
    rows_v3 = (
        [{"verdict": "MATCH", "grade": "G1", "label": True} for _ in range(10)]
        + [{"verdict": "MATCH", "grade": "G2", "label": True}]
        + [{"verdict": "MISMATCH", "grade": "G2", "label": True}]
        + [{"verdict": "MISMATCH", "grade": "G3", "label": False}]
        + [{"verdict": "INSUFFICIENT", "grade": "G3", "label": False}]
    )
    out3 = os.path.join(work, "score3.json")
    rc3 = run(rows_file("rows3.json", rows_v3), out3)
    check("V3 rc", rc3 == 0, "rc=%s" % rc3)
    p3 = json.load(open(out3, encoding="utf-8"))
    c3 = p3["counts"]
    check(
        "V3 counts",
        (c3["rows"], c3["decided"], c3["agree"]) == (14, 13, 12)
        and (c3["label_true"], c3["label_false"]) == (12, 2)
        and c3["grades"] == {"G1": 10, "G2": 2, "G3": 2, "none": 0},
        json.dumps(c3),
    )
    check("V3 agreement", p3["summary"]["agreement"] == 0.923077, str(p3["summary"]["agreement"]))
    check("V3 refusal_rate", p3["summary"]["refusal_rate"] == 0.071429, str(p3["summary"]["refusal_rate"]))
    check(
        "V3 per_label true",
        p3["per_label"]["true"]["rows"] == 12
        and p3["per_label"]["true"]["agreement"] == 0.916667
        and p3["per_label"]["true"]["false_cut"] == 1,
        json.dumps(p3["per_label"]["true"]),
    )
    check(
        "V3 per_label false",
        p3["per_label"]["false"]["rows"] == 2
        and p3["per_label"]["false"]["decided"] == 1
        and p3["per_label"]["false"]["agreement"] == 1.0
        and p3["per_label"]["false"]["refusal_rate"] == 0.5,
        json.dumps(p3["per_label"]["false"]),
    )
    check("V3 zero tolerance ok", p3["summary"]["zero_tolerance_ok"] is True)

    # V4 null denominators: all-refusal batch scores null agreement at rc0;
    # empty batch stays rc0 with every denominator null.
    out4 = os.path.join(work, "score4.json")
    rc4 = run(rows_file("rows4.json", [{"verdict": "INSUFFICIENT", "grade": "G3", "label": True} for _ in range(3)]), out4)
    check("V4 rc", rc4 == 0, "rc=%s" % rc4)
    p4 = json.load(open(out4, encoding="utf-8"))
    check(
        "V4 all-refusal nulls",
        p4["counts"]["decided"] == 0
        and p4["summary"]["agreement"] is None
        and p4["summary"]["refusal_rate"] == 1.0
        and p4["summary"]["zero_tolerance_ok"] is True
        and p4["per_label"]["true"]["agreement"] is None
        and p4["per_label"]["false"]["refusal_rate"] is None,
        json.dumps(p4["summary"]),
    )
    out4b = os.path.join(work, "score4b.json")
    rc4b = run(rows_file("rows4b.json", []), out4b)
    check("V4b rc", rc4b == 0, "rc=%s" % rc4b)
    p4b = json.load(open(out4b, encoding="utf-8"))
    check(
        "V4b empty batch",
        p4b["counts"]["rows"] == 0
        and p4b["summary"]["agreement"] is None
        and p4b["summary"]["refusal_rate"] is None
        and (p4b["counts"]["label_true"], p4b["counts"]["label_false"]) == (0, 0),
        json.dumps(p4b["counts"]),
    )

    # V5 per-route provenance split: the false green is located on its
    # channel (seat 0.5 vs mcp 1.0), keys sorted, absent when no routes.
    rows_v5 = [
        {"verdict": "MATCH", "grade": "G1", "label": True, "route": "seat"},
        {"verdict": "MATCH", "grade": "G1", "label": False, "route": "seat"},
        {"verdict": "MISMATCH", "grade": "G2", "label": False, "route": "mcp"},
        {"verdict": "INSUFFICIENT", "grade": "G3", "label": True, "route": "mcp"},
    ]
    out5 = os.path.join(work, "score5.json")
    rc5 = run(rows_file("rows5.json", rows_v5), out5)
    check("V5 rc", rc5 == 0, "rc=%s" % rc5)
    p5 = json.load(open(out5, encoding="utf-8"))
    check("V5 present+sorted", list(p5["per_route"]) == ["mcp", "seat"], str(list(p5["per_route"])))
    check(
        "V5 seat channel",
        p5["per_route"]["seat"]["rows"] == 2
        and p5["per_route"]["seat"]["agreement"] == 0.5
        and p5["per_route"]["seat"]["false_green"] == 1
        and p5["per_route"]["seat"]["refusal_rate"] == 0.0,
        json.dumps(p5["per_route"]["seat"]),
    )
    check(
        "V5 mcp channel",
        p5["per_route"]["mcp"]["rows"] == 2
        and p5["per_route"]["mcp"]["agreement"] == 1.0
        and p5["per_route"]["mcp"]["insufficient"] == 1
        and p5["per_route"]["mcp"]["refusal_rate"] == 0.5,
        json.dumps(p5["per_route"]["mcp"]),
    )
    check(
        "V5 global split sums",
        p5["summary"]["false_green"] == p5["per_route"]["seat"]["false_green"] + p5["per_route"]["mcp"]["false_green"]
        and p5["summary"]["agreement"] == 0.666667,
        json.dumps(p5["summary"]),
    )

    # V6 red faces: every malformed input is rc9, named, and writes no out.
    red_cases = [
        ("V6a unparseable", "{oops"),
        ("V6b non-object row", "[5]"),
        ("V6c label missing", '[{"verdict": "MATCH", "grade": "G1"}]'),
        ("V6d unknown verdict", '[{"verdict": "MAYBE", "grade": "G1", "label": true}]'),
        ("V6e null grade on judged", '[{"verdict": "MATCH", "grade": null, "label": true}]'),
        ("V6f label unparseable", '[{"verdict": "MATCH", "grade": "G1", "label": "maybe"}]'),
        ("V6g grade on seat-failed", '[{"verdict": "SEAT-FAILED", "grade": "G1", "label": true}]'),
        ("V6h bad route", '[{"verdict": "MATCH", "grade": "G1", "label": true, "route": 7}]'),
    ]
    for name, body in red_cases:
        path = os.path.join(work, name.split()[0].lower() + ".json")
        with open(path, "w", encoding="utf-8", newline="\n") as f:
            f.write(body)
        out = path + ".out"
        rc = run(path, out)
        check(name + " rc9", rc == 9, "rc=%s" % rc)
        check(name + " no out", not os.path.isfile(out))
    out_top = os.path.join(work, "top.json.out")
    top_path = os.path.join(work, "top.json")
    _write_rows(top_path, {"verdict": "MATCH"})  # top level object, not array
    rc_top = run(top_path, out_top)
    check("V6i non-array top rc9", rc_top == 9, "rc=%s" % rc_top)
    check("V6i no out", not os.path.isfile(out_top))

    # V7 usage face: --rows required unless --selftest, argparse exits rc2.
    for argv in ([], ["--out", os.path.join(work, "unused.json")]):
        try:
            main(list(argv))
            check("V7 usage %s" % (argv or ["<none>"]), False, "no SystemExit")
        except SystemExit as exc:
            check(
                "V7 usage %s" % (argv or ["<none>"]),
                exc.code == 2,
                "code=%s" % exc.code,
            )

    # ---- external anchor vectors (VA1-VA12) ----
    # All canned: injected openers / token readers / env resolvers, zero live
    # network, zero real subprocess, zero real sleep.

    class _CannedOpen:
        """urlopen stand-in serving canned run payloads or canned failures.
        failures: list of (HTTPError-like factory) entries consumed per call;
        each is (code, headers-dict).  Records every request's url + headers."""

        def __init__(self, payloads=None, failures=None, body_override=None):
            self.payloads = payloads or {}   # url-suffix -> python object
            self.failures = list(failures or [])
            self.body_override = body_override
            self.calls = []                  # (url, {lower-header: value})

        def __call__(self, req, timeout=None):
            headers = {k.lower(): v for k, v in (req.header_items() or [])}
            self.calls.append((req.full_url, headers))
            if self.failures:
                code, hdrs = self.failures.pop(0)
                raise urllib.error.HTTPError(req.full_url, code, "canned",
                                             dict(hdrs), None)
            for suffix, obj in sorted(self.payloads.items()):
                if req.full_url.endswith(suffix):
                    body = (
                        self.body_override(obj) if self.body_override is not None
                        else json.dumps(obj).encode("utf-8")
                    )
                    return _CannedResp(body)
            return _CannedResp(json.dumps({}).encode("utf-8"))

    class _CannedResp:
        def __init__(self, body):
            self._body = body

        def read(self):
            return self._body

        def __enter__(self):
            return self

        def __exit__(self, *exc):
            return False

    def canned_run_payload(run_id, conclusion, state="completed",
                           started="2026-12-13T00:00:00Z",
                           completed="2026-12-13T00:01:30Z"):
        return {"id": run_id, "name": "CI", "status": state,
                "conclusion": conclusion, "event": "push",
                "started_at": started, "completed_at": completed}

    def anchor_opts(open_, netrc_read=lambda path, machine="github.com": "TOK-CANNED",
                    env=None, git_origin=lambda: None, max_runs=DEFAULT_ANCHOR_MAX_RUNS):
        return {
            "source": ANCHOR_SOURCE_GH_ACTIONS,
            "repo": None,
            "netrc": "/canned/netrc",
            "timeout": 30,
            "retry_max": 3,
            "max_runs": max_runs,
            "env_get": (env or {}).get,
            "git_origin": git_origin,
            "netrc_read": netrc_read,
            "open": open_,
            "sleep": lambda s: slept.append(s),
        }

    slept = []
    rows_va = [
        {"verdict": "MATCH", "grade": "G1", "label": True, "run_id": "101"},
        {"verdict": "MATCH", "grade": "G1", "label": True, "run_id": 102},
        {"verdict": "MISMATCH", "grade": "G2", "label": False, "run_id": "103"},
        {"verdict": "MATCH", "grade": "G2", "label": True, "run_id": 104},
        {"verdict": "INSUFFICIENT", "grade": "G3", "label": True, "run_id": 105},
        {"verdict": "seat_failed", "grade": None, "label": False},
    ]

    # VA1 anchored happy path: the wired dimension (agreement) re-derived from
    # objective conclusions; the local-count sum identity pinned; provenance
    # fields pinned (repo via env, token via netrc source tag, endpoint).
    open1 = _CannedOpen(payloads={
        "/runs/101": canned_run_payload(101, "success"),
        "/runs/102": canned_run_payload(102, "failure"),
        "/runs/103": canned_run_payload(103, "success"),
        "/runs/104": canned_run_payload(104, "success"),
    })
    git_calls = []
    opts1 = anchor_opts(open1, env={"GITHUB_REPOSITORY": "o/r"},
                        git_origin=lambda: git_calls.append("called") or "unused")
    fva1 = rows_file("rows_va1.json", rows_va)
    outva1 = os.path.join(work, "score_va1.json")
    rcva1 = run(fva1, outva1, anchor=opts1)
    check("VA1 rc", rcva1 == 0, "rc=%s" % rcva1)
    pva1 = json.load(open(outva1, encoding="utf-8"))
    a1 = pva1["anchor"]
    check("VA1 anchored status", a1["status"] == "anchored" and a1["reason"] is None,
          json.dumps(a1, default=str)[:300])
    check(
        "VA1 provenance",
        a1["source"] == "gh-actions" and a1["family_version"] == 1
        and a1["repo"] == "o/r" and a1["repo_source"] == "env"
        and a1["endpoint"] == "https://api.github.com/repos/o/r/actions/runs/{run_id}"
        and a1["token_source"] == "netrc:github.com@/canned/netrc"
        and "TOK-CANNED" not in json.dumps(pva1),
        json.dumps({k: a1[k] for k in ("source", "repo", "repo_source", "endpoint", "token_source")}),
    )
    check(
        "VA1 wired dimension",
        a1["dimension"] == "agreement" and a1["agreement"] == 0.5
        and a1["counts"]["anchored_rows"] == 4 and a1["counts"]["agree"] == 2
        and a1["counts"]["false_green"] == 1 and a1["counts"]["false_cut"] == 1
        and a1["counts"]["rows_with_run_id"] == 5
        and a1["counts"]["non_decided_rows"] == 1
        and a1["counts"]["malformed_run_id_rows"] == 0
        and a1["counts"]["unjudgeable_rows"] == 0,
        json.dumps(a1["counts"]),
    )
    check(
        "VA1 sum identity",
        a1["counts"]["anchored_rows"] + a1["counts"]["unjudgeable_rows"]
        + a1["counts"]["malformed_run_id_rows"] + a1["counts"]["non_decided_rows"]
        == a1["counts"]["rows_with_run_id"],
        json.dumps(a1["counts"]),
    )
    check(
        "VA1 runs table",
        a1["api"]["runs_requested"] == 4 and a1["api"]["requests"] == 4
        and a1["runs"]["101"]["conclusion"] == "success"
        and a1["runs"]["101"]["objective_label"] is True
        and a1["runs"]["101"]["duration_seconds"] == 90
        and a1["runs"]["101"]["status"] == "completed"
        and a1["runs"]["102"]["objective_label"] is False,
        json.dumps(a1["api"]) + " | " + json.dumps(a1["runs"]),
    )
    check(
        "VA1 non-decided run never fetched",
        not any(url.endswith("/runs/105") for url, _ in open1.calls)
        and a1["runs"].get("105") is None,
        json.dumps([u for u, _ in open1.calls]),
    )
    check("VA1 git resolver never called (env hit first)", git_calls == [])
    check(
        "VA1 pure keys untouched",
        pva1["summary"] == p1["summary"] and pva1["counts"]["rows"] == c1["rows"],
        json.dumps(pva1["summary"]),
    )
    check(
        "VA1 anchor shape",
        set(a1) == {"source", "family_version", "repo", "repo_source",
                    "endpoint", "token_source", "status", "reason",
                    "dimension", "agreement", "counts", "api", "runs",
                    "notes"},
        json.dumps(sorted(a1)),
    )

    # VA2 API failure -> anchor-unavailable: rc stays 0, reason names the
    # status, agreement null, and the pure counts block byte-unchanged.
    open2 = _CannedOpen(failures=[(404, {})])
    outva2 = os.path.join(work, "score_va2.json")
    rcva2 = run(fva1, outva2, anchor=anchor_opts(open2, env={"GITHUB_REPOSITORY": "o/r"}))
    check("VA2 rc stays 0", rcva2 == 0, "rc=%s" % rcva2)
    pva2 = json.load(open(outva2, encoding="utf-8"))
    a2 = pva2["anchor"]
    check(
        "VA2 unavailable face",
        a2["status"] == "unavailable" and "404" in (a2["reason"] or "")
        and a2["agreement"] is None and a2["counts"]["anchored_rows"] is None
        and a2["counts"]["agree"] is None and a2["runs"] == {},
        json.dumps(a2, default=str)[:300],
    )
    check(
        "VA2 local counts stay real",
        a2["counts"]["rows_with_run_id"] == 5
        and a2["counts"]["malformed_run_id_rows"] == 0
        and a2["counts"]["non_decided_rows"] == 1,
        json.dumps(a2["counts"]),
    )
    check(
        "VA2 api counters honest",
        a2["api"]["requests"] == 1 and a2["api"]["backoffs"] == 0,
        json.dumps(a2["api"]),
    )
    outva2pure = os.path.join(work, "score_va2pure.json")
    run(fva1, outva2pure)   # same rows file, no anchor: the pure face
    pva2pure = json.load(open(outva2pure, encoding="utf-8"))
    check(
        "VA2 pure counts identical to the pure face",
        pva2["counts"] == pva2pure["counts"]
        and pva2["summary"] == pva2pure["summary"]
        and "anchor" not in pva2pure,
        json.dumps(pva2pure.get("anchor")),
    )

    # VA3 two-hop redirect: hop 1 (with token) 302 -> hop 2 (NO Authorization
    # header) 200; hops counted; the anchored result lands.
    signed = "https://signed.example/runs/101?sig=abc"
    open3 = _CannedOpen(
        body_override=lambda obj: json.dumps(obj).encode("utf-8"),
        payloads={"?sig=abc": canned_run_payload(101, "success")},
    )
    open3.failures = [(302, {"Location": signed})]
    outva3 = os.path.join(work, "score_va3.json")
    rcva3 = run(fva1, outva3, anchor=anchor_opts(open3, env={"GITHUB_REPOSITORY": "o/r"}))
    check("VA3 rc", rcva3 == 0, "rc=%s" % rcva3)
    pva3 = json.load(open(outva3, encoding="utf-8"))
    a3 = pva3["anchor"]
    check(
        "VA3 two-hop honored",
        a3["status"] == "anchored" and a3["api"]["redirect_hops"] == 1
        and a3["api"]["requests"] == 5 and a3["runs"]["101"]["judgeable"] is True,
        json.dumps(a3["api"]),
    )
    hop2 = [h for u, h in open3.calls if u == signed]
    check(
        "VA3 hop 2 carries no credentials",
        len(hop2) == 1 and "authorization" not in hop2[0],
        json.dumps(hop2),
    )

    # VA4 rate-limit backoff: 429 + Retry-After 0 honored through the
    # injected no-op sleep, then 200; backoff counted.
    open4 = _CannedOpen(
        payloads={"/runs/101": canned_run_payload(101, "success")},
        failures=[(429, {"Retry-After": "0"})],
    )
    slept.clear()
    outva4 = os.path.join(work, "score_va4.json")
    rcva4 = run(fva1, outva4, anchor=anchor_opts(open4, env={"GITHUB_REPOSITORY": "o/r"}))
    check("VA4 rc", rcva4 == 0, "rc=%s" % rcva4)
    pva4 = json.load(open(outva4, encoding="utf-8"))
    a4 = pva4["anchor"]
    check(
        "VA4 backoff honored",
        a4["status"] == "anchored" and a4["api"]["backoffs"] == 1
        and a4["api"]["requests"] == 5 and slept[:1] == [0.0],
        json.dumps({"api": a4["api"], "slept": slept}),
    )

    # VA5 unjudgeable conclusions are excluded BY NAME (not guessed): the
    # anchored denominator shrinks; agreement null at zero judgeable.
    open5 = _CannedOpen(payloads={
        "/runs/101": canned_run_payload(101, "skipped"),
        "/runs/102": canned_run_payload(102, None),
        "/runs/103": canned_run_payload(103, "neutral"),
        "/runs/104": canned_run_payload(104, "mystery-conclusion"),
    })
    outva5 = os.path.join(work, "score_va5.json")
    rcva5 = run(fva1, outva5, anchor=anchor_opts(open5, env={"GITHUB_REPOSITORY": "o/r"}))
    check("VA5 rc", rcva5 == 0, "rc=%s" % rcva5)
    pva5 = json.load(open(outva5, encoding="utf-8"))
    a5 = pva5["anchor"]
    check(
        "VA5 all unjudgeable -> null agreement",
        a5["status"] == "anchored" and a5["agreement"] is None
        and a5["counts"]["anchored_rows"] == 0
        and a5["counts"]["unjudgeable_rows"] == 4,
        json.dumps(a5["counts"]),
    )
    check(
        "VA5 every literal conclusion in notes",
        all(any(conc in n for n in a5["notes"])
            for conc in ("skipped", "neutral", "mystery-conclusion", "None")),
        json.dumps(a5["notes"]),
    )
    check(
        "VA5 runs marked unjudgeable",
        all(r["judgeable"] is False and r["objective_label"] is None
            for r in a5["runs"].values()),
        json.dumps(a5["runs"]),
    )

    # VA6 malformed run_id rows are excluded and named (input stays rc0: the
    # same rows file scores identically with and without a reachable anchor).
    rows_va6 = [
        {"verdict": "MATCH", "grade": "G1", "label": True, "run_id": ""},
        {"verdict": "MISMATCH", "grade": "G2", "label": False, "run_id": True},
        {"verdict": "MATCH", "grade": "G3", "label": True, "run_id": 0},
        {"verdict": "MATCH", "grade": "G1", "label": True, "run_id": 70007},
    ]
    open6 = _CannedOpen(payloads={
        "/runs/70007": canned_run_payload(70007, "failure"),
    })
    outva6 = os.path.join(work, "score_va6.json")
    rcva6 = run(rows_file("rows_va6.json", rows_va6), outva6,
                anchor=anchor_opts(open6, env={"GITHUB_REPOSITORY": "o/r"}))
    check("VA6 rc", rcva6 == 0, "rc=%s" % rcva6)
    pva6 = json.load(open(outva6, encoding="utf-8"))
    a6 = pva6["anchor"]
    check(
        "VA6 malformed named and excluded",
        a6["counts"]["malformed_run_id_rows"] == 3
        and a6["counts"]["anchored_rows"] == 1
        and a6["counts"]["agreement"] == 0.0
        and any("row 0" in n for n in a6["notes"])
        and any("row 1" in n for n in a6["notes"])
        and any("row 2" in n for n in a6["notes"]),
        json.dumps(a6["counts"]) + " | " + json.dumps(a6["notes"]),
    )
    check(
        "VA6 MATCH on objective-failure is anchored false_green",
        a6["counts"]["false_green"] == 1 and a6["agreement"] == 0.0,
        json.dumps(a6["counts"]),
    )

    # VA7 usage faces: unknown family value rc2; --anchor-source without
    # --rows rc2; the pure-path usage vector still rc2.
    try:
        main(["--anchor-source", "circleci", "--rows", fva1])
        check("VA7 unknown source", False, "no SystemExit")
    except SystemExit as exc:
        check("VA7 unknown source", exc.code == 2, "code=%s" % exc.code)
    try:
        main(["--anchor-source", "gh-actions"])
        check("VA7 missing rows", False, "no SystemExit")
    except SystemExit as exc:
        check("VA7 missing rows", exc.code == 2, "code=%s" % exc.code)
    try:
        main(["--anchor-source", "gh-actions", "--rows", fva1,
              "--anchor-retry-max", "-1"])
        check("VA7 negative retry", False, "no SystemExit")
    except SystemExit as exc:
        check("VA7 negative retry", exc.code == 2, "code=%s" % exc.code)

    # VA8 byte-determinism of the whole payload (score + anchor block) on
    # identical canned payloads across reruns.
    outva8a = os.path.join(work, "score_va8a.json")
    outva8b = os.path.join(work, "score_va8b.json")
    run(fva1, outva8a, anchor=anchor_opts(_CannedOpen(payloads={
        "/runs/101": canned_run_payload(101, "success"),
        "/runs/102": canned_run_payload(102, "failure"),
        "/runs/103": canned_run_payload(103, "success"),
        "/runs/104": canned_run_payload(104, "success"),
    }), env={"GITHUB_REPOSITORY": "o/r"}))
    run(fva1, outva8b, anchor=anchor_opts(_CannedOpen(payloads={
        "/runs/101": canned_run_payload(101, "success"),
        "/runs/102": canned_run_payload(102, "failure"),
        "/runs/103": canned_run_payload(103, "success"),
        "/runs/104": canned_run_payload(104, "success"),
    }), env={"GITHUB_REPOSITORY": "o/r"}))
    check("VA8 deterministic", open(outva8a, "rb").read() == open(outva8b, "rb").read())

    # VA9 --anchor-max-runs cap respected with a named note; un-fetched rows
    # land unjudgeable, requests stay at the cap.
    open9 = _CannedOpen(payloads={
        "/runs/101": canned_run_payload(101, "success"),
        "/runs/102": canned_run_payload(102, "success"),
    })
    outva9 = os.path.join(work, "score_va9.json")
    rcva9 = run(fva1, outva9, anchor=anchor_opts(open9, env={"GITHUB_REPOSITORY": "o/r"},
                                                max_runs=2))
    check("VA9 rc", rcva9 == 0, "rc=%s" % rcva9)
    pva9 = json.load(open(outva9, encoding="utf-8"))
    a9 = pva9["anchor"]
    check(
        "VA9 cap honored",
        a9["api"]["runs_requested"] == 2 and a9["api"]["runs_unfetched_cap"] == 2
        and a9["counts"]["unjudgeable_rows"] == 2
        and a9["counts"]["anchored_rows"] == 2
        and any("--anchor-max-runs 2" in n for n in a9["notes"]),
        json.dumps(a9["api"]) + " | " + json.dumps(a9["notes"]),
    )

    # VA10 zero run_id rows: nothing to anchor, wired dimension null (never a
    # fabricated 0.0), rc0, note present.
    outva10 = os.path.join(work, "score_va10.json")
    rcva10 = run(rows_file("rows_va10.json", rows_v1), outva10,
                 anchor=anchor_opts(_CannedOpen(), env={"GITHUB_REPOSITORY": "o/r"}))
    check("VA10 rc", rcva10 == 0, "rc=%s" % rcva10)
    a10 = json.load(open(outva10, encoding="utf-8"))["anchor"]
    check(
        "VA10 nothing to anchor",
        a10["counts"]["rows_with_run_id"] == 0 and a10["agreement"] is None
        and a10["api"]["runs_requested"] == 0
        and any("no rows carry run_id" in n for n in a10["notes"]),
        json.dumps(a10["counts"]) + " | " + json.dumps(a10["notes"]),
    )

    # VA11 repo-resolution failure lands unavailable (no env, no origin).
    outva11 = os.path.join(work, "score_va11.json")
    rcva11 = run(fva1, outva11, anchor=anchor_opts(_CannedOpen()))
    check("VA11 rc", rcva11 == 0, "rc=%s" % rcva11)
    a11 = json.load(open(outva11, encoding="utf-8"))["anchor"]
    check(
        "VA11 repo unresolved",
        a11["status"] == "unavailable" and a11["repo"] is None
        and "no repo resolved" in (a11["reason"] or ""),
        json.dumps(a11, default=str)[:300],
    )

    # VA12 netrc-token failure lands unavailable; the netrc parser pins both
    # frozen forms (single-line 6-column + multi-line) and the empty-token red.
    outva12 = os.path.join(work, "score_va12.json")
    rcva12 = run(
        fva1, outva12,
        anchor=anchor_opts(_CannedOpen(), env={"GITHUB_REPOSITORY": "o/r"},
                           netrc_read=lambda path, machine="github.com":
                           (_ for _ in ()).throw(AnchorError("netrc missing: %s" % path))),
    )
    check("VA12 rc", rcva12 == 0, "rc=%s" % rcva12)
    a12 = json.load(open(outva12, encoding="utf-8"))["anchor"]
    check(
        "VA12 token failure",
        a12["status"] == "unavailable" and "netrc missing" in (a12["reason"] or "")
        and a12["agreement"] is None,
        json.dumps(a12, default=str)[:300],
    )
    nf = os.path.join(work, "netrc")
    with open(nf, "w", encoding="utf-8") as fh:
        fh.write("machine example.com login x password y\n"
                 "machine github.com login seat password TOK-1234\n")
    check("VA12 single-line 6-column", netrc_token(nf) == "TOK-1234")
    nf2 = os.path.join(work, "netrc2")
    with open(nf2, "w", encoding="utf-8") as fh:
        fh.write("machine github.com\nlogin seat\npassword TOK-9\n")
    check("VA12 multi-line form", netrc_token(nf2) == "TOK-9")
    nf3 = os.path.join(work, "netrc3")
    with open(nf3, "w", encoding="utf-8") as fh:
        fh.write("machine example.com login x password y\n")
    try:
        netrc_token(nf3)
        check("VA12 no-entry red", False, "no AnchorError")
    except AnchorError as exc:
        check("VA12 no-entry red", "no machine github.com" in str(exc))
    check("VA12 token never echoed", "TOK" not in json.dumps(
        json.load(open(outva12, encoding="utf-8"))))

    # ---- audit-mode vectors (VA13/VA14, U2-3 --anchor-required) ----
    # Positive control: the same canned anchored payload passes the audit
    # gate at rc0.
    outva13 = os.path.join(work, "score_va13.json")
    opts13 = anchor_opts(_CannedOpen(payloads={
        "/runs/101": canned_run_payload(101, "success"),
        "/runs/102": canned_run_payload(102, "failure"),
        "/runs/103": canned_run_payload(103, "success"),
        "/runs/104": canned_run_payload(104, "success"),
    }), env={"GITHUB_REPOSITORY": "o/r"})
    opts13["required"] = True
    rcva13 = run(fva1, outva13, anchor=opts13)
    check("VA13 audit positive rc", rcva13 == 0, "rc=%s" % rcva13)
    a13 = json.load(open(outva13, encoding="utf-8"))["anchor"]
    check(
        "VA13 audit positive face",
        a13["status"] == "anchored" and a13["counts"]["anchored_rows"] == 4,
        json.dumps(a13["counts"]),
    )

    # Negative control 1: audit mode over an API failure lands rc5, the
    # reason is unavailable-named, and the out file still ships (audit data
    # never destroyed by the gate).
    open13b = _CannedOpen(failures=[(404, {})])
    outva13b = os.path.join(work, "score_va13b.json")
    opts13b = anchor_opts(open13b, env={"GITHUB_REPOSITORY": "o/r"})
    opts13b["required"] = True
    rcva13b = run(fva1, outva13b, anchor=opts13b)
    check("VA13 audit unavailable rc5", rcva13b == AUDIT_RED_EXIT,
          "rc=%s" % rcva13b)
    a13b = json.load(open(outva13b, encoding="utf-8"))["anchor"]
    check(
        "VA13 audit unavailable face",
        a13b["status"] == "unavailable" and "404" in (a13b["reason"] or ""),
        json.dumps(a13b, default=str)[:300],
    )
    check("VA13 audit unavailable out written",
          os.path.isfile(outva13b) and os.path.getsize(outva13b) > 0)

    # Negative control 2: audit mode over zero-anchored-rows lands rc5 - the
    # gate never touched a real run, so a self-check-green score cannot
    # pass; the default (flag absent) rerun of the same rows stays rc0.
    outva13c = os.path.join(work, "score_va13c.json")
    opts13c = anchor_opts(_CannedOpen(), env={"GITHUB_REPOSITORY": "o/r"})
    opts13c["required"] = True
    rcva13c = run(rows_file("rows_va13c.json", rows_v1), outva13c, anchor=opts13c)
    check("VA13 audit zero-rows rc5", rcva13c == AUDIT_RED_EXIT,
          "rc=%s" % rcva13c)
    a13c = json.load(open(outva13c, encoding="utf-8"))["anchor"]
    check(
        "VA13 audit zero-rows face",
        a13c["status"] == "anchored" and a13c["counts"]["anchored_rows"] == 0,
        json.dumps(a13c["counts"]),
    )
    outva13d = os.path.join(work, "score_va13d.json")
    rcva13d = run(rows_file("rows_va13d.json", rows_v1), outva13d,
                  anchor=anchor_opts(_CannedOpen(), env={"GITHUB_REPOSITORY": "o/r"}))
    check("VA13 default unchanged rc0", rcva13d == 0, "rc=%s" % rcva13d)

    # VA14 usage: --anchor-required without --anchor-source rc2.
    try:
        main(["--anchor-required", "--rows", fva1])
        check("VA14 missing source", False, "no SystemExit")
    except SystemExit as exc:
        check("VA14 missing source", exc.code == 2, "code=%s" % exc.code)

    print("prm_score selftest:", "PASS" if ok else "RED")
    return 0 if ok else 1


def main(argv=None):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    parser = argparse.ArgumentParser(description="PRM calibration scorer face")
    parser.add_argument("--rows", help="rows json array file (required unless --selftest)")
    parser.add_argument("--out", help="additionally write the score json to this path")
    parser.add_argument("--selftest", action="store_true", help="run the frozen vector group in-process and exit")
    parser.add_argument(
        "--anchor-source",
        choices=list(ANCHOR_SOURCES),
        help="external-anchor option family: re-check the wired dimension "
             "(agreement) against the named objective source and document "
             "provenance in an additive `anchor` block; family member v1: "
             "'gh-actions' (this repository's GitHub Actions runs API); "
             "requires --rows; on API failure the anchor reports "
             "anchor-unavailable (rc stays 0, no number invented)",
    )
    parser.add_argument(
        "--anchor-repo",
        help="OWNER/REPO for --anchor-source gh-actions (default resolution "
             "order: this flag, then GITHUB_REPOSITORY, then `git remote "
             "get-url origin` parsed)",
    )
    parser.add_argument(
        "--netrc",
        help="netrc path holding the machine github.com password token "
             "(default ~/.netrc); the token value is never echoed",
    )
    parser.add_argument(
        "--anchor-timeout",
        type=int,
        default=DEFAULT_ANCHOR_TIMEOUT,
        help="per-request seconds for the anchor GET (default 30)",
    )
    parser.add_argument(
        "--anchor-retry-max",
        type=int,
        default=DEFAULT_ANCHOR_RETRY_MAX,
        help="403/429/5xx backoff retry cap (default 3; exponential base 2s; "
             "a Retry-After second count is honored)",
    )
    parser.add_argument(
        "--anchor-max-runs",
        type=int,
        default=DEFAULT_ANCHOR_MAX_RUNS,
        help="distinct-run request cap per score run (default 50; over-cap "
             "runs are named in anchor.notes, never fetched silently)",
    )
    parser.add_argument(
        "--anchor-required",
        action="store_true",
        help="controlled-audit mode for CI/release gates: an anchor that is "
             "unavailable, or anchored with zero consumable rows, answers "
             "rc%d with the reason on stderr (the score+anchor payload is "
             "still written); requires --anchor-source; default without the "
             "flag is unchanged (unavailable stays data at rc0)" % AUDIT_RED_EXIT,
    )
    args = parser.parse_args(argv)
    if args.selftest:
        return _selftest()
    if not args.rows:
        parser.error("--rows is required unless --selftest")
    anchor = None
    if args.anchor_source:
        if args.anchor_retry_max < 0:
            parser.error("--anchor-retry-max must be >= 0")
        if args.anchor_timeout <= 0:
            parser.error("--anchor-timeout must be > 0")
        if args.anchor_max_runs < 1:
            parser.error("--anchor-max-runs must be >= 1")
        anchor = {
            "source": args.anchor_source,
            "repo": args.anchor_repo,
            "netrc": args.netrc,
            "timeout": args.anchor_timeout,
            "retry_max": args.anchor_retry_max,
            "max_runs": args.anchor_max_runs,
            "required": bool(args.anchor_required),
        }
    elif args.anchor_required:
        parser.error("--anchor-required requires --anchor-source (the audit "
                     "mode upgrades an anchor family, it does not mint one)")
    return run(args.rows, args.out, anchor=anchor)


if __name__ == "__main__":
    sys.exit(main())
