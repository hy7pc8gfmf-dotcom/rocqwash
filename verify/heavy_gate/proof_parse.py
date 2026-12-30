"""proof_parse: two-stage lightweight Coq proof-body parser for the heavy gate.

Design canon: section 4.6 of the heavy transparent-theorem gate upgrade
document (wave RW-UPG8-20261225) plus the grading whitepaper v1.1
(D:/重件必看/白皮书-证明体分级审计与玩具级防线-v1.0-20261213.md, section
2.2 corrected grade_proof).  Stage one is lexical masking: nested
(* ... *) comments and string literals are stripped while the comment
spans are recorded first, because the (* GRADE: X *) annotations live
inside comments and would otherwise be deleted before they are read.
Stage two splits the masked text into vernac/tactic sentences only at a
period followed by whitespace, newline or end of file, so identifier
dots (Nat.mul_1_r) never split a sentence.

Grading (v1.1 alignment, package A-2): grade_cmt ports the whitepaper
v1.1 block/tactic parsing verbatim (case-folded heads, semicolon chains
and bracket branches contribute their leaves) and locks the T ladder to
the kernel model verified/gov_gates/grade_g5_alignment.v: five positive
evidence clauses only, where the rewrite clause additionally requires a
reference hit (rw_hits_ref) so a hypothesis-only rewrite chain never
earns T by itself.  The fallback bucket is U (audit reject), never a
silent T; the whitepaper reference implementation is embedded verbatim
below and cross-run by the selftest.

Pure stdlib, zero network, integer-only bookkeeping.  This module is the
shared parser consumed by observe.py and cli.py in this directory and by
the model-side differential bridges.

Public surface:
  strip_comments_strings(text) -> (masked, comment_spans)
  split_sentences(masked)      -> list of sentence strings
  proof_regions(text)          -> list of region dicts (statement + body)
  grade_annotation(text, region) -> "C" | "M" | "T" | "U" | None
  tactic_kinds(body)           -> list of tac-kind strings (case-folded)
  grade_cmt(kinds, defs, body_masked, refs) -> "C"|"M"|"T"|"U"
  grade_canonical(body_masked, refs) -> aligned canonical grade
  wp_grade_proof(body)         -> whitepaper v1.1 reference grade
  parse_file_text(text)        -> per-theorem observation rows
"""
import argparse
import json
import os
import re
import sys

PROOF_KEYWORDS = ("Theorem", "Lemma", "Corollary", "Proposition", "Example")
DEF_KEYWORDS = ("Definition", "Fixpoint", "Function", "Instance", "Record",
                "Inductive", "CoInductive")
CLOSER_WORDS = ("Qed", "Defined", "Admitted", "Save")
WRAPPER_WORDS = frozenset((
    "Proof", "Qed", "Defined", "Admitted", "Save", "Local", "Global",
    "#[local]", "#[global]", "Theorem", "Lemma", "Corollary",
    "Proposition", "Example", "Definition", "Fixpoint", "Function",
    "Instance", "Record", "Inductive", "CoInductive", "Next", "Obligation"))

# Case-folded tactic table: heads are lower()ed before the lookup, so
# Lqa/lqa collapse onto one key (whitepaper v1.1 normalization).
TAC_KIND_MAP = {
    "vm_compute": "vm_compute", "reflexivity": "reflexivity",
    "exact": "exact", "lia": "lia", "lqa": "lqa", "omega": "omega",
    "intuition": "intuition", "induction": "induction", "elim": "induction",
    "destruct": "destruct", "rewrite": "rewrite", "apply": "apply",
    "unfold": "unfold", "contradiction": "contradiction",
    "assert": "assert", "have": "have", "exists": "exists",
    "intros": "intros", "auto": "auto", "assumption": "assumption",
}

GRADE_RE = re.compile(r"GRADE:\s*([CMTU])\b")
DECL_RE = re.compile(
    r"\b(Theorem|Lemma|Corollary|Proposition|Example|Definition|Fixpoint|"
    r"Function|Instance|Record|Inductive|CoInductive)\s+([A-Za-z_][A-Za-z0-9_']*)")
M_CLOSERS = frozenset(("lia", "lqa", "omega", "intuition"))
M_STRUCTURAL_WORDS = ("induction", "elim", "destruct", "rewrite", "apply",
                      "contradiction")
# C-face pure `exact` argument heads (work-order 4.6.1 item 3): eq_refl
# may carry arbitrary application arguments; the constructor set closes
# the whole term after outer parentheses are stripped.
C_EXACT_REFL_HEADS = frozenset(("eq_refl",))
C_EXACT_PURE_TERMS = frozenset(("I", "tt", "true", "false", "nil", "O"))
IDENT_RE = re.compile(r"[A-Za-z_][A-Za-z0-9_']*")
QUALIFIED_NAME_RE = re.compile(
    r"\b[A-Za-z_][A-Za-z0-9_']*(?:\.[A-Za-z_][A-Za-z0-9_']+)+\b")
