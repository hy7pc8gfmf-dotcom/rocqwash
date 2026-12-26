#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""rsi_exec.py - the SETCI-RSI prescription execution face (rsi-exec/1,
dry-run and fire-authorize).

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
  rows carrying the exact command shapes.  The face has no fire mode
  by design: nothing here executes P4-P8 - the fire-time seat replays
  the rendered command list after this face answers PASS.

The fire-authorization layer (mode fire-authorize).  The layer answers
  one question: may the fire-time seat replay the P4-P8 command list
  on this tree, now.  It is a check, never a fire - it does not
  execute P4-P8 (the release-after-authorization shape).  Authorizer
  law: the grant decision right stays with the standing adjudication
  chain (redline whitepaper > contract.json > CANON > wave order >
  seat ask, RSI-SetCI/docs/CANON.md); a provisional prescription's
  first push-face use needs two-seat review (CANON section-3);
  deviations escalate to the wave owner or the user, no seat
  self-interpretation (CANON section-4); the direct-push-versus-PR
  ruling stays reserved to the user (CONF-1, CANON section-5) - the
  layer verifies grants, it never decides that question.  Evidence
  conditions, all five, checked in order: (1) a verifiable request
  (--fire-request PATH, a caller-owned rsi-fire-request/1 JSON file
  carrying seat, authorizer, prescription, branch, named-files
  manifest with per-file sha256 or size+md5, rx-ref, grant statement,
  dated line, and the prior dry-run receipt path); (2) the grant
  scope (prescription, branch, files) equals the request exactly and
  the calling --seat equals the request seat (the requesting seat and
  the grantor identity stay distinct fields, never conflated); (3) a
  prior dry-run rsi-exec/1 PASS receipt matching the request on
  prescription, branch and named-files manifest, with
  anchor_gate.pass equal to anchor_gate.declared; (4) a live
  eight-anchor re-measure where every constitution row reads MATCH (a
  non-MATCH constitution row is E-FIRE-ANCHOR-DRIFT; EVOLUTION-face
  lawful-growth rows are logged and do not block); (5) the receipt's
  certified anchor md5s still equal the live re-measure and the
  request digests still match the live tree bytes.  On all green the
  layer renders the exact fire-time command list into the
  caller-owned --json receipt: the P4-P8 steps read
  authorized-for-fire, an AUTH step carries the requesting seat, the
  authorizer, the grant and its date, and the request and receipt
  paths join evidence_paths.  The fire-time seat replays that
  rendered list; this layer never does.  Every refusal still writes
  the receipt so the evidence lands.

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
  row and execution proceeds.  The fire-authorization check re-runs
  this same gate at check time; a non-MATCH constitution row answers
  the fire-time typed code E-FIRE-ANCHOR-DRIFT, and an absent or
  unparsable anchors file stays E-ANCHOR-FACE-ABSENT.

Interface.  python -I tools/rsi_exec.py --mode dry-run|fire-authorize
  [--repo DIR] [--prescription push-canon|repair-canon] [--files LIST]
  [--branch B] [--rx-ref ID] [--seat NAME] [--fire-request PATH]
  [--probe-net] [--require-gpg] [--json OUT] [--selftest].  In
  fire-authorize mode the request file is the sole input for
  prescription, branch, manifest and rx-ref (the CLI forms are
  dry-run inputs and are overridden from the verified request), and
  --seat must equal the request seat.  --prescription repair-canon
  leaves the interface and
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
  code, detail, evidence_paths) / evidence_paths.  mode reads dry-run
  or fire-authorize; a fire-authorize receipt carries the AUTH step
  and its P4-P8 steps read authorized-for-fire.  Failure-code
  vocabulary, frozen seven (dry-run): E-ANCHOR-CONSTITUTION,
  E-ANCHOR-FACE-ABSENT, E-NET-DEAD-WINDOW, E-STAGE-MISMATCH,
  E-GPG-UNAVAILABLE, E-BORN-CLEAN-FAIL, E-PRESCRIPTION-UNKNOWN; the
  heavy codes (rsi-exec-heavy/1) extend it for the three heavy
  dry-runs; four fire-authorization codes join them (fire-authorize):
  E-FIRE-NOT-AUTHORIZED, E-FIRE-RECEIPT-MISSING, E-FIRE-RECEIPT-STALE,
  E-FIRE-ANCHOR-DRIFT.

Heavy prescriptions (rsi-exec-heavy/1, the wave RW-UPG8-20261225 mount
  C).  Three dry-run prescriptions extend the registry, never mutating
  the two existing ones: RX_HEAVY = extract-filter-a (the A-rule
  extraction filter), print-block-prune (the tail audit-Print block
  removal), leafify-plan (the split pre-audit, bound to a route
  ticket).  Each answers its own receipt schema rsi-exec-heavy/1 - the
  push-canon P1-P8 step semantics genuinely do not transfer, so the
  shared top-level fields (schema / seat / prescription / mode / repo /
  rc / verdict / steps / failure_codes / evidence_paths, plus the
  anchor_gate block for the S1 reading) stay aligned with the frozen
  contract while the steps carry per-prescription payloads
  (kept_program_constants, plan_diff, plan).  Common P0 precheck, in a
  fixed order: S0 --boundary main|set is mandatory (missing or invalid
  is the rc 2 usage error E-BOUNDARY-REQUIRED - the flag is never
  defaulted to a guessed repo), S1 the eight-anchor K4 gate over the
  same anchors.json face (a constitution-anchor drift is the typed
  E-ANCHOR-CONSTITUTION rc 1; an EVOLUTION-face drift is a lawful-growth
  row), S2 zero network and zero target writes by default (pure static
  reads; the only spawn is the optional --verify-compile small probe,
  which runs the pinned coqc through the D-5 process-tree wrapper:
  direct binary with the opam bin PATH prefix, CREATE_NEW_PROCESS_GROUP,
  and on timeout taskkill /F /T plus a bounded re-drain - never a bare
  subprocess.run(timeout) around an opam exec wrapper, the measured
  orphan-grandchild deadlock).  Heavy failure codes extend, never
  mutate, the vocabulary: E-BOUNDARY-REQUIRED, E-TARGET-MISSING,
  E-EXTRACT-KEPT-EMPTY, E-PRINT-INSIDE-PROOF, E-ROUTE-TICKET-ABSENT,
  E-ROUTE-PRECONDITION, E-ROUTE-TICKET-STALE, E-SPLIT-THIN-SHELL,
  E-SPLIT-CANONICAL-MISSING, E-SPLIT-LAYER-INVERT, E-COQC-UNAVAILABLE.
  The static parse faces are approximations by construction and say so:
  keyword classification runs on comment-masked text, and the sort
  estimate (sort_est) is a substring estimate, never a sort proof.

Dependencies.  Python 3 standard library only (argparse, hashlib,
  json, os, re, shutil, subprocess, sys, tempfile).  The sandbox-stage
  and probe legs need a git binary; the selftest stage vectors answer a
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
  rc 1 with E-BORN-CLEAN-FAIL.  W9-W16 (the mount-C increment, byte-
  stable W1-W8 above): W9 extract-filter-a positive PASS (kept
  non-empty, would_execute rendered); W10 extract-filter-a target
  missing rc 1 E-TARGET-MISSING; W11 extract-filter-a on a proof-only
  file rc 1 E-EXTRACT-KEPT-EMPTY; W12 print-block-prune positive PASS
  with the plan diff and target byte-identity; W13 a Print inside a
  Proof body rc 1 E-PRINT-INSIDE-PROOF; W14 leafify-plan without a
  ticket rc 1 E-ROUTE-TICKET-ABSENT; W15 leafify-plan with a wrong-
  decision ticket rc 1 E-ROUTE-PRECONDITION, with a stale target
  binding rc 1 E-ROUTE-TICKET-STALE, and with the work-order section 4.3
  forged fixture (model_md5 "0"*32) rc 1 E-ROUTE-TICKET-STALE (bridge
  verification first, never a local re-implementation); W16 leafify-plan
  with a valid LeafifySplit ticket rc 0 PASS (plan emitted, target
  byte-identity; the W9 vector
  also asserts the boundary gate: a heavy prescription without
  --boundary answers rc 2 E-BOUNDARY-REQUIRED); W16b the legacy
  route-ticket/1 shape (no separated target_source_sha256 binding)
  rc 1 E-ROUTE-TICKET-LEGACY-LEAFIFY.  The fire vectors
  W17-W21 (the fire-authorization restore, byte-stable W1-W16 above):
  W17 an unauthorized fire request (no authorizer, no grant
  statement, or a request seat different from the calling seat)
  answers rc 1 with E-FIRE-NOT-AUTHORIZED; W18 a grant scoped to a
  different manifest answers rc 1 with E-FIRE-NOT-AUTHORIZED; W19 a
  request naming no prior receipt answers E-FIRE-RECEIPT-MISSING and
  a request against a receipt from another branch answers
  E-FIRE-RECEIPT-STALE; W20 an injected constitution-face drift
  answers rc 1 with E-FIRE-ANCHOR-DRIFT; W21 one green authorization
  pass is byte-identical across two runs, carries zero float tokens,
  and its P4-P8 steps read authorized-for-fire.
