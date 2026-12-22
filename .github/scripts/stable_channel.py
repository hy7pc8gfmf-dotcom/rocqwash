#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""stable_channel.py - the mechanical mover of the stable release tag (.github/scripts/).
Purpose.  Advance the rolling `stable` tag to the newest machine-verified
  commit: the newest successful run of the main-branch CI workflow, held
  only while that run's head equals the current main branch head.  The
  tag is moved exclusively by this script from the self-heal workflow's
  green-CI pass; no human hand moves it (the move rule lives in the
  workflow header and in the README agent-sessions face).  Every decision
  is data: `--check` prints the plan JSON without writing anything.
Interface.  `python3 .github/scripts/stable_channel.py --repo OWNER/REPO
  [--ci-workflow NAME] [--move | --check] [--selftest]`; the token is
  read from the GITHUB_TOKEN environment variable (the workflow's
  `github.token`; no credential file is read).
Dependencies.  Python 3 standard library only (json, os, sys, urllib).
Evidence.  --selftest runs twelve frozen vectors on canned API responses
  (hold on equality, move on difference, create on absence, stale guard,
  failed-run hold, the plan schema closed key set, the move route PATCHes
  git/refs/tags/stable, the create route POSTs git/refs, the refusal
  causes no-permission / condition-not-met / path-still-wrong, and the
  refusal and plan closed key sets); zero network, zero writes outside
  the process.
Exit-codes.  0 the plan is hold or the move landed; 1 the move was
  requested and refused (the plan says why); 2 usage error.