WP_GRADE_SOURCE = '''import re

M_CLOSERS = {"lia", "lqa", "omega", "intuition"}
M_FORBID = ("induction", "elim", "destruct", "rewrite", "apply", "contradiction")


def mask_comments_strings(src: str) -> str:
    """Mask nested (* ... *) comments (stack depth) and "..." string literals."""
    out = []
    i, n, depth = 0, len(src), 0
    while i < n:
        if src.startswith("(*", i):
            depth += 1
            out.append(" ")
            i += 2
        elif depth > 0:
            if src.startswith("*)", i):
                depth -= 1
                i += 2
            else:
                i += 1
            out.append(" ")
        elif src[i] == '"':
            i += 1
            while i < n:
                if src[i] == '"':
                    if i + 1 < n and src[i + 1] == '"':
                        i += 2
                        continue
                    i += 1
                    break
                i += 1
            out.append(" s ")
        else:
            out.append(src[i])
            i += 1
    return "".join(out)


def parse_blocks(proof_body: str):
    """Return (masked_body, statement_blocks, tactic_heads_lower)."""
    body = mask_comments_strings(proof_body)
    body = re.sub(r"\\b(?:Proof|Qed|Defined)\\b", " ", body)
    # Split only on sentence-ending dots (dot followed by whitespace or at end);
    # qualified names like Nat.mul_1_r have no space after the dot and stay intact.
    blocks = [b.strip() for b in re.split(r"\\.\\s+|\\.$", body.strip())]
    blocks = [b for b in blocks if re.search(r"[A-Za-z_]", b)]
    ts = []
    for b in blocks:
        for piece in b.split(";"):
            m = re.search(r"[A-Za-z_][A-Za-z0-9_']*", piece)
            if m:
                ts.append(m.group(0).lower())
    return body, blocks, ts


def grade_proof(proof_body: str) -> str:
    """Grade a Coq proof body as 'C', 'M', 'T', or 'U' (U = audit reject)."""
    body, blocks, ts = parse_blocks(proof_body)
    low = body.lower()
    has = lambda w: re.search(r"\\b" + w + r"\\b", low) is not None

    # C: non-empty, every statement block closes by computation / reflexivity
    if blocks:
        c_ok = True
        for b in blocks:
            m = re.match(r"\\s*([A-Za-z_][A-Za-z0-9_]*)", b)
            head = m.group(1).lower() if m else ""
            if head in ("vm_compute", "reflexivity"):
                continue
            if head == "exact" and re.match(
                r"\\s*exact\\s+(?:\\(\\s*eq_refl\\b|eq_refl\\b|I\\b|tt\\b)", b, re.I
            ):
                continue
            c_ok = False
            break
        if c_ok:
            return "C"

    # M: last tactic closes by arithmetic, no structural tactic in whole body
    if ts and ts[-1] in M_CLOSERS and not any(has(w) for w in M_FORBID):
        return "M"

    # T: positive structural evidence only; never default to T
    rw_n = len(re.findall(r"\\brewrite\\b", low))
    if has("induction") or has("elim"):                          # (1)
        return "T"
    if has("destruct"):                                          # (2)
        return "T"
    if rw_n >= 2:                                                # (3)
        return "T"
    if has("contradiction") and (has("assert") or has("have")):  # (4)
        return "T"
    apply_ok = has("apply") and (rw_n >= 1 or has("assert") or has("have"))
    rw_ok = rw_n >= 1 and (has("assert") or has("have"))
    if apply_ok or rw_ok:                                        # (5)
        return "T"

    # U: unclassified / refused by audit; never deliverable as GRADE annotation
    return "U"
'''


def strip_comments_strings(text):
    """Stage one: mask nested comments and string literals.

    Returns (masked_text, comment_spans) where comment_spans is a list of
    (start, end) offsets into the ORIGINAL text; comment bodies are blanked
    in the masked text (offsets preserved) so line numbers stay honest.
    """
    spans = []
    chars = list(text)
    i, n = 0, len(text)
    depth = 0
    span_start = -1
    in_string = False
    while i < n:
        ch = text[i]
        if in_string:
            if ch == "\\" and i + 1 < n:
                if depth == 0:
                    chars[i] = " "
                chars[i + 1] = " "
                i += 2
                continue
            if ch == '"':
                in_string = False
                if depth == 0:
                    chars[i] = " "
                i += 1
                continue
            if depth == 0:
                chars[i] = " "
            i += 1
            continue
        if ch == '"':
            in_string = True
            if depth == 0:
                chars[i] = " "
            i += 1
            continue
        if ch == "(" and text.startswith("(*", i):
            if depth == 0:
                span_start = i
            depth += 1
            chars[i] = " "
            chars[i + 1] = " "
            i += 2
            continue
        if ch == "*" and text.startswith("*)", i):
            if depth > 0:
                chars[i] = " "
                chars[i + 1] = " "
                spans.append((span_start, i + 2))
                depth -= 1
                span_start = -1
            i += 2
            continue
        if depth > 0:
            if ch != "\n":
                chars[i] = " "
        i += 1
    if depth > 0:
        spans.append((span_start, n))
    return "".join(chars), spans


def line_of(text, offset):
    return text.count("\n", 0, offset) + 1


