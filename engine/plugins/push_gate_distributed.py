#!/usr/bin/env python3
"""push_gate_distributed - remote-visible push-claim gate for the coordination system.

Upgrade of plugins/push_gate.py (local lock file + local ledger) to a
distributed form: claim state lives on the shared remote as git refs, so lanes
on different machines serialize against the same state. A local .git lock file
is invisible to other hosts and cannot arbitrate cross-machine push races
(precedent 20261212: one lane pushed a land to the remote main while a
concurrent lane pushed past it; the first land was silently left behind and
survived only locally).

Remote state layout:
  refs/heads/rwf-push-claim/<lane>    one claim branch per lane; the tip is a
                                      claim-object commit whose message carries
                                      the claim metadata (schema below); the
                                      parent chain keeps the renewal history.

Claim object message schema (pinned, one line each after the commit headers):
  rwf-push-claim/2
  lane: <lane>
  head: <head>
  ts: <epoch seconds, float>
  ttl: <seconds>
  ref_kind: <branch|pr>
  host: <hostname>
  pid: <pid>

Ref kinds (fullrepair-20261213 item 3): every claim names the kind of push
window it opens - "branch" (direct branch land) or "pr" (feature-branch push
destined for a PR, refs/heads/<feature>). The claim form is explicit
(--ref-kind is required on claim and verify); pushing a PR branch without a
pr-kind claim is a silent bypass and forbidden. The kind is recorded and
enforced at verify (mismatch rc=3), not a concurrency partition: one live
window per remote across both kinds. Schema /1 objects (pre-20261213) carry
no ref_kind line and read as "branch" - old claims stay gated; verify as pr
against them fails rc=3, never a silent pass.

Operations (the API; git plumbing only - ls-remote / fetch / commit-tree /
push with force-with-lease compare-and-swap; every primitive was measured on
git 2.54.0.windows.1 before this gate was written):
  claim   create-if-absent or renew the lane claim branch; reject rc=3 with
          the holder named when a foreign lane holds an earlier live claim
  verify  ls-remote the claim branch, read the object, check holder / head /
          ref kind / TTL, and re-enforce the holder order against foreign
          claims
  release delete the own claim branch (idempotent, post-delete re-check:
          git does not honor force-with-lease on deletions - measured)

Expiry and crash recovery: a claim older than ttl + skew is stale; any lane
may stale-release it (delete + journal note) and reclaim. A claim object that
does not parse falls back to its commit date: recent garbage fails loud rc=4
(a possibly live claim is never touched on a guess); old garbage counts as
stale and is reclaimed.

Race model: claim and verify re-scan every rwf-push-claim/* ref and enforce
the deterministic (ts, lane) order - the earliest holder wins, the loser
backs off and deletes its own branch. The window between the last verify and
the push itself stays client-side; the mandated dance is
claim -> verify -> push -> release (docs/push-gate-distributed.md).

Exit codes: 0 ok; 1 selftest fail; 2 usage; 3 rejected (output names the
holder); 4 claim object unreadable or tampered (fail loud); 5 git plumbing
failure. rc=3 matches the local gate contract.

Journal: docs/push-ledger.jsonl, row envelope shared with the local gate
{"gate_ver","head","kind","lane","note","ref_kind","ts"}; kind vocabulary
unchanged (push-claim / push-release / push-claim-stale-released); gate_ver
carries "push-gate-distributed-v2" so rows are attributable per writer.

Pure stdlib + subprocess git. The face does no network of its own: remote
traffic is git transport to --remote only, and selftest runs against a local
bare remote (zero network).
"""
import argparse
import json
import os
import re
import shutil
import socket
import subprocess
import sys
import tempfile
import time

GATE_VER = "push-gate-distributed-v2"
REF_PREFIX = "refs/heads/rwf-push-claim/"
DEFAULT_TTL = 1800
CLOCK_SKEW_SECONDS = 60
CLAIM_MARK = "rwf-push-claim/2"
CLAIM_MARK_V1 = "rwf-push-claim/1"
REF_KINDS = ("branch", "pr")
LANE_RE = r"[a-z0-9][a-z0-9._-]{0,63}"
HEAD_RE = r"[A-Za-z0-9._/-]{1,80}"
ROW_KINDS = ("push-claim", "push-release", "push-claim-stale-released")
ROW_KEYS = ("gate_ver", "head", "kind", "lane", "note", "ref_kind", "ts")


class GateError(Exception):
    """Fail-loud protocol error carrying its own exit code."""

    def __init__(self, rc, message):
        super().__init__(message)
        self.rc = rc


