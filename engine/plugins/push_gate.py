#!/usr/bin/env python3
"""push_gate - single-flight push serialization gate for the coordination system.

Law (user-confirmed 20261212): cross-lane push races are arbitrated HERE - a push
window must be claimed before any push to a shared remote, and concurrent claims
fail loud naming the holder. PR flows are NOT an exemption (fullrepair-20261213
item 3): a feature-branch push destined for a PR claims the same gate with the
explicit window form --ref-kind pr; skipping the gate because "it is only a PR
push" is a silent bypass and forbidden. The ref kind is recorded in the lock and
the journal row, and verify rejects a kind mismatch (claim branch, push pr =>
rc=3, never a silent pass). The kind is metadata plus verify enforcement, not a
concurrency partition: one live window per remote across both kinds (loosening
that is a protocol change owned by the docs lane).

Protocol (append-only ledger + machine-local lock; local git plumbing only,
zero network):
  claim   --lane L --head H --ref-kind branch|pr [--remote R] [--repo DIR]
          append push-claim row + atomically create the lock (O_CREAT|O_EXCL);
          rc=3 names the holder when another lane holds a live claim
  release --lane L [--remote R] [--repo DIR]
          append release row + remove own lock
  verify  --lane L --head H --ref-kind branch|pr [--remote R] [--repo DIR]
          rc=0 when this lane holds the live claim for this remote, head and
          ref kind; rc=3 otherwise
  selftest                    frozen vectors (lifecycle / multi-clone / ttl /
                              corrupt-lock rc=4 / worktree gitdir / pr kind)

State: docs/push-ledger.jsonl (append-only rows) + ONE machine-local lock file
keyed by the resolved remote URL (fullrepair-20261213 item 2):

  <tempdir>/rwf-push-gate-<sha256(remote-url)[:16]>.lock
  body {"lane","head","ts","gate_ver","remote","ref_kind","repo","gitdir",
        "host","pid"}

so every clone on the same machine that pushes to the same remote URL contends
on the same lock file - multi-clone mutual visibility, which the old per-clone
`.git/rwf-push-claim` lock could never provide. Boundary, stated honestly: the
tempdir arbitrates same-machine same-user clones; different URL spellings of
one remote are not unified; cross-machine races need push_gate_distributed.
The real gitdir is resolved with `git rev-parse --git-dir`, so a worktree
(whose .git is a file pointer, which used to crash makedirs) resolves through
the gitfile to the true git dir; the lock no longer lives under .git at all.
v0.1 locks left in an old .git/ are orphaned by design (TTL-bounded litter),
never read.

Rows (PRM-feedback-compatible envelope, now carrying remote + ref_kind):
{"kind":"push-claim|push-release|push-claim-stale-released","lane","head",
 "ts","gate_ver","note","remote","ref_kind"}

Exit codes: 0 ok; 1 selftest fail; 2 usage; 3 rejected (output names the
holder); 4 lock unreadable or malformed - holder undeterminable, fail loud,
never a guess (fullrepair-20261213 item 2); 5 git plumbing failure. Claim TTL
default 1800s (stale claims auto-release with a journal note - crash recovery,
禁硬凑).

Pure stdlib + exactly two local git calls (remote get-url, rev-parse
--git-dir). ASCII filenames. English faces.
"""
import argparse
import hashlib
import json
import os
import shutil
import socket
import subprocess
import sys
import tempfile
import time

GATE_VER = "push-gate-v0.2"
TTL_SECONDS = 1800
REF_KINDS = ("branch", "pr")
ROW_KEYS = ("gate_ver", "head", "kind", "lane", "note", "ref_kind", "remote", "ts")
ROW_KINDS = ("push-claim", "push-release", "push-claim-stale-released")


class GateError(Exception):
    """Fail-loud protocol error carrying its own exit code."""

    def __init__(self, rc, message):
        super().__init__(message)
        self.rc = rc


def _sha(t: str) -> str:
    return hashlib.sha256(t.encode("utf-8")).hexdigest()


def _git(args, cwd=None):
    """One local, capture-only git call (the gate itself does no network)."""
    exe = shutil.which("git")
    if exe is None:
        raise GateError(5, "git executable not found on PATH")
    proc = subprocess.run([exe] + args, cwd=cwd, stdout=subprocess.PIPE,
                          stderr=subprocess.PIPE, encoding="utf-8",
                          errors="replace")
    return proc.returncode, proc.stdout, proc.stderr


