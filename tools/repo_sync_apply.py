#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""repo_sync_apply.py - repository alignment executor: check / apply / verify
(rocqwash tools/).
Purpose.  One controlled alignment walk of the working repository against its
  remote main.  Three modes over one face:
  check   - net-gated measurement: `git fetch` (origin, with the
            https://ghproxy.net/ reroute as the fallback transport for
            https://github.com/ remotes exactly per the pushci convention),
            then the offset object {current, latest, behind, newFaces} where
            newFaces is the roster delta of the latest tree's
            tools/mcp_server.py TOOL_SPECS against docs/VERSIONS.json.  Any
            network failure answers the typed {updated: false,
            reason: NET-BLOCKED} object with zero side effects - a failed
            alignment check never mutates the repository.
  apply   - the controlled landing, behind the server-side elicitation gate
            (identifierParam target_sha, the verbatim sha the caller expects
            to land on).  Three pre-refusals, each typed and zero side
            effect: DIVERGED (a fast-forward is impossible - the local HEAD
            is not an ancestor of the fetched tip), DIRTY-TREE (uncommitted
            changes - this face never stashes and never force-pulls), and
            NET-BLOCKED (the fetch leg failed).  Then `git pull --ff-only`,
            then the credential gate: `bash tests/run_tests.sh` in the
            repository root, bounded by env
            ROCWASH_SYNC_TEST_TIMEOUT (default 900 s).  Gate green answers
            {updated: true, sha, restartRequired: true, selftest: PASS,
            note}.  Gate red or gate timeout rolls the tree back to the
            original sha with `git reset --hard <original sha>` and answers
            the typed {updated: false, reason: CREDENTIAL-RED |
            CREDENTIAL-TIMEOUT, rolled_back: true}.  A gate runner that
            cannot be launched (no bash resolves from PATH or the git
            installation root) never masquerades as a red: it is the typed
            CREDENTIAL-GATE-UNAVAILABLE refusal with the same rollback - a
            distinct fact the host must fix, never a guessed verdict.  A
            post-pull head that
            disagrees with a caller-supplied --target-sha is the typed
            TARGET-SHA-MISMATCH refusal with the same rollback.  Every
            outcome lands one append-only JSONL fact line at env
            ROCWASH_APPLY_LOG (default docs/alignment-log.jsonl under the
            repository, lazily created; the file is working data, never a
            commit artifact).
  verify  - the post-restart re-verification: `python -I tools/mcp_server.py
            --selftest` plus `python -I tools/count_guard.py --repo .`,
            both local, answering {selftest, count_guard, healthy}.
Interface.  `python -I tools/repo_sync_apply.py --mode check|apply|verify
  [--repo DIR] [--target-sha SHA] [--json OUT] | --selftest`.  Exit codes:
  0 measured (every check/apply/verify outcome is data, including
  NET-BLOCKED and the rolled-back refusals); 2 usage error (unknown flag);
  9 not measurable (not a git work tree, or the roster anchor file is
  unreadable - the stderr reason names which).  --selftest runs the seven
  frozen vectors on private temporary git fixtures: the two check states,
  the NET-BLOCKED typed form, the two apply pre-refusals (diverged, dirty),
  and the two credential-gate legs (red with rollback, green with landing);
  zero real network (the fixtures fetch over local filesystem paths), zero
  writes outside the temporary directory.
Dependencies.  Python 3 standard library only; `git` and `bash` must be on
  PATH; every network leg is behind the face-level ROCQWASH_MCP_ALLOW_NET
  gate when served over MCP (the CLI keeps the same net-gated convention:
  the check and apply fetch legs are the network faces, verify and
  --selftest are offline).
"""
import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time

SCHEMA = "rocqwash-repo-sync-apply/1"
ORIGIN_REF = "refs/remotes/origin/main"
GHPROXY_PREFIX = "https://ghproxy.net/"
GHPROXY_HOST = "https://github.com/"
GIT_TIMEOUT_S = 120
TEST_TIMEOUT_ENV = "ROCWASH_SYNC_TEST_TIMEOUT"
TEST_TIMEOUT_DEFAULT_S = 900
APPLY_LOG_ENV = "ROCWASH_APPLY_LOG"
APPLY_LOG_PARTS = ("docs", "alignment-log.jsonl")
# Git tree paths are forward-slash faces, never os.sep faces.
ROSTER_REL = "tools/mcp_server.py"
VERSIONS_REL = os.path.join("docs", "VERSIONS.json")
MODES = ("check", "apply", "verify")


def _now_iso():
    """One UTC ISO-8601 timestamp to the second."""
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def _git(repo, *args):
    """One local git call; (stdout strip, "") on success, (None, stderr) on
    any failure - a missing git executable and a git error are the same
    honest None to the caller."""
    try:
        completed = subprocess.run(
            ["git", "-C", repo] + list(args),
            stdin=subprocess.DEVNULL,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            timeout=GIT_TIMEOUT_S,
            check=False,
        )
    except (OSError, subprocess.TimeoutExpired) as exc:
        return None, "git call failed to run: {0}".format(exc)
    if completed.returncode != 0:
        return None, completed.stderr.decode("utf-8", "replace").strip()
    return completed.stdout.decode("utf-8", "replace").strip(), ""


def _run_child(args, cwd, timeout_s):
    """One bounded child process with captured streams; returns
    (returncode, stdout, stderr, timed_out) - a missing executable is the
    honest (None, ...) with the OSError named on stderr."""
    try:
        completed = subprocess.run(
            list(args), cwd=cwd, stdin=subprocess.DEVNULL,
            stdout=subprocess.PIPE, stderr=subprocess.PIPE,
            timeout=timeout_s, check=False)
    except subprocess.TimeoutExpired as exc:
        out = (exc.stdout or b"").decode("utf-8", "replace")
        err = (exc.stderr or b"").decode("utf-8", "replace")
        return None, out, err, True
    except OSError as exc:
        return None, "", "child failed to start: {0}".format(exc), False
    out = completed.stdout.decode("utf-8", "replace")
    err = completed.stderr.decode("utf-8", "replace")
    return completed.returncode, out, err, False


def _test_timeout_s():
    """The credential-gate budget: env ROCWASH_SYNC_TEST_TIMEOUT, default
    900 s; a malformed value fails loudly (ValueError to the caller)."""
    raw = os.environ.get(TEST_TIMEOUT_ENV, "")
    if not raw:
        return TEST_TIMEOUT_DEFAULT_S
    return int(raw)


def _resolve_bash():
    """The credential-gate runner: `bash` from PATH first; then derived from
    the git executable's installation root (the Git-for-Windows layouts
    <root>/bin/bash.exe and <root>/usr/bin/bash.exe, the legacy
    <root>/Git/bin/bash.exe) - a derived candidate, never a hardcoded
    machine path.  None when nothing resolves (the caller answers the typed
    CREDENTIAL-GATE-UNAVAILABLE refusal)."""
    resolved = shutil.which("bash")
    if resolved:
        return resolved
    git_exe = shutil.which("git")
    if not git_exe:
        return None
    root = os.path.dirname(os.path.dirname(os.path.abspath(git_exe)))
    for candidate in (os.path.join(root, "bin", "bash.exe"),
                      os.path.join(root, "usr", "bin", "bash.exe"),
                      os.path.join(root, "Git", "bin", "bash.exe"),
                      os.path.join(root, "bin", "bash")):
        if os.path.isfile(candidate):
            return candidate
    return None


def _roster_names(text):
    """The roster: the `name` string constants of the TOOL_SPECS assignment
    of one mcp_server.py source text, in registration order (the same AST
    face the count guard's R3 reads; fixture literals elsewhere in the file
    are never counted)."""
    import ast
    names = []
    for node in ast.walk(ast.parse(text)):
        targets = getattr(node, "targets", None) or (
            [node.target] if hasattr(node, "target") else [])
        if not any(isinstance(t, ast.Name) and t.id == "TOOL_SPECS"
                   for t in targets):
            continue
        value = getattr(node, "value", None)
        if not isinstance(value, ast.List):
            continue
        for item in value.elts:
            if not isinstance(item, ast.Dict):
                continue
            for key, val in zip(item.keys, item.values):
                if (isinstance(key, ast.Constant) and key.value == "name"
                        and isinstance(val, ast.Constant)
                        and isinstance(val.value, str)):
                    names.append(val.value)
        break
    return names
def _versions_anchor(repo):
    """The roster anchor record from docs/VERSIONS.json: (roster list,
    anchor sha, "") or (None, None, reason) when the file is absent or
    shapeless - the delta face names the reason, never a guessed roster."""
    path = os.path.join(repo, *VERSIONS_REL.split("/"))
    if not os.path.isfile(path):
        return None, None, "roster anchor file missing: {0}".format(
            VERSIONS_REL)
    try:
        with open(path, encoding="utf-8") as handle:
            data = json.load(handle)
    except ValueError as exc:
        return None, None, "roster anchor file unreadable: {0} ({1})".format(
            VERSIONS_REL, exc)
    roster = data.get("roster")
    if not isinstance(roster, list):
        return None, None, ("roster anchor file carries no roster list: {0}"
                            .format(VERSIONS_REL))
    return [str(n) for n in roster], data.get("latest_sha"), ""


def _fetch(repo):
    """The network leg: `git fetch origin`, with the ghproxy reroute as the
    fallback for https://github.com/ origin shapes (the pushci convention).
    Returns "" on success or the typed failure reason."""
    out, err = _git(repo, "fetch", "origin")
    if out is not None:
        return ""
    url, uerr = _git(repo, "remote", "get-url", "origin")
    if url is None or not url.strip().startswith(GHPROXY_HOST):
        return "git fetch origin failed: {0}".format(err or uerr or url)
    rerouted = GHPROXY_PREFIX + url.strip()
    out2, err2 = _git(repo, "fetch", rerouted,
                       "+refs/heads/main:{0}".format(ORIGIN_REF))
    if out2 is None:
        return ("git fetch origin failed ({0}); ghproxy reroute failed too: "
                "{1}".format(err, err2))
    return ""


def _check(repo):
    """The check object: the offset against the fetched tip plus the
    roster delta of the latest tree against docs/VERSIONS.json.  A network
    failure is the typed NET-BLOCKED object; a local shape failure is
    (None, reason)."""
    head, err = _git(repo, "rev-parse", "HEAD")
    if head is None:
        return None, ("not measurable: git rev-parse HEAD failed at {0} "
                      "({1}) - the path is not a git work tree"
                      .format(repo, err or "no output"))
    fetch_err = _fetch(repo)
    if fetch_err:
        return {"updated": False, "reason": "NET-BLOCKED",
                "detail": fetch_err, "mode": "check"}, ""
    latest, lerr = _git(repo, "rev-parse", "--verify", ORIGIN_REF)
    if latest is None:
        return None, ("not measurable: {0} does not resolve after the "
                      "fetch ({1})".format(ORIGIN_REF, lerr or "unresolved"))
    behind_s, berr = _git(repo, "rev-list", "--count",
                          "HEAD..{0}".format(ORIGIN_REF))
    if behind_s is None:
        return None, "not measurable: the behind count failed ({0})".format(
            berr or behind_s)
    behind = int(behind_s)
    new_faces, delta_basis = [], ""
    roster, _, derr = _versions_anchor(repo)
    if roster is None:
        delta_basis = derr
    else:
        tip_text, terr = _git(repo, "show", "{0}:{1}".format(
            ORIGIN_REF, ROSTER_REL))
        if tip_text is None:
            delta_basis = ("the latest tree carries no readable {0} ({1})"
                           .format(ROSTER_REL, terr))
        else:
            tip_names = _roster_names(tip_text)
            new_faces = [n for n in tip_names if n not in set(roster)]
            delta_basis = ("the {0} word-face roster of {1}:{2} against the "
                           "docs/VERSIONS.json roster list".format(
                               len(tip_names), ORIGIN_REF, ROSTER_REL))
    return {
        "schema": SCHEMA,
        "mode": "check",
        "repo": os.path.abspath(repo),
        "current": head,
        "latest": latest,
        "behind": behind,
        "newFaces": new_faces,
        "newFacesBasis": delta_basis,
        "updated": behind > 0,
    }, ""


def _apply_log(repo, record):
    """One append-only JSONL fact line per apply outcome: env
    ROCWASH_APPLY_LOG redirects, default docs/alignment-log.jsonl under the
    repository, lazily created.  A failed audit write is reported on stderr
    and never changes the outcome."""
    override = os.environ.get(APPLY_LOG_ENV, "")
    path = override if override else os.path.join(repo, *APPLY_LOG_PARTS)
    line = json.dumps(record, ensure_ascii=False, sort_keys=True)
    try:
        parent = os.path.dirname(path)
        if parent:
            os.makedirs(parent, exist_ok=True)
        with open(path, "a", encoding="utf-8") as handle:
            handle.write(line + "\n")
    except OSError as exc:
        sys.stderr.write("apply audit write failed at {0}: {1}\n".format(
            path, exc))


def _apply(repo, target_sha):
    """The controlled landing: the three typed pre-refusals, the ff-only
    pull, the credential gate, the rollback-on-red.  Returns
    (result dict, "") or (None, reason) for local shape failures."""
    head, err = _git(repo, "rev-parse", "HEAD")
    if head is None:
        return None, ("not measurable: git rev-parse HEAD failed at {0} "
                      "({1}) - the path is not a git work tree"
                      .format(repo, err or "no output"))
    started = time.time()

    def finish(result, outcome):
        """One audit line per outcome, then the result to the caller."""
        _apply_log(repo, {
            "ts": _now_iso(),
            "schema": SCHEMA,
            "mode": "apply",
            "from_sha": head,
            "target_sha": target_sha or "",
            "outcome": outcome,
            "reason": result.get("reason", ""),
            "updated": result.get("updated", False),
            "rolled_back": result.get("rolled_back", False),
            "duration_s": round(time.time() - started, 3),
        })
        return result, ""

    # Pre-refusal 1: dirty tree (never stash, never force-pull).
    status, serr = _git(repo, "status", "--porcelain")
    if status is None:
        return None, "not measurable: git status failed ({0})".format(
            serr or status)
    if status.strip():
        return finish({"updated": False, "reason": "DIRTY-TREE",
                       "detail": "the working tree carries uncommitted "
                                 "changes; this face never stashes and "
                                 "never force-pulls",
                       "rolled_back": False, "mode": "apply",
                       "schema": SCHEMA, "from_sha": head}, "refused-dirty")

    # The network leg: the fetch backs both the divergence check and the
    # pull; a failure here is the typed NET-BLOCKED refusal, zero side
    # effects.
    fetch_err = _fetch(repo)
    if fetch_err:
        return finish({"updated": False, "reason": "NET-BLOCKED",
                       "detail": fetch_err, "rolled_back": False,
                       "mode": "apply", "schema": SCHEMA,
                       "from_sha": head}, "refused-net-blocked")

    # Pre-refusal 2: diverged (ff-only impossible).
    ancestor, aerr = _git(repo, "merge-base", "--is-ancestor", "HEAD",
                          ORIGIN_REF)
    if ancestor is None:
        return finish({"updated": False, "reason": "DIVERGED",
                       "detail": ("fast-forward impossible: HEAD is not an "
                                  "ancestor of {0} ({1})"
                                  .format(ORIGIN_REF, aerr)),
                       "rolled_back": False, "mode": "apply",
                       "schema": SCHEMA, "from_sha": head}, "refused-diverged")

    # The landing: pull --ff-only.
    pull_out, perr = _git(repo, "pull", "--ff-only", "origin", "main")
    if pull_out is None:
        return finish({"updated": False, "reason": "PULL-FAILED",
                       "detail": perr, "rolled_back": False,
                       "mode": "apply", "schema": SCHEMA,
                       "from_sha": head}, "pull-failed")
    landed, lerr = _git(repo, "rev-parse", "HEAD")
    if landed is None:
        return None, ("not measurable: post-pull rev-parse failed ({0})"
                      .format(lerr or landed))

    # The caller-confirmed identifier: a landed head that disagrees with a
    # caller-supplied target sha is refused with the same rollback law.
    if target_sha and landed != target_sha:
        _git(repo, "reset", "--hard", head)
        return finish({"updated": False, "reason": "TARGET-SHA-MISMATCH",
                       "detail": ("the landed head {0} disagrees with the "
                                  "confirmed target sha {1}; rolled back"
                                  .format(landed, target_sha)),
                       "rolled_back": True, "mode": "apply",
                       "schema": SCHEMA, "from_sha": head},
                      "refused-target-mismatch")

    # The credential gate: bash tests/run_tests.sh, bounded.  The bash
    # executable is resolved explicitly (PATH first, then the git
    # installation root); an unresolvable runner is its own typed fact,
    # never collapsed into a red answer.
    timeout_s = _test_timeout_s()
    gate_path = os.path.join("tests", "run_tests.sh")
    bash_exe = _resolve_bash()
    if bash_exe is None:
        _git(repo, "reset", "--hard", head)
        return finish({"updated": False, "reason": "CREDENTIAL-GATE-UNAVAILABLE",
                       "detail": ("no bash executable resolves (PATH and the "
                                  "git installation root were searched); the "
                                  "credential gate never ran; rolled back to "
                                  "{0}".format(head)),
                       "rolled_back": True, "test_rc": None,
                       "mode": "apply", "schema": SCHEMA,
                       "from_sha": head}, "gate-unavailable")
    rc, gate_out, gate_err, timed_out = _run_child(
        [bash_exe, gate_path], repo, timeout_s)
    if timed_out:
        _git(repo, "reset", "--hard", head)
        return finish({"updated": False, "reason": "CREDENTIAL-TIMEOUT",
                       "detail": ("the credential gate exceeded its {0} s "
                                  "budget ({1}={2}); rolled back"
                                  .format(timeout_s, TEST_TIMEOUT_ENV,
                                          timeout_s)),
                       "rolled_back": True, "mode": "apply",
                       "schema": SCHEMA, "from_sha": head},
                      "gate-timeout")
    if rc != 0:
        _git(repo, "reset", "--hard", head)
        return finish({"updated": False, "reason": "CREDENTIAL-RED",
                       "detail": ("the credential gate answered rc {0}; "
                                  "rolled back to {1}".format(rc, head)),
                       "rolled_back": True, "test_rc": rc,
                       "mode": "apply", "schema": SCHEMA,
                       "from_sha": head}, "gate-red")
    return finish({"updated": True, "reason": "", "sha": landed,
                   "restartRequired": True, "selftest": "PASS",
                   "test_rc": 0,
                   "note": "existing faces serve new code immediately; "
                           "new faces/schema need server restart",
                   "mode": "apply", "schema": SCHEMA,
                   "from_sha": head}, "landed")


def _verify(repo):
    """The post-restart re-verification: the server selftest plus the count
    guard, both local, zero network.  Every field is data; a child that
    cannot start is the honest fail face, never a guessed green."""
    server_path = os.path.join("tools", "mcp_server.py")
    rc1, out1, err1, to1 = _run_child(
        [sys.executable, "-I", server_path, "--selftest"], repo, 600)
    guard_path = os.path.join("tools", "count_guard.py")
    rc2, out2, err2, to2 = _run_child(
        [sys.executable, "-I", guard_path, "--repo", "."], repo, 300)
    tail1 = " ".join(out1.strip().splitlines()[-1:]) if out1.strip() else ""
    tail2 = " ".join(out2.strip().splitlines()[-1:]) if out2.strip() else ""
    return {
        "schema": SCHEMA,
        "mode": "verify",
        "repo": os.path.abspath(repo),
        "selftest": {
            "rc": rc1, "timed_out": to1,
            "tail": tail1 or (err1.strip().splitlines() or [""])[-1],
        },
        "count_guard": {
            "rc": rc2, "timed_out": to2,
            "tail": tail2 or (err2.strip().splitlines() or [""])[-1],
        },
        "healthy": (rc1 == 0 and not to1 and rc2 == 0 and not to2),
    }, ""


# ---- the seven frozen selftest vectors ----

def _fixture(source_root, name):
    """A private temporary fixture directory under one caller-made root."""
    path = os.path.join(source_root, name)
    os.makedirs(path)
    return path


def _gitrun(args, cwd):
    """One fixture git call; (rc, stdout, stderr)."""
    completed = subprocess.run(args, cwd=cwd, stdin=subprocess.DEVNULL,
                               stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                               timeout=GIT_TIMEOUT_S, check=False)
    return (completed.returncode, completed.stdout.decode("utf-8",
                                                          "replace"),
            completed.stderr.decode("utf-8", "replace"))


def _init_main(path):
    """git init with an explicit main branch, version-tolerant."""
    rc, _, _ = _gitrun(["git", "init", "-q"], path)
    if rc != 0:
        return rc
    return _gitrun(["git", "symbolic-ref", "HEAD", "refs/heads/main"],
                   path)[0]


def _commit_file(path, name, text, message):
    """One file write + add + commit on the fixture (parent directories
    created on demand)."""
    full = os.path.join(path, name)
    parent = os.path.dirname(full)
    if parent:
        os.makedirs(parent, exist_ok=True)
    with open(full, "w", encoding="utf-8", newline="\n") as handle:
        handle.write(text)
    _gitrun(["git", "add", name], path)
    return _gitrun(["git", "-c", "user.email=t@local", "-c", "user.name=t",
                    "commit", "-q", "-m", message], path)


FAKE_ROSTER_V1 = ['alpha_face', 'beta_face']
FAKE_ROSTER_V2 = ['alpha_face', 'beta_face', 'gamma_face']


def _mcp_fake(names):
    """A minimal word-face mcp_server.py stand-in for the roster extraction."""
    body = ",\n".join('        {{\n            "name": "{}",\n'
                      '            "kind": "cli",\n        }}'.format(n)
                      for n in names)
    return ("TOOL_SPECS = [\n" + body + "\n]\n")


def _selftest():
    """Seven frozen vectors on private temporary fixtures; 0 green, 1 red."""
    failures = []

    def check(name, cond, detail=""):
        print("[SELFTEST] {0} {1}{2}".format("PASS" if cond else "FAIL", name,
                                             (": " + detail) if detail and not cond else ""))
        if not cond:
            failures.append(name)

    saved_apply_log = os.environ.get(APPLY_LOG_ENV)
    root = tempfile.mkdtemp(prefix="repo-sync-apply-selftest-")
    try:
        # The shared fixture: one bare origin, one work clone, a word-face
        # roster stand-in, and a VERSIONS.json anchor at the v1 roster.
        origin = _fixture(root, "origin")
        _gitrun(["git", "init", "-q", "--bare"], origin)
        _gitrun(["git", "symbolic-ref", "HEAD", "refs/heads/main"], origin)
        work = _fixture(root, "work")
        _init_main(work)
        _gitrun(["git", "remote", "add", "origin", origin], work)
        os.makedirs(os.path.join(work, "docs"))
        os.makedirs(os.path.join(work, "tools"))
        _commit_file(work, "tools/mcp_server.py", _mcp_fake(FAKE_ROSTER_V1),
                     "roster v1")
        _commit_file(work, "docs/VERSIONS.json", json.dumps({
            "schema": "rocqwash-versions/1",
            "roster": ["alpha_face", "beta_face"],
            "latest_sha": "",
        }, sort_keys=True), "versions anchor")
        _gitrun(["git", "push", "-q", "-u", "origin", "main"], work)
        base_sha, _ = _git(work, "rev-parse", "HEAD")

        # The audit log is pinned at a temporary path for every apply leg.
        log_path = os.path.join(root, "apply-log.jsonl")

        # V1 check up-to-date: behind 0, newFaces empty against the anchor.
        report, reason = _check(work)
        check("v1-check-up-to-date",
              bool(report) and report.get("behind") == 0
              and report.get("updated") is False
              and report.get("newFaces") == [], reason)

        # V2 check behind + newFaces delta: origin advances by a commit
        # whose roster stand-in carries one new face; the delta face names
        # it against the VERSIONS.json anchor.
        advance = _fixture(root, "advance")
        _init_main(advance)
        _gitrun(["git", "remote", "add", "origin", origin], advance)
        _gitrun(["git", "fetch", "-q", "origin"], advance)
        _gitrun(["git", "reset", "-q", "--hard", "origin/main"], advance)
        _commit_file(advance, "tools/mcp_server.py",
                     _mcp_fake(FAKE_ROSTER_V2), "roster v2 +gamma_face")
        _gitrun(["git", "push", "-q", "origin", "main"], advance)
        report, reason = _check(work)
        check("v2-check-behind-newfaces",
              bool(report) and report.get("behind") == 1
              and report.get("updated") is True
              and report.get("newFaces") == ["gamma_face"], reason)

        # V3 NET-BLOCKED typed form: an origin URL whose fetch fails and
        # whose shape admits no ghproxy reroute; the typed object comes
        # back and the work tree keeps its HEAD (zero side effects).
        dead = _fixture(root, "dead")
        _gitrun(["git", "clone", "-q", "--no-hardlinks", origin, dead],
                root)
        _gitrun(["git", "remote", "set-url", "origin",
                 "/nonexistent-selftest-origin.git"], dead)
        head_before, _ = _git(dead, "rev-parse", "HEAD")
        report, reason = _check(dead)
        check("v3-net-blocked",
              bool(report) and report.get("updated") is False
              and report.get("reason") == "NET-BLOCKED"
              and head_before == (_git(dead, "rev-parse", "HEAD")[0]),
              reason)

        # V4 apply pre-refusal diverged: a local commit past the fetched
        # tip makes ff-only impossible; the refusal is typed and HEAD is
        # untouched.
        _gitrun(["git", "reset", "-q", "--hard", "origin/main"], work)
        base_sha, _ = _git(work, "rev-parse", "HEAD")
        _commit_file(work, "local.txt", "local work\n", "local commit")
        report, reason = _apply(work, "")
        check("v4-apply-diverged",
              bool(report) and report.get("reason") == "DIVERGED"
              and report.get("updated") is False
              and _git(work, "rev-parse", "HEAD")[0]
              != (_git(work, "rev-parse", "--verify", ORIGIN_REF)[0] or ""),
              reason)

        # V5 apply pre-refusal dirty: an uncommitted file stops the walk
        # before any mutation.
        _gitrun(["git", "reset", "-q", "--hard", "origin/main"], work)
        _gitrun(["git", "clean", "-qfd"], work)
        with open(os.path.join(work, "dirty.txt"), "w") as handle:
            handle.write("uncommitted\n")
        report, reason = _apply(work, "")
        check("v5-apply-dirty",
              bool(report) and report.get("reason") == "DIRTY-TREE"
              and report.get("updated") is False, reason)
        _gitrun(["git", "clean", "-qfd"], work)

        # V6 credential-gate red with rollback: the landing pull succeeds,
        # the fixture gate answers rc 1, and the tree lands back on the
        # pre-apply sha with the typed CREDENTIAL-RED face.
        _commit_file(work, "tests/run_tests.sh", "#!/usr/bin/env bash\n"
                     "exit 1\n", "red gate")
        _gitrun(["git", "push", "-q", "origin", "main"], work)
        _gitrun(["git", "reset", "-q", "--hard", "HEAD~1"], work)
        os.environ[APPLY_LOG_ENV] = log_path
        report, reason = _apply(work, "")
        head_after, _ = _git(work, "rev-parse", "HEAD")
        check("v6-apply-credential-red-rollback",
              bool(report) and report.get("reason") == "CREDENTIAL-RED"
              and report.get("rolled_back") is True
              and report.get("updated") is False
              and report.get("test_rc") == 1
              and head_after == base_sha,
              "{0} base={1} after={2} report={3}".format(
                  reason or "", base_sha, head_after,
                  json.dumps(report, sort_keys=True)[:200] if report
                  else None))

        # V7 credential-gate green with landing: the fixture gate answers
        # rc 0, the pull lands, the result carries the new sha with
        # restartRequired and the selftest PASS note; the audit log carries
        # both fact lines at the pinned temporary path.
        _gitrun(["git", "reset", "-q", "--hard", "origin/main"], work)
        _commit_file(work, "tests/run_tests.sh", "#!/usr/bin/env bash\n"
                     "exit 0\n", "green gate")
        _gitrun(["git", "push", "-q", "origin", "main"], work)
        _gitrun(["git", "reset", "-q", "--hard", "HEAD~1"], work)
        target, _ = _git(work, "rev-parse", "--verify", ORIGIN_REF)
        report, reason = _apply(work, target)
        landed_ok = bool(report) and report.get("updated") is True \
            and report.get("sha") == target \
            and report.get("restartRequired") is True \
            and report.get("selftest") == "PASS" \
            and report.get("test_rc") == 0 \
            and "new faces/schema need server restart" in report.get("note", "")
        log_lines = []
        if os.path.isfile(log_path):
            with open(log_path, encoding="utf-8") as handle:
                log_lines = [json.loads(ln) for ln in handle
                             if ln.strip()]
        outcomes = sorted(rec.get("outcome", "") for rec in log_lines)
        check("v7-apply-credential-green-landing", landed_ok
              and len(log_lines) >= 2
              and outcomes == ["gate-red", "landed"],
              reason + " log=" + str(outcomes))
    finally:
        if saved_apply_log is None:
            os.environ.pop(APPLY_LOG_ENV, None)
        else:
            os.environ[APPLY_LOG_ENV] = saved_apply_log
        shutil.rmtree(root, ignore_errors=True)

    print("REPO-SYNC-APPLY-SELFTEST: {0} vector(s), {1} FAIL".format(
        7, len(failures)))
    return 1 if failures else 0


def main():
    if "--selftest" in sys.argv:
        sys.exit(_selftest())
    parser = argparse.ArgumentParser(
        prog="repo_sync_apply",
        description="Repository alignment executor (schema " + SCHEMA
                    + "; check is the net-gated offset+delta measurement, "
                      "apply the elicitation-gated ff-only landing with the "
                      "credential gate and rollback, verify the post-restart "
                      "selftest+count_guard re-verification)")
    parser.add_argument("--mode", required=True, choices=list(MODES),
                        help="check | apply | verify")
    parser.add_argument("--repo", default=".",
                        help="repository root to align (default: the working "
                             "directory)")
    parser.add_argument("--target-sha", default=None, dest="target_sha",
                        help="apply only: the caller-confirmed sha the walk "
                             "is expected to land on (the elicitation "
                             "identifier over MCP); a disagreeing landed "
                             "head rolls back")
    parser.add_argument("--json", default=None, metavar="OUT",
                        help="write the result JSON object to this path")
    args = parser.parse_args()
    repo = args.repo
    if args.mode == "check":
        result, reason = _check(repo)
    elif args.mode == "apply":
        result, reason = _apply(repo, args.target_sha)
    else:
        result, reason = _verify(repo)
    if result is None:
        sys.stderr.write(reason + "\n")
        sys.exit(9)
    text = json.dumps(result, ensure_ascii=False, sort_keys=True)
    if args.json:
        with open(args.json, "w", encoding="utf-8") as handle:
            handle.write(text + "\n")
    else:
        print(text)
    sys.exit(0)


if __name__ == "__main__":
    main()
