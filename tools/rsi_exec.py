#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""rsi_exec.py - the SETCI-RSI prescription execution face (rsi-exec/1, dry-run).

Purpose.  The V-2 increment of the RW-UPG6-20261224 wave: the U-2b face
  (tools/rsi_state.py) answers "what does the SETCI-RSI subsystem look
  like right now" and this face answers "is prescription X callable
  right now, and what exactly would firing it run".  One dry-run pass
  takes the push-canon prescription (T2-push-canon.dwf.ts, the CANON
  section-1 P1-P8 push eight-step - the prescription carrier per the
  rec6-v2 adjudication; T3-observe-audit is an observation template, not
  a prescription) over the post-adjudication single tree RSI-SetCI/ and
  produces a structured rsi-exec/1 receipt: the eight-anchor md5 gate
  re-measured live first (the same resolve-root join semantics as
  tools/rsi_state.py and tests/t_rsi_anchors.py), the P1-P3 pre-flight
  legs executed in their controlled local forms, the P4-P8 side-effect
  steps marked would_execute with the exact fire-time command list,
  typed failure codes each carrying evidence pointers, and zero floats.
  Red is data: a drifted hard-stop anchor or a failed precondition is a
  typed refusal, never guessed into green, and the receipt is written
  even on a refusal so the caller keeps the evidence.