def _git(args, cwd=None, env_extra=None, stdin_text=None):
    exe = shutil.which("git")
    if exe is None:
        raise GateError(5, "git executable not found on PATH")
    env = dict(os.environ)
    if env_extra:
        env.update(env_extra)
    proc = subprocess.run([exe] + args, cwd=cwd, env=env, input=stdin_text,
                          stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                          encoding="utf-8", errors="replace")
    return proc.returncode, proc.stdout, proc.stderr


class Scratch(object):
    """Throwaway local git dir used to build and read remote claim objects."""

    def __init__(self):
        self.path = tempfile.mkdtemp(prefix="rwf-pushclaim-")
        rc, _, err = _git(["init", "-q", "-b", "rwf", self.path])
        if rc != 0:
            raise GateError(5, "git init of scratch dir failed: %s" % err.strip())

    def git(self, args, env_extra=None, stdin_text=None):
        return _git(["-C", self.path] + args, env_extra=env_extra,
                    stdin_text=stdin_text)

    def close(self):
        shutil.rmtree(self.path, ignore_errors=True)


def _resolve_remote(remote, repo):
    """Accept a URL, a local path, or a remote name of --repo; return a URL."""
    rc, out, _ = _git(["-C", repo, "remote", "get-url", remote])
    if rc == 0 and out.strip():
        return out.strip()
    looks_like_path = ("://" in remote or os.path.isabs(remote)
                       or remote.replace("\\", "/").endswith(".git")
                       or os.path.exists(remote))
    if looks_like_path:
        return remote.replace("\\", "/")
    raise GateError(5, "remote %r not resolvable - pass a URL/path or a remote "
                       "name known to --repo" % remote)


def _check_lane(lane):
    if not re.fullmatch(LANE_RE, lane or ""):
        raise GateError(2, "lane %r invalid - must match %s" % (lane, LANE_RE))


def _check_head(head):
    if not re.fullmatch(HEAD_RE, head or ""):
        raise GateError(2, "head %r invalid - must match %s" % (head, HEAD_RE))


def _append_row(repo, row):
    path = os.path.join(repo, "docs", "push-ledger.jsonl")
    parent = os.path.dirname(path)
    if parent:
        os.makedirs(parent, exist_ok=True)
    full = {"gate_ver": GATE_VER, "head": "", "kind": "", "lane": "",
            "note": "", "ref_kind": "", "ts": time.time()}
    full.update(row)
    with open(path, "a", encoding="utf-8", newline="\n") as fh:  # JSONL law v0.6
        fh.write(json.dumps(full, ensure_ascii=False, sort_keys=True) + "\n")


def _scan(remote):
    rc, out, err = _git(["ls-remote", remote, "refs/heads/rwf-push-claim/*"])
    if rc != 0:
        raise GateError(5, "ls-remote of %s failed: %s" % (remote, err.strip()))
    entries = []
    for line in out.splitlines():
        line = line.strip()
        if not line:
            continue
        parts = line.split(None, 1)
        if len(parts) != 2 or not parts[1].startswith(REF_PREFIX):
            continue
        entries.append((parts[1][len(REF_PREFIX):], parts[0]))
    return entries


def _parse_claim(raw_text):
    """Parse the claim message body; None when the object is not a claim.

    Schema /2 adds the ref_kind line; /1 objects (pre-20261213) carry no kind
    and read as "branch" - the historical default - so old claims stay gated
    (verify as pr against them fails rc=3, never a silent pass).
    """
    parts = raw_text.split("\n\n", 1)
    if len(parts) != 2:
        return None
    lines = parts[1].splitlines()
    stripped = [ln.strip() for ln in lines if ln.strip()]
    if not stripped or stripped[0] not in (CLAIM_MARK, CLAIM_MARK_V1):
        return None
    meta = {}
    for line in stripped[1:]:
        key, sep, val = line.partition(":")
        if not sep:
            return None
        meta[key.strip()] = val.strip()
    for key in ("lane", "head", "ts", "ttl"):
        if key not in meta:
            return None
    try:
        meta["ts"] = float(meta["ts"])
        meta["ttl"] = float(meta["ttl"])
    except ValueError:
        return None
    meta["ref_kind"] = meta.get("ref_kind", "branch")
    if meta["ref_kind"] not in REF_KINDS:
        return None
    return meta


def _read_claim(scratch, remote, lane, sha):
    """Fetch the claim branch tip and parse it.

    Returns (meta_or_None, commit_ts). meta is None when the commit is not a
    valid claim object; commit_ts is always present for the recovery path.
    """
    ref = REF_PREFIX + lane
    rc, _, err = scratch.git(["fetch", "--depth=1", "-q", remote, ref])
    if rc != 0:
        raise GateError(5, "fetch of %s failed: %s" % (ref, err.strip()))
    rc, out, err = scratch.git(["cat-file", "-p", sha])
    if rc != 0:
        raise GateError(5, "cat-file of %s failed: %s" % (sha, err.strip()))
    meta = _parse_claim(out)
    rc, cout, _ = scratch.git(["show", "-s", "--format=%ct", sha])
    if rc != 0 or not cout.strip():
        raise GateError(5, "commit date of %s unreadable" % sha)
    return meta, float(cout.strip())