def split_sentences(masked):
    """Stage two: split at a period followed by whitespace/newline/EOF."""
    sentences = []
    start = 0
    i, n = 0, len(masked)
    while i < n:
        if masked[i] == ".":
            nxt = masked[i + 1] if i + 1 < n else " "
            if nxt.isspace() or i + 1 >= n:
                chunk = masked[start:i + 1]
                if chunk.strip():
                    sentences.append(chunk.strip())
                start = i + 1
        i += 1
    tail = masked[start:]
    if tail.strip():
        sentences.append(tail.strip())
    return sentences


def first_identifier(sentence):
    token = sentence.strip().lstrip("([|-").strip()
    match = IDENT_RE.match(token)
    return match.group(0) if match else ""


def _split_clause_parts(sentence):
    """Split one sentence at top-level semicolons only; semicolons inside
    bracket/paren groups (tactic branch sets, term applications) stay in
    their chunk so a group is parsed whole."""
    parts, buf, depth = [], [], 0
    for ch in sentence:
        if ch in "[(":
            depth += 1
        elif ch in "])":
            depth -= 1
        if ch == ";" and depth == 0:
            parts.append("".join(buf))
            buf = []
        else:
            buf.append(ch)
    parts.append("".join(buf))
    return parts


def _branch_leaf_heads(chunk):
    """Tac-kind heads of a tactic branch group chunk starting with '[':
    the group content splits at top-level '|' into branch segments and
    every segment contributes its own tactic heads (first tactics and
    closing leaves), so `split; [lia | lia].` yields lia twice.  Returns
    None when the chunk is not a leading branch group."""
    stripped = chunk.strip()
    if not stripped.startswith("["):
        return None
    depth = 0
    end = -1
    for i, ch in enumerate(stripped):
        if ch == "[":
            depth += 1
        elif ch == "]":
            depth -= 1
            if depth == 0:
                end = i
                break
    if end == -1:
        return None
    content = stripped[1:end]
    parts, buf, d = [], [], 0
    for ch in content:
        if ch in "[(":
            d += 1
        elif ch in "])":
            d -= 1
        if ch == "|" and d == 0:
            parts.append("".join(buf))
            buf = []
        else:
            buf.append(ch)
    parts.append("".join(buf))
    heads = []
    for part in parts:
        for piece in part.split(";"):
            head = first_identifier(piece)
            if not head or head in WRAPPER_WORDS:
                continue
            heads.append(TAC_KIND_MAP.get(head.lower(), head.lower()))
    return heads


def tactic_kinds(body_masked):
    """Case-folded first-identifier tac-kind sequence of one proof body.

    Each period-delimited sentence splits at top-level semicolons and a
    leading branch group contributes every branch's heads and closing
    leaves, so `split; [lia | lia].` yields ['split', 'lia', 'lia'] and
    `exists 18; lia.` ends on 'lia' (work-order 4.6.1 item 1 form).
    """
    kinds = []
    for sentence in split_sentences(body_masked):
        for chunk in _split_clause_parts(sentence):
            branch = _branch_leaf_heads(chunk)
            if branch is not None:
                kinds.extend(branch)
                continue
            head = first_identifier(chunk)
            if not head or head in WRAPPER_WORDS:
                continue
            kinds.append(TAC_KIND_MAP.get(head.lower(), head.lower()))
    return kinds


def grade_annotation(text, region):
    """GRADE annotation inside the Proof..closer region (comments captured
    before masking, canon 5.1: grab before the strip or it is lost)."""
    body = text[region["body_start"]:region["body_end"]]
    match = GRADE_RE.search(body)
    return match.group(1) if match else None


def proof_regions(text):
    """Every proof-bearing declaration with its full statement (never
    truncated) and its Proof..closer body span."""
    masked, _spans = strip_comments_strings(text)
    regions = []
    decl_iter = list(DECL_RE.finditer(masked))
    for idx, match in enumerate(decl_iter):
        keyword, name = match.group(1), match.group(2)
        if keyword not in PROOF_KEYWORDS:
            continue
        proof_at = masked.find("Proof", match.end())
        next_decl = decl_iter[idx + 1].start() if idx + 1 < len(decl_iter) else len(masked)
        if proof_at == -1 or proof_at > next_decl:
            continue
        closer = _find_closer(masked, proof_at, next_decl)
        stmt_text = masked[match.start():proof_at].strip()
        regions.append({
            "keyword": keyword,
            "name": name,
            "line": line_of(text, match.start()),
            "stmt_full": re.sub(r"\s+", " ", stmt_text),
            "stmt_start": match.start(),
            "body_start": proof_at,
            "body_end": closer,
        })
    return regions


def _find_closer(masked, proof_at, limit):
    """Offset of the end of the line carrying the closer word.  The GRADE
    annotation rides the closer line after Qed./Defined. (repo
    convention, e.g. route_score_prelude.v), so the body window must
    cover that whole line or the annotation is lost."""
    for closer_word in CLOSER_WORDS:
        match = re.search(r"\b%s\." % closer_word, masked[proof_at:limit])
        if match:
            pos = proof_at + match.end()
            nl = masked.find("\n", pos)
            return len(masked) if nl == -1 else nl
    return min(proof_at + 4000, limit)