def _gitdir(repo: str) -> str:
    """True git dir via `git rev-parse --git-dir`.

    A worktree's `.git` is a file pointer ("gitdir: ..."); resolving through it
    is the fullrepair-20261213 item 2 fix - the gate never makedirs into a
    `.git` file path again, and the lock body can name the real git dir.
    """
    rc, out, err = _git(["rev-parse", "--git-dir"], cwd=repo)
    if rc != 0 or not out.strip():
        raise GateError(5, "git rev-parse --git-dir failed in %s: %s"
                        % (repo, err.strip()))
    gd = out.strip().replace("\\", "/")
    if not os.path.isabs(gd):
        gd = os.path.abspath(os.path.join(repo, gd))
    return gd


def _remote_url(repo: str, remote: str) -> str:
    """Resolve --remote (a configured remote name, a URL, or a local path)."""
    rc, out, _ = _git(["remote", "get-url", remote], cwd=repo)
    if rc == 0 and out.strip():
        return out.strip().rstrip("/")
    looks_like_url = ("://" in remote or os.path.isabs(remote)
                      or remote.replace("\\", "/").endswith(".git")
                      or os.path.exists(remote))
    if looks_like_url:
        return remote.replace("\\", "/").rstrip("/")
    raise GateError(5, "remote %r not known to repo %s - pass --remote as a "
                       "URL/path or configure it (git remote add)" % (remote, repo))


def _ledger_path(repo: str) -> str:
    return os.path.join(repo, "docs", "push-ledger.jsonl")


def _lock_path(remote_url: str) -> str:
    """Lock keyed by the remote URL in the machine-shared tempdir - clones of
    the same remote on one host mutually see one lock (multi-clone 互见)."""
    return os.path.join(tempfile.gettempdir(),
                        "rwf-push-gate-%s.lock" % _sha(remote_url)[:16])


def _append_row(repo: str, row: dict) -> None:
    path = _ledger_path(repo)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    full = {"gate_ver": GATE_VER, "head": "", "kind": "", "lane": "",
            "note": "", "ref_kind": "", "remote": "", "ts": time.time()}
    full.update(row)
    line = json.dumps(full, ensure_ascii=False, sort_keys=True)
    with open(path, "a", encoding="utf-8", newline="\n") as fh:  # JSONL law v0.6
        fh.write(line + "\n")


def _read_lock(lock_path: str):
    """Read the lock file; unreadable/malformed => GateError(4).

    fullrepair-20261213 item 2: the old bare-except-then-treat-as-absent let a
    corrupt lock be silently bulldozed by the next claim. Now the gate fails
    loud: the holder cannot be judged, so no lane may guess - inspect and
    remove by hand or wait out the TTL.
    """
    if not os.path.exists(lock_path):
        return None
    try:
        with open(lock_path, encoding="utf-8") as fh:
            d = json.load(fh)
    except (OSError, ValueError) as exc:
        raise GateError(4, "push-gate lock %s unreadable (%s) - holder "
                           "undeterminable, no guess; inspect and remove by "
                           "hand or wait out the TTL" % (lock_path, exc))
    if (not isinstance(d, dict) or not isinstance(d.get("lane"), str)
            or isinstance(d.get("lane"), bool)
            or not isinstance(d.get("ts"), (int, float))
            or isinstance(d.get("ts"), bool)):
        raise GateError(4, "push-gate lock %s malformed (lane/ts missing or "
                           "non-scalar) - holder undeterminable, no guess; "
                           "inspect and remove by hand or wait out the TTL"
                           % lock_path)
    return d


def _lock_body(lane, head, url, ref_kind, repo, gitdir):
    return {"lane": lane, "head": head, "ts": time.time(),
            "gate_ver": GATE_VER, "remote": url, "ref_kind": ref_kind,
            "repo": os.path.abspath(repo), "gitdir": gitdir,
            "host": socket.gethostname(), "pid": os.getpid()}