def _is_live(meta, commit_ts, now):
    """True while the claim (or its commit-date fallback) is inside TTL."""
    ts = meta["ts"] if meta else float(commit_ts)
    ttl = meta["ttl"] if meta else DEFAULT_TTL
    return (now - ts) < (float(ttl) + CLOCK_SKEW_SECONDS)


def _commit_object(scratch, message, ts, parent=None):
    """Create an empty-tree commit object locally; return its sha."""
    rc, out, err = scratch.git(["mktree"], stdin_text="")
    if rc != 0:
        raise GateError(5, "mktree failed: %s" % err.strip())
    args = ["commit-tree", out.strip(), "-m", message]
    if parent:
        args.extend(["-p", parent])
    ident = {"GIT_AUTHOR_NAME": "rwf-push-gate",
             "GIT_AUTHOR_EMAIL": "push-gate@rwf.invalid",
             "GIT_COMMITTER_NAME": "rwf-push-gate",
             "GIT_COMMITTER_EMAIL": "push-gate@rwf.invalid"}
    stamp = "@%.3f +0000" % ts
    ident["GIT_AUTHOR_DATE"] = stamp
    ident["GIT_COMMITTER_DATE"] = stamp
    rc, out, err = scratch.git(args, env_extra=ident)
    if rc != 0:
        raise GateError(5, "commit-tree failed: %s" % err.strip())
    return out.strip()


def _claim_message(lane, head, ts, ttl, ref_kind):
    return ("%s\nlane: %s\nhead: %s\nts: %.3f\nttl: %d\nref_kind: %s\n"
            "host: %s\npid: %d"
            % (CLAIM_MARK, lane, head, ts, ttl, ref_kind,
               socket.gethostname(), os.getpid()))


def _make_claim_commit(scratch, lane, head, ttl, ref_kind, parent=None, ts=None):
    if ts is None:
        ts = time.time()
    sha = _commit_object(scratch, _claim_message(lane, head, ts, ttl, ref_kind),
                         ts, parent=parent)
    return sha, ts


def _push_update(scratch, remote, lane, new_sha, cas_expect):
    """Push the claim branch tip. cas_expect '' = ref must not exist (atomic
    create); a sha = ref must currently point at that sha (atomic renewal)."""
    ref = REF_PREFIX + lane
    args = ["push", "-q", remote, "%s:%s" % (new_sha, ref),
            "--force-with-lease=%s:%s" % (ref, cas_expect or "")]
    rc, _, _ = scratch.git(args)
    return rc == 0


def _check_ref_kind(ref_kind):
    if ref_kind not in REF_KINDS:
        raise GateError(2, "ref kind %r invalid - must be one of %s (the "
                           "claim form is explicit; PR pushes are not an "
                           "exemption)" % (ref_kind, "|".join(REF_KINDS)))


def _delete_ref(scratch, remote, lane, expect=None):
    """Delete the lane claim branch.

    expect=None   unconditional delete (release / stale-release / cleanup).
    expect=<sha>  CAS back-off delete: delete ONLY while the branch still
                  points at <sha>. Measured on git 2.54.0.windows.1:
                  force-with-lease is NOT honored for deletions (a stale
                  expect still deletes), so the CAS is emulated per that
                  measured semantics - a pre-delete re-scan must still show
                  <sha>, and a post-delete re-scan must show the branch gone
                  (删除后重扫断言; updates and creates keep true
                  force-with-lease CAS). Returns True only when the branch is
                  absent afterwards; False = CAS lost or the delete raced a
                  renewal - the caller reports the branch as left behind, so
                  the outcome is never a silent success.
    """
    ref = REF_PREFIX + lane
    if expect is not None:
        cur = dict(_scan(remote)).get(lane)
        if cur is None:
            return True   # nothing left to delete - back-off already effective
        if cur != expect:
            return False  # branch moved concurrently - never delete a foreign tip
    rc, _, _ = scratch.git(["push", "-q", remote, "--delete", ref])
    gone = rc == 0 and _ref_absent(remote, lane)
    return gone


def _ref_absent(remote, lane):
    return dict(_scan(remote)).get(lane) is None