def parse_file_text(text):
    """Per-theorem rows for the observation schema (canon 3.1 proofs[]).

    stmt_full is the complete statement text up to Proof. (never
    truncated); stmt_window_800 is its first 800 characters.
    """
    masked, _spans = strip_comments_strings(text)
    rows = []
    def_names = [m.group(2) for m in DECL_RE.finditer(masked)
                 if m.group(1) in DEF_KEYWORDS]
    for region in proof_regions(text):
        body = text[region["body_start"]:region["body_end"]]
        body_masked = masked[region["body_start"]:region["body_end"]]
        kinds = tactic_kinds(body_masked)
        name = region["name"]
        self_reference = re.search(r"\b%s\b(?!')" % re.escape(name), body_masked) is not None
        applied = sorted({d for d in def_names
                          if re.search(r"\b%s\b" % re.escape(d), body_masked)})
        rows.append({
            "name": name,
            "line": region["line"],
            "keyword": region["keyword"],
            "stmt_full": region["stmt_full"],
            "stmt_window_800": region["stmt_full"][:800],
            "tactic_seq": kinds,
            "same_module_defs": list(def_names),
            "applied_defs": applied,
            "self_reference": self_reference,
            "annotated_grade": grade_annotation(text, region),
        })
    return rows


# --------------------------------------------------------------------------
# Whitepaper v1.1 reference implementation (verbatim section 2.2 block).
# wp_grade_proof() exec's the embedded source into an isolated namespace so
# the differential always runs the canonical code, not a hand re-typed copy.
# --------------------------------------------------------------------------

def wp_grade_proof(proof_body):
    """Whitepaper v1.1 grade_proof output for the raw proof body."""
    namespace = {}
    exec(compile(WP_GRADE_SOURCE, "whitepaper-v1.1-grade_proof", "exec"),
         namespace)
    return namespace["grade_proof"](proof_body)


# --------------------------------------------------------------------------
# Aligned canonical grading (work-order 4.6.1 + kernel model
# verified/gov_gates/grade_g5_alignment.v).
# --------------------------------------------------------------------------

def _wp_blocks(body_masked):
    """Whitepaper v1.1 parse_blocks on an already-masked body: strip the
    Proof/Qed/Defined wrappers, split at sentence dots (never identifier
    dots), filter letter-less blocks, collect case-folded tactic heads."""
    body = re.sub(r"\b(?:Proof|Qed|Defined)\b", " ", body_masked)
    blocks = [b.strip() for b in re.split(r"\.\s+|\.$", body.strip())]
    blocks = [b for b in blocks if re.search(r"[A-Za-z_]", b)]
    heads = []
    for block in blocks:
        for piece in block.split(";"):
            match = re.search(r"[A-Za-z_][A-Za-z0-9_']*", piece)
            if match:
                heads.append(match.group(0).lower())
    return body.lower(), blocks, heads


def _c_face(blocks):
    """C face: every block closes by computation.  vm_compute /
    reflexivity close directly; an exact argument counts as a pure
    computational witness when its head is eq_refl (any application
    arguments allowed, e.g. eq_refl 2) or the whole stripped term is one
    of the value constructors (work-order 4.6.1 item 3)."""
    for block in blocks:
        match = re.match(r"\s*([A-Za-z_][A-Za-z0-9_]*)", block)
        head = match.group(1).lower() if match else ""
        if head in ("vm_compute", "reflexivity"):
            continue
        if head == "exact":
            arg = block[len("exact"):].strip().rstrip(".").strip()
            stripped = arg.strip("()").strip()
            if stripped in C_EXACT_PURE_TERMS:
                continue
            head_match = re.match(r"[A-Za-z_][A-Za-z0-9_']*", stripped)
            if head_match and head_match.group(0) in C_EXACT_REFL_HEADS:
                continue
            return False
        return False
    return True


def _has_word(low_body, word):
    return re.search(r"\b%s\b" % word, low_body) is not None


def _clause_texts(body_masked):
    """Semicolon-split tactic clauses of every sentence block (wrapper
    words already removed by the block parse)."""
    _low, blocks, _heads = _wp_blocks(body_masked)
    clauses = []
    for block in blocks:
        for piece in block.split(";"):
            if re.search(r"[A-Za-z_]", piece):
                clauses.append(piece.strip())
    return clauses


def _name_hits(clause_or_sentence, reference_names):
    """True when the text names a top-level reference (word boundary) or
    a dotted qualified lemma full name; bare local hypothesis names
    (H, Ha, H1) hit neither, per the rw_hits_ref alignment."""
    for name in reference_names:
        if re.search(r"\b%s\b" % re.escape(name), clause_or_sentence):
            return True
    return QUALIFIED_NAME_RE.search(clause_or_sentence) is not None


def _rewrite_hits_ref(body_masked, reference_names):
    """At least one rewrite clause targets a top-level lemma/definition
    name or a dotted qualified lemma full name (work-order 4.6.1 item 4:
    a pure local-hypothesis rewrite chain never satisfies this)."""
    for clause in _clause_texts(body_masked):
        if re.search(r"\brewrite\b", clause.lower()) and _name_hits(
                clause, reference_names):
            return True
    return False