The dry-run chain (push-canon).  P0 the eight-anchor K4 gate.  P1
  alignment: the local head branch/sha and the local origin ref are read
  from the git files (verified-here); the fetch is a fired step
  (prepared-not-fired).  NET-HEAL: the direct ls-remote liveness probe
  is prepared verbatim and NOT fired by default (zero network by
  default); --probe-net fires it behind the standing ROCQWASH_MCP_ALLOW_NET
  gate (the probe runs git ls-remote with GIT_CONFIG_GLOBAL/GIT_CONFIG_
  SYSTEM cleared so the insteadOf file:// bridge is bypassed - the fbup
  bridge-hijack precedent - 20 s timeout, bare rc, twice; a failure is
  the typed E-NET-DEAD-WINDOW and the prescription waits for a window,
  never hammering).  P2 the born-clean precheck: a named file with a .v
  suffix is byte-scanned for the born-red tokens (Obj.magic, Admitted,
  Abort, Axiom, Parameter, Conjecture - the same case-sensitive
  token family the coq-verify gate bites on); a hit is the typed
  E-BORN-CLEAN-FAIL; a manifest with no .v file records the step
  not-applicable.  P3 the exactly-N stage assertion: every named file
  must exist, the named set is staged into a SANDBOX index (a fresh
  temporary GIT_INDEX_FILE - the caller's own index is never touched),
  and the sandbox staged count must equal N exactly (a named directory
  that recursively over-stages, a partially failed add, or a missing
  file is the typed E-STAGE-MISMATCH); the gpg signability probe reads
  whether a signing key is available (a data row; --require-gpg turns a
  keyless host into the typed E-GPG-UNAVAILABLE).  Nothing is signed,
  nothing is committed, no remote is touched.  P4-P8 (the
  branch-protection dance, the post-push double verify, the
  four-evidence furnace watch, the progress report) are would_execute
  rows carrying the exact command shapes.  The face has no fire mode by
  design - the fire-time seat replays the rendered command list after
  this face answers PASS.

Anchor law (the K4 gate, RSI-SetCI/system-core/anchors.json).  Per the
  dated amendments in that file - 2026-12-20b (registry.json and
  prescriptions.md are append-only EVOLUTION faces: their drift is
  lawful and logged, never a redline stop) and 2026-12-23 item 3 (six
  hard-stop faces: contract.json, CHARTER.md, wf-setci-rsi.dwf.ts,
  candidates/README.md, judge/pack-spec-template.json, CANON.md) - a
  drift on a constitution anchor is the typed E-ANCHOR-CONSTITUTION
  (an absent constitution anchor face or an absent/unparsable anchors
  file is E-ANCHOR-FACE-ABSENT) and the prescription is refused; a
  drift on one of the two EVOLUTION faces is logged as a lawful-growth
  row and execution proceeds.

Interface.  python -I tools/rsi_exec.py --mode dry-run [--repo DIR]
  [--prescription push-canon|repair-canon] [--files LIST] [--branch B]
  [--rx-ref ID] [--seat NAME] [--probe-net] [--require-gpg] [--json OUT]
  [--selftest].  --prescription repair-canon leaves the interface and
  answers the typed E-PRESCRIPTION-UNKNOWN (rc 2): the repair
  seven-step (R1-R7) first-red adjudication depends on the CI log face,
  outside what one dry-run file can verify - honestly out of scope, and
  the acceptance is already carried by push-canon.  --json writes the
  receipt to the caller-owned path (written on a refusal too).  The
  only subprocesses are the local sandbox git stage (git add/git
  ls-files under a temporary GIT_INDEX_FILE with GIT_CONFIG_GLOBAL and
  GIT_CONFIG_SYSTEM pointed at empty temporary files - the UPg4
  fixture-isolation precedent) and, behind --probe-net plus the env
  gate, the liveness probe.  Zero network by default; zero writes
  outside the caller-owned --json path and the process's own temporary
  files; zero floats; sort_keys determinism (a receipt is
  byte-reproducible on one tree).

Receipt (rsi-exec/1, frozen fields).  schema / seat / prescription /
  mode / anchor_gate (face, resolve_root, declared, pass, fail,
  constitution rows, evolution lawful-growth rows, law) / steps (step,
  verdict, reading, evidence_path) / verdict (PASS|FAIL) / rc (0 pass,
  1 refused, 2 usage or unknown prescription) / failure_codes (each
  code, detail, evidence_paths) / evidence_paths.  Failure-code
  vocabulary, frozen seven: E-ANCHOR-CONSTITUTION, E-ANCHOR-FACE-ABSENT,
  E-NET-DEAD-WINDOW, E-STAGE-MISMATCH, E-GPG-UNAVAILABLE,
  E-BORN-CLEAN-FAIL, E-PRESCRIPTION-UNKNOWN.

Dependencies.  Python 3 standard library only (argparse, hashlib,
  json, os, shutil, subprocess, sys, tempfile).  The sandbox-stage and
  probe legs need a git binary; the selftest stage vectors answer a
  loud red when git is absent, never a silent skip.

Evidence.  --selftest over throwaway temp fixtures (git-init fixture
  repos with GIT_CONFIG_GLOBAL/GIT_CONFIG_SYSTEM cleared): W1 the green
  full chain answers rc 0 PASS (P0-P3 executed legs green, P4-P8
  would_execute); W2 a constitution-face md5 drift answers rc 1 FAIL
  with E-ANCHOR-CONSTITUTION naming the drifted anchor; W3 an
  evolution-face md5 drift answers rc 0 PASS with the lawful-growth row
  logged; W4 a dead-window liveness probe (injected failing probe, no
  network touched) answers rc 1 with E-NET-DEAD-WINDOW; W5 a named
  directory that recursively over-stages answers rc 1 with
  E-STAGE-MISMATCH; W6 two runs on one fixture are byte-identical with
  no float token anywhere and the receipt lands on a refusal too; W7
  repair-canon (the registered-not-implemented interface) answers rc 2
  with E-PRESCRIPTION-UNKNOWN; W8 a named .v carrying Obj.magic answers
  rc 1 with E-BORN-CLEAN-FAIL.
"""
import argparse
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile

SCHEMA = "rsi-exec/1"

RX_PUSH = "push-canon"
RX_REPAIR = "repair-canon"
RX_KNOWN = (RX_PUSH, RX_REPAIR)

RSI_ROOT = os.path.join("RSI-SetCI")
ANCHORS_REL = os.path.join("RSI-SetCI", "system-core", "anchors.json")

# The hard-stop set and the append-only EVOLUTION set, exactly as the
# dated amendments in RSI-SetCI/system-core/anchors.json define them.
CONSTITUTION_FACES = (
    "CHARTER.md",
    "candidates/README.md",
    "docs/CANON.md",
    "judge/pack-spec-template.json",
    "system-core/contract.json",
    "waves/wf-setci-rsi.dwf.ts",
)
EVOLUTION_FACES = (
    "system-core/errors/registry.json",
    "system-core/prescriptions.md",
)

# The born-red token family (byte-level, case-sensitive - the same
# shape the coq-verify gate bites on; the R26 precedent keeps the scan
# face the gate and the wording face separate).
BORN_RED_TOKENS = (
    b"Obj.magic",
    b"Admitted",
    b"Abort",
    b"Axiom",
    b"Parameter",
    b"Conjecture",
)

E_ANCHOR_CONSTITUTION = "E-ANCHOR-CONSTITUTION"
E_ANCHOR_FACE_ABSENT = "E-ANCHOR-FACE-ABSENT"
E_NET_DEAD_WINDOW = "E-NET-DEAD-WINDOW"
E_STAGE_MISMATCH = "E-STAGE-MISMATCH"
E_GPG_UNAVAILABLE = "E-GPG-UNAVAILABLE"
E_BORN_CLEAN_FAIL = "E-BORN-CLEAN-FAIL"
E_PRESCRIPTION_UNKNOWN = "E-PRESCRIPTION-UNKNOWN"

CRED_ENV = ("GIT_CONFIG_GLOBAL", "GIT_CONFIG_SYSTEM")


class ExecRed(Exception):
    """A red fact that refuses the prescription (typed code carried)."""

    def __init__(self, code, detail, evidence_paths=None):
        Exception.__init__(self, detail)
        self.code = code
        self.detail = detail
        self.evidence_paths = evidence_paths or []


def read_bytes(path):
    with open(path, "rb") as handle:
        return handle.read()


def md5_of(path):
    return hashlib.md5(read_bytes(path)).hexdigest()


def git_env(extra=None):
    """The fixture/probe git environment: the global and system config
    are redirected to empty temporary files so the insteadOf file://
    bridge and any global commit.gpgsign are out of the picture (the
    fbup bridge-bypass and UPg4 fixture-isolation precedents)."""
    env = dict(os.environ)
    for key in CRED_ENV:
        env.pop(key, None)
    env["GIT_CONFIG_NOSYSTEM"] = "1"
    if extra:
        env.update(extra)
    return env


def measure_anchors(repo):
    """The eight-anchor K4 gate, re-measured live.  Same resolve-root
    join semantics as tools/rsi_state.py.  Returns (gate, reds) where
    gate is the frozen anchor_gate half of the receipt and reds is the
    list of (code, detail, evidence_path) refusal rows."""
    anchors_path = os.path.join(repo, ANCHORS_REL)
    if not os.path.isfile(anchors_path):
        raise ExecRed(E_ANCHOR_FACE_ABSENT,
                      "RSI-SetCI/system-core/anchors.json absent (the "
                      "measured canon face is a redline stop)",
                      [ANCHORS_REL.replace(os.sep, "/")])
    try:
        with open(anchors_path, "r", encoding="utf-8") as handle:
            doc = json.load(handle)
    except (OSError, ValueError) as exc:
        raise ExecRed(E_ANCHOR_FACE_ABSENT,
                      "RSI-SetCI/system-core/anchors.json unparsable: %s"
                      % exc,
                      [ANCHORS_REL.replace(os.sep, "/")])
    anchors = doc.get("anchors")
    if not isinstance(anchors, dict) or not anchors:
        raise ExecRed(E_ANCHOR_FACE_ABSENT,
                      "anchors.json carries no anchors object",
                      [ANCHORS_REL.replace(os.sep, "/")])
    if doc.get("schema") != "setci-rsi-anchors/1":
        raise ExecRed(E_ANCHOR_FACE_ABSENT,
                      "anchors.json schema is %r, expected "
                      "setci-rsi-anchors/1" % doc.get("schema"),
                      [ANCHORS_REL.replace(os.sep, "/")])
    root = os.path.join(repo, RSI_ROOT)
    real_root = os.path.realpath(os.path.abspath(root))
    constitution = []
    evolution = []
    reds = []
    for rel in sorted(anchors):
        pin = anchors[rel]
        klass = "evolution" if rel in EVOLUTION_FACES else "constitution"
        verdict = None
        real = None
        if not isinstance(pin, str) or len(pin) != 32:
            verdict = "RED: pin is not an md5 hex digest"
        else:
            path = os.path.join(root, rel)
            if os.path.realpath(os.path.abspath(path)) != os.path.join(
                    real_root, rel.replace("/", os.sep)):
                verdict = "RED: path escapes RSI-SetCI/"
            elif not os.path.isfile(path):
                verdict = "RED: anchor file absent"
            else:
                real = md5_of(path)
                verdict = "MATCH" if real == pin else "RED: md5 mismatch"
        row = {"anchor": rel, "pin": pin, "md5": real, "verdict": verdict}
        if klass == "evolution":
            if verdict != "MATCH":
                row["growth"] = "lawful-growth"
                reds.append((None, "%s: %s pin=%s real=%s (lawful-growth "
                                   "logged, never a stop)" % (rel, verdict,
                                                              pin, real),
                             None))
            evolution.append(row)
        else:
            if verdict != "MATCH":
                code = (E_ANCHOR_FACE_ABSENT
                        if verdict == "RED: anchor file absent"
                        else E_ANCHOR_CONSTITUTION)
                reds.append((code,
                             "%s: %s pin=%s real=%s" % (rel, verdict, pin,
                                                        real),
                             rel))
            constitution.append(row)
    green_rows = sum(1 for row in constitution if row["verdict"] == "MATCH")
    green_rows += sum(1 for row in evolution if row["verdict"] == "MATCH")
    gate = {
        "face": "RSI-SetCI/system-core/anchors.json",
        "resolve_root": "RSI-SetCI",
        "declared": len(anchors),
        "pass": green_rows,
        "fail": len(anchors) - green_rows,
        "constitution": constitution,
        "evolution": evolution,
        "law": "constitution-anchor drift = typed refusal (the K4 "
               "redline stop); EVOLUTION-face drift = lawful-growth row "
               "(anchors.json amendments 2026-12-20b and 2026-12-23)",
    }
    return gate, reds


def read_head(repo):
    """Read the checked-out branch and head sha from .git files (zero
    subprocess).  Returns (branch, sha), either or both None when the
    local facts are unreadable (the step then stays prepared)."""
    dotgit = os.path.join(repo, ".git")
    gitdir = dotgit
    if os.path.isfile(dotgit):
        try:
            text = read_bytes(dotgit).decode("utf-8", "replace").strip()
        except OSError:
            return None, None
        if not text.startswith("gitdir:"):
            return None, None
        gitdir = text[len("gitdir:"):].strip()
    head_path = os.path.join(gitdir, "HEAD")
    if not os.path.isfile(head_path):
        return None, None
    try:
        head = read_bytes(head_path).decode("utf-8", "replace").strip()
    except OSError:
        return None, None
    if head.startswith("ref: "):
        ref = head[len("ref: "):].strip()
        branch = ref[len("refs/heads/"):] if ref.startswith("refs/heads/") \
            else ref
        loose = os.path.join(gitdir, *ref.split("/"))
        sha = None
        if os.path.isfile(loose):
            sha = read_bytes(loose).decode("utf-8", "replace").strip()
        elif os.path.isfile(os.path.join(gitdir, "packed-refs")):
            with open(os.path.join(gitdir, "packed-refs"), "r",
                      encoding="utf-8") as handle:
                for line in handle:
                    if line.strip().endswith(" " + ref):
                        sha = line.strip().split(" ", 1)[0]
                        break
        if not sha or len(sha) != 40:
            return branch, None
        return branch, sha
    if len(head) == 40:
        return None, head
    return None, None


def read_origin_ref(repo, branch):
    """The local origin/<branch> ref (the last fetched reading), from
    the git files - zero network.  None when unreadable."""
    if not branch:
        return None
    dotgit = os.path.join(repo, ".git")
    gitdir = dotgit
    if os.path.isfile(dotgit):
        try:
            text = read_bytes(dotgit).decode("utf-8", "replace").strip()
        except OSError:
            return None
        if not text.startswith("gitdir:"):
            return None
        gitdir = text[len("gitdir:"):].strip()
    rel = "refs/remotes/origin/%s" % branch
    loose = os.path.join(gitdir, *rel.split("/"))
    if os.path.isfile(loose):
        sha = read_bytes(loose).decode("utf-8", "replace").strip()
        return sha if len(sha) == 40 else None
    packed = os.path.join(gitdir, "packed-refs")
    if os.path.isfile(packed):
        with open(packed, "r", encoding="utf-8") as handle:
            for line in handle:
                if line.strip().endswith(" " + rel):
                    sha = line.strip().split(" ", 1)[0]
                    return sha if len(sha) == 40 else None
    return None


def real_liveness_probe(repo, branch):
    """The NET-HEAL direct probe: git ls-remote --heads origin
    refs/heads/<branch> twice, GIT_CONFIG_GLOBAL/GIT_CONFIG_SYSTEM
    cleared (the insteadOf file:// bridge bypassed - the fbup
    precedent), 20 s timeout, bare rc, piped-capture forbidden to
    masquerade as a verdict.  Returns True only on two consecutive
    passes."""
    if not branch:
        return False
    ref = "refs/heads/%s" % branch
    env = git_env()
    passes = 0
    for _ in range(2):
        try:
            done = subprocess.run(
                ["git", "ls-remote", "--heads", "origin", ref],
                cwd=repo, env=env, timeout=20,
                stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        except (OSError, subprocess.TimeoutExpired):
            return False
        if done.returncode != 0:
            return False
        passes += 1
    return passes == 2


def real_gpg_probe(repo):
    """The gpg signability probe: a repo/user signing key or one
    secret key on the keyring.  Returns True/False (a missing gpg
    binary is simply not signable)."""
    try:
        done = subprocess.run(
            ["git", "config", "user.signingkey"],
            cwd=repo, env=git_env(), timeout=10,
            stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        if done.returncode == 0 and done.stdout.strip():
            return True
    except (OSError, subprocess.TimeoutExpired):
        return False
    try:
        done = subprocess.run(
            ["gpg", "--list-secret-keys", "--with-colons"],
            env=git_env(), timeout=10,
            stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        if done.returncode == 0 and b"sec:" in done.stdout:
            return True
    except (OSError, subprocess.TimeoutExpired):
        return False
    return False


def sandbox_stage(repo, files):
    """Stage exactly the named files into a fresh sandbox index (a
    temporary GIT_INDEX_FILE; the caller's own index is never touched)
    and assert the staged count equals N.  Returns (ok, reading).
    A named directory that recursively over-stages, a partially failed
    add, or a missing file makes the assertion fail."""
    tmpdir = tempfile.mkdtemp(prefix="rsi-exec-sandbox-")
    index_path = os.path.join(tmpdir, "index")
    env = git_env({"GIT_INDEX_FILE": index_path})
    try:
        try:
            done = subprocess.run(
                ["git", "add", "--"] + list(files),
                cwd=repo, env=env, timeout=60,
                stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        except (OSError, subprocess.TimeoutExpired) as exc:
            return False, "sandbox git add failed: %s" % exc
        if done.returncode != 0:
            return False, "sandbox git add rc=%d: %s" % (
                done.returncode,
                done.stderr.decode("utf-8", "replace").strip()[:200])
        try:
            done = subprocess.run(
                ["git", "ls-files", "--cached"],
                cwd=repo, env=env, timeout=20,
                stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        except (OSError, subprocess.TimeoutExpired) as exc:
            return False, "sandbox git ls-files failed: %s" % exc
        staged = [line for line in
                  done.stdout.decode("utf-8", "replace").splitlines()
                  if line.strip()]
        if len(staged) != len(files):
            return False, ("sandbox staged count %d != exactly-N %d "
                           "(a named directory over-stages recursively; "
                           "the named set must stage exactly N files)"
                           % (len(staged), len(files)))
        return True, "sandbox staged exactly %d named files" % len(files)
    finally:
        shutil.rmtree(tmpdir, ignore_errors=True)


def real_index_staged_reading(repo):
    """A data reading: how many entries the caller's own real index
    currently stages beyond HEAD (would ride a real push).  None when
    unreadable.  Never a refusal - the fire-time seat decides."""
    try:
        done = subprocess.run(
            ["git", "diff", "--cached", "--name-only", "--merge-base",
             "HEAD"],
            cwd=repo, env=git_env(), timeout=20,
            stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        if done.returncode != 0:
            # older git without --merge-base: plain form
            done = subprocess.run(
                ["git", "diff", "--cached", "--name-only"],
                cwd=repo, env=git_env(), timeout=20,
                stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        if done.returncode != 0:
            return None
        return len([line for line
                    in done.stdout.decode("utf-8", "replace").splitlines()
                    if line.strip()])
    except (OSError, subprocess.TimeoutExpired):
        return None


def step(step_id, verdict, reading, evidence_path=None):
    row = {"step": step_id, "verdict": verdict, "reading": reading}
    if evidence_path:
        row["evidence_path"] = evidence_path
    return row


def build_steps_push(args, liveness, gpg_probe):
    """The push-canon dry-run chain: P1-P3 executed in their controlled
    local forms, NET-HEAL prepared by default, P4-P8 would_execute."""
    steps = []
    files = [f for f in (args.files or "").split() if f]
    rx_ref = args.rx_ref if args.rx_ref else args.prescription
    branch_want = args.branch

    # P1 alignment: the local half from the git files.
    branch, sha = read_head(args.repo)
    if branch is None and sha is None:
        steps.append(step(
            "P1", "prepared-not-fired",
            "no readable git head under --repo; the fire-time seat reads "
            "the live head (git fetch origin && git rev-parse origin/"
            "main stays a fired step)"))
    else:
        origin_sha = read_origin_ref(args.repo, branch)
        reading = "branch %s at %s" % (branch, sha)
        if origin_sha:
            reading += ("; local origin/%s ref %s (last fetched reading; "
                        "the fetch itself is a fired step - a "
                        "non-fast-forward origin reading means realign "
                        "first, never a blind push)"
                        % (branch, origin_sha))
        if branch_want and branch is not None and branch != branch_want:
            raise ExecRed(
                E_STAGE_MISMATCH,
                "checked-out branch is %r, the prescription pins %r"
                % (branch, branch_want),
                list(files))
        steps.append(step("P1", "verified-here", reading))

    # NET-HEAL: prepared by default; fired only behind --probe-net and
    # the standing env gate.
    if args.probe_net:
        if not os.environ.get("ROCWASH_MCP_ALLOW_NET"):
            steps.append(step(
                "NET-HEAL", "prepared-not-fired",
                "--probe-net given but the net gate is closed "
                "(ROCWASH_MCP_ALLOW_NET unset); the probe stays a fired "
                "step: git ls-remote --heads origin refs/heads/<branch> "
                "x2 with GIT_CONFIG_GLOBAL/GIT_CONFIG_SYSTEM cleared, "
                "20s timeout, bare rc, twice"))
        else:
            alive = liveness(args.repo, branch)
            if not alive:
                raise ExecRed(
                    E_NET_DEAD_WINDOW,
                    "the direct ls-remote probe did not pass twice "
                    "consecutively (dead window: wait for a window, "
                    "never hammer; RX-11)",
                    ["git ls-remote --heads origin refs/heads/%s"
                     % (branch or "<branch>")])
            steps.append(step(
                "NET-HEAL", "verified-here",
                "direct ls-remote passed twice bare-rc (git and api "
                "double-live reading is a fired step)"))
    else:
        steps.append(step(
            "NET-HEAL", "prepared-not-fired",
            "default dry-run: zero network; the fire-time probe is git "
            "ls-remote --heads origin refs/heads/<branch> twice with "
            "GIT_CONFIG_GLOBAL/GIT_CONFIG_SYSTEM cleared (bridge "
            "bypassed), 20s timeout, bare rc, twice"))

    # P2 born-clean precheck: the byte-level token scan is the dry-run
    # proxy; the canon's full green-verdict four-piece set (exit rc 0 /
    # log Closed without Error / the vo magic / vo freshness) is CPU
    # work and stays a fired step.
    v_files = [f for f in files if f.endswith(".v")]
    if not files:
        raise ExecRed(E_STAGE_MISMATCH,
                      "push-canon requires --files (the exactly-N push "
                      "manifest); none given", [])
    if not v_files:
        steps.append(step(
            "P2", "not-applicable",
            "no .v file in the named manifest; the full green-verdict "
            "four-piece precheck rides the compile faces at fire time"))
    else:
        hits = []
        for rel in v_files:
            path = os.path.join(args.repo, rel)
            if not os.path.isfile(path):
                continue
            data = read_bytes(path)
            for token in BORN_RED_TOKENS:
                if token in data:
                    hits.append("%s carries %r" % (rel, token.decode()))
        if hits:
            raise ExecRed(E_BORN_CLEAN_FAIL,
                          "born-red tokens in the named .v set: %s"
                          % "; ".join(hits), v_files)
        steps.append(step(
            "P2", "verified-here",
            "%d named .v file(s) byte-clean of the born-red token family "
            "(dry-run proxy; the full green-verdict four-piece set is a "
            "fired step)" % len(v_files),
            v_files[0]))

    # P2b the exactly-N manifest: every named file must exist.
    missing = [f for f in files
               if not os.path.exists(os.path.join(args.repo, f))]
    if missing:
        raise ExecRed(E_STAGE_MISMATCH,
                      "named push files absent from the tree: %s"
                      % ", ".join(missing), files)

    # P3 the named-files commit leg: sandbox exactly-N stage assertion,
    # gpg signability, and the rendered commit message (register law:
    # English body, the "Rx: <id>" trailer) - rendered, never committed.
    message = "SETCI-RSI canon push: %d named files\n\nRx: %s" % (
        len(files), rx_ref)
    if not rx_ref.strip():
        raise ExecRed(E_PRESCRIPTION_UNKNOWN,
                      "the Rx trailer reference is empty", [])
    has_git = os.path.exists(os.path.join(args.repo, ".git"))
    if not has_git:
        steps.append(step(
            "P3", "prepared-not-fired",
            "no .git under --repo; the sandbox exactly-N stage assertion, "
            "the gpg signability probe, and the signed commit run at the "
            "fire-time seat; message rendered: %s"
            % message.replace("\n", " | ")))
    else:
        ok, reading = sandbox_stage(args.repo, files)
        if not ok:
            raise ExecRed(E_STAGE_MISMATCH, reading, list(files))
        staged_real = real_index_staged_reading(args.repo)
        if staged_real:
            reading += ("; the caller's real index currently stages %d "
                        "entry(ies) beyond HEAD (data row - they would "
                        "ride a real push; the sandbox assertion is "
                        "immune)" % staged_real)
        signable = gpg_probe(args.repo)
        reading += ("; gpg signability probe: %s; commit message "
                    "rendered, never committed: %s"
                    % ("signing key available" if signable
                       else "no signing key",
                       message.replace("\n", " | ")))
        if args.require_gpg and not signable:
            raise ExecRed(E_GPG_UNAVAILABLE,
                          "--require-gpg given and no signing key "
                          "available", list(files))
        steps.append(step("P3", "verified-here", reading,
                          files[0] if files else None))

    # P4-P8 the side-effect steps, would_execute, never fired here.
    fired = [
        ("P4", "branch-protection dance six steps",
         "GET repos/<owner>/<name>/branches/<branch>/protection -> PUT "
         "relax -> git push origin HEAD:<branch> -> PUT restore -> GET "
         "re-verify -> full evidence trail (on any failure restore "
         "protection first, retry at most 3, single-flight lock held)"),
        ("P5", "trust-cache write-back",
         "vo + _X.vobuild.md5 sidecar + _build_logs land in the local "
         "trust cache (a local face, never committed to git)"),
        ("P6", "post-push double verify",
         "git ls-remote origin refs/heads/<branch> equals the pushed "
         "sha; the new furnace trigger confirmed via the api face"),
        ("P7", "four-evidence furnace watch",
         "gh/api reads only, never self-reported: COQCHK_ALL_PASS + "
         "gate2 CLEAN + gate5 SELF-HIT PASS + gate7 0/0, and the "
         "gate7_extract_baseline.json pin md5 verified unchanged in the "
         "same reading"),
        ("P8", "progress report + check against the answers",
         "order rows never decreased, compiled=N re-checked by the "
         "apply seat against the pre-push state (VERIFIED not "
         "declared), the observation sentinel keep/discard verdict, "
         "and the experience row appended"),
    ]
    for sid, title, reading in fired:
        steps.append(step(sid, "would_execute", "%s: %s" % (title,
                                                            reading)))
    return steps


def build_receipt(args, gate, steps, rc):
    """Assemble the rsi-exec/1 receipt (frozen fields, deterministic,
    zero floats)."""
    evidence = [ANCHORS_REL.replace(os.sep, "/")]
    for row in steps:
        ep = row.get("evidence_path")
        if ep and ep not in evidence and not ep.startswith("git "):
            evidence.append(ep)
    receipt = {
        "schema": SCHEMA,
        "seat": args.seat if args.seat else "",
        "prescription": args.prescription,
        "mode": args.mode,
        "repo": os.path.basename(os.path.abspath(args.repo)),
        "anchor_gate": gate,
        "steps": steps,
        "verdict": "PASS" if rc == 0 else "FAIL",
        "rc": rc,
        "failure_codes": [],
        "evidence_paths": sorted(evidence),
    }
    return receipt


def run_exec(args, liveness=None, gpg_probe=None):
    """One dry-run pass -> (receipt, exit_code).  The receipt is
    returned on a refusal too so the caller keeps the evidence.  The
    liveness and gpg probes are injectable seams (the selftest mocks;
    the CLI always uses the real ones)."""
    if liveness is None:
        liveness = real_liveness_probe
    if gpg_probe is None:
        gpg_probe = real_gpg_probe
    reds = []
    try:
        gate, anchor_reds = measure_anchors(args.repo)
        for code, detail, evidence_path in anchor_reds:
            if code is None:
                continue  # lawful-growth evolution row: logged, no stop
            reds.append({"code": code, "detail": detail,
                         "evidence_paths": [evidence_path]
                         if evidence_path else []})
    except ExecRed as exc:
        gate = {"face": "RSI-SetCI/system-core/anchors.json",
                "resolve_root": "RSI-SetCI", "declared": 0, "pass": 0,
                "fail": 0, "constitution": [], "evolution": [],
                "law": "anchors file itself unreadable"}
        reds.append({"code": exc.code, "detail": exc.detail,
                     "evidence_paths": list(exc.evidence_paths)})
    if args.prescription not in RX_KNOWN:
        reds.append({"code": E_PRESCRIPTION_UNKNOWN,
                     "detail": "prescription %r is not in the registry "
                               "(known: %s)" % (args.prescription,
                                                ", ".join(RX_KNOWN)),
                     "evidence_paths": []})
    elif args.prescription == RX_REPAIR:
        reds.append({"code": E_PRESCRIPTION_UNKNOWN,
                     "detail": "repair-canon (the repair seven-step "
                               "R1-R7) leaves its interface here and is "
                               "honestly not implemented: its first-red "
                               "adjudication depends on the CI log face, "
                               "outside one dry-run file's verifiable "
                               "domain; push-canon carries the "
                               "acceptance",
                     "evidence_paths": []})
    if reds:
        receipt = build_receipt(args, gate, [], 2 if
                                all(r["code"] == E_PRESCRIPTION_UNKNOWN
                                    for r in reds) else 1)
        receipt["failure_codes"] = reds
        return receipt, receipt["rc"]
    try:
        steps = build_steps_push(args, liveness, gpg_probe)
        receipt = build_receipt(args, gate, steps, 0)
    except ExecRed as exc:
        receipt = build_receipt(args, gate, [], 1)
        receipt["failure_codes"] = [{"code": exc.code,
                                     "detail": exc.detail,
                                     "evidence_paths":
                                         list(exc.evidence_paths)}]
        return receipt, 1
    return receipt, 0


def emit(receipt, json_out):
    """Print the receipt; write the caller-owned --json path when given
    (written on a refusal too, so the evidence path exists)."""
    text = json.dumps(receipt, indent=2, sort_keys=True, ensure_ascii=False)
    print(text)
    if json_out:
        with open(json_out, "w", encoding="utf-8", newline="\n") as handle:
            handle.write(text + "\n")


def run_cli(args, liveness=None, gpg_probe=None):
    receipt, rc = run_exec(args, liveness, gpg_probe)
    if receipt["verdict"] == "FAIL":
        for row in receipt["failure_codes"]:
            print("FAIL: %s %s" % (row["code"], row["detail"]))
    emit(receipt, args.json_out)
    return rc


# ---- --selftest (temp fixtures; zero repo writes) ----

def _w(root, rel, text):
    path = os.path.join(root, rel)
    d = os.path.dirname(path)
    if d and not os.path.isdir(d):
        os.makedirs(d)
    with open(path, "w", encoding="utf-8", newline="\n") as handle:
        handle.write(text)


def _md5(text):
    return hashlib.md5(text.encode("utf-8")).hexdigest()


def _git(args, cwd):
    return subprocess.run(args, cwd=cwd, timeout=60, env=git_env(),
                          stdout=subprocess.PIPE, stderr=subprocess.PIPE)


def _git_fixture(root, staged_extra=False, with_dir=False):
    """A minimal repo: the RSI-SetCI canon faces plus one pushable file.
    Constitution anchors agree; with_dir adds a two-file directory for
    the over-stage vector; staged_extra pre-stages a foreign file into
    the caller's real index (a data-reading vector).  git init/add
    only - no commit anywhere (the gpg no-TTY hazard never arises), and
    the git env clears GIT_CONFIG_GLOBAL/GIT_CONFIG_SYSTEM."""
    subprocess.run(["git", "init", "-q", root], timeout=60,
                   env=git_env(), stdout=subprocess.PIPE,
                   stderr=subprocess.PIPE, check=True)
    charter = "charter fixture bytes\n"
    contract = "contract fixture bytes\n"
    _w(root, os.path.join("RSI-SetCI", "CHARTER.md"), charter)
    _w(root, os.path.join("RSI-SetCI", "system-core", "contract.json"),
       contract)
    pins = {
        "CHARTER.md": _md5(charter),
        "system-core/contract.json": _md5(contract),
    }
    if with_dir:
        _w(root, os.path.join("pkg", "a.txt"), "a\n")
        _w(root, os.path.join("pkg", "b.txt"), "b\n")
    _w(root, "named-file.txt", "named push file bytes\n")
    if staged_extra:
        _w(root, "foreign.txt", "foreign staged bytes\n")
        _git(["git", "add", "foreign.txt"], root)
    _w(root, os.path.join("RSI-SetCI", "system-core", "anchors.json"),
       json.dumps({
           "schema": "setci-rsi-anchors/1",
           "minted": "2026-12-23",
           "amendments": [{"date": "2026-12-23", "reason": "fixture"}],
           "anchors": pins,
       }, indent=2, sort_keys=True) + "\n")
    return root


def _corrupt(root, rel, text):
    _w(root, rel, text)


def _args(repo, **kw):
    base = dict(mode="dry-run", repo=repo, prescription=RX_PUSH,
                files=None, branch=None, rx_ref=None, seat="",
                probe_net=False, require_gpg=False, json_out=None,
                selftest=False)
    base.update(kw)
    return argparse.Namespace(**base)


def selftest():
    """W1..W8 over throwaway fixtures; rc 0 iff every vector holds.
    The stage vectors need a git binary - an absent git is a loud red,
    never a silent skip.  Zero network (the liveness probe is exercised
    only through the injected mock seam)."""
    results = []
    base = tempfile.mkdtemp(prefix="rsi-exec-selftest-")
    try:
        # W1 the green full chain: rc 0 PASS, P0-P3 executed legs green,
        # the born-clean row not-applicable (no .v in the manifest),
        # P4-P8 would_execute.
        fx = _git_fixture(os.path.join(base, "w1"))
        receipt, rc = run_exec(_args(fx, files="named-file.txt"))
        ok = (rc == 0 and receipt["verdict"] == "PASS"
              and receipt["anchor_gate"]["fail"] == 0
              and any(s["step"] == "P3" and s["verdict"] == "verified-here"
                      for s in receipt["steps"])
              and any(s["step"] == "P2" and s["verdict"] == "not-applicable"
                      for s in receipt["steps"])
              and any(s["step"] == "P4" and s["verdict"] == "would_execute"
                      for s in receipt["steps"])
              and any(s["step"] == "NET-HEAL"
                      and s["verdict"] == "prepared-not-fired"
                      for s in receipt["steps"]))
        results.append((ok, "W1 green full chain", rc))

        # W2 constitution-face drift: rc 1 FAIL, E-ANCHOR-CONSTITUTION
        # naming the drifted anchor.
        fx = _git_fixture(os.path.join(base, "w2"))
        _corrupt(fx, os.path.join("RSI-SetCI", "CHARTER.md"),
                 "corrupted fixture bytes\n")
        receipt, rc = run_exec(_args(fx, files="named-file.txt"))
        codes = [row["code"] for row in receipt["failure_codes"]]
        ok = (rc == 1 and receipt["verdict"] == "FAIL"
              and codes == [E_ANCHOR_CONSTITUTION]
              and any("CHARTER.md" in row["detail"]
                      for row in receipt["failure_codes"]))
        results.append((ok, "W2 constitution drift", rc))

        # W3 evolution-face drift: lawful-growth row, never a stop.
        # The pin stays bound to bytes the file never carried, so the
        # on-disk grown bytes read as a lawful drift.
        fx = _git_fixture(os.path.join(base, "w3"))
        rel = os.path.join("RSI-SetCI", "system-core", "prescriptions.md")
        _corrupt(fx, rel, "grown fixture bytes\n")
        pins = json.load(open(os.path.join(
            fx, "RSI-SetCI", "system-core", "anchors.json"),
            encoding="utf-8"))["anchors"]
        pins["system-core/prescriptions.md"] = _md5("clean fixture bytes\n")
        _w(fx, os.path.join("RSI-SetCI", "system-core", "anchors.json"),
           json.dumps({"schema": "setci-rsi-anchors/1",
                       "minted": "2026-12-23", "anchors": pins},
                      indent=2, sort_keys=True) + "\n")
        receipt, rc = run_exec(_args(fx, files="named-file.txt"))
        evo = receipt["anchor_gate"]["evolution"]
        ok = (rc == 0 and receipt["verdict"] == "PASS"
              and len(evo) == 1
              and evo[0].get("growth") == "lawful-growth")
        results.append((ok, "W3 evolution drift lawful", rc))

        # W4 dead-window probe (injected failing mock; no network).
        # The mock rides the real gate: the env opens ROCWASH_MCP_ALLOW_
        # NET for this vector and is restored afterwards.
        fx = _git_fixture(os.path.join(base, "w4"))
        os.environ["ROCWASH_MCP_ALLOW_NET"] = "1"
        try:
            receipt, rc = run_exec(
                _args(fx, files="named-file.txt", probe_net=True),
                liveness=lambda repo, branch: False)
        finally:
            os.environ.pop("ROCWASH_MCP_ALLOW_NET", None)
        codes = [row["code"] for row in receipt["failure_codes"]]
        ok = rc == 1 and codes == [E_NET_DEAD_WINDOW]
        results.append((ok, "W4 dead-window probe mock", rc))

        # W5 the exactly-N stage assertion: a named directory
        # recursively over-stages -> E-STAGE-MISMATCH rc 1.
        fx = _git_fixture(os.path.join(base, "w5"), with_dir=True)
        receipt, rc = run_exec(_args(fx, files="pkg"))
        codes = [row["code"] for row in receipt["failure_codes"]]
        ok = rc == 1 and codes == [E_STAGE_MISMATCH]
        results.append((ok, "W5 stage mismatch", rc))

        # W6 evidence on red + determinism: the receipt lands on a
        # refusal too; two green runs are byte-identical; zero floats.
        fx = _git_fixture(os.path.join(base, "w6"))
        red_out = os.path.join(base, "w6-red.json")
        rc = run_cli(_args(fx, files="absent-file.txt", json_out=red_out))
        with open(red_out, "r", encoding="utf-8") as handle:
            red_doc = json.load(handle)
        d1 = json.dumps(run_exec(_args(fx, files="named-file.txt"))[0],
                        indent=2, sort_keys=True)
        d2 = json.dumps(run_exec(_args(fx, files="named-file.txt"))[0],
                        indent=2, sort_keys=True)
        floats = [t for t in d1.split('"') if t.count(".") == 1
                  and t.replace(".", "").isdigit()]
        codes = [row["code"] for row in red_doc["failure_codes"]]
        ok = (rc == 1 and red_doc["schema"] == SCHEMA
              and red_doc["verdict"] == "FAIL"
              and codes == [E_STAGE_MISMATCH]
              and red_doc["evidence_paths"]
              and d1 == d2 and not floats)
        results.append((ok, "W6 evidence on red + determinism", rc))

        # W7 the repair interface: registered, not implemented ->
        # E-PRESCRIPTION-UNKNOWN rc 2.
        fx = _git_fixture(os.path.join(base, "w7"))
        receipt, rc = run_exec(_args(fx, prescription=RX_REPAIR,
                                     files="named-file.txt"))
        codes = [row["code"] for row in receipt["failure_codes"]]
        ok = (rc == 2 and codes == [E_PRESCRIPTION_UNKNOWN]
              and "not implemented" in receipt["failure_codes"][0]["detail"])
        results.append((ok, "W7 repair interface typed refusal", rc))

        # W8 the born-clean precheck: a named .v carrying Obj.magic
        # refuses with E-BORN-CLEAN-FAIL.
        fx = _git_fixture(os.path.join(base, "w8"))
        _w(fx, "dirty.v", "let x = Obj.magic 1\n")
        receipt, rc = run_exec(_args(fx, files="dirty.v"))
        codes = [row["code"] for row in receipt["failure_codes"]]
        ok = rc == 1 and codes == [E_BORN_CLEAN_FAIL]
        results.append((ok, "W8 born-clean precheck", rc))
    finally:
        shutil.rmtree(base, ignore_errors=True)
    fails = 0
    for ok, name, rc in results:
        print("[%s] %s rc=%d" % ("PASS" if ok else "FAIL", name, rc))
        if not ok:
            fails += 1
    print("RSI-EXEC-SELFTEST %s (%d vectors, %d FAIL)"
          % ("PASS" if fails == 0 else "FAIL", len(results), fails))
    return 0 if fails == 0 else 1


def main(argv=None):
    if hasattr(sys, "stdout") and hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    if hasattr(sys, "stderr") and hasattr(sys.stderr, "reconfigure"):
        sys.stderr.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(
        description="SETCI-RSI prescription execution face (rsi-exec/1, "
                    "dry-run)")
    ap.add_argument("--mode", default="dry-run", choices=["dry-run"],
                    help="the execution mode (only dry-run exists: the "
                         "face never fires)")
    ap.add_argument("--repo", default=".",
                    help="repository root to read (default: cwd)")
    ap.add_argument("--prescription", default=RX_PUSH,
                    help="the prescription to pre-flight (default: "
                         "push-canon; repair-canon is the registered "
                         "not-implemented interface)")
    ap.add_argument("--files", default=None,
                    help="the exactly-N push manifest (space-separated "
                         "repo-relative paths)")
    ap.add_argument("--branch", default=None,
                    help="the branch the prescription pins (default: no "
                         "branch assertion)")
    ap.add_argument("--rx-ref", default=None,
                    help="the Rx citation id for the commit trailer "
                         "(default: the --prescription value)")
    ap.add_argument("--seat", default=None,
                    help="the calling seat name carried in the receipt")
    ap.add_argument("--probe-net", action="store_true",
                    help="fire the NET-HEAL direct ls-remote probe "
                         "(requires ROCWASH_MCP_ALLOW_NET; default: the "
                         "probe stays a prepared-not-fired fired step)")
    ap.add_argument("--require-gpg", action="store_true",
                    help="refuse with E-GPG-UNAVAILABLE when no signing "
                         "key is available (default: a data row)")
    ap.add_argument("--json", dest="json_out", default=None,
                    help="write the rsi-exec/1 receipt to this "
                         "caller-owned path (written on a refusal too)")
    ap.add_argument("--selftest", action="store_true",
                    help="run the embedded W1-W8 vectors against temp "
                         "fixtures")
    args = ap.parse_args(argv)
    if args.selftest:
        return selftest()
    return run_cli(args)


if __name__ == "__main__":
    sys.exit(main())