def _stale_release(scratch, remote, repo, lane, meta):
    """Delete a stale (expired) claim branch and journal the recovery.

    Returns (deleted, raced_renewal): raced_renewal is True when the branch
    exists again after the delete, i.e. a holder renewed in the delete window.
    """
    head = meta["head"] if meta else ""
    note = ("TTL %.0fs exceeded - stale-reclaimed" % (time.time() - (meta["ts"] if meta else 0.0))
            if meta else "claim object unreadable, commit date expired - reclaimed")
    gone = _delete_ref(scratch, remote, lane)
    raced = not _ref_absent(remote, lane)
    if raced:
        note += " (delete raced a renewal - holder must re-claim)"
    _append_row(repo, {"kind": "push-claim-stale-released", "lane": lane,
                       "head": head, "note": note})
    return gone, raced


def _holder_of(foreign):
    """Deterministic holder order: earliest (ts, lane) wins."""
    foreign.sort()
    return foreign[0]


def cmd_claim(remote, lane, head, ttl, repo, ref_kind):
    _check_lane(lane)
    _check_head(head)
    _check_ref_kind(ref_kind)
    scratch = Scratch()
    try:
        now = time.time()
        mine_sha = None
        foreign = []
        for cl, sha in _scan(remote):
            if cl == lane:
                mine_sha = sha
                continue
            meta, cts = _read_claim(scratch, remote, cl, sha)
            if meta is None:
                if _is_live(None, cts, now):
                    raise GateError(4, "claim object of lane %s unreadable and "
                                       "commit-date recent - refusing to touch "
                                       "a possibly live claim" % cl)
                _, raced = _stale_release(scratch, remote, repo, cl, meta)
                if raced:
                    foreign.append((time.time(), cl))
                continue
            if _is_live(meta, cts, now):
                # same holder-order rule as the post-create re-scan: block only
                # when the foreign (ts, lane) sorts before this claim (which is
                # created immediately after this scan with ts ~= now)
                if (meta["ts"], cl) < (now, lane):
                    foreign.append((meta["ts"], cl))
            else:
                _, raced = _stale_release(scratch, remote, repo, cl, meta)
                if raced:
                    foreign.append((meta["ts"], cl))
        if foreign:
            h_ts, holder_lane = _holder_of(foreign)
            holder_age = now - h_ts
            print("PUSH-GATE-DIST: claim rejected - lane %s holds a live claim "
                  "(%.0fs old)" % (holder_lane, max(holder_age, 0.0)))
            return 3
        parent = None
        cas = ""
        note = ""
        if mine_sha:
            meta, cts = _read_claim(scratch, remote, lane, mine_sha)
            if meta is not None and _is_live(meta, cts, time.time()):
                parent = mine_sha
                cas = mine_sha
                note = "renewed"
            else:
                if meta is None and _is_live(None, cts, time.time()):
                    raise GateError(4, "own claim object of lane %s unreadable "
                                       "and commit-date recent - fail loud, no "
                                       "silent overwrite" % lane)
                _, raced = _stale_release(scratch, remote, repo, lane, meta)
                if raced:
                    raise GateError(5, "own stale branch of lane %s was recreated "
                                       "concurrently - lane id collision suspect, "
                                       "inspect by hand" % lane)
        new_sha, my_ts = _make_claim_commit(scratch, lane, head, ttl, ref_kind,
                                            parent=parent)
        if not _push_update(scratch, remote, lane, new_sha, cas):
            cur = dict(_scan(remote)).get(lane)
            if cur is None:
                raise GateError(5, "claim branch of lane %s vanished during "
                                   "claim" % lane)
            meta, cts = _read_claim(scratch, remote, lane, cur)
            if meta is None or not _is_live(meta, cts, time.time()):
                raise GateError(5, "claim branch of lane %s changed to a "
                                   "non-live state during claim" % lane)
            my_ts = time.time()
            new_sha = _make_claim_commit(scratch, lane, head, ttl, ref_kind,
                                         parent=cur, ts=my_ts)[0]
            if not _push_update(scratch, remote, lane, new_sha, cur):
                raise GateError(5, "claim CAS lost twice - concurrent writer on "
                                   "the lane %s branch" % lane)
            note = "renewed-after-race"
        for cl, sha in _scan(remote):
            if cl == lane:
                continue
            meta, cts = _read_claim(scratch, remote, cl, sha)
            if meta is None or not _is_live(meta, cts, time.time()):
                continue
            if (meta["ts"], cl) < (my_ts, lane):
                back = _delete_ref(scratch, remote, lane, expect=new_sha)
                print("PUSH-GATE-DIST: claim rejected - lane %s holds an earlier "
                      "live claim (%.0fs old); own branch %s"
                      % (cl, max(time.time() - meta["ts"], 0.0),
                         "backed off and deleted" if back else
                         "left behind - delete by hand or wait for TTL"))
                return 3
        _append_row(repo, {"kind": "push-claim", "lane": lane, "head": head,
                           "ref_kind": ref_kind, "note": note})
        print("PUSH-GATE-DIST: claim granted lane=%s head=%s%s"
              % (lane, head, (" note=%s" % note) if note else ""))
        return 0
    finally:
        scratch.close()