def _applied_ref_hit(body_masked, reference_names):
    """Work-order T rule 4 name recognition: an apply/rewrite-headed
    sentence names a reference or a dotted qualified lemma name."""
    for sentence in split_sentences(body_masked):
        head = first_identifier(sentence)
        if head in ("apply", "rewrite") and _name_hits(sentence,
                                                       reference_names):
            return True
    return False


def _t_evidence(body_masked, reference_names):
    """The five kernel-model evidence booleans
    (verified/gov_gates/grade_g5_alignment.v t_evidence):
    has_ind, has_destruct, (rewrite_ge2, rewrite_hits_ref),
    lemma_apply_pair, assert_contradiction."""
    low, _blocks, _heads = _wp_blocks(body_masked)
    has = lambda w: _has_word(low, w)
    rw_n = len(re.findall(r"\brewrite\b", low))
    has_apply = has("apply")
    has_assert = has("assert") or has("have")
    has_ind = has("induction") or has("elim")
    has_destruct = has("destruct")
    rw_ge2 = rw_n >= 2
    rw_hit = _rewrite_hits_ref(body_masked, reference_names)
    # Whitepaper v1.1 rule 5 (apply+rewrite/assert pair or rewrite+assert
    # pair) extended with the work-order T rule 4: an apply/rewrite step
    # that names a real reference plus a second non-trivial step.  Proof/
    # Qed/Defined wrapper sentences never count toward the step total.
    second_steps = [s for s in split_sentences(body_masked)
                    if first_identifier(s) not in WRAPPER_WORDS
                    and first_identifier(s) not in ("unfold", "intros")]
    lemma_pair = ((has_apply and (rw_n >= 1 or has_assert))
                  or (rw_n >= 1 and has_assert)
                  or (_applied_ref_hit(body_masked, reference_names)
                      and len(second_steps) >= 2))
    assert_contra = has("contradiction") and has_assert
    return has_ind, has_destruct, rw_ge2, rw_hit, lemma_pair, assert_contra


def grade_canonical(body_masked, reference_names=()):
    """Aligned canonical grade of one masked proof body (whitepaper v1.1
    ladder plus the D-2 tightening; the fallback bucket is U, never a
    silent T)."""
    low, blocks, heads = _wp_blocks(body_masked)
    if blocks and _c_face(blocks):
        return "C"
    if (heads and heads[-1] in M_CLOSERS
            and not any(_has_word(low, w) for w in M_STRUCTURAL_WORDS)):
        return "M"
    has_ind, has_destruct, rw_ge2, rw_hit, lemma_pair, assert_contra = \
        _t_evidence(body_masked, reference_names)
    if has_ind or has_destruct or (rw_ge2 and rw_hit) or lemma_pair \
            or assert_contra:
        return "T"
    return "U"


def grade_cmt(kinds, same_module_defs=(), body_masked="",
              reference_names=None):
    """Aligned C/M/T/U classifier (whitepaper v1.1 baseline + D-2 joint
    tightening; canon 5.2 table, U = audit-reject bucket).

    kinds      first-identifier tac-kind list of one proof body (empty
               list means an unparsable/empty proof: U)
    same_module_defs  Definition/Fixpoint/... names declared in the module
    body_masked       masked body text (grading runs on this)
    reference_names   top-level names that satisfy the reference-hit
                      conditions; defaults to same_module_defs
    """
    if not kinds:
        return "U"
    refs = list(same_module_defs) if reference_names is None \
        else list(reference_names)
    return grade_canonical(body_masked, refs)


def nontrivial_kpi(grade):
    """Canon 5.2 KPI column: only T counts."""
    return grade == "T"


# --------------------------------------------------------------------------
# Frozen acceptance vectors (package A-2 mint, wave RW-GOVGATES-20261225).
# Each V74 row: (id, body, defs, refs, want) where `want` equals BOTH the
# repository grade_cmt output and the whitepaper v1.1 grade_proof output
# (74/74 whitepaper agreement).  DELTA rows are the documented intentional
# divergences: repo_want follows the work-order tightening, wp_want records
# the whitepaper output; the pair must differ.
# --------------------------------------------------------------------------