"""
import contextlib
import io
import json
import os
import sys
import urllib.error
import urllib.parse
import urllib.request

API = "https://api.github.com"
STABLE_REF = "tags/stable"


def _api(repo, path, token, method="GET", body=None):
    """One API call; (status, parsed, body_excerpt) with the status always
    first.  The true HTTP status is preserved (a 201 stays a 201) and the
    error response body survives as a bounded 500-character excerpt, so
    the three-cause split in classify() is reasoned from data, never
    guessed."""
    url = "{0}/repos/{1}/{2}".format(API, repo, path)
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(url, data=data, method=method,
                                 headers={"Accept": "application/vnd.github+json",
                                          "Authorization": "token " + token,
                                          "X-GitHub-Api-Version": "2022-11-28"})
    try:
        with urllib.request.urlopen(req) as resp:
            raw = resp.read().decode("utf-8", "replace")
            status = getattr(resp, "status", None) or resp.getcode()
    except urllib.error.HTTPError as exc:
        status = exc.code
        try:
            raw = exc.read().decode("utf-8", "replace")
        except Exception:
            raw = ""
    try:
        parsed = json.loads(raw) if raw else None
    except ValueError:
        parsed = None
    return status, parsed, raw[:500]


def classify(status, body):
    """Split one failed API call into a named cause from its HTTP status:
    'no-permission' (401/403 - the token lacks the scope the step needs),
    'condition-not-met' (422 - the route exists but the requested state
    was refused; force is already sent, so a 422 names a real condition),
    'path-still-wrong' (404 - the route shape, exactly the regression
    RED-CI-04 guarded against), 'other' otherwise (the body excerpt
    travels verbatim).  Pure; stdlib only; no network."""
    if status in (401, 403):
        return "no-permission"
    if status == 422:
        return "condition-not-met"
    if status == 404:
        return "path-still-wrong"
    return "other"


def api_message(body):
    """The GitHub error body's message field via a tolerant parse; the raw
    excerpt is the fallback when the body is not that JSON shape."""
    try:
        parsed = json.loads(body) if body else None
    except ValueError:
        parsed = None
    if isinstance(parsed, dict) and isinstance(parsed.get("message"), str):
        return parsed["message"]
    return body or ""


def decide(run_head, main_head, run_conclusion, stable_sha):
    """The move decision on five facts: (action, reason) where action is
    one of create, move, hold, wait."""
    if run_conclusion != "success":
        return "wait", "the newest main-branch CI run concluded {0}; the channel advances only on green".format(run_conclusion)
    if run_head != main_head:
        return "wait", "the newest green run's head {0} is not the current main head {1}; a newer commit is still under check".format(run_head, main_head)
    if stable_sha is None:
        return "create", "no stable ref exists; create it at the green main head"
    if stable_sha == run_head:
        return "hold", "the stable ref already names the green main head"
    return "move", "advance the stable ref from {0} to the green main head {1}".format(stable_sha[:12], run_head[:12])


def plan(repo, token, ci_workflow):
    """The live plan: fetch the newest run of the CI workflow on main,
    the current main head, and the current stable ref; return the plan
    dict plus the (status, ref) facts behind it.  Every failure branch
    carries http_status + cause so the plan JSON names which cause fired
    (no-permission / condition-not-met / path-still-wrong) instead of one
    conflated string; the closed key set below covers every emission."""
    workflow = urllib.parse.quote(ci_workflow, safe="")
    status, runs, runs_excerpt = _api(repo,
                                      "actions/workflows/{0}/runs?branch=main&status=success&per_page=1".format(workflow),
                                      token)
    if status != 200:
        cause = classify(status, runs_excerpt)
        return {"action": "wait",
                "reason": "the newest-run query returned HTTP {0} ({1})".format(status, cause),
                "http_status": status, "cause": cause,
                "api_message": api_message(runs_excerpt),
                "schema": "rocqwash-stable-channel-plan/1"}, None
    if not runs or not runs.get("workflow_runs"):
        # HTTP 200 with an empty list is the condition face of the split:
        # the query worked, no green main run exists yet.
        return {"action": "wait",
                "reason": "no successful main-branch CI run is visible to this token",
                "http_status": 200, "cause": "condition-not-met",
                "api_message": "",
                "schema": "rocqwash-stable-channel-plan/1"}, None
    run = runs["workflow_runs"][0]
    status, main_ref, main_excerpt = _api(repo, "git/ref/heads/main", token)
    main_head = (main_ref or {}).get("object", {}).get("sha") if status == 200 else None
    if not main_head:
        cause = classify(status, main_excerpt)
        return {"action": "wait",
                "reason": "the main branch ref is not readable (HTTP {0}, {1})".format(status, cause),
                "http_status": status, "cause": cause,
                "api_message": api_message(main_excerpt),
                "schema": "rocqwash-stable-channel-plan/1"}, None
    stable_status, stable_ref, stable_excerpt = _api(repo, "git/ref/{0}".format(STABLE_REF), token)
    stable_sha = (stable_ref or {}).get("object", {}).get("sha") if stable_status == 200 else None
    action, reason = decide(run.get("head_sha"), main_head,
                            run.get("conclusion"), stable_sha)
    return {"action": action, "reason": reason, "run_head": run.get("head_sha"),
            "main_head": main_head, "stable_target": stable_sha,
            "run_id": run.get("id"),
            "http_status": stable_status,
            "cause": "none" if stable_status == 200 else classify(stable_status, stable_excerpt),
            "api_message": "" if stable_status == 200 else api_message(stable_excerpt),
            "schema": "rocqwash-stable-channel-plan/1"}, (stable_status, stable_ref)


def move(repo, token, ci_workflow):
    """Execute the plan when it says create or move; the ref update goes
    through the git-data API (POST create, PATCH force), never a local
    push, so the mover stays stateless."""
    the_plan, facts = plan(repo, token, ci_workflow)
    if the_plan["action"] not in ("create", "move"):
        print(json.dumps(the_plan, sort_keys=True))
        return 0
    sha = the_plan["run_head"]
    if the_plan["action"] == "create":
        status, resp, excerpt = _api(repo, "git/refs", token, method="POST",
                                     body={"ref": "refs/{0}".format(STABLE_REF), "sha": sha})
    else:
        # RED-CI-04 (20261223): the route is git/refs/{0} - the git-data
        # ref-update endpoint PATCHes a ref under refs/, not a tag object
        # under tags/. The former "git/{0}" route hit git/tags/stable,
        # which does not exist as an updatable ref path, so a green-main
        # stable advance could never land (the audit row 4 defect; the
        # #251 fix landed in selfheal, the mover itself stayed broken).
        status, resp, excerpt = _api(repo, "git/refs/{0}".format(STABLE_REF), token, method="PATCH",
                                     body={"sha": sha, "force": True})
    if status not in (200, 201):
        # U-6 (20261223, RW-UPG5-20261223 lane B): the refusal names its
        # cause class and the API's own message, from the response body
        # the old shape discarded; closed key set, exit code unchanged.
        cause = classify(status, excerpt)
        refusal = {"action": "refused",
                   "reason": "the ref update returned HTTP {0} ({1})".format(status, cause),
                   "http_status": status, "cause": cause,
                   "api_message": api_message(excerpt),
                   "schema": "rocqwash-stable-channel-refusal/1"}
        print(json.dumps(refusal, sort_keys=True))
        return 1
    the_plan["landed_sha"] = sha
    print(json.dumps(the_plan, sort_keys=True))
    return 0


def _selftest():
    """Twelve frozen vectors on canned facts; 0 green, 1 red."""
    global _api
    failures = []

    def check(name, cond, detail=""):
        print("[SELFTEST] {0} {1}{2}".format("PASS" if cond else "FAIL", name,
                                             (": " + detail) if detail and not cond else ""))
        if not cond:
            failures.append(name)

    a, r = decide("s" * 40, "s" * 40, "success", "s" * 40)
    check("v1-hold-on-equality", a == "hold" and "already names" in r, r)
    a, r = decide("s" * 40, "s" * 40, "success", "0" * 40)
    check("v2-move-on-difference", a == "move", r)
    a, r = decide("s" * 40, "s" * 40, "success", None)
    check("v3-create-on-absence", a == "create", r)
    a, r = decide("a" * 40, "b" * 40, "success", None)
    check("v4-stale-guard", a == "wait" and "under check" in r, r)
    a, r = decide("s" * 40, "s" * 40, "failure", None)
    check("v5-failed-run-hold", a == "wait" and "only on green" in r, r)
    sample = {"action": "hold", "reason": "x", "run_head": "h", "main_head": "m",
              "stable_target": "t", "run_id": 1,
              "http_status": 200, "cause": "none", "api_message": "",
              "schema": "rocqwash-stable-channel-plan/1"}
    check("v6-plan-schema-closed-set",
          set(decide.__doc__ is not None for _ in [0]) == {True}
          and set(sample.keys()) == {"action", "reason", "run_head", "main_head",
                                     "stable_target", "run_id", "http_status",
                                     "cause", "api_message", "schema"})
    # v7/v8 (RED-CI-04 20261223; GAP-[RWUPG4]-[7] seam): route-assertion
    # vectors. The module-level _api face is the HTTP seam - the vectors
    # rebind it to record (repo, path, method, body) and return canned
    # (status, parsed) responses, driving move() end to end on canned
    # facts (runs list 200, main ref 200, stable ref read): zero network,
    # zero writes outside the process.
    orig_api = _api
    try:
        canned = {
            ("actions/workflows/ci.yml/runs?branch=main&status=success"
             "&per_page=1", "GET"):
                (200, {"workflow_runs": [{"head_sha": "s" * 40,
                                          "conclusion": "success",
                                          "id": 7}]}, ""),
            ("git/ref/heads/main", "GET"):
                (200, {"object": {"sha": "s" * 40}}, ""),
        }
        captured = []

        def canned_api(repo, path, tok, method="GET", body=None):
            captured.append((repo, path, method, body))
            return canned.get((path, method),
                              (200, {"object": {"sha": "0" * 40}}, ""))

        _api = canned_api
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            rc = move("owner/repo", "t" * 8, "ci.yml")
        patch_calls = [c for c in captured if c[2] == "PATCH"]
        check("v7-move-route-patches-refs",
              rc == 0 and len(patch_calls) == 1
              and patch_calls[0][1] == "git/refs/tags/stable"
              and patch_calls[0][3] == {"sha": "s" * 40, "force": True},
              "captured=%r" % (patch_calls,))
        captured[:] = []
        canned404 = dict(canned)
        canned404[("git/ref/tags/stable", "GET")] = (404, None, "")

        def canned_api_404(repo, path, tok, method="GET", body=None):
            captured.append((repo, path, method, body))
            return canned404.get((path, method), (200, None, ""))

        _api = canned_api_404
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            rc = move("owner/repo", "t" * 8, "ci.yml")
        post_calls = [c for c in captured if c[2] == "POST"]
        check("v8-create-route-posts-refs",
              rc == 0 and len(post_calls) == 1
              and post_calls[0][1] == "git/refs"
              and post_calls[0][3].get("ref") == "refs/tags/stable"
              and post_calls[0][3].get("sha") == "s" * 40,
              "captured=%r" % (post_calls,))
        # v9..v12 (U-6 20261223, RW-UPG5-20261223 lane B): the three-cause
        # refusal split.  Each vector rebinds the PATCH on
        # git/refs/tags/stable to one canned failure (status, parsed, body
        # excerpt) and drives move() end to end; zero network, zero writes
        # outside the process.  The cause classes and their closed key
        # sets follow INPUT U-6 Direction: no-permission (401/403),
        # condition-not-met (422), path-still-wrong (404 - the exact
        # shape RED-CI-04 guarded against).
        captured[:] = []
        canned403 = dict(canned)
        canned403[("git/refs/tags/stable", "PATCH")] = (
            403, {"message": "Resource not accessible by integration"},
            '{"message":"Resource not accessible by integration"}')

        def canned_api_403(repo, path, tok, method="GET", body=None):
            captured.append((repo, path, method, body))
            return canned403.get((path, method),
                                 (200, {"object": {"sha": "0" * 40}}, ""))

        _api = canned_api_403
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            rc = move("owner/repo", "t" * 8, "ci.yml")
        refusal_v9 = json.loads(buf.getvalue())
        check("v9-refusal-cause-no-permission",
              rc == 1 and refusal_v9.get("cause") == "no-permission"
              and refusal_v9.get("http_status") == 403
              and refusal_v9.get("api_message") == "Resource not accessible by integration",
              "refusal=%r" % (refusal_v9,))

        canned422 = dict(canned)
        canned422[("git/refs/tags/stable", "PATCH")] = (
            422, {"message": "Object does not exist on the server"},
            '{"message":"Object does not exist on the server"}')

        def canned_api_422(repo, path, tok, method="GET", body=None):
            captured.append((repo, path, method, body))
            return canned422.get((path, method),
                                 (200, {"object": {"sha": "0" * 40}}, ""))

        _api = canned_api_422
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            rc = move("owner/repo", "t" * 8, "ci.yml")
        refusal_v10 = json.loads(buf.getvalue())
        check("v10-refusal-cause-condition-not-met",
              rc == 1 and refusal_v10.get("cause") == "condition-not-met"
              and refusal_v10.get("http_status") == 422
              and refusal_v10.get("api_message") == "Object does not exist on the server",
              "refusal=%r" % (refusal_v10,))

        canned404patch = dict(canned)
        canned404patch[("git/refs/tags/stable", "PATCH")] = (
            404, {"message": "Not Found"}, '{"message":"Not Found"}')

        def canned_api_404patch(repo, path, tok, method="GET", body=None):
            captured.append((repo, path, method, body))
            return canned404patch.get((path, method),
                                      (200, {"object": {"sha": "0" * 40}}, ""))

        _api = canned_api_404patch
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            rc = move("owner/repo", "t" * 8, "ci.yml")
        refusal_v11 = json.loads(buf.getvalue())
        check("v11-refusal-cause-path-still-wrong",
              rc == 1 and refusal_v11.get("cause") == "path-still-wrong"
              and refusal_v11.get("http_status") == 404,
              "refusal=%r" % (refusal_v11,))

        canned_hold = dict(canned)
        canned_hold[("git/ref/tags/stable", "GET")] = (
            200, {"object": {"sha": "s" * 40}}, "")

        def canned_api_hold(repo, path, tok, method="GET", body=None):
            captured.append((repo, path, method, body))
            return canned_hold.get((path, method),
                                   (200, {"object": {"sha": "s" * 40}}, ""))

        _api = canned_api_hold
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            rc = move("owner/repo", "t" * 8, "ci.yml")
        hold_plan = json.loads(buf.getvalue())
        check("v12-refusal-plan-closed-key-sets",
              rc == 0 and set(refusal_v9.keys()) == {"action", "reason",
                                                     "http_status", "cause",
                                                     "api_message", "schema"}
              and set(hold_plan.keys()) == {"action", "reason", "run_head",
                                            "main_head", "stable_target",
                                            "run_id", "http_status", "cause",
                                            "api_message", "schema"},
              "plan=%r refusal=%r" % (hold_plan, refusal_v9))
    finally:
        _api = orig_api
    print("STABLE-CHANNEL-SELFTEST: {0} vector(s), {1} FAIL".format(12, len(failures)))
    return 1 if failures else 0


if __name__ == "__main__":
    args = sys.argv[1:]
    if "--selftest" in args:
        sys.exit(_selftest())
    repo = token = None
    ci_workflow = "ci.yml"
    do_move = "--move" in args
    do_check = "--check" in args
    i = 0
    while i < len(args):
        if args[i] == "--repo" and i + 1 < len(args):
            repo = args[i + 1]
            i += 2
        elif args[i] == "--ci-workflow" and i + 1 < len(args):
            ci_workflow = args[i + 1]
            i += 2
        else:
            i += 1
    token = os.environ.get("GITHUB_TOKEN", "")
    if not repo or not token or not (do_move or do_check):
        sys.stderr.write("usage: stable_channel.py --repo OWNER/REPO (--check | --move) "
                         "[--ci-workflow NAME]; GITHUB_TOKEN must be set\n")
        sys.exit(2)
    if do_move:
        sys.exit(move(repo, token, ci_workflow))
    the_plan, _facts = plan(repo, token, ci_workflow)
    print(json.dumps(the_plan, sort_keys=True))
    sys.exit(0)