def cmd_verify(remote, lane, head, repo, ref_kind):
    _check_lane(lane)
    _check_head(head)
    _check_ref_kind(ref_kind)
    scratch = Scratch()
    try:
        now = time.time()
        entries = _scan(remote)
        cur = dict(entries).get(lane)
        if cur is None:
            print("PUSH-GATE-DIST: verify failed - no claim branch for lane %s"
                  % lane)
            return 3
        meta, cts = _read_claim(scratch, remote, lane, cur)
        if meta is None:
            if _is_live(None, cts, now):
                raise GateError(4, "claim object of lane %s unreadable and "
                                   "commit-date recent - fail loud" % lane)
            _stale_release(scratch, remote, repo, lane, None)
            print("PUSH-GATE-DIST: verify failed - claim object unreadable and "
                  "expired - stale-released")
            return 3
        if meta.get("lane") != lane:
            raise GateError(4, "claim object lane %r does not match branch lane "
                               "%r - tamper or id collision" % (meta.get("lane"),
                                                               lane))
        if not _is_live(meta, cts, now):
            _stale_release(scratch, remote, repo, lane, meta)
            print("PUSH-GATE-DIST: verify failed - claim expired (%.0fs old)"
                  % max(now - meta["ts"], 0.0))
            return 3
        if meta.get("ref_kind") != ref_kind:
            print("PUSH-GATE-DIST: verify failed - claim is a %s window, "
                  "verify asked for %s (PR pushes claim explicitly: "
                  "--ref-kind pr; no silent bypass)"
                  % (meta.get("ref_kind"), ref_kind))
            return 3
        if meta.get("head") != head:
            print("PUSH-GATE-DIST: verify failed - claim head %s != push head %s"
                  % (meta.get("head"), head))
            return 3
        for cl, sha in entries:
            if cl == lane:
                continue
            fmeta, fcts = _read_claim(scratch, remote, cl, sha)
            if (fmeta is not None and _is_live(fmeta, fcts, now)
                    and (fmeta["ts"], cl) < (meta["ts"], lane)):
                print("PUSH-GATE-DIST: verify failed - lane %s holds an earlier "
                      "live claim (%.0fs old)"
                      % (cl, max(now - fmeta["ts"], 0.0)))
                return 3
        print("PUSH-GATE-DIST: verify ok lane=%s head=%s" % (lane, head))
        return 0
    finally:
        scratch.close()


def cmd_release(remote, lane, repo):
    _check_lane(lane)
    scratch = Scratch()
    try:
        cur = dict(_scan(remote)).get(lane)
        if cur is None:
            _append_row(repo, {"kind": "push-release", "lane": lane,
                               "note": "idempotent - no claim branch on remote"})
            print("PUSH-GATE-DIST: released lane=%s (no claim branch on remote)"
                  % lane)
            return 0
        meta, _ = _read_claim(scratch, remote, lane, cur)
        if meta is None:
            raise GateError(4, "claim object of lane %s unreadable - fail loud, "
                               "inspect by hand before deleting" % lane)
        if meta.get("lane") != lane:
            raise GateError(4, "claim object lane %r does not match branch lane "
                               "%r - tamper or id collision" % (meta.get("lane"),
                                                               lane))
        ok = _delete_ref(scratch, remote, lane)
        if not _ref_absent(remote, lane):
            print("PUSH-GATE-DIST: release rejected - claim branch exists after "
                  "delete (renewed concurrently in the delete window)")
            return 3
        _append_row(repo, {"kind": "push-release", "lane": lane,
                           "head": meta.get("head", ""),
                           "ref_kind": meta.get("ref_kind", ""),
                           "note": "" if ok else
                                   "delete raced - branch already gone (concurrent release)"})
        print("PUSH-GATE-DIST: released lane=%s" % lane)
        return 0
    finally:
        scratch.close()


def _selftest_forge(scratch, remote, lane, message, ts, expect_absent=True):
    """Push a forged commit onto the lane claim branch (test instrumentation)."""
    sha = _commit_object(scratch, message, ts)
    pushed = _push_update(scratch, remote, lane, sha, "")
    if expect_absent and not pushed:
        raise AssertionError("forge push failed for lane %s" % lane)
    return sha