V74 = (
    ('c01_empty', '', (), (), 'U'),
    ('c02_reflexivity', 'reflexivity.', (), (), 'C'),
    ('c03_vm_compute_then_refl', 'vm_compute. reflexivity.', (), (), 'C'),
    ('c04_vm_compute_semi_refl', 'vm_compute; reflexivity.', (), (), 'C'),
    ('c05_exact_I', 'exact I.', (), (), 'C'),
    ('c06_exact_tt', 'exact tt.', (), (), 'C'),
    ('c07_exact_eq_refl', 'exact eq_refl.', (), (), 'C'),
    ('c08_exact_eq_refl_arg', 'exact (eq_refl 2).', (), (), 'C'),
    ('c09_exact_eq_refl_nested', 'exact (eq_refl (Nat.add 1 2)).', (), (), 'C'),
    ('c10_exact_case_fold', 'EXACT (eq_refl 2).', (), (), 'C'),
    ('c11_vm_compute_exact_I', 'vm_compute. exact I.', (), (), 'C'),
    ('c12_split_refl', 'split; reflexivity.', (), (), 'U'),
    ('c13_exact_nonpure', 'exact (f x).', (), (), 'U'),
    ('c14_intros_refl', 'intros x. reflexivity.', (), (), 'U'),
    ('c17_vm_compute_in_H', 'vm_compute in H. reflexivity.', (), (), 'C'),
    ('m01_lia', 'lia.', (), (), 'M'),
    ('m02_Lqa', 'Lqa.', (), (), 'M'),
    ('m03_lqa_lower', 'lqa.', (), (), 'M'),
    ('m04_omega', 'omega.', (), (), 'M'),
    ('m05_intuition', 'intuition.', (), (), 'M'),
    ('m06_intros_lqa', 'intros n m. lqa.', (), (), 'M'),
    ('m07_exists_semi_lia', 'exists 18; lia.', (), (), 'M'),
    ('m08_split_branch_lia', 'split; [lia | lia].', (), (), 'M'),
    ('m09_unfold_lia', 'intros. unfold f. lia.', (), (), 'M'),
    ('m11_simpl_lia', 'intros. simpl. lia.', (), (), 'M'),
    ('m12_exists_dot_lia', 'exists 18. lia.', (), (), 'M'),
    ('m13_vm_compute_lia', 'vm_compute. lia.', (), (), 'M'),
    ('m15_apply_H_lqa', 'apply H. lqa.', (), (), 'U'),
    ('m16_rewrite_H_lqa', 'rewrite H. lqa.', (), (), 'U'),
    ('m18_intros_until_omega', 'intros until n. omega.', (), (), 'M'),
    ('t01_induction_simpl_branch', 'induction n; simpl; [reflexivity | rewrite IHn; reflexivity].', (), (), 'T'),
    ('t02_destruct_semi_refl', 'destruct b; reflexivity.', (), (), 'T'),
    ('t03_elim_refl', 'elim n. reflexivity.', (), (), 'T'),
    ('t04_rewrite_semi_qualified', 'rewrite Nat.add_comm; rewrite Nat.add_comm.', (), (), 'T'),
    ('t05_assert_by_assump_contra', 'assert (H : False) by assumption. contradiction.', (), (), 'T'),
    ('t06_assert_contra', 'assert (H : False). contradiction.', (), (), 'T'),
    ('t07_apply_qualified_semi_rewrite', 'apply Nat.mul_1_r; rewrite H1.', (), (), 'T'),
    ('t08_unfold_apply_rewrite', 'intros. unfold f. apply f_eq. rewrite H. reflexivity.', (), (), 'T'),
    ('t09_rewrite_two_qualified', 'rewrite Nat.add_0_l. rewrite Nat.add_0_r.', (), (), 'T'),
    ('t10_rewrite_H_qualified', 'rewrite H; rewrite Nat.mul_1_r.', (), (), 'T'),
    ('t11_induction_simpl_rewrite_IH', 'induction n. simpl. rewrite IHn. reflexivity.', (), (), 'T'),
    ('t13_intros_apply_H', 'intros H. apply H.', (), (), 'U'),
    ('t14_assumption', 'assumption.', (), (), 'U'),
    ('t15_trivial', 'trivial.', (), (), 'U'),
    ('t16_auto', 'auto.', (), (), 'U'),
    ('t17_contradiction_alone', 'contradiction.', (), (), 'U'),
    ('t18_unfold_refl', 'unfold f. reflexivity.', (), (), 'U'),
    ('t19_hyp_comma_chain', 'rewrite Ha, Hb, Hc. reflexivity.', (), (), 'U'),
    ('t20_ref_comma_chain', 'rewrite f1, f2.', (), ('f1', 'f2'), 'U'),
    ('t21_rewrite_in_H', 'rewrite Nat.add_comm in H.', (), (), 'U'),
    ('t23_assert_refl_rewrite', 'assert (H : 2 = 2) by reflexivity. rewrite H.', (), (), 'T'),
    ('t24_assert_apply_H', 'assert (H : le 0 1). apply H.', (), (), 'T'),
    ('t25_have_apply', 'have H := lemma_x. apply H.', (), ('lemma_x',), 'T'),
    ('t26_assert_by_apply_lemma', 'assert (H : Acc _ _) by (apply lemma_well_founded).', (), (), 'T'),
    ('t27_induction_l', 'induction l. reflexivity.', (), (), 'T'),
    ('t29_elim_branch_apply', 'intros. elim n; [intros | intros; apply f_lem].', (), ('f_lem',), 'T'),
    ('t30_revert_induction', 'revert H. induction n. reflexivity.', (), (), 'T'),
    ('t31_destruct_nested', 'destruct H as [a | [b | c]]. reflexivity.', (), (), 'T'),
    ('t33_elim_simpl_rewrite_apply', 'intros. elim n. simpl. rewrite IHn. apply lemma_end.', (), ('lemma_end',), 'T'),
    ('t37_intuition_auto', 'intuition; auto.', (), (), 'U'),
    ('t39_specialize_apply', 'specialize (H lemma_x). apply H.', (), ('lemma_x',), 'U'),
    ('t42_wrapper_only', 'Proof.', (), (), 'U'),
    ('t44_apply_single_named', 'apply lemma_single.', (), ('lemma_single',), 'U'),
    ('t45_rewrite_refs_twice', 'rewrite lemma_one. rewrite lemma_two. reflexivity.', (), ('lemma_one', 'lemma_two'), 'T'),
    ('t51_rewrite_qualified_apply', 'rewrite Nat.mul_1_r. apply lemma_end. reflexivity.', (), ('lemma_end',), 'T'),
    ('t52_fixture_induction', 'induction n; cbn; [reflexivity | rewrite helper; rewrite Nat.add_comm; reflexivity].', (), ('helper',), 'T'),
    ('t54_exists_refl', 'exists 0. reflexivity.', (), (), 'U'),
    ('t56_apply_in_H', 'apply lemma_x in H.', (), ('lemma_x',), 'U'),
    ('t57_lia_induction', 'lia. induction n.', (), (), 'T'),
    ('t58_apply_proj1_rewrite', 'apply (proj1 (lemma_and a b)). rewrite H.', (), (), 'T'),
    ('t61_assert_by_trivial_apply', 'assert (H : True) by trivial. apply H.', (), (), 'T'),
    ('t62_assert_by_exact_I_contra', 'assert (H : False) by (exact I). contradiction.', (), (), 'T'),
    ('t65_intros_branch_apply', 'intros; [apply f | apply g].', (), (), 'U'),
    ('t70_change_refl', 'change (1 = 1). reflexivity.', (), (), 'U'),
)

