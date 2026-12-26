"""cli: the heavy_piece_audit script face (actions route, proof-grade,
toy-scan, split-audit, skill-gate).

Design canon: sections 3.1, 4, 5 and attachment D of the heavy
transparent-theorem gate upgrade document (wave RW-UPG8-20261225).
The MCP layer (lane B) only adds a spec and an argv map and spawns this
script as a controlled subprocess; the judging logic lives here in
verify/heavy_gate/ so tools/ keeps its census and lane A never touches
count_guard or mcp_server.

Exit codes follow the house convention (rsi-exec precedent): 0 PASS,
1 red-is-data (the typed JSON is still printed; a red finding is data,
not a tool failure), 2 usage or unknown.  Every non-skill-gate action
requires --boundary main|set; a missing or invalid boundary is the typed
E-BOUNDARY-REQUIRED usage error, never a guessed repo.

Grading mode (wave TG-WAVE-20261226, package W1-A2): the proof-grade and
toy-scan C/M/T grades are produced ONLY by the native extracted judge
rw_coq_gates (grade_masked_codes, verified/heavy_gates_v3/
grade_token_bridge.v) in required mode - an unresolvable judge is the
typed fail-closed E-COQ-GATE-NATIVE-UNAVAILABLE red, and the retired
Python grade path survives solely as the --legacy-cmt contrast column
and the tests-face differential baseline, never as a substitute verdict.

Pure stdlib, zero network, integer-only bookkeeping.  Scope note: the
route action computes the collection-side preview of the B0..B7
short-circuit tree from observation facts alone; the canonical
joint_route model and its differential bridge live in
verified/heavy_route/ (impl8-route), and its thirteen-token
tok_of_route vocabulary is the decision alphabet used here.  Allowed
and forbidden gate classes are read from the single pinned authority
engine/orchestrator/route_ticket.py DECISION_GATE_CLASSES; this face
never keeps a second table.  verdict="PASS" binds to exit code 0 and
verdict="RED" to exit code 1; an InsufficientEvidence route stage is
the typed red E-ROUTE-INSUFFICIENT-EVIDENCE, never a PASS (kernel
model route_prm_gate.v, insufficient_and_refusal_never_pass).  Where
the design canon still pins no value, this face reports null with an
explicit note instead of inventing one.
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

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
_REPO_ROOT = os.path.dirname(os.path.dirname(
    os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(_REPO_ROOT, "engine", "orchestrator"))
import observe  # noqa: E402
import proof_parse  # noqa: E402
import route_ticket  # noqa: E402  (single gate-class authority, read only)

ACTIONS = ("route", "proof-grade", "toy-scan", "split-audit", "skill-gate")

COMPARATORS = ("QleS", "QltS", "Z.leb", "N.leb", "Nat.leb", "Nat.eqb",
               "Z.eqb", "Qle_bool", "Qeq_bool", "Z.pow")
BARE_QLE_RE = re.compile(r"\bQl[et]\b(?![A-Za-z0-9_'])")
COMPUTE_KINDS = frozenset(("vm_compute", "reflexivity", "exact"))
# G5 engagement word families (kernel model grade_g5_alignment.v:
# engaged = has_struct \/ has_red \/ has_lemma_move).
G5_STRUCT_WORDS = ("induction", "elim", "destruct")
G5_RED_WORDS = ("simpl", "cbn", "unfold", "fold", "change")
# Toy step-count taxonomy (whitepaper 6 / toy-proof-scan canon): a
# standalone diagnostic field, never merged into the C/M/T grade.
TOY_TRIVIAL_KINDS = frozenset(("reflexivity", "vm_compute", "exact",
                               "intros", "assumption", "auto", "trivial",
                               "split", "exists"))
TOY_WEAPON_KINDS = frozenset(("induction", "elim", "destruct", "rewrite",
                              "apply", "contradiction", "assert", "have",
                              "unfold", "lia", "lqa", "omega", "intuition"))
# Engineering-value gate (canon 4.6.3): a vacuous certificate extraction
# measured 41-129 bytes in the field, so 400 bytes plus a `let` witness
# definition plus Obj.magic 0/0 is the floor.
ML_MIN_BYTES = 400
ML_WITNESS_RE = re.compile(r"\blet\s+(?:rec\s+)?[A-Za-z_][A-Za-z0-9_']*\b")
STRUCTURAL_KINDS = frozenset(("induction", "destruct", "rewrite", "apply",
                              "contradiction"))
# Route verdict classification only (kernel model route_prm_gate.v,
# route_verdict_of): the refusal and insufficient tokens are RED, every
# prescription token is PASS.  Allowed and forbidden gate classes are
# NEVER tabled here: the single authority is route_ticket.
# DECISION_GATE_CLASSES, read at call time (canon 3.2 item 6: one table,
# no second source).
ROUTE_RED_DECISIONS = ("RefuseUsage", "RefuseN0", "InsufficientEvidence")
E_ROUTE_INSUFFICIENT = "E-ROUTE-INSUFFICIENT-EVIDENCE"
BOUNDARIES = ("main", "set")
# B1 auxiliary size screen (canon 3.3): the sub-20KB reading is a hint
# annotation only, never a decision input on its own.
SIZE_SCREEN_HINT_BYTES = 20480
# Deferred-proof machine marks (canon 4.7 item 2): only these two typed
# markers are scanned in comments; natural-language words like the
# "zero Admitted" policy sentence never fire.  The vernac tokens
# Admitted/Abort are scanned in the MASKED code text instead, so a real
# Admitted is caught no matter which mode runs while a comment mention
# of it stays clean.
DEFERRED_MARKS = ("TODO-PROOF", "DEFERRED-PROOF")
VERNAC_POISON_RE = re.compile(r"\b(Admitted|Abort)\b")
# slim-equiv pin schema (canon 4.7 item 3): the pin file must exist and
# declare this schema with a non-empty bridges list.
SLIM_PIN_SCHEMA = "slim-equiv-pin/1"
# Registry-family hard-red codes that block the retirement-migration
# conjunct of the inflow gate (canon 4.7 item 6).  The dual-book codes
# are the true-migration semantics of split_release_gate.v StFrozen:
# orig_out_of_active_build needs BOTH books present with the orig stem
# already out of them, so a transitional state where the orig monolith
# is still registered beside the new leaves is the explicit
# DUAL-REGISTRATION-PRESENT red and a book set too thin to verify the
# dual exit is the REGISTRY-DUAL-BOOK-INCOMPLETE red (fail-closed,
# never an assumed migration).
REGISTRY_RED_CODES = ("RETIREMENT-REGISTRY-RESIDUE",
                      "REGISTRY-MISSING-NEW-LEAVES",
                      "REGISTRY-LIVE-VO-MISMATCH",
                      "TWO-COQPROJECT-DIVERGENCE",
                      "COQPROJECT-NONBARE-PATH",
                      "DUAL-REGISTRATION-PRESENT",
                      "REGISTRY-DUAL-BOOK-INCOMPLETE")

SKILL_HARD_RULES = {
    "cw-leafification": ["no-thin-shell", "canonical-name-present",
                         "verbatim-move", "registry-sync",
                         "no-cutpoint-veto", "explosion-not-leafify"],
    "cw-heavy-piece-joint": ["n0-first", "explosion-before-leafify",
                             "algo-switch-before-split"],
}
SKILL_MODEL_FILES = (
    ("heavy_route", "verified/heavy_route/heavy_joint.v"),
    ("proof_grade", "verified/proof_grade/proof_grade_model.v"),
    ("leaf_audit", "verified/leaf_audit/leaf_structure.v"),
)

# ---------------------------------------------------------- native judge
# Mode=required native C/M/T judge (discussion-draft 7.1): the extracted
# grade_masked_codes function inside the rw_coq_gates executable is the
# only grading authority on this face.  When the executable cannot be
# resolved from the explicit pin, the environment, the model-closure
# cache, or a fresh same-source build, the grade fails closed with the
# typed E-COQ-GATE-NATIVE-UNAVAILABLE red (rc=1); no handwritten Python
# grade ever substitutes for it.  The sanctioned emergency fallback leg -
# the same coqc vm_compute over the same kernel-checked .vo - stays
# outside this face's required mode and is never conflated with it.
NATIVE_GATE_ENV = "RW_COQ_GATES_EXE"
E_NATIVE_UNAVAILABLE = "E-COQ-GATE-NATIVE-UNAVAILABLE"
GATES_V3_MODELS_DIR = os.path.join(_REPO_ROOT, "verified", "heavy_gates_v3")
GATES_V3_BUILDER = os.path.join(_REPO_ROOT, "verify", "heavy_gates_v3",
                                "build_native_gate.py")
GATES_V3_CLOSURE = ("grade_token_bridge.v", "joint_heavy_gate.v",
                    "split_release_gate.v", "all_gates.v")
NATIVE_GRADE_MAP = {0: "C", 1: "M", 2: "T", 3: "U"}
NATIVE_BATCH_TIMEOUT_S = 1800
NATIVE_BUILD_TIMEOUT_S = 1200

# G1 whole-file masked poison sweep (discussion-draft 7.2 proof-grade).
# The declaration-position keywords carry the keyword + identifier shape,
# so a plural or compound identifier (Axioms_note, Axiomatic_free) never
# matches and a `Print Axioms x` audit line stays clean; the file-level
# word set rides plain word boundaries.  The sweep runs on the comment-
# and-string-masked text, so a mention inside a comment or a literal can
# never fire.  Parameter/Conjecture/Abort keep their observe main-boundary
# exemption; Axiom/Variable/Hypothesis and the rest stay hard on both
# boundaries.
G1_DECL_RE = re.compile(
    r"\b(Axiom|Parameter|Conjecture|Variable|Hypothesis)\b\s+"
    r"[A-Za-z_][A-Za-z0-9_']*")
G1_FILE_TOKENS = ("Admitted", "admit", "Abort", "vm_cast_no_check",
                  "native_cast_no_check", "Classical", "excluded_middle",
                  "classic")
G1_MAIN_EXEMPT = frozenset(observe.MAIN_EXEMPT_TOKENS)

# G5 v2 consumer heads (kernel model grade_token_bridge.v g5_v2_hard_red,
# discussion-draft 5.3): the hard red for a T row applies only when the
# module declares local Definition/Fixpoint constants, the proof consumes
# zero of them through a substantive consumer tactic, and either the
# statement references a local definition or strict_g5 was requested.
# Cross-module definition consumption is reported separately and never
# feeds the local consumption boolean (g5_v2_T_red_iff_policy,
# empty_def_table_never_g5_hard_red).
G5_CONSUMER_HEADS = ("apply", "rewrite", "unfold", "destruct", "elim",
                     "simpl", "cbn", "fold", "change")

# G2 word-boundary comparator matchers over the FULL statement head (the
# 800-character window is gone: the statement is never truncated and a
# substring hit such as QleS_fake_word no longer passes).
COMPARATOR_RES = tuple(
    (name, re.compile(r"\b%s\b" % re.escape(name))) for name in COMPARATORS)

# PA receipts (discussion-draft 7.2 --require-pa): a theorem may only
# stand on a Print Assumptions receipt or a live PA run over its
# compiled module; the kernel's clean answer is this exact sentence.
PA_CLOSED_SENTENCE = "Closed under the global context"
PA_MAGIC_LEN = 8
PA_PROBE_TIMEOUT_S = 600


def usage_error(code):
    print(json.dumps({"schema": "heavy-piece-audit/1", "verdict": "USAGE",
                      "code": code}, ensure_ascii=True))
    return 2


def red_exit(payload):
    payload["verdict"] = "RED"
    print(json.dumps(payload, ensure_ascii=True, indent=1))
    return 1


def green_exit(payload):
    payload["verdict"] = "PASS"
    print(json.dumps(payload, ensure_ascii=True, indent=1))
    return 0


def load_or_build_obs(args):
    if args.obs_json:
        with open(args.obs_json, "r", encoding="utf-8") as fh:
            return json.load(fh), []
    if not args.target or not os.path.exists(args.target):
        return None, ["target missing"]
    return observe.collect_target(
        args.target, args.boundary, args.driver, args.coqc,
        args.compile_timeout_s, do_compile=not args.no_compile,
        log_dir=args.log_dir), []


# ------------------------------------------------------------------ route
def _hit_boundary_class(hit):
    """Classify one forbidden-token hit for the B0 boundary rule (canon
    3.2 item 5).  Dict hits carry their observed boundary_class; plain
    strings and legacy-class records are classified through the observe
    token vocabulary; a token outside both lists counts hard (audit
    more, never skip)."""
    if isinstance(hit, dict):
        token = str(hit.get("token", ""))
        bcls = hit.get("boundary_class", "legacy")
    else:
        token = str(hit)
        bcls = "legacy"
    if bcls == "hard":
        return token, "hard"
    if bcls == "main_exempt" or (bcls == "legacy"
                                 and token in observe.MAIN_EXEMPT_TOKENS):
        return token, "main_exempt"
    return token, "hard"


def route_preview(obs, boundary=None):
    """Collection-side preview of the B0..B7 short-circuit tree (canon
    3.2/3.3).  boundary enters the decision the way the kernel wrapper
    top_gate does: boundary=set keeps every N0 token hard, boundary=main
    keeps only the constructivity-breaking tokens hard and rides the
    Main-stock declaration keywords as an advisory note; the boundary
    value is echoed into the payload.  Decision tokens stay inside the
    thirteen-token tok_of_route vocabulary: the sub-kilobyte
    zero-stderr build timeout fires DualFaceLocal with the
    build_reduction_boom tag recorded in evidence (canon 3.2 item 6).
    Branch, allowed and forbidden gate classes come from the single
    authority route_ticket.DECISION_GATE_CLASSES; this face never keeps
    a second table.  Only branches decidable from observation facts
    fire; the rest report as missing evidence under the typed
    E-ROUTE-INSUFFICIENT-EVIDENCE red, never guessed, never PASS."""
    notes = []
    _schema, files = observe.normalize_observation(obs)
    if boundary not in BOUNDARIES:
        return _route_decision("RefuseUsage", None, boundary, notes,
                               "boundary is not main|set; an unset boundary "
                               "refuses usage (top_gate)")
    for rec in files:
        tokens = rec.get("tokens", {})
        hard_hits = []
        exempt_hits = []
        for hit in tokens.get("forbidden_hits") or []:
            token, bcls = _hit_boundary_class(hit)
            (hard_hits if bcls == "hard" else exempt_hits).append(token)
        if tokens.get("has_vm_cast_no_check"):
            hard_hits.append("vm_cast_no_check")
        imports_flag = bool(tokens.get("imports_reals_or_classic"))
        if hard_hits or (boundary == "set" and (exempt_hits or imports_flag)):
            if hard_hits:
                evidence = "N0 red line: hard tokens %s" % ",".join(
                    sorted(set(hard_hits)))
            elif imports_flag:
                evidence = ("N0 red line: Reals/Classical import at the set "
                            "boundary")
            else:
                evidence = ("N0 red line: Main-stock tokens %s at the set "
                            "boundary" % ",".join(sorted(set(exempt_hits))))
            payload = _route_decision("RefuseN0", rec, boundary, notes,
                                      evidence)
            payload["n0_hits"] = {"hard": sorted(set(hard_hits)),
                                  "main_exempt": sorted(set(exempt_hits))}
            return payload
        if exempt_hits or imports_flag:
            notes.append("boundary main: Main-stock token hits ride as "
                         "advisory, not a refusal: %s"
                         % ",".join(sorted(set(exempt_hits))))
        if rec.get("driver", {}).get("proof_const_in_list"):
            return _route_decision("ExtractFilterA", rec, boundary, notes,
                                   "driver lists proof constants "
                                   "(extraction explosion)")
        if rec.get("audit_prints", {}).get("present"):
            return _route_decision("PrintBlockPrune", rec, boundary, notes,
                                   "trailing Print audit block "
                                   "(print-block explosion)")
        comp = rec.get("compile", {})
        if (comp.get("ran") and comp.get("rc") == 124
                and rec.get("bytes", 0) < 1024
                and comp.get("stderr_bytes") == 0):
            payload = _route_decision("DualFaceLocal", rec, boundary, notes,
                                      "timeout with sub-kilobyte source and "
                                      "zero stderr (build_reduction_boom "
                                      "reduction-explosion signature, B1 "
                                      "build leg)")
            payload["size_screen_hint"] = (rec.get("bytes", 0)
                                           < SIZE_SCREEN_HINT_BYTES)
            return payload
        proofs = rec.get("proofs", [])
        edges = rec.get("require_edges", {})
        if (proofs and len(proofs) == 1
                and not edges.get("internal_deps") and not edges.get("external_deps")
                and set(proofs[0].get("tactic_seq", []))
                and set(proofs[0].get("tactic_seq", [])) <= COMPUTE_KINDS):
            return _route_decision("NoCutpointNoSplit", rec, boundary, notes,
                                   "single proof, zero require edges, "
                                   "computation-only tactics (no cut point)")
    missing = ["B2 green-freeze evidence (leaf four-piece receipts)",
               "B3 algo_dominant / algo_switch_feasible evidence",
               "B6 heavy_confirm MeasuredClean time evidence"]
    notes.append("no observation-decidable branch fired; canonical "
                 "joint_route model lives in verified/heavy_route")
    payload = _route_decision("InsufficientEvidence", None, boundary, notes,
                              "missing evidence: %s" % "; ".join(missing))
    payload["missing_evidence"] = missing
    return payload


def _route_decision(token, rec, boundary, notes, evidence):
    """One route-preview payload row.  The branch label and both gate
    class lists are read from the pinned authority row in
    route_ticket.DECISION_GATE_CLASSES (a decision outside the pinned
    vocabulary carries nulls).  The verdict rides the kernel
    route_verdict_of classification and every RED payload carries its
    typed code both top level and inside hard_reds (canon 3.2)."""
    row = route_ticket.DECISION_GATE_CLASSES.get(token)
    payload = {"schema": "route-preview/1", "decision": token,
               "branch": row["branch"] if row else None,
               "boundary": boundary,
               "file": rec.get("path") if rec else None,
               "evidence": evidence,
               "allowed_gate_classes": list(row["allowed"]) if row else None,
               "forbidden_gate_classes": list(row["forbidden"]) if row else None,
               "missing_evidence": [], "notes": notes}
    if token in ROUTE_RED_DECISIONS:
        payload["verdict"] = "RED"
        payload["code"] = (E_ROUTE_INSUFFICIENT
                           if token == "InsufficientEvidence" else token)
        payload["hard_reds"] = [{"code": payload["code"]}]
    else:
        payload["verdict"] = "PASS"
    return payload


# ------------------------------------------------------------- proof-grade
def _model_closure_digest(models_dir=GATES_V3_MODELS_DIR):
    """SHA-256 over the sorted path:digest lines of the three gate models
    plus the extraction entry (the diff_bridge binding list).  Any
    upstream model byte change moves the digest and so the executable
    cache key; a missing model file yields None (fail-closed input)."""
    lines = []
    for name in GATES_V3_CLOSURE:
        path = os.path.join(models_dir, name)
        if not os.path.isfile(path):
            return None
        with open(path, "rb") as fh:
            lines.append("verified/heavy_gates_v3/%s:%s"
                         % (name, hashlib.sha256(fh.read()).hexdigest()))
    return hashlib.sha256(
        "\n".join(sorted(lines)).encode("ascii")).hexdigest()


def _native_gate(explicit=None):
    """Resolve the rw_coq_gates native judge executable.

    Chain: the explicit --native-gate pin, the RW_COQ_GATES_EXE
    environment pin, the closure-digest-keyed cache under the system
    temp dir, then a fresh same-source build through build_native_gate.py
    (the builder handles the frozen host-env snapshot and the opam PATH
    itself; this face only forwards the resolved coqc toolchain so a
    runner without the desk layout can still build).  Returns a
    provenance dict; exe is None when every probe failed, which callers
    must turn into the typed fail-closed red."""
    chain = []
    digest = _model_closure_digest()
    if digest is None:
        chain.append({"probe": "model-closure",
                      "detail": "a model .v of the closure is absent"})
    candidates = []
    if explicit:
        candidates.append(("explicit", explicit))
    candidates.append(("env:" + NATIVE_GATE_ENV,
                       os.environ.get(NATIVE_GATE_ENV)))
    if digest:
        candidates.append(("closure-cache", os.path.join(
            tempfile.gettempdir(), "rw_coq_gates_cache", digest[:16],
            "rw_coq_gates.exe")))
    for label, path in candidates:
        chain.append({"probe": label, "path": path})
        if path and os.path.isfile(path):
            return {"exe": path, "resolved_via": label,
                    "closure_sha256": digest, "chain": chain}
    if digest and os.path.isfile(GATES_V3_BUILDER):
        chain.append({"probe": "build", "builder": GATES_V3_BUILDER})
        cmd = [sys.executable, "-I", GATES_V3_BUILDER, "--stdout-json"]
        if observe.DEFAULT_COQC and os.path.isfile(observe.DEFAULT_COQC):
            bin_dir = os.path.dirname(observe.DEFAULT_COQC)
            cmd += ["--coqc", observe.DEFAULT_COQC,
                    "--ocamlopt", os.path.join(bin_dir, "ocamlopt.exe"),
                    "--ocamlc", os.path.join(bin_dir, "ocamlc.exe")]
        try:
            r = subprocess.run(cmd, capture_output=True, text=True,
                               timeout=NATIVE_BUILD_TIMEOUT_S)
            out_lines = r.stdout.strip().splitlines()
            receipt = json.loads(out_lines[-1]) if out_lines else {}
            exe = receipt.get("exe")
            if r.returncode == 0 and exe and os.path.isfile(exe):
                cache_dir = os.path.join(tempfile.gettempdir(),
                                         "rw_coq_gates_cache", digest[:16])
                os.makedirs(cache_dir, exist_ok=True)
                cached = os.path.join(cache_dir, "rw_coq_gates.exe")
                shutil.copyfile(exe, cached)
                chain.append({"probe": "build", "rc": 0,
                              "exe_sha256": receipt.get("exe_sha256")})
                return {"exe": cached, "resolved_via": "build",
                        "closure_sha256": digest, "chain": chain}
            chain.append({"probe": "build", "rc": r.returncode,
                          "detail": (r.stdout or r.stderr or "")[-200:]})
        except (subprocess.SubprocessError, OSError, ValueError,
                IndexError, KeyError) as exc:
            chain.append({"probe": "build", "detail": str(exc)[:200]})
    return {"exe": None, "resolved_via": None, "closure_sha256": digest,
            "chain": chain}


def _native_grade_batch(exe, bodies):
    """Grade raw proof-body texts through the G line protocol: the native
    side runs mask_codes then grade_masked_codes in one step, so this
    side ships unmasked region text and never pre-judges it.  One
    process per batch, exactly one output line per body; 0=C 1=M 2=T 3=U
    (rw_gates_driver.ml protocol, package W1-A1)."""
    lines = "".join("G %s\n" % b.encode("utf-8").hex() for b in bodies)
    r = subprocess.run([exe], input=lines, capture_output=True, text=True,
                       timeout=NATIVE_BATCH_TIMEOUT_S)
    if r.returncode != 0:
        raise RuntimeError("native judge rc=%d stderr=%s"
                           % (r.returncode, (r.stderr or "")[:200]))
    outs = r.stdout.splitlines()
    if len(outs) != len(bodies):
        raise RuntimeError("native judge line count %d != %d"
                           % (len(outs), len(bodies)))
    grades = []
    for line in outs:
        key = int(line.strip())
        if key not in NATIVE_GRADE_MAP:
            raise RuntimeError("native judge bad grade code %r" % line[:20])
        grades.append(NATIVE_GRADE_MAP[key])
    return grades


def _native_fail_closed(boundary, native, detail=None):
    """The typed fail-closed report (mode=required): zero rows, zero
    grades, one hard red carrying E-COQ-GATE-NATIVE-UNAVAILABLE.  main()
    turns the hard red into verdict=RED rc=1; nothing here grades."""
    red = {"theorem": "*native*", "code": E_NATIVE_UNAVAILABLE,
           "detail": detail or
           "native judge unresolvable; mode=required forbids a "
           "handwritten Python grade"}
    kpi = {"total_thms": 0, "grade_C": 0, "grade_M": 0, "grade_T": 0,
           "grade_U": 0, "t_ratio": "0.00%", "t_ratio_pct": 0.0,
           "t_ratio_num": 0, "t_ratio_den": 0, "unclassified": 0,
           "unclassified_rows": [], "hard_reds": [red], "warnings": [],
           "honest_summary": "native judge unavailable: 0 theorems graded"}
    return {"schema": "proof-grade-report/1", "boundary": boundary,
            "code": E_NATIVE_UNAVAILABLE, "native_gate": native,
            "kpi": kpi, "theorems": []}


def _cross_def_names(masked, file_label):
    """Definition/Fixpoint names of the same-directory internal Require
    targets (the cross-module consumption column, discussion-draft 5.3).
    Unreadable or absent neighbours stay an honest empty list; the names
    never feed the local consumption boolean."""
    if not file_label or not os.path.isfile(file_label):
        return []
    target_dir = os.path.dirname(os.path.abspath(file_label))
    try:
        edges = observe.require_edges(masked, target_dir)
    except OSError:
        return []
    names = []
    for leaf in edges.get("internal_deps", []):
        path = os.path.join(target_dir, leaf + ".v")
        try:
            with open(path, "r", encoding="utf-8", errors="replace") as fh:
                dep_masked, _spans = proof_parse.strip_comments_strings(
                    fh.read())
        except OSError:
            continue
        for match in proof_parse.DECL_RE.finditer(dep_masked):
            if (match.group(1) in proof_parse.DEF_KEYWORDS
                    and match.group(2) not in names):
                names.append(match.group(2))
    return names


def _g5_consumption(body_masked, local_defs, cross_defs):
    """g5_v2 inputs: local def names a consumer-tactic clause substantively
    touches, and the same over cross-module names, reported apart.  A
    clause counts when its head is a consumer tactic and the clause text
    names the definition (word boundary)."""
    consumed, cross_consumed = [], []
    for clause in proof_parse._clause_texts(body_masked):
        head = proof_parse.first_identifier(clause).lower()
        if head not in G5_CONSUMER_HEADS:
            continue
        for name in local_defs:
            if name not in consumed and re.search(
                    r"\b%s\b" % re.escape(name), clause):
                consumed.append(name)
        for name in cross_defs:
            if name not in cross_consumed and name not in local_defs \
                    and re.search(r"\b%s\b" % re.escape(name), clause):
                cross_consumed.append(name)
    return consumed, cross_consumed


def _run_capture_tree(cmd, timeout_s, cwd=None):
    """Bounded direct spawn that also RETURNS the child's stdout/stderr
    bytes (observe.run_with_tree_timeout keeps only the byte counts, and
    a Print Assumptions probe needs the kernel's actual answer lines).
    Whole-tree reclamation mirrors the observe precedent; a tree timeout
    records rc=124."""
    out_fh = tempfile.NamedTemporaryFile(delete=False, suffix=".out")
    err_fh = tempfile.NamedTemporaryFile(delete=False, suffix=".err")
    creation = subprocess.CREATE_NEW_PROCESS_GROUP if os.name == "nt" else 0
    proc = subprocess.Popen(cmd, stdout=out_fh, stderr=err_fh,
                            stdin=subprocess.DEVNULL, cwd=cwd,
                            creationflags=creation)
    timed_out = False
    try:
        proc.wait(timeout=timeout_s)
    except subprocess.TimeoutExpired:
        timed_out = True
        if os.name == "nt":
            subprocess.run(["taskkill", "/F", "/T", "/PID", str(proc.pid)],
                           stdout=subprocess.DEVNULL,
                           stderr=subprocess.DEVNULL, timeout=10)
        else:
            proc.kill()
        proc.wait()
    out_fh.close()
    err_fh.close()
    with open(out_fh.name, "rb") as fh:
        out_b = fh.read()
    with open(err_fh.name, "rb") as fh:
        err_b = fh.read()
    for path in (out_fh.name, err_fh.name):
        try:
            os.unlink(path)
        except OSError:
            pass
    return {"rc": 124 if timed_out else proc.returncode,
            "stdout": out_b.decode("utf-8", "replace"),
            "stderr": err_b.decode("utf-8", "replace"),
            "timed_out": timed_out}


def _pa_receipt_source(pa_receipts, target_path):
    """The --pa-receipts pin first, then the <target>.pa.json sidecar."""
    if pa_receipts:
        return pa_receipts, "receipts"
    if target_path:
        sidecar = target_path + ".pa.json"
        if os.path.isfile(sidecar):
            return sidecar, "sidecar"
    return None, None


def _pa_leg(rows, require_pa, pa_receipts, target_path, coqc, timeout_s,
            hard_reds):
    """--require-pa evidence leg (discussion-draft 7.2).  Fail closed:
    with the flag set, every proof row needs a PA receipt or a live
    Print Assumptions run over its magic-checked compiled module; a
    missing receipt row, an unclosed output, or an unverifiable target
    is a typed red appended to hard_reds, never a silent pass."""
    if not require_pa:
        return None
    names = [row["name"] for row in rows]
    pa_out = {}
    source, via = _pa_receipt_source(pa_receipts, target_path)
    if source:
        try:
            with open(source, "r", encoding="utf-8") as fh:
                data = json.load(fh)
            for item in data.get("theorems", []):
                if isinstance(item, dict) and item.get("name"):
                    pa_out[str(item["name"])] = str(item.get("pa_output",
                                                             ""))
        except (OSError, ValueError) as exc:
            hard_reds.append({"theorem": "*pa*", "code": "E-PA-UNAVAILABLE",
                              "detail": "PA receipt unreadable: %s"
                                        % str(exc)[:120]})
            return {"required": True, "via": via, "source": source,
                    "green": False}
    elif target_path and coqc and os.path.isfile(coqc):
        vo_path = os.path.splitext(target_path)[0] + ".vo"
        magic = None
        if os.path.isfile(vo_path):
            with open(vo_path, "rb") as fh:
                magic = fh.read(PA_MAGIC_LEN).hex()
        if magic != observe.MAGIC:
            hard_reds.append({"theorem": "*pa*", "code": "E-PA-UNAVAILABLE",
                              "detail": "no PA receipt and no "
                                        "magic-checked .vo beside the "
                                        "target"})
            return {"required": True, "via": "live", "green": False}
        stem = os.path.splitext(os.path.basename(target_path))[0]
        driver = "Require Import %s.\n" % stem + "".join(
            "Print Assumptions %s.\n" % n for n in names)
        workdir = tempfile.mkdtemp(prefix="heavygate-pa-")
        dpath = os.path.join(workdir, "zz_pa_probe.v")
        with open(dpath, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(driver)
        root = os.path.dirname(os.path.abspath(target_path)).replace(
            "\\", "/")
        cmd = [coqc, "-native-compiler", "no", "-q", "-Q", root, "", dpath]
        r = _run_capture_tree(cmd, timeout_s, cwd=workdir)
        shutil.rmtree(workdir, ignore_errors=True)
        if r["rc"] != 0:
            hard_reds.append({"theorem": "*pa*", "code": "E-PA-UNAVAILABLE",
                              "detail": "live PA probe rc=%d" % r["rc"]})
            return {"required": True, "via": "live", "green": False}
        closed = r["stdout"].count(PA_CLOSED_SENTENCE)
        has_axioms = "Axioms:" in r["stdout"]
        green = closed == len(names) and not has_axioms
        if not green:
            hard_reds.append({"theorem": "*pa*", "code": "PA-NOT-CLOSED",
                              "detail": "closed=%d of %d, axiom listing=%s"
                                        % (closed, len(names), has_axioms)})
        return {"required": True, "via": "live", "closed": closed,
                "theorem_count": len(names), "green": green}
    else:
        hard_reds.append({"theorem": "*pa*", "code": "E-PA-UNAVAILABLE",
                          "detail": "no PA receipt, no usable coqc, or no "
                                    "target path for a live PA probe"})
        return {"required": True, "via": None, "green": False}
    missing = [n for n in names if n not in pa_out]
    if missing:
        hard_reds.append({"theorem": "*pa*", "code": "PA-ROW-MISSING",
                          "detail": "%d theorem(s) without a PA receipt row"
                                    % len(missing)})
    not_closed = [n for n, out in pa_out.items()
                  if PA_CLOSED_SENTENCE not in out]
    if not_closed:
        hard_reds.append({"theorem": "*pa*", "code": "PA-NOT-CLOSED",
                          "detail": "%d receipt row(s) without %r"
                                    % (len(not_closed), PA_CLOSED_SENTENCE)})
    green = not missing and not not_closed
    return {"required": True, "via": via, "source": source,
            "closed": len(names) - len(not_closed),
            "theorem_count": len(names), "green": green}


def value_gate(extract_products):
    """Engineering-value gate over dual extraction products (canon 4.6.3):
    the extracted OCaml must be at least 400 bytes, must carry a `let`
    witness definition, and both faces must hold Obj.magic at 0/0.
    Unchecked products stay an honest null (returns None); measured
    products that miss the floor return a typed red record."""
    if not extract_products or not extract_products.get("checked"):
        return None
    fails = []
    ml_bytes = extract_products.get("ml_bytes")
    if ml_bytes is None:
        fails.append("ml-bytes-unmeasured")
    elif ml_bytes < ML_MIN_BYTES:
        fails.append("ml-bytes-below-%d" % ML_MIN_BYTES)
    if extract_products.get("witness_symbols_present") is not True:
        fails.append("witness-let-symbol-missing")
    for key in ("obj_magic_ml", "obj_magic_mli"):
        magic = extract_products.get(key)
        if magic is None:
            fails.append(key + "-unmeasured")
        elif magic != 0:
            fails.append(key + "-nonzero")
    if not fails:
        return None
    return {"code": "ML_VACUOUS", "detail": fails}


def grade_face(text, boundary, strict_g5=False, legacy=False,
               extract_products=None, require_pa=False, pa_receipts=None,
               native_gate=None, file_label=None, coqc=None):
    """C/M/T grade face over the native extracted judge (mode=required).

    Every proof body's C/M/T grade comes from the extracted Coq function
    grade_masked_codes (verified/heavy_gates_v3/grade_token_bridge.v) run
    through the rw_coq_gates native executable (G protocol line:
    mask_codes + grade_masked_codes in one step).  Python keeps only
    observation: region location, file-level G1 sweep, statement heads,
    annotation extraction, gate bookkeeping.  When the native judge
    cannot be resolved the whole face fails closed with the typed
    E-COQ-GATE-NATIVE-UNAVAILABLE red and grades nothing; the retired
    grade_cmt path survives only as the --legacy-cmt contrast column,
    which never feeds a gate, a KPI number, or an exit code.

    The kernel-locked gate semantics carried per row: G2 over the FULL
    statement head with word-boundary comparators; G5 exactly
    g5_v2_hard_red (grade_token_bridge.v); G7 delivery_annotation_ok -
    since the judge grades @eq_refl closures C, a GRADE: C annotation on
    such a row now matches its computed grade and delivers.
    """
    native = _native_gate(native_gate)
    if native["exe"] is None:
        return _native_fail_closed(boundary, native)
    masked, _spans = proof_parse.strip_comments_strings(text)
    def_names = [m.group(2) for m in proof_parse.DECL_RE.finditer(masked)
                 if m.group(1) in proof_parse.DEF_KEYWORDS]
    proof_names_all = [m.group(2) for m in proof_parse.DECL_RE.finditer(masked)
                       if m.group(1) in proof_parse.PROOF_KEYWORDS]
    regions = proof_parse.proof_regions(text)
    bodies = [text[r["body_start"]:r["body_end"]] for r in regions]
    try:
        grades = _native_grade_batch(native["exe"], bodies) if bodies else []
    except (RuntimeError, OSError, subprocess.SubprocessError) as exc:
        return _native_fail_closed(
            boundary, native, "native judge batch failed: %s"
            % str(exc)[:160])
    cross_def_names = _cross_def_names(masked, file_label)
    rows = []
    counts = {"C": 0, "M": 0, "T": 0, "U": 0}
    hard_reds = []
    warnings = []
    if extract_products:
        ml_red = value_gate(extract_products)
        if ml_red:
            hard_reds.append({"theorem": "*extraction*", **ml_red})
    # Whole-file G1 sweep over the masked text; each hit is attributed to
    # the theorem whose Proof..closer span contains it, or to *file*.  One
    # hard red per owner, emitted here exactly once.
    g1_by_owner = {}
    g1_hits = []
    for match in G1_DECL_RE.finditer(masked):
        if match.group(1) in G1_MAIN_EXEMPT and boundary != "set":
            continue
        g1_hits.append((match.start(), match.group(1)))
    for token in G1_FILE_TOKENS:
        if token in G1_MAIN_EXEMPT and boundary != "set":
            continue
        for match in re.finditer(r"\b%s\b" % re.escape(token), masked):
            g1_hits.append((match.start(), token))
    for offset, token in sorted(g1_hits):
        owner = "*file*"
        for region in regions:
            if region["body_start"] <= offset < region["body_end"]:
                owner = region["name"]
                break
        entry = g1_by_owner.setdefault(owner, [])
        if token not in [t for _l, t in entry]:
            entry.append((proof_parse.line_of(masked, offset), token))
    for owner, hits in sorted(g1_by_owner.items()):
        hard_reds.append({"theorem": owner, "code": "G1-POISON",
                          "tokens": [t for _l, t in hits],
                          "lines": [l for l, _t in hits]})
    unclassified_rows = []
    for region, grade in zip(regions, grades):
        body_masked = masked[region["body_start"]:region["body_end"]]
        kinds = proof_parse.tactic_kinds(body_masked)
        name = region["name"]
        counts[grade] += 1
        annotated = proof_parse.grade_annotation(text, region)
        stmt = region["stmt_full"]
        gates = {"G1_zero_poison": "RED" if name in g1_by_owner else "GREEN",
                 "G2_prop_leak": "GREEN",
                 "G3_toy_reflexivity": "GREEN",
                 "G4_toy_lia": "GREEN",
                 "G5_def_consumption": "GREEN",
                 "G6_self_ref": "GREEN",
                 "G7_grade_annotation": "GREEN"}
        has_comparator = any(rx.search(stmt) for _name, rx in COMPARATOR_RES)
        bare_qle = BARE_QLE_RE.search(stmt) is not None
        if boundary == "set" and (not has_comparator or bare_qle):
            gates["G2_prop_leak"] = "RED"
            hard_reds.append({"theorem": name, "code": "FACE_NOT_SET"})
        elif boundary != "set" and (not has_comparator or bare_qle):
            gates["G2_prop_leak"] = "ADVISORY"
            warnings.append({"theorem": name, "code": "MAIN-FACE-ADVISORY"})
        if grade == "C":
            gates["G3_toy_reflexivity"] = "FLAG_C"
        if grade == "M":
            gates["G4_toy_lia"] = "FLAG_M"
        # G5 v2: the kernel formula g5_v2_hard_red, mirrored field for
        # field (audit, module_has_local_defs, stmt_mentions_def,
        # def_consumed, strict_g5).  The hard red for a T row applies
        # only with local defs present, zero local consumption, and
        # (strict or a statement reference); C/M rows only answer to the
        # explicit strict demand.  Zero-consumption T rows without a
        # hard red carry the diagnostic note instead of a kill.
        consumed, cross_consumed = _g5_consumption(body_masked, def_names,
                                                   cross_def_names)
        stmt_ment = any(re.search(r"\b%s\b" % re.escape(d), stmt)
                        for d in def_names)
        has_local_defs = bool(def_names)
        if grade == "T":
            g5_hard = (has_local_defs and not consumed
                       and (strict_g5 or stmt_ment))
        else:
            g5_hard = strict_g5 and has_local_defs and not consumed
        if g5_hard:
            gates["G5_def_consumption"] = "FAIL_TOY"
            hard_reds.append({"theorem": name,
                              "code": "TOY_T_MASQUERADE" if grade == "T"
                              else "G5-STRICT-ZERO"})
        elif grade == "T" and not consumed:
            gates["G5_def_consumption"] = "NOTE"
            warnings.append({"theorem": name,
                             "code": "certificate-only/no-def-consumption"})
        self_ref = re.search(r"\b%s\b(?!')" % re.escape(name), body_masked)
        if self_ref:
            gates["G6_self_ref"] = "RED"
            hard_reds.append({"theorem": name, "code": "SELF-REFERENCE"})
        # G7 is delivery_annotation_ok (grade_token_bridge.v): equal and
        # both non-U.  An @eq_refl closure the judge grades C may carry
        # GRADE: C and deliver; U rows stay undeliverable under any tag.
        if annotated is None:
            gates["G7_grade_annotation"] = "RED"
            hard_reds.append({"theorem": name, "code": "G7-GRADE-MISSING"})
        elif annotated != grade or grade == "U":
            gates["G7_grade_annotation"] = "RED"
            hard_reds.append({"theorem": name, "code": "G7-GRADE-MISMATCH",
                              "annotated": annotated, "computed": grade})
        row = {"name": name, "line": region["line"], "keyword": region["keyword"],
               "grade_cmt": grade, "annotated_grade": annotated,
               "kpi_nontrivial": proof_parse.nontrivial_kpi(grade),
               "tactic_seq": kinds,
               "g5_consumed": consumed,
               "g5_stmt_mentions_local_def": stmt_ment,
               "cross_module_def_consumption": cross_consumed,
               "gates": gates,
               "hard_red": any(h.get("theorem") == name
                               for h in hard_reds)}
        if legacy:
            row["legacy_cmt_grade"] = _legacy_grade(kinds)
        if grade == "U":
            unclassified_rows.append(
                {"name": name, "file": file_label, "line": region["line"],
                 "body_head": re.sub(r"\s+", " ", body_masked)[:120]})
        rows.append(row)
    pa = _pa_leg(rows, require_pa, pa_receipts, file_label,
                 coqc or observe.DEFAULT_COQC, PA_PROBE_TIMEOUT_S,
                 hard_reds)
    total = len(rows)
    pct_hundredths = ((counts["T"] * 10000 * 2 + total) // (2 * total)
                      if total else 0)
    kpi = {"total_thms": total, "grade_C": counts["C"], "grade_M": counts["M"],
           "grade_T": counts["T"], "grade_U": counts["U"],
           "t_ratio": "%d.%02d%%" % (pct_hundredths // 100,
                                     pct_hundredths % 100),
           "t_ratio_pct": pct_hundredths / 100.0,
           "t_ratio_num": counts["T"], "t_ratio_den": total,
           "unclassified": counts["U"],
           "unclassified_rows": unclassified_rows,
           "pa": pa, "hard_reds": hard_reds, "warnings": warnings}
    red_codes = sorted({h["code"] for h in hard_reds})
    kpi["honest_summary"] = (
        "%d theorems: C=%d M=%d T=%d U=%d; hard-red codes: %s"
        % (total, counts["C"], counts["M"], counts["T"], counts["U"],
           ",".join(red_codes) if red_codes else "none"))
    with open(native["exe"], "rb") as fh:
        exe_sha = hashlib.sha256(fh.read()).hexdigest()
    return {"schema": "proof-grade-report/1", "boundary": boundary,
            "native_gate": {"resolved_via": native["resolved_via"],
                            "exe_sha256": exe_sha,
                            "closure_sha256": native["closure_sha256"]},
            "kpi": kpi, "theorems": rows}


def _legacy_grade(kinds):
    """The flawed single-fallback algorithm (canon D-2) kept behind a flag
    for the contrast column only; it never feeds KPI or G7."""
    c_set = {"vm_compute", "reflexivity", "exact"}
    m_set = {"lia", "lqa", "omega", "intuition"}
    if kinds and all(k in c_set for k in kinds):
        return "C"
    if kinds and all(k in m_set for k in kinds):
        return "M"
    return "T"


# ---------------------------------------------------------------- toy-scan
def toy_class_of(kinds):
    """Step-count toy taxonomy (whitepaper 6 / toy-proof-scan canon):
    TOY_STRONG <= 2 steps all trivial; TOY_LIGHT <= 5 steps without the
    heavy weapons (lia-family steps count as structure here, so they fall
    to NONTRIVIAL); else NONTRIVIAL.  Empty bodies classify as None."""
    if not kinds:
        return None
    if len(kinds) <= 2 and all(k in TOY_TRIVIAL_KINDS for k in kinds):
        return "TOY_STRONG"
    if len(kinds) <= 5 and not any(k in TOY_WEAPON_KINDS for k in kinds):
        return "TOY_LIGHT"
    return "NONTRIVIAL"


def toy_face(text, boundary):
    report = grade_face(text, boundary)
    rows = []
    for thm in report["theorems"]:
        gates = thm["gates"]
        toy = toy_class_of(thm.get("tactic_seq"))
        row = {"name": thm["name"], "grade_cmt": thm["grade_cmt"],
               "gates": gates, "toy_class": toy}
        if toy is None:
            row["warnings"] = ["NEEDS-TOY-REVIEW"]
        rows.append(row)
    note = ("toy_class is the standalone step-count taxonomy "
            "(TOY_STRONG/TOY_LIGHT/NONTRIVIAL); it never overwrites or "
            "feeds the C/M/T grade (canon 4.6.1)")
    return {"schema": "toy-scan-report/1", "boundary": boundary,
            "kpi": report["kpi"], "theorems": rows, "notes": [note]}


# -------------------------------------------------------------- split-audit
# A vernac sentence ends at a dot followed by whitespace or end of text;
# qualified names (Nat.mul_1_r) carry their dots without trailing space
# and never split.  Both the definition-block closer and the context
# sentence walker ride this single rule.
SENTENCE_DOT_RE = re.compile(r"\.(?=\s|$)")
PROOF_CLOSER_RE = re.compile(r"\b(?:Qed|Defined|Admitted|Save)\s*\.")


def _decl_ranges(masked):
    """Closed (start, end) spans of every declaration block over the
    masked text (discussion-draft 4.5.1): a proof block ends at its own
    Qed./Defined./Admitted./Save. closer and a Definition/Fixpoint
    block ends at its own sentence dot, so a block can never swallow
    the trailing End/Close commands nor leak the leading Section
    wrapper into a neighbouring block.  A closer is only searched up to
    the next declaration start, so a malformed block without its own
    closer falls back to the old next-declaration boundary instead of
    stealing the following block's."""
    matches = list(proof_parse.DECL_RE.finditer(masked))
    ranges = []
    for idx, match in enumerate(matches):
        limit = matches[idx + 1].start() if idx + 1 < len(matches) \
            else len(masked)
        if match.group(1) in proof_parse.PROOF_KEYWORDS:
            closer = PROOF_CLOSER_RE.search(masked, match.end(), limit)
            end = closer.end() if closer else limit
        else:
            dot = SENTENCE_DOT_RE.search(masked, match.end(), limit)
            end = dot.end() if dot else limit
        ranges.append((match.start(), end))
    return ranges


def _decl_blocks(text):
    """Declaration blocks anchored at masked declaration keywords; each
    block keeps its raw text with Require lines stripped (registry lines
    never count as moved substance).  Block ends are closed boundaries
    (own Qed./Defined./sentence dot), never the next declaration."""
    masked, _spans = proof_parse.strip_comments_strings(text)
    blocks = []
    for start, end in _decl_ranges(masked):
        match = proof_parse.DECL_RE.search(masked, start, end)
        raw = text[start:end]
        kept = [ln for ln in raw.splitlines()
                if not ln.strip().startswith("Require")]
        body = "\n".join(kept).strip()
        if body:
            blocks.append({"name": match.group(2), "keyword": match.group(1),
                           "line": masked.count("\n", 0, start) + 1,
                           "text": body})
    return blocks


def _context_profile(text):
    """Non-declaration context items plus Section balance over the
    masked text (split_release_gate.v split_conserved_v2): the regions
    outside the closed declaration blocks are walked sentence by
    sentence; Require lines stay registry-only, Section/End tokens feed
    the open/close counters, and every other sentence (Variable, Ltac,
    Hypothesis, Notation, Close Scope, ...) lands in the item multiset
    as a whitespace-normalized hash.  A dropped context item therefore
    breaks conservation while a legal Section unwrap (balanced open and
    close, empty item multiset) stays green."""
    masked, _spans = proof_parse.strip_comments_strings(text)
    ranges = _decl_ranges(masked)
    items = []
    section_open = 0
    section_close = 0
    pos = 0
    for start, end in ranges + [(len(masked), len(masked))]:
        region_end = start
        while pos < region_end:
            dot = SENTENCE_DOT_RE.search(masked, pos, region_end)
            cut = dot.end() if dot else region_end
            sentence = masked[pos:cut].strip()
            pos = cut
            if not re.search(r"[A-Za-z_]", sentence):
                continue
            head = sentence.split()[0] if sentence.split() else ""
            if head == "Require":
                continue
            if head == "Section":
                section_open += 1
                continue
            if head == "End":
                section_close += 1
                continue
            items.append(_block_hash(re.sub(r"\s+", " ", sentence)))
        pos = max(pos, end)
    return items, section_open, section_close


def _block_hash(text):
    return hashlib.sha256(text.replace("\r\n", "\n").encode("utf-8")).hexdigest()


def _entities(leaf_text):
    masked, _spans = proof_parse.strip_comments_strings(leaf_text)
    return [m.group(2) for m in proof_parse.DECL_RE.finditer(masked)]


def _export_edges(leaf_texts):
    """Export-only edges inside the family, extracted with the single
    observe.REQUIRE_RE (canon 4.7 item 1); targets match by the last
    segment of the logical name."""
    edges = {}
    for name, text in leaf_texts.items():
        masked, _sp = proof_parse.strip_comments_strings(text)
        for match in observe.REQUIRE_RE.finditer(masked):
            if not re.search(r"\bExport\b", match.group(0)):
                continue
            for target in match.group(1).split():
                leaf = target.split(".")[-1]
                if leaf in leaf_texts and leaf != name:
                    edges.setdefault(name, set()).add(leaf)
    return edges


def _reachable(start, edges):
    """BFS closure over the directed edge map, start excluded."""
    seen = set()
    frontier = [start]
    while frontier:
        node = frontier.pop()
        for nxt in edges.get(node, ()):
            if nxt == start or nxt in seen:
                continue
            seen.add(nxt)
            frontier.append(nxt)
    return seen


def _reaches(edge_list, u, v, fuel):
    """Bounded reachability, the split_conservation_gate.v `reaches` port:
    fuel 0 answers u = v only; every further step walks one edge.  A
    cycle is a back edge whose head reaches the tail within the
    node-count fuel, so the detection always terminates."""
    if fuel == 0:
        return u == v
    if u == v:
        return True
    return any(_reaches(edge_list, w, v, fuel - 1)
               for (s, w) in edge_list if s == u)


def _cycle_nodes(family_names, edge_list):
    """Every node that sits on a dependency cycle (split_conservation_gate.v
    `has_cycle` port): for each edge (u, v), u is on a cycle when v
    reaches u back within len(family) fuel."""
    fuel = max(len(family_names), 1)
    nodes = set()
    for (u, v) in edge_list:
        if _reaches(edge_list, v, u, fuel):
            nodes.add(u)
            nodes.add(v)
    return sorted(nodes)


def shell_class(name, leaf_texts):
    """Canon 4.7 item 1: ContentLeaf / ExportChainLegal / ThinShellRed.
    An entity-less leaf walks its Require Export closure through the
    family: a closure that reaches any entity-bearing leaf is a legal
    forwarding umbrella (advisory only, never a hard red); a closure
    with no entity at all is a thin shell (hard red).  Export cycles in
    the family are reported separately as the EXPORT-CYCLE structure
    red, so an umbrella ring can never dodge the structural check."""
    entities = _entities(leaf_texts[name])
    if entities:
        return "ContentLeaf", entities
    edges = _export_edges(leaf_texts)
    closure = _reachable(name, edges)
    entity_leaves = {n for n, text in leaf_texts.items() if _entities(text)}
    if closure & entity_leaves:
        return "ExportChainLegal", entities
    return "ThinShellRed", entities


def _decl_closure(text):
    """Masked per-declaration closure map (canon 4.7 item 2): a proof
    declaration is closed when its own closed block carries
    Qed./Defined.; a Definition/Fixpoint binding is closed when no
    Admitted rides in its masked body."""
    masked, _sp = proof_parse.strip_comments_strings(text)
    matches = list(proof_parse.DECL_RE.finditer(masked))
    ranges = _decl_ranges(masked)
    closed = set()
    for match, (start, end) in zip(matches, ranges):
        block = masked[start:end]
        keyword, name = match.group(1), match.group(2)
        if keyword in proof_parse.PROOF_KEYWORDS:
            ok = re.search(r"\b(?:Qed|Defined)\s*\.", block) is not None
        else:
            ok = re.search(r"\bAdmitted\b", block) is None
        if ok:
            closed.add(name)
    return closed


def _stmt_head_hashes(text):
    """Statement-head multiset for slim-equiv (canon 4.7 item 3c): for
    every declaration, keyword + name + the full verbatim head from the
    keyword through just before the proof body (the whole block when the
    declaration carries none).  A tampered proposition changes the hash;
    a proof body rewritten over a certified equivalence bridge does
    not.  The proof start is the first word-boundary `Proof` token
    inside the block's own closed range, so a name such as ProofShape
    can never truncate the statement head early."""
    masked, _spans = proof_parse.strip_comments_strings(text)
    ranges = _decl_ranges(masked)
    matches = list(proof_parse.DECL_RE.finditer(masked))
    hashes = []
    for match, (start, end) in zip(matches, ranges):
        proof = re.search(r"\bProof\b", masked[match.end():end])
        proof_at = match.end() + proof.start() if proof else end
        head = re.sub(r"\s+", " ", text[match.start():proof_at].strip())
        hashes.append(_block_hash("%s %s" % (match.group(1), head)))
    return sorted(hashes)


def _bridge_pa_closed(bridge, pin_dir):
    """bridges_pa_closed evidence (split_release_gate.v slim_in): the
    bridge entry must carry explicit PA evidence - a pa_output text
    holding the kernel Closed sentence, or a pa_log_path file holding
    it whose optional pa_log_sha256 also matches.  Wave 1 reads only
    these collector-provided pin fields; the live PA leg over the
    bridge sources lands with the Wave 2 value-gate wiring."""
    if not isinstance(bridge, dict) or bridge.get("pa_closed") is not True:
        return False
    if PA_CLOSED_SENTENCE in (bridge.get("pa_output") or ""):
        return True
    log_path = bridge.get("pa_log_path")
    if isinstance(log_path, str) and log_path:
        resolved = log_path if os.path.isabs(log_path) \
            else os.path.join(pin_dir, log_path)
        if os.path.isfile(resolved):
            with open(resolved, "r", encoding="utf-8",
                      errors="replace") as fh:
                log_text = fh.read()
            claimed = bridge.get("pa_log_sha256")
            if PA_CLOSED_SENTENCE in log_text and \
                    (claimed is None or claimed
                     == hashlib.sha256(log_text.encode("utf-8")).hexdigest()):
                return True
    return False


def _order_entry_stem(line):
    """Exact registry stem (canon 4.7 item 5): first whitespace token of
    the stripped line, .v suffix removed.  Foo and FooBar are distinct
    stems (split_conservation_gate.v mem_exact)."""
    stripped = line.strip()
    if not stripped:
        return None
    stem = stripped.split()[0]
    if stem.endswith(".v"):
        stem = stem[:-2]
    return stem


def _coqproject_entry_stems(path, hard_reds):
    """Token-level exact stems of one _CoqProject body (canon 4.7 item 5);
    the bare-path rule of item 4.7 stays: an entry carrying a path
    separator is the COQPROJECT-NONBARE-PATH red."""
    stems = []
    with open(path, "r", encoding="utf-8", errors="replace") as fh:
        for ln in fh:
            token = ln.strip()
            if not token or token.startswith("#"):
                continue
            parts = token.split()
            if parts[0] in ("-Q", "-R", "-I", "-arg"):
                continue
            for piece in parts:
                if "/" in piece or "\\" in piece:
                    hard_reds.append({"code": "COQPROJECT-NONBARE-PATH",
                                      "entry": piece})
                    piece = re.split(r"[\\/]", piece)[-1]
                stems.append(piece[:-2] if piece.endswith(".v") else piece)
    return stems


def _receipts_green(path, notes):
    """Disk-verified gate receipts (discussion-draft 4.1): every leaf
    entry must carry vo_path and src_path pointing at real files, the
    .vo first 8 bytes must be the 9.3 magic, both claimed SHA-256
    fields must match the freshly recomputed file digests, the .vo
    mtime must not be older than its .v, and the PA evidence must
    carry the kernel Closed sentence (in pa_output, or in a
    pa_log_path file whose optional pa_log_sha256 also matches).
    Self-written booleans alone (rc/pa_closed/vo_magic/
    mtime_vo_gt_v) are never trusted again: the collector's own
    re-read of the artifacts is the only green source."""
    if not path or not os.path.isfile(path):
        return False
    try:
        with open(path, "r", encoding="utf-8") as fh:
            receipts = json.load(fh)
    except (OSError, ValueError):
        notes.append("gate receipts file exists but is not parseable JSON")
        return False
    entries = receipts.get("leaves") if isinstance(receipts, dict) else receipts
    if not isinstance(entries, list) or not entries:
        notes.append("gate receipts carry no leaf entries")
        return False

    def entry_ok(entry):
        if not isinstance(entry, dict):
            notes.append("gate receipt entry is not an object")
            return False
        if entry.get("rc") != 0:
            notes.append("gate receipt entry rc is not 0")
            return False
        vo_path = entry.get("vo_path")
        src_path = entry.get("src_path")
        if not (isinstance(vo_path, str) and vo_path
                and os.path.isfile(vo_path)):
            notes.append("gate receipt vo_path missing or .vo absent on disk")
            return False
        if not (isinstance(src_path, str) and src_path
                and os.path.isfile(src_path)):
            notes.append("gate receipt src_path missing or .v absent on disk")
            return False
        with open(vo_path, "rb") as fh:
            vo_bytes = fh.read()
        with open(src_path, "rb") as fh:
            src_bytes = fh.read()
        if len(vo_bytes) < 8 or vo_bytes[:8].hex() != observe.MAGIC:
            notes.append("gate receipt .vo first 8 bytes are not the 9.3 magic")
            return False
        if entry.get("vo_sha256") != hashlib.sha256(vo_bytes).hexdigest() \
                or entry.get("src_sha256") \
                != hashlib.sha256(src_bytes).hexdigest():
            notes.append("gate receipt sha fields do not match the "
                         "recomputed file digests")
            return False
        if os.path.getmtime(vo_path) < os.path.getmtime(src_path):
            notes.append("gate receipt .vo mtime is older than its .v")
            return False
        if entry.get("pa_closed") is not True:
            notes.append("gate receipt pa_closed is not true")
            return False
        if PA_CLOSED_SENTENCE in (entry.get("pa_output") or ""):
            return True
        log_path = entry.get("pa_log_path")
        if isinstance(log_path, str) and os.path.isfile(log_path):
            with open(log_path, "r", encoding="utf-8",
                      errors="replace") as fh:
                log_text = fh.read()
            claimed = entry.get("pa_log_sha256")
            if PA_CLOSED_SENTENCE in log_text and \
                    (claimed is None or claimed
                     == hashlib.sha256(log_text.encode("utf-8")).hexdigest()):
                return True
        notes.append("gate receipt PA evidence does not carry the kernel "
                     "Closed sentence")
        return False

    return all(entry_ok(e) for e in entries)


def _consumers_valid(path, notes, leaf_names, orig_base, hard_reds):
    """consumers_census_valid (discussion-draft 4.1): every census item
    must name a module whose .v really exists under the consumer root
    (the census file's directory, logical dots as path separators) and
    every minimal_deps entry must land inside the new leaf family; a
    dep still naming the retired orig monolith is the
    CONSUMER-STILL-DEPENDS-ON-ORIG hard red and the census is not
    valid."""
    if not path or not os.path.isfile(path):
        return False
    try:
        with open(path, "r", encoding="utf-8") as fh:
            census = json.load(fh)
    except (OSError, ValueError):
        notes.append("consumers census file exists but is not parseable JSON")
        return False
    consumers = census.get("consumers") if isinstance(census, dict) else None
    if not isinstance(consumers, list) or not consumers:
        notes.append("consumers census carries no consumers list")
        return False
    root = os.path.dirname(os.path.abspath(path))
    valid = True
    for item in consumers:
        if not isinstance(item, dict):
            notes.append("consumers census entry is not an object")
            valid = False
            continue
        module = item.get("module")
        deps = item.get("minimal_deps")
        if not (isinstance(module, str) and module
                and isinstance(deps, list)):
            notes.append("consumers census entry lacks module/minimal_deps")
            valid = False
            continue
        for dep in deps:
            if not isinstance(dep, str) or not dep:
                notes.append("consumers census minimal_deps entry is not a "
                             "name")
                valid = False
            elif dep == orig_base:
                hard_reds.append({"code": "CONSUMER-STILL-DEPENDS-ON-ORIG",
                                  "module": module, "dep": dep})
                valid = False
            elif leaf_names and dep not in leaf_names:
                notes.append("consumers census minimal_deps entry outside "
                             "the new leaf family: %s" % dep)
                valid = False
        candidates = [os.path.join(root, *module.split(".")) + ".v",
                      os.path.join(root, module) + ".v"]
        if not any(os.path.isfile(c) for c in candidates):
            notes.append("consumers census module has no .v under the "
                         "consumer root: %s" % module)
            valid = False
    return valid


def split_audit(args):
    notes = []
    if not args.orig or not os.path.isfile(args.orig):
        return None, "E-ORIG-MISSING"
    leaves = args.leaves or []
    for leaf in leaves:
        if not os.path.isfile(leaf):
            return None, "E-LEAF-MISSING:" + leaf
    with open(args.orig, "r", encoding="utf-8", errors="replace") as fh:
        orig_text = fh.read()
    leaf_texts = {}
    for leaf in leaves:
        with open(leaf, "r", encoding="utf-8", errors="replace") as fh:
            leaf_texts[os.path.splitext(os.path.basename(leaf))[0]] = fh.read()
    hard_reds = []
    advisories = []

    # Judgment 1 (canon 4.7 item 1): thin shell via the Export closure,
    # plus the family-wide export-cycle structure red.
    export_edges = _export_edges(leaf_texts)
    classes = {}
    for name in leaf_texts:
        classes[name], _ents = shell_class(name, leaf_texts)
        if classes[name] == "ThinShellRed":
            hard_reds.append({"code": "THIN-SHELL", "leaf": name})
    export_edge_list = sorted((u, v) for u in export_edges
                              for v in export_edges[u])
    export_cycle = _cycle_nodes(leaf_texts, export_edge_list)
    if export_cycle:
        hard_reds.append({"code": "EXPORT-CYCLE", "nodes": export_cycle})
    if any(v == "ExportChainLegal" for v in classes.values()):
        advisories.append({"code": "EXPORT-CHAIN-IN-FAMILY"})

    # Judgment 2 (canon 4.7 item 2): canonical names must be present AND
    # closed; deferred marks scan comments for machine markers only,
    # while the vernac Admitted/Abort scan runs on the masked code text.
    canonical = args.canonical_names
    if not canonical:
        masked_orig, _sp = proof_parse.strip_comments_strings(orig_text)
        canonical = [m.group(2) for m in proof_parse.DECL_RE.finditer(masked_orig)
                     if m.group(1) in proof_parse.PROOF_KEYWORDS
                     or m.group(1) in proof_parse.DEF_KEYWORDS]
    closed_names = set()
    for text in leaf_texts.values():
        closed_names |= _decl_closure(text)
    present = {n for text in leaf_texts.values() for n in _entities(text)}
    missing = [n for n in canonical
               if n not in present or n not in closed_names]
    if missing:
        hard_reds.append({"code": "MISSING_CANONICAL", "names": missing})
    deferred = []
    vernac_poison = []
    for name, text in list(leaf_texts.items()) + [("orig", orig_text)]:
        _, spans = proof_parse.strip_comments_strings(text)
        comments = " ".join(text[s:e] for s, e in spans)
        for mark in DEFERRED_MARKS:
            if mark in comments:
                deferred.append({"where": name, "mark": mark})
        masked_scan, _sp2 = proof_parse.strip_comments_strings(text)
        for match in VERNAC_POISON_RE.finditer(masked_scan):
            vernac_poison.append({"where": name, "token": match.group(1),
                                  "line": masked_scan.count("\n", 0, match.start()) + 1})
    if deferred:
        hard_reds.append({"code": "DEFERRED-NONEMPTY", "found": deferred})
    if vernac_poison:
        hard_reds.append({"code": "ADMITTED-IN-LEAF", "found": vernac_poison})

    # Judgment 3 (canon 4.7 item 3 + split_release_gate.v): the
    # conservation triple is the closed-boundary declaration multiset,
    # the non-declaration context-item multiset, and Section balance.
    # slim-equiv replaces the declaration multiset with the model 3
    # eight-condition slim_equiv_v2_ok conjunct set (pin_sha_expected,
    # pin_sha_match, unhashed_bridges == 0, bridge_hash_mismatch == 0,
    # bridge_count > 0, stmt_heads_eq, bridges_pa_closed,
    # mode_forwarded) before any proof-body rewrite is accepted: a
    # missing --equiv-pin-sha256 is pin_sha_expected=False (refused,
    # never a defaulted True) and a bridge without an md5 field is the
    # E-SLIM-BRIDGE-HASH-UNPINNED red.  Both modes run the masked
    # Admitted scan.
    orig_blocks = _decl_blocks(orig_text)
    leaf_blocks = []
    for text in leaf_texts.values():
        leaf_blocks.extend(_decl_blocks(text))
    orig_mset = sorted(_block_hash(b["text"]) for b in orig_blocks)
    leaf_mset = sorted(_block_hash(b["text"]) for b in leaf_blocks)
    orig_ctx, orig_sec_open, orig_sec_close = _context_profile(orig_text)
    leaf_ctx = []
    if orig_sec_open != orig_sec_close:
        hard_reds.append({"code": "SECTION-UNBALANCED", "leaf": "orig"})
    for leaf_name, text in leaf_texts.items():
        items, sec_open, sec_close = _context_profile(text)
        leaf_ctx.extend(items)
        if sec_open != sec_close:
            hard_reds.append({"code": "SECTION-UNBALANCED", "leaf": leaf_name})
    context_equal = sorted(orig_ctx) == sorted(leaf_ctx)
    if not context_equal:
        hard_reds.append({"code": "CONTEXT-ITEM-MISMATCH",
                          "orig_items": len(orig_ctx),
                          "leaf_items": len(leaf_ctx)})
    slim_conjuncts = None
    if args.mode == "slim-equiv":
        if not args.equiv_pins:
            return None, "E-SLIM-EQUIV-UNPINNED"
        expected_sha = getattr(args, "equiv_pin_sha256", None)
        pin_sha_expected = bool(expected_sha)
        if not pin_sha_expected:
            hard_reds.append({"code": "E-SLIM-EQUIV-PIN-SHA-MISSING",
                              "path": args.equiv_pins})
        slim_conjuncts = {"pin_file_present": False,
                          "pin_hash_matches": False,
                          "pin_sha_expected": pin_sha_expected,
                          "pin_sha_match": False,
                          "bridge_count": 0,
                          "unhashed_bridges": 0,
                          "bridge_hash_mismatch": 0,
                          "bridges_pa_closed": False,
                          "stmt_heads_eq": False,
                          "mode_forwarded": True}
        if os.path.isfile(args.equiv_pins):
            slim_conjuncts["pin_file_present"] = True
            with open(args.equiv_pins, "rb") as fh:
                pin_bytes = fh.read()
            if expected_sha:
                actual_sha = hashlib.sha256(pin_bytes).hexdigest()
                if actual_sha != expected_sha:
                    hard_reds.append({"code": "E-SLIM-EQUIV-PIN-HASH-MISMATCH",
                                      "path": args.equiv_pins})
                else:
                    slim_conjuncts["pin_sha_match"] = True
                    slim_conjuncts["pin_hash_matches"] = True
            try:
                pin = json.loads(pin_bytes.decode("utf-8"))
            except ValueError:
                pin = None
            bridges = []
            if not isinstance(pin, dict) or pin.get("schema") != SLIM_PIN_SCHEMA \
                    or not isinstance(pin.get("bridges"), list) \
                    or not pin.get("bridges"):
                hard_reds.append({"code": "E-SLIM-EQUIV-PIN-INVALID",
                                  "path": args.equiv_pins,
                                  "want_schema": SLIM_PIN_SCHEMA})
            else:
                bridges = pin["bridges"]
                bridges_ok = True
                bridges_pa = True
                unhashed = 0
                mismatched = 0
                pin_dir = os.path.dirname(os.path.abspath(args.equiv_pins))
                for bridge in bridges:
                    bpath = bridge.get("path") if isinstance(bridge, dict) \
                        else bridge
                    if not isinstance(bpath, str) or not bpath:
                        bridges_ok = False
                        hard_reds.append({"code": "E-SLIM-EQUIV-BRIDGE-MISSING",
                                          "path": bpath})
                        continue
                    resolved = bpath if os.path.isabs(bpath) \
                        else os.path.join(pin_dir, bpath)
                    if not os.path.isfile(resolved):
                        bridges_ok = False
                        hard_reds.append({"code": "E-SLIM-EQUIV-BRIDGE-MISSING",
                                          "path": bpath})
                        continue
                    if not (isinstance(bridge, dict) and bridge.get("md5")):
                        unhashed += 1
                        bridges_ok = False
                        hard_reds.append(
                            {"code": "E-SLIM-BRIDGE-HASH-UNPINNED",
                             "path": bpath})
                    else:
                        with open(resolved, "rb") as fh:
                            digest = hashlib.md5(fh.read()).hexdigest()
                        if digest != bridge["md5"]:
                            mismatched += 1
                            bridges_ok = False
                            hard_reds.append(
                                {"code": "E-SLIM-EQUIV-BRIDGE-MD5-MISMATCH",
                                 "path": bpath})
                    if not _bridge_pa_closed(bridge, pin_dir):
                        bridges_pa = False
                        hard_reds.append(
                            {"code": "E-SLIM-BRIDGE-PA-UNVERIFIED",
                             "path": bpath})
                slim_conjuncts["bridge_count"] = len(bridges)
                slim_conjuncts["unhashed_bridges"] = unhashed
                slim_conjuncts["bridge_hash_mismatch"] = mismatched
                slim_conjuncts["bridges_ok"] = bridges_ok
                slim_conjuncts["bridges_pa_closed"] = bridges_pa
        else:
            hard_reds.append({"code": "E-SLIM-EQUIV-PIN-ABSENT",
                              "path": args.equiv_pins})
        orig_head_mset = _stmt_head_hashes(orig_text)
        leaf_head_mset = []
        for text in leaf_texts.values():
            leaf_head_mset.extend(_stmt_head_hashes(text))
        leaf_head_mset.sort()
        slim_conjuncts["stmt_heads_eq"] = orig_head_mset == leaf_head_mset
        verbatim_equal = (slim_conjuncts["pin_sha_expected"]
                          and slim_conjuncts["pin_sha_match"]
                          and slim_conjuncts["unhashed_bridges"] == 0
                          and slim_conjuncts["bridge_hash_mismatch"] == 0
                          and slim_conjuncts["bridge_count"] > 0
                          and slim_conjuncts["stmt_heads_eq"]
                          and slim_conjuncts["bridges_pa_closed"]
                          and slim_conjuncts["mode_forwarded"])
        verbatim_mode = "slim-equiv"
        payload_extra = {"slim_equiv_conjuncts": slim_conjuncts}
    else:
        verbatim_equal = orig_mset == leaf_mset and context_equal
        verbatim_mode = "verbatim"
        payload_extra = {}
    if not verbatim_equal:
        hard_reds.append({"code": "VERBATIM-MSET-MISMATCH",
                          "orig_blocks": len(orig_mset),
                          "leaf_blocks": len(leaf_mset)})

    # Judgment 4 (canon 4.7 item 4): Import and Export are the same
    # dependency edge; the dead never-matching regex is gone (edges come
    # from observe.REQUIRE_RE); cycles are decided by bounded
    # reachability and layers are computed only on a verified DAG.  A
    # leaf requiring itself is the LAYER-SELF-LOOP red; the sibling
    # same-layer check runs only against caller-declared target layers.
    family_names = list(leaf_texts.keys())
    edges = {name: set() for name in family_names}
    self_loops = []
    for name, text in leaf_texts.items():
        masked_leaf, _sp = proof_parse.strip_comments_strings(text)
        for match in observe.REQUIRE_RE.finditer(masked_leaf):
            for target in match.group(1).split():
                leaf_name = target.split(".")[-1]
                if leaf_name == name:
                    self_loops.append(name)
                elif leaf_name in edges:
                    edges[name].add(leaf_name)
    if self_loops:
        hard_reds.append({"code": "LAYER-SELF-LOOP",
                          "leaves": sorted(set(self_loops))})
    edge_list = sorted((u, v) for u in edges for v in edges[u])
    dep_cycle = _cycle_nodes(family_names, edge_list)
    if dep_cycle:
        hard_reds.append({"code": "LAYER-CYCLE", "nodes": dep_cycle})
    layers = {name: 0 for name in family_names}
    if not dep_cycle:
        changed = True
        rounds = 0
        while changed and rounds <= len(family_names):
            changed = False
            rounds += 1
            for name in family_names:
                for target in edges[name]:
                    candidate = layers[target] + 1
                    if candidate > layers[name]:
                        layers[name] = candidate
                        changed = True
    declared = getattr(args, "leaf_layers", None)
    if declared:
        if isinstance(declared, str):
            try:
                with open(declared, "r", encoding="utf-8") as fh:
                    loaded = json.load(fh)
            except (OSError, ValueError):
                loaded = None
                notes.append("declared leaf layers file is not parseable JSON")
            if isinstance(loaded, dict):
                declared = loaded.get("layers", loaded)
        if isinstance(declared, dict):
            for (u, v) in edge_list:
                lu = declared.get(u)
                lv = declared.get(v)
                if isinstance(lu, int) and isinstance(lv, int) and lu == lv:
                    hard_reds.append({"code": "LAYER-INVERTED",
                                      "same_layer_edge": [u, v]})
    if 4 <= len(family_names) <= 8:
        sizes = [len(t.splitlines()) for t in leaf_texts.values()]
        if any(s < 80 or s > 500 for s in sizes):
            advisories.append({"code": "LEAF-SIZE-BAND-ADVISORY"})
    elif len(family_names) > 8:
        advisories.append({"code": "LEAF-COUNT-ADVISORY",
                           "leaves": len(family_names)})

    # Judgment 5 (canon 4.7 item 5): retirement registries match exact
    # module stems on both books; a surviving longer name never fires a
    # residue red for a retired shorter stem.
    order_lines = []
    for path in args.order_txt or []:
        with open(path, "r", encoding="utf-8", errors="replace") as fh:
            order_lines.append([ln.strip() for ln in fh if ln.strip()])
    order_stems = [{_order_entry_stem(ln) for ln in lines if _order_entry_stem(ln)}
                   for lines in order_lines]
    coqproject_stems = []
    for path in args.coqproject or []:
        coqproject_stems.append(_coqproject_entry_stems(path, hard_reds))
    if len(order_lines) >= 2 and order_lines[0] != order_lines[1]:
        hard_reds.append({"code": "REGISTRY-LIVE-VO-MISMATCH"})
    if len(args.coqproject or []) >= 2:
        with open(args.coqproject[0], "r", encoding="utf-8",
                  errors="replace") as fh:
            body0 = fh.read()
        with open(args.coqproject[1], "r", encoding="utf-8",
                  errors="replace") as fh:
            body1 = fh.read()
        if body0 != body1:
            hard_reds.append({"code": "TWO-COQPROJECT-DIVERGENCE"})
    status = args.orig_status or "active"
    orig_base = os.path.splitext(os.path.basename(args.orig))[0]
    if status == "retired":
        if any(orig_base in stems for stems in order_stems):
            hard_reds.append({"code": "RETIREMENT-REGISTRY-RESIDUE",
                              "registry": "order.txt"})
        for path, stems in zip(args.coqproject or [], coqproject_stems):
            if orig_base in stems:
                hard_reds.append({"code": "RETIREMENT-REGISTRY-RESIDUE",
                                  "registry": path})
    # True-migration semantics (discussion-draft 4.1, split_release_gate.v
    # StFrozen): frozen-pending-retire only counts as migrated when the
    # orig stem is already out of BOTH order.txt books and BOTH inner
    # _CoqProject books while every new leaf is registered in all of
    # them.  Fewer than two books of either kind cannot verify the dual
    # exit and is the fail-closed REGISTRY-DUAL-BOOK-INCOMPLETE red; an
    # orig stem still registered beside the leaves is the transitional
    # DUAL-REGISTRATION-PRESENT red.
    reg_dual_books = len(order_lines) >= 2 and len(args.coqproject or []) >= 2
    reg_new_names = set(family_names)
    reg_orig_out = not any(orig_base in stems for stems in order_stems) \
        and not any(orig_base in stems for stems in coqproject_stems)
    reg_new_in = all(reg_new_names <= stems for stems in order_stems) \
        and all(reg_new_names <= set(stems) for stems in coqproject_stems)
    if status == "frozen-pending-retire":
        if not reg_dual_books:
            hard_reds.append({"code": "REGISTRY-DUAL-BOOK-INCOMPLETE",
                              "order_files": len(order_lines),
                              "coqproject_files": len(args.coqproject or [])})
        for stems in order_stems:
            if not reg_new_names <= stems:
                hard_reds.append({"code": "REGISTRY-MISSING-NEW-LEAVES",
                                  "registry": "order.txt",
                                  "missing": sorted(reg_new_names - stems)})
        for path, stems in zip(args.coqproject or [], coqproject_stems):
            if not reg_new_names <= set(stems):
                hard_reds.append({"code": "REGISTRY-MISSING-NEW-LEAVES",
                                  "registry": path,
                                  "missing": sorted(reg_new_names - set(stems))})
        if not reg_orig_out:
            if any(orig_base in stems for stems in order_stems):
                hard_reds.append({"code": "DUAL-REGISTRATION-PRESENT",
                                  "registry": "order.txt"})
            for path, stems in zip(args.coqproject or [], coqproject_stems):
                if orig_base in stems:
                    hard_reds.append({"code": "DUAL-REGISTRATION-PRESENT",
                                      "registry": path})

    # Judgment 6 (canon 4.7 item 6 + split_release_gate.v inflow_conditions):
    # the inflow conjunction rides a fixed key set where every key is
    # always present and strictly boolean; a missing receipts or census
    # file is an explicit False, never a silently dropped conjunct.
    # gate_receipts_green is disk-verified (re-read .vo magic, recomputed
    # dual SHA, measured mtime) and consumers_census_valid pins each
    # module to a real .v inside the leaf family, so
    # receipts_disk_verified and consumer_deps_on_leaves_only mirror the
    # model 3 conjuncts of the same names.
    inflow = None
    inflow_requested = bool(getattr(args, "require_set_inflow", False))
    if args.boundary == "main":
        receipts_disk = _receipts_green(args.gate_receipts, notes)
        consumers_ok = _consumers_valid(args.consumers_json, notes,
                                        set(family_names), orig_base,
                                        hard_reds)
        registry_reds = any(h.get("code") in REGISTRY_RED_CODES
                            for h in hard_reds)
        migration_ok = (status == "frozen-pending-retire"
                        and reg_dual_books and reg_orig_out and reg_new_in
                        and not registry_reds)
        conditions = {
            "split_audit_clean": not hard_reds,
            "gate_receipts_file_present": bool(
                args.gate_receipts and os.path.isfile(args.gate_receipts)),
            "gate_receipts_green": bool(receipts_disk),
            "consumers_census_file_present": bool(
                args.consumers_json and os.path.isfile(args.consumers_json)),
            "consumers_census_valid": bool(consumers_ok),
            "registry_migrated": bool(migration_ok),
            "receipts_disk_verified": bool(receipts_disk),
            "consumer_deps_on_leaves_only": bool(consumers_ok),
        }
        ready = all(conditions.values())
        inflow = {"computed": True, "conditions": conditions,
                  "ready_for_set_inflow": ready}
        notes.append("inflow conjunction evaluated per canon 4.7 item 6 "
                     "with disk-verified receipts and pinned consumers")
    else:
        ready = False
        inflow = {"computed": False, "conditions": None,
                  "ready_for_set_inflow": None}
        notes.append("boundary=set: main-side state not required; "
                     "born-clean gate remains the wave's own verdict path")
    # release_verdict mirrors split_release_gate.v release_verdict /
    # rel_exit_code: RelRed when the audit itself carries hard reds or
    # when an explicitly requested inflow is not ready;
    # RelAuditPassOnly (audit clean, inflow not requested or not
    # computed) keeps exit 0 while ready_for_set_inflow stays False and
    # is never disguisable as an inflow authorization.
    if hard_reds:
        release_verdict = "RelRed"
    elif ready:
        release_verdict = "RelSetInflowAuthorized"
    elif inflow_requested:
        release_verdict = "RelRed"
    else:
        release_verdict = "RelAuditPassOnly"
    rel_exit_code = 1 if release_verdict == "RelRed" else 0

    payload = {"schema": "split-audit-verdict/1", "boundary": args.boundary,
               "mode": verbatim_mode,
               "leaf_classes": classes,
               "canonical": {"total": len(canonical), "missing": missing,
                             "deferred": deferred},
               "verbatim_mset_equal": verbatim_equal,
               "context_mset_equal": context_equal,
               "layers": layers,
               "registry": {"orig_status": status,
                            "order_files": len(order_lines),
                            "coqproject_files": len(args.coqproject or []),
                            "dual_books_present": bool(reg_dual_books),
                            "orig_out_of_books": bool(reg_orig_out),
                            "new_leaves_in_books": bool(reg_new_in)},
               "ready_for_set_inflow": inflow,
               "inflow_requested": inflow_requested,
               "release_verdict": release_verdict,
               "rel_exit_code": rel_exit_code,
               "hard_reds": hard_reds, "advisories": advisories,
               "notes": notes}
    payload.update(payload_extra)
    return payload, None


# --------------------------------------------------------------- skill-gate
def skill_gate(skill_name, skills_root, repo_root):
    path = os.path.join(skills_root, skill_name, "SKILL.md")
    if not os.path.isfile(path):
        return {"schema": "machine-gate/1", "skill": skill_name,
                "verdict": "RED", "code": "E-SKILL-FILE-MISSING",
                "skill_md5": None}
    with open(path, "rb") as fh:
        skill_md5 = hashlib.md5(fh.read()).hexdigest()
    model_md5 = {}
    for key, rel in SKILL_MODEL_FILES:
        model_path = os.path.join(repo_root, rel)
        if os.path.isfile(model_path):
            with open(model_path, "rb") as fh:
                model_md5[key] = hashlib.md5(fh.read()).hexdigest()
        else:
            model_md5[key] = None
    return {"schema": "machine-gate/1", "skill": skill_name,
            "skill_md5": skill_md5,
            "gate_schema": "machine-gate/1",
            "model_md5": model_md5,
            "boundary_required": True,
            "hard_rules": SKILL_HARD_RULES.get(skill_name, []),
            "gate_tool": {"name": "heavy_piece_audit", "action": "skill-gate"}}


# ----------------------------------------------------------------- selftest
def _selftest():
    vectors = []

    def grade_of(body, defs=()):
        masked, _sp = proof_parse.strip_comments_strings(body)
        kinds = proof_parse.tactic_kinds(masked)
        return proof_parse.grade_cmt(kinds, list(defs), masked)

    d2_vectors = [
        ("", "U"), ("exists 18; lia.", "M"), ("exact I.", "C"),
        ("apply Nat.mul_1_r.", "U"), ("intros H. apply H.", "U"),
        ("trivial.", "U"), ("auto.", "U"), ("split; reflexivity.", "U"),
        ("reflexivity.", "C"), ("vm_compute. reflexivity.", "C"),
        ("induction n; simpl; [reflexivity | rewrite IH; reflexivity].", "T"),
        ("destruct b; reflexivity.", "T"),
        ("assert (H : False). contradiction. Qed.", "T"),
    ]
    for body, want in d2_vectors:
        suffix = "" if "Qed." in body else " Qed."
        got = grade_of("Proof. " + body + suffix)
        vectors.append({"id": "d2:%s" % (body[:24] or "empty"),
                        "ok": got == want, "want": want, "got": got})
    got = grade_of("Proof. apply Nat.mul_1_r. Qed.")
    vectors.append({"id": "d2:apply-lemma", "ok": got == "U",
                    "want": "U", "got": got})

    # Grade-face features (package W1-A2): the C/M/T grade rides the
    # native extracted judge in required mode; G1 is a whole-file masked
    # sweep; G2 reads the full statement head with word-boundary
    # comparators; G5 mirrors g5_v2_hard_red; G7 is delivery_annotation_ok
    # (an @eq_refl C row may carry GRADE: C); the KPI carries
    # unclassified_rows and a two-decimal t_ratio; --require-pa fails
    # closed without PA evidence.  When the native judge cannot be
    # resolved in this environment the native-dependent vectors are
    # recorded as SKIP with a reason - never as passes.
    native = _native_gate()
    have_native = native["exe"] is not None

    def face_add(vid, ok, detail=""):
        if not have_native:
            vectors.append({"id": vid, "status": "SKIP",
                            "detail": "native judge unavailable in this "
                                      "environment; vector not run"})
        else:
            vectors.append({"id": vid, "ok": bool(ok), "detail": detail})

    def face_codes(text, boundary="set", strict_g5=False,
                   extract_products=None, require_pa=False,
                   pa_receipts=None, file_label=None, coqc=None):
        rep = grade_face(text, boundary, strict_g5,
                         extract_products=extract_products,
                         require_pa=require_pa, pa_receipts=pa_receipts,
                         file_label=file_label, coqc=coqc)
        return rep, [h["code"] for h in rep["kpi"]["hard_reds"]]

    comment_poison = (
        "Definition helper2 (n : nat) : nat := n.\n"
        "Theorem t_ok : helper2 1 = 1.\n"
        "Proof. reflexivity.  (* we never use Admitted or Axiom here *) "
        "Qed.  (* GRADE: C *)\n")
    _rep, codes = face_codes(comment_poison)
    face_add("g1:comment-immune", "G1-POISON" not in codes, str(codes))
    body_poison = (
        "Theorem t_bad : True.\n"
        "Proof. intros p. exact (Parameter p). Qed.  (* GRADE: C *)\n")
    rep, codes = face_codes(body_poison)
    face_add("g1:masked-word-boundary-red",
             "G1-POISON" in codes
             and rep["theorems"][0]["gates"]["G1_zero_poison"] == "RED",
             str(codes))
    sub_word = (
        "Theorem t_sub : True.\n"
        "Proof. exact (Axiomatic_free). Qed.  (* GRADE: C *)\n")
    _rep, codes = face_codes(sub_word)
    face_add("g1:no-substring-hit", "G1-POISON" not in codes, str(codes))
    file_axiom = (
        "Axiom top_ax : True.\n"
        "Theorem t_ok1 : True.\n"
        "Proof. reflexivity. Qed.  (* GRADE: C *)\n")
    rep, codes = face_codes(file_axiom)
    face_add("g1:file-level-decl-red",
             "G1-POISON" in codes
             and any(h["theorem"] == "*file*"
                     for h in rep["kpi"]["hard_reds"]
                     if h["code"] == "G1-POISON")
             and not any(h["theorem"] == "t_ok1"
                         for h in rep["kpi"]["hard_reds"]
                         if h["code"] == "G1-POISON"),
             str(codes))
    main_exempt = file_axiom.replace("Axiom", "Parameter")
    _rep, codes_main = face_codes(main_exempt, boundary="main")
    face_add("g1:main-exempt-parameter-clean",
             "G1-POISON" not in codes_main, str(codes_main))
    body_admit = (
        "Theorem t_admit : True.\n"
        "Proof. exact I. admit. Qed.  (* GRADE: C *)\n")
    rep, codes = face_codes(body_admit)
    face_add("g1:file-level-admit-red",
             "G1-POISON" in codes
             and any(h["theorem"] == "t_admit"
                     for h in rep["kpi"]["hard_reds"]
                     if h["code"] == "G1-POISON"),
             str(codes))
    long_stmt = ("Theorem t_long : " + " ".join(["True ->"] * 120)
                 + " QleS 0 1.\nProof. reflexivity. Qed.  (* GRADE: C *)\n")
    _rep, codes = face_codes(long_stmt)
    face_add("g2:full-statement-no-800-cut",
             "FACE_NOT_SET" not in codes, str(codes))
    fake_word = ("Definition QleS_fake_word := 1.\n"
                 "Theorem t_fake_w : QleS_fake_word = 1.\n"
                 "Proof. reflexivity. Qed.  (* GRADE: C *)\n")
    _rep, codes = face_codes(fake_word)
    face_add("g2:fake-comparator-word-red",
             "FACE_NOT_SET" in codes, str(codes))
    fake_t = (
        "Theorem t_fake : False.\n"
        "Proof. assert (H : False). contradiction. Qed.  (* GRADE: T *)\n")
    rep, codes = face_codes(fake_t)
    face_add("g5:fake-t-no-local-defs-note-not-hard-red",
             "TOY_T_MASQUERADE" not in codes
             and rep["theorems"][0]["gates"]["G5_def_consumption"] == "NOTE"
             and any(w["code"] == "certificate-only/no-def-consumption"
                     for w in rep["kpi"]["warnings"])
             and rep["kpi"]["grade_T"] == 1,
             str(codes))
    defmod_fake = (
        "Definition f0 (n : nat) : nat := n.\n"
        "Theorem t_fake0 : f0 1 = 2.\n"
        "Proof. assert (H : False). contradiction. Qed.  (* GRADE: T *)\n")
    rep, codes = face_codes(defmod_fake)
    face_add("g5:def-module-fake-t-hard-red",
             "TOY_T_MASQUERADE" in codes
             and rep["kpi"]["grade_T"] == 1,
             str(codes))
    struct_t = (
        "Definition helper3 (n : nat) : nat := n + 1.\n"
        "Theorem t_struct : forall n, helper3 n = n + 1.\n"
        "Proof. intros n. unfold helper3. induction n. simpl. rewrite IHn. "
        "reflexivity. Qed.  (* GRADE: T *)\n")
    rep, codes = face_codes(struct_t)
    face_add("g5:engaged-t-no-false-kill",
             "TOY_T_MASQUERADE" not in codes
             and rep["theorems"][0]["g5_consumed"] == ["helper3"],
             str(codes))
    ind_note = ("Definition f1 (n : nat) : nat := n.\n"
                "Theorem t_ind1 : forall n, n = n.\n"
                "Proof. induction n. reflexivity. Qed.  (* GRADE: T *)\n")
    rep, codes = face_codes(ind_note)
    face_add("g5:stmt-unmentioned-zero-consumption-note-only",
             "TOY_T_MASQUERADE" not in codes
             and rep["theorems"][0]["gates"]["G5_def_consumption"] == "NOTE",
             str(codes))
    hyp_t = (
        "Theorem t_hyp : 1 = 1.\n"
        "Proof. rewrite Ha, Hb, Hc. reflexivity. Qed.  (* GRADE: T *)\n")
    rep, codes = face_codes(hyp_t)
    face_add("g5:hypothesis-rewrite-not-t-masquerade",
             rep["kpi"]["grade_T"] == 0
             and rep["kpi"]["grade_U"] == 1,
             str({"T": rep["kpi"]["grade_T"], "U": rep["kpi"]["grade_U"]}))
    mismatch = ("Theorem t_g7 : 1 = 1.\n"
                "Proof. reflexivity. Qed.  (* GRADE: M *)\n")
    rep, codes = face_codes(mismatch)
    face_add("g7:mismatch-merged-code",
             "G7-GRADE-MISMATCH" in codes
             and "G7-U-CANNOT-BE-T" not in codes,
             str(codes))
    u_ann = ("Theorem t_u : True.\n"
             "Proof. auto. Qed.  (* GRADE: T *)\n")
    rep, codes = face_codes(u_ann)
    face_add("g7:u-row-any-annotation-red",
             "G7-GRADE-MISMATCH" in codes
             and rep["kpi"]["grade_U"] == 1,
             str(codes))
    eq_refl_at = ("Theorem t_at_refl : 3 = 3.\n"
                  "Proof. exact (@eq_refl nat 3). Qed.  (* GRADE: C *)\n")
    rep, codes = face_codes(eq_refl_at)
    face_add("g7:eq-refl-at-form-c-annotation-delivers",
             rep["kpi"]["grade_C"] == 1
             and "G7-GRADE-MISMATCH" not in codes
             and "G7-GRADE-MISSING" not in codes,
             str(codes))
    trio = ("Theorem t_a : 1 = 1. Proof. reflexivity. Qed. (* GRADE: C *)\n"
            "Theorem t_b : forall n, n = n. Proof. induction n. reflexivity. "
            "Qed. (* GRADE: T *)\n"
            "Theorem t_c : forall b, b = b -> b = b. Proof. intros. "
            "destruct H. reflexivity. Qed. (* GRADE: T *)\n")
    rep, _codes = face_codes(trio)
    face_add("kpi:two-decimal-t-ratio-and-num-den",
             rep["kpi"]["t_ratio"] == "66.67%"
             and rep["kpi"]["t_ratio_pct"] == 66.67
             and rep["kpi"]["t_ratio_num"] == 2
             and rep["kpi"]["t_ratio_den"] == 3
             and rep["kpi"]["unclassified"] == 0
             and rep["kpi"]["unclassified_rows"] == [],
             str(rep["kpi"]["t_ratio"]))
    face_add("kpi:unclassified-rows-shaped",
             len(rep["kpi"]["unclassified_rows"]) == 0
             or all(set(r) == {"name", "file", "line", "body_head"}
                    for r in rep["kpi"]["unclassified_rows"]),
             "rows carry name/file/line/body_head")
    rep, codes = face_codes(u_ann)
    face_add("kpi:unclassified-row-fields",
             len(rep["kpi"]["unclassified_rows"]) == 1
             and rep["kpi"]["unclassified_rows"][0]["name"] == "t_u"
             and rep["kpi"]["unclassified_rows"][0]["file"] is None
             and rep["kpi"]["unclassified_rows"][0]["line"] == 1
             and "auto" in rep["kpi"]["unclassified_rows"][0]["body_head"],
             str(rep["kpi"]["unclassified_rows"]))
    vacuous = {"checked": True, "ml_path": "t.ml", "ml_bytes": 120,
               "witness_symbols_present": False,
               "obj_magic_ml": 0, "obj_magic_mli": 0}
    vectors.append({"id": "value_gate:vacuous-red",
                    "ok": value_gate(vacuous) is not None
                    and value_gate(vacuous)["code"] == "ML_VACUOUS"})
    healthy = {"checked": True, "ml_path": "t.ml", "ml_bytes": 1500,
               "witness_symbols_present": True,
               "obj_magic_ml": 0, "obj_magic_mli": 0}
    vectors.append({"id": "value_gate:healthy-null",
                    "ok": value_gate(healthy) is None})
    unchecked = {"checked": False, "ml_path": None, "ml_bytes": None,
                 "witness_symbols_present": None,
                 "obj_magic_ml": None, "obj_magic_mli": None}
    vectors.append({"id": "value_gate:unchecked-honest-null",
                    "ok": value_gate(unchecked) is None})
    rep, codes = face_codes(struct_t, extract_products=vacuous)
    face_add("value_gate:wired-into-grade-face",
             "ML_VACUOUS" in codes, str(codes))
    toy_rep = toy_face(
        "Theorem t_toy : 1 = 1.\nProof. reflexivity. Qed.  (* GRADE: C *)\n"
        "Theorem t_nt : forall n, f n = n.\n"
        "Proof. intros. unfold f. lia. Qed.  (* GRADE: M *)\n", "set")
    if have_native:
        toy_by_name = {r["name"]: r["toy_class"] for r in toy_rep["theorems"]}
        vectors.append({"id": "toy_class:step-count-taxonomy",
                        "ok": toy_by_name.get("t_toy") == "TOY_STRONG"
                        and toy_by_name.get("t_nt") == "NONTRIVIAL",
                        "got": toy_by_name})
    else:
        vectors.append({"id": "toy_class:step-count-taxonomy",
                        "status": "SKIP",
                        "detail": "native judge unavailable; not run"})
    rep, codes = face_codes(struct_t, strict_g5=True)
    face_add("g5:strict-engaged-still-green",
             not any(h["code"] == "G5-STRICT-ZERO" for h in rep["kpi"]["hard_reds"]),
             str(codes))
    # Cross-module consumption is reported apart from local consumption
    # (discussion-draft 5.3) and never feeds the local boolean.
    with tempfile_pkg() as tmp:
        dep_v = os.path.join(tmp, "dep.v")
        with open(dep_v, "w", encoding="utf-8", newline="\n") as fh:
            fh.write("Definition cd0 (n : nat) : nat := n.\n")
        main_v = os.path.join(tmp, "mainf.v")
        with open(main_v, "w", encoding="utf-8", newline="\n") as fh:
            fh.write("Require Import dep.\n"
                     "Theorem t_x : 1 = 1.\n"
                     "Proof. rewrite cd0. reflexivity. Qed.  "
                     "(* GRADE: C *)\n")
        rep, _codes = face_codes(open(main_v, encoding="utf-8").read(),
                                 file_label=main_v)
        face_add("g5:cross-module-consumption-reported-apart",
                 rep["theorems"][0]["cross_module_def_consumption"] == ["cd0"]
                 and rep["theorems"][0]["g5_consumed"] == []
                 and rep["kpi"]["grade_U"] == 1,
                 str(rep["theorems"][0].get("cross_module_def_consumption")))
    # --require-pa fails closed and reads receipts; the live leg needs the
    # pinned coqc and a compiled module.
    with tempfile_pkg() as tmp:
        pa_target = os.path.join(tmp, "pa_target.v")
        pa_text = ("Theorem p_a : Z.leb 1 1 = true. Proof. reflexivity. "
                   "Qed. (* GRADE: C *)\n"
                   "Theorem p_b : Z.leb 2 2 = true. Proof. reflexivity. "
                   "Qed. (* GRADE: C *)\n")
        with open(pa_target, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(pa_text)
        _rep, codes = face_codes(pa_text, require_pa=True)
        face_add("pa:no-evidence-fail-closed",
                 "E-PA-UNAVAILABLE" in codes, str(codes))
        good = os.path.join(tmp, "pa_good.json")
        with open(good, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(json.dumps(
                {"schema": "pa-receipts/1", "theorems": [
                    {"name": "p_a", "pa_output": PA_CLOSED_SENTENCE},
                    {"name": "p_b", "pa_output": PA_CLOSED_SENTENCE}]}))
        rep, codes = face_codes(pa_text, require_pa=True,
                                pa_receipts=good, file_label=pa_target)
        face_add("pa:green-receipts",
                 not codes and rep["kpi"]["pa"]["green"] is True
                 and rep["kpi"]["pa"]["closed"] == 2,
                 str(codes))
        unclosed = os.path.join(tmp, "pa_unclosed.json")
        with open(unclosed, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(json.dumps(
                {"schema": "pa-receipts/1", "theorems": [
                    {"name": "p_a", "pa_output": PA_CLOSED_SENTENCE},
                    {"name": "p_b", "pa_output": "Axioms:\ntop_ax : True"}]}))
        _rep, codes = face_codes(pa_text, require_pa=True,
                                 pa_receipts=unclosed, file_label=pa_target)
        face_add("pa:unclosed-receipt-red",
                 "PA-NOT-CLOSED" in codes, str(codes))
        partial = os.path.join(tmp, "pa_partial.json")
        with open(partial, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(json.dumps(
                {"schema": "pa-receipts/1", "theorems": [
                    {"name": "p_a", "pa_output": PA_CLOSED_SENTENCE}]}))
        _rep, codes = face_codes(pa_text, require_pa=True,
                                 pa_receipts=partial, file_label=pa_target)
        face_add("pa:missing-row-red",
                 "PA-ROW-MISSING" in codes, str(codes))
        coqc = observe.DEFAULT_COQC
        if coqc and os.path.isfile(coqc):
            live_v = os.path.join(tmp, "pa_live.v")
            with open(live_v, "w", encoding="utf-8", newline="\n") as fh:
                fh.write("From Stdlib Require Import ZArith.\n"
                         "Theorem p_live : Z.leb 1 1 = true. Proof. "
                         "reflexivity. Qed. (* GRADE: C *)\n")
            comp = observe.compile_leg(live_v, tmp, coqc, 300)
            if comp["rc"] == 0 and os.path.isfile(
                    os.path.splitext(live_v)[0] + ".vo"):
                rep, codes = face_codes(
                    open(live_v, encoding="utf-8").read(), require_pa=True,
                    file_label=live_v, coqc=coqc)
                face_add("pa:live-probe-green",
                         not codes and rep["kpi"]["pa"]["via"] == "live"
                         and rep["kpi"]["pa"]["green"] is True,
                         str(codes))
            else:
                vectors.append({"id": "pa:live-probe-green",
                                "status": "SKIP",
                                "detail": "fixture compile rc=%s; live PA "
                                          "leg not run" % comp["rc"]})
        else:
            vectors.append({"id": "pa:live-probe-green", "status": "SKIP",
                            "detail": "coqc unavailable; live PA leg not run"})
    # Mode=required fail-closed probe: an unresolvable judge grades
    # nothing and answers the typed red (monkeypatched builder pin and
    # closure digest keep the probe from kicking off a real build).
    mod = sys.modules[__name__]
    saved_builder = mod.GATES_V3_BUILDER
    saved_digest = mod._model_closure_digest
    saved_env = os.environ.get(NATIVE_GATE_ENV)
    try:
        mod.GATES_V3_BUILDER = os.path.join(tempfile.gettempdir(),
                                            "absent-builder-zz.py")
        mod._model_closure_digest = lambda models_dir=None: "0" * 64
        os.environ[NATIVE_GATE_ENV] = ""
        absent = os.path.join(tempfile.gettempdir(), "absent-gate-zz.exe")
        broken = _native_gate(explicit=absent)
        fc = grade_face("Theorem t : 1 = 1. Proof. reflexivity. Qed. "
                        "(* GRADE: C *)", "set", native_gate=absent)
        face_add("native:fail-closed-typed-red",
                 broken["exe"] is None
                 and fc.get("code") == E_NATIVE_UNAVAILABLE
                 and fc["kpi"]["hard_reds"][0]["code"]
                 == E_NATIVE_UNAVAILABLE
                 and fc["kpi"]["grade_T"] == 0
                 and fc["theorems"] == [],
                 str(fc.get("code")))
    finally:
        mod.GATES_V3_BUILDER = saved_builder
        mod._model_closure_digest = saved_digest
        if saved_env is None:
            os.environ.pop(NATIVE_GATE_ENV, None)
        else:
            os.environ[NATIVE_GATE_ENV] = saved_env

    with tempfile_pkg() as tmp:
        orig = os.path.join(tmp, "orig.v")
        with open(orig, "w", encoding="utf-8", newline="\n") as fh:
            fh.write("From Stdlib Require Import List.\n"
                     "Definition f (n : nat) : nat := n.\n"
                     "Theorem t_f : f 1 = 1. Proof. reflexivity. Qed.\n")
        with open(orig, "r", encoding="utf-8") as fh:
            orig_body = fh.read()
        full = os.path.join(tmp, "full.v")
        with open(full, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(orig_body)
        thin = os.path.join(tmp, "thin.v")
        with open(thin, "w", encoding="utf-8", newline="\n") as fh:
            fh.write("From Stdlib Require Import List.\n")
        chain = os.path.join(tmp, "chain.v")
        with open(chain, "w", encoding="utf-8", newline="\n") as fh:
            fh.write("Require Export full.\n")
        copy = os.path.join(tmp, "copy.v")
        with open(copy, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(orig_body + orig_body)
        args = _argpack(orig=orig, leaves=[thin], boundary="set")
        payload, err = split_audit(args)
        vectors.append({"id": "split:thin-shell-red",
                        "ok": err is None and payload is not None
                        and any(h["code"] == "THIN-SHELL" for h in payload["hard_reds"])})
        args = _argpack(orig=orig, leaves=[chain, full], boundary="set")
        payload, err = split_audit(args)
        vectors.append({"id": "split:export-chain-legal",
                        "ok": err is None
                        and payload["leaf_classes"].get("chain") == "ExportChainLegal"
                        and payload["leaf_classes"].get("full") == "ContentLeaf"})
        args = _argpack(orig=orig, leaves=[full], boundary="set")
        payload, err = split_audit(args)
        vectors.append({"id": "split:verbatim-green",
                        "ok": err is None and payload["verbatim_mset_equal"] is True
                        and not payload["hard_reds"]})
        args = _argpack(orig=orig, leaves=[copy], boundary="set")
        payload, err = split_audit(args)
        vectors.append({"id": "split:mset-mismatch",
                        "ok": err is None
                        and any(h["code"] == "VERBATIM-MSET-MISMATCH"
                                for h in payload["hard_reds"])})
        args = _argpack(orig=orig, leaves=[copy], boundary="set")
        args.mode = "slim-equiv"
        payload, err = split_audit(args)
        vectors.append({"id": "split:slim-unpinned",
                        "ok": err == "E-SLIM-EQUIV-UNPINNED"})

        # True-migration / disk-verification / context-conservation
        # vectors (work order 4.1 / 4.2 / 4.5, split_release_gate.v).
        esc_orig = os.path.join(tmp, "esc_orig.v")
        with open(esc_orig, "w", encoding="utf-8", newline="\n") as fh:
            fh.write("Section S.\nVariable secret_ctx : nat.\n"
                     "Ltac magic_tac := reflexivity.\n"
                     "Definition a := 1.\n"
                     "Lemma thm_a : a = 1. Proof. magic_tac. Qed.\n"
                     "End S.\n")
        esc_leaf = os.path.join(tmp, "esc_leaf.v")
        with open(esc_leaf, "w", encoding="utf-8", newline="\n") as fh:
            fh.write("Definition a := 1.\n"
                     "Lemma thm_a : a = 1. Proof. magic_tac. Qed.\n")
        payload, err = split_audit(_argpack(orig=esc_orig,
                                            leaves=[esc_leaf],
                                            boundary="set"))
        vectors.append({"id": "split:context-escape-red",
                        "ok": err is None
                        and any(h["code"] == "CONTEXT-ITEM-MISMATCH"
                                for h in (payload or {}).get("hard_reds", []))
                        and (payload or {}).get("context_mset_equal") is False,
                        "got": err or [h["code"] for h in
                                       (payload or {}).get("hard_reds", [])]})
        unwrap_orig = os.path.join(tmp, "unwrap_orig.v")
        with open(unwrap_orig, "w", encoding="utf-8", newline="\n") as fh:
            fh.write("Section S.\nDefinition d1 := 1.\n"
                     "Lemma thm1 : d1 = 1. Proof. reflexivity. Qed.\n"
                     "End S.\n")
        unwrap_leaf = os.path.join(tmp, "unwrap_leaf.v")
        with open(unwrap_leaf, "w", encoding="utf-8", newline="\n") as fh:
            fh.write("Definition d1 := 1.\n"
                     "Lemma thm1 : d1 = 1. Proof. reflexivity. Qed.\n")
        payload, err = split_audit(_argpack(orig=unwrap_orig,
                                            leaves=[unwrap_leaf],
                                            boundary="set"))
        vectors.append({"id": "split:section-unwrap-green",
                        "ok": err is None
                        and not (payload or {}).get("hard_reds")
                        and payload["verbatim_mset_equal"] is True
                        and payload["context_mset_equal"] is True,
                        "got": err or [h["code"] for h in
                                       payload.get("hard_reds", [])]})
        slim_body = ("Definition two : nat := 2.\n"
                     "Theorem t_two : two = 2. Proof. reflexivity. Qed.\n")
        slim_leaf_body = ("Definition two : nat := 2.\n"
                          "Theorem t_two : two = 2. "
                          "Proof. vm_compute. reflexivity. Qed.\n")
        slim_orig = os.path.join(tmp, "slim_orig.v")
        slim_leaf = os.path.join(tmp, "slim_leaf.v")
        for path, body in ((slim_orig, slim_body),
                           (slim_leaf, slim_leaf_body)):
            with open(path, "w", encoding="utf-8", newline="\n") as fh:
                fh.write(body)
        bridge_path = os.path.join(tmp, "bridge_t_two.txt")
        with open(bridge_path, "w", encoding="utf-8", newline="\n") as fh:
            fh.write("certified equivalence bridge for t_two\n")

        def _pin_variant(name, **fields):
            entry = dict({"path": bridge_path}, **fields)
            pin_path = os.path.join(tmp, name)
            with open(pin_path, "w", encoding="utf-8", newline="\n") as fh:
                fh.write(json.dumps({"schema": SLIM_PIN_SCHEMA,
                                     "bridges": [entry]}))
            return pin_path

        bare_pin = _pin_variant("pin_bare.json")
        payload, err = split_audit(_argpack(
            orig=slim_orig, leaves=[slim_leaf], boundary="set",
            mode="slim-equiv", equiv_pins=bare_pin))
        con = (payload or {}).get("slim_equiv_conjuncts", {})
        codes = err and [err] or [h["code"]
                                  for h in (payload or {}).get("hard_reds", [])]
        vectors.append({"id": "split:slim-f1-no-pin-sha-red",
                        "ok": err is None
                        and con.get("pin_sha_expected") is False
                        and "E-SLIM-EQUIV-PIN-SHA-MISSING" in codes
                        and "E-SLIM-BRIDGE-HASH-UNPINNED" in codes,
                        "got": {"codes": codes, "conjuncts": con}})
        full_pin = _pin_variant(
            "pin_full.json", md5=hashlib.md5(
                b"certified equivalence bridge for t_two\n").hexdigest(),
            pa_closed=True, pa_output=PA_CLOSED_SENTENCE)
        with open(full_pin, "rb") as fh:
            full_pin_sha = hashlib.sha256(fh.read()).hexdigest()
        payload, err = split_audit(_argpack(
            orig=slim_orig, leaves=[slim_leaf], boundary="set",
            mode="slim-equiv", equiv_pins=full_pin,
            equiv_pin_sha256=full_pin_sha))
        con = (payload or {}).get("slim_equiv_conjuncts", {})
        vectors.append({"id": "split:slim-f4-legal-green",
                        "ok": err is None
                        and not (payload or {}).get("hard_reds")
                        and con.get("pin_sha_expected") is True
                        and con.get("pin_sha_match") is True
                        and con.get("unhashed_bridges") == 0
                        and con.get("bridge_hash_mismatch") == 0
                        and con.get("bridge_count", 0) > 0
                        and con.get("stmt_heads_eq") is True
                        and con.get("bridges_pa_closed") is True
                        and con.get("mode_forwarded") is True,
                        "got": {"codes": err or [h["code"] for h in
                                                 (payload or {})
                                                 .get("hard_reds", [])],
                                "conjuncts": con}})
        mig_orig = os.path.join(tmp, "mig_orig.v")
        mig_leaf = os.path.join(tmp, "mig_leaf.v")
        for path in (mig_orig, mig_leaf):
            with open(path, "w", encoding="utf-8", newline="\n") as fh:
                fh.write("Definition a := 1.\n")
        reg_stem = "mig_leaf"
        stale_books = [os.path.join(tmp, "stale%d.txt" % i)
                       for i in (1, 2)]
        for path in stale_books:
            with open(path, "w", encoding="utf-8", newline="\n") as fh:
                fh.write("mig_orig.v\n%s.v\n" % reg_stem)
        payload, err = split_audit(_argpack(
            orig=mig_orig, leaves=[mig_leaf], boundary="main",
            orig_status="frozen-pending-retire", order_txt=stale_books))
        codes = err and [err] or [h["code"]
                                  for h in (payload or {}).get("hard_reds", [])]
        vectors.append({"id": "split:dual-registration-red",
                        "ok": err is None
                        and "DUAL-REGISTRATION-PRESENT" in codes
                        and (payload["ready_for_set_inflow"]["conditions"]
                             .get("registry_migrated")) is False,
                        "got": {"codes": codes,
                                "conditions": (payload or {})
                                .get("ready_for_set_inflow", {})
                                .get("conditions")}})
        clean_books = [os.path.join(tmp, "clean%d.txt" % i)
                       for i in (1, 2)]
        clean_projs = [os.path.join(tmp, "clean%d.proj" % i)
                       for i in (1, 2)]
        for path in clean_books + clean_projs:
            with open(path, "w", encoding="utf-8", newline="\n") as fh:
                fh.write("%s.v\n" % reg_stem)
        payload, err = split_audit(_argpack(
            orig=mig_orig, leaves=[mig_leaf], boundary="main",
            orig_status="frozen-pending-retire",
            order_txt=clean_books, coqproject=clean_projs))
        conditions = ((payload or {}).get("ready_for_set_inflow", {})
                      .get("conditions") or {})
        vectors.append({"id": "split:dual-migrated-pass-only",
                        "ok": err is None
                        and not (payload or {}).get("hard_reds")
                        and conditions.get("registry_migrated") is True
                        and conditions.get("gate_receipts_green") is False
                        and (payload or {}).get("ready_for_set_inflow", {})
                        .get("ready_for_set_inflow") is False
                        and (payload or {}).get("release_verdict")
                        == "RelAuditPassOnly",
                        "got": {"codes": err or [h["code"] for h in
                                                 (payload or {})
                                                 .get("hard_reds", [])],
                                "conditions": conditions,
                                "release": (payload or {})
                                .get("release_verdict")}})
        forged_receipts = os.path.join(tmp, "forged_receipts.json")
        with open(forged_receipts, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(json.dumps({"leaves": [
                {"rc": 0, "pa_closed": True, "vo_magic": observe.MAGIC,
                 "mtime_vo_gt_v": True}]}))
        forged_census = os.path.join(tmp, "forged_census.json")
        with open(forged_census, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(json.dumps({"consumers": [
                {"module": "ghost_module_xyz",
                 "minimal_deps": ["mig_orig"]}]}))
        payload, err = split_audit(_argpack(
            orig=mig_orig, leaves=[mig_leaf], boundary="main",
            orig_status="frozen-pending-retire",
            order_txt=clean_books, coqproject=clean_projs,
            gate_receipts=forged_receipts, consumers_json=forged_census))
        conditions = ((payload or {}).get("ready_for_set_inflow", {})
                      .get("conditions") or {})
        codes = err and [err] or [h["code"]
                                  for h in (payload or {}).get("hard_reds", [])]
        vectors.append({"id": "split:forged-inflow-collapses",
                        "ok": err is None
                        and (payload or {}).get("ready_for_set_inflow", {})
                        .get("ready_for_set_inflow") is False
                        and conditions.get("gate_receipts_green") is False
                        and conditions.get("consumers_census_valid") is False
                        and (payload or {}).get("release_verdict") == "RelRed"
                        and "CONSUMER-STILL-DEPENDS-ON-ORIG" in codes,
                        "got": {"codes": codes, "conditions": conditions,
                                "release": (payload or {})
                                .get("release_verdict")}})
        real_vo = os.path.join(tmp, "mig_leaf.vo")
        with open(real_vo, "wb") as fh:
            fh.write(bytes.fromhex(observe.MAGIC) + b"selftest-vo")
        real_receipts = os.path.join(tmp, "real_receipts.json")

        def _sha(path):
            with open(path, "rb") as fh:
                return hashlib.sha256(fh.read()).hexdigest()

        with open(real_receipts, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(json.dumps({"leaves": [
                {"rc": 0, "vo_path": real_vo, "src_path": mig_leaf,
                 "vo_sha256": _sha(real_vo), "src_sha256": _sha(mig_leaf),
                 "pa_closed": True,
                 "pa_output": PA_CLOSED_SENTENCE}]}))
        notes_probe = []
        vectors.append({"id": "split:real-vo-receipts-green",
                        "ok": _receipts_green(real_receipts, notes_probe)
                        is True,
                        "got": notes_probe})
        payload, err = split_audit(_argpack(
            orig=mig_orig, leaves=[mig_leaf], boundary="main",
            orig_status="frozen-pending-retire",
            order_txt=clean_books, coqproject=clean_projs,
            gate_receipts=real_receipts, consumers_json=forged_census,
            require_set_inflow=True))
        vectors.append({"id": "split:required-inflow-red-when-census-bad",
                        "ok": err is None
                        and (payload or {}).get("ready_for_set_inflow", {})
                        .get("ready_for_set_inflow") is False
                        and (payload or {}).get("inflow_requested") is True
                        and (payload or {}).get("release_verdict") == "RelRed"
                        and (payload or {}).get("rel_exit_code") == 1,
                        "got": {"release": (payload or {})
                                .get("release_verdict"),
                                "exit": (payload or {})
                                .get("rel_exit_code")}})

    obs = {"schema": "heavy-observation/1", "boundary": "set", "files": [
        {"path": "a.v", "bytes": 900, "tokens": {"forbidden_hits": [], "has_vm_cast_no_check": False, "imports_reals_or_classic": False},
         "driver": {"proof_const_in_list": ["t_a"]}, "audit_prints": {"present": False},
         "compile": {"ran": True, "rc": 124, "stderr_bytes": 0}, "proofs": [],
         "require_edges": {"internal_deps": [], "external_deps": []}},
    ]}
    preview = route_preview(obs, "set")
    extract_row = route_ticket.DECISION_GATE_CLASSES["ExtractFilterA"]
    vectors.append({"id": "route:extract-filter-a",
                    "ok": preview["decision"] == "ExtractFilterA"
                    and preview["branch"] == extract_row["branch"]
                    and preview["allowed_gate_classes"] == list(extract_row["allowed"])
                    and preview["verdict"] == "PASS",
                    "got": preview["decision"]})
    obs["files"][0]["driver"]["proof_const_in_list"] = []
    obs["files"][0]["audit_prints"]["present"] = True
    preview = route_preview(obs, "set")
    vectors.append({"id": "route:print-block-prune",
                    "ok": preview["decision"] == "PrintBlockPrune"
                    and "leafify-split" in preview["forbidden_gate_classes"]})
    obs["files"][0]["audit_prints"]["present"] = False
    obs["files"][0]["compile"] = {"ran": True, "rc": 124, "stderr_bytes": 0}
    preview = route_preview(obs, "set")
    vectors.append({"id": "route:dualface-local-boom-tag",
                    "ok": preview["decision"] == "DualFaceLocal"
                    and "build_reduction_boom" in preview["evidence"]
                    and preview["branch"] == "B5"
                    and preview["size_screen_hint"] is True
                    and "leafify-split" in preview["forbidden_gate_classes"]})
    obs["files"][0]["compile"] = {"ran": False, "rc": None, "stderr_bytes": None}
    obs["files"][0] = dict(obs["files"][0], proofs=[{"tactic_seq": ["reflexivity"]}],
                           require_edges={"internal_deps": [], "external_deps": []})
    preview = route_preview(obs, "set")
    vectors.append({"id": "route:no-cutpoint",
                    "ok": preview["decision"] == "NoCutpointNoSplit"})
    obs["files"][0]["proofs"] = [{"tactic_seq": ["induction", "rewrite"]}]
    preview = route_preview(obs, "set")
    vectors.append({"id": "route:insufficient-red",
                    "ok": preview["decision"] == "InsufficientEvidence"
                    and preview["verdict"] == "RED"
                    and preview["code"] == "E-ROUTE-INSUFFICIENT-EVIDENCE"
                    and len(preview["missing_evidence"]) == 3})
    obs["files"][0]["proofs"] = []
    obs["files"][0]["tokens"]["forbidden_hits"] = ["Parameter"]
    set_payload = route_preview(obs, "set")
    main_payload = route_preview(obs, "main")
    vectors.append({"id": "route:boundary-main-exempt-differs",
                    "ok": set_payload["decision"] == "RefuseN0"
                    and main_payload["decision"] != "RefuseN0"
                    and set_payload != main_payload})
    obs["files"][0]["tokens"]["forbidden_hits"] = ["Axiom"]
    main_hard = route_preview(obs, "main")
    vectors.append({"id": "route:boundary-main-hard-token-red",
                    "ok": main_hard["decision"] == "RefuseN0"
                    and main_hard["verdict"] == "RED"})
    obs["files"][0]["tokens"]["forbidden_hits"] = []
    unset = route_preview(obs, None)
    vectors.append({"id": "route:unset-boundary-refuse-usage",
                    "ok": unset["decision"] == "RefuseUsage"
                    and unset["verdict"] == "RED"})

    skipped = sum(1 for v in vectors if v.get("status") == "SKIP")
    failed = [v["id"] for v in vectors
              if "ok" in v and not v["ok"]]
    code = 0 if not failed else 1
    return {"schema": "heavy-piece-audit-selftest/1",
            "verdict": "GREEN" if code == 0 else "RED",
            "summary": {"vectors": len(vectors) - skipped, "skipped": skipped,
                        "failed": failed},
            "vectors": vectors}, code


class _tempdir(object):
    def __enter__(self):
        import tempfile
        self.path = tempfile.mkdtemp(prefix="heavygate-cli-selftest-")
        return self.path

    def __exit__(self, *_exc):
        import shutil
        shutil.rmtree(self.path, ignore_errors=True)
        return False


def tempfile_pkg():
    return _tempdir()


def _argpack(**kw):
    defaults = {"mode": "verbatim", "canonical_names": [], "leaves": [],
                "order_txt": [], "coqproject": [], "gate_receipts": None,
                "consumers_json": None, "orig_status": None,
                "equiv_pins": None, "equiv_pin_sha256": None,
                "leaf_layers": None, "boundary": "set",
                "require_set_inflow": False}
    defaults.update(kw)
    return argparse.Namespace(**defaults)


def main(argv=None):
    parser = argparse.ArgumentParser(description="heavy_piece_audit script face")
    parser.add_argument("--action", choices=ACTIONS)
    parser.add_argument("--target")
    parser.add_argument("--root")
    parser.add_argument("--boundary", choices=("main", "set"))
    parser.add_argument("--obs-json")
    parser.add_argument("--driver")
    parser.add_argument("--coqc", default=observe.DEFAULT_COQC)
    parser.add_argument("--compile-timeout-s", type=int, default=600)
    parser.add_argument("--no-compile", action="store_true")
    parser.add_argument("--log-dir")
    parser.add_argument("--canonical-names", nargs="*", default=[])
    parser.add_argument("--orig")
    parser.add_argument("--leaves", nargs="*", default=[])
    parser.add_argument("--mode", choices=("verbatim", "slim-equiv"),
                        default="verbatim")
    parser.add_argument("--order-txt", nargs="*", default=[])
    parser.add_argument("--coqproject", nargs="*", default=[])
    parser.add_argument("--orig-status",
                        choices=("active", "frozen-pending-retire", "retired"))
    parser.add_argument("--gate-receipts")
    parser.add_argument("--consumers-json")
    parser.add_argument("--equiv-pins")
    parser.add_argument("--equiv-pin-sha256")
    parser.add_argument("--leaf-layers")
    parser.add_argument("--skill-name")
    parser.add_argument("--skills-root", default="skills")
    parser.add_argument("--repo-root", default=".")
    parser.add_argument("--strict-g5", action="store_true")
    parser.add_argument("--legacy-cmt", action="store_true")
    parser.add_argument("--require-set-inflow", action="store_true",
                        help="split-audit only: demand "
                             "ready_for_set_inflow=True (RelRed rc=1 when "
                             "the inflow conjunction does not hold)")
    parser.add_argument("--require-pa", action="store_true",
                        help="require a Print Assumptions receipt or a "
                             "live PA probe for every proof row (Set "
                             "inflow and PRM close run with this on)")
    parser.add_argument("--pa-receipts",
                        help="PA receipts JSON (pa-receipts/1: theorems[] "
                             "with name + pa_output)")
    parser.add_argument("--native-gate",
                        help="explicit rw_coq_gates executable pin; the "
                             "RW_COQ_GATES_EXE environment, the model-"
                             "closure cache, and a same-source build are "
                             "tried next")
    parser.add_argument("--selftest", action="store_true")
    args = parser.parse_args(argv)

    if args.selftest:
        payload, code = _selftest()
        print(json.dumps(payload, ensure_ascii=True, indent=1))
        return code
    if args.action not in ACTIONS:
        return usage_error("E-ACTION-REQUIRED")
    if args.action != "skill-gate" and args.boundary is None:
        return usage_error("E-BOUNDARY-REQUIRED")

    if args.action == "skill-gate":
        if not args.skill_name:
            return usage_error("E-SKILL-NAME-REQUIRED")
        payload = skill_gate(args.skill_name, args.skills_root, args.repo_root)
        print(json.dumps(payload, ensure_ascii=True, indent=1))
        return 1 if payload.get("verdict") == "RED" else 0

    if args.action == "route":
        obs, notes = load_or_build_obs(args)
        if obs is None:
            print(json.dumps({"schema": "route-preview/1", "verdict": "RED",
                              "code": "E-TARGET-MISSING",
                              "hard_reds": [{"code": "E-TARGET-MISSING"}],
                              "notes": notes}))
            return 1
        payload = route_preview(obs, args.boundary)
        print(json.dumps(payload, ensure_ascii=True, indent=1))
        return 1 if payload.get("verdict") == "RED" else 0

    if not args.target or not os.path.isfile(args.target):
        return usage_error("E-TARGET-MISSING")
    with open(args.target, "r", encoding="utf-8", errors="replace") as fh:
        text = fh.read()

    if args.action == "proof-grade":
        payload = grade_face(text, args.boundary, args.strict_g5,
                             args.legacy_cmt, require_pa=args.require_pa,
                             pa_receipts=args.pa_receipts,
                             native_gate=args.native_gate,
                             file_label=args.target, coqc=args.coqc)
        payload["target"] = args.target
        return red_exit(payload) if payload["kpi"]["hard_reds"] else green_exit(payload)
    if args.action == "toy-scan":
        payload = toy_face(text, args.boundary)
        payload["target"] = args.target
        return red_exit(payload) if payload["kpi"]["hard_reds"] else green_exit(payload)
    if args.action == "split-audit":
        if getattr(args, "require_set_inflow", False) \
                and args.boundary != "main":
            return usage_error("E-INFLOW-REQUIRES-MAIN-BOUNDARY")
        payload, err = split_audit(args)
        if err:
            if err.startswith("E-"):
                # Canon 3.2 item 3: an early reject carries its typed code
                # both top level and inside hard_reds, never a bare code
                # string a downstream parser would drop.
                print(json.dumps({"schema": "split-audit-verdict/1",
                                  "verdict": "RED", "code": err,
                                  "hard_reds": [{"code": err}]}))
                return 1
            return usage_error(err)
        payload["target"] = args.orig
        # split_release_gate.v rel_exit_code: RelRed (hard reds, or an
        # explicitly requested inflow that is not ready) exits 1;
        # RelAuditPassOnly and RelSetInflowAuthorized exit 0.
        return red_exit(payload) if payload["rel_exit_code"] == 1 \
            else green_exit(payload)
    return usage_error("E-ACTION-UNKNOWN")


if __name__ == "__main__":
    sys.exit(main())