def selftest():
    ok = True
    root = tempfile.mkdtemp(prefix="pushgate-dist-selftest-")
    remote = os.path.join(root, "remote.git").replace("\\", "/")
    journal = os.path.join(root, "journal")
    os.makedirs(journal, exist_ok=True)
    ledger = os.path.join(journal, "docs", "push-ledger.jsonl")
    scratch = Scratch()
    nonlocal_ok = [True]

    def check(cond, name):
        nonlocal_ok[0] = nonlocal_ok[0] and bool(cond)
        print("  %-4s %s" % ("ok" if cond else "FAIL", name))

    rc, _, err = _git(["init", "-q", "--bare", remote])
    if rc != 0:
        print("SELFTEST FAIL (bare remote init: %s)" % err.strip())
        return 1

    now = time.time()
    good = (CLAIM_MARK + "\nlane: %s\nhead: %s\nts: %.3f\nttl: %d\n"
            "ref_kind: %s\nhost: t\npid: 0")

    # v1 claim/verify/release lifecycle (explicit ref-kind form, branch window)
    check(cmd_claim(remote, "lane-a", "aaaa", DEFAULT_TTL, journal, "branch") == 0, "v1 claim granted")
    check(cmd_verify(remote, "lane-a", "aaaa", journal, "branch") == 0, "v1 verify ok")
    check(cmd_release(remote, "lane-a", journal) == 0, "v1 release ok")
    check(cmd_verify(remote, "lane-a", "aaaa", journal, "branch") == 3, "v1 verify after release rc=3")

    # v2 concurrent-claim rejection names the holder
    cmd_claim(remote, "lane-a", "aaaa", DEFAULT_TTL, journal, "branch")
    rc = cmd_claim(remote, "lane-b", "bbbb", DEFAULT_TTL, journal, "branch")
    check(rc == 3, "v2 concurrent claim rejected rc=3")

    # v3 same-lane re-claim is a renewal
    check(cmd_claim(remote, "lane-a", "cccc", DEFAULT_TTL, journal, "branch") == 0, "v3 renewal ok")
    check(cmd_verify(remote, "lane-a", "cccc", journal, "branch") == 0, "v3 verify new head ok")
    check(cmd_verify(remote, "lane-a", "aaaa", journal, "branch") == 3, "v3 verify old head rc=3")
    check(cmd_release(remote, "lane-a", journal) == 0, "v3 release lane-a")

    # v4 TTL expiry: stale foreign claim is stale-released, then claimable
    _selftest_forge(scratch, remote, "lane-ghost", good % ("lane-ghost", "gggg", now - DEFAULT_TTL - 600, DEFAULT_TTL, "branch"), now - DEFAULT_TTL - 600)
    check(cmd_claim(remote, "lane-c", "cccc", DEFAULT_TTL, journal, "branch") == 0, "v4 claim over expired foreign ok")
    check(dict(_scan(remote)).get("lane-ghost") is None, "v4 expired branch deleted")
    rows = [json.loads(l) for l in open(ledger, encoding="utf-8") if l.strip()]
    check(any(r["kind"] == "push-claim-stale-released" and r["lane"] == "lane-ghost"
              for r in rows), "v4 stale-released row journaled")
    check(cmd_release(remote, "lane-c", journal) == 0, "v4 release lane-c")

    # v5 crash recovery: garbage claim object, old commit date -> reclaimed
    _selftest_forge(scratch, remote, "lane-junk", "not a claim object at all", now - DEFAULT_TTL - 600)
    check(cmd_claim(remote, "lane-d", "dddd", DEFAULT_TTL, journal, "branch") == 0, "v5 old garbage reclaimed")
    check(dict(_scan(remote)).get("lane-junk") is None, "v5 garbage branch deleted")
    check(cmd_release(remote, "lane-d", journal) == 0, "v5 release lane-d")

    # v6 crash recovery: garbage claim object, recent commit date -> fail loud rc=4
    junk2 = _selftest_forge(scratch, remote, "lane-junk2", "still not a claim object", now)
    try:
        cmd_claim(remote, "lane-e", "eeee", DEFAULT_TTL, journal, "branch")
        check(False, "v6 recent garbage must fail loud")
    except GateError as exc:
        check(exc.rc == 4, "v6 recent garbage rc=4 (no steal on a guess)")
    check(_delete_ref(scratch, remote, "lane-junk2"), "v6 operator cleanup of inspected garbage")

    # v7 crash mid-claim: remote state is authoritative, no local lock needed
    _selftest_forge(scratch, remote, "lane-mid", good % ("lane-mid", "mmmm", now, DEFAULT_TTL, "branch"), now)
    check(cmd_verify(remote, "lane-mid", "mmmm", journal, "branch") == 0, "v7 verify works with no local lock file")
    check(not os.path.exists(os.path.join(journal, ".git", "rwf-push-claim")), "v7 no local lock file in play")
    check(cmd_release(remote, "lane-mid", journal) == 0, "v7 release ok")

    # v8 race tie-break at claim: earlier foreign holder wins, rc=3 names it
    aa = _selftest_forge(scratch, remote, "lane-aa", good % ("lane-aa", "x111", now - 30, DEFAULT_TTL, "branch"), now - 30)
    check(cmd_claim(remote, "lane-zz", "zzzz", DEFAULT_TTL, journal, "branch") == 3, "v8 later lane rejected")
    check(_delete_ref(scratch, remote, "lane-aa"), "v8 cleanup lane-aa")

    # v9 race tie-break: earlier ts wins even when the foreign lane sorts later
    # N-4 fix (20261225): use fresh time at this execution point (not the
    # selftest-start `now`), so parallel-suite load shifting the start
    # cannot push the v9 "future" claim into the past (30s margin was
    # 3s under load; the audit measured rc=1 deterministically under
    # ROCWASH_SUITE_JOBS=6).  Same fix for now+1 below.
    t_v9 = time.time()
    aa2 = _selftest_forge(scratch, remote, "lane-aa2", good % ("lane-aa2", "x222", t_v9 + 30, DEFAULT_TTL, "branch"), t_v9 + 30)
    check(cmd_claim(remote, "lane-mm", "hhhh", DEFAULT_TTL, journal, "branch") == 0, "v9 earlier (ts,lane) wins over lexically smaller lane")
    check(cmd_verify(remote, "lane-mm", "hhhh", journal, "branch") == 0, "v9 winner verifies ok")
    check(cmd_release(remote, "lane-mm", journal) == 0, "v9 release lane-mm")
    check(_delete_ref(scratch, remote, "lane-aa2"), "v9 cleanup lane-aa2")

    # v10 race tie-break at verify: foreign earlier holder rejects verify
    aa3 = _selftest_forge(scratch, remote, "lane-aa3", good % ("lane-aa3", "x333", now - 30, DEFAULT_TTL, "branch"), now - 30)
    zz3 = _selftest_forge(scratch, remote, "lane-zz3", good % ("lane-zz3", "x444", now, DEFAULT_TTL, "branch"), now)
    check(cmd_verify(remote, "lane-zz3", "x444", journal, "branch") == 3, "v10 verify enforces holder order")
    check(_delete_ref(scratch, remote, "lane-aa3"), "v10 cleanup lane-aa3")
    check(_delete_ref(scratch, remote, "lane-zz3"), "v10 cleanup lane-zz3")

    # v11 release idempotent on absent branch
    check(cmd_release(remote, "lane-nobody", journal) == 0, "v11 release absent branch rc=0")

    # v12 ledger envelope: seven keys, pinned kind vocabulary, valid JSON
    with open(ledger, encoding="utf-8") as fh:
        rows = [json.loads(l) for l in fh if l.strip()]
    check(all(set(r.keys()) == set(ROW_KEYS) for r in rows), "v12 rows carry exactly the seven keys")
    check(all(r["kind"] in ROW_KINDS for r in rows), "v12 kind vocabulary pinned")
    check(any(r["gate_ver"] == GATE_VER for r in rows), "v12 gate_ver attributable")

    # v13 renewal CAS (true force-with-lease lives on updates/creates only):
    # wrong expect refuses the tip update, correct expect passes atomically
    _selftest_forge(scratch, remote, "lane-keep", good % ("lane-keep", "k111", now, DEFAULT_TTL, "branch"), now)
    tip = dict(_scan(remote))["lane-keep"]
    t_now_local = time.time()
    sha_new = _commit_object(scratch, good % ("lane-keep", "k222", t_now_local + 1, DEFAULT_TTL, "branch"), t_now_local + 1)
    check(_push_update(scratch, remote, "lane-keep", sha_new, "1" * 40) is False,
          "v13 renewal CAS refused on wrong expect")
    check(dict(_scan(remote))["lane-keep"] == tip, "v13 tip unchanged after CAS refusal")
    check(_push_update(scratch, remote, "lane-keep", sha_new, tip),
          "v13 renewal CAS passes on correct expect")
    check(cmd_verify(remote, "lane-keep", "k222", journal, "branch") == 0, "v13 renewed claim verifies")
    check(_delete_ref(scratch, remote, "lane-keep"), "v13 cleanup lane-keep")

    # v14 ref-kind protocol (fullrepair-20261213 item 3): a PR window claims
    # explicitly, verifies as pr, and a kind mismatch never passes silent
    check(cmd_claim(remote, "lane-pr", "pppp", DEFAULT_TTL, journal, "pr") == 0,
          "v14 pr-kind claim granted")
    check(cmd_verify(remote, "lane-pr", "pppp", journal, "pr") == 0, "v14 pr window verifies ok")
    check(cmd_verify(remote, "lane-pr", "pppp", journal, "branch") == 3,
          "v14 kind mismatch rc=3 (no silent passthrough)")
    check(cmd_release(remote, "lane-pr", journal) == 0, "v14 pr window releases ok")

    # v15 schema /1 compat: old claims (no ref_kind line) read as branch kind
    # and stay gated - verify as pr against them fails rc=3, never silent
    v1msg = CLAIM_MARK_V1 + "\nlane: %s\nhead: %s\nts: %.3f\nttl: %d\nhost: t\npid: 0"
    _selftest_forge(scratch, remote, "lane-v1", v1msg % ("lane-v1", "v111", now, DEFAULT_TTL), now)
    check(cmd_verify(remote, "lane-v1", "v111", journal, "branch") == 0,
          "v15 v1-schema claim verifies as branch")
    check(cmd_verify(remote, "lane-v1", "v111", journal, "pr") == 3,
          "v15 v1-schema claim is not a pr claim (rc=3)")
    check(_delete_ref(scratch, remote, "lane-v1"), "v15 cleanup lane-v1")

    # v16 post-create back-off race (the claim post-scan branch): a foreign
    # live claim that appears only between the pre-scan and the post-scan
    # takes the holder order and the loser deletes its own branch via the
    # CAS-expect delete. fullrepair-20261213 item 1: this exact call crashed
    # with TypeError before _delete_ref grew its expect parameter.
    _selftest_forge(scratch, remote, "lane-early",
                    good % ("lane-early", "e111", now - 30, DEFAULT_TTL, "branch"),
                    now - 30)
    mod = sys.modules[__name__]
    orig_scan = mod._scan
    calls = [0]

    def racing_scan(rmt):
        calls[0] += 1
        if calls[0] == 1:
            return []           # pre-scan sees an empty namespace
        return orig_scan(rmt)   # post-scan sees lane-early + the own branch

    mod._scan = racing_scan
    try:
        rc16 = cmd_claim(remote, "lane-late", "llll", DEFAULT_TTL, journal, "branch")
    finally:
        mod._scan = orig_scan
    check(rc16 == 3, "v16 back-off race rejected rc=3 (names holder)")
    check(dict(_scan(remote)).get("lane-late") is None,
          "v16 loser branch deleted via CAS-expect delete (post-delete re-scan)")
    check(_delete_ref(scratch, remote, "lane-early"), "v16 cleanup lane-early")

    scratch.close()
    shutil.rmtree(root, ignore_errors=True)
    print("SELFTEST %s" % ("PASS" if nonlocal_ok[0] else "FAIL"))
    return 0 if nonlocal_ok[0] else 1


