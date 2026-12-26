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
import sys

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
# conjunct of the inflow gate (canon 4.7 item 6).
REGISTRY_RED_CODES = ("RETIREMENT-REGISTRY-RESIDUE",
                      "REGISTRY-MISSING-NEW-LEAVES",
                      "REGISTRY-LIVE-VO-MISMATCH",
                      "TWO-COQPROJECT-DIVERGENCE",
                      "COQPROJECT-NONBARE-PATH")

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
def _g5_engagement(body_masked, reference_names):
    """Kernel-model G5 engagement (grade_g5_alignment.v): engaged when the
    body carries structural tactics, reduction tactics, or an apply/rewrite
    step that names a top-level reference or a dotted qualified lemma."""
    low = body_masked.lower()
    has_struct = any(re.search(r"\b%s\b" % w, low)
                     for w in G5_STRUCT_WORDS)
    has_red = any(re.search(r"\b%s\b" % w, low) for w in G5_RED_WORDS)
    has_lemma_move = False
    if not (has_struct and has_red):
        for sentence in proof_parse.split_sentences(body_masked):
            head = proof_parse.first_identifier(sentence)
            if head in ("apply", "rewrite") and proof_parse._name_hits(
                    sentence, reference_names):
                has_lemma_move = True
                break
    return (has_struct or has_red or has_lemma_move,
            {"has_struct": has_struct, "has_red": has_red,
             "has_lemma_move": has_lemma_move})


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
               extract_products=None):
    masked, _spans = proof_parse.strip_comments_strings(text)
    def_names = [m.group(2) for m in proof_parse.DECL_RE.finditer(masked)
                 if m.group(1) in proof_parse.DEF_KEYWORDS]
    rows = []
    counts = {"C": 0, "M": 0, "T": 0, "U": 0}
    hard_reds = []
    warnings = []
    proof_names_all = [m.group(2) for m in proof_parse.DECL_RE.finditer(masked)
                       if m.group(1) in proof_parse.PROOF_KEYWORDS]
    reference_names = def_names + proof_names_all
    if extract_products:
        ml_red = value_gate(extract_products)
        if ml_red:
            hard_reds.append({"theorem": "*extraction*", **ml_red})
    for region in proof_parse.proof_regions(text):
        body = text[region["body_start"]:region["body_end"]]
        body_masked = masked[region["body_start"]:region["body_end"]]
        kinds = proof_parse.tactic_kinds(body_masked)
        name = region["name"]
        grade = proof_parse.grade_cmt(kinds, def_names, body_masked,
                                      reference_names)
        counts[grade] += 1
        annotated = proof_parse.grade_annotation(text, region)
        gates = {"G1_zero_poison": "GREEN",
                 "G2_prop_leak": "GREEN",
                 "G3_toy_reflexivity": "GREEN",
                 "G4_toy_lia": "GREEN",
                 "G5_def_consumption": "GREEN",
                 "G6_self_ref": "GREEN",
                 "G7_grade_annotation": "GREEN"}
        poison = sorted({t for t in observe.FORBIDDEN_TOKENS
                         if re.search(r"\b%s\b" % re.escape(t), body_masked)})
        if poison:
            gates["G1_zero_poison"] = "RED"
            hard_reds.append({"theorem": name, "code": "G1-POISON",
                              "tokens": poison})
        window = region["stmt_full"][:800]
        has_comparator = any(c in window for c in COMPARATORS)
        bare_qle = BARE_QLE_RE.search(window) is not None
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
        engaged, engagement = _g5_engagement(body_masked, reference_names)
        if grade == "T" and not engaged:
            gates["G5_def_consumption"] = "FAIL_TOY"
            hard_reds.append({"theorem": name, "code": "TOY_T_MASQUERADE"})
        elif grade == "T":
            gates["G5_def_consumption"] = "GREEN"
        elif not engaged:
            warnings.append({"theorem": name,
                             "code": "certificate-only/no-def-consumption"})
        if strict_g5 and not engaged:
            hard_reds.append({"theorem": name, "code": "G5-STRICT-ZERO"})
        self_ref = re.search(r"\b%s\b(?!')" % re.escape(name), body_masked)
        if self_ref:
            gates["G6_self_ref"] = "RED"
            hard_reds.append({"theorem": name, "code": "SELF-REFERENCE"})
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
               "g5_engaged": engaged, "g5_engagement": engagement,
               "gates": gates,
               "hard_red": any(h.get("theorem") == name
                               for h in hard_reds)}
        if legacy:
            row["legacy_cmt_grade"] = _legacy_grade(kinds)
        rows.append(row)
    total = len(rows)
    ratio_pct = (counts["T"] * 100) // total if total else 0
    kpi = {"total_thms": total, "grade_C": counts["C"], "grade_M": counts["M"],
           "grade_T": counts["T"], "grade_U": counts["U"],
           "t_ratio_num": counts["T"], "t_ratio_den": total,
           "t_ratio_pct": ratio_pct,
           "unclassified": counts["U"], "hard_reds": hard_reds,
           "warnings": warnings}
    red_codes = sorted({h["code"] for h in hard_reds})
    kpi["honest_summary"] = (
        "%d theorems: C=%d M=%d T=%d U=%d; hard-red codes: %s"
        % (total, counts["C"], counts["M"], counts["T"], counts["U"],
           ",".join(red_codes) if red_codes else "none"))
    return {"schema": "proof-grade-report/1", "boundary": boundary,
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
def _decl_blocks(text):
    """Declaration blocks anchored at masked declaration keywords; each
    block keeps its raw text with Require lines stripped (registry lines
    never count as moved substance)."""
    masked, _spans = proof_parse.strip_comments_strings(text)
    matches = list(proof_parse.DECL_RE.finditer(masked))
    blocks = []
    for idx, match in enumerate(matches):
        end = matches[idx + 1].start() if idx + 1 < len(matches) else len(text)
        raw = text[match.start():end]
        kept = [ln for ln in raw.splitlines()
                if not ln.strip().startswith("Require")]
        body = "\n".join(kept).strip()
        if body:
            blocks.append({"name": match.group(2), "keyword": match.group(1),
                           "line": masked.count("\n", 0, match.start()) + 1,
                           "text": body})
    return blocks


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
    declaration is closed when its block carries Qed./Defined.; a
    Definition/Fixpoint binding is closed when no Admitted rides in its
    masked body."""
    masked, _sp = proof_parse.strip_comments_strings(text)
    matches = list(proof_parse.DECL_RE.finditer(masked))
    closed = set()
    for idx, match in enumerate(matches):
        end = matches[idx + 1].start() if idx + 1 < len(matches) else len(masked)
        block = masked[match.start():end]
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
    keyword through just before Proof. (the whole block when the
    declaration carries no proof body).  A tampered proposition changes
    the hash; a proof body rewritten over a certified equivalence bridge
    does not."""
    masked, _sp = proof_parse.strip_comments_strings(text)
    matches = list(proof_parse.DECL_RE.finditer(masked))
    hashes = []
    for idx, match in enumerate(matches):
        end = matches[idx + 1].start() if idx + 1 < len(matches) else len(text)
        next_start = matches[idx + 1].start() if idx + 1 < len(matches) else len(masked)
        proof_at = masked.find("Proof", match.end())
        if proof_at == -1 or proof_at > next_start:
            proof_at = end
        head = re.sub(r"\s+", " ", text[match.start():proof_at].strip())
        hashes.append(_block_hash("%s %s" % (match.group(1), head)))
    return sorted(hashes)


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
    """gate_receipts_green (canon 4.7 item 6): False until the file
    exists, parses as JSON, carries a non-empty leaves list, and every
    leaf entry satisfies the four-piece tuple rc==0 / pa_closed true /
    vo magic / mtime(vo)>mtime(v).  An absent or empty or malformed
    receipts file is False, never an assumed green."""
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
    return all(isinstance(e, dict) and e.get("rc") == 0
               and e.get("pa_closed") is True
               and e.get("vo_magic") == observe.MAGIC
               and e.get("mtime_vo_gt_v") is True
               for e in entries)


def _consumers_valid(path, notes):
    """consumers_census_valid (canon 4.7 item 6): the census file must
    parse and carry a non-empty consumers list whose every item names a
    module and lists its minimal_deps; anything else is False with a
    note, never an assumed valid."""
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
    for item in consumers:
        if not isinstance(item, dict):
            return False
        module = item.get("module")
        deps = item.get("minimal_deps")
        if not (isinstance(module, str) and module
                and isinstance(deps, list)):
            return False
    return True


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

    # Judgment 3 (canon 4.7 item 3): verbatim keeps the raw block
    # multiset; slim-equiv binds four conjuncts (pin present, pin hash,
    # statement-head multiset, bridge evidence) before any proof-body
    # rewrite is accepted.  Both modes run the masked Admitted scan.
    orig_blocks = _decl_blocks(orig_text)
    leaf_blocks = []
    for text in leaf_texts.values():
        leaf_blocks.extend(_decl_blocks(text))
    orig_mset = sorted(_block_hash(b["text"]) for b in orig_blocks)
    leaf_mset = sorted(_block_hash(b["text"]) for b in leaf_blocks)
    slim_conjuncts = None
    if args.mode == "slim-equiv":
        if not args.equiv_pins:
            return None, "E-SLIM-EQUIV-UNPINNED"
        slim_conjuncts = {"pin_file_present": False, "pin_hash_matches": True,
                          "stmt_heads_eq": False, "bridges_ok": False}
        if os.path.isfile(args.equiv_pins):
            slim_conjuncts["pin_file_present"] = True
            with open(args.equiv_pins, "rb") as fh:
                pin_bytes = fh.read()
            expected_sha = getattr(args, "equiv_pin_sha256", None)
            if expected_sha:
                actual_sha = hashlib.sha256(pin_bytes).hexdigest()
                if actual_sha != expected_sha:
                    slim_conjuncts["pin_hash_matches"] = False
                    hard_reds.append({"code": "E-SLIM-EQUIV-PIN-HASH-MISMATCH",
                                      "path": args.equiv_pins})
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
                    elif isinstance(bridge, dict) and bridge.get("md5"):
                        with open(resolved, "rb") as fh:
                            digest = hashlib.md5(fh.read()).hexdigest()
                        if digest != bridge["md5"]:
                            bridges_ok = False
                            hard_reds.append(
                                {"code": "E-SLIM-EQUIV-BRIDGE-MD5-MISMATCH",
                                 "path": bpath})
                slim_conjuncts["bridges_ok"] = bridges_ok
        else:
            hard_reds.append({"code": "E-SLIM-EQUIV-PIN-ABSENT",
                              "path": args.equiv_pins})
        orig_head_mset = _stmt_head_hashes(orig_text)
        leaf_head_mset = []
        for text in leaf_texts.values():
            leaf_head_mset.extend(_stmt_head_hashes(text))
        leaf_head_mset.sort()
        slim_conjuncts["stmt_heads_eq"] = orig_head_mset == leaf_head_mset
        verbatim_equal = all(slim_conjuncts.values())
        verbatim_mode = "slim-equiv"
        payload_extra = {"slim_equiv_conjuncts": slim_conjuncts}
    else:
        verbatim_equal = orig_mset == leaf_mset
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
    if status == "frozen-pending-retire":
        new_names = set(family_names)
        for stems in order_stems:
            if not new_names <= stems:
                hard_reds.append({"code": "REGISTRY-MISSING-NEW-LEAVES",
                                  "missing": sorted(new_names - stems)})

    # Judgment 6 (canon 4.7 item 6): the inflow conjunction rides a fixed
    # key set where every key is always present and strictly boolean; a
    # missing receipts or census file is an explicit False, never a
    # silently dropped conjunct.
    inflow = None
    if args.boundary == "main":
        receipts_green = _receipts_green(args.gate_receipts, notes)
        consumers_valid = _consumers_valid(args.consumers_json, notes)
        registry_reds = any(h.get("code") in REGISTRY_RED_CODES
                            for h in hard_reds)
        conditions = {
            "split_audit_clean": not hard_reds,
            "gate_receipts_file_present": bool(
                args.gate_receipts and os.path.isfile(args.gate_receipts)),
            "gate_receipts_green": bool(receipts_green),
            "consumers_census_file_present": bool(
                args.consumers_json and os.path.isfile(args.consumers_json)),
            "consumers_census_valid": bool(consumers_valid),
            "registry_migrated": bool(status == "frozen-pending-retire"
                                      and not registry_reds),
        }
        inflow = {"computed": True, "conditions": conditions,
                  "ready_for_set_inflow": all(conditions.values())}
        notes.append("inflow conjunction evaluated per canon 4.7 item 6")
    else:
        inflow = {"computed": False, "conditions": None,
                  "ready_for_set_inflow": None}
        notes.append("boundary=set: main-side state not required; "
                     "born-clean gate remains the wave's own verdict path")

    payload = {"schema": "split-audit-verdict/1", "boundary": args.boundary,
               "mode": verbatim_mode,
               "leaf_classes": classes,
               "canonical": {"total": len(canonical), "missing": missing,
                             "deferred": deferred},
               "verbatim_mset_equal": verbatim_equal,
               "layers": layers,
               "registry": {"orig_status": status,
                            "order_files": len(order_lines),
                            "coqproject_files": len(args.coqproject or [])},
               "ready_for_set_inflow": inflow,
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

    # Grade-face features (package A-2): G1 masked word-boundary, G5
    # engagement, G7 merged mismatch codes, value gate, toy taxonomy.
    def face_codes(text, boundary="set", strict_g5=False,
                   extract_products=None):
        rep = grade_face(text, boundary, strict_g5,
                         extract_products=extract_products)
        return rep, [h["code"] for h in rep["kpi"]["hard_reds"]]

    comment_poison = (
        "Definition helper2 (n : nat) : nat := n.\n"
        "Theorem t_ok : helper2 1 = 1.\n"
        "Proof. reflexivity.  (* we never use Admitted or Axiom here *) "
        "Qed.  (* GRADE: C *)\n")
    _rep, codes = face_codes(comment_poison)
    vectors.append({"id": "g1:comment-immune", "ok": "G1-POISON" not in codes,
                    "got": codes})
    body_poison = (
        "Theorem t_bad : True.\n"
        "Proof. intros p. exact (Parameter p). Qed.  (* GRADE: C *)\n")
    rep, codes = face_codes(body_poison)
    vectors.append({"id": "g1:masked-word-boundary-red",
                    "ok": "G1-POISON" in codes
                    and rep["theorems"][0]["gates"]["G1_zero_poison"] == "RED",
                    "got": codes})
    sub_word = (
        "Theorem t_sub : True.\n"
        "Proof. exact (Axiomatic_free). Qed.  (* GRADE: C *)\n")
    _rep, codes = face_codes(sub_word)
    vectors.append({"id": "g1:no-substring-hit", "ok": "G1-POISON" not in codes,
                    "got": codes})
    fake_t = (
        "Theorem t_fake : False.\n"
        "Proof. assert (H : False). contradiction. Qed.  (* GRADE: T *)\n")
    rep, codes = face_codes(fake_t)
    vectors.append({"id": "g5:synthetic-fake-t-hard-red",
                    "ok": "TOY_T_MASQUERADE" in codes
                    and rep["theorems"][0]["g5_engaged"] is False
                    and rep["kpi"]["grade_T"] == 1,
                    "got": codes})
    struct_t = (
        "Definition helper3 (n : nat) : nat := n + 1.\n"
        "Theorem t_struct : forall n, helper3 n = n + 1.\n"
        "Proof. intros n. induction n. simpl. rewrite IHn. reflexivity. "
        "Qed.  (* GRADE: T *)\n")
    rep, codes = face_codes(struct_t)
    vectors.append({"id": "g5:engaged-t-no-false-kill",
                    "ok": "TOY_T_MASQUERADE" not in codes
                    and rep["theorems"][0]["g5_engaged"] is True,
                    "got": codes})
    hyp_t = (
        "Theorem t_hyp : 1 = 1.\n"
        "Proof. rewrite Ha, Hb, Hc. reflexivity. Qed.  (* GRADE: T *)\n")
    rep, codes = face_codes(hyp_t)
    vectors.append({"id": "g5:hypothesis-rewrite-not-t-masquerade",
                    "ok": rep["kpi"]["grade_T"] == 0
                    and rep["kpi"]["grade_U"] == 1,
                    "got": {"T": rep["kpi"]["grade_T"],
                            "U": rep["kpi"]["grade_U"]}})
    mismatch = ("Theorem t_g7 : 1 = 1.\n"
                "Proof. reflexivity. Qed.  (* GRADE: M *)\n")
    rep, codes = face_codes(mismatch)
    vectors.append({"id": "g7:mismatch-merged-code",
                    "ok": "G7-GRADE-MISMATCH" in codes
                    and "G7-U-CANNOT-BE-T" not in codes,
                    "got": codes})
    u_ann = ("Theorem t_u : True.\n"
             "Proof. auto. Qed.  (* GRADE: T *)\n")
    rep, codes = face_codes(u_ann)
    vectors.append({"id": "g7:u-row-any-annotation-red",
                    "ok": "G7-GRADE-MISMATCH" in codes
                    and rep["kpi"]["grade_U"] == 1,
                    "got": codes})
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
    vectors.append({"id": "value_gate:wired-into-grade-face",
                    "ok": "ML_VACUOUS" in codes, "got": codes})
    toy_rep = toy_face(
        "Theorem t_toy : 1 = 1.\nProof. reflexivity. Qed.  (* GRADE: C *)\n"
        "Theorem t_nt : forall n, f n = n.\n"
        "Proof. intros. unfold f. lia. Qed.  (* GRADE: M *)\n", "set")
    toy_by_name = {r["name"]: r["toy_class"] for r in toy_rep["theorems"]}
    vectors.append({"id": "toy_class:step-count-taxonomy",
                    "ok": toy_by_name.get("t_toy") == "TOY_STRONG"
                    and toy_by_name.get("t_nt") == "NONTRIVIAL",
                    "got": toy_by_name})
    strict_rep = grade_face(struct_t, "set", True)
    vectors.append({"id": "g5:strict-engaged-still-green",
                    "ok": not any(h["code"] == "G5-STRICT-ZERO"
                                  for h in strict_rep["kpi"]["hard_reds"])})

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

    code = 0 if all(v["ok"] for v in vectors) else 1
    return {"schema": "heavy-piece-audit-selftest/1",
            "verdict": "GREEN" if code == 0 else "RED",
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
                "leaf_layers": None, "boundary": "set"}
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
        payload = grade_face(text, args.boundary, args.strict_g5, args.legacy_cmt)
        payload["target"] = args.target
        return red_exit(payload) if payload["kpi"]["hard_reds"] else green_exit(payload)
    if args.action == "toy-scan":
        payload = toy_face(text, args.boundary)
        payload["target"] = args.target
        return red_exit(payload) if payload["kpi"]["hard_reds"] else green_exit(payload)
    if args.action == "split-audit":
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
        return red_exit(payload) if payload["hard_reds"] else green_exit(payload)
    return usage_error("E-ACTION-UNKNOWN")


if __name__ == "__main__":
    sys.exit(main())