# Documented intentional divergences (repo follows the work-order
# tightening, wp_want records what the whitepaper 2.2 code returns).
DELTA_ROWS = (
    ('d01_exact_paren_I', 'exact (I).', (), (), 'C', 'U', 'repo C per work-order 4.6.1(3): outer parens stripped, whole term I is a pure constructor; whitepaper 2.2 admits only parenthesized eq_refl'),
    ('d02_exact_true', 'exact true.', (), (), 'C', 'U', 'repo C per work-order 4.6.1(3): true/false/nil/O constructor extension; whitepaper 2.2 admits only eq_refl/I/tt'),
    ('d03_rewrite_semi_hyp', 'rewrite H1; rewrite H2.', (), (), 'U', 'T', 'repo U per D-2 rw_hits_ref: a semicolon rewrite pair over bare local hypotheses earns no T; whitepaper 2.2 rule 3 counts two rewrite words'),
    ('d04_rewrite_two_hyp', 'rewrite Ha. rewrite Hb.', (), (), 'U', 'T', 'repo U per D-2 rw_hits_ref: a pure hypothesis rewrite chain never earns T alone; whitepaper 2.2 rule 3 fires at rw>=2'),
    ('d05_unfold_apply_ref_refl', 'unfold f. apply lemma_pair_ab. reflexivity.', (), ('lemma_pair_ab',), 'T', 'U', 'repo T per work-order 4.6.1(4): applied_names recognizes the named apply plus a second non-intros/unfold step; whitepaper 2.2 rule 5 needs rewrite/assert pairing'),
    ('d06_apply_two_named', 'apply lemma_x. apply lemma_y.', (), ('lemma_x', 'lemma_y'), 'T', 'U', 'repo T per work-order 4.6.1(4): named applies with two non-trivial steps; whitepaper 2.2 rule 5 gives U'),
    ('d07_apply_qualified_refl', 'apply Nat.mul_1_r. reflexivity.', (), (), 'T', 'U', 'repo T per work-order 4.6.1(4): a dotted qualified lemma name counts as an applied name with a second step; whitepaper 2.2 rule 5 gives U'),
    ('d08_rewrite_qualified_refl', 'rewrite <- Nat.add_comm. reflexivity.', (), (), 'T', 'U', 'repo T per work-order 4.6.1(4): the dotted rewrite target counts as an applied name with a second step; whitepaper 2.2 gives U (single rewrite, no assert/apply pair)'),
)


def _repo_grade(body, defs=(), refs=()):
    wrapped = "Proof.\n " + body + "\nQed."
    masked, _spans = strip_comments_strings(wrapped)
    return grade_cmt(tactic_kinds(masked), list(defs), masked, list(refs))


def _run_v74(check, mutation=None):
    """Grade every frozen V74 row; `check` grades one (body, defs, refs).
    Returns (rows, failed) where rows carry per-vector outcomes."""
    rows = []
    failed = 0
    for vid, body, defs, refs, want in V74:
        got = check(body, defs, refs)
        ok = got == want
        failed += 0 if ok else 1
        rows.append({"id": vid, "ok": ok, "want": want, "got": got})
    return rows, failed