def main(argv=None):
    ap = argparse.ArgumentParser(prog="push_gate_distributed")
    ap.add_argument("command", choices=["claim", "verify", "release", "selftest"])
    ap.add_argument("--repo", default=".")
    ap.add_argument("--remote", default="origin")
    ap.add_argument("--lane", required=False)
    ap.add_argument("--head", required=False)
    ap.add_argument("--ttl", type=int, default=DEFAULT_TTL)
    ap.add_argument("--ref-kind", required=False, choices=list(REF_KINDS),
                    dest="ref_kind")
    a = ap.parse_args(argv)
    try:
        if a.command == "selftest":
            return selftest()
        remote = _resolve_remote(a.remote, a.repo)
        if a.command == "claim":
            if not a.lane or not a.head or not a.ref_kind:
                ap.error("claim requires --lane --head --ref-kind branch|pr "
                         "(explicit window form; PR pushes are not an exemption)")
            return cmd_claim(remote, a.lane, a.head, a.ttl, a.repo, a.ref_kind)
        if a.command == "verify":
            if not a.lane or not a.head or not a.ref_kind:
                ap.error("verify requires --lane --head --ref-kind branch|pr")
            return cmd_verify(remote, a.lane, a.head, a.repo, a.ref_kind)
        if a.command == "release":
            if not a.lane:
                ap.error("release requires --lane")
            return cmd_release(remote, a.lane, a.repo)
        return 2
    except GateError as exc:
        sys.stderr.write("PUSH-GATE-DIST: %s\n" % exc)
        return exc.rc
    except Exception as exc:
        # fullrepair-20261213 item 1: unexpected failures (e.g. the TypeError
        # the claim back-off raised before _delete_ref grew its expect
        # parameter) exit as a wrapped rc=5 plumbing-failure face, never a
        # bare traceback; rc=3 rejections keep flowing through GateError.
        wrapped = GateError(5, "internal failure wrapped rc=5 (%s): %s"
                            % (type(exc).__name__, exc))
        sys.stderr.write("PUSH-GATE-DIST: %s\n" % wrapped)
        return wrapped.rc


if __name__ == "__main__":
    sys.exit(main())
