"""proof_parse: two-stage lightweight Coq proof-body parser for the heavy gate.

Design canon: section 5.1 of the heavy transparent-theorem gate upgrade
document (wave RW-UPG8-20261225).  Stage one is lexical masking: nested
(* ... *) comments and string literals are stripped while the comment
spans are recorded first, because the (* GRADE: X *) annotations live
inside comments and would otherwise be deleted before they are read.
Stage two splits the masked text into vernac/tactic sentences only at a
period followed by whitespace, newline or end of file, so identifier
dots (Nat.mul_1_r) never split a sentence.

Pure stdlib, zero network, integer-only bookkeeping.  This module is the
shared parser consumed by observe.py and cli.py in this directory and by
the model-side differential bridges.

Public surface:
  strip_comments_strings(text) -> (masked, comment_spans)
  split_sentences(masked)      -> list of sentence strings
  proof_regions(text)          -> list of region dicts (statement + body)
  grade_annotation(text, region) -> "C" | "M" | "T" | "U" | None
  tactic_kinds(body)           -> list of tac-kind strings
  parse_file_text(text)        -> per-theorem observation rows
"""
import re

PROOF_KEYWORDS = ("Theorem", "Lemma", "Corollary", "Proposition", "Example")
DEF_KEYWORDS = ("Definition", "Fixpoint", "Function", "Instance", "Record",
                "Inductive", "CoInductive")
CLOSER_WORDS = ("Qed", "Defined", "Admitted", "Save")
WRAPPER_WORDS = frozenset((
    "Proof", "Qed", "Defined", "Admitted", "Save", "Local", "Global",
    "#[local]", "#[global]", "Theorem", "Lemma", "Corollary",
    "Proposition", "Example", "Definition", "Fixpoint", "Function",
    "Instance", "Record", "Inductive", "CoInductive", "Next", "Obligation"))

TAC_KIND_MAP = {
    "vm_compute": "vm_compute", "reflexivity": "reflexivity",
    "exact": "exact", "lia": "lia", "Lqa": "Lqa", "omega": "omega",
    "intuition": "intuition", "induction": "induction", "elim": "induction",
    "destruct": "destruct", "rewrite": "rewrite", "apply": "apply",
    "unfold": "unfold", "contradiction": "contradiction",
    "assert": "assert", "have": "assert", "exists": "exists",
    "intros": "intros", "auto": "auto", "assumption": "assumption",
}

GRADE_RE = re.compile(r"GRADE:\s*([CMTU])\b")
DECL_RE = re.compile(
    r"\b(Theorem|Lemma|Corollary|Proposition|Example|Definition|Fixpoint|"
    r"Function|Instance|Record|Inductive|CoInductive)\s+([A-Za-z_][A-Za-z0-9_']*)")
STRUCT_HINT_WORDS = ("induction", "elim", "destruct", "rewrite", "apply",
                     "contradiction")
M_CLOSERS = frozenset(("lia", "Lqa", "omega", "intuition"))
C_EXACT_PURE = frozenset(("I", "tt", "eq_refl", "true", "false", "nil", "O"))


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
    token = sentence.lstrip("([|-").strip()
    match = re.match(r"[A-Za-z_][A-Za-z0-9_']*", token)
    return match.group(0) if match else ""


def tactic_kinds(body_masked):
    """First-identifier tac-kind sequence of one proof body (canon 5.1 step
    2).  Each period-delimited sentence is further split at semicolons so
    chained tactics (exists 18; lia.) contribute every step to the
    sequence; bracketed branches contribute their first tactic."""
    kinds = []
    for sentence in split_sentences(body_masked):
        for chunk in sentence.split(";"):
            head = first_identifier(chunk)
            if not head:
                continue
            if head in WRAPPER_WORDS:
                continue
            kinds.append(TAC_KIND_MAP.get(head, head))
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


def grade_cmt(kinds, same_module_defs=(), body_masked="",
              reference_names=None):
    """Corrected C/M/T/U classifier (canon 5.2 table; the fallback bucket
    is U GradeUnclassified, never a silent T).

    kinds      first-identifier tac-kind list of one proof body
    same_module_defs  Definition/Fixpoint/... names declared in the module
    body_masked       masked body text (used for apply-term extraction)
    reference_names   names that satisfy T rule 4 (canon wording: same-face
                      Definition/Fixpoint names OR lemma names); defaults
                      to same_module_defs
    """
    if not kinds:
        return "U"
    if _is_c(body_masked):
        return "C"
    structural = {"induction", "destruct", "rewrite", "apply", "contradiction"}
    if kinds[-1] in M_CLOSERS and not (set(kinds) & structural):
        return "M"
    if reference_names is None:
        reference_names = same_module_defs
    if _positive_evidence(kinds, reference_names, body_masked):
        return "T"
    return "U"


def _rewrite_invocations(sentences):
    """Canon 5.2 rule 3 counts rewrite occurrences, not sentences: a
    rewrite-headed sentence splits at top-level commas into separate
    invocations (rewrite A, B. is two)."""
    total = 0
    for sentence in sentences:
        if first_identifier(sentence) != "rewrite":
            continue
        arg_text = sentence[len("rewrite"):]
        depth = 0
        items = 1
        for ch in arg_text:
            if ch in "([{":
                depth += 1
            elif ch in ")]}":
                depth -= 1
            elif ch == "," and depth == 0:
                items += 1
        total += items
    return total


def _is_c(body_masked):
    """C face: every tactic is vm_compute/reflexivity/exact, and every
    exact argument is a pure value constructor (exact I / exact tt are C;
    exact (lemma x) is not, canon 5.2).  Any other head word breaks C."""
    for sentence in split_sentences(body_masked):
        head = first_identifier(sentence)
        if head in WRAPPER_WORDS or not head:
            continue
        if head in ("vm_compute", "reflexivity"):
            continue
        if head == "exact":
            arg = sentence[len("exact"):].strip().rstrip(".").strip()
            arg = arg.strip("()").strip()
            if arg in C_EXACT_PURE:
                continue
            return False
        return False
    return True


def _positive_evidence(kinds, reference_names, body_masked):
    """Canon 5.2 T rules (1)-(5), short-circuit in order."""
    if "induction" in kinds:
        return True
    if "destruct" in kinds:
        return True
    sentences = [s for s in split_sentences(body_masked)
                 if first_identifier(s) not in WRAPPER_WORDS]
    if _rewrite_invocations(sentences) >= 2:
        return True
    applied_names = set()
    for sentence in sentences:
        head = first_identifier(sentence)
        if head in ("apply", "rewrite"):
            for name in reference_names:
                if re.search(r"\b%s\b" % re.escape(name), sentence):
                    applied_names.add(name)
    if applied_names:
        second_step = [s for s in sentences
                       if first_identifier(s) not in ("unfold", "intros")]
        if len(second_step) >= 2:
            return True
    seen_assert = False
    for sentence in sentences:
        head = first_identifier(sentence)
        if head == "assert":
            seen_assert = True
        elif head == "contradiction" and seen_assert:
            return True
    return False


def nontrivial_kpi(grade):
    """Canon 5.2 KPI column: only T counts."""
    return grade == "T"