def _selftest():
    vectors = []

    def add(vid, ok, detail=""):
        vectors.append({"id": vid, "ok": bool(ok), "detail": detail})

    # 1. The 74 frozen vectors: repository and whitepaper must both match.
    rows, failed = _run_v74(
        lambda body, defs, refs: _repo_grade(body, defs, refs))
    add("v74_repo_matches_frozen", failed == 0,
        "%d/%d match" % (len(V74) - failed, len(V74)))
    wp_failed = 0
    for vid, body, defs, refs, want in V74:
        wrapped = "Proof.\n " + body + "\nQed."
        got = wp_grade_proof(wrapped)
        if got != want:
            wp_failed += 1
            rows.append({"id": vid + ":wp", "ok": False, "want": want,
                         "got": got})
    vectors.extend(rows)
    add("v74_whitepaper_agreement", wp_failed == 0,
        "%d/%d whitepaper agreement" % (len(V74) - wp_failed, len(V74)))

    # 2. Delta rows: documented intentional divergences, both sides pinned.
    delta_bad = []
    for vid, body, defs, refs, repo_want, wp_want, why in DELTA_ROWS:
        repo_got = _repo_grade(body, defs, refs)
        wp_got = wp_grade_proof("Proof.\n " + body + "\nQed.")
        ok = (repo_got == repo_want and wp_got == wp_want
              and repo_got != wp_got)
        if not ok:
            delta_bad.append("%s(repo=%s,wp=%s)" % (vid, repo_got, wp_got))
        vectors.append({"id": "delta:" + vid, "ok": ok, "detail": why})
    add("delta_rows_pinned", not delta_bad, "; ".join(delta_bad))

    # 3. Parser safety: identifier dots, bracket leaves, nested comments.
    masked, _sp = strip_comments_strings(
        "Proof. (* nested (* Axiom *) text *) rewrite Nat.mul_1_r. Qed.")
    add("comment_mask_nested", "Axiom" not in masked
        and "rewrite Nat.mul_1_r" in masked)
    add("qualified_name_single_sentence",
        len(split_sentences("rewrite Nat.mul_1_r.")) == 1)
    kinds = tactic_kinds("Proof. split; [lia | lia]. Qed.")
    add("bracket_branch_leaves", kinds == ["split", "lia", "lia"],
        str(kinds))
    kinds = tactic_kinds("Proof. exists 18; lia. Qed.")
    add("semicolon_chain_last", kinds == ["exists", "lia"], str(kinds))
    kinds = tactic_kinds("Proof. intros n m. lqa. Qed.")
    add("case_folded_closer", kinds == ["intros", "lqa"], str(kinds))
    rw = len(re.findall(r"\brewrite\b", "induction n; simpl; "
                        "[reflexivity | rewrite IHn; reflexivity]."))
    add("rewrite_word_count", rw == 1, str(rw))

    # 4. Meta-mutation (whitepaper 10.3 anti-fake-green): a grade_cmt that
    # is disabled (constant T or constant U) must make the frozen check
    # fail; the selftest only passes while the checker detects mutations.
    mutated_detected = True
    for constant in ("T", "U", "C", "M"):
        try:
            original = grade_cmt
            globals()["grade_cmt"] = \
                lambda kinds, defs=(), body="", refs=None, _c=constant: _c
            _rows, failed = _run_v74(
                lambda body, defs, refs: _repo_grade(body, defs, refs))
            if failed == 0:
                mutated_detected = False
        finally:
            globals()["grade_cmt"] = original
    add("meta_mutation_detected", mutated_detected,
        "constant grade_cmt must break the frozen vector check")

    # 5. Whitepaper-file crosscheck: when the canonical document is
    # reachable, the embedded reference must byte-match its 2.2 code block.
    wp_path = ("D:/重件必看/白皮书-证明体分级审计与玩具级防线-"
               "v1.0-20261213.md")
    if os.path.isfile(wp_path):
        with open(wp_path, "r", encoding="utf-8") as fh:
            doc = fh.read()
        blocks = re.findall(r"```python\n(.*?)```", doc, re.S)
        block = next((b for b in blocks if "def grade_proof" in b), None)
        add("whitepaper_block_matches_embedded",
            block is not None and block.strip() == WP_GRADE_SOURCE.strip(),
            "embedded reference vs %s" % wp_path)
    else:
        add("whitepaper_block_matches_embedded", True,
            "whitepaper file not present on this machine; embedded "
            "reference not re-checked against the .md (leg skipped, "
            "not run)")

    ok = all(v["ok"] for v in vectors)
    return {"schema": "proof-parse-selftest/1",
            "verdict": "GREEN" if ok else "RED",
            "summary": {"v74": len(V74), "delta_rows": len(DELTA_ROWS),
                        "vectors": len(vectors)},
            "vectors": vectors}, (0 if ok else 1)


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="heavy-gate proof parser (aligned grading selftest)")
    parser.add_argument("--selftest", action="store_true")
    args = parser.parse_args(argv)
    if not args.selftest:
        print(json.dumps({"schema": "proof-parse-selftest/1",
                          "verdict": "USAGE",
                          "code": "E-SELFTEST-REQUIRED"}))
        return 2
    payload, code = _selftest()
    print(json.dumps(payload, ensure_ascii=True, indent=1))
    return code


if __name__ == "__main__":
    sys.exit(main())