def _create_lock_atomic(lock_path, lane, head, url, ref_kind, repo, gitdir):
    """fullrepair-20261213 item 2: O_CREAT|O_EXCL create - the atomic claim
    primitive. False = file already exists (the loser re-judges the winner
    through _read_lock instead of bulldozing it)."""
    body = json.dumps(_lock_body(lane, head, url, ref_kind, repo, gitdir),
                      ensure_ascii=False, sort_keys=True)
    try:
        fd = os.open(lock_path, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
    except FileExistsError:
        return False
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(body)
    except OSError:
        try:
            os.remove(lock_path)
        except OSError:
            pass
        raise GateError(5, "lock body write failed at %s - partial lock "
                           "removed, no half-owned window" % lock_path)
    return True


def _write_lock(lock_path, lane, head, url, ref_kind, repo, gitdir):
    """Rewrite an own lock body (same-lane renewal; holder of record already)."""
    with open(lock_path, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(_lock_body(lane, head, url, ref_kind, repo, gitdir), fh)


def _clear_lock(lock_path: str) -> None:
    try:
        os.remove(lock_path)
    except FileNotFoundError:
        pass


def _check_ref_kind(ref_kind):
    if ref_kind not in REF_KINDS:
        raise GateError(2, "ref kind %r invalid - must be one of %s (the "
                           "claim form is explicit; PR pushes are not an "
                           "exemption)" % (ref_kind, "|".join(REF_KINDS)))


def _reject_msg(lock, url, age):
    return ("PUSH-GATE: claim rejected - lane %s holds a live claim on %s "
            "(%s window, %.0fs old)"
            % (lock.get("lane"), url, lock.get("ref_kind") or "unknown-kind",
               max(age, 0.0)))


def cmd_claim(repo: str, lane: str, head: str, ref_kind: str, remote: str) -> int:
    _check_ref_kind(ref_kind)
    url = _remote_url(repo, remote)
    gitdir = _gitdir(repo)
    lock_path = _lock_path(url)
    lock = _read_lock(lock_path)  # corrupt lock => rc=4, fail loud
    if lock is not None:
        age = time.time() - float(lock["ts"])
        if age >= TTL_SECONDS:
            _append_row(repo, {"kind": "push-claim-stale-released",
                               "lane": str(lock.get("lane", "")),
                               "head": str(lock.get("head", "")),
                               "remote": url,
                               "ref_kind": str(lock.get("ref_kind", "")),
                               "note": "TTL %.0fs exceeded - auto-released" % age})
            _clear_lock(lock_path)
            lock = None
        elif lock.get("lane") != lane:
            print(_reject_msg(lock, url, age))
            return 3
        # own live lock: fall through - the atomic create below loses O_EXCL
        # and the re-judge turns it into a renewal
    if _create_lock_atomic(lock_path, lane, head, url, ref_kind, repo, gitdir):
        _append_row(repo, {"kind": "push-claim", "lane": lane, "head": head,
                           "remote": url, "ref_kind": ref_kind, "note": ""})
        print("PUSH-GATE: claim granted lane=%s head=%s ref_kind=%s remote=%s"
              % (lane, head, ref_kind, url))
        return 0
    # Lost the atomic create race: re-judge the winner (still fail-loud on an
    # unreadable lock - _read_lock raises rc=4).
    lock = _read_lock(lock_path)
    age = time.time() - float(lock["ts"])
    if lock.get("lane") == lane and age < TTL_SECONDS:
        _write_lock(lock_path, lane, head, url, ref_kind, repo, gitdir)
        _append_row(repo, {"kind": "push-claim", "lane": lane, "head": head,
                           "remote": url, "ref_kind": ref_kind,
                           "note": "renewed"})
        print("PUSH-GATE: claim granted lane=%s head=%s ref_kind=%s remote=%s "
              "note=renewed" % (lane, head, ref_kind, url))
        return 0
    if lock.get("lane") != lane and age < TTL_SECONDS:
        print(_reject_msg(lock, url, age))
        return 3
    raise GateError(5, "push-gate lock contention anomaly at %s - concurrent "
                       "writer with a stale view; inspect by hand" % lock_path)


def cmd_release(repo: str, lane: str, remote: str) -> int:
    url = _remote_url(repo, remote)
    lock_path = _lock_path(url)
    lock = _read_lock(lock_path)  # corrupt lock => rc=4, cannot judge ownership
    if lock is not None and lock.get("lane") != lane:
        print("PUSH-GATE: release rejected - lock on %s held by lane %s"
              % (url, lock.get("lane")))
        return 3
    ref_kind = str(lock.get("ref_kind", "")) if lock else ""
    _clear_lock(lock_path)
    _append_row(repo, {"kind": "push-release", "lane": lane, "head": "",
                       "remote": url, "ref_kind": ref_kind, "note": ""})
    print("PUSH-GATE: released lane=%s remote=%s" % (lane, url))
    return 0


def cmd_verify(repo: str, lane: str, head: str, ref_kind: str, remote: str) -> int:
    _check_ref_kind(ref_kind)
    url = _remote_url(repo, remote)
    lock = _read_lock(_lock_path(url))
    if not lock or lock.get("lane") != lane:
        print("PUSH-GATE: verify failed - no live claim for lane %s on %s"
              % (lane, url))
        return 3
    if lock.get("ref_kind") != ref_kind:
        print("PUSH-GATE: verify failed - claim is a %s window, verify asked "
              "for %s (PR pushes claim explicitly: --ref-kind pr; no silent "
              "bypass)" % (lock.get("ref_kind"), ref_kind))
        return 3
    if lock.get("head") != head:
        print("PUSH-GATE: verify failed - claim head %s != push head %s"
              % (lock.get("head"), head))
        return 3
    print("PUSH-GATE: verify ok lane=%s head=%s ref_kind=%s remote=%s"
          % (lane, head, ref_kind, url))
    return 0


def selftest() -> int:
    import tempfile
    ok = True
    root = tempfile.mkdtemp(prefix="pushgate-selftest-")
    stamp = time.time_ns()
    url = "https://selftest.invalid/rwf-%d.git" % stamp
    url2 = "https://selftest.invalid/rwf-other-%d.git" % stamp
    url3 = "https://selftest.invalid/rwf-wt-%d.git" % stamp

    def check(cond, name):
        nonlocal ok
        ok = ok and bool(cond)
        print("  %-4s %s" % ("ok" if cond else "FAIL", name))

    def git(args, cwd=None):
        rc, out, err = _git(args, cwd=cwd)
        if rc != 0:
            raise AssertionError("selftest git %r failed: %s" % (args, err.strip()))
        return out.strip()

    repo_a = os.path.join(root, "clone-a")
    repo_b = os.path.join(root, "clone-b")
    os.makedirs(repo_a)
    os.makedirs(repo_b)
    git(["init", "-q", "-b", "main", repo_a])
    git(["init", "-q", "-b", "main", repo_b])

    try:
        # v1 claim granted + verify ok (explicit ref-kind form, branch window)
        check(cmd_claim(repo_a, "laneA", "aaaa", "branch", url) == 0, "v1 claim granted")
        check(cmd_verify(repo_a, "laneA", "aaaa", "branch", url) == 0, "v1 verify ok")
        # v2 multi-clone mutual visibility: clone B contends on clone A's lock
        check(cmd_claim(repo_b, "laneB", "bbbb", "branch", url) == 3,
              "v2 concurrent claim from another CLONE rejected rc=3")
        # v3 same-lane re-claim is a renewal under O_EXCL
        check(cmd_claim(repo_a, "laneA", "aaaa", "branch", url) == 0, "v3 re-claim ok")
        # v4 verify head mismatch rc=3
        check(cmd_verify(repo_a, "laneA", "zzzz", "branch", url) == 3, "v4 verify head mismatch rc=3")
        # v5 ref-kind protocol: kind mismatch fails loud, no silent bypass
        check(cmd_verify(repo_a, "laneA", "aaaa", "pr", url) == 3, "v5 verify kind mismatch rc=3")
        check(cmd_claim(repo_a, "laneA", "aaaa", "pr", url) == 0, "v5 explicit pr re-claim ok")
        check(cmd_verify(repo_a, "laneA", "aaaa", "pr", url) == 0, "v5 pr window verifies ok")
        # v6 release then foreign-clone claim granted
        check(cmd_release(repo_a, "laneA", url) == 0, "v6 release ok")
        check(cmd_claim(repo_b, "laneB", "bbbb", "branch", url) == 0,
              "v6 foreign clone claims after release")
        # v6b different remote => different lock, parallel window allowed
        check(cmd_claim(repo_a, "laneC", "cccc", "branch", url2) == 0,
              "v6b other remote does not contend")
        check(cmd_release(repo_a, "laneC", url2) == 0, "v6b release other remote")
        # v7 ttl expiry: forge an old lock, stale-released then claimable
        with open(_lock_path(url), "w", encoding="utf-8") as fh:
            json.dump({"lane": "old", "head": "h", "ref_kind": "branch",
                       "remote": url, "ts": time.time() - TTL_SECONDS - 10,
                       "gate_ver": GATE_VER}, fh)
        check(cmd_claim(repo_a, "laneD", "dddd", "branch", url) == 0, "v7 stale lock auto-released")
        # v8 ledger rows: valid json, pinned eight-key envelope, kinds pinned
        rows = [json.loads(l) for l in open(_ledger_path(repo_a), encoding="utf-8") if l.strip()]
        check(all(set(r.keys()) == set(ROW_KEYS) for r in rows), "v8 rows carry exactly the eight keys")
        check(all(r["kind"] in ROW_KINDS for r in rows), "v8 kind vocabulary pinned")
        check(any(r["kind"] == "push-claim-stale-released" for r in rows), "v8 stale-released row journaled")
        check(all(r["remote"] == {"laneA": url, "laneC": url2, "laneD": url}.get(r["lane"])
                  for r in rows if r["kind"] == "push-claim"),
              "v8 claim rows carry the matching remote key")
        # v9 corrupt lock => rc=4 fail loud (holder undeterminable, no guess;
        # GateError raised, rc surfaces through the main wrapper)
        with open(_lock_path(url), "w", encoding="utf-8") as fh:
            fh.write("{corrupt")
        rc9 = rc9v = 0
        try:
            cmd_claim(repo_a, "laneE", "eeee", "branch", url)
        except GateError as exc:
            rc9 = exc.rc
        check(rc9 == 4, "v9 corrupt lock claim rc=4")
        try:
            cmd_verify(repo_a, "laneD", "dddd", "branch", url)
        except GateError as exc:
            rc9v = exc.rc
        check(rc9v == 4, "v9 corrupt lock verify rc=4")
        # v10 O_EXCL primitive: second create on the same path loses
        gd = _gitdir(repo_a)
        lp = _lock_path("unit-%d" % stamp)
        check(_create_lock_atomic(lp, "unit", "u", "unit-remote", "branch", repo_a, gd) is True,
              "v10 atomic create first wins")
        check(_create_lock_atomic(lp, "unit2", "u", "unit-remote", "branch", repo_a, gd) is False,
              "v10 atomic create second loses (O_EXCL)")
        os.remove(lp)
        # v11 worktree: .git is a file there; rev-parse --git-dir resolves it
        git(["-C", repo_a, "-c", "user.name=t", "-c", "user.email=t@t.invalid",
             "-c", "commit.gpgsign=false", "commit", "-q", "--allow-empty", "-m", "init"])
        wt = os.path.join(root, "wt")
        git(["-C", repo_a, "worktree", "add", "-b", "wtbranch", wt])
        check(cmd_claim(wt, "laneW", "wwww", "branch", url3) == 0, "v11 worktree claim ok (.git is a file)")
        with open(_lock_path(url3), encoding="utf-8") as fh:
            body = json.load(fh)
        check("worktrees" in body.get("gitdir", "").replace("\\", "/"),
              "v11 lock body names the true worktree gitdir")
        check(cmd_verify(wt, "laneW", "wwww", "branch", url3) == 0, "v11 worktree verify ok")
        check(cmd_release(wt, "laneW", url3) == 0, "v11 worktree release ok")
    finally:
        for u in (url, url2, url3, "unit-%d" % stamp):
            _clear_lock(_lock_path(u))
        shutil.rmtree(root, ignore_errors=True)
    print("SELFTEST %s" % ("PASS" if ok else "FAIL"))
    return 0 if ok else 1


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="push_gate")
    ap.add_argument("command", choices=["claim", "release", "verify", "selftest"])
    ap.add_argument("--repo", required=False, default=".")
    ap.add_argument("--remote", required=False, default="origin")
    ap.add_argument("--lane", required=False)
    ap.add_argument("--head", required=False)
    ap.add_argument("--ref-kind", required=False, choices=list(REF_KINDS),
                    dest="ref_kind")
    a = ap.parse_args(argv)
    try:
        if a.command == "selftest":
            return selftest()
        if a.command == "claim":
            if not a.lane or not a.head or not a.ref_kind:
                ap.error("claim requires --lane --head --ref-kind branch|pr "
                         "(explicit window form; PR pushes are not an exemption)")
            return cmd_claim(a.repo, a.lane, a.head, a.ref_kind, a.remote)
        if a.command == "release":
            if not a.lane:
                ap.error("release requires --lane")
            return cmd_release(a.repo, a.lane, a.remote)
        if a.command == "verify":
            if not a.lane or not a.head or not a.ref_kind:
                ap.error("verify requires --lane --head --ref-kind branch|pr")
            return cmd_verify(a.repo, a.lane, a.head, a.ref_kind, a.remote)
        return 2
    except GateError as exc:
        sys.stderr.write("PUSH-GATE: %s\n" % exc)
        return exc.rc


if __name__ == "__main__":
    sys.exit(main())
