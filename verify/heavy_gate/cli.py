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
verified/heavy_route/ (impl8-route).  Where the design canon pins no
value (allowed gate classes beyond the ExtractFilterA example, toy
taxonomy beyond the documented mapping), this face reports null with an
explicit note instead of inventing one.
"""
import argparse
import hashlib
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import observe  # noqa: E402
import proof_parse  # noqa: E402

ACTIONS = ("route", "proof-grade", "toy-scan", "split-audit", "skill-gate")

COMPARATORS = ("QleS", "QltS", "Z.leb", "N.leb", "Nat.leb", "Nat.eqb",
               "Z.eqb", "Qle_bool", "Qeq_bool", "Z.pow")
BARE_QLE_RE = re.compile(r"\bQl[et]\b(?![A-Za-z0-9_'])")
G5_VERBS = ("apply", "rewrite", "unfold", "destruct")
COMPUTE_KINDS = frozenset(("vm_compute", "reflexivity", "exact"))
STRUCTURAL_KINDS = frozenset(("induction", "destruct", "rewrite", "apply",
                              "contradiction"))
ALLOWED_CLASSES = {"ExtractFilterA": ["extract-filter-a", "verify-four"]}
DEFERRED_MARKS = ("延后", "TODO-PROOF", "Admitted", "placeholder")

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
def route_preview(obs):
    """Collection-side preview of the B0..B7 short-circuit tree (canon
    part two, unified short-circuit order).  Only branches decidable
    from observation facts fire; the rest are reported as missing
    evidence, never guessed."""
    notes = []
    for rec in obs.get("files", []):
        tokens = rec.get("tokens", {})
        if (tokens.get("forbidden_hits") or tokens.get("has_vm_cast_no_check")
                or tokens.get("imports_reals_or_classic")):
            return _route_decision("RefuseN0", "B0", rec, None, notes,
                                   "N0 red line hit in token scan")
        if rec.get("driver", {}).get("proof_const_in_list"):
            return _route_decision("ExtractFilterA", "B1", rec,
                                   ALLOWED_CLASSES["ExtractFilterA"], notes,
                                   "driver lists proof constants (extraction explosion)")
        if rec.get("audit_prints", {}).get("present"):
            return _route_decision("PrintBlockPrune", "B1", rec, None, notes,
                                   "trailing Print audit block (print-block explosion)")
        comp = rec.get("compile", {})
        if (comp.get("ran") and comp.get("rc") == 124
                and rec.get("bytes", 0) < 1024
                and comp.get("stderr_bytes") == 0):
            return _route_decision("DualFaceComputeModel", "B1", rec, None,
                                   notes,
                                   "timeout with sub-kilobyte source and zero stderr "
                                   "(D-4 reduction-explosion signature)")
        proofs = rec.get("proofs", [])
        edges = rec.get("require_edges", {})
        if (proofs and len(proofs) == 1
                and not edges.get("internal_deps") and not edges.get("external_deps")
                and set(proofs[0].get("tactic_seq", []))
                and set(proofs[0].get("tactic_seq", [])) <= COMPUTE_KINDS):
            return _route_decision("NoCutpointNoSplit", "B4", rec, None, notes,
                                   "single proof, zero require edges, "
                                   "computation-only tactics (no cut point)")
    missing = ["B2 green-freeze evidence (leaf four-piece receipts)",
               "B3 algo_dominant / algo_switch_feasible evidence",
               "B6 heavy_confirm MeasuredClean time evidence"]
    notes.append("no observation-decidable branch fired; canonical "
                 "joint_route model lives in verified/heavy_route")
    return {"schema": "route-preview/1", "decision": "InsufficientEvidence",
            "branch": None, "file": None, "evidence": None,
            "allowed_gate_classes": None, "forbidden_gate_classes": None,
            "missing_evidence": missing, "notes": notes}


def _route_decision(token, branch, rec, allowed, notes, evidence):
    forbidden = None
    if token == "ExtractFilterA":
        forbidden = ["leafify-split", "generic-recast"]
    return {"schema": "route-preview/1", "decision": token, "branch": branch,
            "file": rec.get("path"), "evidence": evidence,
            "allowed_gate_classes": allowed, "forbidden_gate_classes": forbidden,
            "missing_evidence": [], "notes": notes}


# ------------------------------------------------------------- proof-grade
def grade_face(text, boundary, strict_g5=False, legacy=False):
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
        if any(token in body for token in observe.FORBIDDEN_TOKENS):
            gates["G1_zero_poison"] = "RED"
            hard_reds.append({"theorem": name, "code": "G1-POISON"})
        window = region["stmt_full"][:800]
        has_comparator = any(c in window for c in COMPARATORS)
        bare_qle = BARE_QLE_RE.search(window) is not None
        if boundary == "set" and (not has_comparator or bare_qle):
            gates["G2_prop_leak"] = "RED"
            hard_reds.append({"theorem": name, "code": "FACE_NOT_SET"})
        elif boundary != "set" and (not has_comparator or bare_qle):
            gates["G2_prop_leak"] = "ADVISORY"
            warnings.append({"theorem": name, "code": "MAIN-FACE-ADVISORY"})
        if kinds and set(kinds) <= COMPUTE_KINDS:
            gates["G3_toy_reflexivity"] = "FLAG_C"
        if grade == "M":
            gates["G4_toy_lia"] = "FLAG_M"
        consumed = 0
        for sentence in proof_parse.split_sentences(body_masked):
            head = proof_parse.first_identifier(sentence)
            if head in G5_VERBS and any(
                    re.search(r"\b%s\b" % re.escape(d), sentence)
                    for d in def_names):
                consumed += 1
        if consumed == 0 and grade == "T":
            gates["G5_def_consumption"] = "FAIL_TOY"
            hard_reds.append({"theorem": name, "code": "TOY_T_MASQUERADE"})
        elif consumed == 0:
            warnings.append({"theorem": name,
                             "code": "certificate-only/no-def-consumption"})
        if consumed == 0 and grade == "T" and strict_g5:
            hard_reds.append({"theorem": name, "code": "G5-STRICT-ZERO"})
        self_ref = re.search(r"\b%s\b(?!')" % re.escape(name), body_masked)
        if self_ref:
            gates["G6_self_ref"] = "RED"
            hard_reds.append({"theorem": name, "code": "SELF-REFERENCE"})
        if annotated is None:
            gates["G7_grade_annotation"] = "RED"
            hard_reds.append({"theorem": name, "code": "G7-GRADE-MISSING"})
        elif annotated != grade:
            gates["G7_grade_annotation"] = "RED"
            hard_reds.append({"theorem": name, "code": "G7-GRADE-MISMATCH",
                              "annotated": annotated, "computed": grade})
        if grade == "U" and annotated == "T":
            hard_reds.append({"theorem": name, "code": "G7-U-CANNOT-BE-T"})
        row = {"name": name, "line": region["line"], "keyword": region["keyword"],
               "grade_cmt": grade, "annotated_grade": annotated,
               "kpi_nontrivial": proof_parse.nontrivial_kpi(grade),
               "gates": gates,
               "hard_red": any(h["theorem"] == name for h in hard_reds)}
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
    m_set = {"lia", "Lqa", "omega", "intuition"}
    if kinds and all(k in c_set for k in kinds):
        return "C"
    if kinds and all(k in m_set for k in kinds):
        return "M"
    return "T"


# ---------------------------------------------------------------- toy-scan
def toy_face(text, boundary):
    report = grade_face(text, boundary)
    rows = []
    for thm in report["theorems"]:
        gates = thm["gates"]
        toy = None
        if (thm["grade_cmt"] in ("C", "M")
                and gates["G5_def_consumption"] == "FAIL_TOY"
                and (gates["G3_toy_reflexivity"] == "FLAG_C"
                     or gates["G4_toy_lia"] == "FLAG_M")):
            toy = "TOY_LIGHT"
        elif thm["grade_cmt"] == "T" and gates["G5_def_consumption"] == "GREEN":
            toy = None
        row = {"name": thm["name"], "grade_cmt": thm["grade_cmt"],
               "gates": gates, "toy_class": toy}
        if toy is None:
            row["warnings"] = ["NEEDS-TOY-REVIEW"]
        rows.append(row)
    note = ("toy_class is set only for the mapping pinned by the design "
            "canon (C/M grade with zero same-face definition consumption "
            "and a toy flag); everything else stays null instead of "
            "guessing the taxonomy")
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


def shell_class(leaf_text, family_texts):
    """Canon 4.1: ContentLeaf / ExportChainLegal / ThinShellRed."""
    entities = _entities(leaf_text)
    if entities:
        return "ContentLeaf", entities
    masked, _spans = proof_parse.strip_comments_strings(leaf_text)
    has_export = bool(re.search(r"\bRequire\s+Export\b", masked))
    if not has_export:
        return "ThinShellRed", entities
    targets = set()
    for match in re.finditer(r"\bRequire\s+Export\s+"
                             r"([A-Za-z_][\w']*(?:\s+[A-Za-z_][\w']*)*)\s*\.",
                             masked):
        targets.update(match.group(1).split())
    for target in targets:
        target_leaf = target.split(".")[-1]
        for name, text in family_texts.items():
            if name == target_leaf and _entities(text):
                return "ExportChainLegal", entities
    return "ThinShellRed", entities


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

    classes = {}
    for name, text in leaf_texts.items():
        classes[name], _ents = shell_class(text, leaf_texts)
        if classes[name] == "ThinShellRed":
            hard_reds.append({"code": "THIN-SHELL", "leaf": name})
    if any(v == "ExportChainLegal" for v in classes.values()):
        advisories.append({"code": "EXPORT-CHAIN-IN-FAMILY"})

    canonical = args.canonical_names
    if not canonical:
        masked_orig, _sp = proof_parse.strip_comments_strings(orig_text)
        canonical = [m.group(2) for m in proof_parse.DECL_RE.finditer(masked_orig)
                     if m.group(1) in proof_parse.PROOF_KEYWORDS]
        canonical += [m.group(2) for m in proof_parse.DECL_RE.finditer(masked_orig)
                      if m.group(1) == "Definition"]
    all_entities = []
    for text in leaf_texts.values():
        all_entities.extend(_entities(text))
    present = set(all_entities)
    missing = [n for n in canonical if n not in present]
    if missing:
        hard_reds.append({"code": "MISSING_CANONICAL", "names": missing})
    _, orig_spans = proof_parse.strip_comments_strings(orig_text)
    deferred = []
    for name, text in list(leaf_texts.items()) + [("orig", orig_text)]:
        _, spans = proof_parse.strip_comments_strings(text)
        comments = " ".join(text[s:e] for s, e in spans)
        for mark in DEFERRED_MARKS:
            if mark in comments:
                deferred.append({"where": name, "mark": mark})
    if deferred:
        hard_reds.append({"code": "DEFERRED-NONEMPTY", "found": deferred})

    orig_blocks = _decl_blocks(orig_text)
    leaf_blocks = []
    for text in leaf_texts.values():
        leaf_blocks.extend(_decl_blocks(text))
    orig_mset = sorted(_block_hash(b["text"]) for b in orig_blocks)
    leaf_mset = sorted(_block_hash(b["text"]) for b in leaf_blocks)
    if args.mode == "slim-equiv":
        if not args.equiv_pins:
            return None, "E-SLIM-EQUIV-UNPINNED"
        orig_head_mset = sorted(
            _block_hash("%s %s" % (b["keyword"], b["name"])) for b in orig_blocks)
        leaf_head_mset = sorted(
            _block_hash("%s %s" % (b["keyword"], b["name"])) for b in leaf_blocks)
        verbatim_equal = orig_head_mset == leaf_head_mset
        verbatim_mode = "slim-equiv"
    else:
        verbatim_equal = orig_mset == leaf_mset
        verbatim_mode = "verbatim"
    if not verbatim_equal:
        hard_reds.append({"code": "VERBATIM-MSET-MISMATCH",
                          "orig_blocks": len(orig_mset),
                          "leaf_blocks": len(leaf_mset)})

    family_names = list(leaf_texts.keys())
    edges = {name: set() for name in family_names}
    for name, text in leaf_texts.items():
        masked_leaf, _sp = proof_parse.strip_comments_strings(text)
        for match in re.finditer(r"\bRequire\s+(?:Export\s+)?(?:From\s+[\w.]+\s+)?"
                                 r"((?:[A-Za-z_][\w.']*(?:\s+|$))+)\.", masked_leaf):
            for target in match.group(1).split():
                leaf_name = target.split(".")[-1]
                if leaf_name in edges and leaf_name != name:
                    edges[name].add(leaf_name)
    layers = {name: 0 for name in family_names}
    changed = True
    rounds = 0
    while changed and rounds <= len(family_names):
        changed = False
        rounds += 1
        for name in family_names:
            for target in edges[name]:
                if layers[target] is None or layers[name] is None:
                    continue
                candidate = layers[target] + 1
                if candidate > layers[name]:
                    layers[name] = candidate
                    changed = True
    if rounds > len(family_names) and any(layers[n] > len(family_names) for n in family_names):
        hard_reds.append({"code": "LAYER-CYCLE"})
    for name in family_names:
        for target in edges[name]:
            if layers[name] == layers[target]:
                hard_reds.append({"code": "LAYER-INVERTED",
                                  "same_layer_edge": [name, target]})
    if 4 <= len(family_names) <= 8:
        sizes = [len(t.splitlines()) for t in leaf_texts.values()]
        if any(s < 80 or s > 500 for s in sizes):
            advisories.append({"code": "LEAF-SIZE-BAND-ADVISORY"})
    elif len(family_names) > 8:
        advisories.append({"code": "LEAF-COUNT-ADVISORY",
                           "leaves": len(family_names)})

    order_lines = []
    for path in args.order_txt or []:
        with open(path, "r", encoding="utf-8", errors="replace") as fh:
            order_lines.append([ln.strip() for ln in fh if ln.strip()])
    for path in args.coqproject or []:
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
    if len(order_lines) >= 2 and order_lines[0] != order_lines[1]:
        hard_reds.append({"code": "REGISTRY-LIVE-VO-MISMATCH"})
    if len(args.coqproject or []) >= 2:
        bodies = []
        for path in args.coqproject:
            with open(path, "r", encoding="utf-8", errors="replace") as fh:
                bodies.append(fh.read())
        if bodies[0] != bodies[1]:
            hard_reds.append({"code": "TWO-COQPROJECT-DIVERGENCE"})
    status = args.orig_status or "active"
    orig_base = os.path.splitext(os.path.basename(args.orig))[0]
    if status == "retired":
        for lines in order_lines:
            if any(ln.startswith(orig_base) for ln in lines):
                hard_reds.append({"code": "RETIREMENT-REGISTRY-RESIDUE",
                                  "registry": "order.txt"})
        for path in args.coqproject or []:
            with open(path, "r", encoding="utf-8", errors="replace") as fh:
                if re.search(r"\b%s\b" % re.escape(orig_base), fh.read()):
                    hard_reds.append({"code": "RETIREMENT-REGISTRY-RESIDUE",
                                      "registry": path})
    if status == "frozen-pending-retire":
        new_names = set(family_names)
        for lines in order_lines:
            listed = {ln.split(".")[0] for ln in lines}
            if not new_names <= listed:
                hard_reds.append({"code": "REGISTRY-MISSING-NEW-LEAVES",
                                  "missing": sorted(new_names - listed)})

    inflow = None
    if args.boundary == "main":
        conditions = {
            "split_audit_clean": not hard_reds,
            "gate_receipts_present": bool(args.gate_receipts),
            "frozen_pending_and_registry_migrated": status == "frozen-pending-retire",
            "consumers_census_present": bool(args.consumers_json),
        }
        receipts_ok = None
        if args.gate_receipts and os.path.isfile(args.gate_receipts):
            with open(args.gate_receipts, "r", encoding="utf-8") as fh:
                receipts = json.load(fh)
            entries = receipts.get("leaves", receipts) if isinstance(receipts, dict) else receipts
            receipts_ok = bool(entries) and all(
                e.get("rc") == 0 and e.get("pa_closed") is True
                and e.get("vo_magic") == observe.MAGIC
                and e.get("mtime_vo_gt_v") is True
                for e in entries)
            conditions["gate_receipts_green"] = receipts_ok
        inflow = {"computed": True, "conditions": conditions,
                  "ready_for_set_inflow": all(
                      v is True for v in conditions.values())}
        notes.append("inflow conjunction evaluated per canon 4.6")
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
    preview = route_preview(obs)
    vectors.append({"id": "route:extract-filter-a",
                    "ok": preview["decision"] == "ExtractFilterA"
                    and preview["branch"] == "B1"
                    and preview["allowed_gate_classes"] == ALLOWED_CLASSES["ExtractFilterA"]})
    obs["files"][0]["driver"]["proof_const_in_list"] = []
    obs["files"][0]["audit_prints"]["present"] = True
    preview = route_preview(obs)
    vectors.append({"id": "route:print-block-prune",
                    "ok": preview["decision"] == "PrintBlockPrune"})
    obs["files"][0]["audit_prints"]["present"] = False
    obs["files"][0]["compile"] = {"ran": True, "rc": 124, "stderr_bytes": 0}
    preview = route_preview(obs)
    vectors.append({"id": "route:dualface-compute",
                    "ok": preview["decision"] == "DualFaceComputeModel"})
    obs["files"][0]["compile"] = {"ran": False, "rc": None, "stderr_bytes": None}
    obs["files"][0] = dict(obs["files"][0], proofs=[{"tactic_seq": ["reflexivity"]}],
                           require_edges={"internal_deps": [], "external_deps": []})
    preview = route_preview(obs)
    vectors.append({"id": "route:no-cutpoint",
                    "ok": preview["decision"] == "NoCutpointNoSplit"})
    obs["files"][0]["proofs"] = [{"tactic_seq": ["induction", "rewrite"]}]
    preview = route_preview(obs)
    vectors.append({"id": "route:insufficient-evidence",
                    "ok": preview["decision"] == "InsufficientEvidence"
                    and len(preview["missing_evidence"]) == 3})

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
                "equiv_pins": None, "boundary": "set"}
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
                              "code": "E-TARGET-MISSING", "notes": notes}))
            return 1
        payload = route_preview(obs)
        payload["verdict"] = "PASS" if payload["decision"] not in (
            "RefuseN0",) else "RED"
        print(json.dumps(payload, ensure_ascii=True, indent=1))
        return 1 if payload["verdict"] == "RED" else 0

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
                print(json.dumps({"schema": "split-audit-verdict/1",
                                  "verdict": "RED", "code": err}))
                return 1
            return usage_error(err)
        payload["target"] = args.orig
        return red_exit(payload) if payload["hard_reds"] else green_exit(payload)
    return usage_error("E-ACTION-UNKNOWN")


if __name__ == "__main__":
    sys.exit(main())