"""
import argparse
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

# The mount-A ticket bridge (engine/orchestrator/route_ticket.py) is
# the single ticket authority: the leafify leg verifies every ticket
# through it (work-order 20261226 section 4.3; never a local re-implementation).
_FACE_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_FACE_ORCH = os.path.join(_FACE_ROOT, "engine", "orchestrator")
if _FACE_ORCH not in sys.path:
    sys.path.insert(0, _FACE_ORCH)
import route_ticket  # noqa: E402  (path pinned two lines above)

SCHEMA = "rsi-exec/1"
SCHEMA_HEAVY = "rsi-exec-heavy/1"

RX_PUSH = "push-canon"
RX_REPAIR = "repair-canon"
# mount C (wave RW-UPG8-20261225): the three heavy dry-run
# prescriptions; the two existing faces keep their semantics untouched.
RX_HEAVY = ("extract-filter-a", "print-block-prune", "leafify-plan")
RX_KNOWN = (RX_PUSH, RX_REPAIR) + RX_HEAVY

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

# mount C heavy failure codes (extend, never mutate, the frozen seven).
E_BOUNDARY_REQUIRED = "E-BOUNDARY-REQUIRED"
E_TARGET_MISSING = "E-TARGET-MISSING"
E_EXTRACT_KEPT_EMPTY = "E-EXTRACT-KEPT-EMPTY"
E_PRINT_INSIDE_PROOF = "E-PRINT-INSIDE-PROOF"
E_ROUTE_TICKET_ABSENT = "E-ROUTE-TICKET-ABSENT"
E_ROUTE_PRECONDITION = "E-ROUTE-PRECONDITION"
E_ROUTE_TICKET_STALE = "E-ROUTE-TICKET-STALE"
# the legacy route-ticket/1 shape (no separated target_source_sha256
# binding) is refused for leafify execution (work-order 20261226 section 4.3:
# the observation-JSON domain is never compared against file bytes).
E_ROUTE_TICKET_LEGACY_LEAFIFY = "E-ROUTE-TICKET-LEGACY-LEAFIFY"
E_SPLIT_THIN_SHELL = "E-SPLIT-THIN-SHELL"
E_SPLIT_CANONICAL_MISSING = "E-SPLIT-CANONICAL-MISSING"
E_SPLIT_LAYER_INVERT = "E-SPLIT-LAYER-INVERT"
E_COQC_UNAVAILABLE = "E-COQC-UNAVAILABLE"

# the static declaration keywords of the two constant families (the
# A-rule classification surface; the parse is a static approximation by
# construction and says so in every receipt that uses it)
PROGRAM_KEYWORDS = ("Definition", "Fixpoint", "Function", "Instance",
                    "Record", "Inductive", "CoInductive")
PROOF_KEYWORDS = ("Theorem", "Lemma", "Corollary", "Proposition",
                  "Example", "Remark", "Fact")
DECL_LINE_RE = re.compile(
    r"^(%s)\s+([A-Za-z_][A-Za-z0-9_']*)"
    % "|".join(PROGRAM_KEYWORDS + PROOF_KEYWORDS))
PROOF_LINE_RE = re.compile(
    r"^(%s)\s+([A-Za-z_][A-Za-z0-9_']*)"
    % "|".join(PROOF_KEYWORDS))
PROGRAM_LINE_RE = re.compile(
    r"^(%s)\s+([A-Za-z_][A-Za-z0-9_']*)"
    % "|".join(PROGRAM_KEYWORDS))
PRINT_LINE_RE = re.compile(r"^Print(\s+Assumptions)?\s+"
                           r"([A-Za-z_][A-Za-z0-9_']*)\s*\.")
PROOF_OPEN_RE = re.compile(r"^Proof\b")
PROOF_CLOSE_RE = re.compile(r"^(Qed|Defined|Save|Abort)\b")
REQUIRE_LINE_RE = re.compile(
    r"^Require(\s+Export)?(\s+Import)?\s+([A-Za-z0-9_.]+)")
SHELL_LINE_RE = re.compile(
    r"^(Require|Import|Export|Declare(\s+ML)?)\b")
_EXTRACT_LINE_RE = re.compile(
    r"^Extract\s+(?:Constant|Inductive|Inlined\s+Code)\s+"
    r"([A-Za-z_][A-Za-z0-9_'.]*)")
_PROP_HINT_RE = re.compile(r"\b(Prop\s*[:.]|: Prop\b|\bProp\b)")
_SET_HINT_RE = re.compile(r"\b(Set|Type|bool|nat|N|Z|Q|list|option)\b")
_LEAF_TARGET_SIZE = 200  # the auto cut-candidate granularity (lines)

# The fire-authorization layer (mode fire-authorize): the four typed
# fire refusal codes and the request schema.  Each code is carried by
# real raise sites in the fire chain below - never a declared-only
# constant (the fake-merge residue this block once was is gone).
E_FIRE_NOT_AUTHORIZED = "E-FIRE-NOT-AUTHORIZED"
E_FIRE_RECEIPT_MISSING = "E-FIRE-RECEIPT-MISSING"
E_FIRE_RECEIPT_STALE = "E-FIRE-RECEIPT-STALE"
E_FIRE_ANCHOR_DRIFT = "E-FIRE-ANCHOR-DRIFT"
REQUEST_SCHEMA = "rsi-fire-request/1"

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


# --------------------------------------------------------------------------
# mount C (wave RW-UPG8-20261225): the heavy dry-run prescription layer
# --------------------------------------------------------------------------

def mask_v_comments(text):
    """Mask vernac comments and string literals with spaces (newlines
    preserved so line numbers stay stable).  A static approximation for
    keyword scanning: nested comments handled by depth, string bodies
    blanked.  The masker is the ONLY text transform; it never feeds a
    write."""
    out = []
    i = 0
    n = len(text)
    depth = 0
    while i < n:
        if depth == 0 and text.startswith("(*", i):
            depth = 1
            out.append("  ")
            i += 2
            continue
        if depth > 0:
            if text.startswith("(*", i):
                depth += 1
                out.append("  ")
                i += 2
                continue
            if text.startswith("*)", i):
                depth = max(0, depth - 1)
                out.append("  ")
                i += 2
                continue
            ch = text[i]
            out.append("\n" if ch == "\n" else " ")
            i += 1
            continue
        ch = text[i]
        if ch == '"':
            out.append('"')
            i += 1
            while i < n:
                if text[i] == '"' and text[i - 1] != "\\":
                    out.append('"')
                    i += 1
                    break
                out.append("\n" if text[i] == "\n" else " ")
                i += 1
            continue
        out.append(ch)
        i += 1
    return "".join(out)


def classify_constants(masked_text):
    """Static A-rule classification over comment-masked text: program
    (kept) vs proof (excluded) constants by line-start keyword, plus a
    substring sort estimate (sort_est) that is an approximation, never
    a sort proof.  Returns (kept, excluded) as sorted name lists with
    per-constant rows."""
    kept = []
    excluded = []
    for line in masked_text.splitlines():
        match = DECL_LINE_RE.match(line.strip())
        if match is None:
            continue
        keyword, name = match.group(1), match.group(2)
        if _PROP_HINT_RE.search(line) and keyword in PROOF_KEYWORDS:
            sort_est = "prop-est"
        elif keyword in PROOF_KEYWORDS:
            sort_est = "prop-est"
        elif _SET_HINT_RE.search(line):
            sort_est = "set-est"
        else:
            sort_est = "unknown-static"
        row = {"name": name, "keyword": keyword, "sort_est": sort_est}
        if keyword in PROGRAM_KEYWORDS:
            kept.append(row)
        else:
            excluded.append(row)
    return kept, excluded


def parse_driver_constants(driver_text):
    """The extraction-driver listed constants (Extract Constant /
    Inductive / Inlined Code targets).  Static line parse."""
    names = []
    for line in driver_text.splitlines():
        match = _EXTRACT_LINE_RE.match(line.strip())
        if match is not None:
            names.append(match.group(1).rstrip("."))
    return names


def sha256_of_file(path):
    return hashlib.sha256(read_bytes(path)).hexdigest()


def run_with_tree_timeout(cmd, timeout_s, cwd=None, env=None):
    """The D-5 process-tree wrapper: direct argv (never an opam exec
    wrapper - the measured orphan grandchild inherits the pipes and
    blocks the drain forever), CREATE_NEW_PROCESS_GROUP so the child
    roots its own group, and on timeout taskkill /F /T the whole tree
    followed by a bounded re-drain.  Returns (rc, stdout_bytes,
    stderr_bytes, timed_out).  Windows-only tree kill; on other systems
    the fallback kills the direct child (recorded honestly)."""
    creation = 0
    if hasattr(subprocess, "CREATE_NEW_PROCESS_GROUP"):
        creation = subprocess.CREATE_NEW_PROCESS_GROUP
    proc = subprocess.Popen(cmd, cwd=cwd, env=env,
                            stdout=subprocess.PIPE,
                            stderr=subprocess.PIPE,
                            creationflags=creation)
    timed_out = False
    try:
        out, err = proc.communicate(timeout=timeout_s)
    except subprocess.TimeoutExpired:
        timed_out = True
        _kill_tree(proc.pid)
        try:
            # bounded re-drain: once the tree is dead the pipes hit EOF
            # immediately; a second hang is discarded loudly
            out, err = proc.communicate(timeout=60)
        except subprocess.TimeoutExpired:
            out, err = b"", b""
    return proc.returncode, out, err, timed_out


def _kill_tree(pid):
    if os.name != "nt":
        try:
            subprocess.run(["kill", "-9", str(pid)], timeout=10,
                           stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        except (OSError, subprocess.TimeoutExpired):
            pass
        return
    try:
        subprocess.run(["taskkill", "/F", "/T", "/PID", str(pid)],
                       timeout=10, stdout=subprocess.PIPE,
                       stderr=subprocess.PIPE)
    except (OSError, subprocess.TimeoutExpired):
        pass


def _resolve_coqc():
    """The pinned coqc resolution: the ROCWASH_COQC env var only (no
    machine-pinned default path exists for this face - the path-law
    v0.6(3) precedent).  None when unset or not a file."""
    path = os.environ.get("ROCWASH_COQC")
    if path and os.path.isfile(path):
        return path
    return None


def _heavy_common(args, repo):
    """The common P0 precheck (S0/S1/S2), fixed order.  Returns
    (gate, steps, extras).  S0 the boundary gate (missing/invalid is a
    usage fault handled by the caller); S1 the eight-anchor K4 gate
    reusing the push-canon reader; S2 the zero-network / zero-target-
    write guarantee (a dry-run performs no spawn at all; --verify-
    compile is the one sanctioned small probe and runs through the D-5
    tree wrapper).  Raises ExecRed on an anchor refusal (rc 1)."""
    steps = []
    extras = {}
    gate, anchor_reds = measure_anchors(repo)
    for code, detail, evidence_path in anchor_reds:
        if code is not None:
            # a constitution-anchor drift (or an unreadable anchors
            # face) refuses the prescription; EVOLUTION-face rows carry
            # code None and stay lawful-growth
            raise ExecRed(code, detail,
                          [evidence_path] if evidence_path else [])
    green = sum(1 for row in gate["constitution"]
                if row["verdict"] == "MATCH")
    green += sum(1 for row in gate["evolution"]
                 if row["verdict"] == "MATCH")
    steps.append(step(
        "S1", "verified-here",
        "eight-anchor K4 gate re-measured live: %d/%d green "
        "(constitution drift = refusal, EVOLUTION drift = lawful-growth)"
        % (green, gate["declared"])))
    target_rel = args.target
    target_abs = os.path.join(repo, target_rel) if target_rel else None
    if not target_rel or not os.path.isfile(target_abs):
        raise ExecRed(E_TARGET_MISSING,
                      "--target %r is absent or not a file under --repo"
                      % (target_rel,),
                      [target_rel or "<unset>"])
    with open(target_abs, "rb") as handle:
        before_bytes = handle.read()
    extras["target_sha256"] = hashlib.sha256(before_bytes).hexdigest()
    extras["target_abs"] = target_abs
    extras["target_lines"] = before_bytes.decode("utf-8", "replace") \
        .splitlines()
    if args.verify_compile:
        coqc = _resolve_coqc()
        if coqc is None:
            raise ExecRed(E_COQC_UNAVAILABLE,
                          "--verify-compile given but no coqc binary is "
                          "resolvable (set ROCWASH_COQC; this face pins "
                          "no default path)",
                          [target_rel])
        probe_timeout = args.timeout_s if args.timeout_s else 60
        rc, _out, _err, timed_out = run_with_tree_timeout(
            [coqc, "-q", target_abs], probe_timeout)
        extras["probe"] = {"ran": True, "rc": rc,
                           "timed_out": timed_out,
                           "timeout_s": probe_timeout}
        steps.append(step(
            "S2", "verified-here" if rc == 0 and not timed_out
            else "red-is-data",
            "compile probe through the D-5 tree wrapper (direct binary, "
            "new process group, taskkill /F /T on timeout): rc=%d "
            "timed_out=%s" % (rc, str(timed_out).lower())))
    else:
        steps.append(step(
            "S2", "verified-here",
            "default dry-run: zero network, zero target writes, zero "
            "spawn; the optional compile probe stays prepared-not-fired "
            "(--verify-compile with ROCWASH_COQC and --timeout-s)"))
    return gate, steps, extras


def _leg_extract_filter(args, repo, extras):
    """The A-rule extraction filter dry-run: classify every constant,
    keep the program family, exclude the proof family, require a
    non-empty keep (no empty-keep fake green), render the driver rerun
    command template without executing it.  Returns (steps, payload)."""
    lines = extras["target_lines"]
    masked = mask_v_comments("\n".join(lines))
    kept, excluded = classify_constants(masked)
    driver_note = None
    driver_hits = []
    if args.driver:
        driver_abs = os.path.join(repo, args.driver)
        if os.path.isfile(driver_abs):
            driver_names = parse_driver_constants(
                read_bytes(driver_abs).decode("utf-8", "replace"))
            proof_names = {row["name"] for row in excluded}
            driver_hits = sorted(set(driver_names) & proof_names)
            driver_note = ("driver %s lists %d constant(s); %d proof "
                           "constant(s) leak into the extraction list"
                           % (args.driver, len(driver_names),
                              len(driver_hits)))
        else:
            driver_note = ("--driver %s is not a file under --repo; the "
                           "driver cross-check is skipped, named, never "
                           "guessed" % args.driver)
    steps = []
    payload = {"kept_program_constants": kept,
               "excluded_proof_constants": excluded}
    if driver_note:
        payload["driver_note"] = driver_note
        payload["driver_proof_const_hits"] = driver_hits
    if not kept:
        raise ExecRed(E_EXTRACT_KEPT_EMPTY,
                      "the A-rule filter keeps zero program constants "
                      "(%d proof constant(s) only); an empty keep is a "
                      "fake green and is refused"
                      % len(excluded),
                      [args.target])
    steps.append(step(
        "A1", "verified-here",
        "static A-rule classification over comment-masked text: %d "
        "program constant(s) kept, %d proof constant(s) excluded "
        "(sort_est values are substring estimates, not sort proofs)"
        % (len(kept), len(excluded)),
        args.target))
    rerun = ("regenerate the extraction driver keeping %d program "
             "constant(s) and excluding %d proof constant(s), then "
             "re-run: coqc -q <driver or target>"
             % (len(kept), len(excluded)))
    steps.append(step(
        "A2", "would_execute",
        "driver rerun template (rendered, never executed): %s" % rerun))
    payload["would_execute"] = [rerun]
    return steps, payload


def _leg_print_prune(args, repo, extras):
    """The tail audit-Print block prune dry-run: locate the trailing
    Print / Print Assumptions block on comment-masked lines, refuse any
    Print inside a Proof body, compute the prune interval and the line
    delta, emit the unified-diff plan text (never a target write) and
    the consumer-check hint.  Returns (steps, payload)."""
    lines = extras["target_lines"]
    masked_lines = mask_v_comments("\n".join(lines)).splitlines()
    print_rows = []
    inside_proof_at = None
    depth = 0
    proof_open_any = re.compile(r"\bProof\b")
    proof_close_any = re.compile(r"\b(Qed|Defined|Save|Abort)\b")
    for idx, masked in enumerate(masked_lines):
        stripped = masked.strip()
        # the depth tracker counts every Proof/Qed token on the line,
        # not only line-start anchors: the same-line tactic-carry form
        # "Proof. intro x. ... Qed." must net zero or every later Print
        # would be misjudged as proof-internal (the pitfall-precedent
        # card law: strict adjacency scans miss the second form)
        opens = len(proof_open_any.findall(stripped))
        closes = len(proof_close_any.findall(stripped))
        depth = max(0, depth + opens - closes)
        match = PRINT_LINE_RE.match(stripped)
        if match is not None:
            if depth > 0 and inside_proof_at is None:
                inside_proof_at = idx + 1
            print_rows.append({"line": idx + 1,
                               "name": match.group(2),
                               "assumptions": bool(match.group(1))})
    if inside_proof_at is not None:
        raise ExecRed(E_PRINT_INSIDE_PROOF,
                      "a Print command sits inside a Proof body (first "
                      "hit at line %d); pruning would cut proof text, "
                      "so the face refuses instead of planning"
                      % inside_proof_at,
                      [args.target])
    if not print_rows:
        raise ExecRed(E_TARGET_MISSING,
                      "no tail Print / Print Assumptions audit block "
                      "found in %s; nothing to prune is reported as a "
                      "typed refusal, never a green plan"
                      % args.target,
                      [args.target])
    tail_start = None
    for i, row in enumerate(print_rows):
        rest = [ln for ln in masked_lines[row["line"]:]
                if ln.strip()]
        if all(PRINT_LINE_RE.match(ln.strip()) for ln in rest):
            tail_start = i
            break
    if tail_start is None:
        raise ExecRed(E_PRINT_INSIDE_PROOF,
                      "no contiguous trailing Print block exists (the "
                      "Print commands are mid-file); this face plans "
                      "the tail audit block only, never a mid-file cut",
                      [args.target])
    tail_rows = print_rows[tail_start:]
    start_line = tail_rows[0]["line"]
    end_line = len(masked_lines)
    pruned_count = end_line - start_line + 1
    remaining = len(masked_lines) - pruned_count
    diff_lines = ["@@ -%d,%d +%d,0 (prune the tail audit Print block)"
                  % (start_line, pruned_count, remaining)]
    for raw in lines[start_line - 1:end_line]:
        diff_lines.append("-" + raw)
    names = sorted({row["name"] for row in tail_rows})
    payload = {
        "prune_interval": [start_line, end_line],
        "lines_before": len(masked_lines),
        "lines_after": remaining,
        "plan_diff": "\n".join(diff_lines),
        "pruned_print_names": names,
        "consumer_check_hint": (
            "confirm no cross-file script parses the Print output of %s "
            "before firing this prune; the block must stay zero-duty "
            "(pure vernac printing)" % ", ".join(names)),
    }
    steps = [
        step("P1", "verified-here",
             "%d trailing Print command(s) at lines %d-%d carry zero "
             "semantic duty (masked-text scan; none inside a Proof body)"
             % (len(tail_rows), start_line, end_line),
             args.target),
        step("P2", "would_execute",
             "prune %d line(s) (%d -> %d); plan_diff rendered to the "
             "receipt only, the target file is never written"
             % (pruned_count, len(masked_lines), remaining)),
    ]
    return steps, payload


def _leg_leafify_plan(args, repo, extras):
    """The leafify construction dry-run, hard-bound to a route ticket:
    the ticket must exist, carry decision LeafifySplit, verify through
    the mount-A bridge (vocabulary, expected decision, model md5 equal
    to the recomputed heavy_route composite, observation stamp bound
    to the minted payload), and carry a target_source_sha256 equal to
    the recomputed target file sha256 (the separated file-bytes
    domain); then the read-only split pre-audit (thin shell, canonical
    names, in-layer edges) plans the leaves.  Returns (steps,
    payload)."""
    steps = []
    if not args.route_ticket:
        raise ExecRed(E_ROUTE_TICKET_ABSENT,
                      "leafify-plan requires --route-ticket; no ticket, "
                      "no split plan (E-ROUTE-TICKET-ABSENT)",
                      [args.target])
    ticket_abs = os.path.join(repo, args.route_ticket)
    if not os.path.isfile(ticket_abs):
        raise ExecRed(E_ROUTE_TICKET_ABSENT,
                      "--route-ticket %s is not a file under --repo; no "
                      "ticket, no split plan" % args.route_ticket,
                      [args.route_ticket])
    try:
        with open(ticket_abs, "r", encoding="utf-8") as handle:
            ticket = json.load(handle)
    except (UnicodeDecodeError, ValueError) as exc:
        raise ExecRed(E_ROUTE_TICKET_STALE,
                      "route ticket %s is not valid JSON: %s"
                      % (args.route_ticket, exc),
                      [args.route_ticket])
    decision = ticket.get("decision") if isinstance(ticket, dict) else None
    if decision != "LeafifySplit":
        raise ExecRed(
            E_ROUTE_PRECONDITION,
            "ticket decision is %r, not LeafifySplit; the joint_route "
            "precondition fails (a ticket that routes elsewhere - for "
            "example ExtractFilterA or NoCutpointNoSplit - never "
            "authorizes a leafify plan)" % (decision,),
            [args.route_ticket])
    # The ticket verifies through the mount-A bridge before anything
    # else (work-order 20261226 section 4.3): the model md5 must equal the
    # composite recomputed from this repo's heavy_route model family
    # (a hand-typed "0"*32 model md5 never passes), the decision must
    # match this leg's own precondition, and the observation stamp
    # must canonically bind the payload the ticket was minted from.
    # The observation-JSON domain and the file-bytes domain are then
    # checked separately: the ticket's observation_sha256 is never
    # compared against the target file sha.
    try:
        model_md5 = route_ticket.model_md5_measured(repo)
    except OSError as exc:
        raise ExecRed(
            E_ROUTE_TICKET_STALE,
            "the heavy_route model family is not measurable under "
            "--repo (%s); a ticket never verifies against an "
            "unmeasurable model closure (fail closed)" % (exc,),
            [args.route_ticket])
    carried = ticket.get("observation_json")
    if isinstance(carried, dict) and carried.get("decision") != decision:
        raise ExecRed(
            E_ROUTE_TICKET_STALE,
            "ticket %s carries a minting payload whose decision is %r, "
            "not the ticket decision %s; a ticket never outruns the "
            "payload it was issued from" % (args.route_ticket,
                                            carried.get("decision"),
                                            decision),
            [args.route_ticket])
    current_obs_sha = route_ticket.canonical_observation_sha256(carried) \
        if isinstance(carried, dict) else None
    ok, why = route_ticket.verify_route_ticket(
        ticket, current_obs_sha, "LeafifySplit",
        expected_model_md5=model_md5)
    if not ok:
        raise ExecRed(
            E_ROUTE_TICKET_STALE,
            "route ticket %s failed bridge verification: %s"
            % (args.route_ticket, why),
            [args.route_ticket])
    current_sha = extras["target_sha256"]
    target_binding = ticket.get("target_source_sha256")
    if not isinstance(target_binding, str) or not target_binding:
        raise ExecRed(
            E_ROUTE_TICKET_LEGACY_LEAFIFY,
            "ticket %s carries no target_source_sha256 binding (the "
            "legacy route-ticket/1 shape); leafify execution demands "
            "the separated file-bytes domain - re-issue the ticket "
            "bound to the current target bytes" % args.route_ticket,
            [args.route_ticket, args.target])
    if target_binding != current_sha:
        raise ExecRed(
            E_ROUTE_TICKET_STALE,
            "ticket target_source_sha256 %s... does not match the "
            "recomputed target sha256 %s...; the ticket is stale "
            "against the current bytes and must be re-issued, never "
            "trusted" % (target_binding[:16], current_sha[:16]),
            [args.route_ticket, args.target])
    steps.append(step(
        "T1", "verified-here",
        "route ticket verified through the mount-A bridge: decision "
        "LeafifySplit matches the expected decision, model_md5 equals "
        "the recomputed heavy_route composite, the observation stamp "
        "binds the minted payload, and target_source_sha256 equals the "
        "current target bytes (the two sha domains stay separate)",
        args.route_ticket))
    lines = extras["target_lines"]
    masked_lines = mask_v_comments("\n".join(lines)).splitlines()
    total = len(masked_lines)
    if args.cut_lines:
        try:
            cuts = sorted(int(part) for part in
                          re.split(r"[,;\s]+", args.cut_lines.strip())
                          if part)
        except ValueError as exc:
            raise ExecRed(E_SPLIT_THIN_SHELL,
                          "--cut-lines is not a list of integers: %s"
                          % exc, [args.target])
        bad = [c for c in cuts if not (0 < c < total)]
        if bad:
            raise ExecRed(E_SPLIT_THIN_SHELL,
                          "--cut-lines value(s) outside the file range "
                          "(1..%d): %s" % (total - 1, bad),
                          [args.target])
    else:
        cuts = []
        last = 0
        for idx in range(len(masked_lines)):
            if (idx - last) >= _LEAF_TARGET_SIZE \
                    and not masked_lines[idx].strip():
                cuts.append(idx)
                last = idx
    bounds = [1] + [c + 1 for c in cuts] + [total + 1]
    slices = []
    entities_by_slice = {}
    for i in range(len(bounds) - 1):
        start, end = bounds[i], bounds[i + 1] - 1
        slice_lines = masked_lines[start - 1:end]
        entities = []
        for masked in slice_lines:
            match = DECL_LINE_RE.match(masked.strip())
            if match is not None:
                entities.append(match.group(2))
        slices.append({"start": start, "end": end,
                       "entities": entities})
        entities_by_slice[i] = set(entities)
    steps.append(step(
        "T2", "verified-here",
        "%d candidate leaf slice(s) from %s cuts over %d lines"
        % (len(slices), "declared" if args.cut_lines else "auto-blank",
           total),
        args.target))
    for i, sl in enumerate(slices):
        content = [ln for ln in masked_lines[sl["start"] - 1:sl["end"]]
                   if ln.strip()]
        if content and all(SHELL_LINE_RE.match(ln.strip())
                           for ln in content):
            raise ExecRed(
                E_SPLIT_THIN_SHELL,
                "slice %d (lines %d-%d) is a pure forwarding shell "
                "(Require/Import/Declare lines only); a thin shell is "
                "never a legal leaf" % (i, sl["start"], sl["end"]),
                [args.target])
    missing_names = []
    if args.canonical_names:
        present = set()
        for names in entities_by_slice.values():
            present |= names
        missing_names = sorted(n for n in args.canonical_names
                               if n not in present)
        if missing_names:
            raise ExecRed(
                E_SPLIT_CANONICAL_MISSING,
                "canonical name(s) absent from every candidate slice: "
                "%s (a missing canonical name is a hard refusal; a "
                "deferred re-add is not a plan)" % ", ".join(missing_names),
                [args.target])
        steps.append(step(
            "T3", "verified-here",
            "canonical name check passed: %d declared, 0 missing"
            % len(args.canonical_names)))
    inversions = []
    require_edges = []
    for i, sl in enumerate(slices):
        for raw_idx in range(sl["start"] - 1, sl["end"]):
            match = REQUIRE_LINE_RE.match(masked_lines[raw_idx].strip())
            if match is None:
                continue
            module = match.group(3)
            base = module.split(".")[-1]
            edge = {"from_slice": i, "module": module}
            require_edges.append(edge)
            for j, names in entities_by_slice.items():
                if j > i and base in names:
                    inversions.append({"from_slice": i, "to_slice": j,
                                       "module": module})
    if inversions:
        raise ExecRed(
            E_SPLIT_LAYER_INVERT,
            "in-layer dependency inversion(s): %s (a slice Requires a "
            "name defined in a later slice; the layer order is wrong)"
            % "; ".join("%d->%d %s" % (inv["from_slice"], inv["to_slice"],
                                       inv["module"])
                        for inv in inversions[:5]),
            [args.target])
    leaves = []
    for i, sl in enumerate(slices):
        leaves.append({
            "file": "%s_leaf%d.v" % (os.path.splitext(
                os.path.basename(args.target))[0], i),
            "line_range": [sl["start"], sl["end"]],
            "entities": sorted(entities_by_slice[i]),
        })
    payload = {
        "plan": {
            "leaves": leaves,
            "require_edges_internal": [e for e in require_edges
                                       if e.get("from_slice") is not None],
            "would_execute_registry_steps": [
                "register each leaf in the directory book face "
                "(order.txt/_CoqProject rows)",
                "re-run the four-piece gate per leaf before any "
                "registry retire",
                "retire the monolith only after every leaf row is "
                "green and dual-booked",
            ],
        },
        "ticket": {"decision": ticket.get("decision"),
                   "model_md5": ticket.get("model_md5"),
                   "observation_sha256": ticket.get("observation_sha256")},
    }
    steps.append(step(
        "T4", "would_execute",
        "plan only: %d leaf file(s) sketched, %d internal Require "
        "edge(s); the target file is never written"
        % (len(leaves), len(require_edges)),
        args.target))
    return steps, payload


def build_receipt_heavy(args, gate, steps, rc, payload):
    """Assemble the rsi-exec-heavy/1 receipt: the shared top-level
    fields aligned with the frozen rsi-exec/1 contract, plus the
    per-prescription payload.  Deterministic (sort_keys), zero floats."""
    evidence = [ANCHORS_REL.replace(os.sep, "/")]
    if getattr(args, "target", None):
        evidence.append(args.target)
    if getattr(args, "driver", None):
        evidence.append(args.driver)
    if getattr(args, "route_ticket", None):
        evidence.append(args.route_ticket)
    for row in steps:
        ep = row.get("evidence_path")
        if ep and ep not in evidence and not ep.startswith("git "):
            evidence.append(ep)
    receipt = {
        "schema": SCHEMA_HEAVY,
        "seat": args.seat if args.seat else "",
        "prescription": args.prescription,
        "mode": args.mode,
        "repo": os.path.basename(os.path.abspath(args.repo)),
        "anchor_gate": gate,
        "steps": steps,
        "verdict": "PASS" if rc == 0 else "FAIL",
        "rc": rc,
        "failure_codes": [],
        "evidence_paths": sorted(set(evidence)),
    }
    for key in sorted(payload):
        receipt[key] = payload[key]
    return receipt


def run_heavy(args, gate, steps, extras):
    """The heavy dry-run chain for the three RX_HEAVY prescriptions.
    The receipt is returned on a refusal too so the caller keeps the
    evidence.  The target bytes are never written (the suite proves
    byte-identity)."""
    legs = {"extract-filter-a": _leg_extract_filter,
            "print-block-prune": _leg_print_prune,
            "leafify-plan": _leg_leafify_plan}
    leg = legs[args.prescription]
    try:
        leg_steps, payload = leg(args, args.repo, extras)
    except ExecRed as exc:
        receipt = build_receipt_heavy(args, gate, steps + [step(
            exc.code, "refused", exc.detail,
            exc.evidence_paths[0] if exc.evidence_paths else None)], 1,
            {"target_sha256": extras.get("target_sha256")})
        receipt["failure_codes"] = [{"code": exc.code,
                                     "detail": exc.detail,
                                     "evidence_paths":
                                         list(exc.evidence_paths)}]
        return receipt, 1
    receipt = build_receipt_heavy(args, gate, steps + leg_steps, 0,
                                  payload)
    return receipt, 0


def fire_time_rows():
    """The exact P4-P8 fire-time command shapes - the single source
    both the dry-run would_execute rows and the fire-authorize
    authorized-for-fire rows render from (one list, no drift)."""
    return [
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
    # The command shapes render from fire_time_rows() - the single
    # source shared with the fire-authorize authorized-for-fire rows.
    for sid, title, reading in fire_time_rows():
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


# ---- fire-authorization layer (mode fire-authorize; restored from
# the #265 original a5daf26 and merged with the heavy dry-run layer) ----

def _is_nonempty(value):
    return isinstance(value, str) and value.strip() != ""


def load_fire_request(path):
    """Read and structurally validate the caller-owned fire request
    (rsi-fire-request/1).  Any absence, unparsable body, missing
    field, or wrong shape is the typed E-FIRE-NOT-AUTHORIZED - the
    default answer without a verifiable request is the typed refusal.
    The layer never mints a grant: the grant decision right stays
    with the standing adjudication chain and the user-reserved
    CONF-1 ruling."""
    def refuse(detail):
        return ExecRed(E_FIRE_NOT_AUTHORIZED, detail,
                       [path] if _is_nonempty(path) else [])
    if not _is_nonempty(path):
        raise refuse("no verifiable request: --fire-request absent")
    try:
        with open(path, "r", encoding="utf-8") as handle:
            request = json.load(handle)
    except (OSError, ValueError) as exc:
        raise refuse("fire request unreadable or unparsable: %s" % exc)
    if not isinstance(request, dict):
        raise refuse("fire request is not a JSON object")
    if request.get("schema") != REQUEST_SCHEMA:
        raise refuse("fire request schema is %r, expected %r"
                     % (request.get("schema"), REQUEST_SCHEMA))
    for field in ("seat", "authorizer", "prescription", "branch",
                  "rx_ref", "date", "dry_run_receipt"):
        if not _is_nonempty(request.get(field)):
            raise refuse("fire request field %r missing or empty"
                         % field)
    files = request.get("files")
    if (not isinstance(files, list) or not files
            or not all(isinstance(f, str) and f for f in files)):
        raise refuse("fire request files manifest missing or not a "
                     "non-empty list of repo-relative paths")
    digests = request.get("file_digests")
    if not isinstance(digests, dict) or set(digests) != set(files):
        raise refuse("fire request file_digests must cover exactly the "
                     "named manifest (per-file sha256 or size+md5)")
    for rel, entry in sorted(digests.items()):
        if not isinstance(entry, dict):
            raise refuse("file_digests entry for %r is not an object"
                         % rel)
        sha = entry.get("sha256")
        if (isinstance(sha, str) and len(sha) == 64
                and all(c in "0123456789abcdefABCDEF" for c in sha)):
            continue
        size = entry.get("size")
        md5 = entry.get("md5")
        if (isinstance(size, int) and not isinstance(size, bool)
                and size >= 0 and isinstance(md5, str) and len(md5) == 32
                and all(c in "0123456789abcdefABCDEF" for c in md5)):
            continue
        raise refuse("file_digests entry for %r carries neither a "
                     "sha256 hex digest nor a size+md5 pair" % rel)
    grant = request.get("grant")
    if not isinstance(grant, dict) \
            or not _is_nonempty(grant.get("statement")):
        raise refuse("fire request carries no grant statement")
    return request


def _receipt_branch(rcpt):
    """The branch a dry-run receipt certified, parsed from the P1
    verified-here reading (the deterministic receipt format).  None
    when the receipt carries no certified branch."""
    for row in rcpt.get("steps", []):
        if row.get("step") != "P1":
            continue
        if row.get("verdict") != "verified-here":
            return None
        reading = row.get("reading", "")
        if reading.startswith("branch "):
            rest = reading[len("branch "):]
            idx = rest.find(" at ")
            if idx > 0:
                return rest[:idx]
        return None
    return None


def _receipt_manifest(rcpt):
    """The named-files manifest facts a dry-run receipt carries
    structurally: the count parsed from the rendered P3 commit
    message and the first named file from the P3 evidence path.
    Returns (count, first_file), each part None when absent."""
    count = None
    first = None
    for row in rcpt.get("steps", []):
        if row.get("step") != "P3":
            continue
        if row.get("verdict") == "verified-here":
            reading = row.get("reading", "")
            marker = "canon push: "
            idx = reading.find(marker)
            if idx >= 0:
                digits = reading[idx + len(marker):].split(" ", 1)[0]
                if digits.isdigit():
                    count = int(digits)
            first = row.get("evidence_path")
        break
    return count, first


def _fire_authorize(args, liveness, gpg_probe):
    """The five evidence conditions, checked in order, raising the
    typed ExecRed on the first failed one.  On all green returns
    (steps, request_path, receipt_path) with the P4-P8 rows reading
    authorized-for-fire and an AUTH step carrying the grant.  Verify
    only: never mints a grant, never executes P4-P8."""
    # (1) the verifiable request.
    request = load_fire_request(args.fire_request)
    args.prescription = request["prescription"]
    # (2) identity and grant scope, exactly.
    if args.seat != request["seat"]:
        raise ExecRed(E_FIRE_NOT_AUTHORIZED,
                      "calling --seat %r does not equal the request "
                      "seat %r (the requesting seat and the grantor "
                      "identity stay distinct fields, never conflated)"
                      % (args.seat, request["seat"]),
                      [args.fire_request])
    grant = request["grant"]
    for field in ("prescription", "branch"):
        if grant.get(field) != request[field]:
            raise ExecRed(E_FIRE_NOT_AUTHORIZED,
                          "grant %s %r does not equal the request %s %r"
                          % (field, grant.get(field), field,
                             request[field]), [args.fire_request])
    if grant.get("files") != request["files"]:
        raise ExecRed(E_FIRE_NOT_AUTHORIZED,
                      "grant manifest does not equal the request "
                      "manifest", [args.fire_request])
    # push-canon only this round (repair-canon keeps its registered
    # not-implemented interface, E-PRESCRIPTION-UNKNOWN rc 2).
    if request["prescription"] != RX_PUSH:
        raise ExecRed(E_PRESCRIPTION_UNKNOWN,
                      "prescription %r is not callable through the "
                      "fire-authorization layer (push-canon only this "
                      "round; %s keeps its interface)"
                      % (request["prescription"], RX_REPAIR), [])
    # (3) the prior dry-run PASS receipt, matching the request.
    receipt_path = request["dry_run_receipt"]
    try:
        with open(receipt_path, "r", encoding="utf-8") as handle:
            prior = json.load(handle)
    except (OSError, ValueError) as exc:
        raise ExecRed(E_FIRE_RECEIPT_MISSING,
                      "the request names no readable prior dry-run "
                      "receipt: %s" % exc, [receipt_path])
    if not isinstance(prior, dict):
        raise ExecRed(E_FIRE_RECEIPT_MISSING,
                      "the named prior receipt is not a JSON object",
                      [receipt_path])
    if (prior.get("schema") != SCHEMA or prior.get("mode") != "dry-run"
            or prior.get("verdict") != "PASS"):
        raise ExecRed(E_FIRE_RECEIPT_MISSING,
                      "the named prior receipt is not a dry-run "
                      "rsi-exec/1 PASS receipt (schema=%r mode=%r "
                      "verdict=%r)" % (prior.get("schema"),
                                       prior.get("mode"),
                                       prior.get("verdict")),
                      [receipt_path])
    if prior.get("prescription") != request["prescription"]:
        raise ExecRed(E_FIRE_RECEIPT_STALE,
                      "the prior receipt answers prescription %r, the "
                      "request names %r" % (prior.get("prescription"),
                                            request["prescription"]),
                      [receipt_path])
    prior_branch = _receipt_branch(prior)
    if prior_branch != request["branch"]:
        raise ExecRed(E_FIRE_RECEIPT_STALE,
                      "the prior receipt certified branch %r, the "
                      "request pins %r" % (prior_branch,
                                           request["branch"]),
                      [receipt_path])
    prior_gate = prior.get("anchor_gate")
    if (not isinstance(prior_gate, dict)
            or prior_gate.get("pass") != prior_gate.get("declared")):
        raise ExecRed(E_FIRE_RECEIPT_STALE,
                      "the prior receipt's anchor gate is not a "
                      "full-MATCH gate (pass=%r declared=%r)"
                      % (prior_gate.get("pass") if
                         isinstance(prior_gate, dict) else None,
                         prior_gate.get("declared") if
                         isinstance(prior_gate, dict) else None),
                      [receipt_path])
    count, first = _receipt_manifest(prior)
    if count is not None and count != len(request["files"]):
        raise ExecRed(E_FIRE_RECEIPT_STALE,
                      "the prior receipt certified %r named files, the "
                      "request names %d" % (count, len(request["files"])),
                      [receipt_path])
    if first is not None and first != request["files"][0]:
        raise ExecRed(E_FIRE_RECEIPT_STALE,
                      "the prior receipt's first named file is %r, the "
                      "request names %r first" % (first,
                                                  request["files"][0]),
                      [receipt_path])
    # (4) the live eight-anchor re-measure: every constitution row
    # must read MATCH (lawful-growth evolution rows are logged, never
    # a stop); the receipt bytes themselves say nothing here.
    gate, reds = measure_anchors(args.repo)
    for code, detail, evidence_path in reds:
        if code is None:
            continue
        if code == E_ANCHOR_FACE_ABSENT:
            raise ExecRed(code, detail,
                          [evidence_path] if evidence_path else [])
        if code == E_ANCHOR_CONSTITUTION:
            raise ExecRed(E_FIRE_ANCHOR_DRIFT,
                          "fire-time anchor re-measure: %s" % detail,
                          [evidence_path] if evidence_path else [])
        # a defensive fallback for any future typed red the shared
        # anchor gate grows: a fire-time typed red is an anchor drift
        raise ExecRed(E_FIRE_ANCHOR_DRIFT,
                      "fire-time anchor re-measure: typed red %s: %s"
                      % (code, detail),
                      [evidence_path] if evidence_path else [])
    # (5) the certified tree state still equals the live re-measure,
    # and the request digests still equal the live tree bytes.
    live_md5 = {}
    for row in gate["constitution"] + gate["evolution"]:
        live_md5[row["anchor"]] = row["md5"]
    prior_md5 = {}
    for row in (prior_gate.get("constitution", [])
                + prior_gate.get("evolution", [])):
        prior_md5[row.get("anchor")] = row.get("md5")
    if prior_md5 != live_md5:
        drifted = sorted(a for a in set(prior_md5) | set(live_md5)
                         if prior_md5.get(a) != live_md5.get(a))
        raise ExecRed(E_FIRE_RECEIPT_STALE,
                      "the prior receipt certified anchor bytes that no "
                      "longer match the live re-measure: %s"
                      % ", ".join(drifted), [receipt_path])
    changed = []
    for rel in request["files"]:
        path = os.path.join(args.repo, rel)
        if not os.path.isfile(path):
            changed.append("%s (absent from the tree)" % rel)
            continue
        entry = request["file_digests"][rel]
        if "sha256" in entry:
            if entry["sha256"].lower() != sha256_of_file(path):
                changed.append(rel)
        elif (os.path.getsize(path) != entry["size"]
                or entry["md5"].lower() != md5_of(path)):
            changed.append(rel)
    if changed:
        raise ExecRed(E_FIRE_NOT_AUTHORIZED,
                      "the request digests do not match the live tree "
                      "bytes: %s" % ", ".join(changed),
                      [args.fire_request])
    # The controlled legs re-run in this same pass so the release is
    # grounded in current bytes, not receipt bytes.
    args.files = " ".join(request["files"])
    args.branch = request["branch"]
    args.rx_ref = request["rx_ref"]
    steps = build_steps_push(args, liveness, gpg_probe)
    for row in steps:
        if row["verdict"] == "would_execute":
            row["verdict"] = "authorized-for-fire"
    steps.append(step(
        "AUTH", "authorized-for-fire",
        "requesting seat %s authorized by authorizer %s (distinct "
        "fields, never conflated), grant dated %s, grant statement: "
        "%s; prior dry-run receipt: %s; the fire-time seat replays the "
        "P4-P8 list above; this layer never executes it"
        % (request["seat"], request["authorizer"], request["date"],
           grant["statement"], receipt_path),
        args.fire_request))
    return steps, args.fire_request, receipt_path


def _run_fire(args, liveness=None, gpg_probe=None):
    """One fire-authorization pass -> (receipt, exit_code).  The same
    receipt-on-refusal behavior as the dry-run: the caller keeps the
    evidence."""
    if liveness is None:
        liveness = real_liveness_probe
    if gpg_probe is None:
        gpg_probe = real_gpg_probe
    gate = {"face": "RSI-SetCI/system-core/anchors.json",
            "resolve_root": "RSI-SetCI", "declared": 0, "pass": 0,
            "fail": 0, "constitution": [], "evolution": [],
            "law": "not yet measured (the refusal preceded the "
                   "fire-time anchor re-measure)"}
    try:
        steps, request_path, receipt_path = _fire_authorize(
            args, liveness, gpg_probe)
    except ExecRed as exc:
        receipt = build_receipt(args, gate, [],
                                2 if exc.code == E_PRESCRIPTION_UNKNOWN
                                else 1)
        receipt["failure_codes"] = [{"code": exc.code,
                                     "detail": exc.detail,
                                     "evidence_paths":
                                         list(exc.evidence_paths)}]
        return receipt, receipt["rc"]
    receipt = build_receipt(args, gate, steps, 0)
    receipt["evidence_paths"] = sorted(set(receipt["evidence_paths"])
                                       | {request_path, receipt_path})
    return receipt, 0


def run_exec(args, liveness=None, gpg_probe=None):
    """One dry-run (or fire-authorize) pass -> (receipt, exit_code).
    The receipt is returned on a refusal too so the caller keeps the
    evidence.  The liveness and gpg probes are injectable seams (the
    selftest mocks; the CLI always uses the real ones)."""
    if liveness is None:
        liveness = real_liveness_probe
    if gpg_probe is None:
        gpg_probe = real_gpg_probe
    if getattr(args, "mode", "dry-run") == "fire-authorize":
        return _run_fire(args, liveness, gpg_probe)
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
    if args.prescription in RX_HEAVY:
        # mount C common P0, fixed order: S0 the boundary gate (the
        # flag is never defaulted - no guessed repo), S1+S2 ride
        # _heavy_common, then the per-prescription dry-run leg.
        if args.boundary not in ("main", "set"):
            receipt = build_receipt_heavy(args, gate, [], 2, {})
            receipt["failure_codes"] = [{
                "code": E_BOUNDARY_REQUIRED,
                "detail": "the heavy prescriptions require --boundary "
                          "main|set; missing or invalid is a usage "
                          "fault (rc 2), never a defaulted repo",
                "evidence_paths": []}]
            return receipt, 2
        try:
            heavy_gate, s_steps, extras = _heavy_common(args, args.repo)
        except ExecRed as exc:
            receipt = build_receipt_heavy(args, gate, [], 1, {})
            receipt["failure_codes"] = [{"code": exc.code,
                                         "detail": exc.detail,
                                         "evidence_paths":
                                             list(exc.evidence_paths)}]
            return receipt, 1
        return run_heavy(args, heavy_gate, s_steps, extras)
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
                selftest=False, boundary=None, target=None, driver=None,
                route_ticket=None, cut_lines=None, canonical_names=None,
                verify_compile=False, timeout_s=None,
                fire_request=None)
    base.update(kw)
    return argparse.Namespace(**base)


def selftest():
    """W1..W21 over throwaway fixtures; rc 0 iff every vector holds.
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

        # ---- mount C heavy vectors W9-W16 (rsi-exec-heavy/1) ----

        def _stage_model_family(root):
            """Copy the real tree's heavy_route model family into the
            fixture repo so the bridge recomputes the pinned composite
            (a leafify fixture without a measurable model closure
            refuses fail-closed, which the positive vectors must not
            hit)."""
            for rel in route_ticket.MODEL_FAMILY_FILES:
                src = os.path.join(_FACE_ROOT, rel)
                with open(src, "rb") as handle:
                    _w(root, rel, handle.read().decode("utf-8"))

        def _ticket(root, name, decision, target_sha):
            """Mint one real bridge ticket (route-preview payload,
            pinned model md5, separated target binding) into the
            fixture repo."""
            payload = {"schema": "route-preview/1", "decision": decision,
                       "branch": route_ticket.DECISION_GATE_CLASSES[
                           decision]["branch"],
                       "boundary": "set"}
            ticket = route_ticket.issue_route_ticket(
                payload, route_ticket.MODEL_MD5_PIN,
                target_source_sha256=target_sha)
            _w(root, name, json.dumps(ticket, indent=1, sort_keys=True)
               + "\n")
            return name

        def _sha(root, rel):
            return hashlib.sha256(read_bytes(
                os.path.join(root, rel))).hexdigest()

        prog_v = ("Definition add1 (n : nat) : nat := S n.\n"
                  "Definition dbl (n : nat) : nat := n + n.\n\n"
                  "Theorem add1_dbl : forall n, add1 (dbl n) = S (n + n).\n"
                  "Proof. intro n. reflexivity. Qed.\n"
                  "Theorem ghost_lemma : forall n, dbl n = n * 2.\n"
                  "Proof. intro n. reflexivity. Qed.\n")

        # W9 extract-filter-a positive PASS: kept non-empty, would_execute
        # rendered, receipt schema rsi-exec-heavy/1.  The boundary gate
        # rides W9: a heavy prescription without --boundary answers the
        # rc 2 usage fault E-BOUNDARY-REQUIRED, never a defaulted
        # boundary.
        fx = _git_fixture(os.path.join(base, "w9"))
        _w(fx, "prog.v", prog_v)
        receipt, rc = run_exec(_args(fx, prescription="extract-filter-a",
                                     boundary=None, target="prog.v"))
        codes = [row["code"] for row in receipt["failure_codes"]]
        ok_boundary = rc == 2 and codes == [E_BOUNDARY_REQUIRED]
        receipt, rc = run_exec(_args(fx, prescription="extract-filter-a",
                                     boundary="set", target="prog.v"))
        ok = (ok_boundary
              and rc == 0 and receipt["schema"] == SCHEMA_HEAVY
              and receipt["verdict"] == "PASS"
              and len(receipt["kept_program_constants"]) == 2
              and len(receipt["excluded_proof_constants"]) == 2
              and any(s["step"] == "A2" and s["verdict"] == "would_execute"
                      for s in receipt["steps"])
              and any(s["step"] == "S1" and s["verdict"] == "verified-here"
                      for s in receipt["steps"]))
        results.append((ok, "W9 extract-filter-a positive", rc))

        # W10 extract-filter-a target missing -> E-TARGET-MISSING rc 1.
        receipt, rc = run_exec(_args(fx, prescription="extract-filter-a",
                                     boundary="set", target="absent.v"))
        codes = [row["code"] for row in receipt["failure_codes"]]
        ok = rc == 1 and codes == [E_TARGET_MISSING]
        results.append((ok, "W10 extract target missing", rc))

        # W11 a proof-only file keeps zero program constants ->
        # E-EXTRACT-KEPT-EMPTY rc 1 (no empty-keep fake green).
        fx11 = _git_fixture(os.path.join(base, "w11"))
        _w(fx11, "proofs_only.v",
           "Theorem t1 : True.\nProof. exact I. Qed.\n")
        receipt, rc = run_exec(_args(fx11, prescription="extract-filter-a",
                                     boundary="set", target="proofs_only.v"))
        codes = [row["code"] for row in receipt["failure_codes"]]
        ok = rc == 1 and codes == [E_EXTRACT_KEPT_EMPTY]
        results.append((ok, "W11 extract kept empty", rc))

        # W12 print-block-prune positive PASS: plan_diff rendered, line
        # delta computed, target bytes untouched.
        fx12 = _git_fixture(os.path.join(base, "w12"))
        prune_v = (prog_v
                   + "\nPrint Assumptions add1_dbl.\n"
                   + "Print Assumptions ghost_lemma.\n")
        _w(fx12, "prune_target.v", prune_v)
        before = read_bytes(os.path.join(fx12, "prune_target.v"))
        receipt, rc = run_exec(_args(fx12, prescription="print-block-prune",
                                     boundary="main",
                                     target="prune_target.v"))
        after = read_bytes(os.path.join(fx12, "prune_target.v"))
        ok = (rc == 0 and receipt["schema"] == SCHEMA_HEAVY
              and before == after
              and receipt["prune_interval"] == [9, 10]
              and receipt["lines_before"] == 10
              and receipt["lines_after"] == 8
              and receipt["plan_diff"].count("\n-") == 2
              and sorted(receipt["pruned_print_names"])
              == ["add1_dbl", "ghost_lemma"]
              and "consumer_check_hint" in receipt)
        results.append((ok, "W12 print-block-prune positive", rc))

        # W13 a Print inside a Proof body -> E-PRINT-INSIDE-PROOF rc 1.
        fx13 = _git_fixture(os.path.join(base, "w13"))
        _w(fx13, "inside.v",
           "Theorem t1 : True.\nProof.\nPrint Assumptions t1.\n"
           "exact I. Qed.\n")
        receipt, rc = run_exec(_args(fx13, prescription="print-block-prune",
                                     boundary="main", target="inside.v"))
        codes = [row["code"] for row in receipt["failure_codes"]]
        ok = rc == 1 and codes == [E_PRINT_INSIDE_PROOF]
        results.append((ok, "W13 print inside proof refused", rc))

        # W14 leafify-plan without a ticket -> E-ROUTE-TICKET-ABSENT rc 1.
        fx14 = _git_fixture(os.path.join(base, "w14"))
        _w(fx14, "split.v", prog_v)
        receipt, rc = run_exec(_args(fx14, prescription="leafify-plan",
                                     boundary="set", target="split.v"))
        codes = [row["code"] for row in receipt["failure_codes"]]
        ok = rc == 1 and codes == [E_ROUTE_TICKET_ABSENT]
        results.append((ok, "W14 leafify ticket absent", rc))

        # W15 a wrong-decision ticket -> E-ROUTE-PRECONDITION; a stale
        # target binding (bound sha of other bytes) ->
        # E-ROUTE-TICKET-STALE; the work-order section 4.3 forged fixture (a
        # hand-typed ticket with model_md5 "0"*32) -> refused, never
        # accepted.
        fx15 = _git_fixture(os.path.join(base, "w15"))
        _w(fx15, "split.v", prog_v)
        _stage_model_family(fx15)
        _ticket(fx15, "ticket-extract.json", "ExtractFilterA",
                _sha(fx15, "split.v"))
        receipt, rc = run_exec(_args(
            fx15, prescription="leafify-plan", boundary="set",
            target="split.v", route_ticket="ticket-extract.json"))
        codes = [row["code"] for row in receipt["failure_codes"]]
        ok_a = rc == 1 and codes == [E_ROUTE_PRECONDITION]
        _ticket(fx15, "ticket-stale.json", "LeafifySplit", "0" * 64)
        receipt, rc = run_exec(_args(
            fx15, prescription="leafify-plan", boundary="set",
            target="split.v", route_ticket="ticket-stale.json"))
        codes = [row["code"] for row in receipt["failure_codes"]]
        ok_b = rc == 1 and codes == [E_ROUTE_TICKET_STALE]
        forged = {"schema": "route-ticket/1", "decision": "LeafifySplit",
                  "branch": "B6",
                  "observation_sha256": _sha(fx15, "split.v"),
                  "model_md5": "0" * 32,
                  "allowed_gate_classes": ["leafify-split", "verify-four"],
                  "forbidden_gate_classes": ["extract-filter-a",
                                             "generic-recast"],
                  "target_source_sha256": _sha(fx15, "split.v"),
                  "observation_json": {
                      "schema": "route-preview/1",
                      "decision": "LeafifySplit", "branch": "B6",
                      "boundary": "set"}}
        _w(fx15, "ticket-forged.json",
           json.dumps(forged, indent=1, sort_keys=True) + "\n")
        receipt, rc = run_exec(_args(
            fx15, prescription="leafify-plan", boundary="set",
            target="split.v", route_ticket="ticket-forged.json"))
        codes = [row["code"] for row in receipt["failure_codes"]]
        ok_c = rc == 1 and codes == [E_ROUTE_TICKET_STALE]
        results.append((ok_a and ok_b and ok_c,
                        "W15 leafify precondition + stale + forged "
                        "model md5 refused", rc))

        # W16 a valid LeafifySplit ticket -> rc 0 PASS with a plan and
        # target byte-identity.
        fx16 = _git_fixture(os.path.join(base, "w16"))
        _w(fx16, "split.v", prog_v)
        _stage_model_family(fx16)
        _ticket(fx16, "ticket.json", "LeafifySplit", _sha(fx16, "split.v"))
        before = read_bytes(os.path.join(fx16, "split.v"))
        receipt, rc = run_exec(_args(
            fx16, prescription="leafify-plan", boundary="set",
            target="split.v", route_ticket="ticket.json",
            cut_lines="2", canonical_names=["add1", "dbl"]))
        after = read_bytes(os.path.join(fx16, "split.v"))
        plan = receipt.get("plan", {})
        ok = (rc == 0 and before == after
              and receipt["verdict"] == "PASS"
              and len(plan.get("leaves", [])) == 2
              and receipt.get("ticket", {}).get("decision") == "LeafifySplit"
              and any(s["step"] == "T3" for s in receipt["steps"])
              and len(plan.get("would_execute_registry_steps", [])) == 3)
        results.append((ok, "W16 leafify plan positive", rc))

        # W16b the legacy route-ticket/1 shape (the target binding
        # stripped) refuses leafify execution with
        # E-ROUTE-TICKET-LEGACY-LEAFIFY - the observation-JSON domain
        # is never compared against file bytes again.
        with open(os.path.join(fx16, "ticket.json"),
                  encoding="utf-8") as handle:
            legacy = json.load(handle)
        legacy.pop("target_source_sha256", None)
        _w(fx16, "ticket-legacy.json",
           json.dumps(legacy, indent=1, sort_keys=True) + "\n")
        receipt, rc = run_exec(_args(
            fx16, prescription="leafify-plan", boundary="set",
            target="split.v", route_ticket="ticket-legacy.json"))
        codes = [row["code"] for row in receipt["failure_codes"]]
        ok = rc == 1 and codes == [E_ROUTE_TICKET_LEGACY_LEAFIFY]
        results.append((ok, "W16b legacy ticket shape refused for "
                            "leafify", rc))

        # ---- fire-authorization vectors W17-W21 (the M-0 restore;
        # byte-stable W1-W16 above; renumbered from the #265 originals) ----

        def _req(path, doc):
            with open(path, "w", encoding="utf-8", newline="\n") as h:
                h.write(json.dumps(doc, indent=2, sort_keys=True) + "\n")

        # W17 the unauthorized fire request: no authorizer and no grant
        # statement, and (second call) a request seat different from
        # the calling seat - each answers rc 1 with
        # E-FIRE-NOT-AUTHORIZED, the receipt still emitted.
        fx = _git_fixture(os.path.join(base, "w17"))
        req = os.path.join(base, "w17-request.json")
        out = os.path.join(base, "w17-receipt.json")
        _req(req, {"schema": REQUEST_SCHEMA, "seat": "seat-a",
                   "prescription": RX_PUSH})
        rc = run_cli(_args(fx, mode="fire-authorize", fire_request=req,
                           seat="seat-a", json_out=out))
        with open(out, encoding="utf-8") as handle:
            doc = json.load(handle)
        codes = [row["code"] for row in doc["failure_codes"]]
        ok = (rc == 1 and doc["schema"] == SCHEMA
              and doc["verdict"] == "FAIL"
              and codes == [E_FIRE_NOT_AUTHORIZED])
        _req(req, {"schema": REQUEST_SCHEMA, "seat": "seat-a",
                   "authorizer": "auth-1", "prescription": RX_PUSH,
                   "branch": "b", "files": ["named-file.txt"],
                   "file_digests": {"named-file.txt":
                                    {"sha256": "0" * 64}},
                   "rx_ref": "RX-17", "date": "2026-12-25",
                   "grant": {"statement": "grant", "prescription":
                             RX_PUSH, "branch": "b",
                             "files": ["named-file.txt"]},
                   "dry_run_receipt": os.path.join(base, "absent.json")})
        rc = run_cli(_args(fx, mode="fire-authorize", fire_request=req,
                           seat="seat-b", json_out=out))
        with open(out, encoding="utf-8") as handle:
            doc = json.load(handle)
        codes = [row["code"] for row in doc["failure_codes"]]
        ok = ok and rc == 1 and codes == [E_FIRE_NOT_AUTHORIZED]
        results.append((ok, "W17 unauthorized fire request", rc))

        # W18 a grant scoped to a different manifest answers rc 1 with
        # E-FIRE-NOT-AUTHORIZED.
        fx = _git_fixture(os.path.join(base, "w18"))
        req = os.path.join(base, "w18-request.json")
        out = os.path.join(base, "w18-receipt.json")
        _req(req, {"schema": REQUEST_SCHEMA, "seat": "seat-a",
                   "authorizer": "auth-1", "prescription": RX_PUSH,
                   "branch": "b", "files": ["named-file.txt"],
                   "file_digests": {"named-file.txt":
                                    {"sha256": "0" * 64}},
                   "rx_ref": "RX-18", "date": "2026-12-25",
                   "grant": {"statement": "grant", "prescription":
                             RX_PUSH, "branch": "b",
                             "files": ["named-file.txt", "other.txt"]},
                   "dry_run_receipt": os.path.join(base, "absent.json")})
        rc = run_cli(_args(fx, mode="fire-authorize", fire_request=req,
                           seat="seat-a", json_out=out))
        with open(out, encoding="utf-8") as handle:
            doc = json.load(handle)
        codes = [row["code"] for row in doc["failure_codes"]]
        ok = rc == 1 and codes == [E_FIRE_NOT_AUTHORIZED]
        results.append((ok, "W18 grant manifest mismatch", rc))

        # W19 the prior-receipt precondition: a request naming no
        # readable receipt answers E-FIRE-RECEIPT-MISSING; a request
        # against a receipt certified on another branch answers
        # E-FIRE-RECEIPT-STALE.
        fx = _git_fixture(os.path.join(base, "w19"))
        branch = read_head(fx)[0]
        prior = os.path.join(base, "w19-dryrun.json")
        run_cli(_args(fx, files="named-file.txt", json_out=prior))
        req = os.path.join(base, "w19-request.json")
        out = os.path.join(base, "w19-receipt.json")
        _req(req, {"schema": REQUEST_SCHEMA, "seat": "seat-a",
                   "authorizer": "auth-1", "prescription": RX_PUSH,
                   "branch": branch, "files": ["named-file.txt"],
                   "file_digests": {"named-file.txt":
                                    {"sha256": "0" * 64}},
                   "rx_ref": "RX-19", "date": "2026-12-25",
                   "grant": {"statement": "grant", "prescription":
                             RX_PUSH, "branch": branch,
                             "files": ["named-file.txt"]},
                   "dry_run_receipt": os.path.join(base, "no-such.json")})
        rc = run_cli(_args(fx, mode="fire-authorize", fire_request=req,
                           seat="seat-a", json_out=out))
        with open(out, encoding="utf-8") as handle:
            doc = json.load(handle)
        codes = [row["code"] for row in doc["failure_codes"]]
        ok = rc == 1 and codes == [E_FIRE_RECEIPT_MISSING]
        _req(req, {"schema": REQUEST_SCHEMA, "seat": "seat-a",
                   "authorizer": "auth-1", "prescription": RX_PUSH,
                   "branch": "other-branch", "files":
                   ["named-file.txt"],
                   "file_digests": {"named-file.txt":
                                    {"sha256": "0" * 64}},
                   "rx_ref": "RX-19", "date": "2026-12-25",
                   "grant": {"statement": "grant", "prescription":
                             RX_PUSH, "branch": "other-branch",
                             "files": ["named-file.txt"]},
                   "dry_run_receipt": prior})
        rc = run_cli(_args(fx, mode="fire-authorize", fire_request=req,
                           seat="seat-a", json_out=out))
        with open(out, encoding="utf-8") as handle:
            doc = json.load(handle)
        codes = [row["code"] for row in doc["failure_codes"]]
        ok = ok and rc == 1 and codes == [E_FIRE_RECEIPT_STALE]
        results.append((ok, "W19 receipt missing / stale", rc))

        # W20 an injected constitution-face drift answers rc 1 with
        # E-FIRE-ANCHOR-DRIFT (the W2 pattern, fire-time code).
        fx = _git_fixture(os.path.join(base, "w20"))
        branch = read_head(fx)[0]
        prior = os.path.join(base, "w20-dryrun.json")
        run_cli(_args(fx, files="named-file.txt", json_out=prior))
        _corrupt(fx, os.path.join("RSI-SetCI", "CHARTER.md"),
                 "drifted fixture bytes\n")
        digest = sha256_of_file(os.path.join(fx, "named-file.txt"))
        req = os.path.join(base, "w20-request.json")
        out = os.path.join(base, "w20-receipt.json")
        _req(req, {"schema": REQUEST_SCHEMA, "seat": "seat-a",
                   "authorizer": "auth-1", "prescription": RX_PUSH,
                   "branch": branch, "files": ["named-file.txt"],
                   "file_digests": {"named-file.txt":
                                    {"sha256": digest}},
                   "rx_ref": "RX-20", "date": "2026-12-25",
                   "grant": {"statement": "grant", "prescription":
                             RX_PUSH, "branch": branch,
                             "files": ["named-file.txt"]},
                   "dry_run_receipt": prior})
        rc = run_cli(_args(fx, mode="fire-authorize", fire_request=req,
                           seat="seat-a", json_out=out))
        with open(out, encoding="utf-8") as handle:
            doc = json.load(handle)
        codes = [row["code"] for row in doc["failure_codes"]]
        ok = (rc == 1 and codes == [E_FIRE_ANCHOR_DRIFT]
              and any("CHARTER.md" in row["detail"]
                      for row in doc["failure_codes"]))
        results.append((ok, "W20 fire-time anchor drift", rc))

        # W21 one green authorization pass: byte-identical across two
        # runs, zero float tokens, P4-P8 read authorized-for-fire, the
        # AUTH step present, request and receipt paths in
        # evidence_paths.
        fx = _git_fixture(os.path.join(base, "w21"))
        branch = read_head(fx)[0]
        prior = os.path.join(base, "w21-dryrun.json")
        run_cli(_args(fx, files="named-file.txt", json_out=prior))
        with open(prior, encoding="utf-8") as handle:
            dry = json.load(handle)
        digest = sha256_of_file(os.path.join(fx, "named-file.txt"))
        req = os.path.join(base, "w21-request.json")
        _req(req, {"schema": REQUEST_SCHEMA, "seat": "seat-a",
                   "authorizer": "auth-1", "prescription": RX_PUSH,
                   "branch": branch, "files": ["named-file.txt"],
                   "file_digests": {"named-file.txt":
                                    {"sha256": digest}},
                   "rx_ref": "RX-21", "date": "2026-12-25",
                   "grant": {"statement": "granted for this fixture",
                             "prescription": RX_PUSH, "branch": branch,
                             "files": ["named-file.txt"]},
                   "dry_run_receipt": prior})
        out1 = os.path.join(base, "w21-a.json")
        out2 = os.path.join(base, "w21-b.json")
        rc1 = run_cli(_args(fx, mode="fire-authorize", fire_request=req,
                            seat="seat-a", json_out=out1))
        rc2 = run_cli(_args(fx, mode="fire-authorize", fire_request=req,
                            seat="seat-a", json_out=out2))
        with open(out1, "rb") as handle:
            b1 = handle.read()
        with open(out2, "rb") as handle:
            b2 = handle.read()
        doc = json.loads(b1.decode("utf-8"))
        p4p8 = [row["verdict"] for row in doc["steps"]
                if row["step"] in ("P4", "P5", "P6", "P7", "P8")]
        auth = [row for row in doc["steps"] if row["step"] == "AUTH"]
        floats = [t for t in b1.decode("utf-8").split('"')
                  if t.count(".") == 1 and t.replace(".", "").isdigit()]
        ok = (rc1 == 0 and rc2 == 0 and b1 == b2
              and doc["verdict"] == "PASS"
              and doc["mode"] == "fire-authorize"
              and dry["verdict"] == "PASS"
              and p4p8 == ["authorized-for-fire"] * 5
              and len(auth) == 1
              and auth[0]["verdict"] == "authorized-for-fire"
              and req in doc["evidence_paths"]
              and prior in doc["evidence_paths"]
              and not floats)
        results.append((ok, "W21 green fire authorization", rc1))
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
                    "dry-run and fire-authorize)")
    ap.add_argument("--mode", default="dry-run",
                    choices=["dry-run", "fire-authorize"],
                    help="the execution mode (dry-run: the face never "
                         "fires; fire-authorize: the authorization "
                         "check renders the fire-time command list and "
                         "never executes it)")
    ap.add_argument("--repo", default=".",
                    help="repository root to read (default: cwd)")
    ap.add_argument("--prescription", default=RX_PUSH,
                    help="the prescription to pre-flight (default: "
                         "push-canon; repair-canon is the registered "
                         "not-implemented interface; the heavy dry-runs "
                         "are extract-filter-a / print-block-prune / "
                         "leafify-plan)")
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
    ap.add_argument("--boundary", default=None,
                    choices=["main", "set"],
                    help="heavy prescriptions only: the audited repo "
                         "boundary (missing or invalid is the rc 2 "
                         "E-BOUNDARY-REQUIRED usage fault; never "
                         "defaulted)")
    ap.add_argument("--target", default=None,
                    help="heavy prescriptions only: the .v target path "
                         "relative to --repo")
    ap.add_argument("--driver", default=None,
                    help="extract-filter-a only: the extraction driver "
                         "path to cross-check (optional)")
    ap.add_argument("--route-ticket", dest="route_ticket", default=None,
                    help="leafify-plan only: the route-ticket JSON file "
                         "(mandatory for that prescription)")
    ap.add_argument("--cut-lines", dest="cut_lines", default=None,
                    help="leafify-plan only: comma-separated candidate "
                         "cut line numbers (default: auto candidates at "
                         "blank-line boundaries)")
    ap.add_argument("--canonical-names", dest="canonical_names",
                    default=None, nargs="*",
                    help="leafify-plan only: canonical names that must "
                         "each appear in some candidate slice")
    ap.add_argument("--verify-compile", dest="verify_compile",
                    action="store_true",
                    help="heavy prescriptions only: fire the small "
                         "compile probe through the D-5 tree wrapper "
                         "(needs ROCWASH_COQC; default: zero spawn)")
    ap.add_argument("--timeout-s", dest="timeout_s", default=None,
                    type=int,
                    help="the --verify-compile probe timeout in seconds "
                         "(default 60)")
    ap.add_argument("--json", dest="json_out", default=None,
                    help="write the rsi-exec/1 receipt to this "
                         "caller-owned path (written on a refusal too)")
    ap.add_argument("--fire-request", dest="fire_request", default=None,
                    help="fire-authorize mode only: the caller-owned "
                         "rsi-fire-request/1 request file (seat, "
                         "authorizer, prescription, branch, named-files "
                         "manifest with per-file sha256 or size+md5, "
                         "rx-ref, grant statement, dated line, prior "
                         "dry-run receipt path)")
    ap.add_argument("--selftest", action="store_true",
                    help="run the embedded W1-W21 vectors against temp "
                         "fixtures")
    args = ap.parse_args(argv)
    if args.selftest:
        return selftest()
    return run_cli(args)


if __name__ == "__main__":
    sys.exit(main())
